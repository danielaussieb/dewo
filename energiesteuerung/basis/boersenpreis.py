# -*- coding: ascii -*-
"""basis.boersenpreis -- BOERSENPREIS_V1 (22.12.2026, BAU_2026-12-70_PREIS_PV Abschn. 5): der Boersenpreis (Day-Ahead) fuer Haeuser mit dynamischem
Tarif ohne Preisquelle in Home Assistant oder evcc.

Quelle: Energy-Charts (Fraunhofer ISE), api.energy-charts.info/v2/price, ohne Anmeldung, hoechstens 2 Abfragen je Minute. Gemessen 22.12.2026:
  {resolution PT15M, interval_minutes 15, unit 'EUR / MWh', license 'CC BY 4.0 (...) from Bundesnetzagentur | SMARD.de',
   data [{timestamp '2026-12-22T00:00:00+01:00', values {day_ahead_price 145.58}}, ...]}
start/end sind Kalendertage (end eingeschlossen); fehlt der Preis fuer morgen noch, endet die Reihe heute (kein Fehler).
Frei verwendbar (CC BY 4.0) ist nur die Zone DE-LU -- darum nur DE und LU, und die Antwort muss die Lizenz selbst nennen.

ZWEITE_QUELLE_V1 (02.01.2027, Ausfall von Energy-Charts seit dem fruehen Morgen): fehlt dort, was laengst feststeht, kommt es vom EPEX Predictor (epexpredictor.batzill.com/prices).
Er fuehrt dieselben Boersenpreise (CC BY 4.0, nach eigener Angabe auch aus ENTSO-E) und sagt mit knownUntil, bis zu welchem Viertel sie feststehen; seine Vorhersage dahinter
zaehlt hier nie, ein Tag nur ganz. Gemessen 02.01.2027: 96 von 96 Vierteln gleich dem Endpreis eines Hauses / 1,19, groesster Abstand 0,005 ct. Energy-Charts geht immer vor und
wird weiter gefragt, bis es die Viertel selbst nennt. holen() ist der eine Weg fuer start.py und motor.py.

Die App (start.py BOERSENPREIS_APP_V1) holt sie, sobald eine Normierung des Standorts die Entity nennt, und legt zustand() als Overlay
sensor.es_boersenpreis ins Lesetor: Boersenpreis netto in ct/kWh, Attribut reihe [[start, ende, ct], ...] (Form 'liste:reihe' von preis_quelle).
Aufschlag und Mehrwertsteuer rechnet erst die Form der Normierung dazu. Nur Standardbibliothek, rein (kein Netz, keine Uhr ausser Argument) bis auf abrufen().
"""
import datetime as _dt
import math

FASSUNG = 'BOERSENPREIS_V1'
EID = 'sensor.es_boersenpreis'
BASIS = 'https://api.energy-charts.info/v2/price'
ZONE = 'DE-LU'
LAENDER = ('DE', 'LU')
LIZENZ = 'CC BY 4.0'
QUELLE = 'Energy-Charts (Fraunhofer ISE), Bundesnetzagentur | SMARD.de, CC BY 4.0'
ZWEITE = True   # ZWEITE_QUELLE_V1. Rueckweg: sed -i 's/^ZWEITE = True/ZWEITE = False/' basis/boersenpreis.py
BASIS2 = 'https://epexpredictor.batzill.com/prices'
QUELLE2 = 'EPEX Predictor (epexpredictor.batzill.com), Bundesnetzagentur | SMARD.de, CC BY 4.0'
ERSATZ_TEXT = 'B\u00f6rsenpreis vom EPEX Predictor, Energy-Charts liefert ihn gerade nicht'
ZWEITE_NOCHMAL_S = 1800      # so selten wird die zweite Quelle hoechstens gefragt (massvolle Nutzung)
MORGEN_FRUEHSTENS_H = 12     # die Auktion fuer morgen endet um 12 Uhr
MORGEN_AB_H = (13, 15)       # ab dieser Stunde muesste morgen feststehen: wenn Energy-Charts ausfaellt / wenn es antwortet, aber morgen nicht nennt
CT_MAX = 1000.0   # der Boersenpreis ist auf -500..+4000 EUR/MWh begrenzt (-50..400 ct); darueber ist die Einheit falsch


