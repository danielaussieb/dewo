#!/usr/bin/env python3
# -*- coding: ascii -*-
"""schreibtor.py -- SCHREIBTOR_V1 (07.12.2026, Buendel e4312c, RESTPLAN P3 Teil A, Auftrag BAU_2026-12-39 Abschnitt 1.2). Abgelegt: nichts
startet es, kein Leser, nichts scharf. Rueckweg: ein --zurueck e4312c.

Die EINE Schreibstelle der App zu Home Assistant: ein eigener PROZESS zwischen einem stellenden Skript und HA. Das Lesetor bleibt rein lesend
(es legt Zustaende nur ab); geschrieben wird nur hier, und nur an die Stellglieder eines Stellwegs, der gerade scharf ist. Nur dieser Prozess
kennt den echten Zugang (aus einem Dateideskriptor, nie Umgebung, Argument, Datei, Log oder Antwort); die Skripte bekommen nur die Adresse
http://127.0.0.1:<port>. Der Prozess bindet nur 127.0.0.1.

Regeln (das Anfrageziel wird roh aus der Anfragezeile geprueft, nie dekodiert):
  1. Pfad: beginnt mit genau einem '/', nur druckbares ASCII, kein '..', '//', '%', '#', '?', '\\' (also auch keine Query, keine absolute URL)
     -> sonst 403.
  2. Erlaubt ist nur POST /api/services/<domain>/<dienst> fuer ein Stellglied aus STELLGLIEDER (je Stellweg: Rollen-Schluessel, Domain,
     Dienst, Wertfeld). Die Entity kommt aus den Rollen des Standorts (basis.anlage.ent, Ordner --anlage), nie aus einem Namen; eine Rolle,
     die sich nicht aufloesen laesst (oder deren Entity nicht zur Domain passt), sperrt nur ihr Glied (Grund in der Auskunft). Die Zuordnung
     wird neu gelesen, sobald sich anlage.json oder katalog.json aendern.
  3. Koerper (Content-Length 1..4096, kein Transfer-Encoding): ein JSON-Objekt mit genau 'entity_id' (die Entity des Glieds, ein String) und
     genau dem Wertfeld des Glieds -- option: String 1..100 druckbares ASCII; value: endliche Zahl 0..10000 (bool ist keine Zahl). Kein
     JSON, NaN/Infinity: 400. Alles andere: 403. Nie weitergereicht.
  4. Scharf: --scharf-datei wird JE ANFRAGE frisch gelesen (JSON {"fassung": 1, "stellwege": {"<stellweg>": {"scharf": true, "bis": <epoch s>,
     "grund": "..."}}}); fail-closed: fehlt, unlesbar, keine regulaere Datei, kein Objekt, falsche Fassung, scharf nicht genau true, bis fehlt,
     keine Zahl, abgelaufen oder mehr als BIS_MAX_S in der Zukunft -> 403 mit Grund. Die Datei schreibt die App (nicht dieses Werkzeug).
  5. Weitergereicht: POST <ziel><pfad> mit dem echten Zugang (Authorization: Bearer) und Content-Type application/json, Koerper kanonisch neu
     serialisiert; Status und Koerper von HA zurueck. Frist FRIST_HA s; Fehler oder Zeitablauf -> 502, gezaehlt.
  6. Einziges GET: /schreibtor/zustand (Auskunft, ohne Zugang). Jede andere Methode oder jeder andere Pfad: 403 {"message": "Schreibtor: gesperrt"}.
Fehlerkanal (unabhaengig vom Betriebsmodus): jede Anfrage als eine JSON-Zeile mit echtem Zeitstempel (Ortszeit mit Offset) in
<kanal>/schreibtor.jsonl (Methode, Pfad ohne Query, entity_id, entscheidung durch|gesperrt|fehler, grund, ha_status); ueber KANAL_MAX Bytes
rotiert nach schreibtor.jsonl.1. Dazu <kanal>/schreibtor_zustand.json (atomar, beim Start und nach jeder Anfrage): version, start, pid, port,
zaehler {durch, gesperrt, fehler}, letzte_sperre, letzter_fehler, glieder je Stellweg (Entity oder Grund), scharf je Stellweg (mit Grund).

Aufruf:
  python3 -B schreibtor.py --dienst --ziel URL --zugang-fd N --anlage DIR --scharf-datei PFAD --kanal DIR [--port 8773]
      [--gen24-host HOST[:PORT] --gen24-fd N] [--schreiber-datei PFAD] [--waechter-namen PFAD]   (SCHREIBTOR_V2, ZUSTAND_V1, WNAMEN_V1)
  python3 -B schreibtor.py --selbsttest      (HA-Attrappe im selben Prozess auf Loopback, Zugang ueber eine Pipe)
Nur Standardbibliothek, Python >= 3.8.

SCHREIBTOR_V2 (07.12.2026, Buendel e4812b, RESTPLAN P4-A1, Auftrag BAU_2026-12-43 N2, Chronik SESSION_2026-12-42_P4 F5): ein zweites Ziel
/gen24/<pfad> fuer die Gen24-Gruppe (Stellwege hausakku und ladeziel). Abgelegt: nichts startet es mit diesem Ziel (start.py kommt mit P4-A2).
  G1. Das Tor allein kennt das Gen24-Passwort: --gen24-fd N (Pipe bis EOF wie der HA-Zugang, nie Umgebung, Argument, Datei, Log oder Antwort),
      dazu --gen24-host HOST[:PORT] (ohne http://) und --gen24-user (Vorgabe customer). Es meldet sich selbst per Digest an (basis.gen24.Gen24,
      dieselbe Sitzung fuer alle Anfragen, eine Anfrage zugleich); die Skripte sprechen ohne Passwort mit http://127.0.0.1:<port>/gen24
      (basis.gen24 GEN24_TOR_V1). Ohne --gen24-host/--gen24-fd: jede /gen24-Anfrage 403 'Gen24-Ziel nicht eingerichtet'.
  G2. Erlaubt lesend (immer, ohne Koerper): GET /gen24 + /api/commands/Login, /api/commands/Logout, /api/config/batteries,
      /api/config/timeofuse, /components/readable. Alles andere unter /gen24 -> 403 (auch HEAD, PUT, DELETE, andere Pfade).
  G3. POST /gen24/api/config/batteries: ein Objekt (1..GEN24_FELDER_MAX Felder) nur aus GEN24_FELDER, je Feld Typ und Bereich wie die Werkzeuge
      (gen24_soc_set: BAT_M0_SOC_MODE nur 'manual', BAT_M0_SOC_MIN 0..60, BAT_M0_SOC_MAX 20..100 ganzzahlig; gen24_backup_set:
      HYB_BACKUP_RESERVED, HYB_BACKUP_CRITICALSOC 5..95 ganzzahlig -- Stellweg ladeziel; byd_manager --restore: HYB_EM_MODE 0..2,
      HYB_EM_POWER -20000..20000 ganzzahlig, HYB_EVU_CHARGEFROMGRID bool -- Stellweg hausakku, Liste erweitert, Grund: der Rueckweg des
      Hausakkus schreibt diese drei). Jeder Stellweg, dem ein Feld gehoert, muss scharf sein; sonst 403.
  G4. POST /gen24/api/config/timeofuse: genau {"timeofuse": [...]} mit 0..TOU_MAX Eintraegen, je genau Active (bool), Power (ganzzahlig
      0..TOU_POWER_MAX W), ScheduleType (CHARGE_MIN, CHARGE_MAX, DISCHARGE_MAX -- nie DISCHARGE_MIN), TimeTable {Start, End} (HH:MM, 00:00..23:59),
      Weekdays (genau Mon..Sun, je bool) -- das Format von byd_manager (_fenster, nur_daten); nur bei scharfem hausakku.
  G5. Die Antwort des Gen24 geht mit Status und Koerper (hoechstens 1 MB, Content-Type application/json) zurueck, nie seine Kopfzeilen (keine
      Herausforderung); enthaelt sie das Passwort, 502. Gen24 nicht erreichbar -> 502, gezaehlt. Kanal wie V1 (Felder im Grund).
  G6. STELLGLIEDER (HA-Seite) bekommt die Gruppe: ladeziel = die Slider *_ziel und die Zeugen des Deckels; gen24 (GRUPPEN: scharf, sobald
      hausakku ODER ladeziel scharf ist) = die Spiegel der Grenzen und die Ausgaben der Polls (gen24_config_poll, gen24_backup_set --read,
      byd_fronius_poll), weil sie unter beiden Stellwegen geschrieben werden; input_text.set_value value ist ein Text (wie deckel_zeuge.py schreibt).
Rueckweg: ein --zurueck e4812b (V1 zurueck).

SCHREIBTOR_V3 (09.12.2026, Buendel e5412a, Auftrag BAU_2026-12-47, Vertrag SCHNITT_47 Abschnitt 2): ZUSTAND_V1 -- der Schreibweg fuer Zustaende
und die Dienste der Leser. Abgelegt: nichts startet es mit --schreiber-datei (start.py V11 kommt im selben Paket). Rueckweg: ein --zurueck e5412a.
  Z0. --schreiber-datei PFAD wird JE ANFRAGE frisch gelesen (JSON {"fassung": 1, "schreiber": {"<name>": {"an": true, "bis": <epoch s>,
      "grund": "..."}}}), fail-closed wie die scharf-Datei (fehlt, unlesbar, kein Verweis, keine regulaere Datei, falsche Fassung, an nicht
      genau true, bis fehlt/abgelaufen/mehr als BIS_MAX_S voraus -> 403 mit Grund). Ohne --schreiber-datei: jede Zustands-Anfrage 403
      'Schreiber nicht eingerichtet'; jede andere Anfrage wie V2 (auch die Dienste der Leser: dann kein Stellglied -> 403 wie V2).
  Z1. Regel Z: POST /api/states/<eid>, eid nur [a-z_]+.[a-z0-9_]+; Content-Length 1..ZUSTAND_MAX (sonst 413); Koerper ein JSON-Objekt mit
      GENAU state (Text 0..ZUSTAND_TEXT_MAX Zeichen oder endliche Zahl, kein bool) und attributes (Objekt, kein Schluessel laenger als
      ATTR_SCHLUESSEL_MAX); kein JSON, NaN/Infinity -> 400, sonst 403. Die eid muss in ZUSTAENDE einem Schreiber gehoeren, der laut
      Schreiber-Datei gerade an ist. Weiter: POST <ziel>/api/states/<eid> mit dem echten Zugang, Koerper kanonisch neu, das Tor setzt
      attributes['herkunft'] = 'app' (ueberschreibt ein mitgebrachtes). Status und Koerper von HA zurueck.
  Z2. ZUSTAENDE je Schreiber: ('rolle', <Katalog-Schluessel>) ueber basis.anlage.ent im Ordner --anlage (wie STELLGLIEDER, neu gelesen bei
      Aenderung von anlage.json/katalog.json) oder ('eid', <fester Name einer Entity, die unser Werkzeug selbst anlegt>). Gehoert eine eid
      zwei Schreibern (Zustaende und schreibende Dienste der Leser zusammen), sperrt das Tor beide Schreiber ganz (Grund in der Auskunft).
      Eine Rolle, die sich nicht aufloesen laesst, sperrt nur ihr Ziel.
  Z3. Regel D: LESER_DIENSTE je Schreiber -- POST /api/services/<domain>/<dienst>, Koerper GENAU {"entity_id"} plus das Wertfeld (falls
      eins genannt); value endliche Zahl LESER_WERT_MIN..LESER_WERT_MAX (kein bool). Nur, wenn der Schreiber an ist. Ein Stellglied geht vor
      (V2 unveraendert).
  Z4. Auskunft GET /schreibtor/zustand zusaetzlich 'schreiber': je Name an, grund, ziele [{rolle|eid, entity_id|grund (, dienst)}],
      zaehler {durch, gesperrt, fehler, letzter_durch {zeit, entity_id, ha_status}}. Kanalzeilen eines Schreibers tragen 'schreiber'
      (Zeilen ohne Schreiber wie V2).

SCHREIBTOR_V4 (10.12.2026, App 0.12.0, Vertrag SCHNITT_49 Abschnitt 1 "Waechter meldet aus der App"; Rueckweg: ein --zurueck e5612a): WNAMEN_V1 --
das Ziel des Waechters. motor/waechter.py schreibt den Namen 'systemcheck' seiner Standort-Tabelle (motor/waechter_namen.json, namen.systemcheck;
weder Rolle noch fester Name). ZUSTAENDE['waechter'] = (('wnamen', 'systemcheck'),): aufgeloest aus der Datei --waechter-namen PFAD (Fassung
WAECHTER_NAMEN_V1, namen.<schluessel> ein String; wie motor/waechter.py Lage.n), neu gelesen, sobald sie sich aendert (wie anlage.json/katalog.json),
nie einem Verweis folgend; Ziel nur ein sensor.* (ZUSTAND_SENSOR_V1). Ohne --waechter-namen, ohne Datei, fremde Fassung oder ohne den Namen: das Ziel
hat einen Grund statt einer Entity (gesperrt wie eine Rolle, die sich nicht aufloesen laesst) -- jede Anfrage an die eid 403 wie in V3. Nennt die
Tabelle eine Entity, die schon Ziel eines anderen Schreibers ist (auch eines Leser-Dienstes ohne Wertfeld), ist der Schreiber gesperrt. Sonst wie V3.

SCHREIBTOR_V5 (12./13.12.2026, App 0.15.0, Bau 1 Geraetekern Strang D1, Vertrag GERAET_V1 par. 0, 2.1, 4; Rueckweg: Schalter GERAETE_GLIEDER unten auf
False -- dann wie V4): GERAETE_GLIEDER_V1 -- die Stellglieder der Geraete. Je Geraet des Standorts mit Steller ha_profil (anlage.json dinge[].geraet,
gelesen ueber basis/geraete_tabelle.py GERAETE_TABELLE_V1 im Ordner --anlage, mit basis.anlage als Gegenprobe des Stellers) ein Stellweg in glieder
(ding_<id> bzw. geraet.stellweg): schalter -> je Kontakt switch.turn_on und switch.turn_off (Koerper GENAU {"entity_id"}), zahl ->
input_number|number.set_value (Koerper GENAU {"entity_id", "value"}, value endliche Zahl im Bereich schalten.bereich des Geraets, nicht 0..10000).
Nie frei: die Tabelle kommt nur aus dem Standort, neu gelesen wie die Rollen (anlage.json/katalog.json geaendert). Erlaubt nur, wenn die scharf-Datei
genau diesen Stellweg scharf nennt (keine Gruppe). Nie zwei Schreiber: ein Geraet an einem Stellweg dieses Tors (STELLGLIEDER, GRUPPEN) oder mit einer
Entity, die schon ein anderes Glied, ein Zustand oder ein Leser-Dienst traegt -> alle seine Glieder gesperrt (Grund in der Auskunft). Ohne Geraete am
Standort: glieder, scharf und jede Antwort wie V4 (byte-gleich). Lesen (Fuehler, automation.* der ha_regel) bleibt Sache des Lesetors (GET
/api/states/<eid> reicht es fuer jede eid durch) -- hier kein GET.
RUECKZUG_V1 (13.12.2026, Zweitpruefung M1, Entscheidung der Hauptsitzung; Rueckweg: Schalter RUECKZUG unten auf False -- dann nur mit scharf):
nennt die scharf-Datei den Stellweg eines Geraets NICHT scharf (Marker weg: Test abgelaufen, Schalter aus, nicht_scharf ...), laesst das Tor an
einem Glied dieses Geraets genau den Rueckzug auf den Normalwert durch -- switch.turn_off (normal aus), set_value genau auf den Normalwert
(normal Zahl) bzw. genau auf die Basis des Treibers (normal basis: <--geraete-heim>/treiber/<stellweg>/basis.json, Feld basis; einfache Datei,
nie einem Verweis folgend; ohne --geraete-heim kein Rueckzug einer Basis). Nie turn_on, nie ein anderer Wert; nur die Glieder der Tabelle (Steller
ha_profil). Der Kanal nennt 'Rueckzug'.
RUECKZUG_V2 (13.12.2026, Zweitpruefung N4): der Rueckzug einer Zahl auf die Basis folgt nicht allein der basis.json im Kettenheim. Das Tor merkt
sich selbst in <--kanal>/geraete_vorher.json (Ordner des Tors, root 0700, ausserhalb des Kettenheims; Datei 0600) je Stellglied die Werte, die
unmittelbar VOR einem scharfen set_value standen (GET /api/states/<eid> mit dem Zugang des Tors; hoechstens VORHER_MAX je Stellglied, nicht aelter
als VORHER_TAGE). Ein Rueckzug auf die Basis ist nur erlaubt, wenn der Wert gleich basis.json UND einer dieser Werte ist; jeder Rueckzug einer
Zahl hoechstens RUECKZUG_JE_STUNDE je Stunde und Stellglied. Schalter wie RUECKZUG_V1 (nur turn_off). Ohne Geraete: keine Datei, nichts anders.

SCHREIBTOR_V7 (15.12.2026, Paket 13 / Bau 2b Strang B, BAU2B_V1 NORMAL_AN_V1; Rueckweg: Schalter RUECKZUG_AN unten auf False -- dann wie V6):
RUECKZUG_AN_V1 -- ein Schalter-Geraet mit schalten.normal 'an' (Haushaltsgeraet start_planen; geraete_tabelle.normal_lesen -> 'an', NORMAL_AN_TOR_V1):
ohne scharf laesst das Tor turn_on als Rueckzug durch, mit denselben Grenzen wie die Zahl (RUECKZUG_V2): nur, wenn das Tor selbst vor einem scharfen
turn_off dieses Glieds den Zustand 'on' gelesen und gemerkt hat (geraete_vorher.json, Wert 1.0, hoechstens 7 Tage), hoechstens RUECKZUG_JE_STUNDE je
Stunde und Glied. turn_off ohne scharf an einem Geraet mit Normal 'an' bleibt gesperrt (der Normalzustand ist an). Nie fuer ein Profil-Glied.
RUECKZUG_AN_STRENG_V1 (15.12.2026, Nachbesserung nach der Zweitpruefung Paket 13, S2; Rueckweg: Schalter RUECKZUG_AN_STRENG unten auf False -- dann
wie V7): das scharfe turn_off an einem Glied mit Normal 'an' geht nur weiter, wenn das Tor davor 'on' gelesen UND gemerkt hat (nachgelesen in
geraete_vorher.json); Zustand unlesbar (Zeitgrenze), nicht 'on' oder Merken gescheitert -> gesperrt mit Grund, das Geraet bleibt an. Sonst kaeme
der Stecker aus und das Tor liesse ohne scharf kein turn_on als Rueckzug mehr durch.
SCHREIBTOR_V6 (13.12.2026, Bau 1b Strang G, Vertrag WP_GERAET.md par. 5; Rueckweg: Schalter PROFIL_GLIEDER in basis/geraete_tabelle.py auf False --
dann gibt ein Profil kein Glied, wie V5): PROFIL_TOR_V1 -- die Glieder eines Geraets mit Profil (WP) kommen aus basis/geraete_tabelle.py V2: je
Entity und Dienst der Profil-Schritte ein Glied -- switch.turn_on/turn_off am Kontakt, switch.turn_off an $fremd_aus (Kontakte anderer Geraete, die
das erlauben; die einzige Entity, die zwei Geraete tragen duerfen, und nur so), number|input_number.set_value (Koerper GENAU entity_id + value, value
eine der Zahlen des Profils an dieser Entity), select.select_option (GENAU entity_id + option, option eines der Woerter des Profils), counter.increment
(GENAU entity_id, nur die Zaehler des Profils). Scharf wie V5 (genau dieser Stellweg). Tragen zwei Geraete dasselbe Glied (turn_off an $fremd_aus und
am eigenen Kontakt), gilt das Glied eines scharfen Stellwegs. persistent_notification.* geht nie durch (kein Glied; ausdruecklich gesperrt).
RUECKZUG_PROFIL_V1: ohne scharf an einem Profil-Glied wie RUECKZUG_V1 turn_off (Normal aus); set_value/select_option nur auf einen Ruhe-Wert (die Werte
der Entity in den Folgen aus/halten.aus -- der Normalwert eines Profil-Glieds; Grund: die Lauf-Parameter duerfen nach einem Rueckzug nicht stehen
bleiben, harte Grenze kein Netzstrom fuer die WP), counter.increment an den Zaehlern des Profils und am Zaehler des Zweigs C (ziel.e.zaehler_heartbeat,
Strang T: der Rueckzug faehrt die Folge aus samt Stopp-Zaehler), je hoechstens RUECKZUG_JE_STUNDE je Stunde und Glied; nie turn_on, nie ein Lauf-Wert.

SCHREIBTOR_V14 (23.12.2026, Paket 46): MELDEWEG_V1 -- die Sensoren, die sonst ueber einen MQTT-Broker nach HA kommen (Schreiber zulieferer: Zeitreihe und
Waermeplan; grundlast: Grundlast, Verbrauch am Bus, Aufnahme der Waermepumpe), gehen an einem Haus ohne Broker durch dieses Tor. Zwei Regeln nur fuer diese
Schreiber (NUR_EIGENE): (1) vor jedem POST liest das Tor den Zustand; steht dort etwas ohne herkunft 'app' (der Sensor eines Brokers, auch unavailable, oder ein
fremder), bleibt er unberuehrt (403); unlesbar -> 502, nie geraten. (2) Kopf X-Schreibtor-Verfall-S (1..9999999) wie expire_after bei MQTT: kommt so lange kein
neuer Wert, setzt das Tor den Zustand auf unavailable (nur, wenn er noch da und von der App ist); gemerkt in <kanal>/verfall.json, ueberlebt den Neustart.
"""
import argparse
import datetime
import http.client
import http.server
import json
import math
import os
import re
import select
import shutil
import socket
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

