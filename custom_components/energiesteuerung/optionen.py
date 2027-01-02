# -*- coding: ascii -*-
"""optionen.py -- OPTIONEN_V10 HAUSBILD_V1 (22.12.2026): Teile und Angaben nach den Fragen zum Haus; Gezeigtes (Art gezeigt) schaltet keine Einstellungen
frei; eine Angabe, die in diesem Haus kaum stimmt, fragt einmal nach.
optionen.py -- OPTIONEN_V9 RAHMEN_GERAET_V1 (21.12.2026, Paket 37, manifest 1.35.1; Schalter RAHMEN_GERAET, Rueckweg sed auf False -- dann wie V8):
Konfigurieren -> Geraete fuehrt den Rahmen fuer evcc, wenn der Motor ihn mit Steller eigen meldet (Feld evcc_rahmen ohne verwaist und
schutz.stellwege.evcc_rahmen) als "Autoladen abstimmen"; Handlung: Stellweg-Test (POST /api/v1/stellweg_test, der Motor prueft Steller und scharf selbst);
RAHMEN_AN_AUS_V1 (23.12.2026): solange er laeuft Ausschalten, und nach einem Aus von Hand (auch dem fuers Uebernehmen) wieder Einschalten.
optionen.py -- OPTIONEN_V8 (19.12.2026, Paket 20c, manifest 1.22.0): ZUGANG_APP_V1 (Schritt zugaenge), MELDER_ZIELE (Schritt meldungen), NUR_MIT_V1
(Einstellungen und Ziele nur, wo sie wirken), NACH_PREIS_V1; Rueckwege je Schalter unten.
optionen.py -- OPTIONEN_V7 ERNEUERN_APP_V1 (19.12.2026, Paket 20b, manifest 1.21.0; Schalter ERNEUERN, Rueckweg sed auf False -- dann wie V6):
  ERNEUERN_APP_V1 der Schalt-Test geht auch an einem eingeschalteten Geraet (POST /api/v1/stellweg_test mit erneuern: der Treiber der App
                pausiert waehrend des Tests ueber test.json; der Motor erneuert ihn ab Tag 21 auch selbst). Vorher nur, solange es aus war.
optionen.py -- OPTIONEN_V6 UEBERNAHME_APP_V1 (19.12.2026, Paket 20a, manifest 1.20.0; Schalter UEBERNAHME, Rueckweg sed auf False -- dann wie V5):
  UEBERNAHME_APP_V1 liegt ein Entwurf der Einrichtung (/config/energiesteuerung/anlage_entwurf.json mit Marke), traegt das Menue den Punkt
                "Entwurf uebernehmen": erst POST /api/v1/uebernehmen zeigen (Klartext: was sich aendert, welche Geraete erst nach ihrer Pruefung
                selbst schalten), dann die Wahl uebernehmen oder die letzte Uebernahme verwerfen. Der Motor sagt nein mit Grund (Rechner, Befund,
                scharf). Danach genau ein Handgriff: App neu starten. Nur Admin (wie das ganze Menue).
optionen.py -- OPTIONEN_V5 PUTZ_NACH_ENTFERNEN_V1 (17.12.2026, Paket 17, manifest 1.17.0; Schalter PUTZ_NACH_ENTFERNEN, Rueckweg sed auf False -- dann wie V4):
  PUTZ_NACH_ENTFERNEN_V1 nach einem erfolgreichen 'Entfernen' (Antwort ok) raeumt der Eintrag Sensor und Knoepfe dieses Geraets sofort aus der Registry,
                sobald der Motor es nicht mehr nennt (gesicht.putz_nach_entfernen, REGISTRY_PUTZ_V1) -- vorher blieben sie 'nicht verfuegbar' stehen.
optionen.py -- OPTIONEN_V4 PROBE_ANZEIGE_V1 (17.12.2026, Bau 3 Nacht, manifest 1.16.0; Schalter PROBE_ANZEIGE, Rueckweg sed auf False -- dann wie V3):
  PROBE_ANZEIGE_V1 die Geraete-Liste nennt den Selbsttest eines Geraets in Klartext (zustand.geraete.<sw>.probe.klartext des Motors MOTOR_V18,
                unveraendert; nur bei Phase wartet, laeuft, endet oder abgelehnt) -- vorher sah man nur am Geraet, dass ein Test lief oder abgelehnt
                war. Ohne das Feld (Motor davor) wie V3.
optionen.py -- OPTIONEN_V3 APP_OHNE_REGLER_V1 (15.12.2026, Paket 13, Nachbesserung 2; Schalter APP_OHNE_REGLER, Rueckweg sed auf False -- dann wie V2):
  APP_OHNE_REGLER_V1 eine Rolle zaehlt nur als Quelle, wenn ihre Entity in HA existiert (an einem fremden Standort ohne die Regler des Katalogs liess
                sich sonst keine Einstellung setzen). einst_weg(): entity gesetzt und in hass.states -> set_value (wie V2); entity gesetzt, nicht in
                hass.states, nur_rolle false und der Motor meldet entity_da false (MOTOR_V16 EINSTELLUNG_DA_V1) -> POST standort einstellungen
                (App-Wert), Hinweis im Feld EINST_APP; meldet er entity_da null (HA fuer ihn unklar) -> nur anzeigen mit EINST_UNKLAR (der Motor
                lehnte ab); entity_da true oder nur_rolle true -> nur anzeigen wie V2 (EINST_FEHLT); fehlt entity_da (Motor davor) -> wie V2.
optionen.py -- OPTIONEN_V2 SCHREIBWEG_MOTOR_V1 NETZ_BESTAETIGEN_V1 (15.12.2026, Nachbesserung Zweitpruefung Paket 13, M2 und K3):
  SCHREIBWEG_MOTOR_V1 (M2): der Schreibweg einer Einstellung kommt aus der Auskunft des Motors (GET /api/v1/standort, je Eintrag in einstellungen
                die Felder entity und nur_rolle), nicht mehr aus dem Anzeige-Modell (dort gibt es keine regler.*-Rollen -- am Referenzstandort gingen alle 12
                Einstellungen ins Overlay, die HA-Pakete lasen weiter den Regler: zwei Zahlen). einst_weg(): entity gesetzt und in HA da -> set_value
                an genau dieser Entity (Domaene aus der Entity, nur number/input_number); entity gesetzt, aber nicht da oder keine Zahl -> nicht schreibbar
                mit Klartext-Grund; entity null und nur_rolle false -> POST standort einstellungen; entity null und nur_rolle true -> nur anzeigen
                ("wird in Home Assistant eingestellt", kein Overlay); fehlen die Felder (Motor vor dieser Auskunft) -> nichts schreiben, die Seite sagt es.
                Dasselbe fuer "Wie viel Akku bleibt immer dem Haus?". Ein Wert aus der App, der eine Regler-Entity verdeckt, geht beim Stellen der
                Entity mit weg (POST einstellungen {id: null}) -- sonst gewaenne er (E6: Overlay > Rolle). Schalter SCHREIBWEG_MOTOR.
  NETZ_BESTAETIGEN_V1 (K3): die Ziele-Seite aendert netz_fuer_wp von "nie" weg nur nach einer eigenen Bestaetigung (Schritt ziele_netz, Vorgabe nein,
                Klartext was das heisst) -- wie Einschalten. Nein = nichts gespeichert. Schalter NETZ_BESTAETIGEN.
optionen.py -- OPTIONEN_V1 (15.12.2026, Paket 13 Bau 2b, Vertrag BAU2B_V1 par. 0 E2/E5/E6 und par. 6): die Optionen am Eintrag (Zahnrad
"Konfigurieren" der Integration; die Flow-Schnittstelle von Home Assistant laesst nur Admins hinein). Ein Menue mit drei Wegen:
  geraete       Geraet waehlen (Liste aus zustand.geraete des Motors und GET /api/v1/standort) -> je Geraet, was geht:
                Selbsttest (POST /api/v1/probe {stellweg, dauer_min, von}, Dauer der Vorgabe wie werkzeug/geraet_probe.py: Schalter 3 min, Zahl 4 min;
                nur eingeschaltet, nie die Waermepumpe -- die geht ueber das Werkzeug), Schalt-Test (POST /api/v1/stellweg_test, nur nicht
                eingeschaltet), Einschalten mit eigener Bestaetigung (POST /api/v1/scharf true), Ausschalten (scharf false), Entfernen (nur Geraete aus
                der App, nur aus: POST standort geraet_entfernen) und Werte aendern (nur aus der App, nur aus: der Assistent mit dem Block vorbelegt,
                im Satz nur Uebernehmen mit derselben id).
  ziele         drei Fragen: Worauf optimieren? (ziele.optimierung) . Wie viel Akku bleibt immer dem Haus? (die Einstellung der Gruppe Akku mit
                reserve in der id) . Was gilt nie? (ziele.netz_fuer_wp) -> POST standort ziele (nur geaenderte) bzw. die Einstellung wie unten.
  einstellungen je Gruppe aus katalog.einstellungen: Grundeinstellungen, "Fortgeschritten" als eigener Schritt; je Feld Text, Hinweis, Einheit, Bereich,
                aktueller Wert und Quelle (GET standort). Schreiben: Rolle zugeordnet (anzeige.json) und die Entity (number/input_number) in HA da ->
                Dienst set_value an dieser Entity (eine Quelle); sonst POST standort einstellungen {werte} (leer = Wert weg, nur wenn er aus der App kam).
  tests         SCHALT_TEST_ANZEIGE_V1: alle Schalt-Tests mit Ergebnis und Alter (GET /api/v1/schalt_test), auch die, die die App von allein macht. Ein laufender
                Test steht Schritt fuer Schritt da (test_lauf, die Fortschrittsseite von HA, alle TEST_TAKT_S gefragt), danach test_ergebnis mit Grund,
                Schritten und dem naechsten sinnvollen Handgriff. Derselbe Weg folgt auf das Starten eines Schalt-Tests am Geraet.
Jede Handlung endet mit einem Abbruch, der sagt, was geschah (der Eintrag und seine Optionen bleiben unveraendert, kein Neuladen). Schreibt keine
Datei; an den Motor nur ueber gesicht.motor_befehl. Der Block zwischen den Marken "rein" ist ohne HA und ohne Datei (Gates fuehren ihn an Lagen aus).
Schalter OPTIONEN in config_flow.py (Rueckweg: sed ... False -- dann kein Konfigurieren am Eintrag wie 1.14.0).
"""
from __future__ import annotations

import asyncio
import json
import os
import re
import time
from urllib.parse import urlsplit

import voluptuous as vol

from homeassistant.config_entries import OptionsFlow
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import selector
from homeassistant.util import dt as dt_util

from .basis import geraet_satz as _satz   # RUHE_AUSFALL_V1
from .basis import evcc_quelle as _evcc   # EVCC_ABGLEICH_V1
from . import kacheln   # EIGENE_KACHEL_V1
from . import uebernommen as ue   # UEBERNOMMEN_V1
from . import vorhaben as _vorhaben   # VORHABEN_V1
from . import geraet_flow as _gf
from . import teile as _teile   # BEIM_TEIL_V1
from . import schalt_anzeige as sa   # SCHALT_TEST_ANZEIGE_V1
from .geraet_flow import AssistentMixin, VORHANDEN, _kopie, grund_klar, mit_eingabe, schaltet_schon, stellwege_griffe, vorhandene
from .evcc_ha import EvccOptionen, kennt_ha as _kennt_evcc, url_aus as _evcc_url   # EVCC_DIREKT_V1
from .ohmpilot_ha import OhmpilotOptionen   # OHMPILOT_V1
from . import fahrtag as ft
from .gesicht import (ANZEIGE_DATEI, DOMAIN, LOGGER, PFAD_SCHARF, PFAD_STANDORT, PFAD_STELLWEG_TEST, PFAD_UEBERNEHMEN, PFAD_ZUGANG, ANORDNUNG_DATEI, anordnung_lesen, anzeige_lesen, katalog_lesen, motor_befehl,
                      evcc_da, evcc_schalter, evcc_waerme, nutzer_name, putz_nach_entfernen, schalt_test_holen, schutz_befehl, standort_holen, SCHUTZ_NAMEN)

SCHREIBWEG_MOTOR = True   # SCHREIBWEG_MOTOR_V1 (M2). Rueckweg: sed -i 's/^SCHREIBWEG_MOTOR = True/SCHREIBWEG_MOTOR = False/' optionen.py (Weg aus anzeige.json wie V1)
NETZ_BESTAETIGEN = True   # NETZ_BESTAETIGEN_V1 (K3). Rueckweg: sed -i 's/^NETZ_BESTAETIGEN = True/NETZ_BESTAETIGEN = False/' optionen.py (ohne eigene Bestaetigung wie V1)
APP_OHNE_REGLER = True   # APP_OHNE_REGLER_V1 (OPTIONEN_V3). Rueckweg: sed -i 's/^APP_OHNE_REGLER = True/APP_OHNE_REGLER = False/' optionen.py (Entity fehlt in HA -> nicht schreibbar wie V2)


# ---- OPTIONEN_V1 rein
MARKE = 'OPTIONEN_V7'   # V7 (22.12.2026): VERBRAUCH_FRAGE_V1
PUTZ_NACH_ENTFERNEN = True   # PUTZ_NACH_ENTFERNEN_V1. Rueckweg: sed -i 's/^PUTZ_NACH_ENTFERNEN = True/PUTZ_NACH_ENTFERNEN = False/' optionen.py
PROBE_ANZEIGE = True   # PROBE_ANZEIGE_V1. Rueckweg: sed -i 's/^PROBE_ANZEIGE = True/PROBE_ANZEIGE = False/' optionen.py
PROBE_PHASEN_ANZEIGE = ('wartet', 'laeuft', 'endet', 'abgelehnt')
MENUE = ('geraete', 'ziele', 'einstellungen')
HAUS_REGELN = True   # HAUS_REGELN_V1 (24.12.2026, Nutzer 08:35: sind die Hausregeln an einem neuen Haus vollstaendig?): Menuepunkt "Das gilt in deinem Haus" -- alle Regeln auf einen Blick, die
# meisten gleich aenderbar. Rueckweg: sed -i 's/^HAUS_REGELN = True/HAUS_REGELN = False/' optionen.py
ANLAGE_AENDERN = True   # ANLAGE_AENDERN_V1 (Betreiber 20.12.: nach der Einrichtung alles einzeln aendern): Menue "Anlage aendern" -- einen Wert tauschen
# (Overlay der App, Motor aktion rollen, ohne Neustart; jeder Wert vorher geprueft: kern.feld_befund) oder einen Teil hinzufuegen (Neu konfigurieren mit
# vorgemerktem Teil). Rueckweg: sed -i 's/^ANLAGE_AENDERN = True/ANLAGE_AENDERN = False/' optionen.py
NEUSTART_APP = True   # NEUSTART_APP_V1: nach dem Uebernehmen startet die Integration die App selbst neu (hassio.addon_restart, genau die eine App, die sich
# bei uns meldet); geht das nicht, steht der Handgriff im Text wie vorher. Rueckweg: sed -i 's/^NEUSTART_APP = True/NEUSTART_APP = False/' optionen.py
ANLAGE_WAHL = 'wert'
KONFIG_VOLL = True   # KONFIG_VOLL_V1 (21.12.2026, Nutzer: alles aus der Ersteinrichtung auch unter Konfigurieren): "Angaben zum Haus" (Motor aktion kennwerte),
PV_JE_FLAECHE = True   # PV_JE_FLAECHE_V1 (26.12.2026): je Modulflaeche alles an einer Stelle, samt Wechselrichter. Rueckweg: sed -i 's/^PV_JE_FLAECHE = True/PV_JE_FLAECHE = False/' optionen.py
# gefuehrtes Ausschalten, wenn Geraete gerade schalten (Sensor tauschen, Uebernehmen), danach Wiedereinschalten anbieten; Ziel Waermequelle.
# Rueckweg: sed -i 's/^KONFIG_VOLL = True/KONFIG_VOLL = False/' optionen.py -- dann wie 1.35 (Abbruch mit Grund)
GEDULD_S, GEDULD_TAKT_S = 150, 10   # UEBERNOMMEN_V1: so lange wartet das Uebernehmen, bis die App am alten Geraet zurueckgestellt hat, was sie dort eingestellt hat
NEUSTART_WEG = 'Einstellungen \u2192 Apps \u2192 DEWO Energiesteuerung \u2192 Neu starten.'
EIGENE_ZEIGEN = True   # EIGENE_ZEIGEN_V1 (25.12.2026, Nutzer: hier gibt es nicht mal die Geraete): Hausakku, Ladeziel und Zusatzakku, die die App auf eigenem Weg stellt, fehlten in der Liste und
# liessen sich nur auf der Seite "Strom + Waerme" wieder einschalten. Rueckweg: sed -i 's/^EIGENE_ZEIGEN = True/EIGENE_ZEIGEN = False/' optionen.py
ERNEUERN = True   # ERNEUERN_APP_V1 (1.21.0). Rueckweg: sed -i 's/^ERNEUERN = True/ERNEUERN = False/' optionen.py -- dann Schalt-Test nur, solange aus
UEBERNAHME = True   # UEBERNAHME_APP_V1 (1.20.0). Rueckweg: sed -i 's/^UEBERNAHME = True/UEBERNAHME = False/' optionen.py -- dann kein Menuepunkt
UEB_WAHL = {'uebernehmen': 'Ja, \u00fcbernehmen', 'verwerfen': 'Zur\u00fcck zum Stand vor der letzten \u00dcbernahme'}   # UEB_KLAR_V1 (22.12.2026, Klickprobe Haus 4)
OHNE_TEST = 'ohne bestandenen'   # Anfang von basis/uebernahme.py OHNE_TEST_GRUND: dort gibt es einen Schalt-Test, er steht nur noch aus
UEB_ART = {'Platz dazu': 'Teile im Haus neu', 'Platz weg': 'Teile im Haus entfernt', 'Rolle dazu': 'Werte neu', 'Rolle anders': 'Werte ausgetauscht',
           'Rolle weg': 'Werte entfernt', 'Kennwert dazu': 'Angaben neu', 'Kennwert anders': 'Angaben ge\u00e4ndert', 'Kennwert weg': 'Angaben entfernt',
           'Geraet ohne Platz dazu': 'Ger\u00e4te neu', 'Geraet am Platz dazu': 'Ger\u00e4te, die die App jetzt stellen kann', 'Geraet am Platz anders': 'Ger\u00e4te, die die App jetzt anders stellt', 'Ziel anders': 'Ziele ge\u00e4ndert',
           'Umrechnung dazu': 'Werte, die die App jetzt umrechnet', 'Umrechnung anders': 'Umrechnungen ge\u00e4ndert', 'Umrechnung weg': 'Werte, die die App nicht mehr umrechnet',
           'umkehren dazu': 'Vorzeichen gedreht', 'umkehren weg': 'Vorzeichen nicht mehr gedreht'}   # Bausteine, Antworten und Vermerke sind Innenleben: der Mensch hat sie nicht eingegeben
AKTIONEN = ('stellweg_test', 'test_ansehen', 'scharf_an', 'scharf_aus', 'entfernen', 'zuruecksetzen', 'aendern', 'teilen', 'steuern')
TEST_ZEIGEN = True   # SCHALT_TEST_ANZEIGE_V1 (Paket 39, Nutzer 21.12.: beim Schalt-Test sieht man nichts): der laufende Schalt-Test Schritt fuer Schritt, danach das Ergebnis,
# und "Schalt-Tests ansehen" jederzeit. Kennt die App den Pfad nicht (vor 0.40.0): Meldung wie bisher. Rueckweg: sed -i 's/^TEST_ZEIGEN = True/TEST_ZEIGEN = False/' optionen.py
TEST_TAKT_S = 2      # so oft fragt der offene Dialog die App
TEST_NEU_S = 6       # so oft zieht er die Zeile 'laeuft seit' nach, auch wenn sich sonst nichts tut
TEST_STUMM_S = 90    # so lange darf die App schweigen, bis der Dialog aufhoert zu warten (der Test selbst laeuft weiter)
TEST_WAHL = 'Welcher Schalt-Test?'
STELLER_APP = 'ha_profil'
RAHMEN_GERAET = True   # RAHMEN_GERAET_V1 (1.35.1). Rueckweg: sed -i 's/^RAHMEN_GERAET = True/RAHMEN_GERAET = False/' optionen.py
EVCC_STELLT, STELLER_EVCC = {'hausakku': 'Hausakku', 'sg_ready': 'W\u00e4rmepumpe'}, 'evcc'   # AKKU_EVCC_APP_V1: was die App ueber evcc stellt -- pruefen, ein- und ausschalten wie ein Geraet
WW_VORLAGE = 'ww_waermepumpe'   # WW_DOPPELT_V1 (25.12.2026): fuehrt die App eine Warmwasser-Waermepumpe als Geraet, darf evcc sie nicht auch als Waerme-Ladepunkt fuehren
RAHMEN_SW, RAHMEN_NAME, STELLER_EIGEN = 'evcc_rahmen', 'Autoladen abstimmen', 'eigen'   # Name ohne Fachwort (laien_gate: evcc nur im Schritt zugaenge)
QUELLE_TEXT = {'app': 'hier eingestellt', 'rolle': 'aus Home Assistant', 'vorgabe': 'Vorgabe'}
GERAET_FRAGE = 'Welches Ger\u00e4t?'
GRUPPE_FRAGE = 'Welche Einstellungen?'
FORT_FRAGE = 'Danach die fortgeschrittenen Einstellungen zeigen'
JA_SCHARF = 'Ja, einschalten'
JA_TEST = 'Ja, jetzt pr\u00fcfen (das Ger\u00e4t schaltet dabei kurz)'
JA_TEST_FS = 'Ja, jetzt pr\u00fcfen (dabei startet kein Programm)'   # Fernstart: der Test liest nur
ECHT_TEST = True   # ECHT_TEST_V1. Rueckweg: sed -i 's/^ECHT_TEST = True/ECHT_TEST = False/' optionen.py (dann testet die App still wie vorher)
TEST_FRAGE = 'Was soll passieren?'
TEST_DAVOR = 'Erst nach einem bestandenen Test l\u00e4sst sich die Automatik einschalten.'   # NOCH_EINMAL_V1: nur an einem Ger\u00e4t, das aus ist
TEST_AN = 'Danach schaltet es wieder nach Plan.'
TEST_STILL = 'Die App pr\u00fcft einmal, ob das Schalten klappt und danach wieder alles aus ist.'
JA_ENTFERNEN = 'Ja, entfernen'
JA_ZURUECK = 'Ja, zur\u00fccksetzen'
ANGABEN_SEITE = 6   # ANGABEN_THEMA_V1 (23.12.2026): mehr Zahlen auf einmal liest niemand -- dann zuerst das Thema
THEMA_FRAGE = 'Zu welchem Teil?'
ANGABEN_THEMA = {'netz': 'Strom', 'pv': 'Photovoltaik (PV)', 'hausakku': 'Hausakku', 'zusatzakku': 'Zusatzakku', 'haus': 'Haus und Heizung', 'waermepumpe': 'W\u00e4rmepumpe', 'puffer': 'Pufferspeicher',
                 'warmwasser': 'Warmwasser', 'heizstab': 'Heizstab', 'solarthermie': 'Solarthermie', 'holzkessel': 'Holzkessel', 'heizkessel': 'Heizkessel oder Fernw\u00e4rme'}


def angabe_thema(q):
    return ANGABEN_THEMA.get(q['platz'], 'Weiteres')


def angaben_themen(Q):
    da = {angabe_thema(q) for q in Q}
    return [t for t in list(ANGABEN_THEMA.values()) + ['Weiteres'] if t in da]


ZIEL_OPT = 'Worauf soll die App achten?'
ZIEL_AKKU = 'Wie viel Akku bleibt immer dem Haus? (%)'
ZIEL_NIE = 'Darf die W\u00e4rmepumpe Strom aus dem Netz nehmen?'
ZIEL_QUELLE = 'Woher holt die W\u00e4rmepumpe ihre W\u00e4rme?'   # KONFIG_VOLL_V1: dieselbe Frage wie die Einrichtung (Katalog ziele.wp_quelle.anzeige)
ZIEL_PREIS = 'Womit rechnet die App, wenn der Strompreis noch nicht bekannt ist?'   # PREIS_PROGNOSE_V1 (22.12.2026): Katalog ziele.preis_prognose.anzeige; nur mit dynamischem Tarif
ZIEL_LADEN = 'Wie soll der Hausakku aus der Sonne laden?'   # LADEN_SPAET_V1 (Paket 53): Katalog ziele.akku_laden.anzeige; nur, wo die App die Ladeleistung begrenzen kann
ZIEL_ZELLART = 'Aus welchen Zellen besteht der Hausakku?'   # ZELLART_V1: Katalog ziele.akku_zellart.anzeige
ZIEL_KURVE = 'Soll die App deine Heizkurve selbst nachstellen?'   # BASIS_HAUS_V1: Katalog ziele.heizkurve_selbst.anzeige; nur, wo der eigene Treiber die Heizkurve verschiebt
ZIEL_OPT_VORGABE = {'kosten': 'M\u00f6glichst g\u00fcnstig', 'netz': 'M\u00f6glichst wenig Strom aus dem Netz'}
WORT_AN = 'eingeschaltet'
WORT_AUS = 'aus'
WORT_APP = 'hier hinzugef\u00fcgt'
WORT_BASIS = 'aus der Einrichtung'
WORT_EMPFIEHLT = 'empfiehlt nur, schaltet nicht'   # NUR_EMPFOHLEN_V1
WORT_GILT_NICHT = 'gilt gerade nicht, die App steuert es nicht'   # GILT_NICHT_V1
WORT_MISST = 'wird nur gemessen'   # GERAET_AN_V1: noch ohne Steuerung
TEST_TEXT = {'laeuft': 'Schalt-Test l\u00e4uft', 'bestanden': 'Schalt-Test bestanden', 'fehl': 'Schalt-Test nicht bestanden', 'keiner': 'noch kein Schalt-Test',
             'kein_test': 'Schalt-Test nicht gelaufen'}
_EID = re.compile(r'^(number|input_number)\.[a-z0-9_]+\Z')
# SCHREIBWEG_MOTOR_V1: Klartext je Feld, das hier nicht geschrieben wird (ohne Kennung -- die Seite lesen alle im Haus)
EINST_ALT = 'nicht einstellbar: die App sagt nicht, wo dieser Wert eingestellt wird (sie ist \u00e4lter als diese Seite) \u2013 erst die App aktualisieren'
EINST_NUR_HA = 'wird in Home Assistant eingestellt'
EINST_FEHLT = 'nicht einstellbar: der Regler daf\u00fcr fehlt in Home Assistant \u2013 erst dort anlegen oder die Zuordnung pr\u00fcfen'
EINST_KEINE_ZAHL = 'nicht einstellbar: in Home Assistant steht daf\u00fcr kein Zahlen-Regler'
EINST_APP = 'kein Regler in Home Assistant \u2013 der Wert gilt in der App'   # APP_OHNE_REGLER_V1
EINST_UNKLAR = 'nicht einstellbar: die App erreicht Home Assistant gerade nicht \u2013 sp\u00e4ter nochmal'   # APP_OHNE_REGLER_V1
WEGE_SCHREIBEN = ('dienst', 'motor')
# NETZ_BESTAETIGEN_V1
JA_NIE = 'Ja, trotzdem nie Strom aus dem Netz'   # NIE_ALLEIN_V1
JA_NETZ = 'Ja, die W\u00e4rmepumpe darf Strom aus dem Netz nehmen'
NETZ_NIE = 'nie'
# ZUGANG_APP_V1 (20d): Zugaenge der App ohne Datei (evcc-Adresse, Tibber-Zugang, was die App fuehrt) -- POST /api/v1/zugang
ZUGANG = True   # Rueckweg: sed -i 's/^ZUGANG = True/ZUGANG = False/' optionen.py -- dann kein Menuepunkt (Zugaenge nur als Datei im Konfigurationsordner)
ZUG_TEILE = {'verteiler': 'Plan rechnen', 'zeitstrahl': 'Diagramm rechnen', 'modell': 'Lernen (Verbrauch und W\u00e4rme)',
             'waechter': 'Aufpassen und melden, wenn etwas faul ist', 'wp_laeufe': 'L\u00e4ufe der W\u00e4rmepumpe z\u00e4hlen', 'geraete': 'Ger\u00e4te schalten', 'tibber': 'Strompreise holen (Tibber)',
             'kaelte_voraus': 'K\u00e4lte vorausschauen', 'poll_guard': 'Verbindungen zu Ger\u00e4ten wiederbeleben', 'deckel_zeuge': 'Ladeziel des Hausakkus nachf\u00fchren'}
ZUG_QUELLE = {'konfig': 'steht im Konfigurationsordner der App (hier nicht \u00e4nderbar)', 'app': 'hier eingetragen', None: 'nicht eingetragen'}
ZUG_NEUSTART = 'Jetzt die App neu starten: Einstellungen \u2192 Apps \u2192 DEWO Energiesteuerung \u2192 Neu starten.'
ERSTER_PLAN = ' Der erste Plan braucht ein paar Minuten, so lange steht dort \u201eKein Plan\u201c.'   # ERSTER_PLAN_V1 (23.12.2026, Gesamtpruefung): nur nach dem ersten Uebernehmen
ZUG_FEST_GRUND = 'geh\u00f6rt dem Rechner'   # ZUG_FEST_V1: so sagt es die App (motor.py zugang_schreiben), wenn ein eigener Rechner die Zugaenge mitbringt
ZUG_FEST = 'Die Zug\u00e4nge sind an dieser Anlage fest hinterlegt. Hier ist nichts einzutragen.'
ZUG_SELBST = 'Die App startet jetzt selbst neu (etwa eine Minute).'
ZUG_FASSUNG = 'SCHREIBER_V1'
# EVCC_VORSCHLAG_V1 (Thread B, nach Paket 23): ist noch keine evcc-Adresse eingetragen, schlaegt der Schritt zugaenge die Adresse aus der evcc-Integration
# (evcc_intg, Feld host) vor -- nur wenn es genau eine gueltige gibt; der Mensch sieht sie im Feld und speichert sie selbst. Gelesen wird nur host.
EVCC_VORSCHLAG = True   # Rueckweg: sed -i 's/^EVCC_VORSCHLAG = True/EVCC_VORSCHLAG = False/' optionen.py -- dann bleibt das Feld leer wie bisher
EVCC_VORSCHLAG_DOMAENE = 'evcc_intg'
EVCC_VORSCHLAG_TEXT = 'Vorschlag aus der evcc-Integration: %s \u2013 im Feld evcc eingetragen, mit Absenden gespeichert.'


def evcc_vorschlag(daten):
    """EVCC_VORSCHLAG_V1: [entry.data der evcc-Integration] -> http://host[:port] oder ''. Nur das Feld host; ohne Schema wird http:// davor gesetzt,
    ein Schraegstrich am Ende faellt weg, ebenso /#/... aus der Adresszeile des Browsers (EVCC_DIREKT_V1); https, Pfad, Zugangsdaten oder mehrere verschiedene Adressen -> kein Vorschlag. Rein."""
    out = set()
    for d in daten if isinstance(daten, list) else []:
        h = str(d.get('host') or '').split('/#')[0].strip().rstrip('/') if hasattr(d, 'get') else ''   # entry.data ist in Home Assistant kein dict (MappingProxyType)
        if h and '://' not in h:
            h = 'http://' + h
        if re.fullmatch(r'http://[A-Za-z0-9.-]{1,253}(:[0-9]{1,5})?', h) and not re.match(r'http://(localhost|127\.)', h.lower()):   # dort suchte die App in sich selbst
            out.add(h.lower())
    return out.pop() if len(out) == 1 else ''


# MELDER_ZIELE_V1 (20d, fuer den Melder der Integration): wer bekommt Meldungen aufs Handy -- entry.options['melder_ziele'] = [Dienst der Domaene notify, nur mobile_app_*]
MELDER = True   # Rueckweg: sed -i 's/^MELDER = True/MELDER = False/' optionen.py -- dann kein Menuepunkt (der Melder meldet nur in Home Assistant)
MELDER_SCHLUESSEL = 'melder_ziele'
AUTOS_LADESTAND = True   # AUTOS_V1; Rueckweg: False, dann kein Menuepunkt
AUTOS_SOC = 'autos_soc'   # entry.options['autos_soc'] = {Kennung des Autos in evcc: Sensor}; Leser: gesicht.autos_dazu
KACHELN = True   # EIGENE_KACHEL_V1 (kacheln.py); Rueckweg: False, dann kein Menuepunkt (gespeicherte Kacheln stehen weiter auf der Seite)
KACHEL_NEU, KACHEL_ALLEIN = '*neu', 'ohne'   # Wahl im Schritt kacheln; im Feld bei: eine eigene Kachel
MELDER_PRAEFIX = 'mobile_app_'


def melder_auswahl(dienste):
    """notify-Dienste -> [(dienst, Anzeige)] nur mobile_app_*, sortiert; die Anzeige ohne Vorsilbe, mit Leerzeichen. Rein."""
    return [(d, d[len(MELDER_PRAEFIX):].replace('_', ' ') or d) for d in sorted(set(x for x in dienste if isinstance(x, str) and x.startswith(MELDER_PRAEFIX)))]


def melder_liste(wahl, erlaubt):
    """Eingabe -> Liste ohne Doppel, nur erlaubte Dienste, Reihenfolge der Auswahl. Rein."""
    out = []
    for x in wahl if isinstance(wahl, list) else []:
        if x in erlaubt and x not in out:
            out.append(x)
    return out


def zug_quelle(a, n):
    q = ((a.get('zugaenge') or {}).get(n) or {}).get('quelle')
    return q if q in ZUG_QUELLE else None


def zug_text(a):
    """ZUGANG_APP_V1: Klartext des Stands aus der Antwort zeigen (nie ein Geheimnis -- der Motor nennt keins)."""
    Z = a.get('zugaenge') or {}
    ev = Z.get('evcc') or {}
    L = ['evcc: %s%s' % ((ev.get('url') + ', ') if zug_quelle(a, 'evcc') == 'app' and ev.get('url') else '', ZUG_QUELLE[zug_quelle(a, 'evcc')]),
         'Tibber: %s' % ZUG_QUELLE[zug_quelle(a, 'tibber')]]
    if zug_quelle(a, 'schreiber') == 'konfig':   # sonst steht es als Liste zum Ankreuzen darunter
        L.append('Was die App selbst macht: %s' % ZUG_QUELLE['konfig'])
    return '\n'.join(L)


def akku_stellt(zustand):
    """FREMD_AKKU_V1, rein: stellt die App den Hausakku gerade selbst (eingeschaltet oder im Schalt-Test)? Ohne Auskunft gilt ja -- dann kann ein Modus in evcc von ihr sein."""
    s = _d(_d(_d(zustand).get('schutz')).get('stellwege')).get('hausakku')
    return not isinstance(s, dict) or s.get('scharf') is True and not nur_zeigen(zustand) or sa.laeuft(sa.eintrag(_d(zustand).get('schalt_tests'), 'hausakku'))


def evcc_umstellen(schalter, steller, vorlagen=(), stellt=True):
    """EVCC_ABGLEICH_V1 (24.12.2026), rein: was in evcc umzustellen ist, damit evcc und die App nicht dasselbe steuern -> [Satz]; None: die App stellt hier nichts, was evcc mitsteuern koennte.
    Dieselbe Bedingung wie im Treiber (basis/evcc_quelle.py mitsteuern). vorlagen: die Arten der Geraete hier (WW_DOPPELT_V1); stellt: akku_stellt (FREMD_AKKU_V1)."""
    w = {n: x for n, x in _d(steller).items() if x not in (None, 'niemand')}
    akku, wp, ww = 'hausakku' in w, w.get('sg_ready') not in (None, STELLER_EVCC), WW_VORLAGE in _l(vorlagen)
    if w.get('sg_ready') == STELLER_EVCC and schalter is not None and len(_l(_d(schalter).get('waerme'))) < 2:
        ww = False   # der einzige Waerme-Ladepunkt ist die Waermepumpe, die die App selbst ueber evcc stellt
    streng = any(w.get(n) == STELLER_EVCC for n in EVCC_STELLT) or w.get(RAHMEN_SW) == STELLER_EIGEN
    return [x['text'] for x in _evcc.mitsteuern(schalter, akku, streng, wp, ww, not (stellt and w.get('hausakku') == STELLER_EVCC))] if akku or streng or wp or ww else None


def evcc_umstellen_text(L):
    return '\u26a0\ufe0f Stell in evcc noch um, damit nicht zwei dasselbe steuern:\n\n' + '\n'.join('- ' + t for t in L) if L else ''


def evcc_vergleich(x):
    """EVCC_ABGLEICH_V1, rein: Strompreis und PV-Prognose in evcc gegen den Plan -> [Satz]. x: evcc_abgleich aus der Antwort zeigen, gemessen vom W\u00e4chter der App (alle 5 min)."""
    x = _d(x)
    p, v = _d(x.get('preis')), _d(x.get('pv'))
    z = lambda w: ('%.1f' % float(w)).replace('.', ',')
    L = []
    if p and x.get('auto'):   # nur, wo evcc die Autos l\u00e4dt, rechnet es mit dem Preis
        L.append({'evcc_fest': '\u26a0\ufe0f Strompreis: evcc kennt die wechselnden Preise nicht. Trag dort unter \u201eTarife & Vorhersagen\u201c deinen Stromtarif ein.',
                  'app_fest': '\u26a0\ufe0f Strompreis: evcc rechnet mit wechselnden Preisen, die App mit einem festen. Pr\u00fcfe den Strompreis unter \u201eAnlage \u00e4ndern\u201c.',
                  'zeit': '\u26a0\ufe0f Strompreis: evcc h\u00e4lt andere Stunden f\u00fcr billig als die App. Pr\u00fcfe dort den Stromtarif, vielleicht fehlt das Netzentgelt.',
                  'hoehe': '%sStrompreis: evcc rechnet im Mittel mit %s ct, die App mit %s ct je kWh. %s' % (
                      ('\u26a0\ufe0f ', z(p['evcc_ct']), z(p['app_ct']), 'Deine Preisgrenze in evcc greift deshalb anders als im Plan. Pr\u00fcfe, ob beide Netzentgelt und Steuern enthalten.') if x.get('preisgrenze')
                      else ('', z(p['evcc_ct']), z(p['app_ct']), 'Das st\u00f6rt erst, wenn du in evcc eine Preisgrenze setzt.')),
                  }.get(p.get('art'), '\u2713 Strompreis: evcc und die App rechnen gleich, im Mittel %s ct je kWh.' % z(p['app_ct'])))
    if v:
        L.append('%sPV-Prognose f\u00fcr morgen: evcc %s kWh, die App %s kWh.%s' % (('\u26a0\ufe0f ', z(v['evcc_kwh']), z(v['app_kwh']), ' Das weicht stark ab. Pr\u00fcfe in evcc die Angaben zu deinen Modulen.')
                                                                             if v.get('weit') else ('', z(v['evcc_kwh']), z(v['app_kwh']), '')))
    return L


def zug_teile(a):
    """was die App selbst machen kann, das Wichtigste zuerst; was die Vorgabe nicht nennt, gehoert zu einem bestimmten Haus und steht nur da, wo es schon an ist."""
    an = ((a.get('zugaenge') or {}).get('schreiber') or {}).get('an') or []
    vor = a.get('vorgabe_ohne_rechner') or []
    return [n for n in ZUG_TEILE if n in (a.get('teile') or []) and (n in vor or n in an)]


def zug_auftraege(a, ui):
    """ZUGANG_APP_V1: Antwort zeigen + Eingabe -> ([Body je Aenderung], Fehler oder None). Leere Felder = unveraendert; Entfernen nur mit dem
    eigenen Haken (evcc_weg, tibber_weg); Teile nur, wenn sie sich aendern (nie still eine Liste anlegen). Was im Konfigurationsordner steht, bleibt."""
    B = []
    if zug_quelle(a, 'evcc') != 'konfig':
        u = str(ui.get('evcc') or '').strip()
        alt = (((a.get('zugaenge') or {}).get('evcc') or {}).get('url') or '') if zug_quelle(a, 'evcc') == 'app' else ''
        if ui.get('evcc_weg') and zug_quelle(a, 'evcc') == 'app':
            if u and u != alt:
                return [], 'evcc: entweder eine neue Adresse eintragen oder die alte entfernen'
            B.append({'aktion': 'loeschen', 'name': 'evcc'})
        elif u and u != alt:
            B.append({'aktion': 'setzen', 'name': 'evcc', 'wert': u})
    if zug_quelle(a, 'tibber') != 'konfig':
        t = str(ui.get('tibber') or '').strip()
        if t and ui.get('tibber_weg'):
            return [], 'Tibber: entweder einen neuen Zugang eintragen oder den alten entfernen'
        if t:
            B.append({'aktion': 'setzen', 'name': 'tibber', 'wert': t})
        elif ui.get('tibber_weg') and zug_quelle(a, 'tibber') == 'app':
            B.append({'aktion': 'loeschen', 'name': 'tibber'})
    if zug_quelle(a, 'schreiber') != 'konfig':
        T = zug_teile(a)
        neu = [n for n in T if n in (a.get('vorgabe_ohne_rechner') or [])] if ui.get('alles') else [n for n in T if n in (ui.get('teile') or [])]
        alt = ((a.get('zugaenge') or {}).get('schreiber') or {}).get('an') if zug_quelle(a, 'schreiber') == 'app' else None
        if (alt is None and neu) or (alt is not None and sorted(alt) != sorted(neu)):
            B.append({'aktion': 'setzen', 'name': 'schreiber', 'wert': {'fassung': ZUG_FASSUNG, 'an': neu}})
    return B, None


def zug_was(b):
    return {'evcc': 'evcc-Adresse', 'tibber': 'Tibber-Zugang', 'schreiber': 'was die App f\u00fchrt'}[b['name']] + (' entfernt' if b['aktion'] == 'loeschen' else ' gespeichert')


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


def aus_satz(x):
    """HAND_AUS_V1 (23.12.2026, Gesamtpruefung P5-B6), rein: der letzte Satz vor dem Einschalten. Schaltet die App einen Schalter oder eine Leistung nach einer Regel,
    ist ein Aus von Hand fuer sie dasselbe wie das Auto-Off im Schalter: sie schaltet wieder ein (treiber_geraet.py, L12). Wer das nicht weiss, haelt es fuer einen
    Fehler. Eine Stromheizung ruht nach einem Griff von Hand, dort bleibt es beim alten Satz."""
    b = _d(x.get('block'))
    s = _d(b.get('schalten'))
    if (s.get('art') not in ('schalter', 'leistung') or s.get('normal') == 'an' or s.get('profil') or _d(b.get('waerme')).get('bauart')
            or _d(b.get('ziel')).get('art') in (None, 'einmal', 'speicher', 'absicht')):
        return 'Ausschalten kannst du die Automatik jederzeit.'
    return 'Schaltest du %s zwischendurch von Hand aus, schaltet die App nach einigen Minuten wieder ein. Soll es l\u00e4nger aus bleiben, schalte hier die Automatik aus.' % x['name']


def an_satz(x):
    """HEIZSTAB_FREIGABE_V1: der erste Satz vor dem Einschalten. Rein."""
    if _d(x.get('block')).get('vorlage') == 'heizstab_freigabe':
        return ('Danach sperrt die App %s, solange Auto oder W\u00e4rmepumpe den Sonnenstrom brauchen, und im Urlaub bis kurz vor der R\u00fcckkehr%s. Sonst gibt sie ihn frei. Wie viel er heizt, regelt weiter der Wechselrichter. '
                'F\u00e4llt Home Assistant aus, w\u00e4hrend er gesperrt ist, bleibt er gesperrt, bis es wieder l\u00e4uft.' % (x['name'], '' if not _gf.APP_KANN['akku_zuerst'] or _d(x['block'].get('schutz')).get('akku_zuerst') is False or not _d(x['block'].get('leistung')).get('messung') else ', und wenn er dem Hausakku den Strom wegnimmt, solange das Wasser warm genug ist'))
    return 'Danach schaltet die App %s von selbst, wenn es g\u00fcnstig ist.' % x['name']


def start_hinweis(block, ziele):
    """Fernstart: die App startet von selbst; wohin die Nachricht davor geht (start_meldung.py)."""
    z = _d(_d(block).get('ziel'))
    if z.get('modus') == 'start_planen':   # der Stecker: was der Mensch ab jetzt bei jedem Lauf tut
        return '\nSo geht es ab jetzt: Programm w\u00e4hlen, Start dr\u00fccken%s Die App schaltet zur besten Zeit ein.' % (
            '.' if z.get('start_erkennen') is True else ', dann in Home Assistant den Knopf \u201e%s anmelden\u201c dr\u00fccken. Du findest ihn unter Einstellungen \u2192 Ger\u00e4te & Dienste \u2192 DEWO Energiesteuerung.' % (_d(block).get('name') or 'Ger\u00e4t'))
    if _d(_d(block).get('schalten')).get('art') != 'fernstart':
        return ''
    return '\nBevor die App es startet, ' + ('kommt eine Nachricht aufs Handy, mit dem Knopf \u201eNicht starten\u201c.' if ziele else
                                            'steht eine Nachricht in Home Assistant. Aufs Handy kommt sie, sobald du unter \u201eWer bekommt Meldungen?\u201c eines ausw\u00e4hlst.')


RAHMEN_WARTET_S = 3600   # RAHMEN_WARTET_V1: so lange nach Test oder Einschalten ist es normal, dass der Treiber noch nicht laeuft (sonst ein bis zwei Minuten)


def rahmen_wartet(s, t, jetzt):
    """RAHMEN_WARTET_V1: Der Rahmen fuers Autoladen ist geprueft und eingeschaltet, sein Treiber schaltet aber nicht -> {'probe': Satz, 'steht': bool}. Die erste Stunde nach Test oder
    Einschalten wartet er nur, danach steht dort, dass er nicht schaltet und woran es liegt. Rein."""
    ab = [z for z in (sa.zeit(t.get('bestanden_am')), sa.zeit(s.get('an_seit'))) if z is not None]
    if ab and (jetzt - max(ab)).total_seconds() < RAHMEN_WARTET_S:
        return {'probe': 'schaltet gleich, meist in ein bis zwei Minuten', 'steht': False}
    k = _d(s.get('kanal'))
    st = sa.zeit(k.get('stand'))
    if st is None or (jetzt - st).total_seconds() > RAHMEN_WARTET_S:
        g = 'Die Steuerung \u00fcber evcc l\u00e4uft nicht. Pr\u00fcfe die Adresse von evcc oder starte die App neu'
    elif s.get('an_moeglich') is False and 'nicht scharf' in str(s.get('an_grund')):
        g = 'In den Angaben zu deinem Haus ist es gesperrt'
    elif str(k.get('status')).startswith('FEHLER'):
        g = 'evcc antwortet nicht richtig'
    else:
        g = 'Die App rechnet hier nur mit. Pr\u00fcfe in ihrer Konfiguration den Haken \u201eGer\u00e4te schalten\u201c'
    return {'probe': 'schaltet nicht: ' + g, 'steht': True}


def haelt_fremd(s, jetzt):
    """ZWEI_KLAR_V1: Die Automatik ist eingeschaltet, die App haelt sich aber zurueck, weil ein anderes Programm dasselbe Geraet stellt -> {'probe': Satz, 'steht': True}, sonst {}.
    Dieselben Meldungen wie basis/baender.py _kanal; eine alte Rueckmeldung sagt nichts. Rein."""
    k = _d(s.get('kanal'))
    st, t = str(k.get('status') or ''), sa.zeit(k.get('stand'))
    if t is None or (jetzt - t).total_seconds() > RAHMEN_WARTET_S:
        return {}
    if 'zweiter Schreiber: evcc' in st:
        return {'probe': 'schaltet nicht: evcc steuert dieses Ger\u00e4t auch selbst', 'steht': True}
    if 'STOPP' in st and 'zweiter Schreiber' in st or 'FREMD: HA-Regel' in st and 'steht auf on' in st:   # treiber_geraet nimmt bei einer fremden Regel das STOPP davor weg
        return {'probe': 'schaltet nicht: Ein anderes Programm verstellt dieses Ger\u00e4t', 'steht': True}
    return {}


def geraete_wahl(zustand, standort, jetzt=None):
    """zustand (GET zustand) + standort (GET standort) -> [{stellweg, id, name, quelle, scharf, steller, profil, zahl, test, block}] in der Reihenfolge
    des Zustands. quelle: das Feld des Motors, sonst app, wenn die id im Overlay steht, sonst basis. block: der Block GERAET aus dem Overlay (nur app)."""
    O = {_d(x).get('id'): _d(x) for x in _l(_d(_d(standort).get('overlay')).get('dinge_dazu'))}
    S = _d(_d(_d(zustand).get('schutz')).get('stellwege'))
    out = []
    for sw, e in _d(_d(zustand).get('geraete')).items():
        e = _d(e)
        i = e.get('id')
        if not isinstance(i, str) or not i:
            continue
        q = e.get('quelle') if e.get('quelle') in ('app', 'basis') else ('app' if i in O else 'basis')
        out.append({'stellweg': sw, 'id': i, 'name': e.get('name') if isinstance(e.get('name'), str) and e['name'].strip() else i, 'quelle': q,
                    'scharf': e.get('scharf') is True, 'steller': e.get('steller'), 'profil': bool(e.get('profil')),
                    'zahl': _zahl(e.get('basis')) is not None, 'test': _d(e.get('test')).get('phase'),
                    'block': _kopie(_d(O.get(i)).get('geraet')) if q == 'app' and isinstance(_d(O.get(i)).get('geraet'), dict) else None})
        if out[-1]['block'] and not out[-1]['scharf'] and (_zahl(e.get('ausfall_s')) is not None or _d(S.get(sw)).get('von') == 'Motor' and ruht_auf(out[-1]['block'])):   # RUHE_AUSFALL_V1: die App hat sich selbst gesperrt und laesst sie laden
            out[-1]['laedt'] = True
        pr_ = _d(e.get('probe'))
        if PROBE_ANZEIGE and _d(pr_.get('kanal')).get('phase') in PROBE_PHASEN_ANZEIGE and isinstance(pr_.get('klartext'), str) and pr_['klartext'].strip():
            out[-1]['probe'] = pr_['klartext'].strip()[:120]   # PROBE_ANZEIGE_V1
    if RAHMEN_GERAET:   # RAHMEN_GERAET_V1: der Rahmen fuer evcc (Steller eigen) -- nur sein Stellweg-Test
        r_ = _d(_d(_d(zustand).get('evcc_rahmen')).get(RAHMEN_SW))
        s_ = _d(_d(_d(_d(zustand).get('schutz')).get('stellwege')).get(RAHMEN_SW))
        if r_ and not r_.get('verwaist') and s_ and not any(x['stellweg'] == RAHMEN_SW for x in out):
            t_ = _d(s_.get('test'))
            hand_ = s_.get('scharf') is False and bool(s_.get('seit'))   # RAHMEN_AN_AUS_V1: von Hand aus (auch fuers Uebernehmen) -- das gilt, bis ihn jemand wieder einschaltet
            wartet_ = s_.get('scharf') is True and s_.get('stellt_hier') is False and bool(t_.get('bestanden_am'))   # RAHMEN_WARTET_V1 (Messung an der ganzen App: bis zum ersten Plan stand er minutenlang als aus da)
            out.append({'stellweg': RAHMEN_SW, 'id': RAHMEN_SW, 'name': RAHMEN_NAME, 'quelle': 'basis', 'scharf': (s_.get('stellt_hier') is True or wartet_) and not hand_, 'hand_aus': hand_,
                        'steller': STELLER_EIGEN, 'profil': False, 'zahl': False, 'test': 'bestanden' if t_.get('bestanden_am') else 'keiner', 'block': None})
            if wartet_ and not hand_:
                out[-1].update(rahmen_wartet(s_, t_, jetzt or dt_util.now()))
    for sw, name in EVCC_STELLT.items():   # AKKU_EVCC_APP_V1
        s_ = _d(_d(_d(_d(zustand).get('schutz')).get('stellwege')).get(sw))
        if s_ and _d(_d(standort).get('steller')).get(sw) == STELLER_EVCC and not any(x['stellweg'] == sw for x in out):
            out.append({'stellweg': sw, 'id': sw, 'name': name, 'quelle': 'basis', 'scharf': s_.get('scharf') is True, 'steller': STELLER_EVCC, 'profil': False, 'zahl': False,
                        'test': 'bestanden' if _d(s_.get('test')).get('bestanden_am') else 'keiner', 'block': None})
    for sw, s_ in _d(_d(_d(zustand).get('schutz')).get('stellwege')).items() if EIGENE_ZEIGEN else ():   # EIGENE_ZEIGEN_V1
        s_ = _d(s_)
        if s_.get('steller') == STELLER_EIGEN and sw != RAHMEN_SW and not any(x['stellweg'] == sw for x in out):
            out.append({'stellweg': sw, 'id': sw, 'name': SCHUTZ_NAMEN.get(sw, sw), 'quelle': 'basis', 'scharf': s_.get('scharf') is True, 'steller': STELLER_EIGEN, 'profil': False, 'zahl': False,
                        'test': 'bestanden' if _d(s_.get('test')).get('bestanden_am') else 'keiner', 'block': None})
    for x in out if TEST_ZEIGEN else ():   # SCHALT_TEST_ANZEIGE_V1: die Auskunft der App je Schalt-Test (auch laeuft, nicht gelaufen); ohne sie wie bisher
        e_ = sa.eintrag(_d(zustand).get('schalt_tests'), x['stellweg'])
        if e_ is not None:
            x['test'], x['ansehen'] = sa.wort(e_), sa.wort(e_) != 'keiner'
        elif x.get('test') == 'laeuft':
            x['ansehen'] = True
    for x in out:   # ZWEI_KLAR_V1: sonst stuende auf der Startseite der Einrichtung "an, schaltet nach Plan", waehrend Kachel und Meldung das Gegenteil sagen
        if x['scharf'] and not x.get('steht') and x.get('test') != 'laeuft':
            x.update(haelt_fremd(_d(S.get(x['stellweg'])), jetzt or dt_util.now()))
    return out


def geraete_liste(zustand, standort):
    """GERAET_AN_V1: geraete_wahl, dazu die gemessenen Geraete ohne Steuerung (gemessen: True), und an den Geraeten der Einrichtung mit eigenem Schaltweg der Block, damit
    ihre Werte aenderbar sind (basis: True = ohne die Aenderung von hier gilt wieder die Einrichtung)."""
    L = geraete_wahl(zustand, standort)
    sl = _d(_d(zustand).get('standort_lage'))
    waisen = []
    if sl.get('overlay') is True and sl.get('angewandt') is False:   # GILT_NICHT_V1 (P1-B47): die App laeuft ohne die Aenderungen von hier -- ihre Geraete stehen nicht im Zustand, muessen sich aber entfernen lassen
        O = {_d(x).get('id'): _d(x) for x in _l(_d(_d(standort).get('overlay')).get('dinge_dazu')) if isinstance(_d(x).get('geraet'), dict)}
        for x in L:
            if x['id'] in O:
                x['quelle'] = 'app'
        waisen = [{'stellweg': 'ding_' + i, 'id': i, 'name': next((n for n in (_d(o.get('geraet')).get('name'), o.get('text')) if isinstance(n, str) and n.strip()), i), 'quelle': 'app',
                   'scharf': False, 'steller': None, 'profil': False, 'zahl': False, 'test': 'keiner', 'block': None, 'gilt_nicht': True}
                  for i, o in O.items() if isinstance(i, str) and i and i not in {x['id'] for x in L}]
    if VORHANDEN:
        D = {x['id']: x for x in vorhandene(standort, zustand)}
        for x in L:
            d = D.pop(x['id'], None)
            if d is not None:
                x.update(an=d['an'], basis=d['basis'], block=x['block'] if x['block'] is not None else d['block'])
        L += [{'stellweg': 'ding_' + d['id'], 'id': d['id'], 'name': d['name'], 'quelle': 'basis', 'scharf': False, 'steller': None, 'profil': False, 'zahl': False, 'test': 'keiner',
               'block': None, 'gemessen': True, 'an': True, 'vorhanden': d} for d in D.values() if d['block'] is None and d['id'] not in {x['id'] for x in waisen}]
    return L + waisen


def ruht_auf(block):
    """RUHE_AUSFALL_V1: die gewohnte Betriebsart einer Warmwasser-Waermepumpe, die darin gar nicht heizt, sonst None. Rein."""
    return str(_d(_d(block).get('schalten')).get('normal')) if _satz.ruhe_aus(_d(block)) else None


def laeuft_nach(x):
    """LAEUFT_NACH_V1 (P1-C28): was die App eingeschaltet hat, schaltet sie nach dem Ausschalten der Automatik noch selbst aus, aber erst nach der Mindestlaufzeit
    (treiber_geraet.py nachsorge B). Der Satz dazu, sonst ''. Rein."""
    b = _d(x.get('block'))
    s = _d(b.get('schalten'))
    if ruht_auf(b):   # RUHE_AUSFALL_V1
        return ' Das Ger\u00e4t geht auf \u201e%s\u201c und macht dann kein warmes Wasser, bis du es selbst umstellst oder die Automatik wieder einschaltest.' % ruht_auf(b)
    if s.get('art') != 'schalter' or s.get('normal') != 'aus' or not (_zahl(_d(b.get('schutz')).get('min_lauf_min')) or 0) > 0:
        return ''
    return ' L\u00e4uft es gerade, weil die App es eingeschaltet hat, schaltet sie es nach seiner Mindestlaufzeit noch aus.'


def empfiehlt(x):
    """NUR_EMPFOHLEN_V1: die App nennt fuer dieses Geraet nur die beste Zeit (schalten.art empfehlung); einen Schalt-Test oder ein Einschalten gibt es nicht. Ist es
    noch eingeschaltet (frueher anders geschaltet), bleibt der Weg zum Ausschalten. Rein."""
    return not x.get('scharf') and _d(_d(x.get('block')).get('schalten')).get('art') == 'empfehlung'


def geraet_label(x):
    if x.get('gilt_nicht'):
        return '%s \u00b7 %s' % (x['name'], WORT_GILT_NICHT)
    if x.get('gemessen'):
        return '%s \u00b7 %s' % (x['name'], WORT_MISST)
    if empfiehlt(x):
        return '%s \u00b7 %s \u00b7 %s' % (x['name'], WORT_EMPFIEHLT, WORT_APP if x['quelle'] == 'app' else WORT_BASIS)
    t = [WORT_AN if x['scharf'] else WORT_AUS, WORT_APP if x['quelle'] == 'app' else WORT_BASIS]
    if x.get('test') in TEST_TEXT and (not x['scharf'] or x['test'] in ('laeuft', 'fehl')):   # TEST_FEHL_SICHTBAR_V1: noch einmal getestet und durchgefallen -- die Automatik bleibt an, aber die Einrichtung sagt es
        t.append(TEST_TEXT[x['test']])
    if PROBE_ANZEIGE and isinstance(x.get('probe'), str):   # PROBE_ANZEIGE_V1
        t.append(x['probe'])
    return '%s \u00b7 %s' % (x['name'], ' \u00b7 '.join(t))


def aktionen(x):
    """ein Eintrag aus geraete_wahl -> die Handlungen, die gehen (Reihenfolge AKTIONEN). Steller der App (ha_profil) fuer den Test (ECHT_TEST_V1: es
    gibt nur noch einen); Entfernen nur ausgeschaltet; Entfernen und Werte aendern nur fuer Geraete aus der App (GERAET_AN_V1: Werte aendern auch fuer die der
    Einrichtung mit eigenem Schaltweg, dort heisst Entfernen Zuruecksetzen). Ein nur gemessenes Geraet laesst sich steuern."""
    if x.get('gilt_nicht'):   # GILT_NICHT_V1
        return ['entfernen']
    if x.get('gemessen'):
        return ['steuern']
    if empfiehlt(x):
        return (['zuruecksetzen' if x.get('basis') else 'entfernen'] if x['quelle'] == 'app' else []) + ['aendern']
    if RAHMEN_GERAET and x.get('stellweg') == RAHMEN_SW and x.get('steller') == STELLER_EIGEN:   # RAHMEN_GERAET_V1: der Test (scharf: Marker nach bestandenem Test); RAHMEN_AN_AUS_V1: aus, solange er laeuft, und wieder ein
        return ['stellweg_test'] + (['test_ansehen'] if x.get('ansehen') else []) + (['scharf_aus'] if x['scharf'] else ['scharf_an'] if x.get('hand_aus') and x.get('test') == 'bestanden' else [])
    A = []
    app = x.get('steller') == STELLER_APP
    if (app or (x.get('stellweg') in EVCC_STELLT and x.get('steller') == STELLER_EVCC)) and (not x['scharf'] or ERNEUERN):   # AKKU_EVCC_APP_V1; ERNEUERN_APP_V1: auch eingeschaltet (der Treiber pausiert waehrend des Tests)
        A.append('stellweg_test')
    if x.get('ansehen'):   # SCHALT_TEST_ANZEIGE_V1: es gibt einen Test zum Ansehen
        A.append('test_ansehen')
    A.append('scharf_aus' if x['scharf'] else 'scharf_an')
    if x.get('laedt'):   # RUHE_AUSFALL_V1: erst ein Mensch schaltet sie ganz aus
        A.append('scharf_aus')
    if x['quelle'] == 'app' and not x['scharf']:
        A.append('zuruecksetzen' if x.get('basis') else 'entfernen')
    if x.get('block') is not None and (not x['scharf'] or _gf.APP_KANN['im_betrieb']):   # WERTE_IM_BETRIEB_V1: auch eingeschaltet, wenn die App das kann
        A.append('aendern')
    if app and _gf.teilbar(x.get('block')):   # AUFTEILEN_V1
        A.append('teilen')
    return [a for a in AKTIONEN if a in A]


def geraet_menue(zustand, x):
    """ERST_TEST_V1: aktionen(x) ohne \u201eEinschalten\u201c, solange die App es ablehnt, weil erst der Schalt-Test laufen muss; der steht daneben. Rein."""
    A, s = aktionen(x), _d(_d(_d(_d(zustand).get('schutz')).get('stellwege')).get(x.get('stellweg')))
    if 'stellweg_test' in A and s.get('an_moeglich') is False and 'erst den Test' in str(s.get('an_grund')):
        A = [a for a in A if a != 'scharf_an']
    return A


def aenderung_satz(x):
    """UEB_KLARTEXT_V1, rein: ein Eintrag aus rekonf.aenderungen in einer Zeile."""
    if x['was'] is None:   # ein ganzer Teil
        return '%s: %s' % (x['teil'], 'neu' if x['alt'] is None else 'entf\u00e4llt' if x['neu'] is None else 'ge\u00e4ndert')
    w = x['was'] if x['was'].startswith(x['teil']) or x['platz'] is None else '%s, %s' % (x['teil'], x['was'])
    return '%s: %s' % (w, 'neu %s' % x['neu'] if x['alt'] is None else 'entf\u00e4llt (bisher %s)' % x['alt'] if x['neu'] is None else 'bisher %s, jetzt %s' % (x['alt'], x['neu']))


ERST_ZEIGEN = 'Die App zeigt erst einmal nur an, was sie tun w\u00fcrde. Schalten darf sie, sobald du danach \u201eAb jetzt stellen\u201c w\u00e4hlst.'   # NUR_ZEIGEN_V1
ES_FEHLT = True   # ES_FEHLT_V1. Rueckweg: sed -i 's/^ES_FEHLT = True/ES_FEHLT = False/' optionen.py -- die Uebersicht sagt dann wie vorher nur an oder aus


def nur_zeigen(zustand):
    """NUR_ZEIGEN_V1: die App plant und zeigt nur, ein Schalt-Test ist solange nicht moeglich (der Motor lehnt ihn ab). Eine App ohne das Feld kennt es nicht: False. Rein."""
    return _d(_d(zustand).get('schutz')).get('nur_zeigen') is True


def umschalten(zustand, x):
    """AUTOMATIKEN_V1 -> 'aus' (laeuft, laesst sich ausschalten), 'an' (laesst sich einschalten) oder None (zuerst ein Schritt, den es_fehlt nennt, oder nichts zu schalten). Rein."""
    if x.get('gemessen') or x.get('gilt_nicht') or empfiehlt(x):
        return None
    if x.get('scharf'):
        return 'aus'
    return 'an' if 'scharf_an' in geraet_menue(zustand, x) and _d(_d(_d(_d(zustand).get('schutz')).get('stellwege')).get(x.get('stellweg'))).get('an_moeglich') is not False else None


def es_fehlt(zustand, x, programm=False, gehalten=False):
    """ES_FEHLT_V1 (Echtfall 23.12.2026: Schalt-Test bestanden, aber nie eingeschaltet, und die Uebersicht sagte nur "aus") -> 'programm' | 'test' | 'an' | None: der naechste Schritt,
    bis ein Eintrag aus geraete_wahl nach Plan schaltet. programm: am Geraet waere ein Programm waehlbar, danach gefragt wurde noch nie. Wer es selbst ausgeschaltet hat, wird nicht
    erinnert, ausser er hat es danach noch einmal getestet; hat die App es ausgeschaltet (Absturz, Selbsttest), schon. Zeigt die App nur an, fehlt nichts: der naechste
    Schritt ist dann "Ab jetzt stellen", und den nennt die Uebersicht einmal fuer alle. gehalten: ausgeschaltet hat es das Uebernehmen, nicht der Mensch. Rein."""
    if not ES_FEHLT or nur_zeigen(zustand) or x.get('gemessen') or x.get('test') == 'laeuft':
        return None
    if x.get('scharf'):
        return 'programm' if programm else None
    s = _d(_d(_d(_d(zustand).get('schutz')).get('stellwege')).get(x.get('stellweg')))
    aus = sa.zeit(s.get('seit')) if s.get('scharf') is False and s.get('von') != 'Motor' else None
    um = sa.zeit(_d(s.get('test')).get('bestanden_am'))
    if aus is not None and not gehalten and not (x.get('test') == 'bestanden' and um is not None and um > aus):
        return None
    A = aktionen(x)
    if programm and 'aendern' in A:
        return 'programm'
    gesperrt = s.get('an_moeglich') is False   # die App lehnt das Einschalten ab: ein neuer Test hilft nur, wenn sie ihn verlangt (nach dem Selbsttest eines Updates, Test zu alt)
    if x.get('test') != 'bestanden' or (gesperrt and 'erst den Test' in str(s.get('an_grund'))):
        return 'test' if 'stellweg_test' in A else None
    return 'an' if 'scharf_an' in A and not gesperrt else None


TEST_FRISCH_S = 300   # so lange nach dem Test kann der Zustand hier noch der von vorher sein


def an_gesperrt(zustand, sw, e, jetzt):
    """AN_GESPERRT_V1: Der angesehene Test ist bestanden, die App lehnt das Einschalten aber ab (Motor an_pruefen) -> 'aus' (sie hat das Geraet danach selbst ausgeschaltet und will
    einen neuen Test), 'alt' (der Test gilt nicht mehr: aelter als 30 Tage oder ein anderer Schaltweg), 'haus' (die Angaben zum Haus sperren es, ein Test hilft nicht) oder None.
    Ein frischer Test ist juenger als der Zustand hier: dann zaehlt nur, was ein Test nicht aendert. Rein."""
    s = _d(_d(_d(_d(zustand).get('schutz')).get('stellwege')).get(sw))
    if s.get('an_moeglich') is not False:
        return None
    g, um, aus = str(s.get('an_grund')), sa.zeit(_d(e).get('stand')), sa.zeit(s.get('seit'))
    if 'nicht scharf' in g:
        return 'haus'
    if 'erst den Test' not in g or um is None:
        return None
    if s.get('von') == 'Motor' and aus is not None and um <= aus:
        return 'aus'
    return 'alt' if (jetzt - um).total_seconds() > TEST_FRISCH_S else None


def einst_katalog(K):
    """katalog -> {id: Eintrag} nur heile Einstellungen (id, gruppe, text, bereich [lo, hi] mit lo < hi), Reihenfolge des Katalogs."""
    E = {}
    for x in _l(_d(K).get('einstellungen')):
        x = _d(x)
        b = _l(x.get('bereich'))
        if isinstance(x.get('id'), str) and isinstance(x.get('gruppe'), str) and isinstance(x.get('text'), str) and len(b) == 2 \
                and _zahl(b[0]) is not None and _zahl(b[1]) is not None and _zahl(b[0]) < _zahl(b[1]) and x['id'] not in E:
            E[x['id']] = x
    return E


ZIEL_NUR_MIT = {'netz_fuer_wp': ('waermepumpe',), 'wp_quelle': ('waermepumpe',), 'optimierung': ('pv', 'pv_zusatzakku', 'hausakku', 'zusatzakku'), 'akku_laden': ('hausakku',), 'akku_zellart': ('hausakku',)}   # NUR_MIT_V1: ein Ziel nur mit einem dieser Plaetze; KONFIG_VOLL_V1: wp_quelle
NUR_MIT = True   # NUR_MIT_V1 (20d). Rueckweg: sed -i 's/^NUR_MIT = True/NUR_MIT = False/' optionen.py -- dann alle Einstellungen wie bisher


def einst_plaetze(anzeige):
    """NUR_MIT_V1: Anzeige-Modell -> die Plaetze des Standorts (id und platz je Ding) oder None (kein Modell: nichts ausblenden)."""
    if not isinstance(anzeige, dict) or not isinstance(anzeige.get('dinge'), list):
        return None
    P = set()
    for d in anzeige['dinge']:
        if _d(d).get('art') == 'gezeigt':   # HAUSBILD_V1: nur im Bild, geplant wird es nicht
            continue
        for k in ('id', 'platz'):
            if isinstance(_d(d).get(k), str):
                P.add(d[k])
    return P


def einst_filter(E, plaetze):
    """NUR_MIT_V1: nur die Einstellungen, die an diesem Standort etwas bewirken -- nur_mit [Platz, ...] braucht einen davon (Holz ohne Holzkessel
    zeigt nichts). plaetze None -> alle (lieber zeigen als verstecken). NUR_WIRKT_V1: nur_alle [Platz, ...] braucht jeden davon."""
    if not NUR_MIT or plaetze is None:
        return E
    return {i: x for i, x in E.items() if (not isinstance(x.get('nur_mit'), list) or any(p in plaetze for p in x['nur_mit']))
            and all(p in plaetze for p in _l(x.get('nur_alle')))}


URLAUB_EINST = ('urlaub_notgrenze_c', 'urlaub_vorheiz_h', 'urlaub_auslauf_h')


def einst_urlaub(E, K, V):
    """URLAUB_ALLE_V1: die Einstellungen zum Urlaub, die an diesem Haus auch ohne Regler in Home Assistant wirken -> Menge der ids. V: Vorlagen der eingerichteten Geraete (GET
    standort geraete_vorlagen). Die Heizkurve und jede Heizung, die ihr Haus selbst warm haelt, brauchen die Notgrenze;
    vor der Abreise faengt nur an, was traege ist (Heizkurve, Speicherheizung), zur Rueckkehr alles."""
    A = {'kurve' if v == 'heizkurve' else _d(_d(_d(K).get('geraete_vorlagen')).get(v)).get('abwesend') for v in _l(V)}
    W = {'urlaub_notgrenze_c': {'kurve', 'tiefer', 'weniger'}, 'urlaub_vorheiz_h': {'kurve', 'tiefer', 'weniger', 'aus', 'sonne', 'selbst'}, 'urlaub_auslauf_h': {'kurve', 'weniger'}}
    return {i for i in URLAUB_EINST if i in E and A & W[i]}


def einst_regler(E, S, da, auch=()):
    """NUR_WIRKT_V1: eine Einstellung mit nur_regler (Urlaub) gehoert zu einem Regler in Home Assistant, den es nur an manchen Haeusern gibt: ohne ihn bewirkt sie
    nichts und wird nicht gezeigt. S: einst_stand. Unklar (der Motor nennt die Entity nicht oder weiss gerade nicht, ob es sie gibt) -> zeigen, der Grund steht im Feld.
    auch: ids, die hier trotzdem wirken (einst_urlaub)."""
    def weg(s):
        return 'entity' in s and s.get('quelle') != 'app' and (s['entity'] is None or (s.get('entity_da') is False and not da(s['entity'])))
    return {i: x for i, x in E.items() if x.get('nur_regler') is not True or i in auch or not weg(_d(S.get(i)))}


def einst_baustein(E, B, ST=None):
    """ANSCHLUSS_V1: eine Einstellung mit nur_baustein (die Grenze am Hausanschluss) wirkt nur, wo dieser Baustein an ist (der Akku darf aus dem Netz laden).
    B, ST: bausteine und steller aus der Auskunft der App; nennt sie keine Bausteine, bleibt die Einstellung weg. Stellt niemand den Akku, wirkt sie
    nicht (basis/anschluss.py OHNE_WIRKUNG)."""
    ohne = _d(ST).get('hausakku') == 'niemand'
    E = {i: x for i, x in E.items() if all(_d(ST).get(a) == s for a, s in _d(x.get('nur_steller')).items())}   # EVCC_VORRANG_V1: die Reserve fuer die Waermepumpe wirkt nur, wo die App evcc den Vorrang sagt
    return {i: x for i, x in E.items() if x.get('nur_baustein') is None or (_d(B).get(x['nur_baustein']) is True and not ohne)}



def einst_von_hand(E, anzeige, S):
    """TAG_ZEITEN_V1: eine Einstellung mit nur_von_hand (von wann bis wann die App eine Startzeit nennt) wirkt nur, wo ein Mensch Geraete nach ihrem Rat startet: ein Geraet
    'nur empfehlen' (von_hand aus der Auskunft der App) oder die Karte 'Heute und morgen' (Dinge mit Namen). Ohne Anzeige-Modell: zeigen."""
    da = not isinstance(anzeige, dict) or _d(S).get('von_hand') is True or any(isinstance(_d(d).get('name'), str) for d in _l(anzeige.get('dinge')))
    return {i: x for i, x in E.items() if da or x.get('nur_von_hand') is not True}


def einst_wenn(E, R, Z, regler):
    """HOLZ_RAUM_WIRKT_V1 (23.12.2026, an fremden Haeusern gemessen): nur_wenn {rolle, nicht_ziel, ohne_regler} -- die Raumgrenze fuer Holz und die Ueberbrueckung wirken nur mit einem Raumfuehler,
    die Grenze nicht, solange die Waermepumpe nach Preis Netzstrom nimmt, und nicht, wo das Haus seine Holz-Grenze aus einem eigenen Regler nimmt (dann ist sie nur der Rueckfall).
    R: rollen_aus oder None, Z: ziele aus der Auskunft der App, regler(Rolle) -> gibt es ihn in Home Assistant. Unklar -> zeigen."""
    def wirkt(w):
        r = w.get('rolle')
        return not ((R is not None and r is not None and not set(r if isinstance(r, list) else [r]) & set(R)) or any(_d(Z).get(z) == x for z, x in _d(w.get('nicht_ziel')).items())
                    or (w.get('ohne_regler') is not None and regler(w['ohne_regler'])))
    return {i: x for i, x in E.items() if wirkt(_d(x.get('nur_wenn')))}


def einst_gruppen(E):
    G = []
    for x in E.values():
        if x['gruppe'] not in G:
            G.append(x['gruppe'])
    return G


def einst_stand(standort):
    """GET standort einstellungen [{id, wert, quelle, entity, nur_rolle}] -> {id: Eintrag} (der Eintrag, wie der Motor ihn gibt)."""
    return {_d(s)['id']: _d(s) for s in _l(_d(standort).get('einstellungen')) if isinstance(_d(s).get('id'), str)}


def einst_weg(s, da, ohne_regler=False):
    """SCHREIBWEG_MOTOR_V1: ein Eintrag aus GET standort einstellungen + da(entity) -> bool (in HA vorhanden) -> (weg, entity, warum):
    ('dienst', entity, None)  entity gesetzt, number/input_number und da -> set_value an genau dieser Entity;
    ('motor', None, None)     entity null und nur_rolle false -> POST standort einstellungen;
    ('motor', None, EINST_APP) APP_OHNE_REGLER_V1 (ohne_regler): entity gesetzt, nicht da, nur_rolle false, entity_da false -> POST (App-Wert);
    ('zeigen', None, Text)    entity null und nur_rolle true (wird in HA eingestellt) . entity nicht da . keine Zahl . entity/nur_rolle fehlen (Motor
                              vor dieser Auskunft) -- nichts schreiben, der Text sagt warum."""
    s = _d(s)
    if 'entity' not in s or not isinstance(s.get('nur_rolle'), bool):
        return 'zeigen', None, EINST_ALT
    e = s['entity']
    if e is None:
        return ('zeigen', None, EINST_NUR_HA) if s['nur_rolle'] else ('motor', None, None)
    if not isinstance(e, str) or not _EID.match(e):
        return 'zeigen', None, EINST_KEINE_ZAHL
    if ohne_regler and not s['nur_rolle'] and 'entity_da' in s and not da(e):   # APP_OHNE_REGLER_V1: nur eine Entity in HA ist eine Quelle
        return ('motor', None, EINST_APP) if s['entity_da'] is False else ('zeigen', None, EINST_UNKLAR if s['entity_da'] is None else EINST_FEHLT)
    if not da(e):
        return 'zeigen', None, EINST_FEHLT
    return 'dienst', e, None


def einst_feldname(x):
    e = x.get('einheit')
    return '%s (%s)' % (x['text'], e) if isinstance(e, str) and e.strip() else x['text']


def einst_felder(E, gruppe, fort, stand, weg):
    """-> [Feld {id, k, vor, lo, hi, schritt, quelle, weg, entity, warum}] der Gruppe (fort: nur fortgeschrittene, sonst nur die Grundeinstellungen).
    weg(x, eintrag) -> (weg, entity, warum) -- einst_weg (SCHREIBWEG_MOTOR) bzw. der alte Weg aus anzeige.json."""
    L = []
    for x in E.values():
        if x['gruppe'] != gruppe or bool(x.get('fortgeschritten')) != bool(fort):
            continue
        s = _d(stand.get(x['id']))
        w, q = s.get('wert'), s.get('quelle')
        if _zahl(w) is None:
            w, q = x.get('vorgabe'), 'vorgabe'
        wg, ent, warum = weg(x, stand.get(x['id']))
        L.append({'id': x['id'], 'k': einst_feldname(x), 'vor': _ganz(_zahl(w)), 'lo': _zahl(x['bereich'][0]), 'hi': _zahl(x['bereich'][1]),
                  'schritt': _zahl(x.get('schritt')), 'quelle': q if q in QUELLE_TEXT else 'vorgabe', 'weg': wg, 'entity': ent, 'warum': warum})
    return L


def einst_schreibbar(f):
    return f.get('weg') in WEGE_SCHREIBEN


def einst_text(E, felder):
    """die Erklaerung je Feld fuer die Seite: Text, Hinweis, Bereich, Einheit, jetzt mit Quelle; ein Feld, das hier nicht geschrieben wird, mit Grund."""
    Z = []
    for f in felder:
        x = E[f['id']]
        e = x.get('einheit') or ''
        Z.append('- **%s**: %s Bereich %g\u2013%g %s; jetzt %s (%s)%s.' % (x['text'], str(x.get('hinweis') or '').strip(), f['lo'], f['hi'], e,
                                                                            '\u2013' if f['vor'] is None else '%g %s' % (f['vor'], e), QUELLE_TEXT[f['quelle']],
                                                                            ' \u2013 %s' % f['warum'] if f.get('warum') else ''))
    return '\n'.join(Z)


def einst_lesen(felder, eingabe):
    """Formular -> ({id: Zahl|None (leer)}, {Feldname: Fehler}); nur geaenderte Werte. Leer bei Quelle app = Wert weg (None), sonst unveraendert.
    Felder, die hier nicht geschrieben werden (weg zeigen), liest es nie."""
    W, F = {}, {}
    for f in felder:
        if not einst_schreibbar(f):
            continue
        v = eingabe.get(f['k'])
        if v is None or v == '':
            if f['quelle'] == 'app':
                W[f['id']] = None
            continue
        z = _zahl(v)
        if z is None or z < f['lo'] or z > f['hi']:
            F[f['k']] = 'zahl'
            continue
        if f['vor'] is None or abs(z - f['vor']) > 1e-9:
            W[f['id']] = _ganz(z)
    return W, F


def rollen_aus(anzeige):
    """Anzeige-Modell -> {Rolle: entity_id} (wie gesicht.aussen_ziele)."""
    R = {}
    for ding in _l(_d(anzeige).get('dinge')):
        for r in _d(_d(ding).get('rollen')).values():
            if isinstance(_d(r).get('schluessel'), str) and isinstance(_d(r).get('entity_id'), str):
                R[r['schluessel']] = r['entity_id']
    return R


def schreibweg(x, rollen, da):
    """eine Einstellung -> ('dienst', entity) wenn ihre Rolle zugeordnet ist und die Entity (number/input_number) in HA da ist (da(entity) -> bool),
    sonst ('motor', None) -- eine Quelle je Groesse (E6)."""
    e = rollen.get(x.get('rolle')) if isinstance(x.get('rolle'), str) else None
    if isinstance(e, str) and _EID.match(e) and da(e):
        return 'dienst', e
    return 'motor', None


def einst_auftrag(felder, W):
    """SCHREIBWEG_MOTOR_V1: {id: Feld} + {id: Zahl|None} -> ([(id, entity, wert)] fuer set_value, {id: wert|None} fuer POST standort einstellungen).
    dienst: der Wert an die Entity; ein Wert aus der App (quelle app) verdeckte sie -- er geht mit weg (None), leer nimmt nur ihn weg. motor: ins
    Overlay. Jeder andere Weg (zeigen, unbekannt): nichts."""
    D, M = [], {}
    for i, w in W.items():
        f = _d(felder.get(i))
        if f.get('weg') == 'dienst' and isinstance(f.get('entity'), str):
            if w is not None:
                D.append((i, f['entity'], w))
            if w is None or f.get('quelle') == 'app':
                M[i] = None
        elif f.get('weg') == 'motor':
            M[i] = w
    return D, M


def netz_bestaetigen(ziele, vor):
    """NETZ_BESTAETIGEN_V1: braucht die Aenderung der Ziele eine eigene Bestaetigung? Ja, wenn netz_fuer_wp von nie (oder unbekannt -- dann gilt die
    Vorgabe nie) auf etwas anderes geht. vor = der Wert vorher (ziel_vorgabe)."""
    return vor in (NETZ_NIE, None) and ziele.get('netz_fuer_wp', NETZ_NIE) != NETZ_NIE


NETZ_AUSNAHMEN = ' (Ausnahmen nur \u201eKein Holz bis\u201c und \u201eUrlaub bis\u201c)'
NETZ_URLAUB = ' (Ausnahme: das Vorheizen vor der R\u00fcckkehr aus dem Urlaub)'   # URLAUB_ALLE_V1: hier gibt es nur die Felder "Urlaub ab" und "Urlaub bis"


def netz_text(K, w, regler=True):
    """NETZ_BESTAETIGEN_V1: katalog + neuer Wert -> {neu, erklaerung} fuer die Seite der Bestaetigung (Klartext aus dem Katalog). regler: gibt es hier beide Ausnahmen
    ("Kein Holz bis" und "Urlaub bis")? Ohne sie faellt der Satz weg; 'urlaub': es gibt nur die Felder fuer den Urlaub."""
    zz = _d(_d(_d(K).get('ziele')).get('netz_fuer_wp'))
    neu = next((t for x, t in ziel_werte(K, 'netz_fuer_wp') if x == w), str(w))
    h = _d(zz.get('werte_hinweis')).get(w)
    a = zz.get('anzeige')
    if isinstance(a, str) and regler is not True:
        a = a.replace(NETZ_AUSNAHMEN, NETZ_URLAUB if regler == 'urlaub' else '')
    erk = '\n\n'.join(x.strip().replace(' -- ', ' \u2013 ') for x in (a, h) if isinstance(x, str) and x.strip())
    return {'neu': neu, 'erklaerung': erk}


def akku_einstellung(E):
    """die Einstellung fuer "Wie viel Akku bleibt immer dem Haus?": Gruppe Akku, reserve in der id, Einheit % -- die erste; sonst None."""
    return next((x for x in E.values() if x['gruppe'] == 'Akku' and 'reserve' in x['id'] and x.get('einheit') == '%'), None)


def ziel_werte(K, z):
    """katalog ziele.<z> -> [(wert, Klartext)] (werte_anzeige, fuer optimierung die Vorgabe-Texte), [] ohne das Ziel."""
    zz = _d(_d(_d(K).get('ziele')).get(z))
    W = [w for w in _l(zz.get('werte')) if isinstance(w, str)]
    A = _d(zz.get('werte_anzeige'))
    return [(w, A.get(w) if isinstance(A.get(w), str) else (ZIEL_OPT_VORGABE.get(w, w) if z == 'optimierung' else w)) for w in W]


def ziel_hinweise(K, z):
    """katalog ziele.<z> werte_hinweis -> je Wert eine Zeile '- **Klartext**: Hinweis' (Katalog V37), sonst ''."""
    H = _d(_d(_d(_d(K).get('ziele')).get(z)).get('werte_hinweis'))
    return '\n'.join('- **%s**: %s' % (t, H[w].strip().replace(' -- ', ' \u2013 ')) for w, t in ziel_werte(K, z) if isinstance(H.get(w), str) and H[w].strip())


def katalog_wie_app(K, kann):
    """AKKU_STARK_V1 / KANN_V1: der Katalog ohne die Stufe "stark schonen", wenn die App sie noch nicht kennt (sie lehnte die Angabe ab). Rein, K bleibt."""
    z = _d(_d(_d(K).get('ziele')).get('akku_laden'))
    if 'akku_stufen' in (kann or ()) or 'stark_schonend' not in _l(z.get('werte')):
        return K
    return dict(K, ziele=dict(K['ziele'], akku_laden=dict(z, werte=[w for w in z['werte'] if w != 'stark_schonend'])))


def akku_laden_geht(standort, plaetze=None):
    """LADEN_SPAET_V1: kann die App hier das Laden des Hausakkus begrenzen oder sperren (eigener Steller oder ein Geraet mit dem Griff laden_grenze oder, AKKU_MITTE_V1, nicht_laden, dieser nur ohne Auto; ebenso evcc, wo es das Laden sperren kann: NICHT_LADEN_V1)? Sonst haette die Frage keine Wirkung. Rein."""
    st = _d(_d(standort).get('steller')).get('hausakku')
    G = _d(_d(_d(_d(_d(standort).get('griffe')).get('hausakku')).get('schalten')).get('griffe'))
    auto = _d(_d(standort).get('bausteine')).get('auto') is True or 'auto' in (plaetze or ())
    return st == 'eigen' or st == 'ha_profil' and bool(G.get('laden_grenze') or G.get('nicht_laden') and not auto) or st == 'evcc' and 'evcc_sperrt_laden' in (_d(standort).get('kann') or ()) and not auto


def ziel_vorgabe(K, z, standort):
    zst = _d(_d(standort).get('ziele'))
    zz = _d(_d(_d(K).get('ziele')).get(z))
    w = zst.get(z, zz.get('vorgabe'))
    return w if w in [x for x, _t in ziel_werte(K, z)] else None
# ---- OPTIONEN_V1 Ende rein
_KACHEL_SPERRE = asyncio.Lock()   # EIGENE_KACHEL_V1


async def entwurf_plan(hass, von):
    """UEBERNOMMEN_V1: wartet ein Entwurf, was er aendert (wie die Seite "Uebernehmen") -> _ueb_teile oder None. Schreibt nichts, wirft nie."""
    try:
        E = await hass.async_add_executor_job(_entwurf_lesen, hass.config.path(ENTWURF_ORDNER, ENTWURF_DATEI))
        res = await motor_befehl(hass, PFAD_UEBERNEHMEN, {'aktion': 'zeigen', 'entwurf': E, 'von': von})
        if res.get('ok') is False:
            return None
        f = OptionenFlow()
        f.hass, f.handler, f._ueb_zeigt, f._ueb_steller = hass, next((e.entry_id for e in hass.config_entries.async_entries(DOMAIN)), None), False, {}
        f._nm = await f._namen()
        f._K = await hass.async_add_executor_job(katalog_lesen) or {}
        await f._pause_offen()
        return f._ueb_teile(res, E, True)
    except Exception:   # noqa: BLE001 -- ohne die Liste sagt die Uebersicht nur, dass etwas wartet
        LOGGER.info('Entwurf: was er aendert, ist gerade nicht zu lesen', exc_info=True)
        return None


ANGABEN_OK = 'frage.angaben_ok'   # ANGABE_FEHLT_V1 (25.12.2026): welche angenommene Zahl der Mensch bestaetigt hat ('hausakku.kap_kwh=5, ...'); aendert sich die Zahl, gilt die Bestaetigung nicht mehr


def annahmen_offen(st, KW):
    """ANGABE_FEHLT_V1, rein: {platz.kennwert: Zahl}, mit denen die App rechnet, ohne dass sie jemand eingetragen oder bestaetigt hat."""
    from . import kern as _kern
    ok = set(str(_d(st.get('antworten')).get(ANGABEN_OK) or '').split(', '))
    return {k: w for k, w in _kern.annahmen_heute(st, KW).items() if '%s=%s' % (k, _kern._zahl_text(w)) not in ok}


def _angenommen_text(KAT, Q, A, KW):
    """-> der Absatz ueber angenommene Zahlen dieser Seite, '' ohne eine."""
    from . import kern as _kern
    L = [_kern.angabe_wert(KAT, q['platz'], q['kennwert'], A['%s.%s' % (q['platz'], q['kennwert'])]) for q in Q if '%s.%s' % (q['platz'], q['kennwert']) in A]
    jv = 'netz.jahresverbrauch_kwh' in A and any((q['platz'], q['kennwert']) == ('netz', 'jahresverbrauch_kwh') for q in Q)   # den bestaetigt man nicht, den misst die App bald selbst
    satz = ('' if jv and len(L) == 1 else ' Stimmt die Zahl schon, speichere einmal, ohne hier etwas zu \u00e4ndern: Dann gilt sie als deine.') + (' Den Jahresverbrauch lernt die App mit der Zeit selbst.' if jv else '')
    return '\n\n**Angenommen, nicht von dir:** ' + ', '.join(L) + '. Bitte berichtigen.' + satz if L else ''


def _vorher(hass):
    """WERT_ZURUECK_V1 (25.12.2026, Leser: ein getauschter Messwert liess sich nicht zuruecknehmen): {Rolle: Entity von davor}, bis Home Assistant neu startet."""
    return hass.data.setdefault(DOMAIN + '_vorher', {})


def gerade_merken(hass, k, neu, alt, umgerechnet=False):
    """PV_KLAR_V1 (28.12.2026): die App nennt einen getauschten Wert erst nach ihrer naechsten Runde. Bis dahin merkt sich die Integration, was an der PV gerade geaendert wurde."""
    if k.startswith('pv.') and umgerechnet and '.es_norm_' in str(alt):   # die Quellen einer Umrechnung nennt die App sofort
        hass.data.get(DOMAIN + '_gerade', {}).pop(k, None)
    elif k.startswith('pv.'):
        hass.data.setdefault(DOMAIN + '_gerade', {})[k] = (neu, alt, time.monotonic())


def gerade_gilt(hass, S, roh):
    """PV_KLAR_V1: S mit den eben geaenderten Werten der PV, solange die App noch den alten nennt (hoechstens GERADE_S).
    roh: die Wahl aus der Anzeige, vor rekonf.quelle_statt_norm -- die Umrechnung nennt die App sofort neu, den Wert erst spaeter."""
    D = hass.data.get(DOMAIN + '_gerade') or {}
    for k, (neu, alt, um) in list(D.items()):
        if roh.get(k) != alt or time.monotonic() - um > GERADE_S:
            del D[k]
            continue
        S = dict(S, wahl=dict({x: w for x, w in S['wahl'].items() if x != k}, **({k: neu} if neu else {})))
    return S


GERADE_S = 900
ENTWURF_ORDNER, ENTWURF_DATEI = 'energiesteuerung', 'anlage_entwurf.json'   # UEBERNAHME_APP_V1: wie entwurf.py ORDNER, DATEI_ENTWURF
ENTWURF_MAX = 512 * 1024   # wie der Motor (UEBERNEHMEN_BODY_MAX)


def _entwurf_lesen(p):
    """UEBERNAHME_APP_V1 (Executor): der Entwurf mit Marke -> dict; ValueError ohne Marke, zu gross oder kein Objekt; nie ein Verweis."""
    if os.path.islink(p):
        raise ValueError('Verweis')
    with open(p, 'rb') as f:
        b = f.read(ENTWURF_MAX + 1)
    if len(b) > ENTWURF_MAX:
        raise ValueError('zu gross')
    E = json.loads(b.decode('utf-8'))
    if not isinstance(E, dict) or E.get('entwurf') is not True or not isinstance(E.get('dinge'), list):
        raise ValueError('ohne Marke')
    return E


def erwartet_text(einheit, beispiel, dazu=''):   # ANLAGE_AENDERN_V1 (Laie): nur nennen, was der Katalog weiss; dazu: was auch geht (PV_KLAR_V1)
    t = []
    if einheit:
        t.append('Einheit **%s**' % einheit)
    if beispiel:
        t.append('zum Beispiel %s' % beispiel)
    return ' '.join(x for x in ('Erwartet: %s.' % ', '.join(t) if t else '', dazu) if x)

_WAERME = []   # WAERME_EINMAL_V1: [(Schluessel, Ergebnis)], das zuletzt gebrauchte zuerst


def _waerme_wahl(HB, a, ohne, nie):
    """WAERME_EINMAL_V1 (28.12.2026): hausbild.auswahl spielt alle Antworten durch, und jedes Oeffnen des Menues fragte danach. Rein, also gilt das Ergebnis, solange die Antworten dieselben sind."""
    k = (id(HB), repr((sorted(a.items()), sorted(ohne), nie)))
    alt = next((x for x in list(_WAERME) if x[0] == k), None) or (k, HB.auswahl(a, ohne, nie))
    _WAERME[:] = ([alt] + [x for x in _WAERME if x[0] != k])[:4]
    return [(f, list(L)) for f, L in alt[1]]


GRIFF_PLATZ = {'sg_ready': 'waermepumpe', 'hausakku': 'hausakku'}


def griff_fehlt(hass, st, sw):
    """GRIFF_BESTAND_V1: gibt es eine der eingetragenen Einstellungen gerade nicht in Home Assistant? Dann ist ein Nein von griff_passt_nicht vielleicht nur voruebergehend: Ihr Name fehlt."""
    G = _d(_d(_d(_d(_d(st).get('griffe')).get(GRIFF_PLATZ.get(sw))).get('schalten')).get('griffe'))
    return any(isinstance(e, str) and hass.states.get(e) is None for g in G.values() for S in (g if isinstance(g, list) else ()) for e in [_d(S).get('entity')])


def griff_passt_nicht(hass, st, sw):
    """GRIFF_BESTAND_V1 (30.12.2026, erstes fremdes Haus, vor GRIFF_EINDEUTIG_V1 eingerichtet): stellt die uebernommene Anlage ueber einen Schalter, der das nicht kann (SG-Ready sperrt nicht)? Die
    Einrichtung nimmt das nicht mehr an, wer es schon hat, erfuhr es nie -> Satz oder ''."""
    from . import kern as _kern
    G = _d(_d(_d(_d(_d(st).get('griffe')).get(GRIFF_PLATZ.get(sw))).get('schalten')).get('griffe'))
    if not G or _d(st).get('ok') is not True or _d(_d(st).get('steller')).get(sw) != 'ha_profil':   # stellt es niemand oder evcc, bleiben alte Griffe am Teil liegen und gelten nicht
        return ''
    Z = {z.entity_id: {'state': z.state, 'attributes': dict(z.attributes)} for z in hass.states.async_all()}
    E_ = [e for g in G.values() for S in (g if isinstance(g, list) else ()) for e in [_d(S).get('entity')] if isinstance(e, str)]
    for e in E_:   # fehlt eine gerade in Home Assistant, zaehlt sie weiter mit: sonst gaelte der andere Kontakt als der einzige
        Z.setdefault(e, {'state': None, 'attributes': {}})
    L = _kern.griff_widerspruch(Z, sw, G, relais=_d(_d(st).get('antworten')).get(_kern.WP_RELAIS_ID) == 'ja')   # SG_RELAIS_V1: das zweite Relais sperrt, das hat der Mensch gesagt
    t = L[0][1] if L else ''
    for e in dict.fromkeys(E_):
        n = Z[e]['attributes'].get('friendly_name')
        t = re.sub(re.escape(e) + r'(?!\w)', lambda _m, n=n: '\u201e%s\u201c' % n, t) if n else t
    return t


class OptionenFlow(AssistentMixin, OhmpilotOptionen, EvccOptionen, OptionsFlow):
    """OPTIONEN_V1: Geraete, Ziele, Einstellungen -- jede Handlung endet mit einem Abbruch, der sagt, was geschah."""

    def __init__(self) -> None:
        self._V = None
        self._V0 = None
        self._belegt = set()
        self._g = None
        self._aendern = None
        self._liste = []
        self._x = None
        self._st = {}
        self._K = {}
        self._E = {}
        self._gruppe = None
        self._fort = False
        self._vb = None   # VERBRAUCH_FRAGE_V1: die Seite zum Jahresverbrauch (verbrauch.Seite)
        self._an = None   # ANLAGE_AENDERN_V1: {'Z', 'V', 'KAT', 'S'} -- Zustaende, Vorschlag, Katalog, heutiger Standort (aus anzeige.json)
        self._an_rolle = None
        self._an_weich = self._an_nur = None
        self._an_tag = set()   # GESAMT_TAG_V1: diese Zaehler beginnen jede Nacht bei 0 (gesagt oder eben angelegt)
        self._einst_neu = {}
        self._einst_felder = {}
        self._rollen_alt = {}
        self._netz_offen = None
        self._t = None   # SCHALT_TEST_ANZEIGE_V1: {sw, e, text, task, gut} -- der Schalt-Test, der gerade gezeigt wird

    def _k(self):
        k = (self.hass.data.get(DOMAIN) or {}).get(self.config_entry.entry_id)
        return k if k is not None and getattr(k, 'adresse', None) else None

    async def _von(self):
        return await nutzer_name(self.hass, (self.context or {}).get('user_id'))

    def _helfer_frei(self, K, w):
        """HELFER_SAGEN_V1: fiel mit dieser Aenderung ein Wert weg, den ein Helfer dieser Einrichtung bildet? -> Satz, was in Home Assistant bleibt, oder ''."""
        from . import helfer as _helfer, rekonf as _rk
        W = self._an['S']['wahl']
        return _helfer.frei_satz(self.hass, [x for k in K for x in _rk.liste(W.get(k))], {x for r, v in W.items() if r not in K for x in _rk.liste(v)} | set(_rk.liste(w)))

    def _fertig(self, text, werte=None, dazu=''):
        """werte (PV_KLAR_V1): was jetzt wirklich zugeordnet ist, damit die Seite nicht den gewaehlten Gesamtzaehler zeigt."""
        return self.async_abort(reason='erledigt', description_placeholders=dict({'text': text + ('\n' + dazu if dazu else '')}, **({'dazu': dazu} if dazu else {}), **({'werte': ','.join(werte)} if werte is not None else {})))

    def _nein(self, grund):
        if 'dieselbe Entity' in str(grund):   # DOPPELT_KLAR_V1
            from . import rekonf as _rk
            grund = _rk.doppelt_klar((self._an or {}).get('KAT') or self._K, lambda x: getattr(self.hass.states.get(x), 'name', None), grund)
        return self.async_abort(reason='abgelehnt', description_placeholders={'grund': str(grund or 'Die App hat keinen Grund genannt. Bitte gleich noch einmal.')[:300]})

    async def _befehl(self, pfad, body):
        """Der eine Weg zum Motor fuer Handlungen (scharf ueber schutz_befehl, sonst motor_befehl) -> Antwort; HomeAssistantError wie dort."""
        return await (schutz_befehl(self.hass, pfad, body) if pfad == PFAD_SCHARF else motor_befehl(self.hass, pfad, body))

    async def _senden(self, pfad, body, ok_text, klar=str):
        try:
            res = await (ue.selbst(self.hass, pfad, body, schutz_befehl) if pfad == PFAD_SCHARF else self._befehl(pfad, body))   # UEBERNOMMEN_V1: selbst geschaltet, dann entscheidet der Mensch
        except HomeAssistantError as x:
            return self._nein(klar(x))
        if res.get('ok') is False:
            return self._nein(klar(res.get('grund')))
        return self._fertig(ok_text)

    async def async_step_init(self, user_input=None):
        uid = (self.context or {}).get('user_id')
        if uid is not None:
            u = await self.hass.auth.async_get_user(uid)
            if u is None or not u.is_admin:
                return self.async_abort(reason='nur_admin')
        if self._k() is None:
            return self.async_abort(reason='motor_fehlt')
        m_ = list(MENUE)
        if TEST_ZEIGEN and sa.reihe(_d(self._k().data).get('schalt_tests')):   # SCHALT_TEST_ANZEIGE_V1
            m_.insert(1, 'tests')
        if HAUS_REGELN:   # HAUS_REGELN_V1
            m_.insert(m_.index('ziele'), 'regeln')
        m_ += ['anlage'] if ANLAGE_AENDERN else []   # ANLAGE_AENDERN_V1
        if ZUGANG:   # ZUGANG_APP_V1
            m_.append('zugaenge')
        if MELDER:   # MELDER_ZIELE_V1
            m_.append('meldungen')
        A_ = await self._autos_laden() if AUTOS_LADESTAND else []
        if A_:   # AUTOS_V1: nur, wo evcc Autos kennt
            m_.append('autos_soc')
            if ft.FAHRTAG and any(not x.get('kein_auto') for x in A_):   # FAHRTAG_V1, KEIN_AUTO_V1
                m_.append('fahrtag')
        if AUTOS_LADESTAND and await self._ladepunkte_laden():   # LADEPUNKT_WAHL_V1: nur, wo es mehr als einen gibt
            m_.append('ladepunkte')
        if KACHELN:   # EIGENE_KACHEL_V1
            m_ += ['kacheln', 'kacheln_namen']   # KACHEL_NAME_V1
        if UEBERNAHME and await self.hass.async_add_executor_job(os.path.isfile, self.hass.config.path(ENTWURF_ORDNER, ENTWURF_DATEI)):   # UEBERNAHME_APP_V1
            res = await self.hass.async_add_executor_job(anzeige_lesen, self.hass.config.path(*ANZEIGE_DATEI))
            um_ = await self.hass.async_add_executor_job(os.path.getmtime, self.hass.config.path(ENTWURF_ORDNER, ENTWURF_DATEI))
            neu_ = not res.get('ok') or um_ > (res.get('datei_um') or 0)
            st_ = await standort_holen(self.hass)
            if neu_:   # UEBERNOMMEN_GILT_V1 (23.12.2026): anzeige.json schreibt die App erst nach Neustart und Kettenlauf -- bis dahin sagt sie selbst, wann sie zuletzt uebernommen hat
                from .config_flow import _entwurf_wartet
                if st_.get('ok') and st_.get('uebernommen_um'):
                    neu_ = _entwurf_wartet(um_, st_['uebernommen_um']) is not None
            if st_.get('fest') is not True:   # FEST_V1: die App naehme ihn nie an
                m_.insert(0 if neu_ else len(m_), 'uebernehmen')   # UEB_KLAR_V1: wartet ein Entwurf, steht er vorn -- wie in der Einrichtung juenger als der laufende Stand
        return self.async_show_menu(step_id='init', menu_options=m_)

    # ---------------------------------------------------------------- UEBERNAHME_APP_V1: der Entwurf der Einrichtung wird der Standort der App
    def _ueb_text(self, a, E, frage=False):
        """Klartext der Antwort zeigen/uebernehmen fuer den Dialog; die Seite baut aus _ueb_teile ihre Karten."""
        T = self._ueb_teile(a, E, frage)
        return '\n'.join(T['aendert'] + ([''] + T['passiert'] if T['passiert'] else []) + [''] + T['hinweise']).rstrip()

    def _faellt_weg(self, a):
        """die Stellwege, die bis eben jemand schaltete und nach dem Uebernehmen niemand mehr -> {Stellweg}. Eine alte App nennt keine Steller: dann leer."""
        neu = a.get('steller') if isinstance(a.get('steller'), dict) else None
        zaehlt = lambda sw, w: w not in (None, 'niemand') and (sw != RAHMEN_SW or w == STELLER_EIGEN)   # EVCC_VORRANG_V1: ohne den Vorrang gibt die App evcc nichts vor
        return set() if neu is None else {sw for sw, w in (getattr(self, '_ueb_steller', None) or {}).items() if zaehlt(sw, w)} - {sw for sw, w in neu.items() if zaehlt(sw, w)}

    async def _pause_offen(self):
        """vom letzten Uebernehmen noch aus und gleich von selbst wieder an -> _ueb_pause {Stellweg: Name}."""
        self._ueb_pause = {sw: p['name'] for sw, p in ((await ue.lesen(self.hass)).get('pause') or {}).items() if not p.get('grund')}

    def _sperren(self, a, sws):
        """nicht_scharf aus der Antwort der App, dazu was gerade schaltet, dessen Schalt-Test inzwischen aber nicht mehr gilt (aelter als 30 Tage): das Wiedereinschalten lehnt sie ab."""
        k = self._k() if sws else None
        S = _d(_d(_d(k.data if k is not None else None).get('schutz')).get('stellwege'))
        alt = lambda s: s.get('an_moeglich') is False and isinstance(s.get('test'), dict) and s['test'].get('bestanden_am') is None
        return dict({sw: OHNE_TEST for sw in sws if alt(_d(S.get(sw)))}, **(a.get('nicht_scharf') or {}))

    def _ueb_teile(self, a, E, frage=False):
        """UEBERNOMMEN_V1 -> {anders, gleich, mehr (rekonf.aenderungen), erst (noch kein Haus uebernommen), kurz [Name] (geht kurz aus und von selbst wieder an), wartet [Name] (bleibt bis zum
        Schalt-Test aus), passiert, hinweise, aendert [Zeile]}: was sich aendert, was dabei geschieht, was sonst zu wissen ist."""
        n = {}
        for art, k in a.get('unterschiede') or []:
            t = UEB_ART.get(art)
            if t is None:
                continue   # Steller und Sperren nennt die Zeile darunter
            n[t] = n.get(t, 0) + int(k or 0)
        txt = {d.get('id'): str(d.get('text') or d.get('id')) for d in (E.get('dinge') or []) if isinstance(d, dict)}
        KS = (self._K or {}).get('stellwege') or {}
        NM = getattr(self, '_nm', None) or {}
        def name(sw):
            if NM.get(sw):   # heisst ueberall wie in der Liste der Automatiken
                return NM[sw]
            if sw.startswith('ding_'):
                return txt.get(sw[5:], sw[5:])
            if sw == RAHMEN_SW:
                return RAHMEN_NAME
            return str((KS.get(sw) or {}).get('text') or sw).split(':', 1)[0]
        st_ = {sw: w for sw, w in (a.get('steller') or {}).items() if sw != RAHMEN_SW or w == STELLER_EIGEN}   # EVCC_VORRANG_V1: ohne den Vorrang gibt die App evcc nichts vor, dann ist davon keine Rede
        an = dict(getattr(self, '_ueb_pause', None) or {}, **(a.get('schalten') if isinstance(a.get('schalten'), dict) else {}))   # was die App gerade nach Plan schaltet oder gleich wieder
        NS = {sw: g for sw, g in self._sperren(a, {*an, *(getattr(self, '_hielt', None) or ())}).items() if sw != RAHMEN_SW or sw in st_}
        einmal = lambda L_: list(dict.fromkeys(L_))   # Hausakku hat zwei Stellwege (freigeben, Ladeziel) und einen Namen
        entw_ = {'ok': True, 'steller': E.get('stellwege'), 'antworten': E.get('antworten'), 'griffe': {d['platz']: d['geraet'] for d in E.get('dinge') or [] if isinstance(d, dict) and isinstance(d.get('platz'), str) and isinstance(d.get('geraet'), dict)}}
        nein_ = {sw for sw in GRIFF_PLATZ if (sw in an or sw in st_) and griff_passt_nicht(self.hass, entw_, sw)}   # GRIFF_BESTAND_V1: die gehen weder von selbst noch nach einem Test an, also verspricht es auch keiner
        self._ueb_nein = nein_
        falsch = einmal(name(sw) for sw in sorted(nein_))
        test = einmal(name(sw) for sw, g in sorted(NS.items()) if str(g).startswith(OHNE_TEST) and sw not in nein_)
        nur = einmal(name(sw) for sw in sorted(NS) if name(sw) not in test and sw not in nein_ and not (sw == 'auto' and RAHMEN_SW in st_ and RAHMEN_SW not in NS))   # evcc laedt das Auto im Rahmen der App: das ist mehr als Anzeigen
        gilt = einmal(name(sw) for sw in sorted(st_) if sw not in NS)
        from .teile import NAMEN as TN_   # wie in der Uebersicht: "PV-Anlage mit ihrer Prognose" stand auch da, wenn die Prognose fehlt
        PL_ = (self._K or {}).get('plaetze') or {}
        teile = [TN_[d['platz']] if d.get('platz') in TN_ and d.get('text') in (None, (PL_.get(d['platz']) or {}).get('text')) else str(d.get('text') or d.get('id')).split(' (')[0] for d in (E.get('dinge') or []) if isinstance(d, dict)]
        D, aendert, L = self._einzeln(a), [], []
        if a.get('pruefstandort_vorher'):   # UEB_KLAR_V1: das erste Mal -- was die App ab jetzt kennt, nicht der Unterschied zu ihrem leeren Haus
            aendert = ['Danach rechnet die App mit deinem Haus.' if frage else 'Ab jetzt rechnet die App mit deinem Haus.', '', '- Teile: %s' % ', '.join(teile), '- Werte aus Home Assistant: %d' % n.get(UEB_ART['Rolle dazu'], 0)]
        elif D['anders'] or D['mehr']:
            aendert = ['Das \u00e4ndert sich:', ''] + ['- ' + aenderung_satz(x) for x in D['anders']] + (['- %d kleinere Angaben' % D['mehr'] if D['mehr'] > 1 else '- Eine kleinere Angabe'] if D['mehr'] else [])
        else:
            if isinstance(a.get('einzeln'), dict):   # EINZELN_GANZ_V1: die App hat Teil f\u00fcr Teil verglichen und nichts gefunden -- ihre Z\u00e4hlung meint dann nur, wie es abgelegt ist
                n = {}
            aendert = ['Das \u00e4ndert sich:', ''] + ['- %s: %d' % (t, z) for t, z in sorted(n.items())] if n else ['Es \u00e4ndert sich nur, wer schaltet.' if frage and self._faellt_weg(a) else 'An deiner Anlage \u00e4ndert sich nichts.']
        if not a.get('pruefstandort_vorher'):
            alt = self._faellt_weg(a)
            if alt and frage:   # wer schaltet, aendert sich (Leser 23.12.2026: auf "Gar nicht" gestellt, und die Seite sagte, es aendere sich nichts)
                L += ['Die App schaltet danach nicht mehr: %s.' % ', '.join(sorted({name(sw) for sw in alt}))]
        zg = a.get('zugang') if isinstance(a.get('zugang'), dict) else {}   # UEB_FUEHRT_V1
        if zg.get('fuehrt'):
            L += ['Danach plant und lernt die App von selbst und meldet sich, wenn etwas nicht stimmt.']
        if zg.get('evcc'):
            L += ['evcc liest sie unter %s.' % zg['evcc']]
        elif zg.get('evcc_fehlt'):   # EVCC_FRAGE_V1
            L += ['evcc soll bei dir schalten. Daf\u00fcr braucht die App seine Adresse, bitte unten eintragen.' if frage else '\u26a0\ufe0f Die Adresse von evcc fehlt noch. Trag sie unter \u201eZug\u00e4nge der App\u201c ein.']
        zeigt = bool(gilt or test) and (a.get('nur_zeigen') is True or getattr(self, '_ueb_zeigt', False))   # NUR_ZEIGEN_V1: ein neues Haus stellt zuerst nichts; der Schalt-Test kommt danach
        weg = self._faellt_weg(a)
        nennt = a.get('steller') if isinstance(a.get('steller'), dict) else None   # was auf "Gar nicht" steht, laesst die App hier aus
        kurz = einmal(name(sw) if NM.get(sw) or not sw.startswith('ding_') else str(an[sw] or name(sw)) for sw in an if sw not in NS and sw not in weg and sw not in nein_ and (nennt is None or sw in nennt or sw not in KS) and not ue.nie(sw, (nennt or {}).get(sw)))   # auch, was erst in der App dazukam und in der Einrichtung nicht vorkommt
        passiert = []
        if frage and an and (kurz or test or falsch):
            passiert = (['Kurz aus, danach schaltet die App sie von selbst wieder ein: %s.' % ', '.join(kurz)] if kurz else []) + (['Bleibt aus, weil der Schalter nicht passt: %s.' % ', '.join(falsch)] if falsch else []) + (['Bleibt aus, bis du es einmal getestet hast: %s.' % ', '.join(test)] if test else [])
        elif falsch:
            passiert = ['Bleibt aus, weil der Schalter nicht passt: %s.' % ', '.join(falsch)] + (['Schaltet erst nach einem bestandenen Schalt-Test: %s.' % ', '.join(test)] if test and not zeigt else [])
        elif test and not zeigt:
            passiert = ['Schaltet erst nach einem bestandenen Schalt-Test: %s.' % ', '.join(test)]
        hielt = {name(sw) for sw in (*(getattr(self, '_hielt', None) or ()), *(getattr(self, '_ueb_pause', None) or ()))}
        geprueft = {name(sw) for sw, w in st_.items() if sw not in KS or w in (KS[sw].get('test') or ())}   # auf jedem anderen Weg gibt es keinen Schalt-Test (evcc fuehrt die Wallbox)
        aus = [x for x in gilt if x in geprueft and x not in kurz and x not in hielt and x not in falsch]
        L += ([ERST_ZEIGEN] if zeigt else ['Der Schalt-Test gilt weiter, die Automatik ist aber aus und bleibt es: %s.' % ', '.join(aus)] if aus else []) \
            + (['Hier plant und zeigt die App vorerst nur: %s.' % ', '.join(nur)] if nur else []) + ([] if gilt or test or nur else ['Die App schaltet hier nichts, sie rechnet und zeigt dir ihren Plan.'])
        ohne = [name(sw) for sw in self._nur_geplant(E, KS, st_) if name(sw) not in nur and not (sw == 'hausakku' and 'ladeziel' in st_)] if isinstance(a.get('steller'), dict) and (gilt or test or nur) else []   # NUR_GEPLANT_V1: schaltet die App gar nichts, steht das schon da
        if ohne:
            L.append('Hier plant und zeigt die App nur, niemand schaltet: %s.' % ', '.join(ohne))
        if 'ladeziel' in st_ and 'ladeziel' not in NS and st_.get('hausakku') in (None, 'niemand'):   # HAUSAKKU_EINMAL_V1: ein Name, zwei Stellwege -- sagen, welchen die App stellt
            L.append('Beim Hausakku stellt die App nur das Ladeziel.')
        L += ['\u26a0\ufe0f ' + x for x in self._noch_dort(a)]
        if a.get('rollen_verworfen') and not isinstance(a.get('einzeln'), dict):   # was sich wirklich aendert, steht seit UEB_KLARTEXT_V1 oben, je Wert mit vorher und jetzt; ROLLEN_APP_V2: einzeln getauschte Sensoren gelten danach nicht mehr
            L.append('\u26a0\ufe0f %d einzeln getauschte Sensoren gelten danach nicht mehr, es gilt der Entwurf.' % int(a['rollen_verworfen']))
        return dict(D, erst=bool(a.get('pruefstandort_vorher')), nichts=not (a.get('pruefstandort_vorher') or D['anders'] or D['mehr'] or n or weg or zg.get('evcc_fehlt')), teile=teile, kurz=kurz, wartet=test, zeigt=zeigt, passiert=passiert, hinweise=L, aendert=aendert)

    @staticmethod
    def _nur_geplant(E, KS, steller):
        """NUR_GEPLANT_V1: Wallbox, Hausakku und W\u00e4rmepumpe, die es im Haus gibt und die niemand schaltet ("Niemand", "Gar nicht") -> [Stellweg]. Am Ladekabel ohne Wallbox gibt
        es nichts zu schalten, was die App nur anzeigt (Zusatzakku), plant sie auch nicht."""
        da = {d.get('platz') for d in E.get('dinge') or [] if isinstance(d, dict)}
        antw = E.get('antworten') if isinstance(E.get('antworten'), dict) else {}
        kabel = 'hb.strom' in antw and 'wallbox' not in str(antw['hb.strom']).split(',')
        return [sw for sw in ('auto', 'hausakku', 'sg_ready') if (KS.get(sw) or {}).get('platz') in da and steller.get(sw) in (None, 'niemand') and not (sw == 'auto' and kabel)]

    def _noch_dort(self, a):
        """GERAET_TOT_V1: das bisherige Geraet ist gerade nicht erreichbar -- was die App dort eingestellt hat, stellt danach niemand mehr zurueck -> [Satz]."""
        def ding(x):
            z, w = self.hass.states.get(str(x.get('entity'))), x.get('wert')
            w = ('%g' % w).replace('.', ',') if isinstance(w, (int, float)) and not isinstance(w, bool) else {'on': 'an', 'off': 'aus'}.get(w, str(w))
            return '%s auf %s' % ((z.attributes.get('friendly_name') if z is not None else None) or x.get('entity'), w)
        J = {}
        for x in a.get('noch_dort') or ():
            J.setdefault(str(x.get('name')), []).append(ding(x))
        return ['Die bisherige Steuerung \u201e%s\u201c ist gerade nicht erreichbar. Sieh dort bitte nach, sobald sie wieder da ist: Dort geh\u00f6rt %s.' % (n, ', '.join(w)) for n, w in J.items()]

    async def async_step_uebernehmen(self, user_input=None):
        self._ueb_zeigt = nur_zeigen(self._k().data if self._k() is not None else None)
        if not UEBERNAHME:
            return self._nein('ausgeschaltet')
        try:
            E = await self.hass.async_add_executor_job(_entwurf_lesen, self.hass.config.path(ENTWURF_ORDNER, ENTWURF_DATEI))
        except (OSError, ValueError) as x:
            return self._nein('Kein lesbarer Entwurf der Einrichtung. Bitte zuerst die Einrichtung durchlaufen.' if x else '')
        if E.get('von_vorn') is True and 'von_vorn' not in ((await standort_holen(self.hass)).get('kann') or ()):   # VON_VORN_V1: eine aeltere App mischte still das alte Haus hinein
            return self._nein('Diese Fassung der App kann keine neu begonnene Einrichtung \u00fcbernehmen. Bitte zuerst die App aktualisieren.')
        fehlt = {'was': 'waehlen'} if user_input is not None and user_input.get('was') is None else {}   # WAHL_OFFEN_V1
        ev_ = str((user_input or {}).get('evcc') or '').strip()   # EVCC_FRAGE_V1 (22.12.2026, Pruefer: evcc gewaehlt, aber nach seiner Adresse fragte niemand)
        self._ueb_evcc = evcc_vorschlag([{'host': ev_}]) if ev_ else ''
        if ev_ and not self._ueb_evcc:
            fehlt['evcc'] = 'evcc_adresse'
        elif ev_ and not fehlt and user_input.get('was') == 'uebernehmen' and self._ueb_evcc != getattr(self, '_ueb_stumm', None) and not await evcc_da(self.hass, self._ueb_evcc):   # EVCC_ERREICHT_V1: ein Tippfehler fiel erst auf, wenn das Auto nicht lud
            fehlt['evcc'], self._ueb_stumm = 'evcc_stumm', self._ueb_evcc   # dieselbe Adresse ein zweites Mal: evcc ist nur gerade aus
        E_ = self._ueb_E if getattr(self, '_ueb_E', None) is not None else E   # ZP 20a: genau der gezeigte Entwurf
        if user_input is not None and not fehlt:
            w = user_input.get('was')
            if w not in UEB_WAHL:
                return self._nein('keine Auswahl')
            WP_ = await self._wp_in_evcc(E_) if w == 'uebernehmen' else ([], None, False)   # EVCC_WELCHER_V1
            n_ = user_input.get('evcc_wp')
            if WP_[0] and n_ not in WP_[0]:
                fehlt['evcc_wp'] = 'waehlen'
            else:   # antwortet evcc jetzt nicht, gilt, was der Mensch eben gewaehlt hat
                n_ = n_ or WP_[1]
                return await self._ueb_senden(w, self._wp_eintragen(E_, n_) if n_ and w == 'uebernehmen' else E_)
        try:
            res = await motor_befehl(self.hass, PFAD_UEBERNEHMEN, dict({'aktion': 'zeigen', 'entwurf': E, 'von': await self._von()}, **self._evcc_mit()))
        except HomeAssistantError as x:
            return self._nein(x)
        if res.get('ok') is False:
            return self._nein(res.get('grund'))
        self._ueb_E, self._ueb_res = E, res
        st_ = await standort_holen(self.hass)
        self._ueb_steller = (st_.get('steller') or {}) if st_.get('ok') else {}
        if not self._K:
            self._K = await self.hass.async_add_executor_job(katalog_lesen) or {}
        self._nm = await self._namen()
        await self._pause_offen()
        self.plan = self._ueb_teile(res, E, True)   # fuer die Karten der Seite
        W_ = user_input or {}
        S_ = {vol.Optional('evcc', description={'suggested_value': ev_}): selector.TextSelector()} if ev_ or (res.get('zugang') or {}).get('evcc_fehlt') else {}   # EVCC_FRAGE_V1
        WP_, hin_ = await asyncio.gather(self._wp_in_evcc(E, st_), self._evcc_hin(res, st_))   # EVCC_WELCHER_V1, EVCC_ABGLEICH_V1
        if WP_[0]:
            vor_ = W_['evcc_wp'] if W_.get('evcc_wp') in WP_[0] else WP_[1]
            S_[vol.Optional('evcc_wp', default=vor_) if vor_ else vol.Optional('evcc_wp')] = selector.SelectSelector(selector.SelectSelectorConfig(options=WP_[0], mode=selector.SelectSelectorMode.LIST))
        S_[vol.Optional('was', default=W_['was']) if W_.get('was') in UEB_WAHL else vol.Optional('was')] = selector.SelectSelector(selector.SelectSelectorConfig(
            options=[selector.SelectOptionDict(value=k_, label=t_) for k_, t_ in UEB_WAHL.items() if k_ != 'verwerfen' or not res.get('pruefstandort_vorher')], mode=selector.SelectSelectorMode.LIST))
        zu_ = ('\n\nIn evcc hat nicht jeder W\u00e4rmeerzeuger einen eigenen Namen. Gib ihn dort ein, sonst findet die App deine W\u00e4rmepumpe nicht.' if WP_[2] else '') + hin_
        self.plan['zusatz'] = zu_.strip()
        return self.async_show_form(step_id='uebernehmen', errors=fehlt, data_schema=vol.Schema(S_), description_placeholders={'text': self._ueb_text(res, E, True) + zu_})

    def _evcc_aus_ha(self):
        """die Adresse, unter der Home Assistant evcc liest: die eigene Verbindung (EVCC_DIREKT_V1), sonst die der evcc-Integration; '' ohne"""
        return _evcc_url(self.config_entry) or evcc_vorschlag([e.data for e in self.hass.config_entries.async_entries(EVCC_VORSCHLAG_DOMAENE)])

    def _evcc_mit(self):
        """UEB_FUEHRT_V1: die Adresse aus dem Feld (EVCC_FRAGE_V1) oder aus der evcc-Integration geht mit; der Motor nimmt sie nur, wenn er noch keine hat."""
        u = getattr(self, '_ueb_evcc', '') or self._evcc_aus_ha() if EVCC_VORSCHLAG else ''
        return {'evcc': u} if u else {}

    def _zustand(self):
        k = self._k()
        return k.data if k is not None else None

    async def _evcc_adresse(self):
        """zuerst die Adresse, mit der die App schaltet, sonst die aus dem Feld oder aus der evcc-Integration"""
        try:
            zg = await motor_befehl(self.hass, PFAD_ZUGANG, {'aktion': 'zeigen', 'von': await self._von()})
        except HomeAssistantError:
            zg = {}
        return ((zg.get('zugaenge') or {}).get('evcc') or {}).get('url') or self._evcc_mit().get('evcc')

    async def _evcc_hin(self, res, st, neu=False):
        """EVCC_ABGLEICH_V1: der Absatz, was in evcc umzustellen ist, oder ''. neu: nur zu der Adresse, die eben erst eingetippt wurde -- vorher konnte die Seite nichts davon wissen."""
        V_ = _d(st).get('geraete_vorlagen')
        if evcc_umstellen(None, res.get('steller'), V_) is None:
            return ''
        u = getattr(self, '_ueb_evcc', '') if neu else await self._evcc_adresse()
        t = evcc_umstellen_text(evcc_umstellen(await evcc_schalter(self.hass, u), res.get('steller'), V_, akku_stellt(self._zustand()))) if u else ''
        return '\n\n' + t if t else ''

    async def _wp_in_evcc(self, E, st=None):
        """EVCC_WELCHER_V1 (24.12.2026): schaltet evcc die W\u00e4rmepumpe und f\u00fchrt es mehrere W\u00e4rmeerzeuger (oder den gew\u00e4hlten nicht mehr), muss der Mensch sagen, welcher es ist
        -> (ihre Namen, der bisher gew\u00e4hlte oder None, einem fehlt der eigene Name); f\u00fchrt es nur einen -> ([], sein Name, False): der geht mit, damit die App ihn wiedererkennt, wenn dort
        ein zweiter dazukommt. Antwortet evcc nicht, fragt die Seite nicht; dann sagt es der Schalt-Test."""
        wp = next((d for d in E.get('dinge') or [] if isinstance(d, dict) and d.get('platz') == 'waermepumpe'), None)
        if wp is None or (E.get('stellwege') or {}).get('sg_ready') != STELLER_EVCC:
            return [], None, False
        from .config_flow import app_kann
        st = await standort_holen(self.hass) if st is None else st
        if 'evcc_name' not in app_kann(st):   # KANN_V1: eine \u00e4ltere App lehnt den Kennwert ab
            return [], None, False
        u = await self._evcc_adresse()
        T = await evcc_waerme(self.hass, u) if u else None
        L = [t for t in T or () if t and T.count(t) == 1]
        war = (wp.get('kennwerte') or {}).get('evcc_name') or ((st.get('kennwerte') or {}).get('waermepumpe') or {}).get('evcc_name')
        if not T or len(T) == 1 and war is None and not L:
            return [], None, False
        if len(T) == 1 and L and war in (None, L[0]):
            return [], L[0], False
        return L, war if war in L else None, len(L) < len(T)

    @staticmethod
    def _wp_eintragen(E, name):
        """EVCC_WELCHER_V1, rein: der Entwurf mit dem gew\u00e4hlten Namen an der W\u00e4rmepumpe."""
        return dict(E, dinge=[dict(d, kennwerte=dict(d.get('kennwerte') or {}, evcc_name=name)) if isinstance(d, dict) and d.get('platz') == 'waermepumpe' else d for d in E['dinge']])

    async def _ueb_senden(self, w, E):
        """Uebernehmen/Verwerfen an den Motor. UEBERNOMMEN_V1: was gerade schaltet, haelt die Einrichtung dafuer an (der Knopf hat es angekuendigt) und schaltet es danach wieder ein."""
        body = {'aktion': w, 'von': await self._von()}
        if w == 'uebernehmen':
            body.update(self._evcc_mit(), entwurf=E)
        stand = lambda s: (s.get('basis_md5'), s.get('uebernommen_um'))   # woran man sieht, dass die App es getan hat
        vor = await standort_holen(self.hass)
        ende = dt_util.utcnow().timestamp() + GEDULD_S
        while True:
            try:
                res = await motor_befehl(self.hass, PFAD_UEBERNEHMEN, body)
            except HomeAssistantError as x:
                res = None
                for _i in range(3 if getattr(x, 'ohne_antwort', False) and vor.get('ok') else 0):   # vielleicht hat die App es doch getan: dann braucht sie den Neustart, sonst bliebe alles aus
                    st_ = await standort_holen(self.hass)
                    if st_.get('ok') and stand(st_) != stand(vor):
                        res = dict((getattr(self, '_ueb_res', None) or {}) if w == 'uebernehmen' else {}, ok=True, geschrieben=True)   # was sie tun wollte, stand auf der Seite davor
                        break
                    await asyncio.sleep(GEDULD_TAKT_S)
                if res is None:
                    return self._nein(str(x) + await self._geht_weiter())
            if res.get('ok') is not False:
                break
            if KONFIG_VOLL and set(res.get('stellwege') or ()) - set(getattr(self, '_hielt', None) or ()):   # auch, was erst in diesem Augenblick wieder anging
                r = await self._anhalten(res)
                if r is not None:
                    return r
            elif res.get('rueckzug') and dt_util.utcnow().timestamp() < ende:   # die App stellt am alten Geraet erst zurueck, was sie dort eingestellt hat
                await ue.anhalten(self.hass, {})
                await asyncio.sleep(GEDULD_TAKT_S)
            elif res.get('rueckzug'):
                await ue.weiter(self.hass, warten_s=ue.RUECKZUG_S)
                return self._nein('%s Bis dahin bleibt angehalten, was daf\u00fcr angehalten wurde.' % res.get('grund'))
            else:
                return self._nein(str(res.get('grund')) + await self._geht_weiter())
        st_ = await standort_holen(self.hass)
        await ue.stand_merken(self.hass, st_.get('uebernommen_um'), dict(self._einzeln(res), erst=bool(res.get('pruefstandort_vorher'))) if w == 'uebernehmen' else {'zurueck': True}, st_.get('steller'),
                              {sw: str(g).startswith(OHNE_TEST) for sw, g in self._sperren(res, getattr(self, '_hielt', None) or ()).items()},
                              vor.get('uebernommen_um') if res.get('geschrieben') is False else None)
        lauf_ = await self._geht_weiter(w == 'uebernehmen' and res.get('geschrieben') is not False)
        if w == 'verwerfen':
            st_ = 'Pr\u00fcfstandort' if res.get('pruefstandort') else (res.get('standort') or '-')
            weg_ = [str(x) for x in res.get('nicht_zurueck') or ()]   # ZURUECK_GANZ_V1
            weg_ = ('\nEntfallen, weil es zum fr\u00fcheren Stand nicht passt: %s.' % '; '.join(weg_) if weg_ else '') + ''.join('\n' + x for x in self._noch_dort(res)) + lauf_
            if await self._app_neu_starten():   # NEUSTART_APP_V1
                return self._fertig('Vorheriger Stand zur\u00fcck (%s). Die App startet jetzt selbst neu (etwa eine Minute).%s' % (st_, weg_))
            return self._fertig('\u26a0\ufe0f Vorheriger Stand zur\u00fcck (%s), aber er gilt erst nach einem Neustart der App: %s%s' % (st_, NEUSTART_WEG, weg_))
        if res.get('geschrieben') is False:
            return self._fertig('Nichts zu tun: der Standort ist schon so.' + lauf_)
        ueb_ = self._ueb_text(res, E) + await self._evcc_hin(res, st_, True)
        danach = (' Danach je Ger\u00e4t: Pr\u00fcfen, dann Einschalten.' if ERST_ZEIGEN not in ueb_ and any(str(g).startswith(OHNE_TEST) for sw, g in (res.get('nicht_scharf') or {}).items() if sw not in getattr(self, '_ueb_nein', ())) else '') + ' Den Plan findest du links in der Seitenleiste unter \u201eStrom + W\u00e4rme\u201c.' + (ERSTER_PLAN if res.get('pruefstandort_vorher') else '')
        if await self._app_neu_starten():   # NEUSTART_APP_V1
            return self._fertig('\u00dcbernommen.\n%s\nDie App startet jetzt selbst neu (etwa eine Minute).%s%s' % (ueb_, danach, lauf_))
        return self._fertig('\u26a0\ufe0f \u00dcbernommen, aber es gilt erst nach einem Neustart der App: %s\n%s\n%s%s' % (NEUSTART_WEG, ueb_, danach.strip(), lauf_))

    def _einzeln(self, res):
        """UEB_KLARTEXT_V1: was sich aendert (alt, neu) und was gleich bleibt, in Worten."""
        from . import kern as _kern, rekonf as _rk

        def name(e):
            z = self.hass.states.get(str(e))
            return z.attributes.get('friendly_name') if z is not None else 'dein eingetragener Preis' if e == _kern.preis_fest_eid() else None
        A = _rk.aenderungen(self._K or {}, res.get('einzeln'), name)
        E = getattr(self, '_ueb_E', None) or {}
        for x in A['anders']:
            if x['neu'] == 'dein eingetragener Preis':   # Leser 25.12.: den Nachtpreis nannte die Seite nicht
                x['neu'] = ' '.join(_kern.zeiten_text(E)).replace('Strompreis: ', '').rstrip('.') or x['neu']
            if x['art'] == 'teil' and x['platz'] == 'bwwp' and x['neu'] is None and _d(E.get('antworten')).get(_kern.HB_VOR + 'bwwp_regelt') == 'app':   # BWWP_DA_V1: sie wird vom Kasten im Bild zum eigenen Geraet
                x.update(was='Warmwasser-W\u00e4rmepumpe', alt='nur im Bild deines Hauses', neu='schaltet die App, sobald du ihr nach dem \u00dcbernehmen gezeigt hast, wor\u00fcber')
        if _kern.zeiten_text(E):   # der Tag- und Nachtpreis steht schon da; dieselbe Zahl als "fester Tarif" widerspricht ihm
            A['anders'] = [x for x in A['anders'] if not (x['art'] == 'angabe' and x['platz'] == 'netz' and 'fester Tarif' in str(x['was']))]
        return A

    # ---------------------------------------------------------------- ANLAGE_AENDERN_V1: einen Wert tauschen oder einen Teil hinzufuegen
    async def async_step_anlage(self, user_input=None):
        from . import kern as _kern
        st = await standort_holen(self.hass) if KONFIG_VOLL else {}
        vb_ = KONFIG_VOLL and _kern.VERBRAUCH_FRAGE and self._verbrauch_da(st)   # VERBRAUCH_FRAGE_V1: nur, wo der Plan das Haus heizt
        return self.async_show_menu(step_id='anlage', menu_options=['anlage_wert'] + (['anlage_verbrauch'] if vb_ else []) + (['anlage_waerme'] if KONFIG_VOLL and await self._waerme_lage(st) else []) + (['anlage_angaben'] + (['anlage_pv'] if self._pv_da(st) else []) + ['anlage_prognose' if _kern.PROGNOSE_WAHL else 'anlage_dach'] if KONFIG_VOLL else []) + ['anlage_teil'] + (['anlage_schalten'] if KONFIG_VOLL else []) + ['ohmpilot'] + (['evcc'] if _evcc_url(self.config_entry) or not _kennt_evcc(self.hass) else []))   # OHMPILOT_V1, EVCC_DIREKT_V1: kennt Home Assistant evcc schon, gibt es hier nichts zu tun

    async def _anlage_laden(self):
        """-> None oder der Abbruch: Zustaende und Vorschlag wie die Einrichtung (config_flow), der heutige Standort aus anzeige.json (rekonf)."""
        from . import config_flow as _cf, kern as _kern, preis_aktion as _pa, rekonf as _rk
        Z = _cf.zustaende(self.hass)
        if not Z:
            return self._nein('Home Assistant ist gerade nicht bereit. Bitte in einer Minute noch einmal versuchen.')
        Z.update(await _pa.zustand(self.hass, Z))   # PREIS_GLEICH_V1
        try:
            KAT = await self.hass.async_add_executor_job(_cf.katalog_kopie)
        except Exception:   # noqa: BLE001
            return self._nein('Home Assistant ist gerade nicht bereit. Bitte in einer Minute noch einmal versuchen.')
        res = await self.hass.async_add_executor_job(anzeige_lesen, self.hass.config.path(*ANZEIGE_DATEI))
        S = _rk.standort_aus_anzeige(res.get('anzeige'), KAT) if res.get('ok') else None
        if S is None:
            return self._nein('Der heutige Stand der Anlage ist gerade nicht lesbar. Bitte in einer Minute noch einmal versuchen.')
        st = await standort_holen(self.hass)   # ROLLEN_NORM_V1: hinter einem umgerechneten Wert steht seine Quelle, nie die interne Entity
        NM = st.get('normierung') if st.get('ok') and isinstance(st.get('normierung'), dict) else None
        self._an_roh = S['wahl']   # was die App selbst nennt
        S = gerade_gilt(self.hass, _rk.quelle_statt_norm(S, NM, alle=True, KAT=KAT), self._an_roh)   # PV_KLAR_V1
        self._an = {'Z': Z, 'KAT': KAT, 'S': S, 'norm': NM is not None, 'rolle_leer': st.get('ok') is True and st.get('rolle_leer') is True, 'formen': NM or {}, 'belegt': lambda k: _kern.griff_belegt(KAT, k, {p: _d(_d(_d(st.get('griffe')).get(p)).get('schalten')).get('griffe') for a, p in _kern.GRIFF_PLATZ.items() if _d(st.get('steller')).get(a) == 'ha_profil'}, _kern.geraet_schreibt(st)), 'kann': _cf.app_kann(st), 'zeiten': bool(st.get('ok')) and 'preis_zeiten' in _cf.app_kann(st), 'da': bool(st.get('ok')), 'fehlt': _kern.fehlt_fest(KAT, Z),
                    'ww_kessel': self._ww_kessel(S, st), 'pv': _d(_d(st.get('kennwerte')).get('pv')), 'davor': set(_vorher(self.hass))}
        return None

    async def _an_suchen(self, entwurf=False):
        """ERST_GEBRAUCHT_V1 (28.12.2026, Raspberry Pi: "das laden von nem unterpunkt roedelt schon immer einige sekunden"): die Suche ueber alle Werte des Hauses, erst auf der
        Seite, die einen Sensor vorschlaegt -- bis dahin rechnete sie jeder Unterpunkt. V: die Kandidaten je Rolle, G: die Geraete; entwurf: auch E, die ganze Einrichtung.
        -> None oder der Abbruch."""
        from . import config_flow as _cf
        if self._an.get('V') is not None and (self._an.get('E') is not None or not entwurf):
            return None
        ER, DR = _cf.registry(self.hass)
        try:
            E, V, G, _K = await self.hass.async_add_executor_job(_cf.rechne_vorschlag, self._an['Z'], ER, DR, entwurf)
        except Exception:   # noqa: BLE001
            return self._nein('Home Assistant ist gerade nicht bereit. Bitte in einer Minute noch einmal versuchen.')
        self._an.update({'V': V, 'G': G}, **({'E': E or {}} if entwurf else {}))
        return None

    def _ww_kessel(self, S, st):
        """LADEWEG_V2: laedt der Heizkessel hier einen Warmwasserspeicher, und kennt die App den Wert dafuer? Ohne Auskunft der App: ja. Wirft nie: bei einem Standort mit einem
        Schreibfehler fehlt nur dieser eine Wert in der Liste."""
        from . import config_flow as _cf, kern as _kern
        try:
            return st.get('ok') is not True or 'kessel_ww' in _cf.app_kann(st) and _kern.feld_passt('heizkessel.ww_laedt', self._antworten_jetzt(S, _d(st.get('kennwerte')), st))
        except Exception:   # noqa: BLE001
            return False

    def _an_rollen(self):
        """Die Rollen, die heute ein Teil der Anlage traegt (Platz im Standort), nach Teil und Name; ohne entfallene."""
        KAT, S = self._an['KAT'], self._an['S']
        K, PL = KAT['eintraege'], KAT.get('plaetze') or {}
        from . import kern as _kern
        # ein Schaltweg, der hier gar nicht belegt ist, kommt ueber "Neu konfigurieren" dazu (dort steht er erst auf "nur planen", bis seine Probe bestanden ist)
        belegt = {e.get('adapter') for k, e in K.items() if isinstance(e, dict) and S['wahl'].get(k)}
        R = [k for k, e in K.items() if isinstance(e, dict) and e.get('gruppe') == 'rolle' and e.get('platz') in S['plaetze'] and not e.get('entfaellt')
             and not (k == _kern.PREIS_ROLLE and S['wahl'].get(k) == _kern.preis_fest_eid())   # PREIS_ZEITEN_V1: fester Preis mit Uhrzeiten hat keinen Sensor, er steht unter Stromvertrag
             and not (_kern.PROGNOSE_WAHL and k in _kern.DACH_PROGNOSE)   # PROGNOSE_WAHL_V1: die wechselt als Ganzes, unter "Solar-Prognose"
             and (_kern.einzeln_zeigen(KAT, k, S['wahl'], self._an.get('pv')) or k in self._an.get('davor', ()))   # PV_KLAR_V1
             and (k != 'heizkessel.ww_laedt' or self._an.get('ww_kessel') or S['wahl'].get(k))   # LADEWEG_V2: nur, wo der Kessel einen Warmwasserspeicher l\u00e4dt
             and (e.get('adapter') is None or e['adapter'] in belegt)]
        teil = lambda k: str((PL.get(K[k]['platz']) or {}).get('text') or K[k]['platz'])
        return sorted(R, key=lambda k: (teil(k).lower(), _kern.anzeige(KAT, k).lower())), teil

    async def async_step_anlage_wert(self, user_input=None):
        from . import config_flow as _cf, kern as _kern
        if self._an is None:
            r = await self._anlage_laden()
            if r is not None:
                return r
        R, _teil = self._an_rollen()
        W, Z, KAT = self._an['S']['wahl'], self._an['Z'], self._an['KAT']
        if user_input is not None and user_input.get(ANLAGE_WAHL) in R:
            self._an_rolle, self._an_weich, self._an_nur = user_input[ANLAGE_WAHL], None, None
            return await self.async_step_anlage_entity()
        def jetzt(k):
            w = W.get(k)
            zu = _kern.preis_teile(self._an['formen'].get(k))[0] if k == _kern.PREIS_ROLLE else None   # BOERSE_V1
            L = [_cf._wert_satz(Z, x) for x in (w if isinstance(w, list) else [w]) if x]   # LISTE_KURZ_V1 (23.12.2026): ohne Kennung (die zeigt die naechste Seite), der Teil steht schon im Messwert
            return ', '.join(L[:3]) + (' und %d weitere' % (len(L) - 3) if len(L) > 3 else '') + (' plus %s ct' % _kern._zahl_text(zu) if zu is not None else '') if L else 'nicht zugeordnet'
        opt = [selector.SelectOptionDict(value=k, label='%s \u2013 %s' % (_kern.anzeige(KAT, k), jetzt(k))) for k in sorted(R, key=lambda k: _kern.anzeige(KAT, k).lower())]
        return self.async_show_form(step_id='anlage_wert', errors={} if user_input is None else {ANLAGE_WAHL: 'waehlen'}, data_schema=vol.Schema({vol.Optional(ANLAGE_WAHL): selector.SelectSelector(
            selector.SelectSelectorConfig(options=opt, mode=selector.SelectSelectorMode.DROPDOWN))}))

    async def async_step_anlage_entity(self, user_input=None):
        """Die Entity der gewaehlten Rolle: Vorschlaege wie die Einrichtung (Rang, Live-Wert), Suche ueber alle; jeder Wert geprueft (kern.feld_befund):
        hart nie, weich einmal zeigen -- dasselbe noch einmal heisst ja. Gleich geblieben: nichts. Sonst Motor aktion rollen (ohne Neustart)."""
        from . import config_flow as _cf, kern as _kern, rekonf as _rk
        r = await self._an_suchen()
        if r is not None:
            return r
        k = self._an_rolle
        Z, KAT, V, S = self._an['Z'], self._an['KAT'], self._an['V'], self._an['S']
        e = KAT['eintraege'][k]
        liste = bool(e.get('liste'))
        mehr = liste or (_kern.NORM_WAHL and k in _kern.NORM_SUMME)   # ROLLEN_NORM_V1: mehrere Wechselrichter, wie in der Einrichtung
        paar = _kern.NORM_WAHL and k in _kern.NORM_PAAR
        alt, alt_minus = S['wahl'].get(k), (S.get('minus') or {}).get(k)
        ent, form, minus, halb = None, None, None, None
        fehler, befund = {}, ''
        leerbar = bool(alt) and self._an['rolle_leer'] and not e.get('pflicht') and not e.get('adapter')   # FELD_LEER_V1 (26.12.2026, Nutzer: "ich kann nicht das Feld leer bekommen"): ein freiwilliger Messwert
        offen = leerbar or not alt and not e.get('pflicht')   # ein neuer freiwilliger Messwert: was schon dasteht, laesst sich wieder wegnehmen
        self._an_pflicht = set() if offen else {'wert'}   # was sich nicht leeren laesst, sagt es am Feld
        bel = self._an['belegt'](k)   # ZWEI_SCHREIBER_V1: was die App schon woanders stellt (Griff der Waermepumpe, Relais eines Geraets)
        if user_input is not None:
            eig_ = {x: z for x, z in Z.items() if x == _kern.EIGENER_PREIS}   # PREIS_GLEICH_V1: eben geholt
            Z = _cf.zustaende(self.hass) or Z   # SOLL6: der Wert JETZT, nicht der beim Oeffnen
            if eig_ and not ((Z.get(_kern.EIGENER_PREIS) or {}).get('attributes') or {}).get('reihe'):
                Z = dict(Z, **eig_)
            self._an['Z'] = Z
        if k == _kern.PREIS_ROLLE and _kern.BOERSE_FRAGE:   # BOERSE_APP_V1: auch der eigene Boersenpreis der App steht zur Wahl
            if getattr(self, '_an_boerse', None) is None:
                self._an_boerse = await _cf.boerse_dazu(self.hass) or {}
            if self._an_boerse:
                Z = self._an['Z'] = dict(Z, **{_kern.BOERSE_EID: self._an_boerse})
        if user_input is not None:
            w = user_input.get('wert')
            zus = w if k in _kern.AKKU_HALB and isinstance(w, str) and '+' in w else None   # AKKU_MEHRERE_V1: mehrere Akkus in einem
            w = w.split('+') if zus else w
            el = [x for x in (w if isinstance(w, list) else [w]) if x not in (None, '')]
            w = el if liste or len(el) > 1 else (el[0] if el else None)
            minus = (user_input.get('minus') or None) if paar else None
            el = el + ([minus] if minus and el else [])
            halbe = set(_kern.AKKU_HALB) if k in _kern.AKKU_HALB else set()   # AKKU_RICHTUNG_V1: Laden und Entladen duerfen aus einem Wert kommen
            andere = {x for r_, v_ in S['wahl'].items() if r_ != k and not (r_ in halbe and r_ in _kern.akku_halb_heute(KAT, self._an['formen'])) and not (KAT['eintraege'].get(r_) or {}).get('liste') for x in (v_ if isinstance(v_, list) else [v_]) if x}
            if not el and leerbar:
                if self._an_weich == (k, 'leer'):
                    return await self._rolle_leeren(k)
                self._an_weich = (k, 'leer')
                fehler['base'], befund = 'anlage_weich', '- Das Feld ist leer. Dann liest die App diesen Wert nicht mehr und rechnet ohne ihn.'
            elif not el:
                fehler['base'] = 'anlage_leer'
            elif any(not isinstance(x, str) or len(x) > 255 or not _cf._EID.fullmatch(x) or x not in Z for x in el):
                fehler['base'] = 'unbekannt'
            elif (not liste and any(x in andere and not _cf.preis_paar(k, x, {r_: v_ for r_, v_ in S['wahl'].items() if r_ != k}) for x in el)) or len(set(el)) != len(el):
                fehler['base'] = 'doppelt'
                wo_ = next((r_ for r_, v_ in S['wahl'].items() if r_ != k and not (KAT['eintraege'].get(r_) or {}).get('liste') and set(el) & set(v_ if isinstance(v_, list) else [v_])), None)
                if wo_ is not None:   # DOPPELT_WO_V1: das andere Feld beim Namen nennen
                    fehler['base'], befund = 'anlage_hart', '- schon gew\u00e4hlt bei \u201e%s\u201c. \u00c4ndere zuerst dort, oder nimm hier einen anderen' % _kern.anzeige(KAT, wo_)
            elif zus:
                self._an_akku = zus
                return await self.async_step_anlage_akku()
            elif halbe and self._an['norm'] and len(el) == 1 and self._an_nur != (k, w) and (not _cf._akku_teil(Z, w, True) or _cf._im_minus(Z, w) or w == (_kern.akku_halb_plus(self._an['formen']) or (None,))[0]):
                self._an_akku = w
                return await self.async_step_anlage_akku()
            else:
                bef = _cf.befund(KAT, k, el if len(el) > 1 else w, Z, self._an['kann'])
                ent, form, fe = _kern.rollen_form(KAT, Z, k, w, minus)   # ROLLEN_NORM_V1: kW, Wh, Hz, Summe, Bezug - Einspeisung, Preisreihe in fremder Form
                bef += [('fehlt', None, t) for t in fe]
                if form is not None and not self._an['norm'] and not fe:   # eine App vor MOTOR_V33 speicherte den Wert ohne Umrechnung (kW als W)
                    bef.append(('fehlt', None, 'daf\u00fcr muss die App umrechnen. Bitte zuerst die App aktualisieren' if self._an['da'] else 'die App antwortet gerade nicht. Bitte in einer Minute noch einmal'))
                hart = [_cf.mit_name(Z, x, _kern.griff_doppelt(x, p)) for x, p in bel.items() if x in el] + [t for art, _x, t in bef if art in _kern.FELD_HART]
                gilt_ = set(_rk.liste(alt)) | {alt_minus}   # FREMD_WORT_V1: was hier schon gilt, fragt niemand noch einmal
                weich = [t for art, x_, t in bef if art in _kern.FELD_WEICH and not (art == 'anders' and x_ in gilt_)]
                if k == 'pv.w' or k in _kern.AKKU_HALB:
                    weich += self._akku_doppelt({k: w})
                weich += [x[-1] for x in _cf.reihe_falsch(KAT, Z, dict(S['wahl'], **{k: w}), (k,))]   # FUEHLER_REIHE_V1
                weich += [x[-1] for x in (_cf.ausgang_gleich(KAT, Z, self._an['G'], dict(S['wahl'], **{k: w}), None, (k,)),) if x]   # PV_KLAR_V1
                p_ = _cf.netz_paar(Z, el[0]) if paar and len(el) == 1 else None   # NETZ_HALB_V1 (22.12.2026, Klickprobe): nur der Bezug -- die App s\u00e4he nie einen \u00dcberschuss
                if p_:
                    bezug = p_[0] == el[0]
                    halb = p_[1] if bezug else None
                    weich.append('das ist nur %s. %s' % (('der Bezug', 'Die Einspeisung steht jetzt darunter \u2013 ohne sie sieht die App keinen \u00dcberschuss') if bezug
                                                         else ('die Einspeisung', 'W\u00e4hle oben den Bezug: \u201e%s\u201c' % _cf._wert_satz(Z, p_[0]))))
                if hart:
                    fehler['base'], befund = 'anlage_hart', '\n'.join('- ' + _kern.klartext(KAT, t) for t in hart[:6])
                elif weich and self._an_weich != (k, json.dumps(w)):
                    self._an_weich = (k, json.dumps(w))
                    fehler['base'], befund = 'anlage_weich', '\n'.join('- ' + _kern.klartext(KAT, t) for t in weich[:6])
            if not fehler:
                L = _cf.zaehler_fragen(KAT, Z, k, el, [x for x in (alt if isinstance(alt, list) else [alt]) if _cf.zaehler_lage(Z, x) == 'offen'], self._an_tag)   # GESAMT_TAG_V1: wie in der Einrichtung
                if L:
                    self._an_zaehler = (w, L)
                    return await self.async_step_anlage_zaehler()
                if k == _kern.PREIS_ROLLE and _kern.BOERSE_FRAGE and form is not None and _kern.preis_lage(Z, ent) is not None:   # BOERSE_V1: dieselbe Frage wie in der Einrichtung, auch bei gleichem Sensor
                    self._an_preis = (w, ent, form, set())
                    return await self.async_step_anlage_preis()
                if _kern.RICHTUNG_FRAGE and k in _kern.RICHTUNG and not minus and self._an['norm']:   # RICHTUNG_V1: dieselbe Frage wie in der Einrichtung, auch bei gleichem Sensor
                    L = await self._richtung_lage(k, el)
                    if any(l['grund'] != 'evcc' or l['heute'] for l in L.values()):   # evcc zaehlt immer richtig herum
                        self._an_richtung = (w, ent, form, L)
                        return await self.async_step_anlage_richtung()
                if w == alt and minus == alt_minus:
                    return self._fertig('Nichts ge\u00e4ndert: %s ist schon so.' % _kern.anzeige(KAT, k))
                return await self._rollen_senden(k, w, ent, form)
        da_ = {c['entity'] for c in (V.get(k) or []) if isinstance(c, dict) and c.get('vorbelegbar', True) and c.get('entity')}
        ang = [c['entity'] for c in (V.get(k) or []) if isinstance(c, dict) and c.get('entity') in Z and c['entity'] not in bel]   # EIGENE_NIE_V2: was die App selbst meldet, steht nie in V
        ang = sorted(ang, key=lambda x: (-(x in da_), -_kern._naehe(Z, k, e, x)))[:_kern.ANGEBOT]   # NAEHER_VORN_V1
        for x in (alt if isinstance(alt, list) else [alt]):
            if x and x not in ang:
                ang.insert(0, x)
        vh_ = _vorher(self.hass).get(k)   # WERT_ZURUECK_V1: was hier vorher stand, steht vorn und sagt es
        vh_ = [x for x in (vh_ if isinstance(vh_, list) else [vh_]) if x and x in Z and x not in (alt if isinstance(alt, list) else [alt])]
        ang = vh_ + [x for x in ang if x not in vh_]
        if k == _kern.PREIS_ROLLE and _kern.BOERSE_EID in Z and _kern.BOERSE_EID not in ang:   # BOERSE_APP_V1
            ang.append(_kern.BOERSE_EID)
        vor = user_input.get('wert') if user_input is not None else alt
        if k in _kern.AKKU_HALB:   # AKKU_MEHRERE_V1: mehrere Akkus stehen als eine Zeile da
            vor = '+'.join(vor) if isinstance(vor, list) else vor
            zu_ = _cf.akku_mehrere(Z, self._an['G'], _cf.helfer_quellen(Z, {x: y for x, y in S['wahl'].items() if x not in _kern.AKKU_HALB}, 'akku', self._an['G']), S['wahl'].get('akku.soc'))
            ang = list(dict.fromkeys([x for x in (vor, zu_) if x and '+' in x] + ang))
        feld = selector.SelectSelector(selector.SelectSelectorConfig(options=[selector.SelectOptionDict(value=x, label=('Bis eben: ' if x in vh_ else '') + _cf.zusammen_label(Z, x)) for x in ang],
                                                                     multiple=mehr, custom_value=True, mode=selector.SelectSelectorMode.DROPDOWN))
        if mehr and vor and not isinstance(vor, list):
            vor = [vor]
        key = (vol.Optional if offen else vol.Required)('wert', description={'suggested_value': vor}) if vor else vol.Optional('wert')
        S_ = {key: feld}
        if paar:
            vm = (user_input.get('minus') or halb) if user_input is not None else alt_minus
            mo = [x for x in dict.fromkeys(([halb] if halb else []) + _cf.helfer_quellen(Z, S['wahl'], 'einsp') + ([alt_minus] if alt_minus else [])) if x in Z]
            S_[vol.Optional('minus', description={'suggested_value': vm}) if vm else vol.Optional('minus')] = selector.SelectSelector(selector.SelectSelectorConfig(
                options=[selector.SelectOptionDict(value=x, label=_cf._wahl_label(Z, x)) for x in mo], custom_value=True, mode=selector.SelectSelectorMode.DROPDOWN))
        h = e.get('hilfe') if isinstance(e.get('hilfe'), dict) else {}
        self.summe = {'wert'} if _kern.NORM_WAHL and k in _kern.NORM_SUMME else set()   # PV_KLAR_V1: mehrere Sensoren werden zusammengezaehlt, die Seite sagt es, sobald zwei gewaehlt sind
        self.frei = {'wert'} if offen else set()
        self.gleich_ok = bool(_cf.zaehler_fragen(KAT, Z, k, _rk.liste(alt), _rk.liste(alt)))   # PV_KLAR_V1: eingetragen ist ein Gesamtzaehler. Derselbe Sensor noch einmal macht daraus den Wert von heute, die Seite haelt das nicht auf
        if self.gleich_ok and not befund:
            befund = '- Eingetragen ist ein Gesamtz\u00e4hler, er z\u00e4hlt alles seit der Inbetriebnahme. Lass ihn stehen und tippe auf den Knopf unten: Die Einrichtung macht daraus den Wert von heute'
        return self.async_show_form(step_id='anlage_entity', data_schema=vol.Schema(S_), errors=fehler, description_placeholders={
            'rolle': _kern.anzeige(KAT, k), 'erwartet': erwartet_text(e.get('einheit'), h.get('beispiel'), _kern.hilfe_dazu(KAT, k)), 'befund': befund})


    async def async_step_anlage_zaehler(self, user_input=None):
        """GESAMT_TAG_V1 (27.12.2026): ein Gesamtzaehler, wo der Wert von heute gebraucht wird -- wie in der Einrichtung bildet ein Helfer den Tageswert."""
        from . import config_flow as _cf, helfer as _helfer, kern as _kern
        k, KAT, Z = self._an_rolle, self._an['KAT'], self._an['Z']
        w, L = self._an_zaehler
        fehler, ph = {}, {'fehler': ''}
        if user_input is not None:
            fehler = {n: 'waehlen' for n in (_cf.zaehler_feld(Z, L, x) for x, _l in L) if user_input.get(n) not in ('gesamt', 'tag')}
            if not fehler:
                try:
                    N = await _cf.zaehler_bilden(self.hass, Z, k, L, user_input)
                except _helfer.HelferFehler as x:
                    fehler['base'] = 'helfer'; ph['fehler'] = str(x)[:200]
                else:
                    self._an_tag |= {x for x, _l in L if x not in N} | set(N.values())
                    self._an_weich = None
                    w = [N.get(x, x) for x in w] if isinstance(w, list) else N.get(w, w)
                    self._an['Z'] = _cf.zustaende(self.hass) or Z
                    ent, form, fe = _kern.rollen_form(KAT, self._an['Z'], k, w, None)
                    if not fe:
                        if w == self._an['S']['wahl'].get(k):
                            return self._fertig('Nichts ge\u00e4ndert: %s ist schon so.' % _kern.anzeige(KAT, k))
                        return await self._rollen_senden(k, w, ent, form)
                    fehler['base'] = 'helfer'; ph['fehler'] = str(fe[0])[:200]
        return self.async_show_form(step_id='anlage_zaehler', data_schema=mit_eingabe(vol.Schema(_cf.zaehler_schema(Z, L)), fehler, user_input), errors=fehler,
                                    description_placeholders=dict(ph, werte=_cf.zaehler_text(KAT, Z, k, L)))

    async def async_step_anlage_preis(self, user_input=None):
        """BOERSE_V1 (22.12.2026): Endpreis oder nur Boerse, und was je kWh dazukommt -- wie in der Einrichtung, belegt mit dem, was heute gilt."""
        from . import config_flow as _cf, kern as _kern
        w, eid, form, ok = self._an_preis
        Z, alt = self._an['Z'], self._an['formen'].get(_kern.PREIS_ROLLE)
        alt = alt if isinstance(alt, dict) and alt.get('quelle') == eid else None
        lage, fehler, vor = _kern.preis_lage(Z, eid), {}, _cf.mwst_vor(self.hass)
        if user_input is not None:
            _art, zusatz, fehler = _cf.preis_weiter(lage, eid, user_input, ok, vor)
            fehler = {n: 'zahl' if t == 'bereich' else t for n, t in fehler.items()}
            if not fehler:
                form = dict(form, **zusatz)
                if form == alt:
                    return self._fertig('Nichts ge\u00e4ndert.')
                return await self._rollen_senden(_kern.PREIS_ROLLE, w, eid, form)
        return self.async_show_form(step_id='anlage_preis_app' if lage.get('app') else 'anlage_preis', data_schema=mit_eingabe(vol.Schema(_cf.preis_schema(lage, alt, vor)), fehler, user_input), errors=fehler,
                                    description_placeholders=_cf.preis_platzhalter(Z, eid, lage, user_input, vor))

    async_step_anlage_preis_app = async_step_anlage_preis   # BOERSE_APP_V1: dieselbe Seite, eigener Text

    async def _richtung_lage(self, k, q):
        """RICHTUNG_V1: {(k, entity): Lage} -- bei einem Sensor, der schon da war, steht vorgewaehlt, was heute gilt, sonst, was der Verlauf oder der Wert jetzt sagt."""
        from . import config_flow as _cf, kern as _kern
        Z, S = self._an['Z'], self._an['S']
        el = lambda x: _kern.richtung_quellen(S['wahl'].get(x)) if not (S.get('minus') or {}).get(x) else []
        pv, P, alt, dreh = q if k == 'pv.w' else el('pv.w'), set(S['plaetze']), el(k), _kern.richtung_heute(self._an['formen']).get(k) or ()
        akku = bool(P & {'hausakku', 'zusatzakku'})
        V = await _cf.richtung_lesen(self.hass, Z, q if k == 'netz.w' else [], pv, akku)
        return {(k, e): _kern.richtung_lage(Z, k, e, pv, V.get((k, e)), bool(P & {'pv', 'hausakku', 'zusatzakku', 'pv_zusatzakku'}), akku, e in dreh if e in alt else None) for e in q}

    def _akku_doppelt(self, neu):
        """AKKU_DOPPELT_V1: [Satz], wenn mit dieser Wahl die PV-Leistung den Akku schon enthaelt und Laden oder Entladen noch einmal dazukommt."""
        from . import config_flow as _cf, kern as _kern
        W, F = self._an['S']['wahl'], self._an['formen']
        x = _kern.akku_doppelt(self._an['KAT'], self._an['Z'], self._an['V'], self._an.get('G'), dict(W, **neu), F.get('pv.w') if 'pv.w' not in neu else None)
        return [_kern.AKKU_DOPPELT % _cf._wert_satz(self._an['Z'], x)] if x else []

    async def async_step_anlage_akku(self, user_input=None):
        """AKKU_RICHTUNG_V1 (22.12.2026): der Name des Sensors sagt nicht, ob er nur Laden (oder nur Entladen) zeigt. Zeigt er beides, kommen beide Werte aus ihm; sonst hielte die App
        das Laden fuer Verbrauch im Haus."""
        from . import config_flow as _cf, kern as _kern
        from . import rekonf as _rk
        k, w = self._an_rolle, self._an_akku
        Z, KAT, S, NM = self._an['Z'], self._an['KAT'], self._an['S'], self._an['formen']
        heute = _kern.akku_halb_plus(NM) or (None, None)
        L = w.split('+')   # AKKU_MEHRERE_V1
        fehler, text = {}, ''
        if user_input is not None:
            a = user_input.get('plus')
            if a == 'nur' and _cf._im_minus(Z, w):
                fehler['base'], text = 'anlage_hart', '- Der Wert steht gerade im Minus. Er zeigt also Laden und Entladen.'
            elif a == 'nur':
                self._an_nur = (k, w)
                return await self.async_step_anlage_entity({'wert': w})
            elif a not in ('laden', 'entladen'):
                fehler['plus'] = 'waehlen'
            else:
                form = _kern.akku_halb(KAT, w, a)
                z = {x: dict(Z.get(x) or {}, state=str(abs(_cf._wert_zahl(Z, x)))) if _cf._wert_zahl(Z, x) else Z.get(x) for x in L}   # ein Minus ist hier kein Fehler
                bef = _cf.befund(KAT, k, L, dict(Z, **z), self._an['kann'])
                hart = [t for art, _x, t in bef if art in _kern.FELD_HART]
                gilt_ = {x for r_ in _kern.AKKU_HALB for x in _rk.liste(S['wahl'].get(r_))}   # FREMD_WORT_V1
                weich = [t for art, x_, t in bef if art in _kern.FELD_WEICH and not (art == 'anders' and x_ in gilt_)] + self._akku_doppelt({k: w})
                if hart or (weich and self._an_weich != (k, json.dumps([w, a]))):
                    self._an_weich = (k, json.dumps([w, a]))
                    fehler['base'], text = ('anlage_hart' if hart else 'anlage_weich'), '\n'.join('- ' + _kern.klartext(KAT, t) for t in (hart or weich)[:6])
                elif heute == (w, a):
                    return self._fertig('Nichts ge\u00e4ndert: %s ist schon so.' % _kern.anzeige(KAT, k))
                else:
                    return await self._rollen_senden(k, w, L[0], form)
        elif heute[0] == w:
            vor = heute[1]
        else:
            vor = set((await _cf.plus_lesen(self.hass, Z, L, S['wahl'].get('akku.soc'))).values()) if not w.startswith('sensor.evcc_') else {'entladen'}
            vor = next(iter(vor)) if len(vor) == 1 else None
        if user_input is not None:
            vor = user_input.get('plus')
        nur = 'nur das Laden' if k == _kern.AKKU_HALB[0] else 'nur das Entladen'
        return self.async_show_form(step_id='anlage_akku', data_schema=vol.Schema({(vol.Required('plus', default=vor) if vor else vol.Optional('plus')): selector.SelectSelector(selector.SelectSelectorConfig(
            options=[selector.SelectOptionDict(value=x, label=n) for x, n in (('laden', 'Beides: Plus = Akku l\u00e4dt, Minus = Akku gibt Strom ab'), ('entladen', 'Beides: Plus = Akku gibt Strom ab, Minus = Akku l\u00e4dt'),
                                                                              ('nur', 'Er zeigt %s und wird nie negativ' % nur)) if x != 'nur' or len(L) == 1], mode=selector.SelectSelectorMode.LIST))}),
            errors=fehler, description_placeholders={'sensor': _cf.zusammen_label(Z, w), 'befund': text})

    async def async_step_anlage_richtung(self, user_input=None):
        """RICHTUNG_V1 (22.12.2026): was Plus heisst -- wie in der Einrichtung. Gleicher Sensor und gleiche Antwort: nichts."""
        from . import config_flow as _cf, kern as _kern
        w, ent, form, L = self._an_richtung
        k, q = next(iter(L))[0], [e for _k, e in L]
        if user_input is not None and all(user_input.get(_cf.richtung_feld(L, x)) for x in L):
            D, war = _cf.richtung_antwort(L, user_input), _kern.richtung_heute(self._an['formen']).get(k) or ()
            um = [e for e in q if D[(k, e)]['um']]
            if set(_kern.richtung_quellen(self._an['S']['wahl'].get(k))) == set(q) and set(um) == set(war) and not (self._an['S'].get('minus') or {}).get(k):
                return self._fertig('Nichts ge\u00e4ndert: %s ist schon so.' % _kern.anzeige(self._an['KAT'], k))
            form = _kern.richtung_form(form or {'quelle': ent}, q, um, q if war else ()) if um or war else form   # was der alte Sensor gedreht hat, gilt nie still fuer den neuen
            return await self._rollen_senden(k, w, ent, form)
        return self.async_show_form(step_id='anlage_richtung', data_schema=mit_eingabe(vol.Schema(_cf.richtung_schema(L)), user_input is not None, user_input),
                                    errors={_cf.richtung_feld(L, x): 'waehlen' for x in L if not user_input.get(_cf.richtung_feld(L, x))} if user_input is not None else {},
                                    description_placeholders={'werte': _cf.richtung_saetze(self._an['Z'], L)})

    async def _rollen_senden(self, k, w, ent=None, form=None, angehalten=False):
        """Motor aktion rollen; UEBERNOMMEN_V1: schalten Geraete gerade selbst (409 mit stellwege), haelt die Einrichtung sie dafuer kurz an."""
        from . import config_flow as _cf, kern as _kern
        Z, KAT = self._an['Z'], self._an['KAT']
        zn = _kern.preis_zonen_heute(self._an['formen']) if k == _kern.PREIS_ROLLE else (None, [])
        if zn[1] and not zn[0] and isinstance(ent or w, str):   # PREIS_ZEITEN_V1: das zeitvariable Netzentgelt bleibt, wenn der Sensor wechselt
            ent = ent or w
            form = dict(form or {'reihe': 'preis', 'quelle': ent}, zonen=zn[1])
        beide = form is not None and set(form) == set(_kern.AKKU_HALB)   # AKKU_RICHTUNG_V1: Laden und Entladen aus einem Wert, in einem Auftrag
        alt_ = lambda x: 'Dieser Wert zeigt Laden und Entladen in einem. Das kann die App erst in einer neueren Fassung lesen. Bitte zuerst die App aktualisieren' if beide and any(w_ in str(x) for w_ in ('zwei Messwerte', 'Entity zweimal')) else x
        try:
            res = await motor_befehl(self.hass, PFAD_STANDORT, dict({'aktion': 'rollen', 'rollen': {r: ent for r in form} if beide else {k: w if form is None else ent}, 'von': await self._von()}, **({'normierung': form if beide else {k: form}} if form is not None else {})))
        except HomeAssistantError as x:
            return self._nein(str(alt_(x)) + await self._geht_weiter())
        if res.get('ok') is False:
            if KONFIG_VOLL and res.get('stellwege') and not angehalten:
                return await self._anhalten(res) or await self._rollen_senden(k, w, ent, form, True)
            return self._nein(str(alt_(res.get('grund') or res.get('befund') or res.get('fehler'))) + await self._geht_weiter())
        lauf_ = await self._geht_weiter()
        if self._an['S']['wahl'].get(k) not in (None, w):   # WERT_ZURUECK_V1
            _vorher(self.hass)[k] = self._an['S']['wahl'][k]
        gerade_merken(self.hass, k, w, self._an_roh.get(k), form is not None)   # PV_KLAR_V1
        if beide:
            return self._fertig('\u2705 Ge\u00e4ndert: Laden und Entladen des Hausakkus liest die App jetzt aus %s. Plus hei\u00dft: Der Akku %s.\nDer Plan rechnet ab seiner n\u00e4chsten Runde damit (wenige Minuten), ohne Neustart.' % (
                _cf.zusammen_label(Z, _kern.akku_halb_plus(form)[0]), 'l\u00e4dt' if _kern.akku_halb_plus(form)[1] == 'laden' else 'gibt Strom ab') + lauf_, dazu=self._helfer_frei(_kern.AKKU_HALB, w))
        return self._fertig('\u2705 Ge\u00e4ndert: %s ist jetzt %s.\nDer Plan rechnet ab seiner n\u00e4chsten Runde damit (wenige Minuten), ohne Neustart. '
                            'Bitte in der Anzeige kurz pr\u00fcfen, ob der Wert stimmt (auch das Vorzeichen).%s' % (
            _kern.anzeige(KAT, k), ', '.join(_cf._wahl_label(Z, x) for x in (w if isinstance(w, list) else [w])), '' if form is None else
            ' Umgedreht wird automatisch.' if form.get('umkehren') is True or form.get('gedreht') else '\n' + _kern.preis_text(_kern.preis_lage(Z, ent), 'boerse', form) if 'aufschlag_ct_kwh' in form else '' if form.get('umkehren') is False else ' Umgerechnet wird automatisch.') + lauf_, [x for x in (w if isinstance(w, list) else [w]) if x], self._helfer_frei((k,), w))

    async def _rolle_leeren(self, k, angehalten=False):
        """FELD_LEER_V1: dieser Messwert hat danach keine Entity mehr (Motor aktion rollen, leer). Kommen Laden und Entladen aus einem Wert, gehen beide."""
        from . import kern as _kern
        KAT, NM = self._an['KAT'], self._an['formen']
        L = list(_kern.AKKU_HALB) if k in _kern.AKKU_HALB and _kern.akku_halb_plus(NM) else [k]
        try:
            res = await motor_befehl(self.hass, PFAD_STANDORT, {'aktion': 'rollen', 'rollen': {}, 'leer': L, 'von': await self._von()})
        except HomeAssistantError as x:
            return self._nein(str(x) + await self._geht_weiter())
        if res.get('ok') is False:
            if KONFIG_VOLL and res.get('stellwege') and not angehalten:
                return await self._anhalten(res) or await self._rolle_leeren(k, True)
            return self._nein(('%s l\u00e4sst sich hier nicht leeren, die App braucht den Wert. Du kannst einen anderen Sensor w\u00e4hlen. Nichts ge\u00e4ndert.' % _kern.anzeige(KAT, k) if res.get('befund')
                               else str(res.get('grund') or res.get('fehler'))) + await self._geht_weiter())
        if self._an['S']['wahl'].get(k):   # WERT_ZURUECK_V1
            _vorher(self.hass)[k] = self._an['S']['wahl'][k]
        gerade_merken(self.hass, k, None, self._an_roh.get(k))   # PV_KLAR_V1
        return self._fertig('\u2705 Ge\u00e4ndert: %s ist jetzt leer.\nDer Plan rechnet ab seiner n\u00e4chsten Runde ohne diesen Wert (wenige Minuten), ohne Neustart.%s' % (' und '.join(_kern.anzeige(KAT, x) for x in L), await self._geht_weiter()), [] if len(L) == 1 else None, self._helfer_frei(L, None))

    # ---------------------------------------------------------------- UEBERNOMMEN_V1: fuer eine Aenderung kurz anhalten, danach von selbst wieder ein
    async def _anhalten(self, res):
        """Die Geraete, die gerade schalten (Motor 409: stellwege, namen), fuer diese Aenderung anhalten; zuerst gemerkt, dann ausgeschaltet. -> None oder der Abbruch (dann laeuft alles wieder)."""
        nm = await self._namen()
        mn = res.get('namen') if isinstance(res.get('namen'), dict) else {}
        L = {str(sw): nm.get(sw) or mn.get(sw) or 'Ger\u00e4t %d' % (i + 1) for i, sw in enumerate(res['stellwege'])}   # nie die Kennung (Zweitpruefer SOLL 4)
        self._hielt = list(dict.fromkeys([*(getattr(self, '_hielt', None) or ()), *L]))
        await ue.anhalten(self.hass, L)
        for sw, n in L.items():
            try:
                r = await self._befehl(PFAD_SCHARF, {'stellweg': sw, 'scharf': False, 'von': 'Einrichtung'})
                g = r.get('grund') if r.get('ok') is False else None
            except HomeAssistantError as x:
                g = str(x)
            if g is not None:
                return self._nein('%s l\u00e4sst sich gerade nicht anhalten (%s). Nichts ge\u00e4ndert.%s' % (n, g, await self._geht_weiter()))
        return None

    async def _geht_weiter(self, test_steht_da=False):
        """Die Aenderung ist durch oder gescheitert: wieder einschalten, sobald die App so weit ist (ohne Neustart sofort) -> der Satz dazu oder ''. test_steht_da: was auf seinen Schalt-Test
        wartet, nennt schon der Text davor."""
        k = self._k()
        await ue.weiter(self.hass, k)
        P = ue.pause(await ue.lesen(self.hass), _d(_d(k.data if k is not None else None).get('schutz')).get('stellwege'))
        L = list(dict.fromkeys([*(getattr(self, '_hielt', None) or ()), *(sw for sw, p in P.items() if not p.get('grund'))]))   # auch, was vom letzten Mal noch aus ist
        if not L:
            return ''
        nein = ['%s (%s)' % (P[sw]['name'], P[sw]['grund']) for sw in L if (P.get(sw) or {}).get('grund') not in (None, ue.ERST_TESTEN if test_steht_da else None)]
        test = [sw for sw in L if (P.get(sw) or {}).get('grund') == ue.ERST_TESTEN]
        st = await standort_holen(self.hass)   # was jetzt gilt, auch nach dem Zuruecknehmen oder einem Fehler
        falsch = {sw: x for sw in L if (x := griff_passt_nicht(self.hass, st, sw)) and not griff_fehlt(self.hass, st, sw)}   # fehlt nur ein Kontakt, wartet _wieder_an auf ihn
        nein += ['%s (%s)' % (P[sw]['name'], falsch[sw]) for sw in L if sw in falsch and sw in P and not P[sw].get('grund')]
        spaet = [P[sw]['name'] for sw in L if sw in P and not P[sw].get('grund') and sw not in falsch]
        return (' Die Automatiken laufen wieder.' if not nein and not spaet and not test else '') + ('\n\u26a0\ufe0f Noch aus: %s.' % ', '.join(nein) if nein else '') \
            + ('\nKurz angehalten: %s. %s' % (', '.join(spaet), 'Die App schaltet sie gleich von selbst wieder ein.' if ue.WIEDER_AN else ue.AUS_GELASSEN + '.') if spaet else '')

    async def _namen(self):
        """Stellweg -> Name des Geraets (wie die Geraete-Liste)."""
        k = self._k()
        st = await standort_holen(self.hass)
        try:
            L = geraete_wahl(k.data if k is not None else {}, st if st.get('ok') else {})
        except Exception:   # noqa: BLE001
            L = []
        return {x['stellweg']: x['name'] for x in L if isinstance(x, dict) and x.get('stellweg')}

    # ---------------------------------------------------------------- PROGNOSE_WAHL_V1: woher die Solar-Prognose kommt, und die Module dazu
    async def async_step_anlage_prognose(self, user_input=None):
        """PROGNOSE_WAHL_V1 (22.12.2026): dieselbe Frage wie in der Einrichtung, vorgew\u00e4hlt ist, was heute gilt."""
        from . import config_flow as _cf, kern as _kern
        if self._an is None:
            r = await self._anlage_laden()
            if r is not None:
                return r
        S, KAT = self._an['S'], self._an['KAT']
        KU = _kern.DACH_PROGNOSE[0]
        if getattr(self, '_pro', None) is None:
            if 'pv' not in S['plaetze']:
                return self._fertig('Zu deiner Anlage geh\u00f6rt noch keine Photovoltaik (PV). Du erg\u00e4nzt sie in der Einrichtung unter \u201eTeil hinzuf\u00fcgen oder \u00e4ndern\u201c.')
            st = await standort_holen(self.hass)
            if not st.get('ok') or not isinstance(st.get('kennwerte'), dict) or not st.get('rolle_leer'):   # eine App vor MOTOR_V40 mischte die Tageswerte der alten Quelle mit der neuen
                return self._nein(st.get('grund') or 'Daf\u00fcr ist deine App zu alt oder gerade nicht erreichbar. Bitte die App aktualisieren oder gleich noch einmal versuchen.')
            self._pro_heute = {k: S['wahl'].get(k) for k in _kern.DACH_PROGNOSE if S['wahl'].get(k)}
            self._pro_ok = set()
            r = await self._an_suchen(True)
            if r is not None:
                return r
            vor = {f['rolle']: f.get('vorbelegung') for f in self._an['E'].get('fragen') or () if f.get('rolle') in _kern.DACH_PROGNOSE}
            vor.update({o['rolle']: o['entity'] for o in self._an['E'].get('ohne_frage') or () if o['rolle'] in _kern.DACH_PROGNOSE})
            self._pro = await _cf.prognose_lage(self.hass, KAT, self._an['Z'], self._an['G'], vor, self._pro_heute, self._an['formen'].get(KU), st['kennwerte'].get('pv') or {})
        L, fehler, saetze = self._pro, {}, []
        if user_input is not None:
            x, fehler, saetze = _cf.prognose_weiter(KAT, _cf.zustaende(self.hass) if user_input.get(_cf.PROGNOSE_ANDERE) else self._an['Z'], self._an['G'], L, user_input, self._pro_ok)
            if not fehler:
                if x['art'] == 'app':
                    st = await standort_holen(self.hass)
                    if self._pv_da(st) and _kern.dach_lesen(KAT, st['kennwerte'].get('pv')):   # PV_JE_FLAECHE_V1: die Flaechen stehen schon da und haben ihre eigene Seite
                        if x.get('jetzt'):
                            return self._fertig('Nichts ge\u00e4ndert.')
                        return await self._prognose_senden(x, (await _cf._prognose_holen(self.hass, st['kennwerte']['pv']))['tage'])
                    return await self.async_step_anlage_dach()
                if x.get('jetzt'):
                    return self._fertig('Nichts ge\u00e4ndert.')
                return await self._prognose_senden(x)
        return self.async_show_form(step_id='anlage_prognose', data_schema=mit_eingabe(vol.Schema(_cf.prognose_schema(L)), fehler, user_input), errors=fehler,
                                    description_placeholders=_cf.prognose_platzhalter(L, saetze))

    async def _prognose_senden(self, x, tage=None, davor=''):
        """PROGNOSE_WAHL_V1: alle Prognose-Rollen auf einmal -- die der neuen Quelle, die \u00fcbrigen leer, nie zwei Quellen gemischt."""
        from . import config_flow as _cf, kern as _kern
        KU = _kern.DACH_PROGNOSE[0]
        R = {k: list(w) if isinstance(w, list) else w for k, w in x['rollen'].items() if w}
        leer = [k for k in _kern.DACH_PROGNOSE if k not in R and self._an['S']['wahl'].get(k)]
        auf = {'aktion': 'rollen', 'rollen': R, 'leer': leer, 'von': await self._von()}
        if x.get('form'):
            R[KU] = sorted(x['form']['summe'])[0] if x['form'].get('summe') else x['form'].get('quelle')
            auf['normierung'] = {KU: x['form']}
        try:
            res = await motor_befehl(self.hass, PFAD_STANDORT, auf)
        except HomeAssistantError as f:
            return self._nein('%s%s' % (davor, f))
        if res.get('ok') is False:
            return self._nein('%s%s' % (davor, res.get('grund') or res.get('befund') or res.get('fehler')))
        return self._fertig('\u2705 Ge\u00e4ndert. %s%s Der Plan rechnet ab seiner n\u00e4chsten Runde damit (wenige Minuten), ohne Neustart.' % (davor, _cf.prognose_satz(x, tage)))

    # ---------------------------------------------------------------- KONFIG_VOLL_V1: Angaben zum Haus (die Zahlen der Einrichtung, je einzeln)
    async def async_step_anlage_dach(self, user_input=None):
        """DACH_FRAGE_V1 (22.12.2026): die Modulflaechen der Einrichtung -- nur ohne Solar-Prognose in Home Assistant (sonst nimmt die App die)."""
        from . import config_flow as _cf, kern as _kern
        if self._an is None:
            r = await self._anlage_laden()
            if r is not None:
                return r
        S, KAT = self._an['S'], self._an['KAT']
        if getattr(self, '_dach', None) is None:
            if 'pv' not in S['plaetze']:
                return self._fertig('Zu deiner Anlage geh\u00f6rt noch keine Photovoltaik (PV). Du erg\u00e4nzt sie in der Einrichtung unter \u201eTeil hinzuf\u00fcgen oder \u00e4ndern\u201c.')
            if not _kern.PROGNOSE_WAHL and not _kern.dach_gefragt(KAT, {'pv': 'ja'}, S['wahl'], self._an['Z']):
                return self._fertig('Home Assistant hat schon eine Solar-Prognose, die App nimmt diese. Angaben zu den Modulen braucht es nicht.')
            st = await standort_holen(self.hass)
            if not st.get('ok') or not isinstance(st.get('kennwerte'), dict):
                return self._nein(st.get('grund') or 'Die App nennt die heutigen Angaben nicht. Bitte die App aktualisieren oder gleich noch einmal versuchen.')
            self._dach_kw = st['kennwerte'].get('pv') or {}
            self._dach_benannt = 'dach_name' in _cf.app_kann(st)   # DACH_NAME_V1
            self._dach, self._dach_i, self._dach_ok = _kern.dach_lesen(KAT, self._dach_kw), 0, set()
            self._wr = _kern.wr_lesen(KAT, self._dach_kw)   # PV_WR_V1: hier nicht gefragt, die Zuordnung bleibt an ihrer Flaeche
            self._dach_alt = _kern.dach_zahl(KAT, self._dach_kw)
        fehler = {}
        if user_input is not None:
            self._dach, self._dach_i, fertig, fehler = _cf.dach_weiter(KAT, self._dach, self._dach_i, user_input, self._dach_ok, self._dach_benannt)
            fehler = {n: 'zahl' if t == 'bereich' else t for n, t in fehler.items()}   # hier heisst 'bereich' etwas anderes
            if fertig:
                neu = self._dach_neu(KAT)
                ohne = _kern.PROGNOSE_WAHL and not self._dach and getattr(self, '_pro', None) is not None and self._pro_heute.get(_kern.DACH_PROGNOSE[0]) == _kern.PROGNOSE_APP
                wechsel = _kern.PROGNOSE_WAHL and getattr(self, '_pro', None) is not None and bool(self._dach) and self._pro_heute != {_kern.DACH_PROGNOSE[0]: _kern.PROGNOSE_APP}
                if not neu and not wechsel:
                    return self._fertig('Nichts ge\u00e4ndert.')
                if wechsel:   # PROGNOSE_WAHL_V1: erst die Flaechen, dann die Quelle -- umgekehrt gaebe es zwischendurch keine Prognose
                    if neu:
                        try:
                            res = await motor_befehl(self.hass, PFAD_STANDORT, {'aktion': 'kennwerte', 'kennwerte': {'pv': neu}, 'von': await self._von()})
                        except HomeAssistantError as x:
                            return self._nein(x)
                        if res.get('ok') is False:
                            return self._nein(res.get('grund') or res.get('befund') or res.get('fehler'))
                    tage = (await _cf._prognose_holen(self.hass, dict(self._dach_kw, **_kern.dach_kennwerte(KAT, self._dach, self._dach_alt))))['tage']
                    return await self._prognose_senden(next(x for x in self._pro['angebot'] if x['art'] == 'app'), tage, 'Module gespeichert. ' if neu else '')
                try:
                    res = await motor_befehl(self.hass, PFAD_STANDORT, {'aktion': 'kennwerte', 'kennwerte': {'pv': neu}, 'von': await self._von()})
                    if ohne and res.get('ok') is not False:   # PROGNOSE_WAHL_V1: ohne Module rechnet die App keine Prognose mehr, dann soll der Standort sie auch nicht nennen
                        res = await motor_befehl(self.hass, PFAD_STANDORT, {'aktion': 'rollen', 'rollen': {}, 'leer': [_kern.DACH_PROGNOSE[0]], 'von': await self._von()})
                except HomeAssistantError as x:
                    return self._nein(x)
                if res.get('ok') is False:
                    return self._nein(res.get('grund') or res.get('befund') or res.get('fehler'))
                L = _kern.dach_zeilen(self._dach)
                return self._fertig('\u2705 Gespeichert.\n%s\nDie App holt das Wetter dazu, die Prognose steht in wenigen Minuten im Plan.' % '\n'.join(L) if L
                                    else '\u2705 Gespeichert: keine Fl\u00e4chen mehr. ' + (_kern.DACH_LUECKE if not any(x['art'] == 'dash' for x in (getattr(self, '_pro', None) or {}).get('angebot') or ())
                                                                                        else 'Die App nimmt jetzt die Solar-Prognose aus dem Energie-Dashboard.'))
            if not fehler:
                user_input = None
        P_ = _cf.dach_platzhalter(KAT, self._dach, self._dach_i)
        return self.async_show_form(step_id='anlage_dach', data_schema=mit_eingabe(vol.Schema(_cf.dach_schema(KAT, self._dach, self._dach_i, self._dach_benannt)), fehler, user_input), errors=fehler,
                                    description_placeholders=dict(P_, bisher='\n\n'.join(x for x in (_cf.DACH_OHNE_BALKON if 'pv_zusatzakku' in S['plaetze'] else '', P_['bisher']) if x)))

    def _dach_neu(self, KAT):
        """was sich an Flaechen und Wechselrichtern gegen heute aendert -> {kennwert: Zahl, Text, '' oder 0 = gibt es nicht mehr}."""
        from . import kern as _kern
        K = dict(_kern.dach_kennwerte(KAT, self._dach), **_kern.wr_kennwerte(KAT, self._dach, self._wr))
        return dict({k: w for k, w in dict(_kern.dach_kennwerte(KAT, self._dach, self._dach_alt), **K).items() if self._dach_kw.get(k) != w}, **_kern.pv_reste(self._dach_kw, K))   # DACH_NAME_V1, PV_WR_V1

    # ---------------------------------------------------------------- PV_JE_FLAECHE_V1 (26.12.2026, Nutzer: alles je Flaeche gemeinsam): eine Flaeche oder ein Wechselrichter
    @staticmethod
    def _pv_da(st):
        """Hat das Haus eine PV, und kennt die App Wechselrichter je Flaeche?"""
        from . import config_flow as _cf
        return PV_JE_FLAECHE and st.get('ok') is True and 'pv_wr' in _cf.app_kann(st) and isinstance((st.get('kennwerte') or {}).get('pv'), dict)

    async def async_step_anlage_pv(self, user_input=None):
        """Was an der PV-Anlage: eine Flaeche (f1, f2, ...), eine neue (neu) oder ein Wechselrichter (w1, ...)."""
        from . import config_flow as _cf, kern as _kern
        if self._an is None:
            r = await self._anlage_laden()
            if r is not None:
                return r
        KAT = self._an['KAT']
        if getattr(self, '_pv', None) is None:
            st = await standort_holen(self.hass)
            if not self._pv_da(st):
                return self._nein(st.get('grund') or 'Das kann deine App noch nicht. Bitte zuerst die App aktualisieren.')
            r = await self._an_suchen()
            if r is not None:
                return r
            self._pv = self._dach_kw = st['kennwerte']['pv']
            self._dach_benannt, self._dach_ok = True, set()
            self._dach, self._wr, self._dach_alt = _kern.dach_lesen(KAT, self._pv), _kern.wr_lesen(KAT, self._pv), _kern.dach_zahl(KAT, self._pv)
            self._dach_mess = _cf.dach_mess_wahl(_cf.app_kann(st), KAT, self._an['Z'], self._an['G'], self._an['S']['wahl'])   # PV_SCHNEE_V1
            self._wr_mess = _cf.wr_mess_wahl(_cf.app_kann(st), KAT, self._an['Z'], self._an['G'], self._an['V'], self._an['S']['wahl'], 'hausakku' in self._an['S']['plaetze'], self._an['formen'], (st.get('pv_befund') or {}).get('akku_nicht'))   # HYBRID_PV_V1, AKKU_PRUEF_V1
            self._schnee = _kern.schnee_flaechen(st.get('pv_schnee'), self._pv, KAT)
        D, W = self._dach, self._wr
        O = [('f%d' % (i + 1), '%s \u2013 %s%s' % (_kern.dach_heisst(d, i + 1), _kern.dach_text(d), ', ' + _kern.wr_heisst(W, d['wr']) if d.get('wr') else '')) for i, d in enumerate(D)]
        O += ([('neu', 'Fl\u00e4che hinzuf\u00fcgen')] if len(D) < _kern.dach_max(KAT) else []) + [('w%d' % n, '%s \u2013 %s' % (_kern.wr_heisst(W, n), _kern.wr_text(W, D, n))) for n in W]
        x = (user_input or {}).get('was')
        if x in [a for a, _b in O]:
            if x.startswith('w'):
                self._wr_nr = int(x[1:])
                return await self.async_step_anlage_wr()
            self._dach_i = len(D) if x == 'neu' else int(x[1:]) - 1
            return await self.async_step_anlage_flaeche()
        return self.async_show_form(step_id='anlage_pv', data_schema=vol.Schema({vol.Optional('was'): selector.SelectSelector(selector.SelectSelectorConfig(
            options=[selector.SelectOptionDict(value=a, label=b) for a, b in O], mode=selector.SelectSelectorMode.LIST))}), errors={} if user_input is None else {'was': 'waehlen'})

    async def async_step_anlage_flaeche(self, user_input=None):
        """PV_JE_FLAECHE_V1: eine Modulflaeche samt ihrem Wechselrichter."""
        from . import config_flow as _cf, kern as _kern
        KAT, i, D = self._an['KAT'], self._dach_i, self._dach
        N, fehler = _cf.dach_namen(KAT, i + 1), {}
        if user_input is not None:
            if user_input.get(N['weg']) and i < len(D):
                self._dach = D[:i] + D[i + 1:]
                return await self._pv_senden()
            neu, j, _f, fehler = _cf.dach_weiter(KAT, D, i, user_input, self._dach_ok, True, self._wr, self._an['Z'] if self._dach_mess else None, (self._wr_mess or {}).get('sicher') or ())
            fehler = {n: 'zahl' if t == 'bereich' else t for n, t in fehler.items()}
            if not fehler:
                if j < i:   # nichts eingetragen: eine Flaeche faellt nur ueber "entfernen" weg, eine neue braucht ihre Zahlen
                    fehler = {N[t]: 'dach_fehlt' for t in _kern.DACH_TEILE}
                else:
                    self._dach = neu + D[i + 1:]   # dach_weiter endet mit dieser Flaeche
                    self._wr_nr = _cf.wr_offen(self._dach, self._wr)
                    return await self.async_step_anlage_wr() if self._wr_nr else await self._pv_senden()
        d = D[i] if i < len(D) else {}
        return self.async_show_form(step_id='anlage_flaeche', data_schema=mit_eingabe(vol.Schema(_cf.dach_schema(KAT, D, i, True, self._wr, True, self._dach_mess)), fehler, user_input), errors=fehler,
                                    description_placeholders={'name': _kern.dach_heisst(d, i + 1), 'messwert': _cf.DACH_MESS_HILFE if self._dach_mess else '', 'gemessen': ' '.join(x for x in (self._schnee.get(i, ''), self._wr_jetzt(d.get('wr'), i), '%s versorgt nur diese Fl\u00e4che. H\u00e4ngst du sie an einen anderen, f\u00e4llt er weg.' % _kern.wr_heisst(self._wr, d['wr']) if d.get('wr') in self._wr and [x.get('wr') for x in D].count(d['wr']) == 1 else '') if x)})

    def _wr_jetzt(self, nr, ohne=None):
        """PV_WR_V1: der Messwert eines Wechselrichters in einem Satz, '' ohne einen. Er gilt fuer alles, was an ihm haengt."""
        from . import config_flow as _cf, kern as _kern
        x = self._wr.get(nr) or {}
        L = _kern.dach_mess(x.get('mess'))
        w = _cf._wert_jetzt(self._an['Z'], L[0]) if len(L) == 1 else ''
        if len(L) > 1 or x.get('akku') == 1:   # HYBRID_PV_V1
            j = _kern.wr_leistung(self._an['KAT'], self._an['Z'], x, self._an['S']['wahl'], self._an['formen'])
            w_ = lambda v: '%s kW' % _kern._zahl_text(round(v / 1000, 1)) if abs(v) >= 1000 else '%d W' % (round(v, -1) or 0)
            if j is None:
                return ''
            if x.get('akku') == 1 and [nr, ','.join(sorted(set(_kern.dach_mess(x.get('mess')))))] in [list(p_) for p_ in (self._wr_mess or {}).get('nicht') or () if isinstance(p_, (list, tuple))]:   # AKKU_PRUEF_V1
                return '%s zeigt gerade %s. Eingetragen ist, dass der Hausakku darin steckt. Die Messung zeigt das Gegenteil, darum rechnet die App ihn nicht hinein. W\u00e4hle am Wechselrichter \u201eNein\u201c.' % (_kern.wr_heisst(self._wr, nr), w_(j['aus']))
            if x.get('akku') == 1:
                if j['module'] is None:
                    da_ = all(self._an['S']['wahl'].get(k) or (self._an['formen'] or {}).get(k) for k in _kern.AKKU_HALB)
                    return '%s zeigt gerade %s, darin steckt auch der Hausakku. %s' % (_kern.wr_heisst(self._wr, nr), w_(j['aus']), 'Was der Akku l\u00e4dt und entl\u00e4dt, ist gerade nicht zu lesen.' if da_
                                                                                       else 'Herausrechnen kann die App ihn erst, wenn sie misst, was er l\u00e4dt und entl\u00e4dt.')
                wenig = j['module'] < max(100.0, 0.1 * max(j['laden'], j['entladen']))   # so viel machen die Verluste aus
                return '%s: Seine Module liefern gerade %s. Am Ausgang stehen %s%s.' % (_kern.wr_heisst(self._wr, nr), 'fast nichts' if wenig else 'rund ' + w_(j['module']), w_(j['aus']),
                                                                                       ', %s gehen in den Akku' % w_(j['laden']) if j['laden'] >= 50 else ', %s kommen aus dem Akku' % w_(j['entladen']) if j['entladen'] >= 50 else '')
            w = w_(j['aus'])
        if not w:
            return ''
        L = [_kern.dach_heisst(d, i + 1) for i, d in enumerate(self._dach) if d.get('wr') == nr]
        return '%s liefert gerade %s%s.' % (_kern.wr_heisst(self._wr, nr), w, ', f\u00fcr %s zusammen' % ' und '.join([', '.join(L[:-1]), L[-1]]) if len(L) > 1 else '')

    async def async_step_anlage_wr(self, user_input=None):
        """PV_WR_V1: ein Wechselrichter: Name, hoechste Leistung, sein Messwert und welche Flaechen an ihm haengen."""
        from . import config_flow as _cf, kern as _kern
        KAT, nr, Z = self._an['KAT'], self._wr_nr, self._an['Z']
        fehler, saetze, S_ = {}, [], _cf.wr_sensoren(Z, self._an['S']['wahl'])
        if user_input is not None:
            W, D, fehler, saetze = _cf.wr_weiter(KAT, self._wr, self._dach, nr, user_input, self._dach_ok, _cf.wr_geraete(self._an['G'], S_), self._wr_mess, Z)
            if not fehler:
                self._wr, self._dach = W, D
                return await self._pv_senden()
        return self.async_show_form(step_id='anlage_wr', data_schema=mit_eingabe(vol.Schema(_cf.wr_schema(KAT, Z, self._wr, self._dach, nr, S_, self._pv.get('pv_wr_kw'), self._wr_mess)), fehler, user_input), errors=fehler,
                                    description_placeholders={'name': _kern.wr_heisst(self._wr, nr) if nr in self._wr else 'Neuer Wechselrichter', 'pruefen': '**Bitte pr\u00fcfen:**\n%s\n\n' % '\n'.join(saetze) if saetze else '', 'messwert': _cf.wr_hilfe(self._wr_mess), 'jetzt': '\n\n' + self._wr_jetzt(nr) if self._wr_jetzt(nr) else ''})

    async def _pv_senden(self):
        """PV_JE_FLAECHE_V1: nur, was sich aendert. Ohne eine Flaeche rechnet die App keine Prognose mehr, dann soll der Standort sie auch nicht nennen."""
        from . import config_flow as _cf, kern as _kern
        KAT, KU, L = self._an['KAT'], _kern.DACH_PROGNOSE[0], self._dach
        neu = self._dach_neu(KAT)
        if not neu:
            return self._fertig('Nichts ge\u00e4ndert.')
        try:
            res = await motor_befehl(self.hass, PFAD_STANDORT, {'aktion': 'kennwerte', 'kennwerte': {'pv': neu}, 'von': await self._von()})
            if not L and res.get('ok') is not False and self._an['S']['wahl'].get(KU) == _kern.PROGNOSE_APP:
                res = await motor_befehl(self.hass, PFAD_STANDORT, {'aktion': 'rollen', 'rollen': {}, 'leer': [KU], 'von': await self._von()})
        except HomeAssistantError as x:
            return self._nein(x)
        if res.get('ok') is False:
            return self._nein(res.get('grund') or res.get('befund') or res.get('fehler'))
        W0, D0, wahl = _kern.wr_lesen(KAT, self._pv), _kern.dach_lesen(KAT, self._pv), self._an['S']['wahl']
        Z = _kern.dach_zeilen(L, self._wr) + (['Die Fl\u00e4che ist entfernt.'] if L and len(L) < len(D0) else ['Es gibt keine Fl\u00e4chen mehr.'] if not L else [])
        Z += ['%s ist entfernt, an ihm h\u00e4ngt keine Fl\u00e4che mehr.' % _kern.wr_heisst(W0, n) for n in W0 if L and n not in {d.get('wr') for d in L}]
        if wahl.get(KU) == _kern.PROGNOSE_APP and L:
            q = 'Die App rechnet in wenigen Minuten damit.'
        elif wahl.get(KU) != _kern.PROGNOSE_APP and any(wahl.get(k) for k in _kern.DACH_PROGNOSE):   # die Prognose kommt von woanders und bleibt, wie sie ist
            q = 'Die Solar-Prognose kommt weiter aus der Quelle, die du gew\u00e4hlt hast.'
        elif (await _cf.prognose_dashboard(self.hass))[0]:
            q = 'Die Solar-Prognose kommt aus dem Energie-Dashboard.'
        else:
            q = _kern.DACH_LUECKE if not L else 'Die App rechnet in wenigen Minuten damit.'
        if L and all(k.endswith(('_name', '_mess', '_akku')) for k in neu):   # an der Prognose aendert das nichts
            L_ = [w for k, w in neu.items() if re.match(r'dach\d+_mess\Z', k) and w]
            tot = [e for w in L_ for e in _kern.dach_mess(w) if getattr(self.hass.states.get(e), 'state', None) in (None, 'unavailable', 'unknown')]
            q = ('%s gerade nichts: %s. Nachts ist das bei manchen Wechselrichtern normal. Solange nichts kommt, rechnet die App nach Schnee mit dem Wetter.' % ('Dieser Messwert liefert' if len(tot) == 1 else 'Diese Messwerte liefern', ', '.join(tot))) if tot else 'Nach Schnee merkt die App jetzt am Messwert, wann eine Fl\u00e4che wieder frei ist. Daf\u00fcr schaut sie ihn zuerst eine Nacht lang an.' if L_ else ''   # PV_SCHNEE_V1
        for n in [n for n, w in self._wr.items() if w.get('akku') == 1 and neu.get('wr%d_akku' % n) == 1]:   # HYBRID_PV_V1
            Z.append('Aus dem Messwert von %s rechnet die App den Hausakku heraus%s.' % (_kern.wr_heisst(self._wr, n), '' if all(wahl.get(k) or (self._an['formen'] or {}).get(k) for k in _kern.AKKU_HALB) else ', sobald sie misst, was er l\u00e4dt und entl\u00e4dt'))
        return self._fertig('\u2705 Gespeichert.\n' + '\n'.join(Z + [q] if q else Z))

    def _antworten_jetzt(self, S, KW, st):
        """Die Antworten der Einrichtung, wie sie heute gelten (GET standort st, seine Kennwerte KW, der Standort S aus dem Anzeige-Modell)."""
        from . import rekonf as _rk
        antw = _rk.antworten_gespeichert(_rk.antworten_heute(S, KW), st, S['plaetze'])   # ANTWORTEN_V1
        return _rk.hb_antworten(antw, dict(S, ziele=st.get('ziele') if isinstance(st.get('ziele'), dict) else {}), KW, st, st.get('steller'))   # HAUSBILD_V1

    # ---------------------------------------------------------------- VERBRAUCH_FRAGE_V1: der Jahresverbrauch der Heizung, dieselbe Seite wie in der Einrichtung
    async def _waerme_lage(self, st):
        """VERKNUEPFT_V1: was sich am Weg der Waerme hier einzeln aendern laesst -> {a: Antworten, ohne, nie, antw, F: hausbild.auswahl} oder None. None auch, wenn der Standort
        mehr sagt, als die Antworten tragen (nie etwas umstellen, das hier niemand sieht), und wenn die App es noch nicht kann."""
        KW = st.get('kennwerte') if st.get('ok') and st.get('waerme_weg') is True and isinstance(st.get('kennwerte'), dict) else {}
        if not {'warmwasser', 'puffer'} <= set(KW) or not {'waermepumpe', 'holzkessel', 'solarthermie'} & set(KW):   # ohne Boiler, Heizwasser-Behaelter und etwas, das beide heizt, gibt es nichts zu waehlen
            return None
        try:
            return await self.hass.async_add_executor_job(self._waerme_rechnen, st, KW)
        except Exception as x:   # noqa: BLE001 -- das Menue steht auch, wenn der Standort hier nicht zu lesen ist
            import logging
            logging.getLogger(__name__).warning('Weg der Waerme nicht lesbar (%s) -- die Seite fehlt im Menue', type(x).__name__)
            return None

    def _waerme_rechnen(self, st, KW):
        from . import config_flow as _cf, kern as _kern, rekonf as _rk
        HB = _kern.hausbild()
        if self._an is not None:
            S = self._an['S']
        else:
            res = anzeige_lesen(self.hass.config.path(*ANZEIGE_DATEI))
            KAT = _cf.katalog_kopie()
            S = _rk.standort_aus_anzeige(res.get('anzeige'), KAT) if res.get('ok') else None
            S = _rk.quelle_statt_norm(S, st.get('normierung') if isinstance(st.get('normierung'), dict) else None, alle=True, KAT=KAT)
        if HB is None or S is None:
            return None
        Q = st.get('antworten') if isinstance(st.get('antworten'), dict) else {}
        antw, ohne, nie = self._antworten_jetzt(S, KW, st), _rk.hb_weg(Q), (st.get('ziele') or {}).get('netz_fuer_wp') == 'nie'
        a = HB.aus_text(antw)
        if not HB.ergibt(a, set(S['plaetze']) & set(HB.PLAETZE), KW, [x for x in st.get('nur_gezeigt') or () if isinstance(x, dict)], ohne):
            return None
        F = _waerme_wahl(HB, a, ohne, nie)
        return {'a': a, 'ohne': ohne, 'nie': nie, 'antw': antw, 'F': F, 'gespeichert': any(k.startswith(_kern.HB_VOR) for k in Q)} if F else None

    @staticmethod
    def _verbrauch_da(st):
        """Plant die App das Heizen des Hauses, und bewegt die Angabe dort etwas (ein von Hand eingetragener Waermeverlust geht ihr vor)?"""
        KW = st.get('kennwerte') if st.get('ok') and isinstance(st.get('kennwerte'), dict) else {}
        return isinstance(KW.get('haus'), dict) and KW['haus'].get('verlust_kw_k') is None

    async def _verbrauch_nachziehen(self):
        """VERBRAUCH_FRAGE_V1: die Bauart der Waermepumpe ist eine andere -- kam die Heizwaerme aus ihrem Strom, gilt sie neu gerechnet. -> Satz oder ''."""
        from . import kern as _kern, verbrauch as _verbrauch
        try:
            st = await standort_holen(self.hass)   # wirft nie
            if not st.get('ok') or not isinstance(st.get('kennwerte'), dict):
                return 'Steht unter \u201eAnlage \u00e4ndern\u201c der Strom der W\u00e4rmepumpe als Verbrauch, bitte dort noch einmal best\u00e4tigen: Die App hat gerade nicht geantwortet.'
            KW = st['kennwerte']
            heute = (KW.get(_kern.VERBRAUCH[0]) or {}).get(_kern.VERBRAUCH[1])
            n = _verbrauch.nachziehen((st.get('antworten') or {}).get(_kern.VERBRAUCH_ID), heute, _verbrauch.cop((KW.get('waermepumpe') or {}).get('cop'), (st.get('ziele') or {}).get('wp_quelle')))
            if n is None:
                return ''
            res = await motor_befehl(self.hass, PFAD_STANDORT, {'aktion': 'kennwerte', 'kennwerte': {_kern.VERBRAUCH[0]: {_kern.VERBRAUCH[1]: n[0]}}, 'antworten': {_kern.VERBRAUCH_ID: n[1]}, 'von': await self._von()})
            if res.get('ok') is not False:
                return _verbrauch.nachgezogen(heute, n[0])
        except HomeAssistantError:
            pass
        return 'Bitte noch einmal unter \u201eAnlage \u00e4ndern\u201c den Verbrauch der Heizung best\u00e4tigen, er h\u00e4ngt an der Bauart der W\u00e4rmepumpe.'

    async def async_step_anlage_verbrauch(self, user_input=None):
        """VERBRAUCH_FRAGE_V1 (22.12.2026): zeigt, was eingetragen ist, und schickt die neue Heizwaerme mit der Eingabe an die App."""
        from . import kern as _kern, verbrauch as _verbrauch
        if self._an is None:
            r = await self._anlage_laden()
            if r is not None:
                return r
        if self._vb is None:
            st = await standort_holen(self.hass)
            if not st.get('ok') or not isinstance(st.get('kennwerte'), dict):
                return self._nein(st.get('grund') or 'Die App nennt die heutigen Angaben nicht. Bitte die App aktualisieren oder gleich noch einmal versuchen.')
            KW, S = st['kennwerte'], self._an['S']
            lage = _kern.verbrauch_lage(self._antworten_jetzt(S, KW, st))
            self._vb = _verbrauch.Seite((KW.get(_kern.VERBRAUCH[0]) or {}).get(_kern.VERBRAUCH[1]), (st.get('antworten') or {}).get(_kern.VERBRAUCH_ID), lage['warmwasser'],
                                        _verbrauch.cop((KW.get('waermepumpe') or {}).get('cop'), (st.get('ziele') or {}).get('wp_quelle')), konfig=True, zuerst=lage['einheiten'])
            r = await _verbrauch.vorschlag(self.hass, lage, S['wahl']) if self._vb.heute is None and not self._vb.alt else None
            if r is not None:
                self._vb.vorschlagen(r)
                return await self.async_step_anlage_verbrauch_stimmt()
        if user_input is not None:
            w = self._vb.eingabe(user_input)
            if w == 'pruefen':
                return await self.async_step_anlage_verbrauch_stimmt()
            if w == 'bleibt':
                return self._fertig('Nichts ge\u00e4ndert.')
            if w != 'zeigen':
                return await self._verbrauch_senden(w)
        return self.async_show_form(step_id='anlage_verbrauch', **self._vb.formular())

    async def async_step_anlage_verbrauch_stimmt(self, user_input=None):
        return self.async_show_menu(step_id='anlage_verbrauch_stimmt', menu_options=['anlage_verbrauch_ja', 'anlage_verbrauch'], description_placeholders={'text': self._vb.erg['text']})

    async def async_step_anlage_verbrauch_ja(self, user_input=None):
        return await self._verbrauch_senden('fertig')

    async def _verbrauch_senden(self, w):
        """fertig: die Zahl mit der Eingabe; leer: das uebliche Haus (loeschen laesst sich ein Wert der Einrichtung hier nicht, das Haus daraus ist dasselbe)."""
        from . import kern as _kern, verbrauch as _verbrauch
        v = self._vb
        zahl, text = (v.kwh(), v.text()) if w == 'fertig' else (int(_verbrauch._heiz.UEBLICHES_HAUS), '')
        if zahl == v.heute and v.alt == v.ein:
            return self._fertig('Nichts ge\u00e4ndert.')
        try:
            res = await motor_befehl(self.hass, PFAD_STANDORT, {'aktion': 'kennwerte', 'kennwerte': {_kern.VERBRAUCH[0]: {_kern.VERBRAUCH[1]: zahl}}, 'antworten': {_kern.VERBRAUCH_ID: text}, 'von': await self._von()})
        except HomeAssistantError as x:
            return self._nein(x)
        if res.get('ok') is False:
            return self._nein(res.get('grund') or res.get('befund') or res.get('fehler'))
        return self._fertig('\u2705 Gespeichert: %s kWh Heizw\u00e4rme im Jahr%s.\nDer Plan rechnet ab seiner n\u00e4chsten Runde damit (wenige Minuten), ohne Neustart.' % (
            _verbrauch._heiz.wort(zahl), '' if w == 'fertig' else ', ein \u00fcbliches Haus'))

    async def async_step_anlage_angaben_wahl(self, user_input=None):
        """ANGABEN_THEMA_V1 (23.12.2026): zuerst das Thema, dann nur dessen Zahlen."""
        T = angaben_themen(self._ang[0])
        if user_input is not None and user_input.get(THEMA_FRAGE) in T:
            self._ang_thema = user_input[THEMA_FRAGE]
            return await self.async_step_anlage_angaben()
        S = vol.Schema({vol.Optional(THEMA_FRAGE): selector.SelectSelector(selector.SelectSelectorConfig(
            options=[selector.SelectOptionDict(value=t, label=t) for t in T], mode=selector.SelectSelectorMode.LIST))})
        return self.async_show_form(step_id='anlage_angaben_wahl', data_schema=S, errors={} if user_input is None else {THEMA_FRAGE: 'waehlen'})

    async def async_step_anlage_angaben(self, user_input=None):
        from . import config_flow as _cf, kern as _kern
        if self._an is None:
            r = await self._anlage_laden()
            if r is not None:
                return r
        if getattr(self, '_ang', None) is None:
            st = await standort_holen(self.hass)
            if not st.get('ok'):
                return self._nein(st.get('grund'))
            if not isinstance(st.get('kennwerte'), dict):   # Zweitpruefer KANN 11: ohne Auskunft nie alles als leer zeigen (App zu alt oder gerade nicht lesbar)
                return self._nein('Die App nennt die heutigen Angaben nicht. Bitte die App aktualisieren oder gleich noch einmal versuchen.')
            KW = st['kennwerte']
            S, KAT = self._an['S'], self._an['KAT']
            antw = self._antworten_jetzt(S, KW, st)
            Q = [q for q in _kern.angaben(KAT, antw, S['wahl'], self._an.get('fehlt') or (), self._an['Z']) if q['platz'] in S['plaetze']
                 and not (q['kennwert'] == 'pv_wr_kw' and _kern.wr_genau(KAT, KW.get('pv')))   # PV_WR_V1
                 and not (_kern.VERBRAUCH_FRAGE and (q['platz'], q['kennwert']) == _kern.VERBRAUCH)   # VERBRAUCH_FRAGE_V1: eine eigene Seite
                 and not ((q['platz'], q['kennwert']) in _kern.ANGABEN_NUR_DE and _cf.mwst_vor(self.hass) is None)]   # EINSPEISE_FRAGE_V1
            if getattr(self, 'nur_platz', None):   # TEILE_V1
                Q = [q for q in Q if q['platz'] in self.nur_platz]
            KW = {p_: {k_: _kern.angabe_heute(p_, k_, v_) for k_, v_ in kv_.items()} if isinstance(kv_, dict) else kv_ for p_, kv_ in KW.items()}
            self._ang, self._ang_antw, self._ang_ok = (Q, KW), antw, set()
            self._ang_puffer, self._ang_antw_alle = 'puffer.inhalt_kwh' in (st.get('ohne_vorlage') or ()), _d(st.get('antworten'))
            self._ang_leer = 'kennwert_leer' in _cf.app_kann(st)   # FELD_LEER_V1: eine aeltere App nimmt nur weg, was unter Konfigurieren dazukam
            self._ang_ov, self._ang_best = _d(_d(st.get('overlay')).get('kennwerte')), _d(st.get('antworten')).get(ANGABEN_OK)
            self._ang_angenommen = annahmen_offen(st, KW)   # 37 Cent oder 500 Liter, nie eingetippt, stehen sonst wie eigene Angaben da
            self._ang_griffe = [g_ for g_, L_ in (_d(_d(_d(st.get('griffe')).get('hausakku')).get('schalten')).get('griffe') or {}).items() if L_]   # EINSPEISE_FRAGE_V1: was am Hausakku eingerichtet ist (griffe_heute der App)
            self._ang_akku = _d(st.get('steller')).get('hausakku')   # wer ihn heute stellt; die Antworten der Einrichtung nennen das nicht
            self._ang_vb = ((st.get('antworten') or {}).get(_kern.VERBRAUCH_ID), (st.get('ziele') or {}).get('wp_quelle'))
            self._ang_gemessen = {}
            if any((q['platz'], q['kennwert']) == ('waermepumpe', 'ziel_c') for q in Q):   # LADEZIEL_GEMESSEN_V1
                from . import vergangenheit as _v
                el = S['wahl'].get('wp.el_w')
                self._ang_gemessen = {_kern.GEMESSEN_VOR + k_: v_ for k_, v_ in (await _v.puffer_hoechst(self.hass, S['wahl'].get('puffer.oben_c'), el if isinstance(el, list) else [el] if el else [])).items()}
                if 'fossil' in str((st.get('antworten') or {}).get(_kern.HEIZ_WAHL_ID)):   # nach dem alten Fragebaum eingerichtet: das Hausbild kennt Gas, Oel oder Pellet daneben nicht
                    self._ang_gemessen.pop(_kern.GEMESSEN_VOR + 'puffer_meist_c', None)
            if any((q['platz'], q['kennwert']) == ('holzkessel', 'ladung_kwh') for q in Q):   # KESSEL_V1
                from . import vergangenheit as _v
                self._ang_gemessen.update({_kern.GEMESSEN_VOR + k_: v_ for k_, v_ in (await _v.fuellung(self.hass, S['wahl'].get('kessel.volllast_h'))).items()})
        Q, KW = self._ang
        if not Q:
            return self._fertig('F\u00fcr deine Anlage fragt die Einrichtung keine Angaben ab.')
        if len(Q) > ANGABEN_SEITE and len(angaben_themen(Q)) > 1:   # ANGABEN_THEMA_V1: je Seite ein Thema
            if getattr(self, '_ang_thema', None) is None:
                return await self.async_step_anlage_angaben_wahl()
            Q = [q for q in Q if angabe_thema(q) == self._ang_thema]
        jetzt = lambda q: (KW.get(q['platz']) or {}).get(q['kennwert'])
        name = _kern.angabe_name   # ANGABE_NAME_V1
        alles = {'%s.%s' % (p_, k_): v_ for p_, kv_ in KW.items() if isinstance(kv_, dict) for k_, v_ in kv_.items()}
        fehler, satz = {}, []
        if user_input is None:   # LADEZIEL_GEMESSEN_V1: ohne Angabe gleich sagen, was gemessen ist; was dort steht, wurde beim Eintragen gefragt
            satz = ['- %s: %s.' % (q['text'], t_) for q in Q if (q['platz'], q['kennwert']) == ('waermepumpe', 'ziel_c') and jetzt(q) is None for t_ in [_kern.ladeziel_gemessen(None, dict(alles, **self._ang_gemessen), self._ang_antw)] if t_]
            satz += ['- %s: %s.' % (q['text'], t_) for q in Q if (q['platz'], q['kennwert']) == ('holzkessel', 'ladung_kwh') and jetzt(q) is None for t_ in [_kern.fuellung_gemessen(None, dict(alles, **self._ang_gemessen))] if t_]   # KESSEL_V1
        if user_input is not None:
            neu, gr, leer, best, weg = {}, {}, [], [], []
            for q in Q:
                w = user_input.get(name(q))
                if w in (None, '') and (q['platz'], q['kennwert']) in _kern.ANGABEN_OHNE and jetzt(q) is not None:   # EINSPEISE_FRAGE_V1: geleert = keine Grenze mehr
                    w = _kern.ANGABEN_OHNE[(q['platz'], q['kennwert'])]
                if w in (None, ''):   # ZAHL_ZURUECK_V1 (25.12.2026, Leser: eine eingetragene Zahl liess sich nicht leeren): geleert = wieder wie beim letzten Uebernehmen; was von dort kommt, bleibt, und die Seite sagt es
                    if self._ang_leer and jetzt(q) is not None and (q['platz'], q['kennwert']) not in _kern.ANGABEN_HART:   # FELD_LEER_V1
                        weg.append(q)
                    elif q['kennwert'] in _d(self._ang_ov.get(q['platz'])) and jetzt(q) is not None:
                        neu.setdefault(q['platz'], {})[q['kennwert']] = None
                    elif jetzt(q) is not None:
                        leer.append(q)
                    continue
                if q.get('wahl') and isinstance(w, str):
                    try:
                        w = float(w.replace(',', '.'))
                    except ValueError:
                        fehler[name(q)] = 'zahl'
                        continue
                if isinstance(w, float) and w.is_integer():
                    w = int(w)   # das Feld liefert 4.0 -- ganze Zahlen gehen ganz an die App (Personen, Liter)
                if _kern.angabe_fehler(self._an['KAT'], q['platz'], q['kennwert'], w):
                    fehler[name(q)] = 'zahl'
                    continue
                if q.get('gruppe'):
                    gr.setdefault(q['gruppe'], []).append(q)
                if w == jetzt(q) and '%s.%s' % (q['platz'], q['kennwert']) in self._ang_angenommen and (q['platz'], q['kennwert']) != ('netz', 'jahresverbrauch_kwh'):   # den misst die App bald selbst
                    best.append(q)
                if w != jetzt(q):
                    neu.setdefault(q['platz'], {})[q['kennwert']] = w
                    t = _kern.angabe_weich(self._ang_antw, q['platz'], q['kennwert'], w, {**self._ang_gemessen, **alles, **{'%s.%s' % (p_, k_): v_ for p_, kv_ in neu.items() for k_, v_ in kv_.items()}})   # HAUSBILD_V1: einmal nachfragen
                    if t and (q['id'], w) not in self._ang_ok:
                        self._ang_ok.add((q['id'], w))
                        fehler[name(q)] = 'plausibel_weich'
                        satz.append('- %s: %s.' % (q['wahl'][0].rstrip('?') if q.get('wahl') else q['text'], t))
            for g_, L_ in gr.items():   # wie die Einrichtung: von zwei Angaben einer Gruppe (Verbrauch) gilt eine -- die andere setzt die Steuerung nicht zurueck
                if len(L_) > 1 and sum(1 for q in L_ if user_input.get(name(q)) != jetzt(q)) > 1:
                    fehler['base'] = 'nur_eines'
            for q in Q:   # Zweitpruefer SOLL 3: in einer Gruppe gilt die erste Angabe mit Wert (grundlast_w vor jahresverbrauch_kwh) -- eine spaetere zu aendern, waere wirkungslos
                if q.get('gruppe') and q['kennwert'] in neu.get(q['platz'], {}):
                    vor_ = next((x for x in Q if x.get('gruppe') == q['gruppe'] and jetzt(x) is not None and x not in weg), None)
                    if vor_ is not None and vor_ is not q and Q.index(vor_) < Q.index(q):
                        fehler[name(q)] = 'vorrang'
            if not fehler:
                bleibt_ = ''.join(' %s l\u00e4sst sich nicht leeren, damit rechnet die App. Es bleibt bei %s.' % (_kern.angabe_name(q), _kern._zahl_text(jetzt(q))) for q in leer)
                if neu or leer or weg:   # Zweitpruefer: wer EINE Zahl aendert, hat die anderen damit nicht bestaetigt
                    best = []
                AS_ = _kern.annahme_statt_leer({p_: dict(kv_ or {}, **neu.get(p_, {})) for p_, kv_ in {**{x_: {} for x_ in neu}, **KW}.items()}, {(q['platz'], q['kennwert']) for q in weg},
                                              {x_ for x_ in self._ang_angenommen if x_.split('.', 1)[1] not in neu.get(x_.split('.', 1)[0], {})}, self._ang_puffer)   # FELD_LEER_V1: hier rechnet die App ohne Angabe mit einer angenommenen Zahl
                statt = [q for q in weg if (q['platz'], q['kennwert']) in AS_]
                weg = [q for q in weg if q not in statt]
                if not neu and not best and not weg and not statt:
                    return self._fertig('Nichts ge\u00e4ndert.' + bleibt_)
                c_, vb_, hv_ = (neu.get('waermepumpe') or {}).get('cop'), None, (KW.get(_kern.VERBRAUCH[0]) or {}).get(_kern.VERBRAUCH[1])
                if c_ is not None or any((q['platz'], q['kennwert']) == ('waermepumpe', 'cop') for q in weg):   # VERBRAUCH_FRAGE_V1; geleert gilt die Vorgabe ihrer Waermequelle: der Jahresverbrauch als Strom der Waermepumpe haengt an ihrer Leistungszahl
                    from . import verbrauch as _verbrauch
                    vb_ = _verbrauch.nachziehen(self._ang_vb[0], hv_, _verbrauch.cop(c_, self._ang_vb[1]))
                an_ = {} if vb_ is None else {_kern.VERBRAUCH_ID: vb_[1]}
                for p_, kv_ in neu.items():   # eine eigene Zahl, die zufaellig der alten Annahme gleicht, ist keine mehr
                    an_.update({'%s%s.%s' % (_kern.ANNAHME_VOR, p_, k_): '' for k_, v_ in kv_.items() if v_ is not None and self._ang_antw_alle.get('%s%s.%s' % (_kern.ANNAHME_VOR, p_, k_)) == _kern._zahl_text(v_)} if self._ang_leer else {})
                for (p_, k_), v_ in AS_.items():
                    neu.setdefault(p_, {})[k_] = v_
                    an_['%s%s.%s' % (_kern.ANNAHME_VOR, p_, k_)] = _kern._zahl_text(v_)
                if best:   # ANGABE_FEHLT_V1: dieselbe Zahl geht noch einmal mit, sonst haette der Auftrag keinen Inhalt
                    neu = {p_: dict(kv_) for p_, kv_ in neu.items()}
                    for q in best:
                        neu.setdefault(q['platz'], {}).setdefault(q['kennwert'], jetzt(q))
                    an_[ANGABEN_OK] = ', '.join(dict.fromkeys([x for x in str(self._ang_best or '').split(', ') if x] + ['%s.%s=%s' % (q['platz'], q['kennwert'], _kern._zahl_text(jetzt(q))) for q in best]))
                ok_ = [x for x in str(self._ang_best or '').split(', ') if x]
                bleibt_ok = [x for x in ok_ if (neu.get(x.split('=')[0].split('.')[0]) or {}).get(x.split('=')[0].split('.', 1)[1], 0) is not None and x.split('=')[0] not in ['%s.%s' % (q['platz'], q['kennwert']) for q in weg + statt]]   # geleert: die Bestaetigung gilt nicht mehr
                if not best and bleibt_ok != ok_:
                    an_[ANGABEN_OK] = ', '.join(bleibt_ok)
                alle_ = neu if vb_ is None else dict(neu, **{_kern.VERBRAUCH[0]: dict(neu.get(_kern.VERBRAUCH[0]) or {}, **{_kern.VERBRAUCH[1]: vb_[0]})})
                try:
                    res = await motor_befehl(self.hass, PFAD_STANDORT, dict({'aktion': 'kennwerte', 'kennwerte': alle_, 'von': await self._von()}, **({'antworten': an_} if an_ else {}), **({'leer': ['%s.%s' % (q['platz'], q['kennwert']) for q in weg]} if weg else {})))
                except HomeAssistantError as x:
                    return self._nein(x)
                if res.get('ok') is False:
                    if weg and res.get('befund'):
                        return self._nein('%s l\u00e4sst sich hier nicht leeren, damit rechnet die App. Nichts ge\u00e4ndert.' % ' oder '.join('\u201e%s\u201c' % _kern.angabe_name(q) for q in weg))
                    return self._nein(res.get('grund') or res.get('befund') or res.get('fehler'))
                txt = {(q['platz'], q['kennwert']): q['wahl'][0].rstrip('?') if q.get('wahl') else q['text'] for q in Q}
                in_worten = {**{(q['platz'], q['kennwert']): dict(q['wahl'][2]) for q in Q if q.get('wahl')}, **{k_: {w_: 'keine Grenze'} for k_, w_ in _kern.ANGABEN_OHNE.items()}}
                return self._fertig('\u2705 %s: %s.%s\nDer Plan rechnet ab seiner n\u00e4chsten Runde damit (wenige Minuten), ohne Neustart.' % ('Best\u00e4tigt' if best else 'Gespeichert', '; '.join(
                    ['%s = %s' % (txt[(p_, k_)], 'wieder wie beim letzten \u00dcbernehmen' if v_ is None else in_worten.get((p_, k_), {}).get(v_) or _kern._zahl_text(v_)) for p_, kv_ in neu.items() for k_, v_ in kv_.items() if (p_, k_) not in AS_]
                    + ['%s (nicht angegeben, damit rechnet die App)' % _kern.angabe_wert(self._an['KAT'], *k_, v_) for k_, v_ in AS_.items()] + ['%s: leer%s' % (txt[(q['platz'], q['kennwert'])], ', ' + q['folge'] if q.get('folge') and (q['platz'], q['kennwert']) not in {('netz', 'grundlast_w'), ('netz', 'jahresverbrauch_kwh')} | (set() if self._ang_puffer else {('puffer', 'volumen_l')}) else '') for q in weg]), bleibt_ + ('' if vb_ is None else '\n' + _verbrauch.nachgezogen(hv_, vb_[0]))
                    + _kern.einspeise_akku(self._ang_akku, self._an['S']['plaetze'], neu, self._ang_griffe)))
        S_ = {}
        for q in Q:
            kf = {'mode': selector.NumberSelectorMode.BOX, 'step': 'any'}
            if isinstance(q.get('einheit'), str) and q['einheit'].strip():
                kf['unit_of_measurement'] = q['einheit']
            v = jetzt(q)
            if q.get('wahl'):   # VORLAUF_V1: in Worten wie in der ersten Einrichtung; ein eigener Wert von frueher bleibt als solcher stehen
                W_ = [(str(z_), t_) for z_, t_ in q['wahl'][2]]
                if v is not None and _kern._zahl_text(v) not in {z_ for z_, _t in W_}:
                    W_.append((_kern._zahl_text(v), 'Eigener Wert: %s %s' % (_kern._zahl_text(v), q['einheit'])))
                S_[vol.Optional(name(q), description={'suggested_value': _kern._zahl_text(v)} if v is not None else None)] = selector.SelectSelector(selector.SelectSelectorConfig(
                    options=[selector.SelectOptionDict(value=z_, label=t_) for z_, t_ in W_], mode=selector.SelectSelectorMode.LIST))
                continue
            S_[vol.Optional(name(q), description={'suggested_value': v} if v is not None else None)] = selector.NumberSelector(selector.NumberSelectorConfig(**kf))
        ohne = [q for q in Q if jetzt(q) is None]
        self._an_pflicht = {name(q) for q in Q if (q['platz'], q['kennwert']) in _kern.ANGABEN_HART and jetzt(q) is not None} if self._ang_leer else set()   # FELD_LEER_V1: die einzigen, die sich nicht leeren lassen, sagen es am Feld
        self._an_angenommen = {name(q) for q in Q if '%s.%s' % (q['platz'], q['kennwert']) in self._ang_angenommen}
        self._an_wichtig = {name(q) for q in Q if jetzt(q) is None and any((x['platz'], x['kennwert'], x['hebel']) == (q['platz'], q['kennwert'], 'lohnt') for x in _kern.angaben_fehlen(self._an['KAT'], Q, KW, {}, self._an['S']['wahl'], self._an['S']['plaetze'], not self._ang_puffer))}   # WOZU_V1: leer, und es lohnt sich -- dieselbe Liste wie "Was dem Plan fehlt"
        return self.async_show_form(step_id='anlage_angaben', data_schema=mit_eingabe(vol.Schema(S_), fehler, user_input), errors=fehler, description_placeholders={
            'thema': getattr(self, '_ang_thema', None) or 'Angaben zum Haus',
            'pruefen': ('\n\n**Bitte pr\u00fcfen:**\n' + '\n'.join(satz)) if satz else '',
            'angenommen': _angenommen_text(self._an['KAT'], Q, self._ang_angenommen, KW),
            'ohne': '\n'.join('- %s: %s' % (q['wahl'][0] if q.get('wahl') else q['text'], q['folge']) for q in ohne) if ohne else 'nichts, alles ist eingetragen.'})

    # ---------------------------------------------------------------- VERKNUEPFT_V1 (22.12.2026, Nutzer: alles aus der Einrichtung auch hier einzeln): wer den Boiler heizt
    async def async_step_anlage_waerme(self, user_input=None):
        """Die Fragen der Einrichtung zum Weg der Waerme (hausbild.EINZELN), einzeln: was gilt, ist angekreuzt. Dieselbe Pruefung wie dort; geaendert wird nur der Kennwert speicher
        (Motor aktion kennwerte), ohne Entwurf, ohne Neustart und ohne Geraete auszuschalten. Was mehr aendert, gehoert unter "Teil hinzufuegen oder aendern"."""
        from . import kern as _kern
        if self._an is None:
            r = await self._anlage_laden()
            if r is not None:
                return r
        HB, woanders = _kern.hausbild(), ' Bitte unter \u201eTeil hinzuf\u00fcgen oder \u00e4ndern\u201c \u2192 \u201e%s\u201c.' % dict((t[0], t[1]) for t in _kern.HB_TEILE)['hb.warmwasser']
        if getattr(self, '_wv', None) is None:
            st = await standort_holen(self.hass)
            if not st.get('ok') or not isinstance(st.get('kennwerte'), dict):
                return self._nein(st.get('grund') or 'Die App nennt den heutigen Stand nicht. Bitte gleich noch einmal versuchen.')
            self._wv = await self._waerme_lage(st)
            if self._wv is None:
                return self._nein('Das l\u00e4sst sich hier nicht einzeln einstellen.' + woanders)
        a, ohne, nie, antw = (self._wv[k] for k in ('a', 'ohne', 'nie', 'antw'))
        L = self._waerme_felder(self._wv)
        satz = None
        if user_input is not None:
            neu = {}
            for f, name, W in L:
                v = user_input.get(name)
                v = [w for w, _t in W if w in (v if isinstance(v, list) else [v])]
                neu[f[0]] = v if f[3] else v[0] if v else None
                if len(v) > 1 and 'weiss' in v:
                    satz = f[1] + ' \u201eWei\u00df ich nicht\u201c passt nicht zu einer anderen Antwort.'
                if not v:
                    satz = f[1] + ' Bitte mindestens eine Antwort.' if f[3] else f[1] + ' Bitte eine Antwort w\u00e4hlen.'
            if satz is None:
                if all(set(neu[f[0]]) == set(a.get(f[0]) or ()) if f[3] else neu[f[0]] == a.get(f[0]) for f, _n, _w in L):
                    return self._fertig('Nichts ge\u00e4ndert.')
                KN, G, T = HB.umstellen(a, neu, ohne, nie)
                if G:
                    satz = ' '.join(G) + (woanders if G == [HB.MEHR] else '')
                elif not KN:   # eine andere Antwort, derselbe Weg im Plan
                    return self._fertig('Nichts ge\u00e4ndert: Der Plan rechnet damit genauso.')
            if satz is None:   # stand die Seite offen, waehrend eine andere Sitzung den Weg aenderte, gaelte sonst eine Mischung aus beiden
                st = await standort_holen(self.hass)
                jetzt = await self._waerme_lage(st) if st.get('ok') and isinstance(st.get('kennwerte'), dict) else None
                if jetzt != self._wv:
                    if jetzt is None:
                        return self._nein(st.get('grund') or 'Der Stand der Anlage hat sich gerade ge\u00e4ndert. Bitte die Seite neu \u00f6ffnen.')
                    self._wv = jetzt
                    return await self._waerme_seite('Das wurde inzwischen an anderer Stelle ge\u00e4ndert. Hier steht jetzt, was gilt.')
                hb = {k: w for k, w in HB.zu_text(neu).items()}
                try:
                    res = await motor_befehl(self.hass, PFAD_STANDORT, dict({'aktion': 'kennwerte', 'kennwerte': {p: {'speicher': w} for p, w in KN.items()}, 'von': await self._von()}, **({'antworten': hb} if self._wv['gespeichert'] else {})))
                except HomeAssistantError as x:
                    return self._nein(x)
                if res.get('ok') is False:
                    return self._nein(res.get('grund') or res.get('befund') or res.get('fehler'))
                S, KAT = self._an['S'], self._an['KAT']
                fragt = lambda x: {q['id']: q['text'] for q in _kern.angaben(KAT, x, S['wahl'], self._an.get('fehlt') or (), self._an['Z'])}
                da = fragt(antw); dazu = [t for i, t in fragt(_kern.antworten_neu(dict(antw, **hb))).items() if i not in da]   # was erst mit diesem Weg eine Rolle spielt
                return self._fertig('\u2705 Gespeichert.\n%s\nDer Plan rechnet ab seiner n\u00e4chsten Runde damit (wenige Minuten), ohne Neustart.%s' % (
                    '\n'.join('- ' + t for t in T), '\nUnter \u201eAngaben zum Haus\u201c kannst du dazu jetzt eintragen: %s.' % '; '.join(dazu) if dazu else ''))
        return await self._waerme_seite(satz, user_input)

    @staticmethod
    def _waerme_felder(wv):
        return [(f, '%s \u2013 %s' % (f[1], f[2]) if f[2] else f[1], W) for f, W in wv['F']]

    async def _waerme_seite(self, satz=None, user_input=None):
        F, a = {}, self._wv['a']
        for f, name, W in self._waerme_felder(self._wv):
            vor = [w for w, _t in W if w in (a.get(f[0]) or ())] if f[3] else a.get(f[0])
            F[vol.Optional(name) if vor is None else vol.Optional(name, default=vor)] = selector.SelectSelector(selector.SelectSelectorConfig(
                options=[selector.SelectOptionDict(value=w, label=t) for w, t in W], multiple=bool(f[3]), mode=selector.SelectSelectorMode.LIST))
        fehler = {'base': 'verbrauch'} if satz else {}
        return self.async_show_form(step_id='anlage_waerme', data_schema=mit_eingabe(vol.Schema(F), fehler, user_input), errors=fehler, description_placeholders={'satz': satz or ''})

    async def async_step_anlage_teil(self, user_input=None):
        """Einen Teil hinzufuegen: der Teil wird fuer diesen Nutzer vorgemerkt (rekonf, 10 min); "Neu konfigurieren" fragt dann nur ihn."""
        from . import kern as _kern
        if self._an is None:
            r = await self._anlage_laden()
            if r is not None:
                return r
        return self._teil_merken('anlage_teil', self._teile_wahl(_kern), user_input)

    def _teile_wahl(self, _kern):
        """die Teile der Einrichtung, die sich hier einzeln durchgehen lassen -> [(id, Text)]"""
        T = _kern.teil_auswahl(self._an['KAT']) if hasattr(_kern, 'teil_auswahl') else [(k_, k_) for k_ in getattr(_kern, 'BAUM', ())]
        fest = _kern.preis_zonen_heute(self._an['formen'])[0]
        if not self._an['zeiten'] or _kern.zeiten_aus(fest):   # PREIS_ZEITEN_V1: nur, wenn die App es rechnen kann, und nicht neben einem Tag- und Nachtpreis
            T = [t for t in T if t[0] != 'hb.netzentgelt']
        return T

    async def async_step_anlage_schalten(self, user_input=None):
        """SCHALT_TEILE_V1 (22.12.2026): wer was schaltet -- eine Frage der Einrichtung einzeln (Waermepumpe, Heizkurve, Akku, Wallbox, Steuerbox), nur was es hier gibt.
        Vorgemerkt wie ein Teil: ein neuer Schaltweg steht danach auf "nur planen", bis seine Probe bestanden ist."""
        from . import kern as _kern
        if self._an is None:
            r = await self._anlage_laden()
            if r is not None:
                return r
        stl_ = (await standort_holen(self.hass)).get('steller') or {}
        T = [(x['id'], x['text']) for x in _kern.schalt_teile(self._an['KAT'], self._an['S']['plaetze'], {s_.entity_id: {'state': s_.state, 'attributes': dict(s_.attributes)} for s_ in self.hass.states.async_all()}, stl_)
             if x['id'] != 'sw.netzladen' or stl_.get('hausakku') != 'niemand']   # steuert den Hausakku niemand, laedt ihn auch niemand aus dem Netz
        if not T:
            return self._nein('Hier gibt es noch nichts, was die App schalten k\u00f6nnte. Zuerst unter \u201eTeil hinzuf\u00fcgen oder \u00e4ndern\u201c die W\u00e4rmepumpe, den Akku oder die Wallbox angeben.')
        return self._teil_merken('anlage_schalten', T, user_input)

    def _teil_merken(self, sid, T, user_input):
        from . import rekonf as _rk
        import time as _t
        if user_input is not None and user_input.get('teil') in {k_ for k_, _t_ in T}:
            uid = (self.context or {}).get('user_id')
            if not _rk.merken(self.hass.data.setdefault(_rk.VORMERK, {}), uid, 'teil:' + user_input['teil'], _t.monotonic()):
                return self._nein('Nicht vorgemerkt (kein angemeldeter Nutzer). Bitte \u201eNeu konfigurieren\u201c direkt nehmen.')
            return self._fertig('\U0001F4CC Gemerkt (10 Minuten).\n\n1. Beim Eintrag \u22ee (drei Punkte) \u2192 \u201eNeu konfigurieren\u201c: es fragt nur diesen Teil.\n'
                                '2. Danach hier \u201eEntwurf der Einrichtung \u00fcbernehmen\u201c. Die App startet dann selbst neu (etwa eine Minute).')
        return self.async_show_form(step_id=sid, errors={} if user_input is None else {'teil': 'waehlen'}, data_schema=vol.Schema({vol.Optional('teil'): selector.SelectSelector(selector.SelectSelectorConfig(
            options=[selector.SelectOptionDict(value=k_, label=t_) for k_, t_ in T], mode=selector.SelectSelectorMode.LIST))}))

    async def _app_neu_starten(self):
        """NEUSTART_APP_V1: -> True, wenn genau die eine App, die sich bei uns meldet, den Neustart bekommen hat. Wirft nie."""
        if not NEUSTART_APP:
            return False
        try:
            from homeassistant.components.hassio import get_supervisor_client
            from .config_flow import discovery_adresse
            sv, k_ = get_supervisor_client(self.hass), self._k()
            ms = [m for m in await sv.discovery.list() if getattr(m, 'service', None) == DOMAIN]
            if k_ is not None:   # NEUSTART_APP_V2 (Zweitpruefer SOLL7): nur die App, mit der dieser Eintrag spricht
                ms = [m for m in ms if discovery_adresse(getattr(m, 'config', None) or {})[0] == getattr(k_, 'adresse', None)]
            slugs = {m.addon for m in ms}
            if not slugs and k_ is not None:   # NEUSTART_APP_V3 (25.12.2026, Echtfall: in der App ist die Meldung ausgeschaltet, sie startete nie neu und alles blieb aus): dann nennt der Host der Adresse sie, wenn Home Assistant genau diese App kennt
                host = (urlsplit(str(getattr(k_, 'adresse', None) or '')).hostname or '').lower()
                slugs = {a.slug for a in await sv.addons.list() if a.slug.replace('_', '-').lower() == host}
            if len(slugs) != 1:
                return False
            await self.hass.services.async_call('hassio', 'addon_restart', {'addon': slugs.pop()}, blocking=False)
            return True
        except Exception:   # noqa: BLE001
            return False

    # ---------------------------------------------------------------- MELDER_ZIELE_V1: wer bekommt Meldungen aufs Handy
    async def async_step_meldungen(self, user_input=None):
        if not MELDER:
            return self._nein('ausgeschaltet')
        W = melder_auswahl(list(self.hass.services.async_services_for_domain('notify')))
        alt = [x for x in (self.config_entry.options.get(MELDER_SCHLUESSEL) or []) if isinstance(x, str)]
        if user_input is not None:
            neu = melder_liste(user_input.get('handys'), set(d for d, _t in W) | set(alt))
            self.handys = neu   # die eigene Seite sagt damit, wer Nachrichten bekommt
            return self.async_create_entry(title='', data=dict(self.config_entry.options, **{MELDER_SCHLUESSEL: neu}))
        return self.async_show_form(step_id='meldungen', data_schema=vol.Schema({vol.Optional('handys', default=[x for x in alt if x in dict(W)]): selector.SelectSelector(
            selector.SelectSelectorConfig(options=[selector.SelectOptionDict(value=d, label=t) for d, t in W], multiple=True, mode=selector.SelectSelectorMode.LIST))}),
            description_placeholders={'anzahl': str(len(W))})

    # ---------------------------------------------------------------- AUTOS_V1: der Ladestand je Auto
    async def _autos_laden(self):
        """-> [{id, name, mindest}] der Autos, die evcc der App nennt; [] ohne. Ein Gast ohne Namen zaehlt nicht."""
        from . import gesicht as _g
        try:
            async with asyncio.timeout(3):   # das Menue wartet nie lange auf eine App, die haengt
                d = _d((await _g.plan_in_anfrage(self.hass)).get('autos'))
        except Exception:   # noqa: BLE001 -- das Menue bleibt immer erreichbar, dann ohne diesen Punkt
            return []
        return [{'id': x['id'], 'name': str(x.get('name') or x['id']), 'mindest': x.get('mindest'), 'kein_auto': k == 'geraete'} for k in ('autos', 'geraete') for x in d.get(k) or []   # KEIN_AUTO_V1: geraete = in evcc ein Fahrzeug, aber kein Auto
                if isinstance(x, dict) and isinstance(x.get('id'), str) and x['id'] and x.get('kein_auto') is not True]

    async def _ladepunkte_laden(self):
        """LADEPUNKT_WAHL_V1: -> [{titel, rolle, aus}] der Auto-Ladepunkte, die evcc der App nennt; [] ohne oder bei nur einem. Ein Titel, den es zweimal gibt, laesst sich nicht abwaehlen und fehlt."""
        from . import gesicht as _g
        try:
            async with asyncio.timeout(3):
                d = _d((await _g.plan_in_anfrage(self.hass)).get('autos'))
        except Exception:   # noqa: BLE001 -- wie _autos_laden
            return []
        L = [x for x in d.get('ladepunkte') or [] if isinstance(x, dict) and isinstance(x.get('titel'), str) and x['titel']]
        T = [x['titel'] for x in L]
        return [x for x in L if T.count(x['titel']) == 1] if len(L) > 1 else []

    async def async_step_ladepunkte(self, user_input=None):
        """LADEPUNKT_WAHL_V1: was angehakt ist, zeigt und plant die App; die Wahl steht in der App, nicht hier."""
        if getattr(self, '_lp', None) is None:
            self._lp = await self._ladepunkte_laden()
        L = self._lp
        if not L:
            return self._nein('Die App antwortet gerade nicht, oder sie kennt nur einen Ladepunkt. Versuch es sp\u00e4ter noch einmal.')
        fest = next((x['titel'] for x in L if x.get('rolle') is True), None)
        an, fehler = [x['titel'] for x in L if x.get('aus') is not True], None
        if user_input is not None:
            an = [t for t in user_input.get('ladepunkte') or [] if t in {x['titel'] for x in L}]
            fehler = 'ladepunkt_fest' if fest is not None and fest not in an else 'ladepunkt_einer' if not an else None
            if fehler is None:
                from . import gesicht as _g
                aus = [x['titel'] for x in L if x['titel'] not in an]
                return await self._senden(_g.PFAD_LERNEN, {'art': 'evcc_ladepunkte', 'aus': aus, 'an': True, 'von': 'Einrichtung'},
                                          'Gespeichert. ' + ('Die App zeigt und plant jetzt: %s. In ein paar Minuten ist es \u00fcberall zu sehen.' % ', '.join(an) if aus else 'Die App zeigt und plant alle Ladepunkte.'))
        return self.async_show_form(step_id='ladepunkte', data_schema=vol.Schema({vol.Optional('ladepunkte', default=an): selector.SelectSelector(
            selector.SelectSelectorConfig(options=[selector.SelectOptionDict(value=x['titel'], label=x['titel']) for x in L], multiple=True, mode=selector.SelectSelectorMode.LIST))}),
            errors={'ladepunkte': fehler} if fehler else {}, description_placeholders={'fest': fest or ('mindestens einer. Welcher zu deiner Wallbox geh\u00f6rt, wei\u00df die App nicht. Lass ihn angehakt.' if str(self.hass.config.language).startswith('de') else 'at least one. The app does not know which one belongs to your wallbox. Leave that one ticked.')})

    def _soc_auswahl(self, alt):
        """jeder Sensor in Prozent, der ein Ladestand sein kann (Klasse battery oder ohne Klasse), nichts von der App selbst; der gewaehlte bleibt waehlbar, auch wenn er gerade fehlt."""
        from homeassistant.helpers import entity_registry as _er
        eigen = {e.entity_id for e in _er.async_get(self.hass).entities.values() if e.platform == DOMAIN}
        return sorted({z.entity_id for z in self.hass.states.async_all('sensor') if z.attributes.get('unit_of_measurement') == '%' and z.attributes.get('device_class') in (None, 'battery') and z.entity_id not in eigen} | ({alt} if alt else set()))

    async def async_step_autos_soc(self, user_input=None):
        """je Auto eine Seite mit einem freiwilligen Feld; gespeichert wird nach der letzten."""
        if not AUTOS_LADESTAND:
            return self._nein('ausgeschaltet')
        if getattr(self, '_soc', None) is None:
            L = await self._autos_laden()
            if not L:
                return self._nein('Die App kennt gerade kein Auto mit Namen. Lege es im Programm deiner Wallbox an, dann kannst du hier seinen Ladestand w\u00e4hlen.')
            self._soc = {'autos': L, 'nr': 0, 'neu': {k: v for k, v in _d(self.config_entry.options.get(AUTOS_SOC)).items() if isinstance(v, str)}}
        S = self._soc
        if user_input is not None:
            a = S['autos'][S['nr']]
            i, w, k = a['id'], user_input.get('ladestand'), user_input.get('kein_auto') is True
            S.setdefault('kein', {})[i] = k
            S['neu'].pop(i, None)
            if isinstance(w, str) and w and not k:
                S['neu'][i] = w
            S['nr'] += 1
            if S['nr'] >= len(S['autos']):
                from homeassistant.exceptions import HomeAssistantError
                from . import gesicht as _g
                for x in S['autos']:   # KEIN_AUTO_V1: die App rechnet damit, darum steht es dort und nicht hier. Erst mit dem Speichern: "Zurueck" und "Verwerfen" nehmen es sonst nicht mit
                    k = S['kein'].get(x['id'], x['kein_auto'])
                    if k == x['kein_auto']:
                        continue
                    try:
                        r = await _g.motor_befehl(self.hass, _g.PFAD_LERNEN, {'art': 'evcc', 'name': x['id'], 'titel': x['name'], 'an': k, 'von': 'Einrichtung'})
                    except HomeAssistantError as f:
                        r = {'grund': str(f)}
                    if _d(r).get('ok') is not True:
                        return self._nein('Das hat nicht geklappt, \u201e%s\u201c bleibt, wie es war. %s' % (x['name'], str(_d(r).get('grund') or _d(r).get('fehler') or 'Ist die App auf dem neuesten Stand?')))
                return self.async_create_entry(title='', data=dict(self.config_entry.options, **{AUTOS_SOC: S['neu']}))
        a = S['autos'][S['nr']]; alt = S['neu'].get(a['id'])
        return self.async_show_form(step_id='autos_soc', data_schema=vol.Schema({vol.Optional('ladestand', description={'suggested_value': alt} if alt else None):
            selector.EntitySelector(selector.EntitySelectorConfig(include_entities=self._soc_auswahl(alt))), vol.Required('kein_auto', default=(S.get('kein') or {}).get(a['id'], a['kein_auto'])): selector.BooleanSelector()}), description_placeholders={'auto': a['name'], 'nr': str(S['nr'] + 1), 'von': str(len(S['autos']))},
            last_step=S['nr'] + 1 == len(S['autos']))

    # ---------------------------------------------------------------- EIGENE_KACHEL_V1: was das Haus sonst noch auf der Seite sehen will
    async def _kachel_teile(self, eigen=True):   # eigen: mit den Namen, die der Mensch vergeben hat (KACHEL_NAME_V1)
        """-> {Kennung: Name} der Teile, in deren Fenster eigene Werte stehen koennen, nur solche mit Fenster im Anlagenbild (dort nurZeile und hausDa)."""
        res = await self.hass.async_add_executor_job(anzeige_lesen, self.hass.config.path(*ANZEIGE_DATEI))
        D = _d(res.get('anzeige')).get('dinge') if res.get('ok') else None
        hat = lambda r: bool([e for e in _d(r).get('entity_ids') or [_d(r).get('entity_id')] if isinstance(e, str) and e])   # wie _ids im Bild
        da = {d['id'] for d in D or [] if isinstance(d, dict) and isinstance(d.get('id'), str)}
        T = {d['id']: kacheln.NAMEN.get(d.get('platz') if d.get('platz') != 'heizkessel' or not (d.get('name') or d.get('text')) else None) or re.sub(r'\s*\(.*$', '', str(d.get('name') or d.get('text') or d['id'])) for d in D or [] if isinstance(d, dict) and isinstance(d.get('id'), str) and d.get('klasse') not in ('umgebung', 'verbraucher')}
        weg = {d['id'] for d in D or [] if isinstance(d, dict) and d.get('id') in T and d.get('art') == 'gezeigt' and not d.get('wort') and not d.get('geraet') and not any(hat(r) for r in _d(d.get('rollen')).values())}
        K = _d(res.get('anzeige')).get('kanten') if res.get('ok') else None
        vor = None
        while vor != weg:   # wie nurZeile: ein Teil ohne Messwert steht nur in der Zeile unter dem Bild, ausser es waermt etwas Sichtbares
            vor = set(weg)
            for k in K or []:
                if isinstance(k, dict) and k.get('seite') == 'waerme' and k.get('nach') in weg and k.get('von') in da and k.get('von') not in weg:
                    weg.discard(k['nach'])
        T = {i: n for i, n in T.items() if i not in weg}
        self._pv_paar = kacheln.pv_paar(D)   # PV_EINE_KACHEL_V1: die Module am Zusatzakku haben keine eigene Kachel mehr
        if self._pv_paar:
            T.pop(self._pv_paar[0], None)
        A = _d(_d(res.get('anzeige')).get('ableitungen')) if res.get('ok') else {}
        if any(hat(A.get(a)) for a in ('haus.ac_bus_w', 'haus.grundlast_kw')):
            T['#haus'] = 'Verbrauch'
        elif any(isinstance(d, dict) and d.get('klasse') == 'verbraucher' and d.get('art') != 'gezeigt' and hat(_d(d.get('rollen')).get('w')) for d in D or []):
            T['#haus'] = 'Ger\u00e4te'
        if not eigen:
            return T
        N = (await self.hass.async_add_executor_job(kacheln.alles, self.hass.config.path(*kacheln.DATEI)))[1]
        N = kacheln.namen_pv(N, self._pv_paar, (await self.hass.async_add_executor_job(anordnung_lesen, self.hass.config.path(*ANORDNUNG_DATEI)))[0])
        return {i: N.get(i) or n for i, n in T.items()}

    def _bei_pv(self, k):   # PV_EINE_KACHEL_V1: was im Fenster der Module am Zusatzakku stand, steht jetzt im Fenster der PV
        return dict(k, bei=self._pv_paar[1]) if self._pv_paar and k.get('bei') == self._pv_paar[0] else k

    async def _schaltet_app(self, eid):
        """KACHEL_SCHALTER_V1: wer in der App diesen Schalter schon stellt, sonst None. Antwortet die App nicht, weiss es niemand: dann None, in Home Assistant geht das Schalten ja auch."""
        if not eid:
            return None
        st = await standort_holen(self.hass)
        S = _d(st.get('schreibt'))   # SCHREIBT_V1: alles, was die App stellt; eine aeltere App nennt nur Geraete und Griffe
        if eid in S:
            return str(S[eid] or 'die App')
        return schaltet_schon(vorhandene(st, getattr(self._k(), 'data', None)) + stellwege_griffe(st), {'x': eid})

    async def async_step_kacheln(self, user_input=None):
        """eine vorhandene Kachel oder eine neue; ohne vorhandene geht es gleich zur neuen"""
        if not KACHELN:
            return self._nein('ausgeschaltet')
        pfad = self.hass.config.path(*kacheln.DATEI)
        L, grund = await self.hass.async_add_executor_job(kacheln.lesen, pfad)
        if grund:   # nie ueber etwas schreiben, das niemand lesen kann
            return self._nein(grund + '. Die Datei %s lies bitte aus einer Sicherung zur\u00fcck oder l\u00f6sche sie.' % '/'.join(kacheln.DATEI))
        wahl = _d(user_input).get('kachel')
        if not L or wahl:
            self._kachel = next((k for k in L if k['id'] == wahl), None)
            self._fuer = self._kachel['id'] if self._kachel else ''   # jede Kachel ist ihre eigene Frage: Eingaben der einen gelten nicht fuer die naechste
            return await self.async_step_kachel()
        T = await self._kachel_teile()
        O = [selector.SelectOptionDict(value=k['id'], label='%s \u00b7 %s' % (k['name'], 'im Fenster \u201e%s\u201c' % T[k['bei']] if k.get('bei') in T else 'eigene Kachel')) for k in map(self._bei_pv, L)]
        if len(L) < kacheln.MAX_KACHELN:
            O.append(selector.SelectOptionDict(value=KACHEL_NEU, label='Neue Kachel'))
        return self.async_show_form(step_id='kacheln', data_schema=vol.Schema({vol.Optional('kachel'): selector.SelectSelector(selector.SelectSelectorConfig(options=O, mode=selector.SelectSelectorMode.LIST))}),
                                    errors={} if user_input is None else {'kachel': 'waehlen'}, last_step=False)

    async def async_step_kachel(self, user_input=None):
        alt, fehler = getattr(self, '_kachel', None), {}
        T = await self._kachel_teile()
        if user_input is not None:
            async with _KACHEL_SPERRE:   # zwei Fenster zugleich: jedes liest den Stand, den das andere geschrieben hat
                pfad = self.hass.config.path(*kacheln.DATEI)
                L, grund = await self.hass.async_add_executor_job(kacheln.lesen, pfad)
                if grund:
                    return self._nein(grund)
                da = alt is not None and any(k['id'] == alt['id'] for k in L)
                if alt is not None and user_input.get('entfernen') is True:
                    k, neu = None, [x for x in L if x['id'] != alt['id']]
                else:
                    k, fehler = kacheln.bauen(user_input, alt['id'] if alt is not None else kacheln.kennung(L))
                    if not da and not fehler and len(L) >= kacheln.MAX_KACHELN:   # ein zweites Fenster hat inzwischen die letzte angelegt
                        fehler = {'base': 'kachel_voll'}
                    wer = await self._schaltet_app(k.get('schalter')) if k and not fehler else None   # KACHEL_SCHALTER_V1
                    if wer:
                        fehler = {'schalter': 'kachel_steuert'}
                    if k and not fehler and (alt is None or k['name'] != alt['name']) and any(x['id'] != k['id'] and x['name'].casefold() == k['name'].casefold() for x in L):
                        fehler = {'name': 'kachel_doppelt'}
                    neu = [k if x['id'] == k['id'] else x for x in L] if da and k else L + [k]
                if not fehler:
                    if await self._kacheln_sichern(pfad, neu):
                        self.gespeichert = '\u201e%s\u201c ist entfernt. Die Werte bleiben in Home Assistant.' % alt['name'] if k is None else (
                            '\u201e%s\u201c ist gespeichert und steht %s auf der Seite Strom + W\u00e4rme. Ist sie gerade offen, dauert es dort ein paar Minuten.' % (k['name'], 'im Fenster \u201e%s\u201c' % T[k['bei']] if k.get('bei') in T else 'als eigene Kachel'))
                        return self._kacheln_fertig()
                    fehler = {'base': 'kachel_speichern'}
        w = self._bei_pv(dict(alt or {}, **(user_input or {})) if user_input is None or alt is None else user_input)
        def feld(name, sel, pflicht=False, sonst=None):
            v = w.get(name, sonst)
            return {(vol.Required if pflicht else vol.Optional)(name, **({'description': {'suggested_value': v}} if v not in (None, '', []) else {})): sel}
        wahl = lambda O: selector.SelectSelector(selector.SelectSelectorConfig(options=[selector.SelectOptionDict(value=a, label=b) for a, b in O], mode=selector.SelectSelectorMode.DROPDOWN))
        orte = [(KACHEL_ALLEIN, 'Als eigene Kachel')] + [(i, 'Im Fenster \u201e%s\u201c' % n) for i, n in T.items()]
        if w.get('bei') and w['bei'] not in dict(orte):   # das Teil fehlt gerade: bis es wieder da ist, steht die Kachel fuer sich; der Ort bleibt eingetragen, bis der Mensch ihn aendert
            orte.append((w['bei'], 'Im Fenster einer Kachel, die gerade fehlt'))
        proz = sorted(z.entity_id for z in self.hass.states.async_all(('sensor', 'number', 'input_number')) if z.attributes.get('unit_of_measurement') == '%')
        proz += [w['pegel']] if w.get('pegel') and w['pegel'] not in proz else []
        S = {**feld('name', selector.TextSelector(), True), **feld('bei', wahl(orte), True, KACHEL_ALLEIN),
             **feld('haupt', selector.EntitySelector(selector.EntitySelectorConfig(domain=list(kacheln.ARTEN)))),
             **feld('werte', selector.EntitySelector(selector.EntitySelectorConfig(domain=list(kacheln.ARTEN), multiple=True))),
             **feld('schalter', selector.EntitySelector(selector.EntitySelectorConfig(domain=list(kacheln.SCHALTER_ARTEN)))),   # KACHEL_SCHALTER_V1
             **(feld('pegel', selector.EntitySelector(selector.EntitySelectorConfig(include_entities=proz))) if proz else {}),
             vol.Optional('melden', default=not (alt or {}).get('still') if user_input is None else user_input.get('melden', True)): selector.BooleanSelector(),
             **feld('bild', wahl([('ohne', 'Ohne Bild')] + list(kacheln.BILDER.items())), False, 'ohne')}
        if alt is not None:
            S[vol.Optional('entfernen', default=False)] = selector.BooleanSelector()
        self._an_pflicht = {'name'}   # FELD_LEER_V1: ohne Namen keine Kachel, die Seite sagt es am Feld
        return self.async_show_form(step_id='kachel', data_schema=vol.Schema(S), errors=fehler or None, last_step=True)

    async def async_step_kacheln_namen(self, user_input=None):
        """KACHEL_NAME_V1: ein Feld je Kachel, die die App selbst zeigt, auch je zusammengelegte; leer = der Name der App. Eigene Kacheln tragen ihren Namen selbst."""
        if not KACHELN:
            return self._nein('ausgeschaltet')
        pfad = self.hass.config.path(*kacheln.DATEI)
        T, fehler = await self._kachel_teile(False), {}
        async with _KACHEL_SPERRE:
            L, N, grund = await self.hass.async_add_executor_job(kacheln.alles, pfad)
            if grund:   # nie ueber etwas schreiben, das niemand lesen kann
                return self._nein(grund + '. Die Datei %s lies bitte aus einer Sicherung zur\u00fcck oder l\u00f6sche sie.' % '/'.join(kacheln.DATEI))
            A, _g = await self.hass.async_add_executor_job(anordnung_lesen, self.hass.config.path(*ANORDNUNG_DATEI))
            N, zu = kacheln.namen_pv(N, self._pv_paar, A), dict([self._pv_paar] if self._pv_paar else [])
            if zu and N.get(self._pv_paar[0]):   # ein Name von frueher: er steht noch an der eigenen Kachel dieser Module und laesst sich hier leeren
                T[self._pv_paar[0]] = kacheln.NAMEN['pv_zusatzakku']
            for art in ('quer', 'hoch'):
                for g in _l(_d(_d(A).get(art)).get('gruppen')):
                    da = list(dict.fromkeys(zu.get(i, i) for i in _l(g) if zu.get(i, i) in T and (i not in zu or zu[i] in g)))   # wie im Bild: fehlt ein Teil gerade, zaehlen die uebrigen
                    if len(da) > 1:
                        T.setdefault(kacheln.gruppe(da), ' + '.join(T[i] for i in da))
            if not T:
                return self._nein('Die App zeigt noch keine Kacheln. Richte zuerst dein Haus ein.')
            if user_input is None:
                self._namen_felder = {}   # Feld -> (Kennung, Name der App, Name beim Oeffnen); das Feld heisst wie die Kachel bei der App
                for i, n in T.items():
                    f = n + (' (zusammengelegt)' if i[0] == '@' else '')
                    self._namen_felder[f if f not in self._namen_felder else '%s (%d)' % (f, len(self._namen_felder) + 1)] = (i, n, N.get(i, ''))
            F = self._namen_felder
            if user_input is not None:
                neu = {f: ' '.join(str(user_input.get(f) or '').split()) for f in F}
                neu = {f: w if any(z.isprintable() for z in w) else '' for f, w in neu.items()}   # nur Unsichtbares ist kein Name
                neu = {f: '' if w == F[f][1] else w for f, w in neu.items() if w != F[f][2]}   # nur was hier geaendert wurde: ein zweites Fenster behaelt, was es gespeichert hat
                M = {i: w for i, w in dict(N, **{F[f][0]: w for f, w in neu.items()}).items() if w}
                heisst = [k['name'].casefold() for k in L] + [(M.get(i) or n).casefold() for i, n in T.items()]
                app = [n.casefold() for n in T.values()]   # heissen zwei schon bei der App gleich, darf man dahin zurueck
                doppelt = lambda f, w: heisst.count((w or F[f][1]).casefold()) > (1 if w else max(1, app.count(F[f][1].casefold())))
                fehler = {f: 'kachel_lang' if len(w) > kacheln.MAX_NAME else 'kachel_doppelt' for f, w in neu.items() if len(w) > kacheln.MAX_NAME or doppelt(f, w)}
                if not fehler:
                    if await self._kacheln_sichern(pfad, L, M):
                        self.gespeichert = 'Die Namen sind gespeichert und stehen auf der Seite Strom + W\u00e4rme. Ist sie gerade offen, dauert es dort ein paar Minuten.'
                        return self._kacheln_fertig()
                    fehler = {'base': 'kachel_speichern'}
        w = {f: user_input.get(f) for f in F} if user_input is not None else {f: x[2] for f, x in F.items()}
        return self.async_show_form(step_id='kacheln_namen', data_schema=vol.Schema({vol.Optional(f, description={'suggested_value': w[f]} if w[f] else None): selector.TextSelector() for f in F}),
                                    errors=fehler or None, last_step=True)

    async def _kacheln_sichern(self, pfad, L, namen=None):   # nur unter _KACHEL_SPERRE
        try:
            await self.hass.async_add_executor_job(kacheln.schreiben, pfad, L, namen)
            return True
        except (OSError, ValueError) as x:
            LOGGER.error('Kacheln: nicht gespeichert -- %s', type(x).__name__)
            return False

    def _kacheln_fertig(self):
        return self.async_create_entry(title='', data=dict(self.config_entry.options))

    # ---------------------------------------------------------------- FAHRTAG_V1: woran erkennt die App, dass ein Auto gebraucht wird?
    async def async_step_fahrtag(self, user_input=None):
        """je Auto eine Seite mit einem freiwilligen Feld; danach zeigt fahrtag_zeigt, was die App daraus liest."""
        if not ft.FAHRTAG:
            return self._nein('ausgeschaltet')
        if getattr(self, '_ftg', None) is None:
            L = [x for x in await self._autos_laden() if not x.get('kein_auto')]   # KEIN_AUTO_V1
            if not L:
                return self._nein('Die App kennt gerade kein Auto mit Namen. Lege es im Programm deiner Wallbox an, dann kannst du es hier w\u00e4hlen.')
            o = _d(self.config_entry.options.get(ft.OPTION))
            self._ftg = {'autos': L, 'nr': 0, 'neu': ft.wahl(self.config_entry.options), 'anpassen': o.get('anpassen') is True}
            if not ft.auswahl(self.hass, [x for v in self._ftg['neu'].values() for x in v]):
                self._ftg = None
                return self._nein('In Home Assistant gibt es daf\u00fcr noch nichts. Am Android-Handy schaltest du den Wecker in der Home-Assistant-App unter Einstellungen, Companion App, '
                                  'Sensoren verwalten ein. Sonst lege unter Einstellungen, Ger\u00e4te & Dienste, Helfer einen Schalter an.')
        S = self._ftg
        if user_input is not None:
            i, w = S['autos'][S['nr']]['id'], user_input.get('quellen')
            S['neu'] = {k: v for k, v in S['neu'].items() if k != i}
            if isinstance(w, list) and w:
                S['neu'][i] = [x for x in w if isinstance(x, str)][:ft.QUELLEN_MAX]
            S['nr'] += 1
            if S['nr'] >= len(S['autos']):
                return await self.async_step_fahrtag_zeigt() if S['neu'] else self._ftg_fertig(False)
        a = S['autos'][S['nr']]; alt = S['neu'].get(a['id'])
        return self.async_show_form(step_id='fahrtag', data_schema=vol.Schema({vol.Optional('quellen', description={'suggested_value': alt} if alt else None):
            selector.EntitySelector(selector.EntitySelectorConfig(include_entities=ft.auswahl(self.hass, alt or []), multiple=True))}),
            description_placeholders={'auto': a['name'], 'nr': str(S['nr'] + 1), 'von': str(len(S['autos']))}, last_step=False)

    def _ftg_fertig(self, anpassen):
        neu = {k: v for k, v in self.config_entry.options.items() if k != ft.OPTION}
        if self._ftg['neu'] or ft.OPTION in self.config_entry.options:   # leer bleibt es stehen, damit die App erfaehrt, dass nichts mehr gilt
            neu[ft.OPTION] = {'autos': self._ftg['neu'], 'anpassen': anpassen}
        return self.async_create_entry(title='', data=neu)

    async def async_step_fahrtag_zeigt(self, user_input=None):
        """was die App gerade liest, und ob sie Ladeplaene in evcc aendern darf"""
        S = self._ftg
        if user_input is not None:
            return self._ftg_fertig(user_input.get('anpassen') is True)
        A = await ft.vorschau(self.hass, self.config_entry, S['neu'])
        return self.async_show_form(step_id='fahrtag_zeigt', data_schema=vol.Schema({vol.Required('anpassen', default=S['anpassen']): selector.BooleanSelector()}),
                                    description_placeholders={'liste': '\n'.join('- **%s**: %s' % (x['name'], ft.satz(self.hass, A[x['id']], S['neu'].get(x['id']))) for x in S['autos'] if x['id'] in A) + ''.join(
                                        '\n\n\u26a0\ufe0f F\u00fcr %s ist in evcc keine Mindestladung eingestellt. Mit ihr bleibt immer genug f\u00fcr eine ungeplante Fahrt im Auto.' % x['name'] for x in S['autos'] if x['id'] in A and x['mindest'] == 0)}, last_step=True)

    # ---------------------------------------------------------------- ZUGANG_APP_V1: Zugaenge ohne Datei
    async def async_step_zugaenge(self, user_input=None):
        if not ZUGANG:
            return self._nein('ausgeschaltet')
        if user_input is not None and getattr(self, '_zug', None) is not None:
            B, f_ = zug_auftraege(self._zug, user_input)
            if f_:
                return self._nein(f_)
            if not B:
                return self._fertig('Nichts ge\u00e4ndert.')
            von, ok_ = await self._von(), []
            for b in B:
                try:
                    res = await motor_befehl(self.hass, PFAD_ZUGANG, dict(b, von=von))
                except HomeAssistantError as x:
                    res = {'ok': False, 'grund': str(x)}
                if res.get('ok') is False:
                    return self._nein('%s%s' % (res.get('grund'), ('. Schon gespeichert: %s. %s' % (', '.join(ok_), ZUG_NEUSTART)) if ok_ else ''))
                ok_.append(zug_was(b))
            return self._fertig('%s.\n%s' % (', '.join(ok_), ZUG_SELBST if await self._app_neu_starten() else ZUG_NEUSTART))
        try:
            res = await motor_befehl(self.hass, PFAD_ZUGANG, {'aktion': 'zeigen', 'von': await self._von()})
        except HomeAssistantError as x:
            res = {'ok': False, 'grund': str(x)}
        if res.get('ok') is False:
            return self._fertig(ZUG_FEST) if ZUG_FEST_GRUND in str(res.get('grund')) else self._nein(res.get('grund'))   # ZUG_FEST_V1: kein Fehler, es gibt hier nur nichts einzutragen
        self._zug = res
        F = {}
        ev_u, ev_ = ((res.get('zugaenge') or {}).get('evcc') or {}).get('url'), []   # EVCC_ABGLEICH_V1
        ev_k = zug_quelle(res, 'evcc') == 'konfig' and not ev_u   # EVCC_KONFIG_V1: die Adresse aus dem Konfigurationsordner nennt die App nicht, die evcc-Integration kennt sie meist auch
        if ev_k:
            ev_u = self._evcc_mit().get('evcc')
        if ev_u:
            S_ = await evcc_schalter(self.hass, ev_u)
            st_ = await standort_holen(self.hass) if S_ else {}
            L_ = evcc_umstellen(S_, st_.get('steller'), st_.get('geraete_vorlagen'), akku_stellt(self._zustand())) if S_ else None
            ev_ = ([] if ev_k else ['\u26a0\ufe0f evcc antwortet dort gerade nicht.']) if S_ is None else [evcc_umstellen_text(L_) or '\u2713 In evcc steuert nichts gegen die App.'] if L_ is not None else []
            if L_ == [] and _d(st_.get('steller')).get('hausakku') is not None and S_.get('modus_extern'):
                ev_ = []   # FREMD_AKKU_V1: den Modus kann die App selbst gesetzt haben oder ein anderes Programm -- von hier aus nicht zu unterscheiden, also kein Haken
        if ev_u or ev_k:
            ev_ += evcc_vergleich(res.get('evcc_abgleich'))
        vs_ = ''   # EVCC_VORSCHLAG_V1
        if zug_quelle(res, 'evcc') != 'konfig':
            alt = ((res.get('zugaenge') or {}).get('evcc') or {}).get('url') or ''
            vs_ = self._evcc_aus_ha() if EVCC_VORSCHLAG and not alt and not ((res.get('zugaenge') or {}).get('evcc') or {}).get('entfernt') else ''   # EVCC_VORSCHLAG_V1; EVCC_WEG_V1: entfernt heisst, der Mensch will sie nicht
            F[vol.Optional('evcc', description={'suggested_value': alt or vs_})] = selector.TextSelector(selector.TextSelectorConfig(type=selector.TextSelectorType.URL))
            if zug_quelle(res, 'evcc') == 'app':
                F[vol.Optional('evcc_weg', default=False)] = selector.BooleanSelector()
        if zug_quelle(res, 'tibber') != 'konfig':
            F[vol.Optional('tibber')] = selector.TextSelector(selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD))
            if zug_quelle(res, 'tibber') == 'app':
                F[vol.Optional('tibber_weg', default=False)] = selector.BooleanSelector()
        if zug_quelle(res, 'schreiber') != 'konfig':
            an = ((res.get('zugaenge') or {}).get('schreiber') or {}).get('an') or []
            if not set(res.get('vorgabe_ohne_rechner') or []) <= set(an):   # UEB_FUEHRT_V1: macht sie schon alles, ist der Schalter nur eine Frage zu viel
                F[vol.Optional('alles', default=False)] = selector.BooleanSelector()
            F[vol.Optional('teile', default=[n for n in an if n in ZUG_TEILE])] = selector.SelectSelector(selector.SelectSelectorConfig(
                options=[selector.SelectOptionDict(value=n, label=ZUG_TEILE[n]) for n in zug_teile(res)], multiple=True, mode=selector.SelectSelectorMode.LIST))
        return self.async_show_form(step_id='zugaenge', data_schema=vol.Schema(F), description_placeholders={
            'text': zug_text(res) + (('\n' + EVCC_VORSCHLAG_TEXT % vs_) if vs_ else '') + ''.join('\n\n' + t for t in ev_)})

    # ---------------------------------------------------------------- Geraete
    async def async_step_geraete(self, user_input=None):
        k = self._k()
        if k is None:
            return self.async_abort(reason='motor_fehlt')
        if user_input is None:
            await self._geraete_laden(k)
            if not self._liste:
                return self.async_abort(reason='keine_geraete')
        else:
            self._x = next((x for x in self._liste if x['stellweg'] == user_input.get(GERAET_FRAGE)), None)
            if self._x is not None:
                return await self.async_step_geraet()
        S = vol.Schema({vol.Optional(GERAET_FRAGE): selector.SelectSelector(selector.SelectSelectorConfig(
            options=[selector.SelectOptionDict(value=x['stellweg'], label=geraet_label(x)) for x in self._liste], mode=selector.SelectSelectorMode.LIST))})
        return self.async_show_form(step_id='geraete', data_schema=S, errors={} if user_input is None else {GERAET_FRAGE: 'waehlen'})

    async def _geraete_laden(self, k):
        await k.async_refresh()
        st = await standort_holen(self.hass)
        _gf.app_kann_lesen(st)   # WERTE_IM_BETRIEB_V1: "Werte aendern" am eingeschalteten Geraet haengt an der App
        self._st = st if st.get('ok') else {}
        self._liste = geraete_liste(k.data, self._st)

    async def async_step_geraet(self, user_input=None):
        x, k = self._x, self._k()
        return self.async_show_menu(step_id='geraet', menu_options=geraet_menue(k.data if k is not None else None, x), description_placeholders={'name': x['name'], 'stand': geraet_label(x)})

    async def _bestaetigt(self, sid, frage, user_input, weiter, ph=None):
        if user_input is not None:
            if user_input.get(frage) is True:
                return await weiter()
            return self._fertig('Nichts ge\u00e4ndert.')
        return self.async_show_form(step_id=sid, data_schema=vol.Schema({vol.Required(frage, default=False): selector.BooleanSelector()}),
                                    description_placeholders=ph if ph is not None else {'name': self._x['name']})

    async def _griff_nein(self, x):
        """GRIFF_BESTAND_V1: weder testen noch einschalten, solange der Schalter nicht kann, was er soll: der Test bestuende, und die App hielte die Waermepumpe danach fuer gesperrt."""
        t = griff_passt_nicht(self.hass, await standort_holen(self.hass), x['stellweg']) if x['stellweg'] in GRIFF_PLATZ else ''
        return self._nein('%s. \u00c4ndere es unter \u201eAlles noch einmal durchgehen\u201c.' % t) if t else None

    async def async_step_stellweg_test(self, user_input=None):
        x = self._x
        if 'stellweg_test' not in aktionen(x):
            return self._nein('Der Schalt-Test geht nur, solange das Ger\u00e4t nicht eingeschaltet ist.')
        if (r_ := await self._griff_nein(x)) is not None:
            return r_
        if TEST_ZEIGEN:   # SCHALT_TEST_ANZEIGE_V1: laeuft er schon, zeigen statt noch einmal starten; laeuft ein anderer, sagen welcher
            r_ = await schalt_test_holen(self.hass)
            sw_, e_ = sa.juengster(r_.get('tests'))
            if sa.laeuft(e_):
                return await self._test_zeigen(sw_, e_) if sw_ == x['stellweg'] else self._nein(
                    'Gerade l\u00e4uft der Schalt-Test von %s. Danach geht es mit %s.' % (sa.glatt(e_.get('name')), x['name']))

        x['echt'] = {}
        if ECHT_TEST and isinstance(_d(_d(self._k().data if self._k() is not None else None).get('schutz')).get('nur_zeigen'), bool):   # eine aeltere App wuerde bei der Frage davor gleich testen
            return await self._test_fragen(x, user_input)
        return await self._bestaetigt('stellweg_test', JA_TEST_FS if _d(_d(x.get('block')).get('schalten')).get('art') == 'fernstart' else JA_TEST, user_input, self._test_los, {'name': x['name'], 'was': '%s\n\n%s' % (TEST_STILL, TEST_AN if x['scharf'] else TEST_DAVOR)})

    async def _test_fragen(self, x, user_input):
        """ECHT_TEST_V1 (24.12.2026, Ansage des Nutzers "ein Test ist ein Test"): vorher sagt die App, was gleich wirklich passiert und wie lange; geht es gerade nicht, warum und ab wann. Haelt
        nur eine Regel des Hauses auf, geht es ausdruecklich trotzdem, fuer diesen einen Test. Ohne Probelauf bleibt der stille Test, und der Vorbehalt steht danach im Ergebnis."""
        if user_input is not None and x.get('wahl') and user_input.get(TEST_FRAGE) in x['wahl']:
            w = user_input[TEST_FRAGE]
            if w == 'spaeter':
                return self._fertig('Nichts ge\u00e4ndert.')
            x['echt'] = {'jetzt': {'echt': True}, 'trotz': {'echt': True, 'trotz': True}}.get(w, {})
            return await self._test_los()
        try:
            a = await self._befehl(PFAD_STELLWEG_TEST, {'stellweg': x['stellweg'], 'vorschau': True, 'von': await self._von(), **({'erneuern': True} if x['scharf'] else {})})   # FRAGE_SCHARF_V1: ohne das Wort lehnt die App die Frage an einem eingeschalteten Geraet ab
        except HomeAssistantError as f:
            return self._nein(f)
        v = _d(a.get('vorschau'))
        if a.get('ok') is False or not v:
            return self._nein(a.get('grund'))
        W, was = [], v.get('was')
        if v.get('geht') is True:
            W.append(('jetzt', 'Jetzt testen'))
        else:
            ab = sa.uhr(v.get('ab'), dt_util.now())
            was = '%s.%s' % (str(v.get('grund') or 'Der Test geht jetzt nicht').rstrip('.'), ' Voraussichtlich geht es ab %s Uhr.' % ab if ab else '')
            if v.get('trotz'):
                was += '\n\n**Trotzdem jetzt testen:** %s' % v['trotz']
                W.append(('trotz', 'Trotzdem jetzt testen'))
        if not x['scharf']:
            W.append(('still', 'Nur die Verbindung pr\u00fcfen, ohne Probelauf (der erste echte Start steht dann noch aus)'))
        W.append(('spaeter', 'Sp\u00e4ter'))
        x['wahl'] = [w for w, _t in W]
        return self.async_show_form(step_id='stellweg_test', data_schema=vol.Schema({vol.Required(TEST_FRAGE, default='spaeter'): selector.SelectSelector(selector.SelectSelectorConfig(
            options=[selector.SelectOptionDict(value=w, label=t) for w, t in W], mode=selector.SelectSelectorMode.LIST))}), description_placeholders={'name': x['name'], 'was': '%s\n\n%s' % (was, TEST_AN if x['scharf'] else TEST_DAVOR)})

    async def _test_los(self):
        x = self._x

        async def los():
            r_ = await senden()
            if TEST_ZEIGEN and r_.get('reason') == 'erledigt':   # SCHALT_TEST_ANZEIGE_V1: gestartet -> ab hier zeigen; eine App ohne die Auskunft: Meldung wie bisher
                e_ = sa.eintrag((await schalt_test_holen(self.hass, x['stellweg'])).get('tests'), x['stellweg'])
                if e_ is not None:
                    return await self._test_zeigen(x['stellweg'], e_)
            return r_

        async def senden():
            if x.get('steller') == STELLER_EIGEN:   # RAHMEN_GERAET_V1: der Motor prueft scharf und Steller; erneuert sich danach selbst
                return await self._senden(PFAD_STELLWEG_TEST, {'stellweg': x['stellweg'], 'erneuern': bool(x['scharf']), 'von': await self._von(), **x['echt']},
                                          'Schalt-Test von %s gestartet (einige Minuten). Ist er bestanden, %s' % (x['name'], 'kannst du ihn einschalten.' if x.get('hand_aus') else 'stimmt die App das Autoladen danach von selbst ab.'))
            if x['scharf']:   # ERNEUERN_APP_V1
                return await self._senden(PFAD_STELLWEG_TEST, {'stellweg': x['stellweg'], 'erneuern': True, 'von': await self._von(), **x['echt']},
                                          'Schalt-Test von %s gestartet. Danach schaltet das Ger\u00e4t wieder nach Plan.' % x['name'])
            return await self._senden(PFAD_STELLWEG_TEST, {'stellweg': x['stellweg'], 'von': await self._von(), **x['echt']},
                                      'Schalt-Test von %s gestartet. Ist er bestanden, kannst du das Ger\u00e4t einschalten.' % x['name'])
        return await los()

    # ---------------------------------------------------------------- SCHALT_TEST_ANZEIGE_V1: zusehen, Ergebnis, Uebersicht (nur lesend)
    async def _test_zeigen(self, sw, e):
        self._t = {'sw': sw, 'e': e, 'text': sa.text_lauf(e, dt_util.now()), 'task': None}
        return await (self.async_step_test_lauf() if sa.laeuft(e) else self.async_step_test_ergebnis())

    async def _test_warten(self, t):
        """fragt die App, bis es etwas Neues zu zeigen gibt (ein Schritt, ein Wert, das Ende) oder TEST_NEU_S um sind. Schliesst jemand den Dialog, bricht
        Home Assistant nur diese Aufgabe ab -- der Test in der App laeuft weiter. Schweigt die App laenger als TEST_STUMM_S, hoert der Dialog auf zu warten."""
        uhr = self.hass.loop.time
        t0, gut = uhr(), t.setdefault('gut', uhr())
        while True:
            await asyncio.sleep(TEST_TAKT_S)
            e = sa.eintrag((await schalt_test_holen(self.hass, t['sw'])).get('tests'), t['sw'])
            if e is not None:
                gut = t['gut'] = uhr()
            elif uhr() - gut > TEST_STUMM_S:
                t['stumm'] = True
                return
            neu = e is not None and sa.bild(e) != sa.bild(t['e'])
            t['e'] = e if e is not None else t['e']
            if neu or uhr() - t0 >= TEST_NEU_S:
                t['text'] = sa.text_lauf(t['e'], dt_util.now())
                return

    async def async_step_test_lauf(self, user_input=None):
        """der laufende Test: HA ruft diesen Schritt nach jedem _test_warten und bei jedem Nachfragen der Oberflaeche -- der Text steht in self._t und aendert
        sich nur dort (sonst fragte die Oberflaeche ohne Ende nach)."""
        t = self._t
        if t['task'] is not None and t['task'].done():
            t['task'] = None
        if t['task'] is None:
            if not sa.laeuft(t['e']) or t.get('stumm'):
                return self.async_show_progress_done(next_step_id='test_ergebnis')
            t['task'] = self.hass.async_create_task(self._test_warten(t), 'energiesteuerung schalt_test')
        return self.async_show_progress(step_id='test_lauf', progress_action='schalt_test', progress_task=t['task'],
                                        description_placeholders={'name': sa.glatt(t['e'].get('name')), 'stand': t['text']})

    async def async_step_test_ergebnis(self, user_input=None):
        """nach dem Test (oder aus der Uebersicht): Ergebnis, Grund, Schritte -- und was man jetzt tun kann."""
        t = self._t
        if t is None:
            return await self.async_step_tests()
        k = self._k()
        if k is not None:
            await self._geraete_laden(k)
        self._x = next((x for x in self._liste if x['stellweg'] == t['sw']), None)
        x, w, m = self._x, sa.wort(t['e']), []
        danach, haus, self.laeuft_schon = '', False, False
        if t.get('stumm'):
            danach = sa.STUMM
        elif x is not None:
            A = aktionen(x)
            if w == 'bestanden' and x['stellweg'] == RAHMEN_SW and not x.get('hand_aus'):
                danach = 'Die App stimmt das Autoladen jetzt von selbst ab. Hier ist nichts mehr zu tun.'
            elif w == 'bestanden' and 'scharf_an' in A and an_gesperrt(k.data if k is not None else None, x['stellweg'], t['e'], dt_util.now()):   # AN_GESPERRT_V1: kein Knopf, den die App ablehnt
                art = an_gesperrt(k.data, x['stellweg'], t['e'], dt_util.now())
                haus = art == 'haus'
                danach = {'aus': 'Danach hat die App das Ger\u00e4t ausgeschaltet. Vor dem Einschalten braucht es einen neuen Schalt-Test.',
                          'alt': 'Er gilt nicht mehr: Er ist \u00e4lter als 30 Tage, oder das Ger\u00e4t wird jetzt anders geschaltet. Vor dem Einschalten braucht es einen neuen Schalt-Test.',
                          'haus': 'Einschalten l\u00e4sst es sich hier trotzdem nicht: In den Angaben zu deinem Haus ist es gesperrt.'}[art]
            elif w == 'bestanden' and 'scharf_an' in A:
                m.append('scharf_an')
                danach = 'Jetzt kannst du das Ger\u00e4t einschalten.'
            elif w == 'bestanden' and x['scharf']:
                danach = 'Das Ger\u00e4t schaltet wieder nach Plan. Hier ist nichts mehr zu tun.'
            elif w == 'fehl' and x['scharf']:   # FREMD_KLAR_V1: die Automatik bleibt an (ein frueherer Test war bestanden, Wasser und Haus sollen nicht kalt werden) -- gesagt, mit dem Weg zum Ausschalten
                danach = ' '.join(t_ for t_ in ('Die Automatik ist trotzdem noch an, weil ein fr\u00fcherer Test bestanden war.', sa.fremd_satz(t['e'], True)) if t_)
                if 'scharf_aus' in A:
                    m.append('scharf_aus')
            elif w == 'fehl':
                danach = sa.fremd_satz(t['e'], False)
            self.laeuft_schon = w == 'bestanden' and 'scharf_an' not in m and (x['scharf'] or x['stellweg'] == RAHMEN_SW and not x.get('hand_aus'))   # WEG_FERTIG_V1: nach dem Test ist nichts mehr zu tun, die Seite zeigt den Weg bis zum Ende
            if 'stellweg_test' in A and 'stellweg_test' not in m and not haus:   # NOCH_EINMAL_V1 (Ansage 24.12.2026): von jedem Ergebnis aus geht es gleich noch einmal, auch nach einem bestandenen Test
                m.append('stellweg_test')
        text = danach if t.get('stumm') else sa.text_ergebnis(t['e'], dt_util.now(), danach, an=x is not None and bool(x['scharf']))
        return self.async_show_menu(step_id='test_ergebnis', menu_options=m + ['tests', 'init'],
                                    description_placeholders={'name': sa.glatt(t['e'].get('name')), 'stand': text})

    async def async_step_test_ansehen(self, user_input=None):
        r = await schalt_test_holen(self.hass, self._x['stellweg'])
        e = sa.eintrag(r.get('tests'), self._x['stellweg'])
        if e is None and r.get('ok'):
            return self._fertig('Zu diesem Schalt-Test liegt kein Ergebnis mehr vor. Willst du sichergehen, teste noch einmal.')
        return self._nein('Die App antwortet gerade nicht. Bitte gleich noch einmal.') if e is None else await self._test_zeigen(self._x['stellweg'], e)

    async def async_step_tests(self, user_input=None):
        """alle Schalt-Tests, auch die, die die App von allein macht (Hausakku, Ladeziel, Zusatzakku)."""
        r = await schalt_test_holen(self.hass)
        T = r.get('tests')
        if not sa.reihe(T):
            return self._fertig('Hier ist noch kein Schalt-Test aufgeschrieben.') if r.get('ok') else self._nein('Die App antwortet gerade nicht. Bitte gleich noch einmal.')
        if user_input is not None and sa.eintrag(T, user_input.get(TEST_WAHL)) is not None:
            return await self._test_zeigen(user_input[TEST_WAHL], T[user_input[TEST_WAHL]])
        j = dt_util.now()
        return self.async_show_form(step_id='tests', errors={} if user_input is None else {TEST_WAHL: 'waehlen'}, data_schema=vol.Schema({vol.Optional(TEST_WAHL): selector.SelectSelector(selector.SelectSelectorConfig(
            options=[selector.SelectOptionDict(value=sw, label=sa.label(T[sw], j)) for sw in sa.reihe(T)], mode=selector.SelectSelectorMode.LIST))}))

    async def _evcc_davor(self, x):
        """WW_DOPPELT_V1, FREMD_AKKU_V1: vor dem Einschalten steht, was in evcc noch dasselbe Geraet steuert, oder ''"""
        S_, V_ = {x['stellweg']: x.get('steller')}, [_d(x.get('block')).get('vorlage')]
        wp_ = _d(_d(_d(_d(self._zustand()).get('schutz')).get('stellwege')).get('sg_ready')).get('steller')
        if WW_VORLAGE in V_ and wp_ == STELLER_EVCC:
            S_['sg_ready'] = wp_
        if evcc_umstellen(None, S_, V_) is None:
            return ''
        u = await self._evcc_adresse()
        t = evcc_umstellen_text(evcc_umstellen(await evcc_schalter(self.hass, u), S_, V_, akku_stellt(self._zustand()))) if u else ''
        return '\n\n' + t if t else ''

    async def async_step_scharf_an(self, user_input=None):
        x = self._x
        if (r_ := await self._griff_nein(x)) is not None:
            return r_

        async def los():
            return await self._senden(PFAD_SCHARF, {'stellweg': x['stellweg'], 'scharf': True, 'von': await self._von()},
                                      'Die Automatik f\u00fcr %s ist an.%s' % (x['name'], start_hinweis(x.get('block'), self.config_entry.options.get(MELDER_SCHLUESSEL))))
        return await self._bestaetigt('scharf_an', JA_SCHARF, user_input, los, {'name': x['name'], 'was': an_satz(x), 'aus': aus_satz(x) + (await self._evcc_davor(x) if user_input is None else '')})

    async def async_step_scharf_aus(self, user_input=None):
        x = self._x
        return await self._senden(PFAD_SCHARF, {'stellweg': x['stellweg'], 'scharf': False, 'von': await self._von()},
                                  'Die Automatik f\u00fcr %s ist aus. Die App schaltet hier nichts mehr%s.' % (x['name'], ', das Ger\u00e4t l\u00e4uft nach seiner eigenen Regelung weiter' if x['stellweg'] in ('sg_ready', 'hausakku', 'auto', 'ww_wp', 'd2') else ', das Auto l\u00e4dt wie zuvor' if x['stellweg'] == RAHMEN_SW else '')
                                  + laeuft_nach(x))

    async def async_step_entfernen(self, user_input=None):
        x = self._x
        if 'entfernen' not in aktionen(x):
            return self._nein('Entfernen geht nur f\u00fcr hier hinzugef\u00fcgte Ger\u00e4te, die aus sind.')

        async def los():
            if x.get('gilt_nicht'):   # GILT_NICHT_V1: es kann noch als eingeschaltet vermerkt sein; stand es nie auf an, lehnt die App das Ausschalten ab
                try:
                    await self._befehl(PFAD_SCHARF, {'stellweg': x['stellweg'], 'scharf': False, 'von': await self._von()})
                except HomeAssistantError:
                    pass
            r_ = await self._senden(PFAD_STANDORT, {'aktion': 'geraet_entfernen', 'id': x['id'], 'von': await self._von()},
                                    '%s ist entfernt.' % x['name'], grund_klar)   # LAEUFT_NACH_V1: laeuft es noch, sagt der Grund: gleich noch einmal
            if PUTZ_NACH_ENTFERNEN and r_.get('reason') == 'erledigt':   # PUTZ_NACH_ENTFERNEN_V1: Sensor und Knoepfe gleich mit
                try:
                    await putz_nach_entfernen(self.hass, self.config_entry, x['id'])
                except Exception:   # noqa: BLE001 -- das Entfernen ist geschehen; den Rest raeumt die Karenz
                    pass
            return r_
        return await self._bestaetigt('entfernen', JA_ENTFERNEN, user_input, los)

    async def async_step_aendern(self, user_input=None):
        """Werte aendern: der Assistent mit dem Block aus dem Overlay vorbelegt (Vorlage fest); im Satz nur Uebernehmen mit derselben id."""
        x = self._x
        if 'aendern' not in aktionen(x):
            return self._nein('Werte \u00e4ndern geht nur f\u00fcr Ger\u00e4te, die du hier hinzugef\u00fcgt hast.' + ('' if _gf.APP_KANN['im_betrieb'] else ' Schalte das Ger\u00e4t daf\u00fcr erst aus.'))
        r = await self._vorlagen()
        if r is not None:
            return r
        return await self._aendern_ab(x['id'], x['name'], x['block'], x.get('an') is True, x.get('scharf') is True)

    async def async_step_teilen(self, user_input=None, nein=None):
        """AUFTEILEN_V1: aus einem Geraet mit zwei Heizkoerpern zwei einzelne, jeder mit eigenem Schalter und eigenen Werten."""
        if self._teil is None:
            x = self._x
            if 'teilen' not in aktionen(x):
                return self._nein('Aufteilen geht nur, wenn ein Ger\u00e4t zwei Heizk\u00f6rper mit eigenen Schaltern hat.')
            r = await self._vorlagen()
            if r is not None:
                return r
            from . import config_flow as _cf
            Z, R = _cf.zustaende(self.hass), self._registry()
            self._teil = {'x': x, 'Z': Z, 'R': R, 'B': _gf.teilen(x['block'], self._V0, Z, R)}
        return await super().async_step_teilen(user_input, nein)

    async def async_step_steuern(self, user_input=None):
        """GERAET_AN_V1: ein bisher nur gemessenes Geraet bekommt eine Steuerung -- derselbe Assistent, Name und Messung stehen schon fest."""
        x = self._x
        if 'steuern' not in aktionen(x):
            return self._nein('Dieses Ger\u00e4t hat schon eine Steuerung.')
        self._an = x['vorhanden']
        return await self.async_step_user()

    async def async_step_zuruecksetzen(self, user_input=None):
        """GERAET_AN_V1: die hier geaenderten Werte eines Geraets der Einrichtung verwerfen."""
        x = self._x
        if 'zuruecksetzen' not in aktionen(x):
            return self._nein('Zur\u00fccksetzen geht nur f\u00fcr Ger\u00e4te, deren Werte du hier ge\u00e4ndert hast und die aus sind.')

        async def los():
            return await self._senden(PFAD_STANDORT, {'aktion': 'geraet_entfernen', 'id': x['id'], 'von': await self._von()},
                                      '%s nimmt wieder die Werte aus der Einrichtung.' % x['name'])
        return await self._bestaetigt('zuruecksetzen', JA_ZURUECK, user_input, los)

    # ---------------------------------------------------------------- Ziele und Einstellungen
    async def _katalog(self):
        self._K = await self.hass.async_add_executor_job(katalog_lesen)
        self._E = einst_katalog(self._K)
        if NUR_MIT:   # NUR_MIT_V1: Einstellungen ohne ihren Teil im Haus nicht zeigen
            res_ = await self.hass.async_add_executor_job(anzeige_lesen, self.hass.config.path(*ANZEIGE_DATEI))
            self._plaetze = einst_plaetze(res_.get('anzeige')) if res_.get('ok') else None
            R_ = rollen_aus(res_.get('anzeige')) if res_.get('ok') else None
            self._rollen_da = R_
            self._preis_dyn = 'preis.tibber' in (R_ or {})   # PREIS_PROGNOSE_V1
            self._E = einst_filter(self._E, self._plaetze)
        st = await standort_holen(self.hass)
        if not st.get('ok'):
            return self._nein(st.get('grund'))
        self._st = st
        if NUR_MIT:   # NUR_WIRKT_V1
            self._E = einst_regler(self._E, einst_stand(st), lambda e_: self.hass.states.get(e_) is not None, einst_urlaub(self._E, self._K, st.get('geraete_vorlagen')))
            self._E = einst_baustein(self._E, st.get('bausteine'), st.get('steller'))
            if HAUS_REGELN and 'nachladen_grenzen' in _l(st.get('kann')) and (R_ or {}).get('d2.soc'):   # NACHLADEN_GRENZEN_V1: sie steht bei den Regeln des Hauses, je Zusatzakku
                self._E = {i_: x_ for i_, x_ in self._E.items() if i_ != 'schutz_pct'}
            self._E = einst_von_hand(self._E, res_.get('anzeige') if res_.get('ok') else None, st)   # TAG_ZEITEN_V1
            self._E = einst_wenn(self._E, R_, st.get('ziele'), lambda r_: self.hass.states.get(str(_d(_d(self._K.get('eintraege')).get(r_)).get('eid'))) is not None)
        self._rollen_alt = {} if SCHREIBWEG_MOTOR else await self._rollen()
        return None

    async def _rollen(self):
        res = await self.hass.async_add_executor_job(anzeige_lesen, self.hass.config.path(*ANZEIGE_DATEI))
        return rollen_aus(res.get('anzeige')) if res.get('ok') else {}

    def _weg(self):
        """SCHREIBWEG_MOTOR_V1: der Weg je Einstellung aus der Auskunft des Motors (einst_weg); ohne den Schalter wie V1 aus anzeige.json."""
        def da(eid):
            return self.hass.states.get(eid) is not None
        if SCHREIBWEG_MOTOR:
            return lambda x, s: einst_weg(s, da, APP_OHNE_REGLER)
        R = self._rollen_alt
        return lambda x, s: schreibweg(x, R, da) + (None,)

    async def _einst_schreiben(self, W, felder):
        """{id: Zahl|None} + {id: Feld} -> (Text, Fehler). Weg dienst: set_value an der Entity aus der Auskunft des Motors; Weg motor: gesammelt
        POST standort einstellungen (dazu ein Wert aus der App, der eine Entity verdeckt: weg). Ein Feld ohne Schreibweg kommt hier nie an."""
        dienst, motor = einst_auftrag(felder, W)
        gesetzt = []
        for i, e, w in dienst:
            try:
                await self.hass.services.async_call(e.split('.', 1)[0], 'set_value', {'entity_id': e, 'value': w}, blocking=True)
            except Exception as x:   # noqa: BLE001
                return None, 'Nicht gespeichert (%s): %s' % (self._E[i]['text'], type(x).__name__)
            gesetzt.append(self._E[i]['text'])
        if motor:
            try:
                res = await motor_befehl(self.hass, PFAD_STANDORT, {'aktion': 'einstellungen', 'werte': motor, 'von': await self._von()})
            except HomeAssistantError as x:
                return None, str(x)
            if res.get('ok') is False:
                return None, str(res.get('grund'))
            gesetzt += [self._E[i]['text'] for i in motor if self._E[i]['text'] not in gesetzt]
        if not gesetzt:
            return 'Nichts ge\u00e4ndert.', None
        zahl = {self._E[i]['text']: '%s%s' % (('%g' % W[i]).replace('.', ','), ' ' + self._E[i]['einheit'] if self._E[i].get('einheit') else '') for i in W if i in self._E and isinstance(W[i], (int, float)) and not isinstance(W[i], bool)}
        gesetzt = ['%s: %s' % (t, zahl[t]) if t in zahl else t for t in gesetzt]
        return 'Gespeichert: %s.' % ', '.join(gesetzt), None

    def _ziele_felder(self):
        E, st = self._E, self._st
        K = self._K = katalog_wie_app(self._K, st.get('kann'))
        ak = akku_einstellung(E)
        F = []
        for z, frage in (('optimierung', ZIEL_OPT), ('netz_fuer_wp', ZIEL_NIE)) + ((('wp_quelle', ZIEL_QUELLE),) if KONFIG_VOLL else ()) + (('preis_prognose', ZIEL_PREIS), ('akku_laden', ZIEL_LADEN), ('akku_zellart', ZIEL_ZELLART), ('heizkurve_selbst', ZIEL_KURVE)):
            if z == 'preis_prognose' and not getattr(self, '_preis_dyn', False):
                continue   # PREIS_PROGNOSE_V1: ein fester Tarif braucht keine Vorhersage
            if z in ('akku_laden', 'akku_zellart') and 'akku_schonen' not in (st.get('kann') or ()):
                continue   # KANN_V1: eine aeltere App lehnt die Angabe ab
            if z == 'akku_laden' and not akku_laden_geht(st, getattr(self, '_plaetze', None)) and ziel_vorgabe(K, z, st) in (None, 'schonend'):
                continue   # LADEN_SPAET_V1: nichts fragen, was hier nichts bewirkt
            if NUR_MIT and getattr(self, '_plaetze', None) is not None and not any(p_ in self._plaetze for p_ in ZIEL_NUR_MIT.get(z, ())) and z in ZIEL_NUR_MIT and (z != 'optimierung' or ziel_vorgabe(K, z, st) in (None, 'kosten')):   # 'netz' sperrt Geraete, die nach dem Preis laufen: das muss sich zuruecknehmen lassen
                continue   # NUR_MIT_V1: ohne Waermepumpe keine Frage nach ihrem Netzstrom
            if z == 'heizkurve_selbst' and (ziel_vorgabe(K, z, st) != 'ja' or 'heizkurve_selbst' not in (st.get('kann') or ()) or _d(st.get('steller')).get('heizkurve') != 'eigen'):
                continue   # BASIS_HAUS_V1: nur, wo die App die Heizkurve verschiebt. HK_EHRLICH_V1 (01.01.2027): \u00fcber den eigenen Weg verstellt sie heute niemand -- angeboten wird es erst wieder mit dem Schaltweg, zur\u00fccknehmen geht
            W = ziel_werte(K, z)
            if W:
                F.append((z, frage, W, ziel_vorgabe(K, z, st)))
        akf = einst_felder(E, ak['gruppe'], bool(ak.get('fortgeschritten')), einst_stand(st), self._weg()) if ak else []
        akf = [f for f in akf if f['id'] == (ak or {}).get('id')]
        np = getattr(self, 'nur_platz', None)
        if np:   # BEIM_TEIL_V1: nur, was zu diesem Teil gehoert; der Akku-Anteil steht beim Hausakku unter den Feineinstellungen
            F, akf = [x for x in F if _teile.ZIEL_ZU.get(x[0], _teile.HAUS) in np], []
        if akf:
            akf[0]['k'] = ZIEL_AKKU
        return F, akf

    # ---------------------------------------------------------------- HAUS_REGELN_V1
    async def async_step_regeln(self, user_input=None):
        """Alle Regeln, nach denen die App in diesem Haus plant: die der Einrichtung als Felder (dieselbe Seite wie dort), darueber Ziele und Einstellungen mit dem, was heute gilt."""
        from . import config_flow as _cf, kern as _kern
        if getattr(self, '_rg', None) is None:
            r = await self._katalog()
            if r is None and self._an is None:
                r = await self._anlage_laden()
            if r is not None:
                return r
            st, S, KAT = self._st, self._an['S'], self._an['KAT']
            KW = st.get('kennwerte') if isinstance(st.get('kennwerte'), dict) else {}
            antw = self._antworten_jetzt(S, KW, st)
            angabe = {'%s.%s' % (p_, k_): w_ for p_, kv_ in KW.items() if isinstance(kv_, dict) for k_, w_ in kv_.items()}
            angabe = _cf.nachladen_heute(angabe, st)
            neu = 'hausregeln' in _cf.app_kann(st)   # KANN_V1: eine aeltere App lehnt diese Angaben ab
            weg = tuple(p_ for p_ in _kern.baum(antw)[0] if p_ not in S['plaetze'])
            netz = ziel_vorgabe(self._K, 'netz_fuer_wp', st)
            L = [q for q in _cf.regeln_kann(_kern.haus_regeln(KAT, antw, S['wahl'], angabe, self._an.get('fehlt') or (), self._an['Z'], netz, _cf.eigener_regler(self.hass, KAT), weg), _cf.app_kann(st)) if q['platz'] in S['plaetze']] if neu else []
            ruhe = None
            if neu and 'waermepumpe' in S['plaetze'] and _kern.ruhe_da(KAT, antw, angabe, weg):
                ruhe = _d(KW.get(_kern.RUHE[0])).get(_kern.RUHE[1]) or []
            sperrt = _kern.ruhe_sperrt(self._an['Z'], _d(_d(_d(_d(st.get('griffe')).get('waermepumpe')).get('schalten')).get('griffe')).get('sperren'))
            selbst = None if ruhe is None else _kern.ruhe_selbst(antw, netz, _d(st.get('steller')).get('sg_ready'), sperrt, weg)
            pause = None
            if neu and 'heizpause' in _cf.app_kann(st) and {'haus', 'puffer'} <= set(S['plaetze']) and _kern.pause_da(KAT, antw, _cf.eigener_regler(self.hass, KAT), weg):   # HEIZPAUSE_V1
                pause = _d(KW.get(_kern.PAUSE[0])).get(_kern.PAUSE[1]) or []
            ZF = _cf.zeit_felder(ruhe, selbst, pause)
            if getattr(self, 'nur_platz', None):   # BEIM_TEIL_V1: nur die Regeln dieses Teils, die nicht schon bei seinen Angaben stehen
                schon = self._angaben_da(KAT, antw)
                L, ZF = [q for q in L if q['platz'] in self.nur_platz and (q['platz'], q['kennwert']) not in schon], [z for z in ZF if z['wo'][0] in self.nur_platz]
            self._rg = {'L': L, 'ZF': ZF, 'antw': antw, 'angabe': angabe, 'ok': set()}
        G = self._rg
        L, ZF, fehler, saetze = G['L'], G['ZF'], {}, []
        if user_input is not None:
            W, FZ, fehler, saetze = _cf.regeln_lesen(self._an['KAT'], G['antw'], L, ZF, user_input, G['angabe'], G['ok'], 'zahl')
            if not fehler:
                neu, T, leer = {}, [], {}
                VOR = {(q['platz'], q['kennwert']): q['vorgabe'] for q in _kern.haus_regeln(self._an['KAT'], G['antw'], self._an['S']['wahl'], {k_: w_ for k_, w_ in dict(G['angabe'], **W).items() if w_ is not None}, self._an.get('fehlt') or (),
                                                                                            self._an['Z'], alle=True)}   # mit dem, was jetzt eingetragen ist: die untere Grenze folgt der neuen Wunschtemperatur
                for q in L:
                    k = '%s.%s' % (q['platz'], q['kennwert'])
                    if k not in W:
                        continue
                    w = W[k] if W[k] is not None else VOR.get((q['platz'], q['kennwert']), q['vorgabe'])   # geleert: wieder die Vorgabe
                    if w == q['heute']:
                        continue
                    if w is None:   # ohne Vorgabe: der Wert aus der App faellt weg, einer aus der Einrichtung nicht (motor.py aktion kennwerte)
                        if 'kennwert_leer' not in _cf.app_kann(self._st):
                            neu.setdefault(q['platz'], {})[q['kennwert']] = None
                        leer[(q['platz'], q['kennwert'])] = _kern.angabe_name(q).split(' (')[0].rstrip('?')
                        continue
                    neu.setdefault(q['platz'], {})[q['kennwert']] = w
                    T.append('%s %s' % (q['wahl'][0] if q['wahl'] else _kern.angabe_name(q).split(' (')[0].rstrip('?') + ':', dict(q['wahl'][2]).get(w) or _kern._zahl_text(w) if q['wahl'] else '%s %s' % (_kern._zahl_text(w), q['einheit'])))
                for z in ZF:
                    if FZ[z['wo']] != z['heute']:
                        neu.setdefault(z['wo'][0], {})[z['wo'][1]] = FZ[z['wo']]
                        T.append('%s: %s' % (z['text'], _kern.ruhe_text(FZ[z['wo']]) or 'keine'))
                if not neu and not leer:
                    return self._fertig('Nichts ge\u00e4ndert.')
                fertig = '\nDer Plan rechnet ab seiner n\u00e4chsten Runde damit (wenige Minuten), ohne Neustart.'
                if not leer:
                    return await self._senden(PFAD_STANDORT, {'aktion': 'kennwerte', 'kennwerte': neu, 'von': await self._von()}, '\u2705 Gespeichert: %s.%s' % ('; '.join(T), fertig))
                if 'kennwert_leer' in _cf.app_kann(self._st):   # FELD_LEER_V1: geleert ist geleert, auch wenn der Wert aus der Einrichtung kam
                    return await self._senden(PFAD_STANDORT, {'aktion': 'kennwerte', 'kennwerte': neu, 'leer': ['%s.%s' % x for x in leer], 'von': await self._von()},
                                              '\u2705 Gespeichert: %s.%s' % ('; '.join(T + ['%s: ohne Angabe' % n_ for n_ in leer.values()]), fertig))
                r = await self._senden(PFAD_STANDORT, {'aktion': 'kennwerte', 'kennwerte': neu, 'von': await self._von()}, '')
                if r.get('reason') != 'erledigt':
                    return r
                sn = _d(await _cf._standort_holen(self.hass)); KN = _d(sn.get('kennwerte'))   # nachsehen statt vermuten: was noch gilt, kommt aus der Einrichtung
                if not sn.get('ok'):
                    return self._fertig('Gesendet%s. Ob %s aus der Einrichtung stehen bleibt, lie\u00df sich gerade nicht nachsehen. \u00d6ffne die Seite in ein paar Minuten noch einmal.' % (': %s' % '; '.join(T) if T else '', ' und '.join('\u201e%s\u201c' % n_ for n_ in leer.values())))
                bleibt = [n_ for (p_, k_), n_ in leer.items() if _d(KN.get(p_)).get(k_) is not None]
                T += ['%s: ohne Angabe' % n_ for n_ in leer.values() if n_ not in bleibt]
                return self._fertig('\n'.join((['\u2705 Gespeichert: %s.%s' % ('; '.join(T), fertig)] if T else []) + ['Bleibt, wie es bei der Einrichtung eingetragen wurde: %s. Wegnehmen kannst du es unter \u201eAlles noch einmal durchgehen\u201c.' % '; '.join(bleibt)] * bool(bleibt)))
        return self.async_show_form(step_id='regeln', data_schema=mit_eingabe(vol.Schema(_cf.regeln_schema(L, ZF)), fehler, user_input), errors=fehler, description_placeholders={
            'pruefen': ('**Bitte pr\u00fcfen:**\n' + '\n'.join('- ' + x for x in saetze) + '\n\n') if saetze else '',
            'auch': '' if getattr(self, 'nur_platz', None) else '\n'.join(self._regeln_auch()), 'regeln': _cf.regeln_hilfe(L, ZF)})

    def _angaben_da(self, KAT, antw):
        """BEIM_TEIL_V1: was schon unter den Angaben eines Teils steht -> {(platz, kennwert)}"""
        from . import kern as _kern
        return {(q['platz'], q['kennwert']) for q in _kern.angaben(KAT, antw, self._an['S']['wahl'], self._an.get('fehlt') or (), self._an['Z'])}

    def _regeln_auch(self):
        """Was sonst gilt und wo es sich aendern laesst: Ziele, Einstellungen (ohne die fortgeschrittenen), am Referenzstandort der Regler fuer das Haus -> [Zeile]."""
        F, akf = self._ziele_felder()
        Z = ['- %s **%s**' % (fr_, t_.split(' \u2013 ')[0].split(' (')[0]) for _z, fr_, W_, vor_ in F for w_, t_ in W_ if w_ == vor_]
        Z += ['- %s **Noch nicht angegeben**' % fr_ for z_, fr_, _w, vor_ in F if z_ == 'wp_quelle' and vor_ is None]   # ZIEL_OFFEN_V1
        e_ = _d(_d(self._K.get('eintraege')).get('regler.haus_mittel_normal_c')).get('eid')
        z_ = self.hass.states.get(str(e_))
        if z_ is not None and _zahl(z_.state) is not None:
            Z.append('- So warm ist das Haus normal: **%s \u00b0C** (stellst du in Home Assistant ein)' % ('%g' % _zahl(z_.state)).replace('.', ','))
        da = {f['id'] for f in akf}
        for f in akf + [f for g in einst_gruppen(self._E) for f in einst_felder(self._E, g, False, einst_stand(self._st), self._weg()) if f['id'] not in da]:
            x = self._E[f['id']]
            if f['vor'] is not None:
                Z.append('- %s%s **%s %s**' % (x['text'], '' if x['text'].endswith((' als', ' ab', ' bis')) else ':', ('%g' % f['vor']).replace('.', ','), x.get('einheit') or ''))
        return Z

    async def async_step_ziele(self, user_input=None):
        if user_input is None:
            r = await self._katalog()
            if r is not None:
                return r
        F, akf = self._ziele_felder()
        if user_input is not None:
            ziele = {z: user_input.get(frage) for z, frage, W, vor in F if user_input.get(frage) in [w for w, _t in W] and user_input.get(frage) != vor}
            AW, AF = einst_lesen(akf, user_input)
            if ziele.get('heizkurve_selbst') == 'ja':   # BASIS_HAUS_V1: ohne beides stellte sie nie etwas nach
                if _zahl(_d(_d(self._st.get('kennwerte')).get('haus')).get('raum_soll_c')) is None:
                    AF = dict(AF, **{ZIEL_KURVE: 'kurve_wunsch'})
                elif not any((getattr(self, '_rollen_da', None) or {}).get(r_) for r_ in ('haus.mittel_c', 'haus.eg_c')):
                    AF = dict(AF, **{ZIEL_KURVE: 'kurve_raum'})
            if AF:
                return self._form_ziele(F, akf, AF, user_input)
            if NETZ_BESTAETIGEN and netz_bestaetigen(ziele, ziel_vorgabe(self._K, 'netz_fuer_wp', self._st)):   # NETZ_BESTAETIGEN_V1: von nie weg nur mit eigener Bestaetigung
                self._netz_offen = (ziele, AW, akf)
                return await self.async_step_ziele_netz()
            if ziele.get('netz_fuer_wp') == NETZ_NIE and self._nie_allein():   # NIE_ALLEIN_V1
                self._netz_offen = (ziele, AW, akf)
                return await self.async_step_ziele_nie()
            if ziele.get('netz_fuer_wp') == NETZ_NIE and self._nie_wasser():   # NIE_WASSER_V1
                self._netz_offen = (ziele, AW, akf)
                return await self.async_step_ziele_nie_wasser()
            return await self._ziele_schreiben(ziele, AW, akf)
        return self._form_ziele(F, akf, {})

    async def async_step_ziele_netz(self, user_input=None):
        """NETZ_BESTAETIGEN_V1: eigener Schritt, Vorgabe nein; nein = nichts gespeichert (auch nicht die anderen Ziele dieser Seite)."""
        if self._netz_offen is None:
            return self._fertig('Nichts ge\u00e4ndert.')
        ziele, AW, akf = self._netz_offen

        async def los():
            return await self._ziele_schreiben(ziele, AW, akf)
        ausnahmen = 'urlaub' if any(self.hass.states.get(e_) is not None for e_ in ('input_datetime.urlaub_bis', 'datetime.energiesteuerung_urlaub_bis')) else False
        if await _vorhaben.holz_da(self.hass):   # VORHABEN_V1: "Kein Holz bis" gibt es in jedem Haus mit Holzkessel
            ausnahmen = True
        return await self._bestaetigt('ziele_netz', JA_NETZ, user_input, los, ph=netz_text(self._K, ziele['netz_fuer_wp'], ausnahmen))

    def _nie_allein(self):
        """NIE_ALLEIN_V1: heizt bei diesem Haus ausser der Waermepumpe nichts? (Antworten der Einrichtung, GET standort)"""
        from . import kern as _kern
        return _kern.wp_allein(self._st.get('antworten'))

    def _nie_wasser(self):
        """NIE_WASSER_V1: macht bei diesem Haus nur die Waermepumpe das Duschwasser?"""
        from . import kern as _kern
        return _kern.ww_nur_wp(self._st.get('antworten'))

    async def async_step_ziele_nie_wasser(self, user_input=None):
        """NIE_WASSER_V1 (02.01.2027): die Raeume heizt auch etwas anderes, das Duschwasser nicht -- wie ziele_nie, mit eigenem Text."""
        if self._netz_offen is None:
            return self._fertig('Nichts ge\u00e4ndert.')
        ziele, AW, akf = self._netz_offen

        async def los():
            return await self._ziele_schreiben(ziele, AW, akf)
        return await self._bestaetigt('ziele_nie_wasser', JA_NIE, user_input, los, ph={})

    async def async_step_ziele_nie(self, user_input=None):
        """NIE_ALLEIN_V1 (23.12.2026): heizt nur die Waermepumpe, bleibt das Haus mit "Nie" an trueben Tagen kalt -- eigener Schritt, Vorgabe nein, wie ziele_netz."""
        if self._netz_offen is None:
            return self._fertig('Nichts ge\u00e4ndert.')
        ziele, AW, akf = self._netz_offen

        async def los():
            return await self._ziele_schreiben(ziele, AW, akf)
        return await self._bestaetigt('ziele_nie', JA_NIE, user_input, los, ph={})

    async def _ziele_schreiben(self, ziele, AW, akf):
        T = []
        if ziele:
            try:
                res = await motor_befehl(self.hass, PFAD_STANDORT, {'aktion': 'ziele', 'ziele': ziele, 'von': await self._von()})
            except HomeAssistantError as x:
                return self._nein(x)
            if res.get('ok') is False:
                if ziele.get('netz_fuer_wp') == NETZ_NIE and 'netz_fuer_wp' in str(res.get('grund')):   # NIE_SPERRT_V1: die App muesste sperren koennen und kann hier nur freigeben
                    return self._nein('Ohne Netzstrom geht es hier noch nicht: Die App kann deine W\u00e4rmepumpe bisher nur freigeben, nicht sperren. \u00c4ndere es in der Einrichtung \u00fcber \u201eAlles noch einmal durchgehen\u201c, dort fragt sie auch, womit sie sperren kann.')
                return self._nein(res.get('grund'))
            # ZIELE_GENANNT_V1: der gespeicherte Wert steht da, wie bei den Einstellungen
            T.append('Gespeichert: ' + '; '.join('%s %s' % (fr_, t_.rstrip('.')) for z_, fr_, W_, _v in self._ziele_felder()[0] for w_, t_ in W_ if ziele.get(z_) == w_) + '.')
            if 'wp_quelle' in ziele and KONFIG_VOLL:
                T += [x for x in [await self._verbrauch_nachziehen()] if x]
        if AW:
            t, f = await self._einst_schreiben(AW, {f['id']: f for f in akf})
            if f:
                return self._nein(f)
            T.append(t)
        return self._fertig(' '.join(T) or 'Nichts ge\u00e4ndert.')

    def _form_ziele(self, F, akf, fehler, user_input=None):
        S = {}
        for z, frage, W, vor in F:
            key = vol.Optional(frage, default=vor) if vor is not None else vol.Optional(frage)
            S[key] = selector.SelectSelector(selector.SelectSelectorConfig(options=[selector.SelectOptionDict(value=w, label=t) for w, t in W],
                                                                           mode=selector.SelectSelectorMode.LIST))
        for f in akf:
            if not einst_schreibbar(f):
                continue
            S[vol.Optional(f['k'], description={'suggested_value': f['vor']} if f['vor'] is not None else None)] = selector.NumberSelector(
                selector.NumberSelectorConfig(mode=selector.NumberSelectorMode.BOX, step='any', unit_of_measurement='%'))
        if not S:
            return self.async_abort(reason='keine_ziele')
        return self.async_show_form(step_id='ziele', data_schema=mit_eingabe(vol.Schema(S), fehler, user_input), errors=fehler,
                                    description_placeholders={'hinweise': '\n'.join(x for x in [*(ziel_hinweise(self._K, z_) if any(z == z_ for z, *_r in F) or z_ == 'optimierung' and not getattr(self, 'nur_platz', None) else '' for z_ in ('optimierung', 'preis_prognose', 'akku_laden', 'akku_zellart', 'heizkurve_selbst')), einst_text(self._E, akf) if akf else ''] if x)})

    async def async_step_einstellungen(self, user_input=None):
        if user_input is None:
            r = await self._katalog()
            if r is not None:
                return r
            if not self._E:
                return self.async_abort(reason='keine_einstellungen')
        else:
            g = user_input.get(GRUPPE_FRAGE)
            if g in einst_gruppen(self._E):
                self._gruppe, self._einst_neu, self._einst_felder = g, {}, {}
                return await self.async_step_einst_grund()
        S = vol.Schema({vol.Optional(GRUPPE_FRAGE): selector.SelectSelector(selector.SelectSelectorConfig(
            options=[selector.SelectOptionDict(value=g, label=g) for g in einst_gruppen(self._E)], mode=selector.SelectSelectorMode.LIST))})
        return self.async_show_form(step_id='einstellungen', data_schema=S, errors={} if user_input is None else {GRUPPE_FRAGE: 'waehlen'})

    async def _einst_schritt(self, sid, fort, user_input):
        weg = self._weg()
        L = einst_felder(self._E, self._gruppe, fort, einst_stand(self._st), weg)
        np = getattr(self, 'nur_platz', None)
        if np:   # BEIM_TEIL_V1: alles zu diesem Teil auf einer Seite
            L = [f for a in (False, True) for f in einst_felder(self._E, self._gruppe, a, einst_stand(self._st), weg) if _teile.einst_platz(self._E[f['id']]) in np]
        mehr = not np and not fort and bool(einst_felder(self._E, self._gruppe, True, einst_stand(self._st), weg))
        self._einst_felder.update({f['id']: f for f in L})
        if mehr and not L and user_input is None:   # keine Grundeinstellung: keine Seite, auf der nur "fortgeschritten?" steht
            return await self.async_step_einst_fort()
        fehler = {}
        if user_input is not None:
            W, fehler = einst_lesen(L, user_input)
            if not fehler:
                self._einst_neu.update(W)
                if mehr and user_input.get(FORT_FRAGE) is True:
                    return await self.async_step_einst_fort()
                if not self._einst_neu:
                    return self._fertig('Nichts ge\u00e4ndert.')
                t, f = await self._einst_schreiben(self._einst_neu, self._einst_felder)
                return self._nein(f) if f else self._fertig(t)
        S = {}
        for f in L:
            if not einst_schreibbar(f):   # SCHREIBWEG_MOTOR_V1: nur anzeigen -- der Grund steht in der Erklaerung
                continue
            kf = {'mode': selector.NumberSelectorMode.BOX, 'step': f['schritt'] or 'any'}
            e = self._E[f['id']].get('einheit')
            if isinstance(e, str) and e.strip():
                kf['unit_of_measurement'] = e
            S[vol.Optional(f['k'], description={'suggested_value': f['vor']} if f['vor'] is not None else None)] = selector.NumberSelector(
                selector.NumberSelectorConfig(**kf))
        if mehr:
            S[vol.Optional(FORT_FRAGE, default=False)] = selector.BooleanSelector()
        return self.async_show_form(step_id=sid, data_schema=mit_eingabe(vol.Schema(S), fehler, user_input), errors=fehler,
                                    description_placeholders={'gruppe': self._gruppe, 'felder': einst_text(self._E, L)})

    async def async_step_einst_grund(self, user_input=None):
        return await self._einst_schritt('einst_grund', False, user_input)

    async def async_step_einst_fort(self, user_input=None):
        return await self._einst_schritt('einst_fort', True, user_input)