def gewollt(normierung):
    """nennt eine Form der Normierung des Standorts die Entity als Quelle? Nur dann wird geholt."""
    return isinstance(normierung, dict) and any(isinstance(f, dict) and f.get('quelle') == EID for f in normierung.values())


def fuer_einspeisung(anlage):
    """EINSPEISE_WERT_V1: traegt der Standort (anlage.json) am Platz netz die Angabe einspeisung_null_negativ? Dann braucht der Plan den Boersenpreis, auch bei festem Tarif."""
    return any(isinstance(d, dict) and d.get('platz') == 'netz' and (d.get('kennwerte') or {}).get('einspeisung_null_negativ') == 1 for d in (anlage or {}).get('dinge') or [])


def negativ(zustand):
    """EINSPEISE_WERT_V1: {Viertelanfang unix} mit negativem Boersenpreis aus dem Zustand von EID. ValueError ohne brauchbare Reihe."""
    R = ((zustand or {}).get('attributes') or {}).get('reihe')
    if not isinstance(R, list) or not R:
        raise ValueError('Boersenpreis ohne Reihe')
    out = set()
    for a, b, ct in R:
        t, e = (_dt.datetime.fromisoformat(x).timestamp() for x in (a, b))
        if not 0 < e - t <= 7200 or t % 900 or e % 900:
            raise ValueError('Boersenpreis mit unbekanntem Raster')
        if float(ct) < 0.0:
            out.update(range(int(t), int(e), 900))
    return out


def land_fehler(land):
    """Land aus HA /api/config -> None (passt oder unbekannt) oder der Grund."""
    return None if land in LAENDER or land in (None, '') else 'Boersenpreis nur fuer Deutschland und Luxemburg (Land in Home Assistant: %s)' % str(land)[:8]


def url(jetzt, tz):
    h = jetzt.astimezone(tz).date()
    return '%s?bzn=%s&start=%s&end=%s' % (BASIS, ZONE, h.isoformat(), (h + _dt.timedelta(days=1)).isoformat())


def reihe(antwort):
    """Antwort -> [(start, ende, ct)] sortiert (unix) oder wirft ValueError mit Grund. Ein Viertel ohne Zahl fehlt (nie geraten)."""
    if not isinstance(antwort, dict):
        raise ValueError('Energy-Charts: keine Antwort')
    if antwort.get('bidding_zone') != ZONE:
        raise ValueError('Energy-Charts: Zone %s' % str(antwort.get('bidding_zone'))[:20])
    if str(antwort.get('unit') or '').replace(' ', '') != 'EUR/MWh':
        raise ValueError('Energy-Charts: Einheit %s' % str(antwort.get('unit'))[:20])
    if LIZENZ not in str(antwort.get('license') or ''):
        raise ValueError('Energy-Charts: Lizenz nicht mehr %s' % LIZENZ)
    m, L = antwort.get('interval_minutes'), antwort.get('data')
    if isinstance(m, bool) or m not in (15, 30, 60) or not isinstance(L, list):
        raise ValueError('Energy-Charts: Raster oder Reihe fehlt')
    out = {}
    for p in L:
        w = ((p.get('values') or {}) if isinstance(p, dict) else {}).get('day_ahead_price')
        if w is None:
            continue
        try:
            s = _dt.datetime.fromisoformat(p['timestamp'])
            w = float(w) / 10.0
        except (KeyError, TypeError, ValueError):
            raise ValueError('Energy-Charts: Eintrag unlesbar')
        if s.tzinfo is None or isinstance(p['values']['day_ahead_price'], bool) or not math.isfinite(w) or abs(w) > CT_MAX:
            raise ValueError('Energy-Charts: Eintrag unplausibel')
        out[s.timestamp()] = w
    if not out:
        raise ValueError('Energy-Charts: keine Preise')
    return [(s, s + 60.0 * m, out[s]) for s in sorted(out)]


