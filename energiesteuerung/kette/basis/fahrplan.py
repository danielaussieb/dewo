# -*- coding: ascii -*-
"""basis.fahrplan -- FAHRPLAN_V1 (27.12.2026, Bauform doku claude/BAU_2026-12-113_FAHRTAG.md): Laden nach Fahrtagen.

evcc laedt die Autos und waehlt Stunden und Leistung. Die App sagt evcc nur, ob ein Ladeplan am naechsten Tag gebraucht wird:
  faehrt nicht, Wochenplan da     -> diese Zeile der Wochenplaene aussetzen (active false), nach der Zielzeit wieder einschalten
  faehrt, an dem Tag kein Plan     -> ein einmaliger Ladeplan (evcc verwirft ihn nach der Zielzeit selbst); weg nimmt ihn die App nur bei klarem 'faehrt nicht'
  unklar, Signal fehlt oder zu alt -> nichts; was die App ausgesetzt hat, geht zurueck
Ein Wochenplan, der nach MITTAG fertig wird, faellt nur aus, wenn auch am Tag danach klar niemand faehrt.
Lademodus, Ladelimit und Mindestladung fasst sie nie an. Aendert jemand einen Plan, den die App gerade ausgesetzt oder angelegt hat, gilt seiner bis nach der Zielzeit.

Woher das Signal kommt: die Integration liest es in Home Assistant, der Motor legt es als ~/motor/fahrtag.json ab (DATEI), der Verteiler ergaenzt die gelernte Abfahrt und schreibt
~/verteiler/fahrplan.json (AUFTRAG); die liest der Treiber. In der Absicht, im Kanal und im Protokoll steht nur, dass es den Auftrag gibt: Autos und Fahrtage verlassen das Haus nie.
  tage(d, jetzt)                   {Auto: {'tage': {Datum: True | False}, 'um': {Datum: 'HH:MM'}, 'ab': ebenso}} aus einer der beiden Dateien, {} wenn zu alt
  ziele(V, W, Z, jetzt, tz)        was in evcc zu tun ist, aus den Fahrzeugen in evcc (V), dem Auftrag des Plans (W) und dem Merkzettel (Z)
  abgleich(V, Z, jetzt, tz, luecke)    unser Merkzettel gegen das, was in evcc steht: Hand, Waechter, abgelaufen
  schreiben(...)                   die Aufrufe an evcc, unmittelbar davor neu gelesen, danach geprueft
evcc nimmt Wochenplaene nur als ganze Liste an und kennt je Eintrag weekdays (0 Sonntag), time, soc, active. Gemessen am echten evcc (458a0261, 27.12.2026): eine laufende Ladung endet und beginnt
binnen eines Takts, auch ein nicht angestecktes Auto nimmt Plaene an.
Nur Standardbibliothek. Aufruf: python3 -B ~/basis/fahrplan.py --selbsttest
"""
import datetime as dt
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

FASSUNG = 'FAHRPLAN_V1'
DATEI, AUFTRAG, DATEI_FASSUNG = 'fahrtag.json', 'fahrplan.json', 'FAHRTAG_V1'
FRISCH_S = 3600.0         # so alt darf das Signal hoechstens sein; die Integration meldet es alle fuenf Minuten, der Verteiler reicht es viertelstuendlich weiter
VORLAUF_H = 30.0          # so weit im Voraus legt die App einen einmaligen Plan an
MIN_VORLAUF_S = 900.0     # ein Ziel, das so nah ist, legt sie nicht mehr an
MITTAG = 12               # ein Ladeplan, der danach fertig wird, ist (auch) fuer den naechsten Tag da
REICHT_S = 7200.0         # so viel spaeter als die Uhrzeit aus dem Signal darf ein vorhandener Wochenplan fertig werden
WEG_S = 24 * 3600.0   # so lange wartet der Merkzettel auf ein Auto, das evcc nicht mehr nennt; danach haelt es das Beenden nicht mehr auf. Vergessen wird nichts: kommt es wieder, wird sein Plan eingeschaltet
ABGELEHNT = (400, 404, 405)   # HTTP: evcc hat nichts uebernommen; nach allem anderen ist es offen
PUFFER_MIN = 30           # so lange vor der ueblichen Abfahrt soll das Auto fertig sein
NAME = re.compile(r'[A-Za-z0-9_.:-]{1,64}')
UHR = re.compile(r'([01][0-9]|2[0-3]):[0-5][0-9]')
TAG = re.compile(r'20[0-9]{2}-[01][0-9]-[0-3][0-9]')
AUTOS_MAX, TAGE_MAX = 12, 10


def ort():
    """die Zeitzone des Hauses (TZ der App)"""
    try:
        return ZoneInfo(os.environ.get('TZ') or 'Europe/Berlin')
    except Exception:
        return ZoneInfo('Europe/Berlin')