ABSENDER = True   # ABSENDER_V1. Rueckweg: sed -i 's/^ABSENDER = True/ABSENDER = False/' basis/schreibtor.py
VERSION = 'SCHREIBTOR_V16'   # V16 (27.12.2026): TIBBER_HELFER_WEG_V1 (die vier Helfer von tibber_peak_poll.py schreibt niemand mehr). V15 (Paket 53, 25.12.2026): GERAET_RUECKFALL_V1 (Erneuern der Laufzeit steht nicht im Protokoll). V14 (Paket 46): MELDEWEG_V1 (melden ohne MQTT-Broker), WORT_UMLAUT_V1 (Optionen mit Umlaut), der gemerkte Grundwert uebersteht Uhrsprung, gescheiterten Rueckweg und den Umstieg von einer alten Fassung; ABSENDER_V1 (nennt der Treiber im Kopf X-Stellweg, wer stellt, steht der Eintrag im Journal unter diesem Geraet; durchlassen oder sperren entscheidet das Tor wie bisher); V13 (Paket 45): GRUNDWERT_BLEIBT_V1 (der gemerkte Grundwert wird weder verdraengt noch zu alt, solange der Eingriff steht); V12 (Paket 44): START_KNOPF_JOURNAL_V1 (ein Druck auf den Start-Knopf steht als Start im Journal, ohne Wert und Nachlesen), FERNSTART_TOR_V1 (nie ein Druck ohne scharf), jeder Start ueber ein Skript steht im Journal; STELLJOURNAL_V1 (V11): jede Aenderung an einem Geraet mit vorher, gesetzt, nachgelesen und Grund nach <kanal>/stellt.jsonl (basis/stelljournal.py); GRIFF_SOLL_TOR_V1 (V10, Paket 29): Griff-Glieder der Waermepumpe (basis/wp_ha.py) auch an climate/water_heater.set_temperature (feld temperature, Wert davor = Attribut temperature); AKKU_TOR_V1 (V9): Glieder eines Hausakkus ueber HA-Entities (teil akku), Rueckzug je Entity auf ihren Grundwert; BETRIEBSART_V1 (V8, Paket 24): Glied set_operation_mode/select_option eines Geraets mit Betriebsarten; RUECKZUG_AN_V1 (V7); PROFIL_TOR_V1 (V6); GERAETE_GLIEDER_V1 (V5); WNAMEN_V1 (V4); ZUSTAND_V1 (V3)
HOST = '127.0.0.1'                      # fest: nie ein anderes Netz
PORT = 8773
STELLGLIEDER = {'d2': (('d2.modus', 'select', 'select_option', 'option'),
                       ('d2.last_w', 'number', 'set_value', 'value'),
                       ('d2.ladegrenze', 'number', 'set_value', 'value')),
                'ladeziel': (('regler.gen24_soc_min_ziel', 'input_number', 'set_value', 'value'),   # SCHREIBTOR_V2: die Slider des Deckels
                             ('regler.gen24_soc_max_ziel', 'input_number', 'set_value', 'value'),
                             ('regler.gen24_backup_reserve_ziel', 'input_number', 'set_value', 'value'),
                             ('aus.deckel_pausen_heute', 'input_number', 'set_value', 'value'),   # die Zeugen des Deckels (deckel_zeuge.py)
                             ('aus.deckel_rc1_heute', 'input_number', 'set_value', 'value'),
                             ('aus.deckel_rc2_heute', 'input_number', 'set_value', 'value'),
                             ('aus.deckel_zeuge', 'input_text', 'set_value', 'value')),   # input_text.set_value traegt value (Text), wie deckel_zeuge.py schreibt
                'gen24': (('regler.gen24_soc_min', 'input_number', 'set_value', 'value'),   # SCHREIBTOR_V2: Spiegel und Poll-Ausgaben der Gruppe
                          ('regler.gen24_soc_max', 'input_number', 'set_value', 'value'),
                          ('regler.gen24_backup_reserve', 'input_number', 'set_value', 'value'),
                          ('regler.gen24_backup_warn', 'input_number', 'set_value', 'value'),
                          ('regler.byd_soh', 'input_number', 'set_value', 'value'),
                          ('regler.byd_kapazitaet_ist', 'input_number', 'set_value', 'value'),
                          ('regler.byd_kapazitaet_nutzbar', 'input_number', 'set_value', 'value'),
                          ('regler.byd_wirkungsgrad', 'input_number', 'set_value', 'value'))}
GRUPPEN = {'gen24': ('hausakku', 'ladeziel')}   # SCHREIBTOR_V2: ein Glied der Gruppe ist erlaubt, sobald einer dieser Stellwege scharf ist
SCHARF_NAMEN = ('d2', 'hausakku', 'ladeziel')   # SCHREIBTOR_V2: die Stellwege der scharf-Datei, die das Tor kennt (Auskunft)
GEN24_PRAEFIX = '/gen24'
GEN24_LESEN = ('/api/commands/Login', '/api/commands/Logout', '/api/config/batteries', '/api/config/timeofuse', '/components/readable')
GEN24_SCHREIBEN = ('/api/config/batteries', '/api/config/timeofuse')
GEN24_FELDER = {'BAT_M0_SOC_MODE': ('ladeziel', 'wort', ('manual',)),   # SCHREIBTOR_V2: Feld -> (Stellweg, Art, Bereich)
                'BAT_M0_SOC_MIN': ('ladeziel', 'ganz', (0, 60)),
                'BAT_M0_SOC_MAX': ('ladeziel', 'ganz', (20, 100)),
                'HYB_BACKUP_RESERVED': ('ladeziel', 'ganz', (5, 95)),
                'HYB_BACKUP_CRITICALSOC': ('ladeziel', 'ganz', (5, 95)),
                'HYB_EM_MODE': ('hausakku', 'ganz', (0, 2)),
                'HYB_EM_POWER': ('hausakku', 'ganz', (-20000, 20000)),
                'HYB_EVU_CHARGEFROMGRID': ('hausakku', 'bool', None)}
GEN24_FELDER_MAX = 8
TOU_MAX = 8
TOU_POWER_MAX = 20000
TOU_TYPEN = ('CHARGE_MIN', 'CHARGE_MAX', 'DISCHARGE_MAX')   # ZP S3: DISCHARGE_MIN schreibt kein Werkzeug und keine Sicherung (Zwangsentladung) -- nicht erlaubt
TOU_TAGE = ('Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun')
FRIST_GEN24 = 15.0
GEN24_ANTWORT_MAX = 1 << 20
_CL = re.compile(r'[0-9]{1,7}')   # ZP S2: Content-Length nur ASCII-Ziffern (isdigit liess z. B. hochgestellte durch -> 500)
_HHMM = re.compile(r'^([01][0-9]|2[0-3]):[0-5][0-9]$')
_GEN24_HOST = re.compile(r'^[A-Za-z0-9.-]{1,200}(:[0-9]{1,5})?(/[a-z0-9_]{1,40})?$')   # Host[:Port] des Gen24, Pfad nur fuer die Attrappe
KOERPER_MAX = 4096
SCHARF_MAX = 65536
FRIST_HA = 15.0
FRIST_VORHER = 2.0   # STELLJOURNAL_V1: Netz-Frist je Lesevorgang des Journals
WARTEN_VORHER = 0.4   # STELLJOURNAL_V1: so lange haelt das Lesen des Werts davor einen Stellbefehl hoechstens auf, dann geht er ohne
NACHLESEN_S = (5.0, 25.0, 60.0)   # STELLJOURNAL_V1: Pausen bis zum Nachlesen, bis das Geraet den neuen Wert zeigt
JOURNAL_G24_ALT_S = 900.0   # STELLJOURNAL_V1: ein gelesener Stand des Gen24 gilt so lange als 'vorher'
BIS_MAX_S = 1800.0
WERT_MIN, WERT_MAX = 0.0, 10000.0
OPTION_MAX = 100
KANAL_MAX = 2000000
ZUGANG_FD_MAX = 8192
ZUGANG_FD_S = 10.0
PR_SET_DUMPABLE, PR_GET_DUMPABLE = 4, 3
GESPERRT = 'Schreibtor: gesperrt'
_DIENST = re.compile(r'^/api/services/([a-z_]{1,40})/([a-z_]{1,40})$')
# ZUSTAND_V1: Schreiber -> Ziele; gemessen am Code (POST /api/states der Skripte), nie geraten. waechter: schreibt den Namen 'systemcheck' aus
# seiner Standort-Tabelle (motor/waechter_namen.json), weder Rolle noch fester Name -> V4 WNAMEN_V1: Art 'wnamen' (Datei --waechter-namen).
ZUSTAENDE = {'kaelte_voraus': (('rolle', 'aus.kaelte_voraus'),),
             'zeitstrahl': (('rolle', 'aus.zeitstrahl'),),
             'wp_laeufe': (('rolle', 'aus.wp_letzter_lauf'),),
             'tibber': (('rolle', 'preis.tibber'),),   # ROLLE_PREISE_V1: tibber_peak_poll.py schreibt die Entity der Rolle (kein fester Name im Repository)
             'verteiler': (('rolle', 'aus.verteiler'), ('rolle', 'aus.verteiler_woche'), ('rolle', 'aus.absicht')),   # erst mit Paket 2 an
             'modell': (('rolle', 'aus.modell'),),   # erst mit Paket 2 an
             'zulieferer': (('rolle', 'aus.zeitreihe_plan_48h'), ('rolle', 'aus.waermeplan_48h')),   # MELDEWEG_V1 (V14): zeitreihe.py, waermefelder.py -- nur ohne MQTT-Broker an
             'grundlast': (('rolle', 'haus.grundlast_kw'), ('rolle', 'aus.hausverbrauch_bus'), ('rolle', 'aus.wp_aufnahme')),   # MELDEWEG_V1 (V14): grundlast.py -- nur ohne MQTT-Broker an
             'waechter': (('wnamen', 'systemcheck'),)}   # WNAMEN_V1 (V4): namen.systemcheck der Standort-Tabelle des Waechters
NUR_EIGENE = ('zulieferer', 'grundlast')   # MELDEWEG_V1 (V14): schreiben nur, wo nichts steht oder ein Zustand der App (herkunft)
VERFALL_KOPF = 'X-Schreibtor-Verfall-S'   # MELDEWEG_V1 (V14): Frist in s wie expire_after bei MQTT
VERFALL_DATEI, VERFALL_TAKT_S = 'verfall.json', 10.0
VERFALL_BLEIBT = ('state_class', 'unit_of_measurement', 'device_class', 'icon', 'friendly_name')   # was HA an einem abgelaufenen Sensor stehen laesst
_VERFALL = re.compile(r'[1-9][0-9]{0,6}')
# ZUSTAND_V1 Regel D: Schreiber -> ((art, schluessel, domain, dienst, wertfeld|None), ...); Koerper genau entity_id (+ wertfeld)
LESER_DIENSTE = {'poll_guard': (('rolle', 'puffer.oben_c', 'homeassistant', 'reload_config_entry', None),)}
ZUSTAND_MAX = 1 << 20                     # ZUSTAND_V1: Koerper eines Zustands hoechstens 1 MiB
ZUSTAND_DOMAIN = 'sensor'                 # ZUSTAND_SENSOR_V1 (Zweitpruefer e5412a SOLL 1): ein Zustands-Ziel ist immer ein sensor.* -- eine Rolle der
                                          # Tabelle, die (verbogener Katalog) auf ein Stellglied oder einen Helfer zeigt, sperrt nur ihr Ziel
ZUSTAND_TEXT_MAX = 255                    # ZUSTAND_V1: state als Text hoechstens 255 Zeichen (Grenze von HA)
ATTR_SCHLUESSEL_MAX = 100                 # ZUSTAND_V1: kein Schluessel in attributes laenger
LESER_WERT_MIN, LESER_WERT_MAX = -1.0, 10000.0   # ZUSTAND_V1 Regel D: value der Leser-Dienste
SCHREIBER_DATEI_MAX = 65536               # ZUSTAND_V1
_ZUSTAND = re.compile(r'^/api/states/([a-z_]+\.[a-z0-9_]+)$')   # ZUSTAND_V1
WNAMEN_FASSUNG = 'WAECHTER_NAMEN_V1'      # WNAMEN_V1 (V4): Fassung der Standort-Tabelle des Waechters (wie motor/waechter.py NAMEN_FASSUNG)
WNAMEN_MAX = 1 << 20                      # WNAMEN_V1: groesste Tabelle, die das Tor liest
_EID = re.compile(r'^[a-z_]+\.[a-z0-9_]+$')                       # ZUSTAND_V1
RUECKZUG = True   # RUECKZUG_V1 (V5). Rueckweg: sed -i 's/^RUECKZUG = True/RUECKZUG = False/' basis/schreibtor.py
RUECKZUG_TOL = 1e-6   # RUECKZUG_V1: Gleichheit einer Zahl mit dem Normalwert bzw. der Basis
BASIS_MAX = 4096   # RUECKZUG_V1: Bytes der basis.json des Treibers
VORHER_DATEI = 'geraete_vorher.json'   # RUECKZUG_V2: im Ordner des Tors (--kanal), nie im Kettenheim
VORHER_TAGE, VORHER_MAX = 7, 20        # RUECKZUG_V2: gemerkte Vorher-Werte je Stellglied
RUECKZUG_JE_STUNDE = 3                 # RUECKZUG_V2: Rueckzuege einer Zahl je Stunde und Stellglied
RUECKZUG_AN = True   # RUECKZUG_AN_V1 (V7). Rueckweg: sed -i 's/^RUECKZUG_AN = True/RUECKZUG_AN = False/' basis/schreibtor.py
AKKU_TOR = True   # AKKU_TOR_V1 (V9). Rueckweg: sed -i 's/^AKKU_TOR = True/AKKU_TOR = False/' basis/schreibtor.py -- dann kein Glied eines Akku-Geraets
AKKU_BASIS_DATEI = 'akku_basis.json'   # AKKU_TOR_V1: <--geraete-heim>/treiber/<sw>/akku_basis.json (Eigentuemer basis/akku_ha.py, Fassung AKKU_BASIS_V1)
RUECKZUG_AN_STRENG = True   # RUECKZUG_AN_STRENG_V1 (V7, S2). Rueckweg: sed -i 's/^RUECKZUG_AN_STRENG = True/RUECKZUG_AN_STRENG = False/' basis/schreibtor.py
MELDUNG_DOMAIN = 'persistent_notification'   # PROFIL_TOR_V1 (V6): Meldungen gehen nie durch das Tor (WP_GERAET par. 8)
GERAETE_GLIEDER = True   # GERAETE_GLIEDER_V1 (V5). Rueckweg: sed -i 's/^GERAETE_GLIEDER = True/GERAETE_GLIEDER = False/' basis/schreibtor.py
_GERAETE_ANLAGE = [None]   # GERAETE_GLIEDER_V1: nur der Selbsttest setzt hier eine Attrappe von basis.anlage (sonst das echte Modul)