def url2(jetzt, tz):
    a, b = _tag(jetzt, tz, 0), _tag(jetzt, tz, 2)
    return '%s?region=DE&unit=CT_PER_KWH&hours=%d&startTs=%s' % (BASIS2, round((b - a) / 3600), _dt.datetime.fromtimestamp(a, _dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'))


def abrufen(u, frist_s):
    """GET -> dict, wirft. Troepfelt die Antwort, endet das Lesen nach frist_s (ein letzter Lesevorgang kann noch einmal so lange warten)."""
    import json
    import time
    import urllib.request
    bis, L, n = time.monotonic() + frist_s, [], 0
    with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'energiesteuerung'}), timeout=frist_s) as r:
        while True:
            b = r.read1(65536)
            if not b:
                return json.loads(b''.join(L).decode('utf-8'))
            L.append(b)
            n += len(b)
            if n > 4194304 or time.monotonic() > bis:
                raise ValueError('Antwort zu gross oder zu langsam')


def reihe2(antwort, jetzt, tz):
    """ZWEITE_QUELLE_V1: Antwort des EPEX Predictor -> [(start, ende, ct)] der feststehenden Preise von heute und morgen, nur ganze Tage;
    morgen nie vor MORGEN_FRUEHSTENS_H, was immer der Dienst sagt (dann hat die Boerse noch nicht gehandelt); wirft ValueError mit Grund."""
    L, bis = (antwort.get('prices'), antwort.get('knownUntil')) if isinstance(antwort, dict) else (None, None)
    try:
        bis = _dt.datetime.fromisoformat(bis)
        P = sorted((_dt.datetime.fromisoformat(p['startsAt']), p['total']) for p in L)
        if bis.tzinfo is None or any(s.tzinfo is None for s, _w in P):
            raise ValueError
    except (KeyError, TypeError, ValueError):
        raise ValueError('EPEX Predictor: Antwort unlesbar')
    if any(isinstance(w, bool) or not isinstance(w, (int, float)) or not math.isfinite(w) or abs(w) > CT_MAX for _s, w in P):
        raise ValueError('EPEX Predictor: Eintrag unplausibel')
    t = [s.timestamp() for s, _w in P]
    if len(t) < 2 or any(x % 900 for x in t) or any(b - a != 900 for a, b in zip(t, t[1:])):
        raise ValueError('EPEX Predictor: Raster unbekannt')
    R = [(a, a + 900.0, float(w)) for a, (_s, w) in zip(t, P) if a <= bis.timestamp()]
    out = []
    for n in (0, 1):
        a, b = _tag(jetzt, tz, n), _tag(jetzt, tz, n + 1)
        if _deckt(R, a, b) and (n == 0 or jetzt.astimezone(tz).hour >= MORGEN_FRUEHSTENS_H):
            out += [p for p in R if a <= p[0] < b]
    if not out:
        raise ValueError('EPEX Predictor: keine feststehenden Preise')
    return out


def _tag(jetzt, tz, n):
    return _dt.datetime.combine(jetzt.astimezone(tz).date() + _dt.timedelta(days=n), _dt.time(0), tzinfo=tz).timestamp()


def _deckt(R, a, b):
    return sum(min(e, b) - max(s, a) for s, e, _w in R or [] if e > a and s < b) >= b - a - 1.0


def deckt_morgen(R, jetzt, tz):
    """steht der ganze morgige Tag in der Reihe? Dann gibt es bis Mitternacht nichts Neues zu holen."""
    return _deckt(R, _tag(jetzt, tz, 1), _tag(jetzt, tz, 2))


def deckt_rest(R, jetzt, tz):
    """steht jedes Viertel von jetzt bis Mitternacht in der Reihe? Sonst ist der Preis fuer den Plan unavailable (preis_quelle)."""
    return _deckt(R, jetzt.timestamp(), _tag(jetzt, tz, 1))


