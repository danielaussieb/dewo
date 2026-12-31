#!/usr/bin/env python3
# -*- coding: ascii -*-
"""basis.brenndauer -- BRENNDAUER_V1 (30.12.2026, OFFEN_DIVERGENZEN 329): wie lange eine Kesselfuellung heizt, misst die App an jedem Feuer selbst.

Bisher galt ueberall: 6 Stunden zu 12,7 kWh je Stunde (89 Abbraende unter einem aelteren Abgasfuehler). Im Dezember 2026 stieg der Puffer an 25 Feuern im Median um 74 kWh, aber in
3 Stunden. Solange es brannte, zaehlte der Plan also bis zu 54 kWh, die nicht mehr kamen, und sagte das naechste Feuer im Mittel 16 Stunden zu spaet an.

Gemessen wird nicht die Brenndauer, sondern wie schnell der Puffer steigt, solange es brennt: Wer nachlegt, brennt doppelt so lang, aber nicht schneller. Die Menge je Fuellung bleibt,
wie sie angegeben ist (ladung_kwh); Dauer = Menge / gemessene kWh je Stunde. Ohne diese Angabe gilt die Messung nicht: Wie viele Fuellungen in einem Feuer steckten, sieht kein
Fuehler, und mit einer angenommenen Menge bekaeme ein kleiner Ofen 11 statt 3 Stunden. Reihenfolge: die Messung (ab FEUER_MIN Feuern), sonst die Angabe brenn_h, sonst 6 Stunden. Die
Dauer ist eine Tatsache, kein Wunsch: Die Angabe hilft, bis gemessen ist, und wo kein Fuehler das Feuer sieht.
waermefelder.py ruft fortschreiben() einmal je Lauf und legt das Merkblatt (~/verteiler/brenndauer.json) ab. Rein bis auf lesen()/schreiben(). Standardbibliothek."""
import datetime as dt
import json
import math
import os

FASSUNG = 'BRENNDAUER_V1'
REL = os.path.join('verteiler', 'brenndauer.json')
FEUER_MIN, FEUER_MAX = 3, 15      # so viele Feuer braucht eine Messung; der Median nimmt die juengsten
NACH_H = 0.8                      # so lange nach dem Ausgehen steigt der Puffer noch (gemessen 8 bis 28 kWh)
LUECKE_H = 0.8                    # laenger kein Lauf mit lesbaren Fuehlern: dieses Feuer zaehlt nicht
H_MAX, KWH_MAX = 48.0, 1000.0     # mehr ist kein Feuer, sondern eine kaputte Datei oder ein kaputter Fuehler
H_MIN, KWH_MIN = 1.0, 10.0        # kuerzer oder schwaecher ist kein Feuer, an dem man etwas misst
DAUER_H = (1.0, 12.0)             # der Plan rechnet nie mit weniger oder mehr


def _z(v):
    try:
        return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) else None
    except OverflowError:   # eine ganze Zahl jenseits jeder Kommazahl
        return None


def _feuer(m):
    """-> die brauchbaren Feuer des Merkblatts; was kein gemessenes Feuer sein kann, faellt weg."""
    F = m.get('feuer') if isinstance(m, dict) else None
    return [x for x in (F if isinstance(F, list) else []) if isinstance(x, dict) and H_MIN <= (_z(x.get('h')) or 0.0) <= H_MAX and KWH_MIN <= (_z(x.get('kwh')) or 0.0) <= KWH_MAX]


def lesen(heim):
    """-> Merkblatt; ohne oder mit kaputter Datei leer. Wirft nie."""
    try:
        with open(os.path.join(heim, REL), encoding='utf-8') as f:
            m = json.load(f)
        return m if isinstance(m, dict) and m.get('fassung') == FASSUNG and isinstance(m.get('feuer'), list) else {}
    except (OSError, ValueError, RecursionError):
        return {}


def schreiben(heim, m):
    p = os.path.join(heim, REL)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p + '.tmp', 'w', encoding='utf-8') as f:
        json.dump(m, f)
    os.replace(p + '.tmp', p)


