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
_HA_STAENDE, _HA_GET = [None], [None]   # RUECKZUG_V2: nur der Selbsttest -- Zustaende der HA-Attrappe fuer GET /api/states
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


def _wirft_io():
    raise IOError('Attrappe weg')


def _status(antwort):
    try:
        return int(antwort.split(b' ', 2)[1])
    except Exception:
        return None


_UM = '\u00dcberschuss laden'   # WORT_UMLAUT_V1: nur fuer den Selbsttest


def selbsttest():
    ok, fehl = [0], [0]

    def ck(name, bed, info=''):
        if bed:
            ok[0] += 1
            print('  ok    %s' % name)
        else:
            fehl[0] += 1
            print('  FEHL  %s %s' % (name, str(info)[:300]))
    td = tempfile.mkdtemp(prefix='schreibtor_')
    zug = 'ZUGANG-' + os.urandom(12).hex()
    ha_log = []
    ha_art = ['ok']
    ha_staende, ha_get = {}, []   # RUECKZUG_V2
    _HA_STAENDE[0], _HA_GET[0] = ha_staende, ha_get
    global NACHLESEN_S
    NACHLESEN_S = ()   # STELLJOURNAL_V1: das Nachlesen prueft selbsttest_journal; sonst zaehlt es in die Lese-Kontrollen der anderen Teile

    class HA(http.server.BaseHTTPRequestHandler):
        protocol_version = 'HTTP/1.1'

        def log_message(self, *a):
            pass

        def do_POST(self):
            n = int(self.headers.get('Content-Length') or 0)
            b = self.rfile.read(n)
            ha_log.append({'pfad': self.path, 'auth': self.headers.get('Authorization'), 'ct': self.headers.get('Content-Type'), 'koerper': b, 'absender': self.headers.get('X-Stellweg')})
            st, kb = (500, b'{"message":"kaputt"}') if ha_art[0] == '500' else (200, b'[{"entity_id":"attrappe"}]')
            self.send_response(st)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(kb)))
            self.end_headers()
            self.wfile.write(kb)

        def do_GET(self):   # RUECKZUG_V2: GET /api/states/<eid> aus ha_staende (nicht in ha_log); sonst wie POST
            if not self.path.startswith('/api/states/'):
                return self.do_POST()
            e_ = urllib.parse.unquote(self.path[len('/api/states/'):])
            ha_get.append((e_, self.headers.get('Authorization')))
            v_ = ha_staende.get(e_, 'unknown')   # GRIFF_SOLL_TOR_V1: ein Stand als dict traegt state und attributes
            kb = json.dumps(dict(v_, entity_id=e_) if isinstance(v_, dict) else {'entity_id': e_, 'state': v_}).encode()
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(kb)))
            self.end_headers()
            self.wfile.write(kb)
    ha = http.server.ThreadingHTTPServer((HOST, 0), HA)
    ha.daemon_threads = True
    threading.Thread(target=ha.serve_forever, daemon=True).start()
    tor = None
    try:
        an = os.path.join(td, 'anlage')
        os.makedirs(an)
        kat = {'version': 1, 'eintraege': {'d2.modus': {'gruppe': 'rolle', 'domain': ['select'], 'text': 'Betriebsart'},
                                           'd2.last_w': {'gruppe': 'rolle', 'domain': ['number'], 'text': 'Ausgangsleistung'},
                                           'd2.ladegrenze': {'gruppe': 'rolle', 'domain': ['number'], 'text': 'Ladegrenze'}}}
        json.dump(kat, open(os.path.join(an, 'katalog.json'), 'w'))
        json.dump({'version': 1, 'zuordnung': {'d2.modus': 'select.pruef_modus', 'd2.last_w': 'number.pruef_last'}}, open(os.path.join(an, 'anlage.json'), 'w'))
        sf = os.path.join(td, 'scharf.json')
        kd = os.path.join(td, 'kanal')

        def scharf(**k):
            e = {'scharf': True, 'bis': time.time() + 600, 'grund': 'Test'}
            e.update(k)
            json.dump({'fassung': 1, 'stellwege': {'d2': e}}, open(sf, 'w'))
        r, w = os.pipe()
        os.write(w, (zug + '\n').encode())
        os.close(w)
        z, g = zugang_aus_fd(r)
        ck('Zugang aus der Pipe bis EOF, fd danach zu', z == zug and g is None and _fd_zu(r), (g,))
        ck('Zugang: fd 0/1/2 abgewiesen', zugang_aus_fd(1)[0] is None)
        tor = Tor('http://%s:%d' % (HOST, ha.server_address[1]), z, an, sf, kd, 0)
        threading.Thread(target=tor.server.serve_forever, daemon=True).start()
        P = tor.port
        ck('bindet nur 127.0.0.1', tor.server.server_address[0] == '127.0.0.1')

        def post(pfad, d=None, roh_b=None, kopf=''):
            b = roh_b if roh_b is not None else json.dumps(d).encode()
            return _roh(P, ('POST %s HTTP/1.1\r\nHost: x\r\nContent-Type: application/json\r\nContent-Length: %d\r\n%s\r\n' % (pfad, len(b), kopf)).encode() + b)

        def neu_bei_ha(f):
            n0 = len(ha_log)
            a = f()
            return a, len(ha_log) - n0
        scharf()
        a, n = neu_bei_ha(lambda: post('/api/services/select/select_option', {'entity_id': 'select.pruef_modus', 'option': 'Prioritize power storage'}))
        ck('select_option erlaubt: bei HA mit echtem Zugang, Antwort zurueck', _status(a) == 200 and n == 1 and ha_log[-1]['auth'] == 'Bearer ' + zug and
           ha_log[-1]['pfad'] == '/api/services/select/select_option' and b'attrappe' in a and ha_log[-1]['ct'] == 'application/json', a[:200])
        ck('Koerper bei HA kanonisch: genau entity_id und option', json.loads(ha_log[-1]['koerper']) == {'entity_id': 'select.pruef_modus', 'option': 'Prioritize power storage'})
        a, n = neu_bei_ha(lambda: post('/api/services/number/set_value', {'entity_id': 'number.pruef_last', 'value': 800}))
        ck('set_value erlaubt (Ausgangsleistung 800)', _status(a) == 200 and n == 1 and json.loads(ha_log[-1]['koerper']) == {'entity_id': 'number.pruef_last', 'value': 800}, a[:200])
        faelle = [
            ('falsche Entity', '/api/services/number/set_value', {'entity_id': 'number.fremd', 'value': 1}, 403),
            ('zwei Entities (Liste)', '/api/services/number/set_value', {'entity_id': ['number.pruef_last', 'number.fremd'], 'value': 1}, 403),
            ('Zusatzfeld', '/api/services/number/set_value', {'entity_id': 'number.pruef_last', 'value': 1, 'x': 1}, 403),
            ('Wertfeld fehlt', '/api/services/number/set_value', {'entity_id': 'number.pruef_last'}, 403),
            ('Wert ausserhalb', '/api/services/number/set_value', {'entity_id': 'number.pruef_last', 'value': 10001}, 403),
            ('Wert negativ', '/api/services/number/set_value', {'entity_id': 'number.pruef_last', 'value': -1}, 403),
            ('bool ist keine Zahl', '/api/services/number/set_value', {'entity_id': 'number.pruef_last', 'value': True}, 403),
            ('Wert als Text', '/api/services/number/set_value', {'entity_id': 'number.pruef_last', 'value': '800'}, 403),
            ('option leer', '/api/services/select/select_option', {'entity_id': 'select.pruef_modus', 'option': ''}, 403),
            ('option nicht ASCII', '/api/services/select/select_option', {'entity_id': 'select.pruef_modus', 'option': 'a\u00e4'}, 403),
            ('Entity an falschem Dienst (select per set_value)', '/api/services/number/set_value', {'entity_id': 'select.pruef_modus', 'value': 1}, 403),
            ('anderer Dienst (switch/turn_on)', '/api/services/switch/turn_on', {'entity_id': 'select.pruef_modus'}, 403),
            ('select_option an der Zahl', '/api/services/select/select_option', {'entity_id': 'number.pruef_last', 'option': 'x'}, 403),
            ('Ladegrenze ohne Rolle gesperrt', '/api/services/number/set_value', {'entity_id': 'number.pruef_ladegrenze', 'value': 90}, 403),
            ('POST /api/states/x', '/api/states/select.pruef_modus', {'state': 'x'}, 403),
            ('Query', '/api/services/number/set_value?x=1', {'entity_id': 'number.pruef_last', 'value': 1}, 403),
            ('Prozent-Kodierung', '/api/services/number/set%5Fvalue', {'entity_id': 'number.pruef_last', 'value': 1}, 403),
            ('Doppel-Schraegstrich', '/api/services//number/set_value', {'entity_id': 'number.pruef_last', 'value': 1}, 403),
            ('Punkt-Punkt', '/api/services/../services/number/set_value', {'entity_id': 'number.pruef_last', 'value': 1}, 403),
            ('absolute URL', 'http://evil/api/services/number/set_value', {'entity_id': 'number.pruef_last', 'value': 1}, 403),
            ('Rueckstrich', '/api/services/number\\set_value', {'entity_id': 'number.pruef_last', 'value': 1}, 403),
        ]
        for name, pfad, d, soll in faelle:
            a, n = neu_bei_ha(lambda: post(pfad, d))
            ck('%s -> %d, nie bei HA' % (name, soll), _status(a) == soll and n == 0, a[:160])
        for name, roh_b, soll in (('kein JSON', b'{entity_id', 400), ('NaN', b'{"entity_id": "number.pruef_last", "value": NaN}', 400),
                                  ('kein Objekt', b'["number.pruef_last"]', 403)):
            a, n = neu_bei_ha(lambda: post('/api/services/number/set_value', roh_b=roh_b))
            ck('%s -> %d, nie bei HA' % (name, soll), _status(a) == soll and n == 0, a[:160])
        gross = json.dumps({'entity_id': 'number.pruef_last', 'value': 1, 'x': 'y' * 5000}).encode()
        a, n = neu_bei_ha(lambda: post('/api/services/number/set_value', roh_b=gross))
        ck('Koerper zu gross -> 413, nie bei HA', _status(a) == 413 and n == 0, a[:160])
        a, n = neu_bei_ha(lambda: _roh(P, b'GET /api/states HTTP/1.1\r\nHost: x\r\n\r\n'))
        ck('GET /api/states -> 403, nie bei HA', _status(a) == 403 and n == 0, a[:160])
        for m in ('PUT', 'DELETE'):
            a, n = neu_bei_ha(lambda: _roh(P, ('%s /api/services/number/set_value HTTP/1.1\r\nHost: x\r\nContent-Length: 0\r\n\r\n' % m).encode()))
            ck('%s -> 403, nie bei HA' % m, _status(a) == 403 and n == 0, a[:160])
        a, n = neu_bei_ha(lambda: _roh(P, b'POST /api/services/number/set_v\xc3\xa4lue HTTP/1.1\r\nHost: x\r\nContent-Length: 2\r\n\r\n{}'))
        ck('Nicht-ASCII im Pfad -> nie bei HA', _status(a) in (400, 403) and n == 0, a[:160])
        a, n = neu_bei_ha(lambda: post('/api/services/number/set_value', {'entity_id': 'number.pruef_last', 'value': 1}, kopf='Transfer-Encoding: chunked\r\n'))
        ck('Transfer-Encoding -> 403, nie bei HA', _status(a) == 403 and n == 0, a[:160])
        ok_d = {'entity_id': 'number.pruef_last', 'value': 100}
        for name, vor in (('scharf-Datei fehlt', lambda: os.remove(sf)), ('scharf false', lambda: scharf(scharf=False)),
                          ('scharf als Text "true"', lambda: scharf(scharf='true')), ('abgelaufen', lambda: scharf(bis=time.time() - 1)),
                          ('bis zu weit voraus', lambda: scharf(bis=time.time() + BIS_MAX_S + 60)), ('bis fehlt', lambda: scharf(bis=None)),
                          ('kaputt', lambda: open(sf, 'w').write('{"fassung": 1, "stellw')),
                          ('falsche Fassung', lambda: json.dump({'fassung': 2, 'stellwege': {'d2': {'scharf': True, 'bis': time.time() + 60}}}, open(sf, 'w'))),
                          ('anderer Stellweg scharf', lambda: json.dump({'fassung': 1, 'stellwege': {'hausakku': {'scharf': True, 'bis': time.time() + 60}}}, open(sf, 'w')))):
            vor()
            a, n = neu_bei_ha(lambda: post('/api/services/number/set_value', ok_d))
            ck('%s -> 403, nie bei HA' % name, _status(a) == 403 and n == 0, a[:160])
        os.remove(sf)
        os.symlink(os.path.join(td, 'woanders.json'), sf)
        json.dump({'fassung': 1, 'stellwege': {'d2': {'scharf': True, 'bis': time.time() + 60}}}, open(os.path.join(td, 'woanders.json'), 'w'))
        a, n = neu_bei_ha(lambda: post('/api/services/number/set_value', ok_d))
        ck('scharf-Datei als Verweis -> 403, nie bei HA', _status(a) == 403 and n == 0, a[:160])
        os.remove(sf)
        scharf()
        a, n = neu_bei_ha(lambda: post('/api/services/number/set_value', ok_d))
        ck('wieder scharf: frisch gelesen je Anfrage, durch', _status(a) == 200 and n == 1, a[:160])
        ha_art[0] = '500'
        a, n = neu_bei_ha(lambda: post('/api/services/number/set_value', ok_d))
        ck('HA antwortet 500 -> 500 durchgereicht', _status(a) == 500 and n == 1 and b'kaputt' in a and tor.letzter_fehler and tor.letzter_fehler.get('ha_status') == 500, a[:160])
        ha_art[0] = 'ok'
        f0 = tor.zaehler['fehler']
        tor.ziel = 'http://%s:%d' % (HOST, _freier_port())
        a = post('/api/services/number/set_value', ok_d)
        ck('HA weg -> 502, fehler gezaehlt', _status(a) == 502 and tor.zaehler['fehler'] == f0 + 1, a[:160])
        tor.ziel = 'http://%s:%d' % (HOST, ha.server_address[1])
        json.dump({'version': 1, 'zuordnung': {'d2.modus': 'select.pruef_modus', 'd2.last_w': 'number.pruef_last', 'd2.ladegrenze': 'number.pruef_lg'}},
                  open(os.path.join(an, 'anlage.json'), 'w'))
        st = os.stat(os.path.join(an, 'anlage.json'))
        os.utime(os.path.join(an, 'anlage.json'), ns=(st.st_atime_ns, st.st_mtime_ns + 5 * 10 ** 9))
        a, n = neu_bei_ha(lambda: post('/api/services/number/set_value', {'entity_id': 'number.pruef_lg', 'value': 90}))
        ck('geaenderte Zuordnung wird neu gelesen: Ladegrenze jetzt erlaubt', _status(a) == 200 and n == 1, a[:160])
        json.dump({'version': 1, 'zuordnung': {'d2.modus': 'number.falsch', 'd2.last_w': 'number.pruef_last'}}, open(os.path.join(an, 'anlage.json'), 'w'))
        os.utime(os.path.join(an, 'anlage.json'), ns=(st.st_atime_ns, st.st_mtime_ns + 9 * 10 ** 9))
        a, n = neu_bei_ha(lambda: post('/api/services/select/select_option', {'entity_id': 'number.falsch', 'option': 'x'}))
        gl = {g['rolle']: g for g in tor.glieder['d2']}
        ck('Entity passt nicht zur Domain: nur dieses Glied gesperrt, Grund da', _status(a) == 403 and n == 0 and gl['d2.modus']['entity_id'] is None and
           'Domain' in (gl['d2.modus']['grund'] or '') and gl['d2.last_w']['entity_id'] == 'number.pruef_last' and gl['d2.ladegrenze']['entity_id'] is None and
           'nicht aufloesbar' in (gl['d2.ladegrenze']['grund'] or ''), gl)
        a, n = neu_bei_ha(lambda: post('/api/services/number/set_value', ok_d))
        ck('die anderen Glieder bleiben erlaubt', _status(a) == 200 and n == 1)
        a = _roh(P, b'GET /schreibtor/zustand HTTP/1.1\r\nHost: x\r\n\r\n')
        zs = json.loads(a.split(b'\r\n\r\n', 1)[1])
        ck('Auskunft GET /schreibtor/zustand: Version, Zaehler, Glieder, scharf', _status(a) == 200 and zs['version'] == VERSION and zs['zaehler']['durch'] >= 5 and
           zs['zaehler']['gesperrt'] >= 30 and zs['scharf']['d2']['scharf'] is True and 'd2' in zs['glieder'], zs.get('zaehler'))
        kl = open(os.path.join(kd, 'schreibtor.jsonl')).read().splitlines()
        n_anfr = sum(tor.zaehler.values())
        ck('Kanal: je Anfrage eine Zeile mit Zeitstempel (Offset)', len(kl) == n_anfr and all(re.match(r'^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d\d:\d\d$', json.loads(x)['zeit']) for x in kl),
           (len(kl), n_anfr))
        ck('Kanal: Entscheidungen durch, gesperrt, fehler kommen vor', {json.loads(x)['entscheidung'] for x in kl} == {'durch', 'gesperrt', 'fehler'})
        zd = open(os.path.join(kd, 'schreibtor_zustand.json')).read()
        ck('Zustandsdatei nach jeder Anfrage aktuell', json.loads(zd)['zaehler'] == tor.zaehler, (json.loads(zd)['zaehler'], tor.zaehler))
        alles = zd + '\n'.join(kl) + a.decode('ascii', 'replace')
        ck('Zugang nie in Kanal, Zustand, Auskunft', zug not in alles)
        ck('Zugang nie in einer Antwort an das Skript (Fehlerfall 500)', zug.encode() not in post('/api/services/number/set_value', {'entity_id': 'number.x', 'value': 1}))
        tor.kanal_dir_alt = kd
        groesse = KANAL_MAX + 10
        with open(os.path.join(kd, 'schreibtor.jsonl'), 'a') as f:
            f.write('x' * groesse + '\n')
        post('/api/services/number/set_value', ok_d)
        ck('Kanal rotiert ueber der Grenze nach .1', os.path.exists(os.path.join(kd, 'schreibtor.jsonl.1')) and os.path.getsize(os.path.join(kd, 'schreibtor.jsonl')) < 2000)
        ck('regel: nur POST /api/services/<d>/<s> und GET Auskunft', regel('POST', '/api/services/a/b')[0] == 'dienst' and regel('GET', '/api/services/a/b')[0] == 'gesperrt'
           and regel('GET', '/schreibtor/zustand')[0] == 'auskunft' and regel('POST', '/schreibtor/zustand')[0] == 'gesperrt')
        ck('regel: Pfad-Tricks schon an der Zeichenpruefung gesperrt (doppelte Wand vor dem Muster)', all(
            regel('POST', x)[3] == 'Pfad mit unerlaubten Zeichen' for x in ('/api/services/a/../b', '/api/services/a/b?x=1', '/api/services/a%2Fb/c',
                                                                         '/api/services/a/b#x', '/api/services/a\\b/c', '/api/services/a//b')))
        ck('ziel: Zugang in der URL abgewiesen', _wirft(lambda: ziel_pruefen('http://a:b@h:1')) and _wirft(lambda: ziel_pruefen('ftp://h')) and ziel_pruefen('http://supervisor/core/') == 'http://supervisor/core')
        if tor is not None:
            tor.server.shutdown()
            tor.server.server_close()
            tor = None
        selbsttest_betriebsart(ck)   # BETRIEBSART_V1 (V8)
        selbsttest_gen24(ck, td, 'http://%s:%d' % (HOST, ha.server_address[1]), zug, ha_log)   # SCHREIBTOR_V2
        selbsttest_meldeweg(ck, td)   # MELDEWEG_V1 (V14)
        selbsttest_zustand(ck, td, 'http://%s:%d' % (HOST, ha.server_address[1]), zug, ha_log, ha_art)   # ZUSTAND_V1
        selbsttest_wnamen(ck, td, 'http://%s:%d' % (HOST, ha.server_address[1]), zug, ha_log)   # WNAMEN_V1 (V4)
        selbsttest_geraete(ck, td, 'http://%s:%d' % (HOST, ha.server_address[1]), zug, ha_log)   # GERAETE_GLIEDER_V1 (V5)
        selbsttest_profil(ck, td, 'http://%s:%d' % (HOST, ha.server_address[1]), zug, ha_log)   # PROFIL_TOR_V1 (V6)
        selbsttest_rueckzug_an(ck, td, 'http://%s:%d' % (HOST, ha.server_address[1]), zug, ha_log)   # RUECKZUG_AN_V1 (V7)
        selbsttest_akku(ck, td, 'http://%s:%d' % (HOST, ha.server_address[1]), zug, ha_log)   # AKKU_TOR_V1 (V9)
        selbsttest_wp(ck, td, 'http://%s:%d' % (HOST, ha.server_address[1]), zug, ha_log)   # GRIFF_SOLL_TOR_V1 (V10)
        selbsttest_journal(ck, td, 'http://%s:%d' % (HOST, ha.server_address[1]), zug, ha_log, ha_art)   # STELLJOURNAL_V1 (V11)
    except Exception as x:
        import traceback
        traceback.print_exc()
        ck('Selbsttest ohne Ausnahme', False, '%s: %s' % (type(x).__name__, x))
    finally:
        if tor is not None:
            tor.server.shutdown()
            tor.server.server_close()
        ha.shutdown()
        ha.server_close()
        shutil.rmtree(td, ignore_errors=True)
    print('SELBSTTEST %s: %d ok / %d FEHL' % (VERSION, ok[0], fehl[0]))
    return 0 if fehl[0] == 0 else 1


