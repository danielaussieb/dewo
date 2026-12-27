#!/usr/bin/env python3
# -*- coding: ascii -*-
"""basis.pv_faktor -- PV_FAKTOR_APP_V1 (22.12.2026, BAU_2026-12-70_PREIS_PV Abschn. 5): liegt die PV-Prognose dauerhaft zu hoch, lernt die App das selbst --
auch wenn ein Haus nur eine Stundenkurve hat (eigene Prognose, evcc, Solcast) und die HA-Vorlage sensor.pv_faktor_7_tage fehlt.

Regel wie die Vorlage des Referenzstandorts (pv_faktor_7t.yaml): Summe gemessen / Summe vorhergesagt der letzten 7 vollen Tage, hoechstens 1,0 (eine Prognose
anheben ist die gefaehrliche Richtung). Vorhergesagt = der ganze Folgetag aus der rohen 48-h-Reihe (Attribut tage, vor dem Faktor), der letzte Stand vor
Mitternacht. Gemessen = die Rolle pv.heute_kwh. Erst ab MIN_TAGE vollen Tagen; vorher steht 1,0 mit 'lernt noch' im Status, der Plan rechnet wie bisher.
Ein Tag zaehlt nur mit Prognose vom Vortag und einer Messung nach der letzten Sonnenstunde der Prognose. Andere Quelle oder andere Module -> von vorn.
Abregelung (PV_ABGEREGELT_V1, 22.12.2026): regelt der Wechselrichter ab (Einspeisegrenze, Nulleinspeisung), misst er weniger, als die Sonne hergibt; der Faktor sank,
der Plan erwartete weniger und nutzte weniger. Solche Stunden zaehlen jetzt in Messung UND Prognose nicht. Erkannt an der Leistung am Hausanschluss, waehrend
die PV liefert und der Akku nichts mehr nimmt (oder keiner da ist): sie steht mindestens die halbe Stunde an ihrer Obergrenze (Einspeisegrenze) oder bei null. Null
gilt nur in einem Haus, das nicht laenger einspeist (SPEIST_EIN_V1: je eine halbe Stunde an zwei Tagen): sonst haelt dort ein geregelter Verbraucher (Heizstab, Wallbox mit Sonnenstrom) das Netz bei null. Eine
abgeregelte Stunde sagt nur, wie viel Sonne es mindestens gab; sie zaehlt nur mit, wo das ueber dem Rest des Tages liegt. Bleibt weniger als REST_ANTEIL der
Tagesprognose, zaehlt der Tag nicht. Attribute abgeregelt_heute und abgeregelt_kwh fuer den Verteiler.
Ein Tag, dessen Prognose geschaetzt war (Attribut pv_ersatz der 48-h-Reihe, basis/pv_letzte.py), zaehlt nicht.
Grenze: haelt ein Akku das Netz bei null und steigt am Spaetnachmittag kaum noch, gilt die letzte Sonnenstunde manchmal als abgeregelt; im Modell hob das den Faktor um
hoechstens 0,013. Regelt eine Anlage fast den ganzen Tag ab, lernt sie nichts und rechnet mit 1,0.
Grenze: hat ein Haus mit geregeltem Heizstab seit SPEIST_EIN_TAGE nicht mehr eingespeist, gilt null dort wieder als abgeregelt.
Grenze: bremst allein die Ladeleistung des Akkus (Nulleinspeisung, Akku noch nicht voll), ist das von aussen nicht zu sehen; es zaehlt weiter mit.
Grenze: springt der Plan einen Tag auf eine andere Quelle, zaehlt dieser Tag mit.
Rein, ohne Netz und Dateien; start.py ruft an und legt ab. Kein Aufrufer am Referenzstandort (die Vorlage lebt dort)."""
import datetime as _dt
import hashlib
import json
import math
import re
import sys

FASSUNG = 'PV_FAKTOR_APP_V2'
EID = 'sensor.pv_faktor_7_tage'
TAGE = 7            # wie die Vorlage
MIN_TAGE = 3        # ein einzelner trueber Tag ist kein Muster
ALT_TAGE = 14       # ein aelterer Tag sagt nichts mehr ueber die Prognose von heute
AB_STUNDE = 10      # davor kann ein Zaehler noch den Stand von gestern tragen (schlafender Wechselrichter, Neustart)
PROG_MIN_KWH = 0.1
IST_MAX_KWH = 300.0
SONNE_ANTEIL = 0.05
EINGEFROREN_H = 3    # so lange vor der letzten Sonnenstunde darf der Zaehler schon stehen
ABR_PV_W = 300.0     # darunter ist nichts abzuregeln
ABR_NULL_W = 75.0    # Nulleinspeisung: so nah an 0 haelt der Regler den Hausanschluss
SPEIST_EIN_TAGE = 120   # so lange gilt: dieses Haus speist ein, hat also keine Nulleinspeisung
ABR_BAND = 0.02      # Einspeisegrenze: so eng liegen die Werte an der Obergrenze
ABR_MIN_N = 6        # so viele Messungen der Stunde liegen an der Grenze (Takt 5 min: die halbe Stunde)
ABR_RAND_N = 2       # die Stunde davor und danach geht schon mit so vielen mit: dort begann oder endete die Abregelung
AKKU_VOLL_PCT = 99.0   # die letzten Prozent laedt er oft noch mit dem ganzen Ueberschuss
AKKU_STEHT_PCT = 0.5   # so nah am hoechsten Ladestand des Tages ...
AKKU_STEHT_MIN = 60    # ... und so lange dort: der Akku nimmt nichts mehr (eigene Obergrenze unter 99 %). Kuerzer ist es nur langsames Laden
AKKU_HUB_PCT = 5.0     # um so viel muss er heute gestiegen sein, bevor sein Hoechststand eine Obergrenze sein kann
WR_BAND = 0.01         # die PV steht an ihrer eigenen hoechsten Leistung: der Wechselrichter ist zu klein, das ist dauerhaft und bleibt im Faktor
REST_ANTEIL = 0.3
IN_W = {'W': 1.0, 'kW': 1000.0, 'MW': 1e6}
IN_KWH = {'kWh': 1.0, 'Wh': 0.001, 'MWh': 1000.0}


def _zahl(x):
    try:
        v = float(x)
        return v if math.isfinite(v) else None
    except (TypeError, ValueError):
        return None


