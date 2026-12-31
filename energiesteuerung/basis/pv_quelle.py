# -*- coding: ascii -*-
"""basis.pv_quelle -- PV_QUELLE_V1 (20.12.2026, Luecke F1/F3 der RECHERCHE_2026-12-70_UNIVERSELL, Bauform BAU_2026-12-70_PREIS_PV).

Liest die PV-Prognose-KURVE aus den Attributen einer HA-Entity -- gleich, welche Integration sie liefert -- und bringt sie in EINE Form:
{Stundenanfang (unix): Wh der Stunde}. Gerufen von basis/norm.py (Quellform `reihe: pv` bzw. `reihe: pv_tag`, BAU_2026-12-70_NORMIERUNG
par. 2a REIHE_V1) und von zeitreihe.py (Stufe 2 und Auffuellen der Tage hinter dem Horizont der Quelle).

Erkannte Formen (Feldnamen aus dem Quellcode, belegt 20.12.2026):
  wh_period      {iso: Wh der Periode ab iso}   Open-Meteo Solar Forecast (60 min), Forecast.Solar-Form, unsere Ersatz-Prognose
  wh_period_15m  {iso: Wh}                      Open-Meteo Solar Forecast (15 min) -- nur, wenn wh_period fehlt
  detailedHourly [{period_start, pv_estimate}]  Solcast, pv_estimate = mittlere kW der Stunde
  detailedForecast [{period_start, pv_estimate}] Solcast, 30 min, kW
  timeseries     {start_utc, deltas_in_minutes, values}  ha-evcc (W in Punkten)
  reihe          [[iso, W], ...]               App-Overlay sensor.es_evcc_pv_heute_kwh (W in Punkten)
  watts          {iso: W}                       Punkte (Rueckfall)
Punkte (W zu Zeitpunkten) werden wie evcc solarEnergy trapezfoermig zu Wh je Stunde. Perioden (Wh oder mittlere kW je Periode) werden anteilig
auf die Stunden verteilt. Einheit kW -> W ueber norm.umrechnen. Eine Form, die nicht passt, ergibt KEINE Kurve (nie eine geratene).

Ausgabe von normiert():
  reihe pv      state = kWh des heutigen Tags, attributes: wh_period {iso Stundenanfang Ortszeit: Wh} ueber alle Tage, tage {datum: kWh},
                horizont_tage, quelle (Formen), unit_of_measurement kWh, device_class energy
  reihe pv_tag  tag heute | rest | morgen | uebermorgen: state = kWh; nur wenn die Kurve den Tag (bzw. jetzt bis Abend) deckt, sonst unavailable

Nur Standardbibliothek, rein (keine Uhr ausser dem Argument jetzt, kein Netz). normiert() und kurve() werfen nie.
"""
import datetime as _dt
import math

FASSUNG = 'PV_QUELLE_V1'
STUNDE = 3600.0
TAGE = ('heute', 'rest', 'morgen', 'uebermorgen')
DECKT_VON_H = 4    # ein Tag gilt als gedeckt, wenn die Kurve spaetestens um 04:00 Ortszeit beginnt ...
DECKT_BIS_H = 21   # ... und fruehestens um 21:00 endet (davor/danach liefert PV in DE nichts Nennenswertes)
FORM_SCHLUESSEL = ('reihe', 'quelle', 'summe', 'tag')
# DECKUNG_V1 (Zweitpruefer 20.12.): jede Kurve traegt ihre gedeckten Zeitraeume. Eine Luecke ist nie still 0 Wh:
PUNKT_LUECKE_S = 3600.0 * 1.01   # zwei Punkte weiter auseinander als eine Stunde verbinden wir nicht (keine geratene Gerade)
NACHT_ANTEIL = 0.05              # ... ausser eine Nachtluecke: sie enthaelt 01:00 Ortszeit und an beiden Raendern liegen <= 5 % der Spitze;
                                 # ebenso vor dem ersten Wert (bis Mitternacht davor) und nach dem letzten (bis Mitternacht danach), wenn
                                 # der Rand <= 5 % ist und vor bzw. nach 12:00 liegt (Forecast.Solar listet nur Sonnenauf- bis -untergang)