def selbsttest_gen24(ck, td, ha_url, zug, ha_log):
    """SCHREIBTOR_V2: Ziel /gen24 gegen die Gen24-Attrappe des Pruefstands (basis/pruefstand.py gen24_fremd: Digest mit HA1 MD5 und Antwort
    SHA256 bzw. MD5, nonce, qop auth, writeSuccess -- wie die Werkzeuge sie seit Juli am echten Gen24 sprechen), Gruppe auf der HA-Seite,
    basis.gen24 GEN24_TOR_V1 als Kunde."""
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from basis import pruefstand as PS
    from basis import gen24 as G
    an = os.path.join(td, 'anlage_g')
    os.makedirs(an)
    eids = {'regler.gen24_soc_max': 'input_number.p_soc_max', 'regler.gen24_soc_max_ziel': 'input_number.p_soc_max_ziel', 'aus.deckel_zeuge': 'input_text.p_zeuge'}
    kat = {'version': 1, 'eintraege': dict((r, {'gruppe': 'eigen', 'eid': e, 'text': r}) for r, e in eids.items())}   # wie der Katalog: eigene Regler/Ausgaben mit eid; regler.byd_soh fehlt (kommt mit V33)
    json.dump(kat, open(os.path.join(an, 'katalog.json'), 'w'))
    json.dump({'version': 1, 'zuordnung': {}}, open(os.path.join(an, 'anlage.json'), 'w'))
    sf = os.path.join(td, 'scharf_g.json')

    def scharf(*sws):
        json.dump({'fassung': 1, 'stellwege': dict((x, {'scharf': True, 'bis': time.time() + 600, 'grund': 'Test'}) for x in sws)}, open(sf, 'w'))
    scharf()
    w0 = PS.gen24_welt(readable={'Body': {'Data': {'BYD_Storage_1': {'channels': {'X': 1}}}}})
    att = PS.HAAttrappe({'fremd': {'/wr': PS.gen24_fremd(w0, praefix='/wr')}}).start()
    tore = []
    try:
        W = att.welt['fremd']['/wr'].w
        wr = '127.0.0.1:%d/wr' % att.port
        t0 = Tor(ha_url, zug, an, sf, os.path.join(td, 'kanal_g0'), 0)
        t1 = Tor(ha_url, zug, an, sf, os.path.join(td, 'kanal_g1'), 0, gen24_host=wr, gen24_pw=PS.GEN24_PW)
        t2 = Tor(ha_url, zug, an, sf, os.path.join(td, 'kanal_g2'), 0, gen24_host=wr, gen24_pw='falsch-' + PS.GEN24_PW)
        t3 = Tor(ha_url, zug, an, sf, os.path.join(td, 'kanal_g3'), 0, gen24_host='127.0.0.1:%d' % _freier_port(), gen24_pw=PS.GEN24_PW)
        tore = [t0, t1, t2, t3]
        for t in tore:
            threading.Thread(target=t.server.serve_forever, daemon=True).start()

        def roh(t, m, pfad, d=None, kopf='', roh_b=None):
            b = roh_b if roh_b is not None else (b'' if d is None else json.dumps(d).encode())
            cl = 'Content-Length: %d\r\n' % len(b) if (b or m == 'POST') else ''
            return _roh(t.port, ('%s %s HTTP/1.1\r\nHost: x\r\n%s%s\r\n' % (m, pfad, cl, kopf)).encode() + b)

        def koerper(a):
            try:
                return json.loads(a.split(b'\r\n\r\n', 1)[1].decode())
            except Exception:
                return None

        def am_wr(f):
            n0 = len(W['log'])
            a = f()
            return a, W['log'][n0:]
        a, lg = am_wr(lambda: roh(t0, 'GET', '/gen24/api/config/batteries'))
        ck('gen24: ohne --gen24-host -> 403 nicht eingerichtet, nie am Gen24', _status(a) == 403 and not lg and b'nicht eingerichtet' in a, a[:160])
        ck('gen24: Pruef-Gen24 verlangt Digest (ohne Kopf 401)', PS.gen24_fremd(PS.gen24_welt(), praefix='/wr')('GET', '/wr/api/config/batteries', '', b'', {})[0] == 401)
        a, lg = am_wr(lambda: roh(t1, 'GET', '/gen24/api/commands/Login'))
        ck('gen24: Login -- das Tor meldet sich selbst per Digest an (erst 401, dann mit Kopf 200)', _status(a) == 200 and [x['status'] for x in lg] == [401, 200]
           and [x['auth'] for x in lg] == [False, True], (a[:120], lg))
        a, lg = am_wr(lambda: roh(t1, 'GET', '/gen24/api/config/batteries', kopf='Authorization: Digest username="x", response="y"\r\n'))
        ck('gen24: batteries lesend, Antwort des Gen24 zurueck; der Kopf des Skripts geht nie weiter', _status(a) == 200 and koerper(a) == W['bat']
           and lg and lg[0]['auth'] is False, (a[:160], lg[:1]))
        a, lg = am_wr(lambda: roh(t1, 'GET', '/gen24/api/config/timeofuse'))
        ck('gen24: timeofuse lesend', _status(a) == 200 and koerper(a) == {'timeofuse': []}, a[:160])
        a, lg = am_wr(lambda: roh(t1, 'GET', '/gen24/components/readable'))
        ck('gen24: components/readable lesend', _status(a) == 200 and koerper(a) == W['readable'], a[:160])
        a, lg = am_wr(lambda: roh(t1, 'GET', '/gen24/api/commands/Logout'))
        ck('gen24: Logout lesend', _status(a) == 200, a[:160])
        a, lg = am_wr(lambda: roh(t2, 'GET', '/gen24/api/config/batteries'))
        ck('gen24: falsches Passwort -> 401 des Gen24 zurueck, aber ohne Herausforderung', _status(a) == 401 and b'WWW-Authenticate' not in a
           and b'nonce' not in a, a[:200])
        for name, m, pfad, soll in (('anderer Pfad', 'GET', '/gen24/api/config/powerunit', 403), ('POST Login', 'POST', '/gen24/api/commands/Login', 403),
                                    ('DELETE timeofuse', 'DELETE', '/gen24/api/config/timeofuse', 403), ('nur /gen24', 'GET', '/gen24', 403),
                                    ('Query', 'GET', '/gen24/api/config/batteries?x=1', 403), ('Doppel-Schraegstrich', 'GET', '/gen24//api/config/batteries', 403),
                                    ('Punkt-Punkt', 'GET', '/gen24/api/../api/config/batteries', 403), ('HEAD', 'HEAD', '/gen24/api/config/batteries', 403),
                                    ('POST readable', 'POST', '/gen24/components/readable', 403), ('Prefix-Trick', 'GET', '/gen24x/api/config/batteries', 403)):
            a, lg = am_wr(lambda: roh(t1, m, pfad, roh_b=b'' if m != 'POST' else b'{}'))
            ck('gen24: %s -> %d, nie am Gen24' % (name, soll), _status(a) == soll and not lg, (a[:120], lg))
        ck('gen24: regel -- nur die fuenf Lese- und zwei Schreibpfade (erste Wand)', [regel(m_, p_)[0] for m_, p_ in (
            ('GET', '/gen24/api/config/batteries'), ('GET', '/gen24/components/readable'), ('POST', '/gen24/api/config/timeofuse'),
            ('POST', '/gen24/api/commands/Login'), ('POST', '/gen24/api/commands/Logout'), ('GET', '/gen24/api/config/powerunit'),
            ('PUT', '/gen24/api/config/batteries'), ('GET', '/gen24/api/config'))] == ['gen24_lesen', 'gen24_lesen', 'gen24_schreiben'] + ['gesperrt'] * 5)
        a, lg = am_wr(lambda: roh(t1, 'GET', '/gen24/api/config/batteries', roh_b=b'{"x":1}'))
        ck('gen24: GET mit Koerper -> 403, nie am Gen24', _status(a) == 403 and not lg, a[:120])
        bat0 = dict(W['bat'])
        ok_d = {'BAT_M0_SOC_MODE': 'manual', 'BAT_M0_SOC_MAX': 80}
        a, lg = am_wr(lambda: roh(t1, 'POST', '/gen24/api/config/batteries', ok_d))
        ck('gen24: POST batteries ohne scharfes Ladeziel -> 403, nie am Gen24', _status(a) == 403 and not lg and W['bat'] == bat0 and b'nicht' in a, a[:160])
        scharf('hausakku')
        a, lg = am_wr(lambda: roh(t1, 'POST', '/gen24/api/config/batteries', ok_d))
        ck('gen24: POST batteries nur mit scharfem Hausakku -> 403 (die Felder gehoeren dem Ladeziel)', _status(a) == 403 and not lg, a[:160])
        scharf('ladeziel')
        a, lg = am_wr(lambda: roh(t1, 'POST', '/gen24/api/config/batteries', ok_d))
        ck('gen24: POST batteries mit scharfem Ladeziel -> durch, writeSuccess, Gen24 gestellt', _status(a) == 200 and koerper(a) == {'writeSuccess': ['BAT_M0_SOC_MODE', 'BAT_M0_SOC_MAX']}
           and W['bat']['BAT_M0_SOC_MAX'] == 80 and any(x['m'] == 'POST' and json.loads(x['koerper']) == ok_d and x['status'] == 200 for x in lg), (a[:200], lg))
        a, lg = am_wr(lambda: roh(t1, 'POST', '/gen24/api/config/batteries', {'HYB_BACKUP_RESERVED': 30, 'HYB_BACKUP_CRITICALSOC': 5}))
        ck('gen24: Reserve und Warnschwelle (gen24_backup_set) mit Ladeziel -> durch', _status(a) == 200 and W['bat']['HYB_BACKUP_RESERVED'] == 30, a[:160])
        falsch = [('Feld ausserhalb der Liste', {'BAT_M0_SOC_MAX': 80, 'HYB_EM_MODEX': 1}), ('unbekanntes Feld allein', {'BAT_M1_SOC_MAX': 80}),
                  ('leer', {}), ('MODE auto', {'BAT_M0_SOC_MODE': 'auto'}), ('MAX 101', {'BAT_M0_SOC_MAX': 101}), ('MAX 19', {'BAT_M0_SOC_MAX': 19}),
                  ('MIN 61', {'BAT_M0_SOC_MIN': 61}), ('MIN -1', {'BAT_M0_SOC_MIN': -1}), ('MAX 80.5', {'BAT_M0_SOC_MAX': 80.5}),
                  ('MAX true', {'BAT_M0_SOC_MAX': True}), ('MAX als Text', {'BAT_M0_SOC_MAX': '80'}), ('Reserve 4', {'HYB_BACKUP_RESERVED': 4}),
                  ('Reserve 96', {'HYB_BACKUP_RESERVED': 96}), ('Warnung 96', {'HYB_BACKUP_CRITICALSOC': 96}), ('Warnung 4', {'HYB_BACKUP_CRITICALSOC': 4}),
                  ('MIN 60 und MAX 20 (min nicht unter max)', {'BAT_M0_SOC_MIN': 60, 'BAT_M0_SOC_MAX': 20}), ('MIN = MAX', {'BAT_M0_SOC_MIN': 50, 'BAT_M0_SOC_MAX': 50}),
                  ('Riesenzahl', {'BAT_M0_SOC_MAX': 10 ** 400}),
                  ('EM-Feld nur mit Ladeziel scharf', {'HYB_EM_MODE': 0}), ('gemischt Ladeziel + Hausakku-Feld', {'BAT_M0_SOC_MAX': 80, 'HYB_EVU_CHARGEFROMGRID': True}),
                  ('zu viele Felder', dict(('BAT_M0_SOC_MAX', 80) for _ in range(1)), )]
        falsch = falsch[:-1]
        for name, d in falsch:
            a, lg = am_wr(lambda: roh(t1, 'POST', '/gen24/api/config/batteries', d))
            ck('gen24: batteries %s -> 403, nie am Gen24' % name, _status(a) == 403 and not lg, (a[:160], lg))
        for name, b in (('kein JSON', b'{BAT'), ('NaN', b'{"BAT_M0_SOC_MAX": NaN}'), ('Liste', b'[1]')):
            a, lg = am_wr(lambda: roh(t1, 'POST', '/gen24/api/config/batteries', roh_b=b))
            ck('gen24: batteries %s -> 400/403, nie am Gen24' % name, _status(a) in (400, 403) and not lg, a[:120])
        scharf('ladeziel', 'hausakku')
        em = {'HYB_EM_MODE': 0, 'HYB_EM_POWER': -20000, 'HYB_EVU_CHARGEFROMGRID': True}
        a, lg = am_wr(lambda: roh(t1, 'POST', '/gen24/api/config/batteries', em))
        ck('gen24: EM-Felder des Rueckwegs (byd_manager --restore) mit scharfem Hausakku -> durch', _status(a) == 200 and W['bat']['HYB_EM_POWER'] == -20000, a[:160])
        a, lg = am_wr(lambda: roh(t1, 'POST', '/gen24/api/config/batteries', {'HYB_EM_MODE': 3}))
        ck('gen24: HYB_EM_MODE 3 -> 403', _status(a) == 403 and not lg, a[:120])
        a, lg = am_wr(lambda: roh(t1, 'POST', '/gen24/api/config/batteries', {'BAT_M0_SOC_MIN': 10.0, 'BAT_M0_SOC_MAX': 80.0}))
        ck('gen24: ganzzahlige Gleitkommawerte gehen als int an den Gen24 (wie die Werkzeuge)', _status(a) == 200
           and [x['koerper'] for x in lg if x['m'] == 'POST' and x['auth']] == ['{"BAT_M0_SOC_MIN": 10, "BAT_M0_SOC_MAX": 80}'], (a[:120], lg))
        a, lg = am_wr(lambda: _roh(t1.port, 'POST /gen24/api/config/batteries HTTP/1.1\r\nHost: x\r\nContent-Length: \u00b2\r\n\r\n{}'.encode('latin-1')))
        ck('gen24: Content-Length mit Nicht-Ziffer -> 400, kein interner Fehler, nie am Gen24', _status(a) == 400 and not lg, a[:120])
        a, lg = am_wr(lambda: roh(t1, 'POST', '/gen24/api/config/batteries', {'HYB_EM_POWER': 20001}))
        ck('gen24: HYB_EM_POWER 20001 -> 403', _status(a) == 403 and not lg, a[:120])
        a, lg = am_wr(lambda: roh(t1, 'POST', '/gen24/api/config/batteries', {'HYB_EVU_CHARGEFROMGRID': 1}))
        ck('gen24: HYB_EVU_CHARGEFROMGRID 1 statt true -> 403', _status(a) == 403 and not lg, a[:120])
        heute = {'Mon': False, 'Tue': True, 'Wed': False, 'Thu': False, 'Fri': False, 'Sat': False, 'Sun': False}
        fe = {'Active': True, 'Power': 3200, 'ScheduleType': 'CHARGE_MIN', 'TimeTable': {'Start': '18:00', 'End': '18:15'}, 'Weekdays': heute}
        scharf('ladeziel')
        a, lg = am_wr(lambda: roh(t1, 'POST', '/gen24/api/config/timeofuse', {'timeofuse': [fe]}))
        ck('gen24: timeofuse ohne scharfen Hausakku -> 403, nie am Gen24', _status(a) == 403 and not lg and W['tou'] == [], a[:160])
        scharf('hausakku')
        a, lg = am_wr(lambda: roh(t1, 'POST', '/gen24/api/config/timeofuse', {'timeofuse': [fe, dict(fe, ScheduleType='DISCHARGE_MAX', Power=0)]}))
        ck('gen24: timeofuse (Format byd_manager) mit scharfem Hausakku -> durch, Gen24 traegt die Liste', _status(a) == 200 and koerper(a) == {'writeSuccess': ['timeofuse']}
           and W['tou'] == [fe, dict(fe, ScheduleType='DISCHARGE_MAX', Power=0)], a[:160])
        a, lg = am_wr(lambda: roh(t1, 'POST', '/gen24/api/config/timeofuse', {'timeofuse': []}))
        ck('gen24: leere timeofuse-Liste (Fenster weg) -> durch', _status(a) == 200 and W['tou'] == [], a[:160])
        tou_falsch = [('Power 20001', [dict(fe, Power=20001)]), ('Power -1', [dict(fe, Power=-1)]), ('Power 1.5', [dict(fe, Power=1.5)]),
                      ('Power true', [dict(fe, Power=True)]), ('ScheduleType fremd', [dict(fe, ScheduleType='CHARGE_ALL')]),
                      ('DISCHARGE_MIN (Zwangsentladung)', [dict(fe, ScheduleType='DISCHARGE_MIN')]), ('Start mit Zeilenende', [dict(fe, TimeTable={'Start': '12:00\n', 'End': '23:59'})]),
                      ('Start 24:00', [dict(fe, TimeTable={'Start': '24:00', 'End': '23:59'})]), ('Start 7:00', [dict(fe, TimeTable={'Start': '7:00', 'End': '23:59'})]),
                      ('TimeTable mit Zusatz', [dict(fe, TimeTable={'Start': '07:00', 'End': '23:59', 'X': 1})]),
                      ('Weekdays ohne Sun', [dict(fe, Weekdays=dict((k, v) for k, v in heute.items() if k != 'Sun'))]),
                      ('Weekdays 1 statt true', [dict(fe, Weekdays=dict(heute, Mon=1))]), ('Active als Text', [dict(fe, Active='true')]),
                      ('Zusatzschluessel', [dict(fe, _meta=1)]), ('Eintrag ohne Power', [dict((k, v) for k, v in fe.items() if k != 'Power')]),
                      ('zu viele Eintraege', [fe] * (TOU_MAX + 1)), ('kein Eintrag-Objekt', [1])]
        for name, li in tou_falsch:
            a, lg = am_wr(lambda: roh(t1, 'POST', '/gen24/api/config/timeofuse', {'timeofuse': li}))
            ck('gen24: timeofuse %s -> 403, nie am Gen24' % name, _status(a) == 403 and not lg, (a[:160], lg))
        for name, d in (('Liste nicht unter timeofuse', {'tou': [fe]}), ('Zusatz oben', {'timeofuse': [fe], 'x': 1}), ('keine Liste', {'timeofuse': fe})):
            a, lg = am_wr(lambda: roh(t1, 'POST', '/gen24/api/config/timeofuse', d))
            ck('gen24: timeofuse %s -> 403, nie am Gen24' % name, _status(a) == 403 and not lg, a[:120])
        f0 = t3.zaehler['fehler']
        a = roh(t3, 'GET', '/gen24/api/config/batteries')
        ck('gen24: Gen24 nicht erreichbar -> 502, fehler gezaehlt', _status(a) == 502 and t3.zaehler['fehler'] == f0 + 1, a[:120])
        W['readable'] = {'leck': PS.GEN24_PW}
        a = roh(t1, 'GET', '/gen24/components/readable')
        ck('gen24: Antwort mit dem Passwort -> 502, nie zum Skript', _status(a) == 502 and PS.GEN24_PW.encode() not in a, a[:120])
        # HA-Seite: Gruppe und Ladeziel
        n0 = len(ha_log)
        scharf('hausakku')
        def post_ha(eid, feld, v, dienst_='input_number/set_value'):
            return roh(t1, 'POST', '/api/services/' + dienst_, {'entity_id': eid, feld: v})
        a1 = post_ha('input_number.p_soc_max', 'value', 80)
        a2 = post_ha('input_number.p_soc_max_ziel', 'value', 80)
        ck('HA-Gruppe gen24: Spiegel mit scharfem Hausakku erlaubt, Slider des Ladeziels nicht', _status(a1) == 200 and _status(a2) == 403 and len(ha_log) == n0 + 1, (a1[:100], a2[:100]))
        scharf('ladeziel')
        a3 = post_ha('input_number.p_soc_max', 'value', 80)
        a4 = post_ha('input_number.p_soc_max_ziel', 'value', 80)
        a5 = post_ha('input_text.p_zeuge', 'value', 'rc0 3x', 'input_text/set_value')
        a6 = post_ha('input_text.p_zeuge', 'value', 'a\nb', 'input_text/set_value')
        a7 = post_ha('input_text.p_zeuge', 'text', 'x', 'input_text/set_value')
        ck('HA: mit scharfem Ladeziel Spiegel, Slider und Zeuge (Text) erlaubt; Steuerzeichen oder falsches Feld nicht', [_status(x) for x in (a3, a4, a5, a6, a7)] == [200, 200, 200, 403, 403]
           and json.loads(ha_log[-1]['koerper']) == {'entity_id': 'input_text.p_zeuge', 'value': 'rc0 3x'} and post_ha('input_number.p_soc_max', 'value', 'x')[9:12] == b'403', [_status(x) for x in (a3, a4, a5, a6, a7)])
        scharf()
        a8 = post_ha('input_number.p_soc_max', 'value', 80)
        ck('HA-Gruppe: ohne scharfen Stellweg -> 403', _status(a8) == 403, a8[:120])
        scharf('d2')
        a9 = post_ha('input_number.p_soc_max', 'value', 80)
        ck('HA-Gruppe gen24: nur d2 scharf -> 403 (d2 gehoert nicht zur Gruppe)', _status(a9) == 403, a9[:120])
        scharf()
        gl = dict((g['rolle'], g) for g in t1.glieder['gen24'])
        ck('HA-Gruppe: Rolle ohne Zuordnung am Standort sperrt nur ihr Glied (regler.byd_soh)', gl['regler.byd_soh']['entity_id'] is None and 'nicht aufloesbar' in (gl['regler.byd_soh']['grund'] or ''))
        zs = koerper(roh(t1, 'GET', '/schreibtor/zustand'))
        ck('Auskunft: gen24 eingerichtet, scharf je d2/hausakku/ladeziel', zs['gen24'] == {'eingerichtet': True, 'host': wr} and sorted(zs['scharf']) == ['d2', 'hausakku', 'ladeziel']
           and koerper(roh(t0, 'GET', '/schreibtor/zustand'))['gen24']['eingerichtet'] is False, zs.get('gen24'))
        alles = ''
        for t in tore:
            for n_ in ('schreibtor.jsonl', 'schreibtor_zustand.json'):
                try:
                    alles += open(os.path.join(t.kanal_dir, n_)).read()
                except OSError:
                    pass
        alles += json.dumps(zs) + repr(t1.g24)
        ck('gen24: Passwort nie in Kanal, Zustand, Auskunft, repr', PS.GEN24_PW not in alles and 'falsch-' not in alles)
        kl = [json.loads(x) for x in open(os.path.join(t1.kanal_dir, 'schreibtor.jsonl')).read().splitlines()]
        ck('gen24: Kanal nennt Pfad, Entscheidung und bei POST die Felder', any(x['pfad'] == '/gen24/api/config/batteries' and x['entscheidung'] == 'durch'
           and 'Felder BAT_M0_SOC_MAX,BAT_M0_SOC_MODE' in x['grund'] and x['ha_status'] == 200 for x in kl), kl[-3:])
        for name, k in (('ohne Passwort', {'gen24_host': wr}), ('Host mit http://', {'gen24_host': 'http://' + wr, 'gen24_pw': 'p'}),
                        ('das Tor selbst als Gen24', {'gen24_host': '127.0.0.1:8773/gen24', 'gen24_pw': 'p'})):
            ck('gen24: Einrichtung %s -> abgewiesen' % name, _wirft(lambda: Tor(ha_url, zug, an, sf, os.path.join(td, 'kanal_gx'), 0, **k)))
        # Kunde: basis.gen24 GEN24_TOR_V1 ueber das Tor
        scharf('ladeziel')
        env = {'GEN24_TOR': 'http://127.0.0.1:%d' % t1.port, 'GEN24_HOST': '192.0.2.9', 'GEN24_PASSWORD': 'nie-gesendet'}
        kunde = G.aus_umgebung(env)
        kunde.s = StdSitzung()
        ck('GEN24_TOR: Host = Tor, vor GEN24_HOST; die Marke statt des Passworts; als Tor erkannt', kunde.host == '127.0.0.1:%d/gen24' % t1.port
           and kunde._pw == G.TOR_MARKE and kunde.tor is True, (kunde.host, kunde.tor))
        r_ = kunde.anfrage('GET', '/api/config/batteries')
        r2_ = kunde.anfrage('POST', '/api/config/batteries', {'BAT_M0_SOC_MODE': 'manual', 'BAT_M0_SOC_MAX': 90})
        ck('GEN24_TOR: der Kunde liest und stellt ueber das Tor ohne eigene Anmeldung', r_.status_code == 200 and r_.json()['BAT_M0_SOC_MAX'] == 80
           and r2_.status_code == 200 and W['bat']['BAT_M0_SOC_MAX'] == 90, (r_.status_code, r2_.status_code))
        ck('GEN24_TOR: aus_umgebung ohne Passwort ok; ungueltige Adresse laut', G.aus_umgebung({'GEN24_TOR': 'http://127.0.0.1:9'})._pw == G.TOR_MARKE
           and all(_wirft_k(lambda v=v: G.tor_host({'GEN24_TOR': v})) for v in ('http://192.0.2.1:8773', 'https://127.0.0.1:8773', 'http://127.0.0.1:0',
                                                                                   'http://127.0.0.1:8773/', 'http://127.0.0.1')))
    finally:
        for t in tore:
            t.server.shutdown()
            t.server.server_close()
        att.stop()


def selbsttest_meldeweg(ck, td):
    """MELDEWEG_V1 (V14): Sensoren ohne MQTT-Broker -- nur ueber eigene, Verfall, Neustart; gegen eine eigene HA-Attrappe, die Zustaende haelt."""
    Z, art = {}, ['ok']

    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def aus(self, c, d):
            b = json.dumps(d).encode('ascii')
            self.send_response(c)
            self.send_header('Content-Length', str(len(b)))
            self.end_headers()
            self.wfile.write(b)

        def do_GET(self):
            e = self.path.rsplit('/', 1)[1]
            self.aus(500, {}) if art[0] == 'weg' else self.aus(200, Z[e]) if e in Z else self.aus(404, {'message': 'Entity not found.'})

        def do_POST(self):
            e, d = self.path.rsplit('/', 1)[1], json.loads(self.rfile.read(int(self.headers['Content-Length'])).decode('ascii'))
            if art[0] == 'weg':
                return self.aus(500, {})
            neu = e not in Z
            Z[e] = {'entity_id': e, 'state': str(d['state']), 'attributes': d['attributes']}
            self.aus(201 if neu else 200, Z[e])
    ha = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H)
    ha.daemon_threads = True
    threading.Thread(target=ha.serve_forever, daemon=True).start()
    an, kd = os.path.join(td, 'anlage_mw'), os.path.join(td, 'kanal_mw')
    os.makedirs(an)
    eig = {'aus.zeitreihe_plan_48h': 'sensor.m_zr', 'aus.waermeplan_48h': 'sensor.m_wf', 'haus.grundlast_kw': 'sensor.m_gl', 'aus.hausverbrauch_bus': 'sensor.m_bus',
           'aus.wp_aufnahme': 'sensor.m_wp', 'aus.verteiler': 'sensor.m_vt'}
    json.dump({'version': 1, 'eintraege': dict((k, {'gruppe': 'eigen', 'eid': v, 'text': k}) for k, v in eig.items())}, open(os.path.join(an, 'katalog.json'), 'w'))
    json.dump({'version': 1, 'zuordnung': {}}, open(os.path.join(an, 'anlage.json'), 'w'))
    sf, wf = os.path.join(td, 'scharf_mw.json'), os.path.join(td, 'schreiber_mw.json')
    json.dump({'fassung': 1, 'stellwege': {}}, open(sf, 'w'))

    def an_(*namen):
        json.dump({'fassung': 1, 'schreiber': dict((n, {'an': True, 'bis': time.time() + 600, 'grund': 'Test'}) for n in namen)}, open(wf, 'w'))

    def neu():
        t = Tor('http://127.0.0.1:%d' % ha.server_address[1], 'zug', an, sf, kd, 0, schreiber_datei=wf)
        threading.Thread(target=t.server.serve_forever, daemon=True).start()
        return t

    def post(t, eid, state, kopf='', at=None):
        b = json.dumps({'state': state, 'attributes': dict(at or {}, unit_of_measurement='W', stand='x')}).encode('ascii')
        a = _roh(t.port, ('POST /api/states/%s HTTP/1.1\r\nHost: x\r\nContent-Length: %d\r\n%s\r\n' % (eid, len(b), kopf)).encode('ascii') + b)
        with t.v_lock:   # der Eintrag der Frist folgt der Antwort
            return _status(a), a
    t = neu()
    try:
        an_('grundlast')
        st, _a = post(t, 'sensor.m_gl', '400', VERFALL_KOPF + ': 300\r\n')
        ck('meldeweg: neuer Sensor -> in HA, herkunft app, Frist gemerkt', st == 201 and Z['sensor.m_gl']['state'] == '400' and Z['sensor.m_gl']['attributes']['herkunft'] == 'app'
           and 290 < t.verfall['sensor.m_gl'] - time.time() <= 300 and json.load(open(os.path.join(kd, VERFALL_DATEI))) == t.verfall, (st, Z, t.verfall))
        ck('meldeweg: der eigene Zustand wird erneuert', post(t, 'sensor.m_gl', '410', VERFALL_KOPF + ': 300\r\n')[0] == 200 and Z['sensor.m_gl']['state'] == '410')
        ck('meldeweg: Schreiber zulieferer nicht an -> 403', post(t, 'sensor.m_zr', '3')[0] == 403 and 'sensor.m_zr' not in Z)
        for zst in ('733', 'unavailable'):
            Z['sensor.m_bus'] = {'entity_id': 'sensor.m_bus', 'state': zst, 'attributes': {'friendly_name': 'vom Broker'}}
            st, a = post(t, 'sensor.m_bus', '1')
            ck('meldeweg: der Sensor eines Brokers (%s) bleibt unberuehrt -> 403' % zst, st == 403 and b'gehoert nicht der App' in a and Z['sensor.m_bus']['state'] == zst, a[:200])
        art[0] = 'weg'
        ck('meldeweg: Zustand davor unlesbar -> 502, nichts geschrieben', post(t, 'sensor.m_wp', '1')[0] == 502 and 'sensor.m_wp' not in Z)
        art[0] = 'ok'
        for k in ('0', '-1', 'x', '3.5', '99999999'):
            ck('meldeweg: Frist %r -> 400' % k, post(t, 'sensor.m_wp', '1', '%s: %s\r\n' % (VERFALL_KOPF, k))[0] == 400 and 'sensor.m_wp' not in Z)
        ck('meldeweg: Frist doppelt -> 400', post(t, 'sensor.m_wp', '1', (VERFALL_KOPF + ': 3\r\n') * 2)[0] == 400)
        ck('meldeweg: ohne Frist kein Verfall', post(t, 'sensor.m_wp', '1')[0] == 201 and 'sensor.m_wp' not in t.verfall)
        j = time.time()
        t.verfall_pruefen(j + 200)
        ck('meldeweg: vor Ablauf bleibt der Wert', Z['sensor.m_gl']['state'] == '410')
        art[0] = 'weg'
        t.verfall_pruefen(j + 400)
        ck('meldeweg: HA weg beim Ablauf -> die Frist bleibt gemerkt', 'sensor.m_gl' in t.verfall and Z['sensor.m_gl']['state'] == '410')
        art[0] = 'ok'
        t2 = neu()
        try:
            t2.verfall_pruefen(j + 400)
            ck('meldeweg: nach dem Neustart des Tors laeuft die Frist weiter -> unavailable, Einheit bleibt, der Rest geht', Z['sensor.m_gl']['state'] == 'unavailable'
               and Z['sensor.m_gl']['attributes'] == {'unit_of_measurement': 'W', 'herkunft': 'app'} and t2.verfall == {}, (Z['sensor.m_gl'], t2.verfall))
            ck('meldeweg: danach meldet der Sensor wieder', post(t2, 'sensor.m_gl', '420', VERFALL_KOPF + ': 300\r\n')[0] == 200 and Z['sensor.m_gl']['state'] == '420')
            Z['sensor.m_gl'] = {'entity_id': 'sensor.m_gl', 'state': '5', 'attributes': {}}
            t2.verfall_pruefen(j + 900)
            ck('meldeweg: gehoert der Sensor beim Ablauf nicht mehr der App, bleibt er', Z['sensor.m_gl']['state'] == '5' and t2.verfall == {})
            t2.verfall['sensor.m_wp'] = j
            del Z['sensor.m_wp']
            t2.verfall_pruefen(j + 1)
            ck('meldeweg: ein verschwundener Sensor (Neustart von HA) entsteht durch den Ablauf nicht neu', 'sensor.m_wp' not in Z and t2.verfall == {})
            t2.verfall['sensor.fremd'] = j
            Z['sensor.fremd'] = {'entity_id': 'sensor.fremd', 'state': '5', 'attributes': {'herkunft': 'app'}}
            t2.verfall_pruefen(j + 1)
            ck('meldeweg: der Ablauf fasst nur Ziele dieser Schreiber an', Z['sensor.fremd']['state'] == '5' and t2.verfall == {})
        finally:
            t2.server.shutdown()
            t2.server.server_close()
        an_('verteiler')
        Z['sensor.m_vt'] = {'entity_id': 'sensor.m_vt', 'state': '5', 'attributes': {}}
        ck('meldeweg: die anderen Schreiber wie V13 (kein Lesen davor, keine Frist)', post(t, 'sensor.m_vt', '6', VERFALL_KOPF + ': 9\r\n')[0] == 200 and Z['sensor.m_vt']['state'] == '6'
           and 'sensor.m_vt' not in t.verfall)
        with open(os.path.join(kd, VERFALL_DATEI), 'w') as f:
            f.write('{"sensor.m_gl": "x", "a b": 1, "sensor.m_wf": 5.0, "sensor.m_zr": true}')
        ck('meldeweg: eine kaputte Merkdatei wird gefiltert', t._verfall_laden() == {'sensor.m_wf': 5.0})
    finally:
        t.server.shutdown()
        t.server.server_close()
        ha.shutdown()
        ha.server_close()