def _zeit(x):
    try:
        t = _dt.datetime.fromisoformat(str(x).replace('Z', '+00:00'))
        return t if t.tzinfo else None
    except ValueError:
        return None


def _kennwerte(k):
    """PV_WR_V1, rein: die Kennwerte der PV, soweit sie die Rechnung aendern: ohne Namen und Messwerte (DACH_NAME_V1), die Wechselrichter als Gruppen ihrer Flaechen mit ihrer Grenze (welche Nummer
    einer hat, ist gleich, und ohne Grenze aendert er nichts). Ohne Wechselrichter genau wie bisher."""
    k = k or {}
    z = lambda n: _zahl(k.get(n)) or 0
    D = [m[1] for m in (re.match(r'dach(\d+)_kwp\Z', str(n)) for n in k) if m and z(m[0]) > 0]
    G = {}
    for i in D:
        w = int(z('dach%s_wr' % i))
        if w > 0 and z('wr%d_kw' % w) > 0:
            G.setdefault(w, []).append(i)
    R = {n: w for n, w in k.items() if not str(n).endswith(('_name', '_mess')) and not re.match(r'dach\d+_wr\Z|wr\d+_(kw|akku)\Z', str(n))}
    if sum(len(L) for L in G.values()) == len(D) and G:   # wie basis/pv_ersatz.kappen: dann gilt "alle zusammen" nicht; haengen alle an einem, ist seine Grenze genau diese
        R.pop('pv_wr_kw', None)
        if len(G) == 1:
            return dict(R, pv_wr_kw=k['wr%d_kw' % next(iter(G))])
    return dict(R, wr=sorted([sorted(L), z('wr%d_kw' % w)] for w, L in G.items())) if G else R


def schluessel(standort):
    """anlage.json (dict) -> Kennung der Prognose und der Messung: Rollen, Module und Normierung der PV. Aendert sie sich, passen alte Tage nicht mehr."""
    s = standort if isinstance(standort, dict) else {}
    pv = [{'rollen': {k: v for k, v in (d.get('rollen') or {}).items() if str(k).startswith('prognose') or k == 'heute_kwh'}, 'kennwerte': _kennwerte(d.get('kennwerte'))}   # DACH_NAME_V1, PV_WR_V1: ein neuer Name ist keine neue Anlage
          for d in (s.get('dinge') or []) if isinstance(d, dict) and d.get('platz') == 'pv']
    zu = {k: v for k, v in (s.get('zuordnung') or {}).items() if str(k).startswith('pv.prognose') or k == 'pv.heute_kwh'}
    nm = {k: v for k, v in (s.get('normierung') or {}).items() if str(k).startswith('pv.')}
    return hashlib.md5(json.dumps([pv, zu, nm], sort_keys=True).encode('utf-8')).hexdigest()[:12]


def _ortsstunden(w, tag, tz):
    """Werte je Stunde ab Mitternacht (23, 24 oder 25 am Tag der Zeitumstellung) -> 24 Werte je Ortsstunde; der Zaehlerstand ist nach der Uhr abgelegt"""
    if len(w) == 24:
        return w
    t0, L = _dt.datetime.combine(tag, _dt.time(0), tzinfo=tz).timestamp(), [0.0] * 24
    for i, x in enumerate(w):
        L[_dt.datetime.fromtimestamp(t0 + 3600 * i, tz).hour] += x
    return L


def _watt(z):
    v = _zahl((z or {}).get('state'))
    je = IN_W.get(((z or {}).get('attributes') or {}).get('unit_of_measurement'))
    return None if v is None or je is None else v * je


def abgeregelt(P, hoechste=0.0, pv_hoechste=None, speist_ein=False):
    """P = [(pv_w, netz_w, frei)] einer Stunde, netz_w > 0 Bezug, frei = der Akku nimmt nichts mehr (oder keiner da); hoechste/pv_hoechste = groesste
    Einspeisung/PV-Leistung der letzten Tage in W; speist_ein = keine Nulleinspeisung -> wie viele Messungen an der Einspeisegrenze liegen (oder bei null)"""
    F = [(p, n) for p, n, frei in P if frei and p >= ABR_PV_W]
    if not F:
        return 0
    null = 0 if speist_ein else sum(abs(n) <= ABR_NULL_W for _p, n in F)
    ex = max(-n for _p, n in F)
    G = [p for p, n in F if -n >= ex * (1.0 - ABR_BAND)] if ex >= max(ABR_PV_W, 0.9 * hoechste) else []
    if pv_hoechste and 2 * sum(p >= pv_hoechste * (1.0 - WR_BAND) for p in G) > len(G):
        G = []
    return max(null, len(G))


def _akku_frei(x, soc, minute):
    """fuehrt in x den hoechsten Ladestand des Tages und seit wann er steht -> 1: der Akku nimmt nichts mehr; 0.5: er steht an seinem Hoechststand, aber noch nicht lange
    (vielleicht laedt er nur langsam); 0: er laedt oder entlaedt"""
    m = x.get('soc_max') if isinstance(x.get('soc_max'), list) and len(x['soc_max']) == 3 and None not in map(_zahl, x['soc_max']) else [soc, minute, soc]
    if soc >= m[0] + AKKU_STEHT_PCT:
        m = [soc, minute, m[2]]
        x.pop('vielleicht', None)   # er stieg noch: die Stunden davor waren langsames Laden
    m[2] = min(m[2], soc)
    x['soc_max'] = m
    if soc >= AKKU_VOLL_PCT:
        return 1
    if soc <= m[0] - AKKU_STEHT_PCT or m[0] - m[2] < AKKU_HUB_PCT:   # entlaedt, oder er wurde heute noch gar nicht geladen (leer am Morgen)
        return 0
    return 1 if minute - m[1] >= AKKU_STEHT_MIN else 0.5


def stunden_abgeregelt(x):
    a = (x or {}).get('abr')
    return sorted(int(h) for h, n in a.items() if str(h).isdigit() and (_zahl(n) or 0) >= ABR_MIN_N) if isinstance(a, dict) else []


def _mit_rand(x):
    """-> die abgeregelten Stunden des Tages (Ortszeit) mit ihrem Rand"""
    N = {int(h): _zahl(n) or 0 for h, n in x['abr'].items() if str(h).isdigit()} if isinstance(x.get('abr'), dict) else {}
    A = stunden_abgeregelt(x)
    return sorted(set(A) | {h + d for h in A for d in (-1, 1) if N.get(h + d, 0) >= ABR_RAND_N})


