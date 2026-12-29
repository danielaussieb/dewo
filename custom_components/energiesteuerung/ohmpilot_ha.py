# -*- coding: ascii -*-
"""ohmpilot_ha.py -- OHMPILOT_V1 (22.12.2026): der Ohmpilot als Geraet in Home Assistant (Regeln und Modbus: ohmpilot.py) und der Punkt
"Ohmpilot direkt verbinden" unter Konfigurieren. Angaben in den Optionen des Eintrags: ohmpilot {adresse, nenn_w, modell, kennung}. Ohne sie
entsteht hier nichts. sensor.py und binary_sensor.py holen ihre Entities hier; number.py und switch.py laedt nur starten().

Die Zahl "Heizleistung" ist nicht verfuegbar, solange nicht gestellt werden darf: ein stufenloser Heizstab der App meldet dann eine Ursache und
sendet nichts (waere sie verfuegbar und wuerfe beim Setzen, liefe jede Minute ein Befehl ins Leere). Der Grund steht an "Leistung stellen" und
"Anderer Regler aktiv", denn Attribute einer nicht verfuegbaren Entity zeigt Home Assistant nicht.
"""
from __future__ import annotations

import asyncio
import logging
import time
from typing import Any

import voluptuous as vol

from homeassistant.components import persistent_notification
from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.components.number import NumberDeviceClass, NumberEntity, NumberMode
from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.components.switch import SwitchEntity
from homeassistant.const import EVENT_HOMEASSISTANT_STOP, EntityCategory, Platform, UnitOfEnergy, UnitOfPower, UnitOfTemperature
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr, selector
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.storage import Store

from . import ohmpilot as _o

DOMAIN = 'energiesteuerung'
OPTION = 'ohmpilot'
DATEN = DOMAIN + '_ohmpilot'
KENNUNG = (DOMAIN, 'ohmpilot')
PLATTFORMEN = [Platform.NUMBER, Platform.SWITCH]
ENDE_S = 15   # so lange darf die letzte 0 beim Entladen dauern
HAENGT_S = 300.0   # laenger als so lange steht ein Wert von uns, ohne dass wir ihn stellen koennen: der Mensch erfaehrt es
MELDUNG = DOMAIN + '_ohmpilot_haengt'
MELDUNG_GRENZE = DOMAIN + '_ohmpilot_grenze'
LOGGER = logging.getLogger(__package__)
T_HAENGT = ('Der Ohmpilot heizt vielleicht noch: Der letzte Wert von Home Assistant lie\u00df sich nicht auf 0 stellen. '
            'Pr\u00fcf den Heizstab. Mach den Ohmpilot im Zweifel kurz stromlos.')
T_GRENZE = ('Die App hatte das Heizen gesperrt und konnte es nicht wieder erlauben. Der Ohmpilot heizt so nicht mehr mit Sonne. '
            'Stell auf der Seite des Ohmpiloten (seine Adresse im Browser) die Temperaturgrenze wieder ein. Vorher stand sie %s.')


