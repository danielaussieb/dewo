# -*- coding: ascii -*-
"""basis.pv_ersatz -- PV_ERSATZ_V1 (20.12.2026, Luecke F2/F3 der RECHERCHE_2026-12-70_UNIVERSELL, Bauform BAU_2026-12-70_PREIS_PV).

Die eigene PV-Prognose fuer Standorte ohne Prognose-Dienst (und fuer die Tage hinter dessen Horizont): je Dach die Strahlung auf die
Modulebene von Open-Meteo (global_tilted_irradiance, W/m2, Mittel der VORANGEHENDEN Stunde laut open-meteo.com/en/docs) mal kWp mal
Systemfaktor, mit Temperatur-Abschlag der Zellen; Summe der Daecher, hoechstens die AC-Leistung des Wechselrichters.

  Wh(Stunde) = GTI/1000 x kWp x 1000 x (1 - verlust) x (1 + GAMMA x (T_zelle - 25)),  T_zelle = T_luft + GTI x ZELLE_K_JE_W

Die App (start.py PV_ERSATZ_APP_V1) holt je Dach einmal je Stunde die Abfrage aus url() und legt das Ergebnis von zustand() als Overlay
sensor.es_pv_ersatz ins Lesetor; dessen Attribut wh_period hat die Form, die basis/pv_quelle.py liest (wie Open-Meteo Solar Forecast).
Der Verteiler kappt Schnee an der Quelle (vt_10 schnee_anwenden) -- hier also nie ein Schnee-Abschlag (sonst doppelt).
Ausrichtung als Kompass (90 Ost, 180 Sued, 270 West); Open-Meteo zaehlt 0 = Sued, -90 = Ost, 90 = West -> azimut = kompass - 180.

Kennwerte am Ding pv (Katalog, Einrichtung fragt nur ohne Prognose-Dienst): dach1_kwp .. dach6_kwp, dach1_neigung_grad .., dach1_richtung_grad ..,
pv_verlust_pct (Vorgabe 14), pv_wr_kw (optional, Kappung aller Daecher zusammen); PV_WR_V1: dach<n>_wr = Nummer k seines Wechselrichters und wr<k>_kw dessen Grenze. Ein Dach zaehlt, wenn sein kWp gesetzt und nicht 0 ist; Neigung/Richtung fehlen -> Befund.
Nur Standardbibliothek, rein (keine Uhr ausser Argument, kein Netz). zustand() wirft nie.
"""
import datetime as _dt
import math

FASSUNG = 'PV_ERSATZ_V3'   # V3 (26.12.2026): PV_WR_V1 (Kappung je Wechselrichter)
EID = 'sensor.es_pv_ersatz'
DAECHER = 6   # PV_ERSATZ_V2 (21.12.2026): sechs statt drei -- Haeuser mit Ost/West/Sued, Garage und Gaube; je Dach eine Abfrage je Stunde
VERLUST_VORGABE_PCT = 14.0   # Leitungen, Wechselrichter, Verschmutzung, Fehlanpassung: PVGIS-Vorgabe fuer kristalline Module
GAMMA = -0.0037              # Leistungs-Temperaturkoeffizient je K (kristallines Si, typisch -0,35..-0,40 %/K)
ZELLE_K_JE_W = 0.03          # Zelle ueber Luft je W/m2 (NOCT-Naeherung: 800 W/m2 -> +24 K)
TAGE = 8
SCHNEE_VOR_TAGE = 5   # PV_SCHNEE_V1: so viele vergangene Tage holt die App mit (Schneefall und Tauen seit dem letzten Lauf; mit TAGE unter 14 Tagen zaehlt es bei Open-Meteo als eine Abfrage)
OM = 'https://api.open-meteo.com/v1/forecast'


