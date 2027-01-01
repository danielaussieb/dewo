# -*- coding: ascii -*-
"""Gesicht der Energiesteuerung (GESICHT_V23 IPROTOKOLL_V1, 19.12.2026, Paket 19: jeder POST an den Motor eine Zeile im Protokoll der Integration; GESICHT_V22 REGISTRY_PUTZ_V1, 17.12.2026, Paket 17; GESICHT_V20 MOTOR_PFADE_V1 NORMAL_AN_V1 ANMELDEN_V1, 15.12.2026, Paket 13 Bau 2b; GESICHT_V19 SATZ_ANZEIGE_V1, 14.12.2026, Paket 11; GESICHT_V18 PROFIL_MERK_V1, 13.12.2026, Paket 9; GESICHT_V17 PROFIL_SCHUTZ_V1, 13.12.2026, Bau 1b; GESICHT_V16 GERAETE_GESICHT_V1, 12.12.2026, Bau 1 Geraetekern; GESICHT_V15 PLAN_MOTOR_V1, 09.12.2026, e5512b; GESICHT_V14 STELLER_STAND_V1, 07.12.2026, e4712a; GESICHT_V13 STELLER_MOTOR_V1, 07.12.2026, e4512b; GESICHT_V12 STELLER_AUSSEN_V1, 07.12.2026, e4412c; GESICHT_V11 WP_ANHALTEN_V1, 03.12.2026, e3412c; GESICHT_V8 SCHUTZ_V1, 01.12.2026, e3212a; V7 e2612a; V6 e2412a; V5 e2312a Gruppen, V4 e2212a Anordnung, V3 e1912b S6/S7 lesend, V2 Prototyp e1912a, V1 S3 e1712a).

V22 (17.12.2026, Paket 17, manifest 1.17.0): REGISTRY_PUTZ_V1 -- Sensor und Knoepfe je Geraet (unique_id motor_geraet_<id>, motor_anmelden_<id>,
motor_abmelden_<id>) wurden nur angelegt, nie aus der Entity-Registry genommen: nach jedem Entfernen eines Geraets blieb ein 'nicht verfuegbar'
zurueck (gemessen 17.12.: 24 Eintraege der Testgeraete frueherer Durchlaeufe). Jetzt raeumt der Eintrag nach jeder Abfrage des Hauptmotors (putz_lauf,
Hoerer am Koordinator) genau diese Eintraege aus der Registry, deren Geraet im Zustand des Motors fehlt: nur Plattform energiesteuerung, nur dieser
config_entry, nur unique_id ^motor_(geraet|anmelden|abmelden)_<id>$ (putz_wahl, rein). Nur mit gueltigen Motordaten (Abfrage gelungen, Feld geraete,
keine verworfene id, kein Overlay, das gerade nicht gilt -- standort_lage.angewandt); sonst beginnt die Karenz neu. Karenz PUTZ_KARENZ_S (10 min
ununterbrochen fehlend) gegen voruebergehendes Fehlen; nach dem eigenen 'Entfernen' (optionen OPTIONEN_V5, Antwort ok) sofort fuer diese id
(putz_nach_entfernen: Merker putz_sofort, Abfrage, dann raeumt der Hoerer). Beim Laden folgt daraus: die vorhandenen Leichen gehen 10 min nach dem
Start. Widerlegt, wenn ein Geraet des Standorts laenger als 10 min aus zustand.geraete faellt, ohne entfernt zu sein (dann gingen seine Anpassungen
in der Registry verloren -- die Entities entstehen neu mit derselben entity_id). Schalter REGISTRY_PUTZ (Rueckweg sed ... False: wie V21).

V21 (15.12.2026, Paket 14, manifest 1.15.1): SCHLUESSEL_APP_V1 -- am Standort ohne Rechner legt niemand /config/energiesteuerung/.motor_schluessel
an; die App (ab 0.18.1, EIGEN_SCHLUESSEL_V1) traegt dann ihren eigenen Schluessel im Feld schluessel ihrer Supervisor-Discovery. schluessel_app():
vor jedem Befehl an den Hauptmotor: die Datei lesen wie V20, dann die Discovery-Meldungen des Supervisors (service energiesteuerung; lesen darf sie
HA, also auch ein HA-Admin ueber supervisor/api -- wie die Datei) -> die Meldung der App unter host:port der Adresse des Hauptmotors (addon = Host)
mit einem Schluessel in Form -> ist er ein anderer als die Datei (fehlt sie, oder ist die App neu installiert), atomar 0600 schreiben und ihn nehmen.
Ohne Feld schluessel (Referenzstandort: die App gibt dort keinen) aendert sich nichts. Nie im Log, nie in einer Antwort.
Schalter SCHLUESSEL_APP (Rueckweg sed ... False: wie V20).

V20 (15.12.2026, Paket 13 Bau 2b, Vertrag BAU2B_V1 par. 3 und 6; manifest 1.15.0): MOTOR_PFADE_V1 -- motor_senden kennt vier Pfade mehr
(PFADE_NEU: /api/v1/standort, /api/v1/stellweg_test, /api/v1/anmeldung, /api/v1/probe; derselbe Schluessel, derselbe Kopf), gerufen nur ueber
motor_befehl() (nur der Hauptmotor, nie ein Steller-Motor); ein 400 mit Befund auf diesen Pfaden kommt als {ok: False, grund} zurueck (die alten drei
Pfade wie V19). standort_holen(): GET /api/v1/standort (lesend, wie der Zustand). Schalter MOTOR_PFADE (Rueckweg sed ... False: wie V19).
NORMAL_AN_V1 -- ein Geraet, dessen Eintrag im Zustand normal 'an' traegt (schalten.normal an, Haushaltsgeraet start_planen): der Schutz "Motor
schweigt" und der Alt-Schutz stellen einen eigenen Wert 'off' auf an (switch/input_boolean.turn_on, nur wenn er noch 'off' ist) und schalten ein
solches Geraet nie aus. Ohne normal 'an' wie V19. Schalter NORMAL_AN. ANMELDEN_V1 (button.py, sensor.py): je Geraet mit modus start_planen die
Knoepfe Anmelden/Abmelden (jeder Nutzer, POST /api/v1/anmeldung), am Sensor die Attribute grund_klartext, test, anmeldung, quelle (geraet_mehr,
nur wenn der Motor sie liefert -- ohne die Felder Attribute wie V19).

V19 SATZ_ANZEIGE_V1 (14.12.2026, Paket 11; manifest 1.13.0): der Sensor je Geraet (sensor.py GeraetSensor) traegt zusaetzlich die Attribute
formel ({start, stop, freigabe}), probe ({auftrag, kanal}) und satz (die Regel als ein Satz, GERAET_SATZ_V1 im Motor) -- unveraendert aus
zustand.geraete.<stellweg> durchgereicht (geraet_durch, reiner Block GERAETE_GESICHT_V1); fehlt ein Feld oder hat es die falsche Form: None.
Keine eigene Rechnung in HA. Die Seite (anlagenbild.js ANLAGENBILD_V10) zeigt satz, Wort mit Alter und Grund im Fenster des Geraets.

V18 PROFIL_MERK_V1 (13.12.2026, Paket 9, Zweitpruefer Paket 8 MUSS; manifest 1.11.0): der Schutz ohne App war nach einem HA-Start blind -- die
Kandidaten (Geraete mit profil, Steller ha_profil, scharf true) kamen nur aus dem letzten guten Zustand im Speicher, und den gibt es nach einem HA-Start
erst mit der ersten Antwort des Motors. Jetzt merkt der Waechter des Hauptmotors je guter Antwort die Felder, die halten.aus braucht (id, name, profil,
steller, scharf, ha_regel, platzhalter -- profil_merk, rein), in einem HA-Store (homeassistant.helpers.storage, Schluessel energiesteuerung.profil_schutz,
nur bei Aenderung geschrieben; ohne Kandidaten der leere Stand -- ein Rueckweg zu HA loescht den Merk-Stand mit der naechsten Antwort). Beim Einrichten
wird er geladen und geprueft (profil_geladen: jede andere Form = leer). Hatte der Motor seit dem HA-Start noch nie eine gute Antwort, nimmt der Schutz
den gemerkten Stand (profil_quelle); der Satz sagt es (gemerkter Stand). Sonst wie V17: vor jedem Dienst frisch gelesen, ha_regel nicht off -> nichts.

V17 PROFIL_SCHUTZ_V1 (13.12.2026, Bau 1b Strang G, Vertrag WP_GERAET.md Abschnitt 6; manifest 1.10.0): Schutz ohne App fuer ein Geraet mit Profil
(WP). Der Shelly-Totmann nimmt nur den Kontakt -- die Lauf-Parameter (Steigung 3, Komfort 30) blieben sonst stehen und die WPM heizte nach Kurve aus dem
Netz. Darum fuehrt der Waechter des Hauptmotors fuer jedes Geraet des Zustands mit profil, Steller ha_profil und scharf true (MOTOR_V14: profil,
ha_regel, platzhalter) die Folge halten.aus des Profils aus dem Katalog der Integration aus (Platzhalter mit platzhalter aufgeloest wie
basis.anlage.profil; aus dem letzten guten Zustand), sobald der Motor AUSSEN_N_MIN (18) Minuten schweigt ODER sein Kanal aelter als
GERAET_ALT_SCHUTZ_S (600 s) ist, und wiederholt sie alle PROFIL_TAKT_S (5 min), bis der Motor wieder spricht bzw. der Kanal frisch ist. Jeder Schritt
nur mit seinem nur_wenn (Kontakt aus nur, wenn die ISG-Rolle 4 meldet und der Kontakt seit 3 min aus ist; die Ruhe-Parameter nur, wenn sie
abweichen), PROFIL_ABSTAND_S (5 s) zwischen zwei Diensten, unmittelbar vor jedem Dienst gelesen: steht eine der ha_regel nicht auf off, nichts
(die HA-Regel stellt). Nie ein, nie halten.ein, nie switch.turn_on: die dritte Stelle mit HA-Diensten profil_halten() kennt nur PROFIL_DIENSTE
(switch.turn_off, number/input_number.set_value, select.select_option); Meldungen (persistent_notification) werden nie gerufen. Einmal je Ausfall
eine Zeile im Log; der Stand steht am Sensor Motor schweigt im Attribut profil_schutz (je Geraet ein Satz, ohne Kennung). Ohne solche Geraete wie V16.

V16 GERAETE_GESICHT_V1 (12.12.2026, Bau 1 Geraetekern, GERAET_V1 Abschnitt 5; manifest 1.9.0): (1) je Geraet des Standorts ein lesender Sensor
sensor.energiesteuerung_geraet_<id> (sensor.py GeraetSensor, unique_id motor_geraet_<id>) aus dem Feld geraete von GET /api/v1/zustand des
Hauptmotors ({<stellweg>: {id, name, wort, grund, stufe, steller, scharf, stellt_hier, zeuge, stand, alter_s, ...}}). Zustand = ein Wort aus
GERAET_WORTE (l\u00e4uft, wartet auf Sonne, gesperrt, aus, Fehler, Schatten, regelt selbst); ein unbekanntes Wort oder ein Stand aelter als GERAET_ALT_S zeigt
Fehler mit Grund (nie still ein altes Wort). Neue Geraete entstehen ohne Neustart (Hoerer am Koordinator); ein Motor ohne das Feld (aeltere App):
keine Geraete-Sensoren, kein Fehler. (2) Schutz "Motor schweigt -> Normalzustand" auch fuer Geraete: der Waechter des Hauptmotors stellt nach
AUSSEN_N_MIN (dieselbe Frist wie der Zusatzakku) je Geraet die Werte zurueck, die der letzte gute Zustand als von der App gestellt nennt (Feld
stellt_hier {entity: wert} wie MOTOR_V13 GERAETE_ZUSTAND_V1; {} = nichts von uns; die juengste Antwort zaehlt mit: nur ein nicht leeres stellt_hier
stellt): Schalter aus, Zahl auf den Grundwert (Feld basis; fehlt er: nichts, der Text sagt es) -- und nur, wenn der Wert unmittelbar vorher noch der
gestellte ist (sonst Hand: nichts). Die zweite Stelle mit HA-Diensten ist geraete_stellen() (nur GERAET_DIENSTE: switch/input_boolean.turn_off,
number/input_number.set_value). Der Text steht am Sensor Motor schweigt, die Ergebnisse im Attribut geraete_gestellt. Ohne Geraete im Zustand
rechnet alles wie V15.
GERAETE_ALT_V1 (Zweitpruefer N2, 13.12.): steht der Treiber, waehrend der Motor lebt, bleiben eigene An-Werte stehen -- darum loest der Waechter des
Hauptmotors je guter Antwort zusaetzlich je Geraet aus, wenn alter_s > GERAET_ALT_SCHUTZ_S (600 s) und stellt_hier nicht leer ist: dieselbe Handlung
(geraete_stellen, nur eigene Werte, unmittelbar davor geprueft), einmal je Ausfall; wieder scharf erst, wenn der Kanal frisch ist. Ein Geraet mit
profil (Schrittfolge, WP ab Bau 1b) faellt nie unter den Schutz (beide Ausloeser). Der Satz steht am Sensor des Geraets im Attribut grund.

V15 PLAN_MOTOR_V1 (e5512b, SCHNITT_48 Abschnitt 4, Paket 2: Kette und Kern ziehen in die App; Rueckweg ein --zurueck e5512b): motor.json darf
zusaetzlich {"plan": "http://host:port"} tragen -- der Motor, dessen Plan (GET /api/v1/plan) und Lernzustand (GET /api/v1/lernen) die Seite zeigt
(am Referenzstandort nach der Uebergabe U2 der Motor der App, der beide aus dem Kettenheim liest, MOTOR_V11). Geprueft wie steller (adresse_pruefen);
gelesen JE ABFRAGE (plan_ziel im Executor), so dass das Buendel U2 und sein Rueckweg ohne Neustart von Home Assistant wirken. Ohne Feld, ohne Datei
oder am Eintrag aus der App (entry.data adresse): der Hauptmotor wie V14. Feld kaputt oder motor.json unlesbar: ok false mit Grund an die Seite
(nie still der Hauptmotor). Nur die zwei lesenden Kommandos plan und lernen; Zustand, Schutz-Befehle und Diagnose bleiben am Hauptmotor.

V14 STELLER_STAND_V1 (e4712a, Auftrag BAU_2026-12-42 Abschnitt 1, offen aus e4512b): der Sensor "Motor schweigt" (immer verfuegbar, auch bei
stillem Hauptmotor) traegt zusaetzlich das Attribut steller_stand -- je Steller-Motor dessen Schutz-Stand aus dem letzten guten Abruf seines Koordinators (steller_stand(): erreichbar,
stumm_seit, not_aus, seit, von, je Stellweg nach_plan und seit; der Sensor setzt stand_seit = seit wann dieser Stand unveraendert gilt); der Sensor schreibt neu, sobald ein Steller-Motor
neu abgefragt ist. Die Seite zeigt daraus den Stand je Motor, solange er gilt (statt nur 120 s eines Fehlertexts). Nur lesend; ohne steller kein
Attribut (wie V13). Kein neues Kommando, keine neue Entity.

V13 STELLER_MOTOR_V1 (e4512b, RESTPLAN P3 C: der Zusatzakku zieht in die App, der Eintrag bleibt am Rechner): motor.json darf zusaetzlich
{"steller": {"<stellweg>": "http://host:port"}} tragen -- je Stellweg der Motor, der ihn stellen kann (am Referenzstandort d2 -> Motor der App).
Fuer jede solche Adresse laeuft ein zweiter Koordinator (GET /api/v1/zustand, sonst nichts) mit eigenem AussenWaechter, der nur seine Stellwege
kennt und wie V12 nur stellt, was dieser Motor zuletzt selbst stellte (stellt_hier); sein Text steht im Attribut steller des Sensors "Motor
schweigt". Not-Aus und "wieder nach Plan" des Akkus (bereich akku) gehen an den Hauptmotor UND an jeden Steller-Motor, "nach Plan / nicht nach
Plan" eines Stellwegs an den Hauptmotor und an dessen Steller-Motor -- dieselben drei Pfade, derselbe Schluessel, kein neues Kommando. Scheitert
einer, kommt ein Fehler mit dem Namen des Motors an die Seite (nie still), auch wenn der andere ausgefuehrt hat. WP (bereich wp) nur Hauptmotor.
Ohne steller (oder kaputt: Fehler im Log, keine Steller-Motoren) wie V12. Kein zweiter Eintrag, keine neue Entity.

V12 STELLER_AUSSEN_V1 (e4412c, RESTPLAN P3 A2: der Stellweg kann in der App statt auf dem Rechner gestellt werden): der AussenWaechter eines Eintrags
stellt einen Stellweg nach AUSSEN_N_MIN Motor-Schweigen nur, wenn der LETZTE gute Zustand SEINES Motors (k.data; bleibt bei UpdateFailed stehen)
schutz.stellwege[n].stellt_hier == True sagte (MOTOR_V10: Treiber-Marker und Freigabe des Managers liegen bei ihm) -- sonst stellt ein anderer
Motor (oder keiner), und die Integration waere ein zweiter Schreiber. Motor vor MOTOR_V10 (das Feld gibt es dort nicht): wie V11. Kein guter Zustand
seit dem HA-Start (k.data None): nichts gestellt, der Text sagt es. Je Eintrag ein Motor (single_config_entry): der Eintrag beobachtet nur seinen.

V11 WP_ANHALTEN_V1 (e3412c; Nutzer 03.12. ~10:35 "so wie vorgeschlagen": "Waermepumpe anhalten" fuer alle, "wieder nach Plan" nur Admin): KEIN neues
Kommando und KEIN neuer Pfad -- die zwei bestehenden Kommandos energiesteuerung/not_aus (jeder) und not_aus_aufheben (require_admin) nehmen ein Feld
bereich: "akku" (Vorgabe, der Body an den Motor wie V10) | "wp" (Body {von, bereich: wp, rolle: Admin|Nutzer} bzw. {von, bereich: wp}). Der Motor
(MOTOR_V8) legt dann ~/motor/wp_anhalten.json an bzw. nimmt sie weg; der Verteiler (V134) plant die Waermepumpe aus. Dazu button.energiesteuerung_wp_anhalten
(Knopf "W\u00e4rmepumpe anhalten", jeder; derselbe Weg) und binary_sensor.energiesteuerung_motor_wp_angehalten ("W\u00e4rmepumpe angehalten": seit, von,
rolle, grund, kaputt aus zustand.schutz.wp_angehalten; ein Motor ohne das Feld: nicht verfuegbar). Akku-Steuerung unveraendert.

V10 REKONF_V1 (e3312b; Auftrag 01.12.: Zahnrad Stufe 2 "Aendern ..."): ein Kommando NUR fuer Admins, energiesteuerung/aendern_vormerken {rolle} -- prueft
die Rolle am Katalog der Integration (rekonf.rolle_gueltig), merkt sie fuer den naechsten Neu-konfigurieren-Flow DIESES Nutzers im Speicher vor
(hass.data, rekonf.merken, laeuft nach rekonf.VORMERK_S = 10 min ab, wird vom Flow verbraucht) und antwortet mit der Kennung des Eintrags (fuer den
Weg der Seite auf die Integrationsseite). Schreibt keine Datei, keinen Zustand, ruft keinen Dienst und nicht den Motor. Ohne geladenen Eintrag ok False.

V9 SCHUTZ_AUSSEN_V1 + LERNZUSTAND_V1 (e3212c, B4/B6): schweigt der Motor AUSSEN_N_MIN (18) Minuten, stellt die Integration genau einmal je Ausfall
die Akku-Stellwege mit HA-Stellgliedern (Referenzstandort: Zusatzakku) auf den Normalzustand des Katalogs -- die einzige Stelle mit HA-Diensten ist
aussen_stellen() (nur select.select_option und number.set_value, nur Entities der Rollen aus anzeige.json); binary_sensor Motor schweigt
(kein CoordinatorEntity). Dazu das LESENDE Kommando energiesteuerung/lernen (GET /api/v1/lernen) und je Stellweg der Selbsttest des Motors
(schutz.selbsttest) als Attribut.

V8 SCHUTZ_V1 (e3212a; Nutzer 24.11.: Not-Aus darf jeder im Haus, aufheben und "nach Plan" an/aus nur Admin; Nutzer 01.12.: "nach Plan" aus =
Normalzustand): der EINE Schreibweg an den Motor ist motor_senden() -- POST an genau einen der drei Pfade SCHUTZ_PFADE (/api/v1/not_aus,
/api/v1/not_aus_aufheben, /api/v1/scharf), Kopf X-Motor-Schluessel mit dem Inhalt von /config/energiesteuerung/.motor_schluessel (im Executor
gelesen, Form 64 hex; die Datei legt das Buendel an; am Standort ohne Rechner die Integration aus der Discovery der App, SCHLUESSEL_APP_V1), Timeout ZEIT_S; gerufen nur aus schutz_befehl(), danach holt der
Koordinator den Zustand neu. Fehlt der Schluessel, scheitert jeder Befehl mit HomeAssistantError 'Schluessel fehlt'. Der Schluessel steht nie im
Code, im Log oder in einer Antwort. Drei WS-Kommandos: energiesteuerung/not_aus (jeder angemeldete Nutzer; von = sein Name),
energiesteuerung/not_aus_aufheben und energiesteuerung/scharf_setzen {stellweg, scharf} (beide require_admin; ein Nein des Motors (409) kommt als
{ok: false, grund} zurueck, kein Fehler). Entities aus zustand.schutz (alle CoordinatorEntity: Motor tot -> nicht verfuegbar; ein Motor ohne schutz
ebenso): button Not-Aus (button.energiesteuerung_not_aus, jeder; wie not_aus, von = Nutzer des Drucks, sonst 'Knopf'), binary_sensor Not-Aus und je
Stellweg mit Test im Katalog der Integration (anlage/katalog.json) '<Name> nach Plan' (an = der Motor stellt ihn nach Plan). Kein Schalter, kein
Dienst. Was vor V8 unten steht ('kein POST'), gilt fuer alles ausser motor_senden().

V7 KARTE_V1 (e2612a, Nutzer 26.11. 19:16 "ja mach A"): frontend/karte.js wird als Modul fuer jede Seite von HA angemeldet
(frontend.add_extra_js_url, beim Entladen wieder ab) -- die Dashboard-Karte custom:energiesteuerung-karte setzt die Seite Strom + Waerme
als erste Ansicht des Hauptdashboards ein (dieselbe Seite, kein zweiter Code). Sonst unveraendert.

V5 GRUPPE_V1 (Nutzer 25.11. 13:18: Zusatzakku und Zusatz-PV auf Wunsch mit Hauptakku und Haupt-PV zusammenlegen, nur Anzeige): die Anordnung
traegt je Ausrichtung neben kacheln ein Feld gruppen (Liste von Listen der Ding-Kennungen, je 2 bis 50, jede Kennung hoechstens einmal);
eine Datei ohne gruppen bleibt gueltig. anordnung.json wird 0644 geschrieben wie ihre Nachbarn (Chronik NACHRUECKEN 25.11. Abschnitt 2: 0600 sperrte
einen Leser als hassio aus). Was das Gesicht schreibt, bleibt diese eine Datei.

V4 ANORDNUNG_V1 (Nutzer 25.11. 11:08: Anordnung in HA, fuer alle Geraete): energiesteuerung/anzeige liefert dazu die gespeicherte
Anordnung des Anlagenbilds (/config/energiesteuerung/anordnung.json, je Ausrichtung quer/hoch die Rechtecke der Kacheln; fehlt sie oder
ist sie kaputt: None und ein Grund). EIN schreibendes Kommando, nur fuer Admins: energiesteuerung/anordnung_speichern -- prueft die Form
(anordnung_pruefen) und schreibt genau diese eine Datei atomar (eigene Temp-Datei im selben Ordner, dann ersetzt; zwei Speicherungen zugleich
warten aufeinander); die vorige Fassung bleibt als Kopie anordnung.vorher.json, anordnung.json fehlt nie. Sonst schreibt das Gesicht nichts: kein Dienst, kein Zustand, kein POST an den Motor.

Liest den Motor (Schnittstelle 1, nur GET /api/v1/zustand alle 30 s) und gibt den Entities des Eintrags und der Seite 'Strom + Waerme'
in der Seitenleiste ihre Werte. Adresse des Motors: entry.data['adresse'] (Eintrag aus der Discovery der App, S5), sonst
/config/energiesteuerung/motor.json ({"adresse": "http://host:port"}, Referenzstandort). Fehlt beides, legt der Eintrag nichts an (wie V14).
Ist sie kaputt, stehen alle Entities auf 'nicht verfuegbar' und der Grund im Log.
Motor tot (Verbindung abgelehnt, Zeitablauf 10 s, HTTP != 200, falsche Schnittstelle) oder Heartbeat aelter als 180 s -> UpdateFailed
-> alle Entities 'nicht verfuegbar' mit dem Zeitpunkt des Ausfalls (last_changed). Schreibt nichts: kein Dienst, keine Datei, kein POST.
V3 (S6/S7 lesend): die Seite traegt das Anlagenbild (frontend/anlagenbild.js) und den Zeitstrahl (frontend/zeitstrahl.js), je mit
eigenem Cache-Bust (md5-8 der Datei in der Panel-Konfiguration). Zwei LESENDE WebSocket-Kommandos ohne Admin-Pflicht (Bau-Auftrag T2):
energiesteuerung/anzeige -> das Anzeige-Modell (ANZEIGE_APP_V1: von der App, sonst /config/energiesteuerung/anzeige.json; ANZEIGE_V1, Rolle -> Entity aus dem Standort,
vom Buendel geliefert und beim Einspielen gegen den Standort geprueft); energiesteuerung/plan -> GET /api/v1/plan des Motors (heute 404:
'kommt mit dem naechsten Motor-Stand'). Kein Handler ruft einen Dienst, schreibt eine Datei oder einen Zustand. Der Prototyp (V2) ist weg.
"""
from __future__ import annotations

import asyncio
import contextlib
import contextvars
import hashlib
import json
import logging
import os
import pickle
import re
import shutil
import tempfile
import time
from datetime import datetime, timedelta
from typing import Any
from urllib.parse import quote

import aiohttp
from yarl import URL

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import CoordinatorEntity, DataUpdateCoordinator, UpdateFailed

from .basis import evcc_quelle as _evcc   # EVCC_ABGLEICH_V1
from . import kacheln   # EIGENE_KACHEL_V1
from . import rekonf as _rekonf   # REKONF_V1: nur rolle_gueltig und merken (der Rechenkern bleibt ungeladen)

VERSION = 'GESICHT_V57'   # V57 (Paket 77, 01.01.2027): STILLE_WERTE_V1. V56 (Paket 75, 31.12.2026): WOZU_V1. V55 (Paket 73, 31.12.2026): ZEITFELD_V1. V54 (Paket 72, 31.12.2026): ABSAGE_KLAR_V1. V53 (Paket 71, 30.12.2026): APP_HOLEN_V1. V52 (Paket 69, 30.12.2026): RUECKBLICK_GANZ_V1. V51 (Paket 67, 29.12.2026): PV_RUECKBLICK_V1, Vorbereitung der Einrichtung mit Balken. V50 (Paket 66, 28.12.2026): Fahrtage und Das ist kein Auto (FAHRTAG_V1, KEIN_AUTO_V1), PLAN_WAECHTER_V1. V49 (Paket 65, 27.12.2026): eigene Kacheln, altes Bild heraus, Tag antippen. V48 (Paket 64, 27.12.2026): Ladestand je Auto, Seite laedt sich nach einem Update neu, Kesselfelder. V47 (Paket 63, 27.12.2026): gespart mit Haushaltsgeraeten und Autos. V46 (Paket 62, 26.12.2026): Ersparnis der App in den Stromkosten. V45 (Paket 61, 26.12.2026): PV je Flaeche, neue Startseite. V44 (Paket 54, 25.12.2026): TEILE_V1 (Zustand je Teil), GESEHEN_TEST_V1 (bestandener Schalt-Test laesst sich ueberall wegklicken). V43 (Paket 53, 25.12.2026): EVCC_FENSTER_V1 (Fenster der Waermepumpe ueber evcc), LADEZIEL_KOSTEN_V1 (was das Ladeziel gekostet hat). V42 (Paket 52, 24.12.2026): PREISGRENZE_V1 (faellt die App aus, nimmt die Integration ihre Preisgrenze in evcc zurueck). V41 (Paket 51, 24.12.2026): WERT_ANGESAGT_V1 (der angesagte Wert gilt als Wert der App). V40 (Paket 50, 24.12.2026): DEWO_NAME_V1 (Regler-Zeichen in der Seitenleiste). V39 (Paket 49, 24.12.2026): NUR_ZEIGEN_V1, Schalt-Test mit Ansage. V38 (Paket 48, 24.12.2026): EVCC_ERREICHT_V1 (antwortet unter der eingetragenen Adresse evcc?). V37 (Paket 46, 24.12.2026): KOSTEN_JAHR_V1, STELLT_RUHE (zwoelfmal derselbe andere Wert -> stuendlich), der Knopf wartet auf seine Zahl. V36 (Paket 45, 23.12.2026): STELLT_MERK_V1: startet Home Assistant neu, waehrend die App schweigt, gehen Akku, Waermepumpe, Thermostat und Schalter aus dem Merk-Stand zurueck; nicht Erreichbares alle fuenf Minuten wieder. V35 (Paket 45, 23.12.2026): KOSTEN_V1: Tageskosten mit und ohne Steuerung. V34 (Paket 44, 23.12.2026): STELLT_ECHT_V1: was die App gerade in der Hand hat. V33 (Paket 43, 22.12.2026): stellt, baender (lesend), lernen_ausnahme (nur Admin). V32 (ERSTKONTAKT_V1, PROGNOSE_WAHL_V1, 22.12.2026): anlage_da (hat die App schon eine Anlage?), prognose_holen je Quelle. V31 (BOERSE_APP_V1, 22.12.2026): boerse_holen. V30 (Paket 41): standort_holen nennt ohne_motor, wenn keine Adresse eingerichtet ist. V29 (HAUSBILD Schritt 1): ANZEIGE_APP_V1 -- das Anzeige-Modell kommt von der App (GET /api/v1/anzeige), die gelieferte Datei ist nur noch der Rueckfall. V28 (Paket 39): SCHALT_TEST_ANZEIGE_V1 -- schalt_test_holen (GET, nur lesend). V27 (Paket 29): AKKU_SCHUTZ_V1 mit Abfrage (Hausakku ueber HA), WP_SCHUTZ_V1 (WP ueber Hersteller-Integration) . V26: V26 HAUSHALT_START_V1 SOFORT_V1 (Paket HAUSHALT_START): Knoepfe Anmelden/Abmelden auch fuer modus fernstart, dritter Knopf "<Name> jetzt starten" (Anmeldung mit Frist in 3 min). V25 V25 RAHMEN_WAECHTER_V1 (nach Paket 23): schweigt die App 5 min oder steht der Kanal des Stellwegs evcc_rahmen, setzt die Integration residualPower/prioritySoc in evcc vom noch stehenden eigenen Wert auf den Wert des Menschen zurueck (neunte Ausnahme rahmen_zurueck). V24 BETRIEBSART_V1 (Paket 24, 1.26.0): Schutz Motor schweigt stellt ein Geraet mit Betriebsarten auf die Normal-Betriebsart (basis), nur wenn noch die von der App gestellte steht. WAERME_WAECHTER_V1: schweigt die App 5 min oder steht der Kanal des evcc-Stellwegs, stellt die Integration den Waerme-Ladepunkt in evcc einmal von unserem now auf off (achte Ausnahme waerme_aus). V23 IPROTOKOLL_V1 (Paket 19, 1.19.0): jeder POST an den Motor eine Zeile im Protokoll der Integration (Pfad, was, HTTP-Status, Grund; nie ein Wert). V22 REGISTRY_PUTZ_V1 (Paket 17): Entities je Geraet ohne Geraet im Zustand des Motors gehen aus der Registry (Karenz 10 min, nach eigenem Entfernen sofort). V21 SCHLUESSEL_APP_V1 (Paket 14): meldet die App unter der Adresse des Hauptmotors einen eigenen Schluessel (Discovery, Feld schluessel), gilt er und steht in .motor_schluessel; ohne Feld wie V20. V20 MOTOR_PFADE_V1 NORMAL_AN_V1 ANMELDEN_V1 (Paket 13): vier Motor-Pfade mehr (Standort, Schalt-Test, Anmeldung, Selbsttest), Schutz stellt Geraete mit normal an auf an, Knoepfe Anmelden/Abmelden. V19 SATZ_ANZEIGE_V1 (Paket 11): formel, probe, satz am Sensor je Geraet (durchgereicht). V18 PROFIL_MERK_V1 (Paket 9): Schutz-Kandidaten im HA-Store, nach einem HA-Start ohne Motor-Antwort aus dem gemerkten Stand. V17 PROFIL_SCHUTZ_V1 (Bau 1b): halten.aus des Profils (WP) ohne App, alle 5 min, nie ein. V16 GERAETE_GESICHT_V1 (Bau 1): Sensor je Geraet aus zustand.geraete, Schutz Motor schweigt auch fuer Geraete (nur eigene Werte, Hand bleibt). V15 PLAN_MOTOR_V1 (e5512b): motor.json plan -> Plan und Lernzustand von diesem Motor. V14 STELLER_STAND_V1 (e4712a): Attribut steller_stand am Sensor Motor schweigt -- Schutz-Stand je Steller-Motor. V13 STELLER_MOTOR_V1 (e4512b): motor.json steller -> zweiter Motor je Stellweg. V12 STELLER_AUSSEN_V1 (e4412c): Waechter stellt nur, was sein Motor zuletzt selbst stellte (stellt_hier). V11 WP_ANHALTEN_V1 (e3412c): Feld bereich an not_aus/not_aus_aufheben, Knopf und binary_sensor der Waermepumpe. V10 REKONF_V1 (e3312b): energiesteuerung/aendern_vormerken (nur Admin, nur im Speicher). V9 SCHUTZ_AUSSEN_V1 + LERNZUSTAND_V1 (e3212c). V8 SCHUTZ_V1 (e3212a): Schreibweg an den Motor (Not-Aus, nach Plan an/aus). V7 KARTE_V1 (e2612a): frontend/karte.js als Modul fuer alle Dashboards (custom:energiesteuerung-karte)
DOMAIN = 'energiesteuerung'
PROFIL_STORE = DOMAIN + '.profil_schutz'   # PROFIL_MERK_V1: /config/.storage/energiesteuerung.profil_schutz
PROFIL_STORE_FASSUNG = 1
LOGGER = logging.getLogger(__package__)

