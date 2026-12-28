# -*- coding: ascii -*-
"""vorhaben.py -- VORHABEN_V1 (28.12.2026, Betreiber: "Ja, fuer jedes Haus"): "Grosser Verbrauch geplant" und "Kein Holz bis" fuer jedes Haus.

Eingetragen wird auf der Seite (vorhaben.js), hier steht es in einer eigenen Datei, und die App liest es an zwei Sensoren in Home Assistant:
sensor.energiesteuerung_grosser_verbrauch  Zustand = Zahl der Eintraege, Attribute eintraege und vergangen: [{ab, bis, kw}] in Sekunden. vergangen (bis BEHALTEN_TAGE)
                                           ist fuer das Lernen: was angesagt war, gilt nicht als Gewohnheit; ein frueher geloeschter Eintrag endet mit dem Loeschen.
sensor.energiesteuerung_kein_holz_bis      Zustand = Zeitpunkt, Attribut timestamp wie bei einem Helfer. Gibt es input_datetime.holz_aus_bis, bedient die Karte ihn, und
                                           hier entsteht nichts: es gilt immer nur eine Zeit, der Helfer geht vor (wie in der App).
Ein Sensor entsteht erst mit dem ersten Eintrag -- wer es nicht braucht, hat nichts davon. Gestellt wird hier nichts. Rueckweg: AN = False."""
from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .gesicht import ANZEIGE_DATEI, anzeige_lesen
from .urlaub import minute, ortszeit

AN = True
DOMAIN = 'energiesteuerung'
DATEN = DOMAIN + '_vorhaben'
LAST, HOLZ = 'grosser_verbrauch', 'kein_holz_bis'
EIGEN = {k: 'sensor.energiesteuerung_' + k for k in (LAST, HOLZ)}   # die App liest diese Namen (Katalog regler.grosser_verbrauch eid, regler.holz_aus_bis eid_app)
NAMEN = {LAST: 'Gro\u00dfer Verbrauch geplant', HOLZ: 'Kein Holz bis'}
HELFER_HOLZ = 'input_datetime.holz_aus_bis'
HOLZ_MAX_TAGE = 31      # HOLZ_AUS_MAX_TAGE im Verteiler
LAST_MAX_H = 72         # HL_MAX_H im Verteiler
LAST_MAX_KW = 22.0      # VORHABEN_KW_MAX im Verteiler
LAST_MAX_N = 6          # VORHABEN_N im Verteiler
LAST_MAX_TAGE = 365
BEHALTEN_TAGE = 15
TAKT = timedelta(minutes=5)
LOGGER = logging.getLogger(__package__)
T_ZEIT = 'Bitte Beginn und Ende eintragen.'
T_ENDE = 'Das Ende liegt in der Vergangenheit.'
T_FOLGE = 'Der Beginn muss vor dem Ende liegen.'
T_LANG = 'H\u00f6chstens %d Stunden am St\u00fcck.' % LAST_MAX_H
T_WEIT = 'Das liegt mehr als ein Jahr voraus.'
T_KW = 'Bitte eine Leistung zwischen 0,1 und %d kW eintragen.' % LAST_MAX_KW
T_VOLL = 'Es sind schon %d Eintr\u00e4ge da. Bitte erst einen l\u00f6schen.' % LAST_MAX_N
T_DOPPELT = 'Diesen Eintrag gibt es schon.'
T_HOLZ_ENDE = 'Die Zeit liegt in der Vergangenheit.'
T_HOLZ_LANG = 'H\u00f6chstens %d Tage im Voraus.' % HOLZ_MAX_TAGE
T_HOLZ_ZEIT = 'Bitte Tag und Uhrzeit eintragen.'
T_NEU = 'Nicht gespeichert, die Integration ist nicht geladen. Bitte Home Assistant neu starten.'


def _zahl(x: Any) -> float | None:
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) and x == x and abs(x) != float('inf') else None


def eintrag_lesen(x: Any) -> dict[str, float] | None:
    """ein Eintrag aus der Datei -> {ab, bis, kw} oder None. Rein."""
    if not isinstance(x, dict):
        return None
    d = {k: _zahl(x.get(k)) for k in ('ab', 'bis', 'kw')}
    return d if None not in d.values() and d['ab'] < d['bis'] and 0 < d['kw'] <= LAST_MAX_KW else None