def _zahl(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and x == x


# ---- das Signal
def pruefe_signal(autos):
    """-> Fehlertext oder None. autos = {Kennung in evcc: {'tage': {Datum: Bool}, 'um'?: {Datum: 'HH:MM'}}}"""
    if not isinstance(autos, dict) or len(autos) > AUTOS_MAX:
        return 'autos fehlt'
    for k, a in autos.items():
        if not isinstance(k, str) or not NAME.fullmatch(k) or not isinstance(a, dict) or not isinstance(a.get('tage'), dict) or len(a['tage']) > TAGE_MAX:
            return 'Auto unlesbar'
        if not all(isinstance(d, str) and TAG.fullmatch(d) and isinstance(b, bool) for d, b in a['tage'].items()):
            return 'Tage unlesbar'
        for um in (a.get('um', {}), a.get('ab', {})):   # um: aus dem Signal (Wecker, Termin), ab: gelernte Abfahrt
            if not isinstance(um, dict) or not all(d in a['tage'] and isinstance(u, str) and UHR.fullmatch(u) for d, u in um.items()):
                return 'Uhrzeiten unlesbar'
    return None


def tage(d, jetzt):
    """fahrtag.json -> {Auto: {'tage', 'um'}}; {} bei fremder Form oder wenn das Signal aelter als FRISCH_S ist. Wirft nie."""
    try:
        if d.get('fassung') != DATEI_FASSUNG or not -60.0 <= jetzt.timestamp() - dt.datetime.fromisoformat(d['stand']).timestamp() <= FRISCH_S or pruefe_signal(d.get('autos')):
            return {}
        return {k: dict({'tage': dict(a['tage'])}, **{x: dict(a[x]) for x in ('um', 'ab') if a.get(x)}) for k, a in d['autos'].items()}
    except Exception:
        return {}


def anpassen(d):
    """darf die App die Ladeplaene in evcc aendern (Schalter je Haus)? Nur ein ausdrueckliches Ja."""
    return isinstance(d, dict) and d.get('anpassen') is True


def lesen(pfad):
    """-> der Inhalt von fahrtag.json oder {}. Wirft nie."""
    try:
        with open(pfad, encoding='utf-8') as f:
            d = json.loads(f.read(65536))
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def kein_auto(ordner):
    """KEIN_AUTO_V1: Kennungen, die der Nutzer in der Einrichtung als anderes Geraet angekreuzt hat (evcc_geraete.json neben fahrplan.json) -> Menge; leer ohne Datei. Wirft nie."""
    g = lesen(os.path.join(ordner, 'evcc_geraete.json')).get('geraete')
    return set(g) if isinstance(g, dict) else set()


def auftrag(d, jetzt, ab):
    """fahrtag.json -> der Inhalt von fahrplan.json. ab(Auto, Datum) -> gelernte Abfahrt in Stunden oder None; der Stand bleibt der des Signals, damit ein altes nicht jung wird. Leer: autos {}."""
    A = tage(d, jetzt)
    for k, a in A.items():
        for t in [t for t, b in a['tage'].items() if b and t not in a.get('um', {})]:
            h = ab(k, t)
            if h is not None and PUFFER_MIN / 60.0 < h < 24.0:
                m = int(h * 60.0 - PUFFER_MIN) // 5 * 5
                a.setdefault('ab', {})[t] = '%02d:%02d' % (m // 60, m % 60)
    return {'fassung': DATEI_FASSUNG, 'stand': d.get('stand') if A else jetzt.isoformat(), 'anpassen': bool(A) and anpassen(d), 'autos': A}


# ---- Zeiten in evcc
def _zone(r, tz):
    try:
        return ZoneInfo(str(r['tz'])) if r.get('tz') else tz
    except Exception:
        return tz


def naechste(r, jetzt, tz):
    """der naechste Zielzeitpunkt einer Zeile der Wochenplaene, ob sie an ist oder nicht; None, wenn sie keinen hat"""
    try:
        h, m = [int(x) for x in str(r['time']).split(':')[:2]]
        z = _zone(r, tz)
        for t in range(9):
            d = (jetzt.astimezone(z) + dt.timedelta(days=t)).replace(hour=h, minute=m, second=0, microsecond=0)
            if (d.weekday() + 1) % 7 in r['weekdays'] and d.timestamp() > jetzt.timestamp():
                return d
    except Exception:
        pass
    return None


def zeile(r):
    """woran wir eine Zeile wiedererkennen: alles ausser active"""
    return json.dumps({k: v for k, v in r.items() if k != 'active'}, sort_keys=True)


def fahrzeuge(state):
    """/api/state -> {Kennung: {'plaene': [Zeile, ...], 'plan': {soc, time} | None, 'limit'}}; ein Auto mit unlesbaren Wochenplaenen fehlt"""
    vs = state.get('vehicles') if isinstance(state, dict) else None
    if isinstance(vs, list):
        vs = {str(v.get('name')): v for v in vs if isinstance(v, dict)}
    o = {}
    for k, v in (vs if isinstance(vs, dict) else {}).items():
        rp = v.get('repeatingPlans') if isinstance(v, dict) else 0
        rp = [] if rp is None else rp
        if NAME.fullmatch(str(k)) and isinstance(rp, list) and all(isinstance(r, dict) and isinstance(r.get('active'), bool) for r in rp):
            p = v.get('plan')
            o[k] = {'plaene': rp, 'plan': p if isinstance(p, dict) and _zahl(p.get('soc')) and p['soc'] > 0 and isinstance(p.get('time'), str) else None,
                    'limit': v.get('limitSoc') if _zahl(v.get('limitSoc')) and 0 < v['limitSoc'] <= 100 else None}
    return o


def _t(s):
    return dt.datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp()


def _derselbe(p, e):
    """steht in evcc noch unser einmaliger Plan?"""
    try:
        return p is not None and e is not None and int(p['soc']) == int(e['soc']) and abs(_t(p['time']) - _t(e['time'])) < 60.0
    except Exception:
        return False


# ---- Merkzettel Z = {Auto: {'aus': {Zeile: {'bis', 'seit' (angesagt), 'gesendet' (an evcc geschickt), 'steht' (evcc hat es)}}, 'einmal': {soc, time, steht}, 'hand_bis'}}
def abgleich(V, Z, jetzt, tz, luecke=False):
    """Der Merkzettel gegen evcc -> [Auto, an dem jemand von Hand geaendert hat]. 'steht': evcc hat unsere Aenderung bestaetigt. luecke: der Treiber lief laenger nicht, dann war es der Waechter."""
    hand, j = [], jetzt.timestamp()
    for k in list(Z):
        z = Z[k]
        if k not in V:   # evcc startet noch, oder das Auto wurde dort entfernt
            z.setdefault('weg_seit', j)
            continue
        z.pop('weg_seit', None)
        da = {zeile(r): r for r in V[k]['plaene']}
        bis = 0.0
        for s, e in list((z.get('aus') or {}).items()):
            r = da.get(s)
            if r is not None and r['active'] is False and not e.get('gesendet'):
                del z['aus'][s]   # nur angesagt: ausgeschaltet hat ihn ein Mensch
            elif r is not None and r['active'] is False:
                e['steht'] = True
                n = naechste(r, jetzt, tz)   # er kann ueber mehrere Zieltage ausgesetzt sein
                e['bis'] = n.timestamp() if n is not None else e['bis']
            elif e.get('steht') or r is None:   # wieder an, geaendert oder geloescht
                n = naechste(r, jetzt, tz) if r is not None else None
                b = max(e['bis'], n.timestamp() if n is not None else 0.0)
                if not luecke and j < b:
                    bis = max(bis, b)
                del z['aus'][s]
        e = z.get('einmal')
        if e:
            if not e.get('steht') and e.get('alt') and _derselbe(V[k]['plan'], e['alt']):
                e = z['einmal'] = dict(e['alt'], steht=True)   # das Verschieben kam nicht an: drueben steht noch unser voriger
            if _derselbe(V[k]['plan'], e):
                e['steht'] = True
                e.pop('alt', None)
            elif e.get('steht'):
                if not luecke and j < _t(e['time']) and V[k]['plan'] is not None:
                    bis = max(bis, _t(e['time']))   # ein anderer Plan steht da: seiner gilt
                elif j < _t(e['time']):
                    z['fertig_bis'] = _t(e['time'])   # evcc loescht ihn, sobald das Ziel erreicht ist: fuer diesen Tag nicht noch einmal
                z.pop('einmal')
        if bis:
            z['hand_bis'] = max(bis, z.get('hand_bis') or 0.0)
            hand.append(k)
        for f in ('hand_bis', 'fertig_bis'):
            if (z.get(f) or 0.0) <= j:
                z.pop(f, None)
        if not z.get('aus'):
            z.pop('aus', None)
        if not z:
            del Z[k]
    return hand


def _einmal(v, a, jetzt, tz):
    """der einmalige Ladeplan fuer den naechsten Fahrtag ohne Wochenplan -> {soc, time} | None"""
    j = jetzt.timestamp()
    for d in sorted(x for x, b in a['tage'].items() if b):
        u = (a.get('um') or {}).get(d) or (a.get('ab') or {}).get(d)
        vorlage = [r for r in v['plaene'] if _zahl(r.get('soc')) and 0 < r['soc'] <= 100]
        if u is None:   # wie an den anderen Tagen; ein Plan fuer den Abend sagt nicht, wann morgens gefahren wird
            u = next((x for x in (str(r.get('time') or '')[:5] for r in vorlage) if UHR.fullmatch(x) and int(x[:2]) < MITTAG), None)
        if not u or not UHR.fullmatch(u):
            continue
        t = dt.datetime.fromisoformat('%sT%s:00' % (d, u)).replace(tzinfo=tz)
        if not MIN_VORLAUF_S < t.timestamp() - j <= VORLAUF_H * 3600.0:
            continue
        ab = max(jetzt, (t - dt.timedelta(days=1)).replace(hour=MITTAG, minute=0))   # seit dem Mittag davor
        if any(n is not None and n.timestamp() <= t.timestamp() + REICHT_S for n in (naechste(r, ab, tz) for r in v['plaene'] if r['active'])):
            return None   # evcc hat dafuer schon einen Wochenplan
        soc = max(r['soc'] for r in vorlage) if vorlage else v['limit'] or 100   # ohne Ladelimit laedt auch evcc selbst bis 100 %
        return {'soc': int(soc), 'time': dt.datetime.fromtimestamp(t.timestamp(), dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}
    return None


def _faellt_aus(tage, n):
    """braucht niemand den Ladeplan, der zum Zeitpunkt n fertig wird?"""
    return all(tage.get((n + dt.timedelta(days=i)).date().isoformat()) is False for i in ((0, 1) if n.hour >= MITTAG else (0,)))


def ziele(V, W, Z, jetzt, tz):
    """-> {Auto: {'plaene': {Zeile: soll active}, 'einmal': {soc, time} | False (unseren loeschen)}, ...}, nur was sich aendern muss. W = {Auto: {'tage', 'um'?, 'ab'?}} oder {} (alles zurueck). Rein: Z bleibt, wie er ist."""
    o, j = {}, jetzt.timestamp()
    tag_von = lambda p: dt.datetime.fromtimestamp(_t(p['time']), tz).date().isoformat()
    for k, v in V.items():
        a, z = W.get(k), Z.get(k) or {}
        if a is not None and (z.get('hand_bis') or 0.0) > j:
            a = None
        e, P, S = {}, {}, [zeile(r) for r in v['plaene']]
        for r in v['plaene']:
            s, unser = zeile(r), zeile(r) in (z.get('aus') or {})
            n = naechste(r, jetzt, tz)
            weg = a is not None and n is not None and _faellt_aus(a['tage'], n.astimezone(tz))
            if weg and r['active'] and S.count(s) == 1:   # zwei gleiche Zeilen: danach wuesste niemand, welche an war
                P[s] = False
            elif not weg and unser and not r['active']:
                P[s] = True
        if P:
            e['plaene'] = P
        m = z.get('einmal')
        neu = _einmal(dict(v, plaene=[dict(r, active=P.get(zeile(r), r['active'])) for r in v['plaene']]), a, jetzt, tz) if a is not None and not (z.get('fertig_bis') or 0.0) > j else None
        if m and m.get('steht') and neu is None:   # im Zweifel bleibt er: er laedt nur, und evcc verwirft ihn selbst
            if a is not None and a['tage'].get(tag_von(m)) is False:
                e['einmal'] = False
        elif m and m.get('steht') and neu is not None and j < _t(m['time']) < _t(neu['time']) and tag_von(m) != tag_von(neu) and (a['tage'].get(tag_von(m)) is not False):
            pass   # der Plan fuer morgen wartet, bis der von heute fertig ist: evcc kennt je Auto nur einen
        elif neu is not None and not _derselbe(m, neu) or neu is not None and not m.get('steht'):
            if v['plan'] is None or m and _derselbe(v['plan'], m):   # einen fremden Plan ueberschreiben wir nie
                e['einmal'] = neu
        if e:
            o[k] = e
    return o


def bis_wann(V, k, s, jetzt, tz):
    """Zielzeit der ausgesetzten Zeile (Sekunden): so lange gilt ein Handgriff"""
    r = next(r for r in V[k]['plaene'] if zeile(r) == s)
    return naechste(r, jetzt, tz).timestamp()


def ansagen(V, D, Z, jetzt, tz):
    """Was gleich ausgesetzt wird, steht zuerst auf dem Merkzettel ('seit'), damit der Waechter in Home Assistant es kennt, bevor evcc es bekommt. -> True, wenn etwas dazukam."""
    neu = False
    for k in [k for k in Z if k in V]:   # was nur angesagt ist und nicht mehr gewollt, faellt weg: sonst galte spaeter ein Handgriff als unserer
        for s in [s for s, x in (Z[k].get('aus') or {}).items() if not x.get('steht') and (D.get(k) or {}).get('plaene', {}).get(s) is not False]:
            del Z[k]['aus'][s]
        if Z[k].get('einmal') and not Z[k]['einmal'].get('steht') and not (D.get(k) or {}).get('einmal'):
            Z[k].pop('einmal')
        if not Z[k].get('aus'):
            Z[k].pop('aus', None)
        if not Z[k]:
            del Z[k]
    for k, e in D.items():
        for s, an in (e.get('plaene') or {}).items():
            if an is False and s not in (Z.get(k) or {}).get('aus', {}):
                Z.setdefault(k, {}).setdefault('aus', {})[s] = {'bis': bis_wann(V, k, s, jetzt, tz), 'seit': round(jetzt.timestamp(), 3), 'steht': False}
                neu = True
    return neu


def unangesagt(Z):
    """ein Lauf ohne Schalten: was nur angesagt und nie gesendet ist, vom Merkzettel nehmen. -> True, wenn etwas wegfiel"""
    weg = [(k, s) for k, v in Z.items() for s, x in (v.get('aus') or {}).items() if not x.get('steht') and not x.get('gesendet')]
    for k, s in weg:
        del Z[k]['aus'][s]
        if not Z[k]['aus']:
            del Z[k]['aus']
        if not Z[k]:
            del Z[k]
    return bool(weg)


def reif(D, Z, waechter_t):
    """D ohne die Zeilen, deren Ansage der Waechter noch nicht gesehen hat (waechter_t: Zeit seiner letzten Meldung oder None)"""
    o = {}
    for k, e in D.items():
        P = {s: an for s, an in (e.get('plaene') or {}).items()
             if an or waechter_t is not None and waechter_t >= Z.get(k, {}).get('aus', {}).get(s, {}).get('seit', float('inf')) + 5.0}
        n = dict({x: y for x, y in e.items() if x != 'plaene'}, **({'plaene': P} if P else {}))
        if 'plaene' in n or 'einmal' in n:
            o[k] = n
    return o


def schreiben(D, Z, http, state, merken, url):
    """D an evcc. http(Methode, Adresse, Inhalt | None) -> (Code, Text), state() -> /api/state frisch, merken(): Z sichern, bevor etwas hinausgeht. -> [(Auto, Feld, vorher, gesetzt, Fehler | None)]"""
    out = []
    for k, e in sorted(D.items()):
        pf = '%s/api/vehicles/%s/plan' % (url, k)
        if e.get('plaene'):
            f, n = None, len(e['plaene'])
            try:
                v = fahrzeuge(state()).get(k)   # ganz frisch: evcc nimmt nur die ganze Liste, und eine Aenderung von eben darf nicht verloren gehen
                if v is None or not set(e['plaene']) <= {zeile(r) for r in v['plaene']}:
                    raise RuntimeError('die Ladeplaene haben sich gerade geaendert')
                if any(an is False and zeile(r) == s and not r['active'] for s, an in e['plaene'].items() for r in v['plaene']):
                    raise RuntimeError('ein Ladeplan wurde gerade von Hand ausgeschaltet')
                frisch = [Z[k]['aus'][s] for s, an in e['plaene'].items() if not an and not Z[k]['aus'][s].get('gesendet')]
                for x in frisch:
                    x['gesendet'] = True
                merken()
                L = [dict(r, active=e['plaene'].get(zeile(r), r['active'])) for r in v['plaene']]
                c, txt = http('POST', pf + '/repeating', json.dumps(L))
                if c in ABGELEHNT:   # klar abgelehnt, evcc hat nichts von uns; nur eine verlorene Antwort bleibt als gesendet stehen
                    for x in frisch:
                        x.pop('gesendet')
                if c != 200:
                    raise RuntimeError('HTTP %s' % c)
                a = json.loads(txt)
                a = a['result'] if isinstance(a, dict) and set(a) == {'result'} else a
                kurz = lambda M: [(sorted(r.get('weekdays') or []), r.get('time'), r.get('soc'), r.get('active')) for r in M]
                if kurz(a) != kurz(L):
                    raise RuntimeError('evcc bestaetigt die Plaene nicht')
                for s, an in e['plaene'].items():
                    if an:
                        Z.get(k, {}).get('aus', {}).pop(s, None)
                    else:
                        Z[k]['aus'][s]['steht'] = True
            except Exception as x:
                f = ('%s' % x)[:80]
            an = all(e['plaene'].values())
            out.append((k, 'wochenplan', None if n == 1 else n, 'wieder an' if an else 'ausgesetzt' if not any(e['plaene'].values()) else 'angepasst', f))
        if 'einmal' in e:
            f, w = None, e['einmal']
            try:
                v = fahrzeuge(state()).get(k)
                if v is None or v['plan'] is not None and not _derselbe(v['plan'], Z.get(k, {}).get('einmal')):
                    raise RuntimeError('in evcc steht jetzt ein anderer Plan')
                alt = Z.get(k, {}).get('einmal')
                if w is not False:
                    Z.setdefault(k, {})['einmal'] = dict(w, steht=False, **({'alt': {x: alt[x] for x in ('soc', 'time')}} if alt else {}))
                merken()
                c, _x = http('DELETE', pf + '/soc', None) if w is False else http('POST', '%s/soc/%d/%s' % (pf, w['soc'], w['time']), None)
                if c != 200:
                    raise RuntimeError('HTTP %s' % c)
                if w is False:
                    Z.get(k, {}).pop('einmal', None)
                else:
                    Z[k]['einmal']['steht'] = True
                    Z[k]['einmal'].pop('alt', None)
            except Exception as x:
                f = ('%s' % x)[:80]
            out.append((k, 'einmaliger Plan', None, 'geloescht' if w is False else '%d %%' % w['soc'], f))
        if k in Z and not Z[k].get('aus'):
            Z[k].pop('aus', None)
        if k in Z and not Z[k]:
            del Z[k]
        merken()
    return out


def falsch(V, D):
    """nach dem Schreiben: was in evcc nicht steht, wie D es will -> [Text]"""
    o = []
    for k, e in D.items():
        v = V.get(k) or {'plaene': [], 'plan': None}
        if e.get('plaene') and {s: e['plaene'][s] for s in e['plaene']} != {zeile(r): r['active'] for r in v['plaene'] if zeile(r) in e['plaene']}:
            o.append('Wochenplan steht nicht wie gewollt')
        if 'einmal' in e and not (v['plan'] is None if e['einmal'] is False else _derselbe(v['plan'], e['einmal'])):
            o.append('einmaliger Plan steht nicht wie gewollt')
    return o


def offen(Z, j=None):
    """ist in evcc noch ein Wochenplan von uns ausgesetzt? Der einmalige Plan vergeht von selbst. j (jetzt, s): ein Auto, das evcc laenger als WEG_S nicht nennt, zaehlt nicht mehr"""
    return any(isinstance(z, dict) and not (j is not None and j - z.get('weg_seit', j) > WEG_S) and any(x.get('gesendet') for x in (z.get('aus') or {}).values()) for z in Z.values())


def waechter_felder(Z):
    """was der Waechter in Home Assistant zuruecknehmen muss, wenn die App ausfaellt: {'fahrplan_<Auto>': [Zeile als Objekt, ...]}; der einmalige Plan vergeht von selbst"""
    return {'fahrplan_%s' % k: [json.loads(s) for s in sorted(z['aus'])] for k, z in sorted((Z if isinstance(Z, dict) else {}).items()) if isinstance(z, dict) and z.get('aus')}


def selbsttest():
    n = [0, 0]

    def ck(b, t):
        n[0 if b else 1] += 1
        if not b:
            print('FEHL ' + t)
    TZ = ZoneInfo('Europe/Berlin')
    at = lambda s: dt.datetime.fromisoformat(s).replace(tzinfo=TZ)

    class E(object):   # evcc, wie am 27.12.2026 gemessen
        def __init__(self, plaene=(), plan=None, limit=None):
            self.v = {'a': {'repeatingPlans': [dict(p) for p in plaene] or None, 'plan': plan, 'limitSoc': limit}}
            self.post, self.kaputt, self.vor = [], False, None

        def state(self):
            if self.vor:
                f, self.vor = self.vor, None
                f()
            return json.loads(json.dumps({'vehicles': self.v}))

        def http(self, m, u, b):
            self.post.append((m, u.split('/api/')[1], b))
            if self.kaputt:
                return self.kaputt, ''
            if u.endswith('/repeating'):
                self.v['a']['repeatingPlans'] = [{x: r[x] for x in ('weekdays', 'time', 'soc', 'active')} for r in json.loads(b)]
                return 200, json.dumps(self.v['a']['repeatingPlans'])
            if m == 'DELETE':
                self.v['a']['plan'] = None
                return 200, '{}'
            s, t = u.split('/')[-2:]
            self.v['a']['plan'] = {'soc': int(s), 'time': t}
            return 200, json.dumps(self.v['a']['plan'])
    WO = {'weekdays': [1, 2, 3, 4, 5], 'time': '07:00', 'soc': 80, 'active': True}

    def lauf(e, Z, W, jetzt, w=0.0, luecke=False):   # zwei Laeufe des Treibers, dazwischen meldet sich der Waechter (w: so viel spaeter; None nie)
        h = []
        for i in range(2):
            t = jetzt + dt.timedelta(seconds=60 * i)
            V = fahrzeuge(e.state())
            h += abgleich(V, Z, t, TZ, luecke and not i)
            D = ziele(V, W, Z, t, TZ)
            ansagen(V, D, Z, t, TZ)
            D = reif(D, Z, None if w is None else t.timestamp() - 10.0 + w)
            schreiben(D, Z, e.http, e.state, lambda: None, 'http://x:7070')
        return h
    an = lambda e: [r['active'] for r in e.v['a']['repeatingPlans'] or []]
    so = at('2026-12-27T20:00')   # Sonntag
    nein, ja = ({'a': {'tage': {'2026-12-28': b}}} for b in (False, True))
    e, Z = E([WO]), {}
    lauf(e, Z, nein, so)
    ck(an(e) == [False] and len(e.post) == 1, 'faehrt nicht: ausgesetzt, ein Aufruf')
    ck(waechter_felder(Z) == {'fahrplan_a': [{'weekdays': [1, 2, 3, 4, 5], 'time': '07:00', 'soc': 80}]}, 'der Waechter kennt die Zeile')
    lauf(e, Z, nein, so + dt.timedelta(hours=1))
    ck(len(e.post) == 1, 'bleibt so: kein weiterer Aufruf')
    lauf(e, Z, nein, at('2026-12-28T07:01'))
    ck(an(e) == [True] and Z == {}, 'nach der Zielzeit wieder an, Merkzettel leer')
    for W, t in (({}, 'Signal fehlt'), (ja, 'faehrt doch'), ({'a': {'tage': {}}}, 'unklar')):
        e, Z = E([WO]), {}
        lauf(e, Z, nein, so)
        lauf(e, Z, W, so + dt.timedelta(hours=2))
        ck(an(e) == [True] and Z == {} and e.v['a']['plan'] is None, t + ': wieder an')
    e, Z = E([WO]), {}
    lauf(e, Z, nein, so, w=None)
    ck(an(e) == [True] and not e.post, 'ohne Meldung des Waechters setzt die App nichts aus')
    e, Z = E([WO]), {}
    V = fahrzeuge(e.state()); D = ziele(V, nein, Z, so, TZ); ansagen(V, D, Z, so, TZ)
    ck(reif(D, Z, so.timestamp() + 4.0) == {} and reif(D, Z, so.timestamp() + 5.0) != {}, 'erst ansagen, dann aussetzen')
    e, Z = E([WO, dict(WO, weekdays=[6], active=False), dict(WO, time='11:00', soc=90)]), {}
    lauf(e, Z, nein, so)
    ck(an(e) == [False, False, False], 'alle Zeilen des Tages aus, die des Menschen bleibt aus')
    lauf(e, Z, {}, so + dt.timedelta(hours=1))
    ck(an(e) == [True, False, True], 'zurueck kommt nur, was die App ausgesetzt hat')
    # Hand
    e, Z = E([WO, dict(WO, time='11:00')]), {}
    lauf(e, Z, nein, so)
    e.v['a']['repeatingPlans'][0]['active'] = True
    h = lauf(e, Z, nein, so + dt.timedelta(hours=1))
    ck(h == ['a'] and an(e) == [True, True], 'von Hand wieder an: gilt, und die andere Zeile kommt zurueck')
    lauf(e, Z, nein, so + dt.timedelta(hours=3))
    ck(an(e) == [True, True], 'die Hand gilt bis zur Zielzeit')
    lauf(e, Z, {'a': {'tage': {'2026-12-29': False}}}, at('2026-12-28T12:05'))
    ck(an(e) == [False, False], 'danach gilt wieder das Signal')
    e, Z = E([WO]), {}
    lauf(e, Z, nein, so)
    e.v['a']['repeatingPlans'][0]['soc'] = 100
    lauf(e, Z, nein, so + dt.timedelta(hours=1))
    ck(e.v['a']['repeatingPlans'][0] == dict(WO, soc=100, active=False), 'geaenderte Zeile, die der Mensch aus liess, bleibt aus: seine')
    e, Z = E([WO]), {}
    lauf(e, Z, nein, so)
    e.v['a']['repeatingPlans'][0]['active'] = True
    ck(lauf(e, Z, nein, so + dt.timedelta(hours=1), luecke=True) == [] and an(e) == [False], 'nach einer Laufluecke war es der Waechter, keine Hand')
    e, Z = E([WO]), {}
    V = fahrzeuge(e.state()); D = ziele(V, nein, Z, so, TZ); ansagen(V, D, Z, so, TZ)
    e.vor = lambda: e.v['a']['repeatingPlans'].append(dict(WO, time='05:00'))
    schreiben(D, Z, e.http, e.state, lambda: None, 'http://x')
    ck([r['time'] for r in e.v['a']['repeatingPlans']] == ['07:00', '05:00'] and an(e) == [False, True], 'eine Zeile, die eben dazukam, geht nicht verloren')
    e.vor = lambda: e.v['a']['repeatingPlans'].pop(0)
    r = schreiben({'a': {'plaene': {zeile(WO): True}}}, Z, e.http, e.state, lambda: None, 'http://x')
    ck(r[0][4] and len(e.post) == 1, 'eben geloeschte Zeile: nichts geschrieben')
    e, Z = E([WO]), {}
    e.kaputt = 400
    lauf(e, Z, nein, so)
    ck(an(e) == [True] and Z['a']['aus'][zeile(WO)]['steht'] is False and not offen(Z), 'evcc lehnt ab: der Merkzettel weiss, dass es nicht steht und nichts von uns drueben ist')
    e.kaputt = False
    ck(lauf(e, Z, nein, so + dt.timedelta(minutes=5)) == [] and an(e) == [False], 'der naechste Lauf holt es nach, keine Hand')
    # nur Angesagtes gehoert nicht uns (Gegenleser 27.12.2026)
    aus_ = dict(WO, active=False)
    for was, W2 in (('das Signal kippt', ja), ('das Signal fehlt', {})):
        e, Z = E([WO]), {}
        lauf(e, Z, nein, so, w=None)
        ck(waechter_felder(Z) and not offen(Z), 'angesagt, nicht gesendet: evcc traegt nichts von uns')
        lauf(e, Z, W2, so + dt.timedelta(minutes=5))
        ck(Z == {}, was + ': die Ansage faellt weg')
    e, Z = E([WO]), {}
    lauf(e, Z, nein, so, w=None)
    e.v['a']['repeatingPlans'][0]['active'] = False
    lauf(e, Z, nein, so + dt.timedelta(minutes=5))
    lauf(e, Z, ja, so + dt.timedelta(minutes=10))
    ck(an(e) == [False] and Z.get('a', {}).get('aus') is None and not any('repeating' in p[1] for p in e.post), 'nach der Ansage von Hand ausgeschaltet: bleibt aus')
    e, Z = E([WO]), {}
    V = fahrzeuge(e.state()); D = ziele(V, nein, Z, so, TZ); ansagen(V, D, Z, so, TZ)
    e.vor = lambda: e.v['a']['repeatingPlans'][0].update(active=False)
    schreiben(D, Z, e.http, e.state, lambda: None, 'http://x')
    lauf(e, Z, ja, so + dt.timedelta(minutes=10))
    ck(an(e) == [False] and not any('repeating' in p[1] for p in e.post), 'eben erst von Hand ausgeschaltet: bleibt aus')
    e, Z = E([WO]), {}
    V = fahrzeuge(e.state()); D = ziele(V, nein, Z, so, TZ); ansagen(V, D, Z, so, TZ)
    stand = []
    schreiben(D, Z, e.http, e.state, lambda: stand.append((len(e.post), json.loads(json.dumps(Z)))), 'http://x')
    ck(stand[0][0] == 0 and stand[0][1]['a']['aus'][zeile(WO)]['gesendet'] is True, 'gemerkt, bevor es hinausgeht')
    Z = stand[0][1]   # die App stirbt gleich nach dem Senden
    lauf(e, Z, ja, so + dt.timedelta(minutes=10))
    ck(an(e) == [True] and Z == {}, 'Absturz nach dem Senden: es war unserer, wieder an')
    e, Z = E([WO]), {}
    V = fahrzeuge(e.state()); D = ziele(V, nein, Z, so, TZ); ansagen(V, D, Z, so, TZ)
    G_ = {'a': {'aus': {'x': {'gesendet': True, 'steht': False}, 'y': {'steht': True}}, 'einmal': {'steht': False}}}
    G0 = json.loads(json.dumps(G_))
    ck(unangesagt(Z) is True and Z == {} and unangesagt(Z) is False and unangesagt(G_) is False and G_ == G0, 'ohne Schalten faellt nur weg, was nie gesendet wurde')
    e, Z = E([WO, WO]), {}
    lauf(e, Z, nein, so)
    ck(not e.post, 'zwei gleiche Zeilen: keine wird angefasst')
    # Ladeplan fuer den Abend
    AB = dict(WO, weekdays=[0, 1, 2, 3, 4], time='23:00')
    for mo, soll in ((True, [True]), (None, [True]), (False, [False])):
        e, Z = E([AB]), {}
        lauf(e, Z, {'a': {'tage': dict({'2026-12-27': False}, **({} if mo is None else {'2026-12-28': mo}))}}, so)
        ck(an(e) == soll and e.v['a']['plan'] is None, 'abends fertig, heute frei, morgen %s' % mo)
    e, Z = E([dict(AB, weekdays=[3])]), {}
    lauf(e, Z, ja, so)
    ck(e.v['a']['plan'] is None, 'die Uhrzeit eines Abendplans ist keine Abfahrt')
    # einmaliger Plan
    di = at('2026-12-25T20:00')   # Freitag
    sa = {'a': {'tage': {'2026-12-26': True}, 'ab': {'2026-12-26': '08:30'}}}
    e, Z = E([WO]), {}
    lauf(e, Z, sa, di)
    ck(e.v['a']['plan'] == {'soc': 80, 'time': '2026-12-26T07:30:00Z'} and an(e) == [True] and len(e.post) == 1, 'faehrt am Samstag: einmaliger Plan bis zur Abfahrt')
    lauf(e, Z, dict(a=dict(sa['a'], um={'2026-12-26': '06:00'})), di)
    ck(e.v['a']['plan']['time'] == '2026-12-26T05:00:00Z', 'die Zeit aus dem Signal geht vor')
    lauf(e, Z, {'a': {'tage': {'2026-12-26': False}}}, di)
    ck(e.v['a']['plan'] is None and Z == {}, 'doch nicht: unser Plan ist weg')
    e, Z = E([WO]), {}
    lauf(e, Z, sa, di)
    for W, t in (({}, at('2026-12-26T02:00')), ({'a': {'tage': {}}}, at('2026-12-26T05:00')), (sa, at('2026-12-26T08:16')), (sa, at('2026-12-26T08:28'))):
        lauf(e, Z, W, t)
        ck(e.v['a']['plan'] is not None and len(e.post) == 1, 'im Zweifel und kurz vor dem Ziel bleibt der einmalige Plan (%s)' % t)
    e, Z = E([WO]), {}
    lauf(e, Z, {'a': {'tage': {'2026-12-28': True}, 'um': {'2026-12-28': '04:30'}}}, so)
    ck(e.v['a']['plan'] == {'soc': 80, 'time': '2026-12-28T03:30:00Z'}, 'der Wochenplan wird erst lange nach dem Wecker fertig: ein einmaliger davor')
    e, Z = E([dict(WO, weekdays=[0, 1])]), {}
    lauf(e, Z, {'a': {'tage': {'2026-12-28': True}, 'ab': {'2026-12-28': '08:30'}}}, at('2026-12-27T05:00'))
    ck(not e.post, 'der Wochenplan von heute verdeckt den von morgen nicht')
    e, Z = E([dict(WO, weekdays=[0])]), {}
    lauf(e, Z, {'a': {'tage': {'2026-12-28': True}, 'ab': {'2026-12-28': '08:30'}}}, at('2026-12-27T05:00'))
    ck(len(e.post) == 1, 'der Wochenplan nur fuer heute ist keiner fuer morgen')
    fremd = {'soc': 60, 'time': '2026-12-26T10:00:00Z'}
    e, Z = E([WO], plan=fremd), {}
    lauf(e, Z, sa, di)
    ck(e.v['a']['plan'] == fremd and not e.post, 'einen fremden Plan ueberschreibt die App nie')
    e, Z = E([WO]), {}
    lauf(e, Z, sa, di)
    e.v['a']['plan'] = fremd
    ck(lauf(e, Z, sa, di) == ['a'] and e.v['a']['plan'] == fremd and lauf(e, Z, {}, di) == [] and e.v['a']['plan'] == fremd, 'von Hand geaendert: seiner bleibt')
    e, Z = E([WO]), {}
    lauf(e, Z, sa, di)
    e.v['a']['plan'] = None
    lauf(e, Z, sa, di + dt.timedelta(hours=5))
    ck(e.v['a']['plan'] is None and len(e.post) == 1, 'Ziel erreicht oder von Hand geloescht: fuer diesen Tag nicht noch einmal')
    e, Z = E([WO]), {}
    lauf(e, Z, ja, so)
    ck(not e.post, 'faehrt und der Wochenplan steht: nichts zu tun')
    e, Z = E([], limit=70), {}
    lauf(e, Z, sa, di)
    ck(e.v['a']['plan']['soc'] == 70, 'ohne Wochenplan bis zum Ladelimit')
    e, Z = E([]), {}
    lauf(e, Z, sa, di)
    ck(e.v['a']['plan']['soc'] == 100, 'ohne Ladelimit voll, wie evcc selbst')
    e = E([WO])
    ck(ziele(fahrzeuge(e.state()), sa, {}, at('2026-12-26T08:20'), TZ) == {} and ziele(fahrzeuge(e.state()), {'a': {'tage': {'2026-12-28': True}, 'ab': {'2026-12-28': '05:00'}}}, {}, at('2026-12-26T08:20'), TZ) == {}, 'zu knapp oder zu weit weg')
    # Zeit
    ck(naechste(dict(WO, weekdays=[0], time='02:30'), at('2027-03-27T12:00'), TZ).date().isoformat() == '2027-03-28' and naechste(WO, at('2026-12-25T07:00'), TZ) == at('2026-12-28T07:00'), 'Sonntag ist 0, Zeitumstellung, genau zur Zielzeit zaehlt der naechste')
    ck(naechste(dict(WO, tz='America/New_York'), so, TZ).astimezone(TZ).hour == 13 and naechste(dict(WO, weekdays=[]), so, TZ) is None and naechste({'time': 'x', 'weekdays': [1]}, so, TZ) is None, 'Zeitzone der Zeile, leere und kaputte Zeile')
    ck(fahrzeuge({'vehicles': {'a': {'repeatingPlans': 'x'}, 'b/../c': {'repeatingPlans': []}, 'd': {}}}) == {'d': {'plaene': [], 'plan': None, 'limit': None}}, 'Unlesbares und fremde Namen fehlen')
    Z = {'a': {'aus': {zeile(WO): {'bis': 9e9, 'seit': 1.0, 'steht': True}}}}
    ck(abgleich({}, Z, so, TZ) == [] and Z['a']['aus'], 'evcc kennt das Auto gerade nicht: der Merkzettel bleibt')
    Z['a']['aus'][zeile(WO)]['gesendet'] = True
    of = lambda h: offen(Z, so.timestamp() + 3600.0 * h)
    ck(of(23) and not of(25) and offen(Z), 'nach einem Tag ohne das Auto haelt es das Beenden nicht mehr auf')
    e = E([dict(WO, active=False)])
    lauf(e, Z, {}, so + dt.timedelta(days=4))
    ck(an(e) == [True] and Z == {}, 'kommt das Auto nach Tagen wieder, wird sein Plan eingeschaltet')
    Z = {'a': {'aus': {zeile(WO): {'bis': 9e9, 'seit': 1.0, 'gesendet': True, 'steht': True}}}}
    V = fahrzeuge(E([dict(WO, active=False)]).state())
    for h, W in ((0, {}), (20, V), (30, {})):
        abgleich(W, Z, so + dt.timedelta(hours=h), TZ)
    ck(of(50), 'war das Auto zwischendurch da, zaehlt der Tag von vorn')
    # mehrere freie Tage und mehrere Fahrtage nacheinander
    e, Z = E([WO]), {}
    frei = {'a': {'tage': {'2026-12-28': False, '2026-12-29': False}}}
    lauf(e, Z, frei, so)
    lauf(e, Z, frei, at('2026-12-28T08:00'))
    ck(an(e) == [False] and len(e.post) == 1, 'auch am zweiten freien Tag ausgesetzt')
    e.v['a']['repeatingPlans'][0]['active'] = True
    h = lauf(e, Z, frei, at('2026-12-28T20:00'))
    lauf(e, Z, frei, at('2026-12-29T06:50'))
    ck(h == ['a'] and an(e) == [True] and len(e.post) == 1, 'von Hand wieder an am zweiten freien Tag: gilt bis zur naechsten Zielzeit')
    e, Z = E([WO, dict(WO, time='11:00')]), {}
    lauf(e, Z, frei, so)
    lauf(e, Z, frei, at('2026-12-28T12:00'))
    e.v['a']['repeatingPlans'][0].update(active=True, soc=100)
    ck(lauf(e, Z, frei, at('2026-12-28T20:00')) == ['a'] and an(e) == [True, True], 'ebenso geaendert und wieder an')
    e, Z = E([WO]), {}
    lauf(e, Z, frei, so)
    e.v['a']['repeatingPlans'][0]['active'] = True
    ck(lauf(e, Z, frei, at('2026-12-28T07:30')) == ['a'] and an(e) == [True], 'ebenso, wenn dazwischen die Zielzeit lag')
    zwei = lambda **k: {'a': {'tage': dict({'2026-12-26': True, '2026-12-27': True}, **k), 'um': {'2026-12-26': '08:30', '2026-12-27': '08:30'}}}
    for W, t in ((zwei(), 'kurz vor dem Ziel'), ({'a': {'tage': {'2026-12-27': True}, 'um': {'2026-12-27': '08:30'}}}, 'heute unklar geworden')):
        e, Z = E([]), {}
        lauf(e, Z, zwei(), at('2026-12-25T20:00'))
        lauf(e, Z, W, at('2026-12-26T08:18'))
        ck(e.v['a']['plan']['time'] == '2026-12-26T07:30:00Z' and len(e.post) == 1, 'der Plan fuer morgen verdraengt den von heute nicht (%s)' % t)
    lauf(e, Z, zwei(), at('2026-12-26T08:35'))
    ck(e.v['a']['plan']['time'] == '2026-12-27T07:30:00Z', 'ein abgelaufener, den evcc noch zeigt (Auto nicht angesteckt), haelt den fuer morgen nicht auf')
    e, Z = E([]), {}
    lauf(e, Z, zwei(), at('2026-12-25T20:00'))
    e.v['a']['plan'] = None   # evcc loescht ihn, sobald das Ziel erreicht ist
    lauf(e, Z, zwei(), at('2026-12-26T08:35'))
    ck(e.v['a']['plan'] and e.v['a']['plan']['time'] == '2026-12-27T07:30:00Z', 'danach kommt der fuer morgen')
    e, Z = E([]), {}
    lauf(e, Z, zwei(), at('2026-12-25T20:00'))
    lauf(e, Z, {'a': {'tage': {'2026-12-26': False, '2026-12-27': True}, 'um': {'2026-12-27': '08:30'}}}, at('2026-12-26T06:00'))
    ck(e.v['a']['plan']['time'] == '2026-12-27T07:30:00Z', 'faehrt heute klar nicht: gleich der fuer morgen')
    e, Z = E([]), {}
    lauf(e, Z, zwei(), at('2026-12-25T20:00'))
    lauf(e, Z, {'a': {'tage': {'2026-12-26': True}, 'um': {'2026-12-26': '06:30'}}}, at('2026-12-25T21:00'))
    ck(e.v['a']['plan']['time'] == '2026-12-26T05:30:00Z', 'andere Uhrzeit am selben Tag: der Plan wandert mit')
    lauf(e, Z, {'a': {'tage': {'2026-12-26': True}, 'um': {'2026-12-26': '09:00'}}}, at('2026-12-25T22:00'))
    ck(e.v['a']['plan']['time'] == '2026-12-26T08:00:00Z', 'auch auf spaeter')
    e, Z = E([]), {}
    lauf(e, Z, {'a': {'tage': {'2026-12-26': True}, 'um': {'2026-12-26': '08:30'}}}, at('2026-12-25T06:00'))
    lauf(e, Z, {'a': {'tage': {'2026-12-25': True, '2026-12-26': True}, 'um': {'2026-12-25': '17:00', '2026-12-26': '08:30'}}}, at('2026-12-25T10:00'))
    ck(e.v['a']['plan']['time'] == '2026-12-25T16:00:00Z', 'heute kommt eine fruehere Fahrt dazu: sie geht vor')
    # evcc hat uebernommen, meldet aber einen Fehler
    e, Z = E([WO]), {}
    http, e.http = e.http, lambda *x: (http(*x), (500, ''))[1]
    lauf(e, Z, nein, so)
    e.http = http
    lauf(e, Z, {}, so + dt.timedelta(hours=1))
    ck(an(e) == [True], 'Fehler gemeldet, aber ausgesetzt: geht trotzdem zurueck')
    for c in (400, 500):
        e, Z = E([]), {}
        lauf(e, Z, zwei(), at('2026-12-25T20:00'))
        e.kaputt, W = c, {'a': {'tage': {'2026-12-26': True}, 'um': {'2026-12-26': '06:30'}}}
        lauf(e, Z, W, at('2026-12-25T21:00'))
        e.kaputt = False
        lauf(e, Z, W, at('2026-12-25T21:05'))
        ck(e.v['a']['plan']['time'] == '2026-12-26T05:30:00Z' and Z['a'] == {'einmal': {'soc': 100, 'time': '2026-12-26T05:30:00Z', 'steht': True}}, 'Verschieben kam nicht an (%s): der alte bleibt unserer, danach klappt es' % c)
    # Signal
    d = lambda **k: dict({'fassung': DATEI_FASSUNG, 'stand': so.isoformat(), 'autos': {'db:1': {'tage': {'2026-12-28': True}, 'um': {'2026-12-28': '06:15'}}}}, **k)
    ck(tage(d(), so) == {'db:1': {'tage': {'2026-12-28': True}, 'um': {'2026-12-28': '06:15'}}}, 'Signal gelesen')
    ck(tage(d(), so + dt.timedelta(seconds=FRISCH_S + 1)) == {} and tage(d(fassung='x'), so) == {} and tage(None, so) == {} and tage(d(autos={'a': {'tage': {'morgen': True}}}), so) == {} and tage(d(autos={'a': {'tage': {'2026-12-28': 1}}}), so) == {}, 'altes, fremdes und kaputtes Signal: unklar')
    a = auftrag(d(anpassen=True, autos={'a': {'tage': {'2026-12-28': True, '2026-12-29': True, '2026-12-30': False}, 'um': {'2026-12-29': '05:00'}}}), so + dt.timedelta(minutes=20), lambda k, t: 7.66)
    ck(a['autos']['a']['ab'] == {'2026-12-28': '07:05'} and a['stand'] == so.isoformat() and anpassen(a) and tage(a, so) == a['autos'], 'Auftrag: gelernte Abfahrt nur, wo das Signal keine Uhrzeit nennt, mit dem Stand des Signals (%s)' % a)
    a = auftrag(d(anpassen=True), so + dt.timedelta(hours=2), lambda k, t: None)
    ck(a['autos'] == {} and not anpassen(a), 'altes Signal: leerer Auftrag')
    ck(anpassen({'anpassen': True}) and not anpassen({'anpassen': 'ja'}) and not anpassen({}) and not anpassen(None), 'nur ein ausdrueckliches Ja')
    e, Z = E([WO]), {}
    V = fahrzeuge(e.state()); D = ziele(V, nein, Z, so, TZ)
    ck(falsch(V, D) and not falsch({'a': {'plaene': [dict(WO, active=False)], 'plan': None}}, D), 'Zuruecklesen erkennt, was nicht steht')
    print('%s SELBSTTEST: %d ok, %d FEHL' % (FASSUNG, n[0], n[1]))
    return 1 if n[1] else 0


if __name__ == '__main__':
    if '--selbsttest' in sys.argv:
        sys.exit(selbsttest())
    print(__doc__)
    sys.exit(2)