# SONNENSTUNDEN_V1 (22.12.2026): im Winter liegt schon die erste und letzte Stunde einer Reihe, die nur Sonnenstunden nennt, ueber 5 % der Spitze. Ein Rand gilt darum
# auch dann als Nacht, wenn er hoechstens ein Drittel der Spitze seines Tags traegt UND ein anderer Tag derselben Reihe zur selben Uhrzeit beginnt bzw. endet
# (reicht der andere Tag bis eine Stunde weiter, muss er dort fast nichts mehr tragen). Eine abgebrochene Reihe hat diesen Zwilling nicht.
SONNEN_ANTEIL = 1.0 / 3.0
EIGENE = ('sensor.es_pv_ersatz', 'sensor.es_pv_evcc')   # die eigene Prognose der App (PV_ERSATZ_V1) ist Rueckfall, nie Kandidat (sonst doppelt gezaehlt)
_UM = None   # Attrappe fuer den Selbsttest; sonst norm.umrechnen


def _norm():
    """basis/norm.py neben dieser Datei -- als Paket-Teil, sonst ueber den Pfad (wie anlage._norm_laden: Verteiler und Gates laden basis-Dateien
    per Dateipfad, ohne Paket). Fehlt sie, ImportError (der Aufrufer macht daraus unavailable mit Grund)."""
    try:
        from . import norm as n
        return n
    except ImportError:
        pass
    import importlib.util as _ilu
    import os as _os
    import sys as _sys
    p = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'norm.py')
    m = _sys.modules.get('es_basis_norm')
    if m is not None and getattr(m, '__file__', None) == p:
        return m
    if not _os.path.isfile(p):
        raise ImportError('basis/norm.py fehlt')
    sp = _ilu.spec_from_file_location('es_basis_norm', p)
    m = _ilu.module_from_spec(sp)
    _sys.modules['es_basis_norm'] = m
    sp.loader.exec_module(m)
    return m


def _umrechnen(wert, von, nach):
    f = _UM if _UM is not None else _norm().umrechnen   # BAU_2026-12-70_NORMIERUNG par. 4: Einheiten nur ueber norm.umrechnen
    return f(wert, von, nach)


def _zahl(x):
    if isinstance(x, bool):
        return None
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def _zeit(x, tz):
    try:
        if isinstance(x, bool):
            return None
        if isinstance(x, (int, float)):
            return float(x) if math.isfinite(x) and x > 1e9 else None
        if isinstance(x, _dt.datetime):
            d = x
        elif isinstance(x, str):
            d = _dt.datetime.fromisoformat(x.strip().replace('Z', '+00:00'))
        else:
            return None
        if d.tzinfo is None:
            d = d.replace(tzinfo=tz)
        return d.timestamp()
    except (ValueError, OverflowError, OSError):
        return None


def _stunde(t):
    return math.floor(t / STUNDE) * STUNDE


def _perioden(P, wh):
    """[(start, ende, Wh)] -> {Stunde: Wh}, anteilig nach Zeit."""
    out = {}
    for a, b, e in P:
        if b <= a or e < 0:
            return None
        t = a
        while t < b:
            h = _stunde(t)
            hi = min(b, h + STUNDE)
            out[h] = out.get(h, 0.0) + e * (hi - t) / (b - a)
            t = hi
    return out


def _punkte(P):
    """[(t, W)] aufsteigend -> ({Stunde: Wh}, [(von, bis)] gedeckt), trapezfoermig (wie evcc solarEnergy). Abstaende ueber PUNKT_LUECKE_S
    bleiben Luecke (kein Wh, nicht gedeckt)."""
    if len(P) < 2 or any(b[0] <= a[0] for a, b in zip(P, P[1:])):
        return None
    out, D = {}, []
    for (t0, w0), (t1, w1) in zip(P, P[1:]):
        if t1 - t0 > PUNKT_LUECKE_S:
            continue
        D.append((t0, t1))
        t = t0
        while t < t1:
            h = _stunde(t)
            hi = min(t1, h + STUNDE)
            wa = w0 + (t - t0) * (w1 - w0) / (t1 - t0)
            wb = w0 + (hi - t0) * (w1 - w0) / (t1 - t0)
            out[h] = out.get(h, 0.0) + max(0.0, (wa + wb) / 2.0) * (hi - t) / STUNDE
            t = hi
    return (out, D) if D else None