def _zahl(x):
    if isinstance(x, bool):
        return None
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def daecher(kennwerte):
    """Kennwerte des Dings pv -> ([{kwp, neigung, azimut, nr}], [Befund]). Ein Dach ohne kWp gibt es nicht; mit kWp braucht es Neigung und Richtung."""
    k = kennwerte if isinstance(kennwerte, dict) else {}
    D, B = [], []
    for i in range(1, DAECHER + 1):
        kwp = _zahl(k.get('dach%d_kwp' % i))
        if kwp is None or kwp == 0:   # 0 = die Einrichtung hat diese Flaeche entfernt (DACH_FRAGE_V1)
            continue
        ng, ri = _zahl(k.get('dach%d_neigung_grad' % i)), _zahl(k.get('dach%d_richtung_grad' % i))
        if not 0 < kwp <= 1000:
            B.append('Dach %d: Leistung %s kWp ausserhalb 0..1000' % (i, kwp))
        elif ng is None or not 0 <= ng <= 90:
            B.append('Dach %d: Neigung fehlt oder ausserhalb 0..90 Grad' % i)
        elif ri is None or not 0 <= ri <= 360:
            B.append('Dach %d: Himmelsrichtung fehlt oder ausserhalb 0..360 Grad' % i)
        else:
            D.append({'nr': i, 'kwp': kwp, 'neigung': ng, 'azimut': ((ri - 180.0 + 180.0) % 360.0) - 180.0})
    return D, B


def kappen(je, kennwerte):
    """PV_WR_V1, rein: je = {dach_nr: {stunde: Wh}} -> {stunde: Wh} der ganzen Anlage. Flaechen am selben Wechselrichter (dach<n>_wr = k) zusammen hoechstens wr<k>_kw;
    kennt jede Flaeche die Grenze ihres Wechselrichters, sagt pv_wr_kw nichts Neues und gilt nicht, sonst begrenzt es wie bisher alles zusammen."""
    k = kennwerte if isinstance(kennwerte, dict) else {}
    G, grenze = {}, {}
    for nr in je:
        w = _zahl(k.get('dach%d_wr' % nr))
        w = int(w) if w and w > 0 else 0
        kw = _zahl(k.get('wr%d_kw' % w)) if w else None
        G.setdefault(w, []).append(nr)
        grenze[w] = kw * 1000.0 if kw and kw > 0 else None
    alle = [set(x) for x in je.values()]
    H = set.intersection(*alle) if alle else set()   # nur Stunden, die alle Daecher haben
    out = {}
    for h in H:
        s = 0.0
        for w, L in G.items():
            x = sum(je[nr][h] for nr in L)
            s += x if grenze[w] is None else min(x, grenze[w])
        out[h] = s
    wr = _zahl(k.get('pv_wr_kw'))
    if wr is not None and wr > 0 and any(g is None for g in grenze.values()):
        out = {h: min(x, wr * 1000.0) for h, x in out.items()}
    return out


def url(lat, lon, dach, schnee=False):
    """die Abfrage an Open-Meteo fuer ein Dach (eine Zeichenkette, dann formatiert -- Lehre OM_URL_V1). schnee (PV_SCHNEE_V1): mit Neuschnee, Schneehoehe und den letzten Tagen."""
    return ('%s?latitude=%.2f&longitude=%.2f&hourly=global_tilted_irradiance,temperature_2m&tilt=%.1f&azimuth=%.1f'
            '&timezone=GMT&timeformat=unixtime&forecast_days=%d' % (OM, float(lat), float(lon), dach['neigung'], dach['azimut'], TAGE)
            ).replace('temperature_2m', 'temperature_2m,snowfall,snow_depth' if schnee else 'temperature_2m') + ('&past_days=%d' % SCHNEE_VOR_TAGE if schnee else '')


def ohne_vortage(antwort):
    """PV_SCHNEE_V1, rein: dieselbe Antwort ohne die vergangenen Tage (url mit schnee) -- fuer die Prognose, die davon nichts wissen soll."""
    h = (antwort or {}).get('hourly') if isinstance(antwort, dict) else None
    return dict(antwort, hourly={k: v[24 * SCHNEE_VOR_TAGE:] if isinstance(v, list) else v for k, v in h.items()}) if isinstance(h, dict) else antwort