def _stunden_werte(x, bis=None):
    """-> [(gemessen, Prognose)] der abgeregelten Stunden des Tages (mit ihrem Rand) in kWh oder None, wenn Stundenwerte fehlen. bis = Stunde mit Bruchteil (heute)"""
    A = _mit_rand(x)
    if not A:
        return []
    w, H = x.get('w'), x.get('h')
    if not isinstance(w, list) or len(w) != 24 or not isinstance(H, dict):
        return None
    L = []
    for h in A:
        a, b = 0.0 if h == 0 else _zahl(H.get(str(h - 1))), _zahl(H.get(str(h)))   # Zaehlerstand am Ende der Stunde davor und dieser
        if a is None or b is None:
            return None
        L.append((b - a if b >= a else b, (_zahl(w[h]) or 0.0) * (1.0 if bis is None else min(1.0, max(0.0, bis - h)))))   # b < a: der Zaehler sprang hier auf null
    return L


def ohne_abgeregelt(x):
    """Tag x -> (ist, prog) ohne die abgeregelten Stunden; (None, None), wenn zu wenig uebrig bleibt oder die Stundenwerte fehlen. Eine abgeregelte Stunde sagt nur,
    wie viel Sonne es mindestens gab: liegt sie trotzdem ueber dem Verhaeltnis der uebrigen Stunden, zaehlt sie mit (sonst fielen bei Wolken gerade die guten weg)."""
    L = _stunden_werte(x)
    tag = _zahl(x['prog'])
    if L is None or tag is None:
        return None, None
    ist, prog = max(0.0, _zahl(x['ist']) - sum(a for a, _p in L)), tag - sum(p for _a, p in L)
    if prog < REST_ANTEIL * tag:
        return None, None
    for a, p in sorted(L, key=lambda z: -z[0] / z[1] if z[1] > 0 else 0.0):
        if a * prog > ist * p:
            ist += a; prog += p
    return ist, prog


def nachziehen(alt, kennung, plan, ist, jetzt, tz, leistung=None):
    """alt = {'kennung', 'tage': {Datum: {'prog', 'bis_h', 'ist', 'ist_um'}}} oder None; plan = Zustand der 48-h-Reihe, ist = Zustand der Rolle pv.heute_kwh
    (je dict oder None), leistung = {'pv', 'netz', 'soc', 'akku': bool} (Zustaende, None = nicht da) -> neuer Stand. Fehlt etwas, bleibt es weg. Wirft nie bei falschen Werten."""
    alt = alt if isinstance(alt, dict) else {}
    T = {d: dict(x) for d, x in alt['tage'].items() if isinstance(x, dict)} if alt.get('kennung') == kennung and isinstance(alt.get('tage'), dict) else {}
    lokal = jetzt.astimezone(tz)
    heute, morgen = lokal.date(), lokal.date() + _dt.timedelta(days=1)
    a = (plan or {}).get('attributes') or {}
    um = _zeit(a.get('publiziert_um'))
    R = (a.get('tage') or {}).get(morgen.isoformat()) if isinstance(a.get('tage'), dict) else None
    if str(a.get('tage_status')) == 'OK' and um is not None and abs((jetzt - um).total_seconds()) < 7200 and um.astimezone(tz).date() == heute and isinstance(R, list) \
            and morgen.isoformat() not in ((a.get('pv_ersatz') or {}).get('tage') or ()):   # Geschaetztes ist keine Prognose
        w = [_zahl(x) for x in R]
        if 23 <= len(w) <= 25 and all(x is not None and x >= 0 for x in w) and sum(w) >= PROG_MIN_KWH:
            w = _ortsstunden(w, morgen, tz)
            sp = max(w)
            T.setdefault(morgen.isoformat(), {}).update(prog=round(sum(w), 3), w=[round(x, 3) for x in w], bis_h=max(i for i, x in enumerate(w) if x >= SONNE_ANTEIL * sp) + 1)
    v = _zahl((ist or {}).get('state'))
    je = IN_KWH.get(((ist or {}).get('attributes') or {}).get('unit_of_measurement'))
    seit = _zeit((ist or {}).get('last_changed') or (ist or {}).get('last_updated')) or jetzt
    seit = seit.astimezone(tz)
    # 0 gilt auch, wenn sie seit gestern steht (Schnee); jeder andere Stand von gestern nicht
    if v is not None and je and 0.0 <= v * je <= IST_MAX_KWH and (v == 0 or seit.date() == heute):
        x = T.setdefault(heute.isoformat(), {})
        x['h'] = dict(x['h'] if isinstance(x.get('h'), dict) else {}, **{str(lokal.hour): round(v * je, 3)})   # PV_ABGEREGELT_V1: Zaehlerstand je Stunde, auch vor AB_STUNDE
    if v is not None and je and 0.0 <= v * je <= IST_MAX_KWH and lokal.hour >= AB_STUNDE and (v == 0 or seit.date() == heute):
        v *= je
        x = T.setdefault(heute.isoformat(), {})
        h = lokal.hour + round(lokal.minute / 60.0, 2)
        vor = _zahl(x.get('ist')) or 0.0
        if v >= vor or h < (_zahl(x.get('bis_h')) or 12):   # faellt der Zaehler, solange die Sonne scheint, war der alte Stand noch der von gestern; abends schlaeft er
            x['ist'] = round(v, 3)
            x['seit_h'] = h if v == 0 else seit.hour + round(seit.minute / 60.0, 2)
        x['ist_um'] = h
    se = [d for d in alt['speist_ein'] if isinstance(d, str)] if alt.get('kennung') == kennung and isinstance(alt.get('speist_ein'), list) else []
    if leistung:
        pw, nw = _watt(leistung.get('pv')), _watt(leistung.get('netz'))
        so = _zahl((leistung.get('soc') or {}).get('state')) if leistung.get('akku') else None
        x = T.setdefault(heute.isoformat(), {})
        P = x.get('jetzt') if isinstance(x.get('jetzt'), list) and x.get('jetzt_h') == lokal.hour else []
        try:
            if pw is not None and nw is not None and not (leistung.get('akku') and so is None):   # ein Akku ohne lesbaren Stand: nicht zu beurteilen
                P = P + [[round(pw), round(nw), _akku_frei(x, so, lokal.hour * 60 + lokal.minute) if leistung.get('akku') else 1]]
                x['ein_w'] = max(_zahl(x.get('ein_w')) or 0.0, min(float(-nw), float(pw)))   # mehr als die PV gibt sie nie her: ein Ausreisser des Netzzaehlers ist keine Grenze
                x['pv_w'] = max(_zahl(x.get('pv_w')) or 0.0, float(pw))
                if sum(min(-n, p) >= ABR_PV_W for p, n, _f in P) >= ABR_MIN_N:   # SPEIST_EIN_V1: eine halbe Stunde dieser Stunde; einzelne Messungen sind Regelspitzen
                    se = sorted(set(se) | {heute.isoformat()})[-2:]
            x['jetzt'], x['jetzt_h'] = P[-60:], lokal.hour
            ein = sorted(_zahl(y.get('ein_w')) or 0.0 for y in T.values())
            hoch = ein[-2] if len(ein) > 2 else ein[-1]   # der zweithoechste Tag: ein Ausreisser hebt die Grenze nicht
            pvh = max(_zahl(y.get('pv_w')) or 0.0 for y in T.values())
            darf = len(se) == 2 and se[0] >= (heute - _dt.timedelta(days=SPEIST_EIN_TAGE)).isoformat()   # ein Tag allein kann ein ausgefallener Regler sein
            N, V = (dict(x[k]) if isinstance(x.get(k), dict) else {} for k in ('abr', 'vielleicht'))
            V[str(lokal.hour)] = abgeregelt([(p, n, f > 0) for p, n, f in P], hoch, pvh, darf)
            if P and P[-1][2] == 1:   # steht lange genug: auch die Stunden seit dem Hoechststand zaehlen
                N.update(V); V = {}
            else:
                N[str(lokal.hour)] = abgeregelt([(p, n, f == 1) for p, n, f in P], hoch, pvh, darf)
            x['abr'], x['vielleicht'] = ({h: n for h, n in D.items() if n} for D in (N, V))
        except (TypeError, ValueError):   # kaputter Stand: die Stunde von vorn
            x['jetzt'] = []; x.pop('abr', None)
    for d, x in T.items():
        if d < heute.isoformat():
            [x.pop(k, None) for k in ('jetzt', 'jetzt_h', 'soc_max', 'vielleicht')]
    ab = (heute - _dt.timedelta(days=ALT_TAGE)).isoformat()
    return dict({'kennung': kennung, 'tage': {d: x for d, x in sorted(T.items()) if d >= ab}}, **({'speist_ein': se} if se else {}))


