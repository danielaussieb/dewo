# -*- coding: ascii -*-
"""geraet_flow.py -- GERAET_WAHL_V2 (22.12.2026, Nutzer 06:42 am eigenen Geschirrspueler: der Messwert war nicht zu finden, das Geraet war schon da), je
Regel eine Marke im Code: GERAET_WAHL_V1/V2 (erst das Geraet aus Home Assistant, passende Messwerte und Schalter vorgeschlagen, Name und Raum zaehlen),
GERAET_AN_V1 (gibt es das Geraet schon, wird es erweitert statt verdoppelt), GERAET_GENAU_V1, NAME_FREI_V1, DOPPEL_V1 (nie zweimal dasselbe),
SCHALTER_FREI_V1 (ein Schalter, den schon etwas anderes stellt, ist ein Fehler), MODUS_BLEIBT_V1, WERTE_BLEIBEN_V1 (Zurueck verliert nichts),
STUFEN_V1, GEPLANT_FRAGEN_V1, FERNSTART_STATUS_V1, NACHEINANDER_V1 und GRUND_KLAR_V1 (jede Ablehnung sagt, was zu tun ist). Davor GERAET_UEBERNEHMEN_V1 (15.12.2026, Paket 13 Bau 2b, Vertrag BAU2B_V1 par. 0 E2/E3 und par. 6); GERAET_ASSISTENT_V1 (14.12.2026,
Paket 12, Bau 2 Teil 2a): der gefuehrte Assistent "Geraet hinzufuegen".

V2 GERAET_UEBERNEHMEN_V1 (manifest 1.15.0), je Wirkung ein Schalter im reinen Block (Rueckweg je eine Zeile sed ... False, alle drei False = 1.14.0):
  MODI        traegt die Vorlage modi [{id, text, hinweis, setzt: {pfad: wert}}] (katalog geraete_vorlagen.<id>.modi, generisch fuer jede Vorlage), fragt
              der Schritt ziel zuerst "Wie soll es geschaltet werden?"; die Vorgabe (vorgabe true, sonst der erste) gilt ab der Wahl der Vorlage. setzt
              wird auf den Vorschlag gelegt (und auf den Block); aendert der Wechsel die Fragen zum Schalten, kommt dieser Schritt noch einmal, sonst die
              Seite ziel mit den Vorschlaegen des Modus. Ziel einmal (GERAET_V2): dazu dauer_min, fertig_w, fertig_min, wenn der Vorschlag sie traegt.
  QUELLEN     GERAET_V2 im Schritt woraus (nur Schalter/Zahl): "Auch aus dem Akku bis ... %" (woraus.gern.akku_bis_pct) und "Auch aus dem Netz bis ...
              ct je kWh" (woraus.gern.netz_bis_ct), beide optional; leer = null (der Schluessel kommt nur in den Block, wenn er gefuellt ist oder
              schon dastand).
  UEBERNEHMEN der dritte Weg im Satz (nur Admin, nur mit Motor): POST /api/v1/standort {aktion: geraet_uebernehmen, id, geraet (fassung GERAET_V2),
              von} ueber gesicht.motor_befehl -- das Geraet kommt ins Overlay der App, nicht scharf; die id aus dem Namen, nie eine des Standorts,
              des Overlays oder des Zustands. Nur Entwurf speichern bleibt wie 1.14.0 (Vorgabe der Auswahl).
Der Assistent ist ein Mixin (AssistentMixin): GeraetFlow (Subentry) und die Optionen am Eintrag (optionen.py, "Werte aendern" eines Geraets aus der
App: vorbelegt mit seinem Block, Vorlage fest, im Satz nur Uebernehmen mit derselben id) nutzen dieselben Schritte.

V3 GERAET_WAHL_V1, GERAET_AN_V1 (22.12.2026, Echtfall des Nutzers: die Leistung seiner Steckdose nicht gefunden, der Geschirrspueler waere doppelt gewesen):
  RANG        jedes Feld mit einer Entity zeigt zuerst, was der Art nach passt und zum Namen gehoert (oder am selben Geraet in Home Assistant haengt), mit dem
              Wert jetzt; dahinter alles andere der Domain, Tippen findet alles. Vorbelegt nur, was allein in Frage kommt, und nur beim ersten Zeigen.
  VORHANDEN   kennt die App schon Geraete (gemessen oder gesteuert), fragt der Assistent zuerst, ob es eines davon ist. Ein gemessenes bekommt die App an
              denselben Eintrag (Name und Messung stehen schon da), ein gesteuertes geht zu "Werte aendern". Rueckweg: beide Schalter False.
  Wie geschaltet werden soll, fragt ein eigener Schritt (modus) VOR der Frage, womit.

Auftrag (Betreiber, Plan): "gefuehrt wie die Einrichtung -- Was will ich machen? Was soll damit passieren? Wie wird geregelt? Was will ich
erreichen? -- vorgeschlagen aus Erfahrung, individuell anpassbar". Fuenf Schritte, je Schritt eine Frage und ein Satz Erklaerung:
  1 user      Was ist es?                    -> eine Vorlage aus katalog.json geraete_vorlagen (der Vorschlag ist der volle Block) und der Name
  2 schalten  Womit wird es geschaltet, und woran sehe ich, dass es laeuft? -> Schalter bzw. Zahl in HA, Leistung, Leistungsmessung (W)
  3 ziel      Was soll es erreichen?         -> die Felder der ziel.art mit den Vorschlagswerten der Vorlage
  4 woraus    Woraus darf es laufen?         -> so weit der Block woraus es traegt (GERAET_V1 par. 2.4): Plan, PV-Ueberschuss, noetig, Budget, Rang
  5 schutz    Was soll nie passieren?        -> Mindestlauf, Pause, Starts, Zeitfenster, Freigabe-Schalter, Sperren
  satz        die Regel als EIN SATZ (basis/geraet_satz.py, Werte aus hass.states) -- bestaetigen oder zurueck zu einem Schritt.
Ein Schritt ohne Feld (z. B. Ziel der Waermepumpe) wird uebersprungen. Ein Wert, den die Vorlage als Verweis {entity, vorgabe} fuehrt, hat zwei
gekoppelte Felder: die Zahl und (optional) ein Regler in HA -- mit Regler wird er ein Verweis mit der Zahl als Rueckfall, ohne eine Zahl.

Eingebunden als Config-Subentry-Flow (Typ geraet, Knopf "Geraet hinzufuegen" am Eintrag; config_flow.async_get_supported_subentry_types).
Ergebnis: NUR die Datei /config/energiesteuerung/geraete_entwurf/<id>.json (entwurf_schreiben, neu angelegt, nie ueberschrieben) mit Marke
"entwurf": true und dem Block geraet (fassung GERAET_V1, stellweg null, ha_regel []). Der Flow endet mit einem Abbruch (geraet_entwurf): kein
Subentry, kein Eintrag geaendert, kein Dienst, kein Sensor, nichts scharf. Pruefen und Uebernehmen tut LXC 107 (einrichtung.py --geraet-entwurf).
Der Block zwischen den Marken "rein" ist ohne HA und ohne Datei (das Gate fuehrt ihn an Lagen aus).
"""
from __future__ import annotations

import asyncio
import copy
import hashlib
import json
import os
import re
import time

import voluptuous as vol

from homeassistant.config_entries import ConfigSubentryFlow, SubentryFlowResult
from homeassistant.helpers import selector

from homeassistant.exceptions import HomeAssistantError

from . import kacheln, kern as _kern, programm as _prog
from .basis import anlage as _anlage, geraet_satz as _satz
from .entwurf import INTEGRATION_VERSION, ziel_ordner
from .gesicht import ANZEIGE_DATEI, DOMAIN, LOGGER, PFAD_SCHARF, PFAD_STANDORT, VON_MAX, anzeige_lesen, katalog_lesen, motor_befehl, nutzer_name, schutz_befehl, standort_holen

SUBENTRY_TYP = 'geraet'
GERAETE_ORDNER = 'geraete_entwurf'   # unter /config/energiesteuerung -- der einzige Ort, an den dieser Assistent schreibt


# ---- GERAET_ASSISTENT_V1 rein
MARKE = 'GERAET_ASSISTENT_V1'
ENTWURF_FASSUNG = 'GERAET_ENTWURF_V1'
GERAET_FASSUNG = 'GERAET_V1'
SCHRITTE = ('user', 'heizart', 'modus', 'schalten', 'ziel', 'ww_speicher', 'ww_zeiten', 'ww_legio', 'woraus', 'schutz')
FRAGE = {'user': 'Was ist es?', 'heizart': 'Wie soll sie heizen?', 'modus': 'Wie soll es geschaltet werden?', 'schalten': 'Womit wird es geschaltet?', 'programm': 'Programm am Ger\u00e4t', 'ziel': 'Was soll es erreichen?',
         'ww_speicher': 'Dein Warmwasserspeicher', 'ww_zeiten': 'Wann ihr viel warmes Wasser braucht', 'ww_legio': 'Schutz gegen Legionellen', 'woraus': 'Woraus darf es laufen?',
         'schutz': 'Feineinstellungen'}
# GERAET_KURZ_V1 (22.12.2026, Klickprobe am Handy: sechs Seiten fuer eine Spuelmaschine): gefragt wird, was die App nicht wissen kann. Fuer diese beiden Seiten hat die Vorlage
# brauchbare Werte -- sie erscheinen nur, wenn dort etwas fehlt oder der Mensch sie auf der letzten Seite aufschlaegt. Beim Aendern steht gleich die Regel mit allen Seiten zur Wahl.
# Rueckweg: sed -i 's/^KURZ = True/KURZ = False/' geraet_flow.py (dann kommen wieder alle Seiten nacheinander)
KURZ = True
FEIN = ('woraus', 'schutz')
# ELEKTROHEIZUNG_V1 (27.12.2026, Ansage des Nutzers: eine Standardfunktion fuer jedes Haus, mit oder ohne Strommessung): ein Eintrag "Elektroheizung", drei Fragen, dahinter eine der drei Vorlagen
ELEKTRO = 'elektroheizung'
ELEKTRO_TEXT = 'Elektroheizung \u2013 Heizk\u00f6rper, Infrarot, Heizl\u00fcfter, Konvektor'
ELEKTRO_VORLAGE = {('raum', 'schalter'): 'stromheizung_raum', ('raum', 'thermostat'): 'stromheizung_thermostat', ('pv', 'schalter'): 'heizkoerper_elektrisch'}
H_WIE = 'Wie soll sie heizen?'
H_WIE_O = (('raum', 'Raum immer warm halten \u2013 wie ein Thermostat, heizt vor, wenn der Strom g\u00fcnstig ist'), ('pv', 'Nur mit PV-\u00dcberschuss \u2013 als Zusatz zu einer anderen Heizung, nach Raumtemperatur, Au\u00dfentemperatur oder beidem'))
H_WOMIT = 'Womit wird sie geschaltet?'
H_WOMIT_O = (('schalter', 'Steckdose oder Relais \u2013 zum Beispiel ein Shelly'), ('thermostat', 'Eigenes Thermostat in Home Assistant \u2013 die App gibt ihm die Temperatur vor'))
H_MISST = 'Wird ihr Strom gemessen?'
H_MISST_O = (('ja', 'Ja, es gibt einen Messwert'), ('nein', 'Nein, Leistung eintragen \u2013 die App rechnet mit Watt mal Laufzeit'))
H_FRAGE = 'Wann soll sie heizen?'
H_UNTER, H_UNTER_IMMER = 'Raum, Au\u00dfentemperatur oder beides.', 'Sie heizt wie ein Thermostat: an, wenn es zu kalt ist, und aus bei der Wunschtemperatur.'
H_NACH_RAUM = 'Nach der Raumtemperatur'
H_FUEHLER = 'F\u00fchler im Raum'
H_HYST = 'Schaltet wieder ein, wenn es so viel k\u00e4lter ist (Grad)'
H_DRAUSSEN = 'Nur wenn es drau\u00dfen kalt ist'
H_DRAUSSEN_C = 'Tagesmittel drau\u00dfen unter (\u00b0C)'
H_GRENZEN = {'draussen': (-10, 30), 'hyst': (0.1, 5)}   # draussen wie basis/anlage.py DRAUSSEN_C
H_HAUS = '_heizgrenze'   # die Heizgrenze des Hauses als Vorschlag, Marke an der Vorlage
NAME_MAX = 60
ID_MAX = 40
# NUR_SWITCH_V1 (Bau 3, 16.12.2026, Befund Chronik 58 par. 6): die Geraete der App schalten nur switch.* (GERAET_V1 par. 2.1, geraete_tabelle
# SCHALTER_DOMAINS) -- ein input_boolean als Schalter wuerde nie stellbar (Stellweg-Test: 'Entity ist kein Schalter (switch)'). Rueckweg: sed -i
# 's/^NUR_SWITCH = True/NUR_SWITCH = False/' geraet_flow.py (dann wie 1.15.1: switch und input_boolean).
NUR_SWITCH = True
DOM_SCHALTER = ['switch'] if NUR_SWITCH else ['switch', 'input_boolean']
DOM_ZAHL = ['number', 'input_number']
# BETRIEBSART_V1 (Paket 24): ein Geraet mit Betriebsarten (Warmwasser-WP: Waermepumpe, Heizstab) -- erst die Entity, dann je Stufe eine ihrer Betriebsarten
# aus der Liste, die Home Assistant fuer sie nennt (select/input_select: options, water_heater: operation_list). Rueckweg: sed -i 's/^BETRIEBSART = True/BETRIEBSART = False/' geraet_flow.py
BETRIEBSART = True
DOM_BETRIEBSART = ['select', 'input_select', 'water_heater']
BA_OPTIONEN_MAX = 30
BA_ENTITY = 'Betriebsart in Home Assistant (Auswahl oder Warmwasserbereiter)'
GEWAEHLT = 'Vorgew\u00e4hlt: %s. Passt das nicht? Tippen durchsucht alles.'   # GEWAEHLT_V1: das Feld selbst zeigt nur die Kennung
WAHL_LEER = 'Gibt es passende Vorschl\u00e4ge, stehen sie oben. Tippen durchsucht alles.'
BA_HINWEIS = ' Dr\u00fcck danach auf OK: Dann stehen seine Betriebsarten zur Wahl.'
BA_NORMAL = 'Gewohnte Betriebsart (gilt, wenn die App nichts schaltet)'
ECHT_WARM = {'speicher', 'puffer', 'warmwasser', 'wasser', 'tank', 'water', 'storage', 'vorlauf', 'rucklauf'}   # GEHAEUSE_V1: so (nach _glatt) heisst keine Elektronik
FUEHLER_SATZ = 'Temperatur-F\u00fchler: %s.'
BA_FEHLT = ' (nennt das Ger\u00e4t gerade nicht)'
BA_KEINE = '-'   # RUHE_AUSFALL_V1: eine freiwillige Stufe laesst sich wieder abwaehlen
BA_STUFE = {'wp': 'Betriebsart bei \u00dcberschuss (W\u00e4rmepumpe)', 'heizstab': 'Betriebsart bei viel \u00dcberschuss (mit Heizstab)'}
# LEISTUNG_V1 (21.12.2026, Katalog Vorlage heizstab_stufenlos): schalten.art leistung -- eine Zahl traegt die Leistung (W, kW oder %). Gefragt wird die
# Einheit nur, wenn die gewaehlte Zahl in Home Assistant keine davon nennt. BEZUG_V1: rechnet ein Geraet seinen eigenen Verbrauch heraus (ueberschuss
# bezug_zaehlt), folgen die Schwellen der Leistung, solange niemand sie von Hand geaendert hat (_schwellen_vorschlag).
LS_EINHEITEN = ('W', 'kW', '%')
LS_ENTITY = 'Leistung in Home Assistant (Zahl in W, kW oder %)'
LS_EINHEIT = 'In welcher Einheit steht die Zahl?'
LS_MAX = 'H\u00f6chste Leistung (W)'
LS_MIN = 'Kleinste Leistung, die es kann (W)'
DOM_REGLER = ['input_number', 'number', 'sensor']
DOM_FUEHLER = ['sensor']
DOM_THERMO = ['sensor', 'climate', 'water_heater']   # FUEHLER_KLIMA_V1: Raumthermostate, die ihre Messung nur als Zusatzangabe nennen
DOM_FREIGABE = ['input_boolean', 'switch']
_EID = re.compile(r'^[a-z][a-z0-9_]*\.[a-z0-9_]+\Z')
_ID = re.compile(r'^[a-z0-9_]{1,48}\Z')
_HHMM = re.compile(r'^([01]?[0-9]|2[0-3]):([0-5][0-9])(?::[0-5][0-9])?\Z')
_FENSTER = re.compile(r'^\s*([0-9]{1,2}:[0-9]{2})\s*-\s*([0-9]{1,2}:[0-9]{2})\s*\Z')
_UML = {'\u00e4': 'ae', '\u00f6': 'oe', '\u00fc': 'ue', '\u00df': 'ss', '\u00c4': 'ae', '\u00d6': 'oe', '\u00dc': 'ue'}
OPT = ' (optional)'
REGLER = ' \u2013 aus einem Regler in Home Assistant (optional)'
QUELLE = (('plan_ueberschuss', 'Wenn die App es f\u00fcr g\u00fcnstig h\u00e4lt und genug PV-\u00dcberschuss da ist'),
          ('ueberschuss', 'Nur mit PV-\u00dcberschuss, auch ohne Plan (nie aus dem Netz)'),
          ('plan', 'Wenn die App es f\u00fcr g\u00fcnstig h\u00e4lt'))
QUELLE_PREIS = ('preis', 'Nur, wenn der Strom billig genug ist')   # OHNE_PV_V1: so laeuft ein Geraet, das ohne PV eingerichtet wurde
NUR_SONNE = ('heizstab_ww', 'heizstab_stufenlos', 'heizstab_freigabe')   # NUR_SONNE_V1 (Paket 40): fuer den Heizstab heisst der Plan nur "er darf"; wie viel Sonne gerade da ist, misst
# der Treiber. "Wenn der Plan es will" allein hiesse Strom aus Netz und Akku und steht dort nicht zur Wahl
OHNE_PV_HAUS = '_ohne_pv_haus'
OHNE_PV_PREIS = '_ohne_pv_preis'   # wie OHNE_PV, an jeder Vorlage: ohne PV und mit festem Preis gibt es am Elektroboiler nichts zu verschieben
OHNE_PV = '_ohne_pv'   # OHNE_PV_V1 (Nutzer 22.12.2026: was nicht da ist, wird nicht gefragt), Marke je Vorlage: 'preis' = keine PV, kein Akku, dynamischer Tarif; 'fest' = ein anderer: die Preisgrenze am Geraet braucht den Preis je Viertelstunde
SONNE_ZEILE = re.compile(' \u2013 .*(?:Solar|PV)-\u00dcberschuss$')
PREIS_BIS = 'Laufen, wenn die kWh h\u00f6chstens so viel kostet (ct)'
SPEICHERN = 'speichern'
ZURUECK = 'zurueck_'
WIE_WEITER = 'Wie weiter?'
SPEICHERN_TEXT = 'Passt so \u2013 als Entwurf speichern'
ZURUECK_TEXT = '\u00c4ndern: '
GRUND_KATALOG = 'der Katalog ist nicht lesbar'
GRUND_KEINE = 'der Katalog hat keinen Vorschlag f\u00fcr Ger\u00e4te'
GRUND_ORDNER = 'der Ordner f\u00fcr Entw\u00fcrfe ist kein echter Ordner oder schon voll'
GRUND_RECHTE = 'der Ordner f\u00fcr Entw\u00fcrfe ist nicht beschreibbar'
GRUND_SONST = 'ein unerwarteter Fehler beim Speichern'
FREIGABE_VORGABE = {'entity': None, 'op': '==', 'wert': 'on', 'unlesbar': 'falsch', 'text': 'Freigabe aus'}
# GERAET_UEBERNEHMEN_V1 (Paket 13): je Wirkung ein Schalter -- Rueckweg sed -i 's/^MODI = True/MODI = False/' geraet_flow.py (ebenso QUELLEN, UEBERNEHMEN)
UEBERNEHMEN_MARKE = 'GERAET_UEBERNEHMEN_V1'
MODI = True
QUELLEN = True
UEBERNEHMEN = True
GERAET_FASSUNG_V2 = 'GERAET_V2'
MODUS_FRAGE = 'Wie soll es geschaltet werden?'
AKKU_BIS = 'Auch aus dem Akku bis \u2026 % (optional)'
NETZ_BIS = 'Auch aus dem Netz bis \u2026 ct je kWh (optional)'
UEBERNEHMEN_WEG = 'uebernehmen'
UEBERNEHMEN_TEXT = 'Passt so \u2013 \u00fcbernehmen (es schaltet noch nicht)'
UEBERNEHMEN_TEXT_NIE = 'Passt so \u2013 \u00fcbernehmen'
HINWEIS_ENTWURF = 'Gespeichert wird nur ein Entwurf \u2013 nichts wird geschaltet; \u00fcbernommen wird er sp\u00e4ter in einem eigenen Schritt.'
HINWEIS_UEBERNEHMEN = ('\u00dcbernehmen nimmt das Ger\u00e4t in die App auf \u2013 geschaltet wird erst, wenn der Schalt-Test bestanden ist und du es '
                       'in der Einrichtung unter \u201eGer\u00e4te\u201c einschaltest.')
HINWEIS_EMPFEHLUNG = '\u00dcbernehmen nimmt das Ger\u00e4t in die App auf. Sie zeigt dir die beste Startzeit und schaltet nichts.'
HINWEIS_AN = ' \u201e%s\u201c gibt es schon: Es bleibt ein Ger\u00e4t, dazu kommt nur, wie es geschaltet wird.'
HINWEIS_AN_NIE = ' \u201e%s\u201c gibt es schon: Es bleibt ein Ger\u00e4t, dazu kommt nur die beste Startzeit.'
HINWEIS_AENDERN = '\u00dcbernehmen ersetzt die Werte des Ger\u00e4ts.'
HINWEIS_IM_BETRIEB = '\u00dcbernehmen ersetzt die Werte des Ger\u00e4ts. Die Automatik l\u00e4uft dabei weiter. \u00c4nderst du etwas am Schalten (zum Beispiel den Schalter oder die Leistung), geht sie aus und braucht einen neuen Schalt-Test.'
TEIL_NAME = 'Name Heizk\u00f6rper %d'   # AUFTEILEN_V1
TEIL_WATT = 'Leistung Heizk\u00f6rper %d (W)'
UMSTELLEN_JA = 'Ja, jetzt umstellen (die Automatik geht aus, danach kommt der Schalt-Test)'   # UMSTELLEN_V1
UMST_NOTIZ = 'energiesteuerung_umstellen_%s'
UMSTELLEN_TAKT_S, UMSTELLEN_S = 5, 240   # der Treiber zieht sich nach dem Ausschalten beim naechsten Takt zurueck
# LADESCHALTER_V1 (17.12.2026, Bau 3 Nacht Teil B, Verteiler V141 NACHLADEN_V1, Katalog V38 Vorlage ladeschalter_speicher): traegt der Vorschlag einer Vorlage
# ziel.speicher, fragt der Schritt ziel, welchen Speicher der Ladeschalter nachlaedt -- zur Wahl stehen die Stromspeicher mit Lieferplan des Standorts (das Ding
# am Platz zusatzakku und jeder Speicher ohne Platz mit Kennwert fuehrung lieferplan); gibt es genau einen, ist er vorbelegt. Der Schritt woraus fragt dann nur
# die Reihenfolge: ein Ladeschalter laeuft nur nach Plan (keine Ueberschuss-Schwellen, keine Quellen Akku/Netz -- sonst laedt er ausserhalb des Plans aus dem
# Netz). Rueckweg: sed -i 's/^LADESCHALTER = True/LADESCHALTER = False/' geraet_flow.py (dann ohne die Frage; der Planer meldet 'kein Ladeschalter').
LADESCHALTER = True
SPEICHER_FRAGE = 'Welcher Speicher wird nachgeladen?'
SPEICHER_WAHL = '_speicher'   # die Wahl je Vorlage (aus dem Standort, beim Lesen der Vorlagen)
# FERNSTART_V1 (20.12.2026, HAUSHALT_START_V1, Katalog V46 Modus fernstart): schalten.art fernstart fragt den Start-Knopf (Pflicht) und den Status des
# Geraets (Pflicht seit ZP_FS_V1: ohne ihn drueckt die Steuerung nie -- ein Knopf allein sagt nicht, ob ein Programm bereit ist); die Zustaende 'bereit' und
# 'laeuft' kommen aus dem Katalog (Miele: programmed / in_use, pause, rinse_hold). START_ERKENNEN_V1: traegt der Vorschlag ziel.start_erkennen (Modus
# start_planen), fragt der Schritt ziel 'Start am Geraet erkennen' (ja/nein). Rueckweg: sed -i 's/^FERNSTART = True/FERNSTART = False/' geraet_flow.py
FERNSTART = True
DOM_KNOPF = ['button', 'input_button', 'script']
DOM_STATUS = ['sensor']
FS_KNOPF = 'Start-Knopf des Ger\u00e4ts (z. B. \u201eStarten\u201c; \u201egerade nicht bereit\u201c ist in Ordnung)'
FS_STATUS = 'Status des Ger\u00e4ts (z. B. \u201eStatus\u201c)'
ERKENNEN_FRAGE = 'Start am Ger\u00e4t erkennen \u2013 du dr\u00fcckst nur Start, die App h\u00e4lt es an und startet zur besten Zeit'
# HAUSHALT_POPUP_V1 (21.12.2026, Treiber V11, Anlage V33): ein Geraet, dessen Start die Steuerung plant (start_planen, fernstart), kann zusaetzlich ueber einen
# Schalter in Home Assistant angemeldet werden (ziel.anmeldung_helfer) und 'fertig bis' aus einem Datum/Uhrzeit-Feld lesen (ziel.fertig_bis als Verweis, die Uhrzeit
# bleibt Vorgabe, wenn das Feld nicht lesbar ist). Beides optional; der Schalter nur zusammen mit dem Feld (die Anmeldung gilt bis zu dessen Datum). Rueckweg: sed -i 's/^POPUP_FELDER = True/POPUP_FELDER = False/' geraet_flow.py
POPUP_FELDER = True
POPUP_MODI = ('start_planen', 'fernstart')
DOM_ANMELDEN = ['input_boolean', 'switch']
DOM_FERTIG = ['input_datetime']
ANMELDEN_FRAGE = 'Anmelden auch \u00fcber einen Schalter in Home Assistant' + OPT
FERTIG_FELD_FRAGE = '\u201eFertig bis\u201c aus einem Feld in Home Assistant (Datum und Uhrzeit)' + OPT
# STROMHEIZUNG_FRAGEN_V1 (23.12.2026, Katalog V58, Verteiler V163, BAU_2026-12-88): Heizen mit Strom. Traegt der Vorschlag einen Block waerme, fragt der Schritt schalten den
# Schalter je Ofen bzw. das Thermostat (climate) und die Leistung aller zusammen, der Schritt ziel nur, was der Plan nicht wissen kann: wann der Nachtstrom fliesst und wie lange
# eine volle Ladung dauert; den Fuehler und die Wunschtemperatur; ob es ein Klimageraet ist. Schwellen, Akku und Netz fragt niemand: der Plan entscheidet nach Sonne und Preis.
W_LADEN = 'Wann flie\u00dft der Nachtstrom? Zum Beispiel 22:00-06:00. Leer hei\u00dft: jederzeit'
W_VOLL = 'So lange l\u00e4dt eine leere Heizung, bis sie voll ist (Stunden)'
W_PLUS = 'So viel w\u00e4rmer darf es werden, wenn Strom g\u00fcnstig ist (Grad)'
W_ART = 'Was f\u00fcr eine Heizung ist es?'
W_ARTEN = (('1', 'Heizt direkt mit Strom (Infrarot, Konvektor)'), ('3', 'Klimager\u00e4t'))
W_THERMOSTAT = 'Thermostat des Ger\u00e4ts (nicht eines Heizk\u00f6rpers der Zentralheizung)'
W_STROM = 'Stromverbrauch beim Heizen in W (nicht die Heizleistung)'
W_GRENZEN = {'watt': (100, 30000), 'norm': (-25, 5), 'soll': (5, 30)}   # wie basis/anlage.py _WAERME_ZAHLEN und WAERME_SOLL (der Test vergleicht sie)
DOM_THERMOSTAT = ['climate']
# WARMWASSER_PLAN_V1 (Paket 58): Warmwasser mit eigenem Speicher wird vorausgeplant (Block wasser). Gefragt wird, was die App nicht wissen kann: Groesse, Personen (nur bis der Verbrauch gelernt ist),
# die Temperaturen und der Fuehler; freiwillig, zu wann es warm sein soll, und ob die App den Legionellenlauf uebernimmt. Ein Geraet von vorher bekommt den Block erst, wenn jemand die Seite speichert.
# Rueckweg: sed -i 's/^WASSER = True/WASSER = False/' geraet_flow.py (dann wie vorher: die Warmwasser-Waermepumpe laeuft nur mit Ueberschuss, den Elektroboiler gibt es nicht)
WASSER = True
WA_VORGABE = {'liter': 300, 'personen': 4, 'cop': 3, 'eigen_c': 50, 'eigen_k': 5, 'hoch_c': 55, 'netz': True, 'warm': None, 'warm_c': None, 'fuehler': None, 'hygiene': None}
WA_HYGIENE = {'c': 60, 'halten_min': 60, 'alle_tage': 7}
WA_GRENZEN = {'liter': (30, 2000), 'personen': (1, 20), 'eigen_c': (35, 70), 'hoch_c': (35, 80), 'warm_c': (38, 70), 'c': (55, 75), 'halten_min': (3, 240), 'alle_tage': (1, 31)}   # wie basis/anlage.py _WASSER_ZAHLEN und _HYGIENE_ZAHLEN (der Test vergleicht sie)
WA_LITER = 'Gr\u00f6\u00dfe des Speichers (Liter)'
WA_PERSONEN = 'Personen im Haushalt'
WA_EIGEN = {'heben': 'So warm h\u00e4lt das Ger\u00e4t das Wasser von selbst (\u00b0C)', 'sperren': 'So warm stand der Regler am Boiler bisher (\u00b0C)'}
WA_EIGEN_RUHE = 'So warm macht die App das Wasser auch ohne Sonne (\u00b0C)'   # RUHE_AUSFALL_V1: gewohnt "off", das Ger\u00e4t heizt nie von selbst
WA_HOCH = {'heben': 'Mit Sonne oder billigem Strom heizen bis (\u00b0C)', 'sperren': 'So warm steht der Regler am Boiler jetzt (\u00b0C)'}
WA_FUEHLER = 'Temperatur-F\u00fchler im Speicher'
WA_NETZ = 'Auch billigen Netzstrom nehmen'
WA_WARM = 'Warm zu diesen Zeiten, z. B. 06:00-08:00, 18:00-21:00' + OPT
WA_WARM_C = 'Dann mindestens (\u00b0C)'
WA_WER = 'Soll die App das Wasser regelm\u00e4\u00dfig einmal hei\u00df machen?'
WA_WER_O = (('nein', 'Nein, das Ger\u00e4t macht es selbst, oder ich brauche es nicht'), ('app', 'Ja, in den sonnigsten oder billigsten Stunden'))
WA_C, WA_MIN, WA_TAGE = 'Mindestens so hei\u00df (\u00b0C)', 'So lange am St\u00fcck (Minuten)', 'Sp\u00e4testens alle (Tage)'
WA_WIE = {'heben': 'Damit plant die App mehrere Tage voraus; die Zahlen sind nur ein Vorschlag. Wie viel ihr verbraucht, lernt sie selbst; die Personen z\u00e4hlen nur f\u00fcr die ersten Tage. K\u00e4lter als bisher wird das Wasser nicht: Das Ger\u00e4t regelt weiter selbst, auch wenn die App ausf\u00e4llt. '
                   'Ob es dabei auch einen Heizstab einschaltet, steht in seiner Anleitung; dann lass den Netzstrom besser aus.',
          'sperren': 'Stell den Regler am Boiler etwas h\u00f6her als bisher, zum Beispiel 10 Grad. Dann kann die App bei Sonne oder billigem Strom auf Vorrat laden. Sonst h\u00e4lt sie den Boiler nur so warm, wie du es gewohnt warst: '
                     'K\u00e4lter wird es nicht. Wie viel ihr verbraucht, lernt sie selbst; die Personen z\u00e4hlen nur f\u00fcr die ersten Tage. F\u00e4llt die App aus, bleibt der Boiler an.'}
WA_WIE_RUHE = ('Damit plant die App mehrere Tage voraus; die Zahlen sind nur ein Vorschlag. Wie viel ihr verbraucht, lernt sie selbst; die Personen z\u00e4hlen nur f\u00fcr die ersten Tage. '
               'In \u201e%s\u201c heizt das Ger\u00e4t nicht. Darum h\u00e4lt die App das Wasser warm, auch ohne Sonne. F\u00e4llt die App aus, stellt Home Assistant das Ger\u00e4t auf \u201e%s\u201c.')
WA_STUFE = {'wp': 'Betriebsart zum Laden (W\u00e4rmepumpe)', 'heizstab': 'Betriebsart mit Heizstab (nur gegen Legionellen)'}
WA_MODUS = {'eingang': 'Die App schlie\u00dft den Eingang in den Stunden, die sie zum Laden aussucht. Dazwischen regelt die W\u00e4rmepumpe ihr Warmwasser selbst.',
            'betriebsart': 'Zum Laden stellt die App die Betriebsart um, danach wieder zur\u00fcck auf die gewohnte. Stellst du sie von Hand um, l\u00e4sst die App sie eine Zeit lang in Ruhe.'}