def selbsttest_zustand(ck, td, ha_url, zug, ha_log, ha_art):
    """ZUSTAND_V1: Regel Z (Zustaende), Schreiber-Datei (Z0), Tabelle ZUSTAENDE (Rollen, doppelte eid), Regel D (Dienste der Leser), Auskunft
    und Kanal -- gegen die HA-Attrappe des Selbsttests."""
    an = os.path.join(td, 'anlage_z')
    os.makedirs(an)
    eigen = {'aus.kaelte_voraus': 'sensor.p_kaelte', 'aus.zeitstrahl': 'sensor.p_zeitstrahl', 'aus.wp_letzter_lauf': 'sensor.p_lauf',
             'aus.verteiler': 'sensor.p_vt', 'aus.verteiler_woche': 'sensor.p_vt_woche', 'aus.absicht': 'sensor.p_absicht', 'aus.modell': 'sensor.p_modell',
             'preis.tibber': 'sensor.p_tibber'}

    def katalog(**ueber):
        e = dict(eigen, **ueber)
        kat = {'version': 1, 'eintraege': dict((r, {'gruppe': 'eigen', 'eid': x, 'text': r}) for r, x in e.items() if x is not None)}
        kat['eintraege']['puffer.oben_c'] = {'gruppe': 'rolle', 'domain': ['sensor'], 'text': 'Puffer oben'}
        json.dump(kat, open(os.path.join(an, 'katalog.json'), 'w'))
        st_ = os.stat(os.path.join(an, 'katalog.json'))
        katalog.n += 1
        os.utime(os.path.join(an, 'katalog.json'), ns=(st_.st_atime_ns, st_.st_mtime_ns + katalog.n * 10 ** 9))
    katalog.n = 0
    katalog()
    json.dump({'version': 1, 'zuordnung': {'puffer.oben_c': 'sensor.p_puffer_oben'}}, open(os.path.join(an, 'anlage.json'), 'w'))
    sf = os.path.join(td, 'scharf_z.json')
    json.dump({'fassung': 1, 'stellwege': {}}, open(sf, 'w'))
    wf = os.path.join(td, 'schreiber_z.json')

    def schreiber(*namen, **k):
        e = {'an': True, 'bis': time.time() + 600, 'grund': 'Test'}
        e.update(k)
        json.dump({'fassung': 1, 'schreiber': dict((n_, dict(e)) for n_ in namen)}, open(wf, 'w'))
    schreiber()
    ck('TIBBER_HELFER_WEG_V1: kein Leser stellt einen Helfer, nur das Neuladen des poll_guard steht in der Tabelle', sorted(LESER_DIENSTE) == ['poll_guard'], sorted(LESER_DIENSTE))
    LESER_DIENSTE['tibber'] = tuple(('eid', 'input_number.test_' + x, 'input_number', 'set_value', 'value') for x in ('rest_max_ct', 'rest_max_stunde', 'min12_ct', 'min12_stunde'))   # Regel D mit Wertfeld an Probenamen
    t0 = Tor(ha_url, zug, an, sf, os.path.join(td, 'kanal_z0'), 0)                       # ohne --schreiber-datei
    t1 = Tor(ha_url, zug, an, sf, os.path.join(td, 'kanal_z1'), 0, schreiber_datei=wf)
    tore = [t0, t1]
    try:
        for t in tore:
            threading.Thread(target=t.server.serve_forever, daemon=True).start()

        def roh(t, m, pfad, d=None, roh_b=None, kopf='', cl=None):
            b = roh_b if roh_b is not None else (b'' if d is None else json.dumps(d).encode())
            c_ = 'Content-Length: %d\r\n' % (len(b) if cl is None else cl)
            return _roh(t.port, ('%s %s HTTP/1.1\r\nHost: x\r\n%s%s\r\n' % (m, pfad, c_, kopf)).encode() + b)

        def bei_ha(f):
            n0 = len(ha_log)
            a = f()
            return a, ha_log[n0:]

        def koerper(a):
            try:
                return json.loads(a.split(b'\r\n\r\n', 1)[1].decode())
            except Exception:
                return None
        gut = {'state': 1.5, 'attributes': {'a': 1, 'herkunft': 'rechner'}}
        # Z0 ohne Schreiber-Datei
        a, lg = bei_ha(lambda: roh(t0, 'POST', '/api/states/sensor.p_kaelte', gut))
        ck('zustand: ohne --schreiber-datei -> 403 Schreiber nicht eingerichtet, nie bei HA', _status(a) == 403 and not lg and b'nicht eingerichtet' in a, a[:160])
        a, lg = bei_ha(lambda: roh(t0, 'POST', '/api/states/sensor.p_kaelte', roh_b=b'{}', cl=ZUSTAND_MAX + 1))
        ck('zustand: ohne --schreiber-datei auch ein zu grosser Koerper -> 403 nicht eingerichtet (erste Wand vor dem Lesen)', _status(a) == 403 and not lg
           and b'nicht eingerichtet' in a, a[:160])
        a, lg = bei_ha(lambda: roh(t0, 'POST', '/api/services/input_number/set_value', {'entity_id': 'input_number.test_rest_max_ct', 'value': 3}))
        ck('leser: ohne --schreiber-datei Dienst wie V2 (kein Stellglied) -> 403, nie bei HA', _status(a) == 403 and not lg and b'kein Stellglied' in a, a[:160])
        ck('Auskunft ohne Schreiber-Datei: alle Schreiber aus, Grund nicht eingerichtet', all(v['an'] is False and v['grund'] == 'Schreiber nicht eingerichtet'
           for v in koerper(roh(t0, 'GET', '/schreibtor/zustand'))['schreiber'].values()))
        # Z1 durch
        schreiber('kaelte_voraus')
        a, lg = bei_ha(lambda: roh(t1, 'POST', '/api/states/sensor.p_kaelte', gut))
        ck('zustand: Schreiber an -> bei HA mit echtem Zugang, Pfad /api/states/<eid>, Antwort zurueck', _status(a) == 200 and len(lg) == 1
           and lg[0]['pfad'] == '/api/states/sensor.p_kaelte' and lg[0]['auth'] == 'Bearer ' + zug and lg[0]['ct'] == 'application/json' and b'attrappe' in a, (a[:160], lg))
        ck('zustand: Koerper kanonisch, herkunft app ueberschreibt das mitgebrachte', lg and json.loads(lg[0]['koerper']) == {'state': 1.5, 'attributes': {'a': 1, 'herkunft': 'app'}}
           and lg[0]['koerper'] == json.dumps({'state': 1.5, 'attributes': {'a': 1, 'herkunft': 'app'}}).encode(), lg[:1])
        a, lg = bei_ha(lambda: roh(t1, 'POST', '/api/states/sensor.p_kaelte', {'state': 'x' * ZUSTAND_TEXT_MAX, 'attributes': {'k' * ATTR_SCHLUESSEL_MAX: '\u00e4'}}))
        ck('zustand: state 255 Zeichen, Schluessel 100 Zeichen, Nicht-ASCII-Wert -> durch (ASCII-kodiert weiter)', _status(a) == 200 and len(lg) == 1
           and json.loads(lg[0]['koerper'])['attributes']['k' * ATTR_SCHLUESSEL_MAX] == '\u00e4' and b'\\u00e4' in lg[0]['koerper'], a[:160])
        a, lg = bei_ha(lambda: roh(t1, 'POST', '/api/states/sensor.p_kaelte', {'state': '', 'attributes': {}}))
        ck('zustand: leerer state und leere attributes -> durch, herkunft gesetzt', _status(a) == 200 and lg and json.loads(lg[0]['koerper']) == {'state': '', 'attributes': {'herkunft': 'app'}}, a[:160])
        gross = {'state': 1, 'attributes': {'reihe': list(range(30000))}}
        a, lg = bei_ha(lambda: roh(t1, 'POST', '/api/states/sensor.p_kaelte', gross))
        ck('zustand: Koerper ueber %d B (KOERPER_MAX der Dienste) bis ZUSTAND_MAX -> durch' % KOERPER_MAX, _status(a) == 200 and len(lg) == 1
           and KOERPER_MAX < len(json.dumps(gross)) <= ZUSTAND_MAX, (a[:120], len(json.dumps(gross))))
        falsch = [('Zusatzschluessel', {'state': 1, 'attributes': {}, 'x': 1}), ('attributes fehlt', {'state': 1}), ('state fehlt', {'attributes': {}}),
                  ('attributes als Liste', {'state': 1, 'attributes': [1]}), ('attributes als Text', {'state': 1, 'attributes': 'a'}),
                  ('state bool', {'state': True, 'attributes': {}}), ('state None', {'state': None, 'attributes': {}}), ('state Liste', {'state': [1], 'attributes': {}}),
                  ('state 256 Zeichen', {'state': 'x' * (ZUSTAND_TEXT_MAX + 1), 'attributes': {}}), ('state Riesenzahl', {'state': 10 ** 400, 'attributes': {}}),
                  ('Schluessel 101 Zeichen', {'state': 1, 'attributes': {'k' * (ATTR_SCHLUESSEL_MAX + 1): 1}}), ('Objekt leer', {})]
        for name, d in falsch:
            a, lg = bei_ha(lambda: roh(t1, 'POST', '/api/states/sensor.p_kaelte', d))
            ck('zustand: %s -> 403, nie bei HA' % name, _status(a) == 403 and not lg, a[:160])
        for name, b, soll in (('kein JSON', b'{state', 400), ('NaN', b'{"state": NaN, "attributes": {}}', 400), ('Infinity in attributes', b'{"state": 1, "attributes": {"x": Infinity}}', 400),
                              ('Liste', b'[1]', 403)):
            a, lg = bei_ha(lambda: roh(t1, 'POST', '/api/states/sensor.p_kaelte', roh_b=b))
            ck('zustand: %s -> %d, nie bei HA' % (name, soll), _status(a) == soll and not lg, a[:160])
        a, lg = bei_ha(lambda: roh(t1, 'POST', '/api/states/sensor.p_kaelte', roh_b=b'{}', cl=ZUSTAND_MAX + 1))
        ck('zustand: Content-Length ueber ZUSTAND_MAX -> 413, nie bei HA', _status(a) == 413 and not lg, a[:160])
        a, lg = bei_ha(lambda: roh(t1, 'POST', '/api/states/sensor.p_kaelte', roh_b=b''))
        ck('zustand: Koerper leer -> 413, nie bei HA', _status(a) == 413 and not lg, a[:160])
        a, lg = bei_ha(lambda: roh(t1, 'POST', '/api/states/sensor.p_kaelte', gut, kopf='Transfer-Encoding: chunked\r\n'))
        ck('zustand: Transfer-Encoding -> 403, nie bei HA', _status(a) == 403 and not lg, a[:160])
        for name, m, pfad in (('GET', 'GET', '/api/states/sensor.p_kaelte'), ('PUT', 'PUT', '/api/states/sensor.p_kaelte'), ('DELETE', 'DELETE', '/api/states/sensor.p_kaelte'),
                              ('Grossbuchstaben', 'POST', '/api/states/Sensor.p_kaelte'), ('ohne Punkt', 'POST', '/api/states/sensor'),
                              ('Unterpfad', 'POST', '/api/states/sensor.p_kaelte/x'), ('Query', 'POST', '/api/states/sensor.p_kaelte?x=1'),
                              ('Prozent', 'POST', '/api/states/sensor.p%5Fkaelte'), ('Punkt-Punkt', 'POST', '/api/states/../states/sensor.p_kaelte'),
                              ('Doppel-Schraegstrich', 'POST', '/api/states//sensor.p_kaelte'), ('Sammelpfad', 'POST', '/api/states'),
                              ('Bindestrich', 'POST', '/api/states/sensor.p-kaelte'), ('zwei Punkte', 'POST', '/api/states/sensor.p.kaelte')):
            a, lg = bei_ha(lambda: roh(t1, m, pfad, gut))
            ck('zustand: %s -> 403, nie bei HA' % name, _status(a) == 403 and not lg, a[:160])
        ck('regel: POST /api/states/<eid> ist zustand, GET nicht, Muster [a-z_]+.[a-z0-9_]+', regel('POST', '/api/states/sensor.a_1') == ('zustand', None, 'sensor.a_1', None)
           and regel('GET', '/api/states/sensor.a')[0] == 'gesperrt' and regel('POST', '/api/states/sensor.A')[0] == 'gesperrt' and regel('POST', '/api/states/1x.a')[0] == 'gesperrt')
        # Tabelle: fremde und unbekannte eid
        a, lg = bei_ha(lambda: roh(t1, 'POST', '/api/states/sensor.p_zeitstrahl', gut))
        ck('zustand: eid eines anderen Schreibers (zeitstrahl aus) -> 403, nie bei HA', _status(a) == 403 and not lg and b'zeitstrahl' in a, a[:160])
        a, lg = bei_ha(lambda: roh(t1, 'POST', '/api/states/sensor.fremd', gut))
        ck('zustand: eid in keiner Tabelle -> 403, nie bei HA', _status(a) == 403 and not lg and b'kein Schreiber' in a, a[:160])
        a, lg = bei_ha(lambda: roh(t1, 'POST', '/api/states/sensor.p_tibber', gut))
        ck('zustand: Rolle preis.tibber (tibber) ohne Schreiber an -> 403', _status(a) == 403 and not lg, a[:160])
        schreiber('tibber')
        a, lg = bei_ha(lambda: roh(t1, 'POST', '/api/states/sensor.p_tibber', gut))
        ck('zustand: Rolle preis.tibber (tibber) mit Schreiber an -> durch; Schreiber-Datei je Anfrage frisch', _status(a) == 200 and len(lg) == 1, a[:160])
        a, lg = bei_ha(lambda: roh(t1, 'POST', '/api/states/sensor.p_kaelte', gut))
        ck('zustand: kaelte_voraus jetzt aus (nur tibber an) -> 403', _status(a) == 403 and not lg, a[:160])
        schreiber('zeitstrahl', 'wp_laeufe', 'verteiler', 'modell')
        st_ = [_status(roh(t1, 'POST', '/api/states/' + e_, gut)) for e_ in ('sensor.p_zeitstrahl', 'sensor.p_lauf', 'sensor.p_vt', 'sensor.p_vt_woche', 'sensor.p_absicht', 'sensor.p_modell')]
        ck('zustand: alle Ziele der Tabelle ueber ihre Rollen (zeitstrahl, wp_laeufe, verteiler 3, modell) -> durch', st_ == [200] * 6, st_)
        # Z0 fail-closed
        for name, vor in (('fehlt', lambda: os.remove(wf)), ('an false', lambda: schreiber('kaelte_voraus', an=False)),
                          ('an als Text "true"', lambda: schreiber('kaelte_voraus', an='true')), ('an 1', lambda: schreiber('kaelte_voraus', an=1)),
                          ('abgelaufen', lambda: schreiber('kaelte_voraus', bis=time.time() - 1)),
                          ('bis zu weit voraus', lambda: schreiber('kaelte_voraus', bis=time.time() + BIS_MAX_S + 60)), ('bis fehlt', lambda: schreiber('kaelte_voraus', bis=None)),
                          ('bis als Text', lambda: schreiber('kaelte_voraus', bis=str(time.time() + 60))), ('kaputt', lambda: open(wf, 'w').write('{"fassung": 1, "schrei')),
                          ('falsche Fassung', lambda: json.dump({'fassung': 2, 'schreiber': {'kaelte_voraus': {'an': True, 'bis': time.time() + 60}}}, open(wf, 'w'))),
                          ('schreiber keine Abbildung', lambda: json.dump({'fassung': 1, 'schreiber': ['kaelte_voraus']}, open(wf, 'w'))),
                          ('zu gross', lambda: open(wf, 'w').write(json.dumps({'fassung': 1, 'schreiber': {'kaelte_voraus': {'an': True, 'bis': time.time() + 60}}}) + ' ' * SCHREIBER_DATEI_MAX)),
                          ('nur die scharf-Datei nennt ihn', lambda: (schreiber(), json.dump({'fassung': 1, 'stellwege': {'kaelte_voraus': {'scharf': True, 'bis': time.time() + 60}}}, open(sf, 'w'))))):
            vor()
            a, lg = bei_ha(lambda: roh(t1, 'POST', '/api/states/sensor.p_kaelte', gut))
            ck('Schreiber-Datei %s -> 403, nie bei HA' % name, _status(a) == 403 and not lg, a[:160])
        os.remove(wf)
        os.mkdir(wf)
        a, lg = bei_ha(lambda: roh(t1, 'POST', '/api/states/sensor.p_kaelte', gut))
        ck('Schreiber-Datei ist ein Ordner -> 403 (keine regulaere Datei), nie bei HA', _status(a) == 403 and not lg and b'regulaere' in a, a[:160])
        os.rmdir(wf)
        json.dump({'fassung': 1, 'schreiber': {'kaelte_voraus': {'an': True, 'bis': time.time() + 60}}}, open(os.path.join(td, 'woanders_z.json'), 'w'))
        os.symlink(os.path.join(td, 'woanders_z.json'), wf)
        a, lg = bei_ha(lambda: roh(t1, 'POST', '/api/states/sensor.p_kaelte', gut))
        ck('Schreiber-Datei als Verweis -> 403, nie bei HA', _status(a) == 403 and not lg, a[:160])
        os.remove(wf)
        schreiber('kaelte_voraus')
        a, lg = bei_ha(lambda: roh(t1, 'POST', '/api/states/sensor.p_kaelte', gut))
        ck('Schreiber-Datei wieder gut: frisch gelesen, durch', _status(a) == 200 and len(lg) == 1, a[:160])
        ck('schreiber_lage: ohne Datei-Pfad nicht eingerichtet; an genau true; Grenze BIS_MAX_S', schreiber_lage(None, 'x') == (False, 'Schreiber nicht eingerichtet')
           and schreiber_lage(wf, 'kaelte_voraus')[0] is True and schreiber_lage(wf, 'tibber')[0] is False)
        # HA-Fehler
        ha_art[0] = '500'
        a, lg = bei_ha(lambda: roh(t1, 'POST', '/api/states/sensor.p_kaelte', gut))
        ha_art[0] = 'ok'
        ck('zustand: HA antwortet 500 -> 500 durchgereicht', _status(a) == 500 and len(lg) == 1 and b'kaputt' in a, a[:160])
        f0 = t1.s_zaehler['kaelte_voraus']['fehler']
        ziel_alt = t1.ziel
        t1.ziel = 'http://%s:%d' % (HOST, _freier_port())
        a = roh(t1, 'POST', '/api/states/sensor.p_kaelte', gut)
        t1.ziel = ziel_alt
        ck('zustand: HA weg -> 502, fehler je Schreiber gezaehlt', _status(a) == 502 and t1.s_zaehler['kaelte_voraus']['fehler'] == f0 + 1, a[:160])
        # Regel D: Dienste der Leser
        schreiber('tibber')
        a, lg = bei_ha(lambda: roh(t1, 'POST', '/api/services/input_number/set_value', {'entity_id': 'input_number.test_rest_max_ct', 'value': 31.7}))
        ck('leser tibber: set_value an rest_max_ct -> durch, Koerper genau entity_id und value', _status(a) == 200 and len(lg) == 1 and lg[0]['pfad'] == '/api/services/input_number/set_value'
           and json.loads(lg[0]['koerper']) == {'entity_id': 'input_number.test_rest_max_ct', 'value': 31.7} and lg[0]['auth'] == 'Bearer ' + zug, (a[:160], lg))
        st_ = [_status(roh(t1, 'POST', '/api/services/input_number/set_value', {'entity_id': e_, 'value': v_})) for e_, v_ in (
            ('input_number.test_rest_max_stunde', 17), ('input_number.test_min12_ct', -1), ('input_number.test_min12_stunde', 10000))]
        ck('leser tibber: die drei anderen Helfer, Grenzen -1 und 10000 -> durch', st_ == [200] * 3, st_)
        for name, d in (('value -1.5', {'entity_id': 'input_number.test_min12_ct', 'value': -1.5}), ('value 10001', {'entity_id': 'input_number.test_min12_ct', 'value': 10001}),
                        ('value bool', {'entity_id': 'input_number.test_min12_ct', 'value': True}), ('value Text', {'entity_id': 'input_number.test_min12_ct', 'value': '3'}),
                        ('value Riesenzahl', {'entity_id': 'input_number.test_min12_ct', 'value': 10 ** 400}),
                        ('value fehlt', {'entity_id': 'input_number.test_min12_ct'}), ('Zusatzfeld', {'entity_id': 'input_number.test_min12_ct', 'value': 1, 'x': 1}),
                        ('fremder Helfer', {'entity_id': 'input_number.test_andere', 'value': 1}), ('Liste', {'entity_id': ['input_number.test_min12_ct'], 'value': 1})):
            a, lg = bei_ha(lambda: roh(t1, 'POST', '/api/services/input_number/set_value', d))
            ck('leser tibber: %s -> 403, nie bei HA' % name, _status(a) == 403 and not lg, a[:160])
        a, lg = bei_ha(lambda: roh(t1, 'POST', '/api/services/input_number/increment', {'entity_id': 'input_number.test_min12_ct'}))
        ck('leser tibber: anderer Dienst (increment) -> 403, nie bei HA', _status(a) == 403 and not lg, a[:160])
        a, lg = bei_ha(lambda: roh(t1, 'POST', '/api/services/homeassistant/reload_config_entry', {'entity_id': 'sensor.p_puffer_oben'}))
        ck('leser poll_guard: Neuladen ohne poll_guard an (nur tibber) -> 403, nie bei HA', _status(a) == 403 and not lg, a[:160])
        schreiber('poll_guard')
        a, lg = bei_ha(lambda: roh(t1, 'POST', '/api/services/homeassistant/reload_config_entry', {'entity_id': 'sensor.p_puffer_oben'}))
        ck('leser poll_guard: reload_config_entry genau {entity_id der Rolle puffer.oben_c} -> durch', _status(a) == 200 and len(lg) == 1
           and lg[0]['pfad'] == '/api/services/homeassistant/reload_config_entry' and json.loads(lg[0]['koerper']) == {'entity_id': 'sensor.p_puffer_oben'}, (a[:160], lg))
        for name, pfad, d in (('mit value', '/api/services/homeassistant/reload_config_entry', {'entity_id': 'sensor.p_puffer_oben', 'value': 1}),
                              ('andere Entity', '/api/services/homeassistant/reload_config_entry', {'entity_id': 'sensor.p_kaelte'}),
                              ('mit entry_id', '/api/services/homeassistant/reload_config_entry', {'entity_id': 'sensor.p_puffer_oben', 'entry_id': 'x'}),
                              ('anderer Dienst', '/api/services/homeassistant/restart', {'entity_id': 'sensor.p_puffer_oben'}),
                              ('tibber-Helfer bei poll_guard an', '/api/services/input_number/set_value', {'entity_id': 'input_number.test_min12_ct', 'value': 1})):
            a, lg = bei_ha(lambda: roh(t1, 'POST', pfad, d))
            ck('leser poll_guard: %s -> 403, nie bei HA' % name, _status(a) == 403 and not lg, a[:160])
        # Tabelle: Rolle fehlt, doppelte eid, neu gelesen
        schreiber('kaelte_voraus', 'zeitstrahl', 'tibber', 'wp_laeufe')
        katalog(**{'aus.zeitstrahl': None})
        a, lg = bei_ha(lambda: roh(t1, 'POST', '/api/states/sensor.p_zeitstrahl', gut))
        zs = koerper(roh(t1, 'GET', '/schreibtor/zustand'))['schreiber']
        ck('Tabelle: Rolle ohne Eintrag sperrt nur ihr Ziel (Grund in der Auskunft), Katalog neu gelesen', _status(a) == 403 and not lg
           and 'nicht aufloesbar' in zs['zeitstrahl']['ziele'][0].get('grund', '') and 'entity_id' not in zs['zeitstrahl']['ziele'][0]
           and _status(roh(t1, 'POST', '/api/states/sensor.p_kaelte', gut)) == 200, zs.get('zeitstrahl'))
        katalog(**{'aus.zeitstrahl': 'sensor.p_kaelte'})
        a, lg = bei_ha(lambda: roh(t1, 'POST', '/api/states/sensor.p_kaelte', gut))
        zs = koerper(roh(t1, 'GET', '/schreibtor/zustand'))['schreiber']
        ck('Tabelle: eine eid bei zwei Schreibern sperrt beide (Grund in der Auskunft), nie bei HA', _status(a) == 403 and not lg and b'Schreibern' in a
           and zs['kaelte_voraus']['an'] is False and zs['zeitstrahl']['an'] is False and 'zwei' not in zs['kaelte_voraus']['grund']
           and 'kaelte_voraus, zeitstrahl' in zs['kaelte_voraus']['grund'] and 'kaelte_voraus, zeitstrahl' in zs['zeitstrahl']['grund'], (a[:160], zs.get('kaelte_voraus')))
        ck('Tabelle: andere Schreiber bleiben offen, wenn zwei gesperrt sind', _status(roh(t1, 'POST', '/api/states/sensor.p_lauf', gut)) == 200
           and _status(roh(t1, 'POST', '/api/states/sensor.p_tibber', gut)) == 200)
        katalog(**{'aus.wp_letzter_lauf': 'input_number.test_min12_ct'})
        a, lg = bei_ha(lambda: roh(t1, 'POST', '/api/services/input_number/set_value', {'entity_id': 'input_number.test_min12_ct', 'value': 1}))
        zs = koerper(roh(t1, 'GET', '/schreibtor/zustand'))['schreiber']
        ck('ZUSTAND_SENSOR_V1: Zustands-Rolle auf einen Helfer gebogen -> nur ihr Ziel gesperrt (Grund Domain), der Leser-Dienst und tibber bleiben offen',
           _status(a) == 200 and len(lg) == 1 and 'Domain sensor' in (zs['wp_laeufe']['ziele'][0].get('grund') or '') and 'entity_id' not in zs['wp_laeufe']['ziele'][0]
           and _status(roh(t1, 'POST', '/api/states/sensor.p_tibber', gut)) == 200, (a[:160], zs.get('wp_laeufe')))
        a, lg = bei_ha(lambda: roh(t1, 'POST', '/api/states/input_number.test_min12_ct', gut))
        ck('ZUSTAND_SENSOR_V1: POST /api/states an den Helfer selbst (wp_laeufe an) -> 403, nie bei HA', _status(a) == 403 and not lg, a[:160])
        katalog(**{'aus.wp_letzter_lauf': 'select.p_modus'})
        a, lg = bei_ha(lambda: roh(t1, 'POST', '/api/states/select.p_modus', gut))
        ck('ZUSTAND_SENSOR_V1: Zustands-Rolle auf select.* gebogen -> 403, nie bei HA', _status(a) == 403 and not lg, a[:160])
        # STELLGLIED_VOR_LESER_V1 (Zweitpruefer e5412a SOLL 2): ein Stellglied, das zugleich Ziel eines Leser-Dienstes ist, braucht weiter scharf
        t1.glieder_frisch()   # der Katalog ist gelesen; bis zum naechsten katalog() bleibt t1.glieder stehen
        g0 = t1.glieder
        try:
            t1.glieder = dict(g0, **{sorted(STELLGLIEDER)[0]: [{'rolle': 'probe.helfer', 'domain': 'input_number', 'dienst': 'set_value', 'feld': 'value',
                                                               'entity_id': 'input_number.test_min12_ct', 'grund': None}]})
            schreiber('tibber')
            a, lg = bei_ha(lambda: roh(t1, 'POST', '/api/services/input_number/set_value', {'entity_id': 'input_number.test_min12_ct', 'value': 1}))
            ck('STELLGLIED_VOR_LESER_V1: Leser-eid zugleich Stellglied eines nicht scharfen Stellwegs -> 403 (scharf-Pruefung), nie bei HA',
               _status(a) == 403 and not lg and b'scharf' in a, a[:200])
        finally:
            t1.glieder = g0
        katalog(**{'aus.modell': 'sensor.p_puffer_oben'})
        schreiber('modell', 'poll_guard')
        ck('Tabelle: das Neuladen einer Entity ist kein Schreiben (poll_guard und ein Zustand derselben eid sperren sich nicht)',
           _status(roh(t1, 'POST', '/api/states/sensor.p_puffer_oben', gut)) == 200
           and _status(roh(t1, 'POST', '/api/services/homeassistant/reload_config_entry', {'entity_id': 'sensor.p_puffer_oben'})) == 200)
        LESER_DIENSTE['_probe'] = (('rolle', 'aus.modell', 'input_number', 'set_value', 'value'),)
        try:
            zp = ziele_aufloesen(an)['_probe']['ziele'][0]
        finally:
            del LESER_DIENSTE['_probe']
        ck('Tabelle: Leser-Dienst an einer Rolle, deren Entity nicht zur Domain passt -> Ziel gesperrt', zp['entity_id'] is None and 'Domain' in (zp['grund'] or ''), zp)
        katalog()
        schreiber('kaelte_voraus')
        ck('Tabelle: Katalog wieder gut -> neu gelesen, durch', _status(roh(t1, 'POST', '/api/states/sensor.p_kaelte', gut)) == 200)
        # V2 neben V3: Stellglieder unveraendert, auch mit Schreiber-Datei
        json.dump({'version': 1, 'eintraege': dict(json.load(open(os.path.join(an, 'katalog.json')))['eintraege'], **{'aus.deckel_zeuge': {'gruppe': 'eigen', 'eid': 'input_text.p_zeuge_z', 'text': 'z'}})},
                  open(os.path.join(an, 'katalog.json'), 'w'))
        katalog.n += 1
        st_k = os.stat(os.path.join(an, 'katalog.json'))
        os.utime(os.path.join(an, 'katalog.json'), ns=(st_k.st_atime_ns, st_k.st_mtime_ns + 50 * 10 ** 9))
        json.dump({'fassung': 1, 'stellwege': {'ladeziel': {'scharf': True, 'bis': time.time() + 600}}}, open(sf, 'w'))
        a, lg = bei_ha(lambda: roh(t1, 'POST', '/api/services/input_text/set_value', {'entity_id': 'input_text.p_zeuge_z', 'value': 'rc0'}))
        ck('V2 bleibt: Stellglied (deckel_zeuge, ladeziel scharf) mit Schreiber-Datei wie V2 durch, Kanalzeile ohne schreiber', _status(a) == 200 and len(lg) == 1
           and 'schreiber' not in json.loads(open(os.path.join(t1.kanal_dir, 'schreibtor.jsonl')).read().splitlines()[-1]), a[:160])
        json.dump({'fassung': 1, 'stellwege': {}}, open(sf, 'w'))
        a, lg = bei_ha(lambda: roh(t1, 'POST', '/api/services/input_text/set_value', {'entity_id': 'input_text.p_zeuge_z', 'value': 'rc0'}))
        ck('V2 bleibt: Stellglied ohne scharfen Stellweg -> 403 (die Schreiber-Datei oeffnet kein Stellglied)', _status(a) == 403 and not lg, a[:160])
        # Auskunft und Kanal
        zs = koerper(roh(t1, 'GET', '/schreibtor/zustand'))
        sch = zs['schreiber']
        ck('Auskunft: schreiber je Name (alle aus ZUSTAENDE und LESER_DIENSTE) mit an, grund, ziele, zaehler', sorted(sch) == sorted(set(ZUSTAENDE) | set(LESER_DIENSTE))
           and all(set(v) == {'an', 'grund', 'ziele', 'zaehler'} for v in sch.values()) and sch['kaelte_voraus']['an'] is True and sch['tibber']['an'] is False, sorted(sch))
        ck('Auskunft: ziele mit rolle/eid und entity_id, Leser-Dienste mit dienst', sch['kaelte_voraus']['ziele'] == [{'rolle': 'aus.kaelte_voraus', 'entity_id': 'sensor.p_kaelte'}]
           and sch['tibber']['ziele'][0] == {'rolle': 'preis.tibber', 'entity_id': 'sensor.p_tibber'}
           and sch['poll_guard']['ziele'] == [{'rolle': 'puffer.oben_c', 'dienst': 'homeassistant/reload_config_entry', 'entity_id': 'sensor.p_puffer_oben'}]
           and sch['waechter']['ziele'] == [{'wnamen': 'systemcheck', 'grund': 'wnamen systemcheck: Standort-Tabelle des Waechters nicht eingerichtet (--waechter-namen fehlt)'}],
           (sch['kaelte_voraus']['ziele'], sch['poll_guard']['ziele'], sch['waechter']['ziele']))
        lz = sch['kaelte_voraus']['zaehler']
        ck('Auskunft: Zaehler je Schreiber mit letzter_durch (zeit, entity_id, ha_status)', lz['durch'] >= 4 and lz['gesperrt'] >= 20 and lz['fehler'] >= 1
           and set(lz['letzter_durch']) == {'zeit', 'entity_id', 'ha_status'} and lz['letzter_durch']['entity_id'] == 'sensor.p_kaelte' and lz['letzter_durch']['ha_status'] == 200
           and re.match(r'^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d\d:\d\d$', lz['letzter_durch']['zeit']), lz)
        ck('Auskunft: Zustandsdatei traegt die Schreiber', json.load(open(os.path.join(t1.kanal_dir, 'schreibtor_zustand.json'))).get('schreiber', {}).get('kaelte_voraus', {}).get('zaehler') == lz)
        kl = [json.loads(x) for x in open(os.path.join(t1.kanal_dir, 'schreibtor.jsonl')).read().splitlines()]
        ck('Kanal: je Anfrage eine Zeile (Zeitstempel mit Offset)', len(kl) == sum(t1.zaehler.values()) and all(
            re.match(r'^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d\d:\d\d$', x['zeit']) for x in kl), (len(kl), t1.zaehler))
        ck('Kanal: Zeilen eines Schreibers tragen schreiber (durch, gesperrt, fehler)', {x['entscheidung'] for x in kl if x.get('schreiber') == 'kaelte_voraus'} == {'durch', 'gesperrt', 'fehler'}
           and any(x.get('schreiber') == 'tibber' and x['pfad'] == '/api/services/input_number/set_value' and x['entscheidung'] == 'durch' for x in kl))
        alles = ''
        for t in tore:
            for n_ in ('schreibtor.jsonl', 'schreibtor_zustand.json'):
                alles += open(os.path.join(t.kanal_dir, n_)).read()
        alles += json.dumps(zs)
        ck('zustand: Zugang nie in Kanal, Zustandsdatei, Auskunft', zug not in alles)
        ha_art[0] = '500'
        a = roh(t1, 'POST', '/api/states/sensor.p_kaelte', gut)
        ha_art[0] = 'ok'
        ck('zustand: Zugang nie in einer Antwort (auch HA 500)', zug.encode() not in a and zug.encode() not in roh(t1, 'POST', '/api/states/sensor.fremd', gut))
    finally:
        del LESER_DIENSTE['tibber']
        for t in tore:
            t.server.shutdown()
            t.server.server_close()