DATEI = ('energiesteuerung', 'motor.json')      # unter /config
SCHNITTSTELLE = 1
PFAD_ZUSTAND = '/api/v1/zustand'
ABFRAGE_S = 30
ZEIT_S = 10
VORSCHAU_ZEIT_S = 30   # ECHT_TEST_V1: die App sieht am Geraet nach, bevor sie sagt, was der Schalt-Test tun wird
HERZ_GRENZE_S = 180                               # SCHNITTSTELLE.md Abschnitt 2: Motor tot ab herzschlag_alter_s > 180
SCHLUESSEL_DATEI = ('energiesteuerung', '.motor_schluessel')   # SCHUTZ_V1: unter /config, Modus 600; legt das Buendel an -- SCHLUESSEL_APP_V1: am Standort ohne Rechner die Integration aus der Discovery der App
SCHLUESSEL_KOPF = 'X-Motor-Schluessel'
SCHLUESSEL_FORM = re.compile(r'[0-9a-fA-F]{64}')
SCHLUESSEL_APP = True   # SCHLUESSEL_APP_V1 (GESICHT_V21). Rueckweg: sed -i 's/^SCHLUESSEL_APP = True/SCHLUESSEL_APP = False/' gesicht.py
REGISTRY_PUTZ = True   # REGISTRY_PUTZ_V1 (GESICHT_V22). Rueckweg: sed -i 's/^REGISTRY_PUTZ = True/REGISTRY_PUTZ = False/' gesicht.py (dann wie V21: nie geraeumt)
PUTZ_KARENZ_S = 600.0   # REGISTRY_PUTZ_V1: so lange muss ein Geraet ununterbrochen im gueltigen Zustand fehlen
PUTZ_SOFORT_S = 600.0   # REGISTRY_PUTZ_V1: so lange gilt 'sofort' nach dem eigenen Entfernen
PUTZ_UID = re.compile(r'motor_(geraet|anmelden|abmelden|sofort)_([a-z0-9_]{1,40})')   # REGISTRY_PUTZ_V1: nur die Entities je Geraet (sensor.py, button.py)
DISCOVERY_ZEIT_S = 5   # SCHLUESSEL_APP_V1: hoechstens so lange fragt ein Befehl den Supervisor
DISCOVERY_DIENST = 'energiesteuerung'   # SCHLUESSEL_APP_V1: service der Meldung der App (start.py SERVICE)
ADRESSE_NACHHOLEN = True   # ADRESSE_NACHHOLEN_V1 (Befund beim ersten fremden Standort 19.12.: Integration VOR der App eingerichtet -> Eintrag ohne
# Adresse; HA uebergeht bei single_config_entry die spaetere Meldung der App). Rueckweg: sed -i 's/^ADRESSE_NACHHOLEN = True/ADRESSE_NACHHOLEN = False/' gesicht.py
PFAD_NOT_AUS = '/api/v1/not_aus'                  # SCHUTZ_V1: die drei Schreib-Pfade des Motors (SCHREIBWEG_V1), sonst keiner
PFAD_NOT_AUS_AUFHEBEN = '/api/v1/not_aus_aufheben'
PFAD_SCHARF = '/api/v1/scharf'
SCHUTZ_PFADE = (PFAD_NOT_AUS, PFAD_NOT_AUS_AUFHEBEN, PFAD_SCHARF)
MOTOR_PFADE = True   # MOTOR_PFADE_V1 (Paket 13). Rueckweg: sed -i 's/^MOTOR_PFADE = True/MOTOR_PFADE = False/' gesicht.py -- dann nur die drei Pfade wie V19
PFAD_STANDORT = '/api/v1/standort'          # MOTOR_PFADE_V1: POST {aktion, ...} (nur Admin, ueber die Optionen/den Assistenten); GET lesend
PFAD_STELLWEG_TEST = '/api/v1/stellweg_test'   # POST {stellweg, von} (nur Admin)
PFAD_ANMELDUNG = '/api/v1/anmeldung'        # POST {stellweg, an, fertig_bis?, von} (jeder Nutzer, Knopf)
PFAD_PROBE = '/api/v1/probe'                # POST {stellweg, dauer_min, von} | {stellweg, ende: true} (nur Admin)
PFAD_UEBERNEHMEN = '/api/v1/uebernehmen'    # UEBERNAHME_APP_V1 (1.20.0): POST {aktion zeigen|uebernehmen|verwerfen, entwurf?, von} (nur Admin, Optionen)
PFAD_ZUGANG = '/api/v1/zugang'              # ZUGANG_APP_V1 (20d): POST {aktion zeigen|setzen|loeschen, name?, wert?, von} (nur Admin, Optionen; nie ein Wert im Protokoll)
PFAD_BAENDER = '/api/v1/baender'   # BAENDER_V1: GET lesend, ohne Schluessel; nie in PFADE_NEU
PFAD_KOSTEN = '/api/v1/kosten'   # KOSTEN_V1: GET lesend, ohne Schluessel; nie in PFADE_NEU
PFAD_PV_RUECKBLICK = '/api/v1/pv_rueckblick'   # PV_RUECKBLICK_V1: GET lesend, ohne Schluessel; nie in PFADE_NEU
PFAD_STELLT = '/api/v1/stellt'   # STELLJOURNAL_V1: GET lesend, ohne Schluessel -- was die App in den letzten Tagen gestellt hat; nie in PFADE_NEU
PFAD_SCHALT_TEST = '/api/v1/schalt_test'     # SCHALT_TEST_ANZEIGE_V1 (Paket 39): GET lesend, ohne Schluessel -- was ein Schalt-Test gerade tut; nie in PFADE_NEU
PFAD_FAHRTAG = '/api/v1/fahrtag'            # FAHRTAG_V1: alle fuenf Minuten, an welchen Tagen ein Auto gebraucht wird (fahrtag.py)
PFADE_NEU = (PFAD_STANDORT, PFAD_STELLWEG_TEST, PFAD_ANMELDUNG, PFAD_PROBE, PFAD_UEBERNEHMEN, PFAD_ZUGANG, '/api/v1/lernen', '/api/v1/nachsehen', PFAD_FAHRTAG)   # GLEICH_V1: nachsehen = der Treiber sieht nach einem Geraet gleich, er entscheidet allein; LERNKARTE_V1: POST = einen Tag oder ein Geraet vom Lernen ausnehmen
SCHUTZ_NAMEN = {'hausakku': 'Hausakku', 'ladeziel': 'Ladeziel', 'd2': 'Zusatzakku'}   # Anzeige je Stellweg (Wortliste REGELN 11.83)
BEREICHE = ('akku', 'wp', 'nur_zeigen')   # WP_ANHALTEN_V1: Feld bereich der zwei Not-Aus-Kommandos (Vorgabe akku = wie V10); NUR_ZEIGEN_V1: das ganze Haus samt Waermepumpe
KATALOG_DATEI = os.path.join(os.path.dirname(__file__), 'anlage', 'katalog.json')
VON_MAX = 60

PANEL_PFAD = 'strom-waerme'                       # gemessen frei 24.11. 08:36 (get_panels, lovelace/dashboards/list)
PANEL_TITEL = 'Strom + W\u00e4rme'
PANEL_ICON = 'mdi:tune'
PANEL_ELEMENT = 'energiesteuerung-panel'
STATIC_URL = '/energiesteuerung_static'
PANEL_DATEI = 'panel.js'
KARTE_DATEI = 'karte.js'   # KARTE_V1: die Seite als Dashboard-Karte (Startseite des Hauptdashboards, Nutzer 26.11. 19:16) [BEREINIGT_V1]
_KARTE = DOMAIN + '_karte_url'
ORDNER_JS = os.path.join(os.path.dirname(__file__), 'frontend')
PLATTFORMEN = [Platform.SENSOR, Platform.BINARY_SENSOR, Platform.BUTTON]   # SCHUTZ_V1: dazu der Knopf Not-Aus
_STATIC = DOMAIN + '_static_md5'
BILD_DATEI = 'anlagenbild.js'
ZEIT_DATEI = 'zeitstrahl.js'
ANZEIGE_DATEI = ('energiesteuerung', 'anzeige.json')   # unter /config, nie im statischen Pfad (H2 9.6)
ANZEIGE_APP = True   # ANZEIGE_APP_V1: das Modell, das die App nennt, geht vor (jeder Standort hat damit Anlagenbild, Zeitstrahl und "Anlage aendern"). Rueckweg: sed -i 's/^ANZEIGE_APP = True/ANZEIGE_APP = False/' gesicht.py (nur anzeige.json, wie V28)
PFAD_BOERSE = '/api/v1/boersenpreis'   # BOERSE_APP_V1: GET lesend (ab MOTOR_V37)
ZEIT_BOERSE_S = 15
PFAD_PROGNOSE = '/api/v1/pv_prognose'   # PROGNOSE_WAHL_V1: GET lesend (ab MOTOR_V38)
ZEIT_PROGNOSE_S = 20
PFAD_ANZEIGE = '/api/v1/anzeige'   # ANZEIGE_APP_V1: GET lesend (ab MOTOR_V34)
ANZEIGE_APP_NAME = 'anzeige_app.json'   # ANZEIGE_APP_V1: das zuletzt gelesene Modell der App, neben anzeige.json
ANZEIGE_APP_ALLE_S = 900   # so oft nachgelesen; sofort nach jeder Aenderung am Standort, beim Oeffnen der Seite und wenn die App wieder antwortet
_ANZEIGE_SPERRE = asyncio.Lock()   # zwei Abrufe zugleich schreiben nacheinander
PFAD_PLAN = '/api/v1/plan'
PFAD_LERNEN = '/api/v1/lernen'   # LERNZUSTAND_V1 (e3212c)
PLAN_FEHLT = 'kommt mit dem n\u00e4chsten Motor-Stand'
_WS = DOMAIN + '_ws_angemeldet'
ANORDNUNG_DATEI = ('energiesteuerung', 'anordnung.json')   # unter /config; das EINE, was das Gesicht schreibt (ANORDNUNG_V1)
ANORDNUNG_VORHER = 'anordnung.vorher.json'
BAENDER_JS = 'baender.js'   # BAENDER_V1: je Geraet ein Zeitband (Rueckschau, jetzt, Vorschau)
LERNEN_JS = 'lernen.js'   # LERNKARTE_V1: "Was die App gelernt hat"
WASSER_JS = 'wasser.js'   # WW_KARTE_V1: die Karte Warmwasser
ZEITFELD_JS = 'zeitfeld.js'   # ZEITFELD_V1: Datum und Uhrzeit fuer die Karten Urlaub, Verbrauch und Holz
URLAUB_JS = 'urlaub.js'   # URLAUB_ALLE_V1: die Karte Urlaub
VORHABEN_JS = 'vorhaben.js'   # VORHABEN_V1: die Karten "Grosser Verbrauch geplant" und "Kein Holz bis"
KOSTEN_JS = 'kosten.js'   # KOSTEN_V1: "Was der Strom gekostet hat"
STELLT_JS = 'stellt.js'   # STELLJOURNAL_V1: Liste "Was die App geregelt hat" und "Zuletzt gestellt"
ANORDNUNG_VERSION = 'ANORDNUNG_V1'
ANORDNUNG_ARTEN = ('quer', 'hoch')
ANORDNUNG_MAX_BYTES = 65536
ANORDNUNG_MAX_KACHELN = 200
ANORDNUNG_GRUPPEN_MAX = 50       # GRUPPE_V1: dieselben Grenzen wie gruppenPruefen im Bild
ANORDNUNG_TEILE_MAX = 50
_SPEICHER_SPERRE = asyncio.Lock()   # zwei Admin-Geraete speichern zugleich -> nacheinander (Zweitpruefer e2212a)


def adresse_lesen(pfad: str) -> tuple[str | None, str | None, bool]:
    """motor.json -> (adresse, fehler, da). Ohne Datei (None, None, False); kaputt (None, Grund, True)."""
    if not os.path.isfile(pfad):
        return None, None, False
    try:
        with open(pfad, encoding='utf-8') as f:
            d = json.load(f)
    except (OSError, ValueError) as x:
        return None, 'motor.json unlesbar (%s)' % type(x).__name__, True
    return adresse_pruefen(d.get('adresse') if isinstance(d, dict) else None)


STELLER_WER = 'Motor f\u00fcr %s'   # STELLER_MOTOR_V1: Name eines Steller-Motors in Texten (Stellweg-Namen aus SCHUTZ_NAMEN)
STELLER_MAX = 8
STELLER_KAPUTT = 'Steller-Motor f\u00fcr %s ung\u00fcltig: %s'   # Nachbesserung ZP 1/2: Text an Seite und Sensor
PLAN_FELD = 'plan'   # PLAN_MOTOR_V1 (GESICHT_V15): motor.json -- der Motor fuer Plan und Lernzustand der Seite
PLAN_KAPUTT = 'Plan-Motor ung\u00fcltig: %s'   # PLAN_MOTOR_V1: Text an die Seite (nie still der Hauptmotor)



def stellt_geraete(k: Any) -> tuple[bool | None, list[str] | None]:
    """STELLT_ECHT_V1 (22.12.2026: 'Motor stellt Geraete' stand immer auf aus -- das Feld scharf des Motors ist ein fester Wert der Gesundheitspruefung):
    stellt die App gerade etwas nach Plan? -> (an, [Worte]) aus schutz.stellt des Hauptmotors (motor.py _stellt) und seiner Steller-Motoren; k = Koordinator.
    Einer stellt = an. Sonst unbekannt (None), sobald einer keine Auskunft gibt (still, Standort unlesbar, App vor Paket 44) -- nie ein still erfundenes 'aus'.
    Wirft nie."""
    worte: list[str] = []
    offen = bool(getattr(k, 'steller_fehler', None))   # ein kaputter Eintrag: dieser Motor wird nie gefragt, er kann trotzdem stellen
    for m in [k] + [k2 for _n, k2 in getattr(k, 'steller', None) or []]:
        d = getattr(m, 'data', None) if getattr(m, 'last_update_success', False) else None
        s = d.get('schutz') if isinstance(d, dict) else None
        L = s.get('stellt') if isinstance(s, dict) else None
        if not isinstance(L, list):
            offen = True
            continue
        worte += [x['wort'] for x in L if isinstance(x, dict) and isinstance(x.get('wort'), str) and x['wort'] not in worte]
    return (True, worte) if worte else (None, None) if offen else (False, [])


def stellt_namen(k: Any) -> set[str] | None:
    """NACH_PLAN_ECHT_V1 (P1-C12): die Stellwege, die die App gerade wirklich stellt (schutz.stellt des Hauptmotors und seiner Steller-Motoren); None,
    sobald einer keine Auskunft gibt oder angehalten ist (im Not-Aus ist die Liste leer, abgeschaltet ist deshalb nichts). Wirft nie."""
    aus: set[str] = set()
    if getattr(k, 'steller_fehler', None):
        return None
    for m in [k] + [k2 for _n, k2 in getattr(k, 'steller', None) or []]:
        d = getattr(m, 'data', None) if getattr(m, 'last_update_success', False) else None
        s = d.get('schutz') if isinstance(d, dict) else None
        if not isinstance(s, dict) or not isinstance(s.get('stellt'), list) or s.get('not_aus') is not None:
            return None
        aus |= {x['name'] for x in s['stellt'] if isinstance(x, dict) and isinstance(x.get('name'), str)}
    return aus


def steller_am_haus(k: Any, name: str) -> bool | None:
    """NACH_PLAN_ECHT_V1: stellt an diesem Haus jemand den Stellweg name? False nur, wenn der Motor 'niemand' sagt und kein Steller-Motor ihn fuehrt;
    None = keine Auskunft (Motor still, Standort unlesbar, App davor). Wirft nie."""
    if getattr(k, 'steller', None) or getattr(k, 'steller_fehler', None):   # ein zweiter Motor kann ihn stellen
        return None
    d = getattr(k, 'data', None) if getattr(k, 'last_update_success', False) else None
    s = d.get('schutz') if isinstance(d, dict) else None
    sw = s.get('stellwege') if isinstance(s, dict) else None
    e = sw.get(name) if isinstance(sw, dict) else None
    st = e.get('steller') if isinstance(e, dict) else None
    return st != 'niemand' if isinstance(st, str) else None


def steller_stand(k: Any) -> list[dict[str, Any]]:
    """STELLER_STAND_V1 (GESICHT_V14): je Steller-Motor von k (Hauptmotor) der Schutz-Stand seiner Stellwege aus dem letzten GUTEN Abruf seines
    Koordinators -- nie geraten: antwortet er nicht, ist erreichbar False und not_aus/nach_plan None (unbekannt); stumm_seit = seit wann (Waechter).
    Bewusst ohne den Zeitstempel jedes Abrufs (sonst schriebe der Sensor bei jedem Abruf neu): das Alter des Stands setzt der Sensor als stand_seit
    (seit wann dieser Stand unveraendert gilt). Wirft nie."""
    aus: list[dict[str, Any]] = []
    for name, k2 in getattr(k, 'steller', None) or []:
        try:
            d = k2.data if k2.last_update_success and isinstance(k2.data, dict) else None
            s = d.get('schutz') if isinstance(d, dict) and isinstance(d.get('schutz'), dict) else None
            w2 = getattr(k2, 'aussen', None)
            au = getattr(w2, 'ausfall', None) if w2 is not None else None
            e: dict[str, Any] = {'name': name, 'erreichbar': d is not None, 'stumm_seit': None,
                                 'not_aus': None, 'seit': None, 'von': None, 'wege': []}
            if d is None:
                e['stumm_seit'] = au[1].isoformat() if au and hasattr(au[1], 'isoformat') else None
            if s is not None:
                n = s.get('not_aus')
                e['not_aus'] = True if isinstance(n, dict) else (False if n is None and 'not_aus' in s else None)
                if isinstance(n, dict):
                    e['seit'], e['von'] = n.get('seit'), n.get('von')
            sw = s.get('stellwege') if s is not None and isinstance(s.get('stellwege'), dict) else {}
            for w in list(getattr(k2, 'steller_wege', None) or []):
                x = sw.get(w) if isinstance(sw.get(w), dict) else {}
                v = x.get('scharf')
                e['wege'].append({'stellweg': w, 'wort': SCHUTZ_NAMEN.get(w, w), 'nach_plan': v if isinstance(v, bool) else None,
                                  'seit': x.get('seit') if isinstance(x.get('seit'), str) else None})
            aus.append(e)
        except Exception as x:   # noqa: BLE001 -- ein kaputter Eintrag kostet nie den Sensor; er steht als unbekannt da
            aus.append({'name': str(name), 'erreichbar': False, 'stumm_seit': None, 'not_aus': None, 'seit': None,
                        'von': None, 'wege': [], 'fehler': type(x).__name__})
    return aus


def plan_ziel(pfad: str | None, haupt: str | None) -> tuple[str | None, str | None]:
    """PLAN_MOTOR_V1 (GESICHT_V15): die Adresse fuer GET /api/v1/plan und /api/v1/lernen -> (adresse, None) oder (None, Grund fuer die Seite).
    pfad = motor.json des Eintrags (None am Eintrag aus der App). Ohne pfad, ohne Datei oder ohne Feld plan: der Hauptmotor haupt (wie V14).
    Feld plan geprueft wie steller (adresse_pruefen); kaputt oder Datei unlesbar: kein Ziel, Grund (nie still der Hauptmotor). Liest nur, wirft nie;
    je Abfrage im Executor gerufen (das Buendel U2 und sein Rueckweg wirken ohne Neustart)."""
    if not pfad:
        return haupt, None
    try:
        with open(pfad, encoding='utf-8') as f:
            d = json.load(f)
    except FileNotFoundError:
        return haupt, None
    except (OSError, ValueError) as x:
        return None, PLAN_KAPUTT % ('motor.json unlesbar (%s)' % type(x).__name__)
    roh = d.get(PLAN_FELD) if isinstance(d, dict) else None
    if roh is None:
        return haupt, None
    a, f_, _ = adresse_pruefen(roh)
    if f_ or not a:
        return None, PLAN_KAPUTT % (f_ or 'ohne Adresse').replace('motor.json: ', '').replace('motor.json ', '')
    return a, None


def adresse_norm(a: str) -> str:
    """STELLER_MOTOR_V1 (Nachbesserung ZP 4): eine gepruefte Adresse -> Vergleichsform scheme://host:port (Host klein, Punkt am Ende weg, Port ausgeschrieben)."""
    try:
        u = URL(a)
        return '%s://%s:%s' % (u.scheme, (u.host or '').lower().rstrip('.'), u.port)
    except (ValueError, TypeError):
        return a


def steller_lesen(pfad: str, haupt: str | None) -> tuple[dict[str, list[str]], list[tuple[str, str]]]:
    """STELLER_MOTOR_V1: motor.json -> ({adresse: [stellwege]}, [(stellweg, Fehlertext)]). Ohne Feld steller ({}, []) = wie V12.
    Nachbesserung ZP 1/2: ein kaputter Eintrag ist nie still -- er steht als Fehler (Stellweg oder '*', Text fuer die Seite) und verwirft nicht
    die gueltigen; Adressen werden normalisiert verglichen (nie der Hauptmotor). Stellwege nur aus SCHUTZ_NAMEN."""
    try:
        with open(pfad, encoding='utf-8') as f:
            d = json.load(f)
    except (OSError, ValueError):
        return {}, []   # adresse_lesen meldet die kaputte Datei schon
    st = d.get('steller') if isinstance(d, dict) else None
    if st is None:
        return {}, []
    if not isinstance(st, dict):
        return {}, [('*', STELLER_KAPUTT % ('alle', 'steller ist kein Objekt'))]
    if len(st) > STELLER_MAX:
        return {}, [('*', STELLER_KAPUTT % ('alle', 'mehr als %d Eintr\u00e4ge' % STELLER_MAX))]
    hn = adresse_norm(haupt) if haupt else None
    aus: dict[str, list[str]] = {}
    norm: dict[str, str] = {}
    fehler: list[tuple[str, str]] = []
    for n, roh in st.items():
        if n not in SCHUTZ_NAMEN:
            fehler.append(('*', STELLER_KAPUTT % (str(n)[:20], 'unbekannter Stellweg')))
            continue
        a, f_, _ = adresse_pruefen(roh)
        if f_:
            fehler.append((n, STELLER_KAPUTT % (SCHUTZ_NAMEN[n], f_.replace('motor.json: ', '').replace('motor.json ', ''))))
            continue
        an = adresse_norm(a)
        if hn is not None and an == hn:
            fehler.append((n, STELLER_KAPUTT % (SCHUTZ_NAMEN[n], 'das ist der Hauptmotor')))
            continue
        aus.setdefault(norm.setdefault(an, a), []).append(n)
    return aus, fehler


def adresse_pruefen(roh: Any) -> tuple[str | None, str | None, bool]:
    """V3: eine Adresse (aus motor.json oder entry.data) -> (adresse, fehler, True). V13 (Nachbesserung ZP 5): ohne Zugangsdaten, Fragment, Anfrage,
    Leerzeichen und mit Port 1..65535 -- die Adresse bekommt den Schluessel im Kopf."""
    if not isinstance(roh, str) or not roh.strip():
        return None, 'motor.json ohne adresse', True
    text = roh.strip().rstrip('/')
    if re.search(r'[\s?#@]', text):
        return None, 'motor.json: Adresse ungueltig (erwartet http://host:port)', True
    try:
        u = URL(text)
        port = u.port
    except ValueError:
        return None, 'motor.json: Adresse ungueltig', True
    if (u.scheme not in ('http', 'https') or not u.host or u.path not in ('', '/') or u.query_string or u.user or u.password or u.fragment
            or not isinstance(port, int) or not 0 < port <= 65535):
        return None, 'motor.json: Adresse ungueltig (erwartet http://host:port)', True
    return text, None, True


async def motor_holen(session: aiohttp.ClientSession, adresse: str, pfad: str, zeit: float | None = None) -> dict[str, Any]:
    """GET adresse+pfad -> JSON-Objekt der Schnittstelle 1, sonst UpdateFailed mit Grund."""
    url = adresse + pfad
    try:
        async with asyncio.timeout(zeit or ZEIT_S):
            async with session.get(url, allow_redirects=False) as r:
                if r.status != 200:
                    raise UpdateFailed('Motor antwortet nicht: HTTP %s' % r.status)
                try:
                    d = await r.json(content_type=None)
                except ValueError as x:
                    raise UpdateFailed('Motor antwortet nicht: kein JSON') from x
    except TimeoutError as x:
        raise UpdateFailed('Motor antwortet nicht: keine Antwort binnen %d s' % (zeit or ZEIT_S)) from x
    except aiohttp.ClientError as x:
        raise UpdateFailed('Motor antwortet nicht: %s' % type(x).__name__) from x
    if not isinstance(d, dict) or d.get('schnittstelle') != SCHNITTSTELLE:
        raise UpdateFailed('Motor antwortet nicht: Schnittstelle %r statt %d' % (d.get('schnittstelle') if isinstance(d, dict) else None, SCHNITTSTELLE))
    return d


class MotorKoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Holt /api/v1/zustand; jede Art von 'Motor tot' ist UpdateFailed (alle Entities nicht verfuegbar)."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, adresse: str | None, fehler: str | None) -> None:
        super().__init__(hass, LOGGER, config_entry=entry, name=DOMAIN, update_interval=timedelta(seconds=ABFRAGE_S))
        self.adresse = adresse
        self.fehler = fehler
        self._session = async_get_clientsession(hass)
        self.aussen: Any = None   # SCHUTZ_AUSSEN_V1
        self.juengst: dict[str, Any] | None = None   # STELLER_AUSSEN_V1 (Nachbesserung ZP): die juengste lesbare Antwort, auch eine wegen des Herzschlags verworfene
        self.stellwege: list[str] = []   # SCHUTZ_V1: Stellwege mit Test aus dem Katalog der Integration (die Entities entstehen auch bei stillem Motor)
        self.steller: list[tuple[str, MotorKoordinator]] = []   # STELLER_MOTOR_V1: (Name, Koordinator) je Steller-Motor; nur am Hauptmotor
        self.steller_wege: list[str] = []   # STELLER_MOTOR_V1: an einem Steller-Motor die Stellwege, fuer die er Steller ist
        self.steller_fehler: list[tuple[str, str]] = []   # Nachbesserung ZP 1/2: kaputte steller-Eintraege (Stellweg oder '*', Text) -- nie still
        self.profil_store: Any = None   # PROFIL_MERK_V1: HA-Store des Merk-Stands (nur am Hauptmotor)
        self.profil_merk: dict[str, Any] = {'geraete': {}}   # PROFIL_MERK_V1: der gemerkte Stand (geladen beim Einrichten, je Aenderung geschrieben)
        self.plan_datei: str | None = None   # PLAN_MOTOR_V1: motor.json des Eintrags (Feld plan je Abfrage gelesen); None am Eintrag aus der App
        self.putz_merk: dict[str, float] = {}   # REGISTRY_PUTZ_V1: {unique_id: seit wann ohne Geraet}
        self.putz_wege: dict[str, float] = {}   # NACH_PLAN_ECHT_V1: {unique_id: seit wann ihn hier niemand stellt}
        self.putz_sofort: dict[str, float] = {}   # REGISTRY_PUTZ_V1: {id: bis} nach dem eigenen Entfernen
        self.anzeige_um: float | None = None   # ANZEIGE_APP_V1: wann das Modell der App zuletzt gelesen wurde (None: beim naechsten guten Abruf)

    async def _async_update_data(self) -> dict[str, Any]:
        if self.fehler or not self.adresse:
            raise UpdateFailed(self.fehler or 'motor.json ohne adresse')
        d = await motor_holen(self._session, self.adresse, PFAD_ZUSTAND + (WAERME_FRAGE if WAERME_WAECHTER else '')
                              + (RAHMEN_FRAGE if RAHMEN_WAECHTER and WAERME_WAECHTER else '')
                              + (AKKU_FRAGE if AKKU_SCHUTZ and WAERME_WAECHTER else '')
                              + (WP_FRAGE if WP_SCHUTZ and WAERME_WAECHTER else ''))   # WAECHTER_LAUFZEIT_V1; RAHMEN_WAECHTER_V1; AKKU_WAECHTER_V1; WP_WAECHTER_V1
        self.juengst = d   # STELLER_AUSSEN_V1: vor der Herzschlag-Pruefung -- eine verworfene Antwort sagt trotzdem, wer stellt
        a = d.get('herzschlag_alter_s')
        if isinstance(a, bool) or not isinstance(a, (int, float)) or not 0 <= a <= HERZ_GRENZE_S:   # NaN und negativ gelten als tot (Zweitpruefer 5)
            raise UpdateFailed('Motor-Heartbeat zu alt oder fehlt: %r (Grenze %d s)' % (a, HERZ_GRENZE_S))
        return d


class MotorEntity(CoordinatorEntity[MotorKoordinator]):
    """Basis jeder Entity des Gesichts: nur lesend, unique_id motor_<schluessel>, entity_id <plattform>.energiesteuerung_motor_<schluessel>."""

    _attr_has_entity_name = False

    def __init__(self, k: MotorKoordinator, plattform: str, schluessel: str, name: str) -> None:
        super().__init__(k)
        self._attr_unique_id = 'motor_' + schluessel
        self._attr_translation_key = schluessel      # stabiler Schluessel fuer die Seite (hass.entities[..].translation_key)
        self._attr_name = name
        self.entity_id = '%s.energiesteuerung_motor_%s' % (plattform, schluessel)

    def _feld(self, *pfad: str) -> Any:
        d: Any = self.coordinator.data or {}
        for p in pfad:
            d = d.get(p) if isinstance(d, dict) else None
        return d


class SchutzEntity(MotorEntity):
    """SCHUTZ_V1: Basis der Schutz-Entities -- verfuegbar nur, wenn der Motor antwortet (CoordinatorEntity) UND sein Zustand das Feld schutz traegt
    (ein Motor vor SCHREIBWEG_V1 hat keins: dann nicht verfuegbar, nie ein still erfundenes 'aus')."""

    def _schutz(self) -> dict[str, Any] | None:
        s = self._feld('schutz')
        return s if isinstance(s, dict) else None

    @property
    def available(self) -> bool:
        return super().available and self._schutz() is not None


def koordinator(hass: HomeAssistant, entry: ConfigEntry) -> MotorKoordinator:
    return hass.data[DOMAIN][entry.entry_id]


def schluessel_lesen(pfad: str) -> str | None:
    """SCHUTZ_V1: .motor_schluessel -> die 64 Hex-Zeichen oder None (fehlt, unlesbar, falsche Form). Nie geloggt, nie zurueckgegeben an eine Seite."""
    try:
        with open(pfad, encoding='utf-8') as f:
            s = f.read(200).strip()
    except (OSError, ValueError):
        return None
    return s if SCHLUESSEL_FORM.fullmatch(s) else None


def schluessel_schreiben(pfad: str, s: str) -> bool:
    """SCHLUESSEL_APP_V1: s (64 Hex) atomar nach pfad, Modus 600 vor dem Schreiben; Ordner muss es geben. -> True/False, wirft nie, loggt nie s."""
    if not SCHLUESSEL_FORM.fullmatch(s or ''):
        return False
    try:
        d = os.path.dirname(pfad)
        if not os.path.isdir(d):
            return False
        fd, tmp = tempfile.mkstemp(prefix='.motor_schluessel.', dir=d)
        try:
            os.fchmod(fd, 0o600)
            with os.fdopen(fd, 'w', encoding='ascii') as f:
                f.write(s + '\n')
            if os.path.islink(pfad):
                os.unlink(pfad)
            os.replace(tmp, pfad)
        except Exception:   # noqa: BLE001
            try:
                os.unlink(tmp)
            except OSError:
                pass
            return False
        return True
    except Exception:   # noqa: BLE001
        return False


def schluessel_aus_meldungen(meldungen: list[tuple[str, str, Any]], adresse: str) -> str | None:
    """SCHLUESSEL_APP_V1 (rein): [(addon, service, config)] der Discovery -> der Schluessel der Meldung unseres Dienstes, deren host:port = adresse
    (http://host:port, wie config_flow.discovery_adresse) UND die von genau der App kommt, die unter diesem Host laeuft (der Supervisor setzt addon;
    der Host einer App ist ihr Slug mit '-' statt '_' -- eine fremde App mit discovery energiesteuerung bringt so nie einen Schluessel, Zweitpruefung
    SOLL 3), wenn genau eine solche Meldung einen Schluessel in Form traegt; sonst None."""
    from .config_flow import discovery_adresse
    gef = set()
    for addon, service, cfg in meldungen:
        if service != DISCOVERY_DIENST or not isinstance(cfg, dict) or not isinstance(addon, str):
            continue
        if str(cfg.get('host') or '').strip() != addon.replace('_', '-'):
            continue
        a, _g = discovery_adresse(cfg)
        s = cfg.get('schluessel')
        if a and a == (adresse or '').rstrip('/') and isinstance(s, str) and SCHLUESSEL_FORM.fullmatch(s.strip()):
            gef.add(s.strip())
    return gef.pop() if len(gef) == 1 else None


def adresse_aus_meldungen(meldungen: list[tuple[str, str, Any]]) -> str | None:
    """ADRESSE_NACHHOLEN_V1 (rein): [(addon, service, config)] der Discovery -> die Adresse http://host:port, wenn GENAU EINE App unseren Dienst
    unter ihrem eigenen Host meldet (wie schluessel_aus_meldungen: der Host einer App ist ihr Slug mit '-' statt '_'); sonst None."""
    from .config_flow import discovery_adresse
    gef = set()
    for addon, service, cfg in meldungen:
        if service != DISCOVERY_DIENST or not isinstance(cfg, dict) or not isinstance(addon, str):
            continue
        if str(cfg.get('host') or '').strip() != addon.replace('_', '-'):
            continue
        a, _g = discovery_adresse(cfg)
        if a:
            gef.add(a)
    return gef.pop() if len(gef) == 1 else None


async def adresse_nachholen(hass: HomeAssistant, entry: ConfigEntry, pfad: str) -> bool:
    """ADRESSE_NACHHOLEN_V1: Eintrag ohne Adresse und ohne motor.json (die Integration wurde vor der App eingerichtet) -> die Adresse aus der
    Meldung der App in den Eintrag (nur dieses eine Feld und quelle app; der Entwurf bleibt). Ohne Supervisor, ohne Meldung oder bei zwei Apps:
    nichts (wie vorher). Wirft nie. -> True, wenn die Adresse jetzt im Eintrag steht (NACHHOLEN_TAKT_V1: dann laedt der Takt den Eintrag neu)."""
    try:
        if not ADRESSE_NACHHOLEN or isinstance(entry.data.get('adresse'), str) or await hass.async_add_executor_job(os.path.isfile, pfad):
            return False
        from homeassistant.helpers.hassio import is_hassio
        if not is_hassio(hass):
            return False
        from homeassistant.components.hassio import get_supervisor_client
        async with asyncio.timeout(DISCOVERY_ZEIT_S):
            liste = await get_supervisor_client(hass).discovery.list()
        a = adresse_aus_meldungen([(m.addon, m.service, m.config) for m in liste])
        if a:
            hass.config_entries.async_update_entry(entry, data=dict(entry.data, adresse=a, quelle='app'))
            LOGGER.info('Gesicht: Adresse der App nachgeholt (%s) -- die Integration war vor der App eingerichtet', a)
            _prot('ADRESSE_NACHHOLEN Adresse der App in den Eintrag uebernommen: %s' % a)
            return True
    except Exception as x:   # noqa: BLE001 -- ohne Discovery bleibt es wie vorher
        LOGGER.debug('Adresse der App nicht nachgeholt (%s)', type(x).__name__)
    return False


NACHHOLEN_TAKT_S = 300   # NACHHOLEN_TAKT_V1 (Betreiber 20.12.: Reihenfolge App/Integration egal): ohne Adresse und ohne motor.json sucht die Integration so oft
# nach der App und laedt sich nach dem Fund selbst neu -- kein HA-Neustart. Rueckweg: ADRESSE_NACHHOLEN = False (dann weder beim Laden noch im Takt).


def nachholen_takt(hass: HomeAssistant, entry: ConfigEntry, pfad: str) -> None:
    """NACHHOLEN_TAKT_V1: der Takt am Eintrag (endet mit ihm); findet er die App, laedt er den Eintrag einmal neu (dann gilt der Weg mit Adresse)."""
    from homeassistant.helpers.event import async_track_time_interval

    async def _suchen(_jetzt) -> None:
        if await adresse_nachholen(hass, entry, pfad):
            hass.config_entries.async_schedule_reload(entry.entry_id)
    entry.async_on_unload(async_track_time_interval(hass, _suchen, timedelta(seconds=NACHHOLEN_TAKT_S)))


async def schluessel_discovery(hass: HomeAssistant, adresse: str) -> str | None:
    """SCHLUESSEL_APP_V1: die Discovery-Meldungen des Supervisors lesen (nur mit Supervisor) -> schluessel_aus_meldungen; Fehler -> None."""
    try:
        from homeassistant.helpers.hassio import is_hassio
        if not is_hassio(hass):
            return None
        from homeassistant.components.hassio import get_supervisor_client
        async with asyncio.timeout(DISCOVERY_ZEIT_S):   # ein Befehl wartet hoechstens so lange auf den Supervisor
            liste = await get_supervisor_client(hass).discovery.list()
        return schluessel_aus_meldungen([(m.addon, m.service, m.config) for m in liste], adresse)
    except Exception as x:   # noqa: BLE001 -- ohne Discovery bleibt es beim alten Weg
        LOGGER.debug('Discovery der App nicht lesbar (%s)', type(x).__name__)
        return None


async def schluessel_app(hass: HomeAssistant, adresse: str, s: str | None, nur_ohne: bool = False) -> str | None:
    """SCHLUESSEL_APP_V1: s = der Schluessel aus der Datei (oder None). Meldet die App unter der Adresse des Hauptmotors einen eigenen Schluessel
    (Discovery, Feld schluessel) und ist er ein anderer, wird er atomar 0600 in die Datei geschrieben und gilt -- so heilt auch eine neu installierte
    App (neuer Schluessel) von selbst. Ohne Feld schluessel (Referenzstandort) bleibt s, die Datei wird nie angefasst. Wirft nie, nennt nie s."""
    if not SCHLUESSEL_APP or (nur_ohne and s is not None):   # nur_ohne: Schutz-Befehle (Not-Aus) fragen den Supervisor nur, wenn die Datei fehlt
        return s
    neu = await schluessel_discovery(hass, adresse)
    if neu is None or neu == s:
        return s
    if await hass.async_add_executor_job(schluessel_schreiben, hass.config.path(*SCHLUESSEL_DATEI), neu):
        LOGGER.info('Schreibweg: Datei aus der Meldung der App angelegt (%s)', 'fehlte' if s is None else 'ersetzt')
        return neu
    return s


def katalog_lesen(pfad: str = KATALOG_DATEI) -> dict[str, Any]:
    """REKONF_V1: der Katalog der Integration (anlage/katalog.json) -> dict; unlesbar -> {}. Liest nur."""
    try:
        z = os.stat(pfad)
        s = (pfad, z.st_mtime_ns, z.st_size)
        alt = _KATALOG_ROH.get(pfad)
        if alt is None or alt[0] != s:   # KATALOG_EINMAL_V1: dieselbe Datei nur einmal zerlegen; jeder bekommt seine eigene Kopie
            with open(pfad, encoding='utf-8') as f:
                alt = (s, pickle.dumps(json.load(f), pickle.HIGHEST_PROTOCOL))
            _KATALOG_ROH[pfad] = alt
        k = pickle.loads(alt[1])
    except (OSError, ValueError):
        return {}
    return k if isinstance(k, dict) else {}


_KATALOG_ROH: dict[str, Any] = {}


