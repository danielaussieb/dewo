# -*- coding: ascii -*-
"""basis.evcc_quelle -- EVCC_QUELLE_V1 (19.12.2026, Thread B; Betreiber 19.12. 21:52: "moeglichst viele sauber aus evcc verfuegbare daten gleich
nutzen ... als gefundene Vorauswahl bei der konfig"). Macht aus GET /api/state von evcc Zustaende in der Form von HA-Entities fuer die Rollen,
die evcc_intg in HA NICHT als Entity hat (PV-Prognose in kWh, Preisreihe in Vierteln). Die App legt sie ins Lesetor (OVERLAY_V1, POST
/api/states/<eid>); der Verteiler liest sie wie jede HA-Entity, die Einrichtung bietet sie als ersten Vorschlag an (Rolle -> eid unten).

Nur Standardbibliothek, rein (kein Netz, keine Datei, keine Uhr ausser dem Argument jetzt). Wirft nie aus zustaende(); ein Feld, das fehlt
oder nicht passt, ergibt KEINEN Zustand (nie einen geratenen Wert) und einen Satz in 'gruende'.

DATENSCHUTZ: /api/state liefert ohne Anmeldung auch influx {token, password} und mqtt {password} im Klartext (evcc 0.321.1). auszug() nimmt
nur die Felder aus FELDER; nichts anderes aus dem State wird gespeichert, geloggt oder weitergegeben.

Entities (EIDS; Einheit und Form wie die Rollen des Katalogs):
  sensor.es_evcc_pv_heute_kwh        pv.prognose_heute_kwh   ganzer Kalendertag (Reihe ab Mitternacht, Trapez wie evcc solarEnergy)
  sensor.es_evcc_pv_rest_kwh         pv.prognose_rest_kwh    forecast.solar.today.energy (evcc: Rest ab jetzt) / 1000 (die neueren Formen: solar_teile)
  sensor.es_evcc_pv_morgen_kwh       pv.prognose_morgen_kwh  forecast.solar.tomorrow.energy / 1000 (nur wenn complete)
  sensor.es_evcc_pv_uebermorgen_kwh  (Weitblick)             forecast.solar.dayAfterTomorrow.energy / 1000 (nur wenn complete)
    Attribute je PV-Entity: einheit kWh, quelle evcc, skala (forecast.solar.scale), stand; an heute dazu reihe [[iso, W], ...] (alle Punkte)
  sensor.es_pv_evcc                  pv.prognose_kurve       PV_EVCC_KURVE_V1: die ganze Reihe (Attribut reihe [[iso, W], ...]), auch wenn sie erst ab jetzt beginnt; Zustand = kWh von
                                                              heute, soweit die Reihe reicht. Waehlbar als PV-Prognose (zeitreihe.py), Stundenwerte und Deckung rechnet pv_quelle.py
  sensor.es_evcc_preis               preis.tibber            Zustand = Preis jetzt in ct/kWh; heute_viertel/morgen_viertel in ct/kWh je Viertel
    des Kalendertags (92/96/100), viertel_abruf = jetzt, viertel_status; morgen_viertel nur, wenn der ganze Tag in forecast.grid steht.
  sensor.es_evcc_abgleich            (keine Rolle)           EVCC_ABGLEICH_V1 (24.12.2026): was in evcc den Hausakku mitsteuern kann (SCHALTER, dieselben Felder wie evcc_hut in platte.py),
    dazu preis_ab/preis_ct (der Preis je Viertel ab jetzt) und pv_morgen_kwh zum Vergleich mit dem Plan der App. Zustand OK oder UNVOLLSTAENDIG. Leser: motor/waechter.py.

EVCC_ABGLEICH_V1, rein: mitsteuern() sagt, was in evcc aus sein muss und wo man es dort findet (Seite "Uebernehmen", "Zugaenge der App"; dieselbe Bedingung wie EVCC_SOLL_V1 in
treiber_evcc.py, das prueft ein/claude/evcc_quelle_gate.py), preis_vergleich() und pv_vergleich() halten evcc gegen den Plan. Diese Datei liegt byte-gleich in der Integration (basis/).
"""
import datetime as _dt
import math