def _vereint(D):
    """[(von, bis)] -> sortiert, Beruehrendes zusammengelegt."""
    out = []
    for a, b in sorted(D):
        if out and a <= out[-1][1] + 1e-6:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def _nachtbruecke(D, wh, tz):
    """DECKUNG_V1: ist der erste Beginn (vor 12 Uhr) bzw. das letzte Ende (ab 12 Uhr) eines Ortstags ein Nachtrand (<= NACHT_ANTEIL der Spitze oder SONNENSTUNDEN_V1),
    gilt der Rest bis zur Mitternacht dieses Tags als gedeckt mit 0 Wh. Ein ganz fehlender Tag bleibt so eine Luecke."""
    D = _vereint(D)
    if not D:
        return D
    spitze = max(wh.values()) if wh else 0.0
    grenze = NACHT_ANTEIL * spitze

    def mitternacht(t, danach):
        d = _dt.datetime.fromtimestamp(t, tz).date() + _dt.timedelta(days=1 if danach else 0)
        return _dt.datetime(d.year, d.month, d.day, tzinfo=tz).timestamp()

    def uhr(t):
        x = _dt.datetime.fromtimestamp(t, tz)
        return x.date(), x.hour + x.minute / 60.0 + x.second / 3600.0

    def leistung(t, ende):   # Wh je volle Stunde am Rand; eine angeschnittene Stunde wird hochgerechnet
        h = _stunde(t - 1 if ende else t)
        teil = sum(max(0.0, min(b, h + STUNDE) - max(a, h)) for a, b in D0)
        return wh.get(h, 0.0) * STUNDE / teil if teil > 0 else float('inf')
    D0 = list(D)
    hoch = {}
    for h, x in wh.items():
        d = uhr(h)[0]
        hoch[d] = max(hoch.get(d, 0.0), x)
    VON, BIS = {}, {}   # je Ortstag der erste Beginn und das letzte Ende: (Uhrzeit, Leistung am Rand)
    for a, b in D0:
        d, u = uhr(a)
        VON[d] = min(VON.get(d, (99.0, 0.0)), (u, leistung(a, False)))
        d, u = uhr(b - 1)
        BIS[d] = max(BIS.get(d, (-1.0, 0.0)), (u, leistung(b, True)))
    erster = min(VON)

    def rand(t, ende):   # t: Beginn bzw. Ende eines gedeckten Zeitraums -- darf dahinter (davor) Nacht sein?
        x = leistung(t, ende)
        d, u = uhr(t - 1 if ende else t)
        if x <= grenze:   # ein Schneetag (0 Wh) hat ueberall kleine Raender: er ist abgebrochen, wenn ein anderer Tag ueber 1 h weiter reicht und dort noch traegt
            return hoch.get(d, 0.0) > grenze or not any((v - u if ende else u - v) > 1.0 and y > grenze
                                                        for k, (v, y) in (BIS if ende else VON).items() if k != d)
        if x > SONNEN_ANTEIL * hoch.get(d, 0.0):
            return False
        R = BIS if ende else VON
        return any(zwilling(d, R, ende, sommer) for sommer in (False, True))

    def zwilling(d, R, ende, sommer):   # sommer: Uhr ohne Sommerzeit -- ueber die Umstellung folgt die Sonne ihr, eine Reihe in Ortszeit der anderen
        def w(k):
            return R[k][0] - (_dt.datetime(k.year, k.month, k.day, 12, tzinfo=tz).dst().total_seconds() / 3600.0 if sommer else 0.0)
        u = w(d)
        weiter = [(w(k) - u if ende else u - w(k), R[k][1]) for k in R if k != d]   # > 0: der andere Tag reicht weiter in die Nacht
        if any(v > 1e-6 and (v > 1.0 + 1e-6 or y > grenze) for v, y in weiter):
            return False
        # ohne Zwilling nur der Beginn des zweiten Tags, wenn die Reihe am ersten erst ab jetzt laeuft (spaeter am Tag)
        return any(abs(v) <= 1.0 + 1e-6 for v, y in weiter) or (not ende and d == erster + _dt.timedelta(days=1) and w(erster) > u)
    out = []
    for a, b in D0:
        (da, ua), (db, ub) = uhr(a), uhr(b - 1)
        if ua < 12 and VON[da][0] == ua and rand(a, False):
            a = mitternacht(a, False)
        if ub >= 12 and BIS[db][0] == ub and rand(b, True):
            b = mitternacht(b - 1, True)
        out.append((a, b))
    return _vereint(out)


