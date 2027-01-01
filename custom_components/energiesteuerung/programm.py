# -*- coding: utf-8 -*-
"""programm.py -- PROGRAMM_FRAGE_V1 (22.12.2026): was ein Hausgeraet mit Fernstart in Home Assistant noch mitbringt, gefunden ueber das Geraet hinter seinem Start-Knopf.

Freigaben (Fernstart am Geraet an, Tuer zu), das Programm und der Schalter, der es aufweckt (Vertrag: basis/anlage.py FS_PROGRAMM_V1). Gesucht wird nur am selben Geraet
derselben Integration, nach der Kennung der Entity (translation_key, device_class), nie nach dem Namen. Welche Nummer ein Programm hat, sagt das Geraet; wie die Integration
es nennt, sagt die Integration. Nur was in beiden steht, kann die App starten."""
from __future__ import annotations

import asyncio
import logging
import sys

from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.translation import async_get_translations

from .basis import anlage as _anlage

LOGGER = logging.getLogger(__name__)

PROGRAMM = True   # Rueckweg: sed -i 's/^PROGRAMM = True/PROGRAMM = False/' programm.py -- dann fragt der Assistent beim Fernstart nur Knopf und Status
FERN_AUS, TUER_AUF = 'Fernstart am Ger\u00e4t ist aus', 'T\u00fcr ist offen'
MARKEN = {   # Integration -> die Teile: (Domain, translation_key oder None, device_class oder None)
    'miele': {'fern': ('binary_sensor', 'mobile_start', None), 'tuer': ('binary_sensor', None, 'door'), 'programm': ('sensor', 'program_id', None),
              'wecken': ('switch', 'power', None), 'schlaf': ['off'], 'dienst': 'miele.set_program', 'liste': ('miele', 'get_programs'), 'nur': 'DISHWASHER'},
    # MARKEN_V1 (START_WEGE_V1, HA-Core der jeweiligen Integration): start = (die Entity, die startet, ihre Option), dienst_start = startet das am Geraet Gewaehlte ohne Knopf (die Entity
    # ist dann der Status), fern_wert = so heisst 'Fernstart erlaubt'. bereit/ruht: nur wo die ueblichen Worte (geraet_flow FS_BEREIT) nicht reichen; was weder bereit noch ruht, laeuft.
    # Home Connect ohne Tuer: 'locked' heisst dort auch zu, und das Oeffnen nimmt den Fernstart ohnehin weg.
    'home_connect': {'fern': ('binary_sensor', 'remote_start', None), 'start': ('sensor', 'operation_state', None), 'dienst_start': 'home_connect.start_selected_program'},
    'smartthings': {'fern': ('binary_sensor', 'remote_control', None), 'tuer': ('binary_sensor', None, 'door'), 'start': ('select', 'operating_state', 'run'),
                    'status': ('dishwasher_machine_state', 'washer_machine_state', 'dryer_machine_state'), 'bereit': ('stop',), 'ruht': ()},
    'lg_thinq': {'fern': ('binary_sensor', 'remote_control_enabled', None), 'tuer': ('binary_sensor', None, 'door'), 'start': ('select', 'operation_mode', 'start'),
                 'status': ('current_state',), 'bereit': ('initial',), 'ruht': ('power_off', 'power_on', 'end', 'sleep', 'error', 'power_fail', 'lock', 'complete', 'done', 'cleaning_is_done', 'standby', 'firmware', 'fota')},
    'electrolux': {'fern': ('sensor', 'remote_control', None), 'fern_wert': 'enabled'},
}
MELDET = {   # GERAET_MELDET_V1 (26.12.2026): Integration -> Feld: translation_key des Sensors, der schon vor dem Start sagt, was gewaehlt ist und wie lange es dauert (HA-Core miele/sensor.py)
    'miele': {'programm': 'program_id', 'restzeit': 'remaining_time', 'temperatur': 'target_temperature', 'schleudern': 'spin_speed', 'trocken': 'drying_step', 'prognose': 'energy_forecast',
              'smartgrid': 'smart_grid', 'start': 'start', 'ende': 'finish'},   # SMARTSTART_V1: wartet es auf das Signal von aussen (binary_sensor), und bis wann
}
DOM_START = ['select', 'sensor'] if hasattr(_anlage, 'FS_START_NAMEN') else []   # MARKEN_V1: Samsung und LG starten ueber eine Auswahl, Bosch und Siemens ueber den Dienst (gewaehlt wird ihr Status)
# nur: set_program schickt allein die Nummer. Temperatur, Schleudern und Trockenstufe, am Geraet eingestellt, gingen verloren (HA-Core miele/services.py) -- bei Waesche ein Schaden.
# Waschmaschine, Trockner und Waschtrockner startet darum nur der Knopf, so wie sie eingestellt sind.
NIE = ('no_program', 'maintenance', 'rinse_salt')   # kein Lauf mit Geschirr oder Waesche: Maschinenpflege, Salz nachspuelen
NORMAL = 'eco'   # EU 2019/2022 und 2019/2023: beim Einschalten steht das Geraet auf eco
WARTE_S = 15