WA_VORAUS = 'Ab jetzt vorausplanen (Warmwasserspeicher)'
WA_HAUS = '_ww_haus'   # Liter und Personen aus den Angaben zum Haus
WA_LEGIO_DA = '_legio_da'   # Marke an der Vorlage: den Legionellenlauf macht schon ein eigenes Geraet
RANG = True   # GERAET_WAHL_V1: Rueckweg sed -i 's/^RANG = True/RANG = False/' geraet_flow.py (dann wie 1.39.0: jede Entity der Domain nach Namen, ohne Wert)
VORHANDEN = True   # GERAET_AN_V1: Rueckweg sed -i 's/^VORHANDEN = True/VORHANDEN = False/' geraet_flow.py (dann legt der Assistent immer ein neues Geraet an)
WAHL_FRAGE = 'Welches Ger\u00e4t?'
WAHL_NEU = '_neu'
WAHL_NEU_TEXT = 'Ein anderes Ger\u00e4t'
WAHL_MISST = '%s \u00b7 wird schon gemessen%s'
WAHL_EMPFIEHLT = '%s \u00b7 wird schon empfohlen: Werte \u00e4ndern'   # NUR_EMPFOHLEN_V1
WAHL_STEUERT = '%s \u00b7 wird schon gesteuert: Werte \u00e4ndern'
PLATZ_VORLAGE = {'geschirrspueler': 'haushaltsgeraet_stecker', 'waschmaschine': 'haushaltsgeraet_stecker', 'trockner': 'haushaltsgeraet_stecker', 'waschtrockner': 'haushaltsgeraet_stecker'}
HEIZSTAB_VORLAGEN = ('heizstab_ww', 'heizstab_stufenlos', 'heizstab_freigabe')
HEIZSTAB_PLATZ = ('elektroboiler',) + HEIZSTAB_VORLAGEN   # BOILER_EINMAL_V1: was an diesem Teil des Hauses haengen kann; der Boiler steht vorn (art_wahl laesst ihn weg, wo ihn die App nicht kann)
GLEICHE_WORTE = (('geschirrspuler', 'spulmaschine', 'dishwasher'), ('waschtrockner', 'washer dryer'), ('waschmaschine', 'washing machine', 'washer'), ('trockner', 'waschetrockner', 'dryer', 'tumble'),
                 ('warmwasser', 'brauchwasser', 'boiler', 'bwwp', 'hot water'), ('heizstab', 'heizpatrone', 'immersion heater', 'heating rod'), ('entfeuchter', 'dehumidifier'), ('lufter', 'ventilator'),
                 ('warmepumpe', 'heat pump'), ('heizkorper', 'radiator'))   # geglaettet (_glatt)
OHNE_SINN = ('gerat', 'haushaltsgerat', 'eigener', 'schalter', 'steckdose', 'stecker', 'mit', 'und', 'der', 'die', 'das', 'den', 'dem', 'vom', 'von', 'fur', 'aus', 'bei', 'elektrischer', 'stufenlos', 'home', 'assistant')
MELDER_ART = ('smoke', 'gas', 'carbon_monoxide', 'moisture', 'motion', 'door', 'window', 'tamper')
KEIN_SCHALTER = {'evu', 'sperre', 'sperrzeit', 'herzschlag', 'heartbeat', 'kindersicherung', 'statusanzeige', 'indicator', 'alarm', 'sirene', 'siren', 'summer', 'buzzer', 'led'}   # geglaettet
NICHT_GEMEINT = {'licht', 'lampe', 'led', 'light'}   # GERAET_GENAU_V1: "Boiler Raum Licht" ist nicht der Boiler
ORT_WORTE = {'eg', 'og', 'ug', 'dg', 'kg'}
FS_BEREIT = ('programmed', 'ready', 'ready_to_start')   # FERNSTART_STATUS_V1: so melden die Hersteller 'ein Programm steht bereit' (Miele: programmed, Home Connect: ready) und 'es l\u00e4uft oder ist schon gestartet'
FS_LAEUFT = ('in_use', 'pause', 'rinse_hold', 'run', 'running', 'paused', 'delayedstart', 'delayed_start', 'actionrequired', 'action_required')
ANMELDE_WORTE = {'angemeldet', 'anmeldung', 'anmelden'}   # GERAET_WAHL_V2, geglaettet
FERTIG_NIE = {'fruhestens', 'ab', 'von', 'start', 'starten', 'beginn'}
TEIL_WORTE = ('max', 'min', 'maximal', 'minimal', 'mittel', 'mittelwert', 'average', 'limit', 'grenze', 'grenzwert', 'schwelle', 'phase', 'l1', 'l2', 'l3', 'solar', 'einspeisung', 'return', 'returned', 'schein', 'apparent')   # ein Teil oder eine Grenze, nicht die Leistung des Geraets
START_WORTE = ('start', 'starten', 'programm starten', 'start program', 'programmstart')
# FRIST_REGEL_V1 (Nutzer 22.12.2026: abends bis frueh, tagsueber bis Nachmittag): dasselbe Feld nimmt eine Uhrzeit oder Regeln "ab 06:00 bis 15:00, ab 19:30 bis 06:00"
# (ziel.fertig_regeln; fertig_bis bleibt der Rueckfall). Nur, wenn der Vertrag der App sie kennt.
_REGEL = re.compile(r'\s*ab\s+([01]?\d|2[0-3])[:.]([0-5]\d)(?:\s*Uhr)?\s+bis\s+([01]?\d|2[0-3])[:.]([0-5]\d)(?:\s*Uhr)?\s*$', re.I)


APP_KANN = {'fertig_regeln': True, 'fs_programm': True, 'smart_ein': False, 'messung_kw': True, 'start_zeiten': True, 'wasser': True, 'elektroheizung': True, 'im_betrieb': True, 'akku_zuerst': True}   # KANN_V1: was die laufende App tut (GET standort: kann); die Integration kann neuer sein als sie. Beim Oeffnen gelesen (_vorlagen)


def app_kann_lesen(st):
    if st.get('ok'):   # ohne Antwort bleibt, was zuletzt galt: speichern geht dann ohnehin nicht
        k = st.get('kann')
        for n in APP_KANN:
            APP_KANN[n] = isinstance(k, list) and n in k


def _dom_thermo():
    """FUEHLER_KLIMA_V1: eine aeltere App liest die Raumtemperatur eines Thermostats nicht -- dann steht es nicht zur Wahl, sonst heizte sie nie."""
    return DOM_THERMO if APP_KANN['elektroheizung'] else DOM_FUEHLER


MESS_WATT = {'W': 1.0, 'kW': 1000.0, 'MW': 1000000.0}   # MESSUNG_KW_V1 (24.12.2026): so darf ein Geraet messen; Treiber, Plan, Lernen und Anzeige rechnen nach W um


def leistung_geht(u):
    return u == 'W' or (u in MESS_WATT and APP_KANN['messung_kw'])


START_WEG = 'Wann es starten darf'   # START_WEG_V1: so heisst die Seite, wo es die Frage gibt; einrichten.js blendet sie sonst bei Geraeten mit Kurzfassung aus
START_FRAGE = 'Zu welchen Zeiten darf die App es starten? Zum Beispiel 07:00-21:00. Leer hei\u00dft: jederzeit'


def start_zeiten_koennen(z):   # START_ZEITEN_V1
    return APP_KANN['start_zeiten'] and _d(z).get('modus') in POPUP_MODI and 'start_zeiten' in getattr(_anlage, 'EINMAL_V2', ())


def regeln_koennen(z):
    return APP_KANN['fertig_regeln'] and _d(z).get('modus') in POPUP_MODI and 'fertig_regeln' in getattr(_anlage, 'EINMAL_V2', ())


FRIST_VOR = 'ab 06:00 bis 15:00, ab 15:00 bis 06:00'   # FRIST_VOR_V1 (Nutzer 22.12.2026): ein neues Geraet: abends bereit bis frueh, tagsueber bereit bis Nachmittag; steht auf der Seite und laesst sich dort aendern


def regeln_text(R):
    return ', '.join('ab %s bis %s' % (x['ab'], x['bis']) for x in R)


def regeln_lesen(t):
    """'ab 06:00 bis 15:00, ab 19:30 bis 06:00' -> [{'ab', 'bis'}] nach ab geordnet; None, wenn es keine (guten) Regeln sind."""
    M = [_REGEL.match(x) for x in re.split(r'[,;\n]', t or '') if x.strip()]
    if not M or not all(M):
        return None
    R = sorted(({'ab': '%02d:%s' % (int(m.group(1)), m.group(2)), 'bis': '%02d:%s' % (int(m.group(3)), m.group(4))} for m in M), key=lambda x: x['ab'])
    return R if len(R) <= getattr(_anlage, 'FERTIG_REGELN_MAX', 4) and len({x['ab'] for x in R}) == len(R) and all(x['ab'] != x['bis'] for x in R) else None


EINMAL_FELDER = (('dauer_min', 'So lange l\u00e4uft es (Minuten)', 1, 1440, 'min', True),
                 ('fertig_w', 'Fertig, wenn es weniger braucht als (W)', 0, 100000, 'W', False),
                 ('fertig_min', '\u2026 und das so lange (Minuten)', 1, 240, 'min', True))


def _kopie(x):
    return json.loads(json.dumps(x))


def _d(x):
    return x if isinstance(x, dict) else {}


def _l(x):
    return x if isinstance(x, list) else []


def _zahl(x):
    if isinstance(x, bool) or x is None:
        return None
    try:
        v = float(x)
    except (TypeError, ValueError, OverflowError):
        return None
    return v if v == v and v not in (float('inf'), float('-inf')) else None


def _ganz(v):
    return int(v) if v is not None and v == int(v) else v


def ist_verweis(v):
    return isinstance(v, dict) and 'entity' in v


def vorlagen(K):
    """katalog -> {id: Vorlage} nur heile Vorlagen (vorschlag ein Objekt mit schalten, ziel, woraus, schutz) ohne Profil, Reihenfolge des Katalogs."""
    V = {}
    for vid, v in _d(_d(K).get('geraete_vorlagen')).items():
        vs = _d(v).get('vorschlag')
        if isinstance(vid, str) and _ID.match(vid) and isinstance(vs, dict) and all(isinstance(vs.get(k), dict) for k in ('schalten', 'leistung', 'ziel', 'woraus', 'schutz')) \
                and vs['schalten'].get('profil') is None:   # mit Profil (Waermepumpe): Schrittfolge an Rollen des Standorts -- nicht ueber den Assistenten
            if vs['schalten'].get('art') in ('akku', 'wp'):   # AKKU_HA_V1, WP_HA_V1: die Griffe des Hausakkus und der Waermepumpe fragt dieser Assistent (noch) nicht -- sonst entstuende ein Block ohne Entities
                continue
            V[vid] = v
    return V


def anzeige(v, vid):
    a = _d(v).get('anzeige')
    return a.strip() if isinstance(a, str) and a.strip() else vid


# GERAET_ART_V1 (22.12.2026, Klickprobe am Handy): eine Zeile je Geraet statt einer langen Liste ueber der Auswahl, das Haeufigste zuerst. Was hier fehlt, kommt danach mit seinem Namen.
GERAET_ART = (('haushaltsgeraet_stecker', 'Waschmaschine, Geschirrsp\u00fcler, Trockner \u2013 startet zur besten Zeit'),
              ('heizstab_ww', 'Heizstab an einem Schalter \u2013 heizt mit Solar-\u00dcberschuss'),
              ('heizstab_stufenlos', 'Heizstab mit regelbarer Leistung \u2013 folgt dem Solar-\u00dcberschuss'),
              ('heizstab_freigabe', 'Heizstab, den der Wechselrichter regelt \u2013 die App sperrt nur'),
              ('ww_waermepumpe', 'Warmwasser-W\u00e4rmepumpe \u2013 l\u00e4dt bei PV-\u00dcberschuss'),
              ('elektroboiler', 'Elektroboiler \u2013 l\u00e4dt voraus, wenn Sonne da oder Strom billig ist'),
              ('nachtspeicher', 'Nachtspeicherheizung \u2013 l\u00e4dt, wenn Strom g\u00fcnstig ist'),
              ('stromheizung_raum', 'Infrarot- oder Elektroheizung am Schalter \u2013 heizt g\u00fcnstig vor'),
              ('stromheizung_thermostat', 'Klimager\u00e4t \u2013 heizt g\u00fcnstig vor'),
              ('heizkoerper_elektrisch', 'Elektrischer Heizk\u00f6rper \u2013 heizt mit Solar-\u00dcberschuss'),
              ('pool_entfeuchter', 'Entfeuchter \u2013 l\u00e4uft mit Solar-\u00dcberschuss'),
              ('eigener_schalter', 'Anderes Ger\u00e4t an einem Schalter \u2013 l\u00e4uft mit Solar-\u00dcberschuss'),
              ('umwaelzpumpe', 'Ladepumpe \u2013 bringt W\u00e4rme vom Puffer ins Warmwasser'),
              ('luefter_abwaerme', 'L\u00fcfter \u2013 bl\u00e4st W\u00e4rme aus einem warmen Raum in einen kalten'),
              ('ww_legionellen', 'Legionellenschaltung \u2013 macht das Warmwasser regelm\u00e4\u00dfig einmal hei\u00df'),
              ('aufgabe_frist', 'Pflichtlauf \u2013 muss alle paar Tage einmal laufen'),
              ('ladeschalter_speicher', 'Ladeschalter \u2013 l\u00e4dt einen Zusatzakku g\u00fcnstig aus dem Netz'),
              ('heizkurve', 'Heizkurve \u2013 stellt die Heizung w\u00e4rmer oder k\u00fchler'))


def ohne_pv(antworten):
    """OHNE_PV_V1, rein -> True, wenn dieses Haus nach seinen Antworten weder PV noch einen Akku hat; None, wenn es dazu keine gibt."""
    w = _d(antworten).get('hb.strom')
    return None if w is None else not {'pv', 'steck', 'akku'} & set(w if isinstance(w, list) else str(w).split(','))


def ohne_sonne(antworten):
    """OHNE_PV_V1, rein -> True, wenn dieses Haus keine PV hat. Ein Akku allein macht keinen Ueberschuss; einer fuer die Steckdose nur mit eigenen Modulen."""
    w = _d(antworten).get('hb.strom')
    if w is None:
        return None
    w = set(w if isinstance(w, list) else str(w).split(','))
    return 'pv' not in w and not ('steck' in w and _d(antworten).get('hb.steck_pv') != 'nein')


def ohne_pv_marke(V, antworten):
    """OHNE_PV_V1: setzt die Marke an jede Vorlage, die von Ueberschuss lebt."""
    if ohne_sonne(antworten):
        for vid, v in V.items():
            v[OHNE_PV_HAUS] = 'ganz' if ohne_pv(antworten) else 'akku'
            v[OHNE_PV_PREIS] = 'preis' if _d(antworten).get('hb.vertrag') == 'dynamisch' else 'fest'
            if _d(_d(_d(_d(v.get('vorschlag')).get('woraus')).get('gern')).get('ueberschuss')) or vid == 'heizstab_freigabe':
                v[OHNE_PV] = 'preis' if _d(antworten).get('hb.vertrag') == 'dynamisch' else 'fest'
    return V


def _nur_fuehler(g, V):
    """LADEPUMPE_V1 (E7, 24.12.2026): der Plan hat fuer dieses Geraet keine Regel, es laeuft allein nach seinen zwei Fuehlern -- dann fragt auch niemand nach Strom, Reihenfolge und einer zweiten
    Temperatur, die nie gilt. Wer frueher eine Stromquelle gewaehlt oder die Freigabe weggenommen hat, sieht seine Felder weiter."""
    w = _d(g.get('woraus')); ge = _d(w.get('gern'))
    return g.get('vorlage') in _satz.OHNE_PLANSIGNAL and _d(w.get('noetig')).get('immer') is True and not any(ge.get(k) not in (None, [], False) for k in ('ueberschuss', 'wenn', 'akku_bis_pct', 'netz_bis_ct')) and not w.get('budget')


WW_FUEHLER = '_ww_fuehler'   # LADEPUMPE_V1: welche Sensoren der Standort im Warmwasser und welche er woanders kennt (vorlagen_lesen)
WW_AM_PUFFER_C = 52   # so warm nimmt der Verteiler einen Boiler am Puffer an (P['ohm_grenze_c']), solange das Haus nichts anderes sagt


def _ww_soll(st):
    """LADEPUMPE_V1 -> (so warm rechnet der Plan das Warmwasser am Puffer, stimmt die Angabe hier?) aus GET standort. False: hier gibt es keines, es haengt an keinem Puffer, oder eine Waermepumpe haelt es selbst."""
    KW = _d(_d(st).get('kennwerte'))
    da = isinstance(KW.get('warmwasser'), dict) and isinstance(KW.get('puffer'), dict) and 'warmwasser' not in str(_d(KW.get('waermepumpe')).get('speicher') or '')
    s = _zahl(_d(KW.get('warmwasser')).get('soll_c'))
    return (s if s is not None else WW_AM_PUFFER_C), da


def heizgrenze_vorgabe(V, st):
    """DRAUSSEN_V1: ab wann das Haus keine Heizung braucht, hat der Mensch vielleicht schon gesagt -- dann ist das der Vorschlag fuer die Elektroheizung."""
    c = _zahl(_d(_d(_d(st).get('kennwerte')).get('haus')).get('heizgrenze_c'))
    for vid, v in V.items():
        if c is not None and vid in _satz.ELEKTROHEIZUNG and isinstance(v, dict):
            v[H_HAUS] = _ganz(c)


def ladepumpe_vorgabe(V, st):
    """LADEPUMPE_V1: laedt bis dahin, womit der Plan rechnet -- sonst haelt er den Boiler fuer waermer, als die Pumpe ihn je macht (gemessen: bis 7 Grad)."""
    s, da = _ww_soll(st)
    for vid in _satz.OHNE_PLANSIGNAL:
        h = _d(_d(_d(_d(V.get(vid)).get('vorschlag')).get('ziel')).get('hoechstens'))
        if da and 'noetig' in h:
            h['noetig'] = _ganz(s)
    ww = _d(_d(_d(st).get('kennwerte')).get('warmwasser'))
    for v in V.values():   # WARMWASSER_PLAN_V1: Groesse und Personen hat das Haus schon gesagt
        if isinstance(v, dict):
            v[WA_HAUS] = {k: _ganz(ww[q]) for k, q in (('liter', 'volumen_l'), ('personen', 'personen')) if _zahl(ww.get(q)) is not None}
    return V


def _ins_warmwasser(g, V):
    """LADEPUMPE_V1: misst die kalte Seite das Warmwasser? Kennt der Plan dort einen Fuehler, muss es seiner sein; gehoert ihrer woanders hin (zweiter Puffer), nie."""
    F = _d(_d(_d(V).get(_d(g).get('vorlage'))).get(WW_FUEHLER)); k = {e for e in _l(_d(_d(_d(g).get('ziel')).get('ziel')).get('entities')) if e}
    return not k & set(F.get('sonst') or ()) and (not F.get('hier') or bool(k & set(F['hier'])))


def ladepumpe_plan(g, st, V):
    """LADEPUMPE_V1 -> die Temperatur, die der Plan mit dieser Pumpe uebernehmen soll, None: er rechnet schon damit, sie haengt an einem Regler, sie laedt etwas anderes, oder der Kennwert kennt sie
    nicht (35 bis 65)."""
    n = _zahl(_d(_d(_d(g).get('ziel')).get('hoechstens')).get('noetig'))
    s, da = _ww_soll(st)
    return _ganz(n) if da and _d(g).get('vorlage') in _satz.OHNE_PLANSIGNAL and _ins_warmwasser(g, V) and n is not None and 35 <= n <= 65 and n != s else None


LADEPUMPE_PLAN = ' Der Plan rechnet beim Warmwasser danach auch mit %g \u00b0C.'
LADEPUMPE_GILT = '. Der Plan rechnet beim Warmwasser trotzdem schon mit %g \u00b0C.'


OHNE_REGEL = ('heizkurve',)   # P1-B39: ein hier angelegtes Geraet bekommt seinen eigenen Stellweg, und dort gibt der Plan der Heizkurve nichts vor -- es schriebe nur immer den Grundwert. Wer die Kurve schon ueber ein Geraet stellt, behaelt die Zeile


def art_wahl(V, ist=None):
    """[(Vorlage, Zeile zur Auswahl)]. Den Ladeschalter gibt es nur mit einem Zusatzakku (LADESCHALTER_V1: seine Wahl steht an der Vorlage).
    OHNE_PV_V1: was nur von Ueberschuss lebt, gibt es ohne PV nicht; mit wechselndem Preis laeuft es stattdessen, wenn Strom billig ist. ist: diese Vorlage bleibt immer."""
    A = dict(GERAET_ART, **({'ww_waermepumpe': 'Warmwasser-W\u00e4rmepumpe \u2013 l\u00e4dt voraus, wenn Sonne da oder Strom billig ist'} if wasser_vorlage('ww_waermepumpe') else {}))
    O = [vid for vid, _t in GERAET_ART if vid in V] + [vid for vid in V if vid not in A]
    E = ELEKTRO if 'stromheizung_raum' in V else None   # ELEKTROHEIZUNG_V1: ein Eintrag statt zweier Namen fuer denselben Heizkoerper; was schon so eingerichtet ist, behaelt seine Zeile
    O = [E if vid == 'stromheizung_raum' and vid != ist else vid for vid in O if not E or vid != 'heizkoerper_elektrisch' or vid == ist]
    V, A = dict(V, **({E: V['stromheizung_raum']} if E else {})), dict(A, **{ELEKTRO: ELEKTRO_TEXT})
    O = [vid for vid in O if vid == ist or not V[vid].get(OHNE_PV) or V[vid][OHNE_PV] == 'preis' and vid not in NUR_SONNE + (('heizkoerper_elektrisch',) if wasser_vorlage('ww_waermepumpe') else ('ww_waermepumpe', 'heizkoerper_elektrisch'))]   # die gibt der Plan nur mit Einspeisung oder geheiztem Puffer frei
    return [(vid, SONNE_ZEILE.sub(' \u2013 l\u00e4uft, wenn Strom billig ist', A.get(vid) or anzeige(V[vid], vid)) if V[vid].get(OHNE_PV) else A.get(vid) or anzeige(V[vid], vid))
            for vid in O if (vid != 'elektroboiler' or vid == ist or wasser_vorlage(vid) and V[vid].get(OHNE_PV_PREIS) != 'fest') and (vid != 'ladeschalter_speicher' or V[vid].get(SPEICHER_WAHL) != []) and (vid not in OHNE_REGEL or vid == ist)]


def geraet_id(name, belegt):
    """Name -> id a-z0-9_ (hoechstens ID_MAX Zeichen), nicht in belegt (Dinge des Standorts, Plaetze des Katalogs)."""
    s = ''.join(_UML.get(c, c) for c in str(name or '').lower())
    s = re.sub(r'[^a-z0-9]+', '_', s).strip('_')[:ID_MAX].strip('_') or 'geraet'
    if s not in belegt:
        return s
    for n in range(2, 100):
        x = '%s_%d' % (s[:ID_MAX - 3], n)
        if x not in belegt:
            return x
    return s[:ID_MAX - 6] + '_neu'


def wasser_vorlage(vid):
    """WARMWASSER_PLAN_V1 -> 'heben' (die App kann nur mehr heizen), 'sperren' (der Schalter vor dem Boiler) oder None"""
    return getattr(_anlage, 'WASSER_VORLAGEN', {}).get(vid) if WASSER and APP_KANN['wasser'] else None


def voraus_fehlt(g):
    """VORAUS_FEHLT_V1: koennte die App dieses Geraet vorausplanen, sobald jemand die Angaben zum Speicher macht (Seite ww_speicher)? -> bool"""
    return wasser_vorlage(_d(g).get('vorlage')) is not None and _satz.voraus_fehlt(g)


def _wasser_neu(g, V):
    """plant die App dieses Geraet voraus? Eins von vorher (ohne Block) erst, wenn jemand die Seite speichert."""
    return isinstance(_d(g).get('wasser'), dict) and wasser_vorlage(_d(g).get('vorlage')) is not None


def _haltezeit(g):
    """LEGIO_NACHWEIS_V1: ein einzelner heisser Messwert reicht gegen Legionellen nicht; nur, wo die App die Haltezeit kennt."""
    return WASSER and APP_KANN['wasser'] and _d(g).get('vorlage') == 'ww_legionellen'


def legio_marke(V, st):
    """WARMWASSER_PLAN_V1: gibt es schon eine Legionellenschaltung, fragt der Speicher nicht noch einmal danach -- sonst heizten zwei."""
    if any(_d(_d(d).get('geraet')).get('vorlage') == 'ww_legionellen' for d in _l(_d(_d(st).get('overlay')).get('dinge_dazu'))):
        for vid in V:
            if wasser_vorlage(vid):
                V[vid][WA_LEGIO_DA] = True
    return V


LEISTUNG_OFFEN = ('eigener_schalter',)
WATT_AB = {'elektroboiler': 300, 'nachtspeicher': 200, 'stromheizung_raum': 100, 'stromheizung_thermostat': 100, 'heizstab_ww': 50, 'heizkoerper_elektrisch': 50, 'ww_waermepumpe': 50, 'waermepumpe_speicher': 50, 'ww_legionellen': 50, 'aufgabe_frist': 10, 'eigener_schalter': 10,
           'pool_entfeuchter': 10, 'haushaltsgeraet_stecker': 50}   # darunter ist keine Leistung in Watt gemeint: 3,5 waere ein Heizstab mit 3500 W, der ab 104 W Ueberschuss liefe


def neu(vid, V, name=None):
    """Vorlage -> Block geraet (GERAET_V1 par. 2): der volle Vorschlag, stellweg null, ha_regel [] (Entities null bis zu den Schritten)."""
    g = _kopie(V[vid]['vorschlag'])   # fassung GERAET_V2 nur, wenn der Vorschlag (Modus) sie traegt
    g.update({'fassung': GERAET_FASSUNG_V2 if g.get('fassung') == GERAET_FASSUNG_V2 else GERAET_FASSUNG, 'vorlage': vid, 'name': name or anzeige(V[vid], vid), 'stellweg': None, 'ha_regel': [], 'ha_regel_ids': []})
    u = _d(_d(_d(g.get('woraus')).get('gern')).get('ueberschuss'))
    if vid in LEISTUNG_OFFEN and u:   # ein beliebiges Geraet: die Zahl der Vorlage waere geraten, und an ihr haengt, ab wann es laeuft
        g['leistung']['w'] = None
        u['ein_w'], u['aus_w'] = _schwellen_vorschlag(g)
    if wasser_vorlage(vid):
        g['wasser'] = dict(WA_VORGABE, **dict(_d(g.get('wasser')), **_d(V[vid].get(WA_HAUS))))
    return g


def _vs(g, V):
    return V[g['vorlage']]['vorschlag']


def _wert_vor(v):
    """Zahl oder Verweis -> (Zahl, Entity)."""
    if ist_verweis(v):
        return _zahl(v.get('vorgabe')), v.get('entity')
    return _zahl(v), None


def _wert_bau(z, e):
    """GERAET_V1 par. 2: mit Regler ein Verweis (die Zahl als Rueckfall), sonst die Zahl."""
    if e:
        return {'entity': e, 'attribut': None, 'vorgabe': _ganz(z)}
    return _ganz(z)


def _f_zahl(id_, k, vor, pflicht=True, lo=None, hi=None, einheit=None, ganz=False):
    return {'id': id_, 'k': k, 'art': 'zahl', 'vor': _ganz(_zahl(vor)) if _zahl(vor) is not None else None, 'pflicht': pflicht, 'lo': lo, 'hi': hi,
            'einheit': einheit, 'ganz': ganz}


def _f_ent(id_, k, vor, dom, pflicht=False, viele=False, w=False):
    return {'id': id_, 'k': k, 'art': 'entity', 'vor': vor, 'dom': list(dom) if dom else None, 'pflicht': pflicht, 'viele': viele, 'w': w}


def _f_wert(id_, k, aktuell, vorlage_wert, lo, hi, einheit, pflicht=True):
    """ein Wert: Zahl, und wenn die Vorlage ihn als Verweis fuehrt, dazu der Regler (gekoppelt)."""
    z, e = _wert_vor(aktuell)
    L = [_f_zahl(id_, k, z, pflicht=pflicht and not ist_verweis(vorlage_wert), lo=lo, hi=hi, einheit=einheit)]
    if ist_verweis(vorlage_wert):
        L.append(_f_ent(id_ + '_e', k + REGLER, e, DOM_REGLER))
    return L


def _stufen(g):
    sch = _d(g.get('schalten'))
    if sch.get('art') == 'betriebsart':   # BETRIEBSART_V1
        return len(_l(sch.get('stufen')))
    return len(_l(sch.get('kontakte'))) if sch.get('art') == 'schalter' else 0


def ba_umziehen(g, e, O):
    """MODUS_ERKANNT_V1: der Block an einer anderen Entity mit den Betriebsarten O -- was es dort nicht gibt, faellt weg, samt Leistung und Schwellen dieser Stufe."""
    g = _kopie(g)
    sch = g['schalten']
    S = _l(sch.get('stufen'))
    sch['entity'] = e
    if sch.get('normal') not in O:
        sch['normal'] = None
    da = [i for i, x in enumerate(S) if _d(x).get('wert') in O]
    if len(da) < len(S) and any(_d(x).get('wert') for x in S):
        sch['stufen'] = [S[i] for i in da]
        u = _d(_d(_d(g.get('woraus')).get('gern')).get('ueberschuss'))
        for d, k in ((_d(g.get('leistung')), 'w'), (u, 'ein_w'), (u, 'aus_w')):
            if isinstance(d.get(k), list) and len(d[k]) == len(S):
                d[k] = [d[k][i] for i in da or [0]]
    return g


def ba_optionen(st):
    """BETRIEBSART_V1: Zustand einer Entity ({state, attributes}) -> ihre Betriebsarten (options bzw. operation_list, Texte, ohne Doppelte) oder None."""
    a = _d(_d(st).get('attributes'))
    L = a.get('options') if isinstance(a.get('options'), list) else a.get('operation_list')
    if not isinstance(L, list):
        return None
    L = [x for x in L if isinstance(x, str) and x.strip() and len(x) <= 100]
    L = list(dict.fromkeys(L))[:BA_OPTIONEN_MAX]
    return L or None


def _ba_stufe_text(i, sid, n, wasser=False):
    return (WA_STUFE if wasser else BA_STUFE).get(sid) or ('Betriebsart Stufe %d' % (i + 1))


# ---- GERAET_WAHL_V1: welche Entity passt zu diesem Feld? (rein) -- Z {entity: {state, attributes}}, R {entity: {geraet, gname, marke, kat}}
def _glatt(x):
    """'Geschirrsp\u00fcler', 'geschirrspueler' und 'geschirrspuler' (so baut Home Assistant die Kennung) werden dasselbe Wort."""
    s = ''.join(_UML.get(c, c) for c in str(x or '').lower())
    return re.sub(r'(?<=[aou])e', '', re.sub(r'[^a-z0-9]+', ' ', s).strip())


def worte(name):
    """Name des Geraets -> [(Wort und was dasselbe heisst), ...], ohne Klammern und Fuellwoerter."""
    L = []
    for w in _glatt(re.sub(r'\(.*?\)', ' ', str(name or ''))).split():
        if len(w) >= 3 and w not in OHNE_SINN:
            g = next((x for x in GLEICHE_WORTE if w in x), (w,))
            if g not in L:
                L.append(g)
    return L


def kanon(n):
    """GERAET_GENAU_V1: geglaetteter Name -> Menge ganzer Woerter, Geraetenamen gleicher Bedeutung als eines, das laengste zuerst: 'washer dryer power' ist {waschtrockner, power}, nie ein
    Trockner; 'dishwasher' ist ein Geschirrspueler, nie eine Waschmaschine."""
    n = ' %s ' % n
    for w, g in sorted(((w, g) for g in GLEICHE_WORTE for w in g), key=lambda x: -len(x[0])):
        n = re.sub('(?<= )%s(?= )' % re.escape(w), '=' + g[0].replace(' ', '_'), n)
    return set(n.split())


GERAETE_WORTE = {'=' + g[0].replace(' ', '_') for g in GLEICHE_WORTE}


def _merkmal(n):
    """was zwei gleiche Geraete unterscheidet: eine Nummer oder das Stockwerk."""
    return {w for w in n if w.isdigit() or w in ORT_WORTE}


def heisst_so(name, n):
    """GERAET_GENAU_V1: heisst die Entity (geglaetteter Name n) genau so wie das Geraet? Jedes Wort steht als ganzes Wort darin, auch die Nummer und das Stockwerk; und sie nennt kein
    anderes Geraet dazu. -> None (nein) oder die Zahl der Nummern, die nur die Entity nennt (0 ist am besten)."""
    a = kanon(_glatt(re.sub(r'\(.*?\)', ' ', str(name or ''))))
    k, m = {w for w in a if w in GERAETE_WORTE or len(w) >= 3 and w not in OHNE_SINN}, _merkmal(a)
    b = kanon(n)
    if not k or not k | m <= b or b & NICHT_GEMEINT - a or (b & GERAETE_WORTE) - a:
        return None
    return len(_merkmal(b) - m)


def _name_von(e, Z, R):
    return _glatt(' '.join([str(_d(_d(Z.get(e)).get('attributes')).get('friendly_name') or ''), e.split('.', 1)[-1], str(_d(R.get(e)).get('gname') or '')]))


def _eigen(e, Z, R):
    """der eigene Name der Entity ohne den ihres Geraets: 'Geschirrsp\u00fcler Starten' am Geraet 'Geschirrsp\u00fcler' -> 'starten'."""
    n, g = _glatt(_d(_d(Z.get(e)).get('attributes')).get('friendly_name') or e.split('.', 1)[-1]), _glatt(_d(R.get(e)).get('gname'))
    return n[len(g):].strip() if g and n.startswith(g) and n != g else n


def misst_leistung(e, Z, R):
    """h\u00e4ngt die Entity an einem Ger\u00e4t, das eine Leistung misst (eine Steckdose, ein Relais mit Messung)?
    Ohne Ger\u00e4t (MQTT, Vorlage) sagt es die Kennung: switch.x neben sensor.x_leistung."""
    g = _d(R.get(e)).get('geraet')
    if g is None:
        return e.startswith('switch.') and any(x.startswith('sensor.' + e.split('.', 1)[1] + '_') and _d(_d(Z.get(x)).get('attributes')).get('unit_of_measurement') in ('W', 'kW') for x in Z)
    return any(_d(R.get(x)).get('geraet') == g and _d(_d(Z.get(x)).get('attributes')).get('unit_of_measurement') in ('W', 'kW') for x in Z)


def dosenwaerme(e, Z, R):
    """GEHAEUSE_V1 (1.1.2027): misst der Sensor nur die Elektronik der Steckdose oder des Relais? Home Assistant nennt solche Werte 'Diagnose'. Ein Geraet mit mehr solchen Temperaturen als Schaltern
    ist eine Waermepumpe, ein Regler: dort kann auch ein Diagnosewert das Wasser messen."""
    r = _d(R.get(e))
    grad = lambda x: x.startswith('sensor.') and _d(_d(Z.get(x)).get('attributes')).get('unit_of_measurement') in ('\u00b0C', '\u00b0F')
    if not isinstance(e, str) or not grad(e) or r.get('kat') != 'diagnostic' or r.get('geraet') is None:
        return False
    da = [x for x in Z if _d(R.get(x)).get('geraet') == r['geraet']]
    n = sum(x.startswith(('switch.', 'light.')) and not _d(R.get(x)).get('kat') for x in da)
    return 0 < n >= sum(grad(x) and _d(R.get(x)).get('kat') == 'diagnostic' for x in da)   # ein angesteckter Fuehler ist keine Diagnose und zaehlt nicht