def _dict_perioden(d, tz):
    """{iso: Wh} -> [(start, ende, Wh)]; Ende = naechster Start, der letzte mit dem kleinsten Abstand."""
    L = []
    for k, v in d.items():
        t, w = _zeit(k, tz), _zahl(v)
        if t is None or w is None:
            return None
        L.append((t, w))
    L.sort()
    if len(L) < 2:
        return None
    S = [b[0] - a[0] for a, b in zip(L, L[1:])]
    if min(S) <= 0:
        return None
    # der haeufigste Abstand ist das Raster (ein erster Schluessel 08:15 vor 09:00, 10:00 ... macht es nicht 45 min); bei Gleichstand der kleinste
    schritt = max(sorted(set(S)), key=S.count)
    return [(t, (L[i + 1][0] if i + 1 < len(L) and L[i + 1][0] - t <= schritt * 1.01 else t + schritt), w) for i, (t, w) in enumerate(L)]


def _fertig(form, wh, D, tz):
    return {'form': form, 'wh': wh, 'deckung': _nachtbruecke(D, wh, tz)}


def kurve(zustand, tz):
    """HA-Zustand -> {'form': str, 'wh': {Stunde unix: Wh}, 'deckung': [(von, bis)]} oder {'form': None, 'grund': str}. Wirft nie.
    deckung (DECKUNG_V1): die Zeitraeume, fuer die die Quelle Werte hat -- wh ausserhalb davon ist 0, weil nichts da ist, nicht weil 0 kommt."""
    try:
        if not isinstance(zustand, dict):
            return {'form': None, 'grund': 'Prognose-Entity fehlt'}
        if str(zustand.get('state')) in ('unavailable', 'unknown'):
            return {'form': None, 'grund': 'Prognose-Entity ist %s' % zustand.get('state')}
        a = zustand.get('attributes') or {}
        for k in ('wh_period', 'wh_period_15m'):
            if isinstance(a.get(k), dict) and a[k]:
                P = _dict_perioden(a[k], tz)
                w = _perioden(P, True) if P else None
                if w is not None and 'deckung' in a and 'reihe_fassung' in a:   # DECKUNG_WEITER_V1: die eigene normierte Kurve bringt ihre Deckung mit
                    D = [(_zeit(x, tz), _zeit(y, tz)) for x, y in a['deckung']]
                    if any(x is None or y is None or y <= x for x, y in D):
                        return {'form': None, 'grund': 'deckung unlesbar'}
                    return {'form': k, 'wh': w, 'deckung': _vereint(D)}
                if w is not None:
                    return _fertig(k, w, [(x[0], x[1]) for x in P], tz)
                return {'form': None, 'grund': '%s unlesbar' % k}
        for k in ('detailedHourly', 'detailedForecast'):
            L = a.get(k)
            if isinstance(L, list) and L:
                pts = []
                for p in L:
                    t = _zeit(p.get('period_start'), tz) if isinstance(p, dict) else None
                    v = _zahl(p.get('pv_estimate')) if isinstance(p, dict) else None
                    if t is None or v is None:
                        return {'form': None, 'grund': '%s unlesbar' % k}
                    pts.append((t, v))
                pts.sort()
                n = STUNDE if k == 'detailedHourly' else STUNDE / 2.0
                kw_w = _umrechnen(1.0, 'kW', 'W')
                P = [(t, t + n, max(0.0, v) * kw_w * n / STUNDE) for t, v in pts]
                w = _perioden(P, True)
                if w is not None:
                    return _fertig(k, w, [(x[0], x[1]) for x in P], tz)
        ts = a.get('timeseries')
        if isinstance(ts, dict):
            s0, d, v = _zeit(ts.get('start_utc'), tz), ts.get('deltas_in_minutes'), ts.get('values')
            if s0 is not None and isinstance(d, list) and isinstance(v, list) and len(v) >= 2 and len(d) == len(v) - 1:
                t, pts = s0, []
                for i, x in enumerate(v):
                    x = _zahl(x)
                    if x is None or (i and (_zahl(d[i - 1]) or 0) <= 0):
                        return {'form': None, 'grund': 'timeseries unlesbar'}
                    if i:
                        t += _zahl(d[i - 1]) * 60.0
                    pts.append((t, x))
                w = _punkte(pts)
                if w is not None:
                    return _fertig('timeseries', w[0], w[1], tz)
            return {'form': None, 'grund': 'timeseries unlesbar'}
        for k in ('reihe', 'watts'):
            r = a.get(k)
            pts = None
            if isinstance(r, list) and r:
                pts = [(_zeit(p[0], tz), _zahl(p[1])) if isinstance(p, (list, tuple)) and len(p) >= 2 else (None, None) for p in r]
            elif isinstance(r, dict) and r:
                pts = [(_zeit(t, tz), _zahl(x)) for t, x in r.items()]
            if pts is not None:
                if any(t is None or x is None for t, x in pts):
                    return {'form': None, 'grund': '%s unlesbar' % k}
                w = _punkte(sorted(pts))
                if w is not None:
                    return _fertig(k, w[0], w[1], tz)
                return {'form': None, 'grund': '%s unlesbar' % k}
        return {'form': None, 'grund': 'keine Prognose-Kurve in den Attributen erkannt'}
    except Exception as x:   # noqa: BLE001
        return {'form': None, 'grund': 'pv_quelle: %s' % type(x).__name__}


