# -*- coding: ascii -*-
"""basis.boersenpreis -- BOERSENPREIS_V1 (22.12.2026, BAU_2026-12-70_PREIS_PV Abschn. 5): der Boersenpreis (Day-Ahead) fuer Haeuser mit dynamischem
Tarif ohne Preisquelle in Home Assistant oder evcc.

Quelle: Energy-Charts (Fraunhofer ISE), api.energy-charts.info/v2/price, ohne Anmeldung, hoechstens 2 Abfragen je Minute. Gemessen 22.12.2026:
  {resolution PT15M, interval_minutes 15, unit 'EUR / MWh', license 'CC BY 4.0 (...) from Bundesnetzagentur | SMARD.de',
   data [{timestamp '2026-12-22T00:00:00+01:00', values {day_ahead_price 145.58}}, ...]}
start/end sind Kalendertage (end eingeschlossen); fehlt der Preis fuer morgen noch, endet die Reihe heute (kein Fehler).
Frei verwendbar (CC BY 4.0) ist nur die Zone DE-LU -- darum nur DE und LU, und die Antwort muss die Lizenz selbst nennen.

Die App (start.py BOERSENPREIS_APP_V1) holt sie, sobald eine Normierung des Standorts die Entity nennt, und legt zustand() als Overlay
sensor.es_boersenpreis ins Lesetor: Boersenpreis netto in ct/kWh, Attribut reihe [[start, ende, ct], ...] (Form 'liste:reihe' von preis_quelle).
Aufschlag und Mehrwertsteuer rechnet erst die Form der Normierung dazu. Nur Standardbibliothek, rein (kein Netz, keine Uhr ausser Argument).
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


def zustand(R, jetzt, tz, abruf=None):
    """R aus reihe() -> {'state', 'attributes'} fuer EID; deckt sie die Zeit jetzt nicht, unavailable mit Grund. abruf: ISO-Zeit des Abrufs."""
    t = jetzt.timestamp()
    w = next((x for s, e, x in R or [] if s <= t < e), None)
    if w is None:
        return {'state': 'unavailable', 'attributes': {'grund': 'Boersenpreis fuer jetzt fehlt', 'unit_of_measurement': 'ct/kWh', 'fassung': FASSUNG}}
    iso = lambda x: _dt.datetime.fromtimestamp(x, tz).isoformat()   # noqa: E731
    return {'state': '%.3f' % w,
            'attributes': {'unit_of_measurement': 'ct/kWh', 'friendly_name': 'B\u00f6rsenstrompreis (netto)', 'reihe': [[iso(s), iso(e), round(x, 3)] for s, e, x in R],
                           'reihe_einheit': 'ct/kWh', 'morgen': deckt_morgen(R, jetzt, tz), 'quelle': QUELLE,
                           'stand': abruf or jetzt.astimezone(tz).isoformat(timespec='seconds'), 'fassung': FASSUNG}}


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