def katalog_stellwege(pfad: str = KATALOG_DATEI) -> list[str]:
    """SCHUTZ_V1: die Stellwege mit Test aus dem Katalog der Integration, in seiner Reihenfolge; unlesbar -> [].
    GERAETE_GESICHT_V1: nur Stellwege eines Bausteins (die Akkus); ein Stellweg mit Test ohne Baustein ist der eines Geraets (Katalog V36: heizkurve,
    Test ha_profil) -- sein Umschalter ist das Werkzeug des Geraets (GERAET_V1 Abschnitt 6), nicht die Seite; Fenster je Geraet kommen mit Bau 2.
    Widerlegt, wenn Bau 2 die Umschalter je Geraet auf die Seite holt (dann faellt die Bedingung baustein)."""
    try:
        with open(pfad, encoding='utf-8') as f:
            k = json.load(f)
    except (OSError, ValueError):
        return []
    sw = k.get('stellwege') if isinstance(k, dict) else None
    if not isinstance(sw, dict):
        return []
    return [n for n, v in sw.items() if isinstance(v, dict) and isinstance(v.get('test'), list) and v['test'] and v.get('baustein')]   # GERAETE_GESICHT_V1: + baustein


def _prot(text: str) -> None:
    """IPROTOKOLL_V1 (GESICHT_V23): eine Zeile ins Protokoll der Integration (nie ins HA-Log); ohne das Modul nichts."""
    try:
        from .protokoll import prot
        prot(text)
    except Exception:   # noqa: BLE001
        pass


def _body_kurz(body: dict[str, Any]) -> str:
    """IPROTOKOLL_V1: nur die Felder, die sagen WAS geschah (nie ein Wert mit Geheimnis-Namen), hoechstens 200 Zeichen."""
    try:
        return json.dumps({k: v for k, v in (body or {}).items() if k in ('stellweg', 'scharf', 'bereich', 'von', 'an', 'geraet', 'aktion')},
                          ensure_ascii=True, sort_keys=True)[:200]
    except (TypeError, ValueError):
        return '-'


def ohne_antwort(text: str) -> Exception:
    """UEBERNOMMEN_V1: der Befehl ging hinaus, die Antwort kam nicht -- ob er wirkte, weiss nur die App (x.ohne_antwort)."""
    from homeassistant.exceptions import HomeAssistantError
    x = HomeAssistantError(text)
    x.ohne_antwort = True
    return x


def absage_text(status: int, d: Any) -> str:
    """ABSAGE_KLAR_V1 (30.12.2026, Echtfall zweites Haus): was die App ablehnt, in Worten fuer Bewohner. 503 heisst meist nur "gerade beschaeftigt" und hiess hier immer "kein Schluessel".
    Vom Schluessel steht hier nur etwas, wenn es wirklich an ihm liegt. Der rohe Grund steht im Protokoll. Rein."""
    d = d if isinstance(d, dict) else {}
    grund, fehler = (str(d.get(k) or '').strip()[:300] for k in ('grund', 'fehler'))
    if status == 401:
        return 'Der Schl\u00fcssel zwischen Home Assistant und der App passt nicht. Starte zuerst die App neu, danach Home Assistant.'
    if status == 503 and fehler.startswith('kein Schluessel'):
        return 'Der App fehlt der Schl\u00fcssel, mit dem sich Home Assistant bei ihr ausweist. Starte die App neu, sie legt ihn dann selbst an.'
    if status == 503 and fehler.startswith('Motor belegt'):
        return 'Die App ist gerade besch\u00e4ftigt, es wurde nichts ge\u00e4ndert. Versuch es in einer Minute noch einmal.'
    if status in (404, 405):
        return 'Die App kennt diesen Befehl noch nicht. Aktualisiere sie.'
    if status == 413:
        return 'Die Anfrage an die App ist zu gro\u00df.'
    return grund or 'Die App konnte das nicht ausf\u00fchren (HTTP %s%s).' % (status, ': ' + fehler if fehler else '')


async def motor_senden(session: aiohttp.ClientSession, adresse: str, pfad: str, body: dict[str, Any], schluessel: str) -> dict[str, Any]:
    """SCHUTZ_V1: der EINE Schreibweg an den Motor. POST adresse+pfad (nur die drei Schreib-Pfade) mit JSON body und dem Schluessel im Kopf, Timeout ZEIT_S.
    200 -> die Antwort des Motors; 409 -> {'ok': False, 'grund': ...} (der Motor sagt nein, Klartext fuer alle im Haus); sonst HomeAssistantError."""
    from homeassistant.exceptions import HomeAssistantError
    neu = MOTOR_PFADE and pfad in PFADE_NEU   # MOTOR_PFADE_V1
    if pfad not in SCHUTZ_PFADE and not neu:
        raise HomeAssistantError('unbekannter Befehl')
    if not _nur_zeigen(pfad, body):
        neu_fragen()   # EINMAL_FRAGEN_V1: danach kann alles anders sein
    zeit = VORSCHAU_ZEIT_S if body.get('vorschau') is True or pfad == PFAD_UEBERNEHMEN else ZEIT_S   # ECHT_TEST_V1; Uebernehmen prueft das ganze Haus, das dauert auf einem kleinen Rechner
    try:
        async with asyncio.timeout(zeit):
            async with session.post(adresse + pfad, json=body, headers={SCHLUESSEL_KOPF: schluessel}, allow_redirects=False) as r:
                status = r.status
                try:
                    d = await r.json(content_type=None)
                except ValueError:
                    d = None
    except TimeoutError as x:
        _prot('MOTOR POST %s %s -> keine Antwort binnen %d s' % (pfad, _body_kurz(body), zeit))
        raise ohne_antwort('Motor antwortet nicht (keine Antwort binnen %d s)' % zeit) from x
    except aiohttp.ClientError as x:
        _prot('MOTOR POST %s %s -> %s' % (pfad, _body_kurz(body), type(x).__name__))
        raise ohne_antwort('Motor antwortet nicht (%s)' % type(x).__name__) from x
    if pfad != PFAD_FAHRTAG:   # die Meldung alle fuenf Minuten fuehrt fahrtag.py selbst, einmal je Aenderung
        _prot('MOTOR POST %s %s -> HTTP %s%s' % (pfad, _body_kurz(body), status, (' ' + ' | '.join(str(d[k_])[:160] for k_ in ('grund', 'fehler') if d.get(k_))) if isinstance(d, dict) and (d.get('grund') or d.get('fehler')) else ''))   # IPROTOKOLL_V1
    if status == 409 and isinstance(d, dict):   # GERAETE_KLAR_V1: die Stellwege, die gerade schalten, fuer den gefuehrten Weg (Konfigurieren)
        sw_ = [x for x in (d.get('stellwege') or []) if isinstance(x, str) and len(x) <= 80][:20] if isinstance(d.get('stellwege'), list) else []
        nm_ = {k: str(v)[:60] for k, v in d.get('namen').items() if k in sw_ and isinstance(v, str)} if isinstance(d.get('namen'), dict) else {}   # Name je Stellweg (Motor V31)
        rz_ = [str(x)[:60] for x in d['rueckzug']][:20] if isinstance(d.get('rueckzug'), list) else []   # UEBERNOMMEN_V1: die App stellt am alten Geraet erst zurueck -- darauf wartet der Dialog
        return dict({'ok': False, 'grund': str(d.get('grund') or 'vom Motor abgelehnt')[:300]}, **({'stellwege': sw_, 'namen': nm_} if sw_ else {}), **({'rueckzug': rz_} if rz_ else {}))
    if neu and status == 400 and isinstance(d, dict):   # MOTOR_PFADE_V1: der Motor nennt den Befund (Overlay nicht geschrieben, Form falsch)
        b = d.get('befund') if d.get('befund') is not None else d.get('befunde')
        b = '; '.join(str(x) for x in b) if isinstance(b, list) else b
        return {'ok': False, 'grund': str(b or d.get('grund') or d.get('fehler') or 'vom Motor abgelehnt')[:300]}
    if status == 200 and isinstance(d, dict):
        if d.get('ok') is False:
            return {'ok': False, 'grund': str(d.get('grund') or 'vom Motor abgelehnt')[:300]}
        return dict(d, ok=True)
    x = HomeAssistantError(absage_text(status, d))
    x.schluessel_falsch = status == 401   # SCHLUESSEL_NEU_V1
    raise x


async def schutz_befehl(hass: HomeAssistant, pfad: str, body: dict[str, Any]) -> dict[str, Any]:
    """SCHUTZ_V1: Schluessel lesen (Executor), motor_senden, danach den Zustand neu holen (auch nach einem Fehler). Fehler -> HomeAssistantError."""
    from homeassistant.exceptions import HomeAssistantError
    k = _geladen(hass)
    if k is None or not k.adresse:
        raise HomeAssistantError('Motor nicht eingerichtet')
    s = await hass.async_add_executor_job(schluessel_lesen, hass.config.path(*SCHLUESSEL_DATEI))
    s = await schluessel_app(hass, k.adresse, s, nur_ohne=True)   # SCHLUESSEL_APP_V1: Not-Aus wartet nie auf den Supervisor, solange die Datei da ist
    if s is None:
        raise HomeAssistantError('Schl\u00fcssel fehlt')
    weitere = steller_ziele(k, pfad, body)   # STELLER_MOTOR_V1
    kaputt = steller_kaputt(k, pfad, body)   # Nachbesserung ZP 1/2
    if not weitere and not kaputt:   # ohne Steller-Motor: genau V12
        try:
            return await motor_senden(async_get_clientsession(hass), k.adresse, pfad, body, s)
        except HomeAssistantError as x:   # SCHLUESSEL_NEU_V1: nach dem Einspielen einer Sicherung oder einer neu installierten App liegt hier noch der alte
            neu = await schluessel_app(hass, k.adresse, s) if getattr(x, 'schluessel_falsch', False) else s
            if neu == s:
                raise
            return await motor_senden(async_get_clientsession(hass), k.adresse, pfad, body, neu)
        finally:
            await k.async_request_refresh()
    return await schutz_an_alle(hass, [('Motor', k)] + weitere, pfad, body, s, kaputt)


async def motor_befehl(hass: HomeAssistant, pfad: str, body: dict[str, Any]) -> dict[str, Any]:
    """MOTOR_PFADE_V1: die vier neuen Pfade (PFADE_NEU) -- nur an den Hauptmotor (Standort, Schalt-Test, Anmeldung und Selbsttest liegen in der App),
    Schluessel wie schutz_befehl, danach den Zustand neu holen. -> Antwort des Motors bzw. {ok: False, grund}; sonst HomeAssistantError."""
    from homeassistant.exceptions import HomeAssistantError
    if not MOTOR_PFADE or pfad not in PFADE_NEU:
        raise HomeAssistantError('unbekannter Befehl')
    k = _geladen(hass)
    if k is None or not k.adresse:
        raise HomeAssistantError('Motor nicht eingerichtet')
    s = await hass.async_add_executor_job(schluessel_lesen, hass.config.path(*SCHLUESSEL_DATEI))
    s = await schluessel_app(hass, k.adresse, s)   # SCHLUESSEL_APP_V1
    if s is None:
        raise HomeAssistantError('Schl\u00fcssel fehlt')
    try:
        return await motor_senden(async_get_clientsession(hass), k.adresse, pfad, body, s)
    finally:
        if not _nur_zeigen(pfad, body):
            neu_fragen()   # auch, was waehrend des Auftrags gelesen wurde
            await k.async_request_refresh()
        if pfad in (PFAD_STANDORT, PFAD_UEBERNEHMEN):   # ANZEIGE_APP_V1: der Standort kann sich geaendert haben
            await anzeige_frisch(hass, k)


_ANFRAGE: contextvars.ContextVar[dict[str, Any] | None] = contextvars.ContextVar('energiesteuerung_anfrage', default=None)
ANFRAGE_S = 2.0


@contextlib.contextmanager
def eine_anfrage():
    """EINMAL_FRAGEN_V1 (26.12.2026): ein Klick auf der Einrichtungsseite fragte die App bis zu fuenfmal nach demselben Standort. In diesem Block gilt eine Antwort hoechstens ANFRAGE_S
    Sekunden und nur, bis die App einen Auftrag bekommt. Ausserhalb fragt jeder Aufruf neu."""
    t = _ANFRAGE.set({})
    try:
        yield
    finally:
        _ANFRAGE.reset(t)


def neu_fragen() -> None:
    """EINMAL_FRAGEN_V1: was in dieser Anfrage gemerkt ist, gilt nicht mehr."""
    d = _ANFRAGE.get()
    if d is not None:
        d.clear()


def _nur_zeigen(pfad: str, body: dict[str, Any]) -> bool:
    """ein Auftrag, der nichts am Zustand der App aendert: die Zugaenge ansehen, die Fahrtage melden."""
    return pfad == PFAD_FAHRTAG or (pfad == PFAD_ZUGANG and body.get('aktion') == 'zeigen')


async def standort_holen(hass: HomeAssistant) -> dict[str, Any]:
    """MOTOR_PFADE_V1: GET /api/v1/standort des Hauptmotors (nur lesend) -> {ok: True, overlay, befunde, basis_md5, einstellungen, ziele} oder
    {ok: False, grund}. Wirft nie."""
    k = _geladen(hass)
    if not MOTOR_PFADE or k is None or not k.adresse:
        return {'ok': False, 'ohne_motor': True, 'grund': 'Motor nicht eingerichtet'}
    try:
        m = _ANFRAGE.get()
        alt = m.get(k.adresse) if m is not None else None
        if alt is not None and time.monotonic() - alt[0] < ANFRAGE_S:
            return dict(pickle.loads(alt[1]), ok=True)
        d = await motor_holen(async_get_clientsession(hass), k.adresse, PFAD_STANDORT)
        if m is not None:
            m[k.adresse] = (time.monotonic(), pickle.dumps(d, pickle.HIGHEST_PROTOCOL))
    except UpdateFailed as x:
        return {'ok': False, 'grund': str(x)[:200]}
    except Exception as x:   # noqa: BLE001
        return {'ok': False, 'grund': 'Motor antwortet nicht (%s)' % type(x).__name__}
    return dict(d, ok=True)


async def _evcc_state(hass: HomeAssistant, url: str) -> dict[str, Any] | None:
    """EVCC_ERREICHT_V1 (24.12.2026): ein GET /api/state (nur lesend, ohne Anmeldung) -> der Zustand von evcc; None: dort antwortet kein evcc. Er kann Zugangsdaten enthalten: nie
    speichern oder weitergeben. Wirft nie."""
    try:
        async with asyncio.timeout(ZEIT_S):
            async with async_get_clientsession(hass).get(url + '/api/state', allow_redirects=False) as r:
                d = await r.json(content_type=None) if r.status == 200 else {}
        d = d if isinstance(d, dict) else {}
    except Exception:   # noqa: BLE001 -- falsche Adresse, Rechner aus, kein JSON
        return None
    d = d['result'] if isinstance(d.get('result'), dict) else d
    return d if isinstance(d.get('loadpoints'), list) else None


async def evcc_da(hass: HomeAssistant, url: str) -> bool:
    """EVCC_ERREICHT_V1: antwortet unter dieser Adresse evcc?"""
    return await _evcc_state(hass, url) is not None


async def evcc_waerme(hass: HomeAssistant, url: str) -> list[str] | None:
    """EVCC_WELCHER_V1 (24.12.2026): die Namen der W\u00e4rmeerzeuger in evcc, wie der Treiber sie liest (basis/treiber_evcc.py waerme_name), '' ohne Namen. None: evcc antwortet nicht."""
    st = await _evcc_state(hass, url)
    return None if st is None else [' '.join(str(lp.get('title') or '').split()) for lp in st['loadpoints'] if isinstance(lp, dict) and lp.get('chargerFeatureHeating') is True]


async def evcc_schalter(hass: HomeAssistant, url: str) -> dict[str, Any] | None:
    """EVCC_ABGLEICH_V1 (24.12.2026): was in evcc den Hausakku oder die W\u00e4rmepumpe mitsteuern kann (basis/evcc_quelle.py schalter, nur diese Felder). None: evcc antwortet nicht."""
    return _evcc.schalter(await _evcc_state(hass, url))


async def boerse_holen(hass: HomeAssistant) -> dict[str, Any]:
    """BOERSE_APP_V1: GET /api/v1/boersenpreis des Hauptmotors (ab MOTOR_V37, nur lesend; die App fragt daf\u00fcr Energy-Charts, das dauert bis zu 12 s) ->
    {ok: True, boerse: {jetzt, mittel, von, bis, quelle ...} | None, grund} oder {ok: False, grund, alt: die App kennt den Pfad nicht}. Wirft nie."""
    k = _geladen(hass)
    if k is None or not k.adresse:
        return {'ok': False, 'alt': False, 'ohne_motor': True, 'grund': 'Motor nicht eingerichtet'}
    try:
        d = await motor_holen(async_get_clientsession(hass), k.adresse, PFAD_BOERSE, zeit=ZEIT_BOERSE_S)
    except UpdateFailed as x:
        return {'ok': False, 'alt': 'HTTP 404' in str(x), 'grund': str(x)[:200]}
    except Exception as x:   # noqa: BLE001
        return {'ok': False, 'alt': False, 'grund': 'Motor antwortet nicht (%s)' % type(x).__name__}
    return dict(d, ok=True)


async def prognose_holen(hass: HomeAssistant, kennwerte: dict[str, Any] | None = None, quelle: str | None = None) -> dict[str, Any]:
    """PROGNOSE_WAHL_V1: GET /api/v1/pv_prognose (nur lesend) -- was die Modulflaechen (Kennwerte des Platzes pv) oder die Prognose in evcc (quelle='evcc') fuer heute
    und morgen sagen -> {'tage': {datum: kWh}, 'heute_rest', 'grund'}; ohne Antwort tage leer. Wirft nie."""
    kw = {n: w for n, w in (kennwerte or {}).items() if isinstance(w, (int, float)) and not isinstance(w, bool) and (n in ('pv_verlust_pct', 'pv_wr_kw') or (n.startswith('wr') and n.endswith('_kw') and w > 0) or (n.startswith('dach') and (kennwerte or {}).get(n.split('_')[0] + '_kwp')))}
    k = _geladen(hass)
    if k is None or not k.adresse or not (quelle or any(n.startswith('dach') for n in kw)):
        return {'tage': {}, 'grund': 'nicht gefragt'}
    from urllib.parse import urlencode
    try:
        d = await motor_holen(async_get_clientsession(hass), k.adresse, PFAD_PROGNOSE + '?' + urlencode({'quelle': quelle} if quelle else {n: '%g' % w for n, w in sorted(kw.items())}), zeit=ZEIT_PROGNOSE_S)
    except Exception as x:   # noqa: BLE001 -- auch eine App ohne diesen Pfad: dann ohne Vorschau
        return {'tage': {}, 'grund': str(x)[:200]}
    T = {str(a): float(b) for a, b in d['tage'].items() if isinstance(b, (int, float)) and not isinstance(b, bool)} if isinstance(d.get('tage'), dict) else {}
    return {'tage': dict(sorted(T.items())), 'heute_rest': d.get('heute_rest') is True, 'grund': d.get('grund')}


async def anlage_da(hass: HomeAssistant) -> bool | None:
    """ERSTKONTAKT_V1: hat die App schon eine Anlage? False: sie sagt nein (oder es ist keine App eingerichtet), True: ja (ihr Modell liegt danach frisch neben
    anzeige.json), None: sie antwortet nicht. Wirft nie."""
    k = _geladen(hass)
    if not ANZEIGE_APP or k is None or not k.adresse:
        return False
    try:
        a = await motor_holen(async_get_clientsession(hass), k.adresse, PFAD_ANZEIGE)
    except UpdateFailed as x:
        return False if 'HTTP 404' in str(x) else None
    except Exception:   # noqa: BLE001
        return None
    if a.get('fehler') is not True and a.get('anzeige') is None:
        return False
    await anzeige_frisch(hass, k)
    return True


async def anzeige_frisch(hass: HomeAssistant, k: MotorKoordinator | None = None) -> None:
    """ANZEIGE_APP_V1: GET /api/v1/anzeige des Hauptmotors und das Modell neben anzeige.json ablegen. Kennt die App den Pfad nicht (404) oder ist noch keine Anlage
    uebernommen, geht es weg (dann gilt wieder anzeige.json, wo es sie gibt); antwortet die App nicht, bleibt das zuletzt gelesene. Wirft nie."""
    k = k or _geladen(hass)
    if not ANZEIGE_APP or k is None or not k.adresse:
        return
    k.anzeige_um = time.monotonic()
    try:
        a = await motor_holen(async_get_clientsession(hass), k.adresse, PFAD_ANZEIGE)
        if a.get('fehler') is True:   # der Standort gilt, nur das Modell ist gerade nicht zu bilden: das zuletzt gelesene bleibt
            return
        d = a.get('anzeige')
    except UpdateFailed as x:
        if 'HTTP 404' not in str(x):
            return
        d = None
    except Exception as x:   # noqa: BLE001
        LOGGER.debug('Gesicht: Anzeige-Modell nicht gelesen -- %s', type(x).__name__)
        return
    if d is not None and not anzeige_form(d):
        LOGGER.error('Gesicht: Anzeige-Modell der App in falscher Form -- das bisherige bleibt')
        return
    try:
        async with _ANZEIGE_SPERRE:
            await hass.async_add_executor_job(anzeige_app_schreiben, hass.config.path(*ANZEIGE_DATEI), d)
    except OSError as x:
        LOGGER.error('Gesicht: Anzeige-Modell nicht abgelegt -- %s', type(x).__name__)


def anzeige_takt(hass: HomeAssistant, k: MotorKoordinator) -> None:
    """ANZEIGE_APP_V1: nach jeder Abfrage -- nachlesen, wenn die App nach einem Ausfall wieder antwortet oder ANZEIGE_APP_ALLE_S vorbei sind."""
    if not k.last_update_success:
        k.anzeige_um = None
    elif k.anzeige_um is None or time.monotonic() - k.anzeige_um >= ANZEIGE_APP_ALLE_S:
        k.anzeige_um = time.monotonic()
        hass.async_create_task(anzeige_frisch(hass, k))


async def schalt_test_holen(hass: HomeAssistant, stellweg: str | None = None) -> dict[str, Any]:
    """SCHALT_TEST_ANZEIGE_V1: GET /api/v1/schalt_test[?stellweg=] des Hauptmotors (nur lesend, klein -- waehrend eines Tests alle paar Sekunden) ->
    {ok: True, tests: {stellweg: Eintrag}} oder {ok: False, grund, alt: kennt die App den Pfad nicht (404)}. Wirft nie."""
    k = _geladen(hass)
    if k is None or not k.adresse:
        return {'ok': False, 'grund': 'Motor nicht eingerichtet', 'alt': False}
    try:
        d = await motor_holen(async_get_clientsession(hass), k.adresse, PFAD_SCHALT_TEST + ('?stellweg=%s' % quote(stellweg, safe='') if stellweg else ''))
    except UpdateFailed as x:
        return {'ok': False, 'grund': str(x)[:200], 'alt': 'HTTP 404' in str(x)}
    except Exception as x:   # noqa: BLE001
        return {'ok': False, 'grund': 'Motor antwortet nicht (%s)' % type(x).__name__, 'alt': False}
    return {'ok': True, 'tests': d.get('tests') if isinstance(d.get('tests'), dict) else {}}


async def stellt_holen(hass: HomeAssistant) -> dict[str, Any]:
    """STELLJOURNAL_V1: GET /api/v1/stellt des Hauptmotors (nur lesend) -> {ok: True, vorgaenge, seit, tage} oder {ok: False, grund, alt: kennt die App
    den Pfad nicht (404)}. Wirft nie."""
    k = _geladen(hass)
    if k is None or not k.adresse:
        return {'ok': False, 'grund': 'Motor nicht eingerichtet', 'alt': False}
    try:
        d = await motor_holen(async_get_clientsession(hass), k.adresse, PFAD_STELLT)
    except UpdateFailed as x:
        return {'ok': False, 'grund': str(x)[:200], 'alt': 'HTTP 404' in str(x)}
    except Exception as x:   # noqa: BLE001
        return {'ok': False, 'grund': 'Motor antwortet nicht (%s)' % type(x).__name__, 'alt': False}
    if d.get('fehler') or not isinstance(d.get('vorgaenge'), list):
        return {'ok': False, 'grund': 'Die App kann ihre Aufzeichnung gerade nicht lesen', 'alt': False}
    return {'ok': True, 'vorgaenge': d['vorgaenge'], 'seit': d.get('seit'), 'tage': d.get('tage'), 'gesehen': await gesehen(hass)}


GESEHEN_STORE, GESEHEN_MAX = DOMAIN + '.gesehen', 50   # GESEHEN_TEST_V1 (25.12.2026, Nutzer: "nicht als gesehen wegklickbar"): bestandene Schalt-Tests, die jemand weggeklickt hat; gilt auf jedem Bildschirm


async def gesehen(hass: HomeAssistant, neu: str | None = None) -> list[str]:
    """GESEHEN_TEST_V1: die weggeklickten Tests ('<stellweg>|<Beginn>'); mit neu kommt einer dazu. Lesen wirft nie; scheitert das Speichern, sieht es der Aufrufer."""
    from homeassistant.helpers.storage import Store
    st = Store(hass, 1, GESEHEN_STORE)
    try:
        d = await st.async_load()
    except Exception:   # noqa: BLE001 -- unlesbar: nichts weggeklickt
        d = None
    L = [x for x in d if isinstance(x, str)] if isinstance(d, list) else []
    if neu is not None and neu not in L:
        L = (L + [neu])[-GESEHEN_MAX:]
        await st.async_save(L)
    return L


async def baender_holen(hass: HomeAssistant) -> dict[str, Any]:
    """BAENDER_V1: GET /api/v1/baender des Hauptmotors (nur lesend) -> {ok: True, lage, plan, zeilen, stand} oder {ok: False, grund, alt: kennt die App den
    Pfad nicht (404)}. Wirft nie."""
    k = _geladen(hass)
    if k is None or not k.adresse:
        return {'ok': False, 'grund': 'Motor nicht eingerichtet', 'alt': False}
    try:
        d = await motor_holen(async_get_clientsession(hass), k.adresse, PFAD_BAENDER)
    except UpdateFailed as x:
        return {'ok': False, 'grund': str(x)[:200], 'alt': 'HTTP 404' in str(x)}
    except Exception as x:   # noqa: BLE001
        return {'ok': False, 'grund': 'Motor antwortet nicht (%s)' % type(x).__name__, 'alt': False}
    if d.get('fehler') or not isinstance(d.get('lage'), dict) or not isinstance(d.get('zeilen'), list):
        return {'ok': False, 'grund': str(d.get('grund') or 'Die App nennt keine Ger\u00e4te')[:200], 'alt': False}
    return {'ok': True, 'lage': d['lage'], 'plan': d.get('plan'), 'zeilen': d['zeilen'], 'stand': d.get('stand')}


async def kosten_holen(hass: HomeAssistant) -> dict[str, Any]:
    """KOSTEN_V1: GET /api/v1/kosten des Hauptmotors (nur lesend) -> {ok: True, tage, summe, vergleich, ... (basis/nutzen.py anzeige)} oder {ok: False, grund, alt: kennt
    die App den Pfad nicht (404)}. Wirft nie."""
    k = _geladen(hass)
    if k is None or not k.adresse:
        return {'ok': False, 'grund': 'Motor nicht eingerichtet', 'alt': False}
    try:
        d = await motor_holen(async_get_clientsession(hass), k.adresse, PFAD_KOSTEN)
    except UpdateFailed as x:
        return {'ok': False, 'grund': str(x)[:200], 'alt': 'HTTP 404' in str(x)}
    except Exception as x:   # noqa: BLE001
        return {'ok': False, 'grund': 'Motor antwortet nicht (%s)' % type(x).__name__, 'alt': False}
    if d.get('fehler') or not isinstance(d.get('tage'), list):
        return {'ok': False, 'grund': 'Die App kann die Stromkosten gerade nicht lesen', 'alt': False}
    return dict({n: d.get(n) for n in ('tage', 'summe', 'vergleich', 'noch', 'fehlt', 'luecken', 'verg_ct', 'verg_ang', 'min_pct', 'null', 'monate', 'jahr', 'autark', 'grund', 'ladeziel', 'mitapp', 'gestellt')}, ok=True)


async def pv_rueckblick_holen(hass: HomeAssistant, von: int, bis: int) -> dict[str, Any]:
    """PV_RUECKBLICK_V1: GET /api/v1/pv_rueckblick des Hauptmotors (nur lesend) -> {ok: True, stunden: [[s seit 1970, kWh]], ab} oder {ok: False, grund, alt: kennt die App
    den Pfad nicht (404)}. Wirft nie."""
    k = _geladen(hass)
    if k is None or not k.adresse:
        return {'ok': False, 'grund': 'Motor nicht eingerichtet', 'alt': False}
    try:
        d = await motor_holen(async_get_clientsession(hass), k.adresse, '%s?von=%d&bis=%d' % (PFAD_PV_RUECKBLICK, von, bis))
    except UpdateFailed as x:
        return {'ok': False, 'grund': str(x)[:200], 'alt': 'HTTP 404' in str(x)}
    except Exception as x:   # noqa: BLE001
        return {'ok': False, 'grund': 'Die App antwortet nicht (%s)' % type(x).__name__, 'alt': False}
    if d.get('grund') or not isinstance(d.get('stunden'), list):
        return {'ok': False, 'grund': 'Die App kann die Vorhersage gerade nicht lesen', 'alt': False}
    return {'ok': True, 'stunden': d['stunden'], 'ab': d.get('ab'), 'akku_halten': d.get('akku_halten', False)}   # False: diese App oder dieses Haus fuehrt kein solches Protokoll


def steller_betrifft(pfad: str, body: dict[str, Any], wege: list[str]) -> bool:
    """STELLER_MOTOR_V1: betrifft der Befehl einen Steller dieser Stellwege? Akku-Not-Aus und sein Aufheben immer, nach Plan nur den Stellweg, WP nie."""
    if pfad in (PFAD_NOT_AUS, PFAD_NOT_AUS_AUFHEBEN):
        return body.get('bereich', 'akku') != 'wp'   # NUR_ZEIGEN_V1 trifft jeden Steller
    return pfad == PFAD_SCHARF and body.get('stellweg') in wege


def steller_ziele(k: MotorKoordinator, pfad: str, body: dict[str, Any]) -> list[tuple[str, MotorKoordinator]]:
    """STELLER_MOTOR_V1: an welche Steller-Motoren geht der Befehl ausser an den Hauptmotor? Ohne Steller-Motoren []."""
    return [(name, k2) for name, k2 in k.steller if steller_betrifft(pfad, body, k2.steller_wege)]


def steller_kaputt(k: MotorKoordinator, pfad: str, body: dict[str, Any]) -> list[str]:
    """Nachbesserung ZP 1/2: die Fehlertexte kaputter steller-Eintraege, die dieser Befehl betrifft ('*' = jeder Stellweg)."""
    return [t for n, t in k.steller_fehler if steller_betrifft(pfad, body, list(SCHUTZ_NAMEN) if n == '*' else [n])]


async def schutz_an_alle(hass: HomeAssistant, ziele: list[tuple[str, MotorKoordinator]], pfad: str, body: dict[str, Any], s: str,
                         kaputt: list[str]) -> dict[str, Any]:
    """STELLER_MOTOR_V1: derselbe Befehl an mehrere Motoren, gleichzeitig, je mit Zeitlimit (Nachbesserung ZP 6); jede Ausnahme je Motor wird
    ein Fehler mit Namen (ZP 7). Ein Fehler -> HomeAssistantError mit allen Namen, auch wenn andere ausfuehrten; ein Nein (409) oder ein kaputter
    steller-Eintrag -> {ok: False, grund}; sonst die Antwort des Hauptmotors."""
    from homeassistant.exceptions import HomeAssistantError
    sitzung = async_get_clientsession(hass)

    async def einer(name: str, kk: MotorKoordinator) -> tuple[str, dict[str, Any] | None, str | None]:
        try:
            async with asyncio.timeout(ZEIT_S + 2):
                return name, await motor_senden(sitzung, kk.adresse, pfad, body, s), None
        except HomeAssistantError as x:
            return name, None, str(x)
        except Exception as x:   # noqa: BLE001  -- jeder Fehler steht mit Namen im Ergebnis, nie still
            return name, None, 'Fehler (%s)' % type(x).__name__
    erg = await asyncio.gather(*(einer(name, kk) for name, kk in ziele))
    for _name, kk in ziele:
        try:
            await kk.async_request_refresh()
        except Exception:   # noqa: BLE001
            pass
    fehler = ['%s: %s' % (n, f) for n, _r, f in erg if f]
    antworten = [(n, r) for n, r, f in erg if not f and r is not None]
    if fehler:
        ok = [n for n, r in antworten if r.get('ok')]
        raise HomeAssistantError('; '.join(fehler + kaputt) + ((' -- ausgef\u00fchrt: ' + ', '.join(ok)) if ok else ''))
    nein = ['%s: %s' % (n, r.get('grund')) for n, r in antworten if not r.get('ok')]
    if nein or kaputt:
        return {'ok': False, 'grund': '; '.join(nein + kaputt)[:300]}
    return antworten[0][1]


def wp_body(von: str, rolle: str | None = None) -> dict[str, Any]:
    """WP_ANHALTEN_V1: der Body an den Motor fuer bereich wp -- anhalten mit Rolle (Admin|Nutzer), wieder nach Plan ohne"""
    b: dict[str, Any] = {'von': von, 'bereich': 'wp'}
    if rolle is not None:
        b['rolle'] = 'Admin' if rolle == 'Admin' else 'Nutzer'
    return b


WP_UNBEKANNT = 'Der Motor kennt das Anhalten der W\u00e4rmepumpe nicht (Motor zu alt?) -- nichts gesendet'


async def schutz_frisch(hass: HomeAssistant):
    """der Zustand schutz des Motors, jetzt gefragt; None = nicht geladen oder die Abfrage gelang nicht"""
    k = _geladen(hass)
    if k is None:
        return None
    await k.async_refresh()
    return k.data.get('schutz') if k.last_update_success and isinstance(k.data, dict) else None


async def wp_bekannt(hass: HomeAssistant) -> bool:
    """WP_ANHALTEN_V1: kennt der Motor die WP-Sperre? Vor jedem Senden neu gefragt (Nachpruefung KANN-1: nie ein alter Zustand): nur wenn die Abfrage
    gelang und der Zustand schutz.wp_angehalten traegt (MOTOR_V8). Ein Motor davor (z. B. im Rueckweg-Fenster: Motor schon V7, HA noch V20) ignoriert das
    Feld bereich und wuerde den AKKU anhalten bzw. dessen Not-Aus aufheben -- dann nichts senden; scheitert die Abfrage, ebenso nichts."""
    s = await schutz_frisch(hass)
    return isinstance(s, dict) and 'wp_angehalten' in s


NUR_ZEIGEN_UNBEKANNT = 'Die App ist noch zu alt daf\u00fcr. Bitte zuerst die App \u201eDEWO Energiesteuerung\u201c aktualisieren.'


async def nur_zeigen_bekannt(hass: HomeAssistant) -> bool:
    """NUR_ZEIGEN_V1: kennt der Motor den Bereich? Frisch gefragt wie wp_bekannt: ein aelterer nimmt das Feld nicht an."""
    s = await schutz_frisch(hass)
    return isinstance(s, dict) and isinstance(s.get('nur_zeigen'), bool)


async def nutzer_rolle(hass: HomeAssistant, user_id: str | None) -> str:
    """WP_ANHALTEN_V1: 'Admin', wenn der Nutzer Admin ist; sonst (auch ohne Nutzer: Automation, Sprache) 'Nutzer'."""
    if user_id:
        u = await hass.auth.async_get_user(user_id)
        if u is not None and u.is_admin:
            return 'Admin'
    return 'Nutzer'


async def nutzer_name(hass: HomeAssistant, user_id: str | None) -> str:
    """SCHUTZ_V1: von = Name des Nutzers (hass.auth), sonst 'Knopf' (Automation, Sprache)."""
    if user_id:
        u = await hass.auth.async_get_user(user_id)
        if u is not None and u.name:
            return u.name[:VON_MAX]
    return 'Knopf'


