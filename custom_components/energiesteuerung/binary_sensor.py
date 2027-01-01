# -*- coding: ascii -*-
"""Gesicht (GESICHT_V1; V14 STELLER_STAND_V1 e4712a: Motor schweigt traegt steller_stand -- den Schutz-Stand je Steller-Motor; V13 STELLER_MOTOR_V1 e4512b: Motor schweigt auch, wenn ein Steller-Motor schweigt; V8 SCHUTZ_V1 e3212a; V11 WP_ANHALTEN_V1 e3412c: "W\u00e4rmepumpe angehalten" aus zustand.schutz.wp_angehalten): 'Motor stellt Geraete' -- an nur bei scharf == true (im Leselauf immer aus). Nur lesend.
SCHUTZ_V1: 'Not-Aus' (an = aktiv; seit, von, grund, nicht_im_not_aus) und je Stellweg mit Test '<Name> nach Plan' (an = der Motor stellt ihn nach
Plan; aus = Normalzustand) -- aus zustand.schutz, nur lesend; geschaltet wird ueber den Knopf bzw. die Kommandos der Seite (gesicht.py)."""
from __future__ import annotations

import re
from datetime import datetime
from typing import Any

from homeassistant.components.binary_sensor import BinarySensorEntity

from homeassistant.components.binary_sensor import BinarySensorDeviceClass
from homeassistant.core import callback
from homeassistant.helpers import entity_registry as er

from . import melder as _melder
from .gesicht import SCHUTZ_NAMEN, MotorEntity, MotorKoordinator, SchutzEntity, koordinator, steller_am_haus, stellt_geraete, stellt_namen, steller_stand

PARALLEL_UPDATES = 0


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    k = koordinator(hass, entry)
    async_add_entities([MotorScharf(k), NotAus(k)] + [MotorSchweigt(k), WpAngehalten(k)])   # WP_ANHALTEN_V1: + WpAngehalten
    da: set[str] = set()   # NACH_PLAN_ECHT_V1 (P1-C12): die Stellwege mit Sensor

    @callback
    def nach_plan() -> None:
        """je Stellweg ein Sensor nur, wo ihn an diesem Haus jemand stellt (den Eintrag eines alten raeumt putz_lauf); ohne Auskunft bleibt es, wie es ist"""
        reg, neu = er.async_get(hass), []
        for n in k.stellwege:
            eid = reg.async_get_entity_id('binary_sensor', entry.domain, 'motor_nach_plan_' + n)
            if n not in da and steller_am_haus(k, n) is not False and (eid is not None or (k.last_update_success and k.data)):   # Motor still und noch nie ein Sensor: warten
                da.add(n)
                neu.append(NachPlan(k, n, da))
        if neu:
            async_add_entities(neu)
    nach_plan()
    entry.async_on_unload(k.async_add_listener(nach_plan))
    async_add_entities([SystemcheckProblem(await _melder.holen(hass, entry))])   # SYSTEMCHECK_V1
    if entry.options.get('ohmpilot'):   # OHMPILOT_V1
        from . import ohmpilot_ha as _ohm
        async_add_entities(_ohm.binaere(hass, entry))
    if entry.options.get('evcc'):   # EVCC_DIREKT_V1
        from . import evcc_ha as _ev
        _ev.anlegen(hass, entry, 'binary_sensor', async_add_entities)


class MotorScharf(MotorEntity, BinarySensorEntity):
    _attr_icon = 'mdi:shield-outline'

    def __init__(self, k: MotorKoordinator) -> None:
        super().__init__(k, 'binary_sensor', 'scharf', 'Motor stellt Ger\u00e4te')

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        for _n, k2 in self.coordinator.steller:   # STELLT_ECHT_V1: neu schreiben, sobald ein Steller-Motor neu abgefragt ist
            self.async_on_remove(k2.async_add_listener(self.async_write_ha_state))

    @property
    def is_on(self) -> bool | None:
        return stellt_geraete(self.coordinator)[0]   # STELLT_ECHT_V1: None = unbekannt, nie still 'aus'

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {'stellt': stellt_geraete(self.coordinator)[1]}