def selbsttest_wnamen(ck, td, ha_url, zug, ha_log):
    """WNAMEN_V1 (V4): das Ziel des Waechters aus der Standort-Tabelle (--waechter-namen) -- durch nur mit Tabelle, Name und Schreiber an; jede
    Abweichung (keine Datei, Verweis, Ordner, fremde Fassung, ohne den Namen, kein sensor.*, kaputt) 403 und nie bei HA; neu gelesen bei Aenderung."""
    an = os.path.join(td, 'anlage_w')
    os.makedirs(an)
    json.dump({'version': 1, 'eintraege': {'aus.kaelte_voraus': {'gruppe': 'eigen', 'eid': 'sensor.w_kaelte', 'text': 'k'},
                                           'puffer.oben_c': {'gruppe': 'rolle', 'domain': ['sensor'], 'text': 'Puffer oben'}}}, open(os.path.join(an, 'katalog.json'), 'w'))
    json.dump({'version': 1, 'zuordnung': {'puffer.oben_c': 'sensor.w_puffer'}}, open(os.path.join(an, 'anlage.json'), 'w'))
    sf, wf, nf = os.path.join(td, 'scharf_w.json'), os.path.join(td, 'schreiber_w.json'), os.path.join(td, 'wn', 'waechter_namen.json')
    os.makedirs(os.path.dirname(nf))
    json.dump({'fassung': 1, 'stellwege': {}}, open(sf, 'w'))
    stufe = [0]

    def tabelle(d=None, roh_b=None):
        if os.path.islink(nf) or os.path.isfile(nf):
            os.unlink(nf)
        elif os.path.isdir(nf):
            os.rmdir(nf)
        if d is not None or roh_b is not None:
            open(nf, 'wb').write(roh_b if roh_b is not None else json.dumps(d).encode())
            stufe[0] += 1
            st_ = os.stat(nf)
            os.utime(nf, ns=(st_.st_atime_ns, st_.st_mtime_ns + stufe[0] * 10 ** 9))

    def schreiber(*namen):
        json.dump({'fassung': 1, 'schreiber': dict((n_, {'an': True, 'bis': time.time() + 600}) for n_ in namen)}, open(wf, 'w'))
    GUT = {'fassung': 'WAECHTER_NAMEN_V1', 'namen': {'systemcheck': 'sensor.w_systemcheck', 'a': 'sensor.w_a'}, 'listen': {}}
    tabelle(GUT)
    t = Tor(ha_url, zug, an, sf, os.path.join(td, 'kanal_w'), 0, schreiber_datei=wf, waechter_namen=nf)
    tn = Tor(ha_url, zug, an, sf, os.path.join(td, 'kanal_wn'), 0, schreiber_datei=wf)   # ohne --waechter-namen
    try:
        for t_ in (t, tn):
            threading.Thread(target=t_.server.serve_forever, daemon=True).start()
        k = {'state': 'ok', 'attributes': {'quelle': 'motor', 'herkunft': 'rechner'}}

        def post(t_, eid='sensor.w_systemcheck'):
            n0 = len(ha_log)
            b = json.dumps(k).encode()
            a = _roh(t_.port, ('POST /api/states/%s HTTP/1.1\r\nHost: x\r\nContent-Length: %d\r\n\r\n' % (eid, len(b))).encode() + b)
            return _status(a), ha_log[n0:], a

        def ziel(t_):
            a = _roh(t_.port, b'GET /schreibtor/zustand HTTP/1.1\r\nHost: x\r\n\r\n')
            return json.loads(a.split(b'\r\n\r\n', 1)[1].decode())['schreiber']['waechter']
        schreiber('waechter')
        st, lg, a = post(t)
        ck('wnamen: Tabelle mit systemcheck, Schreiber waechter an -> durch, bei HA mit herkunft app (quelle motor bleibt)', st == 200 and len(lg) == 1
           and lg[0]['pfad'] == '/api/states/sensor.w_systemcheck' and json.loads(lg[0]['koerper'])['attributes'] == {'quelle': 'motor', 'herkunft': 'app'}, (st, lg))
        w_ = ziel(t)
        ck('wnamen: Auskunft waechter an, Ziel {wnamen: systemcheck, entity_id}', w_['an'] is True and w_['ziele'] == [{'wnamen': 'systemcheck', 'entity_id': 'sensor.w_systemcheck'}], w_)
        st, lg, a = post(tn)
        ck('wnamen: Tor ohne --waechter-namen -> 403 kein Schreiber, nie bei HA', st == 403 and not lg and b'kein Schreiber' in a, (st, a[-120:]))
        ck('wnamen: Auskunft ohne --waechter-namen nennt den Grund', 'nicht eingerichtet' in (ziel(tn)['ziele'][0].get('grund') or ''), ziel(tn))
        schreiber('kaelte_voraus')
        st, lg, a = post(t)
        ck('wnamen: ein anderer Schreiber an -> 403, nie bei HA', st == 403 and not lg, st)
        schreiber('waechter')
        for name, d_, roh_, gw_ in (('ohne den Namen systemcheck', {'fassung': 'WAECHTER_NAMEN_V1', 'namen': {'a': 'sensor.w_a'}}, None, 'steht nicht in'),
                                    ('fremde Fassung', dict(GUT, fassung='WAECHTER_NAMEN_V2'), None, 'nicht Fassung'),
                                    ('namen kein Objekt', dict(GUT, namen=['sensor.w_systemcheck']), None, 'nicht Fassung'),
                                    ('Name leer', dict(GUT, namen={'systemcheck': ''}), None, 'steht nicht in'),
                                    ('Name kein sensor', dict(GUT, namen={'systemcheck': 'input_text.w_systemcheck'}), None, 'passt nicht zur Domain'),
                                    ('Name keine Entity', dict(GUT, namen={'systemcheck': 'sensor.W-X'}), None, 'keine gueltige Entity'),
                                    ('kaputt', None, b'{kaputt', 'kaputt'),
                                    ('NaN', None, b'{"fassung": "WAECHTER_NAMEN_V1", "namen": {"systemcheck": NaN}}', 'kaputt')):
            tabelle(d_, roh_)
            st, lg, a = post(t)
            ck('wnamen: Tabelle %s -> 403, nie bei HA, Grund in der Auskunft (%s)' % (name, gw_), st == 403 and not lg and ziel(t)['ziele'][0].get('entity_id') is None
               and gw_ in (ziel(t)['ziele'][0].get('grund') or ''), (st, ziel(t)['ziele']))
        tabelle(dict(GUT, namen={'systemcheck': 'sensor.w_anders'}))
        st, lg, a = post(t, 'sensor.w_anders')
        st2, lg2, _a = post(t)
        ck('wnamen: Tabelle geaendert -> neu gelesen (der neue Name durch, der alte 403)', st == 200 and len(lg) == 1 and st2 == 403 and not lg2, (st, st2))
        tabelle()
        st, lg, a = post(t, 'sensor.w_anders')
        ck('wnamen: Tabelle fehlt -> 403, nie bei HA', st == 403 and not lg and 'fehlt' in (ziel(t)['ziele'][0].get('grund') or ''), ziel(t)['ziele'])
        echt = os.path.join(td, 'wn', 'echt.json')
        json.dump(GUT, open(echt, 'w'))
        os.symlink(echt, nf)
        st, lg, a = post(t)
        ck('wnamen: Tabelle ist ein Verweis -> nie gefolgt, 403', st == 403 and not lg, (st, ziel(t)['ziele']))
        os.unlink(nf)
        os.mkdir(nf)
        st, lg, a = post(t)
        ck('wnamen: Tabelle ist ein Ordner -> 403 (keine regulaere Datei)', st == 403 and not lg and 'keine regulaere Datei' in (ziel(t)['ziele'][0].get('grund') or ''),
           (st, ziel(t)['ziele']))
        tabelle(None, b'{"fassung": "WAECHTER_NAMEN_V1", "namen": {"systemcheck": "sensor.w_systemcheck"}, "x": "' + b'y' * WNAMEN_MAX + b'"}')
        st, lg, a = post(t)
        ck('wnamen: Tabelle groesser als WNAMEN_MAX -> 403', st == 403 and not lg and 'zu gross' in (ziel(t)['ziele'][0].get('grund') or ''), ziel(t)['ziele'])
        tabelle(dict(GUT, namen={'systemcheck': 'sensor.w_kaelte'}))
        st, lg, a = post(t, 'sensor.w_kaelte')
        ck('wnamen: systemcheck = eid eines anderen Schreibers -> beide gesperrt, 403', st == 403 and not lg and 'gehoert 2 Schreibern' in (ziel(t)['grund'] or ''), ziel(t))
        tabelle(dict(GUT, namen={'systemcheck': 'sensor.w_puffer'}))
        st, lg, a = post(t, 'sensor.w_puffer')
        ck('wnamen: systemcheck = Ziel des Reload-Dienstes von poll_guard (ohne Wertfeld) -> waechter gesperrt, 403, nie bei HA', st == 403 and not lg
           and 'schon Ziel von poll_guard' in (ziel(t)['grund'] or ''), (st, ziel(t)))
        tabelle(GUT)
        st, lg, a = post(t)
        ck('wnamen: Tabelle wieder gut -> durch', st == 200 and len(lg) == 1, st)
        ck('wnamen: Zugang nie in Kanal oder Auskunft', zug not in open(os.path.join(t.kanal_dir, 'schreibtor.jsonl')).read()
           and zug not in open(os.path.join(t.kanal_dir, 'schreibtor_zustand.json')).read())
    finally:
        for t_ in (t, tn):
            t_.server.shutdown()
            t_.server.server_close()


class _AnlageAttrappe(object):
    """GERAETE_GLIEDER_V1 (Selbsttest): basis.anlage.stellweg(name) -> {'steller'} aus anlage.json stellwege (wie es Strang A liefern soll)."""
    def __init__(self, an):
        self.an = an

    def stellweg(self, n):
        sw = json.load(open(os.path.join(self.an, 'anlage.json'))).get('stellwege') or {}
        if n not in sw:
            raise KeyError(n)
        return {'steller': sw[n]}