def jetzt_iso(t=None):
    return datetime.datetime.fromtimestamp(time.time() if t is None else t).astimezone().isoformat(timespec='seconds')


# ------------------------------------------------------ Zugang (wie das Lesetor: ZUGANG_FD_V1, NICHT_AUSLESBAR_V1)
def _prctl(op, arg):
    import ctypes
    libc = ctypes.CDLL(None, use_errno=True)
    r = libc.prctl(ctypes.c_int(op), ctypes.c_ulong(arg), ctypes.c_ulong(0), ctypes.c_ulong(0), ctypes.c_ulong(0))
    return r, ctypes.get_errno()


def nicht_auslesbar():
    """-> None (gesetzt und nachgelesen) oder Grund."""
    try:
        r, e = _prctl(PR_SET_DUMPABLE, 0)
        if r != 0:
            return 'prctl abgelehnt (errno %d)' % e
        return None if _prctl(PR_GET_DUMPABLE, 0)[0] == 0 else 'prctl ohne Wirkung'
    except Exception as x:
        return 'prctl nicht verfuegbar (%s)' % type(x).__name__


def zugang_aus_fd(fd, frist=ZUGANG_FD_S):
    """Zugang aus Dateideskriptor fd bis EOF (hoechstens ZUGANG_FD_MAX Bytes, frist s), fd danach immer zu. -> (zugang, None) | (None, Grund)."""
    if fd < 0 or fd in (0, 1, 2):
        return None, 'Dateideskriptor %d unzulaessig' % fd
    try:
        os.fstat(fd)
    except OSError:
        return None, 'Dateideskriptor %d nicht offen' % fd
    teile, n = [], 0
    try:
        ende = time.monotonic() + frist
        while True:
            rest = ende - time.monotonic()
            if rest <= 0:
                return None, 'kein Ende am Dateideskriptor %d in %g s' % (fd, frist)
            if not select.select([fd], [], [], rest)[0]:
                continue
            x = os.read(fd, 4096)
            if not x:
                break
            n += len(x)
            if n > ZUGANG_FD_MAX:
                return None, 'Zugang am Dateideskriptor %d laenger als %d B' % (fd, ZUGANG_FD_MAX)
            teile.append(x)
    except (OSError, ValueError) as x:
        return None, 'Dateideskriptor %d nicht lesbar (%s)' % (fd, type(x).__name__)
    finally:
        try:
            os.close(fd)
        except OSError:
            pass
    try:
        z = b''.join(teile).decode('ascii').strip()
    except UnicodeDecodeError:
        return None, 'Zugang nicht ASCII'
    if not z or any(not (33 <= ord(c) <= 126) for c in z):
        return None, 'Zugang leer oder mit Leer-/Steuerzeichen'
    return z, None


def ziel_pruefen(url):
    """--ziel: http(s)://host[:port][/pfad] ohne Zugang, Query, Fragment. -> Basis ohne '/' am Ende. ValueError mit festem Text."""
    if not isinstance(url, str) or not url or any(not (33 <= ord(c) <= 126) for c in url) or '?' in url or '#' in url or '@' in url:
        raise ValueError('--ziel: http(s)://host[:port][/pfad] ohne Zugang, Query, Fragment')
    u = urllib.parse.urlsplit(url)
    if u.scheme not in ('http', 'https') or not u.netloc:
        raise ValueError('--ziel: http(s)://host[:port][/pfad] ohne Zugang, Query, Fragment')
    return url.rstrip('/')


# ------------------------------------------------------ Regeln
def regel(methode, roh):
    """-> (art, domain, dienst, grund): art in auskunft | dienst | gesperrt (Pfad roh, nie dekodiert)."""
    if not isinstance(roh, str) or not roh.startswith('/') or roh.startswith('//'):
        return 'gesperrt', None, None, 'Pfad beginnt nicht mit genau einem /'
    if any(not (33 <= ord(c) <= 126) for c in roh) or any(s in roh for s in ('..', '//', '%', '#', '?', '\\')):
        return 'gesperrt', None, None, 'Pfad mit unerlaubten Zeichen'
    if methode == 'GET' and roh == '/schreibtor/zustand':
        return 'auskunft', None, None, None
    if roh == GEN24_PRAEFIX or roh.startswith(GEN24_PRAEFIX + '/'):   # SCHREIBTOR_V2: Ziel /gen24 (G2-G4)
        rest = roh[len(GEN24_PRAEFIX):]
        if methode == 'GET' and rest in GEN24_LESEN:
            return 'gen24_lesen', None, rest, None
        if methode == 'POST' and rest in GEN24_SCHREIBEN:
            return 'gen24_schreiben', None, rest, None
        return 'gesperrt', None, None, 'Gen24: Methode oder Pfad nicht erlaubt'
    m = _DIENST.match(roh)
    if methode == 'POST' and m:
        return 'dienst', m.group(1), m.group(2), None
    mz = _ZUSTAND.match(roh)   # ZUSTAND_V1 Regel Z: nur POST /api/states/<eid>
    if methode == 'POST' and mz:
        return 'zustand', None, mz.group(1), None
    return 'gesperrt', None, None, 'Methode oder Pfad nicht erlaubt'


def _kein_nan(x):
    raise ValueError('NaN/Infinity')


def koerper_lesen(b):
    """-> (dict, None) | (None, (status, grund))."""
    try:
        d = json.loads(b.decode('utf-8'), parse_constant=_kein_nan)
    except (ValueError, UnicodeDecodeError):
        return None, (400, 'Koerper ist kein gueltiges JSON')
    if not isinstance(d, dict):
        return None, (403, 'Koerper ist kein Objekt')
    return d, None


def _wort_ok(v):   # WORT_UMLAUT_V1 (23.12.2026): eine Option am eingerichteten Geraet darf Umlaute tragen (Auswahl aus eigener YAML oder MQTT, etwa 'Ueberschuss laden' mit Umlaut), nie Steuerzeichen
    return isinstance(v, str) and 1 <= len(v) <= OPTION_MAX and not any(ord(c) < 32 or 127 <= ord(c) < 160 for c in v)


def wert_pruefen(feld, v, domain=None):
    """-> None (passt) oder Grund. SCHREIBTOR_V2: input_text.set_value value ist ein Text (domain)."""
    if feld == 'option':
        if not isinstance(v, str) or not 1 <= len(v) <= OPTION_MAX or any(not (32 <= ord(c) <= 126) for c in v):
            return 'option: Text 1..%d druckbares ASCII' % OPTION_MAX
        return None
    if domain == 'input_text':   # SCHREIBTOR_V2: input_text.set_value value (Zeuge des Deckels), 0..255 Zeichen wie input_text, ohne Steuerzeichen
        if not isinstance(v, str) or len(v) > 255 or any(ord(c) < 32 or ord(c) == 127 for c in v):
            return 'value (input_text): Text 0..255 Zeichen ohne Steuerzeichen'
        return None
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(float(v)) or not WERT_MIN <= float(v) <= WERT_MAX:
        return 'value: endliche Zahl %g..%g' % (WERT_MIN, WERT_MAX)
    return None


def scharf_lage(pfad, stellweg, jetzt=None):
    """-> (True, Text) nur, wenn die Datei den Stellweg jetzt scharf nennt; sonst (False, Grund). Fail-closed bei jedem Fehler."""
    jetzt = time.time() if jetzt is None else jetzt
    try:
        fd = os.open(pfad, os.O_RDONLY | os.O_NONBLOCK | getattr(os, 'O_NOFOLLOW', 0))
    except FileNotFoundError:
        return False, 'scharf-Datei fehlt'
    except OSError as x:
        return False, 'scharf-Datei nicht lesbar (%s)' % type(x).__name__
    try:
        import stat as _st
        if not _st.S_ISREG(os.fstat(fd).st_mode):
            return False, 'scharf-Datei ist keine regulaere Datei'
        b = os.read(fd, SCHARF_MAX + 1)
    except OSError as x:
        return False, 'scharf-Datei nicht lesbar (%s)' % type(x).__name__
    finally:
        os.close(fd)
    if len(b) > SCHARF_MAX:
        return False, 'scharf-Datei zu gross'
    try:
        d = json.loads(b.decode('utf-8'), parse_constant=_kein_nan)
    except (ValueError, UnicodeDecodeError):
        return False, 'scharf-Datei kaputt'
    if not isinstance(d, dict) or d.get('fassung') != 1 or not isinstance(d.get('stellwege'), dict):
        return False, 'scharf-Datei: kein Objekt mit fassung 1 und stellwege'
    e = d['stellwege'].get(stellweg)
    if not isinstance(e, dict):
        return False, 'Stellweg %s nicht in der scharf-Datei' % stellweg
    if e.get('scharf') is not True:
        return False, 'Stellweg %s nicht scharf' % stellweg
    bis = e.get('bis')
    if isinstance(bis, bool) or not isinstance(bis, (int, float)) or not math.isfinite(float(bis)):
        return False, 'Stellweg %s: bis fehlt oder keine Zahl' % stellweg
    if bis <= jetzt:
        return False, 'Stellweg %s: scharf abgelaufen (%s)' % (stellweg, jetzt_iso(bis))
    if bis > jetzt + BIS_MAX_S:
        return False, 'Stellweg %s: bis mehr als %d s voraus' % (stellweg, BIS_MAX_S)
    return True, 'scharf bis %s' % jetzt_iso(bis)


def scharf_glied(pfad, sw, jetzt=None):
    """SCHREIBTOR_V2: Stellweg oder Gruppe (GRUPPEN) -> (True, Text) | (False, Grund); eine Gruppe ist scharf, sobald einer ihrer Stellwege es ist."""
    if sw not in GRUPPEN:
        return scharf_lage(pfad, sw, jetzt)
    gruende = []
    for s_ in GRUPPEN[sw]:
        ok, txt = scharf_lage(pfad, s_, jetzt)
        if ok:
            return True, '%s (Gruppe %s) %s' % (s_, sw, txt)
        gruende.append(txt)
    return False, 'Gruppe %s nicht scharf: %s' % (sw, '; '.join(gruende))


def schreiber_lage(datei, name, jetzt=None):
    """ZUSTAND_V1 Z0: -> (True, Text) nur, wenn die Schreiber-Datei den Schreiber jetzt an nennt; sonst (False, Grund). Fail-closed, je Anfrage
    frisch gelesen (Vorlage: scharf_lage)."""
    if datei is None:
        return False, 'Schreiber nicht eingerichtet'
    t_jetzt = time.time() if jetzt is None else jetzt
    try:
        sfd = os.open(datei, os.O_RDONLY | os.O_NONBLOCK | getattr(os, 'O_NOFOLLOW', 0))
    except FileNotFoundError:
        return False, 'Schreiber-Datei fehlt'
    except OSError as x:
        return False, 'Schreiber-Datei nicht lesbar (%s)' % type(x).__name__
    try:
        import stat as _st
        if not _st.S_ISREG(os.fstat(sfd).st_mode):
            return False, 'Schreiber-Datei ist keine regulaere Datei'
        roh_b = os.read(sfd, SCHREIBER_DATEI_MAX + 1)
    except OSError as x:
        return False, 'Schreiber-Datei nicht lesbar (%s)' % type(x).__name__
    finally:
        os.close(sfd)
    if len(roh_b) > SCHREIBER_DATEI_MAX:
        return False, 'Schreiber-Datei zu gross'
    try:
        sd = json.loads(roh_b.decode('utf-8'), parse_constant=_kein_nan)
    except (ValueError, UnicodeDecodeError):
        return False, 'Schreiber-Datei kaputt'
    if not isinstance(sd, dict) or sd.get('fassung') != 1 or not isinstance(sd.get('schreiber'), dict):
        return False, 'Schreiber-Datei: kein Objekt mit fassung 1 und schreiber'
    se = sd['schreiber'].get(name)
    if not isinstance(se, dict):
        return False, 'Schreiber %s nicht in der Schreiber-Datei' % name
    if se.get('an') is not True:
        return False, 'Schreiber %s nicht an' % name
    s_bis = se.get('bis')
    if isinstance(s_bis, bool) or not isinstance(s_bis, (int, float)) or not math.isfinite(float(s_bis)):
        return False, 'Schreiber %s: bis fehlt oder keine Zahl' % name
    if s_bis <= t_jetzt:
        return False, 'Schreiber %s: abgelaufen (%s)' % (name, jetzt_iso(s_bis))
    if s_bis > t_jetzt + BIS_MAX_S:
        return False, 'Schreiber %s: bis mehr als %d s voraus' % (name, BIS_MAX_S)
    return True, 'an bis %s' % jetzt_iso(s_bis)


def zustand_pruefen(d):
    """ZUSTAND_V1 Z1: Koerper (dict) -> (kanonischer Koerper mit herkunft app, None) | (None, Grund)."""
    if set(d) != {'state', 'attributes'}:
        return None, 'Felder: genau state und attributes'
    st = d['state']
    if isinstance(st, str):
        if len(st) > ZUSTAND_TEXT_MAX:
            return None, 'state: Text hoechstens %d Zeichen' % ZUSTAND_TEXT_MAX
    else:
        try:
            zahl_ok = not isinstance(st, bool) and isinstance(st, (int, float)) and math.isfinite(float(st))
        except (OverflowError, ValueError):
            zahl_ok = False
        if not zahl_ok:
            return None, 'state: Text oder endliche Zahl'
    at = d['attributes']
    if not isinstance(at, dict):
        return None, 'attributes: kein Objekt'
    for k in at:
        if len(k) > ATTR_SCHLUESSEL_MAX:
            return None, 'attributes: Schluessel laenger als %d Zeichen' % ATTR_SCHLUESSEL_MAX
    at = dict(at)
    at['herkunft'] = 'app'   # ZUSTAND_V1: das Tor stempelt die Herkunft (ueberschreibt ein mitgebrachtes)
    return {'state': st, 'attributes': at}, None


def leser_wert_pruefen(v):
    """ZUSTAND_V1 Z3: value eines Leser-Dienstes -> None (passt) oder Grund."""
    try:
        if not isinstance(v, bool) and isinstance(v, (int, float)) and math.isfinite(float(v)) and LESER_WERT_MIN <= float(v) <= LESER_WERT_MAX:
            return None
    except (OverflowError, ValueError):
        pass
    return 'value: endliche Zahl %g..%g' % (LESER_WERT_MIN, LESER_WERT_MAX)


def wnamen_eid(pfad, schl):
    """WNAMEN_V1 (V4): namen.<schl> aus der Standort-Tabelle des Waechters -> (entity_id, None) | (None, Grund). Folgt keinem Verweis. Wirft nie."""
    if not pfad:
        return None, 'Standort-Tabelle des Waechters nicht eingerichtet (--waechter-namen fehlt)'
    try:
        fd = os.open(pfad, os.O_RDONLY | os.O_NONBLOCK | getattr(os, 'O_NOFOLLOW', 0))
    except FileNotFoundError:
        return None, 'Standort-Tabelle des Waechters fehlt'
    except OSError as x:
        return None, 'Standort-Tabelle des Waechters nicht lesbar (%s)' % type(x).__name__
    try:
        import stat as _st
        if not _st.S_ISREG(os.fstat(fd).st_mode):
            return None, 'Standort-Tabelle des Waechters ist keine regulaere Datei'
        b, roh_b = b'', b'x'
        while roh_b and len(b) <= WNAMEN_MAX:
            roh_b = os.read(fd, WNAMEN_MAX + 1 - len(b))
            b += roh_b
    except OSError as x:
        return None, 'Standort-Tabelle des Waechters nicht lesbar (%s)' % type(x).__name__
    finally:
        os.close(fd)
    if len(b) > WNAMEN_MAX:
        return None, 'Standort-Tabelle des Waechters zu gross'
    try:
        d = json.loads(b.decode('utf-8'), parse_constant=_kein_nan)
    except (ValueError, UnicodeDecodeError):
        return None, 'Standort-Tabelle des Waechters kaputt'
    if not isinstance(d, dict) or d.get('fassung') != WNAMEN_FASSUNG or not isinstance(d.get('namen'), dict):
        return None, 'Standort-Tabelle des Waechters: nicht Fassung %s mit namen' % WNAMEN_FASSUNG
    e = d['namen'].get(schl)
    if not isinstance(e, str) or not e:
        return None, 'namen.%s steht nicht in der Standort-Tabelle des Waechters' % schl
    return e, None