def _dose_hinten(e, Z, R):
    """GEHAEUSE_V1: steht die Steckdosenwaerme hinten? Nicht, wenn nur der Sensor (nicht auch der Schalter daneben) nach dem Speicher heisst -- nachgefragt wird trotzdem."""
    if not dosenwaerme(e, Z, R):
        return False
    g = R[e]['geraet']
    sch = {w for x in Z if x.startswith(('switch.', 'light.')) and _d(R.get(x)).get('geraet') == g for w in _name_von(x, Z, R).split()}
    return not (set(_eigen(e, Z, R).split()) - sch) & ECHT_WARM


def fuehler_in(g):
    """die Temperatur-Fuehler, nach denen das Geraet laeuft: Entities ohne Doppelte."""
    z = _d(_d(g).get('ziel'))
    L = [x.get('entity') if isinstance(x, dict) else x for gr in (z['fuehler'] if isinstance(z.get('fuehler'), list) else []) + [z.get('quelle'), z.get('ziel')] for x in _l(_d(gr).get('entities'))]
    L += [z.get('fuehler'), _d(_d(g).get('wasser')).get('fuehler')]
    return list(dict.fromkeys(x for x in L if isinstance(x, str) and x))


def popup_paar(Z, R, name):
    """GERAET_WAHL_V2: der Helfer "<Ger\u00e4t> angemeldet" und das Feld "<Ger\u00e4t> fertig bis" -> {'anmelde_schalter', 'fertig_feld'}, nur beide zusammen und nur, wenn es je
    genau einen gibt, der genau so hei\u00dft wie das Ger\u00e4t (heisst_so: Trockner neben Waschtrockner), sonst {}."""
    P = {}
    for i, dom in (('anmelde_schalter', 'input_boolean.'), ('fertig_feld', 'input_datetime.')):
        L = [(heisst_so(name, _name_von(e, Z, R)), e) for e in Z if e.startswith(dom) and passt({'id': i}, e, Z, R, {}) == 2]
        L = [x for x in L if x[0] is not None]
        P[i] = [e for n, e in L if n == min(x[0] for x in L)]
    return {i: L[0] for i, L in P.items()} if all(len(L) == 1 for L in P.values()) else {}


def fs_zustaende(st, r=None):
    """FERNSTART_STATUS_V1: Zustand des Status-Sensors -> (bereit, laeuft): welche seiner Zustaende 'ein Programm steht bereit' und 'es laeuft' heissen; None, wenn er sie nicht aufzaehlt."""
    o = _d(_d(st).get('attributes')).get('options')
    if not isinstance(o, list) or not o:
        return None
    m = _prog.zustaende(_d(r).get('platt'), _d(r).get('tk'), o)   # MARKEN_V1
    if m is not None:
        return m
    return tuple([x for x in map(str, o) if x.lower().replace(' ', '_') in W] for W in (FS_BEREIT, FS_LAEUFT))


def _ohm_erlaubt(e, R):
    """der Schalter "Heizen erlaubt" am direkt verbundenen Ohmpiloten (ohmpilot_ha.OhmErlaubt), der einzige Schalter dieser Integration, den ein Geraet nutzen darf (programm.eigene)"""
    r = _d(R.get(e))
    return e.startswith('switch.') and '.es_norm_' not in e and r.get('platt') == 'energiesteuerung' and not r.get('eigen')


def passt(f, e, Z, R, vs):
    """-> 2 passt der Art nach, 1 moeglich, 0 hier nie. Der Name entscheidet das nie."""
    a, i = _d(_d(Z.get(e)).get('attributes')), f['id']
    u, k = a.get('unit_of_measurement'), a.get('device_class')
    if i == 'messung':
        return (1 if set(_eigen(e, Z, R).split()) & set(TEIL_WORTE) else 2) if leistung_geht(u) else 0
    if i == 'fs_knopf' and e.split('.', 1)[0] in ('select', 'sensor'):   # MARKEN_V1: nur, was wirklich startet, und nur ohne Start-Knopf am selben Geraet
        r = _d(R.get(e))
        return 2 if _prog.startet(r.get('platt'), r.get('tk'), e, a.get('options') or []) and not any(x.startswith('button.') and _d(R.get(x)).get('geraet') == r.get('geraet') and passt(f, x, Z, R, vs) == 2 for x in Z) else 0
    if i == 'fs_knopf':
        return 0 if k in ('restart', 'identify', 'update') else 1 if set(_eigen(e, Z, R).split()) & {'neu', 'restart', 'neustart'} else 2 if _eigen(e, Z, R) in START_WORTE or any(_eigen(e, Z, R).endswith(' ' + x) for x in START_WORTE[:2]) else 1
    if i == 'fs_status':
        return 2 if all(fs_zustaende(Z.get(e), R.get(e)) or (0,)) else 1 if u is None else 0
    if i.startswith('kontakt_') and (_ohm_erlaubt(e, R) or freigabe_nur(_d(vs))):   # HEIZSTAB_FREIGABE_V1: "Heizen erlaubt" des Ohmpiloten gehoert genau dorthin; jeder andere Schalter ist dort moeglich
        return (2 if _ohm_erlaubt(e, R) else 1) if freigabe_nur(_d(vs)) else 0
    if i.startswith('kontakt_'):
        g = _d(R.get(e)).get('geraet')   # Kindersicherung, LED, Herzschlag: Einstellungen des Geraets, nicht sein Schalter; und an einem Rauch- oder Wassermelder haengt nie ein Verbraucher
        melder = g is not None and any(_d(R.get(x)).get('geraet') == g and _d(_d(Z.get(x)).get('attributes')).get('device_class') in MELDER_ART for x in Z if x.startswith('binary_sensor.'))
        return 1 if _d(R.get(e)).get('kat') or melder or set(_name_von(e, Z, {}).split()) & KEIN_SCHALTER else 2
    if i == 'thermostat':   # ein Heizkoerper-Thermostat der Zentralheizung ist auch climate.*: erst, was Kuehlen kann oder nach Strom klingt
        return 2 if set(map(str, _l(a.get('hvac_modes')))) & {'cool', 'heat_cool'} or misst_leistung(e, Z, R) else 1
    if i == 'ls_entity':
        return 2 if u in LS_EINHEITEN else 1
    if i == 'ba_entity':
        return 2 if ba_optionen(Z.get(e)) else 0
    if i == 'fertig_feld':   # GERAET_WAHL_V2: "fr\u00fchestens ab" steht daneben und ist genauso ein Datum mit Uhrzeit
        w = set(_eigen(e, Z, R).split())
        return 0 if a.get('has_date') is not True or a.get('has_time') is not True or w & FERTIG_NIE else 2 if {'fertig', 'bis'} <= w else 1
    if i == 'anmelde_schalter':   # GERAET_WAHL_V2: eine Steckdose ist dauernd an, das Geraet waere immer angemeldet
        an = bool(set(_eigen(e, Z, R).split()) & ANMELDE_WORTE)
        return (2 if an else 1) if e.startswith('input_boolean.') else 2 if an and not misst_leistung(e, Z, R) else 0
    if i == 'budget_zaehler':
        return 2 if u == 'kWh' else 0
    if e.split('.', 1)[0] in DOM_THERMO[1:] and f.get('dom') == DOM_THERMO:   # FUEHLER_KLIMA_V1
        return 2 if _zahl(a.get('current_temperature')) is not None else 0
    if f.get('dom') in (DOM_FUEHLER, DOM_THERMO):   # die uebrigen Sensoren sind Temperaturen
        return (1 if _dose_hinten(e, Z, R) else 2) if u in ('\u00b0C', '\u00b0F') else 0   # GEHAEUSE_V1
    return 2


EIGENE_NIE = ('messung', 'kontakt_', 'thermostat', 'zahl', 'ls_entity', 'ba_entity', 'fs_knopf', 'fs_status', 'fertig_feld', 'anmelde_schalter')   # EIGENE_NIE_V1 (23.12.2026, Echtfall Geschirrspueler): womit
# ein Geraet geschaltet oder gemessen wird, ist nie eine Entity der App (programm.eigene) -- "Geschirrspueler jetzt starten" ist ihr eigener Knopf
SICHER = ('messung', 'kontakt_0', 'fs_knopf', 'fs_status')   # nur diese Felder werden vorbelegt, und nur, wenn genau eine Entity in Frage kommt


def angebot(f, Z, R, name, nah, vs):
    """-> ([Entity ...], sicher | None): zuerst, was der Art nach passt; darin zuerst, was am selben Geraet haengt (nah) oder zum Namen passt, dann nach Namen.
    sicher: die eine Entity, die am selben Geraet haengt bzw. genau so heisst wie das Geraet (heisst_so) -- gibt es zwei, keine."""
    dosen = {_d(R.get(e)).get('geraet') for e in Z if e.startswith('sensor.') and _d(_d(Z.get(e)).get('attributes')).get('unit_of_measurement') in MESS_WATT} - {None} if f['id'].startswith('kontakt_') else ()
    L, W = [], worte(name) or worte(re.sub(r'[()]', ' ', str(name or '')))   # noch ohne eigenen Namen: "Haushaltsgeraet (Waschmaschine, Spuelmaschine)" reiht die Spuelmaschine nach vorn
    for e in Z:
        if e.split('.', 1)[0] not in (f.get('dom') or ()) or '.es_norm_' in e:
            continue
        if f['id'].startswith(EIGENE_NIE) and _d(R.get(e)).get('eigen'):   # EIGENE_NIE_V1
            continue
        if f['id'] == 'fs_knopf' and e.split('.', 1)[0] in ('select', 'sensor') and not passt(f, e, Z, R, vs):
            continue
        n = _name_von(e, Z, R)
        n_ = sum(any((' ' + x) in (' ' + n) or (len(x) > 5 and x in n) for x in g) for g in W)
        dose = _d(R.get(e)).get('geraet') in dosen or _d(_d(Z.get(e)).get('attributes')).get('device_class') == 'outlet'   # misst es Leistung oder ist es eine Steckdose, haengt eher ein Geraet daran als an "Einbruchalarm"
        L.append(((-passt(f, e, Z, R, vs), 0 if (_d(R.get(e)).get('geraet') in nah) is not (f.get('raum') is True) else 1, -n_, 0 if dose or not dosen else 1, n, e)))
    L = [x[:3] + x[4:] for x in sorted(L)]
    P = [x for x in L if x[0] == -2] if f['id'] in SICHER else []
    so = {x[4]: heisst_so(name, x[3]) for x in P}
    if f['id'] == 'kontakt_0' and len(P) == 1 and _ohm_erlaubt(P[0][4], R):   # HEIZSTAB_FREIGABE_V1
        return [x[4] for x in L], P[0][4]
    for G in ([x for x in P if not x[1] and so[x[4]] is not None], [x for x in P if not x[1]], [x for x in P if so[x[4]] is not None]):
        if len(G) > 1 and all(so[x[4]] is not None for x in G):   # "Geschirrspueler" neben "Geschirrspueler 2": der ohne Nummer
            G = [x for x in G if so[x[4]] == 0] or G
        if G:
            return [x[4] for x in L], G[0][4] if len(G) == 1 else None
    return [x[4] for x in L], None


# ---- GERAET_AN_V1: was die App schon kennt (rein)
def vorhandene(standort, zustand, klar=str):
    """GET standort (geraete_da ab MOTOR_V37, overlay) -> [{id, name, w, platz, block, an, scharf}]: gemessene Geraete (block None) und gesteuerte, die der Assistent
    aendern kann. an: haengt an einem Ding der Basis. klar: macht den Namen einer Steuerung lesbar (geraet_satz.name_klar). Ohne geraete_da (aeltere App) []."""
    if not isinstance(_d(standort).get('geraete_da'), list):
        return []
    O = {_d(x).get('id'): _d(x) for x in _l(_d(_d(standort).get('overlay')).get('dinge_dazu'))}
    S = {_d(e).get('id'): _d(e) for e in _d(_d(zustand).get('geraete')).values()}
    L = []
    for x in _l(standort['geraete_da']):
        x = _d(x)
        if isinstance(x.get('id'), str) and x['id'] not in [y['id'] for y in L]:
            b = _d(O.get(x['id'])).get('geraet') if x.get('app') is True else x.get('block')
            L.append({'id': x['id'], 'name': klar(_d(b).get('name') or '') or str(x.get('name') or x['id']), 'w': x.get('w') if isinstance(x.get('w'), str) else None, 'platz': x.get('platz'), 'an': True, 'basis': x.get('basis') is True,
                      'block': _kopie(b) if isinstance(b, dict) else None})
    for i, x in O.items():
        if isinstance(i, str) and isinstance(x.get('geraet'), dict) and i not in [y['id'] for y in L]:
            L.append({'id': i, 'name': str(x['geraet'].get('name') or x.get('text') or i), 'w': None, 'platz': None, 'an': False, 'basis': False, 'block': _kopie(x['geraet'])})
    for x in L:
        x['scharf'] = _d(S.get(x['id'])).get('scharf') is True
    return L


def wahl_pruefen(x, F):
    """WERTE_IM_BETRIEB_V1: die Werte eines eingeschalteten Geraets aendert der Assistent, wenn die App das kann; sonst erst ausschalten."""
    if x['scharf'] and not (APP_KANN['im_betrieb'] and x['block'] is not None):
        F[WAHL_FRAGE] = 'eingeschaltet'
    return F


def _misst_an(x):
    """die Sensoren, an denen ein vorhandenes Geraet gemessen wird: der der Einrichtung und der seiner Regel."""
    return {m for m in (x['w'], _d(_d(x['block']).get('leistung')).get('messung')) if isinstance(m, str) and m}


def dieselbe_messung(da, W, F, eigen=None):
    """-> das vorhandene Geraet, das am selben Sensor misst wie die Eingabe (dann ist es dasselbe), sonst None; ist es schon gesteuert, ein Fehler an der Messung.
    eigen: die id des Geraets, um das es geht -- der Sensor eines anderen ist dann immer ein Fehler."""
    x = next((x for x in da or () if x['id'] != eigen and W.get('messung') in _misst_an(x)), None)
    if x is not None and (x['block'] is not None or eigen is not None):
        F['messung'] = 'schon_gesteuert' if x['block'] is not None else 'messung_anderes'
        return None
    return x


SCHALT_FELDER = ('kontakt_', 'thermostat', 'zahl', 'ls_entity', 'ba_entity', 'fs_knopf')


def stellwege_griffe(standort, name=str):
    """ZWEI_SCHREIBER_V1 (Gegenleser 24.12.2026): GET standort (griffe) -> [{id, name, block}] in der Form von vorhandene(): was die App an Akku und Waermepumpe ueber Home Assistant
    stellt, kann nicht zugleich der Schalter eines Geraets sein -- das sagte erst die App nach der letzten Seite. Rein."""
    return [{'id': 'griffe:' + p, 'name': name(p), 'block': _kopie(g)} for p, g in sorted(_d(_d(standort).get('griffe')).items()) if isinstance(g, dict)]


def schon_geschaltet(da, W, F, eigen=None):
    """SCHALTER_FREI_V1: was schon ein anderes Geraet der Steuerung schaltet, faellt hier auf und nicht erst nach der letzten Seite."""
    B = {e for x in da or () if x['id'] != eigen and x['block'] is not None for e in entities(_d(x['block'].get('schalten')))}
    for i, w in W.items():
        if isinstance(w, str) and w in B and i.startswith(SCHALT_FELDER):
            F.setdefault(i, 'schalter_vergeben')


def schaltet_schon(da, W, eigen=None):
    """-> der Name des Geraets, das einen der gewaehlten Schalter schon schaltet, sonst '' (Text am Feld)."""
    w_ = {w for i, w in (W or {}).items() if isinstance(w, str)}
    return next((str(x.get('name') or '') for x in da or () if x['id'] != eigen and x['block'] is not None and w_ & set(entities(_d(x['block'].get('schalten'))))), '')


# ---- GERAET_UEBERNEHMEN_V1: Modi der Vorlage, GERAET_V2 (rein)
def modi(v):
    """Vorlage -> ihre heilen modi [{id, text, hinweis, setzt}] (id a-z0-9_, text ein Text, setzt ein Objekt mit Pfaden a.b.c), Reihenfolge des Katalogs;
    ohne MODI oder ohne Feld []. Ein kaputter Modus faellt weg (nie ein halber)."""
    if not MODI:
        return []
    L, ids = [], set()
    for m in _l(_d(v).get('modi')):
        m = _d(m)
        mid, tx, st = m.get('id'), m.get('text'), m.get('setzt')
        if isinstance(mid, str) and _ID.match(mid) and mid not in ids and isinstance(tx, str) and tx.strip() and isinstance(st, dict) \
                and all(isinstance(k, str) and re.match(r'^[a-z_][a-z0-9_]*(\.[a-z_][a-z0-9_]*)*\Z', k) for k in st):
            ids.add(mid)
            gs = lambda x: str(x or '').strip().replace(' -- ', ' \u2013 ')   # Gedankenstrich fuer die Anzeige (der Katalog schreibt ASCII ' -- ')
            L.append({'id': mid, 'text': gs(tx), 'hinweis': gs(m.get('hinweis')), 'setzt': _kopie(st), 'vorgabe': m.get('vorgabe') is True})
    return L


def modus_vorgabe(v):
    M = modi(v)
    return next((m['id'] for m in M if m['vorgabe']), M[0]['id'] if M else None)


def _pfad_setzen(d, pfad, wert):
    """'a.b.c' -> d['a']['b']['c'] = Kopie von wert (fehlende oder falsche Zwischenstufen werden Objekte)."""
    T = pfad.split('.')
    for k in T[:-1]:
        if not isinstance(d.get(k), dict):
            d[k] = {}
        d = d[k]
    d[T[-1]] = _kopie(wert)


def _pfad_lesen(d, pfad):
    for k in pfad.split('.'):
        if not isinstance(d, dict) or k not in d:
            return KeyError
        d = d[k]
    return d


def _tief_mischen(basis, ueber):
    """wie basis.anlage._tief_mischen (ANLAGE_V23): Objekte werden gemischt, alles andere (Listen, null, Zahlen, Texte) aus ueber ersetzt."""
    if isinstance(basis, dict) and isinstance(ueber, dict):
        r = _kopie(basis)
        for k, v in ueber.items():
            r[k] = _tief_mischen(basis[k], v) if k in basis else _kopie(v)
        return r
    return _kopie(ueber)


def _setzt_objekt(setzt):
    """{pfad.mit.punkten: wert} -> verschachteltes Objekt (wie basis.anlage._setzt_objekt)."""
    r = {}
    for k in sorted(setzt):
        _pfad_setzen(r, k, setzt[k])
    return r


def modus_setzen(V0, vid, mid):
    """-> Kopie von V0, in der die Vorlage vid den Vorschlag des Modus mid traegt: Vorschlag tief gemischt mit setzt (ANLAGE_V23 _modus_block, setzt
    gewinnt), dazu _modus = mid. Unbekannter Modus: V0 (Kopie)."""
    V = _kopie(V0)
    m = next((x for x in modi(V0.get(vid)) if x['id'] == mid), None)
    if m is not None:
        V[vid]['vorschlag'] = _tief_mischen(V0[vid]['vorschlag'], _setzt_objekt(m['setzt']))
        V[vid]['_modus'] = mid
    return V


def art_gewechselt(n, g, Va, V):
    """ART_BLEIBT_V1 (24.12.2026): eine andere Art des Geraets (n: der Block der neuen, g: der von vorher) nimmt mit, was der Mensch schon eingetragen hat: Leistung, Messung und Schalter.
    Eine Leistung, die nur die Vorlage vorschlug, bleibt zurueck, ebenso eine, die die neue Art nicht kennt oder fuer die sie zu klein waere. Den Namen setzt nimm_user."""
    n0, n = n, _kopie(n)
    ln, lg, la = _d(n.get('leistung')), _d(_d(g).get('leistung')), _d(neu(g['vorlage'], Va).get('leistung'))
    if isinstance(lg.get('messung'), str) and not ln.get('messung'):
        ln['messung'] = lg['messung']
    sn, sg = _d(n.get('schalten')), _d(g.get('schalten'))
    if sn.get('art') == sg.get('art') == 'schalter':   # derselbe Schalter, auch wenn der Kontakt in der neuen Art anders heisst
        for k, x in zip(_l(sn.get('kontakte')), _l(sg.get('kontakte'))):
            if isinstance(k, dict) and _d(x).get('entity'):
                k['entity'] = _d(x)['entity']
    liste = lambda x: list(x) if isinstance(x, list) else [x]
    w, wn = liste(lg.get('w')), liste(ln.get('w'))
    fragt = {f['id'] for f in felder_schalten(n, V)} & {'leistung', 'leistung_0', 'ls_max'}
    if fragt and 0 < len(w) <= len(wn) and w != liste(la.get('w'))[:len(w)] and all((_zahl(x) or 0) >= max(1, WATT_AB.get(n['vorlage'], 0)) for x in w):
        ln['w'] = w + wn[len(w):] if isinstance(ln.get('w'), list) else w[0]
        _schwellen_folgen(n0, n)
    return n


def modus_block(g, V0, vid, mid, alt=None, gemerkt=None):
    """ein anderer Modus -> der Block neu aus dem Vorschlag des Modus (so verschwinden die Werte des alten Modus); Name, Leistungsmessung und Schalter bleiben. MODUS_BLEIBT_V1: mit alt (dem
    Modus von g) bleibt auch, was der Mensch gegenueber dessen Vorschlag geaendert hat, soweit der neue Modus es kennt (Freigabe, Sperren, Zeiten, Reihenfolge, Leistung, fertig bis ...);
    gemerkt: der Block, wie er in diesem Modus zuletzt war -- hin und zurueck verliert nichts."""
    g = _d(g)
    v = neu(vid, modus_setzen(V0, vid, mid), g.get('name'))
    n = dict(_kopie(gemerkt), name=v['name']) if gemerkt else v
    n0 = _kopie(n)
    m = _d(g.get('leistung')).get('messung')
    if isinstance(m, str) or gemerkt:
        n['leistung'] = dict(_d(n.get('leistung')), messung=m if isinstance(m, str) else None)
    sn, sg = _d(n.get('schalten')), _d(g.get('schalten'))
    if sn.get('art') == sg.get('art') == 'schalter':   # derselbe Stecker, auch wenn der Kontakt im anderen Modus anders heisst
        for k, x in zip(_l(sn.get('kontakte')), _l(sg.get('kontakte'))):
            if isinstance(k, dict) and _d(x).get('entity'):
                k['entity'] = _d(x)['entity']
    if alt is None:
        return n
    a = neu(vid, modus_setzen(V0, vid, alt), g.get('name'))
    if g.get('rang') is not None and g.get('rang') != a.get('rang'):
        n['rang'] = g['rang']
    ln, la, lg = _d(n.get('leistung')), _d(a.get('leistung')), _d(g.get('leistung'))
    if ln.get('art') == la.get('art') and lg.get('w') is not None and lg.get('w') != la.get('w') and isinstance(lg['w'], list) == isinstance(la.get('w'), list):
        ln['w'] = _kopie(lg['w'])
    s_alt, s_neu = _d(a.get('schutz')), _d(g.get('schutz'))
    if nur_geplant(_vs(n, modus_setzen(V0, vid, mid))):   # GEPLANT_FRAGEN_V1: Mindestlauf, Pause und Zeitfenster fragt dieser Weg nicht -- unsichtbar mitgenommen hielten sie den Stecker an
        s_alt, s_neu = ({k: w for k, w in x.items() if k in ('freigabe', 'sperren')} for x in (s_alt, s_neu))
    n['schutz'] = _behalten(_d(n.get('schutz')), s_alt, s_neu)
    zn, za, zg = _d(n.get('ziel')), _d(a.get('ziel')), _d(g.get('ziel'))
    helfer = zn.get('modus') in POPUP_MODI
    if zn.get('art') == za.get('art'):
        for k, w in zg.items():
            if k not in ('art', 'modus') and w != za.get(k) and (k in zn or k == 'anmeldung_helfer' and helfer):
                zn[k] = _wert_vor_text(w) if k == 'fertig_bis' and not helfer else _kopie(w)
        if helfer and zg.get('modus') in POPUP_MODI and 'anmeldung_helfer' not in zg:
            zn.pop('anmeldung_helfer', None)
    wn, wa, wg = _d(n.get('woraus')), _d(a.get('woraus')), _d(g.get('woraus'))
    un, ua, ug = (_d(_d(x.get('gern')).get('ueberschuss')) for x in (wn, wa, wg))
    if un and ua and ug and len(_l(un.get('ein_w'))) == len(_l(ug.get('ein_w'))) and _d(ln).get('art') == la.get('art'):
        wn['gern'] = _behalten(_d(wn.get('gern')), _d(wa.get('gern')), _d(wg.get('gern')))
    for k in ('noetig', 'budget'):
        if k in wn and k in wa and k in wg and wg[k] != wa[k]:
            wn[k] = _kopie(wg[k])
    u0, u = (_d(_d(_d(x.get('woraus')).get('gern')).get('ueberschuss')) for x in (n0, n))
    if (u0.get('ein_w'), u0.get('aus_w')) == (u.get('ein_w'), u.get('aus_w')):   # die Leistung kam mit: die Schwellen des neuen Wegs gehoeren zu ihr, nicht zur Vorlage
        _schwellen_folgen(n0, n)
    return n


def _wert_vor_text(w):
    """fertig bis als Verweis -> die Uhrzeit, die als Vorgabe gilt."""
    return _kopie(_d(w).get('vorgabe')) if isinstance(w, dict) else w


def freigabe_nur(vs):
    """HEIZSTAB_FREIGABE_V1: die App regelt nicht, sie gibt nur frei oder sperrt (wie basis/treiber_geraet.py) -- nach Schwellen, Zeiten und Reihenfolge fragt hier niemand."""
    return vs.get('vorlage') == 'heizstab_freigabe'


def nur_geplant(vs):
    """GEPLANT_FRAGEN_V1: die Steuerung rechnet nur die Startzeit (empfehlen, Start planen, Fernstart). Sie haelt so ein Geraet nie mitten im Lauf an und richtet sich dort weder nach
    Zeitfenstern noch nach Schwellen oder Quellen -- danach fragt der Assistent also auch nicht."""
    return _d(vs.get('ziel')).get('modus') in POPUP_MODI or _d(vs.get('schalten')).get('art') == 'empfehlung'


MODUS_MERKMALE = ('schalten.art', 'schalten.normal', 'ziel.art', 'ziel.modus')


def modus_von(g, V0):
    """ein fertiger Block -> der Modus seiner Vorlage, zu dem er gehoert; ohne modi None. MODUS_ERKANNT_V1: die Art des Schaltens muss stimmen, danach zaehlt, was am besten passt. Der Block
    traegt, was der Mensch eingetragen hat (die gewohnte Betriebsart, die geplante Warmwassermenge), der Vorschlag nicht: Gleichheit in allem erkannte so ein Geraet nie wieder."""
    vid = _d(g).get('vorlage')
    art, *rest = MODUS_MERKMALE
    M = []
    for m in modi(V0.get(vid)):
        vs = modus_setzen(V0, vid, m['id'])[vid]['vorschlag']
        if _pfad_lesen(g, art) == _pfad_lesen(vs, art):
            M.append((sum(_pfad_lesen(g, k) == _pfad_lesen(vs, k) for k in rest), m['id']))
    return max(M, key=lambda x: x[0])[1] if M else modus_vorgabe(V0.get(vid))   # bei Gleichstand der erste


def modus_ist(g, V):
    v = _d(V.get(_d(g).get('vorlage')))
    return v.get('_modus') if v.get('_modus') in [m['id'] for m in modi(v)] else modus_vorgabe(v)


def modus_wie(g, V):
    """GERAET_KURZ_V1: die Erklaerung des gewaehlten Weges fuer die Seite danach, sonst ''."""
    m = next((m for m in modi(_d(V.get(_d(g).get('vorlage')))) if m['id'] == modus_ist(g, V)), None)
    if m and _wasser_neu(g, V) and m['id'] in WA_MODUS:   # WARMWASSER_PLAN_V1
        return WA_MODUS[m['id']] + '\n\n'
    return m['hinweis'] + '\n\n' if m and m['hinweis'] else ''


def v2(g):
    """traegt der Block etwas aus GERAET_V2 (Modus, normal an, Ziel einmal mit Dauer/Fertig, Akku/Netz in woraus)?"""
    z, w = _d(g.get('ziel')), _d(g.get('woraus'))
    return ('modus' in z or _d(g.get('schalten')).get('normal') == 'an' or (z.get('art') != 'frist' and any(k in z for k in ('dauer_min', 'fertig_w', 'fertig_min')))
            or any(_d(w.get(t)).get(k) is not None for t in ('gern', 'noetig') for k in ('akku_bis_pct', 'netz_bis_ct')))


def fassung_bilden(g):
    """-> der Block mit fassung GERAET_V2, wenn er etwas aus V2 traegt; sonst unveraendert (Entwurf wie 1.14.0)."""
    return dict(g, fassung=GERAET_FASSUNG_V2) if v2(g) else g


def block_md5(b):
    """NACHEINANDER_V1: die Kennung eines Blocks (oder None) -- der Motor vergleicht sie mit dem, der gerade gilt (motor.py block_md5 rechnet genauso)."""
    return hashlib.md5(json.dumps(b, sort_keys=True, ensure_ascii=True).encode()).hexdigest() if isinstance(b, dict) else None


GRUND_KLAR = ((r'nacheinander|inzwischen', 'das Ger\u00e4t wurde inzwischen an anderer Stelle ge\u00e4ndert. Bitte den Assistenten schlie\u00dfen und neu \u00f6ffnen.'),
              (r'ist scharf', 'das Ger\u00e4t ist eingeschaltet. Bitte erst in der Einrichtung unter \u201eGer\u00e4te\u201c ausschalten, dann noch einmal.'),
              (r'Stellweg-Test', 'der Schalt-Test des Ger\u00e4ts l\u00e4uft gerade. Bitte danach noch einmal.'),
              (r'R\u00fcckzug', 'das Ger\u00e4t wird gerade ausgeschaltet. Bitte in ein paar Minuten noch einmal.'),
              (r'schalten status --|unbekannt.*Schl', 'das kann erst eine neuere Fassung der App. Bitte zuerst die App aktualisieren.'),
              (r'rund um die Uhr', 'ohne F\u00fchler im Raum braucht sie eine Tagesmenge, sonst heizt sie bei K\u00e4lte den ganzen Tag. Bitte unter \u201eWoraus darf es laufen?\u201c eintragen.'),
              (r'zwei Schreiber', 'das schaltet schon etwas anderes in der App. Bitte unter \u201eWomit wird es geschaltet?\u201c etwas anderes w\u00e4hlen.'))


def satz_text(g, lies):
    """der ganze Satz: wann (regel_text) und womit (programm.satz)."""
    a, b = regel_text(g, lies), _prog.satz(_d(g.get('schalten')))
    a = a and a.replace('die Steuerung', 'die App').replace('Die Steuerung', 'Die App')   # ein Wort fuer den, der schaltet
    return a and (a + '\n\n' + b if b else a)


def lies_angabe(g, lies, kennwerte):
    """SATZ_ANGABE_V1 (29.12.2026): das Ladeziel am Puffer nennt das Haus selbst (Kennwert waermepumpe.ziel_c); im Satz geht es dem Regler in Home Assistant vor, wie im Treiber und im
    Plan. Ohne ihn stand dort die Vorgabe 50, sobald es den Regler nicht gab. kennwerte: {platz: {name: Wert}} aus GET standort. -> lies. Rein, wirft nie."""
    v = _d(_d(_d(g).get('ziel')).get('w')).get('puffer_ziel_temp')
    w = _zahl(_d(_d(kennwerte).get('waermepumpe')).get('ziel_c'))
    e = v.get('entity') if isinstance(v, dict) else None
    if w is None or not isinstance(e, str):
        return lies
    return lambda x: {'state': str(w), 'attributes': {}} if x == e else lies(x)


def regel_text(g, lies):
    """die Regel eines Geraets als ein Satz. lies(entity) -> {'state', 'attributes'} oder None. Kann der Satz nicht gebildet werden: None."""
    try:
        satz = _satz.satz(g, {e: s for e, s in ((e, lies(e)) for e in entities(g)) if s is not None})
        satz = satz and satz.replace('die Steuerung', 'die App').replace('Die Steuerung', 'Die App')   # ein Wort fuer den, der schaltet
    except Exception:   # noqa: BLE001 -- ein Block aus einer anderen Fassung: dann eben kein Satz
        return None
    e_, R_ = _d(_d(g.get('ziel')).get('fertig_bis')).get('entity'), _l(_d(g.get('ziel')).get('fertig_regeln'))
    zeit = re.search(r'fertig bis (\d\d:\d\d) Uhr', satz)
    if not zeit and not R_:
        return satz
    n_ = e_ and (_d(_d(lies(e_)).get('attributes')).get('friendly_name') or e_)
    if R_:   # FRIST_REGEL_V1: die Fristen je Tageszeit nennt schon der Satz (geraet_satz.py _fertig_bis)
        alt = _satz._fertig_bis(g['ziel'], None)
        return satz.replace(alt, '%s oder zu der Zeit aus \u201e%s\u201c' % (alt, n_)) if e_ and alt else satz
    elif e_:   # GERAET_WAHL_V2: die Zeit kommt jedes Mal neu aus dem Feld; ist es leer, gilt die Vorgabe
        vor = _wert_vor_text(g['ziel']['fertig_bis'])
        neu = 'fertig bis %s Uhr (oder zu der Zeit aus \u201e%s\u201c)' % (vor, n_) if isinstance(vor, str) and vor else 'fertig bis zu der Zeit aus \u201e%s\u201c' % n_
    else:
        return satz
    return satz.replace(zeit.group(0), neu)



def _raum_jetzt(s):
    """die Raumtemperatur, die ein Fuehler oder ein Raumthermostat gerade misst; ein Regler fuer die Wunschtemperatur misst nichts."""
    a = _d(_d(s).get('attributes'))
    x = _zahl(a.get('current_temperature'))
    return x if x is not None else _zahl(_d(s).get('state')) if a.get('device_class') == 'temperature' and a.get('unit_of_measurement') == '\u00b0C' and 'min' not in a else None


