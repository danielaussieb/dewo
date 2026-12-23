# -*- coding: ascii -*-
"""switch.py -- OHMPILOT_V1: nur "Leistung stellen" des direkt verbundenen Ohmpiloten (ohmpilot_ha.py); ohne ihn laedt Home Assistant diese Datei nicht."""
from . import ohmpilot_ha as _ohm

PARALLEL_UPDATES = 0


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    async_add_entities([_ohm.OhmSchalter(_ohm.holen(hass, entry), 'stellen', 'Leistung stellen')])
