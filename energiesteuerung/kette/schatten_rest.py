# -*- coding: ascii -*-
"""schatten_rest.py -- SCHATTEN_REST_V1 (04.12.2026, Buendel e3612b, Vertrag S9 Stufe 2 "Zulieferer im Schatten" par. 3; Rueckweg: ein --zurueck e3612b).

Ersatz fuer paho.mqtt.client NUR im Schatten der App (Umgebung ES_SCHATTEN=1; auf dem Rechner nie importiert): zeitreihe.py und waermefelder.py
publizieren wie bisher Discovery + State + Attribute; dieser Client nimmt die Nachrichten an (kein Netz, kein Verbindungsversuch) und legt beim
disconnect() je Sensor GENAU den Zustand ab, den Home Assistant (2026.12, MQTT-Sensor) aus diesen Nachrichten bildet -- per POST /api/states/<eid> an
HASS_URL (= das Lesetor der App; es reicht nichts an HA weiter). Nachgebaut nach dem Quelltext von HA (components/mqtt/entity.py, mqtt/sensor.py,
sensor/entity.py, helpers/entity.py, helpers/template):
  state      der value_template '{{ value_json.<feld> }}' auf die letzte State-Nachricht: str(wert).strip() (HA _render_json_path); nur diese Form
  attributes [state_class aus der Discovery] + die letzte Attribut-Nachricht (JSON-Objekt) ohne die Schluessel, die HA sperrt (MQTT_ATTRIBUTES_BLOCKED
             und beim Sensor last_reset/state_class) + [unit_of_measurement] + friendly_name = '<Geraet> <Name>' -- in dieser Reihenfolge wie HA
  eid        die Rolle des Katalogs (basis.anlage.ent), unter der die Leser (Verteiler, waermefelder, zeitstrahl) den Sensor fragen; gemessen 04.12.:
             = die entity_id, unter der HA den MQTT-Sensor fuehrt
Fail closed, laut: eine Form, die hier nicht nachgebaut ist (anderes Template, unbekannte Discovery-Felder, JSON mit NaN, das HA verwirft, nur State
oder nur Attribute, unbekannte unique_id), wirft SchattenFehler -- nichts abgelegt; ebenso ein HASS_URL, das nicht auf diesen Rechner zeigt (nie an
ein echtes HA). Eine leere Discovery-Nachricht (Sensor entfernen) und leere Nachrichten auf Topics ohne Sensor dieses Laufs: gezaehlt, nichts abgelegt.
SCHATTEN_PREIS_V1 (04.12.2026, e3612b, Entscheid der Hauptsitzung): preise_aus_ha() baut im Schatten fuer zeitreihe.py aus dem HA-Sensor der Rolle
preis.tibber (den der Verteiler liest; schreibt tibber_peak_poll.py stuendlich) genau die Liste [(Zeit, EUR/kWh)], die der GraphQL-Weg liefert: Viertel
aus heute_viertel/morgen_viertel ({t 'HH:MM' Ortszeit, ct auf 0,01 ct}), Stunden (nur wenn zeitreihe die Viertel verworfen hat) aus heute/morgen
({h, ct auf 0,1 ct}); der Tag aus viertel_abruf, die Uhrzeit Glied fuer Glied in echter Zeit ab Mitternacht (Zeitumstellung: 02:xx zweimal), EUR =
round(ct/100, 6) (Tibber liefert 4 Stellen: verlustfrei); behalten nur heute und morgen (wie Tibber today/tomorrow). Gemessen an 1002 Mitschnitten
10.11.-03.12.: 1001 Laeufe Stunde fuer Stunde exakt gleich der GraphQL-Reihe, der eine Rest ist der Morgen-Sprung (Sensor 8 min juenger als der Lauf).
Fehlt der Sensor, ist er aelter als PREIS_ALT_S oder leer: wirft mit Grund (zeitreihe: Fallback 0,30 mit Grund in preis_quelle und Fehlerzeile).
Verfall: hat die Discovery expire_after > 0, traegt der POST den Kopf X-Lesetor-Verfall-S (das Tor setzt den Zustand danach unavailable wie HA).
MELDEWEG_V1 (23.12.2026, Paket 46): an einem Haus ohne MQTT-Broker setzt die App ES_MELDEWEG=tor -- dieselbe Form geht dann an ZUSTAND_URL (das
Schreibtor der App, das sie an Home Assistant weitergibt), die Frist im Kopf X-Schreibtor-Verfall-S. Auch hier nur 127.0.0.1.
Aufruf: python3 -B schatten_rest.py --selbsttest  (ohne Netz ausser 127.0.0.1; letzte Zeile 'SCHATTEN_REST_SELBSTTEST n ok / m FEHL')
"""
import json
import math
import os
import re
import sys

VERSION = 'SCHATTEN_REST_V1'
# unique_id der Discovery -> Rolle des Katalogs (Gruppe eigen): wo die Leser den Sensor fragen
ROLLEN = {'zeitreihe_plan_48h': 'aus.zeitreihe_plan_48h', 'waermefelder_waermeplan_48h': 'aus.waermeplan_48h'}
# HA 2026.12 components/mqtt/entity.py MQTT_ATTRIBUTES_BLOCKED (Werte der Enums) und mqtt/sensor.py MQTT_SENSOR_ATTRIBUTES_BLOCKED
GESPERRT = frozenset(('available', 'device_info', 'entity_category', 'entity_id', 'entity_registry_enabled_default', 'extra_state_attributes',
                      'force_update', 'should_poll', 'state', 'unique_id', 'group_entities', 'assumed_state', 'device_class', 'entity_picture',
                      'friendly_name', 'icon', 'supported_features', 'unit_of_measurement'))
