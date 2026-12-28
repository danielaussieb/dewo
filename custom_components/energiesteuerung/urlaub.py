# -*- coding: ascii -*-
"""urlaub.py -- URLAUB_ALLE_V1 (23.12.2026, Paket 48, Entscheidung E310): "Urlaub ab" und "Urlaub bis" fuer jedes Haus.

Die zwei Zeiten liegen als datetime.energiesteuerung_urlaub_ab und _bis in Home Assistant; die App liest sie dort (Katalog-Feld eid_app, Attribut timestamp).
Gibt es die Helfer input_datetime.urlaub_ab/_bis (Referenzstandort), entsteht hier nichts, und die Karte "Urlaub" auf der Seite bedient die Helfer: es gilt immer
nur ein Paar, wie in der App (der Helfer geht vor). Gestellt wird hier nichts -- was der Urlaub bewirkt, entscheidet der Plan der App.
Die Zeiten stehen sofort in einer eigenen Datei (Home Assistant sichert Zustaende nur alle 15 Minuten). Rueckweg: AN = False, dann fehlen Felder und Karte."""
from __future__ import annotations

import logging
from datetime import datetime
from typing import Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.components.datetime import DateTimeEntity
from homeassistant.const import Platform
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

AN = True
DOMAIN = 'energiesteuerung'
DATEN = DOMAIN + '_urlaub'
FELDER = ('ab', 'bis')
NAMEN = {'ab': 'Urlaub ab', 'bis': 'Urlaub bis'}
HELFER = {k: 'input_datetime.urlaub_' + k for k in FELDER}
EIGEN = {k: 'datetime.energiesteuerung_urlaub_' + k for k in FELDER}
PLATTFORMEN = [Platform.DATETIME]
MAX_TAGE = 31   # laenger rechnet die App nicht (URLAUB_MAX_TAGE im Verteiler)
LOGGER = logging.getLogger(__package__)
T_ENDE = 'Die R\u00fcckkehr liegt in der Vergangenheit.'
T_FOLGE = 'Die Abreise muss vor der R\u00fcckkehr liegen.'
T_LANG = 'Der Urlaub darf h\u00f6chstens %d Tage dauern.' % MAX_TAGE
T_BEIDE = 'Bitte beide Zeiten eintragen.'
T_BIS = '\u201eUrlaub bis\u201c fehlt.'
T_FELD = '%s ist in Home Assistant umbenannt oder deaktiviert. Bitte die Integration neu laden.'


def pruefen(ab: float | None, bis: float | None, jetzt: float) -> str | None:
    """-> warum diese zwei Zeiten zusammen nicht gehen, sonst None. Beide leer = kein Urlaub. Rein."""
    if ab is None and bis is None:
        return None
    if ab is None or bis is None:
        return T_BEIDE
    if bis <= jetzt:
        return T_ENDE
    if ab >= bis:
        return T_FOLGE
    return T_LANG if bis - ab > MAX_TAGE * 86400 else None


def helfer_da(hass) -> bool:
    """beide Helfer: im Verzeichnis (steht schon vor ihrem Zustand fest) oder als Zustand"""
    reg = er.async_get(hass)
    return all((x.disabled_by is None if (x := reg.async_get(e)) is not None else hass.states.get(e) is not None) for e in HELFER.values())


class Zeiten:
    """die zwei eigenen Zeiten, sofort gespeichert"""

    def __init__(self, hass) -> None:
        self.store = Store(hass, 1, DOMAIN + '.urlaub')
        self.werte: dict[str, float | None] = dict.fromkeys(FELDER)
        self.hoerer: set = set()

    async def laden(self) -> None:
        d = await self.store.async_load()
        for k in FELDER:
            w = d.get(k) if isinstance(d, dict) else None
            self.werte[k] = float(w) if isinstance(w, (int, float)) and not isinstance(w, bool) else None

    async def setzen(self, **neu: float | None) -> None:
        self.werte.update(neu)
        await self.store.async_save(dict(self.werte))
        for h in list(self.hoerer):
            h()