def kurz_heizung(g, lies):
    """ELEKTROHEIZUNG_V1: was an einer Elektroheizung gilt, als Zeilen [[Wort, Wert]]. Kann eine Zeile nicht gebildet werden, fehlt nur sie."""
    Z = {e: s for e, s in ((e, lies(e)) for e in entities(g)) if s is not None}
    w, c = lambda v: _satz.wert(v, Z), lambda v: _satz._mit(v, '\u00b0C')
    z, sch, wo, wa, zusatz = _d(g.get('ziel')), _d(g.get('schalten')), _d(g.get('woraus')), _d(g.get('waerme')), g.get('vorlage') == 'heizkoerper_elektrisch'
    frei = _d(_d(g.get('schutz')).get('freigabe'))
    L, plus = [], w(z.get('plus_k')) if 'plus_k' in z else w(wa.get('plus_k'))
    if frei.get('entity') and str(_d(lies(frei['entity'])).get('state')) != str(frei.get('wert', 'on')):   # zuerst: solange der Sperrschalter aus ist, gilt der Rest nicht
        L.append(['Gerade', 'heizt nicht, der Sperrschalter \u201e%s\u201c steht auf Aus' % (_d(_d(lies(frei['entity'])).get('attributes')).get('friendly_name') or frei['entity'])])
    if z.get('art') == 'temperatur_halten':
        G, h = [x for x in _l(z.get('fuehler')) if isinstance(x, dict)], w(z.get('hysterese_k')) or 0
        S = [(gr, w(_d((_l(gr.get('entities')) or [None])[0]).get('soll', z.get('soll')))) for gr in G]
        S = S[:1] if len({s for _g, s in S}) == 1 else S
        for gr, s in S:
            n = _gruppe_name(gr, len(S))
            t = next((x for x in (_raum_jetzt(lies(e)) for e in entities(gr.get('entities'))) if x is not None), None)
            L.append(['Raum' + n, ('jetzt %s, ' % c(round(t, 1)) if t is not None else '') + 'an unter %s, aus ab %s' % (c(s - h), c(s)) if s is not None else 'nach dem eingestellten Wert'])
            if s is not None and plus:
                L.append([('Mit viel PV-Strom' if zusatz else 'Mit g\u00fcnstigem Strom') + n, 'bis %s' % c(s + plus)])
    elif sch.get('art') == 'thermostat':
        L += [['Raum', 'regelt das eigene Thermostat']] + ([['Mit g\u00fcnstigem Strom', 'bis %s Grad w\u00e4rmer' % _satz.zahl_text(plus)]] if plus else [])
    if w(wo.get('draussen_unter_c')) is not None:
        L.append(['Drau\u00dfen', 'nur unter %s im Tagesmittel' % c(w(wo['draussen_unter_c']))])
    ge = _d(wo.get('gern'))
    akku, ct = w(ge.get('akku_bis_pct')), w(ge.get('netz_bis_ct'))
    dazu = (['Akku bis %s %%' % _satz.zahl_text(akku)] if akku is not None else []) + (['Netz bis %s ct' % _satz.zahl_text(ct)] if ct is not None else [])
    if _d(wo.get('noetig')).get('immer') is True:
        L.append(['Strom', 'auch aus dem Netz, heizt vor, wenn er g\u00fcnstig ist'])
    elif zusatz:
        L.append(['Strom', ('nur PV-\u00dcberschuss' + (', dazu ' + ' und '.join(dazu) if dazu else '')) if ge.get('ueberschuss') else ('nur, wenn die kWh h\u00f6chstens %s ct kostet' % _satz.zahl_text(ct) if ct is not None and ge.get('absicht') is False else 'wenn die App es f\u00fcr g\u00fcnstig h\u00e4lt')])
    elif wa.get('bauart') == 'speicher':
        L.append(['Strom', 'l\u00e4dt, wenn er g\u00fcnstig ist'])
    b = _budget_gilt(g)
    if w(b.get('max_kwh')) is not None:
        mv = w(b.get('max_kwh_vorladen'))
        L.append(['H\u00f6chstens', '%s kWh am Tag' % _satz.zahl_text(w(b['max_kwh'])) + (', mit viel PV-Strom %s kWh' % _satz.zahl_text(mv) if mv is not None and mv != w(b['max_kwh']) else '')])
    zf = _l(_d(g.get('schutz')).get('zeitfenster'))
    if zf:
        L.append(['Zeiten', ', '.join('%s bis %s Uhr' % tuple(p) for p in zf)])
    return L


def kurz(g, lies, smart=False):
    """BLAETTERN_V1 (smart: am Ger\u00e4t gibt es SmartStart, programm.smart): die Regel eines Haushaltsgeraets als kurze Zeilen [[Wort, Wert]] fuer die Seite; alles andere [] (dann steht der Satz da)."""
    z, sch = _d(g.get('ziel')), _d(g.get('schalten'))
    if _satz.ist_elektroheizung(g):
        return kurz_heizung(g, lies)
    if z.get('art') != 'einmal':
        return []
    fb, R_ = z.get('fertig_bis'), _l(z.get('fertig_regeln'))
    vor = _wert_vor_text(fb) if isinstance(fb, dict) else fb
    L = [['Start', 'du startest, die App nennt die beste Zeit' if sch.get('art') == 'empfehlung' else '@von selbst, sobald am Ger\u00e4t %s' % ('SmartStart gestartet oder MobileStart (Fernstart) an ist' if smart else 'der Fernstart an ist') if sch.get('art') == 'fernstart' else '@von selbst zur g\u00fcnstigsten Zeit' + (', nachdem du am Ger\u00e4t Start gedr\u00fcckt hast' if z.get('start_erkennen') is True else ', nachdem du es angemeldet hast' if z.get('modus') == 'start_planen' else '')]]
    L += [['Fertig bis', '%s Uhr, wenn ab %s Uhr bereit' % (x['bis'], x['ab'])] for x in R_] if R_ else [['Fertig bis', '%s Uhr' % vor]] if isinstance(vor, str) and vor else []
    for i, x in enumerate(R_):   # zwischen "bis" und der naechsten Zeit bereit: das ist erst morgen dran (Zweitpruefer 11, C3)
        n = R_[(i + 1) % len(R_)]
        if len(R_) > 1 and x['ab'] < x['bis'] < n['ab']:
            L.append(['Fertig bis', '%s Uhr am n\u00e4chsten Tag, wenn zwischen %s und %s Uhr bereit' % (x['bis'], x['bis'], n['ab'])])
    if _l(z.get('start_zeiten')):   # START_ZEITEN_V1
        L.append(['Startet nur', ', '.join('%s bis %s Uhr' % tuple(p) for p in z['start_zeiten'])])
    if sch.get('programm'):
        L.append(['Programm', 'w\u00e4hlst du am Ger\u00e4t'])
    if _zahl(z.get('kwh')) is not None:
        L.append(['Verbrauch', 'etwa %s kWh je Lauf' % ('%.2g' % _zahl(z['kwh'])).replace('.', ',')])
    if _zahl(z.get('dauer_min')) is not None:
        L.append(['Laufzeit', 'etwa %d Minuten' % _zahl(z['dauer_min'])])
    return [[a, b.lstrip('@')] for a, b in L]


PROG_NORMAL = 'Welches Programm zeigt das Ger\u00e4t, wenn du es einschaltest?'
PROG_WECKEN = 'Die App darf das Ger\u00e4t zum Start einschalten'
PROG_OHNE = 'Wie weiter?'
PROG_NOCH = 'Ich habe es eingeschaltet \u2013 noch einmal nachsehen'
PROG_OHNE_JA = 'Ohne Programme weiter \u2013 die App dr\u00fcckt nur auf Start, solange das Ger\u00e4t eingeschaltet ist. Achte dann selbst darauf, dass kein Pflegeprogramm gew\u00e4hlt ist'
PROG_WIE = ('Du w\u00e4hlst dein Programm wie gewohnt am Ger\u00e4t. Die App merkt es sich und startet es zur besten Zeit. Schaltet sich das Ger\u00e4t bis dahin aus, ist die Wahl dort verloren. '
            'Deshalb darf die App es zum Start wieder einschalten.')
PROG_STUMM_NOCH = 'Das Ger\u00e4t nennt seine Programme noch immer nicht. Nach dem Einschalten dauert es manchmal eine Minute. Du kannst auch ohne Programme weitermachen und es sp\u00e4ter nachholen.'
PROG_EIN = ('Stellst du das Ger\u00e4t auf SmartStart, schaltet es sich manchmal aus, bevor die App es starten kann. Programm und Einstellungen beh\u00e4lt es. '
            'Die App kann es dann zur besten Zeit einschalten, und es l\u00e4uft los.')   # SMART_EIN_V1
PROG_STUMM = 'Das Ger\u00e4t nennt seine Programme gerade nicht. Schalte es bitte kurz ein und sieh dann noch einmal nach.'


def grund_klar(x):
    """GRUND_KLAR_V1: die Antwort des Motors -> ein Satz f\u00fcr Laien, sonst sein Wortlaut."""
    x = str(x or 'vom Motor abgelehnt')
    return next((t for m, t in GRUND_KLAR if re.search(m, x)), x)[:200]


def uebernehmen_body(gid, g, von, an=False, vorher=None):
    """-> der Body fuer POST /api/v1/standort (Vertrag par. 3): aktion geraet_uebernehmen, id, der Block (fassung GERAET_V2 nur mit Feldern aus V2,
    wie basis.anlage.vorlage_modus -- ein V1-Block bleibt V1), von."""
    return dict({'aktion': 'geraet_uebernehmen', 'id': gid, 'geraet': _kopie(fassung_bilden(g)), 'von': str(von or 'Assistent')[:60],
                 'vorher': block_md5(vorher)}, **({'an': True} if an else {}))   # GERAET_AN_V1


def belegt_aus(standort, zustand):
    """ids, die ein neues Geraet nie bekommt: die Dinge im Overlay der App (GET standort) und die Geraete im Zustand des Motors."""
    B = {_d(d).get('id') for d in _l(_d(_d(standort).get('overlay')).get('dinge_dazu'))}
    B |= {_d(e).get('id') for e in _d(_d(zustand).get('geraete')).values()}
    return {x for x in B if isinstance(x, str)}


# ---- Felder je Schritt: [Feld] (rein; der Flow macht daraus das Formular)
def felder_user(g, V, an=None):
    p = _d(an).get('platz')   # GERAET_AN_V1: an einem vorhandenen Geraet steht der Name schon fest
    O = [(vid, t_) for vid, t_ in art_wahl(V, (g or {}).get('vorlage') or PLATZ_VORLAGE.get(p)) if p != 'heizstab' or vid in HEIZSTAB_PLATZ]
    O = sorted(O, key=lambda x: x[0] != 'elektroboiler') if p == 'heizstab' else O
    vor = (g or {}).get('vorlage') or PLATZ_VORLAGE.get(p)
    nam = (g or {}).get('name')
    nam = None if g and nam == anzeige(_d(V.get(g.get('vorlage'))), g.get('vorlage')) else nam   # NAME_FREI_V1: wer nichts eintippt, bekommt den Namen der Vorlage, auch nach einem Wechsel
    return [{'id': 'vorlage', 'k': 'Was ist es?', 'art': 'wahl', 'optionen': O, 'vor': vor if vor in dict(O) else None, 'pflicht': True}] + ([] if an else [
            {'id': 'name', 'k': 'Name (leer: wie in Home Assistant)', 'art': 'text', 'vor': nam, 'pflicht': False}])


WASCHT = re.compile(r'wasch|trockner|sp\u00fcl|spuel', re.I)   # solche Geraete darf niemand mitten im Lauf ausschalten


def felder_heizart(g, V, wahl):
    """ELEKTROHEIZUNG_V1: drei Fragen, aus denen die Vorlage folgt. wahl: {'wie', 'womit', 'misst'}, was schon gesagt ist. Ohne PV gibt es keinen Zusatz aus Ueberschuss."""
    pv = 'heizkoerper_elektrisch' in V and not V['heizkoerper_elektrisch'].get(OHNE_PV)
    return ([{'id': 'h_wie', 'k': H_WIE, 'art': 'wahl', 'optionen': list(H_WIE_O), 'vor': wahl.get('wie') or 'raum', 'pflicht': True}] if pv else []) \
        + [{'id': 'h_womit', 'k': H_WOMIT, 'art': 'wahl', 'optionen': list(H_WOMIT_O), 'vor': wahl.get('womit') or 'schalter', 'pflicht': True},
           {'id': 'h_misst', 'k': H_MISST, 'art': 'wahl', 'optionen': list(H_MISST_O), 'vor': wahl.get('misst'), 'pflicht': True}]


def nimm_heizart(g, V, W, F):
    """-> (Block der passenden Vorlage, Befunde). Der Name bleibt, wenn er ein eigener ist."""
    vid = ELEKTRO_VORLAGE.get((W.get('h_wie') or 'raum', W.get('h_womit')))
    if not F and vid is None:
        F['h_womit'] = 'heizart_pv'
    if F:
        return g, F
    n = g.get('name')
    return nimm_user(g, V, {'vorlage': vid, 'name': None if n == anzeige(_d(V.get(g.get('vorlage'))), g.get('vorlage')) else n}, F)


def felder_modus(g, V):
    M, ist = modi(V.get(g.get('vorlage'))), modus_ist(g, V)   # GERAET_UEBERNEHMEN_V1: nur, wenn die Vorlage welche traegt
    n = g.get('name') or ''
    if WASCHT.search(n) and n != anzeige(_d(V.get(g.get('vorlage'))), g.get('vorlage')):
        M = [m for m in M if m['id'] != 'ueberschuss' or ist == 'ueberschuss']
    if ist != 'ueberschuss' and _d(V.get(g.get('vorlage'))).get(OHNE_PV_HAUS):
        M = [m for m in M if m['id'] != 'ueberschuss']
    return [{'id': 'modus', 'k': MODUS_FRAGE, 'art': 'wahl', 'optionen': [(m['id'], m['text']) for m in M], 'vor': ist, 'pflicht': True}] if M else []


def felder_schalten(g, V):
    vs = _vs(g, V)
    sch, L = _d(g.get('schalten')), []
    art = _d(vs.get('schalten')).get('art')
    if art == 'schalter':
        vk = _l(_d(vs['schalten']).get('kontakte'))
        ist = {k.get('id'): k.get('entity') for k in _l(sch.get('kontakte')) if isinstance(k, dict)}
        eins = _ein_heizkoerper(g)
        for i, k in enumerate(vk[:1] if eins else vk):
            n = ('Schalter' if i == 0 else 'Schalter der %d. Heizung' % (i + 1) + OPT) if _d(vs.get('waerme')) else 'Schalter' if len(vk) == 1 or eins else ('Schalter Stufe %d' % (i + 1) + ('' if i == 0 else OPT))
            L.append(_f_ent('kontakt_%d' % i, n, ist.get(_d(k).get('id')), DOM_SCHALTER, pflicht=(i == 0)))
    elif art == 'thermostat':   # STROMHEIZUNG_FRAGEN_V1
        L.append(_f_ent('thermostat', W_THERMOSTAT, sch.get('entity'), DOM_THERMOSTAT, pflicht=True))
    elif art == 'betriebsart' and BETRIEBSART:   # BETRIEBSART_V1: erst die Entity, dann ihre Betriebsarten zur Wahl
        L.append(_f_ent('ba_entity', BA_ENTITY, sch.get('entity'), DOM_BETRIEBSART, pflicht=True))
        bo = _d(_d(V.get(g.get('vorlage'))).get('_ba_optionen'))
        O = bo.get('optionen') if bo.get('entity') == sch.get('entity') and isinstance(bo.get('optionen'), list) else None
        ist = {_d(x).get('id'): _d(x).get('wert') for x in _l(sch.get('stufen'))}
        T = [(o, o) for o in O or ()]
        if sch.get('entity'):   # MODUS_ERKANNT_V1: was gewaehlt ist, steht da und laesst sich abwaehlen, auch wenn Home Assistant es gerade nicht nennt (Geraet offline, Betriebsart weg)
            T += [(w, w + BA_FEHLT) for w in dict.fromkeys([sch.get('normal'), *ist.values()]) if isinstance(w, str) and w and w not in (O or ())]
        O = [o for o, _t in T]
        if O:
            L.append({'id': 'ba_normal', 'k': BA_NORMAL, 'art': 'wahl', 'optionen': T, 'vor': sch.get('normal') if sch.get('normal') in O else None, 'pflicht': True})
            vst = _l(_d(vs['schalten']).get('stufen'))
            for i, x in enumerate(vst):
                w_ = ist.get(_d(x).get('id'))
                L.append({'id': 'ba_stufe_%d' % i, 'k': _ba_stufe_text(i, _d(x).get('id'), len(vst), _wasser_neu(g, V)) + ('' if i == 0 else OPT), 'art': 'wahl', 'optionen': T + ([] if i == 0 else [(BA_KEINE, 'Keine')]),
                          'vor': w_ if w_ in O else None, 'pflicht': i == 0})
    elif art == 'fernstart' and FERNSTART:   # FERNSTART_V1
        K0 = (_l(sch.get('kontakte')) or [None])[0]
        L.append(_f_ent('fs_knopf', FS_KNOPF, _d(K0).get('entity'), DOM_KNOPF + _prog.DOM_START, pflicht=True))
        L.append(_f_ent('fs_status', FS_STATUS, _d(sch.get('status')).get('entity'), DOM_STATUS, pflicht=True))
    elif art == 'zahl':
        b = _l(sch.get('bereich')) or _l(_d(vs['schalten']).get('bereich'))
        L.append(_f_ent('zahl', 'Einstellung in Home Assistant (Zahl)', sch.get('entity'), DOM_ZAHL, pflicht=True))
        L.append(_f_zahl('zahl_min', 'kleinster Wert', b[0] if len(b) == 2 else None, lo=-100000, hi=100000))
        L.append(_f_zahl('zahl_max', 'gr\u00f6\u00dfter Wert', b[1] if len(b) == 2 else None, lo=-100000, hi=100000))
        L.append(_f_zahl('zahl_schritt', 'Schrittweite', sch.get('schritt', _d(vs['schalten']).get('schritt')), lo=0.001, hi=100000))
    elif art == 'leistung':   # LEISTUNG_V1
        L.append(dict(_f_ent('ls_entity', LS_ENTITY, sch.get('entity'), DOM_ZAHL, pflicht=True), null=True))
        if sch.get('entity') and (_d(V.get(g.get('vorlage'))).get('_ls_ohne_einheit') == sch['entity'] or sch.get('einheit') in LS_EINHEITEN):
            L.append({'id': 'ls_einheit', 'k': LS_EINHEIT, 'art': 'wahl', 'optionen': [(x, x) for x in LS_EINHEITEN],
                      'vor': sch.get('einheit') if sch.get('einheit') in LS_EINHEITEN else None, 'pflicht': True})
        L.append(_f_zahl('ls_max', LS_MAX, _d(g.get('leistung')).get('w'), lo=1, hi=100000, einheit='W'))   # unter 50 W: gemeint war kW (nimm_schalten)
        L.append(_f_zahl('ls_min', LS_MIN + OPT, sch.get('min_w') or None, pflicht=False, lo=0, hi=100000, einheit='W'))
    le, lv = _d(g.get('leistung')), _d(vs.get('leistung'))
    lo = 1 if _d(_d(_d(vs.get('woraus')).get('gern')).get('ueberschuss')).get('bezug_zaehlt') is True else 0   # BEZUG_V1: mit 0 W ginge es nie aus
    if lv.get('art') == 'stufen':
        vk = _l(_d(vs['schalten']).get('stufen' if art == 'betriebsart' else 'kontakte'))   # BETRIEBSART_V1: je Betriebsart eine Stufe
        w = _l(le.get('w')) if isinstance(le.get('w'), list) else [le['w']] if _zahl(le.get('w')) is not None else []
        wv = _l(lv.get('w'))
        I, J = ([_d(k).get('id') for k in x] for x in (_l(sch.get('stufen' if art == 'betriebsart' else 'kontakte')), vk))
        if I and not _ein_heizkoerper(g) and I == [k for k in J if k in I]:   # MODUS_ERKANNT_V1: der Block zaehlt nur die Stufen, die es gibt -- eine ausgelassene in der Mitte schoebe sonst die Leistungen
            w = [w[I.index(k)] if k in I and I.index(k) < len(w) else wv[i] if i < len(wv) else None for i, k in enumerate(J)]
        for i in range(1 if _ein_heizkoerper(g) else max(len(vk), 1)):
            L.append(_f_zahl('leistung_%d' % i, 'Leistung (W)' if _ein_heizkoerper(g) else ('Leistung Stufe %d (W)' % (i + 1)) if art != 'betriebsart' or i == 0 else 'Leistung des Heizstabs dazu (W)' + OPT if _wasser_neu(g, V) and i == 1 else ('Leistung Stufe %d zus\u00e4tzlich (W)' % (i + 1)), w[i] if i < len(w) else (wv[i] if i < len(wv) else None),
                             pflicht=(i == 0), lo=lo if i == 0 else 0, hi=100000, einheit='W'))
    elif lv.get('art') == 'fest':
        mehrere = len(_l(_d(vs['schalten']).get('kontakte'))) > 1
        L += _f_wert('leistung', W_STROM if art == 'thermostat' else 'Leistung aller zusammen (W)' if mehrere else 'Leistung (W)', le.get('w'), lv.get('w'), lo, W_GRENZEN['watt'][1] if _d(vs.get('waerme')) else 100000, 'W')
    m = le.get('messung')
    pm = _d(vs.get('ziel')).get('modus') == 'start_planen'   # GERAET_V2: start_planen erkennt am Strom, wann das Geraet fertig ist (ANLAGE_V23)
    alle = ' (optional, nur wenn sie alle zusammen misst)' if _d(vs.get('waerme')) and len(_l(_d(vs['schalten']).get('kontakte'))) > 1 else OPT
    L.append(_f_ent('messung', 'Leistungsmessung' + ('' if pm else alle), m if isinstance(m, str) else None, ['sensor'], pflicht=pm, w=True))
    return L


def _ein_heizkoerper(g):
    """ELEKTROHEIZUNG_V1: jeder Heizkoerper ist ein eigenes Geraet mit eigenem Schalter; nur wer schon zwei an einem Geraet hat, sieht beide."""
    return g.get('vorlage') == 'heizkoerper_elektrisch' and sum(1 for k in _l(_d(g.get('schalten')).get('kontakte')) if _d(k).get('entity')) < 2


def teilbar(g):
    """AUFTEILEN_V1 (27.12.2026): ein Geraet mit zwei Heizkoerpern, die jeder ihren eigenen Schalter haben -- daraus lassen sich zwei einzelne machen."""
    s = _d(_d(g).get('schalten'))
    return APP_KANN['elektroheizung'] and _d(g).get('vorlage') == 'heizkoerper_elektrisch' and s.get('art') == 'schalter' and _d(g.get('ziel')).get('art') in ('temperatur_halten', 'ueberschuss') \
        and len(_l(s.get('kontakte'))) > 1 and all(_d(k).get('entity') for k in s['kontakte'])


def eigene_messung(e, Z, R):
    """die Leistung, die genau zu diesem Schalter gehoert: sensor.<name>_... neben switch.<name>, sonst die einzige am selben Geraet; sonst None."""
    watt = [x for x in sorted(Z) if x.startswith('sensor.') and _d(_d(Z.get(x)).get('attributes')).get('unit_of_measurement') in ('W', 'kW')]
    g = _d(R.get(e)).get('geraet')
    for L in ([x for x in watt if x.startswith('sensor.' + e.split('.', 1)[-1] + '_')], [x for x in watt if g is not None and _d(R.get(x)).get('geraet') == g]):
        if len(L) == 1:
            return L[0]
    return None


def _teil_watt(g):
    """was jeder Heizkoerper zieht, soweit es feststeht -> [W oder None]. Eine steigende Liste (1000, 2000) kann je Heizkoerper oder aufsummiert gemeint sein: dann fragt die Seite."""
    n, le = len(g['schalten']['kontakte']), _d(g.get('leistung'))
    w = le.get('w')
    if not isinstance(w, list):
        x = _wert_vor(w)[0]
        return [_ganz(round(x / n)) if x else None] * n
    w = [_zahl(x) for x in w]
    return [_ganz(x) for x in w] if len(w) == n and all(w) and not all(b > a for a, b in zip(w, w[1:])) else [None] * n


def teilen(g, V, Z, R, watt=None):
    """AUFTEILEN_V1: aus einem Geraet mit n Heizkoerpern n einzelne -> [Block]. Jeder behaelt seinen Schalter, seinen Fuehler mit Wunschtemperatur und alles, was fuer beide galt; die
    Tagesmenge wird aufgeteilt (die App zaehlt sie je Heizkoerper selbst), die Schwellen richten sich nach der eigenen Leistung (watt: was der Mensch eingetragen hat)."""
    vk, K, L = _d(_l(_d(_vs(g, V).get('schalten')).get('kontakte'))[0]), g['schalten']['kontakte'], []
    watt = watt or _teil_watt(g)
    for i, k in enumerate(K):
        b = _kopie(g)
        b['name'] = ('%s %s' % (_satz.name_klar(g.get('name') or ''), k.get('id') or i + 1)).strip()[:NAME_MAX]
        b['rang'] = min(999, int(_zahl(g.get('rang')) or 0) + i)
        b['schalten']['kontakte'] = [dict(k, id=vk.get('id'), ziel=vk.get('ziel') if k.get('ziel') is not None else None)]
        b['leistung'] = {'art': 'fest', 'w': watt[i], 'messung': eigene_messung(k['entity'], Z, R)}
        if b['ziel'].get('fuehler'):
            G = [gr for gr in b['ziel']['fuehler'] if _d(gr).get('id') == k.get('ziel')] or b['ziel']['fuehler'][:1]
            b['ziel']['fuehler'] = [dict(G[0], id=vk.get('ziel'))]
        u = _d(_d(_d(b.get('woraus')).get('gern')).get('ueberschuss'))
        if u and watt[i]:   # eine eigene Schwelle ueber dem Vorschlag bleibt so weit darueber
            mehr = max(0, (_zahl((_l(u.get('ein_w')) or [0])[0]) or 0) - _schwellen_vorschlag(g)[0][0]) if u.get('bezug_zaehlt') is True else 0
            ein, aus = _schwellen_vorschlag(b)
            u.update(bezug_zaehlt=True, ein_w=[_ganz(ein[0] + mehr)], aus_w=[_ganz(aus[0] + mehr)])
        bu = _budget_gilt(g)
        if bu:
            je = {f: next((x for x in (_zahl(_d(Z.get(_wert_vor(bu[f])[1])).get('state')), _wert_vor(bu[f])[0]) if x is not None), None) for f in ('max_kwh', 'max_kwh_vorladen') if bu.get(f) is not None}   # der Regler gilt vor seiner Rueckfallzahl
            b['woraus']['budget'] = dict(_kopie(bu), heute_kwh=None, **{f: _ganz(round(x / len(K), 2)) if x is not None else None for f, x in je.items()})
        elif 'budget' in _d(b.get('woraus')):
            b['woraus']['budget'] = None
        L.append(b)
    return L


def teil_satz(b, lies):
    """AUFTEILEN_V1: was der einzelne Heizkoerper bekommt, in einer Zeile."""
    n = lambda e: str(_d(_d(lies(e)).get('attributes')).get('friendly_name') or e)
    m = b['leistung'].get('messung')
    T = ['schaltet \u201e%s\u201c' % n(b['schalten']['kontakte'][0]['entity']), 'gemessen mit \u201e%s\u201c' % n(m) if m else 'ohne eigene Strommessung']
    t = kurz_heizung(b, lies)
    return '; '.join(T + ['%s: %s' % (a, w) for a, w in t if a in ('Raum', 'H\u00f6chstens')])


def _name_glatt(x):
    return ' '.join(str(x or '').split())[:NAME_MAX]


def _heizt_raum(g, vs):
    """ELEKTROHEIZUNG_V1: eine Elektroheizung am Schalter mit eigenem Raumfuehler -- fuer sie gilt die Seite "Wann soll sie heizen?"."""
    return _satz.ist_elektroheizung(g) and _d(vs.get('schalten')).get('art') == 'schalter' and _d(vs.get('ziel')).get('art') == 'temperatur_halten'


def _felder_heizen(g, V):
    """ELEKTROHEIZUNG_V1: Raum, Aussentemperatur oder beides. Wer immer warm haelt, braucht den Raumfuehler; ein Zusatz mit PV-Ueberschuss darf auch allein nach draussen gehen."""
    vs = _vs(g, V)
    z, zv, zusatz = _d(g.get('ziel')), _d(vs.get('ziel')), not _d(vs.get('waerme'))
    nach_raum = z.get('art') != 'ueberschuss'
    z = z if nach_raum else dict(_kopie(zv), fuehler=_l(zv.get('fuehler'))[:1])
    L = [{'id': 'nach_raum', 'k': H_NACH_RAUM, 'art': 'bool', 'vor': nach_raum, 'pflicht': False}] if zusatz and APP_KANN['elektroheizung'] else []
    G, GV = _l(z.get('fuehler')), {gr.get('id'): gr for gr in _l(zv.get('fuehler')) if isinstance(gr, dict)}
    for gr in G:
        gid, n = gr.get('id'), _gruppe_name(gr, len(G))
        ents = [x.get('entity') if isinstance(x, dict) else x for x in _l(gr.get('entities'))]
        L.append(dict(_f_ent('fuehler_%s' % gid, H_FUEHLER + n, [x for x in ents if x] or None, _dom_thermo(), pflicht=True, viele=True), raum=True))
        v0 = (_l(_d(GV.get(gid)).get('entities')) or [None])[0]
        if isinstance(v0, dict) and 'soll' in v0:
            L += _f_wert('soll_%s' % gid, 'Wunschtemperatur' + n + ' (\u00b0C)', _d((_l(gr.get('entities')) or [None])[0]).get('soll', v0['soll']), v0['soll'], *W_GRENZEN['soll'], '\u00b0C')
    if 'soll' in zv:
        L += _f_wert('soll', 'Wunschtemperatur (\u00b0C)', z.get('soll', zv['soll']), zv['soll'], *W_GRENZEN['soll'], '\u00b0C')
    L.append(_f_zahl('hysterese', H_HYST, z.get('hysterese_k'), lo=H_GRENZEN['hyst'][0], hi=H_GRENZEN['hyst'][1]))
    if 'plus_k' in zv and not (zusatz and _d(V.get(g.get('vorlage'))).get(OHNE_PV)):
        L += _f_wert('plus', 'Bei viel PV-Strom w\u00e4rmer heizen um (Grad)' if zusatz else W_PLUS, z.get('plus_k', zv['plus_k']), zv['plus_k'], 0, 5 if not zusatz else 10, None)
    if APP_KANN['elektroheizung']:
        c = _d(g.get('woraus')).get('draussen_unter_c')
        L.append({'id': 'draussen', 'k': H_DRAUSSEN, 'art': 'bool', 'vor': c is not None, 'pflicht': False})
        L.append(_f_zahl('draussen_c', H_DRAUSSEN_C, c if c is not None else _d(V.get(g.get('vorlage'))).get(H_HAUS, 15), lo=H_GRENZEN['draussen'][0], hi=H_GRENZEN['draussen'][1], einheit='\u00b0C'))
    return L


def _vor_heizen(g, vs, W, F):
    """ELEKTROHEIZUNG_V1: vor nimm_ziel: was ohne sein Haekchen dasteht, zaehlt nicht. Setzt die Grenze fuer draussen und wechselt die Art des Ziels. -> True: die Temperaturen gelten."""
    raum, aussen = W.get('nach_raum', True) is True, W.get('draussen') is True
    if 'draussen' in W:
        if aussen and W.get('draussen_c') is None:
            F.setdefault('draussen_c', 'pflicht')
        if not aussen:
            F.pop('draussen_c', None)
            g['woraus'].pop('draussen_unter_c', None)
        else:
            g['woraus']['draussen_unter_c'] = W['draussen_c']
    K, vk = _l(_d(g.get('schalten')).get('kontakte')), {k.get('id'): k.get('ziel') for k in _l(_d(vs.get('schalten')).get('kontakte')) if isinstance(k, dict)}
    if not raum:
        for k in [k for k in F if k.startswith(('fuehler_', 'soll', 'hysterese', 'plus'))]:
            F.pop(k)
        if not aussen:   # ganz ohne Temperatur heizte sie auch im Sommer
            F['nach_raum'] = 'heizen_wann'
        g['ziel'] = {'art': 'ueberschuss', 'budget_kwh_tag': None}
        for k in K:
            k['ziel'] = None
        _schwellen_folgen(g, g, True)   # von vor BEZUG_V1: ohne Thermometer hielte sie sich mit dem eigenen Strom selbst an
        if _modus(g) == 'plan':   # bis eben schaltete das Thermometer ab
            ein, aus = _schwellen_vorschlag(g)
            g['woraus']['gern'].update(ueberschuss=dict(_kopie(_d(_d(_d(vs.get('woraus')).get('gern')).get('ueberschuss'))), ein_w=ein, aus_w=aus, bezug_zaehlt=True))
    elif _d(g.get('ziel')).get('art') == 'ueberschuss':
        z = _kopie(vs['ziel'])
        for k in K:
            k['ziel'] = vk.get(k.get('id'))
        z['fuehler'] = [gr for gr in _l(z.get('fuehler')) if gr.get('id') in [k.get('ziel') for k in K]] or _l(z.get('fuehler'))[:1]
        g['ziel'] = z
    return raum


def _gruppe_name(gr, n):
    i = str(_d(gr).get('id') or '').replace('_', ' ')
    return ' (%s)' % i if n > 1 and i else ''


def speicher_wahl(anzeige_dinge, standort_dinge):
    """LADESCHALTER_V1: die Stromspeicher mit Lieferplan -> [(id, Text)] in der Folge des Standorts: das Ding am Platz zusatzakku (Anzeige-Modell oder
    Standort) und jedes Ding ohne Platz mit Kennwert fuehrung lieferplan (Standort). Rein."""
    L = []
    for d in list(_l(anzeige_dinge)) + list(_l(standort_dinge)):
        d = _d(d); i = d.get('id')
        if not isinstance(i, str) or d.get('art') != 'stromspeicher' or i in [x[0] for x in L]:
            continue
        if d.get('platz') == 'zusatzakku' or (d.get('platz') is None and _d(d.get('kennwerte')).get('fuehrung') == 'lieferplan'):
            t = d.get('text') or d.get('name') or i
            L.append((i, '%s (%s)' % (t, i) if t != i else i))
    return L


def _raum(g, vs):
    """FUEHLER_KLIMA_V1: misst der Fuehler einen Raum (Elektroheizung, Luefter)? Dann ist die Temperatur am Schaltgeraet dessen Gehaeuse und steht in der Auswahl hinten."""
    return _satz.ist_elektroheizung(g) or g.get('vorlage') == 'luefter_abwaerme'