class Geraet:
    """ein Ohmpilot, sein Takt und seine Hoerer"""

    def __init__(self, hass, entry, angaben: dict[str, Any]) -> None:
        self.hass, self.entry, self.angaben = hass, entry, angaben
        self.store = Store(hass, 1, DOMAIN + '.ohmpilot')
        self.o: _o.Ohmpilot | None = None
        self.hoerer: set = set()
        self._wecker = asyncio.Event()
        self._aufgabe: asyncio.Task | None = None
        self._zu = False
        self._gemeldet = None
        self.schalter = False   # der Wunsch des Menschen, sofort gespeichert: Home Assistant selbst sichert Zustaende nur alle 15 Minuten
        self._haengt_seit = None
        self._haengt: bool | None = None   # None: ob vor dem Neuladen gemeldet wurde, ist nicht bekannt
        self.nur_aufraeumen = False
        self._sperre_geerbt = False
        self._auf_seit: float | None = None   # so lange laesst sich die Sperre ohne App schon nicht aufheben
        self._auf_gemeldet = False

    async def laden(self) -> None:
        d = await self.store.async_load()
        d = d if isinstance(d, dict) else {}
        gleich = d.get('kennung') == self.angaben.get('kennung')
        self.schalter = gleich and d.get('schalter') is True   # neue Verbindung: Schalter wieder aus
        self._gestellt = [w for w in (d['gestellt'] if isinstance(d.get('gestellt'), list) else ()) if isinstance(w, int) and 0 < w <= 50000]   # gilt auch dann: es kann dasselbe Geraet unter neuer Adresse sein
        self._geerbt = bool(self._gestellt) and not gleich
        self._sperre = _o.sperre_gueltig(d.get('sperre'))   # HEIZEN_ERLAUBT_V1: gilt auch hinter einer neuen Adresse; steht dort eine andere Grenze, faellt der Merker beim ersten Lesen
        self._sperre_geerbt = bool(self._sperre) and not gleich
        self.o = _o.Ohmpilot(self.angaben['adresse'], self.angaben['nenn_w'], self._gestellt, self._merke, sperre=self._sperre, sperre_merker=self._merke_sperre)

    async def _merke(self, werte: list[int]) -> None:
        self._gestellt = werte
        await self._sichern()

    async def _merke_sperre(self, sperre: dict[str, Any] | None) -> None:
        self._sperre = sperre
        await self._sichern()
        if sperre is None and (self.o.zurueck_ok or not self._sperre_geerbt):   # an einer neuen Adresse kann ein anderes Geraet stehen: das alte bleibt dann gesperrt, die Meldung auch
            persistent_notification.async_dismiss(self.hass, MELDUNG_GRENZE)

    async def _sichern(self) -> None:
        await self.store.async_save(dict({'kennung': self.angaben.get('kennung'), 'gestellt': self._gestellt, 'schalter': self.schalter},
                                         **({'sperre': self._sperre} if self._sperre else {})))

    def starten(self) -> None:
        self._aufgabe = self.entry.async_create_background_task(self.hass, self._lauf(), 'energiesteuerung ohmpilot')

    async def _lauf(self) -> None:
        while not self._zu:
            self._wecker.clear()
            try:
                await self.o.zyklus()
            except Exception:   # noqa: BLE001 -- der Takt stirbt nie; ohne Takt liefe kein Ablauf auf 0
                LOGGER.exception('Ohmpilot: Fehler im Takt')
                await asyncio.sleep(_o.TAKT_S)
            await self._sperre_aufraeumen()
            self.melden()
            if self.nur_aufraeumen and not self.o.regler.marke and not self.o.sperre:
                await self.o.modbus.trenne()
                return
            try:
                async with asyncio.timeout(self.o.pause_s()):
                    await self._wecker.wait()
            except TimeoutError:
                pass

    async def _sperre_aufraeumen(self) -> None:
        """ohne App hebt sonst niemand die Sperre auf; geht es laenger nicht, erfaehrt es der Mensch einmal"""
        if not self.nur_aufraeumen or not self.o.sperre:
            return
        try:
            await self.o.erlaube(True)
        except _o.Gesperrt:
            t = self.o.uhr()
            self._auf_seit = t if self._auf_seit is None else self._auf_seit
            if self.o.sperre and not self._auf_gemeldet and t - self._auf_seit >= HAENGT_S:
                self._auf_gemeldet = True
                _grenze_melden(self.hass, self.o.sperre['alt'])

    def melden(self) -> None:
        r = self.o.regler
        lage = 'weg' if r.erreichbar is False else r.lage
        if lage != self._gemeldet:
            if lage in ('fremd', 'weg'):
                LOGGER.warning('Ohmpilot: %s', r.klartext())
            self._gemeldet = lage
        self._haengt_melden()
        for f in list(self.hoerer):
            f()

    def _haengt_melden(self, sofort: bool = False) -> None:
        """ein Wert von uns steht im Geraet und wir koennen ihn nicht mehr aendern: das sieht sonst niemand"""
        r, t = self.o.regler, self.o.uhr()
        if not r.marke or r.darf:
            self._haengt_seit = None
            if self._haengt is not False and (r.null_ok or not self._geerbt):   # steht hinter der neuen Adresse ein anderer Ohmpilot, heizt der alte vielleicht weiter
                self._haengt = False
                persistent_notification.async_dismiss(self.hass, MELDUNG)
            return
        self._haengt_seit = t if self._haengt_seit is None else self._haengt_seit
        if not self._haengt and (sofort or t - self._haengt_seit >= HAENGT_S):
            self._haengt = True
            LOGGER.error('Ohmpilot: der letzte Wert liess sich nicht auf 0 stellen (%s)', self.o.fehler or r.klartext())
            persistent_notification.async_create(self.hass, T_HAENGT, 'Heizstab pr\u00fcfen', MELDUNG)

    async def stelle(self, w: float) -> None:
        try:
            await self.o.stelle(w)
        except _o.Gesperrt as x:
            raise HomeAssistantError(str(x)) from None
        finally:
            self.melden()
            self._wecker.set()

    async def schalte(self, an: bool) -> None:
        self.schalter = bool(an)
        if an:
            await self._sichern()
            await self.o.schalte(True)
        else:   # erst aus, dann merken
            try:
                await self.o.schalte(False)
            finally:
                await self._sichern()
        self.melden()
        self._wecker.set()

    async def erlaube(self, an: bool) -> None:
        try:
            await self.o.erlaube(an)
        except _o.Gesperrt as x:
            LOGGER.warning('Ohmpilot: Heizen %s ging nicht: %s', 'erlauben' if an else 'sperren', x)
            raise HomeAssistantError(str(x)) from None
        finally:
            self.melden()

    async def ende(self, _ereignis=None) -> None:
        """Entladen oder HA-Stopp: Takt beenden, 0 schreiben (nur wenn wir der Regler sind), trennen"""
        if self._zu:
            return
        self._zu = True
        if self._aufgabe is not None:
            self._aufgabe.cancel()
            await asyncio.gather(self._aufgabe, return_exceptions=True)
        try:
            async with asyncio.timeout(ENDE_S):
                await self.o.schliesse()
        except TimeoutError:
            pass
        bleibt = self.entry.options.get(OPTION)
        if self.entry.disabled_by or not isinstance(bleibt, dict) or bleibt.get('adresse') != self.angaben['adresse']:   # sonst kommen wir gleich wieder und die Sperre gilt weiter
            await _sperre_loesen(self.hass, self.o)
        r = self.o.regler   # sofort nur, was gescheitert ist oder nach dem Neuladen niemand mehr abraeumt
        self._haengt_melden(sofort=r.regelt or r.nein is not None or self.entry.options.get(OPTION) != self.angaben)