def last_pruefen(ab: float | None, bis: float | None, kw: float | None, jetzt: float, da: list[dict[str, float]]) -> str | None:
    """-> warum dieser Eintrag nicht geht, sonst None. Rein."""
    if ab is None or bis is None:
        return T_ZEIT
    if bis <= jetzt:
        return T_ENDE
    if ab >= bis:
        return T_FOLGE
    if bis - ab > LAST_MAX_H * 3600:
        return T_LANG
    if ab > jetzt + LAST_MAX_TAGE * 86400:
        return T_WEIT
    if kw is None or not 0.1 <= kw <= LAST_MAX_KW:
        return T_KW
    if any(x == {'ab': ab, 'bis': bis, 'kw': kw} for x in da):
        return T_DOPPELT
    return T_VOLL if len(da) >= LAST_MAX_N else None


def aufteilen(L: list[dict[str, float]], jetzt: float) -> tuple[list[dict[str, float]], list[dict[str, float]]]:
    """-> (gilt noch, vergangen und noch zu merken), nach Beginn. Rein."""
    L = sorted(L, key=lambda x: (x['ab'], x['bis'], x['kw']))
    return [x for x in L if x['bis'] > jetzt], [x for x in L if jetzt - BEHALTEN_TAGE * 86400 < x['bis'] <= jetzt]


def _jetzt() -> float:
    return dt_util.utcnow().timestamp()


def helfer_da(hass) -> bool:
    x, z = er.async_get(hass).async_get(HELFER_HOLZ), hass.states.get(HELFER_HOLZ)
    if x is None:
        return z is not None
    if hass.is_running and (z is None or z.attributes.get('restored')):   # nur noch der Eintrag eines geloeschten Helfers
        return False
    return x.disabled_by is None


class Vorhaben:
    """die Eintraege, sofort gespeichert, und die Sensoren dazu"""

    def __init__(self, hass) -> None:
        self.hass = hass
        self.store = Store(hass, 1, DOMAIN + '.vorhaben')
        self.last: list[dict[str, float]] = []
        self.holz: float | None = None
        self.dazu: Any = None   # async_add_entities der Sensor-Plattform
        self.da: dict[str, VorhabenSensor] = {}

    async def laden(self) -> None:
        d = await self.store.async_load()
        d = d if isinstance(d, dict) else {}
        L = d.get('last')
        self.last = [x for x in map(eintrag_lesen, L if isinstance(L, list) else []) if x is not None]
        self.holz = _zahl(d.get('holz'))

    async def speichern(self) -> None:
        g, v = aufteilen(self.last, _jetzt())
        self.last = v + g
        await self.store.async_save({'last': self.last, 'holz': self.holz})
        self.zeigen()

    def zeigen(self) -> None:
        """Sensoren anlegen, die gebraucht werden, und alle auf den Stand bringen"""
        reg = er.async_get(self.hass)
        neu = []
        for k, hat in ((LAST, bool(self.last)), (HOLZ, self.holz is not None and not helfer_da(self.hass))):
            if k in self.da:
                if self.hass.states.get(self.da[k].entity_id) is not None:
                    self.da[k].async_write_ha_state()
            elif self.dazu is not None and (hat or reg.async_get_entity_id('sensor', DOMAIN, k)):
                ist = reg.async_get_entity_id('sensor', DOMAIN, k)
                if ist and ist != EIGEN[k]:   # umbenannt faende die App ihn nicht mehr
                    if reg.async_get(EIGEN[k]) is None and self.hass.states.get(EIGEN[k]) is None:
                        LOGGER.warning('Vorhaben: %s heisst wieder %s -- die App liest diesen Namen', ist, EIGEN[k])
                        reg.async_update_entity(ist, new_entity_id=EIGEN[k])
                    else:
                        LOGGER.error('Vorhaben: %s ist belegt, die App findet %s nicht', EIGEN[k], ist)
                self.da[k] = VorhabenSensor(self, k)
                neu.append(self.da[k])
        if neu:
            self.dazu(neu)

    def fehlt(self, k: str) -> str | None:
        """-> Satz, wenn die App den Sensor nicht unter seinem Namen findet"""
        s = self.hass.states.get(EIGEN[k])
        return None if s is not None else '\u201e%s\u201c ist in Home Assistant umbenannt oder deaktiviert. Bitte die Integration neu laden.' % NAMEN[k]