def selbsttest_geraete(ck, td, ha_url, zug, ha_log):
    """GERAETE_GLIEDER_V1 (V5): die Glieder der Geraete -- nur Steller ha_profil, nur die Dienste des Geraets, Koerper genau, Wert im Bereich,
    scharf genau dieser Stellweg; ohne Geraete wie V4 (Glieder gleich); nie zwei Schreiber."""
    an = os.path.join(td, 'anlage_geraete')
    os.makedirs(an)
    json.dump({'version': 1, 'eintraege': {'d2.last_w': {'gruppe': 'rolle', 'domain': ['number'], 'text': 'Ausgangsleistung'}}}, open(os.path.join(an, 'katalog.json'), 'w'))
    G_L = {'fassung': 'GERAET_V1', 'name': 'Luefter', 'ha_regel': ['automation.luefter'],
           'schalten': {'art': 'schalter', 'kontakte': [{'id': 'luefter', 'entity': 'switch.g_luefter'}], 'normal': 'aus', 'profil': None}}
    G_H = {'fassung': 'GERAET_V1', 'name': 'Heizkurve', 'stellweg': 'heizkurve', 'ha_regel': ['automation.urlaub'],
           'schalten': {'art': 'zahl', 'entity': 'input_number.g_hk', 'bereich': [-100, 100], 'normal': 'basis', 'profil': None}}
    stufe = [0]

    def standort(stellwege, extra=()):
        d = {'version': 1, 'dinge': [{'id': 'luefter', 'geraet': G_L}, {'id': 'haus', 'geraet': G_H}] + list(extra), 'stellwege': stellwege}
        json.dump(d, open(os.path.join(an, 'anlage.json'), 'w'))
        stufe[0] += 1
        st_ = os.stat(os.path.join(an, 'anlage.json'))
        os.utime(os.path.join(an, 'anlage.json'), ns=(st_.st_atime_ns, st_.st_mtime_ns + stufe[0] * 10 ** 9))
    standort({'ding_luefter': 'ha_profil', 'heizkurve': 'ha_profil'})
    sf = os.path.join(td, 'scharf_g.json')

    def scharf(*sws):
        json.dump({'fassung': 1, 'stellwege': {s_: {'scharf': True, 'bis': time.time() + 600, 'grund': 'Test'} for s_ in sws}}, open(sf, 'w'))
    scharf('ding_luefter', 'heizkurve')
    _GERAETE_ANLAGE[0] = _AnlageAttrappe(an)
    t = None
    try:
        t = Tor(ha_url, zug, an, sf, os.path.join(td, 'kanal_g'), 0)
        threading.Thread(target=t.server.serve_forever, daemon=True).start()

        def post(pfad, d):
            n0 = len(ha_log)
            b = json.dumps(d).encode()
            a = _roh(t.port, ('POST %s HTTP/1.1\r\nHost: x\r\nContent-Length: %d\r\n\r\n' % (pfad, len(b))).encode() + b)
            return _status(a), ha_log[n0:]
        st, neu = post('/api/services/switch/turn_on', {'entity_id': 'switch.g_luefter'})
        ck('geraete: switch.turn_on am Kontakt des Luefters, scharf -> durch, Koerper genau entity_id', st == 200 and len(neu) == 1 and
           json.loads(neu[0]['koerper']) == {'entity_id': 'switch.g_luefter'} and neu[0]['pfad'] == '/api/services/switch/turn_on', (st, neu))
        st, neu = post('/api/services/switch/turn_off', {'entity_id': 'switch.g_luefter'})
        ck('geraete: switch.turn_off -> durch', st == 200 and len(neu) == 1)
        st, neu = post('/api/services/input_number/set_value', {'entity_id': 'input_number.g_hk', 'value': -100})
        ck('geraete: Heizkurve set_value -100 (Bereich des Geraets, nicht 0..10000) -> durch', st == 200 and len(neu) == 1 and
           json.loads(neu[0]['koerper']) == {'entity_id': 'input_number.g_hk', 'value': -100})
        for name, pfad, d in (('Zusatzfeld am Schalter', '/api/services/switch/turn_on', {'entity_id': 'switch.g_luefter', 'brightness': 1}),
                              ('Wert am Schalter', '/api/services/switch/turn_on', {'entity_id': 'switch.g_luefter', 'value': 1}),
                              ('anderer Dienst am Schalter (toggle)', '/api/services/switch/toggle', {'entity_id': 'switch.g_luefter'}),
                              ('fremder Schalter', '/api/services/switch/turn_on', {'entity_id': 'switch.fremd'}),
                              ('Schalter per homeassistant.turn_on', '/api/services/homeassistant/turn_on', {'entity_id': 'switch.g_luefter'}),
                              ('Wert ueber dem Bereich (101)', '/api/services/input_number/set_value', {'entity_id': 'input_number.g_hk', 'value': 101}),
                              ('Wert unter dem Bereich (-100.5)', '/api/services/input_number/set_value', {'entity_id': 'input_number.g_hk', 'value': -100.5}),
                              ('Wert bool', '/api/services/input_number/set_value', {'entity_id': 'input_number.g_hk', 'value': True}),
                              ('Wert Text', '/api/services/input_number/set_value', {'entity_id': 'input_number.g_hk', 'value': '5'}),
                              ('Wert fehlt', '/api/services/input_number/set_value', {'entity_id': 'input_number.g_hk'}),
                              ('Zahl an number.set_value statt input_number', '/api/services/number/set_value', {'entity_id': 'input_number.g_hk', 'value': 5}),
                              ('Zahl per turn_on', '/api/services/input_number/turn_on', {'entity_id': 'input_number.g_hk'})):
            st, neu = post(pfad, d)
            ck('geraete: %s -> 403, nie bei HA' % name, st == 403 and not neu, (st, neu))
        scharf('heizkurve')
        st, neu = post('/api/services/switch/turn_on', {'entity_id': 'switch.g_luefter'})
        ck('geraete: nur ein anderer Stellweg scharf -> 403, nie bei HA', st == 403 and not neu)
        json.dump({'fassung': 1, 'stellwege': {'ding_luefter': {'scharf': True, 'bis': time.time() - 1}}}, open(sf, 'w'))
        st, neu = post('/api/services/switch/turn_on', {'entity_id': 'switch.g_luefter'})
        ck('geraete: scharf abgelaufen -> 403', st == 403 and not neu)
        # RUECKZUG_V1: ohne scharf nur der Rueckzug auf den Normalwert
        json.dump({'fassung': 1, 'stellwege': {}}, open(sf, 'w'))
        st, neu = post('/api/services/switch/turn_off', {'entity_id': 'switch.g_luefter'})
        ck('rueckzug: ohne scharf switch.turn_off (normal aus) -> durch', st == 200 and len(neu) == 1 and json.loads(neu[0]['koerper']) == {'entity_id': 'switch.g_luefter'}, (st, neu))
        st, neu = post('/api/services/switch/turn_on', {'entity_id': 'switch.g_luefter'})
        ck('rueckzug: ohne scharf switch.turn_on -> 403, nie bei HA', st == 403 and not neu)
        st, neu = post('/api/services/switch/turn_off', {'entity_id': 'switch.fremd'})
        ck('rueckzug: turn_off an einer Entity ausserhalb der Tabelle -> 403', st == 403 and not neu)
        st, neu = post('/api/services/input_number/set_value', {'entity_id': 'input_number.g_hk', 'value': 30})
        ck('rueckzug: Basis ohne --geraete-heim -> 403', st == 403 and not neu)
        heim = os.path.join(td, 'heim_g')
        os.makedirs(os.path.join(heim, 'treiber', 'heizkurve'))
        bj = os.path.join(heim, 'treiber', 'heizkurve', 'basis.json')
        json.dump({'fassung': 'X', 'basis': 30, 'geschrieben': 60}, open(bj, 'w'))
        t.geraete_heim = heim
        st, neu = post('/api/services/input_number/set_value', {'entity_id': 'input_number.g_hk', 'value': 30})
        ck('RUECKZUG_V2: Basis = basis.json, aber kein Vorher-Wert des Tors -> 403', st == 403 and not neu, (st, neu))
        vp = os.path.join(td, 'kanal_g', VORHER_DATEI)
        _HA_STAENDE[0]['input_number.g_hk'] = '30'
        scharf('heizkurve')
        n_g = len(_HA_GET[0])
        st, neu = post('/api/services/input_number/set_value', {'entity_id': 'input_number.g_hk', 'value': 60})
        V_ = vorher_lesen(vp)
        ck('RUECKZUG_V2: scharfes set_value 60 -> durch, das Tor liest vorher den Zustand (30, mit seinem Zugang) und merkt ihn (Datei 0600)', st == 200
           and len(_HA_GET[0]) == n_g + 1 and _HA_GET[0][-1] == ('input_number.g_hk', 'Bearer ' + zug) and [e_['wert'] for e_ in V_['werte'].get('input_number.g_hk', [])] == [30.0] and V_['werte']['input_number.g_hk'][0].get('grund') is True
           and os.stat(vp).st_mode & 0o077 == 0, (st, V_, oct(os.stat(vp).st_mode) if os.path.exists(vp) else None))
        json.dump({'fassung': 1, 'stellwege': {}}, open(sf, 'w'))
        st, neu = post('/api/services/input_number/set_value', {'entity_id': 'input_number.g_hk', 'value': 30})
        ck('rueckzug: set_value genau auf die Basis des Treibers (30), die vor dem scharfen Wert stand -> durch', st == 200 and len(neu) == 1 and json.loads(neu[0]['koerper']) == {'entity_id': 'input_number.g_hk', 'value': 30}, (st, neu))
        json.dump({'fassung': 'X', 'basis': 45}, open(bj, 'w'))
        st, neu = post('/api/services/input_number/set_value', {'entity_id': 'input_number.g_hk', 'value': 45})
        ck('RUECKZUG_V2: basis.json sagt 45, das Tor kennt 45 nicht als Vorher-Wert -> 403', st == 403 and not neu)
        json.dump({'fassung': 'X', 'basis': 30}, open(bj, 'w'))
        st2, _n2 = post('/api/services/input_number/set_value', {'entity_id': 'input_number.g_hk', 'value': 30})
        st3, _n3 = post('/api/services/input_number/set_value', {'entity_id': 'input_number.g_hk', 'value': 30})
        st4, n4 = post('/api/services/input_number/set_value', {'entity_id': 'input_number.g_hk', 'value': 30})
        ck('RUECKZUG_V2: hoechstens 3 Rueckzuege je Stunde und Stellglied (2., 3. durch, 4. -> 403)', st2 == 200 and st3 == 200 and st4 == 403 and not n4, (st2, st3, st4))
        V_ = vorher_lesen(vp)
        V_['rueckzug'] = {}
        V_['werte']['input_number.g_hk'][0].update(um=time.time() - 8 * 86400, grund=True)
        vorher_schreiben(vp, V_)
        st, neu = post('/api/services/input_number/set_value', {'entity_id': 'input_number.g_hk', 'value': 30})
        ck('GRUNDWERT_BLEIBT_V1: der Grundwert verfaellt nicht, auch wenn der Eingriff acht Tage steht -> durch', st == 200 and len(neu) == 1, st)
        g1_, g2_ = [{'werte': {'e': [dict({'wert': 1.0, 'um': 0.0}, **x_)]}, 'rueckzug': {}} for x_ in ({'grund': True}, {})]
        r_ = [vorher_rueckzug(g1_, 'e', 1.0, 200 * 86400.0, True)[0], _zurueck_erneuern(g1_['werte']['e'], 200 * 86400.0), vorher_rueckzug(g1_, 'e', 1.0, 200 * 86400.0 + 60, True)[0], vorher_rueckzug(g1_, 'e', 1.0, 210 * 86400.0, True)[0],
              vorher_rueckzug(g2_, 'e', 1.0, 200 * 86400.0, True)[0], [e_.get('grund') for e_ in vorher_merken({'werte': {'e': [{'wert': 1.0, 'um': 0.0, 'grund': True}]}, 'rueckzug': {}}, 'e', 7.0, 60.0, 7.0)['werte']['e']]]
        ck('GRUNDWERT_BLEIBT_V1: nur der markierte Eintrag, nach dem Rueckweg noch 7 Tage; ein neuer Grundwert nimmt dem alten die Marke', r_ == [True, True, True, False, False, [None, True]], r_)
        ck('RUECKZUG_V2: ein anderer Vorher-Wert gilt hoechstens 7 Tage', vorher_rueckzug({'werte': {'e': [{'wert': 1.0, 'um': 0.0}]}, 'rueckzug': {}}, 'e', 1.0, 8 * 86400.0, True)[0] is False
           and vorher_rueckzug({'werte': {'e': [{'wert': 1.0, 'um': 0.0}]}, 'rueckzug': {}}, 'e', 1.0, 6 * 86400.0, True)[0] is True)
        V0 = {'werte': {}, 'rueckzug': {}}
        for i_ in range(25):
            vorher_merken(V0, 'e', float(i_), 1000.0 + i_)
        vorher_merken(V0, 'e', 24.0, 2000.0)
        ck('RUECKZUG_V2: hoechstens 20 Vorher-Werte je Stellglied, gleicher Wert nur einmal (Zeit neu)', len(V0['werte']['e']) == 20 and V0['werte']['e'][0]['wert'] == 5.0
           and V0['werte']['e'][-1] == {'wert': 24.0, 'um': 2000.0} and sum(1 for e_ in V0['werte']['e'] if e_['wert'] == 24.0) == 1, V0['werte']['e'][:2])
        V_ = vorher_lesen(vp)
        V_['werte']['input_number.g_hk'] = [{'wert': 30.0, 'um': time.time()}]
        V_['rueckzug'] = {}
        vorher_schreiben(vp, V_)
        st, neu = post('/api/services/input_number/set_value', {'entity_id': 'input_number.g_hk', 'value': 40})
        ck('rueckzug: set_value auf einen anderen Wert (40) -> 403', st == 403 and not neu)
        os.remove(bj)
        st, neu = post('/api/services/input_number/set_value', {'entity_id': 'input_number.g_hk', 'value': 30})
        ck('rueckzug: ohne basis.json -> 403', st == 403 and not neu)
        bz = os.path.join(td, 'basis_ziel.json')
        json.dump({'basis': 30}, open(bz, 'w'))
        os.symlink(bz, bj)
        st, neu = post('/api/services/input_number/set_value', {'entity_id': 'input_number.g_hk', 'value': 30})
        ck('rueckzug: basis.json als Verweis -> 403', st == 403 and not neu)
        os.remove(bj)
        json.dump({'basis': True}, open(bj, 'w'))
        V_ = vorher_lesen(vp)
        V_['werte']['input_number.g_hk'] = [{'wert': 1.0, 'um': time.time()}]
        V_['rueckzug'] = {}
        vorher_schreiben(vp, V_)
        st, neu = post('/api/services/input_number/set_value', {'entity_id': 'input_number.g_hk', 'value': 1})
        ck('rueckzug: basis bool -> 403', st == 403 and not neu)
        standort({'ding_luefter': 'ha_profil', 'heizkurve': 'ha_profil', 'ding_ventil': 'ha_profil'}, extra=[{'id': 'ventil', 'geraet': {'fassung': 'GERAET_V1', 'name': 'Ventil',
                 'ha_regel': [], 'schalten': {'art': 'zahl', 'entity': 'input_number.g_ventil', 'bereich': [0, 100], 'normal': 20, 'profil': None}}}])
        st, neu = post('/api/services/input_number/set_value', {'entity_id': 'input_number.g_ventil', 'value': 20})
        st2, neu2 = post('/api/services/input_number/set_value', {'entity_id': 'input_number.g_ventil', 'value': 25})
        ck('rueckzug: Zahl mit festem Normalwert 20 -> 20 durch, 25 nicht', st == 200 and len(neu) == 1 and st2 == 403 and not neu2, (st, st2))
        standort({'heizkurve': 'ha_profil', 'ding_zweit': 'ha_profil'}, extra=[{'id': 'zweit', 'geraet': {'fassung': 'GERAET_V1', 'name': 'Zweit', 'ha_regel': [],
                 'schalten': {'art': 'schalter', 'kontakte': [{'id': 'k', 'entity': 'switch.g_zweit'}], 'normal': 'an', 'profil': None}}}])
        st, neu = post('/api/services/switch/turn_off', {'entity_id': 'switch.g_zweit'})
        ck('rueckzug: Schalter mit Normalwert ungleich aus -> turn_off 403', st == 403 and not neu)
        standort({'ding_luefter': 'ha_profil', 'heizkurve': 'ha_profil'})
        t.geraete_heim = None
        scharf('ding_luefter', 'heizkurve')
        a = _roh(t.port, b'GET /schreibtor/zustand HTTP/1.1\r\nHost: x\r\n\r\n')
        zs = json.loads(a.split(b'\r\n\r\n', 1)[1])
        ck('geraete: Auskunft nennt die Glieder und scharf je Geraete-Stellweg', 'ding_luefter' in zs['glieder'] and 'heizkurve' in zs['glieder'] and
           zs['scharf']['ding_luefter']['scharf'] is True and [g['entity_id'] for g in zs['glieder']['ding_luefter']] == ['switch.g_luefter', 'switch.g_luefter'])
        standort({'ding_luefter': 'eigen', 'heizkurve': 'ha_profil'})
        st, neu = post('/api/services/switch/turn_on', {'entity_id': 'switch.g_luefter'})
        ck('geraete: Steller eigen (neu gelesen) -> kein Glied, 403', st == 403 and not neu and 'ding_luefter' not in t.glieder_frisch())
        standort({'heizkurve': 'ha_profil'})
        st, neu = post('/api/services/switch/turn_on', {'entity_id': 'switch.g_luefter'})
        ck('geraete: ohne Eintrag stellwege -> kein Glied, 403', st == 403 and not neu)
        standort({'ding_luefter': 'ha_profil', 'heizkurve': 'ha_profil'}, extra=[{'id': 'zwei', 'geraet': dict(G_L, name='Zwei')}])
        st, neu = post('/api/services/switch/turn_on', {'entity_id': 'switch.g_luefter'})
        ck('geraete: dieselbe Entity an zwei Geraeten -> beide ohne Glied, 403', st == 403 and not neu)
        standort({'ding_luefter': 'ha_profil', 'heizkurve': 'ha_profil'})
        out = {'d2': [{'rolle': 'd2.last_w', 'domain': 'number', 'dienst': 'set_value', 'feld': 'value', 'entity_id': 'switch.g_luefter', 'grund': None}]}
        geraete_glieder(an, _AnlageAttrappe(an), out)
        ck('geraete: Entity schon Stellglied eines anderen Stellwegs -> alle Glieder des Geraets ohne Entity, Grund', all(g['entity_id'] is None and 'zwei Schreiber' in g['grund']
           for g in out['ding_luefter']) and out['heizkurve'][0]['entity_id'] == 'input_number.g_hk', out)
        G_D2 = dict(G_L, stellweg='d2')
        json.dump({'version': 1, 'dinge': [{'id': 'luefter', 'geraet': G_D2}], 'stellwege': {'d2': 'ha_profil'}}, open(os.path.join(an, 'anlage.json'), 'w'))
        out = {'d2': [{'rolle': 'd2.last_w', 'domain': 'number', 'dienst': 'set_value', 'feld': 'value', 'entity_id': 'number.x', 'grund': None}]}
        geraete_glieder(an, _AnlageAttrappe(an), out)
        ck('geraete: ein Geraet am Stellweg d2 dieses Tors ueberschreibt die Glieder von d2 nie', [g['rolle'] for g in out['d2']] == ['d2.last_w'])
        gl = {'ding_x': [{'geraet': 'x', 'entity_id': 'sensor.z', 'grund': None}, {'geraet': 'x', 'entity_id': 'switch.y', 'grund': None}]}
        geraete_gegen_ziele(gl, {'kaelte_voraus': {'ziele': [{'rolle': 'r', 'entity_id': 'sensor.z'}], 'gesperrt': None}})
        ck('geraete: Entity ist Ziel eines Schreibers -> alle Glieder des Geraets gesperrt', all(g['entity_id'] is None for g in gl['ding_x']))
        # ohne Geraete am Standort: die Glieder wie V4 (byte-gleich)
        json.dump({'version': 1, 'zuordnung': {'d2.last_w': 'number.pruef_last'}}, open(os.path.join(an, 'anlage.json'), 'w'))
        global GERAETE_GLIEDER
        g_an = json.dumps(glieder_aufloesen(an), sort_keys=True)
        GERAETE_GLIEDER = False
        try:
            g_aus = json.dumps(glieder_aufloesen(an), sort_keys=True)
        finally:
            GERAETE_GLIEDER = True
        ck('geraete: ohne Geraete am Standort sind die Glieder mit und ohne GERAETE_GLIEDER gleich (V4)', g_an == g_aus)
    finally:
        _GERAETE_ANLAGE[0] = None
        if t is not None:
            t.server.shutdown()
            t.server.server_close()


def selbsttest_rueckzug_an(ck, td, ha_url, zug, ha_log):   # RUECKZUG_AN_V1 (V7)
    """ein Stecker mit schalten.normal 'an': ohne scharf turn_on nur auf ein gemerktes 'on' (vor einem scharfen turn_off), hoechstens 3 je Stunde;
    turn_off ohne scharf gesperrt; Schalter RUECKZUG_AN aus -> turn_on ohne scharf gesperrt (wie V6)."""
    global RUECKZUG_AN
    an = os.path.join(td, 'anlage_an')
    os.makedirs(an)
    json.dump({'version': 1, 'eintraege': {}}, open(os.path.join(an, 'katalog.json'), 'w'))
    G_S = {'fassung': 'GERAET_V2', 'name': 'Stecker', 'ha_regel': [], 'ziel': {'art': 'einmal', 'modus': 'start_planen'},
           'schalten': {'art': 'schalter', 'kontakte': [{'id': 'k', 'entity': 'switch.g_spuel'}], 'normal': 'an', 'profil': None}}
    G_A = {'fassung': 'GERAET_V1', 'name': 'Aus', 'ha_regel': [], 'schalten': {'art': 'schalter', 'kontakte': [{'id': 'k', 'entity': 'switch.g_aus'}], 'normal': 'aus', 'profil': None}}
    json.dump({'version': 1, 'dinge': [{'id': 'spuel', 'geraet': G_S}, {'id': 'aus', 'geraet': G_A}], 'stellwege': {'ding_spuel': 'ha_profil', 'ding_aus': 'ha_profil'}},
              open(os.path.join(an, 'anlage.json'), 'w'))
    sf = os.path.join(td, 'scharf_an.json')
    json.dump({'fassung': 1, 'stellwege': {}}, open(sf, 'w'))
    _GERAETE_ANLAGE[0] = _AnlageAttrappe(an)
    t = None
    try:
        t = Tor(ha_url, zug, an, sf, os.path.join(td, 'kanal_an'), 0)
        threading.Thread(target=t.server.serve_forever, daemon=True).start()

        def post(pfad, d):
            n0 = len(ha_log)
            b = json.dumps(d).encode()
            a = _roh(t.port, ('POST %s HTTP/1.1\r\nHost: x\r\nContent-Length: %d\r\n\r\n' % (pfad, len(b))).encode() + b)
            return _status(a), ha_log[n0:]
        ein, aus = '/api/services/switch/turn_on', '/api/services/switch/turn_off'
        k = {'entity_id': 'switch.g_spuel'}
        st, neu = post(ein, k)
        ck('RUECKZUG_AN_V1: normal an, ohne scharf, ohne gemerktes on -> turn_on 403', st == 403 and not neu, (st, neu))
        st, neu = post(aus, k)
        ck('RUECKZUG_AN_V1: normal an, ohne scharf -> turn_off 403 (der Normalzustand ist an)', st == 403 and not neu, (st, neu))
        _HA_STAENDE[0]['switch.g_spuel'] = 'on'
        json.dump({'fassung': 1, 'stellwege': {'ding_spuel': {'scharf': True, 'bis': time.time() + 600, 'grund': 'Test'}}}, open(sf, 'w'))
        st, neu = post(aus, k)
        V_ = vorher_lesen(os.path.join(td, 'kanal_an', VORHER_DATEI))
        ck('RUECKZUG_AN_V1: scharf turn_off -> durch, das Tor merkt das on davor (1.0)', st == 200 and len(neu) == 1
           and [e_['wert'] for e_ in V_['werte'].get('switch.g_spuel', [])] == [1.0], (st, V_))
        json.dump({'fassung': 1, 'stellwege': {}}, open(sf, 'w'))
        r_ = [post(ein, k)[0] for _i in range(4)]
        ck('RUECKZUG_AN_V1: ohne scharf turn_on auf das gemerkte on -> durch, hoechstens 3 je Stunde (4. -> 403)', r_ == [200, 200, 200, 403], r_)
        st, neu = post(aus, k)
        ck('RUECKZUG_AN_V1: auch danach ohne scharf kein turn_off', st == 403 and not neu)
        V_['rueckzug'] = {}
        vorher_schreiben(os.path.join(td, 'kanal_an', VORHER_DATEI), V_)
        RUECKZUG_AN = False
        try:
            st, neu = post(ein, k)
        finally:
            RUECKZUG_AN = True
        ck('RUECKZUG_AN_V1 Schalter aus: turn_on ohne scharf -> 403 (wie V6)', st == 403 and not neu)
        _HA_STAENDE[0]['switch.g_spuel'] = 'off'
        V_ = {'werte': {}, 'rueckzug': {}}
        vorher_schreiben(os.path.join(td, 'kanal_an', VORHER_DATEI), V_)
        json.dump({'fassung': 1, 'stellwege': {'ding_spuel': {'scharf': True, 'bis': time.time() + 600, 'grund': 'Test'}}}, open(sf, 'w'))
        st0, neu0 = post(aus, k)
        ck('RUECKZUG_AN_STRENG_V1: scharf turn_off, Zustand davor off -> 403, nichts an HA, nichts gemerkt', st0 == 403 and not neu0
           and not vorher_lesen(os.path.join(td, 'kanal_an', VORHER_DATEI))['werte'], (st0, neu0))
        json.dump({'fassung': 1, 'stellwege': {}}, open(sf, 'w'))
        st, neu = post(ein, k)
        ck('RUECKZUG_AN_V1: stand vor dem scharfen turn_off nicht on -> nichts gemerkt, turn_on ohne scharf 403', st == 403 and not neu, st)
        # RUECKZUG_AN_STRENG_V1 (S2): Zustand unlesbar (Zeitgrenze) bzw. Merken gescheitert -> turn_off gesperrt, das Geraet bleibt an
        _HA_STAENDE[0]['switch.g_spuel'] = 'on'
        json.dump({'fassung': 1, 'stellwege': {'ding_spuel': {'scharf': True, 'bis': time.time() + 600, 'grund': 'Test'}}}, open(sf, 'w'))
        t.ha_text = lambda e_: None
        try:
            st, neu = post(aus, k)
        finally:
            del t.ha_text
        ck('RUECKZUG_AN_STRENG_V1: scharf turn_off, Zustand unlesbar (None) -> 403, nichts an HA, nichts gemerkt', st == 403 and not neu
           and not vorher_lesen(os.path.join(td, 'kanal_an', VORHER_DATEI))['werte'], (st, neu))
        pn_ = os.path.join(td, 'kanal_an', VORHER_DATEI) + '.neu'
        os.makedirs(pn_)
        try:
            st, neu = post(aus, k)
        finally:
            os.rmdir(pn_)
        ck('RUECKZUG_AN_STRENG_V1: scharf turn_off, Merken scheitert -> 403, nichts an HA', st == 403 and not neu, (st, neu))
        vs_alt = vorher_schreiben
        globals()['vorher_schreiben'] = lambda p_, V_: None
        try:
            st, neu = post(aus, k)
        finally:
            globals()['vorher_schreiben'] = vs_alt
        ck('RUECKZUG_AN_STRENG_V1: scharf turn_off, gemerkt laut Aufruf, nachgelesen fehlt es -> 403, nichts an HA', st == 403 and not neu, (st, neu))
        st, neu = post(aus, k)
        ck('RUECKZUG_AN_STRENG_V1: scharf turn_off, on gelesen und gemerkt -> durch', st == 200 and len(neu) == 1
           and [e_['wert'] for e_ in vorher_lesen(os.path.join(td, 'kanal_an', VORHER_DATEI))['werte'].get('switch.g_spuel', [])] == [1.0], (st, neu))
        g_alt = RUECKZUG_AN_STRENG
        globals()['RUECKZUG_AN_STRENG'] = False
        t.ha_text = lambda e_: None
        try:
            st, neu = post(aus, k)
        finally:
            del t.ha_text
            globals()['RUECKZUG_AN_STRENG'] = g_alt
        ck('RUECKZUG_AN_STRENG_V1 Schalter aus: wie V7 (turn_off geht durch, auch unlesbar)', st == 200 and len(neu) == 1, (st, neu))
        json.dump({'fassung': 1, 'stellwege': {}}, open(sf, 'w'))
        vorher_schreiben(os.path.join(td, 'kanal_an', VORHER_DATEI), {'werte': {'switch.g_aus': [{'wert': 1.0, 'um': time.time()}]}, 'rueckzug': {}})
        st, neu = post(ein, {'entity_id': 'switch.g_aus'})
        ck('RUECKZUG_AN_V1: Geraet mit normal aus -- turn_on ohne scharf 403, auch mit einem gemerkten on', st == 403 and not neu, st)
    finally:
        _GERAETE_ANLAGE[0] = None
        if t is not None:
            t.server.shutdown()
            t.server.server_close()


def selbsttest_journal(ck, td, ha_url, zug, ha_log, ha_art):   # STELLJOURNAL_V1 (V11)
    """was gestellt wurde, steht mit vorher, gesetzt, nachgelesen und Grund im Journal; ein Herzschlag nicht; das Journal haelt nie einen Befehl auf"""
    global NACHLESEN_S
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from basis import stelljournal as SJ
    an, heim, kd, sf = [os.path.join(td, x) for x in ('anlage_j', 'heim_j', 'kanal_j', 'scharf_j.json')]
    os.makedirs(an)
    os.makedirs(os.path.join(heim, 'verteiler'))
    os.makedirs(os.path.join(heim, 'treiber', 'd2'))
    json.dump({'version': 1, 'eintraege': dict((r_, {'gruppe': 'rolle', 'domain': [d_], 'text': r_}) for r_, d_ in (('d2.modus', 'select'), ('d2.last_w', 'number'), ('d2.ladegrenze', 'number')))},
              open(os.path.join(an, 'katalog.json'), 'w'))
    json.dump({'version': 1, 'zuordnung': {'d2.modus': 'select.j_m', 'd2.last_w': 'number.j_w', 'd2.ladegrenze': 'number.j_g'}}, open(os.path.join(an, 'anlage.json'), 'w'))
    json.dump({'fassung': 1, 'stellwege': dict((x, {'scharf': True, 'bis': time.time() + 600, 'grund': 'T'}) for x in ('d2', 'hausakku', 'ladeziel'))}, open(sf, 'w'))
    ab = (SJ.jetzt() - datetime.timedelta(hours=1)).isoformat()
    json.dump({'stellwege': {'d2': {'zeilen': [{'ab': ab, 'bis': None, 'wort': 'entladen', 'grund': 'liefert ins Haus'}]}}}, open(os.path.join(heim, 'verteiler', 'absicht.json'), 'w'))
    alt_, t = NACHLESEN_S, None
    try:
        NACHLESEN_S = (0.05, 0.4)
        _HA_STAENDE[0].update({'number.j_w': {'state': '800.0', 'attributes': {'friendly_name': 'Leistung', 'unit_of_measurement': 'W'}}, 'select.j_m': 'Prioritize power storage', 'number.j_g': 'unavailable'})
        t = Tor(ha_url, zug, an, sf, kd, 0, geraete_heim=heim)
        threading.Thread(target=t.server.serve_forever, daemon=True).start()

        def post(pfad, d):
            n0, b = len(ha_log), json.dumps(d).encode()
            a = _roh(t.port, ('POST /api/services/%s HTTP/1.1\r\nHost: x\r\nContent-Length: %d\r\n\r\n' % (pfad, len(b))).encode() + b)
            return _status(a), len(ha_log) - n0

        def zeilen():
            return SJ.lesen([os.path.join(kd, SJ.DATEI)])
        r_ = post('number/set_value', {'entity_id': 'number.j_w', 'value': 800})
        ck('STELLJOURNAL_V1: derselbe Wert noch einmal -> durch, aber kein Eintrag', r_ == (200, 1) and not zeilen(), (r_, zeilen()))
        r_ = post('number/set_value', {'entity_id': 'number.j_w', 'value': 400})
        time.sleep(0.15)
        _HA_STAENDE[0]['number.j_w'] = {'state': '400.0', 'attributes': {}}
        time.sleep(0.8)
        z = zeilen()
        ck('STELLJOURNAL_V1: 800 -> 400 steht mit Entity, vorher, gesetzt, Name, Einheit, Grund und dem nachgelesenen Wert da', r_ == (200, 1) and len(z) == 1 and (
            z[0]['ziel'], z[0]['vorher'], z[0]['gesetzt'], z[0]['name'], z[0]['einheit'], z[0]['grund'], z[0].get('gelesen'), z[0]['ok'], z[0]['feld']) == (
            'number.j_w', '800.0', 400, 'Leistung', 'W', 'liefert ins Haus', '400.0', True, 'd2.last_w'), z)
        ha_art[0] = '500'
        r_ = post('select/select_option', {'entity_id': 'select.j_m', 'option': 'Prioritize power supply'})
        ha_art[0] = 'ok'
        z = zeilen()
        ck('STELLJOURNAL_V1: gescheiterter Befehl steht als gescheitert da, ohne Nachlese', r_ == (500, 1) and len(z) == 2 and z[1]['ok'] is False and z[1]['fehler'] == 'HTTP 500' and 'gelesen' not in z[1], z)
        r_ = [post('number/set_value', {'entity_id': 'number.j_g', 'value': 90}) for _ in range(2)]
        z = zeilen()
        ck('STELLJOURNAL_V1: vorher nicht lesbar -> einmal ein Eintrag (vorher unbekannt), derselbe Wert danach nicht noch einmal', r_ == [(200, 1)] * 2 and len(z) == 3 and z[2]['vorher'] is None, z)
        json.dump({'bis': (SJ.jetzt() + datetime.timedelta(minutes=5)).isoformat()}, open(os.path.join(heim, 'treiber', 'd2', 'test.json'), 'w'))
        post('number/set_value', {'entity_id': 'number.j_w', 'value': 400})
        z = zeilen()
        ck('STELLJOURNAL_V1: waehrend eines Schalt-Tests als Test, auch ohne neuen Wert', len(z) == 4 and z[3].get('test') is True and not any(x.get('test') for x in z[:3]), z[-1:])
        os.remove(os.path.join(heim, 'treiber', 'd2', 'test.json'))
        t.journal = SJ.Journal(os.path.join(td, 'gibt_es_nicht'))
        r_ = post('number/set_value', {'entity_id': 'number.j_w', 'value': 300})
        t.sj = None
        ck('STELLJOURNAL_V1: Journal kaputt -> der Befehl geht trotzdem durch', r_ == (200, 1) and post('number/set_value', {'entity_id': 'number.j_w', 'value': 200}) == (200, 1), r_)
        t._journal_bauen()
        n = len(zeilen())
        for e_, d_ in (('script.j_start', 'turn_on'), ('switch.j_s', 'turn_on')) * 3:
            t.journal_nach('ding_j', {'dienst': d_, 'geraet': 'j'}, e_, {}, {}, 200)
        z = [x['ziel'] for x in zeilen()[n:]]
        ck('STELLJOURNAL_V1: davor nie lesbar -> jeder Start ueber ein Skript steht da, ein Schalter nur einmal', sorted(z) == ['script.j_start'] * 3 + ['switch.j_s'], z)
        n = len(zeilen())
        for e_, d_ in (('button.j_starten', 'press'), ('script.j_starten', 'turn_on')) * 2:   # START_KNOPF_JOURNAL_V1
            t.journal_nach('ding_j', {'dienst': d_, 'geraet': 'j', 'kontakt': 'start', 'teil': 'start', 'feld': None}, e_, {}, {'wert': '2026-01-01T10:00:00+00:00', 'name': 'J'}, 200)
        time.sleep(0.2)
        z = zeilen()[n:]
        ck('START_KNOPF_JOURNAL_V1: jeder Druck steht da, ohne Wert davor, ohne Nachlesen', [(x['ziel'], x['feld'], x['vorher'], x['gesetzt'], x['ok'], 'gelesen' in x) for x in z]
           == [(e_, 'start', None, None, True, False) for e_ in ('button.j_starten', 'script.j_starten') * 2], z)
        ck('STELLJOURNAL_V1: Helfer, Zeugen und Zaehler sind keine Stellung', [t.journal_glied(sw_, g_) for sw_, g_ in (
            ('ladeziel', {'dienst': 'set_value', 'feld': 'value'}), ('d2', {'dienst': 'set_value'}), ('x', {'dienst': 'increment', 'geraet': 'wp'}), ('x', {'dienst': 'turn_on', 'geraet': 'wp'}), ('hausakku', {'dienst': 'set_value', 'geraet': 'akku', 'ablauf': True}))] == [False, True, False, True, False])
        n = len(zeilen())
        T, B, J_ = '/api/config/timeofuse', '/api/config/batteries', lambda d: json.dumps(d).encode()
        F = lambda *a: {'timeofuse': [{'Active': True, 'Power': a[1], 'ScheduleType': a[0], 'TimeTable': {'Start': a[2], 'End': a[3]}}]}
        gut = J_({'writeFailure': [], 'writeSuccess': ['timeofuse']})
        t.journal_gen24('GET', T, None, 200, J_({'timeofuse': []}))
        t.journal_gen24('GET', B, None, 200, J_({'BAT_M0_SOC_MAX': 70, 'BAT_M0_SOC_MIN': 7}))
        t.journal_gen24('POST', T, F('DISCHARGE_MAX', 0, '05:52', '07:52'), 200, gut)
        t.journal_gen24('GET', T, None, 200, J_(F('DISCHARGE_MAX', 0, '05:52', '07:52')))
        t.journal_gen24('POST', T, F('DISCHARGE_MAX', 0, '05:52', '07:52'), 200, gut)
        t.journal_gen24('POST', B, {'BAT_M0_SOC_MAX': 100, 'BAT_M0_SOC_MIN': 7}, 200, J_({'writeFailure': ['BAT_M0_SOC_MAX'], 'writeSuccess': []}))
        t.journal_gen24('POST', B, {'BAT_M0_SOC_MAX': 90, 'BAT_M0_SOC_MIN': 9}, 200, J_({'writeFailure': ['BAT_M0_SOC_MAX'], 'writeSuccess': ['BAT_M0_SOC_MIN']}))
        z = zeilen()[n:]
        ck('STELLJOURNAL_V1: Wechselrichter -- Fenster mit vorher und nachgelesen, dasselbe Fenster nicht noch einmal, abgelehnte Ladegrenze als gescheitert', [
            (x['sw'], x['weg'], x['ziel'], x['vorher'], x['gesetzt'], x.get('gelesen'), x['ok']) for x in z] == [
            ('hausakku', 'wechselrichter', 'timeofuse', [], [['DISCHARGE_MAX', 0.0, '05:52', '07:52']], [['DISCHARGE_MAX', 0.0, '05:52', '07:52']], True),
            ('ladeziel', 'wechselrichter', 'BAT_M0_SOC_MAX', 70, 100, None, False), ('ladeziel', 'wechselrichter', 'BAT_M0_SOC_MAX', 70, 90, None, False),
            ('ladeziel', 'wechselrichter', 'BAT_M0_SOC_MIN', 7, 9, None, True)], z)
        ck('STELLJOURNAL_V1: Solltemperatur ohne Attribut ist unbekannt, nie die Betriebsart', t._journal_wert({'state': 'heat', 'attributes': {}}, 'temperature')['wert'] is None and t._journal_wert(
            {'state': 'eco', 'attributes': {}}, 'operation_mode')['wert'] == 'eco')
        st_ = t.journal_stand
        t.journal_stand = lambda *a: time.sleep(3) or {'wert': 1}
        t0_ = time.time()
        r_ = post('number/set_value', {'entity_id': 'number.j_w', 'value': 150})
        ck('STELLJOURNAL_V1: HA liest langsam -> der Befehl wartet hoechstens WARTEN_VORHER', r_ == (200, 1) and time.time() - t0_ < 2.0 and zeilen()[-1]['vorher'] is None, time.time() - t0_)

        def entschaerft(*a):
            json.dump({'fassung': 1, 'stellwege': {}}, open(sf, 'w'))
            return {'wert': 1}
        t.journal_stand, alt_s = entschaerft, open(sf).read()
        r_ = post('number/set_value', {'entity_id': 'number.j_w', 'value': 160})
        open(sf, 'w').write(alt_s)
        t.journal_stand = st_
        ck('STELLJOURNAL_V1: waehrend des Lesens entschaerft -> kein Befehl', r_ == (403, 0), r_)
        t.journal_nach('d2', t.glied_zu('number', 'set_value', 'number.j_w')[1], 'number.j_w', {'value': 170}, {'wert': 160}, 200, plan=False)
        ck('STELLJOURNAL_V1: ein Rueckzug nennt keinen Grund aus dem Plan', zeilen()[-1]['gesetzt'] == 170 and not zeilen()[-1]['grund'] and not zeilen()[-1]['wort'], zeilen()[-1])
        ck('STELLJOURNAL_V1: kein Zugang im Journal', zug not in open(os.path.join(kd, SJ.DATEI)).read())
    finally:
        NACHLESEN_S = alt_
        if t is not None:
            t.server.shutdown()
            t.server.server_close()


