# -*- coding: ascii -*-
"""select.py -- EVCC_DIREKT_V1: nur die Auswahlen aus evcc zum Ansehen (evcc_ha.py, stellt nie etwas); ohne die Adresse von evcc laedt Home Assistant diese Datei nicht."""
from . import evcc_ha as _ev

PARALLEL_UPDATES = 0


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    _ev.anlegen(hass, entry, 'select', async_add_entities)