def felder_ziel(g, V):
    vs = _vs(g, V)
    z, zv = _d(g.get('ziel')), _d(vs.get('ziel'))
    art, L = zv.get('art'), []
    if _wasser_neu(g, V):   # WARMWASSER_PLAN_V1: das fragt die Seite des Speichers
        return []
    if _heizt_raum(g, vs):   # ELEKTROHEIZUNG_V1
        return _felder_heizen(g, V)
    if art == 'temperatur_halten':
        G = _l(z.get('fuehler'))
        GV = {gr.get('id'): gr for gr in _l(zv.get('fuehler')) if isinstance(gr, dict)}
        for gr in G:
            gid = gr.get('id')
            ents = [x.get('entity') if isinstance(x, dict) else x for x in _l(gr.get('entities'))]
            L.append(_f_ent('fuehler_%s' % gid, 'Temperatur-F\u00fchler' + _gruppe_name(gr, len(G)), [x for x in ents if x] or None, _dom_thermo(), pflicht=True, viele=True))
            L[-1]['raum'] = _raum(g, vs)
            e0 = (_l(gr.get('entities')) or [None])[0]
            v0 = (_l(_d(GV.get(gid)).get('entities')) or [None])[0]
            if isinstance(v0, dict) and 'soll' in v0:
                L += _f_wert('soll_%s' % gid, 'Wunschtemperatur' + _gruppe_name(gr, len(G)) + ' (\u00b0C)', _d(e0).get('soll', v0['soll']), v0['soll'], *((5, 35) if str(g.get('vorlage')).startswith('heizkoerper') else (-50, 120)), '\u00b0C')   # ein Raum: 90 Grad sind ein Tippfehler
        if 'soll' in zv:
            L += _f_wert('soll', 'Wunschtemperatur (\u00b0C)', z.get('soll', zv['soll']), zv['soll'], *(W_GRENZEN['soll'] if _d(vs.get('waerme')) else (-50, 120)), '\u00b0C')
        if not _d(vs.get('waerme')):   # STROMHEIZUNG_FRAGEN_V1: dort steht er bei den Feineinstellungen
            L.append(_f_zahl('hysterese', 'Schaltabstand (Grad)', z.get('hysterese_k'), lo=0, hi=20))
        if 'plus_k' in zv:
            L += [] if _d(V.get(g.get('vorlage'))).get(OHNE_PV) and not _d(vs.get('waerme')) else _f_wert('plus', W_PLUS if _d(vs.get('waerme')) else 'Bei viel PV-Strom w\u00e4rmer heizen um (Grad)', z.get('plus_k', zv['plus_k']), zv['plus_k'], 0, 50, 'K')
    elif art == 'waerme_verschieben':
        for t, n in (('quelle', 'F\u00fchler der warmen Seite'), ('ziel', 'F\u00fchler der kalten Seite')):
            L.append(_f_ent(t, n, [x for x in _l(_d(z.get(t)).get('entities')) if isinstance(x, str)] or None, _dom_thermo(), pflicht=True, viele=True))
            L[-1]['raum'] = _raum(g, vs)
        L += _f_wert('gefaelle', 'Warme Seite mindestens w\u00e4rmer um (Grad)', z.get('gefaelle_min_k'), zv.get('gefaelle_min_k'), 0, 50, 'K')
        h, hv = _d(z.get('hoechstens')), _d(zv.get('hoechstens'))
        kurz_ = _nur_fuehler(g, V)   # LADEPUMPE_V1
        L += _f_wert('noetig', 'Laden bis (\u00b0C)' if kurz_ else 'Immer bis (\u00b0C)', h.get('noetig'), h['noetig'] if _wert_vor(h.get('noetig'))[1] else hv.get('noetig'), -50, 120, '\u00b0C')   # ein Regler, der schon daran haengt, bleibt
        if 'gern' in hv or 'gern' in h and not kurz_:
            L += _f_wert('gern', 'Wenn die App es f\u00fcr g\u00fcnstig h\u00e4lt, bis (\u00b0C)', h.get('gern'), hv['gern'] if 'gern' in hv else h.get('gern'), -50, 120, '\u00b0C')
    elif art == 'sollwert':
        L.append(_f_ent('basis_auto', 'Grundwert dem Plan folgen lassen \u2013 Schalter' + OPT, _d(z.get('basis_auto')).get('entity'), DOM_FREIGABE))
    elif art == 'einmal':
        fb = z.get('fertig_bis')
        fbv = fb.get('vorgabe') if POPUP_FELDER and isinstance(fb, dict) else fb   # HAUSHALT_POPUP_V1: beim Verweis die Uhrzeit, die als Vorgabe gilt
        if z.get('fertig_regeln') and regeln_koennen(z):
            fbv = regeln_text(z['fertig_regeln'])
        L.append({'id': 'fertig_bis', 'k': 'Fertig bis (Uhrzeit, z. B. 18:00)', 'art': 'text', 'vor': fbv if isinstance(fbv, str) else None, 'pflicht': True})
        L += _felder_popup(z)   # der Assistent zeigt sie hier nur, wenn sie belegt sind oder passende da sind, sonst bei den Feineinstellungen
        L.append(_f_zahl('kwh', 'Energie je Lauf (kWh)', z.get('kwh'), lo=0, hi=100, einheit='kWh'))
        if MODI:   # GERAET_V2: nur, wenn der Vorschlag die Felder traegt
            L += _felder_einmal(z, zv, ('dauer_min',))
        if FERNSTART and 'start_erkennen' in zv:   # START_ERKENNEN_V1
            L.append({'id': 'start_erkennen', 'k': ERKENNEN_FRAGE, 'art': 'bool', 'vor': z.get('start_erkennen', zv.get('start_erkennen')) is True, 'pflicht': False})
    elif art == 'ueberschuss' and not (LADESCHALTER and 'speicher' in zv):   # LADESCHALTER_V1: den Speicher laedt der Plan bis zum Ladeziel, eine Tagesmenge beachtet dort niemand
        L.append(_f_zahl('budget_tag', 'H\u00f6chstens am Tag (kWh)', z.get('budget_kwh_tag'), lo=0, hi=1000, einheit='kWh'))
    elif art == 'frist':   # FRIST_V1 (Verteiler V147): Aufgabe mit Frist
        L += _f_wert('alle_tage', 'Sp\u00e4testens alle (Tage)', z.get('alle_tage'), zv.get('alle_tage'), 1, 60, 'Tage')
        L.append(_f_zahl('dauer_min', 'Laufzeit je Lauf (Minuten)', z.get('dauer_min', zv.get('dauer_min')), lo=15, hi=1440, einheit='min', ganz=True))
        L.append(_f_zahl('kwh', 'Energie je Lauf (kWh)', z.get('kwh', zv.get('kwh')), lo=0, hi=100, einheit='kWh'))
        fb = z.get('fertig_bis', zv.get('fertig_bis'))
        L.append({'id': 'fertig_bis', 'k': 'Am f\u00e4lligen Tag fertig bis (Uhrzeit, z. B. 17:00)', 'art': 'text', 'vor': fb if isinstance(fb, str) else None, 'pflicht': True})
        L.append(_f_zahl('frueh_tage', 'Fr\u00fchestens nach (Tagen)', z.get('frueh_tage', zv.get('frueh_tage')), pflicht=False, lo=1, hi=60, einheit='Tage', ganz=True))
        L.append(_f_ent('fuehler', 'Temperatur-F\u00fchler: erreicht er die Temperatur, z\u00e4hlt das als erledigt' + OPT, z.get('fuehler'), DOM_FUEHLER))
        L.append(_f_zahl('erledigt_c', 'Erledigt ab (\u00b0C)', z.get('erledigt_c', 60), pflicht=False, lo=30, hi=95, einheit='\u00b0C'))
        if _haltezeit(g):   # LEGIO_NACHWEIS_V1
            L.append(_f_zahl('halten_min', 'So lange am St\u00fcck so hei\u00df (Minuten, nur mit F\u00fchler)', z.get('halten_min', None if z.get('fuehler') else WA_HYGIENE['halten_min']), pflicht=False, lo=3, hi=240, einheit='min', ganz=True))
    wv, w = _d(vs.get('waerme')), _d(g.get('waerme'))   # STROMHEIZUNG_FRAGEN_V1
    if wv.get('bauart') == 'speicher':
        la = w.get('laden')
        L.append({'id': 'w_laden', 'k': W_LADEN, 'art': 'text', 'vor': ', '.join('%s-%s' % tuple(p) for p in la) if isinstance(la, list) and la else None, 'pflicht': False})
        L.append(_f_zahl('w_voll', W_VOLL, w.get('voll_h', wv.get('voll_h')), lo=1, hi=24, einheit='h'))
    elif wv.get('bauart') == 'raum' and art != 'temperatur_halten':
        L.append({'id': 'w_art', 'k': W_ART, 'art': 'wahl', 'optionen': list(W_ARTEN), 'vor': None if w.get('cop') is None else '3' if (_zahl(w.get('cop')) or 1) > 1.5 else '1', 'pflicht': True})
        L.append(_f_zahl('w_plus', W_PLUS, w.get('plus_k', wv.get('plus_k')), lo=0.5, hi=5, einheit='K'))
    if LADESCHALTER and 'speicher' in zv:   # LADESCHALTER_V1: welcher Speicher (genau einer: vorbelegt)
        o = [tuple(x) for x in _l(_d(V.get(g.get('vorlage'))).get(SPEICHER_WAHL))]
        vor = z.get('speicher') if z.get('speicher') in [x[0] for x in o] else (o[0][0] if len(o) == 1 and not z.get('speicher') else None)
        if o:   # ohne Speicher mit Lieferplan am Standort keine Frage (der Planer meldet dann: Speicher ohne Lieferplan, der Stecker bleibt aus)
            L.append({'id': 'speicher', 'k': SPEICHER_FRAGE, 'art': 'wahl', 'optionen': o, 'vor': vor, 'pflicht': True})
    return L


def _felder_einmal(z, zv, welche):
    return [_f_zahl(k, n, z.get(k, zv.get(k)), lo=lo, hi=hi, einheit=e, ganz=gz) for k, n, lo, hi, e, gz in EINMAL_FELDER if k in zv and k in welche]


def _felder_popup(z):
    """HAUSHALT_POPUP_V1: Anmelden und 'fertig bis' ueber eigene Felder in Home Assistant."""
    if not POPUP_FELDER or z.get('modus') not in POPUP_MODI:
        return []
    return [_f_ent('fertig_feld', FERTIG_FELD_FRAGE, _d(z.get('fertig_bis')).get('entity'), DOM_FERTIG),
            _f_ent('anmelde_schalter', ANMELDEN_FRAGE, _d(z.get('anmeldung_helfer')).get('entity'), DOM_ANMELDEN)]


def _felder_start(z):   # START_ZEITEN_V1: der Lauf darf ueber das Ende hinausgehen, gefragt ist nur der Start
    S = z.get('start_zeiten')
    return [{'id': 'start_zeiten', 'k': START_FRAGE, 'art': 'text', 'pflicht': False,
             'vor': ', '.join('%s-%s' % tuple(p) for p in S) if isinstance(S, list) and S else None}] if start_zeiten_koennen(z) else []


def _popup_da(z):
    return bool(_d(z.get('fertig_bis')).get('entity') or z.get('anmeldung_helfer'))


def _modus(g):
    ge = _d(_d(g.get('woraus')).get('gern'))
    if isinstance(ge.get('ueberschuss'), dict):
        return 'plan_ueberschuss' if ge.get('absicht') is True else 'ueberschuss'
    return 'preis' if ge.get('absicht') is False and ge.get('netz_bis_ct') is not None else 'plan'


def _nur_draussen(g):
    """DRAUSSEN_V1: ein Heizkoerper ohne Raumfuehler. Kein Thermometer schaltet ihn ab, also laeuft er nur mit PV-Ueberschuss: "wenn die App es fuer guenstig haelt" hiesse im Winter rund um die Uhr."""
    return g.get('vorlage') == 'heizkoerper_elektrisch' and _d(g.get('ziel')).get('art') == 'ueberschuss'


def _w_stufen(g):
    """Leistung je Stufe (kumuliert) fuer den Vorschlag der Ueberschuss-Schwellen."""
    le = _d(g.get('leistung'))
    w = le.get('w')
    L = [_zahl(x) or 0 for x in w] if isinstance(w, list) else [_wert_vor(w)[0] or 0]
    n = max(_stufen(g), 1)
    L = (L + [L[-1] if L else 0] * n)[:n]
    if len({str(_d(k).get('ziel')) for k in _l(_d(g.get('schalten')).get('kontakte'))}) > 1:   # STUFE_EINZELN_W_V1: jeder Kontakt folgt seinem Fuehler, der groesste kann allein laufen
        L = sorted(L, reverse=True)
    return [sum(L[:i + 1]) for i in range(n)]


def _schwellen_vorschlag(g):
    """BEZUG_V1: die Schwellen zur Leistung, wenn der eigene Verbrauch mitzaehlt -- ein: die Leistung der Stufe und 10 %, mindestens 100 W, darueber;
    aus: sobald sie selbst nicht mehr gedeckt ist. Stufenlos: knapp ueber der kleinsten Leistung."""
    if _d(g.get('schalten')).get('art') == 'leistung':
        m = _zahl(_d(g.get('schalten')).get('min_w')) or 0
        return [round(max(500, m + 300))], [round(max(200, m + 100))]
    kum = _w_stufen(g)
    return [round(k + max(100, 0.1 * k)) for k in kum], [round(k) for k in kum]


def _schwellen_folgen(alt, g, neu_bezug=False):
    """BEZUG_V1: standen die Schwellen von alt auf dem Vorschlag zu seiner Leistung (niemand hat sie geaendert), bekommt g den zu seiner.
    neu_bezug: die Vorlage rechnet den eigenen Verbrauch heraus, das Geraet stammt von vorher -- beim Aendern stellt es um, mit frischen Schwellen."""
    ua, u = _d(_d(_d(alt.get('woraus')).get('gern')).get('ueberschuss')), _d(_d(_d(g.get('woraus')).get('gern')).get('ueberschuss'))
    if neu_bezug and u and u.get('bezug_zaehlt') is not True:
        u['bezug_zaehlt'] = True
        ein, aus, (vein, vaus) = _l(u.get('ein_w')), _l(u.get('aus_w')), _schwellen_vorschlag(g)
        if not (len(ein) == len(aus) == len(vaus) and all((_zahl(a) or 0) >= v and (_zahl(e) or 0) >= (_zahl(a) or 0) for e, a, v in zip(ein, aus, vaus))):
            u['ein_w'], u['aus_w'] = vein, vaus   # eigene Schwellen, die die Leistung decken, bleiben
    elif ua.get('bezug_zaehlt') is True and u.get('bezug_zaehlt') is True and (ua.get('ein_w'), ua.get('aus_w')) == _schwellen_vorschlag(alt):
        u['ein_w'], u['aus_w'] = _schwellen_vorschlag(g)


def _schwellen(g, V):
    """-> (ein_w, aus_w) mit n Stufen: das Geraet, sonst die Vorlage, sonst aus der Leistung (ein = Leistung, aus = 70 %)."""
    n = max(_stufen(g), 1)
    u, uv = _d(_d(_d(g.get('woraus')).get('gern')).get('ueberschuss')), _d(_d(_d(_vs(g, V).get('woraus')).get('gern')).get('ueberschuss'))
    kum = _w_stufen(g)
    ein, aus = [], []
    for i in range(n):
        e = next((x[i] for x in (_l(u.get('ein_w')), _l(uv.get('ein_w'))) if i < len(x) and _zahl(x[i]) is not None), round(kum[i]))
        a = next((x[i] for x in (_l(u.get('aus_w')), _l(uv.get('aus_w'))) if i < len(x) and _zahl(x[i]) is not None), round(kum[i] * 0.7))
        ein.append(e); aus.append(a)
    return ein, aus


def _nur_preis(g, V):
    """OHNE_PV_V1: lebt das Geraet von Ueberschuss, den dieses Haus nicht hat? Dann zaehlt nur die Preisgrenze."""
    return _d(V.get(g.get('vorlage'))).get(OHNE_PV) == 'preis' and _modus(g) != 'plan' and _d(g.get('schalten')).get('art') in ('schalter', 'betriebsart')


def _budget_gilt(g):
    """BUDGET_SELBST_V1: der Block budget, wenn er wirkt (die App zaehlt selbst oder ein Zaehler ist gewaehlt), sonst {} -- der leere Platz der Vorlage ist keine Grenze."""
    b = _d(_d(g.get('woraus')).get('budget'))
    return b if b and (b.get('heute_kwh') is None or _wert_vor(b['heute_kwh'])[1]) else {}


def felder_woraus(g, V):
    vs = _vs(g, V)
    L = []
    wv = _d(vs.get('woraus'))
    za = _d(vs.get('ziel')).get('art')
    lade = LADESCHALTER and 'speicher' in _d(vs.get('ziel'))   # LADESCHALTER_V1: nur nach Plan -- keine Quelle, keine Schwellen, kein Akku/Netz
    geplant = nur_geplant(vs)
    preis = _nur_preis(g, V)
    if _nur_fuehler(g, V):   # LADEPUMPE_V1
        return []
    if geplant or _d(vs.get('waerme')) or _wasser_neu(g, V) or freigabe_nur(vs):   # GERAET_KURZ_V1: bliebe nur die Reihenfolge -- sie steht bei den Feineinstellungen
        return []
    if _d(g.get('schalten')).get('art') in ('schalter', 'betriebsart', 'leistung') and za != 'speicher' and not lade and not geplant and not preis:   # BETRIEBSART_V1: wie ein Schalter mit Stufen
        nur_sonne = g['schalten']['art'] == 'leistung' or g.get('vorlage') in NUR_SONNE or _nur_draussen(g)   # LEISTUNG_V1: ohne Ueberschuss keine Leistung
        L.append({'id': 'quelle', 'k': 'Woraus darf es laufen?', 'art': 'wahl', 'vor': 'plan_ueberschuss' if _nur_draussen(g) and _modus(g) == 'plan' else _modus(g), 'pflicht': True,
                  'optionen': [o for o in QUELLE if o[0] != 'plan' or not nur_sonne] + ([QUELLE_PREIS] if _modus(g) == 'preis' else [])})
        ein, aus = _schwellen(g, V)
        n = len(ein)
        for i in range(n):
            s = '' if n == 1 else ' Stufe %d' % (i + 1)
            L.append(_f_zahl('ein_%d' % i, 'Mit PV-\u00dcberschuss: an ab%s (W)' % s, ein[i], pflicht=False, lo=0, hi=100000, einheit='W'))   # Pflicht nur mit Ueberschuss (nimm_woraus)
            L.append(_f_zahl('aus_%d' % i, 'Mit PV-\u00dcberschuss: aus unter%s (W)' % s, aus[i], pflicht=False, lo=0, hi=100000, einheit='W'))
    if za == 'waerme_verschieben':
        L.append({'id': 'noetig', 'k': 'Wenn n\u00f6tig, auch ohne Plan laufen (bis \u201eImmer bis\u201c)', 'art': 'bool',
                  'vor': _d(_d(g.get('woraus')).get('noetig')).get('immer') is True, 'pflicht': False})
    ist = {_d(b).get('text'): _d(b).get('entity') for b in _l(_d(_d(g.get('woraus')).get('gern')).get('wenn'))}
    for i, b in enumerate(_l(_d(wv.get('gern')).get('wenn'))):
        L.append(_f_ent('wenn_%d' % i, 'Auch laufen, %s \u2013 woran erkennbar%s' % (_satz.bedingung_wenn(_d(b).get('text')), OPT), ist.get(_d(b).get('text')), None))
    bv = wv.get('budget')
    if isinstance(bv, dict):
        b, selbst = _budget_gilt(g), APP_KANN['elektroheizung']   # BUDGET_SELBST_V1: ohne Zaehler zaehlt die App mit; leer heisst ohne Grenze
        L += _f_wert('budget_max', 'H\u00f6chstens am Tag (kWh)' + (OPT if selbst else ''), b.get('max_kwh', None if selbst else bv.get('max_kwh')), bv.get('max_kwh'), 0, 1000, 'kWh', pflicht=not selbst)
        L += [] if preis else _f_wert('budget_vorladen', 'Bei viel PV-Strom h\u00f6chstens am Tag (kWh)' + (OPT if selbst else ''), b.get('max_kwh_vorladen', None if selbst else bv.get('max_kwh_vorladen')), bv.get('max_kwh_vorladen'), 0, 1000, 'kWh', pflicht=not selbst)
        L.append(_f_ent('budget_zaehler', 'Z\u00e4hler der kWh von heute (%s)' % ('ohne ihn z\u00e4hlt die App selbst' if selbst else 'nur mit ihm wirkt die Tagesgrenze') + OPT, _wert_vor(b.get('heute_kwh'))[1], ['sensor']))
    if QUELLEN and _d(g.get('schalten')).get('art') in ('schalter', 'zahl', 'betriebsart') and not lade and not geplant:   # GERAET_V2: auch aus dem Akku / dem Netz (optional)
        ge, gv = _d(_d(g.get('woraus')).get('gern')), _d(wv.get('gern'))
        L += [] if preis and _d(V.get(g.get('vorlage'))).get(OHNE_PV_HAUS) != 'akku' else _f_wert('akku_bis', AKKU_BIS, ge.get('akku_bis_pct', gv.get('akku_bis_pct')), gv.get('akku_bis_pct'), 0, 100, '%', pflicht=False)
        L += _f_wert('netz_bis', PREIS_BIS if preis else NETZ_BIS, ge.get('netz_bis_ct', gv.get('netz_bis_ct')), gv.get('netz_bis_ct'), 0, 200, 'ct', pflicht=preis)
    return L + [_f_rang(g)]


def _f_rang(g):
    return _f_zahl('rang', 'Reihenfolge unter den Ger\u00e4ten (kleiner kommt zuerst)', g.get('rang'), lo=0, hi=999, ganz=True)


H_AKKU_ZUERST = 'Sperren, wenn der Heizstab dem Hausakku den Strom wegnimmt (ausschalten, wenn er selbst gegen Legionellen heizt)'   # AKKU_ZUERST_V1


def felder_schutz(g, V):
    vs = _vs(g, V)
    s, sv = _d(g.get('schutz')), _d(vs.get('schutz'))
    if freigabe_nur(vs):   # AKKU_ZUERST_V1
        return [{'id': 'akku_zuerst', 'k': H_AKKU_ZUERST, 'art': 'bool', 'vor': s.get('akku_zuerst') is not False, 'pflicht': False}] if APP_KANN['akku_zuerst'] and _d(g.get('leistung')).get('messung') else []
    if nur_geplant(vs):   # GEPLANT_FRAGEN_V1; GERAET_KURZ_V1: was die Regel nicht traegt, sondern nur verfeinert
        z, zv = _d(g.get('ziel')), _d(vs.get('ziel'))
        return (_felder_einmal(z, zv, ('fertig_w', 'fertig_min')) if MODI else []) + ([] if _popup_da(z) else _felder_popup(z)) + _felder_start(z) + [_f_rang(g)] \
            + ([] if _d(vs.get('schalten')).get('art') == 'empfehlung' else _felder_sperren(s, sv, True))   # empfohlen: geschaltet wird nie
    if _d(vs.get('waerme')):   # STROMHEIZUNG_FRAGEN_V1: Zeiten und Schwellen rechnet der Plan
        kann = _d(vs.get('schalten')).get('art') == 'schalter'
        return (_f_wert('min_lauf', 'Mindestens am St\u00fcck laufen (Minuten)', s.get('min_lauf_min'), sv.get('min_lauf_min'), 0, 240, 'min')
               + [_f_zahl('pause', 'Pause zwischen zwei L\u00e4ufen (Minuten)', s.get('pause_min'), lo=0, hi=240, einheit='min')] if kann else []) \
            + [_f_zahl('w_norm', 'K\u00e4ltester Tag, f\u00fcr den die Heizung ausgelegt ist (\u00b0C)', _d(g.get('waerme')).get('norm_c'), lo=W_GRENZEN['norm'][0], hi=W_GRENZEN['norm'][1], einheit='\u00b0C'), _f_rang(g)] \
            + _felder_sperren(s, sv, True)
    if _wasser_neu(g, V):   # WARMWASSER_PLAN_V1: wann er laeuft, rechnet der Plan
        hy = _d(g.get('ziel')).get('hysterese_k')
        return ([_f_zahl('hysterese', 'Schaltabstand (Grad)', hy, lo=0, hi=20)] if hy is not None else []) + _f_wert('min_lauf', 'Mindestens am St\u00fcck laufen (Minuten)', s.get('min_lauf_min'), sv.get('min_lauf_min'), 0, 240, 'min') \
            + [_f_zahl('pause', 'Pause zwischen zwei L\u00e4ufen (Minuten)', s.get('pause_min'), lo=0, hi=240, einheit='min'), _f_rang(g)] + _felder_sperren(s, sv, True)
    L = _f_wert('min_lauf', 'Mindestens am St\u00fcck laufen (Minuten)', s.get('min_lauf_min'), sv.get('min_lauf_min'), 0, 1440, 'min')
    L.append(_f_zahl('pause', 'Pause zwischen zwei L\u00e4ufen (Minuten)', s.get('pause_min'), lo=0, hi=1440, einheit='min'))
    L.append(_f_zahl('starts', 'H\u00f6chstens Starts am Tag' + OPT, s.get('starts_tag'), pflicht=False, lo=1, hi=100, ganz=True))
    zf = s.get('zeitfenster')
    L.append({'id': 'zeitfenster', 'k': 'Nur zu diesen Zeiten, z. B. 08:00-18:00, 20:00-22:00' + OPT, 'art': 'text', 'pflicht': False,
              'vor': ', '.join('%s-%s' % tuple(p) for p in zf) if isinstance(zf, list) and zf else None})
    return L + _felder_sperren(s, sv)


def _felder_sperren(s, sv, nur_zeit=False):
    L, folge = [], 'startet die App das Ger\u00e4t nicht' if nur_zeit else 'bleibt das Ger\u00e4t aus'
    fv = sv.get('freigabe') if isinstance(sv.get('freigabe'), dict) else FREIGABE_VORGABE
    L.append(_f_ent('freigabe', 'Sperrschalter: steht er auf Aus, %s%s' % (folge, OPT),
                    _d(s.get('freigabe')).get('entity'), DOM_FREIGABE))
    ist = {_d(b).get('text'): b for b in _l(s.get('sperren')) if isinstance(b, dict)}
    for i, b in enumerate(_l(sv.get('sperren'))):
        t = _d(b).get('text') or 'gesperrt'
        L.append(_f_ent('sperre_%d' % i, 'Aus bei \u201e%s\u201c \u2013 woran erkennbar%s' % (_satz.bedingung_klar(t), OPT), _d(ist.get(t)).get('entity'), None))
        if ist_verweis(_d(b).get('wert')) or _zahl(_d(b).get('wert')) is not None:
            L.append(_f_zahl('sperre_%d_wert' % i, 'Aus bei \u201e%s\u201c \u2013 Grenze' % _satz.bedingung_klar(t), _wert_vor(_d(ist.get(t)).get('wert', _d(b).get('wert')))[0], pflicht=False,
                             lo=-100000, hi=100000))
    return L


def felder_ww_speicher(g, V):   # WARMWASSER_PLAN_V1
    art = wasser_vorlage(g.get('vorlage'))
    if art is None:
        return []
    w = dict(WA_VORGABE, **_d(g.get('wasser'))); z = _d(g.get('ziel'))
    f0 = (_l(_d((_l(z.get('fuehler')) or [None])[0]).get('entities')) or [None])[0]
    f0 = f0.get('entity') if isinstance(f0, dict) else f0
    soll = z.get('soll') if 'soll' in z else None
    if not isinstance(g.get('wasser'), dict) and _wert_vor(soll)[0] is not None:   # ein Geraet von vorher: es haelt hoechstens, was bisher die Wunschtemperatur war
        w['eigen_c'] = min(w['eigen_c'], _wert_vor(soll)[0])
    hoch = soll if _wert_vor(soll)[0] is not None or _wert_vor(soll)[1] else w.get('hoch_c')
    L = [_f_zahl('wa_liter', WA_LITER, w['liter'], lo=WA_GRENZEN['liter'][0], hi=WA_GRENZEN['liter'][1], einheit='l'), _f_zahl('wa_personen', WA_PERSONEN, w['personen'], lo=WA_GRENZEN['personen'][0], hi=WA_GRENZEN['personen'][1], ganz=True),
         _f_zahl('wa_eigen', WA_EIGEN_RUHE if _satz.ruhe_aus(g) else WA_EIGEN[art], w['eigen_c'], lo=WA_GRENZEN['eigen_c'][0], hi=WA_GRENZEN['eigen_c'][1], einheit='\u00b0C')]
    L += _f_wert('wa_hoch', WA_HOCH[art], hoch, hoch if ist_verweis(hoch) and hoch.get('entity') else 0, *WA_GRENZEN['hoch_c'], '\u00b0C')
    L.append(_f_ent('wa_fuehler', WA_FUEHLER + ('' if art == 'sperren' else OPT), w.get('fuehler') or f0, DOM_FUEHLER, pflicht=art == 'sperren'))
    if not _d(V.get(g.get('vorlage'))).get(OHNE_PV_HAUS):   # ohne PV bliebe sonst nichts
        L.append({'id': 'wa_netz', 'k': WA_NETZ, 'art': 'bool', 'vor': w.get('netz') is not False, 'pflicht': False})
    return L


def felder_ww_zeiten(g, V):
    if not _wasser_neu(g, V):
        return []
    w = g['wasser']; L = w.get('warm')
    return [{'id': 'wa_warm', 'k': WA_WARM, 'art': 'text', 'pflicht': False, 'vor': ', '.join('%s-%s' % tuple(p) for p in L) if isinstance(L, list) and L else None},
            _f_zahl('wa_warm_c', WA_WARM_C, w.get('warm_c') if w.get('warm_c') is not None else min(50, w.get('eigen_c') or 50), pflicht=False, lo=WA_GRENZEN['warm_c'][0], hi=WA_GRENZEN['warm_c'][1], einheit='\u00b0C')]


def felder_ww_legio(g, V):
    if not _wasser_neu(g, V) or _d(V.get(g.get('vorlage'))).get(WA_LEGIO_DA) and not g['wasser'].get('hygiene'):
        return []
    h = _d(g['wasser'].get('hygiene')); v = dict(WA_HYGIENE, **h)
    return [{'id': 'wa_wer', 'k': WA_WER, 'art': 'wahl', 'optionen': list(WA_WER_O), 'vor': 'app' if h else 'nein', 'pflicht': True},
            _f_zahl('wa_hc', WA_C, v['c'], pflicht=False, lo=WA_GRENZEN['c'][0], hi=WA_GRENZEN['c'][1], einheit='\u00b0C'), _f_zahl('wa_hmin', WA_MIN, v['halten_min'], pflicht=False, lo=WA_GRENZEN['halten_min'][0], hi=WA_GRENZEN['halten_min'][1], einheit='min', ganz=True),
            _f_zahl('wa_htage', WA_TAGE, v['alle_tage'], pflicht=False, lo=WA_GRENZEN['alle_tage'][0], hi=WA_GRENZEN['alle_tage'][1], einheit='Tage', ganz=True)]


FELDER = {'user': felder_user, 'heizart': lambda g, V: [], 'modus': felder_modus, 'schalten': felder_schalten, 'ziel': felder_ziel, 'ww_speicher': felder_ww_speicher, 'ww_zeiten': felder_ww_zeiten, 'ww_legio': felder_ww_legio, 'woraus': felder_woraus, 'schutz': felder_schutz}


# ---- Eingaben pruefen und in den Block uebernehmen: (Block, {id: Fehler}) -- rein; lies(eid) -> {state, attributes} | None
def _pruefe_feld(f, w, lies, F):
    """-> der gepruefte Wert (None = leer) und F[id] bei Fehler."""
    leer = w is None or w == '' or w == []
    if leer:
        if f.get('pflicht'):
            F[f['id']] = 'pflicht'
        return None
    if f['art'] == 'entity':
        L = w if isinstance(w, list) else [w]
        if not f.get('viele') and isinstance(w, list):
            F[f['id']] = 'unbekannt'; return None
        for e in L:
            if not isinstance(e, str) or not _EID.match(e) or lies(e) is None:
                F[f['id']] = 'unbekannt'; return None
            if f.get('dom') and e.split('.', 1)[0] not in f['dom']:
                F[f['id']] = 'falsche_art'; return None
            u = _d(_d(lies(e)).get('attributes')).get('unit_of_measurement')
            if f.get('w') and (not e.startswith('sensor.') or not leistung_geht(u)):
                F[f['id']] = 'leistung_kw' if u in MESS_WATT and e.startswith('sensor.') else 'keine_leistung'; return None
        if len(set(L)) != len(L):
            F[f['id']] = 'doppelt'; return None
        if f.get('null') and any((_zahl(_d(_d(lies(e)).get('attributes')).get('min')) or 0) > 0 for e in L):   # LEISTUNG_V1: ohne 0 kein Ausschalten
            F[f['id']] = 'kein_null'; return None
        return list(L) if f.get('viele') else L[0]
    if f['art'] == 'zahl':
        z = _zahl(w)
        if z is None or (f.get('lo') is not None and z < f['lo']) or (f.get('hi') is not None and z > f['hi']) or (f.get('ganz') and z != int(z)):
            F[f['id']] = 'zahl'; return None
        return _ganz(z)
    if f['art'] == 'wahl':
        if w not in [o[0] for o in f['optionen']]:
            F[f['id']] = 'pflicht'; return None
        return None if w == BA_KEINE and f['id'].startswith('ba_stufe_') and not f['pflicht'] else w
    if f['art'] == 'bool':
        return w is True
    return str(w).strip() or None


def lesen(felder, eingabe, lies):
    """Formular -> ({id: Wert}, {id: Fehler})."""
    F, W = {}, {}
    for f in felder:
        W[f['id']] = _pruefe_feld(f, eingabe.get(f['id']), lies, F)
    return W, F


def _waerme(g, vs):
    """der Block waerme zum Schreiben; fehlt er (von Hand angelegt), gilt die Vorlage"""
    if not isinstance(g.get('waerme'), dict):
        g['waerme'] = _kopie(vs['waerme'])
    return g['waerme']


def _wert_pflicht(W, F, id_, pflicht=True):
    """Zahl + Regler -> Wert; beides leer -> Fehler pflicht an der Zahl."""
    z, e = W.get(id_), W.get(id_ + '_e')
    if z is None and not e:
        if pflicht and id_ not in F:
            F[id_] = 'pflicht'
        return None
    return _wert_bau(z, e)


def nimm_user(g, V, W, F):
    if F:
        return g, F
    vid = W['vorlage']
    name = (W.get('name') or '').strip()[:NAME_MAX]
    if g is None or g.get('vorlage') != vid:
        g = neu(vid, V, name or None)
    else:
        g = _kopie(g)
        g['name'] = name or anzeige(V[vid], vid)
    return g, F


