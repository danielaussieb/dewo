# -*- coding: ascii -*-
"""Energiesteuerung (INTEGRATION_V24, 19.12.2026, 1.19.0, Paket 19 P2: IPROTOKOLL_V1 -- eigenes Protokoll der Integration unter
/config/energiesteuerung/protokoll/ und der Download "Protokoll herunterladen" fuer jeden angemeldeten Nutzer (protokoll.py); Schalter PROTOKOLL unten.
Vorher INTEGRATION_V21, 15.12.2026, Paket 13 Bau 2b: Optionen am Eintrag OPTIONEN_V1, Uebernehmen im Assistenten GERAET_UEBERNEHMEN_V1, Knoepfe Anmelden/Abmelden ANMELDEN_V1, NORMAL_AN_V1, manifest 1.15.0; INTEGRATION_V20, 03.12.2026, Buendel e3412c WP_ANHALTEN_V1 (Knopf und Sensor der Waermepumpe, Feld bereich an den zwei Not-Aus-Kommandos); V19 01.12.2026, Buendel e3312b REKONF_V1 + DIAGNOSE_V1; V18 e3212c SCHUTZ_AUSSEN_V1; V17 e3212a SCHUTZ_V1; V15 24.11.2026, Bauplan S3 Gesicht 1, Buendel e1712a): eine Integration fuer Einrichtung und Gesicht.

Einrichtung (config_flow.py, unveraendert INTEGRATION_V14): der Dialog schreibt nur einen Entwurf nach /config/energiesteuerung/.
Gesicht (gesicht.py, GESICHT_V1): liegt /config/energiesteuerung/motor.json mit der Adresse des Motors, liest der Eintrag den Motor
(nur GET, alle 30 s) und legt lesende Entities (sensor, binary_sensor) und die Seite 'Strom + Waerme' in der Seitenleiste an.
Kein Dienst, kein steuernder Sensor (Nutzer 24.11.: eine Integration; lesende Entities aus dem Motor erlaubt). Geschrieben wird nur die
Anordnung des Anlagenbilds (gesicht.py GESICHT_V4 ANORDNUNG_V1, nur Admin, /config/energiesteuerung/anordnung.json; Nutzer 25.11.). [BEREINIGT_V1]
Ohne motor.json ist alles wie in INTEGRATION_V14.
V17 SCHUTZ_V1 (gesicht.py GESICHT_V8, Nutzer 24.11./01.12.): Not-Aus (jeder) und "nach Plan" an/aus je Akku (nur Admin) gehen ueber den EINEN
Schreibweg an den Motor (POST mit Schluessel aus /config/energiesteuerung/.motor_schluessel); dazu die Plattform button (Knopf Not-Aus) und
lesende binary_sensor (Not-Aus, <Name> nach Plan). Kein Dienst, kein Schalter.
V18 SCHUTZ_AUSSEN_V1 (gesicht.py GESICHT_V9): schweigt der Motor 18 min, stellt die Integration einmal je Ausfall die Akkus mit HA-Stellgliedern
(Zusatzakku) auf den Grundzustand -- die einzige Stelle mit HA-Diensten (select.select_option, number.set_value); binary_sensor Motor schweigt;
dazu lesend energiesteuerung/lernen und der Selbsttest des Motors je Akku.
V19 REKONF_V1 + DIAGNOSE_V1 (e3312b): "Neu konfigurieren" am Eintrag (config_flow.async_step_reconfigure, derselbe Baum, vorbelegt aus dem Standort,
Ergebnis nur der Entwurf; rekonf.py), das Kommando energiesteuerung/aendern_vormerken (gesicht.py GESICHT_V10, nur Admin, nur im Speicher) fuer den
Knopf "Aendern ..." im Zahnrad-Fenster (anlagenbild.js ANLAGENBILD_V8), und "Diagnose herunterladen" (diagnostics.py, nur lesend, geschwaerzt).
"""
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.storage import Store

from . import evcc_ha as _evcc, gesicht as _gesicht, ohmpilot_ha as _ohmpilot, umbenannt as _umbenannt, urlaub as _urlaub, vorhaben as _vorhaben   # EVCC_DIREKT_V1, OHMPILOT_V1, UMBENANNT_V1, URLAUB_ALLE_V1, VORHABEN_V1

PROTOKOLL = True   # IPROTOKOLL_V1 (INTEGRATION_V24, 1.19.0). Rueckweg: sed -i 's/^PROTOKOLL = True/PROTOKOLL = False/' __init__.py
BLAETTERN = True   # BLAETTERN_V1 (E307). Rueckweg: sed -i 's/^BLAETTERN = True/BLAETTERN = False/' __init__.py