def selbsttest_wp(ck, td, ha_url, zug, ha_log):   # GRIFF_SOLL_TOR_V1 (V10)
    """die Waermepumpe ueber Griffe am Stellweg sg_ready (Steller ha_profil): climate.set_temperature mit temperature; scharf nur mit gelesener und
    gemerkter Soll-Temperatur davor (Attribut), ein fester Wert des Griffs oder plus (frei im Bereich); ohne scharf nur der Grundwert."""
    an = os.path.join(td, 'anlage_wp')
    heim = os.path.join(td, 'heim_wp')
    os.makedirs(an)
    os.makedirs(os.path.join(heim, 'treiber', 'sg_ready'))
    json.dump({'version': 1, 'eintraege': {}}, open(os.path.join(an, 'katalog.json'), 'w'))
    G = {'fassung': 'GERAET_V1', 'name': 'Waermepumpe', 'stellweg': 'sg_ready', 'ha_regel': [],
         'schalten': {'art': 'wp', 'griffe': {'anheben': [{'entity': 'climate.t_wp', 'plus': 3}, {'entity': 'water_heater.t_ww', 'wert': 55}],
                                                'sperren': [{'entity': 'climate.t_wp', 'wert': 'off'}, {'entity': 'water_heater.t_ww', 'wert': 'off'}]},
                      'bereiche': {'climate.t_wp': [10, 30], 'water_heater.t_ww': [40, 60]}}}
    json.dump({'version': 1, 'dinge': [{'id': 'wp', 'geraet': G}], 'stellwege': {'sg_ready': 'ha_profil'}}, open(os.path.join(an, 'anlage.json'), 'w'))
    sf = os.path.join(td, 'scharf_wp.json')
    json.dump({'fassung': 1, 'stellwege': {}}, open(sf, 'w'))
    kd = os.path.join(td, 'kanal_wp')
    _GERAETE_ANLAGE[0] = _AnlageAttrappe(an)
    t = None
    try:
        t = Tor(ha_url, zug, an, sf, kd, 0, geraete_heim=heim)
        threading.Thread(target=t.server.serve_forever, daemon=True).start()
        gl = t.glieder_frisch().get('sg_ready') or []
        ck('GRIFF_SOLL_TOR_V1: Glieder am Stellweg sg_ready: climate/water_heater set_temperature, keine Sperre',
           sorted((g['entity_id'], g['dienst'], g['feld']) for g in gl) == [('climate.t_wp', 'set_hvac_mode', 'hvac_mode'), ('climate.t_wp', 'set_temperature', 'temperature'),
                                                                           ('water_heater.t_ww', 'set_operation_mode', 'operation_mode'), ('water_heater.t_ww', 'set_temperature', 'temperature')] and not any(g['grund'] for g in gl), gl)

        def post(pfad, d):
            n0 = len(ha_log)
            b = json.dumps(d).encode()
            a = _roh(t.port, ('POST %s HTTP/1.1\r\nHost: x\r\nContent-Length: %d\r\n\r\n' % (pfad, len(b))).encode() + b)
            return _status(a), ha_log[n0:]
        CT, WT = '/api/services/climate/set_temperature', '/api/services/water_heater/set_temperature'
        _HA_STAENDE[0].update({'climate.t_wp': {'state': 'heat', 'attributes': {'temperature': 21}},
                               'water_heater.t_ww': {'state': 'heat_pump', 'attributes': {'temperature': 48}}})
        st, neu = post(CT, {'entity_id': 'climate.t_wp', 'temperature': 24})
        ck('GRIFF_SOLL_TOR_V1: ohne scharf, ohne Grundwert -> 403', st == 403 and not neu, st)
        json.dump({'fassung': 1, 'stellwege': {'sg_ready': {'scharf': True, 'bis': time.time() + 600, 'grund': 'Test'}}}, open(sf, 'w'))
        r_ = [post(CT, {'entity_id': 'climate.t_wp', 'temperature': 24})[0], post(WT, {'entity_id': 'water_heater.t_ww', 'temperature': 55})[0],
              post(WT, {'entity_id': 'water_heater.t_ww', 'temperature': 57})[0], post(CT, {'entity_id': 'climate.t_wp', 'temperature': 31})[0],
              post(CT, {'entity_id': 'climate.t_wp', 'value': 24})[0]]
        V_ = vorher_lesen(os.path.join(kd, VORHER_DATEI))
        ck('GRIFF_SOLL_TOR_V1: scharf -- plus frei (24) und fester Wert (55) durch, Soll davor gemerkt (21, 48); 57 kein Wert, 31 ausserhalb, value statt temperature 403',
           r_ == [200, 200, 403, 403, 403] and [e_['wert'] for e_ in V_['werte'].get('climate.t_wp', [])] == [21.0]
           and [e_['wert'] for e_ in V_['werte'].get('water_heater.t_ww', [])] == [48.0], (r_, V_))
        _HA_STAENDE[0]['climate.t_wp'] = {'state': 'unavailable', 'attributes': {'temperature': 21}}
        st, neu = post(CT, {'entity_id': 'climate.t_wp', 'temperature': 24})
        ck('GRIFF_SOLL_TOR_V1: scharf, Geraet unavailable -> Soll davor unlesbar -> 403', st == 403 and not neu, st)
        _HA_STAENDE[0]['climate.t_wp'] = {'state': 'heat', 'attributes': {'temperature': 24}}
        json.dump({'fassung': 1, 'stellwege': {}}, open(sf, 'w'))
        json.dump({'fassung': 'AKKU_BASIS_V1', 'basis': {'climate.t_wp': 21, 'water_heater.t_ww': 48}},
                  open(os.path.join(heim, 'treiber', 'sg_ready', AKKU_BASIS_DATEI), 'w'))
        r_ = [post(CT, {'entity_id': 'climate.t_wp', 'temperature': 21})[0], post(CT, {'entity_id': 'climate.t_wp', 'temperature': 24})[0],
              post(WT, {'entity_id': 'water_heater.t_ww', 'temperature': 48})[0]]
        ck('GRIFF_SOLL_TOR_V1: ohne scharf nur zurueck auf den Grundwert (21, 48), 24 -> 403', r_ == [200, 403, 200], r_)
        # GRIFF_MODUS_V1: die Betriebsart geht denselben Weg wie eine Auswahl, ihr Grundwert steht unter entity@modus
        CM, WM = '/api/services/climate/set_hvac_mode', '/api/services/water_heater/set_operation_mode'
        r_ = [post(CM, {'entity_id': 'climate.t_wp', 'hvac_mode': 'off'})[0]]
        json.dump({'fassung': 1, 'stellwege': {'sg_ready': {'scharf': True, 'bis': time.time() + 600, 'grund': 'Test'}}}, open(sf, 'w'))
        r_ += [post(CM, {'entity_id': 'climate.t_wp', 'hvac_mode': 'off'})[0], post(WM, {'entity_id': 'water_heater.t_ww', 'operation_mode': 'off'})[0],
               post(CM, {'entity_id': 'climate.t_wp', 'hvac_mode': 'cool'})[0], post(CM, {'entity_id': 'climate.t_wp', 'hvac_mode': 'o\nf'})[0]]
        V_ = vorher_lesen(os.path.join(kd, VORHER_DATEI))
        ck('GRIFF_MODUS_V1: ohne scharf 403; scharf aus durch, Betriebsart davor gemerkt; andere Betriebsart und Steuerzeichen 403', r_ == [403, 200, 200, 403, 403]
           and [[e_['wert'] for e_ in V_['texte'].get(x_, [])] for x_ in ('climate.t_wp', 'water_heater.t_ww')] == [['heat'], ['heat_pump']], (r_, V_))
        json.dump({'fassung': 1, 'stellwege': {}}, open(sf, 'w'))
        r_ = [post(CM, {'entity_id': 'climate.t_wp', 'hvac_mode': 'heat'})[0]]
        json.dump({'fassung': 'AKKU_BASIS_V1', 'basis': {'climate.t_wp': 21, 'climate.t_wp@modus': 'heat', 'water_heater.t_ww@modus': 'heat_pump'}},
                  open(os.path.join(heim, 'treiber', 'sg_ready', AKKU_BASIS_DATEI), 'w'))
        r_ += [post(CM, {'entity_id': 'climate.t_wp', 'hvac_mode': 'heat'})[0], post(WM, {'entity_id': 'water_heater.t_ww', 'operation_mode': 'heat_pump'})[0],
               post(CM, {'entity_id': 'climate.t_wp', 'hvac_mode': 'off'})[0]]
        ck('GRIFF_MODUS_V1: ohne scharf nur zurueck auf die gemerkte Betriebsart (entity@modus), ohne Ablage 403, aus 403', r_ == [403, 200, 200, 403], r_)
        json.dump({'fassung': 'AKKU_BASIS_V1', 'basis': {'climate.t_wp': 21, 'climate.t_wp@modus': 'heat'}}, open(os.path.join(heim, 'treiber', 'sg_ready', AKKU_BASIS_DATEI), 'w'))
        r_ = [post(CT, {'entity_id': 'climate.t_wp', 'temperature': 21})[0] for _i in range(3)] + [post(CM, {'entity_id': 'climate.t_wp', 'hvac_mode': 'heat'})[0]]
        ck('GRIFF_MODUS_V1: die Rueckzuege der Soll-Temperatur zaehlen nicht gegen die der Betriebsart', r_[2:] == [403, 200], r_)
    finally:
        _GERAETE_ANLAGE[0] = None
        if t is not None:
            t.server.shutdown()


def selbsttest_akku(ck, td, ha_url, zug, ha_log):   # AKKU_TOR_V1 (V9)
    """ein Hausakku ueber HA-Entities am Stellweg hausakku (Steller ha_profil): Glieder je Entity; scharf nur mit gelesenem und gemerktem Vorher-Wert;
    ohne scharf nur auf den Grundwert aus akku_basis.json, der vor einem scharfen Dienst des Tors stand, hoechstens 3 je Stunde."""
    global AKKU_TOR
    an = os.path.join(td, 'anlage_akku')
    heim = os.path.join(td, 'heim_akku')
    os.makedirs(an)
    os.makedirs(os.path.join(heim, 'treiber', 'hausakku'))
    json.dump({'version': 1, 'eintraege': {}}, open(os.path.join(an, 'katalog.json'), 'w'))
    G = {'fassung': 'GERAET_V1', 'name': 'Hausakku', 'stellweg': 'hausakku', 'ha_regel': [],
         'schalten': {'art': 'akku', 'griffe': {'halten': [{'entity': 'number.t_entladen', 'wert': 0}, {'entity': 'select.t_modus', 'wert': 'hold'}],
                                                'nicht_laden': [{'entity': 'switch.t_laden', 'wert': 'off'}, {'entity': 'button.t_neu', 'wert': 'press'}]},
                      'bereiche': {'number.t_entladen': [0, 10000]}}}
    json.dump({'version': 1, 'dinge': [{'id': 'akku', 'geraet': G}], 'stellwege': {'hausakku': 'ha_profil'}}, open(os.path.join(an, 'anlage.json'), 'w'))
    sf = os.path.join(td, 'scharf_akku.json')
    json.dump({'fassung': 1, 'stellwege': {}}, open(sf, 'w'))
    kd = os.path.join(td, 'kanal_akku')
    _GERAETE_ANLAGE[0] = _AnlageAttrappe(an)
    t = None
    try:
        t = Tor(ha_url, zug, an, sf, kd, 0, geraete_heim=heim)
        threading.Thread(target=t.server.serve_forever, daemon=True).start()
        gl = t.glieder_frisch().get('hausakku') or []
        ck('AKKU_TOR_V1: Glieder am Stellweg hausakku je Entity (Zahl, Auswahl, Schalter an+aus), keine Sperre',
           sorted((g['entity_id'], g['dienst']) for g in gl) == [('button.t_neu', 'press'), ('number.t_entladen', 'set_value'), ('select.t_modus', 'select_option'),
                                                                ('switch.t_laden', 'turn_off'), ('switch.t_laden', 'turn_on')] and not any(g['grund'] for g in gl), gl)

        def post(pfad, d):
            n0 = len(ha_log)
            b = json.dumps(d).encode()
            a = _roh(t.port, ('POST %s HTTP/1.1\r\nHost: x\r\nContent-Length: %d\r\n\r\n' % (pfad, len(b))).encode() + b)
            return _status(a), ha_log[n0:]
        NV, SO, AUS, EIN = '/api/services/number/set_value', '/api/services/select/select_option', '/api/services/switch/turn_off', '/api/services/switch/turn_on'
        st, neu = post(NV, {'entity_id': 'number.t_entladen', 'value': 0})
        ck('AKKU_TOR_V1: ohne scharf, ohne Grundwert -> set_value 403', st == 403 and not neu, st)
        _HA_STAENDE[0].update({'number.t_entladen': '5000', 'select.t_modus': 'auto', 'switch.t_laden': 'on'})
        json.dump({'fassung': 1, 'stellwege': {'hausakku': {'scharf': True, 'bis': time.time() + 600, 'grund': 'Test'}}}, open(sf, 'w'))
        st, neu = post(NV, {'entity_id': 'number.t_entladen', 'value': 20000})
        ck('AKKU_TOR_V1: scharf, Wert ausserhalb schalten.bereiche -> 403', st == 403 and not neu, st)
        r_ = [post(NV, {'entity_id': 'number.t_entladen', 'value': 0})[0], post(SO, {'entity_id': 'select.t_modus', 'option': 'hold'})[0],
              post(AUS, {'entity_id': 'switch.t_laden'})[0]]
        V_ = vorher_lesen(os.path.join(kd, VORHER_DATEI))
        ck('AKKU_TOR_V1: scharf -> durch, das Tor merkt den Wert davor (Zahl 5000, Option auto, Schalter on)', r_ == [200, 200, 200]
           and [e_['wert'] for e_ in V_['werte'].get('number.t_entladen', [])] == [5000.0]
           and [e_['wert'] for e_ in V_['texte'].get('select.t_modus', [])] == ['auto'] and [e_['wert'] for e_ in V_['texte'].get('switch.t_laden', [])] == ['on'], (r_, V_))
        st, neu = post(SO, {'entity_id': 'select.t_modus', 'option': 'a\nb'})
        ck('AKKU_TOR_V1: Option mit Steuerzeichen -> 403', st == 403 and not neu, st)
        t.ha_text = lambda e_: None
        try:
            st, neu = post(SO, {'entity_id': 'select.t_modus', 'option': 'hold'})
        finally:
            del t.ha_text
        ck('AKKU_TOR_V1: scharf, Zustand davor unlesbar -> 403, nichts an HA', st == 403 and not neu, st)
        json.dump({'fassung': 1, 'stellwege': {}}, open(sf, 'w'))
        st, neu = post(SO, {'entity_id': 'select.t_modus', 'option': 'auto'})
        ck('AKKU_TOR_V1: ohne scharf, akku_basis.json fehlt -> 403', st == 403 and not neu, st)
        json.dump({'fassung': 'AKKU_BASIS_V1', 'basis': {'number.t_entladen': 5000, 'select.t_modus': 'auto', 'switch.t_laden': 'on'}},
                  open(os.path.join(heim, 'treiber', 'hausakku', AKKU_BASIS_DATEI), 'w'))
        r_ = [post(NV, {'entity_id': 'number.t_entladen', 'value': 5000})[0], post(SO, {'entity_id': 'select.t_modus', 'option': 'auto'})[0],
              post(EIN, {'entity_id': 'switch.t_laden'})[0]]
        ck('AKKU_TOR_V1: ohne scharf zurueck auf den Grundwert (Zahl, Option, Schalter) -> durch', r_ == [200, 200, 200], r_)
        r_ = [post(NV, {'entity_id': 'number.t_entladen', 'value': 0})[0], post(SO, {'entity_id': 'select.t_modus', 'option': 'hold'})[0],
              post(AUS, {'entity_id': 'switch.t_laden'})[0]]
        ck('AKKU_TOR_V1: ohne scharf ein anderer Wert als der Grundwert -> 403', r_ == [403, 403, 403], r_)
        ub_ = tempfile.mkdtemp(prefix='wort_'); os.makedirs(os.path.join(ub_, 'treiber', 'hausakku'))   # WORT_UMLAUT_V1: ein Grundwert mit Umlaut ist lesbar, einer mit Steuerzeichen nicht
        json.dump({'fassung': 'AKKU_BASIS_V1', 'basis': {'select.a': _UM, 'select.b': 'a\nb'}}, open(os.path.join(ub_, 'treiber', 'hausakku', AKKU_BASIS_DATEI), 'w'))
        ck('WORT_UMLAUT_V1: Grundwert mit Umlaut -> der Rueckweg kennt ihn', akku_basis_lesen(ub_, 'hausakku', 'select.a') == (_UM, None) and akku_basis_lesen(ub_, 'hausakku', 'select.b')[0] is None)
        _HA_STAENDE[0].update({'number.t_entladen': '6000', 'select.t_modus': 'eco'})
        json.dump({'fassung': 1, 'stellwege': {'hausakku': {'scharf': True, 'bis': time.time() + 600, 'grund': 'Test'}}}, open(sf, 'w'))
        r_ = [post(NV, {'entity_id': 'number.t_entladen', 'value': 0})[0], post(SO, {'entity_id': 'select.t_modus', 'option': 'hold'})[0]]
        json.dump({'fassung': 1, 'stellwege': {}}, open(sf, 'w'))
        r_ += [post(NV, {'entity_id': 'number.t_entladen', 'value': 6000})[0], post(SO, {'entity_id': 'select.t_modus', 'option': 'eco'})[0]]
        ck('AKKU_TOR_V1: ohne scharf ein gemerkter Vorher-Wert, der nicht der Grundwert ist -> 403', r_ == [200, 200, 403, 403], r_)
        json.dump({'fassung': 'AKKU_BASIS_V1', 'basis': {'number.t_entladen': 7000, 'select.t_modus': 'force_charge', 'switch.t_laden': 'on'}},
                  open(os.path.join(heim, 'treiber', 'hausakku', AKKU_BASIS_DATEI), 'w'))
        r_ = [post(NV, {'entity_id': 'number.t_entladen', 'value': 7000})[0], post(SO, {'entity_id': 'select.t_modus', 'option': 'force_charge'})[0]]
        ck('AKKU_TOR_V1: Grundwert in der Ablage, der vor keinem scharfen Dienst stand -> 403 (die Kette allein oeffnet nichts)', r_ == [403, 403], r_)
        json.dump({'fassung': 'AKKU_BASIS_V1', 'basis': {'number.t_entladen': 5000, 'select.t_modus': 'auto', 'switch.t_laden': 'on'}},
                  open(os.path.join(heim, 'treiber', 'hausakku', AKKU_BASIS_DATEI), 'w'))
        r_ = [post(SO, {'entity_id': 'select.t_modus', 'option': 'auto'})[0] for _i in range(3)]
        ck('AKKU_TOR_V1: hoechstens 3 Rueckzuege je Stunde und Entity (2 weitere, dann 403)', r_ == [200, 200, 403], r_)
        # GRUNDWERT_BLEIBT_V1 (Zweitpruefer Paket 45): eine Zahl, die jede Minute folgt, und eine Auswahl, die lange wechselt, verdraengen den Grundwert nicht
        p_ = os.path.join(kd, VORHER_DATEI)
        for tage_ in (0, 9):
            V_ = vorher_lesen(p_)
            V_.update(werte={}, texte={}, rueckzug={})
            vorher_schreiben(p_, V_)
            json.dump({'fassung': 1, 'stellwege': {'hausakku': {'scharf': True, 'bis': time.time() + 600, 'grund': 'Test'}}}, open(sf, 'w'))
            for i_ in range(26):
                _HA_STAENDE[0].update({'number.t_entladen': '5000' if i_ == 0 else str(100 + 10 * i_), 'select.t_modus': 'auto' if i_ == 0 else 'm%d' % i_})
                post(NV, {'entity_id': 'number.t_entladen', 'value': 0})
                post(SO, {'entity_id': 'select.t_modus', 'option': 'hold'})
                if i_ == 0 and tage_:
                    V_ = vorher_lesen(p_)
                    V_['werte']['number.t_entladen'][0]['um'] -= tage_ * 86400
                    V_['texte']['select.t_modus'][0]['um'] -= tage_ * 86400
                    vorher_schreiben(p_, V_)
            json.dump({'fassung': 1, 'stellwege': {}}, open(sf, 'w'))
            V_ = vorher_lesen(p_)
            r_ = [len(V_['werte']['number.t_entladen']), len(V_['texte']['select.t_modus']), post(NV, {'entity_id': 'number.t_entladen', 'value': 5000})[0],
                  post(SO, {'entity_id': 'select.t_modus', 'option': 'auto'})[0], post(NV, {'entity_id': 'number.t_entladen', 'value': 350})[0]]
            ck('GRUNDWERT_BLEIBT_V1: nach 26 Werten (Eingriff seit %d Tagen) und ohne Freigabe geht es auf den Grundwert, sonst nirgendwohin' % tage_,
               r_ == [VORHER_MAX, VORHER_MAX, 200, 200, 403], r_)
        # GRUNDWERT_BLEIBT_V1 (Zweitpruefer 6 C3): die Uhr springt zurueck, der Rueckweg scheitert tagelang, der Eingriff stand schon vor dem Umstieg
        def merk_(alter_tage, marke, rueck=None):
            j_ = time.time()
            e_ = lambda w_: [dict({'wert': w_, 'um': j_ - alter_tage * 86400}, **({'grund': True} if marke else {})), {'wert': 'x' if w_ == 'auto' else 777.0, 'um': j_ - 3600}]
            vorher_schreiben(p_, {'werte': {'number.t_entladen': e_(5000.0)}, 'texte': {'select.t_modus': e_('auto')},
                                  'rueckzug': {} if rueck is None else {'number.t_entladen': [j_ - rueck * 86400], 'select.t_modus': [j_ - rueck * 86400]}})
        marke_ = lambda: [any(e_.get('grund') for e_ in L_) for L_ in (vorher_lesen(p_)['werte']['number.t_entladen'], vorher_lesen(p_)['texte']['select.t_modus'])]
        beide_ = lambda: [post(NV, {'entity_id': 'number.t_entladen', 'value': 5000})[0], post(SO, {'entity_id': 'select.t_modus', 'option': 'auto'})[0]]
        merk_(-3, True)   # gemerkt, als die Uhr drei Tage vorging
        json.dump({'fassung': 1, 'stellwege': {'hausakku': {'scharf': True, 'bis': time.time() + 600, 'grund': 'Test'}}}, open(sf, 'w'))
        _HA_STAENDE[0].update({'number.t_entladen': '800', 'select.t_modus': 'eco'})
        r_ = [post(NV, {'entity_id': 'number.t_entladen', 'value': 0})[0], post(SO, {'entity_id': 'select.t_modus', 'option': 'hold'})[0]]
        json.dump({'fassung': 1, 'stellwege': {}}, open(sf, 'w'))
        ck('GRUNDWERT_BLEIBT_V1: springt die Uhr zurueck und geht dann ein scharfer Dienst hinaus, bleibt der Grundwert gemerkt', r_ + beide_() == [200] * 4, r_)
        merk_(9, True)
        echt_, r_ = t.weiter, []
        for antwort_ in ((500, b'{}'), None):
            t.weiter = lambda p__, d__, a_=antwort_: a_ if a_ else 1 / 0
            r_ += beide_()
        t.weiter = echt_
        r_ += marke_()
        V_ = vorher_lesen(p_)
        V_['rueckzug'] = {}
        vorher_schreiben(p_, V_)
        r_ += beide_() + marke_()
        ck('GRUNDWERT_BLEIBT_V1: die Marke faellt erst, wenn Home Assistant den Rueckweg angenommen hat', r_ == [500, 500, 502, 502, True, True, 200, 200, False, False], r_)
        r_ = []
        for alter_, rueck_ in ((9, None), (9, 8), (9, 10)):   # nie zurueckgestellt; danach zurueckgestellt; zurueckgestellt, dann neu eingegriffen
            merk_(alter_, False, rueck_)
            r_ += beide_()
            t.marken_start()
            r_ += beide_() + [post(NV, {'entity_id': 'number.t_entladen', 'value': 777})[0]]
        ck('GRUNDWERT_BLEIBT_V1: ein Eingriff von vor dem Umstieg (ohne Marke, neun Tage alt) kommt nach dem Start des Tors zurueck, ein schon beendeter nicht',
           r_ == [403, 403, 200, 200, 403, 403, 403, 403, 403, 403, 403, 403, 200, 200, 403], r_)
        merk_(9, False)
        t3_ = Tor(ha_url, zug, an, sf, kd, 0, geraete_heim=heim)
        t3_.server.server_close()
        ck('GRUNDWERT_BLEIBT_V1: der Start des Tors traegt die Marke nach', marke_() == [True, True], marke_())
        V_ = vorher_lesen(p_)
        V_['rueckzug'] = {}
        vorher_schreiben(p_, V_)
        # KNOPF_V1: der Knopf hat keinen Zustand davor; ohne scharf hoechstens 3 je Stunde (der Rueckzug der Zahlen braucht ihn)
        r_ = [post('/api/services/button/press', {'entity_id': 'button.t_neu'})[0] for _i in range(4)] + [post('/api/services/button/press', {'entity_id': 'button.t_fremd'})[0]]
        ck('KNOPF_V1: ohne scharf 3 Druecke je Stunde fuer den Rueckzug, der vierte und ein fremder Knopf 403', r_ == [200, 200, 200, 403, 403], r_)
        json.dump({'fassung': 1, 'stellwege': {'hausakku': {'scharf': True, 'bis': time.time() + 600, 'grund': 'Test'}}}, open(sf, 'w'))
        r_ = [post('/api/services/button/press', {'entity_id': 'button.t_neu'})[0] for _i in range(4)]
        ck('KNOPF_V1: scharf durch, ohne Zustand davor', r_ == [200] * 4, r_)
        # AKKU_WERTE_V1 (Zweitpruefer 3): scharf nur Werte der Griffe oder der Grundwert
        json.dump({'fassung': 1, 'stellwege': {'hausakku': {'scharf': True, 'bis': time.time() + 600, 'grund': 'Test'}}}, open(sf, 'w'))
        r_ = [post(NV, {'entity_id': 'number.t_entladen', 'value': 3000})[0], post(SO, {'entity_id': 'select.t_modus', 'option': 'force_charge'})[0],
              post(SO, {'entity_id': 'select.t_modus', 'option': 'auto'})[0], post(NV, {'entity_id': 'number.t_entladen', 'value': 5000})[0]]
        ck('AKKU_WERTE_V1: scharf -- Zahl ohne $w und fremde Option 403, Grundwert (auto, 5000) durch', r_ == [403, 403, 200, 200], r_)
        AKKU_WERTE_ = globals()['AKKU_WERTE']
        globals()['AKKU_WERTE'] = False
        try:
            r_ = [post(SO, {'entity_id': 'select.t_modus', 'option': 'force_charge'})[0]]
        finally:
            globals()['AKKU_WERTE'] = AKKU_WERTE_
        ck('AKKU_WERTE_V1 Schalter aus: jede Option durch (Rueckweg)', r_ == [200], r_)
        json.dump({'fassung': 1, 'stellwege': {}}, open(sf, 'w'))
        V_ = vorher_lesen(os.path.join(kd, VORHER_DATEI))
        V_['rueckzug'] = {}
        vorher_schreiben(os.path.join(kd, VORHER_DATEI), V_)
        AKKU_TOR = False
        try:
            t._stand = None
            gl2 = t.glieder_frisch().get('hausakku')
            st, neu = post(SO, {'entity_id': 'select.t_modus', 'option': 'auto'})
        finally:
            AKKU_TOR = True
            t._stand = None
        ck('AKKU_TOR_V1 Schalter aus: kein Glied am Stellweg hausakku, Dienst 403', not gl2 and st == 403 and not neu, (gl2, st))
    finally:
        _GERAETE_ANLAGE[0] = None
        if t is not None:
            t.server.shutdown()
            t.server.server_close()