def dach_wh(antwort, dach, verlust_pct=VERLUST_VORGABE_PCT):
    """Open-Meteo-Antwort (dict, timeformat unixtime) -> {Stundenanfang unix: Wh} oder wirft ValueError mit Grund.
    Der Wert zum Zeitpunkt t ist das Mittel von [t-1h, t) -> gehoert zur Stunde, die bei t-3600 beginnt."""
    h = (antwort or {}).get('hourly') if isinstance(antwort, dict) else None
    if not isinstance(h, dict):
        raise ValueError('Open-Meteo ohne hourly')
    t, g, ta = h.get('time'), h.get('global_tilted_irradiance'), h.get('temperature_2m')
    if not (isinstance(t, list) and isinstance(g, list) and isinstance(ta, list) and len(t) == len(g) == len(ta) and len(t) >= 24):
        raise ValueError('Open-Meteo: Reihen fehlen oder ungleich lang')
    f = (1.0 - verlust_pct / 100.0) * dach['kwp']
    out = {}
    for ti, gi, tl in zip(t, g, ta):
        ti, gi, tl = _zahl(ti), _zahl(gi), _zahl(tl)
        if ti is None:
            raise ValueError('Open-Meteo: Zeit unlesbar')
        if gi is None:   # Open-Meteo liefert am Ende des Horizonts null: die Stunde fehlt (nie 0 geraten)
            continue
        gi = max(0.0, gi)
        tz_ = (tl if tl is not None else 25.0) + gi * ZELLE_K_JE_W
        out[ti - 3600.0] = gi * f * max(0.0, 1.0 + GAMMA * (tz_ - 25.0))
    if not out:
        raise ValueError('Open-Meteo: keine Strahlung')
    return out


def zustand(antworten, kennwerte, jetzt, tz):
    """antworten: {dach_nr: Open-Meteo-dict | Ausnahme} -> {'state', 'attributes'} fuer EID. Fehlt ein Dach, gibt es keine Teil-Prognose. Wirft nie."""
    def tot(g):
        return {'state': 'unavailable', 'attributes': {'grund': str(g)[:200], 'unit_of_measurement': 'kWh', 'fassung': FASSUNG}}
    try:
        k = kennwerte if isinstance(kennwerte, dict) else {}
        D, B = daecher(k)
        if B:
            return tot(B[0])
        if not D:
            return tot('keine Daecher angegeben')
        vl = _zahl(k.get('pv_verlust_pct'))
        vl = VERLUST_VORGABE_PCT if vl is None else vl
        if not 0 <= vl < 100:
            return tot('Verlust %s %% ausserhalb 0..99' % vl)
        je = {}
        for d in D:
            a = (antworten or {}).get(d['nr'])
            if not isinstance(a, dict):
                return tot('Dach %d: keine Antwort von Open-Meteo (%s)' % (d['nr'], type(a).__name__ if a is not None else 'fehlt'))
            je[d['nr']] = dach_wh(a, d, vl)
        W = kappen(je, k)
        a0 = _dt.datetime.combine(jetzt.astimezone(tz).date(), _dt.time(0), tzinfo=tz).timestamp()
        a1 = _dt.datetime.combine(jetzt.astimezone(tz).date() + _dt.timedelta(days=1), _dt.time(0), tzinfo=tz).timestamp()
        heute = sum(x for h, x in W.items() if a0 <= h < a1) / 1000.0
        return {'state': '%.3f' % heute,
                'attributes': {'unit_of_measurement': 'kWh', 'device_class': 'energy', 'friendly_name': 'PV-Prognose (eigene, aus dem Wetter)',
                               'wh_period': {_dt.datetime.fromtimestamp(h, tz).isoformat(): round(x, 1) for h, x in sorted(W.items())},
                               'daecher': len(D), 'kwp': round(sum(d['kwp'] for d in D), 2), 'verlust_pct': vl,
                               'quelle': 'Open-Meteo Strahlung auf die Modulflaeche', 'stand': jetzt.isoformat(timespec='seconds'), 'fassung': FASSUNG}}
    except Exception as x:   # noqa: BLE001
        return tot('pv_ersatz: %s: %s' % (type(x).__name__, str(x)[:80]))


