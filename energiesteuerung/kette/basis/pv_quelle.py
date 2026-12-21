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

EIGENE = ('sensor.es_pv_ersatz',)   # die eigene Prognose der App (PV_ERSATZ_V1) ist Rueckfall, nie Kandidat (sonst doppelt gezaehlt)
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
    """DECKUNG_V1: Nachtluecken (enthalten 01:00 Ortszeit, Raender <= NACHT_ANTEIL der Spitze) gelten als gedeckt mit 0 Wh."""
    D = _vereint(D)
    if not D:
        return D
    spitze = max(wh.values()) if wh else 0.0
    grenze = NACHT_ANTEIL * spitze

    def mitternacht(t, danach):
        d = _dt.datetime.fromtimestamp(t, tz).date() + _dt.timedelta(days=1 if danach else 0)
        return _dt.datetime(d.year, d.month, d.day, tzinfo=tz).timestamp()
    a0, b0 = D[0][0], D[-1][1]
    if wh.get(_stunde(a0), 0.0) <= grenze and _dt.datetime.fromtimestamp(a0, tz).hour < 12:
        D[0] = (min(a0, mitternacht(a0, False)), D[0][1])
    if wh.get(_stunde(b0 - 1), 0.0) <= grenze and _dt.datetime.fromtimestamp(b0 - 1, tz).hour >= 12:
        D[-1] = (D[-1][0], max(b0, mitternacht(b0 - 1, True)))
    out = [D[0]]
    for a, b in D[1:]:
        e0 = out[-1][1]
        nacht = False
        t = _stunde(e0)
        while t < a and not nacht:
            nacht = _dt.datetime.fromtimestamp(t, tz).hour == 1
            t += STUNDE
        rand = wh.get(_stunde(e0 - 1), 0.0) <= grenze and wh.get(_stunde(a), 0.0) <= grenze
        if nacht and rand:
            out[-1] = (out[-1][0], b)
        else:
            out.append((a, b))
    return out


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
    W, F, spannen, luecken = {}, [], [], []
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
    # gedeckt ist, was eine der Entities in ihrer Spanne traegt (Tag-Sensoren je Tag), ohne die Luecken innerhalb einer Spanne
    return {'wh': W, 'formen': F, 'deckung': _ohne(_vereint(spannen), _vereint(luecken))}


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