def teile(hass, knopf):
    """-> {'marke', 'geraet', 'fern', 'tuer', 'programm', 'wecken'} (Entities oder None) oder None: der Knopf gehoert zu keiner bekannten Integration."""
    R = er.async_get(hass)
    k = R.async_get(knopf) if PROGRAMM and isinstance(knopf, str) else None
    M = MARKEN.get(k.platform) if k is not None and k.device_id else None
    if M is None:
        return None
    aus = {'marke': k.platform, 'geraet': k.device_id}
    for t in ('fern', 'tuer', 'programm', 'wecken'):
        aus[t] = None
        if t not in M:
            continue
        dom, tk, dc = M[t]
        L = [e.entity_id for e in er.async_entries_for_device(R, k.device_id) if e.platform == k.platform and e.domain == dom and (tk is None or e.translation_key == tk)
             and (dc is None or (e.device_class or e.original_device_class) == dc)]
        aus[t] = L[0] if len(L) == 1 else None   # zwei Tueren: nicht raten
    s = startet(k.platform, k.translation_key, knopf)
    aus['option'], aus['dienst_start'] = (s[1], M.get('dienst_start')) if s else (None, None)
    aus['strom'] = None   # SMART_EIN_V1: der Schalter, mit dem ein Geraet, das nur sein Knopf startet, nach dem Ausgehen anlaeuft
    aus['nur_knopf'] = _andere_art(hass, R, aus, M['nur']) if 'nur' in M else True
    if aus['nur_knopf']:
        aus['strom'], aus['wecken'] = aus['wecken'] if aus['tuer'] and 'smartgrid' in meldet(hass, [knopf]) else None, None
    return aus


def meldet(hass, entities):
    """GERAET_MELDET_V1: {feld: Entity} der Sensoren am selben Geraet, das hinter diesen Entities steht (Status, Tuer); {} ohne bekannte Integration oder wenn es mehrere Geraete sind."""
    R = er.async_get(hass)
    K = [k for k in (R.async_get(e) for e in entities) if k is not None and k.device_id and k.platform in MELDET]
    if len({(k.platform, k.device_id) for k in K}) != 1:
        return {}
    r = {}
    for f, tk in MELDET[K[0].platform].items():
        L = [e.entity_id for e in er.async_entries_for_device(R, K[0].device_id) if e.platform == K[0].platform and e.domain == ('binary_sensor' if f == 'smartgrid' else 'sensor') and e.translation_key == tk]   # abgeschaltete fehlen
        if len(L) == 1:   # zwei gleiche: nicht raten
            r[f] = L[0]
    return r


def smart(hass, sch):
    """SMARTSTART_V1: kennt das Geraet hinter diesem Fernstart SmartStart? Dann nennt die Seite beide Wege, wie sie am Geraet heissen."""
    s = sch if isinstance(sch, dict) else {}
    st = s.get('status') if isinstance(s.get('status'), dict) else {}
    return s.get('art') == 'fernstart' and isinstance(st.get('entity'), str) and 'smartgrid' in meldet(hass, [st['entity']])