def _grenze_melden(hass, alt: list[int]) -> None:
    LOGGER.error('Ohmpilot: Heizen bleibt gesperrt, die Temperaturgrenze liess sich nicht zurueckstellen')
    persistent_notification.async_create(hass, T_GRENZE % (('auf %s \u00b0C' % ('%g' % (alt[1] / 10.0)).replace('.', ',')) if alt[0] else 'auf aus'), 'Heizstab pr\u00fcfen', MELDUNG_GRENZE)


async def _sperre_loesen(hass, o: _o.Ohmpilot) -> None:
    """HEIZEN_ERLAUBT_V1: die Verbindung geht weg; ohne sie kaeme die Temperaturgrenze nie zurueck"""
    if not o.sperre:
        return
    alt = o.sperre['alt']
    try:
        async with asyncio.timeout(ENDE_S):
            await o.erlaube(True)
    except (_o.Gesperrt, TimeoutError):
        _grenze_melden(hass, alt)
    finally:
        await o.modbus.trenne()


# ---------------------------------------------------------------- Laden und Entladen (aus __init__.py)
def _gueltig(a: Any) -> dict[str, Any] | None:
    try:
        _o.adresse_teilen(a['adresse'])
        return a if _o.NENN_BEREICH[0] <= int(a['nenn_w']) <= _o.NENN_BEREICH[1] else None
    except (_o.VerbindungsFehler, KeyError, TypeError, ValueError):
        return None