def ziele_aufloesen(anlage_dir, wnamen=None):
    """ZUSTAND_V1 Z2: -> {schreiber: {'ziele': [ziel], 'gesperrt': Grund|None}} ueber basis.anlage (Ordner anlage_dir), wie glieder_aufloesen.
    ziel = {rolle|eid|wnamen, entity_id|None, grund|None} (+ dienst, domain, feld bei Leser-Diensten). Doppelte eid ueber zwei Schreiber -> beide
    gesperrt. WNAMEN_V1 (V4): Art 'wnamen' aus der Standort-Tabelle des Waechters (Pfad wnamen)."""
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    alt = os.environ.get('ANLAGE_DIR')
    os.environ['ANLAGE_DIR'] = anlage_dir
    out = {}
    try:
        from basis import anlage as A
        A.neu_laden()

        def aufloesen(art, schl, dom=None):
            z = {art: schl, 'entity_id': None, 'grund': None}
            try:
                if art == 'wnamen':   # WNAMEN_V1 (V4)
                    eid, gw_ = wnamen_eid(wnamen, schl)
                    if eid is None:
                        z['grund'] = 'wnamen %s: %s' % (schl, gw_)
                        return z
                else:
                    eid = A.ent(schl) if art == 'rolle' else schl
                if not isinstance(eid, str) or not _EID.match(eid):
                    z['grund'] = '%s %s: keine gueltige Entity' % (art, schl)
                elif dom is not None and not eid.startswith(dom + '.'):
                    z['grund'] = '%s %s: Entity passt nicht zur Domain %s' % (art, schl, dom)
                else:
                    z['entity_id'] = eid
            except Exception as x:
                z['grund'] = 'Rolle %s nicht aufloesbar (%s: %s)' % (schl, type(x).__name__, str(x)[:120])
            return z
        for name in sorted(set(ZUSTAENDE) | set(LESER_DIENSTE)):
            zl = [aufloesen(art, schl, ZUSTAND_DOMAIN) for art, schl in ZUSTAENDE.get(name, ())]   # ZUSTAND_SENSOR_V1 (Zweitpruefer e5412a SOLL 1)
            for art, schl, dom, dienst_, feld in LESER_DIENSTE.get(name, ()):
                z = aufloesen(art, schl, dom if dom != 'homeassistant' else None)   # homeassistant.* gilt fuer jede Domain
                z.update({'dienst': '%s/%s' % (dom, dienst_), 'domain': dom, 'feld': feld})
                zl.append(z)
            out[name] = {'ziele': zl, 'gesperrt': None}
        A.neu_laden()
    finally:
        if alt is None:
            os.environ.pop('ANLAGE_DIR', None)
        else:
            os.environ['ANLAGE_DIR'] = alt
    besitzer = {}
    for name, e in out.items():   # schreibend: Zustaende und Leser-Dienste mit Wertfeld (ein Neuladen schreibt keine Entity)
        for z in e['ziele']:
            if z['entity_id'] is not None and ('dienst' not in z or z['feld'] is not None):
                besitzer.setdefault(z['entity_id'], set()).add(name)
    for eid, namen in sorted(besitzer.items()):
        if len(namen) > 1:
            for name in namen:
                out[name]['gesperrt'] = 'Entity %s gehoert %d Schreibern (%s) -- alle gesperrt' % (eid, len(namen), ', '.join(sorted(namen)))
    for name, e in sorted(out.items()):   # WNAMEN_V1 (Zweitpruefer 3a KANN 3): ein Ziel aus der Tabelle ist nie eine Entity eines anderen Schreibers --
        for z in e['ziele']:              # auch nicht das Ziel eines Leser-Dienstes ohne Wertfeld (Reload); sonst ist dieser Schreiber gesperrt
            if 'wnamen' in z and z['entity_id'] is not None:
                andere = sorted(n_ for n_, e_ in out.items() if n_ != name and any(y['entity_id'] == z['entity_id'] for y in e_['ziele']))
                if andere and not e['gesperrt']:
                    e['gesperrt'] = 'wnamen %s: Entity %s ist schon Ziel von %s -- gesperrt' % (z['wnamen'], z['entity_id'], ', '.join(andere))
    return out


def _ganz(v, lo, hi):
    """ganzzahlig lo..hi (int oder float mit ganzem Wert); bool nein; Riesenzahl, NaN, inf nein (ZP S2: nie eine Ausnahme)."""
    try:
        return not isinstance(v, bool) and isinstance(v, (int, float)) and math.isfinite(float(v)) and float(v) == int(v) and lo <= v <= hi
    except (OverflowError, ValueError):
        return False


def gen24_batterien_pruefen(d):
    """SCHREIBTOR_V2 G3: -> (Menge der Stellwege, None) | (None, Grund)."""
    if not 1 <= len(d) <= GEN24_FELDER_MAX:
        return None, 'batteries: 1..%d Felder' % GEN24_FELDER_MAX
    sws = set()
    for k, v in d.items():
        f = GEN24_FELDER.get(k)
        if f is None:
            return None, 'batteries: Feld %s nicht erlaubt' % str(k)[:60]
        sw, art, ber = f
        if art == 'wort' and not (isinstance(v, str) and v in ber):
            return None, 'batteries: %s nur %s' % (k, '/'.join(ber))
        if art == 'ganz' and not _ganz(v, ber[0], ber[1]):
            return None, 'batteries: %s ganzzahlig %d..%d' % (k, ber[0], ber[1])
        if art == 'bool' and not isinstance(v, bool):
            return None, 'batteries: %s nur true/false' % k
        sws.add(sw)
    if 'BAT_M0_SOC_MIN' in d and 'BAT_M0_SOC_MAX' in d and not d['BAT_M0_SOC_MIN'] < d['BAT_M0_SOC_MAX']:   # ZP S5: wie gen24_soc_set (min < max)
        return None, 'batteries: BAT_M0_SOC_MIN nicht unter BAT_M0_SOC_MAX'
    for k in d:   # ZP S1: ganzzahlige Felder gehen als int weiter (wie die Werkzeuge senden), nie 80.0
        if GEN24_FELDER[k][1] == 'ganz':
            d[k] = int(d[k])
    return sws, None


def gen24_tou_pruefen(d):
    """SCHREIBTOR_V2 G4: -> None (passt) | Grund. Format wie byd_manager _fenster/nur_daten."""
    if set(d) != {'timeofuse'} or not isinstance(d['timeofuse'], list):
        return 'timeofuse: genau {"timeofuse": [...]}'
    li = d['timeofuse']
    if len(li) > TOU_MAX:
        return 'timeofuse: hoechstens %d Eintraege' % TOU_MAX
    for i, e in enumerate(li):
        if not isinstance(e, dict) or set(e) != {'Active', 'Power', 'ScheduleType', 'TimeTable', 'Weekdays'}:
            return 'timeofuse[%d]: genau Active, Power, ScheduleType, TimeTable, Weekdays' % i
        if not isinstance(e['Active'], bool):
            return 'timeofuse[%d]: Active nur true/false' % i
        if not _ganz(e['Power'], 0, TOU_POWER_MAX):
            return 'timeofuse[%d]: Power ganzzahlig 0..%d' % (i, TOU_POWER_MAX)
        if e['ScheduleType'] not in TOU_TYPEN:
            return 'timeofuse[%d]: ScheduleType nur %s' % (i, '/'.join(TOU_TYPEN))
        tt = e['TimeTable']
        if not isinstance(tt, dict) or set(tt) != {'Start', 'End'} or not all(isinstance(tt[x], str) and _HHMM.fullmatch(tt[x]) for x in ('Start', 'End')):
            return 'timeofuse[%d]: TimeTable genau Start und End als HH:MM' % i
        wd = e['Weekdays']
        if not isinstance(wd, dict) or set(wd) != set(TOU_TAGE) or not all(isinstance(wd[x], bool) for x in TOU_TAGE):
            return 'timeofuse[%d]: Weekdays genau Mon..Sun je true/false' % i
    return None


class _Antwort(object):
    """SCHREIBTOR_V2: Antwort-Objekt fuer basis.gen24.Gen24 (status_code, headers.get, content, text, json) aus der Standardbibliothek."""

    def __init__(self, status, kopf, inhalt):
        self.status_code, self.headers, self.content = status, kopf, inhalt

    @property
    def text(self):
        return self.content.decode('utf-8', 'replace')

    def json(self):
        return json.loads(self.text)


class _OhneUmleitung(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


class StdSitzung(object):
    """SCHREIBTOR_V2: eine Sitzung wie requests.Session fuer basis.gen24.Gen24 -- Cookies bleiben, kein Proxy, keine Umleitung."""

    def __init__(self):
        import http.cookiejar
        self._op = urllib.request.build_opener(urllib.request.ProxyHandler({}), _OhneUmleitung(),
                                               urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))

    def request(self, methode, url, timeout=FRIST_GEN24, data=None, headers=None):
        b = data.encode('utf-8') if isinstance(data, str) else data
        rq = urllib.request.Request(url, data=b, method=methode, headers=dict(headers or {}))
        try:
            with self._op.open(rq, timeout=timeout) as r:
                return _Antwort(r.status, r.headers, r.read(GEN24_ANTWORT_MAX + 1))
        except urllib.error.HTTPError as e:
            try:
                b = e.read(GEN24_ANTWORT_MAX + 1)
            except Exception:
                b = b''
            return _Antwort(e.code, e.headers, b)


def glieder_aufloesen(anlage_dir):
    """-> {stellweg: [{rolle, domain, dienst, feld, entity_id|None, grund|None}]} ueber basis.anlage (Ordner anlage_dir)."""
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    alt = os.environ.get('ANLAGE_DIR')
    os.environ['ANLAGE_DIR'] = anlage_dir
    out = {}
    try:
        from basis import anlage as A
        A.neu_laden()
        for sw, gl in STELLGLIEDER.items():
            out[sw] = []
            for rolle, dom, dienst, feld in gl:
                g = {'rolle': rolle, 'domain': dom, 'dienst': dienst, 'feld': feld, 'entity_id': None, 'grund': None}
                try:
                    eid = A.ent(rolle)
                    if not isinstance(eid, str) or not re.match(r'^%s\.[a-z0-9_]{1,200}$' % dom, eid):
                        g['grund'] = 'Rolle %s: Entity passt nicht zur Domain %s' % (rolle, dom)
                    else:
                        g['entity_id'] = eid
                except Exception as x:
                    g['grund'] = 'Rolle %s nicht aufloesbar (%s: %s)' % (rolle, type(x).__name__, str(x)[:120])
                out[sw].append(g)
        if GERAETE_GLIEDER:   # GERAETE_GLIEDER_V1 (V5): die Stellglieder der Geraete -- ohne Geraete am Standort kein Eintrag (wie V4)
            geraete_glieder(anlage_dir, _GERAETE_ANLAGE[0] or A, out)
        A.neu_laden()
    finally:
        if alt is None:
            os.environ.pop('ANLAGE_DIR', None)
        else:
            os.environ['ANLAGE_DIR'] = alt
    return out


def geraete_glieder(anlage_dir, anlage_mod, out):
    """GERAETE_GLIEDER_V1 (V5): je Geraet mit Steller ha_profil seine Glieder in out[stellweg] (Form der Glieder dazu: geraet, bereich). Ein Stellweg
    dieses Tors (STELLGLIEDER, GRUPPEN, SCHARF_NAMEN) oder eine Entity, die schon ein Glied traegt, sperrt alle Glieder des Geraets (entity_id None,
    Grund). Wirft nie (dann ohne Geraete-Glieder)."""
    try:
        from basis import geraete_tabelle as GT
        tab = GT.tabelle(anlage_dir, anlage_mod)
    except Exception:   # noqa: BLE001 -- fail-closed: kein Glied eines Geraets
        return out
    belegt = {g['entity_id'] for gl in out.values() for g in gl if g.get('entity_id')}
    belegt_tor = set(belegt)   # PROFIL_TOR_V1 (V6): die Glieder dieses Tors (STELLGLIEDER) -- auch $fremd_aus darf sie nie tragen
    eigen = set(STELLGLIEDER) | set(GRUPPEN) | set(SCHARF_NAMEN)
    for e in tab['geraete']:
        if not e.get('app') or not e.get('glieder'):
            continue
        sw = e['stellweg']
        grund = None
        akku_ = AKKU_TOR and sw in SCHARF_NAMEN and sw not in STELLGLIEDER and sw not in out and all(g.get('teil') == 'akku' for g in e['glieder'])   # AKKU_TOR_V1
        # AKKU_TOR_V1: hausakku ueber HA-Entities (Steller ha_profil) -- die Gen24-Gruppe stellt dort nie (start.py: nur Steller eigen)
        if akku_ and any(g['entity_id'] in belegt for g in e['glieder']):
            grund = 'Geraet %s: eine Entity ist schon Stellglied -- nie zwei Schreiber' % e['id']
        elif akku_:
            pass
        elif sw in eigen or sw in out:
            grund = 'Geraet %s: Stellweg %s gehoert schon diesem Tor -- nie zwei Schreiber' % (e['id'], sw)
        elif any(g['entity_id'] in belegt for g in e['glieder'] if g.get('teil') != 'fremd_aus'):
            grund = 'Geraet %s: eine Entity ist schon Stellglied -- nie zwei Schreiber' % e['id']
        elif any(g['entity_id'] in belegt_tor for g in e['glieder'] if g.get('teil') == 'fremd_aus'):   # PROFIL_TOR_V1: $fremd_aus nur an Geraeten
            grund = 'Geraet %s: $fremd_aus nennt ein Stellglied dieses Tors -- nie zwei Schreiber' % e['id']
        gl = []
        for g in e['glieder']:
            gl.append({'rolle': 'geraet.%s.%s' % (e['id'], g['kontakt'] or g.get('teil') or 'wert'), 'domain': g['domain'], 'dienst': g['dienst'], 'feld': g['feld'],
                       'entity_id': None if grund else g['entity_id'], 'grund': grund, 'geraet': e['id'], 'bereich': g['bereich'],
                       'normal': e.get('normal')})   # RUECKZUG_V1
            if g.get('werte') is not None or g.get('teil') is not None:   # PROFIL_TOR_V1 (V6): Werte, Ruhe-Werte und Teil eines Profil-Glieds
                gl[-1].update(werte=g.get('werte'), ruhe=g.get('ruhe'), teil=g.get('teil'))
            if g.get('ziel_feld'):   # START_AKTION_V1
                gl[-1].update(ziel_feld=g['ziel_feld'], ziel=g['ziel'])
            if g.get('teil') == 'akku':   # AKKU_WERTE_V1: die Werte der Griffe je Entity
                gl[-1].update(akku_werte=list(g.get('akku_werte') or []), akku_frei=g.get('akku_frei') is True)
        if (sw not in eigen or akku_) and not grund:
            belegt |= {g['entity_id'] for g in e['glieder'] if g.get('teil') != 'fremd_aus'}
        if sw in eigen and not akku_:
            continue   # nie einen Stellweg dieses Tors ueberschreiben (der Grund steht dann nur hier nicht in der Auskunft -- kein Glied)
        out[sw] = gl
    return out


def geraete_gegen_ziele(glieder, ziele):
    """GERAETE_GLIEDER_V1 (V5): eine Entity eines Geraete-Glieds, die ein Zustand oder ein Leser-Dienst traegt -> alle Glieder dieses Geraets gesperrt."""
    z_e = {z['entity_id'] for e in ziele.values() for z in e['ziele'] if z.get('entity_id')}
    for sw, gl in glieder.items():
        if any(g.get('geraet') and g.get('entity_id') in z_e for g in gl):
            for g in gl:
                if g.get('geraet'):
                    g['entity_id'], g['grund'] = None, 'Geraet %s: eine Entity ist Ziel eines Schreibers -- nie zwei Schreiber' % g['geraet']
    return glieder


def geraet_wert_pruefen(g, d):
    """GERAETE_GLIEDER_V1 (V5): Koerper eines Geraete-Glieds -> None (passt) oder Grund. Genau entity_id (+ value bei set_value), value endlich im
    Bereich des Geraets (bool ist keine Zahl)."""
    if g.get('ziel_feld'):   # START_AKTION_V1: GENAU {Feld des Geraets, Feld der Nummer}, das eingerichtete Geraet, eine Nummer aus der Liste
        if not g.get('feld'):   # START_WEGE_V1: ein Dienst ohne Nummer -- GENAU die Kennung des eingerichteten Geraets
            return None if d == {g['ziel_feld']: g.get('ziel')} else '%s: nur dieses Geraet, kein weiteres Feld' % g['ziel_feld']
        if set(d) != {g['ziel_feld'], g['feld']}:
            return 'Felder: genau %s und %s' % (g['ziel_feld'], g['feld'])
        v = d[g['feld']]
        gut = d[g['ziel_feld']] == g.get('ziel') and isinstance(v, int) and not isinstance(v, bool) and v in (g.get('werte') or [])
        return None if gut else '%s: nur dieses Geraet und seine Programme %s' % (g['feld'], g.get('werte'))
    soll = {'entity_id'} | ({g['feld']} if g['feld'] else set())
    if set(d) != soll:
        return 'Felder: genau %s' % ' und '.join(sorted(soll))
    if g.get('teil') == 'akku' and g['feld'] in ('option', 'hvac_mode', 'operation_mode'):   # AKKU_TOR_V1: eine Option der Auswahl (welche, prueft der Treiber und HA); GRIFF_MODUS_V1
        return None if _wort_ok(d[g['feld']]) else '%s: ein Wort ohne Steuerzeichen' % g['feld']
    if g['feld'] and g.get('werte') is not None:   # PROFIL_TOR_V1 (V6): nur die Werte des Profils an dieser Entity
        v = d[g['feld']]
        if g.get('teil') == 'betriebsart':   # BETRIEBSART_V1 (V8): genau ein Name der Betriebsarten des Geraets (auch mit Umlaut, nie Steuerzeichen)
            gut = _wort_ok(v) and v in g['werte']
        elif g['feld'] == 'option':
            gut = _wort_ok(v) and v in g['werte']
        else:
            try:
                gut = not isinstance(v, bool) and isinstance(v, (int, float)) and math.isfinite(float(v)) and any(
                    _zahl_ok(w) and abs(float(v) - float(w)) <= RUECKZUG_TOL for w in g['werte'])
            except (OverflowError, ValueError, TypeError):
                gut = False
        return None if gut else '%s: nur die Werte des Profils %s' % (g['feld'], g['werte'])
    if g['feld']:
        v, b = d[g['feld']], g.get('bereich')
        try:
            gut = not isinstance(v, bool) and isinstance(v, (int, float)) and math.isfinite(float(v)) and isinstance(b, list) and b[0] <= float(v) <= b[1]
        except (OverflowError, ValueError, TypeError):
            gut = False
        if not gut:
            return 'value: endliche Zahl im Bereich des Geraets %s' % (b,)
    return None