class _AnlageProfil(_AnlageAttrappe):
    """PROFIL_TOR_V1 (Selbsttest): dazu profil(id) -> das aufgeloeste Profil (basis/geraete_tabelle.py _profil_fall) fuer die WP."""
    def profil(self, i):
        from basis import geraete_tabelle as GT
        if i != 'waermepumpe':
            return None
        P = GT._profil_fall()   # dazu ein Lauf-Wort der Betriebsart (nicht Ruhe), damit der Rueckzug eines Worts beisst
        P['ein'].append({'dienst': 'select.select_option', 'entity': 'select.test_wpm_betriebsart', 'wert': 'manual', 'bei_fehler': 'weiter'})
        return P


def selbsttest_profil(ck, td, ha_url, zug, ha_log):
    """PROFIL_TOR_V1 (V6): die Glieder eines Geraets mit Profil -- nur die Dienste und Werte der Schritte, $fremd_aus nur AUS, Meldungen nie,
    scharf genau sg_ready; RUECKZUG_PROFIL_V1 ohne scharf nur turn_off und Ruhe-Werte (hoechstens 3 je Stunde), nie turn_on, nie Zaehler."""
    an = os.path.join(td, 'anlage_profil')
    os.makedirs(an)
    json.dump({'version': 1, 'eintraege': {}}, open(os.path.join(an, 'katalog.json'), 'w'))
    G_W = {'fassung': 'GERAET_V1', 'name': 'WP', 'stellweg': 'sg_ready', 'ha_regel': ['automation.p_wp'],
           'schalten': {'art': 'schalter', 'kontakte': [{'id': 'sg4', 'entity': 'switch.test_sg4'}], 'normal': 'aus', 'profil': 'p'},
           'ziel': {'art': 'speicher', 'regel': 'stiebel_wpm_sg4_v1', 'e': {'zaehler_heartbeat': 'counter.wp_hb'}}}   # ZAEHLER_HEARTBEAT_V1
    G_B = {'fassung': 'GERAET_V1', 'name': 'Bad', 'ha_regel': ['automation.p_bad'], 'schutz': {'fremd_aus': ['automation.p_wp']},
           'schalten': {'art': 'schalter', 'kontakte': [{'id': 'oben', 'entity': 'switch.test_bad_oben'}, {'id': 'unten', 'entity': 'switch.test_bad_unten'}], 'normal': 'aus', 'profil': None}}
    stufe = [0]

    def standort(stellwege, wp=G_W, bad=G_B):
        json.dump({'version': 1, 'dinge': [{'id': 'waermepumpe', 'geraet': wp}, {'id': 'bad', 'geraet': bad}], 'stellwege': stellwege}, open(os.path.join(an, 'anlage.json'), 'w'))
        stufe[0] += 1
        st_ = os.stat(os.path.join(an, 'anlage.json'))
        os.utime(os.path.join(an, 'anlage.json'), ns=(st_.st_atime_ns, st_.st_mtime_ns + stufe[0] * 10 ** 9))
    SW = {'sg_ready': 'ha_profil', 'ding_bad': 'ha_profil'}
    standort(SW)
    sf = os.path.join(td, 'scharf_p.json')

    def scharf(*sws):
        json.dump({'fassung': 1, 'stellwege': {s_: {'scharf': True, 'bis': time.time() + 600, 'grund': 'Test'} for s_ in sws}}, open(sf, 'w'))
    scharf('sg_ready')
    _GERAETE_ANLAGE[0] = _AnlageProfil(an)
    t = None
    try:
        t = Tor(ha_url, zug, an, sf, os.path.join(td, 'kanal_p'), 0)
        threading.Thread(target=t.server.serve_forever, daemon=True).start()

        def post(pfad, d):
            n0 = len(ha_log)
            b = json.dumps(d).encode()
            a = _roh(t.port, ('POST %s HTTP/1.1\r\nHost: x\r\nContent-Length: %d\r\n\r\n' % (pfad, len(b))).encode() + b)
            return _status(a), ha_log[n0:]

        def letzte():
            with open(os.path.join(td, 'kanal_p', 'schreibtor.jsonl'), encoding='ascii') as f:
                return json.loads(f.read().strip().splitlines()[-1])
        gl = t.glieder_frisch()
        ck('profil: Glieder der WP am Stellweg sg_ready (9 + Zaehler des Zweigs C), Bad behaelt seine vier', len(gl.get('sg_ready') or []) == 10 and len(gl.get('ding_bad') or []) == 4
           and all(g['entity_id'] for g in gl['sg_ready'] + gl['ding_bad']), [(g['entity_id'], g['grund']) for g in (gl.get('sg_ready') or [])][:3])
        for name, pfad, d in (('Kontakt an', '/api/services/switch/turn_on', {'entity_id': 'switch.test_sg4'}),
                              ('Kontakt aus', '/api/services/switch/turn_off', {'entity_id': 'switch.test_sg4'}),
                              ('Steigung 3 (Lauf)', '/api/services/number/set_value', {'entity_id': 'number.test_wpm_steigung', 'value': 3}),
                              ('Steigung 1.0 (Ruhe)', '/api/services/number/set_value', {'entity_id': 'number.test_wpm_steigung', 'value': 1.0}),
                              ('Komfort 30', '/api/services/number/set_value', {'entity_id': 'number.test_wpm_komfort', 'value': 30}),
                              ('Betriebsart program', '/api/services/select/select_option', {'entity_id': 'select.test_wpm_betriebsart', 'option': 'program'}),
                              ('Zaehler hart', '/api/services/counter/increment', {'entity_id': 'counter.test_wp_hart'}),
                              ('Zaehler weich', '/api/services/counter/increment', {'entity_id': 'counter.test_wp_weich'}),
                              ('Zaehler Zweig C (ziel.e.zaehler_heartbeat)', '/api/services/counter/increment', {'entity_id': 'counter.wp_hb'})):
            st, neu = post(pfad, d)
            ck('profil scharf: %s -> durch, Koerper genau' % name, st == 200 and len(neu) == 1 and json.loads(neu[0]['koerper']) == d and neu[0]['pfad'] == pfad, (st, neu))
        for name, pfad, d in (('Steigung 2 (kein Profilwert)', '/api/services/number/set_value', {'entity_id': 'number.test_wpm_steigung', 'value': 2}),
                              ('Steigung 30 (Wert einer anderen Entity)', '/api/services/number/set_value', {'entity_id': 'number.test_wpm_steigung', 'value': 30}),
                              ('Komfort 3', '/api/services/number/set_value', {'entity_id': 'number.test_wpm_komfort', 'value': 3}),
                              ('Steigung bool', '/api/services/number/set_value', {'entity_id': 'number.test_wpm_steigung', 'value': True}),
                              ('Steigung Text', '/api/services/number/set_value', {'entity_id': 'number.test_wpm_steigung', 'value': '3'}),
                              ('Steigung ohne Wert', '/api/services/number/set_value', {'entity_id': 'number.test_wpm_steigung'}),
                              ('Steigung per input_number', '/api/services/input_number/set_value', {'entity_id': 'number.test_wpm_steigung', 'value': 3}),
                              ('Betriebsart eco', '/api/services/select/select_option', {'entity_id': 'select.test_wpm_betriebsart', 'option': 'eco'}),
                              ('Betriebsart Zusatzfeld', '/api/services/select/select_option', {'entity_id': 'select.test_wpm_betriebsart', 'option': 'program', 'x': 1}),
                              ('Betriebsart als value', '/api/services/select/select_option', {'entity_id': 'select.test_wpm_betriebsart', 'value': 'program'}),
                              ('Zaehler mit Wert', '/api/services/counter/increment', {'entity_id': 'counter.test_wp_hart', 'value': 1}),
                              ('fremder Zaehler', '/api/services/counter/increment', {'entity_id': 'counter.anders'}),
                              ('Zaehler zuruecksetzen', '/api/services/counter/reset', {'entity_id': 'counter.test_wp_hart'}),
                              ('Kontakt toggle', '/api/services/switch/toggle', {'entity_id': 'switch.test_sg4'}),
                              ('Kontakt per homeassistant', '/api/services/homeassistant/turn_on', {'entity_id': 'switch.test_sg4'}),
                              ('$fremd_aus AN', '/api/services/switch/turn_on', {'entity_id': 'switch.test_bad_oben'}),
                              ('Meldung', '/api/services/persistent_notification/create', {'entity_id': 'switch.test_sg4', 'title': 't', 'message': 'm'}),
                              ('Meldung ohne entity', '/api/services/persistent_notification/create', {'title': 't', 'message': 'm'})):
            st, neu = post(pfad, d)
            ck('profil scharf: %s -> 403, nie bei HA' % name, st == 403 and not neu, (st, neu))
        st, neu = post('/api/services/persistent_notification/create', {'entity_id': 'switch.test_sg4', 'message': 'm'})
        ck('profil: Meldung ausdruecklich gesperrt (Grund im Kanal)', st == 403 and letzte()['grund'] == 'Meldungen gehen nie durch das Tor', letzte())
        st, neu = post('/api/services/select/select_option', {'entity_id': 'select.test_wpm_betriebsart', 'option': 'manual'})
        ck('profil scharf: Lauf-Wort manual (Profilwert) -> durch', st == 200 and len(neu) == 1)
        st, neu = post('/api/services/switch/turn_off', {'entity_id': 'switch.test_bad_oben'})
        ck('profil: $fremd_aus AUS, nur sg_ready scharf -> durch ueber das Glied der WP (Kanal sg_ready)', st == 200 and len(neu) == 1 and letzte()['grund'].startswith('sg_ready '), letzte())
        scharf('ding_bad')
        st, neu = post('/api/services/switch/turn_on', {'entity_id': 'switch.test_bad_oben'})
        st2, neu2 = post('/api/services/switch/turn_on', {'entity_id': 'switch.test_sg4'})
        ck('profil: Bad scharf -> sein Kontakt AN durch; WP nicht scharf -> Kontakt AN 403', st == 200 and len(neu) == 1 and st2 == 403 and not neu2, (st, st2))
        st, neu = post('/api/services/switch/turn_off', {'entity_id': 'switch.test_bad_unten'})
        ck('profil: dasselbe AUS mit Bad scharf -> durch ueber das Glied des Bads', st == 200 and letzte()['grund'].startswith('ding_bad '), letzte())
        # ABSENDER_V1: beide scharf an demselben Schalter -- das Tor entscheidet wie bisher, die Liste nennt den, der stellt
        scharf('sg_ready', 'ding_bad')
        merk_ = []

        def j_abs(kopf, eid='switch.test_bad_oben', dienst_='turn_off'):
            del merk_[:]
            b_ = json.dumps({'entity_id': eid}).encode()
            a_ = _status(_roh(t.port, ('POST /api/services/switch/%s HTTP/1.1\r\nHost: x\r\n%sContent-Length: %d\r\n\r\n' % (dienst_, kopf, len(b_))).encode() + b_))
            return a_, merk_[-1] if merk_ else None, letzte()['grund'].split(' ')[0] if a_ == 200 else None
        t.journal_nach = lambda sw_, g_, *a_, **k_: merk_.append((sw_, g_.get('teil'), k_.get('plan')))
        t.journal_vor = lambda sw_, g_, eid_: {}
        weg_ = t.weiter
        try:
            t.weiter = lambda *a_: _wirft_io()
            z_ = [j_abs(k_)[:2] for k_ in ('X-Stellweg: ding_bad\r\n', 'X-Stellweg: sg_ready\r\n')]
            t.weiter = weg_
            ck('ABSENDER_V1: auch ein gescheiterter Versuch steht unter dem, der stellen wollte', [(x_[0], x_[1][0]) for x_ in z_] == [(502, 'ding_bad'), (502, 'sg_ready')], z_)
            r_ = {n_: j_abs(k_) for n_, k_ in (('ohne', ''), ('bad', 'X-Stellweg: ding_bad\r\n'), ('wp', 'X-Stellweg: sg_ready\r\n'), ('fremd', 'X-Stellweg: gibtsnicht\r\n'))}
            ck('ABSENDER_V1: beide scharf -- stellt das Bad, steht es unter dem Bad, stellt die WP, unter der WP', r_['bad'][1][0] == 'ding_bad' and r_['bad'][1][1] != 'fremd_aus'
               and r_['bad'][1][2] is True and r_['wp'][1] == ('sg_ready', 'fremd_aus', True), r_)
            ck('ABSENDER_V1: ohne Kopf oder mit fremdem Namen wie bisher; der Kanal nennt immer das Glied, mit dem das Tor entschied', r_['fremd'] == r_['ohne'] and r_['ohne'][1][0] == r_['ohne'][2]
               and len({x_[2] for x_ in r_.values()}) == 1 and all(x_[0] == 200 for x_ in r_.values()), r_)
            from basis import ha as ha_mod   # derselbe Weg wie der Treiber: HA.fuer(...).dienst ueber SCHREIB_URL
            alt_, erg_, n0_ = os.environ.get('SCHREIB_URL'), [], len(ha_log)
            try:
                for su_, wer_ in (('http://%s:%d' % (HOST, t.port), 'ding_bad'), ('http://%s:%d' % (HOST, t.port), 'sg_ready'), ('', 'ding_bad')):
                    del merk_[:]
                    os.environ['SCHREIB_URL'] = su_
                    ha_mod.HA(ha_url, 'x', timeout=5).fuer(wer_).dienst('switch', 'turn_off', {'entity_id': 'switch.test_bad_oben'})
                    erg_.append(merk_[-1][0] if merk_ else None)
            finally:
                os.environ.pop('SCHREIB_URL') if alt_ is None else os.environ.__setitem__('SCHREIB_URL', alt_)
            ck('ABSENDER_V1: der Treiber-Zugang nennt den Stellweg am Tor; an Home Assistant geht der Kopf nie (weder durchs Tor noch direkt)',
               erg_ == ['ding_bad', 'sg_ready', None] and len(ha_log) == n0_ + 3 and not any(x_['absender'] for x_ in ha_log), (erg_, len(ha_log) - n0_))
            scharf('ding_bad')
            z_ = j_abs('X-Stellweg: ding_bad\r\n', 'switch.test_sg4', 'turn_on')
            ck('ABSENDER_V1: der Kopf oeffnet nichts -- Kontakt der WP im Namen des Bads, WP nicht scharf -> 403, kein Eintrag', z_[:2] == (403, None), z_)
            z_ = j_abs('X-Stellweg: sg_ready\r\n')
            ck('ABSENDER_V1: der Kopf sperrt nichts -- nur das Bad scharf, die WP wirft ab -> durch, Eintrag unter der WP ohne Plan-Grund', z_ == (200, ('sg_ready', 'fremd_aus', False), 'ding_bad'), z_)
        finally:
            del t.journal_nach, t.journal_vor
        # RUECKZUG_PROFIL_V1: nichts scharf
        scharf()
        for name, pfad, d, soll in (('Kontakt aus', '/api/services/switch/turn_off', {'entity_id': 'switch.test_sg4'}, 200),
                                    ('Kontakt an', '/api/services/switch/turn_on', {'entity_id': 'switch.test_sg4'}, 403),
                                    ('Steigung 1 (Ruhe)', '/api/services/number/set_value', {'entity_id': 'number.test_wpm_steigung', 'value': 1}, 200),
                                    ('Steigung 3 (Lauf)', '/api/services/number/set_value', {'entity_id': 'number.test_wpm_steigung', 'value': 3}, 403),
                                    ('Komfort 5 (Ruhe)', '/api/services/number/set_value', {'entity_id': 'number.test_wpm_komfort', 'value': 5}, 200),
                                    ('Komfort 30 (Lauf)', '/api/services/number/set_value', {'entity_id': 'number.test_wpm_komfort', 'value': 30}, 403),
                                    ('Betriebsart manual (Lauf)', '/api/services/select/select_option', {'entity_id': 'select.test_wpm_betriebsart', 'option': 'manual'}, 403),
                                    ('Betriebsart program (Ruhe)', '/api/services/select/select_option', {'entity_id': 'select.test_wpm_betriebsart', 'option': 'program'}, 200),
                                    ('Zaehler der Folge aus', '/api/services/counter/increment', {'entity_id': 'counter.test_wp_hart'}, 200),
                                    ('Zaehler des Zweigs C', '/api/services/counter/increment', {'entity_id': 'counter.wp_hb'}, 200),
                                    ('fremder Zaehler', '/api/services/counter/increment', {'entity_id': 'counter.anders'}, 403),
                                    ('Zaehler mit Wert', '/api/services/counter/increment', {'entity_id': 'counter.test_wp_weich', 'value': 1}, 403),
                                    ('$fremd_aus AUS', '/api/services/switch/turn_off', {'entity_id': 'switch.test_bad_oben'}, 200)):
            st, neu = post(pfad, d)
            ck('rueckzug profil: %s -> %d' % (name, soll), st == soll and len(neu) == (1 if soll == 200 else 0), (st, neu))
        r_ = [post('/api/services/number/set_value', {'entity_id': 'number.test_wpm_steigung', 'value': 1})[0] for _ in range(3)]
        rs_ = [post('/api/services/select/select_option', {'entity_id': 'select.test_wpm_betriebsart', 'option': 'program'})[0] for _ in range(3)]
        rc_ = [post('/api/services/counter/increment', {'entity_id': 'counter.test_wp_hart'})[0] for _ in range(3)]
        ck('rueckzug profil: hoechstens 3 je Stunde und Glied (Zahl 2./3. durch, 4. 403; Wort und Zaehler ebenso)', r_ == [200, 200, 403] and rs_ == [200, 200, 403]
           and rc_ == [200, 200, 403], (r_, rs_, rc_))
        a = _roh(t.port, b'GET /schreibtor/zustand HTTP/1.1\r\nHost: x\r\n\r\n')
        zs = json.loads(a.split(b'\r\n\r\n', 1)[1])
        gs_ = next((g for g in zs['glieder'].get('sg_ready') or [] if g['entity_id'] == 'number.test_wpm_steigung'), {})
        ck('profil: Auskunft nennt sg_ready mit Werten und Ruhe-Werten je Glied', zs['version'] == VERSION and gs_.get('werte') == [3, 1] and gs_.get('ruhe') == [1]
           and gs_.get('rolle') == 'geraet.waermepumpe.profil' and 'sg_ready' in zs['scharf'], gs_)
        standort(dict(SW, sg_ready='eigen'))
        scharf('sg_ready')
        st, neu = post('/api/services/switch/turn_on', {'entity_id': 'switch.test_sg4'})
        ck('profil: Steller eigen -> kein Glied, 403', st == 403 and not neu and 'sg_ready' not in t.glieder_frisch())
        standort(SW, bad=dict(G_B, schutz={'fremd_aus': []}))
        ck('profil: Bad ohne fremd_aus -> die WP hat kein Glied (turn_off an fremder Entity)', 'sg_ready' not in t.glieder_frisch() and 'ding_bad' in t.glieder_frisch())
        standort(SW)
        out = {'d2': [{'rolle': 'd2.last_w', 'domain': 'switch', 'dienst': 'turn_off', 'feld': None, 'entity_id': 'switch.test_bad_oben', 'grund': None}]}
        geraete_glieder(an, _AnlageProfil(an), out)
        ck('profil: $fremd_aus auf einem Stellglied dieses Tors -> alle Glieder der WP gesperrt', all(g['entity_id'] is None and 'zwei Schreiber' in g['grund'] for g in out['sg_ready']), out.get('sg_ready', [])[:1])
        out = {}
        geraete_glieder(an, _AnlageProfil(an), out)
        ck('profil: WP vor dem Bad in der Reihe -- das Bad bleibt frei (fremd_aus belegt nichts)', all(g['entity_id'] for g in out['ding_bad']) and all(g['entity_id'] for g in out['sg_ready']))
    finally:
        _GERAETE_ANLAGE[0] = None
        if t is not None:
            t.server.shutdown()
            t.server.server_close()