async def vorbereiten(hass, entry) -> None:
    """vor dem Gesicht: das Objekt fuer sensor.py und binary_sensor.py"""
    vorher = entry.options.get(OPTION)

    async def geaendert(hass, entry) -> None:
        if entry.options.get(OPTION) != vorher:
            hass.config_entries.async_schedule_reload(entry.entry_id)
    entry.async_on_unload(entry.add_update_listener(geaendert))
    a = _gueltig(vorher)
    if a is None:
        if vorher is not None:
            LOGGER.error('Ohmpilot: Angaben unbrauchbar -- bitte unter Konfigurieren neu verbinden')
        reg = dr.async_get(hass)
        for d in dr.async_entries_for_config_entry(reg, entry.entry_id):
            if KENNUNG in d.identifiers:   # entfernt: das Geraet und seine Entities gehen mit
                reg.async_remove_device(d.id)
        return
    g = Geraet(hass, entry, a)
    try:
        await g.laden()
    except Exception as x:   # noqa: BLE001 -- der Ohmpilot kostet nie die Integration
        LOGGER.error('Ohmpilot: nicht geladen -- %s: %s', type(x).__name__, x)
        return
    hass.data.setdefault(DATEN, {})[entry.entry_id] = g


async def starten(hass, entry) -> None:
    """nach dem Gesicht; ohne App (kein Gesicht) gibt es auch hier keine Entities und keinen Takt"""
    g = holen(hass, entry)
    if g is None:
        return
    if entry.entry_id not in hass.data.get(DOMAIN, {}):
        if g.o.regler.marke or g.o.sperre:   # nach einem Absturz kam die App nicht wieder: den letzten Wert trotzdem abraeumen
            g.nur_aufraeumen = True
            entry.async_on_unload(hass.bus.async_listen(EVENT_HOMEASSISTANT_STOP, g.ende))
            g.starten()
        else:
            hass.data[DATEN].pop(entry.entry_id)
        return
    if g.schalter:
        await g.o.schalte(True)
    await hass.config_entries.async_forward_entry_setups(entry, PLATTFORMEN)
    entry.async_on_unload(hass.bus.async_listen(EVENT_HOMEASSISTANT_STOP, g.ende))
    g.starten()


async def entladen(hass, entry) -> bool:
    g = holen(hass, entry)
    if g is None:
        return True
    await g.ende()
    ok = g.nur_aufraeumen or await hass.config_entries.async_unload_platforms(entry, PLATTFORMEN)
    if ok:
        hass.data[DATEN].pop(entry.entry_id, None)
    return ok


async def entfernen(hass, entry) -> None:
    """der ganze Eintrag geht weg (nach dem Entladen): eine Sperre vorher aufheben"""
    a = _gueltig(entry.options.get(OPTION))
    if a is None:
        return
    g = Geraet(hass, entry, a)
    await g.laden()
    await _sperre_loesen(hass, g.o)


def holen(hass, entry) -> Geraet | None:
    return (hass.data.get(DATEN) or {}).get(entry.entry_id)


# ---------------------------------------------------------------- Entities
class OhmEntity(Entity):
    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, g: Geraet, schluessel: str, name: str) -> None:
        self.g, self.r = g, g.o.regler
        self._attr_unique_id = 'ohmpilot_' + schluessel
        self._attr_name = name
        self._attr_device_info = DeviceInfo(identifiers={KENNUNG}, name='Ohmpilot', manufacturer='Fronius', model=g.angaben.get('modell') or 'Ohmpilot')

    async def async_added_to_hass(self) -> None:
        self.g.hoerer.add(self.async_write_ha_state)
        self.async_on_remove(lambda: self.g.hoerer.discard(self.async_write_ha_state))


class OhmSensor(OhmEntity, SensorEntity):
    def __init__(self, g, schluessel, name, feld, klasse, einheit, art, stellen) -> None:
        super().__init__(g, schluessel, name)
        self._feld = feld
        self._attr_device_class, self._attr_native_unit_of_measurement, self._attr_state_class = klasse, einheit, art
        self._attr_suggested_display_precision = stellen

    @property
    def available(self) -> bool:
        return bool(self.r.erreichbar) and self.native_value is not None

    @property
    def native_value(self) -> Any:
        return self.g.o.werte.get(self._feld)