class NotAus(SchutzEntity, BinarySensorEntity):
    """SCHUTZ_V1: an = Not-Aus aktiv (schutz.not_aus ist ein Objekt); null = aus; alles andere unbekannt."""

    _attr_icon = 'mdi:alert-octagon-outline'

    def __init__(self, k: MotorKoordinator) -> None:
        super().__init__(k, 'binary_sensor', 'not_aus', 'Nur zeigen, nichts schalten')   # NUR_ZEIGEN_V1: angezeigter Name; an = die App schaltet nichts

    @property
    def is_on(self) -> bool | None:
        s = self._schutz() or {}
        if 'not_aus' not in s:
            return None
        n = s.get('not_aus')
        return True if isinstance(n, dict) else (False if n is None else None)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        s = self._schutz() or {}
        n = s.get('not_aus') if isinstance(s.get('not_aus'), dict) else {}
        ni = s.get('nicht_im_not_aus')
        ha = s.get('haelt_an')   # HAELT_AN_V1: was der Befehl an diesem Standort wirklich anhaelt, in Worten (App vor MOTOR_V36: None)
        bl = s.get('bleibt')   # NUR_ZEIGEN_V1: was ohne die App weiter schaltet
        return {'seit': n.get('seit'), 'von': n.get('von'), 'grund': n.get('grund'), 'nur_zeigen': s.get('nur_zeigen') if isinstance(s.get('nur_zeigen'), bool) else None,
                'bleibt': [x for x in bl if isinstance(x, str)] if isinstance(bl, list) else [],
                'schaltet': [x['wort'] for x in s['schaltet'] if isinstance(x, dict) and isinstance(x.get('wort'), str)] if isinstance(s.get('schaltet'), list) else None,
                'haelt_an': [x['wort'] for x in ha if isinstance(x, dict) and isinstance(x.get('wort'), str)] if isinstance(ha, list) else None,
                'nicht_im_not_aus': [x for x in ni if isinstance(x, str)] if isinstance(ni, list) else None}


class WpAngehalten(SchutzEntity, BinarySensorEntity):
    """WP_ANHALTEN_V1 (GESICHT_V11): an = die Waermepumpe ist angehalten (schutz.wp_angehalten ein Objekt, auch kaputt: fail-safe angehalten); null = aus;
    ein Motor ohne das Feld (vor MOTOR_V8): nicht verfuegbar, nie ein still erfundenes 'aus'."""

    _attr_icon = 'mdi:heat-pump-outline'

    def __init__(self, k: MotorKoordinator) -> None:
        super().__init__(k, 'binary_sensor', 'wp_angehalten', 'W\u00e4rmepumpe angehalten')

    @property
    def available(self) -> bool:
        return super().available and 'wp_angehalten' in (self._schutz() or {})

    @property
    def is_on(self) -> bool | None:
        w = (self._schutz() or {}).get('wp_angehalten')
        return True if isinstance(w, dict) else (False if w is None else None)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        w = (self._schutz() or {}).get('wp_angehalten')
        w = w if isinstance(w, dict) else {}
        h = (self._schutz() or {}).get('wp_haelt')   # WP_STEHT_V1: kann die App sie hier anhalten, und steht sie? Fehlt das Feld (Motor davor), fehlen auch die Attribute
        h = {k: h.get(k) for k in ('kann', 'wie', 'warum', 'steht', 'wartet')} if isinstance(h, dict) else {}
        return {'seit': w.get('seit'), 'von': w.get('von'), 'rolle': w.get('rolle'), 'grund': w.get('grund'),
                'kaputt': w.get('kaputt') if isinstance(w.get('kaputt'), bool) else None, **h}


# je Stellweg mit Test, der keinen Namen in SCHUTZ_NAMEN hat (das sind nur die, die ein Steller-Motor fuehren darf): nie der Schluessel (P8-C2)
NACH_PLAN_WORT = {'evcc_rahmen': 'Autoladen abstimmen', 'sg_ready': 'W\u00e4rmepumpe', 'heizkurve': 'Heizkurve', 'heizkurve_ng': 'Heizkurve Nebengeb\u00e4ude', 'auto': 'Wallbox'}


# (Muster, Ersatz): jede Form, in der ein Treiber ein Alter in seinen Status schreibt
ALTER = ((r' \(-?\d+ min\)', ''), (r'\(-?\d+ min, ', '('), (r'\bseit \d+ s, ', ''), (r'-?\d+ min alt\b', 'alt'))


def ohne_alter(t: Any) -> Any:
    """STILLE_WERTE_V1 (sensor.py): 'Absicht frisch (3 min)' -> 'Absicht frisch' -- das Alter wechselt mit jedem Lauf, der Rest ist die Aussage. Rein."""
    if isinstance(t, str):
        for muster, neu in ALTER:
            t = re.sub(muster, neu, t)
    return t