def summe(zustaende, eids, tz):
    """mehrere Entities -> {'wh', 'formen'} oder {'grund'}. Jede Entity muss eine Kurve haben (ein Ausfall ist kein Teil-Ergebnis)."""
    if len(set(eids)) != len(eids):
        return {'grund': 'eine Entity steht doppelt in der Summe'}
    W, F, spannen, luecken, je = {}, [], [], [], []
    tag = lambda t: _dt.datetime.fromtimestamp(t, tz).date()
    for e in eids:
        r = kurve((zustaende or {}).get(e), tz)
        if r['form'] is None:
            return {'grund': '%s: %s' % (e, r['grund'])}
        F.append(r['form'])
        for h, x in r['wh'].items():
            W[h] = W.get(h, 0.0) + x
        D = r['deckung']
        spannen.append((D[0][0], D[-1][1]))
        luecken += [(a[1], b[0]) for a, b in zip(D, D[1:])]
        je.append(D)
    # SUMME_DACH_V1: offener Beginn und offenes Ende eines Dachs verschwinden nicht hinter einem anderen Dach, das weiter reicht. Was nur in die
    # Nachtstunden eines Tags ragt (Tag-Sensor in UTC endet um 01:00), ist kein angefangener Tag
    erster, letzter = min(tag(D[0][0]) for D in je), max(tag(D[-1][1] - 1) for D in je)
    for D in je:
        a, b = tag_grenzen(tag(D[-1][1] - 1), tz)
        if D[-1][1] > a + DECKT_VON_H * STUNDE:
            luecken.append((D[-1][1], b))
        a, b = tag_grenzen(tag(D[0][0]), tz)
        if a + DECKT_VON_H * STUNDE < D[0][0] < a + DECKT_BIS_H * STUNDE:
            luecken.append((a, D[0][0]))
    # und ein Tag, den weniger Entities tragen als ein Tag davor, ist nicht ganz (Dach West nennt nur heute); getrennte Tag-Sensoren tragen je Tag gleich viele
    meist, d = 0, erster
    while d <= letzter:
        a, b = tag_grenzen(d, tz)
        n = sum(any(x < a + 16 * STUNDE and y > a + 10 * STUNDE for x, y in D) for D in je)
        if n < meist:
            luecken.append((a, b))
        meist, d = max(meist, n), d + _dt.timedelta(days=1)
    # gedeckt ist, was eine der Entities in ihrer Spanne traegt (Tag-Sensoren je Tag), ohne die Luecken innerhalb einer Spanne
    return {'wh': W, 'formen': F, 'deckung': _ohne(_vereint(spannen), _vereint([x for x in luecken if x[1] > x[0]]))}