class OhmStatus(OhmEntity, SensorEntity):
    """Klartext; der Code und die Rohwerte zum Nachmessen als Attribute"""

    _attr_icon = 'mdi:information-outline'
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _unrecorded_attributes = frozenset({'sollwert_gelesen', 'uhrzeit_gelesen'})

    @property
    def available(self) -> bool:
        return bool(self.r.erreichbar) and self.native_value is not None

    @property
    def native_value(self) -> str | None:
        return _o.status_text(self.g.o.werte.get('status'))

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        W = self.g.o.werte
        return {'code': W.get('status'), 'modus': W.get('modus'), 'temperatur_max': W.get('tmax_c'), 'sollwert_gelesen': W.get('soll'), 'uhrzeit_gelesen': W.get('uhr')}


class OhmFremd(OhmEntity, BinarySensorEntity):
    _attr_icon = 'mdi:account-switch-outline'

    @property
    def is_on(self) -> bool | None:
        return self.r.fremd

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {'grund': self.r.klartext(), 'erkannt_an': self.r.fremd_an if self.r.fremd else None}


class OhmLeistung(OhmEntity, NumberEntity):
    """die Zahl, die die App stellt wie jeden stufenlosen Heizstab"""

    _attr_device_class = NumberDeviceClass.POWER
    _attr_native_unit_of_measurement = UnitOfPower.WATT
    _attr_native_min_value = 0
    _attr_native_step = 1
    _attr_mode = NumberMode.BOX
    _attr_icon = 'mdi:water-boiler'

    def __init__(self, g, schluessel, name) -> None:
        super().__init__(g, schluessel, name)
        self._attr_native_max_value = self.r.nenn_w

    @property
    def available(self) -> bool:
        return self.r.darf

    @property
    def native_value(self) -> int:
        return self.r.wunsch

    async def async_set_native_value(self, value: float) -> None:
        await self.g.stelle(value)