def eigene(hass, e):
    """EIGENE_NIE_V1: ist die Entity eine der App selbst (Knopf, Anzeige)? Was diese Integration nur weitergibt, ist keine: die umgerechneten Messwerte (es_norm) und die Zahl
    und die Messwerte des direkt verbundenen Ohmpilot (ohmpilot_ha.py), die Messwerte aus evcc (evcc_ha.py); ebenso sein Schalter "Heizen erlaubt"; "Leistung stellen" bleibt der App."""
    k = er.async_get(hass).async_get(e) if isinstance(e, str) else None
    if k is None or k.platform != 'energiesteuerung' or '.es_norm_' in e:
        return False
    return not (str(k.unique_id).startswith('evcc_direkt_') or str(k.unique_id).startswith('ohmpilot_') and (k.domain in ('number', 'sensor') or k.unique_id == 'ohmpilot_erlaubt'))


def startet(marke, tk, entity, optionen=None):
    """MARKEN_V1: startet diese Auswahl oder dieser Status-Sensor das Geraet (statt eines Knopfs)? -> (Domain, Option oder None) oder None."""
    s = (MARKEN.get(marke) or {}).get('start') if hasattr(_anlage, 'FS_START_NAMEN') else None   # die App kennt Starts ohne Knopf ab diesem Vertrag
    if not s or str(entity).split('.', 1)[0] != s[0] or tk != s[1] or (s[2] and optionen is not None and s[2] not in optionen):
        return None
    return s[0], s[2]


def zustaende(marke, tk, optionen):
    """MARKEN_V1: -> (bereit, laeuft) fuer einen Status, dessen Worte nur diese Marke so meint, sonst None."""
    M = MARKEN.get(marke) or {}
    if tk not in M.get('status', ()) or not isinstance(optionen, list):
        return None
    return [x for x in optionen if x in M['bereit']], [x for x in optionen if x not in M['bereit'] + M['ruht']]


def kennungen(hass):
    return {e.entity_id: e.translation_key for e in er.async_get(hass).entities.values()}


def _listen(marke):
    return getattr(sys.modules.get('homeassistant.components.%s.const' % marke), 'PROGRAM_IDS', None) or {}


def _optionen(hass, R, e):
    """die Programmnamen, die der Sensor nennt; schlaeft das Geraet, aus dem Verzeichnis."""
    O = getattr(hass.states.get(e), 'attributes', {}).get('options')
    return O or (getattr(R.async_get(e), 'capabilities', None) or {}).get('options') or []


def _andere_art(hass, R, t, nur):
    """nennt das Geraet die Programme einer anderen Geraeteart als nur (siehe MARKEN)? None: gerade nicht zu sagen -- dann fragt die App nach keinem Programm, ein eingetragenes bleibt."""
    O = _optionen(hass, R, t['programm']) if t['programm'] else []
    a = next((v for k, v in _listen(t['marke']).items() if getattr(k, 'name', k) == nur), None)
    return None if a is None or not O else sorted(a.keys()) != sorted(O)


def freigaben(t):
    return ([{'entity': t['fern'], 'zustand': MARKEN[t['marke']].get('fern_wert', 'on'), 'text': FERN_AUS}] if t['fern'] else []) + ([{'entity': t['tuer'], 'zustand': 'off', 'text': TUER_AUF}] if t['tuer'] else [])


def ergaenzen(sch, t):
    """schalten eines Fernstart-Geraets mit dem, was sein Geraet mitbringt. Ein Programm von einem anderen Geraet faellt weg. -> neues schalten"""
    sch = dict(sch)
    P = sch.get('programm')
    if P is not None and (t is None or t['nur_knopf'] is True or (P.get('aktion') or {}).get('geraet') != t['geraet']):
        sch.pop('programm', None)
        sch.pop('wecken', None)
    if sch.get('smart_ein') is not None and (t is None or t['strom'] != _ent(sch['smart_ein'])):   # SMART_EIN_V1: gehoert einem anderen Geraet
        sch.pop('smart_ein')
    if t is not None and isinstance(sch.get('status'), dict):
        F = freigaben(t)
        sch['status'] = dict(sch['status'], **({'nur_wenn': F} if F else {}), **({'schlaf': list(MARKEN[t['marke']]['schlaf'])} if t['wecken'] else {}))
        if t['nur_knopf']:
            sch['status'].pop('schlaf', None)
    sch.pop('aktion', None)
    K = [{x: w for x, w in k.items() if x != 'option'} if isinstance(k, dict) else k for k in sch.get('kontakte') or []]
    if t is not None and K and t.get('option'):   # START_WEGE_V1
        K[0]['option'] = t['option']
    if t is not None and K and t.get('dienst_start'):
        sch['aktion'] = {'dienst': t['dienst_start'], 'geraet': t['geraet']}
    if 'kontakte' in sch:
        sch['kontakte'] = K
    return sch