def _ohne(D, L):
    """Intervalle D ohne Intervalle L."""
    out = []
    for a, b in D:
        stuecke = [(a, b)]
        for la, lb in L:
            neu = []
            for x, y in stuecke:
                if lb <= x or la >= y:
                    neu.append((x, y))
                    continue
                if la > x:
                    neu.append((x, la))
                if lb < y:
                    neu.append((lb, y))
            stuecke = neu
        out += stuecke
    return out


def tag_grenzen(tag, tz):
    a = _dt.datetime(tag.year, tag.month, tag.day, tzinfo=tz).timestamp()
    n = tag + _dt.timedelta(days=1)
    return a, _dt.datetime(n.year, n.month, n.day, tzinfo=tz).timestamp()


def deckt(D, von, bis):
    """DECKUNG_V1: liegt [von, bis] ganz in EINEM gedeckten Zeitraum von D?"""
    return any(a <= von + 1e-6 and b >= bis - 1e-6 for a, b in _vereint(D or []))


def ganze_tage(r, jetzt, tz, tage_max=8):
    """DECKUNG_V1 fuer zeitreihe: {Stunde: Wh} nur der Ortstage ab heute, die gedeckt sind (heute ab jetzt, sonst DECKT_VON_H..DECKT_BIS_H),
    und nur zusammenhaengend -- nach dem ersten ungedeckten Tag nichts mehr (auffuellen setzt dahinter an). Wirft nie."""
    try:
        out = {}
        heute = jetzt.astimezone(tz).date()
        for i in range(tage_max):
            d = heute + _dt.timedelta(days=i)
            a, b = tag_grenzen(d, tz)
            von = max(jetzt.timestamp(), a + DECKT_VON_H * STUNDE) if i == 0 else a + DECKT_VON_H * STUNDE
            bis = a + DECKT_BIS_H * STUNDE
            if von < bis and not deckt(r['deckung'], von, bis):
                break
            out.update({h: x for h, x in r['wh'].items() if a <= h < b})
        return out
    except Exception:   # noqa: BLE001
        return {}


def kwh(wh, von, bis):
    """kWh zwischen von und bis (unix), die angeschnittene Stunde anteilig."""
    e = 0.0
    for h, x in wh.items():
        lo, hi = max(h, von), min(h + STUNDE, bis)
        if hi > lo:
            e += x * (hi - lo) / STUNDE
    return e / 1000.0


def tage(wh, tz):
    """{datum ISO: kWh} je Ortstag."""
    out = {}
    for h, x in wh.items():
        d = _dt.datetime.fromtimestamp(h, tz).date().isoformat()
        out[d] = out.get(d, 0.0) + x / 1000.0
    return {k: round(v, 3) for k, v in sorted(out.items())}


