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


def __getattr__(name):   # PRUEFTEIL_V1: der Selbsttest liegt in basis/pruef/schatten_rest_teil.py und kommt erst, wenn jemand ihn braucht
    if name not in ('selbsttest',):
        raise AttributeError(name)
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'basis', 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'schatten_rest', name)


if __name__ == '__main__':
    if '--selbsttest' in sys.argv[1:]:
        if os.path.dirname(os.path.abspath(__file__)) not in sys.path:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        sys.exit(__getattr__('selbsttest')())
    print('Aufruf: schatten_rest.py --selbsttest')
    sys.exit(2)