def voll(stand, heute, letzte=TAGE):
    """-> [(Datum, ist, prog)] der letzten TAGE vollen Tage vor heute; letzte None: alle, die der Stand hat (basis/pv_schatten.py)"""
    L = []
    for d, x in sorted(((stand or {}).get('tage') or {}).items()):
        if (d < heute.isoformat() and all(_zahl(x.get(k)) is not None for k in ('prog', 'bis_h', 'ist', 'ist_um', 'seit_h'))
                and _zahl(x['ist_um']) >= _zahl(x['bis_h']) and _zahl(x['seit_h']) >= _zahl(x['bis_h']) - EINGEFROREN_H):
            i, p = ohne_abgeregelt(x)
            if i is not None and p >= PROG_MIN_KWH:
                L.append((d, i, p))
    return L if letzte is None else L[-letzte:]


def zustand(stand, jetzt, tz):
    """-> Koerper fuer sensor.pv_faktor_7_tage; unter MIN_TAGE vollen Tagen 1,0 (nie unavailable: es ist nichts kaputt). Nie 0:
    das liest der Verteiler als Ausfall und rechnet mit der vollen Prognose."""
    heute = jetzt.astimezone(tz).date()
    L = voll(stand, heute)
    si, sp = sum(x[1] for x in L), sum(x[2] for x in L)
    genug = len(L) >= MIN_TAGE
    st = 'ok, %d Tage' % len(L) if len(L) == TAGE else 'ok, Anlauf %d von %d Tagen' % (len(L), TAGE) if genug else 'ok, lernt noch: %d von mindestens %d vollen Tagen' % (len(L), MIN_TAGE)
    hx = ((stand or {}).get('tage') or {}).get(heute.isoformat()) or {}
    lo = jetzt.astimezone(tz)
    W = _stunden_werte(hx, lo.hour + lo.minute / 60.0)
    abr = {'abgeregelt_heute': stunden_abgeregelt(hx)}
    if W:   # damit rechnet der Verteiler diese Stunden aus gemessen / Prognose von heute heraus
        abr['abgeregelt_kwh'] = [[round(a, 3), round(p, 3)] for a, p in W]   # je Stunde (gemessen, Prognose)
        abr['abgeregelt_stunden'] = _mit_rand(hx)   # dieselben Stunden in Ortszeit (PV_SCHATTEN_V1)
    return {'state': '%.4f' % (max(0.0001, min(1.0, si / sp)) if genug else 1.0),
            'attributes': {'friendly_name': 'PV Faktor 7 Tage', 'state_class': 'measurement', 'stand': jetzt.astimezone(tz).isoformat(timespec='seconds'), 'status': st,
                           'tage': len(L), 'ist_kwh': round(si, 1), 'prognose_kwh': round(sp, 1), 'roh': round(si / sp, 4) if sp > 0 else -1,
                           'alter_tage': (heute - _dt.date.fromisoformat(L[-1][0])).days if L else -1,
                           'historie': ';'.join('%s:%.1f:%.1f' % (d.replace('-', '')[2:], i, p) for d, i, p in L), 'quelle_nenner': 'Stundenprognose des Plans am Vorabend',
                           **abr, 'fassung': FASSUNG}}