KANAL_STEHT_S = 2700   # die langsamsten Kanaele laufen alle 15 bis 25 min


def steht_seit(stand: Any) -> str | None:
    """STILLE_WERTE_V1: der Stand eines Kanals nur, wenn er steht (aelter als KANAL_STEHT_S) -- dann ist er fest; frisch oder ohne Stand None"""
    try:
        return stand if datetime.now().astimezone().timestamp() - datetime.fromisoformat(stand).timestamp() > KANAL_STEHT_S else None
    except (TypeError, ValueError):
        return None


class NachPlan(SchutzEntity, BinarySensorEntity):
    """SCHUTZ_V1: '<Name> nach Plan' -- an = scharf und die App stellt ihn hier wirklich (NACH_PLAN_ECHT_V1), aus = Normalzustand oder hier stellt sie
    nichts (Attribute scharf und stellt sagen, was von beidem); fehlt der Stellweg im Zustand: nicht verfuegbar. Angehalten zaehlt nur scharf."""

    _attr_icon = 'mdi:calendar-check-outline'

    def __init__(self, k: MotorKoordinator, name: str, da: set[str]) -> None:
        self._da = da
        super().__init__(k, 'binary_sensor', 'nach_plan_' + name, '%s nach Plan' % NACH_PLAN_WORT.get(name, SCHUTZ_NAMEN.get(name, name)))
        self._n = name

    def _eintrag(self) -> dict[str, Any] | None:
        sw = (self._schutz() or {}).get('stellwege')
        e = sw.get(self._n) if isinstance(sw, dict) else None
        return e if isinstance(e, dict) else None

    @property
    def available(self) -> bool:
        return super().available and self._eintrag() is not None

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        for _n, k2 in self.coordinator.steller:   # wie MotorScharf: ein Steller-Motor kann ihn stellen
            self.async_on_remove(k2.async_add_listener(self.async_write_ha_state))

    async def async_will_remove_from_hass(self) -> None:
        await super().async_will_remove_from_hass()
        self._da.discard(self._n)   # entfernt: stellt ihn spaeter wieder jemand, kommt er zurueck

    def _scharf(self) -> bool | None:
        w = (self._eintrag() or {}).get('scharf')
        return w if isinstance(w, bool) else None

    def _stellt(self) -> bool | None:
        L = stellt_namen(self.coordinator)
        return None if L is None else self._n in L

    @property
    def is_on(self) -> bool | None:
        w = self._scharf()
        return False if w and self._stellt() is False else w

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        e = self._eintrag() or {}
        ka = e.get('kanal') if isinstance(e.get('kanal'), dict) else {}
        te = e.get('test') if isinstance(e.get('test'), dict) else {}
        am = e.get('an_moeglich')
        stt = (((self._schutz() or {}).get('selbsttest') or {}).get('stellwege') or {}).get(self._n)   # SELBSTTEST_GERAETE_V1 (e3212c, B5)
        stt = stt if isinstance(stt, dict) else {}
        sw = e.get('sperre_wirkt')   # SCHUTZ_V1 (Nachbesserung): false = Not-Aus/Abschalten erreicht diesen Akku nicht (Marke oder Freigabe fehlt)
        return {'stellweg': self._n, 'scharf': self._scharf(), 'stellt': self._stellt(), 'seit': e.get('seit'), 'von': e.get('von'), 'grund': e.get('grund'),
                'kanal_status': ohne_alter(ka.get('status')), 'kanal_steht_seit': steht_seit(ka.get('stand')), 'test_bis': te.get('gilt_bis'),
                'an_moeglich': am if isinstance(am, bool) else None, 'an_grund': e.get('an_grund'),
                'sperre_wirkt': sw if isinstance(sw, bool) else None, 'marker': e.get('marker'), 'freigabe': e.get('freigabe'),
                'selbsttest_status': stt.get('status'), 'selbsttest_grund': stt.get('grund')}