def dazu(alt, neu, jetzt, tz):
    """neue Reihe ueber die alte gelegt: was die neue Antwort nicht nennt, bleibt (Preise stehen fest); Vergangenes vor heute faellt weg."""
    ab, neu = _tag(jetzt, tz, 0), list(neu or [])
    return sorted([p for p in alt or [] if p[0] >= ab and not any(s < p[1] and e > p[0] for s, e, _w in neu)] + neu)


def holen(alt, hole, jetzt, tz):
    """ZWEITE_QUELLE_V1: alt = {'R', 'abruf', 'ersatz', 'um2'} vom letzten Mal oder None, hole(url) -> dict (wirft). Energy-Charts zuerst; fehlt danach ein Viertel von heute oder morgen,
    obwohl es feststehen muesste, die zweite Quelle, nur fuer die Luecken und hoechstens je ZWEITE_NOCHMAL_S. ersatz: Viertelanfaenge, die von ihr stammen.
    -> (neuer Stand, [Gruende], geholt). Wirft nie."""
    neu = dict(alt or {})
    ersatz, gruende, geholt = set(neu.get('ersatz') or ()), [], False
    ganz = lambda: deckt_rest(neu.get('R'), jetzt, tz) and deckt_morgen(neu.get('R'), jetzt, tz)   # noqa: E731
    if ganz() and not ersatz:
        return neu, gruende, geholt
    iso = jetzt.astimezone(tz).isoformat(timespec='seconds')
    try:
        N = reihe(hole(url(jetzt, tz)))
        neu.update(R=dazu(neu.get('R'), N, jetzt, tz), abruf=iso)
        ersatz = {s for s in ersatz if not any(a <= s < b for a, b, _w in N)}
        geholt = True
    except Exception as x:   # noqa: BLE001
        gruende.append(('%s: %s' % (type(x).__name__, x))[:120])
    um, um2 = jetzt.timestamp(), neu.get('um2')
    fehlt = not deckt_rest(neu.get('R'), jetzt, tz) or (not deckt_morgen(neu.get('R'), jetzt, tz) and jetzt.astimezone(tz).hour >= MORGEN_AB_H[0 if gruende else 1])
    if ZWEITE and fehlt and not (um2 is not None and 0 <= um - um2 < ZWEITE_NOCHMAL_S):
        neu['um2'] = um
        try:
            da = [p for p in neu.get('R') or [] if p[0] >= _tag(jetzt, tz, 0)]
            R = dazu(reihe2(hole(url2(jetzt, tz)), jetzt, tz), da, jetzt, tz)
            ersatz |= {p[0] for p in R} - {p[0] for p in da}
            neu.update(R=R, abruf=iso)
            geholt = True
        except Exception as x:   # noqa: BLE001
            gruende.append(('%s: %s' % (type(x).__name__, x))[:120])
    neu['ersatz'] = sorted(s for s in ersatz if s >= _tag(jetzt, tz, 0))
    return neu, gruende, geholt


def zustand(R, jetzt, tz, abruf=None, ersatz=()):
    """R aus reihe() -> {'state', 'attributes'} fuer EID; deckt sie die Zeit jetzt nicht, unavailable mit Grund. abruf: ISO-Zeit des Abrufs.
    ersatz: die Viertel aus der zweiten Quelle; steht dort noch ein kommendes, sagt es das Attribut ersatz."""
    t = jetzt.timestamp()
    w = next((x for s, e, x in R or [] if s <= t < e), None)
    if w is None:
        return {'state': 'unavailable', 'attributes': {'grund': 'Boersenpreis fuer jetzt fehlt', 'unit_of_measurement': 'ct/kWh', 'fassung': FASSUNG}}
    iso = lambda x: _dt.datetime.fromtimestamp(x, tz).isoformat()   # noqa: E731
    e2 = any(s + 900 > t for s in ersatz or ())
    return {'state': '%.3f' % w,
            'attributes': {'unit_of_measurement': 'ct/kWh', 'friendly_name': 'B\u00f6rsenstrompreis (netto)', 'reihe': [[iso(s), iso(e), round(x, 3)] for s, e, x in R],
                           'reihe_einheit': 'ct/kWh', 'morgen': deckt_morgen(R, jetzt, tz), 'quelle': quelle(R, ersatz, t),
                           **({'ersatz': ERSATZ_TEXT} if e2 else {}), 'stand': abruf or jetzt.astimezone(tz).isoformat(timespec='seconds'), 'fassung': FASSUNG}}