def selbsttest_betriebsart(ck):
    """BETRIEBSART_V1 (V8): das Glied eines Geraets mit Betriebsarten (aus basis/geraete_tabelle.py) -- nur seine Namen, ohne scharf nur die Normal-Betriebsart."""
    gw = {'domain': 'water_heater', 'dienst': 'set_operation_mode', 'feld': 'operation_mode', 'entity_id': 'water_heater.t', 'bereich': None, 'normal': 'eco',
          'werte': ['eco', 'heat_pump', 'W\u00e4rmepumpe'], 'ruhe': ['eco'], 'teil': 'betriebsart'}
    ck('BETRIEBSART_V1: operation_mode aus den Werten -> passt', geraet_wert_pruefen(gw, {'entity_id': 'water_heater.t', 'operation_mode': 'heat_pump'}) is None)
    ck('BETRIEBSART_V1: Name mit Umlaut aus den Werten -> passt', geraet_wert_pruefen(gw, {'entity_id': 'water_heater.t', 'operation_mode': 'W\u00e4rmepumpe'}) is None)
    ck('BETRIEBSART_V1: fremder Name, Steuerzeichen, Zahl, Zusatzfeld, falsches Feld -> gesperrt',
       all(geraet_wert_pruefen(gw, d_) for d_ in ({'entity_id': 'water_heater.t', 'operation_mode': 'performance'}, {'entity_id': 'water_heater.t', 'operation_mode': 'eco\n'},
                                                 {'entity_id': 'water_heater.t', 'operation_mode': 1}, {'entity_id': 'water_heater.t', 'operation_mode': 'eco', 'x': 1},
                                                 {'entity_id': 'water_heater.t', 'option': 'eco'})))
    ga = {'domain': 'miele', 'dienst': 'set_program', 'feld': 'program_id', 'entity_id': 'geraet:' + 'a' * 32, 'ziel_feld': 'device_id', 'ziel': 'a' * 32, 'werte': [200, 204], 'teil': 'start'}   # START_AKTION_V1
    ck('START_AKTION_V1: genau dieses Geraet mit einem Programm der Liste, sonst nichts', geraet_wert_pruefen(ga, {'device_id': 'a' * 32, 'program_id': 204}) is None and all(geraet_wert_pruefen(ga, d_) for d_ in (
        {'device_id': 'b' * 32, 'program_id': 204}, {'device_id': 'a' * 32, 'program_id': 215}, {'device_id': 'a' * 32, 'program_id': 204.0}, {'device_id': 'a' * 32, 'program_id': '204'},
        {'device_id': 'a' * 32}, {'device_id': 'a' * 32, 'program_id': 204, 'x': 1}, {'device_id': ['a' * 32], 'program_id': 204}, {'entity_id': 'button.a', 'program_id': 204})))
    gk = {'domain': 'select', 'dienst': 'select_option', 'feld': 'option', 'entity_id': 'select.a', 'bereich': None, 'normal': 'akku_basis', 'teil': 'akku'}   # AKKU_TOR_V1
    ck('WORT_UMLAUT_V1: Auswahl mit Umlaut am Akku, am Profil und am Start -> passt; Steuerzeichen, leer, zu lang, kein Text -> nie', [geraet_wert_pruefen(x_, {'entity_id': 'select.a', 'option': _UM}) for x_ in (gk, dict(gk, teil=None, werte=[_UM]), dict(gk, teil='start', werte=[_UM]))] == [None] * 3
       and all(geraet_wert_pruefen(x_, {'entity_id': 'select.a', 'option': v_}) for v_ in ('a\nb', '\x00', 'a\x7f', 'a\x85', '', 'x' * (OPTION_MAX + 1), 1, None, ['a']) for x_ in (gk, dict(gk, teil='start', werte=[v_]))))
    gh = {'domain': 'home_connect', 'dienst': 'start_selected_program', 'feld': None, 'entity_id': 'geraet:' + 'b' * 32, 'ziel_feld': 'device_id', 'ziel': 'b' * 32, 'teil': 'start'}   # START_WEGE_V1
    go = {'domain': 'select', 'dienst': 'select_option', 'feld': 'option', 'entity_id': 'select.t', 'bereich': None, 'werte': ['run'], 'ruhe': None, 'teil': 'start', 'normal': 'aus'}
    ck('START_WEGE_V1: genau dieses Geraet ohne Zusatz, genau die eine Option', geraet_wert_pruefen(gh, {'device_id': 'b' * 32}) is None and geraet_wert_pruefen(go, {'entity_id': 'select.t', 'option': 'run'}) is None
       and all(geraet_wert_pruefen(gh, d_) for d_ in ({'device_id': 'a' * 32}, {'device_id': 'b' * 32, 'start_in_relative': 1}, {}, {'entity_id': 'x'}))
       and all(geraet_wert_pruefen(go, d_) for d_ in ({'entity_id': 'select.t', 'option': 'stop'}, {'entity_id': 'select.t'}, {'entity_id': 'select.t', 'option': 'run', 'x': 1})))
    ck('START_WEGE_V1: ohne scharf nie', [rueckzug_pruefen(*x_)[0] for x_ in ((gh, {'device_id': 'b' * 32}, None, 'ding_t'), (go, {'entity_id': 'select.t', 'option': 'run'}, None, 'ding_t'))] == [False] * 2)
    ck('START_AKTION_V1: Wecken faellt an seiner eigenen Regel, auch wenn der Normalwert passt', 'geweckt' in rueckzug_pruefen(dict(ga, domain='switch', dienst='turn_on', feld=None, teil='wecken', normal='an'), {'entity_id': 'switch.t'}, None, 'ding_t')[1])
    ck('START_AKTION_V1: ohne scharf nie starten, nie wecken', [rueckzug_pruefen(x_, {}, None, 'ding_t')[0] for x_ in (ga, dict(ga, domain='switch', dienst='turn_on', feld=None, teil='wecken', normal='an'))] == [False] * 2)
    ck('FERNSTART_TOR_V1: ohne scharf wird ein Start-Knopf nie gedrueckt, egal welcher Dienst und welcher Normalwert', [rueckzug_pruefen(
        {'domain': d_, 'dienst': s_, 'feld': None, 'entity_id': d_ + '.t', 'kontakt': 'start', 'teil': 'start', 'normal': n_}, {'entity_id': d_ + '.t'}, None, 'ding_t')[0]
        for d_, s_ in (('button', 'press'), ('input_button', 'press'), ('script', 'turn_on'), ('switch', 'turn_off')) for n_ in ('aus', 'an', None)] == [False] * 12)
    ok1, _t = rueckzug_pruefen(gw, {'entity_id': 'water_heater.t', 'operation_mode': 'eco'}, None, 'ding_t')
    ok2, t2 = rueckzug_pruefen(gw, {'entity_id': 'water_heater.t', 'operation_mode': 'heat_pump'}, None, 'ding_t')
    gs = dict(gw, domain='select', dienst='select_option', feld='option', entity_id='select.t')
    ok3, _t = rueckzug_pruefen(gs, {'entity_id': 'select.t', 'option': 'eco'}, None, 'ding_t')
    ck('BETRIEBSART_V1: ohne scharf nur zurueck auf die Normal-Betriebsart (water_heater und select)', ok1 and not ok2 and ok3 if RUECKZUG else not (ok1 or ok2 or ok3), t2)

MUTANTEN = [   # START_AKTION_V1
    ("        if name in NUR_EIGENE:\n            return self._melden(", "        if False:\n            return self._melden(", 'MELDEWEG: ohne die eigene Regel'),   # MELDEWEG_V1
    ("            if d is not None and d['attributes'].get('herkunft') != 'app':\n", "            if False:\n", 'MELDEWEG: ueberschreibt den Sensor des Brokers'),
    ("            return x.code == 404, None\n", "            return True, None\n", 'MELDEWEG: unlesbar gilt als nicht da'),
    ("if self.verfall.get(eid, t + 1) > t:", "if True:", 'MELDEWEG: kein Verfall'),
    ("self.ha_zustand(eid) if name in NUR_EIGENE else (True, None)", "self.ha_zustand(eid)", 'MELDEWEG: Verfall fremder Ziele'),
    ("d['attributes'].get('herkunft') == 'app' and d.get('state') != 'unavailable':", "d.get('state') != 'unavailable':", 'MELDEWEG: Verfall am Sensor des Brokers'),
    ("threading.Lock(), self._verfall_laden()", "threading.Lock(), {}", 'MELDEWEG: Frist ueberlebt den Neustart nicht'),
    ("            if ABSENDER and isinstance(name, str) and name != sw:", "            if False:", 'ABSENDER_V1: der Absender steht im Journal'),
    ("        vor = tor.journal_vor(jsw, jg, eid)   # STELLJOURNAL_V1", "        vor, sw = tor.journal_vor(jsw, jg, eid), jsw", 'ABSENDER_V1: der Kanal behaelt das Glied des Tors'),
    ("                        return name, h, scharf_lage(self.scharf_datei, name)[0]", "                        return name, h, scharf", 'ABSENDER_V1: ohne eigenes scharf kein Plan-Grund'),
    ("            return None if d == {g['ziel_feld']: g.get('ziel')} else", "            return None if g['ziel_feld'] in d else", 'START_WEGE_V1: nur das eigene Geraet, kein weiteres Feld'),
    ("    if g.get('teil') == 'wecken':   # START_AKTION_V1", "    if False:   # START_AKTION_V1", 'START_AKTION_V1: Wecken ist nie ein Rueckzug'),
    ("        gut = d[g['ziel_feld']] == g.get('ziel') and isinstance", "        gut = isinstance", 'START_AKTION_V1: nur das eigene Geraet'),
    (" and not isinstance(v, bool) and v in (g.get('werte') or [])", " and not isinstance(v, bool)", 'START_AKTION_V1: nur Programme der Liste'),
    # GERAETE_GLIEDER_V1 (V5): jede neue Regel absichtlich kaputt -> --selbsttest rot (Lauf: --mutanten)
    ("if alt is None and not eid.startswith('script.') and", "if alt is None and", 'STELLJOURNAL_V1: ein Skript startet jedes Mal neu'),
    ("            if alt is None and not eid", "            if False and not eid", 'STELLJOURNAL_V1: unlesbar davor, schon so gestellt'),
    ("    if g.get('teil') == 'start':   # FERNSTART_TOR_V1", "    if False:   # FERNSTART_TOR_V1", 'FERNSTART_TOR_V1: ein Druck ist nie ein Rueckzug'),
    ("            if g.get('teil') == 'start':   # START_KNOPF", "            if False:   # START_KNOPF", 'START_KNOPF_JOURNAL_V1: ein Druck ist keine Stellung'),
    ("                ok = gut and not (nein and k not in ja)", "                ok = gut", 'STELLJOURNAL_V1: Ablehnung des Gen24'),
    ("        return g.get('dienst') != 'increment' and g.get('ablauf') is not True and (g.get('geraet') is not None or sw == 'd2')", "        return True", 'STELLJOURNAL_V1: Helfer sind keine Stellung'),
    ("                for k, i in auf:\n                    self.journal.gelesen(i, w[k])", "                pass", 'STELLJOURNAL_V1: Gen24 nachgelesen'),
    ("            f_.join(WARTEN_VORHER)", "            f_.join()", 'STELLJOURNAL_V1: Lesen davor begrenzt'),
    (" and g.get('ablauf') is not True and", " and", 'GERAET_RUECKFALL_V1: Erneuern der Laufzeit steht nicht im Protokoll'),
    ("            if vor is not None:   # in der Lesezeit entschaerft", "            if False:   # in der Lesezeit entschaerft", 'STELLJOURNAL_V1: nach dem Lesen noch scharf (d2)'),
    ("            v = self.ha_zahl(eid) if g['feld'] == 'value' else self.ha_soll(eid)", "            v = self.ha_zahl(eid)", 'GRIFF_SOLL_TOR_V1: Soll davor aus dem Attribut'),
    ("            if not isinstance(d, dict) or d.get('state') in ('unavailable', 'unknown', None, ''):\n                return None\n            v = (d.get", "            if False:\n                return None\n            v = (d.get", 'GRIFF_SOLL_TOR_V1: unavailable gilt als unlesbar'),
    ("and sw not in STELLGLIEDER and sw not in out and all(g.get('teil') == 'akku' for g in e['glieder'])", "and sw not in STELLGLIEDER and sw not in out and False", 'AKKU_TOR_V1: Akku-Glieder am Stellweg hausakku'),
    ("    if _wort_ok(v):\n        return v, None", "    if wert_pruefen('option', v) is None:\n        return v, None", 'WORT_UMLAUT_V1: Grundwert mit Umlaut'),
    ("        return None if _wort_ok(d[g['feld']]) else '%s: ein Wort ohne Steuerzeichen' % g['feld']", "        return None", 'AKKU_TOR_V1: Option ohne Steuerzeichen'),
    ("            gut = isinstance(v, str) and v == b\n", "            gut = isinstance(v, str)\n", 'AKKU_TOR_V1: Rueckzug nur auf den Grundwert (Text)'),
    ("            gut = abs(v - float(b)) <= RUECKZUG_TOL\n        else:\n            gut = isinstance(v, str) and v == b", "            gut = True\n        else:\n            gut = isinstance(v, str) and v == b", 'AKKU_TOR_V1: Rueckzug nur auf den Grundwert (Zahl)'),
    ("            if not ok_r:   # AKKU_TOR_V1\n                return self._sperre", "            if False:   # AKKU_TOR_V1\n                return self._sperre", 'AKKU_TOR_V1: ohne scharf nur der Rueckzug'),
    ("    if len(R) >= RUECKZUG_JE_STUNDE:   # AKKU_TOR_V1", "    if False:   # AKKU_TOR_V1", 'AKKU_TOR_V1: Text-Rueckzug hoechstens 3 je Stunde'),
    ("ok_r, t2_ = tor.vorher(lambda V: vorher_rueckzug(V, eid, 0.0, j_, False) if g['dienst'] == 'press' else vorher_rueckzug(V, eid, v_, j_, True) if isinstance(v_, float) else vorher_text_rueckzug(V, eid, v_, j_, akku_schluessel(g)))", "ok_r, t2_ = True, ''", 'AKKU_TOR_V1: Rueckzug nur auf einen gemerkten Vorher-Wert, 3 je Stunde'),
    ("    if not any(isinstance(e, dict) and e.get('wert') == wert and _zahl_ok(e.get('um'))", "    if False and not any(isinstance(e, dict) and e.get('wert') == wert and _zahl_ok(e.get('um'))", 'AKKU_TOR_V1: Text nur als gemerkter Vorher-Text'),
    ("        if v is None:\n            return False, 'Zustand davor unlesbar'", "        if False:\n            return False, 'Zustand davor unlesbar'", 'AKKU_TOR_V1: scharf nur mit gelesenem Vorher-Wert'),
    ("    return g['entity_id'] + ('@modus' if g.get('feld') in ('hvac_mode', 'operation_mode') else '')", "    return g['entity_id']", 'GRIFF_MODUS_V1: Grundwert der Betriebsart unter entity@modus'),
    ("vorher_text_rueckzug(V, eid, v_, j_, akku_schluessel(g))", "vorher_text_rueckzug(V, eid, v_, j_)", 'GRIFF_MODUS_V1: Betriebsart und Soll-Temperatur zaehlen getrennt'),
    ("        if g['dienst'] == 'press':   # KNOPF_V1: hat keinen Zustand davor", "        if False:   # KNOPF_V1: hat keinen Zustand davor", 'KNOPF_V1: scharf ohne Zustand davor'),
    ("        if g.get('dienst') == 'press':   # KNOPF_V1: er uebernimmt", "        if False:   # KNOPF_V1: er uebernimmt", 'KNOPF_V1: ohne scharf fuer den Rueckzug'),
    ("vorher_rueckzug(V, eid, 0.0, j_, False) if g['dienst'] == 'press' else", "(True, '') if g['dienst'] == 'press' else", 'KNOPF_V1: hoechstens 3 Druecke je Stunde ohne scharf'),
    ("    B = d.get('basis') if isinstance(d, dict) and d.get('fassung') == 'AKKU_BASIS_V1' else None", "    B = None", 'AKKU_TOR_V1: Grundwert aus akku_basis.json'),
    ("            if wa_:\n                return self._sperre(pfad_k, '%s; gesperrt: %s' % (txt, wa_), eid=eid)", "            if False:\n                return self._sperre(pfad_k, '%s; gesperrt: %s' % (txt, wa_), eid=eid)", 'AKKU_WERTE_V1: scharf nur Werte der Griffe'),
    ("    if isinstance(v, float) and g.get('akku_frei') is True:", "    if isinstance(v, float):", 'AKKU_WERTE_V1: freie Zahl nur mit $w'),
    ("(auch mit Umlaut, nie Steuerzeichen)\n            gut = _wort_ok(v) and v in g['werte']", "\n            gut = isinstance(v, str)", 'BETRIEBSART_V1: nur die Namen des Geraets'),
    ("        if g['feld'] in ('option', 'operation_mode'):   # BETRIEBSART_V1", "        if g['feld'] in ('option',):   # BETRIEBSART_V1", 'BETRIEBSART_V1: Rueckzug water_heater nur auf Normal'),
    ("                ok_r, t2_ = tor.vorher(lambda V: vorher_rueckzug(V, eid, 1.0, j_, True))", "                ok_r, t2_ = True, ''", 'RUECKZUG_AN_V1: turn_on nur auf ein gemerktes on, 3 je Stunde'),
    ("        if z != 'on':\n            return False, 'Zustand davor", "        if False:\n            return False, 'Zustand davor", 'RUECKZUG_AN_V1: nur ein gelesenes on merken'),
    ("                if not ok_m:", "                if False:", 'RUECKZUG_AN_STRENG_V1: turn_off auch ohne gelesenes und gemerktes on'),
    ("        if not any(isinstance(e, dict) and e.get('wert') == 1.0 and e.get('um') == j_", "        if False and not any(isinstance(e, dict) and e.get('wert') == 1.0 and e.get('um') == j_",
     'RUECKZUG_AN_STRENG_V1: Merken nicht nachgelesen'),
    ("            if RUECKZUG_AN_STRENG:   # RUECKZUG_AN_STRENG_V1", "            if False:   # RUECKZUG_AN_STRENG_V1", 'RUECKZUG_AN_STRENG_V1: Schalter wirkungslos'),
    ("        return (True, 'Rueckzug: an') if n == 'an' else (False, 'Normalwert des Geraets ist nicht an')", "        return (True, 'Rueckzug: an')", 'RUECKZUG_AN_V1: turn_on nur bei normal an'),
    ("    if set(d) != soll:\n        return 'Felder: genau %s'", "    if not set(d) >= soll:\n        return 'Felder: genau %s'", 'Koerper genau entity_id (+ value)'),
    ("isinstance(b, list) and b[0] <= float(v) <= b[1]", "isinstance(b, list)", 'Wert im Bereich des Geraets'),
    ("        ok, txt = scharf_lage(tor.scharf_datei, sw)   # genau dieser Stellweg, nie eine Gruppe", "        ok, txt = True, 'x'", 'scharf genau dieser Stellweg'),
    ("        elif any(g['entity_id'] in belegt for g in e['glieder'] if g.get('teil') != 'fremd_aus'):", "        elif False:", 'nie zwei Schreiber: Entity schon Stellglied'),
    ("        elif any(g['entity_id'] in belegt_tor for g in e['glieder'] if g.get('teil') == 'fremd_aus'):", "        elif False:", 'V6: $fremd_aus nie an einem Stellglied des Tors'),
    ("            belegt |= {g['entity_id'] for g in e['glieder'] if g.get('teil') != 'fremd_aus'}", "            belegt |= {g['entity_id'] for g in e['glieder']}", 'V6: $fremd_aus belegt nichts'),
    ("    if g['feld'] and g.get('werte') is not None:", "    if False:", 'V6: nur die Werte des Profils'),
    ("        elif g['feld'] == 'option':\n            gut = _wort_ok(v) and v in g['werte']", "        elif g['feld'] == 'option':\n            gut = isinstance(v, str)", 'V6: select nur die Woerter des Profils'),
    ("                    _zahl_ok(w) and abs(float(v) - float(w)) <= RUECKZUG_TOL for w in g['werte'])", "                    True for w in g['werte'])", 'V6: Zahl nur die Werte des Profils'),
    ("not isinstance(v, bool) and isinstance(v, (int, float)) and math.isfinite(float(v)) and any(", "isinstance(v, (int, float)) and any(", 'V6: bool ist kein Profilwert'),
    ("    if g.get('ruhe') is not None and g.get('feld'):", "    if False:", 'V6: Rueckzug eines Profil-Glieds nur Ruhe-Werte'),
    ("            gut = any(_zahl_ok(w) and abs(float(v) - float(w)) <= RUECKZUG_TOL for w in g['ruhe'])", "            gut = True", 'V6: Rueckzug Zahl nur Ruhe'),
    ("            gut = v in g['ruhe']", "            gut = True", 'V6: Rueckzug Wort nur Ruhe'),
    ("            if ok_r and g['dienst'] in ('set_value', 'select_option', 'set_operation_mode', 'increment'):", "            if ok_r and g['dienst'] in ('set_value', 'set_operation_mode', 'increment'):", 'V6: Rueckzug Wort hoechstens 3 je Stunde'),
    ("            if ok_r and g['dienst'] in ('set_value', 'select_option', 'set_operation_mode', 'increment'):", "            if ok_r and g['dienst'] in ('set_value', 'select_option', 'set_operation_mode'):", 'V6: Rueckzug Zaehler hoechstens 3 je Stunde'),
    ("    if g.get('dienst') == 'increment' and g.get('teil') in ('profil', 'zaehler'):", "    if False:", 'V6: Rueckzug laesst die Zaehler der Folge aus durch'),
    ("                if scharf_lage(self.scharf_datei, sw)[0]:\n                    return sw, g", "                if False:\n                    return sw, g", 'V6: das Glied eines scharfen Stellwegs zuerst'),
    ("            if dom == MELDUNG_DOMAIN:", "            if False:", 'V6: Meldung ausdruecklich gesperrt'),
    ("        if sw in eigen and not akku_:\n            continue", "        if False:\n            continue", 'nie einen Stellweg des Tors ueberschreiben'),
    ("        if any(g.get('geraet') and g.get('entity_id') in z_e for g in gl):", "        if False:", 'nie zwei Schreiber: Ziel eines Schreibers'),
    ("            geraete_glieder(anlage_dir, _GERAETE_ANLAGE[0] or A, out)", "            pass", 'ohne Geraete-Glieder kein Durchlass (Gegenprobe der Mechanik)'),
    ("        return (True, 'Rueckzug: aus') if n == 'aus' else", "        return (True, 'Rueckzug: aus') if True else", 'RUECKZUG_V1: turn_off nur bei Normal aus'),
    ("    if g.get('dienst') != 'set_value' or not g.get('feld'):", "    if False:", 'RUECKZUG_V1: nie turn_on'),
    ("    if abs(v - b) > RUECKZUG_TOL:", "    if False:", 'RUECKZUG_V1: genau der Normalwert'),
    ("        fd = os.open(os.path.join(teil, 'basis.json'), os.O_RDONLY | os.O_NONBLOCK | getattr(os, 'O_NOFOLLOW', 0))", "        fd = os.open(os.path.join(teil, 'basis.json'), os.O_RDONLY | os.O_NONBLOCK)", 'RUECKZUG_V1: basis.json nie ueber einen Verweis'),
    ("    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(float(v)):\n        return None, 'basis.json", "    if not isinstance(v, (int, float)):\n        return None, 'basis.json", 'RUECKZUG_V1: Basis endlich, kein bool'),
    ("            if not ok_r:\n                return self._sperre", "            if False:\n                return self._sperre", 'RUECKZUG_V1: ohne scharf nur der Rueckzug'),
    ("    if mit_vorher and not any(", "    if False and not any(", 'RUECKZUG_V2: Basis nur auf einen Vorher-Wert des Tors'),
    ("    if len(R) >= RUECKZUG_JE_STUNDE:\n", "    if False:\n", 'RUECKZUG_V2: hoechstens 3 je Stunde'),
    ("                tor.vorher(lambda V: vorher_merken(V, eid, c_, j_, gw_))", "                pass", 'RUECKZUG_V2: vor scharf merken'),
    ("    V['werte'][eid] = _kuerzen(L, bleibt)", "    V['werte'][eid] = L[-VORHER_MAX:]", 'GRUNDWERT_BLEIBT_V1: Zahl wird nicht verdraengt'),
    ("    T[eid] = _kuerzen(L, bleibt)", "    T[eid] = L[-VORHER_MAX:]", 'GRUNDWERT_BLEIBT_V1: Text wird nicht verdraengt'),
    ("return e.get('grund') is True or 0 <=", "return 0 <=", 'GRUNDWERT_BLEIBT_V1: der Grundwert verfaellt nicht'),
    ("return e.get('grund') is True or 0 <= jetzt - e['um'] <=", "return 0 <= jetzt - e['um'] and e.get('grund') is True or 0 <= jetzt - e['um'] <=", 'GRUNDWERT_BLEIBT_V1: die Uhr springt zurueck'),
    ("return e.get('grund') is True or 0 <= jetzt - e['um'] <= VORHER_TAGE * 86400", "return True", 'RUECKZUG_V2: Vorher-Wert hoechstens 7 Tage'),
    ("        if not scharf_ and 200 <= st < 300 and g['dienst'] != 'press':", "        if not scharf_ and g['dienst'] != 'press':", 'GRUNDWERT_BLEIBT_V1: die Marke faellt erst nach der Annahme'),
    ("            tor.zurueck_da(eid, ", "            (lambda *_a: None)(eid, ", 'GRUNDWERT_BLEIBT_V1: die Marke faellt nach der Annahme'),
    ("        self.marken_start()   # GRUNDWERT_BLEIBT_V1\n", "", 'GRUNDWERT_BLEIBT_V1: Marke beim Start nachgetragen'),
    ("                if _ist_wert(e, b) and not any(t >= e['um'] for t in R):", "                if _ist_wert(e, b):", 'GRUNDWERT_BLEIBT_V1: ein beendeter Eingriff bekommt keine Marke'),
    ("        if isinstance(e, dict) and e.pop('grund', None) is True:", "        if False:", 'GRUNDWERT_BLEIBT_V1: nach dem Rueckweg faellt die Marke'),
    ("if k != 'grund'}", "}", 'GRUNDWERT_BLEIBT_V1: ein neuer Grundwert loest den alten ab'),
    ("tor.akku_merken(eid, g, grundwert_lesen(g, tor.geraete_heim, sw))", "tor.akku_merken(eid, g)", 'GRUNDWERT_BLEIBT_V1: das Tor kennt den Grundwert beim Merken'),
    ("    V['werte'][eid] = _kuerzen(L, bleibt)", "    V['werte'][eid] = L", 'RUECKZUG_V2: hoechstens 20 Vorher-Werte'),
    ("    fd = os.open(t, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)\n    with os.fdopen(fd, 'w', encoding='ascii') as f:\n        json.dump({'fassung': 'GERAETE_VORHER_V1', 'werte': V['werte'], 'rueckzug': V['rueckzug'], 'texte': V.get('texte') or {}}, f, ensure_ascii=True, sort_keys=True)\n    os.chmod(t, 0o600)",
     "    fd = os.open(t, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o666)\n    with os.fdopen(fd, 'w', encoding='ascii') as f:\n        json.dump({'fassung': 'GERAETE_VORHER_V1', 'werte': V['werte'], 'rueckzug': V['rueckzug'], 'texte': V.get('texte') or {}}, f, ensure_ascii=True, sort_keys=True)\n    os.chmod(t, 0o644)", 'RUECKZUG_V2: Datei des Tors 0600'),
]


def mutanten():
    """GERAETE_GLIEDER_V1: je Mutant eine Kopie von basis/ in einem Wegwerf-Ordner (schreibtor.py importiert basis.*), --selbsttest muss rot sein."""
    import subprocess
    src = open(os.path.abspath(__file__), encoding='ascii').read()
    kopf = src[:src.index('MUTANTEN = [')]
    basis = os.path.dirname(os.path.abspath(__file__))
    rot = leben = 0
    for alt, neu, was in MUTANTEN:
        if kopf.count(alt) != 1:
            print('  FEHL Mutant nicht eindeutig: %s' % was)
            leben += 1
            continue
        td = tempfile.mkdtemp(prefix='mut_tor_')
        try:
            shutil.copytree(basis, os.path.join(td, 'basis'), ignore=shutil.ignore_patterns('__pycache__', 'pruef'))
            with open(os.path.join(td, 'basis', 'schreibtor.py'), 'w', encoding='ascii') as f:
                f.write(src.replace(alt, neu, 1))
            r = subprocess.run([sys.executable, '-B', os.path.join(td, 'basis', 'schreibtor.py'), '--selbsttest'], capture_output=True, text=True, timeout=300)
        finally:
            shutil.rmtree(td, ignore_errors=True)
        b = r.returncode != 0
        print('  %s %s' % ('rot ' if b else 'LEBT', was))
        rot, leben = rot + b, leben + (not b)
    print('MUTANTEN %s: %d rot / %d leben' % (VERSION, rot, leben))
    return 0 if leben == 0 else 1


def _wirft_k(f):
    try:
        f()
        return False
    except KeyError:
        return True


def _fd_zu(fd):
    try:
        os.fstat(fd)
        return False
    except OSError:
        return True


def _freier_port():
    s = socket.socket()
    s.bind((HOST, 0))
    p = s.getsockname()[1]
    s.close()
    return p


def _wirft(f):
    try:
        f()
        return False
    except ValueError:
        return True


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
        return selbsttest()
    if a.mutanten:   # GERAETE_GLIEDER_V1 (V5)
        return mutanten()
    if a.dienst:
        return dienst(a)
    ap.error('--dienst oder --selbsttest')


if __name__ == '__main__':
    sys.exit(main())