def basis_lesen(heim, sw):
    """RUECKZUG_V1: <heim>/treiber/<sw>/basis.json -> (Zahl, None) | (None, Grund). Einfache Datei, kein Verweis (auch kein Ordner-Verweis),
    hoechstens BASIS_MAX Bytes, Objekt mit endlicher Zahl basis (bool ist keine Zahl). Wirft nie."""
    import stat as _st
    if not heim or not isinstance(sw, str) or not re.match(r'^[a-z0-9_]{1,60}\Z', sw):
        return None, 'ohne --geraete-heim keine Basis'
    try:
        teil = heim
        for n_ in ('treiber', sw):
            teil = os.path.join(teil, n_)
            if not _st.S_ISDIR(os.lstat(teil).st_mode):
                return None, 'Ablage des Treibers ist kein Ordner'
        fd = os.open(os.path.join(teil, 'basis.json'), os.O_RDONLY | os.O_NONBLOCK | getattr(os, 'O_NOFOLLOW', 0))
    except OSError as x:
        return None, 'basis.json nicht lesbar (%s)' % type(x).__name__
    try:
        if not _st.S_ISREG(os.fstat(fd).st_mode):
            return None, 'basis.json ist keine einfache Datei'
        b = os.read(fd, BASIS_MAX + 1)
    except OSError as x:
        return None, 'basis.json nicht lesbar (%s)' % type(x).__name__
    finally:
        os.close(fd)
    try:
        d = json.loads(b.decode('utf-8'), parse_constant=_kein_nan) if len(b) <= BASIS_MAX else None
    except (ValueError, UnicodeDecodeError):
        d = None
    v = d.get('basis') if isinstance(d, dict) else None
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(float(v)):
        return None, 'basis.json ohne endliche Zahl basis'
    return float(v), None


def rueckzug_pruefen(g, d, heim, sw):
    """RUECKZUG_V1: ein Dienst an einem Geraete-Glied ohne scharf -> (True, Text) nur fuer den Rueckzug auf den Normalwert, sonst (False, Grund).
    Koerper und Bereich sind schon geprueft (geraet_wert_pruefen)."""
    if not RUECKZUG:
        return False, 'Rueckzug aus'
    if g.get('teil') == 'wecken':   # START_AKTION_V1
        return False, 'ohne scharf wird kein Geraet geweckt'
    if g.get('teil') == 'start':   # FERNSTART_TOR_V1: ein Start-Knopf (button.press, script.turn_on) hat keinen Grundzustand -- ein Druck ist nie ein Rueckzug
        return False, 'ein Start-Knopf wird ohne scharf nie gedrueckt'
    n = g.get('normal')
    if g.get('teil') == 'akku':   # AKKU_TOR_V1: nur auf den Grundwert dieser Entity (akku_basis.json); den Vorher-Wert des Tors prueft _geraet
        if not AKKU_TOR or n != 'akku_basis':
            return False, 'Akku: Rueckzug aus oder Normal nicht akku_basis'
        if g.get('dienst') == 'press':   # KNOPF_V1: er uebernimmt nur die Zahlen, die einzeln schon durch dieses Tor gingen
            return True, 'Rueckzug: Knopf uebernimmt die Grundwerte'
        b, gb = akku_basis_lesen(heim, sw, akku_schluessel(g))
        if b is None:
            return False, gb
        v = akku_wert(g, d)
        if isinstance(v, float) and _zahl_ok(b):
            gut = abs(v - float(b)) <= RUECKZUG_TOL
        else:
            gut = isinstance(v, str) and v == b
        return (True, 'Rueckzug: Grundwert %s' % (b,)) if gut else (False, '%s ist nicht der Grundwert %s' % (v, b))
    if g.get('ruhe') is not None and g.get('feld'):   # RUECKZUG_PROFIL_V1 (V6): ein Profil-Glied mit Wert nur auf einen Ruhe-Wert
        v = d[g['feld']]
        if g['feld'] in ('option', 'operation_mode'):   # BETRIEBSART_V1 (V8): auch die Normal-Betriebsart eines water_heater
            gut = v in g['ruhe']
        else:
            gut = any(_zahl_ok(w) and abs(float(v) - float(w)) <= RUECKZUG_TOL for w in g['ruhe'])
        return (True, 'Rueckzug: Ruhe-Wert %s' % (v,)) if gut else (False, '%s ist kein Ruhe-Wert des Profils %s' % (v, g['ruhe']))
    if g.get('dienst') == 'increment' and g.get('teil') in ('profil', 'zaehler'):   # RUECKZUG_PROFIL_V1: der Zaehler der Folge aus (Strang T)
        return True, 'Rueckzug: Zaehler der Folge aus'
    if g.get('dienst') == 'turn_on' and RUECKZUG_AN and g.get('teil') in (None, 'eigen', 'kontakt') and g.get('ruhe') is None:   # RUECKZUG_AN_V1
        return (True, 'Rueckzug: an') if n == 'an' else (False, 'Normalwert des Geraets ist nicht an')
    if g.get('dienst') == 'turn_off':
        return (True, 'Rueckzug: aus') if n == 'aus' else (False, 'Normalwert des Geraets ist nicht aus')
    if g.get('dienst') != 'set_value' or not g.get('feld'):
        return False, 'nur turn_off bzw. set_value auf den Normalwert'
    v = float(d[g['feld']])
    if n == 'basis':
        b, gb = basis_lesen(heim, sw)
        if b is None:
            return False, gb
    elif isinstance(n, float):
        b = n
    else:
        return False, 'Normalwert des Geraets unbekannt'
    if abs(v - b) > RUECKZUG_TOL:
        return False, 'value %s ist nicht der Normalwert %s' % (v, b)
    return True, 'Rueckzug: %s auf %s' % (n if n != 'basis' else 'Basis', b)


def akku_schluessel(g):
    """GRIFF_MODUS_V1: unter welchem Namen der Grundwert dieses Glieds steht (akku_basis.json) -- die Betriebsart eines climate/water_heater neben seiner Soll-Temperatur"""
    return g['entity_id'] + ('@modus' if g.get('feld') in ('hvac_mode', 'operation_mode') else '')


def grundwert_lesen(g, heim, sw):
    """GRUNDWERT_BLEIBT_V1: der Grundwert, auf den der Treiber dieses Glied zurueckstellt (akku_basis.json bzw. basis.json) | None. Wirft nie."""
    if g.get('dienst') == 'press':
        return None
    if g.get('teil') == 'akku':
        return akku_basis_lesen(heim, sw, akku_schluessel(g))[0]
    return basis_lesen(heim, sw)[0] if g.get('normal') == 'basis' else None


def akku_wert(g, d):
    """AKKU_TOR_V1: der Wert eines Dienstes an einem Akku-Glied -> float (Zahl) | 'on'/'off' (Schalter) | 'press' (Knopf) | Option (Text)."""
    if g['dienst'] == 'press':   # KNOPF_V1
        return 'press'
    if g['dienst'] in ('turn_on', 'turn_off'):
        return 'on' if g['dienst'] == 'turn_on' else 'off'
    if g['feld'] in ('value', 'temperature'):   # GRIFF_SOLL_TOR_V1
        return float(d[g['feld']])
    return d[g['feld']]


AKKU_WERTE = True   # AKKU_WERTE_V1 (Zweitpruefer 3). Rueckweg: sed -i 's/^AKKU_WERTE = True/AKKU_WERTE = False/' basis/schreibtor.py -- dann jeder Wert im Bereich


def akku_soll_pruefen(g, d, heim, sw):
    """AKKU_WERTE_V1: scharfer Dienst an einem Akku-Glied -> None (passt) | Grund. Erlaubt: ein fester Wert eines Griffs an dieser Entity
    (Glied akku_werte), eine Zahl, wenn ein Griff die Entity mit $w stellt (akku_frei; den Bereich prueft geraet_wert_pruefen), oder der Grundwert
    der Entity aus akku_basis.json (der Treiber stellt auch scharf zurueck)."""
    if not AKKU_WERTE:
        return None
    v = akku_wert(g, d)
    for w in (g.get('akku_werte') or []):
        if (isinstance(v, float) and _zahl_ok(w) and abs(v - float(w)) <= RUECKZUG_TOL) or (not isinstance(v, float) and v == w):
            return None
    if isinstance(v, float) and g.get('akku_frei') is True:
        return None
    b, _gb = akku_basis_lesen(heim, sw, akku_schluessel(g))
    if b is not None and ((isinstance(v, float) and _zahl_ok(b) and abs(v - float(b)) <= RUECKZUG_TOL) or (not isinstance(v, float) and v == b)):
        return None
    return 'Akku: %s ist kein Wert der Griffe und nicht der Grundwert' % (str(v)[:40],)


def akku_basis_lesen(heim, sw, eid):
    """AKKU_TOR_V1: <heim>/treiber/<sw>/akku_basis.json -> (Grundwert der Entity, None) | (None, Grund). Einfache Datei, kein Verweis, hoechstens
    BASIS_MAX Bytes, Fassung AKKU_BASIS_V1, basis {entity: Zahl | Text}. Wirft nie."""
    import stat as _st
    if not heim or not isinstance(sw, str) or not re.match(r'^[a-z0-9_]{1,60}\Z', sw):
        return None, 'ohne --geraete-heim kein Grundwert'
    try:
        teil = heim
        for n_ in ('treiber', sw):
            teil = os.path.join(teil, n_)
            if not _st.S_ISDIR(os.lstat(teil).st_mode):
                return None, 'Ablage des Treibers ist kein Ordner'
        fd = os.open(os.path.join(teil, AKKU_BASIS_DATEI), os.O_RDONLY | os.O_NONBLOCK | getattr(os, 'O_NOFOLLOW', 0))
    except OSError as x:
        return None, '%s nicht lesbar (%s)' % (AKKU_BASIS_DATEI, type(x).__name__)
    try:
        if not _st.S_ISREG(os.fstat(fd).st_mode):
            return None, '%s ist keine einfache Datei' % AKKU_BASIS_DATEI
        b = os.read(fd, BASIS_MAX + 1)
    except OSError as x:
        return None, '%s nicht lesbar (%s)' % (AKKU_BASIS_DATEI, type(x).__name__)
    finally:
        os.close(fd)
    try:
        d = json.loads(b.decode('utf-8'), parse_constant=_kein_nan) if len(b) <= BASIS_MAX else None
    except (ValueError, UnicodeDecodeError):
        d = None
    B = d.get('basis') if isinstance(d, dict) and d.get('fassung') == 'AKKU_BASIS_V1' else None
    v = B.get(eid) if isinstance(B, dict) else None
    if _zahl_ok(v):
        return float(v), None
    if _wort_ok(v):
        return v, None
    return None, '%s ohne Grundwert fuer %s' % (AKKU_BASIS_DATEI, eid)


def vorher_lesen(p):
    """RUECKZUG_V2: <kanal>/geraete_vorher.json -> {'werte': {eid: [{wert, um}]}, 'rueckzug': {eid: [um]}} (kaputt/fehlt: leer). Wirft nie."""
    try:
        with open(p, encoding='ascii') as f:
            d = json.loads(f.read(1 << 20), parse_constant=_kein_nan)
    except (OSError, ValueError, UnicodeDecodeError):
        d = None
    if not isinstance(d, dict) or d.get('fassung') != 'GERAETE_VORHER_V1':
        return {'werte': {}, 'rueckzug': {}, 'texte': {}}
    return {'werte': d.get('werte') if isinstance(d.get('werte'), dict) else {}, 'rueckzug': d.get('rueckzug') if isinstance(d.get('rueckzug'), dict) else {},
            'texte': d.get('texte') if isinstance(d.get('texte'), dict) else {}}   # AKKU_TOR_V1: gemerkte Texte (Option, on/off) je Entity