GESPERRT_SENSOR = frozenset(('last_reset', 'state_class'))
# Discovery-Felder, deren Wirkung hier nachgebaut ist (expire_after: nur die Frist in HA, kein Zustand; device: nur der Name zaehlt)
DISCOVERY_FELDER = frozenset(('name', 'unique_id', 'state_topic', 'json_attributes_topic', 'unit_of_measurement', 'state_class', 'value_template',
                              'expire_after', 'device'))
TEMPLATE = re.compile(r'\{\{\s*value_json\.([A-Za-z_][A-Za-z0-9_]*)\s*\}\}')
DISCOVERY = re.compile(r'homeassistant/sensor/[A-Za-z0-9_-]+/[A-Za-z0-9_-]+/config')
LOKAL = ('127.0.0.1', 'localhost', '::1')
PREIS_ALT_S = 9000   # 2,5 h: der Poller schreibt stuendlich; eine verpasste Runde gilt noch, zwei nicht


class SchattenFehler(Exception):
    """eine Nachricht, die hier nicht wie in HA nachgebaut werden kann, oder ein Ziel, das nicht das Tor ist -> nichts abgelegt"""


class CallbackAPIVersion(object):   # wie paho 2.x (die Aufrufer fragen es nicht im Schatten; da, falls doch)
    VERSION1 = 1
    VERSION2 = 2


class _Info(object):
    rc = 0
    mid = 0

    def wait_for_publish(self, timeout=None):
        return True

    def is_published(self):
        return True


def _json_streng(text, was):
    """wie HA (orjson): NaN/Infinity sind kein JSON -> SchattenFehler"""
    def _nein(c):
        raise ValueError('%s ist kein JSON' % c)
    try:
        return json.loads(text, parse_constant=_nein)
    except ValueError as e:
        raise SchattenFehler('%s: kein JSON, das HA annimmt (%s)' % (was, str(e)[:80]))


def eid_von(unique_id, ent=None):
    """unique_id -> entity_id ueber die Rolle des Katalogs. ent: Ersatz fuer basis.anlage.ent (Selbsttest)."""
    rolle = ROLLEN.get(unique_id)
    if rolle is None:
        raise SchattenFehler('unique_id %r hat keine Rolle (ROLLEN)' % (unique_id,))
    if ent is None:
        from basis import anlage as _an
        ent = _an.ent
    try:
        return ent(rolle)
    except Exception as e:   # noqa: BLE001 -- RolleFehlt/KeyError: der Sensor hat hier keinen Leser; laut, nichts abgelegt
        raise SchattenFehler('Rolle %s: %s' % (rolle, str(e)[:100]))


def ha_form(nachrichten, ent=None):
    """[(topic, payload, retain)] in der Reihenfolge des Publizierens -> ([(eid, {'state', 'attributes'})], {'entfernt': n, 'ohne_sensor': n}).
    Wirft SchattenFehler (nichts davon wird abgelegt)."""
    cfg, stand, attr = {}, {}, {}
    info = {'entfernt': 0, 'ohne_sensor': 0, 'verfall': {}}
    for topic, payload, _retain in nachrichten:
        if isinstance(payload, bytes):
            payload = payload.decode('utf-8')
        payload = '' if payload is None else payload
        if not isinstance(payload, str):
            raise SchattenFehler('%s: Nutzlast ist kein Text (%s)' % (topic, type(payload).__name__))
        if topic.startswith('homeassistant/'):
            if not DISCOVERY.fullmatch(topic):
                raise SchattenFehler('%s: Discovery-Form nicht nachgebaut' % topic)
            if payload == '':
                info['entfernt'] += 1
                cfg.pop(topic, None)
                continue
            c = _json_streng(payload, topic)
            if not isinstance(c, dict) or set(c) - DISCOVERY_FELDER:
                raise SchattenFehler('%s: Discovery mit Feldern, die hier nicht nachgebaut sind: %s'
                                     % (topic, sorted(set(c) - DISCOVERY_FELDER) if isinstance(c, dict) else type(c).__name__))
            m = TEMPLATE.fullmatch(c.get('value_template') or '')
            dev = (c.get('device') or {}).get('name') if isinstance(c.get('device'), dict) else None
            if not m or not c.get('state_topic') or not c.get('json_attributes_topic') or not c.get('name') or not dev or not c.get('unique_id'):
                raise SchattenFehler('%s: value_template/state_topic/json_attributes_topic/name/device.name/unique_id nicht in der nachgebauten Form' % topic)
            if c['name'].lower().startswith(dev.lower()):
                raise SchattenFehler('%s: Name beginnt mit dem Geraetenamen (HA kuerzt ihn, nicht nachgebaut)' % topic)
            cfg[topic] = dict(c, _feld=m.group(1), _geraet=dev)
            continue
        treffer = [k for k, c in cfg.items() if topic in (c['state_topic'], c['json_attributes_topic'])]
        if not treffer:
            if payload == '':
                info['ohne_sensor'] += 1
                continue
            raise SchattenFehler('%s: Nachricht ohne Sensor dieses Laufs' % topic)
        for k in treffer:
            c = cfg[k]
            if topic == c['state_topic']:
                v = _json_streng(payload, topic)
                if not isinstance(v, dict) or c['_feld'] not in v:
                    raise SchattenFehler('%s: State ohne Feld %s' % (topic, c['_feld']))
                w = v[c['_feld']]
                if not (type(w) in (int, float) or isinstance(w, str)):
                    raise SchattenFehler('%s: State-Wert %s nicht nachgebaut' % (topic, type(w).__name__))
                s = str(w).strip()   # HA helpers/template _render_json_path: str(_finalize_output(wert)).strip()
                if s == '':
                    raise SchattenFehler('%s: leerer State (HA verwirft ihn, nicht nachgebaut)' % topic)
                stand[k] = s
            if topic == c['json_attributes_topic']:
                a = _json_streng(payload, topic)
                if not isinstance(a, dict):
                    raise SchattenFehler('%s: Attribute sind kein JSON-Objekt (HA verwirft sie)' % topic)
                attr[k] = {x: y for x, y in a.items() if x not in GESPERRT and x not in GESPERRT_SENSOR}
    out = []
    for k, c in cfg.items():
        if k not in stand or k not in attr:
            raise SchattenFehler('%s: %s fehlt in diesem Lauf (HA behielte den alten Teil, nicht nachgebaut)' % (k, 'State' if k not in stand else 'Attribut'))
        at = {}
        if c.get('state_class'):
            at['state_class'] = c['state_class']
        at.update(attr[k])
        if c.get('unit_of_measurement'):
            at['unit_of_measurement'] = c['unit_of_measurement']
        at['friendly_name'] = '%s %s' % (c['_geraet'], c['name'])
        eid = eid_von(c['unique_id'], ent)
        v = c.get('expire_after')
        if v is not None and (type(v) is not int or v < 0):
            raise SchattenFehler('%s: expire_after %r nicht nachgebaut' % (k, v))
        if v:   # HA: 0 = kein Verfall
            info['verfall'][eid] = v
        out.append((eid, {'state': stand[k], 'attributes': at}))
    return out, info


