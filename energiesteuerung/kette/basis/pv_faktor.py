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
Rein, ohne Netz und Dateien; start.py ruft an und legt ab. Lebt am Standort die Vorlage, legt die App nur dann einen eigenen Faktor ab, wenn der Plan mit einer
anderen Prognose rechnet (FAKTOR_PASST_V1, start.py)."""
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


def __getattr__(name):   # PRUEFTEIL_V1: Selbsttest und Attrappen liegen in pruef/pv_faktor_teil.py und kommen erst, wenn jemand sie braucht
    if name not in ('selbsttest',):
        raise AttributeError(name)
    import os
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'pv_faktor', name)


if __name__ == '__main__':
    sys.exit(__getattr__('selbsttest')() if '--selbsttest' in sys.argv else 2)