def tag_kwh(wh, tag, jetzt, tz, D=None):
    """tag in TAGE -> (kWh, None) oder (None, Grund). D: gedeckte Zeitraeume (DECKUNG_V1); ohne D gilt die Spanne von wh."""
    if D is None:
        D = [(min(wh), max(wh) + STUNDE)] if wh else []
    heute = jetzt.astimezone(tz).date()
    d = heute + _dt.timedelta(days={'heute': 0, 'rest': 0, 'morgen': 1, 'uebermorgen': 2}[tag])
    a, b = tag_grenzen(d, tz)
    von = jetzt.timestamp() if tag == 'rest' else a
    pruef_von = max(von, a + DECKT_VON_H * STUNDE) if tag == 'rest' else a + DECKT_VON_H * STUNDE
    if pruef_von < min(b, a + DECKT_BIS_H * STUNDE) and not deckt(D, pruef_von, min(b, a + DECKT_BIS_H * STUNDE)):
        return None, 'Kurve deckt %s (%s) nicht' % (tag, d.isoformat())
    if tag == 'rest':   # REST_ANGEBROCHEN_V1 (22.12.2026): beginnt die Kurve selbst erst mitten in der Stunde (evcc: ab jetzt), traegt die Stunde nur dieses Stueck
        h = _stunde(von)
        lang = lambda x0, x1: sum(max(0.0, min(e, x1) - max(s, x0)) for s, e in D)
        g = lang(h, h + STUNDE)
        if g > 0 and h in wh:
            return kwh({**wh, h: 0.0}, von, b) + wh[h] / 1000.0 * min(1.0, lang(von, h + STUNDE) / g), None
    return kwh(wh, von, b), None


def pruefe_form(schluessel, form, eintrag):
    """REIHE_V1 (norm.py): Fehler der Form -> [str]."""
    n = 'normierung %s' % schluessel
    f = []
    if not isinstance(form, dict):
        return ['%s: keine Form' % n]
    art = form.get('reihe')
    q = [form['quelle']] if isinstance(form.get('quelle'), str) else form.get('summe') if isinstance(form.get('summe'), list) else None
    if not q or not all(isinstance(x, str) and '.' in x for x in q) or ('quelle' in form and 'summe' in form):
        f.append('%s: reihe %s braucht quelle oder summe (Entities)' % (n, art))
    if isinstance(form.get('summe'), list) and len(form['summe']) < 2:
        f.append('%s: summe braucht mindestens zwei Entities' % n)
    if isinstance(form.get('summe'), list) and len(set(map(str, form['summe']))) != len(form['summe']):
        f.append('%s: eine Entity steht doppelt in summe' % n)
    for k in form:
        if k not in FORM_SCHLUESSEL:
            f.append('%s: %s gibt es bei reihe %s nicht' % (n, k, art))
    if art == 'pv_tag' and form.get('tag') not in TAGE:
        f.append('%s: tag muss %s sein' % (n, ' | '.join(TAGE)))
    if art == 'pv' and 'tag' in form:
        f.append('%s: tag nur bei reihe pv_tag' % n)
    if (eintrag or {}).get('einheit') != 'kWh':
        f.append('%s: reihe %s nur fuer Rollen in kWh' % (n, art))
    return f


def normiert(zustaende, form, eintrag, jetzt, tz, kennwerte=None):
    """REIHE_V1 (norm.py zustand) -> {state, attributes}. Wirft nie (ein Fehler ist unavailable mit Grund)."""
    def tot(g):
        return {'state': 'unavailable', 'attributes': {'grund': str(g)[:200], 'unit_of_measurement': 'kWh', 'reihe_fassung': FASSUNG}}
    try:
        eids = [form['quelle']] if isinstance(form.get('quelle'), str) else list(form.get('summe') or [])
        s = summe(zustaende, eids, tz)
        if 'grund' in s:
            return tot(s['grund'])
        wh = s['wh']
        if form.get('reihe') == 'pv_tag':
            v, g = tag_kwh(wh, form.get('tag'), jetzt, tz, s['deckung'])
            if v is None:
                return tot(g)
            return {'state': '%.3f' % v, 'attributes': {'unit_of_measurement': 'kWh', 'device_class': 'energy', 'tag': form.get('tag'),
                                                        'quelle': '+'.join(s['formen']), 'reihe_fassung': FASSUNG}}
        T = tage(wh, tz)
        a, b = tag_grenzen(jetzt.astimezone(tz).date(), tz)
        return {'state': '%.3f' % kwh(wh, a, b),
                'attributes': {'unit_of_measurement': 'kWh', 'device_class': 'energy', 'quelle': '+'.join(s['formen']), 'tage': T, 'horizont_tage': len(T),
                               'wh_period': {_dt.datetime.fromtimestamp(h, tz).isoformat(): round(x, 1) for h, x in sorted(wh.items())},
                               # DECKUNG_WEITER_V1 (22.12.2026): aus den Stunden allein saehe der Plan nicht, dass einem Dach ein Tag fehlt
                               'deckung': [[_dt.datetime.fromtimestamp(t, tz).isoformat() for t in x] for x in _vereint(s['deckung'])],
                               'reihe_fassung': FASSUNG}}
    except Exception as x:   # noqa: BLE001
        return tot('pv_quelle: %s' % type(x).__name__)


