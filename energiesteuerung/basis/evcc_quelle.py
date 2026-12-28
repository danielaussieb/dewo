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

    def demo(tag, stunden=96, preis_tage=4, solar_w=1000.0):
        a = _dt.datetime(tag.year, tag.month, tag.day, tzinfo=tz).timestamp()
        ts = [[a + VIERTEL_S * i, solar_w if 40 <= (i % 96) < 64 else 0.0] for i in range(stunden * 4)]
        gr = [[a + VIERTEL_S * i, a + VIERTEL_S * (i + 1), 0.2 + 0.01 * (i % 4)] for i in range(preis_tage * 96)]
        return {'forecast': {'solar': {'scale': 1.03, 'today': {'energy': 2500.0, 'complete': True}, 'tomorrow': {'energy': 6000.0, 'complete': True},
                                       'dayAfterTomorrow': {'energy': 6000.0, 'complete': False}, 'timeseries': ts}, 'grid': gr,
                             'co2': [[1, 2, 3]]},
                'influx': {'url': 'http://x', 'token': 'GEHEIM-T', 'password': 'GEHEIM-P'}, 'mqtt': {'password': 'GEHEIM-M'}, 'tariffGrid': 0.2}

    tag = _dt.date(2026, 12, 19)
    jetzt = _dt.datetime(2026, 12, 19, 13, 7, tzinfo=tz)
    S = demo(tag)
    a = auszug(S)
    ck('influx' not in a and 'mqtt' not in a and 'GEHEIM' not in repr(a) and 'co2' not in a['forecast'], 'auszug: keine Zugangsdaten, nur Felder')
    r = zustaende(S, jetzt, tz)
    Z = r['zustaende']
    ck('GEHEIM' not in repr(r), 'zustaende ohne Zugangsdaten')
    # 24 Viertel a 1000 W = 6 kWh; Trapez: die Flanken je halbes Viertel -> 6,0 kWh (Anstieg und Abfall je 0,125 kWh dazu/weg)
    hk = float(Z['sensor.es_evcc_pv_heute_kwh']['state'])
    ck(abs(hk - 6.0) < 0.01, 'PV heute aus der Reihe 6,0 kWh (%s)' % hk)
    ck(Z['sensor.es_evcc_pv_rest_kwh']['state'] == '2.500' and Z['sensor.es_evcc_pv_morgen_kwh']['state'] == '6.000', 'PV rest/morgen aus evcc')
    ck('sensor.es_evcc_pv_uebermorgen_kwh' not in Z and any('unvollstaendig' in g for g in r['gruende']), 'uebermorgen unvollstaendig -> kein Zustand')
    ck(Z['sensor.es_evcc_pv_heute_kwh']['attributes']['skala'] == 1.03, 'Skala durchgereicht')
    K = Z['sensor.es_pv_evcc']
    ck(K['state'] == '6.000' and len(K['attributes']['reihe']) == 384 and K['attributes']['reihe'][0][0] == '2026-12-19T00:00:00+01:00', 'Kurve: alle Punkte (%s)' % K['state'])
    Sj = demo(tag); Sj['forecast']['solar']['timeseries'] = [p for p in Sj['forecast']['solar']['timeseries'] if p[0] >= jetzt.timestamp()]
    Zj = zustaende(Sj, jetzt, tz)['zustaende']
    ck('sensor.es_evcc_pv_heute_kwh' not in Zj and 2.5 < float(Zj['sensor.es_pv_evcc']['state']) < 3.0, 'Kurve: beginnt die Reihe erst jetzt, gibt es sie trotzdem (heute gesamt nicht)')
    Se = demo(tag, stunden=13)
    ck('sensor.es_pv_evcc' not in zustaende(Se, jetzt, tz)['zustaende'], 'Kurve: eine Reihe von gestern bis jetzt ist keine Prognose')
    # SOLAR_FORM_V1: dieselben Werte aus allen drei Formen
    F0 = demo(tag)['forecast']['solar']; F0['dayAfterTomorrow']['complete'] = True; ts0 = F0.pop('timeseries')
    t0 = lambda n: _dt.datetime(2026, 12, 19 + n, tzinfo=tz).timestamp()
    tg = [{'ts': t0(n), 'energy': e, 'complete': True} for n, e in enumerate((2500.0, 6000.0, 5000.0, 4000.0))]
    F0['dayAfterTomorrow']['energy'] = 5000.0
    pv_ = lambda so, **k: {e: z for e, z in zustaende({'loadpoints': [], 'forecast': dict({'solar': so}, **k)}, jetzt, tz)['zustaende'].items() if '_pv_' in e or e.endswith('pv_evcc')}
    fr_ = lambda so, **k: (solar_fremd({'forecast': dict({'solar': so}, **k)}, tz), zustaende({'loadpoints': [], 'forecast': dict({'solar': so}, **k)}, jetzt, tz)['zustaende']['sensor.es_evcc_abgleich']['attributes']['solar_fremd'])
    V0 = pv_(dict(F0, timeseries=ts0))
    ck(len(V0) == 5 and V0['sensor.es_evcc_pv_uebermorgen_kwh']['state'] == '5.000' and pv_(ts0, solarDetails=F0) == V0 and pv_(ts0, solarDetails={'scale': 1.03, 'days': tg}) == V0, 'SOLAR_FORM_V1: die alte und beide neuen Formen geben dieselben Werte')
    ck([fr_(dict(F0, timeseries=ts0)), fr_(ts0, solarDetails=F0), fr_(ts0, solarDetails={'days': tg}), fr_(None), fr_([]), fr_({}), fr_(dict(F0)), fr_(ts0), fr_(ts0, solarDetails={}), fr_(None, solarDetails={'days': []})] == [(False, False)] * 10, 'SOLAR_FORM_V1: Bekanntes und Leeres ist nicht fremd')
    L_ = pv_(ts0, solarDetails={'days': tg[:1] + tg[2:]})
    ck('sensor.es_evcc_pv_morgen_kwh' not in L_ and L_['sensor.es_evcc_pv_uebermorgen_kwh']['state'] == '5.000', 'SOLAR_FORM_V1: fehlt morgen in der Liste, rutscht uebermorgen nicht nach')
    ck([fr_(x, **k) for x, k in ((ts0, {'solarDetails': {'daily': tg}}), (ts0, {'solarDetails': {'days': [{'date': 'x', 'energy': 1}]}}), (ts0, {'solarDetails': {'days': {'0': tg[0]}}}), ({'rates': ts0}, {}), ([{'t': 1, 'w': 2}] * 3, {}), ('x', {}), (dict(F0, timeseries={'a': 1}), {}))]
       == [(True, True)] * 7 and len(pv_(ts0, solarDetails={'daily': tg})) == 2, 'SOLAR_FORM_V1: eine unbekannte Form wird genannt, die lesbare Reihe gilt weiter')
    # so nennt evcc die Preise: [Beginn, Ende, Wert]
    dr, rm = [[t, t + 900.0, w] for t, w in ts0], [[t * 1000.0, w] for t, w in ts0]
    gr_ = {'grid': demo(tag)['forecast']['grid']}
    ck(all(fr_(x, **k) == (True, True) and not [e for e in pv_(x, **k) if e.endswith(('pv_evcc', 'heute_kwh'))] and 'sensor.es_evcc_preis' in zustaende({'forecast': dict(gr_, solar=x, **k)}, jetzt, tz)['zustaende']
           for x, k in ((dr, {}), (rm, {}), (dict(F0, timeseries=dr), {}), (dict(F0, timeseries=rm), {}), (0, {'solarDetails': 0}))), 'SOLAR_FORM_V1: Dreierpunkte, Millisekunden und Zahlen statt einer Reihe: genannt, nie gelesen, der Preis bleibt')
    ck([fr_(ts0, solarDetails=x)[0] for x in ({'days': [{'ts': tg[0]['ts'], 'yield': 1.0}]}, {'today': 1.0}, {'today': {'kwh': 1.0}}, {'today': None})] == [True, True, True, False], 'SOLAR_FORM_V1: ein Tag ohne lesbare Menge ist eine unbekannte Form')
    ck(pv_([[str(int(t)), w] for t, w in ts0], solarDetails=F0) == V0, 'SOLAR_FORM_V1: Zeiten als Zahl-Text wie bisher')
    ms = {'days': [dict(d, ts=d['ts'] * 1000.0) for d in tg]}
    ck(fr_(ts0, solarDetails=ms) == (True, True) and len(pv_(ts0, solarDetails=ms)) == 2 and any('unbekannten Form' in g for g in zustaende({'loadpoints': [], 'forecast': {'solar': ts0, 'solarDetails': ms}}, jetzt, tz)['gruende']),
       'SOLAR_FORM_V1: Zeiten in Millisekunden sind eine unbekannte Form, mit Grund')
    tm = _dt.datetime(2026, 3, 28, 12, 0, tzinfo=tz)
    ck([zustaende({'forecast': {'solar': [], 'solarDetails': {'days': [{'ts': _dt.datetime(2026, 3, 28 + n, tzinfo=tz).timestamp(), 'energy': 1000.0 * n, 'complete': True} for n in range(3)]}}}, tm, tz)['zustaende'][e]['state']
        for e in ('sensor.es_evcc_pv_morgen_kwh', 'sensor.es_evcc_pv_uebermorgen_kwh')] == ['1.000', '2.000'], 'SOLAR_FORM_V1: ueber die Zeitumstellung der richtige Tag')
    P = Z['sensor.es_evcc_preis']
    ck(len(P['attributes']['heute_viertel']) == 96 and len(P['attributes']['morgen_viertel']) == 96, 'Preis 96/96 Viertel')
    ck(P['attributes']['heute_viertel'][1] == {'t': '00:15', 'ct': 21.0} and P['state'] == '20.0000', 'Preis in ct/kWh, jetzt = Viertel 13:00 (%s)' % P['state'])
    # Umstelltag 29.03.2026: 92 Viertel
    t2 = _dt.date(2026, 3, 29)
    S2 = demo(t2)
    a2 = _dt.datetime(2026, 3, 29, tzinfo=tz).timestamp()
    S2['forecast']['grid'] = [[a2 + VIERTEL_S * i, a2 + VIERTEL_S * (i + 1), 0.3] for i in range(400)]
    S2['forecast']['solar']['timeseries'] = [[a2 + VIERTEL_S * i, 0.0] for i in range(400)]
    Z2 = zustaende(S2, _dt.datetime(2026, 3, 29, 12, 0, tzinfo=tz), tz)['zustaende']
    ck(len(Z2['sensor.es_evcc_preis']['attributes']['heute_viertel']) == 92, 'Umstelltag Maerz: 92 Viertel')
    # morgen fehlt
    S3 = demo(tag, preis_tage=1)
    r3 = zustaende(S3, jetzt, tz)
    ck('morgen_viertel' not in r3['zustaende']['sensor.es_evcc_preis']['attributes'], 'Preis morgen fehlt -> kein morgen_viertel')
    # heute nicht ganz -> kein Preis
    S4 = demo(tag)
    S4['forecast']['grid'] = S4['forecast']['grid'][10:]
    ck('sensor.es_evcc_preis' not in zustaende(S4, jetzt, tz)['zustaende'], 'Preisreihe ohne Tagesanfang -> kein Preis')
    # Reihe kaputt / fehlt
    S5 = demo(tag)
    S5['forecast']['solar']['timeseries'][3] = ['x', 1]
    ck('sensor.es_evcc_pv_heute_kwh' not in zustaende(S5, jetzt, tz)['zustaende'], 'kaputte Reihe -> kein PV heute')
    S6 = demo(tag)
    S6['forecast']['solar']['timeseries'] = S6['forecast']['solar']['timeseries'][40:]
    ck('sensor.es_evcc_pv_heute_kwh' not in zustaende(S6, jetzt, tz)['zustaende'], 'PV-Reihe ohne Tagesanfang -> kein PV heute')
    ck(zustaende(None, jetzt, tz)['zustaende'] == {}, 'kein State -> nichts')
    ck(zustaende({'forecast': 'x'}, jetzt, tz)['zustaende'] == {}, 'forecast kein Objekt -> nichts')
    # EVCC_ABGLEICH_V1
    G = {'battery': {'devices': [{'controllable': True}, {'controllable': False}]}, 'loadpoints': [{'title': 'Auto', 'mode': 'pv'}], 'optimizer': False, 'optimizerAutomatic': 'off',
         'batteryDischargeControl': False, 'influx': {'token': 'GEHEIM-T'}}
    s_ = lambda **k: schalter(dict(G, **k)); f_ = lambda s, akku=True, streng=False, wp=False: [x['feld'] for x in mitsteuern(s, akku, streng, wp)]
    ck(f_(s_()) == [] and f_(s_(), True, True, True) == [] and s_()['steuerbar'] is True and s_()['preisgrenze'] is False and 'GEHEIM' not in repr(auszug(G)), 'Abgleich: alles aus -> nichts zu tun')
    ck(f_(s_(batteryDischargeControl=True, batteryGridChargeLimit=0.0, batteryGridDischarge=True)) == ['batteryDischargeControl', 'batteryGridChargeLimit', 'batteryGridDischarge'], 'Abgleich: Entladesperre, Netzladen (auch 0 ct), Netzentladen')
    ck(f_(s_(batteryDischargeControl=True, batteryGridChargeLimit=0.1), False, True) == [] and f_(s_(batteryDischargeControl=True, battery={'devices': [{'controllable': False}]})) == [], 'Abgleich: fuehrt die App den Akku nicht oder kann evcc ihn nicht stellen, stoert nichts')
    ck(f_(s_(optimizer=True)) == [] and f_(s_(optimizer=True), True, True) == [] and [f_(s_(optimizer=True, optimizerAutomatic=w), True, True) for w in (None, False, 'full')] == [['optimizer']] * 3 and f_(s_(optimizer=True, optimizerAutomatic='battery')) == ['optimizer'] and f_(s_(optimizerAutomatic='full'), False, False) == []
       and f_(s_(optimizerAutomatic='full'), False, True) == ['optimizer'], 'OPT_NUR_RAT_V1 Abgleich: der Optimizer stoert mit seiner Automatik, ueber evcc auch, solange evcc sie nicht ausdruecklich aus nennt')
    W_ = [{'title': ' WP  Keller ', 'chargerFeatureHeating': True, 'mode': 'pv'}, {'title': 'Stab', 'chargerFeatureHeating': True, 'mode': 'off'}, {'smartCostLimit': 0.1}, 'x']
    ck(f_(s_(loadpoints=W_), wp=True) == ['waerme_ladepunkt'] and f_(s_(loadpoints=W_)) == [] and s_(loadpoints=W_)['waerme'] == ['WP Keller'] and s_(loadpoints=W_)['preisgrenze'] is True and s_(loadpoints=W_)['preisgrenze_lp'] == [3], 'Abgleich: Waerme-Ladepunkt nur, wenn die App die Waermepumpe fuehrt')
    m_ = lambda s, **k: [(x['feld'], x['text']) for x in mitsteuern(s, k.pop('akku', False), False, k.pop('wp', False), **k)]
    ck([m_(s_(loadpoints=W_), wp=a, ww=b)[0][1].split(' deine ')[1].split('?')[0] for a, b in ((True, False), (False, True), (True, True))] == ['W\u00e4rmepumpe', 'Warmwasser-W\u00e4rmepumpe', 'W\u00e4rmepumpe'] and m_(s_(), ww=True) == [],
       'WW_DOPPELT_V1: fuehrt evcc auch die Warmwasser-Waermepumpe, steht es da')
    F_ = s_(batteryModeExternal='holddischarge')
    ck([f for f, _t in m_(F_, akku=True, fremd=True)] == ['batteryModeExternal'] and m_(F_, akku=True) == [] and m_(F_, fremd=True) == [] and m_(s_(batteryModeExternal='unknown'), akku=True, fremd=True) == [],
       'FREMD_AKKU_V1: ein anderes Programm stellt den Hausakku ueber evcc; nicht, wenn es die App selbst sein kann')
    ck(unvollstaendig(s_(battery={'power': 1})) and unvollstaendig(s_(optimizer=None, optimizerAutomatic=None)) and not unvollstaendig(s_(battery=[])) and not unvollstaendig(s_()) and s_(batteryModeExternal='unknown')['modus_extern'] is None
       and s_(batteryModeExternal='hold')['modus_extern'] == 'hold' and not unvollstaendig(s_(optimizer=None, optimizerAutomatic=None, batteryDischargeControl=True)), 'Abgleich: sagt evcc es nicht, gilt es als unbekannt')
    ck(schalter(None) is None and schalter({'forecast': {}}) is None and mitsteuern(None, True, True, True) == [] and auszug(auszug(G)) == auszug(G), 'Abgleich: kein evcc, nichts; der Auszug vom Auszug ist derselbe')
    A_ = zustaende(dict(demo(tag), **G), jetzt, tz)['zustaende']['sensor.es_evcc_abgleich']
    ck(A_['state'] == 'OK' and A_['attributes']['preis_ab'] == int(_dt.datetime(2026, 12, 19, 13, 0, tzinfo=tz).timestamp()) and A_['attributes']['preis_ct'][:5] == [20.0, 21.0, 22.0, 23.0, 20.0]
       and len(A_['attributes']['preis_ct']) == 144 and A_['attributes']['pv_morgen_kwh'] == 6.0 and 'GEHEIM' not in repr(A_), 'Abgleich: Preis je Viertel ab jetzt, PV morgen')
    ck(zustaende(dict(G, forecast={'grid': [[a_ * 3600 + 1.7e9, a_ * 3600 + 1.7e9 + 3600, 0.3] for a_ in range(3)]}), jetzt, tz)['zustaende']['sensor.es_evcc_abgleich']['attributes']['preis_ct'] == [], 'Abgleich: eine alte Preisreihe gibt keinen Preis')
    q_ = 1800000000; ap = [30.0 + 5.0 * math.sin(i / 8.0) for i in range(144)]; app = {q_ + 900 * i: x for i, x in enumerate(ap)}; v_ = lambda ct, a__=None: (preis_vergleich(q_, ct, app if a__ is None else a__) or {}).get('art', '-')
    ck(v_(ap) is None and v_([x + 1.5 for x in ap]) is None and v_([x - 14.0 for x in ap]) == 'hoehe' and v_(ap[72:] + ap[:72]) == 'zeit' and v_([30.0] * 144) == 'evcc_fest' and v_(ap, dict.fromkeys(app, 30.0)) == 'app_fest'
       and v_([30.0] * 144, dict.fromkeys(app, 30.4)) is None and v_([25.0] * 144, dict.fromkeys(app, 30.4)) == 'hoehe', 'Abgleich Preis: gleich, ohne Netzentgelt, andere Stunden, fest gegen wechselnd')
    ck(v_(ap[:31]) == '-' and v_([None] * 20 + ap[20:60]) is None and v_('x') == '-' and v_([sum(ap[i // 4 * 4:i // 4 * 4 + 4]) / 4.0 for i in range(144)]) is None, 'Abgleich Preis: zu wenig Viertel -> kein Urteil; Stunden gegen Viertel ist kein Unterschied')
    ck(v_([20.0] * 40 + [30.0] * 104, dict(zip(sorted(app), [24.0] * 16 + [20.0] * 24 + [30.0] * 104))) is None, 'Abgleich Preis: gelten viele Stunden als gleich billig, zaehlen alle')
    ck(preis_vergleich(q_, [x - 14.0 for x in ap], app)['evcc_ct'] < preis_vergleich(q_, [x - 14.0 for x in ap], app)['app_ct'] - 13.9, 'Abgleich Preis: die Zahlen gehoeren zur richtigen Seite')
    ck([(pv_vergleich(x, y) or {}).get('weit') for x, y in ((12.0, 14.0), (4.0, 9.5), (3.0, 7.0), (0.0, 5.0), (None, 5.0), (30.0, 16.0))] == [False, True, False, True, None, False], 'Abgleich PV: weit erst ab 5 kWh und dem Doppelten')
    print('%s SELBSTTEST: %d ok / %d FEHL' % (FASSUNG, ok[0], len(fehl)))
    return 0 if not fehl else 1


if __name__ == '__main__':
    import sys
    sys.exit(selbsttest() if '--selbsttest' in sys.argv else 2)