FASSUNG = 'EVCC_QUELLE_V5'   # V5 SOLAR_FORM_V1 (27.12.2026): liest auch die angekuendigten Formen der Solarprognose (solar_teile). V4 EVCC_ABGLEICH_V1 (24.12.2026). V3 PV_EVCC_KURVE_V1 (22.12.2026): dazu die ganze Reihe als sensor.es_pv_evcc. V2 EVCC_PREIS_FORM_V1 (20.12.2026): heute_/morgen_viertel als [{'t': 'HH:MM', 'ct': x}] statt Zahlen -- schatten_rest.preise_aus_ha
                           # (zeitreihe.py in der App) las Zahlen als 'Eintrag unlesbar' und rechnete mit 30 ct. Rueckweg: ein --zurueck mit dem Buendel.
FELDER = ('forecast', 'tariffGrid', 'tariffFeedIn', 'currency', 'timezone')   # die EINZIGEN Felder aus /api/state, die hier gelesen werden
FORECAST_FELDER = ('solar', 'solarDetails', 'grid', 'feedin')
EIDS = {'pv.prognose_heute_kwh': 'sensor.es_evcc_pv_heute_kwh', 'pv.prognose_rest_kwh': 'sensor.es_evcc_pv_rest_kwh',
        'pv.prognose_morgen_kwh': 'sensor.es_evcc_pv_morgen_kwh', 'pv.prognose_uebermorgen_kwh': 'sensor.es_evcc_pv_uebermorgen_kwh',
        'pv.prognose_kurve': 'sensor.es_pv_evcc', 'preis.tibber': 'sensor.es_evcc_preis', 'evcc.abgleich': 'sensor.es_evcc_abgleich'}
VIERTEL_S = 900
PREIS_VIERTEL = 144          # EVCC_ABGLEICH_V1: so viele Viertel ab jetzt (36 h) gehen in den Vergleich
PREIS_MIN_VIERTEL = 32       # so viele muessen beide kennen (8 h)
PREIS_HOEHE_CT = 2.0         # im Mittel so weit auseinander: eine Preisgrenze in evcc greift anders als im Plan
PREIS_ZEIT_CT = 1.0          # so viel teurer waeren die vier Stunden, die evcc fuer die billigsten haelt
PREIS_FEST_CT, PREIS_BEWEGT_CT = 0.1, 3.0   # hoechstens so viel Bewegung: fester Preis; ab so viel: wechselnder
PV_WEIT_KWH, PV_WEIT_MAL = 5.0, 2.0         # so weit und um diesen Faktor auseinander: in einer der beiden Prognosen stimmt die Anlage nicht


def _zahl(x):
    if isinstance(x, bool):
        return None
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def auszug(state):
    """nur FELDER (und in forecast nur FORECAST_FELDER) -- alles andere faellt weg, auch influx/mqtt mit Zugangsdaten. -> dict"""
    if not isinstance(state, dict):
        return {}
    st = state.get('result', state) if isinstance(state.get('result'), dict) else state
    out = {k: st[k] for k in FELDER if k in st and k != 'forecast'}
    f = st.get('forecast')
    if isinstance(f, dict):
        out['forecast'] = {k: f[k] for k in FORECAST_FELDER if k in f}
    s = st['schalter'] if isinstance(st.get('schalter'), dict) else schalter(st)   # EVCC_ABGLEICH_V1; ein Auszug bleibt, wie er ist
    if s is not None:
        out['schalter'] = s
    return out


# ---------------- EVCC_ABGLEICH_V1 ----------------
def _aus(x):
    return x in (None, False) or str(x).strip().lower() in ('off', 'false', '0', '', 'none', 'unknown')