def ueber_tor(umg=None):
    """MELDEWEG_V1: meldet die App ohne MQTT-Broker, also durch das Schreibtor? Nur mit ES_SCHATTEN=1, ES_MELDET=1 und ES_MELDEWEG=tor."""
    u = os.environ if umg is None else umg
    return u.get('ES_SCHATTEN') == '1' and u.get('ES_MELDET') == '1' and u.get('ES_MELDEWEG') == 'tor'


def tor_url(url):
    """-> HASS_URL ohne / am Ende, nur wenn er auf diesen Rechner zeigt (das Tor der App); sonst SchattenFehler."""
    from urllib.parse import urlsplit
    try:   # Nacharbeit B4: auch eine kaputte URL (z. B. 'http://[::1') ist SchattenFehler, nie ein anderer Wurf
        u = urlsplit(url if isinstance(url, str) else '')
        host, schema = u.hostname, u.scheme
        u.port   # ein kaputter Port wirft hier ValueError
    except ValueError:
        host = schema = None
    if schema not in ('http', 'https') or host not in LOKAL:
        raise SchattenFehler('HASS_URL zeigt nicht auf das Tor dieses Rechners (nur 127.0.0.1/localhost) -- nichts abgelegt')
    return url.rstrip('/')


def ablegen(nachrichten, url=None, zugang=None, ent=None, post=None):
    """HA-Form bilden und je Sensor POST /api/states/<eid> an das Tor. -> [(eid, HTTP-Status)]. Wirft SchattenFehler."""
    frei = ueber_tor()   # MELDEWEG_V1
    url = tor_url(os.environ.get('ZUSTAND_URL' if frei else 'HASS_URL', '') if url is None else url)
    zugang = os.environ.get('HASS_TOKEN', '') if zugang is None else zugang
    koerper, info = ha_form(nachrichten, ent)
    if post is None:
        import requests
        post = requests.post
    erg = []
    for eid, k in koerper:
        kopf = {'Authorization': 'Bearer ' + zugang, 'Content-Type': 'application/json'}
        if eid in info['verfall']:
            kopf['X-Schreibtor-Verfall-S' if frei else 'X-Lesetor-Verfall-S'] = str(info['verfall'][eid])
        r = post(url + '/api/states/' + eid, data=json.dumps(k), timeout=10, headers=kopf)
        if r.status_code not in (200, 201):
            raise SchattenFehler('POST %s: HTTP %s' % (eid, r.status_code))
        erg.append((eid, r.status_code))
        print('%s: POST %s -> HTTP %s (state %s, %d Attribute, Verfall %s s; entfernt %d, ohne Sensor %d)'
              % (VERSION, eid, r.status_code, k['state'], len(k['attributes']), info['verfall'].get(eid, '-'), info['entfernt'], info['ohne_sensor']))
    return erg