def _ent(x):
    return x.get('entity') if isinstance(x, dict) else None


def ein_moeglich(t):
    """SMART_EIN_V1: stellt der Mensch es auf SmartStart und geht es dann aus, kann die App es einschalten. Gefragt wird das nur, wenn die App es kann (kann: smart_ein)."""
    return bool(t and t['strom'])


def moeglich(t):
    """kann die App hier ein Programm waehlen? Ohne Freigabe am Geraet startet sie nie eines (Vertrag)."""
    return bool(t and t['programm'] and t['fern'] and t['nur_knopf'] is False)


def fehlt(sch, t):
    """PROGRAMM_NACH_V1: koennte die App hier ein Programm starten, aber gefragt wurde noch nie? sch: schalten, t: teile(). Auch fuer die Uebersicht.
    programm: None heisst bewusst ohne ("Ohne Programme weiter") und zaehlt nicht als fehlend."""
    return moeglich(t) and isinstance(sch, dict) and sch.get('art') == 'fernstart' and 'programm' not in sch


async def nummern(hass, t):
    """-> {Name: Nummer} der Programme, die das Geraet nennt und die Integration kennt; {} wenn das Geraet sie gerade nicht nennt."""
    M = MARKEN[t['marke']]
    O = _optionen(hass, er.async_get(hass), t['programm'])
    alle = _listen(t['marke'])
    art = next((a for a in alle.values() if sorted(a.keys()) == sorted(O)), None)   # dieselbe Liste, aus der der Sensor seine Namen nimmt
    if art is None:
        return {}
    try:
        async with asyncio.timeout(WARTE_S):
            r = await hass.services.async_call(*M['liste'], {'device_id': t['geraet']}, blocking=True, return_response=True)
    except Exception as x:   # noqa: BLE001 -- das Geraet schlaeft oder die Cloud antwortet nicht
        LOGGER.info('Programme von %s nicht abrufbar: %s', t['programm'], type(x).__name__)
        return {}
    N = {}
    for p in (r or {}).get('programs') or []:
        z = p.get('program_id') if isinstance(p, dict) else None
        try:
            n = art(z).name if isinstance(z, int) and not isinstance(z, bool) and z > 0 else None
        except (ValueError, AttributeError):
            n = None
        if n in O and n not in NIE:
            N.setdefault(n, z)
    return N


async def namen(hass, marke):
    """-> {Name: wie Home Assistant das Programm nennt}"""
    vor = 'component.%s.entity.sensor.program_id.state.' % marke
    T = await async_get_translations(hass, hass.config.language, 'entity', [marke])
    return {k[len(vor):]: v for k, v in T.items() if k.startswith(vor)}


def name(N, p):
    return N.get(p) or str(p).replace('_', ' ')


def satz(sch):
    """ein Satz zum Block oder ''."""
    P, W = sch.get('programm') or {}, [b.get('text') for b in ((sch.get('status') or {}).get('nur_wenn') or [])]
    L = ['Es l\u00e4uft das Programm, das du am Ger\u00e4t w\u00e4hlst.'] if P else []
    if _ent(sch.get('smart_ein')):
        L.append('Geht es nach dem Einstellen von SmartStart aus, schaltet die App es zum Start wieder ein.')
    if P and sch.get('wecken'):
        L.append('Hat sich das Ger\u00e4t ausgeschaltet, schaltet die App es zum Start wieder ein.')
    if W:
        L.append('Gestartet wird nur, wenn ' + ' und '.join({FERN_AUS: 'der Fernstart am Ger\u00e4t an ist', TUER_AUF: 'die T\u00fcr zu ist'}.get(w, str(w)) for w in W) + '.')
    return ' '.join(L)
