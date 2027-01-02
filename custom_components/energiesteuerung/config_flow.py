# -*- coding: ascii -*-
"""Einrichtung der Energiesteuerung (OPTIONEN_V1, 15.12.2026, Paket 13 Bau 2b: "Konfigurieren" am Eintrag = optionen.OptionenFlow (Geraete, Ziele,
Einstellungen), Schalter OPTIONEN; der Baum der Einrichtung unveraendert. Davor STELLEN_FRAGE_V1, 11.12.2026, Buendel e5912c, RESTPLAN Q1, kern KERN_HA_V12 aus EINRICHTUNG_V14, Kopie ANLAGE_V20,
Katalog V35: auf der Geraete-Seite die Frage, welche Einstellung am selben Geraet die Steuerung stellen soll (nie vorbelegt), je gewaehlter Einstellung
die Seite stellen mit Normalzustand und Ablauf; der Entwurf traegt den Stellweg am Geraet, gestellt wird hier nichts. DISCOVERY_V1, S5: die App "Energiesteuerung Motor" meldet sich per Supervisor-Discovery;
async_step_hassio merkt sich die Adresse http://<host>:<port> aus der Meldung, hassio_confirm fragt einmal, der Eintrag traegt
{adresse, quelle: app, version}; mit einem Eintrag (Einrichtung oder App) passiert nichts -- single_config_entry. Der Baum unveraendert.
INTEGRATION_V16, 24.11.2026, S4 Teil A, kern KERN_HA_V11 aus EINRICHTUNG_V13, Kopie ANLAGE_V19, Katalog V29:
auf Stufe 2 stehen neben den Stellweg-Fragen die Fragen ohne Rolle (art frage: Netzladen mit Vorgabe Nein und einem Satz Hinweis, je Stellglied der
zweite Schreiber nach 14a EnWG) -- ihr Schluessel ist ihre id (_schl), die Beschriftung Frage + Hinweis; der Abschluss nennt, was nicht scharf ist
(kern.abschluss_text). INTEGRATION_V14, 22.11.2026, EW10 Teil b, Buendel e1212c: Stufe 2 bietet die Steller aus einer Rechnung mit den Antworten
von Stufe 1 an (Marke STUFE1_NEU_V1, Schalter STUFE1_NEU -- Rueckweg: sed -i 's/^STUFE1_NEU = True/STUFE1_NEU = False/' .../config_flow.py, dann HA-Neustart);
die Seite Steuerung lehnt eine Wahl ab, mit der ein gewaehlter Steller nicht mehr im Angebot steht, z. B. die Stellglieder der Wallbox leeren, waehrend evcc
den Hausakku stellt (Fehler steller; Marke STELLER_FELD_V1, Schalter STELLER_FELD -- Rueckweg: sed -i 's/^STELLER_FELD = True/STELLER_FELD = False/'
.../config_flow.py, dann HA-Neustart); kern.py unveraendert KERN_HA_V10. INTEGRATION_V13, 22.11.2026, EW10 Teil a: jede Stellweg-Frage fragt, wer stellt (Auswahl und Texte aus kern.py, das
Angebot dort gerechnet; eine Antwort, die mit den anderen Antworten der Seite nicht geht, wird mit Fehler steller abgelehnt), die Angaben (Kennwerte
als Zahl: kern.angaben) stehen als Zahlenfelder auf der Werte-Seite ihres Platzes bzw. auf der Seite tarif nach den Werten, der Abschluss nennt in
Laiensprache, wer stellt, was angegeben ist, was fehlt, welche Vorlagen es hier nicht gibt und den Hinweis zu evcc (kern.abschluss_text);
INTEGRATION_V12, 24.11.2026, EW4 T1: die Werte einer Ziel-Frage zeigt der Dialog als Klartext aus dem
Katalog (entwurf.wert_anzeige, ziele.<name>.werte_anzeige), auch im Abschluss; INTEGRATION_V10, Nacht 10 Block N3: eine Entity, die schon als Geraet gewaehlt ist, traegt auf den Seiten danach keinen Wert
(schon_geraet, Fund Nacht 9 Nr. 6); INTEGRATION_V9, Nacht 10 Block N1: Texte fuer Laien -- Feldnamen aus dem Katalog-Feld anzeige (kern.anzeige),
Gruende als Klartext (kern.hinweis), Katalog-Kennungen in Befunden als Text (kern.klartext), im Abschluss nur die Werte des Standorts; INTEGRATION_V8, Nacht 9 Block N4: auf der Geraete-Seite nur Leistungen in W (sensor) und nie eine Entity, die schon
einen Wert traegt; im Abschluss die schweren Befunde zuerst und "... und n weitere"; INTEGRATION_V6, Nacht 9 Block N2: Waerme als Zweige -- je Waerme-Platz eine Seite waerme_<platz> (kern.WERTE);
im Abschluss zaehlt "von dir bestaetigt" nur Werte, die im Entwurf stehen; INTEGRATION_V5, Nacht 8 Block N2: Messen und Stellen getrennt -- die Frage "wird gesteuert?" je Stellweg mit Baustein
auf der Seite Stufe 2 neben seinem Platz (kern.stufe2), die Felder der Stellwege auf der Seite Steuerung (kern.werte_seiten, Schritt steuerung);
INTEGRATION_V4, Nacht 8 Block N1: nach Stufe 2 rechnet der Vorschlag mit den Antworten neu -- eine Rolle eines
verneinten Platzes nimmt keiner anderen mehr eine Vorbelegung weg; INTEGRATION_V3, Nacht 7 Block N1; V1 Block U9b) -- der Dialog als Baum (Nutzer 13.11. 17:44/17:50; BEREINIGT_V1):
Stufe 1 (fuenf Fragen, haeufig zuerst, dazu das Ziel) . Stufe 2 (nur unter Ja ihrer Stufe-1-Frage) . Werte je Gruppe (Strom, Speicher, Auto, Waerme,
Geraete, Umgebung -- nur Gruppen mit Ja, je Seite nur 'bitte pruefen' und Pflicht ohne Wert; die sicher erkannten zaehlen nur) . Abschluss (pruefe,
Vorzeichen).

Der Baum, die Seiten und der Entwurf kommen aus kern.py (Kopie der Funktionen von werkzeug/einrichtung.py: BAUM, baum, werte_seiten, entwurf_bauen --
eine Wahrheit, kein zweiter Baum hier); diese Datei bildet nur ab. Zustaende und Registry direkt aus hass. Schreibt am Ende NUR /config/energiesteuerung/
anlage_entwurf.json (Marke "entwurf": true) und einrichtung_bericht.txt; legt keinen Sensor, Schalter oder Dienst an. Uebernommen wird der Entwurf nie
hier: auf LXC 107 liest einrichtung.py --holen ihn, Uebernehmen ist ein eigener Block.
GERAET_ASSISTENT_V1 (14.12.2026, Paket 12): am Eintrag der Knopf "Geraet hinzufuegen" -- ein Config-Subentry-Flow (geraet_flow.GeraetFlow); er schreibt
nur /config/energiesteuerung/geraete_entwurf/<id>.json und legt keinen Subentry an. Die Einrichtung hier ist unveraendert.
"""
from __future__ import annotations

import asyncio
import base64
import functools
import json
import os
import re
import time
from datetime import timedelta

import voluptuous as vol

from homeassistant.config_entries import SOURCE_RECONFIGURE, ConfigEntry, ConfigFlow, ConfigFlowResult, ConfigSubentryFlow, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import selector
from homeassistant.helpers.service_info.hassio import HassioServiceInfo

from . import app_holen as _app_holen   # APP_HOLEN_V1
from . import evcc_ha as _evcc   # EVCC_DIREKT_V1
from . import geraete as _geraete
from . import kacheln as _kacheln, kern as _kern
from . import rekonf as _rekonf   # REKONF_V1
from . import verbrauch as _verbrauch   # VERBRAUCH_FRAGE_V1
from . import preis_aktion as _preis_aktion   # PREIS_GLEICH_V1
from .basis import preis_quelle as _preis_quelle, pv_quelle as _pv_quelle   # noqa: F401 -- basis.norm laedt sie sonst erst beim ersten Preis, mitten in der Ereignisschleife
from .geraet_flow import SUBENTRY_TYP, GeraetFlow, mit_eingabe   # EINGABE_BLEIBT_V1; GERAET_ASSISTENT_V1
from .optionen import OptionenFlow   # OPTIONEN_V1
from .entwurf import (DATEI_BERICHT, DATEI_ENTWURF, DOMAIN, INTEGRATION_VERSION, ORDNER, _anzeige, _gefunden,
                      schluessel_zu, schreiben, wert_anzeige)
from .gesicht import ANZEIGE_DATEI, anzeige_lesen   # REKONF_V1: der Standort, wie das Gesicht ihn liest (nur lesen)
from .gesicht import anlage_da as _anlage_da, boerse_holen as _boerse_holen, prognose_holen as _prognose_holen, standort_holen as _standort_holen   # REKONF_HEUTE_V1: heutige Angaben, Steller und Netzladen (GET standort, nur lesen)
from .gesicht import entwurf_lesen as _entwurf_lesen   # REKONF_ENTWURF_V1 (nur lesen, wie anzeige_lesen)

AUTO_EVCC = True   # AUTO_EVCC_V1 (27.12.2026): wer eine Wallbox ohne evcc angibt, erfaehrt, dass evcc das Laden uebernimmt und wie man es einrichtet; Rueckweg False (dann fragt die Seite nur, wo Werte fehlen)
EVCC_LINKS = {'anleitung': 'https://docs.evcc.io/de/installation/home-assistant', 'zugang': 'https://docs.evcc.io/de/sponsorship'}
NEUSTART = True   # NEUSTART_V1 (21.12.2026, Echtfall zweiter Standort): Einrichtung nur mit dem Code, der zu den Texten passt; Rueckweg False


async def neustart_noetig(hass):
    """NEUSTART_V1: nach einem Update ohne Neustart laeuft der alte Code, das Frontend liest aber schon die neuen Texte -- fehlt dem alten Code ein
    Platzhalter, zeigt die Seite MISSING_VALUE statt der Frage. -> (geladen, auf der Platte), wenn die Fassung, mit der HA die Integration geladen
    hat, nicht die von manifest.json ist; sonst (und bei jedem Lesefehler) None. Liest nur, im Executor."""
    if not NEUSTART:
        return None
    try:
        from homeassistant.loader import async_get_integration
        from homeassistant.util.json import load_json
        geladen = str((await async_get_integration(hass, DOMAIN)).version)
        M = await hass.async_add_executor_job(load_json, os.path.join(os.path.dirname(__file__), 'manifest.json'))
        neu = str(M.get('version')) if isinstance(M, dict) else ''
    except Exception:   # noqa: BLE001 -- die Pruefung haelt nie eine Einrichtung auf
        return None
    return (geladen, neu) if neu and geladen not in ('', 'None') and geladen != neu else None


REKONF_ENTWURF = True   # REKONF_ENTWURF_V1 (19.12.2026): Neu konfigurieren belegt aus dem gesendeten Entwurf vor, wenn er neuer ist; Rueckweg False

GERAETE = 'Ger\u00e4te mit Leistungsmessung'
STEUERN_SPAETER = True   # STEUERN_SPAETER_V1 (22.12.2026): "davon schaltbar" und "Stellen" auf der Geraete-Seite fragt die Einrichtung nicht mehr -- weder Plan noch Treiber lesen es. Wer
# ein gemessenes Geraet steuern will, richtet das unter Konfigurieren, Geraete ein (GERAET_AN_V1). Rueckweg: sed -i 's/^STEUERN_SPAETER = True/STEUERN_SPAETER = False/' config_flow.py
SCHALTBAR = 'davon schaltbar (Schalter am selben Ger\u00e4t)'
STELLEN = _kern.STELLEN_TEXT   # STELLEN_FRAGE_V1: die Beschriftung kommt aus dem Kern (eine Stelle)
STELLEN_NORMAL = 'Normalzustand (gilt, wenn die App nichts anderes plant)'
STELLEN_ABLAUF = 'Ablauf in Sekunden (danach geht ein gestellter Wert von selbst zur\u00fcck)'
PFLICHT = ' (Pflicht)'
PFLICHT_SATZ = '\u201e(Pflicht)\u201c muss gef\u00fcllt sein, der Rest ist freiwillig. Hinter jeder Auswahl steht ihr Wert jetzt.'   # PFLICHT_LIVE_V1; KURZ_V1 kuerzer


def _pflicht_sichtbar(e):
    """PFLICHT_LIVE_V1 (19.12.2026, Nutzer 22:19: Pflichtfelder als solche erkennbar): Pflicht laut Katalog und ohne Ersatz (ersatz_eintrag, ersatz_kennwert,
    pflicht_mit_platz: dort entscheidet erst der Rest des Standorts) -- sonst darf das Feld leer bleiben."""
    return bool(e.get('pflicht', True)) and not any(x in e for x in ('ersatz_eintrag', 'ersatz_kennwert', 'pflicht_mit_platz'))


NUR_PFLICHT = True   # NUR_PFLICHT_V1 (20.12.2026, Nutzer 18:50: die Ersteinrichtung fragt nur, was wirklich Pflicht ist, der Rest optional unter Konfigurieren): bei der Einrichtung
#   nur Pflicht-Felder (_pflicht_sichtbar) und Pflicht-Angaben (kern.ANGABEN_PFLICHT); freiwillige Felder behalten still ihren Vorschlag (wie ein Weiter ohne Aenderung), der Abschluss nennt sie. Rueckweg False
BILD_FELD = 'Stimmt das so?'   # HAUSBILD_V1: die Feldnamen der Seiten bild, bild_falsch, bild_fehlt
FALSCH_FELD = 'Was stimmt nicht?'
FEHLT_NAME, FEHLT_WAS, FEHLT_ALT = 'Was fehlt?', 'Was macht es?', 'Schon eingetragen'
FEHLT_ARTEN = (('haus', 'Es heizt das ganze Haus mit'), ('raum', 'Es heizt nur einen Raum'), ('dusche', 'Es macht das Warmwasser warm'), ('strom', 'Es hat nur mit Strom zu tun'))
GRIFFE = True   # GRIFFE_EINRICHTUNG_V1 (21.12.2026, vor der Generalprobe): Hausakku und Waermepumpe ueber die Entities ihrer Integration -- nach den Werte-Seiten
# je Stellweg mit Steller ha_profil zwei Seiten: griffe (je Aufgabe eine Einstellung, Vorschlaege oben) und griffe_wert (der Wert je Einstellung), gepr\u00fcft mit
# kern.griff_befund wie PLAUSIBEL_V1 (hart nie, weich einmal). Neu konfigurieren belegt aus dem Standort des Motors vor (GET standort griffe). Rueckweg False
GRIFF_TITEL = {'hausakku': '\U0001F50B Hausakku \u00fcber Home Assistant', 'sg_ready': '\u2668\ufe0f W\u00e4rmepumpe \u00fcber Home Assistant'}
RECHNER_AUS = ' F\u00e4llt der Rechner mit Home Assistant aus, w\u00e4hrend sie gesperrt ist, bleibt sie gesperrt, bis er wieder l\u00e4uft oder du sie am Ger\u00e4t selbst einschaltest.'   # RECHNER_AUS_V1 (1.1.2027, Nr. 18)
GRIFF_TEXT = {'hausakku': 'Womit l\u00e4sst sich dein Akku in Home Assistant bremsen? W\u00e4hle mindestens ein Feld. Was es nicht gibt, bleibt leer.\n\n- **Stoppen:** ein Schalter, eine Betriebsart oder eine Zahl, die auf 0 geht\n- **Begrenzen:** eine Zahl in Watt, Ampere oder Prozent\n- **Betriebsart:** nur, wenn die anderen Einstellungen sonst nicht wirken (zum Beispiel \u201eFernsteuerung\u201c)',
              'sg_ready': 'Womit heizt die W\u00e4rmepumpe mehr, wenn genug Solarstrom da ist? Zum Beispiel mit ihrem SG-Ready-Schalter oder einer h\u00f6heren Soll-Temperatur.\n\n**Sperren** braucht es nur, wenn sie nie Netzstrom nehmen darf: am besten ihr Ein/Aus-Schalter oder eine Betriebsart wie \u201eAus\u201c. Ein SG-Ready-Schalter kann das nicht. Bleibt das Feld leer, regelt sie sich selbst, solange die App nicht anhebt.' + RECHNER_AUS}
RELAIS_TITEL = '\u2668\ufe0f W\u00e4rmepumpe \u00fcber SG Ready'   # SG_RELAIS_V1
RELAIS_SEITE = ('Welches Relais schaltet den SG-Ready-Eingang der W\u00e4rmepumpe? Ist genug Solarstrom da, schaltet die App es ein und die W\u00e4rmepumpe heizt mehr. Sonst bleibt es aus und sie regelt sich selbst.\n\n'
                'Sperren kann dieses Relais sie nicht. Daf\u00fcr braucht es ein zweites.' + RECHNER_AUS)
RELAIS_NIE = ' Deine W\u00e4rmepumpe soll nie Netzstrom nehmen, darum braucht die App es hier.'
RELAIS_KEINS = ('\n\n**In Home Assistant gibt es noch keinen passenden Schalter.** Richte das Relais zuerst dort ein und w\u00e4hle es sp\u00e4ter unter \u201eKonfigurieren\u201c. '
                'Bis dahin alles leer lassen und zweimal auf den Knopf unten, dann plant die App die W\u00e4rmepumpe nur.')
RELAIS_WERT = {'anheben': 'In welcher Stellung soll sie mehr heizen?', 'sperren': 'In welcher Stellung ist sie gesperrt?'}
GRIFF_LEISTUNG_TEXT = '\n\n**Leistung vorgeben:** nur, wenn sie ihre Leistung stufenlos \u00e4ndern kann. Dann l\u00e4uft sie so stark, wie gerade Solarstrom da ist. Gemeint ist der Strom, den sie aufnimmt, nicht ihre Heizleistung.'   # WP_LEISTUNG_V1: nur, wenn es so eine Zahl gibt
GRIFF_NETZ_TEXT = '\n- **Aus dem Netz laden:** die Ladeleistung. Eine Betriebsart nur, wenn dein Akku sie daf\u00fcr braucht'   # NETZLADEN_NUR_WECHSEL_V1: nur, wenn der Akku aus dem Netz laden darf
GRIFF_REZEPTE = True   # GRIFF_REZEPT_V1 (22.12.2026): ein bekannter Akku kommt fertig eingestellt (Seite griffe_rezept). Rueckweg: sed -i 's/^GRIFF_REZEPTE = True/GRIFF_REZEPTE = False/' config_flow.py
GRIFF_REZEPT_FELD = 'Wie soll die App ihn stellen?'
HINWEIS_WP = 'elektrische Leistung negativ'   # so nennt kern.vorzeichen den Fall


def hinweis_frage(name, h, dreht=True):
    """HINWEIS_KLAR_V1 (27.12.2026, Laien-Durchgang: "Stromaufnahme -1767 W: elektrische Leistung negativ, waehrend laeuft an" verstand niemand): die Frage zu einem
    Minus an der W\u00e4rmepumpe oder am Heizstab als Satz; None bei allen anderen Hinweisen. dreht: "Umkehren" steht zur Wahl."""
    if not str(h.get('text')).startswith(HINWEIS_WP):
        return None
    w = '{:,}'.format(abs(int(h['wert_w']))).replace(',', '.')
    return '%s steht auf minus %s W%s. Ein Verbrauch muss ein Plus sein. %s' % (name, w, ', obwohl das Ger\u00e4t l\u00e4uft' if 'laeuft' in str(h.get('text')) else '', 'Soll die App den Wert umkehren?' if dreht else 'Bitte pr\u00fcf den Sensor.')


GRIFF_REZEPT_WAHL = (('lassen', 'So lassen, wie es heute eingestellt ist'), ('fertig', 'Fertige Einstellung nehmen (empfohlen)'), ('ohne', 'Fertige Einstellung ohne Abschalten bei Rechnerausfall'), ('selbst', 'Selbst ausw\u00e4hlen'))
GRIFF_REZEPT_NENN = 'Nennleistung des Akkus in W (optional, zum Begrenzen)'
GRIFF_NICHTS = {'hausakku': '\n\nPasst nichts? Alles leer lassen und zweimal auf OK. Dann rechnet die App den Akku nur mit ein.'}
FELDER_KNAPP = True    # FELDER_KNAPP_V1: Neu konfigurieren zeigt keine leeren freiwilligen Felder. Rueckweg False
GRIFF_NEU_TEXT = 'Heute stellt die App das schon \u00fcber Home Assistant. Bitte die Einstellungen noch einmal w\u00e4hlen (die passenden stehen oben).'
GRIFF_LEER_TEXT = 'Heute stellt die App das schon \u00fcber Home Assistant. L\u00e4sst du alles leer, bleibt es so. Zum \u00c4ndern hier neu w\u00e4hlen.'   # GRIFF_LEER_BLEIBT_V1
GRIFF_WERT_FRAGE = {   # GRIFF_EINDEUTIG_V1 (30.12.2026, Nutzer: "solche Fragen \u00fcberfordern selbst mich"): je Aufgabe die Frage, die man am Ger\u00e4t beantworten kann
    'anheben': 'heizt sie mehr als sonst?', 'sperren': 'ist sie aus oder gesperrt?', 'halten': 'gibt der Akku keinen Strom ab?', 'nicht_laden': 'l\u00e4dt der Akku nicht?',
    'netzladen': 'l\u00e4dt er aus dem Netz?', 'dazu': 'folgt der Akku der App?'}
GRIFF_STROM_FRAGE = 'Hat die W\u00e4rmepumpe in dieser Stellung noch Strom?'   # FROST_STROM_V1 (1.1.2027, Nr. 29): ohne Strom kein Frostschutz. Rueckweg: GRIFF_STROM_FRAGE = ''
GRIFF_STROM_WAHL = [('ja', 'Ja, sie ist nur gesperrt'), ('nein', 'Nein, ihr Strom ist dann weg'), ('unklar', 'Wei\u00df ich nicht')]
GRIFF_SG_SATZ = 'die App schaltet ihn an, wenn genug Solarstrom da ist. Dann heizt die W\u00e4rmepumpe mehr. Sonst bleibt er aus'
GRIFF_RICHTUNG = (('plus', 'Plus l\u00e4dt den Akku'), ('minus', 'Minus l\u00e4dt den Akku'))   # GRIFF_MINUS_V1
GRIFF_WERT_TEXT = {'richtung': 'Plus oder Minus (steht in der Anleitung der Integration)', 'plus': 'um so viel anheben bzw. senken (\u00b1)', 'option': 'diese Einstellung', 'schalter': 'Schalter', 'einheit': 'Einheit der Leistung',
                   'aus': 'so sperrt die App sie', 'nenn_w': 'Nennleistung des Akkus in W (f\u00fcr %)', 'spannung_v': 'Spannung des Akkus in V (f\u00fcr A)', 'nenn_w_wp': 'so viel Strom nimmt sie bei 100 % (in W)'}
PLAUSIBEL = True     # PLAUSIBEL_V1 (20.12.2026, Nutzer 18:51: jeder Eintrag vor dem naechsten Schritt geprueft): kern.feld_befund je Feld beim Weiter -- hart nimmt das Feld nie, weich und leere Pflicht nach einem zweiten Weiter. Rueckweg False
GIBT_ES_NICHT = '__gibt_es_nicht__'   # PFLICHT_WAHL_V1 (20.12.2026, Pruefer: nicht ueberspringbar, aber ohne Sackgasse): eine Pflicht ohne Helfer verlangt eine Wahl -- eine Entity oder ausdruecklich "Gibt es bei mir nicht"
HELFER_ROLLEN = ('pv.heute_kwh', 'netz.w', 'akku.lade_w', 'akku.entlade_w')   # PLAUSIBEL_V1: fehlt eine dieser Pflichten, bietet der Schritt helfer danach einen HA-Helfer an
HELFER_FRAGE = True   # HELFER_FRAGE_V1 (19.12.2026): fehlt ein Pflichtwert, den ein HA-Helfer bilden kann, fragt der Dialog "Soll ich ihn anlegen?"; Rueckweg False
REKONF_HEUTE = True   # REKONF_HEUTE_V1 (21.12.2026, Nutzer: alles aus der Ersteinrichtung auch unter Konfigurieren): Neu konfigurieren zeigt heutige Angaben, Steller und Netzladen vorgewaehlt. Rueckweg: sed -i 's/^REKONF_HEUTE = True/REKONF_HEUTE = False/' config_flow.py
HEUTE_BLEIBT = True   # HEUTE_BLEIBT_V1 (22.12.2026): Neu konfigurieren haelt fest, was heute eingerichtet ist, auch wenn Home Assistant es gerade nicht kennt -- waehlbar, vorgewaehlt, gesagt. Rueckweg: sed -i 's/^HEUTE_BLEIBT = True/HEUTE_BLEIBT = False/' config_flow.py
VORWAHL_GEFUNDEN = True   # VORWAHL_GEFUNDEN_V1 (21.12.2026): Baum-Fragen und Helfer zeigen das Gefundene vorgewaehlt. Rueckweg: sed -i 's/^VORWAHL_GEFUNDEN = True/VORWAHL_GEFUNDEN = False/' config_flow.py
HELFER_DANACH = {'tag': '**Nicht dabei? Leer lassen:** Auf der n\u00e4chsten Seite machen wir ihn aus deinem Gesamtz\u00e4hler.', 'tag_wh': '**Nicht dabei? Leer lassen:** Auf der n\u00e4chsten Seite rechnen wir deinen Tagesz\u00e4hler in kWh um.',
                 'akku': '**Nicht dabei? Leer lassen:** Auf der n\u00e4chsten Seite teilen wir den einen Akku-Wert (mit Plus und Minus) in Laden und Entladen.'}   # HELFER_DIREKT_V1: netz.w sagt es in seiner Hilfe (NORM_HINWEIS)
H_TAG = 'Gesamtz\u00e4hler der PV'
H_AKKU = 'Akku-Wert mit Vorzeichen'
H_PLUS = 'Was hei\u00dft Plus?'
H_NEIN = 'nein'
H_NEIN_E = 'nein_entladen'   # AKKU_RICHTUNG_V1: derselbe Wert steht bei Laden und bei Entladen und zeigt nur das Entladen
HELFER_ROLLE = {'tag': ('pv.heute_kwh',), 'tag_wh': ('pv.heute_kwh',), 'akku': ('akku.lade_w', 'akku.entlade_w'), 'netz': ('netz.w',)}   # HELFER_NEIN_V1 (22.12.2026, Nachmessung an einem fremden Haus)
H_TAG_WH = 'Tagesz\u00e4hler der PV in Wh'   # HELFER_V2: nur Tageszaehler in Wh da -> umrechnen in kWh
H_BEZUG = 'Netzbezug (W)'   # HELFER_V2: Netz-Leistung aus Bezug minus Einspeisung
H_EINSP = 'Einspeisung (W)'
_H_TAGWORT = re.compile(r'heute|today|daily|\bday\b|(?<![a-z])tag|yieldday|energy_day')
_H_BEZUG = re.compile(r'bezug|bezogen|aus.dem.(?:strom)?netz|import|consum|purchas|absorb|from.grid|netzbezug')
_H_EINSP = re.compile(r'einspeis|eingespeis|r(?:\u00fc|ue?)ck.?(?:speis|liefer)|(?<![a-z])return|inject|export|feed|suppl|to.grid|sold')
NETZ_PAARE = (('bezug', 'einspeisung'), ('bezugsleistung', 'einspeiseleistung'), ('import', 'export'), ('from_grid', 'to_grid'), ('absorbed', 'supplied'), ('purchased', 'sold'),
              ('import', 'feed_in'), ('consumption', 'feed_in'), ('consumption', 'export'), ('consumption', 'production'), ('consumed', 'produced'), ('delivered', 'returned'))   # NETZ_PAAR_V1: Bezug, Einspeisung im Namen
NETZ_ALLEIN = ('return', 'returned', 'production', 'produced')   # NETZ_PAAR_V1: nur die Einspeisung traegt das Wort ("..._power", "..._power_production")
_H_NICHT_NETZ = re.compile(r'pv|solar(?!man|net)|photovolt|heat|w(?:\u00e4|ae)rmepumpe|(?<![a-z])wp(?![a-z])|batter|akku|hot.?water|wallbox|charg|generator')   # NETZ_PAAR_V1
_H_ERZEUGER = re.compile(r'inverter|wechselrichter|envoy|enphase|microinverter|solarnet')   # NETZ_PAAR_V1: "production" heisst dort die PV
_H_NETZ = re.compile(r'netz|grid|smart.?meter|zaehler|meter|em\b|3em|(?<![a-z0-9])p1(?![0-9])|dsmr|slimmelezer|pulse')   # P1 = die Kundenschnittstelle des Stromzaehlers (NL, BE, LU)
_H_PV = re.compile(r'pv|solar|photovoltai|wechselrichter|inverter|erzeugung|production|yield|ertrag|generation')
_H_NICHT_PV = re.compile(r'berschuss|surplus|eigen.?nutz|self.?(?:use|suffic)|ins.netz|wallbox|import|export|einspeis|bezug|feed|(?:to|from).grid|consum|verbrauch|purchas|sold|charg|(?<![a-z])load|(?<![a-z])(?:ent|be|ge)?lad(?:en|ung|e)|batter|akku|therm|heat|w.rme|bought|(?<![a-z])(?:buy|sell|eps)(?![a-z])|absorb|metering|(?<![a-z])loss|verlust|eigenbedarf|back.?up'
                          # HELFER_WORTE_V1 (vierter Pruefer 22.12.2026): so uebersetzt Home Assistant Bezug und Einspeisung ins Deutsche, dazu die Namen, die Menschen vergeben
                          r'|bezogen|eingespeis|r(?:\u00fc|ue?)ck.?(?:speis|liefer)|(?<![a-z])return|inject|verkauf|netzabgabe|selbst.?genutz|(?<![a-z])(?:an|in|ins|aus).(?:das.|dem.)?(?:strom)?netz(?!werk)|to.the.grid'
                          r'|(?<![a-z])net(?:to)?.?(?:energy.produc|energieerzeug)')   # HELFER_GERAET_V1: so heisst kein Zaehler der Erzeugung, auch nicht am Wechselrichter
_H_PV_KLAR = re.compile(r'pv|solar(?!.?net|man)|photovoltai|erzeug|produc|yield|ertrag|generat')   # nennt die Erzeugung selbst, nicht nur das Geraet ("Inverter Total energy")
_H_PV_ANDERS = re.compile(r'grid|netz|meter|z(?:\u00e4|ae)hler|(?<![a-z])(?:haus|home|user)(?!.?(?:inverter|wechselrichter))')   # ohne ein klares Wort daneben zaehlt das etwas anderes (Gartenhaus, "Home Inverter" nicht)
_H_PV_WORT = re.compile(r'(?<![a-z])(?<!my.)(?<!my)(?:pv|solar(?!.?net|man)|photovoltai)')   # nennt die PV beim Namen; my-PV ist ein Hersteller von Heizstaeben
_H_BALKON = re.compile(r'balkon.?(?:kraft|pv|solar|modul|anlage)|(?:pv|solar|photovoltaik|module?).{0,3}balkon|(?<![a-z])(?:bkw|mini.?pv)(?![a-z])|stecker.?solar|solarbank|opendtu|(?<![a-z])ahoy')   # BALKON_V1: zaehlt eine PV, neben einer groesseren aber nur ihren Teil
_H_AKKU = re.compile(r'batter|akku|speicher')
_H_WEG = re.compile(r'prognose|forecast|vorhersage|estimated|gesch.tzt|heute|today|daily|\bday\b|(?<![a-z])tag|monat|month|jahr|year|woche|week')   # ZWEIT_V1: 'tag' nur am Wortanfang (nicht Montage), 'day' als Wort
_H_SPLIT = re.compile(r'entlad|discharg|lad|charg')   # ZWEIT_V1: 'lad' auch mitten im Wort (Akkuladeleistung)
_H_NICHT_AKKU = re.compile(r'puffer|warmwasser|wasserspeicher|w.rmespeicher|schichtspeicher|kombispeicher|brauchwasser|trinkwasser|boiler|heizstab|heizpatrone|heater|heating|buffer|tank'   # ZWEIT_V1: ein Waermespeicher ist kein Akku
                           r'|(?<![a-z])(?:car|ev|vehicle|(?:e.?)?auto)(?![a-z])|evse|wallbox|wattpilot|ladepunkt|loadpoint|ladestation|charging.station|fahrzeug|consum|verbrauch|stored'   # AKKU_KW_V1, AKKU_RICHTUNG_V1: das Auto
                           r'|(?:batter(?:y|ie)|akku|speicher|storage)[ _.-]+(?!zu[ _.-]?hause)(?:to|zu[mr]?|into|in[ _.-]+(?:das|the)|ins)[ _.-]+[a-z]'   # ... "Battery to grid"
                           r'|(?<![a-z])(?<!plug[ _.-])(?:from|aus|vom|von|to|into|in|zu|zum|zur|f(?:\u00fc|ue?)r)[ _.-]+(?:de[mnr][ _.-]+|the[ _.-]+)?(?:batter|akku|hausakku|speicher|storage)')   # ... und ein Teilstrom ("Home consumption from battery") sind nicht, was der Akku gerade tut
_H_AKKU_SOLL = re.compile(r'(?<![a-z])(?:maximum|minimum|rated|nominal|limit|set.?point|target|soll\w*|grenze)(?![a-z])|nennleist|maximal|minimal|begrenz|(?<![a-z])max[ _.-]*(?:lade|entlade|charg|discharg|power|leistung)')   # AKKU_KW_V1: das Typenschild oder eine Grenze; geprueft ohne den Namen des Geraets
_H_AKKU_MAX = re.compile(r'(?<![a-z])(?:max|min)(?![a-z])')   # AKKU_RICHTUNG_V1: heisst auch manches Geraet so ("Delta 2 Max")
_H_AKKU_BEIDE = re.compile(r'(?:lade|laden|ladung|charge|charging)\W{0,3}_?(?:und|and)?[ _/-]*(?:entlad|discharg)|(?:entlad\w*|discharg\w*)[ _/-]*(?:und|and)?[ _/-]*(?:lad|charg)')   # nennt beide Richtungen
_H_EINWEG = re.compile(r'(?<![a-z])(in(?=[ _.-]*(?:$|power|leistung|[0-9(/&+]|out|und|and))|out|input|output|import|export|eingang|ausgang|eingangsleistung|ausgangsleistung|aufnahme|abgabe|abgabeleistung|bezug|einspeisung|einspeiseleistung|entnahme)(?![a-z])')   # AKKU_RICHTUNG_V1: klingt nach einer Richtung ("Battery Power In"), nicht "Leistung in W"
_H_AKKU_GERAET = re.compile(r'pv|solar|photovoltai|netz|grid|(?<![a-z])(?:last|load|haus|home|eps|input|eingang|generator|backup|ac.?in|l[123]|phase|string|mppt|schedule|available|verf\w*)(?![a-z])')   # AKKU_RICHTUNG_V1: am Geraet des Akkus, aber nicht er
_H_EIN_AUS = re.compile(r'(?<![a-z])ein(?:gangs?)?[ _.-]*(?:/|und|&|_)[ _.-]*aus')   # "Ein-/Ausgangsleistung"
_H_RAUM = re.compile(r'(?:heating|boiler|heiz(?:ungs)?|tank)[ _.-]*(?:room|raum|keller)')   # AKKU_RICHTUNG_V1: nur der Ort des Akkus
_H_GESAMT = re.compile(r'gesamt|(?<![a-z])(?:total|sum|summe)(?![a-z])')
_H_SEIT = re.compile(r'gesamt|(?<![a-z])total(?![a-z])|life.?time|all.?time|seit.(?:inbetriebnahme|start|beginn)')
_H_HEUTIG = re.compile(r'heutig|t(?:\u00e4|ae)glich|(?<![a-z])day[ _.-]?energy|(?<![a-z])e[ _.-]?day(?![a-z])')   # GESAMT_TAG_V1: neben _H_TAGWORT
_H_NEBEN = re.compile(r'garage|carport|gartenhaus|schuppen|scheune')   # der Zaehler nennt einen Nebenbau: neben der ganzen Anlage nur ein Teil


def doppelt_gegen(wahl, hier, feld):
    """DOPPELT_V1/ZWEIT_V1, rein: die Entities, die eine Einzel-Rolle dieser Seite nicht nehmen darf -- die Einzel-Wahl anderer Rollen MIT Feld
    (eine still zugeordnete oder eine vorgemerkte Rolle eines weggefallenen Platzes laesst sich nirgends loesen)."""
    return {v for kk, v in (wahl or {}).items() if kk not in hier and kk in feld and isinstance(v, str) and v}


PREIS_PAAR = ('preis.jetzt_eur_kwh', _kern.PREIS_ROLLE)   # PREIS_PAAR_V1 (25.12.2026, Echtfall zweiter Standort): ein Preis-Sensor zeigt den Preis von jetzt und traegt oft auch die Reihe


KESSEL_PAAR = ('heizkessel.brennt', 'heizkessel.ww_laedt')   # LADEWEG_V2


def preis_paar(k, x, wahl):
    """PREIS_PAAR_V1, rein: darf die Rolle k die Entity x nehmen, obwohl sie schon gewaehlt ist? Ja, wenn k ein Strompreis ist und nur der andere Strompreis sie traegt.
    LADEWEG_V2: ebenso der Text, mit dem ein Heizkessel sagt, ob er heizt und ob fuer das Warmwasser."""
    if k in KESSEL_PAAR and str(x).startswith('sensor.'):
        return all(kk in KESSEL_PAAR for kk, v in (wahl or {}).items() if v == x)
    return k in PREIS_PAAR and all(kk in PREIS_PAAR for kk, v in (wahl or {}).items() if v == x)


def _entwurf_wartet(entwurf_um, uebernommen_um):
    """REKONF_ENTWURF_V1, rein: Zeit (Text) des gesendeten Entwurfs, wenn er nach der letzten Uebernahme kam -- dann hat ihn niemand uebernommen --, sonst None.
    entwurf_um = Zeit der Datei (Sekunden), uebernommen_um = Zeit der App (ISO, GET standort); ohne sie laesst sich nichts sagen."""
    from datetime import datetime
    try:
        u = datetime.fromisoformat(uebernommen_um)
        e = datetime.fromtimestamp(float(entwurf_um), u.tzinfo)
    except (TypeError, ValueError, OverflowError, OSError):
        return None
    return e.strftime('%d.%m.%Y, %H:%M Uhr') if (e - u).total_seconds() > 1 else None


def still_frei(wahl, hier, feld, gewaehlt):
    """ZWEIT_V1, rein: die Rollen ohne Feld, deren Entity der Mensch hier fuer eine Einzel-Rolle gewaehlt hat -> [rolle] (sie werden frei)."""
    return [kk for kk, v in (wahl or {}).items() if kk not in hier and kk not in feld and isinstance(v, str) and v in gewaehlt]


def _h_text(z, eid):
    return ('%s %s' % (eid, (z.get('attributes') or {}).get('friendly_name') or '')).lower()


PLUS_VERLAUF = True   # PLUS_VERLAUF_V1 (Paket 24): das Vorzeichen des Akku-Werts aus dem Verlauf (Ladestand steigt, wenn er laedt). Rueckweg: sed -i 's/^PLUS_VERLAUF = True/PLUS_VERLAUF = False/' config_flow.py
PLUS_STUNDEN = 48
MINUS_W = -50.0          # AKKU_RICHTUNG_V1: erst darunter zeigt ein Akku-Wert sicher beide Richtungen
PLUS_MIN_W = 100.0       # schwaechere Leistung zaehlt nicht (Rauschen, Eigenverbrauch)
PLUS_MIN_STUECKE = 3     # so viele Abschnitte mit Aenderung des Ladestands mindestens
PLUS_ANTEIL = 0.8        # so viele davon muessen dasselbe sagen


def plus_aus_verlauf(leistung, ladestand, faktor=1.0):
    """PLUS_VERLAUF_V1, rein: [(t, W)] des Akku-Werts und [(t, %)] des Ladestands (Zeit in s, aufsteigend) -> 'laden' | 'entladen' | None (unklar).
    Je Abschnitt zwischen zwei Aenderungen des Ladestands: das zeitgewichtete Mittel der Leistung darin; steigt der Ladestand bei Plus, heisst
    Plus Laden. Nur ein Wert, der im Verlauf beide Vorzeichen zeigt, hat ueberhaupt eine Richtung: wer nie ins Minus geht, zeigt vielleicht nur das Laden. Entschieden wird nur mit genug Abschnitten und klarer Mehrheit. AKKU_KW_V1: faktor macht aus dem Wert Watt."""
    P = sorted((float(t), float(w) * faktor) for t, w in leistung if isinstance(t, (int, float)) and isinstance(w, (int, float)) and w == w)
    S = sorted((float(t), float(v)) for t, v in ladestand if isinstance(t, (int, float)) and isinstance(v, (int, float)) and v == v)
    if len(P) < 2 or len(S) < 2 or max(w for _t, w in P) < PLUS_MIN_W or min(w for _t, w in P) > -PLUS_MIN_W:
        return None

    def mittel(a, b):
        s_, d_ = 0.0, 0.0
        for i, (t, w) in enumerate(P):
            t2 = P[i + 1][0] if i + 1 < len(P) else b
            lo, hi = max(t, a), min(t2, b)
            if hi > lo:
                s_ += w * (hi - lo); d_ += hi - lo
        return s_ / d_ if d_ > 0 else None
    laden = entladen = 0
    for (t1, v1), (t2, v2) in zip(S, S[1:]):
        if v2 == v1 or t2 <= t1:
            continue
        m = mittel(t1, t2)
        if m is None or abs(m) < PLUS_MIN_W:
            continue
        if (m > 0) == (v2 > v1):
            laden += 1
        else:
            entladen += 1
    n = laden + entladen
    if n < PLUS_MIN_STUECKE:
        return None
    if laden >= PLUS_ANTEIL * n:
        return 'laden'
    if entladen >= PLUS_ANTEIL * n:
        return 'entladen'
    return None


def netz_paar(Z, eid):
    """NETZ_PAAR_V1 (22.12.2026, P1-Zaehler, Tibber Pulse, SMA, Sungrow ...), rein: eid ist dem Namen nach der Bezug oder die Einspeisung, und derselbe Zaehler hat daneben das
    andere -> (Bezug, Einspeisung, klar) oder None. klar: beide Namen sagen es; sonst traegt nur die Einspeisung ein Wort. Ein Minus an einem der beiden heisst: kein solches Paar."""
    def geht(b, e, zaehler):
        for x in (b, e):
            z = Z.get(x)
            if b == e or not isinstance(z, dict) or (z.get('attributes') or {}).get('unit_of_measurement') not in ('W', 'kW'):
                return False
            try:
                if float(z.get('state')) < 0:
                    return False
            except (TypeError, ValueError):
                pass   # gerade kein Wert: der Name zaehlt
        n = ' '.join(_h_text(Z[x], x) for x in (b, e))
        return not _H_NICHT_NETZ.search(n) and (not zaehler or (bool(_H_NETZ.search(n)) and not _H_ERZEUGER.search(n)))
    if not isinstance(eid, str) or not eid.startswith('sensor.'):
        return None
    for b, e in NETZ_PAARE:
        for x in ((eid, eid.replace(b, e)) if b in eid else None, (eid.replace(e, b), eid) if e in eid else None):
            if x and geht(x[0], x[1], b in ('consumption', 'consumed', 'delivered')):
                return x[0], x[1], True
    for w in NETZ_ALLEIN:
        L = [(eid.replace(a, b), eid) for a, b in (('_' + w, ''), (w + '_', '')) if a in eid]
        L += [(eid, y) for y in (eid + '_' + w, eid.replace('power', 'power_' + w), eid.replace('power', w + '_power'))]
        for x in L:
            if geht(x[0], x[1], True):
                return x[0], x[1], False
    return None


def _am_geraet(G, eid):
    return (((G or {}).get('entities') or {}).get(eid) or {}).get('geraet')


def _netzzaehler(Z, G):
    """HELFER_GERAET_V2 (Pruefer 22.12.2026: DSMR, Tibber und der Messstellenbetreiber nennen die Einspeisung "production"), rein: die Geraete, die Bezug zaehlen und weder
    eine PV noch einen Wechselrichter nennen -> {Geraet}"""
    N = {}
    for eid, z in (Z or {}).items():
        g = _am_geraet(G, eid) if isinstance(eid, str) and eid.startswith('sensor.') and isinstance(z, dict) else None
        if g is not None:
            N.setdefault(g, [((((G or {}).get('geraete') or {}).get(g) or {}).get('name') or '').lower()]).append(_h_text(z, eid))
    return {g for g, T in N.items() if any(_H_BEZUG.search(t) or 'verbrauch' in t or 'usage' in t for t in T[1:]) and not any(_H_PV_WORT.search(t) or _H_ERZEUGER.search(t) or _H_BALKON.search(t) for t in T)}


async def plus_lesen(hass, Z, quellen, soc):
    """PLUS_VERLAUF_V1: der Verlauf (Recorder, nur lesend) der Quellen und des Ladestands -> {quelle: laden|entladen|None}. Ohne Ladestand,
    ohne Recorder oder bei jedem Fehler None je Quelle (dann bleibt die Frage)."""
    R = {q: None for q in quellen}
    if not isinstance(soc, str) or not soc:
        return R
    try:
        from datetime import timedelta
        from homeassistant.components.recorder import get_instance, history
        from homeassistant.util import dt as dt_util
        ende = dt_util.utcnow()
        ids = [soc] + list(quellen)
        V = await get_instance(hass).async_add_executor_job(
            lambda: history.get_significant_states(hass, ende - timedelta(hours=PLUS_STUNDEN), ende, ids, significant_changes_only=False))

        def reihe(e):
            out = []
            for st in V.get(e) or []:
                try:
                    out.append((st.last_changed.timestamp(), float(st.state)))
                except (TypeError, ValueError, AttributeError):
                    continue
            return out
        S = reihe(soc)
        for q in quellen:
            R[q] = plus_aus_verlauf(reihe(q), S, 1000.0 if ((Z.get(q) or {}).get('attributes') or {}).get('unit_of_measurement') == 'kW' else 1.0)
    except Exception as x:   # noqa: BLE001 -- ohne Verlauf bleibt die Frage, nie still falsch
        import logging
        logging.getLogger(__name__).info('Einrichtung: Vorzeichen des Akku-Werts aus dem Verlauf nicht lesbar (%s) -- die Frage bleibt', type(x).__name__)
    return R


def _teile(z, eid, *dazu):
    """AKKU_RICHTUNG_V1: Kennung und Name einzeln -- aneinander wuerde aus "..._power_in" und "Battery ..." ein "in Battery"."""
    return [_H_RAUM.sub(' ', x.lower()) for x in (str(eid).split('.', 1)[-1], str((z.get('attributes') or {}).get('friendly_name') or '')) + dazu if x]


def _einweg(*T):
    """AKKU_RICHTUNG_V1, rein: klingt einer der Texte (Kennung, Name) nach genau einer Richtung? "Input/Output" nennt beide."""
    N = [set(_H_EINWEG.findall(x)) for x in T]
    return any(N) and not any(len(x) > 1 for x in N) and not any(_H_EIN_AUS.search(x) for x in T)


def _akku_wert(Z, G, eid, soc=None):
    """AKKU_RICHTUNG_V1 (22.12.2026), rein: ist eid die Leistung des Hausakkus mit Plus und Minus? -> 'ja' (sein Name sagt es) | 'vielleicht' (nur sein Geraet sagt es, oder "Max" im
    Namen kann das Typenschild sein: angeboten, nie vorgewaehlt) | None. Der Name des Geraets zaehlt fuer "Akku", nicht fuer "Max" oder "Home"."""
    z = Z.get(eid) or {}
    if (z.get('attributes') or {}).get('unit_of_measurement') not in ('W', 'kW'):
        return None
    g = _am_geraet(G, eid)
    gn = str((((G or {}).get('geraete') or {}).get(g) or {}).get('name') or '').lower().strip()
    t = _h_text(z, eid)
    ohne, teile = t, _teile(z, eid)
    for x in (gn, re.sub(r'[^a-z0-9]+', '_', gn).strip('_')) if len(gn) > 2 else ():
        ohne, teile = ohne.replace(x, ' '), [y.replace(x, ' ') for y in teile]
    voll = t + ' ' + gn
    if any(_H_NICHT_AKKU.search(x) for x in _teile(z, eid, gn)) or _H_WEG.search(ohne) or _H_AKKU_SOLL.search(ohne) or (_H_SPLIT.search(ohne) and not _H_AKKU_BEIDE.search(ohne)):
        return None
    if not _H_AKKU.search(voll):
        return 'vielleicht' if g is not None and g == _am_geraet(G, soc) and not _H_AKKU_GERAET.search(ohne) and not _H_AKKU_MAX.search(ohne) else None
    if _H_AKKU_MAX.search(ohne):
        return None if gn and gn in t else 'vielleicht'
    return 'vielleicht' if _einweg(*teile) else 'ja'


def _wert_zahl(Z, eid):
    """Der Wert jetzt als Zahl; 0, wo keine steht."""
    try:
        w = float((Z.get(eid) or {}).get('state'))
        return w if abs(w) < 1e12 else 0.0
    except (TypeError, ValueError):
        return 0.0


HK_GERAET = {'heizkurve': 'Die App verstellt die Heizkurve \u00fcber das Ger\u00e4t, das du daf\u00fcr eingerichtet hast, und braucht den Wert nicht.'}
FUEHLER_REIHE = (('puffer.oben_c', 'puffer.mitte_c', 'puffer.unten_c'), ('ww.oben_c', 'ww.unten_c'))   # FUEHLER_REIHE_V1: von oben nach unten im selben Speicher


def reihe_falsch(KAT, Z, wahl, hier):
    """FUEHLER_REIHE_V1 (23.12.2026): im Speicher liegt warmes Wasser oben. Zeigt ein hoeherer Fuehler jetzt ueber 5 Grad weniger als ein tieferer, sind sie wohl vertauscht ->
    [(Rolle oben, Entity, Rolle unten, Entity, Satz)], nur Paare mit einer Rolle aus hier. Ohne Zahl oder mit zwei Einheiten kein Urteil."""
    def zahl(k):
        z = Z.get(wahl.get(k)) if isinstance(wahl.get(k), str) else None
        try:
            return float(z['state']), (z.get('attributes') or {}).get('unit_of_measurement')
        except (TypeError, ValueError, KeyError):
            return None
    P = []
    for L in FUEHLER_REIHE:
        W = {k: zahl(k) for k in L}
        D = [(W[u][0] - W[o][0], o, u) for i, o in enumerate(L) for u in L[i + 1:] if {o, u} & set(hier) and W[o] and W[u] and W[o][1] == W[u][1] and W[o][0] < W[u][0] - (9 if '\u00b0F' in str(W[o][1]) else 5)]
        if D:   # je Speicher ein Satz: das Paar, das am weitesten auseinander liegt
            _d, o, u = max(D)
            P.append((o, wahl[o], u, wahl[u], '%s ist gerade k\u00e4lter (%s) als %s (%s). Sind die beiden vertauscht?' % (
                _kern.anzeige(KAT, o), _wert_jetzt(Z, wahl[o]), _kern.anzeige(KAT, u), _wert_jetzt(Z, wahl[u]))))
    return P


def _im_minus(Z, eid):
    """AKKU_RICHTUNG_V1: steht der Wert klar im Minus? Ein paar Watt darunter zeigt auch ein Sensor nur fuer das Laden (Katalog: Bereich ab -50 W)."""
    return _wert_zahl(Z, eid) * (1000.0 if ((Z.get(eid) or {}).get('attributes') or {}).get('unit_of_measurement') == 'kW' else 1.0) < MINUS_W


def _akku_teil(Z, eid, gewaehlt=False):
    """AKKU_RICHTUNG_V1, rein: nennt der Name Laden oder Entladen des Hausakkus als Leistung? gewaehlt: der Mensch hat ihn fuer den Akku genommen, dann muss er den Akku nicht nennen."""
    z = Z.get(eid) or {}
    t = _h_text(z, eid) if isinstance(eid, str) else ''
    return (z.get('attributes') or {}).get('unit_of_measurement') in ('W', 'kW') and (gewaehlt or bool(_H_AKKU.search(t))) and bool(_H_SPLIT.search(t) or _einweg(*_teile(z, eid))) and not (_H_AKKU_BEIDE.search(t) or any(_H_NICHT_AKKU.search(x) for x in _teile(z, eid)) or _H_WEG.search(t) or _H_AKKU_SOLL.search(t))


def helfer_quellen(Z, wahl, art, G=None):
    """HELFER_FRAGE_V1, rein: die Quellen, aus denen ein Helfer den fehlenden Wert bildet -> [entity], die wahrscheinlichste zuerst (evcc vorn).
    art 'tag': Gesamtzaehler der PV (kWh/Wh, total_increasing oder total, Zahl, Name nennt PV, kein Tages-/Prognose-Wort);
    art 'akku': Akku-Leistung mit Vorzeichen (_akku_wert; nennt kein Name den Akku, was an seinem Geraet eine Leistung ist). Schon gewaehlte Entities nie.
    G (Geraete-Auszug): HELFER_GERAET_V1 -- fuer 'tag' und 'tag_wh' zuerst die Zaehler am Geraet der PV-Leistung; nennt dort keiner die Erzeugung, auch die ohne ein solches Wort
    ("Total energy"), nur nie vorgewaehlt (_helfer_sicher). An einem Netzzaehler oder der Waermepumpe nur, was die PV ausdruecklich nennt (dort ist "Total production" die Einspeisung oder Waerme)."""
    schon = {v for k, v in (wahl or {}).items() if k != 'akku.w_evcc' and isinstance(v, str) and v}   # HELFER_V2: nur Einzel-Rollen sperren (ein Tageszaehler in der Liste je Wechselrichter bleibt Quelle)   # ZWEIT_V1: der evcc-Akkuwert ist die beste Quelle zum Teilen
    if art == 'akku':   # AKKU_KOSTEN_V1: der Ausgang des Wechselrichters und die PV stehen in Listen; an seinem Geraet waeren sie sonst "vielleicht" der Akku
        schon |= {x for w in (wahl or {}).values() if isinstance(w, list) for x in w}
    L = []
    am = lambda *rollen: {_am_geraet(G, x) for r, w in (wahl or {}).items() if r.startswith(rollen) for x in (w if isinstance(w, list) else [w]) if isinstance(x, str)} - {None}
    dort = am('pv.w') if art in ('tag', 'tag_wh') else set()
    fremd = (am('netz.w', 'wp.') | _netzzaehler(Z, G)) - dort if art in ('tag', 'tag_wh') else set()
    zahl = lambda z: re.fullmatch(r'-?\d+(\.\d+)?', str((z or {}).get('state')) if isinstance(z, dict) else '') is not None
    akku_ = {e: _akku_wert(Z, G, e, (wahl or {}).get('akku.soc')) if e not in schon and zahl(z) else None for e, z in (Z or {}).items() if isinstance(e, str) and e.startswith('sensor.')} if art == 'akku' else {}
    dazu = {p[1 if art == 'einsp' else 0] for p in (netz_paar(Z, e) for e in Z or {}) if p} if art in ('bezug', 'einsp') else set()   # NETZ_PAAR_V1
    for eid, z in sorted((Z or {}).items()):
        if not isinstance(eid, str) or not eid.startswith('sensor.') or eid in schon or not isinstance(z, dict):
            continue
        at = z.get('attributes') or {}
        try:
            float(z.get('state'))
        except (TypeError, ValueError):
            continue
        t = _h_text(z, eid)
        g_ = _am_geraet(G, eid)
        pv_ = bool(_H_BALKON.search(t) or (re.search(r'(?<![a-z])(?:pv|solar|photovoltai)', t) if g_ in fremd else _H_PV.search(t) or g_ in dort)) and not _H_NICHT_PV.search(t) and bool(_H_PV_KLAR.search(t) or not _H_PV_ANDERS.search(t))
        if art == 'tag':
            if at.get('unit_of_measurement') not in ('kWh', 'Wh') or at.get('state_class') not in ('total_increasing', 'total') or not pv_ or _H_WEG.search(t):
                continue
        elif art == 'tag_wh':   # HELFER_V2: schon ein Tageszaehler, nur in Wh (Fronius energy_day, Hoymiles YieldDay)
            if at.get('unit_of_measurement') != 'Wh' or not pv_ or not _H_TAGWORT.search(t) or re.search(r'prognose|forecast|vorhersage|estimated|gesch.tzt', t):
                continue
        elif art in ('bezug', 'einsp'):   # HELFER_V2: zwei positive Netz-Werte in W
            if at.get('unit_of_measurement') not in (('W', 'kW') if _kern.NORM_WAHL else ('W',)) or not (eid in dazu or ((_H_BEZUG if art == 'bezug' else _H_EINSP).search(t) and _H_NETZ.search(t))) or _H_WEG.search(t):
                continue
        elif art == 'akku':
            if akku_[eid] is None or (akku_[eid] != 'ja' and 'ja' in akku_.values() and not _H_AKKU.search(t)):
                continue
        else:
            return []
        L.append(eid)
    klar = lambda e: bool(_H_PV_KLAR.search(_h_text(Z[e], e)))
    if dort and any(klar(e) and _am_geraet(G, e) in dort for e in L):
        L = [e for e in L if klar(e) or e.startswith('sensor.evcc_')]
    L.sort(key=lambda e: (not e.startswith('sensor.evcc_'), _am_geraet(G, e) not in dort, art == 'akku' and (akku_[e] != 'ja', not _H_GESAMT.search(_h_text(Z[e], e))), e))
    return L[:10]


def _hk_stellt(st):
    """HK_EHRLICH_V1, rein: stellt ein eingerichtetes Ger\u00e4t der App die Heizkurve (GET standort)?"""
    return 'heizkurve' in (st.get('geraet_heil') or ()) or (st.get('steller') or {}).get('heizkurve') == 'ha_profil'


def app_kann(st):
    """KANN_V1, rein: GET standort -> {was die laufende App kann}. Ohne Antwort alles: dann prueft erst das Uebernehmen."""
    return {x for x in st.get('kann') or () if isinstance(x, str)} if st.get('ok') else {'preis_zeiten', 'liste_norm', 'hausregeln', 'dach_name', 'pv_wr', 'dach_mess', 'wr_akku', 'kessel_ww', 'heizpause', 'nachladen_grenzen', 'griff_minus'}


def eigener_regler(hass, KAT):
    """HAUS_REGELN_V1: gibt es in diesem Home Assistant den eigenen Regler fuer die Raumtemperatur? Der Plan liest dann nur ihn (fuer ihn zaehlt auch einer, der gerade nichts meldet)."""
    e = ((KAT.get('eintraege') or {}).get('regler.haus_mittel_normal_c') or {}).get('eid')
    return bool(e) and hass.states.get(e) is not None


def regeln_kann(L, kann):
    """NACHLADEN_GRENZEN_V1, rein: die Regeln, die diese App annimmt -- eine aeltere kennt die Grenzen des Zusatzakkus nicht."""
    return [q for q in L if q['platz'] != 'zusatzakku' or 'nachladen_grenzen' in kann]


def nachladen_heute(angabe, st):
    """NACHLADEN_GRENZEN_V1, rein: die Angaben, dazu die Schutzgrenze aus der frueheren Einstellung schutz_pct, wenn am Zusatzakku selbst keine steht (der Verteiler liest sie dann auch)."""
    w = next((x.get('wert') for x in (st or {}).get('einstellungen') or () if isinstance(x, dict) and x.get('id') == 'schutz_pct' and x.get('quelle') == 'app'), None)
    return dict(angabe, **{'zusatzakku.schutz_pct': w}) if w is not None and (angabe or {}).get('zusatzakku.schutz_pct') is None else angabe


# ---------------------------------------------------------------- HAUS_REGELN_V1: die Seite "Das gilt in deinem Haus", in der Einrichtung und unter Konfigurieren dieselbe
def _regel_wahl(q):
    W = [(_kern._zahl_text(x), t) for x, t in q['wahl'][2]]
    v = q['heute']
    return W + ([(_kern._zahl_text(v), 'Wie heute: %s %s' % (_kern._zahl_text(v), 'Minuten' if q['einheit'] == 'min' else q['einheit']))] if v is not None and _kern._zahl_text(v) not in [x for x, _t in W] else [])


def zeit_felder(ruhe, selbst, pause):
    """HAUS_REGELN_V1, HEIZPAUSE_V1, rein: die Zeiten, nach denen die Seite fragt -> [{wo, feld, heute, hilfe, text}]. ruhe, pause: Fenster von heute oder None (nicht gefragt)."""
    return ([{'wo': _kern.RUHE, 'feld': _kern.RUHE_FELD, 'heute': ruhe, 'hilfe': _kern.RUHE_HILFE + ('. ' + _kern.RUHE_SELBST if selbst else ''), 'text': 'Ruhezeiten der W\u00e4rmepumpe'}] if ruhe is not None else []) + (
        [{'wo': _kern.PAUSE, 'feld': _kern.PAUSE_FELD, 'heute': pause, 'hilfe': _kern.PAUSE_HILFE, 'text': 'Heizpause im Haus'}] if pause is not None else [])


def regeln_schema(L, ZF):
    """L: kern.haus_regeln, ZF: zeit_felder. Jedes Feld traegt, was gilt."""
    S = {}
    for q in L:
        vor = {'suggested_value': _kern._zahl_text(q['gilt']) if q['wahl'] else q['gilt']} if q['gilt'] is not None else None
        S[vol.Optional(_kern.angabe_name(q), description=vor)] = selector.SelectSelector(selector.SelectSelectorConfig(
            options=[selector.SelectOptionDict(value=x, label=t) for x, t in _regel_wahl(q)], mode=selector.SelectSelectorMode.LIST)) if q['wahl'] else selector.NumberSelector(
                selector.NumberSelectorConfig(mode=selector.NumberSelectorMode.BOX, step='any'))   # ohne min/max: ausserhalb lehnt regeln_lesen mit Klartext ab
    for z in ZF:
        S[vol.Optional(z['feld'], description={'suggested_value': _kern.ruhe_text(z['heute'])} if z['heute'] else None)] = selector.TextSelector()
    return S


def regeln_hilfe(L, ZF):
    """-> je Feld eine Zeile."""
    Z = ['- **%s**: %s' % (_kern.angabe_name(q), _kern.angabe_hilfe(q, q['gilt'] is None)) for q in L if not q['wahl']]
    return '\n'.join(Z + ['- **%s**: %s.' % (z['feld'], z['hilfe']) for z in ZF])


def regeln_lesen(KAT, antworten, L, ZF, eingabe, angabe, bestaetigt, art='bereich'):
    """-> ({platz.kennwert: Zahl | None (geleert)}, {wo: Fenster} (nur gefragte), {Feld: Fehler}, [Satz]). Nur, was sich gegen das Gezeigte aendert. Aendert sich die Wunschtemperatur,
    gilt auch die untere Grenze so, wie sie dasteht. bestaetigt: Menge, was nach einer Nachfrage noch einmal kam."""
    W, FZ, fehler, saetze = {}, {}, {}, []
    for q in L:
        name, k = _kern.angabe_name(q), '%s.%s' % (q['platz'], q['kennwert'])
        w = eingabe.get(name)
        if q['wahl'] and isinstance(w, str) and w:
            w = next((x for x in [x for x, _t in q['wahl'][2]] + [q['heute']] if x is not None and _kern._zahl_text(x) == w), w)
        if isinstance(w, float) and w.is_integer():
            w = int(w)
        if w in (None, ''):
            if q['heute'] is not None:
                W[k] = None
        elif _kern.angabe_fehler(KAT, q['platz'], q['kennwert'], w):
            fehler[name] = art
        elif w != q['gilt'] or (q['kennwert'] == 'raum_min_c' and q['heute'] is None and W.get('haus.raum_soll_c') is not None) or (
                q['platz'] == 'zusatzakku' and q['heute'] is None and W.get('zusatzakku.schutz_pct') is not None):   # NACHLADEN_GRENZEN_V1: auch sie gelten, wie sie dastehen
            W[k] = w
    da = {k_: w_ for k_, w_ in dict(angabe, **W).items() if w_ is not None}
    for q in L:
        name, k = _kern.angabe_name(q), '%s.%s' % (q['platz'], q['kennwert'])
        t = _kern.angabe_weich(antworten, q['platz'], q['kennwert'], W[k], da) if name not in fehler and W.get(k) is not None else None
        if t and ('regel', k, W[k]) not in bestaetigt:
            bestaetigt.add(('regel', k, W[k]))
            fehler[name] = 'plausibel_weich'
            if not any(s.endswith(': %s.' % t) for s in saetze):   # Wunsch und Grenze sagen dasselbe: einmal
                saetze.append('%s: %s.' % (_kern.angabe_name(q).split(' (')[0].rstrip('?'), t))
    for z in ZF:
        feld, F = z['feld'], _kern.ruhe_lesen(eingabe.get(z['feld']))
        t = _kern.ruhe_weich(F, z['wo']) if F else None
        if F is None:
            fehler[feld], F = 'zeitfenster', z['heute']
        elif _kern.ruhe_zu_viel(F):
            fehler[feld] = 'ruhe_ganz' if z['wo'] == _kern.RUHE else 'pause_ganz'
        elif t and F != z['heute'] and ('regel', z['wo'], _kern.ruhe_text(F)) not in bestaetigt:
            bestaetigt.add(('regel', z['wo'], _kern.ruhe_text(F)))
            fehler[feld] = 'plausibel_weich'
            saetze.append('%s: %s.' % (feld.split(' (')[0].rstrip('?'), t))
        FZ[z['wo']] = F
    return W, FZ, fehler, saetze


def ort_da(hass):
    """ORT_STATUS_V1: kennt Home Assistant den Ort des Hauses? Wie ortVon in einrichten.js: 0/0 heisst nicht eingetragen."""
    a, b = hass.config.latitude, hass.config.longitude
    return isinstance(a, (int, float)) and isinstance(b, (int, float)) and bool(a or b)


def _vorwahl_text(n):
    """Leser: "noch 3 offen" stand auf der Seite, waehrend man sie beantwortete, und stimmte dann nicht mehr. Gezaehlt wird, was ohne Vorwahl dasteht; das bleibt wahr."""
    return 'ohne Vorwahl: %d %s' % (n, 'Frage' if n == 1 else 'Fragen') if n else '\u00fcberall ist schon etwas vorgew\u00e4hlt'


def _heisst(Z, x):
    """NAME_STATT_KENNUNG_V1: der Name in Anfuehrungszeichen; hat der Wert keinen, die Kennung."""
    n = ((Z.get(x) or {}).get('attributes') or {}).get('friendly_name') or _rekonf.name_eigen(x)
    return '\u201e%s\u201c' % n if n else str(x)


def mit_name(Z, x, t):
    """NAME_STATT_KENNUNG_V1: beginnt der Satz t mit der Kennung x, steht dort der Name."""
    return _heisst(Z, x) + t[len(str(x)):] if x and str(t).startswith((str(x) + ' ', str(x) + ':')) else t


def befund(KAT, k, w, Z, kann):
    """kern.feld_befund, dazu LISTE_NORM_V1: eine Liste in kW nimmt eine aeltere App nicht an. NAME_STATT_KENNUNG_V1: der Mensch hat im Feld den Namen gewaehlt, also nennt ihn auch der Satz."""
    B = _kern.feld_befund(KAT, k, w, Z)
    if (KAT['eintraege'].get(k) or {}).get('liste') and kann is not None and 'liste_norm' not in kann and not any(b[0] in _kern.FELD_HART for b in B) and _kern.rollen_form(KAT, Z, k, w)[1]:
        B = B + [('einheit', x, '%s misst nicht in %s. Umrechnen kann das erst eine neuere App. Bitte zuerst die App \u201eDEWO Energiesteuerung\u201c aktualisieren oder das Feld leer lassen' % (
            x, KAT['eintraege'][k].get('einheit'))) for x in _rekonf.liste(w)[:1]]
    return [(a, x, mit_name(Z, x, t)) for a, x, t in B]


def zusammen_label(Z, x):
    """AKKU_MEHRERE_V1: eine Quelle oder mehrere (mit + verbunden) in der Auswahl."""
    return 'Zusammen: %s' % ' + '.join(_anzeige(Z, y) for y in x.split('+')) if '+' in x else _wahl_label(Z, x)


def akku_mehrere(Z, G, L, soc=None):
    """AKKU_MEHRERE_V1 (23.12.2026, Pruefbericht B11), rein: stehen in L mehrere Akkus derselben Bauart nebeneinander ("battery_1_power", "battery_2_power"), die zusammen den ganzen
    Hausakku ergeben? -> ihre Kennungen mit + verbunden oder None. Nie, wenn es ihre Summe schon gibt, und nie bei Phasen."""
    if any(_H_GESAMT.search(_h_text(Z.get(x) or {}, x)) for x in L):
        return None
    N = {}
    for x in L:
        if _akku_wert(Z, G, x, soc) == 'ja' and not x.startswith('sensor.evcc_') and not re.search(r'phase|(?<![a-z])l[123](?![0-9a-z])', _h_text(Z.get(x) or {}, x)):
            N.setdefault(re.sub(r'\d+', '#', x), []).append(x)
    for x in [y for y in N if '#' not in y]:   # das zweite baugleiche Geraet nennt Home Assistant "..._2", das erste traegt keine Nummer
        zw = N.get(x + '_#') or []
        if zw and {y[len(x) + 1:] for y in zw} == {str(i + 2) for i in range(len(zw))}:
            zw += N.pop(x)
    M = [sorted(g) for g in N.values() if 2 <= len(g) <= 6]
    return '+'.join(M[0]) if len(M) == 1 else None


def _helfer_sicher(Z, L, art='tag', wahl=None, G=None):
    """HELFER_VOR_V1 (22.12.2026, Klickprobe Haus 4: "Nein, nichts anlegen" stand still da, der Plan rechnete ungenauer), rein: die Quelle, die ohne Zweifel die
    richtige ist -> entity | None. Eine einzige, oder alle zeigen denselben Wert (Geraet und Anlage), und keine zaehlt nur einen Teil (String, Phase). Ein Zaehler der PV
    (art tag, tag_wh) nur, wenn er sie beim Namen nennt oder am Wechselrichter die Erzeugung zaehlt: "Total production" allein steht auch an Stromzaehlern."""
    if art == 'akku':   # AKKU_RICHTUNG_V1: was vielleicht etwas anderes ist, waehlt der Mensch; "gesamt" neben den einzelnen Batterien ist der ganze Akku
        if any(_akku_wert(Z, G, x, (wahl or {}).get('akku.soc')) != 'ja' for x in L):
            return None
        T = [x for x in L if _H_GESAMT.search(_h_text(Z.get(x) or {}, x))]
        L = T if len(T) == 1 and all(re.search(r'(?<![0-9])[1-9](?![0-9])', _h_text(Z.get(x) or {}, x)) for x in L if x not in T) else L
    w = {(str((Z.get(x) or {}).get('state')), str(((Z.get(x) or {}).get('attributes') or {}).get('unit_of_measurement'))) for x in L}
    if len(w) != 1 or any(re.search(r'(?<![a-z])pv.?\d|string|mppt|tracker|phase|(?<![a-z])l[123](?![0-9a-z])', _h_text(Z.get(x) or {}, x)) for x in L):
        return None
    if len(L) > 1 and re.fullmatch(r'-?[0.]+', next(iter(w))[0]):   # eine neue Anlage: alle stehen auf 0, das macht sie nicht gleich
        return None
    if art not in ('tag', 'tag_wh'):
        return L[0]
    pv = (wahl or {}).get('pv.w')
    pv = [x for x in (pv if isinstance(pv, list) else [pv]) if isinstance(x, str) and x]
    dort = {_am_geraet(G, x) for x in pv} - {None}

    def nennt(x):
        t = _h_text(Z.get(x) or {}, x)
        if not x.startswith('sensor.evcc_') and (len(dort) > 1 or bool(_H_BALKON.search(t)) != bool(pv and all(_H_BALKON.search(_h_text(Z.get(p) or {}, p)) for p in pv)) or (
                _H_NEBEN.search(t) and _am_geraet(G, x) not in dort)):
            return False   # BALKON_V1: die PV-Leistung kommt von mehreren Geraeten, oder nur eins von beiden ist das Balkonkraftwerk -- der eine Zaehler zaehlt nur einen Teil (oder mehr)
        if dort and not any(p.startswith('sensor.evcc_') for p in pv) and not x.startswith('sensor.evcc_') and _am_geraet(G, x) not in dort | {None}:
            return False   # der Zaehler haengt an einem anderen Geraet als die PV-Leistung (Garage, zweiter Wechselrichter): angeboten, der Mensch entscheidet. evcc zeigt nur weiter, was ein anderes misst
        if _H_BALKON.search(t):
            return True
        return x.startswith('sensor.evcc_') or bool(_H_PV_WORT.search(t)) or bool(_H_PV_KLAR.search(t) and (_H_ERZEUGER.search(t) or _am_geraet(G, x) in dort))
    return next((x for x in L if nennt(x)), None)


def _wert_jetzt(Z, eid):
    """PFLICHT_LIVE_V1: der Wert einer Entity jetzt fuer die Auswahl -- Zahl mit Komma und Einheit, sonst der Zustand; '' ohne Zustand. Wirft nie."""
    try:
        z = _kern.attribut_lesen(Z, eid) or {}   # ATTRIBUT_V1: am Boiler die Temperatur, nicht "eco"
        st = z.get('state')
        if st in (None, ''):
            return ''
        if z.get('heute_fehlt'):   # HEUTE_BLEIBT_V1
            return 'bisher eingerichtet, in Home Assistant gerade nicht da'
        if st in ('unavailable', 'unknown'):
            return 'nicht verf\u00fcgbar'
        u = (z.get('attributes') or {}).get('unit_of_measurement')
        try:
            x = float(st)
            t = ('%.2f' % x).rstrip('0').rstrip('.').replace('.', ',') if abs(x) < 1e6 else '%d' % round(x)
        except (TypeError, ValueError):
            t = {'on': 'an', 'off': 'aus'}.get(st) or str(st)[:40]
        return ('%s %s' % (t, u)).strip() if isinstance(u, str) and u else t
    except Exception:   # noqa: BLE001
        return ''


GESAMT_FRAGE = True   # GESAMT_TAG_V1 (27.12.2026, fremdes Haus: "22489 kWh erzeugt" als Wert von heute): in ein Feld fuer den Wert von heute darf auch ein Gesamtzaehler. Rueckweg False
GESAMT_AB_KWH = 1000.0   # so viel zaehlt keine Anlage an einem Haus an einem Tag
IN_KWH = {'Wh': 0.001, 'kWh': 1.0, 'MWh': 1000.0}


def zaehler_lage(Z, eid):
    """GESAMT_TAG_V1, rein: was zaehlt dieser Zaehler? 'gesamt' (seit der Inbetriebnahme), 'tag' (jede Nacht ab 0), 'offen' (weder Wert noch Name sagen es) oder None (kein Zaehler
    oder gerade ohne Wert). Der Verbrauchszaehler sagt es selbst; sonst geht der Wert vor dem Namen: mehr als GESAMT_AB_KWH an einem Tag gibt es nicht."""
    z = Z.get(eid) if isinstance(eid, str) else None
    at = (z or {}).get('attributes') or {}
    je = IN_KWH.get(at.get('unit_of_measurement'))
    if je is None or str((z or {}).get('state')).lower() in ('unknown', 'unavailable', 'none', ''):
        return None
    from homeassistant.util import dt as dt_util
    n, v = (dt_util.parse_datetime(str(at.get(x) or '')) for x in ('next_reset', 'last_reset'))   # der Verbrauchszaehler von Home Assistant sagt, wann er neu beginnt
    if n is not None and n.tzinfo is not None and n - dt_util.utcnow() < timedelta(hours=26) and not (v is not None and v.tzinfo is not None and n - v > timedelta(hours=26)):
        return 'tag'   # auch mit einem zu grossen Wert: einen Zaehler auf den Zaehler braucht niemand
    if _wert_zahl(Z, eid) * je > GESAMT_AB_KWH:
        return 'gesamt'
    if _H_TAGWORT.search(_h_text(z, eid)) or _H_HEUTIG.search(_h_text(z, eid)):
        return 'tag'
    return 'gesamt' if _H_SEIT.search(_h_text(z, eid)) else 'offen'


def _gesamt_sicher(Z, eid):
    return _wert_zahl(Z, eid) * IN_KWH.get(((Z.get(eid) or {}).get('attributes') or {}).get('unit_of_measurement'), 0) > GESAMT_AB_KWH


def zaehler_fragen(KAT, Z, k, el, heute=(), geklaert=()):
    """GESAMT_TAG_V1, rein: die Zaehler aus el, nach denen die Rolle k fragt -> [(entity, 'gesamt' | 'offen')]. Nur Rollen mit dem Wert von heute; was heute schon so eingerichtet ist,
    fragt nur nach, wenn es sicher ein Gesamtzaehler ist."""
    if not GESAMT_FRAGE or ((KAT['eintraege'].get(k) or {}).get('hilfe') or {}).get('art') != 'zaehler_tag':
        return []
    return [(x, l) for x, l in ((x, zaehler_lage(Z, x)) for x in el if x not in geklaert) if l in ('gesamt', 'offen') and (x not in heute or _gesamt_sicher(Z, x))]


def zaehler_feld(Z, L, eid):
    """Der Name der Frage; L = alle Zaehler der Seite: heissen zwei gleich, steht die Kennung da."""
    n = str(((Z.get(eid) or {}).get('attributes') or {}).get('friendly_name') or eid).strip()
    return 'Was z\u00e4hlt \u201e%s\u201c?' % (n if sum(1 for x in {x for x, _l in L} if str(((Z.get(x) or {}).get('attributes') or {}).get('friendly_name') or x).strip() == n) < 2 else eid)


def ausgang_gleich(KAT, Z, G, wahl, formen, hier):
    """PV_KLAR_V1 (28.12.2026): steht mit einem Hausakku derselbe Messwert als Leistung der Module und als Ausgang ins Haus da, fehlt in einem von beiden der Akku -> (Entity, Satz) oder None;
    nur, wenn der Ausgang in hier steht und der Akku sicher am selben Geraet haengt (an einem eigenen Wechselrichter ist derselbe Sensor richtig)."""
    if not wahl.get('akku.soc') or 'pv.ac_w' not in hier:
        return None
    pv = {x for x in _kern.richtung_quellen(wahl.get('pv.w'), (formen or {}).get('pv.w')) if x} if isinstance(wahl.get('pv.w'), str) else set(wahl.get('pv.w') or ())
    x = next((x for x in _rekonf.liste(wahl.get('pv.ac_w')) if x in pv and _kern.am_akku(G, x, wahl['akku.soc'])), None)
    return None if x is None else (x, '%s steht bei \u201e%s\u201c und bei \u201e%s\u201c. Am Ausgang kommt auch der Strom aus dem Hausakku an, an den Modulen nicht. Gibt es f\u00fcr den Ausgang keinen eigenen Wert, lass \u201e%s\u201c leer' % (
        _wert_satz(Z, x), _kern.anzeige(KAT, 'pv.w'), _kern.anzeige(KAT, 'pv.ac_w'), _kern.anzeige(KAT, 'pv.ac_w')))


def zaehler_schema(Z, L, alle=None):
    """Je Zaehler eine Frage; vorgewaehlt nur, was sicher ist. Ueber GESAMT_AB_KWH gibt es nur eine Antwort."""
    S = {}
    for x, l in L:
        sicher, feld = _gesamt_sicher(Z, x), zaehler_feld(Z, alle or L, x)
        S[vol.Required(feld, default='gesamt') if l == 'gesamt' else vol.Optional(feld)] = selector.SelectSelector(selector.SelectSelectorConfig(
            options=[selector.SelectOptionDict(value='gesamt', label='Alles seit der Inbetriebnahme')] + ([] if sicher else [selector.SelectOptionDict(value='tag', label='Nur heute, jede Nacht beginnt er bei 0')]),
            mode=selector.SelectSelectorMode.LIST))
    return S


def zaehler_text(KAT, Z, k, L):
    g = any(l == 'gesamt' for _x, l in L)
    return '**%s:** Hier z\u00e4hlt, was heute dazugekommen ist. %s Aus einem Gesamtz\u00e4hler bildet die App den Wert von heute. Dein Z\u00e4hler bleibt hier als Grundlage stehen. F\u00fcrs Rechnen legt die Einrichtung in Home Assistant %s an. ' \
           'Einen Wert zeigt ein neuer Helfer erst, wenn dein Z\u00e4hler weiterz\u00e4hlt, sp\u00e4testens um Mitternacht. Er stimmt ab morgen f\u00fcr den ganzen Tag.\n%s' % (
               _kern.anzeige(KAT, k), 'Ein Gesamtz\u00e4hler geht auch.' if g else 'Z\u00e4hlt er nur heute oder alles seit der Inbetriebnahme?', 'die Helfer \u201e%s\u201c und \u201e%s kWh\u201c' % ((zaehler_name(Z, k, L, L[0][0]),) * 2) if len(L) == 1 else 'je Z\u00e4hler zwei Helfer', '\n'.join('- ' + _wert_satz(Z, x) for x, _l in L))


def zaehler_name(Z, k, L, x):
    """GESAMT_TAG_V1: so heisst der Helfer, der aus dem Zaehler x den Wert von heute bildet."""
    n = str(((Z.get(x) or {}).get('attributes') or {}).get('friendly_name') or x).strip()
    return 'PV Erzeugung heute' if k == 'pv.heute_kwh' and len(L) == 1 else '%s heute' % n


async def zaehler_bilden(hass, Z, k, L, antwort, alle=None):
    """GESAMT_TAG_V1: legt je Gesamtzaehler den Tageszaehler an -> {entity: neue Entity}. Wirft HelferFehler; zweimal gerufen nimmt er den, den es schon gibt."""
    from . import helfer as _helfer
    out = {}
    for x, _l in L:
        if antwort.get(zaehler_feld(Z, alle or L, x)) == 'gesamt':
            out[x] = (await _helfer.tageszaehler(hass, x, zaehler_name(Z, k, L, x), ohne_null=True))['entity']
    return out


def lange_wahl(opt, **kw):
    """LISTE_EINMAL_V1: ein SelectSelector mit vielen Eintraegen. Home Assistant prueft beim Anlegen jeden Eintrag einzeln, bei tausend Sensoren an jedem Feld war das der groesste Teil
    der Seite. Die Eintraege baut die Einrichtung selbst (value und label, beides Text), darum kommen sie danach hinein."""
    s = selector.SelectSelector(selector.SelectSelectorConfig(options=opt[:1], **kw))
    s.config['options'] = opt
    return s


def _wahl_label(Z, eid):
    """PFLICHT_LIVE_V1: Name \u00b7 Wert jetzt (entity_id) -- man sieht beim Waehlen, was man sich hereinholt; die Kennung zuletzt, am Handy wird rechts abgeschnitten."""
    s = _wert_satz(Z, eid)
    return s if s.split(' ', 1)[0] == eid else '%s (%s)' % (s, eid)


def _wert_satz(Z, eid):
    """HILFE_KURZ_V1: Name \u00b7 Wert jetzt, ohne die Kennung (die steht im Feld)."""
    n = str((Z.get(eid) or {}).get('heisst') or (((Z.get(eid) or {}).get('attributes') or {}).get('friendly_name')) or eid).strip()   # HELFER_SAGEN_V1
    w = _wert_jetzt(Z, eid)
    return '%s \u00b7 %s' % (n, w) if w else n


_EID = re.compile(r'^[a-z_]+\.[a-z0-9_]+$')
STUFE1_NEU = True     # STUFE1_NEU_V1 (INTEGRATION_V14): nach Stufe 1 neu rechnen -- die Steller auf Stufe 2 aus den Antworten von Stufe 1 (der Rest wie die erste Rechnung annimmt)
OPTIONEN = True   # OPTIONEN_V1 (Paket 13): Konfigurieren am Eintrag. Rueckweg: sed -i 's/^OPTIONEN = True/OPTIONEN = False/' config_flow.py
STELLER_FELD = True   # STELLER_FELD_V1 (INTEGRATION_V14): die Seite Steuerung nimmt keine Wahl, mit der ein gewaehlter Steller nicht mehr im Angebot steht (kern.steller_angebot)


def zustaende(hass):
    """hass -> {entity_id: {entity_id, state, attributes, last_updated}} wie basis.ha.HA.zustaende() (GET /api/states)."""
    Z, weg = {}, _evcc.doppelt(hass)   # EVCC_DIREKT_V1: nie zwei Quellen
    for s in hass.states.async_all():
        if s.entity_id in weg:
            continue
        Z[s.entity_id] = {'entity_id': s.entity_id, 'state': s.state, 'attributes': dict(s.attributes),
                          'last_updated': s.last_updated.isoformat() if s.last_updated else None}
    from . import helfer as _helfer
    for x, g in _helfer.grundlagen(hass).items():   # HELFER_SAGEN_V1: der Wert heisst nach dem, was der Mensch gewaehlt hat
        if x in Z:
            Z[x]['heisst'] = _helfer.heisst(hass, g)
    return Z


def _wert(x):
    v = getattr(x, 'value', x)
    return v if v is None or isinstance(v, str) else str(v)


def _registry_geraete(D):
    """Die Geraete der Registry. Seit Home Assistant 2026.10 liefert das Iterieren die Eintraege (als Abbildung gelesen veraltet, ab 2027.9 geht es nicht mehr), davor die Kennungen."""
    L = list(D)
    return [D[g] for g in L] if L and isinstance(L[0], str) else L


def registry(hass):
    """hass -> (Entity-Registry, Geraete-Registry) als Listen wie config/entity_registry/list und config/device_registry/list."""
    ER = [{'entity_id': e.entity_id, 'device_id': e.device_id, 'platform': _evcc.herkunft(e), 'name': e.name, 'original_name': e.original_name,
           'disabled_by': _wert(e.disabled_by), 'hidden_by': _wert(e.hidden_by), 'entity_category': _wert(e.entity_category)}
          for e in er.async_get(hass).entities.values()]
    DR = [{'id': d.id, 'name_by_user': d.name_by_user, 'name': d.name, 'manufacturer': d.manufacturer, 'model': d.model,
           'via_device_id': d.via_device_id, 'disabled_by': _wert(d.disabled_by), 'entry_type': _wert(d.entry_type)}
          for d in _registry_geraete(dr.async_get(hass).devices)]
    return ER, DR


def _nutzer():
    """REKONF_V1: der angemeldete Nutzer der Anfrage, die diesen Flow startet (das Frontend startet ihn per REST) -> user_id oder None. Nur gelesen."""
    from homeassistant.components.http import KEY_HASS_USER
    from homeassistant.helpers.http import current_request
    req = current_request.get()
    u = req.get(KEY_HASS_USER) if req is not None else None
    return getattr(u, 'id', None)


def rechne_vorschlag(Z, ER, DR, entwurf=True):
    """im Executor: Geraete-Auszug, Vorschlag (einrichten) und die Kandidaten aller Rollen. -> (E, V, G, Katalog). entwurf=False (ERST_GEBRAUCHT_V1): ohne die Einrichtung des
    ganzen Hauses, E ist dann None."""
    with _kern.SPERRE:
        G = _geraete.auszug(ER, DR, Z)
        A = _kern._A()
        A.neu_laden()
        with A.kandidaten_merken(lange=A.SUCHE_S):   # VORSCHLAG_FLOTT_V1, SUCHE_MERKEN_V1: dieselbe Suche einmal, auch beim naechsten Klick
            E = _kern.einrichten(Z, G) if entwurf else None
            V = A.vorschlag(_kern.ohne_eigene(Z, G), G)
        return E, V, G, json.loads(json.dumps(A.katalog()))


def katalog_kopie():
    """ERST_GEBRAUCHT_V1, im Executor: derselbe Katalog wie in rechne_vorschlag, ohne die Suche -- und ohne auf sie zu warten: nach der Uebersicht laeuft sie im Hintergrund und haelt
    so lange die Sperre."""
    from .gesicht import katalog_lesen
    KAT = katalog_lesen()
    if not KAT:
        raise ValueError('Katalog nicht lesbar')
    return KAT


def rechne_vor(Z, ER, DR, G=None, lange=None, melden=None):
    """SUCHE_MERKEN_V1, im Executor: die Suche nach passenden Werten schon, waehrend der Mensch liest -> der naechste Klick findet sie fertig. G: der Auszug eines offenen Wegs."""
    with _kern.SPERRE:
        G = _geraete.auszug(ER, DR, Z) if G is None else G
        A = _kern._A()
        A.neu_laden()
        with A.kandidaten_merken(lange=lange or A.SUCHE_S, melden=melden):
            A.vorschlag(_kern.ohne_eigene(Z, G), G)


def rechne_antworten(Z, G, antworten):
    """im Executor (V4): der Vorschlag mit den Antworten des Baums (kern.einrichten mit antworten) -- nach Stufe 2, vor den Werte-Seiten."""
    with _kern.SPERRE:
        A = _kern._A()
        A.neu_laden()
        with A.kandidaten_merken(lange=A.SUCHE_S):   # VORSCHLAG_FLOTT_V1, SUCHE_MERKEN_V1: dieselbe Suche einmal, auch beim naechsten Klick
            return _kern.einrichten(Z, G, antworten)


def rechne_steller(Z, KAT, antworten, ziele, wahl, geraete=None):
    """im Executor (V14, STELLER_FELD_V1): je Stellweg-Frage, deren Antwort ein Steller ausser niemand ist -- steht er mit dieser Wahl noch im Angebot
    (kern.steller_angebot, dieselbe Rechnung wie Stufe 2)? -> {frage_id: steller} der Steller, die nicht mehr gehen."""
    with _kern.SPERRE:
        _kern._A().neu_laden()
        raus = {}
        for a in sorted(KAT.get('adapter') or {}):
            s = antworten.get('adapter.' + a)
            if s in (None, 'niemand', 'nein'):
                continue
            W, _T = _kern.steller_angebot(Z, KAT, antworten, ziele, wahl, a, geraete)
            if s not in W:
                raus['adapter.' + a] = s
        return raus



def dach_namen(KAT, nr):
    """DACH_FRAGE_V1: die Feldnamen der Flaeche nr (ab 1) -> {teil: name}; nr steht im Namen, damit das Frontend bei der naechsten Flaeche leere Felder zeigt."""
    b = _kern.kennwert_katalog(KAT, 'pv', 'dach1_kwp')['bereich'][1]
    return {'name': 'Fl\u00e4che %d: Name, z. B. S\u00fcddach (freiwillig)' % nr, 'kwp': 'Fl\u00e4che %d: Leistung in kWp (bis %s)' % (nr, _kern._zahl_text(b)), 'neigung_grad': 'Fl\u00e4che %d: Neigung in Grad (0 bis 90)' % nr,
            'richtung_grad': 'Fl\u00e4che %d: Himmelsrichtung' % nr, 'wr': 'Fl\u00e4che %d: Wechselrichter' % nr, 'mess': 'Fl\u00e4che %d: Messwert nur dieser Fl\u00e4che (freiwillig)' % nr, 'weg': 'Fl\u00e4che %d entfernen' % nr, 'weiter': 'Zeigen weitere Module in eine andere Richtung als Fl\u00e4che %d?' % nr if nr == 1 else 'Gibt es nach Fl\u00e4che %d noch eine weitere?' % nr}


WR_NEU, WR_OHNE = 'neu', '0'   # PV_WR_V1
WR_FELD = {'name': 'Name, z. B. Haus oder Garage (freiwillig)', 'kw': 'H\u00f6chste Leistung in kW', 'mess': 'Sein Messwert in Home Assistant (freiwillig)', 'akku': 'Steckt der Hausakku in diesem Messwert?', 'daran': 'Diese Fl\u00e4chen h\u00e4ngen an ihm'}


def dach_schema(KAT, D, i, benannt=True, W=None, einzeln=False, mess=None):
    """DACH_FRAGE_V1: das Formular der Flaeche i (ab 0), belegt mit D[i] (Einrichtung und Konfigurieren). benannt: die App kennt Namen (kann dach_name).
    W: die Wechselrichter (kern.wr_lesen), None = die App kennt sie nicht je Flaeche. einzeln: nur diese eine Flaeche (PV_JE_FLAECHE_V1), ohne die Frage nach der naechsten.
    mess (PV_SCHNEE_V1): [(Entity, Text)] als Auswahl fuer den Messwert der Flaeche; None = die App kennt ihn nicht."""
    N, d, S = dach_namen(KAT, i + 1), D[i] if i < len(D) else {}, {}
    R = [(str(g), t) for g, t in _kern.DACH_RICHTUNG]
    r = d.get('richtung_grad')
    if r is not None:
        r = '%g' % (r % 360)
        if r not in [g for g, _t in R]:   # ein krummer Winkel bleibt, wie er ist
            R.insert(0, (r, '%s Grad (Kompass)' % _kern._zahl_text(d['richtung_grad'])))
    zahl = selector.NumberSelector(selector.NumberSelectorConfig(mode=selector.NumberSelectorMode.BOX, step='any'))
    for t in _kern.DACH_TEILE:
        v = r if t == 'richtung_grad' else d.get(t)
        S[vol.Optional(N[t], description={'suggested_value': v}) if v is not None else vol.Optional(N[t])] = zahl if t != 'richtung_grad' else selector.SelectSelector(
            selector.SelectSelectorConfig(options=[selector.SelectOptionDict(value=g, label=x) for g, x in R], custom_value=True, mode=selector.SelectSelectorMode.DROPDOWN))   # RICHTUNG_KARTE_V1: jeder Winkel, die Seite zeigt eine Karte mit Pfeil
    if benannt:
        S[vol.Optional(N['name'], description={'suggested_value': d['name']}) if d.get('name') else vol.Optional(N['name'])] = selector.TextSelector()   # DACH_NAME_V1
    if W is not None:   # PV_WR_V1
        O = [(str(n), '%s \u2013 %s' % (_kern.wr_heisst(W, n), _kern.wr_text(W, D, n, i))) for n in W] + ([(WR_NEU, 'Ein anderer Wechselrichter' if W else 'Wechselrichter eintragen')] if _kern.wr_frei(W, KAT) else [])
        S[vol.Required(N['wr'], default=str(d.get('wr') or WR_OHNE))] = selector.SelectSelector(selector.SelectSelectorConfig(
            options=[selector.SelectOptionDict(value=a, label=b) for a, b in O + [(WR_OHNE, 'Wei\u00df ich nicht')]], mode=selector.SelectSelectorMode.LIST))
    if mess:
        L = _kern.dach_mess(d.get('mess'))
        S[vol.Optional(N['mess'], description={'suggested_value': L}) if L else vol.Optional(N['mess'])] = selector.SelectSelector(selector.SelectSelectorConfig(
            options=[selector.SelectOptionDict(value=e, label=t) for e, t in mess + [(e, e) for e in L if e not in {a for a, _t in mess}]], multiple=True, custom_value=True, mode=selector.SelectSelectorMode.DROPDOWN))
    if einzeln:
        if i < len(D):
            S[vol.Optional(N['weg'], default=False)] = selector.BooleanSelector()
        return S
    if i + 1 < _kern.dach_max(KAT):
        S[vol.Required(N['weiter'], default='ja' if i + 1 < len(D) else 'nein')] = selector.SelectSelector(selector.SelectSelectorConfig(
            options=[selector.SelectOptionDict(value='nein', label='Nein'), selector.SelectOptionDict(value='ja', label='Ja, danach fragen wir diese Fl\u00e4che ab')], mode=selector.SelectSelectorMode.LIST))
    return S


def dach_weiter(KAT, D, i, ein, bestaetigt, benannt=True, W=None, Z=None, hybrid=()):
    """DACH_FRAGE_V1: die Eingabe der Flaeche i -> (Flaechen, naechstes i, fertig, fehler). Eine leere Flaeche: beim ersten Mal nachfragen, dann gibt es sie nicht.
    PV_WR_V1: ein neuer Wechselrichter bekommt die erste freie Nummer; dass seine Seite noch fehlt, sagt wr_offen. Z: die Zustaende, wenn der Messwert der Flaeche gefragt war (PV_SCHNEE_V1), sonst bleibt er."""
    N = dach_namen(KAT, i + 1)
    d = {t: ein.get(N[t]) for t in _kern.DACH_TEILE}
    try:
        d = {t: None if w in (None, '') else float(str(w).replace(',', '.')) % 360 if t == 'richtung_grad' else w for t, w in d.items()}
        if d['richtung_grad'] != d['richtung_grad']:   # "nan"
            raise ValueError
    except ValueError:   # RICHTUNG_KARTE_V1: Text statt Winkel
        return D, i, False, {N['richtung_grad']: 'dach_grad'}
    d = {t: int(w) if isinstance(w, float) and w.is_integer() else w for t, w in d.items()}
    weiter = ein.get(N['weiter']) == 'ja'
    B, F = _kern.dach_befund(KAT, d), {}
    alt = D[i].get('name') if i < len(D) else None
    name = _kern.dach_name(ein.get(N['name'])) if benannt else alt   # DACH_NAME_V1: nicht gefragt = bleibt
    if name and B.get('kwp') == 'leer' and name != alt:   # nur ein neuer Name: die Flaeche ist gemeint, ihre Zahlen fehlen
        B = {t: 'fehlt' for t in _kern.DACH_TEILE}
    if len(name or '') > _kern.DACH_NAME_MAX:
        F[N['name']] = 'dach_name'
    wr = D[i].get('wr') if i < len(D) else None   # PV_WR_V1: nicht gefragt = bleibt
    if W is not None:
        x = ein.get(N['wr'])
        wr = _kern.wr_frei(W, KAT) if x == WR_NEU else int(x) if x in {str(n) for n in W} else None
    mess = _kern.dach_mess(D[i].get('mess') if i < len(D) else None)
    if Z is not None:
        mess = _kern.dach_mess(ein.get(N['mess']))
        if mess and B.get('kwp') == 'leer':   # nur ein Messwert: die Flaeche ist gemeint, ihre Zahlen fehlen
            B = {t: 'fehlt' for t in _kern.DACH_TEILE}
        if _kern.dach_mess_fehler(Z, mess):
            F[N['mess']] = _kern.dach_mess_fehler(Z, mess)
        elif set(mess) & set(hybrid) and mess != _kern.dach_mess(D[i].get('mess') if i < len(D) else None) and not ((W or {}).get(wr) or {}).get('akku') == 1 and ('dach_akku', i, ','.join(mess)) not in bestaetigt:   # PV_KLAR_V1: der Ausgang eines Hybrids; gehoert er zu seinem Wechselrichter, rechnet die App den Akku heraus
            bestaetigt.add(('dach_akku', i, ','.join(mess)))
            F[N['mess']] = 'dach_mess_akku'
    if B.get('kwp') == 'leer' and weiter and not F and i + 1 >= len(D):   # DACH_ERST_V1: leer und "weitere Flaeche: Ja" fuehrte ohne ein Wort auf dieselbe Seite
        return D, i, False, {N['weiter']: 'dach_erst'}
    for t, art in B.items():
        merk = ('dach', i, art, d.get('kwp'))
        if art in ('leer', 'viel'):
            if merk in bestaetigt or (art == 'leer' and i > 0):
                continue
            bestaetigt.add(merk)
        F[N[t]] = {'leer': 'pflicht_leer', 'viel': 'dach_viel', 'fehlt': 'dach_fehlt'}.get(art, 'pv_watt' if t == 'kwp' and (d['kwp'] or 0) > 1 else 'bereich')
    if F:
        return D, i, False, F
    D = list(D)
    if B.get('kwp') == 'leer':
        del D[i:i + 1]
        i -= 1
    else:
        D[i:i + 1] = [dict(d, richtung_grad=180 if d['richtung_grad'] is None else d['richtung_grad'], **({'name': name} if name else {}), **({'wr': wr} if wr else {}), **({'mess': ','.join(mess)} if mess else {}))]
    if weiter and i + 1 < _kern.dach_max(KAT):
        return D, i + 1, False, {}
    return D[:i + 1], i, True, {}


def dach_mess_wahl(kann, KAT, Z, G, wahl):
    """PV_SCHNEE_V1: -> [(Entity, Text)] fuer den Messwert einer Flaeche oder None (App oder Katalog kennt ihn nicht, oder es gibt keinen Leistungssensor)."""
    if 'dach_mess' not in kann or 'dach1_mess' not in (((KAT.get('plaetze') or {}).get('pv') or {}).get('kennwerte') or {}):
        return None
    return [(e, _wahl_label(Z, e)) for e in _kern.dach_mess_angebot(Z, G, wahl)] or None


def wr_offen(D, W):
    """PV_WR_V1, rein: die Nummer eines Wechselrichters, an dem eine Flaeche haengt und den noch niemand beschrieben hat, sonst None."""
    return next((d['wr'] for d in D if d.get('wr') and d['wr'] not in (W or {})), None)


def wr_sensoren(Z, wahl):
    """PV_WR_V1, rein: die Messwerte einzelner Wechselrichter, die die App schon liest -> [Entity]."""
    w = (wahl or {}).get('pv.ac_w')
    return [e for e in (w if isinstance(w, list) else [w]) if e and e in (Z or {})]


def wr_geraete(G, sensoren):
    """PV_WR_V1, rein: {Entity: Name ihres Geraets in Home Assistant}, nur wo er eindeutig ist."""
    N = {}
    for e in sensoren:
        d = (((G or {}).get('geraete') or {}).get(_am_geraet(G, e)) or {}).get('name')
        if isinstance(d, str) and d:
            N[e] = d
    return {e: d for e, d in N.items() if list(N.values()).count(d) == 1}


WR_AKKU = [('1', 'Ja: Es ist der Ausgang (AC), Module und Hausakku zusammen'), ('2', 'Nein: Es sind nur die Module, zum Beispiel die Eing\u00e4nge (MPPT, DC)'), ('0', 'Wei\u00df ich nicht')]   # HYBRID_PV_V1


def wr_mess_wahl(kann, KAT, Z, G, V, wahl, akku, formen=None, nicht=()):
    """HYBRID_PV_V1 (26.12.2026, Nutzer: "bei dem Gen 24 bin ich mir nicht mal sicher, ob ich hier die AC-Leistung nehmen kann", "im Suchfeld kommen die nicht"): kann die App Messwerte mit
    Hausakku (Kennwert wr<k>_akku)? -> {'angebot': [(Entity, Text)] aller Leistungen, 'akku': fragt die Seite nach dem Hausakku, 'hybrid': {Entity}, von denen schon feststeht, dass er darin
    steckt} oder None (dann waehlt man wie bisher nur aus den Ausgaengen, die die App schon liest).
    formen: Normierung des Standorts; nicht (AKKU_PRUEF_V1): [Wechselrichter, Messwert], an denen die App den Akku widerlegt hat."""
    if 'wr_akku' not in kann or not _kern.kennwert_katalog(KAT, 'pv', 'wr1_akku'):
        return None
    return {'angebot': [(e, _wahl_label(Z, e)) for e in _kern.wr_mess_angebot(Z, G, wahl)], 'akku': bool(akku), 'hybrid': (h_ := _kern.ausgang_mit_akku(V, G, (wahl or {}).get('akku.soc')) if akku else set()),
            'sicher': _kern.ausgang_sicher(h_, G, (wahl or {}).get('akku.soc')),   # PV_KLAR_V1: ein zweiter Wechselrichter derselben Marke traegt den Akku nicht
            'wahl': wahl, 'formen': formen, 'nicht': tuple(nicht or ())}


def wr_hilfe(M):
    """HYBRID_PV_V1, rein: was die Seite eines Wechselrichters zum Messwert erklaert."""
    if not M or not M['angebot']:
        return ''
    return ('\n- **Messwert:** seine Leistung in Home Assistant. Bei einem Hybrid-Wechselrichter am besten die Eing\u00e4nge der Module (oft \u201eMPPT\u201c oder \u201eDC\u201c), du kannst mehrere w\u00e4hlen.'
            + ('\n- **Hausakku:** Am Ausgang eines Hybrid-Wechselrichters kommen Module und Akku zusammen an. Sagst du \u201eJa\u201c, rechnet die App den Akku heraus. Steht \u201eMPPT\u201c oder \u201eString\u201c im Namen, erkennt sie die Module selbst.' if M['akku'] else ''))


def wr_schema(KAT, Z, W, D, nr, sensoren, alle_kw=None, M=None):
    """PV_WR_V1: das Formular eines Wechselrichters. alle_kw: die alte Grenze fuer alle zusammen, solange es noch keinen gibt. M (HYBRID_PV_V1): wr_mess_wahl."""
    w, S = W.get(nr) or {}, {}
    wert = lambda n, v: vol.Optional(WR_FELD[n], description={'suggested_value': v}) if v else vol.Optional(WR_FELD[n])
    S[wert('name', w.get('name'))] = selector.TextSelector()
    S[wert('kw', w.get('kw') or (alle_kw if not W and alle_kw and alle_kw < 1000 and all(d.get('wr') == nr for d in D) else None))] = selector.NumberSelector(selector.NumberSelectorConfig(mode=selector.NumberSelectorMode.BOX, step='any', unit_of_measurement='kW'))
    L = list(dict.fromkeys(sensoren + [w['mess']])) if w.get('mess') else sensoren
    if M:   # HYBRID_PV_V1: jede Leistung, mehrere, und ob der Hausakku darin steckt
        L = _kern.dach_mess(w.get('mess'))
        if M['angebot'] or L:
            S[wert('mess', L)] = selector.SelectSelector(selector.SelectSelectorConfig(options=[selector.SelectOptionDict(value=e, label=t) for e, t in M['angebot'] + [(e, e) for e in L if e not in {a for a, _t in M['angebot']}]],
                                                                                       multiple=True, custom_value=True, mode=selector.SelectSelectorMode.DROPDOWN))
            if M['akku']:
                S[vol.Required(WR_FELD['akku'], default=str(w.get('akku') or 0))] = selector.SelectSelector(selector.SelectSelectorConfig(
                    options=[selector.SelectOptionDict(value=a, label=t) for a, t in WR_AKKU], mode=selector.SelectSelectorMode.LIST))
    elif L:
        S[wert('mess', w.get('mess'))] = selector.SelectSelector(selector.SelectSelectorConfig(options=[selector.SelectOptionDict(value=e, label=_wahl_label(Z, e)) for e in L], mode=selector.SelectSelectorMode.DROPDOWN))   # FELD_LEER_V1: eine Liste zum Ankreuzen laesst sich in Home Assistant nicht mehr leeren
    if len(D) > 1:
        S[vol.Optional(WR_FELD['daran'], default=[str(i + 1) for i, d in enumerate(D) if d.get('wr') == nr])] = selector.SelectSelector(selector.SelectSelectorConfig(
            options=[selector.SelectOptionDict(value=str(i + 1), label=_kern.dach_heisst(d, i + 1) + (' (jetzt an %s)' % _kern.wr_heisst({**W, nr: W.get(nr)}, d['wr']) if d.get('wr') in W and d['wr'] != nr else '')) for i, d in enumerate(D)], multiple=True, mode=selector.SelectSelectorMode.LIST))
    return S


def wr_weiter(KAT, W, D, nr, ein, bestaetigt, namen=None, M=None, Z=None):
    """PV_WR_V1: die Eingabe zum Wechselrichter nr -> (Wechselrichter, Flaechen, fehler, [Satz]). namen: {Entity: Geraet}, damit er ohne Namen heisst wie in Home Assistant.
    M, Z (HYBRID_PV_V1): wr_mess_wahl und die Zustaende; ohne M bleibt, was zum Hausakku schon feststeht."""
    L = _kern.dach_mess(ein.get(WR_FELD['mess']))
    kw, mess, F, T = ein.get(WR_FELD['kw']), ','.join(L), {}, []
    akku = (W.get(nr) or {}).get('akku') if mess == (W.get(nr) or {}).get('mess', '') else None
    if M:
        M = dict(M, hybrid=M['sicher'])   # PV_KLAR_V1: nur, was sicher feststeht
        if _kern.dach_mess_fehler(Z or {}, L):
            F[WR_FELD['mess']] = _kern.dach_mess_fehler(Z or {}, L)
        akku = {'1': 1, '2': 2}.get(ein.get(WR_FELD['akku'])) if M['akku'] else akku
        nein_ = lambda n, m: [n, ','.join(sorted(set(_kern.dach_mess(m))))] in [list(x) for x in M.get('nicht') or () if isinstance(x, (list, tuple))]
        irrt = {n for n, w in W.items() if n != nr and w.get('akku') == 1 and nein_(n, w.get('mess'))}   # dort ist er widerlegt, also ist er noch zu vergeben
        andere = any(w.get('akku') == 1 for n, w in W.items() if n != nr and n not in irrt)
        belegt = bool(mess) and nein_(nr, mess)   # AKKU_PRUEF_V1: die App hat es an diesem Messwert ueber Stunden gesehen ...
        gibt = _kern.akku_fehlt(KAT, Z or {}, mess, M.get('wahl'), M.get('formen')) if mess and M['akku'] else None   # ... oder er zeigt es gerade
        if not mess:
            akku = None
        elif akku == 1 and andere:   # Laden und Entladen kennt die App nur einmal
            F[WR_FELD['akku']] = 'wr_akku_zwei'
        elif akku is None and belegt:
            akku = 2
        elif akku is None and set(L) & set(M['hybrid']) and not andere and gibt is None:   # die App weiss es: der Akku haengt am selben Geraet
            akku = 1
        elif akku is None and M['akku'] and all(_kern.nennt_module(Z, e, True) for e in L):   # PV_KLAR_V1: der Name sagt es
            akku = 2
        nur_ = set(L) - set(M['hybrid'])
        t = None if not (mess and M['akku'] and M['hybrid']) else ('mess', 'Der Ausgang und die Eing\u00e4nge zusammen z\u00e4hlen die Module doppelt. Nimm nur eines von beiden') if nur_ and set(L) & set(M['hybrid']) else (
            'akku', 'Nach dem, was Home Assistant zeigt, steckt der Hausakku in diesem Messwert. ' + ('Den hat aber schon ein anderer Wechselrichter. Nimm hier die Eing\u00e4nge der Module (MPPT, DC)' if andere else 'Dann ist \u201eJa\u201c richtig')) if akku == 2 and not nur_ else (
            'akku', 'Nach dem, was Home Assistant zeigt, steckt der Hausakku in einem anderen Messwert, dem Ausgang (AC). F\u00fcr die Eing\u00e4nge der Module ist \u201eNein\u201c richtig') if akku == 1 and nur_ else None
        if mess and M['akku'] and (belegt or gibt is not None):   # AKKU_PRUEF_V1: die Messung geht vor dem, was Home Assistant ueber das Geraet sagt
            t = ('akku', ('Der Hausakku gibt gerade %s ab, an diesem Messwert kommt davon nichts an' % ('%s kW' % _kern._zahl_text(round(gibt / 1000, 1)) if gibt >= 1000 else '%d W' % round(gibt, -1)) if gibt is not None
                          else 'Gibt der Hausakku Strom ab, kommt an diesem Messwert nichts davon an') + '. Dann ist \u201eNein\u201c richtig. Bleibt es bei \u201eJa\u201c, pr\u00fcft die App es weiter und rechnet nach ihrer Messung') if akku == 1 else None if t and t[0] == 'akku' else t
        elif t is None and mess and M['akku'] and akku == 1 and all(_kern.nennt_module(Z, e, True) for e in L):   # PV_KLAR_V1
            t = ('akku', 'Dem Namen nach misst das nur die Module (MPPT, String). Dann ist \u201eNein\u201c richtig')
        if t and not F and ('wr_akku', nr, mess, akku) not in bestaetigt:   # Zweitpruefer: einmal nachfragen, wenn die App es anders sieht
            bestaetigt.add(('wr_akku', nr, mess, akku))
            F[WR_FELD[t[0]]] = 'plausibel_weich'
            T.append('- %s: %s.' % (WR_FELD[t[0]].rstrip('?'), t[1]))
    name = _kern.dach_name(ein.get(WR_FELD['name'])) or (_kern.dach_name((namen or {}).get(L[0] if L else ''))[:_kern.DACH_NAME_MAX].strip() if mess != (W.get(nr) or {}).get('mess', '') else '')
    if len(name) > _kern.DACH_NAME_MAX:
        F[WR_FELD['name']] = 'dach_name'
    if len(D) > 1:
        an = set(ein.get(WR_FELD['daran']) or ())
        D = [dict({k: x for k, x in d.items() if k != 'wr'}, **({'wr': nr} if str(i + 1) in an else {'wr': d['wr']} if d.get('wr') not in (None, nr) else {})) for i, d in enumerate(D)]
        if an:
            bestaetigt.discard(('wr', nr))
        elif ('wr', nr) not in bestaetigt:   # ohne Flaeche gibt es ihn nicht: das sagt die Seite, bevor er weg ist
            bestaetigt.add(('wr', nr))
            F[WR_FELD['daran']] = 'wr_ohne'
    if kw is not None:
        kw = int(kw) if float(kw).is_integer() else kw
        t = _kern.zahl_ueblich('pv', 'pv_wr_kw', kw, {'pv.dach%d_kwp' % (i + 1): d['kwp'] for i, d in enumerate(D) if d.get('wr') == nr}) if kw > 0 else None
        if _kern.angabe_fehler(KAT, 'pv', 'pv_wr_kw', kw):
            F[WR_FELD['kw']] = 'pv_watt' if kw > 1 else 'zahl'
        elif t and ('wr', nr, kw) not in bestaetigt:
            bestaetigt.add(('wr', nr, kw))
            F[WR_FELD['kw']] = 'plausibel_weich'
            T += ['- %s: %s.%s' % (WR_FELD['kw'], t, ' Meinst du Watt? %d Watt sind %s kW' % (kw, ('%g' % (kw / 1000)).replace('.', ',')) + '.' if kw >= 100 else '')]
    if F:
        return W, D, F, T
    if M and akku == 1:   # AKKU_PRUEF_V1: der Akku steckt hier, am anderen hat die Messung ihn widerlegt
        W = {n: dict(w, akku=2) if n in irrt else w for n, w in W.items()}
    return {**W, nr: {'name': name, 'kw': kw, 'mess': mess, **({'akku': akku} if akku else {})}}, D, {}, []


NUR_MESSWERT = ' \u2013 ein Messwert dazu ist da. Ankreuzen, wenn du sie wirklich hast'   # NUR_MESSWERT_V1 (Paket 56, Laien-Durchgang fremd_2 12)
DACH_OHNE_BALKON = 'Die Module an deinem Zusatzakku tr\u00e4gst du hier nicht ein, die App f\u00fchrt sie getrennt.'   # DACH_BALKON_V1 (Paket 56, fremd_2 13)


DACH_MESS_HILFE = '- **Messwert:** die Leistung nur dieser Module, zum Beispiel der Eingang (MPPT) am Wechselrichter. Daran merkt die App nach Schnee, wann die Fl\u00e4che wieder frei ist. Zwei Fl\u00e4chen am selben Eingang: w\u00e4hle ihn bei beiden. Gleichstrom (DC) oder Wechselstrom (AC) ist hier egal, nur der Hausakku darf nicht mit darin stecken.\n'   # PV_SCHNEE_V1


def dach_platzhalter(KAT, D, i, evcc=False, balkon=False, W=None, mess=None):
    da = _kern.dach_zeilen(D[:i], W)
    return {'nr': str(i + 1), 'max': str(_kern.dach_max(KAT)), 'messwert': DACH_MESS_HILFE if mess else '',
            'leer': (DACH_OHNE_BALKON + '\n\n' if balkon else '') + ('Leer lassen hei\u00dft: Es gibt keine weitere Fl\u00e4che.' if da else 'Leer lassen hei\u00dft: Die App nimmt die Solar-Prognose aus evcc. Gibt es dort keine, plant sie ohne Solarstrom, bis du es nachtr\u00e4gst.' if evcc else 'Leer lassen hei\u00dft: Die App plant ohne Solarstrom, bis du es nachtr\u00e4gst.'),
            'bisher': ('Schon eingetragen:\n' + '\n'.join(da)) if da else ''}


PROGNOSE_FELD = 'Woher kommt die Solar-Prognose?'   # PROGNOSE_WAHL_V1
PROGNOSE_ANDERE = 'Oder ein anderer Sensor (gilt dann statt der Auswahl oben)'


async def prognose_dashboard(hass):
    """PROGNOSE_WAHL_V1: die Integrationen, deren Solar-Prognose das Energie-Dashboard von Home Assistant zeigt, und was sie sagt (PROGNOSE_DASH_V1, wie
    energy/solar_forecast: genau das liest der Plan) -> ({domain}, {'heute', 'morgen': kWh}). Nur gelesen, wirft nie."""
    if 'energy' not in hass.config.components:
        return set(), {}
    try:
        from homeassistant.components.energy.data import async_get_manager
        d = (await async_get_manager(hass)).data or {}
        ids = [i for q in d.get('energy_sources') or [] if q.get('type') == 'solar' for i in q.get('config_entry_solar_forecast') or []]
        E = [e for e in (hass.config_entries.async_get_entry(i) for i in dict.fromkeys(ids)) if e is not None]
    except Exception:   # noqa: BLE001
        return set(), {}
    T = {}
    try:
        from homeassistant.components.energy.websocket_api import async_get_energy_platforms
        from homeassistant.util import dt as dt_util
        import datetime as _dt
        P = await async_get_energy_platforms(hass)
        heute = dt_util.now().date()
        async with asyncio.timeout(20):
            for e in E:
                for iso, wh in (((await P[e.domain](hass, e.entry_id)) or {}).get('wh_hours') or {}).items():
                    d = {heute: 'heute', heute + _dt.timedelta(days=1): 'morgen'}.get(dt_util.as_local(_dt.datetime.fromisoformat(str(iso).replace('Z', '+00:00'))).date())
                    if d:
                        T[d] = T.get(d, 0.0) + float(wh) / 1000.0
    except Exception:   # noqa: BLE001 -- ohne Stundenwerte gilt sie als gerade nicht lesbar
        T = {}
    return {e.domain for e in E}, T


async def prognose_lage(hass, KAT, Z, G, vor, heute=None, form=None, kennwerte=None):
    """PROGNOSE_WAHL_V1: was zur Wahl steht (kern.prognose_angebot), mit dem, was evcc und -- bei bekannten Modulfl\u00e4chen -- die App selbst sagen (Einrichtung und
    Konfigurieren) -> {'angebot', 'vor', 'nein', 'tage'}."""
    try:
        from homeassistant.util import dt as _dt_util
        _kern.PREIS_TZ = _dt_util.get_default_time_zone()   # wie _rechnen: "heute" in der Zeitzone von Home Assistant, auch unter Konfigurieren
    except Exception:   # noqa: BLE001 -- ohne bleibt die Zeitzone des Prozesses
        pass
    dach = any(n.startswith('dach') and n.endswith('_kwp') and w for n, w in (kennwerte or {}).items())
    ev, app, (dash, dt_) = await asyncio.gather(_prognose_holen(hass, quelle='evcc'), _prognose_holen(hass, kennwerte if dach else None), prognose_dashboard(hass))
    A, v, nein = _kern.prognose_angebot(KAT, Z, G, vor, dash, heute, form, ev, dach, dt_)
    return {'angebot': A, 'vor': v, 'nein': nein, 'tage': app['tage']}


def prognose_schema(L):
    """PROGNOSE_WAHL_V1: die Quellen mit dem, was sie f\u00fcr heute und morgen sagen, dazu ein Feld f\u00fcr jede andere Entity."""
    key = vol.Optional(PROGNOSE_FELD, description={'suggested_value': L['vor']}) if L['vor'] else vol.Optional(PROGNOSE_FELD)
    return {key: selector.SelectSelector(selector.SelectSelectorConfig(options=[selector.SelectOptionDict(value=x['id'], label=_kern.prognose_zeile(x, L['tage'])) for x in L['angebot']], mode=selector.SelectSelectorMode.LIST)),
            vol.Optional(PROGNOSE_ANDERE): selector.EntitySelector(selector.EntitySelectorConfig(domain='sensor'))}


def prognose_weiter(KAT, Z, G, L, ein, bestaetigt):
    """PROGNOSE_WAHL_V1: die Eingabe -> (Quelle oder None, fehler {feld: Text}, [S\u00e4tze]). Eine andere Entity wird gepr\u00fcft; Verd\u00e4chtiges geht beim zweiten Mal durch."""
    e = ein.get(PROGNOSE_ANDERE)
    if e:
        x, S, hart = _kern.prognose_pruefen(KAT, Z, G, e)
        if hart or (S and ('prognose', e) not in bestaetigt):
            bestaetigt.add(('prognose', e))
            return None, {PROGNOSE_ANDERE: 'prognose_nein' if hart else 'plausibel_weich'}, ['**%s:** %s' % (_anzeige(Z, e), s) for s in S]
        return x, {}, []
    x = next((x for x in L['angebot'] if x['id'] == ein.get(PROGNOSE_FELD)), None)
    if x and x.get('fehlt') and not x.get('jetzt') and ('prognose', x['id']) not in bestaetigt:   # PROGNOSE_GANZ_V1: ein Teil fehlte auf Dauer
        bestaetigt.add(('prognose', x['id']))
        return None, {PROGNOSE_FELD: 'plausibel_weich'}, ['**%s:** %s' % (x['name'], s) for s in _kern.prognose_zweifel(dict(x, gleiche=False))]
    return x, {} if x else {'base': 'prognose_offen'}, []


PROGNOSE_NEIN_MAX = 3   # mehr Gruende liest niemand


def prognose_platzhalter(L, saetze=()):
    T = ['- Nicht geeignet: %s.' % s.rstrip('.') for s in L['nein'][:PROGNOSE_NEIN_MAX]]
    if len(L['nein']) > PROGNOSE_NEIN_MAX:
        T.append('- %d weitere Sensoren reichen nicht f\u00fcr eine Prognose.' % (len(L['nein']) - PROGNOSE_NEIN_MAX))
    T += list(dict.fromkeys('- %s: %s' % (x['name'].split(',')[0], s) for x in L['angebot'] if not x.get('jetzt') for s in _kern.prognose_zweifel(x)))   # PROGNOSE_GANZ_V1
    if any(not x['stunden'] for x in L['angebot']):
        T.append('- Nur Tageswerte: Die App verteilt sie grob \u00fcber den Tag. Rechnet sie selbst, plant sie genauer. Steht diese Prognose im Energie-Dashboard bei deinen Solarmodulen, nimmt die App die Stundenwerte von dort.')
    return {'befund': '\n'.join(list(saetze) + ([''] if saetze and T else []) + T)}


def prognose_satz(x, tage, heute_rest=False):
    """PROGNOSE_WAHL_V1: ein Satz zum Ergebnis (Abschluss und Konfigurieren)."""
    if x['art'] == 'app' and len(tage or {}) < 2:
        return 'Solar-Prognose: rechnet die App selbst (Wetter von Open-Meteo).'
    return 'Solar-Prognose: %s%s.' % (_kern.prognose_zeile(dict(x, jetzt=False), tage), ' (Wetter: Open-Meteo, CC BY 4.0)' if x['art'] == 'app' else '')


RICHTUNG_FELD = {'netz.w': 'Netz: Was hei\u00dft Plus?', 'pv.w': 'PV: Wie steht die Erzeugung da?'}   # RICHTUNG_V1
RICHTUNG_TAGE = 14   # RICHTUNG_V1: so weit zurueck liest die Einrichtung die Stundenmittel


async def richtung_lesen(hass, Z, netz, pv, akku=False):
    """RICHTUNG_V1: aus dem Verlauf (Recorder, nur lesend; Stundenmittel der letzten 14 Tage, sonst die Zustaende von 48 h) -> {(rolle, entity):
    Ergebnis von kern.richtung_aus_verlauf}, je Quelle. Ohne Recorder, ohne Verlauf oder bei jedem Fehler None (dann fragt die Einrichtung)."""
    R = {(k, e): None for k, q in (('netz.w', netz), ('pv.w', pv)) for e in q or ()}
    ids = list(dict.fromkeys(list(netz or ()) + list(pv or ())))
    if not ids:
        return R
    try:
        import asyncio
        from datetime import datetime, timedelta
        from homeassistant.components.recorder import get_instance, history
        from homeassistant.components.recorder.statistics import statistics_during_period
        from homeassistant.util import dt as dt_util
        ende = dt_util.utcnow()

        def lesen():
            M = {e: {int(r['start'] // 3600): float(r['mean']) for r in L if r.get('mean') is not None} for e, L in statistics_during_period(
                hass, ende - timedelta(days=RICHTUNG_TAGE), None, set(ids), 'hour', {'power': 'W'}, {'mean'}).items()}
            fehlt = [e for e in ids if len(M.get(e) or ()) < 24]   # ohne state_class fuehrt Home Assistant keine Stundenmittel
            if fehlt:
                V = history.get_significant_states(hass, ende - timedelta(hours=PLUS_STUNDEN), ende, fehlt, significant_changes_only=False)
                for e in fehlt:
                    f = {'W': 1.0, 'kW': 1000.0, 'MW': 1e6}.get(((Z.get(e) or {}).get('attributes') or {}).get('unit_of_measurement'))
                    if f:
                        M[e] = {**stunden_mittel([(s_.last_changed.timestamp(), s_.state) for s_ in V.get(e) or []], ende.timestamp(), f), **(M.get(e) or {})}
            return M
        async with asyncio.timeout(20):
            M = await get_instance(hass).async_add_executor_job(lesen)

        T = set.intersection(*[set(M.get(e) or ()) for e in pv]) if pv else set()
        P = {h: sum(abs(M[e][h]) for e in pv) for h in T}   # je Wechselrichter der Betrag: einer kann als Minus dastehen
        stunde = lambda h: dt_util.as_local(datetime.fromtimestamp(h * 3600, dt_util.UTC)).hour
        return {(k, e): _kern.richtung_aus_verlauf(k, M.get(e) or {}, P if k == 'netz.w' else {}, stunde, akku) for k, e in R}
    except Exception as x:   # noqa: BLE001 -- ohne Verlauf bleibt die Frage, nie still falsch
        import logging
        logging.getLogger(__name__).info('Einrichtung: Richtung der Leistungswerte aus dem Verlauf nicht lesbar (%s) -- die Frage bleibt', type(x).__name__)
        return R


def stunden_mittel(reihe, ende, faktor=1.0):
    """RICHTUNG_V1, rein: [(t in s, Zustand)] -> {Stunde seit 1970: zeitgewichtetes Mittel mal faktor} fuer jede Stunde, die mindestens zur Haelfte einen Zahlenwert hat."""
    S = {}
    R = sorted(((float(t), w) for t, w in reihe), key=lambda x: x[0])
    for i, (t, w) in enumerate(R):
        try:
            w = float(w)
        except (TypeError, ValueError):
            continue
        b = R[i + 1][0] if i + 1 < len(R) else ende
        while w == w and t < b:
            h = int(t // 3600)
            d = min(b, (h + 1) * 3600) - t
            s_ = S.setdefault(h, [0.0, 0.0])
            s_[0] += w * d; s_[1] += d
            t += d
    return {h: a / d * faktor for h, (a, d) in S.items() if d >= 1800}


def richtung_feld(L, x):
    """RICHTUNG_V1: der Name des Feldes zur Frage x = (rolle, entity); mehrere Wechselrichter fragen je einen."""
    return RICHTUNG_FELD[x[0]] if x[0] != 'pv.w' or sum(1 for y in L if y[0] == 'pv.w') < 2 else 'PV: Wie steht %s da?' % x[1]


def heiz_wort(t, b):
    """rein: "Heizung oder Fernwaerme" nur, wo es beides gibt (Leser 23.12.2026)."""
    h = set((b or {}).get('heizung') or ())
    return t.replace('Heizung oder Fernw\u00e4rme, mit', 'Heizung, mit' if 'fern' not in h else 'Fernw\u00e4rme, mit') if h == {'fern'} or 'fern' not in h else t


HB_GROESSEN = (('puffer_l', 'puffer.volumen_l'), ('stab_kw', 'heizstab.p_kw'), ('akku_kw', 'hausakku.lade_kw'))   # GLEICH_V1: Kennung im Hausbild -> Angabe der Einrichtung


# WAHL_OFFEN_V1 (22.12.2026, am echten Frontend gesehen): eine Pflicht-Auswahl (vol.Required) ohne Vorgabe zeigt Home Assistant mit der ERSTEN Antwort gewaehlt,
# eine Pflicht-Zahl mit 0 -- eine offene Frage saehe beantwortet aus. Offene Fragen sind darum vol.Optional; der Schritt selbst verlangt die Antwort ('waehlen').


def richtung_schema(L):
    """RICHTUNG_V1: das Formular; L {(rolle, entity): Lage aus kern.richtung_lage} (Einrichtung und Konfigurieren). Vorgewaehlt nur, wofuer etwas spricht oder was heute gilt."""
    S = {}
    for x, l in L.items():
        A, f = _kern.RICHTUNG_ARTEN[x[0]], richtung_feld(L, x)
        vor = None if l['vor'] is None else A[1][0] if l['vor'] else A[0][0]
        S[vol.Required(f, default=vor) if vor else vol.Optional(f)] = selector.SelectSelector(selector.SelectSelectorConfig(
            options=[selector.SelectOptionDict(value=w, label=n) for w, n in A], mode=selector.SelectSelectorMode.LIST))
    return S


def richtung_antwort(L, ein):
    """RICHTUNG_V1: die Eingabe -> {(rolle, entity): {'um', 'grund'}}; "weiss ich nicht" laesst, was heute gilt."""
    D = {}
    for x, l in L.items():
        w = ein.get(richtung_feld(L, x))
        D[x] = {'um': bool(l.get('heute')) if w == 'unklar' else w in ('einsp', 'minus'), 'grund': 'mensch' if w != 'unklar' else 'falscher' if l['grund'] == 'nur_einsp' else 'unklar'}
    return D


def richtung_saetze(Z, L, akku=True):
    """RICHTUNG_V1: je Wert ein Absatz: was er gerade zeigt, was dafuer spricht und wie man es selbst herausfindet."""
    kw = lambda w: '0 W' if round(w) == 0 else ('%s kW' % _kern._zahl_text(round(w / 1000.0, 1))) if abs(w) >= 1000 else '%d W' % round(w)
    A = []
    for (k, e), x in L.items():
        g, heute = x['grund'], x.get('heute')
        s = '**%s** zeigt gerade %s.' % (_anzeige(Z, e), 'nichts' if x['w'] is None else '0 W' if round(x['w']) == 0 else '%+d W' % round(x['w']))
        um = {'verlauf': x.get('verlauf') is True}.get(g)
        if k == 'pv.w':
            s += ' F\u00fcr die App ist Erzeugung ein Plus.'
            s += {True: ' In den letzten Tagen stand hier tags\u00fcber ein Minus.', False: ' In den letzten Tagen stand hier tags\u00fcber ein Plus.'}.get(um, '')
            if g == 'jetzt' and (x['w'] or 0) < 0:
                s += ' Ein Minus bei Sonne hei\u00dft: Der Z\u00e4hler z\u00e4hlt andersherum.'
            elif g == 'nachts':
                s += ' Gibt gerade der Akku \u00fcber diesen Wechselrichter Strom ab, geh\u00f6rt hier ein Plus hin: umdrehen. Zieht der Wechselrichter selbst Strom, stimmt das Minus: so lassen.'
        else:
            s += {True: ' Nach dem Verlauf der letzten Tage z\u00e4hlt er andersherum: Plus hei\u00dft hier Einspeisung.', False: ' Nach dem Verlauf der letzten Tage z\u00e4hlt er wie erwartet: Plus hei\u00dft Bezug.'}.get(um, '')
            s += {'nacht': ' Die PV liefert gerade nichts, also holt dein Haus Strom aus dem Netz.',
                  'wohl': ' Nachts holt dein Haus fast immer Strom aus dem Netz. In den letzten N\u00e4chten stand hier meist ein %s.' % ('Minus' if x.get('verlauf') == 'wohl_anders' else 'Plus'),
                  'haus': ' Zusammen mit der PV geht nur eine Antwort auf.',
                  'nur_bezug': ' Er zeigt nie ein Minus, auch wenn die Sonne viel liefert. Speist dein Haus manchmal Strom ein, zeigt er nur den Bezug.',
                  'nur_einsp': ' Nachts zeigt er immer null, tags\u00fcber steigt er mit der Sonne. '
                               + ('Entweder z\u00e4hlt er andersherum (Plus hei\u00dft Einspeisung), oder das ist nur die Einspeisung oder der Wechselrichter. ' if x.get('akku') else
                                  'So sieht die Einspeisung oder der Wechselrichter aus, nicht der Netzz\u00e4hler. ') +
                               'Gibt es einen anderen Wert f\u00fcr das Netz, nimm ihn: jetzt \u201eWei\u00df ich noch nicht\u201c, danach unter \u201eSensor austauschen\u201c den richtigen w\u00e4hlen.',
                  'ohne_pv': ' Ohne PV und Akku kann dein Haus nur Strom holen. Ein Minus hei\u00dft: Der Z\u00e4hler z\u00e4hlt andersherum.'}.get(g, '')
            if x.get('haus'):
                s += ' Hei\u00dft Plus Bezug, braucht dein Haus gerade %s. Hei\u00dft Plus Einspeisung, braucht es %s.' % (kw(x['haus'][0]), kw(x['haus'][1]))
        if heute is not None:
            s += ' Heute ist eingestellt: %s.%s' % (('Erzeugung steht als %s da' % ('Minus' if heute else 'Plus')) if k == 'pv.w' else 'Plus hei\u00dft %s' % ('Einspeisung' if heute else 'Bezug'), ' Das passt nicht zum Verlauf.' if um is not None and um != heute else '')
        elif x['vor'] is not None and g in ('verlauf', 'nacht', 'wohl', 'haus', 'ohne_pv'):
            s += ' Danach ist unten vorgew\u00e4hlt.'
        if k == 'netz.w' and g != 'nur_einsp':
            s += ('\n\nUnsicher? Schalte einen Wasserkocher ein (etwa 2000 W). Steigt der Wert um etwa 2000, hei\u00dft Plus Bezug. Sinkt er, hei\u00dft Plus Einspeisung. '
                  + ('Mit Akku klappt das nur, wenn er gerade leer ist.' if akku else ''))
        A.append(s)
    return '\n\n'.join(A)


ZEITEN_FELD = {'tag': 'Preis am Tag in Cent je kWh (5 bis 200)', 'nacht': 'Preis in der Nacht in Cent je kWh (0 bis 200)', 'fenster': 'Nachtpreis gilt von bis (z. B. 22:00-06:00)',
               'wochenende': 'Am Wochenende gilt den ganzen Tag der Nachtpreis'}   # PREIS_ZEITEN_V1
ZEITEN_FEHLER = {'leer': 'zeiten_leer', 'euro': 'cent', 'fenster': 'zeiten_text', 'ueberschneiden': 'zeiten_doppelt', 'gleich': 'zeiten_gleich', 'nacht_teurer': 'zeiten_teurer'}
NETZENTGELT_FELD = {'art': 'Hast du ein zeitvariables Netzentgelt?', 'std': 'Standardtarif in Cent je kWh (0 bis 50)', 'hoch': 'Hochtarif in Cent je kWh (0 bis 50)', 'nied': 'Niedrigtarif in Cent je kWh (0 bis 50)',
                    'fh': 'Hochtarif gilt von bis (z. B. 17:00-20:00)', 'fn': 'Niedrigtarif gilt von bis (z. B. 01:00-05:00)', 'q': 'Gilt nur in diesen Monaten (leer = das ganze Jahr)'}
PREIS_FELD = {'art': 'Was zeigt dieser Preis?', 'aufschlag': 'Was kommt je kWh dazu? In Cent, mit Mehrwertsteuer (0 bis 80)', 'mwst': 'Mehrwertsteuer in Prozent (Deutschland 19, erlaubt 0 bis 30)'}


def _fenster_schoen(t):
    """rein: '17 bis 20 Uhr' -> '17:00-20:00'; was die Seite schon liest oder niemand lesen kann, bleibt, wie es ist."""
    if re.fullmatch(r'\s*\d\d?:\d\d\s*-\s*\d\d?:\d\d\s*(,\s*\d\d?:\d\d\s*-\s*\d\d?:\d\d\s*)*', t):
        return t
    try:
        return ', '.join('%s-%s' % z for z in _kern._preis_modul().fenster_text(t))   # noqa: SLF001
    except ValueError:
        return t


async def boerse_dazu(hass):
    """BOERSE_APP_V1: der eigene B\u00f6rsenpreis der App als Zustand (kern.boerse_zustand) oder None, wenn es ihn hier nicht gibt (Land, alte App)."""
    if getattr(hass.config, 'country', None) not in (None,) + _kern.BOERSE_LAENDER:
        return None
    return _kern.boerse_zustand(await _boerse_holen(hass))


def mwst_vor(hass):
    """PREIS_OFFEN_V1: die Mehrwertsteuer, die hier vorgewaehlt dasteht (nur Deutschland), sonst None."""
    return _kern.mwst_vor(getattr(hass.config, 'country', None), getattr(hass.config, 'time_zone', None))


AUFSCHLAG_DE = 20   # Cent je kWh mit Mehrwertsteuer, 2026 (steht im Text der Seite)


def preis_schema(lage, form, vor=None):
    """BOERSE_V1: das Formular zum dynamischen Preis, belegt mit der Form von frueher oder dem Mittel der Reihe (Einrichtung und Konfigurieren); vor = mwst_vor."""
    art, (auf, mwst) = _kern.preis_art_vor(lage, form), _kern.preis_teile(form, vor)
    auf = AUFSCHLAG_DE if auf is None and lage.get('app') and vor == 19 else auf   # in Deutschland steht der uebliche Wert schon da, sichtbar und aenderbar
    N = PREIS_FELD
    zahl = selector.NumberSelector(selector.NumberSelectorConfig(mode=selector.NumberSelectorMode.BOX, step='any'))
    wahl = {} if lage.get('app') else {(vol.Required(N['art'], default=art) if art else vol.Optional(N['art'])): selector.SelectSelector(selector.SelectSelectorConfig(
        options=[selector.SelectOptionDict(value=w, label=t) for w, t in _kern.PREIS_ARTEN], mode=selector.SelectSelectorMode.LIST))}   # BOERSE_APP_V1: dort ist es immer der Boersenpreis
    return {**wahl,
            (vol.Optional(N['aufschlag'], description={'suggested_value': auf}) if auf is not None else vol.Optional(N['aufschlag'])): zahl,
            (vol.Optional(N['mwst'], description={'suggested_value': mwst}) if mwst is not None else vol.Optional(N['mwst'])): zahl}


def preis_weiter(lage, eid, ein, bestaetigt, vor=None):
    """BOERSE_V1: die Eingabe -> (art, Zusatz der Form, fehler {feld: Text}); Weiches geht beim zweiten Mal mit derselben Eingabe durch."""
    N = PREIS_FELD
    art, auf, mwst = 'boerse' if lage.get('app') else ein.get(N['art']), ein.get(N['aufschlag']), ein.get(N['mwst'])
    auf, mwst = (None if w in (None, '') else int(w) if float(w).is_integer() else float(w) for w in (auf, mwst))
    mwst = vor if mwst is None else mwst
    if art not in [w for w, _t in _kern.PREIS_ARTEN]:   # WAHL_OFFEN_V1
        return None, {}, {N['art']: 'waehlen'}
    F = {}
    for t, b in _kern.preis_eingabe(lage, art, auf, mwst).items():
        merk = ('preis', eid, art, auf, mwst, b)
        if b == 'leer' and lage.get('app'):   # BOERSE_APP_V1: ohne ihn waere der Preis im Plan sicher falsch
            F[N[t]] = 'preis_dazu'
            continue
        if b in ('leer', 'komisch', 'euro'):
            if merk in bestaetigt:
                continue
            bestaetigt.add(merk)
        F[N[t]] = {'leer': 'preis_aufschlag', 'komisch': 'preis_komisch', 'euro': 'preis_euro', 'mwst_leer': 'preis_mwst', 'ende_aufschlag': 'preis_ende'}.get(b, 'bereich')
    return art, _kern.preis_zusatz(auf, mwst) if art == 'boerse' and not F else {}, F


def preis_platzhalter(Z, eid, lage, ein=None, vor=None):
    """BOERSE_V1: die Seite nennt die Quelle, ihre Preise und -- mit einer Eingabe -- was daraus wird."""
    z = lambda x: '' if x is None else _kern._zahl_text(round(x, 1))
    erg = ''
    if ein and (ein.get(PREIS_FELD['art']) == 'boerse' or lage.get('app')) and ein.get(PREIS_FELD['aufschlag']) is not None and lage['mittel'] is not None:
        mw = vor if ein.get(PREIS_FELD['mwst']) is None else ein[PREIS_FELD['mwst']]
        erg = '' if mw is None else 'Damit zahlst du gerade im Mittel %s ct je kWh.' % z(_kern.preis_ergebnis(lage, _kern.preis_zusatz(ein[PREIS_FELD['aufschlag']], mw)))
    if lage.get('app'):   # BOERSE_APP_V1
        q = ((Z.get(eid) or {}).get('attributes') or {}).get('quelle')
        return {'heute': 'Gerade ist er nicht abrufbar, das holt die App nach.' if lage['mittel'] is None else 'Heute liegt er im Mittel bei %s ct je kWh (von %s bis %s, ohne Mehrwertsteuer).%s' % (
            z(lage['mittel']), z(lage['von']), z(lage['bis']), ' Quelle: %s.' % q if q else ''), 'ergebnis': erg}
    return {'quelle': _anzeige(Z, eid), 'mittel': z(lage['mittel']), 'von': z(lage['von']), 'bis': z(lage['bis']), 'ergebnis': erg}


def _ganz(w):
    """Zahl aus einem Zahlenfeld: 32.0 -> 32; leer -> None."""
    return None if w in (None, '') or isinstance(w, bool) else int(w) if float(w).is_integer() else float(w)


def _worum(gid, plaetze):
    """Worum es auf dieser Seite geht: nur, was es in diesem Haus gibt (22.12.2026, Leser: "Hausakku und Zusatzakku", obwohl nur einer da war)."""
    L = [t for p, t in {'strom': (('netz', 'Netz'), ('pv', 'PV')), 'speicher': (('hausakku', 'Hausakku'), ('zusatzakku', 'Zusatzakku'))}.get(gid, ()) if p in plaetze]
    return ' und '.join(L or {'strom': ['Netz und PV'], 'speicher': ['Hausakku und Zusatzakku']}.get(gid, []))


ETAPPEN = (   # FORTSCHRITT_V1: die fuenf Etappen der Einrichtung, wie sie oben auf der Seite stehen (frontend/einrichten.js ETAPPEN)
    ('haus', 'stufe1', 'bild', 'bild_falsch', 'bild_fehlt'), ('evcc', 'stufe2', 'zweiter'),
    ('strom', 'speicher', 'auto', 'waerme_waermepumpe', 'waerme_puffer', 'waerme_warmwasser', 'waerme_heizstab', 'waerme_holzkessel', 'waerme_heizkessel', 'waerme_solarthermie', 'waerme_haus', 'waerme_nebengebaeude',
     'geraete', 'stellen', 'umgebung', 'steuerung', 'helfer'),
    ('richtung', 'prognose', 'dach', 'dach_wr', 'planung', 'verbrauch', 'verbrauch_stimmt', 'tarif', 'preis', 'preis_app', 'zeiten', 'netzentgelt', 'griffe', 'griffe_rezept', 'griffe_wert'), ('regeln', 'abschluss'))


def _punkte(nr, n):
    """BILD_V1: Schrittanzeige als Punkte (erledigt/jetzt gefuellt, offen leer); ab 13 Schritten keine Punkte, nur die Zahl."""
    if n < 2 or n > 12:
        return ''
    return '\u25cf' * nr + '\u25cb' * max(0, n - nr)

class _MitGeraeten(dict):
    """STELLEN_SPERRE_V1: der Entwurf fuer rechne_abschluss mit dem Geraete-Auszug daran (die Signatur (Z, entwurf) bleibt)."""

    def __init__(self, entwurf, geraete):
        super().__init__(entwurf)
        self.geraete = geraete


def rechne_abschluss(Z, entwurf):
    with _kern.SPERRE:
        return _kern.abschluss(Z, {'entwurf': {k_: w_ for k_, w_ in entwurf.items() if k_ != 'von_vorn'}, 'geraete': getattr(entwurf, 'geraete', None)})   # STELLEN_SPERRE_V1: mit dem Geraete-Auszug (zwei Schreiber)


_HOST = re.compile(r'^[A-Za-z0-9]([A-Za-z0-9-]{0,61}[A-Za-z0-9])?(\.[A-Za-z0-9]([A-Za-z0-9-]{0,61}[A-Za-z0-9])?)*\Z')   # DISCOVERY_V1


def discovery_adresse(config):
    """DISCOVERY_V1: die Meldung der App ({host, port, ...}) -> (adresse 'http://host:port', None) oder (None, Grund). Rein, ohne I/O.
    Der Host ist der Name der App im Supervisor-Netz (socket.gethostname() in der App) oder eine IPv4-Adresse; der Port eine Zahl 1..65535."""
    if not isinstance(config, dict):
        return None, 'Meldung ist kein Objekt'
    host, port = config.get('host'), config.get('port')
    if not isinstance(host, str) or not host.strip():
        return None, 'ohne host'
    host = host.strip()
    if len(host) > 253 or not _HOST.match(host):
        return None, 'host ungueltig'
    if isinstance(port, str) and port.strip().isdigit():
        port = int(port.strip())
    if isinstance(port, bool) or not isinstance(port, int):
        return None, 'ohne port'
    if not 0 < port < 65536:
        return None, 'port ausserhalb 1..65535'
    return 'http://%s:%d' % (host, port), None


class EnergiesteuerungFlow(ConfigFlow, domain=DOMAIN):
    """Der Baum: Stufe 1, Stufe 2, Werte je Gruppe, Abschluss."""
    VERSION = 1

    @classmethod
    @callback
    def async_get_supported_subentry_types(cls, config_entry: ConfigEntry) -> dict[str, type[ConfigSubentryFlow]]:
        """GERAET_ASSISTENT_V1: "Geraet hinzufuegen" am Eintrag (Subentry-Typ geraet) -- der Assistent endet mit einem Entwurf, nie mit einem Subentry."""
        return {SUBENTRY_TYP: GeraetFlow}

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """OPTIONEN_V1 (Paket 13): Konfigurieren am Eintrag -- Geraete, Ziele, Einstellungen (optionen.py). Ohne OPTIONEN: kein Konfigurieren (1.14.0)."""
        return OptionenFlow()

    @classmethod
    @callback
    def async_supports_options_flow(cls, config_entry: ConfigEntry) -> bool:
        return OPTIONEN

    def __init__(self):
        self._preise_ha = {}   # PREIS_GLEICH_V1: die Preise, die Home Assistant nur auf Abruf hergibt
        self._boerse = None   # BOERSE_APP_V1: None = noch nicht gefragt, {} = gibt es hier nicht
        self._Z = self._E = self._V = self._KAT = self._G = None
        self._E0 = None        # V14: die erste Rechnung (ohne Antworten) -- ihre Annahmen gelten fuer alles, was Stufe 1 nicht beantwortet
        self._antw = {}        # Knoten -> Antwort (Stufe 1 und 2)
        self._ziele = {}
        self._schreibt = {}    # GERAET_SCHREIBT_V1: {entity: 'geraet:Name'}, was die App an ihren Geraeten schaltet (Neu konfigurieren)
        self._stand = None     # am Neu-konfigurieren-Flow: Kennwerte, Umrechnungen und Antworten von heute (KENNWERT_WEG_V1)
        self._leer_gewollt = set()   # FELD_LEER_V1: freiwillige Rollen, die der Mensch geleert hat
        self._angenommen = {}   # ANNAHME_V1: {platz.kennwert: Zahl}, die die App annimmt, weil der Mensch sie nicht kennt
        self._angabe_weg = set()
        self._dach_benannt = False   # DACH_NAME_V1
        self._wr_mess = None   # HYBRID_PV_V1: die Auswahl fuer den Messwert eines Wechselrichters; None = nur die Ausgaenge, die die App schon liest
        self._dach_mess = None   # PV_SCHNEE_V1: die Auswahl fuer den Messwert einer Flaeche; None = nicht gefragt
        self._wr = None   # PV_WR_V1: die Wechselrichter (kern.wr_lesen); None = nicht je Flaeche gefragt
        self._wr_nr, self._dach_fertig = None, False
        self._gebraucht = set()   # STELLER_BRAUCHT_V1
        self._hart_alt = object()   # Merkzeichen: diese Angabe hat noch niemand gemacht
        self._empfohlen = set()   # LADEKABEL_V1: freiwillige Werte, ohne die etwas im Plan fehlt und fuer die es keinen Vorschlag gibt
        self._sw_dazu = set()     # SCHALT_TEILE_V1: Fragen, die der Schaltweg mitzeigt, weil ihre heutige Antwort zur neuen nicht mehr passt
        self._entwurf_offen = None   # REKONF_ENTWURF_V1: Zeit eines gesendeten, nicht uebernommenen Entwurfs, der aelter ist als der laufende Stand
        self._wahl = {}        # Rolle -> Entity | [Entity]; die sicher erkannten von Anfang an
        self._zaehler_tag = set()   # GESAMT_TAG_V1: der Mensch hat gesagt, dieser Zaehler beginnt jede Nacht bei 0
        self._helfer_neu = set()   # ABSCHLUSS_KLAR_V1: Entities, die der Schritt helfer eben angelegt hat (liefern erst ab dem naechsten Messwert)
        self._verbr = []       # gewaehlte Geraete [{'entity', 'platz', 'text'}]
        self._schalt = set()
        self._stellen_wahl = []   # STELLEN_FRAGE_V1: die gewaehlten Einstellungen (Angebot der Frage stellen)
        self._helfer = {}         # HELFER_FRAGE_V1: was der Schritt helfer gerade anbietet {'tag': [entity], 'akku': [entity]}
        self._heute_ent = {}   # HEUTE_BLEIBT_V1: {entity: [rolle]} -- was heute eingerichtet ist (Neu konfigurieren)
        self._netz_heute = None   # NUR_BEZUG_V1: der Netzwert, der heute gilt (Neu konfigurieren)
        self._dreh = {}        # RICHTUNG_V1: {(rolle, entity): {'um': umdrehen, 'grund'}}
        self._dreh_heute = {}  # RICHTUNG_V1: {rolle: [entity]}, was der Standort heute dreht
        self._richtung = {}    # RICHTUNG_V1: die offenen Fragen {(rolle, entity): Lage}
        self._norm_form = {}   # NORM_WAHL_V1: {rolle: Form summe|paar} -- die Rolle zeigt in der Wahl auf ihre Norm-Entity (Zustand in self._Z gebildet)
        self._helfer_alt = {}   # HELFER_ERST_PRUEFEN_V1: die Wahl vor der Helfer-Seite
        self._helfer_gefragt = set()   # HELFER_FRAGE_V1: jede Frage hoechstens einmal je Durchlauf
        self._plus = None   # PLUS_VERLAUF_V1: {quelle: laden|entladen|None} aus dem Verlauf
        self._stellen = []        # STELLEN_FRAGE_V1: [{'geraet', 'stellweg'}] fuer kern.entwurf_bauen
        self._st_i = 0
        self._stellen_angebot = []   # STELLEN_SPERRE_V1: das Angebot der Geraete-Seite, wie zuletzt gezeigt
        self._seiten = []      # [(gruppe, rollen, sicher)] aus kern.werte_seiten
        self._i = 0
        self._AB = None
        self._entwurf = None
        self._hinweise = []
        self._angabe_heute = {}   # ZAHL_UEBLICH_V1: Neu konfigurieren -- die Zahlen des laufenden Standorts
        self._angabe = {}      # V13: '<platz>.<kennwert>' -> Zahl (die Antworten auf kern.angaben)
        self._pause = self._pause_heute = None   # HEIZPAUSE_V1: ebenso die Zeiten, in denen der Heizkreis steht
        self._ruhe = self._ruhe_heute = None   # HAUS_REGELN_V1: Ruhezeiten der W\u00e4rmepumpe, eben angegeben und vom laufenden Standort (None: nichts gesagt)
        self._kann_pause = False   # HEIZPAUSE_V1
        self._kann_app = set()   # NACHLADEN_GRENZEN_V1
        self._regeln_fertig, self._kann_regeln = False, None
        self._tarif = False    # V13: die Seite tarif ist durch
        self._planung_da = None   # PLANUNG_NACH_WERTEN_V1: None = noch bei den Fragen zum Haus, False = die Werte stehen fest, True = die Seite planung ist durch
        self._vb = None        # VERBRAUCH_FRAGE_V1: die Seite zum Jahresverbrauch (verbrauch.Seite), None = noch nicht gezeigt
        self._vb_fertig = False
        self._dach = None      # DACH_FRAGE_V1: die Modulflaechen (Liste) oder None = noch nicht gefragt
        self._prognose = None      # PROGNOSE_WAHL_V1: die gewaehlte Quelle der Solar-Prognose (kern.prognose_angebot), None = noch nicht gefragt
        self._prognose_l = None    # PROGNOSE_WAHL_V1: was zur Wahl steht
        self._prognose_tage = {}   # PROGNOSE_WAHL_V1: was die Modulflaechen bringen {datum: kWh}
        self._dach_i = 0       # die Flaeche, die gerade auf der Seite steht
        self._preis = None     # BOERSE_V1: {'quelle', 'art', 'zusatz'} der beantworteten Frage zum dynamischen Preis
        self._preis_alt = {}   # BOERSE_V1: die Form der Preis-Reihe, die heute gilt (Neu konfigurieren) -- ohne Frage bleibt sie
        self._zeiten = None    # PREIS_ZEITEN_V1: die Form des Tag- und Nachtpreises (kern.zeiten_form), None = noch nicht gefragt
        self._zeiten_alt, self._zonen_alt = None, []   # PREIS_ZEITEN_V1: was heute gilt (kern.preis_zonen_heute)
        self._kann = None   # KANN_V1: was die laufende App kann (GET standort: kann), None = noch nicht gefragt
        self._zeiten_ok = None   # PREIS_ZEITEN_V1: kann die App damit rechnen? None = noch nicht gefragt
        self._netz_fertig = False   # PREIS_ZEITEN_V1: die Seite zum zeitvariablen Netzentgelt ist durch
        self._adresse = None   # DISCOVERY_V1: die Adresse aus der Meldung der App
        self._holt = False   # APP_HOLEN_V1: der Mensch hat das Installieren der App bestaetigt
        self._live = {}
        self._hk_heil = None   # HK_EHRLICH_V1: True = ein Ger\u00e4t der App stellt die Heizkurve, False = keins, None = die App hat es noch nicht gesagt
        self._app_ger = []     # GERAET_NAME_V1: [{'id', 'messung'}] der Geraete, die die App schaltet
        self.summe = set()   # PV_KLAR_V1: Felder, deren Sensoren zusammengezaehlt werden
        self._wichtig = set()  # PFLICHT_EHRLICH_V1: Pflicht-Messwerte, die sich ueberspringen lassen (_plausibel: pflicht_leer statt pflicht_hart)
        self._von_vorn = False   # VON_VORN_V1: leer begonnen, obwohl schon ein Haus laeuft -- die App mischt dann nichts von frueher in den Entwurf
        self._erst = False     # ERSTKONTAKT_V1: Neu konfigurieren am Eintrag der App, aber eingerichtet ist noch nichts
        self._rekonf = None    # REKONF_V1: am Neu-konfigurieren-Flow {'rolle', 'standort', 'grund'}, sonst None
        self._geraete_vor = None   # REKONF_V1: die Geraete des Standorts (Entities), bis die Geraete-Seite sie bestaetigt
        self._geraete_platz = {}   # REKONF_V1: Entity eines Geraets -> sein Platz am Standort (None = Geraet ohne Platz)
        self._hb = None            # HAUSBILD_V1: die Antworten der Fragen zum Haus {frage: wert}, auch zur\u00fcckgenommene (Vorwahl); None = noch nicht angefangen
        self._hb_fertig = set()    # HAUSBILD_V1: diese Fragen hat der Mensch best\u00e4tigt
        self._ziele_stand = {}     # HAUSBILD_V1: die Ziele von heute (Neu konfigurieren)
        self._hb_anfang = None     # HAUSBILD_V1: womit er angefangen hat (Texte), f\u00fcr "nichts ge\u00e4ndert"
        self._gesagt = set()        # HEIZKURVE_AUS_V1: die Fragen, wer was schaltet, die der Mensch auf einer Seite gesehen und beantwortet hat
        self._sw_teil = None        # SCHALT_TEILE_V1: Neu konfigurieren nur fuer eine Frage, wer was schaltet (kern.schalt_teile)
        self._teil = None          # TEIL_V1: Neu konfigurieren fuer einen neuen Teil (context dewo_teil = Knoten des Baums) -- nur seine Seiten
        self._nur = None           # NUR_PFLICHT_V1/TEIL_V1: welche Felder gezeigt werden (Funktion Rolle -> bool), None = alle
        self._akku_zwei = False   # ... und fuer beide
        self._akku_ein = None      # AKKU_RICHTUNG_V1: der eine Wert, den der Mensch fuer Laden oder Entladen genommen hat
        self._ersatz_weg = set()   # FELDER_KNAPP_V1: Pflicht-Werte ohne Feld, weil ihr Ersatz da ist
        self._still = []           # NUR_PFLICHT_V1: [(rolle, Vorschlag)] ohne Frage uebernommen bzw. leer gelassen
        self._gr_leer = None       # NETZLADEN_OHNE_GRIFF_V1: die leeren Felder der Seite griffe_wert, die der Mensch schon gesagt bekam
        self._gr_vor = {}          # GRIFF_STEHT_V1: was auf griffe_wert schon eingegeben war, wenn die Seite griffe noch einmal kommt
        self._gr_satz = []         # GRIFFE_EINRICHTUNG_V1: Saetze, mit denen die Seite griffe nach einem Befund ohne Feld wiederkommt
        self._geraet_alt = {}      # GRIFFE_EINRICHTUNG_V1: das Geraet des vorigen Entwurfs je Stellweg (Neu konfigurieren: seine uebrigen Felder bleiben)
        self._hb_stab_da = False   # HEIZSTAB_HIER_V1: eben am Warmwasser angekreuzt, wo er steckt, ist offen
        self._gr_neu = set()   # GRIFFE_EINRICHTUNG_V1: Stellwege, die heute ueber HA stellen, ohne bekannte Griffe (Neu konfigurieren aus dem Zustand)
        self._bestaetigt = set()   # PLAUSIBEL_V1: (rolle, entity) bzw. (rolle,) -- nach einem zweiten Weiter angenommen
        self._befund = []          # PLAUSIBEL_V1: die Saetze der letzten Pruefung auf dieser Seite
        self._seiten_voll = []     # TEIL_V1: die Seiten vor dem Filter
        self._gibt_nicht = set()   # PFLICHT_WAHL_V1: Pflichten, die es am Standort ausdruecklich nicht gibt
        self._teil_neu = set()     # TEIL_V1: die Plaetze des Teils
        self._weg_vor = {}         # WEG_SONST_V1: beim letzten Mal gewaehlt an einem Teil, das mit einem anderen wegfiel
        self._akku_drin = ()       # AKKU_DOPPELT_V1 beim Neu konfigurieren: Laden und Entladen, die in der PV-Leistung schon stecken
        self._griffe = {}          # GRIFFE_EINRICHTUNG_V1: {stellweg: {griff: [Setzung]}} -- fertig gepr\u00fcft
        self._gr_rez = {}          # GRIFF_REZEPT_V1: {stellweg: 'fertig' | 'selbst'} -- die Wahl auf der Seite griffe_rezept
        self._gr_a = None          # GRIFFE_EINRICHTUNG_V1: der Stellweg der Seite
        self._gr_ent = {}          # GRIFFE_EINRICHTUNG_V1: {(griff, i): entity} der Seite griffe
        self._evcc_gefragt, self._evcc_url, self._evcc_z, self._evcc_stumm = False, '', {}, ''   # EVCC_DIREKT_V1
        self._gr_fertig = set()    # GRIFFE_EINRICHTUNG_V1: Stellwege, deren Seiten durch sind

    # ---------------------------------------------------------------- DISCOVERY_V1: die App meldet sich
    async def async_step_hassio(self, discovery_info: HassioServiceInfo) -> ConfigFlowResult:
        """Supervisor-Discovery der App: ohne Eintrag die Adresse merken und einmal bestaetigen lassen; mit Eintrag nichts (HA bricht bei
        single_config_entry schon vorher ab -- hier noch einmal, falls der Flow direkt gestartet wird); kaputte Meldung: Abbruch mit Grund."""
        if self._async_current_entries(include_ignore=False):
            return self.async_abort(reason='single_instance_allowed')
        adresse, grund = discovery_adresse(discovery_info.config)
        if adresse is None:
            return self.async_abort(reason='discovery_kaputt', description_placeholders={'grund': grund})
        await self._async_handle_discovery_without_unique_id()   # ein Flow je Integration; beim HA-Start wiederholte Meldungen laufen auf already_in_progress
        self._adresse = adresse
        self.context['title_placeholders'] = {'adresse': adresse}
        return await self.async_step_hassio_confirm()

    async def async_step_hassio_confirm(self, user_input=None) -> ConfigFlowResult:
        if user_input is not None:
            return self._nur_eintrag(self._adresse)
        return self.async_show_form(step_id='hassio_confirm', description_placeholders={'adresse': self._adresse})

    # ---------------------------------------------------------------- APP_HOLEN_V1, EIN_WEG_V2: zuerst die App, dann die Fragen auf der eigenen Seite (dort gibt es Zurueck)
    def _nur_eintrag(self, adresse=None) -> ConfigFlowResult:
        """der Eintrag ohne eine einzige Frage zum Haus; die stellt danach die Seite. Der letzte Satz des Fensters fuehrt dorthin (create_entry)."""
        if adresse and self._seite_geht():   # wer im Fenster auf "Fertigstellen" statt auf den Link tippt, findet den naechsten Schritt als Meldung
            _app_holen.weiter_sagen(self.hass)
        return self.async_create_entry(title='DEWO Energiesteuerung', description='app' if adresse is None and self._holt else 'default', data=dict(
            {'version': INTEGRATION_VERSION}, **({'adresse': adresse, 'quelle': 'app'} if adresse else {}), **({_app_holen.MERKER: True} if self._holt else {})))

    def _seite_geht(self) -> bool:
        from . import BLAETTERN
        from .einrichten import EIN_WEG
        return _app_holen.APP_HOLEN and BLAETTERN and EIN_WEG and 'frontend' in self.hass.config.components

    async def _zuerst_die_app(self) -> ConfigFlowResult:
        n_ = await neustart_noetig(self.hass)
        if n_:
            return self.async_abort(reason='neustart', description_placeholders={'geladen': n_[0], 'neu': n_[1]})
        from .gesicht import DATEI as _motor
        if await self.hass.async_add_executor_job(os.path.isfile, self.hass.config.path(*_motor)):   # die App laeuft auf einem eigenen Rechner
            return self._nur_eintrag()
        l_ = await _app_holen.lage(self.hass)
        if l_['art'] == 'da':
            return self._nur_eintrag(l_['adresse'])
        if l_['art'] == 'ohne':
            return self.async_abort(reason='ohne_apps')
        if l_['art'] == 'unklar':
            return self.async_abort(reason='apps_unklar')
        return self.async_show_form(step_id='app_steht' if l_['art'] != 'fehlt' else 'app_fehlt', last_step=True)

    async def async_step_app_fehlt(self, user_input=None) -> ConfigFlowResult:
        if user_input is None:
            return await self._zuerst_die_app()
        self._holt = True
        return self._nur_eintrag()

    async_step_app_steht = async_step_app_fehlt

    # ---------------------------------------------------------------- rechnen
    async def async_step_user(self, user_input=None) -> ConfigFlowResult:
        if self._seite_geht():   # EIN_WEG_V2 (30.12.2026, Nutzer: "weiterhin nervt es, dass es kein Zurueck gibt"): das Fenster von Home Assistant stellt keine Fragen mehr zum Haus
            return await self._zuerst_die_app()
        r = await self._rechnen()
        return r if r is not None else await self._baum_start()

    async def _rechnen(self):
        """Zustaende, Registry und Vorschlag (im Executor) -> None, sonst der Abbruch mit Grund. REKONF_V1: aus async_step_user, auch fuer Neu konfigurieren."""
        n_ = await neustart_noetig(self.hass)   # NEUSTART_V1
        if n_:
            return self.async_abort(reason='neustart', description_placeholders={'geladen': n_[0], 'neu': n_[1]})
        Z = zustaende(self.hass)
        if not Z:
            return self.async_abort(reason='keine_zustaende')
        self._preise_ha = await _preis_aktion.zustand(self.hass, Z)   # PREIS_GLEICH_V1
        Z.update(self._preise_ha)
        ER, DR = registry(self.hass)
        try:
            from homeassistant.util import dt as _dt_util
            _kern.PREIS_TZ = _dt_util.get_default_time_zone()   # PREIS_WAHL_V1: "heute" der Preisreihen in der Zeitzone von Home Assistant
        except Exception:   # noqa: BLE001 -- ohne bleibt die Zeitzone des Prozesses
            pass
        try:
            self._E, self._V, self._G, self._KAT = await self.hass.async_add_executor_job(rechne_vorschlag, Z, ER, DR)
        except Exception as x:   # noqa: BLE001 -- jeder Rechenfehler beendet den Dialog mit Grund, nie still
            return self.async_abort(reason='rechenfehler', description_placeholders={'fehler': '%s: %s' % (type(x).__name__, _kern._maske(x)[:200])})
        self._Z = Z
        self._z_norm()   # NORM_WAHL_V1
        self._E0 = self._E
        self._wahl = {o['rolle']: o['entity'] for o in self._E['ohne_frage']}
        return None

    async def _leer_beginnen(self):
        """VON_VORN_V1 (26.12.2026, Echtfall zweites Haus: "bzw hab ich keinen Button gefunden"): dieselben Fragen wie beim ersten Mal, nichts vorbelegt."""
        if 'von_vorn' not in app_kann(await _standort_holen(self.hass)):
            return self.async_abort(reason='app_antwortet_nicht')
        self._von_vorn = True
        return await self._baum_start()

    # ---------------------------------------------------------------- REKONF_V1: Neu konfigurieren am Eintrag
    async def async_step_reconfigure(self, user_input=None) -> ConfigFlowResult:
        """REKONF_V1: derselbe Baum wie die Einrichtung am bestehenden Eintrag (auch am Eintrag der App aus der Discovery), vorbelegt mit dem Standort
        (/config/energiesteuerung/anzeige.json, nur gelesen: Antworten des Baums, Werte, Geraete -- nie ja ohne Platz). Hat dieser Nutzer auf der Seite
        bei einer Rolle 'Aendern ...' gewaehlt (energiesteuerung/aendern_vormerken, 10 min), geht es nach Stufe 1 und 2 direkt zur Seite dieser Rolle.
        Ergebnis ist nur der Entwurf (entwurf.schreiben); der Eintrag bleibt, wie er ist (seine Daten tragen den Standort nicht), kein Neuladen."""
        self._get_reconfigure_entry()   # wirft, wenn der Flow an keinem Eintrag haengt
        r = await self._rechnen()
        if r is not None:
            return r
        if self.context.get('dewo_von_vorn') is True:   # VON_VORN_V1
            return await self._leer_beginnen()
        rolle = _rekonf.holen(self.hass.data.get(_rekonf.VORMERK), _nutzer(), time.monotonic())
        res = await self.hass.async_add_executor_job(anzeige_lesen, self.hass.config.path(*ANZEIGE_DATEI))
        if not res.get('ok') and not (REKONF_ENTWURF and (await self.hass.async_add_executor_job(_entwurf_lesen, self.hass.config.path()))[0]):   # ERSTKONTAKT_V1: die App hat den Eintrag selbst angelegt (Discovery), eingerichtet ist noch nichts
            da_ = await _anlage_da(self.hass)
            if da_ is None:
                return self.async_abort(reason='app_antwortet_nicht')
            if not da_ and res.get('fehlt'):   # derselbe Weg wie die Ersteinrichtung: nur, was sein muss
                self._erst = True
                return await self._baum_start()
            res = await self.hass.async_add_executor_job(anzeige_lesen, self.hass.config.path(*ANZEIGE_DATEI))
        S = _rekonf.standort_aus_anzeige(res.get('anzeige'), self._KAT) if res.get('ok') else None
        self._rekonf = {'rolle': rolle, 'standort': S, 'grund': '' if S is not None else str(res.get('grund') or 'Anzeige-Modell in falscher Form'), 'quelle': 'standort'}
        t_ = self.context.get('dewo_teil')   # TEIL_V1: ein Knoten des Baums (context oder vom Menue Konfigurieren vorgemerkt als 'teil:<knoten>'), sonst nichts
        if isinstance(rolle, str) and rolle.startswith('teil:'):
            t_, rolle = t_ or rolle[5:], None
            self._rekonf['rolle'] = None
        if isinstance(t_, str) and t_ in dict(_kern.teil_auswahl(self._KAT)):
            self._teil = t_
            self._rekonf['rolle'] = None   # ein Teil schlaegt die vorgemerkte Rolle
        self._sw_teil = next((x for x in _kern.schalt_teile(self._KAT) if x['id'] == t_), None)
        if self._sw_teil is not None:
            self._teil, self._rekonf['rolle'] = t_, None
        E_g = None   # GRIFFE_EINRICHTUNG_V1: der Entwurf, wenn er vorbelegt
        if REKONF_ENTWURF:   # REKONF_ENTWURF_V1: ein gesendeter Entwurf, juenger als der laufende Stand (oder ohne lesbaren Stand), gewinnt -- die Handwahl bleibt
            E_, um_ = await self.hass.async_add_executor_job(_entwurf_lesen, self.hass.config.path())
            SE = _rekonf.standort_aus_entwurf(E_, self._KAT) if E_ is not None else None
            if SE is not None and (S is None or um_ > (res.get('datei_um') or 0)):
                self._rekonf.update(standort=SE, quelle='entwurf', laeuft=S is not None)
                S = SE
                E_g = E_
                if E_.get('von_vorn') is True:   # VON_VORN_V1: an einem leer begonnenen Entwurf weitermachen -- ausser die App hat ihn schon uebernommen (das Anzeige-Modell kommt spaeter)
                    da_ = await _standort_holen(self.hass)
                    if da_.get('ok') is not True:   # ohne die App laesst sich das nicht sagen; falsch geraten fielen beim naechsten Uebernehmen spaetere Aenderungen weg
                        return self.async_abort(reason='app_antwortet_nicht')
                    self._von_vorn = not da_.get('uebernommen_um') or _entwurf_wartet(um_, da_['uebernommen_um']) is not None
                if _kern.NORM_WAHL:   # NORM_WAHL_V1: Summe und Paar aus dem Entwurf -- die Wahl zeigt auf die Norm-Entity, ihr Zustand kommt aus den Quellen
                    self._norm_form = _kern.norm_wahl_aus(self._KAT, E_)
                    self._z_norm()
                self._ziele.update(self._ziele_beantwortet(S['ziele'], S))
                self._entwurf_heute = {'kennwerte': {d_['platz']: d_.get('kennwerte') for d_ in E_.get('dinge') or [] if isinstance(d_, dict) and isinstance(d_.get('platz'), str)},
                                       'steller': {a_: w_ for a_, w_ in _kern.steller_im_entwurf(self._KAT, E_).items()}, 'bausteine': E_.get('bausteine'), 'normierung': E_.get('normierung'),
                                       'antworten': E_.get('antworten')}   # ANNAHME_MERKEN_V1
        if S is not None:
            heute_ = REKONF_HEUTE and self._rekonf.get('quelle') == 'standort'
            st_ = await _standort_holen(self.hass) if heute_ else {}
            if heute_ and REKONF_ENTWURF and E_ is not None:
                self._entwurf_offen = _entwurf_wartet(um_, st_.get('uebernommen_um'))
            if heute_ and not st_.get('ok') and not st_.get('ohne_motor'):   # REKONF_LIVE_V1: ohne die Auskunft der App stuenden Vorgaben statt der heutigen Ziele, Steller und Umrechnungen da -- lieber gleich sagen
                return self.async_abort(reason='app_antwortet_nicht')
            self._antw = _rekonf.antworten_heute(S, self._entwurf_heute['kennwerte'] if E_g is not None else st_.get('kennwerte'))
            if heute_:   # REKONF_HEUTE_V1 (21.12.2026): was heute gilt, steht vorgewaehlt -- nie die Vorgabe statt der Wahl
                if st_.get('ok'):
                    self._rekonf['st'] = st_
                    self._hk_heil = _hk_stellt(st_)   # HK_EHRLICH_V1
                    if _kern.NORM_WAHL and isinstance(st_.get('normierung'), dict):   # ROLLEN_NORM_V1: wie beim Entwurf -- die Wahl zeigt die Quellen
                        S = self._rekonf['standort'] = _rekonf.quelle_statt_norm(S, st_['normierung'], KAT=self._KAT)   # REKONF_LIVE_V1: auch die Seiten nach Stufe 2 lesen die Quellen
                        self._norm_form = _kern.norm_wahl_aus(self._KAT, st_)
                        self._z_norm()
                    self._ziele.update(self._ziele_beantwortet({z_: w_ for z_, w_ in (st_['ziele'].items() if isinstance(st_.get('ziele'), dict) else ()) if w_ in ((self._KAT['ziele'].get(z_) or {}).get('werte') or [])}, S))   # REKONF_LIVE_V1
                    self._heute(st_, S)
            elif REKONF_HEUTE and E_g is not None:   # derselbe Weg, solange die App den Entwurf noch nicht uebernommen hat
                hk_ = await _standort_holen(self.hass)   # HK_EHRLICH_V1: was heute die Heizkurve stellt, weiss nur die App, nicht der Entwurf
                self._hk_heil = _hk_stellt(hk_) if hk_.get('ok') else self._entwurf_heute['steller'].get('heizkurve') == 'ha_profil'
                self._heute(self._entwurf_heute, S)
            if any(isinstance(f_, dict) and f_.get('quelle') == _kern.BOERSE_EID for f_ in ((self._entwurf_heute if E_g is not None else st_).get('normierung') or {}).values()):   # BOERSE_APP_V1
                await self._boerse_laden()
            if HEUTE_BLEIBT:   # HEUTE_BLEIBT_V1: ab hier kennt die Einrichtung auch, was Home Assistant gerade nicht kennt
                self._heute_ent = _rekonf.heute_rollen(S, (self._entwurf_heute if E_g is not None else st_).get('normierung'), self._KAT)
                self._z_norm()
            K_ = self._KAT['eintraege']
            for f_ in self._E['fragen']:   # STELLWEG_VOR_V1 (20.12.2026, Fund Test Teil): traegt der Standort Rollen eines Stellwegs, steht seine Frage auf dem Steller der Vorgabe -- sonst fielen sie still aus dem Entwurf (stellweg_aus)
                if f_.get('art') == 'adapter' and f_['id'] not in self._antw and any(K_.get(k, {}).get('adapter') == f_['adapter'] and v not in (None, '', []) for k, v in S['wahl'].items()):
                    w_ = next((w for w in f_['werte'] if _kern.stellt_selbst(self._KAT, f_['adapter'], w)), None)
                    if w_ is not None:
                        self._antw[f_['id']] = w_
            for a_, fid_, _kn, _t in (getattr(_kern, 'HK_FRAGEN', ()) if getattr(_kern, 'HK_FRAGE', False) else ()):   # HK_FRAGE_V1: traegt der Standort Rollen der Heizkurve, steht ihre Frage auf ja -- sonst fielen sie still aus dem Entwurf
                if fid_ not in self._antw and any(K_.get(k, {}).get('adapter') == a_ and v not in (None, '', []) for k, v in S['wahl'].items()):
                    self._antw[fid_] = 'ja'
            Q_ = E_g if E_g is not None else self._rekonf.get('st')   # ANTWORTEN_V1 / FEHLT_HIER_V1: was der Mensch beim letzten Mal gesagt hat
            self._antw = _rekonf.antworten_gespeichert(self._antw, Q_, S['plaetze'])
            stq_ = self._entwurf_heute if E_g is not None else st_
            self._antw = _rekonf.hb_antworten(self._antw, dict(S, ziele=dict(self._ziele)), stq_.get('kennwerte'), Q_, stq_.get('steller'))   # HAUSBILD_V1
            aus_ = {a_ for a_, fid_, _kn, _t in getattr(_kern, 'HK_FRAGEN', ()) if self._antw.get(fid_) != 'ja'} | ({'sg_ready'} if self._antw.get('adapter.sg_ready') != 'eigen' else set())
            # die Werte eines Schaltwegs, der hier aus ist, hat niemand verneint: schaltet der Mensch ihn jetzt ein, fragt die Einrichtung sie frisch
            self._stand = {'plaetze': list(S['plaetze']), 'steller': (self._entwurf_heute if E_g is not None else st_).get('steller') or {},
                           'kennwerte': (self._entwurf_heute if E_g is not None else st_).get('kennwerte') or {}, 'normierung': (self._entwurf_heute if E_g is not None else st_).get('normierung') or {},
                           'umkehren': {k_: S['wahl'].get(k_) for k_ in (_rekonf.umgekehrt(st_) if E_g is None else ()) if k_ in _kern._A().UMKEHREN_FREI},   # HINWEIS_KLAR_V1: nur, was die App schon dreht; ein wartender Entwurf wird ersetzt, dort muss die Frage noch einmal kommen
                           'antworten': dict(self._antw), 'wp_entwurf': ((E_g or {}).get('stellwege') or {}).get('sg_ready'), 'rahmen_entwurf': ((E_g or {}).get('stellwege') or {}).get(_kern.RAHMEN_SW), 'geaendert': (E_g or {}).get('kennwerte_geaendert'),
                           'kontakt': {k_: w_ for k_, w_ in S['wahl'].items() if w_ and k_ in _kern.kontakt_rollen(self._KAT)}}   # KONTAKT_BLEIBT_V1; KENNWERT_WEG_V1, NORM_BEHALTEN_V1: womit der Mensch angefangen hat
            self._gesagt = self._gesagt | {fid_ for a_, fid_, _kn, _t in getattr(_kern, 'HK_FRAGEN', ()) if a_ in ((E_g or {}).get('stellwege') or {})}   # HEIZKURVE_AUS_V1: was im wartenden Entwurf steht, hat der Mensch gesagt -- sonst fiele sein Nein mit der naechsten Aenderung weg
            self._bestaetigt.update(('baum', k_) for k_, _t in _kern.baum_rueckfrage(self._antw))   # WW_NUR_HOLZ_V1: so laeuft es heute schon, das fragt niemand noch einmal
            self._ziele_stand = dict(self._ziele)   # HAUSBILD_V1
            self._schreibt = _kern.geraet_schreibt(st_)   # GERAET_SCHREIBT_V1
            for x_ in (await self.hass.async_add_executor_job(_kacheln.lesen, self.hass.config.path(*_kacheln.DATEI)))[0]:   # KACHEL_SCHALTER_V1: was der Mensch auf einer Kachel schaltet, stellt nicht zugleich die App
                if x_.get('schalter'):
                    self._schreibt.setdefault(x_['schalter'], _kern.GERAET_VOR + 'Kachel ' + x_['name'])
            self._gibt_nicht = {k for k in _rekonf.fehlt_gespeichert(Q_, self._KAT) if not S['wahl'].get(k) and K_[k].get('adapter') not in aus_}
            self._leer_gewollt = _rekonf.leer_gespeichert(Q_, st_, S['wahl'], self._KAT)   # FELD_LEER_V1
            for k in [k for k in self._wahl if self._leer_still(k)]:   # sicher erkannt stand er schon da
                self._wahl.pop(k)
            vor_ = _rekonf.wahl_vor(S, self._Z); hat_ = {x for w_ in vor_.values() for x in _rekonf.liste(w_)}
            self._weg_vor = {k_: w_ for k_, w_ in _rekonf.weg_werte(Q_, self._KAT, self._Z).items() if not S['wahl'].get(k_) and not hat_ & set(_rekonf.liste(w_))}   # WEG_SONST_V1
            self._wahl.update(self._weg_vor)
            self._wahl.update(vor_)
            self._geraete_vor = list(S['geraete'])
            self._netz_heute = S['wahl'].get('netz.w')   # NUR_BEZUG_V1
            self._dreh_heute = _kern.richtung_heute(self._stand['normierung'])   # RICHTUNG_V1: was heute gilt, bleibt ohne Frage, solange die Quelle dieselbe ist
            self._dreh = {(k, e): {'um': e in (self._dreh_heute.get(k) or ()), 'grund': 'heute'} for k in _kern.RICHTUNG for e in self._richtung_q(k)}
            self._geraete_platz = dict(S['geraete_platz'])
        if GRIFFE and hasattr(_kern, 'griff_wege'):   # GRIFFE_EINRICHTUNG_V1: wer stellt Hausakku/WP ueber Home Assistant und ihre Griffe -- nie still verloren
            self._griffe_vor(E_g)
            hat_ = {S_.get('entity') for g_ in self._griffe.values() for L_ in (g_ or {}).values() for S_ in L_ or [] if isinstance(S_, dict)}
            for k_ in [k_ for k_, w_ in self._weg_vor.items() if hat_ & set(_rekonf.liste(w_))]:   # HK_BLEIBT_V1: was inzwischen ein anderer Teil stellt, wird nicht noch einmal vorgewaehlt
                self._weg_vor.pop(k_), self._wahl.pop(k_, None)
        hb_ = _kern.hausbild() is not None   # HAUSBILD_V1
        if self._sw_teil is not None and not (self._hb_seite() if hb_ else self._n_offen(self._knoten(1))):   # SCHALT_TEILE_V1: Seite 1 steht schon ganz da -- gleich zur Frage
            if not hb_:
                self._antw.update({k_: w_ for k_, w_ in self._vorgaben(self._knoten(1)).items() if k_ not in self._antw})
            try:
                self._E = await self.hass.async_add_executor_job(rechne_antworten, self._Z, self._G, dict(self._E0['antworten'], **self._antw))
            except Exception as x:   # noqa: BLE001
                return self.async_abort(reason='rechenfehler', description_placeholders={'fehler': '%s: %s' % (type(x).__name__, _kern._maske(x)[:200])})
            return await self.async_step_stufe2()
        return await self._baum_start()

    # ---------------------------------------------------------------- HAUSBILD_V1 (22.12.2026): die Fragen zum Haus, dann das Bild
    async def _baum_start(self) -> ConfigFlowResult:
        """Die Fragen: mit dem Hausbild Seite f\u00fcr Seite (haus), dann das Bild (bild); sonst der Baum (stufe1)."""
        if _kern.hausbild() is None:
            return await self.async_step_stufe1()
        return await (self.async_step_haus() if self._hb_seite() or (self._teil == 'hb.netzentgelt' and self._stand is not None) else self.async_step_bild())

    def _hb_teil(self):
        """Die Gruppe von Fragen dieses Teils (kern.HB_TEILE) oder None."""
        return next((t for t in _kern.HB_TEILE if t[0] == self._teil), None)

    def _hb_bisher(self):
        """Die best\u00e4tigten Antworten, bereinigt. Beim ersten Mal: was der Standort sagt, ist best\u00e4tigt; ein Teil (Konfigurieren) fragt seine Gruppe neu."""
        HB = _kern.hausbild()
        if self._hb is None:
            self._hb = HB.aus_text(self._antw)
            self._hb_anfang = HB.zu_text(HB.bereinigen(self._hb))
            self._hb_fertig = set(HB.bereinigen(self._hb)) - set((self._hb_teil() or (0, 0, ()))[2])
        return HB.bereinigen({k: w for k, w in self._hb.items() if k in self._hb_fertig or k in ('falsch', 'fehlt')})

    def _nur_eins(self):
        """NUR_DIE_FRAGE_V1 (22.12.2026, Leser: vor jedem Punkt unter "Wer schaltet was" kamen vier andere Fragen und das ganze Bild): dort und am Stromvertrag steht nur das Gew\u00e4hlte.
        Was der App aus einer \u00e4lteren Einrichtung fehlt, bleibt, wie es ist -- danach fragt sein eigener Punkt."""
        return self._stand is not None and (self._sw_teil is not None or self._am_vertrag())

    def _am_vertrag(self):
        """Geht es nur um den Stromvertrag? PREIS_ZEITEN_V1: das zeitvariable Netzentgelt ist ein eigener Punkt daran."""
        return self._teil in ('hb.vertrag', 'hb.netzentgelt')

    def _hb_seite(self):
        """Die Fragen der n\u00e4chsten Seite, [] wenn alles beantwortet ist."""
        b = self._hb_bisher()
        if self._nur_eins():
            return [f for f in _kern.hausbild().FRAGEN if f[0] in ((self._hb_teil() or (0, 0, ()))[2] or (('vertrag',) if self._am_vertrag() else ())) and b.get(f[0]) is None]
        return _kern.hausbild().runde(b)

    @staticmethod
    def _hb_feld(f):
        return '%s \u2013 %s' % (f[1], f[2]) if f[2] else f[1]

    def _hb_vorwahl(self, f, b):
        """Was an der Frage steht: die Antwort von vorhin oder von heute, sonst nur, was die Suche gefunden hat. Nie eine geratene Antwort."""
        da = [w for w, _t in (_kern.hausbild().gezeigt(f, b, self._hb_stab_da) if f[0] == 'stab' else _kern.hausbild().wahl(f, b))]   # STAB_VOR_V1 (22.12.2026, Zweitpr\u00fcfer): die Vorwahl steht immer unter den Antworten der Seite
        w = self._hb.get(f[0])
        if f[0] == 'stab' and not set(w or ()) & set(da):
            w = None
        if w is None:
            g = [x for x in self._hb_gefunden().get(f[0]) or () if x in da]
            w = g if f[3] else (g[0] if g else None)
        if f[0] == 'warmwasser':   # HEIZSTAB_HIER_V1: gibt es heute einen, oder hat die Suche einen gefunden
            return [x for x in w or () if x in da] + ([_kern.hausbild().STAB_HIER[0]] if set(self._hb.get('stab') or self._hb_gefunden().get('stab') or ()) & {'puffer', 'boiler', 'wo'} else [])
        return [x for x in w or () if x in da] if f[3] else w if w in da else None

    def _hb_gefunden(self):
        G = (self._E0 or {}).get('hausbild') or {}
        if any(f.get('id') == 'verbraucher' and f.get('vorbelegung') for f in (self._E0 or {}).get('fragen') or ()):   # gemessene Geraete gefunden: das steht dabei wie alles andere
            G = dict(G, strom=[x for x in G.get('strom') or () if x != 'geraete'] + ['geraete'])
        return G

    def _hb_schema(self, L, b):
        HB, S, G = _kern.hausbild(), {}, self._hb_gefunden()
        gef = {(f_, w) for f_, W in G.items() if f_ != 'hinweis' for w in W} | {tuple(x) for x in G.get('hinweis') or ()}
        nur = {tuple(x) for x in G.get('hinweis') or ()}   # NUR_MESSWERT_V1: gefunden, aber mit Absicht ohne Haken -- dann steht dabei, was zu tun ist
        gef |= {('warmwasser', HB.STAB_HIER[0]) for x in gef if x[0] == 'stab' and x[1] in ('puffer', 'boiler', 'wo')}
        for f in L:
            vor, name = self._hb_vorwahl(f, b), self._hb_feld(f)
            S[vol.Optional(name, default=vor) if vor not in (None, []) else vol.Optional(name)] = selector.SelectSelector(selector.SelectSelectorConfig(
                options=[selector.SelectOptionDict(value=w, label=heiz_wort(t, b) + (NUR_MESSWERT if (f[0], w) in nur else _kern.HEIZ_GEFUNDEN if (f[0], w) in gef else '')) for w, t in HB.gezeigt(f, b, self._hb_stab_da)],
                multiple=bool(f[3]), mode=selector.SelectSelectorMode.LIST))
        return vol.Schema(S)

    async def async_step_haus(self, user_input=None) -> ConfigFlowResult:
        """Eine Seite Fragen (basis.hausbild.runde): was zusammengeh\u00f6rt und nicht voneinander abh\u00e4ngt. Danach die n\u00e4chste, zuletzt das Bild."""
        HB = _kern.hausbild()
        b, L = self._hb_bisher(), self._hb_seite()
        fehler, allein = {}, ''
        if user_input is not None:
            W = {}
            for f in L:
                v = user_input.get(self._hb_feld(f))
                if f[0] == 'warmwasser':   # HEIZSTAB_HIER_V1
                    X, art = HB.mit_stab(dict(b, stab=self._hb.get('stab')), [w for w, _t in HB.gezeigt(f, b) if w in (v if isinstance(v, list) else [])])
                    if art:
                        fehler[self._hb_feld(f)] = art
                        continue
                    W.update({k: w for k, w in X.items() if k != 'warmwasser'})
                    v = X['warmwasser']
                    self._hb_stab_da = 'stab' not in X
                    if 'stab' not in X:
                        self._hb_fertig.discard('stab')
                if f[3]:
                    v = [w for w, _t in HB.wahl(f, b) if w in (v or ())] if isinstance(v, list) or v is None else [v]
                art, w_ = HB.antwort_art(f, b, v)
                if art:   # AM_FELD_V1 (22.12.2026, Pruefer): der Grund steht an der Frage, nicht als "siehe oben" darueber
                    fehler[self._hb_feld(f)] = {'offen': 'waehlen'}.get(art, art)
                    allein = allein or w_
                    continue
                W[f[0]] = v
            anders = {k for k, v in W.items() if self._hb.get(k) != v}
            self._hb.update(W)
            if not fehler:
                self._hb_fertig |= set(W)
                self._hb_fertig -= {f for f in self._hb_fertig - set(W) if anders & set(HB.BRAUCHT.get(f) or ()) and self._hb.get(f) in ('weiss', ['weiss'])}   # WEISS_NOCHMAL_V1 (23.12.2026): "Weiss ich nicht" galt fuer das Haus von vorhin
                b, L, user_input = self._hb_bisher(), self._hb_seite(), None
        if not L:
            if self._am_vertrag() and self._stand is not None:   # TEIL_NUR_SEINS_V1: der Stromvertrag \u00e4ndert am Bild des Hauses nichts
                b, H = self._hb_haus()
                r = await self._bild_ja(b, H, bool(HB.runde(b) or HB.pruefe(H)))
                if isinstance(r, dict):
                    return r
            return await self.async_step_bild()
        self._hb_muss = {self._hb_feld(f) for f in L if HB.antwort_art(f, b, [] if f[3] else None)[0] == 'offen'}   # PFLICHT_EHRLICH_V1: leer geht es hier nicht weiter
        return self.async_show_form(step_id='haus', data_schema=mit_eingabe(self._hb_schema(L, b), fehler, user_input), errors=fehler, description_placeholders={
            'rekonf': self._rekonf_text() if not self._hb_neu() else '', 'allein': allein,
            'schritt': '**%s**%s' % (HB.thema(L), '\n\nDein Haus in ein paar kurzen Fragen, am Ende siehst du es als Bild. Was gefunden wurde, ist schon angekreuzt oder steht dabei \u2013 bitte pr\u00fcfen.' if not self._hb_neu() else '')})

    def _hb_neu(self):
        """Hat der Mensch in diesem Durchgang schon eine Seite beantwortet?"""
        return bool(self._hb_fertig - set(_kern.hausbild().aus_text(self._hb_anfang or {})))

    def _hb_haus(self):
        """-> (Antworten, Schema) f\u00fcr das Bild; was Home Assistant hier nicht misst, steht dort als nur gezeigt."""
        HB = _kern.hausbild()
        b = HB.bereinigen(self._hb)
        A = _kern.antworten_neu(dict(self._antw, **HB.zu_text(b)))
        g = {k: self._angabe[a] for k, a in HB_GROESSEN if self._angabe.get(a) and not b.get(k)}   # GLEICH_V1: was schon eingetragen ist, zeigt das Bild
        H = HB.haus(dict(b, **g), _kern.hb_ohne(self._KAT, A, self._wahl, self._fehlt()))
        return b, HB.nur_messen(H, [i for i, a in (('zusatzakku', 'd2'), ('hausakku', 'hausakku')) if not _kern.weg_hier(self._KAT, self._Z, a, self._G)])   # EIGEN_HIER_V1, GRIFF_HIER_V1

    async def _bild_ja(self, b, H, nur_vertrag=False):
        """Das Bild stimmt: die Antworten gelten -> die n\u00e4chste Seite, oder [(Knoten, Satz)], was erst einmal nachgefragt wird (WW_NUR_HOLZ_V1: das zweite Weiter nimmt es)."""
        if nur_vertrag:   # NUR_DIE_FRAGE_V1: das Haus ist nicht vollst\u00e4ndig beantwortet -- der neue Vertrag \u00e4ndert daran nichts
            self._antw = _kern.antworten_neu(dict(self._antw, **{_kern.HB_VOR + 'vertrag': b['vertrag']}))
        else:
            self._hb_uebernehmen(b, H)
        rueck = [(k_, t_) for k_, t_ in _kern.baum_rueckfrage(self._antw) if ('baum', k_) not in self._bestaetigt and not nur_vertrag]
        if rueck:
            self._bestaetigt.update(('baum', k_) for k_, _t in rueck)
            return rueck
        if self._antw.get(_kern.HB_VOR + 'vertrag') == 'dynamisch':   # BOERSE_APP_V1
            await self._boerse_laden()
        await self._zeiten_laden()
        return await self._nach_bild()

    async def _nach_bild(self):
        """die Fragen zum Haus sind beantwortet -> der Vorschlag dazu, dann (EVCC_DIREKT_V1) die Adresse von evcc oder die n\u00e4chste Seite."""
        try:
            self._E = await self.hass.async_add_executor_job(rechne_antworten, self._Z, self._G, dict(self._E0['antworten'], **self._antw))
        except Exception as x:   # noqa: BLE001
            return self.async_abort(reason='rechenfehler', description_placeholders={'fehler': '%s: %s' % (type(x).__name__, _kern._maske(x)[:200])})
        if self._evcc_fragen():
            return await self.async_step_evcc()
        return await self.async_step_stufe2()

    def _evcc_fragen(self):
        """EVCC_DIREKT_V1: nur mit Wallbox, wenn Home Assistant evcc nicht kennt und dem Auto Werte fehlen, die evcc h\u00e4tte -- und nie noch einmal, wo das Auto schon eingerichtet ist."""
        if self._evcc_gefragt or 'auto' in ((self._stand or {}).get('plaetze') or ()) or _evcc.kennt_ha(self.hass):
            return False
        if self._ohne_evcc_laden():
            return True
        w = dict({f['rolle']: f.get('vorbelegung') for f in self._E['fragen'] if f.get('rolle')}, **{o['rolle']: o['entity'] for o in self._E['ohne_frage']})
        return bool(_kern.baustein_offen(self._KAT, dict(self._antw, **{'adapter.auto': 'evcc'}), dict(w, **{k: v for k, v in self._wahl.items() if v}), self._fehlt()).get('auto'))

    def _ohne_evcc_laden(self):
        """AUTO_EVCC_V1 (27.12.2026, Nutzer: fuers Auto braucht es evcc): eine neue Wallbox, und niemand hat evcc genannt? Dann sagt es die Einrichtung, auch wenn die Wallbox alle Werte selbst liefert."""
        return AUTO_EVCC and _kern.hb_da(self._antw) and 'wallbox' in (_kern.hb_standort(self._antw)[0].get('strom') or ()) and 'auto' not in ((self._stand or {}).get('plaetze') or ()) \
            and not self._evcc_url and not _evcc.kennt_ha(self.hass)

    async def async_step_evcc(self, user_input=None) -> ConfigFlowResult:
        """EVCC_DIREKT_V1: die Adresse von evcc. Seine Werte stehen gleich als Vorschlag da; angelegt werden sie mit dem Entwurf (die Adresse geht in die Optionen des Eintrags)."""
        fehler = {}
        if user_input is not None:
            t = str(user_input.get('adresse') or '').strip()
            u, z, f = await _evcc.pruefen(self.hass, t) if t else ('', {}, None)
            if f == 'evcc_stumm' and self._evcc_stumm == u:   # dieselbe Adresse ein zweites Mal: evcc ist nur gerade aus
                f = None
            self._evcc_stumm = u
            if f is None:
                self._evcc_gefragt, self._evcc_url, self._evcc_z = True, u, z
                if z:
                    ER, DR = registry(self.hass)
                    ER = ER + [{'entity_id': e, 'device_id': 'evcc_direkt', 'platform': _evcc.EVCC_INTEGRATION, 'name': None, 'original_name': x['attributes']['friendly_name'], 'disabled_by': None, 'hidden_by': None,
                                'entity_category': None} for e, x in z.items()]
                    DR = DR + [{'id': 'evcc_direkt', 'name_by_user': None, 'name': 'evcc', 'manufacturer': 'evcc.io', 'model': None, 'via_device_id': None, 'disabled_by': None, 'entry_type': None}]
                    self._z_norm()
                    try:
                        self._E, self._V, self._G, self._KAT = await self.hass.async_add_executor_job(rechne_vorschlag, self._Z, ER, DR)
                    except Exception as x:   # noqa: BLE001
                        return self.async_abort(reason='rechenfehler', description_placeholders={'fehler': '%s: %s' % (type(x).__name__, _kern._maske(x)[:200])})
                    self._E0 = self._E
                    for o in self._E['ohne_frage']:
                        self._wahl.setdefault(o['rolle'], o['entity'])
                    return await self._nach_bild()
                return await self.async_step_stufe2()
            fehler['adresse'] = f
        S = vol.Schema({vol.Optional('adresse', description={'suggested_value': (user_input or {}).get('adresse') or ''}): selector.TextSelector()})
        return self.async_show_form(step_id='evcc', data_schema=S, errors=fehler, description_placeholders=dict(EVCC_LINKS))

    def _evcc_merken(self, optionen):
        """EVCC_DIREKT_V1: die Optionen des Eintrags mit der Adresse von evcc"""
        return dict(optionen, evcc={'url': self._evcc_url}) if self._evcc_url else dict(optionen)

    async def async_step_bild(self, user_input=None) -> ConfigFlowResult:
        """Stimmt das so? Das Haus als Bild und in S\u00e4tzen, wie die App es versteht."""
        HB = _kern.hausbild()
        self._hb_bisher()
        b, H = self._hb_haus()
        M = HB.pruefe(H)
        O = ([('ja', 'Ja, so ist es')] if not M else []) + [('aendern', 'Nein, zur\u00fcck zu den Fragen')] + (
            [('falsch', 'Etwas im Bild stimmt nicht')] if HB.waehlbar(H) else []) + [('fehlt', 'Im Bild fehlt etwas')]
        fehler, rueck = {}, []
        if user_input is not None:
            w = user_input.get(BILD_FELD)
            if w not in [k for k, _t in O]:
                fehler['base'] = 'offen'
            elif w == 'aendern':
                self._hb_fertig = self._hb_fertig - set((self._hb_teil() or (0, 0, self._hb_fertig))[2]) - ({'puffer', 'warmwasser', 'stab'} if M else set())   # BILD_WEG_V1 (Zweitpr\u00fcfer): der Satz am Bild nennt diese Fragen, also stehen sie da, auch in einem Teil
                return await self.async_step_haus()
            elif w == 'falsch':
                return await self.async_step_bild_falsch()
            elif w == 'fehlt':
                return await self.async_step_bild_fehlt()
            else:
                rueck = await self._bild_ja(b, H)
                if isinstance(rueck, dict):
                    return rueck
                fehler['base'] = 'plausibel_weich'
        gleich = self._rekonf is not None and self._hb_anfang and HB.zu_text(b) == self._hb_anfang and not M   # Neu konfigurieren ohne \u00c4nderung
        key = vol.Optional(BILD_FELD, default='ja') if gleich else vol.Optional(BILD_FELD)
        S = vol.Schema({key: selector.SelectSelector(selector.SelectSelectorConfig(options=[selector.SelectOptionDict(value=k, label=t) for k, t in O], mode=selector.SelectSelectorMode.LIST))})
        svg = base64.b64encode(HB.svg(H).encode('utf-8')).decode('ascii')
        return self.async_show_form(step_id='bild', data_schema=mit_eingabe(S, fehler, user_input), errors=fehler, description_placeholders={
            'rekonf': ''.join('**%s**\n\n' % t for t in [t_ for _k, t_ in rueck] + (['So geht es noch nicht: ' + ' '.join(M)] if M else [])) or (self._rekonf_text() if not self._hb_neu() else ''),
            'bild': '<img src="data:image/svg+xml;base64,%s" alt="Dein Haus als Bild" width="100%%">' % svg,
            'saetze': '\n'.join('- %s' % t for t in HB.saetze(H, [k for k, a in HB_GROESSEN if self._teil is None or a.split('.')[0] not in ((self._stand or {}).get('plaetze') or ())]))})   # GLEICH_V1: danach gefragt

    async def async_step_bild_falsch(self, user_input=None) -> ConfigFlowResult:
        """Welcher Teil stimmt nicht? Was angekreuzt ist, zeigt die App nur."""
        HB = _kern.hausbild()
        _b, H = self._hb_haus()
        da = HB.waehlbar(H)
        if user_input is not None:
            w = [i for i in da if i in (user_input.get(FALSCH_FELD) or ())]
            self._hb['fehlt'] = [x for n, x in enumerate(self._hb.get('fehlt') or ()) if 'fehlt%d' % (n + 1) not in w]   # FEHLT_WEG_V1: was er selbst dazugeschrieben hat, faellt ganz weg
            self._hb['falsch'] = [i for i in w if not i.startswith('fehlt')]
            return await self.async_step_bild()
        vor = [i for i in self._hb.get('falsch') or () if i in da]
        key = vol.Optional(FALSCH_FELD, default=vor) if vor else vol.Optional(FALSCH_FELD)
        return self.async_show_form(step_id='bild_falsch', data_schema=vol.Schema({key: selector.SelectSelector(selector.SelectSelectorConfig(
            options=[selector.SelectOptionDict(value=i, label=H['dinge'][i]['name'] + (' (wieder entfernen)' if i.startswith('fehlt') else '')) for i in da], multiple=True, mode=selector.SelectSelectorMode.LIST))}))

    async def async_step_bild_fehlt(self, user_input=None) -> ConfigFlowResult:
        """Was fehlt im Bild? Ein Name und was es tut; schon Eingetragenes steht zum Abw\u00e4hlen da."""
        alt, fehler = [tuple(x) for x in self._hb.get('fehlt') or ()], {}
        if user_input is not None:
            n = ' '.join(re.sub(r'[^\w .,()+/-]', ' ', str(user_input.get(FEHLT_NAME) or '')).split())[:40]
            w = user_input.get(FEHLT_WAS)
            if bool(n) != (w in dict(FEHLT_ARTEN)) or not (n or alt):   # nichts eingetragen: sagen, was fehlt
                fehler['base'] = 'offen'
            else:
                if alt:
                    alt = [x for i, x in enumerate(alt) if str(i) in (user_input.get(FEHLT_ALT) or ())]
                self._hb['fehlt'] = alt + ([(n, w)] if n else [])
                return await self.async_step_bild()
        S = {vol.Optional(FEHLT_NAME): selector.TextSelector(), vol.Optional(FEHLT_WAS): selector.SelectSelector(selector.SelectSelectorConfig(
            options=[selector.SelectOptionDict(value=k, label=t) for k, t in FEHLT_ARTEN], mode=selector.SelectSelectorMode.LIST))}
        if alt:
            S[vol.Optional(FEHLT_ALT, default=[str(i) for i in range(len(alt))])] = selector.SelectSelector(selector.SelectSelectorConfig(
                options=[selector.SelectOptionDict(value=str(i), label=x[0]) for i, x in enumerate(alt)], multiple=True, mode=selector.SelectSelectorMode.LIST))
        return self.async_show_form(step_id='bild_fehlt', data_schema=mit_eingabe(vol.Schema(S), fehler, user_input), errors=fehler)

    def _hb_uebernehmen(self, b, H):
        """Die Antworten in die der Einrichtung: hb.* und die Knoten, an denen die Steller und Seiten h\u00e4ngen; das Ziel der W\u00e4rmepumpe kommt aus den Fragen."""
        HB = _kern.hausbild()
        b = dict(b, falsch=[i for i in b.get('falsch') or () if i in HB.waehlbar(H)])
        weg = {x[0] for x in _kern.BAUM} | {_kern.HEIZ_WAHL_ID} | ({'adapter.auto'} if _kern.hb_da(self._antw) and 'adapter.auto' in _kern.hb_alt(self._antw) else set())   # niemand am Ladekabel gilt nicht f\u00fcr eine Wallbox
        T = HB.zu_text({k: w for k, w in b.items() if w or k == 'strom'})
        self._antw = _kern.antworten_neu(dict({k: w for k, w in self._antw.items() if k not in weg and not k.startswith(_kern.HB_VOR)}, **T))
        z = _kern.hb_ziel(self._antw, {'plaetze': self._stand['plaetze'], 'ziel': self._ziele_stand.get('netz_fuer_wp')} if self._stand is not None else None)
        if z is None:
            self._ziele.pop('netz_fuer_wp', None)
        else:
            self._ziele['netz_fuer_wp'] = z

    def _hb_gleich(self):
        """Stehen noch die Antworten von heute da?"""
        HB = _kern.hausbild()
        return HB.zu_text(HB.aus_text(self._antw)) == (self._hb_anfang or {})

    @staticmethod
    def _ziele_beantwortet(Z, S):
        """BAUM_V2: ein Ziel ohne Vorbelegung (woher die Waermepumpe ihre Waerme holt) gilt nur als beantwortet, wenn es seinen Platz heute gibt: ohne Waermepumpe
        nennt die App die Vorgabe des Katalogs, und die stuende beim Hinzufuegen der Waermepumpe wie eine Antwort da."""
        return {z: w for z, w in Z.items() if z not in _kern.ZIEL_OHNE_VORBELEGUNG or set(_kern.ZIEL_NUR_MIT.get(z) or S['plaetze']) & set(S['plaetze'])}

    def _vorgaben(self, L):
        """Was die Seite vorgewaehlt zeigte, waere sie da: {Schluessel der Antwort: Wert} (nur Fragen mit einer Vorwahl)."""
        S = {str(k_.schema): k_.default() for k_ in self._baum_schema(L, 0).schema if callable(getattr(k_, 'default', None))}
        W = {self._schl(f): S[n] for n, f in L if S.get(n) not in (None, []) and not self._heiz(f)}
        for n, f in L:
            if self._heiz(f) and S.get(n):
                W['heizung'], zu_ = _kern.heiz_wert(list(S[n]))
                W[_kern.HEIZ_WAHL_ID] = ','.join(S[n])
                W = dict(zu_, **W)
        return W

    def _griffe_vor(self, E_):
        """GRIFFE_EINRICHTUNG_V1: Neu konfigurieren -- aus dem gesendeten Entwurf (E_) die Antwort ha_profil und die Griffe je Stellweg; sonst aus dem
        Zustand der App (zustand.geraete: das Geraet am Stellweg mit Steller ha_profil) und GET standort (griffe). Eine App ohne diese Auskunft: die Griffe waehlt
        der Mensch neu (Hinweis oben auf der Seite). Liest nur."""
        for a in _kern.griff_wege(self._KAT):
            if E_ is not None:
                if (E_.get('stellwege') or {}).get(a) != 'ha_profil':
                    continue
                self._antw['adapter.' + a] = 'ha_profil'
                self._griffe_nehmen(a, next((d['geraet'] for d in E_.get('dinge') or [] if isinstance(d, dict) and d.get('platz') == _kern.GRIFF_PLATZ[a] and isinstance(d.get('geraet'), dict)), None))
                continue
            try:
                k_ = (self.hass.data.get(DOMAIN) or {}).get(self._get_reconfigure_entry().entry_id)
                g_ = ((getattr(k_, 'data', None) or {}).get('geraete') or {}).get(a)
            except Exception:   # noqa: BLE001 -- ohne Zustand wie die Einrichtung
                g_ = None
            if isinstance(g_, dict) and g_.get('steller') == 'ha_profil':
                self._antw['adapter.' + a] = 'ha_profil'
            elif isinstance(g_, dict) and a == 'sg_ready' and 'adapter.' + a not in self._antw and g_.get('steller') in ('eigen', 'evcc', 'niemand'):   # WP_VORWAHL_V1: was heute schaltet, geht vor dem, was die Suche findet
                self._antw['adapter.' + a] = g_['steller']
            if self._antw.get('adapter.' + a) == 'ha_profil':   # GRIFFE_HEUTE_V1: die App nennt, was heute gewaehlt ist
                heute_ = ((self._rekonf or {}).get('st') or {}).get('griffe')
                self._griffe_nehmen(a, heute_.get(_kern.GRIFF_PLATZ[a]) if isinstance(heute_, dict) else None)

    def _griffe_nehmen(self, a, geraet):
        """GRIFFE_EINRICHTUNG_V1: das Geraet am Stellweg a von heute -- seine Griffe stehen vorgewaehlt; ohne lesbares Geraet sagt es die Seite (Zweitpruefer S9)."""
        if not isinstance(geraet, dict) or geraet.get('vorlage') != _kern.GRIFF_VORLAGE[a]:
            self._gr_neu.add(a)
            return
        self._geraet_alt[a] = json.loads(json.dumps(geraet))
        G_ = (geraet.get('schalten') or {}).get('griffe')
        if isinstance(G_, dict):
            self._griffe[a] = json.loads(json.dumps({g: L for g, L in G_.items() if isinstance(L, list)}))
            fort = {S['entity'] for L in self._griffe[a].values() for S in L if isinstance(S, dict) and isinstance(S.get('entity'), str)}
            if HEUTE_BLEIBT and not fort & set(self._Z):   # GRIFF_FORT_V1 (23.12.2026): kennt Home Assistant keine davon, ist die Integration gerade nicht da -- sie bleiben wie ein Wert, der fehlt. Fehlt nur eine, gibt es sie nicht mehr: das sagt die Seite
                self._heute_ent.update({x: [] for x in fort if x not in self._heute_ent})
                self._z_norm()

    def _rekonf_ziel_text(self):
        """REKONF_V1: auf der Seite des Einsprungs der Satz, welcher Wert zu aendern ist (er steht oben); sonst leer."""
        z = (self._rekonf or {}).get('ziel')
        if not z or z[1] != self._i or self._i >= len(self._seiten) or self._seiten[self._i][0] != z[2]:
            return ''
        return 'Zum \N{LATIN SMALL LETTER A WITH DIAERESIS}ndern ausgew\N{LATIN SMALL LETTER A WITH DIAERESIS}hlt: %s (ganz oben).' % _kern.anzeige(self._KAT, z[0])

    def _rekonf_text(self):
        """REKONF_V1: der Satz oben auf Stufe 1 (leer bei der Einrichtung)."""
        if self._rekonf is None:
            return 'Noch ist nichts eingerichtet \N{EN DASH} hier geht es los.\n\n' if self._erst else ''   # ERSTKONTAKT_V1
        if self._rekonf['standort'] is None:
            t = 'Neu konfigurieren: der heutige Stand war nicht lesbar \N{EN DASH} vorbelegt wie bei der Einrichtung.'
        elif self._rekonf.get('quelle') == 'entwurf':   # REKONF_ENTWURF_V1
            t = 'Neu konfigurieren: vorbelegt mit deinem zuletzt gesendeten Entwurf%s.' % (' (er ist neuer als der laufende Stand)' if self._rekonf.get('laeuft') else '')
        else:
            t = 'Neu konfigurieren: vorbelegt mit dem, was heute eingerichtet ist.'
        if self._sw_teil is not None:   # SCHALT_TEILE_V1
            t += ' Gefragt wird nur: %s.' % self._sw_teil['text']
        elif self._teil and self._hb_teil() is not None:   # HAUSBILD_V1
            t += ' Gefragt wird nur: %s.' % self._hb_teil()[1]
        elif self._teil:   # TEIL_V1
            fr_ = next((b_[2] for b_ in _kern.BAUM if b_[0] == self._teil), self._teil)
            t += ' Neuer Teil \N{DOUBLE LOW-9 QUOTATION MARK}%s\N{LEFT DOUBLE QUOTATION MARK}: bei \N{DOUBLE LOW-9 QUOTATION MARK}%s\N{LEFT DOUBLE QUOTATION MARK} die passende Antwort w\N{LATIN SMALL LETTER A WITH DIAERESIS}hlen (hier oder auf der n\N{LATIN SMALL LETTER A WITH DIAERESIS}chsten Seite); danach kommen nur seine Seiten.' % (dict(_kern.teil_auswahl(self._KAT)).get(self._teil, self._teil), fr_)
        if self._entwurf_offen:
            t += (' Achtung: dein Entwurf vom %s ist noch nicht \N{LATIN SMALL LETTER U WITH DIAERESIS}bernommen, hier steht er nicht. Schickst du ab, ersetzt der neue ihn. Soll er gelten, erst '
                  '\N{DOUBLE LOW-9 QUOTATION MARK}Entwurf der Einrichtung \N{LATIN SMALL LETTER U WITH DIAERESIS}bernehmen\N{LEFT DOUBLE QUOTATION MARK} w\N{LATIN SMALL LETTER A WITH DIAERESIS}hlen.' % self._entwurf_offen)
        if self._rekonf['rolle']:
            t += ' Nach dieser Seite (und \N{DOUBLE LOW-9 QUOTATION MARK}Genauer\N{LEFT DOUBLE QUOTATION MARK}, falls sie kommt) geht es direkt zu \N{DOUBLE LOW-9 QUOTATION MARK}%s\N{LEFT DOUBLE QUOTATION MARK}.' % _kern.anzeige(self._KAT, self._rekonf['rolle'])
        return t + '\n\n'

    # ---------------------------------------------------------------- Stufe 1 und 2: der Baum
    def _knoten(self, stufe):
        """-> [(feldname, frage)] der gestellten Knoten dieser Stufe, in der Reihenfolge von BAUM (kern.baum); V5: Stufe 2 = kern.stufe2 (dazu die Stellweg-Fragen)."""
        Q = {f['knoten']: f for f in self._E['fragen'] if f['stufe'] == 'baum'}
        _p, _f, gestellt = _kern.baum(self._antw)
        L = []
        stumm = {_kern.ZWEITER_FRAGE + str(f.get('adapter')) for f in self._E['fragen'] if f.get('art') == 'adapter' and not f.get('fest') and f['werte'] in (['niemand'], ['nein'])}
        stumm |= {'frage.netzladen'} if _kern.ZWEITER_FRAGE + 'hausakku' in stumm else set()   # NETZLADEN_NIEMAND_V1 (01.01.2027): kann hier niemand den Hausakku steuern, kann ihn auch niemand aus dem Netz laden; GRIFF_HIER_V1: wo niemand schalten kann, gibt es keinen zweiten
        for f in ([Q[k] for k in gestellt if k in Q and Q[k]['eltern'] is None] if stufe == 1 else _kern.stufe2(self._E, self._antw)):
            k = f.get('knoten')
            if k == _kern.GERAETE_KNOTEN and f.get('art') != 'adapter':
                n = len(next((g for g in self._E['fragen'] if g['id'] == 'verbraucher'), {}).get('angebot') or [])
                such = '%d Messungen gefunden' % n if n else 'nichts gefunden'
            else:
                such = _gefunden(f.get('grund'))
            if f.get('id') in stumm:
                self._antw.setdefault(f['id'], 'nein'); continue
            if f.get('still') and self._antw.get(f['id']) in (None, f['vorbelegung']) and (self._sw_teil is None or f['id'] not in self._sw_teil['fragen']):   # NETZLADEN_NUR_WECHSEL_V1
                self._antw.setdefault(f['id'], f['vorbelegung']); continue
            if f.get('id') == _kern.HK_FRAGEN[0][1] and self._hk_geraet():   # HK_EHRLICH_V1
                f = dict(f, text=_kern.HK_GERAET_FRAGE[0], hinweis=_kern.HK_GERAET_FRAGE[1])
            if f.get('art') == 'frage':   # V16: Frage ohne Rolle -- Text und ihr Hinweis (kein Suchergebnis)
                L.append(('%s \u2013 %s' % (f['text'], f['hinweis']) if f.get('hinweis') else f['text'], f)); continue
            if f.get('art') == 'adapter' and f.get('fest'):   # GRIFFE_EINRICHTUNG_V1: eine eigene Frage mit eigenem Satz (wie die Waermepumpe geschaltet wird)
                if 'evcc' in f['werte'] and not _kern.wp_evcc_geht(self._KAT, self._ziele_voll()):   # WP_EVCC_V1: ohne Netzstrom geht es ueber evcc nicht
                    f = self._ohne_evcc(f)
                L.append((f['text'], f)); continue
            if f.get('art') == 'adapter' and len(f['werte']) == 1:   # EIGEN_HIER_V1: nur eine Antwort ist keine Frage
                self._antw[f['id']] = f['werte'][0]; continue
            if f.get('art') == 'adapter':   # STELLER_FRAGE_V1: wer stellt, ist eine Frage an den Menschen -- was gefunden wurde, sagt dazu nichts
                L.append((_kern.steller_frage(self._KAT, f['adapter']), f)); continue
            t_ = f['text']
            if self._heiz(f):   # HEIZ_WAHL_V1: der Satz der Mehrfachwahl
                t_ = '%s \u2013 %s' % (t_, _kern.HEIZ_HINWEIS)
            elif f.get('stufe') == 'baum' and f.get('hinweis'):   # BAUM_V2: der Satz unter der Frage
                t_ = '%s \u2013 %s' % (t_, f['hinweis'])
            L.append(('%s (%s)' % (t_, such), f))
        if self._sw_teil is not None and stufe == 2:   # SCHALT_TEILE_V1: nur die gewaehlte Frage; der Rest bleibt, wie er ist
            rest = [x for x in L if x[1].get('id') not in self._sw_teil['fragen'] and x[1].get('id') not in self._sw_dazu and not self._fehlt_heute(x)]
            self._antw.update({k_: w_ for k_, w_ in self._vorgaben(rest).items() if k_ not in self._antw})
            L = [x for x in L if x not in rest]
        elif self._teil is not None and stufe == 2:   # TEIL_NUR_SEINS_V1
            rest = [x for x in L if not self._teil_fragt(x[1]) and not self._fehlt_heute(x)]   # was die App nicht nennt, fragt auch ein Teil: ohne Antwort st\u00fcnde sein Baustein im Entwurf auf aus
            self._antw.update({k_: w_ for k_, w_ in self._vorgaben(rest).items() if k_ not in self._antw})
            L = [x for x in L if x not in rest]
        if stufe == 2 and self._antw.get('adapter.auto') != 'evcc' and not any(f.get('id') == 'adapter.auto' for _n, f in L):   # WP_EVCC_V1: evcc f\u00fchrt die W\u00e4rmepumpe nur neben der Wallbox -- ist die hier nicht gefragt und nicht an evcc, geht es nicht
            L = [(n_, self._ohne_evcc(f) if f.get('id') == 'adapter.sg_ready' else f) for n_, f in L]
        return L

    def _hk_geraet(self):
        """HK_EHRLICH_V1 (01.01.2027, frischer Blick 31): verstellt ein eingerichtetes Ger\u00e4t der App die Heizkurve wirklich? In einem neuen Haus gibt es keins."""
        return bool(self._hk_heil)

    def _fehlt_heute(self, x):
        """Muss eine Frage, die der Mensch nicht gew\u00e4hlt hat, trotzdem gestellt werden? Ja, wenn die App ihre Antwort nicht nennt. NUR_DIE_FRAGE_V1: bei einem einzelnen Punkt nur, wenn die App
        heute damit arbeitet (ihr Baustein ist an) -- ohne Antwort st\u00fcnde er im Entwurf auf aus."""
        if not self._n_offen([x]):
            return False
        a, B = str(x[1].get('id') or '').partition('adapter.')[2], ((self._rekonf or {}).get('st') or {}).get('bausteine')
        return not self._nur_eins() or bool(a and isinstance(B, dict) and B.get((self._KAT['adapter'].get(a) or {}).get('baustein')) is True)

    def _teil_fragt(self, f):
        """TEIL_NUR_SEINS_V1 (22.12.2026, Pruefer: "Stromvertrag \u00e4ndern" fragte auch nach W\u00e4rmepumpe, Wallbox und Akku): geh\u00f6rt diese Frage zu dem, was der Mensch gerade \u00e4ndert?
        Ja, wenn ihr Platz neu ist, sie nicht mehr passt (_sw_dazu) oder eine F\u00e4higkeit am Stromvertrag h\u00e4ngt (Netzladen). Alles andere hat "Wer schaltet was" und bleibt wie es ist."""
        neu = set(_kern.baum(self._antw)[0]) - set((self._stand or {}).get('plaetze') or ())
        return (f.get('platz') in neu or f['id'] in self._sw_dazu or (f.get('platz') == 'auto' and (self._wallbox_neu() or self._auto_leer()))
                or (self._teil == 'hb.vertrag' and f['id'] in {q[1] for q in _kern.FAEHIG_FRAGEN} and self._antw.get('hb.vertrag') == 'dynamisch'
                    and ((self._stand or {}).get('antworten') or {}).get('hb.vertrag') != 'dynamisch'))   # NUR_SEINS_V2: Netzladen erst mit wechselndem Preis, und nur, wenn er neu ist

    def _heute(self, st_, S=None):
        """REKONF_HEUTE_V1: GET standort (oder der Entwurf in derselben Form) -> Angaben der Einrichtung (kern.ANGABEN), wer je Stellweg stellt (Frage adapter.*), Netzladen (Baustein)."""
        ang_ = {(a_[0], a_[1]) for a_ in _kern.ANGABEN} | {('pv', 'dach%d_%s' % (i_ + 1, t_)) for i_ in range(_kern.dach_max(self._KAT)) for t_ in _kern.DACH_TEILE + ('wr',)} | {('pv', 'wr%d_kw' % (i_ + 1)) for i_ in range(_kern.dach_max(self._KAT))} | {('pv', 'wr%d_akku' % (i_ + 1)) for i_ in range(_kern.dach_max(self._KAT))}   # DACH_FRAGE_V1, PV_WR_V1
        for p_, kv_ in (st_.get('kennwerte') or {}).items():
            for k_, v_ in (kv_ or {}).items() if isinstance(kv_, dict) else ():
                if (p_, k_) in ang_ and isinstance(v_, (int, float)) and not isinstance(v_, bool) or p_ == 'pv' and re.match(r'(dach|wr)\d+_(name|mess)\Z', str(k_)) and _kern.dach_name(v_):   # DACH_NAME_V1
                    v_ = _kern.dach_name(v_) if isinstance(v_, str) else v_   # von Hand eingetragen: so, wie die Einrichtung ihn schreibt
                    self._angabe.setdefault('%s.%s' % (p_, k_), v_)
                    self._angabe_heute.setdefault('%s.%s' % (p_, k_), v_)
        ru_ = ((st_.get('kennwerte') or {}).get(_kern.RUHE[0]) or {}).get(_kern.RUHE[1])
        if self._ruhe_heute is None and isinstance(ru_, list):   # HAUS_REGELN_V1
            self._ruhe_heute = ru_
        pa_ = ((st_.get('kennwerte') or {}).get(_kern.PAUSE[0]) or {}).get(_kern.PAUSE[1])
        if self._pause_heute is None and isinstance(pa_, list):   # HEIZPAUSE_V1
            self._pause_heute = pa_
        from .optionen import annahmen_offen
        self._angenommen.update(annahmen_offen(st_, st_.get('kennwerte') or {}))   # ANNAHME_MERKEN_V1; was der Mensch bestaetigt hat, ist ab hier seine Zahl
        NM_ = st_.get('normierung') if isinstance(st_.get('normierung'), dict) else {}
        self._zeiten_alt, self._zonen_alt = _kern.preis_zonen_heute(NM_)   # PREIS_ZEITEN_V1
        if self._zeiten_alt:
            self._angabe['.'.join(_kern.PREIS_FEST)] = self._zeiten_alt['fest_ct']
        self._preis_alt = {k: w for k, w in NM_[_kern.PREIS_ROLLE].items() if k != 'zonen'} if isinstance(NM_.get(_kern.PREIS_ROLLE), dict) and not self._zeiten_alt else {}   # BOERSE_V1
        STL = st_.get('steller') if isinstance(st_.get('steller'), dict) else {}
        evcc_ = {f_.get('adapter') for f_ in self._E['fragen'] if f_.get('gefunden_steller')}
        for a_, w_ in sorted(STL.items()):   # HEUTE_BLEIBT_V1: aus dem Katalog, nicht aus den Fragen der ersten Rechnung -- die raet die Heizung und stellt manche Frage noch nicht
            W_ = _kern.steller_fragbar(self._KAT, a_)
            if 'adapter.' + a_ in self._antw or w_ not in W_:
                continue
            if S is not None and self._KAT['adapter'][a_].get('platz') not in S['plaetze'] and (w_ != 'niemand' or a_ in evcc_):
                continue   # was es heute nicht gibt, stellt niemand; kommt eine Wallbox dazu, die evcc schon fuehrt, steht evcc vorgewaehlt da
            if a_ == 'sg_ready' and w_ == 'eigen' and S is not None and not S['wahl'].get('wp.sg4'):
                w_ = 'niemand'   # der eigene Weg ohne Kontakt schaltet nichts: so hat es der Mensch gewaehlt
            self._antw['adapter.' + a_] = w_
        B_ = st_.get('bausteine') if isinstance(st_.get('bausteine'), dict) else {}
        for a_, x_ in sorted(self._KAT['adapter'].items()):   # NUR_DIE_FRAGE_V1: nennt die Auskunft keinen Steller, obwohl der Baustein an ist, gilt wie in der App die Vorgabe des Katalogs
            w_ = (self._KAT['stellwege'].get(a_) or {}).get('vorgabe')
            if 'adapter.' + a_ not in self._antw and STL.get(a_) is None and isinstance(x_, dict) and x_.get('baustein') and B_.get(x_['baustein']) is True and w_ in _kern.steller_fragbar(self._KAT, a_) and (S is None or x_.get('platz') in S['plaetze']):
                self._antw['adapter.' + a_] = w_
        if self._antw.get('adapter.auto') == 'evcc' and _kern.EVCC_VORRANG_ID not in self._antw:   # EVCC_VORRANG_V1: sagt die App es evcc heute? Gewollt, aber ohne Waermepumpe an der App noch ohne Wirkung, steht nur in den Antworten
            A_ = st_.get('antworten') if isinstance(st_.get('antworten'), dict) else {}
            self._antw[_kern.EVCC_VORRANG_ID] = 'ja' if 'ja' == A_.get(_kern.EVCC_VORRANG_ID) or STL.get(_kern.RAHMEN_SW) == 'eigen' else 'nein'
        for q_ in _kern.FAEHIG_FRAGEN:
            if q_[0] == 'netzladen' and B_.get('netzladen') is False and STL.get('hausakku') == 'niemand':
                continue   # NETZLADEN_NIEMAND_V1: aus, weil niemand den Akku steuert, heisst nicht verneint -- es gilt die gespeicherte Antwort
            if q_[1] not in self._antw and isinstance(B_.get(q_[0]), bool) and (S is None or q_[2] in S['plaetze']):   # ohne seinen Platz ist der Baustein aus, nicht verneint: es gilt die gespeicherte Antwort
                self._antw[q_[1]] = 'ja' if B_[q_[0]] else 'nein'

    @staticmethod
    def _ohne_evcc(f):
        """WP_EVCC_V1: die Frage f ohne die Antwort "evcc"."""
        wt_ = [(w, t) for w, t in zip(f['werte'], f['werte_text']) if w != 'evcc']
        return dict(f, werte=[w for w, _t in wt_], werte_text=[t for _w, t in wt_])

    @staticmethod
    def _heiz(f):
        """HEIZ_WAHL_V1: ist f die Frage nach der Heizung (Mehrfachwahl)?"""
        return _kern.HEIZ_WAHL and f.get('stufe') == 'baum' and f.get('knoten') == 'heizung' and f.get('art') not in ('adapter', 'frage')

    def _gefunden_vor(self, f):
        """VORWAHL_GEFUNDEN_V1 (21.12.2026, Nutzer: Kinderkrankheiten): eine Frage des Baums (nie ein Steller, nie eine Frage ohne Rolle) zeigt die
        Antwort der Suche vorgewaehlt: Ja, wenn ein Kandidat alle Woerter traegt (gefunden der Einrichtung) -- der Mensch prueft statt zu suchen.
        HEIZSTAB_PUFFER_V1: steckt der Heizstab laut Mensch im Puffer, ist der gefundene kein Beleg fuer einen zweiten im Warmwasser."""
        if f.get('knoten') == 'heizstab' and 'heizstab' in _kern.heiz_wahl(self._antw):
            return False
        return (VORWAHL_GEFUNDEN and f.get('stufe') == 'baum' and f.get('art') == 'ja_nein' and (f.get('gefunden') or []) == ['ja'])

    @staticmethod
    def _harmlos_vor(f):
        """FEHLT_HIER_V1, WP_VORWAHL_V1 (01.01.2027): die feste Frage nach der Waermepumpe zeigt den gefundenen Weg vorgewaehlt, auch den ueber die Integration; "Gar nicht, nur planen", wenn
        die Suche weder Kontakt noch Griff fand. Bisher blieb sie beim Weg ueber die Integration leer, und der Satz daneben riet zur Vorauswahl."""
        return bool(f.get('fest')) and f.get('vorbelegung') in f['werte']

    @staticmethod
    def _ohne_vorwahl(f):
        """HEIZ_WAHL_V1: Heizung und Warmwasser bekommen nie still die erste Antwort -- 'ohne'/'anders' ist dort keine harmlose Vorgabe wie Nein."""
        return _kern.HEIZ_WAHL and f.get('stufe') == 'baum' and f.get('knoten') in ('heizung', 'warmwasser') and f.get('art') not in ('adapter', 'frage')

    def _antwort(self, f):
        """Was auf die Frage f gilt, als Wert ihrer Auswahl (None: offen). SG_RELAIS_V1, EVCC_VORRANG_V1: zwei Antworten k\u00f6nnen denselben Steller haben."""
        w = self._antw.get(self._schl(f))
        if f.get('id') == 'adapter.sg_ready' and self._relais('sg_ready'):
            return 'eigen'
        if f.get('id') == 'adapter.auto' and w == 'evcc' and _kern.EVCC_VORRANG in f['werte']:
            return {'ja': _kern.EVCC_VORRANG, 'nein': 'evcc'}.get(self._antw.get(_kern.EVCC_VORRANG_ID))
        return w

    @staticmethod
    def _steller_da(f):
        """EVCC_VORWAHL_V1: evcc l\u00e4dt hier schon, das steht vorgew\u00e4hlt -- ausser es bleibt eine Wahl (EVCC_VORRANG_V1: allein, oder mit Vorrang f\u00fcr Akku und W\u00e4rmepumpe)."""
        return f.get('gefunden_steller') if _kern.EVCC_VORRANG not in f['werte'] else None

    def _vorbei(self, f):
        """WP_EVCC_V1: wer heute schaltet, steht nicht mehr zur Wahl (die W\u00e4rmepumpe \u00fcber evcc darf keinen Netzstrom mehr nehmen) -- dann ist die Frage wieder offen, und nichts ist
        vorgew\u00e4hlt. Ohne das bliebe der alte Weg im Entwurf, und die App lehnte ihn ab."""
        w = self._antwort(f) if f.get('art') == 'adapter' else None
        return w is not None and w not in f['werte']

    def _n_offen(self, L):
        """Zahl der Fragen ohne Antwort und ohne Vorwahl (Zweitpruefer: die Heizung zaehlt nur, solange kein Haken steht)."""
        n = 0
        for _n, f in L:
            if self._heiz(f):
                n += not (_kern.heiz_wahl(self._antw) if 'heizung' in self._antw else _kern.heiz_gefunden(f))   # HEIZ_WAHL_V1, VORWAHL_GEFUNDEN_V1
            else:
                n += self._vorbei(f) or (self._antwort(f) not in f['werte'] and not self._gefunden_vor(f) and not self._harmlos_vor(f) and not self._steller_da(f) and (f['vorbelegung'] != f['werte'][0] or self._ohne_vorwahl(f)))
        return n

    def _baum_schema(self, L, mit_ziel):
        S = {}
        for name, f in L:
            if self._heiz(f):   # HEIZ_WAHL_V1: Haken nur aus einer Antwort; "gefunden" nur als Hinweis an der Option
                gef_ = set(_kern.heiz_gefunden(f))
                vor_ = _kern.heiz_wahl(self._antw) if 'heizung' in self._antw else [k for k, _t in _kern.HEIZ_OPTIONEN if k in gef_]   # VORWAHL_GEFUNDEN_V1: was gefunden ist, steht angehakt
                key = vol.Optional(name, default=vor_) if vor_ else vol.Optional(name)
                S[key] = selector.SelectSelector(selector.SelectSelectorConfig(
                    options=[selector.SelectOptionDict(value=k, label=t + (_kern.HEIZ_GEFUNDEN if k in gef_ else '')) for k, t in _kern.HEIZ_OPTIONEN],
                    multiple=True, mode=selector.SelectSelectorMode.LIST))
                continue
            vor = self._antwort(f)
            vor = (vor if vor in f['werte'] else None) or (f['werte'][0] if f['vorbelegung'] == f['werte'][0] and not self._ohne_vorwahl(f) else None)   # V13: der erste Wert ist nein bzw. niemand
            if vor is None and self._harmlos_vor(f):
                vor = f['vorbelegung']
            if vor is None and self._steller_da(f) in f['werte']:   # EVCC_VORWAHL_V1
                vor = self._steller_da(f)
            if self._vorbei(f):
                vor = None
            if vor is None and self._gefunden_vor(f):   # VORWAHL_GEFUNDEN_V1: eine Ja/Nein-Frage des Baums nimmt, was die Suche gefunden hat (Steller nie)
                vor = 'ja'
            opt_ = list(zip(f['werte'], f['werte_text']))
            if self._ohne_vorwahl(f):   # HEIZ_WAHL_V1: "ohne Speicher" ans Ende
                opt_ = opt_[1:] + opt_[:1]
            key = vol.Optional(name, default=vor) if vor else vol.Optional(name)
            S[key] = selector.SelectSelector(selector.SelectSelectorConfig(
                options=[selector.SelectOptionDict(value=w, label=t) for w, t in opt_], mode=selector.SelectSelectorMode.LIST))
        if mit_ziel:
            for n_, z in self._ziel_namen(mit_ziel).items():
                d = (self._KAT.get('ziele') or {})[z] or {}
                vz_ = self._ziele.get(z) or (d.get('vorgabe') if z not in _kern.ZIEL_OHNE_VORBELEGUNG else None)   # BAUM_V2: ohne Vorbelegung waehlt der Mensch
                S[vol.Required(n_, default=vz_) if vz_ else vol.Optional(n_)] = selector.SelectSelector(selector.SelectSelectorConfig(
                    options=[selector.SelectOptionDict(value=str(w), label=wert_anzeige(self._KAT, z, w)) for w in d.get('werte') or []], mode=selector.SelectSelectorMode.LIST))
        return vol.Schema(S)

    def _ziele_offen(self, stufe):
        """WAHL_OFFEN_V1: Zahl der Ziele dieser Seite, die der Mensch noch waehlen muss."""
        return sum(1 for z in self._ziel_namen(stufe).values() if z in _kern.ZIEL_OHNE_VORBELEGUNG and not self._ziele.get(z))

    def _ziel_namen(self, stufe=1):
        """BAUM_V2: die Ziele dieser Seite -- Stufe 1 die ohne nur_mit, Stufe 2 die mit nur_mit, deren Platz der Baum traegt (sonst gilt still die Vorgabe)."""
        namen = {}
        pl = set(_kern.baum(self._antw)[0]) if stufe == 2 else set()
        if self._planung_da is not None:   # PLANUNG_NACH_WERTEN_V1: ein Teil ohne Messwert kommt nicht in den Plan, dann braucht er auch keine Angabe
            pl -= set(_kern.plaetze_weg(self._KAT, self._antw, self._wahl, self._fehlt()))
        hb = _kern.hausbild() is not None   # HAUSBILD_V1: alle Ziele auf einer Seite; ob die W\u00e4rmepumpe Netzstrom nehmen darf, haben die Fragen zum Haus gekl\u00e4rt
        for z, d in sorted((self._KAT.get('ziele') or {}).items()):
            if z in _kern.ZIEL_NUR_KONFIG:   # PREIS_PROGNOSE_V1: steht nur unter Konfigurieren
                continue
            nm = _kern.ZIEL_NUR_MIT.get(z)
            fehlt = nm is not None and not set(nm) & set(pl)
            if (stufe == 1 or z == 'netz_fuer_wp' or fehlt or (self._teil is not None and z in self._ziele)) if hb else ((stufe == 1) != (nm is None) or (stufe == 2 and fehlt)):
                continue
            if self._nur_eins():   # SCHALT_TEILE_V1, NUR_DIE_FRAGE_V1: das Ziel bleibt, wie es ist
                continue
            t = _kern.anzeige(self._KAT, z)   # V9
            namen[(t.split('?', 1)[0] + '?') if '?' in t else z] = z
        return namen

    @staticmethod
    def _schl(f):
        """V5: der Schluessel der Antwort -- Knoten des Baums, bei einer Stellweg-Frage ihre id (adapter.<name>)."""
        return f['id'] if f.get('art') in ('adapter', 'frage') else f['knoten']   # V16: auch die Fragen ohne Rolle

    def _baum_antworten(self, L, user_input):
        """-> die Namen der offenen Felder; traegt die gueltigen Antworten in self._antw."""
        offen = []
        for name, f in L:
            w = user_input.get(name)
            if self._heiz(f) and isinstance(w, list):   # HEIZ_WAHL_V1: mindestens ein Haken; intern der eine Wert des Baums
                w_ = [k for k, _t in _kern.HEIZ_OPTIONEN if k in w]
                if not w_:
                    offen.append(name)
                    continue
                wert_, zusatz_ = _kern.heiz_wert(w_)
                self._antw['heizung'] = wert_
                self._antw[_kern.HEIZ_WAHL_ID] = ','.join(w_)
                alt_ = getattr(self, '_heiz_zusatz', None) or {}
                for k_, v_ in alt_.items():   # ein Zusatz der vorigen Wahl gilt nicht mehr (Zurueck, zweites Absenden)
                    if k_ not in zusatz_ and self._antw.get(k_) == v_:
                        self._antw.pop(k_, None)
                self._heiz_zusatz = {k_: v_ for k_, v_ in zusatz_.items() if k_ not in self._antw or alt_.get(k_) == v_}   # nur, was die Heizung selbst gesetzt hat
                for k_, v_ in zusatz_.items():
                    self._antw.setdefault(k_, v_)
                continue
            if w in f['werte']:
                self._antw[self._schl(f)] = w
                if f.get('id') == 'adapter.sg_ready':
                    self._wp_weg_klar()
                elif f.get('id') == 'adapter.auto':
                    self._evcc_klar(f)
            else:
                offen.append(name)
        return offen

    def _wp_weg_klar(self):
        """SG_RELAIS_V1: "\u00fcber den SG-Ready-Eingang" ist derselbe Weg wie "\u00fcber ihre Integration", nur mit einem Relais als Einstellung -- einen eigenen Antrieb hat die App daf\u00fcr
        nicht. Was der Mensch gew\u00e4hlt hat, steht in WP_RELAIS_ID."""
        if self._antw.get('adapter.sg_ready') == 'eigen' and GRIFFE and 'sg_ready' in _kern.griff_wege(self._KAT):
            self._antw.update({'adapter.sg_ready': 'ha_profil', _kern.WP_RELAIS_ID: 'ja'})
        else:
            self._antw.pop(_kern.WP_RELAIS_ID, None)

    def _evcc_klar(self, f):
        """EVCC_VORRANG_V1: evcc l\u00e4dt in beiden F\u00e4llen; ob die App ihm dazu sagt, wer Vorrang hat, steht in EVCC_VORRANG_ID."""
        w = self._antw.pop('adapter.auto')
        self._antw.pop(_kern.EVCC_VORRANG_ID, None)
        if _kern.EVCC_VORRANG in f['werte'] and w in ('evcc', _kern.EVCC_VORRANG):
            self._antw[_kern.EVCC_VORRANG_ID] = 'ja' if w == _kern.EVCC_VORRANG else 'nein'
            w = 'evcc'
        self._antw['adapter.auto'] = w

    def _relais(self, a):
        """SG_RELAIS_V1: fragt die Seite griffe am Stellweg a nach Relais statt nach Einstellungen?"""
        return a == 'sg_ready' and self._antw.get('adapter.sg_ready') == 'ha_profil' and self._antw.get(_kern.WP_RELAIS_ID) == 'ja'

    async def async_step_stufe1(self, user_input=None) -> ConfigFlowResult:
        L = self._knoten(1)
        fehler, rueck = {}, []
        if user_input is not None:
            fehler = {n_: 'waehlen' for n_ in self._baum_antworten(L, user_input) + self._ziele_lesen(1, user_input)}   # WAHL_OFFEN_V1: am Feld, nicht nur oben
            if not fehler:   # WW_NUR_HOLZ_V1: einmal nachfragen, das zweite Weiter nimmt es
                rueck = [(k_, t_) for k_, t_ in _kern.baum_rueckfrage(self._antw) if ('baum', k_) not in self._bestaetigt]
                if rueck:
                    fehler['base'] = 'plausibel_weich'
                    self._bestaetigt.update(('baum', k_) for k_, _t in rueck)
            if not fehler and STUFE1_NEU:   # STUFE1_NEU_V1: die Steller auf Stufe 2 aus den Antworten von Stufe 1 (was offen ist, wie die erste Rechnung es annimmt)
                try:
                    self._E = await self.hass.async_add_executor_job(rechne_antworten, self._Z, self._G, dict(self._E0['antworten'], **self._antw))
                except Exception as x:   # noqa: BLE001
                    return self.async_abort(reason='rechenfehler', description_placeholders={'fehler': '%s: %s' % (type(x).__name__, _kern._maske(x)[:200])})
            if not fehler:
                return await self.async_step_stufe2()
        n = self._n_offen(L) + self._ziele_offen(1)
        return self.async_show_form(step_id='stufe1', data_schema=mit_eingabe(self._baum_schema(L, 1), fehler, user_input), errors=fehler, description_placeholders={
            'rekonf': ''.join('**%s**\n\n' % t_ for _k, t_ in rueck) or self._rekonf_text(),   # REKONF_V1
            'offen': _vorwahl_text(n),
            'ziele': '\n\n'.join(_kern.anzeige(self._KAT, z) for z in self._ziel_namen(1).values())})   # V9; BAUM_V2: nur die Ziele dieser Seite

    def _ziele_voll(self):
        """BAUM_V2: alle Ziele des Katalogs fuer den Entwurf -- gewaehlt, sonst die Vorgabe; ein Ziel mit nur_mit ohne seinen Platz gilt immer mit der Vorgabe
        (wie der Entwurf der CLI; ein alter Wert aus Neu konfigurieren bleibt dort nicht stehen)."""
        pl = set(_kern.baum(self._antw)[0])
        Z = {}
        for z, d in sorted((self._KAT.get('ziele') or {}).items()):
            if z in _kern.ZIEL_NUR_KONFIG:   # PREIS_PROGNOSE_V1: nur, was von der Vorgabe abweicht (sonst gilt sie ohne Eintrag)
                if self._ziele.get(z) not in (None, (d or {}).get('vorgabe')):
                    Z[z] = self._ziele[z]
                continue
            nm = _kern.ZIEL_NUR_MIT.get(z)
            frei = nm is None or bool(set(nm) & pl) or z == 'optimierung' and z in self._ziele   # was jemand gewaehlt hat, bleibt
            if self._nur_eins() and z in _kern.ZIEL_OHNE_VORBELEGUNG and z not in self._ziele:   # NUR_DIE_FRAGE_V1: nie beantwortet und hier nicht gefragt -- es bleibt offen
                continue
            Z[z] = self._ziele.get(z, (d or {}).get('vorgabe')) if frei else (d or {}).get('vorgabe')
        return Z

    def _ziele_lesen(self, stufe, user_input):
        """BAUM_V2: die Ziele dieser Seite aus der Eingabe -> die Namen der Felder ohne einen Wert des Katalogs."""
        ZL = self._KAT.get('ziele') or {}
        offen = []
        for n_, z in self._ziel_namen(stufe).items():
            w = user_input.get(n_)
            if w in ((ZL[z] or {}).get('werte') or []):
                self._ziele[z] = w
            else:
                offen.append(n_)
        return offen

    def _schalten(self):
        """ZWEITER_EINMAL_V1: die Fragen der Seite "Was darf die App schalten?" -- ohne die nach etwas anderem, das dort schaltet (Seite zweiter)."""
        L = [x for x in self._knoten(2) if not str(x[1].get('id')).startswith(_kern.ZWEITER_FRAGE)]
        P = [x[1].get('platz') for x in L]
        return sorted(L, key=lambda x: P.index(x[1].get('platz')))   # was zum selben Ger\u00e4t geh\u00f6rt, steht zusammen

    def _zweiter(self):
        """ZWEITER_FREIWILLIG_V1 (22.12.2026, Nutzer: \u00a7 14a aus der Einrichtung heraus): ob an einem Ger\u00e4t noch etwas anderes schaltet, fragt nur der Punkt daf\u00fcr unter
        Konfigurieren -> [(Stellglied, Frage)]. Sonst bleibt es, wie es ist; ohne Antwort gilt Nein."""
        L = [(f['id'][len(_kern.ZWEITER_FRAGE):], f) for _n, f in self._knoten(2) if str(f.get('id')).startswith(_kern.ZWEITER_FRAGE)]
        if self._sw_teil is None or not any(f['id'] in self._sw_teil['fragen'] for _a, f in L):
            for _a, f in L:
                self._antw.setdefault(f['id'], 'nein')
            return []
        return L

    async def async_step_stufe2(self, user_input=None) -> ConfigFlowResult:
        L = self._schalten()
        if not L:
            return await self.async_step_zweiter()
        fehler = {}
        if user_input is not None:
            fehler = {n_: 'waehlen' for n_ in self._baum_antworten(L, user_input)}
            if not fehler:
                self._gesagt = self._gesagt | {f['id'] for _n, f in L}   # HEIZKURVE_AUS_V1: nur was auf der Seite stand, hat ein Mensch beantwortet
                return await self.async_step_zweiter()
        n = self._n_offen(L)
        return self.async_show_form(step_id='stufe2', data_schema=mit_eingabe(self._baum_schema(L, 0), fehler, user_input), errors=fehler,
                                    description_placeholders={'offen': _vorwahl_text(n)})

    async def async_step_zweiter(self, user_input=None) -> ConfigFlowResult:
        """ZWEITER_EINMAL_V1 (22.12.2026, Leser: dreimal dieselbe Frage, mit Nein vorgewaehlt): einmal ankreuzen, wo noch etwas anderes schaltet. Vorgewaehlt ist nur, was
        eingerichtet ist (Neu konfigurieren) oder der Mensch hier schon gesagt hat."""
        L = self._zweiter()
        if not L:
            return await self._nach_schalten()
        fehler, (nichts, nt) = {}, _kern.ZWEITER_WAHL[1]
        if user_input is not None:
            w = [x for x in user_input.get(_kern.ZWEITER_WAHL[0]) or [] if x == nichts or x in [a for a, _f in L]]
            if not w:
                fehler[_kern.ZWEITER_WAHL[0]] = 'waehlen'
            elif nichts in w and len(w) > 1:
                fehler[_kern.ZWEITER_WAHL[0]] = 'zweiter_allein'
            else:
                self._antw.update({f['id']: 'ja' if a in w else 'nein' for a, f in L})
                return await self._nach_schalten()
        vor = [a for a, f in L if self._antw.get(f['id']) == 'ja'] or ([nichts] if self._rekonf is not None or all(self._antw.get(f['id']) == 'nein' for _a, f in L) else [])
        S = {vol.Optional(_kern.ZWEITER_WAHL[0], default=vor) if vor else vol.Optional(_kern.ZWEITER_WAHL[0]): selector.SelectSelector(selector.SelectSelectorConfig(
            options=[selector.SelectOptionDict(value=nichts, label=nt)] + [selector.SelectOptionDict(value=a, label=_kern.ZWEITER_WAHL[2][a]) for a, _f in L], multiple=True, mode=selector.SelectSelectorMode.LIST))}
        return self.async_show_form(step_id='zweiter', data_schema=mit_eingabe(vol.Schema(S), fehler, user_input), errors=fehler)

    async def _nach_schalten(self):
        """PLANUNG_NACH_WERTEN_V1 (23.12.2026, fremde Haeuser): die Seite planung kommt nach den Messwerten. Erst dann steht fest, ob die App die Waermepumpe plant -- vorher fragte sie
        nach der Waermequelle auch, wo Home Assistant von der Waermepumpe nichts kennt, und die Antwort ging verloren. Ohne die Fragen zum Haus bleibt die alte Reihenfolge."""
        self._planung_da = None
        return await (self._werte_start() if _kern.hausbild() is not None else self.async_step_planung())

    async def async_step_planung(self, user_input=None) -> ConfigFlowResult:
        """ZIELE_EIGEN_V1 (22.12.2026, Leser: Ziele standen zwischen den Fragen nach dem Schalten): womit und worauf die App plant."""
        weiter = self._werte_start if self._planung_da is None else self._werte_weiter
        if not self._ziel_namen(2):   # BAUM_V2: nur die Ziele, die dieses Haus hat
            self._planung_da = self._planung_da if self._planung_da is None else True
            return await weiter()
        fehler = {}
        if user_input is not None:
            fehler = {n_: 'waehlen' for n_ in self._ziele_lesen(2, user_input)}
            if not fehler:
                self._planung_da = self._planung_da if self._planung_da is None else True
                return await weiter()
        return self.async_show_form(step_id='planung', data_schema=mit_eingabe(self._baum_schema([], 2), fehler, user_input), errors=fehler)

    # ---------------------------------------------------------------- FORTSCHRITT_V1 (25.12.2026, Nutzer: "man sieht nicht den Fortschritt innerhalb des Schrittes")
    def fortschritt(self, sid, davor):
        """-> (die wievielte Seite dieser Etappe, von wie vielen) oder None. davor: die Schritte vor dieser Seite, in ihrer Reihenfolge. Liest nur. Was erst spaetere Antworten
        entscheiden, zaehlt so, wie es jetzt aussieht."""
        antw, self._antw = self._antw, dict(self._antw)   # _knoten merkt sich dabei Antworten: vor der Adresse von evcc waere das "niemand" am Hausakku, und die naechste Seite zeigte es vorgewaehlt
        try:
            return self._fortschritt(sid, davor)
        finally:
            self._antw = antw

    def _fortschritt(self, sid, davor):
        i = next((n for n, S in enumerate(ETAPPEN) if sid in S), None)
        if i is None or self._teil is not None:
            return None
        if i == 2:   # die Werte: die Seiten stehen fest
            i_ = self._i - (sid == 'helfer')   # die Rueckfrage zu einem Helfer gehoert zur Seite davor
            L = [n for n, (g, R, _n) in enumerate(self._seiten) if n == i_ or R or g == _kern.GERAETE_KNOTEN or self._angaben(g)]
            return L.index(i_) + 1, len(L)
        war, eins = [], {'verbrauch_stimmt': 'verbrauch', 'dach_wr': 'dach'}
        for x in reversed(davor):   # nur der letzte Gang durch diese Etappe; mehrere Dachflaechen sind eine Seite, der Verbrauch samt seiner Rueckfrage auch
            if x not in ETAPPEN[i]:
                break
            x = eins.get(x, x)
            if not war or x != war[-1] or x == 'haus':
                war.append(x)
        if sid != 'haus' and war[:1] == [eins.get(sid, sid)]:
            war.pop(0)
        nr = len(war) + 1
        return nr, nr + (self._hb_rest() if sid == 'haus' else self._angaben_rest(sid) if i == 3 else int(sid == 'regeln' or sid == 'evcc' and bool(self._schalten())))

    def _hb_rest(self):
        """FORTSCHRITT_V1: wie viele Seiten nach dieser noch zum Haus kommen, mit dem Bild: mit dem, was vorgewaehlt ist, sonst mit der ersten Antwort."""
        HB, b, n = _kern.hausbild(), dict(self._hb_bisher()), 0
        L = HB.runde(b)
        while L and n < len(HB.FRAGEN):
            for f in L:
                w = self._hb_vorwahl(f, b)
                if w in (None, []) or f[0] == 'warmwasser':
                    w = self._hb.get(f[0]) or next(([x] if f[3] else x for x, _t in HB.wahl(f, b)), None) if w in (None, []) else [x for x in w if x != HB.STAB_HIER[0]]
                b[f[0]] = w
            n, vor = n + 1, L
            L = HB.runde(b)
            if [f[0] for f in L] == [f[0] for f in vor]:   # diese Antwort laesst er nicht gelten
                break
        return max(1, n)

    def _angaben_rest(self, sid):
        """FORTSCHRITT_V1: wie viele Seiten der Etappe Angaben nach dieser noch kommen (dieselben Fragen wie _werte_weiter)."""
        netz = lambda: self._preis_lage() is not None and (self._preis or {}).get('quelle') != self._wahl[_kern.PREIS_ROLLE]   # noqa: E731
        F = (('richtung', None), ('prognose', lambda: False), ('dach', lambda: self._dach is None and _kern.dach_gefragt(self._KAT, self._antw, self._wahl, self._z_dach())),
             ('planung', lambda: self._planung_da in (None, False) and bool(self._ziel_namen(2))), ('verbrauch', self._verbrauch_fragen), ('preis', netz),
             ('zeiten', lambda: self._antw.get('hb.vertrag') == 'zeiten' and self._zeiten_ok and self._zeiten is None),
             ('tarif', lambda: not self._tarif and bool(self._angaben(_kern.ANGABEN_SEITE))), ('griffe', None))
        hier = {'verbrauch_stimmt': 'verbrauch', 'dach_wr': 'dach', 'preis_app': 'preis', 'griffe_rezept': 'griffe', 'griffe_wert': 'griffe'}.get(sid, sid)
        N = [n for n, _f in F]
        n, war = sum(1 for _n, f in F[N.index(hier) + 1:] if f and f()), self._gr_fertig
        try:   # je Stellweg zwei Seiten: womit, und mit welchen Werten; ein erkannter Akku hat nur eine
            self._gr_fertig = set(war) | ({'hausakku'} if sid == 'griffe_rezept' else {self._gr_a} if hier == 'griffe' else set())
            while (a := self._griff_naechster()) is not None:
                n += 1 if a == 'hausakku' and self._griff_rezept() is not None else 2
                self._gr_fertig.add(a)
        finally:
            self._gr_fertig = war
        return n + (sid == 'griffe')

    # ---------------------------------------------------------------- Werte je Gruppe (feste Schritt-IDs)
    async def _werte_start(self):
        E0 = self._E
        try:   # V4: mit den Antworten neu rechnen (Werte, Listen, Geraete, Entdoppeln nur fuer die Plaetze, die der Baum traegt)
            self._E = await self.hass.async_add_executor_job(rechne_antworten, self._Z, self._G, dict(self._antw))
        except Exception as x:   # noqa: BLE001
            return self.async_abort(reason='rechenfehler', description_placeholders={'fehler': '%s: %s' % (type(x).__name__, _kern._maske(x)[:200])})
        geht_nicht = {f['id'] for f in self._E['fragen'] if f.get('art') == 'adapter' and f['id'] in self._antw and self._E['antworten'].get(f['id']) != self._antw[f['id']]}
        if geht_nicht:   # V13: wer stellt -- der Kern nimmt mit diesen Antworten einen gewaehlten Steller nicht an (z. B. ohne die Wallbox): zurueck auf die Seite, nie still ein anderer
            E1, self._E = self._E, E0
            self._sw_dazu |= geht_nicht   # auch im Schaltweg: was nicht mehr passt, steht mit da (sonst kaeme der Mensch hier nie weiter)
            L = self._schalten()
            fehler = {name: 'steller' for name, f in L if f['id'] in geht_nicht}
            if fehler:
                return self.async_show_form(step_id='stufe2', data_schema=self._baum_schema(L, 0), errors=fehler, description_placeholders={'offen': _vorwahl_text(self._n_offen(L))})
            self._E = E1   # STELLER_OHNE_FRAGE_V1 (22.12.2026, Zufallsprobe: ohne Ende zurueck auf dieselbe Seite): das Geraet gibt es nicht mehr, darum fragt keine Seite danach -- es gilt, was der Kern sagt
            self._antw.update({i: E1['antworten'].get(i) for i in geht_nicht})
        self._wahl = {o['rolle']: o['entity'] for o in self._E['ohne_frage'] if not self._leer_still(o['rolle']) and not set(_rekonf.liste(o['entity'])) & set(self._griff_belegt(o['rolle']))}   # ZWEI_SCHREIBER_V1
        if not self._hk_geraet():   # HK_EHRLICH_V1: "hier stellt die App um" fragt niemand, wo sie nichts umstellt
            self._E = dict(self._E, fragen=[f for f in self._E['fragen'] if f.get('rolle') != _kern.HK_STELLEN], ohne_frage=[o for o in self._E['ohne_frage'] if o['rolle'] != _kern.HK_STELLEN])
            self._wahl.pop(_kern.HK_STELLEN, None)
        self._seiten = _kern.werte_seiten(self._E, self._KAT, self._antw)
        if _kern.PROGNOSE_WAHL:   # PROGNOSE_WAHL_V1: statt der sechs Felder eine Frage, woher sie kommt (Seite prognose)
            self._seiten = [(g, [k for k in R if k not in _kern.DACH_PROGNOSE], n) for g, R, n in self._seiten]
            self._prognose = None
        self._i = 0
        if self._rekonf is not None:   # REKONF_V1
            self._rekonf_seiten()
        self._seiten_filtern()   # NUR_PFLICHT_V1 / TEIL_V1
        return await self._werte_weiter()

    def _baustein_offen(self, F, nur=None, heute=None):
        """STELLER_BRAUCHT_V1: die Werte, die ein Steller braucht und die weder heute noch im Vorschlag einen Wert haben -> set (nur: ein Stellweg). heute = die Rollen
        des Standorts: in einem Teil oder Schaltweg uebernimmt niemand still einen Vorschlag, dort zaehlt er nicht als Wert."""
        w = heute if heute is not None else {k: self._wahl.get(k) or (F.get(k) or {}).get('vorbelegung') for k in self._KAT['eintraege']}
        return {k for a, L in _kern.baustein_offen(self._KAT, self._antw, w, self._fehlt()).items() if nur in (None, a) for k in L}

    def _heute_wahl(self):
        """TEIL_STAND_V1: die Rollen des Standorts (Neu konfigurieren), None ohne lesbaren Standort."""
        S = (self._rekonf or {}).get('standort')
        return S['wahl'] if S is not None else None

    def _stand_behalten(self, nur):
        """TEIL_STAND_V1 (Zweitpruefer 22.12.2026): was keine Seite fragt, bleibt genau wie am Standort -- auch eine Entity, die Home Assistant gerade nicht kennt
        (nach einem Neustart fehlen ganze Integrationen), und nie kommt still etwas dazu. nur(k): gehoert der Wert zu dem, was der Mensch hier aendert?"""
        H = self._heute_wahl()
        if H is None:
            return
        gezeigt = {k for _g, R, _n in self._seiten[self._i:] for k in R}
        davor = {k for _g, R, _n in self._seiten[:self._i] for k in R} - gezeigt   # HEUTE_BLEIBT_V1: "Aendern ..." an einem Wert ueberspringt diese Seiten
        for k, e in self._KAT['eintraege'].items():
            if e.get('gruppe') != 'rolle' or k in gezeigt or (nur(k) and self._wahl.get(k) and k not in davor):
                continue
            if H.get(k):
                self._wahl[k] = list(H[k]) if isinstance(H[k], list) else H[k]
            elif k in self._weg_vor:
                self._wahl[k] = self._weg_vor[k]
            else:
                self._wahl.pop(k, None)

    def _neu_erkannt_zeigen(self):
        """TEIL_STAND_V1: ein sicher erkannter Wert steht sonst nur in der Zaehlung der Seite. Ist er heute nicht oder anders eingerichtet, bekommt er sein Feld --
        nichts kommt still dazu, und der Mensch sieht, was er uebernimmt."""
        H = self._heute_wahl()
        if H is None:
            return
        O = {o['rolle']: o['entity'] for o in self._E['ohne_frage'] if o['rolle'] not in self._akku_drin}
        for k in sorted(O):
            if _rekonf.liste(O[k]) == _rekonf.liste(H.get(k)) or any(k in R for _g, R, _n in self._seiten):
                continue
            S, i, _grund = _rekonf.einsprung(self._KAT, self._seiten, k, self._antw, set(O))
            if i is not None:
                self._i += len(S) > len(self._seiten) and i <= self._i and bool(self._rekonf.get('ziel'))   # eine Seite kam vor dem Einsprung dazu
                self._seiten = S

    def _seiten_filtern(self):
        """NUR_PFLICHT_V1 (Einrichtung): nur Pflicht-Felder -- sichtbare Pflicht immer; Pflicht mit Ersatz oder pflicht_mit_platz, solange sie keinen Wert hat;
        jedes Feld, dessen Vorschlag die Pruefung je Feld nicht besteht (Zweitpruefer M1/S6). Ein freiwilliges Feld behaelt still seinen Vorschlag (wie ein
        Weiter ohne Aenderung) und steht im Abschluss. TEIL_V1 (Neu konfigurieren mit Teil): nur die Felder der Plaetze, die am Knoten des Teils haengen (Baum
        mit seiner Antwort minus Baum mit nein); die uebrigen behalten den Standort und zaehlen weiter als Feld (doppelt statt still frei, Zweitpruefer M2).
        Eine Seite ohne Feld und ohne Angabe faellt weg (die Geraete-Seite bleibt bei der Einrichtung, beim Teil nur fuer den Teil geraete)."""
        K = self._KAT['eintraege']
        F = {f['rolle']: f for f in self._E['fragen'] if f.get('rolle')}
        self._seiten_voll = list(self._seiten)
        self._akku_drin = self._akku_steckt(F)
        for k in self._akku_drin:
            self._wahl.pop(k, None)
        if self._sw_teil is not None:   # SCHALT_TEILE_V1: nur die Werte dieses Schaltwegs
            self._teil_neu = set()
            a_ = self._sw_teil['adapter'] if self._antw.get(self._sw_teil['fragen'][0]) not in (None, 'nein', 'niemand', 'ha_profil') else None   # die Griffe einer Integration haben ihre eigene Seite
            BO = self._gebraucht = self._baustein_offen(F, a_, self._heute_wahl() or self._wahl)
            self._nur = lambda k: a_ is not None and ((K.get(k) or {}).get('adapter') == a_ or k in BO)
            ger = still = False
        elif self._teil is not None:
            pl = set(_kern.baum(self._antw)[0])
            hb = self._hb_teil()
            neu = pl - (set((self._stand or {}).get('plaetze') or ()) if hb else set(_kern.baum(dict(self._antw, **{self._teil: 'nein'}))[0]))   # HAUSBILD_V1: gefragt wird, was gegen heute dazukommt
            neu |= {'auto'} if self._wallbox_neu() or self._auto_leer() else set()
            self._teil_neu = neu
            BO = self._gebraucht = self._baustein_offen(F, None, dict(self._heute_wahl() or self._wahl, **{k: self._wahl.get(k) or (F.get(k) or {}).get('vorbelegung') for k, e in K.items() if e.get('platz') in neu}))   # ein neuer Hausakku braucht an der Wallbox eigene Werte
            nn = self._nur_noetig(F) if FELDER_KNAPP else lambda k: True
            self._nur = lambda k: (((K.get(k) or {}).get('platz') in neu or (K.get(k) or {}).get('pflicht_mit_platz') in neu) and nn(k)) or k in BO or (hb is not None and hb[0] == 'hb.vertrag' and k == _kern.PREIS_ROLLE)
            ger = self._teil == _kern.GERAETE_KNOTEN or (hb is not None and hb[0] == 'hb.strom' and 'geraete' in ((self._hb or {}).get('strom') or ()))
            still = False
        elif self._rekonf is None and NUR_PFLICHT:
            self._gebraucht = self._baustein_offen(F)
            self._nur = self._nur_noetig(F)
            ger, still = self._geraete_gefragt(), True
        else:
            self._gebraucht = self._baustein_offen(F, None, dict({k: (F.get(k) or {}).get('vorbelegung') for k in F}, **self._wahl)) if self._rekonf is not None else set()
            if self._rekonf is not None:
                self._neu_erkannt_zeigen()
                self._stand_behalten(lambda k: True)
            if self._rekonf is None or not FELDER_KNAPP:
                return
            self._nur = self._nur_noetig(F)
            ger, still = True, False
        S, ab = [], self._i if self._rekonf is not None and self._teil is None else 0   # FELDER_KNAPP_V1: nach einem Einsprung bleiben die Seiten bis dorthin stehen
        for g, R, n in self._seiten:
            if g == _kern.GERAETE_KNOTEN:
                if ger:
                    S.append((g, R, n))
                continue
            R2 = [k for k in R if self._nur(k)]
            for k in R:
                if k not in R2 and still:
                    vb = (F.get(k) or {}).get('vorbelegung')
                    if vb and k not in self._wahl:
                        self._wahl[k] = vb
                    self._still.append(k)
                elif k not in R2 and k in _kern.ERSATZ_STILL and not self._wahl.get(k):
                    self._ersatz_weg.add(k)   # FELDER_KNAPP_V1: auch beim Neu konfigurieren rechnet der Plan mit dem Ersatz
            if R2 or len(S) <= ab and ab or self._angaben(g):
                S.append((g, R2, n))
        self._seiten = S
        self._i = ab
        if self._rekonf is not None:
            self._stand_behalten(self._nur)

    def _geraete_gefragt(self):
        """NUR_WAS_DA_IST_V1 (Nutzer 22.12.2026: was nicht da ist, wird nicht gefragt): ohne angekreuzte Messsteckdosen keine Geraete-Seite, ausser fuer die Warmwasser-Waermepumpe, die dort gewaehlt wird."""
        return not _kern.hb_da(self._antw) or 'geraete' in str(self._antw.get(_kern.HB_VOR + 'strom') or '').split(',') or bool(_kern.hb_standort(self._antw)[2]['geraete'])

    def _nur_noetig(self, F):
        """NUR_PFLICHT_V1 -> nur(rolle): bekommt dieser Wert bei der Einrichtung ein Feld? FELDER_KNAPP_V1 (22.12.2026, Leser: "Neu konfigurieren" zeigte an der W\u00e4rmepumpe 16 Felder, fast alle
        leer): beim Neu konfigurieren genauso, dazu jedes, das heute einen Wert hat oder gerade gefunden wurde. Alle \u00fcbrigen stehen unter Konfigurieren, "Anlage \u00e4ndern"."""
        K, BO = self._KAT['eintraege'], self._gebraucht
        da = lambda k: self._wahl.get(k) or (F.get(k) or {}).get('vorbelegung')   # noqa: E731
        self._empfohlen = {k for k in _kern.WERTE_EMPFOHLEN if not da(k)}   # LADEKABEL_V1
        self._empfohlen |= {k for k in _kern.WERTE_ANGEBOT if not da(k) and self._V.get(k)}   # WP_STROM_V1
        wa_ = {k: da(k) for k in K if da(k)}
        if _kern.akku_leistung_fehlt(self._KAT, self._Z, _kern.baum(self._antw)[0], wa_) and not helfer_quellen(self._Z, wa_, 'akku', self._G) and any(_akku_teil(self._Z, c.get('entity')) for k in _kern.AKKU_HALB for c in (F.get(k) or {}).get('angebot') or ()):
            self._empfohlen |= set(_kern.AKKU_HALB)   # AKKU_RICHTUNG_V1: es gibt nur einzelne, unsichere Vorschlaege -- fragen, statt den Akku still zum Verbrauch zu zaehlen

        def nur(k):
            e = K.get(k) or {}
            if k in BO or k in self._empfohlen:   # STELLER_BRAUCHT_V1: ohne diesen Wert stellt die App hier nicht
                return True
            if k in _kern.ERSATZ_STILL and not da(k) and _kern.fehlt_ersatz(self._KAT, k, {x for x in K if da(x) or (x in F and _pflicht_sichtbar(K[x]))}):
                return False   # ERSATZ_DA_V1: der Ersatz ist da oder wird ohnehin gefragt
            if _pflicht_sichtbar(e) or (_kern.NORM_WAHL and k in _kern.NORM_SUMME and k not in _kern.VERBRAUCHSZAEHLER) or (F.get(k) or {}).get('mehrere'):   # NORM_WAHL_V1: PV gesamt -- ob es mehrere Wechselrichter sind, weiss nur der Mensch; NUR_EIN_GERAET_V1: welche von zwei Wallboxen gilt, auch
                return True
            vb = da(k)
            if e.get('pflicht', True) and vb in (None, '', []):
                return True   # Pflicht mit Ersatz/pflicht_mit_platz ohne Wert: fragen (der Ersatz sagt sonst nichts)
            return bool(vb) and bool(befund(self._KAT, k, vb, self._Z, self._kann))   # ein verdaechtiger Vorschlag geht nie still durch
        if self._rekonf is None:
            return lambda k: k in BO or (self._passt(k) and nur(k))   # ein Haus ohne Pufferspeicher hat keine Puffertemperatur
        ziel = (self._rekonf.get('ziel') or (None,))[0]
        return lambda k: k == ziel or (k not in self._akku_drin and self._passt(k) and bool(da(k) or nur(k)))

    def _passt(self, k):
        """feld_passt, und die laufende App kennt den Wert (LADEWEG_V2: eine aeltere lehnte den ganzen Entwurf ab)."""
        if k == 'pv.zaehler_tag' and not _kern.einzeln_zeigen(self._KAT, k, dict({f['rolle']: f.get('vorbelegung') for f in self._E['fragen'] if f.get('rolle') in ('pv.ac_w', 'pv.w', 'pv.heute_kwh')}, **{x: _kern.richtung_quellen(w, self._norm_form.get(x)) if str(x).startswith('pv.') else w for x, w in self._wahl.items() if w}),
                                                              {x[3:]: w for x, w in self._angabe.items() if x.startswith('pv.wr')}) and not len(self._V.get(k) or ()) > 1:   # PV_KLAR_V1
            return False
        return _kern.feld_passt(k, self._antw) and (k != 'heizkessel.ww_laedt' or self._kann is None or 'kessel_ww' in self._kann)

    def _wallbox_neu(self):
        """WALLBOX_NEU_V1: Bisher lud das Auto an einem Kabel mit Z\u00e4hler, jetzt an einer Wallbox (oder umgekehrt)? Dann fragt die Seite neu."""
        alt = set(str((self._hb_anfang or {}).get(_kern.HB_VOR + 'strom') or '').split(',')) & {'kabel', 'wallbox'}
        neu = set((self._hb or {}).get('strom') or ()) & {'kabel', 'wallbox'}
        return len(alt) == len(neu) == 1 and alt != neu

    def _auto_leer(self):
        """EVCC_DIREKT_V1: Die Wallbox steht am Standort, aber ohne einen Wert, und evcc ist inzwischen direkt verbunden? Dann fragt die Seite jetzt danach."""
        return 'wallbox' in ((self._hb or {}).get('strom') or ()) and 'auto' in ((self._stand or {}).get('plaetze') or ()) and any(
            _evcc.url_aus(e) for e in self.hass.config_entries.async_entries(DOMAIN)) and not any(
            w for k, w in (self._heute_wahl() or {}).items() if (self._KAT['eintraege'].get(k) or {}).get('platz') == 'auto')

    def _auto_wahl(self, W):
        """WALLBOX_NEU_V1: Beim Wechsel gelten die Werte von gestern nicht mehr als Vorschlag, sobald es neue gibt: der Z\u00e4hler am Kabel misst die Wallbox vielleicht gar
        nicht, und der Plan s\u00e4he kein Laden. Steuert niemand die neue Wallbox, bleibt der Z\u00e4hler stehen."""
        if not self._wallbox_neu() or self._antw.get('adapter.auto') == 'niemand' and 'wallbox' in self._hb['strom']:
            return W
        return {k: w for k, w in W.items() if self._KAT['eintraege'][k].get('platz') != 'auto'}

    def _rekonf_seiten(self):
        """REKONF_V1, nach dem Neu-Rechnen: die Werte und Geraete des Standorts stehen vor dem Vorschlag; mit vorgemerkter Rolle beginnen die Werte-Seiten
        bei ihrer Seite (rekonf.einsprung) -- die Seiten davor behalten, was vorbelegt ist, wie ein Weiter ohne Aenderung."""
        S = self._rekonf['standort']
        if S is not None:
            self._wahl.update(self._weg_vor)   # WEG_SONST_V1
            self._wahl.update(self._auto_wahl(_rekonf.wahl_vor(S, self._Z)))
        if self._geraete_vor is not None:
            qv = next((f for f in self._E['fragen'] if f['id'] == 'verbraucher'), None) or {'angebot': [], 'vorbelegung': []}
            self._verbr = self._verbr_bauen(self._geraete_vor if self._teil not in (None, _kern.GERAETE_KNOTEN, 'hb.strom') else self._geraete_gueltig(self._geraete_vor), qv)   # TEIL_STAND_V1: ein Teil, der nicht nach Geraeten fragt, laesst sie alle stehen
        rolle = self._rekonf.get('rolle')
        if _kern.PROGNOSE_WAHL and rolle in _kern.DACH_PROGNOSE:   # PROGNOSE_WAHL_V1: "Aendern ..." an der Prognose fuehrt zur Frage nach ihrer Quelle, sie kommt nach den Werten
            self._i, self._rekonf['rolle'] = len(self._seiten), None
        elif rolle:
            seiten, i, grund = _rekonf.einsprung(self._KAT, self._seiten, rolle, self._antw, {o['rolle'] for o in self._E['ohne_frage']})
            self._rekonf['grund'] = grund
            if i is not None:
                self._seiten, self._i = seiten, i
                self._rekonf['ziel'] = (rolle, i, seiten[i][0])
            self._rekonf['rolle'] = None   # einmal (ein Zurueck auf Stufe 2 springt nicht noch einmal)

    def _geraet_misst(self, x):
        """Misst diese Entity eine Leistung (W, kW oder MW)? Ein Geraet des Standorts, das gerade nicht erreichbar ist, traegt keine Einheit -- es bleibt."""
        z = self._Z.get(x) or {}
        return isinstance(x, str) and x.startswith('sensor.') and ((z.get('attributes') or {}).get('unit_of_measurement') in _kern.MESS_WATT
                                                                    or (x in self._geraete_platz and str(z.get('state')).lower() in ('unavailable', 'unknown')))

    def _geraete_gueltig(self, ents):
        """REKONF_V1: die Geraete des Standorts, die die Geraete-Seite annaehme (bekannt, Leistung in W, keine Rolle)."""
        rollen = {y for v in self._wahl.values() for y in (v if isinstance(v, list) else [v]) if y}
        return [x for x in ents if isinstance(x, str) and _EID.match(x) and x in self._Z and self._geraet_misst(x) and x not in rollen]

    def _verbr_bauen(self, sel, qv):
        """Die gewaehlten Geraete -> [{'entity', 'platz', 'text'}]: zuerst die aus dem Angebot (seine Reihenfolge), dann die eingetippten. REKONF_V1: ein
        Geraet, das der Standort traegt, behaelt seinen Platz dort (bei der Einrichtung leer: wie vorher)."""
        ang = [a['entity'] for a in qv['angebot']]
        P = self._geraete_platz
        return ([dict(a, platz=P.get(a['entity'], a.get('platz'))) for a in qv['angebot'] if a['entity'] in sel]
                + [{'entity': x, 'platz': P.get(x), 'text': ''} for x in sel if x not in ang])

    def _z_dach(self):
        """PROGNOSE_REICHT_V1: die Zustaende, nach denen der Kern beurteilt, ob die Solar-Prognose reicht. Liefert die Prognose, die am laufenden Haus gilt, gerade
        nichts, laesst sich das nicht beurteilen (None: die Wahl zaehlt) -- niemand fragt deshalb nach Modulflaechen. True: sie kommt aus dem Energie-Dashboard (PROGNOSE_DASH_V1)."""
        if (self._prognose or {}).get('art') == 'dash':
            return True
        H = self._heute_wahl() or {}
        for k in _kern.DACH_PROGNOSE:
            w = self._wahl.get(k)
            if w and w == H.get(k) and any(str((self._Z.get(x) or {}).get('state')).lower() in ('unavailable', 'unknown', 'none', '') for x in (w if isinstance(w, list) else [w])):
                return None
        return self._Z

    def _seite_leer(self):
        """Hat die naechste Werte-Seite nichts mehr zu fragen (ihr Teil ist auf einer Seite davor weggefallen)?"""
        g, R, _n = self._seiten[self._i]
        return not R and g != _kern.GERAETE_KNOTEN and not self._angaben(g)

    async def _werte_weiter(self):
        while self._i < len(self._seiten) and self._seite_leer():
            self._i += 1
        if self._i >= len(self._seiten):
            if await self._richtung_fragen():   # RICHTUNG_V1
                return await self.async_step_richtung()
            if await self._prognose_fragen():   # PROGNOSE_WAHL_V1
                return await self.async_step_prognose()
            if self._dach is None and (self._teil is None or 'pv' in self._teil_neu) and _kern.dach_gefragt(self._KAT, self._antw, self._wahl, self._z_dach()):   # DACH_FRAGE_V1
                return await self.async_step_dach()
            if self._planung_da is None and _kern.hausbild() is not None:   # PLANUNG_NACH_WERTEN_V1: ab hier stehen die Werte fest
                self._planung_da = False
            if self._planung_da is False:
                return await self.async_step_planung()
            if self._verbrauch_fragen():   # VERBRAUCH_FRAGE_V1
                return await self.async_step_verbrauch()
            if (self._teil in (None, 'hb.vertrag') or 'netz' in self._teil_neu) and self._preis_lage() is not None and (self._preis or {}).get('quelle') != self._wahl[_kern.PREIS_ROLLE]:   # BOERSE_V1
                return await self.async_step_preis()
            if self._antw.get('hb.vertrag') == 'zeiten' and self._zeiten_ok and self._zeiten is None and (self._teil in (None, 'hb.vertrag') or 'netz' in self._teil_neu):   # PREIS_ZEITEN_V1
                return await self.async_step_zeiten()
            if self._teil == 'hb.netzentgelt' and not self._netz_fertig:   # PREIS_ZEITEN_V1
                return await self.async_step_netzentgelt()
            if not self._tarif and self._angaben(_kern.ANGABEN_SEITE):   # V13: die Angaben am Netz, wenn alle Werte feststehen
                return await self.async_step_tarif()
            if self._griff_naechster() is not None:   # GRIFFE_EINRICHTUNG_V1
                return await self.async_step_griffe()
            return await self.async_step_abschluss()
        return await getattr(self, 'async_step_' + self._seiten[self._i][0])()

    async def async_step_strom(self, user_input=None) -> ConfigFlowResult:
        return await self._werte('strom', user_input)

    async def async_step_speicher(self, user_input=None) -> ConfigFlowResult:
        return await self._werte('speicher', user_input)

    async def async_step_auto(self, user_input=None) -> ConfigFlowResult:
        return await self._werte('auto', user_input)

    async def async_step_waerme_waermepumpe(self, user_input=None) -> ConfigFlowResult:   # V6: Waerme als Zweige
        return await self._werte('waerme_waermepumpe', user_input)

    async def async_step_waerme_puffer(self, user_input=None) -> ConfigFlowResult:   # V6: Waerme als Zweige
        return await self._werte('waerme_puffer', user_input)

    async def async_step_waerme_warmwasser(self, user_input=None) -> ConfigFlowResult:   # V6: Waerme als Zweige
        return await self._werte('waerme_warmwasser', user_input)

    async def async_step_waerme_heizstab(self, user_input=None) -> ConfigFlowResult:   # V6: Waerme als Zweige
        return await self._werte('waerme_heizstab', user_input)

    async def async_step_waerme_holzkessel(self, user_input=None) -> ConfigFlowResult:   # V6: Waerme als Zweige
        return await self._werte('waerme_holzkessel', user_input)

    async def async_step_waerme_heizkessel(self, user_input=None) -> ConfigFlowResult:   # KESSEL_V1: Gas, \u00d6l, Pellets, Fernw\u00e4rme
        return await self._werte('waerme_heizkessel', user_input)

    async def async_step_waerme_solarthermie(self, user_input=None) -> ConfigFlowResult:   # V6: Waerme als Zweige
        return await self._werte('waerme_solarthermie', user_input)

    async def async_step_waerme_haus(self, user_input=None) -> ConfigFlowResult:   # V6: Waerme als Zweige
        return await self._werte('waerme_haus', user_input)

    async def async_step_waerme_nebengebaeude(self, user_input=None) -> ConfigFlowResult:   # V6: Waerme als Zweige
        return await self._werte('waerme_nebengebaeude', user_input)

    async def async_step_umgebung(self, user_input=None) -> ConfigFlowResult:
        return await self._werte('umgebung', user_input)

    async def async_step_steuerung(self, user_input=None) -> ConfigFlowResult:   # V5: die Felder der Stellwege
        return await self._werte('steuerung', user_input)

    # ---------------------------------------------------------------- V13: Angaben (Kennwerte als Zahl)
    def _angaben(self, gid):
        """V13: die Angaben dieser Seite fuer die Antworten des Baums und die Wahl bis hier (kern.angaben) -> [(frage, feldname)]; der Feldname nennt den Bereich."""
        wahl = self._wahl
        if gid != _kern.ANGABEN_SEITE:   # DACH_FRAGE_V1: auf einer Werte-Seite gilt, was dort vorgeschlagen steht, sonst fragt sie neben einer gefundenen Solar-Prognose nach dem Wechselrichter
            wahl = dict({f['rolle']: f['vorbelegung'] for f in self._E['fragen'] if f.get('rolle')}, **wahl)
        wahl = self._mit_zeiten(wahl)
        weg = _kern.plaetze_weg(self._KAT, self._antw, self._wahl, self._fehlt())
        return [(q, _kern.angabe_name(q))   # ANGABE_NAME_V1
                for q in _kern.angaben(self._KAT, self._antw, wahl, self._E.get('fehlt') or (), self._z_dach(), werte=self._Z) if q['seite'] == gid and q['platz'] not in weg and self._angabe_gefragt(q)
                and not (_kern.VERBRAUCH_FRAGE and (q['platz'], q['kennwert']) == _kern.VERBRAUCH)]   # die hat eine eigene Seite

    def _angabe_gefragt(self, q):
        """NUR_PFLICHT_V1: bei der Einrichtung nur die Pflicht-Angaben (kern.ANGABEN_PFLICHT); TEIL_V1: nur die Angaben der Plaetze des Teils -- und immer eine, ohne die
        es gar keinen Plan gibt (ANGABEN_HART: ein Haus von frueher ohne die Groesse seines Akkus)."""
        if q['kennwert'] == 'pv_wr_kw' and _kern.wr_genau(self._KAT, {k[3:]: w for k, w in self._angabe.items() if k.startswith('pv.')}):   # PV_WR_V1: jede Flaeche kennt die Grenze ihres Wechselrichters
            return False
        if self._teil is not None:
            if self._teil == 'hb.vertrag' and q['platz'] == 'netz' and q['kennwert'].endswith('_ct_kwh'):   # HAUSBILD_V1
                return True
            return (q['platz'] in self._teil_neu and self._angabe_noetig(q)) or q['id'] in self._teil_angaben() or ((q['platz'], q['kennwert']) in _kern.ANGABEN_HART and self._angabe.get('%s.%s' % (q['platz'], q['kennwert']), self._hart_alt) is self._hart_alt)
        if _kern.hausbild() is not None and (q['platz'], q['kennwert']) in _kern.ANGABEN_MEHR and _kern.angabe_heute(q['platz'], q['kennwert'], self._angabe.get('%s.%s' % (q['platz'], q['kennwert']))) is None:   # fuer Fachleute: Konfigurieren, Angaben zum Haus
            return False
        return self._angabe_noetig(q)

    def _angabe_noetig(self, q):
        """NUR_PFLICHT_V1; FELDER_KNAPP_V1: beim Neu konfigurieren dazu jede, die heute einen Wert hat -- die \u00fcbrigen stehen unter Konfigurieren, "Angaben zum Haus"."""
        if self._rekonf is not None and (not FELDER_KNAPP or self._angabe.get('%s.%s' % (q['platz'], q['kennwert'])) is not None):
            return True
        if not NUR_PFLICHT:
            return True
        return _kern.angabe_pflicht(q, self._antw, dict({f['rolle']: f['vorbelegung'] for f in self._E['fragen'] if f.get('rolle')}, **self._wahl))

    def _teil_angaben(self):
        """HEUTE_BLEIBT_V1: die Angaben, die es nur wegen der Antwort dieses Teils gibt, auch an einem Platz von heute (Duschwasser aus dem Puffer: sein Verbrauch)."""
        if self._teil is None or self._sw_teil is not None or (self._hb_teil() is None and self._antw.get(self._teil) in (None, 'nein')):
            return set()
        ids = lambda a: {q['id'] for q in _kern.angaben(self._KAT, a, self._wahl, self._E.get('fehlt') or (), self._z_dach())}
        return ids(self._antw) - ids((self._stand or {}).get('antworten') or {} if self._hb_teil() is not None else dict(self._antw, **{self._teil: 'nein'}))

    def _angaben_lesen(self, ang, user_input, fehler):
        """V13: die Zahlenfelder der Seite -> {schluessel: Zahl | None}; ausserhalb des Katalog-Bereichs Fehler bereich (nie gekappt), zwei Angaben einer Gruppe nur_eines."""
        W, gr = {}, {}
        for q, name in ang:
            w = user_input.get(name)
            k = '%s.%s' % (q['platz'], q['kennwert'])
            if q['wahl'] and isinstance(w, str) and w:   # VORLAUF_V1
                w = next((x for x, _t in self._angabe_wahl(q) if _kern._zahl_text(x) == w), w)
            if w in (None, ''):
                W[k] = None
            elif _kern.angabe_fehler(self._KAT, q['platz'], q['kennwert'], w):
                fehler[name] = 'bereich'
            else:
                W[k] = w
                if q.get('gruppe'):
                    gr[q['gruppe']] = gr.get(q['gruppe'], 0) + 1
        if any(n > 1 for n in gr.values()):
            fehler['base'] = 'nur_eines'
        return W

    def _angabe_wahl(self, q):
        """VORLAUF_V1: die Antworten einer Angabe in Worten -> [(Zahl, Text)]; steht heute eine andere Zahl da, ist sie dabei."""
        L, v = list(q['wahl'][2]), self._angabe.get('%s.%s' % (q['platz'], q['kennwert']))
        satz = 'Wei\u00df ich nicht (die App rechnet mit %s %s)' if self._angenommen.get('%s.%s' % (q['platz'], q['kennwert'])) == v else 'Wie heute: %s %s'   # ANNAHME_MERKEN_V1
        return L + ([(v, satz % (_kern._zahl_text(v), q['einheit']))] if v is not None and v not in [x for x, _t in L] else [])

    def _angaben_leer(self, ang, W, fehler):
        """PLAUSIBEL_V1: eine leere Pflicht-Angabe einmal zeigen; ein zweites Weiter laesst sie leer (nur der feste Preis muss sein).
        -> [Satz]: was ohne sie gilt."""
        saetze = []
        for q, name in ang if PLAUSIBEL else ():
            kq = '%s.%s' % (q['platz'], q['kennwert'])
            t = _kern.angabe_weich(self._antw, q['platz'], q['kennwert'], W.get(kq), dict(self._angabe, **W), self._angabe_heute) if name not in fehler else None   # HAUSBILD_V1: einmal nachfragen
            if t and ('weich', kq, W[kq]) not in self._bestaetigt:
                self._bestaetigt.add(('weich', kq, W[kq]))
                fehler[name] = 'plausibel_weich'
                saetze.append('%s: %s.' % (q['wahl'][0] if q['wahl'] else q['text'], t))
            if name in fehler or W.get(kq) is not None:
                continue
            if (q['platz'], q['kennwert']) in _kern.ANGABEN_HART:   # Zweitpruefer M3: ohne festen Preis plant die Steuerung nicht -- eine Zahl geht immer; AKKU_GROESSE_V1: ohne die Groesse des Akkus auch nicht
                if ('angabe', kq) in self._bestaetigt and _kern.ANGABEN_ANNAHME.get((q['platz'], q['kennwert'])) is not None:   # ANNAHME_V1: ein zweites Weiter heisst "wei\u00df ich nicht"
                    W[kq] = self._angenommen[kq] = _kern.ANGABEN_ANNAHME[(q['platz'], q['kennwert'])]
                    continue
                self._bestaetigt.add(('angabe', kq))
                fehler[name] = 'akku_hart' if q['platz'] == 'hausakku' else 'preis_hart'
            elif q.get('gruppe') and any(W.get('%s.%s' % (q2['platz'], q2['kennwert'])) is not None for q2, _n2 in ang if q2.get('gruppe') == q['gruppe']):
                continue   # von einer Gruppe gilt eine
            elif (q['platz'], q['kennwert']) in _kern.ANGABEN_NACHFRAGEN and (self._rekonf is None or (kq in (self._angabe_heute or {}) and (q['platz'], q['kennwert']) in _kern.ANGABEN_ANNAHME)) and _kern.angabe_pflicht(q, self._antw, self._wahl):   # EINE_RUNDE_V1; beim Neu konfigurieren nur, wenn er die Zahl von heute leert
                an_ = _kern.ANGABEN_ANNAHME.get((q['platz'], q['kennwert']))
                if ('angabe', kq) not in self._bestaetigt:
                    self._bestaetigt.add(('angabe', kq))
                    fehler[name] = 'pflicht_leer'
                    t = _kern.annahme_text(q['platz'], q['kennwert']) or q['folge']
                    saetze.append('%s: leer. %s.' % (q['wahl'][0] if q['wahl'] else q['text'], t[:1].upper() + t[1:]))
                elif an_ is not None:   # VERBRAUCH_VORERST_V1
                    W[kq] = self._angenommen[kq] = an_
        return saetze

    def _angaben_merken(self, W):
        for k, w in W.items():
            if w is None:
                self._angabe.pop(k, None)
                self._angabe_weg.add(k)   # KENNWERT_WEG_V1: leer gelassen
            else:
                self._angabe[k] = w
                self._angabe_weg.discard(k)
                if self._angenommen.get(k) != w:   # ANNAHME_V1: jetzt weiss er es
                    self._angenommen.pop(k, None)

    def _angaben_schema(self, ang, S, fehler=()):
        self._an_pflicht = {name for q, name in ang if _kern.angabe_pflicht(q, self._antw, self._wahl)}   # PFLICHT_ZUERST_V1: die Seite zeigt es am Feld
        self._an_wichtig = {name for q, name in ang if name in self._an_pflicht and ((q['platz'], q['kennwert']) not in _kern.ANGABEN_HART or _kern.ANGABEN_ANNAHME.get((q['platz'], q['kennwert'])) is not None)}   # PFLICHT_EHRLICH_V1: dieselbe Bedingung wie in _angaben_leer
        for q, name in ang:
            v = self._angabe.get('%s.%s' % (q['platz'], q['kennwert']))
            if q['wahl']:   # VORLAUF_V1
                S[vol.Optional(name, description={'suggested_value': _kern._zahl_text(v)}) if v is not None else vol.Optional(name)] = selector.SelectSelector(selector.SelectSelectorConfig(
                    options=[selector.SelectOptionDict(value=_kern._zahl_text(x), label=t) for x, t in self._angabe_wahl(q)], mode=selector.SelectSelectorMode.LIST))
                continue
            S[vol.Optional(name, description={'suggested_value': v}) if v is not None else vol.Optional(name)] = selector.NumberSelector(
                selector.NumberSelectorConfig(mode=selector.NumberSelectorMode.BOX, step='any'))   # ohne min/max: ausserhalb lehnt _angaben_lesen mit Klartext ab
        an = lambda q: self._angenommen.get('%s.%s' % (q['platz'], q['kennwert'])) is not None and not q['wahl']   # noqa: E731 -- ANNAHME_MERKEN_V1
        return ['- **%s**: %s' % (name.rstrip('.'), ('Die Zahl hier ist nur angenommen. Trag bitte deine ein; stimmt sie, lass sie stehen. ' if an(q) else '') + _kern.angabe_hilfe(q, name not in fehler)) for q, name in ang]   # ANGABE_NAME_V1: was ohne sie gilt, steht bei einem Fehler schon oben

    async def _prognose_fragen(self):
        """PROGNOSE_WAHL_V1: gibt es au\u00dfer der Rechnung der App noch eine Solar-Prognose (oder gilt heute eine)? Sonst rechnet die App, ohne Frage."""
        if not _kern.PROGNOSE_WAHL or self._prognose is not None or (self._teil is not None and 'pv' not in self._teil_neu) or 'pv' not in _kern.baum(self._antw)[0] or not _kern.dach_max(self._KAT):
            return False
        KU = _kern.DACH_PROGNOSE[0]
        vor = {f['rolle']: f.get('vorbelegung') for f in self._E['fragen'] if f.get('rolle') in _kern.DACH_PROGNOSE}
        vor.update({o['rolle']: o['entity'] for o in self._E['ohne_frage'] if o['rolle'] in _kern.DACH_PROGNOSE})
        H = self._heute_wahl()
        self._prognose_l = await prognose_lage(self.hass, self._KAT, self._Z, self._G, vor, None if H is None else {k: self._wahl.get(k) for k in _kern.DACH_PROGNOSE}, self._norm_form.get(KU),
                                               {k[3:]: w for k, w in self._angabe.items() if k.startswith('pv.')})
        if len(self._prognose_l['angebot']) > 1:
            return True
        self._prognose_nehmen(self._prognose_l['angebot'][0])
        return False

    def _prognose_nehmen(self, x):
        """PROGNOSE_WAHL_V1: alle Prognose-Rollen aus dieser einen Quelle, nie gemischt; was sie nicht hat, bleibt leer (dann rechnet die App es aus der Kurve)."""
        self._prognose = x
        for k in _kern.DACH_PROGNOSE:
            self._wahl.pop(k, None)
            self._norm_form.pop(k, None)
        self._wahl.update({k: list(w) if isinstance(w, list) else w for k, w in x['rollen'].items() if w})
        if x.get('form'):
            self._norm_form[_kern.DACH_PROGNOSE[0]] = x['form']
        self._z_norm()

    async def async_step_prognose(self, user_input=None) -> ConfigFlowResult:
        """PROGNOSE_WAHL_V1 (22.12.2026): woher die Solar-Prognose kommt -- aus evcc, aus Home Assistant oder von der App selbst."""
        fehler, saetze = {}, []
        if user_input is not None:
            x, fehler, saetze = prognose_weiter(self._KAT, dict(self._Z, **{e: z for e, z in zustaende(self.hass).items() if e == user_input.get(PROGNOSE_ANDERE)}), self._G, self._prognose_l, user_input, self._bestaetigt)
            if not fehler:
                self._prognose_nehmen(x)
                return await self._werte_weiter()
        return self.async_show_form(step_id='prognose', data_schema=mit_eingabe(vol.Schema(prognose_schema(self._prognose_l)), fehler, user_input), errors=fehler,
                                    description_placeholders=prognose_platzhalter(self._prognose_l, saetze))

    async def async_step_dach(self, user_input=None) -> ConfigFlowResult:
        """DACH_FRAGE_V1 (22.12.2026): ohne Solar-Prognose in Home Assistant je Modulflaeche Leistung, Neigung und Richtung -- die App rechnet die Prognose daraus selbst."""
        if self._dach is None:
            kw_ = {k[3:]: w for k, w in self._angabe.items() if k.startswith(('pv.dach', 'pv.wr'))}
            self._dach, self._dach_alt = _kern.dach_lesen(self._KAT, kw_), _kern.dach_zahl(self._KAT, kw_)
            kann_ = app_kann(await _standort_holen(self.hass))
            self._wr = _kern.wr_lesen(self._KAT, kw_) if 'pv_wr' in kann_ and _kern.wr_kann(self._KAT) else None   # PV_WR_V1
            self._dach_mess = dach_mess_wahl(kann_, self._KAT, self._Z, self._G, self._wahl)   # PV_SCHNEE_V1
            self._wr_mess = wr_mess_wahl(kann_, self._KAT, self._Z, self._G, self._V, self._wahl, 'hausakku' in _kern.baum(self._antw)[0], self._norm_form)   # HYBRID_PV_V1
            self._dach_benannt = 'dach_name' in kann_   # DACH_NAME_V1: eine \u00e4ltere App lehnte den ganzen Entwurf ab
        fehler = {}
        if user_input is not None:
            self._dach, self._dach_i, fertig, fehler = dach_weiter(self._KAT, self._dach, self._dach_i, user_input, self._bestaetigt, self._dach_benannt, self._wr, self._Z if self._dach_mess else None, (self._wr_mess or {}).get('sicher') or ())
            if self._wr is not None and not fehler and wr_offen(self._dach, self._wr):   # PV_WR_V1: erst der neue Wechselrichter, dann die naechste Flaeche
                self._wr_nr, self._dach_fertig = wr_offen(self._dach, self._wr), fertig
                return await self.async_step_dach_wr()
            if fertig:
                return await self._dach_ende()
            if not fehler:
                user_input = None
        return self.async_show_form(step_id='dach', data_schema=mit_eingabe(vol.Schema(dach_schema(self._KAT, self._dach, self._dach_i, self._dach_benannt, self._wr, mess=self._dach_mess)), fehler, user_input), errors=fehler,
                                    description_placeholders=dach_platzhalter(self._KAT, self._dach, self._dach_i, any('evcc' in str((x or {}).get('integration')) for x in ((self._G or {}).get('entities') or {}).values()), self._antw.get('zusatzakku') == 'ja_pv', self._wr, self._dach_mess))

    async def async_step_dach_wr(self, user_input=None) -> ConfigFlowResult:
        """PV_WR_V1 (26.12.2026): ein neuer Wechselrichter, gleich nach der Flaeche, die an ihm haengt."""
        fehler, saetze, S_ = {}, [], wr_sensoren(self._Z, self._wahl)
        if user_input is not None:
            W, D, fehler, saetze = wr_weiter(self._KAT, self._wr, self._dach, self._wr_nr, user_input, self._bestaetigt, wr_geraete(self._G, S_), self._wr_mess, self._Z)
            if not fehler:
                self._wr, self._dach = W, D
                return await self._dach_ende() if self._dach_fertig else await self.async_step_dach()
        return self.async_show_form(step_id='dach_wr', data_schema=mit_eingabe(vol.Schema(wr_schema(self._KAT, self._Z, self._wr, self._dach, self._wr_nr, S_, self._angabe.get('pv.pv_wr_kw'), self._wr_mess)), fehler, user_input), errors=fehler,
                                    description_placeholders={'pruefen': '**Bitte pr\u00fcfen:**\n%s\n\n' % '\n'.join(saetze) if saetze else '', 'messwert': wr_hilfe(self._wr_mess)})

    async def _dach_ende(self):
        """DACH_FRAGE_V1: die Flaechen (PV_WR_V1: und ihre Wechselrichter) stehen fest."""
        for k in [k for k in self._angabe if k.startswith(('pv.dach', 'pv.wr'))]:
            del self._angabe[k]
        neu_ = dict(_kern.dach_kennwerte(self._KAT, self._dach, self._dach_alt), **_kern.wr_kennwerte(self._KAT, self._dach, self._wr))
        self._angabe.update({'pv.' + k: w for k, w in neu_.items()})
        self._angabe_weg = {k for k in self._angabe_weg if not k.startswith(('pv.dach', 'pv.wr'))} | {'pv.' + k for k in _kern.pv_reste((self._stand or {}).get('kennwerte', {}).get('pv'), neu_)}   # DACH_NAME_V1: sonst behielte der Standort den alten Namen
        if (self._prognose or {}).get('art') == 'app':   # PROGNOSE_WAHL_V1: ohne eine Flaeche gibt es nichts zu rechnen
            if self._dach:
                self._prognose_tage = (await _prognose_holen(self.hass, {k[3:]: w for k, w in self._angabe.items() if k.startswith('pv.')}))['tage']
            else:
                self._wahl.pop(_kern.DACH_PROGNOSE[0], None)
                self._prognose = next((x for x in (self._prognose_l or {}).get('angebot') or () if x['art'] == 'dash'), self._prognose)   # PROGNOSE_DASH_V1: dann gilt die aus dem Energie-Dashboard
        return await self._werte_weiter()

    def _verbrauch_fragen(self):
        """VERBRAUCH_FRAGE_V1: braucht der Plan die Heizwaerme des Hauses, und ist sie noch nicht gefragt? Ein von Hand eingetragener Waermeverlust geht ihr vor, dann bewegt sie nichts."""
        if not _kern.VERBRAUCH_FRAGE or self._vb_fertig or self._angabe.get('haus.verlust_kw_k') is not None:
            return False
        weg = _kern.plaetze_weg(self._KAT, self._antw, self._wahl, self._fehlt())
        return any((q['platz'], q['kennwert']) == _kern.VERBRAUCH and q['platz'] not in weg and self._angabe_gefragt(q)
                   for q in _kern.angaben(self._KAT, self._antw, self._wahl, self._E.get('fehlt') or (), self._z_dach()))

    async def async_step_verbrauch(self, user_input=None) -> ConfigFlowResult:
        """VERBRAUCH_FRAGE_V1 (22.12.2026): der Jahresverbrauch der Heizung in der Einheit der Rechnung; weiss ihn Home Assistant schon, kommt gleich die Rueckfrage."""
        if self._vb is None:
            lage = _kern.verbrauch_lage(self._antw)
            self._vb = _verbrauch.Seite(self._angabe.get('.'.join(_kern.VERBRAUCH)), self._antw.get(_kern.VERBRAUCH_ID), lage['warmwasser'],
                                        _verbrauch.cop(self._angabe.get('waermepumpe.cop'), self._ziele_voll().get('wp_quelle')), zuerst=lage['einheiten'])
            r = await _verbrauch.vorschlag(self.hass, lage, self._wahl) if self._vb.heute is None and not self._vb.alt else None
            if r is not None:
                self._vb.vorschlagen(r)
                return await self.async_step_verbrauch_stimmt()
        if user_input is not None:
            w = self._vb.eingabe(user_input)
            if w == 'pruefen':
                return await self.async_step_verbrauch_stimmt()
            if w != 'zeigen':
                return await self._verbrauch_merken(w)
        return self.async_show_form(step_id='verbrauch', **self._vb.formular())

    async def async_step_verbrauch_stimmt(self, user_input=None) -> ConfigFlowResult:
        """VERBRAUCH_FRAGE_V1: was die App verstanden hat, in Klartext; 'Aendern' fuehrt zurueck zur Frage."""
        return self.async_show_menu(step_id='verbrauch_stimmt', menu_options=['verbrauch_ja', 'verbrauch'], description_placeholders={'text': self._vb.erg['text']})

    async def async_step_verbrauch_ja(self, user_input=None) -> ConfigFlowResult:
        return await self._verbrauch_merken('fertig')

    async def _verbrauch_merken(self, w):
        k = '.'.join(_kern.VERBRAUCH)
        if w == 'fertig':
            self._angaben_merken({k: self._vb.kwh()})
            self._antw[_kern.VERBRAUCH_ID] = self._vb.text()
        elif w == 'leer':
            self._angaben_merken({k: None})
            self._antw.pop(_kern.VERBRAUCH_ID, None)
        self._vb_fertig = True
        return await self._werte_weiter()

    def _preis_lage(self):
        """BOERSE_V1: Mittel und Spanne der gewaehlten Preis-Reihe, None = nichts zu fragen."""
        if self._antw.get('hb.vertrag') in ('fest', 'zeiten'):   # FEST_V1 (22.12.2026, Zweitpr\u00fcfer): wer auf einen festen Preis wechselt, hat keinen Aufschlag mehr; die Reihe von gestern z\u00e4hlt nicht
            return None
        return _kern.preis_lage(self._Z, self._wahl.get(_kern.PREIS_ROLLE)) if _kern.BOERSE_FRAGE else None

    def _richtung_q(self, k):
        """RICHTUNG_V1: die Quellen der Rolle k in der Wahl, wie sie jetzt steht (leer bei Bezug minus Einspeisung)."""
        return _kern.richtung_quellen(self._wahl.get(k), self._norm_form.get(k)) if (self._KAT['eintraege'].get(k) or {}).get('platz') in {'netz'} | set(_kern.baum(self._antw)[0]) else []

    async def _richtung_fragen(self):
        """RICHTUNG_V1: zaehlen Netz und PV richtig herum? Klar ist es aus dem Verlauf, bei evcc und ohne eigene Erzeugung; sonst True (dann fragt die Seite). Was heute
        gilt, fragt nur, wenn der Verlauf widerspricht."""
        if not _kern.RICHTUNG_FRAGE:
            return False
        Q = {k: self._richtung_q(k) for k in _kern.RICHTUNG}
        neu = [(k, e) for k, q in Q.items() if self._teil is None or self._KAT['eintraege'][k]['platz'] in self._teil_neu for e in q
               if (self._dreh.get((k, e)) or {'grund': 'heute'})['grund'] == 'heute']
        if not neu:
            return False
        P, self._richtung = _kern.baum(self._antw)[0], {}
        akku = bool(P & {'hausakku', 'zusatzakku'})
        V = await richtung_lesen(self.hass, self._Z, Q['netz.w'], Q['pv.w'], akku)
        for x in neu:
            v, alt = V.get(x), self._dreh.get(x)
            l = _kern.richtung_lage(self._Z, x[0], x[1], Q['pv.w'], v, bool(P & {'pv', 'hausakku', 'zusatzakku', 'pv_zusatzakku'}), akku, alt['um'] if alt else None)
            if alt and (l['grund'] == 'evcc' or v not in (True, False) or v == alt['um']):   # was heute gilt, fragt nur, wenn der Verlauf widerspricht
                self._dreh[x] = {'um': alt['um'], 'grund': 'nur_bezug' if v == 'nur_bezug' and not alt['um'] else 'bleibt'}
            elif l['sicher'] and not alt:
                self._dreh[x] = {'um': l['vor'], 'grund': l['grund']}
            else:
                self._richtung[x] = l
        return bool(self._richtung)

    def _richtung_d(self):
        """RICHTUNG_V1: was fuer die Wahl gilt, wie sie jetzt steht -> {rolle: {'q': [entity], 'um': [die davon andersherum zaehlen]}}."""
        D = {k: self._richtung_q(k) for k in _kern.RICHTUNG}
        return {k: {'q': q, 'um': [e for e in q if (self._dreh.get((k, e)) or {}).get('um')]} for k, q in D.items() if q}

    async def async_step_richtung(self, user_input=None) -> ConfigFlowResult:
        """RICHTUNG_V1 (22.12.2026): was Plus heisst -- beim Netzzaehler und bei einer PV, die als Minus dasteht."""
        L = self._richtung
        if user_input is not None and all(user_input.get(richtung_feld(L, x)) for x in L):
            self._dreh.update(richtung_antwort(L, user_input))
            return await self._werte_weiter()
        return self.async_show_form(step_id='richtung', data_schema=mit_eingabe(vol.Schema(richtung_schema(L)), user_input is not None, user_input),
                                    errors={richtung_feld(L, x): 'waehlen' for x in L if not user_input.get(richtung_feld(L, x))} if user_input is not None else {},
                                    description_placeholders={'werte': richtung_saetze(self._Z, L, bool(self._wahl.get('akku.soc')))})

    async def async_step_preis(self, user_input=None) -> ConfigFlowResult:
        """BOERSE_V1 (22.12.2026): ein dynamischer Preis, der nicht von Tibber kommt -- Endpreis oder nur Boerse, und was je kWh dazukommt."""
        eid, lage, fehler, vor = self._wahl[_kern.PREIS_ROLLE], self._preis_lage(), {}, mwst_vor(self.hass)
        if user_input is not None:
            art, zusatz, fehler = preis_weiter(lage, eid, user_input, self._bestaetigt, vor)
            if not fehler:
                self._preis = {'quelle': eid, 'art': art, 'zusatz': zusatz}
                return await self._werte_weiter()
        return self.async_show_form(step_id='preis_app' if lage.get('app') else 'preis', data_schema=mit_eingabe(vol.Schema(preis_schema(lage, self._preis_alt if self._preis_alt.get('quelle') == eid else None, vor)), fehler, user_input), errors=fehler,
                                    description_placeholders=preis_platzhalter(self._Z, eid, lage, user_input, vor))

    async_step_preis_app = async_step_preis   # BOERSE_APP_V1: dieselbe Seite, eigener Text

    # ---------------------------------------------------------------- PREIS_ZEITEN_V1 (23.12.2026): der Strompreis h\u00e4ngt von der Uhrzeit ab
    async def _zeiten_laden(self):
        """Kann die App einen Preis nach Uhrzeit rechnen (und eine Liste in kW lesen)? Eine \u00e4ltere n\u00e4hme den Entwurf nicht an, dann gilt wie bisher der Durchschnitt. Antwortet sie nicht
        (erste Einrichtung), ja."""
        if self._kann is None and (self._am_vertrag() or self._antw.get('hb.vertrag') == 'zeiten' or 'waermepumpe' in _kern.baum(self._antw)[0] or _kern.kessel_da(self._antw)):
            self._kann = app_kann((self._rekonf or {}).get('st') or await _standort_holen(self.hass))
            self._zeiten_ok = _kern.zeiten_da() and 'preis_zeiten' in self._kann

    def _preis_zeiten(self):
        """Was der Entwurf zum Preis nach Uhrzeit tr\u00e4gt -> (Form des festen Preises mit Fenstern oder None, Fenster zur Preisreihe). Was niemand ge\u00e4ndert hat, bleibt wie heute."""
        v, tn = self._antw.get('hb.vertrag'), _kern.zeiten_aus(self._zeiten_alt)
        if v == 'zeiten':
            return self._zeiten or (self._zeiten_alt if tn else None), []
        E = _kern.netzentgelt_lesen(self._antw.get(_kern.NETZENTGELT_ID))
        Z = _kern.netzentgelt_zonen(E)[0] if E else [] if tn else self._zonen_alt
        p = self._angabe.get('.'.join(_kern.PREIS_FEST))
        return (_kern.preis_fest_form(p, Z) if v == 'fest' and Z and p is not None else None), Z if v not in ('fest', None) else []

    def _mit_zeiten(self, wahl):
        """Mit Tag- und Nachtpreis ist der feste Preis keine eigene Angabe mehr."""
        return dict(wahl, **{_kern.PREIS_ROLLE: _kern.preis_fest_eid()}) if self._antw.get('hb.vertrag') == 'zeiten' and (self._zeiten_ok or self._preis_zeiten()[0]) and _kern.preis_fest_eid() else wahl

    async def async_step_zeiten(self, user_input=None) -> ConfigFlowResult:
        """Tag- und Nachtpreis: zwei Preise und wann der Nachtpreis gilt."""
        N, fehler, vor = ZEITEN_FELD, {}, _kern.zeiten_aus(self._zeiten or self._zeiten_alt) or {}
        if user_input is not None:
            e = [_ganz(user_input.get(N['tag'])), _ganz(user_input.get(N['nacht'])), user_input.get(N['fenster']) or '', bool(user_input.get(N['wochenende']))]
            form, F = _kern.zeiten_form(*e)
            if form is not None and ('zeiten', *e) in self._bestaetigt:
                F = {}
            self._bestaetigt.add(('zeiten', *e))
            if not F:
                self._zeiten = form
                self._angabe['.'.join(_kern.PREIS_FEST)] = form['fest_ct']
                self._angenommen.pop('.'.join(_kern.PREIS_FEST), None)
                return await self._werte_weiter()
            fehler = {N[k]: ZEITEN_FEHLER.get(a, a) for k, a in F.items()}
        zahl = selector.NumberSelector(selector.NumberSelectorConfig(mode=selector.NumberSelectorMode.BOX, step='any'))
        feld = lambda k: vol.Optional(N[k], description={'suggested_value': vor[k]}) if vor.get(k) not in (None, '') else vol.Optional(N[k])
        return self.async_show_form(step_id='zeiten', errors=fehler, data_schema=mit_eingabe(vol.Schema({
            feld('tag'): zahl, feld('nacht'): zahl, feld('fenster'): selector.TextSelector(), vol.Optional(N['wochenende'], default=bool(vor.get('wochenende'))): selector.BooleanSelector()}), fehler, user_input))

    async def async_step_netzentgelt(self, user_input=None) -> ConfigFlowResult:
        """Zeitvariables Netzentgelt (Par. 14a EnWG, Modul 3), wie es im Preisblatt des Netzbetreibers steht. Nur unter Konfigurieren."""
        if self._antw.get('hb.vertrag') == 'zeiten':
            return self.async_abort(reason='netzentgelt_zeiten')
        if not self._zeiten_ok:
            return self.async_abort(reason='app_zu_alt')
        if self._antw.get('hb.vertrag') != 'fest' and not (self._wahl.get(_kern.PREIS_ROLLE) or (self._heute_wahl() or {}).get(_kern.PREIS_ROLLE)):
            return self.async_abort(reason='netzentgelt_ohne_preis')
        N, fehler, satz, vor = NETZENTGELT_FELD, {}, [], _kern.netzentgelt_lesen(self._antw.get(_kern.NETZENTGELT_ID))
        vor = dict(vor, **{k: _fenster_schoen(vor[k]) for k in ('fh', 'fn') if vor.get(k)})
        if user_input is not None:
            E = {k: _ganz(user_input.get(N[k])) if k in ('std', 'hoch', 'nied') else user_input.get(N[k]) for k in N}
            E['q'] = sorted(int(x) for x in E.get('q') or () if str(x) in {str(i) for i, _t in _kern.QUARTALE})
            if E['art'] not in [w for w, _t in _kern.NETZENTGELT_ARTEN]:
                fehler[N['art']] = 'waehlen'
            else:
                _Z, H, F = _kern.netzentgelt_zonen(E)
                text = _kern.netzentgelt_schreiben(E)
                if 'satz' in F:
                    satz, fehler['base'] = [F['satz']], 'plausibel'
                elif F:
                    fehler = {N[k]: {'leer': 'netz_leer'}.get(a) or ZEITEN_FEHLER.get(a, a) for k, a in F.items()}
                elif H and ('netzentgelt', text) not in self._bestaetigt:
                    self._bestaetigt.add(('netzentgelt', text))
                    satz, fehler['base'] = H, 'plausibel_weich'
                else:
                    self._antw[_kern.NETZENTGELT_ID] = text
                    self._netz_fertig = True
                    return await self._werte_weiter()
        zahl = selector.NumberSelector(selector.NumberSelectorConfig(mode=selector.NumberSelectorMode.BOX, step='any'))
        wahl = lambda L, **k: selector.SelectSelector(selector.SelectSelectorConfig(options=[selector.SelectOptionDict(value=str(w), label=t) for w, t in L], mode=selector.SelectSelectorMode.LIST, **k))
        feld = lambda k, v: vol.Optional(N[k], description={'suggested_value': v}) if v not in (None, '', []) else vol.Optional(N[k])
        return self.async_show_form(step_id='netzentgelt', errors=fehler, description_placeholders={'pruefen': '\n\n**Bitte pr\u00fcfen:**\n' + '\n'.join('- %s' % x for x in satz) if satz else ''}, data_schema=mit_eingabe(vol.Schema({
            feld('art', vor.get('art')): wahl(_kern.NETZENTGELT_ARTEN), **{feld(k, vor.get(k)): zahl for k in ('std', 'hoch', 'nied')}, **{feld(k, vor.get(k)): selector.TextSelector() for k in ('fh', 'fn')},
            feld('q', [str(x) for x in vor.get('q') or ()]): wahl(_kern.QUARTALE, multiple=True)}), fehler, user_input))

    async def async_step_tarif(self, user_input=None) -> ConfigFlowResult:   # V13: die Angaben am Netz (fester Preis, Einspeisung, Verbrauch), nach den Werten
        ang = self._angaben(_kern.ANGABEN_SEITE)
        fehler, leer = {}, []
        if user_input is not None:
            W = self._angaben_lesen(ang, user_input, fehler)
            leer = self._angaben_leer(ang, W, fehler)
            if not fehler:
                self._angaben_merken(W)
                self._tarif = True
                return await self._werte_weiter()   # GRIFFE_EINRICHTUNG_V1: nach den Angaben die Griffe (sonst wie vorher der Abschluss)
        S = {}
        pr = (['**Bitte pr\u00fcfen:**'] + ['- %s' % x for x in leer] + [''] if leer else []) + self._preis_woher() + self._angaben_schema(ang, S, fehler)
        return self.async_show_form(step_id='tarif', data_schema=mit_eingabe(vol.Schema(S), fehler, user_input), errors=fehler, description_placeholders={'angaben': '\n'.join(pr)})

    def _preis_woher(self):
        """PREIS_WOHER_V1 (22.12.2026, Nutzer: bei Tibber unklar, ob noch ein Preis einzutragen ist) -> [Zeile] \u00fcber den Feldern: wer den dynamischen Preis liefert."""
        eid = self._wahl.get(_kern.PREIS_ROLLE)
        if not eid or _kern.PREIS_ROLLE in _kern.stellweg_aus(self._KAT, self._antw):
            return []
        t = 'aus dem B\u00f6rsenpreis und dem Aufschlag, den du eben eingetragen hast' if self._preis is not None and self._preis_satz() != _kern.PREIS_LUECKE else None
        if t is None and self._preis is None:
            aus = re.match(r'Strompreise aus (.+)', str(((self._Z.get(eid) or {}).get('attributes') or {}).get('friendly_name') or '')) if eid == _preis_aktion.EIGEN else None   # der eigene Spiegel: genannt wird, wer liefert
            t = 'von %s' % aus.group(1) if aus else 'von Tibber' if ((self._G or {}).get('entities') or {}).get(eid, {}).get('integration') == 'tibber' or 'tibber' in eid else 'von \u201e%s\u201c' % _anzeige(self._Z, eid)
        return ['Deinen Strompreis holt die App %s. Einen Preis musst du hier **nicht** eintragen.' % t, ''] if t else []

    def _rollen_info(self, rollen):
        """-> [(rolle, feldname, vorbelegung, angebot[entity], liste, grund)] fuer die Felder einer Seite."""
        K = self._KAT['eintraege']
        F = {f['rolle']: f for f in self._E['fragen'] if f.get('rolle')}
        O = {o['rolle'] for o in self._E['ohne_frage']}   # REKONF_V1: eine sicher erkannte Rolle steht nur durch den Einsprung als Feld da
        L, gesehen = [], set()
        feld_ = {kk for _g3, rr, _s3 in (self._seiten_voll if self._teil is not None else self._seiten) for kk in rr}
        teil_ = {v: K[kk].get('platz') for kk, v in self._wahl.items() if kk in K and kk in feld_ and isinstance(v, str) and v} if self._rekonf is None else {}   # LISTE_DOPPELT_V1
        belegt = doppelt_gegen(self._wahl, set(rollen), feld_) | {self._wahl[x] for x in rollen if isinstance(self._wahl.get(x), str)}   # VORSCHLAG_FREI_V1
        for k in rollen:
            e = K[k]
            liste = bool(e.get('liste'))
            if k in F:
                vb, grund, ang = F[k]['vorbelegung'], F[k]['grund'], [c['entity'] for c in F[k]['angebot']]
            elif k in O:   # REKONF_V1: sicher erkannt -- das Angebot des Vorschlags, kein Grund
                vb, grund, ang = ([] if liste else None), '', [c['entity'] for c in (self._V.get(k) or [])[:_kern.ANGEBOT]]
            else:   # Pflicht ohne Kandidat an einem Platz mit Ja
                vb, grund, ang = ([] if liste else None), 'kein Kandidat gefunden', [c['entity'] for c in (self._V.get(k) or [])[:_kern.ANGEBOT]]
            if k in self._gebraucht or k in self._empfohlen:   # STELLER_BRAUCHT_V1, LADEKABEL_V1: warum die Seite nach einem freiwilligen Wert fragt
                grund = ', '.join(x for x in ('Stellweg: gebraucht' if k in self._gebraucht else _kern.WERTE_GRUND.get(k, 'Laden zaehlt'), grund) if x)
            for x in _rekonf.liste((self._heute_wahl() or {}).get(k)):   # TEIL_STAND_V1: warum der heutige Wert keinen Messwert zeigt
                if self._unbekannt(x):
                    grund = ', '.join(y for y in ('Bisher: ' + x, grund) if y)
            if k in self._wahl:
                vb = self._wahl[k]
            elif k == 'pv.ac_w' and self._ac_laeuft():   # AKKU_RICHTUNG_V1: heute steht er nicht da -- angeboten, nicht vorgewaehlt
                vb = []
                grund = ', '.join(x for x in ('Ausgang: heute ohne' if 'hausakku' in _kern.baum(self._antw)[0] else '', grund) if x)
            elif vb and self._heute_leer(k):   # FELD_LEER_V1: geleert bleibt geleert, auch wenn man alles noch einmal durchgeht -- angeboten, nicht vorgewaehlt
                vb, grund = ([] if liste else None), ', '.join(x for x in ('Wert: heute ohne', grund) if x)
            elif isinstance(vb, str) and ((vb in belegt and not preis_paar(k, vb, self._wahl)) or vb in self._griff_belegt(k)):   # VORSCHLAG_FREI_V1: traegt schon eine andere Rolle -- die Seite naehme ihn nicht an
                vb = None
            elif isinstance(vb, list):
                vb = [x for x in vb if teil_.get(x) in (None, e.get('platz'))]
            if self._griff_belegt(k):   # ZWEI_SCHREIBER_V1: was die Seite nicht annimmt, steht auch nicht in der Liste
                ang = [x for x in ang if x not in self._griff_belegt(k)]
            if _kern.NORM_WAHL and k in _kern.NORM_SUMME and not liste:   # NORM_WAHL_V1: mehrere Wechselrichter waehlbar; die Summe zeigt ihre Quellen
                liste = True
                f_ = self._norm_form.get(k) or {}
                vb = list(f_['summe']) if isinstance(vb, str) and '.es_norm_' in vb and isinstance(f_.get('summe'), list) else ([vb] if isinstance(vb, str) and vb else (list(vb) if isinstance(vb, list) else []))
            name = _kern.anzeige(self._KAT, k) + (PFLICHT if _pflicht_sichtbar(e) else '')   # KURZ_V1: anzeige nimmt den kurzen Feldnamen (frage); V9; REKONF_V1; PFLICHT_LIVE_V1: jede Pflicht sichtbar, nicht nur ohne Kandidat
            if name in gesehen:
                name = '%s [%s]' % (name, k)
            gesehen.add(name)
            if _kern.NORM_WAHL and k in _kern.NORM_SUMME:
                self.summe = self.summe | {name}
            if _pflicht_sichtbar(e) and (liste or k in HELFER_ROLLEN):   # PFLICHT_EHRLICH_V1: dieselbe Bedingung wie in _plausibel
                self._wichtig = self._wichtig | {name}
            L.append((k, name, vb, ang, liste, grund))
        return L

    def _helfer_art(self, k, wahl):
        """HELFER_DIREKT_V1 (22.12.2026, Klickprobe Haus 4), rein: bleibt die Pflicht k leer -- womit bildet die n\u00e4chste Seite sie? -> 'tag' | 'tag_wh' | 'netz' | 'akku' | None"""
        hat = lambda a_: bool(helfer_quellen(self._Z, wahl, a_, self._G))
        if not HELFER_FRAGE or {'pv.heute_kwh': 'tag', 'netz.w': 'netz'}.get(k, 'akku') in self._helfer_gefragt:
            return None
        if k == 'pv.heute_kwh':
            return 'tag_wh' if hat('tag_wh') else 'tag' if hat('tag') else None
        if k == 'netz.w':
            return 'netz' if hat('bezug') and hat('einsp') else None
        if k in ('akku.lade_w', 'akku.entlade_w'):
            return 'akku' if not wahl.get('akku.lade_w') and not wahl.get('akku.entlade_w') and _kern.akku_evcc(self._KAT, self._Z, wahl) is None and hat('akku') else None
        return None

    def _doppelt_wo(self, k, x, wahl, hier):
        """DOPPELT_WO_V1 (25.12.2026, zweiter Standort: "wo ist das schon gewaehlt?"): die Rolle, die den Wert x schon traegt -> (Rolle, wo) mit wo 'hier', 'davor', 'danach' oder None."""
        ort = {kk: 'davor' if i < self._i else 'danach' for i, (_g, R, _n) in enumerate(self._seiten) if i != self._i for kk in R}
        ort.update({kk: 'hier' for kk in hier})
        T = [kk for kk, v in wahl.items() if kk != k and kk in ort and x in (_kern.richtung_quellen(v, self._norm_form.get(kk)) if isinstance(v, str) else v or ())]
        T.sort(key=lambda kk: (k in PREIS_PAAR and kk in PREIS_PAAR, ort[kk] != 'hier'))
        return (T[0], ort[T[0]]) if T else (None, None)

    def _doppelt_sagen(self, k, name, el, wahl, hier, fehler, dop):
        """DOPPELT_WO_V1: nennt das andere Feld. Steht es auf einer anderen Seite und darf es leer sein (oder kommt es erst noch), nimmt ein zweites Weiter den Wert dort heraus und
        hierher. dop sammelt (Satz, None) oder (None, (Rolle, Wert)); traegt fehler nur, was offen bleibt."""
        for x in el:
            kk, wo = self._doppelt_wo(k, x, wahl, hier)
            if kk is None:
                continue
            geht = wo == 'danach' or wo == 'davor' and not _pflicht_sichtbar(self._KAT['eintraege'][kk])
            if geht and ('hierher', k, kk, x) in self._bestaetigt:
                dop.append((None, (kk, x)))
                continue
            satz = '%s: \u201e%s\u201c ist schon bei \u201e%s\u201c gew\u00e4hlt, %s. Jede Messung passt nur zu einem Wert.' % (
                _kern.anzeige(self._KAT, k), _anzeige(self._Z, x), _kern.anzeige(self._KAT, kk), {'hier': 'auf dieser Seite', 'davor': 'auf einer Seite davor', 'danach': 'auf einer Seite, die noch kommt'}[wo])
            if geht:
                self._bestaetigt.add(('hierher', k, kk, x))
                satz += ' Geh\u00f6rt sie hierher, dr\u00fccke noch einmal auf den Knopf unten. Dann nimmt die Einrichtung sie dort heraus.'
            fehler[name] = 'plausibel_weich' if geht and fehler.get(name) != 'doppelt' else 'doppelt'
            dop.append((satz, None))
            return
        if name not in fehler and not any(q for _t, q in dop):   # niemand gefunden: dann bleibt es bei der allgemeinen Meldung
            fehler[name] = 'doppelt'

    def _wert_weg(self, k, x):
        """DOPPELT_WO_V1: den Wert x aus der Rolle k nehmen, auch aus einer Summe."""
        f, w = self._norm_form.get(k) or {}, self._wahl.get(k)
        L = [y for y in (f['summe'] if isinstance(w, str) and '.es_norm_' in w and isinstance(f.get('summe'), list) else _rekonf.liste(w)) if y != x]
        self._wahl[k] = L if self._KAT['eintraege'][k].get('liste') else (L[0] if L else None)
        if _kern.NORM_WAHL and k in _kern.NORM_SUMME and not self._KAT['eintraege'][k].get('liste'):
            self._wahl[k] = L
            self._summe_setzen(k)
        elif not L:
            self._norm_form.pop(k, None)

    def _heute_leer(self, k):
        """FELD_LEER_V1 (26.12.2026, Nutzer: "ich kann nicht das Feld leer bekommen"): diesen freiwilligen Wert hat der Mensch geleert. Was nur noch nie gefunden wurde, zaehlt nicht dazu."""
        return k in self._leer_gewollt and not _pflicht_sichtbar(self._KAT['eintraege'][k]) and k not in self._gebraucht

    def _leer_still(self, k):
        """FELD_LEER_V1: auch ein sicher erkannter Wert kommt nicht still zurueck, wenn der Mensch ihn geleert hat; die Solar-Prognose hat ihre eigene Seite."""
        return k not in _kern.DACH_PROGNOSE and self._heute_leer(k)

    def _leer_merken(self, S):
        """FELD_LEER_V1: der Entwurf S nennt, was der Mensch geleert hat (Antwort leer.rollen), solange es seinen Teil gibt."""
        if not isinstance(S.get('antworten'), dict):
            return S
        da = {d.get('platz') for d in S.get('dinge') or [] if isinstance(d, dict)} | {p for p, e in (self._KAT.get('plaetze') or {}).items() if e.get('art') == 'umgebung'}
        L = sorted(k for k in self._leer_gewollt if not self._wahl.get(k) and self._KAT['eintraege'][k].get('platz') in da)
        A = {k: w for k, w in S['antworten'].items() if k != _rekonf.LEER_ROLLEN}
        return dict(S, antworten=dict(A, **({_rekonf.LEER_ROLLEN: ','.join(L)} if L else {})))

    def _ac_laeuft(self):
        """AKKU_RICHTUNG_V1: Neu konfigurieren an einem Haus, das heute schon PV und Hausakku hat -- womit die App den Verbrauch rechnet, steht dort fest."""
        return self._rekonf is not None and {'pv', 'hausakku'} <= set((self._stand or {}).get('plaetze') or ())

    def _ac_weg(self, wahl=None):
        """AKKU_RICHTUNG_V1: fallen die Ausgaenge der Wechselrichter (pv.ac_w), die niemand gewaehlt hat, weg, sobald PV-Leistung, Laden und Entladen da sind? Ja, wenn der
        Hausakku an einem anderen Geraet haengt: dann steckt er nicht darin, und der Verbrauch des Hauses stimmt nur aus Netz, PV und Akku. Nein, wenn die PV-Leistung selbst so ein
        Ausgang mit Akku ist: der Akku zaehlte sonst doppelt."""
        w = self._wahl if wahl is None else wahl
        if not w.get('pv.ac_w') or self._ac_laeuft() or (self._rekonf is None and 'pv.ac_w' not in self._still):
            return False
        soc = _am_geraet(self._G, w.get('akku.soc'))
        ac = {_am_geraet(self._G, x) for x in w.get('pv.ac_w') or ()}
        if soc is None or soc in ac or not ac or str(w.get('akku.soc')).startswith('sensor.evcc_'):
            return False
        return not _kern.ausgang_mit_akku(self._V, self._G, w.get('akku.soc')) & set(_kern.richtung_quellen(w.get('pv.w'), self._norm_form.get('pv.w')))

    def _ac_zweifel(self):
        """AKKU_RICHTUNG_V1: ist die PV-Leistung vielleicht doch der Ausgang eines Hybrids? An MQTT und Modbus sagt niemand, ob der Akku daran haengt -- dann steht es in der Frage."""
        return bool(_kern.ausgang_mit_akku(self._V) & set(_kern.richtung_quellen(self._wahl.get('pv.w'), self._norm_form.get('pv.w'))))

    def _akku_doppelt(self, w):
        return _kern.akku_doppelt(self._KAT, self._Z, self._V, self._G, w, self._norm_form.get('pv.w'))

    def _im_ausgang(self, wahl=None):
        """AKKU_DOPPELT_V1: die PV-Leistung, in der Laden und Entladen des Hausakkus schon stecken (Ausgang des Hybrids), sonst None."""
        w = self._wahl if wahl is None else wahl
        return _kern.akku_im_ausgang(self._Z, self._V, self._G, w, self._norm_form.get('pv.w')) if w.get('akku.soc') else None

    def _akku_steckt(self, F):
        """AKKU_DOPPELT_V1 (23.12.2026, Gesamtpruefung: zweimal Weiter, und der Akku zaehlte doppelt): Neu konfigurieren an einem Haus, dessen PV-Leistung den Akku schon traegt und das
        heute weder Laden noch Entladen eigens hat -> diese Rollen. Sie werden dort so wenig vorgeschlagen wie bei der ersten Einrichtung."""
        H = self._heute_wahl()
        if H is None or any(H.get(k) for k in _kern.AKKU_HALB):
            return ()
        w = {k: self._wahl.get(k) or (F.get(k) or {}).get('vorbelegung') for k in ('akku.soc', 'pv.w')}
        return tuple(_kern.AKKU_HALB) if self._im_ausgang(w) else ()

    def _halb_still(self, w):
        """AKKU_DOPPELT_V1: die PV-Leistung traegt den Akku schon, und Laden und Entladen hat die Einrichtung ohne Frage dazugenommen -> die Wahl ohne sie, sonst None (dann fragt sie)."""
        H = [k for k in _kern.AKKU_HALB if w.get(k)]
        ohne = {k: v for k, v in w.items() if k not in _kern.AKKU_HALB}
        return ohne if self._rekonf is None and H and set(H) <= set(self._still) and self._akku_doppelt(w) and not self._akku_doppelt(ohne) else None

    def _akku_fehlt(self, wahl=None):
        w = self._wahl if wahl is None else wahl
        if self._im_ausgang(w):
            return False
        return _kern.akku_leistung_fehlt(self._KAT, self._Z, _kern.baum(self._antw)[0], {k: x for k, x in w.items() if k != 'pv.ac_w'} if self._ac_weg(w) else w)

    def _akku_frei(self):
        """AKKU_KOSTEN_V1 (23.12.2026, Messung an 76 fremden Haeusern): den Verbrauch des Hauses rechnet die App ueber den Ausgang des Wechselrichters, der Akku steckt darin. Laden und
        Entladen fehlen ihr dann trotzdem -- fuer den Vergleich der Tageskosten (basis/nutzen.py) und den Weg des Stroms im Bild. Freiwillig, darum nur, wo das Haus neu dazukommt.
        Nie, wenn die PV-Leistung selbst so ein Ausgang ist: der Akku zaehlte sonst doppelt."""
        w = self._wahl
        pv = set(_kern.richtung_quellen(w.get('pv.w'), self._norm_form.get('pv.w')))
        if pv & (set(w.get('pv.ac_w') or ()) | _kern.ausgang_mit_akku(self._V, self._G, w.get('akku.soc'))):
            return False
        return bool(w.get('pv.ac_w')) and not w.get('akku.lade_w') and not w.get('akku.entlade_w') and not self._ac_laeuft() and not self._akku_fehlt() and _kern.akku_leistung_fehlt(
            self._KAT, self._Z, _kern.baum(self._antw)[0], {k: x for k, x in w.items() if k != 'pv.ac_w'})

    def _akku_ein_wert(self, info, ui):
        """AKKU_RICHTUNG_V1: der Mensch nimmt fuer Laden oder Entladen (oder fuer beide) einen Wert, der beides zeigt -> entity, sonst None. Sein Name sagt nicht, dass er nur eine
        Richtung zeigt, oder er steht gerade im Minus. Was heute schon so eingerichtet ist, bleibt ohne Frage."""
        if not HELFER_FRAGE or not _kern.NORM_WAHL or 'akku' in self._helfer_gefragt:
            return None
        N = [(k, ui.get(n)) for k, n, *_r in info if k in _kern.AKKU_HALB and isinstance(ui.get(n), str) and ui.get(n) and '.es_norm_' not in ui.get(n)]
        x = N[0][1] if N else None
        if x not in self._Z or len({w for _k, w in N}) != 1 or not _kern.akku_halb(self._KAT, x, 'laden') or ((self._Z[x] or {}).get('attributes') or {}).get('unit_of_measurement') not in ('W', 'kW'):
            return None
        if len(N) == 1 and ((self._heute_wahl() or {}).get(N[0][0]) == x or (_akku_teil(self._Z, x, True) and not _im_minus(self._Z, x))):
            return None
        return x

    def _feld_zeile(self, k, wert, fehler, grund, vorschlag, gibt=False):
        """HILFE_KURZ_V1 (22.12.2026, Klickprobe am Handy): der Text hinter dem Feldnamen. Leer oder mit Fehler: die ganze Hilfe und warum gefragt wird. Steht schon
        ein Wert da: welcher (das Feld selbst zeigt in Home Assistant nur die Kennung, bei einer Mehrfachwahl den Namen), was hierher gehoert und ein Beispiel."""
        da = [x for x in (wert if isinstance(wert, list) else [wert]) if isinstance(x, str) and x in self._Z]
        kurz = bool(da) and not fehler
        teile = []
        if kurz and not isinstance(wert, list):
            teile.append('%s ist \u201e%s\u201c.' % ('Vorgew\u00e4hlt' if vorschlag else 'Gew\u00e4hlt', _wert_satz(self._Z, da[0])))
        t_ = (_kern.hilfe_kurz if kurz else _kern.hilfe_wahl)(self._KAT, k)
        if k == 'netz.w' and not all(helfer_quellen(self._Z, self._wahl, x) for x in ('bezug', 'einsp')):   # NETZ_PAAR_SATZ_V1: der Satz zu zwei getrennten Werten nur, wo es solche gibt
            t_ = t_.replace(_kern.NORM_HINWEIS[k], '').strip()
        teile.append(t_)
        h = _kern.hinweis_feld(grund, kurz)
        d = None if da or fehler else HELFER_DANACH.get(self._helfer_art(k, self._wahl))   # HELFER_DIREKT_V1
        teile.append(d or ('Hinweis: %s.' % h if h else ''))
        if gibt and not wert and not fehler:   # beim Fehler steht es schon oben
            teile.append('Hast du das nicht, w\u00e4hle \u201eGibt es bei mir nicht\u201c.')
        s = ' '.join(x for x in teile if x)
        return ': ' + s if s else ''

    async def _werte(self, gid, user_input):
        _g, rollen, sicher = self._seiten[self._i]
        info = self._rollen_info(rollen)
        angz = self._angaben(gid)   # V13: die Angaben dieses Platzes (haengen nur am Baum)
        fehler = {}
        roh_ = user_input   # EINGABE_BLEIBT_V1: mit der Wahl "Gibt es bei mir nicht"
        if user_input is not None:
            gn_ = {k for k, name, *_r in info if user_input.get(name) == GIBT_ES_NICHT}   # PFLICHT_WAHL_V1: ausdruecklich nicht vorhanden = leer, aber gewaehlt
            user_input = {n_: (None if v_ == GIBT_ES_NICHT else v_) for n_, v_ in user_input.items()}
            gew = {a['entity'] for a in self._verbr}   # V10: die Geraete stehen fest, sobald die Geraete-Seite durch ist
            hier_ = {k for k, *_r in info}
            K_ = self._KAT['eintraege']
            feld_ = {kk for _g3, rr, _s3 in (self._seiten_voll if self._teil is not None else self._seiten) for kk in rr}   # TEIL_V1 (Zweitpruefer M2): die Rollen des Standorts bleiben Felder -- doppelt statt still frei   # ZWEIT_V1: nur Rollen mit einem Feld -- eine still zugeordnete laesst sich nirgends loesen
            sonst_ = doppelt_gegen(self._wahl, hier_, feld_)   # DOPPELT_V1: die Einzel-Wahl der anderen Seiten
            heute_ = {} if self._rekonf is None else self._heute_wahl()   # beim Aendern zaehlt nur, was hier neu gewaehlt ist; None: niemand weiss, was heute gilt
            allein_, summe_ = {}, {}   # LISTE_DOPPELT_V1 (23.12.2026): Entity -> Teil des Hauses. Derselbe Wert allein fuer einen Teil und in der Summe eines anderen: die Summe fiele am Ende still weg
            for kk, v in self._wahl.items():
                if kk in K_ and kk in feld_ and kk not in hier_:
                    (allein_ if isinstance(v, str) else summe_).update({x: K_[kk].get('platz') for x in ([v] if isinstance(v, str) else v or ())})
            pv_ = self._summen_teile(feld_, hier_)   # ZWEI_SUMMEN_V1
            heut_ = lambda k, x: x in _rekonf.liste(heute_.get(k)) or k in self._heute_ent.get(x, ())   # auch hinter einer Summe
            ein_ = self._akku_ein_wert(info, user_input)   # AKKU_RICHTUNG_V1: ein Wert fuer Laden und Entladen -- die naechste Seite fragt, was Plus heisst
            n2_ = [name for k, name, *_r in info if ein_ and k in _kern.AKKU_HALB and user_input.get(name) == ein_]
            for n_ in n2_[1:]:
                user_input[n_] = None
            W_ = dict({kk: v for kk, v in self._wahl.items() if kk in feld_ and kk not in hier_}, **{k: user_input.get(name) for k, name, *_r in info})   # PREIS_PAAR_V1
            dop_ = []   # DOPPELT_WO_V1
            for k, name, _vb, _ang, liste, _g2 in info:
                w = user_input.get(name)
                el = (w if isinstance(w, list) else [w]) if w not in (None, '', []) else []
                if any(not isinstance(x, str) or not _EID.match(x) or x not in self._Z for x in el):
                    fehler[name] = 'unbekannt'
                elif any(x in gew for x in el):
                    fehler[name] = 'schon_geraet'   # V10 (Fund Nacht 9 Nr. 6)
                elif set(el) & set(self._griff_belegt(k)):   # ZWEI_SCHREIBER_V1
                    fehler[name] = 'griff_fremd'
                elif not liste and any(x in sonst_ and not preis_paar(k, x, W_) for x in el):
                    self._doppelt_sagen(k, name, el, W_, hier_, fehler, dop_)   # 19.12.2026, Fund zweiter Standort: eine Entity traegt hoechstens eine Einzel-Rolle (Listen duerfen sie mittragen: ein Wechselrichter allein ist Summe und Glied)
                elif heute_ is not None and any(D_.get(x) not in (None, K_[k].get('platz')) and not heut_(k, x) for x in el for D_ in ((allein_, summe_, pv_) if liste else (summe_,))):   # ZWEI_SUMMEN_V1: auch in den Summen zweier Teile
                    self._doppelt_sagen(k, name, el, W_, hier_, fehler, dop_)
                if not liste:
                    sonst_.update(el)
                (summe_ if liste else allein_).update({x: K_[k].get('platz') for x in el})
            if PLAUSIBEL:   # PLAUSIBEL_V1: jeder Eintrag geprueft, bevor es weitergeht
                self._befund = self._plausibel(info, user_input, fehler, gn_, ein_)
            self._befund = [t_ for t_, _x in dop_ if t_] + (self._befund or [])
            self._befund = [mit_name(self._Z, x, _kern.griff_doppelt(x, p_))
                            for k, name, *_r in info if fehler.get(name) == 'griff_fremd' for x, p_ in self._griff_belegt(k).items() if x in _rekonf.liste(user_input.get(name))] + (self._befund or [])
            W = self._angaben_lesen(angz, user_input, fehler)   # V13
            weg_ = _kern.platz_ohne(self._KAT, {k: user_input.get(name) for k, name, *_r in info}, gn_)   # AKKU_GROESSE_V1: faellt der Akku weg (kein Ladezustand), fragt niemand mehr seine Groesse
            self._befund = (self._befund or []) + self._angaben_leer([x for x in angz if x[0]['platz'] not in weg_], W, fehler)   # HEIZSTAB_PUFFER_V1: auch auf den Werte-Seiten (Leistung des Heizstabs)
            if not fehler and gid == _kern.STEUERUNG and STELLER_FELD:   # STELLER_FELD_V1: geht jeder gewaehlte Steller mit dieser Wahl noch?
                w2 = dict(self._wahl)
                for k, name, _vb, _ang, liste, _g2 in info:
                    w = user_input.get(name)
                    w2[k] = [x for x in (w or []) if x] if liste else (w or None)
                w2 = {k: v for k, v in w2.items() if v not in (None, [])}
                try:
                    raus = await self.hass.async_add_executor_job(rechne_steller, self._Z, self._KAT, dict(self._E['antworten']), self._ziele_voll(), w2, self._G)
                except Exception as x:   # noqa: BLE001
                    return self.async_abort(reason='rechenfehler', description_placeholders={'fehler': '%s: %s' % (type(x).__name__, _kern._maske(x)[:200])})
                if raus:   # die Stellglieder der Stellwege, die nur evcc stellt (an ihnen haengt, ob evcc erkannt ist: kern.evcc_erkannt), sonst die Seite
                    ev = set(_kern.evcc_wege(self._KAT)) if 'evcc' in raus.values() else set()
                    KE = self._KAT['eintraege']
                    fehler.update({name: 'steller' for k, name, _vb, _ang, _l, _g2 in info if KE[k].get('adapter') in ev and set(KE[k].get('domain') or []) - set(_kern.LESEN)}
                                  or {'base': 'steller'})
            if not fehler:
                for _t, (kk, x) in dop_:   # DOPPELT_WO_V1: der Mensch hat bestaetigt, dass der Wert hierher gehoert
                    self._wert_weg(kk, x)
                for kk in still_frei(self._wahl, hier_, feld_, {user_input.get(name) for k, name, _vb, _ang, liste, _g2 in info if not liste}):
                    if preis_paar(kk, self._wahl[kk], W_):
                        continue
                    del self._wahl[kk]   # ZWEIT_V1: die Wahl des Menschen schlaegt eine stille Zuordnung derselben Entity
                self._angaben_merken(W)
                for k, name, _vb, _ang, liste, _g2 in info:
                    w = user_input.get(name)
                    self._wahl[k] = [x for x in (w or []) if x] if liste else (w or None)
                    if _kern.NORM_WAHL and k in _kern.NORM_SUMME and not self._KAT['eintraege'][k].get('liste'):
                        self._summe_setzen(k)   # NORM_WAHL_V1
                    if self._wahl.get(k):   # FELD_LEER_V1
                        self._leer_gewollt.discard(k)
                    elif _vb and not (ein_ and k in _kern.AKKU_HALB) and not _pflicht_sichtbar(K_[k]):
                        self._leer_gewollt.add(k)
                    if k in gn_:
                        self._gibt_nicht.add(k)
                    else:
                        self._gibt_nicht.discard(k)
                ohne = self._halb_still(self._wahl)
                if ohne is not None:   # AKKU_DOPPELT_V1
                    self._wahl = ohne
                self._i += 1
                if HELFER_FRAGE:   # HELFER_FRAGE_V1: fehlt hier ein Wert, den ein Helfer bilden kann, erst fragen
                    H = {}
                    if 'pv.heute_kwh' in hier_ and not self._wahl.get('pv.heute_kwh') and 'tag' not in self._helfer_gefragt:
                        H['tag_wh'] = helfer_quellen(self._Z, self._wahl, 'tag_wh', self._G)   # HELFER_V2: ein Tageszaehler in Wh ist der direkte Weg (nur umrechnen)
                        if not H['tag_wh']:
                            H['tag'] = helfer_quellen(self._Z, self._wahl, 'tag', self._G)
                    if 'netz.w' in hier_ and not self._wahl.get('netz.w') and 'netz' not in self._helfer_gefragt:
                        b_, e_ = helfer_quellen(self._Z, self._wahl, 'bezug'), helfer_quellen(self._Z, self._wahl, 'einsp')
                        if b_ and e_:
                            H['netz'] = (b_, e_)
                    elif 'netz.w' in hier_ and _kern.NORM_WAHL and 'netz' not in self._helfer_gefragt and self._wahl.get('netz.w') != self._netz_heute and netz_paar(self._Z, self._wahl.get('netz.w')):   # NUR_BEZUG_V1: was heute so eingerichtet ist, bleibt ohne Frage
                        H['netz'] = tuple([x] for x in netz_paar(self._Z, self._wahl['netz.w'])[:2])
                    self._akku_ein, self._akku_zwei = ein_, len(n2_) > 1
                    if ein_:
                        H['akku'] = [ein_]
                    elif {'akku.lade_w', 'akku.soc'} & hier_ and self._wahl.get('akku.soc') and 'akku' not in self._helfer_gefragt and (self._akku_fehlt() or self._akku_frei()):   # AKKU_KOSTEN_V1; AKKU_RICHTUNG_V1: auch, wenn die Einrichtung die Felder gar nicht zeigt
                        H['akku'] = helfer_quellen(self._Z, self._wahl, 'akku', self._G)
                        if not self._akku_fehlt() and not any(_akku_wert(self._Z, self._G, x, self._wahl.get('akku.soc')) == 'ja' for x in H['akku']):   # nur fuer den Vergleich: dann muss einer der Werte den Akku nennen
                            H['akku'] = []
                    H['gesamt'] = self._gesamt_offen(hier_)   # GESAMT_TAG_V1
                    self._helfer = {a_: L_ for a_, L_ in H.items() if L_}
                    if self._helfer:
                        return await self.async_step_helfer()
                return await self._werte_weiter()
        if user_input is None:
            self._befund = []
        S, gibt = {}, set()
        lb_ = functools.lru_cache(maxsize=None)(lambda x: _wahl_label(self._Z, x))   # jede Entity steht in vielen Listen dieser Seite
        alle_ = sorted((x for x in self._Z if '.es_norm_' not in x), key=lambda x: (lb_(x).lower(), x)) if info else []   # LISTE_EINMAL_V1: einmal je Seite sortiert, nicht einmal je Feld
        for k, name, vb, ang, liste, _g2 in info:
            opt = [selector.SelectOptionDict(value=x, label=lb_(x)) for x in ang]   # PFLICHT_LIVE_V1: mit dem Wert jetzt
            for x in (vb if isinstance(vb, list) else [vb]):
                if x and x not in ang:
                    opt.append(selector.SelectOptionDict(value=x, label=lb_(x)))
            if PLAUSIBEL and not liste and k not in HELFER_ROLLEN and _pflicht_sichtbar(self._KAT['eintraege'][k]):   # PFLICHT_WAHL_V1; gleich nach den Vorschlaegen -- hinter Hunderten Entities faende sie niemand
                opt.append(selector.SelectOptionDict(value=GIBT_ES_NICHT, label='Gibt es bei mir nicht'))
                gibt.add(name)
                if k in self._gibt_nicht and (not vb or not self._wahl.get(k)):   # FEHLT_HIER_V1: was der Mensch gesagt hat, geht vor dem Vorschlag
                    vb = GIBT_ES_NICHT
            dom_ = set(self._KAT['eintraege'][k].get('domain') or [])   # ALLE_WAHL_V1 (19.12.2026, Fund zweiter Standort): nach den Vorschlaegen jede Entity der Domain -- Tippen findet alles, nicht nur den Filter
            da_ = {o['value'] for o in opt}
            zahl_ = lambda x: x.startswith('sensor.') and bool({'zustand_aus', 'zustand_text'} & set(self._KAT['eintraege'][k])) and (_kern._A().zustand_aus(((self._Z[x] or {}).get('attributes') or {}).get('unit_of_measurement'), self._KAT['eintraege'][k]) is not None or _kern._A().zustand_text(self._Z[x], self._KAT['eintraege'][k]) is not None)   # ZUSTAND_WAHL_V1, ZUSTAND_TEXT_V1
            opt += [selector.SelectOptionDict(value=x, label=lb_(x)) for x in alle_ if (x.split('.', 1)[0] in dom_ or zahl_(x) or _kern._A().attribut_form(k, x, self._Z, self._KAT['eintraege'][k]) is not None) and x not in da_]
            sel = lange_wahl(opt, multiple=liste, custom_value=True, mode=selector.SelectSelectorMode.DROPDOWN)
            S[vol.Optional(name, description={'suggested_value': vb}) if vb else vol.Optional(name)] = sel   # vorgeschlagen, nicht default: ein geleertes Feld bleibt leer (Zweitpruefer e2311a)
        pr = ['- **%s**%s' % (name, self._feld_zeile(k_, (roh_ if roh_ is not None else {name: vb}).get(name), name in fehler, g, roh_ is None, name in gibt)) for k_, name, vb, _a, _l, g in info]   # V9: Klartext statt Programmgrund; REKONF_V1: ohne Grund nur der Name; HILFE_V1
        pa = self._angaben_schema(angz, S, fehler)   # V13: Zahlenfelder nach den Werten
        si_ = self._sicher_liste(gid, rollen) if sicher else ''
        return self.async_show_form(step_id=gid, data_schema=mit_eingabe(vol.Schema(S), fehler, roh_), errors=fehler, description_placeholders={
            'nr': str(self._i + 1), 'n': str(len(self._seiten)), 'punkte': _punkte(self._i + 1, len(self._seiten)),
            'was': _worum(gid, {self._KAT['eintraege'][k_].get('platz') for k_, *_r in info}),
            'sicher': ('%s schon sicher erkannt%s.' % ('Ein Wert ist' if sicher == 1 else '%d Werte sind' % sicher, ', %s unten' % ('er steht' if sicher == 1 else 'sie stehen') if si_ else '')) if sicher else '',   # V9 (Pruefer Laie); VORWAHL_GEFUNDEN_V1: kein 'Keine Werte sicher erkannt' neben 'vorgewaehlt'
            'pruefen': '\n\n'.join(x for x in (self._rekonf_ziel_text(), self._befund_text(), ((PFLICHT_SATZ + '\n' + '\n'.join(pr)) if pr else ''), '\n'.join(pa), si_) if x)})

    def _sicher_liste(self, gid, rollen):
        """SICHER_ZEIGEN_V1 (25.12.2026, Nutzer: vier Werte erkannt, aber welche?): die sicher erkannten Werte dieser Seite mit Sensor und Wert, sonst zaehlte die Seite sie nur."""
        K, AD = self._KAT['eintraege'], self._KAT.get('adapter') or {}
        gpl = next((p for g, p in _kern.WERTE if g == gid), ())
        if gid == 'umgebung':
            gpl = _kern.umgebung_plaetze(self._KAT['plaetze'])
        weg = _kern.stellweg_aus(self._KAT, self._antw)
        L = []
        for o in self._E['ohne_frage']:
            k = o['rolle']
            if k in rollen or k in weg or k not in K or ((K[k].get('adapter') in AD) != (gid == _kern.STEUERUNG)) or (gid != _kern.STEUERUNG and K[k].get('platz') not in gpl):
                continue
            for x in _rekonf.liste(self._wahl.get(k) or o['entity']):
                L.append('- %s: %s' % (_kern.anzeige(self._KAT, k), _wert_satz(self._Z, x)))
        return 'Schon sicher erkannt:\n\n' + '\n'.join(L) if L else ''

    def _akku_alle(self, L):
        """AKKU_MEHRERE_V1: was die Seite anbietet, und was daneben noch nach dem Hausakku aussieht (der Mensch hat nur einen von zweien genommen)."""
        return list(L) + [x for x in helfer_quellen(self._Z, {k: w for k, w in self._wahl.items() if k not in _kern.AKKU_HALB}, 'akku', self._G) if x not in L]

    async def _plus_lesen(self, quellen, soc):
        return await plus_lesen(self.hass, self._Z, quellen, soc)

    async def _boerse_laden(self):
        """BOERSE_APP_V1: den eigenen B\u00f6rsenpreis der App einmal holen und zu den Zust\u00e4nden legen. Nur, wenn ihn jemand braucht (dynamischer Vertrag oder heute so eingerichtet)."""
        if self._boerse is None:
            self._boerse = await boerse_dazu(self.hass) or {}
        if self._boerse and self._Z is not None:
            self._Z.setdefault(_kern.BOERSE_EID, dict(self._boerse))

    async def vor_zustaende(self):
        """SUCHE_MERKEN_V1: die Zustaende, mit denen der naechste Klick rechnet -> Kopie. Beim dynamischen Vertrag kommt dann der Boersenpreis dazu. Aendert den Weg nicht."""
        Z = dict(self._Z)
        if self._boerse is None and self._antw.get(_kern.HB_VOR + 'vertrag') == 'dynamisch':
            b = await boerse_dazu(self.hass)
            if b:
                Z.setdefault(_kern.BOERSE_EID, b)
        return Z

    def _z_norm(self):
        """NORM_WAHL_V1: je Summe/Paar der Zustand der Norm-Entity in self._Z (aus den Zustaenden der Quellen, wie die App ihn bildet). HEUTE_BLEIBT_V1: davor, was
        heute eingerichtet ist und Home Assistant gerade nicht kennt."""
        if self._Z is None:
            return
        for e_, z_ in self._preise_ha.items():   # PREIS_GLEICH_V1
            self._Z[e_] = dict(z_)
        if self._boerse:   # BOERSE_APP_V1
            self._Z[_kern.BOERSE_EID] = dict(self._boerse)
        for e_, z_ in self._evcc_z.items():   # EVCC_DIREKT_V1: bis der Entwurf steht, gibt es sie in Home Assistant noch nicht
            self._Z.setdefault(e_, dict(z_))
        if self._KAT is not None and _kern.PROGNOSE_WAHL and self._wahl.get(_kern.DACH_PROGNOSE[0]) in _kern.PROGNOSE_EIGEN:   # PROGNOSE_WAHL_V1
            self._Z[self._wahl[_kern.DACH_PROGNOSE[0]]] = _kern.prognose_app_zustand(self._prognose_tage, self._wahl[_kern.DACH_PROGNOSE[0]])
        _rekonf.heute_marken(self._Z, self._heute_ent, self._KAT)
        D = self._richtung_d() if self._antw else {}
        for k, f in self._norm_form.items():
            f = _kern.richtung_form(f, D[k]['q'], D[k]['um']) if k in D and D[k]['um'] else f   # RICHTUNG_V1
            z = _kern.norm_zustand(self._KAT, k, f, self._Z)
            self._Z[z['entity_id']] = z

    def _summe_setzen(self, k):
        """NORM_WAHL_V1: die Liste einer Rolle aus NORM_SUMME -> eine Entity (wie bisher) oder die Norm-Entity mit Form summe (geprueft in _plausibel)."""
        w = self._wahl.get(k)
        L = [x for x in (w if isinstance(w, list) else [w]) if isinstance(x, str) and x]
        self._norm_form.pop(k, None)
        if len(L) < 2:
            self._wahl[k] = L[0] if L else None
            return
        eid, form, f = _kern.norm_wahl(self._KAT, k, 'summe', L)
        if f:
            self._wahl[k] = L[0]
            return
        self._norm_form[k] = form
        self._z_norm()
        self._wahl[k] = eid

    def _wahl_quellen(self, k):
        """Die Zaehler, die die Wahl der Rolle k nennt; hinter einer Summe ihre Quellen."""
        w = self._wahl.get(k)
        if isinstance(w, str) and '.es_norm_' in w:
            f = self._norm_form.get(k) or {}
            return list(f.get('summe') or ([f['quelle']] if isinstance(f.get('quelle'), str) else []))
        return [x for x in (w if isinstance(w, list) else [w]) if isinstance(x, str) and x]

    def _gesamt_offen(self, hier):
        """GESAMT_TAG_V1: [(Rolle, [(Zaehler, 'gesamt' | 'offen')])] dieser Seite."""
        heute = {x for w in (self._heute_wahl() or {}).values() for x in (w if isinstance(w, list) else [w]) if isinstance(x, str)}
        L = [(k, zaehler_fragen(self._KAT, self._Z, k, self._wahl_quellen(k), heute, self._zaehler_tag)) for k in sorted(hier)]
        return [(k, q) for k, q in L if q]

    def _summen_teile(self, feld, ohne):
        """ZWEI_SUMMEN_V1 (Gegenleser 5 C5): die Quellen der Summen aus NORM_SUMME (in der Wahl steht nur ihr neuer Name) anderer Seiten -> {entity: Teil des Hauses}."""
        return {x: self._KAT['eintraege'][k].get('platz') for k, f in self._norm_genutzt().items() if k in _kern.NORM_SUMME and k in feld and k not in ohne for x in f.get('summe') or ()}

    def _norm_genutzt(self):
        """NORM_WAHL_V1: die Formen, deren Rolle in der Wahl noch auf ihre Norm-Entity zeigt."""
        return {k: f for k, f in self._norm_form.items() if isinstance(self._wahl.get(k), str) and '.es_norm_' in self._wahl[k]}

    def _plausibel(self, info, user_input, fehler, gn=(), ein=None):
        """PLAUSIBEL_V1: die Felder dieser Seite mit kern.feld_befund -> [Satz]; traegt in fehler: plausibel (hart: nie), plausibel_weich (einmal; ein zweites
        Weiter mit demselben Wert nimmt ihn), pflicht_leer (eine sichtbare Pflicht leer: einmal, dann bleibt sie bewusst leer -- ein Helfer kann sie danach bilden)."""
        K = self._KAT['eintraege']
        saetze = []
        Z_ = dict(self._Z, **{ein: dict(self._Z[ein], state=str(abs(_wert_zahl(self._Z, ein))))}) if ein and _wert_zahl(self._Z, ein) < 0 else self._Z   # AKKU_RICHTUNG_V1: ein Minus ist hier kein Fehler, danach fragt die naechste Seite
        if ein:
            user_input = dict(user_input, **{name: ein for k, name, *_r in info if k in _kern.AKKU_HALB and not user_input.get(name) and name not in fehler})   # sie fuellt beide
        for k, name, _vb, _ang, liste, _g2 in info:
            if name in fehler:
                if fehler[name] == 'plausibel_weich':   # EINE_RUNDE_V1: steht er schon woanders, ist die Wahl gerade gefragt; das zweite Weiter nimmt sie
                    self._bestaetigt.update(('anders', k, x) for x in _rekonf.liste(user_input.get(name)))
                continue
            w = user_input.get(name)
            el = [x for x in (w if isinstance(w, list) else [w]) if x not in (None, '')]
            if not el:
                e_ = K.get(k) or {}
                if k in gn or not _pflicht_sichtbar(e_):
                    continue
                fo_ = _kern.fehlt_folge(self._KAT, k)   # FEHLT_HIER_V1: was die App ohne ihn tut, statt "rechnet hier nicht"
                if not liste and k not in HELFER_ROLLEN:   # PFLICHT_WAHL_V1 (Pruefer: nicht ueberspringbar): eine Wahl verlangt -- eine Entity oder "Gibt es bei mir nicht"
                    fehler[name] = 'pflicht_hart'
                    saetze.append('%s: bitte w\N{LATIN SMALL LETTER A WITH DIAERESIS}hlen%s Gibt es ihn bei dir nicht, w\N{LATIN SMALL LETTER A WITH DIAERESIS}hle \N{DOUBLE LOW-9 QUOTATION MARK}Gibt es bei mir nicht\N{LEFT DOUBLE QUOTATION MARK}.%s' % (
                        _kern.anzeige(self._KAT, k), '.' if fo_ else ' \N{EN DASH} ohne diesen Wert rechnet die App hier nicht.', (' ' + fo_) if fo_ else ''))
                elif self._helfer_art(k, dict(self._wahl, **{k_: user_input.get(n_) for k_, n_, *_r in info})):   # HELFER_DIREKT_V1: die naechste Seite bildet ihn -- kein Umweg ueber einen Fehler
                    continue
                elif (k,) not in self._bestaetigt:   # ohne Helfer oder eine Liste: einmal
                    self._bestaetigt.add((k,))
                    fehler[name] = 'pflicht_leer'
                    saetze.append('%s: leer%s %s' % (_kern.anzeige(self._KAT, k), ('. ' + fo_) if fo_ else ' \N{EN DASH} ohne diesen Wert rechnet die App hier nicht.', 'Gibt es ihn nicht, noch einmal auf den Knopf unten.'))
                continue
            B = befund(self._KAT, k, el if liste else el[0], Z_, self._kann)
            if _kern.NORM_WAHL and k in _kern.NORM_SUMME and len(el) >= 2:   # NORM_WAHL_V1: die Summe selbst muss gehen (verschieden, gleiche Groesse)
                B += [('summe', None, t_) for t_ in _kern.norm_wahl(self._KAT, k, 'summe', el)[2]]
                if any(isinstance(x, str) and '.es_norm_' in x for x in el):
                    B.append(('summe', None, 'bitte nur die einzelnen Werte w\N{LATIN SMALL LETTER A WITH DIAERESIS}hlen'))
            hart = [b for b in B if b[0] in _kern.FELD_HART or b[0] == 'summe']
            weich = [b for b in B if b[0] in _kern.FELD_WEICH and (k, b[1]) not in self._bestaetigt and (b[0], k, b[1]) not in self._bestaetigt]
            if hart:
                fehler[name] = 'plausibel'
                saetze += ['%s: %s.' % (_kern.anzeige(self._KAT, k), b[2]) for b in hart]
            elif weich:
                fehler[name] = 'plausibel_weich'
                self._bestaetigt.update((k, b[1]) for b in weich)
                saetze += ['%s: %s.' % (_kern.anzeige(self._KAT, k), b[2]) for b in weich]
        F = {f['rolle']: f.get('vorbelegung') for f in self._E['fragen'] if f.get('rolle')}   # STELLER_BRAUCHT_V1: ohne diesen Wert stellt die App hier nichts -- einmal sagen, dann bleibt er leer
        spaeter = {k for _g, R, _n in self._seiten[self._i + 1:] for k in R}
        w2 = dict(self._wahl, **{k: F.get(k) for k in spaeter if not self._wahl.get(k)})
        w2.update({k: user_input.get(name) for k, name, *_r in info})
        BO = _kern.baustein_offen(self._KAT, self._antw, w2, self._fehlt(w2, self._gibt_nicht | set(gn)))
        if BO:   # zusammen mit den anderen Befunden der Seite: ein zweites Weiter genuegt fuer alle
            for k, name, *_r in info:
                A_ = [a for a, L in BO.items() if k in L and ('steller', a) not in self._bestaetigt]
                if A_ and k not in gn:
                    fehler.setdefault(name, 'pflicht_leer')
                    saetze.append('%s: leer \N{EN DASH} ohne diesen Wert stellt die App hier nichts: %s. %s.' % (_kern.anzeige(self._KAT, k), ', '.join('\N{DOUBLE LOW-9 QUOTATION MARK}%s\N{LEFT DOUBLE QUOTATION MARK}' % _kern.anzeige(self._KAT, a) for a in A_), 'Das Auto fehlt dann auch im Plan' if 'auto' in A_ and not w2.get('auto.w') else 'Geplant wird trotzdem'))   # AUTO_OHNE_PLAN_TEXT_V1
            self._bestaetigt.update(('steller', a) for a, L in BO.items() if any(k in L for k, *_r in info))
        if not fehler:   # FEHLT_HIER_V1: faellt mit dieser Antwort ein ganzer Teil des Hauses weg, erst sagen, dann beim zweiten Weiter annehmen
            hier = {k: name for k, name, *_r in info}
            w2 = dict(self._wahl, **{k: user_input.get(name) for k, name in hier.items()})
            x, wo = self._akku_doppelt(w2), [k for k in ('pv.w', *_kern.AKKU_HALB, 'akku.soc') if k in hier]
            if x and wo and ('doppelt', x) not in self._bestaetigt and self._halb_still(w2) is None:   # AKKU_DOPPELT_V1
                self._bestaetigt.add(('doppelt', x))
                fehler[hier[wo[0]]] = 'plausibel_weich'
                saetze.append(_kern.AKKU_DOPPELT % _wert_satz(self._Z, x) + ('. Gibt es ihn nicht, lass Laden und Entladen leer.' if set(_kern.AKKU_HALB) & set(hier) else '.'))
            g_ = ausgang_gleich(self._KAT, self._Z, self._G, w2, self._norm_form, hier)   # PV_KLAR_V1
            if g_ and ('ausgang', g_[0]) not in self._bestaetigt:
                self._bestaetigt.add(('ausgang', g_[0]))
                fehler[hier['pv.ac_w']] = 'plausibel_weich'
                saetze.append(g_[1] + '.')
            for o, eo, u, eu, satz in reihe_falsch(self._KAT, self._Z, w2, hier):   # FUEHLER_REIHE_V1
                if ('reihe', eo, eu) not in self._bestaetigt:
                    self._bestaetigt.add(('reihe', eo, eu))
                    fehler[hier.get(o) or hier[u]] = 'plausibel_weich'
                    saetze.append(satz)
            for p, k in sorted(_kern.platz_ohne(self._KAT, w2, self._fehlt(w2, (self._gibt_nicht - set(hier)) | set(gn))).items()):
                if k in hier and ('platz', p) not in self._bestaetigt:
                    self._bestaetigt.add(('platz', p))
                    fehler[hier[k]] = 'plausibel_weich'
                    saetze.append('%s: %s' % (_kern.anzeige(self._KAT, k), _kern.fehlt_folge(self._KAT, k)))
        return saetze

    def _fehlt(self, wahl=None, gn=None):
        """FEHLT_HIER_V1: die Pflicht-Werte, die es hier nicht gibt -- ausdruecklich gewaehlt, ein bewusst leeres Feld (zweites Weiter) oder ein leeres Feld am Platz
        eines anderen (WP-Fuehler am Puffer); kern.entwurf_bauen nimmt davon nur, ohne was der Plan rechnet. So kommt die Antwort in der App an, statt dass
        das Uebernehmen den Entwurf ablehnt."""
        wahl = self._wahl if wahl is None else wahl
        K = self._KAT['eintraege']
        bel = {k for k, w in wahl.items() if w}
        return {k for k in (self._gibt_nicht if gn is None else gn) if not wahl.get(k)} | {k for k in _kern.ERSATZ_STILL if (k in self._still or k in self._ersatz_weg) and k not in bel and _kern.fehlt_ersatz(self._KAT, k, bel | set(self._gibt_nicht if gn is None else gn))} | {k for k, e in K.items() if isinstance(e.get('fehlt'), dict) and not wahl.get(k)
                                                                                           and ((k,) in self._bestaetigt or e.get('pflicht_mit_platz'))}

    def _befund_text(self):
        """PLAUSIBEL_V1: oben auf der Seite, was die Pruefung beim letzten Weiter fand."""
        return ('**Bitte pr\N{LATIN SMALL LETTER U WITH DIAERESIS}fen:**\n' + '\n'.join('- %s' % x for x in self._befund)) if self._befund else ''

    def _unbekannt(self, x):
        """HEUTE_BLEIBT_V1: kennt Home Assistant diese Entity gerade nicht (auch wenn sie als heutiger Wert waehlbar bleibt)?"""
        return x not in self._Z or bool(self._Z[x].get('heute_fehlt'))

    def _bleibt(self):
        """HEUTE_BLEIBT_V1: was heute eingerichtet ist, im Entwurf bleibt und in Home Assistant gerade fehlt -> [(Name, Entity)]."""
        E, NM = self._entwurf, self._entwurf.get('normierung') or {}
        drin = {x for d in E['dinge'] for w in d['rollen'].values() for x in _rekonf.liste(w)}
        for f in NM.values():
            drin |= {x for q in ('quelle', 'summe', 'paar') for x in _rekonf.liste((f or {}).get(q))}
        return [(' / '.join('\N{DOUBLE LOW-9 QUOTATION MARK}%s\N{LEFT DOUBLE QUOTATION MARK}' % _kern.anzeige(self._KAT, k) for k in L) or 'Ger\N{LATIN SMALL LETTER A WITH DIAERESIS}t', x)
                for x, L in sorted(self._heute_ent.items()) if x in drin and self._unbekannt(x)]

    def _griff_still(self):
        """GRIFF_FORT_V1: womit die App schaltet (Relais, Einstellung) und was Home Assistant gerade nicht erreicht -> ["Name (Entity)"]."""
        G = [((d.get('geraet') or {}).get('schalten') or {}).get('griffe') or {} for d in self._entwurf['dinge']]
        E = sorted({x['entity'] for g in G for L in g.values() for x in L or () if isinstance(x, dict) and isinstance(x.get('entity'), str)})
        return ['%s (%s)' % (_anzeige(self._Z, x), x) if x in self._Z else x for x in E if (self._Z.get(x) or {}).get('state') in (None, 'unavailable')]

    def _weg_text(self):
        """TEIL_STAND_V1: was heute eingerichtet ist und in diesem Entwurf fehlt, weil Home Assistant die Entity nicht mehr kennt -> [Satz] (leer bei der Einrichtung)."""
        H = self._heute_wahl()
        L = self._liste_weg_text(H or {})
        if H is None:
            return L
        K, da = self._KAT['eintraege'], {d['platz']: d['rollen'] for d in self._entwurf['dinge'] if d.get('platz')}
        aus = _kern.stellweg_aus(self._KAT, self._antw)
        N = ['\N{DOUBLE LOW-9 QUOTATION MARK}%s\N{LEFT DOUBLE QUOTATION MARK} (%s)' % (_kern.anzeige(self._KAT, k), ', '.join(_rekonf.liste(w))) for k, w in sorted(H.items())
             if k in K and K[k].get('platz') in da and not da[K[k]['platz']].get(K[k].get('feld')) and k not in aus and k not in self._gibt_nicht and any(self._unbekannt(x) for x in _rekonf.liste(w))]
        if self._antw.get('hb.vertrag') == 'zeiten' and (self._zonen_alt and not _kern.zeiten_aus(self._zeiten_alt)):   # PREIS_ZEITEN_V1
            L = L + ['Das zeitvariable Netzentgelt rechnet die App neben einem Tag- und Nachtpreis nicht. Es gilt mit diesem Entwurf nicht mehr.']
        gew = {d['rollen'].get('w') for d in self._entwurf['dinge'] if d.get('art') == 'verbraucher'}
        N += ['Ger\N{LATIN SMALL LETTER A WITH DIAERESIS}t %s' % x for x in sorted(self._geraete_platz) if x not in gew and self._unbekannt(x)]
        return L + (['War eingerichtet und fehlt in diesem Entwurf, weil es das in Home Assistant gerade nicht gibt: %s.' % ', '.join(N)] if N else [])

    def _liste_weg_text(self, H):
        """LISTE_WEICHT_V1 (Zweitpruefer 22.12.2026): eine freiwillige Liste, die eingerichtet ist oder hier gewaehlt wurde und wegfaellt, weil einer ihrer Werte jetzt
        allein fuer eine andere Rolle steht -> [Satz]. Was nie jemand sah, bekommt keinen."""
        K, G = self._KAT['eintraege'], lambda k: '\N{DOUBLE LOW-9 QUOTATION MARK}%s\N{LEFT DOUBLE QUOTATION MARK}' % _kern.anzeige(self._KAT, k)
        name = {(e_.get('platz'), e_.get('feld')): k for k, e_ in K.items() if e_.get('gruppe') == 'rolle' and e_.get('platz')}
        allein = {w: name.get((d.get('platz'), f)) for d in self._entwurf['dinge'] for f, w in d['rollen'].items() if isinstance(w, str)}
        drin = {(d.get('platz'), f) for d in self._entwurf['dinge'] for f in d['rollen']}
        gesehen = {k for _g, R, _n in self._seiten for k in R} | set(H)
        L = []
        for k, w in sorted(self._wahl.items()):
            x = next((x for x in w if allein.get(x)), None) if isinstance(w, list) and k in gesehen and k in K and (K[k].get('platz'), K[k].get('feld')) not in drin else None
            if x is not None:
                L.append('%s f\N{LATIN SMALL LETTER A WITH DIAERESIS}llt weg: %s steht jetzt f\N{LATIN SMALL LETTER U WITH DIAERESIS}r %s. Beides zugleich geht nicht, die App rechnet mit %s.' % (G(k), x, G(allein[x]), G(allein[x])))
        return L

    def _still_text(self):
        """NUR_PFLICHT_V1: im Abschluss, was die Einrichtung nicht gefragt hat -- nach der Wahl, wie sie am Ende steht (Zweitpruefer S5), und der Verweis auf
        Konfigurieren; was eine nicht gefragte Angabe bedeutet, sagt kern.abschluss_text darunter. TEIL_V1: ein Teil ohne Ja wird gesagt (Zweitpruefer S7)."""
        L = []
        if self._prognose is not None and (self._prognose['art'] != 'app' or self._dach and not self._ohne_ort()):   # PROGNOSE_WAHL_V1; ORT_FEHLT_V1
            L.append(prognose_satz(self._prognose, self._prognose_tage))
        if self._hb_teil() is not None:   # HAUSBILD_V1
            if self._hb_gleich():
                L.append('Nichts ge\u00e4ndert: Es stehen dieselben Antworten da wie heute.')
        elif self._teil is not None and self._sw_teil is None and self._antw.get(self._teil) in (None, 'nein'):
            t_ = next((b_[2] for b_ in _kern.BAUM if b_[0] == self._teil), self._teil)
            L.append('Nichts hinzugef\N{LATIN SMALL LETTER U WITH DIAERESIS}gt: bei \N{DOUBLE LOW-9 QUOTATION MARK}%s\N{LEFT DOUBLE QUOTATION MARK} steht Nein.' % t_)
        if self._gibt_nicht:
            for t_ in dict.fromkeys(self._folge(k) for k in sorted(self._gibt_nicht)):   # FEHLT_HIER_V1: je Folge ein Satz mit den Werten davor
                L.append('Bei dir nicht vorhanden: %s. %s' % (', '.join(_kern.anzeige(self._KAT, k) for k in sorted(self._gibt_nicht) if self._folge(k) == t_),
                                                             t_ or 'Daf\N{LATIN SMALL LETTER U WITH DIAERESIS}r rechnet die App nicht.'))
        NM_ = (self._entwurf or {}).get('normierung') or {}
        if self._akku_fehlt() and any(d_.get('platz') == 'hausakku' for d_ in (self._entwurf or {}).get('dinge') or []):   # AKKU_RICHTUNG_V1
            L.append('Wie viel Leistung der Hausakku gerade aufnimmt oder abgibt, ist nicht eingetragen. ' + (
                'Der Verbrauch deines Hauses stimmt nur, wenn der Akku am selben Wechselrichter h\u00e4ngt wie die PV.' if self._ac_weg() else
                'Der Verbrauch deines Hauses stimmt darum nicht, solange er l\u00e4dt oder entl\u00e4dt.') + ' Nachtragen kannst du es unter \u201eSensor austauschen\u201c.')
        elif 'akku' in self._helfer_gefragt and self._akku_frei() and any(d_.get('platz') == 'hausakku' for d_ in (self._entwurf or {}).get('dinge') or []):   # AKKU_KOSTEN_V1
            L.append('Laden und Entladen des Hausakkus sind nicht eingetragen: Darum zeigt die App nicht, was dir die Steuerung spart. Nachtragen kannst du sie unter \u201eSensor austauschen\u201c.')
        if (self._heute_wahl() or {}).get('pv.ac_w') and self._ac_weg() and not any((d_.get('rollen') or {}).get('ac_w') for d_ in (self._entwurf or {}).get('dinge') or [] if d_.get('platz') == 'pv'):   # AKKU_RICHTUNG_V1: der Akku kam dazu
            L.append('Den Verbrauch deines Hauses rechnet die App jetzt aus Netz, PV und Hausakku. \u201e%s\u201c braucht sie daf\u00fcr nicht mehr und l\u00e4sst den Wert weg.' % _kern.anzeige(self._KAT, 'pv.ac_w'))
        x_ = self._im_ausgang()
        if x_ and any(d_.get('platz') == 'hausakku' and not any((d_.get('rollen') or {}).get(self._KAT['eintraege'][k_]['feld']) for k_ in _kern.AKKU_HALB) for d_ in (self._entwurf or {}).get('dinge') or []):   # AKKU_DOPPELT_V1
            L.append('Laden und Entladen des Hausakkus liest die App nicht eigens: Sie stecken schon in \u201e%s\u201c.' % _wert_satz(self._Z, x_))
        if any((f_ or {}).get('nur') for k_, f_ in NM_.items() if k_ not in _kern.akku_halb_heute(self._KAT, NM_)):   # AKKU_EVCC_V1
            L.append('Laden und Entladen des Hausakkus liest die App aus evcc.')
        ks = [k for k in dict.fromkeys(self._still)]
        if self._teil is not None or (not ks and not [q for q in self._offen() if not self._angabe_gefragt(q)]):
            return L
        L.append('F\u00fcr alles andere nimmt die App \u00fcbliche Werte. Nach dem \u00dcbernehmen kannst du sie jederzeit \u00e4ndern, unter \u201eAngaben zum Haus\u201c und \u201eSensor austauschen\u201c.')
        return L

    async def async_step_helfer(self, user_input=None) -> ConfigFlowResult:
        """HELFER_FRAGE_V1 (19.12.2026, Fund zweiter Standort): ein fehlender Pflichtwert, den ein normaler HA-Helfer bilden kann (helfer.py von E) --
        nur nach dem Ja des Menschen angelegt; Nein laesst das Feld leer. Danach steht die neue Entity in der Wahl wie von Hand gewaehlt."""
        from . import helfer as _helfer
        H = self._helfer
        fehler, ph = {}, {'fehler': ''}
        if 'akku' in H and PLUS_VERLAUF and self._plus is None:   # PLUS_VERLAUF_V1: je Quelle das Vorzeichen aus dem Verlauf (unklar: die Frage bleibt)
            self._plus = await self._plus_lesen(self._akku_alle(H['akku']), self._wahl.get('akku.soc'))
        PL, AK = dict(self._plus or {}), list(H.get('akku') or ())
        zus_ = akku_mehrere(self._Z, self._G, self._akku_alle(AK), self._wahl.get('akku.soc')) if AK and _kern.NORM_WAHL else None   # AKKU_MEHRERE_V1
        if zus_ and set(AK) & set(zus_.split('+')):
            pl_ = {PL.get(x) for x in zus_.split('+')}
            PL[zus_] = next(iter(pl_)) if len(pl_) == 1 else None
            AK = [zus_] + AK
        G_ = [x for _k, L_ in H.get('gesamt') or () for x in L_]   # GESAMT_TAG_V1: alle Zaehler der Seite
        if user_input is None:
            self._helfer_alt = {k_: (self._wahl.get(k_), self._norm_form.get(k_)) for a_ in H for k_ in HELFER_ROLLE.get(a_, ())}
        else:   # HELFER_ERST_PRUEFEN_V1 (Pruefer 22.12.2026): erst alle Antworten, dann anlegen -- sonst bliebe der Zaehler stehen, zu dem der Mensch nach einem Fehler nebenan Nein sagt
            fehler.update({n_: 'waehlen' for a_, n_ in (('tag', H_TAG), ('tag_wh', H_TAG_WH), ('netz', H_BEZUG), ('akku', H_AKKU)) if a_ in H and user_input.get(n_) is None})   # HELFER_VOR_V1: nie still uebergehen
            if 'akku' in H and not self._akku_ein and self._akku_frei() and user_input.get(H_PLUS) in (None, *PL.values()):   # AKKU_KOSTEN_V1: freiwillig, leer heisst "Keiner davon"
                fehler.pop(H_AKKU, None)
            qb, qe, paar = user_input.get(H_BEZUG), user_input.get(H_EINSP), None
            if 'netz' in H and qb in H['netz'][0]:
                if qe not in H['netz'][1] or qe == qb:
                    fehler[H_EINSP] = 'einsp'
                elif _kern.NORM_WAHL:   # NORM_WAHL_V1: Bezug minus Einspeisung als normierung im Entwurf -- in Home Assistant wird nichts angelegt
                    paar = _kern.norm_wahl(self._KAT, 'netz.w', 'paar', [qb, qe])
                    if paar[2]:
                        fehler[H_EINSP] = 'einsp'
            qa, plus = user_input.get(H_AKKU), user_input.get(H_PLUS)
            if plus not in ('laden', 'entladen') and PL.get(qa) in ('laden', 'entladen'):   # PLUS_VERLAUF_V1: aus dem Verlauf erkannt, die Frage entfaellt
                plus = PL[qa]
            if 'akku' in H and qa in AK and plus not in ('laden', 'entladen'):
                fehler[H_PLUS] = 'plus'
            fehler.update({n_: 'waehlen' for n_ in (zaehler_feld(self._Z, G_, x) for x, _l in G_) if user_input.get(n_) not in ('gesamt', 'tag')})   # GESAMT_TAG_V1
            if 'akku' in H and self._akku_ein and qa in (H_NEIN, H_NEIN_E) and _im_minus(self._Z, self._akku_ein):
                fehler[H_AKKU] = 'akku_minus'
        if user_input is not None and not fehler:
            for k_, alt_ in self._helfer_alt.items():   # ein frueherer Anlauf, der mittendrin scheiterte, zaehlt nicht
                for D_, w_ in zip((self._wahl, self._norm_form), alt_):
                    if w_ is None:
                        D_.pop(k_, None)
                    else:
                        D_[k_] = w_
            try:
                if {'tag', 'tag_wh'} & set(H):   # HELFER_WEG_V1: vor dem Anlegen, sonst hiesse der richtige ..._2
                    await _helfer.wegraeumen(self.hass, {user_input.get(n_) for n_ in (H_TAG, H_TAG_WH)}, wahl=[w_ for k_, w_ in self._wahl.items() if k_ != 'pv.heute_kwh'])
                for a_, n_ in (('tag', H_TAG), ('tag_wh', H_TAG_WH)):   # HELFER_V2: tag_wh ist schon ein Tageszaehler, nur in Wh
                    q = user_input.get(n_)
                    if a_ in H and q in H[a_]:
                        r = await _helfer.tageszaehler(self.hass, q, 'PV Erzeugung heute', schon_taeglich=a_ == 'tag_wh')
                        self._wahl['pv.heute_kwh'] = r['entity']; self._helfer_neu.add(r['entity'])
                neu_ = [(k_, L_, await zaehler_bilden(self.hass, self._Z, k_, L_, user_input, G_)) for k_, L_ in H.get('gesamt') or ()]   # GESAMT_TAG_V1: erst alle anlegen, dann eintragen
                for k_, L_, N_ in neu_:
                    self._zaehler_tag.update(x for x, _l in L_ if x not in N_)
                    if N_:
                        self._helfer_neu.update(N_.values())
                        self._wahl[k_] = [N_.get(x, x) for x in self._wahl_quellen(k_)]
                        if not self._KAT['eintraege'][k_].get('liste'):
                            self._summe_setzen(k_)
                if paar is not None:
                    self._norm_form['netz.w'] = paar[1]
                    self._z_norm()
                    self._wahl['netz.w'] = paar[0]
                elif 'netz' in H and qb in H['netz'][0]:
                    r = await _helfer.netto(self.hass, qb, qe, 'Netz Leistung')
                    self._wahl['netz.w'] = r['entity']
                if 'akku' in H and qa in AK and (_kern.akku_halb(self._KAT, qa, plus) if _kern.NORM_WAHL else None):   # AKKU_RICHTUNG_V1: zwei Umrechnungen im Entwurf, in Home Assistant wird nichts angelegt
                    self._norm_form.update(_kern.akku_halb(self._KAT, qa, plus))
                    self._z_norm()
                    self._wahl.update({k_: _kern._A()._norm.norm_eid(k_, self._KAT['eintraege'][k_]) for k_ in _kern.AKKU_HALB})
                elif 'akku' in H and qa in H['akku']:
                    r = await _helfer.vorzeichen_teilen(self.hass, qa, 'Hausakku', plus == 'laden')
                    self._wahl['akku.lade_w'], self._wahl['akku.entlade_w'] = r['laden'], r['entladen']
                elif 'akku' in H and self._akku_ein and self._akku_zwei:   # er zeigt nur eine Richtung: welche, sagt die Antwort
                    self._wahl.update(zip(('akku.lade_w', 'akku.entlade_w'), (None, self._akku_ein) if qa == H_NEIN_E else (self._akku_ein, None)))
            except _helfer.HelferFehler as x:
                fehler['base'] = 'helfer'; ph['fehler'] = str(x)[:200]
            if not fehler:
                self._helfer_gefragt |= set(H) | ({'tag'} if 'tag_wh' in H else set())
                self._bestaetigt.update((k_,) for a_ in H for k_ in HELFER_ROLLE.get(a_, ()) if not self._wahl.get(k_))   # HELFER_NEIN_V1: "Nein, nichts anlegen" heisst wie zweimal leer: diesen Wert gibt es hier nicht
                self._helfer = {}
                self._Z = zustaende(self.hass); self._z_norm()   # NORM_WAHL_V1; die neuen Helfer gehoeren jetzt zu den Zustaenden (Pruefung der Wahl)
                return await self._werte_weiter()
        S, T = {}, []
        vor_ = {a_: _helfer_sicher(self._Z, H[a_], a_, self._wahl, self._G) for a_ in ('tag', 'tag_wh', 'akku') if a_ in H}
        if 'akku' in vor_ and PL.get(vor_['akku']) not in ('laden', 'entladen'):   # ohne sicheres Vorzeichen bleibt auch die Quelle offen
            vor_['akku'] = None
        bisher = set((self._stand or {}).get('plaetze') or ())   # Neu konfigurieren: das Haus laeuft heute ohne diesen Wert -- so steht es da
        vor_ = {a_: H_NEIN if {'akku': 'hausakku'}.get(a_, 'pv') in bisher else w_ for a_, w_ in vor_.items()}
        ein_ = self._akku_ein if 'akku' in H else None   # AKKU_RICHTUNG_V1: der Mensch hat ihn eben gewaehlt
        if ein_:
            vor_['akku'] = ein_ if (PL.get(ein_) or _im_minus(self._Z, ein_)) and AK == H['akku'] else None   # AKKU_MEHRERE_V1: neben einem zweiten Akku entscheidet der Mensch
        feld_ = lambda n_, a_: vol.Required(n_, default=vor_[a_]) if vor_[a_] else vol.Optional(n_)
        welcher = lambda a_: ' Der passende steht unten schon da.' if vor_[a_] not in (None, H_NEIN) else ' W\u00e4hle den, der alle deine Module z\u00e4hlt.' if len(H[a_]) > 1 else ''
        for k_, L_ in H.get('gesamt') or ():   # GESAMT_TAG_V1
            T.append(zaehler_text(self._KAT, self._Z, k_, L_))
            S.update(zaehler_schema(self._Z, L_, G_))
        if 'tag' in H:
            T.append('**PV: Erzeugung heute** fehlt. Es gibt einen Gesamtz\u00e4hler. Soll ich daraus einen Tagesz\u00e4hler anlegen? '
                     'Dein Z\u00e4hler bleibt als Grundlage stehen. F\u00fcrs Rechnen legt die Einrichtung in Home Assistant %s an.' % ('den Helfer \u201ePV Erzeugung heute\u201c' if all(((self._Z.get(x) or {}).get('attributes') or {}).get('unit_of_measurement') == 'kWh' for x in H['tag']) else 'die Helfer \u201ePV Erzeugung heute\u201c und \u201ePV Erzeugung heute kWh\u201c' if all(((self._Z.get(x) or {}).get('attributes') or {}).get('unit_of_measurement') != 'kWh' for x in H['tag']) else 'den Helfer \u201ePV Erzeugung heute\u201c, bei einem Z\u00e4hler in Wh oder MWh dazu \u201ePV Erzeugung heute kWh\u201c') + welcher('tag'))
            S[feld_(H_TAG, 'tag')] = selector.SelectSelector(selector.SelectSelectorConfig(
                options=[selector.SelectOptionDict(value=x, label=_wahl_label(self._Z, x)) for x in H['tag']] + [selector.SelectOptionDict(value=H_NEIN, label='Nein, nichts anlegen')],
                mode=selector.SelectSelectorMode.DROPDOWN))
        if 'tag_wh' in H:   # HELFER_V2
            T.append('**PV: Erzeugung heute** fehlt. Es gibt einen Tagesz\u00e4hler in Wh. Soll ich ihn in kWh umrechnen? '
                     'Dein Z\u00e4hler bleibt als Grundlage stehen. F\u00fcrs Umrechnen legt die Einrichtung in Home Assistant den Helfer \u201ePV Erzeugung heute kWh\u201c an.' + welcher('tag_wh'))
            S[feld_(H_TAG_WH, 'tag_wh')] = selector.SelectSelector(selector.SelectSelectorConfig(
                options=[selector.SelectOptionDict(value=x, label=_wahl_label(self._Z, x)) for x in H['tag_wh']] + [selector.SelectOptionDict(value=H_NEIN, label='Nein, nichts anlegen')],
                mode=selector.SelectSelectorMode.DROPDOWN))
        if 'netz' in H:   # HELFER_V2
            wahl_ = self._wahl.get('netz.w')   # NUR_BEZUG_V1: gewaehlt ist nur der Bezug oder nur die Einspeisung, das andere steht daneben
            klar_ = len(H['netz'][0]) == 1 == len(H['netz'][1]) and netz_paar(self._Z, H['netz'][0][0]) == (H['netz'][0][0], H['netz'][1][0], True)   # nur dann steht das Paar vorgewaehlt da
            T.append('**Netz: Leistung jetzt** fehlt. Es gibt Bezug und Einspeisung getrennt. Soll ich daraus einen Wert machen (Plus = Bezug)?'
                     + (' In Home Assistant wird daf\u00fcr nichts angelegt.' if _kern.NORM_WAHL else '') if not wahl_ else   # NORM_WAHL_V1
                     '**Netz: Leistung jetzt** zeigt dem Namen nach nur die Einspeisung, der Bezug steht daneben. Soll ich beide verrechnen (Plus = Bezug)?' if wahl_ in H['netz'][1] else
                     ('**Netz: Leistung jetzt** zeigt dem Namen nach nur den Bezug, die Einspeisung steht daneben.' if klar_ else
                      '**Netz: Leistung jetzt** zeigt vielleicht nur den Bezug, die Einspeisung steht daneben.')
                     + ' Ohne sie sieht die App deinen \u00dcberschuss nicht. Soll ich beide verrechnen (Plus = Bezug)?'
                     + ('' if klar_ else ' Nein, wenn der Wert beim Einspeisen selbst ins Minus geht.'))
            S[vol.Required(H_BEZUG, default=H_NEIN) if not wahl_ and 'netz' in bisher else vol.Required(H_BEZUG, default=H['netz'][0][0]) if klar_ else vol.Optional(H_BEZUG)] = selector.SelectSelector(selector.SelectSelectorConfig(
                options=[selector.SelectOptionDict(value=x, label=_wahl_label(self._Z, x)) for x in H['netz'][0]] + [selector.SelectOptionDict(value=H_NEIN, label='Nein, so lassen' if wahl_ else 'Nein, nichts anlegen')],
                mode=selector.SelectSelectorMode.DROPDOWN))
            S[vol.Optional(H_EINSP, description={'suggested_value': H['netz'][1][0]}) if wahl_ or klar_ else vol.Optional(H_EINSP)] = selector.SelectSelector(selector.SelectSelectorConfig(
                options=[selector.SelectOptionDict(value=x, label=_wahl_label(self._Z, x)) for x in H['netz'][1]], mode=selector.SelectSelectorMode.DROPDOWN))
        if 'akku' in H:
            klar = [x for x in H['akku'] if PL.get(x) in ('laden', 'entladen')]
            was_ = '**Hausakku: %s** fehlt. Es gibt einen Wert mit Plus und Minus. %s ' % (
                'Entladen' if self._wahl.get('akku.lade_w') else 'Laden' if self._wahl.get('akku.entlade_w') else 'Laden und Entladen',
                'H\u00e4ngt der Akku am selben Wechselrichter wie die PV, w\u00e4hle \u201eKeiner davon\u201c: Dann steckt er schon in ihrer Leistung.' if self._ac_weg() and self._ac_zweifel() else
                'Ohne ihn stimmt der Verbrauch deines Hauses nur, wenn der Akku am selben Wechselrichter h\u00e4ngt wie die PV.' if self._ac_weg() else 'Ohne ihn h\u00e4lt die App das Laden f\u00fcr Verbrauch im Haus.')
            nein_ = 'Keiner davon'
            frei_ = not ein_ and self._akku_frei()
            if frei_:   # AKKU_KOSTEN_V1
                was_ = '**Hausakku:** Es gibt einen Wert mit Plus und Minus f\u00fcr Laden und Entladen. Mit ihm siehst du, was der Akku gerade tut und was die Steuerung dir spart. '
            if ein_:
                nein_ = 'Nein, er zeigt nur das %s' % ('Laden' if self._akku_zwei or self._wahl.get('akku.lade_w') == ein_ else 'Entladen')
                was_ = '**Hausakku:** Zeigt dein Wert Laden und Entladen in einem, mit Plus und Minus? Dann liest die App beides aus ihm. '
                T.append(was_ + ('Er steht gerade im Minus, zeigt also beides. ' if _im_minus(self._Z, ein_) else '') + (
                    'Aus dem Verlauf erkannt: Plus hei\u00dft %s (unten vorgew\u00e4hlt, du kannst es \u00e4ndern).' % ('L\u00e4dt' if PL[ein_] == 'laden' else 'Entl\u00e4dt') if klar else
                    'Schau auf den Wert jetzt: Steht da ein Plus und der Akku l\u00e4dt gerade, hei\u00dft Plus \u201el\u00e4dt\u201c.'))
            elif klar and len(klar) == len(H['akku']):   # PLUS_VERLAUF_V1: das Vorzeichen steht fest, keine Frage danach
                T.append(was_ + 'Soll ich ihn verwenden? '
                         'Das Vorzeichen habe ich aus dem Verlauf erkannt (unten vorgew\u00e4hlt, du kannst es \u00e4ndern): %s.' % '; '.join('%s: Plus hei\u00dft %s' % (_wahl_label(self._Z, x), 'L\u00e4dt' if PL[x] == 'laden' else 'Entl\u00e4dt') for x in klar))
            else:
                T.append(was_ + 'Welcher ist es, und was hei\u00dft Plus? Schau auf den Wert jetzt: Steht da ein Plus und der Akku l\u00e4dt gerade, hei\u00dft Plus \u201el\u00e4dt\u201c.')
            if frei_:
                T.append('Im Zweifel leer lassen: Nachtragen kannst du ihn unter \u201eSensor austauschen\u201c.')
            S[feld_(H_AKKU, 'akku')] = selector.SelectSelector(selector.SelectSelectorConfig(
                options=[selector.SelectOptionDict(value=x, label=zusammen_label(self._Z, x)) for x in AK] + [selector.SelectOptionDict(value=H_NEIN, label=nein_)] + (
                    [selector.SelectOptionDict(value=H_NEIN_E, label='Nein, er zeigt nur das Entladen')] if ein_ and self._akku_zwei else []),
                mode=selector.SelectSelectorMode.DROPDOWN))
            if AK != H['akku']:
                T.append('Hast du mehrere Akkus, nimm die Zeile \u201eZusammen\u201c. ' + ('Sonst fehlt der andere.' if frei_ else 'Sonst z\u00e4hlt der andere als Verbrauch deines Hauses.'))
            pv_ = {PL.get(x) for x in AK}   # vorgewaehlt nur, wenn es fuer jede angebotene Quelle dasselbe ist (sonst passt es nicht zur gewaehlten)
            vor = (next(iter(pv_)) if len(pv_) == 1 and None not in pv_ else None) or ('entladen' if H['akku'][0].startswith('sensor.evcc_') else None)   # evcc: Plus heisst Entladen (nur vorgeschlagen; angelegt wird erst nach der Wahl einer Quelle)
            # Zweitpruefer 13: das Feld bleibt, auch wenn der Verlauf das Vorzeichen kennt -- vorgewaehlt, aenderbar
            S[vol.Optional(H_PLUS, description={'suggested_value': vor}) if vor else vol.Optional(H_PLUS)] = selector.SelectSelector(selector.SelectSelectorConfig(
                options=[selector.SelectOptionDict(value='laden', label='Plus = Akku l\u00e4dt'), selector.SelectOptionDict(value='entladen', label='Plus = Akku entl\u00e4dt')],
                mode=selector.SelectSelectorMode.LIST))
        ph['text'] = '\n\n'.join(T)
        return self.async_show_form(step_id='helfer', data_schema=mit_eingabe(vol.Schema(S), fehler, user_input), errors=fehler, description_placeholders=ph)

    async def async_step_geraete(self, user_input=None) -> ConfigFlowResult:
        Q = {f['id']: f for f in self._E['fragen']}
        qv, qs = Q.get('verbraucher') or {'angebot': [], 'vorbelegung': []}, Q.get('verbraucher_schaltbar')
        # STELLEN_FRAGE_V1 + STELLEN_SPERRE_V1: das Angebot mit den Werten, die bis hier gewaehlt sind (nicht mit den Kandidaten des ersten Vorschlags) --
        # nichts hinter einem Stellweg des Katalogs, je Einstellung ein Eintrag; leer = kein Feld
        self._stellen_angebot = _kern.stellen_angebot(self._KAT, self._Z, self._G, qv['angebot'], self._wahl)[0]
        qst = {'angebot': self._stellen_angebot} if self._stellen_angebot else None
        if STEUERN_SPAETER:
            qs = qst = None
        ang = [a['entity'] for a in qv['angebot']]
        fehler = {}
        if user_input is not None:
            sel = [x for x in (user_input.get(GERAETE) or []) if x]
            sw = [x for x in (user_input.get(SCHALTBAR) or []) if x] if qs else []
            if any(not isinstance(x, str) or not _EID.match(x) or x not in self._Z for x in sel):
                fehler[GERAETE] = 'unbekannt'
            elif any(not self._geraet_misst(x) for x in sel):   # V8 (Pruefer Gegner Nacht 9)
                fehler[GERAETE] = 'keine_leistung'
            elif set(sel) & {y for v in self._wahl.values() for y in (v if isinstance(v, list) else [v]) if y}:   # V8: eine Entity traegt nie Wert und Geraet zugleich
                fehler[GERAETE] = 'schon_rolle'
            elif any(x not in sel for x in sw):
                fehler[SCHALTBAR] = 'schaltbar'
            st = [x for x in (user_input.get(STELLEN) or []) if x] if qst else []   # STELLEN_FRAGE_V1
            sta = {a['entity']: a for a in (qst or {}).get('angebot') or []}
            if not fehler and st:
                stg = {x: next((w for w in sta[x]['geraete'] if w in sel), None) for x in st if x in sta}   # STELLEN_SPERRE_V1: das erste gewaehlte Geraet, an dem die Einstellung haengt
                if any(x not in sta or stg[x] is None for x in st):
                    fehler[STELLEN] = 'stellen'
                elif len(set(stg.values())) != len(st):
                    fehler[STELLEN] = 'stellen_doppelt'
                elif set(st) & {y for v in self._wahl.values() for y in (v if isinstance(v, list) else [v]) if y}:
                    fehler[STELLEN] = 'stellen_rolle'
            if not fehler:
                self._verbr = self._verbr_bauen(sel, qv)   # REKONF_V1: eine Stelle fuer Seite und Vorbelegung
                self._geraete_vor = None
                self._schalt = set(sw)
                self._stellen_wahl, self._stellen, self._st_i = [dict(sta[x], geraet=stg[x]) for x in st], [], 0   # STELLEN_FRAGE_V1
                if self._stellen_wahl:
                    return await self.async_step_stellen()
                self._i += 1
                return await self._werte_weiter()
        vor = [a['entity'] for a in self._verbr] if self._verbr or ((self._stand or {}).get('antworten') or {}).get(_kern.GERAETE_KNOTEN) == 'ja' else list(qv['vorbelegung'])   # HEUTE_BLEIBT_V1: alle abgewaehlt bleibt abgewaehlt
        lab = lambda a: ('%s \u00b7 %s' % (a['text'], _anzeige(self._Z, a['entity']))) if a.get('text') else _anzeige(self._Z, a['entity'])
        S = {vol.Optional(GERAETE, description={'suggested_value': vor}) if vor else vol.Optional(GERAETE): selector.SelectSelector(selector.SelectSelectorConfig(
            options=[selector.SelectOptionDict(value=a['entity'], label=lab(a)) for a in qv['angebot']], multiple=True, custom_value=True,
            mode=selector.SelectSelectorMode.DROPDOWN))}
        if qs:   # nie geraten: ohne Vorbelegung
            S[vol.Optional(SCHALTBAR)] = selector.SelectSelector(selector.SelectSelectorConfig(
                options=[selector.SelectOptionDict(value=a['entity'], label=lab(a)) for a in qs['angebot']], multiple=True, mode=selector.SelectSelectorMode.DROPDOWN))
        if qst:   # STELLEN_FRAGE_V1: nie geraten, ohne Vorbelegung
            S[vol.Optional(STELLEN)] = selector.SelectSelector(selector.SelectSelectorConfig(
                options=[selector.SelectOptionDict(value=a['entity'], label='%s \u00b7 %s' % (a['geraet_text'], _anzeige(self._Z, a['entity']))) for a in qst['angebot']],
                multiple=True, mode=selector.SelectSelectorMode.DROPDOWN))
        return self.async_show_form(step_id='geraete', data_schema=mit_eingabe(vol.Schema(S), fehler, user_input), errors=fehler, description_placeholders={
            'nr': str(self._i + 1), 'n': str(len(self._seiten)), 'punkte': _punkte(self._i + 1, len(self._seiten)), 'anzahl': str(len(ang)), 'vorschlag': str(len(qv['vorbelegung']))})

    # ---------------------------------------------------------------- STELLEN_FRAGE_V1: Normalzustand und Ablauf je gewaehlter Einstellung
    async def async_step_stellen(self, user_input=None) -> ConfigFlowResult:
        """STELLEN_FRAGE_V1 (kern EINRICHTUNG_V14): je Einstellung, die auf der Geraete-Seite unter 'stellen' gewaehlt ist, eine Seite -- Normalzustand
        (Schalter: aus/an, Auswahl: eine Option, Zahl: im Bereich der Einstellung) und Ablauf. Der Eintrag entsteht in kern.stellweg_bauen (eine Wahrheit
        mit werkzeug/einrichtung.py); gestellt wird hier nichts."""
        q = self._stellen_wahl[self._st_i]
        eid = q['entity']
        N = _kern.stellen_normal(self._KAT, self._Z, eid) or {'art': None, 'werte': [], 'bereich': None, 'einheit': None, 'vor': None}
        fehler = {}
        if user_input is not None:
            nw = user_input.get(STELLEN_NORMAL)
            if nw is None:   # WAHL_OFFEN_V1
                fehler[STELLEN_NORMAL] = 'waehlen'
            try:
                if N['art'] == 'zahl' and isinstance(nw, str):
                    nw = float(nw.replace(',', '.'))
                if not fehler:
                    self._stellen.append({'geraet': q['geraet'], 'stellweg': _kern.stellweg_bauen(self._KAT, self._Z, eid, nw, user_input.get(STELLEN_ABLAUF), q)})
            except ValueError as x:
                fehler[STELLEN_ABLAUF if 'Ablauf' in str(x) else STELLEN_NORMAL] = 'stellen_ablauf' if 'Ablauf' in str(x) else 'stellen_normal'
            if not fehler:
                self._st_i += 1
                if self._st_i < len(self._stellen_wahl):
                    return await self.async_step_stellen()
                self._i += 1
                return await self._werte_weiter()
        if N['art'] == 'zahl':
            lo, hi = N['bereich'] or (None, None)
            kf = {'mode': selector.NumberSelectorMode.BOX, 'step': 'any'}
            kf.update({k: v for k, v in (('min', lo), ('max', hi), ('unit_of_measurement', N['einheit'])) if v is not None})
            feld = selector.NumberSelector(selector.NumberSelectorConfig(**kf))
        else:
            feld = selector.SelectSelector(selector.SelectSelectorConfig(options=[selector.SelectOptionDict(value=w, label=t) for w, t in N['werte']],
                                                                         mode=selector.SelectSelectorMode.LIST))
        S = {(vol.Required(STELLEN_NORMAL, default=N['vor']) if N['vor'] is not None else vol.Optional(STELLEN_NORMAL)): feld,
             vol.Required(STELLEN_ABLAUF, default=_kern.STELLEN_ABLAUF_S): selector.NumberSelector(selector.NumberSelectorConfig(
                 min=30, max=3600, step=1, unit_of_measurement='s', mode=selector.NumberSelectorMode.BOX))}
        self._an_pflicht = {STELLEN_ABLAUF} | ({STELLEN_NORMAL} if N['art'] == 'zahl' else set())   # FELD_LEER_V1
        bereich = ''
        if N['art'] == 'zahl' and N['bereich'] and None not in N['bereich']:
            bereich = ' (%s bis %s%s)' % (_kern._zahl_text(N['bereich'][0]), _kern._zahl_text(N['bereich'][1]), (' ' + N['einheit']) if N['einheit'] else '')
        return self.async_show_form(step_id='stellen', data_schema=mit_eingabe(vol.Schema(S), fehler, user_input), errors=fehler, description_placeholders={
            'nr': str(self._st_i + 1), 'n': str(len(self._stellen_wahl)), 'geraet': str(q.get('geraet_text') or 'Ger\u00e4t'),
            'einstellung': _anzeige(self._Z, eid), 'bereich': bereich, 'hinweis': _kern.STELLEN_HINWEIS})

    # ---------------------------------------------------------------- Abschluss
    # ---------------------------------------------------------------- GRIFFE_EINRICHTUNG_V1: Hausakku und Waermepumpe ueber ihre Integration
    def _griff_naechster(self):
        """-> der naechste Stellweg mit Steller ha_profil, dessen Griffe noch nicht gefragt sind, oder None. Teil: nur der Teil, der ihn traegt."""
        if not GRIFFE or not hasattr(_kern, 'griff_offen'):
            return None
        weg = _kern.platz_ohne(self._KAT, self._wahl, self._fehlt()) if hasattr(_kern, 'platz_ohne') else {}
        for a in _kern.griff_offen(self._KAT, self._antw):
            if a in self._gr_fertig or _kern.GRIFF_PLATZ[a] in weg:   # FEHLT_HIER_V1: ein Teil, den die App weglaesst, braucht keine Griffe
                continue
            if self._rekonf is not None and a in self._gr_neu and (self._sw_teil is None or self._sw_teil['adapter'] != a) and not self._griff_dazu(a):
                continue   # GRIFFE_UNBEKANNT_V1 (22.12.2026, Echtfall: "Stromvertrag" fragte nach den Griffen der W\u00e4rmepumpe): heute schaltet die App es schon, nennt aber keine Griffe -- es bleibt, wie es ist (der Motor beh\u00e4lt das Ger\u00e4t)
            neu_ = a == 'hausakku' and self._antw.get('frage.netzladen') == 'ja' and not (self._griffe.get(a) or {}).get('netzladen')   # Netzladen kam dazu: die Seite fragt, womit
            neu_ = neu_ or (a in self._griffe and any(_kern.griff_pflicht(a, g, self._ziele_voll()) and not self._griffe[a].get(g) for g, _i, _t, _d, _p in _kern.GRIFF_FELDER[a]))   # GRIFF_DAZU_V1 (Zweitpr\u00fcfer): k\u00fcnftig nie Netzstrom, aber noch nichts zum Sperren -- sonst lehnt die App das \u00dcbernehmen ab
            if self._teil is not None and _kern.GRIFF_PLATZ[a] not in self._teil_neu and a in self._griffe and not neu_ and (self._sw_teil is None or self._sw_teil['adapter'] != a):
                continue   # TEIL_V1: ein anderer Teil -- seine Griffe bleiben vom Standort
            return a
        return None

    def _griff_dazu(self, a):
        """GRIFFE_UNBEKANNT_V1: braucht dieser Durchgang etwas Neues, das die App noch nicht kennt? Netzladen von Nein auf Ja oder das Sperren, wenn die W\u00e4rmepumpe k\u00fcnftig
        nie Netzstrom nehmen darf -- dann fragt die Seite doch."""
        if a == 'hausakku' and self._stand is not None and self._antw.get('frage.netzladen') == 'ja' and ((self._stand or {}).get('antworten') or {}).get('frage.netzladen') != 'ja':
            return True
        z_ = self._ziele_voll()
        heute = dict({z: (d or {}).get('vorgabe') for z, d in (self._KAT.get('ziele') or {}).items()}, **self._ziele_stand)   # ZIEL_HEUTE_V1: nennt die App ein Ziel nicht, gilt dort die Vorgabe -- das ist nichts Neues
        return any(_kern.griff_pflicht(a, g, z_) and not _kern.griff_pflicht(a, g, heute) for g, _i, _t, _d, _p in _kern.GRIFF_FELDER[a])

    def _gr_felder(self, a):
        """-> [(griff, i, Feldname, Domains, Pflicht)] der Seite griffe."""
        z_ = self._ziele_voll()
        if self._relais(a):
            F = [(g, 0, t, _kern.RELAIS_DOM, _kern.griff_pflicht(a, g, z_)) for g, t in _kern.RELAIS_FELDER]
            return [(g, i, t + ('' if pf else ' (optional)'), d, pf) for g, i, t, d, pf in F]
        F = [(g, i, t, d, _kern.griff_pflicht(a, g, z_) and i == 0) for g, i, t, d, _p in _kern.GRIFF_FELDER[a] if (g != 'netzladen' or self._gr_netzladen()) and (g != 'leistung' or self._gr_leistung(a))]
        return [(g, i, t + (' (optional)' if not pf and any(x[4] for x in F) else ''), d, pf) for g, i, t, d, pf in F]   # ohne Pflicht auf der Seite sagt es der Text darueber

    def _gr_leistung(self, a):
        """WP_LEISTUNG_V1: gibt es an der Waermepumpe eine Zahl fuer ihre Leistung (oder ist schon eine gewaehlt)? Sonst fragt die Seite nicht danach."""
        return any(g == 'leistung' for g, _i in self._gr_ent) or bool((self._griffe.get(a) or {}).get('leistung')) or bool(_kern.griff_angebot(self._Z, a, 'leistung', 0, self._griff_bezug(a), self._G, self._griff_vergeben(a)))

    def _gr_netzladen(self):
        """NETZLADEN_NUR_WECHSEL_V1: darf der Hausakku aus dem Netz laden (oder steht dafuer schon eine Einstellung)? Sonst fragt die Seite nicht danach."""
        return self._antw.get('frage.netzladen') == 'ja' or any(g == 'netzladen' for g, _i in self._gr_ent) or bool((self._griffe.get('hausakku') or {}).get('netzladen'))

    async def _griff_heute(self, a):
        """HEUTE_UEBER_V1 (25.12.2026): die Seite zeigt leere Felder, obwohl die App das Geraet laengst schaltet -- dann steht da, worueber -> Satz. Nur die Waermepumpe nennt ihren Kontakt."""
        e = None
        if a == 'sg_ready':
            res = await self.hass.async_add_executor_job(anzeige_lesen, self.hass.config.path(*ANZEIGE_DATEI))
            D = (res.get('anzeige') or {}).get('dinge') if res.get('ok') else None
            e = next((((d.get('rollen') or {}).get('freigabe') or {}).get('entity_id') for d in D or () if isinstance(d, dict) and d.get('platz') == 'waermepumpe'), None)
        z = self.hass.states.get(e) if isinstance(e, str) else None
        n = z.attributes.get('friendly_name') if z is not None else e
        return 'Heute schaltet die App sie \u00fcber \u201e%s\u201c.' % n if n else 'Heute stellt die App das schon \u00fcber Home Assistant.'

    async def async_step_griffe(self, user_input=None) -> ConfigFlowResult:
        a = self._griff_naechster() if self._gr_a is None or self._gr_a in self._gr_fertig else self._gr_a
        if a is None:
            return await self.async_step_abschluss()
        if a != self._gr_a:
            if a == 'hausakku' and a not in self._gr_rez and (self._griff_rezept() is not None or not _kern.griff_felder_passt(self._griffe.get(a))):
                return await self.async_step_griffe_rezept()
            self._gr_a = a
            alt = self._griff_einzeln(a)
            self._gr_ent = {(g, i): S.get('entity') for g, L in alt.items() for i, S in enumerate(L or []) if isinstance(S, dict) and (g, i) in {f_[:2] for f_ in _kern.GRIFF_FELDER[a]}}
            if self._relais(a):
                self._gr_ent = {k_: x_ for k_, x_ in self._gr_ent.items() if k_ in (('anheben', 0), ('sperren', 0)) and str(x_).split('.', 1)[0] in _kern.RELAIS_DOM}
                if not self._gr_ent and a not in self._gr_neu:   # stellt die App sie heute schon und nennt nicht womit, bleibt das Feld leer
                    vor_ = next(iter((self._stand or {}).get('kontakt', {}).values()), None) or _kern.relais_vor(self._Z, _kern.relais_angebot(self._Z, self._G, self._griff_vergeben(a)))
                    self._gr_ent = {('anheben', 0): vor_} if vor_ else {}
        F = self._gr_felder(a)
        fehler, satz = {}, []
        tot_ = _kern.griffe_tot(self._Z, self._griff_einzeln(a))   # GRIFF_TOT_V1
        bezug, vergeben, relais = self._griff_bezug(a), self._griff_vergeben(a), self._relais(a)
        if user_input is not None:
            E_ = {}
            for g, i, name, dom, pfl in F:
                x = user_input.get(name)
                if x in (None, ''):
                    if pfl:   # SG_RELAIS_V1: beim zweiten Relais sagt die Seite, was ohne es gilt
                        fehler[name] = ('relais_sperre' if relais else 'griff_sperre') if g == 'sperren' and any(user_input.get(f_[2]) not in (None, '') for f_ in F) else 'griff_pflicht'
                    continue
                if not isinstance(x, str) or len(x) > 255 or not _EID.fullmatch(x) or x not in self._Z:
                    fehler[name] = 'unbekannt'; continue
                if x.split('.', 1)[0] not in dom:
                    fehler[name] = 'griff_relais' if relais else 'griff_domain'; continue
                if relais and x in E_.values():   # SG_RELAIS_V1: aus ist dort der Normalbetrieb, keine Sperre
                    fehler[name] = 'relais_gleich'; continue
                if a == 'sg_ready' and g == 'sperren' and (E_.get(('anheben', 0)) == x and _kern.griff_sg(self._Z, x) or not relais and _kern.griff_sg_allein(self._Z, x)):   # GRIFF_EINDEUTIG_V1; ein zweiter Kontakt am SG-Ready-Eingang kann sehr wohl sperren
                    fehler[name] = 'sg_sperrt_nicht'; continue
                fr_ = _kern.griff_gehoert(a, x, self._G, vergeben)   # auf der naechsten Seite gibt es kein Feld mehr, um es zu aendern
                if fr_ is not None:
                    fehler[name] = 'griff_fremd'; satz.append(mit_name(self._Z, x, fr_[1]) + '.'); continue
                if i > 0 and not user_input.get(next(n_ for g_, i_, n_, _d, _p in F if g_ == g and i_ == 0)):
                    fehler[name] = 'griff_ohne_erstes'; continue
                w_ = None if (tot_.get((g, i)) or {}).get('entity') == x else _kern.griff_waehlbar(self._Z, a, g, i, x)   # Zweitpruefer M1/M2: was die naechste Seite nicht aendern kann, hier; GRIFF_TOT_V1
                if w_ is not None:
                    fehler[name] = w_[0]; satz.append(mit_name(self._Z, x, w_[1])); continue
                if relais and _kern.relais_anders(self._Z, x) and ('relais_anders', x) not in self._bestaetigt and self._gr_ent.get((g, i)) != x and x not in ((self._stand or {}).get('kontakt') or {}).values():   # FREMD_WORT_V1: einmal gefragt, dann gilt die Wahl
                    self._bestaetigt.add(('relais_anders', x))
                    fehler[name] = 'plausibel_weich'; satz.append('%s klingt nicht nach der W\u00e4rmepumpe. H\u00e4ngt es wirklich an ihrem SG-Ready-Eingang?' % _heisst(self._Z, x))
                E_[(g, i)] = x
            if not fehler and a == 'hausakku' and not any(g_ != 'dazu' for g_, _i in E_):   # die gemeinsame Betriebsart allein ist keine Aufgabe
                fehler['base'] = 'griff_keiner'
            leer_ = nichts_ = not any(user_input.get(n_) not in (None, '') for _g, _i, n_, _d, _p in F)
            if not leer_:
                self._bestaetigt.discard(('griff_leer', a))
            if fehler and set(fehler.values()) - {'plausibel_weich'} in ({'relais_sperre'}, {'griff_sperre'}):   # RELAIS_OHNE_ZWEITES_V1: hat er kein zweites Relais, nimmt dasselbe noch einmal die Seite an -- ohne Sperre schaltet die App sie nicht (nie Netzstrom)
                k_ = ('relais_ohne', tuple(sorted(E_.items())))
                if k_ in self._bestaetigt:
                    leer_ = True
                    fehler, self._bestaetigt = {n_: 'griff_pflicht' for n_ in fehler}, self._bestaetigt | {('griff_leer', a)}
                else:
                    self._bestaetigt.add(k_)
            if nichts_ and a in self._gr_neu and not self._griff_dazu(a):   # nichts_, nicht leer_: wer ein Relais w\u00e4hlt und ohne das zweite weitergeht, will nicht den Weg von heute behalten (25.12.2026). GRIFF_LEER_BLEIBT_V1 (22.12.2026, Haus des Nutzers nachgestellt: zweimal Weiter auf der leeren Seite schaltete seine W\u00e4rmepumpe ab): nichts gew\u00e4hlt hei\u00dft wie heute
                self._gr_fertig.add(a)
                self._gr_a, self._gr_ent = None, {}
                return await self._werte_weiter()
            if fehler and leer_ and set(fehler.values()) <= {'griff_keiner', 'griff_pflicht'}:   # nie Sackgasse (wie PFLICHT_WAHL_V1): ein zweites Weiter mit leerer Seite -> wer stellt zurueck auf die Vorgabe
                if ('griff_leer', a) in self._bestaetigt:
                    self._antw['adapter.' + a] = 'niemand'   # SG_RELAIS_V1: auch bei der W\u00e4rmepumpe, einen Weg ohne Einstellung gibt es nicht
                    self._griffe.pop(a, None)
                    self._gr_a, self._gr_ent = None, {}
                    return await self._werte_weiter()
                self._bestaetigt.add(('griff_leer', a))
            if not fehler:
                self._gr_ent = E_
                return await self.async_step_griffe_wert()
        heute_ = await self._griff_heute(a)
        if a in self._gr_neu and not self._griff_dazu(a):   # leer hei\u00dft hier wie heute, nicht nur geplant
            fehler = {n_: 'griff_pflicht_heute' if f_ == 'griff_pflicht' else f_ for n_, f_ in fehler.items()}
        S, R_ = {}, _kern.relais_angebot(self._Z, self._G, vergeben) if relais else []
        for g, i, name, dom, pfl in F:
            ang = list(R_) if relais else _kern.griff_angebot(self._Z, a, g, i, bezug, self._G, vergeben)   # GRIFF_GERAET_V1
            vor = self._gr_ent.get((g, i))
            if vor and vor not in ang:
                ang = [vor] + ang
            sel = selector.SelectSelector(selector.SelectSelectorConfig(options=[selector.SelectOptionDict(value=x, label=_wahl_label(self._Z, x)) for x in ang],
                                                                        custom_value=True, mode=selector.SelectSelectorMode.DROPDOWN))
            S[vol.Optional(name, description={'suggested_value': vor}) if vor else vol.Optional(name)] = sel
        return self.async_show_form(step_id='griffe', data_schema=mit_eingabe(vol.Schema(S), fehler, user_input), errors=fehler, description_placeholders={
            'titel': RELAIS_TITEL if relais else GRIFF_TITEL.get(a, a), 'text': ((GRIFF_NEU_TEXT if self._griff_dazu(a) else GRIFF_LEER_TEXT).replace('Heute stellt die App das schon \u00fcber Home Assistant.', heute_) + '\n\n' if a in self._gr_neu and not self._gr_ent else '')
            + (RELAIS_SEITE + (RELAIS_NIE if any(f_[0] == 'sperren' and f_[4] for f_ in F) else '') + ('' if R_ else RELAIS_KEINS) if relais else GRIFF_TEXT.get(a, ''))
            + (GRIFF_NETZ_TEXT if any(f_[0] == 'netzladen' for f_ in F) else '') + (GRIFF_LEISTUNG_TEXT if any(f_[0] == 'leistung' for f_ in F) else '') + GRIFF_NICHTS.get(a, '')
            + ''.join('\n- ' + t_ for t_ in satz + list(self._gr_satz))})

    def _griff_einzeln(self, a):
        """die Griffe des Stellwegs a, wie die Seiten sie zeigen (GRIFF_DAZU_V1: die gemeinsame Betriebsart in ihrem eigenen Feld)."""
        G = self._griffe.get(a) or {}
        return _kern.griff_dazu_trennen(G) if a == 'hausakku' else G

    @staticmethod
    def _griff_ohne_tote(B, tot):
        """GRIFF_TOT_V1: was Home Assistant gerade nicht liest, laesst sich nicht beurteilen -> die Befunde B ohne die der unveraenderten, ausgefallenen Setzungen."""
        return [b for b in B if b[0] in ('kein_wert', 'doppelt', 'pflicht', 'kein_griff') or not any(S['entity'] in b[2] for S in tot.values())]

    def _griff_rezept(self, nenn_w=None):
        """GRIFF_REZEPT_V1: die fertige Einstellung fuer den gefundenen Akku -- nur, wenn es genau eine gibt."""
        L = _kern.griff_rezepte(self._Z, self._gr_netzladen(), nenn_w) if GRIFF_REZEPTE else []
        return L[0] if len(L) == 1 else None

    async def async_step_griffe_rezept(self, user_input=None) -> ConfigFlowResult:
        """GRIFF_REZEPT_V1: "Erkannt: Sungrow" -- fertig eingestellt oder selbst waehlen. Neu konfigurieren: vorgewaehlt ist, was heute gilt; was heute gilt und weder die
        fertige Einstellung ist noch in die einzelnen Felder passt (der Akku wird nicht mehr erkannt), bleibt mit "so lassen" ganz, wie es ist."""
        R = self._griff_rezept()
        alt, fehler = self._griffe.get('hausakku') or {}, {}
        gleich = R is not None and (_kern.griff_rezept_passt(alt, R) or _kern.griff_rezept_passt(alt, self._griff_rezept(1) or R))
        tot = _kern.griffe_tot(self._Z, alt)
        aus = bool(alt) and len(tot) == sum(len(L or []) for L in alt.values())   # GRIFF_TOT_V1: der ganze Akku ist gerade ausgefallen (einzelne Werte fehlen auch im Betrieb, bis ihre Betriebsart steht)
        if aus and not gleich:
            R = None   # ohne Einheiten und Auswahl waere die fertige Einstellung nur halb
        heute = not alt and 'hausakku' in self._gr_neu and not self._griff_dazu('hausakku')   # GRIFF_LEER_BLEIBT_V1: die App stellt ihn schon, nennt aber nicht womit
        fremd = heute or bool(alt) and not gleich and not _kern.griff_felder_passt(alt)
        weg = [b[2] for b in self._griff_ohne_tote(_kern.griff_befund(self._Z, 'hausakku', alt, self._ziele_voll(), self._G, self._griff_bezug('hausakku')), tot) if b[0] in _kern.GRIFF_HART] if fremd and alt else []
        ohne = _kern.griff_rezepte(self._Z, self._gr_netzladen(), None, False) if R is not None and any(S.get('ablauf') for S in R['griffe'].get('netzladen') or []) else []   # GERAET_RUECKFALL_V1: dasselbe Geraet ohne Laufzeit, falls es sie nicht annimmt
        frueher = fremd and any(_kern.griff_rezept_passt(alt, x) for x in ohne)
        ohne = [] if frueher else ohne   # so steht er schon
        W = [(w, t) for w, t in GRIFF_REZEPT_WAHL if (R is not None or w != 'fertig') and (w != 'ohne' or ohne) and (w != 'lassen' or (fremd and not weg))]
        if R is None and (heute or not fremd):
            self._gr_rez['hausakku'] = 'selbst'
            return await self.async_step_griffe()
        if user_input is not None:
            w, nw = user_input.get(GRIFF_REZEPT_FELD), user_input.get(GRIFF_REZEPT_NENN)
            if w not in dict(W):
                fehler[GRIFF_REZEPT_FELD] = 'waehlen'
            elif w == 'fertig' and nw is not None and not (isinstance(nw, (int, float)) and 100 <= nw <= 100000):
                fehler[GRIFF_REZEPT_NENN] = 'nenn_w'
            if not fehler:
                self._gr_rez['hausakku'] = w
                if w == 'fertig':
                    self._griffe['hausakku'] = self._griff_rezept(int(nw) if nw is not None else None)['griffe']
                elif w == 'ohne':
                    self._griffe['hausakku'] = ohne[0]['griffe']
                if w in ('fertig', 'ohne', 'lassen'):
                    self._gr_fertig.add('hausakku')
                elif gleich or fremd:   # die Teile passen nicht in die einzelnen Felder
                    self._griffe.pop('hausakku', None)
                return await self.async_step_griffe()
        nenn = next((S['nenn_w'] for L in alt.values() for S in L or [] if isinstance(S, dict) and S.get('nenn_w')), None)
        vor = 'fertig' if R is not None and (gleich or not alt and not heute) else 'lassen' if 'lassen' in dict(W) else 'selbst'
        S = {vol.Required(GRIFF_REZEPT_FELD, default=vor): selector.SelectSelector(selector.SelectSelectorConfig(
            options=[selector.SelectOptionDict(value=w, label=t) for w, t in W], mode=selector.SelectSelectorMode.LIST))}
        if R is not None and R['nenn']:
            S[vol.Optional(GRIFF_REZEPT_NENN, description={'suggested_value': nenn}) if nenn else vol.Optional(GRIFF_REZEPT_NENN)] = selector.NumberSelector(
                selector.NumberSelectorConfig(mode=selector.NumberSelectorMode.BOX, step='any'))
        text = []
        if frueher:   # GERAET_RUECKFALL_V1
            text.append('Dein Akku ist schon eingerichtet, mit \u201eSo lassen\u201c bleibt alles, wie es ist. Neu bei der fertigen Einstellung: ' + _kern.griff_rueckfall_text(R['griffe']))
        elif fremd:
            text.append('Heute stellt die App deinen Akku schon.' if heute else 'Dein Akku ist schon eingerichtet, Home Assistant kann ihn gerade nicht lesen. Mit \u201eSo lassen\u201c bleibt alles, wie es ist.' if aus and not weg else 'Dein Akku ist schon eingerichtet, aber die Einrichtung erkennt ihn nicht mehr eindeutig.' if not weg else 'Die bisherige Einstellung passt nicht mehr:\n' + '\n'.join('- ' + x for x in weg[:8]))
            if any(w_ == 'selbst' for w_, _t in W):
                text.append('Bei \u201eSelbst ausw\u00e4hlen\u201c beginnst du mit leeren Feldern.')
            if self._gr_netzladen() and alt and not alt.get('netzladen'):
                text.append('**Aus dem Netz laden** kann die App damit nicht.')
        if R is not None:
            T = {(g, i): t for g, i, t, _d, _p in _kern.GRIFF_FELDER['hausakku']}
            kann = [T[(g, 0)].split(' (')[0].split(':')[0] for g, _i, _t, _d, _p in _kern.GRIFF_FELDER['hausakku'] if _i == 0 and g in (self._griff_rezept(1) if R['nenn'] else R)['griffe']]
            text.append('Erkannt: **%s**. Die passenden Einstellungen in Home Assistant sind schon hinterlegt.' % R['name'])
            text.append('Das kann die App dann: %s%s.' % (', '.join(kann), '. **Aus dem Netz laden** ist hier nicht dabei' if self._gr_netzladen() and 'netzladen' not in R['griffe'] else ''))
            if not frueher and _kern.griff_rueckfall_text(R['griffe']):
                text.append(_kern.griff_rueckfall_text(R['griffe']))
        return self.async_show_form(step_id='griffe_rezept', data_schema=mit_eingabe(vol.Schema(S), fehler, user_input), errors=fehler, description_placeholders={
            'titel': GRIFF_TITEL['hausakku'], 'text': '\n\n'.join(text)})

    def _griff_bezug(self, a):
        """die schon gewaehlten Werte am Platz des Stellwegs a (GRIFF_GERAET_V1: ihr Geraet traegt seine Griffe)."""
        W = [y for k, w in self._wahl.items() if (self._KAT['eintraege'].get(k) or {}).get('platz') == _kern.GRIFF_PLATZ[a] for y in (w if isinstance(w, list) else [w])]
        return [y for y in W if isinstance(y, str)]

    def _griff_vergeben(self, a):
        """GRIFF_VERGEBEN_V1: was hier schon ein anderer Teil hat -- nie ein zweiter Schreiber an derselben Einstellung."""
        aus = _kern.hk_nein(self._antw)   # HK_BLEIBT_V1: gemerkte Werte einer abgewaehlten Heizkurve stellt niemand -- ihre Zahl ist frei
        return dict(self._schreibt, **_kern.griff_vergeben(self._KAT, a, {k: w for k, w in self._wahl.items() if self._KAT['eintraege'].get(k, {}).get('adapter') not in aus}, self._griffe))

    def _griff_belegt(self, k):
        """ZWEI_SCHREIBER_V1 (Gegenleser 24.12.2026) -> {entity: Platz}: was schon ein anderer Teil als Griff stellt -- leer fuer Rollen, die nur lesen. Gegenrichtung zu _griff_vergeben."""
        return _kern.griff_belegt(self._KAT, k, {_kern.GRIFF_PLATZ[a]: self._griffe.get(a) for a in _kern.griff_offen(self._KAT, self._antw)}, self._schreibt)

    def _zweimal(self):
        """ZWEI_SCHREIBER_V1 (Gegenleser 24.12.2026): traegt ein Haus von frueher dieselbe Einstellung an zwei Aufgaben (Waermepumpe und Heizkurve an einer Zahl), lehnt die App jedes
        Uebernehmen ab, auch wenn der Mensch nur den Tarif aendert -> [Satz] fuer den Abschluss."""
        aus = _kern.hk_nein(self._antw)
        return [mit_name(self._Z, x, _kern.griff_doppelt(x, p)) + ' (%s)' % _kern.anzeige(self._KAT, k) for k, w in sorted(self._wahl.items()) if (self._KAT['eintraege'].get(k) or {}).get('adapter') not in aus
                for x, p in self._griff_belegt(k).items() if x in _rekonf.liste(w)]

    def _strom_alt(self, a='sg_ready'):
        """FROST_STROM_V1: {Schalter: 'nein' | 'unklar'} aus dem Ger\u00e4t von heute; None: noch nie gefragt."""
        s = ((self._geraet_alt.get(a) or {}).get('schutz') or {}).get('strom_weg')
        return s if isinstance(s, dict) else None

    def _strom_heute(self, x):
        """FROST_STROM_V1: die Antwort von heute zum Schalter x; war er nicht dabei oder wurde nie gefragt: None, dann fragt die Seite ohne Vorwahl."""
        s = self._strom_alt()
        return s.get(x) if s is not None else None

    def _strom_merken(self, a, strom, tot=None):
        """FROST_STROM_V1: die Antworten in den Schutz des Ger\u00e4ts (griff_geraet \u00fcbernimmt ihn in den Entwurf). tot: ein Schalter, den Home Assistant gerade nicht liest, beh\u00e4lt seine Antwort."""
        alt = self._strom_alt(a) or {}
        neu = dict({tot: alt[tot]} if tot in alt else {}, **strom)
        g = self._geraet_alt.get(a)
        if not isinstance(g, dict) or g.get('vorlage') != _kern.GRIFF_VORLAGE[a]:
            if not neu:
                return
            g = self._geraet_alt[a] = {'vorlage': _kern.GRIFF_VORLAGE[a]}
        su = {k: v for k, v in (g.get('schutz') if isinstance(g.get('schutz'), dict) else {}).items() if k != 'strom_weg'}
        if neu:
            su['strom_weg'] = neu
        if su:
            g['schutz'] = su
        else:
            g.pop('schutz', None)

    async def async_step_griffe_wert(self, user_input=None) -> ConfigFlowResult:
        a, relais = self._gr_a, self._relais(self._gr_a)
        T = {(g, i): t for g, i, t, _d, _p in _kern.GRIFF_FELDER[a]}
        if relais:   # SG_RELAIS_V1
            T.update({(g, 0): t for g, t in _kern.RELAIS_FELDER})
        alt = {(g, i): S for g, L in self._griff_einzeln(a).items() for i, S in enumerate(L or []) if isinstance(S, dict)}
        tot_ = {k_: S_ for k_, S_ in _kern.griffe_tot(self._Z, self._griff_einzeln(a)).items() if self._gr_ent.get(k_) == S_['entity']}   # GRIFF_TOT_V1
        Q = []   # (griff, i, entity, frage, [(Feldname, art, Optionen, Vorschlag)])
        for (g, i), x in sorted(self._gr_ent.items()):
            if (g, i) in tot_:
                Q.append((g, i, x, {'typ': 'bleibt'}, [])); continue
            f = _kern.griff_frage(self._Z, a, g, i, x, self._G, _kern.griff_pflicht(a, g, self._ziele_voll()))
            al = alt.get((g, i)) if (alt.get((g, i)) or {}).get('entity') == x else {}
            kopf = '%s \u00b7 %s' % (T[(g, i)], _anzeige(self._Z, x))
            if f['typ'] in ('option', 'schalter'):
                kopf += ': ' + (RELAIS_WERT[g] if relais else ('Bei welcher Einstellung ' if f['typ'] == 'option' else 'In welcher Stellung ') + GRIFF_WERT_FRAGE[g])
            if a == 'sg_ready' and not relais and g == 'anheben' and f['typ'] == 'schalter':   # GRIFF_EINDEUTIG_V1: was feststeht, wird nicht gefragt
                if self._gr_ent.get(('sperren', 0)) == x:
                    Q.append((g, i, x, {'typ': 'gegen'}, [])); continue
                if _kern.griff_sg(self._Z, x) and al.get('wert') != 'off' and (self._Z.get(x) or {}).get('state') != 'on':   # steht er heute an, ist es vielleicht umgekehrt verdrahtet: dann fragen
                    Q.append((g, i, x, {'typ': 'sg'}, [])); continue
            if relais and g == 'sperren' and f['typ'] == 'schalter':
                f = dict(f, vor=_kern.relais_sperrt(self._Z, x))
            fl = []
            if f['typ'] == 'option':
                fl.append((kopf, 'wahl', [(o, o) for o in f['optionen']], al.get('wert') if al.get('wert') in f['optionen'] else None))
            elif f['typ'] == 'schalter':
                fl.append((kopf, 'wahl', [('on', 'an'), ('off', 'aus')], al.get('wert') if al.get('wert') in ('on', 'off') else f['vor']))
                if a == 'sg_ready' and g == 'sperren' and not relais and GRIFF_STROM_FRAGE and _kern.griff_strom_offen(self._Z, x, self._G):   # FROST_STROM_V1
                    fl.append(('%s \u00b7 %s' % (GRIFF_STROM_FRAGE, _anzeige(self._Z, x)), 'wahl', GRIFF_STROM_WAHL, self._strom_heute(x)))
            elif f['typ'] == 'aus':   # GRIFF_AUS_V1
                p_ = al.get('plus') if isinstance(al.get('plus'), (int, float)) and al['plus'] < 0 else f['plus']
                f = dict(f, plus=p_)
                fl.append(('%s: %s' % (kopf, GRIFF_WERT_TEXT['aus']), 'wahl', [(w_, t_ % _kern._zahl_text(-p_) if '%s' in t_ else t_) for w_, t_ in f['wahl']], 'absenken' if 'plus' in al else 'off' if al.get('wert') == 'off' else f['vor']))
            elif f['typ'] == 'plus':
                fl.append(('%s: %s%s' % (kopf, GRIFF_WERT_TEXT['plus'], (' in %s' % f['einheit']) if f.get('einheit') else ''), 'zahl', None, al.get('plus', f['vor'])))
            elif f['typ'] == 'w' and f.get('braucht') == 'einheit':
                fl.append(('%s: %s' % (kopf, GRIFF_WERT_TEXT['einheit']), 'wahl', [(e_, e_) for e_ in f.get('einheiten') or _kern.GRIFF_EINHEIT_W], al.get('einheit') if al.get('einheit') in (f.get('einheiten') or _kern.GRIFF_EINHEIT_W) else None))
            elif f['typ'] == 'w' and f.get('braucht') in ('nenn_w', 'spannung_v'):
                fl.append(('%s: %s' % (kopf, GRIFF_WERT_TEXT['nenn_w_wp' if a == 'sg_ready' and f['braucht'] == 'nenn_w' else f['braucht']]), 'zahl', None, al.get(f['braucht'])))
            if f.get('richtung'):   # GRIFF_MINUS_V1: nie vorgewaehlt, falsch herum entlaedt der Akku; was heute gilt, bleibt
                fl.append(('%s: %s' % (kopf, GRIFF_WERT_TEXT['richtung']), 'wahl', list(GRIFF_RICHTUNG), ('minus' if al.get('minus') else 'plus') if al.get('wert') == '$w' else None))
            Q.append((g, i, x, f, fl))
        fehler, befund = {}, ''
        leer = {n_ for q in Q for n_, _a, _o, _v in q[4] if (user_input or {}).get(n_) in (None, '')} if user_input is not None else set()
        if leer and leer != self._gr_leer:   # NETZLADEN_OHNE_GRIFF_V1: erst am Feld fragen; bleibt es noch einmal leer, geht es zur\u00fcck zur Wahl
            self._gr_leer = leer
            fehler = {n_: 'waehlen' for n_ in leer}
        elif user_input is not None or not any(q[4] for q in Q):
            self._gr_leer = None
            G, strom = {}, {}
            for g, i, x, f, fl in Q:
                w_ = {}
                for name, art, opt, _v in fl:
                    v = (user_input or {}).get(name)
                    if art == 'zahl' and isinstance(v, str):
                        try:
                            v = float(v.replace(',', '.'))
                        except ValueError:
                            v = None
                    if isinstance(v, float) and v.is_integer():
                        v = int(v)
                    w_[name] = v
                vals = [w_[n_] for n_, _a, _o, _v in fl]
                ri_ = vals.pop() if f.get('richtung') else None
                if f['typ'] == 'schalter' and len(fl) > 1:   # FROST_STROM_V1: keine Antwort ist "wei\u00df ich nicht"
                    strom[x] = vals[1] or 'unklar'
                if f['typ'] == 'bleibt':
                    S_ = json.loads(json.dumps(tot_[(g, i)]))
                elif f['typ'] in ('sg', 'gegen'):
                    S_ = {'entity': x, 'wert': 'on'}
                elif f['typ'] == 'w' and f.get('braucht') == 'einheit':
                    S_ = _kern.griff_setzung(f, x, einheit=vals[0] if vals else None, richtung=ri_)
                elif f['typ'] == 'w':
                    S_ = _kern.griff_setzung(f, x, angabe=vals[0] if vals else None, richtung=ri_)
                else:
                    S_ = _kern.griff_setzung(f, x, wert=vals[0] if vals else None)
                G.setdefault(g, []).append(S_)
            if any(q[3]['typ'] == 'gegen' for q in Q):   # ein Ein/Aus-Schalter: gefragt ist nur, wie er sie anhaelt
                G['anheben'] = [{'entity': S['entity'], 'wert': 'off' if S.get('wert') == 'on' else 'on'} for S in G.get('sperren') or []][:1]
            B = _kern.griff_befund(self._Z, a, G, self._ziele_voll(), self._G, self._griff_bezug(a), self._griff_vergeben(a), ((self._geraet_alt.get(a) or {}).get('schalten') or {}).get('griffe'), relais, strom)
            B = [b for b in self._griff_ohne_tote(B, tot_) if not (relais and b[0] == 'senkt_nur')]   # SG_RELAIS_V1: was das zweite Relais tut, sagt der Mensch, nicht sein Name
            if any(S_.get('minus') is True for L_ in G.values() for S_ in L_) and 'griff_minus' not in app_kann((self._rekonf or {}).get('st') or await _standort_holen(self.hass)):   # GRIFF_MINUS_V1, KANN_V1: eine \u00e4ltere App lehnte sonst den ganzen Entwurf ab
                B.append(('angabe', 'netzladen', 'Deine App kennt Akkus, die mit Minus laden, noch nicht. Bitte zuerst die App aktualisieren, dann hier weitermachen'))
            hart = [b for b in B if b[0] in _kern.GRIFF_HART]
            weich = [b for b in B if b[0] in _kern.GRIFF_WEICH and (a, b[2]) not in self._bestaetigt]
            if hart:
                fehler['base'] = 'plausibel'
                befund = '\n'.join('- ' + b[2] for b in hart[:8])
                ohne_ = {g for g, i, x, f, fl in Q if not fl} & {b[1] for b in hart}
                if ohne_ or not any(q[4] for q in Q):   # Zweitpruefer M1/S8: ein Befund ohne Feld auf dieser Seite -> zurueck zur Wahl, die uebrigen Entities bleiben
                    self._gr_ent = {k_: v_ for k_, v_ in self._gr_ent.items() if k_[0] not in (ohne_ or {b[1] for b in hart})}
                    self._gr_satz = [b[2] for b in hart]
                    try:
                        r_ = await self.async_step_griffe()
                    finally:
                        self._gr_satz = []
                    if r_.get('type') == 'form':
                        r_['errors'] = {'base': 'plausibel'}
                    return r_
            elif weich:
                fehler['base'] = 'plausibel_weich'
                befund = '\n'.join('- ' + b[2] for b in weich[:8])
                self._bestaetigt.update((a, b[2]) for b in weich)
                if {b[1] for b in weich if b[0] == 'steht_schon'} - {q[0] for q in Q if q[4]}:   # GRIFF_STEHT_V1: hier gibt es kein Feld daf\u00fcr -> einmal zur\u00fcck zur Wahl, alles Eingegebene bleibt
                    self._gr_vor = dict(user_input or {})
                    self._gr_satz = [b[2] for b in weich]
                    try:
                        r_ = await self.async_step_griffe()
                    finally:
                        self._gr_satz = []
                    if r_.get('type') == 'form':
                        r_['errors'] = {'base': 'plausibel_weich'}
                    return r_
            else:
                alt_ = self._griffe.get(a) or {}
                neu_ = _kern.griff_dazu_einrechnen(self._Z, G) if a == 'hausakku' else G   # GRIFF_DAZU_V1
                self._griffe[a] = {g: alt_[g] if sorted(map(str, alt_.get(g) or [])) == sorted(map(str, L)) else L for g, L in neu_.items()}   # GRIFF_TOT_V1: Unveraendertes behaelt auch seine Reihenfolge
                if a == 'sg_ready':
                    self._strom_merken(a, strom, {k_[0]: S_['entity'] for k_, S_ in tot_.items()}.get('sperren'))
                self._gr_fertig.add(a)
                self._gr_a = None
                if self._griff_naechster() is not None:
                    return await self.async_step_griffe()
                return await self.async_step_abschluss()
        S = {}
        for g, i, x, f, fl in Q:
            for name, art, opt, vor in fl:
                vor = self._gr_vor.get(name, vor)
                if art == 'wahl':
                    sel = selector.SelectSelector(selector.SelectSelectorConfig(options=[selector.SelectOptionDict(value=w, label=t) for w, t in opt], mode=selector.SelectSelectorMode.DROPDOWN))
                    S[vol.Required(name, default=vor) if vor is not None else vol.Optional(name)] = sel
                else:
                    S[vol.Required(name, description={'suggested_value': vor}) if vor is not None else vol.Optional(name)] = selector.NumberSelector(
                        selector.NumberSelectorConfig(mode=selector.NumberSelectorMode.BOX, step='any'))
        self._an_pflicht = {name for _g, _i, _x, _f, fl in Q for name, art, _o, _v in fl if art == 'zahl'}   # FELD_LEER_V1: ohne die Zahl gibt es den Griff nicht; leer geht es zurueck zur Wahl
        fest = ['- %s \u00b7 %s: %s' % (T[(g, i)], _anzeige(self._Z, x), ('auf 0' if not f['wert'] else 'auf %s %s (kleiner geht dort nicht)' % (_kern._zahl_text(f['wert']), (((self._Z.get(x) or {}).get('attributes') or {}).get('unit_of_measurement') or ''))) if f['typ'] == 'fest' else 'bleibt wie heute, Home Assistant kann es gerade nicht lesen' if f['typ'] == 'bleibt' else GRIFF_SG_SATZ if f['typ'] == 'sg' else 'das ist einfach die andere Stellung' if f['typ'] == 'gegen' else 'die geplante Leistung (in %s)' % f.get('einheit'))
                for g, i, x, f, fl in Q if not fl]
        for g, i, x, f, fl in Q:   # GRIFF_STEIL_V1: ohne Vorschlag sagt die Seite, was die Zahl zul\u00e4sst
            if f['typ'] == 'plus' and f.get('vor') is None:
                z_, at_ = self._Z.get(x) or {}, (self._Z.get(x) or {}).get('attributes') or {}
                if not all(isinstance(at_.get(k_), (int, float)) for k_ in ('min', 'max')):
                    continue
                fest.append('- %s \u00b7 %s: erlaubt sind %s bis %s, jetzt %s. Nimm eine kleine Zahl, die einen sp\u00fcrbaren, aber harmlosen Schritt macht' % (
                    T[(g, i)], _anzeige(self._Z, x), _kern._zahl_text(at_.get('min')), _kern._zahl_text(at_.get('max')), str(z_.get('state')).replace('.', ',')))
        return self.async_show_form(step_id='griffe_wert', data_schema=mit_eingabe(vol.Schema(S), fehler, user_input), errors=fehler, description_placeholders={
            'titel': RELAIS_TITEL if relais else GRIFF_TITEL.get(a, a), 'fest': '\n'.join(fest), 'befund': befund})


    def _bauen(self, umk):
        gr_ = {a: G for a, G in self._griffe.items() if a in _kern.griff_offen(self._KAT, self._antw)} if GRIFFE and hasattr(_kern, 'griff_offen') else None   # GRIFFE_EINRICHTUNG_V1
        if gr_ is not None and self._rekonf is not None:   # GRIFFE_UNBEKANNT_V1: None = die App stellt es heute und behaelt ihr Geraet, sie nennt es nur nicht
            gr_.update({a: None for a in self._gr_neu if a not in gr_ and a in _kern.griff_offen(self._KAT, self._antw)})
        bauen = lambda *a: _kern.entwurf_bauen(*a, stellen=[q for q in self._stellen if q['geraet'] in {v['entity'] for v in self._verbr}], geraete=self._G, zustaende=self._Z, griffe=gr_, geraet_alt=self._geraet_alt if gr_ else None, fehlt=self._fehlt(), app_geraete=self._app_ger)   # FEHLT_HIER_V1; STELLEN_FRAGE_V1, STELLEN_SPERRE_V1, NORM_EINRICHTUNG_V1
        S_ = bauen(self._KAT, self._antw, self._ziele_voll(), {k: w for k, w in self._wahl.items() if k != 'heizkessel.ww_laedt' or self._passt(k)}, umk, self._verbr, self._schalt,
                                   'ENTWURF der Integration %s (%s) -- nicht uebernommen' % (DOMAIN, INTEGRATION_VERSION),
                                   dict(self._angabe), _kern.ohne_vorlage(self._KAT, self._E.get('fehlt') or ()))   # V13: Angaben und ohne_vorlage
        hs_, neu_ = ((self._stand or {}).get('steller') or {}).get('sg_ready'), self._antw.get('adapter.sg_ready')
        if hs_ in ('ha_profil', 'evcc') and (not any(d.get('platz') == 'waermepumpe' for d in S_['dinge']) or neu_ == 'evcc' != (S_.get('stellwege') or {}).get('sg_ready')):
            neu_ = 'niemand'   # WP_EVCC_V1: f\u00e4llt der Baustein der Wallbox weg (ein Wert fehlt), steht der Weg \u00fcber evcc nicht im Entwurf -- die App behielte ihn und lehnte ab
        if (hs_ in ('ha_profil', 'evcc') or (self._stand or {}).get('wp_entwurf') in ('eigen', 'niemand')) and neu_ in ('eigen', 'niemand'):   # auch, wenn es schon im wartenden Entwurf steht   # WP_AUS_V1 (22.12.2026, Zweitpr\u00fcfer): ohne Eintrag l\u00e4sst die App hier alles beim Alten -- wer "Gar nicht" w\u00e4hlt, dessen W\u00e4rmepumpe stellte sie weiter
            S_.setdefault('stellwege', {})['sg_ready'] = neu_
        ra_ = _kern.RAHMEN_SW   # EVCC_VORRANG_V1: auch hier l\u00e4sst die App ohne Eintrag alles beim Alten
        if (((self._stand or {}).get('steller') or {}).get(ra_) == 'eigen' or (self._stand or {}).get('rahmen_entwurf')) and (S_.get('stellwege') or {}).get(ra_) != 'eigen':
            S_.setdefault('stellwege', {})[ra_] = 'niemand'   # nie 'evcc': das gilt nur, solange evcc die Wallbox f\u00fchrt, und bliebe stehen, wenn sie sp\u00e4ter wegf\u00e4llt
        for a_, fid_, _kn, _t in _kern.HK_FRAGEN if _kern.HK_FRAGE else ():   # HEIZKURVE_AUS_V1 (23.12.2026): auch hier l\u00e4sst die App ohne Eintrag alles beim Alten -- nach "Nein" verschob sie die Heizkurve weiter
            hk_ = (self._live.get('steller') or {}).get(a_)
            if fid_ not in self._gesagt:   # eine Vorgabe, die niemand sah (HK_STILL_V1), ist weder Nein noch Ja
                continue
            if hk_ not in (None, 'niemand') and self._antw.get(fid_) == 'nein':
                S_.setdefault('stellwege', {})[a_] = 'niemand'
            elif hk_ == 'niemand' and self._antw.get(fid_) == 'ja':
                da_ = any(d_.get('platz') == self._KAT['adapter'][a_].get('platz') for d_ in S_.get('dinge') or ()) and not any(self._KAT['eintraege'].get(k_, {}).get('adapter') == a_ for k_ in S_.get('fehlt_hier') or ())
                heil_ = a_ in (self._live.get('geraet_heil') or ())
                if heil_ or da_:   # ohne eigenes Geraet und ohne seine Werte laeuft der Treiber hier nicht, und die App lehnte die ganze Uebernahme ab
                    S_.setdefault('stellwege', {})[a_] = 'ha_profil' if heil_ else 'eigen'
        S_ = _kern.ruhe_eintragen(_kern.kontakt_behalten(self._KAT, S_, self._stand, self._antw), self._ruhe if self._ruhe is not None else self._ruhe_heute)   # KONTAKT_BLEIBT_V1; HAUS_REGELN_V1
        S_ = _kern.ruhe_eintragen(S_, self._pause if self._pause is not None else self._pause_heute, _kern.PAUSE)   # HEIZPAUSE_V1
        S_ = _kern.norm_wahl_eintragen(self._KAT, S_, self._norm_form) if self._norm_form else S_   # NORM_WAHL_V1
        S_ = _kern.ac_weg(self._KAT, S_) if self._ac_weg() else S_   # AKKU_RICHTUNG_V1
        if self._stand is not None:
            S_ = _rekonf.norm_behalten(S_, self._stand['normierung'], self._Z, self._KAT)
            S_ = _rekonf.kennwerte_geaendert(S_, self._stand, self._antw, self._angabe_weg)
        if _kern.hausbild() is not None:   # HAUSBILD_V1: die Annahmen f\u00fcr neue Teile (Liter, Leistung des Akkus)
            KW_ = (self._stand or {}).get('kennwerte') or {}
            weg_ = {k_.split('.')[0] for k_ in self._angabe_weg if (KW_.get(k_.split('.')[0]) or {}).get(k_.split('.')[-1]) is not None}   # ANNAHME_MERKEN_V1: wer die Zahl loescht, bekommt wieder die Annahme -- der Text am Feld verspricht sie
            S_ = _kern.hb_annahmen(_kern.annahme_neu(S_, self._stand, self._angenommen), [p_ for p_ in (self._stand or {}).get('plaetze') or () if p_ not in weg_])
        S_ = _kern.richtung_eintragen(self._KAT, S_, self._richtung_d(), self._dreh_heute)   # RICHTUNG_V1
        zu_ = self._preis['zusatz'] if self._preis is not None else {k: w for k, w in self._preis_alt.items() if k not in ('reihe', 'quelle')}
        S_ = _kern.annahmen_merken(S_, {k for k, w in self._angabe.items() if self._angenommen.get(k) != w})   # ANNAHME_MERKEN_V1
        S_ = self._leer_merken(S_)
        S_ = dict(S_, von_vorn=True) if self._von_vorn else S_   # VON_VORN_V1
        return _kern.preis_zeiten_eintragen(self._KAT, _kern.preis_zusatz_eintragen(self._KAT, S_, (self._preis or self._preis_alt).get('quelle'), zu_), *self._preis_zeiten())   # BOERSE_V1, PREIS_ZEITEN_V1

    def _offen(self):
        """V13: die Angaben, die fuer diese Antworten und diese Wahl gefragt sind (was davon fehlt, sagt kern.abschluss_text)."""
        return _kern.angaben(self._KAT, self._antw, self._mit_zeiten(self._wahl), self._E.get('fehlt') or (), self._z_dach(), werte=self._Z)

    # ---------------------------------------------------------------- HAUS_REGELN_V1 (24.12.2026): "Das gilt in deinem Haus", vor dem Abschluss
    def _regeln_liste(self):
        weg = _kern.plaetze_weg(self._KAT, self._antw, self._wahl, self._fehlt())
        return regeln_kann(_kern.haus_regeln(self._KAT, self._antw, self._mit_zeiten(self._wahl), nachladen_heute(self._angabe, (self._rekonf or {}).get('st')), self._E.get('fehlt') or (), self._z_dach(), self._ziele_voll().get('netz_fuer_wp'), eigener_regler(self.hass, self._KAT), weg), self._kann_app)

    async def _regeln_da(self):
        if self._kann_regeln is None:   # KANN_V1: eine aeltere App lehnt diese Angaben ab
            K_ = app_kann((self._rekonf or {}).get('st') or await _standort_holen(self.hass))
            self._kann_regeln, self._kann_pause, self._kann_app = 'hausregeln' in K_, 'heizpause' in K_, K_   # HEIZPAUSE_V1
        return self._kann_regeln and bool(self._regeln_liste() or self._zeit_felder())

    def _ruhe_gefragt(self):
        return _kern.ruhe_da(self._KAT, self._antw, self._angabe, _kern.plaetze_weg(self._KAT, self._antw, self._wahl, self._fehlt()))

    def _zeit_felder(self):
        pause = self._pause if self._pause is not None else self._pause_heute
        ruhe = self._ruhe if self._ruhe is not None else self._ruhe_heute
        fragt = self._ruhe_gefragt()
        return zeit_felder((ruhe or []) if fragt else None, fragt and self._ruhe_selbst(), (pause or []) if self._kann_pause and _kern.pause_da(
            self._KAT, self._antw, eigener_regler(self.hass, self._KAT), _kern.plaetze_weg(self._KAT, self._antw, self._wahl, self._fehlt())) else None)   # HEIZPAUSE_V1

    def _ruhe_selbst(self):
        return _kern.ruhe_selbst(self._antw, self._ziele_voll().get('netz_fuer_wp'), self._antw.get('adapter.sg_ready'), _kern.ruhe_sperrt(self._Z, (self._griffe.get('sg_ready') or {}).get('sperren')), _kern.plaetze_weg(self._KAT, self._antw, self._wahl, self._fehlt()))

    async def async_step_regeln(self, user_input=None) -> ConfigFlowResult:
        """Was die App ohne weitere Angabe annimmt, vorausgefuellt und aenderbar. Was stehen bleibt, traegt der Entwurf nicht ein."""
        L, fehler, saetze = self._regeln_liste(), {}, []
        ZF = self._zeit_felder()
        if user_input is not None:
            W, FZ, fehler, saetze = regeln_lesen(self._KAT, self._antw, L, ZF, user_input, self._angabe, self._bestaetigt)
            if not fehler:
                self._angaben_merken(W)
                for wo, F in FZ.items():   # wie heute: nichts gesagt
                    if wo == _kern.RUHE:
                        self._ruhe = F if F != (self._ruhe_heute or []) else None
                    else:
                        self._pause = F if F != (self._pause_heute or []) else None
                self._regeln_fertig, self._AB = True, None
                return await self.async_step_abschluss()
        return self.async_show_form(step_id='regeln', data_schema=mit_eingabe(vol.Schema(regeln_schema(L, ZF)), fehler, user_input), errors=fehler,
                                    description_placeholders={'pruefen': ('**Bitte pr\u00fcfen:**\n' + '\n'.join('- ' + x for x in saetze) + '\n\n') if saetze else '', 'regeln': regeln_hilfe(L, ZF)})

    async def async_step_abschluss(self, user_input=None) -> ConfigFlowResult:
        if user_input is None and self._AB is None and not self._regeln_fertig and self._teil is None and await self._regeln_da():   # HAUS_REGELN_V1
            return await self.async_step_regeln()
        if self._AB is None:
            self._z_norm()   # RICHTUNG_V1: der Abschluss rechnet mit dem gedrehten Wert
            st_ = await _standort_holen(self.hass)
            self._app_ger = _rekonf.app_geraete(st_)   # GERAET_NAME_V1
            self._hk_heil = _hk_stellt(st_) if st_.get('ok') else self._hk_heil
            self._live = st_ if self._rekonf is not None and st_.get('ok') else {}   # WIE_HEUTE_V1: was die App gerade schaltet, auch wenn schon ein Entwurf wartet
            self._entwurf = self._bauen([])
            try:
                self._AB = await self.hass.async_add_executor_job(rechne_abschluss, self._Z, _MitGeraeten(self._entwurf, self._G))
            except Exception as x:   # noqa: BLE001
                return self.async_abort(reason='rechenfehler', description_placeholders={'fehler': '%s: %s' % (type(x).__name__, _kern._maske(x)[:200])})
            self._hinweise = []
            for h in self._AB['vorzeichen']:
                k_ = schluessel_zu(self._KAT, h['ding'], h['feld'])
                if k_ is not None and k_ in ((self._stand or {}).get('umkehren') or {}) and self._stand['umkehren'][k_] == self._wahl.get(k_):   # HINWEIS_KLAR_V1: derselbe Sensor ist schon gedreht, das bleibt beim \u00dcbernehmen so
                    continue
                n_ = hinweis_frage(_kern.anzeige(self._KAT, k_ or '%s/%s' % (h['ding'], h['feld'])), h, any(o['value'].startswith('umkehren:') for o in self._optionen(h))) or '%s %+d W: %s' % (_kern.anzeige(self._KAT, k_ or '%s/%s' % (h['ding'], h['feld'])), h['wert_w'], _kern.klartext(self._KAT, h['text']))   # V9
                self._hinweise.append((n_, h))
        if user_input is not None:
            if any(user_input.get(n_) not in [o['value'] for o in self._optionen(h)] for n_, h in self._hinweise):   # erst alle Antworten, dann gilt eine davon
                return self._abschluss_form({'base': 'vorzeichen'})
            umk = sorted({w.split(':', 1)[1] for w in (user_input[n_] for n_, _h in self._hinweise) if w.startswith('umkehren:')})
            for k_ in [k_ for k_ in umk if k_ in _kern.RICHTUNG]:   # RICHTUNG_V1: als Umrechnung, nie als umkehren
                umk.remove(k_)
                for e_ in self._richtung_q(k_):
                    self._dreh[(k_, e_)] = {'um': not (self._dreh.get((k_, e_)) or {}).get('um'), 'grund': 'mensch'}
            entwurf = self._bauen(umk)
            text = _kern.bericht(self._E, self._AB, self._KAT, entwurf, self._offen()) + self._antworten_text(entwurf)   # V13: mit den Hinweisen des Abschlusses
            try:
                aus = await self.hass.async_add_executor_job(schreiben, self.hass.config.path(), entwurf, text)
            except Exception as x:   # noqa: BLE001
                return self.async_abort(reason='schreibfehler', description_placeholders={'fehler': '%s: %s' % (type(x).__name__, _kern._maske(x)[:200])})
            from . import helfer as _helfer
            await _helfer.wegraeumen(self.hass, entwurf=entwurf)   # HELFER_WEG_V1: zurueckgeblaettert und dann doch einen vorhandenen Wert genommen
            if self.source == SOURCE_RECONFIGURE and self._evcc_url:   # EVCC_DIREKT_V1: erst jetzt, das l\u00e4dt die Integration neu
                e_ = self._get_reconfigure_entry()
                self.hass.config_entries.async_update_entry(e_, options=self._evcc_merken(e_.options))
            if self._live.get('fest') is True:   # FEST_V1
                return self.async_abort(reason='entwurf_fest')
            if self.source == SOURCE_RECONFIGURE:   # REKONF_V1: nur der Entwurf -- der Eintrag bleibt (seine Daten tragen den Standort nicht), kein Neuladen
                return self.async_abort(reason='entwurf_geschrieben', description_placeholders={'dinge': str(len(entwurf['dinge']))})
            return self.async_create_entry(title='DEWO Energiesteuerung', data={
                'entwurf': os.path.join(ORDNER, DATEI_ENTWURF), 'bericht': os.path.join(ORDNER, DATEI_BERICHT), 'um': time.strftime('%Y-%m-%d %H:%M:%S'),
                'version': INTEGRATION_VERSION, 'dinge': len(entwurf['dinge']), 'umkehren': len(entwurf.get('umkehren') or [])}, options=self._evcc_merken({}))
        return self._abschluss_form({})

    def _optionen(self, h):
        """je Vorzeichen-Hinweis die Antworten: Umkehren je in Frage kommender Rolle (Knoten: Netz ODER Wechselrichter -- Zweitpruefer e2311a), So lassen."""
        if h['ding'] == 'netz' and h['feld'] == 'w' and 'Knoten' in str(h.get('text')):
            kand = [('Netz umkehren', schluessel_zu(self._KAT, 'netz', 'w')), ('Wechselrichter umkehren', schluessel_zu(self._KAT, 'pv', 'ac_w'))]
        else:
            kand = [('Umkehren', schluessel_zu(self._KAT, h['ding'], h['feld']))]
        return [selector.SelectOptionDict(value='umkehren:' + s, label=t) for t, s in kand if s and (s in _kern._A().UMKEHREN_FREI or (_kern.RICHTUNG_FRAGE and s in _kern.RICHTUNG and self._richtung_q(s)))] + [selector.SelectOptionDict(value='so_lassen', label='So lassen')]   # UMKEHREN_V1: nur, was der Standort heute umkehren darf (basis.anlage.UMKEHREN_FREI)

    def _preis_satz(self):
        """BOERSE_V1: was die Angaben zum B\u00f6rsenpreis ergeben (None ohne sie)."""
        return _kern.preis_text(self._preis_lage(), self._preis['art'], self._preis['zusatz']) if self._preis is not None else None

    def _ohne_ort(self):
        """ORT_FEHLT_V1 (27.12.2026, Durchgang ohne Vorwissen): die Uebersicht nannte den fehlenden Ort, der Abschluss nicht. Wie ortVon in einrichten.js: 0/0 heisst nicht eingetragen."""
        return not ort_da(self.hass)

    def _luecken(self):
        """FEHLT_OBEN_V1 (22.12.2026, Pruefer): was der App zum Rechnen fehlt oder was sie nur annimmt -> [Satz]; der Abschluss nennt es zuerst."""
        L = []
        if not self._dach and _kern.dach_gefragt(self._KAT, self._antw, self._wahl, self._z_dach()) and not any(k.endswith('_kwp') and w for k, w in self._angabe.items()):
            L.append('Es fehlt: **Solar-Prognose**. ' + _kern.DACH_LUECKE)
        if self._ohne_ort():
            L.append('Es fehlt: **Ort f\u00fcr Wetter und Sonne**. Ohne ihn fehl%s. Trag ihn in Home Assistant unter Einstellungen \u2192 System \u2192 Allgemein ein, die App nimmt ihn dann von selbst.' % (
                't der App das Wetter' if self._prognose is not None and self._prognose['art'] != 'app' else 'en der App Wetter und Solar-Prognose'))
        if self._preis_satz() == _kern.PREIS_LUECKE:
            L.append('Es fehlt: **Aufschlag auf den B\u00f6rsenpreis**. ' + _kern.PREIS_LUECKE)
        an_ = [_kern.angabe_wert(self._KAT, *k.split('.', 1), w) for k, w in sorted(self._angenommen.items()) if self._angabe.get(k, w if k.startswith('hausakku.') else None) == w and (tuple(k.split('.', 1)) in _kern.ANGABEN_ANNAHME or k.startswith('hausakku.'))]   # ANNAHME_V1; Leser 25.12.: "Alles Wichtige ist da", und danach fehlte die Leistung des Hausakkus
        an_ += [x for x in self._angaben_offen(self._entwurf) if x not in an_]
        L += ['Es fehlt: **%s** \u2013 %s. Nachtragen kannst du es unter \u201eAngaben zum Haus\u201c.' % (q['wahl'][0].rstrip('?') if q.get('wahl') else _kern._angabe_teile(q)[0].rstrip('?'), q['folge']) for q in self._pflicht_leer(self._entwurf)]
        if an_:
            L.append('Vorerst angenommen: **%s**. Trag die richtigen Zahlen bitte unter \u201eAngaben zum Haus\u201c nach, sobald du sie kennst.' % ', '.join(an_))
        return L

    def _norm_lebt(self, befund):
        """NORM_LEBT_V1 (22.12.2026, Leser: "liefert keinen Wert" bei einem Wert, den die App selbst bildet): geht es in diesem Befund um einen umgerechneten Wert, den Home
        Assistant nie kennt, und haben seine Quellen einen Wert? Dann ist es kein Befund."""
        m = re.search(r'sensor\.es_norm_\w+', str(befund))
        lebt = lambda e: str((self._Z.get(e) or {}).get('state')) not in ('None', 'unknown', 'unavailable', '')
        f = ((self._entwurf or {}).get('normierung') or {}).get(re.sub(r'\[\d+\]$', '', str(befund).split(':', 1)[0])) or {}
        Q = [f['quelle']] if f.get('quelle') else f.get('summe') or []
        return bool(m) and (lebt(m.group(0)) or bool(Q) and all(isinstance(q, str) and (q.startswith('sensor.es_') or lebt(q)) for q in Q))   # was die App selbst holt (Boersenpreis), gibt es erst nach dem Uebernehmen

    def _folge(self, k):
        """kern.fehlt_folge, au\u00dfer wo die App den Stellweg \u00fcber ein eigenes Ger\u00e4t stellt: das braucht die Werte der Heizkurve nicht (HEIZKURVE_AUS_V1, Gegenleser H1)."""
        a = self._KAT['eintraege'][k].get('adapter')
        if a in HK_GERAET and a in (self._live.get('geraet_heil') or ()) and (((self._entwurf or {}).get('stellwege') or {}).get(a) or (self._live.get('steller') or {}).get(a)) == 'ha_profil':
            return HK_GERAET[a]
        return _kern.fehlt_folge(self._KAT, k)

    def _helfer_frei(self):
        """HELFER_SAGEN_V1: beim Neu konfigurieren faellt ein Wert weg, den ein Helfer dieser Einrichtung bildet: sagen, dass der Helfer stehen bleibt."""
        from . import helfer as _helfer
        da = {x for k in self._wahl for x in _kern.richtung_quellen(self._wahl.get(k), self._norm_form.get(k))}
        t = _helfer.frei_satz(self.hass, [x for k, w in (self._heute_wahl() or {}).items() for x in _kern.richtung_quellen(w, ((self._stand or {}).get('normierung') or {}).get(k))], da)
        return [t] if t else []

    def _abschluss_form(self, fehler):
        S = {}
        for n_, _h in self._hinweise:
            O_ = self._optionen(_h); v_ = O_[0]['value'] if str(_h.get('text')).startswith(HINWEIS_WP) and O_[0]['value'] != 'so_lassen' else None   # HINWEIS_KLAR_V1: eine laufende W\u00e4rmepumpe verbraucht immer Strom
            S[vol.Optional(n_, description={'suggested_value': v_} if v_ else None)] = selector.SelectSelector(selector.SelectSelectorConfig(options=O_, mode=selector.SelectSelectorMode.LIST))
        AB, E = self._AB, self._entwurf
        wh_ = _kern.wie_heute(self._KAT, E, self._live.get('steller'), {a_: (self._live.get('griffe') or {}).get(p_) for a_, p_ in _kern.GRIFF_PLATZ.items()})   # WIE_HEUTE_V1: dort beh\u00e4lt die App ihr Ger\u00e4t, der Entwurf allein wei\u00df davon nichts
        AB = dict(AB, pruefe=[x for x in AB['pruefe'] if not ('zwei Steller' in x and any(x.startswith('Stellweg %s: Steller ha_profil' % a_) for a_ in self._live.get('geraet_heil') or ()))] + self._zweimal())
        wh_ = wh_ - set(self._live['nicht_scharf']) if isinstance(self._live.get('nicht_scharf'), list) else set()   # ohne bestandenen Schalt-Test schaltet dort heute noch nichts; eine \u00e4ltere App sagt es nicht
        nr = sum(len(d['rollen']) for d in E['dinge'])
        K = self._KAT['eintraege']
        zus = '%d Teile im Haus \u00b7 %d Werte aus Home Assistant' % (len(E['dinge']), nr) + ''.join('\n- %s **%s**' % (_kern.anzeige(self._KAT, k).split('?', 1)[0] + '?', wert_anzeige(self._KAT, k, v).split(' \u2013 dann in den billigsten' if self._antw.get('hb.vertrag') == 'fest' else '\0', 1)[0])
                                                                                                      for k, v in sorted(_kern.ziele_sichtbar(E).items()))   # V9; ABSCHLUSS_KURZ_V1: WP-Ziele nur mit WP; ABSCHLUSS_KNAPP_V1
        weg_ = [k for k in E.get('fehlt_hier') or [] if (k == 'netz.w' or (k,) in self._bestaetigt) and k not in {x for x in self._gibt_nicht if x != 'netz.w'}]   # LEER_KLAR_V1 (22.12.2026): ein leer gelassener Pflichtwert heisst nie "alles da"
        lu_, leer_ = self._luecken(), self._pflicht_leer(E)   # FEHLT_OBEN_V1; was dort fehlt, steht darunter nicht noch einmal
        pr = ([] if (weg_ or lu_ or self._groessen_offen(E) or self._offen_antworten()) and not AB['pruefe'] else ['Pr\u00fcfung: alles Wichtige ist da.' if not AB['pruefe'] else 'Noch offen (%d):' % len(AB['pruefe'])]) + ['Es fehlt: **%s**. %s' % (_kern.anzeige(self._KAT, k), self._folge(k)) for k in weg_] + lu_   # ABSCHLUSS_KLAR_V1
        schwer = lambda x: 0 if ('keine Zuordnung' in x or x.startswith('Baustein') or 'dieselbe Entity' in x) else 1   # V8 (Pruefer Gegner Nacht 9): die schweren zuerst
        pb = sorted(AB['pruefe'], key=schwer)
        pr += ['- %s' % _kern.klartext(self._KAT, x).replace(': keine Zuordnung', ': nicht zugeordnet') for x in pb[:8]] + (['- \u2026 und %d weitere' % (len(pb) - 8)] if len(pb) > 8 else [])   # V9: Kennungen als Text
        lv = AB['live']
        lr = [x for x in lv['befunde'] if (K.get(re.sub(r'\[\d+\]$', '', str(x).split(':', 1)[0])) or {}).get('gruppe') == 'rolle']   # Zweitpruefer e2711a: Listen-Rollen melden als schluessel[i]   # V9: nur die Werte des Standorts; was die Steuerung selbst anlegt, zaehlt nur
        neu_ = [x for x in lr if any(e_ in str(x) for e_ in self._helfer_neu)]   # ABSCHLUSS_KLAR_V1: eben angelegte Helfer liefern erst ab dem naechsten Messwert -- kein Befund
        lr = [x for x in lr if x not in neu_]
        lr = [x for x in lr if not self._norm_lebt(x) and not any(e_ in str(x) for e_ in _kern.PROGNOSE_EIGEN)]   # ABSCHLUSS_KNAPP_V1: was die App selbst rechnet, gibt es in Home Assistant nie -- kein Befund
        bl_ = self._bleibt()
        lr = [x for x in lr if not any(re.search(r'(?<![\w.])%s(?!\w)' % re.escape(e_), str(x)) for _n, e_ in bl_)]   # HEUTE_BLEIBT_V1: steht gleich darunter, mit dem Weg
        gt_ = self._griff_still()
        if (lr or bl_ or gt_) and not AB['pruefe'] and pr[:1] == ['Pr\u00fcfung: alles Wichtige ist da.']:   # KURZ_EHRLICH_V1
            pr.pop(0)
        if bl_:
            pr.append('Home Assistant kennt gerade nicht: %s. Der Entwurf l\u00e4sst es, wie es heute eingerichtet ist. Gibt es etwas davon nicht mehr, w\u00e4hle unter \u201eSensor austauschen\u201c den neuen.' % (
                ', '.join('%s (%s)' % x for x in bl_[:8]) + (' und %d weitere' % (len(bl_) - 8) if len(bl_) > 8 else '')))
        if gt_:
            pr.append('Dar\u00fcber schaltet die App, und Home Assistant erreicht es gerade nicht: %s. Bis es wieder da ist, schaltet dort nichts.' % ', '.join(gt_))
        pr.append(('Alle anderen Werte liefern gerade.' if bl_ or gt_ else 'Alle gew\u00e4hlten Werte liefern gerade.') if not lr else '1 gew\u00e4hlter Wert liefert gerade nichts:' if len(lr) == 1 else '%d gew\u00e4hlte Werte liefern gerade nichts:' % len(lr))
        pr += ['- %s' % _kern.klartext(self._KAT, x).replace(' ist unavailable', ' liefert keinen Wert').replace(' ist unknown', ' liefert keinen Wert') for x in lr[:8]]   # V9 (Pruefer Laie)
        pr += ['- %s' % _kern.klartext(self._KAT, x).replace(' ist unavailable', ' ist eben neu angelegt \u2013 Werte ab dem n\u00e4chsten Messwert').replace(' ist unknown', ' ist eben neu angelegt \u2013 Werte ab dem n\u00e4chsten Messwert') for x in neu_]
        # ABSCHLUSS_KLAR_V1: die Werte, die die Steuerung selbst anlegt, verlangen nichts vom Menschen -- keine Zeile mehr (Ueberwachung meldet nur, was faul ist)
        vz = ('Messrichtung pr\u00fcfen: je Hinweis Umkehren oder So lassen (Umkehren nur, wo die App den Wert \u00fcberall umkehrt).' if self._hinweise else 'Messrichtung: alle Werte zeigen in die erwartete Richtung.')   # V9 (Pruefer Laie)
        ri_, klar_ = _kern.richtung_text({k: [dict(self._dreh.get((k, e)) or {}, name=_anzeige(self._Z, e)) for e in d['q']] for k, d in self._richtung_d().items()})   # RICHTUNG_V1
        if ri_:
            vz = (vz if self._hinweise or klar_ else 'Messrichtung:') + ' ' + ' '.join(ri_)
        hp_, hp_gut = _kern.haus_probe(self._KAT, E, self._Z)   # HAUS_PROBE_V1
        if not hp_gut:
            pr = [x for x in pr if x != 'Pr\u00fcfung: alles Wichtige ist da.'] + ['**Bitte pr\u00fcfen:** ' + hp_]
        elif hp_:
            vz += ' ' + hp_
        # zuerst, was heute laeuft und mit diesem Entwurf wegfiele, dann, was noch nicht stellt oder nicht geplant wird
        bo_ = _kern.baustein_offen_text(self._KAT, self._antw, self._wahl, self._fehlt(), (self._stand or {}).get('steller'))
        hs_ = (self._stand or {}).get('steller')
        gs_ = set(_kern.baustein_offen(self._KAT, self._antw, self._wahl, self._fehlt())) | {a_ for a_ in self._live.get('geraet_heil') or () if a_ not in (E.get('stellwege') or {})}   # was die App \u00fcber ihr eigenes Ger\u00e4t stellt und der Entwurf nicht nennt, bleibt
        hw = bo_ + _kern.steller_weg_text(self._KAT, self._entwurf, hs_, gs_) + _kern.netzladen_text(self._entwurf, self._antw) + _kern.netzladen_evcc_text(self._entwurf, self._antw) + _kern.evcc_vorrang_text(self._KAT, self._entwurf, self._antw) + self._weg_text() + _kern.plaetze_weg_text(
            self._KAT, self._antw, self._wahl, self._fehlt()) + _kern.baum_luecken(self._antw) + [x for x in [self._preis_satz()] if x not in (None, _kern.PREIS_LUECKE)] + _kern.zeiten_text(self._entwurf) + _kern.norm_wahl_text(self._KAT, self._norm_genutzt()) + self._helfer_frei() + self._still_text() + _kern.abschluss_text(self._KAT, E, AB.get('evcc') or (), [q for q in self._offen() if q not in leer_], True, wh_)   # V13: wer stellt, Angaben, was fehlt, Vorlagen ohne, evcc -- kein Befund; BAUM_V2: was noch nicht geplant wird
        if bo_:   # dort steht schon, was dem Schaltweg noch fehlt
            hw = [x for x in hw if x != _kern.NICHTS_SCHALTET]
        faellt = _kern.steller_weg_text(self._KAT, self._entwurf, hs_, gs_) + self._weg_text()
        fe_ = [_kern.anzeige(self._KAT, k) for k in weg_] + [m.group(1) for x in lu_ for m in [re.match(r'Es fehlt: \*\*(.+?)\*\*', x)] if m]   # DREI_ZEILEN_V1 (22.12.2026, Nutzer: Abschlusstext zu viel)
        an_ = [m.group(1) for x in lu_ for m in [re.match(r'Vorerst angenommen: \*\*(.+?)\*\*', x)] if m]
        an_ += self._groessen_offen(E)
        nz_ = _kern.netzladen_text(self._entwurf, self._antw)
        n_ = len(AB['pruefe']) + len(bo_) + len(nz_)
        weg_n = _kern.plaetze_weg_namen(self._KAT, self._antw, self._wahl, self._fehlt())   # KURZ_EHRLICH_V1 (Zweitpr\u00fcfer): was nicht mitplant, was gerade nichts liefert und der leere Verbrauch stehen auch oben
        tot_ = len(lr) + len(bl_)
        kw_ = next((d.get('kennwerte') or {} for d in E['dinge'] if d.get('platz') == 'netz'), {})
        ohne_v = self._rekonf is None and not {'jahresverbrauch_kwh', 'grundlast_w'} & set(kw_)
        kurz = ['Deine Anlage ist eingetragen. Die App liest daf\u00fcr %d Werte aus Home Assistant.' % nr if self._rekonf is None else 'Deine Antworten sind gespeichert.']
        kurz.append(' '.join((['Es fehlt noch: **%s**%s.' % (', '.join(fe_ if len(fe_) < 5 else fe_[:3]), '' if len(fe_) < 5 else ' und %d weitere Angaben, siehe Einzelheiten' % (len(fe_) - 3))] if fe_ else []) + (['Vorerst angenommen: **%s**. \u00c4ndern kannst du das nach dem \u00dcbernehmen unter \u201eAngaben zum Haus\u201c.' % ', '.join(an_)] if an_ else []) + (
            ['Ohne Messwert nicht im Plan: **%s**.' % ', '.join(weg_n)] if weg_n else []) + (
            ['%s gerade nichts, siehe Einzelheiten.' % ('Ein gew\u00e4hlter Wert liefert' if tot_ == 1 else '%d gew\u00e4hlte Werte liefern' % tot_)] if tot_ else []) + (
            ['Ohne deinen Stromverbrauch plant die App erst nach ein paar Tagen.'] if ohne_v else []) + (
            [] if hp_gut else ['**Bitte pr\u00fcfen:** ' + hp_]) + (
            ['%s noch offen, siehe Einzelheiten.' % ('Ein Punkt ist' if n_ == 1 else '%d Punkte sind' % n_)] if n_ else []) + (
            (['**Achtung:** Etwas, das heute l\u00e4uft, f\u00e4llt damit weg. Was genau, steht vor dem \u00dcbernehmen da.'] if self._rekonf is not None else ['Ein Wert z\u00e4hlt nur an einer Stelle, siehe Einzelheiten.']) if faellt else [])) or ('' if self._offen_antworten() else 'Alles Wichtige ist da.'))
        if self._evcc_url and not self._evcc_z:   # EVCC_DIREKT_V1
            kurz.append('**evcc hat nicht geantwortet, darum fehlt dein Auto noch im Plan.** L\u00e4uft evcc wieder, geh unter \u201eTeil hinzuf\u00fcgen oder \u00e4ndern\u201c noch einmal durch \u201e%s\u201c.' % next(t[1] for t in _kern.HB_TEILE if t[0] == 'hb.strom'))
        elif self._ohne_evcc_laden():   # AUTO_EVCC_V1
            kurz.append('**Das Laden deines Autos steuert die App nicht.** Daf\xfcr brauchst du evcc ([Anleitung](%s)). L\xe4uft es, trag es unter \u201eAnlage \xe4ndern\u201c bei \u201eevcc direkt verbinden\u201c ein und w\u00e4hle danach unter \u201eTeil hinzuf\u00fcgen oder \u00e4ndern\u201c, was in den Plan kommt.' % EVCC_LINKS['anleitung'])
        kurz += self._danach()
        if self._live.get('fest') is True:   # FEST_V1
            kurz.append('**Nur zum Ansehen:** Womit die App arbeitet, legt bei dir eine Datei auf deinem Rechner fest. Die App \u00e4ndert sie nie, es bleibt also alles, wie es ist.')
        else:
            kurz.append(('Bitte beantworte noch, was unten gefragt wird. Danach' if self._hinweise else 'Danach') + ' kommt **\u00dcbernehmen**. Erst dann arbeitet die App damit.')
        return self.async_show_form(step_id='abschluss', data_schema=vol.Schema(S), errors=fehler, description_placeholders={
            'kurz': '\n\n'.join(x for x in kurz if x), 'zusammenfassung': zus, 'pruefung': '\n'.join(pr), 'hinweise': '\n'.join('- %s' % x for x in hw), 'vorzeichen': vz})

    def _danach(self):
        """DANACH_V1 (23.12.2026, Leser: "meine Warmwasser-Waermepumpe ist weg"): was erst nach der Einrichtung unter "Geraete" eingerichtet wird -> [Satz]; nur bei der Ersteinrichtung."""
        if self._rekonf is not None or not _kern.hb_da(self._antw):
            return []
        a, L = _kern.hb_standort(self._antw)[0], []
        if _kern.hb_standort(self._antw)[2]['geraete']:
            L.append('die Warmwasser-W\u00e4rmepumpe')
        if a.get('stab_regelt') == 'app':
            L.append('der Heizstab' if {'puffer', 'boiler', 'wo'} & set(a.get('stab') or ()) else 'der Elektroboiler')
        O = self._offen_antworten()
        return (['**Noch zu kl\u00e4ren:** %s Wei\u00dft du es, beantworte es unter \u201eTeil hinzuf\u00fcgen oder \u00e4ndern\u201c.' % ' '.join(O)] if O else []) + (
            ['**Danach noch unter \u201eGer\u00e4te\u201c einrichten:** %s.' % ', '.join(L)] if L else [])

    def _offen_antworten(self):
        """OFFEN_BLEIBT_V1 (30.12.2026): "Wei\u00df ich nicht" stand nur einmal unter dem Bild; am Ende hie\u00df es "Alles Wichtige ist da", und die Heizung fehlte im Plan -> [Satz]; nur bei der Ersteinrichtung."""
        return [_kern.hausbild().OFFEN[k] for k in _kern.hb_standort(self._antw)[1]['offen']] if self._rekonf is None and _kern.hb_da(self._antw) else []

    def _groessen_offen(self, E):
        """GROESSE_GENANNT_V1 (23.12.2026, Leser: die Speichergr\u00f6\u00dfe blieb leer und stand am Ende nirgends): womit der Plan rechnet, solange die Gr\u00f6\u00dfe fehlt -> [Text]; nur bei der Ersteinrichtung."""
        if self._rekonf is not None:
            return []
        D = {d.get('platz'): d.get('kennwerte') or {} for d in E['dinge']}
        return ['%s mit %d Litern' % (n, l) for p, n, l in (('puffer', 'Pufferspeicher', _kern.HB_PUFFER_L), ('warmwasser', 'Warmwasserspeicher', _kern.ww_liter(D))) if p in D and (D[p].get('volumen_l') is None or p == 'puffer' and D[p]['volumen_l'] == _kern.HB_PUFFER_L and self._angabe.get('puffer.volumen_l') is None)]

    def _erste(self):
        """OFFEN_GENANNT_V1: Ersteinrichtung, auch wenn ihr erster Entwurf noch auf das \u00dcbernehmen wartet und wieder ge\u00f6ffnet wird."""
        return self._rekonf is None or self._rekonf.get('quelle') == 'entwurf' and not self._rekonf.get('laeuft')

    def _angaben_offen(self, E):
        """OFFEN_GENANNT_V1 (27.12.2026, Laien-Durchgang: "Alles Wichtige ist da", und die Uebersicht sagte gleich danach "Angabe fehlt"): was die Uebersicht nach dem Uebernehmen als
        angenommen zeigt (einrichten._haus), nennt schon der Abschluss -> [Text]; nur bei der Ersteinrichtung. Den Pufferspeicher nennt _groessen_offen."""
        if not self._erste():
            return []
        KW, L = {d.get('platz'): d.get('kennwerte') or {} for d in E['dinge']}, []
        for k, w in sorted((E.get('antworten') or {}).items()):
            p, _p, n = k[len(_kern.ANNAHME_VOR):].partition('.')
            if k.startswith(_kern.ANNAHME_VOR) and (p, n) not in (('netz', 'jahresverbrauch_kwh'), ('puffer', 'volumen_l')) and (KW.get(p) or {}).get(n) is not None:
                L.append(_kern.angabe_wert(self._KAT, p, n, KW[p][n]))
        return L

    def _pflicht_leer(self, E):
        """OFFEN_GENANNT_V1: Pflichtangaben, die leer geblieben sind -> [Angabe aus kern.angaben], dieselbe Regel wie in der Uebersicht (einrichten._haus); nur bei der Ersteinrichtung.
        Speichergroessen nennt _groessen_offen, der Verbrauch hat seinen eigenen Satz."""
        if not self._erste():
            return []
        KW, L = {d.get('platz'): d.get('kennwerte') or {} for d in E['dinge']}, []
        for q in self._offen():
            k = (q['platz'], q['kennwert'])
            if (k[0] in KW and KW[k[0]].get(k[1]) is None and k[1] not in ('volumen_l', 'pv_wr_kw') and k not in (('netz', 'jahresverbrauch_kwh'), _kern.VERBRAUCH) and not (k in _kern.ANGABEN_NUR_DE and mwst_vor(self.hass) is None)
                    and _kern.angabe_pflicht(q, self._antw, self._wahl)):
                L.append(q)
        return L

    def verbundene(self):
        """VERBUNDEN_V1 (23.12.2026, Leser: "17 Werte? Ich habe vier gesehen."): jeder verbundene Sensor mit Namen und Wert von jetzt, dazu die Dachflaechen -> [Zeile] fuer die Einzelheiten."""
        L = []
        for d in (self._entwurf or {}).get('dinge') or ():
            for feld, w in sorted((d.get('rollen') or {}).items()):
                k = schluessel_zu(self._KAT, d.get('platz'), feld)
                E_ = [e for e in (w if isinstance(w, list) else [w]) if isinstance(e, str)]
                if k and E_:
                    N_ = ((self._entwurf or {}).get('normierung') or {}).get(k) or {}
                    Q_ = [q for q in ([N_['quelle']] if N_.get('quelle') else N_.get('summe') or []) if isinstance(q, str)]   # umgerechnet: der Sensor, den der Mensch gewaehlt hat
                    E_ = Q_ if Q_ and all(e.startswith(('sensor.es_', 'binary_sensor.es_')) for e in E_) else E_
                    L.append('- %s: %s' % (_kern.anzeige(self._KAT, k), ', '.join('von der App berechnet' if '.es_' in e else _anzeige(self._Z, e) for e in E_)))
        A = self._angabe
        P_ = {k[3:]: w for k, w in A.items() if k.startswith('pv.')}
        W_ = _kern.wr_lesen(self._KAT, P_)
        for i in range(1, 7):
            v = [A.get('pv.dach%d_%s' % (i, x)) for x in ('kwp', 'neigung_grad', 'richtung_grad')]
            if v[0]:
                L.append('- %s: %s' % (_kern.dach_heisst({'name': A.get('pv.dach%d_name' % i)}, i), ', '.join(t % _kern._zahl_text(x) for t, x in zip(('%s kWp', 'Neigung %s Grad', 'Richtung %s Grad'), v) if isinstance(x, (int, float))) + (', ' + _kern.wr_heisst(W_, P_['dach%d_wr' % i]) if P_.get('dach%d_wr' % i) in W_ else '')))
        L += ['- %s: %s' % (_kern.wr_heisst(W_, n), _kern.wr_text(W_, _kern.dach_lesen(self._KAT, P_), n)) for n in W_]   # PV_WR_V1
        return L

    def _antworten_text(self, entwurf):
        K = self._KAT['eintraege']
        O = {o['rolle']: o['entity'] for o in self._E['ohne_frage']}
        F = {f['rolle']: f['vorbelegung'] for f in self._E['fragen'] if f.get('rolle')}
        L = ['', '5 ANTWORTEN (%s)' % INTEGRATION_VERSION]
        L.append('  Baum: %s' % ', '.join('%s=%s' % (k, w) for k, w in self._antw.items()))
        L.append('  Geraete: %d gewaehlt (%d am Platz), schaltbar %d: %s' % (len(self._verbr), sum(1 for v in self._verbr if v.get('platz')), len(self._schalt),
                                                                              ', '.join(sorted(self._schalt)) or '-'))
        geaendert = [k for k in sorted(self._wahl) if self._wahl[k] != O.get(k, F.get(k))]
        L.append('  Rollen gegen den Vorschlag geaendert: %d' % len(geaendert))
        L += ['    %s = %s' % (k, json.dumps(self._wahl[k], ensure_ascii=True)) for k in geaendert if k in K]
        L.append('  umkehren: %s' % ', '.join(entwurf.get('umkehren') or []) or '-')
        L.append('  Angaben: %s' % (', '.join('%s=%s' % (k, json.dumps(w)) for k, w in sorted(self._angabe.items())) or '-'))   # V13
        L.append('  stellen (Einstellung am Geraet): %d' % len(self._stellen))   # STELLEN_FRAGE_V1
        L.append('  stellwege: %s . ohne_vorlage: %d' % (json.dumps(entwurf.get('stellwege') or {}, sort_keys=True), len(entwurf.get('ohne_vorlage') or [])))
        return '\n'.join(L) + '\n'
