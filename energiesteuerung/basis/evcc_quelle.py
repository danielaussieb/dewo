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
  sensor.es_evcc_pv_rest_kwh         pv.prognose_rest_kwh    forecast.solar.today.energy (evcc: Rest ab jetzt) / 1000
  sensor.es_evcc_pv_morgen_kwh       pv.prognose_morgen_kwh  forecast.solar.tomorrow.energy / 1000 (nur wenn complete)
  sensor.es_evcc_pv_uebermorgen_kwh  (Weitblick)             forecast.solar.dayAfterTomorrow.energy / 1000 (nur wenn complete)
    Attribute je PV-Entity: einheit kWh, quelle evcc, skala (forecast.solar.scale), stand; an heute dazu reihe [[iso, W], ...] (alle Punkte)
  sensor.es_pv_evcc                  pv.prognose_kurve       PV_EVCC_KURVE_V1: die ganze Reihe (Attribut reihe [[iso, W], ...]), auch wenn sie erst ab jetzt beginnt; Zustand = kWh von
                                                              heute, soweit die Reihe reicht. Waehlbar als PV-Prognose (zeitreihe.py), Stundenwerte und Deckung rechnet pv_quelle.py
  sensor.es_evcc_preis               preis.tibber            Zustand = Preis jetzt in ct/kWh; heute_viertel/morgen_viertel in ct/kWh je Viertel
    des Kalendertags (92/96/100), viertel_abruf = jetzt, viertel_status; morgen_viertel nur, wenn der ganze Tag in forecast.grid steht.
"""
import datetime as _dt
import math

FASSUNG = 'EVCC_QUELLE_V3'   # V3 PV_EVCC_KURVE_V1 (22.12.2026): dazu die ganze Reihe als sensor.es_pv_evcc. V2 EVCC_PREIS_FORM_V1 (20.12.2026): heute_/morgen_viertel als [{'t': 'HH:MM', 'ct': x}] statt Zahlen -- schatten_rest.preise_aus_ha
                           # (zeitreihe.py in der App) las Zahlen als 'Eintrag unlesbar' und rechnete mit 30 ct. Rueckweg: ein --zurueck mit dem Buendel.
FELDER = ('forecast', 'tariffGrid', 'tariffFeedIn', 'currency', 'timezone')   # die EINZIGEN Felder aus /api/state, die hier gelesen werden
FORECAST_FELDER = ('solar', 'grid', 'feedin')
EIDS = {'pv.prognose_heute_kwh': 'sensor.es_evcc_pv_heute_kwh', 'pv.prognose_rest_kwh': 'sensor.es_evcc_pv_rest_kwh',
        'pv.prognose_morgen_kwh': 'sensor.es_evcc_pv_morgen_kwh', 'pv.prognose_uebermorgen_kwh': 'sensor.es_evcc_pv_uebermorgen_kwh',
        'pv.prognose_kurve': 'sensor.es_pv_evcc', 'preis.tibber': 'sensor.es_evcc_preis'}
VIERTEL_S = 900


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
    return out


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
        if not (isinstance(p, (list, tuple)) and len(p) >= 2 and _zahl(p[0]) is not None and _zahl(p[1]) is not None):
            return None
        r.append((float(p[0]), max(0.0, float(p[1]))))
    if any(b[0] <= a[0] for a, b in zip(r, r[1:])):
        return None
    return r


def _iso(t, tz):
    return _dt.datetime.fromtimestamp(t, tz).isoformat(timespec='seconds')


def zustaende(state, jetzt, tz):
    """/api/state (roh oder auszug) + jetzt (aware datetime) + tz -> {'zustaende': {eid: {state, attributes}}, 'gruende': [str]}. Wirft nie."""
    Z, G = {}, []
    try:
        st = auszug(state)
        f = st.get('forecast') or {}
        stand = jetzt.isoformat(timespec='seconds')
        heute = jetzt.astimezone(tz).date()
        # PV
        so = f.get('solar')
        if not isinstance(so, dict):
            G.append('evcc ohne PV-Prognose (forecast.solar)')
        else:
            sk = _zahl(so.get('scale'))
            basis = {'einheit': 'kWh', 'unit_of_measurement': 'kWh', 'quelle': 'evcc', 'skala': sk, 'stand': stand}
            r = _reihe(so.get('timeseries'))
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
            for rolle, k, ganz in (('pv.prognose_rest_kwh', 'today', False), ('pv.prognose_morgen_kwh', 'tomorrow', True),
                                   ('pv.prognose_uebermorgen_kwh', 'dayAfterTomorrow', True)):
                d = so.get(k)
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
    print('%s SELBSTTEST: %d ok / %d FEHL' % (FASSUNG, ok[0], len(fehl)))
    return 0 if not fehl else 1


if __name__ == '__main__':
    import sys
    sys.exit(selbsttest() if '--selbsttest' in sys.argv else 2)