class OhmSchalter(OhmEntity, SwitchEntity):
    """ab Werk aus; der Stand uebersteht einen Neustart (Geraet.schalter), der Sollwert nie. Nach einer neuen Verbindung (andere kennung) wieder aus."""

    _attr_icon = 'mdi:tune-variant'

    @property
    def is_on(self) -> bool:
        return self.r.schalter

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {'stand': self.r.klartext()}

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.g.schalte(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.g.schalte(False)


class OhmErlaubt(OhmEntity, SwitchEntity):
    """HEIZEN_ERLAUBT_V1: aus = die Temperaturgrenze im Ohmpiloten steht so tief, dass er nicht heizt. Wer regelt (Wechselrichter oder "Leistung stellen"), ist egal."""

    _attr_icon = 'mdi:water-boiler-auto'

    @property
    def available(self) -> bool:
        return bool(self.r.erreichbar) and self.g.o.werte.get('grenze') is not None

    @property
    def is_on(self) -> bool:
        return self.g.o.sperre is None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        s = self.g.o.sperre
        return {'temperatur_max': self.g.o.werte.get('tmax_c'), 'temperatur_max_erlaubt': s['alt'][1] / 10.0 if s and s['alt'][0] else None if s else self.g.o.werte.get('tmax_c')}

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.g.erlaube(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.g.erlaube(False)


def schalter(hass, entry) -> list:
    g = holen(hass, entry)
    return [OhmSchalter(g, 'stellen', 'Leistung stellen'), OhmErlaubt(g, 'erlaubt', 'Heizen erlaubt')]


def sensoren(hass, entry) -> list:
    g = holen(hass, entry)
    if g is None:
        return []
    M, S = SensorStateClass.MEASUREMENT, SensorDeviceClass
    return [OhmSensor(g, 'leistung', 'Leistung', 'w', S.POWER, UnitOfPower.WATT, M, 0),
            OhmSensor(g, 'temperatur', 'Temperatur', 'temp_c', S.TEMPERATURE, UnitOfTemperature.CELSIUS, M, 1),
            OhmSensor(g, 'energie', 'Energie', 'kwh', S.ENERGY, UnitOfEnergy.KILO_WATT_HOUR, SensorStateClass.TOTAL_INCREASING, 1),
            OhmStatus(g, 'status', 'Status')]


def binaere(hass, entry) -> list:
    g = holen(hass, entry)
    return [] if g is None else [OhmFremd(g, 'fremd', 'Anderer Regler aktiv')]


# ---------------------------------------------------------------- Konfigurieren
class OhmpilotOptionen:
    """Mixin fuer OptionenFlow: Adresse -> Probe -> speichern; spaeter aendern oder entfernen"""

    _ohm: dict[str, Any] | None = None

    def _ohm_speichern(self, a: dict[str, Any] | None):
        d = dict(self.config_entry.options)
        d.pop(OPTION, None)
        return self.async_create_entry(title='', data=dict(d, **({OPTION: a} if a else {})))

    async def async_step_ohmpilot(self, user_input=None):
        alt = self.config_entry.options.get(OPTION)
        alt = alt if isinstance(alt, dict) else {}
        errors: dict[str, str] = {}
        adr = str((user_input or {}).get('adresse') or alt.get('adresse') or '').strip()
        if user_input is not None and user_input.get('entfernen') is True:
            return self._ohm_speichern(None)
        if user_input is not None:
            g = holen(self.hass, self.config_entry)
            W = g.o.werte if g is not None and g.o.regler.erreichbar and adr == alt.get('adresse') else None
            try:
                if W:   # das Geraet nimmt vielleicht nur eine Verbindung an, und die halten wir selbst
                    self._ohm = {'modell': alt.get('modell'), 'nenn_w': alt.get('nenn_w'), 'temp_c': W.get('temp_c'), 'w': W.get('w'), 'status': W.get('status')}
                else:
                    self._ohm = await _o.probe(adr)
                self._ohm['adresse'] = adr
                return await self.async_step_ohmpilot_ok()
            except _o.VerbindungsFehler as x:
                errors['adresse'] = 'ohm_' + x.art
        S: dict[Any, Any] = {vol.Required('adresse', default=adr): selector.TextSelector()}
        if alt:
            S[vol.Required('entfernen', default=False)] = selector.BooleanSelector()
        return self.async_show_form(step_id='ohmpilot', data_schema=vol.Schema(S), errors=errors)

    async def async_step_ohmpilot_ok(self, user_input=None):
        if self._ohm is None:
            return await self.async_step_ohmpilot()
        P, errors = self._ohm, {}
        if user_input is not None:
            n = user_input.get('nenn_w')
            if n is None or not _o.NENN_BEREICH[0] <= n <= _o.NENN_BEREICH[1]:
                errors['nenn_w'] = 'ohm_nenn'
            else:
                alt = self.config_entry.options.get(OPTION)
                gleich = isinstance(alt, dict) and alt.get('adresse') == P['adresse']
                return self._ohm_speichern({'adresse': P['adresse'], 'nenn_w': int(n), 'modell': P['modell'],
                                            'kennung': alt.get('kennung') if gleich else int(time.time())})   # neue Adresse: der Schalter faengt wieder aus an
        wert = lambda v, e: 'nicht lesbar' if v is None else ('%s %s' % (str(v).replace('.', ','), e)).strip()   # noqa: E731
        return self.async_show_form(step_id='ohmpilot_ok', errors=errors, data_schema=vol.Schema({
            vol.Optional('nenn_w', description={'suggested_value': P['nenn_w']}): selector.NumberSelector(selector.NumberSelectorConfig(
                min=_o.NENN_BEREICH[0], max=_o.NENN_BEREICH[1], step=1, unit_of_measurement='W', mode=selector.NumberSelectorMode.BOX))}),
            description_placeholders={'modell': wert(P['modell'], ''), 'nenn': wert(P['nenn_w'], 'W'), 'temp': wert(P['temp_c'], '\u00b0C'),
                                      'leistung': wert(P['w'], 'W')})