def nimm_schalten(g, V, W, F):
    alt, g = g, _kopie(g)
    vs = _vs(g, V)
    sch = g['schalten']
    art = _d(vs.get('schalten')).get('art')
    if art == 'schalter':
        vk = _l(vs['schalten'].get('kontakte'))
        K = [dict(_kopie(k), entity=W.get('kontakt_%d' % i)) for i, k in enumerate(vk) if W.get('kontakt_%d' % i)]
        for i in range(len(vk)):   # derselbe Schalter zweimal: der Fehler am spaeteren Feld
            if W.get('kontakt_%d' % i) and W['kontakt_%d' % i] in [W.get('kontakt_%d' % j) for j in range(i)]:
                F.setdefault('kontakt_%d' % i, 'doppelt')
        sch['kontakte'] = K
        refs_v = {k.get('ziel') for k in vk if k.get('ziel')}
        refs = {k.get('ziel') for k in K if k.get('ziel')}
        if _heizt_raum(g, vs) and _d(g.get('ziel')).get('art') == 'ueberschuss':   # ELEKTROHEIZUNG_V1: ohne Raumfuehler gehoert kein Kontakt zu einer Gruppe
            for k in K:
                k['ziel'] = None
        elif _d(vs.get('ziel')).get('art') == 'temperatur_halten':   # je Kontakt seine Fuehler-Gruppe (Vorlage), was schon gewaehlt ist, bleibt
            ist = {gr.get('id'): gr for gr in _l(g['ziel'].get('fuehler')) if isinstance(gr, dict)}
            g['ziel']['fuehler'] = [ist.get(gr.get('id'), _kopie(gr)) for gr in _l(vs['ziel'].get('fuehler')) if isinstance(gr, dict)
                                    and (gr.get('id') in refs or gr.get('id') not in refs_v)]
    elif art == 'thermostat':
        sch['entity'] = W.get('thermostat')
    elif art == 'betriebsart':   # BETRIEBSART_V1: Entity, Normal-Betriebsart, je Stufe eine andere (leere Stufen fallen weg)
        sch['entity'] = W.get('ba_entity')
        sch['kontakte'] = []
        vst = _l(_d(vs['schalten']).get('stufen'))
        if 'ba_normal' not in W:   # die Entity nennt keine Betriebsarten (sonst stuende die Wahl im Formular)
            if W.get('ba_entity'):
                F.setdefault('ba_entity', 'betriebsart')
        else:
            sch['normal'] = W.get('ba_normal')
            S, gesehen = [], {W.get('ba_normal')}
            for i, x in enumerate(vst):
                w_ = W.get('ba_stufe_%d' % i)
                if w_ is None:
                    continue
                if w_ in gesehen:
                    F.setdefault('ba_stufe_%d' % i, 'doppelt')
                gesehen.add(w_)
                S.append({'id': _d(x).get('id'), 'wert': w_})
            sch['stufen'] = S
    elif art == 'fernstart' and FERNSTART:   # FERNSTART_V1: der Knopf als einziger Kontakt 'start', der Status mit den Zustaenden des Katalogs
        vk = _l(_d(vs['schalten']).get('kontakte')) or [{'id': 'start', 'entity': None, 'ziel': None}]
        sch['kontakte'] = [dict(_kopie(_d(vk[0])), entity=W.get('fs_knopf'))] if W.get('fs_knopf') else []
        vst = _d(_d(vs['schalten']).get('status'))
        sch['status'] = dict(_kopie(vst), entity=W.get('fs_status')) if W.get('fs_status') else None
        z_ = W.get('_fs_zustaende')   # FERNSTART_STATUS_V1
        if sch['status'] and z_:
            sch['status']['bereit'], sch['status']['laeuft'] = list(z_[0]), list(z_[1])
            if not all(z_):
                F.setdefault('fs_status', 'fernstart_status')
        if not W.get('fs_status'):   # ZP_FS_V1: ohne Status nie ein Druck
            F.setdefault('fs_status', 'pflicht')
    elif art == 'zahl':
        sch['entity'] = W.get('zahl')
        lo, hi = W.get('zahl_min'), W.get('zahl_max')
        if lo is not None and hi is not None and not lo < hi:
            F.setdefault('zahl_max', 'bereich')
        sch['bereich'] = [lo, hi]
        sch['schritt'] = W.get('zahl_schritt')
    elif art == 'leistung':   # LEISTUNG_V1
        sch['entity'], sch['kontakte'] = W.get('ls_entity'), []
        sch['einheit'] = W.get('ls_einheit') if W.get('ls_einheit') in LS_EINHEITEN else None
        lo, hi = W.get('ls_min'), W.get('ls_max')
        if lo is not None and hi is not None and not lo < hi:
            F.setdefault('ls_min', 'bereich')
        sch['min_w'] = lo or 0
        if hi is not None and hi < 50:   # 3,5 im Feld fuer Watt: gemeint war kW
            F.setdefault('ls_max', 'watt')
        g['leistung']['w'] = hi
    le, lv = g['leistung'], _d(vs.get('leistung'))
    if lv.get('art') == 'stufen':
        ba = art == 'betriebsart'   # BETRIEBSART_V1
        n = max(len(_l(sch.get('stufen' if ba else 'kontakte'))), 1)
        vk = _l(_d(vs['schalten']).get('stufen' if ba else 'kontakte'))
        idx = [i for i in range(len(vk)) if W.get(('ba_stufe_%d' if ba else 'kontakt_%d') % i)] or [0]
        w = []
        for i in idx[:n]:
            if W.get('leistung_%d' % i) is None:
                F.setdefault('leistung_%d' % i, 'pflicht')
            w.append(W.get('leistung_%d' % i))
            if w[-1] is not None and w[-1] < WATT_AB.get(g.get('vorlage'), 0):
                F.setdefault('leistung_%d' % i, 'watt')
        le.update(art='stufen', w=w)   # ein Block von vorher trug eine einzelne Zahl (art fest)
    elif lv.get('art') == 'fest':
        le['w'] = _wert_pflicht(W, F, 'leistung')
        if W.get('leistung') is not None and W['leistung'] < WATT_AB.get(g.get('vorlage'), 0):
            F.setdefault('leistung', 'watt')
    if _d(vs.get('waerme')) and _zahl(le.get('w')):   # STROMHEIZUNG_FRAGEN_V1: der Plan rechnet mit derselben Leistung
        _waerme(g, vs)['kw'] = _ganz(round(le['w'] / 1000.0, 3))
    le['messung'] = W.get('messung')
    if F.get('messung') == 'pflicht':   # start_planen: ohne Messung geht dieser Weg nicht -- sagen, welcher geht
        F['messung'] = 'braucht_messung'
    if not any(k.startswith(('leistung', 'kontakt', 'ls_', 'ba_')) for k in F):   # ein Befund an der Messung aendert nichts an der Leistung
        _schwellen_folgen(alt, g, _d(_d(_d(vs.get('woraus')).get('gern')).get('ueberschuss')).get('bezug_zaehlt') is True)   # BEZUG_V1
    return g, F   # die Schwellen je Kontakt bildet der Schritt woraus neu (_schwellen)


def _nimm_einmal(z, W, F):
    for k, _n, _lo, _hi, _e, _gz in EINMAL_FELDER if MODI else ():   # GERAET_V2
        if k in W:
            if W[k] is None:
                F.setdefault(k, 'pflicht')
            z[k] = W[k]


def _nimm_popup(z, W, F):
    if not (POPUP_FELDER and z.get('modus') in POPUP_MODI and ('fertig_feld' in W or 'anmelde_schalter' in W)):   # HAUSHALT_POPUP_V1
        return
    fb = _wert_vor_text(z.get('fertig_bis'))
    if W.get('fertig_feld') and isinstance(fb, str):
        z['fertig_bis'] = {'entity': W['fertig_feld'], 'vorgabe': fb}
    if W.get('anmelde_schalter') and not W.get('fertig_feld'):   # die Anmeldung ueber den Schalter gilt nur bis zum Datum im Feld (anlage V33)
        F.setdefault('fertig_feld', 'pflicht')
    if W.get('anmelde_schalter'):
        z['anmeldung_helfer'] = {'entity': W['anmelde_schalter']}
    else:
        z.pop('anmeldung_helfer', None)


def nimm_ziel(g, V, W, F):
    g = _kopie(g)
    if _wasser_neu(g, V):   # das fragt ww_speicher
        return g, F
    vs = _vs(g, V)
    if _heizt_raum(g, vs) and not _vor_heizen(g, vs, W, F):   # ELEKTROHEIZUNG_V1
        return g, F
    z, zv = g['ziel'], _d(vs.get('ziel'))
    art = zv.get('art')
    if art == 'temperatur_halten':
        GV = {gr.get('id'): gr for gr in _l(zv.get('fuehler')) if isinstance(gr, dict)}
        for gr in _l(z.get('fuehler')):
            gid = gr.get('id')
            ents = W.get('fuehler_%s' % gid) or []
            v0 = (_l(_d(GV.get(gid)).get('entities')) or [None])[0]
            da = {x['entity']: x for x in _l(gr.get('entities')) if isinstance(x, dict) and x.get('entity')}
            if isinstance(v0, dict) and 'soll' in v0:
                s = _wert_pflicht(W, F, 'soll_%s' % gid)
                VE = _l(_d(GV.get(gid)).get('entities'))   # das Alter je Fuehler (max_alter_h, alter_attribut): ein Fuehler, der schon da war, behaelt seines, ein neuer nimmt es aus dem Vorschlag, je Stelle
                gr['entities'] = [dict({k: _kopie(v) for k, v in _d(da.get(e) or (VE[i] if i < len(VE) else None)).items() if k in ('max_alter_h', 'alter_attribut')},
                                       entity=e, soll=_kopie(s)) for i, e in enumerate(ents)]
            else:
                al = {k: v0[k] for k in ('max_alter_h', 'alter_attribut') if k in v0} if isinstance(v0, dict) else {}   # FUEHLER_LEBT_V1: das Alter auch dort, wo die Wunschtemperatur am Ziel steht; ein Fuehler, der schon da war, behaelt seins
                gr['entities'] = [dict({k: v for k, v in _d(da.get(e) or al).items() if k in ('max_alter_h', 'alter_attribut')}, entity=e) for e in ents] if al else list(ents)
        if 'soll' in zv:
            z['soll'] = _wert_pflicht(W, F, 'soll')
        if 'hysterese' in W:
            z['hysterese_k'] = W.get('hysterese')
        if 'plus_k' in zv:
            if 'plus' in W or 'plus_e' in W or not _d(V.get(g.get('vorlage'))).get(OHNE_PV) or _d(vs.get('waerme')):
                z['plus_k'] = _wert_pflicht(W, F, 'plus')
            elif _wert_vor(z.get('plus_k'))[1] is None:   # OHNE_PV_V1: nicht gefragt, also die Zahl der Vorlage ohne Regler
                z['plus_k'] = _wert_bau(_wert_vor(z.get('plus_k', zv['plus_k']))[0], None)
            if _d(vs.get('waerme')):   # derselbe Wert fuer Plan und Treiber
                if z['plus_k'] is not None and not 0.5 <= (_wert_vor(z['plus_k'])[0] or 0) <= 5:
                    F.setdefault('plus', 'zahl')
                _waerme(g, vs)['plus_k'] = _wert_vor(z['plus_k'])[0]
    elif art == 'waerme_verschieben':
        for t in ('quelle', 'ziel'):
            z[t]['entities'] = list(W.get(t) or [])
        z['gefaelle_min_k'] = _wert_pflicht(W, F, 'gefaelle')
        z['hoechstens']['noetig'] = _wert_pflicht(W, F, 'noetig')
        if 'gern' in _d(zv.get('hoechstens')) or 'gern' in W or 'gern_e' in W:   # LADEPUMPE_V1: nur, wo die Seite danach fragt
            z['hoechstens']['gern'] = _wert_pflicht(W, F, 'gern')
    elif art == 'sollwert':
        e = W.get('basis_auto')
        z['basis_auto'] = dict(_kopie(_d(zv.get('basis_auto')) or {'op': '==', 'wert': 'on', 'unlesbar': 'falsch', 'text': 'Grundwert von Hand'}), entity=e) if e else None
    elif art == 'einmal':
        t = W.get('fertig_bis')
        z.pop('fertig_regeln', None)
        if z.get('modus') not in POPUP_MODI:   # START_ZEITEN_V1: die App startet es dort nie
            z.pop('start_zeiten', None)
        R = regeln_lesen(t) if regeln_koennen(z) else None
        if R:   # eine Regel allein ist einfach eine Uhrzeit
            t = R[0]['bis']
            if len(R) > 1:
                z['fertig_regeln'] = R
        m = _HHMM.match(t or '')
        if t is not None and not m:
            F.setdefault('fertig_bis', 'uhrzeit')
        z['fertig_bis'] = '%02d:%s' % (int(m.group(1)), m.group(2)) if m else t
        z['kwh'] = W.get('kwh')
        _nimm_einmal(z, W, F)
        if FERNSTART and 'start_erkennen' in W:   # START_ERKENNEN_V1
            z['start_erkennen'] = W['start_erkennen'] is True
        _nimm_popup(z, W, F)
    elif art == 'ueberschuss':
        if 'budget_tag' in W:   # am Ladeschalter eines Speichers fragt niemand danach; die Zahl der Vorlage bleibt stehen, weil die App dort eine verlangt
            z['budget_kwh_tag'] = W.get('budget_tag')
    elif art == 'frist':   # FRIST_V1
        z['alle_tage'] = _wert_pflicht(W, F, 'alle_tage')
        z['dauer_min'] = W.get('dauer_min')
        z['kwh'] = W.get('kwh')
        t = W.get('fertig_bis')
        m = _HHMM.match(t or '')
        if t is not None and not m:
            F.setdefault('fertig_bis', 'uhrzeit')
        z['fertig_bis'] = '%02d:%s' % (int(m.group(1)), m.group(2)) if m else t
        if W.get('frueh_tage') is not None:   # FRIST_TEMP_V1
            z['frueh_tage'] = W.get('frueh_tage')
        else:
            z.pop('frueh_tage', None)
        if W.get('fuehler'):
            z['fuehler'] = W.get('fuehler'); z['erledigt_c'] = W.get('erledigt_c') if W.get('erledigt_c') is not None else 60
            if _haltezeit(g):
                z['halten_min'] = W.get('halten_min')
                if z['halten_min'] is None:
                    z.pop('halten_min')
        else:
            z.pop('fuehler', None); z.pop('erledigt_c', None); z.pop('halten_min', None)
    if 'w_voll' in W:   # STROMHEIZUNG_FRAGEN_V1
        la = _fenster(W['w_laden']) if W.get('w_laden') else None
        if la is not None and all(a == b for a, b in la):
            la = None   # 00:00-00:00: jederzeit
        elif W.get('w_laden') and (la is None or any(a == b for a, b in la)):
            F.setdefault('w_laden', 'zeitfenster')
        _waerme(g, vs).update(voll_h=W.get('w_voll'), laden=la)
    if 'w_art' in W:
        _waerme(g, vs).update(cop=_ganz(_zahl(W.get('w_art'))), plus_k=W.get('w_plus'))
    if LADESCHALTER and 'speicher' in zv:   # LADESCHALTER_V1
        z['speicher'] = W.get('speicher')
    return g, F


def _hygiene_geht(g, F, feld):
    """der Regler am Boiler muss ueber der Temperatur gegen Legionellen stehen, sonst schaltet er vorher ab"""
    h, hoch = _d(_d(g.get('wasser')).get('hygiene')), _zahl(_d(g.get('wasser')).get('hoch_c'))
    if h and wasser_vorlage(g.get('vorlage')) == 'sperren' and hoch is not None and _zahl(h.get('c')) is not None and hoch < h['c'] + getattr(_anlage, '_HYGIENE_UEBER_K', 0):
        F.setdefault(feld, 'legio_regler')


def nimm_ww_speicher(g, V, W, F):   # WARMWASSER_PLAN_V1
    g = _kopie(g); art = wasser_vorlage(g.get('vorlage')); vs = _vs(g, V)
    if art is None:
        return g, F
    w = g['wasser'] = dict(WA_VORGABE, **_d(g.get('wasser'))); hoch = _wert_pflicht(W, F, 'wa_hoch')
    w.update(liter=W.get('wa_liter'), personen=W.get('wa_personen'), eigen_c=W.get('wa_eigen'), netz=W['wa_netz'] is True if 'wa_netz' in W else True)
    zahl, regler = _wert_vor(hoch)
    if zahl is not None and w['eigen_c'] is not None and w['eigen_c'] > zahl:
        F.setdefault('wa_hoch', 'wa_unter')
    f = W.get('wa_fuehler')
    if art == 'sperren':
        w['fuehler'], w['hoch_c'] = f, zahl
        _hygiene_geht(g, F, 'wa_hoch')
        return g, F
    sch, z = _d(g.get('schalten')), g['ziel']
    _d(_d(g.get('woraus')).get('gern'))['absicht'] = True   # sonst hoerte sie nicht auf den Plan
    if f:   # mit Fuehler haelt die Regel die Temperatur selbst mit im Blick
        zv = _d(vs.get('ziel')); gr = _kopie((_l(z.get('fuehler')) or _l(zv.get('fuehler')) or [{}])[0])
        alle = [x for x in _l(gr.get('entities')) if (x.get('entity') if isinstance(x, dict) else x)]
        gr['entities'] = alle if f in entities(gr) else [f]   # weitere Fuehler (Ersatz) bleiben nur neben dem, zu dem sie gehoeren
        g['ziel'] = dict(_kopie(zv), **dict(z if z.get('art') == zv.get('art') else {}, fuehler=[gr], soll=hoch))
        w['fuehler'], w['hoch_c'], zi = None, None, gr.get('id')
    else:
        g['ziel'], w['fuehler'], w['hoch_c'], zi = {'art': 'absicht'}, None, zahl, None
    for k in _l(sch.get('kontakte')):
        k['ziel'] = zi
    if 'ziel' in sch:   # Betriebsart
        sch['ziel'] = zi
    return g, F


def nimm_ww_zeiten(g, V, W, F):
    if not _wasser_neu(g, V):
        return g, F
    g = _kopie(g); t = W.get('wa_warm'); L = _fenster(t) if t else None
    if t and (L is None or any(a == b for a, b in L)):
        F.setdefault('wa_warm', 'zeitfenster')
    if t and W.get('wa_warm_c') is None:
        F.setdefault('wa_warm_c', 'pflicht')
    hoch = _wert_vor(_d(g.get('ziel')).get('soll'))[0] if _d(g.get('ziel')).get('soll') is not None else _zahl(g['wasser'].get('hoch_c'))
    if t and hoch is not None and (W.get('wa_warm_c') or 0) > hoch:
        F.setdefault('wa_warm_c', 'wa_ueber')
    g['wasser'].update(warm=L, warm_c=W.get('wa_warm_c') if L else None)
    return g, F


def nimm_ww_legio(g, V, W, F):
    if not felder_ww_legio(g, V):   # nicht gefragt: es bleibt, wie es ist
        return g, F
    g = _kopie(g); app = W.get('wa_wer') == 'app'; h = {'c': W.get('wa_hc'), 'halten_min': W.get('wa_hmin'), 'alle_tage': W.get('wa_htage')}
    for f, k in (('wa_hc', 'c'), ('wa_hmin', 'halten_min'), ('wa_htage', 'alle_tage')):
        if app and h[k] is None:
            F.setdefault(f, 'pflicht')
        elif not app and f in F:   # nicht gefragt
            F.pop(f)
    g['wasser']['hygiene'] = h if app else None
    _hygiene_geht(g, F, 'wa_hc')
    return g, F


def nimm_woraus(g, V, W, F):
    g = _kopie(g)
    if _wasser_neu(g, V):   # WARMWASSER_PLAN_V1: nichts gefragt, nichts geaendert
        return g, F
    if _nur_fuehler(g, V) or freigabe_nur(_vs(g, V)):   # LADEPUMPE_V1, HEIZSTAB_FREIGABE_V1: nichts gefragt, nichts geaendert
        return g, F
    vs = _vs(g, V)
    wr, wv = g['woraus'], _d(vs.get('woraus'))
    ge = wr['gern']
    preis = _nur_preis(g, V)
    if preis or W.get('quelle') == 'preis':   # OHNE_PV_V1: allein die Preisgrenze gibt es frei
        preis, ge['ueberschuss'], ge['absicht'] = True, None, False
    elif 'quelle' in W:
        mod = W.get('quelle')
        if mod in ('plan_ueberschuss', 'ueberschuss'):
            ein, aus = _schwellen(g, V)
            for i in range(len(ein)):
                ein[i], aus[i] = W.get('ein_%d' % i), W.get('aus_%d' % i)
                for x, v in (('ein_%d' % i, ein[i]), ('aus_%d' % i, aus[i])):
                    if v is None:
                        F.setdefault(x, 'pflicht')
                if ein[i] is not None and aus[i] is not None and aus[i] > ein[i]:
                    F.setdefault('aus_%d' % i, 'flattert')
            u0 = _d(ge.get('ueberschuss')) or _d(_d(wv.get('gern')).get('ueberschuss'))
            if u0.get('bezug_zaehlt') is True:   # BEZUG_V1: unter der eigenen Leistung kaeme der Rest aus dem Netz
                mind = [_zahl(_d(g.get('schalten')).get('min_w')) or 0] if _d(g.get('schalten')).get('art') == 'leistung' else _w_stufen(g)
                for i in range(len(aus)):
                    if aus[i] is not None and i < len(mind) and aus[i] < max(1, round(mind[i])):
                        F.setdefault('aus_%d' % i, 'netzbezug')
            ge['ueberschuss'] = {'ein_w': ein, 'aus_w': aus, 'netz_w': u0.get('netz_w'), 'glaetten_min': u0.get('glaetten_min') or 5,
                                 'reserve': u0.get('reserve', 'rang') if u0.get('reserve', 'rang') in ('rang', 0) else 'rang',
                                 **({'bezug_zaehlt': True} if u0.get('bezug_zaehlt') is True else {})}   # BEZUG_V1
            ge['absicht'] = mod == 'plan_ueberschuss'
        else:
            ge['ueberschuss'] = None
            ge['absicht'] = True
    if 'noetig' in W:
        wr['noetig'] = {'immer': W['noetig'] is True, 'ohne_plan': W['noetig'] is True}   # gekoppelt: noetig ohne Plan heisst auch immer
    ge['wenn'] = [dict(_kopie(b), entity=W['wenn_%d' % i]) for i, b in enumerate(_l(_d(wv.get('gern')).get('wenn'))) if W.get('wenn_%d' % i)]
    if isinstance(wv.get('budget'), dict):
        frei, alt = APP_KANN['elektroheizung'], _budget_gilt(g)   # BUDGET_SELBST_V1
        mx = _wert_pflicht(W, F, 'budget_max', pflicht=not frei or any(W.get(x) is not None for x in ('budget_vorladen', 'budget_vorladen_e', 'budget_zaehler')))
        mv = (_wert_pflicht(W, F, 'budget_vorladen', pflicht=False) if 'budget_vorladen' in W else _kopie(alt.get('max_kwh_vorladen'))) if frei else _wert_bau(_wert_vor(_d(_d(g['woraus']).get('budget')).get('max_kwh_vorladen', wv['budget'].get('max_kwh_vorladen')))[0], None) if preis and 'budget_vorladen' not in W else _wert_pflicht(W, F, 'budget_vorladen')
        e = W.get('budget_zaehler')
        wr['budget'] = {'heute_kwh': {'entity': e, 'attribut': None, 'vorgabe': 0} if e else None, 'max_kwh': mx, 'max_kwh_vorladen': mv if mv is not None else _kopie(mx)} if e or frei and mx is not None else None
    for k, f in (('akku_bis_pct', 'akku_bis'), ('netz_bis_ct', 'netz_bis')):   # GERAET_V2: nur, wenn das Feld gezeigt wurde
        if f in W or f + '_e' in W:
            w = _wert_pflicht(W, F, f, pflicht=f == 'netz_bis' and preis)
            if w is None:
                ge.pop(k, None)   # leer: kein Schluessel (ein V1-Block kennt ihn nicht)
            else:
                ge[k] = w
                g['fassung'] = GERAET_FASSUNG_V2
    if _nur_draussen(g) and any(ge.get(k) is not None for k in ('akku_bis_pct', 'netz_bis_ct')) and not _budget_gilt(g):   # kein Thermometer schaltet ab: dann begrenzt die Tagesmenge
        F.setdefault('budget_max', 'draussen_menge')
    g['rang'] = W.get('rang')
    return g, F


def _fenster(t):
    """'08:00-18:00, 20:00-22:00' -> [['08:00', '18:00'], ...] oder None (kaputt)."""
    R = []
    for p in str(t).split(','):
        m = _FENSTER.match(p)
        if not m:
            return None
        a, b = (_HHMM.match(x) for x in m.groups())
        if not a or not b:
            return None
        R.append(['%02d:%s' % (int(a.group(1)), a.group(2)), '%02d:%s' % (int(b.group(1)), b.group(2))])
    return R or None


def nimm_schutz(g, V, W, F):
    g = _kopie(g)
    vs = _vs(g, V)
    if freigabe_nur(vs):
        if 'akku_zuerst' in W:   # AKKU_ZUERST_V1: ja ist die Vorgabe und steht nicht im Geraet
            g['schutz'].pop('akku_zuerst', None)
            if W['akku_zuerst'] is False:
                g['schutz']['akku_zuerst'] = False
        return g, F
    s, sv = g['schutz'], _d(vs.get('schutz'))
    if _wasser_neu(g, V):   # WARMWASSER_PLAN_V1
        s['min_lauf_min'], s['pause_min'], g['rang'] = _wert_pflicht(W, F, 'min_lauf'), W.get('pause'), W.get('rang')
        if 'hysterese' in W:
            g['ziel']['hysterese_k'] = W['hysterese']
    elif _d(vs.get('waerme')):   # STROMHEIZUNG_FRAGEN_V1
        if 'min_lauf' in W:
            s['min_lauf_min'], s['pause_min'] = _wert_pflicht(W, F, 'min_lauf'), W.get('pause')
        if 'hysterese' in W:
            g['ziel']['hysterese_k'] = W['hysterese']
        _waerme(g, vs)['norm_c'], g['rang'] = W.get('w_norm'), W.get('rang')
    elif not nur_geplant(vs):   # GEPLANT_FRAGEN_V1: was nicht gefragt wurde, bleibt
        s['min_lauf_min'] = _wert_pflicht(W, F, 'min_lauf')
        s['pause_min'] = W.get('pause')
        if 'starts_tag' in s or W.get('starts') is not None:
            s['starts_tag'] = W.get('starts')
        t = W.get('zeitfenster')
        zf = _fenster(t) if t else None
        if t and zf is None:
            F.setdefault('zeitfenster', 'zeitfenster')
        if 'zeitfenster' in s or zf:
            s['zeitfenster'] = zf
    else:   # GERAET_KURZ_V1
        _nimm_einmal(g['ziel'], W, F)
        if 'start_zeiten' in W:   # START_ZEITEN_V1
            t = W.get('start_zeiten')
            S = _fenster(t) if t else None
            if t and (S is None or any(a == b for a, b in S)):
                F.setdefault('start_zeiten', 'zeitfenster')
            g['ziel'].pop('start_zeiten', None)
            if S:
                g['ziel']['start_zeiten'] = S
        _nimm_popup(g['ziel'], W, F)
        if 'rang' in W:
            g['rang'] = W['rang']
        if _d(vs.get('schalten')).get('art') == 'empfehlung':
            return g, F
    fv = sv.get('freigabe') if isinstance(sv.get('freigabe'), dict) else FREIGABE_VORGABE
    if W.get('freigabe') and W['freigabe'] in entities(g.get('schalten')):   # der eigene Stecker: aus, also keine Freigabe, also nie an
        F.setdefault('freigabe', 'freigabe_selbst')
    s['freigabe'] = dict(_kopie(fv), entity=W['freigabe']) if W.get('freigabe') else None
    sp = []
    for i, b in enumerate(_l(sv.get('sperren'))):
        e = W.get('sperre_%d' % i)
        if not e:
            continue
        b = dict(_kopie(b), entity=e)
        if ist_verweis(b.get('wert')) or _zahl(b.get('wert')) is not None:
            if W.get('sperre_%d_wert' % i) is None:
                F.setdefault('sperre_%d_wert' % i, 'pflicht')
            b['wert'] = W.get('sperre_%d_wert' % i)
        sp.append(b)
    s['sperren'] = sp
    return g, F


NIMM = {'user': nimm_user, 'heizart': nimm_heizart, 'modus': lambda g, V, W, F: (g, F), 'schalten': nimm_schalten, 'ziel': nimm_ziel, 'ww_speicher': nimm_ww_speicher, 'ww_zeiten': nimm_ww_zeiten, 'ww_legio': nimm_ww_legio, 'woraus': nimm_woraus, 'schutz': nimm_schutz}


def _behalten(o, a, b):
    """WERTE_BLEIBEN_V1: o ist der Block, wie er war; a und b baut derselbe Schritt aus den alten und den neuen Angaben -> o mit genau den Aenderungen von a nach b. Was der
    Assistent nicht kennt oder anders schreibt (eigene Schwellen, weitere Sperren, ein Regler ohne Zahl), bleibt so stehen."""
    if a == b:
        return _kopie(o)
    if isinstance(o, dict) and isinstance(a, dict) and isinstance(b, dict):
        r = _kopie(o)
        for k in a:
            if k not in b:
                r.pop(k, None)
        for k in b:
            if k not in a or a[k] != b[k]:
                r[k] = _behalten(o[k], a[k], b[k]) if k in a and k in o else _kopie(b[k])
        return r
    if isinstance(o, list) and isinstance(a, list) and isinstance(b, list):
        for s in ('id', 'text', 'entity'):
            O, A, B = ([_d(x).get(s) for x in L] for L in (o, a, b))
            if all(isinstance(x, str) for x in O + A + B) and all(len(set(L)) == len(L) for L in (O, A, B)):
                rest = [_kopie(x) for k, x in zip(O, o) if k not in A and k not in B and _d(x).get('entity', '') is not None]   # ein leerer Platz der Vorlage ist nichts, was bleiben muesste
                return [_behalten(o[O.index(k)], a[A.index(k)], x) if k in O and k in A else _kopie(x) for k, x in zip(B, b)] + rest
    return _kopie(b)


def _stufen_angleichen(alt, g, V, urs=None):
    """STUFEN_V1: kommt beim Aendern eine Schaltstufe dazu oder faellt eine weg, bekommt jede Stufe wieder ihre Schwelle. Eine eigene Schwelle bleibt an ihrer Stufe, solange dort dieselbe
    Leistung zusammenkommt; die uebrigen stehen auf dem Vorschlag, nie unter der Stufe davor.
    urs: das Geraet beim Oeffnen -- eine Stufe, die beim Wechsel der Entity nur anders heisst (ba_umziehen), findet dort ihre eigene Schwelle wieder."""
    u = _d(_d(_d(g.get('woraus')).get('gern')).get('ueberschuss'))
    ids = lambda x: [_d(k).get('id') for k in _l(_d(x.get('schalten')).get('stufen' if _d(x.get('schalten')).get('art') == 'betriebsart' else 'kontakte'))]
    A, I = ids(alt), ids(g)
    if not u or A == I or not I:
        return
    o = _kopie(g)
    o['woraus']['gern']['ueberschuss'] = None
    (ve, va), kn = _schwellen_vorschlag(g) if u.get('bezug_zaehlt') is True else _schwellen(o, V), _w_stufen(g)
    Q = [(A, _w_stufen(alt), _l(u.get('ein_w')), _l(u.get('aus_w')))]
    uu = _d(_d(_d(_d(urs).get('woraus')).get('gern')).get('ueberschuss'))
    if uu and _d(_d(urs).get('schalten')).get('art') == 'betriebsart' == _d(g.get('schalten')).get('art'):
        Q.append((ids(urs), _w_stufen(urs), _l(uu.get('ein_w')), _l(uu.get('aus_w'))))
    ein, aus, mehr = [], [], 0
    for i, k in enumerate(I):
        x = next(((E[a.index(k)], X[a.index(k)]) for a, w, E, X in Q if k in a and a.index(k) < min(len(E), len(X), len(w)) and w[a.index(k)] == kn[i]), None)
        if x:
            ein.append(x[0]); aus.append(x[1])
            mehr = max(0, (_zahl(ein[i]) or 0) - ve[i])
        else:
            ein.append(_ganz(ve[i] + mehr)); aus.append(_ganz(va[i] + mehr))
    u['ein_w'], u['aus_w'] = ein, aus


def nimm_aendern(sid, g, V, L, E, W, F, lies, urs=None):
    """WERTE_BLEIBEN_V1: ein Schritt beim Aendern eines vorhandenen Geraets. L die Felder, wie sie dastanden, E die Eingabe {id: Wert}, (W, F) daraus gelesen. Nur was der Mensch
    geaendert hat, aendert den Block; ein Befund zaehlt nur an einem Feld, das er angefasst hat (oder wenn seine Aenderung ihn erst ausloest). urs: (Block, Vorlagen), wie das Geraet
    beim Oeffnen war -- nur was schon dort fehlte, darf weiter fehlen; ein Feld, das erst mit einer neuen Schaltart oder Stufe dazukam, will ausgefuellt sein."""
    g = _kopie(g)
    leer = lambda x: None if x in ('', []) else x
    gleich = {f['id'] for f in L if leer(E.get(f['id'])) == leer(f.get('vor'))}
    if sid == 'schalten' and any(f['id'].startswith(('leistung', 'kontakt', 'ls_', 'ba_')) for f in L if f['id'] not in gleich) \
            and _d(_d(_d(_vs(g, V).get('woraus')).get('gern')).get('ueberschuss')).get('bezug_zaehlt') is True:
        _schwellen_folgen(g, g, True)   # BEZUG_V1: ein Geraet von vorher stellt um, sobald der Mensch seine Leistung oder seine Schalter aendert; ohne Aenderung bleibt der Block
    W0, F0 = lesen(L, {f['id']: f.get('vor') for f in L}, lies)
    n0, F0 = NIMM[sid](g, V, W0, F0)
    n1, F = NIMM[sid](g, V, W, F)
    FU = F0
    if urs is not None and (not sid.startswith('ww_') or isinstance(_d(urs[0]).get('wasser'), dict)):   # WARMWASSER_PLAN_V1: ein Geraet von vorher hatte diese Seite nicht
        LU = FELDER[sid](*urs)
        WU, FU = lesen(LU, {f['id']: f.get('vor') for f in LU}, lies)
        _g, FU = NIMM[sid](urs[0], urs[1], WU, FU)
    F = {i: c for i, c in F.items() if not (i in gleich and F0.get(i) == c and FU.get(i) == c)}
    if F:
        return g, F
    if sid == 'ww_speicher' and not isinstance(g.get('wasser'), dict):   # WARMWASSER_PLAN_V1: ein Geraet von vorher: wer die Seite speichert, laesst es ab jetzt vorausplanen, auch wenn jeder Vorschlag stimmt
        return n1, F
    r = _behalten(g, n0, n1)
    if sid == 'schalten':
        _stufen_angleichen(g, r, V, urs and urs[0])
    return r, F


def entities(x):
    """alle Entity-Kennungen im Block (fuer die Werte des Satzes)."""
    R = []
    if isinstance(x, dict):
        for k, v in x.items():
            if k in ('entity', 'messung', 'netz_w', 'fuehler') and isinstance(v, str) and _EID.match(v):
                R.append(v)
            else:
                R += entities(v)
    elif isinstance(x, list):
        for v in x:
            R += [v] if isinstance(v, str) and _EID.match(v) else entities(v)
    return [e for i, e in enumerate(R) if e not in R[:i]]