class SystemcheckProblem(BinarySensorEntity):
    """SYSTEMCHECK_V1 (Paket P2): an = der Waechter der App hat einen Befund ODER er meldet sich nicht (TOT wie der Melder); aus = frischer
    Stand ohne Befund; unbekannt = noch kein frischer Stand (Anlauf). Kein CoordinatorEntity (zeigt etwas, wenn der Motor schweigt). Nur lesend."""

    _attr_has_entity_name = False
    _attr_should_poll = False
    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _attr_translation_key = 'systemcheck'

    def __init__(self, m: Any) -> None:
        self._m = m
        self._attr_unique_id = 'motor_systemcheck_problem'
        self._attr_name = 'Systemcheck Problem'
        self.entity_id = 'binary_sensor.energiesteuerung_systemcheck'

    async def async_added_to_hass(self) -> None:
        self._m.hoerer.append(self.async_write_ha_state)
        self.async_on_remove(lambda: self._m.hoerer.remove(self.async_write_ha_state) if self.async_write_ha_state in self._m.hoerer else None)

    @property
    def is_on(self) -> bool | None:
        if self._m.tot():
            return True
        return bool(self._m.sicht()[0]) if self._m.frisch() else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        L = self._m.lage
        if self._m.tot():
            su = L.get('stand_um')   # STILLE_WERTE_V1: eine feste Uhrzeit, kein Alter
            g = 'die App bekommt keine Werte aus Home Assistant' if self._m.ohne_werte() else 'der W\u00e4chter meldet sich nicht (%s)' % (datetime.fromtimestamp(su).astimezone().strftime('letzter Stand %d.%m. %H:%M') if su else 'noch kein Stand')
        elif not self._m.frisch():
            g = L.get('grund') or self._m.fehler or 'noch kein frischer Stand des W\u00e4chters'
        else:
            g = ' \u00b7 '.join(self._m.sicht()[0]) or None
        return {'grund': g, 'wer_meldet': _melder.WER_TEXT.get(self._m.merk.get('wer'))}


class MotorSchweigt(BinarySensorEntity):
    """SCHUTZ_AUSSEN_V1 (e3212c, B4): an = der Motor schweigt mindestens AUSSEN_N_MIN Minuten (dann hat die Integration die Akkus mit HA-Stellgliedern
    auf den Normalzustand gestellt). Bewusst KEIN CoordinatorEntity: er muss gerade dann einen Wert haben, wenn der Motor tot ist."""

    _attr_has_entity_name = False
    _attr_should_poll = False
    _attr_icon = 'mdi:lan-disconnect'
    _attr_translation_key = 'schweigt'   # die Seite erkennt ihn daran (keine Kachel)

    def __init__(self, k: MotorKoordinator) -> None:
        self._w = k.aussen
        self._attr_unique_id = 'motor_schweigt'
        self._attr_name = 'Motor schweigt'
        self.entity_id = 'binary_sensor.energiesteuerung_motor_schweigt'

    async def async_added_to_hass(self) -> None:
        self._w.hoerer.append(self.async_write_ha_state)
        self.async_on_remove(lambda: self._w.hoerer.remove(self.async_write_ha_state) if self.async_write_ha_state in self._w.hoerer else None)
        for _n, k2 in self._w.k.steller:   # STELLER_STAND_V1 (GESICHT_V14): neu schreiben, sobald ein Steller-Motor neu abgefragt ist
            self.async_on_remove(k2.async_add_listener(self.async_write_ha_state))

    @property
    def is_on(self) -> bool:
        return self._w.schweigt()   # STELLER_MOTOR_V1 (e4512b): auch ein schweigender Steller-Motor; ohne steller = bool(an) wie vorher

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        a = self._w.attribute()
        if self._w.k.steller:   # STELLER_STAND_V1: Schutz-Stand je Steller-Motor (dieser Sensor ist immer verfuegbar); ohne Steller nicht (wie V13)
            a['steller_stand'] = [self._stand_seit(e) for e in steller_stand(self._w.k)]
        return a

    def _stand_seit(self, e: dict[str, Any]) -> dict[str, Any]:
        """STELLER_STAND_V1: stand_seit = seit wann der Stand dieses Steller-Motors unveraendert gilt (das Alter fuer die Seite; aendert sich nur mit
        dem Stand, nie je Abruf)."""
        from homeassistant.util import dt as dt_util
        merk = self.__dict__.setdefault('_stand_merk', {})
        sig = repr(sorted(e.items()))
        alt = merk.get(e.get('name'))
        if alt is None or alt[0] != sig:
            alt = (sig, dt_util.utcnow().isoformat())
            merk[e.get('name')] = alt
        return dict(e, stand_seit=alt[1])
