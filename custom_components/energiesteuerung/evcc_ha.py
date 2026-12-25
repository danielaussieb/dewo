# -*- coding: ascii -*-
"""evcc_ha.py -- EVCC_DIREKT_V1 (24.12.2026): evcc ohne die evcc-Integration. Die Integration liest evcc selbst (nur GET /api/state, gesicht._evcc_state) und legt seine Werte
als Sensoren an, mit denselben Namen wie die evcc-Integration (evcc_werte.py): so stehen Auto, Hausakku und Netz im Plan, haben einen Verlauf und lassen sich in der Einrichtung
vorschlagen. Die Adresse steht in den Optionen des Eintrags: evcc {url}. Ohne sie entsteht hier nichts. Kennt Home Assistant evcc schon, bietet es niemand an (nie zwei Quellen).
Gestellt wird hier nie: die Auswahlen (select.py) zeigen nur, was in evcc steht."""
from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

import voluptuous as vol

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.components.select import SelectEntity
from homeassistant.components.sensor import SensorEntity
from homeassistant.const import Platform
from homeassistant.core import callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr, selector
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity, DataUpdateCoordinator, UpdateFailed

from . import evcc_werte as _w

DOMAIN = 'energiesteuerung'
OPTION = 'evcc'
DATEN = DOMAIN + '_evcc'
KENNUNG = (DOMAIN, 'evcc')
KENNUNG_WERT = 'evcc_direkt_'
PLATTFORMEN = [Platform.SELECT]
TAKT_S = 30
EVCC_INTEGRATION = 'evcc_intg'
LOGGER = logging.getLogger(__package__)


class Koordinator(DataUpdateCoordinator):
    """data = evcc_werte.werte() der letzten Antwort; nur diese Felder, nie die Antwort selbst (sie nennt Zugangsdaten)"""

    def __init__(self, hass, entry, url: str) -> None:
        super().__init__(hass, LOGGER, config_entry=entry, name='evcc', update_interval=timedelta(seconds=TAKT_S))
        self.url = url

    async def _async_update_data(self) -> dict[str, Any]:
        from .gesicht import _evcc_state
        st = await _evcc_state(self.hass, self.url)
        if st is None:
            raise UpdateFailed('evcc antwortet nicht')   # ohne die Adresse
        return _w.werte(st)


def url_aus(entry) -> str | None:
    o = entry.options.get(OPTION)
    u = o.get('url') if isinstance(o, dict) else None
    return u if isinstance(u, str) and u else None


async def vorbereiten(hass, entry) -> None:
    """vor dem Gesicht: der Koordinator fuer sensor.py und binary_sensor.py"""
    vorher = entry.options.get(OPTION)

    async def geaendert(hass, entry) -> None:
        if entry.options.get(OPTION) != vorher:
            hass.config_entries.async_schedule_reload(entry.entry_id)
    entry.async_on_unload(entry.add_update_listener(geaendert))
    u = url_aus(entry)
    if u is None:
        reg = dr.async_get(hass)
        for d in dr.async_entries_for_config_entry(reg, entry.entry_id):
            if KENNUNG in d.identifiers:   # entfernt: das Geraet und seine Entities gehen mit
                reg.async_remove_device(d.id)
        return
    k = Koordinator(hass, entry, u)
    hass.data.setdefault(DATEN, {})[entry.entry_id] = k
    entry.async_create_background_task(hass, k.async_refresh(), 'evcc: erste Antwort')   # im Hintergrund: ein stummes evcc haelt die Integration nicht auf, die Entities kommen mit der ersten Antwort


async def starten(hass, entry) -> None:
    """nach dem Gesicht; ohne App (kein Gesicht) gibt es auch hier keine Entities"""
    if holen(hass, entry) is None:
        return
    if entry.entry_id not in hass.data.get(DOMAIN, {}):
        hass.data[DATEN].pop(entry.entry_id)
        return
    await hass.config_entries.async_forward_entry_setups(entry, PLATTFORMEN)


async def entladen(hass, entry) -> bool:
    if holen(hass, entry) is None:
        return True
    ok = await hass.config_entries.async_unload_platforms(entry, PLATTFORMEN)
    if ok:
        hass.data[DATEN].pop(entry.entry_id, None)
    return ok


def holen(hass, entry) -> Koordinator | None:
    return (hass.data.get(DATEN) or {}).get(entry.entry_id)


def anlegen(hass, entry, art: str, dazu) -> None:
    """die Entities der Plattform art, auch die eines Ladepunkts, der erst spaeter dazukommt"""
    k = holen(hass, entry)
    if k is None:
        return
    da: set[str] = set()

    @callback
    def neue() -> None:
        neu = [e for e in k.data or {} if e.startswith(art + '.') and e not in da]
        if neu:
            da.update(neu)
            dazu([KLASSEN[art](k, e) for e in neu])
    neue()
    entry.async_on_unload(k.async_add_listener(neue))


def herkunft(e) -> str:
    """woher ein Registry-Eintrag seinen Wert hat, fuer Vorschlag und Einrichtung: unsere Werte aus evcc gelten wie die der evcc-Integration (gemessen, nie ein Griff), nicht als
    Meldung der App ueber sich selbst"""
    return EVCC_INTEGRATION if e.platform == DOMAIN and str(e.unique_id).startswith(KENNUNG_WERT) else e.platform


