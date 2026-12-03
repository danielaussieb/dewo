# -*- coding: ascii -*-
"""Gesicht (GESICHT_V8 SCHUTZ_V1, e3212a): der Knopf 'Not-Aus' (button.energiesteuerung_not_aus) -- fuer jeden im Haus (Nutzer 24.11.; BEREINIGT_V1). Druck = POST
/api/v1/not_aus an den Motor ueber gesicht.schutz_befehl (derselbe Weg wie das Kommando energiesteuerung/not_aus); von = Name des Nutzers, der
gedrueckt hat, sonst 'Knopf'. Aufheben kann nur ein Admin auf der Seite. Motor tot -> nicht verfuegbar (CoordinatorEntity).
WP_ANHALTEN_V1 (GESICHT_V11, e3412c): dazu der Knopf "W\u00e4rmepumpe anhalten" (button.energiesteuerung_wp_anhalten, jeder) -- derselbe Weg mit
bereich wp und der Rolle des Nutzers (Admin, sonst Nutzer); wieder nach Plan nur ein Admin auf der Seite."""
from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.exceptions import HomeAssistantError

from .gesicht import PFAD_NOT_AUS, WP_UNBEKANNT, MotorKoordinator, SchutzEntity, koordinator, nutzer_name, nutzer_rolle, schutz_befehl, wp_bekannt, wp_body

PARALLEL_UPDATES = 1


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    k = koordinator(hass, entry)
    async_add_entities([NotAusKnopf(k), WpAnhaltenKnopf(k)])   # WP_ANHALTEN_V1: + WpAnhaltenKnopf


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


class WpAnhaltenKnopf(SchutzEntity, ButtonEntity):
    """WP_ANHALTEN_V1: POST /api/v1/not_aus mit bereich wp an den Motor (der Verteiler plant die Waermepumpe dann aus)."""

    _attr_icon = 'mdi:heat-pump-outline'

    def __init__(self, k: MotorKoordinator) -> None:
        super().__init__(k, 'button', 'wp_anhalten_knopf', 'W\u00e4rmepumpe anhalten')
        self.entity_id = 'button.energiesteuerung_wp_anhalten'

    async def async_press(self) -> None:
        if not await wp_bekannt(self.hass):   # ein Motor ohne WP-Sperre hielte sonst den Akku an
            raise HomeAssistantError(WP_UNBEKANNT)
        u = self._context.user_id if self._context is not None else None
        res = await schutz_befehl(self.hass, PFAD_NOT_AUS, wp_body(await nutzer_name(self.hass, u), await nutzer_rolle(self.hass, u)))
        if res.get('ok') is False:
            raise HomeAssistantError('W\u00e4rmepumpe nicht angehalten: %s' % res.get('grund'))