def fortschreiben(m, brennt, inhalt_kwh, jetzt):
    """Ein Lauf des Waermeplans: brennt True/False/None (unbekannt: nichts lernen), inhalt_kwh = was die Pufferfuehler zeigen. -> neues Merkblatt."""
    F = _feuer(m); L, p, t = m.get('laeuft'), _z(inhalt_kwh), jetzt.timestamp()
    L = dict(L) if isinstance(L, dict) and all(_z(L.get(k)) is not None for k in ('von', 'an', 'lauf', 'start', 'hoch')) and (L.get('aus') is None or _z(L['aus']) is not None) else None
    kalt = _z(m.get('kalt'))   # wann zuletzt sicher kein Feuer war: nur wer den Anfang gesehen hat, misst das ganze Feuer
    if L and brennt is not None and not 0.0 <= t - L['lauf'] <= LUECKE_H * 3600.0:
        L = dict(L, halb=True) if brennt else None   # die App stand: wann es ausging, weiss niemand. Brennt es noch, ist es der Rest desselben Feuers und zaehlt nicht
    if brennt is not None and p is not None:
        kalt = kalt if brennt else t
        if brennt:
            L = L or dict({'von': t, 'an': t, 'start': p, 'hoch': p}, **({} if kalt is not None and 0.0 <= t - kalt <= LUECKE_H * 3600.0 else {'halb': True}))
            L['an'] = t; L.pop('aus', None)      # kurz kalt (Tuer auf zum Nachlegen) ist dasselbe Feuer
        elif L and L.get('aus') is None:
            L['aus'] = t
        if L:
            L['lauf'] = t; L['hoch'] = max(L['hoch'], p)
            if L.get('aus') is not None and t - L['an'] >= NACH_H * 3600.0:
                h, kwh = ((L['an'] + L['aus']) / 2.0 - L['von']) / 3600.0, L['hoch'] - L['start']
                x = {'d': jetzt.date().isoformat(), 'h': round(h, 2), 'kwh': round(kwh, 1)}
                F += [] if L.get('halb') else _feuer({'feuer': [x]})
                L = None
    return dict({'fassung': FASSUNG, 'feuer': F[-FEUER_MAX:]}, **dict({'laeuft': L} if L else {}, **({} if kalt is None else {'kalt': kalt})))