def entwurf_inhalt(gid, g, satz, um, modus=None):
    """-> der Inhalt der Datei geraete_entwurf/<id>.json (Marke entwurf; nur gelesen von einrichtung.py --geraet-entwurf). GERAET_UEBERNEHMEN_V1: mit
    Modus dazu "modus" (einrichtung.py GERAET_ENTWURF_V2); ohne wie 1.14.0."""
    E = {'entwurf': True, 'fassung': ENTWURF_FASSUNG, 'marke': MARKE, 'id': gid, 'geraet': _kopie(g), 'satz': satz, 'um': um, 'version': INTEGRATION_VERSION}
    if modus is not None:
        E['modus'] = modus
    return E
# ---- GERAET_ASSISTENT_V1 Ende rein


def vorlagen_lesen(anzeige_pfad):
    """im Executor: die Vorlagen aus dem Katalog der Integration (kern._A, wie die Einrichtung) und die belegten ids (Plaetze des Katalogs,
    Dinge des Standorts aus dem Anzeige-Modell -- nur gelesen). -> (V, belegt)"""
    K = katalog_lesen()   # ERST_GEBRAUCHT_V1: ohne auf die Suche zu warten, die nach der Uebersicht im Hintergrund laeuft
    if not K:
        raise ValueError('Katalog nicht lesbar')
    V = _kopie(vorlagen(K))
    belegt = set(_d(K.get('plaetze'))) | set(_d(K.get('eintraege')))
    SD = []
    if os.path.exists(os.path.join(_kern._STANDARD, 'anlage.json')):   # LADESCHALTER_V1: die Speicher ohne Platz stehen nur im Standort (mit Kennwerten); in Home Assistant gibt es ihn nicht, dann nur das Anzeige-Modell
        with _kern.SPERRE:
            _kern._A().neu_laden()
            try:
                SD = _kern._A().dinge('stromspeicher')
            except Exception:   # noqa: BLE001
                SD = []
    res = anzeige_lesen(anzeige_pfad)
    if res.get('ok'):
        belegt |= {d.get('id') for d in _l(_d(res.get('anzeige')).get('dinge')) if isinstance(d, dict) and isinstance(d.get('id'), str)}
    if LADESCHALTER:   # LADESCHALTER_V1: die Wahl an jede Vorlage mit ziel.speicher
        sw = speicher_wahl(_d(res.get('anzeige')).get('dinge') if res.get('ok') else [], SD)
        for v in V.values():
            if isinstance(v, dict) and 'speicher' in _d(_d(v.get('vorschlag')).get('ziel')):
                v[SPEICHER_WAHL] = [list(x) for x in sw]
    F = [(_d(d).get('platz') == 'warmwasser', _d(r).get('entity_id')) for d in _l(_d(res.get('anzeige')).get('dinge') if res.get('ok') else []) for r in _d(_d(d).get('rollen')).values()]
    for v in (V[i] for i in _satz.OHNE_PLANSIGNAL if isinstance(V.get(i), dict)):   # LADEPUMPE_V1
        v[WW_FUEHLER] = {'hier': [e for w, e in F if w and e], 'sonst': [e for w, e in F if not w and e]}
    return V, belegt


def entwurf_schreiben(conf_pfad, gid, inhalt):
    """im Executor, die EINE Stelle, an der der Assistent schreibt: /config/energiesteuerung/geraete_entwurf/<id>.json -- neu angelegt (O_EXCL,
    kein Symlink verfolgt), nie ueberschrieben; ist <id> vergeben, <id>_2 ... inhalt(id) -> dict. -> (id, Pfad)."""
    o = ziel_ordner(conf_pfad)
    d = os.path.join(o, GERAETE_ORDNER)
    if os.path.islink(d):
        raise ValueError('%s ist ein Symlink -- geschrieben wird nur in einen echten Ordner' % GERAETE_ORDNER)
    if not os.path.isdir(d):
        os.mkdir(d, 0o755)
    if os.path.realpath(d) != d or os.path.dirname(d) != o:
        raise ValueError('%s liegt nicht unter dem Ordner der Energiesteuerung' % GERAETE_ORDNER)
    for n in range(1, 100):   # atomar: erst eine verborgene Temp-Datei (O_EXCL, fsync), dann os.link auf den Namen -- scheitert, wenn er vergeben ist
        name = gid if n == 1 else '%s_%d' % (gid[:ID_MAX], n)
        p = os.path.join(d, name + '.json')
        tmp = os.path.join(d, '.%s.tmp%d' % (name, os.getpid()))
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_NOFOLLOW', 0), 0o644)
        try:
            with os.fdopen(fd, 'w', encoding='utf-8') as fh:
                fh.write(json.dumps(inhalt(name), ensure_ascii=False, indent=1) + '\n')
                fh.flush()
                os.fsync(fh.fileno())
            try:
                os.link(tmp, p)
            except FileExistsError:
                continue
            return name, p
        finally:
            os.unlink(tmp)   # die Temp-Datei geht immer weg; ein halber Entwurf liegt nie unter <id>.json
    raise ValueError('kein freier Dateiname fuer %s' % gid)


def grund(x):
    """eine Ausnahme beim Lesen/Speichern -> Klartext ohne Ausnahmetyp und ohne Pfad."""
    if isinstance(x, ValueError):
        return GRUND_ORDNER
    if isinstance(x, OSError):
        return GRUND_RECHTE
    return GRUND_SONST


def _ist_admin_sync(u):
    return u is not None and bool(getattr(u, 'is_admin', False))


EINGABE_BLEIBT = True   # EINGABE_BLEIBT_V1. Rueckweg: sed -i 's/^EINGABE_BLEIBT = True/EINGABE_BLEIBT = False/' geraet_flow.py


def mit_eingabe(schema, fehler, eingabe):
    """EINGABE_BLEIBT_V1 (21.12.2026, am Frontend gelesen): nach einem Befund baut die Oberflaeche das Formular neu und fuellt es aus dem Schema -- ohne das
    hier staenden wieder die Vorschlaege da, jede Wahl der Seite waere weg und ein zweites Weiter naehme sie nie. -> Schema mit der Eingabe als Vorschlag;
    ein geleertes Feld bleibt leer. Ohne Befund oder Eingabe das Schema selbst."""
    if not EINGABE_BLEIBT or not fehler or not isinstance(eingabe, dict):
        return schema
    S = {}
    for key, feld in schema.schema.items():
        if isinstance(key, vol.Marker):
            neu = copy.copy(key)
            h = {k: v for k, v in (key.description or {}).items() if k != 'suggested_value'}
            if eingabe.get(key.schema) is not None:
                h['suggested_value'] = eingabe[key.schema]
            neu.description = h or None
            key = neu
        S[key] = feld
    return vol.Schema(S)