def vorher_schreiben(p, V):
    """RUECKZUG_V2: atomar, 0600"""
    t = p + '.neu'
    fd = os.open(t, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w', encoding='ascii') as f:
        json.dump({'fassung': 'GERAETE_VORHER_V1', 'werte': V['werte'], 'rueckzug': V['rueckzug'], 'texte': V.get('texte') or {}}, f, ensure_ascii=True, sort_keys=True)
    os.chmod(t, 0o600)
    os.replace(t, p)


def _zahl_ok(x):
    return not isinstance(x, bool) and isinstance(x, (int, float)) and math.isfinite(float(x))


def _ist_wert(e, bleibt):
    """GRUNDWERT_BLEIBT_V1: traegt dieser gemerkte Eintrag den Wert bleibt (Zahl mit RUECKZUG_TOL, sonst Text gleich)?"""
    w = e.get('wert')
    if bleibt is None:
        return False
    if _zahl_ok(w) and _zahl_ok(bleibt):
        return abs(float(w) - float(bleibt)) <= RUECKZUG_TOL
    return isinstance(w, str) and w == bleibt


def _frisch(e, jetzt):
    """hoechstens VORHER_TAGE alt -- der als Grundwert markierte verfaellt nicht, solange der Eingriff steht (GRUNDWERT_BLEIBT_V1), auch nicht, wenn die Uhr zurueckspringt"""
    return e.get('grund') is True or 0 <= jetzt - e['um'] <= VORHER_TAGE * 86400


def _kuerzen(L, bleibt):
    """GRUNDWERT_BLEIBT_V1: die juengsten VORHER_MAX; der Grundwert wird nie verdraengt. Die Marke setzt nur ein scharfer Dienst, nur das Tor kennt sie: ein spaeter
    geaenderter Grundwert der Kette macht keinen alten Eintrag wieder gueltig. Ohne lesbaren Grundwert bleiben die Marken."""
    if bleibt is not None:
        L = [dict({k: v for k, v in e.items() if k != 'grund'}, **({'grund': True} if _ist_wert(e, bleibt) else {})) for e in L]
    alt = [e for e in L[:-VORHER_MAX] if e.get('grund') is True][-1:]
    return alt + L[-(VORHER_MAX - len(alt)):]


def _zurueck_erneuern(L, jetzt):
    """GRUNDWERT_BLEIBT_V1: Home Assistant hat den Rueckweg angenommen -- die Marke faellt, ab jetzt gelten wieder VORHER_TAGE. Vorher nie: scheitert er tagelang, bleibt er moeglich.
    -> fiel eine Marke?"""
    n = 0
    for e in L or []:
        if isinstance(e, dict) and e.pop('grund', None) is True:
            e['um'] = jetzt
            n += 1
    return n > 0


def marken_nachtragen(V, glieder, heim):
    """GRUNDWERT_BLEIBT_V1, beim Start des Tors: SCHREIBTOR_V12 kannte keine Marke -- steht ein Eingriff beim Umstieg schon laenger als VORHER_TAGE, liesse das Tor seinen Rueckweg nicht
    mehr durch. Markiert wird nur, was das Tor selbst vor einem scharfen Dienst gelesen hat, was heute der Grundwert ist und wohin seitdem kein Rueckweg ging. -> Zahl der Marken"""
    n = 0
    for sw, L in glieder.items():
        for g in L:
            if g.get('geraet') is None or not g.get('entity_id'):
                continue
            an = g.get('teil') != 'akku' and g.get('normal') == 'an'   # RUECKZUG_AN_V1: 1.0 heisst an
            b = 1.0 if an else grundwert_lesen(g, heim, sw)
            E = [e for e in (V['werte'] if _zahl_ok(b) else V['texte']).get(g['entity_id']) or [] if isinstance(e, dict) and _zahl_ok(e.get('um'))]
            R = [t for t in V['rueckzug'].get(akku_schluessel(g) if isinstance(b, str) else g['entity_id']) or [] if _zahl_ok(t)]
            if any(e.get('grund') is True for e in E):
                continue
            for e in E:
                if _ist_wert(e, b) and not any(t >= e['um'] for t in R):
                    e['grund'] = True
                    n += 1
    return n


def vorher_merken(V, eid, wert, jetzt, bleibt=None):
    """RUECKZUG_V2: den Wert vor einem scharfen set_value merken (gleicher Wert: nur die Zeit neu), aelter als VORHER_TAGE weg, hoechstens VORHER_MAX.
    bleibt: der Grundwert des Treibers (GRUNDWERT_BLEIBT_V1) -- war er gemerkt, bleibt er es"""
    L = [e for e in V['werte'].get(eid) or [] if isinstance(e, dict) and _zahl_ok(e.get('wert')) and _zahl_ok(e.get('um'))
         and _frisch(e, jetzt) and abs(float(e['wert']) - wert) > RUECKZUG_TOL]
    L.append({'wert': wert, 'um': jetzt})
    V['werte'][eid] = _kuerzen(L, bleibt)
    return V


def vorher_text_merken(V, eid, wert, jetzt, bleibt=None):
    """AKKU_TOR_V1: den Text vor einem scharfen Dienst an einem Akku-Glied merken (wie vorher_merken, nur Text)."""
    T = V.setdefault('texte', {})   # AKKU_TOR_V1
    L = [e for e in T.get(eid) or [] if isinstance(e, dict) and isinstance(e.get('wert'), str) and _zahl_ok(e.get('um'))
         and _frisch(e, jetzt) and e['wert'] != wert]
    L.append({'wert': wert, 'um': jetzt})
    T[eid] = _kuerzen(L, bleibt)
    return V


def vorher_text_rueckzug(V, eid, wert, jetzt, zaehl=None):
    """AKKU_TOR_V1: -> (True, Text) und gezaehlt | (False, Grund): der Text muss ein gemerkter Vorher-Text sein, hoechstens RUECKZUG_JE_STUNDE. zaehl: der
    Name, unter dem gezaehlt wird (GRIFF_MODUS_V1: die Betriebsart eines climate fuer sich, nicht mit seiner Soll-Temperatur)."""
    zaehl = zaehl or eid
    R = [t for t in V['rueckzug'].get(zaehl) or [] if _zahl_ok(t) and 0 <= jetzt - t < 3600]
    if len(R) >= RUECKZUG_JE_STUNDE:   # AKKU_TOR_V1
        return False, 'schon %d Rueckzuege in der letzten Stunde an %s' % (len(R), eid)
    if not any(isinstance(e, dict) and e.get('wert') == wert and _zahl_ok(e.get('um')) and _frisch(e, jetzt)
               for e in (V.get('texte') or {}).get(eid) or []):
        return False, '%s stand vor keinem scharfen Dienst der letzten %d Tage' % (wert, VORHER_TAGE)
    V['rueckzug'][zaehl] = R + [jetzt]
    return True, 'gemerkt'


def vorher_rueckzug(V, eid, wert, jetzt, mit_vorher):
    """RUECKZUG_V2: -> (True, Text) und der Rueckzug gezaehlt | (False, Grund). mit_vorher: der Wert muss ein gemerkter Vorher-Wert sein."""
    R = [t for t in V['rueckzug'].get(eid) or [] if _zahl_ok(t) and 0 <= jetzt - t < 3600]
    if len(R) >= RUECKZUG_JE_STUNDE:
        return False, 'schon %d Rueckzuege in der letzten Stunde an %s' % (len(R), eid)
    if mit_vorher and not any(isinstance(e, dict) and _zahl_ok(e.get('wert')) and _zahl_ok(e.get('um')) and _frisch(e, jetzt)
                              and abs(float(e['wert']) - wert) <= RUECKZUG_TOL for e in V['werte'].get(eid) or []):
        return False, 'value %s stand vor keinem scharfen set_value der letzten %d Tage' % (wert, VORHER_TAGE)
    V['rueckzug'][eid] = R + [jetzt]
    return True, 'gemerkt'


# ------------------------------------------------------ Tor
class Tor(object):
    def __init__(self, ziel, zugang, anlage_dir, scharf_datei, kanal_dir, port=PORT, gen24_host=None, gen24_pw=None, gen24_user='customer',
                 schreiber_datei=None, waechter_namen=None, geraete_heim=None):
        self.ziel, self._zugang = ziel_pruefen(ziel), zugang
        self.geraete_heim = geraete_heim   # RUECKZUG_V1: Kettenheim (basis.json der Treiber-Ablage); None -> kein Rueckzug einer Basis
        self.waechter_namen = waechter_namen   # WNAMEN_V1 (V4): Standort-Tabelle des Waechters (None: das Ziel des Waechters hat nur einen Grund)
        self.g24, self._g24_pw, self.g24_lock = None, gen24_pw, threading.Lock()   # SCHREIBTOR_V2 G1
        if gen24_host is not None or gen24_pw is not None:
            if not isinstance(gen24_host, str) or not _GEN24_HOST.match(gen24_host) or not gen24_pw:
                raise ValueError('--gen24-host HOST[:PORT] ohne http:// und --gen24-fd zusammen')
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from basis import gen24 as _g24
            if _g24.ist_tor(gen24_host):
                raise ValueError('--gen24-host: das Tor selbst ist kein Gen24')
            self.g24 = _g24.Gen24(gen24_host, gen24_user, gen24_pw, timeout=FRIST_GEN24, sitzung=StdSitzung())
        self.anlage_dir, self.scharf_datei, self.kanal_dir = anlage_dir, scharf_datei, kanal_dir
        self.schreiber_datei = schreiber_datei   # ZUSTAND_V1 Z0: None -> jede Zustands-Anfrage 403
        self.ziele = {}   # ZUSTAND_V1 Z2
        self.s_zaehler = dict((n, {'durch': 0, 'gesperrt': 0, 'fehler': 0, 'letzter_durch': None}) for n in sorted(set(ZUSTAENDE) | set(LESER_DIENSTE)))   # ZUSTAND_V1 Z4
        self.lock = threading.Lock()
        self.vorher_lock = threading.Lock()   # RUECKZUG_V2
        self.zaehler = {'durch': 0, 'gesperrt': 0, 'fehler': 0}
        self.letzte_sperre = self.letzter_fehler = None
        self.start = jetzt_iso()
        self._stand = None
        self.glieder = {}
        os.makedirs(kanal_dir, exist_ok=True)
        self._journal_bauen()
        self.server = http.server.ThreadingHTTPServer((HOST, port), Anfrage)
        self.server.daemon_threads = True
        self.server.tor = self
        self.port = self.server.server_address[1]
        self.glieder_frisch()
        self.marken_start()   # GRUNDWERT_BLEIBT_V1
        self.v_lock, self.verfall = threading.Lock(), self._verfall_laden()   # MELDEWEG_V1
        self.zustand_schreiben()
        threading.Thread(target=self._verfall_faden, daemon=True).start()

    def _anlage_stand(self):
        st = []
        for n in ('anlage.json', 'katalog.json'):
            try:
                s = os.stat(os.path.join(self.anlage_dir, n))
                st.append((s.st_mtime_ns, s.st_size, s.st_ino))
            except OSError:
                st.append(None)
        if self.waechter_namen:   # WNAMEN_V1 (V4): auch die Standort-Tabelle des Waechters (lstat: ein Verweis zaehlt als Aenderung, gelesen wird er nie)
            try:
                s = os.lstat(self.waechter_namen)
                st.append((s.st_mtime_ns, s.st_size, s.st_ino, s.st_mode))
            except OSError:
                st.append(None)
        return tuple(st)

    def glieder_frisch(self):
        s = self._anlage_stand()
        if s != self._stand:
            self.glieder = glieder_aufloesen(self.anlage_dir)
            self.ziele = ziele_aufloesen(self.anlage_dir, self.waechter_namen)   # ZUSTAND_V1 Z2: derselbe Weg, dieselbe Neu-Lese-Marke; WNAMEN_V1 (V4)
            if GERAETE_GLIEDER:   # GERAETE_GLIEDER_V1 (V5): Geraete-Entity gegen Zustaende und Leser-Dienste
                geraete_gegen_ziele(self.glieder, self.ziele)
            self._stand = s
        return self.glieder

    def glied_zu(self, domain, dienst, eid):
        tr = []
        for sw, gl in self.glieder_frisch().items():
            for g in gl:
                if g['domain'] == domain and g['dienst'] == dienst and g['entity_id'] is not None and g['entity_id'] == eid:
                    tr.append((sw, g))
        if len(tr) > 1 and all(g.get('geraet') is not None for _sw, g in tr):   # PROFIL_TOR_V1 (V6): $fremd_aus und eigener Kontakt -- das Glied eines scharfen Stellwegs
            for sw, g in tr:
                if scharf_lage(self.scharf_datei, sw)[0]:
                    return sw, g
        return tr[0] if tr else (None, None)

    def absender_glied(self, domain, dienst, eid, name, sw, g, scharf):
        """ABSENDER_V1, nur fuers Journal: gehoert der Schalter mehreren Geraeten, das Glied dessen, der stellt -> (sw, g, plan).
        name = Kopf X-Stellweg; er zaehlt nur, wenn dieser Stellweg hier wirklich ein Glied hat. Sonst das Glied, mit dem das Tor entschieden hat."""
        try:
            if ABSENDER and isinstance(name, str) and name != sw:
                for h in self.glieder_frisch().get(name) or []:
                    if h['domain'] == domain and h['dienst'] == dienst and h['entity_id'] is not None and h['entity_id'] == eid and h.get('geraet') is not None:
                        return name, h, scharf_lage(self.scharf_datei, name)[0]
        except Exception:   # noqa: BLE001 -- das Journal haelt nie eine Stellung auf
            pass
        return sw, g, scharf

    def schreiber_ziel(self, eid, dienst_=None):
        """ZUSTAND_V1: -> (name, ziel) des Schreibers, dem eid gehoert (dienst_ None: ZUSTAENDE, sonst 'domain/dienst' der Leser-Dienste)."""
        self.glieder_frisch()
        for name, e in sorted(self.ziele.items()):
            for z in e['ziele']:
                if z['entity_id'] is not None and z['entity_id'] == eid and z.get('dienst') == dienst_:
                    return name, z
        return None, None

    def schreiber_auskunft(self):
        """ZUSTAND_V1 Z4: je Schreiber an, grund, ziele, zaehler (an frisch aus der Schreiber-Datei)."""
        self.glieder_frisch()
        out = {}
        for name in sorted(self.s_zaehler):
            e = self.ziele.get(name) or {'ziele': [], 'gesperrt': 'nicht aufgeloest'}
            ok, txt = schreiber_lage(self.schreiber_datei, name)
            if e['gesperrt']:
                ok, txt = False, e['gesperrt']
            zl = []
            for z in e['ziele']:
                a = dict((k, z[k]) for k in ('rolle', 'eid', 'wnamen', 'dienst') if k in z)   # WNAMEN_V1 (V4)
                if z['entity_id'] is not None:
                    a['entity_id'] = z['entity_id']
                else:
                    a['grund'] = z['grund']
                zl.append(a)
            zz = dict(self.s_zaehler[name])   # ohne self.lock: zustand_schreiben laeuft schon unter ihm (wie zaehler)
            out[name] = {'an': ok, 'grund': txt, 'ziele': zl, 'zaehler': zz}
        return out

    def zustand(self):
        sch = {}
        for sw in SCHARF_NAMEN + tuple(sorted(s_ for s_ in self.glieder_frisch() if s_ not in STELLGLIEDER and s_ not in SCHARF_NAMEN)):   # GERAETE_GLIEDER_V1 (V5): und die der Geraete
            ok, txt = scharf_lage(self.scharf_datei, sw)
            sch[sw] = {'scharf': ok, 'grund': txt}
        return {'version': VERSION, 'start': self.start, 'stand': jetzt_iso(), 'pid': os.getpid(), 'port': self.port,
                'zaehler': dict(self.zaehler), 'letzte_sperre': self.letzte_sperre, 'letzter_fehler': self.letzter_fehler,
                'glieder': self.glieder_frisch(), 'scharf': sch,
                'gen24': {'eingerichtet': self.g24 is not None, 'host': self.g24.host if self.g24 is not None else None},   # SCHREIBTOR_V2
                'schreiber': self.schreiber_auskunft()}   # ZUSTAND_V1 Z4

    def zustand_schreiben(self):
        p = os.path.join(self.kanal_dir, 'schreibtor_zustand.json')
        t = p + '.neu'
        with open(t, 'w', encoding='ascii') as f:
            json.dump(self.zustand(), f, ensure_ascii=True, indent=1)
        os.replace(t, p)

    def kanal(self, methode, pfad, eid, entscheidung, grund, ha_status=None, schreiber=None):
        z = {'zeit': jetzt_iso(), 'methode': methode, 'pfad': pfad, 'entity_id': eid, 'entscheidung': entscheidung, 'grund': grund,
             'ha_status': ha_status}
        if schreiber is not None:   # ZUSTAND_V1 Z4: Zeilen eines Schreibers tragen ihn (Zeilen ohne Schreiber wie V2)
            z['schreiber'] = schreiber
        with self.lock:
            self.zaehler[entscheidung] += 1
            sz = self.s_zaehler.get(schreiber)   # ZUSTAND_V1 Z4: Zaehler je Schreiber
            if sz is not None:
                sz[entscheidung] += 1
                if entscheidung == 'durch':
                    sz['letzter_durch'] = {'zeit': z['zeit'], 'entity_id': eid, 'ha_status': ha_status}
            if entscheidung == 'gesperrt':
                self.letzte_sperre = {'zeit': z['zeit'], 'methode': methode, 'pfad': pfad, 'grund': grund}
            elif entscheidung == 'fehler' or (ha_status is not None and ha_status >= 400):
                self.letzter_fehler = {'zeit': z['zeit'], 'pfad': pfad, 'entity_id': eid, 'grund': grund, 'ha_status': ha_status}
            p = os.path.join(self.kanal_dir, 'schreibtor.jsonl')
            try:
                if os.path.getsize(p) > KANAL_MAX:
                    os.replace(p, p + '.1')
            except OSError:
                pass
            with open(p, 'a', encoding='ascii') as f:
                f.write(json.dumps(z, ensure_ascii=True, sort_keys=True) + '\n')
            self.zustand_schreiben()

    # ---- STELLJOURNAL_V1 (V11): was wurde wann womit verstellt. Nichts hier darf einen Stellbefehl verhindern oder aendern; alles wirft nie.
    def _journal_bauen(self):
        self.journal, self.sj, self.j_lock, self.j_letzt, self.g24_stand, self.g24_offen, self.j_faden = None, None, threading.Lock(), {}, {}, {}, threading.local()
        try:
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from basis import stelljournal as sj
            if sj.STELLJOURNAL:
                h = self.geraete_heim
                self.sj = sj
                self.journal = sj.Journal(self.kanal_dir, absicht=os.path.join(h, 'verteiler', 'absicht.json') if h else None, treiber=os.path.join(h, 'treiber') if h else None)
        except Exception:   # noqa: BLE001
            self.journal = None

    def _journal_merken(self, eid, d):
        """was das Tor fuer seine eigene Pruefung gerade gelesen hat, liest das Journal nicht noch einmal (je Anfrage ein Faden)"""
        self.j_faden.gelesen = (eid, d)

    @staticmethod
    def _journal_wert(d, feld):
        if not isinstance(d, dict):
            return {}
        a = d.get('attributes') if isinstance(d.get('attributes'), dict) else {}
        v = a.get(feld) if feld == 'temperature' or (feld == 'operation_mode' and a.get(feld) is not None) else d.get('state')
        return {'wert': None if d.get('state') in ('unavailable', 'unknown', '', None) or isinstance(v, (dict, list)) else v, 'name': a.get('friendly_name'),
                'einheit': '\u00b0C' if feld == 'temperature' else a.get('unit_of_measurement')}

    def journal_stand(self, eid, feld):
        """-> {wert, name, einheit} der Entity oder {}; wie lange das dauern darf, begrenzt der Rufer"""
        try:
            rq = urllib.request.Request(self.ziel + '/api/states/' + urllib.parse.quote(eid, safe='._'), method='GET', headers={'Authorization': 'Bearer ' + self._zugang})
            with urllib.request.urlopen(rq, timeout=FRIST_VORHER) as r:
                return self._journal_wert(json.loads(r.read(1 << 20).decode('utf-8'), parse_constant=_kein_nan), feld)
        except Exception:   # noqa: BLE001
            return {}

    @staticmethod
    def journal_glied(sw, g):
        """gehoert das Glied zu einem Geraet? Helfer, Zeugen und Zaehler der eigenen Rechnung (Gruppe ladeziel/gen24 in HA) sind keine Stellung. Die Laufzeit
        im Geraet (GERAET_RUECKFALL_V1) auch nicht: sie zaehlt herunter und wird alle paar Minuten erneuert, das waere je Ladestunde zwoelfmal dieselbe Handlung."""
        return g.get('dienst') != 'increment' and g.get('ablauf') is not True and (g.get('geraet') is not None or sw == 'd2')

    def journal_vor(self, sw, g, eid):
        g_, self.j_faden.gelesen = getattr(self.j_faden, 'gelesen', None), None
        if self.journal is None or not self.journal_glied(sw, g):
            return None
        if g.get('ziel_feld'):   # START_AKTION_V1: keine Entity, nichts davor zu lesen
            return {}
        if g_ is not None and g_[0] == eid:
            return self._journal_wert(g_[1], g.get('feld'))
        try:
            erg = []
            f_ = threading.Thread(target=lambda: erg.append(self.journal_stand(eid, g.get('feld'))), daemon=True)
            f_.start()
            f_.join(WARTEN_VORHER)
            return erg[0] if erg and not f_.is_alive() else {}   # zu spaet gelesen kann schon der neue Wert sein
        except Exception:   # noqa: BLE001
            return {}

    def journal_nach(self, sw, g, eid, k, vor, st, fehler=None, plan=True):
        """nach dem Dienst: Eintrag und (im Hintergrund) Nachlesen"""
        try:
            if vor is None:
                return
            ok = st is not None and 200 <= st < 300
            if g.get('teil') == 'start':   # START_KNOPF_JOURNAL_V1: ein Druck hat keinen Wert -- der Zustand des Knopfs ist nur eine Uhrzeit; jeder Druck steht da
                self.journal.eintrag(sw, 'ha', eid, 'start', None, None, ok=ok, fehler=fehler or (None if ok else 'HTTP %s' % st), name=vor.get('name'), grund=None if plan else '')
                return
            soll = k.get(g['feld']) if g.get('feld') else {'turn_on': 'on', 'turn_off': 'off'}.get(g['dienst'])
            alt = vor.get('wert')
            with self.j_lock:
                if alt is None and not eid.startswith('script.') and self.sj.gleich(self.j_letzt.get(eid), soll):   # davor nicht lesbar, aber von uns schon so gestellt; ein Skript startet jedes Mal neu
                    return
                if ok:
                    self.j_letzt[eid] = soll
                else:
                    self.j_letzt.pop(eid, None)
            i = self.journal.eintrag(sw, 'ha', eid, g.get('rolle') if g.get('geraet') is None else (g.get('feld') or ('kontakt' if g.get('kontakt') or not g.get('teil') else str(g['teil']))), alt, soll, ok=ok,
                                     fehler=fehler or (None if ok else 'HTTP %s' % st), name=vor.get('name'), einheit=vor.get('einheit'),
                                     grund=None if plan else '')   # ein Rueckzug ohne scharf folgt keinem Plan
            if i is not None and ok:
                threading.Thread(target=self._journal_nachlesen, args=(i, eid, g.get('feld'), soll), daemon=True).start()
        except Exception:   # noqa: BLE001
            pass

    def _journal_nachlesen(self, i, eid, feld, soll):
        v = None
        for s_ in NACHLESEN_S:
            time.sleep(s_)
            if not self.sj.gleich(self.j_letzt.get(eid), soll):   # inzwischen etwas anderes gestellt: der Wert von jetzt gehoert nicht zu diesem Eintrag
                break
            w = self.journal_stand(eid, feld).get('wert')
            if not self.sj.gleich(self.j_letzt.get(eid), soll):
                break
            v = w if w is not None else v
            if self.sj.gleich(w, soll):
                break
        self.journal.gelesen(i, v)

    def journal_gen24(self, methode, rest, daten, st, b, fehler=None):
        """nach jeder Anfrage an den Gen24: Lesen merkt den Stand (und liest offene Eintraege nach), Schreiben gibt je Feld einen Eintrag"""
        try:
            if self.journal is None or rest not in GEN24_SCHREIBEN:
                return
            ok = st is not None and 200 <= st < 300
            j_ = time.time()
            tou = rest.endswith('timeofuse')
            if methode == 'GET':
                if not ok:
                    return
                d = json.loads(b.decode('utf-8'))
                w = {'timeofuse': self.sj.fenster(d)} if tou else {k: d[k] for k in GEN24_FELDER if k in d and not isinstance(d[k], (dict, list))}
                with self.j_lock:
                    auf = [(k, self.g24_offen.pop(k)) for k in w if k in self.g24_offen and w[k] is not None]
                    self.g24_stand.update({k: (v, j_) for k, v in w.items()})
                for k, i in auf:
                    self.journal.gelesen(i, w[k])
                return
            nein, ja = [], []
            if ok:   # der Gen24 sagt je Feld, was er angenommen hat
                try:
                    a_ = json.loads(b.decode('utf-8'))
                    nein, ja = list(a_.get('writeFailure') or []), list(a_.get('writeSuccess') or [])
                except (ValueError, AttributeError, TypeError, UnicodeDecodeError):
                    pass
            gut = ok
            for k, v in ({'timeofuse': self.sj.fenster(daten)} if tou else daten).items():
                ok = gut and not (nein and k not in ja)
                if gut and not ok:
                    fehler = 'vom Wechselrichter abgelehnt'
                with self.j_lock:
                    alt, um = self.g24_stand.get(k, (None, 0))
                    if ok:
                        self.g24_stand[k] = (v, j_)
                i = self.journal.eintrag('hausakku' if tou else GEN24_FELDER[k][0], 'wechselrichter', k, k, alt if j_ - um <= JOURNAL_G24_ALT_S else None, v, ok=ok,
                                         fehler=None if ok else fehler or 'HTTP %s' % st)
                with self.j_lock:
                    self.g24_offen.pop(k, None)
                    if i is not None and ok:
                        self.g24_offen[k] = i
        except Exception:   # noqa: BLE001
            pass

    def ha_zahl(self, eid):
        """RUECKZUG_V2: GET /api/states/<eid> mit dem Zugang des Tors -> endliche Zahl oder None. Wirft nie."""
        try:
            rq = urllib.request.Request(self.ziel + '/api/states/' + urllib.parse.quote(eid, safe='._'), method='GET',
                                        headers={'Authorization': 'Bearer ' + self._zugang})
            with urllib.request.urlopen(rq, timeout=FRIST_HA) as r:
                d = json.loads(r.read(1 << 20).decode('utf-8'), parse_constant=_kein_nan)
            self._journal_merken(eid, d)
            v = float(d.get('state'))
            return v if math.isfinite(v) else None
        except Exception:   # noqa: BLE001
            return None

    # ---- MELDEWEG_V1 (V14): Sensoren ohne MQTT-Broker
    def ha_zustand(self, eid):
        """-> (True, dict) da | (True, None) gibt es nicht (404) | (False, None) unlesbar. Wirft nie."""
        try:
            rq = urllib.request.Request(self.ziel + '/api/states/' + urllib.parse.quote(eid, safe='._'), method='GET',
                                        headers={'Authorization': 'Bearer ' + self._zugang})
            with urllib.request.urlopen(rq, timeout=FRIST_HA) as r:
                d = json.loads(r.read(ZUSTAND_MAX * 2).decode('utf-8'))
            return (True, d) if isinstance(d, dict) and isinstance(d.get('attributes'), dict) else (False, None)
        except urllib.error.HTTPError as x:
            return x.code == 404, None
        except Exception:   # noqa: BLE001
            return False, None

    def _verfall_laden(self):
        try:
            with open(os.path.join(self.kanal_dir, VERFALL_DATEI), encoding='ascii') as f:
                d = json.load(f)
            return dict((k, float(v)) for k, v in d.items() if _EID.match(k) and not isinstance(v, bool) and isinstance(v, (int, float)) and math.isfinite(v))
        except Exception:   # noqa: BLE001 -- keine oder kaputte Datei: der naechste POST merkt neu
            return {}

    def verfall_setzen(self, eid, ab):
        """(unter v_lock) ab: Zeitpunkt (epoch s) oder None (kein Verfall mehr). Wirft nie: der Zustand steht schon in HA."""
        if ab is None:
            self.verfall.pop(eid, None)
        else:
            self.verfall[eid] = ab
        try:
            p = os.path.join(self.kanal_dir, VERFALL_DATEI)
            with open(p + '.neu', 'w', encoding='ascii') as f:
                json.dump(self.verfall, f)
            os.replace(p + '.neu', p)
        except OSError:
            pass

    def verfall_pruefen(self, jetzt=None):
        """abgelaufene Sensoren auf unavailable setzen; HA unlesbar: beim naechsten Mal wieder."""
        t = time.time() if jetzt is None else jetzt
        for eid in sorted(e for e, ab in list(self.verfall.items()) if ab <= t):
            with self.v_lock:
                if self.verfall.get(eid, t + 1) > t:   # inzwischen ein neuer Wert
                    continue
                name, _z = self.schreiber_ziel(eid)
                ok, d = self.ha_zustand(eid) if name in NUR_EIGENE else (True, None)
                if not ok:
                    continue
                if d is not None and d['attributes'].get('herkunft') == 'app' and d.get('state') != 'unavailable':
                    at = dict((k, d['attributes'][k]) for k in VERFALL_BLEIBT if k in d['attributes'])
                    try:
                        st, _b = self.weiter('/api/states/' + eid, {'state': 'unavailable', 'attributes': dict(at, herkunft='app')})
                    except Exception:   # noqa: BLE001
                        continue
                    self.kanal('POST', '/api/states/' + eid, eid, 'durch', '%s Verfall: kein neuer Wert' % name, st, schreiber=name)
                    if st not in (200, 201):
                        continue
                self.verfall_setzen(eid, None)

    def _verfall_faden(self):
        while True:
            time.sleep(VERFALL_TAKT_S)
            try:
                if self.verfall:
                    self.verfall_pruefen()
            except Exception:   # noqa: BLE001 -- der Faden stirbt nie
                pass

    def ha_text(self, eid):
        """RUECKZUG_AN_V1: GET /api/states/<eid> mit dem Zugang des Tors -> Zustand (Text) oder None. Wirft nie."""
        try:
            rq = urllib.request.Request(self.ziel + '/api/states/' + urllib.parse.quote(eid, safe='._'), method='GET',
                                        headers={'Authorization': 'Bearer ' + self._zugang})
            with urllib.request.urlopen(rq, timeout=FRIST_HA) as r:
                d = json.loads(r.read(1 << 20).decode('utf-8'), parse_constant=_kein_nan)
            self._journal_merken(eid, d)
            v = d.get('state') if isinstance(d, dict) else None
            return v if isinstance(v, str) else None
        except Exception:   # noqa: BLE001
            return None

    def ha_soll(self, eid):
        """GRIFF_SOLL_TOR_V1 (V10): GET /api/states/<eid> -> die Soll-Temperatur (Attribut temperature) als endliche Zahl, None bei unlesbar/unavailable."""
        try:
            rq = urllib.request.Request(self.ziel + '/api/states/' + urllib.parse.quote(eid, safe='._'), method='GET',
                                        headers={'Authorization': 'Bearer ' + self._zugang})
            with urllib.request.urlopen(rq, timeout=FRIST_HA) as r:
                d = json.loads(r.read(1 << 20).decode('utf-8'), parse_constant=_kein_nan)
            self._journal_merken(eid, d)
            if not isinstance(d, dict) or d.get('state') in ('unavailable', 'unknown', None, ''):
                return None
            v = (d.get('attributes') or {}).get('temperature')
            if isinstance(v, bool):
                return None
            v = float(v)
            return v if math.isfinite(v) else None
        except Exception:   # noqa: BLE001
            return None

    def akku_merken(self, eid, g, bleibt=None):
        """AKKU_TOR_V1: vor einem scharfen Dienst an einem Akku-Glied den Zustand lesen und merken (Zahl bzw. Text). -> (True, '') | (False, Grund)."""
        j_ = time.time()
        if g['dienst'] == 'press':   # KNOPF_V1: hat keinen Zustand davor
            return True, ''
        if g['feld'] in ('value', 'temperature'):   # GRIFF_SOLL_TOR_V1: die Soll-Temperatur steht im Attribut, nicht im Zustand
            v = self.ha_zahl(eid) if g['feld'] == 'value' else self.ha_soll(eid)
            f_ = (lambda V: vorher_merken(V, eid, v, j_, bleibt))
        else:
            v = self.ha_text(eid)
            v = None if v in ('unavailable', 'unknown', '') else v
            f_ = (lambda V: vorher_text_merken(V, eid, v, j_, bleibt))
        if v is None:
            return False, 'Zustand davor unlesbar'
        p = os.path.join(self.kanal_dir, VORHER_DATEI)
        try:
            with self.vorher_lock:
                V = vorher_lesen(p)
                f_(V)
                vorher_schreiben(p, V)
        except Exception as x:   # noqa: BLE001
            return False, 'Merken gescheitert (%s)' % type(x).__name__
        return True, ''

    def an_merken(self, eid):
        """RUECKZUG_AN_STRENG_V1: vor einem scharfen turn_off an einem Glied mit Normal 'an' den Zustand lesen, 'on' merken und nachlesen.
        -> (True, '') | (False, Grund). Wirft nie."""
        z = self.ha_text(eid)
        if z != 'on':
            return False, 'Zustand davor %s' % ('unlesbar' if z is None else ('nicht an (%s)' % z if z in ('off', 'unavailable', 'unknown') else 'nicht an'))
        j_ = time.time()
        p = os.path.join(self.kanal_dir, VORHER_DATEI)
        try:
            with self.vorher_lock:
                V = vorher_lesen(p)
                vorher_merken(V, eid, 1.0, j_, 1.0)
                vorher_schreiben(p, V)
                V2 = vorher_lesen(p)
        except Exception as x:   # noqa: BLE001
            return False, 'an nicht gemerkt (%s)' % type(x).__name__
        if not any(isinstance(e, dict) and e.get('wert') == 1.0 and e.get('um') == j_ for e in V2['werte'].get(eid) or []):
            return False, 'an nicht gemerkt (nachgelesen fehlt es)'
        return True, ''

    def vorher(self, fn):
        """RUECKZUG_V2: fn(V) unter der Sperre auf der Datei des Tors; schreibt zurueck. -> Ergebnis von fn"""
        p = os.path.join(self.kanal_dir, VORHER_DATEI)
        with self.vorher_lock:
            V = vorher_lesen(p)
            r = fn(V)
            vorher_schreiben(p, V)
            return r

    def zurueck_da(self, eid, art):
        """GRUNDWERT_BLEIBT_V1: der Rueckweg dieses Glieds ist angenommen (art: werte | texte). Scheitert das Merken, bleibt die Marke -- wirft nie, der Dienst ist schon gegangen."""
        p = os.path.join(self.kanal_dir, VORHER_DATEI)
        try:
            with self.vorher_lock:
                V = vorher_lesen(p)
                if _zurueck_erneuern(V[art].get(eid), time.time()):
                    vorher_schreiben(p, V)
        except Exception:   # noqa: BLE001
            pass

    def marken_start(self):
        """GRUNDWERT_BLEIBT_V1: marken_nachtragen an der Datei des Tors (keine Datei: nichts). Wirft nie."""
        p = os.path.join(self.kanal_dir, VORHER_DATEI)
        try:
            with self.vorher_lock:
                if os.path.exists(p):
                    V = vorher_lesen(p)
                    if marken_nachtragen(V, self.glieder, self.geraete_heim):
                        vorher_schreiben(p, V)
        except Exception:   # noqa: BLE001 -- dann gilt weiter VORHER_TAGE
            pass

    def weiter(self, pfad, d):
        """-> (status, bytes) von HA; wirft bei Netz-/Zeitfehler."""
        rq = urllib.request.Request(self.ziel + pfad, data=json.dumps(d, ensure_ascii=True).encode('ascii'), method='POST',
                                    headers={'Authorization': 'Bearer ' + self._zugang, 'Content-Type': 'application/json'})
        try:
            with urllib.request.urlopen(rq, timeout=FRIST_HA) as r:
                return r.status, r.read(1 << 20)
        except urllib.error.HTTPError as e:
            try:
                b = e.read(1 << 20)
            except Exception:
                b = b''
            return e.code, b


    def gen24_weiter(self, methode, pfad, daten=None):
        """SCHREIBTOR_V2 G5: -> (status, bytes) vom Gen24 ueber die eigene Digest-Sitzung; eine Anfrage zugleich. Wirft bei Netzfehler."""
        with self.g24_lock:
            r = self.g24.anfrage(methode, pfad, daten)
        b = r.content if isinstance(r.content, bytes) else b''
        if len(b) > GEN24_ANTWORT_MAX:
            raise ValueError('Antwort groesser %d B' % GEN24_ANTWORT_MAX)
        if self._g24_pw and self._g24_pw.encode('utf-8') in b:
            raise ValueError('Antwort enthielt den Zugang')
        return r.status_code, b


class Anfrage(http.server.BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    server_version = 'Schreibtor'
    sys_version = ''

    def log_message(self, *a):
        pass

    def _antwort(self, status, obj=None, roh=None):
        b = roh if roh is not None else json.dumps(obj, ensure_ascii=True).encode('ascii')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(b)))
        self.send_header('Connection', 'close')
        self.end_headers()
        self.wfile.write(b)
        self.close_connection = True

    def _sperre(self, pfad, grund, status=403, eid=None, schreiber=None):
        self.server.tor.kanal(self.command, pfad, eid, 'gesperrt', grund, schreiber=schreiber)
        return self._antwort(status, {'message': GESPERRT, 'grund': grund})

    def _alle(self):
        tor = self.server.tor
        try:
            w = (self.requestline or '').split()
            if len(w) != 3:
                self.request_version = 'HTTP/1.0'
                return self._sperre('<HTTP/0.9>', 'Anfragezeile unvollstaendig', 400)
            roh = w[1]
            pfad_k = roh.split('?', 1)[0][:200]
            art, dom, dienst, grund = regel(self.command, roh)
            if self.headers.get('Transfer-Encoding') is not None or self.headers.get('Upgrade') is not None:
                return self._sperre(pfad_k, 'Transfer-Encoding/Upgrade')
            if art == 'auskunft':
                return self._antwort(200, tor.zustand())
            if art == 'gesperrt':
                return self._sperre(pfad_k, grund)
            if art in ('gen24_lesen', 'gen24_schreiben'):   # SCHREIBTOR_V2
                return self._gen24(tor, art, pfad_k, dienst)
            if art == 'zustand':   # ZUSTAND_V1 Regel Z
                return self._zustand(tor, pfad_k, dienst)
            cl = self.headers.get_all('Content-Length') or []
            if len(cl) != 1 or not _CL.fullmatch(cl[0].strip()):
                return self._sperre(pfad_k, 'Content-Length fehlt oder mehrfach', 400)
            n = int(cl[0].strip())
            if not 1 <= n <= KOERPER_MAX:
                return self._sperre(pfad_k, 'Koerper leer oder groesser %d B' % KOERPER_MAX, 413)
            d, f = koerper_lesen(self.rfile.read(n))
            if f:
                return self._sperre(pfad_k, f[1], f[0])
            eid = d.get('entity_id')
            if 'entity_id' not in d and isinstance(d.get('device_id'), str):   # START_AKTION_V1: das Glied findet sich ueber die Kennung des Geraets
                eid = 'geraet:' + d['device_id'][:40]
            if not isinstance(eid, str):
                return self._sperre(pfad_k, 'entity_id kein einzelner Text')
            if dom == MELDUNG_DOMAIN:   # PROFIL_TOR_V1 (V6): nie eine Meldung (der Kanal traegt sie)
                return self._sperre(pfad_k, 'Meldungen gehen nie durch das Tor', eid=eid)
            sw, g = tor.glied_zu(dom, dienst, eid)
            if g is None and tor.schreiber_datei is not None:   # ZUSTAND_V1 Regel D: ein Dienst eines Lesers (ohne Schreiber-Datei wie V2)
                name, lz = tor.schreiber_ziel(eid, '%s/%s' % (dom, dienst))
                if lz is not None:
                    return self._leser(tor, pfad_k, d, eid, name, lz)
            if g is None:
                return self._sperre(pfad_k, 'kein Stellglied fuer %s/%s mit dieser Entity' % (dom, dienst), eid=eid)
            if g.get('geraet') is not None:   # GERAETE_GLIEDER_V1 (V5): eigener Weg (Koerper, Bereich, scharf genau dieser Stellweg)
                return self._geraet(tor, pfad_k, d, eid, sw, g)
            if set(d) != {'entity_id', g['feld']}:
                return self._sperre(pfad_k, 'Felder: genau entity_id und %s' % g['feld'], eid=eid)
            wg = wert_pruefen(g['feld'], d[g['feld']], g['domain'])
            if wg:
                return self._sperre(pfad_k, wg, eid=eid)
            ok, txt = scharf_glied(tor.scharf_datei, sw)   # SCHREIBTOR_V2: Stellweg oder Gruppe
            if not ok:
                return self._sperre(pfad_k, txt, eid=eid)
            vor = tor.journal_vor(sw, g, eid)   # STELLJOURNAL_V1
            if vor is not None:   # in der Lesezeit entschaerft (Not-Aus): nicht mehr stellen
                ok, txt = scharf_glied(tor.scharf_datei, sw)
                if not ok:
                    return self._sperre(pfad_k, txt, eid=eid)
            try:
                st, b = tor.weiter(pfad_k, {'entity_id': eid, g['feld']: d[g['feld']]})
            except Exception as x:
                tor.journal_nach(sw, g, eid, d, vor, None, 'HA nicht erreichbar')
                tor.kanal(self.command, pfad_k, eid, 'fehler', 'HA nicht erreichbar (%s)' % type(x).__name__)
                return self._antwort(502, {'message': 'Schreibtor: HA nicht erreichbar'})
            tor.journal_nach(sw, g, eid, d, vor, st)
            tor.kanal(self.command, pfad_k, eid, 'durch', '%s %s' % (sw, txt), st)
            return self._antwort(st, roh=b)
        except Exception as x:
            try:
                tor.kanal(self.command, '<intern>', None, 'fehler', 'interner Fehler (%s)' % type(x).__name__)
                self._antwort(500, {'message': 'Schreibtor: interner Fehler'})
            except Exception:
                pass

    def _geraet(self, tor, pfad_k, d, eid, sw, g):
        """GERAETE_GLIEDER_V1 (V5): ein Dienst an einem Glied eines Geraets."""
        wg = geraet_wert_pruefen(g, d)
        if wg:
            return self._sperre(pfad_k, wg, eid=eid)
        ok, txt = scharf_lage(tor.scharf_datei, sw)   # genau dieser Stellweg, nie eine Gruppe
        scharf_ = ok
        akku_ = g.get('teil') == 'akku'
        if not ok and akku_:   # AKKU_TOR_V1: ohne scharf nur auf den Grundwert, der vor einem scharfen Dienst des Tors stand, hoechstens 3 je Stunde
            ok_r, txt_r = rueckzug_pruefen(g, d, tor.geraete_heim, sw)
            if ok_r:
                v_, j_ = akku_wert(g, d), time.time()
                ok_r, t2_ = tor.vorher(lambda V: vorher_rueckzug(V, eid, 0.0, j_, False) if g['dienst'] == 'press' else vorher_rueckzug(V, eid, v_, j_, True) if isinstance(v_, float) else vorher_text_rueckzug(V, eid, v_, j_, akku_schluessel(g)))   # KNOPF_V1: nur gezaehlt
                txt_r = txt_r if ok_r else t2_
            if not ok_r:   # AKKU_TOR_V1
                return self._sperre(pfad_k, '%s; kein Rueckzug: %s' % (txt, txt_r), eid=eid)
            txt = txt_r
        elif ok and akku_:   # AKKU_TOR_V1: scharf -- den Wert davor lesen und merken; unlesbar oder Merken gescheitert -> gesperrt (sonst kein Rueckzug)
            wa_ = akku_soll_pruefen(g, d, tor.geraete_heim, sw)   # AKKU_WERTE_V1: nur Werte der Griffe, $w im Bereich oder der Grundwert
            if wa_:
                return self._sperre(pfad_k, '%s; gesperrt: %s' % (txt, wa_), eid=eid)
            ok_m, txt_m = tor.akku_merken(eid, g, grundwert_lesen(g, tor.geraete_heim, sw))
            if not ok_m:
                return self._sperre(pfad_k, '%s; gesperrt: %s' % (txt, txt_m), eid=eid)
        elif not ok:   # RUECKZUG_V1: ohne scharf nur der Rueckzug auf den Normalwert
            ok_r, txt_r = rueckzug_pruefen(g, d, tor.geraete_heim, sw)
            if ok_r and g['dienst'] == 'turn_on':   # RUECKZUG_AN_V1: nur auf ein 'on', das das Tor vor einem scharfen turn_off gemerkt hat, hoechstens 3 je Stunde
                j_ = time.time()
                ok_r, t2_ = tor.vorher(lambda V: vorher_rueckzug(V, eid, 1.0, j_, True))
                txt_r = txt_r if ok_r else t2_.replace('value 1.0 stand vor keinem scharfen set_value', 'an stand vor keinem scharfen turn_off')
            if ok_r and g['dienst'] in ('set_value', 'select_option', 'set_operation_mode', 'increment'):   # RUECKZUG_V2: eine Zahl nur auf einen Vorher-Wert des Tors, hoechstens 3 je Stunde (V6: auch das Wort eines Profils)
                v_, j_ = (float(d[g['feld']]) if g['feld'] == 'value' else 0.0), time.time()
                ok_r, t2_ = tor.vorher(lambda V: vorher_rueckzug(V, eid, v_, j_, g.get('normal') == 'basis'))
                txt_r = txt_r if ok_r else t2_
            if not ok_r:
                return self._sperre(pfad_k, '%s; kein Rueckzug: %s' % (txt, txt_r), eid=eid)
            txt = txt_r
        elif g['dienst'] == 'turn_off' and RUECKZUG_AN and g.get('normal') == 'an' and g.get('ruhe') is None:   # RUECKZUG_AN_V1: scharf -- 'on' davor merken
            if RUECKZUG_AN_STRENG:   # RUECKZUG_AN_STRENG_V1: nur weiter, wenn 'on' gelesen UND gemerkt -- sonst bleibt das Geraet an
                ok_m, txt_m = tor.an_merken(eid)
                if not ok_m:
                    return self._sperre(pfad_k, '%s; turn_off gesperrt: %s -- das Geraet bleibt an' % (txt, txt_m), eid=eid)
            elif tor.ha_text(eid) == 'on':
                j_ = time.time()
                tor.vorher(lambda V: vorher_merken(V, eid, 1.0, j_, 1.0))
        elif g['dienst'] == 'set_value' and RUECKZUG and g.get('ruhe') is None:   # RUECKZUG_V2: scharf -- den Wert davor merken (V6: nicht fuer Profil-Glieder, ihr Normal steht fest)
            c_ = tor.ha_zahl(eid)
            if c_ is not None:
                j_, gw_ = time.time(), grundwert_lesen(g, tor.geraete_heim, sw)
                tor.vorher(lambda V: vorher_merken(V, eid, c_, j_, gw_))
        k = {g['ziel_feld']: g['ziel']} if g.get('ziel_feld') else {'entity_id': eid}   # START_AKTION_V1
        if g['feld']:
            k[g['feld']] = d[g['feld']]
        jsw, jg, jplan = tor.absender_glied(g['domain'], g['dienst'], eid, self.headers.get('X-Stellweg'), sw, g, scharf_)   # ABSENDER_V1: nur fuers Journal
        vor = tor.journal_vor(jsw, jg, eid)   # STELLJOURNAL_V1
        if vor is not None and scharf_:   # in der Lesezeit entschaerft (Not-Aus): nicht mehr stellen
            ok, t2_ = scharf_lage(tor.scharf_datei, sw)
            if not ok:
                return self._sperre(pfad_k, t2_, eid=eid)
        try:
            st, b = tor.weiter(pfad_k, k)
        except Exception as x:
            tor.journal_nach(jsw, jg, eid, k, vor, None, 'HA nicht erreichbar', plan=jplan)
            tor.kanal(self.command, pfad_k, eid, 'fehler', 'HA nicht erreichbar (%s)' % type(x).__name__)
            return self._antwort(502, {'message': 'Schreibtor: HA nicht erreichbar'})
        if not scharf_ and 200 <= st < 300 and g['dienst'] != 'press':   # GRUNDWERT_BLEIBT_V1: erst jetzt faellt die Marke
            tor.zurueck_da(eid, 'texte' if akku_ and isinstance(akku_wert(g, d), str) else 'werte')
        tor.journal_nach(jsw, jg, eid, k, vor, st, plan=jplan)
        tor.kanal(self.command, pfad_k, eid, 'durch', '%s %s' % (sw, txt), st)
        return self._antwort(st, roh=b)

    def _schreiber_frei(self, tor, name):
        """ZUSTAND_V1: -> (True, Text) | (False, Grund): Schreiber nicht doppelt belegt und laut Schreiber-Datei an."""
        e = tor.ziele.get(name) or {}
        if e.get('gesperrt'):
            return False, e['gesperrt']
        return schreiber_lage(tor.schreiber_datei, name)

    def _weiter_schreiber(self, tor, pfad_k, eid, name, koerper, txt):
        """ZUSTAND_V1: weiter an HA mit dem echten Zugang, Kanal mit Schreiber; Status und Koerper von HA zurueck."""
        try:
            st, b = tor.weiter(pfad_k, koerper)
        except Exception as x:
            tor.kanal(self.command, pfad_k, eid, 'fehler', 'HA nicht erreichbar (%s)' % type(x).__name__, schreiber=name)
            return self._antwort(502, {'message': 'Schreibtor: HA nicht erreichbar'})
        tor.kanal(self.command, pfad_k, eid, 'durch', '%s %s' % (name, txt), st, schreiber=name)
        self._antwort(st, roh=b)
        return st   # MELDEWEG_V1: der Status fuer _melden

    def _zustand(self, tor, pfad_k, eid):
        """ZUSTAND_V1 Regel Z: POST /api/states/<eid> (eid schon nach _ZUSTAND geprueft)."""
        if tor.schreiber_datei is None:
            return self._sperre(pfad_k, 'Schreiber nicht eingerichtet', eid=eid)
        name, z = tor.schreiber_ziel(eid)   # zuerst, damit jede Sperre beim Schreiber gezaehlt wird (None: keiner)
        cl = self.headers.get_all('Content-Length') or []
        if len(cl) != 1 or not _CL.fullmatch(cl[0].strip()):
            return self._sperre(pfad_k, 'Content-Length fehlt oder mehrfach', 400, eid=eid, schreiber=name)
        n = int(cl[0].strip())
        if not 1 <= n <= ZUSTAND_MAX:
            return self._sperre(pfad_k, 'Koerper leer oder groesser %d B' % ZUSTAND_MAX, 413, eid=eid, schreiber=name)
        d, f = koerper_lesen(self.rfile.read(n))
        if f:
            return self._sperre(pfad_k, f[1], f[0], eid=eid, schreiber=name)
        k, g_ = zustand_pruefen(d)
        if g_:
            return self._sperre(pfad_k, g_, eid=eid, schreiber=name)
        if z is None:
            return self._sperre(pfad_k, 'kein Schreiber fuer diese Entity', eid=eid)
        ok, txt = self._schreiber_frei(tor, name)
        if not ok:
            return self._sperre(pfad_k, txt, eid=eid, schreiber=name)
        if name in NUR_EIGENE:
            return self._melden(tor, pfad_k, eid, name, k, txt)
        return self._weiter_schreiber(tor, pfad_k, eid, name, k, txt)

    def _melden(self, tor, pfad_k, eid, name, k, txt):
        """MELDEWEG_V1 (V14): nur ueber nichts oder einen Zustand der App; danach die Frist."""
        vk = self.headers.get_all(VERFALL_KOPF) or []
        if vk and (len(vk) != 1 or not _VERFALL.fullmatch(vk[0].strip())):
            return self._sperre(pfad_k, 'Kopf %s unbrauchbar' % VERFALL_KOPF, 400, eid=eid, schreiber=name)
        with tor.v_lock:
            da, d = tor.ha_zustand(eid)
            if not da:
                tor.kanal(self.command, pfad_k, eid, 'fehler', 'Zustand davor unlesbar', schreiber=name)
                return self._antwort(502, {'message': 'Schreibtor: HA nicht erreichbar'})
            if d is not None and d['attributes'].get('herkunft') != 'app':
                return self._sperre(pfad_k, 'die Entity gehoert nicht der App (MQTT oder fremd)', eid=eid, schreiber=name)
            st = self._weiter_schreiber(tor, pfad_k, eid, name, k, txt)
            if st in (200, 201):
                tor.verfall_setzen(eid, time.time() + int(vk[0].strip()) if vk else None)

    def _leser(self, tor, pfad_k, d, eid, name, lz):
        """ZUSTAND_V1 Regel D: ein Dienst eines Lesers; Koerper genau entity_id (+ Wertfeld)."""
        soll = {'entity_id'} | ({lz['feld']} if lz['feld'] else set())
        if set(d) != soll:
            return self._sperre(pfad_k, 'Felder: genau %s' % ' und '.join(sorted(soll)), eid=eid, schreiber=name)
        if lz['feld']:
            wg = leser_wert_pruefen(d[lz['feld']])
            if wg:
                return self._sperre(pfad_k, wg, eid=eid, schreiber=name)
        ok, txt = self._schreiber_frei(tor, name)
        if not ok:
            return self._sperre(pfad_k, txt, eid=eid, schreiber=name)
        k = {'entity_id': eid}
        if lz['feld']:
            k[lz['feld']] = d[lz['feld']]
        return self._weiter_schreiber(tor, pfad_k, eid, name, k, txt)

    def _gen24(self, tor, art, pfad_k, rest):
        """SCHREIBTOR_V2 G2-G5: ein Gen24-Pfad (rest ohne /gen24); Kopfzeilen des Skripts (auch Authorization) gehen nie weiter."""
        if tor.g24 is None:
            return self._sperre(pfad_k, 'Gen24-Ziel nicht eingerichtet')
        daten, felder = None, ''
        cl = self.headers.get_all('Content-Length') or []
        if art == 'gen24_lesen':
            if any(c.strip() not in ('', '0') for c in cl):
                return self._sperre(pfad_k, 'Gen24 lesend: ohne Koerper')
            txt = 'gen24 lesend'
        else:
            if len(cl) != 1 or not _CL.fullmatch(cl[0].strip()):
                return self._sperre(pfad_k, 'Content-Length fehlt oder mehrfach', 400)
            n = int(cl[0].strip())
            if not 1 <= n <= KOERPER_MAX:
                return self._sperre(pfad_k, 'Koerper leer oder groesser %d B' % KOERPER_MAX, 413)
            daten, f = koerper_lesen(self.rfile.read(n))
            if f:
                return self._sperre(pfad_k, f[1], f[0])
            if rest == '/api/config/batteries':
                sws, g_ = gen24_batterien_pruefen(daten)
                if g_:
                    return self._sperre(pfad_k, g_)
                felder = ' Felder ' + ','.join(sorted(daten))
            elif rest == '/api/config/timeofuse':
                g_ = gen24_tou_pruefen(daten)
                if g_:
                    return self._sperre(pfad_k, g_)
                sws = {'hausakku'}
                felder = ' %d Fenster' % len(daten['timeofuse'])
            else:   # zweite Wand hinter regel(): nur die zwei Schreibpfade
                return self._sperre(pfad_k, 'Gen24: Pfad nicht erlaubt')
            txts = []
            for sw in sorted(sws):
                ok, t_ = scharf_lage(tor.scharf_datei, sw)
                if not ok:
                    return self._sperre(pfad_k, t_ + felder)
                txts.append('%s %s' % (sw, t_))
            txt = '; '.join(txts) + felder
        try:
            st, b = tor.gen24_weiter(self.command, rest, daten)
        except Exception as x:
            tor.journal_gen24(self.command, rest, daten, None, b'', 'Wechselrichter nicht erreichbar')   # STELLJOURNAL_V1
            tor.kanal(self.command, pfad_k, None, 'fehler', 'Gen24 nicht erreichbar oder Antwort verworfen (%s)' % type(x).__name__)
            return self._antwort(502, {'message': 'Schreibtor: Gen24 nicht erreichbar'})
        tor.journal_gen24(self.command, rest, daten, st, b)   # STELLJOURNAL_V1
        tor.kanal(self.command, pfad_k, None, 'durch', txt, st)
        return self._antwort(st, roh=b)

    do_GET = do_POST = do_PUT = do_DELETE = do_PATCH = do_HEAD = do_OPTIONS = _alle