def selbsttest():
    import zoneinfo
    n = [0, 0]

    def ck(b, t):
        n[0 if b else 1] += 1
        if not b:
            print('FEHL ' + t)
    tz = zoneinfo.ZoneInfo('Europe/Berlin')
    d0 = _dt.datetime(2026, 3, 25, tzinfo=tz)   # ueber die Umstellung am 29.03.

    def form(kwh):
        return [round(kwh * x, 4) for x in [0] * 8 + [.05, .1, .15, .2, .2, .15, .1, .05] + [0] * 8]

    def fahre(tage, prog=20.0, ist=lambda i: 14.0, stand=None, kenn='a', weg=lambda t: False, plan_kw=None, ist_kw=None, ab=0):
        """je halbe Stunde ein Aufruf wie in der App"""
        t = d0 + _dt.timedelta(days=ab)
        for i in range(48 * tage):
            j = _dt.datetime.fromtimestamp(t.timestamp() + 1800 * i, tz)
            if weg(j):
                continue
            m = j.date() + _dt.timedelta(days=1)
            p = {'state': '1', 'attributes': dict({'tage': {j.date().isoformat(): form(1.0), m.isoformat(): form(prog)}, 'tage_status': 'OK', 'publiziert_um': j.isoformat()}, **(plan_kw or {}))}
            k = (j.date() - d0.date()).days
            s = dict({'state': '%.3f' % (ist(k) * min(1.0, max(0.0, (j.hour + j.minute / 60.0 - 8) / 8.0))), 'attributes': {'unit_of_measurement': 'kWh'},
                      'last_changed': (j - _dt.timedelta(minutes=1)).isoformat()}, **(ist_kw or {}))
            stand = nachziehen(stand, kenn, p, s, j, tz)
        return stand, _dt.datetime.fromtimestamp(t.timestamp() + 86400 * tage, tz) + _dt.timedelta(minutes=30)
    leer = lambda z: z['state'] == '1.0000' and 'lernt noch' in z['attributes']['status']
    s, j = fahre(3)
    ck(leer(zustand(s, j, tz)), 'nach drei Tagen erst zwei volle (der erste hat keine Prognose vom Vortag) -> noch kein Faktor')
    s, j = fahre(9)
    z = zustand(s, j, tz)
    ck(z['state'] == '0.7000' and z['attributes']['tage'] == 7 and z['attributes']['status'] == 'ok, 7 Tage' and z['attributes']['alter_tage'] in (0, 1), 'dauerhaft 30 %% zu hoch -> 0,70 (%s)' % z)
    ck(zustand(fahre(9, ist=lambda i: 26.0)[0], j, tz)['state'] == '1.0000', 'zu niedrige Prognose wird nie angehoben')
    s2, j2 = fahre(5, ist=lambda i: 14.0)
    ck(zustand(s2, j2, tz)['attributes']['tage'] == 4 and 'Anlauf 4' in zustand(s2, j2, tz)['attributes']['status'], 'Anlauf mit vier Tagen')
    s3, j3 = fahre(1, stand=s, kenn='b', ab=9)
    ck(leer(zustand(s3, j3, tz)), 'andere Prognose oder andere Module -> von vorn')
    s4, j4 = fahre(9, weg=lambda t: t.date() == (d0 + _dt.timedelta(days=5)).date() and t.hour >= 15)
    ck(len(voll(s4, j4.date())) == 7 and all(d != '2026-03-30' for d, _i, _p in voll(s4, j4.date())), 'App ab 15 Uhr aus: der angebrochene Tag zaehlt nicht (%s)' % voll(s4, j4.date()))
    ck(voll(fahre(9, plan_kw={'tage_status': 'AUS: PV-Quelle FALLBACK Form'})[0], j.date()) == [], 'Formfallback ist keine Prognose')
    ck(voll(fahre(9, plan_kw={'publiziert_um': (d0 - _dt.timedelta(days=1)).isoformat()})[0], j.date()) == [], 'alter Plan zaehlt nicht')
    ck(voll(fahre(9, ist_kw={'last_changed': (d0 - _dt.timedelta(days=1)).isoformat()})[0], j.date()) == [], 'Zaehlerstand von gestern zaehlt nicht')
    ck(voll(fahre(9, ist_kw={'attributes': {'unit_of_measurement': 'W'}})[0], j.date()) == [], 'andere Einheit zaehlt nicht')
    sw = None
    for k in range(9):   # Zaehler in Wh
        for h in (12, 17):
            t = d0 + _dt.timedelta(days=k, hours=h)
            sw = nachziehen(sw, 'a', {'attributes': {'tage': {(t.date() + _dt.timedelta(days=1)).isoformat(): form(20.0)}, 'tage_status': 'OK', 'publiziert_um': t.isoformat()}},
                            {'state': '14000', 'attributes': {'unit_of_measurement': 'Wh'}, 'last_changed': t.isoformat()}, t, tz)
    ck(zustand(sw, j, tz)['state'] == '0.7000', 'Zaehler in Wh wird umgerechnet')
    sn, jn = fahre(9, ist=lambda i: 0.0, ist_kw={'last_changed': d0.isoformat()})
    ck(zustand(sn, jn, tz)['state'] == '0.0001' and zustand(sn, jn, tz)['attributes']['tage'] == 7, 'Schnee, neun Tage 0 kWh: Faktor fast 0, nie genau 0 (%s)' % zustand(sn, jn, tz))

    def tag9(folge):   # acht gute Tage, dann ein Tag mit [(Stunde, Stand, letzte Aenderung)]
        s_, _j = fahre(8)
        for h, w, seit in folge:
            t = d0 + _dt.timedelta(days=8, hours=h)
            s_ = nachziehen(s_, 'a', None, {'state': str(w), 'attributes': {'unit_of_measurement': 'kWh'}, 'last_changed': (d0 + _dt.timedelta(days=8, hours=seit)).isoformat()}, t, tz)
        return [x for x in voll(s_, (d0 + _dt.timedelta(days=9)).date()) if x[0] == (d0 + _dt.timedelta(days=8)).date().isoformat()]
    ck([x[1] for x in tag9([(10, 30.0, 9.5), (11, 1.0, 10.9), (15.5, 5.0, 15.4), (17, 5.0, 15.4), (20, 0.0, 19)])] == [5.0], 'Stand von gestern nach einem Neustart weicht dem echten; abends 0 zaehlt nicht')
    ck(tag9([(11, 3.0, 10.9), (17, 3.0, 10.9), (22, 3.0, 10.9)]) == [], 'Zaehler seit 11 Uhr eingefroren -> der Tag zaehlt nicht')
    ck(nachziehen({'kennung': 'a', 'tage': ['x']}, 'a', None, None, j, tz)['tage'] == {}, 'tage ist eine Liste: von vorn')
    ck(voll(fahre(9, ist_kw={'state': 'unavailable'})[0], j.date()) == [], 'tote Messung zaehlt nicht')
    # Schlafender Wechselrichter: nach Sonnenuntergang unavailable -> der Tag bleibt voll
    s5 = None
    for k in range(9):
        for h, w in ((11, 5.0), (15.5, 13.0), (16.5, 14.0), (18, None), (23.5, None)):
            t = d0 + _dt.timedelta(days=k, hours=h); m = (t.date() + _dt.timedelta(days=1)).isoformat()
            s5 = nachziehen(s5, 'a', {'attributes': {'tage': {m: form(20.0)}, 'tage_status': 'OK', 'publiziert_um': t.isoformat()}},
                            {'state': 'unavailable' if w is None else str(w), 'attributes': {'unit_of_measurement': 'kWh'}, 'last_changed': t.isoformat()}, t, tz)
    ck(zustand(s5, j, tz)['state'] == '0.7000', 'Zaehler schlaeft abends')
    ck(nachziehen({'kennung': 'a', 'tage': {'2026-03-24': 'x'}}, 'a', None, None, j, tz)['tage'] == {} and nachziehen(None, 'a', {'attributes': {'tage': 7}}, {'state': 'nan'}, j, tz)['tage'] == {}, 'kaputte Eingaben: leer, wirft nie')
    ck(len(fahre(30)[0]['tage']) <= ALT_TAGE + 2, 'der Stand waechst nicht ohne Ende')
    s6, j6 = fahre(9)
    ck(not leer(zustand(s6, j6, tz)) and leer(zustand(nachziehen(s6, 'a', None, None, j6 + _dt.timedelta(days=20), tz), j6 + _dt.timedelta(days=20), tz)), 'alte Tage verfallen')
    S = {'dinge': [{'platz': 'pv', 'rollen': {'prognose_kurve': 'sensor.x', 'w': 'sensor.w'}, 'kennwerte': {'dach1_kwp': 5}}, {'platz': 'netz', 'rollen': {}}]}
    S2 = json.loads(json.dumps(S)); S2['dinge'][0]['kennwerte']['dach1_kwp'] = 6
    S3 = json.loads(json.dumps(S)); S3['dinge'][0]['rollen']['w'] = 'sensor.anders'; S3['dinge'][1]['rollen']['w'] = 'sensor.n'
    ck(schluessel(S) != schluessel(S2) and schluessel(S) == schluessel(S3) and schluessel(None) == schluessel({}), 'Kennung: Module ja, fremde Rollen nein')
    S4 = json.loads(json.dumps(S)); S4['dinge'][0]['kennwerte'].update(dach1_name='Garage', wr1_name='Haus', wr1_mess='sensor.x')
    _w = lambda **k: schluessel({'dinge': [{'platz': 'pv', 'kennwerte': dict({'dach1_kwp': 9, 'dach2_kwp': 4}, **k)}]})
    ck(_w(pv_wr_kw=8) == _w(dach1_wr=1, dach2_wr=1, wr1_kw=8) == _w(dach1_wr=1, dach2_wr=1, wr1_kw=8, pv_wr_kw=5) == _w(dach1_wr=1.0, dach2_wr=1, wr1_kw=8) and _w(dach1_wr=1, wr1_kw=8, pv_wr_kw=5) != _w(dach1_wr=1, wr1_kw=8, pv_wr_kw=6), 'PV_WR_V1: die Grenze fuer alle zaehlt nur, solange sie gilt')
    ck(_w() == _w(dach1_wr=1) == _w(dach1_wr=0, wr1_kw=0) == _w(dach1_wr=1, wr1_mess='sensor.a') == _w(dach1_wr=1, wr1_mess='sensor.a', wr1_akku=1) and _w(dach1_wr=1, wr1_kw=8) == _w(dach1_wr=2, wr2_kw=8) and len({_w(), _w(dach1_wr=1, wr1_kw=8), _w(dach1_wr=1, wr1_kw=9), _w(dach2_wr=1, wr1_kw=8), _w(dach1_wr=1, dach2_wr=1, wr1_kw=8)}) == 5, 'PV_WR_V1: nur ein Wechselrichter, der die Rechnung aendert, verwirft das Gelernte')
    ck(schluessel(S4) == schluessel(S), 'DACH_NAME_V1: ein Name verwirft das Gelernte nicht')
    # PV_ABGEREGELT_V1: Haus mit 20 kWh Prognose je Tag, die Sonne liefert genau das, der Wechselrichter begrenzt
    W_ = lambda v, e='W': {'state': str(v), 'attributes': {'unit_of_measurement': e}}   # noqa: E731

    def haus(tage, grenze=None, last=400.0, akku=0.0, deckel=1.0, wahr=1.0, rauschen=0.3, stand=None, ohne=False, stab=0.0, spitze=0):
        """alle 5 min; grenze = hoechste Einspeisung in W (0 = Nulleinspeisung), akku = kWh Speicher, deckel = hoechster Ladestand (1 = voll), wahr = Sonne gegen Prognose,
        stab = W geregelter Heizstab: nimmt den Ueberschuss, bis er 10 kWh hat; spitze = jede so vielte Messung eine Regelspitze ins Netz"""
        t = d0; z_, d_, soc, heiz = 0.0, None, 0.0, 0.0
        so_kw = lambda x: 0.0 if not 8.0 < x < 17.0 else 20.0 * 2 / 9.0 * math.sin((x - 8.0) / 9.0 * math.pi) ** 2   # noqa: E731   20 kWh von 8 bis 17 Uhr
        kurve = [sum(so_kw(h + (k + 0.5) / 12.0) for k in range(12)) / 12.0 for h in range(24)]
        for i in range(288 * tage):
            j = _dt.datetime.fromtimestamp(t.timestamp() + 300 * i, tz)
            if d_ != j.date():
                d_, z_, soc, heiz = j.date(), 0.0, 0.0, 0.0
            la = last * (1.0 + rauschen * ((i * 7919) % 13 - 6) / 6.0)
            so_ = 1000.0 * so_kw(j.hour + j.minute / 60.0 + 1 / 24.0) * wahr
            lade = min(max(0.0, so_ - la), 5000.0) if soc < akku * deckel else 0.0
            hs = min(max(0.0, so_ - la - lade), stab) if heiz < 10.0 else 0.0
            heiz += hs / 12000.0; la += hs
            pv = so_ if grenze is None else min(so_, la + lade + grenze)
            if spitze and i % spitze == 0 and pv > 1000.0:
                la -= 600.0
            soc += lade / 12000.0; z_ += pv / 12000.0
            m = j.date() + _dt.timedelta(days=1)
            p = {'state': '1', 'attributes': {'tage': {m.isoformat(): kurve}, 'tage_status': 'OK', 'publiziert_um': j.isoformat()}}
            le = None if ohne else {'pv': W_(pv), 'netz': W_((la + lade - pv) / 1000.0, 'kW'), 'akku': akku > 0, 'soc': W_(100.0 * min(1.0, soc / akku) if akku else 0, '%')}
            stand = nachziehen(stand, 'a', p, dict(W_('%.3f' % z_, 'kWh'), last_changed=(j - _dt.timedelta(minutes=1)).isoformat()), j, tz, le)
        return stand, _dt.datetime.fromtimestamp(t.timestamp() + 86400 * tage, tz) + _dt.timedelta(minutes=30)
    f_ = lambda *a, **k: float(zustand(*(haus(*a, **k) + (tz,)))['state'])   # noqa: E731
    ck(f_(9, 2000.0, ohne=True) < 0.85 and f_(9, 2000.0) > 0.97, 'Einspeisegrenze 2 kW: ohne Erkennung %.2f, mit %.2f' % (f_(9, 2000.0, ohne=True), f_(9, 2000.0)))
    ck(abs(f_(9, 2000.0, wahr=0.7) - 0.7) < 0.05, 'Grenze und Prognose 30 %% zu hoch: 0,70 bleibt (%.2f)' % f_(9, 2000.0, wahr=0.7))
    ck(f_(9, 2000.0, rauschen=0.5) > 0.97, 'Grenze bei schwankendem Verbrauch (%.2f)' % f_(9, 2000.0, rauschen=0.5))
    s7, j7 = haus(9, 0.0, akku=8.0)
    ck(float(zustand(s7, j7, tz)['state']) > 0.95 and f_(9, 0.0, akku=8.0, ohne=True) < 0.8 and len(voll(s7, j7.date())) >= 3, 'Nulleinspeisung mit Akku (%s)' % zustand(s7, j7, tz)['attributes']['historie'])
    ck(f_(9, 0.0, akku=10.0, deckel=0.8) > 0.93 and f_(9, 0.0, akku=10.0, deckel=0.8, ohne=True) < 0.85, 'Akku haelt bei 80 %%: auch erkannt (%.2f)' % f_(9, 0.0, akku=10.0, deckel=0.8))
    s6, j6 = haus(9, None, akku=60.0, wahr=0.7); v6 = [h for x in s6['tage'].values() for h in stunden_abgeregelt(x)]
    ck(all(h >= 15 for h in v6) and abs(float(zustand(s6, j6, tz)['state']) - 0.7) < 0.015, 'grosser Akku haelt das Netz bei null und laedt noch: hoechstens die letzte Sonnenstunde, der Faktor bleibt (%s, %s)' % (sorted(set(v6)), zustand(s6, j6, tz)['state']))
    sz = {'tage': {}, 'kennung': 'a'}
    for k in range(24):   # Akku mit ganzen Prozenten: 30 min je Schritt, dann steht er bei 80 %
        sz = nachziehen(sz, 'a', None, None, d0 + _dt.timedelta(hours=12, minutes=5 * k), tz, {'pv': W_(2000 + 50 * (k % 3)), 'netz': W_(0), 'akku': True, 'soc': W_(min(80, 74 + 2 * (k // 6)), '%')})
        if k == 17:
            ck(stunden_abgeregelt(sz['tage'][d0.date().isoformat()]) == [], 'langsames Laden zaehlt nicht als voll')
    for k in range(24, 38):
        sz = nachziehen(sz, 'a', None, None, d0 + _dt.timedelta(hours=12, minutes=5 * k), tz, {'pv': W_(2000 + 50 * (k % 3)), 'netz': W_(0), 'akku': True, 'soc': W_(80, '%')})
    ck(stunden_abgeregelt(sz['tage'][d0.date().isoformat()]) == [13, 14], 'nach einer Stunde am Hoechststand gelten auch die Stunden davor (%s)' % sz['tage'][d0.date().isoformat()].get('abr'))
    wk = {'prog': 10.0, 'ist': 8.0, 'w': [0.0] * 10 + [2.0] * 5 + [0.0] * 9, 'h': {'9': 0.0, '10': 1.0, '11': 4.0, '12': 5.0, '13': 6.0, '14': 8.0}, 'abr': {'10': 6, '11': 6}}
    ck(ohne_abgeregelt(wk) == (7.0, 8.0), 'abgeregelt, aber ueber dem Rest des Tages (3 von 2 kWh): zaehlt mit; darunter (1 von 2): nicht (%s,%s)' % ohne_abgeregelt(wk))
    ck(ohne_abgeregelt(dict(wk, abr={'10': 6, '9': 1, '11': 2})) == (7.0, 8.0) and ohne_abgeregelt(dict(wk, abr={'10': 6, '13': 5})) == (7.0, 8.0) and ohne_abgeregelt(dict(wk, abr={'12': 5})) == (8.0, 10.0), 'Randstunde erst ab zwei Messungen, allein nie')
    ck(ohne_abgeregelt(dict(wk, w=[1.0] * 5)) == (None, None) and ohne_abgeregelt(dict(wk, h={})) == (None, None) and ohne_abgeregelt(dict(wk, abr={str(h): 6 for h in range(10, 14)}))[0] is None, 'ohne Stundenwerte oder fast ganz abgeregelt: der Tag zaehlt nicht')
    P_ = [[3000 + 50 * (k % 5), -2000, 1] for k in range(12)]
    ck(abgeregelt(P_, 2000) == 12 and abgeregelt(P_, 3000) == 0 and abgeregelt([[p, n, 0] for p, n, _f in P_], 2000) == 0 and abgeregelt([[200, 0, 1]] * 12) == 0 and abgeregelt([[6000, -5500 - k % 2, 1] for k in range(12)], 5500, 6000) == 0,
       'Grenze nur an der hoechsten Einspeisung, mit ruhendem Akku, ab 300 W; am eigenen Hoechstwert ist es der Wechselrichter')
    ck({'0', '8', '9'} <= set(haus(2)[0]['tage'][d0.date().isoformat()]['h']), 'Zaehlerstaende auch vor 10 Uhr')
    mt = d0 + _dt.timedelta(hours=12, minutes=40)
    zb = zustand({'tage': {mt.date().isoformat(): dict(wk, h={'9': 0.0, '10': 1.0, '11': 4.0, '12': 5.0}, abr={'12': 7})}}, mt, tz)['attributes']
    ck(zb['abgeregelt_kwh'] == [[1.0, 1.333]] and len(zb['abgeregelt_stunden']) == 1, 'heute: gemessen und Prognose der abgeregelten Stunden bis jetzt (%s)' % zb)
    ck(voll(haus(9, 0.0)[0], j7.date()) == [], 'Nulleinspeisung ohne Akku, fast alles abgeregelt: kein Tag zaehlt, Faktor 1,0')
    # SPEIST_EIN_V1
    hz = [f_(20, None, wahr=0.7, stab=5000.0), f_(20, None, wahr=0.7)]
    ck(max(abs(x - 0.7) for x in hz) < 0.02, 'geregelter Heizstab haelt das Netz stundenlang bei null, danach speist das Haus ein: der Faktor bleibt (%s)' % hz)
    ck('speist_ein' not in haus(6, 0.0, akku=8.0, spitze=7)[0] and f_(9, 0.0, akku=8.0, spitze=7) > 0.93, 'Nulleinspeisung mit kurzen Regelspitzen bleibt Nulleinspeisung (%.2f)' % f_(9, 0.0, akku=8.0, spitze=7))
    nu = [[3000, 0, 1]] * 12
    ck(abgeregelt(nu) == 12 and abgeregelt(nu, 3000, 6000, True) == 0 and abgeregelt(P_, 2000, None, True) == 12, 'wer einspeist, hat keine Nulleinspeisung; seine Einspeisegrenze gilt weiter')
    tg = lambda k: (d0 + _dt.timedelta(days=k)).date().isoformat()   # noqa: E731
    halb = lambda st, k: [st := nachziehen(st, 'a', None, None, d0 + _dt.timedelta(days=k, hours=12, minutes=5 * i), tz, {'pv': W_(3000), 'netz': W_(-2000), 'akku': False}) for i in range(7)][-1]   # noqa: E731
    e1 = halb(None, 0); e2 = halb(halb(e1, 1), 5)
    ck([e1['speist_ein'], e2['speist_ein']] == [[tg(0)], [tg(1), tg(5)]] and 'speist_ein' not in nachziehen(e2, 'b', None, None, d0 + _dt.timedelta(days=5, hours=13), tz, None),
       'Einspeisung wird je Tag gemerkt, eine andere Anlage faengt neu an (%s)' % e2['speist_ein'])
    null_h = lambda st, k: [st := nachziehen(st, 'a', None, None, d0 + _dt.timedelta(days=k, hours=12, minutes=5 * i), tz, {'pv': W_(3000), 'netz': W_(0), 'akku': False}) for i in range(7)][-1]['tage'][tg(k)]['abr']   # noqa: E731
    ck([bool(null_h(x, k)) for x, k in ((e1, 2), (e2, 6), (e2, 200))] == [True, False, True], 'ein Tag mit Einspeisung kann ein ausgefallener Regler sein, erst zwei zaehlen; nach vier Monaten verfaellt es')
    for tag, n_ in ((_dt.date(2026, 3, 29), 23), (_dt.date(2026, 10, 25), 25)):   # Umstellungstage: die Stunde 12 Uhr bleibt 12 Uhr, nichts geht verloren
        o0 = _dt.datetime.combine(tag, _dt.time(0), tzinfo=tz)
        roh = [1.0 if _dt.datetime.fromtimestamp(o0.timestamp() + 3600 * i, tz).hour == 12 else 0.0 for i in range(n_)]
        st_ = nachziehen(None, 'a', {'attributes': {'tage': {tag.isoformat(): roh}, 'tage_status': 'OK', 'publiziert_um': (o0 - _dt.timedelta(hours=6)).isoformat()}}, None, o0 - _dt.timedelta(hours=6), tz)
        x_ = st_['tage'][tag.isoformat()]
        ck(len(x_['w']) == 24 and x_['w'][12] == 1.0 and sum(x_['w']) == 1.0 and x_['bis_h'] == 13, 'Zeitumstellung %s: Prognose je Ortsstunde (%s)' % (tag, x_))
    s8, j8 = haus(9, None, wahr=0.7, rauschen=0.5)
    ck(abs(float(zustand(s8, j8, tz)['state']) - 0.7) < 0.02 and not any(map(stunden_abgeregelt, s8['tage'].values())), 'ohne Grenze: nichts erkannt, 0,70 (%s)' % [x.get('abr') for x in s8['tage'].values()])
    ck(abs(f_(9, None, wahr=0.7, rauschen=0.0) - 0.7) < 0.02, 'glatte Kurve ohne Grenze: vielleicht eine Stunde zu viel erkannt, der Faktor bleibt')
    ck(not any('jetzt' in x for d, x in s8['tage'].items() if d < j8.date().isoformat() and d != max(s8['tage'])) and len(json.dumps(s8)) < 12000, 'Stand bleibt klein (%d B)' % len(json.dumps(s8)))
    sh = None
    for k in range(8):
        sh = nachziehen(sh, 'a', None, None, mt - _dt.timedelta(minutes=35 - 5 * k), tz, {'pv': W_(3000 + 100 * (k % 3)), 'netz': W_(-2000), 'akku': False})
    ck(zustand(sh, mt, tz)['attributes']['abgeregelt_heute'] == [12], 'heute abgeregelt steht im Attribut')
    ck(nachziehen(sh, 'a', None, None, mt, tz, {'pv': W_('unavailable'), 'netz': None, 'akku': True, 'soc': None})['tage'] != {} and nachziehen({'kennung': 'a', 'tage': {d0.date().isoformat(): {'jetzt': [1], 'jetzt_h': 12, 'abr': 7, 'h': 3}}}, 'a', None,
       dict(W_(3, 'kWh'), last_changed=mt.isoformat()), mt, tz, {'pv': W_(3000), 'netz': W_(-2000), 'akku': False}) is not None, 'tote Leistung und kaputter Stand werfen nicht')
    ck(voll(fahre(9, plan_kw={'pv_ersatz': {'art': 'ausfall', 'tage': [(d0.date() + _dt.timedelta(days=i)).isoformat() for i in range(12)]}})[0], j.date()) == [], 'geschaetzte Prognose zaehlt nicht')
    print('%s SELBSTTEST: %d ok / %d FEHL' % (FASSUNG, n[0], n[1]))
    return 1 if n[1] else 0


if __name__ == '__main__':
    sys.exit(selbsttest() if '--selbsttest' in sys.argv else 2)