def _minute(t: datetime) -> float:
    return dt_util.as_utc(t).replace(second=0, microsecond=0).timestamp()


def ortszeit(t: float | None) -> str | None:
    """Sekunden -> 'JJJJ-MM-TTTHH:MM' in der Zeitzone von Home Assistant (nicht der des Browsers)"""
    return None if t is None or t <= 0 else dt_util.as_local(dt_util.utc_from_timestamp(t)).strftime('%Y-%m-%dT%H:%M')


def minute(t: str | None) -> float | None:
    """was die Karte schickt, auf die Minute -> Sekunden; None, wenn leer oder kein Kalendertag"""
    try:
        d = dt_util.parse_datetime(t) if t else None
    except ValueError:
        d = None
    return None if d is None else _minute(d if d.tzinfo else d.replace(tzinfo=dt_util.get_default_time_zone()))


class UrlaubZeit(DateTimeEntity):
    """eine der zwei Zeiten; das Attribut timestamp wie bei einem Helfer mit Datum und Uhrzeit"""

    _attr_has_entity_name = False
    _attr_should_poll = False

    def __init__(self, z: Zeiten, k: str) -> None:
        self.z, self.k = z, k
        self._attr_unique_id = 'urlaub_' + k
        self._attr_name = NAMEN[k]
        self._attr_icon = 'mdi:bag-suitcase' if k == 'ab' else 'mdi:home-import-outline'
        self.entity_id = EIGEN[k]

    async def async_added_to_hass(self) -> None:
        self.z.hoerer.add(self.async_write_ha_state)

    async def async_will_remove_from_hass(self) -> None:
        self.z.hoerer.discard(self.async_write_ha_state)

    @property
    def native_value(self) -> datetime | None:
        w = self.z.werte[self.k]
        return None if w is None else dt_util.utc_from_timestamp(w)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        w = self.z.werte[self.k]
        return {} if w is None else {'timestamp': w}

    async def async_set_value(self, value: datetime) -> None:
        await self.z.setzen(**{self.k: _minute(value)})


def entities(hass) -> list[UrlaubZeit]:
    z = hass.data.get(DATEN)
    return [] if z is None else [UrlaubZeit(z, k) for k in FELDER]


async def starten(hass, entry) -> None:
    """nach dem Gesicht; ein Fehler hier kostet nie die Integration"""
    if not AN:
        return
    hass.data.pop(DATEN, None)
    _ws_anmelden(hass)
    if helfer_da(hass) or entry.entry_id not in hass.data.get(DOMAIN, {}):
        return
    reg = er.async_get(hass)
    for k in FELDER:   # umbenannt faende die App sie nicht mehr
        ist = reg.async_get_entity_id('datetime', DOMAIN, 'urlaub_' + k)
        if ist and ist != EIGEN[k]:
            if reg.async_get(EIGEN[k]) is None and hass.states.get(EIGEN[k]) is None:
                LOGGER.warning('Urlaub: %s heisst wieder %s -- die App liest diesen Namen', ist, EIGEN[k])
                reg.async_update_entity(ist, new_entity_id=EIGEN[k])
            else:
                LOGGER.error('Urlaub: %s ist belegt, die App findet %s nicht', EIGEN[k], ist)
    z = Zeiten(hass)
    await z.laden()
    hass.data[DATEN] = z
    await hass.config_entries.async_forward_entry_setups(entry, PLATTFORMEN)


async def entladen(hass, entry) -> bool:
    if hass.data.get(DATEN) is None:
        return True
    ok = await hass.config_entries.async_unload_platforms(entry, PLATTFORMEN)
    if ok:
        hass.data.pop(DATEN, None)
    return ok


async def entfernen(hass) -> None:
    await Store(hass, 1, DOMAIN + '.urlaub').async_remove()


def _lesen(hass) -> dict[str, float | None] | None:
    """-> {'ab', 'bis'} in Sekunden aus dem Paar, das gilt; None, wenn es keins gibt"""
    if helfer_da(hass):
        out: dict[str, float | None] = {}
        for k in FELDER:
            s = hass.states.get(HELFER[k])
            w = s.attributes.get('timestamp') if s is not None else None
            out[k] = float(w) if isinstance(w, (int, float)) else None
        return out
    z = hass.data.get(DATEN)
    return None if z is None else dict(z.werte)