class VorhabenSensor(SensorEntity):
    _attr_has_entity_name = False
    _attr_should_poll = False

    def __init__(self, v: Vorhaben, k: str) -> None:
        self.v, self.k = v, k
        self._attr_unique_id = k
        self._attr_name = NAMEN[k]
        self._attr_icon = 'mdi:lightning-bolt-circle' if k == LAST else 'mdi:campfire'
        self._attr_device_class = SensorDeviceClass.TIMESTAMP if k == HOLZ else None
        self.entity_id = EIGEN[k]

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(async_track_time_interval(self.hass, self._takt, TAKT))   # Vergangenes wechselt die Seite

    async def _takt(self, _t: datetime) -> None:
        self.async_write_ha_state()

    @property
    def native_value(self) -> int | datetime | None:
        if self.k == LAST:
            return len(aufteilen(self.v.last, _jetzt())[0])
        return None if self.v.holz is None else dt_util.utc_from_timestamp(self.v.holz)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        if self.k == LAST:
            g, v = aufteilen(self.v.last, _jetzt())
            return {'eintraege': g, 'vergangen': v}
        return {} if self.v.holz is None else {'timestamp': self.v.holz}


async def vorbereiten(hass) -> None:
    """vor dem Gesicht: es laedt die Sensor-Plattform. Ein Fehler hier kostet nie die Integration"""
    if not AN:
        return
    hass.data.pop(DATEN, None)
    _ws_anmelden(hass)
    v = Vorhaben(hass)
    await v.laden()
    hass.data[DATEN] = v


def anlegen(hass, async_add_entities) -> None:
    """aus sensor.py"""
    v = hass.data.get(DATEN)
    if v is not None:
        v.dazu = async_add_entities
        v.zeigen()


def entladen(hass) -> None:
    hass.data.pop(DATEN, None)


async def entfernen(hass) -> None:
    await Store(hass, 1, DOMAIN + '.vorhaben').async_remove()


def _holz_im_haus(pfad: str) -> bool:
    d = anzeige_lesen(pfad)
    return bool(d.get('ok')) and any(isinstance(x, dict) and x.get('platz') == 'holzkessel' for x in d['anzeige']['dinge'])


async def holz_da(hass) -> bool:
    """steht ein Holzkessel in der Einrichtung (oder gibt es den Helfer dazu)?"""
    return helfer_da(hass) or await hass.async_add_executor_job(_holz_im_haus, hass.config.path(*ANZEIGE_DATEI))


async def auskunft(hass) -> dict[str, Any]:
    """fuer die Karten: Zeiten in Ortszeit von Home Assistant als 'JJJJ-MM-TTTHH:MM'"""
    v = hass.data.get(DATEN)
    if v is None:
        return {'ok': False}
    jetzt = _jetzt()
    g = aufteilen(v.last, jetzt)[0]
    h = helfer_da(hass)
    s = hass.states.get(HELFER_HOLZ) if h else None
    bis = (_zahl(s.attributes.get('timestamp')) if s is not None else None) if h else v.holz
    da = bis is not None and bis > jetzt
    holz = da or await holz_da(hass)
    return {'ok': True, 'jetzt': ortszeit(jetzt),
            'last': {'eintraege': [dict(x, ab=ortszeit(x['ab']), bis=ortszeit(x['bis']), laeuft=x['ab'] <= jetzt) for x in g], 'grund': v.fehlt(LAST) if g else None,
                     'max_kw': LAST_MAX_KW, 'max_h': LAST_MAX_H, 'max_n': LAST_MAX_N},
            'holz': {'da': da, 'bis': ortszeit(bis) if da else None, 'grund': v.fehlt(HOLZ) if da and not h else None, 'max_tage': HOLZ_MAX_TAGE} if holz else None}


