# -*- coding: ascii -*-
"""datetime.py -- URLAUB_ALLE_V1: nur "Urlaub ab" und "Urlaub bis" (urlaub.py); wo es die Helfer input_datetime.urlaub_* gibt, laedt Home Assistant diese Datei nicht."""
from . import urlaub as _urlaub

PARALLEL_UPDATES = 0


async def async_setup_entry(hass, entry, async_add_entities) -> None:
    async_add_entities(_urlaub.entities(hass))
