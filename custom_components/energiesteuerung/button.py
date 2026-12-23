# -*- coding: ascii -*-
"""Gesicht (GESICHT_V20 ANMELDEN_V1, 15.12.2026, Paket 13; GESICHT_V8 SCHUTZ_V1, e3212a): der Knopf 'Not-Aus' (button.energiesteuerung_not_aus) -- fuer jeden im Haus (Nutzer 24.11.; BEREINIGT_V1). Druck = POST
/api/v1/not_aus an den Motor ueber gesicht.schutz_befehl (derselbe Weg wie das Kommando energiesteuerung/not_aus); von = Name des Nutzers, der
gedrueckt hat, sonst 'Knopf'. Aufheben kann nur ein Admin auf der Seite. Motor tot -> nicht verfuegbar (CoordinatorEntity).
WP_ANHALTEN_V1 (GESICHT_V11, e3412c): dazu der Knopf "W\u00e4rmepumpe anhalten" (button.energiesteuerung_wp_anhalten, jeder) -- derselbe Weg mit
bereich wp und der Rolle des Nutzers (Admin, sonst Nutzer); wieder nach Plan nur ein Admin auf der Seite.
ANMELDEN_V1 (GESICHT_V20, Vertrag BAU2B_V1 par. 3 und 6): je Geraet, das der Motor mit modus start_planen fuehrt, zwei Knoepfe "<Name> anmelden" und
"<Name> abmelden" (button.energiesteuerung_anmelden_<id> / _abmelden_<id>, jeder Nutzer) -- Druck = POST /api/v1/anmeldung {stellweg, an, von} ueber
gesicht.motor_befehl (nur der Hauptmotor). Neue Geraete entstehen beim naechsten Abruf (Hoerer am Koordinator) wie die Sensoren je Geraet.
Schalter ANMELDEN (Rueckweg sed ... False: nur die zwei Knoepfe wie V19).
HAUSHALT_START_V1 SOFORT_V1 (GESICHT_V26): die Knoepfe auch fuer modus fernstart (Start ueber die Hersteller-App), dazu ein dritter Knopf
"<Name> jetzt starten" (button.energiesteuerung_sofort_<id>) = Anmeldung mit Frist in SOFORT_MIN Minuten (sofort_bis) -- der Treiber startet dann sofort.
Schalter SOFORT in gesicht.py (False: nur Anmelden/Abmelden)."""
from __future__ import annotations

import time
from typing import Any

from homeassistant.components.button import ButtonEntity
from homeassistant.core import callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import start_meldung as _start_meldung
from .gesicht import (PFAD_ANMELDUNG, PFAD_NOT_AUS, SOFORT, WP_UNBEKANNT, MotorKoordinator, SchutzEntity, geraet_name, geraet_planbar, geraete_liste,
                      koordinator, motor_befehl, nutzer_name, nutzer_rolle, schutz_befehl, sofort_bis, wp_bekannt, wp_body)

PARALLEL_UPDATES = 1
ANMELDEN = True   # ANMELDEN_V1 (Paket 13). Rueckweg: sed -i 's/^ANMELDEN = True/ANMELDEN = False/' button.py -- dann nur Not-Aus und WP anhalten


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    k = koordinator(hass, entry)
    async_add_entities([NotAusKnopf(k), WpAnhaltenKnopf(k)])   # WP_ANHALTEN_V1: + WpAnhaltenKnopf
    if not ANMELDEN:
        return
    bekannt: set[str] = set()   # ANMELDEN_V1: ids mit Knoepfen

    @callback
    def neue_geraete() -> None:
        L, _weg = geraete_liste(k.data)
        neu = [i for i, e in (L or {}).items() if i not in bekannt and geraet_planbar(e)]
        if neu:
            bekannt.update(neu)
            async_add_entities([AnmeldeKnopf(k, i, an, bekannt) for i in neu for an in (True, False)]
                               + ([AnmeldeKnopf(k, i, True, bekannt, sofort=True) for i in neu] if SOFORT else []))   # SOFORT_V1
    neue_geraete()
    entry.async_on_unload(k.async_add_listener(neue_geraete))
    await _start_meldung.einrichten(hass, entry, k)   # START_MELDUNG_V1: die App hat ein Geraet von sich aus uebernommen -> Handy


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


class AnmeldeKnopf(CoordinatorEntity[MotorKoordinator], ButtonEntity):
    """ANMELDEN_V1: Anmelden (an True) bzw. Abmelden (an False) eines Haushaltsgeraets mit modus start_planen -- POST /api/v1/anmeldung an den Hauptmotor.
    Jeder Nutzer (das Geraet laeuft ohne Anmeldung wie ohne Steuerung). Motor tot, Geraet weg oder nicht mehr start_planen: nicht verfuegbar."""

    _attr_has_entity_name = False

    def __init__(self, k: MotorKoordinator, gid: str, an: bool, bekannt: set[str], sofort: bool = False) -> None:
        super().__init__(k)
        self._gid = gid
        self._an = an
        self._sofort = bool(sofort and an)   # SOFORT_V1: nur als Anmelden
        self._bekannt = bekannt
        w = 'sofort' if self._sofort else ('anmelden' if an else 'abmelden')
        self._attr_unique_id = 'motor_%s_%s' % (w, gid)
        self.entity_id = 'button.energiesteuerung_%s_%s' % (w, gid)
        self._attr_icon = 'mdi:play-circle-outline' if self._sofort else ('mdi:calendar-clock' if an else 'mdi:calendar-remove')

    async def async_will_remove_from_hass(self) -> None:
        self._bekannt.discard(self._gid)

    def _e(self) -> dict[str, Any] | None:
        return (geraete_liste(self.coordinator.data)[0] or {}).get(self._gid)

    @property
    def available(self) -> bool:
        return super().available and geraet_planbar(self._e())

    @property
    def name(self) -> str:
        return '%s %s' % (geraet_name(self._e() or {}, self._gid), 'jetzt starten' if self._sofort else ('anmelden' if self._an else 'abmelden'))

    async def async_press(self) -> None:
        e = self._e()
        if not geraet_planbar(e):
            raise HomeAssistantError('Nicht angemeldet: das Ger\u00e4t wird gerade nicht nach Plan gestartet')
        von = await nutzer_name(self.hass, self._context.user_id if self._context is not None else None)
        body = {'stellweg': e['stellweg'], 'an': self._an, 'von': von}
        if self._sofort:   # SOFORT_V1: Frist in SOFORT_MIN Minuten -- der Treiber startet sofort
            body['fertig_bis'] = sofort_bis(time.time())
        res = await motor_befehl(self.hass, PFAD_ANMELDUNG, body)
        if res.get('ok') is False:
            raise HomeAssistantError('%s: %s' % ('Nicht angemeldet' if self._an else 'Nicht abgemeldet', res.get('grund') or res.get('fehler')))