def tempo(m):
    """-> (kWh je Stunde, um die der Puffer steigt, solange es brennt; Zahl der Feuer) oder None."""
    r = sorted(x['kwh'] / x['h'] for x in _feuer(m)[-FEUER_MAX:])
    n = len(r)
    return ((r[(n - 1) // 2] + r[n // 2]) / 2.0, n) if n >= FEUER_MIN else None


def dauer(m, netto_kwh, angabe_h=None, vorgabe_h=6.0, haus_kwh_h=0.0, bekannt=True):
    """-> (Stunden, 'gemessen an n Feuern' | 'Angabe' | 'Vorgabe', gemessen True/False). netto_kwh: Menge je Fuellung im Puffer; mit haus_kwh_h ist sie brutto (Angabe ladung_kwh),
    das Haus nimmt so viel davon. bekannt False: die Menge ist nur angenommen (keine Angabe ladung_kwh), dann gilt die Messung nicht. Auf Viertelstunden gerundet: der Plan soll nicht nach jedem Feuer anders rechnen."""
    r = tempo(m) if bekannt else None
    if r is not None and netto_kwh > 0.0:
        return min(DAUER_H[1], max(DAUER_H[0], round(4.0 * netto_kwh / (r[0] + max(0.0, haus_kwh_h))) / 4.0)), 'gemessen an %d Feuern' % r[1], True
    return (float(angabe_h), 'Angabe', False) if _z(angabe_h) else (float(vorgabe_h), 'Vorgabe', False)


def selbsttest():
    ok, fehl = [0], []

    def ck(gut, text):
        ok[0] += bool(gut)
        if not gut:
            fehl.append(text); print('FEHL', text)

    t0 = dt.datetime(2026, 12, 24, 21, 52, tzinfo=dt.timezone.utc)

    def spiel(reihe, m=None, ab=t0, schritt=15, gesehen=True):
        """reihe: (brennt, kWh) je Lauf"""
        m = dict(m or {}, **({'kalt': ab.timestamp() - 900.0} if gesehen else {}))   # davor war der Kessel kalt
        for i, (b, p) in enumerate(reihe):
            m = fortschreiben(m, b, p, ab + dt.timedelta(minutes=schritt * i))
        return m

    # zwei echte Feuer (24. und 26.12.2026, Anzeige des Puffers je Viertelstunde) und eines mit Nachlegen (22.12.)
    f24 = [(True, x) for x in (27.2, 27.7, 30.9, 37.4, 48.4, 63.6, 73.3, 81.2, 86.6, 90.1, 93.4, 94.6, 95.9)] + [(False, x) for x in (100.8, 100.8, 100.5, 101.0, 100.8)]
    f26 = [(True, x) for x in (7.9, 8.5, 13.9, 23.3, 37.3, 51.8, 61.7, 69.0, 74.7, 78.6, 81.5, 83.7, 85.7)] + [(False, x) for x in (93.9, 95.4, 95.4, 95.6, 95.7)]
    f22 = [(True, x) for x in (3.6, 5.7, 9.9, 14.8, 23.0, 32.9, 42.7, 52.4, 61.2, 66.8, 71.3, 74.8, 77.0, 79.8, 81.8, 83.3, 89.1, 105.6, 122.8, 134.2, 141.3)] + [(False, x) for x in (149.2, 150.3, 150.3, 150.0)]
    m = spiel(f24)
    ck(len(m['feuer']) == 1 and 'laeuft' not in m, 'ein Feuer, das ausging, steht im Merkblatt')
    ck(m['feuer'][0] == {'d': '2026-12-25', 'h': 3.12, 'kwh': 73.8}, 'mit Dauer und Anstieg samt dem, was nach dem Ausgehen noch kam: %r' % m['feuer'][0])
    ck(dauer(m, 76.2) == (6.0, 'Vorgabe', False) and dauer(m, 76.2, 4.0) == (4.0, 'Angabe', False), 'ein Feuer reicht nicht: es gilt die Angabe, ohne sie die Vorgabe')
    m = spiel(f22, m, t0 + dt.timedelta(days=1)); m = spiel(f26, m, t0 + dt.timedelta(days=2))
    ck(len(m['feuer']) == 3 and dauer(m, 76.2) == (2.75, 'gemessen an 3 Feuern', True), 'drei Feuer reichen: %r' % (dauer(m, 76.2),))
    einzeln, doppelt = [x['kwh'] / x['h'] for x in (m['feuer'][2], m['feuer'][1])]
    ck(abs(einzeln - doppelt) < 1.0 and m['feuer'][1]['h'] > 5.0, 'wer nachlegt, brennt laenger, aber nicht schneller: die Dauer je Fuellung bleibt (%.1f und %.1f kWh/h)' % (einzeln, doppelt))
    ck(dauer(m, 76.2, 6.0)[0] == 2.75, 'die Messung geht der Angabe vor')
    ck(dauer({'feuer': [{'h': 3.0, 'kwh': 75.0}] * 3}, 90.0, haus_kwh_h=5.0)[0] == 3.0, 'Menge brutto angegeben: das Haus nimmt seinen Teil davon')
    ck(dauer({'feuer': [{'h': 5.0, 'kwh': 10.0}] * 3}, 76.2)[0] == 12.0 and dauer({'feuer': [{'h': 1.0, 'kwh': 300.0}] * 3}, 76.2)[0] == 1.0, 'nie unter einer, nie ueber zwoelf Stunden')
    # Tuer auf zum Nachlegen: ein Lauf sieht den Kessel kurz kalt
    k = f22[:16] + [(False, 83.0)] + f22[16:]
    ck(len(spiel(k)['feuer']) == 1 and spiel(k)['feuer'][0]['h'] > 5.0, 'kurz kalt beim Nachlegen: ein Feuer, nicht zwei')
    ck(spiel(f24[:8] + [(None, None)] * 2 + f24[8:])['feuer'][0]['kwh'] == 73.8, 'der Fuehler ist kurz nicht lesbar: das Feuer zaehlt weiter')
    ck(spiel(f24[:6], None)['laeuft']['start'] == 27.2 and not spiel(f24[:6])['feuer'], 'es brennt noch: gemerkt, nicht gezaehlt')
    halb = spiel(f24[:6]); weit = t0 + dt.timedelta(hours=9)
    x = spiel(f24[13:], halb, weit); ck(x['feuer'] == [] and 'laeuft' not in x, 'die App stand, waehrend es ausging: das Feuer zaehlt nicht')
    ck(spiel([(True, 20.0)] * 3 + [(False, 21.0)] * 5)['feuer'] == [], 'ein Strohfeuer unter einer Stunde zaehlt nicht')
    ck(spiel([(True, 20.0)] * 12 + [(False, 21.0)] * 5)['feuer'] == [], 'ein Feuer, das den Puffer nicht waermt, zaehlt nicht')
    ck(len(fortschreiben({'feuer': [{'h': 3.0, 'kwh': 75.0}] * 40}, False, 10.0, t0)['feuer']) == FEUER_MAX, 'nur die juengsten zaehlen')
    ck(fortschreiben({'feuer': 'kaputt', 'laeuft': 5}, None, None, t0) == {'fassung': FASSUNG, 'feuer': []}, 'ein kaputtes Merkblatt heilt')
    ck(spiel(f24[7:], halb, t0 + dt.timedelta(hours=1.25 + 1.0))['feuer'] == [], 'die App stand mitten im Feuer: der Rest ist kein eigenes Feuer')
    ck(dauer({'feuer': [5, None, {'h': 3.0, 'kwh': 10 ** 400}, {'h': 3.0, 'kwh': -15.0}, {'h': 'x'}]}, 76.2, 5.0, haus_kwh_h=5.0) == (5.0, 'Angabe', False), 'Unsinn im Merkblatt: es gilt die Angabe, kein Absturz')
    ck(dauer({'feuer': [None] + [{'h': 3.0, 'kwh': 75.0}] * 3}, 75.0)[0] == 3.0, 'ein kaputter Eintrag nimmt den guten nichts')
    un = spiel([(None, None)] * 5 + f24[12:], spiel(f24[:7]), t0 + dt.timedelta(hours=1.75))
    ck(un['feuer'] == [], 'nach langer Luecke zuerst unlesbar, dann brennt es noch: der Rest zaehlt nicht (%r)' % un['feuer'])
    ck(spiel(f24, {'kalt': t0.timestamp() - 7200.0}, gesehen=False)['feuer'] == [] and fortschreiben({}, True, 9.0, t0)['laeuft'].get('halb') is True, 'wer den Anfang nicht sah, misst nicht')
    ck(len(spiel(f26, spiel(f24, {'kalt': t0.timestamp() - 7200.0}, gesehen=False), t0 + dt.timedelta(hours=4.5))['feuer']) == 1, 'das naechste ganze Feuer zaehlt wieder')
    ck(dauer({'feuer': [{'h': 3.0, 'kwh': 84.0}] * 14 + [{'h': 1.5, 'kwh': 30.0}]}, 76.2)[1] == 'gemessen an 15 Feuern', 'ein schwaches Feuer nimmt den anderen nichts')
    ck(dauer({'feuer': [{'h': 6.0, 'kwh': 40.0}] * 3}, 76.2, 3.0, bekannt=False)[0] == 3.0, 'kleiner Ofen, jedes Mal nachgelegt: ohne Angabe der Menge bleibt seine Dauer')
    kl = {'feuer': [{'h': 3.0, 'kwh': 20.0}] * 3}
    ck(dauer(kl, 76.2, 3.0, bekannt=False) == (3.0, 'Angabe', False) and dauer(kl, 20.0, 5.0)[0] == 3.0, 'kleiner Ofen: ohne Angabe der Menge gilt seine Angabe der Dauer, mit ihr die Messung')
    ck({k: v for k, v in fortschreiben({'feuer': [], 'laeuft': {'von': 1.0, 'an': 1.0, 'lauf': t0.timestamp(), 'start': 1.0, 'hoch': 1.0, 'aus': 'x'}}, False, 5.0, t0).items() if k != 'kalt'} == {'fassung': FASSUNG, 'feuer': []}, 'ein kaputtes laufendes Feuer legt das Lernen nicht still')
    import tempfile
    with tempfile.TemporaryDirectory() as heim:
        ck(lesen(heim) == {}, 'ohne Datei leer')
        schreiben(heim, m)
        ck(lesen(heim) == m, 'Merkblatt geschrieben und gelesen')
        with open(os.path.join(heim, REL), 'w', encoding='utf-8') as f:
            f.write('{halb')
        ck(lesen(heim) == {}, 'halbe Datei: leer, kein Absturz')
        with open(os.path.join(heim, REL), 'w', encoding='utf-8') as f:
            f.write('[' * 200000)
        ck(lesen(heim) == {}, 'endlos geschachtelte Datei: leer, kein Absturz')
    print('%s SELBSTTEST: %d ok / %d FEHL' % (FASSUNG, ok[0], len(fehl)))
    return 0 if not fehl else 1


if __name__ == '__main__':
    import sys
    sys.exit(selbsttest() if '--selbsttest' in sys.argv else 2)