class AssistentMixin:
    """GERAET_ASSISTENT_V1 + GERAET_UEBERNEHMEN_V1: die Schritte des Assistenten fuer jeden Flow (Subentry und Optionen). Braucht self.hass,
    self.context, async_show_form, async_abort. self._aendern: None (neues Geraet) oder {'id', 'name'} (Werte aendern eines Geraets aus der App)."""

    _V = None
    _V0 = None
    _belegt: set = set()
    _g = None
    _aendern = None
    _da = None        # GERAET_AN_V1: was die App schon kennt (None = noch nicht gefragt)
    _griffe: list = []   # ZWEI_SCHREIBER_V1: was die App an Akku und Waermepumpe ueber Home Assistant stellt
    _name = None      # GERAET_AN_V1: der Name vor dem Fund an der Messung
    _bestaetigt = frozenset()   # MESSUNG_HAUS_V1: Sensoren, die nach der Nachfrage noch einmal kamen
    _nochmal = frozenset()   # Seiten, die noch einmal gezeigt werden, weil eine fruehere Antwort sie aendert
    _dran = None      # GERAET_KURZ_V1: die Seiten, die der Mensch schon hatte
    _umst = None   # UMSTELLEN_V1
    _teil = None   # AUFTEILEN_V1
    _elektro = None   # ELEKTROHEIZUNG_V1: {'wie', 'womit', 'misst'}, solange eine Elektroheizung angelegt wird
    _umgestellt = False   # GERAET_KURZ_V1: ein anderer Weg (Modus) ist gewaehlt, dessen Fragen er noch nicht kennt
    _an = None        # GERAET_AN_V1: das vorhandene Geraet, das die Steuerung bekommt
    _reg = None       # GERAET_WAHL_V1: die Registry, einmal je Flow gelesen
    _gezeigt = None   # GERAET_WAHL_V1: Felder, die schon einmal zu sehen waren (nur beim ersten Mal wird vorbelegt; geleert bleibt leer, auch nach einer anderen Schaltart)
    _urs = None       # WERTE_BLEIBEN_V1: (Block, Vorlagen), wie das Ger\u00e4t beim \u00d6ffnen war
    _je_modus = None  # MODUS_BLEIBT_V1: {Modus: Block}, wie er dort zuletzt war
    _nummern = None   # PROGRAMM_FRAGE_V1: (Geraet, {Name: Nummer}), einmal geholt
    _vorher = None    # NACHEINANDER_V1: der Block, von dem dieser Assistent ausgeht (None: noch keiner)

    def _lies(self, eid):
        s = self.hass.states.get(eid) if isinstance(eid, str) else None
        return {'state': s.state, 'attributes': dict(s.attributes)} if s is not None else None

    async def _vorlagen(self):
        """-> None oder ein Abbruch mit Grund. V0 = Vorlagen des Katalogs, V = mit dem gewaehlten Modus."""
        if self._V0 is None:
            try:
                self._V0, self._belegt = await self.hass.async_add_executor_job(vorlagen_lesen, self.hass.config.path(*ANZEIGE_DATEI))
            except Exception:   # noqa: BLE001 -- ohne Katalog kein Assistent, nie still
                return self.async_abort(reason='keine_vorlagen', description_placeholders={'fehler': GRUND_KATALOG})
            if not self._V0:
                return self.async_abort(reason='keine_vorlagen', description_placeholders={'fehler': GRUND_KEINE})
            st = await standort_holen(self.hass)
            app_kann_lesen(st)
            if st.get('ok'):
                ohne_pv_marke(self._V0, st.get('antworten'))
                ladepumpe_vorgabe(self._V0, st)
                heizgrenze_vorgabe(self._V0, st)
                legio_marke(self._V0, st)
            self._V = _kopie(self._V0)
        return None

    async def async_step_user(self, user_input=None):
        r = await self._vorlagen()
        if r is not None:
            return r
        if VORHANDEN and self._da is None and user_input is None and self._g is None and self._an is None:
            self._da = await self._vorhandene()
            if self._da:
                return await self.async_step_geraet_wahl()
        return await self._schritt('user', user_input)

    async def _vorhandene(self):
        if not await self._darf_uebernehmen():
            return []
        k = (self.hass.data.get(DOMAIN) or {}).get(self._eintrag_id())
        from . import kern as _kern
        st = await standort_holen(self.hass)
        L, self._griffe = vorhandene(st, getattr(k, 'data', None), _satz.name_klar), stellwege_griffe(st, _kern.griff_teil)
        for x in (await self.hass.async_add_executor_job(kacheln.lesen, self.hass.config.path(*kacheln.DATEI)))[0]:   # KACHEL_SCHALTER_V1: was der Mensch auf einer Kachel schaltet, stellt nicht zugleich die App
            if x.get('schalter'):
                self._griffe.append({'id': 'kachel:' + x['id'], 'name': 'deine Kachel \u201e%s\u201c' % x['name'], 'block': {'schalten': {'entity': x['schalter']}}})
        ohne = any(_d(_d(self._V0).get(v)).get(OHNE_PV) for v in HEIZSTAB_VORLAGEN) and 'elektroboiler' not in dict(art_wahl(self._V0))   # OHNE_PV_V1: ein nur gemessener Heizstab laesst sich ohne PV nicht dazunehmen
        return [x for x in L if x['block'] is not None or x['platz'] != 'heizstab' or not ohne]

    async def async_step_geraet_wahl(self, user_input=None):
        """GERAET_AN_V1: ist es eines der Geraete, die die App schon kennt?"""
        fehler = {}
        if user_input is not None:
            w = user_input.get(WAHL_FRAGE)
            x = next((x for x in self._da if x['id'] == w), None)
            if w is None:   # WAHL_OFFEN_V1: keine Antwort ist nicht "ein neues Geraet"
                fehler[WAHL_FRAGE] = 'waehlen'
            elif x is None:
                return await self.async_step_user()
            elif x['block'] is None:
                self._an = x
                return await self.async_step_user()
            elif not wahl_pruefen(x, fehler):
                return await self._aendern_ab(x['id'], x['name'], x['block'], x['an'], x['scharf'])
        O = [(x['id'], (WAHL_EMPFIEHLT if _d(_d(x['block']).get('schalten')).get('art') == 'empfehlung' else WAHL_STEUERT) % x['name'] if x['block'] is not None else WAHL_MISST % (x['name'], self._wert(x['w']))) for x in self._da] + [(WAHL_NEU, WAHL_NEU_TEXT)]
        S = vol.Schema({vol.Optional(WAHL_FRAGE): selector.SelectSelector(selector.SelectSelectorConfig(
            options=[selector.SelectOptionDict(value=w, label=t) for w, t in O], mode=selector.SelectSelectorMode.LIST))})   # nichts vorgewaehlt: der Mensch sagt, welches er meint
        return self.async_show_form(step_id='geraet_wahl', data_schema=mit_eingabe(S, fehler, user_input), errors=fehler)

    def _wert(self, eid):
        s = self._lies(eid)
        z = _zahl(s['state']) if s else None
        f = MESS_WATT.get(s['attributes'].get('unit_of_measurement')) if z is not None else None
        return ' (%.0f W)' % (z * f) if f else ''

    async def _aendern_ab(self, gid, name, block, an, scharf=False):
        """Werte aendern: der Assistent mit dem Block belegt, die Art des Geraets bleibt; uebernommen wird unter derselben id."""
        g = _kopie(block)
        vid = g.get('vorlage')
        if self._da is None and VORHANDEN:
            self._da = await self._vorhandene()
        if vid not in self._V0:
            return self.async_abort(reason='ohne_vorschlag', description_placeholders={'name': name})
        g.setdefault('name', name)
        m = modus_von(g, self._V0)
        self._V = modus_setzen(self._V0, vid, m) if m else _kopie(self._V0)
        self._g = g
        self._aendern = {'id': gid, 'name': name, 'an': an, 'scharf': scharf}
        self._urs, self._je_modus, self._vorher = (_kopie(g), self._V), {}, block
        return await self._weiter('user')

    async def async_step_heizart(self, user_input=None):   # ELEKTROHEIZUNG_V1
        return await self._schritt('heizart', user_input)

    async def async_step_modus(self, user_input=None):
        return await self._schritt('modus', user_input)

    async def async_step_schalten(self, user_input=None):
        return await self._schritt('schalten', user_input)

    def _fs(self):
        """PROGRAMM_FRAGE_V1: was das Geraet hinter dem Start-Knopf mitbringt, oder None."""
        sch = _d(_d(self._g).get('schalten'))
        if sch.get('art') != 'fernstart' or not hasattr(_anlage, 'FS_AKTIONEN_NAMEN') or not APP_KANN['fs_programm']:   # die App kennt Programme ab diesem Vertrag
            return None
        return _prog.teile(self.hass, _d((_l(sch.get('kontakte')) or [None])[0]).get('entity'))

    def _prog_seite(self):   # SMART_EIN_V1: dieselbe Seite fragt auch am Waschgeraet, ob die App es einschalten darf
        t = self._fs()
        return _prog.moeglich(t) or APP_KANN['smart_ein'] and _prog.ein_moeglich(t)

    async def async_step_programm(self, user_input=None):
        """PROGRAMM_FRAGE_V1: der Mensch waehlt sein Programm am Geraet, die App merkt es sich und startet es. Gefragt wird nur, was sie dafuer nicht wissen kann: womit das Geraet
        nach dem Einschalten von selbst dasteht (das ist keine Wahl), und ob sie es einschalten darf."""
        t, fehler = self._fs(), {}
        if not self._prog_seite():
            return await self._weiter('programm')
        if not _prog.moeglich(t):   # SMART_EIN_V1
            sch = _prog.ergaenzen(self._g['schalten'], t)
            if user_input is not None:
                self._g = dict(self._g, schalten=dict(sch, smart_ein={'entity': t['strom']} if user_input.get(PROG_WECKEN) else None))
                return await self._weiter('programm')
            return self.async_show_form(step_id='programm', data_schema=vol.Schema({vol.Required(PROG_WECKEN, default=sch.get('smart_ein', True) is not None): selector.BooleanSelector()}), errors={}, description_placeholders={'wie': PROG_EIN})
        sch = _prog.ergaenzen(self._g['schalten'], t)   # PROGRAMM_NACH_V1: Tuer und Fernstart gehoeren zum Programm, auch wenn die Seite davor nie abgeschickt wurde
        P = _d(sch.get('programm'))
        if self._nummern is None or self._nummern[0] != t['geraet'] or not self._nummern[1]:
            self._nummern = (t['geraet'], await _prog.nummern(self.hass, t) or dict(_d(P.get('nummern'))))
        N, W = self._nummern[1], await _prog.namen(self.hass, t['marke'])
        noch = _d(user_input).get(PROG_OHNE) == 'noch'
        if noch:   # nachgesehen: jetzt mit der Liste, oder noch immer ohne
            user_input = None
        if user_input is not None:
            if not N:
                if user_input.get(PROG_OHNE) == 'ohne':
                    self._g = dict(self._g, schalten=dict(sch, programm=None, wecken=None))
                    return await self._weiter('programm')
                fehler[PROG_OHNE] = 'waehlen'
            elif user_input.get(PROG_NORMAL) not in N:
                fehler[PROG_NORMAL] = 'waehlen'
            else:
                self._g = dict(self._g, schalten=dict(sch, wecken={'entity': t['wecken']} if t['wecken'] and user_input.get(PROG_WECKEN) else None, programm={
                    'entity': t['programm'], 'standard': user_input[PROG_NORMAL], 'aktion': {'dienst': _prog.MARKEN[t['marke']]['dienst'], 'geraet': t['geraet']}, 'nummern': dict(N)}))
                return await self._weiter('programm')
        if N:
            vor = P.get('standard') if P.get('standard') in N else _prog.NORMAL if _prog.NORMAL in N else None
            S = {vol.Optional(PROG_NORMAL, description={'suggested_value': vor} if vor else None): selector.SelectSelector(selector.SelectSelectorConfig(
                options=[selector.SelectOptionDict(value=n, label=_prog.name(W, n)) for n in sorted(N, key=lambda n: (n != vor, _prog.name(W, n).lower()))], mode=selector.SelectSelectorMode.LIST))}
            if t['wecken']:
                S[vol.Required(PROG_WECKEN, default=not P or bool(sch.get('wecken')))] = selector.BooleanSelector()
        else:
            S = {vol.Optional(PROG_OHNE): selector.SelectSelector(selector.SelectSelectorConfig(
                options=[selector.SelectOptionDict(value='noch', label=PROG_NOCH), selector.SelectOptionDict(value='ohne', label=PROG_OHNE_JA)], mode=selector.SelectSelectorMode.LIST))}
        return self.async_show_form(step_id='programm', data_schema=mit_eingabe(vol.Schema(S), fehler, user_input), errors=fehler, description_placeholders={
            'wie': PROG_WIE if N else PROG_STUMM_NOCH if noch else PROG_STUMM})

    async def async_step_ziel(self, user_input=None):
        return await self._schritt('ziel', user_input)

    async def async_step_ww_speicher(self, user_input=None):   # WARMWASSER_PLAN_V1
        return await self._schritt('ww_speicher', user_input)

    async def async_step_ww_zeiten(self, user_input=None):
        return await self._schritt('ww_zeiten', user_input)

    async def async_step_ww_legio(self, user_input=None):
        return await self._schritt('ww_legio', user_input)

    async def async_step_woraus(self, user_input=None):
        return await self._schritt('woraus', user_input)

    async def async_step_schutz(self, user_input=None):
        return await self._schritt('schutz', user_input)

    def _felder(self, sid):
        if sid == 'user':
            L = felder_user(self._g, self._V, self._an)
            return [dict(f, vor=ELEKTRO) if f['id'] == 'vorlage' and self._elektro and ELEKTRO in dict(f['optionen']) else f for f in L]
        if sid == 'heizart':
            return felder_heizart(self._g, self._V0, self._elektro) if self._elektro else []
        if sid == 'schalten':
            self._ba_lesen()
        L = FELDER[sid](self._g, self._V)
        if sid == 'schalten' and self._elektro and self._elektro.get('misst'):
            return [dict(f, k=f['k'].replace(OPT, ''), pflicht=True) if f['id'] == 'messung' else f for f in L if f['id'] != 'messung' or self._elektro['misst'] == 'ja']
        return L

    def _ba_lesen(self):
        """MODUS_ERKANNT_V1: steht die Entity mit den Betriebsarten schon im Block, stehen auch die gewaehlten Betriebsarten gleich da, nicht erst nach einem Weiter."""
        sch, v = _d(_d(self._g).get('schalten')), _d(self._V.get(_d(self._g).get('vorlage')))
        e_ = sch.get('entity')
        if BETRIEBSART and sch.get('art') == 'betriebsart' and isinstance(e_, str) and _d(v.get('_ba_optionen')).get('entity') != e_:
            o_ = ba_optionen(self._lies(e_))
            if o_:
                v['_ba_optionen'] = {'entity': e_, 'optionen': o_}

    def _schritte(self):
        """die Schritte mit Feldern; beim Aendern ohne user (die Art des Geraets bleibt)."""
        L = [s for s in SCHRITTE if not (self._aendern and s == 'user') and self._felder(s)]
        return [x for s in L for x in ((s, 'programm') if s == 'schalten' and self._prog_seite() else (s,))]

    async def _schritt(self, sid, user_input, eingabe=None, befund=None):
        """eingabe: das Formular kommt mit neuen Feldern noch einmal; was schon eingetragen ist, bleibt stehen. befund: {id: Fehler}, der erst beim \u00dcbernehmen auffiel."""
        L = self._felder(sid)
        if sid == 'ziel' and self._aendern is None and 'ziel' not in (self._dran or ()) and regeln_koennen(_d(self._g).get('ziel')) and not _d(_d(self._g).get('ziel')).get('fertig_regeln'):   # FRIST_VOR_V1
            v_ = _d(_vs(self._g, self._V).get('ziel')).get('fertig_bis')
            L = [dict(f, vor=FRIST_VOR) if f['id'] == 'fertig_bis' and f.get('vor') == (v_.get('vorgabe') if isinstance(v_, dict) else v_) else f for f in L]
        heizt = sid == 'ziel' and _heizt_raum(self._g, _vs(self._g, self._V))
        self.titel = (H_FRAGE, H_UNTER if any(f['id'] == 'nach_raum' for f in L) else H_UNTER_IMMER) if heizt else None   # ELEKTROHEIZUNG_V1: die Seite heisst nach dem, was sie fragt
        self.regeln = sid == 'ziel' and regeln_koennen(_d(self._g).get('ziel'))
        self.still = [f['k'] for f in L if f['id'] == 'leistung' and _zahl(f.get('vor')) and nur_geplant(_vs(self._g, self._V))] if sid == 'schalten' else []   # STILL_V1
        fehler, was = {f['k']: befund[f['id']] for f in L if f['id'] in (befund or {})}, ''
        if user_input is not None:
            if sid == 'modus':   # GERAET_UEBERNEHMEN_V1: ein anderer Modus legt seine Werte auf Vorschlag und Block, danach kommen die Fragen dazu
                w = user_input.get(L[0]['k'])
                if w in [o[0] for o in L[0]['optionen']]:
                    if w != L[0]['vor']:
                        vid = self._g['vorlage']
                        self._je_modus = dict(self._je_modus or {}, **{L[0]['vor']: self._g})
                        self._V = modus_setzen(self._V0, vid, w)
                        self._g = modus_block(self._g, self._V0, vid, w, L[0]['vor'], self._je_modus.get(w))
                        self._dran, self._umgestellt = {'user'}, True
                    return await self._weiter(sid)
            if sid == 'schalten' and BETRIEBSART:   # BETRIEBSART_V1: eine neue Entity mit Betriebsarten -> ihre Liste merken und das Formular mit der Wahl neu
                fe = next((f for f in L if f['id'] == 'ba_entity'), None)
                e_ = user_input.get(fe['k']) if fe else None
                o_ = ba_optionen(self._lies(e_)) if isinstance(e_, str) and e_.split('.', 1)[0] in DOM_BETRIEBSART else None
                vid = self._g['vorlage']
                if o_ and _d(self._V[vid].get('_ba_optionen')) != {'entity': e_, 'optionen': o_}:
                    self._V[vid]['_ba_optionen'] = {'entity': e_, 'optionen': o_}
                    self._g = ba_umziehen(self._g, e_, o_)
                    alt_ = {f['k'] for f in L if f['id'].startswith(('ba_normal', 'ba_stufe_')) and user_input.get(f['k']) not in (*o_, BA_KEINE)}   # die Betriebsarten der vorigen Entity gibt es hier nicht
                    return await self._schritt(sid, None, {k: x for k, x in user_input.items() if k not in alt_})
            W, F = lesen(L, {f['id']: user_input.get(f['k']) for f in L}, self._lies)
            if sid == 'schalten' and W.get('ba_entity') and W['ba_entity'] != _d(self._g.get('schalten')).get('entity') and not ba_optionen(self._lies(W['ba_entity'])):
                F.setdefault('ba_entity', 'betriebsart')   # sonst staenden die Betriebsarten der vorigen Entity an einer, die keine hat
            for i_ in [i for i, w in W.items() if i.startswith(EIGENE_NIE) and _prog.eigene(self.hass, w)]:
                F[i_] = 'eigene_entity'
            if isinstance(W.get('budget_zaehler'), str):   # GESAMT_TAG_V1: mit einem Gesamtzaehler waere das Tagesbudget immer verbraucht
                from . import config_flow as _cf
                if _cf._gesamt_sicher({W['budget_zaehler']: _d(self._lies(W['budget_zaehler']))}, W['budget_zaehler']):
                    F['budget_zaehler'] = 'budget_gesamt'
            if sid == 'schalten' and W.get('ls_entity') and 'ls_entity' not in F and (W['ls_entity'] != _d(self._g.get('schalten')).get('entity') or 'ls_einheit' not in W):
                e_ = W['ls_entity']   # LEISTUNG_V1: nennt die Zahl keine Einheit, wird sie gefragt -- was schon eingetragen ist, bleibt
                ohne = e_ if _d(_d(self._lies(e_)).get('attributes')).get('unit_of_measurement') not in LS_EINHEITEN else None
                self._V[self._g['vorlage']]['_ls_ohne_einheit'] = ohne
                W.pop('ls_einheit', None)
                F.pop('ls_einheit', None)
                if ohne:
                    self._g = _kopie(self._g)
                    self._g['schalten'].update(entity=e_, einheit=None)
                    return await self._schritt(sid, None, {k: v for k, v in user_input.items() if k != LS_EINHEIT})
            if sid == 'schalten' and str(W.get('fs_knopf')).split('.', 1)[0] in ('select', 'sensor'):   # MARKEN_V1
                t_ = _prog.teile(self.hass, W['fs_knopf'])
                if not t_ or not (t_['option'] or t_['dienst_start']):
                    F.setdefault('fs_knopf', 'fernstart_start')
                elif not t_['fern']:
                    F.setdefault('fs_knopf', 'fernstart_frei')
                elif t_['dienst_start']:   # hier ist der Status selbst der Start: beide Felder meinen dieselbe Entity
                    W['fs_status'] = W['fs_knopf']
                    F.pop('fs_status', None)
            if sid == 'schalten' and W.get('fs_status') and (self._urs is None or W['fs_status'] != _d(_d(_d(self._urs[0]).get('schalten')).get('status')).get('entity')):
                W['_fs_zustaende'] = fs_zustaende(self._lies(W['fs_status']), _d(self._reg).get(W['fs_status']))   # FERNSTART_STATUS_V1
            vorher_vid = (self._g or {}).get('vorlage')
            if sid == 'user' and 'vorlage' not in F:   # ELEKTROHEIZUNG_V1: hinter dem einen Eintrag steht die Vorlage, die zu den drei Antworten passt
                self._elektro = (self._elektro or {}) if W.get('vorlage') != ELEKTRO else dict(self._elektro or {}, an=True)
                self._elektro = self._elektro if self._elektro.get('an') and W.get('vorlage') == ELEKTRO else None
                if self._elektro:
                    W['vorlage'] = ELEKTRO_VORLAGE.get((self._elektro.get('wie') or 'raum', self._elektro.get('womit') or 'schalter'), 'stromheizung_raum')
            e_ = W.get('anmelde_schalter')
            if RANG and isinstance(e_, str) and 'anmelde_schalter' not in F and e_ != _d(_d(self._g.get('ziel')).get('anmeldung_helfer')).get('entity'):   # GERAET_WAHL_V2
                from . import config_flow as _cf
                if e_ in entities(self._g.get('schalten')) or misst_leistung(e_, _cf.zustaende(self.hass), self._reg or {}):
                    F['anmelde_schalter'] = 'anmelde_steckdose'
            if sid == 'user' and self._an is not None:   # GERAET_AN_V1: Name und Messung stehen schon fest
                W['name'] = self._an['name']
            if sid == 'schalten' and not F and (self._aendern or self._an) and self._name is None:   # beim Aendern und Erweitern: nie der Sensor oder der Schalter eines anderen
                eigen = (self._aendern or self._an)['id']
                neu_ = {f['id']: W.get(f['id']) for f in L if W.get(f['id']) != f.get('vor') or self._aendern is None}
                dieselbe_messung(self._da, neu_, F, eigen)
                schon_geschaltet((self._da or []) + self._griffe, neu_, F, eigen)
            elif sid == 'schalten' and not F:   # GERAET_AN_V1: dieselbe Messung = dasselbe Geraet, auch wenn der Mensch es neu anlegen wollte
                x = dieselbe_messung(self._da, W, F)
                schon_geschaltet((self._da or []) + self._griffe, W, F)
                self._name = self._g.get('name') if self._name is None else self._name   # so hiess es vorher: waehlt er danach eine andere Messung, steht es wieder allein
                self._an = x
                self._g = dict(_kopie(self._g), name=x['name'] if x else self._name_da(W) if self._name == anzeige(_d(self._V.get(self._g['vorlage'])), self._g['vorlage']) else self._name)
            if sid == 'schalten' and 'messung' not in F and isinstance(W.get('messung'), str) and W['messung'] != next((f.get('vor') for f in L if f['id'] == 'messung' and self._aendern), None):
                was = await self._misst_das_haus(W['messung'])   # MESSUNG_HAUS_V1: einmal nachfragen, das zweite Weiter nimmt ihn
                if was and W['messung'] not in self._bestaetigt:
                    self._bestaetigt = set(self._bestaetigt) | {W['messung']}
                    F['messung'] = 'messung_haus'
            dosen_ = []
            for f in L:   # GEHAEUSE_V1: einmal nachfragen, das zweite Weiter nimmt ihn
                w_ = [x for x in (W.get(f['id']) if isinstance(W.get(f['id']), list) else [W.get(f['id'])]) if isinstance(x, str)] if f['art'] == 'entity' and (f['id'].startswith(('fuehler', 'wa_fuehler')) or f['id'] in ('quelle', 'ziel')) and f['id'] not in F else []
                neu_ = [x for x in w_ if x not in _l(f.get('vor')) + [f.get('vor')] and x not in self._bestaetigt]
                if neu_:
                    from . import config_flow as _cf
                    Z_ = _cf.zustaende(self.hass)
                    neu_ = [x for x in neu_ if dosenwaerme(x, Z_, self._registry())]
                if neu_:
                    self._bestaetigt = set(self._bestaetigt) | set(neu_)
                    dosen_ += [x for x in (_cf._wert_satz(Z_, e) for e in neu_) if x not in dosen_]
                    i_ = f['id']
                    F[i_] = 'fuehler_dose'
                    was = '\u201c und \u201e'.join(dosen_)
            if self._aendern:   # WERTE_BLEIBEN_V1
                g, F = nimm_aendern(sid, self._g, self._V, L, {f['id']: user_input.get(f['k']) for f in L}, W, F, self._lies, self._urs)
            else:
                g0 = self._g
                g, F = NIMM[sid](g0, self._V if sid != 'heizart' else self._V0, W, F)
                if sid == 'heizart' and not F:
                    self._elektro.update(wie=W.get('h_wie') or 'raum', womit=W['h_womit'], misst=W['h_misst'])
                if sid == 'schalten' and not F:   # STUFEN_V1 auch beim Anlegen: eine Stufe mehr oder weniger bekommt ihre Schwelle
                    _stufen_angleichen(g0, g, self._V)
            if not F:
                if sid in ('user', 'heizart') and g.get('vorlage') != vorher_vid:   # MODI: die Vorgabe der Vorlage gilt ab der Wahl
                    m, V_alt = modus_vorgabe(self._V0.get(g['vorlage'])), self._V
                    self._V = modus_setzen(self._V0, g['vorlage'], m) if m else _kopie(self._V0)
                    if m:
                        g = modus_block(g, self._V0, g['vorlage'], m)
                    if self._g is not None:   # ART_BLEIBT_V1
                        g = art_gewechselt(g, self._g, V_alt, self._V)
                    self._gezeigt, self._je_modus, self._dran = set(), {}, {'user'} if sid == 'heizart' else set()
                if sid == 'user' and self._an is None:
                    self._name = None   # NAME_FREI_V1: umbenannt gilt der neue Name
                if sid == 'user' and self._an is not None and self._an['w'] and not _d(g.get('leistung')).get('messung') and leistung_geht(_d(_d(self._lies(self._an['w'])).get('attributes')).get('unit_of_measurement')):
                    g['leistung'] = dict(_d(g.get('leistung')), messung=self._an['w'])
                if sid == 'schalten' and W.get('thermostat') and W['thermostat'] != _d(_d(self._g).get('schalten')).get('entity'):   # STROMHEIZUNG_FRAGEN_V1: was kuehlen kann, ist ein Klimageraet
                    modi_ = _l(_d(_d(self._lies(W['thermostat'])).get('attributes')).get('hvac_modes'))
                    if modi_:
                        _waerme(g, _vs(g, self._V))['cop'] = 3 if {'cool', 'heat_cool'} & set(map(str, modi_)) else 1
                    self._nochmal = {'ziel'}   # die Art der Heizung sieht der Mensch, auch wenn er die Seite schon hatte
                if sid == 'ww_speicher' and self._aendern and not _wasser_neu(self._g, self._V):   # wer hier erst zu planen anfaengt, bekommt auch die Fragen danach
                    self._nochmal = {'ww_zeiten', 'ww_legio'}
                self._g = g
                if sid == 'schalten' and _d(g.get('schalten')).get('art') == 'fernstart':   # PROGRAMM_FRAGE_V1
                    self._g = dict(g, schalten=_prog.ergaenzen(g['schalten'], self._fs()))
                return await self._weiter(sid)
            k = {f['id']: f['k'] for f in L}
            fehler = {k.get(i, 'base'): c for i, c in F.items()}
        L = self._mit_angebot(sid, L)
        self.grenzen = {f['k']: [f['lo'], f['hi']] for f in L if f.get('art') == 'zahl' and f.get('lo') is not None and f.get('hi') is not None}   # BLAETTERN_V1: die Seite nennt sie, wenn eine Zahl nicht passt
        return self.async_show_form(step_id=sid, data_schema=mit_eingabe(self._schema([dict(f, vor=eingabe[f['k']]) if eingabe and not user_input and f['art'] in ('wahl', 'bool') and eingabe.get(f['k']) is not None else f for f in L]), fehler or eingabe, user_input or eingabe), errors=fehler,
                                    description_placeholders=dict(self._platz(sid, L, user_input or eingabe), wer=schaltet_schon((self._da or []) + self._griffe, user_input, (self._aendern or self._an or {}).get('id')) or 'ein anderes Ger\u00e4t der App', misst=was or ''))

    async def _misst_das_haus(self, e):
        """MESSUNG_HAUS_V1 (24.12.2026): -> was dieser Sensor laut Einrichtung schon misst (Netz, Hausakku, Photovoltaik ...), sonst ''. Damit gemessen liefe das Geraet scheinbar immer oder nie.
        Ein Geraet, das die App schon kennt, meldet dieselbe_messung."""
        if any(e == x['w'] for x in self._da or ()):
            return ''
        from . import einrichten as _er   # erst hier: einrichten bindet diesen Assistenten ein
        try:
            return next((str(h['name']) for h in await _er._haus(self.hass) for w in h['werte'] if e in w['ids']), '')   # noqa: SLF001 -- dieselbe Liste wie "Dein Haus"
        except Exception:   # noqa: BLE001 -- ohne Auskunft wird nicht gefragt
            _er.LOGGER.exception('Geraet: die Sensoren des Hauses sind nicht lesbar')
            return ''

    def _name_da(self, W):
        """NAME_DA_V1: ohne eigenen Namen heisst das Geraet wie in Home Assistant: der Schalter, sonst das Geraet hinter dem Knopf oder der Messung."""
        for i in ('kontakt_0', 'thermostat', 'fs_knopf', 'ls_entity', 'ba_entity', 'messung'):
            e = W.get(i)
            if isinstance(e, str):
                n = _d(_d(self._lies(e)).get('attributes')).get('friendly_name') if i in ('kontakt_0', 'thermostat') else _d((self._reg or {}).get(e)).get('gname')
                if isinstance(n, str) and n.strip():
                    return n.strip()[:NAME_MAX]
        return self._name

    def _registry(self):
        from . import config_flow as _cf   # erst hier: config_flow bindet diesen Assistenten ein
        if self._reg is None:
            ER, DR = _cf.registry(self.hass)
            G, tk_ = {d['id']: d for d in DR}, _prog.kennungen(self.hass)
            self._reg = {}
            for e in ER:
                d = G.get(e['device_id']) or {}
                self._reg[e['entity_id']] = {'platt': e.get('platform'), 'eigen': _prog.eigene(self.hass, e['entity_id']), 'tk': tk_.get(e['entity_id']), 'geraet': e['device_id'], 'gname': d.get('name_by_user') or d.get('name'), 'marke': d.get('manufacturer'), 'kat': e['entity_category']}
        return self._reg

    def _mit_angebot(self, sid, L):
        """GERAET_WAHL_V1: an jedes Feld mit einer Entity (ausser den Reglern neben einer Zahl und den freien Gruenden) die Auswahl mit Wert jetzt; beim ersten Zeigen
        des Schritts vorbelegt, was allein in Frage kommt."""
        F = [f for f in L if f['art'] == 'entity' and f.get('dom') and not f['id'].endswith('_e')]
        if not RANG or not F or self._g is None:
            return L
        from . import config_flow as _cf   # erst hier: config_flow bindet diesen Assistenten ein
        Z = _cf.zustaende(self.hass)
        self._registry()
        R = self._reg
        neu_da = {f['id'] for f in F} - set(self._gezeigt or ())
        self._gezeigt = set(self._gezeigt or ()) | {f['id'] for f in F}
        if self._urs is not None:   # beim Aendern nur, was erst mit einer anderen Schaltart dazukam
            neu_da -= {f['id'] for f in FELDER[sid](*self._urs)}
        vs = _vs(self._g, self._V)
        nah = {_d(R.get(e)).get('geraet') for e in entities(self._g) + [_d(self._an).get('w')]} - {None}
        paar = popup_paar(Z, R, self._g.get('name')) if {'anmelde_schalter', 'fertig_feld'} <= {f['id'] for f in F if f.get('vor') in (None, '')} else {}
        if KURZ and sid == 'ziel' and not paar and not _popup_da(_d(self._g.get('ziel'))):   # sonst bei den Feineinstellungen
            weg = {f['id'] for f in _felder_popup(_d(self._g.get('ziel')))}
            L, F = [f for f in L if f['id'] not in weg], [f for f in F if f['id'] not in weg]
            self._gezeigt -= weg
        aus = {}
        for f in sorted(F, key=lambda f: f['id'] != 'messung'):   # die Messung zuerst: der Schalter haengt meist am selben Geraet
            A, sicher = angebot(f, Z, R, self._g.get('name'), nah, vs)
            sicher = paar.get(f['id'], sicher)
            v = f.get('vor')
            if f['id'] in neu_da and v in (None, '', []) and sicher:
                v = sicher
                nah |= {_d(R.get(sicher)).get('geraet')} - {None}
            hat = [x for x in (v if isinstance(v, list) else [v]) if isinstance(x, str) and x]
            lab = lambda e: _cf._wahl_label(Z, e) + (' \u00b7 ' + str(R[e]['marke']) if _d(R.get(e)).get('marke') else '')
            wer = {e: schaltet_schon((self._da or []) + self._griffe, {'x': e}, (self._aendern or self._an or {}).get('id')) for e in A} if f['id'].startswith('kontakt_') else {}   # was schon etwas anderes schaltet, steht hinten und sagt es
            A = sorted((x for x in A if x not in hat), key=lambda e: bool(wer.get(e)))
            aus[f['id']] = dict(f, vor=v, angebot=[(e, lab(e) + (' \u00b7 schaltet schon \u201e%s\u201c' % _satz.name_klar(wer[e]) if wer.get(e) else '')) for e in hat + A])
        return [aus.get(f['id'], f) for f in L]

    async def _weiter(self, sid):
        """die naechste Seite. GERAET_KURZ_V1: neu ist nur, was noch nicht dran war; die Feineinstellungen und beim Aendern alles nur, wenn dort etwas fehlt."""
        self._dran = (self._dran or set()) | {sid}
        if sid == 'schalten' and self._prog_seite() and ('programm' not in self._dran or _prog.moeglich(self._fs()) and not _d(self._g['schalten']).get('programm')):   # PROGRAMM_FRAGE_V1
            return await self.async_step_programm()
        if sid == 'user' and self._aendern and (_prog.fehlt(_d(self._g).get('schalten'), self._fs()) or not _prog.moeglich(self._fs()) and self._prog_seite() and 'smart_ein' not in _d(_d(self._g).get('schalten'))):   # PROGRAMM_NACH_V1: vor der Programmfrage eingerichtet -- beim Aendern kommt sie von selbst
            return await self.async_step_programm()
        sid = 'schalten' if sid == 'programm' else sid
        for s in SCHRITTE if KURZ else SCHRITTE[SCHRITTE.index(sid) + 1:]:
            if s == sid or self._aendern and s == 'user' or not self._felder(s):
                continue
            if KURZ and s in self._dran and s in ('user', 'heizart', 'modus', 'schalten'):   # haengen von keiner spaeteren Seite ab
                continue
            if KURZ and s not in self._nochmal and (s in FEIN or s in self._dran or self._aendern and not self._umgestellt):
                g, F = self._still(s)
                if not F:
                    self._g = g
                    continue
            self._nochmal = set(self._nochmal) - {s}
            return await getattr(self, 'async_step_' + s)()
        return await self.async_step_satz()

    def _still(self, sid):
        """GERAET_KURZ_V1: die Seite mit ihren Vorgaben angenommen, ohne sie zu zeigen -> (Block, Befunde). Vorschlaege aus Home Assistant uebernimmt das nie: die sieht der
        Mensch erst auf der Seite."""
        L = self._felder(sid)
        E = {f['id']: f.get('vor') for f in L}
        W, F = lesen(L, E, self._lies)
        if self._aendern:   # WERTE_BLEIBEN_V1: die Seite prueft nur -- eine Umstellung (BEZUG_V1) kommt erst, wenn der Mensch sie sieht und bestaetigt
            return self._g, nimm_aendern(sid, self._g, self._V, L, E, W, F, self._lies, self._urs)[1]
        return NIMM[sid](self._g, self._V, W, F)

    def _frage(self, s):
        return H_FRAGE if s == 'ziel' and _heizt_raum(self._g, _vs(self._g, self._V)) else FRAGE[s]

    def _ww_wie(self):
        if _satz.ruhe_aus(self._g):   # RUHE_AUSFALL_V1
            s_ = self._g['schalten']
            return WA_WIE_RUHE % (s_['normal'], _d((_l(s_.get('stufen')) or [None])[0]).get('wert') or 'Laden')
        return WA_WIE[wasser_vorlage(self._g.get('vorlage')) or 'heben']

    def _platz(self, sid, L, eingabe):
        """die Platzhalter im Text ueber den Feldern."""
        if sid == 'ww_speicher':
            return {'wie': self._ww_wie()}
        if sid not in ('schalten', 'ziel'):
            return {}
        from . import config_flow as _cf
        Z = _cf.zustaende(self.hass)
        E = [e for f in L if f['art'] == 'entity' for v in [_d(eingabe).get(f['k']) if eingabe else f.get('vor')] for e in (v if isinstance(v, list) else [v]) if isinstance(e, str) and e]
        da = GEWAEHLT % ' und '.join('\u201e%s\u201c' % _cf._wert_satz(Z, e) for e in dict.fromkeys(E)) if E else ''
        if sid == 'ziel':
            return {'wahl': da and '\n\n' + da}
        ba = _d(_d(_vs(self._g, self._V)).get('schalten')).get('art') == 'betriebsart' and not _d(self._g.get('schalten')).get('entity')
        return {'wie': modus_wie(self._g, self._V), 'wahl': (da or WAHL_LEER) + (BA_HINWEIS if ba else '')}

    @staticmethod
    def _schema(L):
        S = {}
        for f in L:
            if f['art'] == 'entity' and f.get('angebot') is not None:   # GERAET_WAHL_V1
                sel = selector.SelectSelector(selector.SelectSelectorConfig(options=[selector.SelectOptionDict(value=w, label=t) for w, t in f['angebot']],
                                                                            multiple=bool(f.get('viele')), custom_value=True, mode=selector.SelectSelectorMode.DROPDOWN))
            elif f['art'] == 'entity':
                cfg = {'multiple': bool(f.get('viele'))}
                if f.get('dom'):
                    cfg['filter'] = {'domain': list(f['dom'])}   # nur die Auswahl; geprueft wird in lesen() mit Klartext-Fehler
                sel = selector.EntitySelector(selector.EntitySelectorConfig(**cfg))
            elif f['art'] == 'zahl':
                kf = {'mode': selector.NumberSelectorMode.BOX, 'step': 1 if f.get('ganz') else 'any'}
                if f.get('einheit'):
                    kf['unit_of_measurement'] = f['einheit']
                sel = selector.NumberSelector(selector.NumberSelectorConfig(**kf))   # ohne min/max: ausserhalb lehnt lesen() mit Klartext ab
            elif f['art'] == 'wahl':
                sel = selector.SelectSelector(selector.SelectSelectorConfig(options=[selector.SelectOptionDict(value=w, label=t) for w, t in f['optionen']],
                                                                            mode=selector.SelectSelectorMode.LIST))
            elif f['art'] == 'bool':
                sel = selector.BooleanSelector()
            else:
                sel = selector.TextSelector()
            v = f.get('vor')
            if f['art'] in ('wahl', 'bool') and v is not None:
                key = vol.Optional(f['k'], default=v)
            elif v not in (None, '', []):
                key = vol.Optional(f['k'], description={'suggested_value': v})   # vorgeschlagen, nicht default: ein geleertes Feld bleibt leer
            else:
                key = vol.Optional(f['k'])
            S[key] = sel
        return vol.Schema(S)

    def _werte(self):
        W = {}
        for e in entities(self._g):
            s = self._lies(e)
            if s is not None:
                W[e] = s
        return W

    def _eintrag_id(self):
        """der Eintrag, an dem der Flow haengt (Subentry: _get_entry, Optionen: config_entry)."""
        try:
            return self._get_entry().entry_id
        except Exception:   # noqa: BLE001
            ce = getattr(self, 'config_entry', None)
            return getattr(ce, 'entry_id', None)

    async def _darf_uebernehmen(self):
        """UEBERNEHMEN nur mit Motor am Eintrag und nur fuer einen Admin (die Flow-Schnittstelle verlangt Admin schon; ohne Nutzer im Kontext
        rief Home Assistant selbst)."""
        if not UEBERNEHMEN:
            return False
        k = (self.hass.data.get(DOMAIN) or {}).get(self._eintrag_id())
        if k is None or not getattr(k, 'adresse', None):
            return False
        uid = (self.context or {}).get('user_id')
        if uid is None:
            return True
        return _ist_admin_sync(await self.hass.auth.async_get_user(uid))

    async def async_step_satz(self, user_input=None, nein=None):
        """Die Regel als EIN SATZ (geraet_satz.satz mit den Werten aus hass.states) -- Uebernehmen (Admin, POST standort), Entwurf speichern oder zurueck."""
        g = fassung_bilden(self._g)
        self.kurz = kurz(g, self._lies, _prog.smart(self.hass, g.get('schalten')))
        lies = lies_angabe(g, self._lies, _d(await standort_holen(self.hass)).get('kennwerte')) if 'puffer_ziel_temp' in _d(_d(g.get('ziel')).get('w')) else self._lies   # SATZ_ANGABE_V1
        satz, womit = regel_text(g, lies) or _satz.satz(g, self._werte()), _prog.satz(_d(g.get('schalten')))
        FU_ = fuehler_in(g)
        if FU_:   # GEHAEUSE_V1: ein falscher Fuehler faellt hier zum letzten Mal auf
            from . import config_flow as _cf
            Z_ = _cf.zustaende(self.hass)
            womit = '\n\n'.join(filter(None, (womit, FUEHLER_SATZ % ' und '.join('\u201e%s\u201c' % _cf._wert_satz(Z_, e) for e in FU_))))
        ueb = await self._darf_uebernehmen()
        nie = _d(g.get('schalten')).get('art') == 'empfehlung'
        ww_ = ladepumpe_plan(g, await standort_holen(self.hass), self._V0) if ueb and g.get('vorlage') in _satz.OHNE_PLANSIGNAL else None   # LADEPUMPE_V1: wird mit uebernommen, also vorher gesagt
        wege = ([(UEBERNEHMEN_WEG, UEBERNEHMEN_TEXT_NIE if nie else UEBERNEHMEN_TEXT)] if ueb else []) + ([] if self._aendern or ueb else [(SPEICHERN, SPEICHERN_TEXT)]) \
            + [(ZURUECK + s, WA_VORAUS if s == 'ww_speicher' and not _wasser_neu(g, self._V) else ZURUECK_TEXT + (START_WEG if s == 'schutz' and start_zeiten_koennen(g.get('ziel')) else self._frage(s))) for s in self._schritte()]
        if user_input is not None:
            w = user_input.get(WIE_WEITER)
            if isinstance(w, str) and w.startswith(ZURUECK) and w[len(ZURUECK):] in self._schritte():
                return await getattr(self, 'async_step_' + w[len(ZURUECK):])()
            if w == UEBERNEHMEN_WEG and ueb:
                return await self._uebernehmen(g)
            if w == SPEICHERN and not self._aendern:
                gid = geraet_id(g.get('name'), self._belegt)
                um = time.strftime('%Y-%m-%d %H:%M:%S')
                try:
                    name, _p = await self.hass.async_add_executor_job(entwurf_schreiben, self.hass.config.path(), gid, lambda n: entwurf_inhalt(n, g, satz, um, modus_ist(g, self._V) if modi(self._V0.get(g.get('vorlage'))) else None))
                except Exception as x:   # noqa: BLE001
                    return self.async_abort(reason='schreibfehler', description_placeholders={'fehler': grund(x)})
                return self.async_abort(reason='geraet_entwurf', description_placeholders={
                    'name': str(g.get('name') or ''), 'datei': '%s/%s/%s.json' % ('energiesteuerung', GERAETE_ORDNER, name)})
        vor = UEBERNEHMEN_WEG if ueb else SPEICHERN if not self._aendern else wege[0][0]
        S = vol.Schema({vol.Required(WIE_WEITER, default=vor): selector.SelectSelector(selector.SelectSelectorConfig(
            options=[selector.SelectOptionDict(value=w, label=t) for w, t in wege], mode=selector.SelectSelectorMode.LIST))})
        hinweis = ('**Noch nicht \u00fcbernommen:** %s\n\n' % nein if nein else '') + ((HINWEIS_IM_BETRIEB if self._aendern.get('scharf') else HINWEIS_AENDERN) if self._aendern else ((HINWEIS_EMPFEHLUNG if nie else HINWEIS_UEBERNEHMEN) + ((HINWEIS_AN_NIE if nie else HINWEIS_AN) % self._an['name'] if self._an else '') if ueb else HINWEIS_ENTWURF))
        return self.async_show_form(step_id='satz', data_schema=S, description_placeholders={'satz': satz + (LADEPUMPE_PLAN % ww_ if ww_ is not None else ''), 'name': str(g.get('name') or ''), 'hinweis': (womit + '\n\n' if womit else '') + hinweis})

    async def _uebernehmen(self, g):
        """POST /api/v1/standort geraet_uebernehmen -- neue id aus dem Namen (nie eine des Standorts, des Overlays, des Zustands), beim Aendern die eigene."""
        an = False
        if self._aendern:
            gid, an = self._aendern['id'], self._aendern.get('an') is True
        elif self._an is not None:   # GERAET_AN_V1
            gid, an = self._an['id'], True
        else:
            st = await standort_holen(self.hass)
            if not st.get('ok'):
                return await self.async_step_satz(None, grund_klar(st.get('grund')))
            k = (self.hass.data.get(DOMAIN) or {}).get(self._eintrag_id())
            if VORHANDEN:   # DOPPEL_V1: war die App beim Oeffnen nicht erreichbar oder kam das Geraet inzwischen dazu, faellt es spaetestens hier auf
                self._da, F = vorhandene(st, getattr(k, 'data', None)), {}
                x = dieselbe_messung(self._da, {'messung': _d(g.get('leistung')).get('messung')}, F)
                if F:
                    return await self._schritt('schalten', None, befund=F)
                if x is not None:
                    self._name, self._an, self._g = self._g.get('name'), x, dict(_kopie(self._g), name=x['name'])
                    return await self.async_step_satz()
            gid = geraet_id(g.get('name'), set(self._belegt) | belegt_aus(st, getattr(k, 'data', None)))
        if self._aendern and block_md5(fassung_bilden(g)) == block_md5(self._vorher):   # NICHTS_NEU_V1 (22.12.2026): ohne Aenderung kein Auftrag an die App
            return self.async_abort(reason='geraet_gleich', description_placeholders={'name': _satz.name_klar(g.get('name') or '')})
        uid, gilt = (self.context or {}).get('user_id'), ''
        try:
            ww_ = ladepumpe_plan(g, await standort_holen(self.hass), self._V0) if g.get('vorlage') in _satz.OHNE_PLANSIGNAL else None
            if ww_ is not None:   # LADEPUMPE_V1: zuerst der Plan; lehnt die App das ab, bleibt auch die Pumpe, wie sie war. Lehnt sie danach die Pumpe ab, gilt die Temperatur schon: dann sagt es der Grund
                res = await motor_befehl(self.hass, PFAD_STANDORT, {'aktion': 'kennwerte', 'kennwerte': {'warmwasser': {'soll_c': ww_}}, 'von': await nutzer_name(self.hass, uid)})
                if res.get('ok') is False:
                    return await self.async_step_satz(None, grund_klar(res.get('grund')))
                gilt = LADEPUMPE_GILT % ww_
            res = await motor_befehl(self.hass, PFAD_STANDORT, uebernehmen_body(gid, g, await nutzer_name(self.hass, uid), an, self._vorher))
        except HomeAssistantError as x:   # was eingetragen ist, bleibt; der Grund steht ueber dem Satz
            return await self.async_step_satz(None, grund_klar(x).rstrip('.' if gilt else '') + gilt)
        if res.get('ok') is False:
            if self._aendern and 'ist scharf' in str(res.get('grund')):   # UMSTELLEN_V1: ein anderer Schaltweg gilt nie im laufenden Betrieb
                self._umst = {'gid': gid, 'g': g, 'an': an, 'task': None, 'aus': None}
                return await self.async_step_umstellen()
            return await self.async_step_satz(None, grund_klar(res.get('grund')).rstrip('.' if gilt else '') + gilt)
        return self.async_abort(reason='geraet_empfehlung' if _d(g.get('schalten')).get('art') == 'empfehlung' else 'geraet_geaendert' if res.get('im_betrieb') is True else 'geraet_test_gilt' if res.get('test_gilt') is True else 'geraet_uebernommen', description_placeholders={'name': _satz.name_klar(g.get('name') or '')})

    async def async_step_umstellen(self, user_input=None):
        """UMSTELLEN_V1 (27.12.2026): das Geraet ist eingeschaltet und soll ueber etwas anderes schalten. Einmal fragen, dann ausschalten, den Rueckzug abwarten und uebernehmen."""
        if self._umst is None:
            return await self.async_step_satz()
        if user_input is not None:
            return await self.async_step_umstellen_lauf() if user_input.get(UMSTELLEN_JA) is True else await self.async_step_satz()
        return self.async_show_form(step_id='umstellen', data_schema=vol.Schema({vol.Required(UMSTELLEN_JA, default=False): selector.BooleanSelector()}), description_placeholders={'name': _satz.name_klar(self._umst['g'].get('name') or '')})

    async def _umstellen(self, t):
        """-> traegt t['aus'] ein: {'ok': True, ...} oder {'grund': Text}. Wirft nie. Was dafuer ausgeht, merkt sich vorher uebernommen.py: Faellt etwas aus (Seite zu, App oder Home Assistant
        startet neu), schaltet es takt() mit den Werten, die dann gelten, von selbst wieder ein -- oder sagt, dass ein neuer Schalter zuerst seinen Schalt-Test braucht."""
        from . import uebernommen as _ue   # erst hier: uebernommen bindet gesicht ein
        sw, an = 'ding_' + t['gid'], t.get('scharf', True)
        try:
            von, jetzt = await nutzer_name(self.hass, (self.context or {}).get('user_id')), await _ue.ist_an(self.hass, sw)
            an = an if jetzt is None else jetzt   # seit die Seite offen ist, kann sie jemand anderswo geschaltet haben: was aus war, bleibt aus
            if an:
                await _ue.anhalten(self.hass, {sw: _satz.name_klar(t.get('name') or t['g'].get('name') or '')}, UMSTELLEN_S + _ue.WARTET_S, einzeln=True)
                res = await schutz_befehl(self.hass, PFAD_SCHARF, {'stellweg': sw, 'scharf': False, 'von': str(von or 'Assistent')[:VON_MAX]})
                if res.get('ok') is False:   # sie laeuft weiter
                    await _ue.vergessen(self.hass, [sw])
                    t['aus'], an = {'grund': grund_klar(res.get('grund'))}, False
                    return
            t['aus'] = await self._geraet_senden(t['gid'], t['g'], von, t['an'], self._vorher, UMSTELLEN_S)
            for gid, g in (t.get('weitere') or ()) if t['aus'].get('ok') is True else ():   # AUFTEILEN_V1: der erste gilt schon und hat den anderen Schalter freigegeben
                a = await self._geraet_senden(gid, g, von)
                if a.get('ok') is not True:   # bis der Mensch ihn hinzufuegt, schaltet ihn niemand
                    t['aus'].setdefault('offen', []).append((g['name'], a['grund']))
        except HomeAssistantError as x:
            t['aus'] = t['aus'] or {'grund': grund_klar(x)}
        except Exception as x:   # noqa: BLE001 -- ohne Ergebnis hinge die Seite
            LOGGER.exception('Umstellen: %s', sw)
            t['aus'] = t['aus'] or {'grund': grund_klar('%s: %s' % (type(x).__name__, x))}
        finally:
            if an:
                await self._umst_wieder_an(t, sw, _ue)
            await self._umst_nachricht(t)

    async def _geraet_senden(self, gid, g, von, an=False, vorher=None, warten_s=0):
        """ein Geraet uebernehmen; solange die App den alten Schaltweg noch zuruecknimmt, noch einmal -> Antwort mit ok True oder {'grund': Text}. Blieb die Antwort aus, zaehlt, was jetzt dort steht."""
        bis, ohne = self.hass.loop.time() + warten_s, 0
        while True:
            try:
                res = await motor_befehl(self.hass, PFAD_STANDORT, uebernehmen_body(gid, g, von, an, vorher))
                if res.get('ok') is not False:
                    return dict(res, ok=True)
                nein, stumm = str(res.get('grund')), False
            except HomeAssistantError as x:
                nein, stumm = str(x), getattr(x, 'ohne_antwort', False) is True
                ohne += stumm
            if ohne and await self._steht_dort(gid, g):   # auch wenn erst der naechste Versuch "inzwischen geaendert" sagt: geaendert haben wir es
                return {'ok': True}
            warten = 'R\u00fcckzug' in nein or 'ist scharf' in nein
            if not (warten and self.hass.loop.time() < bis or stumm and ohne < 3):
                return {'grund': grund_klar(nein)}
            await asyncio.sleep(UMSTELLEN_TAKT_S)

    async def _steht_dort(self, gid, g):
        """steht genau dieser Block schon im Standort der App?"""
        st = await standort_holen(self.hass)
        ist = next((_d(x).get('geraet') for x in _l(_d(st.get('overlay')).get('dinge_dazu')) if _d(x).get('id') == gid), None)
        return ist is not None and block_md5(ist) == block_md5(fassung_bilden(g))

    async def _umst_wieder_an(self, t, sw, ue):
        """die Aenderung ist durch oder gescheitert: jetzt darf wieder an, was dafuer ausging. Der Grund nennt, was wirklich gilt."""
        try:
            an = await ue.weiter_einzeln(self.hass, sw)
            p = _d((await ue.lesen(self.hass)).get('pause')).get(sw)
            an = True if _satz.name_klar(t.get('name') or t['g'].get('name') or '') in an else False if p is not None else await ue.ist_an(self.hass, sw)   # nicht mehr gemerkt: sie ist wieder an, oder ein Mensch hat inzwischen selbst geschaltet
        except Exception:   # noqa: BLE001 -- es bleibt gemerkt
            LOGGER.exception('Umstellen: %s', sw)
            an, p = None, None
        if _d(t['aus']).get('ok') is not True:
            t['aus'] = {'grund': str(_d(t['aus']).get('grund') or 'Das hat nicht geklappt').rstrip('.') + '. ' + (
                'Die Automatik l\u00e4uft mit den alten Werten weiter.' if an else 'Ob die Automatik l\u00e4uft, steht in der \u00dcbersicht.' if p is None and an is None
                else 'Die Automatik ist aus. Schalte sie ein, wenn sie wieder laufen soll.' if p is None or not ue.WIEDER_AN else 'Die Automatik ist noch aus: %s.' % p['grund'].rstrip('.') if p.get('grund')
                else 'Die Automatik ist noch aus und geht von selbst wieder an, sobald die App bereit ist.')}

    async def _umst_nachricht(self, t):
        """was nicht geklappt hat, steht auch in den Benachrichtigungen von Home Assistant: vielleicht ist die Seite laengst zu. Zeigt sie es doch, verschwindet die Nachricht wieder (umstellen_fertig)."""
        a, name = _d(t['aus']), _satz.name_klar(t.get('name') or t['g'].get('name') or '')
        text = str(a.get('grund') or '') if a.get('ok') is not True else ' '.join('\u201e%s\u201c fehlt noch: %s F\u00fcge ihn \u00fcber \u201eGer\u00e4t hinzuf\u00fcgen\u201c \u2192 \u201eElektroheizung\u201c hinzu.' % (n, x.rstrip('.') + '.') for n, x in _l(a.get('offen')))
        if not text:   # eine von vorhin gilt nicht mehr
            await self._umst_notiz(t, 'dismiss')
        else:
            await self._umst_notiz(t, 'create', title='\u201e%s\u201c wurde nicht ganz ge\u00e4ndert' % name, message=text)

    async def _umst_notiz(self, t, dienst, **daten):
        try:
            await self.hass.services.async_call('persistent_notification', dienst, dict(daten, notification_id=UMST_NOTIZ % t['gid']), blocking=True)
        except Exception:   # noqa: BLE001 -- die Nachricht haelt nichts auf
            LOGGER.exception('Umstellen: Nachricht')

    async def _umst_warten(self, t):
        """UMSTELLEN_V1: nur dieses Warten endet, wenn jemand die Seite schliesst; die Arbeit laeuft zu Ende."""
        await asyncio.shield(t['arbeit'])

    async def async_step_teilen(self, user_input=None, nein=None):
        """AUFTEILEN_V1 (27.12.2026): aus einem Geraet mit zwei Heizkoerpern zwei einzelne. self._teil: {'x': Eintrag, 'B': [Block]}, gesetzt vom Menue des Geraets."""
        B, F = self._teil['B'], {}
        k, kw = [TEIL_NAME % (i + 1) for i in range(len(B))], [TEIL_WATT % (i + 1) for i in range(len(B))]
        if user_input is not None:
            N = [_name_glatt(user_input.get(x)) for x in k]
            F = {x: 'pflicht' for x, n in zip(k, N) if not n} or {x: 'name_doppelt' for i, (x, n) in enumerate(zip(k, N)) if n.lower() in [y.lower() for y in N[:i]]}
            WA = [_zahl(user_input.get(x)) for x in kw]
            F.update({x: 'pflicht' if user_input.get(x) in (None, '') else 'zahl' for x, w in zip(kw, WA) if w is None or not 1 <= w <= 20000})
            if not F:
                st = await standort_holen(self.hass)
                if not st.get('ok'):
                    nein = grund_klar(st.get('grund'))
                else:
                    kern, x, W = (self.hass.data.get(DOMAIN) or {}).get(self._eintrag_id()), self._teil['x'], []
                    B = [dict(b, name=n) for b, n in zip(teilen(x['block'], self._V0, self._teil['Z'], self._teil['R'], [_ganz(w) for w in WA]), N)]
                    belegt = set(self._belegt) | belegt_aus(st, getattr(kern, 'data', None)) | {x['id']}
                    for b in B[1:]:
                        W.append((geraet_id(b['name'], belegt), b))
                        belegt.add(W[-1][0])
                    self._vorher, self._teil['B'] = x['block'], B
                    self._umst = {'gid': x['id'], 'g': B[0], 'an': x.get('an') is True, 'task': None, 'aus': None, 'scharf': x.get('scharf') is True, 'weitere': W, 'name': x['name']}
                    return await self.async_step_umstellen_lauf()
        S, self._an_pflicht = {}, set(k) | set(kw)   # FELD_LEER_V1: Name und Leistung braucht jeder Heizkoerper, die Seite sagt es am Feld
        for x, y, b in zip(k, kw, B):
            S[vol.Required(x, default=b['name'])] = selector.TextSelector()
            S[vol.Optional(y, description={'suggested_value': b['leistung']['w']} if b['leistung']['w'] else None)] = selector.NumberSelector(selector.NumberSelectorConfig(mode=selector.NumberSelectorMode.BOX, step=1, unit_of_measurement='W'))
        S = vol.Schema(S)
        return self.async_show_form(step_id='teilen', data_schema=mit_eingabe(S, F, user_input), errors=F, description_placeholders={
            'name': _satz.name_klar(self._teil['x']['name']), 'hinweis': '**Das hat nicht geklappt:** %s\n\n' % nein if nein else '', 'teile': '\n'.join('%d. %s' % (i + 1, teil_satz(b, self._lies)) for i, b in enumerate(B))})

    async def async_step_umstellen_lauf(self, user_input=None):
        t = self._umst
        if t is None:
            return await self.async_step_satz()
        if t['task'] is None:
            t['arbeit'] = self.hass.async_create_task(self._umstellen(t), 'energiesteuerung umstellen')
            t['task'] = self.hass.async_create_task(self._umst_warten(t), 'energiesteuerung umstellen warten')
        if t['task'].done():
            return self.async_show_progress_done(next_step_id='umstellen_fertig')
        return self.async_show_progress(step_id='umstellen_lauf', progress_action='umstellen', progress_task=t['task'], description_placeholders={'name': _satz.name_klar(t.get('name') or t['g'].get('name') or '')})

    async def async_step_umstellen_fertig(self, user_input=None):
        t, self._umst = self._umst, None
        a = _d(_d(t).get('aus'))
        if a and (a.get('ok') is not True or a.get('offen')):
            await self._umst_notiz(t, 'dismiss')   # die Seite sagt es selbst
        geteilt = 'weitere' in _d(t)
        if a.get('ok') is not True:
            return await (self.async_step_teilen if geteilt else self.async_step_satz)(None, a.get('grund') or 'Das hat nicht geklappt. Bitte noch einmal versuchen.')
        if geteilt:
            offen = _l(a.get('offen'))
            return self.async_abort(reason='geraet_teil_fehlt' if offen else 'geraet_geteilt', description_placeholders={
                'name': str(t['g']['name']), 'namen': ' und '.join('\u201e%s\u201c' % n for n in [t['g']['name']] + [g['name'] for _i, g in t['weitere']]),
                'fehlt': ' und '.join('\u201e%s\u201c' % n for n, _g in offen), 'grund': ' '.join(dict.fromkeys(x for _n, x in offen))})
        return self.async_abort(reason='geraet_test_gilt' if a.get('test_gilt') is True else 'geraet_uebernommen', description_placeholders={'name': _satz.name_klar(t['g'].get('name') or '')})


class GeraetFlow(AssistentMixin, ConfigSubentryFlow):
    """GERAET_ASSISTENT_V1: Geraet hinzufuegen -- fuenf Fragen, der Satz, ein Entwurf (wie 1.14.0) oder Uebernehmen (GERAET_UEBERNEHMEN_V1).
    Kein Subentry, kein Eintrag, nichts scharf."""

    def __init__(self) -> None:
        self._V = None
        self._V0 = None
        self._belegt = set()
        self._g = None
        self._aendern = None