def vorschau(antworten, kennwerte, jetzt, tz):
    """PV_VORSCHAU_V1, fuer die Einrichtung: -> ({datum: kWh} fuer heute und morgen (nur Tage, die ganz gedeckt sind), None) oder ({}, Grund). Wirft nie."""
    z = zustand(antworten, kennwerte, jetzt, tz)
    if z['state'] == 'unavailable':
        return {}, z['attributes'].get('grund')
    try:
        h, out = jetzt.astimezone(tz).date(), {}
        for d in (h, h + _dt.timedelta(days=1)):
            a, e = (_dt.datetime.combine(d + _dt.timedelta(days=n), _dt.time(0), tzinfo=tz).timestamp() for n in (0, 1))
            L = {u: x for u, x in ((_dt.datetime.fromisoformat(t).timestamp(), x) for t, x in z['attributes']['wh_period'].items()) if a <= u < e}
            fehlt = [i for i in range(int(round((e - a) / 3600.0))) if a + 3600.0 * i not in L]
            if all(i < 3 for i in fehlt):   # Open-Meteo beginnt um 00:00 GMT: in Mitteleuropa fehlen die ersten Nachtstunden; eine Luecke am Tag nie still als 0
                out[d.isoformat()] = round(sum(L.values()) / 1000.0, 2)
        return out, None if out else 'keine Prognose fuer heute und morgen'
    except Exception as x:   # noqa: BLE001
        return {}, 'pv_ersatz: %s' % type(x).__name__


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
    u0 = _dt.datetime(2026, 6, 21, tzinfo=tz).astimezone(_dt.timezone.utc).timestamp()
    n = 24 * TAGE

    def om(g=1000.0, t=25.0, ende_null=0):
        T = [u0 + 3600.0 * (i + 1) for i in range(n)]   # Wert zum Ende der Stunde
        G = [g if 10 <= i % 24 < 14 else 0.0 for i in range(n)]
        for i in range(ende_null):
            G[-1 - i] = None
        return {'hourly': {'time': T, 'global_tilted_irradiance': G, 'temperature_2m': [t - g * ZELLE_K_JE_W] * n}}
    K = {'dach1_kwp': 10, 'dach1_neigung_grad': 30, 'dach1_richtung_grad': 180}
    jetzt = _dt.datetime(2026, 6, 21, 9, 0, tzinfo=tz)
    z = zustand({1: om()}, K, jetzt, tz)
    # 4 h x 1000 W/m2 x 10 kWp x 0,86 bei Zelle 25 C = 34,4 kWh
    ck(z['state'] == '34.400', 'Sued 10 kWp, 4 h volle Sonne, Zelle 25 C -> 34,4 kWh (%s)' % z['state'])
    wp = z['attributes']['wh_period']
    ck(wp.get('2026-06-21T10:00:00+02:00') == 8600.0 and wp.get('2026-06-21T14:00:00+02:00') == 0.0, 'Vorstunde: Wert zum Ende 11:00 gehoert zu 10:00')
    zw = zustand({1: om(t=35.0)}, K, jetzt, tz)
    ck(abs(float(zw['state']) - 34.4 * (1 + GAMMA * 10.0)) < 0.01, 'Zelle 35 C -> 3,7 Prozent weniger (%s)' % zw['state'])
    K2 = dict(K, dach2_kwp=5, dach2_neigung_grad=90, dach2_richtung_grad=90, pv_wr_kw=12)
    z2 = zustand({1: om(), 2: om()}, K2, jetzt, tz)
    ck(z2['attributes']['wh_period']['2026-06-21T10:00:00+02:00'] == 12000.0 and z2['attributes']['daecher'] == 2, 'zwei Daecher, Kappung am WR 12 kW')
    um10 = lambda k_: zustand({1: om(), 2: om()}, k_, jetzt, tz)['attributes']['wh_period']['2026-06-21T10:00:00+02:00']   # ungekappt 8600 + 4300 Wh
    ck(um10(dict(K2, pv_wr_kw=None)) == 12900.0 and um10(dict(K2, pv_wr_kw=None, dach1_wr=1, wr1_kw=6)) == 10300.0, 'PV_WR_V1: ein Wechselrichter kappt nur seine Flaeche')
    ck(um10(dict(K2, pv_wr_kw=None, dach1_wr=1, dach2_wr=1, wr1_kw=6)) == 6000.0 and um10(dict(K2, pv_wr_kw=None, dach1_wr=1, dach2_wr=2, wr1_kw=6, wr2_kw=3)) == 9000.0, 'PV_WR_V1: zwei Flaechen an einem zaehlen zusammen, an zweien jede fuer sich')
    ck(um10(dict(K2, pv_wr_kw=5, dach1_wr=1, dach2_wr=2, wr1_kw=6, wr2_kw=3)) == 9000.0 and um10(dict(K2, pv_wr_kw=5, dach1_wr=1, wr1_kw=6)) == 5000.0 and um10(dict(K2, pv_wr_kw=5, dach1_wr=1, dach2_wr=2, wr1_kw=6, wr2_kw=0)) == 5000.0,
       'PV_WR_V1: die Grenze fuer alle zusammen gilt nur, solange eine Flaeche ohne eigene Grenze ist')
    ck(um10(dict(K2, dach1_wr=0, dach2_wr=0, wr1_kw=1)) == 12000.0, 'PV_WR_V1: ohne Zuordnung wie bisher')
    D, B = daecher(K2)
    ck(D[1]['azimut'] == -90.0 and D[0]['azimut'] == 0.0, 'Kompass -> Open-Meteo: Ost -90, Sued 0')
    ck('azimuth=-90.0' in url(50.0, 10.0, D[1]) and 'tilt=90.0' in url(50.0, 10.0, D[1]) and 'forecast_days=8' in url(50.0, 10.0, D[1]), 'url je Dach')
    us, ov = url(50.0, 10.0, D[1], True), om()
    ck('snowfall,snow_depth&tilt' in us and us.endswith('&past_days=5') and us.replace(',snowfall,snow_depth', '').replace('&past_days=5', '') == url(50.0, 10.0, D[1]), 'PV_SCHNEE_V1: url mit Schnee und Vortagen, sonst gleich')
    v5 = {'hourly': {k: ([v[0] - 3600.0 * i for i in range(120, 0, -1)] if k == 'time' else [7.0] * 120) + v for k, v in ov['hourly'].items()}}
    ck(ohne_vortage(v5) == ov and ohne_vortage(None) is None and ohne_vortage({'error': True}) == {'error': True}, 'PV_SCHNEE_V1: ohne die Vortage dieselbe Antwort')
    z3 = zustand({1: om(ende_null=5)}, K, jetzt, tz)
    ck(len(z3['attributes']['wh_period']) == n - 5, 'null am Ende -> Stunde fehlt, nie 0')
    vo = vorschau({1: om()}, K, jetzt, tz)
    ck(vo == ({'2026-06-21': 34.4, '2026-06-22': 34.4}, None), 'vorschau: heute und morgen (%s)' % (vo,))
    ck(list(vorschau({1: om()}, K, jetzt - _dt.timedelta(days=1), tz)[0]) == ['2026-06-21'], 'vorschau: ein Tag ohne Deckung fehlt, nie 0')
    lu = om()
    lu['hourly']['global_tilted_irradiance'][24 + 12] = None
    ck(list(vorschau({1: lu}, K, jetzt, tz)[0]) == ['2026-06-21'], 'vorschau: eine Luecke am Mittag -> der Tag fehlt, nie zu klein')
    ck(vorschau({}, K, jetzt, tz)[0] == {} and 'Dach 1' in vorschau({}, K, jetzt, tz)[1], 'vorschau: ohne Antwort der Grund')
    # Gegenproben
    ck(zustand({1: om()}, {'dach1_kwp': 10, 'dach1_richtung_grad': 180}, jetzt, tz)['state'] == 'unavailable', 'Neigung fehlt -> unavailable')
    ck(zustand({1: om()}, {}, jetzt, tz)['state'] == 'unavailable', 'ohne Dach -> unavailable')
    ck(zustand({1: om()}, dict(K2, dach2_kwp=0), jetzt, tz)['attributes'].get('daecher') == 1 and daecher({'dach1_kwp': 0}) == ([], []), 'kWp 0 -> diese Flaeche gibt es nicht, kein Befund')
    ck(zustand({1: om()}, K2, jetzt, tz)['state'] == 'unavailable', 'ein Dach ohne Antwort -> keine Teil-Prognose')
    ck(zustand({1: ValueError('x')}, K, jetzt, tz)['state'] == 'unavailable', 'Abruf gescheitert -> unavailable')
    kap = om()
    kap['hourly']['temperature_2m'] = kap['hourly']['temperature_2m'][:-1]
    ck(zustand({1: kap}, K, jetzt, tz)['state'] == 'unavailable', 'ungleich lange Reihen -> unavailable')
    print('%s SELBSTTEST: %d ok / %d FEHL' % (FASSUNG, ok[0], len(fehl)))
    return 0 if not fehl else 1


if __name__ == '__main__':
    import sys
    sys.exit(selbsttest() if '--selbsttest' in sys.argv else 2)