# ------------------------------------------------------ Dienst
def dienst(a):
    g = nicht_auslesbar()
    if g:
        print('HINWEIS %s: nicht auslesbar: %s' % (VERSION, g), flush=True)
    if a.zugang_fd is None:
        print('FEHLER %s: --zugang-fd fehlt' % VERSION)
        return 2
    z, g = zugang_aus_fd(a.zugang_fd)
    if g:
        print('FEHLER %s: %s' % (VERSION, g))
        return 2
    for k in ('ziel', 'anlage', 'scharf_datei', 'kanal'):
        if not getattr(a, k):
            print('FEHLER %s: --%s fehlt' % (VERSION, k.replace('_', '-')))
            return 2
    g24pw = None
    if a.gen24_fd is not None:   # SCHREIBTOR_V2 G1: das Gen24-Passwort nur aus einer Pipe
        g24pw, g = zugang_aus_fd(a.gen24_fd)
        if g:
            print('FEHLER %s: Gen24: %s' % (VERSION, g))
            return 2
    try:
        tor = Tor(a.ziel, z, a.anlage, a.scharf_datei, a.kanal, a.port, gen24_host=a.gen24_host, gen24_pw=g24pw, gen24_user=a.gen24_user,
                  schreiber_datei=a.schreiber_datei, waechter_namen=a.waechter_namen, geraete_heim=a.geraete_heim)   # ZUSTAND_V1; WNAMEN_V1 (V4); RUECKZUG_V1
    except Exception as x:
        print('FEHLER %s: %s: %s' % (VERSION, type(x).__name__, str(x)[:200]))
        return 2
    print('%s laeuft auf %s:%d' % (VERSION, HOST, tor.port), flush=True)
    try:
        tor.server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


