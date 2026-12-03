# -*- coding: ascii -*-
"""Gesicht (GESICHT_V8 SCHUTZ_V1, e3212a): der Knopf 'Not-Aus' (button.energiesteuerung_not_aus) -- fuer jeden im Haus (Nutzer 24.11.; BEREINIGT_V1). Druck = POST
/api/v1/not_aus an den Motor ueber gesicht.schutz_befehl (derselbe Weg wie das Kommando energiesteuerung/not_aus); von = Name des Nutzers, der
gedrueckt hat, sonst 'Knopf'. Aufheben kann nur ein Admin auf der Seite. Motor tot -> nicht verfuegbar (CoordinatorEntity)."""
from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.exceptions import HomeAssistantError

from .gesicht import PFAD_NOT_AUS, MotorKoordinator, SchutzEntity, koordinator, nutzer_name, schutz_befehl

PARALLEL_UPDATES = 1


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    async_add_entities([NotAusKnopf(koordinator(hass, entry))])


class NotAusKnopf(SchutzEntity, ButtonEntity):
    _attr_icon = 'mdi:alert-octagon'

    def __init__(self, k: MotorKoordinator) -> None:
        super().__init__(k, 'button', 'not_aus_knopf', 'Akku-Steuerung anhalten')   # ANHALTEN_V1 (e3212b): angezeigter Name
        self.entity_id = 'button.energiesteuerung_not_aus'

    async def async_press(self) -> None:
        von = await nutzer_name(self.hass, self._context.user_id if self._context is not None else None)
        res = await schutz_befehl(self.hass, PFAD_NOT_AUS, {'von': von})
        if res.get('ok') is False:
            raise HomeAssistantError('Akku-Steuerung nicht angehalten: %s' % res.get('grund'))