def schalter(st):
    """/api/state -> was in evcc den Hausakku oder die Waermepumpe mitsteuern kann (nur Schalter und Namen der Waerme-Ladepunkte), None: kein /api/state. Felder wie evcc_felder in
    platte.py. steuerbar None: evcc sagt es nicht."""
    if not isinstance(st, dict) or not isinstance(st.get('loadpoints'), list) and 'battery' not in st:
        return None
    b = st.get('battery')
    D = b.get('devices') if isinstance(b, dict) else b if isinstance(b, list) else []
    K = [d.get('controllable') for d in D if isinstance(d, dict)] if isinstance(D, list) else [None]
    da = lambda k: st[k] if isinstance(st.get(k), bool) else None
    me, L = st.get('batteryModeExternal'), [lp for lp in st.get('loadpoints') or [] if isinstance(lp, dict)] if isinstance(st.get('loadpoints'), list) else []
    return {'steuerbar': True if True in K else False if all(c is False for c in K) and not (isinstance(b, dict) and b and not isinstance(D, list)) else None,
            'optimizer': da('optimizer'), 'automatik': None if st.get('optimizerAutomatic') is None else str(st['optimizerAutomatic'])[:20], 'netzlade_grenze': _zahl(st.get('batteryGridChargeLimit')),
            'entladesperre': da('batteryDischargeControl'), 'modus_extern': None if isinstance(me, bool) or _aus(me) else str(me).strip()[:20], 'netz_entladen': da('batteryGridDischarge'),
            'netz_entlade_grenze': _zahl(st.get('batteryGridDischargeLimit')), 'preisgrenze': any(_zahl(lp.get('smartCostLimit')) is not None for lp in L),
            'preisgrenze_lp': [k + 1 for k, lp in enumerate(L) if _zahl(lp.get('smartCostLimit')) is not None],   # Nummern wie in evcc: der Waechter nimmt die heraus, die die App selbst gesetzt hat
            'waerme': [' '.join(str(lp.get('title') or k + 1).split())[:40] for k, lp in enumerate(L) if lp.get('chargerFeatureHeating') and str(lp.get('mode') or '') != 'off'][:6]}


def unvollstaendig(s):
    """sagt evcc nicht, ob es den Akku steuern kann oder ob seine Automatik laeuft? (wie evcc_luecke in platte.py)"""
    klar = s['netzlade_grenze'] is not None or s['entladesperre'] is True or s['modus_extern'] is not None or s['netz_entladen'] is True or s['netz_entlade_grenze'] is not None
    return s['steuerbar'] is None or s['steuerbar'] is True and s['automatik'] is None and s['optimizer'] is None and not klar


def mitsteuern(s, akku, streng, wp, ww=False, fremd=False):
    """-> [{'feld', 'text'}]: was in evcc umzustellen ist, damit nie zwei dasselbe stellen, und wo es dort steht (Oberflaeche von evcc 0.321). akku: die App fuehrt den Hausakku. streng: die App
    stellt etwas ueber evcc -- dann haelt sie auch an, wenn der Optimizer an ist und evcc nicht sagt, dass seine Automatik aus ist (OPT_NUR_RAT_V1); sonst stoert erst seine Automatik. wp: die App fuehrt die Waermepumpe ohne evcc.
    ww (WW_DOPPELT_V1): sie fuehrt eine Warmwasser-Waermepumpe als Geraet. fremd (FREMD_AKKU_V1): die App stellt den Hausakku gerade nicht selbst ueber evcc, ein Modus von aussen
    stammt also von einem anderen Programm. Rein, wirft nie."""
    if not isinstance(s, dict):
        return []
    out, p = [], lambda feld, text: out.append({'feld': feld, 'text': text})
    if (akku or streng) and (not _aus(s.get('automatik')) or streng and s.get('optimizer') is True and s.get('automatik') != 'off'):   # OPT_NUR_RAT_V1
        p('optimizer', 'In der Konfiguration den \u201eOptimizer\u201c ausschalten.')
    if akku and s.get('steuerbar') is not False:
        if s.get('entladesperre') is True:
            p('batteryDischargeControl', 'Unter \u201eHausbatterie\u201c ausschalten: \u201eEntladung der Hausbatterie im Schnell-Modus und bei geplantem Laden verhindern\u201c.')
        if s.get('netzlade_grenze') is not None:
            p('batteryGridChargeLimit', 'Unter \u201eHausbatterie\u201c, \u201eNetzladen\u201c die Grenze l\u00f6schen.')
        if s.get('netz_entladen') is True or s.get('netz_entlade_grenze') is not None:
            p('batteryGridDischarge', 'Unter \u201eHausbatterie\u201c, \u201eNetzentladen\u201c die Entladung ins Stromnetz ausschalten.')
        if fremd and s.get('modus_extern'):
            p('batteryModeExternal', 'Ein anderes Programm stellt gerade deinen Hausakku \u00fcber evcc, zum Beispiel EOS connect oder eine Automation. Schalte es dort aus.')
    if (wp or ww) and s.get('waerme'):
        p('waerme_ladepunkt', 'Ist \u201e%s\u201c deine %s? Dann dort auf \u201eAus\u201c stellen, denn sie steuert schon die App.' % ('\u201c oder \u201e'.join(s['waerme']), 'W\u00e4rmepumpe' if wp else 'Warmwasser-W\u00e4rmepumpe'))
    return out