def auskunft(hass) -> dict[str, Any]:
    """fuer die Karte: Ortszeit von Home Assistant als 'JJJJ-MM-TTTHH:MM' (nicht die Zeitzone des Browsers); ein vergangener Urlaub zaehlt als keiner"""
    w = _lesen(hass)
    if w is None:
        return {'ok': False}
    jetzt = dt_util.utcnow().timestamp()
    da = w['bis'] is not None and w['bis'] > jetzt
    offen = w['ab'] is not None and w['ab'] > jetzt and not da   # nur der Beginn ist eingetragen (ueber das Feld selbst)
    f = ortszeit
    fehlt = [NAMEN[k] for k in FELDER if not helfer_da(hass) and hass.states.get(EIGEN[k]) is None]
    grund = T_FELD % ' und '.join(fehlt) if fehlt else T_BIS if offen else pruefen(w['ab'], w['bis'], jetzt) if da else None
    da = da or offen
    return {'ok': True, 'ab': f(w['ab']) if da else None, 'bis': f(w['bis']) if da else None, 'eigen': not helfer_da(hass), 'da': da,
            'grund': grund, 'jetzt': f(jetzt), 'max_tage': MAX_TAGE,
            'gilt_ab': f(w['bis'] - MAX_TAGE * 86400) if not offen and da and w['bis'] > jetzt + MAX_TAGE * 86400 else None}


async def setzen(hass, ab: str | None, bis: str | None) -> dict[str, Any]:
    """von der Karte: beide Zeiten oder keine -> {ok} oder {ok: False, grund}"""
    w: dict[str, float | None] = {}
    for k, t in (('ab', ab), ('bis', bis)):
        w[k] = minute(t)
        if t and w[k] is None:
            return {'ok': False, 'grund': T_BEIDE}
    jetzt = dt_util.utcnow().timestamp()
    grund = pruefen(w['ab'], w['bis'], jetzt)
    if grund:
        return {'ok': False, 'grund': grund}
    if helfer_da(hass):   # ein Helfer kennt kein "leer": vorbei heisst kein Urlaub
        try:
            for k in FELDER:
                await hass.services.async_call('input_datetime', 'set_datetime', {'entity_id': HELFER[k], 'timestamp': jetzt - 60 if w[k] is None else w[k]}, blocking=True)
        except (HomeAssistantError, vol.Invalid) as x:
            LOGGER.error('Urlaub: %s: %s', type(x).__name__, x)
            return {'ok': False, 'grund': 'Home Assistant hat die Zeiten nicht angenommen.'}
        return {'ok': True}
    z = hass.data.get(DATEN)
    if z is None:
        return {'ok': False, 'grund': 'Die Felder f\u00fcr den Urlaub sind nicht geladen. Bitte Home Assistant neu starten.'}
    await z.setzen(**w)
    return {'ok': True}


def _ws_anmelden(hass) -> None:
    if hass.data.get(DATEN + '_ws'):
        return
    hass.data[DATEN + '_ws'] = True

    @websocket_api.websocket_command({vol.Required('type'): DOMAIN + '/urlaub'})
    @websocket_api.async_response
    async def ws_urlaub(hass, connection, msg) -> None:   # lesend, ohne Admin
        connection.send_result(msg['id'], auskunft(hass))

    @websocket_api.websocket_command({vol.Required('type'): DOMAIN + '/urlaub_setzen', vol.Required('ab'): vol.Any(None, str), vol.Required('bis'): vol.Any(None, str)})
    @websocket_api.async_response
    async def ws_urlaub_setzen(hass, connection, msg) -> None:   # jeder angemeldete Nutzer: es sind Felder wie die Helfer, gestellt wird nichts
        connection.send_result(msg['id'], await setzen(hass, msg['ab'], msg['bis']))

    websocket_api.async_register_command(hass, ws_urlaub)
    websocket_api.async_register_command(hass, ws_urlaub_setzen)