DOMAIN = 'energiesteuerung'
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    if entry.title == 'Energiesteuerung':   # DEWO_NAME_V1: bestehende Eintraege; ein selbst vergebener Name bleibt
        hass.config_entries.async_update_entry(entry, title='DEWO Energiesteuerung')
    if PROTOKOLL:   # IPROTOKOLL_V1: eigenes Protokoll und Download vor dem Gesicht (auch ohne Motor)
        from . import protokoll as _protokoll
        await _protokoll.einrichten(hass, entry, _gesicht.VERSION)
    await _ohmpilot.vorbereiten(hass, entry)   # OHMPILOT_V1: nur mit Eintrag in den Optionen
    await _evcc.vorbereiten(hass, entry)   # EVCC_DIREKT_V1: nur mit einer Adresse in den Optionen
    try:   # VORHABEN_V1: vor dem Gesicht, es laedt die Sensoren
        await _vorhaben.vorbereiten(hass)
    except Exception:   # noqa: BLE001
        _gesicht.LOGGER.exception('Vorhaben: nicht geladen')
    await _gesicht.einrichten(hass, entry)
    await _ohmpilot.starten(hass, entry)
    await _evcc.starten(hass, entry)
    try:   # URLAUB_ALLE_V1
        await _urlaub.starten(hass, entry)
    except Exception:   # noqa: BLE001
        _gesicht.LOGGER.exception('Urlaub: Felder nicht angelegt')
    try:   # UMBENANNT_V1
        await _umbenannt.starten(hass, entry)
    except Exception:   # noqa: BLE001
        _gesicht.LOGGER.exception('Umbenannt: nicht gestartet')
    try:   # UEBERNOMMEN_V1
        from . import uebernommen as _uebernommen
        await _uebernommen.starten(hass, entry)
    except Exception:   # noqa: BLE001
        _gesicht.LOGGER.exception('Uebernommen: nicht gestartet')
    try:   # MITZIEHEN_V1
        from . import mitziehen as _mitziehen
        await _mitziehen.starten(hass, entry)
    except Exception:   # noqa: BLE001
        _gesicht.LOGGER.exception('Mitziehen: nicht gestartet')
    try:   # FAHRTAG_V1
        from . import fahrtag as _fahrtag
        await _fahrtag.starten(hass, entry)
    except Exception:   # noqa: BLE001
        _gesicht.LOGGER.exception('Fahrtage: nicht gestartet')
    if BLAETTERN:   # BLAETTERN_V1: die Einrichtung als eigene Seite; scheitert sie, bleibt der Dialog von Home Assistant
        try:
            from . import einrichten as _einrichten
            _einrichten.anmelden(hass)
            await _einrichten.seite_anlegen(hass, entry)
        except Exception:   # noqa: BLE001
            _gesicht.LOGGER.exception('Einrichtungsseite nicht angelegt -- es gilt der Dialog')
    try:   # APP_HOLEN_V1
        from . import app_holen as _app_holen
        await _app_holen.starten(hass, entry)
    except Exception:   # noqa: BLE001
        _gesicht.LOGGER.exception('App holen: nicht gestartet')
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    if not await _ohmpilot.entladen(hass, entry):   # OHMPILOT_V1: zuerst die Heizleistung auf 0
        return False
    if not await _urlaub.entladen(hass, entry):   # URLAUB_ALLE_V1
        return False
    if not await _evcc.entladen(hass, entry):   # EVCC_DIREKT_V1
        return False
    if PROTOKOLL:   # IPROTOKOLL_V1
        from . import protokoll as _protokoll
        await _protokoll.entladen(hass)
    ok = await _gesicht.entladen(hass, entry)
    if ok:
        _vorhaben.entladen(hass)   # VORHABEN_V1
    return ok


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """STELLT_MERK_V1: mit dem letzten Eintrag geht auch, was der Schutz gemerkt hat -- sonst stellte ein spaeter neu angelegter Eintrag nach laengst vergangenen Werten."""
    try:   # HEIZEN_ERLAUBT_V1
        await _ohmpilot.entfernen(hass, entry)
    except Exception:   # noqa: BLE001
        _gesicht.LOGGER.exception('Ohmpilot: Sperre nicht geprueft')
    if any(e.entry_id != entry.entry_id for e in hass.config_entries.async_entries(DOMAIN)):
        return
    await _gesicht.vor_dem_loeschen(hass, entry)   # WEG_ZURUECK_V1, NUR_ZEIGEN_V1
    await Store(hass, _gesicht.PROFIL_STORE_FASSUNG, _gesicht.PROFIL_STORE).async_remove()
    await Store(hass, 1, _gesicht.GESEHEN_STORE).async_remove()   # GESEHEN_TEST_V1
    await _urlaub.entfernen(hass)   # URLAUB_ALLE_V1
    await _vorhaben.entfernen(hass)   # VORHABEN_V1
    await _umbenannt.entfernen(hass)   # UMBENANNT_V1
    from . import uebernommen as _uebernommen
    await _uebernommen.entfernen(hass)   # UEBERNOMMEN_V1
    from . import mitziehen as _mitziehen
    await _mitziehen.entfernen(hass)   # MITZIEHEN_V1
    from . import app_holen as _app_holen
    _app_holen.entfernen(hass)   # APP_HOLEN_V1