def quelle(R, ersatz, ab=0.0):
    """welche Dienste die Viertel ab ab (unix) nennen"""
    E = set(ersatz or ())
    zwei = any(s + 900 > ab for s in E)
    return QUELLE if not zwei else QUELLE2 if all(s in E for s, e, _w in R if e > ab) else QUELLE + ' und ' + QUELLE2


def heute_lage(R, jetzt, tz):
    """Fuer die Einrichtung: {jetzt, mittel, von, bis} des heutigen Tags in ct/kWh (netto, ohne Aufschlag) oder None, wenn die Reihe jetzt nicht deckt."""
    t, d = jetzt.timestamp(), jetzt.astimezone(tz).date()
    H = [(s, e, w) for s, e, w in R or [] if _dt.datetime.fromtimestamp(s, tz).date() == d]
    j = next((w for s, e, w in H if s <= t < e), None)
    if j is None:
        return None
    return {'jetzt': j, 'mittel': sum((e - s) * w for s, e, w in H) / sum(e - s for s, e, _w in H), 'von': min(w for _s, _e, w in H), 'bis': max(w for _s, _e, w in H)}


def selbsttest():
    from zoneinfo import ZoneInfo
    tz = ZoneInfo('Europe/Berlin')
    ok, fehl = [0], []

    def ck(b, t):
        if b:
            ok[0] += 1
        else:
            fehl.append(t)
            print('FEHL ' + t)

    def antw(tag, tage=2, m=15, f=lambda i: 100.0 + i, **kw):
        a = _dt.datetime(*tag, tzinfo=tz).timestamp()
        b = _dt.datetime.combine(_dt.date(*tag) + _dt.timedelta(days=tage), _dt.time(0), tzinfo=tz).timestamp()
        n = int(round((b - a) / 60 / m))
        d = {'bidding_zone': 'DE-LU', 'unit': 'EUR / MWh', 'interval_minutes': m, 'license': 'CC BY 4.0 (x) from Bundesnetzagentur | SMARD.de',
             'data': [{'timestamp': _dt.datetime.fromtimestamp(a + 60 * m * i, tz).isoformat(), 'values': {'day_ahead_price': f(i)}} for i in range(n)]}
        d.update(kw)
        return d

    def wirft(a, wort):
        try:
            reihe(a)
        except ValueError as x:
            return wort in str(x)
        return False
    J = _dt.datetime(2026, 12, 22, 14, 5, tzinfo=tz)
    R = reihe(antw((2026, 12, 22)))
    z = zustand(R, J, tz)
    ck(len(R) == 192 and z['state'] == '15.600', '145 EUR/MWh-Skala: 156 EUR/MWh = 15,6 ct (%s)' % z['state'])
    ck(z['attributes']['morgen'] is True and deckt_morgen(reihe(antw((2026, 12, 22), 1)), J, tz) is False, 'morgen da / noch offen')
    ck(url(J, tz) == BASIS + '?bzn=DE-LU&start=2026-12-22&end=2026-12-23', 'url')
    ck(url(_dt.datetime(2026, 12, 22, 23, 30, tzinfo=_dt.timezone.utc), tz).endswith('start=2026-12-23&end=2026-12-24'), 'url: Ortstag, nicht UTC')
    for t_, n_ in (((2026, 3, 29), 92), ((2026, 10, 25), 100)):
        R_ = reihe(antw(t_, 1))
        ck(len(R_) == n_ and all(b_[0] == a_[1] for a_, b_ in zip(R_, R_[1:])), 'Umstelltag %d Viertel ohne Luecke' % n_)
    ck(zustand(reihe(antw((2026, 12, 20), 1)), J, tz)['state'] == 'unavailable', 'alte Reihe -> unavailable, nie der letzte Preis')
    luecke = [p for i, p in enumerate(R) if i != 80]   # heute 20:00 fehlt
    ck(deckt_rest(R, J, tz) and not deckt_rest(luecke, J, tz), 'Rest von heute gedeckt / Luecke am Abend')
    ck(dazu(R, luecke, J, tz) == R and dazu(None, R, J, tz) == R and dazu(R, [], J + _dt.timedelta(days=1), tz) == R[96:], 'dazu: eine Luecke der neuen Antwort loescht nichts, gestern faellt weg')
    ck(dazu(R, [(R[3][0], R[3][1], 1.0)], J, tz)[3][2] == 1.0, 'dazu: der neue Preis gewinnt')
    ck(zustand([], J, tz)['state'] == 'unavailable', 'leer -> unavailable')
    ck(len(reihe(antw((2026, 12, 22), f=lambda i: None if i == 5 else -20.0))) == 191, 'Viertel ohne Zahl fehlt; negative Preise gelten')
    ck(wirft(antw((2026, 12, 22), unit='ct/kWh'), 'Einheit') and wirft(antw((2026, 12, 22), bidding_zone='AT'), 'Zone')
       and wirft(antw((2026, 12, 22), license='private use only'), 'Lizenz') and wirft(antw((2026, 12, 22), f=lambda i: 99999.0), 'unplausibel')
       and wirft(antw((2026, 12, 22), f=lambda i: None), 'keine Preise') and wirft(None, 'keine Antwort') and wirft(antw((2026, 12, 22), interval_minutes=7), 'Raster'), 'Gegenproben werfen')
    hl = heute_lage(R, J, tz)
    ck(hl and abs(hl['jetzt'] - 15.6) < 1e-9 and abs(hl['mittel'] - 14.75) < 1e-9 and hl['von'] == 10.0 and abs(hl['bis'] - 19.5) < 1e-9 and heute_lage([], J, tz) is None, 'heute_lage nur aus heute (%s)' % hl)
    N = zustand(reihe(antw((2026, 12, 22), f=lambda i: -10.0 if 40 <= i < 44 else 0.0 if i == 44 else 50.0)), J, tz)
    ng = negativ(N)
    ck(sorted(ng) == [int(_dt.datetime(2026, 12, 22, 10, 0, tzinfo=tz).timestamp()) + 900 * i for i in range(4)], 'negativ: genau die Viertel unter null, die Null zaehlt nicht (%s)' % sorted(ng))
    for z_ in (None, {'state': 'unavailable'}, {'attributes': {'reihe': []}}, {'attributes': {'reihe': [['2026-12-22T10:00:00+01:00', '2026-12-22T10:10:00+01:00', -1.0]]}}):
        try:
            negativ(z_)
            ck(False, 'negativ nimmt %s' % z_)
        except ValueError:
            ck(True, '')
    ck([fuer_einspeisung({'dinge': [{'platz': 'netz', 'kennwerte': k_}]}) for k_ in ({'einspeisung_null_negativ': 1}, {'einspeisung_null_negativ': 0}, {}, None)] == [True, False, False, False]
       and not fuer_einspeisung(None) and not fuer_einspeisung({'dinge': [{'platz': 'pv', 'kennwerte': {'einspeisung_null_negativ': 1}}]}), 'fuer_einspeisung nur mit der Angabe am Platz netz')
    ck(land_fehler('DE') is None and land_fehler(None) is None and 'FR' in (land_fehler('FR') or ''), 'Land')
    ck(gewollt({'preis.tibber': {'reihe': 'preis', 'quelle': EID}}) and not gewollt({'preis.tibber': {'reihe': 'preis', 'quelle': 'sensor.epex'}}) and not gewollt({}) and not gewollt(None), 'nur wenn der Standort sie nennt')
    # ZWEITE_QUELLE_V1
    def antw2(tag, bis, tage=2, f=lambda i: 50.0 + i):
        a = _dt.datetime(*tag, tzinfo=tz).timestamp()
        b = _dt.datetime.combine(_dt.date(*tag) + _dt.timedelta(days=tage), _dt.time(0), tzinfo=tz).timestamp()
        return {'prices': [{'startsAt': _dt.datetime.fromtimestamp(a + 900 * i, tz).isoformat(), 'total': f(i)} for i in range(int((b - a) / 900))], 'knownUntil': bis}
    T, H, M = (2026, 12, 22), '2026-12-22T23:45:00+01:00', '2026-12-23T23:45:00+01:00'

    def dienst(eins, zwei, ruf):
        def hole(u):
            ruf.append(1 if u.startswith(BASIS) else 2)
            x = eins if ruf[-1] == 1 else zwei
            if x is None:
                raise OSError('504')
            return x
        return hole
    um = lambda h, m=0, tag=T: _dt.datetime(*tag, h, m, tzinfo=tz)   # noqa: E731
    ck(len(reihe2(antw2(T, H), J, tz)) == 96 and len(reihe2(antw2(T, M), J, tz)) == 192 and len(reihe2(antw2(T, '2026-12-23T00:00:00+01:00'), J, tz)) == 96
       and len(reihe2(antw2(T, '2026-12-23T12:00:00+01:00'), J, tz)) == 96, 'zweite: nur was feststeht, nur ganze Tage, nie die Vorhersage')
    ck(len(reihe2(antw2(T, '9999-12-31T00:00:00+01:00'), um(9), tz)) == 96, 'zweite: morgen steht vormittags nie fest, auch wenn der Dienst es sagt')
    for t_, n_ in (((2026, 3, 29), 47), ((2026, 10, 24), 49), (T, 48)):
        ck('hours=%d&' % n_ in url2(um(9, tag=t_), tz), 'url2: %d Stunden' % n_)
    for a_, wort in ((None, 'unlesbar'), ({'prices': []}, 'unlesbar'), (dict(antw2(T, H), knownUntil=None), 'unlesbar'), (antw2(T, '2026-12-21T23:45:00+01:00'), 'feststehenden'), (antw2(T, H, f=lambda i: 5000.0), 'unplausibel'),
                     (antw2(T, H, f=lambda i: None), 'unplausibel'), (dict(antw2(T, H), prices=antw2(T, H)['prices'][::4]), 'Raster')):
        try:
            reihe2(a_, J, tz)
            ck(False, 'zweite nimmt %s' % wort)
        except ValueError as x_:
            ck(wort in str(x_), 'zweite: %s (%s)' % (wort, x_))
    c_ = []
    s1, g1, h1 = holen(None, dienst(None, antw2(T, H), c_), um(6), tz)
    z1 = zustand(s1['R'], um(6), tz, s1['abruf'], s1['ersatz'])
    ck(c_ == [1, 2] and h1 and g1 and z1['state'] == '74.000' and z1['attributes']['ersatz'] == ERSATZ_TEXT and z1['attributes']['quelle'] == QUELLE2, 'neues Haus, Energy-Charts weg: der Preis kommt von der zweiten Quelle und sagt es (%s)' % c_)
    c_ = []
    s2, g2, _h = holen(s1, dienst(None, antw2(T, H), c_), um(6, 10), tz)
    ck(c_ == [1] and g2 and s2['R'] == s1['R'], 'sie wird nicht noch einmal gefragt, Energy-Charts schon')
    c_ = []
    s3, g3, _h = holen(s2, dienst(antw(T, 1), None, c_), um(7), tz)
    z3 = zustand(s3['R'], um(7), tz, s3['abruf'], s3['ersatz'])
    ck(c_ == [1] and not g3 and not s3['ersatz'] and 'ersatz' not in z3['attributes'] and z3['attributes']['quelle'] == QUELLE and z3['state'] == '12.800', 'Energy-Charts wieder da: es gilt sofort wieder')
    c_ = []
    v, _g, _h = holen(None, dienst(None, antw2(T, M), c_), um(14), tz)
    v, g_, _h = holen(v, dienst(antw(T), None, c_), um(15), tz)
    ck(c_ == [1, 2, 1] and not v['ersatz'] and not g_ and v['R'][0][2] == 10.0, 'heute und morgen ganz aus dem Ersatz: Energy-Charts wird trotzdem weiter gefragt und gilt dann')
    c_ = []
    s4, _g, _h = holen(s3, dienst(None, antw2(T, H), c_), um(11), tz)
    ck(c_ == [1], 'laufendes Haus, heute bekannt, vor 13 Uhr: die zweite Quelle bleibt in Ruhe')
    s5, _g, _h = holen(s4, dienst(None, antw2(T, M), c_), um(13, 5), tz)
    nacht = um(0, 5, (2026, 12, 23))
    z5 = zustand(s5['R'], nacht, tz, s5['abruf'], s5['ersatz'])
    ck(c_ == [1, 1, 2] and len(s5['ersatz']) == 96 and [p[2] for p in s5['R'][:96]] == [p[2] for p in s3['R'][:96]] and z5['state'] == '146.000' and z5['attributes']['ersatz'],
       'laufendes Haus: morgen kommt mittags dazu, heute bleibt von Energy-Charts, nach Mitternacht steht der Preis')
    c_ = []
    holen(s3, dienst(antw(T, 1), antw2(T, M), c_), um(14), tz)
    s6, g6, _h = holen(s3, dienst(antw(T, 1), antw2(T, M), c_), um(15), tz)
    ck(c_ == [1, 1, 2] and deckt_morgen(s6['R'], um(15), tz) and not g6, 'Energy-Charts antwortet, nennt morgen aber nicht: bis 15 Uhr wird gewartet, dann gilt die zweite')
    c_ = []
    s7, g7, _h = holen(None, dienst(None, None, c_), um(6), tz)
    holen(s7, dienst(None, None, c_), um(6, 10), tz)
    holen(s7, dienst(None, None, c_), um(6, 30), tz)
    ck(c_ == [1, 2, 1, 1, 2] and len(g7) == 2 and zustand(s7.get('R'), um(6), tz)['state'] == 'unavailable', 'beide weg: kein Preis, die zweite hoechstens je halbe Stunde (%s)' % c_)
    c_ = []
    ck(holen({'R': R, 'abruf': 'x'}, dienst(None, None, c_), J, tz)[1:] == ([], False) and not c_, 'alles bekannt: niemand wird gefragt')
    ck(quelle(s5['R'], s5['ersatz']) == QUELLE + ' und ' + QUELLE2, 'beide Quellen genannt')
    try:
        import importlib.util as il
        import os
        sp = il.spec_from_file_location('es_preis_quelle_t', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'preis_quelle.py'))
        pq = il.module_from_spec(sp)
        sp.loader.exec_module(pq)
        n = pq.aus_zustand(z, J, tz, {'aufschlag_ct_kwh': 15.0, 'mwst_pct': 19})
        ck(n['attributes'].get('viertel_status') == 'OK' and len(n['attributes']['morgen_viertel']) == 96 and abs(float(n['state']) - 1.19 * 30.6) < 1e-3, 'preis_quelle: (15,6 + 15) x 1,19 (%s)' % n)
    except Exception as x:   # noqa: BLE001
        ck(False, 'preis_quelle: %s: %s' % (type(x).__name__, x))
    print('%s SELBSTTEST: %d ok / %d FEHL' % (FASSUNG, ok[0], len(fehl)))
    return 0 if not fehl else 1


if __name__ == '__main__':
    import sys
    sys.exit(selbsttest() if '--selbsttest' in sys.argv else 2)
