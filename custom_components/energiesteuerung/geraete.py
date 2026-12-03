# -*- coding: ascii -*-
"""geraete.py -- der Geraete-Auszug fuer die Einrichtung in Home Assistant. ERZEUGT beim Bau (bau_n1.py) aus werkzeug/geraete_auszug.py:
VERSION, DOM, auszug(), pruefe() -- am Syntaxbaum gleich dem Original (Gate). Eingang: die Registry-Listen, die config_flow.py aus hass bildet."""
import time

VERSION = 'GERAETE_AUSZUG_V1'
DOM = ('sensor', 'binary_sensor', 'switch', 'number', 'input_number', 'input_boolean', 'input_select', 'select', 'input_datetime', 'climate',
       'water_heater', 'weather', 'sun', 'light', 'fan', 'button')


def auszug(er, dr, zustaende, um=None):
    """Registry-Listen + Zustaende ({entity_id: {state, attributes}}) -> Auszug (Kopf der Datei). Rein, ohne I/O."""
    text = lambda x: x if isinstance(x, str) and x else None

    def name(eid):
        s = zustaende.get(eid)
        a = s.get('attributes') if isinstance(s, dict) else None
        return text(a.get('friendly_name')) if isinstance(a, dict) else None
    ent, still = {}, {}
    for e in er:
        if not isinstance(e, dict) or not isinstance(e.get('entity_id'), str):
            continue
        eid = e['entity_id']
        if eid.split('.', 1)[0] not in DOM:
            continue
        if eid not in zustaende:   # deaktiviert oder nie geladen: kein Kandidat, nur gezaehlt
            g = text(e.get('device_id'))
            still[g] = still.get(g, 0) + 1
            continue
        ent[eid] = {'geraet': text(e.get('device_id')), 'integration': text(e.get('platform')), 'name': name(eid) or text(e.get('name')) or text(e.get('original_name')),
                    'versteckt': e.get('hidden_by') is not None, 'art': text(e.get('entity_category')), 'registry': True}
    for eid in zustaende:
        if isinstance(eid, str) and eid.split('.', 1)[0] in DOM and eid not in ent:
            ent[eid] = {'geraet': None, 'integration': None, 'name': name(eid), 'versteckt': False, 'art': None, 'registry': False}
    D = {d['id']: d for d in dr if isinstance(d, dict) and isinstance(d.get('id'), str)}
    ger = {}
    for i in sorted({v['geraet'] for v in ent.values() if v['geraet']}):
        while i and i not in ger:   # das Geraet und die Kette der Geraete, ueber die es haengt (ein Kreis endet am ersten bekannten)
            d = D.get(i) or {}
            ger[i] = {'name': text(d.get('name_by_user')) or text(d.get('name')), 'hersteller': text(d.get('manufacturer')), 'modell': text(d.get('model')),
                      'ueber': text(d.get('via_device_id')), 'deaktiviert': d.get('disabled_by') is not None, 'dienst': d.get('entry_type') == 'service', 'registry': i in D,
                      'ohne_zustand': still.get(i, 0)}
            i = ger[i]['ueber']
    return {'version': VERSION, 'um': um or time.strftime('%Y-%m-%d %H:%M:%S'), 'weg': 'websocket', 'entities': ent, 'geraete': ger}


def pruefe(d):
    """-> Liste der Fehler in der Form eines Auszugs (leer = gut)."""
    if not isinstance(d, dict) or not isinstance(d.get('entities'), dict) or not isinstance(d.get('geraete'), dict):
        return ['kein Auszug: entities/geraete fehlen']
    f = []
    if not d['entities']:
        f.append('keine einzige Entity')
    if not d['geraete']:   # ohne ein einziges Geraet laegen alle Entities in einem Fach -- die Messung saehe dann perfekt aus (Zweitpruefer e1011r)
        f.append('kein einziges Geraet')
    for e, v in d['entities'].items():
        if not isinstance(v, dict) or not (v.get('geraet') is None or isinstance(v.get('geraet'), str)) or not (v.get('integration') is None or isinstance(v.get('integration'), str)):
            f.append('Entity %s: geraet/integration kein Text' % e)
        elif v.get('geraet') and v['geraet'] not in d['geraete']:
            f.append('Entity %s: Geraet %s fehlt unter geraete' % (e, v['geraet']))
    for g, v in d['geraete'].items():
        if not isinstance(v, dict):
            f.append('Geraet %s: kein Objekt' % g)
    return f[:5]