def preise_aus_ha(arg, zustand, eid, ort, zone, jetzt=None):
    """SCHATTEN_PREIS_V1: -> [(t, EUR/kWh)] wie _hole(arg) in zeitreihe.py (arg mit QUARTER_HOURLY: Viertel, sonst Stunden).
    zustand: der Zustand der Rolle preis.tibber aus HA (None = fehlt); ort/zone: die Zeitfunktionen von zeitreihe.py. Wirft RuntimeError mit Grund."""
    import datetime as dt
    if not isinstance(zustand, dict):
        raise RuntimeError('SCHATTEN_PREIS_V1: %s fehlt in HA' % eid)
    if str(zustand.get('state')) in ('unavailable', 'unknown'):   # Nacharbeit B5: ein toter Sensor ist nie eine Preisquelle
        raise RuntimeError('SCHATTEN_PREIS_V1: %s ist %s' % (eid, zustand.get('state')))
    a = zustand.get('attributes') or {}
    try:
        ab = dt.datetime.fromisoformat(str(a.get('viertel_abruf')))
        if ab.tzinfo is None:
            raise ValueError('ohne Zone')
    except ValueError:
        raise RuntimeError('SCHATTEN_PREIS_V1: %s viertel_abruf unlesbar' % eid)
    jetzt = jetzt or dt.datetime.now(dt.timezone.utc)
    alter = (jetzt - ab).total_seconds()
    if alter > PREIS_ALT_S or alter < -300:
        raise RuntimeError('SCHATTEN_PREIS_V1: %s ist %.0f min alt (Grenze %d)' % (eid, alter / 60.0, PREIS_ALT_S // 60))
    viertel = 'QUARTER_HOURLY' in arg
    schritt = dt.timedelta(minutes=15 if viertel else 60)
    tag0 = ort(ab).date()
    out = []
    for d, k in enumerate(('heute_viertel', 'morgen_viertel') if viertel else ('heute', 'morgen')):
        liste = a.get(k)
        if d == 0 and not (isinstance(liste, list) and liste):
            raise RuntimeError('SCHATTEN_PREIS_V1: %s %s leer (viertel_status %s)' % (eid, k, str(a.get('viertel_status'))[:60]))
        if not isinstance(liste, list):
            continue
        t = dt.datetime.combine(tag0 + dt.timedelta(days=d), dt.time(0), tzinfo=zone).astimezone(dt.timezone.utc)
        for x in liste:
            try:
                ziel = x['t'] if viertel else '%02d:00' % int(x['h'])
                p = round(float(x['ct']) / 100.0, 6)
                if not math.isfinite(p):   # Nacharbeit B5: NaN/Inf ist nie ein Preis
                    raise ValueError('nicht endlich')
            except (KeyError, TypeError, ValueError):
                raise RuntimeError('SCHATTEN_PREIS_V1: %s %s Eintrag unlesbar' % (eid, k))
            for _ in range(200):
                if ort(t).strftime('%H:%M') == ziel:
                    break
                t += schritt
            else:
                raise RuntimeError('SCHATTEN_PREIS_V1: %s %s %s nicht im Raster' % (eid, k, ziel))
            out.append((ort(t), p))
            t += schritt
    heute = ort(jetzt).date()
    out = [(t, p) for t, p in out if t.date() in (heute, heute + dt.timedelta(days=1))]
    if not any(t.date() == heute for t, _p in out):
        raise RuntimeError('SCHATTEN_PREIS_V1: %s ohne Preise fuer heute (Abruf %s)' % (eid, str(a.get('viertel_abruf'))[:16]))
    return out


class Client(object):
    """wie paho.mqtt.client.Client, soweit zeitreihe.py/waermefelder.py ihn rufen -- ohne Netz; disconnect() legt ab."""

    def __init__(self, *a, **k):
        self.nachrichten = []
        self.ergebnis = None
        self.ziel = ('Schreibtor ' + (os.environ.get('ZUSTAND_URL') or '?')) if ueber_tor() else 'Lesetor ' + (os.environ.get('HASS_URL') or '?')   # MELDEWEG_V1

    def username_pw_set(self, *a, **k):
        return None

    def connect(self, *a, **k):
        return 0

    def loop_start(self):
        return 0

    def loop_stop(self, *a, **k):
        return 0

    def publish(self, topic, payload=None, qos=0, retain=False, properties=None):
        self.nachrichten.append((topic, payload, bool(retain)))
        return _Info()

    def disconnect(self, *a, **k):
        self.ergebnis = ablegen(self.nachrichten)
        return 0


# ---------------------------------------------------------------- Selbsttest
def selbsttest():
    n = [0, 0]

    def ck(c, t):
        n[0 if c else 1] += 1
        print('%s %s' % ('ok  ' if c else 'FEHL', t))
        return c

    def wirft(f, *a, **k):
        try:
            f(*a, **k)
        except SchattenFehler as e:
            return str(e)
        return None
    ENT = {'aus.zeitreihe_plan_48h': 'sensor.zr_test', 'aus.waermeplan_48h': 'sensor.wf_test'}.__getitem__
    zr_cfg = {'state_topic': 'zeitreihe/plan_state', 'json_attributes_topic': 'zeitreihe/plan', 'expire_after': 2400,
              'device': {'identifiers': ['zeitreihe'], 'name': 'Zeitreihe (Stunden-Kern)', 'manufacturer': 'LXC107'},
              'name': 'Zeitreihe Plan 48h', 'unique_id': 'zeitreihe_plan_48h', 'unit_of_measurement': 'h', 'value_template': '{{ value_json.netz_stunden }}'}
    wf_cfg = {'name': 'Waermeplan 48h', 'unique_id': 'waermefelder_waermeplan_48h', 'state_topic': 'waermefelder/state',
              'json_attributes_topic': 'waermefelder/attr', 'unit_of_measurement': 'kWh', 'state_class': 'measurement',
              'value_template': '{{ value_json.bedarf_48h_kwh }}', 'expire_after': 2400,
              'device': {'identifiers': ['waermefelder'], 'name': 'Waermefelder (B2.5 Schatten)', 'manufacturer': 'LXC107'}}
    zr_attr = {'wp_rang': [12, 13], 'zeiten': ['2026-12-04T10:00:00+01:00'], 'pv_w': [0.0, 12.5], 'preis': [0.31], 'guete': None,
               'tage': {'2026-12-04': [0.1] * 24}, 'state': 'x', 'icon': 'mdi:x', 'state_class': 'total', 'last_reset': 'x', 'publiziert_um': '2026-12-04T10:01:02+01:00'}
    zr = [('homeassistant/sensor/zeitreihe/verschiebe_budget/config', '', True), ('homeassistant/sensor/zeitreihe/jetzt_frei/config', '', True),
          ('homeassistant/sensor/zeitreihe/netz_48h/config', '', True), ('zeitreihe/state', '', True), ('zeitreihe/attr', '', True),
          ('homeassistant/sensor/zeitreihe/plan_48h/config', json.dumps(zr_cfg), True),
          ('zeitreihe/plan_state', json.dumps({'netz_stunden': 3}), True), ('zeitreihe/plan', json.dumps(zr_attr), True)]
    k, info = ha_form(zr, ENT)
    soll = {'wp_rang': [12, 13], 'zeiten': ['2026-12-04T10:00:00+01:00'], 'pv_w': [0.0, 12.5], 'preis': [0.31], 'guete': None,
            'tage': {'2026-12-04': [0.1] * 24}, 'publiziert_um': '2026-12-04T10:01:02+01:00', 'unit_of_measurement': 'h',
            'friendly_name': 'Zeitreihe (Stunden-Kern) Zeitreihe Plan 48h'}
    ck(k == [('sensor.zr_test', {'state': '3', 'attributes': soll})] and list(k[0][1]['attributes']) == list(soll),
       'zeitreihe: state "3", Attribute ohne die von HA gesperrten (state, icon, state_class, last_reset), dann Einheit und friendly_name, Reihenfolge wie HA')
    ck(info == {'entfernt': 3, 'ohne_sensor': 2, 'verfall': {'sensor.zr_test': 2400}}, 'zeitreihe: drei leere Discovery (entfernt) und zwei leere Topics ohne Sensor gezaehlt, nichts abgelegt: %s' % info)
    wf_attr = {'lauf': '2026-12-04T10:00:00+01:00', 'waermebedarf_kwh': [1.25, 0.5], 'bedarf_48h_kwh': 12.0, 'quelle': 'open-meteo'}
    wf = [('homeassistant/sensor/waermefelder/waermeplan_48h/config', json.dumps(wf_cfg), True),
          ('waermefelder/state', json.dumps({'bedarf_48h_kwh': 12.0}), True), ('waermefelder/attr', json.dumps(wf_attr), True)]
    k, info = ha_form(wf, ENT)
    ck(k == [('sensor.wf_test', {'state': '12.0', 'attributes': dict([('state_class', 'measurement')] + list(wf_attr.items())
                                                                     + [('unit_of_measurement', 'kWh'), ('friendly_name', 'Waermefelder (B2.5 Schatten) Waermeplan 48h')])})]
       and list(k[0][1]['attributes'])[0] == 'state_class' and list(k[0][1]['attributes'])[-2:] == ['unit_of_measurement', 'friendly_name'],
       'waermefelder: state "12.0" (str wie HA, nicht 12), state_class vorn, Einheit und friendly_name hinten')
    ck(ha_form(wf[:1] + [wf[2], wf[1]], ENT)[0] == k, 'Reihenfolge State/Attribut egal (je die letzte Nachricht zaehlt)')
    ck(ha_form(wf + [('waermefelder/state', json.dumps({'bedarf_48h_kwh': 7.5}), True)], ENT)[0][0][1]['state'] == '7.5', 'die letzte State-Nachricht gilt')
    # Gegenproben: alles, was nicht nachgebaut ist, wirft
    ck(wirft(ha_form, [wf[0], wf[1]], ENT) is not None, 'nur State, keine Attribute -> wirft (HA behielte die alten)')
    ck(wirft(ha_form, [wf[0], wf[2]], ENT) is not None, 'nur Attribute, kein State -> wirft')
    ck(wirft(ha_form, [wf[0], ('waermefelder/state', '{"bedarf_48h_kwh": NaN}', True), wf[2]], ENT) is not None, 'NaN im State -> wirft (HA: kein JSON)')
    ck(wirft(ha_form, [wf[0], wf[1], ('waermefelder/attr', '{"a": Infinity}', True)], ENT) is not None, 'Infinity in den Attributen -> wirft')
    ck(wirft(ha_form, [wf[0], wf[1], ('waermefelder/attr', '[1, 2]', True)], ENT) is not None, 'Attribute als Liste -> wirft')
    ck(wirft(ha_form, [('homeassistant/sensor/waermefelder/waermeplan_48h/config', json.dumps(dict(wf_cfg, value_template='{{ value_json.a | round(1) }}')), True)] + wf[1:], ENT) is not None,
       'anderes Template -> wirft')
    ck(wirft(ha_form, [('homeassistant/sensor/waermefelder/waermeplan_48h/config', json.dumps(dict(wf_cfg, icon='mdi:x')), True)] + wf[1:], ENT) is not None,
       'unbekanntes Discovery-Feld (icon) -> wirft')
    ck(wirft(ha_form, [('homeassistant/sensor/waermefelder/waermeplan_48h/config', json.dumps(dict(wf_cfg, unique_id='fremd')), True)] + wf[1:], ENT) is not None,
       'unique_id ohne Rolle -> wirft')
    ck(wirft(ha_form, [('homeassistant/sensor/waermefelder/waermeplan_48h/config', json.dumps(dict(wf_cfg, name='Waermefelder (B2.5 Schatten) Plan')), True)] + wf[1:], ENT)
       is not None, 'Name beginnt mit dem Geraetenamen (HA kuerzt) -> wirft')
    ck(wirft(ha_form, [wf[0], ('waermefelder/state', json.dumps({'x': 1}), True), wf[2]], ENT) is not None, 'State ohne das Feld des Templates -> wirft')
    ck(wirft(ha_form, [wf[0], ('fremd/topic', '{"a": 1}', True)] + wf[1:], ENT) is not None, 'Nachricht ohne Sensor -> wirft')
    ck(wirft(ha_form, wf, {}.__getitem__) is not None, 'Rolle nicht aufloesbar -> wirft')
    ck(wirft(ha_form, [('homeassistant/sensor/waermefelder/waermeplan_48h/config', json.dumps(wf_cfg), True),
                       ('homeassistant/sensor/waermefelder/waermeplan_48h/config', '', True), wf[1], wf[2]], ENT) is not None,
       'Discovery entfernt, danach State -> wirft (kein Sensor)')
    for u in ('http://192.0.2.13:8123', 'http://supervisor/core', 'https://example.org', '', 'ftp://127.0.0.1', 'http://[::1', None, 'http://127.0.0.1:x'):
        ck(wirft(tor_url, u) is not None, 'HASS_URL %r ist nicht das Tor -> wirft' % u)
    ck(tor_url('http://127.0.0.1:8771/') == 'http://127.0.0.1:8771' and tor_url('http://localhost:1') == 'http://localhost:1', 'HASS_URL 127.0.0.1/localhost -> Tor')
    # ablegen ueber einen echten Server auf 127.0.0.1 (der Koerper kommt so an, wie er gebildet ist)
    import http.server
    import threading
    got = []

    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_POST(self):
            got.append((self.path, self.headers.get('Authorization'), self.rfile.read(int(self.headers.get('Content-Length') or 0)),
                        self.headers.get('X-Lesetor-Verfall-S'), self.headers.get('X-Schreibtor-Verfall-S')))
            code = 500 if self.path.endswith('_kaputt') else 200
            self.send_response(code)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(b'{}')
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    alt = {x: os.environ.get(x) for x in ('HASS_URL', 'HASS_TOKEN', 'NO_PROXY', 'no_proxy', 'ZUSTAND_URL', 'ES_SCHATTEN', 'ES_MELDET', 'ES_MELDEWEG')}
    try:
        os.environ.update(HASS_URL='http://127.0.0.1:%d' % srv.server_address[1], HASS_TOKEN='tor', NO_PROXY='127.0.0.1,localhost', no_proxy='127.0.0.1,localhost')
        cl = Client(CallbackAPIVersion.VERSION2)
        cl.username_pw_set('u', 'p')
        cl.connect('192.0.2.13', 1883, 30)
        cl.loop_start()
        for t_, p_, r_ in wf:
            cl.publish(t_, p_, retain=r_)
        cl.loop_stop()
        from basis import anlage as _an
        _ent = _an.ent
        try:
            _an.ent = ENT
            cl.disconnect()
            ck(len(got) == 1 and got[0][0] == '/api/states/sensor.wf_test' and got[0][1] == 'Bearer tor' and json.loads(got[0][2]) == k[0][1]
               and cl.ergebnis == [('sensor.wf_test', 200)], 'Client: kein Netz bis disconnect, dann genau ein POST /api/states/<eid> mit der HA-Form')
            ck(got[0][3] == '2400', 'Verfall: Kopf X-Lesetor-Verfall-S = expire_after der Discovery (%r)' % (got[0][3],))
            wf0 = [('homeassistant/sensor/waermefelder/waermeplan_48h/config', json.dumps(dict(wf_cfg, expire_after=0)), True)] + wf[1:]
            ablegen(wf0)
            wf1 = [('homeassistant/sensor/waermefelder/waermeplan_48h/config', json.dumps({x: y for x, y in wf_cfg.items() if x != 'expire_after'}), True)] + wf[1:]
            ablegen(wf1)
            ck(len(got) == 3 and got[1][3] is None and got[2][3] is None, 'Verfall: expire_after 0 oder ohne -> kein Kopf')
            ck(wirft(ha_form, [('homeassistant/sensor/waermefelder/waermeplan_48h/config', json.dumps(dict(wf_cfg, expire_after='40')), True)] + wf[1:], ENT)
               is not None, 'Verfall: expire_after keine ganze Zahl -> wirft')
            ck(wirft(ablegen, wf, None, None, lambda r_: 'sensor.wf_kaputt') is not None and len(got) == 4, 'HTTP 500 vom Tor -> wirft')
            # MELDEWEG_V1: ohne Broker an ZUSTAND_URL mit dem Kopf des Schreibtors; ohne ES_MELDEWEG=tor oder ohne ES_MELDET bleibt es beim Lesetor
            tor_ = os.environ['HASS_URL']
            os.environ.update(HASS_URL='http://127.0.0.1:9', ZUSTAND_URL=tor_, ES_SCHATTEN='1', ES_MELDET='1', ES_MELDEWEG='tor')
            ablegen(wf)
            ck(len(got) == 5 and got[4][0] == '/api/states/sensor.wf_test' and json.loads(got[4][2]) == k[0][1] and got[4][3] is None and got[4][4] == '2400'
               and Client().ziel == 'Schreibtor ' + tor_, 'MELDEWEG: dieselbe Form an das Schreibtor, Frist im Kopf X-Schreibtor-Verfall-S')
            os.environ['ZUSTAND_URL'] = 'http://192.0.2.13:8123'
            ck(wirft(ablegen, wf) is not None and len(got) == 5, 'MELDEWEG: ZUSTAND_URL auf ein echtes HA -> wirft, nichts gesendet')
            os.environ.pop('ZUSTAND_URL')
            ck(wirft(ablegen, wf) is not None and len(got) == 5, 'MELDEWEG: ohne ZUSTAND_URL -> wirft, nie das Lesetor')
            ck([ueber_tor(dict(ES_SCHATTEN='1', ES_MELDET='1', ES_MELDEWEG='tor', **{}) if x is None else x) for x in (None, {}, {'ES_MELDEWEG': 'tor'}, {'ES_MELDEWEG': 'tor', 'ES_SCHATTEN': '1'},
                {'ES_SCHATTEN': '1', 'ES_MELDET': '1'}, {'ES_SCHATTEN': '1', 'ES_MELDET': '1', 'ES_MELDEWEG': 'mqtt'})] == [True] + [False] * 5, 'MELDEWEG: nur mit allen drei Angaben')
            for x_ in ('ES_SCHATTEN', 'ES_MELDET', 'ES_MELDEWEG'):
                os.environ.pop(x_)
            os.environ['HASS_URL'] = 'http://192.0.2.13:8123'
            ck(wirft(Client().disconnect) is not None and len(got) == 5, 'HASS_URL auf ein echtes HA -> wirft vor jedem Netz (nichts gesendet)')
        finally:
            _an.ent = _ent
    finally:
        for x, v in alt.items():
            if v is None:
                os.environ.pop(x, None)
            else:
                os.environ[x] = v
        srv.shutdown()
    ck('paho' not in sys.modules, 'paho nie importiert')
    preis_selbsttest(ck)
    print('SCHATTEN_REST_SELBSTTEST %d ok / %d FEHL' % tuple(n))
    return 1 if n[1] else 0


def preis_selbsttest(ck):
    """SCHATTEN_PREIS_V1: GraphQL-Antwort (4 Stellen) -> Sensor wie tibber_peak_poll.py (viertel_aus, kurve) -> preise_aus_ha = die Liste von _hole."""
    import datetime as dt
    from zoneinfo import ZoneInfo
    zone = ZoneInfo('Europe/Berlin')

    def ort(t):
        t = t.astimezone(zone)
        return t.replace(tzinfo=dt.timezone(t.utcoffset()))

    def tag(d, schritt, k0):
        a = dt.datetime.combine(d, dt.time(0), tzinfo=zone).astimezone(dt.timezone.utc)
        b = dt.datetime.combine(d + dt.timedelta(days=1), dt.time(0), tzinfo=zone).astimezone(dt.timezone.utc)
        out, k = [], k0
        while a < b:
            out.append({'total': round(0.1873 + 0.0137 * ((k * 7) % 23), 4), 'startsAt': ort(a).isoformat()})
            a += dt.timedelta(minutes=schritt); k += 1
        return out

    def hole(pi):   # wie zeitreihe.py _hole nach der Antwort
        return [(ort(dt.datetime.fromisoformat(s_['startsAt'])), float(s_['total'])) for s_ in (pi.get('today') or []) + (pi.get('tomorrow') or [])]

    def sensor(qv, qh, abruf):   # wie tibber_peak_poll.py: viertel_aus + kurve + viertel_abruf
        heute_l = ort(abruf).date()
        a = {'heute_viertel': [], 'morgen_viertel': [], 'heute': [], 'morgen': []}
        for p in (qv.get('today') or []) + (qv.get('tomorrow') or []):
            st = dt.datetime.fromisoformat(p['startsAt'])
            a['heute_viertel' if ort(st).date() == heute_l else 'morgen_viertel'].append({'t': ort(st).strftime('%H:%M'), 'ct': round(p['total'] * 100.0, 2)})
        for p in (qh.get('today') or []) + (qh.get('tomorrow') or []):
            st = dt.datetime.fromisoformat(p['startsAt'])
            a['heute' if ort(st).date() == heute_l else 'morgen'].append({'h': ort(st).hour, 'ct': round(p['total'] * 100.0, 1)})
        a['viertel_status'] = 'OK'
        a['viertel_abruf'] = ort(abruf).isoformat(timespec='seconds')
        return {'state': '30.0', 'attributes': a}
    Q, E_ = '(resolution: QUARTER_HOURLY)', 'sensor.preis_test'
    for d0, was in ((dt.date(2026, 12, 4), 'Wintertag'), (dt.date(2026, 10, 24), 'morgen 25 h (Zeitumstellung, 02:xx zweimal)'),
                    (dt.date(2026, 3, 28), 'morgen 23 h'), (dt.date(2026, 10, 25), 'heute 25 h')):
        jetzt = dt.datetime.combine(d0, dt.time(14, 20), tzinfo=zone).astimezone(dt.timezone.utc)
        qv = {'today': tag(d0, 15, 0), 'tomorrow': tag(d0 + dt.timedelta(days=1), 15, 5)}
        z = sensor(qv, {}, jetzt - dt.timedelta(minutes=13))
        ck(preise_aus_ha(Q, z, E_, ort, zone, jetzt) == hole(qv), 'Preis %s: Viertel aus dem Sensor = Liste aus GraphQL (%d)' % (was, len(hole(qv))))
    d0 = dt.date(2026, 12, 4)
    j0 = dt.datetime.combine(d0, dt.time(0, 20), tzinfo=zone).astimezone(dt.timezone.utc)
    qv = {'today': tag(d0, 15, 3), 'tomorrow': []}
    z = sensor({'today': tag(d0 - dt.timedelta(days=1), 15, 0), 'tomorrow': qv['today']}, {}, j0 - dt.timedelta(minutes=73))
    ck(preise_aus_ha(Q, z, E_, ort, zone, j0) == hole(qv), 'Preis nach Mitternacht: Abruf von gestern, dessen morgen = heute; gestern faellt weg wie bei Tibber')
    jh = dt.datetime.combine(d0, dt.time(9, 5), tzinfo=zone).astimezone(dt.timezone.utc)
    qh = {'today': tag(d0, 60, 0), 'tomorrow': []}
    zh = sensor({'today': tag(d0, 15, 0)}, {'today': [dict(p, total=round(p['total'], 3)) for p in qh['today']]}, jh)
    ck(preise_aus_ha('', zh, E_, ort, zone, jh) == hole({'today': [dict(p, total=round(p['total'], 3)) for p in qh['today']]}),
       'Preis Stunden (nur nach verworfenen Vierteln): aus heute/morgen auf 0,1 ct')

    def wirft_rt(*a):
        try:
            preise_aus_ha(*a)
        except RuntimeError as e:
            return str(e)
        return None
    jetzt = dt.datetime.combine(d0, dt.time(14, 20), tzinfo=zone).astimezone(dt.timezone.utc)
    z = sensor({'today': tag(d0, 15, 0)}, {}, jetzt - dt.timedelta(minutes=13))
    ck(wirft_rt(Q, None, E_, ort, zone, jetzt) and 'fehlt' in wirft_rt(Q, None, E_, ort, zone, jetzt), 'Preis: Sensor fehlt -> Grund')
    ck('alt' in (wirft_rt(Q, z, E_, ort, zone, jetzt + dt.timedelta(seconds=PREIS_ALT_S)) or ''), 'Preis: Sensor aelter als %d min -> Grund' % (PREIS_ALT_S // 60))
    ck(wirft_rt(Q, z, E_, ort, zone, jetzt + dt.timedelta(seconds=PREIS_ALT_S - 13 * 60 - 60)) is None, 'Preis: knapp unter der Grenze gilt')
    zl = {'attributes': dict(z['attributes'], heute_viertel=[], viertel_status='FEHLER: x')}
    ck('leer' in (wirft_rt(Q, zl, E_, ort, zone, jetzt) or ''), 'Preis: heute_viertel leer (Poller-Fehler) -> Grund')
    zk = {'attributes': dict(z['attributes'], viertel_abruf='gestern')}
    ck('unlesbar' in (wirft_rt(Q, zk, E_, ort, zone, jetzt) or ''), 'Preis: viertel_abruf unlesbar -> Grund')
    for st_ in ('unavailable', 'unknown'):
        ck(st_ in (wirft_rt(Q, dict(z, state=st_), E_, ort, zone, jetzt) or ''), 'Preis: Sensor %s -> Grund (B5)' % st_)
    for ct_ in (float('nan'), float('inf'), 'nan'):
        zn = {'state': '30.0', 'attributes': dict(z['attributes'], heute_viertel=[dict(z['attributes']['heute_viertel'][0], ct=ct_)] + z['attributes']['heute_viertel'][1:])}
        ck('unlesbar' in (wirft_rt(Q, zn, E_, ort, zone, jetzt) or ''), 'Preis: ct %r -> Grund (B5, nie ein Preis)' % (ct_,))
    zr = {'attributes': dict(z['attributes'], heute_viertel=[{'t': '00:07', 'ct': 1.0}])}
    ck('Raster' in (wirft_rt(Q, zr, E_, ort, zone, jetzt) or ''), 'Preis: Zeit ausserhalb des Rasters -> Grund')


if __name__ == '__main__':
    if '--selbsttest' in sys.argv[1:]:
        if os.path.dirname(os.path.abspath(__file__)) not in sys.path:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        sys.exit(selbsttest())
    print('Aufruf: schatten_rest.py --selbsttest')
    sys.exit(2)
