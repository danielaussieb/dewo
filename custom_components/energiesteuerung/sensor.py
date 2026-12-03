# -*- coding: ascii -*-
"""Gesicht (GESICHT_V1): Sensoren aus dem Motor -- Status, Heartbeat, Laeufe heute. Nur lesend."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity

from .gesicht import MotorEntity, MotorKoordinator, koordinator

PARALLEL_UPDATES = 0
# (Feld in leselauf, Schluessel, Name) -- Woerter fuer alle im Haus (REGELN 11.83), kein Fachwort
LAEUFE = (
    ('gleich', 'laeufe_gleich', 'Motor L\u00e4ufe heute wie geplant'),
    ('fehlt', 'laeufe_fehlt', 'Motor L\u00e4ufe heute ausgefallen'),
    ('extra', 'laeufe_extra', 'Motor L\u00e4ufe heute ungeplant'),
    ('ohne_beleg', 'laeufe_ohne_beleg', 'Motor L\u00e4ufe heute ohne Nachweis'),
)


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    k = koordinator(hass, entry)
    async_add_entities([MotorStatus(k), MotorHeartbeat(k)] + [MotorLaeufe(k, *x) for x in LAEUFE])


class MotorStatus(MotorEntity, SensorEntity):
    """OK / WARNUNG / FEHLER, wie der Motor es meldet; grund als Attribut."""

    _attr_icon = 'mdi:engine-outline'

    def __init__(self, k: MotorKoordinator) -> None:
        super().__init__(k, 'sensor', 'status', 'Motor')

    @property
    def native_value(self) -> str | None:
        w = self._feld('status')
        return w if isinstance(w, str) else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        sch = self._feld('scharf')
        return {'grund': self._feld('grund'), 'betrieb': self._feld('betrieb'), 'scharf': sch if isinstance(sch, bool) else None,
                'gestartet_um': self._feld('gestartet_um'), 'version': self._feld('version')}


class MotorHeartbeat(MotorEntity, SensorEntity):
    """Zeitpunkt der letzten Runde der Hauptschleife (herzschlag_um); das Alter rechnet die Anzeige aus der Uhr -- es haengt nicht daran,
    ob HA den Zustand neu schreibt (Zweitpruefer 4)."""

    _attr_device_class = SensorDeviceClass.TIMESTAMP

    def __init__(self, k: MotorKoordinator) -> None:
        super().__init__(k, 'sensor', 'heartbeat', 'Motor Heartbeat')

    @property
    def native_value(self) -> datetime | None:
        w = self._feld('herzschlag_um')
        try:
            t = datetime.fromisoformat(w) if isinstance(w, str) else None
        except ValueError:
            return None
        return t if t is not None and t.tzinfo is not None else None


class MotorLaeufe(MotorEntity, SensorEntity):
    """Ein Zaehler aus leselauf (heute)."""

    _attr_icon = 'mdi:counter'

    def __init__(self, k: MotorKoordinator, feld: str, schluessel: str, name: str) -> None:
        super().__init__(k, 'sensor', schluessel, name)
        self._f = feld

    @property
    def native_value(self) -> int | None:
        w = self._feld('leselauf', self._f)
        return w if isinstance(w, int) and not isinstance(w, bool) else None