def kandidaten(zustaende, jetzt, tz):
    """Einrichtung (Stufe B der Normierung): Entities mit einer PV-Kurve -> [{entity, form, tage, horizont_tage}], laengster Horizont zuerst.
    Mehrere Tag-Sensoren derselben Integration (Open-Meteo today, tomorrow, d2.., Solcast Tag 1..7) tragen je ihren Tag: vorschlag() fasst sie zusammen. Wirft nie."""
    out = []
    try:
        for eid in sorted(e for e in (zustaende or {}) if isinstance(e, str) and e.startswith('sensor.') and not e.startswith('sensor.es_norm_')
                          and e not in EIGENE):
            r = kurve(zustaende[eid], tz)
            if r['form'] is None or not r['wh']:
                continue
            T = tage(r['wh'], tz)
            out.append({'entity': eid, 'form': r['form'], 'tage': T, 'horizont_tage': len(T)})
        out.sort(key=lambda c: (-c['horizont_tage'], c['entity']))
    except Exception:   # noqa: BLE001
        return out
    return out


def vorschlag(K, gruppen=None):
    """Kandidaten -> Vorschlag fuer anlage.json normierung: {'pv.prognose_kurve': form, 'pv.prognose_heute_kwh': .., '_rest_kwh': .., '_morgen_kwh': ..}
    aus EINER Gruppe (gruppen: {entity: Integration aus der Registry}; ohne: je Form-Familie -- wh_period = Open-Meteo/Forecast.Solar, detailed* = Solcast).
    Innerhalb einer Gruppe werden Tag-Sensoren mit verschiedenen Tagen zusammengelegt (summe), Daecher desselben Tags ebenso. Leer ohne Kandidat."""
    if not K:
        return {}
    FAMILIE = {'wh_period': 'wh', 'wh_period_15m': 'wh', 'detailedHourly': 'solcast', 'detailedForecast': 'solcast'}

    def stamm(c):   # gemessen 20.12. an einem Standort: Open-Meteo-Daecher heissen nach Ort oder Fassade, mit Zaehl-Endung -- der Name taugt nicht als Gruppe
        if gruppen and c['entity'] in gruppen:
            return gruppen[c['entity']]
        return FAMILIE.get(c['form'], c['form'])
    G = {}
    for c in K:
        G.setdefault(stamm(c), []).append(c)
    # die Gruppe mit dem laengsten Horizont (ueber alle ihre Tage), bei Gleichstand die mit den meisten Entities
    best = max(G.values(), key=lambda L: (len({d for c in L for d in c['tage']}), len(L)))
    eids = [c['entity'] for c in best]
    q = {'quelle': eids[0]} if len(eids) == 1 else {'summe': eids}
    v = {'pv.prognose_kurve': dict(q, reihe='pv')}
    for rolle, tag in (('pv.prognose_heute_kwh', 'heute'), ('pv.prognose_rest_kwh', 'rest'), ('pv.prognose_morgen_kwh', 'morgen')):
        v[rolle] = dict(q, reihe='pv_tag', tag=tag)
    return v


def __getattr__(name):   # PRUEFTEIL_V1: Selbsttest und Attrappen liegen in pruef/pv_quelle_teil.py und kommen erst, wenn jemand sie braucht
    if name not in ('selbsttest',):
        raise AttributeError(name)
    import os
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'pv_quelle', name)


if __name__ == '__main__':
    import sys
    sys.exit(__getattr__('selbsttest')() if '--selbsttest' in sys.argv else 2)