def preis_vergleich(ab, ct, app):
    """ab (unix, ein Viertelanfang) und ct [ct/kWh oder None je Viertel] aus evcc, app {unix: ct/kWh} aus dem Plan -> {'art', 'evcc_ct', 'app_ct', 'mehr_ct', 'viertel'} oder None (zu wenig
    gemeinsame Viertel). art: None (passt), 'evcc_fest' (evcc kennt die wechselnden Preise nicht), 'app_fest', 'zeit' (andere Stunden gelten als billig), 'hoehe'. Rein, wirft nie."""
    try:
        P = [(float(x), float(app[int(ab) + VIERTEL_S * i])) for i, x in enumerate(ct) if _zahl(x) is not None and _zahl(app.get(int(ab) + VIERTEL_S * i)) is not None]
        n = len(P)
        if n < PREIS_MIN_VIERTEL:
            return None
        e, a = [x for x, _y in P], [y for _x, y in P]
        d, bewegt, k = sorted(x - y for x, y in P), lambda v: max(v) - min(v), min(16, n // 4)
        T = [y for x, y in P if x <= sorted(e)[k - 1] + 1e-6]   # die billigsten vier Stunden nach evcc; bei gleichem Preis alle
        mehr = (sum(T) - sum(sorted(a)[:len(T)])) / len(T)
        fest = [bewegt(v) <= PREIS_FEST_CT for v in (e, a)]
        art = ('evcc_fest' if fest[0] and bewegt(a) >= PREIS_BEWEGT_CT else 'app_fest' if fest[1] and bewegt(e) >= PREIS_BEWEGT_CT else 'zeit' if not any(fest) and mehr >= PREIS_ZEIT_CT
               else 'hoehe' if abs(d[n // 2]) >= PREIS_HOEHE_CT else None)
        return {'art': art, 'evcc_ct': round(sum(e) / n, 1), 'app_ct': round(sum(a) / n, 1), 'mehr_ct': round(mehr, 1), 'viertel': n}
    except Exception:   # noqa: BLE001
        return None


def pv_vergleich(evcc_kwh, app_kwh):
    """die Prognose fuer morgen in evcc und im Plan -> {'evcc_kwh', 'app_kwh', 'weit'} oder None, wenn eine fehlt. Rein."""
    e, a = _zahl(evcc_kwh), _zahl(app_kwh)
    if e is None or a is None or e < 0 or a < 0:
        return None
    return {'evcc_kwh': round(e, 1), 'app_kwh': round(a, 1), 'weit': abs(e - a) >= PV_WEIT_KWH and max(e, a) >= PV_WEIT_MAL * min(e, a)}


def viertel_des_tags(tag, tz):
    """Starts der Viertel des Kalendertags tag (date) in tz -- 92/96/100 an den Umstelltagen."""
    a = _dt.datetime(tag.year, tag.month, tag.day, tzinfo=tz)
    b = a + _dt.timedelta(days=1)
    a_u, b_u = a.astimezone(_dt.timezone.utc), _dt.datetime(b.year, b.month, b.day, tzinfo=tz).astimezone(_dt.timezone.utc)
    n = int(round((b_u - a_u).total_seconds() / VIERTEL_S))
    return [a_u + _dt.timedelta(seconds=VIERTEL_S * i) for i in range(n)]


def _tag_grenzen(tag, tz):
    a = _dt.datetime(tag.year, tag.month, tag.day, tzinfo=tz)
    n = tag + _dt.timedelta(days=1)
    return a.timestamp(), _dt.datetime(n.year, n.month, n.day, tzinfo=tz).timestamp()


def _trapez_wh(reihe, von, bis):
    """Energie in Wh zwischen von und bis (unix) aus Punkten [unix, W], linear dazwischen (wie evcc solarEnergy)."""
    e = 0.0
    for (t0, w0), (t1, w1) in zip(reihe, reihe[1:]):
        a, b = max(t0, von), min(t1, bis)
        if b <= a or t1 <= t0:
            continue
        wa = w0 + (a - t0) * (w1 - w0) / (t1 - t0)
        wb = w0 + (b - t0) * (w1 - w0) / (t1 - t0)
        e += (wa + wb) / 2.0 * (b - a) / 3600.0
    return e


def _reihe(ts):
    if not isinstance(ts, list) or len(ts) < 2:
        return None
    r = []
    for p in ts:
        if not (isinstance(p, (list, tuple)) and len(p) == 2 and _zahl(p[0]) is not None and _zahl(p[1]) is not None and abs(_zahl(p[0])) < 1e11):   # SOLAR_FORM_V1: [Beginn, Ende, Wert] und Millisekunden sind eine andere Form
            return None
        r.append((float(p[0]), max(0.0, float(p[1]))))
    if any(b[0] <= a[0] for a, b in zip(r, r[1:])):
        return None
    return r


def _iso(t, tz):
    return _dt.datetime.fromtimestamp(t, tz).isoformat(timespec='seconds')


def solar_teile(f, tz):
    """SOLAR_FORM_V1: forecast -> (Reihe [[unix, W], ...] roh | None, Skala, {'today': {'energy', 'complete'}, 'tomorrow', 'dayAfterTomorrow'}, bekannt). Drei Formen:
      bis evcc 0.321        forecast.solar {scale, today, tomorrow, dayAfterTomorrow, timeseries}
      evcc PR 36875         forecast.solar ist die Reihe, der Rest steht in forecast.solarDetails
      evcc PR 37050         wie 36875, in solarDetails statt der drei Tage days [{ts, energy, complete}]: ts = Beginn des Tages (unix). Ein Tag ohne Daten fehlt in der Liste, darum zaehlt ts, nie der Platz
    bekannt False: evcc nennt eine Prognose, aber in keiner dieser Formen. Eine leere Prognose ist bekannt."""
    so, de = f.get('solar'), f.get('solarDetails')
    alt = isinstance(so, dict)
    ts = so.get('timeseries') if alt else so
    if de in (None, {}) and alt:
        de = so
    tage = {}
    namen = ('today', 'tomorrow', 'dayAfterTomorrow')
    ok = de in (None, {}) or isinstance(de, dict) and any(k in de for k in namen + ('days',)) or alt and de is so and 'timeseries' in so
    if isinstance(de, dict):
        tage = {k: de[k] for k in namen if isinstance(de.get(k), dict)}
        ok = ok and all(de.get(k) is None or k in tage and _zahl(tage[k].get('energy')) is not None for k in namen)
        if isinstance(de.get('days'), list):
            for d in de['days']:
                t = _zahl(d.get('ts')) if isinstance(d, dict) else None
                if t is None or not 0 < t < 1e11 or _zahl(d.get('energy')) is None:   # keine Sekunden seit 1970: eine andere Form
                    ok = False
                    continue
                tage[_dt.datetime.fromtimestamp(t + 43200.0, tz).date()] = d   # die Tagesmitte: an den Umstelltagen und bei anderer Zeitzone in evcc derselbe Tag
        elif de.get('days') is not None:
            ok = False
    if ts not in (None, [], {}) and not (isinstance(ts, list) and (len(ts) < 2 or _reihe(ts) is not None)):
        ok = False
    return ts, _zahl(de.get('scale')) if isinstance(de, dict) else None, tage, ok


def solar_fremd(state, tz=_dt.timezone.utc):
    """SOLAR_FORM_V1: nennt evcc eine Solarprognose, die diese Fassung nicht lesen kann (neue Schnittstelle)? Wirft nie."""
    try:
        return not solar_teile(auszug(state).get('forecast') or {}, tz)[3]
    except Exception:   # noqa: BLE001
        return True


def zustaende(state, jetzt, tz):
    """/api/state (roh oder auszug) + jetzt (aware datetime) + tz -> {'zustaende': {eid: {state, attributes}}, 'gruende': [str]}. Wirft nie."""
    Z, G = {}, []
    try:
        st = auszug(state)
        f = st.get('forecast') or {}
        stand = jetzt.isoformat(timespec='seconds')
        heute = jetzt.astimezone(tz).date()
        # PV
        ts, sk, tage, bekannt = solar_teile(f, tz)   # SOLAR_FORM_V1
        if not bekannt:
            G.append('PV-Prognose: evcc nennt sie in einer unbekannten Form (neue evcc-Fassung?)')
        if ts in (None, [], {}) and not tage:
            G.append('evcc ohne PV-Prognose (forecast.solar)')
        else:
            basis = {'einheit': 'kWh', 'unit_of_measurement': 'kWh', 'quelle': 'evcc', 'skala': sk, 'stand': stand}
            r = _reihe(ts)
            if r is None:
                G.append('PV-Prognose: Reihe fehlt oder ist kaputt')
            else:
                a, b = _tag_grenzen(heute, tz)
                if r[-1][0] > jetzt.timestamp() + 3600.0:   # eine Reihe, die endet, ist keine Prognose mehr
                    Z[EIDS['pv.prognose_kurve']] = {'state': '%.3f' % (_trapez_wh(r, a, b) / 1000.0),
                                                    'attributes': dict(basis, device_class='energy', friendly_name='PV-Prognose von evcc', reihe=[[_iso(t, tz), round(w, 1)] for t, w in r])}
                else:
                    G.append('PV-Prognose: Reihe endet %s' % _iso(r[-1][0], tz))
                if r[0][0] > a or r[-1][0] < b - VIERTEL_S:
                    G.append('PV-Prognose: Reihe deckt den Tag nicht (ab %s)' % _iso(r[0][0], tz))
                else:
                    Z[EIDS['pv.prognose_heute_kwh']] = {'state': '%.3f' % (_trapez_wh(r, a, b) / 1000.0),
                                                        'attributes': dict(basis, reihe=[[_iso(t, tz), round(w, 1)] for t, w in r])}
            for n, (rolle, k, ganz) in enumerate((('pv.prognose_rest_kwh', 'today', False), ('pv.prognose_morgen_kwh', 'tomorrow', True),
                                                  ('pv.prognose_uebermorgen_kwh', 'dayAfterTomorrow', True))):
                d = tage.get(k, tage.get(heute + _dt.timedelta(days=n)))
                e = _zahl(d.get('energy')) if isinstance(d, dict) else None
                if e is None or e < 0:
                    G.append('PV-Prognose %s fehlt' % k)
                elif ganz and d.get('complete') is not True:
                    G.append('PV-Prognose %s unvollstaendig' % k)
                else:
                    Z[EIDS[rolle]] = {'state': '%.3f' % (e / 1000.0), 'attributes': dict(basis)}
        # Preis
        gr = f.get('grid')
        if not isinstance(gr, list) or not gr:
            G.append('evcc ohne Preisreihe (forecast.grid)')
        else:
            iv = []
            for p in gr:
                if not (isinstance(p, (list, tuple)) and len(p) >= 3 and all(_zahl(x) is not None for x in p[:3]) and p[1] > p[0]):
                    iv = None
                    break
                iv.append((float(p[0]), float(p[1]), float(p[2]) * 100.0))
            if iv is None:
                G.append('Preisreihe kaputt')
            else:
                def tagesliste(tag):   # EVCC_PREIS_FORM_V1: Tibber-Form {"t", "ct"} wie der Poller (zeitreihe/schatten_rest liest nur diese Form)
                    try:
                        from basis import preis_quelle as pq_
                    except ImportError:   # Selbsttest/Gate aus dem Ordner basis: das Nachbarmodul
                        import preis_quelle as pq_
                    return pq_.viertel_liste(iv, tag, tz)[0]
                h = tagesliste(heute)
                jt = jetzt.timestamp()
                jw = [x[2] for x in iv if x[0] <= jt < x[1]]
                if h is None or not jw:
                    G.append('Preisreihe deckt heute nicht ganz')
                else:
                    m = tagesliste(heute + _dt.timedelta(days=1))
                    at = {'heute_viertel': h, 'viertel_abruf': stand, 'unit_of_measurement': 'ct/kWh', 'quelle': 'evcc',
                          'viertel_status': 'evcc Preisprognose%s' % ('' if m is not None else ', morgen noch offen')}
                    if m is not None:
                        at['morgen_viertel'] = m
                    Z[EIDS['preis.tibber']] = {'state': '%.4f' % jw[0], 'attributes': at}
        # EVCC_ABGLEICH_V1
        s = st.get('schalter')
        if isinstance(s, dict):
            q0 = int(jetzt.timestamp()) // VIERTEL_S * VIERTEL_S
            R = sorted((float(x[0]), float(x[1]), float(x[2]) * 100.0) for x in gr if isinstance(x, (list, tuple)) and len(x) >= 3 and all(_zahl(y) is not None for y in x[:3])) if isinstance(gr, list) else []
            ct, k = [], 0
            for q in range(q0, q0 + PREIS_VIERTEL * VIERTEL_S, VIERTEL_S):   # der Preis in der Mitte des Viertels (evcc fuehrt Viertel oder Stunden)
                while k < len(R) and R[k][1] <= q + VIERTEL_S / 2.0:
                    k += 1
                ct.append(round(R[k][2], 2) if k < len(R) and R[k][0] <= q + VIERTEL_S / 2.0 else None)
            while ct and ct[-1] is None:
                ct.pop()
            m_ = Z.get(EIDS['pv.prognose_morgen_kwh'])
            Z[EIDS['evcc.abgleich']] = {'state': 'UNVOLLSTAENDIG' if unvollstaendig(s) else 'OK',
                                        'attributes': dict(s, preis_ab=q0, preis_ct=ct, pv_morgen_kwh=_zahl(m_['state']) if m_ else None, solar_fremd=not bekannt, quelle='evcc', stand=stand)}
    except Exception as e:   # nie werfen: dann keine Zustaende
        return {'zustaende': {}, 'gruende': ['evcc_quelle: %s' % type(e).__name__]}
    return {'zustaende': Z, 'gruende': G}


def __getattr__(name):   # PRUEFTEIL_V1: Selbsttest und Attrappen liegen in pruef/evcc_quelle_teil.py und kommen erst, wenn jemand sie braucht
    if name not in ('selbsttest',):
        raise AttributeError(name)
    import os
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'evcc_quelle', name)


if __name__ == '__main__':
    import sys
    sys.exit(__getattr__('selbsttest')() if '--selbsttest' in sys.argv else 2)