async def last_dazu(hass, ab: str | None, bis: str | None, kw: float | None) -> dict[str, Any]:
    v = hass.data.get(DATEN)
    if v is None:
        return {'ok': False, 'grund': T_NEU}
    a, b, w, jetzt = minute(ab), minute(bis), _zahl(kw), _jetzt()
    w = None if w is None else round(w, 2)
    grund = last_pruefen(a, b, w, jetzt, aufteilen(v.last, jetzt)[0])
    if grund:
        return {'ok': False, 'grund': grund}
    v.last.append({'ab': a, 'bis': b, 'kw': w})
    await v.speichern()
    return {'ok': True}


async def last_weg(hass, ab: str | None, bis: str | None, kw: float | None) -> dict[str, Any]:
    """was noch nicht begonnen hat, faellt weg; was laeuft, endet jetzt (das Lernen kennt es weiter)"""
    v = hass.data.get(DATEN)
    if v is None:
        return {'ok': False, 'grund': T_NEU}
    jetzt = _jetzt()
    x = next((x for x in aufteilen(v.last, jetzt)[0] if (ortszeit(x['ab']), ortszeit(x['bis']), x['kw']) == (ab, bis, _zahl(kw))), None)
    if x is not None:
        v.last.remove(x)
        if x['ab'] < jetzt:
            v.last.append(dict(x, bis=jetzt))
        await v.speichern()
    return {'ok': True}


async def holz_setzen(hass, bis: str | None) -> dict[str, Any]:
    """von der Karte: eine Zeit oder None = es darf wieder Holz geben"""
    v = hass.data.get(DATEN)
    if v is None:
        return {'ok': False, 'grund': T_NEU}
    jetzt, b = _jetzt(), minute(bis)
    if bis:
        grund = T_HOLZ_ZEIT if b is None else T_HOLZ_ENDE if b <= jetzt else T_HOLZ_LANG if b > jetzt + HOLZ_MAX_TAGE * 86400 else None
        if grund:
            return {'ok': False, 'grund': grund}
    if helfer_da(hass):   # ein Helfer kennt kein "leer": vorbei heisst keine Pause
        try:
            await hass.services.async_call('input_datetime', 'set_datetime', {'entity_id': HELFER_HOLZ, 'timestamp': jetzt - 60 if b is None else b}, blocking=True)
        except (HomeAssistantError, vol.Invalid) as x:
            LOGGER.error('Vorhaben: %s: %s', type(x).__name__, x)
            return {'ok': False, 'grund': 'Home Assistant hat die Zeit nicht angenommen.'}
        return {'ok': True}
    v.holz = b
    await v.speichern()
    return {'ok': True}


def _ws_anmelden(hass) -> None:
    if hass.data.get(DATEN + '_ws'):
        return
    hass.data[DATEN + '_ws'] = True
    T = vol.Any(None, str)

    @websocket_api.websocket_command({vol.Required('type'): DOMAIN + '/vorhaben'})
    @websocket_api.async_response
    async def ws_vorhaben(hass, connection, msg) -> None:   # lesend, ohne Admin
        connection.send_result(msg['id'], await auskunft(hass))

    # wie beim Urlaub: jeder angemeldete Nutzer, gestellt wird nichts
    @websocket_api.websocket_command({vol.Required('type'): DOMAIN + '/verbrauch_setzen', vol.Required('ab'): T, vol.Required('bis'): T,
                                      vol.Required('kw'): vol.Any(None, int, float), vol.Optional('weg', default=False): bool})
    @websocket_api.async_response
    async def ws_verbrauch(hass, connection, msg) -> None:
        connection.send_result(msg['id'], await (last_weg if msg['weg'] else last_dazu)(hass, msg['ab'], msg['bis'], msg['kw']))

    @websocket_api.websocket_command({vol.Required('type'): DOMAIN + '/holz_setzen', vol.Required('bis'): T})
    @websocket_api.async_response
    async def ws_holz(hass, connection, msg) -> None:
        connection.send_result(msg['id'], await holz_setzen(hass, msg['bis']))

    for w in (ws_vorhaben, ws_verbrauch, ws_holz):
        websocket_api.async_register_command(hass, w)