# ------------------------------------------------------ Selbsttest
def _roh(port, daten, warte=10):
    s = socket.create_connection((HOST, port), timeout=warte)
    try:
        s.sendall(daten)
        teile = []
        while True:
            x = s.recv(65536)
            if not x:
                break
            teile.append(x)
        return b''.join(teile)
    finally:
        s.close()


def _wirft(f):
    try:
        f()
        return False
    except ValueError:
        return True


def __getattr__(name):   # PRUEFTEIL_V1: Selbsttest und Attrappen liegen in pruef/schreibtor_teil.py und kommen erst, wenn jemand sie braucht
    if name not in ('selbsttest', 'mutanten', 'MUTANTEN'):
        raise AttributeError(name)
    import importlib.util as ilu   # ueber den Pfad: als Datei gestartet liegt basis nicht auf sys.path
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'schreibtor', name)


def main(argv=None):
    ap = argparse.ArgumentParser(description='Schreibtor: die eine Schreibstelle fuer die Stellglieder eines scharfen Stellwegs')
    ap.add_argument('--dienst', action='store_true')
    ap.add_argument('--selbsttest', action='store_true')
    ap.add_argument('--mutanten', action='store_true')   # GERAETE_GLIEDER_V1 (V5)
    ap.add_argument('--geraete-heim')          # RUECKZUG_V1 (V5): Kettenheim -- treiber/<stellweg>/basis.json fuer den Rueckzug einer Zahl auf die Basis
    ap.add_argument('--ziel')
    ap.add_argument('--zugang-fd', type=int)
    ap.add_argument('--anlage')
    ap.add_argument('--scharf-datei')
    ap.add_argument('--kanal')
    ap.add_argument('--port', type=int, default=PORT)
    ap.add_argument('--gen24-host')            # SCHREIBTOR_V2: HOST[:PORT] des Gen24 (ohne http://)
    ap.add_argument('--gen24-fd', type=int)    # SCHREIBTOR_V2: Gen24-Passwort aus diesem Dateideskriptor (Pipe bis EOF)
    ap.add_argument('--gen24-user', default='customer')
    ap.add_argument('--schreiber-datei')       # ZUSTAND_V1: je Anfrage frisch gelesen; ohne: jede Zustands-Anfrage 403
    ap.add_argument('--waechter-namen')        # WNAMEN_V1 (V4): Standort-Tabelle des Waechters (Ziel 'wnamen'); ohne: das Ziel des Waechters hat nur einen Grund
    a = ap.parse_args(argv)
    if a.selbsttest:
        return __getattr__('selbsttest')()
    if a.mutanten:   # GERAETE_GLIEDER_V1 (V5)
        return __getattr__('mutanten')()
    if a.dienst:
        return dienst(a)
    ap.error('--dienst oder --selbsttest')


if __name__ == '__main__':
    sys.exit(main())