def selbsttest():
    from zoneinfo import ZoneInfo
    global _UM
    tz = ZoneInfo('Europe/Berlin')
    alt, _UM = _UM, (lambda w, v, n: w * 1000.0 if (v, n) == ('kW', 'W') else (_ for _ in ()).throw(ValueError('x')))
    ok, fehl = [0], []

    def ck(b, t):
        if b:
            ok[0] += 1
        else:
            fehl.append(t)
            print('FEHL ' + t)
    try:
        a0 = _dt.datetime(2026, 12, 20, tzinfo=tz)
        u0 = a0.astimezone(_dt.timezone.utc)
        jetzt = _dt.datetime(2026, 12, 20, 12, 30, tzinfo=tz)

        def iso(m):
            return (u0 + _dt.timedelta(minutes=m)).astimezone(tz).isoformat()
        sonne = lambda h: 1000.0 if 9 <= (h % 24) < 15 else 0.0   # 6 h zu 1000 W je Tag = 6 kWh
        # Open-Meteo Solar: wh_period je Tag-Sensor; zwei Tage als zwei Entities
        om_h = {'state': '6.0', 'attributes': {'wh_period': {iso(60 * h): sonne(h) for h in range(24)}, 'watts': {iso(0): 0}}}
        om_m = {'state': '6.0', 'attributes': {'wh_period': {iso(60 * h): sonne(h) for h in range(24, 48)}}}
        Z = {'sensor.om_h': om_h, 'sensor.om_m': om_m}
        E_ = {'gruppe': 'rolle', 'einheit': 'kWh'}
        r = normiert(Z, {'reihe': 'pv', 'summe': ['sensor.om_h', 'sensor.om_m']}, E_, jetzt, tz)
        ck(r['state'] == '6.000' and r['attributes']['tage'] == {'2026-12-20': 6.0, '2026-12-21': 6.0} and r['attributes']['horizont_tage'] == 2,
           'Open-Meteo zwei Tage: heute 6 kWh, Tage (%s)' % r['attributes'].get('tage'))
        rest = normiert(Z, {'reihe': 'pv_tag', 'summe': ['sensor.om_h', 'sensor.om_m'], 'tag': 'rest'}, E_, jetzt, tz)
        ck(rest['state'] == '2.500', 'Rest ab 12:30 = 2,5 kWh (%s)' % rest['state'])
        ck(normiert(Z, {'reihe': 'pv_tag', 'summe': ['sensor.om_h', 'sensor.om_m'], 'tag': 'morgen'}, E_, jetzt, tz)['state'] == '6.000', 'morgen 6 kWh')
        ue = normiert(Z, {'reihe': 'pv_tag', 'summe': ['sensor.om_h', 'sensor.om_m'], 'tag': 'uebermorgen'}, E_, jetzt, tz)
        ck(ue['state'] == 'unavailable' and 'deckt' in ue['attributes']['grund'], 'uebermorgen nicht gedeckt -> unavailable')
        # Solcast: detailedForecast 30 min in kW (1 kW = 500 Wh je halbe Stunde)
        sc = {'state': '6', 'attributes': {'detailedForecast': [{'period_start': iso(30 * i), 'pv_estimate': sonne(i // 2) / 1000.0,
                                                                  'pv_estimate10': 0.1} for i in range(48)]}}
        k_ = kurve(sc, tz)
        ck(k_['form'] == 'detailedForecast' and abs(kwh(k_['wh'], *tag_grenzen(a0.date(), tz)) - 6.0) < 1e-9, 'Solcast 30 min kW -> 6 kWh')
        sh = {'state': '6', 'attributes': {'detailedHourly': [{'period_start': iso(60 * h), 'pv_estimate': sonne(h) / 1000.0} for h in range(24)],
                                           'detailedForecast': [{'period_start': iso(0), 'pv_estimate': 99.0}]}}
        ck(kurve(sh, tz)['form'] == 'detailedHourly' and abs(sum(kurve(sh, tz)['wh'].values()) - 6000.0) < 1e-6, 'Solcast detailedHourly vor detailedForecast')
        # ha-evcc timeseries: Punkte W, 15 min, Trapez (Flanken je halbes Viertel)
        pts = [sonne((i * 15) // 60) for i in range(96)]
        ev = {'state': '1', 'attributes': {'timeseries': {'start_utc': u0.isoformat(), 'deltas_in_minutes': [15] * 95, 'values': pts}}}
        ke = kurve(ev, tz)
        ck(ke['form'] == 'timeseries' and abs(kwh(ke['wh'], *tag_grenzen(a0.date(), tz)) - 6.0) < 0.01, 'evcc timeseries Trapez 6,0 kWh (%s)' % (ke.get('wh') and kwh(ke['wh'], *tag_grenzen(a0.date(), tz))))
        # App-Overlay reihe [[iso, W]]
        ra = {'state': '6', 'attributes': {'reihe': [[iso(15 * i), pts[i]] for i in range(96)]}}
        ck(kurve(ra, tz)['form'] == 'reihe', 'App-Overlay reihe')
        # 15-min-Wh nur, wenn wh_period fehlt
        q15 = {'state': '6', 'attributes': {'wh_period_15m': {iso(15 * i): sonne((15 * i) // 60) / 4.0 for i in range(96)}}}
        ck(abs(sum(kurve(q15, tz)['wh'].values()) - 6000.0) < 1e-6 and len(kurve(q15, tz)['wh']) == 24, 'wh_period_15m -> Stunden')
        # Umstelltag Oktober (25 Stunden)
        a10 = _dt.datetime(2026, 10, 25, tzinfo=tz).astimezone(_dt.timezone.utc)
        o = {'state': '1', 'attributes': {'wh_period': {(a10 + _dt.timedelta(hours=h)).isoformat(): 100.0 for h in range(25)}}}
        ck(normiert({'s.o': o}, {'reihe': 'pv', 'quelle': 's.o'}, E_, _dt.datetime(2026, 10, 25, 12, tzinfo=tz), tz)['state'] == '2.500', 'Umstelltag 25 h')
        # Gegenproben
        ck(kurve({'state': 'unavailable', 'attributes': om_h['attributes']}, tz)['form'] is None, 'tote Entity -> keine Kurve')
        ck(kurve({'state': '1', 'attributes': {'wh_period': {'x': 1, iso(0): 2}}}, tz)['form'] is None, 'kaputter Zeitstempel -> keine Kurve')
        ck(kurve({'state': '1', 'attributes': {'friendly_name': 'x'}}, tz)['form'] is None, 'ohne Kurve -> keine')
        ck(normiert({'sensor.om_h': om_h}, {'reihe': 'pv', 'summe': ['sensor.om_h', 'sensor.fehlt']}, E_, jetzt, tz)['state'] == 'unavailable',
           'Summe mit fehlender Entity -> unavailable (kein Teil-Ergebnis)')
        spaet = {'state': '1', 'attributes': {'wh_period': {iso(60 * h): sonne(h) for h in range(10, 24)}}}
        ck(normiert({'s': spaet}, {'reihe': 'pv_tag', 'quelle': 's', 'tag': 'heute'}, E_, jetzt, tz)['state'] == 'unavailable', 'heute ab 10 Uhr -> nicht gedeckt')
        ck(normiert({'s': spaet}, {'reihe': 'pv_tag', 'quelle': 's', 'tag': 'rest'}, E_, jetzt, tz)['state'] == '2.500', 'rest ab jetzt gedeckt')
        K_ = kandidaten({'sensor.om_today': om_h, 'sensor.om_tomorrow': om_m, 'sensor.sc': sc, 'sensor.leer': {'state': '1', 'attributes': {}}}, jetzt, tz)
        ck([c['entity'] for c in K_] == ['sensor.om_today', 'sensor.om_tomorrow', 'sensor.sc'] and K_[2]['horizont_tage'] == 1, 'Kandidaten mit Kurve, Horizont')
        V_ = vorschlag(K_)
        ck(V_['pv.prognose_kurve'] == {'summe': ['sensor.om_today', 'sensor.om_tomorrow'], 'reihe': 'pv'} and V_['pv.prognose_rest_kwh']['tag'] == 'rest',
           'Vorschlag: Open-Meteo-Tage zusammen (2 Tage schlaegt Solcast mit 1)')
        ck(vorschlag([]) == {}, 'kein Kandidat -> kein Vorschlag')
        # DECKUNG_V1: Luecke mitten am Tag ist nie 0 Wh
        lm = {'state': '1', 'attributes': {'wh_period': {iso(60 * h): sonne(h) for h in range(48) if h != 12}}}
        rl = kurve(lm, tz)
        ck(normiert({'s': lm}, {'reihe': 'pv_tag', 'quelle': 's', 'tag': 'heute'}, E_, jetzt, tz)['state'] == 'unavailable'
           and normiert({'s': lm}, {'reihe': 'pv_tag', 'quelle': 's', 'tag': 'morgen'}, E_, jetzt, tz)['state'] == '6.000',
           'Luecke 12 Uhr: heute unavailable, morgen 6 kWh')
        ck(ganze_tage(rl, _dt.datetime(2026, 12, 20, 6, tzinfo=tz), tz) == {}, 'ganze_tage: heute ungedeckt -> nichts (zusammenhaengend)')
        ck(len(ganze_tage(kurve(om_m, tz), _dt.datetime(2026, 12, 21, 6, tzinfo=tz), tz)) == 24, 'ganze_tage: ein gedeckter Tag')
        # Forecast.Solar-Form: nur Sonnenstunden (Raender klein), zwei Tage -> Nacht und Raender gelten als 0
        fs = {'state': '1', 'attributes': {'wh_period': {iso(60 * h): (20.0 if h % 24 in (8, 15) else sonne(h)) for h in range(48) if 8 <= h % 24 <= 15}}}
        rf = kurve(fs, tz)
        ck(normiert({'s': fs}, {'reihe': 'pv_tag', 'quelle': 's', 'tag': 'morgen'}, E_, jetzt, tz)['state'] == '6.040'
           and len(ganze_tage(rf, _dt.datetime(2026, 12, 20, 6, tzinfo=tz), tz)) == 16, 'Forecast.Solar nur Sonnenstunden: Nacht = 0, beide Tage')
        fl = {'state': '1', 'attributes': {'wh_period': {iso(60 * h): sonne(h) for h in range(48) if 9 <= h % 24 <= 11 or (h >= 24 and 9 <= h % 24 <= 14)}}}
        ck(normiert({'s': fl}, {'reihe': 'pv_tag', 'quelle': 's', 'tag': 'heute'}, E_, jetzt, tz)['state'] == 'unavailable',
           'Sonnenstunden brechen um 12 Uhr ab (Rand 1000 Wh) -> nicht gedeckt')
        # evcc-Punkte mit 3 h Loch: nicht gerade verbunden
        pl = [(i, x) for i, x in enumerate(pts) if not 40 <= i < 52]
        kl = kurve({'state': '1', 'attributes': {'reihe': [[iso(15 * i), x] for i, x in pl]}}, tz)
        ck(not deckt(kl['deckung'], a0.timestamp() + 4 * STUNDE, a0.timestamp() + 21 * STUNDE), 'Punkte mit 3-h-Loch -> nicht gedeckt')
        ck(summe({'a': om_h}, ['a', 'a'], tz).get('grund') and len(pruefe_form('pv.x', {'reihe': 'pv', 'summe': ['sensor.a', 'sensor.a']}, E_)) == 1,
           'doppelte Entity in summe -> Fehler')
        ck([c['entity'] for c in kandidaten({'sensor.es_pv_ersatz': om_h, 'sensor.om': om_m}, jetzt, tz)] == ['sensor.om'], 'eigene Prognose ist kein Kandidat')
        # Zweitpruefer 2: evcc ab dem laufenden Viertel (10:15) deckt heute ab jetzt (10:20); erster Schluessel neben dem Raster (08:15, 09:00 ..)
        ev15 = {'state': '1', 'attributes': {'timeseries': {'start_utc': (u0 + _dt.timedelta(minutes=615)).isoformat(), 'deltas_in_minutes': [15] * 150,
                                                            'values': [sonne((615 + 15 * i) // 60) for i in range(151)]}}}
        ck(len(ganze_tage(kurve(ev15, tz), _dt.datetime(2026, 12, 20, 10, 20, tzinfo=tz), tz)) >= 24, 'evcc ab 10:15 bei jetzt 10:20 -> heute und morgen')
        sr = {'state': '1', 'attributes': {'wh_period': dict([(iso(24 * 60 + 8 * 60 + 15), 0.0)] + [(iso(60 * h), sonne(h)) for h in range(33, 48)])}}
        ck(normiert({'s': sr}, {'reihe': 'pv_tag', 'quelle': 's', 'tag': 'morgen'}, E_, jetzt, tz)['state'] == '6.000', 'erster Schluessel 08:15 -> Raster bleibt 60 min')
        ck(pruefe_form('pv.prognose_rest_kwh', {'reihe': 'pv_tag', 'quelle': 'sensor.a', 'tag': 'heute'}, E_) == [], 'pruefe_form gut')
        ck(len(pruefe_form('pv.x', {'reihe': 'pv_tag', 'summe': ['sensor.a'], 'tag': 'gestern', 'x': 1}, {'einheit': 'W'})) == 4, 'pruefe_form: 4 Fehler')
    finally:
        _UM = alt
    print('%s SELBSTTEST: %d ok / %d FEHL' % (FASSUNG, ok[0], len(fehl)))
    return 0 if not fehl else 1


if __name__ == '__main__':
    import sys
    sys.exit(selbsttest() if '--selbsttest' in sys.argv else 2)