def _md5_8(pfad: str) -> str:
    with open(pfad, 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()[:8]


SEITEN_WEG, SEITE_BLEIBT_S = DOMAIN + '_seiten_weg', 20


def seite_frei(hass: HomeAssistant, pfad: str) -> None:
    """SEITE_BLEIBT_V1: vor dem Anmelden der Seite pfad; nimmt die eigene aus dem Entladen davor zurueck. Danach ohne await neu anmelden, dann fehlt sie im Browser nie."""
    from homeassistant.components import frontend
    halt = hass.data.get(SEITEN_WEG, {}).pop(pfad, None)
    if halt is not None:
        halt()
        frontend.async_remove_panel(hass, pfad, warn_if_unknown=False)


def seite_abmelden(hass: HomeAssistant, entry: ConfigEntry, pfad: str) -> None:
    """SEITE_BLEIBT_V1: beim Entladen. Laedt die Integration nur neu (eine Adresse gespeichert), wirft Home Assistant sonst jeden, der die Seite offen hat, auf seine Startseite;
    darum geht sie erst nach 20 s, wenn sie bis dahin niemand neu angemeldet hat. Hat der Mensch den Eintrag deaktiviert, geht sie sofort."""
    from homeassistant.components import frontend
    from homeassistant.core import HassJob, callback
    from homeassistant.helpers.event import async_call_later

    @callback
    def weg(_jetzt: Any = None) -> None:
        hass.data.get(SEITEN_WEG, {}).pop(pfad, None)
        frontend.async_remove_panel(hass, pfad, warn_if_unknown=False)
    if entry.disabled_by is not None:
        weg()
        return
    hass.data.setdefault(SEITEN_WEG, {})[pfad] = async_call_later(hass, SEITE_BLEIBT_S, HassJob(weg, cancel_on_shutdown=True))


async def statisch(hass: HomeAssistant) -> bool:
    """der statische Pfad einmal je HA-Lauf (aiohttp meldet Routen nicht ab). False ohne frontend/http. APP_HOLEN_V1: auch die Einrichtungsseite braucht ihn, bevor es eine App gibt."""
    from homeassistant.components.http import StaticPathConfig
    if _STATIC in hass.data:
        return True
    if 'frontend' not in hass.config.components or getattr(hass, 'http', None) is None:
        return False
    await hass.http.async_register_static_paths([StaticPathConfig(STATIC_URL, ORDNER_JS, cache_headers=False)])
    hass.data[_STATIC] = '0'   # Marke sofort: die Route gibt es ab hier (Zweitpruefer 2)
    return True


async def _seite(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Seitenleiste 'Strom + Waerme' (auch ohne Admin); der statische Pfad einmal je HA-Lauf (aiohttp meldet Routen nicht ab)."""
    from homeassistant.components import frontend, panel_custom
    if not await statisch(hass):
        LOGGER.error('Gesicht: Seite %s nicht angelegt -- frontend/http nicht geladen', PANEL_PFAD)
        return
    v_panel = await hass.async_add_executor_job(_md5_8, os.path.join(ORDNER_JS, PANEL_DATEI))   # V3: je _seite neu (Zweitpruefer e1912b Nr. 5)
    teile = await hass.async_add_executor_job(_teile_md5)
    seite_frei(hass, PANEL_PFAD)
    if frontend.async_panel_exists(hass, PANEL_PFAD):
        LOGGER.error('Gesicht: Seitenleisten-Pfad /%s ist schon belegt -- Seite nicht angelegt', PANEL_PFAD)
        return
    await panel_custom.async_register_panel(
        hass, frontend_url_path=PANEL_PFAD, webcomponent_name=PANEL_ELEMENT, sidebar_title=PANEL_TITEL, sidebar_icon=PANEL_ICON,
        module_url='%s/%s?v=%s' % (STATIC_URL, PANEL_DATEI, v_panel), require_admin=False,
        config={'domain': DOMAIN, 'version': VERSION, 'static': STATIC_URL, 'teile': teile})
    entry.async_on_unload(lambda: seite_abmelden(hass, entry, PANEL_PFAD))
    # KARTE_V1: karte.js laedt jede Seite von HA mit (wie ein Lovelace-Modul); fehlt die Datei, keine Karte (das Dashboard zeigt "unbekannter Typ")
    pk = os.path.join(ORDNER_JS, KARTE_DATEI)
    if await hass.async_add_executor_job(os.path.isfile, pk):
        url = '%s/%s?v=%s' % (STATIC_URL, KARTE_DATEI, await hass.async_add_executor_job(_md5_8, pk))
        alt = hass.data.get(_KARTE)
        if alt and alt != url:
            frontend.remove_extra_js_url(hass, alt)
        if alt != url:
            frontend.add_extra_js_url(hass, url)
            hass.data[_KARTE] = url

        def _karte_weg() -> None:
            u = hass.data.pop(_KARTE, None)
            if u:
                try:
                    frontend.remove_extra_js_url(hass, u)
                except KeyError:
                    pass
        entry.async_on_unload(_karte_weg)
    else:
        LOGGER.error('Gesicht: %s fehlt -- keine Dashboard-Karte', KARTE_DATEI)


def _teile_md5() -> dict[str, str | None]:
    """md5-8 je Teil der Seite (Cache-Bust); fehlt ein Teil, None -- die Seite zeigt dann an seiner Stelle einen Satz."""
    out: dict[str, str | None] = {}
    for n in (BILD_DATEI, ZEIT_DATEI, ZEITFELD_JS, STELLT_JS, BAENDER_JS, LERNEN_JS, KOSTEN_JS, URLAUB_JS, VORHABEN_JS, WASSER_JS):
        p = os.path.join(ORDNER_JS, n)
        out[n] = _md5_8(p) if os.path.isfile(p) else None
    return out


REKONF_ENTWURF_MAX = 2 * 1024 * 1024   # REKONF_ENTWURF_V1: groesser liest Neu konfigurieren nicht


def entwurf_lesen(conf_pfad):
    """REKONF_ENTWURF_V1 (19.12.2026, im Executor): der gesendete Entwurf /config/energiesteuerung/anlage_entwurf.json -> (dict, mtime) oder
    (None, Grund). Nur mit Marke entwurf true und Liste dinge, nie ein Verweis, hoechstens REKONF_ENTWURF_MAX Bytes. Liest nur, wirft nie."""
    p = os.path.join(os.path.realpath(conf_pfad), 'energiesteuerung', 'anlage_entwurf.json')
    try:
        if not os.path.isfile(p):
            return None, 'kein Entwurf'
        if os.path.islink(p):
            return None, 'Entwurf ist ein Verweis'
        with open(p, 'rb') as f:
            b = f.read(REKONF_ENTWURF_MAX + 1)
        um = os.path.getmtime(p)
        if len(b) > REKONF_ENTWURF_MAX:
            return None, 'Entwurf zu gross'
        E = json.loads(b.decode('utf-8'))
    except (OSError, ValueError) as x:
        return None, 'Entwurf unlesbar (%s)' % type(x).__name__
    if not isinstance(E, dict) or E.get('entwurf') is not True or not isinstance(E.get('dinge'), list):
        return None, 'Entwurf ohne Marke'
    return E, um


def anzeige_form(d: Any) -> bool:
    """ANZEIGE_APP_V1: hat das Modell die Form ANZEIGE_V1 (Dinge und Kanten als Listen)?"""
    return isinstance(d, dict) and d.get('version') == 'ANZEIGE_V1' and isinstance(d.get('dinge'), list) and isinstance(d.get('kanten'), list)


def anzeige_pfad(pfad: str) -> str:
    """ANZEIGE_APP_V1: welche Datei gilt -- das Modell der App neben anzeige.json, solange es da und lesbar ist, sonst anzeige.json. Liest nur, wirft nie."""
    p = os.path.join(os.path.dirname(pfad), ANZEIGE_APP_NAME)
    if not ANZEIGE_APP or os.path.basename(pfad) != ANZEIGE_DATEI[-1] or not os.path.isfile(p):
        return pfad
    try:
        with open(p, encoding='utf-8') as f:
            return p if anzeige_form(json.load(f)) else pfad
    except (OSError, ValueError, RecursionError):
        return pfad


def anzeige_app_schreiben(pfad: str, d: dict[str, Any] | None) -> bool:
    """ANZEIGE_APP_V1: das Modell der App neben anzeige.json ablegen (atomar, nur wenn es sich aendert: der Zeitstempel sagt, seit wann es so ist); None nimmt
    es weg. -> geaendert? Schreibt genau diese eine Datei."""
    ordner = os.path.dirname(pfad)
    p = os.path.join(ordner, ANZEIGE_APP_NAME)
    if d is None:
        if not os.path.lexists(p):
            return False
        os.remove(p)
        return True
    inhalt = json.dumps(d, ensure_ascii=True, indent=1, sort_keys=True) + '\n'
    try:
        with open(p, encoding='ascii') as f:
            if f.read() == inhalt:
                return False
    except (OSError, ValueError):
        pass
    os.makedirs(ordner, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix='.anzeige_app.', suffix='.tmp', dir=ordner)
    try:
        with os.fdopen(fd, 'w', encoding='ascii') as f:
            f.write(inhalt)
        os.chmod(tmp, 0o644)   # lesbar wie die Nachbarn im Ordner
        os.replace(tmp, p)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    return True


def anzeige_lesen(pfad: str) -> dict[str, Any]:
    """Das Anzeige-Modell -> {'ok': True, 'anzeige': ..., 'quelle': 'app' (ANZEIGE_APP_V1) | 'kopie', 'datei_um': ...} oder {'ok': False, 'grund': ...}. Liest nur."""
    pfad = anzeige_pfad(pfad)   # ANZEIGE_APP_V1
    if not os.path.isfile(pfad):
        return {'ok': False, 'fehlt': True, 'grund': 'Anzeige-Modell fehlt (%s)' % os.path.basename(pfad)}
    try:
        with open(pfad, encoding='utf-8') as f:
            d = json.load(f)
        um = os.path.getmtime(pfad)
    except (OSError, ValueError) as x:
        return {'ok': False, 'grund': 'Anzeige-Modell unlesbar (%s)' % type(x).__name__}
    if not isinstance(d, dict) or d.get('version') != 'ANZEIGE_V1' or not isinstance(d.get('dinge'), list):
        return {'ok': False, 'grund': 'Anzeige-Modell in falscher Form'}
    return {'ok': True, 'anzeige': d, 'quelle': 'app' if os.path.basename(pfad) == ANZEIGE_APP_NAME else 'kopie', 'datei_um': um}


def _zahl(x: Any) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and x == x and abs(x) != float('inf')


def gruppen_pruefen(g: Any) -> str:
    """GRUPPE_V1: '' = gut. Liste von Listen der Ding-Kennungen (je 2 bis ANORDNUNG_TEILE_MAX), jede Kennung hoechstens einmal."""
    if not isinstance(g, list) or len(g) > ANORDNUNG_GRUPPEN_MAX:
        return 'Gruppen: keine Liste'
    schon = set()
    for t in g:
        if not isinstance(t, list) or not 2 <= len(t) <= ANORDNUNG_TEILE_MAX:
            return 'Gruppen: eine Gruppe braucht 2 bis %d Teile' % ANORDNUNG_TEILE_MAX
        for i in t:
            if not isinstance(i, str) or not 1 <= len(i) <= 80:
                return 'Gruppen: Name eines Teils unbrauchbar'
            if i in schon:
                return 'Gruppen: %s steht zweimal' % i[:40]
            schon.add(i)
    return ''


def anordnung_pruefen(d: Any) -> str:
    """'' = gut, sonst der Grund. Form: {'version': ANORDNUNG_V1, 'quer'|'hoch': {'kacheln': {id: [x, y, w, h]}, 'gruppen': [[id, ...], ...]}};
    x und w Anteil der Breite; gruppen frei (GRUPPE_V1)."""
    if not isinstance(d, dict):
        return 'keine Anordnung'
    if d.get('version') != ANORDNUNG_VERSION:
        return 'Version %s statt %s' % (str(d.get('version'))[:40], ANORDNUNG_VERSION)
    fremd = [k for k in d if k not in ('version', 'um') + ANORDNUNG_ARTEN]
    if fremd:
        return 'unbekannter Schluessel %s' % str(fremd[0])[:40]
    if 'um' in d and not isinstance(d['um'], str):
        return 'um ist kein Text'
    for art in ANORDNUNG_ARTEN:
        if art not in d or d[art] is None:
            continue
        f = d[art]
        if not isinstance(f, dict) or 'kacheln' not in f or not set(f) <= {'kacheln', 'gruppen'} or not isinstance(f['kacheln'], dict):
            return '%s: Form falsch' % art
        k = f['kacheln']
        if not 1 <= len(k) <= ANORDNUNG_MAX_KACHELN:
            return '%s: %d Kacheln' % (art, len(k))
        for i, r in k.items():
            if not isinstance(i, str) or not 1 <= len(i) <= 80:
                return '%s: Name einer Kachel unbrauchbar' % art
            if not isinstance(r, list) or len(r) != 4 or not all(_zahl(v) for v in r):
                return '%s: %s ist kein Rechteck' % (art, i[:40])
            x, y, w, h = r
            if not (0 <= x <= 1 and 0 < w <= 1 and x + w <= 1.001 and 0 <= y <= 20000 and 4 <= h <= 2000):
                return '%s: %s ausserhalb des Bildes' % (art, i[:40])
        if 'gruppen' in f:
            g = gruppen_pruefen(f['gruppen'])
            if g:
                return '%s: %s' % (art, g)
    if len(json.dumps(d)) > ANORDNUNG_MAX_BYTES:
        return 'zu gross'
    return ''


def anordnung_lesen(pfad: str) -> tuple[dict | None, str]:
    """anordnung.json -> (Anordnung, '') oder (None, Grund); fehlt sie: (None, '')."""
    if not os.path.isfile(pfad):
        return None, ''
    try:
        with open(pfad, encoding='utf-8') as f:
            d = json.load(f)
    except (OSError, ValueError) as x:
        return None, 'Anordnung unlesbar (%s)' % type(x).__name__
    g = anordnung_pruefen(d)
    return (None, 'Anordnung unbrauchbar (%s)' % g) if g else (d, '')


def anordnung_schreiben(pfad: str, d: dict) -> str:
    """Schreibt genau diese eine Datei atomar; die vorige Fassung bleibt als Kopie anordnung.vorher.json; keine Temp-Datei bleibt. -> Zeitpunkt (ISO)."""
    from datetime import datetime, timezone
    ordner = os.path.dirname(pfad)
    os.makedirs(ordner, exist_ok=True)
    um = datetime.now(timezone.utc).isoformat(timespec='seconds')
    inhalt = json.dumps(dict(d, um=um), ensure_ascii=True, indent=1, sort_keys=True) + '\n'
    fd, tmp = tempfile.mkstemp(prefix='.anordnung.', suffix='.tmp', dir=ordner)
    try:
        with os.fdopen(fd, 'w', encoding='ascii') as f:
            f.write(inhalt)
        os.chmod(tmp, 0o644)   # lesbar wie die Nachbarn im Ordner (die Temp-Datei entsteht 0600)
        if os.path.isfile(pfad):
            shutil.copyfile(pfad, os.path.join(ordner, ANORDNUNG_VORHER))
        os.replace(tmp, pfad)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    return um


def _geladen(hass: HomeAssistant) -> MotorKoordinator | None:
    for k in (hass.data.get(DOMAIN) or {}).values():
        if isinstance(k, MotorKoordinator):
            return k
    return None


async def plan_holen(hass: HomeAssistant) -> dict[str, Any]:
    """GET /api/v1/plan des Motors -> {'ok': True, ...} oder {'ok': False, 'grund': ...}; 404 = kommt mit dem naechsten Motor-Stand.
    PLAN_MOTOR_V1 (V15): der Motor aus motor.json plan, sonst der Hauptmotor (plan_ziel)."""
    k = _geladen(hass)
    if k is None or not k.adresse:
        return {'ok': False, 'grund': 'Motor nicht eingerichtet'}
    ziel, grund = await hass.async_add_executor_job(plan_ziel, k.plan_datei, k.adresse)   # PLAN_MOTOR_V1
    if grund or not ziel:   # PLAN_MOTOR_V1: Feld kaputt -> Grund an die Seite, nie still der Hauptmotor
        return {'ok': False, 'grund': grund or 'Motor nicht eingerichtet'}
    try:
        async with asyncio.timeout(ZEIT_S):
            async with async_get_clientsession(hass).get(ziel + PFAD_PLAN, allow_redirects=False) as r:   # PLAN_MOTOR_V1
                if r.status == 404:
                    return {'ok': False, 'grund': PLAN_FEHLT}
                if r.status != 200:
                    return {'ok': False, 'grund': 'Motor antwortet nicht: HTTP %s' % r.status}
                d = await r.json(content_type=None)
    except TimeoutError:
        return {'ok': False, 'grund': 'Motor antwortet nicht: keine Antwort binnen %d s' % ZEIT_S}
    except (aiohttp.ClientError, ValueError) as x:
        return {'ok': False, 'grund': 'Motor antwortet nicht: %s' % type(x).__name__}
    if not isinstance(d, dict) or d.get('schnittstelle') != SCHNITTSTELLE:
        return {'ok': False, 'grund': 'Motor antwortet nicht: Plan in falscher Form'}
    if d.get('ok') is False:   # der Motor sagt selbst, dass er keinen Plan hat (Zweitpruefer e1912b Nr. 8)
        return dict({'ok': False, 'grund': str(d.get('grund') or 'Motor ohne Plan')[:300]}, **autos_dazu(hass, d))
    return dict(d, ok=True, **autos_dazu(hass, d))


async def plan_in_anfrage(hass: HomeAssistant) -> dict[str, Any]:
    """EINMAL_FRAGEN_V1: plan_holen, in einer Anfrage der Einrichtungsseite hoechstens einmal je ANFRAGE_S (die Uebersicht oeffnet das Menue mehrmals). Nur lesen, nicht aendern."""
    m = _ANFRAGE.get()
    alt = m.get('plan') if m is not None else None
    if alt is not None and time.monotonic() - alt[0] < ANFRAGE_S:
        return alt[1]
    d = await plan_holen(hass)
    if m is not None:
        m['plan'] = (time.monotonic(), d)
    return d


AUTOS_SOC = 'autos_soc'   # AUTOS_V1: entry.options['autos_soc'] = {Kennung des Autos in evcc: Sensor mit seinem Ladestand} -- freiwillig, nur fuer die Anzeige (optionen.py autos_soc)


def autos_dazu(hass: HomeAssistant, d: dict[str, Any]) -> dict[str, Any]:
    """AUTOS_V1: -> {'autos': ...} fuer die Seite: was die App aus evcc weiss (Name, letzter Ladestand), dazu je Auto der gewaehlte Sensor (soc_eid). Ohne Autos {}."""
    a = d.get('autos')
    if not isinstance(a, dict) or not isinstance(a.get('autos'), list):
        return {}
    wahl: dict[str, str] = {}
    for e in hass.config_entries.async_entries(DOMAIN):
        w = e.options.get(AUTOS_SOC)
        wahl.update({k: v for k, v in w.items() if isinstance(k, str) and isinstance(v, str)} if isinstance(w, dict) else {})
    from .fahrtag import dazu   # FAHRTAG_V1
    L = [dict(x, soc_eid=wahl[x['id']]) if x.get('id') in wahl else x for x in a['autos'] if isinstance(x, dict)]
    return {'autos': dict(a, autos=[dict(x, fahrtag=f) if (f := dazu(hass, x.get('id'))) else x for x in L])}


async def lernen_holen(hass: HomeAssistant) -> dict[str, Any]:
    """LERNZUSTAND_V1 (e3212c, B6): GET /api/v1/lernen des Motors -> {'ok': True, lerner, ...} oder {'ok': False, 'grund'}; 404 = Motor zu alt. Liest nur.
    PLAN_MOTOR_V1 (V15): der Motor aus motor.json plan, sonst der Hauptmotor (plan_ziel)."""
    k = _geladen(hass)
    if k is None or not k.adresse:
        return {'ok': False, 'grund': 'Motor nicht eingerichtet'}
    ziel, grund = await hass.async_add_executor_job(plan_ziel, k.plan_datei, k.adresse)   # PLAN_MOTOR_V1
    if grund or not ziel:   # PLAN_MOTOR_V1: Feld kaputt -> Grund an die Seite, nie still der Hauptmotor
        return {'ok': False, 'grund': grund or 'Motor nicht eingerichtet'}
    try:
        async with asyncio.timeout(ZEIT_S):
            async with async_get_clientsession(hass).get(ziel + PFAD_LERNEN, allow_redirects=False) as r:   # PLAN_MOTOR_V1
                if r.status == 404:
                    return {'ok': False, 'grund': PLAN_FEHLT}
                if r.status != 200:
                    return {'ok': False, 'grund': 'Motor antwortet nicht: HTTP %s' % r.status}
                d = await r.json(content_type=None)
    except TimeoutError:
        return {'ok': False, 'grund': 'Motor antwortet nicht: keine Antwort binnen %d s' % ZEIT_S}
    except (aiohttp.ClientError, ValueError) as x:
        return {'ok': False, 'grund': 'Motor antwortet nicht: %s' % type(x).__name__}
    if not isinstance(d, dict) or d.get('schnittstelle') != SCHNITTSTELLE or not isinstance(d.get('lerner'), list):
        return {'ok': False, 'grund': 'Motor antwortet nicht: Lernzustand in falscher Form'}
    return dict(d, ok=True)


# ---- SCHUTZ_AUSSEN_V1 (e3212c, B4; Nutzer 01.12. 12:40 "den rest des schutzpakets") -------------------------------------------------------------
# Stirbt der Motor, laeuft kein Manager mehr. Die Gen24-Fenster verfallen mit ihrem Totmann, das Ladeziel bleibt (harmlos); die Delta 2 behielte
# den letzten Auftrag ("liefern" bis zur Entladegrenze). Schweigt der Motor AUSSEN_N_MIN lang, stellt die Integration GENAU EINMAL je Ausfall jeden
# Akku-Stellweg mit Test, dessen Stellglieder HA-Entities sind (AUSSEN_ROLLEN; am Referenzstandort d2), auf den Normalzustand des Katalogs -- die Entity-IDs aus
# /config/energiesteuerung/anzeige.json (Rolle -> Entity des Standorts), nie geraten. Kommt der Motor zurueck, wird nichts zurueckgenommen (der
# Manager stellt im naechsten Lauf selbst). Kein CoordinatorEntity: der Waechter beobachtet den Koordinator.
# Grenze (Zweitpruefer e3212c Nr. 4, bewusst): "Motor schweigt" heisst HTTP von HAOS aus tot oder Herzschlag > 180 s -- laufen die Manager trotzdem
# (Crontab als Rueckfall bei gestopptem Motor), schreibt die Integration einmal den Grundzustand, den der Manager im naechsten Lauf ueberschreibt.
# Die Abgabeleistung wird nur gestellt, wenn die Betriebsart danach zurueckgelesen das Optionswort (speichern) ist -- sonst nichts (Zweitpruefer SOLL).
AUSSEN_N_MIN = 18   # laengster Akku-Takt 15 min (Manager-Laeufe) + drei Herzschlaege a 1 min: danach laeuft sicher kein Manager mehr (zwei Schreiber nie)
AUSSEN_TAKT_S = 30
AUSSEN_ROLLEN = {'d2': (('d2.modus', 'select', 'select_option', 'option'), ('d2.last_w', 'number', 'set_value', 'value'))}   # adapter -> Stellglieder
AUSSEN_WORT = {'d2': {'halten': 'Prioritize power storage'}}   # Katalog-Wort -> Optionswort; = ecoflow_ost_manager.MODES['halten'] (integration_gate pint es)
AUSSEN_WORT_TEXT = {'halten': 'speichern'}
AUSSEN_DIENSTE = (('select', 'select_option'), ('number', 'set_value'))   # die EINZIGEN Dienste, die die Integration ruft (REGELN_SPERREN E, Ausnahme)
ANZEIGE_ROLLEN = ('energiesteuerung', 'anzeige.json')
STELLER_AB_V = 10   # STELLER_AUSSEN_V1: ab MOTOR_V10 traegt zustand.schutz.stellwege[n] das Feld stellt_hier (VERTRAG e4412a)
STELLER_UNBEKANNT = 'Stand des Motors seit dem Start von Home Assistant unbekannt'   # STELLER_AUSSEN_V1
STELLER_FREMD = 'stellt ein anderer Motor'   # STELLER_AUSSEN_V1 (Nachbesserung ZP: kein doppeltes 'nicht gestellt')
STELLER_SCHUTZ = 'der Schutz des Motors war zuletzt nicht lesbar'   # STELLER_AUSSEN_V1 (Nachbesserung ZP)


def aussen_steller(d: Any, n: str) -> tuple[bool | None, str]:
    """STELLER_AUSSEN_V1: stellt der Motor mit dem Zustand d den Stellweg n? -> (True, '') ja; (False, Grund) nein -- nichts stellen;
    (None, '') Motor vor MOTOR_V10 (ohne stellt_hier): wie V11. d None (kein guter Abruf seit dem HA-Start): nein. Liest nur, wirft nie.
    Nachbesserung ZP: ein vorhandenes stellt_hier entscheidet immer (nur True stellt), gleich was die Fassung sagt; die Fassung zaehlt nur ohne das Feld."""
    if not isinstance(d, dict):
        return False, STELLER_UNBEKANNT
    s = d.get('schutz')
    sw = s.get('stellwege') if isinstance(s, dict) else None
    e = sw.get(n) if isinstance(sw, dict) else None
    if isinstance(e, dict) and 'stellt_hier' in e:
        return (True, '') if e['stellt_hier'] is True else (False, STELLER_FREMD)
    m = re.match(r'MOTOR_V(\d{1,6})(?!\d)', str(d.get('version') or ''))
    if m is None or int(m.group(1)) < STELLER_AB_V:
        return None, ''
    if not isinstance(s, dict) or s.get('fehler') or not sw:
        return False, STELLER_SCHUTZ
    return False, STELLER_FREMD


def aussen_ziele(modell_pfad: str, katalog_pfad: str = KATALOG_DATEI) -> tuple[list[dict[str, Any]], list[str]]:
    """SCHUTZ_AUSSEN_V1: -> (Ziele [{stellweg, rolle, entity, domain, dienst, feld, soll, wort, fehler}], Stellwege mit Test ohne HA-Stellglied). Liest nur."""
    try:
        with open(katalog_pfad, encoding='utf-8') as f:
            sw = json.load(f).get('stellwege')
        if not isinstance(sw, dict):
            raise ValueError('ohne stellwege')
    except (OSError, ValueError, AttributeError):
        return [{'stellweg': '?', 'rolle': None, 'entity': None, 'soll': None, 'fehler': 'Katalog unlesbar'}], []
    rollen: dict[str, str] | None = {}
    try:
        with open(anzeige_pfad(modell_pfad), encoding='utf-8') as f:   # ANZEIGE_APP_V1
            anz = json.load(f)
        for ding in anz.get('dinge') or []:
            for r in ((ding or {}).get('rollen') or {}).values():
                if isinstance(r, dict) and isinstance(r.get('schluessel'), str) and isinstance(r.get('entity_id'), str):
                    rollen[r['schluessel']] = r['entity_id']
    except (OSError, ValueError, AttributeError, TypeError):
        rollen = None
    ziele: list[dict[str, Any]] = []
    ohne: list[str] = []
    for n, v in sw.items():
        if not (isinstance(v, dict) and isinstance(v.get('test'), list) and v['test']):
            continue
        if not v.get('baustein'):   # GERAETE_GESICHT_V1: ein Stellweg ohne Baustein (Geraet, z. B. heizkurve) verfaellt nicht von selbst -- ihn stellt der Geraete-Teil
            continue
        ad = v.get('adapter')
        if ad not in AUSSEN_ROLLEN:
            ohne.append(n)
            continue
        normal = v.get('normal') if isinstance(v.get('normal'), dict) else {}
        wort = AUSSEN_WORT.get(ad, {}).get(normal.get('wort'))
        leist = (normal.get('zusatz') or {}).get('entladeleistung_w') if isinstance(normal.get('zusatz'), dict) else None
        if isinstance(leist, bool) or not isinstance(leist, (int, float)) or not 0 <= leist <= 10000:
            leist = None
        for rolle, dom, dienst, feld in AUSSEN_ROLLEN[ad]:
            soll = wort if dom == 'select' else leist
            eid = (rollen or {}).get(rolle)
            fehler = ''
            if rollen is None:
                fehler = 'Anlagenmodell unlesbar'
            elif not eid:
                fehler = 'kein Ger\u00e4t f\u00fcr %s im Anlagenmodell' % rolle
            elif eid.split('.')[0] != dom:
                fehler = '%s passt nicht zu %s' % (eid[:60], rolle)
            elif soll is None:
                fehler = 'Grundzustand im Katalog unbrauchbar'
            ziele.append({'stellweg': n, 'rolle': rolle, 'entity': eid, 'domain': dom, 'dienst': dienst, 'feld': feld, 'soll': soll,
                          'wort': AUSSEN_WORT_TEXT.get(normal.get('wort'), normal.get('wort')), 'fehler': fehler})
    return ziele, ohne


async def aussen_stellen(hass: HomeAssistant, ziele: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """SCHUTZ_AUSSEN_V1: die EINE Stelle, an der die Integration HA-Dienste ruft -- nur die zwei erlaubten Dienste, nur fuer Entities aus aussen_ziele(); danach
    zuruecklesen (bis 10 s). -> [{entity, soll, ist, ok}]"""
    out: list[dict[str, Any]] = []
    modus_schlecht: dict[str, str] = {}   # stellweg -> Grund: scheitert die Betriebsart, wird die Leistung dieses Stellwegs nicht gestellt
    letzt: tuple[dict[str, Any], dict[str, Any]] | None = None
    for z in ziele:
        if letzt is not None and letzt[0].get('domain') == 'select' and not letzt[1]['ok']:
            modus_schlecht[letzt[0]['stellweg']] = str(letzt[1]['ist'])[:80]
        e: dict[str, Any] = {'entity': z.get('entity'), 'soll': z.get('soll'), 'ist': None, 'ok': False}
        out.append(e)
        letzt = (z, e)
        if z.get('domain') != 'select' and z.get('stellweg') in modus_schlecht:
            e['ist'] = 'nicht gestellt, weil die Betriebsart nicht steht (%s)' % modus_schlecht[z['stellweg']]
            continue
        if z.get('fehler'):
            e['ist'] = z['fehler']
            continue
        if (z['domain'], z['dienst']) not in AUSSEN_DIENSTE or str(z['entity']).split('.')[0] != z['domain']:
            e['ist'] = 'Dienst nicht erlaubt'
            continue
        st = hass.states.get(z['entity'])
        if st is None or st.state in ('unavailable', 'unknown'):
            e['ist'] = 'nicht erreichbar'
            continue
        if z['domain'] == 'select' and z['soll'] not in (st.attributes.get('options') or []):
            e['ist'] = 'Betriebsart fehlt in der Auswahl'
            continue
        try:
            async with asyncio.timeout(ZEIT_S):
                await hass.services.async_call(z['domain'], z['dienst'], {'entity_id': z['entity'], z['feld']: z['soll']}, blocking=True)
        except Exception as x:   # noqa: BLE001  -- jeder Fehler steht im Ergebnis, nie still
            e['ist'] = 'nicht gestellt (%s)' % type(x).__name__
            continue
        for _ in range(10):
            st = hass.states.get(z['entity'])
            e['ist'] = st.state if st is not None else None
            e['ok'] = _gleich(e['ist'], z['soll'])
            if e['ok']:
                break
            await asyncio.sleep(1)
    return out


def _gleich(ist: Any, soll: Any) -> bool:
    if isinstance(soll, (int, float)) and not isinstance(soll, bool):
        try:
            return abs(float(ist) - float(soll)) < 0.5
        except (TypeError, ValueError):
            return False
    return ist == soll


def _aufzaehlung(l: list[str]) -> str:
    return l[0] if len(l) == 1 else ', '.join(l[:-1]) + ' und ' + l[-1]


# ---- GERAETE_GESICHT_V1 rein (GESICHT_V16, Bau 1 Geraetekern, GERAET_V1 Abschnitt 5) -------------------------------------------------------------
# Von hier bis zur Endmarke nur reine Funktionen ohne Home Assistant (integration_gate fuehrt den Block an Lagen aus). Quelle: zustand.geraete des
# Hauptmotors (Motor der App) -- {<stellweg>: {id, name, wort, grund, stufe, steller, scharf, stellt_hier, zeuge, stand, alter_s, basis?}};
# stellt_hier = {entity: wert} der Werte, die die App selbst gestellt hat und haelt (MOTOR_V13 aus dem Kanal des Treibers, {} = nichts von uns).
GERAET_WORTE = ('l\u00e4uft', 'wartet auf Sonne', 'gesperrt', 'aus', 'Fehler', 'Schatten', 'regelt selbst')   # die Woerter der Anzeige (Wortliste, Auftrag Bau 1)
GERAET_SCHLUESSEL = {'laeuft': 'l\u00e4uft', 'wartet_auf_sonne': 'wartet auf Sonne', 'fehler': 'Fehler', 'schatten': 'Schatten'}   # dieselben Woerter in ASCII
GERAET_FEHLER = 'Fehler'
GERAET_SELBST = 'regelt selbst'   # WORT_WAHR_V1: Waermepumpe, Thermostat und Hausakku im Normalzustand -- 'aus' waere falsch
GERAET_REGELT = ('wp', 'thermostat')
GERAET_ID = re.compile(r'[a-z0-9_]{1,40}')   # wird Teil der entity_id
GERAET_ENTITY = re.compile(r'[a-z_]+\.[a-z0-9_]+')
GERAET_ALT_S = 300   # fuenf Takte des Treibers (60 s): ein aelterer Stand zeigt Fehler, nie ein altes Wort
GERAET_NAME_MAX = 60
GERAET_SCHALTER = ('switch', 'input_boolean')   # Kontakte: zurueck heisst aus
GERAET_ZAHL = ('number', 'input_number')        # Zahl: zurueck heisst auf den Grundwert (basis)
GERAET_BETRIEBSART = {'select': ('select_option', 'option'), 'input_select': ('select_option', 'option'), 'water_heater': ('set_operation_mode', 'operation_mode')}   # BETRIEBSART_V1: zurueck heisst auf die Normal-Betriebsart (basis)
GERAET_T_UNBEKANNT = 'unbekannter Zustand vom Motor'
GERAET_T_ALT = 'Stand zu alt oder ung\u00fcltig'
GERAET_T_AUS = '%s ausgeschaltet'
GERAET_T_GRUND = '%s auf den Grundwert %s gestellt'
GERAET_T_SCHON = '%s war schon im Grundzustand'
GERAET_T_HAND = '%s nicht gestellt: von Hand ver\u00e4ndert'
GERAET_T_TEIL = '%s zum Teil zur\u00fcckgestellt, der Rest von Hand ver\u00e4ndert'
GERAET_T_FEHL = '%s nicht gestellt: %s'
GERAET_T_OHNE_WERTE = '%s nicht gestellt: der Motor nannte keine gestellten Werte'
GERAET_T_OHNE_BASIS = '%s nicht gestellt: der Grundwert fehlt'
GERAET_T_ART = '%s nicht gestellt: diese Art von Schalter stellt die Integration nicht zur\u00fcck'
GERAET_ALT_SCHUTZ_S = 600   # GERAETE_ALT_V1 (Zweitpruefer N2): Kanal so alt bei lebendem Motor -> der Treiber laeuft nicht; eigene Werte zurueck
WARTET_ALT_SCHUTZ_S = 3600   # WARTET_LUECKE_V1: ein angemeldetes Geraet, das noch auf seinen Start wartet, liefe sonst nach jedem laengeren App-Tausch sofort los
GERAET_T_ALT_SCHUTZ = 'um %s nach zu altem Stand: %s'
NORMAL_AN = True   # NORMAL_AN_V1 (Paket 13). Rueckweg: sed -i 's/^NORMAL_AN = True/NORMAL_AN = False/' gesicht.py -- dann wie V19 (eigenes an -> aus)
GERAET_T_AN = '%s eingeschaltet (l\u00e4uft wie ohne Steuerung)'
GERAET_MEHR = ('grund_klartext', 'test', 'anmeldung', 'quelle', 'einmal')   # POPUP_EINMAL_V1: einmal = geplanter Start und Ende fuers Geraete-Fenster; ANMELDEN_V1: Felder aus zustand.geraete.<stellweg>, unveraendert durchgereicht
GERAET_MODUS_PLANEN = 'start_planen'
GERAET_MODI_PLANEN = ('start_planen', 'fernstart')   # HAUSHALT_START_V1 (GESICHT_V26): Knoepfe auch fuer Fernstart (Hersteller-App)
SOFORT = True   # SOFORT_V1: Knopf "<Name> jetzt starten" = Anmeldung mit Frist in SOFORT_MIN Minuten. Rueckweg: sed -i 's/^SOFORT = True/SOFORT = False/' gesicht.py
SOFORT_MIN = 3   # Minuten bis zur Frist (Uhrversatz HA/App klein halten; der Motor verlangt eine Frist in der Zukunft)


def geraete_liste(d: Any) -> tuple[dict[str, dict[str, Any]] | None, list[str]]:
    """GERAETE_GESICHT_V1: zustand -> ({id: eintrag mit stellweg}, verworfene Schluessel). Ohne Feld geraete (aeltere App, kein Zustand): (None, []).
    Eine id ausserhalb GERAET_ID oder doppelt wird verworfen (nie still: der Sensor-Teil meldet sie). Liest nur, wirft nie."""
    g = d.get('geraete') if isinstance(d, dict) else None
    if not isinstance(g, dict):
        return None, []
    aus: dict[str, dict[str, Any]] = {}
    weg: list[str] = []
    for sw, e in g.items():
        i = e.get('id') if isinstance(e, dict) else None
        if not isinstance(i, str) or not GERAET_ID.fullmatch(i) or i in aus:
            weg.append(str(sw)[:40])
            continue
        aus[i] = dict(e, stellweg=sw)
    return aus, weg


def fenster_liste(d: Any) -> tuple[dict[str, dict[str, Any]] | None, list[str]]:
    """EVCC_FENSTER_V1 (Paket 53): wie geraete_liste, dazu die Waermepumpe, die evcc stellt (evcc_waerme.<stellweg>.fenster). Nur fuer die Sensoren: Schutz, Schalter und
    Probe lesen weiter geraete_liste, dort steht nur, was ueber Home Assistant gestellt wird. Liest nur, wirft nie."""
    L, weg = geraete_liste(d)
    w = d.get('evcc_waerme') if isinstance(d, dict) else None
    for sw, x in w.items() if isinstance(w, dict) else ():
        e = x.get('fenster') if isinstance(x, dict) else None
        i = e.get('id') if isinstance(e, dict) else None
        if isinstance(i, str) and GERAET_ID.fullmatch(i) and i not in (L or {}):
            L = dict(L or {}, **{i: dict(e, stellweg=sw)})
    return L, weg


def geraet_name(e: dict[str, Any], i: str) -> str:
    n = e.get('name')
    return n.strip()[:GERAET_NAME_MAX] if isinstance(n, str) and n.strip() else i


def geraet_wort(e: dict[str, Any]) -> tuple[str, str | None]:
    """GERAETE_GESICHT_V1: ein Eintrag -> (Wort der Anzeige, Grund). Unbekanntes Wort oder Stand aelter als GERAET_ALT_S (negativ, keine Zahl) -> Fehler."""
    if isinstance(e.get('wartet'), str) and e['wartet'] and e.get('alter_s') is None:
        return GERAET_SELBST, e['wartet'][:120]   # ERSTER_PLAN_WARTET_V1: der Treiber lief noch nie, die App hat noch nichts gestellt
    w = e.get('wort')
    w = GERAET_SCHLUESSEL.get(w, w) if isinstance(w, str) else None
    g = e.get('grund') if isinstance(e.get('grund'), str) else None
    if w not in GERAET_WORTE:
        return GERAET_FEHLER, GERAET_T_UNBEKANNT
    a = e.get('alter_s')
    if a is not None and (isinstance(a, bool) or not isinstance(a, (int, float)) or not 0 <= a <= GERAET_ALT_S):
        return GERAET_FEHLER, GERAET_T_ALT
    if w == 'aus' and (e.get('art') in GERAET_REGELT or e.get('stellweg') == 'hausakku') and not e.get('profil') and not e.get('am_geraet_aus') and 'Thermostat ist aus' not in (g or ''):
        return GERAET_SELBST, g   # WORT_WAHR_V1: die App greift nicht ein; ob das Geraet gerade laeuft, entscheidet es selbst
    return w, g


def geraet_durch(e: Any) -> dict[str, Any]:
    """SATZ_ANZEIGE_V1 (GESICHT_V19): formel, probe, satz eines Eintrags unveraendert durchgereicht (Kopie der Objekte); fehlt ein Feld oder hat es
    die falsche Form (formel/probe kein Objekt, satz kein Text oder leer): None. Keine eigene Rechnung. Liest nur, wirft nie."""
    e = e if isinstance(e, dict) else {}
    f, p, s = e.get('formel'), e.get('probe'), e.get('satz')
    return {'formel': dict(f) if isinstance(f, dict) else None, 'probe': dict(p) if isinstance(p, dict) else None,
            'satz': s if isinstance(s, str) and s.strip() else None}


def geraet_mehr(e: Any) -> dict[str, Any]:
    """ANMELDEN_V1 (GESICHT_V20): grund_klartext, test, anmeldung, quelle eines Eintrags -- nur die Felder, die der Motor liefert (ohne sie: {} und
    die Attribute bleiben wie V19); grund_klartext/quelle nur als Text, test/anmeldung nur als Objekt (Kopie), sonst None. Rein, wirft nie."""
    e = e if isinstance(e, dict) else {}
    out: dict[str, Any] = {}
    for k in GERAET_MEHR:
        if k not in e:
            continue
        v = e.get(k)
        if k in ('test', 'anmeldung', 'einmal'):
            out[k] = dict(v) if isinstance(v, dict) else None
        else:
            out[k] = v.strip() if isinstance(v, str) and v.strip() else None
    return out


def geraet_planbar(e: Any) -> bool:
    """ANMELDEN_V1: Knoepfe Anmelden/Abmelden nur fuer ein Geraet, das der Motor mit modus start_planen fuehrt (Feld modus im Zustand). Rein."""
    return isinstance(e, dict) and e.get('modus') in GERAET_MODI_PLANEN


def sofort_bis(jetzt: float) -> str:
    """SOFORT_V1: Frist fuer "<Name> jetzt starten" -- jetzt + SOFORT_MIN Minuten als ISO-Zeit mit Zone (UTC). Die Frist ist damit schon erreicht:
    der Treiber startet sofort (Stecker an bzw. Start-Knopf des Geraets, nur wenn startbereit). Rein."""
    return time.strftime('%Y-%m-%dT%H:%M:%S+00:00', time.gmtime(float(jetzt) + SOFORT_MIN * 60))


def geraet_stellt(sh: Any) -> bool:
    """GERAETE_GESICHT_V1: stellt_hier eines Eintrags -> stellt die App hier etwas (nicht leeres {entity: wert} oder ausdruecklich True)?"""
    return sh is True or (isinstance(sh, dict) and bool(sh))


def _geraet_zahl(x: Any) -> float | None:
    if isinstance(x, bool):
        return None
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if v == v and abs(v) < 1e9 else None


def geraete_wartet(e: dict[str, Any], jetzt: float | None = None) -> bool:
    """WARTET_LUECKE_V1: haelt die App dieses Haushaltsgeraet bis zu einer geplanten Startzeit zurueck, die noch kommt? Wirft nie."""
    try:
        m = e['einmal']
        return m['phase'] == 'wartet' and datetime.fromisoformat(m['geplant']).timestamp() > (time.time() if jetzt is None else jetzt)
    except (KeyError, TypeError, ValueError):
        return False


def geraete_veraltet(d: Any, erledigt: Any) -> tuple[list[str], set[str]]:
    """GERAETE_ALT_V1 (Zweitpruefer N2: der Treiber steht, der Motor lebt): -> (ids, die jetzt auszuloesen sind; neue Menge erledigt). Ausloesen:
    alter_s (Zahl) > GERAET_ALT_SCHUTZ_S, stellt_hier nicht leer, kein profil, und noch nicht in erledigt (einmal je Ausfall). Wieder scharf erst,
    wenn das Geraet frisch (alter_s <= Grenze) oder nicht mehr im Zustand ist (nie pendeln). Ohne Feld geraete: erledigt bleibt. Rein, wirft nie."""
    L, _w = geraete_liste(d)
    alt_e = set(erledigt) if isinstance(erledigt, (set, list, tuple)) else set()
    if L is None:
        return [], alt_e
    feuer: list[str] = []
    neu: set[str] = set()
    for i, e in L.items():
        a = e.get('alter_s')
        af_ = e.get('ausfall_s')   # RUHE_AUSFALL_V1: so lange fuehrt die lebende App das Geraet nicht mehr (sie hat sich selbst gesperrt)
        if isinstance(a, (int, float)) and isinstance(af_, (int, float)) and not isinstance(af_, bool):
            a = max(a, af_)
        if isinstance(a, bool) or not isinstance(a, (int, float)) or not a > (WARTET_ALT_SCHUTZ_S if geraete_wartet(e) else GERAET_ALT_SCHUTZ_S):
            continue   # frisch (oder kein Alter): wieder scharf
        if i in alt_e:
            neu.add(i)
        elif geraet_stellt(e.get('stellt_hier')) and not e.get('profil'):
            feuer.append(i)
            neu.add(i)
    return feuer, neu


AKKU_SCHUTZ = True   # AKKU_SCHUTZ_V1 (AKKU_HA_V1): basis des Geraets ist {entity: Grundwert} -> je Entity zurueck auf ihren Grundwert.
AKKU_FRAGE = '&akku=AKKU_SCHUTZ_V1'   # AKKU_WAECHTER_V1: so sieht der Motor (waechter.json akku), dass dieser Schutz laeuft -- erst dann laedt der Akku-Treiber aus dem Netz
# Rueckweg: sed -i 's/^AKKU_SCHUTZ = True/AKKU_SCHUTZ = False/' gesicht.py -- dann gilt eine basis-Tabelle als unbekannt (Satz ohne Grundwert, nichts gestellt)
WERT_ANGESAGT = True   # WERT_ANGESAGT_V1 (Paket 51): das Feld angesagt des Geraets {entity: Wert, den die App dort gleich stellt} -- faellt sie in den Sekunden danach aus, geht auch er zurueck
# statt als Hand eines Menschen zu gelten. Rueckweg: sed -i 's/^WERT_ANGESAGT = True/WERT_ANGESAGT = False/' gesicht.py
WP_SCHUTZ = True   # WP_SCHUTZ_V1 (WP_HA_V1, Paket 29): die Waermepumpe ueber Griffe -- wie der Akku je Entity zurueck auf ihren Grundwert, dazu die Soll-Temperatur
# an climate/water_heater (Attribut temperature, Dienst set_temperature). Rueckweg: sed -i 's/^WP_SCHUTZ = True/WP_SCHUTZ = False/' gesicht.py -- dann bleibt eine
# Soll-Temperatur ohne Schutz (Satz ohne Grundwert) und die Abfrage meldet den Schutz nicht (die App hebt dann nie an).
WP_FRAGE = '&wp=WP_SCHUTZ_V1&modus=MODUS_SCHUTZ_V1'   # WP_WAECHTER_V1: so sieht der Motor (waechter.json wp), dass dieser Schutz laeuft -- erst dann hebt basis/wp_ha.py an
GERAET_MODUS = {'climate': ('set_hvac_mode', 'hvac_mode'), 'water_heater': ('set_operation_mode', 'operation_mode')}   # MODUS_SCHUTZ_V1 (GRIFF_MODUS_V1, 22.12.2026): die Betriebsart (Schluessel <entity>@modus), z. B. eine ausgeschaltete Waermepumpe
GERAET_KNOPF = ('button', 'input_button')   # KNOPF_V1: uebernimmt die zurueckgestellten Zahlen (Sofar ueber SolaX-Modbus)
GERAET_SOLL = ('climate', 'water_heater')   # WP_SCHUTZ_V1: Soll-Temperatur als Zahl (feld temperature)


def geraet_ist(st: Any, z: dict[str, Any]) -> Any:
    """WP_SCHUTZ_V1: der Wert einer Entity, wie das Ziel ihn meint -- die Soll-Temperatur (Attribut temperature) bei feld temperature, sonst der Zustand."""
    if z.get('feld') == 'temperature':
        return (getattr(st, 'attributes', None) or {}).get('temperature')
    return st.state


def akku_ziel(dom: Any, b: Any, wert: Any) -> dict[str, Any] | None:
    """AKKU_SCHUTZ_V1: eine Entity des Hausakkus -> {dienst, feld, soll, wenn} | {} (steht schon auf dem Grundwert) | None (kein Grundwert, Art unbekannt).
    Rein."""
    if dom in GERAET_SCHALTER:
        if b not in ('on', 'off') or str(wert).lower() not in ('on', 'off'):
            return None
        return {} if str(wert).lower() == b else {'dienst': ('turn_on' if b == 'on' else 'turn_off'), 'feld': None, 'soll': b, 'wenn': str(wert).lower()}
    if dom in GERAET_ZAHL:
        bz, v = _geraet_zahl(b), _geraet_zahl(wert)
        if bz is None or v is None:
            return None
        return {} if abs(bz - v) < 1e-9 else {'dienst': 'set_value', 'feld': 'value', 'soll': bz, 'wenn': v}
    if dom in ('select', 'input_select'):
        if not isinstance(b, str) or not b or not isinstance(wert, str) or not wert:
            return None
        return {} if wert == b else {'dienst': 'select_option', 'feld': 'option', 'soll': b, 'wenn': wert}
    if dom in GERAET_SOLL and WP_SCHUTZ:   # WP_SCHUTZ_V1: die Soll-Temperatur der Waermepumpe zurueck auf ihren Grundwert
        bz, v = _geraet_zahl(b), _geraet_zahl(wert)
        if bz is None or v is None:
            return None
        return {} if abs(bz - v) < 1e-9 else {'dienst': 'set_temperature', 'feld': 'temperature', 'soll': bz, 'wenn': v}
    return None


def geraete_ziele(d: Any, juengst: Any = None, nur: Any = None) -> tuple[list[dict[str, Any]], list[str]]:
    """GERAETE_GESICHT_V1 Schutz: letzter guter Zustand d des Hauptmotors -> (Ziele fuer geraete_stellen, Saetze fuer Geraete ohne Ziel).
    Nur Geraete, deren stellt_hier ein nicht leeres {entity: wert} ist (die Werte, die die App selbst gestellt hat; ein blosses True: kein Wert
    bekannt -> nichts, der Satz sagt es); sagt die juengste Antwort (juengst, auch eine wegen des Herzschlags verworfene) mit Feld geraete fuer das
    Geraet nicht dasselbe (leer, fehlt), faellt es weg (False gewinnt). Je Wert: Schalter mit 'on' -> aus (wenn noch 'on'); Zahl -> basis (wenn
    noch der Wert). Rein, wirft nie."""
    L, _w = geraete_liste(d)
    if not L:
        return [], []
    J = geraete_liste(juengst)[0] if juengst is not None and juengst is not d else None
    ziele: list[dict[str, Any]] = []
    saetze: list[str] = []
    for i, e in L.items():
        if nur is not None and i not in nur:   # GERAETE_ALT_V1: nur die Geraete mit zu altem Stand
            continue
        if e.get('profil'):   # GERAETE_ALT_V1: ein Geraet mit Schrittfolge (WP ab Bau 1b) faellt nie unter diesen Schutz
            continue
        if not geraet_stellt(e.get('stellt_hier')):
            continue
        if J is not None and not geraet_stellt((J.get(i) or {}).get('stellt_hier')):
            continue
        name = geraet_name(e, i)
        gst = e.get('stellt_hier')
        if not isinstance(gst, dict):
            saetze.append(GERAET_T_OHNE_WERTE % name)
            continue
        eigen: list[dict[str, Any]] = []
        satz = ''
        ab_ = e.get('basis') if AKKU_SCHUTZ and isinstance(e.get('basis'), dict) else None   # AKKU_SCHUTZ_V1: Hausakku -- Grundwert je Entity
        for eid, wert in sorted(gst.items(), key=lambda x: str(x[0])):
            if ab_ is not None and WP_SCHUTZ and isinstance(eid, str) and eid.endswith('@modus'):   # MODUS_SCHUTZ_V1
                ent, b_ = eid[:-6], ab_.get(eid)
                m_ = GERAET_MODUS.get(ent.split('.')[0]) if GERAET_ENTITY.fullmatch(ent) else None
                if m_ is None or not isinstance(b_, str) or not b_ or not isinstance(wert, str) or not wert:
                    satz = GERAET_T_OHNE_BASIS % name
                elif wert != b_:
                    eigen.append({'geraet': name, 'id': i, 'entity': ent, 'domain': ent.split('.')[0], 'dienst': m_[0], 'feld': m_[1], 'soll': b_, 'wenn': wert})
                continue
            dom = eid.split('.')[0] if isinstance(eid, str) and GERAET_ENTITY.fullmatch(eid) else None
            if ab_ is not None:   # AKKU_SCHUTZ_V1: jede noch stehende eigene Entity auf ihren Grundwert (Schalter an oder aus, Zahl, Auswahl)
                z_ = akku_ziel(dom, ab_.get(eid), wert)
                if z_ is None:   # AKKU_SCHUTZ_V1 (Zweitpruefer 7): nur diese Entity bleibt -- die anderen gehen trotzdem auf ihren Grundwert
                    satz = GERAET_T_OHNE_BASIS % name
                    continue
                if z_:
                    fo_ = e.get('folgt')   # WP_LEISTUNG_V1: die vorgegebene Leistung der Waermepumpe folgt jede Minute -- von jedem Wert zurueck
                    eigen.append(dict(z_, geraet=name, id=i, entity=eid, domain=dom, **({'jeder': True} if isinstance(fo_, list) and eid in fo_ else {})))
                continue
            if dom in GERAET_SCHALTER and NORMAL_AN and e.get('normal') == 'an':   # NORMAL_AN_V1: zurueck heisst an, nie aus
                if str(wert).lower() == 'off':
                    eigen.append({'geraet': name, 'id': i, 'entity': eid, 'domain': dom, 'dienst': 'turn_on', 'feld': None, 'soll': 'on', 'wenn': 'off'})
            elif dom in GERAET_SCHALTER:
                if str(wert).lower() == 'on':
                    eigen.append({'geraet': name, 'id': i, 'entity': eid, 'domain': dom, 'dienst': 'turn_off', 'feld': None, 'soll': 'off', 'wenn': 'on'})
            elif dom in GERAET_ZAHL:
                b, v = _geraet_zahl(e.get('basis')), _geraet_zahl(wert)
                if b is None or v is None:
                    satz = GERAET_T_OHNE_BASIS % name
                    break
                eigen.append({'geraet': name, 'id': i, 'entity': eid, 'domain': dom, 'dienst': 'set_value', 'feld': 'value', 'soll': b, 'wenn': v, **({'jeder': True} if e.get('art') == 'leistung' else {})})   # LEISTUNG_V1: der Wert folgt jede Minute dem Ueberschuss, der gelesene ist schnell ueberholt -- zurueck auf 0 von jedem Wert
            elif dom in GERAET_BETRIEBSART:   # BETRIEBSART_V1: Normal-Betriebsart aus basis (der Motor liefert ihren Namen), nur wenn noch die von der App gestellte steht
                b = e.get('basis')
                if not isinstance(b, str) or not b or not isinstance(wert, str) or not wert:
                    satz = GERAET_T_OHNE_BASIS % name
                    break
                if wert != b:
                    eigen.append({'geraet': name, 'id': i, 'entity': eid, 'domain': dom, 'dienst': GERAET_BETRIEBSART[dom][0], 'feld': GERAET_BETRIEBSART[dom][1], 'soll': b, 'wenn': wert})
            else:
                satz = GERAET_T_ART % name
                break
        neu_ = e.get('angesagt') if WERT_ANGESAGT and isinstance(e.get('angesagt'), dict) else {}
        for z_ in eigen:   # WERT_ANGESAGT_V1: gleich danach wollte die App hier diesen Wert stellen -- steht er schon, ist auch er von ihr
            k_ = z_['entity'] + ('@modus' if ab_ is not None and z_.get('feld') in ('hvac_mode', 'operation_mode') else '')
            if k_ in neu_:
                z_['auch'] = neu_[k_]
        steht = e.get('steht') if isinstance(e.get('steht'), dict) else {}
        for z_ in eigen:   # STELLT_MERK_V1: unser Dienst ging hier schon durch -- noch einmal nur, wenn seitdem niemand etwas geaendert hat
            k_ = '%s|%s' % (z_['entity'], z_.get('feld'))
            if k_ in steht:
                z_['app'], z_['wenn'] = z_['wenn'], steht[k_]   # KNOPF_ZAHL_V1: app = der Wert der App, fuer den Knopf
                z_.pop('jeder', None)
        if ab_ is not None and any(z_.get('feld') == 'value' for z_ in eigen):   # KNOPF_V1: zuletzt uebernehmen
            eigen += [{'geraet': name, 'id': i, 'entity': k_, 'domain': k_.split('.')[0], 'dienst': 'press', 'feld': None, 'soll': None, 'wenn': None}
                      for k_ in (e.get('knopf') if isinstance(e.get('knopf'), list) else []) if isinstance(k_, str) and GERAET_ENTITY.fullmatch(k_) and k_.split('.')[0] in GERAET_KNOPF]
        if satz:
            saetze.append(satz)
            if ab_ is not None:   # AKKU_SCHUTZ_V1: der Rest des Hausakkus geht trotzdem zurueck
                ziele += eigen
        elif eigen:
            ziele += eigen
        else:
            saetze.append(GERAET_T_SCHON % name)
    return ziele, saetze


def geraete_saetze(ziele: list[dict[str, Any]], erg: list[dict[str, Any]]) -> list[str]:
    """GERAETE_GESICHT_V1: Ziele und Ergebnisse von geraete_stellen (gleiche Reihenfolge) -> ein Satz je Geraet, ohne Kennung (nur der Name)."""
    aus: list[str] = []
    for i in dict.fromkeys(z.get('id') for z in ziele):
        paare = [(z, e) for z, e in zip(ziele, erg) if z.get('id') == i]
        name = paare[0][0].get('geraet') or str(i)
        wie = [e.get('wie') for _z, e in paare]
        fehl = [e for _z, e in paare if e.get('wie') == 'fehler']
        if fehl:
            aus.append(GERAET_T_FEHL % (name, str(fehl[0].get('ist'))[:80]))
        elif all(w == 'schon' for w in wie):
            aus.append(GERAET_T_SCHON % name)
        elif 'hand' in wie:
            aus.append(GERAET_T_TEIL % name if 'gestellt' in wie else GERAET_T_HAND % name)
        else:
            zahl = sorted((z for z, _e in paare if z.get('feld') is not None), key=lambda z: isinstance(z.get('soll'), str))   # eine Zahl vor einem Wort
            an = [z for z, _e in paare if z.get('dienst') == 'turn_on']   # NORMAL_AN_V1
            aus.append(GERAET_T_GRUND % (name, zahl[0]['soll'] if isinstance(zahl[0]['soll'], str) else '%g' % zahl[0]['soll']) if zahl else (GERAET_T_AN % name if an else GERAET_T_AUS % name))
    return aus
# ---- GERAETE_GESICHT_V1 Ende rein ----------------------------------------------------------------------------------------------------------------


def putz_wahl(eintraege: list[tuple[str, str]], ids: set[str] | None, jetzt: float, merk: dict[str, float],
              sofort: dict[str, float], karenz_s: float = PUTZ_KARENZ_S) -> tuple[list[str], dict[str, float], dict[str, float]]:
    """REGISTRY_PUTZ_V1 (rein): eintraege [(entity_id, unique_id)] dieses Eintrags und dieser Plattform; ids = die Geraete im Zustand des Motors oder
    None (keine gueltigen Motordaten); merk {unique_id: seit wann fehlend}; sofort {id: bis} nach dem eigenen Entfernen.
    -> (entity_ids zum Entfernen, merk neu, sofort neu). Ohne ids: nichts, die Karenz beginnt neu. Eine unique_id ausserhalb PUTZ_UID nie."""
    s2 = {g: b for g, b in (sofort or {}).items() if b > jetzt}
    if ids is None:
        return [], {}, s2
    weg: list[str] = []
    m2: dict[str, float] = {}
    for eid, uid in eintraege:
        m = PUTZ_UID.fullmatch(uid or '')
        if m is None:
            continue
        gid = m.group(2)
        if gid in ids:
            continue
        seit = (merk or {}).get(uid, jetzt)
        if gid in s2 or jetzt - seit >= karenz_s:
            weg.append(eid)
        else:
            m2[uid] = seit
    return weg, m2, s2


def putz_wege(eintraege: list[tuple[str, str]], k: Any, jetzt: float) -> tuple[list[str], dict[str, float]]:
    """NACH_PLAN_ECHT_V1: die Sensoren '<Name> nach Plan' (unique_id motor_nach_plan_<stellweg>), deren Stellweg hier seit der Karenz niemand stellt.
    -> (entity_ids zum Entfernen, merk neu). Ohne gueltige Motordaten (still, Standort unlesbar, ein Overlay, das
    gerade nicht gilt): nichts, die Karenz beginnt neu. Das Feld geraete zaehlt hier nicht: es fehlt im Haus ohne Geraete."""
    weg: list[str] = []
    m2: dict[str, float] = {}
    d = getattr(k, 'data', None)
    sl = d.get('standort_lage') if isinstance(d, dict) else None
    if isinstance(sl, dict) and sl.get('overlay') is True and sl.get('angewandt') is not True:
        return weg, m2
    for eid, uid in eintraege:
        if not (uid or '').startswith('motor_nach_plan_') or steller_am_haus(k, uid[len('motor_nach_plan_'):]) is not False:
            continue
        seit = k.putz_wege.get(uid, jetzt)
        if jetzt - seit >= PUTZ_KARENZ_S:
            weg.append(eid)
        else:
            m2[uid] = seit
    return weg, m2


def putz_ids(k: Any) -> set[str] | None:
    """REGISTRY_PUTZ_V1: die ids der Geraete im Zustand des Hauptmotors, oder None, wenn die Daten nicht gueltig sind (Abfrage gescheitert, kein Feld
    geraete, eine verworfene id, ein Overlay, das gerade nicht gilt)."""
    if not getattr(k, 'last_update_success', False) or not isinstance(getattr(k, 'data', None), dict):
        return None
    L, weg = geraete_liste(k.data)
    if L is None or weg:
        return None
    sl = k.data.get('standort_lage')
    if isinstance(sl, dict) and sl.get('overlay') is True and sl.get('angewandt') is not True:
        return None
    return set(fenster_liste(k.data)[0] or ())   # EVCC_FENSTER_V1: das Fenster der Waermepumpe ueber evcc bleibt


def putz_lauf(hass: HomeAssistant, entry: ConfigEntry, k: Any) -> list[str]:
    """REGISTRY_PUTZ_V1: Hoerer am Koordinator (im Event-Loop) -- die Eintraege ohne Geraet aus der Registry. -> entfernte entity_ids. Wirft nie."""
    if not REGISTRY_PUTZ:
        return []
    try:
        from homeassistant.helpers import entity_registry as er
        reg = er.async_get(hass)
        E = [(e.entity_id, e.unique_id) for e in er.async_entries_for_config_entry(reg, entry.entry_id) if e.platform == DOMAIN]
        weg, k.putz_merk, k.putz_sofort = putz_wahl(E, putz_ids(k), time.time(), k.putz_merk, k.putz_sofort, karenz_s=PUTZ_KARENZ_S)
        w2, k.putz_wege = putz_wege(E, k, time.time())
        weg += w2
        for eid in weg:
            reg.async_remove(eid)
        if weg:
            LOGGER.info('Gesicht: %d Eintr\u00e4ge ohne Ger\u00e4t aus der Registry entfernt (%s)', len(weg), ', '.join(weg)[:400])
        return weg
    except Exception as x:   # noqa: BLE001 -- ein Fehler beim Raeumen kostet nie den Koordinator
        LOGGER.error('Gesicht: Registry-Putz gescheitert -- %s: %s', type(x).__name__, str(x)[:160])
        return []


async def putz_nach_entfernen(hass: HomeAssistant, entry: ConfigEntry, gid: str) -> None:
    """REGISTRY_PUTZ_V1: nach dem eigenen Entfernen (Antwort ok): die id sofort raeumen, sobald der Motor sie nicht mehr nennt (Abfrage jetzt)."""
    if not REGISTRY_PUTZ or not isinstance(gid, str) or not GERAET_ID.fullmatch(gid):
        return
    k = (hass.data.get(DOMAIN) or {}).get(entry.entry_id)
    if k is None:
        return
    k.putz_sofort = dict(getattr(k, 'putz_sofort', None) or {}, **{gid: time.time() + PUTZ_SOFORT_S})
    await k.async_refresh()   # der Hoerer putz_lauf laeuft mit dieser Abfrage


# ---- PROFIL_SCHUTZ_V1 rein (GESICHT_V17, Bau 1b, WP_GERAET Abschnitt 6) ---------------------------------------------------------------------------
# Nur reine Funktionen (integration_gate fuehrt den Block an Lagen aus). Quelle: zustand.geraete (MOTOR_V14: profil, steller, scharf, alter_s, ha_regel,
# platzhalter) und der Katalog der Integration (geraete_profile.<profil>.halten.aus). zst = {entity: {state, seit}} (seit = last_changed als Epoche).
PROFIL_TAKT_S = 300     # alle 5 min halten.aus, solange der Ausloeser steht (der Heartbeat der Automation lief je 5 min)
PROFIL_ABSTAND_S = 5    # Abstand zwischen zwei Diensten (wie die Pausen der Folge)
PROFIL_DIENSTE = (('switch', 'turn_off'), ('number', 'set_value'), ('input_number', 'set_value'), ('select', 'select_option'))   # nie ein
PROFIL_FELD = {'set_value': 'value', 'select_option': 'option'}
PROFIL_MELDUNG = 'persistent_notification.'
PROFIL_PH = re.compile(r'\$(fremd_aus|kontakt(?::[a-z0-9_]+)?|rolle:[a-z0-9_]+\.[a-z0-9_]+)')
PROFIL_OPS = ('==', '!=', '<', '<=', '>', '>=', 'in', 'nicht_in')
PROFIL_T_RUHE = '%s: Ruhe gehalten (%s)'
PROFIL_T_NICHTS = '%s: schon in Ruhe'
PROFIL_T_FREMD = '%s: nicht gestellt -- die HA-Regel ist an'
PROFIL_T_KAPUTT = '%s: nicht gestellt -- %s'


def profil_kandidaten(d: Any) -> dict[str, dict[str, Any]]:
    """PROFIL_SCHUTZ_V1: zustand -> {id: eintrag} der Geraete mit profil (Text), Steller ha_profil und scharf true. Rein, wirft nie."""
    L, _w = geraete_liste(d)
    return {i: e for i, e in (L or {}).items() if isinstance(e.get('profil'), str) and e['profil'] and e.get('steller') == 'ha_profil' and e.get('scharf') is True}


def profil_veraltet(d: Any) -> list[str]:
    """PROFIL_SCHUTZ_V1: die Kandidaten, deren Kanal aelter als GERAET_ALT_SCHUTZ_S ist (der Treiber steht, der Motor lebt)."""
    out = []
    for i, e in profil_kandidaten(d).items():
        a = e.get('alter_s')
        if not isinstance(a, bool) and isinstance(a, (int, float)) and a > GERAET_ALT_SCHUTZ_S:
            out.append(i)
    return out


def profil_faellig(letzt: Any, jetzt: float) -> bool:
    """PROFIL_SCHUTZ_V1: wieder dran? (noch nie oder seit PROFIL_TAKT_S)"""
    return letzt is None or jetzt - letzt >= PROFIL_TAKT_S


def _profil_ph(x: Any, ph: dict[str, str], fehlt: list[str], text: bool = False) -> Any:
    if isinstance(x, str):
        if text:
            return PROFIL_PH.sub(lambda m: ph.get(m.group(0), m.group(0)), x)
        if x.startswith('$'):
            if x not in ph:
                fehlt.append(x)
                return x
            return ph[x]
        return x
    if isinstance(x, dict):
        return {k: _profil_ph(v, ph, fehlt, text) for k, v in x.items()}
    return x


def profil_folge(katalog: Any, e: Any) -> tuple[list[dict[str, Any]] | None, str]:
    """PROFIL_SCHUTZ_V1: Katalog der Integration und Eintrag -> (die Schritte von halten.aus, aufgeloest; None mit Grund). Ein Schritt: {domain, dienst,
    entity, wert, bedingungen, art}. Meldungen fallen weg; ein anderer Dienst als PROFIL_DIENSTE, eine Liste als entity, ein fehlender Platzhalter ->
    None (nichts, nie halb). Rein, wirft nie."""
    try:
        P = ((katalog or {}).get('geraete_profile') or {}).get(e.get('profil'))
        L = (P.get('halten') or {}).get('aus') if isinstance(P, dict) else None
        if not isinstance(L, list):
            return None, 'Profil %s nicht im Katalog' % str(e.get('profil'))[:40]
        ph = e.get('platzhalter')
        if not isinstance(ph, dict) or not all(isinstance(k, str) and isinstance(v, str) and GERAET_ENTITY.fullmatch(v) for k, v in ph.items()):
            return None, 'der Motor nannte die Entities nicht'
        out: list[dict[str, Any]] = []
        for s in L:
            d_ = s.get('dienst') if isinstance(s, dict) else None
            if not isinstance(d_, str) or d_.startswith(PROFIL_MELDUNG):
                continue
            dom, _p, dn = d_.partition('.')
            if (dom, dn) not in PROFIL_DIENSTE:
                return None, 'Dienst %s im Profil' % d_[:40]
            fehlt: list[str] = []
            ent = _profil_ph(s.get('entity'), ph, fehlt)
            nw = s.get('nur_wenn') if isinstance(s.get('nur_wenn'), dict) else {}
            art = 'eine' if 'eine' in nw else 'alle'
            B = [_profil_ph(b, ph, fehlt) for b in (nw.get(art) or []) if isinstance(b, dict)]
            if fehlt or '$fremd_aus' in json.dumps(B) or not isinstance(ent, str) or not GERAET_ENTITY.fullmatch(ent) or ent.split('.')[0] != dom:
                return None, 'Profil nicht aufloesbar (%s)' % ', '.join(fehlt or [str(ent)[:40]])
            feld = PROFIL_FELD.get(dn)
            if feld and 'wert' not in s:
                return None, 'Schritt ohne Wert'
            out.append({'domain': dom, 'dienst': dn, 'entity': ent, 'feld': feld, 'wert': s.get('wert') if feld else None, 'bedingungen': B, 'art': art})
        return out, ''
    except Exception as x:   # noqa: BLE001 -- nie halb
        return None, 'Profil unlesbar (%s)' % type(x).__name__


def _profil_zahl(x: Any) -> float | None:
    if isinstance(x, bool):
        return None
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if v == v and abs(v) < 1e12 else None


def profil_bedingung(b: dict[str, Any], zst: dict[str, Any], jetzt: float) -> bool:
    """PROFIL_SCHUTZ_V1: eine Bedingung (GERAET_V1 Abschnitt 2.6: op, wert, seit_min, unlesbar) an zst -> wahr/falsch. Unlesbar (fehlt, unavailable,
    unknown, seit unbekannt bei seit_min) -> das Feld unlesbar (wahr|falsch, sonst falsch). Vergleich numerisch, wenn beide Zahlen sind, sonst Text."""
    u = b.get('unlesbar') == 'wahr'
    z = zst.get(b.get('entity')) if isinstance(b.get('entity'), str) else None
    st = z.get('state') if isinstance(z, dict) else None
    if not isinstance(st, str) or st in ('unavailable', 'unknown', ''):
        return u
    op, w = b.get('op'), b.get('wert')
    if op not in PROFIL_OPS:
        return u
    if op in ('in', 'nicht_in'):
        L = [str(x).lower() for x in (w if isinstance(w, list) else [])]
        r = (st.lower() in L) == (op == 'in')
    else:
        a, c = _profil_zahl(st), _profil_zahl(w)
        if a is not None and c is not None:
            r = {'==': a == c, '!=': a != c, '<': a < c, '<=': a <= c, '>': a > c, '>=': a >= c}[op]
        elif op in ('==', '!='):
            r = (st.lower() == str(w).lower()) == (op == '==')
        else:
            return u
    if r and b.get('seit_min') is not None:
        seit = z.get('seit')
        if isinstance(seit, bool) or not isinstance(seit, (int, float)):
            return u
        r = jetzt - seit >= float(b['seit_min']) * 60
    return r


def profil_plan(s: dict[str, Any], zst: dict[str, Any], jetzt: float) -> tuple[dict[str, Any] | None, str]:
    """PROFIL_SCHUTZ_V1: Schritt + Zustaende -> (daten fuer den Dienst | None, Grund). nur_wenn nicht erfuellt -> None; nie ein Dienst ausserhalb PROFIL_DIENSTE."""
    if (s.get('domain'), s.get('dienst')) not in PROFIL_DIENSTE or str(s.get('entity')).split('.')[0] != s.get('domain'):
        return None, 'Dienst nicht erlaubt'
    B = s.get('bedingungen') or []
    if B:
        r = [profil_bedingung(b, zst, jetzt) for b in B]
        if not (any(r) if s.get('art') == 'eine' else all(r)):
            return None, 'nicht noetig'
    d = {'entity_id': s['entity']}
    if s.get('feld'):
        d[s['feld']] = s.get('wert')
    return d, ''


def profil_regel_aus(ha_regel: Any, zst: dict[str, Any]) -> bool:
    """PROFIL_SCHUTZ_V1: jede ha_regel steht auf off (eine leere Liste, eine fehlende oder unlesbare Automation: nein -- dann stellt die Integration nichts)."""
    L = [a for a in ha_regel if isinstance(a, str)] if isinstance(ha_regel, list) else []
    return bool(L) and len(L) == len(ha_regel) and all(isinstance(zst.get(a), dict) and zst[a].get('state') == 'off' for a in L)


def profil_satz(name: str, erg: list[dict[str, Any]]) -> str:
    """PROFIL_SCHUTZ_V1: Ergebnisse von profil_halten -> ein Satz ohne Kennung"""
    if any(e.get('wie') == 'fremd' for e in erg):
        return PROFIL_T_FREMD % name
    f = [e for e in erg if e.get('wie') == 'fehler']
    g = [e for e in erg if e.get('wie') == 'gestellt']
    if f:
        return PROFIL_T_KAPUTT % (name, str(f[0].get('ist'))[:80])
    if g:
        return PROFIL_T_RUHE % (name, '%d %s' % (len(g), 'Wert' if len(g) == 1 else 'Werte'))
    return PROFIL_T_NICHTS % name
PROFIL_MERK_FELDER = ('id', 'name', 'profil', 'steller', 'scharf', 'ha_regel', 'platzhalter')   # PROFIL_MERK_V1: nur, was halten.aus braucht
PROFIL_T_GEMERKT = '%s (gemerkter Stand)'


def profil_merk(d: Any) -> dict[str, Any]:
    """PROFIL_MERK_V1: zustand -> {geraete: {stellweg: {PROFIL_MERK_FELDER}}} genau der Kandidaten von profil_kandidaten -- der Merk-Stand. Rein, wirft nie."""
    out: dict[str, Any] = {}
    for _i, e in profil_kandidaten(d).items():
        sw = e.get('stellweg')
        if isinstance(sw, str) and sw:
            out[sw] = {k: e[k] for k in PROFIL_MERK_FELDER if k in e}
    return {'geraete': out}


def profil_geladen(x: Any) -> dict[str, Any]:
    """PROFIL_MERK_V1: gelesener Merk-Stand -> derselbe, wenn jeder Eintrag ein Kandidat mit gueltiger Kennung ist und nur PROFIL_MERK_FELDER traegt;
    jede andere Form -> leer (dann schuetzt nach einem HA-Start nichts aus dem Merk-Stand -- wie V17). Rein, wirft nie."""
    g = x.get('geraete') if isinstance(x, dict) else None
    if not isinstance(g, dict) or not all(isinstance(e, dict) and set(e) <= set(PROFIL_MERK_FELDER) for e in g.values()):
        g = {}
    k = profil_kandidaten({'geraete': g})
    ev, st = evcc_geladen(x), geraete_geladen(x)   # EVCC_MERK_V1, STELLT_MERK_V1: ein kaputter Teil nimmt den anderen nicht mit
    fe = fertig_merk(fertig_geladen(x))
    return dict({'geraete': dict(g) if len(k) == len(g) else {}}, **({'evcc': ev} if ev else {}), **({'stellt': st} if st else {}), **({'stellt_fertig': fe} if fe else {}))


def profil_quelle(data: Any, gemerkt: Any) -> tuple[dict[str, Any], bool]:
    """PROFIL_MERK_V1: der Zustand fuer den Schutz -> (zustand, gemerkt?). Der letzte gute des Motors gewinnt; ohne ihn (seit dem HA-Start nie eine gute
    Antwort) der gemerkte Stand. Rein."""
    if isinstance(data, dict):
        return data, False
    return profil_geladen(gemerkt), True
# EVCC_MERK_V1 (22.12.2026, BAU_65 Grenzen): schwieg die App und startete dann Home Assistant neu, wusste der Waechter nicht mehr, was die App in evcc gestellt hatte: ein "Schnell" am
# Waerme-Ladepunkt lief weiter, und der Rahmen blieb stehen. Im selben Merk-Stand liegt jetzt, was der Waechter dafuer braucht, dazu fertig (evcc stand schon richtig, oder der Mensch
# fuehrt): auch ueber einen Neustart wird ein Lauf nur einmal zurueckgenommen. Nur am Hauptmotor. Aeltere Fassungen lesen das Feld nicht. Rueckweg: EVCC_MERK = False.
EVCC_MERK = True
EVCC_MERK_S = 24 * 3600
EVCC_MERK_FELDER = {'evcc_waerme': ('url', 'nr', 'wir', 'seit'), 'evcc_rahmen': ('url', 'wir', 'seit')}


def evcc_merk(d: Any, waerme: Any, rahmen: Any) -> dict[str, Any]:
    """EVCC_MERK_V1: zustand und die beiden Laeufe des Waechters -> {evcc_waerme|evcc_rahmen: {stellweg: {EVCC_MERK_FELDER, fertig}}}, nur wo die App etwas gestellt hat. Rein."""
    out: dict[str, Any] = {}
    for feld, stand in (('evcc_waerme', waerme), ('evcc_rahmen', rahmen)):
        q = d.get(feld) if EVCC_MERK and isinstance(d, dict) else None
        for sw, e in (q.items() if isinstance(q, dict) else ()):
            if not isinstance(e, dict) or 'wir' not in e or e['wir'] is False:
                continue
            s = (stand or {}).get(sw)
            n = {k: e[k] for k in EVCC_MERK_FELDER[feld] if k in e}
            if isinstance(s, dict) and s.get('fertig') is True and s.get('k') == [sw, e.get('seit')]:
                n['fertig'] = True
            out.setdefault(feld, {})[sw] = n
    return out


def evcc_geladen(x: Any) -> dict[str, Any]:
    """EVCC_MERK_V1: gelesener Merk-Stand -> sein Teil evcc; jede andere Form -> leer (Adresse und Werte prueft vor jedem Senden waerme_ziele bzw. rahmen_ziele). Rein, wirft nie."""
    ev = x.get('evcc') if EVCC_MERK and isinstance(x, dict) else None
    ok = isinstance(ev, dict) and all(f in EVCC_MERK_FELDER and isinstance(q, dict) and all(
        isinstance(sw, str) and isinstance(e, dict) and 'wir' in e and set(e) <= set(EVCC_MERK_FELDER[f]) | {'fertig'} for sw, e in q.items()) for f, q in ev.items())
    return dict(ev) if ok else {}


def evcc_quelle(data: Any, gemerkt: Any, jetzt: float) -> Any:
    """EVCC_MERK_V1: der letzte gute Zustand des Motors gewinnt; ohne ihn (seit dem HA-Start nie eine gute Antwort) der gemerkte Teil. Ein gemerktes "Schnell" am
    Waerme-Ladepunkt gilt hoechstens EVCC_MERK_S ab seinem Beginn: lag Home Assistant laenger still, kann es laengst das eines Menschen sein (beim Rahmen entscheidet der Wertvergleich). Rein."""
    if isinstance(data, dict):
        return data
    ev = evcc_geladen(gemerkt)
    w = {sw: e for sw, e in (ev.get('evcc_waerme') or {}).items() if isinstance(e.get('seit'), (int, float)) and 0 <= jetzt - e['seit'] <= EVCC_MERK_S}
    return dict({f: q for f, q in ev.items() if f != 'evcc_waerme'}, **({'evcc_waerme': w} if w else {}))


def evcc_stand(gemerkt: Any, feld: str) -> dict[str, Any]:
    """EVCC_MERK_V1: die vor dem Neustart fertigen Laeufe -> Anfangsstand fuer waerme_faellig bzw. rahmen_faellig. Rein."""
    return {sw: {'k': [sw, e.get('seit')], 'fertig': True, 't': None} for sw, e in (evcc_geladen(gemerkt).get(feld) or {}).items() if e.get('fertig') is True}
# STELLT_MERK_V1 (23.12.2026, Zweitpruefer Paket 45 B1): schwieg die App und startete dann Home Assistant neu, blieb stehen, was sie an Akku, Waermepumpe, Thermostat oder Schalter gestellt
# hatte. Im selben Merk-Stand liegt jetzt je Geraet, was geraete_ziele dafuer braucht. Dazu: was beim Zurueckstellen nicht erreichbar war, kommt alle PROFIL_TAKT_S wieder dran, bis es
# sitzt; was erledigt ist (gestellt, stand schon, der Mensch fuehrt), nie wieder -- auch nicht nach einem Neustart. Aeltere Fassungen lesen das Feld nicht. Rueckweg: STELLT_MERK = False.
STELLT_MERK = True
STELLT_MERK_FELDER = ('id', 'name', 'stellt_hier', 'basis', 'folgt', 'knopf', 'normal', 'art', 'steht', 'angesagt')   # steht: {entity|feld: was nach unserem Dienst dort stand}
STELLT_MODUS = ('hvac_mode', 'operation_mode')


def geraete_merk(d: Any, gemerkt: Any) -> dict[str, Any]:
    """STELLT_MERK_V1: zustand -> {stellweg: {STELLT_MERK_FELDER}} der Geraete, an denen Werte der App stehen (ohne Schrittfolge: die merkt profil_merk). Ein Wert, der jede Minute folgt
    und von jedem Stand zurueckgeht, behaelt den zuerst gemerkten -- sonst schriebe er den Speicher jede Minute neu. Rein, wirft nie."""
    out: dict[str, Any] = {}
    alt = geraete_geladen(gemerkt)
    for e in (geraete_liste(d)[0] or {}).values() if STELLT_MERK else ():
        sh, sw, b = e.get('stellt_hier'), e['stellweg'], e.get('basis')
        if e.get('profil') or not isinstance(sh, dict) or not sh or not isinstance(sw, str):
            continue
        a = alt.get(sw) or {}
        ash = a.get('stellt_hier') if a.get('id') == e.get('id') else None
        fo = e.get('folgt') if isinstance(e.get('folgt'), list) else []
        w = {k: (ash[k] if (k in fo or e.get('art') == 'leistung') and isinstance(ash, dict) and k in ash and ash[k] != (b.get(k) if isinstance(b, dict) else b) else v) for k, v in sh.items()}
        out[sw] = dict({k: e[k] for k in STELLT_MERK_FELDER if k in e}, stellt_hier=w)
    return out


def geraete_geladen(x: Any) -> dict[str, Any]:
    """STELLT_MERK_V1: gelesener Merk-Stand -> sein Teil stellt; jede andere Form -> leer (Ziele und Dienste prueft geraete_ziele bzw. geraete_stellen). Rein, wirft nie."""
    st = x.get('stellt') if STELLT_MERK and isinstance(x, dict) else None
    ok = isinstance(st, dict) and all(isinstance(e, dict) and set(e) <= set(STELLT_MERK_FELDER) and isinstance(e.get('stellt_hier'), dict) for e in st.values())
    return dict(st) if ok else {}


def geraete_quelle(data: Any, gemerkt: Any, fertig: Any, steht: Any = None) -> Any:
    """STELLT_MERK_V1: der letzte gute Zustand des Motors, ohne ihn (seit dem HA-Start nie eine gute Antwort) der gemerkte -- ohne die Werte, die in diesem Ausfall schon erledigt sind
    (fertig: {id: {(entity, feld)}}). steht {id: {entity|feld: wert}}: dort ging unser Dienst schon durch; weiter nur, solange noch steht, was danach dort stand. Rein."""
    d = data if isinstance(data, dict) else {'geraete': geraete_geladen(gemerkt)}
    if not STELLT_MERK or not (fertig or steht) or not isinstance(d.get('geraete'), dict):
        return d
    aus = {}
    for sw, e in d['geraete'].items():
        i = e.get('id') if isinstance(e, dict) and isinstance(e.get('id'), str) else None
        F, S = (fertig or {}).get(i), (steht or {}).get(i)
        if S:
            e = dict(e, steht=dict(e.get('steht') or {}, **S))
        if F and isinstance(e.get('stellt_hier'), dict):
            je = isinstance(e.get('basis'), dict)   # Hausakku, Waermepumpe: eine Entity kann zwei Werte tragen (Soll-Temperatur und @modus)
            weg = {(n + '@modus' if je and f in STELLT_MODUS else n) for n, f in F}
            e = dict(e, stellt_hier={k: v for k, v in e['stellt_hier'].items() if k not in weg})
        aus[sw] = e
    return dict(d, geraete=aus)


def geraete_fertig(fertig: dict[str, set[Any]], ziele: list[dict[str, Any]], erg: list[dict[str, Any]]) -> bool:
    """STELLT_MERK_V1: traegt die erledigten Ziele in fertig ein -> alles erledigt? Ging der Knopf eines Geraets nicht, bleiben seine Zahlen offen (er uebernimmt sie) --
    ausser der Mensch fuehrt sie. Rein bis auf fertig."""
    ohne = {z.get('id') for z, e in zip(ziele, erg) if z.get('dienst') == 'press' and e.get('wie') == 'fehler'}
    for z, e in zip(ziele, erg):
        if e.get('wie') != 'fehler' and z.get('dienst') != 'press' and not (z.get('id') in ohne and z.get('feld') == 'value' and e.get('wie') != 'hand'):
            fertig.setdefault(z['id'], set()).add((z['entity'], z.get('feld')))
    return all(e.get('wie') != 'fehler' for e in erg)


def geraet_da(st: Any) -> bool:
    """STELLT_MERK_V1: meldet die Entity gerade einen Wert? Rein."""
    return st is not None and st.state not in ('unavailable', 'unknown')


def geraete_steht(steht: dict[str, dict[str, Any]], ziele: list[dict[str, Any]], erg: list[dict[str, Any]]) -> None:
    """STELLT_MERK_V1: merkt je Ziel, was nach unserem Dienst dort stand (rundet das Geraet oder meldet es spaet, gilt das Ziel als offen). Rein bis auf steht."""
    for z, e in zip(ziele, erg):
        if e.get('steht') is not None:
            steht.setdefault(z['id'], {})['%s|%s' % (z['entity'], z.get('feld'))] = e['steht']


def fertig_geladen(x: Any) -> dict[str, set[Any]]:
    """STELLT_MERK_V1: aus dem gelesenen Merk-Stand, was schon erledigt war: {id: {(entity, feld)}}; jede andere Form -> leer. Rein, wirft nie."""
    f = x.get('stellt_fertig') if STELLT_MERK and isinstance(x, dict) else None
    ok = isinstance(f, dict) and all(isinstance(i, str) and isinstance(L, list) and all(
        isinstance(p, (list, tuple)) and len(p) == 2 and isinstance(p[0], str) and (p[1] is None or isinstance(p[1], str)) for p in L) for i, L in f.items())
    return {i: {(p[0], p[1]) for p in L} for i, L in f.items() if L} if ok else {}


def fertig_merk(fertig: dict[str, set[Any]]) -> dict[str, Any]:
    """STELLT_MERK_V1: fertig -> die Form im Merk-Stand (sortiert, damit nur eine Aenderung schreibt). Rein."""
    return {i: sorted(([n, f] for n, f in F), key=str) for i, F in sorted(fertig.items()) if F}


def geraete_dazu(alt: Any, ziele: list[dict[str, Any]], erg: list[dict[str, Any]]) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    """STELLT_MERK_V1: die Paare (Ziel, Ergebnis) des Ausfalls, ein neuer Versuch ersetzt seinen alten. Rein."""
    def k(z: dict[str, Any]) -> tuple[Any, ...]:
        return z.get('id'), z.get('entity'), z.get('dienst')
    neu = {k(z): (z, e) for z, e in zip(ziele, erg)}
    return [neu.pop(k(p[0]), p) for p in alt] + list(neu.values())


def knopf_darf(ziel: dict[str, Any], ziele: list[dict[str, Any]], erg: list[dict[str, Any]]) -> bool:
    """KNOPF_ZAHL_V1 (Zweitpruefer 6 C1): der Knopf uebernimmt, was gerade in den Zahlen steht. Ging eine Zahl dieses Geraets in diesem Durchgang nicht (nicht erreichbar,
    Dienst gescheitert, zeigt weiter den Wert der App), uebernaehme er den alten Wert der App noch einmal -> nein. Zeigt sie einen neuen Wert (das Geraet rundet): ja,
    sonst kaeme der Grundwert nie an. Rein."""
    return not any(z.get('id') == ziel.get('id') and z.get('feld') == 'value' and e.get('wie') == 'fehler' and (e.get('steht') is None or _gleich(e['steht'], z.get('app', z.get('wenn'))) or ('auch' in z and _gleich(e['steht'], z['auch'])))
                   for z, e in zip(ziele, erg))


# STELLT_RUHE_V1 (23.12.2026, Zweitpruefer 6 C2): nimmt ein Geraet den Dienst an und zeigt STELLT_RUHE_N Mal hintereinander denselben anderen Wert, geht der Dienst nur noch
# alle STELLT_RUHE_S hinaus, sonst waeren es 288 am Tag. Gelesen wird weiter alle fuenf Minuten: Grundwert erreicht oder der Mensch stellt -> erledigt. Nicht erreichbar zaehlt nie.
STELLT_RUHE_N = 12
STELLT_RUHE_S = 3600


def geraete_ruhe(ruhe: dict[str, dict[Any, Any]], ziele: list[dict[str, Any]], jetzt: float) -> list[dict[str, Any]]:
    """STELLT_RUHE_V1: ruhe {id: {(entity, feld): (wert, wie oft, zuletzt)}} -> die Ziele, dazu ruht True, wo gerade kein Dienst hinausgeht. Ein Knopf ruht mit seinen Zahlen,
    wenn er beim letzten Mal ging. Rein."""
    def still(z: dict[str, Any]) -> bool:
        r = (ruhe.get(z['id']) or {}).get((z['entity'], z.get('feld')))
        return r is not None and (z.get('dienst') == 'press' or (r[1] >= STELLT_RUHE_N and jetzt - r[2] < STELLT_RUHE_S))
    return [dict(z, ruht=True) if still(z) else z for z in ziele]


def geraete_zaehlen(ruhe: dict[str, dict[Any, Any]], ziele: list[dict[str, Any]], erg: list[dict[str, Any]], jetzt: float) -> None:
    """STELLT_RUHE_V1: zaehlt je Ziel gleiche Ergebnisse hintereinander; jedes andere (auch: nicht erreichbar) faengt neu an. Rein bis auf ruhe."""
    for z, e in zip(ziele, erg):
        if e.get('ruht'):
            continue
        k, r = (z['entity'], z.get('feld')), ruhe.setdefault(z['id'], {})
        w = 'gedrueckt' if z.get('dienst') == 'press' and e.get('ok') else e.get('steht') if e.get('wie') == 'fehler' else None
        alt = r.pop(k, None)
        if w is not None:
            r[k] = (w, alt[1] + 1 if alt and _gleich(w, alt[0]) else 1, jetzt)
# ---- PROFIL_SCHUTZ_V1 Ende rein ------------------------------------------------------------------------------------------------------------------
GERAET_DIENSTE = (('switch', 'turn_off'), ('input_boolean', 'turn_off'), ('number', 'set_value'), ('input_number', 'set_value'),
                  ('select', 'select_option'), ('input_select', 'select_option'), ('water_heater', 'set_operation_mode'))   # GERAETE_GESICHT_V1: die einzigen Dienste fuer Geraete (V24 BETRIEBSART_V1: Auswahl auf die Normal-Betriebsart)
GERAET_DIENSTE_SOLL = (('climate', 'set_temperature'), ('water_heater', 'set_temperature'))   # WP_SCHUTZ_V1: nur mit feld temperature (Ziel aus akku_ziel)
GERAET_DIENSTE_MODUS = (('climate', 'set_hvac_mode', 'hvac_mode'),)   # MODUS_SCHUTZ_V1 (water_heater.set_operation_mode steht oben)
GERAET_DIENSTE_KNOPF = (('button', 'press'), ('input_button', 'press'))   # KNOPF_V1
GERAET_DIENSTE_AN = (('switch', 'turn_on'), ('input_boolean', 'turn_on'))   # NORMAL_AN_V1: nur fuer ein Geraet mit normal an (Ziel aus geraete_ziele)


def _katalog_lesen() -> dict[str, Any]:
    """PROFIL_SCHUTZ_V1: der Katalog der Integration (Profile) -- {} wenn unlesbar (dann stellt der Schutz nichts, der Satz sagt es)."""
    try:
        with open(KATALOG_DATEI, encoding='utf-8') as f:
            k = json.load(f)
        return k if isinstance(k, dict) else {}
    except (OSError, ValueError):
        return {}


async def geraete_stellen(hass: HomeAssistant, ziele: list[dict[str, Any]], weiter: Any = None) -> list[dict[str, Any]]:
    """GERAETE_GESICHT_V1: die zweite Stelle mit HA-Diensten -- nur die vier Dienste der Geraete, nur fuer die reinen Ziele oben; unmittelbar vor dem Dienst
    gelesen: steht schon der Grundzustand -> nichts (schon); ist der Wert nicht mehr der zuletzt von der App gestellte -> nichts (hand); danach
    zuruecklesen (bis 10 s). weiter: vor jedem Ziel gefragt, nein -> Schluss (die App spricht wieder). -> [{geraet, entity, soll, ist, ok, wie}] mit wie gestellt | schon | hand | fehler."""
    out: list[dict[str, Any]] = []
    for z in ziele:
        if weiter is not None and not weiter():   # STELLT_MERK_V1: nie zwei Schreiber
            break
        e: dict[str, Any] = {'geraet': z.get('geraet'), 'entity': z.get('entity'), 'soll': z.get('soll'), 'ist': None, 'ok': False, 'wie': 'fehler'}
        out.append(e)
        if ((z.get('domain'), z.get('dienst')) not in GERAET_DIENSTE and not (NORMAL_AN and (z.get('domain'), z.get('dienst')) in GERAET_DIENSTE_AN and z.get('soll') == 'on')
                and not (WP_SCHUTZ and (z.get('domain'), z.get('dienst'), z.get('feld')) in GERAET_DIENSTE_MODUS) and (z.get('domain'), z.get('dienst')) not in GERAET_DIENSTE_KNOPF
                and not (WP_SCHUTZ and (z.get('domain'), z.get('dienst')) in GERAET_DIENSTE_SOLL and z.get('feld') == 'temperature')) \
                or str(z.get('entity')).split('.')[0] != z.get('domain'):
            e['ist'] = 'Dienst nicht erlaubt'
            continue
        st = hass.states.get(z['entity'])
        knopf = z.get('dienst') == 'press'   # KNOPF_V1: 'unknown' heisst nie gedrueckt; er hat keinen Wert zum Nachlesen
        if st is None or st.state == 'unavailable' or (st.state == 'unknown' and not knopf):
            e['ist'] = 'nicht erreichbar'
            continue
        if knopf and not knopf_darf(z, ziele, out):   # KNOPF_ZAHL_V1: bleibt offen, bis die Zahl sitzt
            e['ist'] = 'wartet auf seine Zahl'
            continue
        if knopf and z.get('ruht') and all(r.get('ruht') for y, r in zip(ziele, out) if y.get('id') == z.get('id') and y.get('feld') == 'value'):   # STELLT_RUHE_V1: gedrueckt, und keine Zahl ging neu hinaus
            e['ok'], e['wie'], e['ruht'] = True, 'schon', True
            continue
        e['ist'] = geraet_ist(st, z)   # WP_SCHUTZ_V1: bei feld temperature die Soll-Temperatur, sonst der Zustand
        if not knopf and _gleich(e['ist'], z['soll']):
            e['ok'], e['wie'] = True, 'schon'
            continue
        if not knopf and z.get('jeder') is not True and not _gleich(e['ist'], z.get('wenn')) and not ('auch' in z and 'app' not in z and _gleich(e['ist'], z['auch'])):   # WERT_ANGESAGT_V1 (nur beim ersten Mal, danach zaehlt, was nach unserem Dienst stand); LEISTUNG_V1: jeder; sonst Hand: der Wert ist nicht mehr der zuletzt von der App gestellte
            e['wie'] = 'hand'
            continue
        if not knopf and z.get('ruht'):   # STELLT_RUHE_V1: zeigt seit einer Stunde und laenger denselben anderen Wert
            e['steht'], e['ruht'], e['ist'] = e['ist'], True, 'zeigt danach %s' % str(e['ist'])[:40]
            continue
        daten = {'entity_id': z['entity']} if z.get('feld') is None else {'entity_id': z['entity'], z['feld']: z['soll']}
        try:
            async with asyncio.timeout(ZEIT_S):
                await hass.services.async_call(z['domain'], z['dienst'], daten, blocking=True)
        except Exception as x:   # noqa: BLE001  -- jeder Fehler steht im Ergebnis, nie still
            e['ist'] = 'nicht gestellt (%s)' % type(x).__name__
            continue
        if knopf:
            e['ok'], e['wie'] = True, 'gestellt'
            continue
        for _ in range(10):
            st = hass.states.get(z['entity'])
            e['ist'] = geraet_ist(st, z) if st is not None else None
            e['ok'] = _gleich(e['ist'], z['soll'])
            if e['ok']:
                break
            await asyncio.sleep(1)
        e['steht'] = e['ist'] if geraet_da(st) else None   # STELLT_MERK_V1: faellt das Geraet dabei aus, steht dort nichts -- sonst hielte der naechste Versuch es fuer die Hand eines Menschen
        e['wie'] = 'gestellt' if e['ok'] else 'fehler'
        if not e['ok']:
            e['ist'] = 'zeigt danach %s' % str(e['ist'])[:40]
    return out


# ---- WAERME_WAECHTER_V1 (Paket 24) rein ---------------------------------------------------------------------------------------------------------
WAERME_WAECHTER = True   # WAERME_WAECHTER_V1: schweigt die App WAERME_N_MIN oder ist der Kanal des evcc-Stellwegs aelter als WAERME_ALT_S, stellt die
# Integration einmal je Ausfall den Waerme-Ladepunkt in evcc von unserem now auf off (nur wenn dort noch now steht; ein anderer Modus bleibt).
# Damit erst darf der Treiber now senden (treiber_evcc WAERME_TOTMANN_AUSSEN). Rueckweg: sed -i 's/^WAERME_WAECHTER = True/WAERME_WAECHTER = False/' gesicht.py
# -- dann sendet die Integration nie an evcc; der Treiber muss dann ebenfalls zurueck (WAERME_TOTMANN_AUSSEN = False), sonst bleibt now ohne Totmann.
WAERME_N_MIN = 5   # Minuten Schweigen der App (kuerzer als AUSSEN_N_MIN: ein now zieht Netzstrom, das Ende eines Laufs haelt der Treiber selbst)
WAERME_ALT_S = 300   # Kanal des Stellwegs aelter: der Treiber laeuft nicht (er schreibt je Lauf, Takt 1 min)
WAERME_ZEIT_S = 10
WAERME_FRAGE = '?waechter=WAERME_WAECHTER_V1'   # WAECHTER_LAUFZEIT_V1: so sieht der Motor (und ueber ihn der evcc-Treiber), dass dieser Waechter laeuft
WAERME_NOCHMAL_S = 60   # WAERME_NOCHMAL_V1: ging das Aus nicht durch (evcc stumm, HTTP-Fehler), wieder nach so vielen Sekunden -- bis es sitzt
WAERME_FERTIG = ('gestellt', 'schon', 'hand', 'weg')   # erledigt: aus gestellt, stand schon aus, der Mensch fuehrt oder es gibt ihn in evcc nicht mehr (nie wieder fuer diesen Lauf)
WAERME_URL = re.compile(r'http://[A-Za-z0-9.-]{1,253}(:[0-9]{1,5})?')   # dieselbe Regel wie treiber_evcc: nur http://host[:port]
WAERME_WIE = {'gestellt': 'in evcc auf Aus gestellt', 'schon': 'stand in evcc schon auf Aus', 'hand': 'steht in evcc auf %s -- nicht angefasst', 'weg': 'gibt es in evcc nicht mehr',
             'ruht': 'ist in evcc deaktiviert'}   # ruht: wieder aktiviert, steht er auf now wie zuvor -- also weiter nachsehen


def _waerme_nr(nr: Any) -> bool:
    return nr is None or (isinstance(nr, int) and not isinstance(nr, bool) and 1 <= nr <= 99)   # None: der eine Waerme-Ladepunkt in evcc


def waerme_ziele(d: Any, nur: Any = None, alt_s: float | None = None) -> list[dict[str, Any]]:
    """WAERME_WAECHTER_V1: aus dem Zustand (Feld evcc_waerme) die Stellwege, an denen der Treiber zuletzt unser now hielt (wir) -> [{stellweg, url, nr,
    seit, fehler}]; wir None (Zustand des Treibers unlesbar) zaehlt mit -- im Zweifel aus; nur: Stellwege dieses Motors (None = alle); alt_s: nur die, deren
    Kanal aelter ist, deren Alter unbekannt ist oder die verwaist sind (Steller gewechselt, ZP 3). fehler (Adresse, Ladepunkt) -> nie ein Senden. Rein."""
    ew = d.get('evcc_waerme') if isinstance(d, dict) else None
    out: list[dict[str, Any]] = []
    if not isinstance(ew, dict):
        return out
    for sw, e in sorted(ew.items()):
        if not isinstance(e, dict) or e.get('wir') not in (True, None) or 'wir' not in e or (nur is not None and sw not in nur):
            continue
        a_ = e.get('alter_s')
        if alt_s is not None and e.get('verwaist') is not True and isinstance(a_, (int, float)) and not isinstance(a_, bool) and a_ <= alt_s:
            continue
        u, nr = e.get('url'), e.get('nr')
        f = None if isinstance(u, str) and WAERME_URL.fullmatch(u) else 'evcc-Adresse fehlt'
        f = f or (None if _waerme_nr(nr) else 'Ladepunkt unbekannt')
        st_ = e.get('seit') if isinstance(e.get('seit'), (int, float)) and not isinstance(e.get('seit'), bool) else None
        out.append({'stellweg': sw, 'url': u if f is None else None, 'nr': nr if f is None else None, 'seit': st_, 'fehler': f})
    return out


def waerme_faellig(d: Any, nur: Any, schweigt: bool, stand: Any, jetzt: float) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """WAERME_NOCHMAL_V1: -> (feuer, stand neu). schweigt: die App schweigt WAERME_N_MIN (d = letzter guter Zustand) -> jeder Stellweg mit unserem now;
    sonst nur die mit zu altem oder unbekanntem Kanal. stand: {stellweg: {k: [stellweg, seit], fertig, t}} -- ein Lauf (seit) ist fertig, sobald evcc aus
    steht oder der Mensch fuehrt; dann nie wieder (ein now des Menschen danach bleibt seins). Nicht fertig: je WAERME_NOCHMAL_S erneut. Rein."""
    alt = stand if isinstance(stand, dict) else {}
    neu: dict[str, Any] = {}
    feuer: list[dict[str, Any]] = []
    for z in waerme_ziele(d, nur, None if schweigt else WAERME_ALT_S):
        k = [z['stellweg'], z['seit']]
        s = alt.get(z['stellweg'])
        s = dict(s) if isinstance(s, dict) and s.get('k') == k else {'k': k, 'fertig': False, 't': None}
        if not s['fertig'] and (s['t'] is None or jetzt - s['t'] >= WAERME_NOCHMAL_S or jetzt < s['t']):
            s['t'] = jetzt
            feuer.append(dict(z, k=k))
        neu[z['stellweg']] = s
    return feuer, neu


def waerme_fertig(stand: dict[str, Any], ergebnisse: list[tuple[Any, Any]]) -> dict[str, Any]:
    """WAERME_NOCHMAL_V1: [(k, wie)] aus waerme_aus -> der Lauf k ist fertig, wenn wie in WAERME_FERTIG und k noch der Lauf des Stellwegs ist. Rein."""
    neu = {sw: dict(s) for sw, s in (stand or {}).items() if isinstance(s, dict)}
    for k, wie in ergebnisse:
        s = neu.get(k[0]) if isinstance(k, list) and k else None
        if s is not None and s.get('k') == k and wie in WAERME_FERTIG:
            s['fertig'] = True
    return neu


def waerme_satz(z: dict[str, Any], e: dict[str, Any]) -> str:
    """WAERME_WAECHTER_V1: Klartext je Ziel und Ergebnis von waerme_aus. Rein."""
    lp = 'W\u00e4rme-Ladepunkt %s' % (z.get('nr') if z.get('nr') is not None else '?')
    if z.get('fehler'):
        return '%s nicht gestellt: %s' % (lp, z['fehler'])
    w = e.get('wie')
    if w == 'hand':
        return '%s %s' % (lp, WAERME_WIE['hand'] % e.get('ist'))
    if w in WAERME_WIE:
        return '%s %s' % (lp, WAERME_WIE[w])
    return '%s nicht gestellt: %s' % (lp, str(e.get('ist'))[:80])
# ---- WAERME_WAECHTER_V1 Ende rein -----------------------------------------------------------------------------------------------------------


# ---- RAHMEN_WAECHTER_V1 rein --------------------------------------------------------------------------------------------------------------
RAHMEN_WAECHTER = True   # RAHMEN_WAECHTER_V1 (Thread B, nach Paket 23): schweigt die App RAHMEN_N_MIN oder ist der Kanal des Stellwegs evcc_rahmen aelter als
# RAHMEN_ALT_S, setzt die Integration in evcc jedes Feld des Rahmens (residualPower, prioritySoc), das noch genau auf unserem Wert steht, auf den Wert des
# Menschen zurueck (ein anderer Wert ist Hand und bleibt). Erst damit hebt der Treiber den Rahmen (treiber_evcc RAHMEN_WAECHTER_PFLICHT, waechter.json rahmen).
# Rueckweg: sed -i 's/^RAHMEN_WAECHTER = True/RAHMEN_WAECHTER = False/' gesicht.py -- dann meldet die Integration den Rahmen-Waechter nicht, der Treiber hebt nie.
RAHMEN_N_MIN = 5
RAHMEN_ALT_S = 300
RAHMEN_NOCHMAL_S = 60
RAHMEN_FRAGE = '&rahmen=RAHMEN_WAECHTER_V1&preis=PREIS_WAECHTER_V1&plan=PLAN_WAECHTER_V1'   # PREISGRENZE_V1: erst damit setzt der Treiber eine Preisgrenze; FAHRPLAN_V1: und einen Ladeplan aus
RAHMEN_URL = re.compile(r'http://[A-Za-z0-9.-]{1,253}(:[0-9]{1,5})?')   # dieselbe Regel wie treiber_evcc und der Waerme-Waechter
RAHMEN_ZEIT_S = 10
RAHMEN_TOL = 1.0   # der Treiber sendet gerundet (residualPower ganze W, prioritySoc ganze %)
RAHMEN_PFADE = {'residual': ('residualPower', '/api/residualpower/', -50000.0, 62000.0), 'prio': ('prioritySoc', '/api/prioritysoc/', 0.0, 100.0)}
PREIS_FELD = re.compile(r'grenze_([1-9][0-9]?)')   # PREISGRENZE_V1: smartCostLimit je Ladepunkt (loadpoints[n-1]); None = keine Grenze
PREIS_TOL, PREIS_MAX = 5e-5, 2.0
PLAN_FELD = re.compile(r'fahrplan_([A-Za-z0-9_.:-]{1,64})')   # FAHRPLAN_V1: Kennung des Autos in evcc; Wert: die Zeilen seiner Wochenplaene, die die App ausgesetzt hat (ohne active)
PLAN_MAX = 20
RAHMEN_WORT = {'residual': 'Reserve', 'prio': 'Vorfahrt Hausakku'}
RAHMEN_FERTIG = ('gestellt', 'schon', 'hand', 'ohne')   # ohne: Ziel mit festem Fehler (Adresse fehlt, Werte unbekannt) -- einmal gemeldet, nicht je Minute


def rahmen_fertig(stand: dict[str, Any], ergebnisse: list[tuple[Any, Any]]) -> dict[str, Any]:
    """RAHMEN_WAECHTER_V1: wie waerme_fertig, mit RAHMEN_FERTIG. Rein."""
    neu = {sw: dict(s) for sw, s in (stand or {}).items() if isinstance(s, dict)}
    for k, wie in ergebnisse:
        s = neu.get(k[0]) if isinstance(k, list) and k else None
        if s is not None and s.get('k') == k and wie in RAHMEN_FERTIG:
            s['fertig'] = True
    return neu


def _rahmen_zahl(x: Any) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and x == x


def preis_gleich(a: Any, b: Any) -> bool:
    """PREISGRENZE_V1: dieselbe Preisgrenze (None = keine)? Rein."""
    return a is b or (_rahmen_zahl(a) and _rahmen_zahl(b) and abs(a - b) <= PREIS_TOL)


def preis_text(v: float) -> str:
    """PREISGRENZE_V1: der Wert des Menschen, so genau, wie er war. Rein."""
    t = repr(float(v))
    return t if 'e' not in t else '%.4f' % v


def preis_feld_ok(k: Any, v: Any) -> bool:
    """PREISGRENZE_V1: Feld grenze_<n> mit [unser, mensch, weitere eigene]: der Mensch darf keine Grenze haben (None), unsere Werte sind Zahlen und andere als seiner. Rein."""
    return isinstance(k, str) and PREIS_FELD.fullmatch(k) is not None and isinstance(v, list) and 2 <= len(v) <= 4 and (v[1] is None or _rahmen_zahl(v[1])) \
        and all(_rahmen_zahl(x) and not preis_gleich(x, v[1]) for x in [v[0]] + v[2:]) and all(x is None or abs(x) <= PREIS_MAX for x in v)


def plan_feld_ok(k: Any, v: Any) -> bool:
    """FAHRPLAN_V1: Feld fahrplan_<Auto> mit den ausgesetzten Zeilen seiner Wochenplaene? Rein."""
    return isinstance(k, str) and PLAN_FELD.fullmatch(k) is not None and PLAN_FELD.fullmatch(k).group(1).strip('.') != '' and isinstance(v, list) and 1 <= len(v) <= PLAN_MAX and all(isinstance(x, dict) and x and 'active' not in x for x in v)


def plan_an(liste: Any, unsere: list[Any]) -> tuple[list[Any] | None, int]:
    """FAHRPLAN_V1: die Wochenplaene eines Autos aus evcc -> (dieselbe Liste, nur unsere noch ausgesetzten Zeilen wieder an, wie viele das sind); None: unlesbar. Rein."""
    if not isinstance(liste, list) or not all(isinstance(z, dict) and isinstance(z.get('active'), bool) for z in liste):
        return None, 0
    um = [z['active'] is False and {k: v for k, v in z.items() if k != 'active'} in unsere for z in liste]
    return [dict(z, active=True) if u else z for z, u in zip(liste, um)], sum(um)


def rahmen_ziele(d: Any, nur: Any = None, alt_s: float | None = None) -> list[dict[str, Any]]:
    """RAHMEN_WAECHTER_V1: aus dem Zustand (Feld evcc_rahmen) die Stellwege mit unserem Rahmen in evcc -> [{stellweg, url, felder {k: [unser, mensch]},
    seit, fehler}]; wir None (unbekannt) -> fehler (ohne die Werte des Menschen nie ein Senden); nur/alt_s wie waerme_ziele. Rein."""
    er = d.get('evcc_rahmen') if isinstance(d, dict) else None
    out: list[dict[str, Any]] = []
    if not isinstance(er, dict):
        return out
    for sw, e in sorted(er.items()):
        if not isinstance(e, dict) or 'wir' not in e or e.get('wir') is False or (nur is not None and sw not in nur):
            continue
        a_ = e.get('alter_s')
        if alt_s is not None and e.get('verwaist') is not True and _rahmen_zahl(a_) and a_ <= alt_s:
            continue
        u, w = e.get('url'), e.get('wir')
        fl: dict[str, list[Any]] = {}
        if isinstance(w, dict):
            for k, v in w.items():
                if preis_feld_ok(k, v) or plan_feld_ok(k, v):
                    fl[k] = list(v)
                elif k in RAHMEN_PFADE and isinstance(v, list) and 2 <= len(v) <= 4 and all(_rahmen_zahl(x) for x in v) \
                        and RAHMEN_PFADE[k][2] <= v[1] <= RAHMEN_PFADE[k][3] and all(abs(x - v[1]) > RAHMEN_TOL for x in [v[0]] + v[2:]):
                    fl[k] = [float(x) for x in v]   # [unser, mensch, weitere eigene Werte] (Zweitpruefer 1: wir und gesendet)
        f = None if isinstance(u, str) and RAHMEN_URL.fullmatch(u) else 'evcc-Adresse fehlt'
        f = f or (None if fl else 'unser Wert oder der des Menschen unbekannt')
        st_ = e.get('seit') if _rahmen_zahl(e.get('seit')) else None
        out.append({'stellweg': sw, 'url': u if f is None else None, 'felder': fl if f is None else {}, 'seit': st_, 'fehler': f})
    return out


def rahmen_faellig(d: Any, nur: Any, schweigt: bool, stand: Any, jetzt: float) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """RAHMEN_WAECHTER_V1: wie waerme_faellig -- (feuer, stand neu); ein Lauf (seit = Zeitpunkt unseres Setzens) ist fertig, sobald evcc auf den Werten
    des Menschen steht oder der Mensch fuehrt; nicht fertig: je RAHMEN_NOCHMAL_S erneut. Rein."""
    alt = stand if isinstance(stand, dict) else {}
    neu: dict[str, Any] = {}
    feuer: list[dict[str, Any]] = []
    for z in rahmen_ziele(d, nur, None if schweigt else RAHMEN_ALT_S):
        k = [z['stellweg'], z['seit']]
        s = alt.get(z['stellweg'])
        s = dict(s) if isinstance(s, dict) and k == s.get('k') else {'k': k, 'fertig': False, 't': None}
        if not s['fertig'] and (s['t'] is None or jetzt - s['t'] >= RAHMEN_NOCHMAL_S or jetzt < s['t']):
            s['t'] = jetzt
            feuer.append(dict(z, k=k))
        neu[z['stellweg']] = s
    return feuer, neu


def rahmen_satz(z: dict[str, Any], e: dict[str, Any]) -> str:
    """RAHMEN_WAECHTER_V1: Klartext je Ziel und Ergebnis von rahmen_zurueck. Rein."""
    if z.get('fehler'):
        return 'Rahmen in evcc nicht zur\u00fcckgesetzt: %s' % z['fehler']
    w = e.get('wie')
    if w == 'gestellt':
        return 'Rahmen in evcc auf die eigenen Werte zur\u00fcckgesetzt (%s)' % e.get('ist')
    if w == 'schon':
        return 'Rahmen in evcc stand schon auf den eigenen Werten'
    if w == 'hand':
        return 'Rahmen in evcc von Hand ge\u00e4ndert -- nicht angefasst (%s)' % e.get('ist')
    return 'Rahmen in evcc nicht zur\u00fcckgesetzt: %s' % str(e.get('ist'))[:80]
# ---- RAHMEN_WAECHTER_V1 Ende rein ---------------------------------------------------------------------------------------------------------


async def rahmen_zurueck(session: aiohttp.ClientSession, url: str, felder: dict[str, list[Any]]) -> dict[str, Any]:
    """RAHMEN_WAECHTER_V1: die neunte Ausnahme -- genau ein GET url/api/state und je Feld hoechstens ein POST url/api/residualpower/<Wert> bzw.
    url/api/prioritysoc/<Wert> an evcc, nur wenn das Feld dort noch auf unserem Wert steht; gesendet wird nur der Wert des Menschen.
    PREISGRENZE_V1: ebenso je Ladepunkt url/api/loadpoints/<n>/smartcostlimit (POST mit Wert, DELETE ohne).
    FAHRPLAN_V1: ebenso je Auto ein POST url/api/vehicles/<Auto>/plan/repeating mit seinen Wochenplaenen, nur unsere ausgesetzten Zeilen wieder an.
    -> {ok, wie gestellt|schon|hand|fehler, ist}. Nie ein anderer Pfad, nie ein anderer Wert."""
    if not (isinstance(url, str) and RAHMEN_URL.fullmatch(url)) or not isinstance(felder, dict) or not felder or not all(k in RAHMEN_PFADE or preis_feld_ok(k, v) or plan_feld_ok(k, v) for k, v in felder.items()):
        return {'ok': False, 'wie': 'fehler', 'ist': 'Adresse oder Felder ungueltig'}
    try:
        async with asyncio.timeout(RAHMEN_ZEIT_S):
            async with session.get(url + '/api/state', allow_redirects=False) as r:
                if r.status != 200:
                    return {'ok': False, 'wie': 'fehler', 'ist': 'evcc antwortet HTTP %s' % r.status}
                s = await r.json(content_type=None)
        s = s.get('result', s) if isinstance(s, dict) else s
        if not isinstance(s, dict):
            return {'ok': False, 'wie': 'fehler', 'ist': 'evcc /api/state ist kein Objekt'}
        gest, hand, fehl = [], [], []
        for k, v_ in sorted(felder.items()):
            if plan_feld_ok(k, v_):   # FAHRPLAN_V1; das Auto nie im Text
                auto, V = PLAN_FELD.fullmatch(k).group(1), s.get('vehicles')
                fz = V.get(auto) if isinstance(V, dict) else next((x for x in V if isinstance(x, dict) and x.get('name') == auto), None) if isinstance(V, list) else None
                if not isinstance(fz, dict):
                    fehl.append('Ladeplan unlesbar')
                    continue
                neu, n = plan_an(fz.get('repeatingPlans') or [], v_)
                if neu is None:
                    fehl.append('Ladeplan unlesbar')
                    continue
                if not n:
                    continue
                try:
                    async with asyncio.timeout(RAHMEN_ZEIT_S):
                        async with session.post('%s/api/vehicles/%s/plan/repeating' % (url, auto), json=neu, allow_redirects=False) as r:
                            a = await r.json(content_type=None) if r.status == 200 else None
                except (aiohttp.ClientError, TimeoutError, ValueError) as err:
                    fehl.append('Ladeplan: %s' % type(err).__name__)
                    continue
                a = a.get('result', a) if isinstance(a, dict) else a
                if not isinstance(a, list) or [z.get('active') if isinstance(z, dict) else None for z in a] != [z['active'] for z in neu]:
                    fehl.append('Ladeplan: evcc best\u00e4tigt nicht')
                    continue
                gest.append('Ladeplan wieder an')
                continue
            if k not in RAHMEN_PFADE:   # PREISGRENZE_V1
                nr = int(PREIS_FELD.fullmatch(k).group(1))
                L = s.get('loadpoints')
                lp = L[nr - 1] if isinstance(L, list) and len(L) >= nr else None
                if not isinstance(lp, dict) or 'smartCostLimit' not in lp:
                    fehl.append('Preisgrenze %d unlesbar' % nr)
                    continue
                if preis_gleich(lp['smartCostLimit'], v_[1]):
                    continue
                if not any(preis_gleich(lp['smartCostLimit'], unser) for unser in [v_[0]] + v_[2:]):
                    hand.append('Preisgrenze %d' % nr)
                    continue
                pg = '%s/api/loadpoints/%d/smartcostlimit' % (url, nr)
                try:
                    async with asyncio.timeout(RAHMEN_ZEIT_S):
                        async with (session.delete(pg, allow_redirects=False) if v_[1] is None else session.post('%s/%s' % (pg, preis_text(v_[1])), allow_redirects=False)) as r:
                            a = await r.json(content_type=None) if r.status == 200 else 'HTTP %s' % r.status
                except (aiohttp.ClientError, TimeoutError, ValueError) as err:   # diese eine: Reserve und Vorfahrt kommen trotzdem dran
                    fehl.append('Preisgrenze %d: %s' % (nr, type(err).__name__))
                    continue
                if not preis_gleich(a.get('result', a) if isinstance(a, dict) else a, v_[1]):
                    fehl.append('Preisgrenze %d: evcc best\u00e4tigt nicht' % nr)
                    continue
                gest.append('Preisgrenze %d' % nr)
                continue
            feld, pfad, lo, hi = RAHMEN_PFADE[k]
            ist = s.get(feld)
            unsere = [v_[0]] + list(v_[2:]) if isinstance(v_, (list, tuple)) and len(v_) >= 2 else []
            mensch = v_[1] if unsere else None
            if not _rahmen_zahl(ist) or not unsere or not all(_rahmen_zahl(x) for x in unsere) or not _rahmen_zahl(mensch) or not lo <= mensch <= hi:
                fehl.append('%s unlesbar' % RAHMEN_WORT[k])
                continue
            if abs(ist - mensch) <= RAHMEN_TOL:
                continue
            if all(abs(ist - unser) > RAHMEN_TOL for unser in unsere):
                hand.append('%s %.0f' % (RAHMEN_WORT[k], ist))
                continue
            v = '%d' % round(mensch)
            async with asyncio.timeout(RAHMEN_ZEIT_S):
                async with session.post(url + pfad + v, allow_redirects=False) as r:
                    a = await r.json(content_type=None) if r.status == 200 else None
            a = a.get('result', a) if isinstance(a, dict) else a
            if not _rahmen_zahl(a) or abs(a - round(mensch)) >= 0.5:
                fehl.append('%s: evcc bestaetigt %s nicht' % (RAHMEN_WORT[k], v))
                continue
            gest.append('%s %s' % (RAHMEN_WORT[k], v))
        if fehl:
            return {'ok': False, 'wie': 'fehler', 'ist': '; '.join(fehl + gest)}
        if gest:
            return {'ok': True, 'wie': 'gestellt', 'ist': ', '.join(gest + hand)}
        if hand:
            return {'ok': True, 'wie': 'hand', 'ist': ', '.join(hand)}
        return {'ok': True, 'wie': 'schon', 'ist': ''}
    except TimeoutError:
        return {'ok': False, 'wie': 'fehler', 'ist': 'evcc antwortet nicht binnen %d s' % RAHMEN_ZEIT_S}
    except (aiohttp.ClientError, ValueError) as x:
        return {'ok': False, 'wie': 'fehler', 'ist': 'evcc: %s' % type(x).__name__}


async def waerme_aus(session: aiohttp.ClientSession, url: str, nr: int) -> dict[str, Any]:
    """WAERME_WAECHTER_V1: die achte Ausnahme -- genau ein GET url/api/state und hoechstens ein POST url/api/loadpoints/<nr>/mode/off an evcc, nur wenn
    dort noch now steht. -> {ok, wie gestellt|schon|hand|fehler, ist}. Nie ein anderer Modus, nie ein anderer Pfad."""
    if not (isinstance(url, str) and WAERME_URL.fullmatch(url)) or not _waerme_nr(nr):
        return {'ok': False, 'wie': 'fehler', 'ist': 'Adresse oder Ladepunkt ungueltig'}
    try:
        async with asyncio.timeout(WAERME_ZEIT_S):
            async with session.get(url + '/api/state', allow_redirects=False) as r:
                if r.status != 200:
                    return {'ok': False, 'wie': 'fehler', 'ist': 'evcc antwortet HTTP %s' % r.status}
                s = await r.json(content_type=None)
        s = s.get('result', s) if isinstance(s, dict) else s
        lps = s.get('loadpoints') if isinstance(s, dict) else None
        if nr is None and isinstance(lps, list):   # Zustand des Treibers unlesbar: nur wenn evcc genau einen Waerme-Ladepunkt hat
            w_ = [i + 1 for i, lp in enumerate(lps) if isinstance(lp, dict) and lp.get('chargerFeatureHeating') is True]
            if len(w_) != 1:
                return {'ok': False, 'wie': 'fehler', 'ist': '%d Waerme-Ladepunkte in evcc -- welcher, ist unbekannt' % len(w_)}
            nr = w_[0]
        dort = lps[nr - 1] if isinstance(lps, list) and isinstance(nr, int) and len(lps) >= nr else None
        if isinstance(dort, dict) and dort.get('disabled') is True:   # EVCC_WELCHER_V1
            return {'ok': True, 'wie': 'ruht', 'ist': 'deaktiviert'}
        heil = isinstance(lps, list) and all(isinstance(lp, dict) for lp in lps) and not s.get('fatal') and s.get('apiReady') is not False and (s.get('startupCompleted') is True or bool(lps) and s.get('startupCompleted') is None)
        if heil and (dort is None or dort.get('chargerFeatureHeating') is not True and dort.get('mode') not in (None, '', 'now')) and all(
                lp.get('mode') not in (None, '', 'now') for lp in lps if lp.get('chargerFeatureHeating') is True):   # evcc ist fertig gestartet, es gibt ihn dort nicht mehr, und kein Waermeerzeuger ist an
            return {'ok': True, 'wie': 'weg', 'ist': None}
        if not isinstance(dort, dict):
            return {'ok': False, 'wie': 'fehler', 'ist': 'Ladepunkt %s fehlt in evcc' % nr}
        if dort.get('chargerFeatureHeating') is not True:   # in evcc umsortiert: dort steht jetzt ein Auto
            return {'ok': False, 'wie': 'fehler', 'ist': 'Ladepunkt %s ist kein Waermeerzeuger mehr, bitte in evcc nachsehen' % nr}
        m = lps[nr - 1].get('mode')
        if m != 'now':
            return {'ok': True, 'wie': 'schon' if m == 'off' else 'hand', 'ist': m}
        async with asyncio.timeout(WAERME_ZEIT_S):
            async with session.post(url + '/api/loadpoints/%d/mode/off' % nr, allow_redirects=False) as r:
                if r.status != 200:
                    return {'ok': False, 'wie': 'fehler', 'ist': 'evcc antwortet HTTP %s' % r.status}
                a = await r.json(content_type=None)
        a = a.get('result', a) if isinstance(a, dict) else a
        if a != 'off':
            return {'ok': False, 'wie': 'fehler', 'ist': 'evcc bestaetigt off nicht (%s)' % str(a)[:40]}
        return {'ok': True, 'wie': 'gestellt', 'ist': 'off'}
    except TimeoutError:
        return {'ok': False, 'wie': 'fehler', 'ist': 'evcc antwortet nicht binnen %d s' % WAERME_ZEIT_S}
    except (aiohttp.ClientError, ValueError) as x:
        return {'ok': False, 'wie': 'fehler', 'ist': 'evcc: %s' % type(x).__name__}


async def _profil_schlaf(s: float) -> None:   # PROFIL_SCHUTZ_V1: die Pause zwischen zwei Diensten (Tests setzen sie kurz)
    await asyncio.sleep(s)


def _profil_zst(hass: HomeAssistant, eids: list[str]) -> dict[str, Any]:
    """PROFIL_SCHUTZ_V1: {entity: {state, seit}} frisch aus HA (seit = last_changed als Epoche)"""
    out: dict[str, Any] = {}
    for x in eids:
        st = hass.states.get(x) if isinstance(x, str) else None
        if st is not None:
            out[x] = {'state': st.state, 'seit': st.last_changed.timestamp()}
    return out


async def profil_halten(hass: HomeAssistant, e: dict[str, Any], schritte: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """PROFIL_SCHUTZ_V1: die dritte Stelle mit HA-Diensten -- halten.aus eines Geraets mit Profil, Schritt fuer Schritt; vor jedem Schritt frisch gelesen:
    eine ha_regel nicht off -> Schluss (fremd); nur_wenn nicht erfuellt -> nichts; nur PROFIL_DIENSTE, PROFIL_ABSTAND_S zwischen zwei Diensten.
    -> [{entity, dienst, ist, wie}] mit wie gestellt | uebersprungen | fremd | fehler."""
    out: list[dict[str, Any]] = []
    gerufen = False
    for s in schritte:
        r: dict[str, Any] = {'entity': s.get('entity'), 'dienst': s.get('dienst'), 'ist': None, 'wie': 'fehler'}
        out.append(r)
        if gerufen:
            await _profil_schlaf(PROFIL_ABSTAND_S)
        zst = _profil_zst(hass, list(e.get('ha_regel') or []) + [s.get('entity')] + [b.get('entity') for b in s.get('bedingungen') or []])
        if not profil_regel_aus(e.get('ha_regel'), zst):
            r['wie'] = 'fremd'
            break
        daten, grund = profil_plan(s, zst, time.time())
        if daten is None:
            r['wie'], r['ist'] = ('uebersprungen', grund) if grund == 'nicht noetig' else ('fehler', grund)
            continue
        if (s['domain'], s['dienst']) not in PROFIL_DIENSTE or str(daten.get('entity_id')).split('.')[0] != s['domain']:
            r['ist'] = 'Dienst nicht erlaubt'
            continue
        try:
            gerufen = True
            async with asyncio.timeout(ZEIT_S):
                await hass.services.async_call(s['domain'], s['dienst'], daten, blocking=True)
            r['wie'] = 'gestellt'
        except Exception as x:   # noqa: BLE001  -- jeder Fehler steht im Ergebnis, nie still
            r['ist'] = 'nicht gestellt (%s)' % type(x).__name__
    return out


class AussenWaechter:
    """SCHUTZ_AUSSEN_V1: zaehlt, seit wann der Motor nicht antwortet (seit dem letzten erfolgreichen Abruf; nach einem HA-Start erst ab dem ersten
    Fehlversuch), und stellt ab AUSSEN_N_MIN genau einmal je Ausfall (aussen_stellen). Eine kaputte Adresse zaehlt nie (der Motor kann leben)."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, k: MotorKoordinator, nur: list[str] | None = None,
                 hoerer: list[Any] | None = None, name: str = '') -> None:
        self.hass, self.entry, self.k = hass, entry, k
        self.nur = nur   # STELLER_MOTOR_V1: am Steller-Motor nur seine Stellwege (None = alle, Hauptmotor)
        self.name = name
        self.ausfall: tuple[float, Any] | None = None   # (monotonic, utc)
        self.letzt_ok: tuple[float, Any] | None = None
        self.an = False
        self.erledigt = False
        self.gestellt: list[dict[str, Any]] = []
        self.geraete: list[dict[str, Any]] = []   # GERAETE_GESICHT_V1: Ergebnisse von geraete_stellen (nur Hauptmotor)
        self.fertig: dict[str, set[Any]] = fertig_geladen(k.profil_merk) if nur is None else {}   # STELLT_MERK_V1: je Geraet, was in diesem Ausfall erledigt ist (auch vor einem Neustart)
        self.steht: dict[str, dict[str, Any]] = {   # STELLT_MERK_V1: je Geraet, was nach unserem Dienst dort stand (auch vor einem Neustart)
            e['id']: dict(e['steht']) for e in geraete_geladen(k.profil_merk).values() if nur is None and isinstance(e.get('id'), str) and isinstance(e.get('steht'), dict)}
        self.paare: list[Any] = []                  # STELLT_MERK_V1: Ziele und Ergebnisse dieses Ausfalls
        self.teile: list[str] = []                  # STELLT_MERK_V1: die Saetze davor (Stellwege)
        self.geraete_um: float | None = None        # STELLT_MERK_V1: letzter Versuch, solange etwas offen ist
        self.alt_offen: dict[str, float] = {}       # STELLT_MERK_V1: dasselbe je Geraet mit zu altem Stand
        self.ruhe: dict[str, dict[Any, Any]] = {}   # STELLT_RUHE_V1: je Geraet, wie oft hintereinander dasselbe herauskam
        self.alt_erledigt: set[str] = set()   # GERAETE_ALT_V1: Geraete, deren zu alter Stand schon behandelt ist
        self.alt_text: dict[str, str] = {}    # GERAETE_ALT_V1: je Geraet der Satz (am Sensor des Geraets im Grund)
        self.profil_schweigt: float | None = None   # PROFIL_SCHUTZ_V1: letzter Lauf (monotonic), solange der Motor schweigt
        self.profil_alt: dict[str, float] = {}      # PROFIL_SCHUTZ_V1: je Geraet letzter Lauf, solange sein Kanal zu alt ist
        self.profil_laeuft = False                  # PROFIL_SCHUTZ_V1: nie zwei Laeufe zugleich
        self.profil_text: dict[str, str] = {}       # PROFIL_SCHUTZ_V1: je Geraet der Satz (Attribut profil_schutz)
        self.profil_gemeldet: set[str] = set()      # PROFIL_SCHUTZ_V1: einmal je Ausfall eine Zeile im Log
        self.merk_laeuft = False                    # PROFIL_MERK_V1: ein Speicherlauf zur Zeit
        self.leer_laeuft, self.leer_n = False, 0    # APP_LEER_V1: ein Lauf zur Zeit; Versuche
        self.text = ''
        self.waerme_stand: dict[str, Any] = evcc_stand(k.profil_merk, 'evcc_waerme')      # WAERME_NOCHMAL_V1: je Stellweg der Lauf (seit), ob fertig, letzter Versuch (monotonic)
        self.waerme_text = ''                       # WAERME_WAECHTER_V1: der letzte Satz (Attribut waerme_schutz)
        self.rahmen_stand: dict[str, Any] = evcc_stand(k.profil_merk, 'evcc_rahmen')      # RAHMEN_WAECHTER_V1: je Stellweg der Lauf (seit), ob fertig, letzter Versuch
        self.rahmen_text = ''                       # RAHMEN_WAECHTER_V1: der letzte Satz (Attribut rahmen_schutz)
        self.hoerer: list[Any] = hoerer if hoerer is not None else []   # STELLER_MOTOR_V1: ein Steller-Waechter meldet ueber den Sensor des Hauptmotors
        self._minuten = 0

    def start(self) -> None:
        from homeassistant.helpers.event import async_track_time_interval
        self.entry.async_on_unload(self.k.async_add_listener(self._neu))
        self.entry.async_on_unload(async_track_time_interval(self.hass, self._takt, timedelta(seconds=AUSSEN_TAKT_S)))
        self._neu()

    def _jetzt(self) -> tuple[float, Any]:
        from homeassistant.util import dt as dt_util
        return time.monotonic(), dt_util.utcnow()

    def _neu(self) -> None:
        if self.k.fehler or not self.k.adresse:
            return
        if self.k.last_update_success and self.k.data is not None:
            weg = self.ausfall is not None or self.an
            self.ausfall, self.an, self.erledigt, self.gestellt, self.text, self._minuten = None, False, False, [], '', 0
            self.geraete = []   # GERAETE_GESICHT_V1
            self.paare, self.geraete_um = [], None   # STELLT_MERK_V1
            self.letzt_ok = self._jetzt()
            if self.nur is None:   # GERAETE_ALT_V1: Motor lebt, aber der Kanal eines Geraets ist zu alt (Treiber steht) -> eigene Werte zurueck
                self._alt_pruefen()
            if self.nur is None:   # PROFIL_SCHUTZ_V1: der Motor spricht -- Schluss mit dem Schweige-Fall; Kanal zu alt -> halten.aus je 5 min
                self._profil_neu()
            if WAERME_WAECHTER:   # WAERME_WAECHTER_V1: der Motor spricht -- Kanal des evcc-Stellwegs zu alt -> auf off, bis es sitzt
                if self.waerme_text.startswith('Motor schweigt'):
                    self.waerme_text = ''
                self._waerme_alt_pruefen()
            if RAHMEN_WAECHTER:   # RAHMEN_WAECHTER_V1: der Motor spricht -- Kanal des Rahmens zu alt -> Werte des Menschen, bis es sitzt
                if self.rahmen_text.startswith('Motor schweigt'):
                    self.rahmen_text = ''
                self._rahmen_alt_pruefen()
            if weg:
                self._melden()
            return
        if self.ausfall is None:
            self.ausfall = self.letzt_ok or self._jetzt()
            self._minuten = -1   # der Sensor zeigt seit/minuten ab dem ersten Fehlversuch
        self._pruefen()

    async def _takt(self, _jetzt: Any = None) -> None:
        self._pruefen()

    def minuten(self) -> int:
        return int((time.monotonic() - self.ausfall[0]) // 60) if self.ausfall else 0

    def _pruefen(self) -> None:
        if self.ausfall is None:
            return
        m = self.minuten()
        if not self.erledigt and m >= AUSSEN_N_MIN:
            self.erledigt = True
            self.an = True
            self.hass.async_create_task(self._stellen())
        elif self.geraete_um is not None and STELLT_MERK and profil_faellig(self.geraete_um, time.monotonic()):   # STELLT_MERK_V1: was nicht erreichbar war, noch einmal
            self.geraete_um = time.monotonic()
            self.hass.async_create_task(self._geraete_nochmal())
        if WAERME_WAECHTER and m >= WAERME_N_MIN:   # WAERME_WAECHTER_V1: aus dem letzten guten Zustand, je Lauf bis es sitzt (WAERME_NOCHMAL_V1)
            zw, self.waerme_stand = waerme_faellig(evcc_quelle(self.k.data, self.k.profil_merk, time.time()), self.nur, True, self.waerme_stand, time.monotonic())
            if zw:
                self.hass.async_create_task(self._waerme('Motor schweigt', zw))
        if RAHMEN_WAECHTER and m >= RAHMEN_N_MIN:   # RAHMEN_WAECHTER_V1: aus dem letzten guten Zustand, je Lauf bis es sitzt
            zr, self.rahmen_stand = rahmen_faellig(evcc_quelle(self.k.data, self.k.profil_merk, time.time()), self.nur, True, self.rahmen_stand, time.monotonic())
            if zr:
                self.hass.async_create_task(self._rahmen('Motor schweigt', zr))
        if self.nur is None:   # EVCC_MERK_V1: ein im Schweigen erledigter Lauf bleibt auch nach einem Neustart von Home Assistant erledigt
            self._merken_still()
        if self.nur is None and m >= AUSSEN_N_MIN and profil_faellig(self.profil_schweigt, time.monotonic()):   # PROFIL_SCHUTZ_V1: je 5 min, bis der Motor spricht
            self.profil_schweigt = time.monotonic()
            self.hass.async_create_task(self._profil('schweigt', None))
        if m != self._minuten:   # je Minute einmal geschrieben (seit, minuten), auch vor N
            self._minuten = m
            self._melden()

    async def _stellen(self) -> None:
        ziele, ohne = await self.hass.async_add_executor_job(aussen_ziele, self.hass.config.path(*ANZEIGE_ROLLEN))
        if self.nur is not None:   # STELLER_MOTOR_V1: nur die Stellwege dieses Steller-Motors; das Verfallen meldet der Hauptmotor
            ziele, ohne = [z for z in ziele if z['stellweg'] in self.nur], []
        nicht: dict[str, str] = {}   # STELLER_AUSSEN_V1: Stellwege, die dieser Motor zuletzt nicht selbst stellte -> nie ein Dienst
        for n in dict.fromkeys(z['stellweg'] for z in ziele if not z.get('fehler')):   # Ziele mit fehler bleiben: ihr Grund steht im Text
            ja, grund = aussen_steller(self.k.data, n)
            if ja is not False and self.k.juengst is not None and self.k.juengst is not self.k.data:   # False gewinnt: die juengste Aussage zaehlt mit
                ja2, grund2 = aussen_steller(self.k.juengst, n)
                if ja2 is False:
                    ja, grund = ja2, grund2
            if self.nur is None:   # Nachbesserung ZP 3: stellt ein lebender Steller-Motor n, stellt der Hauptmotor-Waechter n nie
                for name2, k2 in self.k.steller:
                    if n in k2.steller_wege and k2.last_update_success and aussen_steller(k2.data, n)[0] is True:
                        ja, grund = False, 'stellt der %s' % name2
            if ja is False:
                nicht[n] = grund
        ziele = [z for z in ziele if z['stellweg'] not in nicht or z.get('fehler')]
        self.gestellt = await aussen_stellen(self.hass, ziele)
        teile = []
        for n in dict.fromkeys(z['stellweg'] for z in ziele):
            if n in nicht:   # STELLER_AUSSEN_V1: sein Satz kommt unten (gestellt wurde an ihm nichts)
                continue
            ez = [e for z, e in zip(ziele, self.gestellt) if z['stellweg'] == n]
            name = SCHUTZ_NAMEN.get(n, n)
            wort = next((z['wort'] for z in ziele if z['stellweg'] == n and z.get('wort')), 'Grundzustand')
            schlecht = [e for e in ez if not e['ok']]
            mz = [e for z, e in zip(ziele, self.gestellt) if z['stellweg'] == n and z.get('domain') == 'select' and not e['ok']]
            teile.append('%s auf %s gestellt' % (name, wort) if not schlecht else ('%s nicht gestellt: %s' % (name, (lambda i: i if i.startswith('Betriebsart') else 'Betriebsart ' + i)(str(mz[0]['ist'])[:80])) if mz
                         else '%s nicht gestellt (%s)' % (name, str(schlecht[0]['ist'])[:80])))
        for n, grund in nicht.items():   # STELLER_AUSSEN_V1
            teile.append('%s nicht gestellt: %s' % (SCHUTZ_NAMEN.get(n, n), grund))
        if ohne:
            teile.append('%s %s von selbst' % (_aufzaehlung([SCHUTZ_NAMEN.get(n, n) for n in ohne]), 'verfallen' if len(ohne) > 1 else 'verf\u00e4llt'))
        if self.nur is None:   # GERAETE_GESICHT_V1: die Geraete des Hauptmotors (Motor der App) -- nur eigene Werte (stellt_hier, gestellt), Hand bleibt
            self.teile = list(teile)
            teile += await self._geraete_zurueck()
        self._satz(teile)

    async def _geraete_zurueck(self) -> list[str]:
        """GERAETE_GESICHT_V1, STELLT_MERK_V1: aus dem letzten guten (oder gemerkten) Stand zurueck, was noch offen ist -> die Saetze aller Geraete dieses Ausfalls."""
        gz, gs = geraete_ziele(geraete_quelle(self.k.data, self.k.profil_merk, self.fertig, self.steht), self.k.juengst)
        lauf = self.ausfall
        gz = geraete_ruhe(self.ruhe, gz, time.monotonic())   # STELLT_RUHE_V1
        erg = await geraete_stellen(self.hass, gz, lambda: self.ausfall is lauf)
        if self.ausfall is not lauf:   # die App spricht wieder: nichts merken, sie fuehrt
            return []
        geraete_steht(self.steht, gz, erg)
        geraete_zaehlen(self.ruhe, gz, erg, time.monotonic())   # STELLT_RUHE_V1
        self.paare = geraete_dazu(self.paare, gz, erg)
        self.geraete = [e for _z, e in self.paare]
        self.geraete_um = None if geraete_fertig(self.fertig, gz, erg) else time.monotonic()
        return geraete_saetze([z for z, _e in self.paare], self.geraete) + gs

    async def _geraete_nochmal(self) -> None:
        """STELLT_MERK_V1: der naechste Versuch im selben Ausfall."""
        self._satz(self.teile + await self._geraete_zurueck())

    def _merken_still(self) -> None:
        """EVCC_MERK_V1, STELLT_MERK_V1: der Merk-Stand, solange die App schweigt -- ohne das, was der Waechter schon zurueckgestellt hat."""
        self._merken({'geraete': self.k.profil_merk.get('geraete') or {}}, evcc_quelle(self.k.data, self.k.profil_merk, time.time()))

    def _satz(self, teile: list[str]) -> None:
        from homeassistant.util import dt as dt_util
        if self.ausfall is None:   # der Motor spricht wieder
            self.geraete, self.paare, self.geraete_um = [], [], None
            return
        if self.nur is None:   # gleich, nicht erst mit dem naechsten Takt: sonst stellte ein Neustart in diesem Moment noch einmal
            self._merken_still()
        seit = dt_util.as_local(self.ausfall[1]).strftime('%H:%M') if self.ausfall else '?'
        neu = '%s antwortet nicht seit %s. %s' % (self.name or 'Die App', seit, '; '.join(teile) if teile else 'Kein Ger\u00e4t musste zur\u00fcckgestellt werden.')
        if neu != self.text:   # eine Zeile im Log je neuem Satz, nicht je Wiederholung
            LOGGER.info('Gesicht: %s', neu)
        self.text = neu
        self._melden()

    def _waerme_alt_pruefen(self) -> None:
        """WAERME_WAECHTER_V1: je guter Antwort; ein Stellweg mit unserem now und zu altem Kanal, je Lauf bis es sitzt (WAERME_NOCHMAL_V1)."""
        feuer, self.waerme_stand = waerme_faellig(self.k.data, self.nur, False, self.waerme_stand, time.monotonic())
        if not self.waerme_stand and self.waerme_text.startswith('Stand zu alt'):
            self.waerme_text = ''
            self._melden()
        if feuer:
            self.hass.async_create_task(self._waerme('Stand zu alt', feuer))

    async def _waerme(self, art: str, ziele: list[dict[str, Any]]) -> None:
        """WAERME_WAECHTER_V1: je Ziel waerme_aus (nie bei fehler), ein Satz am Sensor, eine Zeile im Log."""
        from homeassistant.util import dt as dt_util
        um = dt_util.as_local(dt_util.utcnow()).strftime('%H:%M')
        teile, erg = [], []
        for z in ziele:
            e = {'ok': False, 'wie': 'fehler', 'ist': z.get('fehler')} if z.get('fehler') else await waerme_aus(async_get_clientsession(self.hass), z['url'], z['nr'])
            teile.append(waerme_satz(z, e))
            erg.append((z.get('k'), e.get('wie')))
        self.waerme_stand = waerme_fertig(self.waerme_stand, erg)
        neu = '; '.join(teile)
        if neu != self.waerme_text.partition(': ')[2]:   # eine Zeile im Log je neuem Satz, nicht je Wiederholung
            LOGGER.info('Gesicht: %s %s: %s', art, um, neu)
        self.waerme_text = '%s %s: %s' % (art, um, neu)
        self._melden()

    def _rahmen_alt_pruefen(self) -> None:
        """RAHMEN_WAECHTER_V1: je guter Antwort; unser Rahmen mit zu altem Kanal (oder verwaist), je Lauf bis es sitzt."""
        rf, self.rahmen_stand = rahmen_faellig(self.k.data, self.nur, False, self.rahmen_stand, time.monotonic())
        if not self.rahmen_stand and self.rahmen_text.startswith('Stand zu alt'):
            self.rahmen_text = ''
            self._melden()
        if rf:
            self.hass.async_create_task(self._rahmen('Stand zu alt', rf))

    async def _rahmen(self, art: str, ziele: list[dict[str, Any]]) -> None:
        """RAHMEN_WAECHTER_V1: je Ziel rahmen_zurueck (nie bei fehler), ein Satz am Sensor, eine Zeile im Log."""
        from homeassistant.util import dt as dt_util
        um = dt_util.as_local(dt_util.utcnow()).strftime('%H:%M')
        teile, erg = [], []
        for z in ziele:
            e = {'ok': False, 'wie': 'ohne', 'ist': z.get('fehler')} if z.get('fehler') else await rahmen_zurueck(async_get_clientsession(self.hass), z['url'], z['felder'])
            teile.append(rahmen_satz(z, e))
            erg.append((z.get('k'), e.get('wie', 'fehler')))
        self.rahmen_stand = rahmen_fertig(self.rahmen_stand, erg)
        neu = '; '.join(teile)
        if neu != self.rahmen_text.partition(': ')[2]:
            LOGGER.info('Gesicht: %s %s: %s', art, um, neu)
        self.rahmen_text = '%s %s: %s' % (art, um, neu)
        self._melden()

    def _alt_pruefen(self) -> None:
        """GERAETE_ALT_V1: je guter Antwort des Hauptmotors; einmal je Ausfall je Geraet (geraete_veraltet), frisch -> Text weg, wieder scharf."""
        feuer, self.alt_erledigt = geraete_veraltet(self.k.data, self.alt_erledigt)
        for i in [i for i in self.alt_text if i not in self.alt_erledigt]:
            self.alt_text.pop(i, None)
        jetzt = time.monotonic()
        for q in (self.fertig, self.steht, self.ruhe, self.alt_offen):   # STELLT_MERK_V1: frisch -> vergessen
            for i in [i for i in q if i not in self.alt_erledigt]:
                q.pop(i, None)
        feuer += [i for i, t in self.alt_offen.items() if i not in feuer and STELLT_MERK and profil_faellig(t, jetzt)]
        self.alt_offen.update({i: jetzt for i in feuer})
        if feuer:
            self.hass.async_create_task(self._alt_stellen(feuer))

    async def _alt_stellen(self, feuer: list[str]) -> None:
        from homeassistant.util import dt as dt_util
        um = dt_util.as_local(dt_util.utcnow()).strftime('%H:%M')
        for i in feuer:   # je Geraet fuer sich: Ziele, Dienste, Satz
            gz, gs = geraete_ziele(geraete_quelle(self.k.data, None, self.fertig, self.steht), None, [i])
            gz = geraete_ruhe(self.ruhe, gz, time.monotonic())   # STELLT_RUHE_V1
            erg = await geraete_stellen(self.hass, gz, lambda: i in self.alt_erledigt)
            if i not in self.alt_erledigt:   # STELLT_MERK_V1: sein Stand ist wieder frisch, die App fuehrt
                continue
            geraete_steht(self.steht, gz, erg)
            geraete_zaehlen(self.ruhe, gz, erg, time.monotonic())   # STELLT_RUHE_V1
            if geraete_fertig(self.fertig, gz, erg):
                self.alt_offen.pop(i, None)
            s = geraete_saetze(gz, erg) + gs
            neu = '; '.join(s) if s else 'nichts zu stellen'
            if not self.alt_text.get(i, '').endswith(neu):   # eine Zeile im Log je neuem Satz, nicht je Wiederholung
                LOGGER.info('Gesicht: %s', GERAET_T_ALT_SCHUTZ % (um, neu))
            self.alt_text[i] = GERAET_T_ALT_SCHUTZ % (um, neu)
        if self.k.last_update_success:   # STELLT_MERK_V1: gleich gemerkt, sonst stellte ein Neustart noch einmal
            self._merken(profil_merk(self.k.data), self.k.data)
        self._melden()

    def _profil_neu(self) -> None:
        """PROFIL_SCHUTZ_V1: je guter Antwort des Hauptmotors. Schweige-Fall vorbei -> vergessen; Kanal zu alt -> faellige Geraete; frisch -> vergessen."""
        if self.profil_schweigt is not None:
            self.profil_schweigt = None
            self.profil_gemeldet.discard('schweigt')
        if self._app_leer():   # APP_LEER_V1 (P1-B44): neu installiert -- was die alte App gestellt hatte, stellt sonst niemand zurueck
            if not self.leer_laeuft:
                self.leer_laeuft = True
                self.hass.async_create_task(self._leer())
        else:
            self.leer_n = 0
            self._merken(profil_merk(self.k.data), self.k.data)   # PROFIL_MERK_V1: je guter Antwort
        alt = profil_veraltet(self.k.data)
        for i in [i for i in self.profil_alt if i not in alt]:
            self.profil_alt.pop(i, None)
            self.profil_gemeldet.discard('alt:' + i)
        weg = [i for i in self.profil_text if i not in alt]
        for i in weg:
            self.profil_text.pop(i, None)
        if weg:   # der Satz verschwindet am Sensor, sobald der Motor wieder spricht bzw. der Kanal frisch ist
            self._melden()
        jetzt = time.monotonic()
        faellig = [i for i in alt if profil_faellig(self.profil_alt.get(i), jetzt)]
        if faellig:
            for i in faellig:
                self.profil_alt[i] = jetzt
            self.hass.async_create_task(self._profil('alt', faellig))

    def _merken(self, merk: dict[str, Any], quelle: Any) -> None:
        """PROFIL_MERK_V1, EVCC_MERK_V1: der Merk-Stand, geschrieben nur bei Aenderung (auch der leere Stand)."""
        ev = evcc_merk(quelle, self.waerme_stand, self.rahmen_stand)
        if ev:
            merk = dict(merk, evcc=ev)
        st = geraete_merk(geraete_quelle(self.k.data, self.k.profil_merk, self.fertig, self.steht), self.k.profil_merk)   # STELLT_MERK_V1
        if st:
            merk = dict(merk, stellt=st)
        fe = fertig_merk(self.fertig) if STELLT_MERK else {}
        if fe:
            merk = dict(merk, stellt_fertig=fe)
        if merk != self.k.profil_merk and self.k.profil_store is not None and not self.merk_laeuft:
            self.merk_laeuft = True
            self.hass.async_create_task(self._merk_speichern(merk))

    async def _merk_speichern(self, merk: dict[str, Any]) -> None:
        """PROFIL_MERK_V1 (Zweitpruefer Paket 9 SOLL 2): erst nach gelungenem Speichern gilt der Stand als gemerkt; scheitert es, versucht die naechste
        gute Antwort es wieder (eine Zeile im Log je Fehlschlag); nie zwei Speicherlaeufe zugleich."""
        try:
            await self.k.profil_store.async_save(merk)
            self.k.profil_merk = merk
        except Exception as x:   # noqa: BLE001 -- ein Fehlschlag kostet nie den Waechter
            LOGGER.error('Gesicht: Merk-Stand des Schutzes nicht gespeichert (%s) -- naechster Versuch mit der naechsten Antwort', type(x).__name__)
        finally:
            self.merk_laeuft = False

    def _app_leer(self) -> bool:
        """APP_LEER_V1: die App spricht, fuehrt aber gar keine Geraete, und der Merk-Stand kennt noch, was sie gestellt hat."""
        m = self.k.profil_merk
        return APP_LEER and self.k.last_update_success and isinstance(self.k.data, dict) and 'geraete' not in self.k.data and bool(m.get('geraete') or geraete_geladen(m) or evcc_geladen(m))

    async def _leer(self) -> None:
        """APP_LEER_V1: nur wenn die App ausdruecklich sagt, dass noch keine Anlage uebernommen ist (startet sie nur neu, bleibt alles), zurueck, was gemerkt ist; war etwas
        nicht erreichbar, mit den naechsten Antworten wieder (hoechstens LEER_MAL). Hat sie eine Anlage, nur ohne Geraete, gilt der Merk-Stand wie sonst als ueberholt."""
        try:
            ohne = await app_ohne_anlage(self.hass, self.k.adresse)
            if ohne is None or not self._app_leer():
                return
            if not ohne:
                self._merken(profil_merk(self.k.data), self.k.data)
                return
            self.leer_n += 1
            saetze, gut = await merk_zurueck(self.hass, dict(self.k.profil_merk), self._app_leer)
            if self.leer_n == 1 or gut:
                LOGGER.info('Gesicht: App neu installiert -- %s', '; '.join(saetze) or 'nichts zu stellen')
            if gut or self.leer_n >= LEER_MAL:
                await self._merk_speichern({'geraete': {}})
        except Exception:   # noqa: BLE001 -- ein Fehlschlag kostet nie den Waechter
            LOGGER.exception('Gesicht: App neu installiert -- nicht zurueckgestellt')
        finally:
            self.leer_laeuft = False

    async def _profil(self, art: str, nur: list[str] | None) -> None:
        """PROFIL_SCHUTZ_V1: halten.aus je Kandidat (aus dem letzten guten Zustand); ein Satz je Geraet, einmal je Ausfall eine Zeile im Log."""
        if self.profil_laeuft:
            return
        self.profil_laeuft = True
        try:
            from homeassistant.util import dt as dt_util
            kat = await self.hass.async_add_executor_job(_katalog_lesen)
            um = dt_util.as_local(dt_util.utcnow()).strftime('%H:%M')
            quelle, gemerkt = profil_quelle(self.k.data, self.k.profil_merk)   # PROFIL_MERK_V1
            for i, e in profil_kandidaten(quelle).items():
                if nur is not None and i not in nur:
                    continue
                name = geraet_name(e, i)
                schritte, grund = profil_folge(kat, e)
                satz = PROFIL_T_KAPUTT % (name, grund) if schritte is None else profil_satz(name, await profil_halten(self.hass, e, schritte))
                self.profil_text[i] = '%s %s: %s' % ('Motor schweigt' if art == 'schweigt' else 'Stand zu alt', um, PROFIL_T_GEMERKT % satz if gemerkt else satz)
                schl = 'schweigt' if art == 'schweigt' else 'alt:' + i
                if schl not in self.profil_gemeldet:
                    self.profil_gemeldet.add(schl)
                    LOGGER.info('Gesicht: %s', self.profil_text[i])
        finally:
            self.profil_laeuft = False
        self._melden()

    def _melden(self) -> None:
        for h in list(self.hoerer):
            h()

    def schweigt(self) -> bool:
        """STELLER_MOTOR_V1: der Sensor "Motor schweigt" ist an, wenn der Hauptmotor ODER ein Steller-Motor ueber AUSSEN_N_MIN schweigt (ohne Steller = an)."""
        return bool(self.an) or any(bool(k2.aussen.an) for _n, k2 in self.k.steller if k2.aussen is not None)

    def attribute(self) -> dict[str, Any]:
        a = {'seit': self.ausfall[1].isoformat() if self.ausfall else None, 'grenze_min': AUSSEN_N_MIN,   # STILLE_WERTE_V1: ohne Minuten, seit steht da
             'gestellt': [dict(e) for e in self.gestellt], 'text': self.text}
        if self.geraete:   # GERAETE_GESICHT_V1: nur wenn an Geraeten etwas zu stellen war (ohne Geraete wie V15)
            a['geraete_gestellt'] = [dict(e) for e in self.geraete]
        if self.profil_text:   # PROFIL_SCHUTZ_V1: nur wenn der Schutz eines Profil-Geraets lief (sonst wie V16)
            a['profil_schutz'] = sorted(self.profil_text.values())
        if self.waerme_text:   # WAERME_WAECHTER_V1: nur wenn der Waechter fuer Waerme ueber evcc lief
            a['waerme_schutz'] = self.waerme_text
        if self.rahmen_text:   # RAHMEN_WAECHTER_V1: nur wenn der Waechter fuer den Rahmen in evcc lief
            a['rahmen_schutz'] = self.rahmen_text
        if self.k.steller:   # STELLER_MOTOR_V1: ohne Steller-Motoren das Attribut nicht (wie V12)
            a['steller'] = [dict(k2.aussen.attribute(), name=n) for n, k2 in self.k.steller if k2.aussen is not None]
        if self.k.steller_fehler:   # Nachbesserung ZP 1/2: kaputte steller-Eintraege am Sensor
            a['steller_fehler'] = [t for _n, t in self.k.steller_fehler]
        return a


def _ws_anmelden(hass: HomeAssistant) -> None:
    """Die lesenden Kommandos, das schreibende fuer die Anordnung (nur Admin) und die drei des Schutzes (V8: not_aus fuer jeden,
    not_aus_aufheben und scharf_setzen nur Admin), einmal je HA-Lauf (lassen sich nicht abmelden; ohne Eintrag ok False bzw. ein Fehler mit Text)."""
    from homeassistant.components import websocket_api
    import voluptuous as vol
    if hass.data.get(_WS):
        return

    @websocket_api.websocket_command({vol.Required('type'): DOMAIN + '/anzeige'})
    @websocket_api.async_response
    async def ws_anzeige(hass, connection, msg) -> None:
        if _geladen(hass) is None:
            connection.send_result(msg['id'], {'ok': False, 'grund': 'Eintrag nicht geladen'})
            return
        if _geladen(hass).last_update_success:   # ANZEIGE_APP_V1: antwortet die App nicht, wartet die Seite nicht auf sie
            await anzeige_frisch(hass)
        res = await hass.async_add_executor_job(anzeige_lesen, hass.config.path(*ANZEIGE_DATEI))
        if res.get('ok'):   # ANORDNUNG_V1: die gespeicherte Anordnung des Bildes kommt mit (None = Standard)
            res['anordnung'], res['anordnung_grund'] = await hass.async_add_executor_job(anordnung_lesen, hass.config.path(*ANORDNUNG_DATEI))
            res['kacheln'], res['kachel_namen'], res['kacheln_grund'] = await hass.async_add_executor_job(kacheln.alles, hass.config.path(*kacheln.DATEI))   # EIGENE_KACHEL_V1, KACHEL_NAME_V1
        connection.send_result(msg['id'], res)

    @websocket_api.websocket_command({vol.Required('type'): DOMAIN + '/plan'})
    @websocket_api.async_response
    async def ws_plan(hass, connection, msg) -> None:
        connection.send_result(msg['id'], await plan_holen(hass))

    @websocket_api.websocket_command({vol.Required('type'): DOMAIN + '/lernen'})
    @websocket_api.async_response
    async def ws_lernen(hass, connection, msg) -> None:   # LERNZUSTAND_V1: lesend, ohne Admin
        from .einrichten import angaben_fehlen
        d = await lernen_holen(hass)
        A = await angaben_fehlen(hass) if d.get('ok') and isinstance(d.get('fehlt'), dict) else None   # WOZU_V1: eine App ohne die Zeile zeigt sie nicht
        connection.send_result(msg['id'], d if A is None else dict(d, angaben=A))

    @websocket_api.websocket_command({vol.Required('type'): DOMAIN + '/lernen_ausnahme', vol.Required('art'): vol.In(('tag', 'geraet', 'wert', 'lernen')),
                                      vol.Required('name'): vol.All(str, vol.Length(min=1, max=60)), vol.Required('an'): bool,
                                      vol.Optional('wert'): vol.All(vol.Coerce(float), vol.Range(min=0, max=1e6))})
    @websocket_api.require_admin
    @websocket_api.async_response
    async def ws_lernen_ausnahme(hass, connection, msg) -> None:   # LERNKARTE_V1: nur Admin; ein Nein der App ist ein Ergebnis {ok: false, grund}
        from homeassistant.exceptions import HomeAssistantError
        try:
            res = await motor_befehl(hass, PFAD_LERNEN, dict({'art': msg['art'], 'name': msg['name'], 'an': msg['an'], 'von': _von(connection)}, **({'wert': msg['wert']} if 'wert' in msg else {})))
        except HomeAssistantError as x:
            connection.send_error(msg['id'], 'motor', str(x))
            return
        connection.send_result(msg['id'], res)

    @websocket_api.websocket_command({vol.Required('type'): DOMAIN + '/kosten'})
    @websocket_api.async_response
    async def ws_kosten(hass, connection, msg) -> None:   # KOSTEN_V1: lesend, ohne Admin
        connection.send_result(msg['id'], await kosten_holen(hass))

    @websocket_api.websocket_command({vol.Required('type'): DOMAIN + '/pv_rueckblick', vol.Required('von'): vol.All(int, vol.Range(min=1, max=4000000000)),
                                      vol.Required('bis'): vol.All(int, vol.Range(min=1, max=4000000000))})
    @websocket_api.async_response
    async def ws_pv_rueckblick(hass, connection, msg) -> None:   # PV_RUECKBLICK_V1: lesend, ohne Admin
        connection.send_result(msg['id'], await pv_rueckblick_holen(hass, msg['von'], msg['bis']))

    @websocket_api.websocket_command({vol.Required('type'): DOMAIN + '/baender'})
    @websocket_api.async_response
    async def ws_baender(hass, connection, msg) -> None:   # BAENDER_V1: lesend, ohne Admin
        connection.send_result(msg['id'], await baender_holen(hass))

    @websocket_api.websocket_command({vol.Required('type'): DOMAIN + '/stellt'})
    @websocket_api.async_response
    async def ws_stellt(hass, connection, msg) -> None:   # STELLJOURNAL_V1: lesend, ohne Admin
        connection.send_result(msg['id'], await stellt_holen(hass))

    @websocket_api.websocket_command({vol.Required('type'): DOMAIN + '/stellt_gesehen', vol.Required('test'): vol.All(str, vol.Length(min=3, max=120))})
    @websocket_api.async_response
    async def ws_stellt_gesehen(hass, connection, msg) -> None:   # GESEHEN_TEST_V1: jeder angemeldete Nutzer; blendet nur einen Hinweis aus, gestellt wird nichts
        connection.send_result(msg['id'], {'ok': True, 'gesehen': await gesehen(hass, msg['test'])})

    @websocket_api.websocket_command({vol.Required('type'): DOMAIN + '/anordnung_speichern', vol.Required('anordnung'): dict})
    @websocket_api.require_admin
    @websocket_api.async_response
    async def ws_anordnung_speichern(hass, connection, msg) -> None:   # ANORDNUNG_V1: das einzige schreibende Kommando, nur Admin
        if _geladen(hass) is None:
            connection.send_result(msg['id'], {'ok': False, 'grund': 'Eintrag nicht geladen'})
            return
        d = msg['anordnung']
        grund = anordnung_pruefen(d)
        if grund:
            connection.send_result(msg['id'], {'ok': False, 'grund': grund})
            return
        try:
            async with _SPEICHER_SPERRE:
                um = await hass.async_add_executor_job(anordnung_schreiben, hass.config.path(*ANORDNUNG_DATEI), d)
        except OSError as x:
            LOGGER.error('Gesicht: Anordnung nicht gespeichert -- %s', type(x).__name__)
            connection.send_result(msg['id'], {'ok': False, 'grund': 'nicht gespeichert (%s)' % type(x).__name__})
            return
        connection.send_result(msg['id'], {'ok': True, 'um': um})

    async def _schutz(connection, msg, pfad: str, body: dict[str, Any]) -> None:   # SCHUTZ_V1: Fehler kommen als Text an die Seite, nie still
        from homeassistant.exceptions import HomeAssistantError
        from .uebernommen import selbst   # UEBERNOMMEN_V1: selbst geschaltet, dann schaltet nichts mehr von selbst nach
        try:
            res = await (selbst(hass, pfad, body, schutz_befehl) if pfad == PFAD_SCHARF else schutz_befehl(hass, pfad, body))
        except HomeAssistantError as x:
            connection.send_error(msg['id'], 'motor', str(x))
            return
        connection.send_result(msg['id'], res)

    def _von(connection) -> str:
        u = getattr(connection, 'user', None)
        return (u.name or 'Knopf')[:VON_MAX] if u is not None else 'Knopf'

    def _rolle(connection) -> str:   # WP_ANHALTEN_V1
        u = getattr(connection, 'user', None)
        return 'Admin' if u is not None and u.is_admin else 'Nutzer'

    @websocket_api.websocket_command({vol.Required('type'): DOMAIN + '/not_aus', vol.Optional('bereich', default='akku'): vol.In(BEREICHE)})
    @websocket_api.async_response
    async def ws_not_aus(hass, connection, msg) -> None:   # SCHUTZ_V1: jeder angemeldete Nutzer (Entscheidung 24.11.); WP_ANHALTEN_V1: bereich wp ebenso
        if msg['bereich'] == 'wp':   # WP_ANHALTEN_V1
            if not await wp_bekannt(hass):   # ein Motor ohne WP-Sperre hielte sonst den Akku an
                connection.send_result(msg['id'], {'ok': False, 'grund': WP_UNBEKANNT})
                return
            await _schutz(connection, msg, PFAD_NOT_AUS, wp_body(_von(connection), _rolle(connection)))
            return
        if msg['bereich'] == 'nur_zeigen':   # NUR_ZEIGEN_V1
            if not await nur_zeigen_bekannt(hass):
                connection.send_result(msg['id'], {'ok': False, 'grund': NUR_ZEIGEN_UNBEKANNT})
                return
            await _schutz(connection, msg, PFAD_NOT_AUS, {'von': _von(connection), 'bereich': 'nur_zeigen'})
            return
        await _schutz(connection, msg, PFAD_NOT_AUS, {'von': _von(connection)})

    @websocket_api.websocket_command({vol.Required('type'): DOMAIN + '/not_aus_aufheben', vol.Optional('bereich', default='akku'): vol.In(BEREICHE)})
    @websocket_api.require_admin
    @websocket_api.async_response
    async def ws_not_aus_aufheben(hass, connection, msg) -> None:   # SCHUTZ_V1: nur Admin; WP_ANHALTEN_V1: bereich wp ebenso nur Admin
        if msg['bereich'] == 'wp':   # WP_ANHALTEN_V1
            if not await wp_bekannt(hass):   # ein Motor ohne WP-Sperre hoebe sonst den Akku-Not-Aus auf
                connection.send_result(msg['id'], {'ok': False, 'grund': WP_UNBEKANNT})
                return
            await _schutz(connection, msg, PFAD_NOT_AUS_AUFHEBEN, wp_body(_von(connection)))
            return
        if msg['bereich'] == 'nur_zeigen':   # NUR_ZEIGEN_V1
            if not await nur_zeigen_bekannt(hass):
                connection.send_result(msg['id'], {'ok': False, 'grund': NUR_ZEIGEN_UNBEKANNT})
                return
            await _schutz(connection, msg, PFAD_NOT_AUS_AUFHEBEN, {'von': _von(connection), 'bereich': 'nur_zeigen'})
            return
        await _schutz(connection, msg, PFAD_NOT_AUS_AUFHEBEN, {'von': _von(connection)})

    @websocket_api.websocket_command({vol.Required('type'): DOMAIN + '/scharf_setzen', vol.Required('stellweg'): str, vol.Required('scharf'): bool})
    @websocket_api.require_admin
    @websocket_api.async_response
    async def ws_scharf_setzen(hass, connection, msg) -> None:   # SCHUTZ_V1: nur Admin; ein Nein des Motors (409) ist ein Ergebnis {ok: false, grund}
        k = _geladen(hass)
        if k is None or msg['stellweg'] not in k.stellwege:
            connection.send_result(msg['id'], {'ok': False, 'grund': 'unbekannt: %s' % msg['stellweg'][:40]})
            return
        await _schutz(connection, msg, PFAD_SCHARF, {'stellweg': msg['stellweg'], 'scharf': msg['scharf'], 'von': _von(connection)})

    @websocket_api.websocket_command({vol.Required('type'): DOMAIN + '/aendern_vormerken', vol.Required('rolle'): str})
    @websocket_api.require_admin
    @websocket_api.async_response
    async def ws_aendern_vormerken(hass, connection, msg) -> None:   # REKONF_V1: nur Admin; merkt die Rolle im Speicher vor, sonst nichts
        eintraege = hass.config_entries.async_entries(DOMAIN)
        if _geladen(hass) is None or not eintraege:
            connection.send_result(msg['id'], {'ok': False, 'grund': 'Eintrag nicht geladen'})
            return
        kat = await hass.async_add_executor_job(katalog_lesen)
        ok, grund = _rekonf.rolle_gueltig(kat, msg['rolle'])
        if not ok:
            connection.send_result(msg['id'], {'ok': False, 'grund': grund})
            return
        if not _rekonf.merken(hass.data.setdefault(_rekonf.VORMERK, {}), connection.user.id, msg['rolle'], time.monotonic()):
            connection.send_result(msg['id'], {'ok': False, 'grund': 'nicht vorgemerkt'})
            return
        connection.send_result(msg['id'], {'ok': True, 'eintrag': eintraege[0].entry_id, 'gilt_s': _rekonf.VORMERK_S})

    websocket_api.async_register_command(hass, ws_anzeige)
    websocket_api.async_register_command(hass, ws_plan)
    websocket_api.async_register_command(hass, ws_lernen)
    websocket_api.async_register_command(hass, ws_lernen_ausnahme)   # LERNKARTE_V1
    websocket_api.async_register_command(hass, ws_stellt)   # STELLJOURNAL_V1
    websocket_api.async_register_command(hass, ws_stellt_gesehen)   # GESEHEN_TEST_V1
    websocket_api.async_register_command(hass, ws_baender)   # BAENDER_V1
    websocket_api.async_register_command(hass, ws_kosten)   # KOSTEN_V1
    websocket_api.async_register_command(hass, ws_pv_rueckblick)   # PV_RUECKBLICK_V1
    websocket_api.async_register_command(hass, ws_anordnung_speichern)
    websocket_api.async_register_command(hass, ws_not_aus)
    websocket_api.async_register_command(hass, ws_not_aus_aufheben)
    websocket_api.async_register_command(hass, ws_scharf_setzen)
    websocket_api.async_register_command(hass, ws_aendern_vormerken)   # REKONF_V1
    hass.data[_WS] = True   # erst nach dem Anmelden (Zweitpruefer e1912b Nr. 9)


async def einrichten(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Aus async_setup_entry: ohne motor.json nichts; sonst Koordinator, Entities, Seite."""
    pfad = hass.config.path(*DATEI)
    await adresse_nachholen(hass, entry, pfad)   # ADRESSE_NACHHOLEN_V1
    if isinstance(entry.data.get('adresse'), str):   # V3: Eintrag aus der Discovery der App
        adresse, fehler, da = adresse_pruefen(entry.data['adresse'])
        fehler = fehler.replace('motor.json', 'Adresse aus der App', 1) if fehler else None
    else:
        adresse, fehler, da = await hass.async_add_executor_job(adresse_lesen, pfad)
    if not da:
        LOGGER.debug('Gesicht aus: %s fehlt', pfad)
        if ADRESSE_NACHHOLEN and not isinstance(entry.data.get('adresse'), str):
            nachholen_takt(hass, entry, pfad)   # NACHHOLEN_TAKT_V1: die App kann spaeter kommen
        return
    if fehler:
        LOGGER.error('Gesicht: %s (%s) -- alle Entities nicht verfuegbar', fehler, pfad)
    k = MotorKoordinator(hass, entry, adresse, fehler)
    try:   # PROFIL_MERK_V1: der Merk-Stand vor der ersten Abfrage (nach einem HA-Start ohne Motor-Antwort schuetzt er)
        from homeassistant.helpers.storage import Store
        k.profil_store = Store(hass, PROFIL_STORE_FASSUNG, PROFIL_STORE)
        k.profil_merk = profil_geladen(await k.profil_store.async_load())
    except Exception as x:   # noqa: BLE001 -- ein kaputter Store kostet nie den Eintrag; dann wie V17
        k.profil_merk = {'geraete': {}}
        LOGGER.error('Gesicht: Merk-Stand des Schutzes nicht lesbar -- %s', type(x).__name__)
    k.plan_datei = None if isinstance(entry.data.get('adresse'), str) else pfad   # PLAN_MOTOR_V1: plan nur am Eintrag aus motor.json (wie steller)
    k.stellwege = await hass.async_add_executor_job(katalog_stellwege)   # SCHUTZ_V1
    if not k.stellwege:
        LOGGER.error('Gesicht: Katalog ohne Stellweg mit Test (%s) -- nur der Not-Aus entsteht', KATALOG_DATEI)
    await k.async_refresh()   # kein first_refresh: ist der Motor beim Start weg, entstehen die Entities trotzdem (nicht verfuegbar)
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = k
    k.aussen = AussenWaechter(hass, entry, k)   # SCHUTZ_AUSSEN_V1: vor den Entities (der binary_sensor liest ihn)
    weitere, sfehler = await hass.async_add_executor_job(steller_lesen, pfad, adresse)   # STELLER_MOTOR_V1
    if weitere and (isinstance(entry.data.get('adresse'), str) or fehler):   # Nachbesserung ZP 8: dann kein Steller-Motor, aber laut
        grund = 'gilt nur am Eintrag aus motor.json' if isinstance(entry.data.get('adresse'), str) else 'Adresse des Hauptmotors ung\u00fcltig'
        sfehler = sfehler + [(n, STELLER_KAPUTT % (SCHUTZ_NAMEN.get(n, n), grund)) for wege in weitere.values() for n in wege]
        weitere = {}
    k.steller_fehler = sfehler
    for t in sfehler:
        LOGGER.error('Gesicht: %s', t)
    if weitere:
        for a2, wege in weitere.items():
            k2 = MotorKoordinator(hass, entry, a2, None)
            k2.steller_wege = wege
            name = STELLER_WER % _aufzaehlung([SCHUTZ_NAMEN.get(n, n) for n in wege])
            await k2.async_refresh()
            k2.aussen = AussenWaechter(hass, entry, k2, nur=wege, hoerer=k.aussen.hoerer, name=name)
            k.steller.append((name, k2))
    await hass.config_entries.async_forward_entry_setups(entry, PLATTFORMEN)
    if ANZEIGE_APP:   # ANZEIGE_APP_V1: gleich beim Laden, danach nach jeder Abfrage geprueft
        if k.last_update_success:
            await anzeige_frisch(hass, k)
        entry.async_on_unload(k.async_add_listener(lambda: anzeige_takt(hass, k)))
    if REGISTRY_PUTZ:   # REGISTRY_PUTZ_V1: nach jeder Abfrage des Hauptmotors (auch beim Laden: die vorhandenen Leichen nach der Karenz)
        entry.async_on_unload(k.async_add_listener(lambda: putz_lauf(hass, entry, k)))
    k.aussen.start()   # SCHUTZ_AUSSEN_V1: zaehlt ab dem ersten Fehlversuch
    for _n, k2 in k.steller:   # STELLER_MOTOR_V1
        k2.aussen.start()
    try:   # eine kaputte Seite kostet nie die Entities oder den Eintrag (Zweitpruefer 1: sonst SETUP_ERROR, Koordinator steht, Werte frieren ein)
        _ws_anmelden(hass)
        await _seite(hass, entry)
    except Exception as x:   # noqa: BLE001
        LOGGER.error('Gesicht: Seite %s nicht angelegt -- %s: %s', PANEL_PFAD, type(x).__name__, x)


# WEG_ZURUECK_V1, APP_LEER_V1 (24.12.2026, P1-B44): Integration geloescht oder App neu installiert -- was die App an Akku, Waermepumpe oder Schalter gestellt hatte, blieb fuer immer
# stehen (Akku gesperrt, ohne sichtbaren Grund). Rueckweg: WEG_ZURUECK = False bzw. APP_LEER = False.
WEG_ZURUECK = True
APP_LEER = True
LEER_MAL = 20   # Versuche, je Antwort der App einer (rund zehn Minuten)
WEG_MAL, WEG_PAUSE_S = 3, 10   # beim Loeschen: so oft wird die App gefragt (sie startet vielleicht gerade neu)
WEG_APP_S, WEG_MERK_S = 75, 90   # laenger haelt das Loeschen nie auf


async def app_ohne_anlage(hass: HomeAssistant, adresse: str | None) -> bool | None:
    """APP_LEER_V1: sagt die App ausdruecklich, dass keine Anlage uebernommen ist? True nur bei anzeige null; False, wenn sie eine hat oder den Pfad nicht kennt (404: aeltere
    Fassung); None, wenn sie nicht antwortet. Wirft nie."""
    try:
        a = await motor_holen(async_get_clientsession(hass), adresse or '', PFAD_ANZEIGE)
    except UpdateFailed as x:
        return False if 'HTTP 404' in str(x) else None
    except Exception:   # noqa: BLE001
        return None
    return a.get('fehler') is not True and 'anzeige' in a and a['anzeige'] is None


async def merk_zurueck(hass: HomeAssistant, merk: dict[str, Any], weiter: Any = None) -> tuple[list[str], bool]:
    """Aus dem Merk-Stand zurueck, was die App gestellt hatte und der Schutz noch nicht erledigt hat: Entities, Schrittfolgen, evcc -> (Saetze, alles erledigt?).
    Dieselben Ziele und Pruefungen wie im 18-Minuten-Schutz: was ein Mensch seitdem geaendert hat, bleibt."""
    q = geraete_quelle(None, merk, fertig_geladen(merk))
    ziele, ohne = geraete_ziele(q)
    erg = await geraete_stellen(hass, ziele, weiter)
    saetze, gut = geraete_saetze(ziele[:len(erg)], erg) + ohne, len(erg) == len(ziele) and all(e.get('wie') != 'fehler' for e in erg)
    kand = profil_kandidaten({'geraete': merk.get('geraete') or {}})
    kat = await hass.async_add_executor_job(_katalog_lesen) if kand else None
    for i, e in kand.items():
        schritte, grund = profil_folge(kat, e)
        name = geraet_name(e, i)
        r_ = await profil_halten(hass, e, schritte) if schritte is not None else []
        saetze.append(PROFIL_T_KAPUTT % (name, grund) if schritte is None else profil_satz(name, r_))
        gut = gut and all(x.get('wie') != 'fehler' for x in r_)
    ev, sitzung = evcc_quelle(None, merk, time.time()), async_get_clientsession(hass)
    for z in waerme_faellig(ev, None, True, evcc_stand(merk, 'evcc_waerme'), time.monotonic())[0]:
        r = {'ok': False, 'wie': 'fehler', 'ist': z['fehler']} if z.get('fehler') else await waerme_aus(sitzung, z['url'], z['nr'])
        saetze.append(waerme_satz(z, r))
        gut = gut and r.get('wie') != 'fehler'
    for z in rahmen_faellig(ev, None, True, evcc_stand(merk, 'evcc_rahmen'), time.monotonic())[0]:
        r = {'ok': False, 'wie': 'ohne', 'ist': z['fehler']} if z.get('fehler') else await rahmen_zurueck(sitzung, z['url'], z['felder'])
        saetze.append(rahmen_satz(z, r))
        gut = gut and r.get('wie') != 'fehler'
    return saetze, gut


def weg_wege(z: Any, nur: list[str] | None = None) -> list[str]:
    """WEG_ZURUECK_V1: die Stellwege, an denen dieser Motor stellt: stellt_hier, oder eingeschaltet mit Treiber (die Waermepumpe ueber evcc meldet stellt_hier nicht). Rein."""
    w = (z.get('schutz') or {}).get('stellwege') if isinstance(z, dict) and isinstance(z.get('schutz'), dict) else None
    return sorted(n for n, e in (w if isinstance(w, dict) else {}).items() if isinstance(e, dict) and (nur is None or n in nur)
                  and (e.get('stellt_hier') is True or (e.get('scharf') is True and e.get('marker') is True)))


async def weg_motor(hass: HomeAssistant, adresse: str, haupt: str, nur: list[str] | None) -> bool:
    """WEG_ZURUECK_V1: ein Motor zeigt danach nur noch (NUR_ZEIGEN_V1); kennt er das nicht, geht jeder Stellweg, an dem er stellt, von der Automatik. Er stellt sein Geraet selbst zurueck -> True, wenn das sicher geschieht.
    False: er antwortet nicht, er stellt nirgends, seine Schleife steht oder er nimmt einen Befehl nicht an."""
    sitzung, von, z = async_get_clientsession(hass), 'Integration gel\u00f6scht'[:VON_MAX], None
    for i in range(WEG_MAL):
        if i:
            await asyncio.sleep(WEG_PAUSE_S)
        try:
            z = await motor_holen(sitzung, adresse, PFAD_ZUSTAND)
            break
        except UpdateFailed:
            continue
    if z is None:
        LOGGER.warning('Die Integration ist entfernt, die App hat es nicht erfahren; sie schaltet weiter, bis du sie stoppst')
        return False
    wege, zeigt = weg_wege(z, nur), isinstance(z.get('schutz'), dict) and isinstance(z['schutz'].get('nur_zeigen'), bool)
    if not wege and not zeigt:
        return False
    s = await schluessel_app(hass, haupt, await hass.async_add_executor_job(schluessel_lesen, hass.config.path(*SCHLUESSEL_DATEI)))   # neu installierte App: ihr Schluessel ist ein anderer
    if s is None:
        LOGGER.error('Eintrag geloescht: die App stellt weiter -- Schl\u00fcssel fehlt')
        return False

    async def einer(n: str) -> bool:
        try:
            if n == 'nur_zeigen':   # NUR_ZEIGEN_V1: alles auf einmal; nach dem Wiedereinrichten steht "Ab jetzt stellen" oben auf der Seite, die Schalter bleiben, wie sie waren
                r = await motor_senden(sitzung, adresse, PFAD_NOT_AUS, {'von': von, 'bereich': 'nur_zeigen'}, s)
            else:
                r = await motor_senden(sitzung, adresse, PFAD_SCHARF, {'stellweg': n, 'scharf': False, 'von': von}, s)
            grund = None if r.get('ok') is not False else str(r.get('grund'))
        except Exception as x:   # noqa: BLE001  -- jeder Fehler steht mit Namen im Log
            grund = str(x) or type(x).__name__
        if grund is None:
            LOGGER.info('Eintrag geloescht: %s', 'die App zeigt nur noch' if n == 'nur_zeigen' else n + ' nicht mehr nach Plan')
        else:
            LOGGER.error('Eintrag geloescht: %s stellt weiter -- %s', n, grund)
        return grund is None
    erg = await asyncio.gather(*(einer(n) for n in (['nur_zeigen'] if zeigt else wege)))
    alter = z.get('herzschlag_alter_s') if isinstance(z, dict) else None
    return bool(wege) and all(erg) and not (isinstance(alter, (int, float)) and alter > HERZ_GRENZE_S)


async def vor_dem_loeschen(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """WEG_ZURUECK_V1 (P1-B44): wird der letzte Eintrag geloescht, haelt danach niemand mehr Wache (Schutz und Merk-Stand gehen mit). Darum vorher an jedem Stellweg
    dasselbe wie "Automatik, nach Plan aus", auch an den Steller-Motoren: die App stellt ihr Geraet selbst zurueck und schaltet nicht weiter. Nie "anhalten": das haelt die
    Waermepumpe AUS, und danach schaltet sie niemand mehr ein. Geschieht das nicht sicher (App entfernt, neu installiert, nimmt den Befehl nicht an), gilt der Merk-Stand.
    Wirft nie, haelt das Loeschen hoechstens WEG_APP_S + WEG_MERK_S auf."""
    if not WEG_ZURUECK:
        return
    gut = False
    try:
        pfad = hass.config.path(*DATEI)
        if isinstance(entry.data.get('adresse'), str):
            adresse, fehler, _da = adresse_pruefen(entry.data['adresse'])
            weitere: dict[str, list[str]] = {}
        else:
            adresse, fehler, _da = await hass.async_add_executor_job(adresse_lesen, pfad)
            weitere, _sf = await hass.async_add_executor_job(steller_lesen, pfad, adresse)
        if adresse and not fehler:
            async with asyncio.timeout(WEG_APP_S):
                erg = await asyncio.gather(weg_motor(hass, adresse, adresse, None), *(weg_motor(hass, a, adresse, w) for a, w in weitere.items()), return_exceptions=True)
            gut = erg[0] is True
    except Exception as x:   # noqa: BLE001
        LOGGER.error('Eintrag geloescht: die App nicht erreicht -- %s', type(x).__name__)
    if gut:
        return
    try:
        from homeassistant.helpers.storage import Store
        async with asyncio.timeout(WEG_MERK_S):
            merk = profil_geladen(await Store(hass, PROFIL_STORE_FASSUNG, PROFIL_STORE).async_load())
            saetze, _gut = await merk_zurueck(hass, merk)
        LOGGER.info('Eintrag geloescht, aus dem gemerkten Stand: %s', '; '.join(saetze) or 'nichts zu stellen')
    except Exception as x:   # noqa: BLE001
        LOGGER.error('Eintrag geloescht: nichts zurueckgestellt -- %s', type(x).__name__)


async def entladen(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Aus async_unload_entry: die Seite geht ueber async_on_unload mit."""
    if entry.entry_id not in hass.data.get(DOMAIN, {}):
        return True
    ok = await hass.config_entries.async_unload_platforms(entry, PLATTFORMEN)
    if ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
    return ok