def doppelt(hass) -> set[str]:
    """steht die eigene Verbindung und kommt die evcc-Integration spaeter dazu, gelten unsere Werte weiter: ihre (mit _2 am Namen) zaehlen in Vorschlag und Einrichtung nicht"""
    if not any(url_aus(e) for e in hass.config_entries.async_entries(DOMAIN)):
        return set()
    from homeassistant.helpers import entity_registry as er
    return {e.entity_id for e in er.async_get(hass).entities.values() if e.platform == EVCC_INTEGRATION}


# ---------------------------------------------------------------- Entities
class _Evcc(CoordinatorEntity):
    def __init__(self, k: Koordinator, eid: str) -> None:
        super().__init__(k)
        w = k.data[eid]
        self._eid = self.entity_id = eid
        self._attr_unique_id = KENNUNG_WERT + eid.replace('.', '_')
        self._attr_name = w['name']
        self._attr_device_info = DeviceInfo(identifiers={KENNUNG}, name='evcc', manufacturer='evcc.io', configuration_url=k.url)

    @property
    def _w(self) -> dict[str, Any]:
        return (self.coordinator.data or {}).get(self._eid) or {}

    @property
    def available(self) -> bool:   # ein Ladepunkt, den es in evcc nicht mehr gibt, ist nicht verfuegbar, nie "aus"
        return super().available and bool(self._w)


class EvccSensor(_Evcc, SensorEntity):
    def __init__(self, k, eid) -> None:
        super().__init__(k, eid)
        w = k.data[eid]
        self._attr_native_unit_of_measurement, self._attr_device_class, self._attr_state_class = w.get('einheit'), w.get('klasse'), w.get('zaehlt')

    @property
    def native_value(self) -> Any:
        return self._w.get('wert')


class EvccZustand(_Evcc, BinarySensorEntity):
    @property
    def is_on(self) -> bool | None:
        return self._w.get('wert')


class EvccAuswahl(_Evcc, SelectEntity):
    @property
    def options(self) -> list[str]:
        return self._w.get('auswahl') or []

    @property
    def current_option(self) -> str | None:
        return self._w.get('wert')

    async def async_select_option(self, option: str) -> None:
        raise HomeAssistantError('Das stellst du in evcc. Hier steht nur, was dort gilt.')


KLASSEN = {'sensor': EvccSensor, 'binary_sensor': EvccZustand, 'select': EvccAuswahl}


# ---------------------------------------------------------------- Einrichtung und Konfigurieren
def kennt_ha(hass) -> bool:
    """bringt Home Assistant evcc schon mit (die evcc-Integration, auch wenn sie gerade nicht laeuft)?"""
    return bool(hass.config_entries.async_entries(EVCC_INTEGRATION)) or _w.hat_evcc(s.entity_id for s in hass.states.async_all())


async def pruefen(hass, text: str) -> tuple[str, dict[str, Any], str | None]:
    """die eingetippte Adresse -> (Adresse, Werte fuer die Einrichtung, Fehler am Feld oder None)"""
    from .gesicht import _evcc_state
    from .optionen import evcc_vorschlag
    u = evcc_vorschlag([{'host': text}])
    if not u:
        return '', {}, 'evcc_adresse'
    st = await _evcc_state(hass, u)
    if st is None:
        return u, {}, 'evcc_stumm'
    from homeassistant.util import dt as dt_util
    return u, _w.zustaende(st, dt_util.utcnow().isoformat()), None


class EvccOptionen:
    """Mixin fuer OptionenFlow: Adresse -> Probe -> speichern; spaeter aendern oder entfernen"""

    async def async_step_evcc(self, user_input=None):
        alt = url_aus(self.config_entry) or ''
        errors: dict[str, str] = {}
        if user_input is not None:
            d = {k: v for k, v in self.config_entry.options.items() if k != OPTION}
            if user_input.get('entfernen') is True:
                return self.async_create_entry(title='', data=d)
            u, _z, f = await pruefen(self.hass, str(user_input.get('adresse') or '').strip())
            if f == 'evcc_stumm' and getattr(self, '_evcc_stumm', None) == u:   # dieselbe Adresse ein zweites Mal: evcc ist nur gerade aus
                f = None
            self._evcc_stumm = u
            if f is None and not alt and kennt_ha(self.hass):
                f = 'evcc_schon_da'
            if f is None:
                return self.async_create_entry(title='', data=dict(d, **{OPTION: {'url': u}}))
            errors['adresse'] = f
        S: dict[Any, Any] = {vol.Required('adresse', default=str((user_input or {}).get('adresse') or alt)): selector.TextSelector()}
        if alt:
            S[vol.Required('entfernen', default=False)] = selector.BooleanSelector()
        return self.async_show_form(step_id='evcc', data_schema=vol.Schema(S), errors=errors, description_placeholders={'doppelt': (
            '\n\nHome Assistant hat inzwischen auch die evcc-Integration. Im Plan gelten weiter die Werte dieser Verbindung.' if alt and self.hass.config_entries.async_entries(EVCC_INTEGRATION) else '')})
