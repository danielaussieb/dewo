# -*- coding: ascii -*-
"""waechter.py -- WAECHTER_V16 (22.12.2026): EINGANG_TOT_V1 -- an einem Standort ohne Rechner (melder integration) meldet die Regel eingang_tot, wenn ein Wert, aus dem der
Plan rechnet, laenger als 120 min tot ist (Netzzaehler, Hausakku, PV, Puffer, Warmwasser, Aussentemperatur, Prognose, Waermepumpe, Raum, Preis, Wallbox), die PV-Leistung oder der Ladestand nachweislich steht, die
PV-Prognose fehlt (Attribut pv_ersatz des Zeitreihen-Plans) oder evcc nicht mehr antwortet (Attribut auto_ladung des Verteilers). Der Beginn jedes Ausfalls steht im Stand (Feld eingang), bis wieder ein Wert kommt. Vorher blieb die App
dort still (gemessen an fremden Haeusern: nur der Netzzaehler wurde gemeldet). Was zusammen ausfaellt, ist eine Meldung. Nicht erkennbar: ein Puffer- oder Raumfuehler, der
steht (eine ruhige Temperatur ist gesund). Mit Rechner aendert sich nichts. Rueckweg: Schalter AUSFALL_FREMD unten auf False.
Vorher WAECHTER_V13 (19.12.2026, Paket P2): OHNE_RECHNER_V1 -- die Datei sagt, wer meldet (Feld melder {wer, grund}: rechner |
integration | unbekannt; in der App aus der Umgebung ES_RECHNER ja/nein, die start.py setzt; ohne ES_IN_APP immer rechner), und an einem Standort
ohne Rechner (wer integration) schweigen die Regeln und Hinweise OHNE_RECHNER_STILL, deren Eingaenge nur der Rechner oder die HA-Pakete des Referenzstandorts erzeugen
(gemessen 19.12. am Probelauf-Standort ohne Tabelle: 13 Fehlbefunde, 5 Hinweise -- Liste unten); sie stehen als nicht pruefbar mit Grund in der
Datei. Mit Rechner (Referenzstandort) rechnet alles wie V12 (Gleichheit). Rueckweg: Schalter OHNE_RECHNER unten auf False (dann wie V12 plus Feld melder).
Dazu TEST_FRIST_V1 (Paket 20b P2b, Bitte aus 20a): Regel test_frist mit den Geraeten -- scharfes Geraet, dessen juengster bestandener Schalt-Test
aelter als 28 Tage ist (die App erneuert ab Tag 21 selbst, Motor V21) oder fehlt -> Befund 'Schalt-Test von <name> endet am ...'. Rueckweg: TEST_FRIST False.
Vorher WAECHTER_V12 (19.12.2026, YAML-Abbau Schritt 1): YAML_ABBAU_V1 -- die Pruefungen der alten HA-Logik der vier Geraete der App
schweigen: wp_automationen und heartbeat (WP Manager 2.0), luefter_politik, luefter_kreisfolge, luefter_ueberschuss, luefter_folge, die Hinweise
h_luefter_kreisfolge und h_luefter_ueberschuss und der Teil 'Luefter-Automat' von luefter_aktor (der Teil 'Luefter-Aktor' bleibt); der Merker
luefter_soll_seit steht auf '-'. Die Automationen und Sensoren gehen mit dem HAOS-Buendel danach weg; das Geraet der App prueft geraet_zeuge (Kanal).
Rueckweg: Schalter YAML_ABBAU unten auf False (wie V11).
Vorher WAECHTER_V11 (18.12.2026, Nacht 62 par. 6, KANN D aus Paket 17): LADESCHALTER_KURZ_V1 -- Fall (a) der Regel speicher_ladeschalter
sieht auch kurze Nachlade-Zeilen: die Mindestdauer ist die Haelfte der zusammenhaengenden gern-Zeilen (hoechstens LADESCHALTER_AUS_MIN 10, mindestens
LADESCHALTER_KURZ_MIN 3 min; Zeilen kuerzer als 2 x 3 min beurteilt die Regel nicht), und ein Befund (a) steht nach seinem ersten Takt bis
LADESCHALTER_HALTE_MIN (30) weiter, solange der Kontakt seither aus blieb (auch wenn die Zeilen vorbei sind) -- sonst reift er nie (Reife 15 min).
Der Merker traegt dazu h (erster Befund) und hk (last_changed des Kontakts dabei). Rueckweg: Schalter LADESCHALTER_KURZ unten auf False (wie V10).
Vorher WAECHTER_V10 (17.12.2026, Paket 17 Punkt 1a, Verteiler V142 NACHLADEN_FREI_V2): LADESCHALTER_KANAL_V1 -- eine Regel speicher_ladeschalter
fuer die zwei Faelle, in denen der Befund des Verteilers blind ist (Zweitpruefer Paket 16 SOLL 3), aus den Quellen und unabhaengig vom Treiber: je Geraet der
App mit ziel.speicher (Ladeschalter eines Speichers) die frische Absicht seines Stellwegs ding_<id> (<Steller-Heim>/verteiler/absicht.json, Frische wie der
Rahmen: Fassung, echter Zeitstempel <= 30 min, status und plan_status OK) gegen den Kontakt in HA:
  'Speicher-Nachladen geplant, Ladeschalter bleibt aus ...'  der Plan will jetzt laden (Zeile gern), der Geraet ist eingeschaltet (scharf.json), kein Not-Aus,
                                   und der Kontakt ist seit >= LADESCHALTER_AUS_MIN aus (seit = spaeter von Beginn der zusammenhaengenden gern-Zeilen und
                                   last_changed des Kontakts) -- der Treiber stellt nicht (Takt-Schutz, Hand, Sperre, Steckdose, Kanal);
  'Speicher-Ladeschalter an ohne Plan ...'  der Kontakt ist an ohne Zeile gern fuer jetzt (keine oder alte Absicht, Zeile aus, Not-Aus) laenger als die
                                   Ablaufzeit des Geraets (schutz.ablauf_s, sonst LADESCHALTER_ABLAUF_S; seit = spaeter von last_changed und Beginn der
                                   Zeile aus, ohne Zeile last_changed) -- Treiber tot oder Hand: der Speicher laedt bis voll aus dem Netz.
Ohne Ladeschalter am Standort schweigt die Regel. Rueckweg: Schalter LADESCHALTER_KANAL unten auf False (die Regel schweigt; V9 bleibt).
Vorher WAECHTER_V9 (17.12.2026, Bau 3 Nacht Teil B, Verteiler V141 NACHLADEN_V1): eine Regel speicher_nachladen -- traegt der Verteiler
(Plan-Sensor aus.verteiler, Attribute delta2_status bzw. lieferplan_schutz) den Befund 'Nachladen wirkt nicht' (der Ladeschalter eines Speichers ist laut HA seit
>= 10 min an, und weder der AC-Eingang zeigt Leistung noch stieg der Ladestand), meldet der Waechter genau das; sonst schweigt die Regel (Ueberwachung
meldet nur, wenn etwas faul ist). Die Erkennung bleibt im Verteiler (eine Wahrheit), der Waechter liest nur den Befund. Rueckweg: Schalter SPEICHER_NACHLADEN
unten auf False (die Regel schweigt).
Vorher WAECHTER_V8 (14.12.2026, Paket 10): UMSCHALT_STAND_V1 -- die Pruefungen auf HA-Regeln folgen dem Umschaltstand: ist ein Geraet in
der App scharf (scharf.json Eintrag true), sind seine HA-Regeln (ha_regel) mit Absicht aus; die Regeln wp_automationen, heartbeat und
luefter_aktor (Teil Automat) schweigen fuer diese Regeln, geraet_zeuge prueft den Kanal der App. Schalter UMSCHALT_STAND (Rueckweg: False -> wie V7).
Vorher WAECHTER_V7 (13.12.2026, Bau 1b Strang G, Vertrag ein/claude/WP_GERAET.md par. 4/8; Rueckweg: Schalter GERAET_FOLGE unten auf False --
dann wie V6): zwei Ursachen mehr in der Regel geraet_zeuge (nur mit Geraeten der App, sonst wie V5):
  'Geraetemeldung <id> (<name>): <text>'   GERAET_MELDUNG_V1 -- die Meldung des Treibers (Kanal meldung {text, um|zeit}; statt persistent_notification):
                                   eine neue Meldung (anderes um als im Merker geraet_meldung_seit) steht GERAET_MELDUNG_MIN Minuten als Befund
                                   (lang genug zum Reifen, gemeldet genau einmal ueber den Meldeweg), dann nicht mehr, auch wenn der Kanal sie weiter
                                   traegt; eine Meldung, deren Zeit schon aelter ist (Neustart des Waechters ohne Stand), nie.
  'Geraeteformel <id> <teil>: ...'  FORMEL_ZEUGE_V1 -- der stille Zeuge der WP: die Formel des Treibers (Kanal formel {start, stop, freigabe}: Bool
                                   oder {wert|an|ergebnis: Bool, ...} oder [Bool, Teile]) gegen die Vorlagen-Sensoren aus geraet.ziel.e (zeuge_start,
                                   zeuge_stopp, zeuge_freigabe; Zustand on/off, sonst nicht verglichen) -- Befund erst, wenn sie laenger als
                                   GERAET_ZEUGE_MIN (15) Minuten auseinanderliegen (Merker geraet_formel_seit, wie geraet_zeuge); je Teil ein Text.
Vorher WAECHTER_V6 (12./13.12.2026, App 0.15.0, Bau 1 Geraetekern Strang D1, Vertrag GERAET_V1 par. 4-6, BAU_2026-12-51 par. 4 Nr. 6):
GERAET_ZEUGE_V1 -- eine Regel geraet_zeuge, NUR wenn der Standort Geraete mit Steller ha_profil traegt (basis/geraete_tabelle.py; die App stellt
sie mit basis/treiber_geraet.py). Je solches Geraet liest der Lauf den Kanal <Steller-Heim>/treiber/<stellweg>/kanal.json (MOTOR_STELLER_HOME,
sonst HOME; nie einem Verweis folgend) und meldet hoechstens eine Kanal-Ursache und den Zeugen, je Geraet und Ursache ein Text:
  'Schalt-Test von <name> endet am <tt.mm. hh:mm>' / '... abgelaufen'   TEST_FRIST_V1: scharfes Geraet, juengster bestandener Test aelter als 28 Tage
  'Geraetekanal <id> fehlt'        der Kanal fehlt oder ist unlesbar (der Treiber der App laeuft nicht)
  'Geraetekanal <id> alt: # min'   sein stand ist aelter als 5 min (oder ohne Zeitstempel)
  'Geraetekanal <id> meldet FEHLER' sein Status beginnt mit FEHLER
  'Geraetezeuge <id>: ...'         der stille Zeuge (Kanal zeuge.gleich false: App und alte HA-Regel liegen auseinander) laenger als 15 min --
                                   seit = zeuge.seit des Kanals, sonst der eigene Merker geraet_zeuge_seit (Vortakt, Feld stand), erst ab dem
                                   zweiten Takt mit Abweichung.
  'Niemand stellt <id> ...'        NIEMAND_STELLT_V1 (RUECKZUG_V1, Zweitpruefung M1): Kanal frisch, kein FEHLER, die alte HA-Regel aus (Status
                                   ohne FREMD:) und der Treiber nicht scharf (betrieb nicht scharf) laenger als 30 min -- so nach Ablauf des
                                   30-Tage-Tests oder mit Schalter aus: weder die alte Regel noch die App stellt das Geraet. seit = eigener Merker
                                   geraet_niemand_seit (Vortakt), erst ab dem zweiten Takt.
Reife und Meldeweg wie jede Regel (befund_merk/befund_reif, systemcheck_melder). Ohne solche Geraete ist die Regel nicht in der Liste, und Befunde,
Stand, Sensor und die Datei sind wie V5 (nur das Feld code nennt V6). Schalter GERAET_ZEUGE unten (Rueckweg: False -> wie V5).
Vorher WAECHTER_V5 (10.12.2026, App 0.12.0, Paket 3 Teil 3a, SCHNITT_49 Abschnitt 1, Zweitpruefer SOLL 1; Rueckweg: ein --zurueck e5612a):
MELDE_MARKER_V2 -- in der App (Umgebung ES_IN_APP=1) schreibt der Waechter NUR mit dem Marker der App (waechter_meldet.json Fassung
WAECHTER_MELDET_V2, meldet true) UND gesetzter ZUSTAND_URL (der Weg ueber das Schreibtor der App); ohne ES_IN_APP (der Rechner) wie V4 nur mit
WAECHTER_MELDET_V1. So ehrt ein aelterer Waechter (V4, App 0.11.0 nach einem Rueckweg) nie einen liegengebliebenen Marker der App, und der
Waechter der App schreibt nie am Schreibtor vorbei. Sonst wie V4.
V4 (06.12.2026, Bauplan S8 Teil 2b "Waechter meldet", Buendel e4112c): der Motor schreibt den Systemcheck-Sensor selbst
(POST /api/states, Name aus der Standort-Tabelle) -- Zustand = Zahl der Befunde, dieselben Attribute wie der YAML-Sensor SYSTEMCHECK_V72
(befunde/hinweise/befund_neu in der Wortliste, ampel, text, stand, die Anzeige-Zeilen, die Merker) plus quelle motor; version
SYSTEMCHECK_V73. Gemeldet wird weiter ueber systemcheck_melder.yaml (befund_neu, Entwarnung, TOT) -- derselbe Meldeweg, eine Ursache, ein
Push. Der Sensor-Block des YAML ist im selben Buendel weg (nie zwei Schreiber). HA-Start: fehlt dem Sensor das Attribut quelle motor
(ein REST-Zustand ueberlebt keinen HA-Neustart), gilt letzter_start = last_changed des Anlauf-Markers. Vergleich: ohne YAML offen.
Schreiben nur mit der Freigabe ~/motor/waechter_meldet.json (MELDE_MARKER_V1; die App startet denselben Code
ohne sie und rechnet nur) und nie, solange der YAML-Sensor frisch rechnet. Rueckweg: ein --zurueck e4112c (YAML zurueck, Template-Reload).
V3 (06.12.2026, Bauplan S8 Teil 2a, Buendel e4112a): der ganze Waechter lesend im Motor -- dazu die Gruppe B
(sieben Regeln mit Vortakt bzw. Merker: Auto-Deckel- und BYD-Rueckfall mit EINE_URSACHE_V2/SPERRE_V1, Kanal der Treiber V68, evcc-Hut V66 mit
HALTEN, Luefter folgt nicht V32, WP zieht Netz V48, WP Kurzlauf V37/V46), C (ISG-Entry: Zustand des Config-Entry ueber POST /api/template, die
Kennung aus der Standort-Tabelle), die Reife (befund_merk/befund_reif/befund_neu wie SYSCHECK_V43/V61) und alle Hinweise. Der Vortakt ist der
eigene vorige Lauf (Feld stand der Datei), nie der YAML-Sensor -- ausser letzter_start (HA-Start), den liest V3 aus dem YAML-Sensor, solange es
ihn gibt (Teil 2b: der Motor erkennt den HA-Start selbst). Verglichen wird je Regel (Befunde), je Hinweis und die Reife (jede neu gereifte
Meldung des YAML hat binnen 12 min eine gleiche im Motor und umgekehrt). Meldet weiter NICHTS. Rueckweg: ein --zurueck e4112a.
V2 (03.12.2026, Buendel e3512c): die Regel wp_sperre (SYSCHECK_V72 WP_ANHALTEN_V1, Schalter wp_sperre_v1) portiert --
eine unlesbare Sperr-Datei der Waermepumpe ist ein Befund, wenn der frische LXC-Zeuge (Attribut wp_sperre, platte.py PLATTE_V11) sie meldet;
angehalten und heil ist still. Die Dateiform bleibt WAECHTER_V1 (DATEI_FASSUNG: der Motor, die App-Probe und der Vorlauf lesen sie;
erster_lauf und Folgen laufen weiter), die Code-Fassung steht im neuen Feld code und in der Log-Zeile. Rueckweg: ein --zurueck e3512c.
V1 (01.12.2026, Bauplan S8 Teil 1, Buendel e3312d): der Waechter im Motor, lesend und parallel zum YAML.

Die Befund-Regeln des HA-Pakets systemcheck.yaml (SYSTEMCHECK_V71) Regel fuer Regel als Python. Teil 1 meldet NICHTS, loest nichts ab
und schreibt nichts an HA oder an Geraete: er liest alle Zustaende (GET /api/states, Zugang aus der Umgebung bzw. ~/.wp_env ueber
basis.zugang -- nie ein Token in Code, Log oder Ausgabe), rechnet die portierten Regeln (Gruppe A, siehe SCHNITT) und vergleicht sie
mit dem Attribut befunde des Systemcheck-Sensors (Name aus der Tabelle): je Regel gleich/anders/offen. Ergebnis atomar nach ~/motor/lauf/waechter.json;
der Motor zeigt es unter GET /api/v1/waechter (MOTOR_V6, WAECHTER_KANAL_V1). Abnahme spaeter: eine Woche gleich.

Namen: Rollen statt Namen. Ein Eingang ist ein Katalog-Schluessel (basis.anlage.ent()/liste(): Rolle, eigen, ableitung) oder ein
Schluessel der Standort-Tabelle ~/motor/waechter_namen.json (WAECHTER_NAMEN_V1; Standort-Datei wie anlage.json, nie im Repository):
dort stehen die Namen, die der Katalog (noch) nicht kennt, Beschriftungen und Text-Bausteine des Standorts. Dieser Code traegt keinen
Entity-Namen eines Standorts. Fehlt ein Name in der Tabelle oder eine Rolle am Standort, ist die Regel "nicht pruefbar: nicht da" --
nie "tot". Ein toter Wert ist nie 0.

Texte: wortgleich zum YAML (ASCII wie dort), verglichen nach derselben Wortliste wie das Attribut befunde (WORTE) und mit Ziffern als #
(eine Minute Versatz zwischen YAML-Takt und Waechter-Takt aendert nur Zahlen). YAML-Texte werden den Regeln per Muster zugeordnet.
Filter HA-treu: float/int/round/as_timestamp/timestamp_custom wie homeassistant.helpers.template (2026.11).

Aufrufe (Interpreter ~/wp/bin/python -B bzw. python3.11):
  waechter.py --cron                     ein Lauf (Takt des Motors, 1-59/5, timeout 240); letzte Zeile 'WAECHTER ...'
  waechter.py --datei Z.json [--uhr ISO] [--namen N.json] [--json]   die Regeln gegen einen Zustands-Auszug (offline, lesend)
  waechter.py --nachlauf MIN             liest ~/motor/lauf/waechter.json: 'NACHLAUF ANDERS n ...' (rc 0 erst nach MIN Minuten Laufzeit)
  waechter.py --selbsttest               ohne Netz, ohne HA, feste Uhr; letzte Zeile 'WAECHTER SELBSTTEST n ok / m FEHL'
"""
import argparse
import ast
import collections
import datetime as dt
import hashlib
import json
import math
import os
import re
import sys
import tempfile
import time
import traceback

VERSION = 'WAECHTER_V34'   # V34 (Paket 67, 29.12.2026): Nicht laden am Hausakku ueber evcc (NICHT_LADEN_V1). V33 (Paket 66, 28.12.2026): Ladeplaene, Heizkurve nachstellen, Holzpause. V32 (Paket 65, 27.12.2026): Solarprognose von evcc in fremder Form, Gesamtzaehler statt Tageswert. V31 (Paket 64, 27.12.2026): ungenutzter Vergleich der Reife entfernt, prueft wie V30. V30 (Paket 63, 27.12.2026): nach einem Neustart keine Fehlalarme. V29 (Paket 61, 26.12.2026): Akku schonen in Stufen. V28 (Paket 57, 25.12.2026): ZEUGE_APP_V1 (die App prueft selbst, was bisher nur der Rechner am Referenzstandort pruefte: Hausakku, Ladeziel und Zusatzakku folgen dem Plan, Not-Aus, Selbst-Aus der Schalter, Speicherplatz). V27 (Paket 55, 25.12.2026): ZEUGE_WEITER_V1 (die Pruefung der Notabschaltung und der Messreihen laeuft auch ohne den alten Rechner weiter). V26 (Paket 54, 25.12.2026): SPERRE_SEIT_V1 (nach dem Ausschalten kein Fehlalarm). V25 (Paket 53, 25.12.2026): GA_WETTER_V1, TEIL_FEHLT_V1 (ein Teil des Plans fehlt), AUSFALL_KLAR_V1 (ein Ausfall, eine Meldung). V24 (Paket 52, 24.12.2026): PREIS_WAECHTER_V1 (die Preisgrenze der App in evcc), RAHMEN_WAECHTER_V1, URLAUB_WUNSCH_V1 (Notgrenze nie ueber der Wunschtemperatur), WAERME_MELDEN_V1 (der gemeinsame Plan wird nicht fertig). V23 (Paket 51, 24.12.2026): ISG_KLAR_V1 (die Verbindung zur Waermepumpe als Satz), EVCC_ABGLEICH_V1 (was in evcc ausgeschaltet sein muss, liest die App selbst). V22 (Paket 50, 24.12.2026): RECHENPAKET_V1 (fehlt das Rechenpaket fuer den gemeinsamen Plan, sagt es der Systemcheck). V21 (Paket 49, 24.12.2026): GILT_NICHT_V1 (Aenderungen der Einrichtung gelten nicht), TEST_FRIST_EVCC_V1, STEHT_SELBST_V1, NUR_ZEIGEN_V1, Merker. V20 (Paket 48, 24.12.2026): PV_ERSTER_WERT_V1 (der Solar-Tageszaehler eines neuen Hauses darf warten, bis die Anlage 3 kWh geliefert hat, hoechstens 7 Tage), LADEZIEL_VORLAUF_V1 (Ladeziel ohne Angabe: Vorlauf bei Frost + 5 K), URLAUB_ALLE_V1, RAHMEN_WARTET_V1 (Autoladen folgt dem Plan nicht), PREISREGEL_FREMD_V1, ABSICHT_GROSS_V1 (Plan wird zu gross), abgelehnter Plan gemeldet (P1-B40), APP_QUELLEN_V1, VORGABE_FEHLT_V1 (soll stellen, hat keinen gueltigen Auftrag), WORTE_GANZ_V1 (Umlaute). V19 (Paket 47, 24.12.2026): EVCC_KANAL_STOPP_V1 (auch STOPP im Kanal zaehlt, zweiter Schreiber in evcc), der Hinweis zum Geraeteprofil bleibt ohne Grund still                     # Code-Fassung (Feld code der Datei, Log-Zeile); V18 LADEN_FEHLT_V1: meldet, wenn der Hausakku trotz Plan nicht aus dem Netz laedt; V17 WAERME_FEHLT_V1: meldet, wenn die Waermepumpe steht, obwohl der Heizung Waerme fehlt; V16 EINGANG_TOT_V1: an Haeusern ohne Rechner meldet er tote und stehende Eingaenge, fehlende Prognose und evcc; V15 OHNE_TEIL_STILL_V1: heizt eine Waermepumpe das Haus, gehoert der Waermeplan immer dazu (Paket 43); V14 REIF_OHNE_NAME_V1, OHNE_TEIL_STILL_V1 (22.12.2026, fremde Haeuser); V13 OHNE_RECHNER_V1; V12 YAML_ABBAU_V1; V11 LADESCHALTER_KURZ_V1 (KANN D); V10 speicher_ladeschalter (LADESCHALTER_KANAL_V1, Verteiler V142); V9 speicher_nachladen (Verteiler V141); V8 UMSCHALT_STAND_V1; V7 GERAET_MELDUNG_V1/FORMEL_ZEUGE_V1; V6 GERAET_ZEUGE_V1
SENSOR_FASSUNG = 'SYSTEMCHECK_V73'           # WAECHTER_V4: Attribut version des Sensors, den der Motor schreibt (V72 war das YAML)
DATEI_FASSUNG = 'WAECHTER_V1'                # Dateiform (Feld fassung): unveraendert seit V1 -- motor.py WAECHTER_FASSUNG prueft sie
NAMEN_DATEI = 'waechter_namen.json'          # neben diesem Skript (live ~/motor/), Standort-Datei
NAMEN_FASSUNG = 'WAECHTER_NAMEN_V1'
AUSGABE = os.path.join('motor', 'lauf', 'waechter.json')   # unter dem Heimordner
YAML_ALTER_MAX_S = 900                       # Systemcheck-Sensor aelter (Attribut stand) -> Vergleich offen (3 x YAML-Takt 5 min)
HA_ZEIT_S = 20                               # Zeitgrenze des einen GET /api/states

# ---- Schwellen und Schalter: dieselben Namen und Werte wie die variables in systemcheck.yaml (SYSTEMCHECK_V72); das Gate vergleicht ----
S = {
    'p_th_soll': 6.5, 'faktor_max_min': 15, 'quellen_max_std': 6, 'heartbeat_max_min': 15, 'sg4_karenz_s': 180, 'lxc_max_min': 45,
    'schatten_max_min': 60, 'dyn_max_std': 26, 'sole_max_min': 15, 'zeuge_max_min': 45, 'pv_tag_max_kwh': 200, 'luefter_max_min': 15,
    'floor_wp_max_min': 30, 'ohm_min_w': 50, 'ohm_frier_min': 15, 'anlauf_min': 15, 'platte_min_gb': 5, 'platz_min_gb': 3, 'd2_leer_pct': 20,
    'd2_schlaf_max_std': 24, 'takt_max_starts': 3, 'takt_frisch_min': 60, 'haenger_min': 75, 'ohne_sg4_min': 10, 'quelle_netz_max_min': 10,
    'quelle_eta_max_min': 60, 'quelle_isg_max_min': 60, 'wunsch_eta_max_min': 15, 'wp_expire_s': 2400, 'wp_verteiler_max_min': 45,
    'wetter_vorrat_min_h': 6, 'influx_max_min': 30, 'sperre_v1': True, 'not_aus_max_h': 12, 'motor_schweigt_v1': True,
    'sg4_auto_off_min_s': 600, 'sg4_auto_off_max_s': 1200, 'byd_schreibfehler_max': 2, 'eco_schreibfehler_max': 2, 'puls_1min_max_min': 16,
    'puls_5min_max_min': 20, 'puls_std_max_min': 180, 'puls_tag_max_min': 1500, 'ausfall_max_min': 120, 'ha_fehler_ab': 1,
    'ha_fehler_befund_min': 60, 'wp_sperre_v1': True,
    # WAECHTER_V3: Gruppe B und Reife (dieselben Namen wie die variables)
    'luefter_folge_min': 15, 'kurzlauf_min': 30, 'kurzlauf_start_s': 600, 'reif_min': 15, 'halte_min': 10, 'melde_anlauf_min': 30,
    'evcc_max_min': 15, 'treiber_plan_max_min': 20, 'eine_ursache_v2': True, 'netz_nachlauf_min': 30,
}
KB_MAX_MIN = 15          # Kreis-Beobachter (im YAML eine lokale Variable kb_max_min)
PREIS_MAX_MIN = 45       # Preisregel (lokal v21max)
TOT = ('unavailable', 'unknown', 'none', '')

# ---- Wortliste am Ausgang (WAECHTER_WORTE_V1 im YAML, REGELN 11.83): dieselbe Folge; Umlaute als chr(), die Datei bleibt ASCII ----
_AE, _OE, _UE, _UUE, _SZ = chr(228), chr(246), chr(252), chr(220), chr(223)
WORTE = [('Waechter', 'W' + _AE + 'chter'), ('Luefter', 'L' + _UE + 'fter'), ('Aussenfuehler', 'Au' + _SZ + 'enf' + _UE + 'hler'),
         ('Fuehler', 'F' + _UE + 'hler'), ('Kaelte', 'K' + _AE + 'lte'), ('Waerme', 'W' + _AE + 'rme'), ('Ueberschuss', _UUE + 'berschuss'),
         ('Rueckfall', 'R' + _UE + 'ckfall'), ('Rueckweg', 'R' + _UE + 'ckweg'), ('Geraete', 'Ger' + _AE + 'te'), ('Zaehler', 'Z' + _AE + 'hler'),
         ('Entitaeten', 'Entit' + _AE + 'ten'), ('Verlaeufe', 'Verl' + _AE + 'ufe'), (' ueber ', ' ' + _UE + 'ber '), ('Temperaturfuehler', 'Temperaturf' + _UE + 'hler'), ('uebrigem Solarstrom', _UE + 'brigem Solarstrom'), ('solange laeuft', 'solange l' + _AE + 'uft'), ('lange schaetzt', 'lange sch' + _AE + 'tzt'),
         ('ueblichen W', _UE + 'blichen W'), ('bitte Geraet und', 'bitte Ger' + _AE + 't und'), ('Unveraendert seit', 'Unver' + _AE + 'ndert seit'), ('laesst sich', 'l' + _AE + 'sst sich'), (' fuers ', ' f' + _UE + 'rs '),
         (' zaehlt', ' z' + _AE + 'hlt'), (' gezaehlt', ' gez' + _AE + 'hlt'), (' geprueft', ' gepr' + _UE + 'ft'), (' pruefbar', ' pr' + _UE + 'fbar'),
         (' pruefen', ' pr' + _UE + 'fen'), (' frueher', ' fr' + _UE + 'her'), (' faellt', ' f' + _AE + 'llt'), (' haengt', ' h' + _AE + 'ngt'),
         (' gestoert', ' gest' + _OE + 'rt'), (' laedt', ' l' + _AE + 'dt'), (' entlaedt', ' entl' + _AE + 'dt'), (' schlaeft', ' schl' + _AE + 'ft'),
         (' traegt', ' tr' + _AE + 'gt'), ('Netzzaehler', 'Netzz' + _AE + 'hler'), ('Aussentemperatur', 'Au' + _SZ + 'entemperatur'), (' unveraendert', ' unver' + _AE + 'ndert'), (' ausserhalb', ' au' + _SZ + 'erhalb'), (' zu gross', ' zu gro' + _SZ), (' gueltigen', ' g' + _UE + 'ltigen'), (' fuer jetzt', ' f' + _UE + 'r jetzt')]

# WORTE_GANZ_V1: ganze Woerter, gross oder klein, nie in entity_ids, Dateinamen und Aufrufen (--ausfuehren). Neue Woerter hier eintragen; der Selbsttest findet, was fehlt.
# Rueckweg: sed -i 's/^WORTE_GANZ = True/WORTE_GANZ = False/' motor/waechter.py
WORTE_GANZ = True
WORTE_UM = '''Ladeplaene fahrplaene ausfaellt verlaengert pruefe ueberfaellig Haushaltsgeraete Haushaltsgeraeten Loeser beschaedigt hinzufuegen Spaetere abfaellt abgestuerzt Abweichungszaehler aelter aeltere aendern aendert Aenderung Aenderungen anhaelt aufgeloest ausfuehren ausgefuehrt ausgeloest ausloesen behaelt beruehrt bestaetigen bestaetigt Bestaetigung dafuer
drueckt druecken Eintraege Eintraegen entfaellt enthaelt entlaedt erfuellt erhoeht erklaert erschoepft faehrt faellig faellt faengt frueh frueher fruehestens fuehrt fuenf fuer fuers
Fuehler geaendert Gebaeude gedaempft gedrueckt Gefaelle gehoeren gehoert geloescht genuegt geprueft Geraet Geraete Geraeten Geraets geschaetzt geschaetzte geschaetzten gestoert
gewaehlt gewaehlten gewuenscht Gesamtzaehler gezaehlt Groesse Gruende gueltig gueltige gueltigen gueltiger gueltiges haelt haengen haengt Heizkoerper hoechste hoechsten hoechstens
Hoechsttemperatur hoeher hoehere juenger juengster Kapazitaet koennen koennte kuehlt kuenftig kuehler Ladegeraet laedt laenger laesst laeufe laeuft Laufluecke loeschen Loesch-Regel Luecke Luecken moeglich
muessen naechste naechsten naechster naechstes Nebengebaeude noetig nuetzt oeffnen Pruefung pruefbar pruefen prueft Raumfuehler Ruecklauf Ruecknahme Rueck-Sync Rueckzug schlaeft Schluessel schuetzt
Sendeluecke spaet spaeter spaetestens Stoerung stoert taeglich Tagesablaeufe traegt Tuer ueber uebergeht ueberholt ueberlaesst uebermorgen uebernehmen uebernimmt uebernommen Ueberschuss
ueberschuessig uebersprungen uebertraegt ueblich uebliche ueblichen uebrig uebrige uebrigen unabhaengig unberuehrt ungeprueft ungueltig ungueltigem unveraendert unvollstaendig urspruengliche
veraendert verfaellt verfuegbar verlaesst vertraegt vollstaendig Waechter waehlen waehlt waehrend waere Waerme waermer Woerter wuerde wuerden zaehlen zaehlt Zaehler zufaellig zurueck
zurueckgebaut zurueckgedreht zurueckgenommen zurueckgesetzt zurueckgestellt Zuruecklesen Zuruecknehmen Zurueckstellen zusaetzlich Zusaetze Zusaetzen Zustaende'''.split()
WORTE_SS = 'aussen Ausreisser ausser ausserhalb Groesse gross grosse grosser heissen heisst liess weiss'.split()
WORTE_ECHT = re.compile(r'(?i)\w*(neue|steuer|dauer|quell|aktuell|zuerst|true|value|virtuell|does)\w*$')   # kein Umlaut (nur fuer den Selbsttest)


def _wort_um(w):
    for a, b in (('Ae', chr(196)), ('Oe', chr(214)), ('Ue', _UUE), ('ae', _AE), ('oe', _OE), ('ue', _UE)):
        w = w.replace(a, b)
    return w


def _gross_klein(w):   # beide Schreibweisen am Wortanfang
    return w[0].lower() + w[1:], w[0].upper() + w[1:]


WORTE_VOR = {g: _wort_um(g) for w in WORTE_UM for g in _gross_klein(w)}
WORTE_VOR.update({g: _wort_um(g.replace('ss', _SZ)) for w in WORTE_SS for g in _gross_klein(w)})
WORTE_ZURUECK = {v: k for k, v in WORTE_VOR.items()}
WORTE_RE, WORTE_ZURUECK_RE = (re.compile(r'(?<![\w./])(?<!--)(%s)(?![\w/]|\.\w)' % '|'.join(sorted(d, key=len, reverse=True))) for d in (WORTE_VOR, WORTE_ZURUECK))


def worte(t):
    for a, b in WORTE:
        t = t.replace(a, b)
    return WORTE_RE.sub(lambda m: WORTE_VOR[m.group()], t) if WORTE_GANZ else t


def worte_fehlen(quellen=None):
    """WORTE_GANZ_V1, nur fuer den Selbsttest: die Texte dieser Datei und der Treiber (ohne deren Tests und Kommentare) -> Woerter, die am Ausgang ohne Umlaut blieben"""
    if quellen is None:
        hier = os.path.dirname(os.path.abspath(__file__))
        basis = os.path.join(os.path.dirname(hier), 'basis')
        quellen = []
        for q in [os.path.abspath(__file__)] + [os.path.join(basis, 'treiber%s.py' % n) for n in ('', '_evcc', '_geraet', '_hausakku', '_ladeziel', '_d2', '_entity', '_ha')]:
            if os.path.exists(q):
                with open(q, encoding='utf-8') as f:
                    quellen.append(f.read())
    aus = set()
    for q in quellen:
        for oben in ast.parse(q).body:
            if not isinstance(oben, (ast.FunctionDef, ast.ClassDef, ast.Assign)) or re.match(r'(?i)_?selbsttest|_?mutanten|_testgeraete|faelle|basis|tab_test|worte', getattr(oben, 'name', '') or getattr(oben.targets[0], 'id', '')):
                continue
            doku = {id(n.body[0].value) for n in ast.walk(oben) if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and isinstance(n.body[0], ast.Expr)}
            for n in ast.walk(oben):
                if isinstance(n, ast.Constant) and isinstance(n.value, str) and ' ' in n.value and id(n) not in doku:
                    aus.update(w for w in re.findall(r'(?<![\w./])(?<!--)[A-Za-z]*(?:[aou]e)[A-Za-z]*(?![\w/]|\.\w)', worte(n.value)) if not WORTE_ECHT.match(w))
    return sorted(aus)


def rueck(t):
    """nur fuer die Zuordnung zu einer Regel (nie fuer den Vergleich): die Wortliste rueckwaerts"""
    t = WORTE_ZURUECK_RE.sub(lambda m: WORTE_ZURUECK[m.group()], t) if WORTE_GANZ else t
    for a, b in reversed(WORTE):
        t = t.replace(b, a)
    return t


def norm(t):
    return re.sub('[0-9]+', '#', t)


# ---- HA-treue Filter (homeassistant.helpers.template, 2026.11) ----
_KEIN = object()


class NichtDa(Exception):
    """ein Eingang ist an diesem Standort nicht da (Rolle nicht zugeordnet, Name nicht in der Tabelle) -> nicht pruefbar"""


def fl(x, d=_KEIN):
    """float-Filter: float(x), sonst d (ohne d: Fehler wie HA)"""
    try:
        return float(x)
    except (ValueError, TypeError, OverflowError):
        if d is _KEIN:
            raise ValueError('float %r' % (x,))
        return d


def ii(x, d=_KEIN):
    """int-Filter (jinja2 do_int mit HA-Rahmen): str -> int(x, 10), sonst int(x); scheitert das: int(float(x)); sonst d"""
    try:
        try:
            return int(x, 10) if isinstance(x, str) else int(x)
        except (TypeError, ValueError):
            return int(float(x))
    except (TypeError, ValueError, OverflowError):
        if d is _KEIN:
            raise ValueError('int %r' % (x,))
        return d


def rnd(x, n=0):
    """round-Filter: Python round; bei 0 Stellen int (wie HA)"""
    v = round(float(x), n)
    return int(v) if n == 0 else v


def isnum(x):
    try:
        v = float(x)
    except (ValueError, TypeError, OverflowError):
        return False
    return math.isfinite(v)


def ts(x, d=_KEIN):
    """as_timestamp: datetime oder ISO-Text (naiv = Ortszeit) -> Sekunden; sonst d"""
    try:
        if isinstance(x, dt.datetime):
            return x.timestamp()
        return dt.datetime.fromisoformat(str(x)).timestamp()
    except (ValueError, TypeError, OverflowError):
        if d is _KEIN:
            raise ValueError('as_timestamp %r' % (x,))
        return d


def tsc(t, f):
    """timestamp_custom(f) in Ortszeit"""
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).astimezone().strftime(f)


def js(x):
    """'| string' bzw. '~' in Jinja"""
    return str(x)


def iso(t):
    """now().isoformat() zur Uhr t (Ortszeit mit Versatz)"""
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).astimezone().isoformat()


def obj(eid):
    return eid.split('.')[1]


def ist_liste(x):
    """Jinja: is iterable and is not string and is not mapping (JSON: Liste)"""
    return isinstance(x, (list, tuple))


# ---- Lage: Zustaende (wie /api/states), Uhr, Namen ----
class Zst:
    __slots__ = ('entity_id', 'state', 'attributes', 'last_changed', 'last_updated')

    def __init__(self, eid, d):
        self.entity_id = eid
        self.state = str(d.get('state'))
        a = d.get('attributes')
        self.attributes = dict(a) if isinstance(a, dict) else {}
        self.last_updated = d.get('last_updated')
        self.last_changed = d.get('last_changed') if d.get('last_changed') is not None else d.get('last_updated')


class Katalog:
    """Katalog-Schluessel ueber basis.anlage (oder eine Attrappe mit ent/liste/katalog und RolleFehlt)"""

    def __init__(self, anlage):
        self.A = anlage

    def kennt(self, k):
        try:
            return k in self.A.katalog()['eintraege']
        except Exception:
            return False

    def ent(self, k):
        try:
            return self.A.ent(k)
        except self.A.RolleFehlt:
            raise NichtDa('Rolle %s ist hier nicht zugeordnet' % k)

    def liste(self, k):
        try:
            return self.A.liste(k)
        except self.A.RolleFehlt:
            raise NichtDa('Rolle %s ist hier nicht zugeordnet' % k)


REF_RE = re.compile(r'^([a-z0-9_]+(?:\.[a-z0-9_]+)?)(?:\[([0-9]+)\])?$')


HOLZ_FELD = 'regler.holz_aus_bis'   # VORHABEN_V1
URLAUB_FELDER = ('regler.urlaub_ab', 'regler.urlaub_bis')   # URLAUB_ALLE_V1 (Paket 48, E310). Rueckweg: = ()

class Lage:
    def __init__(self, zustaende, jetzt, namen=None, katalog=None, vorher=None, extra=None):
        self.Z = zustaende if isinstance(zustaende, dict) else {}
        self.jetzt = float(jetzt)
        self.tab = namen if isinstance(namen, dict) else {}
        self.kat = katalog
        self.vorher = vorher if isinstance(vorher, dict) else {}   # WAECHTER_V3: Vortakt (Feld stand des vorigen Laufs; Attribute des YAML-Sensors)
        self.extra = extra if isinstance(extra, dict) else {}       # WAECHTER_V3: was nicht in /api/states steht (isg_entry: {ne, txt})
        self.bisher = []                                            # WAECHTER_V3: Befund-Texte dieses Takts bis zur laufenden Regel (V68)
        self.riegel = None                                          # WAECHTER_V3 RIEGEL_YAML_V1: befunde/befund_reif fuer V69/V68/V66; None = L.vorher
        self._c = {}
        self._zc = {}

    def riegel_liste(self, k):
        """RIEGEL_YAML_V1: Vortakt der Halte-Riegel (V69 BYD/Auto-Deckel, V68 'kommt nicht an', V66 evcc) -- in der Parallelphase aus dem
        YAML-Sensor, damit eine Minute Versatz nicht verschieden einrastet; sonst (Selbsttest, Gate, Teil 2b) der eigene Vortakt"""
        if isinstance(self.riegel, dict):
            x = self.riegel.get(k)
            return list(x) if ist_liste(x) else []
        return self.vorher_liste(k)

    def vorher_liste(self, k):
        """Vortakt-Attribut als Liste (Jinja: iterable, nicht string, nicht mapping), sonst []"""
        x = self.vorher.get(k)
        return list(x) if ist_liste(x) else []

    # -- Namen --
    def n(self, ref):
        """Eingang -> entity_id. Katalog-Schluessel (mit Punkt, Listen-Rolle mit [i]) oder Tabellen-Schluessel. NichtDa, wenn nicht da."""
        m = REF_RE.match(str(ref))
        if not m:
            raise NichtDa('Verweis %r unlesbar' % (ref,))
        k, idx = m.group(1), m.group(2)
        if '.' in k:
            if self.kat is None:
                raise NichtDa('Katalog nicht lesbar')
            if not self.kat.kennt(k):
                raise NichtDa('Schluessel %s nicht im Katalog' % k)
            if idx is not None:
                l = self.kat.liste(k)
                if int(idx) >= len(l):
                    raise NichtDa('Rolle %s hat hier keinen Eintrag %s' % (k, idx))
                return l[int(idx)]
            return self.eigenes_feld(k, self.kat.ent(k))
        e = (self.tab.get('namen') or {}).get(k)
        if not isinstance(e, str) or not e:
            raise NichtDa('%s steht nicht in der Standort-Tabelle' % k)
        return e

    def eigenes_feld(self, k, e):
        """URLAUB_ALLE_V1: 'Urlaub ab' und 'Urlaub bis' legt die Integration selbst an (Katalog-Feld eid_app), wo es die Helfer nicht gibt. Der Helfer geht vor."""
        if k == HOLZ_FELD and e not in self.Z:   # VORHABEN_V1: "Kein Holz bis" ebenso
            try:
                a = self.kat.A.katalog()['eintraege'][k].get('eid_app')
            except Exception:
                a = None
            return a if isinstance(a, str) and a in self.Z else e
        if k not in URLAUB_FELDER or all(self.kat.ent(x) in self.Z for x in URLAUB_FELDER):   # nur als Paar, wie in der Integration
            return e
        try:
            a = self.kat.A.katalog()['eintraege'][k].get('eid_app')
        except Exception:
            a = None
        return a if isinstance(a, str) and a in self.Z else e

    def n_opt(self, ref):
        try:
            return self.n(ref)
        except NichtDa:
            return None

    def nl(self, k):
        """Listen-Rolle des Katalogs -> [entity_id]"""
        if self.kat is None:
            raise NichtDa('Katalog nicht lesbar')
        if not self.kat.kennt(k):
            raise NichtDa('Schluessel %s nicht im Katalog' % k)
        return list(self.kat.liste(k))

    def liste(self, name):
        l = (self.tab.get('listen') or {}).get(name)
        if not isinstance(l, list) or not l:
            raise NichtDa('Liste %s steht nicht in der Standort-Tabelle' % name)
        return l

    def text(self, name, vorgabe=None):
        t = (self.tab.get('texte') or {}).get(name)
        if isinstance(t, str) and t:
            return t
        if vorgabe is None:
            raise NichtDa('Text %s steht nicht in der Standort-Tabelle' % name)
        return vorgabe

    # -- Zustaende (states.x.y / states() / state_attr() / is_state()) --
    def z(self, eid):
        if eid is None:
            return None
        if eid not in self._zc:
            d = self.Z.get(eid)
            self._zc[eid] = Zst(eid, d) if isinstance(d, dict) else None
        return self._zc[eid]

    def s(self, eid):
        z = self.z(eid)
        return z.state if z is not None else 'unknown'

    def a(self, eid, k):
        z = self.z(eid)
        return z.attributes.get(k) if z is not None else None

    def min_seit(self, t):
        """((jetzt - as_timestamp(t, 0)) / 60) | int"""
        return ii((self.jetzt - ts(t, 0)) / 60)

    def heute(self):
        return tsc(self.jetzt, '%Y-%m-%d')

    # -- gemeinsame Vorrechnungen (wie die Kopfzeilen der Befunde im YAML) --
    def anlauf_min(self):
        """v39am: Minuten seit dem Anlauf-Merker (last_changed); fehlt er -- auch in der Tabelle --: 9999 (kein Schweigen)"""
        if 'anlauf' not in self._c:
            o = self.z(self.n_opt('anlauf'))
            self._c['anlauf'] = self.min_seit(o.last_changed) if o is not None else 9999
        return self._c['anlauf']

    def u55kein(self):
        if 'u55' not in self._c:
            v = self.z(self.n('aus.verteiler'))
            self._c['u55'] = (v is None or self.min_seit(v.last_updated) > S['lxc_max_min']
                              or not js(v.attributes.get('status')).startswith('OK'))
        return self._c['u55']

    def u63(self):
        """-> (ohne_hausakku, ohne_zusatzakku) aus dem Verteiler (SYSCHECK_V63 OHNE_DING_V1)"""
        if 'u63' not in self._c:
            v = self.z(self.n('aus.verteiler'))
            a = js(v.attributes.get('z4b_status')) if v is not None else ''
            b = js(v.attributes.get('delta2_status')) if v is not None else ''
            self._c['u63'] = (a.startswith('OK: kein Hausakku') or a.startswith('OK: kein Akku-Manager'), b.startswith('AUS: kein Zusatzakku'))
        return self._c['u63']

    def waermebedarf_da(self):
        """OHNE_TEIL_STILL_V1: gehoert auch ohne Puffer ein Waermeplan dazu? Heizt eine Waermepumpe das Haus, immer (waermefelder.py rechnet ohne Angabe mit dem ueblichen Haus,
        VORGABE_OHNE_PUFFER_V1), heizt sie nur das Warmwasser, nie; sonst, wenn der Standort einen Waermebedarf nennt. Wirft nie."""
        try:
            D = self.kat.A.dinge('waermespeicher')
            haus = next((str(d['id']) for d in D if d.get('platz') == 'haus' and d.get('id')), None)
            wp = next((d for d in self.kat.A.dinge('waermeerzeuger') if d.get('platz') == 'waermepumpe'), None)
            if haus and wp:
                return haus in [x.strip() for x in str((wp.get('kennwerte') or {}).get('speicher', haus)).split(',')]
            return any(d.get('platz') == 'haus' and any((d.get('kennwerte') or {}).get(k) is not None for k in ('verlust_kw_k', 'heizwaerme_kwh_jahr')) for d in D)
        except Exception:   # noqa: BLE001 -- unlesbar: keine Meldung, die nur geraten ist
            return False

    def nur_wetter(self):
        """GA_WETTER_V1: ohne Puffer und ohne Waermebedarf liefert der Waermeplan hier nur das Wetter (Autofahrten, elektrische Heizungen, Schnee auf den Modulen, Startseite)"""
        return 'puffer' in self.ohne_teile() and ('waermepumpe' in self.ohne_teile() or not self.waermebedarf_da())

    def wetter_folge(self):
        """WETTER_UEBERALL_V1: was an diesem Haus ohne Wetter anders geplant wird -> Satzteil, '' wenn nichts (dann keine Meldung). Unlesbar: die Heizungen wie bisher. Wirft nie."""
        try:
            D = self.kat.A.dinge(); x = []
            au = any(d.get('platz') == 'auto' for d in D) and (self.kat.A.stellweg('evcc_rahmen') or {}).get('steller') == 'eigen'   # nur dann plant die App die Fahrten (vt_15)
            g = [d.get('geraet') or {} for d in D]; hz = any(q.get('waerme') or str(q.get('vorlage')).startswith(('heizkoerper_elektrisch', 'nachtspeicher', 'stromheizung_')) for q in g)
            if au or hz:
                x.append(' und '.join((['Autofahrten'] if au else []) + (['elektrische Heizungen'] if hz else [])) + ' werden ohne Aussentemperatur geplant')
            if any(d.get('platz') == 'pv' for d in D):
                x.append('liegt Schnee auf den Solarmodulen, erwartet der Plan zu viel Solarstrom')
            return ', und '.join(x)
        except Exception:   # noqa: BLE001
            return NUR_WETTER_TEXT

    def ohne_teile(self):
        """OHNE_TEIL_STILL_V1: die Teile, die es an diesem Standort nicht gibt -> set der Plaetze, aus dem Status des Verteilers ('OK . ohne puffer, waermepumpe: ...';
        in HA steht statt des Punktes der Mittelpunkt U+00B7)"""
        v = self.z(self.n('aus.verteiler'))
        m = re.match('OK [.\u00b7] ohne ([a-z_, ]+):', js(v.attributes.get('status'))) if v is not None else None
        return {x.strip() for x in m.group(1).split(',')} if m else set()

    def platte(self):
        """-> (Zustand des LXC-Zeugen oder None, Minuten seit publiziert_um oder 9999). ZEUGE_APP_V1: meldet die App selbst, ist sie ihr eigener Zeuge (basis/zeuge.py)"""
        x = self.extra.get('zeuge')
        if isinstance(x, dict) and getattr(self, 'melder', None) == 'integration':
            return Zst('', {'state': '0', 'attributes': x}), 0
        p = self.z(self.n('aus.platte_frei'))
        return p, (self.min_seit(p.attributes.get('publiziert_um')) if p is not None else 9999)

    def u70(self):
        """SYSCHECK_V70 SPERRE_V1: Lage des Not-Aus aus dem Attribut sperre des LXC-Zeugen. Teil 1 braucht nur Not-Aus-Zeit und Absturz;
        'Hausakku gesperrt' und die gesperrten Stellwege lesen nur die Regeln der Gruppe B (V43/V26/V68) -- sie kommen mit Teil 2."""
        if 'u70' not in self._c:
            p, pm = self.platte()
            s = p.attributes.get('sperre') if p is not None else None
            r = {'ok': False, 'na': 0, 'absturz': [], 's': s, 'pm': pm, 'p': p, 'ha': False, 'gesperrt': []}
            if S['sperre_v1'] and isinstance(s, dict) and pm <= S['lxc_max_min']:
                r['ok'] = True
                r['na'] = ts(s.get('not_aus_seit'), 0) if isinstance(s.get('not_aus_seit'), str) else 0
                a = s.get('aus')
                r['gesperrt'] = list(a) if isinstance(a, dict) else []          # WAECHTER_V3 (Gruppe B): (u70a | list) if mapping
                nl = s.get('nachlauf')
                r['ha'] = r['na'] > 0 or 'hausakku' in r['gesperrt'] or ('hausakku' in nl if ist_liste(nl) else False)
                b = s.get('absturz')
                r['absturz'] = [x for x in b if isinstance(x, str)] if ist_liste(b) else []
            self._c['u70'] = r
        return self._c['u70']


# ---- Regeln (Gruppe A). Jede: Lage -> Liste Texte (ASCII wie im YAML). Muster ordnen YAML-Texte (rueck()) der Regel zu. ----
REGELN = []


def regel(schluessel, *muster):
    def deko(f):
        REGELN.append((schluessel, f, muster))
        return f
    return deko


@regel('isg_entry', r'^Waermepumpe: Ihre Verbindung zu Home Assistant ', r'^WP-Anbindung: ISG-Entry ')
def r_isg_entry(L):   # WP-LESESEITE (MASTER 55), Gruppe C seit WAECHTER_V3: config_entry_attr(<Kennung>, 'state') rechnet HA (POST /api/template)
    L.n('isg_entry')   # Kennung des Config-Entry aus der Standort-Tabelle; fehlt sie: nicht pruefbar
    e = L.extra.get('isg_entry')
    if not (isinstance(e, dict) and isinstance(e.get('ne'), bool) and isinstance(e.get('txt'), str)):
        raise NichtDa('Zustand des Config-Entry nicht gelesen')
    return [e['txt']] if e['ne'] else []


CE_VOR = 'WP-Anbindung: ISG-Entry '   # nur zwischen Vorlage und ce_aus_text


def ce_vorlage(kennung):
    """WAECHTER_V3: die Vorlage, mit der HA den Zweig der ISG-Anbindung genau wie das YAML rechnet (Kennung aus der Tabelle, nie im Code)"""
    k = json.dumps(str(kennung))
    return ("{% set x = config_entry_attr(" + k + ", 'state') %}{{ {'ne': (x != 'loaded'), "
            "'txt': ('" + CE_VOR + "' ~ (x if x is not none else 'FEHLT'))} | to_json }}")


CE_TEXT = {None: 'fehlt', 'loaded': 'steht', 'setup_error': 'laesst sich nicht herstellen (Fehler beim Einrichten)', 'setup_retry': 'kommt gerade nicht zustande, Home Assistant versucht es weiter',
           'setup_in_progress': 'wird gerade aufgebaut', 'not_loaded': 'ist ausgeschaltet oder nicht geladen', 'migration_error': 'laesst sich nach einem Update nicht herstellen',
           'failed_unload': 'liess sich nicht sauber neu laden', 'unload_in_progress': 'wird gerade neu geladen'}   # ISG_KLAR_V1: die Zustaende eines Eintrags in Home Assistant, wie ein Mensch sie versteht


def ce_satz(zustand):
    return 'Waermepumpe: Ihre Verbindung zu Home Assistant ' + (CE_TEXT.get(zustand) or 'steht nicht (%s)' % js(zustand)[:60])


def ce_aus_text(s):
    """Antwort von POST /api/template -> {ne, txt}; sonst None"""
    try:
        d = json.loads(s)
    except (TypeError, ValueError):
        return None
    if isinstance(d, dict) and isinstance(d.get('ne'), bool) and isinstance(d.get('txt'), str):
        z = d['txt'][len(CE_VOR):] if d['txt'].startswith(CE_VOR) else None   # ISG_KLAR_V1: die Vorlage nennt den Zustand von Home Assistant, der Mensch liest den Satz
        return {'ne': d['ne'], 'txt': (d['txt'] if z is None else ce_satz(None if z == 'FEHLT' else z))[:220]}
    return None


def ce_lage(zustand):
    """Selbsttest/Gate: der Zustand des Entry (Text oder None) -> {ne, txt} wie die Vorlage (StrEnum: Vergleich und Text wie der Wert)"""
    return {'ne': zustand != 'loaded', 'txt': ce_satz(zustand)}


@regel('sg_ready', r'^WP-Leseseite tot: ')
def r_sg_ready(L):   # WP-LESESEITE (MASTER 55)
    sg = L.s(L.n('wp.sg_zustand'))
    return [] if sg in ('1', '2', '3', '4') else ['WP-Leseseite tot: sg_ready = ' + sg]


@regel('sg4_schalter', r'^SG4-Schalter ')
def r_sg4_schalter(L):   # SYSCHECK_V50
    esw, esg = L.n('wp.sg4'), L.n('wp.sg_zustand')
    sg, sw = L.s(esg), L.s(esw)
    if sw not in ('on', 'off'):
        return ['SG4-Schalter nicht lesbar: ' + sw]
    if sg in ('1', '2', '3', '4') and ((sw == 'on') != (sg == '4')):
        t = max(ts(L.z(esw).last_changed, 0), ts(L.z(esg).last_changed, 0))
        if L.jetzt - t >= S['sg4_karenz_s']:
            return ['SG4-Schalter ' + sw + ', ISG meldet ' + sg]
    return []


@regel('wp_automationen', r'^[a-z0-9_]+ nicht an: ')
def r_wp_automationen(L):
    out = []
    for k in ('automation_wp_steuerung', 'automation_wp_heartbeat'):
        a = L.n(k)
        if app_fuehrt(L, a):   # UMSCHALT_STAND_V1: die App fuehrt das Geraet, die Regel ist mit Absicht aus
            continue
        if L.s(a) != 'on':
            out.append(obj(a) + ' nicht an: ' + L.s(a))
    return out


@regel('heartbeat', r'^Heartbeat 2\.0')
def r_heartbeat(L):
    if app_fuehrt(L, L.n('automation_wp_heartbeat')):   # UMSCHALT_STAND_V1: den Heartbeat der App prueft geraet_zeuge (Kanal alt)
        return []
    hb = L.a(L.n('automation_wp_heartbeat'), 'last_triggered')
    if hb is None:
        return ['Heartbeat 2.0: noch nie gelaufen']
    m = L.min_seit(hb)
    return ['Heartbeat 2.0 still seit ' + js(m) + ' min'] if m > S['heartbeat_max_min'] else []


@regel('faktor', r'^Faktor(-Sensor |: )')
def r_faktor(L):   # FAKTOR-KETTE (Div. 72/96)
    e = L.n('pv.faktor_7t')
    f_s = L.s(e)
    f = fl(f_s, -1)
    if f < 0:
        return ['Faktor-Sensor tot (' + f_s + ') -> Konsumenten rechnen 0,85']
    out = []
    fst = L.a(e, 'status')
    if fst is None:
        out.append('Faktor: kein status-Attribut')
    elif not js(fst).startswith('ok'):
        out.append('Faktor: ' + js(fst))
    fstand = L.a(e, 'stand')
    if fstand is None:
        out.append('Faktor: kein stand-Attribut')
    else:
        m = L.min_seit(fstand)
        if m > S['faktor_max_min']:
            out.append('Faktor-Sensor eingefroren seit ' + js(m) + ' min')
    return out


@regel('nenner', r'^Nenner (heute|morgen) tot: ', r'^<o:pv_rest_real>( tot: | = )', r'^<o:pv_morgen_real>( tot: | = )')
def r_nenner(L):
    f = fl(L.s(L.n('pv.faktor_7t')), -1)
    fe = 0.85 if f < 0 else min([f, 1.4])
    out = []
    for nk, kk, lab in (('pv.prognose_rest_kwh', 'pv_rest_real', 'heute'), ('pv.prognose_morgen_kwh', 'pv_morgen_real', 'morgen')):
        ne, ke = L.n(nk), L.n(kk)
        n_s, k_s = L.s(ne), L.s(ke)
        if n_s in TOT:
            out.append('Nenner ' + lab + ' tot: ' + n_s)
        elif k_s in TOT:
            out.append(obj(ke) + ' tot: ' + k_s)
        else:
            soll = rnd(fl(n_s, 0) * fe, 2)
            if abs(fl(k_s, 0) - soll) > 0.02:
                out.append(obj(ke) + ' = ' + k_s + ', soll ' + js(soll) + ' (Nenner x ' + js(fe) + ')')
    return out


@regel('pv_zaehler', r'^<L:pv_zaehler> tot: ')
def r_pv_zaehler(L):   # ZAEHLER (WR129_V1)
    sonne = fl(L.a(L.n('sonne'), 'elevation'), -10) > 3 and fl(L.s(L.n('pv_leistung_solarnet')), 0) > 300
    out = []
    for lab, ref, nur_sonne in L.liste('pv_zaehler'):
        st = L.s(L.n(ref))
        if st in TOT and (sonne or not nur_sonne):
            out.append(js(lab) + ' tot: ' + st)
    return out


@regel('fremde_waechter', r'^WR-Ausfall bei Sonne', r'^PV-Prognose seit ', r'^Waechter \S+ tot: ')
def r_fremde_waechter(L):
    out = []
    for k, t in (('wr_ausfall', 'WR-Ausfall bei Sonne (wr_waechter)'), ('pv_prognose_ausfall', 'PV-Prognose seit >12 h nicht live (pv_prognose_waechter)')):
        e = L.n(k)
        ws = L.s(e)
        if ws == 'on':
            out.append(t)
        elif ws != 'off':
            out.append('Waechter ' + obj(e) + ' tot: ' + ws)
    return out


@regel('lxc_frische', r'^LXC [^ :]+(: kein Zeitstempel \(| still seit )')
def r_lxc_frische(L):   # LXC 107 FRISCHE (Falle 18), SYSCHECK_V63
    oh, oz = L.u63()
    out = []
    for lab, ref, attr, ohne in L.liste('lxc'):
        e = L.n(ref)
        if (ohne == 'hausakku' and oh) or (ohne == 'zusatzakku' and oz):
            continue
        t = L.a(e, attr)
        if t is None:
            out.append('LXC ' + js(lab) + ': kein Zeitstempel (' + L.s(e) + ')')
        else:
            m = L.min_seit(t)
            if m > S['lxc_max_min']:
                out.append('LXC ' + js(lab) + ' still seit ' + js(m) + ' min')
    return out


@regel('wp_aufnahme', r'^<o:wp.aufnahme_w>[ :]')
def r_wp_aufnahme(L):   # Div. 87
    e = L.n('wp.aufnahme_w')
    o = obj(e)
    out = []
    wq = L.a(e, 'quelle')
    if wq is None:
        out.append(o + ': kein quelle-Attribut (' + L.s(e) + ')')
    elif js(wq).strip().startswith('AUSFALL'):
        out.append(o + ' ' + js(wq).strip() + ' -> Grundlast rechnet WP = 0 W')
    wst = L.a(e, 'stand')
    if wst is None:
        out.append(o + ': kein stand-Attribut')
    else:
        m = L.min_seit(wst)
        if m > S['faktor_max_min']:
            out.append(o + ' eingefroren seit ' + js(m) + ' min')
    return out


@regel('wp_bedarf', r'^<o:wp.bedarf_heute_kwh> ')
def r_wp_bedarf(L):   # DIV49_V1
    e = L.n('wp.bedarf_heute_kwh')
    bd = L.s(e)
    return [obj(e) + ' ' + bd + ': Mittelwert 24h unlesbar -> Sommer-Block/holz/bad_hk ohne Bedarf'] if bd in TOT else []


@regel('stopp_zaehler', r'^Stopp-Zaehler ')
def r_stopp_zaehler(L):   # MASTER 69.5
    out = []
    for k in ('zaehler.wp_stopp_hart', 'zaehler.wp_stopp_weich', 'counter_stopp_heartbeat'):
        e = L.n(k)
        if L.s(e) in TOT:
            out.append('Stopp-Zaehler ' + obj(e) + ' unlesbar: ' + L.s(e) + ' (Paket wp_stopp_zaehler.yaml?)')
    return out


@regel('open_meteo', r'^Open-Meteo-Prognose ')
def r_open_meteo(L):   # PRUEFPUNKT_PROGNOSE_V1
    l = L.nl('pv.prognose_morgen_daecher_kwh')
    if len(l) != 3:
        raise NichtDa('Prognose je Dach: %d statt 3 Eintraege' % len(l))
    a, b, c = [fl(L.s(e), -1) for e in l]
    out = []
    if a < 0 or b < 0 or c < 0:
        out.append('Open-Meteo-Prognose unlesbar: morgen a/b/c = ' + js(a) + ' / ' + js(b) + ' / ' + js(c))
    if a >= 0 and b >= 0 and c >= 0 and a + b + c <= 0:
        out.append('Open-Meteo-Prognose eingefroren: morgen a+b+c = ' + js(rnd(a + b + c, 2)) + ' kWh')
    return out


@regel('pth_soll', r'^<o:wp_pth_kw> = ')
def r_pth_soll(L):   # SOLLWERTE
    e = L.n('wp_pth_kw')
    p = L.s(e)
    return [obj(e) + ' = ' + p + ', soll ' + js(S['p_th_soll'])] if abs(fl(p, -1) - S['p_th_soll']) > 0.001 else []


@regel('kennfeld', r'^Kennfeld-Quelle ', r'^P_th tot bei laufendem Verdichter')
def r_kennfeld(L):   # KENNFELD-KETTE (Div. 124)
    out = []
    for lab, k in (('Sole', 'isg_sole'), ('Vorlauf', 'isg_vorlauf'), ('Volumenstrom', 'isg_volumenstrom')):
        st = L.s(L.n(k))
        if st in TOT:
            out.append('Kennfeld-Quelle ' + lab + ' tot: ' + st + ' -> COP und P_th still weg')
    pth = L.s(L.n('wp_thermisch_live'))
    if L.s(L.n('wp.verdichter')) == 'on' and pth in TOT:
        out.append('P_th tot bei laufendem Verdichter: ' + pth + ' -> Oktober-Eichung ohne Messwert')
    return out


@regel('aussenfuehler', r'^n-Sensor Aussenfuehler', r'^KEIN Aussenfuehler', r'^nur \S+ von 2 Aussenfuehlern')
def r_aussenfuehler(L):   # MASTER 101
    o = L.z(L.n('aussen_quellen'))
    s = o.state if o is not None else 'none'
    if o is None or s in TOT:
        return ['n-Sensor Aussenfuehler unlesbar: ' + s + ' -> die Zahl der Quellen ist blind']
    if ii(s, -1) == 0:
        return ['KEIN Aussenfuehler lesbar (n = 0) -- Aussentemperatur blind']
    if ii(s, -1) < 2:
        std = (L.jetzt - ts(o.last_changed, 0)) / 3600
        if std > S['quellen_max_std']:
            return ['nur ' + s + ' von 2 Aussenfuehlern ETA/ISG, seit ' + js(rnd(std, 1)) + ' h']
    return []


@regel('pv_guete', r'^<o:regler.pv_guete_p25> = ')
def r_pv_guete(L):   # DIE EINE BANDQUELLE
    e = L.n('regler.pv_guete_p25')
    pg = fl(L.s(e), -1)
    return [obj(e) + ' = ' + L.s(e) + ' (ausserhalb 0,5..1,2) -> Band-Leser auf Ausfallweg'] if (pg < 0.5 or pg > 1.2) else []


@regel('b2_quelle', r'^(<o:regler.wp_bedarf_gerade_a>|<o:regler.wp_bedarf_gerade_b>|<o:regler.wp_heizgrenze>) = ')
def r_b2_quelle(L):   # SYSCHECK_V16 B2_QUELLE_V1
    out = []
    for k, lo, hi in (('regler.wp_bedarf_gerade_a', 50, 200), ('regler.wp_bedarf_gerade_b', 2, 12), ('regler.wp_heizgrenze', 10, 20)):
        e = L.n(k)
        sv = L.s(e)
        if not isnum(sv) or not (lo <= fl(sv) <= hi):
            out.append(obj(e) + ' = ' + sv + ' (unlesbar oder ausserhalb ' + js(lo) + '..' + js(hi) + ') -> Bedarf-Leser auf unknown/ABBRUCH')
    return out


@regel('tagesbedarf', r'^Tagesbedarf-Schatten')
def r_tagesbedarf(L):   # TAGESBEDARF_DYN_V1
    e = L.n('tagesbedarf_dyn')
    o = L.z(e)
    if o is None:
        return ['Tagesbedarf-Schatten FEHLT: ' + e + ' nicht in der Registry (Paket ' + obj(e) + '.yaml?)']
    out = []
    dst = o.attributes.get('stand')
    if dst is not None:
        dh = (L.jetzt - ts(dst, 0)) / 3600
        if dh > S['dyn_max_std']:
            out.append('Tagesbedarf-Schatten seit ' + js(rnd(dh, 1)) + ' h ohne Lauf (Trigger 00:00:30 verpasst?) -> Tage gehen verloren')
        dfs = js(o.attributes.get('fehler'))
        if dfs in ('', 'None', 'none', 'unknown', 'unavailable') or dfs.startswith('FEHLT'):
            out.append('Tagesbedarf-Schatten: Fehlerkanal ' + dfs)
    return out


@regel('delta2', r'^Delta 2 ')
def r_delta2(L):   # Div. 149, SYSCHECK_V34, V60
    oh, oz = L.u63()
    es, ec = L.n('d2.status'), L.n('d2.soc')
    d2 = L.s(es)
    soc = fl(L.s(ec), 100)
    o = L.z(es)
    h = (L.jetzt - ts(o.last_changed, 0)) / 3600 if o is not None else 9999
    if d2.lower() not in ('online', 'on') and not oz:
        if soc > S['d2_leer_pct']:
            return ['Delta 2 offline (' + obj(es) + ' = ' + d2 + ') -> ecoflow_ost_manager im Fail-safe storage, kein Entladen (Div. 149; EcoFlow-App: Delta 2 ins WLAN)']
        if h > S['d2_schlaf_max_std']:
            return ['Delta 2 seit ' + js(ii(rnd(h, 0))) + ' h leer und offline -- wacht nicht auf (Balkon-PV? WLAN? Div. 272)']
    return []


@regel('luefter_politik', r'^Luefter-Politik')
def r_luefter_politik(L):   # SYSCHECK_V15 (urteil) + V25 (Alter, Version)
    e = L.n('luefter_politik')
    out = []
    lu = L.a(e, 'urteil')
    if lu is None:
        out.append('Luefter-Politik: Attribut urteil nicht lesbar (Sensor tot oder Paket weg)')
    elif 'FEHLER' in js(lu):
        out.append('Luefter-Politik: ' + js(lu))
    return out + _luefter_v25(L, e)


def _luefter_v25(L, e):
    lp = L.z(e)
    if lp is None:
        return ['Luefter-Politik: Entity fehlt -- die Automation schaltet nie ein']
    out = []
    m = L.min_seit(lp.last_updated)
    if m > S['luefter_max_min']:
        out.append('Luefter-Politik eingefroren seit ' + js(m) + ' min (Grenze ' + js(S['luefter_max_min']) + ') -- die Automation schaltet AUS, und das sieht aus wie kein Bedarf')
    v = lp.attributes.get('version')
    if v is None or 'LUEFTER_POLITIK_V' not in js(v):
        out.append('Luefter-Politik: fremde Version ' + js(v) + ' -- geprueft wird die FAMILIE, nicht die Nummer (7.7)')
    return out


PV_ERSTER_WERT = True   # PV_ERSTER_WERT_V1; Rueckweg: sed -i 's/^PV_ERSTER_WERT = True/PV_ERSTER_WERT = False/' motor/waechter.py
PV_ERSTER_KWH, PV_ERSTER_TAGE = 3, 7   # so viel hat die Anlage seither geliefert (grobe Gesamtzaehler springen in ganzen kWh), oder so lange ganz ohne Sonne
PV_ERSTER_MERKER = 'pv_erster_wert'    # Feld des Stands {eid, seit, um: letzter Takt, kwh: seither geliefert} -- nur, solange der Zaehler keinen ersten Wert hat


def pv_erster_wert(L):
    """PV_ERSTER_WERT_V1: ein Verbrauchszaehler von Home Assistant hat keine Einheit, bis sich seine Quelle zum ersten Mal aendert (abends eingerichtet: bis zum Morgen).
    Um Mitternacht springt er dabei von unknown auf 0, last_reset auf jetzt, und jeder Neustart setzt last_changed neu: darum ein eigener Merker, der auch Ausfaelle
    des Zaehlers uebersteht. -> der Merker oder None"""
    if PV_ERSTER_MERKER in L._c:
        return L._c[PV_ERSTER_MERKER]
    e, alt, m = L.n_opt('pv.heute_kwh'), L.vorher.get(PV_ERSTER_MERKER), None
    if PV_ERSTER_WERT and _fremd(L) and e is not None:
        o = L.z(e)
        alt = alt if isinstance(alt, dict) and alt.get('eid') == e and _eingang_zahl(alt.get('seit')) and _eingang_zahl(alt.get('um')) else None
        if _pv_wartet(o):
            w = _eingang_w(L.z(L.n_opt('pv.w'))) or 0.0
            m = {'eid': e, 'seit': min(alt['seit'], L.jetzt) if alt else L.jetzt, 'um': L.jetzt,
                 'kwh': round((_eingang_zahl(alt.get('kwh')) or 0.0) + max(w, 0.0) * min(max(L.jetzt - alt['um'], 0), 900) / 3.6e6, 4) if alt else 0.0}
        elif o is None or o.state == 'unavailable':   # Home Assistant startet gerade
            m = alt
    L._c[PV_ERSTER_MERKER] = m
    return m


def _pv_wartet(o):
    return (o is not None and o.state in ('unknown', '0') and o.attributes.get('unit_of_measurement') is None and o.attributes.get('last_valid_state') == 'None'
            and o.attributes.get('last_reset') is not None)


PV_GESAMT_KWH = 1000.0   # GESAMT_TAG_V1 (27.12.2026, fremdes Haus: 22489 kWh "heute"): so viel zaehlt keine Anlage an einem Tag (wie config_flow.GESAMT_AB_KWH)


@regel('pv_wh', r'^<o:pv.heute_kwh>(: | steht auf )')
def r_pv_wh(L):   # SYSCHECK_V15 Div. 139, V39 Anlauf
    if L.anlauf_min() <= S['anlauf_min']:
        return []
    e = L.n('pv.heute_kwh')
    out = []
    u = L.a(e, 'unit_of_measurement')
    m = pv_erster_wert(L)
    if m and _pv_wartet(L.z(e)):
        return [] if m['kwh'] < PV_ERSTER_KWH and L.jetzt - m['seit'] < PV_ERSTER_TAGE * 86400 else [
            obj(e) + ': hat seit dem Einrichten noch keinen Wert -- der Solarertrag von heute ist nicht zu zeigen (zaehlt der Gesamtzaehler des Wechselrichters?)']
    if u is None:
        out.append(obj(e) + (': keine Einheit -- Entity fehlt (Div. 139)' if not _fremd(L) else ': fehlt oder hat keine Einheit -- der Solarertrag von heute ist nicht zu zeigen'))
    elif u != 'kWh':
        out.append(obj(e) + ': Einheit ' + js(u) + ' statt kWh (Div. 139)')
    w = fl(L.s(e), -1)
    if w > PV_GESAMT_KWH and u == 'kWh' and _fremd(L):   # GESAMT_TAG_V1
        out.append(obj(e) + ' steht auf ' + js(w) + ' kWh -- das zaehlt der Zaehler seit der Inbetriebnahme, nicht heute. Die App rechnet den Tag solange aus der PV-Leistung. '
                   'Unter Konfigurieren, Sensor austauschen denselben Zaehler noch einmal waehlen: Dann bildet die App daraus den Wert von heute')
    elif w > S['pv_tag_max_kwh']:
        out.append(obj(e) + ' steht auf ' + js(w) + ' -- ueber ' + js(S['pv_tag_max_kwh']) + ', also Wh statt kWh (Div. 139)')
    return out


@regel('deckel_zeuge', r'^Deckel-Zeuge')
def r_deckel_zeuge(L):   # SYSCHECK_V15 DECKEL-KETTE, V63
    oh, oz = L.u63()
    e = L.n('aus.deckel_zeuge')
    dz = L.s(e)
    if oh:
        return []
    if dz in TOT:
        return ['Deckel-Zeuge: ' + e + ' leer oder tot -- deckel_zeuge.py laeuft nicht, rc- und Pausen-Zweige sind blind']
    m = L.min_seit(dz.split(' | ')[0])
    if m > S['zeuge_max_min'] or m < 0:
        return ['Deckel-Zeuge seit ' + js(m) + ' min ohne Lauf (Grenze ' + js(S['zeuge_max_min']) + ') -- rc- und Pausen-Zweige sind blind']
    if ' | OK' not in dz:
        return ['Deckel-Zeuge meldet: ' + dz]
    return []


@regel('deckel_rc', r'^gen24_soc_set rc=')
def r_deckel_rc(L):
    out = []
    n1 = ii(L.s(L.n('aus.deckel_rc1_heute')), 0)
    if n1 > 0:
        out.append('gen24_soc_set rc=1 heute ' + js(n1) + 'x: Nachlese weicht nach fuenf Versuchen ab, der HA-Spiegel wurde nicht synchronisiert (Div. 150)')
    n2 = ii(L.s(L.n('aus.deckel_rc2_heute')), 0)
    if n2 > 0:
        out.append('gen24_soc_set rc=2 heute ' + js(n2) + 'x: HA-Sync HTTP-Fehler -- der Gen24 ist gesetzt, HA zeigt den alten Stand (Div. 150)')
    return out


@regel('kreis_ng', r'^Kreis-Beobachter(?! Haus)', r'^NG-Arbeitspunkt ', r'^NG-Pumpe: ')
def r_kreis_ng(L):   # SYSCHECK_V17
    e = L.n('kreis_ng')
    o = L.z(e)
    if o is None:
        return ['Kreis-Beobachter FEHLT: ' + e + ' nicht in der Registry (Paket ' + obj(e) + '.yaml weg?) -- NG-Pumpenlaufzeit wird nicht gezaehlt']
    if o.state in TOT:
        return ['Kreis-Beobachter unlesbar: ' + o.state + ' -- NG-Pumpenlaufzeit wird nicht gezaehlt']
    out = []
    st = o.attributes.get('stand')
    if st is None:
        out.append('Kreis-Beobachter: kein stand-Attribut -- sein Alter ist nicht pruefbar')
    else:
        m = L.min_seit(st)
        if m > KB_MAX_MIN or m < 0:
            out.append('Kreis-Beobachter eingefroren seit ' + js(m) + ' min (Grenze ' + js(KB_MAX_MIN) + ') -- die Laufminuten des Tages fehlen')
    for a in ('fehler', 'abweichung', 'pumpe_unbekannt'):
        if o.attributes.get(a) is None:
            out.append('Kreis-Beobachter: kein ' + a + '-Attribut -- der Zweig darauf ist blind (Fassung vor KREIS_BEOBACHTER_V1?)')
    kf = o.attributes.get('fehler')
    if kf is not None and js(kf) != 'OK':
        out.append('Kreis-Beobachter: ' + js(kf))
    ka = o.attributes.get('abweichung')
    if ka is not None and js(ka).strip() != '':
        out.append('NG-Arbeitspunkt weicht vom SOLL ab: ' + js(ka))
    kp = o.attributes.get('pumpe_unbekannt')
    if kp is not None and js(kp).lower() == 'true':
        out.append('NG-Pumpe: unbekannter Rohtext ' + js(o.attributes.get('pumpe_roh')) + ' -- die Laufzeit zaehlt NICHT weiter')
    return out


@regel('kreis_haus', r'^Kreis-Beobachter Haus', r'^Haus-Pumpe: ')
def r_kreis_haus(L):   # SYSCHECK_V18
    e = L.n('kreis_haus')
    o = L.z(e)
    if o is None:
        return ['Kreis-Beobachter Haus FEHLT: ' + e + ' nicht in der Registry (Paket ' + obj(L.n('kreis_ng')) + '.yaml vor V3?) -- die Haus-Pumpenlaufzeit wird nicht gezaehlt']
    if o.state in TOT:
        return ['Kreis-Beobachter Haus unlesbar: ' + o.state + ' -- die Haus-Pumpenlaufzeit wird nicht gezaehlt']
    out = []
    st = o.attributes.get('stand')
    if st is None:
        out.append('Kreis-Beobachter Haus: kein stand-Attribut -- sein Alter ist nicht pruefbar')
    else:
        m = L.min_seit(st)
        if m > KB_MAX_MIN or m < 0:
            out.append('Kreis-Beobachter Haus eingefroren seit ' + js(m) + ' min (Grenze ' + js(KB_MAX_MIN) + ') -- die Laufminuten des Tages fehlen')
    for a in ('fehler', 'pumpe_unbekannt'):
        if o.attributes.get(a) is None:
            out.append('Kreis-Beobachter Haus: kein ' + a + '-Attribut -- der Zweig darauf ist blind (Fassung vor KREIS_BEOBACHTER_V3?)')
    kf = o.attributes.get('fehler')
    if kf is not None and js(kf) != 'OK':
        out.append('Kreis-Beobachter Haus: ' + js(kf))
    kp = o.attributes.get('pumpe_unbekannt')
    if kp is not None and js(kp).lower() == 'true':
        out.append('Haus-Pumpe: unbekannter Rohtext ' + js(o.attributes.get('pumpe_roh')) + ' -- die Laufzeit zaehlt NICHT weiter')
    return out


@regel('raumtemp', r'^Hausmittel ', r'^Raumtemperatur widerspricht sich')
def r_raumtemp(L):   # SYSCHECK_V18 Div. 159
    wm, wi, wa = L.s(L.n('haus_mittel')), L.s(L.n('haus_min')), L.s(L.n('haus_max'))
    if wm in TOT:
        return ['Hausmittel unlesbar: ' + wm + ' -- Raumtemperatur-Anzeige und Bad-Regelung haben keinen Bezug mehr']
    if wi in TOT or wa in TOT:
        return ['Hausmittel lebt, aber Min/Max stehen auf ' + wi + '/' + wa + ' -- das Attribut werte fehlt oder ist leer (Div. 159)']
    m, mi, ma = fl(wm, -999), fl(wi, -999), fl(wa, -999)
    if mi > m + 0.15 or ma < m - 0.15:
        return ['Raumtemperatur widerspricht sich: min ' + js(mi) + ' / mittel ' + js(m) + ' / max ' + js(ma) + ' -- zwei Fuehlerlisten statt einer (Div. 159)']
    return []


@regel('kennlinie', r'^Kennlinie ')
def r_kennlinie(L):   # SYSCHECK_V19 Div. 158
    p = L.n('aus.zeitreihe_plan_48h')
    ks = L.a(p, 'kennlinie_status')
    if ks is None:
        return ['Kennlinie fehlt: Plan-Sensor hat kein Attribut kennlinie_status -- deckel_politik rechnet den ALTEN Weg, der Fixpunkt ist inaktiv (Div. 158)']
    if ks != 'OK':
        return ['Kennlinie meldet ' + js(ks) + ' -- deckel_politik rechnet den ALTEN Weg, der Fixpunkt ist inaktiv (Div. 158)']
    n = sum(1 for k in ('engpass_70', 'engpass_80', 'engpass_90', 'engpass_100', 'netz_70', 'netz_80', 'netz_90', 'netz_100') if L.a(p, k) is None)
    if n > 0:
        return ['Kennlinie meldet OK, aber ' + js(n) + ' von 8 Feldern fehlen (engpass_/netz_ 70..100) -- deckel_politik faellt still auf den alten Weg zurueck (Div. 158)']
    return []


@regel('preisregel', r'^Preisregel')
def r_preisregel(L):   # SYSCHECK_V21 Div. 169
    if L.n_opt('automation_wp_steuerung') is None:   # PREISREGEL_FREMD_V1: der Rang war nur fuer sie da. Fehlende Preise meldet an jedem Haus der Eingang 'Strompreis'
        return []
    p = L.n('aus.zeitreihe_plan_48h')
    pu = L.a(p, 'publiziert_um')
    alt = 9999 if pu is None else L.min_seit(pu)
    if alt > PREIS_MAX_MIN:
        return []
    s = L.a(p, 'wp_rang_status')
    if s is None:
        return ['Preisregel fehlt: Plan-Sensor hat kein Attribut wp_rang_status -- der Sommer-Block liegt wieder starr auf dem Uhrzeitfenster (Div. 169)']
    t = js(s)
    if t[:7] == 'FEHLER:':
        return ['Preisregel gestoert: ' + t + ' -- der Sommer-Block faellt still auf das Uhrzeitfenster zurueck (Div. 169)']
    if t[:10] == 'AUS: preis':
        return ['Preisregel ohne Preise: ' + t + ' -- die Rangfolge ruht, es gilt das Uhrzeitfenster (Div. 169)']
    out = []
    if t == 'OK':
        tag = L.a(p, 'wp_rang_tag')
        if js(tag) != L.heute():
            out.append('Preisregel: wp_rang_tag ' + js(tag) + ' ist nicht heute -- der Leser verwirft den Rang und nimmt das Uhrzeitfenster (Div. 169)')
        r = L.a(p, 'wp_rang')
        if r is None or len(r) == 0:
            out.append('Preisregel widerspricht sich: Status OK, aber wp_rang ist leer -- der Sommer-Block nimmt das Uhrzeitfenster (Div. 169)')
    return out


@regel('kpi', r'^KPI-Kachel ')
def r_kpi(L):   # SYSCHECK_V24, V64
    oh, oz = L.u63()
    deckel = L.n_opt('akku.deckel_effektiv')
    out = []
    for lab, ref in L.liste('kpi'):
        e = L.n(ref)
        ks = L.s(e)
        if ks in TOT and not (oh and e == deckel):
            out.append("KPI-Kachel '" + js(lab) + "' blind: " + e + ' ist ' + ks + ' -- die Leiste zeigt einen Strich, sonst meldet es nichts')
    return out


@regel('luefter_tor', r'^Luefter Tor-Sperre')
def r_luefter_tor(L):   # SYSCHECK_V25, V30
    lt = L.z(L.n('luefter_tor'))
    if lt is None:
        return ['Luefter Tor-Sperre: Entity fehlt -- die Automation faellt auf gesperrt, der Luefter laeuft nie']
    out = []
    m = L.min_seit(lt.last_updated)
    if m > S['luefter_max_min']:
        out.append('Luefter Tor-Sperre eingefroren seit ' + js(m) + ' min (Grenze ' + js(S['luefter_max_min']) + ') -- die Automation schaltet AUS')
    if lt.attributes.get('sperre') is None:
        out.append('Luefter Tor-Sperre: Attribut sperre fehlt -- die Automation faellt auf gesperrt')
    if 'FEHLER' in js(lt.attributes.get('urteil')) and L.anlauf_min() > S['anlauf_min']:
        out.append('Luefter Tor-Sperre: ' + js(lt.attributes.get('urteil')))
    v = lt.attributes.get('version')
    if v is None or 'LUEFTER_TOR_V' not in js(v):
        out.append('Luefter Tor-Sperre: fremde Version ' + js(v) + ' (FAMILIE, 7.7)')
    return out


@regel('luefter_kreisfolge', r'^Luefter Kreisfolge')
def r_luefter_kreisfolge(L):   # SYSCHECK_V25
    lk = L.z(L.n('luefter_kreisfolge'))
    if lk is None:
        return []
    out = []
    m = L.min_seit(lk.last_updated)
    if m > S['luefter_max_min']:
        out.append('Luefter Kreisfolge eingefroren seit ' + js(m) + ' min -- Grund 2 faellt weg (Grund 1 traegt weiter); 250-500 kWh_th je Winter haengen daran')
    if js(lk.attributes.get('kreis_roh')) == 'FEHLT':
        out.append('Luefter Kreisfolge: der Kreiszeuge fehlt -- Grund 2 kann nie ausloesen')
    d = fl(lk.attributes.get('deckel'), -1)
    if d < 10.0 or d > 20.0:
        out.append('Luefter Kreisfolge: Deckel ' + js(d) + ' ausserhalb 10..20 -- ' + L.n('luefter_kreis_max') + ' nicht gesetzt, Grund 2 aus')
    v = lk.attributes.get('version')
    if v is None or 'LUEFTER_KREISFOLGE_V' not in js(v):
        out.append('Luefter Kreisfolge: fremde Version ' + js(v) + ' (FAMILIE, 7.7)')
    return out


@regel('luefter_ueberschuss', r'^Luefter Ueberschuss')
def r_luefter_ueberschuss(L):   # SYSCHECK_V33
    lu = L.z(L.n('luefter_ueberschuss'))
    if lu is None:
        return []
    out = []
    m = L.min_seit(lu.last_updated)
    if m > S['luefter_max_min']:
        out.append('Luefter Ueberschuss eingefroren seit ' + js(m) + ' min -- Grund 3 faellt weg (Grund 1 und 2 tragen weiter)')
    v = lu.attributes.get('version')
    if v is None or 'LUEFTER_UEBERSCHUSS_V' not in js(v):
        out.append('Luefter Ueberschuss: fremde Version ' + js(v) + ' (FAMILIE, 7.7)')
    return out


@regel('luefter_aktor', r'^Luefter-Aktor', r'^Luefter-Automat')
def r_luefter_aktor(L):   # SYSCHECK_V25
    ea, eb = L.n('luefter_aktor'), (None if YAML_ABBAU else L.n('luefter_automat'))   # YAML_ABBAU_V1: der Name des Automaten darf fehlen
    out = []
    x = L.z(ea)
    if x is None:
        out.append('Luefter-Aktor: ' + ea + ' fehlt -- die Automation schaltet ins Leere')
    elif x.state in TOT:
        out.append('Luefter-Aktor ist ' + x.state + ' -- der Shelly Plus 1PM Mini ist nicht erreichbar, es wird nicht geluftet')
    if YAML_ABBAU:   # YAML_ABBAU_V1: der Automat ist weg, die App schaltet den Luefter (geraet_zeuge prueft ihren Kanal)
        return out
    a = L.z(eb)
    if app_fuehrt(L, eb):   # UMSCHALT_STAND_V1: die App schaltet den Luefter, die Automation ist mit Absicht aus
        return out
    if a is None:
        out.append('Luefter-Automat: die Automation fehlt -- niemand schaltet den Aktor (13b.20)')
    elif a.state != 'on':
        out.append('Luefter-Automat ist ' + a.state + ' -- der Luefter wird nicht mehr geschaltet (' + L.text('luefter_schalter') + ', nicht diese Automation)')
    return out


@regel('auto_deckel', r'^Auto-Deckel(: byd_manager ohne | fehler)')
def r_auto_deckel(L):   # SYSCHECK_V26 (ohne den Rueckfall-Zweig: Gruppe B)
    m = L.z(L.n('aus.byd_manager_modus'))
    if m is None or m.state in TOT:
        return []
    b = m.attributes.get('auto_deckel_betrieb')
    if b is None:
        return ['Auto-Deckel: byd_manager ohne auto_deckel_betrieb -- Fassung vor AUTO_DECKEL_V1 (Rueckweg gefahren?), beim Laden sperrt F1']
    if js(b).startswith('fehler'):
        return ['Auto-Deckel ' + js(b) + ' -- beim Laden sperrt F1 wie frueher']
    return []


def _u69(L):
    """SYSCHECK_V69 EINE_URSACHE_V2: (Minuten seit dem Lauf des Verteilers oder 9999, BYD-Rueckfall im Vortakt, Auto-Deckel-Rueckfall im Vortakt)"""
    if 'u69' not in L._c:
        v = L.z(L.n('aus.verteiler'))
        vb = [js(a) for a in L.riegel_liste('befunde')]
        L._c['u69'] = (L.min_seit(v.last_updated) if v is not None else 9999, any(a.startswith('BYD-Manager im R') for a in vb),
                       any(a.startswith('Auto-Deckel scharf, aber im R') for a in vb))
    return L._c['u69']


@regel('auto_deckel_rueckfall', r'^Auto-Deckel scharf, aber im R')
def r_auto_deckel_rueckfall(L):   # SYSCHECK_V26 Rueckfall-Zweig + V69 EINE_URSACHE_V2 + V70 SPERRE_V1 (Gruppe B seit WAECHTER_V3)
    m = L.z(L.n('aus.byd_manager_modus'))
    if m is None or m.state in TOT or m.attributes.get('auto_deckel_betrieb') != 'scharf-rueckfall':
        return []
    a = L.z(L.n_opt('anlauf'))
    if not ((a is None or (L.jetzt - ts(a.last_changed, 0)) / 60 > 20) and not L.u55kein()):
        return []
    if L.u70()['ha']:
        return []
    vm, _, ad = _u69(L)
    if not (not S['eine_ursache_v2'] or vm <= S['treiber_plan_max_min'] or ad):
        return []
    return ['Auto-Deckel scharf, aber im Rueckfall (' + js(m.attributes.get('auto_deckel_grund')) + ') -- beim Laden sperrt F1']


@regel('auto_freigabe', r'^Freigabe fuers Auto: ')
def r_auto_freigabe(L):   # SYSCHECK_V26/V41
    a = L.a(L.n('aus.verteiler'), 'auto_frei')
    if 'hausakku' in L.ohne_teile():   # OHNE_TEIL_STILL_V1: ohne Hausakku gibt es nichts freizugeben
        return []
    return ['Freigabe fuers Auto: ' + js(a.get('auto_fehler'))] if (isinstance(a, dict) and a.get('auto_fehler') != 'OK') else []


@regel('regler_grenze', r'^Regler-Grenze')
def r_regler_grenze(L):   # SYSCHECK_V27
    m = L.z(L.n('aus.byd_manager_modus'))
    if m is None or m.state in TOT:
        return []
    b = m.attributes.get('regler_betrieb')
    if b is None:
        return ['Regler-Grenze: byd_manager ohne regler_betrieb -- Fassung vor ENTLADE_BM_V1 (Rueckweg gefahren?)']
    if js(b).startswith('fehler'):
        return ['Regler-Grenze ' + js(b) + ' -- kein Regler-Fenster, der Akku entlaedt frei']
    return []


@regel('floor_wp', r'^Floor WP')
def r_floor_wp(L):   # SYSCHECK_V27, V64
    oh, oz = L.u63()
    e = L.n('akku.floor_wp')
    f = L.z(e)
    if oh:
        return []
    if f is None:
        return ['Floor WP: Entity fehlt -- ' + obj(e) + '.yaml weg? (die WP-Leser fallen auf 100 %)']
    if f.state in TOT:
        return ['Floor WP unlesbar: ' + f.state]
    if not js(f.attributes.get('version')).startswith('FLOOR_WP_V'):
        return ['Floor WP: fremde Version ' + js(f.attributes.get('version')) + ' (FAMILIE FLOOR_WP_V, 7.7)']
    q = js(f.attributes.get('quelle'))
    a = L.min_seit(f.last_changed)
    if q.startswith('FAIL-SAFE') and a > S['floor_wp_max_min']:
        return ['Floor WP im Fail-safe seit ' + js(a) + ' min (' + q + ') -- die WP bekommt keinen Akku']
    return []


@regel('ohmpilot', r'^Ohmpilot-Leistung ')
def r_ohmpilot(L):   # SYSCHECK_V28
    o = L.z(L.n('heizstab.w'))
    if o is None or o.state in TOT or not (fl(o.state, 0) > S['ohm_min_w']):
        return []
    a = L.min_seit(o.last_changed)
    if a > S['ohm_frier_min']:
        return ['Ohmpilot-Leistung steht seit ' + js(a) + ' min bei ' + o.state + ' W -- eingefroren? WP-Start und -Stopp rechnen damit, Netzbezug bleibt verdeckt (Div. 228)']
    return []


def v32_soll(L):
    """SYSCHECK_V33: Spiegel von luefter_automat.yaml (LUEFTER_AUTOMAT_V4, soll) -- 'an' oder 'aus'"""
    if 'v32' not in L._c:
        p, t = L.z(L.n('luefter_politik')), L.z(L.n('luefter_tor'))
        k, k3 = L.z(L.n('luefter_kreisfolge')), L.z(L.n('luefter_ueberschuss'))
        u = p.attributes.get('urteil') if p is not None else None
        sp = t.attributes.get('sperre') if t is not None else None
        uk = k.attributes.get('urteil') if k is not None else None
        u3 = k3.attributes.get('urteil') if k3 is not None else None
        alter = [9999 if o is None else (L.jetzt - ts(o.last_updated, 0)) / 60 for o in (p, t, k, k3)]
        g1 = isinstance(u, str) and u.split('|')[0].strip() == 'an'
        g2 = isinstance(uk, str) and uk.split('|')[0].strip() == 'an' and alter[2] <= S['luefter_max_min']
        g3 = isinstance(u3, str) and u3.split('|')[0].strip() == 'an' and alter[3] <= S['luefter_max_min']
        L._c['v32'] = 'an' if (L.s(L.n('luefter_automatik')) == 'on' and (g1 or g2 or g3) and sp is not None and js(sp).lower() == 'false'
                               and alter[0] <= S['luefter_max_min'] and alter[1] <= S['luefter_max_min']) else 'aus'
    return L._c['v32']


def luefter_soll_seit(L):
    """Merker des Waechters (Attribut luefter_soll_seit): seit wann v32_soll an ist, sonst '-' -- gerechnet NACH den Befunden (wie das Attribut)"""
    if YAML_ABBAU:   # YAML_ABBAU_V1: kein Spiegel des Automaten mehr
        return '-'
    alt = L.vorher.get('luefter_soll_seit')
    return ((alt if ts(alt, 0) > 0 else iso(L.jetzt)) if v32_soll(L) == 'an' else '-')


@regel('luefter_folge', r'^Luefter folgt der Politik nicht')
def r_luefter_folge(L):   # SYSCHECK_V32 (1), Gruppe B seit WAECHTER_V3 (Merker luefter_soll_seit aus dem Vortakt)
    x = L.z(L.n('luefter_aktor'))
    xs = x.state if x is not None else 'fehlt'
    xm = L.min_seit(x.last_changed) if x is not None else 0
    st = ts(L.vorher.get('luefter_soll_seit'), 0)
    if v32_soll(L) == 'an' and st > 0 and xs == 'off':
        m = ii((L.jetzt - st) / 60)
        if m > S['luefter_folge_min'] and xm > S['luefter_folge_min']:
            return ['Luefter folgt der Politik nicht: Soll an seit ' + js(m) + ' min, Aktor aus seit ' + js(xm) + ' min -- der Automat schaltet nicht (Falle 33)']
    return []


@regel('platte', r'^Platte knapp: ')
def r_platte(L):   # SYSCHECK_V32 (2)
    out = []
    for lab, ref in L.liste('platte'):
        v = L.s(L.n(ref))
        if v not in TOT and fl(v, 9999) < S['platte_min_gb']:
            out.append('Platte knapp: ' + js(lab) + ' ' + v + ' GB frei (Grenze ' + js(S['platte_min_gb']) + ' GB)')
    return out


@regel('wp_taktet', r'^WP taktet: ')
def r_wp_taktet(L):   # SYSCHECK_V35, V65
    e = L.z(L.n('starts_echt'))
    ok = e is not None and e.attributes.get('tag') == L.heute() and isnum(e.state)
    n = ii(e.state, -1) if ok else ii(L.s(L.n('starts_heute')), -1)
    c = L.z(L.n('wp.verdichter'))
    cm = L.min_seit(c.last_changed) if c is not None else 9999
    if n > S['takt_max_starts'] and cm <= S['takt_frisch_min']:
        return ['WP taktet: ' + js(n) + ' Verdichterstarts heute (Grenze ' + js(S['takt_max_starts']) + '), letzter Wechsel vor ' + js(cm) + ' min -- Lauf-Protokoll lesen']
    return []


@regel('wp_haengt', r'^WP-Sitzung haengt')
def r_wp_haengt(L):   # SYSCHECK_V36
    if STEHT_SELBST and _fremd(L):   # ohne eigenen Stopp ist 'Kontakt an, Verdichter aus' der Normalfall: sie ist an ihrem Ladeziel. Steht sie zu Unrecht, sagt es waerme_fehlt
        return []
    s, c = L.z(L.n('wp.sg4')), L.z(L.n('wp.verdichter'))
    if s is None or c is None or s.state != 'on' or c.state != 'off':
        return []
    t1, t2 = ts(s.last_changed, 0), ts(c.last_changed, 0)
    m = ii((L.jetzt - max(t1, t2)) / 60)
    if m > S['haenger_min']:
        return ['WP-Sitzung haengt: SG4 an seit ' + tsc(t1, '%H:%M') + ', Verdichter aus seit ' + tsc(t2, '%H:%M') + ' -- ' + js(m) + ' min unveraendert (Grenze ' + js(S['haenger_min']) + '); der Stopp greift nicht -- SG4 von Hand aus, Lauf-Protokoll lesen']
    return []


@regel('wp_kurzlauf', r'^WP Kurzlauf')
def r_wp_kurzlauf(L):   # SYSCHECK_V37 + V46 SITZUNG_KURZ_V1, Gruppe B seit WAECHTER_V3 (letzter_start = HA-Start)
    v37 = L.z(L.n('wp_letzter_verdichterlauf'))
    v37d = fl(v37.state, 9999) if (v37 is not None and v37.state not in TOT) else 9999
    v37a = ts(v37.attributes.get('start'), 0) if v37 is not None else 0
    v37e = ts(v37.attributes.get('ende'), 0) if v37 is not None else 0
    v37h = ts(L.vorher.get('letzter_start'), 0)
    v46 = L.z(L.n('wp_letzte_sitzung'))
    v46d = fl(v46.state, 9999) if (v46 is not None and v46.state not in TOT) else 9999
    v46a = ts(v46.attributes.get('start'), 0) if v46 is not None else 0
    v46e = ts(v46.attributes.get('ende'), 0) if v46 is not None else 0
    k = v46d < S['kurzlauf_min'] and v46a > v37h + S['kurzlauf_start_s']
    o = v37 is not None and v37.attributes.get('sg4_an') == False and v37a > v46e + 60   # noqa: E712 (wie Jinja: == false)
    ko = o and v37d < S['kurzlauf_min'] and v37a > v37h + S['kurzlauf_start_s']
    out = []
    if k and (L.jetzt - v46e) / 60 <= S['takt_frisch_min']:
        out.append('WP Kurzlauf: Sitzung ' + js(rnd(v46d, 1)) + ' min (' + tsc(v46a, '%H:%M') + '-' + tsc(v46e, '%H:%M') + ', Grenze ' + js(S['kurzlauf_min'])
                   + ' min) -- Startlage im Lauf-Protokoll lesen')
    if ko and (L.jetzt - v37e) / 60 <= S['takt_frisch_min']:
        out.append('WP Kurzlauf ohne SG4: Verdichter ' + js(rnd(v37d, 1)) + ' min (' + tsc(v37a, '%H:%M') + '-' + tsc(v37e, '%H:%M') + ', Grenze '
                   + js(S['kurzlauf_min']) + ' min) -- die WPM lief von sich aus')
    return out


@regel('sole', r'^Sole-Fuehler ')
def r_sole(L):   # SYSCHECK_V38, V28
    c, so = L.z(L.n('wp.verdichter')), L.z(L.n('isg_sole'))
    if c is None or c.state != 'on' or so is None or so.state in TOT:
        return []
    cm, sm = L.min_seit(c.last_changed), L.min_seit(so.last_updated)
    v, p = L.z(L.n('isg_vorlauf')), L.z(L.n('wp.puffer_c'))
    nm = min([L.min_seit(v.last_updated) if v is not None else 9999, L.min_seit(p.last_updated) if p is not None else 9999])
    g = S['sole_max_min']
    if cm > g and sm > g and nm > g:
        return ['Sole-Fuehler seit ' + js(sm) + ' min unveraendert, Vorlauf und Puffer seit ' + js(nm) + ' min, bei laufendem Verdichter (seit ' + js(cm) + ' min) -- Modbus eingefroren? (Div. 124)']
    return []


@regel('wp_ohne_sg4', r'^WP heizt ohne SG4')
def r_wp_ohne_sg4(L):   # SYSCHECK_V43 (a)
    ma = L.s(L.n('wp_manager_aktiv')) == 'on'
    s, c = L.z(L.n('wp.sg4')), L.z(L.n('wp.verdichter'))
    if not (ma and s is not None and c is not None and s.state == 'off' and c.state == 'on'):
        return []
    t1, t2 = ts(s.last_changed, 0), ts(c.last_changed, 0)
    if (L.jetzt - max(t1, t2)) / 60 > S['ohne_sg4_min']:
        return ['WP heizt ohne SG4: Verdichter an seit ' + tsc(t2, '%H:%M') + ', SG4 aus seit ' + tsc(t1, '%H:%M') + ' -- die WPM folgt dem Stopp nicht (Ruhewerte nicht angekommen?), Netzstrom droht']
    return []


@regel('netz_waechter', r'^WP-Netzbezug-Waechter ')
def r_netz_waechter(L):   # SYSCHECK_V43 (der Teil ohne Merker; 'WP zieht Netz' ist Gruppe B)
    e = L.n('wp_netzbezug_dauer')
    n = L.z(e)
    if n is None or n.state not in ('on', 'off'):
        return ['WP-Netzbezug-Waechter fehlt oder unlesbar (' + e + ': ' + (n.state if n is not None else 'fehlt') + ') -- Netzstrom der WP bliebe still']
    return []


def netz_ok_zuletzt(L):
    """SYSCHECK_V48 NETZ_WP_V1 + V49: wann zuletzt BEIDE Schluessel standen (Holz aus bis bzw. Urlaub bis aktiv UND frischer Plan mit
    wp_freigabe_netz 'ja' fuer dieses oder das naechste Viertel) -- jetzt, sonst der Merker des Vortakts, sonst ''"""
    if 'v48' not in L._c:
        j = L.jetzt
        hab = fl(L.a(L.n('regler.holz_aus_bis'), 'timestamp'), 0)
        v = L.z(L.n('aus.verteiler'))
        vf = v is not None and (j - ts(v.attributes.get('stand'), 0)) / 60 <= 30 and js(v.attributes.get('status')).startswith('OK')
        uab = fl(L.a(L.n('regler.urlaub_bis'), 'timestamp'), 0)
        uba = fl(L.a(L.n('regler.urlaub_ab'), 'timestamp'), 9999999999)
        ok = (((hab > j and hab <= j + 31 * 86400) or (uab > j and uab <= j + 31 * 86400 and uba < uab and j >= uba - fl(L.s(L.n('regler.urlaub_auslauf_h')), 6) * 3600))
              and vf and (v.attributes.get('wp_freigabe_netz') == 'ja' or v.attributes.get('wp_freigabe_netz_naechste') == 'ja'))
        alt = L.vorher.get('netz_ok_zuletzt')
        L._c['v48'] = iso(j) if ok else (alt if (isinstance(alt, str) and ts(alt, 0) > 0) else '')
    return L._c['v48']


@regel('wp_zieht_netz', r'^WP zieht Netz: ')
def r_wp_zieht_netz(L):   # SYSCHECK_V43 + V48 NETZ_WP_V1, Gruppe B seit WAECHTER_V3 (Merker netz_ok_zuletzt)
    frei = (L.jetzt - ts(netz_ok_zuletzt(L), 0)) / 60 <= S['netz_nachlauf_min']
    n = L.z(L.n('wp_netzbezug_dauer'))
    if n is None or n.state != 'on' or frei:
        return []   # fehlt/unlesbar meldet netz_waechter (Gruppe A)
    return ['WP zieht Netz: ' + L.s(L.n('wp_netzbezug_leistung')) + ' W, ueber 300 W seit ' + tsc(ts(n.last_changed, 0) - 600, '%H:%M')
            + ' -- harte Regel verletzt, der Stopp greift nicht']


def wp_im_haus():
    """VORHABEN_V1: hat das Haus eine Waermepumpe? Unklar -> ja (der bisherige Wortlaut). Wirft nie."""
    try:
        from basis import anlage
        return any(d.get('platz') == 'waermepumpe' for d in anlage.dinge('waermeerzeuger'))
    except Exception:   # noqa: BLE001
        return True


@regel('holz_aus', r'^Kein Holz bis .*(nicht allein|ohne Holz reicht)')
def r_holz_aus(L):   # SYSCHECK_V48 NETZ_WP_V1
    h = fl(L.a(L.n('regler.holz_aus_bis'), 'timestamp'), 0)
    v = L.z(L.n('aus.verteiler'))
    w = v.attributes.get('wp_netz') if v is not None else None
    j = L.jetzt
    if (h > j and h <= j + 31 * 86400 and isinstance(w, dict) and w.get('aktiv') and w.get('reicht') == False   # noqa: E712 (wie Jinja: == false)
            and (j - ts(v.attributes.get('stand'), 0)) / 60 <= 30):
        return ['Kein Holz bis ' + tsc(h, '%d.%m. %H:%M') + ': ' + ('die W\u00e4rmepumpe schafft es voraussichtlich nicht allein' if wp_im_haus() else 'ohne Holz reicht die W\u00e4rme voraussichtlich nicht') + ', ab ' + js(w.get('luecke_ab') or 'bald') + ' wird es zu kalt. Holz nachlegen oder die Zeit auf der Seite k\u00fcrzen']
    return []


def _urlaub_app(L):
    """URLAUB_ALLE_V1 -> None, wo die Helfer gelten; sonst {'ab', 'bis', 'plan': Attribut urlaub des frischen Plans oder None, 'grenze'} -- die Felder legt die Integration an."""
    e = L.n('regler.urlaub_bis')
    if not e.startswith('datetime' + '.'):
        return None
    v = L.z(L.n('aus.verteiler'))
    f = v is not None and (L.jetzt - ts(v.attributes.get('stand'), 0)) / 60 <= 30 and js(v.attributes.get('status')).startswith('OK')
    alt = v.attributes.get('urlaub') if v is not None else None; a = alt if f else None
    a = a if isinstance(a, dict) and a.get('aktiv') else None
    return {'ab': fl(L.a(L.n('regler.urlaub_ab'), 'timestamp'), 0), 'bis': fl(L.a(e, 'timestamp'), 0), 'plan': a, 'grenze': fl(alt.get('notgrenze_c') if isinstance(alt, dict) and alt.get('aktiv') else None, 10)}   # 10 = das Kleinste, was sich einstellen laesst: ohne Plan kein Fehlalarm


def _grad(x):
    return ('%.1f' % x).replace('.', ',') + ' \u00b0C'


@regel('urlaub', r'^Urlaub: ')
def r_urlaub(L):   # SYSCHECK_V49 URLAUB_V1
    j = L.jetzt
    w = _urlaub_app(L)
    if w is not None:   # URLAUB_ALLE_V1: am fremden Haus senkt die App ab oder niemand, und es ist niemand da, der die Kaelte merkt
        if not (0 < w['ab'] <= j < w['bis'] <= j + 31 * 86400):
            return []
        out = []; r = L.s(L.n_opt('haus.eg_c'))
        if isnum(r) and fl(r) < w['grenze']:
            out.append('Urlaub: Im Haus sind nur noch ' + _grad(fl(r)) + ', eingestellt sind mindestens ' + _grad(w['grenze'])
                       + ('. Die App senkt nicht weiter ab und heizt wieder normal. Wird es nicht w\u00e4rmer, l\u00e4uft die Heizung nicht' if (w['plan'] or {}).get('heizung') == 'not' else '. Bitte die Heizung pr\u00fcfen lassen'))
        if (w['plan'] or {}).get('warm') is False and (w['plan'] or {}).get('heizung') in ('app', 'not'):   # senkt niemand ab, steht es nur auf der Karte
            out.append('Urlaub: Haus oder Warmwasser werden bis zur R\u00fcckkehr am ' + tsc(w['bis'], '%d.%m. %H:%M') + ' voraussichtlich nicht ganz warm')
        return out
    u = fl(L.a(L.n('regler.urlaub_bis'), 'timestamp'), 0)
    ba = fl(L.a(L.n('regler.urlaub_ab'), 'timestamp'), 9999999999)
    bg = ba - fl(L.s(L.n('regler.urlaub_auslauf_h')), 6) * 3600
    if not (u > j and u <= j + 31 * 86400 and ba < u):
        return []
    out = []
    v = L.z(L.n('aus.verteiler'))
    a = v.attributes.get('urlaub') if v is not None else None
    f = v is not None and (j - ts(v.attributes.get('stand'), 0)) / 60 <= 30 and js(v.attributes.get('status')).startswith('OK')
    g = fl(L.s(L.n('regler.urlaub_notgrenze_c')), 14)
    r = L.s(L.n('haus.eg_c'))
    vh = L.s(L.n('regler.urlaub_vorheizen')) == 'on' and L.s(L.n('regler.urlaub_vorheizen_bis')) == js(ii(u))
    if j >= bg and not vh and isnum(r) and fl(r) < g and not (f and isinstance(a, dict) and a.get('not_ab')):
        out.append('Urlaub: das Wohnhaus hat ' + r + ' C, unter der Notgrenze ' + js(g) + ' C, und der Plan heizt nicht nach -- Plan und WP pruefen oder heizen lassen')
    if f and isinstance(a, dict) and a.get('aktiv') and a.get('warm') == False:   # noqa: E712
        out.append('Urlaub: bis zur Ankunft ' + tsc(u, '%d.%m. %H:%M') + ' wird das Haus nicht warm -- Vorheizen mindestens hoeher setzen')
    n = [fl(x) for x in [L.s(L.n(ref)) for ref in L.liste('ng_temps')] if isnum(x)]
    if j >= bg and len(n) > 0 and min(n) < 10:
        out.append('Urlaub: im Nebengebaeude nur ' + js(min(n)) + ' C (unter 10 C, Frostschutz) -- NG-Kreis pruefen')
    return out


@regel('wunsch_eta', r'^Haus-Wunsch ')
def r_wunsch_eta(L):   # SYSCHECK_V52 WUNSCH_ETA_V1
    ew = L.n('regler.heizkurve_haus_wunsch')
    w, e = L.z(ew), L.z(L.n_opt('hk.schieber_stellwert'))
    if w is None or not isnum(w.state):
        return ['Haus-Wunsch fehlt oder unlesbar (' + ew + ': ' + (w.state if w is not None else 'fehlt') + ') -- Urlaub und Estrich schreiben ins Leere']
    if e is not None and isnum(e.state) and fl(w.state) != fl(e.state):
        t = max(ts(w.last_changed, 0), ts(e.last_changed, 0))
        if (L.jetzt - t) / 60 > S['wunsch_eta_max_min']:
            return ['Haus-Wunsch ' + js(fl(w.state)) + ', ETA-Schieber ' + js(fl(e.state)) + ' seit ' + tsc(t, '%H:%M') + ' -- die ETA nimmt den Wert nicht an (Stepper oder ETA pruefen)']
    return []


@regel('isg_soll', r'^ISG-Soll')
def r_isg_soll(L):   # SYSCHECK_V43 (c)
    e = L.n('isg_soll_abweichung')
    i = L.z(e)
    if i is None or i.state not in ('on', 'off'):
        return ['ISG-Soll-Waechter fehlt oder unlesbar (' + e + ': ' + (i.state if i is not None else 'fehlt') + ')']
    if L.s(L.n('wp_manager_aktiv')) == 'on' and i.state == 'on':
        return ['ISG-Sollwerte stimmen nicht seit ' + tsc(ts(i.last_changed, 0) - 900, '%H:%M') + ': ' + js(i.attributes.get('abweichung'))[:140] + ' -- der Heizkurven-Trick kommt nicht an (Entity umbenannt nach HACS-Update?)']
    return []


def quellen_von(L, eid):
    """QUELLE_NENNEN_V1: hinter einem umgerechneten Wert (basis/norm.py) die Entities in Home Assistant, aus denen er entsteht -- sonst er selbst."""
    z = L.z(eid)
    q = z.attributes.get('quellen') if z is not None and isinstance(z.attributes.get('norm'), dict) else None
    return ([x for x in q if isinstance(x, str)] if QUELLE_NENNEN and isinstance(q, dict) else []) or [eid]


def netz_min(L, eid):
    """QUELLE_NENNEN_V1: Minuten, seit denen der Netzzaehler nichts Neues sagt. Aus zwei Zaehlern (Bezug und Einspeisung) steht nachts einer still auf 0, das ist kein Ausfall:
    es zaehlt der aelteste, der etwas anderes als 0 zeigt, stehen alle auf 0, der juengste. Am fremden Haus gilt auch eine Meldung mit demselben Wert als neu."""
    Q = quellen_von(L, eid)
    if Q == [eid] and not (QUELLE_NENNEN and AUSFALL_FREMD and getattr(L, 'melder', None) == 'integration'):
        return L.min_seit(L.z(eid).last_updated)
    A = []
    for q in Q:
        z, d = L.z(q), L.Z.get(q)
        if z is not None:
            t = max(ts(z.last_updated, 0), ts(d.get('last_reported'), 0) if getattr(L, 'melder', None) == 'integration' else 0)
            A.append((fl(z.state, 1) == 0, ii((L.jetzt - t) / 60)))
    an = [m for null, m in A if not null]
    return max(an) if an else min(m for _n, m in A) if A else L.min_seit(L.z(eid).last_updated)


NETZ_TAKT_S, NETZ_TAKT_TAGE, NETZ_WERT_MIN = 172800, 7, 720   # NETZ_TAKT_V1: nach zwei Tagen kennt der Waechter den Takt dieses Zaehlers (laengste gesunde Pause der letzten sieben Tage)

NETZ_TAKT_LUECKE_S, NETZ_NULL_MIN = 900, 1440


def _netz_neu(L, eid):
    """NETZ_TAKT_V1 -> {'sendet': wann er zuletzt sendete, 'wert': seit wann er dieselbe Zahl zeigt}; 0 ist keine klebende Zahl (ein Hausakku regelt darauf)"""
    aus = {'sendet': L.jetzt - 60 * netz_min(L, eid)}
    W = [ts(L.z(q).last_changed, 0) for q in quellen_von(L, eid) if L.z(q) is not None and L.z(q).state not in TOT and fl(L.z(q).state, 0) != 0]
    if W and min(W) > 0:
        aus['wert'] = min(W)
    return aus


def netz_takt(L):
    """NETZ_TAKT_V1: der Merker je Art {'neu': letzte Neuigkeit, 'pausen': {Tag: laengste Pause in s}} und 'ab' (Beginn der Beobachtung)"""
    if 'netz_takt' in L._c:
        return L._c['netz_takt']
    alt = L.vorher.get('netz_takt')
    alt = alt if isinstance(alt, dict) else {}
    aus = {'ab': min(_eingang_zahl(alt.get('ab')) or L.jetzt, L.jetzt)}
    z = L.z(L.n('netz.w'))
    neu = _netz_neu(L, L.n('netz.w')) if z is not None and z.state not in TOT else {}
    tag, um = int(L.jetzt // 86400), L.vorher.get(EINGANG_MERKER)
    um = _eingang_zahl(um.get('um')) if isinstance(um, dict) else None   # der vorige Takt
    for k in ('sendet', 'wert'):
        a = alt.get(k) if isinstance(alt.get(k), dict) else {}
        P = {t: x for t, x in (a.get('pausen') if isinstance(a.get('pausen'), dict) else {}).items() if str(t).isdigit() and tag - int(t) <= NETZ_TAKT_TAGE and _eingang_zahl(x)}
        v = _eingang_zahl(a.get('neu'))
        if k in neu and v and neu[k] > v + 1 and (um is None or L.jetzt - um <= NETZ_TAKT_LUECKE_S):   # war die App oder Home Assistant weg, ist es nicht seine Pause
            P[str(tag)] = max(P.get(str(tag), 0), neu[k] - v)
        aus[k] = {'neu': neu.get(k) if k in neu else None, 'pausen': P}   # fiel er aus, zaehlt die Pause; stand er auf 0, nicht
    noch = max([ts(L.z(q).last_changed, 0) for q in quellen_von(L, L.n('netz.w')) if L.z(q) is not None and L.z(q).state not in TOT and ts((L.Z.get(q) or {}).get('last_reported'), 0) - ts(L.z(q).last_changed, 0) > 1] or [0])
    bei = [x for x in (alt.get('gleich_bei') if isinstance(alt.get('gleich_bei'), list) else []) if _eingang_zahl(x) and L.jetzt - x <= NETZ_TAKT_TAGE * 86400]
    aus['gleich_bei'] = bei = (bei + [noch])[-5:] if noch and noch not in bei else bei
    aus['gleich'] = L.jetzt if noch and len(bei) >= 5 else _eingang_zahl(alt.get('gleich'))   # sendet er auch dieselbe Zahl noch einmal? Fuenf Zahlen: ein Neustart von HA wiederholt nur eine
    L._c['netz_takt'] = aus
    return aus


def netz_grob(L, eid):
    """NETZ_TAKT_V1: zeigt der Zaehler nur grobe Stufen (0.3 kW) oder fast nichts, steht seine Zahl auch gesund stundenlang; 412 W nicht"""
    W = [_eingang_w(L.z(q)) for q in quellen_von(L, eid)]
    return not any(w is not None and abs(w) >= 20 and abs(w - 10 * round(w / 10)) > 0.01 for w in W)


def netz_grenze(L, art):
    """NETZ_TAKT_V1: nach so vielen Minuten ohne Neuigkeit ist dieser Zaehler eingefroren: das Dreifache seiner laengsten gesunden Pause, mindestens quelle_netz_max_min"""
    m = netz_takt(L)
    lang = max(list(m[art]['pausen'].values()) or [0]) / 60
    sonst = S['ausfall_max_min'] if art == 'sendet' or not netz_grob(L, L.n('netz.w')) else NETZ_WERT_MIN
    if art == 'sendet' and 'wert' not in _netz_neu(L, L.n('netz.w')) and not (m.get('gleich') and L.jetzt - m['gleich'] <= NETZ_TAKT_TAGE * 86400):   # auf 0 geregelt: mancher Zaehler sendet erst, wenn sich die Zahl aendert
        sonst = NETZ_NULL_MIN
    elif L.jetzt - m['ab'] >= NETZ_TAKT_S and 0 < 3 * lang <= sonst:
        return max(S['quelle_netz_max_min'], ii(3 * lang))
    return max(sonst, ii(1.5 * lang))


@regel('netzzaehler', r'^Netzzaehler eingefroren')
def r_netzzaehler(L):   # SYSCHECK_V43 Frische
    z = L.z(L.n('netz.w'))
    if z is None or z.state in TOT:
        return []
    if _eingang_an(L):   # NETZ_TAKT_V1: am Haus ohne Rechner sendet jeder Zaehler in seinem eigenen Takt
        m = [((L.jetzt - t) / 60, netz_grenze(L, k)) for k, t in _netz_neu(L, L.n('netz.w')).items()]
        return ['Netzzaehler eingefroren: seit ' + js(ii(a)) + ' min ohne neuen Wert (Grenze ' + js(g) + ') -- die Steuerung sieht weder Netzbezug noch Einspeisung' for a, g in m if a > g][:1]
    m = netz_min(L, L.n('netz.w'))
    if m > S['quelle_netz_max_min']:
        return ['Netzzaehler eingefroren: seit ' + js(m) + ' min ohne neuen Wert (Grenze ' + js(S['quelle_netz_max_min']) + ') -- Netz- und Akku-Stopp der WP sind blind']
    return []


@regel('eta_isg', r'^(ETA|ISG)( eingefroren: |: keine Entitaeten gefunden)')
def r_eta_isg(L):   # SYSCHECK_V43 Frische: juengster Wert der ganzen Integration (states.sensor)
    pe, pi = L.n('eta_praefix'), L.n('isg_praefix')
    eta = isg = 0
    for eid, d in L.Z.items():
        if not eid.startswith('sensor.') or not isinstance(d, dict):
            continue
        if eid.startswith(pe):
            eta = max([eta, ts(L.z(eid).last_updated, 0)])
        elif eid.startswith(pi):
            isg = max([isg, ts(L.z(eid).last_updated, 0)])
    out = []
    for lab, t, g, txt in (('ETA', eta, S['quelle_eta_max_min'], 'Puffer-Bestand, Holz und Start/Stopp rechnen mit alten Werten (poll_guard aufgegeben?)'),
                           ('ISG', isg, S['quelle_isg_max_min'], 'SG-Ready-Zustand und Puffer unten stehen fest, Starts brechen ab')):
        if t == 0:
            out.append(lab + ': keine Entitaeten gefunden -- Integration weg?')
        elif (L.jetzt - t) / 60 > g:
            out.append(lab + ' eingefroren: seit ' + js(ii((L.jetzt - t) / 60)) + ' min kein neuer Wert (Grenze ' + js(g) + ') -- ' + txt)
    return out


ERSTER_PLAN_MIN = 30            # FREMD_KLAR_V1: so lange nach dem Uebernehmen darf der erste Plan auf sich warten lassen (gemessen: gut eine Minute)


KANAL_NEU = True   # KANAL_NEU_V1 (23.12.2026). Rueckweg: sed -i 's/^KANAL_NEU = True/KANAL_NEU = False/' motor/waechter.py
GERAET_NEU_MIN = 20   # so lange nach einer Aenderung der Anlage darf der Kanal eines Geraets fehlen: ein Lauf der Kette (gemessen bis 15 min 34 s) und ein Takt des Waechters
ERSTER_PLAN = 'erster_plan'    # Feld im Stand, nur an einem Haus ohne Rechner


def _fremd(L):
    """FREMD_KLAR_V1: ein Haus ohne Rechner -- die Texte nennen nur, was es dort gibt"""
    return FREMD_KLAR and getattr(L, 'melder', None) == 'integration'


def erster_plan_stand(L):
    """FREMD_KLAR_V1: der Merker -> {da: gab es je einen Plan, ab: seit wann laeuft die Frist fuer den ersten (None: noch keine Anlage)}. Die Frist laeuft genau einmal: jede Aenderung
    unter Konfigurieren schreibt anlage.json neu, und ein gemeldeter Ausfall darf davon weder verschwinden noch von vorn zaehlen."""
    if ERSTER_PLAN in L._c:
        return L._c[ERSTER_PLAN]
    alt, u = L.vorher.get(ERSTER_PLAN), L.extra.get('uebernommen')
    neu = not isinstance(alt, dict)
    ab = None if neu else alt.get('ab')
    da = L.z(L.n('aus.verteiler')) is not None or not neu and alt.get('da') is not False
    if neu and any(js(t).startswith('Kein Plan') for t in L.vorher_liste('befunde')):   # der Ausfall steht schon, von vor diesem Merker
        da = True
    if not da and u is not None and not isinstance(ab, (int, float)):
        ab = u if 0 <= L.jetzt - u <= ERSTER_PLAN_MIN * 60 else 0
    L._c[ERSTER_PLAN] = {'da': da, 'ab': ab}
    return L._c[ERSTER_PLAN]


def _erster_plan(L):
    """FREMD_KLAR_V1: es gab noch nie einen Plan, und die Anlage ist eben erst uebernommen"""
    if not _fremd(L):
        return False
    m = erster_plan_stand(L)
    return m['da'] is False and isinstance(m['ab'], (int, float)) and 0 <= L.jetzt - m['ab'] <= ERSTER_PLAN_MIN * 60


def _kein_plan_folge(L):
    """was ohne Plan gilt -> der Nebensatz; an einem fremden Haus nur die Teile, die es hat"""
    alle = ' -- solange laufen WP, Hausakku, Auto-Laden und Zusatzakku nach Sicherheitsregeln (die WP startet nur bei Einspeisung)'
    if not _fremd(L):
        return alle
    try:
        da = {d.get('platz') for d in L.kat.A.dinge()}
    except Exception:   # noqa: BLE001 -- Anlage nicht lesbar: lieber der ganze Satz als keiner
        return alle
    T = [n for p, n in (('waermepumpe', 'die Waermepumpe'), ('hausakku', 'der Hausakku'), ('auto', 'das Laden des Autos'), ('zusatzakku', 'der Zusatzakku')) if p in da]
    if not T:
        return ''
    return (' -- solange ' + ('laufen ' if len(T) > 1 else 'laeuft ') + ', '.join(T[:-1]) + (' und ' if len(T) > 1 else '') + T[-1] + ' nach Sicherheitsregeln'
            + (' (die Waermepumpe startet nur bei Einspeisung)' if 'waermepumpe' in da else ''))


def _kein_plan(L):   # SYSCHECK_V43 Verteiler + V55 EINE_URSACHE_V1
    ev = L.n('aus.verteiler')
    v = L.z(ev)
    o = L.z(L.n('aus.waermeplan_48h'))
    w = o.attributes.get('publiziert_um') if o is not None else None
    st = ts(w, 0) if w is not None else ((ts(o.last_changed, 0) - S['wp_expire_s']) if (o is not None and o.state == 'unavailable') else 0)
    alt = st <= 0 or (L.jetzt - st) / 60 > S['wp_verteiler_max_min']
    wtxt = (('der Waermeplan fehlt oder ist veraltet' if alt else 'der Waermeplan ist fehlerhaft') + ' (Stand ' + ('etwa ' if (w is None and st > 0) else '')
            + (tsc(st, '%d.%m. %H:%M') if st > 0 else 'unbekannt') + ')')
    folge = _kein_plan_folge(L)
    if v is None:
        if _erster_plan(L):   # das sagt der Hinweis h_erster_plan
            return []
        return ['Kein Plan: ' + ('es liegt keiner vor' if _fremd(L) else 'der Verteiler fehlt') + ' (' + ev + ')' + folge] if L.anlauf_min() > S['anlauf_min'] else []
    vm = L.min_seit(v.last_updated)
    vs = js(v.attributes.get('status'))
    if vm > S['lxc_max_min']:
        return ['Kein Plan: der ' + ('letzte ist ' if _fremd(L) else 'Verteiler rechnet seit ') + js(vm) + (' min alt' if _fremd(L) else ' min nicht') + ' (Grenze ' + js(S['lxc_max_min']) + ')' + folge]
    if not vs.startswith('OK'):
        if 'Waermeplan' in vs:
            return ['Kein Plan: ' + wtxt + folge]
        if alt:
            return ['Kein Plan: ' + wtxt + ', dazu meldet der Verteiler ' + vs[:120] + folge]
        return ['Kein Plan: ' + vs[:120] + folge]
    return []


@regel('kein_plan', r'^Kein Plan: ')
def r_kein_plan(L):
    return kein_plan_text(L)


@regel('byd_rueckfall', r'^BYD-Manager im R')
def r_byd_rueckfall(L):   # SYSCHECK_V43 + V69 EINE_URSACHE_V2 + V70 SPERRE_V1, Gruppe B seit WAECHTER_V3; setzt u69still fuer V68
    L._c['u69still'] = False
    m = L.z(L.n('aus.byd_manager_modus'))
    if not (m is not None and m.state not in TOT and js(m.attributes.get('verteiler_betrieb')).startswith('scharf-rueckfall')
            and L.anlauf_min() > S['anlauf_min'] and not L.u55kein()):
        return []
    if L.u70()['ha']:
        return []
    vm, byd, _ = _u69(L)
    if not S['eine_ursache_v2'] or vm <= S['treiber_plan_max_min'] or byd:
        return ['BYD-Manager im Rueckfall: ' + js(m.attributes.get('verteiler_grund'))[:100] + ' -- Drossel und Entlade-Grenze ohne Plan']
    L._c['u69still'] = True
    return []


@regel('not_aus', r'^Akku-Steuerung seit ', r'^Die Steuerung ist seit .* ausgeschaltet', r'^Die App schaltet seit ')
def r_not_aus(L):   # SYSCHECK_V70 SPERRE_V1
    nz = L.extra.get('nur_zeigen')   # NUR_ZEIGEN_V1: dieselbe Frist, aber der Text nennt das ganze Haus
    if nz:
        if (L.jetzt - nz) / 3600 > S['not_aus_max_h']:
            return ['Die App schaltet seit ' + tsc(nz, '%d.%m. %H:%M') + ' nichts, sie zeigt nur an (mehr als ' + js(S['not_aus_max_h']) + ' h). Im Block Steuerung schaltet ein Admin sie wieder ein']
        return []
    u = L.u70()
    if u['na'] > 0 and (L.jetzt - u['na']) / 3600 > S['not_aus_max_h']:
        if _fremd(L):   # ZEUGE_APP_V1
            return ['Die Steuerung ist seit ' + tsc(u['na'], '%d.%m. %H:%M') + ' ausgeschaltet (mehr als ' + js(S['not_aus_max_h']) + ' h), die Geraete folgen dem Plan nicht'
                    + (' (die Waermepumpe laeuft weiter nach Plan)' if any(isinstance(g, dict) and g.get('stellweg') == 'sg_ready' and g.get('scharf') is True for g in L.extra.get('geraete') or []) else '')
                    + '. Im Block Steuerung schaltet ein Admin sie wieder ein']
        return ['Akku-Steuerung seit ' + tsc(u['na'], '%H:%M') + ' angehalten (mehr als ' + js(S['not_aus_max_h']) + ' h): Hausakku, Ladeziel und Zusatzakku stehen im Grundzustand']
    return []


ANZEIGE = {'hausakku': 'Hausakku', 'ladeziel': 'Ladeziel', 'd2': 'Zusatzakku'}


@regel('motor_absturz', r'^Nach einem Absturz des Motors ', r'^Die App ist mehrmals abgestuerzt |^Die App ist in 24 Stunden ')
def r_motor_absturz(L):   # SYSCHECK_V70 SPERRE_V1
    # ABSTURZ_WEITER_V1 (P1-B46): was die App selbst weiss, zuerst -- den eigenen Rechner (u70) gibt es an einem fremden Haus nicht; nur Geraete, die die App hier stellt
    G = {g['stellweg']: g.get('name') for n in ('geraete', 'evcc_kanaele') for g in L.extra.get(n) or [] if isinstance(g, dict) and isinstance(g.get('stellweg'), str)}
    N = [js(G[x] or VORGABE_FEHLT_NAMEN.get(x) or x)[:24] for x in (L.extra.get('sperre_lage') or {}).get('absturz') or [] if x in G]
    if _fremd(L):   # ZEUGE_APP_V1: Hausakku, Ladeziel und Zusatzakku ueber ihre Manager stehen nicht in G
        N += [ANZEIGE.get(x, x) for x in L.u70()['absturz'] if x not in G]
    if N:
        return ['Die App ist mehrmals abgestuerzt und stellt vorsichtshalber nicht mehr nach Plan: ' + ', '.join(N[:3]) + ('' if len(N) < 4 else ' und %d weitere' % (len(N) - 3))
                + (' -- mit "Ab jetzt stellen" schaltet sie wieder' if (L.extra.get('sperre_lage') or {}).get('ruht') == 'alle' else ' -- bitte auf der Seite Einrichtung unter Geraete wieder einschalten')]   # ABSTURZ_STELLEN_V1
    o = (L.extra.get('sperre_lage') or {}).get('abstuerze')
    if o:   # ABSTURZ_OFT_V1: auch wenn sie nach "Ab jetzt stellen" wieder stellt
        return ['Die App ist in 24 Stunden %d-mal abgestuerzt, zuletzt %s, und jedes Mal neu gestartet -- bitte auf der Seite unter Fuer Fachleute das Protokoll herunterladen, darin steht mehr dazu' % (o['n'], o['zuletzt'])]
    a = L.u70()['absturz']
    if len(a) > 0:
        return ['Nach einem Absturz des Motors stellt ' + ', '.join(ANZEIGE.get(x, x) for x in a) + ' nicht mehr nach Plan -- ein Admin schaltet es wieder an']
    return []


@regel('wp_sperre', r'^Waermepumpe angehalten, aber die Sperre ist unlesbar')
def r_wp_sperre(L):   # SYSCHECK_V72 WP_ANHALTEN_V1
    """angehalten ist still (auch nach 12 h); ein Befund nur, wenn der frische LXC-Zeuge (lxc_max_min) die Sperr-Datei unlesbar meldet.
    Zeuge alt, fehlt, Attribut fehlt oder kein Objekt: still. kaputt wie im YAML mit == (Jinja: 1 == true gilt, 'true' nicht)."""
    p, pm = L.platte()
    w = p.attributes.get('wp_sperre') if p is not None else None
    if not (S['wp_sperre_v1'] and isinstance(w, dict) and w.get('kaputt') == True and pm <= S['lxc_max_min']):   # noqa: E712
        return []
    sz = ts(w.get('seit'), 0)
    return ['Waermepumpe angehalten, aber die Sperre ist unlesbar (seit ' + (tsc(sz, '%H:%M') if sz > 0 else '?')
            + ') -- sie bleibt aus, bis ein Admin sie wieder nach Plan schaltet']


SELBST_WORT = {'integration': 'die Anbindung', 'integration_version': 'die Version der Anbindung', 'abgabe.einheit': 'die Einheit der Abgabeleistung',
               'ladegrenze.einheit': 'die Einheit der Ladegrenze', 'modus.optionen': 'die Betriebsarten', 'gen24.firmware': 'die Firmware des Wechselrichters'}


@regel('selbsttest_geraete', r'^Nach einem Update kennt die Steuerung ')
def r_selbsttest_geraete(L):   # SYSCHECK_V71 SELBSTTEST_GERAETE_V1
    u = L.u70()
    s, p, pm = u['s'], u['p'], u['pm']
    l = s.get('selbsttest') if (S['motor_schweigt_v1'] and isinstance(s, dict) and p is not None and pm <= S['lxc_max_min']) else None
    if not ist_liste(l):
        return []
    a = s.get('aus') if isinstance(s.get('aus'), dict) else {}
    out = []
    for n in l:
        if not isinstance(n, str):
            continue
        g = js(a.get(n)) if isinstance(a.get(n), str) else ''
        m = g[12:].split(' ')[0] if g.startswith('Selbsttest: ') else ''
        w = SELBST_WORT.get(m, ('ein Stellglied' if m.endswith('.entity') else (m if m and not (_fremd(L) and '.' in m) else 'einen Stand')))
        x = ANZEIGE.get(n, n)
        out.append('Nach einem Update kennt die Steuerung ' + w + ' am ' + x + ' nicht -- ' + x + ' stellt nur noch den Grundzustand, bis ein ' + ('Schalt-Test' if _fremd(L) else 'Stellweg-Test') + ' besteht')
    return out


@regel('lxc_zeuge', r'^LXC-Zeuge ', r'^Influx', r'^SG4-Totmann ')
def r_lxc_zeuge(L):   # SYSCHECK_V44 (1)(2)
    e = L.n('aus.platte_frei')
    app = getattr(L, 'melder', None) == 'integration'   # ZEUGE_WEITER_V1: ein Haus ohne Rechner hat diesen Sensor nie
    p = L.z(e)   # der Sensor selbst, nie der Zeuge der App: hier geht es um das, was nur der Rechner sieht
    if p is None:
        return ['LXC-Zeuge fehlt (' + e + ') -- platte.py laeuft nicht: Influx- und SG4-Totmann-Pruefung blind'] if not app and L.anlauf_min() > S['anlauf_min'] else []
    pm = L.min_seit(p.attributes.get('publiziert_um'))
    if pm > S['lxc_max_min']:
        if app and isinstance(L.extra.get('zeuge'), dict):   # ZEUGE_APP_V1: die App misst selbst, der Rechner darf aus sein
            return []
        return ['LXC-Zeuge platte.py still seit ' + js(pm) + ' min (Grenze ' + js(S['lxc_max_min']) + ') -- Influx- und SG4-Totmann-Pruefung blind']
    out = []
    i_s = p.attributes.get('influx_status')
    if i_s is not None:
        ia = fl(p.attributes.get('influx_alter_min'), -1)
        if not js(i_s).startswith('OK'):
            out.append('Influx: ' + js(i_s)[:120] + ' -- die Messreihen fuer Kalibrierung und Modell enden still')
        elif ia < 0 or ia > S['influx_max_min']:
            out.append('Influx schreibt nicht: juengster Netzzaehler-Punkt ' + js(ii(ia)) + ' min alt (Grenze ' + js(S['influx_max_min']) + ') -- HA-Integration InfluxDB pruefen, sonst fehlt die Messsaison')
    ss = p.attributes.get('sg4_status')
    if ss is not None and not (app and any(isinstance(x, dict) and x.get('sg') for x in L.extra.get('notabschaltung') or [])):   # ZEUGE_APP_V1: eine Ursache, eine Meldung
        so = fl(p.attributes.get('sg4_auto_off_s'), -1)
        lo, hi = S['sg4_auto_off_min_s'], S['sg4_auto_off_max_s']
        if not js(ss).startswith('OK'):
            out.append('SG4-Totmann ungeprueft: ' + js(ss)[:120])
        elif so < lo or so > hi:
            out.append('SG4-Totmann ' + ('aus' if so <= 0 else ('zu kurz' if so < lo else 'zu lang')) + ': auto_off ' + js(ii(so)) + ' s am Shelly (SOLL ' + js(lo) + '..' + js(hi) + ') -- '
                       + ('SG4 faellt mitten im Lauf ab' if 0 < so < lo else 'bei totem HA heizt die WP weiter'))
    return out


@regel('notabschaltung', r'^.*: Der Schalter geht (nicht mehr|jetzt nach) ')
def r_notabschaltung(L):   # ZEUGE_APP_V1
    """Der Schalter ging bisher nach fester Zeit von selbst aus (Schutz, wenn Home Assistant ausfaellt) und tut es nicht mehr, oder nach einer ganz anderen Zeit (basis/zeuge.py)"""
    out = []
    for x in L.extra.get('notabschaltung') or []:
        if not (isinstance(x, dict) and x.get('ab') and isnum(x.get('soll')) and isnum(x.get('ist'))):
            continue
        weg = ' -- Timer in der Shelly-App wieder eintragen. Gewollt? Dann endet die Meldung nach 7 Tagen'
        out.append(js(x.get('name'))[:30] + ': Der Schalter geht ' + ('nicht mehr von selbst aus (bisher nach ' + _dauer(x['soll']) + '). Faellt Home Assistant aus, bleibt er an' if x['ist'] <= 0 else
                   'jetzt nach ' + _dauer(x['ist']) + ' von selbst aus (bisher nach ' + _dauer(x['soll']) + ')') + weg)
    return list(dict.fromkeys(out))   # zwei Schalter an einem Geraet: ein Satz


def _dauer(s):
    return '%d s' % s if s < 120 else '%d min' % round(s / 60.0) if s < 7200 else '%d h' % round(s / 3600.0)


@regel('platz', r'^Auf dem Geraet mit Home Assistant ')
def r_platz(L):   # ZEUGE_APP_V1
    x = L.extra.get('platz_gb')
    if not isnum(x) or x >= S['platz_min_gb']:
        return []
    return ['Auf dem Geraet mit Home Assistant ' + ('ist nur noch ' if x == 1 else 'sind nur noch ') + ('%.1f' % x).replace('.', ',') + ' GB frei -- unter 2 GB gehen Updates und Sicherungen nicht mehr. Meist hilft es, alte Sicherungen zu loeschen']


@regel('byd_schreibt', r'^BYD-Manager schreibt nicht: ')
def r_byd_schreibt(L):   # SYSCHECK_V44 (3)
    b = L.z(L.n('aus.byd_manager_modus'))
    if b is None or b.state in TOT or b.attributes.get('schreibfehler_folge') is None:
        return []
    n = ii(b.attributes.get('schreibfehler_folge'), 0)
    if n >= S['byd_schreibfehler_max']:
        return ['BYD-Manager schreibt nicht: ' + js(n) + ' scharfe Laeufe in Folge mit Gen24-Fehler (seit ' + js(b.attributes.get('schreibfehler_seit'))[11:16] + '): ' + js(b.attributes.get('schreibfehler_letzter'))[:100]]
    return []


@regel('wetter_vorrat', r'^Wetter-Vorrat ')
def r_wetter_vorrat(L):   # SYSCHECK_V55 WETTER_SPEICHER_V1
    e = L.n('aus.waermeplan_48h')
    r = L.a(e, 'wetter_reicht_bis')
    if (L.a(e, 'wetter_quelle') == 'Speicher' and r is not None and ts(r, 0) > 0 and (ts(r, 0) - L.jetzt) / 3600 < S['wetter_vorrat_min_h']
            and not L.u55kein() and not (L.nur_wetter() and not L.wetter_folge())):
        return ['Wetter-Vorrat reicht nur noch bis ' + tsc(ts(r, 0), '%d.%m. %H:%M') + ' -- der Wetterdienst ist seit ' + tsc(ts(L.a(e, 'wetter_stand'), 0), '%d.%m. %H:%M') + ' nicht erreichbar, danach ' + ('gilt: ' + L.wetter_folge() if L.nur_wetter() else 'steht der Waermeplan und mit ihm der Plan')]
    return []


KLAR_MUSTER = r'^(Der Waermebedarf|Die Aussentemperatur fuer den Plan) (ist seit|fehlt gerade)'   # AUSFALL_KLAR_V1: diese Saetze gibt es nur am Haus ohne Rechner, sie stehen nicht im YAML (V71_FILTER bleibt wie dort)
NUR_WETTER_TEXT = 'Autofahrten und elektrische Heizungen werden ohne Aussentemperatur geplant'
NUR_WETTER_MIN = 360   # WETTER_UEBERALL_V1: hoechstens so lange nutzt der Verteiler das letzte Wetter weiter (vt_09, vt_10, vt_15); kuerzere Luecken sind keine Meldung wert


@regel('waermeplan', r'^Waermeplan (still seit|ohne Zeitstempel)', KLAR_MUSTER)
def r_waermeplan(L):   # SYSCHECK_V44 (4), V55
    e = L.n('aus.waermeplan_48h')
    if L.u55kein():
        return []
    w = L.a(e, 'publiziert_um')
    nur = L.nur_wetter()
    if L.z(e) is None and nur:
        return []   # OHNE_TEIL_STILL_V1: ohne Heizung am Plan kein Alarm, wenn es den Sensor nie gab (kein Ort in Home Assistant, erster Start): das zeigt die Einrichtung
    if nur:   # WETTER_UEBERALL_V1: erst, wenn der Verteiler das letzte Wetter nicht mehr nimmt, und nur, wo es etwas aendert
        o = L.z(e); st = ts(w, 0) if w is not None else (ts(o.last_changed, 0) - S['wp_expire_s'] if o.state == 'unavailable' else 0)
        m = ii((L.jetzt - st) / 60)
        if not L.wetter_folge() or (m <= NUR_WETTER_MIN if st > 0 else L.anlauf_min() <= S['anlauf_min']) or _eingang_an(L) and _eingang_plan_namen(L):
            return []
        return ['Die Aussentemperatur fuer den Plan ' + ('ist seit ' + js(m) + ' min nicht neu abgerufen' if st > 0 else 'fehlt gerade') + ' -- ' + L.wetter_folge()]
    if _eingang_an(L):   # AUSFALL_KLAR_V1: am Haus ohne Rechner ein Satz fuer Laien; fehlt Puffer oder Aussentemperatur, sagt es gleich 'Kein Plan', spaeter 'Keine Werte'
        m = L.min_seit(w) if w is not None else None
        schon = any(isinstance(t, str) and re.match(KLAR_MUSTER, t) for t in L.vorher_liste('befunde'))   # ein flackernder Fuehler setzt die Frist nicht zurueck
        if _eingang_plan_namen(L) and not schon or (m <= S['schatten_max_min'] if m is not None else L.anlauf_min() <= S['anlauf_min']):
            return []
        return ['Der Waermebedarf ' + ('fehlt gerade' if m is None else 'ist seit ' + js(m) + ' min nicht neu gerechnet') + ' -- der Plan rechnet so lange ohne neue Werte dafuer']
    if w is None:
        return ['Waermeplan ohne Zeitstempel (' + e + ') -- der Verteiler plant ohne frischen Waermebedarf'] if L.anlauf_min() > S['anlauf_min'] else []
    m = L.min_seit(w)
    if m > S['schatten_max_min']:
        return ['Waermeplan still seit ' + js(m) + ' min (Grenze ' + js(S['schatten_max_min']) + ') -- waermefelder.py (Cron 5-59/15) laeuft nicht, der Verteiler plant mit altem Waermebedarf']
    return []


@regel('cron_puls', r'^Cron')
def r_cron_puls(L):   # SYSCHECK_V45 (1), V59
    jobs = L.liste('puls_jobs')
    p, pm = L.platte()
    pu = p.attributes.get('puls') if p is not None else None
    if not (pm <= S['lxc_max_min'] and pu is not None):
        return []
    if not isinstance(pu, dict) or not js(p.attributes.get('puls_status')).startswith('OK'):
        return ['Cron-Lebenszeichen blind: ' + js(p.attributes.get('puls_status'))[:120] + ' -- ' + js(len(jobs)) + ' Cron-Jobs ohne Waechter (cron_puls.py --puls-init)']
    g = {'1min': S['puls_1min_max_min'], '5min': S['puls_5min_max_min'], 'std': S['puls_std_max_min'], 'tag': S['puls_tag_max_min']}
    out = []
    for j, kl in jobs:
        x = pu.get(j)
        gg = g.get(kl, S['puls_1min_max_min'])
        if ist_liste(x) and len(x) == 2 and isinstance(x[0], (int, float)) and x[0] > gg:
            out.append('Cron ' + js(j) + ' ohne Lebenszeichen seit ' + js(ii(x[0])) + ' min (Grenze ' + js(gg) + ') -- Job tot oder Cron-Zeile weg (~/puls/' + js(j) + ')')
    return out


@regel('freigabe', r'^Freigabe fehlt: ')
def r_freigabe(L):   # SYSCHECK_V57 FREIGABE_V1
    p, pm = L.platte()
    if not (pm <= S['lxc_max_min'] and js(p.attributes.get('freigaben_status')).startswith('FEHLT')):
        return []
    f = p.attributes.get('freigaben_fehlen')
    it = isinstance(f, (list, tuple, dict))
    t = (', '.join(js(x) for x in f) if it else js(f))[:150]
    alle_treiber = ist_liste(f) and len(f) > 0 and all(re.match('^treiber/', js(x)) for x in f)
    k = L.text('freigabe_klammer', '(Marker-Datei weg; neu anlegen ist Sache des Admins)')
    return ['Freigabe fehlt: ' + t + ((' -- dieser Teil liest den Plan wieder auf dem alten Weg ' + k) if alle_treiber else (' -- dieser Teil steuert nicht mehr ' + k))]


@regel('rollen', r'^Rolle')
def r_rollen(L):   # SYSCHECK_V62 ROLLEN_V1
    p, pm = L.platte()
    if not (pm <= S['lxc_max_min'] and L.anlauf_min() > S['anlauf_min'] and js(p.attributes.get('rollen_status')).startswith('BEFUND')):
        return []
    r = p.attributes.get('rollen_befunde')
    if ist_liste(r) and len(r) > 0:
        return [('Rolle ' + js(x)[:140] + ' -- Zuordnung oder Quelle pruefen') if ': ' in js(x) else ('Rollen: ' + js(x)[:40] + ' ohne brauchbaren Wert -- die Liste steht im Zeugen (platte.py)') for x in r]
    return ['Rollen: ' + js(p.attributes.get('rollen_status'))[:100] + ' -- welche, steht nicht im Zeugen (platte.py)']


NACH_V68 = ('notabschaltung', 'platz', 'evcc_hut', 'ausfall', 'eingang_tot', 'netz_grenze', 'waerme_fehlt', 'laden_fehlt', 'einrichtung_gilt', 'absicht_gross', 'vorgabe_fehlt', 'ecoflow_schreibt', 'ha_fehler', 'lastprofil', 'motor_schweigt')   # im YAML hinter V68: nicht in ns.b, wenn V68 rechnet


@regel('treiber_kanal', r'^Vorgabe aus dem Plan: ', r'^Die Vorgabe aus dem Plan kommt nicht an', r'^.*: ob die Vorgabe aus dem Plan befolgt wird',
       r'^.* folgt der Vorgabe aus dem Plan nicht, obwohl freigegeben: ', r'^.* stellt nach Sicherheitsregeln: ', r'^.* stellt weiter nach Plan, obwohl ')
def r_treiber_kanal(L):   # SYSCHECK_V68 TREIBER_KANAL_V1 + V69 + V70, Gruppe B seit WAECHTER_V3 (Vortakt, Folge-Unterdrueckung)
    p, pm = L.platte()
    st = js(p.attributes.get('treiber_status')) if p is not None else ''
    tl = p.attributes.get('treiber_befunde') if p is not None else None
    if not (pm <= S['lxc_max_min'] and L.anlauf_min() > S['anlauf_min'] and st.startswith('BEFUND')):
        return []
    if not (ist_liste(tl) and len(tl) > 0):
        return ['Vorgabe aus dem Plan: ' + st[:100] + ' -- welches Geraet ihr nicht folgt, steht nicht im Zeugen (platte.py)']
    v = L.z(L.n('aus.verteiler'))
    vm = L.min_seit(v.last_updated) if v is not None else 9999
    vt = ts(v.last_updated, 0) if v is not None else 0
    zt = ts(p.attributes.get('publiziert_um'), 0)
    da = any(js(a).startswith('Die Vorgabe aus dem Plan kommt nicht an') for a in L.riegel_liste('befunde'))
    u70 = L.u70()
    out = []
    kaputt = js((L.extra.get('sperre_lage') or {}).get('kaputt') or SPERRE_WP_KAPUTT)
    for x in tl:
        if not kaputt.startswith(SPERRE_WP_KAPUTT) and isinstance(x, dict) and x.get('art') == 'app' and _fremd(L):   # ZEUGE_APP_V1: warum nichts stellt, sagt schon vorgabe_fehlt
            continue
        if not (isinstance(x, dict) and isinstance(x.get('text'), str) and len(x.get('text')) > 0):
            out.append('Vorgabe aus dem Plan: ein Eintrag des Zeugen ist nicht lesbar -- ob die Geraete ihr folgen, ist unklar (platte.py PLATTE_V8)')
            continue
        still = x.get('art') == 'plan' and (L.u55kein() or vm > S['treiber_plan_max_min'] or (vt > zt and not da))
        fo = x.get('folge')
        if ist_liste(fo):
            for n in fo:
                if isinstance(n, str) and len(n) > 3 and any(js(b).startswith(n + ' ') or js(b).startswith(n + ':') for b in L.bisher + out):
                    still = True
            if L._c.get('u69still') and 'BYD-Manager im Rueckfall' in fo:
                still = True
        if u70['ok'] and x.get('art') in ('rueckfall', 'plan', 'ohne_ziel') and (u70['na'] > 0 or len([w for w in js(x.get('stellweg')).split('+') if w not in u70['gesperrt']]) == 0):
            still = True
        if not still:
            out.append(js(x.get('text'))[:220])
    return out


EVCC_AUTOMATIK = {'battery': 'den Hausakku automatisch', 'full': 'den Hausakku und die Wallbox automatisch'}
EVCC_MODUS = {'normal': 'auf frei', 'hold': 'auf halten', 'charge': 'auf laden', 'holdcharge': 'auf nicht laden', 'holddischarge': 'auf halten', 'discharge': 'auf entladen'}


# EVCC_ABGLEICH_V1 (24.12.2026): am fremden Haus gibt es den Zeugen platte.py nicht. Dort liest die App evcc alle 5 min selbst (basis/evcc_quelle.py, Zustand evcc.abgleich); fuehrt sie den
# Hausakku ohne evcc und schaltet ihn wirklich, gilt dieselbe Regel. Stellt sie ihn ueber evcc, sagt es schon der Treiber (EVCC_KANAL_V1). Dazu der Strompreis: evcc plant das Laden der Autos mit seinem
# eigenen Tarif, der Plan mit dem der App. Rueckweg: sed -i 's/^EVCC_ABGLEICH = True/EVCC_ABGLEICH = False/' motor/waechter.py
EVCC_ABGLEICH = True


def _preisgrenze_mensch(a, steller_home):
    """steht in evcc eine Preisgrenze des Menschen? Stellt die App selbst eine (Auto-Stufe, EvccRahmen), rechnet die schon in evccs eigenem Preis: was dort vorher stand, sagt ihr Zustand."""
    if a.get('preisgrenze') is not True or not isinstance(a.get('preisgrenze_lp'), list):
        return a.get('preisgrenze') is True
    try:
        with open(os.path.join(steller_home, 'treiber', 'evcc_rahmen', 'zustand.json'), encoding='utf-8') as f:
            P = json.load(f)['rahmen']['preis']
        unser = {str(n) for n, x in P.items() if isinstance(x, dict) and x.get('mensch') is None}
    except Exception:   # noqa: BLE001 -- die App stellt hier keine
        unser = set()
    return any(str(n) not in unser for n in a['preisgrenze_lp'])


def _solar_von_evcc(L, eids, steller_home):
    """SOLAR_FORM_V1: nimmt der Plan hier die Solarprognose, die die App aus evcc liest? Gewaehlt in der Einrichtung, oder nichts gewaehlt und das Energie-Dashboard nennt keine (Reihenfolge: pv_serie in zeitreihe.py)"""
    if {L.n_opt(r) for r in eids if r.startswith('pv.')} & {e for r, e in eids.items() if r.startswith('pv.')}:
        return True
    if L.n_opt('pv.prognose_kurve') is not None:
        return False
    try:
        o = os.path.join(steller_home, 'zeitreihe')
        with open(os.path.join(o, max(x for x in os.listdir(o) if re.match(r'plan_[0-9]{8}_[0-9]{4}\.json\Z', x))), encoding='utf-8') as f:
            return not str(json.load(f).get('pv_quelle')).startswith('energy/')
    except Exception:   # noqa: BLE001 -- noch kein Plan
        return True


def evcc_abgleich_lesen(L, katalog, home, steller_home):
    """-> {'stand', 'akku': die App stellt den Hausakku ohne evcc, 'auto': evcc laedt die Autos, 'hut': wie evcc_hut in platte.py, 'preisgrenze', 'preis', 'pv': die Vergleiche mit dem juengsten Plan}
    oder None (die App liest hier kein evcc). Wirft nie."""
    try:
        oben = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        if oben not in sys.path:
            sys.path.insert(0, oben)
        from basis import evcc_quelle as EQ
        z = L.z(EQ.EIDS['evcc.abgleich']) if EVCC_ABGLEICH else None
        if z is None or not isinstance(z.attributes, dict) or z.attributes.get('stand') is None:
            return None
        a = z.attributes

        def wer(sw):
            try:
                return katalog.A.stellweg(sw).get('steller')
            except Exception:   # noqa: BLE001 -- diesen Stellweg gibt es hier nicht
                return None
        out = {'stand': a['stand'], 'akku': wer('hausakku') in ('eigen', 'ha_profil') and scharf_eintrag(home, 'hausakku') and not (NUR_GEWOLLT and not_aus_art(home)), 'auto': wer('auto') == 'evcc', 'preisgrenze': _preisgrenze_mensch(a, steller_home),
               'hut': dict({k: a.get(k) for k in ('steuerbar', 'optimizer', 'automatik', 'netzlade_grenze', 'entladesperre', 'modus_extern', 'netz_entladen', 'netz_entlade_grenze')}, status=js(z.state), stand=a['stand']),
               'preis': None, 'pv': None,
               'solar_fremd': a.get('solar_fremd') is True and _solar_von_evcc(L, EQ.EIDS, steller_home)}   # SOLAR_FORM_V1: nur, wo der Plan die Prognose von evcc nimmt
    except Exception:   # noqa: BLE001
        return None
    try:
        ord_ = os.path.join(steller_home, 'verteiler')
        with open(os.path.join(ord_, max(x for x in os.listdir(ord_) if re.match(r'plan_[0-9]{8}_[0-9]{4}\.json\Z', x))), encoding='utf-8') as f:
            d = json.load(f)
        if not -300 <= L.jetzt - ts(d.get('stand'), 0) <= 3600:
            return out
        t_ = [int(ts(x, 0)) for x in d['zeiten']]
        out['preis'] = EQ.preis_vergleich(a.get('preis_ab'), a.get('preis_ct'), {t: c for t, c, q in zip(t_, d['preis_ct'], d['preis_quelle']) if q in ('heute', 'morgen')})   # was die App selbst nur schaetzt, zaehlt nicht
        m_ = (dt.datetime.fromtimestamp(L.jetzt).astimezone().date() + dt.timedelta(days=1)).isoformat()
        P = [x for t, x in zip(d['zeiten'], d['reihen']['pv']) if js(t)[:10] == m_]
        out['pv'] = EQ.pv_vergleich(a.get('pv_morgen_kwh'), sum(P)) if len(P) >= 92 else None
    except Exception:   # noqa: BLE001 -- kein Plan, ein alter Plan: dann gibt es nichts zu vergleichen
        pass
    return out


def _evcc_hut(L):
    """-> (evcc_hut, Minuten seit der Zeuge schrieb): vom Rechner, sonst von der App (EVCC_ABGLEICH_V1)"""
    x = L.extra.get('evcc_abgleich')
    try:
        p, pm = L.platte()
    except NichtDa:
        if not x:
            raise
        p, pm = None, 9999
    h = p.attributes.get('evcc_hut') if p is not None else None
    if isinstance(h, dict) or not x:
        return h, pm
    return (x['hut'], 0) if x.get('akku') else (None, pm)


@regel('evcc_hut', r'^evcc kann den Hausakku mitsteuern')
def r_evcc_hut(L):   # SYSCHECK_V66 EIN_HUT_V1, Gruppe B seit WAECHTER_V3 (HALTEN aus befund_reif des Vortakts)
    h, pm = _evcc_hut(L)
    if not (pm <= S['lxc_max_min'] and isinstance(h, dict) and not js(h.get('status')).startswith('AUS')):
        return []
    if js(h.get('status')) == 'OK' and (L.jetzt - ts(h.get('stand'), 0)) / 60 <= S['evcc_max_min']:
        if not h.get('steuerbar') == True:   # noqa: E712 (wie Jinja: == true)
            return []
        g = []
        a, o = h.get('automatik'), h.get('optimizer')
        if a is not None and js(a).lower() not in ('off', 'false', '0', '', 'none'):
            g.append(('der evcc-Optimierer steuert ' + EVCC_AUTOMATIK.get(js(a).lower(), 'automatisch (Stufe unbekannt)')) if o == True   # noqa: E712
                     else 'die Automatik des evcc-Optimierers ist eingestellt, der Optimierer selbst ist aus')
        elif a is None and o == True:   # noqa: E712
            g.append('der evcc-Optimierer ist an (ob er automatisch steuert, sagt evcc nicht)')
        if h.get('netzlade_grenze') is not None:
            g.append('evcc laedt den Hausakku aus dem Netz, sobald der Strom billig genug ist')
        if h.get('entladesperre') == True:   # noqa: E712
            g.append('evcc sperrt das Entladen des Hausakkus beim schnellen oder geplanten Laden des Autos')
        me = h.get('modus_extern')
        if me is not None and js(me).lower() not in ('', 'unknown', 'none'):
            g.append('ein anderes Programm stellt den Hausakku ueber evcc ' + EVCC_MODUS.get(js(me).lower(), '(Modus unbekannt)'))
        if h.get('netz_entladen') == True or h.get('netz_entlade_grenze') is not None:   # noqa: E712
            g.append('evcc darf den Hausakku ins Netz entladen')
        return ['evcc kann den Hausakku mitsteuern, dann steuern zwei am selben Akku -- ' + ', '.join(g) + ' -- in evcc abschalten oder bewusst so lassen'] if g else []
    r = L.riegel.get('befund_reif') if isinstance(L.riegel, dict) else L.vorher.get('befund_reif')
    if not isinstance(r, (list, tuple, dict)):
        return []
    return [js(a) for a in L.riegel_liste('befunde') if js(a).startswith('evcc kann den Hausakku mitsteuern') and js(a)[:40] in r]


AUSFALL_FREMD = True   # AUSFALL_FREMD_V1, EINGANG_TOT_V1 (22.12.2026, 79 fremde Haeuser: nur der Netzzaehler wurde gemeldet). Rueckweg: sed -i 's/^AUSFALL_FREMD = True/AUSFALL_FREMD = False/' motor/waechter.py
QUELLE_NENNEN = True   # QUELLE_NENNEN_V1 (Zweitpruefer 22.12.2026): ein umgerechneter Wert nennt und misst seine tote Quelle. Rueckweg: sed -i 's/^QUELLE_NENNEN = True/QUELLE_NENNEN = False/' motor/waechter.py


@regel('ausfall', r'^Ausfall: ')
def r_ausfall(L):   # SYSCHECK_V45 (2), V63
    oh, oz = L.u63()
    es, ec = L.n_opt('d2.status'), L.n_opt('d2.soc')
    d2leer = L.s(es).lower() not in ('online', 'on') and fl(L.s(ec), 100) <= S['d2_leer_pct']
    fremd = AUSFALL_FREMD and getattr(L, 'melder', None) == 'integration'
    out = []   # an einem Haus ohne Rechner stehen die Messwerte in eingang_tot
    for ref, txt, d2 in (('netz.w', 'Netzzaehler (Gen24): der Zeuge der harten Regel (WP zieht Netz) und die Stopp-Klauseln Netz/Akku sind blind', False),
                         ('d2.modus', 'EcoFlow-Modus: ecoflow_ost_manager kann nicht schalten', True),
                         ('d2.ladegrenze', 'EcoFlow-Ladegrenze: ecoflow_ost_manager kann sie nicht setzen', True)):
        if d2 and oz or fremd and not d2:
            continue
        if fremd:
            txt = ('Betriebsart' if ref == 'd2.modus' else 'Ladegrenze') + ' des Zusatzakkus: die Steuerung kann sie nicht stellen'
        e = L.n_opt(ref) if d2 else L.n(ref)
        if e is None:
            continue
        z = L.z(e)
        if z is None:
            if L.anlauf_min() > S['anlauf_min']:
                out.append('Ausfall: ' + e + ' fehlt -- ' + txt)
        elif z.state in ('unavailable', 'unknown') and not (d2 and d2leer):
            m = L.min_seit(z.last_changed)
            if m > S['ausfall_max_min']:
                out.append('Ausfall: ' + e + ' ' + z.state + ' seit ' + js(m) + ' min (Grenze ' + js(S['ausfall_max_min']) + ') -- ' + txt)
    return out


# EINGANG_TOT_V1 (WAECHTER_V16): woraus der Plan rechnet, je Geraet: (Name, Folge, Rollen). Nur, wo die App selbst meldet (Haus ohne Rechner); am Referenzstandort pruefen das die
# Regeln oben. Bewusst nicht dabei, weil gesund lange ohne Wert: Heizstab und Kessel (schlafen), Restdauer und Restenergie des Autos, der Tagesertrag der PV.
# Jeder Ausfall steht im Stand (Feld eingang) mit seinem Beginn, bis wieder ein Wert kommt: ein Neustart von Home Assistant stempelt alle Zeiten neu und ist keine Entwarnung.
EINGANG_AKKU, EINGANG_NETZ, EINGANG_PV, EINGANG_WALLBOX, EINGANG_PROGNOSE = 'Hausakku', 'Netzzaehler', 'PV-Anlage', 'Wallbox', 'Solar-Prognose'
EINGANG_AKKU_W = 'Leistung des Hausakkus'
EINGANG_PREIS = 'Strompreis'
EINGANG_OHNE_PLAN = ('Pufferspeicher', 'Aussentemperatur')   # ohne einen dieser Werte rechnet der Verteiler keinen neuen Plan
EINGANG_TEILE = ((EINGANG_NETZ, 'die Steuerung sieht weder Netzbezug noch Einspeisung', ('netz.w',)),
                 (EINGANG_AKKU, 'der Plan rechnet ohne ihn, er regelt sich solange selbst', ('akku.soc',)),
                 (EINGANG_AKKU_W, 'der Verbrauch im Haus ist nicht zu berechnen', ('akku.lade_w', 'akku.entlade_w')),
                 (EINGANG_PV, 'die Steuerung sieht keinen Solarstrom', ('pv.w',)),
                 ('Pufferspeicher', 'der Plan kennt den Vorrat an Waerme nicht', ('puffer.oben_c', 'puffer.mitte_c', 'puffer.unten_c')),
                 ('Warmwasserspeicher', 'der Plan kennt den Vorrat an Warmwasser nicht', ('ww.oben_c', 'ww.unten_c')),
                 ('Aussentemperatur', 'der Plan kennt den Waermebedarf nicht', ('aussen.kessel_c',)),
                 (EINGANG_PROGNOSE, 'der Plan rechnet mit einem Ersatzwert', ('pv.prognose_rest_kwh', 'pv.prognose_heute_kwh', 'pv.prognose_morgen_kwh')),
                 ('Waermepumpe', 'die Steuerung sieht nicht, ob sie arbeitet', ('wp.verdichter',)),
                 ('Raumthermometer', 'der Plan kennt die Raumtemperatur nicht', ('haus.eg_c',)),
                 (EINGANG_PREIS, 'der Plan rechnet mit geschaetzten Preisen', ('preis.tibber',)),
                 (EINGANG_WALLBOX, 'der Plan kennt das Auto nicht oder nur unvollstaendig', ('auto.verbunden', 'auto.laedt', 'auto.w', 'auto.modus')))
EINGANG_SCHLAEFT_MIT = (EINGANG_AKKU, EINGANG_AKKU_W, EINGANG_NETZ)   # misst mancher Wechselrichter selbst: sie verstummen abends mit ihm
EINGANG_FOLGE = {n: f for n, f, _r in EINGANG_TEILE}
EINGANG_WARTET = ('Waermepumpe', EINGANG_WALLBOX)   # nach einem Neustart stehen ihre Werte gesund auf unknown, bis sich etwas aendert: erst nach EINGANG_WARTET_MIN
EINGANG_WARTET_MIN = 10080       # sieben Tage: im Sommer laeuft ein Verdichter lange nicht an
EINGANG_EVCC_S = (-600, 1500)       # EVCC_EINMAL_V1: so nah am Verstummen von evcc (der Plan merkt es bis zu 15 min spaeter) haengt der Wert wohl an evcc; Rueckweg: (0, -1)
EINGANG_ZUSAMMEN_S = 600          # so nah beieinander ausgefallen: eine Ursache, eine Meldung
EINGANG_HELL_MIN = 180            # nach Sonnenaufgang: Wechselrichter wachen im Winter spaet auf
EINGANG_DAEMMERUNG_S = (-7200, 5400)   # um den Sonnenuntergang (trueber Tag: frueher): der Wechselrichter geht schlafen, mancher nimmt Akku und Netzzaehler mit
SCHLAF_SPAET = True               # SCHLAF_SPAET_V1 (23.12.2026). Rueckweg: sed -i 's/^SCHLAF_SPAET = True/SCHLAF_SPAET = False/' motor/waechter.py
SCHLAF_MIT_PV = True              # SCHLAF_MIT_PV_V1 (23.12.2026). Rueckweg: sed -i 's/^SCHLAF_MIT_PV = True/SCHLAF_MIT_PV = False/' motor/waechter.py
EINGANG_MIT_PV_S = 1800           # so nah an der PV verstummt: derselbe Wechselrichter geht schlafen
EINGANG_PV_KLEIN_W = 100.0        # brachte die PV zuletzt weniger, ist der Wechselrichter wohl eingeschlafen
EINGANG_WACH_S = 1800             # so lange am Stueck Werte: das Geraet schlaeft nicht mehr
EINGANG_SCHNEE_MIN = 3600         # morgens gar nicht erst aufgewacht: erst nach 60 h (Schnee auf den Modulen)
EINGANG_PV_STEHT_MIN = 360        # am Tag
EINGANG_PV_AB_W, EINGANG_SOC_MIN, EINGANG_SOC_ANTEIL_H, EINGANG_FLUSS_MIN = 50.0, 360, 0.2, 60   # Ladestand steht, obwohl seit 60 min mehr als 20 % der Kapazitaet je Stunde fliessen
EINGANG_PROGNOSE_MIN = 180        # ein kurzer Aussetzer der Prognose weckt niemanden
EINGANG_PLAN_KOMMT_MIN = 30       # der Messwert ist wieder da, der Verteiler rechnet erst im naechsten Takt
EINGANG_FEHLT_PLAN = 'Kein Plan: es fehlen Werte, bis dahin gelten die Sicherheitsregeln -- '
EINGANG_MERKER, EVCC_TOT = 'eingang', 'RUECKFALL: evcc nicht lesbar'     # Feld im Stand; Attribut auto_ladung des Verteilers (vt_03 auto_ladung_evcc)
EVCC_NICHT_GEFRAGT = ('AUS', 'nicht gelesen', 'RUECKFALL: nur gemessen', 'RUECKFALL: nicht gelesen', 'RUECKFALL: Baustein') + tuple('RUECKFALL: %d Autos' % n for n in range(2, 10))


def _eingang_an(L):
    return AUSFALL_FREMD and getattr(L, 'melder', None) == 'integration'


def _eingang_w(z):
    """Leistung einer Entity in W oder None"""
    e = z.attributes.get('unit_of_measurement', 'W') if z is not None else None
    f = {'W': 1.0, 'kW': 1000.0, 'MW': 1e6}.get(e) if isinstance(e, str) else None
    try:
        w = float(z.state) * f if f else None
    except ValueError:
        return None
    return w if w is not None and abs(w) < 1e9 else None


def _eingang_uhr(t):
    return tsc(t, '%d.%m. %H:%M')


def _eingang_zahl(x):
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) and 0 < x < 1e11 else None


def _eingang_worte(N):
    """die Namen im Text: ist der Hausakku ganz weg, steht seine Leistung nicht noch einmal daneben"""
    return [n for n in N if n != EINGANG_AKKU_W or EINGANG_AKKU not in N]


NORM_NAME_RE = re.compile(r'^\w+\.es_(norm_|boersenpreis|pv_ersatz|pv_evcc|evcc_)')   # basis/norm.py norm_eid; was die App selbst holt (basis/ha.py APP_QUELLEN_V1): beides gibt es in Home Assistant nicht


def _eingang_satz(L, t, E):
    """der Text samt Ort, hoechstens so lang, wie der Melder ihn traegt (220): lieber ohne Ort als mitten im Wort zu Ende"""
    E = [e for e in E if not NORM_NAME_RE.match(e)]
    kurz = ' (in Home Assistant: ' + E[0] + ')' if E else ''
    return next((t + x for x in (_eingang_wo(L, E), kurz) if len(t + x) <= 220), t)


def _eingang_wo(L, E):
    """wo der Mensch nachsieht: der Name in Home Assistant und die Entity; einen von der App gerechneten Wert ohne Quelle dort gibt es in Home Assistant nicht (P7-C1)"""
    E = [e for e in E if not NORM_NAME_RE.match(e)]
    if not E:
        return ''
    z = L.z(E[0])
    n = z.attributes.get('friendly_name') if z is not None else ''
    return (' (in Home Assistant: ' + (n + ', ' if isinstance(n, str) and n else '') + E[0] + (' gibt es nicht mehr' if z is None else '')
            + (' und ' + js(len(E) - 1) + ' weitere' if len(E) > 1 else '') + ')')


def _eingang_sonne(L):
    """(Minuten seit Sonnenaufgang oder None bei Nacht, letzter Sonnenaufgang, letzter Sonnenuntergang). Die Zeiten aus den Attributen (last_changed setzt jeder Neustart
    neu); fehlen sie, gelten die gemerkten um ganze Tage weiter, und wo es sun.sun nie gab, ein Tag von 9 bis 17 Uhr"""
    if 'sonne' in L._c:
        return L._c['sonne']
    z, alt = L.z('sun.sun'), L.vorher.get(EINGANG_MERKER)
    v = alt.get('sonne') if isinstance(alt, dict) else None
    Z = [ts(z.attributes.get(k), 0) if z is not None else 0 for k in ('next_rising', 'next_setting')]
    bekannt = min(Z) > 0
    if not bekannt:
        bekannt = isinstance(v, list) and len(v) == 2 and all(_eingang_zahl(t) for t in v)
        Z = list(v) if bekannt else [dt.datetime.fromtimestamp(L.jetzt).replace(hour=h, minute=0, second=0, microsecond=0).timestamp() for h in (9, 17)]
    auf, ab = [t - 86400 * math.ceil((t - L.jetzt) / 86400) for t in Z]
    L.sonne_bekannt, L.sonne_merker = bekannt, [auf, ab] if bekannt else None
    L._c['sonne'] = ((L.jetzt - auf) / 60 if auf > ab else None), auf, ab
    return L._c['sonne']


def _eingang_tote(L, alt):
    """{Name: {seit, wartet, e}} -- was gerade keinen Wert liefert; der Beginn kommt aus dem Stand, solange nie ein Wert dazwischen kam"""
    out = {}
    for name, _folge, rollen in EINGANG_TEILE:
        try:
            E = list(dict.fromkeys(e for e in (L.n_opt(k) for k in rollen) if e is not None))
            Q = list(dict.fromkeys(q for e in E for q in quellen_von(L, e)))
            weg = [q for q in Q if L.z(q) is None]
            tot = [q for q in Q if L.z(q) is not None and L.z(q).state in TOT]
            krumm = [] if weg or tot else [e for e in E if L.z(e) is not None and quellen_von(L, e) != [e] and L.z(e).state in TOT
                                          and not {'reihe', 'zaehler'} & set(L.z(e).attributes['norm'])]   # eine Vorhersage-Reihe und ein Zaehlerstand haben ihre eigenen Luecken
            if not (weg or tot or krumm):
                continue
            wartet = not weg and not krumm and all(L.z(q).state == 'unknown' for q in tot)
            seit = min([t for t in (ts(L.z(q).last_changed, 0) for q in tot) if t > 0] or [L.jetzt])
            v = alt.get(name) if isinstance(alt.get(name), dict) else {}
            if wartet and _eingang_zahl(v.get('seit')) and v.get('wartet') is False and (L.jetzt - v['seit']) / 60 > S['ausfall_max_min']:
                wartet = False   # der Ausfall zaehlte schon: 'unknown' nach einem Neustart ist noch kein Wert
            if _eingang_zahl(v.get('seit')) and (v.get('wartet') is True) <= wartet:   # aus 'wartet' wurde ein Ausfall: der zaehlt ab jetzt
                seit = min(seit, v['seit'])
            out[name] = {'seit': seit, 'wartet': wartet, 'e': weg + tot or quellen_von(L, krumm[0])}
        except Exception as x:   # noqa: BLE001 -- ein krummes Ding verdeckt die anderen nicht
            L.eingang_fehler = '%s: %s' % (name, type(x).__name__)
    return out


def _eingang_zaehlt(L, name, x, evcc):
    """False: der fehlende Wert ist noch kein Ausfall -- weder allein noch in einer Gruppe noch als Grund fuer 'Kein Plan'"""
    if x['wartet'] and name in EINGANG_WARTET and (L.jetzt - x['seit']) / 60 <= EINGANG_WARTET_MIN:
        return False
    return name != EINGANG_WALLBOX or evcc is not None   # eine Wallbox darf ausgeschaltet sein; kommt sie ueber evcc, ist sie immer da


def _eingang_reif(L, name, T):
    """ist dieser Ausfall fuer sich eine Meldung wert?"""
    alter, hell = (L.jetzt - T[name]['seit']) / 60, _eingang_sonne(L)[0]
    if alter <= S['ausfall_max_min']:
        return False
    wach = hell is not None and hell > EINGANG_HELL_MIN
    if name == EINGANG_PV:
        return wach and (not _eingang_schlaeft(L, T) or alter > EINGANG_SCHNEE_MIN)
    return wach or not _eingang_schlaeft(L, T, name)


def _eingang_gewohnt(L):
    """SCHLAF_MIT_PV_V1: {Name: wann zuletzt} -- wer in den letzten Tagen eine Nacht verschlief und am Morgen von selbst wiederkam"""
    alt = L.vorher.get(EINGANG_MERKER)
    g = alt.get('gewohnt') if isinstance(alt, dict) else None
    return {n: t for n, t in (g if isinstance(g, dict) else {}).items() if n in EINGANG_SCHLAEFT_MIT and _eingang_zahl(t) and 0 <= L.jetzt - t <= 86400 * AKKU_BLIND_TAGE}


def _eingang_mit_pv(L, T, name):
    """SCHLAF_MIT_PV_V1: verstummte es am Abend zusammen mit der PV (derselbe Wechselrichter), oder ist sein Schlaf bekannt? Sonst ist es ein Ausfall mit der gewohnten Frist.
    Wer heute Nacht schon schlief, schlaeft bis zum Morgen, auch wenn die PV vor ihm aufwacht"""
    if EINGANG_PV in T and abs(T[name]['seit'] - T[EINGANG_PV]['seit']) <= EINGANG_MIT_PV_S or name in _eingang_gewohnt(L):
        return True
    alt, hell = L.vorher.get(EINGANG_MERKER), _eingang_sonne(L)[0]
    v = alt.get('schlief') if isinstance(alt, dict) else None
    return isinstance(v, dict) and bool(_eingang_zahl(v.get(name))) and (hell is None or hell <= EINGANG_HELL_MIN)


def _eingang_nachts(L, t):
    """SCHLAF_SPAET_V1: liegt t zwischen Sonnenuntergang und Sonnenaufgang? Mancher Wechselrichter schlaeft erst, wenn der Akku leer ist"""
    _hell, auf, ab = _eingang_sonne(L)
    return SCHLAF_SPAET and (t - ab) % 86400 <= (auf - ab) % 86400


def _eingang_schlaeft(L, T, name=EINGANG_PV):
    """ist dieses Geraet wohl nur mit der Sonne schlafen gegangen? Es verstummte um einen Sonnenuntergang herum (heute oder an einem Tag davor); die PV auch am Tag, wenn sie
    zuletzt kaum noch etwas brachte (Schnee, Nebel); Hausakku und Netzzaehler auch zusammen mit der PV (derselbe Wechselrichter)"""
    if name not in T or name not in (EINGANG_PV, *EINGANG_SCHLAEFT_MIT):
        return False
    _hell, auf, ab = _eingang_sonne(L)
    d = (T[name]['seit'] - ab + 43200) % 86400 - 43200
    if EINGANG_DAEMMERUNG_S[0] <= d <= EINGANG_DAEMMERUNG_S[1] and (name == EINGANG_PV or not SCHLAF_MIT_PV or _eingang_mit_pv(L, T, name)):
        return True
    if name != EINGANG_PV and name in _eingang_gewohnt(L) and _eingang_nachts(L, T[name]['seit']):   # SCHLAF_SPAET_V1: einmal gemeldet, dann bekannt
        return True
    if name == EINGANG_PV:
        W = [L._c['pv_letzt'].get(q) for q in T[name]['e']]
        tags = (T[name]['seit'] - auf) % 86400 <= (ab - auf) % 86400
        return all(w is not None and w <= EINGANG_PV_KLEIN_W for w in W) and (tags or not L.sonne_bekannt)
    return EINGANG_PV in T and abs(T[name]['seit'] - T[EINGANG_PV]['seit']) <= EINGANG_ZUSAMMEN_S and _eingang_schlaeft(L, T)


def _preise_fehlen(L, a):
    """PREIS_FEHLT_V1: der Plan rechnet ohne echte Preise -- er nennt den festen Ersatzpreis, oder die Reihe ist zu Ende (die Quelle lebt, liefert aber nichts Neues)"""
    if js(a.get('preis_quelle')).startswith('FALLBACK'):
        return True
    bis = ts(a.get('preis_bis'), 0)
    return bool(bis) and bis + 3600 <= ts(a.get('publiziert_um'), 0)


def eingang_stand(L):
    """der Merker dieses Takts (einmal gerechnet): tot {Name: Beginn ...}, gruppen [gemeldete Ausfaelle, je Ursache einer], evcc, prognose, fluss, gleich, plan"""
    if 'eingang' in L._c:
        return L._c['eingang']
    alt = L.vorher.get(EINGANG_MERKER)
    alt = alt if isinstance(alt, dict) else {}
    st = js(L.a(L.n_opt('aus.verteiler'), 'auto_ladung')) if L.z(L.n_opt('aus.verteiler')) is not None else 'nicht gelesen'
    evcc = _eingang_zahl(alt.get('evcc'))
    if st.startswith('AUS') or getattr(L, 'evcc_da', True) is False:   # EVCC_WEG_V1: die App hat keine Adresse (mehr)
        evcc = None
    elif not st.startswith(EVCC_TOT) and not st.startswith(EVCC_NICHT_GEFRAGT) and st not in ('', 'None', 'none'):
        evcc = L.jetzt
    evcc_tot = _eingang_zahl(alt.get('evcc_tot')) if evcc is not None and evcc < L.jetzt else None   # seit wann es nicht mehr antwortet; ohne Aussage (kein Plan) bleibt es, wie es war
    if evcc_tot is None and evcc is not None and st.startswith(EVCC_TOT):
        evcc_tot = evcc if L.jetzt - evcc <= 1800 else L.jetzt
    alle = _eingang_tote(L, alt.get('tot') if isinstance(alt.get('tot'), dict) else {})
    T = {k: x for k, x in alle.items() if _eingang_zaehlt(L, k, x, evcc)}
    hell, _auf, ab = _eingang_sonne(L)
    vor, pvw = alt.get('pv_letzt') if isinstance(alt.get('pv_letzt'), dict) else {}, L.n_opt('pv.w')
    L._c['pv_letzt'] = {q: x for q, x in ((q, abs(_eingang_w(L.z(q))) if _eingang_w(L.z(q)) is not None else fl(vor.get(q), None)) for q in (quellen_von(L, pvw) if pvw else ())) if x is not None}
    um = _eingang_zahl(alt.get('um'))
    if um and um < ab:   # die App war ueber den Sonnenuntergang aus
        for x in (EINGANG_PV, *EINGANG_SCHLAEFT_MIT):
            if x in T and x not in (alt.get('tot') or {}):
                T[x]['seit'] = min(T[x]['seit'], ab)
    schlief, wach = {}, {}   # wer nachts einmal kurz antwortet, schlaeft danach weiter; wer EINGANG_WACH_S am Stueck liefert, ist wach
    va, wa = (alt.get(k) if isinstance(alt.get(k), dict) else {} for k in ('schlief', 'wach'))
    if hell is not None and any(abs(_eingang_w(L.z(q)) or 0) > EINGANG_PV_KLEIN_W for q in (quellen_von(L, pvw) if pvw else ())):
        va = {}   # die Sonne ist da und die PV liefert: die Nacht ist vorbei
    frueh = hell is None or hell <= EINGANG_HELL_MIN
    for x in (EINGANG_PV, *EINGANG_SCHLAEFT_MIT):
        v = _eingang_zahl(va.get(x)) if frueh else None
        if v and x in T and x not in (alt.get('tot') or {}):
            T[x]['seit'] = min(T[x]['seit'], v)
        if x in T and _eingang_schlaeft(L, T, x):
            schlief[x] = T[x]['seit']
        elif v and x not in T:
            seit = min(_eingang_zahl(wa.get(x)) or L.jetzt, L.jetzt)
            if L.jetzt - seit < EINGANG_WACH_S:
                schlief[x], wach[x] = v, seit
    if not alt and hell is None and EINGANG_PV in T:   # allererster Takt bei Nacht: wer jetzt mit der PV schweigt, schlaeft seit Sonnenuntergang
        mit = [x for x in T if abs(T[x]['seit'] - T[EINGANG_PV]['seit']) <= EINGANG_ZUSAMMEN_S]
        rest = [x for x in alle if x not in (EINGANG_PV, *EINGANG_SCHLAEFT_MIT) and not alle[x]['wartet'] and abs(alle[x]['seit'] - T[EINGANG_PV]['seit']) <= EINGANG_ZUSAMMEN_S]
        for x in mit if not rest else ():
            T[x]['seit'] = min(T[x]['seit'], ab)
    gewohnt = _eingang_gewohnt(L)   # SCHLAF_MIT_PV_V1: am Abend verstummt, Stunden still, vor dem Vormittag von selbst wieder da
    for x, v in (alt.get('tot') if isinstance(alt.get('tot'), dict) else {}).items():
        v = _eingang_zahl(v.get('seit')) if isinstance(v, dict) and x in EINGANG_SCHLAEFT_MIT and x not in alle and frueh else None
        if v and L.jetzt - v >= AKKU_BLIND_NACHT_S and (EINGANG_DAEMMERUNG_S[0] <= (v - ab + 43200) % 86400 - 43200 <= EINGANG_DAEMMERUNG_S[1] or _eingang_nachts(L, v)):
            gewohnt[x] = L.jetzt
    G = []
    for g in alt.get('gruppen') if isinstance(alt.get('gruppen'), list) else []:
        if not (isinstance(g, dict) and _eingang_zahl(g.get('seit')) and isinstance(g.get('namen'), list)):
            continue
        n = [x for x in g['namen'] if isinstance(x, str) and x in T]
        if n == [EINGANG_PV] and g['namen'] != n and _eingang_schlaeft(L, T):
            n = []   # die anderen sind wieder da, der Wechselrichter schlaeft nur
        if n:
            G.append({'seit': g['seit'], 'namen': n})
    frei = sorted((x for x in T if not any(x in g['namen'] for g in G)), key=lambda x: T[x]['seit'])
    schlaf = _eingang_schlaeft(L, T)
    kette = []
    for x in frei:
        g = next((g for g in G if abs(T[x]['seit'] - g['seit']) <= EINGANG_ZUSAMMEN_S and not (x == EINGANG_PV and schlaf)), None)
        if g is None and x == EINGANG_PV and hell is not None and hell > EINGANG_HELL_MIN:   # der Wechselrichter starb nachts, morgens fehlt auch die Sonne: dieselbe Ursache
            g = next((g for g in G if T[x]['seit'] < g['seit'] and (EINGANG_AKKU in g['namen'] or EINGANG_NETZ in g['namen'])), None)
        if g is not None:
            g['namen'] = g['namen'] + [x]
        elif kette and T[x]['seit'] - T[kette[-1][-1]]['seit'] <= EINGANG_ZUSAMMEN_S:
            kette[-1].append(x)
        else:
            kette.append([x])
    for k in kette:
        if any(_eingang_reif(L, x, T) for x in k):
            if EINGANG_PV in k and k != [EINGANG_PV] and schlaf and not (hell is not None and hell > EINGANG_HELL_MIN):
                k.remove(EINGANG_PV)
            G.append({'seit': T[k[0]]['seit'], 'namen': k})
    p = L.z(L.n_opt('aus.zeitreihe_plan_48h'))
    pe = p.attributes.get('pv_ersatz') if p is not None else None   # zeitreihe.py: art ausfall | keine | kurz (kurz ist kein Fehler), fehlt = alles in Ordnung
    prog = _eingang_zahl(alt.get('prognose')) if p is None or p.state in TOT else None   # nach einem Neustart fehlt der Plan kurz: keine Entwarnung
    if isinstance(pe, dict) and pe.get('art') in ('ausfall', 'keine'):
        prog = min([t for t in (_eingang_zahl(alt.get('prognose')), _eingang_zahl(ts(pe.get('seit'), 0)), L.jetzt) if t])
    preis = _eingang_zahl(alt.get('preis')) if p is None or p.state in TOT else None
    if p is not None and p.state not in TOT and L.n_opt('preis.tibber') is not None and _preise_fehlen(L, p.attributes):
        preis = min(_eingang_zahl(alt.get('preis')) or L.jetzt, L.jetzt)
    # seit wann ein Wert gleich ist: die juengste Aenderung seiner Quellen; ist es gemeldet, gilt der Beginn ueber einen Neustart hinweg
    steht = {k: any(isinstance(t, str) and t.startswith(x) for t in L.vorher_liste('befunde')) for k, x in (('pv.w', 'Die PV-Leistung steht'), ('akku.soc', 'Der Ladestand des Hausakkus steht'))}
    halten, gleich, va = [], {}, alt.get('gleich') if isinstance(alt.get('gleich'), dict) else {}
    for k in ('pv.w', 'akku.soc'):
        z = L.z(L.n_opt(k))
        if z is None or z.state in TOT:   # gemeldet, und Home Assistant startet gerade neu: der Stillstand gilt weiter, bis der Ausfall selbst zaehlt
            x = alle.get(EINGANG_PV if k == 'pv.w' else EINGANG_AKKU)
            if steht[k] and isinstance(va.get(k), list) and len(va[k]) == 2 and _eingang_zahl(va[k][1]) and x and (L.jetzt - x['seit']) / 60 <= S['ausfall_max_min']:
                gleich[k] = list(va[k])
                halten.append(k)
        else:
            t = max([ts(L.z(q).last_changed, 0) for q in quellen_von(L, z.entity_id) if L.z(q) is not None] or [0]) or L.jetzt
            v = va.get(k)
            gleich[k] = [z.state, t]
            if steht[k] and isinstance(v, list) and len(v) == 2 and v[0] == z.state and _eingang_zahl(v[1]):   # gemeldet gilt, bis eine andere Zahl kommt -- auch wenn der Akku gerade ruht
                gleich[k][1] = min(t, v[1])
                halten.append(k)
    w = max([abs(x) for x in (_eingang_w(L.z(L.n_opt(k))) for k in ('akku.lade_w', 'akku.entlade_w')) if x is not None] or [0.0])
    fluss = (_eingang_zahl(alt.get('fluss')) or L.jetzt) if w > EINGANG_SOC_ANTEIL_H * 1000 * _eingang_kap(L) else None
    krit = [x for x in T if x in EINGANG_OHNE_PLAN]
    plan = L.jetzt if krit else _eingang_zahl(alt.get('plan'))   # wann zuletzt ein Wert fehlte, ohne den es keinen Plan gibt
    L._c['eingang'] = {'tot': alle, 'gruppen': G, 'evcc': evcc, 'evcc_tot': evcc_tot, 'prognose': prog, 'preis': preis, 'gleich': gleich, 'fluss': fluss, 'plan': plan,
                       'pv_letzt': L._c['pv_letzt'], 'schlief': schlief, 'wach': wach, 'gewohnt': gewohnt, 'sonne': L.sonne_merker, 'um': L.jetzt}
    L._c['halten'] = halten
    return L._c['eingang']


def _eingang_plan_namen(L):
    """die Geraete, die fehlen, wenn es ihretwegen keinen Plan gibt (samt allem, was zugleich ausfiel); rechnet der Verteiler gar nicht, liegt es nicht an ihnen"""
    v = L.z(L.n('aus.verteiler'))
    if v is None or L.min_seit(v.last_updated) > S['lxc_max_min']:
        return []
    st = eingang_stand(L)
    T = {n: x for n, x in st['tot'].items() if _eingang_zaehlt(L, n, x, st['evcc'])}
    krit = [x for x in T if x in EINGANG_OHNE_PLAN]
    schlaf = _eingang_schlaeft(L, T)
    return [x for x in T if x in krit or not (x == EINGANG_PV and schlaf) and any(abs(T[x]['seit'] - T[k]['seit']) <= EINGANG_ZUSAMMEN_S for k in krit)]


def kein_plan_text(L):
    """EINGANG_TOT_V1: gibt es am Haus ohne Rechner keinen Plan, weil ein Messwert fehlt, dann sagt der Text genau das -- eine Ursache, eine Meldung"""
    texte = _kein_plan(L)
    if not texte or not _eingang_an(L):
        return texte
    st = eingang_stand(L)
    N = _eingang_plan_namen(L)
    if N:
        return [EINGANG_FEHLT_PLAN + ', '.join(_eingang_worte(N)) + _eingang_wo(L, [e for x in N for e in st['tot'][x]['e']])]   # AUSFALL_KLAR_V1: ohne diesen Wert kann es keinen Plan geben, die Meldung des Planers waere nur die Folge davon
    if st['plan'] and (L.jetzt - st['plan']) / 60 <= EINGANG_PLAN_KOMMT_MIN and any(isinstance(t, str) and t.startswith(EINGANG_FEHLT_PLAN) for t in L.vorher_liste('befunde')):
        return [EINGANG_FEHLT_PLAN + 'sie sind wieder da, der neue Plan kommt gleich']
    if L.extra.get('plan_lage'):   # PLAN_LAGE_V1: die App kennt die Ursache -- derselbe Satz wie auf der Seite
        satz, art = L.extra['plan_lage']
        return [] if art == 'start' else ['Kein Plan: ' + satz + ('' if art != 'offen' else ' Meldung des Planers: ' + js(L.a(L.n('aus.verteiler'), 'status'))[:80])]
    return texte


def _eingang_mit_evcc(L, g, evcc_tot):
    """EVCC_EINMAL_V1: fiel diese Gruppe zusammen mit evcc aus? Was schon gemeldet ist, bleibt gemeldet"""
    if any(isinstance(t, str) and t.startswith('Keine Werte seit ' + _eingang_uhr(g['seit'])) for t in L.vorher_liste('befunde')):
        return False
    ab = [evcc_tot] + [x[1] for x in evcc_kanal_stand(L).values() if x[0] == 'stumm']
    return any(t and EINGANG_EVCC_S[0] <= g['seit'] - t <= EINGANG_EVCC_S[1] for t in ab)


@regel('eingang_tot', r'^Keine Werte seit ', r'^(Die PV-Leistung|Der Ladestand des Hausakkus) steht', r'^Keine PV-Prognose', r'^Keine Strompreise', r'^evcc antwortet nicht')
def r_eingang_tot(L):   # EINGANG_TOT_V1
    """Haus ohne Rechner: ein Wert, aus dem der Plan rechnet, ist laenger als ausfall_max_min tot oder steht nachweislich. Eine Ursache, ein Text."""
    if not _eingang_an(L):
        return []
    st = eingang_stand(L)
    T, out = st['tot'], []
    try:
        kp = _kein_plan(L)
        kein, ohne_plan = _eingang_plan_namen(L) if kp else [], bool(kp) or L.z(L.n('aus.verteiler')) is None
    except NichtDa:
        kein, ohne_plan = [], False
    netz = lambda n: any(isinstance(t, str) and t.startswith(('Keine Werte seit ', 'Keine PV-Prognose')) and n in t.replace('PV-Prognose', EINGANG_PROGNOSE) for t in L.vorher_liste('befunde'))   # noqa: E731 -- schon gemeldet?
    vor = {n: any(isinstance(t, str) and t.startswith(a) for t in L.vorher_liste('befunde')) for n, a in ((EINGANG_WALLBOX, 'evcc antwortet nicht'), (EINGANG_PROGNOSE, 'Keine PV-Prognose'))}
    ja = {EINGANG_WALLBOX: st['evcc_tot'] and (L.jetzt - st['evcc_tot']) / 60 > S['ausfall_max_min'], EINGANG_PROGNOSE: st['prognose'] and (L.jetzt - st['prognose']) / 60 > EINGANG_PROGNOSE_MIN}
    da = {n for g in st['gruppen'] for n in g['namen']}
    ja = {n for n, x in ja.items() if x and (vor[n] or n not in da)}   # dieselbe Ursache, eine Meldung: es bleibt der Text, der zuerst da war
    stumm = any(t.startswith('evcc antwortet nicht') for t, _n in evcc_kanal_texte(L))   # EVCC_KANAL_V1: das sagt schon geraet_zeuge
    ja = ja | {EINGANG_WALLBOX} if stumm else ja
    for g in st['gruppen']:
        N = g['namen']
        if EINGANG_WALLBOX in ja and _eingang_mit_evcc(L, g, st['evcc_tot']):   # EVCC_EINMAL_V1: das sagt schon 'evcc antwortet nicht'; bleibt der Wert weg, wenn evcc wieder da ist, kommt er dann
            continue
        if any(x in kein for x in N) or set(N) <= ja:   # das sagt schon 'Kein Plan'
            continue
        if set(N) <= {EINGANG_PREIS, EINGANG_PROGNOSE} and ohne_plan and not any(netz(n) for n in N):   # AUSFALL_KLAR_V1: ohne Plan rechnet nichts mit Ersatzwerten (Internet weg: eine Ursache); fehlen sie danach weiter, kommt es dann
            continue
        t = 'Keine Werte seit ' + _eingang_uhr(g['seit']) + ': ' + ', '.join(_eingang_worte(N)) + ' -- ' + (EINGANG_FOLGE[N[0]] if len(_eingang_worte(N)) == 1 else 'der Plan rechnet ohne sie')
        if N == [EINGANG_PV] or EINGANG_PV in N and _eingang_schlaeft(L, T):
            t += '; liegt Schnee auf den Modulen, ist das normal'
        out.append(_eingang_satz(L, t, [e for x in N for e in T[x]['e']]))
    # steht: nur, wo eine zweite Groesse es beweist
    if 'pv.w' in st['gleich']:
        z, seit = L.n('pv.w'), st['gleich']['pv.w'][1]
        w, m = _eingang_w(L.z(z)), (L.jetzt - seit) / 60
        hell, _auf, ab = _eingang_sonne(L)
        nacht = hell is None and (L.jetzt - ab) / 60 > S['ausfall_max_min']
        neu = max([ts((L.Z.get(q) or {}).get('last_reported'), 0) for q in quellen_von(L, z)] or [0])   # am Tag steht ein Wechselrichter an seiner Grenze auch gesund auf einer Zahl, sendet sie aber
        if 'pv.w' in L._c['halten'] or w is not None and w > EINGANG_PV_AB_W and (nacht and m > S['ausfall_max_min'] or m > EINGANG_PV_STEHT_MIN and (L.jetzt - neu) / 60 > EINGANG_PV_STEHT_MIN):
            out.append(_eingang_satz(L, 'Die PV-Leistung steht seit ' + _eingang_uhr(seit) + ' auf demselben Wert -- die Steuerung rechnet mit einem alten Wert', quellen_von(L, z)))
    schon = STEHT and any(EINGANG_AKKU in g['namen'] for g in steht_stand(L)['gruppen'])   # das sagt schon r_eingang_steht: es bleibt der Text, der zuerst da war
    soc_ = fl(L.s(L.n_opt('akku.soc')), None)
    if soc_ is not None and not 0 <= soc_ <= 100:
        pass   # das sagt r_akku_blind
    elif 'akku.soc' in L._c['halten'] or not schon and 'akku.soc' in st['gleich'] and (st['fluss'] and (L.jetzt - st['fluss']) / 60 >= EINGANG_FLUSS_MIN and (L.jetzt - st['gleich']['akku.soc'][1]) / 60 > EINGANG_SOC_MIN
                                                                         or _soc_beweis(L, st['gleich']['akku.soc'][1])):
        out.append(_eingang_satz(L, 'Der Ladestand des Hausakkus steht seit ' + _eingang_uhr(st['gleich']['akku.soc'][1]) + ', obwohl der Akku arbeitet -- der Plan rechnet mit einem alten Stand',
                                 quellen_von(L, L.n('akku.soc'))))
    if EINGANG_PROGNOSE in ja and (not ohne_plan or netz(EINGANG_PROGNOSE)):   # AUSFALL_KLAR_V1
        pe = L.a(L.n('aus.zeitreihe_plan_48h'), 'pv_ersatz')
        keine = isinstance(pe, dict) and pe.get('art') == 'keine'
        out.append('Keine PV-Prognose seit ' + _eingang_uhr(st['prognose']) + ' -- der Plan ' + ('rechnet ohne Sonne' if keine else 'rechnet mit einem Ersatzwert') + ', bitte die Quelle der Prognose pruefen')
    if st['preis'] and (L.jetzt - st['preis']) / 60 > S['ausfall_max_min'] and EINGANG_PREIS not in da and (not ohne_plan or any(isinstance(t, str) and t.startswith('Keine Strompreise') for t in L.vorher_liste('befunde'))):
        out.append('Keine Strompreise seit ' + _eingang_uhr(st['preis']) + ' -- der Plan rechnet mit einem festen Ersatzpreis, bitte die Quelle der Preise pruefen')   # PREIS_FEHLT_V1
    if EINGANG_WALLBOX in ja and not stumm:
        out.append('evcc antwortet nicht seit ' + _eingang_uhr(st['evcc_tot']) + ' -- das Auto fehlt im Plan, bitte evcc pruefen')
    return out


# AKKU_BLIND_MELDEN_V1 (23.12.2026, Paket 46): seit AKKU_BLIND_V1 (Verteiler V164) gibt es ohne Ladestand einen Plan; damit fiel mit 'Kein Plan' die einzige Meldung ueber den toten
# Ladestand weg, wo r_eingang_tot nicht gilt (Haus mit Rechner, zweiter Akku, unmoeglicher Ladestand). Zeuge ist der Plan selbst: sein Attribut akku_blind.
AKKU_BLIND_MELDEN = True          # Rueckweg: sed -i 's/^AKKU_BLIND_MELDEN = True/AKKU_BLIND_MELDEN = False/' motor/waechter.py
AKKU_BLIND_MERKER, AKKU_BLIND_MIN = 'akku_blind', 45   # Feld im Stand; so lange (drei Plaene) darf er fehlen, ein Neustart von Home Assistant ist kuerzer
AKKU_BLIND_TAGE, AKKU_BLIND_NACHT_S = 14, 14400   # so lange gilt eine gesehene Schlafnacht; so lange am Stueck weg ist eine


def akku_blind_stand(L):
    """der Merker dieses Takts (einmal gerechnet) oder None: seit wann der Plan ohne den Ladestand rechnet; schlaf = der Wechselrichter ging mit der Sonne schlafen, das gilt bis zum
    Morgen, auch wenn er nachts kurz antwortet; blind = jetzt. Ohne frischen, fehlerfreien Plan bleibt, was war (dann spricht 'Kein Plan')"""
    if AKKU_BLIND_MERKER in L._c:
        return L._c[AKKU_BLIND_MERKER]
    alt = L.vorher.get(AKKU_BLIND_MERKER)
    gew = _eingang_zahl(alt.get('gewohnt')) if isinstance(alt, dict) else None   # wann er zuletzt ueber Nacht schlief, ohne dass die PV mit verstummte: einmal gemeldet, dann bekannt
    gew = gew if gew and 0 <= L.jetzt - gew <= 86400 * AKKU_BLIND_TAGE else None
    alt = dict(alt) if isinstance(alt, dict) and _eingang_zahl(alt.get('seit')) and alt['seit'] <= L.jetzt else None
    v = L.z(L.n_opt('aus.verteiler'))
    if v is not None and v.state not in TOT and L.min_seit(v.last_updated) <= S['lxc_max_min'] and js(v.attributes.get('status')).startswith('OK'):
        hell, _auf, ab = _eingang_sonne(L)
        nacht = hell is None or hell <= EINGANG_HELL_MIN
        if v.attributes.get('akku_blind'):
            if alt is None:
                d = (L.jetzt - ab + 43200) % 86400 - 43200
                pv = L.n_opt('pv.w')
                P = [L.z(q) for q in quellen_von(L, pv)] if pv else []
                mit = _eingang_an(L) and not SCHLAF_MIT_PV or bool(P) and all(z is None or z.state in TOT or gew and abs(_eingang_w(z) or 0) <= EINGANG_PV_KLEIN_W for z in P)   # nur, wenn die PV mit ihm verstummt ist oder er das schon einmal tat
                abends = EINGANG_DAEMMERUNG_S[0] <= d <= EINGANG_DAEMMERUNG_S[1]
                nachts = _eingang_nachts(L, L.jetzt)   # SCHLAF_SPAET_V1
                alt = {'seit': L.jetzt, 'schlaf': bool(mit and (abends or gew and nachts)), 'abends': abends or nachts}
            alt['blind'] = True
            alt['mehrere'] = 'des Hausakkus' not in js(v.attributes['akku_blind'])
            alt['schlaf'] = bool(alt.get('schlaf') and nacht)   # am hellen Tag noch weg: kein Schlaf, auch in der naechsten Nacht nicht
        elif alt is not None:
            if alt.get('abends') and nacht and L.jetzt - alt['seit'] >= AKKU_BLIND_NACHT_S and alt.get('blind'):
                gew = L.jetzt
            alt = dict(alt, blind=False) if alt.get('schlaf') and nacht else None
    if alt is not None:
        z = L.z(L.n_opt('akku.soc'))
        w = fl(z.state, None) if z is not None and z.state not in TOT else None
        if L.n_opt('akku.soc') and (w is None or not 0 <= w <= 100):
            alt['platz'] = L.jetzt   # zuletzt ohne brauchbaren Ladestand am Platz
    if gew:
        alt = dict(alt or {}, gewohnt=gew)
    L._c[AKKU_BLIND_MERKER] = alt
    return alt


@regel('akku_blind', r'^(Der|Ein) Hausakku meldet keinen Ladestand')
def r_akku_blind(L):   # AKKU_BLIND_MELDEN_V1
    st = akku_blind_stand(L) if AKKU_BLIND_MELDEN else None
    if not st or not st.get('blind') or (L.jetzt - st['seit']) / 60 < AKKU_BLIND_MIN:
        return []
    hell = _eingang_sonne(L)[0]
    if st.get('schlaf') and (hell is None or hell <= EINGANG_HELL_MIN):
        return []
    vor = any(isinstance(t, str) and re.match('(Der|Ein) Hausakku meldet keinen Ladestand', t) for t in L.vorher_liste('befunde'))
    if _eingang_an(L) and EINGANG_AKKU in eingang_stand(L)['tot'] and (not vor or any(EINGANG_AKKU in g['namen'] for g in eingang_stand(L)['gruppen'])) or _kein_plan(L) and not vor:   # das sagt schon 'Keine Werte' (samt Schlaf und Frist) oder 'Kein Plan'
        return []
    k = L.n_opt('akku.soc')
    z = L.z(k) if k else None
    w = fl(z.state, None) if z is not None and z.state not in TOT else None
    v = L.z(L.n_opt('aus.verteiler'))
    if w is not None and 0 <= w <= 100 and _eingang_zahl(st.get('platz')) and (v is None or ts(v.last_updated, 0) <= st['platz'] + 600):
        return []   # er ist wieder da, der Plan ist noch von vorher
    mehrere = st.get('mehrere')
    t = ('Ein' if mehrere else 'Der') + ' Hausakku meldet keinen Ladestand seit ' + _eingang_uhr(st['seit']) + ' -- der Plan rechnet ohne ihn, er regelt sich solange selbst'
    return [_eingang_satz(L, t, quellen_von(L, k) if k and (w is None or not 0 <= w <= 100) else [])]


# STEHT_V1 (23.12.2026, Gesamtpruefung L2): ein Messwert, der seit Stunden steht, ohne dass Home Assistant ihn als tot fuehrt. "Alt" heisst nicht "tot": viele Integrationen melden nur
# Aenderungen, ein leerer Akku oder ein kalter Speicher steht gesund tagelang. Gemeldet wird darum nur, was sich beweisen laesst: (a) wer sonst laufend auch dieselbe Zahl meldet
# (STEHT_GLEICH_JE_TAG), ist still, wenn er das Dreifache seiner laengsten Pause schweigt; (b) der Ladestand, wenn ein Fuenftel der Kapazitaet geflossen ist; (c) ein warmer Speicher, der in
# zwei Tagen kein Zehntel verliert; (d) die Aussentemperatur nach anderthalb Tagen. Sendet er die Zahl dabei noch, gilt bei (c) und (d) das Doppelte (Nebel, ganze Grade). Ein Raumthermometer,
# das nur Aenderungen meldet, bleibt still: seine Zahl steht im Sommer gesund lange. Nach jedem Start von Home Assistant zaehlt (a) neu: ein Update kann die Art zu melden aendern.
STEHT = True                      # Rueckweg: sed -i 's/^STEHT = True/STEHT = False/' motor/waechter.py
STEHT_MERKER = 'steht'            # Feld im Stand
STEHT_TEILE = ((EINGANG_AKKU, 'Ladestand des Hausakkus', ('akku.soc',), None),
               ('Pufferspeicher', 'Pufferspeicher', ('puffer.oben_c', 'puffer.mitte_c', 'puffer.unten_c'), 2880),
               ('Warmwasserspeicher', 'Warmwasserspeicher', ('ww.oben_c', 'ww.unten_c'), 2880),
               ('Aussentemperatur', 'Aussentemperatur', ('aussen.kessel_c',), 2160),
               ('Raumthermometer', 'Raumthermometer', ('haus.eg_c',), None))   # (Name wie EINGANG_TEILE, Wort im Text, Rollen, nach so vielen Minuten auf derselben Zahl nie gesund)
STEHT_WARM_C = 35.0               # erst darueber muss ein Speicher in zwei Tagen kaelter werden
STEHT_GLEICH_JE_TAG = 10          # so oft am Tag dieselbe Zahl noch einmal: er meldet laufend
STEHT_LERN_S, STEHT_TAGE = 172800, 7
STEHT_MIN = ((100, 360), (0, 720))   # (Wiederholungen je Tag, mindestens so viele Minuten still): wer alle paar Minuten sendet, faellt frueher auf
STEHT_ZUSAMMEN_S = 10800          # so nah beieinander stehen geblieben: eine Ursache, eine Meldung
STEHT_FLUSS_W, STEHT_FLUSS_JE_H, STEHT_FLUSS_ANTEIL, STEHT_FLUSS_MIN = 150.0, 0.03, 0.2, 120   # Ruhestrom und ein schiefer Nullpunkt (bis 3 % der Kapazitaet je Stunde) zaehlen nicht
STEHT_SOC_LEER, STEHT_SOC_VOLL = 12.0, 95.0   # darunter zaehlt nur Laden, darueber nur Entladen: an den Enden steht die Zahl gesund (dazu der kleinste und groesste Stand der Woche)
STEHT_SOC_SPANNE = 5.0            # so weit muss der Ladestand in der Woche gewandert sein, damit sein kleinster und groesster Stand als Reserve und Ladegrenze gelten


def _steht_zahl(z, q):
    """(Zahl der Entity, steht sie in einer Zusatzangabe?) -- ein Thermostat oder Boiler traegt seine Temperatur nicht im Zustand, Home Assistant stempelt dort nur last_updated"""
    if q.split('.', 1)[0] in ('climate', 'water_heater'):
        return js(z.attributes.get('current_temperature')), True
    return z.state, False


def _steht_grad(L, q):
    """Temperatur in C oder None"""
    z = L.z(q)
    w = fl(_steht_zahl(z, q)[0], None) if z is not None and z.state not in TOT else None
    return (w - 32) / 1.8 if w is not None and 'F' in js(z.attributes.get('unit_of_measurement') or z.attributes.get('temperature_unit')) else w


def _steht_quelle(L, q, alt, um, start, frist):
    """eine Entity -> (Merker, seit wann sie steht oder None)"""
    z, a = L.z(q), alt if isinstance(alt, dict) else {}
    tag, neustart = int(L.jetzt // 86400), bool(start and um and start > um)
    frisch = lambda k: {t: x for t, x in (a.get(k) if isinstance(a.get(k), dict) else {}).items() if str(t).isdigit() and 0 <= tag - int(t) <= STEHT_TAGE and _eingang_zahl(x)}
    P, G = frisch('pausen'), {} if neustart else frisch('gleich')
    ab, v = min(_eingang_zahl(a.get('ab')) or L.jetzt, L.jetzt), _eingang_zahl(a.get('neu'))
    gab = L.jetzt if neustart else min(_eingang_zahl(a.get('gab')) or L.jetzt, L.jetzt)
    h = a.get('halt') if isinstance(a.get('halt'), list) and len(a['halt']) == 3 and _eingang_zahl(a['halt'][1]) and a['halt'][1] <= L.jetzt else None
    if z is None or z.state in TOT:   # der Stillstand gilt weiter, bis EINGANG_TOT_V1 den Ausfall nennt oder wieder eine Zahl kommt
        return {'ab': ab, 'gab': gab, 'neu': None, 'pausen': P, 'gleich': G, 'zahl': a.get('zahl'), 'halt': h}, h[1] if h else None
    zahl, zusatz = _steht_zahl(z, q)
    wert = ts(z.last_changed, 0) or L.jetzt
    if zusatz:
        m = a.get('zahl')
        wert = m[1] if isinstance(m, list) and len(m) == 2 and m[0] == zahl and _eingang_zahl(m[1]) and m[1] <= L.jetzt else L.jetzt
    neu = max(wert, ts(z.last_updated, 0), ts((L.Z.get(q) or {}).get('last_reported'), 0))
    dazu = v and neu > v + 1 and um and L.jetzt - um <= NETZ_TAKT_LUECKE_S and not neustart   # war die App oder Home Assistant weg, sagt die Zeit nichts ueber ihn
    if dazu:
        P[str(tag)] = max(P.get(str(tag), 0), neu - v)
        if neu - wert > 1 and not zusatz and not z.attributes.get('entity_id'):   # eine Gruppe schreibt mit jedem Mitglied, auch wenn ihre Zahl bleibt
            G[str(tag)] = G.get(str(tag), 0) + 1
    lang, tage = max(list(P.values()) or [0]), min(max((L.jetzt - gab) / 86400, 1), STEHT_TAGE)
    je = sum(G.values()) / tage
    seit, art = None, 0
    if L.jetzt - ab >= STEHT_LERN_S and je >= STEHT_GLEICH_JE_TAG and L.jetzt - neu > max(60 * next(m for g, m in STEHT_MIN if je >= g), 3 * lang):
        seit = neu
    elif frist and L.jetzt - wert > frist * 60 * (2 if neu - wert > 3600 else 1):
        seit, art = wert, 'wert'
    if h:   # gemeldet: Entwarnung erst mit einer anderen Zahl oder wenn er wieder laufend meldet (ein Neustart von Home Assistant stempelt nur neu)
        n = h[2] + (1 if dazu else 0) if isinstance(h[2], int) else 'wert'
        h = [h[0], h[1], n]
        h = h if zahl == h[0] and (n == 'wert' or n < 3) else None
        seit = h[1] if h else seit
    if seit and not h:
        h = [zahl, seit, art]
    return {'ab': ab, 'gab': gab, 'neu': neu, 'pausen': P, 'gleich': G, 'zahl': [zahl, wert], 'halt': h}, seit


def _steht_genannt(L, name):
    """nennt schon 'Keine Werte' oder 'Kein Plan' diesen Ausfall?"""
    st = eingang_stand(L)
    if any(name in g['namen'] for g in st['gruppen']):
        return True
    try:
        return name in st['tot'] and (L.jetzt - st['tot'][name]['seit']) / 60 > S['ausfall_max_min'] and bool(_kein_plan(L)) and name in _eingang_plan_namen(L)
    except NichtDa:
        return False


def steht_stand(L):
    """STEHT_V1: der Merker dieses Takts (einmal gerechnet): je Entity ihr Takt, akku [Ladestand, kWh seither], gruppen [{seit, namen}]"""
    if STEHT_MERKER in L._c:
        return L._c[STEHT_MERKER]
    alt = L.vorher.get(STEHT_MERKER)
    alt = alt if isinstance(alt, dict) else {}
    um = _eingang_zahl(alt.get('um'))
    start = min([t for t in (ts(d.get('last_updated'), 0) for e, d in L.Z.items() if isinstance(d, dict) and not NORM_NAME_RE.match(e)) if t > 0] or [0])   # aelter ist kein Zustand: so spaet startete Home Assistant hoechstens; eine Quelle der App behaelt ihre Zeit
    Q, T, E = {}, {}, {}
    va = alt.get('quellen') if isinstance(alt.get('quellen'), dict) else {}
    for name, _wort, rollen, frist in STEHT_TEILE:
        for ref in rollen:
            e = L.n_opt(ref)
            for q in () if e is None else quellen_von(L, e) if L.z(e) is not None else [e] if e in va else ():   # fehlt sie beim Start von Home Assistant kurz ganz, bleibt der Merker
                w = _steht_grad(L, q)
                f = None if name in ('Pufferspeicher', 'Warmwasserspeicher') and not (w is not None and w >= STEHT_WARM_C) else frist
                if q not in Q:
                    Q[q], t = _steht_quelle(L, q, va.get(q), um, start, f)
                    if (L.z(q) is None or L.z(q).state in TOT) and Q[q].get('zahl') and _steht_genannt(L, name):
                        Q[q]['zahl'] = None
                    if t and (L.z(q) is None or L.z(q).state in TOT) and _steht_genannt(L, name):   # jetzt gilt 'Keine Werte': kommt danach dieselbe Zahl, ist das keine neue Meldung
                        Q[q]['halt'] = t = None
                    if t:
                        T[name] = min(T.get(name, t), t)
                        E.setdefault(name, []).append(q)
    G = []
    for g in alt.get('gruppen') if isinstance(alt.get('gruppen'), list) else []:
        if isinstance(g, dict) and _eingang_zahl(g.get('seit')) and isinstance(g.get('namen'), list):
            n = [x for x in g['namen'] if isinstance(x, str) and x in T]
            if n:
                G.append({'seit': g['seit'], 'namen': n})
    for x in sorted((x for x in T if not any(x in g['namen'] for g in G)), key=lambda x: T[x]):
        g = next((g for g in G if abs(T[x] - g['seit']) <= STEHT_ZUSAMMEN_S), None)
        if g is not None:
            g['namen'].append(x)
        else:
            G.append({'seit': T[x], 'namen': [x]})
    z, ak = L.z(L.n_opt('akku.soc')), alt.get('akku')
    kwh, dt_ = 0.0, min(L.jetzt - um, NETZ_TAKT_LUECKE_S) if um and L.jetzt > um else 0
    tag, grenzen = int(L.jetzt // 86400), {}   # der kleinste und groesste Ladestand je Tag: dort, an seiner Reserve oder Ladegrenze, steht ein Akku gesund
    for t, g in (alt.get('grenzen') if isinstance(alt.get('grenzen'), dict) else {}).items():
        if str(t).isdigit() and 0 <= tag - int(t) <= STEHT_TAGE and isinstance(g, list) and len(g) == 2 and all(isinstance(x, (int, float)) for x in g):
            grenzen[t] = g
    jetzt_ = fl(z.state, None) if z is not None and z.state not in TOT else None
    if jetzt_ is not None and 0 <= jetzt_ <= 100:
        g = grenzen.get(str(tag), [jetzt_, jetzt_])
        grenzen[str(tag)] = [min(g[0], jetzt_), max(g[1], jetzt_)]
    unten, oben = min([g[0] for g in grenzen.values()] or [0]), max([g[1] for g in grenzen.values()] or [0])
    kennt = oben - unten >= STEHT_SOC_SPANNE   # stand er noch nie anders, sind das keine Grenzen: so sieht ein Fuehler aus, der von Anfang an haengt
    leer, voll = max(STEHT_SOC_LEER, unten + 1 if kennt else 0), min(STEHT_SOC_VOLL, oben - 1 if kennt else 100)
    if isinstance(ak, list) and len(ak) == 2 and isinstance(ak[1], (int, float)) and z is not None and (z.state == ak[0] or z.state in TOT):
        lade, ent = (_eingang_w(L.z(L.n_opt(k))) or 0.0 for k in ('akku.lade_w', 'akku.entlade_w'))
        w, soc = abs(lade) - abs(ent), fl(ak[0], 50)
        zaehlt = abs(w) > max(STEHT_FLUSS_W, STEHT_FLUSS_JE_H * 1000 * _eingang_kap(L)) and not (w < 0 and soc <= leer or w > 0 and soc >= voll)
        kwh = ak[1] + (w * dt_ / 3.6e6 if zaehlt else 0.0)
        z_ = ak[0]
    else:
        z_ = z.state if z is not None else None
    L._c[STEHT_MERKER] = {'quellen': Q, 'gruppen': G, 'grenzen': grenzen, 'akku': [z_, round(kwh, 4)], 'um': L.jetzt}
    L._c['steht_e'] = E
    return L._c[STEHT_MERKER]


def _soc_beweis(L, seit):
    """STEHT_V1: seit der letzten Aenderung des Ladestands ist mehr als ein Fuenftel der Kapazitaet geflossen"""
    return STEHT and (L.jetzt - seit) / 60 > STEHT_FLUSS_MIN and abs(steht_stand(L)['akku'][1]) > STEHT_FLUSS_ANTEIL * _eingang_kap(L)


@regel('eingang_steht', r'^Unveraendert seit ')
def r_eingang_steht(L):   # STEHT_V1
    if not (STEHT and _eingang_an(L)):
        return []
    st, wort = steht_stand(L), {n: w for n, w, _r, _f in STEHT_TEILE}
    try:
        tot = _eingang_plan_namen(L) if _kein_plan(L) else []
    except NichtDa:
        tot = []
    tot = {n for g in eingang_stand(L)['gruppen'] for n in g['namen']} | set(tot)   # erst wenn der Ausfall wirklich gemeldet ist, sonst kaeme dazwischen eine Entwarnung
    soc = any(t.startswith('Der Ladestand des Hausakkus steht') for t in r_eingang_tot(L))
    out = []
    for g in st['gruppen']:
        N = [x for x in g['namen'] if x not in tot and not (x == EINGANG_AKKU and soc)]   # das sagt schon ein anderer Text
        if N:
            t = 'Unveraendert seit ' + _eingang_uhr(g['seit']) + ': ' + ', '.join(wort[x] for x in N) + ' -- der Plan rechnet wohl mit einem alten Wert, bitte Geraet und Batterie pruefen'
            out.append(_eingang_satz(L, t, [e for x in N for e in L._c['steht_e'][x]]))
    return out


def _eingang_kap(L):
    """Kapazitaet des Hausakkus in kWh laut Standort, sonst 10"""
    try:
        return next(float(d['kennwerte']['kap_kwh']) for d in L.kat.A.dinge('stromspeicher') if d.get('platz') == 'hausakku' and float(d['kennwerte']['kap_kwh']) > 0)
    except Exception:   # noqa: BLE001 -- ohne lesbare Angabe die Vorgabe
        return 10.0


def last_wartet(steller_home, jetzt):
    """ANSCHLUSS_LAST_V1 -> basis.anschluss last_wartende; wirft nie"""
    try:
        oben = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        if oben not in sys.path:
            sys.path.insert(0, oben)
        from basis import anschluss
        return anschluss.last_wartende(os.path.join(steller_home, 'treiber'), jetzt)
    except Exception:   # noqa: BLE001 -- im Zweifel still
        return []


@regel('netz_grenze', r'^Das Haus zieht mehr Strom', r'^Kein Platz am Hausanschluss')
def r_netz_grenze(L):   # ANSCHLUSS_V1 (23.12.2026, BAU_2026-12-90): nur mit eingetragener Grenze am Hausanschluss, am rohen Eintrag; eine einzelne Spitze meldet nie (reif_min), wiederholte schon
    if 'netz_max_kw' in L.extra:
        g = L.extra['netz_max_kw']
    else:
        oben = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        if oben not in sys.path:
            sys.path.insert(0, oben)
        from basis import anschluss
        g = anschluss.last_grenze_kw(L.kat.A) if anschluss.LAST else anschluss.grenze_kw(L.kat.A)   # ANSCHLUSS_LAST_V1: auch ohne Netzladen des Hausakkus
    R, W = [], L.extra.get('last_wartet') if g else None
    if W:   # eine Heizung will laufen und bekommt seit Stunden keinen Platz
        sw, seit, will = W[0]
        n = {x.get('stellweg'): x.get('name') for x in L.extra.get('geraete') or [] if isinstance(x, dict)}
        R = ['Kein Platz am Hausanschluss seit %s: %s braucht etwa %s kW, erlaubt sind %s kW fuers ganze Haus -- bitte starke Geraete ausschalten oder die Grenze in den Einstellungen pruefen'
             % ((_eingang_uhr(seit), js(n.get(sw) or VORGABE_FEHLT_NAMEN.get(sw) or sw)[:24]) + tuple(('%.1f' % x).replace('.', ',') for x in (will / 1000.0, g)))]
    w = _eingang_w(L.z(L.n('netz.w'))) if g else None
    if w is None or not w > g * 1000 + 100:   # ein toter Zaehler steht in eingang_tot
        return R
    return R + ['Das Haus zieht mehr Strom, als du am Hausanschluss erlaubt hast: %s kW, eingestellt sind %s kW -- bitte starke Geraete nacheinander laufen lassen, sonst springt vielleicht die Hauptsicherung heraus'
            % tuple(('%.1f' % x).replace('.', ',') for x in (w / 1000, g))]


WAERME_FEHLT = True   # WAECHTER_V17: Rueckweg sed -i 's/^WAERME_FEHLT = True/WAERME_FEHLT = False/' motor/waechter.py
WAERME_FEHLT_MERKER = 'waerme_fehlt'
STEHT_SELBST = True   # STEHT_SELBST_V1 (24.12.2026): die Waermepumpe steht, obwohl die App sie nicht anhaelt, und das Haus kuehlt aus. Rueckweg sed -i 's/^STEHT_SELBST = True/STEHT_SELBST = False/' motor/waechter.py
STEHT_SELBST_MIN = 135         # laenger als die laengste Sperrzeit des Netzbetreibers (zwei Stunden)
STEHT_SELBST_KUEHL_MIN = 60    # so lange am Stueck muss das Haus kuehler sein: beim Lueften ist es das nur kurz
WAERME_FEHLT_PAUSE_MIN = 30     # die erste halbe Stunde jeder Pause zaehlt nicht: kleine Puffer takten so
WAERME_FEHLT_AN_MIN = 120       # so viel in 24 Stunden meldet. Gerechnet: sperrt ein falscher Plan bei -5 C durchgehend, meldet sie nach 2 bis 5 h, der Raum hat dann noch 20 C; 64 Haeuser mit heilem Plan: hoechstens 1 h
WAERME_FEHLT_AUS_MIN = 60       # erst darunter ist es vorbei: eine Kaeltewelle meldet einmal, nicht jeden Morgen
WAERME_FEHLT_TAKT_MIN = 10      # laenger als zwei Takte weiss niemand, was dazwischen war
WAERME_FEHLT_BEDARF_KW = 0.3    # darunter heizt das Haus gerade nicht
WAERME_FEHLT_LUFT_K = 5.0       # so weit unter dem Ladeziel darf der Puffer sein, bevor die Waermepumpe wieder startet
WAERME_FEHLT_VORLAUF_K = 2.0    # so weit darf der Puffer unter dem noetigen Vorlauf liegen, das merkt kein Haus
WAERME_FEHLT_AUSSEN_C = 8.0     # ab dieser Aussentemperatur kuehlt ein Haus nicht in Stunden aus, und die Heizung steht oft im Sommerbetrieb
WAERME_FEHLT_KANAL_MIN = 10     # so alt darf die Auskunft des Treibers sein (er laeuft jede Minute)
WAERME_FEHLT_RAUM_K = 1.0       # RAUM_FEHLT_V1 (24.12.2026): so viel kuehler als am zweitkuehlsten der Tage davor um diese Zeit; ein gesundes Haus wich in fuenf Tagen bis 0,8 K ab. An 204 gerechneten Laeufen kein falscher Alarm
WAERME_FEHLT_RAUM_C = 20.0      # ab hier ist es nicht kalt, auch wenn es sonst waermer war (Sonne, Kaminofen, Spaetsommer)
WAERME_FEHLT_RAUM_TAGE = 3, 7   # so viele Tage muss sie das Haus kennen, so viele merkt sie sich
WAERME_FEHLT_RAUM_STEHT_H = 12  # bewegt sich der Raumwert so lange nicht, haengt der Fuehler
WAERME_FEHLT_RAUM_FORT_H = 24   # so lange nach dem Urlaub heizt sich das Haus erst wieder auf
WAERME_FEHLT_HOLZ_H = 12        # nur eine Holzladung in dieser Zeit entschuldigt, dass der Puffer jetzt kalt ist
WAERME_FEHLT_KURVE = re.compile(r'Kurve (-?[0-9.]+)/(-?[0-9.]+) C, Deckel (-?[0-9.]+) .* oben [0-9.]+ \. Soll (?:([0-9.]+)|-)')   # vt_01 kurve_zeile; 'oben -' = die Fuehler schweigen


def waerme_fehlt_haus(katalog, geraet, regler=None):
    """WAERME_FEHLT_V1 -> {'deckel_c', 'holz', 'kanal'} oder None, wo die Regel nichts zu sagen hat. Sie gilt nur, wo die App die Waermepumpe stellt (geraet = das am Stellweg sg_ready
    aus geraete_lesen, eingeschaltet) und wirklich sperren kann (Griff; ohne ihn regelt sie auch gesperrt selbst; am SG-Ready-Kontakt weiss die App nicht, was offen heisst: aus oder
    normal, darum gilt sie dort nicht), wo sie laut Einstellung Strom aus dem Netz nehmen darf (Ziel
    nach_preis; nie = der Referenzstandort), den Pufferspeicher laedt und nichts anderes Puffer oder Haus von selbst warm haelt. regler() -> das Ladeziel aus Home Assistant oder
    None. Wirft nie."""
    try:
        A = katalog.A
        if not (WAERME_FEHLT and geraet['scharf'] is True and A.ziel('netz_fuer_wp') == 'nach_preis'):
            return None
        st = A.geraet(geraet['id'])['schalten']
        if st.get('art') != 'wp' or not (st.get('griffe') or {}).get('sperren'):
            return None
        er, sp = A.dinge('waermeerzeuger'), A.dinge('waermespeicher')
        wp = next((d for d in er if d.get('platz') == 'waermepumpe'), None)
        pu = next((str(d.get('id')) for d in sp if d.get('platz') == 'puffer'), None)
        if wp is None or pu not in [x.strip() for x in str((wp.get('kennwerte') or {}).get('speicher') or pu).split(',')]:
            return None
        warm = {'puffer', 'haus', pu} | {d.get('id') for d in sp if d.get('platz') == 'haus'}
        if any(x['haelt'] is True and warm & set(x['nach']) for x in A.nur_gezeigt()):   # Therme, Pellets, Heizstab mit Thermostat, Stromheizung: springt von selbst ein
            return None
        z = fl(A.regler_angabe('regler.wp_puffer_ziel_temp'), None)
        z = z if z is not None else fl(regler(), None) if regler else None
        if z is None or not 25 <= z <= 75:   # ohne Ladeziel dieselbe Vorgabe wie der Verteiler (ladeziel_vorgabe, LADEZIEL_VORLAUF_V1)
            z = max(50.0, min(60.0, (fl(A.angabe('haus', 'vorlauf_frost_c'), None) or 0.0) + 5.0, fl(A.angabe('puffer', 'max_c'), None) or 60.0))
        return {'deckel_c': z - WAERME_FEHLT_LUFT_K, 'holz': any(d.get('platz') == 'holzkessel' for d in er), 'kanal': geraet.get('kanal')}
    except Exception:   # noqa: BLE001 -- unlesbar: keine Meldung, die nur geraten ist
        return None


def _waerme_stunde(a, name, jetzt):
    """der Wert der laufenden Stunde aus einer Reihe des Waermeplans oder None"""
    z, w = a.get('zeiten'), a.get(name)
    if not (ist_liste(z) and ist_liste(w)) or len(z) != len(w):
        return None
    k = [i for i, t in enumerate(z) if 0 <= jetzt - ts(t, 0) < 3600]
    return fl(w[k[0]], None) if k else None


def _holz_nah(jetzt, ladungen):
    """liegt eine der geplanten Holzladungen ('23.12. 20:45', Ortszeit, ohne Jahr) in den naechsten Stunden? Unlesbar zaehlt als ja: dann schweigt die Regel"""
    for x in ladungen if ist_liste(ladungen) else []:
        m = re.match(r'(\d\d)\.(\d\d)\. (\d\d):(\d\d)', js(x))
        if not m:
            return True
        tag, mon, h, mi = (int(y) for y in m.groups())
        for d in (-1, 0, 1):   # der Jahreswechsel
            try:
                t = dt.datetime(dt.datetime.fromtimestamp(jetzt).year + d, mon, tag, h, mi).timestamp()
            except ValueError:   # 29.02.
                continue
            if -3600 <= t - jetzt <= WAERME_FEHLT_HOLZ_H * 3600:
                return True
    return False


def _abgesenkt(a):
    """ist gerade Urlaub (Auskunft des Verteilers)? 'aktiv' gilt schon ab dem Eintragen, bis 31 Tage voraus; solange 'absenken_ab' dabeisteht, heizt das Haus noch wie immer"""
    u = a.get('urlaub')
    return isinstance(u, dict) and u.get('aktiv') is True and u.get('absenken_ab') is None


def _raum_merken(alt, raum, jetzt, fort=False):
    """RAUM_FEHLT_V1 -> {'tage': {Tag: 24 Stundenwerte}, 'wert', 'seit', 'fort'}: der Raum je Stunde (Ortszeit) von heute und den Tagen davor, seit wann der letzte Wert so steht, und wann
    zuletzt Urlaub war (dann ist es mit Absicht kuehl, das wird nicht ueblich)"""
    alt, o = alt if isinstance(alt, dict) else {}, dt.datetime.fromtimestamp(jetzt)
    von, heute = ((o - dt.timedelta(days=x)).strftime('%Y-%m-%d') for x in (WAERME_FEHLT_RAUM_TAGE[1], 0))   # nach dem Kalender: stand der Waechter oder der Fuehler lange, gilt Altes nicht mehr
    tage = {t: w for t, w in alt['tage'].items() if von <= js(t) <= heute and ist_liste(w) and len(w) == 24} if isinstance(alt.get('tage'), dict) else {}
    if fort or raum is None:
        return dict(alt, tage=tage, fort=jetzt if fort else alt.get('fort'))
    tage.setdefault(heute, [None] * 24)[o.hour] = raum
    return {'tage': tage, 'fort': alt.get('fort'), 'wert': raum, 'seit': fl(alt.get('seit'), jetzt) if alt.get('wert') == raum else jetzt}


def _raum_ueblich(R, jetzt):
    """RAUM_FEHLT_V1 -> wie warm es um diese Zeit (am kuehlsten aus der Stunde davor bis zur Stunde danach: beim Aufheizen am Morgen zaehlt jede Minute) am zweitkuehlsten der Tage davor war, oder None: zu wenige Tage, der Fuehler haengt oder eben war Urlaub. Nicht
    die Mitte der Tage: am Wochenende faengt die Heizung oft spaeter an"""
    o, W = dt.datetime.fromtimestamp(jetzt), []
    for t, w in R['tage'].items():
        x = [y for y in (fl(z, None) for z in w[max(0, o.hour - 1):o.hour + 2]) if y is not None]
        if x and t != o.strftime('%Y-%m-%d'):
            W.append(min(x))
    if len(W) < WAERME_FEHLT_RAUM_TAGE[0] or jetzt - fl(R.get('seit'), jetzt) >= WAERME_FEHLT_RAUM_STEHT_H * 3600 or jetzt - fl(R.get('fort'), 0.0) < WAERME_FEHLT_RAUM_FORT_H * 3600:
        return None
    return sorted(W)[1]


def _waerme_fehlt_jetzt(L, H, aus_ab, ueblich=None, frei=False):
    """haelt die App die Waermepumpe gerade schon laenger an (aus_ab: seit wann der Verdichter steht), obwohl der Puffer kuehler ist, als die Heizung ihn laut Plan braucht ('puffer'),
    oder das Haus kuehler als sonst um diese Zeit (ueblich, 'raum')? Alles, was unklar oder gewollt ist, zaehlt nicht (False).
    frei (STEHT_SELBST_V1): dieselbe Frage nach dem Raum, waehrend die App sie nicht anhaelt; 'heizt', wenn es kalt genug waere, das Haus aber so warm ist wie sonst."""
    g = H.get('kanal')   # basis/wp_ha.py: sperre_steht = am Geraet steht der Sperrwert, und die App hat ihn gestellt. Steht sie frei still oder sperrt sie der Mensch, liegt es nicht an der App
    if not (isinstance(g, dict) and g.get('sperre_steht') is (not frei) and -60 <= L.jetzt - ts(g.get('stand'), 0) <= WAERME_FEHLT_KANAL_MIN * 60):
        return False
    v, w = L.z(L.n('aus.verteiler')), L.z(L.n('aus.waermeplan_48h'))
    if v is None or w is None or L.anlauf_min() <= S['anlauf_min'] or L.min_seit(v.last_updated) > S['lxc_max_min'] or not js(v.attributes.get('status')).startswith('OK'):
        return False
    a, h = v.attributes, v.attributes.get('holz_ladung')
    h = h if isinstance(h, dict) else {}
    ja = lambda x: isinstance(x, dict) and x.get('aktiv') is True   # noqa: E731
    if a.get('wp_angehalten') is not None or isinstance(a.get('wp_ruhe'), dict) or not (frei or ja(a.get('wp_netz'))) or _abgesenkt(a):   # wp_ruhe (RUHE_V1): die Ruhezeit des Hauses
        return False
    if H.get('holz') and (_holz_nah(L.jetzt, h.get('ladungen')) or (_waerme_stunde(w.attributes, 'abbrand_kwh', L.jetzt) or 0) > 0):   # das Holz soll oder wird den Puffer fuellen
        return False
    raum, grenze = fl(h.get('raum_c'), None), fl(h.get('grenze_c'), None)
    if raum is not None and grenze is not None and raum >= grenze:   # das Haus ist warm: der Plan ueberbrueckt mit Absicht
        return False
    if aus_ab is None:
        return False
    t = _waerme_stunde(w.attributes, 't_aussen', L.jetzt)
    if t is None or t >= WAERME_FEHLT_AUSSEN_C or not (_waerme_stunde(w.attributes, 'waermebedarf_kwh', L.jetzt) or 0) > WAERME_FEHLT_BEDARF_KW:
        return False
    if raum is not None and ueblich is not None and raum < WAERME_FEHLT_RAUM_C and round(ueblich - raum, 2) >= WAERME_FEHLT_RAUM_K:   # RAUM_FEHLT_V1: das Ergebnis selbst; warum der Plan daneben liegt (Ladeziel, Vorlauf, Bedarf), muss niemand wissen
        return 'raum'
    if frei:
        return 'heizt'
    if (L.jetzt - aus_ab) / 60 <= WAERME_FEHLT_PAUSE_MIN:
        return False
    k, oben = WAERME_FEHLT_KURVE.search(js(a.get('kurve'))), fl(L.s(L.n('puffer.oben_c')), None)
    if k is None or 'Kurve' in js(a.get('kurve')).split(':')[0] or oben is None:
        return False
    p10, pm10, deckel = (float(x) for x in k.groups()[:3])
    soll = float(k.group(4)) if k.group(4) else p10 + (10 - t) * (pm10 - p10) / 20   # misst der Heizungsregler sein Soll selbst, gilt das
    return 'puffer' if oben < min(min(soll, deckel) - WAERME_FEHLT_VORLAUF_K, H['deckel_c']) else False


def _steht_ab(L, H, alt, aus_ab):
    """STEHT_SELBST_V1: seit wann steht sie, ohne dass die App oder ein Mensch sie angehalten hat, oder None. alt = was der letzte Takt dazu wusste. am_geraet_aus: am Geraet ausgeschaltet;
    FEHLER, FREMD: der Treiber kann ihre Griffe gerade nicht lesen, oder eine andere Regel stellt sie, dann heisst sperre_steht = False nichts"""
    g = H.get('kanal')
    if not (STEHT_SELBST and aus_ab is not None and isinstance(g, dict) and g.get('sperre_steht') is False and g.get('am_geraet_aus') is None and g.get('geraet_aus_merk') is None):
        return None
    return None if any(x in js(g.get('status')) for x in ('FEHLER', 'FREMD')) else max(aus_ab, fl(alt, L.jetzt))


def waerme_fehlt_stand(L):
    """der Merker (einmal je Takt): {'um', 'std': {Beginn der Stunde: Minuten}, 'an', 'aus_ab': seit wann der Verdichter steht, 'raum' (_raum_merken), 'kalt': das Haus war kuehler als
    sonst, steht fest, solange gemeldet wird, 'steht_ab' (_steht_ab), 'kuehl_ab': seit wann das Haus dabei kuehler ist als sonst, 'steht': beides lange genug} ueber 24 Stunden, oder None, wo die Regel nicht gilt.
    aus_ab fuehrt er selbst: kommt der Verdichter aus einer schwankenden Leistung, setzt jede Meldung last_changed neu."""
    if WAERME_FEHLT_MERKER in L._c:
        return L._c[WAERME_FEHLT_MERKER]
    H, alt, m = L.extra.get(WAERME_FEHLT_MERKER), L.vorher.get(WAERME_FEHLT_MERKER), None
    if isinstance(H, dict):
        alt = alt if isinstance(alt, dict) else {}
        std = {k: fl(x, 0.0) for k, x in (alt.get('std') or {}).items() if 0 <= L.jetzt - fl(k, 0.0) < 90000} if isinstance(alt.get('std'), dict) else {}
        um, c = fl(alt.get('um'), 0.0), L.z(L.n('wp.verdichter'))
        nah = 0 < L.jetzt - um <= WAERME_FEHLT_TAKT_MIN * 60
        ab = min(ts(c.last_changed, L.jetzt), fl(alt.get('aus_ab'), L.jetzt) if nah else L.jetzt) if c is not None and c.state == 'off' else None
        v = L.z(L.n('aus.verteiler'))
        va = v.attributes if v is not None else {}
        h = va.get('holz_ladung')
        raum, kalt = _raum_merken(alt.get('raum'), fl(h.get('raum_c'), None) if isinstance(h, dict) else None, L.jetzt, _abgesenkt(va)), alt.get('kalt') is True
        ueblich, sab = _raum_ueblich(raum, L.jetzt), _steht_ab(L, H, alt.get('steht_ab') if nah else None, ab)
        ja = _waerme_fehlt_jetzt(L, H, ab, ueblich) if nah else False
        kuehl = _waerme_fehlt_jetzt(L, H, sab, ueblich, frei=True) if sab is not None and (L.jetzt - sab) / 60 > STEHT_SELBST_MIN else False
        kab = (fl(alt.get('kuehl_ab'), L.jetzt) if nah else L.jetzt) if kuehl == 'raum' else None
        steht = bool(kuehl) and alt.get('steht') is True or kab is not None and (L.jetzt - kab) / 60 >= STEHT_SELBST_KUEHL_MIN   # einmal gemeldet, gilt es, bis sie laeuft oder es warm wird
        if ja:
            kalt = kalt if alt.get('an') is True else ja == 'raum'
            k = js(int(L.jetzt // 3600 * 3600))
            std[k] = round(std.get(k, 0.0) + (L.jetzt - um) / 60, 2)
        su = sum(std.values())
        m = {'um': L.jetzt, 'std': std, 'aus_ab': ab, 'an': su >= WAERME_FEHLT_AN_MIN or (alt.get('an') is True and su >= WAERME_FEHLT_AUS_MIN), 'raum': raum, 'kalt': kalt, 'steht_ab': sab, 'kuehl_ab': kab, 'steht': steht}
    L._c[WAERME_FEHLT_MERKER] = m
    return m


@regel('waerme_fehlt', r'^Das Haus kann kalt werden: ')
def r_waerme_fehlt(L):   # WAERME_FEHLT_V1 (23.12.2026, BAU_2026-12-94): der zweite Riegel ueber dem Waermeplan -- er fragt nicht, warum der Plan die Waermepumpe stehen laesst, nur ob der Heizung Waerme fehlt
    m = waerme_fehlt_stand(L)
    if m is None or not (m['an'] or m.get('steht')) or (L.extra.get('sperre_lage') or {}).get('ruht') == 'alle':   # NUR_ZEIGEN_V1: dann haelt die App die Waermepumpe nicht an, die Stunden davor zaehlen noch einen Tag lang
        return []
    if m.get('steht'):
        return ['Das Haus kann kalt werden: Es ist kuehler als sonst, und die Waermepumpe steht seit Stunden, ohne dass die App sie anhaelt. Hast du die Heizung heruntergedreht, ist alles gut. Sonst sieh am Geraet nach einer Stoerung']
    if m.get('kalt'):
        return ['Das Haus kann kalt werden: Es ist kuehler als sonst, und die App hat die Waermepumpe angehalten. Selbst zurueckgedreht? Dann ist alles gut. Sonst unter Konfigurieren, Geraete die Automatik der Waermepumpe ausschalten']
    return ['Das Haus kann kalt werden: Die App hat die Waermepumpe zuletzt lange angehalten, obwohl der Puffer zu kalt war. Ist es im Haus zu kalt: unter Konfigurieren, Geraete ihre Automatik ausschalten, dann heizt sie selbst']


LADEN_FEHLT = True   # WAECHTER_V18: Rueckweg sed -i 's/^LADEN_FEHLT = True/LADEN_FEHLT = False/' motor/waechter.py
LADEN_FEHLT_MERKER = 'laden_fehlt'
LADEN_FEHLT_AN_MIN = 20         # so lange zusammen lud er nicht: ein Viertel zaehlt 10 bis 15 min, gemeldet wird also ab dem zweiten
LADEN_FEHLT_OK_MIN = 8          # erst wenn er wieder mehr als einen Takt lang laedt, ist es vorbei
LADEN_FEHLT_OK_PAUSEN_MIN = 30   # nach einem Zurueckspringen laenger: er laedt nach jedem neuen Auftrag kurz und springt dann wieder
LADEN_FEHLT_TAKT_MIN = 10       # laenger als zwei Takte weiss niemand, was dazwischen war
LADEN_FEHLT_ANTEIL = 0.2        # weniger als dieser Teil der geplanten Leistung ist kein Laden (langsamer als geplant schon)
LADEN_FEHLT_W = 50.0
LADEN_FEHLT_VERGESSEN_H = 36    # ein einzelnes Viertel, das nicht zur Meldung reichte (am naechsten Tag kommt vielleicht das zweite, auch etwas spaeter)
LADEN_FEHLT_HALTE_H = 96        # laedt der Plan nur jede zweite oder dritte Nacht, bleibt es eine Meldung; plant niemand mehr Laden, endet sie nach vier Tagen
LADEN_FEHLT_KANAL_MIN = 10      # so alt darf die Auskunft des Treibers sein (jede Minute, der eigene Rechner alle 7 bis 8)
LADEN_FEHLT_VOLL_PCT, LADEN_FEHLT_LUFT_PCT = 95.0, 3.0   # kurz vor voll oder vor dem Ladeziel laedt jeder Akku langsamer oder gar nicht
LADEN_FEHLT_FREMD_PCT = 75.0    # viele Akkus hoeren an einer eigenen Obergrenze auf (80, 90 %), die ausser beim eigenen Rechner niemand kennt; so voll ist er morgens nicht leer
LADEN_FEHLT_OBEN_PCT, LADEN_FEHLT_PUNKTE = 60.0, 2.0   # hoerte er ab 60 % nach echtem Laden auf, gilt das als seine Obergrenze; so weit steigt der Ladestand, wenn nur die Leistung haengt
LADEN_FEHLT_BEZUG = 0.8         # stehen Leistung und Ladestand seit AN_MIN still, das Haus zieht aber so viel vom Geplanten aus dem Netz: dann laedt er wohl, nur die Werte haengen
LADEN_FEHLT_KAPUTT = ('unlesbar', 'nicht lesbar', 'zu alt', 'gescheitert', 'nicht zugeordnet', 'fremde Einheit')   # greift eine Schutzregel, weil ihr ein Messwert fehlt, ist das kein Wille
LADEN_FEHLT_PAUSEN = 3          # so oft in Folge steht er gleich wieder anders: das ist kein Mensch
LADEN_FEHLT_PAUSE = re.compile(r'^PAUSE: .*\(seit ([0-9]+) s, Pause')


def laden_fehlt_haus(katalog, home, steller_home, jetzt):
    """LADEN_FEHLT_V1 -> {'weg', 'kanal', 'scharf', 'absicht', 'not_aus'} oder None, wo niemand den Hausakku stellt (Steller niemand, kein Hausakku, unlesbar). Alle drei Wege
    schreiben denselben Kanal treiber/hausakku/kanal.json: der eigene Rechner (byd_manager), Home Assistant (ha_profil) und evcc. Wirft nie."""
    if not LADEN_FEHLT:
        return None
    if katalog is None:   # ein Takt ohne lesbaren Standort: nichts beurteilen, aber auch nichts vergessen
        return {'weg': None, 'kanal': None, 'scharf': False, 'absicht': None, 'not_aus': False}
    try:
        weg = katalog.A.stellweg('hausakku').get('steller')
        if weg not in ('eigen', 'ha_profil', 'evcc'):
            return None
        oben = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        if oben not in sys.path:
            sys.path.insert(0, oben)
        from basis import geraete_tabelle as GT
        return {'weg': weg, 'kanal': GT.kanal_lesen(steller_home, 'hausakku')[0], 'scharf': scharf_eintrag(home, 'hausakku'),
                'absicht': ladeschalter_absicht(os.path.join(steller_home, 'verteiler', 'absicht.json'), jetzt), 'not_aus': os.path.lexists(os.path.join(home, 'motor', 'not_aus.json'))}
    except Exception:   # noqa: BLE001 -- unlesbar: keine Meldung, die nur geraten ist
        return None


def _laden_soll_w(sw, jetzt):
    """die Leistung in W, mit der der Hausakku laut Absicht jetzt aus dem Netz laden soll, oder None"""
    if not (isinstance(sw, dict) and js(sw.get('status')).startswith('OK') and isinstance(sw.get('zeilen'), list)):
        return None
    for z in sw['zeilen']:
        if isinstance(z, dict) and ts(z.get('ab'), 0) <= jetzt < ts(z.get('bis'), 0):
            w = fl((z.get('zusatz') or {}).get('ladeleistung_w'), None)
            return w if z.get('wort') == 'laden' and w is not None and w > 0 else None
    return None


def _laden_deckel(sw, jetzt):
    """das Ladeziel in Prozent, das gerade gilt, oder None"""
    for z in (sw.get('zeilen') if isinstance(sw, dict) and isinstance(sw.get('zeilen'), list) else []):
        if isinstance(z, dict) and ts(z.get('ab'), 0) <= jetzt and (z.get('bis') is None or jetzt < ts(z.get('bis'), 0)):
            return fl((z.get('zusatz') or {}).get('ladeziel_pct'), None)
    return None


def _laden_fehlt_eigen(L):
    """der eigene Rechner sagt im Kanal nur, was der Plan will; ob er wirklich aus dem Netz laedt, steht in der Begruendung (byd_manager.py: '[Netzladen <betrieb>: <grund>] ...')"""
    m = L.z(L.n_opt('aus.byd_manager_modus'))
    if m is None or js(m.attributes.get('betrieb') or 'scharf') != 'scharf' or ii(m.attributes.get('schreibfehler_folge') or 0, 0) > 0:   # nur zum Schein; der Wechselrichter nimmt nichts an (byd_schreibt)
        return None
    x = re.search(r'\[Netzladen ([a-z]+): (fail-safe)?', js(m.attributes.get('begruendung')))
    if x and x.group(2):   # der Plan gilt, aber der Rechner arbeitet ohne ihn
        return 'sicher'
    return {'scharf': 'folgt', 'schatten': 'frei', 'fehler': 'nein'}.get(x.group(1)) if x else None   # gesperrt: Waermepumpe, Auto oder Deckel


def _laden_fehlt_treiber(k, weg):
    """was der Kanal k des Treibers (basis/treiber.py, basis/akku_ha.py, evcc) dazu sagt, dass der Akku nicht laedt -> der Grund oder None (gewollt, oder eine andere Regel meldet es)"""
    st = js(k.get('status'))
    M = [js(x) for x in (k.get('meldungen') if ist_liste(k.get('meldungen')) else [])]
    if 'TEST:' in st or any(x.startswith('Ladeziel erreicht') for x in M):
        return None
    if st.startswith('PAUSE'):
        return 'pause'
    if 'FREMD' in st:
        return 'fremd'
    if 'zweiter Schreiber' in st:
        return 'springt'
    sch = [x for x in M + [st] if 'netzladen_gesperrt_' in x]
    if sch:
        return 'schutz' if any(y in x for x in sch for y in LADEN_FEHLT_KAPUTT) else ('nein' if any('unbekannt' in x or ' nie' in x for x in sch) else None)
    if st.startswith(('OK: steht auf laden', 'OK: laden geschrieben')):
        return 'folgt'
    if st.startswith('ABGELEHNT'):
        return 'waechter' if 'Waechter in Home Assistant' in st or 'Integration schuetzt den Akku nicht' in st or 'waechter.json' in st else 'abgelehnt'
    if st.startswith('OK') and 'OK: Normalzustand' not in st:   # er steht noch auf dem Wort von eben
        return None
    return None if weg == 'ha_profil' and st.startswith('FEHLER') else 'nein'   # FEHLER am Geraetekanal meldet geraet_zeuge


def _laden_still(L, rolle):
    """hat die Quelle dieser Rolle seit AN_MIN nichts mehr gemeldet, auch nicht denselben Wert?"""
    d = L.Z.get(L.n_opt(rolle)) or {}
    return L.jetzt - max(ts(d.get('last_reported'), 0), ts(d.get('last_updated'), 0)) >= LADEN_FEHLT_AN_MIN * 60


def _laden_fehlt_jetzt(L, H):
    """-> 'aus' (die App stellt ihn nicht), None (jetzt nicht zu beurteilen oder mit Absicht nicht), 'laedt', oder der Grund, warum er nicht laedt (LADEN_FEHLT_TEXT; 'pause' = der
    Treiber wartet, weil jemand anders ihn verstellt hat)"""
    k, weg = H.get('kanal'), H.get('weg')
    if weg is None:
        return None
    frisch = isinstance(k, dict) and -60 <= L.jetzt - ts(k.get('stand'), 0) <= LADEN_FEHLT_KANAL_MIN * 60
    b = k.get('betrieb') if isinstance(k, dict) else None
    if not (b == 'scharf' or (H.get('scharf') and (not frisch or b is None))):   # ohne betrieb: der Kanal konnte nur seine Kurzform schreiben
        return 'aus'
    A = H.get('absicht') or {}
    w = _laden_soll_w(A.get('hausakku'), L.jetzt)
    if w is None or H.get('not_aus') or L.anlauf_min() <= S['anlauf_min']:
        return None
    if any(L.s(L.n_opt(r)) == 'on' for r in ('wp.sg4', 'auto.laedt')):   # dann laedt die App ihn nie aus dem Netz (Schutzregeln des Stellwegs)
        return None
    soc, voll = fl(L.s(L.n_opt('akku.soc')), None), LADEN_FEHLT_FREMD_PCT
    if weg == 'eigen':   # nur dort gibt es ein Ladeziel am Geraet
        voll = min(LADEN_FEHLT_VOLL_PCT, fl(L.s(L.n_opt('akku.deckel_effektiv')), 100.0), fl(_laden_deckel(A.get('ladeziel'), L.jetzt), 100.0)) - LADEN_FEHLT_LUFT_PCT
    if soc is None or soc >= voll:   # ein toter Ladestand steht in eingang_tot
        return None
    lw = _eingang_w(L.z(L.n_opt('akku.lade_w')))
    if lw is None:   # diese auch
        return None
    netz = _eingang_w(L.z(L.n_opt('netz.w')))
    if lw >= max(LADEN_FEHLT_W, LADEN_FEHLT_ANTEIL * w):
        return None if netz is not None and netz < lw / 2 <= (_eingang_w(L.z(L.n_opt('pv.w'))) or 0.0) else 'laedt'   # was die Sonne laedt, sagt nichts darueber, ob er dem Auftrag folgt
    if (netz or 0.0) >= LADEN_FEHLT_BEZUG * w and all(_laden_still(L, r) for r in ('akku.lade_w', 'akku.soc')):
        return None
    if not frisch:
        return 'steht' if weg == 'evcc' else None   # die anderen beiden meldet schon eine andere Regel (geraet_zeuge, LXC-Schleife)
    return _laden_fehlt_eigen(L) if weg == 'eigen' else _laden_fehlt_treiber(k, weg)


def _laden_pausen_alt(L, alt):
    return [x for x in [fl(x, 0.0) for x in (alt if ist_liste(alt) else [])] if 0 <= L.jetzt - x <= LADEN_FEHLT_VERGESSEN_H * 3600]


def _laden_pausen(L, H, alt):
    """die Beginne der letzten Handpausen (Sekunden), waehrend er laden sollte. Der Kanal sagt nur, wie lange die laufende schon dauert"""
    P = _laden_pausen_alt(L, alt)
    m = LADEN_FEHLT_PAUSE.search(js((H.get('kanal') or {}).get('status')))
    ab = ts(H['kanal'].get('stand'), 0) - fl(m.group(1), 0.0) if m else None
    return P + [ab] if ab is not None and not any(abs(ab - x) < 120 for x in P) else P


def _laden_andere_regel(L, H, grund):
    """der Anfang der Meldung, mit der eine andere Regel diese Ursache gerade traegt, sonst None. L.bisher traegt die Regeln davor; eingang_tot steht in NACH_V68 und fehlt darin"""
    B = [js(b) for b in L.bisher]
    for a in ('Hausakku folgt der Vorgabe aus dem Plan nicht', 'BYD-Manager im Rueckfall', 'BYD-Manager schreibt nicht'):
        if any(b.startswith(a) for b in B):
            return a
    t = ' '.join(js(x) for x in [H['kanal'].get('status')] + list(H['kanal'].get('meldungen') or [])) if isinstance(H.get('kanal'), dict) else ''
    if grund == 'schutz' and 'netzladen_gesperrt_bei_wp' in t and any(b.startswith('SG4-Schalter') for b in B):
        return 'SG4-Schalter'
    if H.get('weg') == 'evcc' and grund in ('nein', 'steht'):   # EVCC_KANAL_V1
        for t, n in evcc_kanal_texte(L):
            if 'hausakku' in n:
                return merk_schluessel(t)
    if grund not in ('nein', 'schutz') or not _eingang_an(L):
        return None
    B = [js(b) for b in r_eingang_tot(L)]
    if grund == 'nein':
        return 'evcc antwortet nicht' if H.get('weg') == 'evcc' and any(b.startswith('evcc antwortet nicht') for b in B) else None
    N = [n for x, n in (('_bei_auto', EINGANG_WALLBOX), ('_bei_netzgrenze', EINGANG_NETZ), ('_ohne_ladestand', EINGANG_AKKU)) if 'netzladen_gesperrt' + x in t]
    return 'Keine Werte seit ' if any(b.startswith('Keine Werte seit ') and any(n in b for n in N) for b in B) else None


def laden_fehlt_stand(L):
    """der Merker (einmal je Takt) oder None, solange es nichts zu merken gibt: {'um', 'soll': sollte er in diesem Takt laden, 'min': so lange lud er nicht, 'ok': so lange lud er
    seitdem, 'ab': Beginn, 'zuletzt', 'grund', 'an'}"""
    if LADEN_FEHLT_MERKER in L._c:
        return L._c[LADEN_FEHLT_MERKER]
    H, alt = L.extra.get(LADEN_FEHLT_MERKER), L.vorher.get(LADEN_FEHLT_MERKER)
    m = None
    if isinstance(H, dict):
        alt = alt if isinstance(alt, dict) else {}
        x, um, pausen, still = _laden_fehlt_jetzt(L, H), fl(alt.get('um'), 0.0), [], False
        (mi, okm, ab, zul), grund, an = [_eingang_zahl(alt.get(k)) or 0.0 for k in ('min', 'ok', 'ab', 'zuletzt')], alt.get('grund') if isinstance(alt.get('grund'), str) else None, alt.get('an') is True
        dauer = (L.jetzt - um) / 60 if alt.get('soll') is True and 0 < L.jetzt - um <= LADEN_FEHLT_TAKT_MIN * 60 else 0.0   # erst der zweite Takt am Stueck zaehlt: der Akku darf anlaufen
        soc, tief, oben = fl(L.s(L.n_opt('akku.soc')), None), _eingang_zahl(alt.get('tief')), alt.get('oben') if ist_liste(alt.get('oben')) and len(alt['oben']) == 2 else [0.0, 0.0]
        if zul > L.jetzt or (L.jetzt - zul) / 3600 > (LADEN_FEHLT_HALTE_H if an else LADEN_FEHLT_VERGESSEN_H):
            mi, okm, ab, zul, grund, an = 0.0, 0.0, 0.0, 0.0, None, False
        if x == 'pause':   # einmal ist es der Mensch, immer wieder ein Akku, der von selbst zurueckspringt, oder eine zweite Steuerung
            pausen, okm = _laden_pausen(L, H, alt.get('pausen')), 0.0
            x = 'springt' if len(pausen) >= LADEN_FEHLT_PAUSEN else 'pause'
        elif x != 'aus':
            pausen = _laden_pausen_alt(L, alt.get('pausen'))
            x = 'springt' if x == 'folgt' and len(pausen) >= LADEN_FEHLT_PAUSEN else x
        if x in LADEN_FEHLT_TEXT or x == 'laedt':
            tief = min(soc, tief if dauer and tief is not None else soc)
            if x == 'laedt':
                oben = [soc, L.jetzt] if soc >= LADEN_FEHLT_OBEN_PCT else [0.0, 0.0]
            elif soc >= tief + LADEN_FEHLT_PUNKTE and _laden_still(L, 'akku.lade_w'):   # der Ladestand steigt: nur die Leistung haengt
                x = None
            elif x == 'folgt' and not pausen and fl(oben[0], 0.0) > 0 and soc >= fl(oben[0], 0.0) - LADEN_FEHLT_LUFT_PCT and 0 <= L.jetzt - fl(oben[1], 0.0) <= LADEN_FEHLT_HALTE_H * 3600:
                x = None   # bis hierher lud er zuletzt: seine eigene Obergrenze
        else:
            tief = None
        andere = _laden_andere_regel(L, H, x) if x not in ('laedt', 'aus') else None
        if andere:   # dieser Takt zaehlt nicht
            R = [js(k) for k in L.vorher_liste('befund_reif')]
            x, still = None, LADEN_FEHLT_KEY not in R   # was schon gemeldet ist, bleibt stehen
            if still and any(k.startswith(andere[:40]) for k in R):   # die andere Meldung ging hinaus: diese kaeme sonst nach der Reparatur hinterher
                mi, okm, ab, zul, grund, an, pausen = 0.0, 0.0, 0.0, 0.0, None, False, []
        if x == 'laedt':
            okm += dauer
            if okm >= (LADEN_FEHLT_OK_PAUSEN_MIN if pausen else LADEN_FEHLT_OK_MIN) or not (an or pausen):
                mi, ab, zul, grund, an, pausen = 0.0, 0.0, 0.0, None, False, []
        elif x in LADEN_FEHLT_TEXT:
            okm = 0.0
            if dauer:
                mi, ab, zul, grund = round(mi + dauer, 2), ab or um, L.jetzt, grund if an else x
                an = an or mi >= LADEN_FEHLT_AN_MIN
        oben = oben if x != 'aus' and fl(oben[0], 0.0) > 0 and 0 <= L.jetzt - fl(oben[1], 0.0) <= LADEN_FEHLT_HALTE_H * 3600 else None
        if x != 'aus' and (mi or pausen or oben or x is not None):
            m = {'um': L.jetzt, 'soll': x not in (None, 'pause'), 'min': mi, 'ok': round(okm, 2), 'ab': ab, 'zuletzt': zul, 'grund': grund, 'an': an}
            if pausen:
                m['pausen'] = pausen
            if still:
                m['still'] = True
            if tief is not None:
                m['tief'] = tief
            if oben:
                m['oben'] = oben
    L._c[LADEN_FEHLT_MERKER] = m
    return m


LADEN_FEHLT_KEY = 'Der Hausakku hat nicht aus dem Netz gela'   # merk_schluessel seines Textes
LADEN_FEHLT_TEXT = {'folgt': 'Der Auftrag der App steht, er folgt ihm nicht. Bitte seinen Schalt-Test in der Integration neu starten',
                    'springt': 'Etwas anderes stellt ihn immer wieder um. Bitte nachsehen, ob noch eine Automatik an ihm arbeitet',
                    'fremd': 'Eine Regel in Home Assistant stellt ihn auch, darum wartet die App. Bitte diese Regel ausschalten',
                    'frei': 'Laden aus dem Netz ist am Rechner nicht freigegeben, der Plan rechnet aber damit',
                    'schutz': 'Der App fehlt ein Messwert (Auto, Waermepumpe, Netz oder Ladestand), darum wartet sie zur Sicherheit',
                    'waechter': 'Dazu muss die Integration der App in Home Assistant arbeiten. Bitte dort nachsehen',
                    'steht': 'Der Teil der App, der ihn mit evcc stellt, arbeitet nicht. Bitte die App neu starten',
                    'abgelehnt': 'Der Auftrag passt nicht zu seinen Einstellungen. Bitte den Hausakku unter Konfigurieren ansehen',
                    'sicher': 'Der Rechner, der ihn stellt, arbeitet ohne den Plan. Bitte dessen Protokoll ansehen',
                    'nein': 'Die App konnte ihn nicht stellen. Bitte nachsehen, ob er in Home Assistant und evcc erreichbar ist'}


@regel('laden_fehlt', r'^Der Hausakku hat nicht aus dem Netz geladen')
def r_laden_fehlt(L):   # LADEN_FEHLT_V1 (23.12.2026): der Plan rechnet mit billigem Strom im Akku, der nie ankommt -- bis V17 fiel das niemandem auf
    m = laden_fehlt_stand(L)
    if m is None or not m['an'] or m.get('still'):
        return []
    return ['Der Hausakku hat nicht aus dem Netz geladen, obwohl der Plan es wollte (ab ' + _eingang_uhr(m['ab']) + '). ' + LADEN_FEHLT_TEXT.get(m['grund'], LADEN_FEHLT_TEXT['nein'])]


SPEICHER_NACHLADEN = True   # WAECHTER_V9: Rueckweg sed -i 's/^SPEICHER_NACHLADEN = True/SPEICHER_NACHLADEN = False/' motor/waechter.py
NACHLADEN_BEFUND = 'Nachladen wirkt nicht'   # WAECHTER_V9: das Wort des Verteilers (vt_03 _SS_TEXT_WIRKT, Anfang)


LEGIO_MELDEN = True   # LEGIO_MELDEN_V1 (Paket 58): Rueckweg sed -i 's/^LEGIO_MELDEN = True/LEGIO_MELDEN = False/' motor/waechter.py


@regel('legionellen', r'^Lauf gegen Legionellen ')
def r_legionellen(L):   # LEGIO_MELDEN_V1: der Plan (Attribut legionellen_offen) nennt Laeufe, die einen Tag ueber der Frist noch nicht gemessen sind oder trotz Heizens nicht heiss genug werden
    v = L.z(L.n('aus.verteiler')) if LEGIO_MELDEN else None
    x = v.attributes.get('legionellen_offen') if v is not None else None
    out = []
    for e in x if ist_liste(x) else []:
        if not isinstance(e, dict):
            continue
        n, t = js(e.get('name'))[:40], ts(e.get('seit'), 0)
        if e.get('grund') == 'kalt':
            out.append('Lauf gegen Legionellen ohne Erfolg (' + n + '): das Wasser wird trotz langen Heizens nicht heiss genug. Steht der Regler am Geraet hoch genug, und misst der Fuehler richtig?')
        elif t:
            out.append('Lauf gegen Legionellen ueberfaellig (' + n + ') seit ' + tsc(t, '%d.%m.') + ': bisher ist nicht gemessen, dass das Wasser heiss genug war. Pruefe Schalter und Fuehler.')
    return out


@regel('speicher_nachladen', r'^Speicher-Nachladen wirkt nicht')
def r_speicher_nachladen(L):   # WAECHTER_V9 (Verteiler V141 NACHLADEN_V1): nur der Befund des Verteilers, je Kanal ein Text
    if not SPEICHER_NACHLADEN:
        return []
    v = L.z(L.n('aus.verteiler'))
    if v is None:
        return []
    out = []
    for feld, wer in (('delta2_status', 'Zusatzakku'), ('lieferplan_schutz', 'Speicher ohne Platz')):
        t = js(v.attributes.get(feld))
        if NACHLADEN_BEFUND in t:
            out.append('Speicher-Nachladen wirkt nicht (' + wer + '): der Ladeschalter ist an, aber weder Strom am AC-Eingang noch steigender Ladestand -- Kabel und Stecker pruefen')
    return out


LADESCHALTER_KANAL = True   # WAECHTER_V10 LADESCHALTER_KANAL_V1: Rueckweg sed -i 's/^LADESCHALTER_KANAL = True/LADESCHALTER_KANAL = False/' motor/waechter.py
LADESCHALTER_AUS_MIN = 10.0     # (a) so lange will der Plan laden und der Kontakt bleibt aus (BAU_2026-12-61 1a)
LADESCHALTER_ABLAUF_S = 300.0   # (b) ohne schutz.ablauf_s am Geraet (wie basis/treiber_geraet.py ABLAUF_S_VORGABE)
LADESCHALTER_FRISCH_MIN = 30.0  # die Absicht gilt wie im Rahmen (basis/treiber.py FRISCH_MIN, ZUKUNFT_MIN 5)
LADESCHALTER_FASSUNG = 'ABSICHT_V1'
LADESCHALTER_KURZ = True   # WAECHTER_V11 LADESCHALTER_KURZ_V1: Rueckweg sed -i 's/^LADESCHALTER_KURZ = True/LADESCHALTER_KURZ = False/' motor/waechter.py
LADESCHALTER_KURZ_MIN = 3.0     # kuerzeste Mindestdauer von (a): der Treiber stellt im Minutentakt (zwei Takte + Rand)
LADESCHALTER_KURZ_ANTEIL = 0.5  # Mindestdauer von (a) = dieser Anteil der zusammenhaengenden gern-Zeilen, hoechstens LADESCHALTER_AUS_MIN
LADESCHALTER_HALTE_MIN = 30.0   # so lange steht ein Befund (a) nach seinem ersten Takt, solange der Kontakt aus blieb (Reife 15 + zwei Takte + Rand)


def ladeschalter_block(g, sws, jetzt):
    """LADESCHALTER_KURZ_V1 (rein): -> (ab, bis) der zusammenhaengenden gern-Zeilen des Stellwegs, in denen jetzt liegt, sonst None."""
    sw = (sws or {}).get(g.get('stellweg')) if isinstance(sws, dict) else None
    if not (isinstance(sw, dict) and str(sw.get('status') or '').startswith('OK') and isinstance(sw.get('zeilen'), list)):
        return None
    zl = sorted((ts((x or {}).get('ab'), 0), ts((x or {}).get('bis'), 0)) for x in sw['zeilen']
                if str((x or {}).get('wort')) == 'gern' and ts((x or {}).get('ab'), 0) > 0 and ts((x or {}).get('bis'), 0) > ts((x or {}).get('ab'), 0))
    jz = [x for x in zl if x[0] <= jetzt < x[1]]
    if not jz:
        return None
    ab, bis = jz[-1]
    for a_, b_ in reversed(zl):
        if abs(b_ - ab) < 1.0:
            ab = min(ab, a_)
    for a_, b_ in zl:
        if abs(a_ - bis) < 1.0:
            bis = max(bis, b_)
    return ab, bis


def ladeschalter_mindest(block):
    """LADESCHALTER_KURZ_V1: Mindestdauer (min) von Fall (a) fuer den Block (ab, bis) oder None; ohne LADESCHALTER_KURZ fest LADESCHALTER_AUS_MIN."""
    if not LADESCHALTER_KURZ or block is None:
        return LADESCHALTER_AUS_MIN
    return min(LADESCHALTER_AUS_MIN, max(LADESCHALTER_KURZ_MIN, (block[1] - block[0]) / 60.0 * LADESCHALTER_KURZ_ANTEIL))


def ladeschalter_halt(g, z, jetzt, not_aus, vorher):
    """LADESCHALTER_KURZ_V1 (rein): -> (seit_a, h, hk) des gehaltenen Befunds (a) aus dem Merker des vorigen Takts, oder None: nur ohne Not-Aus,
    eingeschaltet, Kontakt aus und seit dem ersten Befund unveraendert (last_changed == hk), hoechstens LADESCHALTER_HALTE_MIN nach h."""
    if not LADESCHALTER_KURZ or not_aus or g.get('scharf') is not True or z is None or z.state != 'off':
        return None
    m = (vorher.get(js(g.get('id'))) or {}) if isinstance(vorher, dict) else {}
    if not isinstance(m, dict):
        return None
    sa, h, hk, lc = ts(m.get('a'), 0), ts(m.get('h'), 0), ts(m.get('hk'), 0), ts(z.last_changed, 0)
    if sa <= 0 or h <= 0 or hk <= 0 or lc <= 0 or abs(lc - hk) >= 1.0 or not 0 <= jetzt - h <= LADESCHALTER_HALTE_MIN * 60:
        return None
    return sa, h, hk


ABSICHT_DATEI_MAX_B = 65000   # wie _AB_DATEI_MAX_B in verteiler_teile vt_08_absicht.py (der Selbsttest vergleicht)
ABSICHT_WARN_B = 49152        # drei Viertel davon: Zeit, etwas zu tun, bevor ein Geraet keinen Auftrag mehr bekommt


def absicht_lage(pfad, jetzt):
    """ABSICHT_GROSS_V1 (P1-B38): -> {'bytes', 'eng', 'fehler', 'weg'} der frischen Absicht mit einem guten Plan, sonst None (kein Plan, alter Plan: das melden andere Regeln). eng = die Begruendungen passten schon nicht mehr; fehler = der Status, wenn sie
    nicht gebildet werden konnte; weg = die Stellwege, die als zu gross herausfielen. Ohne diese Regel merkt es niemand: die Treiber stellen dann den Grundzustand und melden OK. Wirft nie."""
    try:
        if not pfad or os.path.islink(pfad) or os.path.getsize(pfad) > 4 * 1024 * 1024:
            return None
        with open(pfad, encoding='utf-8') as f:
            a = json.load(f)
        if a.get('fassung') != LADESCHALTER_FASSUNG or not str(a.get('plan_status') or '').startswith('OK') or ts(a.get('stand'), 0) <= 0 or not -5.0 <= (jetzt - ts(a.get('stand'), 0)) / 60.0 <= LADESCHALTER_FRISCH_MIN:
            return None
        st = str(a.get('status') or '')
        sw = a.get('stellwege') if isinstance(a.get('stellwege'), dict) else {}
        return {'bytes': os.path.getsize(pfad), 'eng': a.get('ohne_begruendung') is True, 'fehler': None if st.startswith('OK') else (st or 'ohne Status')[:120],
                'weg': sorted(k for k, v in sw.items() if isinstance(v, dict) and 'f\u00fcr die Absicht' in str(v.get('status')))}
    except Exception:   # noqa: BLE001 -- fehlt oder unlesbar: kein Plan, das melden andere Regeln
        return None


@regel('absicht_gross', r'^Der Plan erreicht die Geraete nicht: ', r'^Der Plan ist zu gross, einige Geraete stehen ohne Auftrag: ', r'^Der Plan wird bald zu gross')
def r_absicht_gross(L):   # ABSICHT_GROSS_V1
    a = L.extra.get('absicht_lage')
    if not isinstance(a, dict):
        return []
    if a.get('fehler'):
        return ['Der Plan erreicht die Geraete nicht: ' + a['fehler'] + ' -- alle Geraete stehen im Grundzustand']
    G = {g.get('stellweg'): g for g in L.extra.get('geraete') or [] if isinstance(g, dict)}
    weg = [js((G.get(k) or {}).get('name') or ANZEIGE.get(k) or k) for k in a.get('weg') or [] if (G.get(k) or {}).get('scharf') is not False]
    if weg:   # der Anfang ist laenger als der Schluessel der Meldung: wechselt die Liste, bleibt es dieselbe
        return ['Der Plan ist zu gross, einige Geraete stehen ohne Auftrag: ' + ', '.join(weg[:3]) + (' und %d weitere' % (len(weg) - 3) if len(weg) > 3 else '') + ' -- nicht mehr gebrauchte Geraete entfernen']
    if a.get('bytes', 0) >= ABSICHT_WARN_B or a.get('eng') or a.get('weg'):
        return ['Der Plan wird bald zu gross: sehr viele Geraete, noch bekommt jedes seinen Auftrag -- vor weiteren Geraeten nicht mehr gebrauchte entfernen']
    return []


VORGABE_FEHLT = True   # VORGABE_FEHLT_V1 (Paket 48). Rueckweg: sed -i 's/^VORGABE_FEHLT = True/VORGABE_FEHLT = False/' motor/waechter.py
VORGABE_FEHLT_MERKER = 'vorgabe_fehlt'
VORGABE_FEHLT_MIN = 20       # so lange am Stueck: nach einem Start und nach einem neuen Geraet kommt der erste Plan mit dem naechsten Viertel, ein ausgefallener Planlauf laesst hoechstens sieben Minuten ohne Zeile
VORGABE_FEHLT_LUECKE_MIN = 12   # so lange zaehlt die letzte Auskunft weiter (ein uebersprungenes Geraet, ein fehlender Takt); danach beginnt es neu, etwa nach dem Einspielen
SPERRE_WP_KAPUTT = 'Die Waermepumpe ist angehalten: '
NICHT_IM_NOT_AUS = ('sg_ready', 'heizkurve', 'heizkurve_ng')   # wie motor.py NICHT_IM_NOT_AUS_FEST (der Selbsttest vergleicht)
VORGABE_FEHLT_NAMEN = {'sg_ready': 'Waermepumpe', 'hausakku': 'Hausakku', 'evcc_rahmen': 'Autoladen', 'heizkurve': 'Heizkurve'}
VORGABE_FEHLT_GRUND = (   # was der Treiber in seinen Kanal schreibt (basis/treiber.py absicht_lesen, soll_aus_absicht) -> (betrifft es den ganzen Plan, Klartext); None = gewollt oder anderswo gemeldet
    (r"^Not-Aus|NICHT SCHARF|zu gro\S+ f\S+r die Absicht|meldet AUS\b", None),
    (r'^(?:keine Absicht|Absicht ist kein|Absicht ohne)', (True, 'die Datei mit dem Plan fehlt oder ist unlesbar')),
    (r'^Absicht hat Fassung', (True, 'der Plan passt nicht zu dieser Fassung der App')),
    (r'^Absicht alt', (True, 'der gespeicherte Plan ist zu alt')),
    (r'^Absicht-Zeitstempel', (True, 'der Plan traegt eine falsche Uhrzeit')),
    (r'^(?:Plan der )?Absicht meldet (?:FEHLER: )?(.*)', (True, 'der Plan meldet ')),
    (r'^Stellweg \S+ meldet (?:FEHLER: )?(?:Geraet: )?(.*)', (False, 'der Plan konnte das nicht rechnen: ')),
    (r'^Stellweg \S+ fehlt in der Absicht', (False, 'nicht im Plan enthalten, bitte die Angaben dazu pruefen')),
    (r'^keine Zeile fuer jetzt', (False, 'der Plan sagt fuer jetzt nichts')),
    (r'', (False, 'der Plan ist an dieser Stelle unlesbar')))


def _vorgabe_kanal(k, sw, jetzt):
    """was der Treiber selbst ueber seinen Auftrag schreibt -> None (nichts Frisches, oder er kam nicht bis zum Plan), False (er hat einen gueltigen, oder die App stellt hier mit Absicht nicht)
    oder (ganz, Grund): er soll stellen und nahm den Normalzustand, weil ihm der Auftrag fehlt"""
    if not isinstance(k, dict) or not -60 <= jetzt - ts(k.get('stand'), 0) <= GERAET_KANAL_MAX_S or 'betrieb_echt' in k:   # betrieb_echt: dieser Lauf liess das Geraet aus
        return None
    st, so = js(k.get('status')), k.get('absicht_soll') if isinstance(k.get('absicht_soll'), dict) else k.get('soll')
    if k.get('betrieb') != 'scharf' or st.startswith(('EMPFEHLUNG', 'FREMD', 'OK: nur Empfehlung')):
        return False
    if st.startswith('NICHT GESTELLT: '):
        grund = st[16:]
        if sw == 'evcc_rahmen':   # ohne Auto im Plan gibt es nichts freizuhalten
            return False
    elif not isinstance(so, dict) or 'quelle' not in so:
        return None
    elif so['quelle'] != 'Normalzustand':   # aus dem Plan, oder eine Schutzregel haelt ihn zurueck: die greift nur gegen einen Auftrag
        return False
    else:
        grund = js(so.get('grund'))
    m, x = next((m, x) for m, x in ((re.search(r_, grund), x_) for r_, x_ in VORGABE_FEHLT_GRUND) if m)
    return False if x is None else (x[0], (x[1] + (m.group(1) if m.groups() else ''))[:90])


def vorgabe_fehlt_stand(L):
    """VORGABE_FEHLT_V1: der Merker je Stellweg, der stellen soll und keinen gueltigen Auftrag hat: {'seit', 'um' (zuletzt gesehen), 'ganz', 'grund'}; leer, solange eine andere Regel
    dieselbe Ursache sagt (kein Plan, der Plan erreicht die Geraete nicht) oder Home Assistant eben gestartet ist"""
    if VORGABE_FEHLT_MERKER in L._c:
        return L._c[VORGABE_FEHLT_MERKER]
    alt, out = L.vorher.get(VORGABE_FEHLT_MERKER), {}
    alt = alt if isinstance(alt, dict) else {}
    al = L.extra.get('absicht_lage') if isinstance(L.extra.get('absicht_lage'), dict) else {}
    G = [g for n in ('geraete', 'evcc_kanaele') for g in L.extra.get(n) or [] if isinstance(g, dict) and isinstance(g.get('stellweg'), str)]
    if not G or L.anlauf_min() <= S['anlauf_min'] or L.u55kein() or al.get('fehler'):
        G = []
    zeuge = any(js(b).startswith('Die Vorgabe aus dem Plan kommt nicht an') for b in L.bisher)   # platte.py auf dem eigenen Rechner: dieselbe Ursache
    for g in G:
        sw, x = g['stellweg'], _vorgabe_kanal(g.get('kanal'), g['stellweg'], L.jetzt)
        v = alt.get(sw) if isinstance(alt.get(sw), dict) else {}
        seit, um = _eingang_zahl(v.get('seit')), _eingang_zahl(v.get('um'))
        weiter = bool(seit and um and seit <= um <= L.jetzt and L.jetzt - um <= VORGABE_FEHLT_LUECKE_MIN * 60)
        if x is None and weiter:
            out[sw] = v
        elif x and not (x[0] and zeuge):
            out[sw] = {'seit': seit if weiter else L.jetzt, 'um': L.jetzt, 'ganz': x[0], 'grund': x[1]}
    L._c[VORGABE_FEHLT_MERKER] = out
    return out


ABSTURZ_OFT = 3   # ABSTURZ_OFT_V1: so oft in 24 h, dann steht es im Systemcheck


def abstuerze_oft(pfad, jetzt):
    """die Datei von motor.py absturz_weiter ({um: [Zeiten]}) -> {'n', 'zuletzt'} ab ABSTURZ_OFT in 24 h, sonst None; ohne lesbare Datei None"""
    try:
        with open(pfad, encoding='utf-8') as f:
            um = [t for t in json.load(f)['um'] if type(t) in (int, float) and 0 <= jetzt - t < 86400]
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return {'n': len(um), 'zuletzt': dt.datetime.fromtimestamp(max(um)).astimezone().strftime('%H:%M')} if len(um) >= ABSTURZ_OFT else None


def sperre_lage(home, wp):
    """-> None (niemand haelt die App an) oder {'ruht': 'not_aus' (alles ausser NICHT_IM_NOT_AUS) | 'alle' | None, 'absturz': [Stellwege, die motor.py nach Abstuerzen aus gesetzt hat],
    'kaputt': Klartext}: kaputt, wenn eine der drei Dateien unlesbar ist, mit
    denen man die App anhaelt. Dann stellt sie vorsichtshalber nichts, und niemand hat das so gewollt. wp: die Waermepumpe ist in der App eingeschaltet. Wirft nie."""
    try:
        if not VORGABE_FEHLT:
            return None
        oben = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        if oben not in sys.path:
            sys.path.insert(0, oben)
        from basis import treiber as T
        sp = T.sperre_lesen(home)
        na, r = sp.get('not_aus'), {}
        ab = sorted(n for n, e in (sp.get('eintraege') or {}).items() if str(e.get('grund') or '').startswith('Motor nach Absturz'))   # motor.py ABSTURZ_GRUND
        if ab:
            r['absturz'] = ab   # ABSTURZ_WEITER_V1
        ab = abstuerze_oft(os.path.join(home, 'motor', 'lauf', 'absturz.json'), time.time())
        if ab:
            r['abstuerze'] = ab
        if na is not None or sp.get('alle_aus'):
            r['ruht'] = 'alle' if sp.get('alle_aus') or na.get('art') == T.NUR_ZEIGEN else 'not_aus'   # NUR_ZEIGEN_V1: auch die Waermepumpe; eine unlesbare Datei gilt den Treibern ebenso
        if sp.get('alle_aus'):
            r['kaputt'] = 'Die App stellt nichts mehr: welche Geraete eingeschaltet sind, ist unlesbar -- bitte in der App alle Geraete wieder einschalten'
        elif na is not None and not na.get('seit'):
            r['kaputt'] = 'Die Steuerung ist angehalten: ob jemand das wollte, ist unlesbar -- ein Admin schaltet sie unter "Steuerung" wieder an'
        elif wp and (T.wp_anhalten_lesen(home) or {}).get('kaputt'):
            r['kaputt'] = SPERRE_WP_KAPUTT + 'ob jemand das wollte, ist unlesbar -- ein Admin schaltet sie unter "Steuerung" wieder nach Plan'
        return r or None
    except Exception:   # noqa: BLE001 -- im Zweifel still wie bisher
        return None


def geraet_ruht(L, g):
    """True, wenn die App Geraet g nicht stellt, weil sie angehalten ist -- der Not-Aus gilt nicht fuer die Waermepumpe (motor.py NICHT_IM_NOT_AUS_FEST)"""
    r = (L.extra.get('sperre_lage') or {}).get('ruht')
    return r == 'alle' or r == 'not_aus' and g.get('stellweg') not in NICHT_IM_NOT_AUS


def _vorgabe_satz(L, W, n):
    """der Satz mit hoechstens n Namen"""
    G = {g.get('stellweg'): g.get('name') for g in L.extra.get('geraete') or [] if isinstance(g, dict)}
    N = [js(G.get(sw) or VORGABE_FEHLT_NAMEN.get(sw) or sw)[:24] for sw in W]
    v, mehr = min(W.values(), key=lambda x: (not x['ganz'], x['seit'])), len(N) - n   # fehlt der ganze Plan, erklaert das alle
    return ('Ohne gueltigen Auftrag aus dem Plan seit ' + _eingang_uhr(min(x['seit'] for x in W.values())) + ': ' + ', '.join(N[:n]) + ('' if mehr <= 0 else ' und ein weiteres' if mehr == 1 else ' und %d weitere' % mehr)
            + ' -- ' + v['grund'] + ('. Bleibt es so: App neu starten' if v['ganz'] else ''))


@regel('vorgabe_fehlt', r'^Ohne gueltigen Auftrag aus dem Plan seit ', r'^Die App stellt nichts mehr: ', r'^Die Steuerung ist angehalten: ', r'^Die Waermepumpe ist angehalten: ')
def r_vorgabe_fehlt(L):   # VORGABE_FEHLT_V1 (24.12.2026): die App soll stellen, und es gibt keinen gueltigen Auftrag -- aus welchem Grund auch immer. Die Treiber melden dann 'OK: frei (Normalzustand)'
    if not VORGABE_FEHLT:
        return []
    kaputt = (L.extra.get('sperre_lage') or {}).get('kaputt')
    if kaputt:
        return [] if kaputt.startswith(SPERRE_WP_KAPUTT) and any(js(b).startswith('Waermepumpe angehalten, aber die Sperre') for b in L.bisher) else [kaputt]
    W = {sw: v for sw, v in vorgabe_fehlt_stand(L).items() if L.jetzt - v['seit'] >= VORGABE_FEHLT_MIN * 60}
    if not W:
        return []
    plan = ts(L.z(L.n('aus.verteiler')).last_updated, 0)
    if min(v['seit'] for v in W.values()) > plan and L.min_seit(plan) > S['treiber_plan_max_min'] and not any(js(b).startswith('Ohne gueltigen Auftrag') for b in L.vorher_liste('befunde')):
        return []   # der Planer selbst schweigt, und erst seither fehlt der Auftrag: das wird gleich 'Kein Plan' und sonst nichts
    return [next((t for t in (_vorgabe_satz(L, W, n) for n in (3, 2)) if len(worte(t)) <= 220), _vorgabe_satz(L, W, 1))]


def ladeschalter_absicht(pfad, jetzt):
    """LADESCHALTER_KANAL_V1: -> stellwege der Absicht, wenn sie gilt wie im Rahmen (Fassung, echter Zeitstempel -5..30 min, status und plan_status OK);
    sonst None. Nie einem Verweis folgend, hoechstens 4 MB. Wirft nie."""
    try:
        if not pfad or os.path.islink(pfad) or os.path.getsize(pfad) > 4 * 1024 * 1024:
            return None
        with open(pfad, encoding='utf-8') as f:
            a = json.load(f)
        if not isinstance(a, dict) or a.get('fassung') != LADESCHALTER_FASSUNG or not isinstance(a.get('stellwege'), dict):
            return None
        alter = (jetzt - ts(a.get('stand'), 0)) / 60.0 if ts(a.get('stand'), 0) > 0 else None
        if alter is None or not -5.0 <= alter <= LADESCHALTER_FRISCH_MIN:
            return None
        if not all(str(a.get(k) or '').startswith('OK') for k in ('status', 'plan_status')):
            return None
        return a['stellwege']
    except Exception:
        return None


def ladeschalter_fall(g, sws, z, jetzt, not_aus):
    """LADESCHALTER_KANAL_V1 (rein): ein Ladeschalter g {id, name, stellweg, scharf, ladeschalter {kontakt, ablauf_s}}, die geltenden stellwege (oder None),
    der Kontakt z (Zst oder None), die Uhr, Not-Aus -> (fall 'a'|'b'|None, seit-Schaetzung aus diesem Takt (epoch), Plan-Wort). Der Merker (Zweitpruefer
    Paket 17 MUSS 1) traegt die Schaetzung ueber Takte und Plaene: jeder neue Plan beginnt seine Zeilen neu, last_changed bleibt."""
    if z is None or z.state not in ('on', 'off'):
        return None, 0.0, None   # Kontakt fehlt/unlesbar: das meldet die Ausfall-Pruefung des Treibers und der Kanal
    sw = (sws or {}).get(g.get('stellweg')) if isinstance(sws, dict) else None
    zl = []
    if isinstance(sw, dict) and str(sw.get('status') or '').startswith('OK') and isinstance(sw.get('zeilen'), list):
        for x in sw['zeilen']:
            a_, b_ = ts((x or {}).get('ab'), 0), ts((x or {}).get('bis'), 0)
            if a_ > 0 and b_ > a_:
                zl.append((a_, b_, str((x or {}).get('wort'))))
    zl.sort()
    jz = [x for x in zl if x[0] <= jetzt < x[1]]
    wort = jz[-1][2] if jz else None
    lc = ts(z.last_changed, 0)
    if lc <= 0:
        return None, 0.0, wort
    if wort == 'gern' and not not_aus and g.get('scharf') is True and z.state == 'off':
        ab = jz[-1][0]
        for a_, b_, w_ in reversed(zl):   # die zusammenhaengenden gern-Zeilen davor
            if w_ == 'gern' and abs(b_ - ab) < 1.0:
                ab = a_
        return 'a', max(ab, lc), wort
    if z.state == 'on' and (wort != 'gern' or not_aus):
        return 'b', (max(lc, jz[-1][0]) if (wort is not None and not not_aus) else lc), wort
    return None, 0.0, wort


def ladeschalter_seit(g, fall, schaetz, vorher, lc=0.0):
    """LADESCHALTER_KANAL_V1: seit wann -- die fruehere von Merker (voriger Takt, derselbe Fall) und Schaetzung dieses Takts, nie vor last_changed des
    Kontakts (Nachpruefer Paket 17 KANN C: der Fall setzt den Kontaktzustand seit lc voraus -- ein alter Merker nach einem Stillstand erbt nicht)."""
    m = (vorher.get(js(g.get('id'))) or {}) if isinstance(vorher, dict) else {}
    t = ts(m.get(fall), 0) if isinstance(m, dict) else 0
    s_ = min(t, schaetz) if t > 0 else schaetz
    return max(s_, lc) if lc > 0 else s_


def ladeschalter_lage(g, sws, z, jetzt, not_aus, vorher=None):
    """LADESCHALTER_KANAL_V1 (rein): -> Text oder None (vorher: der Merker {id: {a|b: iso}} des vorigen Takts)."""
    fall, schaetz, wort = ladeschalter_fall(g, sws, z, jetzt, not_aus)
    ls = g.get('ladeschalter') if isinstance(g.get('ladeschalter'), dict) else {}
    nm = js(g.get('name')) or js(g.get('id'))
    if fall is None or (fall == 'a' and ladeschalter_befund_a(g, sws, z, jetzt, not_aus, vorher) is None):
        hl = ladeschalter_halt(g, z, jetzt, not_aus, vorher) if fall in (None, 'a') else None   # LADESCHALTER_KURZ_V1: der Befund (a) steht weiter
        if hl is None:
            return None
        return ('Speicher-Nachladen geplant, Ladeschalter bleibt aus seit ' + js(ii((jetzt - hl[0]) / 60)) + ' min (' + nm + ', ' + js(ls.get('kontakt')) +
                '; aus seit dem ersten Befund) -- der Speicher faellt unter seine Schutzgrenze; Geraetekanal und Steckdose pruefen')
    seit = ladeschalter_seit(g, fall, schaetz, vorher, ts(z.last_changed, 0) if z is not None else 0.0)
    if fall == 'a':
        return ('Speicher-Nachladen geplant, Ladeschalter bleibt aus seit ' + js(ii((jetzt - seit) / 60)) + ' min (' + nm + ', ' + js(ls.get('kontakt')) +
                ') -- der Speicher faellt unter seine Schutzgrenze; Geraetekanal und Steckdose pruefen')
    ab_s = ls.get('ablauf_s') if isinstance(ls.get('ablauf_s'), (int, float)) and not isinstance(ls.get('ablauf_s'), bool) and ls.get('ablauf_s') > 0 else LADESCHALTER_ABLAUF_S
    if fall == 'b' and jetzt - seit > ab_s:
        return ('Speicher-Ladeschalter an ohne Plan seit ' + js(ii((jetzt - seit) / 60)) + ' min (' + nm + ', ' + js(ls.get('kontakt')) + '; ' +
                ('Not-Aus' if not_aus else 'Plan: ' + (wort or 'keine Zeile')) + ') -- der Speicher laedt aus dem Netz bis voll; Treiber oder Hand pruefen')
    return None


LADESCHALTER_MERKER = 'ladeschalter_seit'   # WAECHTER_V10: Feld des Stands {id: {a|b: iso}} -- seit wann der Fall steht (nur mit Ladeschaltern); V11 dazu h, hk


def ladeschalter_befund_a(g, sws, z, jetzt, not_aus, vorher):
    """LADESCHALTER_KURZ_V1 (rein): -> seit (epoch), wenn Fall (a) jetzt seine Mindestdauer erreicht hat (ladeschalter_mindest des Blocks), sonst None."""
    fall, schaetz, _w = ladeschalter_fall(g, sws, z, jetzt, not_aus)
    if fall != 'a':
        return None
    seit = ladeschalter_seit(g, fall, schaetz, vorher, ts(z.last_changed, 0) if z is not None else 0.0)
    return seit if (jetzt - seit) / 60.0 >= ladeschalter_mindest(ladeschalter_block(g, sws, jetzt)) else None


def ladeschalter_merker(L):
    """LADESCHALTER_KANAL_V1: der Merker des Stands -- je Ladeschalter der Fall dieses Takts mit seinem Beginn (Vortakt bleibt), sonst weg."""
    alt = L.vorher.get(LADESCHALTER_MERKER) if isinstance(L.vorher.get(LADESCHALTER_MERKER), dict) else {}
    neu = {}
    for g in (L.extra.get('geraete') or []):
        if not (isinstance(g, dict) and isinstance(g.get('ladeschalter'), dict)):
            continue
        zk = L.z(g['ladeschalter'].get('kontakt'))
        sws_, na_ = L.extra.get('absicht_stellwege'), bool(L.extra.get('not_aus'))
        fall, schaetz, _w = ladeschalter_fall(g, sws_, zk, L.jetzt, na_)
        i_ = js(g.get('id'))
        if fall:
            neu[i_] = {fall: iso(ladeschalter_seit(g, fall, schaetz, alt, ts(zk.last_changed, 0) if zk is not None else 0.0))}
        if LADESCHALTER_KURZ and fall in (None, 'a'):   # LADESCHALTER_KURZ_V1: h = erster Befund (a), hk = last_changed des Kontakts dabei
            hl = ladeschalter_halt(g, zk, L.jetzt, na_, alt)
            am_ = alt.get(i_) if isinstance(alt.get(i_), dict) else {}
            if fall == 'a' and ladeschalter_befund_a(g, sws_, zk, L.jetzt, na_, alt) is not None:   # h bleibt, solange derselbe Fall (a) steht
                gleich_ = ts(am_.get('h'), 0) > 0 and am_.get('a') == neu[i_]['a'] and abs(ts(am_.get('hk'), 0) - ts(zk.last_changed, 0)) < 1.0
                neu[i_]['h'] = am_['h'] if gleich_ else iso(L.jetzt)
                neu[i_]['hk'] = iso(ts(zk.last_changed, 0))
            elif hl is not None:
                neu[i_] = {'a': iso(hl[0]) if fall is None else neu[i_]['a'], 'h': iso(hl[1]), 'hk': iso(hl[2])}
    return neu


@regel('speicher_ladeschalter', r'^Speicher-Nachladen geplant, Ladeschalter bleibt aus ', r'^Speicher-Ladeschalter an ohne Plan ')
def r_speicher_ladeschalter(L):   # WAECHTER_V10 LADESCHALTER_KANAL_V1 (Verteiler V142 NACHLADEN_FREI_V2)
    if not LADESCHALTER_KANAL:
        return []
    G = [g for g in (L.extra.get('geraete') or []) if isinstance(g, dict) and isinstance(g.get('ladeschalter'), dict)]
    if not G:
        return []
    sws = L.extra.get('absicht_stellwege')   # im Lauf eingelesen (ladeschalter_absicht); None = keine geltende Absicht
    out = []
    for g in G:
        t = ladeschalter_lage(g, sws, L.z(g['ladeschalter'].get('kontakt')), L.jetzt, bool(L.extra.get('not_aus')), L.vorher.get(LADESCHALTER_MERKER))
        if t:
            out.append(t[:240])
    return out


@regel('ecoflow_schreibt', r'^EcoFlow-Manager schreibt nicht: ')
def r_ecoflow_schreibt(L):   # SYSCHECK_V45 (3)
    e = L.z(L.n('ecoflow_ziel_modus'))
    if e is None:
        e = L.z(L.n('ecoflow_modus_alt'))
    if e is None or e.state in TOT or e.attributes.get('schreibfehler_folge') is None:
        return []
    n = ii(e.attributes.get('schreibfehler_folge'), 0)
    letzt = js(e.attributes.get('schreibfehler_letzter'))
    if n >= S['eco_schreibfehler_max'] and 'unavailable' not in letzt.lower():
        return ['EcoFlow-Manager schreibt nicht: ' + js(n) + ' scharfe Laeufe in Folge mit Schreibfehler (seit ' + js(e.attributes.get('schreibfehler_seit'))[11:16] + '): ' + letzt[:100]]
    return []


@regel('ha_fehler', r'^Fehler in der Steuerung um ')
def r_ha_fehler(L):   # SYSCHECK_V56 R09_BEFUND_V1
    f = L.z(L.n('ha_fehler'))
    if f is None or f.attributes.get('tag') != L.heute() or ii(f.state, 0) < S['ha_fehler_ab']:
        return []
    l = js(f.attributes.get('letzter'))
    t = 0
    if re.match('([01][0-9]|2[0-3]):[0-5][0-9] ', l):
        h = dt.datetime.fromtimestamp(L.jetzt).astimezone()
        t = h.replace(hour=int(l[:2]), minute=int(l[3:5]), second=0, microsecond=0).timestamp()
    if t > 0 and t <= L.jetzt + 60 and (L.jetzt - t) / 60 <= S['ha_fehler_befund_min']:
        return ['Fehler in der Steuerung um ' + l[:5] + ' (' + js(ii(f.state, 0)) + ' heute): ' + l[6:150] + ' -- Einzelheiten in ha core logs']
    return []


@regel('lastprofil', r'^Lastprofil der Planung ')
def r_lastprofil(L):   # SYSCHECK_V67 LAST_QUELLE_V1
    e = L.n('aus.zeitreihe_plan_48h')
    pu, q = L.a(e, 'publiziert_um'), L.a(e, 'last_quelle')
    if q is None or pu is None or (L.jetzt - ts(pu, 0)) / 60 > S['lxc_max_min']:
        return []
    t = js(q)
    if not (t == 'OK' or t.startswith('OK:') or t.startswith('ZU WENIG')):
        return ['Lastprofil der Planung gestoert: ' + t[:100] + ' -- die 48-h-Reihe rechnet ohne gemessene Grundlast']
    return []


# ---- GERAET_ZEUGE_V1 (WAECHTER_V6): die Geraete der App -- nur mit Geraeten (Steller ha_profil) in der Liste der Regeln ----
GERAET_ZEUGE = True        # Rueckweg: sed -i 's/^GERAET_ZEUGE = True/GERAET_ZEUGE = False/' motor/waechter.py
GERAET_ZEUGE_MIN = 15      # der Zeuge meldet erst, wenn App und alte Regel laenger als ein Viertel auseinanderliegen (BAU_2026-12-51 par. 4 Nr. 6)
GERAET_KANAL_MAX_S = 300   # Kanal aelter als 5 min: der Treiber (Takt 60 s) laeuft nicht
EVCC_KANAL = True          # EVCC_KANAL_V1 (23.12.2026, Paket 46). Rueckweg: sed -i 's/^EVCC_KANAL = True/EVCC_KANAL = False/' motor/waechter.py
EVCC_KANAL_MERKER = 'evcc_kanal_seit'   # Feld des Stands {stellweg: {seit, grund: sobald gemeldet, art: weg oder stumm, gut}} -- nur, solange ein Stellweg ueber evcc nicht folgt
EVCC_KANAL_MIN = 4         # so lange am Stueck: der zweite Takt des Waechters (alle 5 min); ein Neustart von evcc ist kuerzer
RAHMEN_WARTET, RAHMEN_WARTET_S = True, 3600   # RAHMEN_WARTET_V1 (Paket 48). Rueckweg: sed -i 's/^RAHMEN_WARTET, RAHMEN_WARTET_S = True/RAHMEN_WARTET, RAHMEN_WARTET_S = False/' motor/waechter.py
EVCC_KANAL_NAMEN = {'sg_ready': 'Waermepumpe', 'hausakku': 'Hausakku', 'evcc_rahmen': 'Autoladen'}   # auch die Reihenfolge im Text
EVCC_KANAL_STUMM = re.compile(r'FEHLER: Geraet nicht lesbar: (evcc nicht erreichbar|RuntimeError: evcc /api/state HTTP|(?!(Runtime|Value|Key|Type|Attribute)Error))')   # basis/treiber_evcc.py: evcc selbst antwortet nicht
EVCC_KANAL_STOPP = True    # EVCC_KANAL_STOPP_V1 (23.12.2026, Paket 47). Rueckweg: sed -i 's/^EVCC_KANAL_STOPP = True/EVCC_KANAL_STOPP = False/' motor/waechter.py
EVCC_KANAL_NEU_MIN = 10    # EVCC_KANAL_NEU_V1: nennt der Treiber so lange am Stueck eine andere Ursache, gilt sie; Rueckweg: 1e9
EVCC_KANAL_GUT_MIN = 10    # nach einem Folge-Befund ruht der Treiber 15 min und versucht es neu: erst so lange am Stueck gut heisst, evcc folgt wieder
EVCC_KANAL_WORTE = ((r'^(Ruhe nach Folge-Befund|batteryMode \S+ folgt dem externen Modus)', 'evcc konnte den Akku nicht umstellen, bitte den Akku in evcc pruefen'),
                    (r'Aenderungen von aussen', 'etwas anderes verstellt dieselben Werte in evcc (eine Automation oder von Hand)'),
                    (r'evcc-Optimierer', 'der Optimierer von evcc steuert mit, bitte dort ausschalten'),
                    (r'^evcc-Netzladegrenze', 'in evcc ist eine Preisgrenze zum Laden des Hausakkus gesetzt, bitte dort entfernen'),
                    (r'^evcc-Entladesperre', 'in evcc ist die Entladesperre des Hausakkus an, bitte dort ausschalten'))
GERAET_MERKER = 'geraet_zeuge_seit'   # Feld des Stands (Vortakt): {id: iso} seit wann der Zeuge abweicht -- nur mit Geraeten im Stand
GERAET_NIEMAND_MIN = 30   # NIEMAND_STELLT_V1: alte Regel aus und App nicht scharf laenger als eine halbe Stunde
GERAET_FUEHLER_MIN = 180   # FUEHLER_FEHLT_V1: so lange ohne lesbare Temperatur, dann meldet der Waechter (ein Batteriefuehler in einem ruhigen Raum schweigt Stunden und meldet sich, sobald es kuehler wird)
GERAET_FUEHLER_MERKER = 'geraet_fuehler_seit'   # FUEHLER_FEHLT_V1: Feld des Stands {id: iso} -- nur, solange ein Fuehler fehlt
GERAET_NIEMAND_MERKER = 'geraet_niemand_seit'   # NIEMAND_STELLT_V1: Feld des Stands {id: iso} -- nur mit Geraeten im Stand
YAML_ABBAU = True          # YAML_ABBAU_V1 (WAECHTER_V12). Rueckweg: sed -i 's/^YAML_ABBAU = True/YAML_ABBAU = False/' motor/waechter.py
ABGEBAUT = ('wp_automationen', 'heartbeat', 'preisregel', 'luefter_politik', 'luefter_kreisfolge', 'luefter_ueberschuss', 'luefter_folge',
            'h_luefter_kreisfolge', 'h_luefter_ueberschuss')   # YAML_ABBAU_V1: Pruefungen der alten HA-Logik -- still; preisregel (26.12.2026): den Rang las nur die alte Automation, fehlende Preise meldet eingang_tot (PREIS_FEHLT_V1)
UMSCHALT_STAND = True      # UMSCHALT_STAND_V1 (WAECHTER_V8). Rueckweg: sed -i 's/^UMSCHALT_STAND = True/UMSCHALT_STAND = False/' motor/waechter.py
SCHARF_DATEI = 'scharf.json'   # UMSCHALT_STAND_V1: <home>/motor/scharf.json wie motor.py
GERAET_FOLGE = True        # GERAET_MELDUNG_V1/FORMEL_ZEUGE_V1 (WAECHTER_V7). Rueckweg: sed -i 's/^GERAET_FOLGE = True/GERAET_FOLGE = False/' motor/waechter.py
GERAET_MELDUNG_MIN = 30    # GERAET_MELDUNG_V1: so lange steht eine neue Meldung als Befund (reif_min 15 + zwei Takte + Rand)
GERAET_MELDUNG_MERKER = 'geraet_meldung_seit'   # GERAET_MELDUNG_V1: Feld des Stands {id: {um, seit}} -- die zuletzt gesehene Meldung und seit wann
GERAET_FORMEL_MERKER = 'geraet_formel_seit'     # FORMEL_ZEUGE_V1: Feld des Stands {id: {teil: iso}} seit wann Formel und Vorlage auseinanderliegen
FORMEL_TEILE = (('start', ('start',), 'zeuge_start'), ('stopp', ('stop', 'stopp'), 'zeuge_stopp'), ('freigabe', ('freigabe',), 'zeuge_freigabe'))   # FORMEL_ZEUGE_V1


def geraet_meldung_lage(g, alt, jetzt):   # GERAET_MELDUNG_V1
    """-> (Text|None, Merker-Eintrag|None): die Meldung des Kanals, ihr Merker {um, seit}; Text nur, solange sie neu ist (GERAET_MELDUNG_MIN)."""
    k = g.get('kanal')
    m = k.get('meldung') if isinstance(k, dict) else None
    if not isinstance(m, dict) or not isinstance(m.get('text'), str) or not m['text'].strip():
        return None, None
    um = m.get('um', m.get('zeit'))
    ums = json.dumps(um, sort_keys=True)[:60]
    a = alt.get(js(g.get('id'))) if isinstance(alt, dict) else None
    if isinstance(a, dict) and a.get('um') == ums and ts(a.get('seit'), 0) > 0:
        seit = ts(a.get('seit'), 0)
    else:
        t_um = um if isinstance(um, (int, float)) and not isinstance(um, bool) else ts(um, 0)
        if t_um > 0 and jetzt - t_um > GERAET_MELDUNG_MIN * 60:
            return None, {'um': ums, 'seit': iso(t_um)}   # schon alt (Neustart ohne Stand): nie ein Befund
        seit = jetzt
    eintrag = {'um': ums, 'seit': iso(seit)}
    if jetzt - seit > GERAET_MELDUNG_MIN * 60:
        return None, eintrag
    return 'Geraetemeldung ' + js(g.get('id')) + ' (' + js(g.get('name')) + '): ' + ' '.join(m['text'].split())[:160], eintrag


def formel_bool(v):   # FORMEL_ZEUGE_V1
    """Wert eines Teils der Formel im Kanal -> True/False/None"""
    if isinstance(v, dict):
        v = next((v[k] for k in ('wert', 'an', 'ergebnis') if k in v), None)
    elif isinstance(v, (list, tuple)) and v:
        v = v[0]
    return v if isinstance(v, bool) else None


def formel_paare(g, L):   # FORMEL_ZEUGE_V1
    """-> [(teil, app, vorlage)] fuer die Teile, die Kanal und Vorlage beide lesbar sagen"""
    k = g.get('kanal')
    f = k.get('formel') if isinstance(k, dict) else None
    zg = g.get('zeugen') if isinstance(g.get('zeugen'), dict) else {}
    if not isinstance(f, dict) or not zg:
        return []
    out = []
    for teil, schl, ek in FORMEL_TEILE:
        a = next((formel_bool(f[x]) for x in schl if x in f), None)
        z = L.z(zg.get(ek)) if isinstance(zg.get(ek), str) else None
        v = {'on': True, 'off': False}.get(z.state) if z is not None else None
        if a is not None and v is not None:
            out.append((teil, a, v))
    return out


NUR_GEWOLLT = True   # NUR_GEWOLLT_V1 (26.12.2026). Rueckweg: False
NUR_GEWOLLT_STILL = re.compile('(?!FEHLER)|FEHLER: (Geraet nicht lesbar|Normalzustand nicht stellbar|Standort|FEHLER: )')   # hier las oder rechnete der Treiber nur; was beim Stellen oder Zuruecknehmen scheitert, wird immer gemeldet


def nicht_gewollt(L, g, evcc=False):
    """NUR_GEWOLLT_V1: True, wenn die App das Geraet g gerade gar nicht stellen soll -- "Nur zeigen", Not-Aus oder noch nicht eingeschaltet (g['scharf'] ausdruecklich False, keine alte Regel in HA).
    Dann kann es dem Plan nicht folgen, und das ist kein Befund; was beim Einschalten stoert, steht dort und unter "Zugaenge der App". Steht dort aber noch ein Wert der App (g['eigen']),
    bleibt jede Meldung: niemand sonst sagte, dass er nicht zurueckgeht. evcc: ein Stellweg ueber evcc, dort haelt der Not-Aus auch die Waermepumpe an (motor.py _wp_not_aus_frei)."""
    ruht = bool((L.extra.get('sperre_lage') or {}).get('ruht')) if evcc else geraet_ruht(L, g)
    return NUR_GEWOLLT and not g.get('eigen') and (ruht or g.get('scharf') is False and not g.get('ha_regel'))


def eigen_steht(heim_, sw, home=None):   # NUR_GEWOLLT_V1
    """-> True, wenn am Geraet noch ein Wert der App stehen kann. Ueber evcc (home None) nennt ihn der Treiber in <heim_>/treiber/<sw>/zustand.json genau; bei jedem anderen Geraet gilt es, sobald
    die App dort je stellen konnte: ein Eintrag in scharf.json (auch false), ein Schalt-Test (auch gescheitert) oder die Freigabe des Treibers. Unlesbar: True. Wirft nie."""
    try:
        d = os.path.join(heim_, 'treiber', sw)
        if home is not None:
            import glob
            if any(os.path.lexists(os.path.join(d, n)) for n in ('SCHARF_OK', 'test.json')):
                return True
            p = os.path.join(home, 'motor', SCHARF_DATEI)
            for q in ([p] if os.path.lexists(p) else []) + glob.glob(os.path.join(home, 'einrichtung', 'stellweg_test', '*.json')):
                with open(q, encoding='utf-8') as f:
                    z = json.load(f)
                if sw in z['stellwege'] if q == p else z.get('stellweg') == sw:
                    return True
            return False
        p = os.path.join(d, 'test.json')
        if os.path.lexists(p):   # ein Schalt-Test, der laeuft oder nicht zurueckstellen konnte
            with open(p, encoding='utf-8') as f:
                if json.load(f).get('gesendet'):
                    return True
        p = os.path.join(d, 'zustand.json')
        if not os.path.lexists(p):
            return False
        with open(p, encoding='utf-8') as f:
            z = json.load(f)
        if sw == 'sg_ready':
            w = z.get('waerme') or {}
            return 'now' in (w.get('wir'), w.get('gesendet'))
        if sw == 'evcc_rahmen':
            w = z.get('rahmen') or {}
            return any(w.get(n) for n in ('wir', 'gesendet', 'preis', 'preis_weg'))
        return bool(z.get('evcc_modus') or z.get('evcc_geplant'))
    except Exception:   # noqa: BLE001
        return True


def geraet_niemand(g, jetzt):   # NIEMAND_STELLT_V1
    """Geraet g -> True, wenn sein Kanal frisch ist, kein FEHLER meldet, die alte HA-Regel aus ist (Status ohne FREMD:) und der Treiber nicht scharf lief. NIEMAND_NUR_GEWOLLT_V1:
    nur, wo jemand es stellen sollte -- eine alte Regel gibt es, oder der Nutzer hat es fuer die App eingeschaltet. Angelegt und noch nicht eingeschaltet ist kein Fehler."""
    k = g.get('kanal')
    if not isinstance(k, dict) or not (g.get('ha_regel') or g.get('scharf') is True):
        return False
    t = ts(k.get('stand'), 0)
    st = js(k.get('status'))
    return t > 0 and jetzt - t <= GERAET_KANAL_MAX_S and not st.startswith('FEHLER') and 'FREMD:' not in st and k.get('betrieb') != 'scharf'


def not_aus_art(home):   # NUR_ZEIGEN_V1
    """-> None (kein Not-Aus) | (art, seit): art 'nur_zeigen' (Feld in <home>/motor/not_aus.json) oder 'not_aus' (auch kaputt), seit als Epoche oder 0. Wirft nie."""
    p = os.path.join(home or heim(), 'motor', 'not_aus.json')
    if not os.path.lexists(p):
        return None
    try:
        with open(p, encoding='utf-8') as f:
            d = json.loads(f.read(65536))
        t = ts(d.get('seit'), 0)
        return ('nur_zeigen' if d.get('art') == 'nur_zeigen' and d.get('fassung') == 'NOT_AUS_V1' and t > 0 and not os.path.islink(p) else 'not_aus'), t
    except Exception:   # noqa: BLE001
        return 'not_aus', 0


def scharf_eintrag(home, stellweg):   # UMSCHALT_STAND_V1
    """-> True, wenn <home>/motor/scharf.json (Eigentuemer motor.py, SCHARF_V1) fuer den Stellweg den Eintrag scharf true traegt -- der Akt des
    Nutzers beim Umschalten (geraet_umschalten.py <id> app). Fehlt, kaputt, fremde Fassung, kein Eintrag: False (dann prueft der Waechter die
    alte HA-Regel wie vorher). Wirft nie."""
    try:
        p = os.path.join(home or heim(), 'motor', SCHARF_DATEI)
        if os.path.islink(p) or os.path.getsize(p) > 65536:
            return False
        with open(p, encoding='utf-8') as f:
            d = json.load(f)
        e = (d.get('stellwege') or {}).get(stellweg) if isinstance(d, dict) and d.get('fassung') == 'SCHARF_V1' else None
        return isinstance(e, dict) and e.get('scharf') is True
    except Exception:
        return False


def app_fuehrt(L, eid):   # UMSCHALT_STAND_V1 (WAECHTER_V8, Paket 10)
    """-> True, wenn eid eine HA-Regel (ha_regel) eines Geraets ist, das der Nutzer auf die App umgeschaltet hat (scharf.json Eintrag true). Dann
    ist die abgeschaltete Regel Absicht und keine Ursache; ob die App lebt und stellt, prueft geraet_zeuge am Kanal (fehlt, alt, FEHLER, Zeuge) --
    eine Ursache, eine Meldung. Ohne Geraete im Lauf oder mit Schalter aus: False (wie V7)."""
    if not UMSCHALT_STAND or not isinstance(eid, str):
        return False
    return any(isinstance(g, dict) and g.get('scharf') is True and eid in (g.get('ha_regel') or []) for g in (L.extra.get('geraete') or []))


def geraet_neu(L, i):
    """KANAL_NEU_V1: der Kanal entsteht erst mit dem ersten Lauf der Kette -> True, solange der noch aussteht: vor dem ersten Plan, im Takt danach und GERAET_NEU_MIN nach jeder
    Aenderung der Anlage (ein neues Geraet). Was schon gemeldet ist, bleibt gemeldet."""
    if not KANAL_NEU or any(js(t).startswith('Geraetekanal ' + i + ' fehlt') for t in L.vorher_liste('befunde')):
        return False
    alt, u = L.vorher.get(ERSTER_PLAN), L.extra.get('uebernommen')
    eben = isinstance(alt, dict) and alt.get('da') is False and isinstance(alt.get('ab'), (int, float)) and 0 <= L.jetzt - alt['ab'] <= (ERSTER_PLAN_MIN + 5) * 60
    return _erster_plan(L) or _fremd(L) and eben or isinstance(u, (int, float)) and 0 <= L.jetzt - u <= GERAET_NEU_MIN * 60


def r_geraet_zeuge(L):   # GERAET_ZEUGE_V1
    """je Geraet mit Steller ha_profil (L.extra['geraete']): hoechstens eine Kanal-Ursache, dazu der Zeuge (> GERAET_ZEUGE_MIN)."""
    G = L.extra.get('geraete')
    out = [t for t, _n in evcc_kanal_texte(L)]   # EVCC_KANAL_V1
    if not isinstance(G, list):
        if not L.extra.get('evcc_kanaele'):
            raise NichtDa('keine Geraete gelesen')
        G = []
    alt = L.vorher.get(GERAET_MERKER) if isinstance(L.vorher.get(GERAET_MERKER), dict) else {}
    for g in G:
        i, k, nm = js(g.get('id')), g.get('kanal'), js(g.get('name'))
        if not isinstance(k, dict):
            if g.get('kanal_grund') == 'fehlt' and geraet_neu(L, i):
                continue
            out.append('Geraetekanal ' + i + ' fehlt (' + nm + ') -- der Treiber der App laeuft nicht: ' + js(g.get('kanal_grund') or 'unlesbar')[:80])
            continue
        t = ts(k.get('stand'), 0)
        if t <= 0 or L.jetzt - t > GERAET_KANAL_MAX_S:
            out.append('Geraetekanal ' + i + ' alt: ' + (js(ii((L.jetzt - t) / 60)) + ' min' if t > 0 else 'ohne Zeitstempel') + ' (' + nm + ') -- der Treiber der App laeuft nicht')
            continue
        st = js(k.get('status'))
        still = nicht_gewollt(L, g)
        if still and NUR_GEWOLLT_STILL.match(st):   # NUR_GEWOLLT_V1
            pass
        elif st.startswith('FEHLER'):
            out.append('Geraetekanal ' + i + ' meldet FEHLER (' + nm + '): ' + st[6:].lstrip(': ')[:120])
        elif st.startswith('ABGELEHNT') and ' kann der Treiber ' in st:   # ABGELEHNT_SICHTBAR_V1 (P1-B40): der Plan will etwas, das der Treiber nicht versteht -- das Geraet steht, und bisher sagte es niemand
            out.append('Geraetekanal ' + i + ' meldet FEHLER (' + nm + '): der Plan wird abgelehnt, ' + st[9:].lstrip(': ')[:100])
        z = k.get('zeuge')
        if isinstance(z, dict) and z.get('gleich') is False:
            seit = ts(z.get('abweichend_seit') or z.get('seit'), 0) or ts(alt.get(i), 0)   # TREIBER_GERAET_V1: abweichend_seit
            m = ii((L.jetzt - seit) / 60) if seit > 0 else 0
            if seit > 0 and L.jetzt - seit > GERAET_ZEUGE_MIN * 60:
                out.append('Geraetezeuge ' + i + ': App und alte Regel uneinig seit ' + js(m) + ' min (' + nm + ')' +
                           (' -- alte Regel ' + json.dumps(z.get('alt'), sort_keys=True)[:60] + ', App ' + json.dumps(z.get('neu'), sort_keys=True)[:60]
                            if 'alt' in z or 'neu' in z else '') + ' -- Rueckweg: geraet_umschalten.py ' + i + ' ha --ausfuehren')
        if GERAET_FOLGE:   # GERAET_MELDUNG_V1, FORMEL_ZEUGE_V1 (WAECHTER_V7)
            mt, _me = geraet_meldung_lage(g, L.vorher.get(GERAET_MELDUNG_MERKER), L.jetzt)
            if mt:
                out.append(mt)
            falt = L.vorher.get(GERAET_FORMEL_MERKER) if isinstance(L.vorher.get(GERAET_FORMEL_MERKER), dict) else {}
            fa_ = falt.get(i) if isinstance(falt.get(i), dict) else {}
            for teil, a, v in formel_paare(g, L):
                seit = ts(fa_.get(teil), 0)
                if a != v and seit > 0 and L.jetzt - seit > GERAET_ZEUGE_MIN * 60:
                    out.append('Geraeteformel ' + i + ' ' + teil + ': App ' + ('an' if a else 'aus') + ', Vorlage ' + ('an' if v else 'aus') + ' seit ' +
                               js(ii((L.jetzt - seit) / 60)) + ' min (' + nm + ') -- die Formel der App weicht vom stillen Zeugen ab')
        if geraet_fuehler(k) and not still:   # FUEHLER_FEHLT_V1
            falt = L.vorher.get(GERAET_FUEHLER_MERKER) if isinstance(L.vorher.get(GERAET_FUEHLER_MERKER), dict) else {}
            seit = ts(falt.get(i), 0)
            if seit > 0 and L.jetzt - seit > GERAET_FUEHLER_MIN * 60:
                out.append('Temperatur fehlt: ' + nm + ' (' + i + ') seit ' + js(ii((L.jetzt - seit) / 60)) + ' min -- kein Fuehler liefert einen Wert, so lange bleibt die Heizung aus')
        if geraet_niemand(g, L.jetzt) and not geraet_ruht(L, g):   # NIEMAND_STELLT_V1
            nalt = L.vorher.get(GERAET_NIEMAND_MERKER) if isinstance(L.vorher.get(GERAET_NIEMAND_MERKER), dict) else {}
            seit = ts(nalt.get(i), 0)
            if seit > 0 and L.jetzt - seit > GERAET_NIEMAND_MIN * 60:
                out.append('Niemand stellt ' + i + ' (' + nm + '): ' + ('alte HA-Regel aus, App nicht scharf' if g.get('ha_regel') else 'eingeschaltet, aber die App stellt es nicht,') + ' seit ' +
                           js(ii((L.jetzt - seit) / 60)) + ' min -- ' + st[:80] + (' -- Rueckweg: geraet_umschalten.py ' + i + ' ha --ausfuehren' if g.get('ha_regel') else ''))
    return out


def evcc_kanal_stand(L):   # EVCC_KANAL_V1
    """-> {stellweg: (art, seit, grund)} der Stellwege ueber evcc, die dem Plan jetzt nicht folgen (einmal je Takt); art: 'weg' (der Treiber laeuft nicht), 'stumm' (evcc antwortet
    nicht), 'fehler'; seit aus dem Vortakt, neu = jetzt; als viertes, seit wann es nach einem Folge-Befund wieder gut aussieht (oder None); als fuenftes die andere Ursache, die der Treiber jetzt nennt"""
    if EVCC_KANAL_MERKER in L._c:
        return L._c[EVCC_KANAL_MERKER]
    alt, out = L.vorher.get(EVCC_KANAL_MERKER), {}
    alt = alt if isinstance(alt, dict) else {}
    for g in L.extra.get('evcc_kanaele') or []:
        sw, k = g['stellweg'], g.get('kanal')
        v = alt.get(sw) if isinstance(alt.get(sw), dict) else {}
        seit = _eingang_zahl(v.get('seit'))
        seit = seit if seit and seit <= L.jetzt else None
        if nicht_gewollt(L, g, True) and (not isinstance(k, dict) or not -60 <= L.jetzt - ts(k.get('stand'), 0) <= GERAET_KANAL_MAX_S or NUR_GEWOLLT_STILL.match(js(k.get('status')))):   # NUR_GEWOLLT_V1
            continue
        if not isinstance(k, dict):
            if g.get('kanal_grund') == 'fehlt' and seit is None and geraet_neu(L, 'evcc_' + sw):
                continue
            x = ('weg', '')
        elif not -60 <= L.jetzt - ts(k.get('stand'), 0) <= GERAET_KANAL_MAX_S:
            x = ('weg', '')
        elif js(k.get('status')).startswith('BEENDET') and seit and (v.get('art') in ('weg', 'stumm') or isinstance(v.get('grund'), str)):
            x = (v['art'], '') if v.get('art') in ('weg', 'stumm') else ('fehler', v['grund'])   # die App startet neu: das sagt nichts, es bleibt, wie es war (der Kanal ist nach fuenf Minuten alt)
        elif not js(k.get('status')).startswith(('FEHLER', 'STOPP: keine steuerbare Batterie')) and not (EVCC_KANAL_STOPP and re.match('STOPP: (?!TEST)', js(k.get('status')))):
            gut = min(_eingang_zahl(v.get('gut')) or L.jetzt, L.jetzt)
            if not (seit and v.get('grund') == EVCC_KANAL_WORTE[0][1] and js(k.get('status')).startswith('OK') and (L.jetzt - gut) / 60 < EVCC_KANAL_GUT_MIN):
                continue
            x = ('fehler', v['grund'], gut)   # EVCC_KANAL_STOPP_V1: der neue Versuch zaehlt erst, wenn er haelt
        elif EVCC_KANAL_STUMM.match(js(k.get('status'))):
            x = ('stumm', '')
        else:
            t = re.sub(r'^(FEHLER|STOPP):? *(Geraet nicht lesbar: |zweiter Schreiber: )?(RuntimeError: )?', '', js(k.get('status')))
            t = re.sub(r' (\(battery.devices.*|-- nichts geschrieben|-- stellt nicht( mehr)?)$', '', t)
            x = ('fehler', next((w for m, w in EVCC_KANAL_WORTE if EVCC_KANAL_STOPP and re.search(m, t)), t)[:100])
            if seit and isinstance(v.get('grund'), str) and x[1] != v['grund']:   # schon gemeldet: der Text bleibt, bis der Treiber eine Weile am Stueck dieselbe andere Ursache nennt
                n = v.get('neu') if isinstance(v.get('neu'), dict) and v['neu'].get('grund') == x[1] else {}
                ab = min(_eingang_zahl(n.get('ab')) or L.jetzt, L.jetzt)
                if (L.jetzt - ab) / 60 < EVCC_KANAL_NEU_MIN:
                    x = ('fehler', v['grund'], None, {'grund': x[1], 'ab': ab})
        out[sw] = (x[0], seit or L.jetzt, x[1]) + x[2:]
    L._c[EVCC_KANAL_MERKER] = out
    return out


def evcc_kanal_merker(L):   # EVCC_KANAL_V1
    """der Merker des Stands: seit wann, der Grund sobald gemeldet, seit wann es wieder gut aussieht"""
    return {x: dict({'seit': v[1]}, **({'grund': v[2]} if v[0] == 'fehler' and (L.jetzt - v[1]) / 60 >= EVCC_KANAL_MIN else {'art': v[0]} if v[0] != 'fehler' else {}), **({'gut': v[3]} if v[3:] and v[3] else {}), **({'neu': v[4]} if v[4:] else {}))
            for x, v in evcc_kanal_stand(L).items()}


def evcc_kanal_texte(L):   # EVCC_KANAL_V1
    """-> [(Text, [Stellwege])]: eine Ursache, eine Meldung. Laeuft auch der Treiber der anderen Geraete nicht, sagt das deren Meldung"""
    if not EVCC_KANAL:
        return []
    S_, out = evcc_kanal_stand(L), []
    reif = lambda n: (L.jetzt - min(S_[x][1] for x in n)) / 60 >= EVCC_KANAL_MIN
    satz = lambda n: ' und '.join([', '.join(n[:-1]), n[-1]] if n[1:] else n) + (' folgen' if n[1:] else ' folgt') + ' dem Plan nicht'
    A = [g['stellweg'] for g in L.extra.get('evcc_kanaele') or []]
    stumm, weg = [x for x in A if x in S_ and S_[x][0] == 'stumm'], [x for x in A if x in S_ and S_[x][0] == 'weg']
    if stumm and reif(stumm):
        N = stumm if any(x not in S_ for x in A) else [x for x in A if S_[x][0] != 'fehler']
        if N != ['evcc_rahmen']:
            out.append(('evcc antwortet nicht seit ' + _eingang_uhr(min(S_[x][1] for x in stumm)) + ' -- ' + satz([EVCC_KANAL_NAMEN[x] for x in N]) + ', bitte evcc pruefen', N))
        elif not (_eingang_an(L) and eingang_stand(L)['evcc_tot']) and (L.jetzt - S_[N[0]][1]) / 60 > S['ausfall_max_min']:   # nur das Auto haengt daran: das sagt eingang_tot
            out.append(('evcc antwortet nicht seit ' + _eingang_uhr(S_[N[0]][1]) + ' -- ' + satz([EVCC_KANAL_NAMEN[N[0]]]) + ', bitte evcc pruefen', N))
        weg = [x for x in weg if x not in N]
    ha = [g.get('kanal') for g in L.extra.get('geraete') or []]
    if weg and reif(weg) and not any(isinstance(k, dict) and L.jetzt - ts(k.get('stand'), 0) > GERAET_KANAL_MAX_S for k in ha):
        out.append((satz([EVCC_KANAL_NAMEN[x] for x in weg]) + ' seit ' + _eingang_uhr(min(S_[x][1] for x in weg)) + ' -- ' +
                    ('die Adresse von evcc fehlt in der App' if getattr(L, 'evcc_da', True) is False else 'die App erreicht die Steuerung ueber evcc nicht, bitte die App neu starten'), weg))
    try:
        hut = ' '.join(r_evcc_hut(L))
    except Exception:   # noqa: BLE001 -- dort gibt es diesen Zeugen nicht
        hut = ''
    for x in A:
        if x in S_ and S_[x][0] == 'fehler' and reif([x]) and not (hut and x != 'sg_ready' and any(S_[x][2] == w for _m, w in EVCC_KANAL_WORTE[2:]) and (S_[x][2] != EVCC_KANAL_WORTE[2][1] or 'Optimierer' in hut)):   # das sagt schon evcc_hut
            out.append((satz([EVCC_KANAL_NAMEN[x]]) + ' seit ' + _eingang_uhr(S_[x][1]) + ' -- ueber evcc: ' + S_[x][2], [x]))
    return out


def geraet_fuehler(k):   # FUEHLER_FEHLT_V1
    """Kanal k (dict) -> True, wenn der Treiber zu einem Kontakt keine Temperatur lesen konnte (teile.temperatur: Text statt Werte)"""
    t = (k.get('teile') or {}).get('temperatur') if isinstance(k.get('teile'), dict) else None
    return isinstance(t, dict) and any(isinstance(x, str) for x in t.values())


def geraet_fuehler_merker(L):   # FUEHLER_FEHLT_V1
    """der Merker des Stands: {id: iso} seit wann die Temperatur eines Geraets fehlt (Vortakt bleibt, neu = jetzt); sonst weg"""
    alt = L.vorher.get(GERAET_FUEHLER_MERKER) if isinstance(L.vorher.get(GERAET_FUEHLER_MERKER), dict) else {}
    return dict((js(g.get('id')), alt.get(js(g.get('id'))) if ts(alt.get(js(g.get('id'))), 0) > 0 else iso(L.jetzt))
                for g in L.extra.get('geraete') or [] if isinstance(g.get('kanal'), dict) and geraet_fuehler(g['kanal']))


def geraet_niemand_merker(L):   # NIEMAND_STELLT_V1
    """der Merker des Stands: {id: iso} seit wann niemand das Geraet stellt (Vortakt bleibt, neu = jetzt); sonst weg"""
    alt = L.vorher.get(GERAET_NIEMAND_MERKER) if isinstance(L.vorher.get(GERAET_NIEMAND_MERKER), dict) else {}
    neu = {}
    for g in L.extra.get('geraete') or []:
        if geraet_niemand(g, L.jetzt) and not geraet_ruht(L, g):
            i = js(g.get('id'))
            neu[i] = alt.get(i) if ts(alt.get(i), 0) > 0 else iso(L.jetzt)
    return neu


def geraet_meldung_merker(L):   # GERAET_MELDUNG_V1
    """der Merker des Stands: {id: {um, seit}} der zuletzt gesehenen Meldung je Geraet (neu: seit = jetzt); ohne Meldung weg"""
    alt = L.vorher.get(GERAET_MELDUNG_MERKER) if isinstance(L.vorher.get(GERAET_MELDUNG_MERKER), dict) else {}
    neu = {}
    for g in L.extra.get('geraete') or []:
        _t, e = geraet_meldung_lage(g, alt, L.jetzt)
        if e is not None:
            neu[js(g.get('id'))] = e
    return neu


def geraet_formel_merker(L):   # FORMEL_ZEUGE_V1
    """der Merker des Stands: {id: {teil: iso}} seit wann Formel und Vorlage auseinanderliegen (Vortakt bleibt, neu = jetzt); gleich: weg"""
    alt = L.vorher.get(GERAET_FORMEL_MERKER) if isinstance(L.vorher.get(GERAET_FORMEL_MERKER), dict) else {}
    neu = {}
    for g in L.extra.get('geraete') or []:
        k = g.get('kanal')
        t = ts(k.get('stand'), 0) if isinstance(k, dict) else 0
        if not (0 < t and L.jetzt - t <= GERAET_KANAL_MAX_S):   # FORMEL_ZEUGE_V1: nur bei frischem Kanal
            continue
        i = js(g.get('id'))
        a_ = alt.get(i) if isinstance(alt.get(i), dict) else {}
        n_ = {teil: (a_.get(teil) if ts(a_.get(teil), 0) > 0 else iso(L.jetzt)) for teil, a, v in formel_paare(g, L) if a != v}
        if n_:
            neu[i] = n_
    return neu


def geraet_zeuge_merker(L):   # GERAET_ZEUGE_V1
    """der Merker des Stands: {id: iso} seit wann der Zeuge des Geraets abweicht (Vortakt bleibt, neu = jetzt); gleich/kein Zeuge: weg"""
    alt = L.vorher.get(GERAET_MERKER) if isinstance(L.vorher.get(GERAET_MERKER), dict) else {}
    neu = {}
    for g in L.extra.get('geraete') or []:
        k = g.get('kanal')
        z = k.get('zeuge') if isinstance(k, dict) else None
        if isinstance(z, dict) and z.get('gleich') is False:
            i = js(g.get('id'))
            neu[i] = alt.get(i) if ts(alt.get(i), 0) > 0 else iso(L.jetzt)
    return neu


EINRICHTUNG_GILT = True   # EINRICHTUNG_GILT_V1 (P1-B47); Rueckweg: sed -i 's/^EINRICHTUNG_GILT = True/EINRICHTUNG_GILT = False/' motor/waechter.py


def einrichtung_lage(ad):
    """EINRICHTUNG_GILT_V1: Standort-Ordner -> None (es gibt keine Aenderungen aus der Oberflaeche, oder sie gelten), sonst {grund: Text, unlesbar: bool, geraete: {id: Name}}.
    Gemessen wie der Motor (standort_lage_zustand): anlage.json traegt das md5 von anlage_app.json. Der Grund kommt aus standort_lage.json (start.py). Wirft nie."""
    try:
        op = os.path.join(ad, 'anlage_app.json')
        if not os.path.lexists(op):
            return None
        out, md = {'grund': '', 'unlesbar': True, 'geraete': {}}, None
        try:
            with open(op, 'rb') as f:
                b = f.read(256 * 1024 + 1)
            md = hashlib.md5(b).hexdigest()[:8]
            ov = json.loads(b.decode('utf-8'))
            if isinstance(ov, dict) and not os.path.islink(op) and len(b) <= 256 * 1024:
                out['unlesbar'] = False
                for d in ov.get('dinge_dazu') or [] if ist_liste(ov.get('dinge_dazu')) else []:
                    if isinstance(d, dict) and isinstance(d.get('id'), str) and isinstance(d.get('geraet'), dict):
                        out['geraete'][d['id']] = next((n for n in (d['geraet'].get('name'), d.get('text')) if isinstance(n, str) and n.strip()), d['id'])
        except (OSError, ValueError):
            pass
        try:
            with open(os.path.join(ad, 'anlage.json'), 'rb') as f:
                ao = json.loads(f.read().decode('utf-8')).get('app_overlay')
        except (OSError, ValueError, AttributeError):
            return None   # ganz ohne Standort meldet das jemand anders
        if md is not None and isinstance(ao, dict) and ao.get('md5') == md:
            return None
        try:
            with open(os.path.join(ad, 'standort_lage.json'), 'rb') as f:
                l_ = json.loads(f.read().decode('utf-8'))
            if isinstance(l_, dict) and l_.get('md5') == md and isinstance(l_.get('grund'), str):
                out['grund'] = l_['grund'].strip()
        except (OSError, ValueError):
            pass
        return out
    except Exception:   # noqa: BLE001
        return None


@regel('einrichtung_gilt', r'^Spaetere Aenderungen an der Einrichtung gelten nicht')
def r_einrichtung_gilt(L):   # EINRICHTUNG_GILT_V1
    """Passen die Aenderungen aus "Geraet hinzufuegen" und "Konfigurieren" beim Start nicht mehr (Datei beschaedigt, eine neue Fassung prueft strenger), laeuft die App ohne sie weiter:
    alle Geraete von dort stehen, und bisher sagte es nur ein Attribut."""
    x = L.extra.get('einrichtung')
    if not EINRICHTUNG_GILT or not isinstance(x, dict):
        return []
    t = 'Spaetere Aenderungen an der Einrichtung gelten nicht' + (', die Geraete von dort steuert niemand' if x['geraete'] else '')
    if x['unlesbar']:
        return [t + ' -- die Datei ist beschaedigt, bitte die App aus einer Sicherung von Home Assistant wiederherstellen']
    wer = [n for i, n in x['geraete'].items() if re.search(r'(?<![\w-])' + re.escape(i) + r'(?![\w-])', x['grund'])]
    if wer:
        return [t + ' -- es passt nicht: ' + ', '.join(n[:22] for n in wer[:2]) + '. Bitte bei Konfigurieren, Geraete entfernen und neu hinzufuegen']
    return [t + ' -- bitte die App neu starten. Der Grund: ' + (re.sub(r'^neuer Befund am Standort mit Overlay: ', '', x['grund'])[:80] or 'unbekannt')]


GERAET_REGEL = ('geraet_zeuge', r_geraet_zeuge, (r'^Geraetekanal ', r'^Geraetezeuge ', r'^Niemand stellt ', r'^Geraetemeldung ', r'^Geraeteformel ', r'^Temperatur fehlt: ',
                                                  r'^evcc antwortet nicht seit .* dem Plan nicht', r'^(Waermepumpe|Hausakku|Autoladen).* dem Plan nicht seit '))   # NIEMAND_STELLT_V1: dritte Ursache; V7: Meldung, Formel


def geraete_regel(an):   # GERAET_ZEUGE_V1
    """die Regel in die Liste (an) bzw. heraus -- je Lauf nach den Geraeten des Standorts; ohne Geraete bleibt REGELN wie V5"""
    drin = any(r_[0] == GERAET_REGEL[0] for r_ in REGELN)
    if an and not drin:
        REGELN.append(GERAET_REGEL)
    elif not an and drin:
        REGELN[:] = [r_ for r_ in REGELN if r_[0] != GERAET_REGEL[0]]
    drin = any(r_[0] == TEST_REGEL[0] for r_ in REGELN)   # TEST_FRIST_V1: mit den Geraeten auch die Frist ihres Schalt-Tests
    if an and TEST_FRIST and not drin:
        REGELN.append(TEST_REGEL)
    elif not (an and TEST_FRIST) and drin:
        REGELN[:] = [r_ for r_ in REGELN if r_[0] != TEST_REGEL[0]]


# ---- TEST_FRIST_V1 (WAECHTER_V13, Paket 20b P2b): die App erneuert den Schalt-Test eines scharfen Geraets ab Tag 21 selbst (Motor V21
# ERNEUERN_APP_V1); ist der juengste bestandene Test aelter als TEST_FRIST_TAGE, ist das nicht gelungen -> Befund. Nicht scharf: nie. ----
TEST_FRIST = True   # Rueckweg: sed -i 's/^TEST_FRIST = True/TEST_FRIST = False/' motor/waechter.py
TEST_FASSUNG, TEST_TAGE, TEST_VOR_S = 'STELLWEG_TEST_V1', 30, 300   # derselbe Vertrag wie motor.py test_bestanden/_test_best (Selbsttest vergleicht)
TEST_FRIST_TAGE = 28
TEST_FRIST_EVCC = True   # TEST_FRIST_EVCC_V1 (Paket 49): auch der Schalt-Test dessen, was ueber evcc laeuft. Rueckweg: sed -i 's/^TEST_FRIST_EVCC = True/TEST_FRIST_EVCC = False/' motor/waechter.py
TEST_MAX_BYTES = 4 * 64 * 1024   # wie motor.py SCHUTZ_MAX_BYTES * 4


def test_jung(home, stellweg, steller, jetzt, tage=TEST_TAGE):   # TEST_FRIST_V1: wie motor.py _test_best -> mtime des juengsten bestandenen Tests oder None. Wirft nie.
    import glob
    best = None
    for q in sorted(glob.glob(os.path.join(home, 'einrichtung', 'stellweg_test', '*.json'))):
        try:
            if os.path.islink(q) or not os.path.isfile(q):
                continue
            mt = os.stat(q).st_mtime
            with open(q, 'rb') as f:
                B = json.loads(f.read(TEST_MAX_BYTES).decode('utf-8'))
        except (OSError, ValueError):
            continue
        if (isinstance(B, dict) and B.get('fassung') == TEST_FASSUNG and B.get('ergebnis') == 'bestanden' and B.get('stellweg') == stellweg
                and isinstance(steller, str) and B.get('steller') == steller and -TEST_VOR_S <= jetzt - mt <= tage * 86400):
            if best is None or mt > best:
                best = mt
    return best


def evcc_frist_lesen(katalog, home, jetzt):   # TEST_FRIST_EVCC_V1
    """-> [{name, stellweg, scharf, test_mtime}] der Stellwege ueber evcc, die schon einmal einen Schalt-Test bestanden haben und eingeschaltet sind. Laeuft er ab, stellt die App dort
    nichts mehr (nur noch Schatten); vorher sagte das niemand, weil sie nicht unter den Geraeten mit Steller ha_profil stehen. Nie getestet = nie eingeschaltet: still. Wirft nie."""
    out = []
    if not (TEST_FRIST and TEST_FRIST_EVCC) or katalog is None or os.environ.get('ES_EVCC') == 'nein':
        return out
    try:
        home = home or heim()
        gesperrt, S_ = katalog.A.nicht_scharf() or {}, {}
        try:
            with open(os.path.join(home, 'motor', SCHARF_DATEI), encoding='utf-8') as f:
                S_ = json.load(f).get('stellwege') or {}
        except (OSError, ValueError, AttributeError):
            pass
        for sw in EVCC_KANAL_NAMEN:
            st = 'eigen' if sw == 'evcc_rahmen' else 'evcc'
            try:
                if katalog.A.stellweg(sw).get('steller') != st or sw in gesperrt:
                    continue
            except Exception:   # noqa: BLE001 -- diesen Stellweg gibt es hier nicht
                continue
            e = S_.get(sw)
            an = isinstance(e, dict) and e.get('scharf') is True or e is None and sw != 'hausakku'   # der Hausakku geht nur von Hand an (AKKU_EVCC_APP_V1), die anderen mit dem Test
            if an and test_jung(home, sw, st, jetzt, 3650) is not None:
                out.append({'name': EVCC_KANAL_NAMEN[sw], 'stellweg': sw, 'scharf': True, 'test_mtime': test_jung(home, sw, st, jetzt)})
    except Exception:   # noqa: BLE001 -- im Zweifel still wie bisher
        return []
    return out


def r_test_frist(L):   # TEST_FRIST_V1
    """je scharfem Geraet (L.extra['geraete'], Feld test_mtime): kein bestandener Test in TEST_TAGE oder juenger als TEST_FRIST_TAGE nicht -> Befund"""
    G = L.extra.get('geraete')
    E = L.extra.get('evcc_frist') or []   # TEST_FRIST_EVCC_V1
    if not isinstance(G, list) and not E:
        raise NichtDa('keine Geraete gelesen')
    G = (G if isinstance(G, list) else []) + E
    out = []
    for g in G:
        if not isinstance(g, dict) or g.get('scharf') is not True or 'test_mtime' not in g:
            continue
        m, nm = g.get('test_mtime'), js(g.get('name'))
        if not isnum(m):
            out.append('Schalt-Test von ' + nm + ' abgelaufen (kein bestandener in ' + str(TEST_TAGE) + ' Tagen) -- Test in der Integration neu starten')
        elif (L.jetzt - m) / 86400 > TEST_FRIST_TAGE:
            ab = dt.datetime.fromtimestamp(m + TEST_TAGE * 86400).strftime('%d.%m. %H:%M')
            out.append('Schalt-Test von ' + nm + ' endet am ' + ab + ' -- die App hat ihn nicht erneuert; Test in der Integration neu starten')
    return out


TEST_REGEL = ('test_frist', r_test_frist, (r'^Schalt-Test von ',))


def geraete_lesen(katalog, home):   # GERAET_ZEUGE_V1
    """-> [{id, name, stellweg, kanal, kanal_grund}] fuer die Geraete mit Steller ha_profil, oder None (keine solchen / Standort nicht lesbar).
    Kanal im Steller-Heim (MOTOR_STELLER_HOME, absolut; sonst home). Wirft nie."""
    if not GERAET_ZEUGE or katalog is None:
        return None
    try:
        oben = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        if oben not in sys.path:
            sys.path.insert(0, oben)
        from basis import geraete_tabelle as GT
        A = katalog.A
        T = GT.tabelle(A.ordner(), A)
    except Exception:
        return None
    sh = os.environ.get('MOTOR_STELLER_HOME') or ''
    sh = sh if os.path.isabs(sh) else home
    out = []
    for e in T.get('geraete') or []:
        if e.get('steller') != GT.STELLER_APP or not e.get('stellweg'):   # Steller ha_profil (auch ein vom Standort gesperrtes: dann ohne Kanal)
            continue
        k, g = GT.kanal_lesen(sh, e['stellweg']) if e.get('app') else (None, 'Standort sperrt das Geraet: %s' % (e.get('grund') or '-')[:80])
        out.append({'id': e['id'], 'name': e['name'], 'stellweg': e['stellweg'], 'kanal': k, 'kanal_grund': g,
                    'ha_regel': [a_ for a_ in (e.get('ha_regel') or []) if isinstance(a_, str)],   # UMSCHALT_STAND_V1
                    'scharf': bool(e.get('app')) and scharf_eintrag(home, e['stellweg']), 'eigen': eigen_steht(sh, e['stellweg'], home or heim())})   # NUR_GEWOLLT_V1
        if TEST_FRIST and out[-1]['scharf']:   # TEST_FRIST_V1: der juengste bestandene Schalt-Test (nur fuer scharfe Geraete gelesen)
            out[-1]['test_mtime'] = test_jung(home, e['stellweg'], GT.STELLER_APP, time.time())
        if LADESCHALTER_KANAL:   # WAECHTER_V10 LADESCHALTER_KANAL_V1: der Ladeschalter eines Speichers (ziel.speicher, genau ein Kontakt switch.*)
            try:
                gb_ = A.geraet(e['id']); kk_ = ((gb_.get('schalten') or {}).get('kontakte') or [])
                if (gb_.get('ziel') or {}).get('speicher') and len(kk_) == 1 and str(kk_[0].get('entity') or '').startswith('switch.'):
                    out[-1]['ladeschalter'] = {'kontakt': kk_[0]['entity'], 'ablauf_s': (gb_.get('schutz') or {}).get('ablauf_s'), 'speicher': gb_['ziel']['speicher']}
            except Exception:   # noqa: BLE001 -- ohne Block kein Ladeschalter
                pass
        if GERAET_FOLGE:   # FORMEL_ZEUGE_V1: die Vorlagen-Sensoren des stillen Zeugen aus geraet.ziel.e (nur die Schluessel zeuge_*)
            try:
                ze = ((A.geraet(e['id']).get('ziel') or {}).get('e') or {})
                zg = {t_[2]: ze[t_[2]] for t_ in FORMEL_TEILE if isinstance(ze.get(t_[2]), str)}
            except Exception:   # noqa: BLE001 -- ohne Zeugen kein Vergleich
                zg = {}
            if zg:
                out[-1]['zeugen'] = zg
    return out or None


def rahmen_steht(katalog, home, k, jetzt):   # RAHMEN_WARTET_V1
    """-> True, wenn der Rahmen fuers Autoladen eingeschaltet und geprueft ist, der Treiber aber seit ueber einer Stunde nicht mehr laeuft (Kanal fehlt oder ist alt). Laeuft er im
    Schatten, ist das gewollt (Schalter der App, Angaben zum Haus) und keine Meldung. Wirft nie."""
    try:
        if not RAHMEN_WARTET or isinstance(k, dict) and jetzt - ts(k.get('stand'), 0) <= RAHMEN_WARTET_S:
            return False
        ort = os.path.join(home or heim(), 'motor')
        if os.path.lexists(os.path.join(ort, 'not_aus.json')) or 'evcc_rahmen' in (katalog.A.nicht_scharf() or {}):
            return False
        seit, p = test_jung(home or heim(), 'evcc_rahmen', 'eigen', jetzt), os.path.join(ort, SCHARF_DATEI)
        if seit is None:
            return False
        if os.path.exists(p):
            with open(p, encoding='utf-8') as f:
                d = json.load(f)
            e = d['stellwege'].get('evcc_rahmen')
            if d.get('fassung') != 'SCHARF_V1' or e is not None and e.get('scharf') is not True:
                return False
            seit = max(seit, os.path.getmtime(p))
        return jetzt - seit > RAHMEN_WARTET_S
    except Exception:   # noqa: BLE001 -- im Zweifel still wie bisher
        return False


def evcc_an(katalog, home):   # NUR_GEWOLLT_V1
    """-> {Stellweg ueber evcc, den die App stellen soll}: der Nutzer hat ihn eingeschaltet, oder (Waermepumpe, Autoladen) ohne Eintrag nach dem ersten bestandenen Schalt-Test. None: nicht lesbar"""
    try:
        home, S_ = home or heim(), {}
        gesperrt, p = katalog.A.nicht_scharf() or {}, os.path.join(home, 'motor', SCHARF_DATEI)
        if os.path.lexists(p):
            with open(p, encoding='utf-8') as f:
                S_ = dict(json.load(f)['stellwege'])
        return {sw for sw in EVCC_KANAL_NAMEN if sw not in gesperrt and
                (S_[sw].get('scharf') is True if S_.get(sw) else sw != 'hausakku' and test_jung(home, sw, 'eigen' if sw == 'evcc_rahmen' else 'evcc', time.time(), 3650) is not None)}
    except Exception:   # noqa: BLE001 -- im Zweifel melden wie bisher
        return None


def evcc_kanaele_lesen(katalog, home):   # EVCC_KANAL_V1
    """-> [{stellweg, kanal, kanal_grund, scharf (NUR_GEWOLLT_V1; None: unbekannt)}] der Stellwege, die an diesem Haus ueber evcc laufen (Waermepumpe und Hausakku mit Steller evcc, der Rahmen nur, solange er scharf laeuft oder laufen muesste).
    Wirft nie."""
    out = []
    if not EVCC_KANAL or katalog is None:
        return out
    try:
        oben = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        if oben not in sys.path:
            sys.path.insert(0, oben)
        from basis import geraete_tabelle as GT
        sh = os.environ.get('MOTOR_STELLER_HOME') or ''
        sh = sh if os.path.isabs(sh) else home
        an = evcc_an(katalog, home)
        for sw in EVCC_KANAL_NAMEN:
            try:
                w = katalog.A.stellweg(sw).get('steller')
            except Exception:   # noqa: BLE001 -- diesen Stellweg gibt es hier nicht
                continue
            if w != ('eigen' if sw == 'evcc_rahmen' else 'evcc'):
                continue
            k, g = GT.kanal_lesen(sh, sw)
            if sw != 'evcc_rahmen' or isinstance(k, dict) and k.get('betrieb') == 'scharf' and os.environ.get('ES_EVCC') != 'nein' or rahmen_steht(katalog, home, k, time.time()):
                out.append({'stellweg': sw, 'kanal': k, 'kanal_grund': g, 'scharf': None if an is None else sw in an or sw == 'evcc_rahmen', 'eigen': eigen_steht(sh, sw)})
    except Exception:   # noqa: BLE001 -- ohne lesbaren Standort wie bisher
        return []
    return out


@regel('motor_schweigt', r'^Motor antwortet nicht seit ', r'^Die App antwortet nicht seit ', '<T:motor_schweigt>')
def r_motor_schweigt(L):   # SYSCHECK_V71 SCHUTZ_AUSSEN_V1 -- der Text; der Filter auf die uebrigen Befunde steht in rechne()
    s = L.z(L.n('motor_schweigt'))
    if not (S['motor_schweigt_v1'] and s is not None and s.state == 'on'):
        return []
    t = s.attributes.get('text')
    if isinstance(t, str) and len(t) > 0:
        return [t[:220]]
    sz = ts(s.attributes.get('seit'), 0)
    return [('Motor antwortet nicht seit ' + (tsc(sz, '%H:%M') if sz > 0 else '?'))[:220]]


V71_FILTER = re.compile(r'^(Kein Plan: |LXC |Waermeplan still|Waermeplan ohne Zeitstempel|Deckel-Zeuge seit |Die Vorgabe aus dem Plan kommt nicht an|Vorgabe aus dem Plan: )|.*: ob die Vorgabe aus dem Plan befolgt wird')

# ---- nicht portiert: seit WAECHTER_V3 nichts mehr (B und C sind Regeln oben). Die Liste bleibt fuer zuordnen() und fuer Lesende der Datei. ----
NICHT_PORTIERT = []

# ---- Hinweise (WAECHTER_V3): wie die Regeln, eigene Liste in YAML-Reihenfolge; im Anlauf schweigen alle (SYSCHECK_V39) ----
HINWEISE = []


def hinweis(schluessel, *muster):
    def deko(f):
        HINWEISE.append((schluessel, f, muster))
        return f
    return deko

# ---- HINWEISE TEIL ----


# ---- HINWEISE (Teil, WAECHTER_V3 S8 Teil 2a): die Variable hinweise des YAML (SYSTEMCHECK_V72, Zeilen 'ns.h') Regel fuer Regel ----
# Schnittstelle (steht in waechter.py): HINWEISE = [], hinweis(schluessel, *muster) wie regel(); rechne_hinweise(L) macht Fehlerfang und
# die Anlauf-Sperre (SYSCHECK_V39: v39am > anlauf_min, sonst keine Hinweise). Reihenfolge der Dekoratoren = Folge im YAML.
# Vortakt: nur h_kurzlauf braucht ihn -- L.vorher.get('letzter_start') (Attribut letzter_start des Systemcheck-Sensors). Befunde des Takts: keiner.
# Neue Namen der Standort-Tabelle: netz_saldo, heizkreis_zeuge, urlaub_hand (Werte in namen_neu.json, nie im Code), neuer Text-Baustein
# eta_schieber_klammer; dazu die Schluessel der Gruppe B wp_letzter_verdichterlauf, wp_letzte_sitzung. Muster: Platzhalter wie REGELN, dazu
# <H:REF> = der ganze Text des Attributs hinweis von REF (der Kern schreibt ihn frei) -- aufgeloest von muster_h_aufloesen().
# Was in BASIS fehlt, damit die gesunde Lage still ist: BASIS_H, eingemischt mit basis_mit_h(BASIS) (DEL nimmt ein Attribut weg).

S_NEU = {'wetter_hinweis_h': 12, 'voraus_max_min': 60, 'modell_max_std': 26, 'kurzlauf_min': 30, 'kurzlauf_start_s': 600, 'evcc_max_min': 15,
         'evcc_karenz_min': 45, 'zeuge_unknown_min': 35}


def _vorher(L, k):
    v = getattr(L, 'vorher', None)
    return v.get(k) if isinstance(v, dict) else None


def _ist_liste_jinja(x):
    """Jinja: x is iterable and x is not string (Mapping zaehlt als iterierbar)"""
    return isinstance(x, (list, tuple, dict))


def _heute_um(L, hhmm):
    h = dt.datetime.fromtimestamp(L.jetzt).astimezone()
    return h.replace(hour=int(hhmm[:2]), minute=int(hhmm[3:5]), second=0, microsecond=0).timestamp()


GERAET_HAND_AUS_MIN = 30   # HAND_AUS_V1: so lange aus gilt nicht als Pause


@hinweis('h_hand_aus', r'^.* steht auf aus seit .*, das war nicht die App ')
def h_hand_aus(L):   # HAND_AUS_V1 (P1-B33): ein Mensch hat die Waermepumpe selbst ausgeschaltet; die App schaltet sie nicht ein, sagt aber, warum es kalt wird (Kanal: am_geraet_aus, basis/wp_ha.py)
    out = []
    for g in L.extra.get('geraete') or []:
        k = g.get('kanal') if isinstance(g, dict) else None
        if not isinstance(k, dict) or L.jetzt - ts(k.get('stand'), 0) > GERAET_KANAL_MAX_S:   # alt oder weg: das sagt r_geraet_zeuge
            continue
        t = ts(k.get('am_geraet_aus'), 0)
        if t > 0 and L.jetzt - t >= GERAET_HAND_AUS_MIN * 60:
            out.append(js(g.get('name'))[:60] + ' steht auf aus seit ' + tsc(t, '%d.%m. %H:%M') + ', das war nicht die App -- sie kann damit nicht heizen und schaltet nicht selbst wieder ein')
    return out


@hinweis('h_erster_plan', r'^Der erste Plan wird gerade gerechnet', r'^Noch kein Plan: ')
def h_erster_plan(L):   # FREMD_KLAR_V1
    if _erster_plan(L):
        return ['Der erste Plan wird gerade gerechnet, meist dauert das wenige Minuten']
    pl = L.extra.get('plan_lage')
    if pl and pl[1] == 'start' and _eingang_an(L) and _kein_plan(L) and not kein_plan_text(L):   # PLAN_START_V1: die App laeuft erst kurz -- kein Befund, aber 'alles in Ordnung' stimmt ohne Plan auch nicht
        return ['Noch kein Plan: ' + pl[0]]
    return []


@hinweis('h_ww_fuehler', r'^Warmwasser-Fuehler \(Ohmpilot\) laenger als 60 min unlesbar', r'^Das Warmwasser hat keinen Temperaturfuehler', r'^Der Temperaturfuehler im Warmwasser liefert ')
def h_ww_fuehler(L):   # SYSCHECK_V58 EINGANG_LETZT_V1
    e = L.a(L.n('aus.verteiler'), 'eingang_ersatz')
    if not L.u55kein() and isinstance(e, str) and 'WW-Fuehler unlesbar' in e:
        if _fremd(L):   # FREMD_KLAR_V1
            return [('Das Warmwasser hat keinen Temperaturfuehler, bitte unter Konfigurieren eintragen' if 'nicht zugeordnet' in e else
                     'Der Temperaturfuehler im Warmwasser liefert seit ueber einer Stunde keinen Wert')
                    + (' -- so lange schaetzt die App die Temperatur aus dem Pufferspeicher' if 'aus dem Puffer geschaetzt' in e else ' -- so lange heizt der Plan es nur mit uebrigem Solarstrom')]
        return ['Warmwasser-Fuehler (Ohmpilot) laenger als 60 min unlesbar -- der Plan nimmt das Warmwasser als voll an (Heizstab nur fuer den Abfluss)']
    return []


TEIL_FEHLT_MIN = 20   # TEIL_FEHLT_V1: ein einzelner Lauf sagt nichts, zwei in Folge schon


@hinweis('h_teil_fehlt', r'^Der Plan rechnet seit ')
def h_teil_fehlt(L):   # TEIL_FEHLT_V1: ein Programmfehler in einem Teil des Plans kostet nur diesen Teil (verteiler teil()); wer die fehlende Vorgabe schon als Stoerung liest, liest es nicht zweimal
    F = L.a(L.n('aus.verteiler'), 'teile_fehl')
    if L.u55kein() or not isinstance(F, list):
        return []
    weg, t = set(vorgabe_fehlt_stand(L)), {}
    for x in F:
        s = ts(x.get('seit'), 0) if isinstance(x, dict) and isinstance(x.get('text'), str) else 0
        if s > 0 and (L.jetzt - s) / 60 >= TEIL_FEHLT_MIN and not weg & set(x.get('stellwege') or []):
            t[x['text']] = min(s, t.get(x['text'], s))
    if not t:
        return []
    o, s = sorted(t), min(t.values())
    return ['Der Plan rechnet seit ' + tsc(s, '%d.%m. %H:%M') + ' ohne ' + (', '.join(o[:-1]) + ' und ' if o[1:] else '') + o[-1] + ' -- in diesem Teil des Programms steckt ein Fehler, der Rest laeuft normal weiter']


@hinweis('h_wetter', r'^Wetterdienst seit ')
def h_wetter(L):   # SYSCHECK_V55 WETTER_SPEICHER_V1
    e = L.n('aus.waermeplan_48h')
    s = L.a(e, 'wetter_stand')
    if L.a(e, 'wetter_quelle') == 'Speicher' and s is not None and ts(s, 0) > 0 and (L.jetzt - ts(s, 0)) / 3600 >= S['wetter_hinweis_h']:
        r = ts(L.a(e, 'wetter_reicht_bis'), 0)
        return ['Wetterdienst seit ' + tsc(ts(s, 0), '%d.%m. %H:%M') + ' nicht erreichbar -- der ' + ('Plan' if L.nur_wetter() else 'Waermeplan') + ' rechnet mit der gespeicherten Vorhersage'
                + ((', Vorrat bis ' + tsc(r, '%d.%m. %H:%M')) if r > 0 else '')]
    return []


@hinweis('h_wp_manager_aktiv', r'^<o:wp_manager_aktiv> ist ')
def h_wp_manager_aktiv(L):
    e = L.n('wp_manager_aktiv')
    w = L.s(e)
    return [obj(e) + ' ist ' + w + ' (Handpolitik)'] if w != 'on' else []


@hinweis('h_prognose_quelle', r'^Prognose-Quelle (heute|morgen): ')
def h_prognose_quelle(L):
    out = []
    for p, ref in (('heute', 'pv.prognose_rest_kwh'), ('morgen', 'pv.prognose_morgen_kwh')):
        q = L.a(L.n(ref), 'quelle')
        if q != 'open-meteo':
            out.append('Prognose-Quelle ' + p + ': ' + js(q))
    return out


@hinweis('h_wp_aufnahme', r'^<o:wp.aufnahme_w> geschaetzt: ')
def h_wp_aufnahme(L):
    e = L.n('wp.aufnahme_w')
    q = L.a(e, 'quelle')
    if q is not None and js(q).strip() == 'geschaetzt':
        return [obj(e) + ' geschaetzt: 3EM liefert nicht, Grundlast rechnet 1800 W']
    return []


@hinweis('h_aussen_quellen', r'^nur \S+ von 2 Aussenfuehlern ETA/ISG \(seit ')
def h_aussen_quellen(L):
    o = L.z(L.n('aussen_quellen'))
    if o is not None and o.state not in TOT and 1 <= ii(o.state, -1) < 2:
        return ['nur ' + o.state + ' von 2 Aussenfuehlern ETA/ISG (seit ' + js(L.min_seit(o.last_changed)) + ' min)']
    return []


@hinweis('h_tagesbedarf', r'^Tagesbedarf-Schatten: noch kein Lauf')
def h_tagesbedarf(L):
    o = L.z(L.n('tagesbedarf_dyn'))
    if o is not None and o.attributes.get('stand') is None:
        return ['Tagesbedarf-Schatten: noch kein Lauf (erster Trigger 00:00:30) -- kommt dieser Hinweis nach dem 03.09. wieder, sind die Attribute verloren']
    return []


@hinweis('h_text_leck', r'^Anzeige: Fachwort im Verteiler-Text ')
def h_text_leck(L):
    t = L.a(L.n('aus.verteiler'), 'text_leck')
    return ['Anzeige: Fachwort im Verteiler-Text (' + t + ')'] if (isinstance(t, str) and len(t) > 0) else []


@hinweis('h_3em', r'^3EM unlesbar: ')
def h_3em(L):
    e = L.n('wp.leistung_gemessen_w')
    w = L.s(e)
    if w in TOT:
        return ['3EM unlesbar: ' + obj(e) + ' = ' + w + ' (Shelly-Ausfall, Div. 146; die Dauer steht ab jetzt im Verlauf dieses Hinweises)']
    return []


@hinweis('h_kosten_zeuge', r'^Kosten-Zeuge: ')
def h_kosten_zeuge(L):   # SYSCHECK_V15
    k = L.a(L.n('netz_saldo'), 'status')
    if k is None:
        return ['Kosten-Zeuge: kein status -- Sensor tot oder Paket weg']
    if k != 'OK':
        return ['Kosten-Zeuge: ' + js(k)]
    return []


@hinweis('h_deckel_pausen', r'^deckel_politik heute \S+x pausiert')
def h_deckel_pausen(L):   # SYSCHECK_V15 (123)
    n = ii(L.s(L.n('aus.deckel_pausen_heute')), 0)
    return ['deckel_politik heute ' + js(n) + 'x pausiert (Handverstellung oder Adoption -- seit 04.09. ist 0 der SOLL-Wert)'] if n > 0 else []


@hinweis('h_kaelte_voraus', r'^Kaelte-Voraus')
def h_kaelte_voraus(L):   # SYSCHECK_V25
    kv = L.z(L.n('aus.kaelte_voraus'))
    if kv is None:
        return ['Kaelte-Voraus: Entity fehlt -- der Messkanal fuer Div. 207 sammelt nicht']
    out = []
    m = L.min_seit(kv.last_updated)
    if m > S['voraus_max_min']:
        out.append('Kaelte-Voraus still seit ' + js(m) + ' min (Grenze ' + js(S['voraus_max_min']) + ') -- Cron */20 laeuft nicht')
    if js(kv.attributes.get('betrieb')) != 'ok':
        out.append('Kaelte-Voraus: betrieb = ' + js(kv.attributes.get('betrieb')))
    if js(kv.attributes.get('fehler')) not in ('', 'None'):
        out.append('Kaelte-Voraus meldet: ' + js(kv.attributes.get('fehler')))
    v = kv.attributes.get('version')
    if v is None or 'KAELTE_VORAUS_V' not in js(v):
        out.append('Kaelte-Voraus: fremde Version ' + js(v) + ' (FAMILIE, 7.7)')
    return out


@hinweis('h_luefter_kreisfolge', r'^Luefter Kreisfolge: Entity fehlt')
def h_luefter_kreisfolge(L):
    return ['Luefter Kreisfolge: Entity fehlt -- Grund 2 ist nicht da (zurueckgebaut oder Paket weg); Grund 1 traegt weiter'] if L.z(L.n('luefter_kreisfolge')) is None else []


@hinweis('h_luefter_ueberschuss', r'^Luefter Ueberschuss: Entity fehlt')
def h_luefter_ueberschuss(L):
    return ['Luefter Ueberschuss: Entity fehlt -- Grund 3 ist nicht da (zurueckgebaut oder Paket weg); Grund 1 und 2 tragen weiter'] if L.z(L.n('luefter_ueberschuss')) is None else []


@hinweis('h_auto_deckel', r'^Auto-Deckel im Schatten ', r'^evcc-Quelle tot ')
def h_auto_deckel(L):   # SYSCHECK_V26
    m = L.z(L.n('aus.byd_manager_modus'))
    if m is None or m.state in TOT:
        return []
    out = []
    if m.attributes.get('auto_deckel_betrieb') == 'schatten':
        out.append('Auto-Deckel im Schatten (~/byd_manager/AUTO_DECKEL_OK fehlt) -- beim Laden sperrt F1 wie frueher')
    if m.attributes.get('evcc_tot') == True:   # noqa: E712 (wie Jinja: == true)
        out.append('evcc-Quelle tot (hof_charging / charge_power) -- der Manager rechnet, als lade ein Auto (Div. 191)')
    return out


@hinweis('h_regler_schatten', r'^Regler-Grenze im Schatten ')
def h_regler_schatten(L):   # SYSCHECK_V27
    m = L.z(L.n('aus.byd_manager_modus'))
    if m is not None and m.state not in TOT and m.attributes.get('regler_betrieb') == 'schatten':
        return ['Regler-Grenze im Schatten (~/byd_manager/ENTLADE_OK fehlt) -- der Akku entlaedt ungeregelt wie bisher']
    return []


@hinweis('h_verteiler', r'^Verteiler: fremde Version ', r'^Verteiler-Abweichungszaehler: ')
def h_verteiler(L):   # SYSCHECK_V29
    v = L.z(L.n('aus.verteiler'))
    if v is None:
        return []
    out = []
    x = v.attributes.get('version')
    if x is None or 'VERTEILER_V' not in js(x):
        out.append('Verteiler: fremde Version ' + js(x) + ' (FAMILIE, 7.7)')
    a = v.attributes.get('abw_status')
    if a is not None and not js(a).startswith('OK'):
        out.append('Verteiler-Abweichungszaehler: ' + js(a)[:160])
    return out


@hinweis('h_rechenpaket', r'^(Das Rechenpaket f\u00fcr den gemeinsamen Plan |Der gemeinsame Plan )')
def h_rechenpaket(L):   # RECHENPAKET_V1: ohne den Loeser (highspy) plant die App nach den einfachen Regeln weiter; das ist kein Befund, soll aber nicht still bleiben. Ein einzelner Rueckfall (Zeit, Hausregel) steht auf der Seite
    g = L.a(L.n('aus.verteiler'), 'gemeinsam')
    r = [(n, d) for n, d in (('die Akkus', g), ('die W\u00e4rme', g.get('waerme'))) if isinstance(d, dict) and d.get('status') == 'RUECKFALL'] if isinstance(g, dict) and not L.u55kein() else []   # WAERME_MELDEN_V1: Akkus und Waerme fallen je fuer sich aus
    fehlt = [d for n, d in r if js(d.get('technik')).startswith('Loeser fehlt')]
    def knapp(g):   # GEM_FRIST_V1: der Plan gilt, aber die Zeit reicht nicht, ihn fertig zu rechnen
        s = ts(g.get('knapp_seit'), 0) if isinstance(g, dict) and g.get('status') == 'OK' and not L.u55kein() else 0
        return ['Der gemeinsame Plan f\u00fcr die Akkus wird seit ' + tsc(s, '%d.%m. %H:%M') + ' nicht rechtzeitig fertig -- er gilt trotzdem, nur schaltet der Akku dann \u00f6fter als n\u00f6tig. Der Rechner ist daf\u00fcr zu langsam oder zu stark ausgelastet'] if s and L.jetzt - s >= 86400 else []
    if not fehlt:   # ein einzelner Rueckfall steht auf der Seite; einen ganzen Tag lang derselbe ist faul
        r = [(n, d, ts(d.get('seit'), 0)) for n, d in r]; r = [x for x in r if x[2] and L.jetzt - x[2] >= 86400]
        return ['Der gemeinsame Plan f\u00fcr ' + ' und '.join(x[0] for x in r) + ' kommt seit ' + tsc(min(x[2] for x in r), '%d.%m. %H:%M') + ' nicht zustande (' + '; '.join(dict.fromkeys(js(x[1].get('grund')) for x in r)) + ') -- die App plant so lange nach den einfachen Regeln'] if r else knapp(g)
    g = fehlt[0]; t = js(g.get('technik')); s = ts(g.get('seit'), 0); s = ' seit ' + tsc(s, '%d.%m. %H:%M') if s else ''
    if 'Prozessor' in t:
        return ['Das Rechenpaket f\u00fcr den gemeinsamen Plan l\u00e4uft auf diesem Prozessor nicht (ihm fehlt SSE4.2) -- die App plant' + s + ' nach den einfachen Regeln weiter. In einer virtuellen Maschine den Prozessortyp auf \u201ehost\u201c stellen und die App neu erstellen']
    return ['Das Rechenpaket f\u00fcr den gemeinsamen Plan fehlt -- die App plant' + s + ' nach den einfachen Regeln weiter. Abhilfe: die App neu erstellen, w\u00e4hrend das Internet erreichbar ist']


@hinweis('h_anlauf_fehlt', r'^Anlauf-Marker fehlt ')
def h_anlauf_fehlt(L):   # SYSCHECK_V30
    e = L.n('anlauf')
    if L.z(e) is None:
        return ['Anlauf-Marker fehlt (' + e + ') -- nach jedem Reload meldet die Tor-Sperre einen Takt lang FEHLER (Div. 240)']
    return []


GERAETE_LERNT = 'AUS: noch kein Geraeteprofil gelernt'   # vt_05_geraete.py, Wort fuer Wort: steht dahinter ein Grund, ist etwas faul


@hinweis('h_verteiler_geraete', r'^Verteiler-Geraete: ')
def h_verteiler_geraete(L):   # SYSCHECK_V30
    v = L.z(L.n('aus.verteiler'))
    g = v.attributes.get('geraete_status') if v is not None else None
    return ['Verteiler-Geraete: ' + js(g)[:160]] if (g is not None and not js(g).startswith(('OK', 'AUS: keine ')) and js(g) != GERAETE_LERNT) else []   # FREMD_KLAR_V1: kein Geraet ist kein Fehler, Lernen auch nicht


@hinweis('h_lauf_protokoll', r'^Lauf-Protokoll')
def h_lauf_protokoll(L):   # SYSCHECK_V31 (1)
    o = L.z(L.n('aus.wp_letzter_lauf'))
    if o is None:
        return ['Lauf-Protokoll: Sensor fehlt -- Cron 9-59/15 laeuft nicht (oder HA-Neustart vor weniger als 15 min)']
    out = []
    t = ts(o.attributes.get('stand'), 0)
    if t == 0:
        out.append('Lauf-Protokoll: kein Zeitstempel (' + js(o.state)[:60] + ')')
    else:
        m = ii((L.jetzt - t) / 60)
        if m > S['lxc_max_min']:
            out.append('Lauf-Protokoll still seit ' + js(m) + ' min (Grenze ' + js(S['lxc_max_min']) + ') -- Cron 9-59/15 laeuft nicht')
    s = js(o.attributes.get('status'))
    if not s.startswith('OK'):
        out.append('Lauf-Protokoll: status ' + s[:160])
    return out


@hinweis('h_wortliste', r'^Wortliste: klartext = ')
def h_wortliste(L):   # SYSCHECK_V31 (2)
    v = L.z(L.n('aus.verteiler'))
    if v is not None and not L.u55kein():
        k = js(v.attributes.get('klartext'))
        if not k.startswith('KLARTEXT_V'):
            return ['Wortliste: klartext = ' + k[:60] + ' -- ~/klartext.py fehlt, die Anzeige zeigt Rohtext']
    return []


def _platte_label(L, ref):
    for x in L.liste('platte'):
        if ist_liste(x) and len(x) == 2 and x[1] == ref:
            return js(x[0])
    raise NichtDa('Platte %s steht nicht in der Liste platte' % ref)


@hinweis('h_platte', r'^Platte <L:platte>: ')
def h_platte(L):   # SYSCHECK_V32
    out = []
    e = L.n('host_disk_free')
    o = L.z(e)
    if o is None or o.state in TOT:
        out.append('Platte ' + _platte_label(L, 'host_disk_free') + ': ' + e + ' ist ' + (o.state if o is not None else 'nicht aktiv') + ' -- in HA unter Entitaeten aktivieren')
    p = L.z(L.n('aus.platte_frei'))
    if p is not None:
        s = js(p.attributes.get('status'))
        if not s.startswith('OK'):
            out.append('Platte ' + _platte_label(L, 'aus.platte_frei') + ': status ' + s[:120])
    return out


@hinweis('h_delta2_leer', r'^Delta 2 leer und offline seit ')
def h_delta2_leer(L):   # SYSCHECK_V34
    es = L.n('d2.status')
    o = L.z(es)
    if L.s(es).lower() not in ('online', 'on') and fl(L.s(L.n('d2.soc')), 100) <= S['d2_leer_pct'] and o is not None:
        return ['Delta 2 leer und offline seit ' + tsc(ts(o.last_changed, 0), '%H:%M') + ' -- schlaeft, bis die Balkon-PV sie weckt']
    return []


@hinweis('h_starts', r'^Starts-Zaehler unlesbar: ', r'^WP heute \S+ Verdichterstarts ')
def h_starts(L):   # SYSCHECK_V35 (1), V65
    e = L.z(L.n('starts_echt'))
    ok = e is not None and e.attributes.get('tag') == L.heute() and isnum(e.state)
    eh = L.n('starts_heute')
    s = e.state if ok else L.s(eh)
    if s in TOT:
        return ['Starts-Zaehler unlesbar: ' + eh + ' = ' + s + ' -- der Takt-Befund ist blind']
    c = L.z(L.n('wp.verdichter'))
    cm = L.min_seit(c.last_changed) if c is not None else 9999
    if ii(s, 0) > S['takt_max_starts'] and cm > S['takt_frisch_min']:
        return ['WP heute ' + js(ii(s, 0)) + ' Verdichterstarts (Grenze ' + js(S['takt_max_starts']) + ')']
    return []


@hinweis('h_kern', r'^Kern', '<H:aus.modell>')
def h_kern(L):   # SYSCHECK_V35 (2), V16
    e = L.n('aus.modell')
    mo = L.z(e)
    an = L.z(L.n_opt('anlauf'))
    ah = ii((L.jetzt - ts(an.last_changed, 0)) / 3600) if an is not None else 9999
    if mo is None:
        return ['Kern: ' + e + ' fehlt seit dem Neustart vor ' + js(ah) + ' h -- modell.py (Cron 25 9) laeuft nicht'] if ah > S['modell_max_std'] else []
    out = []
    t = ts(mo.attributes.get('stand'), 0)
    if t == 0:
        out.append('Kern: ' + e + ' ohne Zeitstempel')
    elif (L.jetzt - t) / 3600 > S['modell_max_std']:
        out.append('Kern still seit ' + js(ii((L.jetzt - t) / 3600)) + ' h (Grenze ' + js(S['modell_max_std']) + ') -- modell.py (Cron 25 9) laeuft nicht')
    if not js(mo.state).startswith('OK'):
        h = mo.attributes.get('hinweis')
        if isinstance(h, str):
            if len(h) > 0:
                out.append(h)
        else:
            out.append('Kern: ' + js(mo.state)[:90] + ' -- ' + js(mo.attributes.get('nacht_text') or '-')[:160])
    v = mo.attributes.get('version')
    if v is None or 'MODELL_V' not in js(v):
        out.append('Kern: fremde Version ' + js(v) + ' (FAMILIE, 7.7)')
    return out


@hinweis('h_verteiler_akku', r'^Verteiler-Akku im Rueckfall: ', r'^Was die App ueber den Hausakku gelernt hat, ist ')
def h_verteiler_akku(L):   # SYSCHECK_V35 (3)
    v = L.z(L.n('aus.verteiler'))
    if v is not None and not L.u55kein():
        q = js(v.attributes.get('entlade_quelle'))
        if _fremd(L):   # FREMD_KLAR_V1: noch nichts gelernt und 'kein Hausakku' sind kein Ausfall
            return ['Was die App ueber den Hausakku gelernt hat, ist ' + ('veraltet' if ' h alt' in q else 'unplausibel') + ' -- der Plan rechnet so lange mit dem ueblichen Wirkungsgrad'] \
                if ': Lerner ' in q and ' h alt' in q or ' ausserhalb ' in q else []
        if not q.startswith('OK') and 'AUS: von Hand angehalten' not in q:   # LERN_AUS_V1: das hat jemand so gewollt (basis/lernregel.py AUS_STATUS)
            return ['Verteiler-Akku im Rueckfall: ' + q[:160]]
    return []


@hinweis('h_rechner_langsam', r'^Dein Rechner ist fuer den Plan knapp: ')
def h_rechner_langsam(L):   # PLAN_KNAPP_V1 (Paket 54): der Plan kommt noch, aber nur eben so rechtzeitig oder ohne alle Teile (vt_12 plan_knapp: vier Plaene hintereinander)
    k = L.a(L.n('aus.verteiler'), 'rechen_knapp')
    if L.u55kein() or not isinstance(k, dict) or not all(isinstance(k.get(x), (int, float)) for x in ('dauer_s', 'frist_s')):
        return []
    o = [js(x) for x in k.get('ohne') or () if isinstance(x, str)]
    return ['Dein Rechner ist fuer den Plan knapp: Er braucht %d von hoechstens %d Sekunden' % (k['dauer_s'], k['frist_s'])
            + (', und %s rechnet er deshalb nicht genau mit' % ' und '.join(o) if o else '') + '. Ein schnellerer Rechner hilft']


@hinweis('h_kurzlauf', r'^Kurzlauf-Quelle fehlt: ', r'^WP heute Kurzlauf')
def h_kurzlauf(L):   # SYSCHECK_V37 / V46 nach dem Befund-Fenster
    e37 = L.n('wp_letzter_verdichterlauf')
    v37 = L.z(e37)
    if v37 is None:
        return ['Kurzlauf-Quelle fehlt: ' + e37 + ' -- der Kurzlauf-Befund ist blind']
    d37 = fl(v37.state, 9999) if v37.state not in TOT else 9999
    a37, e37t = ts(v37.attributes.get('start'), 0), ts(v37.attributes.get('ende'), 0)
    h = ts(_vorher(L, 'letzter_start'), 0)
    v46 = L.z(L.n('wp_letzte_sitzung'))
    d46 = fl(v46.state, 9999) if (v46 is not None and v46.state not in TOT) else 9999
    a46 = ts(v46.attributes.get('start'), 0) if v46 is not None else 0
    e46 = ts(v46.attributes.get('ende'), 0) if v46 is not None else 0
    k46 = d46 < S['kurzlauf_min'] and a46 > h + S['kurzlauf_start_s']
    o46 = v37.attributes.get('sg4_an') == False and a37 > e46 + 60   # noqa: E712 (wie Jinja: == false)
    ko46 = o46 and d37 < S['kurzlauf_min'] and a37 > h + S['kurzlauf_start_s']
    heute = tsc(L.jetzt, '%Y-%m-%d')
    out = []
    if k46 and (L.jetzt - e46) / 60 > S['takt_frisch_min'] and tsc(e46, '%Y-%m-%d') == heute:
        out.append('WP heute Kurzlauf: Sitzung ' + js(rnd(d46, 1)) + ' min um ' + tsc(a46, '%H:%M') + ' (Grenze ' + js(S['kurzlauf_min']) + ' min)')
    if ko46 and (L.jetzt - e37t) / 60 > S['takt_frisch_min'] and tsc(e37t, '%Y-%m-%d') == heute:
        out.append('WP heute Kurzlauf ohne SG4: Verdichter ' + js(rnd(d37, 1)) + ' min um ' + tsc(a37, '%H:%M') + ' (Grenze ' + js(S['kurzlauf_min']) + ' min)')
    return out


@hinweis('h_cron_puls', r'^Cron \S+: ')
def h_cron_puls(L):   # SYSCHECK_V45 HINWEIS (1)
    p, pm = L.platte()
    pu = p.attributes.get('puls') if p is not None else None
    if not (pm <= S['lxc_max_min'] and isinstance(pu, dict) and js(p.attributes.get('puls_status')).startswith('OK')):
        return []
    out = []
    for j, _kl in L.liste('puls_jobs'):
        j = js(j)
        x = pu.get(j)
        if x is None:
            out.append('Cron ' + j + ': noch kein Lebenszeichen (~/puls/' + j + ' fehlt)')
        elif not _ist_liste_jinja(x) or len(x) != 2:
            out.append('Cron ' + j + ': Puls unlesbar (' + js(x)[:40] + ')')
        elif isinstance(x, dict):
            continue   # Jinja: x[0]/x[1] eines Objekts mit zwei Schluesseln sind undefiniert -- kein Text
        else:
            if isinstance(x[0], (int, float)) and x[0] < 0:
                out.append('Cron ' + j + ': Puls-Zeit ' + js(ii(rnd(0 - x[0], 0))) + ' min in der Zukunft (Uhr?) -- Alter nicht pruefbar')
            if isinstance(x[1], (int, float)) and x[1] != 0:
                out.append('Cron ' + j + ': letzter Lauf rc=' + js(x[1]) + ' (Log des Jobs lesen)')
            elif x[1] in ('leer', 'kaputt', 'unlesbar'):
                out.append('Cron ' + j + ': Puls-Datei ' + js(x[1]))
    return out


@hinweis('h_zeuge_fehler', r'^Freigaben nicht pruefbar: ', r'^Rollen nicht pruefbar: ', r'^Ob die Geraete der Vorgabe aus dem Plan folgen, ist nicht pruefbar: ')
def h_zeuge_fehler(L):   # SYSCHECK_V57, V62, V68
    p, pm = L.platte()
    if pm > S['lxc_max_min']:
        return []
    out = []
    for a, t, v in (('freigaben_status', 'Freigaben nicht pruefbar: ', 'PLATTE_V4'), ('rollen_status', 'Rollen nicht pruefbar: ', 'PLATTE_V6'),
                    ('treiber_status', 'Ob die Geraete der Vorgabe aus dem Plan folgen, ist nicht pruefbar: ', 'PLATTE_V8')):
        s = js(p.attributes.get(a))
        if s.startswith('FEHLER'):
            out.append(t + s[:120] + ('' if _fremd(L) else ' (platte.py ' + v + ')'))
    return out


@hinweis('h_notabschaltung', r'^.*: Ob der Schalter noch von selbst ausgeht')
def h_notabschaltung(L):   # ZEUGE_APP_V1
    return list(dict.fromkeys(js(x.get('name'))[:30] + ': Ob der Schalter noch von selbst ausgeht, wenn Home Assistant ausfaellt, ist seit ueber einem Tag nicht pruefbar (' + js(x.get('grund'))[:60] + ')'
                              for x in L.extra.get('notabschaltung') or [] if isinstance(x, dict) and x.get('blind')))


@hinweis('h_evcc', r'^Ob evcc den Hausakku mitsteuert, ist nicht pruefbar', r'^evcc (nicht lesbar|antwortet unvollstaendig)')
def h_evcc(L):   # SYSCHECK_V66 EIN_HUT_V1 (Hinweis)
    p, pm = L.platte()
    h = p.attributes.get('evcc_hut') if p is not None else None
    if not (pm <= S['lxc_max_min'] and isinstance(h, dict) and not js(h.get('status')).startswith('AUS')):
        return []
    st = js(h.get('status'))
    t = ts(h.get('stand'), 0)
    pu = ts(p.attributes.get('publiziert_um'), 0)
    m = ii((pu - t) / 60) if t > 0 else None
    if st.startswith('FEHLER'):
        return ['Ob evcc den Hausakku mitsteuert, ist nicht pruefbar: der Standort sagt nicht, ob es hier ein Auto gibt (platte.py)']
    if m is None:
        return ['evcc nicht lesbar, Zeitpunkt der letzten Lesung unbekannt -- ob evcc den Hausakku mitsteuert, ist nicht geprueft']
    if st.startswith('UNVOLLSTAENDIG'):
        if m > S['evcc_karenz_min']:
            return ['evcc antwortet unvollstaendig seit ' + js(m) + ' min: es sagt nicht, ob es den Hausakku steuern kann oder ob seine Automatik laeuft (neue evcc-Fassung?) -- ob evcc den Hausakku mitsteuert, ist nicht geprueft']
        return []
    if (st != 'OK' or m > S['evcc_max_min']) and m > S['evcc_karenz_min']:
        return ['evcc nicht lesbar seit ' + js(m) + ' min (Grenze ' + js(S['evcc_karenz_min']) + ') -- ob evcc den Hausakku mitsteuert, ist nicht geprueft']
    return []


@hinweis('h_evcc_preis', r'^evcc (kennt die wechselnden Strompreise nicht|rechnet mit |haelt andere Stunden )')
def h_evcc_preis(L):   # EVCC_ABGLEICH_V1: nur, wo evcc die Autos laedt
    x = L.extra.get('evcc_abgleich') or {}
    v = x.get('preis') or {}
    if not (x.get('auto') and v.get('art')) or (L.jetzt - ts(x.get('stand'), 0)) / 60 > S['evcc_max_min']:
        return []
    ct = lambda y: ('%.1f' % y).replace('.', ',')
    if v['art'] == 'evcc_fest':
        return ['evcc kennt die wechselnden Strompreise nicht -- ein Ladeplan dort trifft die billigen Stunden nicht, bitte in evcc deinen Stromtarif eintragen']
    if v['art'] == 'app_fest':
        return ['evcc rechnet mit wechselnden Strompreisen, die App mit einem festen -- bitte unter Konfigurieren den Strompreis pruefen']
    if v['art'] == 'zeit':
        return ['evcc haelt andere Stunden fuer billig als die App, im Mittel sind sie ' + ct(v['mehr_ct']) + ' ct je kWh teurer -- bitte den Stromtarif in evcc pruefen, vielleicht fehlt dort das Netzentgelt']
    if x.get('preisgrenze'):   # ohne eine Preisgrenze in evcc aendert die Hoehe allein nichts am Laden
        return ['evcc rechnet mit einem anderen Strompreis als die App, im Mittel ' + ct(v['evcc_ct']) + ' statt ' + ct(v['app_ct']) + ' ct je kWh -- deine Preisgrenze in evcc greift dann anders als im Plan, bitte den Stromtarif in evcc pruefen']
    return []


@hinweis('h_evcc_solar', r'^evcc nennt seine Solarprognose ')
def h_evcc_solar(L):   # SOLAR_FORM_V1 (27.12.2026): sagt sofort die Ursache; dass der Plan einen Ersatzwert nimmt, meldet eingang_tot
    x = L.extra.get('evcc_abgleich') or {}
    if not x.get('solar_fremd') or (L.jetzt - ts(x.get('stand'), 0)) / 60 > S['evcc_max_min']:
        return []
    return ['evcc nennt seine Solarprognose in einer Form, die die App nicht ganz lesen kann (neue evcc-Fassung?) -- bitte die App aktualisieren oder unter Konfigurieren eine andere Prognose waehlen']


@hinweis('h_ecoflow_erreichbar', r'^EcoFlow beim Schreiben nicht erreichbar: ')
def h_ecoflow_erreichbar(L):   # SYSCHECK_V45 HINWEIS (2)
    e = L.z(L.n('ecoflow_ziel_modus'))
    if e is None:
        e = L.z(L.n('ecoflow_modus_alt'))
    if e is None or e.state in TOT or e.attributes.get('schreibfehler_folge') is None:
        return []
    n = ii(e.attributes.get('schreibfehler_folge'), 0)
    letzt = js(e.attributes.get('schreibfehler_letzter'))
    d2h = L.s(L.n_opt('d2.status')).lower() not in ('online', 'on') and fl(L.s(L.n_opt('d2.soc')), 100) <= S['d2_leer_pct']
    if n >= S['eco_schreibfehler_max'] and 'unavailable' in letzt.lower() and not d2h:
        return ['EcoFlow beim Schreiben nicht erreichbar: ' + js(n) + ' scharfe Laeufe in Folge (seit ' + js(e.attributes.get('schreibfehler_seit'))[11:16] + '): '
                + letzt[:100] + ' -- haelt der Ausfall ueber ' + js(S['ausfall_max_min']) + ' min, kommt der Befund Ausfall']
    return []


@hinweis('h_ha_fehler', r'^HA-Fehler-Zaehler der Steuerung fehlt ', r'^HA-Fehler steuernder Logger heute: ')
def h_ha_fehler(L):   # SYSCHECK_V45 HINWEIS (3), V56
    e = L.n('ha_fehler')
    f = L.z(e)
    if f is None:
        return ['HA-Fehler-Zaehler der Steuerung fehlt (' + e + ', HA_FEHLER_STEUERUNG_V1)']
    if f.attributes.get('tag') == L.heute() and ii(f.state, 0) >= S['ha_fehler_ab']:
        l = js(f.attributes.get('letzter'))
        t = _heute_um(L, l) if re.match('([01][0-9]|2[0-3]):[0-5][0-9] ', l) else 0
        if not (t > 0 and t <= L.jetzt + 60 and (L.jetzt - t) / 60 <= S['ha_fehler_befund_min']):
            return ['HA-Fehler steuernder Logger heute: ' + js(ii(f.state, 0)) + ' -- zuletzt ' + js(f.attributes.get('letzter'))[:140]]
    return []


@hinweis('h_holz_aus', r'^Kein Holz bis (?!.*(nicht allein|ohne Holz reicht))')
def h_holz_aus(L):   # SYSCHECK_V48 NETZ_WP_V1 (Hinweis)
    h = fl(L.a(L.n('regler.holz_aus_bis'), 'timestamp'), 0)
    j = L.jetzt
    if h > j + 31 * 86400:
        return ['Kein Holz bis ' + tsc(h, '%d.%m.%Y %H:%M') + ' liegt mehr als 31 Tage voraus und gilt darum nicht. Bitte das Datum pr\u00fcfen']
    if h > j:
        w = L.a(L.n('aus.verteiler'), 'wp_netz')
        if isinstance(w, dict) and w.get('aktiv') and not wp_im_haus():
            return ['Kein Holz bis ' + tsc(h, '%d.%m. %H:%M') + ': bis dahin plant die App keine Holzladung']
        if isinstance(w, dict) and w.get('aktiv'):
            return ['Kein Holz bis ' + tsc(h, '%d.%m. %H:%M') + ': die W\u00e4rmepumpe darf Strom aus dem Netz nehmen (heute ' + js(fl(w.get('kwh_heute'), 0)).replace('.', ',') + ' kWh)']
        if not L.u55kein():
            return ['Kein Holz bis ' + tsc(h, '%d.%m. %H:%M') + ' ist eingetragen, aber der Plan rechnet noch nicht damit']
    return []


@hinweis('h_urlaub', r'^Urlaub (bis|ab) ', r'^Urlaub: das Haus ist nicht abgesenkt')
def h_urlaub(L):   # SYSCHECK_V49 URLAUB_V1, V52 ESTRICH_URLAUB_V1 (Hinweis)
    j = L.jetzt
    w = _urlaub_app(L)
    if w is not None:   # URLAUB_ALLE_V1: was die App daraus macht, steht in der Karte Urlaub; hier nur, was nicht gilt
        if w['bis'] > j + 31 * 86400:
            return ['Urlaub bis ' + tsc(w['bis'], '%d.%m.%Y %H:%M') + ' liegt mehr als 31 Tage voraus und gilt noch nicht']
        if w['bis'] > j and not 0 < w['ab'] < w['bis']:
            return ['Urlaub ab fehlt oder liegt nach Urlaub bis: Der Urlaub gilt nicht']
        return []
    u = fl(L.a(L.n('regler.urlaub_bis'), 'timestamp'), 0)
    if u > j + 31 * 86400:
        return ['Urlaub bis ' + tsc(u, '%d.%m.%Y %H:%M') + ' liegt mehr als 31 Tage voraus -- gilt nicht, Datum pruefen']
    if not u > j:
        return []
    out = []
    ea = L.n('regler.urlaub_ab')
    a = L.a(L.n('aus.verteiler'), 'urlaub')
    ba = fl(L.a(ea, 'timestamp'), 9999999999)
    bg = ba - fl(L.s(L.n('regler.urlaub_auslauf_h')), 6) * 3600
    if L.a(ea, 'timestamp') is None:
        out.append('Urlaub ab unlesbar -- der Urlaub gilt nicht (kein Absenken, kein Netz)')
    elif ba >= u:
        out.append('Urlaub ab ' + tsc(ba, '%d.%m. %H:%M') + ' liegt nicht vor Urlaub bis ' + tsc(u, '%d.%m. %H:%M') + ' -- gilt nicht, Daten pruefen')
    elif j < bg:
        out.append('Urlaub ab ' + tsc(ba, '%d.%m. %H:%M') + ' bis ' + tsc(u, '%d.%m. %H:%M') + ' -- normal bis ' + tsc(bg, '%d.%m. %H:%M') + ', dann abgesenkt')
    elif isinstance(a, dict) and a.get('aktiv'):
        b = ts(a.get('vorheizen_ab'), 0)
        out.append('Urlaub bis ' + tsc(u, '%d.%m. %H:%M') + ((' -- Haus abgesenkt, Vorheizen ab ' + tsc(b, '%d.%m. %H:%M')) if b > j else ' -- Vorheizen laeuft'))
    elif not L.u55kein():
        out.append('Urlaub bis ' + tsc(u, '%d.%m. %H:%M') + ' gesetzt, aber der Plan rechnet ohne (Verteiler ohne urlaub) -- kein Absenken im Plan, kein Notheizen')
    s = L.z(L.n('hk.schieber_stellwert'))
    k = L.z(L.n('regler.urlaub_abgesenkt'))
    if (k is not None and k.state == 'on' and L.s(L.n('urlaub_hand')) != 'on' and (j - ts(k.last_changed, j)) / 60 > 10 and s is not None
            and fl(s.state, -100) > -100
            and not (L.s(L.n('regler.estrich_an')) == 'on' and fl(s.state, -100) == fl(L.s(L.n('regler.estrich_ziel')), -999))):
        out.append('Urlaub: das Haus ist nicht abgesenkt (Schieber ' + s.state + ' %) -- Stepper oder ETA pruefen')
    return out


@hinweis('h_eta_schieber', r'^ETA-Schieber Haus (fehlt|unlesbar)')
def h_eta_schieber(L):   # SYSCHECK_V52 WUNSCH_ETA_V1 (Hinweis)
    e = L.n('hk.schieber_stellwert')
    o = L.z(e)
    if o is None:
        return ['ETA-Schieber Haus fehlt ' + L.text('eta_schieber_klammer', '(' + e + ')') + ' -- der Haus-Wunsch kommt nicht an']
    if not isnum(o.state) and (L.jetzt - ts(o.last_changed, L.jetzt)) / 60 > S['quelle_eta_max_min']:
        return ['ETA-Schieber Haus unlesbar (' + o.state + ') seit ' + tsc(ts(o.last_changed, 0), '%H:%M') + ' -- der Haus-Wunsch kommt nicht an']
    return []


def es_wert(L, id_, rolle, vorgabe):
    """REGLER_UMZUG_V1 (28.12.2026): der Wert, mit dem auch der Verteiler rechnet: Angabe in der App, sonst der Regler, sonst die Vorgabe des Katalogs. Wirft nie."""
    try:
        from basis import anlage
        w, q = anlage.einstellung(id_)
        if q == 'app':
            return float(w)
    except Exception:   # noqa: BLE001 -- ohne lesbaren Standort der Regler wie bisher
        pass
    return fl(L.s(L.n(rolle)), vorgabe)


@hinweis('h_heizkreis', r'^Heizkreis-Zeuge (fehlt|unlesbar) ', r'^Haus-Heizkreis bekommt zu wenig seit ')
def h_heizkreis(L):   # SYSCHECK_V53 HEIZKREIS_ZU_WENIG_V1, V54 ZEUGE_ANLAUF_V1
    e = L.n('heizkreis_zeuge')
    z = L.z(e)
    if z is None:
        return ['Heizkreis-Zeuge fehlt (' + e + ', gebaeude.yaml V3) -- ob das Haus sein Vorlauf-Soll bekommt, sieht niemand']
    if z.state in TOT and (z.state != 'unknown' or (L.jetzt - ts(z.last_changed, 0)) / 60 > S['zeuge_unknown_min']):   # wie das YAML: ohne | int (Zweitpruefer)
        return ['Heizkreis-Zeuge unlesbar (' + z.state + ' seit ' + tsc(ts(z.last_changed, 0), '%H:%M') + ') -- ob das Haus sein Vorlauf-Soll bekommt, sieht niemand']
    if z.state == 'on':
        so, vi, po = L.s(L.n('hk.mischer_soll_c')), L.s(L.n('hk.vorlauf_c')), L.s(L.n('puffer.oben_c'))
        r = es_wert(L, 'holz_reserve_k', 'regler.holz_reserve_k', 4)
        if not (isnum(so) and isnum(vi) and isnum(po)):
            u = 'Ursache unklar (Soll, Vorlauf oder Puffer oben unlesbar)'
        else:
            u = 'der Puffer reicht nicht' if fl(po) < fl(so) + r else 'der Puffer reicht, Mischer oder Pumpe pruefen'
        return ['Haus-Heizkreis bekommt zu wenig seit ' + tsc(ts(z.last_changed, 0) - 1800, '%H:%M') + ': Vorlauf ' + (js(rnd(fl(vi, 0), 1)) if isnum(vi) else '-')
                + ' statt ' + (js(rnd(fl(so, 0), 1)) if isnum(so) else '-') + ' C, Puffer oben ' + (po if isnum(po) else '-') + ' C -- ' + u]
    return []


@hinweis('h_verteiler_rueckfall', r'^Verteiler: (Heizkurve im Rueckfall|Aufheizen gesperrt) -- ', r'^Stellschrauben im Rueckfall -- ', r'^Die Heizkurve laesst sich gerade nicht lesen', r'^Wie warm der Pufferspeicher bleiben muss')
def h_verteiler_rueckfall(L):   # SYSCHECK_V53 (Fehlerkanaele des Verteilers V88)
    v = L.z(L.n('aus.verteiler'))
    if v is None:
        return []
    out = []
    k, a, st = v.attributes.get('kurve'), v.attributes.get('aufheiz'), v.attributes.get('stellschrauben')
    if _fremd(L):   # FREMD_KLAR_V1: 'Kurve,Schieber' (Regler der HA-Pakete), Aufheizen und Stellschrauben gibt es dort nicht; 'RUECKFALL Kurve:' schreibt der Verteiler nur bei zugeordneter, toter Kurve
        if js(k).startswith('RUECKFALL Kurve:'):
            out.append('Die Heizkurve laesst sich gerade nicht lesen -- der Plan rechnet so lange mit ueblichen Werten')
        elif js(k).startswith('RUECKFALL Grenze'):
            out.append('Wie warm der Pufferspeicher bleiben muss, laesst sich gerade nicht rechnen -- der Plan nimmt so lange einen festen Wert')
        return out
    if isinstance(k, str) and k.startswith('RUECKFALL'):
        out.append('Verteiler: Heizkurve im Rueckfall -- ' + k[:120])
    if isinstance(a, str) and ('unlesbar' in a or 'nicht gelesen' in a or 'unbekannt' in a or 'FEHLER' in a):
        out.append('Verteiler: Aufheizen gesperrt -- ' + a[:110])
    if isinstance(st, str) and st.startswith('RUECKFALL'):
        out.append('Stellschrauben im Rueckfall -- ' + st[:120])
    return out


@hinweis('h_lastprofil', r'^Lastprofil der Planung( noch aus der Angabe des Standorts)?: ', r'^Wie viel Strom das Haus gerade braucht', r'^Home Assistant liefert zu wenig Verlauf des Stromverbrauchs')
def h_lastprofil(L):   # SYSCHECK_V67 LAST_QUELLE_V1 (Hinweis); KALT_WEITER_V1 (zeitreihe.py, 23.12.2026): der Plan laeuft auch ohne Messung weiter, der Grund steht hier
    e = L.n('aus.zeitreihe_plan_48h')
    pu, q = L.a(e, 'publiziert_um'), L.a(e, 'last_quelle')
    if q is None or pu is None or (L.jetzt - ts(pu, 0)) / 60 > S['lxc_max_min'] or not js(q).startswith('ZU WENIG'):
        return []
    t = js(q)[10:]
    weiter, tot = 'gilt weiter' in t, 'Verbrauch nicht gemessen' in t   # die Worte aus zeitreihe.py (profil_status, QUELLE_TOT_TEXT, VERLAUF_TEXT)
    if _fremd(L):   # am neuen Haus ist das Lernen normal: nur sagen, wenn der Verbrauch oder sein Verlauf fehlt
        if t.startswith('Verlauf fehlt'):
            return ['Home Assistant liefert zu wenig Verlauf des Stromverbrauchs, der Plan rechnet so lange mit dem zuletzt gelernten Verbrauch -- bleibt das so, bitte den Recorder in Home Assistant pruefen']
        return ['Wie viel Strom das Haus gerade braucht, laesst sich nicht messen, der Plan rechnet so lange mit '
                + ('dem zuletzt gelernten Verbrauch' if weiter else 'der Angabe zum Verbrauch') + ' -- bleibt das so, bitte Netzzaehler und Wechselrichter pruefen'] if tot else []
    return ['Lastprofil der Planung' + ('' if weiter or tot else ' noch aus der Angabe des Standorts') + ': ' + t[:150]]


def muster_h_aufloesen(ms, L):
    """wie muster_aufloesen, dazu <H:REF>: der ganze Text des Attributs hinweis von REF (fehlt er: das Muster faellt weg)"""
    rest = []
    out = []
    for m in ms:
        x = re.fullmatch(r'<H:([a-z0-9_.]+)>', m)
        if x is None:
            rest.append(m)
            continue
        try:
            t = L.a(L.n(x.group(1)), 'hinweis')
        except NichtDa:
            continue
        if isinstance(t, str) and t:
            out.append(re.compile(re.escape(rueck(t)) + '$'))
    return muster_aufloesen(rest, L) + out



S.update(S_NEU)




def muster_aufloesen(ms, L):
    """Platzhalter: <o:REF> Objekt-Id, <e:REF> Entity, <L:LISTE> Beschriftungen der Liste, <T:motor_schweigt> der Text des Motor-Sensors"""
    out = []
    for m in ms:
        try:
            def ers(x):
                art, ref = x.group(1), x.group(2)
                if art == 'o':
                    return re.escape(obj(L.n(ref)))
                if art == 'e':
                    return re.escape(L.n(ref))
                if art == 'L':
                    return '(' + '|'.join(re.escape(js(z[0])) for z in L.liste(ref)) + ')'
                if art == 'T':
                    t = L.a(L.n(ref), 'text')
                    if not (isinstance(t, str) and t):
                        raise NichtDa('kein Text')
                    return re.escape(t[:220]) + '$'
                raise NichtDa(art)
            out.append(re.compile(re.sub(r'<([oeLT]):([a-z0-9_.\[\]]+)>', ers, m)))
        except NichtDa:
            continue
    return out


OHNE_RECHNER = True   # OHNE_RECHNER_V1 (WAECHTER_V13). Rueckweg: sed -i 's/^OHNE_RECHNER = True/OHNE_RECHNER = False/' motor/waechter.py
# Regeln und Hinweise, deren Eingaenge nur der Rechner (LXC-Skripte) oder die HA-Pakete des Referenzstandorts erzeugen -- gemessen 19.12. (Probelauf-Standort, keine
# Tabelle, jede Rolle frisch): sie meldeten dort nur das Fehlen ihres Erzeugers. Widerlegt, wenn die Generalprobe einen weiteren Fehlbefund zeigt
# ZEUGE_WEITER_V1 (25.12.2026): lxc_zeuge steht nicht mehr hier -- die App meldet auch dort, wo der Rechner nur noch misst; seine Notabschaltung und Influx sah seit dem Umzug niemand mehr.
# (dann hierher) oder eine dieser Groessen an einem Standort ohne Rechner von der App kommt (dann heraus).
# FREMD_KLAR_V1 (23.12.2026, Gesamtpruefung P5-B4: an 79 von 79 gesunden Testhaeusern gelb): dazu Hinweise, die dort nur sagten, dass die Regler der HA-Pakete oder ein
# gelernter Wert noch fehlen (der Plan rechnet dann richtig mit seinen Vorgaben), oder die nur dem Entwickler etwas sagen.
FREMD_KLAR = True   # Rueckweg: sed -i 's/^FREMD_KLAR = True/FREMD_KLAR = False/' motor/waechter.py
FREMD_KLAR_STILL = ('h_text_leck',)   # h_verteiler_akku, h_verteiler_rueckfall und h_lastprofil nennen dort nur echte Ausfaelle
OHNE_RECHNER_STILL = ('faktor', 'wp_aufnahme', 'wp_bedarf', 'pv_guete', 'b2_quelle', 'deckel_zeuge', 'kennlinie', 'floor_wp', 'wunsch_eta',
                      'h_3em', 'h_kaelte_voraus', 'h_kern', 'h_lauf_protokoll', 'h_prognose_quelle')
OHNE_RECHNER_GRUND = 'ohne Rechner: der Erzeuger dieser Gr\u00f6\u00dfe l\u00e4uft nur auf dem Rechner bzw. in den HA-Paketen des Referenzstandorts'
MELDER_WER = ('rechner', 'integration', 'unbekannt')


def melder_lage(env=None):
    """OHNE_RECHNER_V1: wer meldet die Befunde dieses Laufs? -> (wer, grund). Auf dem Rechner (ohne ES_IN_APP) der Rechner (systemcheck_melder.yaml);
    in der App sagt start.py mit ES_RECHNER ja|nein, ob ein Rechner da ist (Option stuetze_von); fehlt das: unbekannt -- dann meldet die
    Integration nicht (nie zwei Melder) und zeigt es in ihrer Diagnose."""
    env = os.environ if env is None else env
    if env.get('ES_IN_APP') != '1':
        return 'rechner', 'W\u00e4chter auf dem Rechner (Meldeweg systemcheck_melder)'
    r = str(env.get('ES_RECHNER') or '').strip()
    if r == 'ja':
        return 'rechner', 'App mit Rechner (Option stuetze_von): es meldet der Rechner'
    if r == 'nein':
        return 'integration', 'App ohne Rechner: es meldet die Integration'
    return 'unbekannt', 'die App sagt nicht, ob ein Rechner da ist (ES_RECHNER fehlt) -- die Integration meldet nicht'


UNREIF_GELB = True   # UNREIF_GELB_V1: ein Befund ist auf der Seite bis zur Reife (15 min) nur ein Hinweis. Rueckweg: sed -i 's/^UNREIF_GELB = True /UNREIF_GELB = False /' waechter.py


def junge_befunde(stand):
    """UNREIF_GELB_V1 -> die Befunde (Rohtext), die noch nicht reif sind. Ein kurzer Aussetzer (HA haengt 15 s, ein Fuehler ist 30 s weg) stand sonst einen Takt lang rot
    auf der Seite, obwohl nichts gemeldet wurde. Gehaltene und schon gemeldete Befunde sind reif."""
    if not UNREIF_GELB:
        return []
    reif = stand.get('befund_reif') or []
    return [t for t in stand.get('befunde') or [] if merk_schluessel(t) not in reif]


def anzeige_teil(stand):
    """OHNE_RECHNER_V1: Befunde, Hinweise und die Texte der Reife-Schluessel in der Wortliste (REGELN 11.83) -- die Integration zeigt und meldet
    sie so, ohne eine zweite Wortliste"""
    m = {}
    for a in stand.get('befund_merk') or []:
        if ist_liste(a) and len(a) == 4:
            m[js(a[0])] = worte(js(a[3]))
    return {'befunde': [worte(t) for t in stand.get('befunde') or []], 'hinweise': [worte(t) for t in stand.get('hinweise') or []], 'merk': m}


def still_ohne_rechner(L, k):
    """OHNE_RECHNER_V1: schweigt Regel/Hinweis k in diesem Lauf? (nur am Standort ohne Rechner und nur die Liste)"""
    return OHNE_RECHNER and getattr(L, 'melder', None) == 'integration' and (k in OHNE_RECHNER_STILL or FREMD_KLAR and k in FREMD_KLAR_STILL)


VERWEIS_RE = re.compile(r' ?\(Div\. [0-9/]+\)')


def _ohne_verweis(L, t):
    """FREMD_KLAR_V1 (P1-C15): die Nummern unserer eigenen Liste sagen an einem fremden Haus niemandem etwas"""
    return VERWEIS_RE.sub('', t) if _fremd(L) else t


def rechne(L):
    """-> {schluessel: {'texte': [...], 'np': None|Grund}} fuer alle Regeln der Gruppe A, mit dem Filter V71 am Ende"""
    erg = {}
    L.bisher = []
    for k, f, _ in REGELN:
        if YAML_ABBAU and k in ABGEBAUT:   # YAML_ABBAU_V1: die alte HA-Logik ist weg -- still, nie gelesen
            erg[k] = {'texte': [], 'np': None}
            continue
        if still_ohne_rechner(L, k):   # OHNE_RECHNER_V1: Erzeuger nur auf dem Rechner -- nicht pruefbar mit Grund, nie gelesen
            erg[k] = {'texte': [], 'np': OHNE_RECHNER_GRUND}
            continue
        try:
            erg[k] = {'texte': [_ohne_verweis(L, js(t)) for t in f(L)], 'np': None}
        except NichtDa as e:
            erg[k] = {'texte': [], 'np': 'nicht da: %s' % e}
        except Exception as e:
            erg[k] = {'texte': [], 'np': 'Fehler: %s: %s' % (type(e).__name__, str(e)[:120])}
        if k not in NACH_V68:
            L.bisher += erg[k]['texte']   # WAECHTER_V3: was im YAML vor V68 in ns.b steht
    if erg.get('motor_schweigt', {}).get('texte'):
        for k, r in erg.items():
            if k != 'motor_schweigt':
                r['texte'] = [t for t in r['texte'] if not (V71_FILTER.match(t) or re.match(KLAR_MUSTER, t))]
    return erg


def rechne_hinweise(L, befunde=None):
    """WAECHTER_V3 -> {schluessel: {'texte', 'np'}} fuer alle Hinweise; im Anlauf (anlauf_min) alle leer wie SYSCHECK_V39"""
    L.befunde_jetzt = list(befunde or [])
    still = L.anlauf_min() <= S['anlauf_min']
    erg = {}
    for k, f, _ in HINWEISE:
        if still or (YAML_ABBAU and k in ABGEBAUT):   # YAML_ABBAU_V1
            erg[k] = {'texte': [], 'np': None}
            continue
        if still_ohne_rechner(L, k):   # OHNE_RECHNER_V1
            erg[k] = {'texte': [], 'np': OHNE_RECHNER_GRUND}
            continue
        try:
            erg[k] = {'texte': [_ohne_verweis(L, js(t)) for t in f(L)], 'np': None}
        except NichtDa as e:
            erg[k] = {'texte': [], 'np': 'nicht da: %s' % e}
        except Exception as e:
            erg[k] = {'texte': [], 'np': 'Fehler: %s: %s' % (type(e).__name__, str(e)[:120])}
    return erg


def liste_befunde(erg):
    """die Befunde des Takts als eine Liste (ASCII) wie die Variable befunde: der Text des stummen Motors vorn (V71), dann je Regel"""
    m = (erg.get('motor_schweigt') or {}).get('texte') or []
    return list(m) + [t for k, f, _ in REGELN if k != 'motor_schweigt' for t in erg[k]['texte']]


def merk_schluessel(t):
    """SYSCHECK_V43/V62: Text ohne Ziffern (40 Zeichen); 'Rolle ...' bis zum ersten ': ' (60 Zeichen)"""
    t = js(t)
    if t.startswith(('Keine Werte seit ', 'Unveraendert seit ')):   # EINGANG_TOT_V1: jeder Ausfall behaelt die Zeit seines Beginns, auch wenn Geraete dazukommen oder wieder da sind
        return t.split(': ')[0][:60]
    if re.match('(Der|Ein) Hausakku meldet keinen Ladestand', t):
        return 'Hausakku meldet keinen Ladestand'
    return t.split(': ')[0][:60] if t.startswith('Rolle ') else re.sub('[0-9]+', '#', t)[:40]


def reife(L, befunde):
    """SYSCHECK_V43 + V61 REIF_STEHT_V1 -> (befund_merk, befund_reif, befund_neu); Vortakt aus L.vorher"""
    j, jiso = L.jetzt, iso(L.jetzt)
    alt = [[js(a[0]), a[1], a[2], js(a[3])] for a in L.vorher_liste('befund_merk') if ist_liste(a) and len(a) == 4]
    merk, ks = [], []
    for t in befunde:
        k = merk_schluessel(t)
        if k in ks:
            continue
        ks.append(k)
        p = None
        for a in alt:
            if a[0] == k:
                p = a
        merk.append([k, p[1] if p is not None else jiso, jiso, js(t)[:220]])
    for a in alt:
        if a[0] not in ks and (j - ts(a[2], 0)) / 60 <= S['halte_min']:
            merk.append(list(a))
    an = L.z(L.n_opt('anlauf'))
    anm = (j - ts(an.last_changed, 0)) / 60 if an is not None else 9999
    ar = L.vorher.get('befund_reif')
    ar = list(ar) if ist_liste(ar) else []
    reif = [a[0] for a in merk if (anm > S['melde_anlauf_min'] and (j - ts(a[1], 0)) / 60 >= S['reif_min'] and (len(befunde) > 0 or a[0] in ar))
            or (anm <= S['melde_anlauf_min'] and a[0] in ar)]
    neu = [a[3] for a in merk if a[0] in reif and a[0] not in ar]
    return merk, reif, neu


def stand_rechnen(L, erg, herb):
    """WAECHTER_V3: der Zustand dieses Takts -- das, was im YAML die Attribute des Sensors sind (Liste wie dort, ASCII; Wortliste erst am Ausgang)"""
    bef = liste_befunde(erg)
    fehler = []
    try:
        merk, reif, neu = reife(L, bef)
    except Exception as e:   # ein kaputter Vortakt kostet die Reife dieses Takts, nie den Lauf (der Vortakt bleibt, nichts neu)
        merk, reif, neu = L.vorher_liste('befund_merk'), L.vorher_liste('befund_reif'), []
        fehler.append('Reife: %s: %s' % (type(e).__name__, str(e)[:80]))
    hin = [t for k, f, _ in HINWEISE for t in herb[k]['texte']]
    try:
        lss = luefter_soll_seit(L)
    except Exception as e:
        lss = L.vorher.get('luefter_soll_seit')
        if not isinstance(e, NichtDa):
            fehler.append('luefter_soll_seit: %s' % type(e).__name__)
    try:
        noz = netz_ok_zuletzt(L)
    except Exception as e:
        noz = L.vorher.get('netz_ok_zuletzt')
        if not isinstance(e, NichtDa):
            fehler.append('netz_ok_zuletzt: %s' % type(e).__name__)
    st_ = {'befunde': bef, 'hinweise': hin, 'befund_merk': merk, 'befund_reif': reif, 'befund_neu': neu, 'luefter_soll_seit': lss,
           'netz_ok_zuletzt': noz, 'letzter_start': L.vorher.get('letzter_start') or 'unbekannt', 'isg_entry': L.extra.get('isg_entry'), 'fehler': fehler}
    if _eingang_an(L):   # EINGANG_TOT_V1
        try:
            st_[EINGANG_MERKER] = eingang_stand(L)
            st_['netz_takt'] = netz_takt(L) if L.n_opt('netz.w') is not None else None
            if getattr(L, 'eingang_fehler', None):
                fehler.append('%s: %s' % (EINGANG_MERKER, L.eingang_fehler))
            if STEHT:   # STEHT_V1
                st_[STEHT_MERKER] = steht_stand(L)
        except Exception as e:
            st_[EINGANG_MERKER] = L.vorher.get(EINGANG_MERKER)
            st_[STEHT_MERKER] = L.vorher.get(STEHT_MERKER)
            fehler.append('%s: %s' % (EINGANG_MERKER, type(e).__name__))
    if AKKU_BLIND_MELDEN:   # AKKU_BLIND_MELDEN_V1: der Merker nur, solange es etwas zu merken gibt
        try:
            ab_ = akku_blind_stand(L)
        except Exception as e:
            ab_ = L.vorher.get(AKKU_BLIND_MERKER)
            if not isinstance(e, NichtDa):
                fehler.append('%s: %s' % (AKKU_BLIND_MERKER, type(e).__name__))
        if ab_ is not None:
            st_[AKKU_BLIND_MERKER] = ab_
    if _fremd(L):   # FREMD_KLAR_V1
        try:
            st_[ERSTER_PLAN] = erster_plan_stand(L)
        except Exception as e:
            st_[ERSTER_PLAN] = L.vorher.get(ERSTER_PLAN)
            fehler.append('%s: %s' % (ERSTER_PLAN, type(e).__name__))
        try:   # PV_ERSTER_WERT_V1
            pe_ = pv_erster_wert(L)
        except Exception as e:
            pe_ = L.vorher.get(PV_ERSTER_MERKER)
            fehler.append('%s: %s' % (PV_ERSTER_MERKER, type(e).__name__))
        if pe_:
            st_[PV_ERSTER_MERKER] = pe_
    if isinstance(L.extra.get(WAERME_FEHLT_MERKER), dict):   # WAERME_FEHLT_V1: der Merker nur, wo die Regel gilt
        try:
            st_[WAERME_FEHLT_MERKER] = waerme_fehlt_stand(L)
        except Exception as e:
            st_[WAERME_FEHLT_MERKER] = L.vorher.get(WAERME_FEHLT_MERKER)
            if not isinstance(e, NichtDa):
                fehler.append('%s: %s' % (WAERME_FEHLT_MERKER, type(e).__name__))
    if isinstance(L.extra.get(LADEN_FEHLT_MERKER), dict):   # LADEN_FEHLT_V1: der Merker nur, solange es etwas zu merken gibt
        try:
            lf_ = laden_fehlt_stand(L)
        except Exception as e:
            lf_ = L.vorher.get(LADEN_FEHLT_MERKER)
            fehler.append('%s: %s' % (LADEN_FEHLT_MERKER, type(e).__name__))
        if lf_ is not None:
            st_[LADEN_FEHLT_MERKER] = lf_
    if VORGABE_FEHLT:   # VORGABE_FEHLT_V1: der Merker nur, solange einem Stellweg der Auftrag fehlt
        try:
            vf_ = vorgabe_fehlt_stand(L)
        except Exception as e:
            vf_ = L.vorher.get(VORGABE_FEHLT_MERKER)
            if not isinstance(e, NichtDa):
                fehler.append('%s: %s' % (VORGABE_FEHLT_MERKER, type(e).__name__))
        if vf_:
            st_[VORGABE_FEHLT_MERKER] = vf_
    if L.extra.get('evcc_kanaele'):   # EVCC_KANAL_V1: der Merker nur, solange etwas nicht folgt
        try:
            ek_ = evcc_kanal_merker(L)
        except Exception as e:
            ek_ = L.vorher.get(EVCC_KANAL_MERKER)
            fehler.append('%s: %s' % (EVCC_KANAL_MERKER, type(e).__name__))
        if ek_:
            st_[EVCC_KANAL_MERKER] = ek_
    if isinstance(L.extra.get('geraete'), list):   # GERAET_ZEUGE_V1: der Merker nur mit Geraeten (sonst der Stand wie V5)
        try:
            st_[GERAET_MERKER] = geraet_zeuge_merker(L)
        except Exception as e:
            st_[GERAET_MERKER] = L.vorher.get(GERAET_MERKER)
            fehler.append('%s: %s' % (GERAET_MERKER, type(e).__name__))
        if GERAET_FOLGE:   # GERAET_MELDUNG_V1, FORMEL_ZEUGE_V1 (WAECHTER_V7)
            for mk_, fn_ in ((GERAET_MELDUNG_MERKER, geraet_meldung_merker), (GERAET_FORMEL_MERKER, geraet_formel_merker)):
                try:
                    st_[mk_] = fn_(L)
                except Exception as e:
                    st_[mk_] = L.vorher.get(mk_)
                    fehler.append('%s: %s' % (mk_, type(e).__name__))
        try:   # FUEHLER_FEHLT_V1: nur, solange einer fehlt (sonst der Stand wie vorher)
            f_ = geraet_fuehler_merker(L)
            if f_:
                st_[GERAET_FUEHLER_MERKER] = f_
        except Exception as e:
            fehler.append('%s: %s' % (GERAET_FUEHLER_MERKER, type(e).__name__))
        try:   # NIEMAND_STELLT_V1
            st_[GERAET_NIEMAND_MERKER] = geraet_niemand_merker(L)
        except Exception as e:
            st_[GERAET_NIEMAND_MERKER] = L.vorher.get(GERAET_NIEMAND_MERKER)
            fehler.append('%s: %s' % (GERAET_NIEMAND_MERKER, type(e).__name__))
        if LADESCHALTER_KANAL and any(isinstance(g_, dict) and g_.get('ladeschalter') for g_ in L.extra['geraete']):   # WAECHTER_V10: nur mit Ladeschaltern
            try:
                st_[LADESCHALTER_MERKER] = ladeschalter_merker(L)
            except Exception as e:
                st_[LADESCHALTER_MERKER] = L.vorher.get(LADESCHALTER_MERKER)
                fehler.append('%s: %s' % (LADESCHALTER_MERKER, type(e).__name__))
    return st_


def zuordnen(yaml_texte, L):
    """YAML-Texte -> ({schluessel: [texte]}, ohne_regel[], mehrdeutig[])"""
    alle = [(k, muster_aufloesen(ms, L)) for k, _, ms in REGELN] + [(k, muster_aufloesen(ms, L)) for k, _, _, ms in NICHT_PORTIERT]
    zu = collections.OrderedDict((k, []) for k, _ in alle)
    ohne, mehr = [], []
    for y in yaml_texte:
        u = rueck(js(y))
        t = [k for k, ms in alle if any(m.match(u) for m in ms)]
        if not t:
            ohne.append(js(y))
            continue
        if len(t) > 1:
            mehr.append(js(y))
        zu[t[0]].append(js(y))
    return zu, ohne, mehr


GRUPPE = {'auto_deckel_rueckfall': 'B', 'byd_rueckfall': 'B', 'treiber_kanal': 'B', 'evcc_hut': 'B', 'luefter_folge': 'B', 'wp_zieht_netz': 'B',
          'wp_kurzlauf': 'B', 'isg_entry': 'C'}


def zuordnen_h(yaml_texte, L):
    """YAML-Hinweise -> ({schluessel: [texte]}, ohne_regel[], mehrdeutig[])"""
    alle = [(k, muster_h_aufloesen(ms, L)) for k, _, ms in HINWEISE]
    zu = collections.OrderedDict((k, []) for k, _ in alle)
    ohne, mehr = [], []
    for y in yaml_texte:
        u = rueck(js(y))
        t = [k for k, ms in alle if any(m.match(u) for m in ms)]
        if not t:
            ohne.append(js(y))
            continue
        if len(t) > 1:
            mehr.append(js(y))
        zu[t[0]].append(js(y))
    return zu, ohne, mehr


def _eintrag(k, gruppe, r, ya, lesbar, vr, z):
    py = [worte(t) for t in r['texte']]
    if r['np']:
        bef, vg = 'nicht_pruefbar', 'offen'
    else:
        bef = 'ja' if py else 'nein'
        vg = ('gleich' if collections.Counter(map(norm, py)) == collections.Counter(map(norm, ya)) else 'anders') if lesbar else 'offen'
    alt = vr.get(k) if isinstance(vr.get(k), dict) else {}
    af = (ii(alt.get('anders_folge'), 0) + 1) if vg == 'anders' else 0
    z[bef] += 1
    z[vg] += 1
    if af >= 2:
        z['anders_stehend'] += 1
    return {'gruppe': gruppe, 'befund': bef, 'grund': r['np'], 'texte': py, 'yaml': ya, 'vergleich': vg, 'anders_folge': af}


def vergleich(erg, yaml_texte, L, vorher=None, herb=None, yaml_hin=None):
    """-> Ergebnis-Dict (ohne Kopf): je Regel und je Hinweis befund/texte/yaml/vergleich/anders_folge,
    YAML-Texte ohne Regel als Eintrag 'ohne_regel' (anders, solange es welche gibt), Zahlen"""
    lesbar = yaml_texte is not None
    zu, ohne, mehr = zuordnen(yaml_texte or [], L)
    vr = (vorher or {}).get('regeln') if isinstance(vorher, dict) else None
    vr = vr if isinstance(vr, dict) else {}
    regeln = collections.OrderedDict()
    z = collections.Counter()
    for k, _, _ in REGELN:
        regeln[k] = _eintrag(k, GRUPPE.get(k, 'A'), erg[k], zu.get(k, []), lesbar, vr, z)
    ohne_h, mehr_h = [], []
    if herb is not None:
        lesbar_h = yaml_hin is not None
        zh, ohne_h, mehr_h = zuordnen_h(yaml_hin or [], L)
        for k, _, _ in HINWEISE:
            regeln[k] = _eintrag(k, 'H', herb[k], zh.get(k, []), lesbar_h, vr, z)
    if herb is not None:   # WAECHTER_V3: ein YAML-Text ohne Regel ist eine Luecke -- anders, ab dem zweiten Lauf in Folge stehend
        oo = ohne + ohne_h
        vg = ('anders' if oo else 'gleich') if (lesbar and yaml_hin is not None) else 'offen'
        alt = vr.get('ohne_regel') if isinstance(vr.get('ohne_regel'), dict) else {}
        af = (ii(alt.get('anders_folge'), 0) + 1) if vg == 'anders' else 0
        regeln['ohne_regel'] = {'gruppe': 'Z', 'befund': 'ja' if oo else 'nein', 'grund': None, 'texte': [], 'yaml': oo, 'vergleich': vg, 'anders_folge': af}
        z[vg] += 1
        if af >= 2:
            z['anders_stehend'] += 1
    np_ = collections.OrderedDict()
    for k, g, grund, _ in NICHT_PORTIERT:
        np_[k] = {'gruppe': g, 'grund': grund, 'yaml': zu.get(k, [])}
    zahlen = {'regeln': len(REGELN), 'hinweise': len(HINWEISE) if herb is not None else 0, 'befund': z['ja'], 'ohne_befund': z['nein'],
              'nicht_pruefbar': z['nicht_pruefbar'], 'gleich': z['gleich'], 'anders': z['anders'], 'anders_stehend': z['anders_stehend'], 'offen': z['offen'],
              'nicht_portiert': len(NICHT_PORTIERT), 'yaml_befunde': len(yaml_texte or []), 'yaml_hinweise': len(yaml_hin or []),
              'yaml_ohne_regel': len(ohne) + len(ohne_h), 'yaml_mehrdeutig': len(mehr) + len(mehr_h)}
    return {'regeln': regeln, 'nicht_portiert': np_, 'yaml_ohne_regel': ohne + ohne_h, 'yaml_mehrdeutig': mehr + mehr_h, 'zahlen': zahlen}


YAML_STAND_FELDER = ('befunde', 'befund_merk', 'befund_reif', 'luefter_soll_seit', 'netz_ok_zuletzt')


def code_nr(c):
    m = re.match(r'^WAECHTER_V([0-9]+)$', str(c or ''))
    return int(m.group(1)) if m else 0


def vortakt(vorher, ya, lesbar=True):
    """WAECHTER_V3: Vortakt = Feld stand des vorigen eigenen Laufs (Code V3+); beim ersten V3-Lauf Saat aus dem YAML-Sensor (sonst reiften
    stehende Befunde 15 min spaeter neu und meldeten doppelt). letzter_start (HA-Start) aus dem YAML-Sensor, solange es ihn gibt."""
    st = (vorher or {}).get('stand') if isinstance(vorher, dict) else None
    if isinstance(st, dict) and code_nr((vorher or {}).get('code')) >= 3 and not ((vorher or {}).get('saat') == 'leer' and lesbar):   # 'leer' wird nachgesaet
        v = dict(st)
        v['saat'] = False
    elif lesbar:
        v = {k: ([rueck(js(x)) for x in ya.get(k)] if (k == 'befunde' and ist_liste(ya.get(k))) else ya.get(k)) for k in YAML_STAND_FELDER}
        v['saat'] = True
    else:
        v = {'saat': 'leer'}   # YAML-Sensor alt oder unlesbar: keine Saat aus alten Werten
    if isinstance(ya.get('letzter_start'), str):
        v['letzter_start'] = ya.get('letzter_start')
    return v


def vortakt_v4(vorher, L0):
    """V4: Vortakt = eigener Stand; letzter_start: steht der eigene Sensor noch (quelle motor), sein Wert -- sonst ist HA neu gestartet:
    last_changed des Anlauf-Markers (HA-Start oder Template-Reload), ohne Marker jetzt"""
    st = (vorher or {}).get('stand') if isinstance(vorher, dict) else None
    o = L0.z(L0.n_opt('systemcheck'))
    if not (isinstance(st, dict) and code_nr((vorher or {}).get('code')) >= 3) and o is not None and o.attributes.get('quelle') == 'motor':
        v = vortakt(None, {k: o.attributes.get(k) for k in YAML_STAND_FELDER}, True)   # Standdatei fehlt: Saat aus dem eigenen Sensor
    else:
        v = vortakt(vorher, {})
    if not (isinstance(vorher, dict) and vorher.get('je_geschrieben') is True) and isinstance(st, dict) and ts(st.get('letzter_start'), 0) > 0:
        v['letzter_start'] = st['letzter_start']   # noch nie geschrieben (Wechsel V3 -> V4): der HA-Start aus dem Stand, nicht der Reload des Einspielens
    elif ha_neu_gestartet(L0):
        an = L0.z(L0.n_opt('anlauf'))
        v['letzter_start'] = iso(ts(an.last_changed, L0.jetzt)) if an is not None else iso(L0.jetzt)
    else:
        ls = L0.a(L0.n('systemcheck'), 'letzter_start')
        v['letzter_start'] = ls if isinstance(ls, str) else v.get('letzter_start')
    return v


# ---- WAECHTER_V4: der Sensor ----
def _st(L, ref):
    """states(<Name>) ueber Tabelle/Katalog; nicht da -> 'unknown' wie states() einer fehlenden Entity"""
    e = L.n_opt(ref)
    return L.s(e) if e is not None else 'unknown'


def sensor_attrs(L, stand):
    """-> (Zustand, Attribute) wie der YAML-Sensor (SYSTEMCHECK_V72, Attribute Zeile fuer Zeile); Texte am Ausgang in der Wortliste"""
    bef, hin = stand['befunde'], stand['hinweise']
    nb, nh = len(bef), len(hin)
    o = L.z(L.n_opt('ha_letzter_fehler'))
    f = o.state if o is not None else 'unknown'
    if f in TOT:
        lf = '-'
    else:
        m = ii((L.jetzt - ts(o.last_changed, 0)) / 60)
        lf = f + (' (vor ' + js(rnd(m / 60, 1)) + ' h)' if m >= 120 else ' (vor ' + js(m) + ' min)')
    pl = L.liste('platte') if (L.tab.get('listen') or {}).get('platte') else [['HAOS', 'host_disk_free'], ['LXC 107', 'aus.platte_frei']]
    a = {
        'befunde': [worte(t) for t in bef],
        'hinweise': [worte(t) for t in hin],
        'n_hinweise': nh,
        'ampel': 'rot' if nb > 0 else ('gelb' if nh > 0 else 'gruen'),
        'text': 'OK' if nb == 0 and nh == 0 else (((js(nb) + ' Befund' + ('e' if nb != 1 else '')) if nb > 0 else '') + (' ' + chr(183) + ' ' if nb > 0 and nh > 0 else '')
                                                    + ((js(nh) + ' Hinweis' + ('e' if nh != 1 else '')) if nh > 0 else '')),
        'stand': iso(L.jetzt),
        'letzter_ha_fehler': lf,
        'stopp_zaehler': _st(L, 'zaehler.wp_stopp_hart') + ' / ' + _st(L, 'zaehler.wp_stopp_weich') + ' / ' + _st(L, 'counter_stopp_heartbeat'),
        'floor': 'Reserve ' + _st(L, 'regler.wp_akku_reserve') + ' % (Hand, F3) / Floor WP ' + _st(L, 'akku.floor_wp') + ' %',
        'delta2': obj(L.n_opt('d2.status') or 'd2.status') + ' ' + _st(L, 'd2.status') + ' / Ladung ' + _st(L, 'd2.soc') + ' % / Modus ' + _st(L, 'd2.modus'),
        'letzter_start': stand.get('letzter_start') or 'unbekannt',
        'luefter_soll_seit': stand.get('luefter_soll_seit') if stand.get('luefter_soll_seit') is not None else '-',
        'platte': pl[0][0] + ' ' + _st(L, pl[0][1]) + ' GB / ' + pl[1][0] + ' ' + _st(L, pl[1][1]) + ' GB frei',
        'befund_merk': stand['befund_merk'],
        'befund_reif': stand['befund_reif'],
        'netz_ok_zuletzt': stand.get('netz_ok_zuletzt') if stand.get('netz_ok_zuletzt') is not None else '',
        'befund_neu': [worte(t) for t in stand['befund_neu']],
        'version': SENSOR_FASSUNG,
        'quelle': 'motor',
        'icon': 'mdi:shield-alert' if nb > 0 else ('mdi:shield-half-full' if nh > 0 else 'mdi:shield-check'),
        'friendly_name': 'Systemcheck',
    }
    return js(nb), a


def ha_neu_gestartet(L):
    """V4: ein REST-Zustand ueberlebt keinen HA-Neustart -- fehlt dem Sensor quelle motor, ist HA neu gestartet (oder der erste V4-Lauf)"""
    o = L.z(L.n_opt('systemcheck'))
    return o is None or o.attributes.get('quelle') != 'motor'


def yaml_lebt(L0):
    """V4: der YAML-Sensor rechnet noch (frischer stand, version des YAML, nicht quelle motor) -- dann schreibt der Motor nicht"""
    o = L0.z(L0.n_opt('systemcheck'))
    if o is None or o.attributes.get('quelle') == 'motor':
        return False
    st = ts(o.attributes.get('stand'), 0)
    return st > 0 and L0.jetzt - st <= YAML_ALTER_MAX_S


MELDE_DATEI = 'waechter_meldet.json'      # V4 MELDE_MARKER_V1: neben diesem Skript (live ~/motor/); nur mit ihr schreibt der Motor den Sensor
MELDE_FASSUNG = 'WAECHTER_MELDET_V1'
MELDE_FASSUNG_APP = 'WAECHTER_MELDET_V2'  # V5 MELDE_MARKER_V2: der Marker der App (start.py ab APP_START_V13 schreibt nur ihn)


def meldet_frei(pfad=None, env=None):
    """V4: Freigabe zum Schreiben -- die Datei MELDE_DATEI neben dem Skript mit fassung WAECHTER_MELDET_V1 und meldet true. Die App startet
    denselben Code ohne diese Datei (er rechnet dort nur); so schreiben nie zwei Waechter denselben Sensor.
    V5 MELDE_MARKER_V2: in der App (env ES_IN_APP=1) nur Fassung WAECHTER_MELDET_V2 UND eine gesetzte ZUSTAND_URL; sonst nur V1."""
    env = os.environ if env is None else env
    in_app = env.get('ES_IN_APP') == '1'
    if in_app and not str(env.get('ZUSTAND_URL') or '').strip():
        return False   # V5: in der App nie am Schreibtor vorbei
    p = pfad or os.path.join(os.path.dirname(os.path.abspath(__file__)), MELDE_DATEI)
    try:
        with open(p, encoding='utf-8') as f:
            d = json.load(f)
    except (OSError, ValueError):
        return False
    return isinstance(d, dict) and d.get('fassung') == (MELDE_FASSUNG_APP if in_app else MELDE_FASSUNG) and d.get('meldet') is True


def ha_setzen(eid, zustand, attrs):
    from basis import ha, zugang
    return ha.HA(*zugang.ha_zugang(), timeout=HA_ZEIT_S).setze(eid, zustand, attrs)


# ---- Laufzeit ----
def heim():
    return os.path.expanduser('~')


def plan_lage_app(home, jetzt):
    """PLAN_LAGE_V1: (Satz der App, warum kein Plan entsteht; Art 'genau'|'start'|'offen') aus start.py /data/plan_lage.json, hoechstens 15 min alt,
    sonst None. start = die App laeuft erst kurz, da ist ohne Plan nichts faul. Auf dem Rechner gibt es die Datei nicht. Wirft nie."""
    try:
        with open(os.path.join(home, 'plan_lage.json'), encoding='ascii') as f:
            d = json.loads(f.read(8192))
        t = d['grund'].strip()[:200]
        if d.get('fassung') == 'PLAN_LAGE_V1' and t and -60 <= jetzt - float(d['um']) <= 900:
            return t, 'genau' if d.get('genau') is True else 'start' if d.get('start') is True else 'offen'
    except Exception:   # noqa: BLE001
        pass
    return None


def namen_lesen(pfad=None):
    """-> (Tabelle, Fehler oder None). Fehlt sie: leere Tabelle (alle Namen 'nicht da'), Fehler genannt."""
    p = pfad or os.path.join(os.path.dirname(os.path.abspath(__file__)), NAMEN_DATEI)
    try:
        with open(p, encoding='utf-8') as f:
            d = json.load(f)
    except FileNotFoundError:
        return {}, 'Standort-Tabelle fehlt'
    except (OSError, ValueError) as e:
        return {}, 'Standort-Tabelle unlesbar (%s)' % type(e).__name__
    if not isinstance(d, dict) or d.get('fassung') != NAMEN_FASSUNG:
        return {}, 'Standort-Tabelle in fremder Fassung'
    return d, None


def katalog_laden():
    """basis.anlage aus dem Ordner ueber diesem Skript (live ~/basis; ein Kandidat liest seinen eigenen) -> (Katalog oder None, Fehler)"""
    oben = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if oben not in sys.path:
        sys.path.insert(0, oben)
    try:
        from basis import anlage
        anlage.katalog()
        return Katalog(anlage), None
    except Exception as e:
        return None, 'Katalog nicht lesbar (%s)' % type(e).__name__


def ha_lesen():
    """-> {entity_id: zustand} ueber basis.zugang/basis.ha (ein GET /api/states, Zeitgrenze HA_ZEIT_S)"""
    from basis import ha, zugang
    Z = ha.HA(*zugang.ha_zugang(), timeout=HA_ZEIT_S).zustaende()
    if Z and EVCC_ABGLEICH:   # EVCC_ABGLEICH_V1: zustaende() bringt aus der Ablage der App nur mit, was der Standort als Rolle nennt; der Abgleich ist keine
        try:
            from basis import evcc_quelle as EQ
            z = ha._app_quelle(EQ.EIDS['evcc.abgleich'])
            if z is not None:
                Z.setdefault(z['entity_id'], z)
        except Exception:   # noqa: BLE001 -- dann gibt es den Vergleich nicht, der Waechter laeuft weiter
            pass
    return Z


def schreibe_atomar(pfad, d):
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix='.waechter_', dir=os.path.dirname(pfad))
    try:
        with os.fdopen(fd, 'w', encoding='ascii') as f:
            json.dump(d, f, ensure_ascii=True, sort_keys=False, indent=1)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, 0o644)
        os.replace(tmp, pfad)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def vorher_lesen(pfad):
    try:
        with open(pfad, encoding='ascii') as f:
            d = json.load(f)
        return d if isinstance(d, dict) and d.get('fassung') == DATEI_FASSUNG else None
    except (OSError, ValueError):
        return None


def ce_lesen(L, ce):
    """WAECHTER_V3: Zustand der ISG-Anbindung (Config-Entry) -> {ne, txt} oder None; ce(text) rendert eine Vorlage in HA (live: POST /api/template)"""
    k = L.n_opt('isg_entry')
    if k is None:
        return None
    try:
        return ce_aus_text((ce or ha_vorlage)(ce_vorlage(k)))
    except Exception:
        return None


def ha_vorlage(text):
    from basis import ha, zugang
    return ha.HA(*zugang.ha_zugang(), timeout=HA_ZEIT_S).vorlage(text)


ZEUGE_APP = True   # ZEUGE_APP_V1 (25.12.2026). Rueckweg: sed -i 's/^ZEUGE_APP = True/ZEUGE_APP = False/' motor/waechter.py (dann zaehlt wieder nur der Sensor des Rechners)


def zeuge_app(home, steller_home, jetzt, katalog, geraete, frage=None, hole=None):
    """ZEUGE_APP_V1: was die App an einem Haus ohne Rechner selbst misst -> {'zeuge', 'notabschaltung', 'platz_gb'} (basis/zeuge.py). Wirft nie."""
    out = {}
    try:
        oben = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        if oben not in sys.path:
            sys.path.insert(0, oben)
        from basis import zeuge as Z
        j = dt.datetime.fromtimestamp(jetzt).astimezone()
        k = Z.kanaele(home, steller_home, j)
        out['stellt_akku'] = bool(k['eingerichtet'])
        out['zeuge'] = {'publiziert_um': j.isoformat(timespec='seconds'), 'treiber_status': k['treiber_status'], 'treiber_befunde': k['treiber_befunde']}
        sp = Z.sperre(home, k['eingerichtet'])
        if sp is not None:
            out['zeuge']['sperre'] = sp
        out['platz_gb'] = Z.platz(home)
        S_, sg = [], set()
        for g in geraete or []:
            try:   # nur was die App stellt und wo ein Weiterlaufen schadet: Heizung, Heizstab, Waermepumpe -- nicht Luefter und Pumpe
                from basis import treiber_geraet as TG
                b = katalog.A.geraet(g['id'])
                if g.get('scharf') is not True or TG.nachladbar(b) or (b.get('schalten') or {}).get('art') == 'fernstart':
                    continue
                for x in (b.get('schalten') or {}).get('kontakte') or []:
                    if js(x.get('entity')).startswith('switch.'):
                        S_.append({'entity': x['entity'], 'name': js(g.get('name') or g['id'])})
                        if g.get('stellweg') == 'sg_ready':
                            sg.add(x['entity'])
            except Exception:   # noqa: BLE001 -- ein kaputtes Geraet haelt die anderen nicht auf
                continue
        out['notabschaltung'] = [dict(x, sg=x['entity'] in sg) for x in Z.notabschaltung(home, jetzt, S_, frage or ha_vorlage, hole)]
    except Exception:   # noqa: BLE001
        pass
    return out


def lauf(home=None, jetzt=None, lies=None, namen=None, katalog=None, ce=None, setze=None, frei=None, geraete=None, env=None):
    """ein Takt -> (Ergebnis-Dict, Pfad). lies/namen/katalog/ce fuer den Selbsttest; live: HA, Tabelle, basis.anlage."""
    home = home or heim()
    pfad = os.path.join(home, AUSGABE)
    t0 = time.time()
    jetzt = time.time() if jetzt is None else jetzt
    vorher = vorher_lesen(pfad)
    kopf = {'fassung': DATEI_FASSUNG, 'code': VERSION, 'gerechnet_um': dt.datetime.fromtimestamp(jetzt).astimezone().isoformat(timespec='seconds'),
            'erster_lauf': (vorher or {}).get('erster_lauf') or dt.datetime.fromtimestamp(jetzt).astimezone().isoformat(timespec='seconds'),
            'laeufe': ii((vorher or {}).get('laeufe'), 0) + 1, 'meldet': False,
            'je_geschrieben': (vorher or {}).get('je_geschrieben') is True}   # V4: bleibt true ab dem ersten geschriebenen Sensor (Wechsel V3 -> V4)
    wer_, wg_ = melder_lage(env)   # OHNE_RECHNER_V1: wer meldet -- in jeder Datei, auch wenn HA nicht lesbar ist
    kopf['melder'] = {'wer': wer_, 'grund': wg_}
    fehl = []
    if namen is None:
        namen, nf = namen_lesen()
        if nf and not (OHNE_RECHNER and wer_ == 'integration' and nf == 'Standort-Tabelle fehlt'):   # OHNE_RECHNER_V1: ohne Rechner gibt es keine
            fehl.append(nf)
    if katalog is None:
        katalog, kf = katalog_laden()
        if kf:
            fehl.append(kf)
    try:
        Z = (lies or ha_lesen)()
        if not isinstance(Z, dict) or not Z:
            raise ValueError('keine Zustaende')
    except Exception as e:
        d = dict(kopf, ok=False, grund='HA nicht lesbar (%s)' % type(e).__name__, hinweise=fehl, dauer_s=round(time.time() - t0, 2))
        if isinstance(vorher, dict) and code_nr(vorher.get('code')) >= 3:   # WAECHTER_V3: Stand und Protokoll bleiben (sonst Saat, Merker neu)
            for k in ('stand', 'regeln'):
                if k in vorher:
                    d[k] = vorher[k]
        schreibe_atomar(pfad, d)
        return d, pfad
    L0 = Lage(Z, jetzt, namen, katalog)
    ex_ = {'isg_entry': ce_lesen(L0, ce)}
    try:   # EINRICHTUNG_GILT_V1
        eg_ = einrichtung_lage(katalog.A.ordner())
        if eg_ is not None:
            ex_['einrichtung'] = eg_
    except Exception:   # noqa: BLE001 -- unbekannt: still
        pass
    try:   # FREMD_KLAR_V1: wann die Anlage uebernommen wurde
        ex_['uebernommen'] = os.path.getmtime(os.path.join(katalog.A.ordner(), 'anlage.json'))
    except Exception:   # noqa: BLE001 -- unbekannt: wie bisher
        pass
    na_ = not_aus_art(home)   # NUR_ZEIGEN_V1
    if na_ is not None:
        ex_['not_aus'] = True
        if na_[0] == 'nur_zeigen':
            ex_['nur_zeigen'] = na_[1]
    ge_ = (geraete or geraete_lesen)(katalog, home) if GERAET_ZEUGE else None   # GERAET_ZEUGE_V1: None = keine Geraete der App -> wie V5
    ek_ = evcc_kanaele_lesen(katalog, home)   # EVCC_KANAL_V1
    if ek_:
        ex_['evcc_kanaele'] = ek_
    ef_ = evcc_frist_lesen(katalog, home, jetzt)   # TEST_FRIST_EVCC_V1
    if ef_:
        ex_['evcc_frist'] = ef_
    geraete_regel(ge_ is not None or bool(ek_) or bool(ef_))
    if ge_ is not None:
        ex_['geraete'] = ge_
        if LADESCHALTER_KANAL and any(isinstance(g_, dict) and g_.get('ladeschalter') for g_ in ge_):   # WAECHTER_V10: Absicht und Not-Aus fuer den Ladeschalter
            sh_ = os.environ.get('MOTOR_STELLER_HOME') or ''
            sh_ = sh_ if os.path.isabs(sh_) else (home or heim())
            ex_['absicht_stellwege'] = ladeschalter_absicht(os.path.join(sh_, 'verteiler', 'absicht.json'), jetzt)
            ex_['not_aus'] = os.path.lexists(os.path.join(home or heim(), 'motor', 'not_aus.json'))
    sh_ = os.environ.get('MOTOR_STELLER_HOME') or ''
    al_ = absicht_lage(os.path.join(sh_ if os.path.isabs(sh_) else (home or heim()), 'verteiler', 'absicht.json'), jetzt)   # ABSICHT_GROSS_V1
    if al_ is not None:
        ex_['absicht_lage'] = al_
    sk_ = sperre_lage(home or heim(), any(g_.get('stellweg') == 'sg_ready' and g_.get('scharf') is True for g_ in ge_ or [])) if ge_ or ek_ else None
    if sk_:
        ex_['sperre_lage'] = sk_   # VORGABE_FEHLT_V1
    pl_ = plan_lage_app(home, jetzt)
    if pl_:
        ex_['plan_lage'] = pl_   # PLAN_LAGE_V1
    if WAERME_FEHLT:
        wf_ = waerme_fehlt_haus(katalog, next((g_ for g_ in ge_ or [] if g_.get('stellweg') == 'sg_ready'), None), lambda: L0.s(L0.n_opt('regler.wp_puffer_ziel_temp')))
        if wf_ is not None:
            ex_[WAERME_FEHLT_MERKER] = wf_
    sh_ = os.environ.get('MOTOR_STELLER_HOME') or ''
    lf_ = laden_fehlt_haus(katalog, home, sh_ if os.path.isabs(sh_) else home, jetzt)   # LADEN_FEHLT_V1
    lw_ = last_wartet(sh_ if os.path.isabs(sh_) else home, jetzt)
    if lw_:
        ex_['last_wartet'] = lw_   # ANSCHLUSS_LAST_V1
    if lf_ is not None:
        ex_[LADEN_FEHLT_MERKER] = lf_
    ea_ = evcc_abgleich_lesen(L0, katalog, home, sh_ if os.path.isabs(sh_) else home)
    if ea_:
        ex_['evcc_abgleich'] = ea_   # EVCC_ABGLEICH_V1
    if ZEUGE_APP and wer_ == 'integration':
        ex_.update(zeuge_app(home, sh_ if os.path.isabs(sh_) else home, jetzt, katalog, ge_, ce))   # ZEUGE_APP_V1
        if not (ge_ or ek_) and ex_.pop('stellt_akku', False):   # ein Haus nur mit Akku am Wechselrichter: auch dort kann eine der Sperr-Dateien kaputt sein
            sk_ = sperre_lage(home, False)
            if sk_:
                ex_['sperre_lage'] = sk_
    L = Lage(Z, jetzt, namen, katalog, vorher=vortakt_v4(vorher, L0), extra=ex_)
    L.melder = wer_   # OHNE_RECHNER_V1
    L.evcc_da = (os.environ if env is None else env).get('ES_EVCC') != 'nein'   # start.py: gibt es eine evcc-Adresse?
    erg = rechne(L)
    herb = rechne_hinweise(L, liste_befunde(erg))
    stand = stand_rechnen(L, erg, herb)
    jung_ = junge_befunde(stand)   # UNREIF_GELB_V1: vor dem Schreiben -- MELDUNG_NACH_V1 nimmt die Reife zurueck, wenn HA den Sensor nicht annimmt
    v = vergleich(erg, None, L, vorher, herb, None)   # V4: kein YAML mehr zum Vergleich (der Sensor ist der eigene)
    pub = {'ok': False, 'grund': None}
    try:
        if not (meldet_frei() if frei is None else frei):   # REIF_OHNE_NAME_V1: erst die Freigabe, dann der Name -- ohne Standort-Tabelle (App ohne Rechner) warf der Name, und nichts wurde je reif
            pub['grund'] = 'nicht freigegeben (%s fehlt) -- rechnet nur' % MELDE_DATEI
        elif yaml_lebt(L0):   # nie zwei Schreiber: steht der Sensor noch aus dem YAML (frisch, ohne quelle motor), schreibt der Motor nicht
            pub['grund'] = 'YAML-Sensor lebt noch -- nicht geschrieben'
        else:
            eid = L.n('systemcheck')
            zst, at = sensor_attrs(L, stand)
            (setze or ha_setzen)(eid, zst, at)
            pub['ok'] = True
    except Exception as e:
        pub['grund'] = '%s: %s' % (type(e).__name__, str(e)[:120])
    if not pub['ok'] and pub['grund'] and not pub['grund'].startswith(('nicht freigegeben', 'YAML-Sensor lebt')):
        stand['befund_reif'] = L.vorher_liste('befund_reif')   # MELDUNG_NACH_V1: nicht geschrieben -> nichts gilt als gemeldet, der naechste Takt meldet es
        stand['befund_neu'] = []
    d = dict(kopf, ok=True, grund=None, hinweise=fehl, yaml={'lesbar': False, 'grund': 'V4: der Sensor ist der eigene'}, zustaende=len(Z),
             saat=L.vorher.get('saat'), stand=stand, gesendet=pub, **v)
    if ea_ and (jetzt - ts(ea_['stand'], 0)) / 60 <= S['evcc_max_min']:
        d['evcc_abgleich'] = {k: ea_[k] for k in ('stand', 'auto', 'preisgrenze', 'preis', 'pv')}   # Leser: motor.py zugang_schreiben (Konfigurieren, Zugaenge der App)
    d['meldet'] = pub['ok']
    d['anzeige'] = dict(anzeige_teil(stand), jung=[worte(t) for t in jung_])   # OHNE_RECHNER_V1: die Texte in der Wortliste fuer die Integration (Systemcheck-Sensor, Melder)
    d['je_geschrieben'] = d['je_geschrieben'] or pub['ok']
    d['dauer_s'] = round(time.time() - t0, 2)
    schreibe_atomar(pfad, d)
    return d, pfad


def zeile(d):
    if not d.get('ok'):
        return 'WAECHTER %s FEHL %s' % (VERSION, d.get('grund'))
    z = d['zahlen']
    return ('WAECHTER %s %s regeln %d hinweise %d befund %d nicht_pruefbar %d gleich %d anders %d (stehend %d) offen %d . yaml %d+%d ohne_regel %d mehrdeutig %d . %.1f s'
            % (VERSION, d['gerechnet_um'][11:19], z['regeln'], z.get('hinweise', 0), z['befund'], z['nicht_pruefbar'], z['gleich'], z['anders'], z['anders_stehend'],
               z['offen'], z['yaml_befunde'], z.get('yaml_hinweise', 0), z['yaml_ohne_regel'], z['yaml_mehrdeutig'], d.get('dauer_s') or 0))


def auszug_zustaende(aus):
    """Zustands-Auszug (eingang/zustaende.json: state, last_updated, unit_of_measurement ...) -> Form von /api/states (wie waechter_stand)"""
    Z = {}
    for e, v in aus.items():
        if not isinstance(v, dict):
            continue
        if 'attributes' in v:
            Z[e] = dict(v)
        else:
            lu = v.get('last_updated') or '2026-11-10T09:07:06+00:00'
            Z[e] = {'state': v.get('state'), 'last_updated': lu, 'last_changed': lu,
                    'attributes': {k: v[k] for k in ('unit_of_measurement', 'device_class', 'state_class', 'friendly_name') if k in v}}
    return Z


def nachlauf(min_ab, home=None, jetzt=None):
    """ein-Nachlauf: 'NACHLAUF ANDERS n ...' -- rc 0 erst, wenn der Waechter seit min_ab Minuten laeuft, frisch ist und kein Vergleich stehend anders ist"""
    pfad = os.path.join(home or heim(), AUSGABE)
    jetzt = time.time() if jetzt is None else jetzt
    d = vorher_lesen(pfad)
    if d is None:
        print('NACHLAUF FEHL: keine Datei der Fassung %s' % DATEI_FASSUNG)
        return 1
    seit = (jetzt - ts(d.get('erster_lauf'), jetzt)) / 60
    alter = (jetzt - ts(d.get('gerechnet_um'), 0)) / 60
    z = d.get('zahlen') or {}
    print('NACHLAUF ANDERS %s (stehend %s) GLEICH %s OFFEN %s von %s Regeln . seit %.0f min, Datei %.0f min alt, ok %s . code %s'
          % (z.get('anders'), z.get('anders_stehend'), z.get('gleich'), z.get('offen'), z.get('regeln'), seit, alter, d.get('ok'), d.get('code')))
    if not d.get('ok') or alter > 12:
        return 1
    if seit < min_ab:
        return 1
    return 0 if z.get('anders_stehend') == 0 else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description='Waechter im Motor (lesend, parallel zum YAML)')
    ap.add_argument('--cron', action='store_true')
    ap.add_argument('--datei')
    ap.add_argument('--uhr')
    ap.add_argument('--namen')
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--nachlauf', type=float)
    ap.add_argument('--selbsttest', action='store_true')
    ap.add_argument('--mutanten', action='store_true')   # GERAET_ZEUGE_V1 (V6)
    a = ap.parse_args(argv)
    if a.selbsttest:
        return selbsttest()
    if a.mutanten:
        return mutanten()
    if a.nachlauf is not None:
        return nachlauf(a.nachlauf)
    if a.datei:
        with open(a.datei, encoding='utf-8') as f:
            Z = auszug_zustaende(json.load(f))
        namen, nf = namen_lesen(a.namen)
        kat, kf = katalog_laden()
        jetzt = ts(a.uhr) if a.uhr else time.time()
        L = Lage(Z, jetzt, namen, kat)
        erg = rechne(L)
        if a.json:
            print(json.dumps({k: v for k, v in erg.items()}, ensure_ascii=True, indent=1))
        else:
            for k, v in erg.items():
                print('%-20s %s %s' % (k, 'NP ' + v['np'] if v['np'] else ('JA ' if v['texte'] else 'nein'), ' | '.join(v['texte'])[:200]))
            print('DATEI regeln %d befund %d nicht_pruefbar %d%s' % (len(erg), sum(1 for v in erg.values() if v['texte']), sum(1 for v in erg.values() if v['np']),
                                                                     ''.join(' (%s)' % x for x in (nf, kf) if x)))
        return 0
    if a.cron:
        try:
            d, _ = lauf()
        except Exception:
            traceback.print_exc()
            print('WAECHTER %s FEHL Ausnahme' % VERSION)
            return 1
        print(zeile(d))
        return 0
    ap.print_help()
    return 2


def selbsttest_ladeschalter(ck, tmp, j):   # LADESCHALTER_KANAL_V1 (WAECHTER_V10)
    """die Absicht gilt wie im Rahmen (Fassung, Zeitstempel, status/plan_status, kein Verweis); geraete_lesen traegt den Ladeschalter nur mit ziel.speicher"""
    p = os.path.join(tmp, 'absicht_ls.json')
    def schreib(**k):
        d = {'fassung': 'ABSICHT_V1', 'stand': iso(j - 120), 'status': 'OK', 'plan_status': 'OK', 'stellwege': {'ding_lader': {'status': 'OK', 'zeilen': []}}}
        d.update(k); json.dump(d, open(p, 'w'))
    schreib()
    ck(isinstance(ladeschalter_absicht(p, j), dict) and 'ding_lader' in ladeschalter_absicht(p, j), 'Ladeschalter: frische Absicht gilt')
    for wie, k in (('alt (31 min)', {'stand': iso(j - 31 * 60)}), ('Zukunft (6 min)', {'stand': iso(j + 360)}), ('fremde Fassung', {'fassung': 'ABSICHT_V0'}),
                   ('status FEHLER', {'status': 'FEHLER: x'}), ('plan_status FEHLER', {'plan_status': 'FEHLER: y'}), ('ohne Zeitstempel', {'stand': None})):
        schreib(**k)
        ck(ladeschalter_absicht(p, j) is None, 'Ladeschalter: Absicht %s gilt nicht' % wie)
    schreib(); q = os.path.join(tmp, 'absicht_ls_verweis.json')
    if os.path.lexists(q):
        os.remove(q)
    os.symlink(p, q)
    ck(ladeschalter_absicht(q, j) is None and ladeschalter_absicht(os.path.join(tmp, 'fehlt.json'), j) is None, 'Ladeschalter: Verweis und fehlende Datei gelten nicht')
    # Zweitpruefer Paket 17 MUSS 1: die echte Zeilenform ueber Plaene (neu um Minute 7, Zeile ab Minute 7, dahinter das naechste Viertel), Takt alle 5 min
    q0 = float(int(j) - int(j) % 900)

    def sim(kontakt, gern, ablauf, mit_merker=True, lc_vor=3600):
        G = {'id': 'lader', 'name': 'Lader', 'stellweg': 'ding_lader', 'scharf': True, 'ladeschalter': {'kontakt': _LS_K, 'ablauf_s': ablauf, 'speicher': 'zusatzakku'}}
        mk, aus = {}, []
        for k in range(14):
            t = q0 + 60 + 300 * k
            qc = t - ((t - q0) % 900)
            pq = qc if t - qc >= 420 else qc - 900
            zl = ([{'ab': iso(pq), 'bis': iso(pq + 420), 'wort': 'aus'}, {'ab': iso(pq + 420), 'bis': iso(pq + 900), 'wort': 'gern'},
                   {'ab': iso(pq + 900), 'bis': iso(pq + 1800), 'wort': 'gern'}] if gern else [{'ab': iso(pq), 'bis': iso(pq + 1800), 'wort': 'aus'}])
            Zs = {_LS_K: {'entity_id': _LS_K, 'state': kontakt, 'attributes': {}, 'last_changed': iso(q0 - lc_vor), 'last_updated': iso(q0 - lc_vor)}}
            L = Lage(Zs, t, TAB_TEST, None, vorher={LADESCHALTER_MERKER: mk} if mit_merker else {},
                     extra={'geraete': [G], 'absicht_stellwege': {'ding_lader': {'status': 'OK', 'zeilen': zl}}, 'not_aus': False})
            aus.append(bool(r_speicher_ladeschalter(L)))
            mk = ladeschalter_merker(L)
        return aus

    def stetig(b):   # einmal da, dann ohne Luecke (die Reife braucht 15 min am Stueck)
        return True in b and all(b[b.index(True):])
    ba = sim('off', True, 600)
    ck(stetig(ba) and ba.index(True) <= 4, 'Ladeschalter (a) Treiber tot, Plaene neu um Minute 7: Befund kommt (Takt %s) und bleibt ohne Luecke %s' % (ba.index(True) if True in ba else '-', ba))
    for ab_ in (600, 900, 1800):
        bb = sim('on', False, ab_)
        ck(stetig(bb) and bb.index(True) <= ab_ // 300 + 1, 'Ladeschalter (b) an ohne Plan, Ablauf %d s: Befund kommt und bleibt ohne Luecke %s' % (ab_, bb))
    bm = sim('on', False, 900, lc_vor=0)
    ck(stetig(bm), 'Ladeschalter (b) Kontakt eben an (q0), Ablauf 900 s, mit Merker: stetig %s' % bm)
    bo = sim('on', False, 900, mit_merker=False, lc_vor=0)
    ck(not stetig(bo), 'Gegenprobe ohne Merker (Kontakt eben an, Zeilen je Plan neu): kein stetiger Befund -- der Merker traegt ihn %s' % bo)
    bg = sim('on', True, 600)
    ck(not any(bg), 'guter Tag: geplant und an ueber zwei Plaene -- nie ein Befund %s' % bg)
    # Nachpruefer Paket 17 SOLL B: Fallwechsel erbt nicht, Zwischentakt ohne Fall loescht, Geraet weg loescht; KANN C: nie vor last_changed
    GB = {'id': 'lader', 'name': 'Lader', 'stellweg': 'ding_lader', 'scharf': True, 'ladeschalter': {'kontakt': _LS_K, 'ablauf_s': 600, 'speicher': 'zusatzakku'}}

    def LB(t, kontakt, lc, zeilen, mk, geraete=True):
        Zs = {_LS_K: {'entity_id': _LS_K, 'state': kontakt, 'attributes': {}, 'last_changed': iso(lc), 'last_updated': iso(lc)}}
        return Lage(Zs, t, TAB_TEST, None, vorher={LADESCHALTER_MERKER: mk},
                    extra={'geraete': [GB] if geraete else [], 'absicht_stellwege': {'ding_lader': {'status': 'OK', 'zeilen': zeilen}}, 'not_aus': False})
    Lw = LB(j, 'on', j - 60, [{'ab': iso(j - 3600), 'bis': iso(j + 900), 'wort': 'aus'}], {'lader': {'a': iso(j - 3600)}})
    ck(ladeschalter_merker(Lw) == {'lader': {'b': iso(j - 60)}} and not r_speicher_ladeschalter(Lw),
       'SOLL B (i) a lange, jetzt b seit 1 min: der Merker traegt nur b ab dem Kontaktwechsel, kein Befund %s' % ladeschalter_merker(Lw))
    L1 = LB(j, 'on', j - 7200, [{'ab': iso(j - 600), 'bis': iso(j + 900), 'wort': 'gern'}], {'lader': {'b': iso(j - 3600)}})
    m1 = ladeschalter_merker(L1)
    L2 = LB(j + 300, 'on', j - 7200, [{'ab': iso(j + 240), 'bis': iso(j + 1200), 'wort': 'aus'}], m1)
    ck(m1 == {} and ladeschalter_merker(L2) == {'lader': {'b': iso(j + 240)}} and not r_speicher_ladeschalter(L2),
       'SOLL B (ii) Zwischentakt geplant (kein Fall) loescht den Merker; danach b neu ab der Zeile, kein Befund %s %s' % (m1, ladeschalter_merker(L2)))
    L3 = LB(j, 'on', j - 7200, [], {'lader': {'b': iso(j - 3600)}}, geraete=False)
    ck(ladeschalter_merker(L3) == {}, 'SOLL B (iii) Geraet weg: Merker weg %s' % ladeschalter_merker(L3))
    L4 = LB(j, 'on', j - 60, [{'ab': iso(j - 86400), 'bis': iso(j + 900), 'wort': 'aus'}], {'lader': {'b': iso(j - 86700)}})
    ck(not r_speicher_ladeschalter(L4) and ladeschalter_merker(L4) == {'lader': {'b': iso(j - 60)}},
       'KANN C alter Merker nach Stillstand, Kontakt seit 1 min an: kein Befund, seit = last_changed %s' % (r_speicher_ladeschalter(L4),))
    # WAECHTER_V11 LADESCHALTER_KURZ_V1 (KANN D): Mindestdauer an der Laenge der zusammenhaengenden gern-Zeilen; der Befund (a) steht bis 30 min weiter
    def gz(a_, b_):
        return {'ab': iso(j + a_), 'bis': iso(j + b_), 'wort': 'gern'}
    ck(ladeschalter_mindest((0, 480)) == 4.0 and ladeschalter_mindest((0, 240)) == 3.0 and ladeschalter_mindest((0, 1200)) == 10.0
       and ladeschalter_mindest((0, 3600)) == 10.0 and ladeschalter_mindest(None) == 10.0,
       'KURZ Mindestdauer: 8 min -> 4, 4 min -> 3 (Untergrenze), 20 und 60 min -> 10, ohne Block 10')
    ck(ladeschalter_block(GB, {'ding_lader': {'status': 'OK', 'zeilen': [gz(-900, -300), gz(-300, 300), {'ab': iso(j + 300), 'bis': iso(j + 600), 'wort': 'aus'},
                                                                         gz(600, 900)]}}, j) == (j - 900, j + 300),
       'KURZ Block: zusammenhaengende gern-Zeilen davor und danach, eine aus-Zeile trennt %s' % (ladeschalter_block(GB, {'ding_lader': {'status': 'OK',
       'zeilen': [gz(-900, -300), gz(-300, 300), {'ab': iso(j + 300), 'bis': iso(j + 600), 'wort': 'aus'}, gz(600, 900)]}}, j),))
    K1 = LB(j, 'off', j - 7200, [gz(-300, 180)], {})
    ck(bool(r_speicher_ladeschalter(K1)), 'KURZ (a) Zeilen 8 min, aus seit 5 min (Mindestdauer 4): Befund %s' % (r_speicher_ladeschalter(K1),))
    K2 = LB(j, 'off', j - 7200, [gz(-180, 300)], {})
    ck(not r_speicher_ladeschalter(K2), 'KURZ (a) Zeilen 8 min, aus seit 3 min: kein Befund')
    K3 = LB(j, 'off', j - 7200, [gz(-540, 1260)], {})
    K4 = LB(j, 'off', j - 7200, [gz(-660, 1140)], {})
    ck(not r_speicher_ladeschalter(K3) and bool(r_speicher_ladeschalter(K4)), 'KURZ (a) Zeilen 30 min: 9 min still, 11 min Befund (wie V10)')
    K5 = LB(j, 'off', j - 7200, [gz(-150, 90)], {})
    ck(not r_speicher_ladeschalter(K5), 'KURZ (a) Zeilen 4 min, aus seit 2,5 min (Untergrenze 3): kein Befund')
    mk5 = ladeschalter_merker(K1)
    ck(set((mk5.get('lader') or {})) == {'a', 'h', 'hk'} and mk5['lader']['h'] == iso(j) and mk5['lader']['hk'] == iso(j - 7200),
       'KURZ Merker beim ersten Befund: a, h (jetzt), hk (last_changed) %s' % mk5)

    def halte(t, kontakt='off', lc=j - 7200, zeilen=None, not_aus=False, mk=None):
        Zs = {_LS_K: {'entity_id': _LS_K, 'state': kontakt, 'attributes': {}, 'last_changed': iso(lc), 'last_updated': iso(lc)}}
        return Lage(Zs, t, TAB_TEST, None, vorher={LADESCHALTER_MERKER: mk5 if mk is None else mk},
                    extra={'geraete': [GB], 'absicht_stellwege': {'ding_lader': {'status': 'OK', 'zeilen': zeilen if zeilen is not None else [gz(-300, 180)]}},
                           'not_aus': not_aus})
    H1 = halte(j + 300)
    ck(bool(r_speicher_ladeschalter(H1)) and 'aus seit dem ersten Befund' in r_speicher_ladeschalter(H1)[0] and ladeschalter_merker(H1) == mk5,
       'KURZ Halten: Zeilen vorbei, Kontakt unveraendert aus -> der Befund steht weiter, Merker bleibt %s %s' % (r_speicher_ladeschalter(H1), ladeschalter_merker(H1)))
    ck(not r_speicher_ladeschalter(halte(j + 1860)) and ladeschalter_merker(halte(j + 1860)) == {}, 'KURZ Halten endet nach 30 min (Merker weg)')
    ck(not r_speicher_ladeschalter(halte(j + 600, lc=j + 400)), 'KURZ Halten endet, wenn der Kontakt seither geschaltet hat (last_changed neu)')
    ck(not r_speicher_ladeschalter(halte(j + 600, kontakt='on', lc=j + 400)), 'KURZ Halten: Kontakt jetzt an -> kein Befund (a)')
    ck(not r_speicher_ladeschalter(halte(j + 600, not_aus=True)), 'KURZ Halten endet mit Not-Aus')
    ck(not r_speicher_ladeschalter(halte(j + 600, mk={'lader': {'a': iso(j - 300)}})), 'KURZ ohne h im Merker (Stand V10): kein Halten')
    G0 = dict(GB, scharf=False)
    Zs0 = {_LS_K: {'entity_id': _LS_K, 'state': 'off', 'attributes': {}, 'last_changed': iso(j - 7200), 'last_updated': iso(j - 7200)}}
    L0 = Lage(Zs0, j + 600, TAB_TEST, None, vorher={LADESCHALTER_MERKER: mk5}, extra={'geraete': [G0], 'absicht_stellwege': None, 'not_aus': False})
    ck(not r_speicher_ladeschalter(L0), 'KURZ Halten endet, wenn das Geraet ausgeschaltet ist')

    def sim_kurz(kurz):   # eine Viertelstunde gern (der billigste Viertel), Treiber tot, Waechter alle 5 min ab Minute 1
        g_ = globals()
        alt_ = g_['LADESCHALTER_KURZ']
        g_['LADESCHALTER_KURZ'] = kurz
        try:
            mk, aus = {}, []
            for k in range(12):
                t = q0 + 60 + 300 * k
                zl = [{'ab': iso(q0), 'bis': iso(q0 + 900), 'wort': 'aus'}, {'ab': iso(q0 + 900), 'bis': iso(q0 + 1800), 'wort': 'gern'},
                      {'ab': iso(q0 + 1800), 'bis': iso(q0 + 3600), 'wort': 'aus'}]
                L = LB(t, 'off', q0 - 7200, zl, mk)
                aus.append(bool(r_speicher_ladeschalter(L)))
                mk = ladeschalter_merker(L)
            return aus
        finally:
            g_['LADESCHALTER_KURZ'] = alt_
    mkl = {}
    for t_ in [j - 3000 + 300 * k_ for k_ in range(10)]:   # eine Stunde gern, Treiber tot: Befund ab Minute 10; h bleibt beim ersten Befund
        Ll = LB(t_, 'off', j - 7200, [gz(-3600, 0)], mkl)
        mkl = ladeschalter_merker(Ll)
    Lz = LB(j + 600, 'off', j - 7200, [gz(-3600, 0)], mkl)
    ck(mkl.get('lader', {}).get('h') == iso(j - 3000) and not r_speicher_ladeschalter(Lz),
       'KURZ langer Block: h bleibt beim ersten Befund; 10 min nach dem Ende (h 60 min alt) steht nichts mehr %s' % (mkl,))
    sk = sim_kurz(True)
    lauf_ = max((len(x) for x in ''.join('1' if b else '0' for b in sk).split('0')), default=0)
    ck(lauf_ >= 5, 'KURZ ein Viertel gern, Treiber tot: der Befund steht >= 5 Takte am Stueck (reift in 15 min) %s' % sk)
    sv = sim_kurz(False)
    lauf_v = max((len(x) for x in ''.join('1' if b else '0' for b in sv).split('0')), default=0)
    ck(lauf_v < 4, 'Gegenprobe V10 (LADESCHALTER_KURZ aus): derselbe Viertel reift nie (%d Takte am Stueck) %s' % (lauf_v, sv))


def selbsttest_einrichtung_gilt(ck, tmp):   # EINRICHTUNG_GILT_V1
    import types
    d = os.path.join(tmp, 'einrichtung_gilt')
    os.makedirs(d)
    ov = json.dumps({'dinge_dazu': [{'id': 'spuel', 'geraet': {'name': 'Spuele'}}, {'id': 'pumpe_2', 'text': 'Pumpe', 'geraet': {}}, {'id': 'nur_gemessen'}]}).encode()

    def leg(overlay=ov, ist=None, grund=None, md=None):
        for n in os.listdir(d):
            os.remove(os.path.join(d, n))
        m = hashlib.md5(overlay or b'').hexdigest()[:8]
        if overlay is not None:
            open(os.path.join(d, 'anlage_app.json'), 'wb').write(overlay)
        json.dump({'app_overlay': {'md5': m if ist is None else ist}} if ist != '' else {}, open(os.path.join(d, 'anlage.json'), 'w'))
        if grund is not None:
            json.dump({'md5': md or m, 'grund': grund}, open(os.path.join(d, 'standort_lage.json'), 'w'))
        x = einrichtung_lage(d)
        return x, r_einrichtung_gilt(types.SimpleNamespace(extra={} if x is None else {'einrichtung': x}))
    ck(leg(None) == (None, []) and leg() == (None, []) and leg(grund='alt') == (None, []) and einrichtung_lage(os.path.join(d, 'x')) is None,
       'EINRICHTUNG_GILT_V1: ohne Aenderungen oder wenn sie gelten still, auch mit einer alten Lage')
    B_ = 'neuer Befund am Standort mit Overlay: '
    x, t = leg(ist='', grund=B_ + 'Ding spuel: kennwerte falsch')
    ck(x['geraete'] == {'spuel': 'Spuele', 'pumpe_2': 'Pumpe'} and len(t) == 1 and 'es passt nicht: Spuele. ' in t[0] and 'die Geraete von dort' in t[0] and leg(ist='ffffffff', grund=B_ + 'Ding spuel: x')[1] == t,
       'EINRICHTUNG_GILT_V1: nennt das Geraet, das nicht passt (%s)' % t)
    ck('es passt nicht' not in leg(ist='', grund=B_ + 'Ding spuel_alt: x')[1][0] and leg(ist='', grund='T4: y')[1][0].endswith('Grund: T4: y') and leg(ist='', grund='alt', md='0')[1][0].endswith('Grund: unbekannt'),
       'EINRICHTUNG_GILT_V1: sonst der Grund, nur zu dieser Datei')
    ck('Sicherung' in leg(b'{halb', '')[1][0] and 'Geraete' not in leg(b'{halb', '')[1][0], 'EINRICHTUNG_GILT_V1: beschaedigte Datei')
    ck('Geraete' not in leg(b'{"ziele": {"a": 1}}', '', 'x')[1][0], 'EINRICHTUNG_GILT_V1: ohne hinzugefuegte Geraete')
    lang = json.dumps({'dinge_dazu': [{'id': 'a%d' % i, 'geraet': {'name': 'N' * 60}} for i in range(3)]}).encode()
    T = [leg(lang, '', B_ + 'Ding a0: x; Ding a1: y; Ding a2: z')[1][0], leg(lang, '', 'g' * 300)[1][0], leg(b'{', '')[1][0]]
    ck(all(len(worte(t_)) <= 220 for t_ in T) and len({merk_schluessel(t_) for t_ in T}) == 1, 'EINRICHTUNG_GILT_V1: jeder Text passt in die Meldung, eine Meldung (%s)' % [len(worte(t_)) for t_ in T])


    class OA(KatAttrappe):
        def ordner(self):
            return d
    leg(ist='', grund='x')
    e, _p = lauf(home=os.path.join(d, 'home'), jetzt=1.9e9, lies=lambda: {'x.y': {'state': '1'}}, namen={}, katalog=Katalog(OA()), setze=lambda *a_: None, frei=False, geraete=lambda k_, h_: None,
                 env={'ES_IN_APP': '1', 'ES_RECHNER': 'nein'})
    ck(any(t_.startswith('Spaetere Aenderungen') for t_ in e['stand']['befunde']) and any('gelten nicht' in t_ for t_ in e['anzeige']['befunde']), 'EINRICHTUNG_GILT_V1: im Lauf ein Befund')


def selbsttest_waerme_fehlt(ck, tmp, j):   # WAERME_FEHLT_V1 (WAECHTER_V17)
    """wo die Regel gilt, und der Merker im ganzen Lauf: ohne Freigabe oder mit Ziel nie steht nichts im Stand"""
    class A(KatAttrappe):
        vorlauf_, max_, ziel_, er, sp, angabe_, schalten, sonst = None, None, 'nach_preis', None, None, None, {'art': 'wp', 'griffe': {'sperren': [1]}}, []

        def ziel(self, n):
            return self.ziel_

        def regler_angabe(self, k):
            return self.angabe_

        def angabe(self, p, n):
            return {('haus', 'vorlauf_frost_c'): self.vorlauf_, ('puffer', 'max_c'): self.max_}[p, n]

        def geraet(self, i):
            return {'wp': {'schalten': self.schalten}}[i]

        def nur_gezeigt(self):
            return [{'haelt': h_, 'nach': n_} for h_, n_ in self.sonst]

        def dinge(self, art=None):
            return {'waermeerzeuger': [{'platz': 'waermepumpe', 'id': 'wp', 'kennwerte': {}}] if self.er is None else self.er,
                    'waermespeicher': [{'platz': 'haus', 'id': 'eg'}, {'platz': 'puffer', 'id': 'puf'}] if self.sp is None else self.sp}[art]
    geraet = lambda **k: dict({'id': 'wp', 'stellweg': 'sg_ready', 'scharf': True, 'kanal': 'k'}, **k)   # noqa: E731

    def haus(g=geraet(), regler=None, **k):
        a = A()
        for n, x in k.items():
            setattr(a, n, x)
        return waerme_fehlt_haus(Katalog(a), g, regler)
    wp = lambda **k: [{'platz': 'waermepumpe', 'id': 'wp', 'kennwerte': k}]   # noqa: E731
    ck(haus() == {'deckel_c': 45.0, 'holz': False, 'kanal': 'k'}, 'waerme_fehlt: gilt mit Puffer, Netzstrom nach Preis und Freigabe (Ladeziel 50 ohne Angabe)')
    ck([haus(angabe_=48.0)['deckel_c'], haus(regler=lambda: '55')['deckel_c'], haus(angabe_=48.0, regler=lambda: '55')['deckel_c'], haus(regler=lambda: 'unavailable')['deckel_c'], haus(angabe_=76.0)['deckel_c'], haus(angabe_=24.0)['deckel_c']]
       == [43.0, 50.0, 43.0, 45.0, 45.0, 45.0], 'waerme_fehlt: Ladeziel aus der Angabe, sonst dem Regler, sonst 50 C')
    ck([haus(vorlauf_=v_)['deckel_c'] for v_ in (None, 35.0, 48.0, 55.0, 70.0)] + [haus(vorlauf_=55.0, angabe_=48.0)['deckel_c'], haus(vorlauf_=55.0, regler=lambda: '52')['deckel_c']] == [45.0, 45.0, 48.0, 55.0, 55.0, 43.0, 47.0],
       'waerme_fehlt: ohne Ladeziel dieselbe Vorgabe wie im Plan, 5 K ueber dem Vorlauf bei Frost, zwischen 50 und 60 C')
    ck([haus(vorlauf_=v_, max_=x_)['deckel_c'] for v_, x_ in ((55.0, 55.0), (70.0, 75.0), (55.0, 45.0))] == [50.0, 55.0, 45.0], 'waerme_fehlt: die Vorgabe bleibt unter der Hoechsttemperatur des Puffers, mindestens 50 C')
    ck([haus(er=wp() + [{'platz': p_, 'id': 'x'}])['holz'] for p_ in ('holzkessel', 'heizstab')] == [True, False], 'waerme_fehlt: Holzkessel erkannt, ein Heizstab ist keiner')
    ck([haus(None), haus(geraet(scharf=False)), haus(geraet(id='fremd')), haus(ziel_='nie'), haus(ziel_='grundbedarf'), haus(er=[]), haus(sp=[{'platz': 'haus', 'id': 'eg'}]), haus(er=wp(speicher='ww')), haus(er=wp(speicher='puf2')),
        waerme_fehlt_haus(None, geraet())] == [None] * 10, 'waerme_fehlt: gilt nicht ohne Geraet oder Freigabe, mit Ziel nie, ohne Waermepumpe, ohne Puffer, nur fuers Warmwasser oder einen anderen Puffer')
    ck([haus(schalten={'art': 'schalter', 'griffe': {'sperren': [1]}}), haus(schalten={'art': 'wp', 'griffe': {'anheben': [1]}}), haus(schalten={'art': 'wp', 'griffe': {'sperren': []}}), haus(schalten={'art': 'wp'})] == [None] * 4,
       'waerme_fehlt: gilt nicht, wo die App die Waermepumpe nicht sperren kann')
    ck([haus(sonst=[(h_, n_)]) is None for h_, n_ in ((True, ['puf']), (True, ['puffer']), (True, ['eg']), (True, ['ww', 'haus']), (True, ['ww']), (False, ['puf', 'eg']))] == [True] * 4 + [False] * 2,
       'waerme_fehlt: gilt nicht, wo eine andere Heizung Puffer oder Haus von selbst warm haelt; Warmwasser allein und ein Ofen von Hand zaehlen nicht')
    sil_ = dt.datetime(2026, 12, 31, 20, 0).timestamp()
    ck([_holz_nah(sil_, [x]) for x in ('01.01. 02:00', '01.01. 08:01', '31.12. 21:00', '29.02. 21:00')] + [_holz_nah(sil_ + 5 * 3600, ['31.12. 23:59']), _holz_nah(sil_ + 4.5 * 3600, ['31.12. 23:59']), _holz_nah(sil_, None)]
       == [True, False, True, False, False, True, False] and _holz_nah(sil_ + 5 * 3600, ['31.12. 23:59', '01.01. 00:30']), 'waerme_fehlt: Holzladungen ueber den Jahreswechsel')
    ck(haus(er=wp(speicher='ww, puf')) is not None, 'waerme_fehlt: Warmwasser zuerst, dann Puffer')
    global WAERME_FEHLT
    WAERME_FEHLT = False
    try:
        ck(haus() is None, 'waerme_fehlt: der Rueckweg schaltet sie ab')
    finally:
        WAERME_FEHLT = True
    L_ = Lage({}, j, TAB_TEST, None)
    L_._c[WAERME_FEHLT_MERKER] = {'an': True}
    ck(len(r_waerme_fehlt(L_)[0]) <= 220, 'waerme_fehlt: der Text passt ungekuerzt in die Meldung')
    L_._c[WAERME_FEHLT_MERKER] = {'an': True, 'kalt': True}
    ck(len(r_waerme_fehlt(L_)[0]) <= 220, 'waerme_fehlt: auch der Text zum Raum')
    L_._c[WAERME_FEHLT_MERKER] = {'an': False, 'steht': True}
    ck(len(r_waerme_fehlt(L_)[0]) <= 220, 'waerme_fehlt: auch der Text zur Waermepumpe, die von selbst steht')
    L_._c[WAERME_FEHLT_MERKER] = {'an': True, 'kalt': True}
    for r_wf, n_ in (('alle', 0), ('not_aus', 1), (None, 1)):   # NUR_ZEIGEN_V1: im Not-Aus ohne Waermepumpe stellt die App sie weiter
        L_.extra['sperre_lage'] = {'ruht': r_wf}
        ck(len(r_waerme_fehlt(L_)) == n_, 'waerme_fehlt: die App stellt nichts mehr (%s)' % r_wf)
    del L_.extra['sperre_lage']
    R_, t0_ = None, j - j % 86400 + 7200
    for k_ in range(10 * 24):   # RAUM_FEHLT_V1: zehn Tage, nachts 19, am Tag 21 C
        R_ = _raum_merken(R_, 19.0 if dt.datetime.fromtimestamp(t0_ + 3600 * k_).hour < 6 else 21.0, t0_ + 3600 * k_)
    m_ = t0_ + 3600 * 239
    m_ -= dt.datetime.fromtimestamp(m_).hour * 3600
    ck(len(R_['tage']) == 1 + WAERME_FEHLT_RAUM_TAGE[1] and [_raum_ueblich(R_, m_ + 3600 * h_) for h_ in (3, 10)] == [19.0, 21.0] and len(json.dumps(R_)) < 1500, 'waerme_fehlt: das Uebliche je Tageszeit aus den letzten sieben Tagen (%s)' % len(json.dumps(R_)))
    ck(_raum_merken(R_, None, m_)['tage'] == R_['tage'] and _raum_merken(None, None, m_) == {'tage': {}, 'fort': None} and _raum_merken('x', 20.0, m_)['wert'] == 20.0, 'waerme_fehlt: ein toter Fuehler loescht nichts')
    # die Auskunft kommt vom echten Treiber: seine kanal.json, nicht eine, die sich dieser Test ausdenkt
    from basis import wp_ha
    p_ = wp_ha.Probelauf(os.path.join(tmp, 'waerme_fehlt_treiber'))
    frei_, kanal_ = p_.minuten(2, 'normal'), p_.minuten(2, 'gesperrt')
    ck(isinstance(kanal_, dict) and [k_.get('sperre_steht') for k_ in (frei_, kanal_)] == [False, True] and -60 <= p_.h.t - ts(kanal_['stand'], 0) <= 60, 'waerme_fehlt: der echte Treiber sagt, ob die App sie sperrt, und wann (%s)' % kanal_)
    h, a = os.path.join(tmp, 'waerme_fehlt'), A()
    kat, spec = Katalog(a), fall_spec(_wf(oben='45.5', vt=_WF_K('35/65'), wm={'t_aussen': [-5.0] * 48, 'waermebedarf_kwh': [3.0] * 48}, **{'regler.wp_puffer_ziel_temp': {'s': '55'}}), TAB_TEST)
    merk_ = lambda *a_, **k_: {x_: waerme_fehlt_stand(fall_lage(_ws(*a_, **k_), TAB_TEST, kat, j))[x_] for x_ in ('steht_ab', 'kuehl_ab', 'steht')}   # noqa: E731
    ck([merk_(kanal={'sperre_steht': True}), merk_(8100), merk_(raum=19.6)] == [{'steht_ab': None, 'kuehl_ab': None, 'steht': False}, {'steht_ab': j - 8100, 'kuehl_ab': None, 'steht': False}, {'steht_ab': j - 8160, 'kuehl_ab': None, 'steht': False}],
       'waerme_fehlt: haelt die App sie an, beginnt die Zeit danach neu; ist es kurz so warm wie sonst, auch die des kuehlen Hauses')
    os.makedirs(h)
    g = geraet()

    def takt(n, *fehlt, schwankt=False, raum=None, urlaub=False):
        a.fehlt = set()
        z, t = baue_zustaende(spec, j, TAB_TEST, kat), j + 300 * n
        for e in (kat.ent('aus.verteiler'), kat.ent('aus.waermeplan_48h')):
            z[e]['last_updated'] = iso(t - 60)
        z[kat.ent('aus.verteiler')]['attributes']['holz_ladung']['raum_c'] = raum
        z[kat.ent('aus.verteiler')]['attributes']['urlaub'] = {'aktiv': urlaub}
        if schwankt:
            z[kat.ent('wp.verdichter')]['last_changed'] = iso(t - 60)
        a.fehlt = set(fehlt)
        g['kanal'] = dict(kanal_, stand=iso(t - 30))
        d, _ = lauf(home=h, jetzt=t, lies=lambda: z, namen=TAB_TEST, katalog=kat, ce=lambda e: None, setze=lambda *x: None, frei=True, geraete=lambda k, hh: [{'id': 'x', 'name': 'x', 'stellweg': 'ding_x', 'scharf': True, 'kanal': g['kanal']}, g])
        return d['stand']
    g['scharf'] = False
    ck(WAERME_FEHLT_MERKER not in takt(0), 'waerme_fehlt: ohne Freigabe kein Merker')
    g['scharf'] = True
    st_ = [takt(n) for n in range(1, 4)]
    ck([round(sum(x[WAERME_FEHLT_MERKER]['std'].values())) for x in st_] == [0, 5, 10] and st_[2][WAERME_FEHLT_MERKER]['an'] is False and st_[2]['fehler'] == [], 'waerme_fehlt: der Merker waechst je Takt, das Ladeziel kommt aus Home Assistant (%s)' % [x.get(WAERME_FEHLT_MERKER) for x in st_])
    for r_ in ('puffer.oben_c', 'wp.verdichter'):   # ein Haus ohne diese Rolle: nicht pruefbar, der Merker bleibt, und im Stand steht kein Fehler
        x = takt(4, r_)
        ck(x[WAERME_FEHLT_MERKER] == st_[2][WAERME_FEHLT_MERKER] and not any(WAERME_FEHLT_MERKER in f for f in x['fehler']), 'waerme_fehlt: ohne %s kein Fehler (%s)' % (r_, x['fehler']))
    st_ = [takt(n) for n in range(4, 30)]
    da = [any(t.startswith(_WF_TEXT) for t in x['befunde']) for x in st_]
    ck(da == [n >= 25 for n in range(4, 30)] and sum(len([t for t in x['befund_neu'] if t.startswith(_WF_TEXT)]) for x in st_) == 1, 'waerme_fehlt: nach zwei Stunden der Befund, genau einmal neu (%s)' % da)
    ab_ = [takt(n, schwankt=True)[WAERME_FEHLT_MERKER]['aus_ab'] for n in (30, 33)]
    ck(ab_ == [st_[-1][WAERME_FEHLT_MERKER]['aus_ab'], j + 300 * 33 - 60], 'waerme_fehlt: seit wann sie steht, merkt er sich ueber neue Meldungen der Leistung hinweg, aber nicht ueber eine Luecke (%s)' % ab_)
    st_.append(takt(34))
    d_ = [takt(n, schwankt=True)[WAERME_FEHLT_MERKER] for n in range(400, 412)]   # anderthalb Tage spaeter, nichts mehr gezaehlt: die Leistung schwankt von der ersten Meldung an
    ck({x['aus_ab'] for x in d_} == {j + 300 * 400 - 60} and [round(sum(x['std'].values())) for x in d_[:6] + d_[-1:]] == [0] * 6 + [30], 'waerme_fehlt: auch wo der Verdichter nur aus einer schwankenden Leistung kommt, zaehlt es nach 30 min (%s)' % d_[-1])
    st_.append(takt(412))
    echt = globals()['_waerme_fehlt_jetzt']
    globals()['_waerme_fehlt_jetzt'] = lambda *a_: 1 / 0
    try:
        x = takt(413)
    finally:
        globals()['_waerme_fehlt_jetzt'] = echt
    ck(x[WAERME_FEHLT_MERKER] == st_[-1][WAERME_FEHLT_MERKER] and any(WAERME_FEHLT_MERKER in f for f in x['fehler']), 'waerme_fehlt: ein Fehler in der Regel steht im Stand und kostet den Merker nicht (%s)' % x['fehler'])
    x = [takt(n, raum=w_)[WAERME_FEHLT_MERKER]['raum'] for n, w_ in ((414, 20.0), (415, 20.0), (416, 19.9), (417, None))]
    ck([y.get('wert') for y in x] == [20.0, 20.0, 19.9, 19.9] and x[0]['seit'] == x[1]['seit'] < x[2]['seit'] == x[3]['seit'] and [z_ for w_ in x[3]['tage'].values() for z_ in w_ if z_ is not None][-1] == 19.9,
       'waerme_fehlt: der Raum steht je Stunde im Merker (%s)' % x[3])
    vor_, x = x[3], [takt(n, raum=17.0, urlaub=n == 418)[WAERME_FEHLT_MERKER]['raum'] for n in (418, 419)]
    ck(x[0]['tage'] == vor_['tage'] and x[0]['wert'] == 19.9 and x[1]['wert'] == 17.0 and [z_['fort'] for z_ in x] == [j + 300 * 418] * 2, 'waerme_fehlt: im Urlaub merkt er sich nur, wann zuletzt Urlaub war (%s)' % x)
    a.ziel_ = 'nie'
    ck(WAERME_FEHLT_MERKER not in takt(420), 'waerme_fehlt: Ziel nie (Referenzstandort) -> kein Merker')


def selbsttest_absicht_gross(ck, tmp, j):   # ABSICHT_GROSS_V1: die Datei des Verteilers lesen
    p = os.path.join(tmp, 'absicht_gross.json')

    def lies(**k):
        with open(p, 'w', encoding='utf-8') as f:
            json.dump(dict({'fassung': 'ABSICHT_V1', 'stand': iso(j - 60), 'status': 'OK', 'plan_status': 'OK', 'stellwege': {'a': {'status': 'OK', 'zeilen': []}}}, **k), f)
        return absicht_lage(p, j)
    r = lies()
    ck(r == {'bytes': os.path.getsize(p), 'eng': False, 'fehler': None, 'weg': []} and lies(ohne_begruendung=True)['eng'] is True, 'absicht_gross: guter Plan (%s)' % r)
    r = lies(stellwege={'a': {'status': 'OK'}, 'b': {'status': 'FEHLER: 900 B, zu gro\u00df f\u00fcr die Absicht'}, 'c': {'status': 'FEHLER: Geraet: x'}})
    ck(r['weg'] == ['b'], 'absicht_gross: nur die herausgefallenen Stellwege (%s)' % r)
    r = lies(status='FEHLER: ValueError: y', stellwege={})
    ck(r['fehler'] == 'FEHLER: ValueError: y', 'absicht_gross: nicht gebildet (%s)' % r)
    r = [lies(plan_status='FEHLER: x', status='FEHLER: Plan nicht OK'), lies(stand=iso(j - 1900)), lies(stand=None), lies(fassung='X'), absicht_lage(os.path.join(tmp, 'gibt_es_nicht.json'), j)]
    ck(r == [None] * 5, 'absicht_gross: schlechter, alter oder kein Plan gehoert den anderen Regeln (%s)' % r)
    eins, zwei = ('Der Plan ist zu gross, einige Geraete stehen ohne Auftrag: ' + x + ' -- nicht' for x in ('Boiler', 'Pumpe, Akku'))
    ck(merk_schluessel(worte(eins)) == merk_schluessel(worte(zwei)), 'absicht_gross: wechselt die Liste, bleibt es dieselbe Meldung')
    teile = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'verteiler_teile')
    if os.path.isdir(teile):   # beim Bau: dieselbe Grenze und derselbe Text wie im Verteiler
        neu = max((x for x in os.listdir(teile) if re.match(r'v\d+$', x)), key=lambda x: int(x[1:]))
        with open(os.path.join(teile, neu, 'vt_08_absicht.py'), encoding='utf-8') as f:
            t = f.read()
        ck(re.search(r'^_AB_DATEI_MAX_B = %d\b' % ABSICHT_DATEI_MAX_B, t, re.M) is not None and 'zu gro\\u00df f\\u00fcr die Absicht' in t and ABSICHT_WARN_B < ABSICHT_DATEI_MAX_B, 'absicht_gross: Grenze und Text wie im Verteiler')


def _vf_kanaele(ordner):
    """{Lage: kanal.json} aus dem echten Rahmen aller Treiber (basis/treiber.py): was steht darin, wenn der Auftrag gilt, wenn er fehlt, und wenn die App mit Absicht nicht stellt"""
    from basis import treiber as TR, wp_ha
    T0, aus = dt.datetime.fromtimestamp(1798714860.0, dt.timezone.utc).astimezone(), {}
    vor = lambda m: T0 - dt.timedelta(minutes=m)   # noqa: E731
    gut, env = [TR._zeile(T0, 20, 'halten', {'entladen_max_w': 0})], os.environ.get(TR.MOTOR_ORDNER_ENV)
    scharf = lambda an: json.dumps({'fassung': TR.SCHARF_FASSUNG, 'stellwege': {'hausakku': {'scharf': an, 'seit': TR.iso(vor(60)), 'von': 'Test', 'grund': 't'}}})   # noqa: E731

    def lage(name, stand=T0, zeilen=gut, roh=None, motor=None, steller='eigen', an=True, schutz=(), sw='hausakku', geraet=None, **k):
        d = os.path.join(ordner, name)
        mo, tr, ap = os.path.join(d, 'motor'), os.path.join(d, 'treiber'), os.path.join(d, 'absicht.json')
        for x in (mo, os.path.join(tr, sw)):
            os.makedirs(x)
        open(os.path.join(tr, sw, TR.MARKER), 'w').close()
        os.environ[TR.MOTOR_ORDNER_ENV] = mo
        for n, t in dict(motor or {}).items():
            with open(os.path.join(mo, n), 'w') as f:
                f.write(t)
        if roh is None:
            TR._absicht(ap, stand, zeilen, **k)
        elif roh:
            with open(ap, 'w') as f:
                f.write(roh)
        g = TR._Attrappe(woerter=('frei', 'halten', 'gesperrt'))
        for a, w in (geraet or {}).items():
            setattr(g, a, w)
        r = TR.lauf(sw, g, an, {'name': sw, 'platz': sw, 'steller': steller, 'normal': {'wort': 'frei', 'zusatz': {}, 'text': 'x'}, 'schutz': [{'name': x} for x in schutz]},
                    {x: (lambda so, la: (True, 'zu viel')) for x in schutz}, tr, ap, T0)
        aus[name] = TR.json_lesen(os.path.join(tr, sw, 'kanal.json'))[0] or r
    try:
        lage('gut')
        lage('schutz', schutz=('stopp_bei_netzbezug',))
        lage('schatten', an=False, roh='')
        lage('empfehlung', steller='niemand', roh='')
        lage('not_aus', motor={'not_aus.json': json.dumps({'fassung': TR.NOT_AUS_FASSUNG, 'seit': TR.iso(vor(60)), 'von': 'Test'})})
        lage('ausgeschaltet', motor={'scharf.json': scharf(False)})
        lage('eingeschaltet', motor={'scharf.json': scharf(True)})
        lage('zu_gross', sw_status='FEHLER: 900 B, zu gro\u00df f\u00fcr die Absicht', zeilen=[])
        lage('kein_ding', sw_status='AUS: kein Hausakku', zeilen=[])
        lage('wp_haelt', sw='sg_ready', roh='', geraet={'vorrang': lambda a, ga, t: (wp_ha.angehalten_absicht(t, {'grund': 'Waermepumpe angehalten'}), 'Waermepumpe angehalten')})
        lage('tot', geraet={'lesefehler': True})
        lage('datei_fehlt', roh='')
        lage('datei_kaputt', roh='{"fassung": ')
        lage('datei_liste', roh='[]')
        lage('fassung', fassung='ABSICHT_V0')
        lage('alt', stand=vor(31))
        lage('zukunft', stand=vor(-6))
        lage('plan_fehler', plan_status='FEHLER: x')
        lage('nicht_gebildet', status='FEHLER: ValueError: y')
        lage('geraet_fehler', sw_status='FEHLER: Geraet: ValueError: fassung', zeilen=[])
        lage('ausfall', sw_status='AUSFALL: x', zeilen=[])
        lage('nicht_im_plan', ohne=True)
        lage('zeile_vorbei', zeilen=[{'ab': TR.iso(vor(40)), 'bis': TR.iso(vor(10)), 'wort': 'halten', 'zusatz': {}}])
        lage('zeile_unlesbar', zeilen=[{'ab': 'gestern', 'wort': 'halten'}])
        lage('hand', roh='', geraet={'hand': 'jemand'})
    finally:
        os.environ.pop(TR.MOTOR_ORDNER_ENV, None)
        if env is not None:
            os.environ[TR.MOTOR_ORDNER_ENV] = env
    return aus


def selbsttest_vorgabe_fehlt(ck, tmp, j):   # VORGABE_FEHLT_V1
    """der Kanal des echten Rahmens in jeder Lage, der Merker ueber viele Takte, und was bewusst angehalten ist, bleibt still"""
    global VORGABE_FEHLT
    from basis import akku_ha
    K = _vf_kanaele(os.path.join(tmp, 'vf_treiber'))
    g = lambda n, sw='hausakku', **k: _vorgabe_kanal(dict(K[n], stand=iso(j - 30), **k), sw, j)   # noqa: E731
    still = ('gut', 'schutz', 'schatten', 'empfehlung', 'not_aus', 'ausgeschaltet', 'eingeschaltet', 'zu_gross', 'kein_ding', 'wp_haelt')
    ck({n: g(n) for n in still} == {n: False for n in still} and g('tot') is None, 'vorgabe_fehlt: hat er einen Auftrag, oder ist es gewollt, ist nichts zu melden (%s)' % {n: (g(n), K[n].get('status')) for n in still if g(n) is not False})
    D = 'die Datei mit dem Plan fehlt oder ist unlesbar'
    ist = {n: g(n) for n in K if n not in still + ('tot',)}
    ck(ist == {'datei_fehlt': (True, D), 'datei_kaputt': (True, D), 'datei_liste': (True, D), 'hand': (True, D), 'fassung': (True, 'der Plan passt nicht zu dieser Fassung der App'), 'alt': (True, 'der gespeicherte Plan ist zu alt'),
               'zukunft': (True, 'der Plan traegt eine falsche Uhrzeit'), 'plan_fehler': (True, 'der Plan meldet x'), 'nicht_gebildet': (True, 'der Plan meldet ValueError: y'),
               'geraet_fehler': (False, 'der Plan konnte das nicht rechnen: ValueError: fassung'), 'ausfall': (False, 'der Plan konnte das nicht rechnen: AUSFALL: x'), 'nicht_im_plan': (False, 'nicht im Plan enthalten, bitte die Angaben dazu pruefen'), 'zeile_vorbei': (False, 'der Plan sagt fuer jetzt nichts'),
               'zeile_unlesbar': (False, 'der Plan ist an dieser Stelle unlesbar')}, 'vorgabe_fehlt: jede Ursache, die der Rahmen kennt (%s)' % ist)
    ck(g('nicht_im_plan', 'evcc_rahmen') is False and g('datei_fehlt', 'evcc_rahmen') == (True, D) and g('datei_fehlt', betrieb_echt='scharf') is None and _vorgabe_kanal(dict(K['datei_fehlt'], stand=iso(j - 301)), 'x', j) is None
       and _vorgabe_kanal(None, 'x', j) is None, 'vorgabe_fehlt: ohne Auto kein Rahmen; ein ausgelassener Lauf und ein alter Kanal sagen nichts')
    z_ = _lf_kanaele(akku_ha, os.path.join(tmp, 'vf_akku'), True)
    ck({n: _vorgabe_kanal(dict(k, stand=iso(j - 30)), 'hausakku', j) for n, k in z_.items()} == dict({n: False for n in z_}, ohne_plan=(True, D)),
       'vorgabe_fehlt: ebenso am Akku ueber Home Assistant (%s)' % {n: js(k.get('status'))[:60] for n, k in z_.items()})
    # der ganze Lauf ueber viele Takte
    h, kat = os.path.join(tmp, 'vf_heim'), Katalog(KatAttrappe())
    for x in ('motor', 'verteiler'):
        os.makedirs(os.path.join(h, x))

    def takt(n, lagen=('datei_fehlt', 'datei_fehlt'), datei=None, **mods):
        t = j + 300 * n
        pa = os.path.join(h, 'verteiler', 'absicht.json')
        if datei is not None:
            with open(pa, 'w', encoding='utf-8') as f:
                json.dump(dict({'fassung': LADESCHALTER_FASSUNG, 'stand': iso(t - 60), 'status': 'OK', 'plan_status': 'OK', 'stellwege': {}}, **datei), f)
        elif os.path.exists(pa):
            os.remove(pa)
        G = [{'id': i, 'name': nm, 'stellweg': sw, 'scharf': True, 'ha_regel': [], 'kanal_grund': None, 'kanal': dict(K[lg], stand=iso(t - 30), meldungen=[], zeuge=None)}
             for (i, nm, sw), lg in zip((('w', 'Waermepumpe', 'sg_ready'), ('h', 'Heizkurve', 'heizkurve'), ('p', 'Poolpumpe', 'ding_p'), ('b', 'Bad', 'ding_b')), lagen)]
        d, _ = lauf(home=h, jetzt=t, lies=lambda: baue_zustaende(fall_spec(mods, TAB_TEST), t, TAB_TEST, kat), namen=TAB_TEST, katalog=kat, ce=lambda e: None, setze=lambda *x: None, frei=True, geraete=lambda k, hh: G)
        return d['stand']
    vf = lambda st: [b for b in st['befunde'] if b.startswith(('Ohne gueltigen Auftrag', 'Die App stellt '))]   # noqa: E731
    ck(VORGABE_FEHLT_MERKER not in takt(0, ('gut', 'gut')) and vf(takt(1, ('gut', 'gut'))) == [], 'vorgabe_fehlt: stellt alles nach Plan, steht nichts im Stand')
    S_ = [takt(n) for n in range(2, 12)]
    ck([bool(vf(x)) for x in S_] == [False] * 4 + [True] * 6 and sum(len([b for b in x['befund_neu'] if b.startswith('Ohne gueltigen')]) for x in S_) == 1 and not any(x['fehler'] for x in S_),
       'vorgabe_fehlt: ab 20 min der Befund, genau einmal neu (%s)' % [vf(x) for x in S_[-1:]])
    ck(vf(S_[-1]) == ['Ohne gueltigen Auftrag aus dem Plan seit ' + _eingang_uhr(j + 600) + ': Waermepumpe, Heizkurve -- ' + D + '. Bleibt es so: App neu starten'], 'vorgabe_fehlt: der Satz (%s)' % vf(S_[-1]))
    x = [takt(12, ('gut', 'datei_fehlt')), takt(13, ('gut', 'gut'))]
    ck([len(vf(y)) for y in x] == [1, 0] and VORGABE_FEHLT_MERKER not in x[-1], 'vorgabe_fehlt: hat jeder wieder einen Auftrag, ist es vorbei')
    x = [takt(n, lagen) for n, lagen in enumerate([('datei_fehlt',), ('datei_fehlt',), ('tot',), ('datei_fehlt',), ('datei_fehlt',)], 20)]
    ck([bool(vf(y)) for y in x] == [False] * 4 + [True], 'vorgabe_fehlt: ein Lauf ohne Auskunft dazwischen setzt die Uhr nicht zurueck')
    x = [takt(n, ('datei_fehlt',)) for n in (40, 41, 42, 46, 47, 48, 49)]
    ck([bool(vf(y)) for y in x] == [False] * 7 and vf(takt(50, ('datei_fehlt',))) != [], 'vorgabe_fehlt: nach dem Einspielen (20 min ohne Waechter) beginnt die Uhr neu')
    x = [takt(n, ('gut' if n % 3 else 'zeile_vorbei',)) for n in range(60, 75)]
    ck(not any(vf(y) for y in x), 'vorgabe_fehlt: ein Loch von einem Takt je Viertel meldet nichts')
    x = [takt(n, ('datei_fehlt',), **{'aus.verteiler': {'a': {'status': 'FEHLER: x'}}}) for n in range(80, 88)]
    ck(not any(vf(y) for y in x) and any(b.startswith('Kein Plan: ') for b in x[-1]['befunde']) and VORGABE_FEHLT_MERKER not in x[-1], 'vorgabe_fehlt: gibt es keinen Plan, sagt das eine Meldung, nicht zwei')
    x = [takt(n, ('nicht_gebildet',), datei={'status': 'FEHLER: ValueError: y'}) for n in range(90, 98)]
    ck(not any(vf(y) for y in x) and any(b.startswith('Der Plan erreicht die Geraete nicht') for b in x[-1]['befunde']), 'vorgabe_fehlt: konnte die Absicht nicht gebildet werden, sagt das eine Meldung')
    x = [takt(n, ('datei_fehlt',), anlauf={'s': 'ok', 'lc': 300}) for n in range(100, 108)]
    ck(not any(vf(y) for y in x), 'vorgabe_fehlt: still, solange Home Assistant eben gestartet ist')
    x = [takt(n, ('not_aus', 'ausgeschaltet', 'wp_haelt', 'schatten')) for n in range(110, 118)]
    ck(not any(vf(y) for y in x) and VORGABE_FEHLT_MERKER not in x[-1], 'vorgabe_fehlt: Not-Aus, ausgeschaltet, angehalten: still')
    x = [takt(n, ('geraet_fehler', 'gut', 'datei_fehlt', 'zeile_vorbei')) for n in range(120, 126)][-1]
    ck(vf(x) == ['Ohne gueltigen Auftrag aus dem Plan seit ' + _eingang_uhr(j + 36000) + ': Waermepumpe, Poolpumpe, Bad -- ' + D + '. Bleibt es so: App neu starten'], 'vorgabe_fehlt: die Ursache, die alle betrifft, geht vor (%s)' % vf(x))
    lg_ = lambda n, grund, ganz: (Lage({}, j, TAB_TEST, None, extra={'geraete': [{'stellweg': 'd%d' % i, 'name': 'Waermepumpe im Keller ganz %d' % i} for i in range(n)]}), {'d%d' % i: {'seit': j, 'ganz': ganz, 'grund': grund} for i in range(n)})   # noqa: E731
    x = [[_vorgabe_satz(*lg_(n, gr_, gz_), m) for m in (3, 2, 1)] for n in (1, 2, 3, 4, 20) for gr_, gz_ in (('der Plan passt nicht zu dieser Fassung der App', True), ('y' * 90, False), ('y' * 90, True))]
    ck(all(len(worte(y[-1])) <= 220 for y in x) and ' und ein weiteres -- ' in x[9][0] and ' und 17 weitere -- ' in x[12][0], 'vorgabe_fehlt: auch mit vielen langen Namen passt der Satz samt Rat in die Meldung (%s)' % [len(y[-1]) for y in x])
    x = [takt(n, ('fassung', 'geraet_fehler', 'alt', 'datei_fehlt')) for n in range(130, 136)][-1]
    ck(len(vf(x)) == 1 and len(vf(x)[0]) <= 220 and vf(x)[0].endswith('Poolpumpe und ein weiteres -- der Plan passt nicht zu dieser Fassung der App. Bleibt es so: App neu starten'), 'vorgabe_fehlt: vier Geraete, ein Satz (%s)' % vf(x))
    # der Planer stirbt: der letzte Plan traegt noch, dann ist er alt, nach 45 min heisst es Kein Plan -- eine Meldung, nicht zwei
    for rest in (8, 13, 28):   # Minuten vom Veroeffentlichen bis zum Ende der letzten Zeile
        x = [takt(n, ('gut' if 5 * (n - 200) < rest else 'zeile_vorbei' if 5 * (n - 200) <= 30 else 'alt',), **{'aus.verteiler': {'lu': 300 * (n - 200)}}) for n in range(200, 216)]
        ck(not any(vf(y) for y in x) and sum(len([b for b in y['befund_neu'] if b.startswith('Kein Plan: ')]) for y in x) == 1, 'vorgabe_fehlt: der Planer stirbt (%d min Rest) -> nur Kein Plan (%s)' % (rest, [vf(y) for y in x if vf(y)][:1]))
    # die Dateien, mit denen man die App anhaelt: unlesbar sperrt alles, und das hat niemand gewollt
    mo = os.path.join(h, 'motor')
    from basis import treiber as TR

    def datei(name, text):
        for n in ('not_aus.json', 'scharf.json', TR.WP_DATEI):
            if os.path.exists(os.path.join(mo, n)):
                os.remove(os.path.join(mo, n))
        if name:
            with open(os.path.join(mo, name), 'w') as f:
                f.write(text)
        return sperre_lage(h, True)
    os.makedirs(os.path.join(mo, 'lauf'), exist_ok=True); ap_ = os.path.join(mo, 'lauf', 'absturz.json'); jt_ = time.time(); oft_ = []
    for um_ in ([jt_ - 90000, jt_ - 7200, jt_ - 60], [jt_ - 80000, jt_ - 7200, jt_ - 60], 'kaputt'):
        with open(ap_, 'w') as f:
            json.dump({'boot': 'b', 'um': um_}, f)
        oft_.append(datei(None, ''))
    os.remove(ap_)
    ck(oft_ == [None, {'abstuerze': {'n': 3, 'zuletzt': dt.datetime.fromtimestamp(jt_ - 60).astimezone().strftime('%H:%M')}}, None], 'ABSTURZ_OFT_V1: der dritte in 24 Stunden steht in der Lage, aeltere zaehlen nicht (%s)' % oft_)
    aus_ = json.dumps({'fassung': TR.NOT_AUS_FASSUNG, 'seit': iso(j - 60), 'von': 'T'})
    nz_ = json.dumps({'fassung': TR.NOT_AUS_FASSUNG, 'seit': iso(j - 60), 'von': 'T', 'art': TR.NUR_ZEIGEN})
    ck(datei('not_aus.json', nz_) == {'ruht': 'alle'}, 'NUR_ZEIGEN_V1: auch die Waermepumpe ruht')
    ck([datei(None, ''), datei('not_aus.json', aus_), datei('scharf.json', json.dumps({'fassung': TR.SCHARF_FASSUNG, 'stellwege': {'a': {'scharf': False}}}))] == [None, {'ruht': 'not_aus'}, None], 'vorgabe_fehlt: Not-Aus und Ausschalten sind keine kaputte Datei')
    ck(datei('scharf.json', json.dumps({'fassung': TR.SCHARF_FASSUNG, 'stellwege': {'b': {'scharf': False, 'von': 'Motor', 'grund': 'Motor nach Absturz neu gestartet (09:00)'}, 'a': {'scharf': False, 'grund': 'x'},
                                                                                    'c': {'scharf': True}}})) == {'absturz': ['b']}, 'motor_absturz: nur, was der Motor selbst nach einem Absturz ausgeschaltet hat')
    kap = [datei(n, '{')['kaputt'] for n in ('not_aus.json', 'scharf.json', TR.WP_DATEI)]
    ck([y.split(': ')[0] for y in kap] == ['Die Steuerung ist angehalten', 'Die App stellt nichts mehr', SPERRE_WP_KAPUTT[:-2]] and sperre_lage(h, False) is None and max(len(worte(y)) for y in kap) <= 220 and not re.search('Geraet|Waerme|ae', worte(' '.join(kap))),
       'vorgabe_fehlt: jede der drei Dateien, unlesbar (%s)' % [worte(y) for y in kap])
    nie = lambda st: [b for b in st['befunde'] if b.startswith('Niemand stellt ')]   # noqa: E731
    alle = lambda st: [b for b in st['befunde'] if 'unlesbar' in b]   # noqa: E731
    wer = lambda st: ''.join(sorted(b.split()[2] for b in nie(st)))   # noqa: E731
    DREI = ('schatten',) * 3   # h Heizkurve, p Poolpumpe, w Waermepumpe
    for name, text, soll, wer_ in (('not_aus.json', aus_, [], 'hw'), ('not_aus.json', nz_, [], ''), ('not_aus.json', '{', kap[:1], ''), ('scharf.json', '{', kap[1:2], ''), (TR.WP_DATEI, '{', kap[2:], 'hpw'), (None, '', [], 'hpw')):
        datei(name, text)
        y = [takt(n, DREI) for n in range(300, 314)]
        ck([alle(z) for z in y] == [soll] * 14 and wer(y[-1]) == wer_ and all(set(wer(z)) <= set(wer_) for z in y), 'vorgabe_fehlt: %s %s: eine Meldung ab dem ersten Takt; Niemand stellt nur, wo die App nicht angehalten ist (%s)' % (name, text[:3], nie(y[-1])))
    datei('not_aus.json', aus_)
    with open(os.path.join(mo, TR.WP_DATEI), 'w') as f:
        f.write('{')
    x = takt(314, DREI)
    ck(sperre_lage(h, True) == {'ruht': 'not_aus', 'kaputt': kap[2]} and alle(x) == kap[2:] and wer(x) == 'hw', 'vorgabe_fehlt: der Not-Aus gilt nicht fuer die Waermepumpe, ihre unlesbare Datei meldet auch dann (%s)' % x['befunde'])
    datei(None, '')
    ck(wer(takt(315, DREI)) == 'hw', 'vorgabe_fehlt: nach dem Not-Aus zaehlt Niemand stellt von vorn')
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'motor.py'), encoding='utf-8') as f:
        ck("NICHT_IM_NOT_AUS_FEST = %r" % (NICHT_IM_NOT_AUS,) in f.read(), 'vorgabe_fehlt: der Motor nimmt dieselben Geraete vom Not-Aus aus')
    # der Plan kommt nur alle 30 min und wird jedes Mal verworfen: das ist nicht 'der Planer stirbt'
    datei(None, '')
    for v_ in (0, 5, 10):
        x = [takt(n, ('fassung',), **{'aus.verteiler': {'lu': 60 * ((5 * (n - 400) + v_) % 30)}}) for n in range(400, 420)]
        ck(vf(x[-1]) and sum(len([b for b in y['befund_neu'] if b.startswith('Ohne gueltigen')]) for y in x) == 1, 'vorgabe_fehlt: seltener Plan, immer verworfen -> eine Meldung (%d: %s)' % (v_, [len(vf(y)) for y in x]))
    datei(None, '')
    echt = globals()['_vorgabe_kanal']
    y = [takt(n, ('datei_fehlt',)) for n in range(150, 152)][-1]
    globals()['_vorgabe_kanal'] = lambda *a_: 1 / 0
    try:
        x = takt(152, ('datei_fehlt',))
    finally:
        globals()['_vorgabe_kanal'] = echt
    ck(x[VORGABE_FEHLT_MERKER] == y[VORGABE_FEHLT_MERKER] and any(VORGABE_FEHLT_MERKER in f for f in x['fehler']), 'vorgabe_fehlt: ein Fehler in der Regel steht im Stand und kostet den Merker nicht (%s)' % x['fehler'])
    VORGABE_FEHLT = False
    try:
        x = [takt(n, ('datei_fehlt',)) for n in range(160, 168)]
        datei('scharf.json', '{')
        ck(not any(vf(y) or VORGABE_FEHLT_MERKER in y for y in x) and vf(takt(168)) == [], 'vorgabe_fehlt: der Rueckweg schaltet sie ab')
    finally:
        VORGABE_FEHLT = True


def selbsttest_last_wartet(ck, tmp, j):   # ANSCHLUSS_LAST_V1
    """von der Datei des Treibers bis zum Befund"""
    from basis import anschluss
    h, kat, alt = os.path.join(tmp, 'last_wartet'), Katalog(KatAttrappe()), anschluss.last_grenze_kw
    os.makedirs(os.path.join(h, 'treiber', 'sg_ready')); os.makedirs(os.path.join(h, 'motor'))

    def takt(n, seit, will=30):
        t = j + 300 * n
        with open(os.path.join(h, 'treiber', 'sg_ready', anschluss.LAST_DATEI), 'w', encoding='utf-8') as f:
            json.dump({'um': t - 30, 'rang': anschluss.RANG_WP, 'an': False, 'w': 0, 'will': t - will, 'will_w': 3000, 'will_seit': t - seit}, f)
        d, _ = lauf(home=h, jetzt=t, lies=lambda: baue_zustaende(fall_spec({}, TAB_TEST), t, TAB_TEST, kat), namen=TAB_TEST, katalog=kat, ce=lambda e: None, setze=lambda *x: None, frei=True, geraete=lambda k, hh: None)
        return [b for b in d['stand']['befunde'] if b.startswith('Kein Platz am Hausanschluss')]
    anschluss.last_grenze_kw = lambda a: 10.0
    try:
        x = [takt(0, 7000), takt(1, 7600), takt(2, 7900, 1200)]
        ck([len(b) for b in x] == [0, 1, 0] and ': Waermepumpe braucht etwa 3,0 kW, erlaubt sind 10,0 kW' in x[1][0] and len(worte(x[1][0])) <= 220, 'netz_grenze: die Waermepumpe wartet gut zwei Stunden auf Platz -> Meldung, laeuft sie, ist es vorbei (%s)' % x)
    finally:
        anschluss.last_grenze_kw = alt


def selbsttest_evcc_abgleich(ck, tmp, j):   # EVCC_ABGLEICH_V1
    """was die App selbst aus evcc liest, mit dem echten Leser (basis/evcc_quelle.py), dem juengsten Plan und dem ganzen Lauf"""
    global EVCC_ABGLEICH
    from basis import evcc_quelle as EQ
    from zoneinfo import ZoneInfo
    h = os.path.join(tmp, 'evcc_abgleich')
    for x in ('motor', 'verteiler'):
        os.makedirs(os.path.join(h, x))
    j = int(j) // 900 * 900 + 420
    iso = lambda t: dt.datetime.fromtimestamp(t).astimezone().isoformat(timespec='seconds')
    tz = ZoneInfo('Europe/Berlin'); q0 = j - 420

    class A(KatAttrappe):
        W = {}

        def stellweg(self, n):
            return {'steller': self.W[n]}

    def plan(name='plan_20261224_1200.json', ct=None, stand=None, pv=0.05):
        zt = [q0 + 900 * i for i in range(192)]
        with open(os.path.join(h, 'verteiler', name), 'w') as f:
            json.dump({'stand': iso(j - 60 if stand is None else stand), 'zeiten': [iso(t) for t in zt], 'preis_ct': [preis(t) if ct is None else ct for t in zt],
                       'preis_quelle': ['heute'] * 60 + ['morgen'] * 60 + ['prognose'] * 72, 'reihen': {'pv': [pv] * 192}}, f)
    preis = lambda t: 30.0 + 8.0 * ((t // 3600) % 24 > 12)

    def lies(steller='ha_profil', scharf=True, auto='evcc', minus=0.0, kat=True, ganz=False, spaet=0, **k):
        with open(os.path.join(h, 'motor', 'scharf.json'), 'w') as f:
            json.dump({'fassung': 'SCHARF_V1', 'stellwege': {'hausakku': {'scharf': scharf}}}, f)
        a = A(); a.W = {n: w for n, w in (('hausakku', steller), ('auto', auto)) if w}
        st = dict({'battery': {'devices': [{'controllable': True}]}, 'loadpoints': [{'title': 'A', 'smartCostLimit': 0.1}], 'optimizer': False, 'optimizerAutomatic': 'off', 'batteryDischargeControl': False,
                   'forecast': {'grid': [[q0 + 900 * i, q0 + 900 * (i + 1), (preis(q0 + 900 * i) - minus) / 100.0] for i in range(150)]}}, **k)
        Z = {e: dict(z, entity_id=e, last_changed=iso(j), last_updated=iso(j)) for e, z in EQ.zustaende(st, dt.datetime.fromtimestamp(j, tz), tz)['zustaende'].items()}
        L0 = Lage(Z, j, {}, Katalog(a)); x = evcc_abgleich_lesen(L0, Katalog(a) if kat else None, h, h)
        if ganz:   # der ganze Takt: liest selbst, meldet und legt den Vergleich fuer die Oberflaeche ab
            return lauf(home=h, jetzt=j + spaet, lies=lambda: Z, namen={}, katalog=Katalog(a), setze=lambda *y: None, frei=False, geraete=lambda k_, hh: None, env={'ES_IN_APP': '1', 'ES_RECHNER': 'nein'})[0]
        return x, Lage(Z, j, {}, Katalog(a), extra={'evcc_abgleich': x} if x else {})
    texte = lambda f, x: f(x[1])
    np_ = lambda x: _wirft_nichtda(lambda: r_evcc_hut(x[1]))
    an = {'batteryDischargeControl': True}
    x = lies(**an); ck(x[0]['akku'] is True and x[0]['auto'] is True and x[0]['preis'] is None and x[0]['pv'] is None and 'evcc sperrt das Entladen' in ''.join(texte(r_evcc_hut, x)), 'evcc_abgleich: am fremden Haus ohne Rechner meldet dieselbe Regel die Entladesperre (%s)' % x[0])
    ck([len(texte(r_evcc_hut, lies(**k))) for k in ({}, {'batteryGridChargeLimit': 0.0}, {'optimizer': True, 'optimizerAutomatic': 'battery'}, {'optimizer': True}, {'batteryModeExternal': 'hold'}, dict(an, battery={'devices': [{'controllable': False}]}))] == [0, 1, 1, 0, 1, 0] and 'auf halten' in ''.join(texte(r_evcc_hut, lies(batteryModeExternal='holddischarge'))),
       'evcc_abgleich: Netzladen, Automatik, ein anderes Programm; nicht, wenn evcc den Akku nicht stellen kann')
    ck([texte(r_evcc_hut, lies(**dict(an, **k))) for k in ({'steller': 'evcc'}, {'steller': 'niemand'}, {'steller': None}, {'scharf': False})] == [[]] * 4 or [np_(lies(**dict(an, **k))) for k in ({'steller': 'evcc'}, {'steller': 'niemand'}, {'steller': None}, {'scharf': False})] == [True] * 4,
       'evcc_abgleich: stellt die App den Akku ueber evcc, gar nicht oder noch nicht, steuern nicht zwei')
    with open(os.path.join(h, 'motor', 'not_aus.json'), 'w') as f:
        json.dump({'fassung': 'NOT_AUS_V1', 'art': 'nur_zeigen', 'seit': iso(j - 60)}, f)
    x = lies(**an)[0]; os.remove(os.path.join(h, 'motor', 'not_aus.json'))
    ck(x['akku'] is False and lies(**an)[0]['akku'] is True, 'NUR_GEWOLLT_V1: in "Nur zeigen" steuern nicht zwei am Akku')
    plan()
    ck(lies()[0]['preis'] == {'art': None, 'evcc_ct': lies()[0]['preis']['app_ct'], 'app_ct': lies()[0]['preis']['app_ct'], 'mehr_ct': 0.0, 'viertel': 120} and texte(h_evcc_preis, lies()) == [], 'evcc_abgleich: gleicher Preis, verglichen nur, was die App wirklich kennt (%s)' % lies()[0]['preis'])
    t = [texte(h_evcc_preis, lies(minus=14.0, **k)) for k in ({}, {'auto': 'ha_profil'}, {'loadpoints': [{'title': 'A'}]})]
    ck(len(t[0]) == 1 and 'im Mittel ' in t[0][0] and t[1:] == [[], []], 'evcc_abgleich: evcc ohne Netzentgelt -> ein Hinweis, nur wo evcc laedt und eine Preisgrenze steht (%s)' % t)
    g_ = {'forecast': {'grid': [[q0 + 900 * i, q0 + 900 * (i + 1), 0.3] for i in range(150)]}}; plan('plan_20261224_1215.json', pv=0.2)
    y = lies(**dict(g_, loadpoints=[])); ck('wechselnden Strompreise nicht' in ''.join(texte(h_evcc_preis, y)), 'evcc_abgleich: ein fester Tarif in evcc')
    plan('plan_20261224_1230.json', ct=33.0); ck('die App mit einem festen' in ''.join(texte(h_evcc_preis, lies())), 'evcc_abgleich: der juengste Plan zaehlt; fest in der App')
    os.makedirs(os.path.join(h, 'treiber', 'evcc_rahmen')); pg_ = []
    plan('plan_20261224_1240.json')
    for P_, lps in (({'1': {'mensch': None, 'wir': 0.25}}, 1), ({'1': {'mensch': 0.2, 'wir': 0.25}}, 1), ({'1': {'mensch': None, 'wir': 0.25}}, 2), (None, 1)):
        with open(os.path.join(h, 'treiber', 'evcc_rahmen', 'zustand.json'), 'w') as f:
            json.dump({'rahmen': {'preis': P_} if P_ else {}}, f)
        pg_.append(len(texte(h_evcc_preis, lies(minus=14.0, loadpoints=[{'title': 'A', 'smartCostLimit': 0.1}] * lps))))
    ck(pg_ == [0, 1, 1, 1], 'evcc_abgleich: eine Preisgrenze, die die App selbst gesetzt hat, ist nicht deine (%s)' % pg_)
    plan('plan_20261224_1245.json', stand=j - 3700); ck(lies()[0]['preis'] is None and texte(h_evcc_preis, lies()) == [], 'evcc_abgleich: ein alter Plan zaehlt nicht')
    plan('plan_20261224_1300.json', pv=0.2); s_ = {'solar': {'tomorrow': {'energy': 4000.0, 'complete': True}}}
    ck(lies(forecast=s_)[0]['pv'] == {'evcc_kwh': 4.0, 'app_kwh': 19.2, 'weit': True} and lies()[0]['pv'] is None, 'evcc_abgleich: PV morgen (%s)' % lies(forecast=s_)[0]['pv'])
    d = lies(ganz=True, minus=14.0, **an); w_ = d.get('evcc_abgleich') or {}
    ck([t_ for t_ in d['stand']['hinweise'] if t_.startswith('evcc rechnet mit einem anderen')] and [t_ for t_ in d['stand']['befunde'] if t_.startswith('evcc kann den Hausakku mitsteuern')]
       and sorted(w_) == ['auto', 'preis', 'preisgrenze', 'pv', 'stand'] and w_['preis']['art'] == 'hoehe', 'evcc_abgleich: der ganze Takt meldet beides und legt den Vergleich ab (%s)' % w_)
    ck('evcc_abgleich' not in lies(ganz=True, spaet=1000), 'evcc_abgleich: liest die App evcc nicht mehr, steht kein alter Vergleich in der Datei')
    x = lies(**an); x[1].jetzt += 1000; ck(texte(r_evcc_hut, x) == [] and texte(h_evcc_preis, x) == [], 'evcc_abgleich: liest die App evcc nicht mehr, wird nichts neu gemeldet')
    nn = []   # SOLAR_FORM_V1
    for rolle, so in (('pv.prognose_morgen_kwh', {'rates': [1]}), ('pv.prognose_kurve', {'rates': [1]}), (None, {'rates': [1]}), ('pv.prognose_morgen_kwh', [])):
        A.ent = lambda a_, k, r_=rolle: EQ.EIDS[k] if k == r_ else KatAttrappe.ent(a_, k)
        nn.append(len(texte(h_evcc_solar, lies(forecast={'solar': so}))))
    def ohne(a_, k):   # in der Einrichtung keine Prognose gewaehlt
        if k.startswith('pv.prognose'):
            raise a_.RolleFehlt(k)
        return KatAttrappe.ent(a_, k)
    A.ent = ohne
    for q_ in (None, 'evcc/tariff-solar', 'eigene Prognose (Open-Meteo)', 'energy/solar_forecast + Ersatz'):
        if q_:
            os.makedirs(os.path.join(h, 'zeitreihe'), exist_ok=True)
            with open(os.path.join(h, 'zeitreihe', 'plan_20261224_1200.json'), 'w') as f:
                json.dump({'pv_quelle': q_}, f)
        nn.append(len(texte(h_evcc_solar, lies(forecast={'solar': {'rates': [1]}}))))
    del A.ent
    ck(nn == [1, 1, 0, 0, 1, 1, 1, 0], 'SOLAR_FORM_V1: eine unbekannte Form der Solarprognose steht als Hinweis da, nur wo der Plan sie von evcc nimmt (%s)' % nn)
    ck(lies(kat=False, **an)[0]['akku'] is False and evcc_abgleich_lesen(Lage({}, j, {}, None), None, h, h) is None, 'evcc_abgleich: ohne lesbaren Standort, ohne evcc')
    EVCC_ABGLEICH = False
    try:
        ck(lies(**an)[0] is None, 'evcc_abgleich: Rueckweg')
    finally:
        EVCC_ABGLEICH = True


def _wirft_nichtda(f):
    try:
        f()
    except NichtDa:
        return True
    return False


def selbsttest_laden_fehlt(ck, tmp, j):   # LADEN_FEHLT_V1 (WAECHTER_V18)
    """wo die Regel gilt, der Merker im ganzen Lauf, und der Kanal des echten Treibers"""
    global LADEN_FEHLT
    h = os.path.join(tmp, 'laden_fehlt')
    for x in ('motor', 'verteiler', 'treiber/hausakku'):
        os.makedirs(os.path.join(h, x))
    pk, pa, ps = (os.path.join(h, *x.split('/')) for x in ('treiber/hausakku/kanal.json', 'verteiler/absicht.json', 'motor/scharf.json'))

    class A(KatAttrappe):
        weg = 'evcc'

        def stellweg(self, n):
            if self.weg is None:
                raise ValueError(n)
            return {'steller': self.weg}
    a = A()
    kat = Katalog(a)

    def haus(weg='evcc'):
        a.weg = weg
        return laden_fehlt_haus(kat, h, h, j)
    ck(haus() == {'weg': 'evcc', 'kanal': None, 'scharf': False, 'absicht': None, 'not_aus': False}, 'laden_fehlt: ein Haus, an dem noch nichts laeuft (%s)' % haus())
    ck([haus(w_) is None for w_ in ('eigen', 'ha_profil', 'evcc', 'niemand', None)] == [False, False, False, True, True] and laden_fehlt_haus(None, h, h, j)['weg'] is None, 'laden_fehlt: gilt fuer alle drei Wege, nicht bei Steller niemand oder ohne Hausakku')
    LADEN_FEHLT = False
    try:
        ck(haus() is None, 'laden_fehlt: der Rueckweg schaltet sie ab')
    finally:
        LADEN_FEHLT = True
    ck(max(len(r_laden_fehlt(L_)[0]) for L_ in [_lf_lage(g_, j) for g_ in LADEN_FEHLT_TEXT]) <= 220, 'laden_fehlt: jeder Text passt ungekuerzt in die Meldung')
    # der Kanal kommt vom echten Treiber eines Akkus an Home Assistant, nicht aus der Fantasie dieses Tests
    from basis import akku_ha
    z_ = _lf_kanaele(akku_ha, os.path.join(tmp, 'laden_fehlt_treiber'))
    lf = lambda k_, weg='ha_profil': _laden_fehlt_jetzt(_lf_lage(None, j), {'weg': weg, 'kanal': dict(k_, stand=iso(j - 30)), 'scharf': True, 'absicht': {'hausakku': _LF_SW(j)}, 'not_aus': False})   # noqa: E731
    ck({n_: lf(k_) for n_, k_ in z_.items()} == {'ok': 'folgt', 'ohne_waechter': 'waechter', 'wp': None, 'auto': None, 'auto_tot': 'schutz', 'hand': 'pause', 'schatten': 'aus'},
       'laden_fehlt: versteht, was der echte Treiber schreibt (%s)' % {n_: (lf(k_), js(k_.get('status'))[:60]) for n_, k_ in z_.items()})

    def takt(n, lade='0', soll=True, kanal='ok', soc='50', **mods):
        t = j + 300 * n
        spec = fall_spec(dict({'akku.soc': {'s': soc}, 'akku.lade_w': {'s': lade, 'a': {'unit_of_measurement': 'W'}}, 'netz.w': {'s': lade, 'a': {'unit_of_measurement': 'W'}}}, **mods), TAB_TEST)
        with open(pa, 'w', encoding='utf-8') as f:
            json.dump({'fassung': LADESCHALTER_FASSUNG, 'stand': iso(t - 60), 'status': 'OK', 'plan_status': 'OK', 'stellwege': {'hausakku': _LF_SW(t, soll)}}, f)
        with open(pk, 'w', encoding='utf-8') as f:
            json.dump(dict(z_[kanal], stand=iso(t - 30)), f)
        d, _ = lauf(home=h, jetzt=t, lies=lambda: baue_zustaende(spec, t, TAB_TEST, kat), namen=TAB_TEST, katalog=kat, ce=lambda e: None, setze=lambda *x: None, frei=True, geraete=lambda k, hh: None)
        return d['stand']
    a.weg = 'ha_profil'
    ck(LADEN_FEHLT_MERKER not in takt(0, soll=False), 'laden_fehlt: plant niemand Laden, steht nichts im Stand')
    st_ = [takt(n) for n in range(1, 10)]
    ck([x[LADEN_FEHLT_MERKER]['min'] for x in st_] == [0.0] + [5.0 * k for k in range(1, 9)], 'laden_fehlt: der erste Takt zaehlt nicht, danach jeder (%s)' % [x[LADEN_FEHLT_MERKER]['min'] for x in st_])
    da = [any(b.startswith(_LF_KURZ) for b in x['befunde']) for x in st_]
    ck(da == [False] * 4 + [True] * 5 and sum(len([b for b in x['befund_neu'] if b.startswith(_LF_KURZ)]) for x in st_) == 1 and not any(x['fehler'] for x in st_), 'laden_fehlt: ab 20 min der Befund, genau einmal neu (%s)' % da)
    x = [takt(10, soll=False), takt(200, soll=False)]
    ck(all(any(b.startswith(_LF_KURZ) for b in y['befunde']) for y in x), 'laden_fehlt: zwischen zwei geplanten Ladungen bleibt sie stehen')
    x = [takt(n, lade='2900') for n in range(201, 204)]
    ck([y.get(LADEN_FEHLT_MERKER, {}).get('an') for y in x] == [True, True, False] and not any(b.startswith(_LF_KURZ) for b in x[-1]['befunde']), 'laden_fehlt: sobald er zwei Takte laedt, ist es vorbei (%s)' % [y.get(LADEN_FEHLT_MERKER) for y in x])
    x = takt(204, soll=False)
    ck(LADEN_FEHLT_MERKER not in x, 'laden_fehlt: danach steht nichts mehr im Stand (%s)' % x.get(LADEN_FEHLT_MERKER))
    for n in range(205, 211):
        x = takt(n)
    ck(x[LADEN_FEHLT_MERKER]['an'] is True and LADEN_FEHLT_MERKER not in takt(211, kanal='schatten'), 'laden_fehlt: schaltet der Mensch die Steuerung aus, endet sie sofort')
    z_['pause1'] = dict(z_['hand'], status=_LF_HAND)
    st_ = [takt(n, kanal='pause1' if n % 5 > 1 else 'ok', lade='0' if n % 5 > 1 else '2900') for n in range(220, 260)]
    da = [any(b.startswith(_LF_KURZ) for b in x['befunde']) for x in st_]
    ck(True in da and da[da.index(True):] == [True] * (len(da) - da.index(True)) and da.index(True) <= 20 and st_[-1][LADEN_FEHLT_MERKER]['grund'] == 'springt', 'laden_fehlt: ein Akku, der nach jedem Auftrag kurz laedt und zurueckspringt (%s)' % da)
    ck([takt(n, lade='2900').get(LADEN_FEHLT_MERKER, {}).get('an') for n in range(260, 268)][-1] is False, 'laden_fehlt: laedt er durch, ist auch das vorbei')
    # eine andere Regel traegt dieselbe Ursache (hier: der eigene Rechner laeuft ohne Plan)
    a.weg = 'eigen'
    z_['eigen'] = {'betrieb': 'scharf', 'status': 'OK: Hausakku aus der Absicht', 'meldungen': []}
    gut, rueck = [{'aus.byd_manager_modus': {'s': 'scharf', 'a': dict({'begruendung': '[Netzladen scharf: 3000 W (x)] frei', 'betrieb': 'scharf'}, **x)}} for x in ({}, {'verteiler_betrieb': 'scharf-rueckfall: x', 'verteiler_grund': 'Absicht alt'})]
    for k_ in (4, 8):   # auch dann, wenn ihre Takte genau auf die Schwelle oder auf die Meldung fallen
        takt(300 * k_, soll=False)
        st_ = [takt(300 * k_ + 1 + n, kanal='eigen', **(rueck if n % k_ == k_ - 1 else gut)) for n in range(40)]
        ck(sum(len([b for b in x['befund_neu'] if b.startswith(_LF_KURZ)]) for x in st_) == 1 and any(b.startswith(_LF_KURZ) for b in st_[-1]['befunde']), 'laden_fehlt: eine andere Meldung flackert in jedem %d. Takt, diese kommt trotzdem, genau einmal' % k_)
    takt(4000, soll=False)
    st_ = [takt(4001 + n, kanal='eigen', **(rueck if 3 <= n < 12 else gut)) for n in range(16)]
    ck(any(b.startswith('BYD-Manager im Rueckfall') for x in st_ for b in x['befund_neu']) and not any(b.startswith(_LF_KURZ) for x in st_ for b in x['befunde']), 'laden_fehlt: war es die Ursache einer anderen Meldung, kommt danach nichts hinterher')
    a.weg = 'ha_profil'
    takt(5000, soll=False)
    for n in range(5001, 5007):
        x = takt(n)
    echt = globals()['_laden_fehlt_jetzt']
    globals()['_laden_fehlt_jetzt'] = lambda *a_: 1 / 0
    try:
        y = takt(5007)
    finally:
        globals()['_laden_fehlt_jetzt'] = echt
    ck(y[LADEN_FEHLT_MERKER] == x[LADEN_FEHLT_MERKER] and any(LADEN_FEHLT_MERKER in f for f in y['fehler']), 'laden_fehlt: ein Fehler in der Regel steht im Stand und kostet den Merker nicht (%s)' % y['fehler'])
    # drei Naechte je 40 min: gesund bis zu einer Obergrenze, die niemand kennt; danach ein toter Akku, den mittags nur die Sonne laedt
    a.weg = 'ha_profil'
    st_ = [takt(8000 + 288 * d + n, lade='2900' if n < 4 else '0', soc=str(min(66 + n, 70))) for d in range(3) for n in range(12)]
    ck(not any(b.startswith(_LF_KURZ) for x in st_ for b in x['befunde']), 'laden_fehlt: ein Akku mit eigener Obergrenze bei 70 % bleibt still')
    st_ = [takt(10000 + 288 * d + n, lade='900' if n >= 8 else '0', **{x: {'s': w_, 'a': {'unit_of_measurement': 'W'}} for x, w_ in (('netz.w', '0'), ('pv.w', '1300'))}) for d in range(3) for n in range(14)]
    ck(sum(len([b for b in x['befund_neu'] if b.startswith(_LF_KURZ)]) for x in st_) == 1 and any(b.startswith(_LF_KURZ) for b in st_[-1]['befunde']), 'laden_fehlt: laedt ihn nur die Sonne, ist das keine Entwarnung')


def _lf_lage(grund, j):
    L = fall_lage({'akku.soc': {'s': '50'}, 'akku.lade_w': {'s': '0', 'a': {'unit_of_measurement': 'W'}}}, TAB_TEST, Katalog(KatAttrappe()), j)
    L._c[LADEN_FEHLT_MERKER] = {'an': True, 'ab': j, 'grund': grund}
    return L


def _lf_kanaele(AK, ordner, ohne_plan=False):
    """{Lage: kanal.json} vom echten Treiber eines Akkus an Home Assistant (basis/akku_ha.py), der aus dem Netz laden soll"""
    from basis import treiber as TR, treiber_geraet as TG
    mo, tr, ap, h, g, aus = os.path.join(ordner, 'motor'), os.path.join(ordner, 'treiber'), os.path.join(ordner, 'absicht.json'), AK._welt(1798714860.0), AK._geraet_victron(), {}
    os.makedirs(os.path.join(mo, 'lauf'))
    os.makedirs(os.path.join(tr, 'hausakku'))
    open(os.path.join(tr, 'hausakku', TR.MARKER), 'w').close()
    alt, env = (TG.motor_scharf_grund, TG.motor_sofort), os.environ.get(TR.MOTOR_ORDNER_ENV)
    TG.motor_scharf_grund, TG.motor_sofort = (lambda n_, wp=False: None), (lambda n_, wp=False: False)
    os.environ[TR.MOTOR_ORDNER_ENV] = mo

    def minute(name, waechter=True, scharf=True, plan=True):
        h.t += 60
        t = dt.datetime.fromtimestamp(h.t, dt.timezone.utc).astimezone()
        TR.atomar(os.path.join(mo, 'lauf', 'zustand.json'), {'laeuft': True, 'um': TR.iso(t)})
        if waechter:
            TR.atomar(os.path.join(tr, 'waechter.json'), {'fassung': 'WAERME_WAECHTER_V1', 'stand': TR.iso(t), 'akku': AK.WAECHTER_AKKU})
        AK._absicht(ap, h.t, {'ladeleistung_w': 3000})
        if not plan:
            os.remove(ap)
        AK.lauf(g, h, scharf, tr, ap, t, AK._Anlage(), teil=AK.AkkuTeil(h, g, 'hausakku', uhr=h.uhr, schlaf=h.schlaf, mono=h.uhr, motor_ordner=mo))
        aus[name] = TR.json_lesen(os.path.join(tr, 'hausakku', 'kanal.json'))[0]
    try:
        minute('ohne_waechter', waechter=False)
        minute('schatten', scharf=False)
        for name, e in (('wp', 'wp.sg4'), ('auto', 'auto.laedt')):
            h.setze(AK._Anlage().R[e], 'on')
            minute(name)
            h.setze(AK._Anlage().R[e], 'off')
        h.setze(AK._Anlage().R['auto.laedt'], 'unavailable')
        minute('auto_tot')
        h.setze(AK._Anlage().R['auto.laedt'], 'off')
        minute('ok')
        minute('ok')
        h.z[g['schalten']['griffe']['netzladen'][1]['entity']]['state'] = 'optimiert'
        minute('hand')
        if ohne_plan:   # VORGABE_FEHLT_V1
            minute('ohne_plan', plan=False)
    finally:
        TG.motor_scharf_grund, TG.motor_sofort = alt
        os.environ.pop(TR.MOTOR_ORDNER_ENV, None)
        if env is not None:
            os.environ[TR.MOTOR_ORDNER_ENV] = env
    return aus


def _LF_SW(t, soll=True, w=3000.0):
    return {'platz': 'hausakku', 'status': 'OK', 'zeilen': [{'ab': iso(t - 400), 'bis': iso(t + 500), 'wort': 'laden' if soll else 'frei', 'zusatz': {'ladeleistung_w': w} if soll else {}}]}


def selbsttest_abbau(ck, j):   # YAML_ABBAU_V1 (WAECHTER_V12)
    """die alte HA-Logik ist weg: Automationen fehlen, Luefter-Sensoren fehlen -> kein Befund, kein Hinweis, nicht 'nicht pruefbar'; der Aktor bleibt geprueft"""
    kat = Katalog(KatAttrappe())
    weg = {'automation_wp_steuerung': None, 'automation_wp_heartbeat': None, 'luefter_automat': None, 'luefter_politik': None,
           'luefter_kreisfolge': None, 'luefter_ueberschuss': None}
    tab_ = json.loads(json.dumps(TAB_TEST))
    for k in weg:
        tab_['namen'].pop(k, None)
    for t_, was in ((TAB_TEST, 'Namen da, Entities weg'), (tab_, 'Namen und Entities weg')):
        L = fall_lage(dict(weg), t_, kat, j)
        e = rechne(L)
        L.anlauf_min = lambda: 9999
        h = rechne_hinweise(L)
        laut = sorted(k for k, r in list(e.items()) + list(h.items()) if r['texte'] or r['np'])
        ck(laut == [], 'YAML_ABBAU: %s -> alle Regeln und Hinweise still (%s)' % (was, laut))
        ck(luefter_soll_seit(L) == '-', 'YAML_ABBAU: %s -> luefter_soll_seit -' % was)
        L2 = fall_lage(dict(weg, luefter_aktor={'s': 'unavailable'}), t_, kat, j)
        ck([x for x in rechne(L2)['luefter_aktor']['texte']] and rechne(L2)['luefter_aktor']['texte'][0].startswith('Luefter-Aktor ist unavailable'), 'YAML_ABBAU: %s, Aktor tot -> der Aktor-Teil meldet weiter' % was)
    globals()['YAML_ABBAU'] = False
    try:
        L = fall_lage(dict(weg), tab_, kat, j)
        e = rechne(L)
        ck(e['wp_automationen']['np'] is not None and e['luefter_aktor']['np'] is not None, 'YAML_ABBAU False: ohne Namen -> nicht pruefbar wie V11')
    finally:
        globals()['YAML_ABBAU'] = True


def selbsttest_fremd_klar(ck, tmp, j):   # FREMD_KLAR_V1
    """der Satz nach 'Kein Plan' nennt nur, was das Haus hat; lauf() liest selbst, wann die Anlage uebernommen wurde"""
    class A(KatAttrappe):
        D = []

        def dinge(self, art=None):
            return [{'platz': p} for p in self.D]

        def ordner(self):
            return tmp
    a = A()
    kat, soll = Katalog(a), {(): '', ('pv', 'netz'): '', ('hausakku',): ' -- solange laeuft der Hausakku nach Sicherheitsregeln',
                             ('auto', 'hausakku', 'pv'): ' -- solange laufen der Hausakku und das Laden des Autos nach Sicherheitsregeln',
                             ('waermepumpe', 'hausakku', 'auto', 'zusatzakku'): ' -- solange laufen die Waermepumpe, der Hausakku, das Laden des Autos und der Zusatzakku nach Sicherheitsregeln (die Waermepumpe startet nur bei Einspeisung)'}
    for D, t in soll.items():
        a.D = D
        L = fall_lage({'aus.verteiler': None}, TAB_TEST, kat, j)
        L.melder = 'integration'
        ck(_kein_plan_folge(L) == t, 'FREMD_KLAR: %s -> %s' % ('+'.join(D) or 'nichts', _kein_plan_folge(L)))
        L.melder = 'rechner'
        ck(_kein_plan_folge(L).startswith(' -- solange laufen WP, Hausakku, Auto-Laden und Zusatzakku'), 'FREMD_KLAR: mit Rechner bleibt der Satz')
    def pv_(folge, melder='integration', w='0', takt=300, **at):   # PV_ERSTER_WERT_V1: Zustaende des Zaehlers je Takt (None: gibt es gerade nicht) -> Texte je Takt, Merker am Ende
        v, aus = {}, []
        for n, x in enumerate(folge):
            z_ = {'s': x, 'lc': 60, 'a': dict({'unit_of_measurement': DEL, 'status': 'collecting', 'last_valid_state': 'None', 'last_reset': '{T-60}'}, **at)}
            L = fall_lage({'pv.heute_kwh': z_ if x is not None else None, 'pv.w': {'s': w, 'a': {'unit_of_measurement': 'W'}}, '_vorher': v}, TAB_TEST, kat, j + takt * n)
            L.melder = melder
            aus.append(r_pv_wh(L))
            m = pv_erster_wert(L)
            v = {PV_ERSTER_MERKER: json.loads(json.dumps(m))} if m else {}
        return aus, m
    n_ = lambda *a, **k: [len(x) for x in pv_(*a, **k)[0]]   # noqa: E731
    ck(n_(['unknown', 'unknown', '0', '0']) == [0] * 4, 'PV_ERSTER_WERT_V1: der neue Tageszaehler wartet auf die erste Sonne, auch nach Mitternacht (0 ohne Einheit)')
    ck([n_(['unknown'], **k) for k in ({'last_valid_state': '812.4'}, {'last_valid_state': DEL}, {'last_reset': DEL}, {'melder': 'rechner'})] + [n_(['3.2']), n_(['unavailable'])] == [[1]] * 6,
       'PV_ERSTER_WERT_V1: lief er schon, ist er kein Verbrauchszaehler, ausgefallen oder am Rechner: Befund wie bisher')
    t_ = n_(['0'] * 40, w='6000')
    ck(t_ == [0] * 6 + [1] * 34, 'PV_ERSTER_WERT_V1: liefert die Anlage 3 kWh und er zaehlt nicht, ist es ein Befund (%s)' % t_)
    ck(n_(['0'] * 5 + ['unavailable', None] + ['0'] * 3, w='6000')[7:] == [1, 1, 1], 'PV_ERSTER_WERT_V1: ein Neustart von Home Assistant faengt nicht von vorn an')
    ck(n_(['0'] * 7, takt=86400) == [0] * 7 and n_(['0'] * 8, takt=86400)[7] == 1, 'PV_ERSTER_WERT_V1: Schnee auf dem Dach ist kein Befund, eine Woche ohne Wert schon')
    ck('noch keinen Wert' in pv_(['0'] * 8, takt=86400)[0][7][0] and pv_(['0', '0'])[1]['kwh'] == 0 and pv_(['0', '3.2'], unit_of_measurement='kWh') == ([[], []], None),
       'PV_ERSTER_WERT_V1: der Satz stimmt, mit dem ersten Wert geht der Merker')
    g_ = [(pv_([w_], unit_of_measurement='kWh', last_valid_state=DEL, melder=m_)[0][0] or [''])[0] for w_, m_ in (('22489', 'integration'), ('1000', 'integration'), ('22489', 'rechner'), ('180', 'integration'))]
    ck('seit der Inbetriebnahme, nicht heute' in g_[0] and all('also Wh statt kWh' in x for x in g_[1:3]) and g_[3] == '', 'GESAMT_TAG_V1: ein Gesamtzaehler heisst so, mit dem Weg zur Abhilfe (%s)' % g_)
    L = fall_lage({'pv.heute_kwh': None}, TAB_TEST, kat, j)
    L.melder = 'integration'
    ck(len(r_pv_wh(L)) == 1 and 'fehlt oder hat keine Einheit' in r_pv_wh(L)[0], 'PV_ERSTER_WERT_V1: fehlt der Zaehler ganz, ist es sofort ein Befund')
    zw = baue_zustaende(fall_spec({'pv.heute_kwh': {'s': '0', 'a': {'unit_of_measurement': DEL, 'last_valid_state': 'None', 'last_reset': '{T-60}'}},
                                   'pv.w': {'s': '6000', 'a': {'unit_of_measurement': 'W'}}}, TAB_TEST), j, TAB_TEST, kat)
    hw = os.path.join(tmp, 'pv_erster')
    os.makedirs(hw)
    D = [lauf(home=hw, jetzt=j + 300 * n, lies=lambda: zw, namen=TAB_TEST, katalog=kat, ce=lambda e: None, setze=lambda *x: None, geraete=lambda k, hh: None,
              env={'ES_IN_APP': '1', 'ES_RECHNER': 'nein'})[0]['stand'] for n in range(8)]
    ck([d[PV_ERSTER_MERKER]['kwh'] for d in D[:3]] == [0, 0.5, 1] and [any('noch keinen Wert' in t for t in d['befunde']) for d in D] == [False] * 6 + [True] * 2,
       'PV_ERSTER_WERT_V1: im ganzen Lauf waechst der Merker, dann der Befund (%s)' % [d.get(PV_ERSTER_MERKER) for d in D[:3]])
    fz_ = {'aus.zeitreihe_plan_48h': {'a': {'wp_rang_status': 'AUS: preis_bis oder reihe leer'}}}
    er_ = [len(r_preisregel(fall_lage(fz_, t_, kat, j))) for t_ in (TAB_TEST, dict(TAB_TEST, namen={k: v for k, v in TAB_TEST['namen'].items() if k != 'automation_wp_steuerung'}))]
    ck(er_ == [1, 0], 'PREISREGEL_FREMD_V1: wo niemand den Rang liest, kein Befund ueber ihn (%s)' % er_)
    p = os.path.join(tmp, 'anlage.json')
    with open(p, 'w', encoding='ascii') as f:
        f.write('{}')
    z = baue_zustaende(fall_spec({'aus.verteiler': None}, TAB_TEST), j, TAB_TEST, kat)
    er = []
    for alter in (600, 3600):
        os.utime(p, (j - alter, j - alter))
        h = os.path.join(tmp, 'fremd_%d' % alter)
        os.makedirs(h)
        d, _ = lauf(home=h, jetzt=j, lies=lambda: z, namen=TAB_TEST, katalog=kat, ce=lambda e: None, setze=lambda *x: None, geraete=lambda k, hh: None, env={'ES_IN_APP': '1', 'ES_RECHNER': 'nein'})
        er.append(([t for t in d['stand']['befunde'] if t.startswith('Kein Plan')], [t for t in d['stand']['hinweise'] if t.startswith('Der erste Plan')]))
    os.remove(p)
    zp = baue_zustaende(fall_spec({}, TAB_TEST), j, TAB_TEST, kat)
    ALT = [EINGANG_FEHLT_PLAN + 'x']

    def reihe(name, takte, saat=None):   # takte: [(Minute, Plan da, Minute der letzten Aenderung an anlage.json oder None)] -> je Takt H (Hinweis), B (Befund) oder -
        h = os.path.join(tmp, 'fremd_' + name)
        os.makedirs(h)
        if saat is not None:
            schreibe_atomar(os.path.join(h, AUSGABE), {'fassung': DATEI_FASSUNG, 'code': VERSION, 'stand': saat})
        w = ''
        for mi, plan, ae in takte:
            if ae is not None:
                with open(p, 'w', encoding='ascii') as f:
                    f.write('{}')
                os.utime(p, (j + 60 * ae, j + 60 * ae))
            elif os.path.exists(p):
                os.remove(p)
            zz = {e: dict(x, **{k_: dt.datetime.fromtimestamp(ts(x[k_], j) + 60 * mi, dt.timezone.utc).isoformat() for k_ in ('last_changed', 'last_updated')}) for e, x in (zp if plan else z).items()}
            d, _ = lauf(home=h, jetzt=j + 60 * mi, lies=lambda: zz, namen=TAB_TEST, katalog=kat, ce=lambda e: None, setze=lambda *x: None, geraete=lambda k, hh: None,
                        env={'ES_IN_APP': '1', 'ES_RECHNER': 'nein'})
            w += 'H' if any(t.startswith('Der erste Plan') for t in d['stand']['hinweise']) else 'B' if any(t.startswith('Kein Plan') for t in d['stand']['befunde']) else '-'
        return w
    for name, takte, saat, soll_ in (
            ('nie', [(0, False, 0), (30, False, 0), (35, False, 0), (60, False, 60), (65, False, 60)], None, 'HHBBB'),   # die Aenderung bei 60 ist keine Entwarnung
            ('dauernd', [(0, False, 0), (25, False, 25), (50, False, 50), (75, False, 75)], None, 'HHBB'),   # staendiges Aendern haelt die Frist nicht an
            ('gab', [(0, True, 0), (5, False, 5), (10, False, 5)], None, '-BB'),   # es gab schon einen Plan
            ('ohne', [(0, False, None), (100, False, 100), (105, False, 100)], None, 'BHH'),   # die App lief schon vor der Einrichtung
            ('alt', [(0, False, 0)], {'befunde': ALT}, 'B')):   # der Befund steht von vor diesem Merker
        w = reihe(name, takte, saat)
        ck(w == soll_, 'FREMD_KLAR: erster Plan, Fall %s: %s, soll %s' % (name, w, soll_))
    if os.path.exists(p):
        os.remove(p)
    ck(er[0][0] == [] and len(er[0][1]) == 1 and len(er[1][0]) == 1 and er[1][1] == [], 'FREMD_KLAR: zehn Minuten nach dem Uebernehmen ein Hinweis, nach einer Stunde der Befund (%s)' % er)


def selbsttest_zeuge_app(ck, tmp, j):   # ZEUGE_APP_V1
    """der ganze Lauf: Auskunft der App, scharf.json und ein Schalter -> Befunde; mit Rechner oder Schalter aus nichts davon"""
    kontakt = 'switch' + '.wp'

    class A(KatAttrappe):
        def geraet(self, i):
            return {'wp': {'ziel': {'art': 'waerme_speichern'}, 'schalten': {'kontakte': [{'entity': kontakt}]}},
                    'lu': {'ziel': {'art': 'waerme_verschieben'}, 'schalten': {'kontakte': [{'entity': kontakt + '_luefter'}]}}}[i]
    G = lambda k_, h_: [{'id': i, 'name': n, 'stellweg': sw, 'kanal': None, 'kanal_grund': 'x', 'scharf': s_} for i, n, sw, s_ in   # noqa: E731
                        (('fehlt', 'F', 'ding_f', True), ('wp', 'Waermepumpe', 'sg_ready', True), ('lu', 'Luefter', 'ding_lu', True))]
    h, kat, zeit = os.path.join(tmp, 'zeuge_app'), Katalog(A()), [1200.0]
    os.makedirs(os.path.join(h, 'motor'))
    iso_ = lambda t: dt.datetime.fromtimestamp(t).astimezone().isoformat()   # noqa: E731
    gefragt, vf = [], []

    def frage(t):
        gefragt.append(t)
        return json.dumps([[kontakt, 'Shelly', 'http://shelly-a.local']]) if 'manufacturer' in t else '{}'
    from basis import zeuge as Z
    alt, sp = Z._hole, fall_spec({}, TAB_TEST)
    Z._hole = lambda u: {'type': 'x'} if u.endswith('/shelly') else {'relays': [{'auto_off': zeit[0]}]}

    def takt(k, kanal_alter, wer='nein', an=True, G=G):
        t = j + 300 * k
        with open(os.path.join(h, 'stellwege.json'), 'w') as f:
            json.dump({'fassung': 'APP_STELLWEGE_V1', 'stand': iso_(t - 60), 'stellwege': {'hausakku': {'eingerichtet': True, 'scharf': an, 'gesperrt': False, 'kanal': {
                'status': 'OK: x', 'stand': iso_(t - kanal_alter * 60), 'betrieb': 'scharf'}}}}, f)
        d, _ = lauf(home=h, jetzt=t, lies=lambda: baue_zustaende(sp, t, TAB_TEST, kat), namen=TAB_TEST, katalog=kat, ce=frage, setze=lambda *a: None, frei=False, geraete=G, env={'ES_IN_APP': '1', 'ES_RECHNER': wer})
        vf.append(d['regeln']['vorgabe_fehlt']['texte'])
        return [d['regeln'][x]['texte'][:1] for x in ('treiber_kanal', 'notabschaltung')] + [d['regeln']['platz']['befund'] == 'nein']
    try:
        ck(takt(0, 5) == [[], [], True] and 'luefter' not in ' '.join(gefragt), 'ZEUGE_APP: gesund still, der Luefter wird nicht gefragt')
        zeit[0] = 0.0
        a, b = takt(7, 50)[:2]
        ck(a and a[0].startswith('Hausakku: ob die Vorgabe') and b and 'Der Schalter geht nicht mehr' in b[0], 'ZEUGE_APP: Manager steht, Notabschaltung weg (%s)' % [a, b])
        ck(takt(8, 50, 'ja')[:2] == [[], []], 'ZEUGE_APP: mit Rechner meldet nur er')
        a = takt(9, 5, an=False)[0]
        ck(a and 'stellt aber nicht' in a[0], 'ZEUGE_APP: ohne Eintrag in scharf.json heisst eingeschaltet (%s)' % a)
        with open(os.path.join(h, 'motor', SCHARF_DATEI), 'w') as f:
            f.write('kaputt')
        ck(takt(10, 5, an=False, G=lambda k_, h_: None)[0] == [] and vf[-1] and vf[-1][0].startswith('Die App stellt nichts mehr'), 'ZEUGE_APP: Haus nur mit Akku, Sperr-Datei kaputt: ein Befund (%s)' % vf[-1:])
        globals()['ZEUGE_APP'] = False
        ck(takt(11, 50)[:2] == [[], []], 'ZEUGE_APP aus: wie vorher')
    finally:
        globals()['ZEUGE_APP'] = True
        Z._hole = alt


def selbsttest_ohne_rechner(ck, tmp, j):   # OHNE_RECHNER_V1 (WAECHTER_V13)
    """wer meldet (Umgebung) und das Schweigen der Liste nur ohne Rechner; die Datei traegt melder auch, wenn HA nicht lesbar ist"""
    ck(melder_lage({}) == melder_lage({'ES_RECHNER': 'nein'}) and melder_lage({})[0] == 'rechner', 'melder: ohne ES_IN_APP immer rechner')
    ck(melder_lage({'ES_IN_APP': '1', 'ES_RECHNER': 'ja'})[0] == 'rechner' and melder_lage({'ES_IN_APP': '1', 'ES_RECHNER': 'nein'})[0] == 'integration'
       and melder_lage({'ES_IN_APP': '1'})[0] == 'unbekannt' and melder_lage({'ES_IN_APP': '1', 'ES_RECHNER': 'vielleicht'})[0] == 'unbekannt',
       'melder: App ja/nein/fehlt/kaputt -> rechner/integration/unbekannt/unbekannt')
    kat = Katalog(KatAttrappe())
    for wer, still in (('integration', True), ('rechner', False), ('unbekannt', False), (None, False)):
        L = fall_lage({'_vorher': {}}, TAB_TEST, kat, j)
        L.melder = wer
        e = rechne(L)
        L.anlauf_min = lambda: 9999
        h = rechne_hinweise(L)
        g = [k for k in OHNE_RECHNER_STILL if (e.get(k) or h.get(k) or {}).get('np') == OHNE_RECHNER_GRUND]
        ck((len(g) == len(OHNE_RECHNER_STILL)) if still else (g == []), 'ohne Rechner: melder %s -> Liste %s' % (wer, 'still (nicht pruefbar mit Grund)' if still else 'rechnet'))
        if still:
            andere = [k for k, r in list(e.items()) + list(h.items()) if k not in OHNE_RECHNER_STILL + FREMD_KLAR_STILL and r['np'] == OHNE_RECHNER_GRUND]
            ck(andere == [] and all(k in e or k in h for k in OHNE_RECHNER_STILL), 'ohne Rechner: nur die Liste schweigt, jeder Name der Liste ist eine Regel')
    for wer, laut in (('integration', False), ('rechner', True), ('unbekannt', True)):   # Gegenprobe: dieselbe Lage meldet mit Rechner
        L = fall_lage({'_vorher': {}, 'aus.platte_frei': None}, TAB_TEST, kat, j)
        L.anlauf_min = lambda: 9999
        L.melder = wer
        t_ = rechne(L)['lxc_zeuge']['texte']
        ck(bool(t_) == laut and (not t_ or t_[0].startswith('LXC-Zeuge fehlt')), 'LXC-Zeuge fehlt, melder %s -> %s' % (wer, 'Befund' if laut else 'still'))
    h_ = os.path.join(tmp, 'ohne_rechner')
    d, _ = lauf(home=h_, jetzt=j, lies=lambda: {}, namen={}, katalog=kat, setze=lambda *a: None, frei=False, geraete=lambda k_, hh: None,
                env={'ES_IN_APP': '1', 'ES_RECHNER': 'nein'})
    ck(d.get('melder', {}).get('wer') == 'integration' and d.get('ok') is False, 'Datei: melder steht auch, wenn HA nicht lesbar ist')
    a_ = anzeige_teil({'befunde': ['Luefter tot'], 'hinweise': ['Waechter ueber'], 'befund_merk': [['Luefter tot', 'x', 'y', 'Luefter tot'], ['kaputt']]})
    ck(a_ == {'befunde': [worte('Luefter tot')], 'hinweise': [worte('Waechter ueber')], 'merk': {'Luefter tot': worte('Luefter tot')}} and a_['befunde'][0] != 'Luefter tot',
       'Datei: anzeige in der Wortliste, kaputter Merker ohne Folgen')
    st_ = {'befunde': ['Pumpe 12 steht', 'Fuehler weg'], 'befund_reif': [merk_schluessel('Pumpe 34 steht')]}
    ck(junge_befunde(st_) == ['Fuehler weg'] and junge_befunde({'befunde': ['a']}) == ['a'] and junge_befunde({}) == [], 'UNREIF_GELB_V1: jung ist, was nicht reif ist (Ziffern zaehlen nicht)')
    d, _ = lauf(home=h_, jetzt=j, lies=lambda: {'x.y': {'state': '1'}}, namen={}, katalog=kat, setze=lambda *a: None, frei=False, geraete=lambda k_, hh: None,
                env={'ES_IN_APP': '1', 'ES_RECHNER': 'nein'})
    ck(d.get('ok') is True and isinstance(d.get('anzeige'), dict) and d['anzeige']['befunde'] == [worte(t) for t in d['stand']['befunde']], 'Datei: anzeige im Lauf')
    zr_ = baue_zustaende(fall_spec(BYR, TAB_TEST), j, TAB_TEST, kat)   # REIF_OHNE_NAME_V1: ohne Tabelle und ohne Freigabe wird ein Befund trotzdem reif, genau einmal neu
    kw_ = KatAttrappe(); wo_ = []   # OHNE_TEIL_STILL_V1: Waermepumpe ohne Puffer, nie ein Waermeplan -- heizt sie das Haus, ist das ein Fehler, heizt sie nur das Warmwasser, Absicht
    for st_, hk_, wp_ in (('puffer', 12000, None), ('puffer', None, None), ('puffer, waermepumpe', 12000, None), ('hausakku', None, None), ('puffer', None, {}), ('puffer', 12000, {'speicher': 'ww'}), ('puffer', None, {'speicher': 'haus, ww'})):
        kw_.dinge = lambda art=None, hk_=hk_, wp_=wp_: ([{'platz': 'waermepumpe', 'id': 'wp', 'kennwerte': wp_}] if wp_ is not None else []) if art == 'waermeerzeuger' else [{'platz': 'haus', 'id': 'haus', 'kennwerte': {} if hk_ is None else {'heizwaerme_kwh_jahr': hk_}}]
        zw_ = baue_zustaende(fall_spec({'aus.waermeplan_48h': None, 'aus.verteiler': {'a': {'status': 'OK \u00b7 ohne %s: Groesse null' % st_}}}, TAB_TEST), j, TAB_TEST, Katalog(kw_))
        wo_.append(len(r_waermeplan(Lage(zw_, j, TAB_TEST, Katalog(kw_)))))
    ck(wo_ == [1, 0, 0, 1, 1, 0, 1], 'waermeplan ohne Puffer: gemeldet wird er nur, wo er hingehoert (%s)' % wo_)
    wo_ = []   # GA_WETTER_V1 / WETTER_UEBERALL_V1: ohne Puffer und ohne Heizung nur Wetter -- gemeldet ab 6 h und nur, was dieses Haus betrifft
    AU_, PV_ = {'platz': 'auto'}, {'platz': 'pv'}
    HZ_ = {'platz': None, 'geraet': {'vorlage': 'nachtspeicher'}}; kw_.stellweg = lambda k: {'steller': sw_}
    for d_, alt_, st_, sw_ in (([AU_, HZ_], 21660, 'puffer, waermepumpe', 'eigen'), ([PV_], 21660, 'puffer, waermepumpe', 'eigen'), ([AU_, HZ_, PV_], 21660, 'puffer, waermepumpe', 'eigen'), ([PV_], 3660, 'puffer, waermepumpe', 'eigen'), ([], 21660, 'puffer, waermepumpe', 'eigen'), ([AU_, HZ_], 21660, 'hausakku', 'eigen'), ([AU_, PV_], 21660, 'puffer, waermepumpe', 'evcc')):
        kw_.dinge = lambda art=None, d_=d_: d_ if art is None else []
        zw_ = baue_zustaende(fall_spec({'aus.waermeplan_48h': {'a': {'publiziert_um': '{T-%d}' % alt_, 'wetter_quelle': 'Speicher', 'wetter_reicht_bis': '{T+60}', 'wetter_stand': '{T-7200}'}}, 'aus.verteiler': {'a': {'status': 'OK \u00b7 ohne %s: Groesse null' % st_}}}, TAB_TEST), j, TAB_TEST, Katalog(kw_))
        wo_.append([(''.join(b_ for b_, x_ in (('A', 'Autofahrten'), ('S', 'Schnee auf den Solarmodulen')) if x_ in (r_(Lage(zw_, j, TAB_TEST, Katalog(kw_))) or [''])[0]) or 'x' * len(r_(Lage(zw_, j, TAB_TEST, Katalog(kw_))))) for r_ in (r_waermeplan, r_wetter_vorrat)])
    ck(wo_ == [['A', 'A'], ['S', 'S'], ['AS', 'AS'], ['', 'S'], ['', ''], ['x', 'x'], ['S', 'S']], 'fehlt nur das Wetter, steht da, was ohne es anders ist (%s)' % wo_)
    nur = {k: w for k, w in TAB_TEST.items() if k != 'namen'}
    nur['namen'] = {k: w for k, w in TAB_TEST['namen'].items() if k != 'systemcheck'}
    neu_, reif_ = [], []
    for k in range(6):
        d, _ = lauf(home=os.path.join(tmp, 'reif_ohne_name'), jetzt=j + 300 * k, lies=lambda: zr_, namen=nur, katalog=kat, setze=lambda *a: None, frei=False, geraete=lambda k_, hh: None,
                    env={'ES_IN_APP': '1', 'ES_RECHNER': 'nein'})
        neu_.append(sum(1 for t in d['stand']['befund_neu'] if t == BYR_T)); reif_.append(K_BYR in d['stand']['befund_reif'])
    ck(neu_ == [0, 0, 0, 1, 0, 0] and reif_ == [False] * 3 + [True] * 3 and d['meldet'] is False and d['gesendet']['grund'].startswith('nicht freigegeben'),
       'ohne Rechner: der Befund wird reif und einmal neu, obwohl kein Name fuer den Sensor da ist (%s %s %s)' % (neu_, reif_, d['gesendet']))
    def ausfall_(mods, wer='integration'):   # AUSFALL_FREMD_V1, EINGANG_TOT_V1
        L = fall_lage(_et(mods, wer=wer, eingang={'evcc': j - 60}), TAB_TEST, kat, j)
        return r_ausfall(L) + r_eingang_tot(L)
    tot, kurz = {'s': 'unavailable', 'lc': 7260}, {'s': 'unavailable', 'lc': 7200}
    alle = [(n_, r_) for n_, _f, R_ in EINGANG_TEILE for r_ in R_]
    ck(ausfall_({}) == [] and ausfall_({r_: kurz for _n, r_ in alle}) == [], 'EINGANG_TOT_V1 gesund und genau an der Grenze: still')
    for n_, r_ in alle:
        t_ = ausfall_({r_: tot, '_roh': {'sun' + '.sun': {'s': 'above_horizon', 'lc': 20000, 'a': {'next_rising': '{T+66400}', 'next_setting': '{T+8800}'}}}})
        ck(len(t_) == 1 and t_[0].startswith('Keine Werte seit 10.11. 09:34: ' + n_ + ' -- ') and 'Gen24' not in t_[0] and 'SG4' not in t_[0], 'EINGANG_TOT_V1 %s tot -> eine Meldung (%s)' % (r_, t_))
    t_ = ausfall_({r_: dict(tot, lc=7260 + 1200 * list(EINGANG_FOLGE).index(n_)) for n_, r_ in alle if n_ != 'PV-Anlage'})
    ck(len(t_) == len(EINGANG_TEILE) - 1 == len({merk_schluessel(x_) for x_ in t_}), 'EINGANG_TOT_V1 alles nacheinander tot: je Geraet ein Satz mit eigenem Reife-Schluessel (%s)' % len(t_))
    t_ = ausfall_({'d2.modus': {'s': 'unknown', 'lc': 7260}})
    ck(len(t_) == 1 and 'Zusatzakkus' in t_[0] and 'ecoflow' not in t_[0].split(' -- ')[1], 'AUSFALL_FREMD_V1 Zusatzakku ohne Skriptnamen (%s)' % t_)
    # QUELLE_NENNEN_V1: hinter einem umgerechneten Wert zaehlt und heisst die Quelle
    S_ = 'sensor' + '.'
    nz_ = lambda q_, **k_: dict({'s': 'unavailable', 'lc': 1.8e9, 'a': {'norm': {'paar': list(q_)}, 'quellen': {x_: None for x_ in q_}}}, **k_)
    T_ = lambda **r_: ausfall_({'netz.w': nz_((S_ + 'bezug', S_ + 'einsp')), '_roh': {S_ + k_: w_ for k_, w_ in r_.items() if w_ is not None}})
    da_ = {'s': '350', 'lc': 30}
    ck([len(T_(bezug=b_, einsp=e_)) for b_, e_ in ((dict(s='unavailable', lc=1200), dict(s='0', lc=36000)), (dict(s='unavailable', lc=7200), da_))] == [0, 0], 'QUELLE_NENNEN_V1 erst kurz weg: still, auch wenn die andere Quelle laenger auf 0 steht')
    t_ = T_(bezug=da_, einsp=dict(s='unavailable', lc=7260))
    ck(len(t_) == 1 and t_[0].startswith('Keine Werte seit 10.11. 09:34: Netzzaehler -- ') and S_ + 'einsp)' in t_[0], 'QUELLE_NENNEN_V1 die tote Quelle mit ihrer eigenen Zeit (%s)' % t_)
    alt_ = {'_vorher': {'eingang': {'tot': {'Netzzaehler': {'seit': j - 7260}}}}}
    U_ = lambda **r_: ausfall_(dict({'netz.w': nz_((S_ + 'bezug', S_ + 'einsp')), '_roh': {S_ + k_: w_ for k_, w_ in r_.items()}}, **alt_))
    t_ = U_(bezug=da_)
    ck(len(t_) == 1 and 'einsp gibt es nicht mehr' in t_[0] and T_(bezug=da_) == [], 'QUELLE_NENNEN_V1 Quelle verschwunden: nach der Frist gesagt (%s)' % t_)
    t_ = U_(bezug=da_, einsp=da_)
    ck(len(t_) == 1 and 'bezug und 1 weitere' in t_[0] and 'es_norm' not in t_[0], 'QUELLE_NENNEN_V1 Quellen leben, der Wert ist unbrauchbar (%s)' % t_)
    ck(ausfall_({'netz.w': nz_((S_ + 'bezug', S_ + 'einsp'), s='350', lc=60), '_roh': {S_ + 'bezug': da_, S_ + 'einsp': da_}}) == []
       and ausfall_({'pv.prognose_morgen_kwh': nz_((S_ + 'vorschau',), a={'norm': {'reihe': 'x', 'quelle': S_ + 'vorschau'}, 'quellen': {S_ + 'vorschau': '1'}}), '_roh': {S_ + 'vorschau': da_}, '_vorher': {'eingang': {'tot': {'Solar-Prognose': {'seit': j - 9000}}}}}) == [],
       'QUELLE_NENNEN_V1 gesund und eine Reihe mit Luecke: still')
    pv_ = lambda lc_: ausfall_({'pv.w': nz_((S_ + 'dach_a', S_ + 'dach_b'), s='900', a={'unit_of_measurement': 'W', 'norm': {'summe': 'x'}, 'quellen': {S_ + 'dach_a': '1', S_ + 'dach_b': '1'}}),
                                '_roh': {S_ + 'dach_a': dict(s='450', lc=30000), S_ + 'dach_b': dict(s='450', lc=lc_), 'sun' + '.sun': {'s': 'below_horizon', 'lc': 30000}}})
    ck([len(pv_(60)), len(pv_(30000))] == [0, 1], 'EINGANG_TOT_V1 PV aus zwei Daechern steht erst, wenn beide stehen (die Zeit kommt aus den Quellen)')
    ck(ausfall_({'auto.w': nz_((S_ + 'box_kw',)), '_roh': {S_ + 'box_kw': dict(s='unknown', lc=9000)}}) == [], 'QUELLE_NENNEN_V1 Wallbox wartet nach dem Neustart, auch hinter einem umgerechneten Wert: still')
    # eine Ursache, eine Meldung: fehlt wegen eines Messwerts der Plan, dann sagt 'Kein Plan', welcher
    kp_ = lambda mods, wer='integration': (lambda L: r_kein_plan(L) + r_eingang_tot(L))(fall_lage(_et(dict({'aus.verteiler': {'a': {'auto_ladung': 'OK', 'status': 'FEHLER: x_ladezustand'}}}, **mods), wer=wer, eingang={'evcc': j - 60}), TAB_TEST, kat, j))
    t_ = [kp_({'puffer.oben_c': dict(tot, lc=x_), 'netz.w': dict(tot, lc=x_)}) for x_ in (1200, 7260)]
    ck([len(x_) for x_ in t_] == [1, 1] and t_[0] == t_[1] and t_[0][0].startswith(EINGANG_FEHLT_PLAN + 'Netzzaehler, Pufferspeicher (') and 'x_ladezustand' not in t_[0][0], 'EINGANG_TOT_V1 kein Plan ohne Messwert: ein Satz vor und nach der Frist (%s)' % t_)
    t_ = kp_({'akku.soc': tot})   # AKKU_BLIND_V1: ohne Ladestand rechnet der Verteiler weiter, ein fehlender Plan hat einen anderen Grund
    ck(len(t_) == 2 and 'es fehlen Werte' not in t_[0] and 'x_ladezustand' in t_[0] and 'Hausakku' in t_[1], 'AKKU_BLIND_V1 kein Plan: der Akku ist nie schuld daran (%s)' % t_)
    t_ = kp_({'akku.soc': tot, 'aus.verteiler': {'lu': 20000, 'a': {'status': 'OK'}}})
    ck(len(t_) == 2 and 'es fehlen Werte' not in t_[0] and 'Hausakku' in t_[1], 'EINGANG_TOT_V1 der Verteiler rechnet gar nicht: der Grund bleibt, der Akku kommt dazu (%s)' % t_)
    t_ = [kp_({}), kp_({'auto.verbunden': tot}), kp_({'akku.soc': tot}, 'rechner')]
    L_ = lambda min_: r_kein_plan(fall_lage(_et({'aus.verteiler': {'a': {'status': 'FEHLER: x_ladezustand'}}}, eingang={'plan': j - 60 * min_}, befunde=[EINGANG_FEHLT_PLAN + 'x']), TAB_TEST, kat, j))[0]
    ck([L_(m_).startswith(EINGANG_FEHLT_PLAN + 'sie sind wieder da') for m_ in (30, 31)] == [True, False], 'EINGANG_TOT_V1 kein Plan: der Messwert ist wieder da, der Planer bekommt 30 min')
    ck([len(x_) for x_ in t_] == [1, 2, 1] and all('x_ladezustand' in x_[0] for x_ in t_), 'EINGANG_TOT_V1 kein Plan aus anderem Grund: der Grund bleibt, die Wallbox kommt dazu (%s)' % t_)
    hp_ = lambda art, st, wer='integration': h_erster_plan(fall_lage(_et({'aus.verteiler': {'a': {'auto_ladung': 'OK', 'status': st}}, '_extra': {'plan_lage': ('Satz.', art)}}, wer=wer), TAB_TEST, kat, j))   # noqa: E731
    t_ = [hp_('start', 'FEHLER: x'), hp_('start', 'OK'), hp_('offen', 'FEHLER: x'), hp_('genau', 'FEHLER: x'), hp_('start', 'FEHLER: x', 'rechner')]
    ck(t_ == [['Noch kein Plan: Satz.'], [], [], [], []], 'PLAN_START_V1 kurz nach dem Start ohne Plan ein Hinweis statt gruen, mit Plan keiner (%s)' % t_)
    wf_ = {'aus.verteiler': {'a': {'auto_ladung': 'OK', 'status': 'FEHLER: Waermeplan zeiten fehlt oder != 48'}}}   # AUSFALL_KLAR_V1
    t_ = [kp_(dict(wf_, **{'puffer.oben_c': tot})), kp_(dict(wf_, _extra={'plan_lage': ('Satz.', 'offen')}))]
    ck(len(t_[0]) == 1 and t_[0][0].startswith(EINGANG_FEHLT_PLAN + 'Pufferspeicher (') and 'Planers' not in t_[0][0] and t_[1] == ['Kein Plan: Satz. Meldung des Planers: ' + wf_['aus.verteiler']['a']['status']],
       'AUSFALL_KLAR_V1 der Pufferfuehler fehlt: kein Programmtext dahinter; ist die Ursache offen, bleibt er (%s)' % t_)
    pr_ = lambda st, befunde=(), art='genau': (lambda L: r_kein_plan(L) + r_eingang_tot(L))(fall_lage(_et({'preis.tibber': tot, 'aus.verteiler': {'a': {'auto_ladung': 'OK', 'status': st}}, '_extra': {'plan_lage': ('Das Wetter fehlt.', art)}}, eingang={'evcc': j - 60}, befunde=list(befunde)), TAB_TEST, kat, j))   # noqa: E731
    t_ = [pr_('FEHLER: x'), pr_('OK'), pr_('FEHLER: x', ['Keine Werte seit 10.11. 09:34: Strompreis -- x']), pr_('FEHLER: x', (), 'start')]
    ck([len(x_) for x_ in t_] == [1, 1, 2, 0] and t_[0] == ['Kein Plan: Das Wetter fehlt.'] and all('Strompreis' in x_[-1] for x_ in t_[1:3]),
       'AUSFALL_KLAR_V1 Strompreis: ohne Plan still (auch nach dem Start), mit Plan gemeldet, was schon gemeldet ist, bleibt (%s)' % t_)
    pg_ = {k_: tot for k_ in ('preis.tibber', 'pv.prognose_rest_kwh', 'pv.prognose_heute_kwh', 'pv.prognose_morgen_kwh')}
    nt_ = lambda st, m, befunde=(), **v_: r_eingang_tot(fall_lage(_et(dict({'aus.verteiler': {'a': {'auto_ladung': 'OK', 'status': st}}, '_extra': {'plan_lage': ('Das Wetter fehlt.', 'genau')}}, **m), eingang=dict({'evcc': j - 60}, **v_), befunde=list(befunde)), TAB_TEST, kat, j))   # noqa: E731
    er_ = {'aus.zeitreihe_plan_48h': {'a': {'pv_ersatz': {'art': 'ausfall', 'seit': tsc(j - 12000, '%Y-%m-%dT%H:%M:%S+01:00')}}}}
    t_ = [nt_('FEHLER: x', pg_), nt_('OK', pg_), nt_('FEHLER: x', er_), nt_('OK', er_), nt_('FEHLER: x', er_, ['Keine PV-Prognose seit x']), nt_('FEHLER: x', dict(pg_, **{'netz.w': tot}))]
    ck([len(x_) for x_ in t_] == [0, 1, 0, 1, 1, 1] and 'Solar-Prognose, Strompreis' in t_[1][0] and t_[3][0].startswith('Keine PV-Prognose'), 'AUSFALL_KLAR_V1 Preis und Prognose: ohne Plan still, mit Plan gemeldet, der Netzzaehler immer (%s)' % t_)
    def pf_(rolle=True, st='OK', befunde=()):
        L_ = fall_lage(_et(dict(_PQ('FALLBACK 0.30'), **{'aus.verteiler': {'a': {'auto_ladung': 'OK', 'status': st}}}), eingang={'preis': j - 20000}, befunde=list(befunde)), TAB_TEST, kat, j)
        n_ = L_.n_opt
        L_.n_opt = lambda k_: n_(k_) if rolle or k_ != 'preis.tibber' else None
        return r_eingang_tot(L_)
    t_ = [pf_(), pf_(False), pf_(st='FEHLER: x'), pf_(st='FEHLER: x', befunde=['Keine Strompreise seit x'])]
    ck([len(x_) for x_ in t_] == [1, 0, 0, 1], 'PREIS_FEHLT_V1 Ersatzpreis: gemeldet; ohne Preisquelle im Haus und ohne Plan still, Gemeldetes bleibt (%s)' % t_)
    wp_ = lambda pub, mods=None, wer='integration': r_waermeplan(fall_lage(_et(dict({'aus.verteiler': {'a': {'auto_ladung': 'OK', 'status': 'OK'}}, 'aus.waermeplan_48h': {'a': {'publiziert_um': pub}}}, **(mods or {})), wer=wer), TAB_TEST, kat, j))   # noqa: E731
    fr_ = dict(tot, lc=2700)
    t_ = [wp_(DEL), wp_('{T-3660}'), wp_('{T-3600}'), wp_(DEL, {'puffer.oben_c': fr_}), wp_('{T-3660}', {'aussen.kessel_c': fr_}), wp_(DEL, {'anlauf': {'lc': 900}}), wp_(DEL, {'puffer.oben_c': fr_, '_vorher': {'befunde': ['Der Waermebedarf fehlt gerade -- x']}}),
          wp_('{T-21660}', {'aus.verteiler': {'a': {'auto_ladung': 'OK', 'status': 'OK . ohne puffer, waermepumpe: Groesse null'}}})]
    ck([len(x_) for x_ in t_] == [1, 1, 0, 0, 0, 0, 1, 1] and t_[7][0].startswith('Die Aussentemperatur fuer den Plan ist seit 361 min nicht neu abgerufen -- ') and t_[0][0].startswith('Der Waermebedarf fehlt gerade -- ') and t_[1][0].startswith('Der Waermebedarf ist seit 61 min nicht neu gerechnet -- ')
       and not re.search('sensor|Cron|Verteiler', ' '.join(t_[0] + t_[1])) and all(re.match(KLAR_MUSTER, x_[0]) for x_ in t_[:2] + t_[7:]) and wp_(DEL, {'puffer.oben_c': fr_}, 'rechner')[0].startswith('Waermeplan ohne Zeitstempel ('),
       'AUSFALL_KLAR_V1 Waermeplan alt: ein Satz ohne Technik, still, solange Puffer oder Aussentemperatur fehlt; mit Rechner wie bisher (%s)' % t_)
    x_ = {'aus.verteiler': {'a': {'status': 'FEHLER: x'}}, '_extra': {'plan_lage': ('Trage den Verbrauch ein.', 'genau')}}   # PLAN_LAGE_V1
    ck([kp_(dict(x_, _extra={'plan_lage': ('Satz.', a_)})) for a_ in ('start', 'offen')] == [[], ['Kein Plan: Satz. Meldung des Planers: FEHLER: x']], 'PLAN_LAGE_V1 kurz nach dem Start kein Befund, sonst Satz und Meldung des Planers')
    ck([kp_(x_), kp_(x_, 'rechner')[0][:20], kp_({'aus.verteiler': {'a': {'status': 'OK'}}, '_extra': x_['_extra']})] == [['Kein Plan: Trage den Verbrauch ein.'], 'Kein Plan: FEHLER: x', []],
       'PLAN_LAGE_V1 der Systemcheck sagt am Haus ohne Rechner denselben Satz wie die Seite, nur ohne Plan')
    with tempfile.TemporaryDirectory() as h_:
        t_ = []
        for x_ in ({'genau': True}, {'genau': False}, {'genau': False, 'start': True}, {'genau': True, 'um': j - 901}, {'genau': True, 'fassung': 'x'}, {'genau': True, 'grund': 5}):
            with open(os.path.join(h_, 'plan_lage.json'), 'w', encoding='ascii') as f:
                json.dump(dict({'fassung': 'PLAN_LAGE_V1', 'um': j, 'grund': ' Satz. '}, **x_), f)
            t_.append(plan_lage_app(h_, j))
        ck(t_ == [('Satz.', 'genau'), ('Satz.', 'offen'), ('Satz.', 'start'), None, None, None] and plan_lage_app(os.path.join(h_, 'weg'), j) is None, 'PLAN_LAGE_V1 nur der frische Satz der App (%s)' % t_)

    def frost_(Q_, wer='integration', neu=None):   # der Netzzaehler: Alter je Quelle
        L = fall_lage({'_vorher': {}, 'netz.w': nz_(tuple(S_ + k_ for k_ in Q_), s='1', lu=36000), '_roh': {S_ + k_: w_ for k_, w_ in Q_.items()}}, TAB_TEST, kat, j)
        L.melder = wer
        for k_ in neu or ():
            L.Z[S_ + k_]['last_reported'] = dt.datetime.fromtimestamp(j - 5, dt.timezone.utc).isoformat()
        return netz_min(L, L.n('netz.w'))
    null_ = dict(s='0', lc=36000)
    ck([frost_({'b': da_, 'e': null_}), frost_({'b': dict(s='350', lc=900), 'e': null_}), frost_({'b': dict(s='0.0', lc=120), 'e': null_}), frost_({'b': da_, 'e': dict(s='1200', lc=36000)}),
        frost_({'b': dict(s='350', lc=900)}, neu=('b',)), frost_({'b': dict(s='350', lc=900)}, wer='rechner', neu=('b',))] == [0, 15, 2, 600, 0, 15],
       'QUELLE_NENNEN_V1 Netzzaehler: die Einspeisung steht nachts still auf 0, das ist kein Ausfall; der Bezug und eine Einspeisung ueber 0 schon')
    ck(ausfall_({'akku.soc': tot}, 'rechner') == [] and 'Gen24' in ausfall_({'netz.w': tot}, 'rechner')[0], 'AUSFALL_FREMD_V1 mit Rechner wie bisher')
    L = fall_lage({'_vorher': {}, 'netz.w': {'lu': 7260}}, TAB_TEST, kat, j); L.melder = 'integration'
    ck('weder Netzbezug' in rechne(L)['netzzaehler']['texte'][0], 'AUSFALL_FREMD_V1 eingefrorener Zaehler ohne WP-Worte')
    globals()['OHNE_RECHNER'] = False
    try:
        L = fall_lage({'_vorher': {}}, TAB_TEST, kat, j)
        L.melder = 'integration'
        ck(all((rechne(L).get(k) or {}).get('np') != OHNE_RECHNER_GRUND for k in OHNE_RECHNER_STILL), 'OHNE_RECHNER False: alles rechnet wie V12')
    finally:
        globals()['OHNE_RECHNER'] = True


def verlauf_netz(ck, kat, j):   # NETZ_TAKT_V1: drei Tage, der Zaehler sendet nur alle 15 min; danach bleibt er auf einer Zahl
    v, laut, erst, t0 = None, 0, None, j - 3 * 86400
    for n in range(3 * 288 + 36):
        t = t0 + 300 * n
        neu = min(t - t % 900, j)
        L = fall_lage(_et({'netz.w': {'s': str(200 + int(neu / 900) % 7), 'a': _W, 'lc': t - neu, 'lu': (t - neu) if t <= j else 20}}, netz_takt=v), TAB_TEST, kat, t)
        r_ = r_netzzaehler(L)
        v = json.loads(json.dumps(netz_takt(L)))
        laut += bool(r_) and t <= j
        erst = (t - j) / 60 if r_ and erst is None else erst
    ck(laut == 0 and erst == 50, 'Netzzaehler sendet alle 15 min: nie gemeldet, klebt er, nach dem Dreifachen (%s, %s)' % (laut, erst))
    v, um, erst = None, None, None   # sendet jede Minute; vor zwei Tagen war die App acht Stunden aus
    for n in range(3 * 288 + 36):
        t = t0 + 300 * n
        if 200 <= n < 296:
            continue
        L = fall_lage(_et({'netz.w': {'s': str(201 + (n if t <= j else 0) % 7), 'a': _W, 'lc': 20 if t <= j else t - j, 'lu': 20 if t <= j else t - j}}, netz_takt=v, eingang={'um': um}), TAB_TEST, kat, t)
        r_ = r_netzzaehler(L)
        v, um = json.loads(json.dumps(netz_takt(L))), t
        erst = (t - j) / 60 if r_ and erst is None else erst
    ck(erst == 20, 'eine Pause der App ist keine Pause des Zaehlers (%s)' % erst)
    for noch, weg, soll in ((False, False, 1445), (True, True, 20), ('einmal', False, 1445)):   # stirbt auf 0; sendet er sonst auch dieselbe Zahl noch einmal? weg: am Vortag 8 h unavailable
        v, um, erst, laut = None, None, None, 0
        for n in range(3 * 288 + 300):
            t = t0 + 300 * n
            lebt, tot = t <= j, weg and 400 <= n < 496
            L = fall_lage(_et({'netz.w': {'s': 'unavailable' if tot else '0' if not lebt or n % 3 else str(200 + n % 7), 'a': _W, 'lc': 300 * (n % 3) + 20 if lebt else t - j, 'lu': 300 * (n % 3) + 20 if lebt else t - j}}, netz_takt=v, eingang={'um': um}), TAB_TEST, kat, t)
            if noch is True or noch and n % 288 == 7:   # 'einmal': HA startet einmal am Tag neu und liest denselben Wert noch einmal
                L.Z[L.n('netz.w')]['last_reported'] = dt.datetime.fromtimestamp(t - 5 if lebt else j, dt.timezone.utc).isoformat()
            r_ = r_netzzaehler(L)
            v, um = json.loads(json.dumps(netz_takt(L))), t
            laut += bool(r_) and lebt
            erst = (t - j) / 60 if r_ and erst is None else erst
        ck(laut == 0 and erst == soll, 'Netzzaehler stirbt auf 0 (sendet Gleiches %s, vorher weg %s): %s statt %s min, falsch %s' % (noch, weg, erst, soll, laut))


def verlaeufe(ck, verlauf):   # EINGANG_TOT_V1: mehrere Tage am Stueck
    hell = lambda mi: 510 <= mi % 1440 < 930
    pv = lambda mi, da=True: {'pv.w': str(500 + mi % 7) if hell(mi) and da else 'unavailable'}
    n_, l_ = verlauf(lambda mi: dict(pv(mi), **({} if hell(mi) else {'akku.soc': 'unavailable'})), 3)
    ck(n_ == [] and l_ == [], 'Verlauf: Wechselrichter und Akku schlafen jede Nacht -> still (%s)' % n_)
    n_, l_ = verlauf(lambda mi: dict(pv(mi), **({'netz.w': 'unavailable'} if mi >= 600 else {})), 2, neustart=(1200, 1980))
    ck([x_[0] for x_ in n_] == [750] and l_ == [], 'Verlauf: Ausfall ueber zwei Neustarts -> eine Meldung, keine Entwarnung (%s %s)' % (n_, l_))
    n_, l_ = verlauf(lambda mi: dict(pv(mi, not 1560 <= mi < 3700), **({'netz.w': 'unavailable', 'akku.soc': 'unavailable'} if 1560 <= mi < 3700 else {})), 3)
    ck(len(n_) == 1 and len(l_) == 1, 'Verlauf: Wechselrichter stirbt nachts -> eine Meldung, auch wenn morgens die PV fehlt, eine Entwarnung (%s %s)' % (n_, l_))
    n_, l_ = verlauf(lambda mi: dict(pv(mi), **{k: 'unavailable' for k, a_, b_ in (('ww.oben_c', 600, 840), ('haus.eg_c', 600, 1300), ('aussen.kessel_c', 780, 1300), ('preis.tibber', 780, 1300)) if a_ <= mi < b_}), 1)
    ck([x_[0] for x_ in n_] == [750, 930], 'Verlauf: zwei Ursachen -> zwei Meldungen, keine dritte, wenn eine Gruppe schrumpft (%s)' % n_)
    n_, l_ = verlauf(lambda mi: pv(mi, not 1440 <= mi < 4320), 4, neustart=(2200,))
    ck(n_ == [], 'Verlauf: zwei Tage Schnee mit Neustart -> still (%s)' % n_)
    n_, l_ = verlauf(lambda mi: pv(mi, mi < 2010), 2)
    ck([x_[0] for x_ in n_] == [2160], 'Verlauf: die PV liefert morgens und stirbt um halb zehn -> nach gut zwei Stunden, nicht der Schlaf der Nacht (%s)' % n_)
    n_, l_ = verlauf(lambda mi: pv(mi, mi < 1970), 2)
    ck([x_[0] for x_ in n_] == [2130], 'Verlauf: die PV stirbt 20 min nach dem Aufwachen mit 500 W -> am selben Tag (%s)' % n_)
    n_, l_ = verlauf(lambda mi: {'pv.w': '-%d' % (500 + mi % 7) if hell(mi) and mi < 1970 else 'unavailable'}, 2)
    ck([x_[0] for x_ in n_] == [2130], 'Verlauf: dasselbe mit einer Quelle, die ihre Erzeugung als Minus meldet (%s)' % n_)
    n_, l_ = verlauf(lambda mi: dict(pv(mi), **({'akku.soc': 'unavailable'} if mi == 960 or mi >= 1200 else {})), 1)
    ck([x_[0] for x_ in n_] == [1350], 'Verlauf: kurze Luecke am Abend, der Akku stirbt um acht -> am selben Abend (%s)' % n_)
    n_, l_ = verlauf(lambda mi: dict(pv(mi), **({} if hell(mi) or mi % 1440 == 1320 else dict.fromkeys(('netz.w', 'akku.lade_w', 'akku.entlade_w'), 'unavailable'))), 2.5)
    ck(n_ == [] and l_ == [], 'Verlauf: Netzzaehler und Akku-Leistung schlafen mit und antworten nachts einmal -> still (%s)' % n_)
    n_, l_ = verlauf(lambda mi: dict(pv(mi), **({} if mi < 480 or hell(mi) or mi % 1440 == 1140 else dict.fromkeys(('netz.w', 'akku.lade_w', 'akku.entlade_w'), 'unavailable'))), 2.5)
    ck(n_ == [] and l_ == [], 'Verlauf: Netzzaehler und Akku-Leistung schlafen mit und antworten nachts einmal -> still, auch in der ersten Nacht (vor SCHLAF_SPAET_V1) (%s)' % n_)


def selbsttest_akku_blind(ck, j):   # AKKU_BLIND_MELDEN_V1: drei Tage, alle 15 min ein Takt; Sonne 08:00 bis 16:00
    kat, t0 = Katalog(KatAttrappe()), j - j % 86400
    ab = lambda n: t0 + 86400 * n + 57600

    def lauf_(blind, wer='rechner', soc='unavailable', pv=False, satz='Der Ladestand des Hausakkus fehlt, der Plan rechnet solange ohne ihn', ohne_plan=lambda mi: False, tage=3, spaet=0, satz2=None):
        """blind, pv, ohne_plan: f(Minute) -> wahr, wenn der Ladestand fehlt, die PV schweigt, der Plan fehlerhaft ist -> [(Minute, Text)] je Wechsel"""
        vor, aus, letzt = {}, [], None
        for n in range(int(tage * 96)):
            mi, t = 15 * n, t0 + 900 * n
            tag = (t - t0) // 86400
            auf_ = next(x - 28800 for x in (ab(tag), ab(tag + 1)) if x - 28800 > t)
            ab_ = next(x for x in (ab(tag), ab(tag + 1)) if x > t)
            b = blind(mi)
            m = _et({'akku.soc': {'s': (soc(mi) if callable(soc) else soc) if b else '50', 'lc': 5, 'lu': 5, 'a': _W}}, wer=wer)
            v_ = dict(m.get('aus.verteiler') or {})
            b2 = blind(mi - spaet)   # der Plan sieht es erst mit seinem naechsten Lauf
            v_['a'] = dict(v_.get('a') or {}, status='FEHLER: x' if ohne_plan(mi) else 'OK', **({'akku_blind': (satz2(mi) if satz2 else satz)} if b2 and not ohne_plan(mi) else {}))
            v_['lu'] = 60 * spaet if spaet else 30
            m['aus.verteiler'] = v_
            if pv and pv(mi):
                m['pv.w'] = {'s': 'unavailable', 'lc': 5, 'lu': 5}
            m['_vorher'] = vor
            L = fall_lage(m, TAB_TEST, kat, t)
            L.Z['sun' + '.sun'] = {'entity_id': 'sun' + '.sun', 'state': 'x', 'attributes': {'next_rising': iso(auf_), 'next_setting': iso(ab_)}, 'last_changed': iso(t), 'last_updated': iso(t)}
            T = r_akku_blind(L)
            K = [merk_schluessel(y) for y in T]
            vor = {k: json.loads(json.dumps(x)) for k, x in ((AKKU_BLIND_MERKER, akku_blind_stand(L)), (EINGANG_MERKER, eingang_stand(L) if wer == 'integration' else None), ('befunde', T)) if x is not None}
            if K != letzt and (K or letzt):
                aus.append((mi, T[0] if T else ''))
            letzt = K
        return aus
    nachts = lambda mi: mi >= 480 and not 480 <= mi % 1440 < 960
    immer = lambda mi: mi >= 600
    kurz = lambda h: lambda mi: nachts(mi) and mi % 1440 != 60 * h   # 18 Uhr: vor AKKU_BLIND_NACHT_S, sonst gilt der Schlaf schon als bekannt (SCHLAF_SPAET_V1)
    Lv = fall_lage(_et({}), TAB_TEST, kat, j)
    ck(_ohne_verweis(Lv, 'a fehlt (Div. 139)') == 'a fehlt' and _ohne_verweis(fall_lage({}, TAB_TEST, kat, j), 'a fehlt (Div. 139)') == 'a fehlt (Div. 139)', 'P1-C15: keine internen Nummern am fremden Haus')
    ck(len({merk_schluessel(x + ' Hausakku meldet keinen Ladestand seit 10.11. 09:00 -- der Plan') for x in ('Der', 'Ein')}) == 1, 'AKKU_BLIND_MELDEN_V1: ein Schluessel fuer Der und Ein')
    for name, soll, a in (
            ('gesund', [], dict(blind=lambda mi: False)),
            ('mit Rechner, mittags tot: nach 45 min, bleibt', [(645, 1)], dict(blind=immer)),
            ('mit Rechner, nachts um zwei tot: auch dann', [(165, 1)], dict(blind=lambda mi: mi >= 120)),
            ('mit Rechner, abends tot, die PV liefert: der Wechselrichter schlaeft nicht', [(1005, 1)], dict(blind=lambda mi: mi >= 960)),
            ('dreissig Minuten weg (Neustart)', [], dict(blind=lambda mi: 600 <= mi < 630)),
            ('kommt wieder: Entwarnung', [(645, 1), (900, 0)], dict(blind=lambda mi: 600 <= mi < 900)),
            ('schlaeft jede Nacht mit der PV', [], dict(blind=nachts, pv=nachts)),
            ('schlaeft jede Nacht und antwortet zwischendurch', [], dict(blind=kurz(20), pv=nachts)),
            ('schlaeft jede Nacht und antwortet schon um 18 Uhr', [], dict(blind=kurz(18), pv=nachts)),
            ('schlaeft ein und wacht nicht mehr auf: drei Stunden nach Sonnenaufgang', [(1440 + 675, 1)], dict(blind=lambda mi: mi >= 960, pv=nachts)),
            ('der Plan faellt dazwischen aus: das sagt Kein Plan, die Meldung bleibt', [(645, 1)], dict(blind=immer, ohne_plan=lambda mi: 900 <= mi < 960)),
            ('mit Rechner, schlaeft jede Nacht, die PV zeigt 0 W: einmal gemeldet, dann bekannt', [(1005, 1), (1920, 0)], dict(blind=nachts, tage=4)),
            ('mit Rechner, schlaeft erst um 22 Uhr, wenn er leer ist: einmal gemeldet, dann bekannt', [(1365, 1), (1920, 0)], dict(blind=lambda mi: mi >= 480 and not 480 <= mi % 1440 < 1320, pv=nachts, tage=4)),
            ('fremdes Haus, kommt wieder, der Plan ist noch von vorher', [], dict(blind=lambda mi: 600 <= mi < 900, wer='integration', spaet=15)),
            ('ein Akku, dann beide, dann einer: eine Meldung', [(645, 1)], dict(blind=immer, soc='60', satz2=lambda mi: 'Der Ladestand ' + ('der Hausakkus' if 900 <= mi < 1200 else 'eines Hausakkus') + ' fehlt')),
            ('fremdes Haus: das sagt Keine Werte', [], dict(blind=immer, wer='integration')),
            ('fremdes Haus, erst 255 Prozent, dann weg: keine Entwarnung, bis Keine Werte kommt', [(645, 1), (780 + 120, 0)], dict(blind=immer, wer='integration', soc=lambda mi: '255' if mi < 780 else 'unavailable', tage=0.9)),
            ('fremdes Haus, 255 Prozent', [(645, 1)], dict(blind=immer, wer='integration', soc='255')),
            ('fremdes Haus, der zweite Akku', [(645, 1)], dict(blind=immer, wer='integration', soc='60', satz='Der Ladestand eines Hausakkus fehlt, der Plan rechnet solange ohne ihn'))):
        w = lauf_(**a)
        ck([(m_, 1 if t_ else 0) for m_, t_ in w] == soll, 'AKKU_BLIND_MELDEN_V1 %s (%s)' % (name, w))
        if w and 'zweite' in name:
            ck(w[0][1].startswith('Ein Hausakku meldet keinen Ladestand seit ') and 'Home Assistant' not in w[0][1], 'AKKU_BLIND_MELDEN_V1 Text zweiter Akku (%s)' % w[0][1])
        if w and 'mittags' in name:
            ck(w[0][1].startswith('Der Hausakku meldet keinen Ladestand seit ') and '(in Home Assistant: ' in w[0][1] and len(w[0][1]) <= 220, 'AKKU_BLIND_MELDEN_V1 Text (%s)' % w[0][1])


def selbsttest_schlaf_mit_pv(ck, j):   # SCHLAF_MIT_PV_V1: vier Tage, alle 15 min ein Takt; Sonne 08:00 bis 16:00
    kat, t0 = Katalog(KatAttrappe()), j - j % 86400

    def lauf_(akku, pv, tage=4):
        vor, aus, letzt, seit = {}, [], None, {}
        for n in range(int(tage * 96)):
            mi, t = 15 * n, t0 + 900 * n
            m = _et({})
            for k, f in (('akku.soc', akku), ('pv.w', pv)):
                weg = f(mi)
                seit[k] = seit.get(k) or t - 5 if weg else None
                if weg:
                    m[k] = {'s': 'unavailable', 'lc': t - seit[k], 'lu': t - seit[k]}
            m['_vorher'] = vor
            L = fall_lage(m, TAB_TEST, kat, t)
            tag = lambda h: next(x for x in (t - t % 86400 + 3600 * h + 86400 * d for d in range(2)) if x > t)
            L.Z['sun' + '.sun'] = {'entity_id': 'sun' + '.sun', 'state': 'x', 'attributes': {'next_rising': iso(tag(8)), 'next_setting': iso(tag(16))}, 'last_changed': iso(t), 'last_updated': iso(t)}
            T = [x for x in r_eingang_tot(L) if 'Hausakku' in x]
            vor = {EINGANG_MERKER: json.loads(json.dumps(eingang_stand(L))), 'befunde': T}
            if bool(T) != letzt and (T or letzt):
                aus.append((mi, len(T)))
            letzt = bool(T)
        return aus
    nacht = lambda a, b: (lambda mi: mi >= 480 and not b <= mi % 1440 < a)
    nie = lambda mi: False
    for name, soll, a in (
            ('am Abend tot, die PV liefert: nach zwei Stunden', [(892 + 8 + 135 - 15, 1)], (lambda mi: mi >= 900, nie)),
            ('am Abend tot, die PV geht spaeter schlafen: trotzdem', [(1020, 1)], (lambda mi: mi >= 900, nacht(990, 480))),
            ('beide schlafen, die PV wacht zuerst auf', [], (nacht(975, 555), nacht(990, 480))),
            ('jede Nacht ohne die PV: einmal gemeldet, dann bekannt', [(1095, 1), (1440 + 480, 0)], (nacht(975, 480), nie)),
            ('schlaeft erst um 20 Uhr, wenn er leer ist: einmal gemeldet, dann bekannt', [(1320, 1), (1920, 0)], (nacht(1200, 480), nacht(975, 480))),
            ('schlief spaet ein und wacht in der dritten Nacht nicht auf: am Vormittag', [(1320, 1), (1920, 0), (4995, 1)], (lambda mi: mi >= 1200 and not 480 <= mi % 1440 < 1200 or mi >= 4080, nacht(975, 480))),
            ('spaeter Schlaf bekannt, faellt am Tag aus: nach zwei Stunden', [(1320, 1), (1920, 0), (3720, 1)], (lambda mi: mi >= 1200 and not 480 <= mi % 1440 < 1200 or mi >= 3600, nacht(975, 480))),
            ('schlief mit der PV ein und wacht nicht auf: am Vormittag', [(1440 + 675, 1)], (lambda mi: mi >= 975, nacht(990, 480)))):
        w = lauf_(*a)
        ck(w == soll, 'SCHLAF_MIT_PV_V1 %s (%s)' % (name, w))


def selbsttest_steht(ck, j):   # STEHT_V1: viele Tage am Stueck, alle 15 min ein Takt mit dem Merker des Vortakts
    kat = Katalog(KatAttrappe())
    t0 = j - j % 86400

    def lauf_(werte, tage, meldet=None, neustart=(), fluss=0, weg=(), nacht=False, stirbt=1e9, lebt=1e9, app=None):
        """werte: {Rolle: f(Minute) -> Zahl}; meldet: {Rolle: (alle n min dieselbe Zahl noch einmal, ab Minute m nie mehr)}, sonst nur Aenderungen; fluss: Watt Entladung -> [(Minute, Text)] je Wechsel"""
        vor, lc, lr, aus, letzt = {}, {}, {}, [], None
        for n in range(int(tage * 96)):
            mi, t = 15 * n, t0 + 900 * n
            if any(a <= mi < b for a, b in weg):
                continue
            x = {k: '%g' % f(mi) for k, f in werte.items()}
            for k, v in x.items():
                if lc.get(k, (None,))[0] != v or mi in neustart or mi == lebt:
                    lc[k] = (v, t - 7)
                    lr[k] = t - 7
                takt, tot = (meldet or {}).get(k, (None, None))
                if takt and mi < tot and not (nacht and mi % 1440 < 800):
                    lr[k] = max(lr[k], t - 60 * (mi % takt) - 5)
            start = max([m for m in neustart if m <= mi] or [-1e4])
            m = _et(dict({k: {'s': '20', 'lc': 600, 'lu': 600, 'a': _W} for _n, _w2, R, _f in STEHT_TEILE for k in R}, **{k: {'s': v, 'lc': t - lc[k][1], 'lu': t - lc[k][1], 'a': _W} for k, v in x.items()}))
            m['akku.entlade_w'], m['akku.lade_w'] = {'s': str(max(fluss, 0)), 'a': _W}, {'s': str(max(-fluss, 0)), 'a': _W}
            for k in x if stirbt <= mi < lebt else ():
                m[k] = {'s': 'unavailable', 'lc': 60 * (mi - stirbt), 'lu': 60 * (mi - stirbt), 'a': _W}
            m['_vorher'] = vor
            L = fall_lage(m, TAB_TEST, kat, t)
            alt_ = 'input_number' + '.alt'
            L.Z[alt_] = {'entity_id': alt_, 'state': '1', 'attributes': {}, 'last_changed': iso(t0 + 60 * start), 'last_updated': iso(t0 + 60 * start)}
            for e_, d_ in L.Z.items():   # nichts ist aelter als der Start von Home Assistant
                if start > 0 and ts(d_['last_updated'], 0) < t0 + 60 * start:
                    L.Z[e_] = dict(d_, last_updated=iso(t0 + 60 * start))
            if app is not None:   # APP_QUELLEN_V1: der Boersenpreis der App, stuendlich neu gelegt; der Start von Home Assistant aendert seine Zeit nicht
                b_ = 'sensor' + '.es_boersenpreis'
                L.Z[b_] = {'entity_id': b_, 'state': '10', 'attributes': {}, 'last_changed': iso(t0), 'last_updated': iso(t - 60 * ((mi - app) % 60))}
            for k in x:
                L.Z[L.n(k)]['last_reported'] = dt.datetime.fromtimestamp(lr[k], dt.timezone.utc).isoformat()
            T = r_eingang_steht(L) + [y for y in r_eingang_tot(L) if 'Ladestand' in y]
            vor = {STEHT_MERKER: json.loads(json.dumps(steht_stand(L))), EINGANG_MERKER: json.loads(json.dumps(eingang_stand(L))), 'befunde': T}
            K = [merk_schluessel(y) for y in T]
            if K != letzt and (K or letzt):
                aus.append((mi, ' | '.join(y.split(' -- ')[0].split(', obwohl')[0].split('seit ')[-1] for y in T)))
            letzt = K
        return aus
    T_ = 1440
    konst = lambda c: (lambda mi: c)
    bis = lambda f, m: (lambda mi: f(min(mi, m)))
    kuehlt = lambda mi: round(60 - (mi % (2 * T_)) / 240.0, 1)
    wetter = lambda mi: round(4 + 3 * ((mi // 180) % 7) / 7.0, 1)
    for name, soll, a in (
            ('acht Tage ruhig, meldet nur Aenderungen: Akku leer (Ruhestrom 40 W), Speicher kalt, Raum auf 23.5', [],
             dict(werte={'akku.soc': konst(5), 'puffer.oben_c': konst(24), 'ww.oben_c': konst(21), 'haus.eg_c': konst(23.5)}, tage=8, fluss=40)),
            ('acht Tage gesund: Akku meldet laufend dieselbe Zahl, Speicher kuehlt, Wetter wechselt alle drei Stunden', [],
             dict(werte={'akku.soc': konst(5), 'puffer.oben_c': kuehlt, 'aussen.kessel_c': wetter}, tage=8, meldet={'akku.soc': (30, 1e9)})),
            ('meldet laufend, schweigt jede Nacht dreizehn Stunden', [], dict(werte={'haus.eg_c': konst(21)}, tage=5, meldet={'haus.eg_c': (30, 1e9)}, nacht=True)),
            ('stirbt an Tag vier: nach sechs Stunden; Neustart von Home Assistant ist keine Entwarnung, eine neue Zahl schon', [(4 * T_ + 720, 1), (4 * T_ + 1095, 0)],
             dict(werte={'haus.eg_c': lambda mi: 21 + (mi >= 4 * T_ + 1095)}, tage=4.8, meldet={'haus.eg_c': (60, 4 * T_ + 15)}, neustart=(4 * T_ + 900,))),
            ('die App war acht Stunden aus: das ist nicht sein Takt', [(4 * T_ + 720, 1)], dict(werte={'haus.eg_c': konst(21)}, tage=4.6, meldet={'haus.eg_c': (60, 4 * T_ + 15)}, weg=((3 * T_, 3 * T_ + 480),))),
            ('zwei Fuehler derselben Anlage: eine Meldung', [(4 * T_ + 720, 1)], dict(werte={'haus.eg_c': konst(21), 'puffer.oben_c': konst(24)}, tage=4.6, meldet={'haus.eg_c': (60, 4 * T_ + 15), 'puffer.oben_c': (30, 4 * T_ + 75)})),
            ('warmer Speicher steht: nach zwei Tagen', [(2 * T_ + 600, 1)], dict(werte={'puffer.oben_c': bis(kuehlt, 600)}, tage=2.6)),
            ('Akku an seiner Reserve von 20 %, der zweite liefert 800 W', [], dict(werte={'akku.soc': lambda mi: 60 - min(mi, 600) // 15}, tage=2, fluss=800)),
            ('nach dem gemeldeten Ausfall kommt dieselbe Zahl wieder: keine neue Meldung', [(4 * T_ + 720, 1), (4 * T_ + 960 + 135, 0)],
             dict(werte={'haus.eg_c': konst(21)}, tage=5, meldet={'haus.eg_c': (60, 4 * T_ + 15)}, stirbt=4 * T_ + 960, lebt=4 * T_ + 1200)),
            ('Akku voll, 700 W Ladeleistung ohne Wirkung', [], dict(werte={'akku.soc': konst(100)}, tage=1, fluss=-700)),
            ('nach einem Neustart meldet die Integration nur noch Aenderungen', [], dict(werte={'haus.eg_c': konst(21)}, tage=4.5, meldet={'haus.eg_c': (30, 3 * T_)}, neustart=(3 * T_,))),
            ('derselbe Neustart, die App holt den Boersenpreis selbst: ihre Zeit verdeckt ihn nicht', [],
             dict(werte={'haus.eg_c': konst(21)}, tage=4.5, meldet={'haus.eg_c': (30, 3 * T_)}, neustart=(3 * T_,), app=40)),
            ('steht, dann unavailable: der Text bleibt, bis der Ausfall gemeldet ist', [(4 * T_ + 720, 1), (4 * T_ + 960 + 135, 0)],
             dict(werte={'haus.eg_c': konst(21)}, tage=4.8, meldet={'haus.eg_c': (60, 4 * T_ + 15)}, stirbt=4 * T_ + 960)),
            ('Wetter steht: nach anderthalb Tagen', [(T_ + 720 + 540, 1)], dict(werte={'aussen.kessel_c': bis(wetter, 600)}, tage=2.1)),
            ('Ladestand steht vom ersten Tag an, der Akku entlaedt mit 500 W', [(255, 1)], dict(werte={'akku.soc': konst(50)}, tage=2, fluss=500)),
            ('Ladestand steht vom ersten Tag an, der Akku laedt mit 1 kW', [(135, 1)], dict(werte={'akku.soc': konst(50)}, tage=2, fluss=-1000)),
            ('Ladestand steht, der Akku entlaedt mit 500 W: nach zwei Kilowattstunden', [(T_ + 615 + 240, 1)], dict(werte={'akku.soc': lambda mi: 20 + mi // 24 if mi < T_ else 80 - min(mi - T_, 600) // 15}, tage=1.7, fluss=500))):
        w = lauf_(**a)
        ck([(m_, 1 if t_ else 0) for m_, t_ in w] == soll, 'STEHT_V1 %s (%s)' % (name, w))
    ck(merk_schluessel('Unveraendert seit 10.11. 09:34: A, B -- x') == merk_schluessel('Unveraendert seit 10.11. 09:34: B -- x'), 'STEHT_V1: ein Schluessel je Beginn')
    L = fall_lage(_et({}), TAB_TEST, kat, j)
    ck(_eingang_satz(L, 'x', ['sensor.' + 'es_norm_preis_tibber']) == 'x' and _eingang_wo(L, ['sensor.' + 'es_boersenpreis']) == '' and _eingang_satz(L, 'x', ['sensor.' + 'es_norm_a', 'sensor' + '.b']).startswith('x (in Home Assistant: sensor' + '.b'), 'P7-C1: ein von der App gerechneter Wert steht nie als Ort im Text')


def selbsttest_eingang(ck, tmp, j):   # EINGANG_TOT_V1 (WAECHTER_V16)
    kat = Katalog(KatAttrappe())

    def merker(st, wer='integration', **v):
        L = fall_lage(_et({'aus.verteiler': {'a': {'auto_ladung': st}}}, wer=wer, eingang=v), TAB_TEST, kat, j)
        e = stand_rechnen(L, rechne(L), rechne_hinweise(L)).get(EINGANG_MERKER, 'fehlt')
        return e if e == 'fehlt' else e['evcc']
    ck([merker('OK'), merker('RUECKFALL: SoC unbekannt'), merker('AUS: kein Auto', evcc=9), merker(EVCC_TOT, evcc=9), merker('nicht gelesen', evcc=9), merker(EVCC_TOT), merker('OK', wer='rechner')]
       == [j, j, None, 9.0, 9.0, None, 'fehlt'], 'evcc: der Merker haelt, wann es zuletzt antwortete, und nur ohne Rechner')
    L = fall_lage(_et(dict(_EV), eingang={'evcc': j - 9400, 'evcc_tot': j - 9260}, befunde=['evcc antwortet nicht seit x']), TAB_TEST, kat, j)
    L.evcc_da = False
    ck(r_eingang_tot(L) == [] and eingang_stand(L)['evcc'] is None, 'EVCC_WEG_V1 Adresse entfernt: keine Meldung mehr')
    for wort, soll in (('nein', None), ('ja', j)):
        d, _ = lauf(home=os.path.join(tmp, 'evcc_' + wort), jetzt=j, lies=lambda: baue_zustaende(fall_spec(_et(), TAB_TEST), j, TAB_TEST, kat), namen=TAB_TEST, katalog=kat, setze=lambda *a: None, frei=False,
                    geraete=lambda k_, hh: None, env={'ES_IN_APP': '1', 'ES_RECHNER': 'nein', 'ES_EVCC': wort})
        ck(d['stand'][EINGANG_MERKER]['evcc'] == soll, 'EVCC_WEG_V1 ES_EVCC=%s kommt aus der Umgebung' % wort)
    kw = KatAttrappe()
    kw.dinge = lambda art=None: [{'platz': 'hausakku', 'kennwerte': {'kap_kwh': 5}}]
    m = _et({'akku.soc': {'s': '50', 'lc': 21660}, 'akku.lade_w': {'s': '1100', 'a': _W}}, eingang={'fluss': '{E-3600}'})
    ck([len(r_eingang_tot(fall_lage(m, TAB_TEST, k, j))) for k in (kat, Katalog(kw))] == [0, 1], 'Ladestand steht: gemessen an der Groesse des Akkus am Standort')
    L = fall_lage(_et({'pv.w': {'s': '6', 'lc': 21660, 'a': _KW}}, hell=400), TAB_TEST, kat, j)
    L.Z[L.n('pv.w')]['last_reported'] = iso(j - 30)
    ck(r_eingang_tot(L) == [], 'PV sendet am Tag stundenlang dieselbe Zahl (Wechselrichter an seiner Grenze): still')
    ck(len({merk_schluessel(t) for t in ('Keine Werte seit 10.11. 09:34: A, B -- x', 'Keine Werte seit 10.11. 09:34: B -- y', 'Keine Werte seit 10.11. 09:54: C -- x')}) == 2, 'Schluessel: der Beginn, nicht die Geraete')

    def verlauf(f, tage, neustart=()):
        """[(Minute, neu reif)] ueber viele Takte mit dem Stand des Vortakts; f(minute) -> {Rolle: Zustand}"""
        home, neu, leer, lc = os.path.join(tmp, 'verlauf_%d' % len(os.listdir(tmp))), [], [], {}
        nur = {k: w for k, w in TAB_TEST.items() if k != 'namen'}
        nur['namen'] = {k: w for k, w in TAB_TEST['namen'].items() if k != 'systemcheck'}
        t0 = j - j % 86400
        reif_ = False
        for n in range(int(tage * 144)):   # alle 10 min
            mi, t = n * 10, t0 + 600 * n
            x = dict({k: '20' for _n, _f, R in EINGANG_TEILE for k in R}, **{'aussen.kessel_c': str(4 + mi // 180 % 5)})   # STEHT_V1: das Wetter steht nie
            x.update(f(mi))
            tag = 480 <= mi % 1440 < 960
            if mi in neustart:
                lc = {k: (v[0], t) for k, v in lc.items()}
            mods = {}
            for k, v in dict(x, sonne_='above_horizon' if tag else 'below_horizon').items():
                if v is not None and lc.get(k, (None,))[0] != v:
                    lc[k] = (v, t)
                mods[k] = None if v is None else {'s': v, 'lc': t - lc[k][1], 'lu': 20, 'a': dict(_W)}
            so = mods.pop('sonne_')
            Z = baue_zustaende(fall_spec(_et(dict(mods, _roh={})), TAB_TEST), t, TAB_TEST, kat)
            Z['sun' + '.sun'] = {'state': so['s'], 'last_changed': iso(t - so['lc']), 'last_updated': iso(t - so['lc']),
                                 'attributes': {'next_rising': iso(t0 + 86400 * ((mi - 480) // 1440 + 1) + 28800), 'next_setting': iso(t0 + 86400 * ((mi - 960) // 1440 + 1) + 57600)}}
            d, _ = lauf(home=home, jetzt=t, lies=lambda: Z, namen=nur, katalog=kat, setze=lambda *a: None, frei=False, geraete=lambda k_, hh: None, env={'ES_IN_APP': '1', 'ES_RECHNER': 'nein'})
            neu += [(mi, x_) for x_ in d['stand']['befund_neu'] if x_.startswith(('Keine Werte', 'Kein Plan'))]
            r_ = any(k_.startswith('Keine Werte') for k_ in d['stand']['befund_reif'])
            if reif_ and not r_:
                leer.append(mi)
            reif_ = r_
        return neu, leer

    def schnell(pfad, d):   # 1900 Takte: dieselben Daten ohne Einrueckung und ohne fsync, sonst dauert der Selbsttest viermal so lang
        os.makedirs(os.path.dirname(pfad), exist_ok=True)
        with open(pfad, 'w', encoding='ascii') as f:
            f.write(json.dumps(d))
    verlauf_netz(ck, kat, j)
    schreibe_echt = schreibe_atomar
    globals()['schreibe_atomar'] = schnell
    try:
        verlaeufe(ck, verlauf)
    finally:
        globals()['schreibe_atomar'] = schreibe_echt
    globals()['AUSFALL_FREMD'] = False
    try:
        L = fall_lage(_et({'akku.soc': _U}), TAB_TEST, kat, j)
        ck(r_eingang_tot(L) == [] and merker('OK') == 'fehlt', 'AUSFALL_FREMD False: wie V15')
    finally:
        globals()['AUSFALL_FREMD'] = True


def selbsttest_umschalt(ck, tmp, j):   # UMSCHALT_STAND_V1 (WAECHTER_V8)
    """die Pruefungen auf HA-Regeln folgen dem Umschaltstand: Regeln aus + Geraet scharf -> still; nicht scharf, fremde Regel, ohne Geraete -> wie V7"""
    kat = Katalog(KatAttrappe())
    mods = {'automation_wp_steuerung': {'s': 'off'}, 'automation_wp_heartbeat': {'s': 'off', 'a': {'last_triggered': '{T-7200}'}},
            'luefter_automat': {'s': 'off'}}
    L0 = fall_lage(mods, TAB_TEST, kat, j)
    wp_r = [L0.n('automation_wp_steuerung'), L0.n('automation_wp_heartbeat')]
    lu_r = [L0.n('luefter_automat')]

    def lauf_(ge):
        L = fall_lage(mods, TAB_TEST, kat, j)
        if ge is not None:
            L.extra['geraete'] = ge
        return (r_wp_automationen(L), r_heartbeat(L), [t_ for t_ in r_luefter_aktor(L) if t_.startswith('Luefter-Automat')])

    def G(i, sw, regeln, scharf):
        return {'id': i, 'name': i, 'stellweg': sw, 'kanal': {'status': 'OK', 'stand': iso(j - 60)}, 'kanal_grund': None, 'ha_regel': regeln, 'scharf': scharf}
    a, h, l_ = lauf_(None)
    ck(len(a) == 2 and len(h) == 1 and len(l_) == 1, 'Umschaltstand: ohne Geraete melden alle drei Regeln wie V7 (%s %s %s)' % (a, h, l_))
    a, h, l_ = lauf_([G('waermepumpe', 'sg_ready', wp_r, True), G('luefter', 'ding_luefter', lu_r, True)])
    ck(a == [] and h == [] and l_ == [], 'Umschaltstand: WP und Luefter scharf in der App -> HA-Regeln aus ist Absicht, still (%s %s %s)' % (a, h, l_))
    a, h, l_ = lauf_([G('waermepumpe', 'sg_ready', wp_r, False), G('luefter', 'ding_luefter', lu_r, False)])
    ck(len(a) == 2 and len(h) == 1 and len(l_) == 1, 'Umschaltstand: Geraete nicht scharf -> die alten Regeln melden')
    a, h, l_ = lauf_([G('waermepumpe', 'sg_ready', wp_r[:1], True), G('luefter', 'ding_luefter', [], True)])
    ck(len(a) == 1 and a[0].startswith(obj(wp_r[1])) and len(h) == 1 and len(l_) == 1, 'Umschaltstand: nur die Regeln des scharfen Geraets schweigen (%s)' % a)
    S_ = globals()
    S_['UMSCHALT_STAND'] = False
    try:
        a, h, l_ = lauf_([G('waermepumpe', 'sg_ready', wp_r, True), G('luefter', 'ding_luefter', lu_r, True)])
    finally:
        S_['UMSCHALT_STAND'] = True
    ck(len(a) == 2 and len(h) == 1 and len(l_) == 1, 'Umschaltstand: Schalter aus -> wie V7')
    # scharf.json lesen
    m = os.path.join(tmp, 'us_home', 'motor')
    os.makedirs(m, exist_ok=True)
    p_ = os.path.join(m, SCHARF_DATEI)
    ck(scharf_eintrag(os.path.dirname(m), 'sg_ready') is False, 'scharf.json fehlt -> nicht umgeschaltet')
    for inh, erw, was in ((json.dumps({'fassung': 'SCHARF_V1', 'stellwege': {'sg_ready': {'scharf': True}}}), True, 'Eintrag true'),
                          (json.dumps({'fassung': 'SCHARF_V1', 'stellwege': {'sg_ready': {'scharf': False}}}), False, 'Eintrag false'),
                          (json.dumps({'fassung': 'SCHARF_V1', 'stellwege': {'sg_ready': {'scharf': 'true'}}}), False, 'Eintrag Text'),
                          (json.dumps({'fassung': 'SCHARF_V0', 'stellwege': {'sg_ready': {'scharf': True}}}), False, 'fremde Fassung'),
                          (json.dumps({'fassung': 'SCHARF_V1', 'stellwege': {'ding_luefter': {'scharf': True}}}), False, 'anderer Stellweg'),
                          ('{kaputt', False, 'kaputt')):
        with open(p_, 'w') as f:
            f.write(inh)
        ck(scharf_eintrag(os.path.dirname(m), 'sg_ready') is erw, 'scharf.json %s -> %s' % (was, erw))
    os.remove(p_)
    ziel_ = os.path.join(tmp, 'us_ziel.json')
    with open(ziel_, 'w') as f:
        f.write(json.dumps({'fassung': 'SCHARF_V1', 'stellwege': {'sg_ready': {'scharf': True}}}))
    os.symlink(ziel_, p_)
    ck(scharf_eintrag(os.path.dirname(m), 'sg_ready') is False, 'scharf.json als Verweis (auf einen Eintrag true) -> nicht umgeschaltet')


def selbsttest_geraete(ck, tmp, j, Zh, ce_ok):   # GERAET_ZEUGE_V1 (WAECHTER_V6)
    """die Regel geraet_zeuge: Kanal fehlt/alt/FEHLER, Zeuge erst nach 15 min (Kanal-seit oder eigener Merker), eine Meldung je Geraet und Ursache;
    ohne Geraete nicht in der Liste und Stand ohne Merker (wie V5); ein Lauf mit Geraeten traegt Regel und Merker."""
    alt_regeln = [r_[0] for r_ in REGELN]
    I = lambda dt_: iso(j + dt_)

    def G(**kw):
        k = {'status': 'OK', 'stand': I(-60), 'stufe': 0}
        k.update(kw)
        return {'id': 'bad', 'name': 'Bad-HK', 'stellweg': 'ding_bad', 'kanal': k, 'kanal_grund': None, 'ha_regel': ['automation' + '.bad']}

    def r(gs, vorher=None):
        return r_geraet_zeuge(Lage({}, j, TAB_TEST, None, vorher=vorher or {}, extra={'geraete': gs}))
    ck(r([G()]) == [], 'geraet_zeuge: Kanal frisch, kein Zeuge -> still')
    ck(r([dict(G(), kanal=None, kanal_grund='fehlt')]) == ['Geraetekanal bad fehlt (Bad-HK) -- der Treiber der App laeuft nicht: fehlt'], 'geraet_zeuge: Kanal fehlt')

    def neu(u, grund='fehlt', vorher=None, wer='integration', stand=None, plan=False):   # KANAL_NEU_V1
        L = Lage({}, j, TAB_TEST, Katalog(KatAttrappe()), vorher=vorher or {}, extra={'geraete': [G(stand=stand) if stand else dict(G(), kanal=None, kanal_grund=grund)], 'uebernommen': j - 60 * u})
        L.melder = wer
        if plan:
            L.Z[L.n('aus.verteiler')] = {'entity_id': L.n('aus.verteiler'), 'state': '1', 'attributes': {}, 'last_changed': I(-5), 'last_updated': I(-5)}
        return len(r_geraet_zeuge(L))
    da_ = lambda ab, **k: dict({'erster_plan': {'da': True, 'ab': j - 60 * ab}}, **k)
    ck([neu(1), neu(29), neu(31), neu(19, vorher=da_(500)), neu(21, vorher=da_(21)), neu(19, wer='rechner'), neu(21, wer='rechner')] == [0, 0, 1, 0, 1, 0, 1], 'KANAL_NEU_V1: still bis zum ersten Lauf der Kette, danach nicht')
    ck([neu(21, plan=True, vorher={'erster_plan': {'da': d_, 'ab': j - 1260}}) for d_ in (False, True)] == [0, 1], 'KANAL_NEU_V1: im Takt des ersten Plans still, im naechsten nicht')
    ck([neu(1, grund='kein JSON'), neu(1, stand=I(-400)), neu(1, vorher={'befunde': ['Geraetekanal bad fehlt (Bad-HK) -- x']})] == [1, 1, 1], 'KANAL_NEU_V1: unlesbar, alt oder schon gemeldet bleibt')
    ck(r([G(stand=I(-299))]) == [] and r([G(stand=I(-301))])[0].startswith('Geraetekanal bad alt: 5 min'), 'geraet_zeuge: Kanal 299 s still, 301 s alt')
    ck(r([G(stand=None)])[0].startswith('Geraetekanal bad alt: ohne Zeitstempel'), 'geraet_zeuge: Kanal ohne stand -> alt')
    ck(r([G(status='FEHLER: Lesetor tot')]) == ['Geraetekanal bad meldet FEHLER (Bad-HK): Lesetor tot'], 'geraet_zeuge: Kanal FEHLER')
    ck(r([G(status='ABGELEHNT: Zusatz frist (Zeile) kann der Treiber ha_profil nicht (Absicht) -- nichts geschrieben')]) == ['Geraetekanal bad meldet FEHLER (Bad-HK): der Plan wird abgelehnt, Zusatz frist (Zeile) kann der Treiber ha_profil nicht (Absicht) -- nichts geschrieben']
       and r([G(status='ABGELEHNT: Netzladen nur mit dem Waechter')]) == [], 'geraet_zeuge: der Treiber versteht den Plan nicht (P1-B40)')
    ck(r([G(zeuge={'gleich': False, 'seit': I(-14 * 60)})]) == [], 'geraet_zeuge: Zeuge weicht 14 min ab -> still')
    ck(r([G(zeuge={'gleich': False, 'seit': I(-900)})]) == [], 'geraet_zeuge: Zeuge weicht genau 15 min ab -> still')
    z16 = r([G(zeuge={'gleich': False, 'seit': I(-16 * 60)})])
    ck(len(z16) == 1 and z16[0].startswith('Geraetezeuge bad: App und alte Regel uneinig seit 16 min (Bad-HK)'), 'geraet_zeuge: Zeuge 16 min -> ein Befund (%s)' % z16)
    zb = r([G(zeuge={'alt': {'oben': 'on'}, 'neu': {'oben': 'off'}, 'gleich': False, 'abweichend_seit': I(-17 * 60)})])
    ck(len(zb) == 1 and 'seit 17 min' in zb[0] and 'alte Regel {"oben": "on"}, App {"oben": "off"}' in zb[0], 'geraet_zeuge: Kanal-Form des Treibers (abweichend_seit, alt/neu) (%s)' % zb)
    ck(r([G(zeuge={'alt': 1, 'neu': 2, 'gleich': False, 'abweichend_seit': I(-14 * 60)})]) == [], 'geraet_zeuge: abweichend_seit 14 min -> still')
    ck(r([G(zeuge={'gleich': True, 'seit': I(-3600)})]) == [], 'geraet_zeuge: Zeuge gleich -> still')
    ck(r([G(zeuge={'gleich': False})]) == [], 'geraet_zeuge: Zeuge ohne seit, ohne Merker (erster Takt) -> still')
    ck(len(r([G(zeuge={'gleich': False})], {GERAET_MERKER: {'bad': I(-16 * 60)}})) == 1 and r([G(zeuge={'gleich': False})], {GERAET_MERKER: {'bad': I(-10 * 60)}}) == [],
       'geraet_zeuge: Zeuge ohne seit -- eigener Merker 16 min -> Befund, 10 min -> still')
    zw = r([G(status='FEHLER: x', zeuge={'gleich': False, 'seit': I(-3600)}), dict(G(), id='lu', name='Luefter', kanal=None, kanal_grund='fehlt')])
    ck(len(zw) == 3 and len({merk_schluessel(t_) for t_ in zw}) == 3, 'geraet_zeuge: je Geraet und Ursache eine Meldung, Reife-Schluessel verschieden (%s)' % zw)
    ck(worte(zw[0]).startswith('Ger' + _AE + 'tekanal') and worte(zw[1]).startswith('Ger' + _AE + 'tezeuge'), 'geraet_zeuge: Wortliste am Ausgang (Geraete -> Ger' + _AE + 'te)')
    try:
        r_geraet_zeuge(Lage({}, j, TAB_TEST, None))
        ck(False, 'geraet_zeuge ohne Geraete: nicht pruefbar')
    except NichtDa:
        ck(True, 'geraet_zeuge ohne Geraete: nicht pruefbar')
    # FUEHLER_FEHLT_V1: der Treiber liest keine Temperatur > 180 min
    FM = GERAET_FUEHLER_MERKER; tot_ = {'temperatur': {'oben': 'oben unlesbar', 'unten': {'t': 20.0}}}; gut_ = {'temperatur': {'oben': {'t': 20.0}}}
    fz = r([G(teile=tot_)], {FM: {'bad': I(-181 * 60)}})
    ck(len(fz) == 1 and fz[0].startswith('Temperatur fehlt: Bad-HK (bad) seit 181 min'), 'fuehler fehlt: 181 min -> ein Befund (%s)' % fz)
    ck(r([G(teile=tot_)], {FM: {'bad': I(-179 * 60)}}) == [] and r([G(teile=tot_)]) == [] and r([G(teile=gut_)], {FM: {'bad': I(-72000)}}) == [], 'fuehler fehlt: 179 min, erster Takt, wieder da -> still')
    Lf = Lage({}, j, TAB_TEST, None, vorher={FM: {'bad': I(-600), 'weg': I(-60)}}, extra={'geraete': [G(teile=tot_), dict(G(teile=tot_), id='neu'), dict(G(teile=gut_), id='weg')]})
    ck(geraet_fuehler_merker(Lf) == {'bad': I(-600), 'neu': I(0)}, 'fuehler fehlt Merker: bleibt, neu = jetzt, wieder da -> weg')
    # NIEMAND_STELLT_V1: alte Regel aus, App nicht scharf > 30 min (eigener Merker)
    NM = GERAET_NIEMAND_MERKER
    ns = r([G(betrieb='schatten', status='RUECKZUG: Test abgelaufen')], {NM: {'bad': I(-31 * 60)}})
    ck(len(ns) == 1 and ns[0].startswith('Niemand stellt bad (Bad-HK): alte HA-Regel aus, App nicht scharf seit 31 min') and 'geraet_umschalten.py bad ha' in ns[0],
       'niemand: 31 min nicht scharf, Regel aus -> ein Befund (%s)' % ns)
    ck(r([G(betrieb='schatten')], {NM: {'bad': I(-29 * 60)}}) == [] and r([G(betrieb='schatten')], {NM: {'bad': I(-30 * 60)}}) == [], 'niemand: 29 und genau 30 min -> still')
    nn = [dict(G(betrieb='schatten', status='SCHATTEN: Test fehlt'), ha_regel=h_, scharf=s_) for h_, s_ in (([], False), (None, False), ([], True), (['automation' + '.bad'], False))]
    nt = [r([x], {NM: {'bad': I(-58 * 60)}}) for x in nn]
    ck(nt[:2] == [[], []] and [geraet_niemand_merker(Lage({}, j, TAB_TEST, None, extra={'geraete': [x]})) for x in nn[:2]] == [{}, {}], 'NIEMAND_NUR_GEWOLLT_V1: angelegt, nie eingeschaltet, nie eine alte Regel -> still')
    ck(nt[2] == ['Niemand stellt bad (Bad-HK): eingeschaltet, aber die App stellt es nicht, seit 58 min -- SCHATTEN: Test fehlt'] and 'alte HA-Regel aus' in nt[3][0], 'NIEMAND_NUR_GEWOLLT_V1: eingeschaltet oder mit alter Regel -> gemeldet (%s)' % nt)
    ck(r([G(betrieb='schatten')]) == [], 'niemand: ohne Merker (erster Takt) -> still')
    ck(r([G(betrieb='scharf')], {NM: {'bad': I(-3600)}}) == [], 'niemand: Treiber scharf -> still')
    ck(r([G(betrieb='schatten', status='FREMD: HA-Regel steht auf on -- wuerde {}')], {NM: {'bad': I(-3600)}}) == [], 'niemand: alte Regel an (FREMD) -> still')
    nf = r([G(betrieb='schatten', status='FEHLER: x')], {NM: {'bad': I(-3600)}})
    ck(len(nf) == 1 and nf[0].startswith('Geraetekanal bad meldet FEHLER'), 'niemand: Kanal FEHLER -> nur die Kanal-Ursache (%s)' % nf)
    na = r([G(betrieb='schatten', stand=I(-400))], {NM: {'bad': I(-3600)}})
    ck(len(na) == 1 and na[0].startswith('Geraetekanal bad alt'), 'niemand: Kanal alt -> nur die Kanal-Ursache (%s)' % na)
    Ln = Lage({}, j, TAB_TEST, None, vorher={NM: {'bad': I(-600), 'weg': I(-60)}},
              extra={'geraete': [G(betrieb='schatten'), dict(G(betrieb='schatten'), id='neu'), dict(G(betrieb='scharf'), id='weg')]})
    ck(geraet_niemand_merker(Ln) == {'bad': I(-600), 'neu': I(0)}, 'niemand Merker: bleibt, neu = jetzt, scharf -> weg')
    ck(geraet_niemand_merker(Lage({}, j, TAB_TEST, None, vorher={NM: {'bad': I(-600)}}, extra={'geraete': [G(betrieb='schatten', stand=I(-400))]})) == {},
       'niemand Merker: Kanal alt -> weg (das meldet die Kanal-Ursache)')
    L = Lage({}, j, TAB_TEST, None, vorher={GERAET_MERKER: {'bad': I(-600), 'weg': I(-60)}},
             extra={'geraete': [G(zeuge={'gleich': False}), dict(G(zeuge={'gleich': False}), id='neu'), dict(G(zeuge={'gleich': True}), id='weg')]})
    ck(geraet_zeuge_merker(L) == {'bad': I(-600), 'neu': I(0)}, 'Merker: bleibt, neu = jetzt, gleich -> weg')
    geraete_regel(True)
    geraete_regel(True)
    ck([r_[0] for r_ in REGELN] == alt_regeln + ['geraet_zeuge', 'test_frist'], 'geraete_regel an: einmal hinten in der Liste (TEST_FRIST_V1: dazu die Frist)')
    geraete_regel(False)
    ck([r_[0] for r_ in REGELN] == alt_regeln, 'geraete_regel aus: Liste wie V5')
    # geraete_lesen am echten basis/geraete_tabelle.py (Entity-Namen zur Laufzeit gebaut: der Code traegt keinen)
    ga = os.path.join(tmp, 'anl_geraete')
    os.makedirs(ga)
    sw_ = 'swi' + 'tch'

    def gb(i, ent, **kw):
        b = {'fassung': 'GERAET_V1', 'name': i.upper(), 'ha_regel': [], 'schalten': {'art': 'schalter', 'kontakte': [{'id': 'k', 'entity': ent}], 'profil': None}}
        b.update(kw)
        return {'id': i, 'geraet': b}
    json.dump({'standort': 'T', 'dinge': [gb('a', sw_ + '.w_a'), gb('b', 'li' + 'ght.w_b'), gb('c', sw_ + '.w_c', stellweg='sg_ready')],
               'stellwege': {'ding_a': 'ha_profil', 'ding_b': 'ha_profil', 'sg_ready': 'eigen'}}, open(os.path.join(ga, 'anlage.json'), 'w'))
    json.dump({}, open(os.path.join(ga, 'katalog.json'), 'w'))

    class GA:
        def ordner(self):
            return ga

        def stellweg(self, n):
            return {'steller': json.load(open(os.path.join(ga, 'anlage.json')))['stellwege'][n]}
    sh_ = os.path.join(tmp, 'sh_geraete')
    os.makedirs(os.path.join(sh_, 'treiber', 'ding_a'))
    json.dump({'status': 'OK', 'stand': I(-30)}, open(os.path.join(sh_, 'treiber', 'ding_a', 'kanal.json'), 'w'))
    alt_sh = os.environ.get('MOTOR_STELLER_HOME')
    os.environ['MOTOR_STELLER_HOME'] = sh_
    try:
        gl = geraete_lesen(Katalog(GA()), os.path.join(tmp, 'home_x'))
    finally:
        if alt_sh is None:
            os.environ.pop('MOTOR_STELLER_HOME', None)
        else:
            os.environ['MOTOR_STELLER_HOME'] = alt_sh
    ck(isinstance(gl, list) and [g_['id'] for g_ in gl] == ['a', 'b'] and [g_['eigen'] for g_ in gl] == [False, False] and gl[0]['kanal'] == {'status': 'OK', 'stand': I(-30)} and gl[1]['kanal'] is None
       and 'Standort sperrt' in gl[1]['kanal_grund'], 'geraete_lesen: Steller ha_profil (auch gesperrt, dann ohne Kanal), Kanal im Steller-Heim, WP (eigen) nicht (%s)' % gl)
    ck(geraete_lesen(Katalog(KatAttrappe()), tmp) is None and geraete_lesen(None, tmp) is None, 'geraete_lesen ohne lesbaren Standort: None (Regel nicht in der Liste)')
    ck('zeugen' not in gl[0], 'FORMEL_ZEUGE_V1: basis.anlage ohne geraet() -> keine Zeugen')

    class GAz(GA):   # FORMEL_ZEUGE_V1: die Zeugen aus geraet.ziel.e (nur zeuge_*)
        def geraet(self, i):
            bs_ = 'binary' + '_sensor.'
            return {'ziel': {'art': 'speicher', 'e': {'zeuge_start': bs_ + 'z_s', 'zeuge_freigabe': bs_ + 'z_f', 'aktiv': 'input' + '_boolean.z_a', 'zeuge_stopp': 7}}}
    os.environ['MOTOR_STELLER_HOME'] = sh_
    try:
        glz = geraete_lesen(Katalog(GAz()), os.path.join(tmp, 'home_x'))
    finally:
        if alt_sh is None:
            os.environ.pop('MOTOR_STELLER_HOME', None)
        else:
            os.environ['MOTOR_STELLER_HOME'] = alt_sh
    ck(glz[0].get('zeugen') == {'zeuge_start': 'binary' + '_sensor.z_s', 'zeuge_freigabe': 'binary' + '_sensor.z_f'}, 'FORMEL_ZEUGE_V1: geraete_lesen nimmt die Zeugen aus ziel.e (nur Texte unter zeuge_*) %s' % glz[0].get('zeugen'))
    hg = os.path.join(tmp, 'home_geraete')
    Zg = dict(Zh)
    kw = dict(lies=lambda: Zg, namen=TAB_TEST, katalog=Katalog(KatAttrappe()), ce=ce_ok, setze=lambda *a: None, frei=True)
    d1, _ = lauf(hg, j, geraete=lambda k_, h_: [G(zeuge={'gleich': False})], **kw)
    d2, _ = lauf(hg, j + 300, geraete=lambda k_, h_: [G(stand=I(240), zeuge={'gleich': False})], **kw)
    d3, _ = lauf(hg, j + 1200, geraete=lambda k_, h_: [G(stand=I(1140), zeuge={'gleich': False})], **kw)
    ck('geraet_zeuge' in d1['regeln'] and d1['stand'][GERAET_MERKER] == {'bad': I(0)} and not d1['regeln']['geraet_zeuge']['texte']
       and not d2['regeln']['geraet_zeuge']['texte'] and d2['stand'][GERAET_MERKER] == {'bad': I(0)}, 'Lauf mit Geraeten: Regel in der Datei, Merker im Stand, 5 min still')
    ck(len(d3['regeln']['geraet_zeuge']['texte']) == 1 and 'seit 20 min' in d3['regeln']['geraet_zeuge']['texte'][0], 'Lauf: nach 20 min ein Befund (Merker aus dem Vortakt)')
    d4, _ = lauf(hg, j + 1500, geraete=lambda k_, h_: None, **kw)
    ck('geraet_zeuge' not in d4['regeln'] and GERAET_MERKER not in d4['stand'] and GERAET_NIEMAND_MERKER not in d4['stand'] and [r_[0] for r_ in REGELN] == alt_regeln,
       'Lauf ohne Geraete: Regel und beide Merker weg (wie V5)')
    ck(GERAET_NIEMAND_MERKER in d3['stand'] and d3['stand'][GERAET_NIEMAND_MERKER] == {'bad': I(0)}, 'Lauf mit Geraeten: Merker niemand im Stand (Vortakt bleibt)')
    # WAECHTER_V10 LADESCHALTER_KANAL_V1 im ganzen Lauf: Absicht aus <Heim>/verteiler/absicht.json, Kontakt aus HA, Merker im Stand ueber die Takte
    hl = os.path.join(tmp, 'home_lader')
    os.makedirs(os.path.join(hl, 'verteiler'), exist_ok=True)
    json.dump({'fassung': 'ABSICHT_V1', 'stand': I(-60), 'status': 'OK', 'plan_status': 'OK',
               'stellwege': {'ding_lader': {'status': 'OK', 'zeilen': [{'ab': I(-120), 'bis': I(1680), 'wort': 'aus'}]}}}, open(os.path.join(hl, 'verteiler', 'absicht.json'), 'w'))
    Zl = dict(Zh)
    Zl[_LS_K] = {'entity_id': _LS_K, 'state': 'on', 'attributes': {}, 'last_changed': I(-30), 'last_updated': I(-30)}
    GL = {'id': 'lader', 'name': 'Lader', 'stellweg': 'ding_lader', 'kanal': {'status': 'OK', 'stand': I(-30)}, 'kanal_grund': None, 'scharf': True,
          'ladeschalter': {'kontakt': _LS_K, 'ablauf_s': 600, 'speicher': 'zusatzakku'}}
    kl = dict(kw, lies=lambda: Zl)
    alt_sh = os.environ.pop('MOTOR_STELLER_HOME', None)
    try:
        dl = [lauf(hl, j + 300 * k_, geraete=lambda ka_, h_, n_=k_: [dict(GL, kanal={'status': 'OK', 'stand': I(300 * n_ - 30)})], **kl)[0] for k_ in range(4)]
    finally:
        if alt_sh is not None:
            os.environ['MOTOR_STELLER_HOME'] = alt_sh
    tx = [(d_.get('regeln') or {}).get('speicher_ladeschalter', {}).get('texte') for d_ in dl]
    ck([((d_.get('stand') or {}).get(LADESCHALTER_MERKER) or {}).get('lader') for d_ in dl[:2]] == [{'b': I(-30)}, {'b': I(-30)}] and tx[:2] == [[], []]
       and len(tx[3] or []) == 1 and 'an ohne Plan seit 15 min' in tx[3][0], 'Lauf mit Ladeschalter: Merker im Stand traegt seit ueber die Takte, Befund nach Ablauf %s' % tx)
    geraete_regel(False)


def selbsttest_nur_gewollt(ck, sh, SA, K, r, WEG, Q, satz_):   # NUR_GEWOLLT_V1
    """an einem neuen Haus in "Nur zeigen" stand "Hausakku folgt dem Plan nicht", obwohl die App noch nichts stellen darf"""
    wp, ak, ra = 'sg_ready', 'hausakku', 'evcc_rahmen'
    mo, te, ALT = os.path.join(sh, 'motor'), os.path.join(sh, 'einrichtung', 'stellweg_test'), [WEG, Q['opt'], Q['hand'], Q['pv'], Q['ruhe'], 'FEHLER: Geraet nicht lesbar: RuntimeError: kein Waerme-Ladepunkt in evcc -- nichts geschrieben']
    os.makedirs(mo, exist_ok=True); os.makedirs(te, exist_ok=True)
    A_ = SA({wp: 'evcc', ak: 'evcc'}); A_.nicht_scharf = lambda: {}

    def gelesen(scharf=None, test=False, zu=None):   # -> {Stellweg: soll ihn die App stellen}, ueber die echten Dateien
        for p_ in (os.path.join(mo, SCHARF_DATEI), os.path.join(te, 'w.json')):
            if os.path.exists(p_):
                os.remove(p_)
        if scharf is not None:
            with open(os.path.join(mo, SCHARF_DATEI), 'w') as f:
                f.write(scharf if isinstance(scharf, str) else json.dumps({'fassung': 'SCHARF_V1', 'stellwege': {n: {'scharf': w} for n, w in scharf.items()}}))
        if test:
            for n in (wp, ak):
                with open(os.path.join(te, n + '.json'), 'w') as f:
                    json.dump({'fassung': TEST_FASSUNG, 'ergebnis': 'bestanden', 'stellweg': n, 'steller': 'evcc'}, f)
        A_.nicht_scharf = lambda: zu or {}
        x = {g['stellweg']: g['scharf'] for g in evcc_kanaele_lesen(Katalog(A_), sh)}
        for n in (wp, ak):
            if os.path.exists(os.path.join(te, n + '.json')):
                os.remove(os.path.join(te, n + '.json'))
        return [x.get(wp), x.get(ak)]
    g = [gelesen(), gelesen(test=True), gelesen({ak: True, wp: False}, test=True), gelesen({ak: False}), gelesen({ak: True, wp: True}, zu={wp: 'x'}), gelesen('kaputt')]
    ck(g == [[False, False], [True, False], [False, True], [False, False], [False, True], [None, None]], 'NUR_GEWOLLT_V1: wer eingeschaltet ist, steht in den Dateien der App; unlesbar gilt nicht als aus (%s)' % g)
    aus = lambda sw, st, an=False, **k: dict(K(sw, st, **k), scharf=an)   # noqa: E731
    ck([r([aus(sw, st)]) for sw in (ak, wp, ra) for st in ALT] == [[]] * 18 and r([aus(ak, 'OK', alter=400)]) == r([aus(ak, 'OK', grund='fehlt')]) == [], 'NUR_GEWOLLT_V1: noch nicht eingeschaltet -> kein Befund')
    ck(r([aus(ak, Q['opt'], True)]) == satz_('Hausakku', EVCC_KANAL_WORTE[2][1]) and len(r([aus(ak, Q['opt'], None)])) == 1 and len(r([aus(ak, 'OK', True, alter=400)])) == 1, 'NUR_GEWOLLT_V1: eingeschaltet oder unbekannt -> gemeldet wie bisher')
    ck(r([aus(ak, Q['opt'], True), aus(wp, WEG)]) == satz_('Hausakku', EVCC_KANAL_WORTE[2][1]), 'NUR_GEWOLLT_V1: nur das eingeschaltete Geraet wird genannt')
    sicher = ['FEHLER: Schreiben: x', 'FEHLER: Zuruecklesen: x', 'FEHLER: Beenden: x', 'FEHLER: NICHT SCHARF: x -- Zuruecknehmen gescheitert: y', 'FEHLER: evcc traegt unseren Modus hold seit 90 s ohne Erneuern -- nicht geheilt (Schatten)']
    ck([len(r([aus(ak, st)])) for st in sicher] == [1] * 5, 'NUR_GEWOLLT_V1: scheitert das Zuruecknehmen, wird es auch dann gemeldet (%s)' % [r([aus(ak, st)]) for st in sicher])
    zeigt = [[len(r([aus(sw, Q['opt'], True)], ruht=ru)) for sw in (ak, wp)] for ru in ('alle', 'not_aus', None)]
    ck(zeigt == [[0, 0], [0, 0], [1, 1]] and len(r([aus(ak, sicher[0], True)], ruht='alle')) == 1, 'NUR_GEWOLLT_V1: "Nur zeigen" und der Not-Aus halten hier alles an (%s)' % zeigt)
    bad = lambda st, an, alt=(), ru=None, **k: r([], ruht=ru, ge=[dict({'id': 'bad', 'name': 'Bad', 'stellweg': 'ding_bad', 'kanal_grund': None, 'scharf': an, 'ha_regel': list(alt)}, kanal=dict(K('x', st)['kanal'], **k))])   # noqa: E731
    nl, ab = 'FEHLER: Geraet nicht lesbar: x', 'ABGELEHNT: x kann der Treiber nicht'
    ck([len(r([dict(aus(sw, st, **k), eigen=True)], ruht=ru)) for sw in (ak, wp) for ru in (None, 'alle') for st, k in ((WEG, {}), (Q['opt'], {}), ('OK', {'alter': 400}), ('OK', {'grund': 'fehlt'}))] == [1] * 16,
       'NUR_GEWOLLT_V1: steht noch ein Wert der App, bleibt jede Meldung')

    def merker(sw, z=None, roh=None, wo=None, home=False):   # ueber die echten Dateien
        with tempfile.TemporaryDirectory(dir=sh) as h_:
            q = os.path.join(h_, wo or os.path.join('treiber', sw, 'zustand.json'))
            os.makedirs(os.path.dirname(q))
            if z is not None or roh is not None:
                with open(q, 'w') as f:
                    f.write(roh if roh is not None else json.dumps(z))
            return eigen_steht(h_, sw, h_ if home else None)
    SF, TF, dx = 'motor/' + SCHARF_DATEI, 'einrichtung/stellweg_test/t.json', 'ding_x'
    m = [merker(wp), merker(wp, {'waerme': {'wir': 'off', 'gesendet': None}}), merker(ak, {'evcc_modus': None}), merker(ra, {'rahmen': {'wir': None}}), merker(dx, {'zuletzt': {}}, home=True),
         merker(wp, {'gesendet': None}, wo='treiber/sg_ready/test.json'), merker(dx, {'stellwege': {'ding_y': {'scharf': True}}}, wo=SF, home=True), merker(dx, {'stellweg': 'ding_y'}, wo=TF, home=True)]
    n = [merker(wp, {'waerme': {'wir': 'now'}}), merker(wp, {'waerme': {'wir': None, 'gesendet': 'now'}}), merker(ak, {'evcc_modus': 'hold'}), merker(ak, {'evcc_geplant': {'modus': 'hold'}}), merker(ra, {'rahmen': {'wir': {'prio': 50}}}),
         merker(ra, {'rahmen': {'preis': {'1': {}}}}), merker(wp, roh='{'), merker(dx, {'stellwege': {dx: {'scharf': False}}}, wo=SF, home=True), merker(dx, {'stellweg': dx, 'ergebnis': 'gescheitert'}, wo=TF, home=True),
         merker(wp, {'gesendet': 'now'}, wo='treiber/sg_ready/test.json'), merker(dx, roh='{', wo=SF, home=True), merker(dx, {}, wo='treiber/ding_x/SCHARF_OK', home=True)]
    ck(m == [False] * 8 and n == [True] * 12, 'NUR_GEWOLLT_V1: wo noch ein Wert der App stehen kann (%s %s)' % (m, n))
    KP_ = os.path.join(sh, 'treiber', wp, 'zustand.json')
    with open(KP_, 'w') as f:
        json.dump({'waerme': {'wir': 'now'}}, f)
    m = {g_['stellweg']: g_['eigen'] for g_ in evcc_kanaele_lesen(Katalog(A_), sh)}
    os.remove(KP_)
    ck(m == {wp: True, ak: False}, 'NUR_GEWOLLT_V1: der Merker geht mit (%s)' % m)
    ck(len(bad('FEHLER: FEHLER: Regel: x', False)) == 0 and [len(bad(st, *a)) for st in (nl, ab) for a in ((False,), (True,), (False, ['automation' + '.bad']), (True, (), 'alle'))] == [0, 1, 1, 0] * 2 and len(bad('FEHLER: RUECKZUG: x', False)) == 1,
       'NUR_GEWOLLT_V1: dasselbe fuer jedes andere Geraet; ein gescheiterter Rueckzug bleibt')


def selbsttest_evcc_kanal(ck, tmp, j, Zh, ce_ok):   # EVCC_KANAL_V1
    """folgt ein Stellweg ueber evcc dem Plan nicht, steht das nach zwei Takten im Systemcheck: eine Ursache, eine Meldung"""
    I, U = lambda d_: iso(j + d_), lambda d_: _eingang_uhr(j + d_)   # noqa: E731
    WEG = 'FEHLER: Geraet nicht lesbar: ConnectionError: x -- nichts geschrieben'
    LEER = 'FEHLER: Geraet nicht lesbar: RuntimeError: kein Waerme-Ladepunkt in evcc -- nichts geschrieben'

    def K(sw, status='OK', alter=30, grund=None):
        return {'stellweg': sw, 'kanal': None if grund else {'status': status, 'stand': I(-alter), 'betrieb': 'scharf'}, 'kanal_grund': grund}

    def r(ks, seit=300, ge=None, evcc_da=True, neu=False, melder='rechner', eingang=None, grund=None, ruht=None):
        v = {EVCC_KANAL_MERKER: {k['stellweg']: dict({'seit': j - seit}, **({'grund': grund} if grund else {})) for k in ks}} if seit else {}
        L = Lage({}, j, TAB_TEST, Katalog(KatAttrappe()), vorher=v, extra=dict({'evcc_kanaele': ks, 'uebernommen': j - (60 if neu else 9e5)}, **dict({'geraete': ge} if ge is not None else {}, **({'sperre_lage': {'ruht': ruht}} if ruht else {}))))
        L.melder, L.evcc_da = melder, evcc_da
        if eingang is not None:
            L._c['eingang'] = {'evcc_tot': eingang}
        return r_geraet_zeuge(L)
    wp, ak, ra = 'sg_ready', 'hausakku', 'evcc_rahmen'
    E = 'evcc antwortet nicht seit ' + U(-300) + ' -- '
    ck(r([K(wp), K(ak), K(ra)]) == [], 'EVCC_KANAL_V1: alles in Ordnung -> still')
    ck(r([K(wp, WEG)], 0) == r([K(wp, WEG)], 239) == [] and r([K(wp, WEG)]) == [E + 'Waermepumpe folgt dem Plan nicht, bitte evcc pruefen'], 'EVCC_KANAL_V1: ein kurzer Aussetzer meldet nichts, der zweite Takt schon')
    ck(r([K(wp, WEG), K(ak, 'FEHLER: Geraet nicht lesbar: evcc nicht erreichbar: RuntimeError: x'), K(ra, 'FEHLER: Geraet nicht lesbar: RuntimeError: evcc /api/state HTTP 502 -- x')])
       == [E + 'Waermepumpe, Hausakku und Autoladen folgen dem Plan nicht, bitte evcc pruefen'], 'EVCC_KANAL_V1: evcc ganz weg -> eine Meldung')
    ck(r([K(wp, WEG), K(ak)]) == [E + 'Waermepumpe folgt dem Plan nicht, bitte evcc pruefen'], 'EVCC_KANAL_V1: nur wer nicht folgt, wird genannt')
    ck(r([K(wp, LEER), K(ra)]) == ['Waermepumpe folgt dem Plan nicht seit ' + U(-300) + ' -- ueber evcc: kein Waerme-Ladepunkt in evcc'], 'EVCC_KANAL_V1: evcc da, aber ohne Waerme-Ladepunkt')
    ck(r([K(ak, 'STOPP: keine steuerbare Batterie in evcc (battery.devices: 0, steuerbar: 0) -- stellt nicht')])[0].endswith('-- ueber evcc: keine steuerbare Batterie in evcc') and r([K(ak, 'ABGELEHNT: x')]) == [],
       'EVCC_KANAL_V1: evcc da, aber ohne steuerbaren Akku')
    Q = {'folge': 'FEHLER: batteryMode normal folgt dem externen Modus hold seit 41 s nicht (Grenze ein Intervall + 10 s = 40 s; evcc konnte die Batterie nicht stellen) -- Heilung gelungen: x',
         'ruhe': 'STOPP: Ruhe nach Folge-Befund bis 10:11:12 (batteryMode normal folgt) -- stellt nicht', 'ok': 'OK: halten geschrieben', 'test': 'STOPP: TEST: Stellweg-Test laeuft bis 10:11 -- nichts gestellt -- stellt nicht',
         'opt': 'STOPP: zweiter Schreiber: evcc-Optimierer an (optimizer=True, optimizerAutomatic=battery) -- stellt nicht mehr',
         'pv': 'STOPP: zweiter Schreiber: evcc regelt den Waerme-Ladepunkt 2 selbst (Modus pv) -- in evcc auf Aus stellen -- stellt nicht mehr',
         'hand': 'STOPP: zweiter Schreiber: 2 Aenderungen von aussen in 6 h -- ein zweiter Schreiber stellt dieselben Werte; erst abschalten -- stellt nicht mehr'}
    satz_ = lambda n, t: [n + ' folgt dem Plan nicht seit ' + U(-300) + ' -- ueber evcc: ' + t]   # noqa: E731
    ck(r([K(ak, Q['test'])]) == [] and r([K(ak, Q['opt'])]) == satz_('Hausakku', EVCC_KANAL_WORTE[2][1]) and r([K(wp, Q['hand'])]) == satz_('Waermepumpe', EVCC_KANAL_WORTE[1][1])
       and r([K(wp, Q['pv'])]) == satz_('Waermepumpe', 'evcc regelt den Waerme-Ladepunkt 2 selbst (Modus pv) -- in evcc auf Aus stellen'), 'EVCC_KANAL_STOPP_V1: ein zweiter Schreiber wird gemeldet, ein Schalt-Test nicht')
    fo, ru, ok_ = Q['folge'], Q['ruhe'], Q['ok']

    def folge_(S_):
        v, aus = {}, []
        for n, st in enumerate(S_):
            L = Lage({}, j + 300 * n, TAB_TEST, Katalog(KatAttrappe()), vorher=v, extra={'evcc_kanaele': [K(ak, st, alter=30 - 300 * n)], 'geraete': []})
            aus.append(len(r_geraet_zeuge(L)))
            m = json.loads(json.dumps(evcc_kanal_merker(L)))
            v = {EVCC_KANAL_MERKER: m} if m else {}
        return aus
    ck([folge_(x) for x in ([ok_, ru, ru, ru, ok_, ru, ru, ru, ok_, ok_, ok_, ok_], [fo, ok_, ok_], [ru, ru, ok_, Q['test']])] == [[0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0], [0, 0, 0], [0, 1, 1, 0]],
       'EVCC_KANAL_STOPP_V1: evcc stellt den Akku nicht um -> eine Meldung ueber die Ruhe und den neuen Versuch hinweg, weg nach zehn guten Minuten (%s)' % folge_([ok_, ru, ru, ru, ok_, ru, ru, ru, ok_, ok_, ok_, ok_]))
    v, t = {}, []   # EVCC_KANAL_NEU_V1: erst kein steuerbarer Akku, dann schreibt ein zweites Programm
    ks_ = 'STOPP: keine steuerbare Batterie in evcc (battery.devices: 0, steuerbar: 0) -- stellt nicht'
    for n, st in enumerate((ks_, ks_, Q['opt'], ks_, Q['opt'], Q['opt'], Q['opt'], Q['opt'], ok_)):
        L = Lage({}, j + 300 * n, TAB_TEST, Katalog(KatAttrappe()), vorher=v, extra={'evcc_kanaele': [K(ak, st, alter=30 - 300 * n)], 'geraete': []})
        t.append(''.join('A' if 'keine steuerbare' in x else 'B' if EVCC_KANAL_WORTE[2][1] in x else '?' for x in r_geraet_zeuge(L)) or '-')
        v = {EVCC_KANAL_MERKER: json.loads(json.dumps(evcc_kanal_merker(L)))}
    ck(''.join(t) == '-AAAAABB-' and v == {EVCC_KANAL_MERKER: {}}, 'EVCC_KANAL_NEU_V1: nach zehn Minuten am Stueck gilt die neue Ursache, ein Wechsel hin und her aendert nichts (%s)' % ''.join(t))
    be = 'BEENDET: Schatten -- nichts zurueckgenommen'
    ck([folge_(x) for x in ([ru, ru, be, ru, be, ok_, ok_, ok_], [WEG, WEG, be, WEG], [be, be, be], [LEER, LEER, be, 'OK: steht'], [ru, be, ru, ru])] == [[0, 1, 1, 1, 1, 1, 1, 0], [0, 1, 1, 1], [0, 0, 0], [0, 1, 1, 0], [0, 0, 0, 1]],
       'EVCC_KANAL_STOPP_V1: ein Neustart der App loescht die Meldung nicht, beginnt aber auch keine')
    v = {EVCC_KANAL_MERKER: {ak: {'seit': j - 900, 'grund': 'x'}}}
    ck([len(r_geraet_zeuge(Lage({}, j, TAB_TEST, Katalog(KatAttrappe()), vorher=v, extra={'evcc_kanaele': [K(ak, be, alter=a_)]}))) for a_ in (30, 400)] == [1, 1]
       and '-- die App erreicht' in r([K(ak, be, alter=400)])[0], 'EVCC_KANAL_STOPP_V1: bleibt es bei BEENDET, laeuft der Treiber nicht')
    ck(r([K(ak, fo)]) == satz_('Hausakku', EVCC_KANAL_WORTE[0][1]), 'EVCC_KANAL_STOPP_V1: der Folge-Befund in Klartext')
    alt_h, m_ = globals()['r_evcc_hut'], []
    globals()['r_evcc_hut'] = lambda L: ['evcc kann den Hausakku mitsteuern -- der evcc-Optimierer steuert den Hausakku automatisch']   # noqa: E731
    try:
        m_ = [r([K(ak, Q['opt'])]), len(r([K(ak, fo)])), len(r([K(wp, Q['opt'])]))]
        globals()['r_evcc_hut'] = lambda L: ['evcc kann den Hausakku mitsteuern -- evcc sperrt das Entladen des Hausakkus']   # noqa: E731
        m_.append(len(r([K(ak, Q['opt'])])))
    finally:
        globals()['r_evcc_hut'] = alt_h
    ck(m_ == [[], 1, 1, 1], 'EVCC_KANAL_STOPP_V1: den Optimierer am Akku meldet schon evcc_hut, sonst bleibt die Meldung (%s)' % m_)
    ck(r([K(wp, LEER)], grund='alt')[0].endswith(': alt') and r([K(wp, LEER), K(ak, 'FEHLER: Schreiben: y')])[1:] == ['Hausakku folgt dem Plan nicht seit ' + U(-300) + ' -- ueber evcc: Schreiben: y'],
       'EVCC_KANAL_V1: der gemeldete Grund bleibt; zwei Ursachen, zwei Meldungen')
    ck(r([K(wp, alter=299)]) == [] and r([K(wp, alter=400), K(ak, alter=400)]) == ['Waermepumpe und Hausakku folgen dem Plan nicht seit ' + U(-300) + ' -- die App erreicht die Steuerung ueber evcc nicht, bitte die App neu starten'],
       'EVCC_KANAL_V1: alter Kanal -> eine Meldung')
    ck(r([K(wp, alter=400)], evcc_da=False)[0].endswith('-- die Adresse von evcc fehlt in der App'), 'EVCC_KANAL_V1: Adresse entfernt')
    ha = {'id': 'bad', 'name': 'Bad', 'stellweg': 'ding_bad', 'kanal_grund': None}
    ck(len(r([K(wp, alter=400)], ge=[dict(ha, kanal={'status': 'OK', 'stand': I(-400)})])) == 1 and len(r([K(wp, alter=400)], ge=[dict(ha, kanal={'status': 'OK', 'stand': I(-30)})])) == 1,
       'EVCC_KANAL_V1: laeuft der Treiber gar nicht, meldet es nur das andere Geraet')
    ck(r([K(wp, grund='fehlt')], 0, neu=True) == [] and len(r([K(wp, grund='fehlt')], neu=True)) == 1 and len(r([K(wp, grund='fehlt')])) == 1, 'EVCC_KANAL_V1: Schonfrist nach der Uebernahme, was laeuft, laeuft weiter')
    LN = Lage({}, j, TAB_TEST, Katalog(KatAttrappe()), vorher={}, extra={'evcc_kanaele': [K(wp, grund='fehlt')], 'uebernommen': j - 60})
    ck(evcc_kanal_stand(LN) == {}, 'EVCC_KANAL_V1: in der Schonfrist beginnt keine Frist')
    ck(r([K(ra, WEG)], 7100) == [] and len(r([K(ra, WEG)], 7300)) == 1 and r([K(ra, WEG)], 7300, melder='integration', eingang=j - 7300) == [] and len(r([K(ra, WEG)], 7300, melder='integration', eingang=0)) == 1,
       'EVCC_KANAL_V1: haengt nur das Autoladen daran, bleibt es bei der Meldung nach zwei Stunden')
    ck(len(r([K(ra, 'FEHLER: Schreiben: x')])) == 1, 'EVCC_KANAL_V1: der Rahmen meldet seinen eigenen Fehler')
    # lesen: nur die Stellwege ueber evcc
    sh = os.path.join(tmp, 'sh_evcc')
    for sw in (wp, ak, ra):
        os.makedirs(os.path.join(sh, 'treiber', sw))
        json.dump({'status': WEG, 'stand': I(-30), 'betrieb': 'scharf' if sw == ra else 'schatten'}, open(os.path.join(sh, 'treiber', sw, 'kanal.json'), 'w'))

    class SA(KatAttrappe):
        def __init__(self, w):
            KatAttrappe.__init__(self)
            self.w = w

        def ordner(self):
            return tmp

        def stellweg(self, n):
            return {'steller': self.w[n]}
    alt = {n: os.environ.pop(n, None) for n in ('MOTOR_STELLER_HOME', 'ES_EVCC')}
    le = lambda **w: [g['stellweg'] for g in evcc_kanaele_lesen(Katalog(SA(w)), sh)]   # noqa: E731
    try:
        ck([le(sg_ready='evcc', hausakku='evcc', evcc_rahmen='eigen'), le(sg_ready='ha_profil', hausakku='eigen', evcc_rahmen='niemand'), le()] == [[wp, ak, ra], [], []], 'EVCC_KANAL_V1: gelesen wird, was ueber evcc laeuft')
        os.environ['ES_EVCC'] = 'nein'
        ck(le(sg_ready='evcc', evcc_rahmen='eigen') == [wp], 'EVCC_KANAL_V1: ohne Adresse kein Rahmen')
        os.environ.pop('ES_EVCC')
        json.dump({'status': WEG, 'stand': I(-30), 'betrieb': 'schatten'}, open(os.path.join(sh, 'treiber', ra, 'kanal.json'), 'w'))
        ck(le(evcc_rahmen='eigen') == [] and evcc_kanaele_lesen(None, sh) == [], 'EVCC_KANAL_V1: ein Rahmen, der nicht laeuft, meldet nichts')
        selbsttest_nur_gewollt(ck, sh, SA, K, r, WEG, Q, satz_)   # NUR_GEWOLLT_V1
        mo_, te_, KP = os.path.join(sh, 'motor'), os.path.join(sh, 'einrichtung', 'stellweg_test'), os.path.join(sh, 'treiber', ra, 'kanal.json')   # RAHMEN_WARTET_V1
        os.makedirs(mo_, exist_ok=True); os.makedirs(te_, exist_ok=True)
        SAn = SA(dict(evcc_rahmen='eigen')); SAn.nicht_scharf = lambda: {}
        SAz = SA(dict(evcc_rahmen='eigen')); SAz.nicht_scharf = lambda: {ra: 'x'}
        nun = time.time()

        def steht(test=7200, scharf=None, kanal=None, betrieb='schatten', sa=SAn, not_aus=False):
            for p_ in (KP, os.path.join(mo_, SCHARF_DATEI), os.path.join(mo_, 'not_aus.json'), os.path.join(te_, 'r.json')):
                if os.path.exists(p_):
                    os.remove(p_)
            if test is not None:
                json.dump({'fassung': TEST_FASSUNG, 'ergebnis': 'bestanden', 'stellweg': ra, 'steller': 'eigen'}, open(os.path.join(te_, 'r.json'), 'w'))
                os.utime(os.path.join(te_, 'r.json'), (nun - test,) * 2)
            if scharf is not None:
                json.dump({'fassung': 'SCHARF_V1', 'stellwege': {} if scharf[0] is None else {ra: {'scharf': scharf[0]}}}, open(os.path.join(mo_, SCHARF_DATEI), 'w'))
                os.utime(os.path.join(mo_, SCHARF_DATEI), (nun - scharf[1],) * 2)
            if kanal is not None:
                json.dump({'status': 'OK', 'stand': iso(nun - kanal), 'betrieb': betrieb}, open(KP, 'w'))
            if not_aus:
                open(os.path.join(mo_, 'not_aus.json'), 'w').close()
            return [g['stellweg'] for g in evcc_kanaele_lesen(Katalog(sa), sh)] == [ra]
        s_ = [steht(), steht(kanal=7200), steht(scharf=(None, 7200)), steht(scharf=(True, 7200))]
        ck(s_ == [True] * 4, 'RAHMEN_WARTET_V1: geprueft und eingeschaltet, aber seit einer Stunde laeuft kein Treiber -> gemeldet (%s)' % s_)
        s_ = [steht(test=600), steht(scharf=(None, 600)), steht(test=None), steht(scharf=(False, 7200)), steht(kanal=60), steht(not_aus=True), steht(sa=SAz)]
        ck(s_ == [False] * 7, 'RAHMEN_WARTET_V1: gerade erst geprueft oder eingeschaltet, ohne Test, von Hand aus, im Schatten, Not-Aus, vom Haus gesperrt -> still (%s)' % s_)
        ck(steht() and len(r([K(ra, grund='fehlt')])) == 1 and 'Autoladen folgt dem Plan nicht' in r([K(ra, grund='fehlt')])[0], 'RAHMEN_WARTET_V1: die Meldung nennt das Autoladen')
        steht(test=None)

        def frist(tage, scharf=True, sw=ak, st='evcc', ergebnis='bestanden', gesperrt=None, w=None):   # TEST_FRIST_EVCC_V1: -> Befundtexte des ganzen Wegs (lesen + Regel)
            steht(test=None)
            s__ = SA(w or {ak: 'evcc', wp: 'evcc', ra: 'eigen'}); s__.nicht_scharf = lambda: gesperrt or {}
            q_ = os.path.join(te_, 'r.json')
            if tage is not None:
                json.dump({'fassung': TEST_FASSUNG, 'ergebnis': ergebnis, 'stellweg': sw, 'steller': st}, open(q_, 'w')); os.utime(q_, (nun - tage * 86400,) * 2)
            if scharf is not None:
                json.dump({'fassung': 'SCHARF_V1', 'stellwege': {sw: {'scharf': scharf}}}, open(os.path.join(mo_, SCHARF_DATEI), 'w'))
            F_ = evcc_frist_lesen(Katalog(s__), sh, nun)
            return r_test_frist(Lage({}, nun, TAB_TEST, Katalog(KatAttrappe()), vorher={}, extra={'evcc_frist': F_})) if F_ else []
        ab_ = 'Schalt-Test von %s abgelaufen (kein bestandener in 30 Tagen) -- Test in der Integration neu starten'
        ck([frist(31), frist(31, sw=wp), frist(31, sw=wp, scharf=None), frist(31, sw=ra, st='eigen')] == [[ab_ % 'Hausakku'], [ab_ % 'Waermepumpe'], [ab_ % 'Waermepumpe'], [ab_ % 'Autoladen']],
           'TEST_FRIST_EVCC_V1: ueber evcc eingeschaltet, Test ueber 30 Tage alt -> gemeldet (%s)' % [frist(31), frist(31, sw=wp)])
        ck(len(frist(29)) == 1 and 'endet am' in frist(29)[0] and frist(27) == [] and frist(1) == [], 'TEST_FRIST_EVCC_V1: ab Tag 28 mit Datum, vorher still')
        still_ = [frist(None), frist(31, scharf=False), frist(31, scharf=None), frist(31, ergebnis='fehl'), frist(31, st='ha_profil'), frist(31, gesperrt={ak: 'x'}), frist(31, w={ak: 'ha_profil'})]
        os.environ['ES_EVCC'] = 'nein'; still_.append(frist(31)); os.environ.pop('ES_EVCC')
        ck(still_ == [[]] * 8, 'TEST_FRIST_EVCC_V1: nie getestet, von Hand aus, Hausakku nie eingeschaltet, nie bestanden, anderer Steller, vom Haus gesperrt, ohne evcc -> still (%s)' % still_)
        steht(test=None)
        kw = dict(lies=lambda: Zh, namen=TAB_TEST, katalog=Katalog(SA({wp: 'evcc'})), ce=ce_ok, setze=lambda *a: None, frei=True, geraete=lambda k_, h_: None)
        D = []
        for n_, st in enumerate((WEG, WEG, LEER, 'OK')):
            json.dump({'status': st, 'stand': I(300 * n_ - 30)}, open(os.path.join(sh, 'treiber', wp, 'kanal.json'), 'w'))
            D.append(lauf(sh, j + 300 * n_, **kw)[0])
        t = [d_['regeln']['geraet_zeuge']['texte'] for d_ in D]
        ck([len(x) for x in t] == [0, 1, 1, 0] and D[0]['stand'][EVCC_KANAL_MERKER] == {wp: {'seit': j, 'art': 'stumm'}} and D[2]['stand'][EVCC_KANAL_MERKER][wp]['grund'] and EVCC_KANAL_MERKER not in D[3]['stand'],
           'EVCC_KANAL_V1: ganzer Lauf ohne andere Geraete, Merker kommt und geht (%s)' % t)
        ck(D[1]['anzeige']['befunde'].count(worte(t[1][0])) == 1 and '%sber evcc: kein W%srme' % (_UE, _AE) in worte(t[2][0]), 'EVCC_KANAL_V1: Klartext in der Anzeige')
    finally:
        for n, v in alt.items():
            if v is not None:
                os.environ[n] = v
    geraete_regel(False)
    # dieselbe Ursache in den anderen Regeln
    L = fall_lage(_et(dict(_EV), eingang={'evcc': j - 9400, 'evcc_tot': j - 9260}), TAB_TEST, Katalog(KatAttrappe()), j)
    ck(len(r_eingang_tot(L)) == 1, 'EVCC_KANAL_V1: ohne Stellweg ueber evcc sagt es eingang_tot')
    L = fall_lage(_et(dict(_EV, **{'auto.verbunden': _U}), eingang={'evcc': j - 9400, 'evcc_tot': j - 9260}), TAB_TEST, Katalog(KatAttrappe()), j)
    L.vorher[EVCC_KANAL_MERKER] = {wp: {'seit': j - 9400}}
    L.extra['evcc_kanaele'] = [K(wp, WEG)]
    ck(r_eingang_tot(L) == [] and len(evcc_kanal_texte(L)) == 1, 'EVCC_KANAL_V1: evcc weg mit Waermepumpe und Wallbox -> eine Meldung')

    def lang_(netz_s, kanal=True, evcc=True, befunde=(), tot=9260):   # EVCC_EINMAL_V1: Wallbox und Netzzaehler kommen ueber evcc und fallen vor netz_s Sekunden mit aus
        m = dict(_EV if evcc else {}, **{k: dict(_U, lc=netz_s) for k in ('auto.verbunden', 'netz.w')})
        L = fall_lage(_et(m, eingang={'evcc': j - 9400, 'evcc_tot': j - tot} if evcc else {'evcc': j - 60}, befunde=list(befunde)), TAB_TEST, Katalog(KatAttrappe()), j)
        if kanal:
            L.vorher[EVCC_KANAL_MERKER] = {wp: {'seit': j - 9200, 'art': 'stumm'}}
            L.extra['evcc_kanaele'] = [K(wp, WEG)]
        return [t[:13] for t in r_eingang_tot(L)] + [t[:13] for t, _n in evcc_kanal_texte(L)]
    t = [lang_(9200), lang_(9700), lang_(7800), lang_(20000), lang_(7300), lang_(9200, kanal=False), lang_(9200, kanal=False, evcc=False),
         lang_(9200, befunde=['Keine Werte seit ' + U(-9200) + ': x'])]
    e_, w_ = 'evcc antworte', 'Keine Werte s'
    ck(t == [[e_], [e_], [e_], [w_, e_], [w_, e_], [w_], [w_], [w_, e_]], 'EVCC_EINMAL_V1: was mit evcc ausfiel, meldet niemand ein zweites Mal; was frueher oder spaeter ausfiel, schon (%s)' % t)
    for st, n in ((WEG, True), ('FEHLER: Schreiben: x', True), ('OK', False)):
        L = Lage({}, j, TAB_TEST, None, vorher={EVCC_KANAL_MERKER: {ak: {'seit': j - 300}}}, extra={'evcc_kanaele': [K(ak, st)]})
        ck(bool(_laden_andere_regel(L, {'weg': 'evcc', 'kanal': K(ak, st)['kanal']}, 'nein')) is n, 'EVCC_KANAL_V1: laden_fehlt schweigt nur, wenn die Ursache schon gemeldet ist (%s)' % st[:20])


def selbsttest_urlaub_alle(ck, j):   # URLAUB_ALLE_V1 (Paket 48)
    """Die Felder der Integration: der Helfer geht vor; Kaelte mit und ohne Absenken; ab/bis verkehrt, zu weit voraus, vorbei."""
    AB, BIS, HB, HA_ = 'datetime' + '.u_ab', 'datetime' + '.u_bis', 'input_datetime' + '.u_bis', 'input_datetime' + '.u_ab'
    RAUM, PLAN = 'sensor' + '.u_raum', 'sensor' + '.u_plan'
    N = {'regler.urlaub_ab': HA_, 'regler.urlaub_bis': HB, 'haus.eg_c': RAUM, 'aus.verteiler': PLAN}

    class A:
        class RolleFehlt(ValueError):
            pass

        def katalog(self):
            return {'eintraege': {'regler.urlaub_ab': {'eid_app': AB}, 'regler.urlaub_bis': {'eid_app': BIS}, 'haus.eg_c': {}, 'aus.verteiler': {}}}

        def ent(self, k):
            return N[k]

    def L(ab=-3600, bis=86400, raum='20', heizung='app', helfer=False, alt=60, **plan):
        z = lambda e, s_, a=None: {'entity_id': e, 'state': s_, 'attributes': a or {}, 'last_changed': iso(j - 60), 'last_updated': iso(j - 60)}
        Z = {AB: z(AB, 'x', {} if ab is None else {'timestamp': j + ab}), BIS: z(BIS, 'x', {} if bis is None else {'timestamp': j + bis}), RAUM: z(RAUM, raum),
             PLAN: z(PLAN, '1', {'status': 'OK', 'stand': iso(j - alt), 'urlaub': dict({'aktiv': True, 'heizung': heizung, 'notgrenze_c': 14.0}, **plan)})}
        if helfer:
            Z[HB] = z(HB, 'x', {'timestamp': 0})
            if helfer != 'halb':
                Z[HA_] = z(HA_, 'x', {'timestamp': 0})
        return Lage(Z, j, TAB_TEST, Katalog(A()))
    ck(L().n('regler.urlaub_bis') == BIS and L(helfer=True).n('regler.urlaub_bis') == HB and L(helfer='halb').n('regler.urlaub_bis') == BIS, 'Urlaub alle: ohne Helfer das Feld der Integration, der Helfer geht vor, aber nur das Paar')
    HZ, HI = 'input_datetime' + '.h_bis', 'sensor' + '.h_bis'

    class AH(A):   # VORHABEN_V1
        def katalog(self):
            return {'eintraege': {'regler.holz_aus_bis': {'eid_app': HI}, 'aus.verteiler': {}}}

        def ent(self, k):
            return HZ if k == 'regler.holz_aus_bis' else N[k]

    def LH(helfer):
        z = lambda e, t_: {'entity_id': e, 'state': 'x', 'attributes': {'timestamp': t_}, 'last_changed': iso(j - 60), 'last_updated': iso(j - 60)}
        Z = {HI: z(HI, j + 3600), PLAN: {'entity_id': PLAN, 'state': '1', 'attributes': {'status': 'OK', 'stand': iso(j - 60), 'wp_netz': {'aktiv': True, 'reicht': False, 'luecke_ab': '18:00'}}, 'last_changed': iso(j), 'last_updated': iso(j)}}
        if helfer: Z[HZ] = z(HZ, 0)
        return Lage(Z, j, TAB_TEST, Katalog(AH()))
    ck(len(r_holz_aus(LH(False))) == 1 and r_holz_aus(LH(True)) == [], 'Kein Holz bis: ohne Helfer das Feld der Integration, der Helfer geht vor')
    ck(r_urlaub(L(raum='12', alt=7200, notgrenze_c=10.0)) == [] and len(r_urlaub(L(raum='12', alt=7200))) == 1, 'Urlaub alle: ohne frischen Plan gilt die zuletzt bekannte Grenze')
    ck(r_urlaub(L(raum='13.8', aktiv=False)) == [] and len(r_urlaub(L(raum='13.8'))) == 1, 'Urlaub alle: die Grenze zaehlt erst, wenn der Plan den Urlaub kennt')
    ck(r_urlaub(L()) == [] and h_urlaub(L()) == [], 'Urlaub alle: alles in Ordnung -> still')
    t = r_urlaub(L(raum='13.8', heizung='not'))
    ck(len(t) == 1 and '13,8 \u00b0C' in t[0] and 'heizt wieder normal' in t[0], 'Urlaub alle: unter der Notgrenze, die App senkt nicht weiter ab %s' % t)
    t = r_urlaub(L(raum='13.8', heizung='kein'))
    ck(len(t) == 1 and 'pr\u00fcfen lassen' in t[0], 'Urlaub alle: kalt, obwohl niemand absenkt -> die Heizung pruefen %s' % t)
    ck(len(r_urlaub(L(raum='13.8', alt=3600))) == 1 and r_urlaub(L(raum='unknown')) == [] and r_urlaub(L(raum='14.0')) == [], 'Urlaub alle: auch ohne frischen Plan; ohne Raumwert still; an der Grenze still')
    ck(r_urlaub(L(raum='13.8', ab=60)) == [] and r_urlaub(L(raum='13.8', bis=-60)) == [] and r_urlaub(L(raum='13.8', ab=None)) == [], 'Urlaub alle: vor der Abreise, danach und ohne Beginn still')
    ck(len(r_urlaub(L(warm=False))) == 1 and r_urlaub(L(warm=False, alt=3600)) == [] and r_urlaub(L(warm=False, heizung='kein')) == [], 'Urlaub alle: zur Ankunft nicht warm, nur aus einem frischen Plan und nur, wo die App absenkt')
    ck('gilt nicht' in str(h_urlaub(L(ab=90000))) and 'gilt nicht' in str(h_urlaub(L(ab=None))) and 'noch nicht' in str(h_urlaub(L(bis=32 * 86400))) and h_urlaub(L(ab=None, bis=None)) == [],
       'Urlaub alle: Beginn nach dem Ende, ohne Beginn, zu weit voraus; ohne beide Daten still')


def selbsttest_folge(ck, j):   # GERAET_MELDUNG_V1, FORMEL_ZEUGE_V1 (WAECHTER_V7)
    """die zwei Ursachen von V7: eine neue Meldung des Kanals steht GERAET_MELDUNG_MIN als Befund, dann nicht mehr (eine je neuer Zeit); der stille
    Zeuge der WP (Formel des Kanals gegen die Vorlagen-Sensoren) erst nach 15 min; Merker im Stand."""
    I = lambda dt_: iso(j + dt_)
    BS = 'binary' + '_sensor.'   # die Namen zur Laufzeit gebaut (der Code traegt keinen Entity-Namen)
    ZG = {'zeuge_start': BS + 't_start', 'zeuge_stopp': BS + 't_stopp', 'zeuge_freigabe': BS + 't_freigabe'}

    def G(**kw):
        k = {'status': 'OK', 'stand': I(-60), 'stufe': 0}
        k.update(kw)
        return {'id': 'waermepumpe', 'name': 'WP', 'stellweg': 'sg_ready', 'kanal': k, 'kanal_grund': None, 'zeugen': dict(ZG)}

    def lage(gs, vorher=None, Z=None, jj=j):
        return Lage(Z or {}, jj, TAB_TEST, None, vorher=vorher or {}, extra={'geraete': gs})
    M = {'text': 'ISG hat SG-Ready 1 nach Stop nicht\nbestaetigt (Ist: 4).', 'um': I(-30)}
    L1 = lage([G(meldung=M)])
    t1 = r_geraet_zeuge(L1)
    ck(t1 == ['Geraetemeldung waermepumpe (WP): ISG hat SG-Ready 1 nach Stop nicht bestaetigt (Ist: 4).'], 'Meldung: neu -> ein Befund mit dem Text (Zeilen zusammengezogen) %s' % t1)
    m1 = geraet_meldung_merker(L1)
    ck(m1 == {'waermepumpe': {'um': json.dumps(M['um']), 'seit': I(0)}}, 'Meldung: Merker {um, seit=jetzt} %s' % m1)
    L2 = lage([G(meldung=M, stand=I(29 * 60 - 30))], vorher={GERAET_MELDUNG_MERKER: m1}, jj=j + 29 * 60)
    ck(len(r_geraet_zeuge(L2)) == 1 and geraet_meldung_merker(L2) == m1, 'Meldung: dieselbe nach 29 min -> Befund steht noch (zum Reifen), Merker bleibt')
    L3 = lage([G(meldung=M, stand=I(31 * 60 - 30))], vorher={GERAET_MELDUNG_MERKER: m1}, jj=j + 31 * 60)
    ck(r_geraet_zeuge(L3) == [] and geraet_meldung_merker(L3) == m1, 'Meldung: dieselbe nach 31 min -> kein Befund mehr (einmal), Merker bleibt')
    M2 = dict(M, um=I(31 * 60 - 20))
    L4 = lage([G(meldung=M2, stand=I(31 * 60 - 30))], vorher={GERAET_MELDUNG_MERKER: m1}, jj=j + 31 * 60)
    ck(len(r_geraet_zeuge(L4)) == 1 and geraet_meldung_merker(L4)['waermepumpe']['seit'] == iso(j + 31 * 60), 'Meldung: neue Zeit -> wieder ein Befund, Merker neu')
    ck(r_geraet_zeuge(lage([G(meldung=dict(M, um=I(-31 * 60)))])) == [], 'Meldung: schon aelter als 30 min (Neustart ohne Stand) -> nie ein Befund')
    ck(len(r_geraet_zeuge(lage([G(meldung={'text': 'x', 'zeit': j - 10})]))) == 1 and r_geraet_zeuge(lage([G(meldung={'text': 'x', 'zeit': j - 4000})])) == [],
       'Meldung: Zeit als Zahl aus zeit (frisch Befund, alt nie)')
    ck(len(r_geraet_zeuge(lage([G(meldung={'text': 'ohne Zeit'})]))) == 1, 'Meldung ohne Zeit: neu -> Befund (seit = eigener Merker)')
    for kp_ in (None, 'Text', {'text': '  '}, {'um': I(0)}, [1]):
        ck(r_geraet_zeuge(lage([G(meldung=kp_)])) == [] and geraet_meldung_merker(lage([G(meldung=kp_)])) == {}, 'Meldung kaputt/leer (%r) -> nichts' % (kp_,))
    ck(r_geraet_zeuge(lage([G(meldung=M, stand=I(-400))])) == ['Geraetekanal waermepumpe alt: 6 min (WP) -- der Treiber der App laeuft nicht'], 'Meldung bei altem Kanal: nur die Kanal-Ursache')
    ck(worte(t1[0]).startswith('Ger' + _AE + 'temeldung'), 'Meldung: Wortliste am Ausgang')
    # FORMEL_ZEUGE_V1
    def Z(st, sp, fg):
        return {BS + 't_start': {'state': st}, BS + 't_stopp': {'state': sp}, BS + 't_freigabe': {'state': fg}}
    F = {'start': [True, {'_vf': 1}], 'stop': {'wert': False, 'teile': {}}, 'freigabe': False}
    L5 = lage([G(formel=F)], Z=Z('on', 'off', 'off'))
    ck(r_geraet_zeuge(L5) == [] and geraet_formel_merker(L5) == {} and formel_paare(G(formel=F), L5) == [('start', True, True), ('stopp', False, False), ('freigabe', False, False)],
       'Formel = Vorlagen -> still, kein Merker (Formen Liste, {wert}, Bool)')
    L6 = lage([G(formel=F)], Z=Z('off', 'off', 'on'))
    fm6 = geraet_formel_merker(L6)
    ck(r_geraet_zeuge(L6) == [] and fm6 == {'waermepumpe': {'start': I(0), 'freigabe': I(0)}}, 'Formel weicht ab (start, freigabe): erster Takt still, Merker je Teil %s' % fm6)
    L7 = lage([G(formel=F, stand=I(15 * 60 - 30))], vorher={GERAET_FORMEL_MERKER: fm6}, Z=Z('off', 'off', 'on'), jj=j + 15 * 60)
    ck(r_geraet_zeuge(L7) == [] and geraet_formel_merker(L7) == fm6, 'Formel: genau 15 min -> still, Merker bleibt')
    L8 = lage([G(formel=F, stand=iso(j + 16 * 60 - 30))], vorher={GERAET_FORMEL_MERKER: fm6}, Z=Z('off', 'off', 'on'), jj=j + 16 * 60)
    t8 = r_geraet_zeuge(L8)
    ck(t8 == ['Geraeteformel waermepumpe start: App an, Vorlage aus seit 16 min (WP) -- die Formel der App weicht vom stillen Zeugen ab',
              'Geraeteformel waermepumpe freigabe: App aus, Vorlage an seit 16 min (WP) -- die Formel der App weicht vom stillen Zeugen ab'], 'Formel: 16 min -> je Teil ein Befund %s' % t8)
    ck(len({merk_schluessel(t_) for t_ in t8}) == 2, 'Formel: je Teil ein eigener Reife-Schluessel')
    L9 = lage([G(formel=F, stand=iso(j + 16 * 60 - 30))], vorher={GERAET_FORMEL_MERKER: fm6}, Z=Z('on', 'off', 'on'), jj=j + 16 * 60)
    ck(len(r_geraet_zeuge(L9)) == 1 and geraet_formel_merker(L9) == {'waermepumpe': {'freigabe': I(0)}}, 'Formel: start wieder gleich -> sein Merker weg, freigabe bleibt')
    for tag_, zz_, ff_ in (('Vorlage unavailable', Z('unavailable', 'unknown', 'off'), {'start': True, 'stop': True, 'freigabe': False}),
                           ('Vorlage fehlt', {}, F), ('Formel fehlt', Z('off', 'on', 'on'), None), ('Formel Text', Z('off', 'on', 'on'), {'start': 'on', 'stop': 1, 'freigabe': None})):
        g_ = G(formel=ff_) if ff_ is not None else G()
        Lx = lage([g_], vorher={GERAET_FORMEL_MERKER: {'waermepumpe': {'start': I(-3600), 'stopp': I(-3600), 'freigabe': I(-3600)}}}, Z=zz_)
        ck(r_geraet_zeuge(Lx) == [] and geraet_formel_merker(Lx) == {}, 'Formel: %s -> nicht verglichen, kein Befund, Merker weg' % tag_)
    gz_ = G(formel=F)
    del gz_['zeugen']
    ck(formel_paare(gz_, lage([gz_], Z=Z('off', 'on', 'on'))) == [], 'Formel: Geraet ohne Zeugen (kein zeuge_* in ziel.e) -> kein Vergleich')
    La = lage([G(formel={'start': True, 'stopp': True, 'freigabe': False}, stand=I(-400))], vorher={GERAET_FORMEL_MERKER: {'waermepumpe': {'start': I(-3600)}}}, Z=Z('off', 'off', 'off'))
    ck([t_ for t_ in r_geraet_zeuge(La) if t_.startswith('Geraeteformel')] == [] and geraet_formel_merker(La) == {}, 'Formel bei altem Kanal: nicht verglichen (nur die Kanal-Ursache)')
    ck(formel_paare(G(formel={'stopp': True}), lage([], Z=Z('off', 'off', 'off'))) == [('stopp', True, False)], 'Formel: Teil stopp auch als Schluessel stopp')
    global GERAET_FOLGE
    GERAET_FOLGE = False
    try:
        ck(r_geraet_zeuge(lage([G(meldung=M, formel=F, stand=I(16 * 60 - 30))], vorher={GERAET_FORMEL_MERKER: fm6}, Z=Z('off', 'off', 'on'), jj=j + 16 * 60)) == [], 'Rueckweg GERAET_FOLGE False -> wie V6')
    finally:
        GERAET_FOLGE = True


def selbsttest_test_frist(ck, tmp, j):   # TEST_FRIST_V1 (WAECHTER_V13)
    """die Frist des Schalt-Tests: nur scharfe Geraete, 28 Tage, abgelaufen; test_jung wie motor.py _test_best (Vertrag verglichen)"""
    mp = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'motor.py')
    if os.path.isfile(mp):
        with open(mp, encoding='utf-8') as f:
            mt_ = f.read()
        ck("TEST_FASSUNG, TEST_TAGE, TEST_VOR_S = %r, %d, %d" % (TEST_FASSUNG, TEST_TAGE, TEST_VOR_S) in mt_ and 'SCHUTZ_MAX_BYTES = 64 * 1024' in mt_
           and 'B = json.loads(f.read(SCHUTZ_MAX_BYTES * 4)' in mt_, 'Frist: Vertrag des Tests gleich motor.py (Fassung, 30 Tage, 300 s, Groesse)')
    T = lambda tage: j - tage * 86400
    G = lambda **kw: dict({'id': 'bad', 'name': 'Bad', 'stellweg': 'bad', 'scharf': True, 'test_mtime': T(5)}, **kw)
    fr = lambda *g: r_test_frist(Lage({}, j, TAB_TEST, None, extra={'geraete': list(g)}))
    ck(fr(G()) == [] and fr(G(test_mtime=T(27.9))) == [], 'Frist: Test jung genug -> nichts')
    t_ = fr(G(test_mtime=T(28.5)))
    ab_ = dt.datetime.fromtimestamp(T(28.5) + 30 * 86400).strftime('%d.%m. %H:%M')
    ck(t_ == ['Schalt-Test von Bad endet am ' + ab_ + ' -- die App hat ihn nicht erneuert; Test in der Integration neu starten'], 'Frist: ab Tag 28 Befund mit Ablauf %s' % t_)
    ck(fr(G(test_mtime=None)) == ['Schalt-Test von Bad abgelaufen (kein bestandener in 30 Tagen) -- Test in der Integration neu starten'], 'Frist: kein Test -> abgelaufen')
    ck(fr(G(scharf=False, test_mtime=None), G(scharf=False, test_mtime=T(29)), {'scharf': True, 'name': 'x'}) == [], 'Frist: nicht scharf (oder nicht gelesen) nie')
    try:
        fr_ = r_test_frist(Lage({}, j, TAB_TEST, None, extra={}))
    except NichtDa:
        fr_ = 'np'
    ck(fr_ == 'np', 'Frist: ohne Geraete nicht pruefbar')
    h_ = os.path.join(tmp, 'frist'); q_ = os.path.join(h_, 'einrichtung', 'stellweg_test'); os.makedirs(q_)
    def bericht(n, tage, **kw):
        p_ = os.path.join(q_, n + '.json')
        with open(p_, 'w', encoding='utf-8') as f:
            json.dump(dict({'fassung': 'STELLWEG_TEST_V1', 'ergebnis': 'bestanden', 'stellweg': 'bad', 'steller': 'ha_profil'}, **kw), f)
        os.utime(p_, (T(tage), T(tage)))
    bericht('0', 20); bericht('a', 10); bericht('b', 3, ergebnis='fehl'); bericht('c', 2, steller='rechner'); bericht('d', 1, stellweg='wp'); bericht('e', 31); bericht('f', 0.5, fassung='X')
    ck(test_jung(h_, 'bad', 'ha_profil', j) == T(10), 'test_jung: der juengste bestandene desselben Stellwegs und Stellers in 30 Tagen')
    ck(test_jung(h_, 'wp', 'ha_profil', j) == T(1) and test_jung(h_, 'bad', 'ha_profil', j + 21 * 86400) is None and test_jung(os.path.join(tmp, 'nix'), 'bad', 'ha_profil', j) is None,
       'test_jung: anderer Stellweg, nach 30 Tagen nichts, ohne Ordner nichts')
    geraete_regel(True)
    ck([r_[0] for r_ in REGELN][-1] == 'test_frist', 'Frist: mit den Geraeten in der Liste')
    globals()['TEST_FRIST'] = False
    try:
        geraete_regel(True)
        ck('test_frist' not in [r_[0] for r_ in REGELN], 'Frist: Schalter aus -> nicht in der Liste')
    finally:
        globals()['TEST_FRIST'] = True
        geraete_regel(False)


MUTANTEN = [   # GERAET_ZEUGE_V1 (WAECHTER_V6): je Regel kaputt -> --selbsttest rot (Lauf: --mutanten)
    ("if isinstance(x, dict) and getattr(self, 'melder', None) == 'integration':", "if isinstance(x, dict):", 'ZEUGE_APP_V1: zaehlt auch, wenn der Rechner meldet'),
    ("            return Zst('', {'state': '0', 'attributes': x}), 0", "            pass", 'ZEUGE_APP_V1: niemand liest den Zeugen der App'),
    ("    if ZEUGE_APP and wer_ == 'integration':", "    if ZEUGE_APP:", 'ZEUGE_APP_V1: zwei messen, mit Rechner'),
    ("    p = L.z(e)   # der Sensor selbst", "    p, _ = L.platte()   # der Sensor selbst", 'ZEUGE_APP_V1: Influx des Rechners ungesehen'),
    ("        if app and isinstance(L.extra.get('zeuge'), dict):", "        if False:", 'ZEUGE_APP_V1: rot, wenn der Rechner aus ist'),
    ("isinstance(x, dict) and x.get('sg') for x", "isinstance(x, dict) for x", 'ZEUGE_APP_V1: der Schalter im Bad verdeckt den der Waermepumpe'),
    ("        N += [ANZEIGE.get(x, x) for x in L.u70()['absturz'] if x not in G]", "        pass", 'ZEUGE_APP_V1: nennt die Akkus nach dem Absturz nicht'),
    ("if not kaputt.startswith(SPERRE_WP_KAPUTT) and isinstance(x, dict)", "if False and isinstance(x, dict)", 'ZEUGE_APP_V1: kaputte Datei, zwei Meldungen'),
    ("if not kaputt.startswith(SPERRE_WP_KAPUTT) and isinstance(x, dict)", "if (L.extra.get('sperre_lage') or {}).get('kaputt') and isinstance(x, dict)", 'ZEUGE_APP_V1: Datei der Waermepumpe kaputt, der Akku still'),
    ("        if not (ge_ or ek_) and ex_.pop('stellt_akku', False):", "        if False:", 'ZEUGE_APP_V1: Haus nur mit Akku, kaputte Datei still'),
    ("if g.get('scharf') is not True or TG.nachladbar(b) or", "if g.get('scharf') is not True or", 'ZEUGE_APP_V1: fragt auch den Luefter'),
    ("isinstance(x, dict) and x.get('ab') and isnum", "isinstance(x, dict) and isnum", 'ZEUGE_APP_V1: meldet, was gilt'),
    ("x >= S['platz_min_gb']", "x > S['platz_min_gb']", 'ZEUGE_APP_V1: Platz, Grenze'),
    ("if isinstance(x, dict) and x.get('blind')))", "if isinstance(x, dict)))", 'ZEUGE_APP_V1: Hinweis immer'),
    ("            except Exception:   # noqa: BLE001 -- ein kaputtes Geraet haelt die anderen nicht auf", "            except ValueError:   # noqa: BLE001 -- ein kaputtes Geraet haelt die anderen nicht auf", 'ZEUGE_APP_V1: ein kaputtes Geraet, kein Schalter geprueft'),
    ("'floor_wp', 'wunsch_eta',\n", "'floor_wp', 'wunsch_eta', 'lxc_zeuge',\n", 'ZEUGE_WEITER_V1: der Zeuge schweigt nach dem Umzug'),
    ("if not app and L.anlauf_min() > S['anlauf_min'] else []", "if L.anlauf_min() > S['anlauf_min'] else []", 'ZEUGE_WEITER_V1: rot an jedem fremden Haus'),
    (", ('die W\\u00e4rme', g.get('waerme'))", ",", 'WAERME_MELDEN_V1: die Waerme faellt still aus'),
    ("L.jetzt - x[2] >= 86400]", "L.jetzt - x[2] >= 80000]", 'WAERME_MELDEN_V1: der Ausfall gilt zu frueh als faul'),
    ("if s and L.jetzt - s >= 86400 else []", "if s and L.jetzt - s >= 80000 else []", 'GEM_FRIST_V1: knapp gilt zu frueh als faul'),
    ("if r else knapp(g)", "if r else []", 'GEM_FRIST_V1: knapp meldet niemand'),
    ("if js(d.get('technik')).startswith('Loeser fehlt')]", "]", 'RECHENPAKET_V1: jeder Rueckfall meldet das Paket'),
    ("    if 'Prozessor' in t:\n        return ['Das Rechenpaket", "    if False:\n        return ['Das Rechenpaket", 'RECHENPAKET_V1: am alten Prozessor hilft der falsche Rat'),
    ("' nach den einfachen Regeln weiter. Abhilfe", "' weiter. Abhilfe", 'RECHENPAKET_V1: der Satz sagt nicht, wie sie plant'),
    ("s = ' seit ' + tsc(s, '%d.%m. %H:%M') if s else ''", "s = ''", 'RECHENPAKET_V1: seit wann, sagt er nicht'),
    (" and d.get('status') == 'RUECKFALL'] if isinstance(g, dict) and not L.u55kein()", "] if isinstance(g, dict) and not L.u55kein()", 'RECHENPAKET_V1: der Status zaehlt nicht'),
    ("        ex_['last_wartet'] = lw_ ", "        pass ", 'ANSCHLUSS_LAST_V1: der Lauf reicht nicht weiter, wer wartet'),
    ("    if W:   # eine Heizung will laufen", "    if False:   # eine Heizung will laufen", 'ANSCHLUSS_LAST_V1: wer keinen Platz bekommt, bleibt unbemerkt'),
    ("ABSTURZ_OFT = 3 ", "ABSTURZ_OFT = 4 ", 'ABSTURZ_OFT_V1: meldet erst den vierten'),
    ("and 0 <= jetzt - t < 86400]", "]", 'ABSTURZ_OFT_V1: zaehlt die von gestern mit'),
    ("        if ab:\n            r['abstuerze'] = ab\n", "", 'ABSTURZ_OFT_V1: die Lage erfaehrt es nie'),
    ("if (L.extra.get('sperre_lage') or {}).get('ruht') == 'alle' else ' -- bitte auf", "if False else ' -- bitte auf", 'ABSTURZ_STELLEN_V1: nennt in Nur zeigen den falschen Weg'),
    ("        if md is not None and isinstance(ao, dict) and ao.get('md5') == md:", "        if False:", 'EINRICHTUNG_GILT_V1: meldet auch, wenn alles gilt'),
    ("    x = L.extra.get('einrichtung')", "    x = None", 'EINRICHTUNG_GILT_V1: sagt nichts'),
    ("l_.get('md5') == md and isinstance(l_.get('grund'), str)", "isinstance(l_.get('grund'), str)", 'EINRICHTUNG_GILT_V1: Grund einer aelteren Datei'),
    ("            ex_['einrichtung'] = eg_", "            pass", 'EINRICHTUNG_GILT_V1: der Lauf reicht sie nicht weiter'),
    ("r'(?<![\\w-])' + re.escape(i) + r'(?![\\w-])'", "re.escape(i)", 'EINRICHTUNG_GILT_V1: nennt das falsche Geraet'),
    ("    return [t for t in stand.get('befunde') or [] if merk_schluessel(t) not in reif]", "    return []", 'UNREIF_GELB_V1: jeder Aussetzer ist sofort rot'),
    ("    return [t for t in stand.get('befunde') or [] if merk_schluessel(t) not in reif]", "    return list(stand.get('befunde') or [])", 'UNREIF_GELB_V1: ein reifer Befund ist nur gelb'),
    ("    return FREMD_KLAR and getattr(L, 'melder', None) == 'integration'", "    return FREMD_KLAR", 'FREMD_KLAR: auch mit Rechner'),
    ("(k in OHNE_RECHNER_STILL or FREMD_KLAR and k in FREMD_KLAR_STILL)", "k in OHNE_RECHNER_STILL", 'FREMD_KLAR: Rueckfaelle der HA-Pakete gelb'),
    ("+ ' -- bleibt das so, bitte Netzzaehler und Wechselrichter pruefen'] if tot else []", "+ ' -- bleibt das so, bitte Netzzaehler und Wechselrichter pruefen']", 'KALT_WEITER_V1: am neuen Haus gelb, solange es lernt'),
    ("+ ' -- bleibt das so, bitte Netzzaehler und Wechselrichter pruefen'] if tot else []", "+ ' -- bleibt das so, bitte Netzzaehler und Wechselrichter pruefen'] if False else []", 'KALT_WEITER_V1: fehlender Verbrauch verschwiegen'),
    ("        if t.startswith('Verlauf fehlt'):", "        if False:", 'KALT_WEITER_V1: fehlender Verlauf verschwiegen'),
    ("('dem zuletzt gelernten Verbrauch' if weiter else", "('dem zuletzt gelernten Verbrauch' if not weiter else", 'KALT_WEITER_V1: Angabe und Gelerntes vertauscht'),
    ("startswith(('OK', 'AUS: keine '))", "startswith('OK')", 'FREMD_KLAR: ohne Geraete gelb'),
    ("startswith(('OK', 'AUS: keine '))", "startswith(('OK', 'AUS'))", 'FREMD_KLAR: jedes AUS still'),
    ("        if _erster_plan(L):   # das", "        if False:   # das", 'FREMD_KLAR: gleich nach dem Uebernehmen rot'),
    (" if p in da]\n    if not T:", "]\n    if not T:", 'FREMD_KLAR: nennt Teile, die es nicht gibt'),
    ("return _erster_plan(L) or _fremd(L) and eben or isinstance", "return isinstance", 'KANAL_NEU_V1: vor dem ersten Plan rot'),
    ("or _fremd(L) and eben or", "or", 'KANAL_NEU_V1: im Takt des ersten Plans rot'),
    ("0 <= L.jetzt - u <= GERAET_NEU_MIN * 60", "True", 'KANAL_NEU_V1: ein fehlender Kanal wird nie gemeldet'),
    ("if g.get('kanal_grund') == 'fehlt' and geraet_neu(L, i):", "if geraet_neu(L, i):", 'KANAL_NEU_V1: unlesbar verschwiegen'),
    ("if not KANAL_NEU or any(js(t).startswith('Geraetekanal ' + i + ' fehlt') for t in L.vorher_liste('befunde')):", "if False:", 'KANAL_NEU_V1: jede Aenderung ist eine Entwarnung'),
    ("<= EINGANG_DAEMMERUNG_S[1] or _eingang_nachts(L, v)):", "<= EINGANG_DAEMMERUNG_S[1]):", 'SCHLAF_SPAET_V1: spaeter Schlaf wird nie bekannt'),
    ("(abends or gew and nachts)", "(abends or nachts)", 'SCHLAF_SPAET_V1: Ausfall in der Nacht erst am Vormittag gemeldet'),
    ("(abends or gew and nachts)", "abends", 'SCHLAF_SPAET_V1: Akku meldet jede Nacht'),
    ("'abends': abends or nachts}", "'abends': abends}", 'SCHLAF_SPAET_V1: Akku, spaeter Schlaf wird nie bekannt'),
    ("or not SCHLAF_MIT_PV or _eingang_mit_pv(L, T, name)):", "or True):", 'SCHLAF_MIT_PV_V1: Ausfall am Abend erst am Vormittag gemeldet'),
    ("            gewohnt[x] = L.jetzt\n", "            pass\n", 'SCHLAF_MIT_PV_V1: schlaeft jede Nacht und meldet jede Nacht'),
    ("    return isinstance(v, dict) and bool(_eingang_zahl(v.get(name))) and (hell", "    return False and (hell", 'SCHLAF_MIT_PV_V1: die PV wacht zuerst auf'),
    ("L.jetzt - t >= GERAET_HAND_AUS_MIN * 60", "L.jetzt - t >= 0", 'HAND_AUS_V1: ein kurzes Aus meldet'),
    ("        if nicht_gewollt(L, g, True) and (not isinstance", "        if False and (not isinstance", 'NUR_GEWOLLT_V1: Hausakku folgt dem Plan nicht, obwohl die App nichts stellen darf'),
    ("    return NUR_GEWOLLT and not g.get('eigen') and (ruht or g.get", "    return NUR_GEWOLLT and not g.get('eigen') and (g.get", 'NUR_GEWOLLT_V1: Fehlalarm in Nur zeigen'),
    ("g.get('scharf') is False and not g.get('ha_regel'))", "g.get('scharf') is False)", 'NUR_GEWOLLT_V1: eine alte Regel in HA gibt es noch'),
    ("g.get('scharf') is False and not g.get('ha_regel'))", "not g.get('scharf') and not g.get('ha_regel'))", 'NUR_GEWOLLT_V1: unbekannt gilt als aus'),
    ("re.compile('(?!FEHLER)|FEHLER: (Geraet nicht lesbar|", "re.compile('|FEHLER: (Geraet nicht lesbar|", 'NUR_GEWOLLT_V1: ein gescheitertes Zuruecknehmen bleibt still'),
    ("NUR_GEWOLLT and not g.get('eigen') and (ruht", "NUR_GEWOLLT and (ruht", 'NUR_GEWOLLT_V1: unser Wert steht noch, und niemand meldet es'),
    ("            return 'now' in (w.get('wir'), w.get('gesendet'))", "            return False", 'NUR_GEWOLLT_V1: die Waermepumpe laeuft weiter, und niemand meldet es'),
    ("            return any(w.get(n) for n in ('wir', 'gesendet', 'preis', 'preis_weg'))", "            return False", 'NUR_GEWOLLT_V1: unser Rahmen steht noch'),
    ("        return bool(z.get('evcc_modus') or z.get('evcc_geplant'))", "        return False", 'NUR_GEWOLLT_V1: unser Akku-Modus steht noch'),
    ("                if sw in z['stellwege'] if q == p else z.get('stellweg') == sw:", "                if False:", 'NUR_GEWOLLT_V1: der Schalter steht noch auf unserem Wert'),
    ("                if json.load(f).get('gesendet'):", "                if False:", 'NUR_GEWOLLT_V1: ein Schalt-Test liess die Waermepumpe an'),
    ("            if any(os.path.lexists(os.path.join(d, n)) for n in ('SCHARF_OK', 'test.json')):", "            if False:", 'NUR_GEWOLLT_V1: der Treiber darf noch stellen'),
    (", 'eigen': eigen_steht(sh, sw)})", "})", 'NUR_GEWOLLT_V1: der Merker kommt nicht an (evcc)'),
    (", 'eigen': eigen_steht(sh, e['stellweg'], home or heim())})", "})", 'NUR_GEWOLLT_V1: der Merker kommt nicht an (Geraete)'),
    ("(L.extra.get('sperre_lage') or {}).get('ruht')) if evcc else geraet_ruht(L, g)", "False) if evcc else geraet_ruht(L, g)", 'NUR_GEWOLLT_V1: Fehlalarm im Not-Aus'),
    ("        if still and NUR_GEWOLLT_STILL.match(st):", "        if False:", 'NUR_GEWOLLT_V1: Fehlalarm am anderen Geraet'),
    ("else sw != 'hausakku' and test_jung(home, sw, 'eigen'", "else test_jung(home, sw, 'eigen'", 'NUR_GEWOLLT_V1: der Hausakku geht nur von Hand an'),
    (" and not (NUR_GEWOLLT and not_aus_art(home)),", ",", 'NUR_GEWOLLT_V1: zwei am Akku, obwohl die App nur zeigt'),
    ("/ 60 >= EVCC_KANAL_MIN\n    satz", "/ 60 >= 0\n    satz", 'EVCC_KANAL_V1: ein Aussetzer meldet sofort'),
    ("elif js(k.get('status')).startswith('BEENDET') and seit and", "elif False and seit and", 'EVCC_KANAL_STOPP_V1: ein Neustart der App loescht die Meldung'),
    ("else {'art': v[0]} if v[0] != 'fehler' else {})", "else {})", 'EVCC_KANAL_STOPP_V1: nach dem Neustart fehlt, dass evcc nicht antwortet'),
    ("re.match('STOPP: (?!TEST)',", "re.match('STOPP: ',", 'EVCC_KANAL_STOPP_V1: ein Schalt-Test meldet'),
    ("and not (EVCC_KANAL_STOPP and re.match(", "and not (False and re.match(", 'EVCC_KANAL_STOPP_V1: zweiter Schreiber und Ruhe bleiben still'),
    ("(L.jetzt - gut) / 60 < EVCC_KANAL_GUT_MIN", "False", 'EVCC_KANAL_STOPP_V1: jeder neue Versuch ist eine Entwarnung'),
    ("(L.jetzt - gut) / 60 < EVCC_KANAL_GUT_MIN", "True", 'EVCC_KANAL_STOPP_V1: nie eine Entwarnung'),
    ("not (hut and x != 'sg_ready'", "not (False and x != 'sg_ready'", 'EVCC_KANAL_STOPP_V1: zwei Meldungen fuer den Optimierer'),
    ("and js(g) != GERAETE_LERNT)", "and not js(g).startswith(GERAETE_LERNT))", 'GERAETE_LERNT: unglaubhaft Gelerntes bleibt still'),
    ("and js(g) != GERAETE_LERNT)", ")", 'GERAETE_LERNT: ein neues Haus bekommt tagelang einen Hinweis'),
    ("    ja = ja | {EINGANG_WALLBOX} if stumm else ja\n", "", 'EVCC_KANAL_V1: zweite Meldung fuer die Wallbox'),
    ("if EINGANG_WALLBOX in ja and not stumm:", "if EINGANG_WALLBOX in ja:", 'EVCC_KANAL_V1: zweite Meldung aus eingang_tot'),
    ("            if 'hausakku' in n:", "            if False:", 'EVCC_KANAL_V1: laden_fehlt meldet dasselbe noch einmal'),
    ("if N != ['evcc_rahmen']:", "if True:", 'EVCC_KANAL_V1: nur der Rahmen meldet nach zwei Takten'),
    ("(L.jetzt - S_[N[0]][1]) / 60 > S['ausfall_max_min']:", "True:", 'EVCC_KANAL_V1: der Rahmen meldet sofort'),
    ("not (_eingang_an(L) and eingang_stand(L)['evcc_tot'])", "True", 'EVCC_KANAL_V1: Rahmen doppelt zu eingang_tot'),
    ("elif EVCC_KANAL_STUMM.match(js(k.get('status'))):", "elif False:", 'EVCC_KANAL_V1: evcc weg gibt je Stellweg eine Meldung'),
    ("(?!(Runtime|Value", "((Runtime|Value", 'EVCC_KANAL_V1: fehlender Ladepunkt heisst: evcc antwortet nicht'),
    ("not -60 <= L.jetzt - ts(k.get('stand'), 0) <= GERAET_KANAL_MAX_S:\n            x", "False:\n            x", 'EVCC_KANAL_V1: alter Kanal bleibt still'),
    ("and seit is None and geraet_neu(", "and geraet_neu(", 'EVCC_KANAL_V1: die Schonfrist entwarnt'),
    ("'fehlt' and seit is None and geraet_neu(L, 'evcc_' + sw)", "'fehlt' and False", 'EVCC_KANAL_V1: keine Schonfrist'),
    ("if weg and reif(weg) and not any(", "if weg and reif(weg) and None is not any(", 'EVCC_KANAL_V1: der Treiber laeuft gar nicht: zwei Meldungen'),
    ("            if seit and isinstance(v.get('grund'), str) and x[1] != v['grund']:", "            if False:", 'EVCC_KANAL_V1: der gemeldete Grund wechselt'),
    ("        return jetzt - seit > RAHMEN_WARTET_S", "        return True", 'RAHMEN_WARTET_V1: gerade eingeschaltet meldet sofort'),
    ("            seit = max(seit, os.path.getmtime(p))\n", "", 'RAHMEN_WARTET_V1: nur der alte Test zaehlt'),
    ("or e is not None and e.get('scharf') is not True:", "or False:", 'RAHMEN_WARTET_V1: von Hand aus wird gemeldet'),
    ("or 'evcc_rahmen' in (katalog.A.nicht_scharf() or {}):", "or False:", 'RAHMEN_WARTET_V1: vom Haus gesperrt wird gemeldet'),
    ("os.environ.get('ES_EVCC') != 'nein' or rahmen_steht(katalog, home, k, time.time()):", "os.environ.get('ES_EVCC') != 'nein':", 'RAHMEN_WARTET_V1: der Ausfall bleibt still'),
    ("k.get('betrieb') == 'scharf' and os.environ.get('ES_EVCC') != 'nein'", "True", 'EVCC_KANAL_V1: ein Rahmen, der nicht laeuft, meldet'),
    ("    geraete_regel(ge_ is not None or bool(ek_) or bool(ef_))", "    geraete_regel(ge_ is not None or bool(ef_))", 'EVCC_KANAL_V1: ohne andere Geraete bleibt es still'),
    ("            if an and test_jung(home, sw, st, jetzt, 3650) is not None:", "            if an:", 'TEST_FRIST_EVCC_V1: meldet auch, was nie getestet wurde'),
    ("or e is None and sw != 'hausakku'", "or e is None", 'TEST_FRIST_EVCC_V1: meldet den Hausakku, der nie eingeschaltet war'),
    ("                if katalog.A.stellweg(sw).get('steller') != st or sw in gesperrt:", "                if katalog.A.stellweg(sw).get('steller') != st:", 'TEST_FRIST_EVCC_V1: meldet, was das Haus gesperrt hat'),
    ("        if ek_:\n            st_[EVCC_KANAL_MERKER] = ek_", "        if False:\n            st_[EVCC_KANAL_MERKER] = ek_", 'EVCC_KANAL_V1: der Merker fehlt'),
    ("N = stumm if any(x not in S_ for x in A) else", "N = A if any(x not in S_ for x in A) else", 'EVCC_KANAL_V1: nennt auch, wer folgt'),
    ("if not isinstance(k, dict) or L.jetzt - ts(k.get('stand'), 0) > GERAET_KANAL_MAX_S:   # alt oder weg", "if not isinstance(k, dict):   # alt oder weg", 'HAND_AUS_V1: alter Kanal'),
    ("    return WORTE_RE.sub(lambda m: WORTE_VOR[m.group()], t) if WORTE_GANZ else t", "    return t", 'WORTE_GANZ_V1: Woerter ohne Umlaut in der Anzeige'),
    ("    t = WORTE_ZURUECK_RE.sub(lambda m: WORTE_ZURUECK[m.group()], t) if WORTE_GANZ else t", "    pass", 'WORTE_GANZ_V1: rueckwaerts fehlt'),
    ("(?<![\\w./])(?<!--)(%s)", "(%s)", 'WORTE_GANZ_V1: auch in entity_ids'),
    ("        if EINGANG_WALLBOX in ja and _eingang_mit_evcc(L, g, st['evcc_tot']):", "        if False:", 'EVCC_EINMAL_V1: evcc faellt lange aus, zwei Meldungen'),
    ("    return any(t and EINGANG_EVCC_S[0] <= g['seit'] - t <= EINGANG_EVCC_S[1] for t in ab)", "    return True", 'EVCC_EINMAL_V1: ein eigener Ausfall bleibt stumm, solange evcc weg ist'),
    ("t.startswith('Keine Werte seit ' + _eingang_uhr(g['seit'])) for t in", "False for t in", 'EVCC_EINMAL_V1: eine gemeldete Gruppe verschwindet, wenn evcc dazukommt'),
    ("                if (L.jetzt - ab) / 60 < EVCC_KANAL_NEU_MIN:", "                if True:", 'EVCC_KANAL_NEU_V1: der erste Text bleibt fuer immer'),
    ("                if (L.jetzt - ab) / 60 < EVCC_KANAL_NEU_MIN:", "                if False:", 'EVCC_KANAL_NEU_V1: jeder Wechsel ist eine neue Meldung'),
    ("**({'neu': v[4]} if v[4:] else {})", "**{}", 'EVCC_KANAL_NEU_V1: seit wann die neue Ursache gilt, geht verloren'),
    ("    if pl and pl[1] == 'start' and _eingang_an(L)", "    if False and _eingang_an(L)", 'PLAN_START_V1: ohne Plan gruen'),
    ("and _kein_plan(L) and not kein_plan_text(L):", "and not kein_plan_text(L):", 'PLAN_START_V1: Hinweis trotz Plan'),
    ("    if L.n_opt('automation_wp_steuerung') is None:   # PREIS", "    if False:   # PREIS", 'PREISREGEL_FREMD_V1: das neue Haus ist rot, bis die Preise kommen'),
    ("    if m and _pv_wartet(L.z(e)):", "    if False:", 'PV_ERSTER_WERT_V1: abends eingerichtet, bis zum Morgen rot'),
    ("o.state in ('unknown', '0') and", "o.state == 'unknown' and", 'PV_ERSTER_WERT_V1: ab Mitternacht rot'),
    ("[] if m['kwh'] < PV_ERSTER_KWH and", "[] if", 'PV_ERSTER_WERT_V1: ein toter Zaehler faellt erst nach einer Woche auf'),
    ("and L.jetzt - m['seit'] < PV_ERSTER_TAGE * 86400 else", "else", 'PV_ERSTER_WERT_V1: ohne lesbare PV-Leistung faellt er nie auf'),
    ("        elif o is None or o.state == 'unavailable':   # Home", "        elif False:   # Home", 'PV_ERSTER_WERT_V1: jeder Neustart faengt von vorn an'),
    ("o.attributes.get('last_valid_state') == 'None'\n", "True\n", 'PV_ERSTER_WERT_V1: ein Zaehler, der schon lief, verliert still die Einheit'),
    ("if PV_ERSTER_WERT and _fremd(L) and e is not None:", "if PV_ERSTER_WERT and e is not None:", 'PV_ERSTER_WERT_V1: gilt auch am Rechner'),
    ("        if pe_:\n", "        if False:\n", 'PV_ERSTER_WERT_V1: der Merker fehlt im Stand'),
    ("VERWEIS_RE.sub('', t) if _fremd(L) else t", "t", 'FREMD_KLAR P1-C15: interne Nummern'),
    ("/ 60 < AKKU_BLIND_MIN:", "/ 60 < 0:", 'AKKU_BLIND_MELDEN_V1: jeder Neustart meldet'),
    ("if st.get('schlaf') and (hell is None or hell <= EINGANG_HELL_MIN):", "if False:", 'AKKU_BLIND_MELDEN_V1: der Schlaf meldet jede Nacht'),
    ("blind=False) if alt.get('schlaf') and nacht else None", "blind=False) if False else None", 'AKKU_BLIND_MELDEN_V1: kurz wach'),
    ("mit = _eingang_an(L) and not SCHLAF_MIT_PV or bool(P) and all(", "mit = True or all(", 'AKKU_BLIND_MELDEN_V1: Ausfall am Abend verschwiegen'),
    ("(v is None or ts(v.last_updated, 0) <= st['platz'] + 600)", "False", 'AKKU_BLIND_MELDEN_V1: meldet beim Wiederkommen'),
    ("        return 'Hausakku meldet keinen Ladestand'\n", "        pass\n", 'AKKU_BLIND_MELDEN_V1: Ein und Der sind zwei Meldungen'),
    ("or _kein_plan(L) and not vor:", "or _kein_plan(L):", 'AKKU_BLIND_MELDEN_V1: nach Kein Plan noch einmal'),
    ("                gew = L.jetzt\n", "                pass\n", 'AKKU_BLIND_MELDEN_V1: Schlaf bei PV 0 W jede Nacht'),
    ("if _eingang_an(L) and EINGANG_AKKU in eingang_stand(L)['tot'] and (", "if False and (", 'AKKU_BLIND_MELDEN_V1: doppelt mit Keine Werte'),
    ("    st = akku_blind_stand(L) if AKKU_BLIND_MELDEN else None", "    st = None", 'AKKU_BLIND_MELDEN_V1: stumm'),
    ("isinstance(d, dict) and not NORM_NAME_RE.match(e)) if t > 0]", "isinstance(d, dict)) if t > 0]", 'STEHT_V1: die Zeit einer Quelle der App gilt als Start von Home Assistant'),
    ("next(m for g, m in STEHT_MIN if je >= g), 3 * lang)", "next(m for g, m in STEHT_MIN if je >= g), 0)", 'STEHT_V1: die Nachtpause zaehlt als Stillstand'),
    ("je >= STEHT_GLEICH_JE_TAG and", "True and", 'STEHT_V1: wer nur Aenderungen meldet, gilt als tot'),
    (" and L.jetzt - um <= NETZ_TAKT_LUECKE_S and not neustart   # war", "   # war", 'STEHT_V1: eine Pause der App gilt als sein Takt'),
    ("and not (w is not None and w >= STEHT_WARM_C) else frist", "and False else frist", 'STEHT_V1: kalter Speicher im Sommer'),
    ("h if zahl == h[0] and (n == 'wert' or n < 3) else None", "None", 'STEHT_V1: ein Neustart ist eine Entwarnung'),
    ("abs(w) > max(STEHT_FLUSS_W, STEHT_FLUSS_JE_H * 1000 * _eingang_kap(L)) and not (w < 0 and soc", "not (w < 0 and False and soc", 'STEHT_V1: Ruhestrom zaehlt'),
    ("unten + 1 if kennt else 0", "0", 'STEHT_V1: Reserve'),
    ("    kennt = oben - unten >= STEHT_SOC_SPANNE", "    kennt = True", 'STEHT_V1: von Anfang an haengender Ladestand gilt als Reserve'),
    ("                        Q[q]['halt'] = t = None", "                        pass", 'STEHT_V1: nach der Reparatur noch einmal gemeldet'),
    ("or w > 0 and soc >= voll", "", 'STEHT_V1: voller Akku laedt nicht mehr'),
    ("{} if neustart else frisch('gleich')", "frisch('gleich')", 'STEHT_V1: ein Update aendert die Art zu melden'),
    ("'halt': h}, h[1] if h else None", "'halt': h}, None", 'STEHT_V1: unavailable ist eine Entwarnung'),
    (" * (2 if neu - wert > 3600 else 1)", "", 'STEHT_V1: Nebel'),
    ("(w - 32) / 1.8 if w", "w if w", 'STEHT_V1: Fahrenheit'),
    ("<= STEHT_ZUSAMMEN_S), None)", "<= -1), None)", 'STEHT_V1: je Fuehler eine Meldung'),
    ("    E = [e for e in E if not NORM_NAME_RE.match(e)]\n    if not E:", "    if not E:", 'P7-C1: der gerechnete Name im Text'),
    ("    neu = not isinstance(alt, dict)", "    neu = True", 'FREMD_KLAR: jede Aenderung beginnt die Frist neu'),
    (" or not neu and alt.get('da') is not False", "", 'FREMD_KLAR: vergisst, dass es einen Plan gab'),
    ("for t in L.vorher_liste('befunde')):   # der Ausfall steht schon", "for t in []):   # der Ausfall steht schon", 'FREMD_KLAR: nimmt einen alten Befund zurueck'),
    ("js(k).startswith('RUECKFALL Kurve:')", "False", 'FREMD_KLAR: tote Heizkurve still'),
    ("if ': Lerner ' in q and ' h alt' in q or", "if", 'FREMD_KLAR: alter Lernwert still'),
    ("if 'aus dem Puffer geschaetzt' in e else", "if False else", 'FREMD_KLAR: Boiler am Puffer falsch erklaert'),
    ("if 'nicht zugeordnet' in e else", "if True else", 'FREMD_KLAR: toter Fuehler heisst fehlt'),
    (" or not (g.get('ha_regel') or g.get('scharf') is True):", ":", 'NIEMAND_NUR_GEWOLLT: nur angelegt'),
    ("(g.get('ha_regel') or g.get('scharf') is True)", "g.get('ha_regel')", 'NIEMAND_NUR_GEWOLLT: eingeschaltet, stellt nicht'),
    ("(g.get('ha_regel') or g.get('scharf') is True)", "g.get('scharf') is True", 'NIEMAND_NUR_GEWOLLT: alte Regel aus'),
    ("    return AUSFALL_FREMD and getattr(L, 'melder', None) == 'integration'", "    return AUSFALL_FREMD", 'V16: auch mit Rechner'),
    ("not {'reihe', 'zaehler'} & set(L.z(e).attributes['norm'])]", "True]", 'V16: Luecke einer Vorhersage-Reihe gemeldet'),
    ("    if L.extra.get('plan_lage'):   # PLAN_LAGE_V1", "    if False:   # PLAN_LAGE_V1", 'PLAN_LAGE_V1: der Satz der App bleibt ungenutzt'),
    ("return [] if art == 'start' else", "return", 'PLAN_LAGE_V1: Alarm gleich nach dem Start'),
    ("st['tot'][x]['e']])]   # AUSFALL_KLAR_V1", "st['tot'][x]['e']]) + js(L.a(L.n('aus.verteiler'), 'status'))]   # AUSFALL_KLAR_V1", 'AUSFALL_KLAR_V1: Programmtext hinter dem fehlenden Fuehler'),
    ("('' if art != 'offen' else ' Meldung des Planers: ' + js(L.a(L.n('aus.verteiler'), 'status'))[:80])", "''", 'AUSFALL_KLAR_V1: die offene Ursache ohne Meldung des Planers'),
    ("startswith('FALLBACK'):\n        return True", "startswith('FALLBACK'):\n        return False", 'PREIS_FEHLT_V1: Ersatzpreis bleibt unbemerkt'),
    ("return bool(bis) and bis + 3600 <=", "return False and bis + 3600 <=", 'PREIS_FEHLT_V1: eine abgelaufene Reihe bleibt unbemerkt'),
    ("> S['ausfall_max_min'] and EINGANG_PREIS not in da and", "> S['ausfall_max_min'] and", 'PREIS_FEHLT_V1: zwei Meldungen'),
    ("and L.n_opt('preis.tibber') is not None and _preise_fehlen(", "and _preise_fehlen(", 'PREIS_FEHLT_V1: meldet am Haus ohne Preisquelle'),
    ("if st['preis'] and (L.jetzt - st['preis']) / 60 > S['ausfall_max_min'] and", "if st['preis'] and", 'PREIS_FEHLT_V1: ein Neustart meldet sich'),
    ("if set(N) <= {EINGANG_PREIS, EINGANG_PROGNOSE} and ohne_plan and", "if False and", 'AUSFALL_KLAR_V1: ohne Internet zwei Meldungen'),
    ("if set(N) <= {EINGANG_PREIS, EINGANG_PROGNOSE} and ohne_plan and", "if set(N) <= {EINGANG_PREIS, EINGANG_PROGNOSE} and", 'AUSFALL_KLAR_V1: Strompreis auch mit Plan still'),
    ("if set(N) <= {EINGANG_PREIS, EINGANG_PROGNOSE} and ohne_plan and not any(netz(n) for n in N):", "if set(N) <= {EINGANG_PREIS, EINGANG_PROGNOSE} and ohne_plan:", 'AUSFALL_KLAR_V1: Gemeldetes verschwindet'),
    ("bool(kp) or L.z(", "bool(kein_plan_text(L)) or L.z(", 'AUSFALL_KLAR_V1: nach dem Start doch zwei Meldungen'),
    ("if EINGANG_PROGNOSE in ja and (not ohne_plan or netz(EINGANG_PROGNOSE)):", "if EINGANG_PROGNOSE in ja:", 'AUSFALL_KLAR_V1: Ersatzwert ohne Plan'),
    ("if _eingang_plan_namen(L) and not schon or (m <=", "if (m <=", 'AUSFALL_KLAR_V1: Hinweis Waermebedarf neben dem fehlenden Fuehler'),
    ("if _eingang_plan_namen(L) and not schon or (m <=", "if _eingang_plan_namen(L) or (m <=", 'AUSFALL_KLAR_V1: flackernder Fuehler bleibt stumm'),
    ("(m <= NUR_WETTER_MIN if", "(m <= 60 if", 'WETTER_UEBERALL_V1: gemeldet, obwohl der Plan das Wetter noch nimmt'),
    ("if not L.wetter_folge() or (m <=", "if (m <=", 'WETTER_UEBERALL_V1: gemeldet, wo es nichts aendert'),
    ("D) and (self.kat.A.stellweg('evcc_rahmen') or {}).get('steller') == 'eigen'", "D)", 'WETTER_UEBERALL_V1: Autofahrten, die evcc plant'),
    ("    if _eingang_an(L):   # AUSFALL_KLAR_V1", "    if False:   # AUSFALL_KLAR_V1", 'AUSFALL_KLAR_V1: Technik im Satz'),
    (" if n != EINGANG_AKKU_W or EINGANG_AKKU not in N]", "]", 'V16: der Akku steht zweimal im Text'),
    (" or getattr(L, 'evcc_da', True) is False:", ":", 'EVCC_WEG_V1: Adresse entfernt, trotzdem gemeldet'),
    ("if env is None else env).get('ES_EVCC') != 'nein'", "if env is None else env).get('ES_EVCC') != 'nie'", 'EVCC_WEG_V1: Auskunft von start.py wirkt nicht'),
    ("('akku.lade_w', 'akku.entlade_w')),", "()),", 'V16: tote Akku-Leistung bleibt stumm'),
    (" and (um is None or L.jetzt - um <= NETZ_TAKT_LUECKE_S):", ":", 'NETZ_TAKT_V1: eine Pause der App gilt als Takt des Zaehlers'),
    (" and tag - int(t) <= NETZ_TAKT_TAGE", "", 'NETZ_TAKT_V1: eine alte Pause verfaellt nie'),
    ("        sonst = NETZ_NULL_MIN\n    elif", "        pass\n    elif", 'NETZ_TAKT_V1: auf 0 geregelt gilt als eingefroren'),
    ("    aus['gleich'] = L.jetzt if noch and len(bei) >= 5 else", "    aus['gleich'] = None if noch else", 'NETZ_TAKT_V1: merkt nicht, dass er dieselbe Zahl sendet'),
    ("L.jetzt if noch and len(bei) >= 5 else", "L.jetzt if noch else", 'NETZ_TAKT_V1: eine Wiederholung nach einem Neustart gilt als Takt'),
    (" and L.jetzt - m['gleich'] <= NETZ_TAKT_TAGE * 86400)", ")", 'NETZ_TAKT_V1: dieselbe Zahl gilt fuer immer'),
    ("neu.get(k) if k in neu else None, 'pausen'", "neu.get(k) if k in neu else v, 'pausen'", 'NETZ_TAKT_V1: ein Ausfall gilt als Takt des Zaehlers'),
    ("((q, abs(_eingang_w(L.z(q)))", "((q, (_eingang_w(L.z(q)))", 'V16: PV mit Minus gilt als schlafend'),
    ("any(abs(_eingang_w(L.z(q)) or 0) > EINGANG_PV_KLEIN_W", "any((_eingang_w(L.z(q)) or 0) > EINGANG_PV_KLEIN_W", 'V16: PV mit Minus beendet die Nacht nicht'),
    ("        va = {}   # die Sonne", "        pass   # die Sonne", 'V16: Ausfall am Morgen gilt als Schlaf der Nacht'),
    ("            if L.jetzt - seit < EINGANG_WACH_S:", "            if True:", 'V16: kurze Luecke am Abend, danach alles Schlaf'),
    ("                schlief[x], wach[x] = v, seit", "                pass", 'V16: nachts einmal geantwortet, danach ausgefallen'),
    ("EINGANG_SCHLAEFT_MIT = (EINGANG_AKKU, EINGANG_AKKU_W, EINGANG_NETZ)", "EINGANG_SCHLAEFT_MIT = (EINGANG_AKKU, EINGANG_NETZ)", 'V16: die Akku-Leistung schlaeft nicht mit'),
    ("            if _eingang_zahl(v.get('seit')) and (v.get('wartet') is True) <= wartet:", "            if False:", 'V16: ein Neustart ist eine Entwarnung'),
    (" and (v.get('wartet') is True) <= wartet:", ":", 'V16: unknown zaehlt als Ausfall mit'),
    ("    if alter <= S['ausfall_max_min']:", "    if False:", 'V16: erst nach der Frist'),
    ("    if x['wartet'] and name in EINGANG_WARTET and", "    if False and", 'V16: Verdichter nach dem Neustart'),
    ("T[x]['seit'] < g['seit'] and (EINGANG_AKKU", "(EINGANG_AKKU", 'V16: PV-Ausfall am Tag verschwindet in einer alten Meldung'),
    (" and g['namen'] != n and _eingang_schlaeft(L, T):", " and g['namen'] != n:", 'V16: wieder OK, obwohl die PV am Tag ausfiel'),
    ("    evcc_tot = _eingang_zahl(alt.get('evcc_tot')) if evcc is not None and evcc < L.jetzt else None", "    evcc_tot = evcc if evcc is not None and evcc < L.jetzt else None", 'V16: evcc gemeldet, weil es keinen Plan gibt'),
    ("    if v is None or L.min_seit(v.last_updated) > S['lxc_max_min']:\n        return []\n    st = ", "    if v is None:\n        return []\n    st = ", 'V16: falscher Grund bei Kein Plan'),
    ("    return name != EINGANG_WALLBOX or evcc is not None", "    return True", 'V16: ausgeschaltete Wallbox'),
    ("        return wach and (not _eingang_schlaeft(L, T) or alter > EINGANG_SCHNEE_MIN)", "        return True", 'V16: PV nachts'),
    ("    if not alt and hell is None and EINGANG_PV in T:", "    if False:", 'V16: Einrichtung bei Nacht'),
    (" and (not _eingang_schlaeft(L, T) or alter > EINGANG_SCHNEE_MIN)", "", 'V16: Schnee'),
    ("    return wach or not _eingang_schlaeft(L, T, name)", "    return True", 'V16: der Akku schlaeft mit dem Wechselrichter'),
    ("            n = []   # die anderen sind wieder da", "            pass   # die anderen sind wieder da", 'V16: schlafende PV haelt die Meldung'),
    ("            g = next((g for g in G if T[x]['seit'] < g['seit'] and (EINGANG_AKKU in g['namen'] or EINGANG_NETZ in g['namen'])), None)", "            g = None", 'V16: morgens eine zweite Meldung'),
    ("        elif kette and T[x]['seit'] - T[kette[-1][-1]]['seit'] <= EINGANG_ZUSAMMEN_S:", "        elif False:", 'V16: je Geraet eine Meldung trotz einer Ursache'),
    ("        if any(x in kein for x in N) or set(N) <= ja:   # das sagt", "        if set(N) <= ja:   # das sagt", 'V16: Kein Plan und Messwert doppelt'),
    ("    N = _eingang_plan_namen(L)\n    if N:", "    N = []\n    if N:", 'V16: Kein Plan ohne den Messwert'),
    ("    if t.startswith(('Keine Werte seit ', 'Unveraendert seit ')):   # EINGANG_TOT_V1: jeder", "    if False:   # EINGANG_TOT_V1: jeder", 'V16: Schluessel aus dem Text'),
    ("                gleich[k][1] = min(t, v[1])\n", "", 'V16: gemeldeter Stillstand vergisst seinen Beginn'),
    (" or set(N) <= ja:", ":", 'V16: Prognose doppelt'),
    ("if x and (vor[n] or n not in da)}", "if x}", 'V16: evcc ueberschreibt die gemeldete Wallbox'),
    ("if x and (vor[n] or n not in da)}", "if x and n not in da}", 'V16: evcc gemeldet, dann die Wallbox noch einmal'),
    ("    elif 'akku.soc' in L._c['halten'] or ", "    elif ", 'V16: Ladestand wieder OK, weil der Akku ruht'),
    ("v[0] == z.state and _eingang_zahl(v[1])", "_eingang_zahl(v[1])", 'V16: Stillstand gilt trotz neuer Zahl'),
    ("                wartet = False   # der", "                pass   # der", 'V16: unknown nach dem Neustart ist eine Entwarnung'),
    ("    if um and um < ab:", "    if False:", 'V16: App war ueber den Sonnenuntergang aus'),
    ("    if um and um < ab:", "    if um:", 'V16: Luecke, obwohl die App den Sonnenuntergang sah'),
    ("            T[x]['seit'] = min(T[x]['seit'], v)\n", "            pass\n", 'V16: nachts einmal geantwortet'),
    ("w <= EINGANG_PV_KLEIN_W for w in W) and (tags or not L.sonne_bekannt)", "w <= EINGANG_PV_KLEIN_W for w in W)", 'V16: PV starb nachts bei 0 W'),
    ("        return all(w is not None and w <= EINGANG_PV_KLEIN_W for w in W)", "        return False and all(w is not None and w <= EINGANG_PV_KLEIN_W for w in W)", 'V16: Nebel'),
    ("        Z = list(v) if bekannt else ", "        Z = ", 'V16: Sonne fehlt einen Takt'),
    ("prog = _eingang_zahl(alt.get('prognose')) if p is None or p.state in TOT else None", "prog = _eingang_zahl(alt.get('prognose')) if p is None else None", 'V16: Prognose nach dem Neustart wieder OK'),
    (" + tuple('RUECKFALL: %d Autos' % n for n in range(2, 10))", "", 'V16: zwei Autos'),
    ("for q in Q if L.z(q) is not None and L.z(q).state in TOT]", "for q in Q if L.z(q) is not None and L.z(q).state in ('unavailable', 'unknown')]", 'V16: leerer Zustand'),
    ("    if W and min(W) > 0:", "    if False:", 'NETZ_TAKT_V1: Zaehler klebt und sendet weiter'),
    ("L.z(q).state not in TOT and fl(L.z(q).state, 0) != 0]", "L.z(q).state not in TOT]", 'NETZ_TAKT_V1: 0 klebt nicht'),
    ("    elif L.jetzt - m['ab'] >= NETZ_TAKT_S and 0 < 3 * lang <= sonst:", "    if 0 < 3 * lang <= sonst:", 'NETZ_TAKT_V1: Takt zu frueh geglaubt'),
    ("    return max(sonst, ii(1.5 * lang))", "    return sonst", 'NETZ_TAKT_V1: Zaehler, der selten sendet'),
    ("    return not any(w is not None and abs(w) >= 20", "    return any(w is not None and abs(w) >= 20", 'NETZ_TAKT_V1: grobe Stufen'),
    ("max(P.get(str(tag), 0), neu[k] - v)", "P.get(str(tag), 0)", 'NETZ_TAKT_V1: lernt den Takt nicht'),
    (" and (L.jetzt - st['fluss']) / 60 >= EINGANG_FLUSS_MIN", "", 'V16: Ladestand beim ersten Watt'),
    ("if w > EINGANG_SOC_ANTEIL_H * 1000 * _eingang_kap(L) else None", "", 'V16: ruhender Akku gemeldet'),
    (" and (L.jetzt - neu) / 60 > EINGANG_PV_STEHT_MIN)", ")", 'V16: Wechselrichter an seiner Grenze'),
    ("    f = {'W': 1.0, 'kW': 1000.0, 'MW': 1e6}.get(e) if isinstance(e, str) else None", "    f = {'W': 1.0, 'kW': 1000.0, 'MW': 1e6}.get(e)", 'V16: krumme Einheit'),
    ("    return ([x for x in q if isinstance(x, str)] if QUELLE_NENNEN and isinstance(q, dict) else []) or [eid]", "    return [eid]", 'QUELLE_NENNEN_V1: Name und Zeit des umgerechneten Werts'),
    ("    return max(an) if an else min(m for _n, m in A) if A else", "    return max(m for _n, m in A) if A else", 'QUELLE_NENNEN_V1: die Einspeisung steht nachts still, Fehlalarm'),
    ("    return max(an) if an else min(m for _n, m in A) if A else", "    return min(m for _n, m in A) if A else", 'QUELLE_NENNEN_V1: ein stehender Zaehler ueber 0 faellt nicht auf'),
    ("ts(d.get('last_reported'), 0) if getattr(L, 'melder', None) == 'integration' else 0)", "0)", 'QUELLE_NENNEN_V1: derselbe Wert neu gemeldet zaehlt nicht'),
    ("    fremd = AUSFALL_FREMD and getattr(L, 'melder', None) == 'integration'", "    fremd = AUSFALL_FREMD", 'AUSFALL_FREMD_V1: mit Rechner wie bisher'),
    ("        elif (L.jetzt - m) / 86400 > TEST_FRIST_TAGE:", "        elif (L.jetzt - m) / 86400 > TEST_TAGE:", 'V13 Frist: 28 Tage'),
    ("        if not isinstance(g, dict) or g.get('scharf') is not True or", "        if not isinstance(g, dict) or", 'V13 Frist: nur scharf'),
    ("        if not isnum(m):\n            out.append('Schalt-Test von ' + nm + ' abgelaufen", "        if not isnum(m):\n            continue\n            out.append('Schalt-Test von ' + nm + ' abgelaufen", 'V13 Frist: abgelaufen meldet'),
    ("            if best is None or mt > best:\n                best = mt", "            if best is None:\n                best = mt", 'V13 Frist: der juengste Test'),
    ("and B.get('ergebnis') == 'bestanden' and B.get('stellweg') == stellweg", "and B.get('stellweg') == stellweg", 'V13 Frist: nur bestanden'),
    ("    if an and TEST_FRIST and not drin:\n        REGELN.append(TEST_REGEL)", "    if False:\n        REGELN.append(TEST_REGEL)", 'V13 Frist: in der Liste'),
    ("    return OHNE_RECHNER and getattr(L, 'melder', None) == 'integration' and (k in OHNE", "    return OHNE_RECHNER and (k in OHNE", 'V13: nur ohne Rechner still'),
    ("    return OHNE_RECHNER and getattr(L, 'melder', None) == 'integration' and (k in OHNE", "    return False and (k in OHNE", 'V13: ohne Rechner schweigt die Liste'),
    ("        if still_ohne_rechner(L, k):   # OHNE_RECHNER_V1\n", "        if False:   # OHNE_RECHNER_V1\n", 'V13: Hinweise der Liste still'),
    ("    if r == 'ja':\n        return 'rechner'", "    if r != 'nein':\n        return 'rechner'", 'V13: unbekannt bleibt unbekannt'),
    ("    if env.get('ES_IN_APP') != '1':\n        return 'rechner'", "    if False:\n        return 'rechner'", 'V13: Rechner ohne ES_IN_APP'),
    ("    kopf['melder'] = {'wer': wer_, 'grund': wg_}", "    pass", 'V13: Feld melder in der Datei'),
    ("            m[js(a[0])] = worte(js(a[3]))", "            m[js(a[0])] = js(a[3])", 'V13: anzeige in der Wortliste'),
    ("        if YAML_ABBAU and k in ABGEBAUT:   # YAML_ABBAU_V1: die alte HA-Logik", "        if False:   # YAML_ABBAU_V1: die alte HA-Logik", 'V12: Regeln der alten HA-Logik still'),
    ("        if still or (YAML_ABBAU and k in ABGEBAUT):   # YAML_ABBAU_V1", "        if still:   # YAML_ABBAU_V1", 'V12: Hinweise der alten HA-Logik still'),
    ("    if YAML_ABBAU:   # YAML_ABBAU_V1: der Automat ist weg", "    if False:   # YAML_ABBAU_V1: der Automat ist weg", 'V12: Teil Luefter-Automat still'),
    ("    if YAML_ABBAU:   # YAML_ABBAU_V1: kein Spiegel des Automaten mehr", "    if False:   # YAML_ABBAU_V1: kein Spiegel des Automaten mehr", 'V12: luefter_soll_seit ohne Automat'),
    ("(None if YAML_ABBAU else L.n('luefter_automat'))", "L.n('luefter_automat')", 'V12: Name des Automaten darf fehlen'),
    ("    return min(LADESCHALTER_AUS_MIN, max(LADESCHALTER_KURZ_MIN, (block[1] - block[0]) / 60.0 * LADESCHALTER_KURZ_ANTEIL))",
     "    return LADESCHALTER_AUS_MIN", 'KURZ: Mindestdauer fest 10 min (KANN D)'),
    ("    if sa <= 0 or h <= 0 or hk <= 0 or lc <= 0 or abs(lc - hk) >= 1.0 or not 0 <= jetzt - h <= LADESCHALTER_HALTE_MIN * 60:",
     "    if sa <= 0 or h <= 0 or hk <= 0 or lc <= 0 or not 0 <= jetzt - h <= LADESCHALTER_HALTE_MIN * 60:", 'KURZ: Halten auch nach einem Schaltvorgang'),
    ("                neu[i_]['h'] = am_['h'] if gleich_ else iso(L.jetzt)", "                neu[i_]['h'] = iso(L.jetzt)", 'KURZ: h wandert mit (Halten endlos)'),
    ("        if abs(b_ - ab) < 1.0:\n            ab = min(ab, a_)", "        if False:\n            ab = min(ab, a_)", 'KURZ: Block ohne die Zeilen davor'),
    ("            if seit > 0 and L.jetzt - seit > GERAET_ZEUGE_MIN * 60:", "            if seit > 0 and L.jetzt - seit > 0:", 'Zeuge meldet erst nach 15 min'),
    ("        if t <= 0 or L.jetzt - t > GERAET_KANAL_MAX_S:", "        if t <= 0:", 'Kanal aelter als 5 min'),
    ("            seit = ts(z.get('abweichend_seit') or z.get('seit'), 0) or ts(alt.get(i), 0)   # TREIBER_GERAET_V1: abweichend_seit", "            seit = ts(alt.get(i), 0)", 'seit aus dem Kanal'),
    ("            neu[i] = alt.get(i) if ts(alt.get(i), 0) > 0 else iso(L.jetzt)\n    return neu\n\n\nEINRICHTUNG_GILT", "            neu[i] = iso(L.jetzt)\n    return neu\n\n\nEINRICHTUNG_GILT", 'Merker bleibt ueber die Takte'),
    ("    if an and not drin:", "    if not drin:", 'Regel nur mit Geraeten in der Liste'),
    ("    if isinstance(L.extra.get('geraete'), list):   # GERAET_ZEUGE_V1", "    if True:   # GERAET_ZEUGE_V1", 'Merker nur mit Geraeten im Stand'),
    ("        elif st.startswith('FEHLER'):", "        elif st.startswith('FEHLERX'):", 'Kanal FEHLER meldet'),
    ("        if e.get('steller') != GT.STELLER_APP or not e.get('stellweg'):", "        if not e.get('stellweg'):", 'nur Geraete mit Steller ha_profil'),
    ("            if seit > 0 and L.jetzt - seit > GERAET_FUEHLER_MIN * 60:", "            if seit > 0:", 'FUEHLER_FEHLT_V1: erst nach 180 min'),
    ("isinstance(t, dict) and any(isinstance(x, str) for x in t.values())", "False", 'FUEHLER_FEHLT_V1: meldet'),
    ("            if seit > 0 and L.jetzt - seit > GERAET_NIEMAND_MIN * 60:", "            if seit > 0:", 'NIEMAND_STELLT_V1: erst nach 30 min'),
    ("not st.startswith('FEHLER') and 'FREMD:' not in st and k.get('betrieb') != 'scharf'", "not st.startswith('FEHLER') and k.get('betrieb') != 'scharf'", 'NIEMAND_STELLT_V1: nur mit alter Regel aus'),
    ("not st.startswith('FEHLER') and 'FREMD:' not in st and k.get('betrieb') != 'scharf'", "not st.startswith('FEHLER') and 'FREMD:' not in st", 'NIEMAND_STELLT_V1: nur ohne scharf'),
    ("    return t > 0 and jetzt - t <= GERAET_KANAL_MAX_S and not st", "    return t > 0 and not st", 'NIEMAND_STELLT_V1: nur mit frischem Kanal'),
    ("            neu[i] = alt.get(i) if ts(alt.get(i), 0) > 0 else iso(L.jetzt)\n    return neu\n\n\ndef geraet_meldung_merker", "            neu[i] = iso(L.jetzt)\n    return neu\n\n\ndef geraet_meldung_merker", 'NIEMAND_STELLT_V1: Merker bleibt'),
    ("    if jetzt - seit > GERAET_MELDUNG_MIN * 60:\n        return None, eintrag", "    if False:\n        return None, eintrag", 'V7: Meldung nur einmal (30 min)'),
    ("        if t_um > 0 and jetzt - t_um > GERAET_MELDUNG_MIN * 60:", "        if False:", 'V7: alte Meldung nie'),
    ("    if isinstance(a, dict) and a.get('um') == ums and ts(a.get('seit'), 0) > 0:", "    if isinstance(a, dict) and ts(a.get('seit'), 0) > 0:", 'V7: neue Zeit = neue Meldung'),
    ("    um = m.get('um', m.get('zeit'))\n    ums", "    um = m.get('um')\n    ums", 'V7: Zeit auch aus zeit'),
    ("                if a != v and seit > 0 and L.jetzt - seit > GERAET_ZEUGE_MIN * 60:", "                if a != v and seit > 0:", 'V7: Formel erst nach 15 min'),
    ("        v = {'on': True, 'off': False}.get(z.state) if z is not None else None", "        v = z.state == 'on' if z is not None else None", 'V7: Vorlage nur on/off vergleichen'),
    ("        n_ = {teil: (a_.get(teil) if ts(a_.get(teil), 0) > 0 else iso(L.jetzt)) for teil, a, v in formel_paare(g, L) if a != v}", "        n_ = {teil: iso(L.jetzt) for teil, a, v in formel_paare(g, L) if a != v}", 'V7: Formel-Merker bleibt'),
    ("        if not (0 < t and L.jetzt - t <= GERAET_KANAL_MAX_S):   # FORMEL_ZEUGE_V1", "        if not (0 < t):   # FORMEL_ZEUGE_V1", 'V7: Formel nur bei frischem Kanal'),
    ("    return v if isinstance(v, bool) else None", "    return bool(v) if v is not None else None", 'V7: Formel nur Bool'),
    ("        a = next((formel_bool(f[x]) for x in schl if x in f), None)", "        a = formel_bool(f.get(teil))", 'V7: stop/stopp beide'),
    ("                zg = {t_[2]: ze[t_[2]] for t_ in FORMEL_TEILE if isinstance(ze.get(t_[2]), str)}", "                zg = {t_[2]: ze.get(t_[2]) for t_ in FORMEL_TEILE}", 'V7: Zeugen nur Texte aus ziel.e'),
    ("    return any(isinstance(g, dict) and g.get('scharf') is True and eid in", "    return any(isinstance(g, dict) and eid in", 'V8: nur scharfe Geraete'),
    ("        if app_fuehrt(L, a):   # UMSCHALT_STAND_V1", "        if False:   # UMSCHALT_STAND_V1", 'V8: WP-Regeln folgen dem Umschaltstand'),
    ("    if app_fuehrt(L, eb):   # UMSCHALT_STAND_V1", "    if app_fuehrt(L, ea):   # UMSCHALT_STAND_V1", 'V8: Luefter-Automat folgt dem Umschaltstand'),
    ("        return isinstance(e, dict) and e.get('scharf') is True\n", "        return isinstance(e, dict) and bool(e.get('scharf'))\n", 'V8: nur Eintrag true'),
    ("        if os.path.islink(p) or os.path.getsize(p) > 65536:", "        if os.path.getsize(p) > 65536:", 'V8: kein Verweis'),
    ("            if haus and wp:\n", "            if False:\n", 'V14: Waermeplan auch ohne Angabe erwartet, wenn die Waermepumpe das Haus heizt'),
    ("                return haus in [x.strip() for", "                return True or haus in [x.strip() for", 'V14: Waermepumpe nur fuers Warmwasser braucht keinen Waermeplan'),
    ("        elif st.startswith('ABGELEHNT') and ' kann der Treiber ' in st:", "        elif False:", 'P1-B40: ein abgelehnter Plan bleibt still'),
    # VORGABE_FEHLT_V1
    ("    if k.get('betrieb') != 'scharf' or st.startswith(('EMPFEHLUNG',", "    if st.startswith(('EMPFEHLUNG',", 'VORGABE_FEHLT_V1: meldet auch, was die App gar nicht stellen darf'),
    ("    elif so['quelle'] != 'Normalzustand':", "    elif not so['quelle'].startswith('Normalzustand'):", 'VORGABE_FEHLT_V1: haelt eine Schutzregel das Geraet, gilt das als kein Auftrag'),
    ("or 'betrieb_echt' in k:", "or False:", 'VORGABE_FEHLT_V1: ein ausgelassener Lauf gilt als Auskunft'),
    ("    (r\"^Not-Aus|NICHT SCHARF|", "    (r\"^Not-Aus|", 'VORGABE_FEHLT_V1: ein ausgeschaltetes Geraet meldet'),
    ("    (r\"^Not-Aus|NICHT", "    (r\"NICHT", 'VORGABE_FEHLT_V1: der Not-Aus meldet'),
    ("|meldet AUS\\b\", None)", "|meldet AUS\", None)", 'VORGABE_FEHLT_V1: ein Ausfall bleibt still'),
    ("        if sw == 'evcc_rahmen':   # ohne Auto", "        if False:   # ohne Auto", 'VORGABE_FEHLT_V1: ein Haus ohne Auto meldet den Rahmen'),
    ("L.jetzt - um <= VORGABE_FEHLT_LUECKE_MIN * 60)", "True)", 'VORGABE_FEHLT_V1: nach dem Einspielen zaehlt die Zeit davor mit'),
    ("        if x is None and weiter:\n            out[sw] = v", "        if x is None and weiter:\n            pass", 'VORGABE_FEHLT_V1: ein Lauf ohne Auskunft setzt die Uhr zurueck'),
    ("        elif x and not (x[0] and zeuge):", "        elif x:", 'VORGABE_FEHLT_V1: doppelt neben platte.py'),
    ("    if not G or L.anlauf_min() <= S['anlauf_min'] or L.u55kein() or al.get('fehler'):", "    if not G or L.anlauf_min() <= S['anlauf_min'] or al.get('fehler'):", 'VORGABE_FEHLT_V1: doppelt neben Kein Plan'),
    ("    if not G or L.anlauf_min() <= S['anlauf_min'] or L.u55kein() or al.get('fehler'):", "    if not G or L.anlauf_min() <= S['anlauf_min'] or L.u55kein():", 'VORGABE_FEHLT_V1: doppelt neben absicht_gross'),
    ("    if not G or L.anlauf_min() <= S['anlauf_min'] or L.u55kein() or al.get('fehler'):", "    if not G or L.u55kein() or al.get('fehler'):", 'VORGABE_FEHLT_V1: meldet, waehrend Home Assistant startet'),
    ("        elif na is not None and not na.get('seit'):", "        elif na is not None:", 'VORGABE_FEHLT_V1: ein gewollter Not-Aus gilt als kaputte Datei'),
    ("    v, mehr = min(W.values(), key=lambda x: (not x['ganz'], x['seit']))", "    v, mehr = min(W.values(), key=lambda x: x['seit'])", 'VORGABE_FEHLT_V1: ein einzelnes Geraet verdeckt, dass der ganze Plan fehlt'),
    ("    if min(v['seit'] for v in W.values()) > plan and L.min_seit(plan) > S['treiber_plan_max_min'] and not any(", "    if False and not any(", 'VORGABE_FEHLT_V1: stirbt der Planer, melden sich zwei Regeln nacheinander'),
    ("        if geraet_niemand(g, L.jetzt) and not geraet_ruht(L, g):\n            i = js(", "        if geraet_niemand(g, L.jetzt):\n            i = js(", 'VORGABE_FEHLT_V1: der Merker von Niemand stellt laeuft im Not-Aus weiter'),
    ("if sp.get('alle_aus') or na.get('art') == T.NUR_ZEIGEN else", "if sp.get('alle_aus') else", 'NUR_ZEIGEN_V1: die Waermepumpe ruht nicht mit'),
    ("        if geraet_niemand(g, L.jetzt) and not geraet_ruht(L, g):   # NIEMAND", "        if geraet_niemand(g, L.jetzt):   # NIEMAND", 'VORGABE_FEHLT_V1: im Not-Aus noch ein Takt Niemand stellt'),
    ("    return r == 'alle' or r == 'not_aus' and g.get('stellweg') not in NICHT_IM_NOT_AUS", "    return bool(r)", 'VORGABE_FEHLT_V1: der Not-Aus verdeckt, dass niemand die Waermepumpe stellt'),
    ("    if min(v['seit'] for v in W.values()) > plan and L.min_seit(plan)", "    if L.min_seit(plan)", 'VORGABE_FEHLT_V1: seltener Plan, immer verworfen: nie eine Meldung'),
    ("        elif wp and (T.wp_anhalten_lesen(home) or {}).get('kaputt'):", "        elif wp and not r and (T.wp_anhalten_lesen(home) or {}).get('kaputt'):", 'VORGABE_FEHLT_V1: im Not-Aus bleibt die Waermepumpe ohne Meldung stehen'),
    # ABSICHT_GROSS_V1 (P1-B38)
    ("    if a.get('bytes', 0) >= ABSICHT_WARN_B or a.get('eng') or a.get('weg'):", "    if False:", 'ABSICHT_GROSS_V1: keine Warnung vor der Grenze'),
    ("    if weg:\n", "    if False:\n", 'ABSICHT_GROSS_V1: ein Geraet ohne Auftrag bleibt still'),
    ("'fehler': None if st.startswith('OK') else", "'fehler': None if True else", 'ABSICHT_GROSS_V1: eine nicht gebildete Absicht bleibt still'),
    ("or not str(a.get('plan_status') or '').startswith('OK') or ts(a.get('stand'), 0) <= 0", "or ts(a.get('stand'), 0) <= 0", 'ABSICHT_GROSS_V1: doppelt neben Kein Plan'),
    # LADEN_FEHLT_V1 (WAECHTER_V18)
    ("        return 'aus'\n    A = H.get", "        pass\n    A = H.get", 'V18: meldet auch, wo die App nur zusieht'),
    ("        if x == 'laedt':\n            okm", "        if x == 'nie':\n            okm", 'V18: Laden beendet die Meldung nicht'),
    ("if alt.get('soll') is True and 0 < L.jetzt - um", "if 0 < L.jetzt - um", 'V18: der erste Takt zaehlt schon'),
    ("grund if an else x", "x", 'V18: der Grund wechselt im Lauf der Meldung'),
    ("    if sch:\n", "    if 0:\n", 'V18: meldet, obwohl eine Schutzregel es anhaelt'),
    (" or ii(m.attributes.get('schreibfehler_folge') or 0, 0) > 0", "", 'V18: meldet neben byd_schreibt'),
    ("        if andere:   # dieser", "        if 0:   # dieser", 'V18: meldet, was eine andere Regel schon meldet'),
    ("return None if netz is not None and netz < lw / 2 <= (_eingang_w(L.z(L.n_opt('pv.w'))) or 0.0) else 'laedt'", "return 'laedt'", 'V18: die Sonne laedt, das gilt als Entwarnung'),
    ("oben = [soc, L.jetzt] if soc >= LADEN_FEHLT_OBEN_PCT else", "oben = [0.0, 0.0] if soc >= LADEN_FEHLT_OBEN_PCT else", 'V18: meldet jede Nacht an einer Obergrenze unter 75 %'),
    ("elif soc >= tief + LADEN_FEHLT_PUNKTE", "elif 0 and soc >= tief", 'V18: haengt nur die Leistung, meldet er'),
    ("LADEN_FEHLT_FREMD_PCT\n    if weg", "92.0\n    if weg", 'V18: meldet, wenn der Akku an seiner eigenen Obergrenze aufhoert'),
    ("        return None\n    if not frisch:", "        pass\n    if not frisch:", 'V18: haengende Messwerte gelten als nicht geladen'),
    ("            if still and any(k.startswith(andere[:40]) for k in R):", "            if 0:", 'V18: meldet nach, was eine andere Regel schon gemeldet hat'),
    ("            if still and any(k.startswith(andere[:40]) for k in R):", "            if still:", 'V18: ein einziger Takt der anderen Regel loescht das Gezaehlte'),
    ("(LADEN_FEHLT_OK_PAUSEN_MIN if pausen else LADEN_FEHLT_OK_MIN)", "LADEN_FEHLT_OK_MIN", 'V18: nach dem Zurueckspringen endet die Meldung nach kurzem Laden'),
    ("LADEN_FEHLT_OK_MIN) or not (an or pausen):", "LADEN_FEHLT_OK_MIN) or not an:", 'V18: kurzes Laden vergisst das Zurueckspringen'),
    ("    if weg == 'eigen':   # nur dort", "    if True:   # nur dort", 'V18: das Ladeziel macht auch ueber Home Assistant stumm'),
    ("return 'schutz' if any(y in x for x in sch for y in LADEN_FEHLT_KAPUTT) else (", "return None if 1 else (", 'V18: ein Schutz ohne Messwert gilt als gewollt'),
    ("'schatten': 'frei'", "'schatten': 'folgt'", 'V18: falscher Text ohne Freigabe'),
    ("x = 'springt' if len(pausen)", "x = 'springt' if 9 < len(pausen)", 'V18: ein zurueckspringender Akku bleibt stumm'),
    ("        return 'pause'\n", "        return 'folgt'\n", 'V18: meldet trotz Handvorrang'),
    ("return 'steht' if weg == 'evcc' else None", "return None", 'V18: ein toter Treiber ueber evcc bleibt stumm'),
    ("return None if weg == 'ha_profil' and st.startswith('FEHLER') else 'nein'", "return 'nein'", 'V18: zwei Meldungen fuer einen FEHLER am Geraetekanal'),
    ("for r in ('wp.sg4', 'auto.laedt')", "for r in ()", 'V18: meldet, waehrend Waermepumpe oder Auto das Laden sperren'),
    ("return w if z.get('wort') == 'laden' and w is not None and w > 0 else None", "return w or 3000.0", 'V18: jede Zeile gilt als Laden'),
    ("        if lf_ is not None:\n            st_[LADEN_FEHLT_MERKER] = lf_\n", "", 'V18: der Merker fehlt im Stand'),
    ("    return sorted(W)[1]\n", "    return sorted(W)[len(W) // 2]\n", 'RAUM_FEHLT_V1: die Mitte der Tage (Wochenende meldet)'),
    ("    return sorted(W)[1]\n", "    return sorted(W)[0]\n", 'RAUM_FEHLT_V1: der kuehlste Tag gilt als ueblich'),
    ("    if STEHT_SELBST and _fremd(L):   # ohne", "    if False:   # ohne", 'STEHT_SELBST_V1: eine satte Waermepumpe haengt'),
    ("    if STEHT_SELBST and _fremd(L):   # ohne", "    if STEHT_SELBST:   # ohne", 'STEHT_SELBST_V1: der alte Satz fehlt am eigenen Rechner'),
    ("g.get('sperre_steht') is (not frei) and", "g.get('sperre_steht') is True and", 'STEHT_SELBST_V1: meldet nie'),
    ("not (frei or ja(a.get('wp_netz')))", "not ja(a.get('wp_netz'))", 'STEHT_SELBST_V1: schweigt, wenn der Plan kein Netz nimmt'),
    ("if kuehl == 'raum' else None", "if kuehl else None", 'STEHT_SELBST_V1: meldet auch ein Haus, das so warm ist wie sonst'),
    ("    if frei:\n        return 'heizt'\n", "", 'STEHT_SELBST_V1: geht aus, sobald der Raum etwas waermer wird'),
    (">= STEHT_SELBST_KUEHL_MIN", "> STEHT_SELBST_KUEHL_MIN", 'STEHT_SELBST_V1: Schwelle der kuehlen Zeit ausgeschlossen'),
    ("(L.jetzt - kab) / 60 >= STEHT_SELBST_KUEHL_MIN", "True", 'STEHT_SELBST_V1: einmal lueften meldet'),
    ("for x in ('FEHLER', 'FREMD'))", "for x in ('FEHLER',))", 'STEHT_SELBST_V1: eine andere Regel stellt sie, die App sagt, sie halte sie nicht an'),
    ("for x in ('FEHLER', 'FREMD'))", "for x in ('FREMD',))", 'STEHT_SELBST_V1: die Griffe sind nicht lesbar, die App sagt, sie halte sie nicht an'),
    ("g.get('sperre_steht') is False and g.get('am_geraet_aus') is None and", "g.get('sperre_steht') is False and", 'STEHT_SELBST_V1: meldet, obwohl sie jemand ausgeschaltet hat'),
    (" and g.get('geraet_aus_merk') is None):", "):", 'STEHT_SELBST_V1: meldet, obwohl sie jemand ausgeschaltet hat (nicht lesbar)'),
    ("and g.get('sperre_steht') is False and g", "and g", 'STEHT_SELBST_V1: zaehlt die Zeit mit, in der die App sie anhielt'),
    ("else max(aus_ab, fl(alt, L.jetzt))", "else aus_ab", 'STEHT_SELBST_V1: gleich nach der Sperre gilt sie als kaputt'),
    ("(L.jetzt - sab) / 60 > STEHT_SELBST_MIN else", "(L.jetzt - sab) / 60 >= STEHT_SELBST_MIN else", 'STEHT_SELBST_V1: Schwelle ausgeschlossen'),
    ("bool(kuehl) and alt.get('steht') is True or", "alt.get('steht') is True or", 'STEHT_SELBST_V1: bleibt bis in den Sommer stehen'),
    ("    if m.get('steht'):\n", "    if False:\n", 'STEHT_SELBST_V1: der falsche Satz'),
    ("if len(W) < WAERME_FEHLT_RAUM_TAGE[0] or", "if len(W) < 2 or", 'RAUM_FEHLT_V1: urteilt nach zwei Tagen'),
    (" or jetzt - fl(R.get('seit'), jetzt) >= WAERME_FEHLT_RAUM_STEHT_H * 3600 or", " or", 'RAUM_FEHLT_V1: ein haengender Fuehler meldet'),
    ("if x and t != o.strftime('%Y-%m-%d'):", "if x:", 'RAUM_FEHLT_V1: der heutige Tag zaehlt mit'),
    ("w[max(0, o.hour - 1):o.hour + 2]", "w", 'RAUM_FEHLT_V1: ohne Tageszeit'),
    ("round(ueblich - raum, 2) >= WAERME_FEHLT_RAUM_K:", "round(ueblich - raum, 2) > WAERME_FEHLT_RAUM_K:", 'RAUM_FEHLT_V1: Schwelle ausgeschlossen'),
    ("WAERME_FEHLT_RAUM_K = 1.0 ", "WAERME_FEHLT_RAUM_K = 0.9 ", 'RAUM_FEHLT_V1: Schwelle zu klein'),
    ("        return 'raum'\n    if frei", "        pass\n    if frei", 'RAUM_FEHLT_V1: die Regel fehlt'),
    ("kalt = kalt if alt.get('an') is True else ja == 'raum'", "kalt = ja == 'raum'", 'RAUM_FEHLT_V1: der Satz springt um, waehrend er gemeldet ist'),
    ("kalt = kalt if alt.get('an') is True else ja == 'raum'", "kalt = True", 'RAUM_FEHLT_V1: immer der Satz zum Raum'),
    ("    if m.get('kalt'):\n", "    if False:\n", 'RAUM_FEHLT_V1: der Satz zum Raum fehlt'),
    ("m.get('steht')) or (L.extra.get('sperre_lage') or {}).get('ruht') == 'alle':", "m.get('steht')):", 'NUR_ZEIGEN_V1: meldet weiter, obwohl die App nichts mehr stellt'),
    ("m.get('steht')) or (L.extra.get('sperre_lage') or {}).get('ruht') == 'alle':", "m.get('steht')) or (L.extra.get('sperre_lage') or {}).get('ruht'):", 'NUR_ZEIGEN_V1: schweigt auch, wo die App die Waermepumpe noch anhaelt'),
    ("        return dict(alt, tage=tage, fort=", "        return dict(tage={}, fort=", 'RAUM_FEHLT_V1: ein toter Fuehler vergisst alles'),
    ("if von <= js(t) <= heute and", "if js(t) <= heute and", 'RAUM_FEHLT_V1: der Merker waechst ohne Ende, Altes gilt weiter'),
    ("if von <= js(t) <= heute and", "if von <= js(t) and", 'RAUM_FEHLT_V1: Tage aus der Zukunft gelten'),
    ("W.append(min(x))", "W.append(sorted(x)[len(x) // 2])", 'RAUM_FEHLT_V1: beim Aufheizen am Morgen zaehlt die Stunde danach'),
    ("raum < WAERME_FEHLT_RAUM_C and", "", 'RAUM_FEHLT_V1: meldet auch bei 20 C und mehr'),
    ("raum < WAERME_FEHLT_RAUM_C and", "raum <= WAERME_FEHLT_RAUM_C and", 'RAUM_FEHLT_V1: 20,0 C gilt als kalt'),
    ("    if fort or raum is None:\n", "    if raum is None:\n", 'RAUM_FEHLT_V1: der kuehle Urlaub wird ueblich'),
    (" or jetzt - fl(R.get('fort'), 0.0) < WAERME_FEHLT_RAUM_FORT_H * 3600:", ":", 'RAUM_FEHLT_V1: meldet beim Aufheizen nach dem Urlaub'),
    (" and u.get('absenken_ab') is None", "", 'RAUM_FEHLT_V1: schweigt schon ab dem Eintragen des Urlaubs'),
    (" or _abgesenkt(a):", ":", 'RAUM_FEHLT_V1: meldet im Urlaub'),
    ("if alt.get('wert') == raum else jetzt}", "if False else jetzt}", 'RAUM_FEHLT_V1: merkt nicht, seit wann der Wert steht'),
    ("a.get('solar_fremd') is True and _solar", "a.get('solar_fremd') is True or _solar", 'SOLAR_FORM_V1: meldet auch, wo der Plan die Prognose anders bekommt'),
    ("a.get('solar_fremd') is True and _solar", "False and _solar", 'SOLAR_FORM_V1: die unbekannte Form bleibt stumm'),
    ("    if L.n_opt('pv.prognose_kurve') is not None:\n", "    if False:\n", 'SOLAR_FORM_V1: meldet neben einer anderen gewaehlten Prognose'),
    (".startswith('energy/')", ".startswith('nie')", 'SOLAR_FORM_V1: meldet, obwohl das Energie-Dashboard die Prognose liefert'),
    ("    except Exception:   # noqa: BLE001 -- noch kein Plan\n        return True\n", "    except Exception:   # noqa: BLE001 -- noch kein Plan\n        return False\n", 'SOLAR_FORM_V1: ohne Plan stumm'),
    ("    if not x.get('solar_fremd') or (L.jetzt - ts(x.get('stand'), 0)) / 60 > S['evcc_max_min']:", "    if not x.get('solar_fremd'):", 'SOLAR_FORM_V1: ein alter Stand meldet weiter'),
    ("        ex_['evcc_abgleich'] = ea_ ", "        pass ", 'EVCC_ABGLEICH_V1: der Lauf reicht den Vergleich nicht weiter'),
    (" and x.get('mensch') is None}", "}", 'EVCC_ABGLEICH_V1: deine Preisgrenze zaehlt nicht mehr, sobald die App eine setzt'),
    ("    return any(str(n) not in unser for n in a['preisgrenze_lp'])", "    return True", 'EVCC_ABGLEICH_V1: die Grenze der App gilt als deine'),
    ("                Z.setdefault(z['entity_id'], z)", "                pass", 'EVCC_ABGLEICH_V1: der Waechter der App findet den Vergleich nicht'),
    ("    if ea_ and (jetzt - ts(ea_['stand'], 0)) / 60 <= S['evcc_max_min']:", "    if ea_:", 'EVCC_ABGLEICH_V1: ein alter Vergleich bleibt in der Datei'),
    ("in ('eigen', 'ha_profil') and scharf_eintrag(home, 'hausakku')", "in ('eigen', 'ha_profil')", 'EVCC_ABGLEICH_V1: meldet, bevor die App schaltet'),
    ("wer('hausakku') in ('eigen', 'ha_profil') and", "wer('hausakku') in ('eigen', 'ha_profil', 'evcc') and", 'EVCC_ABGLEICH_V1: meldet doppelt, was der Treiber sagt'),
    ("if q in ('heute', 'morgen')})", "})", 'EVCC_ABGLEICH_V1: vergleicht mit geschaetzten Preisen'),
    ("        if not -300 <= L.jetzt - ts(d.get('stand'), 0) <= 3600:\n            return out\n", "", 'EVCC_ABGLEICH_V1: ein alter Plan zaehlt'),
    ("os.path.join(ord_, max(x for x", "os.path.join(ord_, min(x for x", 'EVCC_ABGLEICH_V1: der aelteste Plan'),
    ("    if isinstance(h, dict) or not x:\n        return h, pm\n", "    if not x:\n        return h, pm\n", 'EVCC_ABGLEICH_V1: der Rechner geht nicht mehr vor'),
    ("    if x.get('preisgrenze'):   #", "    if True:   #", 'EVCC_ABGLEICH_V1: meldet die Hoehe auch ohne Preisgrenze'),
    ("if not (x.get('auto') and v.get('art'))", "if not v.get('art')", 'EVCC_ABGLEICH_V1: auch wo evcc nicht laedt'),
    (" or 'Optimierer' in hut)", ")", 'EVCC_ABGLEICH_V1: die Entladesperre verdeckt den Optimierer'),
    ("'raum': raum, 'kalt': kalt, 'steht_ab': sab, 'kuehl_ab': kab, 'steht': steht}\n    L._c", "'kalt': kalt}\n    L._c", 'RAUM_FEHLT_V1: der Merker fehlt'),
]


def mutanten():   # GERAET_ZEUGE_V1
    import shutil
    import subprocess
    src = open(os.path.abspath(__file__), encoding='ascii').read()
    kopf = src[:src.index('MUTANTEN = [')]
    wurzel = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    from concurrent.futures import ThreadPoolExecutor

    def einer(m):
        alt, neu, was = m
        if kopf.count(alt) != 1:
            return None, was
        td = tempfile.mkdtemp(prefix='mut_waechter_')
        try:
            for o_ in ('motor', 'basis'):
                shutil.copytree(os.path.join(wurzel, o_), os.path.join(td, o_), ignore=shutil.ignore_patterns('__pycache__', 'lauf', 'pruef'))
            with open(os.path.join(td, 'motor', 'waechter.py'), 'w', encoding='ascii') as f:
                f.write(src.replace(alt, neu, 1))
            r = subprocess.run([sys.executable, '-B', os.path.join(td, 'motor', 'waechter.py'), '--selbsttest'], capture_output=True, text=True, timeout=600)
        finally:
            shutil.rmtree(td, ignore_errors=True)
        return r.returncode != 0, was
    rot = leben = 0
    with ThreadPoolExecutor(max(1, int(os.environ.get('ES_MUT_N') or min(4, os.cpu_count() or 1)))) as pool:   # ES_MUT_N wie mutanten_lauf.py
        for b, was in pool.map(einer, MUTANTEN):
            print('  FEHL Mutant nicht eindeutig: %s' % was if b is None else '  %s %s' % ('rot ' if b else 'LEBT', was))
            rot, leben = rot + bool(b), leben + (not b)
    print('MUTANTEN %s: %d rot / %d leben' % (VERSION, rot, leben))
    return 0 if leben == 0 else 1


# ---- Selbsttest: feste Lagen je Regel (an/aus/nicht pruefbar), feste Uhr, Ortszeit Europe/Berlin ----
# Eine Lage ist BASIS (alles gesund: jede Regel schweigt) plus Aenderungen je Fall. Eingaenge als Verweise (Katalog- oder Tabellen-
# Schluessel, 'praefix+rest' fuer die Integrations-Praefixe), Zeiten relativ zur Uhr: {T-120} ISO-Zeit, {E+60} Sekunden (Zahl),
# {EI+60} Sekunden als Text (ganzzahlig), {H-600} HH:MM, {D} / {D-1} Datum, {DEL} Attribut entfernen. Das Gate ein/claude/
# waechter_motor_gate.py stellt dieselben Lagen mit den echten Namen des Standorts und vergleicht je Regel mit dem YAML.
SELBST_UHR = '2026-11-10T11:35:00+01:00'
DEL = '{DEL}'

BASIS = {
    'wp.sg_zustand': {'s': '2', 'lc': 3600}, 'wp.sg4': {'s': 'off', 'lc': 3600}, 'wp.verdichter': {'s': 'off', 'lc': 3600},
    'automation_wp_steuerung': {'s': 'on'}, 'automation_wp_heartbeat': {'s': 'on', 'a': {'last_triggered': '{T-300}'}},
    'pv.faktor_7t': {'s': '0.9', 'a': {'status': 'ok', 'stand': '{T-60}'}},
    'pv.prognose_rest_kwh': {'s': '10.0'}, 'pv_rest_real': {'s': '9.0'}, 'pv.prognose_morgen_kwh': {'s': '20.0'}, 'pv_morgen_real': {'s': '18.0'},
    'pv.zaehler_tag[0]': {'s': '5.0'}, 'pv.zaehler_tag[1]': {'s': '5.0'}, 'pv.zaehler_tag[2]': {'s': '5.0'},
    'pv.heute_kwh': {'s': '15.0', 'a': {'unit_of_measurement': 'kWh'}},
    'sonne': {'s': 'above_horizon', 'a': {'elevation': 20}}, 'pv_leistung_solarnet': {'s': '2000'},
    'wr_ausfall': {'s': 'off'}, 'pv_prognose_ausfall': {'s': 'off'},
    'byd_pool': {'s': 'ok', 'a': {'lauf': '{T-300}'}}, 'deckel_grund': {'s': 'ok', 'a': {'lauf': '{T-300}'}},
    'ecoflow_ziel_modus': {'s': 'ok', 'a': {'lauf': '{T-300}', 'schreibfehler_folge': 0}},
    'aus.zeitreihe_plan_48h': {'s': 'ok', 'a': {'publiziert_um': '{T-300}', 'kennlinie_status': 'OK', 'engpass_70': 1, 'engpass_80': 1, 'engpass_90': 1,
                                                'engpass_100': 1, 'netz_70': 1, 'netz_80': 1, 'netz_90': 1, 'netz_100': 1, 'wp_rang_status': 'OK',
                                                'wp_rang_tag': '{D}', 'wp_rang': [1, 2], 'last_quelle': 'OK: gemessen'}},
    'aus.zeitstrahl': {'s': 'ok', 'a': {'stand': '{T-300}'}},
    'aus.verteiler': {'s': 'OK', 'lu': 300, 'a': {'status': 'OK', 'z4b_status': 'OK', 'delta2_status': 'OK', 'stand': '{T-300}', 'auto_frei': {'auto_fehler': 'OK'}}},
    'wp.aufnahme_w': {'s': '0', 'a': {'quelle': 'Messung', 'stand': '{T-60}'}}, 'wp.bedarf_heute_kwh': {'s': '30'},
    'zaehler.wp_stopp_hart': {'s': '0'}, 'zaehler.wp_stopp_weich': {'s': '0'}, 'counter_stopp_heartbeat': {'s': '0'},
    'pv.prognose_morgen_daecher_kwh[0]': {'s': '5.0'}, 'pv.prognose_morgen_daecher_kwh[1]': {'s': '5.0'}, 'pv.prognose_morgen_daecher_kwh[2]': {'s': '5.0'},
    'wp_pth_kw': {'s': '6.5'}, 'isg_sole': {'s': '5.0'}, 'isg_vorlauf': {'s': '30.0'}, 'isg_volumenstrom': {'s': '1.0'}, 'wp_thermisch_live': {'s': '0'},
    'aussen_quellen': {'s': '2'}, 'regler.pv_guete_p25': {'s': '0.8'},
    'regler.wp_bedarf_gerade_a': {'s': '100'}, 'regler.wp_bedarf_gerade_b': {'s': '5'}, 'regler.wp_heizgrenze': {'s': '15'},
    'tagesbedarf_dyn': {'s': '10', 'a': {'stand': '{T-3600}', 'fehler': 'OK'}},
    'd2.status': {'s': 'online', 'lc': 3600}, 'd2.soc': {'s': '50'}, 'd2.modus': {'s': 'storage'}, 'd2.ladegrenze': {'s': '80'},
    'luefter_politik': {'s': '0.5', 'a': {'urteil': 'aus | kein Bedarf', 'version': 'LUEFTER_POLITIK_V3'}},
    'luefter_tor': {'s': '999', 'a': {'sperre': 'false', 'urteil': 'frei', 'version': 'LUEFTER_TOR_V2'}},
    'luefter_kreisfolge': {'s': '0', 'a': {'kreis_roh': 'an', 'deckel': 15, 'version': 'LUEFTER_KREISFOLGE_V1'}},
    'luefter_ueberschuss': {'s': '0', 'a': {'version': 'LUEFTER_UEBERSCHUSS_V1'}},
    'luefter_aktor': {'s': 'off'}, 'luefter_automat': {'s': 'on'}, 'luefter_kreis_max': {'s': '15'},
    'anlauf': {'s': 'an', 'lc': 7200},
    'kreis_ng': {'s': '5', 'a': {'stand': '{T-60}', 'fehler': 'OK', 'abweichung': '', 'pumpe_unbekannt': False, 'pumpe_roh': 'aus'}},
    'kreis_haus': {'s': '5', 'a': {'stand': '{T-60}', 'fehler': 'OK', 'pumpe_unbekannt': False, 'pumpe_roh': 'aus'}},
    'haus_mittel': {'s': '21.0'}, 'haus_min': {'s': '20.5'}, 'haus_max': {'s': '21.5'},
    'aus.deckel_zeuge': {'s': '{T-300} | OK | Zeuge'}, 'aus.deckel_rc1_heute': {'s': '0'}, 'aus.deckel_rc2_heute': {'s': '0'},
    'kpi_holz': {'s': 'nein'}, 'kpi_waerme_signal': {'s': '1'}, 'kpi_morgen': {'s': '2'}, 'kpi_autarkie': {'s': '80'}, 'kpi_solar': {'s': '30'},
    'akku.deckel_effektiv': {'s': '80'},
    'aus.byd_manager_modus': {'s': 'scharf', 'a': {'auto_deckel_betrieb': 'scharf', 'regler_betrieb': 'scharf', 'schreibfehler_folge': 0, 'verteiler_betrieb': 'scharf'}},
    'akku.floor_wp': {'s': '30', 'lc': 3600, 'a': {'version': 'FLOOR_WP_V2', 'quelle': 'Plan'}},
    'heizstab.w': {'s': '0'}, 'host_disk_free': {'s': '20'},
    'aus.platte_frei': {'s': '13', 'a': {'publiziert_um': '{T-120}', 'influx_status': 'OK', 'influx_alter_min': 1, 'sg4_status': 'OK', 'sg4_auto_off_s': 1200,
                                         'puls_status': 'OK', 'puls': {}, 'freigaben_status': 'OK: 13 Freigaben da', 'rollen_status': 'OK', 'treiber_status': 'OK',
                                         'sperre': {'not_aus_seit': None, 'aus': {}, 'absturz': [], 'selbsttest': []}}},
    'starts_echt': {'s': '1', 'a': {'tag': '{D}'}}, 'starts_heute': {'s': '1'},
    'wp_manager_aktiv': {'s': 'on'}, 'wp_netzbezug_dauer': {'s': 'off'}, 'isg_soll_abweichung': {'s': 'off', 'a': {'abweichung': ''}},
    'wp_netzbezug_leistung': {'s': '0'}, 'luefter_automatik': {'s': 'on'},   # WAECHTER_V3 (Gruppe B)
    'wp_letzter_verdichterlauf': {'s': '150.0', 'a': {'start': '{T-20000}', 'ende': '{T-11000}', 'sg4_an': True}},
    'wp_letzte_sitzung': {'s': '170.0', 'a': {'start': '{T-20600}', 'ende': '{T-10400}'}},
    'regler.holz_aus_bis': {'s': 'x', 'a': {'timestamp': 0}}, 'regler.urlaub_bis': {'s': 'x', 'a': {'timestamp': 0}}, 'regler.urlaub_ab': {'s': 'x', 'a': {'timestamp': 0}},
    'regler.urlaub_auslauf_h': {'s': '6'}, 'regler.urlaub_notgrenze_c': {'s': '14'}, 'regler.urlaub_vorheizen': {'s': 'off'}, 'regler.urlaub_vorheizen_bis': {'s': ''},
    'haus.eg_c': {'s': '20.0'}, 'ng_temp_werkstatt': {'s': '15'}, 'ng_temp_garage': {'s': '15'}, 'ng_temp_raum3': {'s': '15'},
    'regler.heizkurve_haus_wunsch': {'s': '0', 'lc': 3600}, 'hk.schieber_stellwert': {'s': '0', 'lc': 3600},
    'netz.w': {'s': '100', 'lu': 30}, 'eta_praefix+a': {'s': '50'}, 'isg_praefix+a': {'s': '50'},
    'aus.waermeplan_48h': {'s': 'ok', 'a': {'publiziert_um': '{T-300}', 'wetter_quelle': 'Dienst', 'wetter_stand': '{T-300}'}},
    'ha_fehler': {'s': '0', 'a': {'tag': '{D}', 'letzter': ''}}, 'motor_schweigt': {'s': 'off'},
}

U_AN = {'regler.urlaub_bis': {'a': {'timestamp': '{E+86400}'}}, 'regler.urlaub_ab': {'a': {'timestamp': '{E-3600}'}}}   # Urlaub laeuft (ab vorbei)


def _u(**k):
    return dict(U_AN, **k)


def _job(tab, kl):
    return [j for j, k in tab['listen']['puls_jobs'] if k == kl][0]


def _pl(**a):
    return {'aus.platte_frei': {'a': a}}


def _EA(x=None, **p):   # EVCC_ABGLEICH_V1
    return {'_extra': {'evcc_abgleich': dict({'stand': '{T-60}', 'auto': True, 'preisgrenze': True, 'preis': dict({'evcc_ct': 15.1, 'app_ct': 29.3, 'mehr_ct': 4.2}, **p)}, **(x or {}))}}


def _sp(**s):
    return {'aus.platte_frei': {'a': {'sperre': dict({'not_aus_seit': None, 'aus': {}, 'absturz': [], 'selbsttest': []}, **s)}}}


# (Regel, Fall, Aenderungen oder Funktion(Tabelle) -> Aenderungen, Erwartung: [Textanfaenge] genau so viele, oder 'np')

_LS_K = '.'.join(('switch', 'test_lader'))   # WAECHTER_V10: der Kontakt der Faelle (der Code traegt keinen Entity-Namen)


def LS_FALL(gern, kontakt, lc, ab, davor=None, scharf=True, not_aus=False, ablauf=600, bis=300):   # WAECHTER_V10: ein Fall der Regel speicher_ladeschalter
    """gern True: Zeile gern [T+ab, T+bis) (davor: eine gern-Zeile [T+davor, T+ab)); False: Zeile aus [T+ab, T+300); None: keine Absicht."""
    z = []
    if davor is not None:
        z.append({'ab': '{T%+d}' % davor, 'bis': '{T%+d}' % ab, 'wort': 'gern'})
    if gern is not None:
        z.append({'ab': '{T%+d}' % ab, 'bis': '{T%+d}' % bis, 'wort': 'gern' if gern else 'aus'})
    return {'_extra': {'geraete': [{'id': 'lader', 'name': 'Lader', 'stellweg': 'ding_lader', 'scharf': scharf,
                                     'ladeschalter': {'kontakt': _LS_K, 'ablauf_s': ablauf, 'speicher': 'zusatzakku'}}],
                       'absicht_stellwege': None if gern is None else {'ding_lader': {'status': 'OK', 'zeilen': z}}, 'not_aus': not_aus},
            '_roh': {_LS_K: {'s': kontakt, 'lc': lc}}}


FAELLE = [
    ('sg_ready', 'sg 5', {'wp.sg_zustand': {'s': '5'}}, ['WP-Leseseite tot: sg_ready = 5']),
    ('sg_ready', 'sg fehlt', {'wp.sg_zustand': None}, ['WP-Leseseite tot: sg_ready = unknown']),
    ('sg_ready', 'sg 4 gilt', {'wp.sg_zustand': {'s': '4'}, 'wp.sg4': {'s': 'on'}}, []),
    ('sg4_schalter', 'Schalter unlesbar', {'wp.sg4': {'s': 'unavailable'}}, ['SG4-Schalter nicht lesbar: unavailable']),
    ('sg4_schalter', 'Abweichung 179 s', {'wp.sg4': {'s': 'on', 'lc': 179}}, []),
    ('sg4_schalter', 'Abweichung 180 s', {'wp.sg4': {'s': 'on', 'lc': 180}}, ['SG4-Schalter on, ISG meldet 2']),
    ('sg4_schalter', 'ISG juenger', {'wp.sg4': {'s': 'on', 'lc': 3600}, 'wp.sg_zustand': {'lc': 100}}, []),
    ('sg4_schalter', 'aus bei 4', {'wp.sg4': {'s': 'off', 'lc': 600}, 'wp.sg_zustand': {'s': '4', 'lc': 600}}, ['SG4-Schalter off, ISG meldet 4']),
    ('sg4_schalter', 'an bei 4', {'wp.sg4': {'s': 'on', 'lc': 600}, 'wp.sg_zustand': {'s': '4', 'lc': 600}}, []),
    ('sg4_schalter', 'ISG tot', {'wp.sg4': {'s': 'on', 'lc': 600}, 'wp.sg_zustand': {'s': 'unknown'}}, []),
    ('wp_automationen', 'Steuerung aus', {'automation_wp_steuerung': {'s': 'off'}}, ['{o:automation_wp_steuerung} nicht an: off']),
    ('wp_automationen', 'Heartbeat fehlt', {'automation_wp_heartbeat': None}, ['{o:automation_wp_heartbeat} nicht an: unknown']),
    ('heartbeat', '15 min', {'automation_wp_heartbeat': {'a': {'last_triggered': '{T-900}'}}}, []),
    ('heartbeat', '16 min', {'automation_wp_heartbeat': {'a': {'last_triggered': '{T-960}'}}}, ['Heartbeat 2.0 still seit 16 min']),
    ('heartbeat', 'nie', {'automation_wp_heartbeat': {'a': {'last_triggered': DEL}}}, ['Heartbeat 2.0: noch nie gelaufen']),
    ('faktor', 'tot', {'pv.faktor_7t': {'s': 'unavailable'}}, ['Faktor-Sensor tot (unavailable) -> Konsumenten rechnen 0,85']),
    ('faktor', 'negativ', {'pv.faktor_7t': {'s': '-0.5'}}, ['Faktor-Sensor tot (-0.5)']),
    ('faktor', 'null gilt', {'pv.faktor_7t': {'s': '0'}}, []),
    ('faktor', 'ohne status', {'pv.faktor_7t': {'a': {'status': DEL}}}, ['Faktor: kein status-Attribut']),
    ('faktor', 'status FEHLER', {'pv.faktor_7t': {'a': {'status': 'FEHLER x'}}}, ['Faktor: FEHLER x']),
    ('faktor', 'ohne stand', {'pv.faktor_7t': {'a': {'stand': DEL}}}, ['Faktor: kein stand-Attribut']),
    ('faktor', 'stand 15 min', {'pv.faktor_7t': {'a': {'stand': '{T-900}'}}}, []),
    ('faktor', 'stand 16 min', {'pv.faktor_7t': {'a': {'stand': '{T-960}'}}}, ['Faktor-Sensor eingefroren seit 16 min']),
    ('nenner', 'Nenner heute tot', {'pv.prognose_rest_kwh': {'s': 'unknown'}}, ['Nenner heute tot: unknown']),
    ('nenner', 'Nenner morgen tot', {'pv.prognose_morgen_kwh': {'s': 'none'}}, ['Nenner morgen tot: none']),
    ('nenner', 'real tot', {'pv_rest_real': {'s': 'unavailable'}}, ['{o:pv_rest_real} tot: unavailable']),
    ('nenner', 'real weicht ab', {'pv_rest_real': {'s': '9.03'}}, ['{o:pv_rest_real} = 9.03, soll 9.0 (Nenner x 0.9)']),
    ('nenner', 'real knapp gleich', {'pv_rest_real': {'s': '9.01'}}, []),
    ('nenner', 'Faktor gedeckelt', {'pv.faktor_7t': {'s': '2.0'}}, ['{o:pv_rest_real} = 9.0, soll 14.0 (Nenner x 1.4)', '{o:pv_morgen_real} = 18.0, soll 28.0']),
    ('nenner', 'Faktor tot', {'pv.faktor_7t': {'s': 'unavailable'}}, ['{o:pv_rest_real} = 9.0, soll 8.5 (Nenner x 0.85)', '{o:pv_morgen_real} = 18.0, soll 17.0']),
    ('pv_zaehler', 'Dach A tot bei Sonne', {'pv.zaehler_tag[0]': {'s': 'unavailable'}}, ['{l:pv_zaehler:0} tot: unavailable']),
    ('pv_zaehler', 'Dach A tot, Sonne 3 Grad', {'pv.zaehler_tag[0]': {'s': 'unavailable'}, 'sonne': {'a': {'elevation': 3}}}, []),
    ('pv_zaehler', 'Dach A tot, Sonne 4 Grad', {'pv.zaehler_tag[0]': {'s': 'unavailable'}, 'sonne': {'a': {'elevation': 4}}}, ['{l:pv_zaehler:0} tot']),
    ('pv_zaehler', 'Dach A tot, 300 W', {'pv.zaehler_tag[0]': {'s': 'unavailable'}, 'pv_leistung_solarnet': {'s': '300'}}, []),
    ('pv_zaehler', 'Dach A tot, 301 W', {'pv.zaehler_tag[0]': {'s': 'unavailable'}, 'pv_leistung_solarnet': {'s': '301'}}, ['{l:pv_zaehler:0} tot']),
    ('pv_zaehler', 'Dach B tot nachts', {'pv.zaehler_tag[1]': {'s': 'unknown'}, 'sonne': {'a': {'elevation': -10}}}, ['{l:pv_zaehler:1} tot: unknown']),
    ('pv_zaehler', 'Tag tot', {'pv.heute_kwh': {'s': ''}}, ['{l:pv_zaehler:3} tot: ']),
    ('pv_zaehler', 'ohne Sonne-Entity', {'sonne': None, 'pv.zaehler_tag[2]': {'s': 'unknown'}}, []),
    ('fremde_waechter', 'WR an', {'wr_ausfall': {'s': 'on'}}, ['WR-Ausfall bei Sonne (wr_waechter)']),
    ('fremde_waechter', 'Prognose an', {'pv_prognose_ausfall': {'s': 'on'}}, ['PV-Prognose seit >12 h nicht live (pv_prognose_waechter)']),
    ('fremde_waechter', 'Prognose tot', {'pv_prognose_ausfall': {'s': 'unavailable'}}, ['Waechter {o:pv_prognose_ausfall} tot: unavailable']),
    ('fremde_waechter', 'WR fehlt', {'wr_ausfall': None}, ['Waechter {o:wr_ausfall} tot: unknown']),
    ('lxc_frische', '45 min', {'byd_pool': {'a': {'lauf': '{T-2700}'}}}, []),
    ('lxc_frische', '46 min', {'byd_pool': {'a': {'lauf': '{T-2760}'}}}, ['LXC {l:lxc:0} still seit 46 min']),
    ('lxc_frische', 'ohne Zeitstempel', {'byd_pool': {'a': {'lauf': DEL}}}, ['LXC {l:lxc:0}: kein Zeitstempel (ok)']),
    ('lxc_frische', 'ohne Hausakku', {'byd_pool': {'a': {'lauf': DEL}}, 'deckel_grund': None, 'aus.verteiler': {'a': {'z4b_status': 'OK: kein Hausakku'}}}, []),
    ('lxc_frische', 'ohne Akku-Manager', {'deckel_grund': {'a': {'lauf': '{T-9999}'}}, 'aus.verteiler': {'a': {'z4b_status': 'OK: kein Akku-Manager hier'}}}, []),
    ('lxc_frische', 'Hausakku-Status AUSFALL', {'deckel_grund': {'a': {'lauf': '{T-2760}'}}, 'aus.verteiler': {'a': {'z4b_status': 'AUSFALL: kein Hausakku'}}}, ['LXC {l:lxc:1} still seit 46 min']),
    ('lxc_frische', 'ohne Zusatzakku', {'ecoflow_ziel_modus': {'a': {'lauf': DEL}}, 'aus.verteiler': {'a': {'delta2_status': 'AUS: kein Zusatzakku'}}}, []),
    ('lxc_frische', 'Zusatzakku still', {'ecoflow_ziel_modus': {'a': {'lauf': DEL}}}, ['LXC {l:lxc:2}: kein Zeitstempel']),
    ('lxc_frische', 'Strahl still', {'aus.zeitstrahl': {'a': {'stand': '{T-2760}'}}}, ['LXC {l:lxc:4} still seit 46 min']),
    ('lxc_frische', 'Reihe fehlt', {'aus.zeitreihe_plan_48h': None}, ['LXC {l:lxc:3}: kein Zeitstempel (unknown)']),
    ('wp_aufnahme', 'ohne quelle', {'wp.aufnahme_w': {'a': {'quelle': DEL}}}, ['{o:wp.aufnahme_w}: kein quelle-Attribut (0)']),
    ('wp_aufnahme', 'AUSFALL', {'wp.aufnahme_w': {'a': {'quelle': ' AUSFALL: Shelly '}}}, ['{o:wp.aufnahme_w} AUSFALL: Shelly -> Grundlast rechnet WP = 0 W']),
    ('wp_aufnahme', 'ohne stand', {'wp.aufnahme_w': {'a': {'stand': DEL}}}, ['{o:wp.aufnahme_w}: kein stand-Attribut']),
    ('wp_aufnahme', '15 min', {'wp.aufnahme_w': {'a': {'stand': '{T-900}'}}}, []),
    ('wp_aufnahme', '16 min', {'wp.aufnahme_w': {'a': {'stand': '{T-960}'}}}, ['{o:wp.aufnahme_w} eingefroren seit 16 min']),
    ('wp_bedarf', 'unknown', {'wp.bedarf_heute_kwh': {'s': 'unknown'}}, ['{o:wp.bedarf_heute_kwh} unknown: Mittelwert 24h unlesbar']),
    ('wp_bedarf', 'leer', {'wp.bedarf_heute_kwh': {'s': ''}}, ['{o:wp.bedarf_heute_kwh} : Mittelwert']),
    ('wp_bedarf', 'null gilt', {'wp.bedarf_heute_kwh': {'s': '0'}}, []),
    ('stopp_zaehler', 'hart tot', {'zaehler.wp_stopp_hart': {'s': 'unavailable'}}, ['Stopp-Zaehler {o:zaehler.wp_stopp_hart} unlesbar: unavailable (Paket wp_stopp_zaehler.yaml?)']),
    ('stopp_zaehler', 'Heartbeat fehlt', {'counter_stopp_heartbeat': None}, ['Stopp-Zaehler {o:counter_stopp_heartbeat} unlesbar: unknown']),
    ('open_meteo', 'a unlesbar', {'pv.prognose_morgen_daecher_kwh[0]': {'s': 'unavailable'}}, ['Open-Meteo-Prognose unlesbar: morgen a/b/c = -1 / 5.0 / 5.0']),
    ('open_meteo', 'alle null', {'pv.prognose_morgen_daecher_kwh[0]': {'s': '0'}, 'pv.prognose_morgen_daecher_kwh[1]': {'s': '0'}, 'pv.prognose_morgen_daecher_kwh[2]': {'s': '0'}},
     ['Open-Meteo-Prognose eingefroren: morgen a+b+c = 0.0 kWh']),
    ('open_meteo', 'fast null', {'pv.prognose_morgen_daecher_kwh[0]': {'s': '0'}, 'pv.prognose_morgen_daecher_kwh[1]': {'s': '0'}, 'pv.prognose_morgen_daecher_kwh[2]': {'s': '0.1'}}, []),
    ('pth_soll', '6.6', {'wp_pth_kw': {'s': '6.6'}}, ['{o:wp_pth_kw} = 6.6, soll 6.5']),
    ('pth_soll', 'tot', {'wp_pth_kw': {'s': 'unavailable'}}, ['{o:wp_pth_kw} = unavailable, soll 6.5']),
    ('pth_soll', 'fast gleich', {'wp_pth_kw': {'s': '6.5005'}}, []),
    ('pth_soll', 'knapp daneben', {'wp_pth_kw': {'s': '6.5012'}}, ['{o:wp_pth_kw} = 6.5012, soll 6.5']),
    ('kennfeld', 'Sole tot', {'isg_sole': {'s': 'unavailable'}}, ['Kennfeld-Quelle Sole tot: unavailable -> COP und P_th still weg']),
    ('kennfeld', 'Volumenstrom fehlt', {'isg_volumenstrom': None}, ['Kennfeld-Quelle Volumenstrom tot: unknown']),
    ('kennfeld', 'P_th tot im Lauf', {'wp.verdichter': {'s': 'on'}, 'wp_thermisch_live': {'s': 'unavailable'}}, ['P_th tot bei laufendem Verdichter: unavailable']),
    ('kennfeld', 'P_th tot ohne Lauf', {'wp_thermisch_live': {'s': 'unavailable'}}, []),
    ('aussenfuehler', 'fehlt', {'aussen_quellen': None}, ['n-Sensor Aussenfuehler unlesbar: none -> die Zahl der Quellen ist blind']),
    ('aussenfuehler', 'unknown', {'aussen_quellen': {'s': 'unknown'}}, ['n-Sensor Aussenfuehler unlesbar: unknown']),
    ('aussenfuehler', 'null', {'aussen_quellen': {'s': '0'}}, ['KEIN Aussenfuehler lesbar (n = 0)']),
    ('aussenfuehler', 'eine 6 h', {'aussen_quellen': {'s': '1', 'lc': 21600}}, []),
    ('aussenfuehler', 'eine 6,1 h', {'aussen_quellen': {'s': '1', 'lc': 21960}}, ['nur 1 von 2 Aussenfuehlern ETA/ISG, seit 6.1 h']),
    ('aussenfuehler', 'zwei', {'aussen_quellen': {'s': '2', 'lc': 99999}}, []),
    ('pv_guete', '0.5 gilt', {'regler.pv_guete_p25': {'s': '0.5'}}, []),
    ('pv_guete', '0.49', {'regler.pv_guete_p25': {'s': '0.49'}}, ['{o:regler.pv_guete_p25} = 0.49 (ausserhalb 0,5..1,2)']),
    ('pv_guete', '1.2 gilt', {'regler.pv_guete_p25': {'s': '1.2'}}, []),
    ('pv_guete', '1.21', {'regler.pv_guete_p25': {'s': '1.21'}}, ['{o:regler.pv_guete_p25} = 1.21']),
    ('pv_guete', 'tot', {'regler.pv_guete_p25': {'s': 'unknown'}}, ['{o:regler.pv_guete_p25} = unknown']),
    ('b2_quelle', 'a 50 gilt', {'regler.wp_bedarf_gerade_a': {'s': '50'}}, []),
    ('b2_quelle', 'a 49.9', {'regler.wp_bedarf_gerade_a': {'s': '49.9'}}, ['{o:regler.wp_bedarf_gerade_a} = 49.9 (unlesbar oder ausserhalb 50..200)']),
    ('b2_quelle', 'a 200.1', {'regler.wp_bedarf_gerade_a': {'s': '200.1'}}, ['{o:regler.wp_bedarf_gerade_a} = 200.1']),
    ('b2_quelle', 'b 12 gilt', {'regler.wp_bedarf_gerade_b': {'s': '12'}}, []),
    ('b2_quelle', 'b 1.9', {'regler.wp_bedarf_gerade_b': {'s': '1.9'}}, ['{o:regler.wp_bedarf_gerade_b} = 1.9 (unlesbar oder ausserhalb 2..12)']),
    ('b2_quelle', 'Heizgrenze 21', {'regler.wp_heizgrenze': {'s': '21'}}, ['{o:regler.wp_heizgrenze} = 21 (unlesbar oder ausserhalb 10..20)']),
    ('b2_quelle', 'a unlesbar', {'regler.wp_bedarf_gerade_a': {'s': 'inf'}}, ['{o:regler.wp_bedarf_gerade_a} = inf']),
    ('tagesbedarf', 'fehlt', {'tagesbedarf_dyn': None}, ['Tagesbedarf-Schatten FEHLT: {e:tagesbedarf_dyn} nicht in der Registry (Paket {o:tagesbedarf_dyn}.yaml?)']),
    ('tagesbedarf', 'ohne stand still', {'tagesbedarf_dyn': {'a': {'stand': DEL, 'fehler': 'FEHLT: x'}}}, []),
    ('tagesbedarf', '26 h', {'tagesbedarf_dyn': {'a': {'stand': '{T-93600}'}}}, []),
    ('tagesbedarf', '26,1 h', {'tagesbedarf_dyn': {'a': {'stand': '{T-93960}'}}}, ['Tagesbedarf-Schatten seit 26.1 h ohne Lauf']),
    ('tagesbedarf', 'ohne fehler', {'tagesbedarf_dyn': {'a': {'fehler': DEL}}}, ['Tagesbedarf-Schatten: Fehlerkanal None']),
    ('tagesbedarf', 'fehler FEHLT', {'tagesbedarf_dyn': {'a': {'fehler': 'FEHLT: Reihe'}}}, ['Tagesbedarf-Schatten: Fehlerkanal FEHLT: Reihe']),
    ('tagesbedarf', 'fehler leer', {'tagesbedarf_dyn': {'a': {'fehler': ''}}}, ['Tagesbedarf-Schatten: Fehlerkanal ']),
    # WAECHTER_V10 LADESCHALTER_KANAL_V1: der Ladeschalter (Geraet mit ziel.speicher) gegen die geltende Absicht und seinen Kontakt
    ('speicher_ladeschalter', 'geplant, aus seit 11 min', LS_FALL(gern=True, kontakt='off', lc=3600, ab=-660), ['Speicher-Nachladen geplant, Ladeschalter bleibt aus seit 11 min (Lader, ' + _LS_K + ')']),
    ('speicher_ladeschalter', 'geplant, aus erst seit 9 min (Zeilen 30 min)', LS_FALL(gern=True, kontakt='off', lc=3600, ab=-540, bis=1260), []),
    ('speicher_ladeschalter', 'geplant, kurze Zeile 8 min, aus seit 5 min (V11 KURZ)', LS_FALL(gern=True, kontakt='off', lc=3600, ab=-300, bis=180), ['Speicher-Nachladen geplant, Ladeschalter bleibt aus seit 5 min (Lader, ' + _LS_K + ')']),
    ('speicher_ladeschalter', 'geplant, kurze Zeile 8 min, aus seit 3 min', LS_FALL(gern=True, kontakt='off', lc=3600, ab=-180, bis=300), []),
    ('speicher_ladeschalter', 'geplant, Kontakt eben aus (last_changed 9 min)', LS_FALL(gern=True, kontakt='off', lc=540, ab=-1200), []),
    ('speicher_ladeschalter', 'geplant, gern-Zeilen zusammenhaengend (21 + 2 min)', LS_FALL(gern=True, kontakt='off', lc=3600, ab=-120, davor=-1260), ['Speicher-Nachladen geplant, Ladeschalter bleibt aus seit 21 min']),
    ('speicher_ladeschalter', 'geplant, nicht eingeschaltet', LS_FALL(gern=True, kontakt='off', lc=3600, ab=-900, scharf=False), []),
    ('speicher_ladeschalter', 'geplant, Not-Aus', LS_FALL(gern=True, kontakt='off', lc=3600, ab=-900, not_aus=True), []),
    ('speicher_ladeschalter', 'geplant und an', LS_FALL(gern=True, kontakt='on', lc=600, ab=-900), []),
    ('speicher_ladeschalter', 'an ohne Plan: Zeile aus seit 11 min (Ablauf 600 s)', LS_FALL(gern=False, kontakt='on', lc=3600, ab=-660), ['Speicher-Ladeschalter an ohne Plan seit 11 min (Lader, ' + _LS_K + '; Plan: aus)']),
    ('speicher_ladeschalter', 'an ohne Plan: Zeile aus seit 9 min', LS_FALL(gern=False, kontakt='on', lc=3600, ab=-540), []),
    ('speicher_ladeschalter', 'an, keine Absicht, an seit 6 min (Vorgabe 300 s)', LS_FALL(gern=None, kontakt='on', lc=360, ab=0, ablauf=None), ['Speicher-Ladeschalter an ohne Plan seit 6 min (Lader, ' + _LS_K + '; Plan: keine Zeile)']),
    ('speicher_ladeschalter', 'an, Not-Aus seit 11 min', LS_FALL(gern=True, kontakt='on', lc=660, ab=-900, not_aus=True), ['Speicher-Ladeschalter an ohne Plan seit 11 min (Lader, ' + _LS_K + '; Not-Aus)']),
    ('speicher_ladeschalter', 'Kontakt unlesbar', LS_FALL(gern=True, kontakt='unavailable', lc=3600, ab=-900), []),
    ('speicher_ladeschalter', 'ohne Ladeschalter', {}, []),
    ('legionellen', 'ueberfaellig', {'aus.verteiler': {'a': {'legionellen_offen': [{'name': 'Boiler', 'seit': '2026-11-08T10:00:00+01:00', 'grund': 'offen'}]}}}, ['Lauf gegen Legionellen ueberfaellig (Boiler) seit 08.11.: bisher ist nicht gemessen']),
    ('legionellen', 'nicht heiss genug, dazu ein zweiter', {'aus.verteiler': {'a': {'legionellen_offen': [{'name': 'Bad', 'seit': '2026-11-12T10:00:00+01:00', 'grund': 'kalt'}, {'name': 'Keller', 'seit': '2026-11-08T10:00:00+01:00', 'grund': 'offen'}]}}},
     ['Lauf gegen Legionellen ohne Erfolg (Bad): ', 'Lauf gegen Legionellen ueberfaellig (Keller) seit 08.11.']),
    ('legionellen', 'still: keiner offen', {'aus.verteiler': {'a': {'status': 'OK'}}}, []),
    ('legionellen', 'still: kaputtes Attribut', {'aus.verteiler': {'a': {'legionellen_offen': ['x', {'name': 'Bad'}]}}}, []),
    ('speicher_nachladen', 'wirkt nicht (Zusatzakku)', {'aus.verteiler': {'a': {'delta2_status': 'OK . Reserve 30 % . Schutz 20 % (Nachladen wirkt nicht (Kabel/Stecker?))'}}},
     ['Speicher-Nachladen wirkt nicht (Zusatzakku): der Ladeschalter ist an']),
    ('speicher_nachladen', 'wirkt nicht (ohne Platz)', {'aus.verteiler': {'a': {'lieferplan_schutz': 'Zusatzakku garage: Schutz 20 % (Nachladen wirkt nicht (Kabel/Stecker?))'}}},
     ['Speicher-Nachladen wirkt nicht (Speicher ohne Platz)']),
    ('speicher_nachladen', 'still: kein Ladeschalter', {'aus.verteiler': {'a': {'delta2_status': 'OK . Reserve 30 % . Schutz 20 % (Nachladen nicht moeglich: kein Ladeschalter)'}}}, []),
    ('speicher_nachladen', 'still: Nachladen geplant', {'aus.verteiler': {'a': {'delta2_status': 'OK . Reserve 30 % . Schutz 20 % (Nachladen 03:00 (0,09 kWh))'}}}, []),
    ('delta2', 'offline voll', {'d2.status': {'s': 'offline'}}, ['Delta 2 offline ({o:d2.status} = offline) -> ecoflow_ost_manager im Fail-safe storage']),
    ('delta2', 'offline leer 24 h', {'d2.status': {'s': 'offline', 'lc': 86400}, 'd2.soc': {'s': '20'}}, []),
    ('delta2', 'offline leer 24 h 1 min', {'d2.status': {'s': 'offline', 'lc': 86460}, 'd2.soc': {'s': '20'}}, ['Delta 2 seit 24 h leer und offline']),
    ('delta2', 'offline 21 %', {'d2.status': {'s': 'offline', 'lc': 60}, 'd2.soc': {'s': '21'}}, ['Delta 2 offline ({o:d2.status} = offline)']),
    ('delta2', 'offline 20 % kurz', {'d2.status': {'s': 'offline', 'lc': 60}, 'd2.soc': {'s': '20'}}, []),
    ('delta2', 'ON gross', {'d2.status': {'s': 'ON'}}, []),
    ('delta2', 'ohne Zusatzakku', {'d2.status': {'s': 'offline'}, 'aus.verteiler': {'a': {'delta2_status': 'AUS: kein Zusatzakku'}}}, []),
    ('delta2', 'Ladung unlesbar', {'d2.status': {'s': 'unavailable'}, 'd2.soc': {'s': 'unavailable'}}, ['Delta 2 offline ({o:d2.status} = unavailable)']),
    ('luefter_politik', 'ohne urteil', {'luefter_politik': {'a': {'urteil': DEL}}}, ['Luefter-Politik: Attribut urteil nicht lesbar']),
    ('luefter_politik', 'urteil FEHLER', {'luefter_politik': {'a': {'urteil': 'aus | FEHLER: x'}}}, ['Luefter-Politik: aus | FEHLER: x']),
    ('luefter_politik', '15 min', {'luefter_politik': {'lu': 900}}, []),
    ('luefter_politik', '16 min', {'luefter_politik': {'lu': 960}}, ['Luefter-Politik eingefroren seit 16 min (Grenze 15)']),
    ('luefter_politik', 'fremde Version', {'luefter_politik': {'a': {'version': 'X_V1'}}}, ['Luefter-Politik: fremde Version X_V1']),
    ('luefter_politik', 'fehlt', {'luefter_politik': None}, ['Luefter-Politik: Attribut urteil nicht lesbar', 'Luefter-Politik: Entity fehlt']),
    ('pv_wh', 'Anlauf 15 min', {'anlauf': {'lc': 900}, 'pv.heute_kwh': {'a': {'unit_of_measurement': 'Wh'}}}, []),
    ('pv_wh', 'Wh', {'anlauf': {'lc': 960}, 'pv.heute_kwh': {'a': {'unit_of_measurement': 'Wh'}}}, ['{o:pv.heute_kwh}: Einheit Wh statt kWh (Div. 139)']),
    ('pv_wh', 'ohne Einheit', {'pv.heute_kwh': {'a': {'unit_of_measurement': DEL}}}, ['{o:pv.heute_kwh}: keine Einheit']),
    ('pv_wh', '200 gilt', {'pv.heute_kwh': {'s': '200'}}, []),
    ('pv_wh', '200.5', {'pv.heute_kwh': {'s': '200.5'}}, ['{o:pv.heute_kwh} steht auf 200.5 -- ueber 200']),
    ('pv_wh', 'ohne Anlauf-Merker', {'anlauf': None, 'pv.heute_kwh': {'s': '5000'}}, ['{o:pv.heute_kwh} steht auf 5000.0']),
    ('deckel_zeuge', 'tot', {'aus.deckel_zeuge': {'s': 'unknown'}}, ['Deckel-Zeuge: {e:aus.deckel_zeuge} leer oder tot']),
    ('deckel_zeuge', '45 min', {'aus.deckel_zeuge': {'s': '{T-2700} | OK'}}, []),
    ('deckel_zeuge', '46 min', {'aus.deckel_zeuge': {'s': '{T-2760} | OK'}}, ['Deckel-Zeuge seit 46 min ohne Lauf (Grenze 45)']),
    ('deckel_zeuge', 'Zukunft', {'aus.deckel_zeuge': {'s': '{T+120} | OK'}}, ['Deckel-Zeuge seit -2 min']),
    ('deckel_zeuge', 'eben gelaufen', {'aus.deckel_zeuge': {'s': '{T-30} | OK'}}, []),
    ('deckel_zeuge', 'meldet', {'aus.deckel_zeuge': {'s': '{T-60} | FEHLER rc'}}, ['Deckel-Zeuge meldet: ']),
    ('deckel_zeuge', 'ohne Hausakku', {'aus.deckel_zeuge': {'s': 'unknown'}, 'aus.verteiler': {'a': {'z4b_status': 'OK: kein Hausakku'}}}, []),
    ('deckel_rc', 'rc1', {'aus.deckel_rc1_heute': {'s': '1'}}, ['gen24_soc_set rc=1 heute 1x']),
    ('deckel_rc', 'rc2 2.0', {'aus.deckel_rc2_heute': {'s': '2.0'}}, ['gen24_soc_set rc=2 heute 2x']),
    ('deckel_rc', 'rc tot', {'aus.deckel_rc1_heute': {'s': 'unknown'}}, []),
    ('deckel_rc', 'rc2 einmal', {'aus.deckel_rc2_heute': {'s': '1'}}, ['gen24_soc_set rc=2 heute 1x']),
    ('kreis_ng', 'fehlt', {'kreis_ng': None}, ['Kreis-Beobachter FEHLT: {e:kreis_ng} nicht in der Registry (Paket {o:kreis_ng}.yaml weg?)']),
    ('kreis_ng', 'unlesbar', {'kreis_ng': {'s': 'unavailable'}}, ['Kreis-Beobachter unlesbar: unavailable']),
    ('kreis_ng', 'ohne stand', {'kreis_ng': {'a': {'stand': DEL}}}, ['Kreis-Beobachter: kein stand-Attribut']),
    ('kreis_ng', '15 min', {'kreis_ng': {'a': {'stand': '{T-900}'}}}, []),
    ('kreis_ng', '16 min', {'kreis_ng': {'a': {'stand': '{T-960}'}}}, ['Kreis-Beobachter eingefroren seit 16 min (Grenze 15)']),
    ('kreis_ng', 'Zukunft', {'kreis_ng': {'a': {'stand': '{T+120}'}}}, ['Kreis-Beobachter eingefroren seit -2 min']),
    ('kreis_ng', 'eben', {'kreis_ng': {'a': {'stand': '{T-30}'}}}, []),
    ('kreis_ng', 'ohne fehler', {'kreis_ng': {'a': {'fehler': DEL}}}, ['Kreis-Beobachter: kein fehler-Attribut']),
    ('kreis_ng', 'fehler', {'kreis_ng': {'a': {'fehler': 'Pumpe?'}}}, ['Kreis-Beobachter: Pumpe?']),
    ('kreis_ng', 'Abweichung', {'kreis_ng': {'a': {'abweichung': ' 3 K '}}}, ['NG-Arbeitspunkt weicht vom SOLL ab:  3 K ']),
    ('kreis_ng', 'Abweichung leer', {'kreis_ng': {'a': {'abweichung': '  '}}}, []),
    ('kreis_ng', 'Pumpe unbekannt', {'kreis_ng': {'a': {'pumpe_unbekannt': True}}}, ['NG-Pumpe: unbekannter Rohtext aus']),
    ('kreis_ng', 'Pumpe TRUE', {'kreis_ng': {'a': {'pumpe_unbekannt': 'TRUE'}}}, ['NG-Pumpe: ']),
    ('kreis_haus', 'fehlt', {'kreis_haus': None}, ['Kreis-Beobachter Haus FEHLT: {e:kreis_haus} nicht in der Registry (Paket {o:kreis_ng}.yaml vor V3?)']),
    ('kreis_haus', 'unlesbar', {'kreis_haus': {'s': 'unknown'}}, ['Kreis-Beobachter Haus unlesbar: unknown']),
    ('kreis_haus', 'ohne stand', {'kreis_haus': {'a': {'stand': DEL}}}, ['Kreis-Beobachter Haus: kein stand-Attribut']),
    ('kreis_haus', '15 min', {'kreis_haus': {'a': {'stand': '{T-900}'}}}, []),
    ('kreis_haus', '16 min', {'kreis_haus': {'a': {'stand': '{T-960}'}}}, ['Kreis-Beobachter Haus eingefroren seit 16 min']),
    ('kreis_haus', 'Zukunft', {'kreis_haus': {'a': {'stand': '{T+180}'}}}, ['Kreis-Beobachter Haus eingefroren seit -3 min']),
    ('kreis_haus', 'eben', {'kreis_haus': {'a': {'stand': '{T-30}'}}}, []),
    ('kreis_haus', 'ohne pumpe_unbekannt', {'kreis_haus': {'a': {'pumpe_unbekannt': DEL}}}, ['Kreis-Beobachter Haus: kein pumpe_unbekannt-Attribut']),
    ('kreis_haus', 'fehler', {'kreis_haus': {'a': {'fehler': 'X'}}}, ['Kreis-Beobachter Haus: X']),
    ('kreis_haus', 'Pumpe unbekannt', {'kreis_haus': {'a': {'pumpe_unbekannt': 'true'}}}, ['Haus-Pumpe: unbekannter Rohtext aus']),
    ('raumtemp', 'Mittel tot', {'haus_mittel': {'s': 'unknown'}}, ['Hausmittel unlesbar: unknown']),
    ('raumtemp', 'Min tot', {'haus_min': {'s': 'unavailable'}}, ['Hausmittel lebt, aber Min/Max stehen auf unavailable/21.5']),
    ('raumtemp', 'Max tot', {'haus_max': {'s': ''}}, ['Hausmittel lebt, aber Min/Max stehen auf 20.5/']),
    ('raumtemp', 'Min 21.1 gilt', {'haus_min': {'s': '21.1'}}, []),
    ('raumtemp', 'Min 21.2', {'haus_min': {'s': '21.2'}}, ['Raumtemperatur widerspricht sich: min 21.2 / mittel 21.0 / max 21.5']),
    ('raumtemp', 'Max 20.9 gilt', {'haus_max': {'s': '20.9'}}, []),
    ('raumtemp', 'Max 20.8', {'haus_max': {'s': '20.8'}}, ['Raumtemperatur widerspricht sich: min 20.5 / mittel 21.0 / max 20.8']),
    ('kennlinie', 'fehlt', {'aus.zeitreihe_plan_48h': {'a': {'kennlinie_status': DEL}}}, ['Kennlinie fehlt: Plan-Sensor hat kein Attribut kennlinie_status']),
    ('kennlinie', 'FEHLER', {'aus.zeitreihe_plan_48h': {'a': {'kennlinie_status': 'FEHLER: x'}}}, ['Kennlinie meldet FEHLER: x']),
    ('kennlinie', 'ein Feld', {'aus.zeitreihe_plan_48h': {'a': {'netz_90': DEL}}}, ['Kennlinie meldet OK, aber 1 von 8 Feldern fehlen']),
    ('kennlinie', 'zwei Felder', {'aus.zeitreihe_plan_48h': {'a': {'engpass_70': DEL, 'netz_100': DEL}}}, ['Kennlinie meldet OK, aber 2 von 8 Feldern fehlen']),
    ('preisregel', 'ohne Status', {'aus.zeitreihe_plan_48h': {'a': {'wp_rang_status': DEL}}}, ['Preisregel fehlt: Plan-Sensor hat kein Attribut wp_rang_status']),
    ('preisregel', 'alter Plan still', {'aus.zeitreihe_plan_48h': {'a': {'wp_rang_status': DEL, 'publiziert_um': '{T-2760}'}}}, []),
    ('preisregel', 'Plan 45 min', {'aus.zeitreihe_plan_48h': {'a': {'wp_rang_status': DEL, 'publiziert_um': '{T-2700}'}}}, ['Preisregel fehlt']),
    ('preisregel', 'FEHLER', {'aus.zeitreihe_plan_48h': {'a': {'wp_rang_status': 'FEHLER: Tibber'}}}, ['Preisregel gestoert: FEHLER: Tibber']),
    ('preisregel', 'ohne Preise', {'aus.zeitreihe_plan_48h': {'a': {'wp_rang_status': 'AUS: preise fehlen'}}}, ['Preisregel ohne Preise: AUS: preise fehlen']),
    ('preisregel', 'Abend still', {'aus.zeitreihe_plan_48h': {'a': {'wp_rang_status': 'AUS: keine Kandidatenstunde heute'}}}, []),
    ('preisregel', 'Tag gestern', {'aus.zeitreihe_plan_48h': {'a': {'wp_rang_tag': '{D-1}'}}}, ['Preisregel: wp_rang_tag 2026-11-09 ist nicht heute']),
    ('preisregel', 'Rang leer', {'aus.zeitreihe_plan_48h': {'a': {'wp_rang': []}}}, ['Preisregel widerspricht sich: Status OK, aber wp_rang ist leer']),
    ('preisregel', 'Rang fehlt', {'aus.zeitreihe_plan_48h': {'a': {'wp_rang': DEL}}}, ['Preisregel widerspricht sich']),
    ('kpi', 'K1 tot', {'kpi_holz': {'s': 'unavailable'}}, ["KPI-Kachel '{l:kpi:0}' blind: {e:kpi_holz} ist unavailable"]),
    ('kpi', 'Deckel tot', {'akku.deckel_effektiv': {'s': 'unknown'}}, ["KPI-Kachel '{l:kpi:5}' blind: {e:akku.deckel_effektiv} ist unknown"]),
    ('kpi', 'Deckel tot ohne Hausakku', {'akku.deckel_effektiv': {'s': 'unknown'}, 'aus.verteiler': {'a': {'z4b_status': 'OK: kein Hausakku'}}}, []),
    ('luefter_tor', 'fehlt', {'luefter_tor': None}, ['Luefter Tor-Sperre: Entity fehlt']),
    ('luefter_tor', '15 min', {'luefter_tor': {'lu': 900}}, []),
    ('luefter_tor', '16 min', {'luefter_tor': {'lu': 960}}, ['Luefter Tor-Sperre eingefroren seit 16 min (Grenze 15)']),
    ('luefter_tor', 'ohne sperre', {'luefter_tor': {'a': {'sperre': DEL}}}, ['Luefter Tor-Sperre: Attribut sperre fehlt']),
    ('luefter_tor', 'FEHLER nach Anlauf', {'luefter_tor': {'a': {'urteil': 'gesperrt | FEHLER: stand'}}, 'anlauf': {'lc': 960}}, ['Luefter Tor-Sperre: gesperrt | FEHLER: stand']),
    ('luefter_tor', 'FEHLER im Anlauf', {'luefter_tor': {'a': {'urteil': 'gesperrt | FEHLER: stand'}}, 'anlauf': {'lc': 900}}, []),
    ('luefter_tor', 'fremde Version', {'luefter_tor': {'a': {'version': DEL}}}, ['Luefter Tor-Sperre: fremde Version None (FAMILIE, 7.7)']),
    ('luefter_kreisfolge', 'fehlt still', {'luefter_kreisfolge': None}, []),
    ('luefter_kreisfolge', '16 min', {'luefter_kreisfolge': {'lu': 960}}, ['Luefter Kreisfolge eingefroren seit 16 min']),
    ('luefter_kreisfolge', '15 min', {'luefter_kreisfolge': {'lu': 900}}, []),
    ('luefter_kreisfolge', 'Kreiszeuge fehlt', {'luefter_kreisfolge': {'a': {'kreis_roh': 'FEHLT'}}}, ['Luefter Kreisfolge: der Kreiszeuge fehlt']),
    ('luefter_kreisfolge', 'Deckel 10 gilt', {'luefter_kreisfolge': {'a': {'deckel': 10}}}, []),
    ('luefter_kreisfolge', 'Deckel 9.9', {'luefter_kreisfolge': {'a': {'deckel': 9.9}}}, ['Luefter Kreisfolge: Deckel 9.9 ausserhalb 10..20 -- {e:luefter_kreis_max} nicht gesetzt']),
    ('luefter_kreisfolge', 'Deckel 20 gilt', {'luefter_kreisfolge': {'a': {'deckel': 20}}}, []),
    ('luefter_kreisfolge', 'Deckel 20.5', {'luefter_kreisfolge': {'a': {'deckel': 20.5}}}, ['Luefter Kreisfolge: Deckel 20.5']),
    ('luefter_kreisfolge', 'ohne Deckel', {'luefter_kreisfolge': {'a': {'deckel': DEL}}}, ['Luefter Kreisfolge: Deckel -1 ']),
    ('luefter_kreisfolge', 'fremde Version', {'luefter_kreisfolge': {'a': {'version': 'LUEFTER_V9'}}}, ['Luefter Kreisfolge: fremde Version LUEFTER_V9']),
    ('luefter_ueberschuss', 'fehlt still', {'luefter_ueberschuss': None}, []),
    ('luefter_ueberschuss', '16 min', {'luefter_ueberschuss': {'lu': 960}}, ['Luefter Ueberschuss eingefroren seit 16 min']),
    ('luefter_ueberschuss', '15 min', {'luefter_ueberschuss': {'lu': 900}}, []),
    ('luefter_ueberschuss', 'fremde Version', {'luefter_ueberschuss': {'a': {'version': DEL}}}, ['Luefter Ueberschuss: fremde Version None']),
    ('luefter_aktor', 'Aktor fehlt', {'luefter_aktor': None}, ['Luefter-Aktor: {e:luefter_aktor} fehlt']),
    ('luefter_aktor', 'Aktor tot', {'luefter_aktor': {'s': 'unavailable'}}, ['Luefter-Aktor ist unavailable']),
    ('luefter_aktor', 'Automat fehlt', {'luefter_automat': None}, ['Luefter-Automat: die Automation fehlt']),
    ('luefter_aktor', 'Automat aus', {'luefter_automat': {'s': 'off'}}, ['Luefter-Automat ist off -- der Luefter wird nicht mehr geschaltet ({t:luefter_schalter}, nicht diese Automation)']),
    ('auto_deckel', 'ohne Betrieb', {'aus.byd_manager_modus': {'a': {'auto_deckel_betrieb': DEL}}}, ['Auto-Deckel: byd_manager ohne auto_deckel_betrieb']),
    ('auto_deckel', 'fehler', {'aus.byd_manager_modus': {'a': {'auto_deckel_betrieb': 'fehler: Regler'}}}, ['Auto-Deckel fehler: Regler -- beim Laden sperrt F1 wie frueher']),
    ('auto_deckel', 'Rueckfall ist B', {'aus.byd_manager_modus': {'a': {'auto_deckel_betrieb': 'scharf-rueckfall'}}}, []),
    ('auto_deckel', 'Manager tot', {'aus.byd_manager_modus': {'s': 'unavailable', 'a': {'auto_deckel_betrieb': DEL}}}, []),
    ('auto_freigabe', 'Fehler', {'aus.verteiler': {'a': {'auto_frei': {'auto_fehler': 'Plan alt'}}}}, ['Freigabe fuers Auto: Plan alt']),
    ('auto_freigabe', 'ohne Hausakku', {'aus.verteiler': {'a': {'status': 'OK \u00b7 ohne hausakku, puffer: Groesse null', 'auto_frei': {'auto_fehler': 'AUSNAHME ValueError'}}}}, []),
    ('auto_freigabe', 'ohne Puffer, mit Hausakku', {'aus.verteiler': {'a': {'status': 'OK \u00b7 ohne puffer: Groesse null', 'auto_frei': {'auto_fehler': 'Plan alt'}}}}, ['Freigabe fuers Auto: Plan alt']),
    ('auto_freigabe', 'leer', {'aus.verteiler': {'a': {'auto_frei': {}}}}, ['Freigabe fuers Auto: None']),
    ('auto_freigabe', 'kein Objekt', {'aus.verteiler': {'a': {'auto_frei': 'x'}}}, []),
    ('regler_grenze', 'ohne Betrieb', {'aus.byd_manager_modus': {'a': {'regler_betrieb': DEL}}}, ['Regler-Grenze: byd_manager ohne regler_betrieb']),
    ('regler_grenze', 'fehler', {'aus.byd_manager_modus': {'a': {'regler_betrieb': 'fehler-x'}}}, ['Regler-Grenze fehler-x -- kein Regler-Fenster']),
    ('regler_grenze', 'Manager tot', {'aus.byd_manager_modus': {'s': 'unknown', 'a': {'regler_betrieb': DEL}}}, []),
    ('floor_wp', 'fehlt', {'akku.floor_wp': None}, ['Floor WP: Entity fehlt -- {o:akku.floor_wp}.yaml weg?']),
    ('floor_wp', 'fehlt ohne Hausakku', {'akku.floor_wp': None, 'aus.verteiler': {'a': {'z4b_status': 'OK: kein Hausakku'}}}, []),
    ('floor_wp', 'unlesbar', {'akku.floor_wp': {'s': 'unknown'}}, ['Floor WP unlesbar: unknown']),
    ('floor_wp', 'fremde Version', {'akku.floor_wp': {'a': {'version': 'X'}}}, ['Floor WP: fremde Version X (FAMILIE FLOOR_WP_V, 7.7)']),
    ('floor_wp', 'Fail-safe 30 min', {'akku.floor_wp': {'lc': 1800, 'a': {'quelle': 'FAIL-SAFE: Plan'}}}, []),
    ('floor_wp', 'Fail-safe 31 min', {'akku.floor_wp': {'lc': 1860, 'a': {'quelle': 'FAIL-SAFE: Plan'}}}, ['Floor WP im Fail-safe seit 31 min (FAIL-SAFE: Plan)']),
    ('ohmpilot', '50 W', {'heizstab.w': {'s': '50', 'lc': 3600}}, []),
    ('ohmpilot', '51 W 15 min', {'heizstab.w': {'s': '51', 'lc': 900}}, []),
    ('ohmpilot', '51 W 16 min', {'heizstab.w': {'s': '51', 'lc': 960}}, ['Ohmpilot-Leistung steht seit 16 min bei 51 W']),
    ('ohmpilot', 'tot', {'heizstab.w': {'s': 'unavailable', 'lc': 9999}}, []),
    ('platte', '5 GB gilt', {'host_disk_free': {'s': '5'}}, []),
    ('platte', '4.9 GB', {'host_disk_free': {'s': '4.9'}}, ['Platte knapp: {l:platte:0} 4.9 GB frei (Grenze 5 GB)']),
    ('platte', 'LXC 4 GB', {'aus.platte_frei': {'s': '4'}}, ['Platte knapp: {l:platte:1} 4 GB frei']),
    ('platte', 'unlesbar still', {'host_disk_free': {'s': 'unknown'}}, []),
    ('wp_taktet', '4 Starts 60 min', {'starts_echt': {'s': '4'}}, ['WP taktet: 4 Verdichterstarts heute (Grenze 3), letzter Wechsel vor 60 min']),
    ('wp_taktet', '4 Starts 61 min', {'starts_echt': {'s': '4'}, 'wp.verdichter': {'lc': 3660}}, []),
    ('wp_taktet', '3 Starts', {'starts_echt': {'s': '3'}}, []),
    ('wp_taktet', 'echt von gestern', {'starts_echt': {'s': '9', 'a': {'tag': '{D-1}'}}, 'starts_heute': {'s': '5'}}, ['WP taktet: 5 Verdichterstarts']),
    ('wp_taktet', 'echt unlesbar', {'starts_echt': {'s': 'unknown'}, 'starts_heute': {'s': '4'}}, ['WP taktet: 4 ']),
    ('wp_haengt', '75 min', {'wp.sg4': {'s': 'on', 'lc': 4500}, 'wp.verdichter': {'s': 'off', 'lc': 9000}}, []),
    ('wp_haengt', '76 min', {'wp.sg4': {'s': 'on', 'lc': 4560}, 'wp.verdichter': {'s': 'off', 'lc': 9000}},
     ['WP-Sitzung haengt: SG4 an seit 10:19, Verdichter aus seit 09:05 -- 76 min unveraendert (Grenze 75)']),
    ('wp_haengt', 'Verdichter juenger', {'wp.sg4': {'s': 'on', 'lc': 9000}, 'wp.verdichter': {'s': 'off', 'lc': 100}}, []),
    ('sole', 'eingefroren', {'wp.verdichter': {'s': 'on', 'lc': 960}, 'isg_sole': {'lu': 960}, 'isg_vorlauf': {'lu': 960}, 'wp.puffer_c': {'s': '40', 'lu': 960}},
     ['Sole-Fuehler seit 16 min unveraendert, Vorlauf und Puffer seit 16 min, bei laufendem Verdichter (seit 16 min)']),
    ('sole', 'Puffer lebt', {'wp.verdichter': {'s': 'on', 'lc': 960}, 'isg_sole': {'lu': 960}, 'isg_vorlauf': {'lu': 960}, 'wp.puffer_c': {'s': '40', 'lu': 900}}, []),
    ('sole', 'Lauf 15 min', {'wp.verdichter': {'s': 'on', 'lc': 900}, 'isg_sole': {'lu': 960}, 'isg_vorlauf': {'lu': 960}, 'wp.puffer_c': {'s': '40', 'lu': 960}}, []),
    ('sole', 'Sole lebt', {'wp.verdichter': {'s': 'on', 'lc': 960}, 'isg_sole': {'lu': 900}, 'isg_vorlauf': {'lu': 960}, 'wp.puffer_c': {'s': '40', 'lu': 960}}, []),
    ('sole', 'ohne Vorlauf', {'wp.verdichter': {'s': 'on', 'lc': 960}, 'isg_sole': {'lu': 960}, 'isg_vorlauf': None, 'wp.puffer_c': {'s': '40', 'lu': 960}}, ['Sole-Fuehler seit 16 min']),
    ('sole', 'ohne Nachbarn', {'wp.verdichter': {'s': 'on', 'lc': 960}, 'isg_sole': {'lu': 960}, 'isg_vorlauf': None, 'wp.puffer_c': None}, ['Sole-Fuehler seit 16 min unveraendert, Vorlauf und Puffer seit 9999 min']),
    ('sole', 'Sole tot', {'wp.verdichter': {'s': 'on', 'lc': 960}, 'isg_sole': {'s': 'unavailable', 'lu': 960}, 'isg_vorlauf': {'lu': 960}, 'wp.puffer_c': {'s': '40', 'lu': 960}}, []),
    ('wp_ohne_sg4', '11 min', {'wp.sg4': {'s': 'off', 'lc': 660}, 'wp.verdichter': {'s': 'on', 'lc': 700}}, ['WP heizt ohne SG4: Verdichter an seit 11:23, SG4 aus seit 11:24']),
    ('wp_ohne_sg4', '10 min', {'wp.sg4': {'s': 'off', 'lc': 600}, 'wp.verdichter': {'s': 'on', 'lc': 700}}, []),
    ('wp_ohne_sg4', 'Handbetrieb', {'wp.sg4': {'s': 'off', 'lc': 6600}, 'wp.verdichter': {'s': 'on', 'lc': 7000}, 'wp_manager_aktiv': {'s': 'off'}}, []),
    ('netz_waechter', 'fehlt', {'wp_netzbezug_dauer': None}, ['WP-Netzbezug-Waechter fehlt oder unlesbar ({e:wp_netzbezug_dauer}: fehlt)']),
    ('netz_waechter', 'unlesbar', {'wp_netzbezug_dauer': {'s': 'unavailable'}}, ['WP-Netzbezug-Waechter fehlt oder unlesbar ({e:wp_netzbezug_dauer}: unavailable)']),
    ('netz_waechter', 'an ist B', {'wp_netzbezug_dauer': {'s': 'on'}}, []),
    ('holz_aus', 'schafft es nicht', {'regler.holz_aus_bis': {'a': {'timestamp': '{E+3600}'}},
                                       'aus.verteiler': {'a': {'wp_netz': {'aktiv': True, 'reicht': False, 'luecke_ab': '18:00'}, 'stand': '{T-1800}'}}},
     ['Kein Holz bis 10.11. 12:35: die W\u00e4rmepumpe schafft es voraussichtlich nicht allein, ab 18:00 wird es zu kalt']),
    ('holz_aus', 'Plan 31 min', {'regler.holz_aus_bis': {'a': {'timestamp': '{E+3600}'}},
                                 'aus.verteiler': {'a': {'wp_netz': {'aktiv': True, 'reicht': False}, 'stand': '{T-1860}'}}}, []),
    ('holz_aus', 'reicht 0', {'regler.holz_aus_bis': {'a': {'timestamp': '{E+3600}'}}, 'aus.verteiler': {'a': {'wp_netz': {'aktiv': 1, 'reicht': 0}}}}, ['Kein Holz bis ']),
    ('holz_aus', 'reicht offen', {'regler.holz_aus_bis': {'a': {'timestamp': '{E+3600}'}}, 'aus.verteiler': {'a': {'wp_netz': {'aktiv': True, 'reicht': None}}}}, []),
    ('holz_aus', 'nicht aktiv', {'regler.holz_aus_bis': {'a': {'timestamp': '{E+3600}'}}, 'aus.verteiler': {'a': {'wp_netz': {'aktiv': False, 'reicht': False}}}}, []),
    ('holz_aus', '31 Tage', {'regler.holz_aus_bis': {'a': {'timestamp': '{E+2678400}'}}, 'aus.verteiler': {'a': {'wp_netz': {'aktiv': True, 'reicht': False}}}}, ['Kein Holz bis ']),
    ('holz_aus', 'ueber 31 Tage', {'regler.holz_aus_bis': {'a': {'timestamp': '{E+2678401}'}}, 'aus.verteiler': {'a': {'wp_netz': {'aktiv': True, 'reicht': False}}}}, []),
    ('urlaub', 'Haus unter Notgrenze', _u(**{'haus.eg_c': {'s': '13.9'}}), ['Urlaub: das Wohnhaus hat 13.9 C, unter der Notgrenze 14.0 C']),
    ('urlaub', 'Haus an Notgrenze', _u(**{'haus.eg_c': {'s': '14'}}), []),
    ('urlaub', 'Vorheizen', _u(**{'haus.eg_c': {'s': '12'}, 'regler.urlaub_vorheizen': {'s': 'on'}, 'regler.urlaub_vorheizen_bis': {'s': '{EI+86400}'}}), []),
    ('urlaub', 'Vorheizen anderes Ende', _u(**{'haus.eg_c': {'s': '12'}, 'regler.urlaub_vorheizen': {'s': 'on'}, 'regler.urlaub_vorheizen_bis': {'s': '{EI+90000}'}}), ['Urlaub: das Wohnhaus hat 12']),
    ('urlaub', 'Notblock geplant', _u(**{'haus.eg_c': {'s': '12'}, 'aus.verteiler': {'a': {'urlaub': {'not_ab': '10:00'}}}}), []),
    ('urlaub', 'Notblock, Plan alt', _u(**{'haus.eg_c': {'s': '12'}, 'aus.verteiler': {'a': {'urlaub': {'not_ab': '10:00'}, 'stand': '{T-1860}'}}}), ['Urlaub: das Wohnhaus hat 12']),
    ('urlaub', 'vor dem Absenken', {'regler.urlaub_bis': {'a': {'timestamp': '{E+86400}'}}, 'regler.urlaub_ab': {'a': {'timestamp': '{E+43200}'}}, 'haus.eg_c': {'s': '12'},
                                    'ng_temp_garage': {'s': '5'}}, []),
    ('urlaub', 'Absenken beginnt', {'regler.urlaub_bis': {'a': {'timestamp': '{E+86400}'}}, 'regler.urlaub_ab': {'a': {'timestamp': '{E+21600}'}}, 'haus.eg_c': {'s': '12'}},
     ['Urlaub: das Wohnhaus hat 12']),
    ('urlaub', 'nicht warm', _u(**{'aus.verteiler': {'a': {'urlaub': {'aktiv': True, 'warm': False}}}}), ['Urlaub: bis zur Ankunft 11.11. 11:35 wird das Haus nicht warm']),
    ('urlaub', 'nicht warm, Plan alt', _u(**{'aus.verteiler': {'a': {'urlaub': {'aktiv': True, 'warm': False}, 'stand': '{T-1860}'}}}), []),
    ('urlaub', 'NG kalt', _u(**{'ng_temp_raum3': {'s': '9.5'}}), ['Urlaub: im Nebengebaeude nur 9.5 C (unter 10 C, Frostschutz)']),
    ('urlaub', 'NG kalt, nur einer lesbar', _u(**{'ng_temp_raum3': {'s': '9'}, 'ng_temp_garage': None, 'ng_temp_werkstatt': {'s': 'unavailable'}}), ['Urlaub: im Nebengebaeude nur 9.0 C']),
    ('urlaub', 'NG 10 gilt', _u(**{'ng_temp_raum3': {'s': '10'}}), []),
    ('urlaub', 'NG unlesbar', _u(**{'ng_temp_raum3': {'s': 'unknown'}, 'ng_temp_garage': None}), []),
    ('urlaub', 'ueber 31 Tage', {'regler.urlaub_bis': {'a': {'timestamp': '{E+2678401}'}}, 'regler.urlaub_ab': {'a': {'timestamp': '{E-3600}'}}, 'haus.eg_c': {'s': '12'}}, []),
    ('urlaub', 'ab nach bis', {'regler.urlaub_bis': {'a': {'timestamp': '{E+3600}'}}, 'regler.urlaub_ab': {'a': {'timestamp': '{E+7200}'}}, 'haus.eg_c': {'s': '12'}}, []),
    ('wunsch_eta', 'Wunsch fehlt', {'regler.heizkurve_haus_wunsch': None}, ['Haus-Wunsch fehlt oder unlesbar ({e:regler.heizkurve_haus_wunsch}: fehlt)']),
    ('wunsch_eta', 'Wunsch unlesbar', {'regler.heizkurve_haus_wunsch': {'s': 'unknown'}}, ['Haus-Wunsch fehlt oder unlesbar ({e:regler.heizkurve_haus_wunsch}: unknown)']),
    ('wunsch_eta', '16 min verschieden', {'regler.heizkurve_haus_wunsch': {'s': '1', 'lc': 960}}, ['Haus-Wunsch 1.0, ETA-Schieber 0.0 seit 11:19']),
    ('wunsch_eta', '15 min verschieden', {'regler.heizkurve_haus_wunsch': {'s': '1', 'lc': 900}}, []),
    ('wunsch_eta', 'Schieber unlesbar', {'regler.heizkurve_haus_wunsch': {'s': '1', 'lc': 9600}, 'hk.schieber_stellwert': {'s': 'unavailable'}}, []),
    ('isg_soll', 'fehlt', {'isg_soll_abweichung': None}, ['ISG-Soll-Waechter fehlt oder unlesbar ({e:isg_soll_abweichung}: fehlt)']),
    ('isg_soll', 'an', {'isg_soll_abweichung': {'s': 'on', 'lc': 600, 'a': {'abweichung': 'Kurve 0.4 statt 0.2'}}}, ['ISG-Sollwerte stimmen nicht seit 11:10: Kurve 0.4 statt 0.2']),
    ('isg_soll', 'an im Handbetrieb', {'isg_soll_abweichung': {'s': 'on'}, 'wp_manager_aktiv': {'s': 'off'}}, []),
    ('netzzaehler', '10 min', {'netz.w': {'lu': 600}}, []),
    ('netzzaehler', '11 min', {'netz.w': {'lu': 660}}, ['Netzzaehler eingefroren: seit 11 min ohne neuen Wert (Grenze 10)']),
    ('netzzaehler', 'tot still', {'netz.w': {'s': 'unavailable', 'lu': 9999}}, []),
    ('eta_isg', 'ETA 60 min', {'eta_praefix+a': {'lu': 3600}}, []),
    ('eta_isg', 'ETA 61 min', {'eta_praefix+a': {'lu': 3660}}, ['ETA eingefroren: seit 61 min kein neuer Wert (Grenze 60)']),
    ('eta_isg', 'ISG 60 min', {'isg_sole': {'lu': 3600}, 'isg_vorlauf': {'lu': 3600}, 'isg_volumenstrom': {'lu': 3600}, 'isg_praefix+a': {'lu': 3600},
                                'wp.sg_zustand': {'lu': 3600, 'lc': 3600}, 'isg_soll_abweichung': {'lu': 3600}}, []),
    ('eta_isg', 'ISG 61 min', {'isg_sole': {'lu': 3660}, 'isg_vorlauf': {'lu': 3660}, 'isg_volumenstrom': {'lu': 3660}, 'isg_praefix+a': {'lu': 3660},
                                'wp.sg_zustand': {'lu': 3660, 'lc': 3660}, 'isg_soll_abweichung': {'lu': 3660}}, ['ISG eingefroren: seit 61 min kein neuer Wert (Grenze 60) -- SG-Ready-Zustand']),
    ('eta_isg', 'ETA weg', {'eta_praefix+a': None}, ['ETA: keine Entitaeten gefunden -- Integration weg?']),
    ('kein_plan', 'Verteiler fehlt', {'aus.verteiler': None}, ['Kein Plan: der Verteiler fehlt ({e:aus.verteiler}) -- solange laufen WP']),
    ('kein_plan', 'fremdes Haus, noch nie ein Plan', {'_melder': 'integration', 'aus.verteiler': None, '_extra': {'uebernommen': '{E-1801}'}}, ['Kein Plan: es liegt keiner vor ({e:aus.verteiler}) -- solange laufen WP']),
    ('kein_plan', 'fremdes Haus, eben uebernommen', {'_melder': 'integration', 'aus.verteiler': None, '_extra': {'uebernommen': '{E-1800}'}}, []),
    ('kein_plan', 'mit Rechner, eben uebernommen', {'aus.verteiler': None, '_extra': {'uebernommen': '{E-60}'}}, ['Kein Plan: der Verteiler fehlt']),
    ('kein_plan', 'fremdes Haus, Plan 46 min alt', {'_melder': 'integration', 'aus.verteiler': {'lu': 2760}}, ['Kein Plan: der letzte ist 46 min alt (Grenze 45) -- solange']),
    ('kein_plan', 'Verteiler fehlt im Anlauf', {'aus.verteiler': None, 'anlauf': {'lc': 900}}, []),
    ('kein_plan', 'Verteiler 45 min', {'aus.verteiler': {'lu': 2700}}, []),
    ('kein_plan', 'Verteiler 46 min', {'aus.verteiler': {'lu': 2760}}, ['Kein Plan: der Verteiler rechnet seit 46 min nicht (Grenze 45)']),
    ('kein_plan', 'Waermeplan fehlerhaft', {'aus.verteiler': {'a': {'status': 'FEHLER: Waermeplan kaputt'}}}, ['Kein Plan: der Waermeplan ist fehlerhaft (Stand 10.11. 11:30) -- solange']),
    ('kein_plan', 'Verteiler-Fehler, Plan alt', {'aus.verteiler': {'a': {'status': 'FEHLER: x'}}, 'aus.waermeplan_48h': {'a': {'publiziert_um': '{T-2760}'}}},
     ['Kein Plan: der Waermeplan fehlt oder ist veraltet (Stand 10.11. 10:49), dazu meldet der Verteiler FEHLER: x -- solange']),
    ('kein_plan', 'Verteiler-Fehler', {'aus.verteiler': {'a': {'status': 'FEHLER: x'}}}, ['Kein Plan: FEHLER: x -- solange']),
    ('kein_plan', 'Waermeplan abgelaufen', {'aus.verteiler': {'a': {'status': 'FEHLER: Waermeplan'}}, 'aus.waermeplan_48h': {'s': 'unavailable', 'lc': 600, 'A': {}}},
     ['Kein Plan: der Waermeplan fehlt oder ist veraltet (Stand etwa 10.11. 10:45)']),
    ('kein_plan', 'Waermeplan abgelaufen 45 min', {'aus.verteiler': {'a': {'status': 'FEHLER: Waermeplan'}}, 'aus.waermeplan_48h': {'s': 'unavailable', 'lc': 300, 'A': {}}},
     ['Kein Plan: der Waermeplan ist fehlerhaft (Stand etwa 10.11. 10:50)']),
    ('kein_plan', 'Waermeplan abgelaufen 45 min 1 s', {'aus.verteiler': {'a': {'status': 'FEHLER: Waermeplan'}}, 'aus.waermeplan_48h': {'s': 'unavailable', 'lc': 301, 'A': {}}},
     ['Kein Plan: der Waermeplan fehlt oder ist veraltet (Stand etwa 10.11. 10:49)']),
    ('kein_plan', 'Waermeplan fehlt', {'aus.verteiler': {'a': {'status': 'FEHLER: Waermeplan'}}, 'aus.waermeplan_48h': None}, ['Kein Plan: der Waermeplan fehlt oder ist veraltet (Stand unbekannt)']),
    ('kein_plan', 'ohne Status', {'aus.verteiler': {'a': {'status': DEL}}}, ['Kein Plan: None -- solange']),
    ('not_aus', '12 h', _sp(not_aus_seit='{T-43200}'), []),
    ('not_aus', '12 h 1 min', _sp(not_aus_seit='{T-43260}'), ['Akku-Steuerung seit 23:34 angehalten (mehr als 12 h)']),
    ('not_aus', 'Zeuge alt', dict(_sp(not_aus_seit='{T-86400}'), **{'aus.platte_frei': {'a': {'publiziert_um': '{T-2760}', 'sperre': {'not_aus_seit': '{T-86400}'}}}}), []),
    ('not_aus', 'Zahl statt Zeit', _sp(not_aus_seit=12345), []),
    ('motor_absturz', 'zwei', _sp(absturz=['hausakku', 'd2']), ['Nach einem Absturz des Motors stellt Hausakku, Zusatzakku nicht mehr nach Plan']),
    ('motor_absturz', 'fremd', _sp(absturz=['x', 3]), ['Nach einem Absturz des Motors stellt x nicht mehr']),
    ('motor_absturz', 'Text statt Liste', _sp(absturz='hausakku'), []),
    ('motor_absturz', 'ohne eigenen Rechner', {'_melder': 'integration', 'aus.platte_frei': None, '_extra': {'sperre_lage': {'absturz': ['d2', 'ding_lader', 'sg_ready']}, 'geraete': [{'stellweg': 'ding_lader', 'name': 'Lader'}], 'evcc_kanaele': [{'stellweg': 'sg_ready'}]}},
     ['Die App ist mehrmals abgestuerzt und stellt vorsichtshalber nicht mehr nach Plan: Lader, Waermepumpe -- bitte']),
    ('motor_absturz', 'mitten in Nur zeigen', {'_melder': 'integration', 'aus.platte_frei': None, '_extra': {'sperre_lage': {'ruht': 'alle', 'absturz': ['ding_lader']}, 'geraete': [{'stellweg': 'ding_lader', 'name': 'Lader'}]}},
     ['Die App ist mehrmals abgestuerzt und stellt vorsichtshalber nicht mehr nach Plan: Lader -- mit "Ab jetzt stellen" schaltet sie wieder']),
    ('motor_absturz', 'dreimal in 24 Stunden, stellt wieder', {'_melder': 'integration', 'aus.platte_frei': None, '_extra': {'sperre_lage': {'abstuerze': {'n': 3, 'zuletzt': '07:53'}}, 'geraete': [{'stellweg': 'ding_lader', 'name': 'Lader'}]}},
     ['Die App ist in 24 Stunden 3-mal abgestuerzt, zuletzt 07:53, und jedes Mal neu gestartet -- bitte auf der Seite']),
    ('motor_absturz', 'nichts, was die App hier stellt', {'_extra': {'sperre_lage': {'absturz': ['d2']}, 'geraete': [{'stellweg': 'ding_lader', 'name': 'Lader'}]}}, []),
    ('selbsttest_geraete', 'Version', _sp(selbsttest=['d2'], aus={'d2': 'Selbsttest: integration_version 1 -> 2 (unbekannt)'}),
     ['Nach einem Update kennt die Steuerung die Version der Anbindung am Zusatzakku nicht -- Zusatzakku stellt nur noch den Grundzustand']),
    ('selbsttest_geraete', 'Stellglied', _sp(selbsttest=['hausakku'], aus={'hausakku': 'Selbsttest: abgabe.entity a -> b'}), ['Nach einem Update kennt die Steuerung ein Stellglied am Hausakku']),
    ('selbsttest_geraete', 'ohne Grund', _sp(selbsttest=['ladeziel']), ['Nach einem Update kennt die Steuerung einen Stand am Ladeziel']),
    ('selbsttest_geraete', 'anderes Merkmal', _sp(selbsttest=['x'], aus={'x': 'Selbsttest: foo 1'}), ['Nach einem Update kennt die Steuerung foo am x nicht -- x stellt']),
    ('selbsttest_geraete', 'Zeuge alt', dict(_sp(selbsttest=['d2']), **{'aus.platte_frei': {'a': {'publiziert_um': '{T-2760}', 'sperre': {'selbsttest': ['d2']}}}}), []),
    ('selbsttest_geraete', 'Text statt Liste', _sp(selbsttest='d2'), []),
    ('wp_sperre', 'nicht angehalten', _pl(wp_sperre={'angehalten': False, 'seit': None, 'von': None, 'rolle': None, 'kaputt': False}), []),
    ('wp_sperre', 'angehalten 13 h', _pl(wp_sperre={'angehalten': True, 'seit': '{T-46800}', 'von': 'x', 'rolle': 'Nutzer', 'kaputt': False}), []),
    ('wp_sperre', 'kaputt', _pl(wp_sperre={'angehalten': True, 'seit': '{T-3600}', 'von': None, 'rolle': None, 'kaputt': True}),
     ['Waermepumpe angehalten, aber die Sperre ist unlesbar (seit 10:35) -- sie bleibt aus, bis ein Admin sie wieder nach Plan schaltet']),
    ('wp_sperre', 'kaputt ohne seit', _pl(wp_sperre={'angehalten': True, 'seit': None, 'kaputt': True}), ['Waermepumpe angehalten, aber die Sperre ist unlesbar (seit ?)']),
    ('wp_sperre', 'kaputt seit 1 s nach 1970', _pl(wp_sperre={'angehalten': True, 'seit': '1970-01-01T00:00:01+00:00', 'kaputt': True}),
     ['Waermepumpe angehalten, aber die Sperre ist unlesbar (seit 01:00)']),
    ('wp_sperre', 'kaputt Zeuge 45 min', _pl(publiziert_um='{T-2700}', wp_sperre={'angehalten': True, 'seit': '{T-3600}', 'kaputt': True}),
     ['Waermepumpe angehalten, aber die Sperre ist unlesbar (seit 10:35)']),
    ('wp_sperre', 'kaputt Zeuge alt', _pl(publiziert_um='{T-2760}', wp_sperre={'angehalten': True, 'seit': '{T-3600}', 'kaputt': True}), []),
    ('wp_sperre', 'kaputt Zeuge ohne Zeit', _pl(publiziert_um=DEL, wp_sperre={'angehalten': True, 'seit': '{T-3600}', 'kaputt': True}), []),
    ('wp_sperre', 'kaputt als Text', _pl(wp_sperre={'angehalten': True, 'seit': '{T-3600}', 'kaputt': 'true'}), []),
    ('wp_sperre', 'Attribut null', _pl(wp_sperre=None), []),
    ('wp_sperre', 'Attribut Text', _pl(wp_sperre='kaputt'), []),
    ('wp_sperre', 'Zeuge fehlt', {'aus.platte_frei': None}, []),
    ('lxc_zeuge', 'fehlt', {'aus.platte_frei': None}, ['LXC-Zeuge fehlt ({e:aus.platte_frei}) -- platte.py laeuft nicht']),
    ('lxc_zeuge', 'fehlt im Anlauf', {'aus.platte_frei': None, 'anlauf': {'lc': 900}}, []),
    ('lxc_zeuge', 'App meldet, Sensor fehlt', {'aus.platte_frei': None, '_melder': 'integration'}, []),   # ZEUGE_WEITER_V1
    ('lxc_zeuge', 'App meldet, Zeuge still', dict(_pl(publiziert_um='{T-2760}'), _melder='integration'), ['LXC-Zeuge platte.py still seit 46 min (Grenze 45)']),
    ('lxc_zeuge', 'App meldet, SG4 aus', dict(_pl(sg4_auto_off_s=0), _melder='integration'), ['SG4-Totmann aus: auto_off 0 s am Shelly (SOLL 600..1200) -- bei totem HA']),
    ('lxc_zeuge', 'App meldet, Influx 31 min', dict(_pl(influx_alter_min=31), _melder='integration'), ['Influx schreibt nicht: juengster Netzzaehler-Punkt 31 min alt (Grenze 30)']),
    ('lxc_zeuge', 'App meldet, alles gut', {'_melder': 'integration'}, []),
    ('lxc_zeuge', '45 min', _pl(publiziert_um='{T-2700}'), []),
    ('lxc_zeuge', '46 min', _pl(publiziert_um='{T-2760}'), ['LXC-Zeuge platte.py still seit 46 min (Grenze 45)']),
    ('lxc_zeuge', 'Influx FEHLER', _pl(influx_status='FEHLER: 401'), ['Influx: FEHLER: 401 -- die Messreihen']),
    ('lxc_zeuge', 'Influx 30 min', _pl(influx_alter_min=30), []),
    ('lxc_zeuge', 'Influx 31 min', _pl(influx_alter_min=31), ['Influx schreibt nicht: juengster Netzzaehler-Punkt 31 min alt (Grenze 30)']),
    ('lxc_zeuge', 'Influx 0 min', _pl(influx_alter_min=0), []),
    ('lxc_zeuge', 'Influx negativ', _pl(influx_alter_min=-1), ['Influx schreibt nicht: juengster Netzzaehler-Punkt -1 min']),
    ('lxc_zeuge', 'ohne Influx', _pl(influx_status=DEL, influx_alter_min=99), []),
    ('lxc_zeuge', 'SG4 FEHLER', _pl(sg4_status='FEHLER: Shelly'), ['SG4-Totmann ungeprueft: FEHLER: Shelly']),
    ('lxc_zeuge', 'SG4 600', _pl(sg4_auto_off_s=600), []),
    ('lxc_zeuge', 'SG4 599', _pl(sg4_auto_off_s=599), ['SG4-Totmann zu kurz: auto_off 599 s am Shelly (SOLL 600..1200) -- SG4 faellt mitten im Lauf ab']),
    ('lxc_zeuge', 'SG4 1201', _pl(sg4_auto_off_s=1201), ['SG4-Totmann zu lang: auto_off 1201 s am Shelly (SOLL 600..1200) -- bei totem HA heizt die WP weiter']),
    ('lxc_zeuge', 'SG4 1 s', _pl(sg4_auto_off_s=1), ['SG4-Totmann zu kurz: auto_off 1 s am Shelly (SOLL 600..1200) -- SG4 faellt mitten im Lauf ab']),
    ('lxc_zeuge', 'SG4 aus', _pl(sg4_auto_off_s=0), ['SG4-Totmann aus: auto_off 0 s am Shelly (SOLL 600..1200) -- bei totem HA']),
    ('lxc_zeuge', 'ohne SG4', _pl(sg4_status=DEL, sg4_auto_off_s=0), []),
    ('lxc_zeuge', 'App misst selbst, Rechner aus', dict(_pl(publiziert_um='{T-9000}'), _melder='integration', _extra={'zeuge': {}}), []),   # ZEUGE_APP_V1
    ('lxc_zeuge', 'App misst den Schalter selbst', dict(_pl(sg4_auto_off_s=0), _melder='integration', _extra={'zeuge': {}, 'notabschaltung': [{'sg': True}]}), []),
    ('lxc_zeuge', 'App misst nur einen anderen Schalter', dict(_pl(sg4_auto_off_s=0), _melder='integration', _extra={'zeuge': {}, 'notabschaltung': [{'sg': False}]}), ['SG4-Totmann aus: auto_off 0 s am Shelly']),
    ('notabschaltung', 'gibt es keine', {}, []),
    ('notabschaltung', 'gilt', {'_extra': {'notabschaltung': [{'name': 'Waermepumpe', 'soll': 1200, 'ist': 1200, 'ab': None}]}}, []),
    ('notabschaltung', 'weg', {'_extra': {'notabschaltung': [{'name': 'Waermepumpe', 'soll': 1200, 'ist': 0, 'ab': 5}]}},
     ['Waermepumpe: Der Schalter geht nicht mehr von selbst aus (bisher nach 20 min). Faellt Home Assistant aus, bleibt er an -- Timer in der Shelly-App wieder eintragen']),
    ('notabschaltung', 'kuerzer, zwei Schalter', {'_extra': {'notabschaltung': [{'name': 'Bad', 'soll': 10800, 'ist': 60, 'ab': 5}] * 2}},
     ['Bad: Der Schalter geht jetzt nach 60 s von selbst aus (bisher nach 3 h) -- Timer in der Shelly-App']),
    ('platz', 'unbekannt', {}, []),
    ('platz', '3,0 GB', {'_extra': {'platz_gb': 3.0}}, []),
    ('platz', '2,9 GB', {'_extra': {'platz_gb': 2.9}}, ['Auf dem Geraet mit Home Assistant sind nur noch 2,9 GB frei -- unter 2 GB gehen Updates']),
    ('not_aus', 'App ihr eigener Zeuge', {'_melder': 'integration', '_extra': {'zeuge': {'sperre': {'not_aus_seit': '{T-43260}'}}}}, ['Die Steuerung ist seit 09.11. 23:34 ausgeschaltet (mehr als 12 h), die Geraete folgen dem Plan nicht. Im Block']),
    ('not_aus', 'App ihr eigener Zeuge, Waermepumpe laeuft', {'_melder': 'integration', '_extra': {'geraete': [{'stellweg': 'sg_ready', 'scharf': True}], 'zeuge': {'sperre': {'not_aus_seit': '{T-43260}'}}}},
     ['Die Steuerung ist seit 09.11. 23:34 ausgeschaltet (mehr als 12 h), die Geraete folgen dem Plan nicht (die Waermepumpe laeuft weiter nach Plan). Im Block']),
    ('not_aus', 'App ihr eigener Zeuge, 12 h', {'_melder': 'integration', '_extra': {'zeuge': {'sperre': {'not_aus_seit': '{T-43200}'}}}}, []),
    ('motor_absturz', 'App ihr eigener Zeuge', {'_melder': 'integration', '_extra': {'zeuge': {'sperre': {'absturz': ['d2']}}}}, ['Die App ist mehrmals abgestuerzt und stellt vorsichtshalber nicht mehr nach Plan: Zusatzakku -- bitte auf der Seite']),
    ('motor_absturz', 'App ihr eigener Zeuge, Waermepumpe und Akku, dreimal', {'_melder': 'integration', '_extra': {'sperre_lage': {'absturz': ['d2', 'sg_ready'], 'abstuerze': {'n': 3, 'zuletzt': '07:53'}}, 'geraete': [{'stellweg': 'sg_ready', 'name': 'WP'}],
     'zeuge': {'sperre': {'absturz': ['d2']}}}}, ['Die App ist mehrmals abgestuerzt und stellt vorsichtshalber nicht mehr nach Plan: WP, Zusatzakku -- bitte auf der Seite']),
    ('treiber_kanal', 'App ihr eigener Zeuge, Sperr-Datei kaputt', dict(_pl(treiber_status='OK'), _melder='integration', _extra={'sperre_lage': {'kaputt': 'x'}, 'zeuge': {'treiber_status': 'BEFUND: 1 von 1', 'treiber_befunde': [{'art': 'app', 'text': 'Hausakku: x'}]}}), []),
    ('treiber_kanal', 'App ihr eigener Zeuge, nur die Datei der Waermepumpe kaputt', dict(_pl(treiber_status='OK'), _melder='integration', _extra={'sperre_lage': {'kaputt': SPERRE_WP_KAPUTT + 'x'}, 'zeuge': {'treiber_status': 'BEFUND: 1 von 1', 'treiber_befunde': [{'art': 'app', 'text': 'Hausakku folgt der Vorgabe aus dem Plan nicht, obwohl freigegeben: x'}]}}), ['Hausakku folgt der Vorgabe aus dem Plan nicht, obwohl freigegeben: x']),
    ('selbsttest_geraete', 'App ihr eigener Zeuge, Fachwort', {'_melder': 'integration', '_extra': {'zeuge': {'sperre': {'selbsttest': ['d2'], 'aus': {'d2': 'Selbsttest: gen24.felder.batteries anders'}}}}},
     ['Nach einem Update kennt die Steuerung einen Stand am Zusatzakku nicht -- Zusatzakku stellt']),
    ('selbsttest_geraete', 'App ihr eigener Zeuge', {'_melder': 'integration', '_extra': {'zeuge': {'sperre': {'selbsttest': ['d2'], 'aus': {'d2': 'Selbsttest: modus.optionen anders'}}}}},
     ['Nach einem Update kennt die Steuerung die Betriebsarten am Zusatzakku nicht -- Zusatzakku stellt nur noch den Grundzustand, bis ein Schalt-Test besteht']),
    ('treiber_kanal', 'App ihr eigener Zeuge', dict(_pl(treiber_status='OK'), _melder='integration', _extra={'zeuge': {'treiber_status': 'BEFUND: 1 von 1', 'treiber_befunde': [{'art': 'alt', 'text': 'Hausakku folgt der Vorgabe aus dem Plan nicht, obwohl freigegeben: x'}]}}), ['Hausakku folgt der Vorgabe aus dem Plan nicht, obwohl freigegeben: x']),
    ('treiber_kanal', 'der Rechner meldet: sein Zeuge zaehlt', dict(_pl(treiber_status='OK'), _extra={'zeuge': {'treiber_status': 'BEFUND: 1 von 1', 'treiber_befunde': [{'art': 'alt', 'text': 'Hausakku: x'}]}}), []),
    ('byd_schreibt', '1 Fehler', {'aus.byd_manager_modus': {'a': {'schreibfehler_folge': 1}}}, []),
    ('byd_schreibt', '2 Fehler', {'aus.byd_manager_modus': {'a': {'schreibfehler_folge': 2, 'schreibfehler_seit': '2026-11-10T10:15:00+01:00', 'schreibfehler_letzter': 'Modbus 503'}}},
     ['BYD-Manager schreibt nicht: 2 scharfe Laeufe in Folge mit Gen24-Fehler (seit 10:15): Modbus 503']),
    ('byd_schreibt', 'ohne Zaehler', {'aus.byd_manager_modus': {'a': {'schreibfehler_folge': DEL}}}, []),
    ('byd_schreibt', 'Manager tot', {'aus.byd_manager_modus': {'s': 'unavailable', 'a': {'schreibfehler_folge': 5}}}, []),
    ('wetter_vorrat', 'knapp 6 h', {'aus.waermeplan_48h': {'a': {'wetter_quelle': 'Speicher', 'wetter_reicht_bis': '{T+21540}', 'wetter_stand': '{T-7200}'}}},
     ['Wetter-Vorrat reicht nur noch bis 10.11. 17:34 -- der Wetterdienst ist seit 10.11. 09:35 nicht erreichbar']),
    ('wetter_vorrat', '6 h', {'aus.waermeplan_48h': {'a': {'wetter_quelle': 'Speicher', 'wetter_reicht_bis': '{T+21600}'}}}, []),
    ('wetter_vorrat', 'Dienst', {'aus.waermeplan_48h': {'a': {'wetter_quelle': 'Dienst', 'wetter_reicht_bis': '{T+60}'}}}, []),
    ('wetter_vorrat', 'kein Plan', {'aus.waermeplan_48h': {'a': {'wetter_quelle': 'Speicher', 'wetter_reicht_bis': '{T+60}'}}, 'aus.verteiler': {'lu': 2760}}, []),
    ('waermeplan', 'ohne Zeitstempel', {'aus.waermeplan_48h': {'a': {'publiziert_um': DEL}}}, ['Waermeplan ohne Zeitstempel ({e:aus.waermeplan_48h})']),
    ('waermeplan', 'ohne Zeitstempel im Anlauf', {'aus.waermeplan_48h': {'a': {'publiziert_um': DEL}}, 'anlauf': {'lc': 900}}, []),
    ('waermeplan', 'ohne Puffer und Waermepumpe', {'aus.waermeplan_48h': None, 'aus.verteiler': {'a': {'status': 'OK \u00b7 ohne puffer, waermepumpe, heizstab: Groesse null'}}}, []),
    ('waermeplan', 'ohne Puffer und Waermepumpe, Punkt statt Mittelpunkt', {'aus.waermeplan_48h': None, 'aus.verteiler': {'a': {'status': 'OK . ohne puffer, waermepumpe: Groesse null'}}}, []),
    ('waermeplan', 'ohne Puffer, mit Waermepumpe, nie ein Plan', {'aus.waermeplan_48h': None, 'aus.verteiler': {'a': {'status': 'OK \u00b7 ohne puffer: Groesse null'}}}, []),
    ('waermeplan', 'ohne Puffer, mit Waermepumpe, Sensor da', {'aus.waermeplan_48h': {'a': {'publiziert_um': DEL}}, 'aus.verteiler': {'a': {'status': 'OK \u00b7 ohne puffer: Groesse null'}}}, ['Die Aussentemperatur fuer den Plan fehlt gerade -- ']),
    ('waermeplan', 'mit Puffer, nie ein Plan', {'aus.waermeplan_48h': None, 'aus.verteiler': {'a': {'status': 'OK \u00b7 ohne hausakku, waermepumpe: Groesse null'}}}, ['Waermeplan ohne Zeitstempel ({e:aus.waermeplan_48h})']),
    ('waermeplan', 'still, auch ohne Puffer und Waermepumpe', {'aus.waermeplan_48h': {'a': {'publiziert_um': '{T-21660}'}}, 'aus.verteiler': {'a': {'status': 'OK . ohne puffer, waermepumpe: Groesse null'}}}, ['Die Aussentemperatur fuer den Plan ist seit 361 min nicht neu abgerufen']),
    ('waermeplan', '60 min', {'aus.waermeplan_48h': {'a': {'publiziert_um': '{T-3600}'}}}, []),
    ('waermeplan', '61 min', {'aus.waermeplan_48h': {'a': {'publiziert_um': '{T-3660}'}}}, ['Waermeplan still seit 61 min (Grenze 60)']),
    ('waermeplan', 'kein Plan', {'aus.waermeplan_48h': {'a': {'publiziert_um': '{T-9999}'}}, 'aus.verteiler': {'a': {'status': 'FEHLER'}}}, []),
    ('cron_puls', '1min 16', lambda t: _pl(puls={_job(t, '1min'): [16, 0]}), []),
    ('cron_puls', '1min 16.1', lambda t: _pl(puls={_job(t, '1min'): [16.1, 0]}), ['Cron {j:1min} ohne Lebenszeichen seit 16 min (Grenze 16)']),
    ('cron_puls', '5min 20.5', lambda t: _pl(puls={_job(t, '5min'): [20.5, 0]}), ['Cron {j:5min} ohne Lebenszeichen seit 20 min (Grenze 20)']),
    ('cron_puls', 'std 180', lambda t: _pl(puls={_job(t, 'std'): [180, 0]}), []),
    ('cron_puls', 'std 181', lambda t: _pl(puls={_job(t, 'std'): [181, 1]}), ['Cron {j:std} ohne Lebenszeichen seit 181 min (Grenze 180)']),
    ('cron_puls', 'tag 1500', lambda t: _pl(puls={_job(t, 'tag'): [1500, 0]}), []),
    ('cron_puls', 'tag 1501', lambda t: _pl(puls={_job(t, 'tag'): [1501, 0]}), ['Cron {j:tag} ohne Lebenszeichen seit 1501 min (Grenze 1500)']),
    ('cron_puls', 'blind', _pl(puls_status='FEHLER: ~/puls fehlt'), ['Cron-Lebenszeichen blind: FEHLER: ~/puls fehlt -- {n:puls_jobs} Cron-Jobs ohne Waechter']),
    ('cron_puls', 'kein Objekt', _pl(puls='kaputt'), ['Cron-Lebenszeichen blind: OK']),
    ('cron_puls', 'ohne Attribut', _pl(puls=DEL, puls_status='FEHLER'), []),
    ('cron_puls', 'Zeuge alt', lambda t: _pl(publiziert_um='{T-2760}', puls={_job(t, 'tag'): [9999, 0]}), []),
    ('cron_puls', 'Text statt Zahl', lambda t: _pl(puls={_job(t, 'tag'): ['init', 'init']}), []),
    ('cron_puls', 'drei Werte', lambda t: _pl(puls={_job(t, 'tag'): [9999, 0, 1]}), []),
    ('freigabe', 'eine Datei', _pl(freigaben_status='FEHLT: 1 von 13', freigaben_fehlen=['byd_manager/SCHARF_OK']),
     ['Freigabe fehlt: byd_manager/SCHARF_OK -- dieser Teil steuert nicht mehr {t:freigabe_klammer}']),
    ('freigabe', 'Treiber', _pl(freigaben_status='FEHLT: 2 von 13', freigaben_fehlen=['treiber/a', 'treiber/b']),
     ['Freigabe fehlt: treiber/a, treiber/b -- dieser Teil liest den Plan wieder auf dem alten Weg {t:freigabe_klammer}']),
    ('freigabe', 'ein Treiber', _pl(freigaben_status='FEHLT: 1 von 13', freigaben_fehlen=['treiber/a']), ['Freigabe fehlt: treiber/a -- dieser Teil liest den Plan wieder auf dem alten Weg']),
    ('freigabe', 'gemischt', _pl(freigaben_status='FEHLT', freigaben_fehlen=['treiber/a', 'x']), ['Freigabe fehlt: treiber/a, x -- dieser Teil steuert nicht mehr']),
    ('freigabe', 'Text', _pl(freigaben_status='FEHLT', freigaben_fehlen='a/b'), ['Freigabe fehlt: a/b -- dieser Teil steuert nicht mehr']),
    ('freigabe', 'leere Liste', _pl(freigaben_status='FEHLT', freigaben_fehlen=[]), ['Freigabe fehlt:  -- dieser Teil steuert nicht mehr']),
    ('freigabe', 'Zeuge alt', _pl(freigaben_status='FEHLT', freigaben_fehlen=['x'], publiziert_um='{T-2760}'), []),
    ('rollen', 'zwei', _pl(rollen_status='BEFUND: 2 von 40', rollen_befunde=['wp.el_w: fehlt', 'haus.eg_c']),
     ['Rolle wp.el_w: fehlt -- Zuordnung oder Quelle pruefen', 'Rollen: haus.eg_c ohne brauchbaren Wert -- die Liste steht im Zeugen (platte.py)']),
    ('rollen', 'eine', _pl(rollen_status='BEFUND: 1 von 40', rollen_befunde=['netz.w: unavailable']), ['Rolle netz.w: unavailable -- Zuordnung oder Quelle pruefen']),
    ('rollen', 'ohne Liste', _pl(rollen_status='BEFUND: 2 von 40', rollen_befunde=[]), ['Rollen: BEFUND: 2 von 40 -- welche, steht nicht im Zeugen (platte.py)']),
    ('rollen', 'im Anlauf', dict(_pl(rollen_status='BEFUND: 1', rollen_befunde=['a: b']), anlauf={'lc': 900}), []),
    ('ausfall', 'Netz fehlt', {'netz.w': None}, ['Ausfall: {e:netz.w} fehlt -- Netzzaehler (Gen24)']),
    ('ausfall', 'Netz fehlt im Anlauf', {'netz.w': None, 'anlauf': {'lc': 900}}, []),
    ('ausfall', 'Netz 120 min', {'netz.w': {'s': 'unavailable', 'lc': 7200}}, []),
    ('ausfall', 'Netz 121 min', {'netz.w': {'s': 'unavailable', 'lc': 7260}}, ['Ausfall: {e:netz.w} unavailable seit 121 min (Grenze 120) -- Netzzaehler']),
    ('ausfall', 'EcoFlow-Modus', {'d2.modus': {'s': 'unknown', 'lc': 7260}}, ['Ausfall: {e:d2.modus} unknown seit 121 min (Grenze 120) -- EcoFlow-Modus']),
    ('ausfall', 'EcoFlow schlaeft', {'d2.modus': {'s': 'unknown', 'lc': 7260}, 'd2.status': {'s': 'offline'}, 'd2.soc': {'s': '20'}}, []),
    ('ausfall', 'ohne Zusatzakku', {'d2.modus': {'s': 'unknown', 'lc': 7260}, 'aus.verteiler': {'a': {'delta2_status': 'AUS: kein Zusatzakku'}}}, []),
    ('ausfall', 'Ladegrenze fehlt', {'d2.ladegrenze': None}, ['Ausfall: {e:d2.ladegrenze} fehlt -- EcoFlow-Ladegrenze']),
    ('ecoflow_schreibt', '2 Fehler', {'ecoflow_ziel_modus': {'a': {'schreibfehler_folge': 2, 'schreibfehler_seit': '2026-11-10T10:15:00+01:00', 'schreibfehler_letzter': 'Modus E1'}}},
     ['EcoFlow-Manager schreibt nicht: 2 scharfe Laeufe in Folge mit Schreibfehler (seit 10:15): Modus E1']),
    ('ecoflow_schreibt', 'unavailable', {'ecoflow_ziel_modus': {'a': {'schreibfehler_folge': 3, 'schreibfehler_letzter': 'x Unavailable'}}}, []),
    ('ecoflow_schreibt', '1 Fehler', {'ecoflow_ziel_modus': {'a': {'schreibfehler_folge': 1}}}, []),
    ('ecoflow_schreibt', 'alter Sensor', {'ecoflow_ziel_modus': None, 'ecoflow_modus_alt': {'s': 'ok', 'a': {'schreibfehler_folge': 2}}}, ['EcoFlow-Manager schreibt nicht: 2 ']),
    ('ecoflow_schreibt', 'Ziel tot', {'ecoflow_ziel_modus': {'s': 'unknown'}, 'ecoflow_modus_alt': {'s': 'ok', 'a': {'schreibfehler_folge': 2}}}, []),
    ('ha_fehler', 'vor 10 min', {'ha_fehler': {'s': '1', 'a': {'letzter': '{H-600} Fehler in x'}}}, ['Fehler in der Steuerung um 11:25 (1 heute): Fehler in x -- Einzelheiten in ha core logs']),
    ('ha_fehler', 'vor 60 min', {'ha_fehler': {'s': '2', 'a': {'letzter': '{H-3600} y'}}}, ['Fehler in der Steuerung um 10:35 (2 heute): y']),
    ('ha_fehler', 'vor 61 min', {'ha_fehler': {'s': '2', 'a': {'letzter': '{H-3660} y'}}}, []),
    ('ha_fehler', 'in 1 min', {'ha_fehler': {'s': '1', 'a': {'letzter': '{H+60} y'}}}, ['Fehler in der Steuerung um 11:36']),
    ('ha_fehler', 'in 2 min', {'ha_fehler': {'s': '1', 'a': {'letzter': '{H+120} y'}}}, []),
    ('ha_fehler', 'gestern', {'ha_fehler': {'s': '1', 'a': {'tag': '{D-1}', 'letzter': '{H-600} y'}}}, []),
    ('ha_fehler', 'null', {'ha_fehler': {'s': '0', 'a': {'letzter': '{H-600} y'}}}, []),
    ('ha_fehler', 'ohne Uhrzeit', {'ha_fehler': {'s': '1', 'a': {'letzter': 'Fehler'}}}, []),
    ('lastprofil', 'FEHLER', {'aus.zeitreihe_plan_48h': {'a': {'last_quelle': 'FEHLER: x'}}}, ['Lastprofil der Planung gestoert: FEHLER: x -- die 48-h-Reihe']),
    ('lastprofil', 'OK', {'aus.zeitreihe_plan_48h': {'a': {'last_quelle': 'OK'}}}, []),
    ('lastprofil', 'ZU WENIG', {'aus.zeitreihe_plan_48h': {'a': {'last_quelle': 'ZU WENIG: Startprofil'}}}, []),
    ('lastprofil', 'OKAY', {'aus.zeitreihe_plan_48h': {'a': {'last_quelle': 'OKAY'}}}, ['Lastprofil der Planung gestoert: OKAY']),
    ('lastprofil', 'alter Plan', {'aus.zeitreihe_plan_48h': {'a': {'last_quelle': 'FEHLER', 'publiziert_um': '{T-2760}'}}}, []),
    ('lastprofil', 'ohne Attribut', {'aus.zeitreihe_plan_48h': {'a': {'last_quelle': DEL}}}, []),
    ('motor_schweigt', 'Text', {'motor_schweigt': {'s': 'on', 'a': {'text': 'Motor antwortet nicht seit 11:10 -- Akkus im Grundzustand'}}},
     ['Motor antwortet nicht seit 11:10 -- Akkus im Grundzustand']),
    ('motor_schweigt', 'ohne Text', {'motor_schweigt': {'s': 'on', 'a': {'seit': '{T-3600}'}}}, ['Motor antwortet nicht seit 10:35']),
    ('motor_schweigt', 'Text ein Zeichen', {'motor_schweigt': {'s': 'on', 'a': {'text': 'X'}}}, ['X']),
    ('motor_schweigt', 'leerer Text', {'motor_schweigt': {'s': 'on', 'a': {'text': '', 'seit': '{T-60}'}}}, ['Motor antwortet nicht seit 11:34']),
    ('motor_schweigt', 'ohne seit', {'motor_schweigt': {'s': 'on'}}, ['Motor antwortet nicht seit ?']),
    ('motor_schweigt', 'aus', {'motor_schweigt': {'s': 'off', 'a': {'text': 'x'}}}, []),
    ('kein_plan', 'Folge des Motors', {'motor_schweigt': {'s': 'on'}, 'aus.verteiler': {'lu': 2760}}, []),
    ('lxc_frische', 'Folge des Motors', {'motor_schweigt': {'s': 'on'}, 'byd_pool': {'a': {'lauf': '{T-2760}'}}}, []),
    ('lxc_zeuge', 'kein Folge des Motors', {'motor_schweigt': {'s': 'on'}, 'aus.platte_frei': {'a': {'publiziert_um': '{T-2760}'}}}, ['LXC-Zeuge platte.py still']),
    ('deckel_zeuge', 'Folge des Motors', {'motor_schweigt': {'s': 'on'}, 'aus.deckel_zeuge': {'s': '{T-2760} | OK'}}, []),
    ('deckel_zeuge', 'meldet trotz Motor', {'motor_schweigt': {'s': 'on'}, 'aus.deckel_zeuge': {'s': '{T-60} | FEHLER'}}, ['Deckel-Zeuge meldet: ']),
    ('waermeplan', 'Folge des Motors', {'motor_schweigt': {'s': 'on'}, 'aus.waermeplan_48h': {'a': {'publiziert_um': '{T-3660}'}}}, []),
]

def _bm(**a):
    return {'aus.byd_manager_modus': {'a': a}}


def _mit(*ds):
    r = {}
    for d in ds:
        for k, v in d.items():
            if k in r and isinstance(v, dict) and isinstance(r[k], dict) and 'a' in v and 'a' in r[k]:
                r[k] = dict(r[k], **{kk: vv for kk, vv in v.items() if kk != 'a'}, a=dict(r[k]['a'], **v['a']))
            else:
                r[k] = v
    return r


ADR = _bm(auto_deckel_betrieb='scharf-rueckfall', auto_deckel_grund='evcc tot')
BYR = _bm(verteiler_betrieb='scharf-rueckfall', verteiler_grund='Plan alt')
T_AB = 'Hausakku folgt der Vorgabe aus dem Plan nicht, obwohl freigegeben: z'
EV = {'status': 'OK', 'stand': '{T-60}', 'steuerbar': True}
EVT = 'evcc kann den Hausakku mitsteuern, dann steuern zwei am selben Akku -- '
LF = {'luefter_politik': {'a': {'urteil': 'an | Bedarf'}}, 'luefter_aktor': {'s': 'off', 'lc': 1200}, '_vorher': {'luefter_soll_seit': '{T-1200}'}}
NZ = {'wp_netzbezug_dauer': {'s': 'on', 'lc': 900}, 'wp_netzbezug_leistung': {'s': '800'}}
KS = {'wp_letzte_sitzung': {'s': '12.3', 'a': {'start': '{T-2000}', 'ende': '{T-1262}'}}}
KO = {'wp_letzter_verdichterlauf': {'s': '8.5', 'a': {'start': '{T-1500}', 'ende': '{T-990}', 'sg4_an': False}}}

FAELLE += [   # WAECHTER_V3: Gruppe B (Vortakt/Merker in _vorher) und C (_ce)
    ('isg_entry', 'geladen', {'_ce': 'loaded'}, []),
    ('isg_entry', 'Fehler beim Einrichten', {'_ce': 'setup_error'}, ['Waermepumpe: Ihre Verbindung zu Home Assistant laesst sich nicht herstellen (Fehler beim Einrichten)']),
    ('isg_entry', 'Entry fehlt', {'_ce': '-'}, ['Waermepumpe: Ihre Verbindung zu Home Assistant fehlt']),
    ('isg_entry', 'nicht gelesen', {'_ce': '?'}, 'np'),
    ('auto_deckel_rueckfall', 'scharf', {}, []),
    ('auto_deckel_rueckfall', 'Rueckfall bei frischem Plan', ADR, ['Auto-Deckel scharf, aber im Rueckfall (evcc tot) -- beim Laden sperrt F1']),
    ('auto_deckel_rueckfall', 'ohne Grund', _bm(auto_deckel_betrieb='scharf-rueckfall'), ['Auto-Deckel scharf, aber im Rueckfall (None)']),
    ('auto_deckel_rueckfall', 'Anlauf 20 min', _mit(ADR, {'anlauf': {'lc': 1200}}), []),
    ('auto_deckel_rueckfall', 'Anlauf 21 min', _mit(ADR, {'anlauf': {'lc': 1260}}), ['Auto-Deckel scharf, aber im Rueckfall']),
    ('auto_deckel_rueckfall', 'ohne Anlauf-Marker', _mit(ADR, {'anlauf': None}), ['Auto-Deckel scharf, aber im Rueckfall']),
    ('auto_deckel_rueckfall', 'Plan 20 min alt', _mit(ADR, {'aus.verteiler': {'lu': 1200}}), ['Auto-Deckel scharf, aber im Rueckfall']),
    ('auto_deckel_rueckfall', 'Plan 21 min alt, neu', _mit(ADR, {'aus.verteiler': {'lu': 1260}}), []),
    ('auto_deckel_rueckfall', 'Plan 21 min alt, stand schon', _mit(ADR, {'aus.verteiler': {'lu': 1260}, '_vorher': {'befunde': ['Auto-Deckel scharf, aber im Rueckfall (x) -- y']}}),
     ['Auto-Deckel scharf, aber im Rueckfall']),
    ('auto_deckel_rueckfall', 'kein Plan', _mit(ADR, {'aus.verteiler': {'lu': 2760}}), []),
    ('auto_deckel_rueckfall', 'Hausakku gesperrt', _mit(ADR, _sp(aus={'hausakku': 'aus'})), []),
    ('auto_deckel_rueckfall', 'Nachlauf Hausakku', _mit(ADR, _sp(nachlauf=['hausakku'])), []),
    ('auto_deckel_rueckfall', 'Not-Aus', _mit(ADR, _sp(not_aus_seit='{T-600}')), []),
    ('auto_deckel_rueckfall', 'nur Zusatzakku gesperrt', _mit(ADR, _sp(aus={'d2': 'aus'})), ['Auto-Deckel scharf, aber im Rueckfall']),
    ('byd_rueckfall', 'Rueckfall bei frischem Plan', BYR, ['BYD-Manager im Rueckfall: Plan alt -- Drossel und Entlade-Grenze ohne Plan']),
    ('byd_rueckfall', 'Anlauf 15 min', _mit(BYR, {'anlauf': {'lc': 900}}), []),
    ('byd_rueckfall', 'Anlauf 16 min', _mit(BYR, {'anlauf': {'lc': 960}}), ['BYD-Manager im Rueckfall: Plan alt']),
    ('byd_rueckfall', 'Plan 21 min alt, neu', _mit(BYR, {'aus.verteiler': {'lu': 1260}}), []),
    ('byd_rueckfall', 'Plan 21 min alt, stand schon', _mit(BYR, {'aus.verteiler': {'lu': 1260}, '_vorher': {'befunde': ['BYD-Manager im R' + 'ueckfall: q']}}),
     ['BYD-Manager im Rueckfall: Plan alt']),
    ('byd_rueckfall', 'kein Plan', _mit(BYR, {'aus.verteiler': {'lu': 2760}}), []),
    ('byd_rueckfall', 'Hausakku gesperrt', _mit(BYR, _sp(aus={'hausakku': 'aus'})), []),
    ('byd_rueckfall', 'Grund lang', _bm(verteiler_betrieb='scharf-rueckfall-x', verteiler_grund='g' * 150), ['BYD-Manager im Rueckfall: ' + 'g' * 100 + ' -- Drossel']),
    ('byd_rueckfall', 'Manager tot', {'aus.byd_manager_modus': {'s': 'unavailable', 'a': {'verteiler_betrieb': 'scharf-rueckfall'}}}, []),
    ('treiber_kanal', 'Zeuge OK', _pl(treiber_status='OK'), []),
    ('treiber_kanal', 'BEFUND ohne Liste', _pl(treiber_status='BEFUND: x'), ['Vorgabe aus dem Plan: BEFUND: x -- welches Geraet ihr nicht folgt']),
    ('treiber_kanal', 'ein Eintrag', _pl(treiber_status='BEFUND', treiber_befunde=[{'art': 'abweichung', 'text': T_AB}]), [T_AB]),
    ('treiber_kanal', 'Eintrag unlesbar', _pl(treiber_status='BEFUND', treiber_befunde=[5]), ['Vorgabe aus dem Plan: ein Eintrag des Zeugen ist nicht lesbar']),
    ('treiber_kanal', 'Eintrag ohne Text', _pl(treiber_status='BEFUND', treiber_befunde=[{'art': 'abweichung', 'text': ''}]), ['Vorgabe aus dem Plan: ein Eintrag des Zeugen ist nicht lesbar']),
    ('treiber_kanal', 'leere Liste', _pl(treiber_status='BEFUND: y', treiber_befunde=[]), ['Vorgabe aus dem Plan: BEFUND: y']),
    ('treiber_kanal', 'Plan juenger als der Zeuge', _pl(treiber_status='BEFUND', publiziert_um='{T-600}', treiber_befunde=[{'art': 'plan', 'text': 'Die Vorgabe aus dem Plan kommt nicht an: h'}]), []),
    ('treiber_kanal', 'Plan juenger, stand schon', _mit(_pl(treiber_status='BEFUND', publiziert_um='{T-600}', treiber_befunde=[{'art': 'plan', 'text': 'Die Vorgabe aus dem Plan kommt nicht an: h'}]),
                                                         {'_vorher': {'befunde': ['Die Vorgabe aus dem Plan kommt nicht an: alt']}}), ['Die Vorgabe aus dem Plan kommt nicht an: h']),
    ('treiber_kanal', 'Plan 21 min alt', _mit(_pl(treiber_status='BEFUND', treiber_befunde=[{'art': 'plan', 'text': 'Die Vorgabe aus dem Plan kommt nicht an: h'}]),
                                              {'aus.verteiler': {'lu': 1260}}), []),
    ('treiber_kanal', 'Folge eines Befunds', _mit(BYR, _pl(treiber_status='BEFUND', treiber_befunde=[{'art': 'rueckfall', 'text': 'Hausakku stellt nach Sicherheitsregeln: r', 'folge': ['BYD-Manager im Rueckfall']}])), []),
    ('treiber_kanal', 'Folge eines still gesetzten', _mit(BYR, {'aus.verteiler': {'lu': 1260}}, _pl(treiber_status='BEFUND', publiziert_um='{T-60}',
                                                          treiber_befunde=[{'art': 'rueckfall', 'text': 'Hausakku stellt nach Sicherheitsregeln: r', 'folge': ['BYD-Manager im Rueckfall']}])), []),
    ('treiber_kanal', 'Folge, die nicht steht', _pl(treiber_status='BEFUND', treiber_befunde=[{'art': 'rueckfall', 'text': 'Hausakku stellt nach Sicherheitsregeln: r', 'folge': ['BYD-Manager im Rueckfall']}]),
     ['Hausakku stellt nach Sicherheitsregeln: r']),
    ('treiber_kanal', 'Folge im eigenen Kanal', _pl(treiber_status='BEFUND', treiber_befunde=[{'art': 'abweichung', 'text': 'Ladeziel folgt der Vorgabe aus dem Plan nicht, obwohl freigegeben: a'},
                                                                                            {'art': 'rueckfall', 'text': 'Zusatzakku stellt nach Sicherheitsregeln: b', 'folge': ['Ladeziel folgt']}]),
     ['Ladeziel folgt der Vorgabe aus dem Plan nicht']),
    ('treiber_kanal', 'Stellweg gesperrt', _mit(_sp(aus={'hausakku': 'aus'}), _pl(treiber_status='BEFUND', treiber_befunde=[{'art': 'rueckfall', 'stellweg': 'hausakku', 'text': 'Hausakku stellt nach Sicherheitsregeln: r'}])), []),
    ('treiber_kanal', 'zwei Stellwege, einer gesperrt', _mit(_sp(aus={'hausakku': 'aus'}), _pl(treiber_status='BEFUND', treiber_befunde=[{'art': 'rueckfall', 'stellweg': 'hausakku+d2', 'text': 'Hausakku stellt nach Sicherheitsregeln: r'}])),
     ['Hausakku stellt nach Sicherheitsregeln: r']),
    ('treiber_kanal', 'Not-Aus', _mit(_sp(not_aus_seit='{T-600}'), _pl(treiber_status='BEFUND', treiber_befunde=[{'art': 'ohne_ziel', 'stellweg': 'd2', 'text': 'Zusatzakku stellt nach Sicherheitsregeln: n'}])), []),
    ('treiber_kanal', 'Abweichung trotz Not-Aus', _mit(_sp(not_aus_seit='{T-600}'), _pl(treiber_status='BEFUND', treiber_befunde=[{'art': 'abweichung', 'stellweg': 'd2', 'text': 'Zusatzakku folgt der Vorgabe aus dem Plan nicht, obwohl freigegeben: n'}])),
     ['Zusatzakku folgt der Vorgabe']),
    ('treiber_kanal', 'Anlauf', _mit({'anlauf': {'lc': 600}}, _pl(treiber_status='BEFUND: x')), []),
    ('treiber_kanal', 'Zeuge alt', _pl(treiber_status='BEFUND: x', publiziert_um='{T-2760}'), []),
    ('evcc_hut', 'nicht steuerbar', _pl(evcc_hut=dict(EV, steuerbar=False, automatik='battery', optimizer=True)), []),
    ('evcc_hut', 'Optimierer steuert', _pl(evcc_hut=dict(EV, automatik='battery', optimizer=True)), [EVT + 'der evcc-Optimierer steuert den Hausakku automatisch -- in evcc']),
    ('evcc_hut', 'Automatik ohne Optimierer', _pl(evcc_hut=dict(EV, automatik='full', optimizer=False)), [EVT + 'die Automatik des evcc-Optimierers ist eingestellt']),
    ('evcc_hut', 'Automatik unbekannt', _pl(evcc_hut=dict(EV, automatik='x', optimizer=True)), [EVT + 'der evcc-Optimierer steuert automatisch (Stufe unbekannt)']),
    ('evcc_hut', 'Optimierer an, Automatik fehlt', _pl(evcc_hut=dict(EV, optimizer=True)), [EVT + 'der evcc-Optimierer ist an']),
    ('evcc_hut', 'Automatik off', _pl(evcc_hut=dict(EV, automatik='off', optimizer=True)), []),
    ('evcc_hut', 'fuenf Gruende', _pl(evcc_hut=dict(EV, netzlade_grenze=0.2, entladesperre=True, modus_extern='hold', netz_entladen=True)),
     [EVT + 'evcc laedt den Hausakku aus dem Netz, sobald der Strom billig genug ist, evcc sperrt das Entladen des Hausakkus beim schnellen oder geplanten Laden des Autos, '
      'ein anderes Programm stellt den Hausakku ueber evcc auf halten, evcc darf den Hausakku ins Netz entladen -- in evcc']),
    ('evcc_hut', 'der Rechner liest evcc selbst, die App auch', dict(_pl(evcc_hut=dict(EV)), **_EA({'akku': True, 'hut': dict(EV, entladesperre=True)})), []),
    ('evcc_hut', 'nur die App liest evcc', _EA({'akku': True, 'hut': dict(EV, entladesperre=True)}), [EVT + 'evcc sperrt das Entladen des Hausakkus beim schnellen oder geplanten Laden des Autos']),
    ('evcc_hut', 'nur die App liest evcc, den Akku stellt sie nicht', _EA({'akku': False, 'hut': dict(EV, entladesperre=True)}), []),
    ('evcc_hut', 'Modus unbekannt', _pl(evcc_hut=dict(EV, modus_extern='Laber')), [EVT + 'ein anderes Programm stellt den Hausakku ueber evcc (Modus unbekannt)']),
    ('evcc_hut', 'Modus leer', _pl(evcc_hut=dict(EV, modus_extern='unknown')), []),
    ('evcc_hut', 'Baustein aus', _pl(evcc_hut={'status': 'AUS: kein Auto'}), []),
    ('evcc_hut', 'Lesung 16 min alt, ohne Vortakt', _pl(evcc_hut=dict(EV, stand='{T-960}', automatik='battery', optimizer=True)), []),
    ('evcc_hut', 'Lesung 15 min alt', _pl(evcc_hut=dict(EV, stand='{T-900}', automatik='battery', optimizer=True)), [EVT]),
    ('evcc_hut', 'HALTEN: stand und war reif', _mit(_pl(evcc_hut={'status': 'FEHLER: evcc weg'}),
                                                   {'_vorher': {'befunde': [EVT + 'alt -- in evcc abschalten oder bewusst so lassen'], 'befund_reif': [EVT[:40]]}}), [EVT + 'alt']),
    ('evcc_hut', 'HALTEN: stand, aber nicht reif', _mit(_pl(evcc_hut={'status': 'FEHLER: evcc weg'}), {'_vorher': {'befunde': [EVT + 'alt'], 'befund_reif': []}}), []),
    ('evcc_hut', 'Zeuge alt', _pl(evcc_hut=dict(EV, automatik='battery', optimizer=True), publiziert_um='{T-2760}'), []),
    ('luefter_folge', 'Soll an, Aktor aus 20 min', LF, ['Luefter folgt der Politik nicht: Soll an seit 20 min, Aktor aus seit 20 min']),
    ('luefter_folge', 'Aktor aus 15 min', _mit(LF, {'luefter_aktor': {'s': 'off', 'lc': 900}}), []),
    ('luefter_folge', 'Aktor und Soll 16 min', _mit(LF, {'luefter_aktor': {'s': 'off', 'lc': 960}, '_vorher': {'luefter_soll_seit': '{T-960}'}}), ['Luefter folgt der Politik nicht: Soll an seit 16 min']),
    ('luefter_folge', 'Soll seit 15 min', _mit(LF, {'_vorher': {'luefter_soll_seit': '{T-900}'}}), []),
    ('luefter_folge', 'ohne Merker', _mit(LF, {'_vorher': {}}), []),
    ('luefter_folge', 'Automatik aus', _mit(LF, {'luefter_automatik': {'s': 'off'}}), []),
    ('luefter_folge', 'Tor sperrt', _mit(LF, {'luefter_tor': {'a': {'sperre': 'true'}}}), []),
    ('luefter_folge', 'Aktor an', _mit(LF, {'luefter_aktor': {'s': 'on', 'lc': 1200}}), []),
    ('luefter_folge', 'Grund 2 Kreisfolge', _mit(LF, {'luefter_politik': {'a': {'urteil': 'aus | nein'}}, 'luefter_kreisfolge': {'a': {'urteil': 'an|k'}}}), ['Luefter folgt der Politik nicht']),
    ('luefter_folge', 'Grund 3 alt', _mit(LF, {'luefter_politik': {'a': {'urteil': 'aus'}}, 'luefter_ueberschuss': {'lu': 960, 'a': {'urteil': 'an'}}}), []),
    ('luefter_folge', 'Politik eingefroren', _mit(LF, {'luefter_politik': {'lu': 960}}), []),
    ('luefter_folge', 'Grund 3 Ueberschuss', _mit(LF, {'luefter_politik': {'a': {'urteil': 'aus'}}, 'luefter_ueberschuss': {'a': {'urteil': 'an'}}}), ['Luefter folgt der Politik nicht']),
    ('luefter_folge', 'ohne Grund 3', _mit(LF, {'luefter_ueberschuss': None}), ['Luefter folgt der Politik nicht']),
    ('luefter_folge', 'ohne Tor', _mit(LF, {'luefter_tor': None}), []),
    ('wp_zieht_netz', 'Netzbezug 15 min', NZ, ['WP zieht Netz: 800 W, ueber 300 W seit ']),
    ('wp_zieht_netz', 'aus', _mit(NZ, {'wp_netzbezug_dauer': {'s': 'off'}}), []),
    ('wp_zieht_netz', 'Holz aus und Plan ja', _mit(NZ, {'regler.holz_aus_bis': {'a': {'timestamp': '{E+86400}'}}, 'aus.verteiler': {'a': {'wp_freigabe_netz': 'ja'}}}), []),
    ('wp_zieht_netz', 'Holz aus, naechstes Viertel ja', _mit(NZ, {'regler.holz_aus_bis': {'a': {'timestamp': '{E+86400}'}}, 'aus.verteiler': {'a': {'wp_freigabe_netz_naechste': 'ja'}}}), []),
    ('wp_zieht_netz', 'Holz aus, Plan nein', _mit(NZ, {'regler.holz_aus_bis': {'a': {'timestamp': '{E+86400}'}}, 'aus.verteiler': {'a': {'wp_freigabe_netz': 'nein'}}}), ['WP zieht Netz']),
    ('wp_zieht_netz', 'Plan ja ohne Holz aus', _mit(NZ, {'aus.verteiler': {'a': {'wp_freigabe_netz': 'ja'}}}), ['WP zieht Netz']),
    ('wp_zieht_netz', 'Holz aus 32 Tage voraus', _mit(NZ, {'regler.holz_aus_bis': {'a': {'timestamp': '{E+2764800}'}}, 'aus.verteiler': {'a': {'wp_freigabe_netz': 'ja'}}}), ['WP zieht Netz']),
    ('wp_zieht_netz', 'Urlaub und Plan ja', _mit(NZ, U_AN, {'aus.verteiler': {'a': {'wp_freigabe_netz': 'ja'}}}), []),
    ('wp_zieht_netz', 'Plan alt', _mit(NZ, {'regler.holz_aus_bis': {'a': {'timestamp': '{E+86400}'}}, 'aus.verteiler': {'a': {'wp_freigabe_netz': 'ja', 'stand': '{T-1860}'}}}), ['WP zieht Netz']),
    ('wp_zieht_netz', 'Merker vor 30 min', _mit(NZ, {'_vorher': {'netz_ok_zuletzt': '{T-1800}'}}), []),
    ('wp_zieht_netz', 'Merker vor 31 min', _mit(NZ, {'_vorher': {'netz_ok_zuletzt': '{T-1860}'}}), ['WP zieht Netz']),
    ('wp_kurzlauf', 'kurze Sitzung frisch', KS, ['WP Kurzlauf: Sitzung 12.3 min (']),
    ('wp_kurzlauf', 'kurze Sitzung vor 61 min', _mit(KS, {'wp_letzte_sitzung': {'a': {'ende': '{T-3660}'}}}), []),
    ('wp_kurzlauf', 'Sitzung 30 min', _mit(KS, {'wp_letzte_sitzung': {'s': '30.0'}}), []),
    ('wp_kurzlauf', 'Start kurz nach HA-Start', _mit(KS, {'_vorher': {'letzter_start': '{T-2300}'}}), []),
    ('wp_kurzlauf', 'Start 11 min nach HA-Start', _mit(KS, {'_vorher': {'letzter_start': '{T-2700}'}}), ['WP Kurzlauf: Sitzung']),
    ('wp_kurzlauf', 'Start genau 600 s nach HA-Start', _mit(KS, {'_vorher': {'letzter_start': '{T-2600}'}}), []),
    ('wp_kurzlauf', 'Start 601 s nach HA-Start', _mit(KS, {'_vorher': {'letzter_start': '{T-2601}'}}), ['WP Kurzlauf: Sitzung']),
    ('wp_kurzlauf', 'Sitzung unlesbar', _mit(KS, {'wp_letzte_sitzung': {'s': 'unknown'}}), []),
    ('wp_kurzlauf', 'ohne SG4', KO, ['WP Kurzlauf ohne SG4: Verdichter 8.5 min (']),
    ('wp_kurzlauf', 'ohne SG4, aber SG4 an', _mit(KO, {'wp_letzter_verdichterlauf': {'a': {'sg4_an': True}}}), []),
    ('wp_kurzlauf', 'ohne SG4 in der Sitzung', _mit(KO, {'wp_letzte_sitzung': {'a': {'ende': '{T-1460}'}}}), []),
    ('wp_kurzlauf', 'beides', _mit(KS, {'wp_letzter_verdichterlauf': {'s': '8.5', 'a': {'start': '{T-1100}', 'ende': '{T-590}', 'sg4_an': False}}}),
     ['WP Kurzlauf: Sitzung', 'WP Kurzlauf ohne SG4']),
]

BYR_T = 'BYD-Manager im Rueckfall: Plan alt -- Drossel und Entlade-Grenze ohne Plan'
K_BYR = merk_schluessel(BYR_T)
T_AB2 = 'Hausakku folgt der Vorgabe aus dem Plan nicht, obwohl freigegeben: '
ROL = _pl(rollen_status='BEFUND: 1', rollen_befunde=['pv.w: tot (unavailable)'])

# WAECHTER_V3: Reife (befund_merk/befund_reif/befund_neu) -- (Fall, Aenderungen mit Vortakt, Erwartung (Merker, reif, neu)); das Gate vergleicht dazu je Lage mit dem YAML

def _et(mods=None, hell=None, wer='integration', **vorher):   # EINGANG_TOT_V1: ein Haus ohne Rechner mit gesunden Werten, dazu die Aenderungen des Falls; hell = Minuten seit Sonnenaufgang
    m = {k: {'s': '20', 'a': {'unit_of_measurement': 'W'}} for _n, _f, R in EINGANG_TEILE for k in R}
    m.update({'pv.w': {'s': '0', 'lc': 9000, 'a': {'unit_of_measurement': 'W'}}, 'akku.lade_w': {'s': '0', 'a': {'unit_of_measurement': 'W'}}, 'akku.entlade_w': {'s': '0', 'a': {'unit_of_measurement': 'W'}},
              'aus.verteiler': {'a': {'auto_ladung': 'OK'}}, 'aus.zeitreihe_plan_48h': {}, '_melder': wer, '_vorher': vorher,
              '_roh': {'sun' + '.sun': {'s': 'below_horizon' if hell is None else 'above_horizon', 'lc': 20000 if hell is None else hell * 60,
                                          'a': {'next_rising': '{T+40000}' if hell is None else '{T%+d}' % (86400 - hell * 60), 'next_setting': '{T%+d}' % (66400 if hell is None else 28800 - hell * 60)}}}})
    m.update(mods or {})
    return m


_U = {'s': 'unavailable', 'lc': 7260}   # tot seit 121 min
_S = 'Keine Werte seit 10.11. 09:34: '
_W, _KW = {'unit_of_measurement': 'W'}, {'unit_of_measurement': 'kW'}
_EV = {'aus.verteiler': {'a': {'auto_ladung': EVCC_TOT + ' (x)'}}}
_PV = 'sensor' + '.k_pv_w'
_NT = {'netz_takt': {'ab': '{E-200000}', 'sendet': {'neu': '{E-660}', 'pausen': {'99999': 200}}, 'wert': {'neu': None, 'pausen': {}}}}
_PE = lambda art, seit: {'aus.zeitreihe_plan_48h': {'a': {'pv_ersatz': {'art': art, 'seit': seit}}}}
_PQ = lambda q, bis=None: {'aus.zeitreihe_plan_48h': {'a': {'preis_quelle': q, 'preis_bis': bis, 'publiziert_um': '{T-60}'}}}
_DA = {'evcc': '{E-60}'}
_ST = lambda **k: {'steht': dict({'quellen': {}, 'gruppen': [], 'akku': ['20', 0.0], 'um': '{E-300}'}, **k)}
_HA = lambda s_, stand=30: {'_extra': {'geraete': [{'id': 'wp', 'name': 'Waermepumpe', 'kanal': {'stand': '{T-%d}' % stand, 'am_geraet_aus': '{T-%d}' % s_}}]}}
_AB = lambda s_: {'akku.soc': {'s': 'unavailable'}, 'aus.verteiler': {'a': {'status': 'OK', 'akku_blind': 'Der Ladestand des Hausakkus fehlt, der Plan rechnet solange ohne ihn'}},
                  '_vorher': {'akku_blind': {'seit': '{E-%d}' % s_, 'schlaf': False, 'blind': True}}}
FAELLE += [   # STEHT_V1
    ('akku_blind', 'gesund', {}, []),
    ('akku_blind', 'der Plan rechnet seit 50 min ohne ihn', _AB(3000), ['Der Hausakku meldet keinen Ladestand seit 10.11. 10:45 -- der Plan rechnet ohne ihn, er regelt sich solange selbst (in Home Assistant: {e:akku.soc})']),
    ('akku_blind', 'seit 40 min', _AB(2400), []),
    ('akku_blind', 'der Plan ist wieder da, wo er war', dict(_AB(3000), **{'aus.verteiler': {'a': {'status': 'OK'}}}), []),
    ('eingang_steht', 'gesundes Haus', _et({}), []),
    ('eingang_steht', 'Wetter steht 37 h', _et({'aussen.kessel_c': {'s': '4', 'lc': 133200, 'lu': 133200}}), ['Unveraendert seit 08.11. 22:35: Aussentemperatur -- der Plan rechnet wohl mit einem alten Wert, bitte Geraet und Batterie pruefen (in Home Assistant: {e:aussen.kessel_c})']),
    ('eingang_steht', 'Wetter steht 35 h', _et({'aussen.kessel_c': {'s': '4', 'lc': 126000, 'lu': 126000}}), []),
    ('eingang_steht', 'Wetter steht 37 h, sendet aber noch', _et({'aussen.kessel_c': {'s': '4', 'lc': 133200, 'lu': 30}}), []),
    ('eingang_steht', 'Wetter steht 73 h, sendet aber noch', _et({'aussen.kessel_c': {'s': '4', 'lc': 262800, 'lu': 30}}), ['Unveraendert seit 07.11. 10:35: Aussentemperatur']),
    ('eingang_steht', 'Speicher 22 C in Fahrenheit', _et({'puffer.oben_c': {'s': '72', 'lc': 400000, 'lu': 400000, 'a': {'unit_of_measurement': '\u00b0F'}}}), []),
    ('eingang_steht', 'Speicher 60 C in Fahrenheit', _et({'puffer.oben_c': {'s': '140', 'lc': 400000, 'lu': 400000, 'a': {'unit_of_measurement': '\u00b0F'}}}), ['Unveraendert seit ']),
    ('eingang_steht', 'mit Rechner', dict(_et({'aussen.kessel_c': {'s': '4', 'lc': 133200, 'lu': 133200}}), _melder='rechner'), []),
]
_LW_SEIT = 1.7e9   # ANSCHLUSS_LAST_V1
FAELLE += [   # EINGANG_TOT_V1 (WAECHTER_V16)
    ('netz_grenze', 'ohne Eintrag', {'netz.w': {'s': '30000'}}, []),
    ('netz_grenze', 'Eintrag 20 kW, 19 kW', {'netz.w': {'s': '19000'}, '_extra': {'netz_max_kw': 20.0}}, []),
    ('netz_grenze', 'Eintrag 20 kW, 21,34 kW', {'netz.w': {'s': '21340'}, '_extra': {'netz_max_kw': 20.0}}, ['Das Haus zieht mehr Strom, als du am Hausanschluss erlaubt hast: 21,3 kW, eingestellt sind 20,0 kW']),
    ('netz_grenze', 'Zaehler in kW', {'netz.w': {'s': '21.34', 'a': _KW}, '_extra': {'netz_max_kw': 20.0}}, ['Das Haus zieht mehr Strom']),
    ('netz_grenze', 'Einspeisung', {'netz.w': {'s': '-25000'}, '_extra': {'netz_max_kw': 20.0}}, []),
    ('netz_grenze', 'Zaehler tot', {'netz.w': {'s': 'unavailable'}, '_extra': {'netz_max_kw': 20.0}}, []),
    ('netz_grenze', 'die Waermepumpe wartet seit zwei Stunden auf Platz', {'netz.w': {'s': '9000'}, '_extra': {'netz_max_kw': 10.0, 'geraete': [{'stellweg': 'sg_ready', 'name': 'Waermepumpe'}], 'last_wartet': [('sg_ready', _LW_SEIT, 3000), ('bad', _LW_SEIT + 60, 2000)]}},
     ['Kein Platz am Hausanschluss seit ' + _eingang_uhr(_LW_SEIT) + ': Waermepumpe braucht etwa 3,0 kW, erlaubt sind 10,0 kW fuers ganze Haus']),
    ('netz_grenze', 'wartet, und das Haus zieht zu viel', {'netz.w': {'s': '12000'}, '_extra': {'netz_max_kw': 10.0, 'last_wartet': [('sg_ready', _LW_SEIT, 3000)]}}, ['Kein Platz am Hausanschluss seit ', 'Das Haus zieht mehr Strom']),
    ('netz_grenze', 'wartet, Zaehler tot', {'netz.w': {'s': 'unavailable'}, '_extra': {'netz_max_kw': 10.0, 'last_wartet': [('sg_ready', _LW_SEIT, 3000)]}}, ['Kein Platz am Hausanschluss seit ']),
    ('netz_grenze', 'ohne Grenze wartet niemand', {'netz.w': {'s': '9000'}, '_extra': {'last_wartet': [('sg_ready', _LW_SEIT, 3000)]}}, []),
    ('eingang_tot', 'gesund bei Nacht', _et(), []),
    ('eingang_tot', 'gesund am Tag', _et(hell=400), []),
    ('eingang_tot', 'mit Rechner still', _et({'akku.soc': _U}, wer='rechner'), []),
    ('eingang_tot', 'Akku 120 min', _et({'akku.soc': {'s': 'unavailable', 'lc': 7200}}), []),
    ('eingang_tot', 'Akku 121 min', _et({'akku.soc': _U}), [_S + 'Hausakku -- der Plan rechnet ohne ihn, er regelt sich solange selbst (in Home Assistant: {e:akku.soc})']),
    ('eingang_tot', 'Akku mit Namen', _et({'akku.soc': dict(_U, a={'friendly_name': 'Batterie'})}), [_S + 'Hausakku -- der Plan rechnet ohne ihn, er regelt sich solange selbst (in Home Assistant: Batterie, {e:akku.soc})']),
    ('eingang_tot', 'Akku unknown', _et({'akku.soc': dict(_U, s='unknown')}), [_S + 'Hausakku']),
    ('eingang_tot', 'Neustart: neuer Stempel, der Beginn bleibt', _et({'akku.soc': dict(_U, lc=60)}, eingang={'tot': {'Hausakku': {'seit': '{E-7260}'}}}), [_S + 'Hausakku']),
    ('eingang_tot', 'Entity weg, eben erst', _et({'akku.soc': None}), []),
    ('eingang_tot', 'Entity weg seit 121 min', _et({'akku.soc': None}, eingang={'tot': {'Hausakku': {'seit': '{E-7260}'}}}), [_S + 'Hausakku -- der Plan rechnet ohne ihn, er regelt sich solange selbst (in Home Assistant: {e:akku.soc} gibt es nicht mehr)']),
    ('eingang_tot', 'zwei Fuehler, ein Geraet', _et({'puffer.oben_c': _U, 'puffer.unten_c': _U}), [_S + 'Pufferspeicher -- der Plan kennt den Vorrat an Waerme nicht (in Home Assistant: {e:puffer.oben_c} und 1 weitere)']),
    ('eingang_tot', 'Verdichter unknown nach Neustart', _et({'wp.verdichter': dict(_U, s='unknown')}), []),
    ('eingang_tot', 'Verdichter unknown seit gestern', _et({'wp.verdichter': dict(_U, s='unknown', lc=604860)}), ['Keine Werte seit 03.11. 11:34: Waermepumpe']),
    ('eingang_tot', 'aus unknown wird ein Ausfall: der zaehlt ab da', _et({'wp.verdichter': dict(_U, lc=600)}, eingang={'tot': {'Waermepumpe': {'seit': '{E-40000}', 'wartet': True}}}), []),
    ('eingang_tot', 'gemeldeter Verdichter ist nach dem Neustart unknown: noch kein Wert', _et({'wp.verdichter': dict(_U, s='unknown', lc=300)}, eingang={'tot': {'Waermepumpe': {'seit': '{E-9000}', 'wartet': False}}}), ['Keine Werte seit 10.11. 09:05: Waermepumpe']),
    ('eingang_tot', 'nur die Leistung des Akkus fehlt', _et({'akku.lade_w': _U, 'akku.entlade_w': _U}), [_S + 'Leistung des Hausakkus']),
    ('eingang_tot', 'Akku ganz weg: eine Meldung', _et({'akku.soc': _U, 'akku.lade_w': _U, 'akku.entlade_w': _U}), [_S + 'Hausakku -- der Plan rechnet ohne ihn, er regelt sich solange selbst']),
    ('eingang_tot', 'leerer Zustand', _et({'akku.soc': dict(_U, s='')}), [_S + 'Hausakku']),
    ('eingang_tot', 'Sonne fehlt einen Takt: die gemerkte gilt', _et({'netz.w': dict(_U, lc=20000), 'pv.w': dict(_U, lc=20000), '_roh': {}}, eingang={'sonne': ['{E-50000}', '{E-20000}']}), []),
    ('eingang_tot', 'Sonne nie da, Netz tot am Tag', _et({'netz.w': _U, '_roh': {}}), [_S + 'Netzzaehler']),
    ('eingang_tot', 'Hybrid schlaeft, die PV des anderen Wechselrichters lebt', _et({'akku.soc': dict(_U, lc=21000)}, eingang={'gewohnt': {EINGANG_AKKU: '{E-90000}'}}), []),
    ('eingang_tot', 'am Abend ausgefallen, die PV lebt', _et({'akku.soc': dict(_U, lc=21000)}), ['Keine Werte seit 10.11. 05:45: Hausakku']),
    ('eingang_tot', 'am Abend ausgefallen, die PV ging anderthalb Stunden spaeter schlafen', _et({'akku.soc': dict(_U, lc=25000), 'pv.w': dict(_U, lc=19600)}), ['Keine Werte seit ']),
    ('eingang_tot', 'Akku fiel lange nach Sonnenuntergang aus', _et({'akku.soc': dict(_U, lc=9000)}), ['Keine Werte seit 10.11. 09:05: Hausakku']),
    ('eingang_tot', 'PV brachte zuletzt 60 W (Schnee, Nebel)', _et({'pv.w': dict(_U, lc=9000)}, hell=400, eingang={'pv_letzt': {_PV: 60.0}}), []),
    ('eingang_tot', 'PV brachte zuletzt 600 W', _et({'pv.w': dict(_U, lc=9000)}, hell=400, eingang={'pv_letzt': {_PV: 600.0}}), ['Keine Werte seit 10.11. 09:05: PV-Anlage']),
    ('eingang_tot', 'nachts 0 W, dann tot: am Morgen gemeldet', _et({'pv.w': dict(_U, lc=40000)}, hell=300, eingang={'pv_letzt': {_PV: 0.0}}), ['Keine Werte seit 10.11. 00:28: PV-Anlage']),
    ('eingang_tot', 'nachts einmal kurz geantwortet', _et({'netz.w': _U}, eingang={'schlief': {EINGANG_NETZ: '{E-20000}'}}), []),
    ('eingang_tot', 'die App war ueber den Sonnenuntergang aus', _et({'pv.w': _U, 'netz.w': _U}, eingang={'um': '{E-22000}'}), []),
    ('eingang_tot', 'die App lief durch', _et({'pv.w': _U, 'netz.w': _U}, eingang={'um': '{E-300}'}), [_S + 'Netzzaehler']),
    ('eingang_tot', 'Ladestand steht, gemeldet, der Akku ruht', _et({'akku.soc': {'s': '50', 'lc': 40000}}, befunde=['Der Ladestand des Hausakkus steht seit x'], eingang={'gleich': {'akku.soc': ['50', '{E-40000}']}}), ['Der Ladestand des Hausakkus steht seit 10.11. 00:28']),
    ('eingang_tot', 'Ladestand steht, nach dem Neustart eine andere Zahl', _et({'akku.soc': {'s': '51', 'lc': 40000}}, befunde=['Der Ladestand des Hausakkus steht seit x'], eingang={'gleich': {'akku.soc': ['50', '{E-40000}']}}), []),
    ('eingang_tot', 'evcc tot, die Wallbox steht auf unknown', _et(dict(_EV, **{'auto.modus': dict(_U, s='unknown', lc=20000)}), eingang={'evcc': '{E-7400}', 'evcc_tot': '{E-7260}'}), ['evcc antwortet nicht seit 10.11. 09:34']),
    ('eingang_tot', 'evcc gemeldet, dann verschwinden auch seine Werte', _et(dict(_EV, **{'auto.modus': _U}), befunde=['evcc antwortet nicht seit x'], eingang={'evcc': '{E-9400}', 'evcc_tot': '{E-9260}'}), ['evcc antwortet nicht seit 10.11. 09:00']),
    ('eingang_tot', 'Wallbox gemeldet, dann sagt es auch der Plan', _et(dict(_EV, **{'auto.modus': dict(_U, lc=9000)}), eingang={'evcc': '{E-8400}', 'evcc_tot': '{E-8260}', 'gruppen': [{'seit': '{E-9000}', 'namen': [EINGANG_WALLBOX]}]}), ['Keine Werte seit 10.11. 09:05: Wallbox']),
    ('eingang_tot', 'Prognose gemeldet, dann verschwindet auch ihr Wert', _et(dict(_PE('ausfall', '{T-20000}'), **{'pv.prognose_rest_kwh': _U}), befunde=['Keine PV-Prognose seit x'], eingang={'prognose': '{E-20000}'}), ['Keine PV-Prognose seit 10.11. 06:01']),
    ('eingang_tot', 'Prognose gemeldet, der Plan ist nach dem Neustart kurz weg', _et({'aus.zeitreihe_plan_48h': {'s': 'unavailable'}}, befunde=['Keine PV-Prognose seit x'], eingang={'prognose': '{E-20000}'}), ['Keine PV-Prognose seit 10.11. 06:01']),
    ('eingang_tot', 'zwei Autos: evcc ist nicht gefragt', _et({'auto.modus': _U, 'aus.verteiler': {'a': {'auto_ladung': 'RUECKFALL: 2 Autos (a, b)'}}}), []),
    ('eingang_tot', 'Wallbox ausgeschaltet', _et({'auto.verbunden': _U, 'aus.verteiler': {'a': {'auto_ladung': 'RUECKFALL: nur gemessen, x'}}}), []),
    ('eingang_tot', 'Wallbox ueber evcc', _et({'auto.verbunden': _U}, eingang=_DA), [_S + 'Wallbox']),
    ('eingang_tot', 'eine Ursache, zwei Geraete', _et({'akku.soc': _U, 'puffer.oben_c': dict(_U, lc=6660)}), [_S + 'Hausakku, Pufferspeicher -- der Plan rechnet ohne sie']),
    ('eingang_tot', 'zwei Ursachen', _et({'akku.soc': dict(_U, lc=7861), 'puffer.oben_c': _U}), ['Keine Werte seit 10.11. 09:23: Hausakku', _S + 'Pufferspeicher']),
    ('eingang_tot', 'ein Geraet ist wieder da: dieselbe Meldung', _et({'puffer.oben_c': dict(_U, lc=6900)}, eingang={'gruppen': [{'seit': '{E-7260}', 'namen': ['Hausakku', 'Pufferspeicher']}]}), [_S + 'Pufferspeicher']),
    ('eingang_tot', 'PV schlaeft nachts', _et({'pv.w': dict(_U, lc=20000)}), []),
    ('eingang_tot', 'PV wacht spaet auf', _et({'pv.w': dict(_U, lc=60000)}, hell=180), []),
    ('eingang_tot', 'PV wacht gar nicht auf (Schnee)', _et({'pv.w': dict(_U, lc=75000)}, hell=300), []),
    ('eingang_tot', 'PV fiel gestern mittags aus: am naechsten Morgen', _et({'pv.w': dict(_U, lc=90000)}, hell=300), ['Keine Werte seit 09.11. 10:35: PV-Anlage']),
    ('eingang_tot', 'Neustart: Verdichter wartet, gehoert nicht zum Ausfall', _et({'haus.eg_c': _U, 'wp.verdichter': dict(_U, s='unknown')}), [_S + 'Raumthermometer -- ']),
    ('eingang_tot', 'ausgeschaltete Wallbox haelt keine Meldung offen', _et({'auto.verbunden': _U, 'aus.verteiler': {'a': {'auto_ladung': 'AUS: x'}}}, eingang={'gruppen': [{'seit': '{E-7260}', 'namen': ['Raumthermometer', 'Wallbox']}]}), []),
    ('eingang_tot', 'PV faellt am Tag aus, der Zaehler ist schon gemeldet', _et({'netz.w': dict(_U, lc=40000), 'pv.w': _U}, hell=300, eingang={'gruppen': [{'seit': '{E-40000}', 'namen': ['Netzzaehler']}]}), ['Keine Werte seit 10.11. 00:28: Netzzaehler', _S + 'PV-Anlage']),
    ('eingang_tot', 'PV fiel am Tag mit dem Zaehler aus, der ist wieder da: keine Entwarnung', _et({'pv.w': dict(_U, lc=43200)}, eingang={'gruppen': [{'seit': '{E-43200}', 'namen': ['Netzzaehler', 'PV-Anlage']}]}), ['Keine Werte seit 09.11. 23:35: PV-Anlage']),
    ('eingang_tot', 'PV seit 60 h weg', _et({'pv.w': dict(_U, lc=216060)}, hell=300), ['Keine Werte seit 07.11. 23:34: PV-Anlage -- die Steuerung sieht keinen Solarstrom; liegt Schnee auf den Modulen, ist das normal']),
    ('eingang_tot', 'PV faellt am Tag aus', _et({'pv.w': _U}, hell=300), [_S + 'PV-Anlage']),
    ('eingang_tot', 'PV gemeldet, bleibt nachts stehen', _et({'pv.w': dict(_U, lc=60)}, eingang={'tot': {'PV-Anlage': {'seit': '{E-40000}'}}, 'gruppen': [{'seit': '{E-40000}', 'namen': ['PV-Anlage']}]}), ['Keine Werte seit 10.11. 00:28: PV-Anlage']),
    ('eingang_tot', 'Akku geht mit dem Wechselrichter schlafen', _et({'pv.w': dict(_U, lc=20000), 'akku.soc': dict(_U, lc=20000)}), []),
    ('eingang_tot', 'evcc faellt nachts aus: Akku und PV zusammen', _et({'pv.w': _U, 'akku.soc': _U}, eingang=_DA), [_S + 'Hausakku, PV-Anlage']),
    ('eingang_tot', 'evcc faellt bei Sonnenuntergang aus: die Wallbox schlaeft nicht', _et({'pv.w': dict(_U, lc=20000), 'akku.soc': dict(_U, lc=20000), 'auto.verbunden': dict(_U, lc=20000)}, eingang=_DA), ['Keine Werte seit 10.11. 06:01: Hausakku, Wallbox']),
    ('eingang_tot', 'allererster Takt, evcc ist eben weg: die Wallbox schlaeft nicht', _et({'pv.w': _U, 'akku.soc': _U, 'auto.verbunden': _U, 'aus.verteiler': {'a': {'auto_ladung': 'nicht gelesen'}}}), [_S + 'Hausakku, PV-Anlage']),
    ('eingang_tot', 'der Rest ist wieder da, die PV schlaeft', _et({'pv.w': dict(_U, lc=20000)}, eingang={'gruppen': [{'seit': '{E-20000}', 'namen': ['Hausakku', 'PV-Anlage']}]}), []),
    ('eingang_tot', 'Wechselrichter starb nachts, morgens fehlt auch die PV', _et({'pv.w': dict(_U, lc=60000), 'akku.soc': dict(_U, lc=40000)}, hell=200, eingang={'gruppen': [{'seit': '{E-40000}', 'namen': ['Hausakku']}]}), ['Keine Werte seit 10.11. 00:28: Hausakku, PV-Anlage']),
    ('eingang_tot', 'ohne Sonne-Entity keine PV-Meldung', _et({'pv.w': dict(_U, lc=60000), '_roh': {}}), []),
    ('eingang_tot', 'PV steht nachts', _et({'pv.w': {'s': '60', 'lc': 7260, 'a': {}}}), ['Die PV-Leistung steht seit 10.11. 09:34 auf demselben Wert']),
    ('eingang_tot', 'PV steht nachts, 50 W Rauschen', _et({'pv.w': {'s': '0.05', 'lc': 9000, 'a': _KW}}), []),
    ('eingang_tot', 'PV steht am Tag', _et({'pv.w': {'s': '6', 'lc': 21660, 'a': _KW}}, hell=400), ['Die PV-Leistung steht seit ']),
    ('eingang_tot', 'PV steht, gemeldet, Neustart', _et({'pv.w': {'s': '60', 'lc': 60, 'a': {}}}, befunde=['Die PV-Leistung steht seit x'], eingang={'gleich': {'pv.w': ['60', '{E-7260}']}}), ['Die PV-Leistung steht seit 10.11. 09:34']),
    ('eingang_tot', 'PV steht, gemeldet, waehrend des Neustarts', _et({'pv.w': {'s': 'unavailable', 'lc': 300, 'a': {}}}, befunde=['Die PV-Leistung steht seit x'], eingang={'gleich': {'pv.w': ['60', '{E-7260}']}}), ['Die PV-Leistung steht seit 10.11. 09:34']),
    ('eingang_tot', 'PV zufaellig wieder derselbe Wert', _et({'pv.w': {'s': '60', 'lc': 60, 'a': {}}}, eingang={'gleich': {'pv.w': ['60', '{E-7260}']}}), []),
    ('eingang_tot', 'PV steht am Tag 360 min', _et({'pv.w': {'s': '6', 'lc': 21600, 'a': _KW}}, hell=400), []),
    ('eingang_tot', 'Einheit krumm', _et({'pv.w': {'s': '6', 'lc': 21660, 'a': {'unit_of_measurement': ['W']}}, 'puffer.oben_c': _U}), [_S + 'Pufferspeicher']),
    ('eingang_tot', 'Akku voll und ruhig', _et({'akku.soc': {'s': '100', 'lc': 40000}}, eingang={'fluss': '{E-3600}'}), []),
    ('eingang_tot', 'Akku arbeitet, Ladestand steht', _et({'akku.soc': {'s': '50', 'lc': 21660}, 'akku.entlade_w': {'s': '2.1', 'a': _KW}}, eingang={'fluss': '{E-3600}'}), ['Der Ladestand des Hausakkus steht seit ']),
    ('eingang_tot', 'Akku arbeitet erst seit eben', _et({'akku.soc': {'s': '50', 'lc': 21660}, 'akku.entlade_w': {'s': '2.1', 'a': _KW}}, eingang={'fluss': '{E-3540}'}), []),
    ('eingang_tot', 'Akku arbeitet, Ladestand 6 h alt', _et({'akku.soc': {'s': '50', 'lc': 21600}, 'akku.lade_w': {'s': '2.1', 'a': _KW}}, eingang={'fluss': '{E-3600}'}), []),
    ('eingang_tot', 'Prognose kurz', _et(_PE('kurz', '{T-99999}')), []),
    ('eingang_tot', 'Prognose 180 min weg', _et(_PE('ausfall', '{T-10800}')), []),
    ('eingang_tot', 'PREIS_FEHLT_V1 Ersatzpreis seit 121 min', _et(_PQ('FALLBACK 0.30 (x)'), eingang={'preis': '{E-7260}'}), ['Keine Strompreise seit 10.11. 09:34 -- der Plan rechnet mit einem festen Ersatzpreis']),
    ('eingang_tot', 'PREIS_FEHLT_V1 Ersatzpreis seit 119 min', _et(_PQ('FALLBACK 0.30 (x)'), eingang={'preis': '{E-7140}'}), []),
    ('eingang_tot', 'PREIS_FEHLT_V1 eben erst (Neustart)', _et(_PQ('FALLBACK 0.30 (x)')), []),
    ('eingang_tot', 'PREIS_FEHLT_V1 die Quelle lebt, ihre Reihe ist zu Ende', _et(_PQ('tibber-api (24 Slots)', '{T-7200}'), eingang={'preis': '{E-7260}'}), ['Keine Strompreise seit 10.11. 09:34']),
    ('eingang_tot', 'PREIS_FEHLT_V1 die letzte Stunde laeuft noch', _et(_PQ('tibber-api (24 Slots)', '{T-3000}'), eingang={'preis': '{E-7260}'}), []),
    ('eingang_tot', 'PREIS_FEHLT_V1 Preise wieder da', _et(_PQ('tibber-api (24 Slots)', '{T+36000}'), eingang={'preis': '{E-7260}'}), []),
    ('eingang_tot', 'PREIS_FEHLT_V1 der Sensor selbst ist tot: eine Meldung', _et(dict(_PQ('FALLBACK 0.30 (x)'), **{'preis.tibber': _U}), eingang={'preis': '{E-7260}'}), [_S + 'Strompreis']),
    ('eingang_tot', 'PREIS_FEHLT_V1 gemeldet, der Plan ist nach dem Neustart kurz weg', _et({'aus.zeitreihe_plan_48h': {'s': 'unavailable'}}, befunde=['Keine Strompreise seit x'], eingang={'preis': '{E-20000}'}), ['Keine Strompreise seit 10']),
    ('eingang_tot', 'Prognose 181 min weg', _et(_PE('ausfall', '{T-10860}')), ['Keine PV-Prognose seit 10.11. 08:34 -- der Plan rechnet mit einem Ersatzwert']),
    ('eingang_tot', 'gar keine Prognose, eben erst', _et(_PE('keine', None)), []),
    ('eingang_tot', 'gar keine Prognose', _et(_PE('keine', None), eingang={'prognose': '{E-10860}'}), ['Keine PV-Prognose seit 10.11. 08:34 -- der Plan rechnet ohne Sonne']),
    ('eingang_tot', 'Prognose-Sensor tot und Ersatz: eine Meldung', _et(dict(_PE('ausfall', '{T-10860}'), **{'pv.prognose_rest_kwh': _U})), [_S + 'Solar-Prognose']),
    ('eingang_tot', 'evcc weg, vorher da', _et(_EV, eingang={'evcc': '{E-7260}', 'evcc_tot': '{E-7260}'}), ['evcc antwortet nicht seit 10.11. 09:34 -- das Auto fehlt']),
    ('eingang_tot', 'evcc 120 min weg', _et(_EV, eingang={'evcc': '{E-7200}', 'evcc_tot': '{E-7200}'}), []),
    ('eingang_tot', 'evcc: ohne Plan keine Aussage', _et({'aus.verteiler': {'a': {'status': 'FEHLER: x'}}}, eingang={'evcc': '{E-9000}'}), []),
    ('eingang_tot', 'evcc gab es hier nie', _et(_EV), []),
    ('eingang_tot', 'evcc und Wallbox: eine Meldung', _et(dict(_EV, **{'auto.verbunden': _U}), eingang={'evcc': '{E-7260}', 'evcc_tot': '{E-7260}'}), [_S + 'Wallbox']),
    ('eingang_tot', 'krummer Merker', _et({'akku.soc': _U}, eingang={'tot': [1], 'gruppen': [None, {'seit': 'x'}, {'seit': 5, 'namen': [None]}], 'evcc': 'x', 'gleich': {'pv.w': 3}, 'fluss': True}), [_S + 'Hausakku']),
    ('ausfall', 'Netz ohne Rechner: eingang_tot meldet', _et({'netz.w': _U}), []),
    ('netzzaehler', 'Takt noch unbekannt: 120 min', _et({'netz.w': {'lu': 7200}}), []),
    ('netzzaehler', 'Takt noch unbekannt: 121 min', _et({'netz.w': {'lu': 7260}}), ['Netzzaehler eingefroren: seit 121 min ohne neuen Wert (Grenze 120)']),
    ('netzzaehler', 'sendet gesund alle 15 min', _et({'netz.w': {'lu': 2700}}, netz_takt={'ab': '{E-200000}', 'sendet': {'pausen': {'99999': 900}}}), []),
    ('netzzaehler', 'sendet sonst alle 15 min', _et({'netz.w': {'lu': 2760}}, netz_takt={'ab': '{E-200000}', 'sendet': {'pausen': {'99999': 900}}}), ['Netzzaehler eingefroren: seit 46 min ohne neuen Wert (Grenze 45)']),
    ('netzzaehler', 'eine alte lange Pause verfaellt', _et({'netz.w': {'lu': 7320}}, netz_takt={'ab': '{E-2000000}', 'sendet': {'pausen': {'1': 10800}}}), ['Netzzaehler eingefroren: seit 122 min ohne neuen Wert (Grenze 120)']),
    ('netzzaehler', 'auf 0 geregelt, sendet nur bei Aenderung', _et({'netz.w': {'s': '0', 'lu': 11000, 'lc': 11000}}, netz_takt={'ab': '{E-200000}', 'sendet': {'pausen': {'99999': 900}}}), []),
    ('netzzaehler', 'auf 0, sendet sonst auch dieselbe Zahl', _et({'netz.w': {'s': '0', 'lu': 2760, 'lc': 2760}}, netz_takt={'ab': '{E-200000}', 'gleich': '{E-90000}', 'sendet': {'pausen': {'99999': 900}}}), ['Netzzaehler eingefroren: seit 46 min ohne neuen Wert (Grenze 45)']),
    ('netzzaehler', 'auf 0, vor acht Tagen dieselbe Zahl', _et({'netz.w': {'s': '0', 'lu': 11000, 'lc': 11000}}, netz_takt={'ab': '{E-900000}', 'gleich': '{E-700000}', 'sendet': {'pausen': {'99999': 900}}}), []),
    ('netzzaehler', 'sendet gesund nur alle 3 h', _et({'netz.w': {'lu': 11000}}, netz_takt={'ab': '{E-200000}', 'sendet': {'pausen': {'99999': 10800}}}), []),
    ('netzzaehler', 'klebt auf 412 W und sendet weiter', _et({'netz.w': {'s': '412', 'lu': 20, 'lc': 1860}}, netz_takt={'ab': '{E-200000}', 'wert': {'pausen': {'99999': 600}}}), ['Netzzaehler eingefroren: seit 31 min ohne neuen Wert (Grenze 30)']),
    ('netzzaehler', 'klebt, Takt noch unbekannt: feine Zahl', _et({'netz.w': {'s': '412', 'a': _W, 'lu': 20, 'lc': 7260}}), ['Netzzaehler eingefroren: seit 121 min ohne neuen Wert (Grenze 120)']),
    ('netzzaehler', 'grobe Stufe steht gesund', _et({'netz.w': {'s': '0.3', 'a': _KW, 'lu': 20, 'lc': 43200}}), []),
    ('netzzaehler', 'klebt, Takt noch unbekannt', _et({'netz.w': {'s': '0.3', 'a': _KW, 'lu': 20, 'lc': 43260}}, netz_takt={'ab': '{E-100000}', 'wert': {'pausen': {'99999': 600}}}), ['Netzzaehler eingefroren: seit 721 min ohne neuen Wert (Grenze 720)']),
    ('netzzaehler', 'steht auf 0 und sendet weiter', _et({'netz.w': {'s': '0', 'lu': 20, 'lc': 90000}}, netz_takt={'ab': '{E-200000}', 'wert': {'pausen': {'99999': 600}}}), []),
    ('netzzaehler', 'ohne Rechner im Klartext', _et({'netz.w': {'lu': 660}}, **_NT), ['Netzzaehler eingefroren: seit 11 min ohne neuen Wert (Grenze 10) -- die Steuerung sieht weder Netzbezug noch Einspeisung']),
]


FAELLE_R = [
    ('kein Befund', {}, (0, 0, 0)),
    ('neu, ohne Vortakt', BYR, (1, 0, 0)),
    ('steht 15 min', _mit(BYR, {'_vorher': {'befund_merk': [[K_BYR, '{T-900}', '{T-300}', BYR_T]]}}), (1, 1, 1)),
    ('steht 14 min', _mit(BYR, {'_vorher': {'befund_merk': [[K_BYR, '{T-840}', '{T-300}', BYR_T]]}}), (1, 0, 0)),
    ('schon reif', _mit(BYR, {'_vorher': {'befund_merk': [[K_BYR, '{T-3600}', '{T-300}', BYR_T]], 'befund_reif': [K_BYR]}}), (1, 1, 0)),
    ('Anlauf 30 min, nicht reif', _mit(BYR, {'anlauf': {'lc': 1800}, '_vorher': {'befund_merk': [[K_BYR, '{T-3600}', '{T-300}', BYR_T]]}}), (1, 0, 0)),
    ('Anlauf 30 min, war reif', _mit(BYR, {'anlauf': {'lc': 1800}, '_vorher': {'befund_merk': [[K_BYR, '{T-3600}', '{T-300}', BYR_T]], 'befund_reif': [K_BYR]}}), (1, 1, 0)),
    ('Anlauf 31 min', _mit(BYR, {'anlauf': {'lc': 1860}, '_vorher': {'befund_merk': [[K_BYR, '{T-3600}', '{T-300}', BYR_T]]}}), (1, 1, 1)),
    ('weg seit 10 min, ohne Befund', {'_vorher': {'befund_merk': [[K_BYR, '{T-3600}', '{T-600}', BYR_T]]}}, (1, 0, 0)),
    ('weg seit 10 min, war reif', {'_vorher': {'befund_merk': [[K_BYR, '{T-3600}', '{T-600}', BYR_T]], 'befund_reif': [K_BYR]}}, (1, 1, 0)),
    ('weg seit 11 min', {'_vorher': {'befund_merk': [[K_BYR, '{T-3600}', '{T-660}', BYR_T]], 'befund_reif': [K_BYR]}}, (0, 0, 0)),
    ('gehalten neben einem anderen', _mit(ROL, {'_vorher': {'befund_merk': [[K_BYR, '{T-1200}', '{T-300}', BYR_T]]}}), (2, 1, 1)),
    ('Rolle: Schluessel bis zum Doppelpunkt', _mit(ROL, {'_vorher': {'befund_merk': [['Rolle pv.w', '{T-1200}', '{T-300}', 'Rolle pv.w: alt']]}}), (1, 1, 1)),
    ('zwei Texte, ein Schluessel', _pl(treiber_status='BEFUND', treiber_befunde=[{'art': 'abweichung', 'text': T_AB2 + '1'}, {'art': 'abweichung', 'text': T_AB2 + '2'}]), (1, 0, 0)),
    ('kaputter Vortakt', _mit(BYR, {'_vorher': {'befund_merk': [[K_BYR, '{T-900}'], 'x', 5], 'befund_reif': 'kaputt'}}), (1, 0, 0)),
]

# BASIS-Ergaenzung: so ist die gesunde Lage auch fuer die Hinweise still (puls: je Job der Test-Tabelle ein frisches Lebenszeichen;
# mit echten Namen im Gate fehlen sie dort -- YAML und Python melden dann beide 'noch kein Lebenszeichen', der Vergleich bleibt gleich)
BASIS_H = {
    'pv.prognose_rest_kwh': {'a': {'quelle': 'open-meteo'}}, 'pv.prognose_morgen_kwh': {'a': {'quelle': 'open-meteo'}},
    'wp.leistung_gemessen_w': {'s': '500'}, 'netz_saldo': {'s': '12.5', 'a': {'status': 'OK'}},
    'aus.kaelte_voraus': {'s': '1.5', 'lu': 300, 'a': {'betrieb': 'ok', 'fehler': '', 'version': 'KAELTE_VORAUS_V3'}},
    'aus.verteiler': {'a': {'version': 'VERTEILER_V136', 'klartext': 'KLARTEXT_V2', 'entlade_quelle': 'OK: gemessen'}},
    'aus.wp_letzter_lauf': {'s': 'OK', 'a': {'stand': '{T-300}', 'status': 'OK'}},
    'aus.platte_frei': {'a': {'status': 'OK', 'puls': {'j1': [1, 0], 'j5': [1, 0], 'js': [1, 0], 'jt': [1, 0]}}},
    'aus.modell': {'s': 'OK', 'a': {'stand': '{T-7200}', 'version': 'MODELL_V35'}},
    'heizkreis_zeuge': {'s': 'off', 'lc': 3600},
}


def basis_mit_h(b):
    """BASIS + BASIS_H (s/lc/lu ersetzen, Attribute je Schluessel; '{DEL}' nimmt eines weg)"""
    n = {k: dict(v, a=dict(v.get('a') or {})) for k, v in b.items()}
    for ref, x in BASIS_H.items():
        z = n.setdefault(ref, {'a': {}})
        for k in ('s', 'lc', 'lu'):
            if k in x:
                z[k] = x[k]
        for k, v in (x.get('a') or {}).items():
            if v == '{DEL}':
                z['a'].pop(k, None)
            else:
                z['a'][k] = v
    return n


def _ve(**a):
    return {'aus.verteiler': {'a': a}}


def _pz(**a):
    return {'aus.platte_frei': {'a': a}}


def _jobs(t):
    return [j for j, _ in t['listen']['puls_jobs']]


def _puls_alle(t, **sonder):
    p = {j: [1, 0] for j in _jobs(t)}
    p.update(sonder)
    return p


_KZ = {'wp_letzte_sitzung': {'s': '20.0', 'a': {'start': '{T-5200}', 'ende': '{T-4000}'}}}   # 20-min-Sitzung 10:08-10:28, 67 min her
_KO = {'wp_letzter_verdichterlauf': {'s': '12.5', 'a': {'start': '{T-4800}', 'ende': '{T-4050}', 'sg4_an': False}},
       'wp_letzte_sitzung': {'s': '220.0', 'a': {'start': '{T-90600}', 'ende': '{T-77400}'}}}

# (Hinweis, Fall, Aenderungen, Erwartung) -- wie FAELLE; '_vorher' traegt den Vortakt (Attribute des Systemcheck-Sensors)
_FR = {'_melder': 'integration'}
FAELLE_H = [
    ('h_erster_plan', 'eben uebernommen, noch kein Plan', dict(_FR, **{'aus.verteiler': None, '_extra': {'uebernommen': '{E-1800}'}}), ['Der erste Plan wird gerade gerechnet']),
    ('h_erster_plan', 'vor gut 30 min uebernommen', dict(_FR, **{'aus.verteiler': None, '_extra': {'uebernommen': '{E-1801}'}}), []),
    ('h_erster_plan', 'der Plan ist da', dict(_FR, _extra={'uebernommen': '{E-60}'}), []),
    ('h_hand_aus', 'gesund', {}, []),
    ('h_hand_aus', 'seit 30 min aus', _HA(1800), ['Waermepumpe steht auf aus seit 10.11. 11:05, das war nicht die App -- sie kann damit nicht heizen']),
    ('h_hand_aus', 'seit 29 min aus', _HA(1740), []),
    ('h_hand_aus', 'der Kanal ist alt', _HA(9000, stand=400), []),
    ('h_hand_aus', 'Zeit unlesbar', {'_extra': {'geraete': [{'id': 'wp', 'name': 'WP', 'kanal': {'stand': '{T-30}', 'am_geraet_aus': 'ja'}}]}}, []),
    ('h_erster_plan', 'mit Rechner', {'aus.verteiler': None, '_extra': {'uebernommen': '{E-60}'}}, []),
    ('h_ww_fuehler', 'fremdes Haus, kein Fuehler', dict(_FR, **_ve(eingang_ersatz='WW-Fuehler unlesbar, WW voll angenommen (anlage: Rolle ww.unten_c ist hier nicht zugeordnet)')),
     ['Das Warmwasser hat keinen Temperaturfuehler, bitte unter Konfigurieren eintragen -- so lange heizt der Plan es nur mit uebrigem Solarstrom']),
    ('h_ww_fuehler', 'fremdes Haus, Fuehler tot', dict(_FR, **_ve(eingang_ersatz='WW-Fuehler unlesbar, WW voll angenommen (sensor: unavailable)')), ['Der Temperaturfuehler im Warmwasser liefert seit ueber einer Stunde keinen Wert']),
    ('h_verteiler_geraete', 'keine Geraete', _ve(geraete_status='AUS: keine Ger\u00e4te an diesem Standort'), []),
    ('h_verteiler_geraete', 'neues Haus lernt noch', _ve(geraete_status='AUS: noch kein Geraeteprofil gelernt'), []),
    ('h_verteiler_geraete', 'lernt nicht, mit Grund', _ve(geraete_status='AUS: noch kein Geraeteprofil gelernt . gelernt unglaubhaft und nicht benutzt: X'), ['Verteiler-Geraete: AUS: noch kein']),
    ('h_verteiler_geraete', 'aus anderem Grund', _ve(geraete_status='AUS: Preisreihe fehlt'), ['Verteiler-Geraete: AUS']),
    ('h_verteiler_akku', 'fremdes Haus', dict(_FR, **_ve(entlade_quelle="Rueckfall 0.864 = byd_wirkungsgrad: [Errno 2] No such file")), []),
    ('h_verteiler_akku', 'fremdes Haus, Lernwert alt', dict(_FR, **_ve(entlade_quelle='Rueckfall 0.864 = byd_wirkungsgrad: Lerner 200 h alt')),
     ['Was die App ueber den Hausakku gelernt hat, ist veraltet -- der Plan rechnet so lange mit dem ueblichen Wirkungsgrad']),
    ('h_verteiler_akku', 'fremdes Haus, Lernwert unsinnig', dict(_FR, **_ve(entlade_quelle='Rueckfall 0.864 = byd_wirkungsgrad: Faktor 0.200 ausserhalb 0.70..1.00')),
     ['Was die App ueber den Hausakku gelernt hat, ist unplausibel -- der Plan rechnet so lange mit dem ueblichen Wirkungsgrad']),
    ('h_verteiler_rueckfall', 'fremdes Haus', dict(_FR, **_ve(kurve='RUECKFALL Kurve,Schieber: Kurve 25/35 C', aufheiz='aus: Hausmittel unlesbar', stellschrauben='RUECKFALL Start')), []),
    ('h_verteiler_rueckfall', 'fremdes Haus, Heizkurve tot', dict(_FR, **_ve(kurve='RUECKFALL Kurve: Kurve 30/45 C, Deckel 55')),
     ['Die Heizkurve laesst sich gerade nicht lesen -- der Plan rechnet so lange mit ueblichen Werten']),
    ('h_verteiler_rueckfall', 'fremdes Haus, Grenze nicht gerechnet', dict(_FR, **_ve(kurve="RUECKFALL Grenze: 'x'")),
     ['Wie warm der Pufferspeicher bleiben muss, laesst sich gerade nicht rechnen -- der Plan nimmt so lange einen festen Wert']),
    ('h_ww_fuehler', 'fremdes Haus, Boiler am Puffer', dict(_FR, **_ve(eingang_ersatz='WW-Fuehler unlesbar, aus dem Puffer geschaetzt (sensor: unavailable)')),
     ['Der Temperaturfuehler im Warmwasser liefert seit ueber einer Stunde keinen Wert -- so lange schaetzt die App die Temperatur aus dem Pufferspeicher']),
    ('h_lastprofil', 'fremdes Haus, noch am Lernen', dict(_FR, **{'aus.zeitreihe_plan_48h': {'a': {'publiziert_um': '{T-60}', 'last_quelle': 'ZU WENIG: 3 Tage'}}}), []),
    ('h_lastprofil', 'fremdes Haus, Datenbank neu', dict(_FR, **{'aus.zeitreihe_plan_48h': {'a': {'publiziert_um': '{T-60}', 'last_quelle': 'ZU WENIG: das Lastprofil vom 1.1. gilt weiter . die Langzeitstatistik hat nur 3 Stunden'}}}), []),
    ('h_lastprofil', 'fremdes Haus, Verbrauch fehlt am ersten Tag', dict(_FR, **{'aus.zeitreihe_plan_48h': {'a': {'publiziert_um': '{T-60}', 'last_quelle': 'ZU WENIG: Verbrauch nicht gemessen (x) . Startprofil aus der Angabe'}}}),
     ['Wie viel Strom das Haus gerade braucht, laesst sich nicht messen, der Plan rechnet so lange mit der Angabe zum Verbrauch -- bleibt das so, bitte Netzzaehler und Wechselrichter pruefen']),
    ('h_lastprofil', 'fremdes Haus, Verbrauch fehlt, schon gelernt', dict(_FR, **{'aus.zeitreihe_plan_48h': {'a': {'publiziert_um': '{T-60}', 'last_quelle': 'ZU WENIG: Verbrauch nicht gemessen (x) . das Lastprofil vom 1.1. gilt weiter'}}}),
     ['Wie viel Strom das Haus gerade braucht, laesst sich nicht messen, der Plan rechnet so lange mit dem zuletzt gelernten Verbrauch -- bleibt das so, bitte Netzzaehler und Wechselrichter pruefen']),
    ('h_lastprofil', 'fremdes Haus, Verlauf fehlt', dict(_FR, **{'aus.zeitreihe_plan_48h': {'a': {'publiziert_um': '{T-60}', 'last_quelle': 'ZU WENIG: Verlauf fehlt . das Lastprofil vom 1.1. gilt weiter . x'}}}),
     ['Home Assistant liefert zu wenig Verlauf des Stromverbrauchs, der Plan rechnet so lange mit dem zuletzt gelernten Verbrauch -- bleibt das so, bitte den Recorder in Home Assistant pruefen']),
    ('h_lastprofil', 'fremdes Haus, Verbrauch fehlt, Plan alt', dict(_FR, **{'aus.zeitreihe_plan_48h': {'a': {'publiziert_um': '{T-2760}', 'last_quelle': 'ZU WENIG: Verbrauch nicht gemessen'}}}), []),
    ('h_text_leck', 'fremdes Haus', dict(_FR, **_ve(text_leck='status: Deckel')), []),
    ('h_teil_fehlt', 'ein Teil seit 20 min', _ve(teile_fehl=[{'teil': 'sterne', 'seit': '{T-1200}', 'text': 'die Sterne der Geraete', 'stellwege': []}]),
     ['Der Plan rechnet seit 10.11. 11:15 ohne die Sterne der Geraete -- in diesem Teil des Programms steckt ein Fehler, der Rest laeuft normal weiter']),
    ('h_teil_fehlt', 'erst 19 min', _ve(teile_fehl=[{'teil': 'sterne', 'seit': '{T-1199}', 'text': 'die Sterne der Geraete', 'stellwege': []}]), []),
    ('h_teil_fehlt', 'zwei Teile, einer doppelt gesagt, einer zu jung', _ve(teile_fehl=[{'teil': 'ansage', 'seit': '{T-1800}', 'text': 'die Ansage fuer den Ofen'}, {'teil': 'holz_kam', 'seit': '{T-3600}', 'text': 'die Ansage fuer den Ofen'},
                                                                                     {'teil': 'sterne', 'seit': '{T-1300}', 'text': 'die Sterne der Geraete'}, {'teil': 'texte', 'seit': '{T-60}', 'text': 'die Klartexte'}]),
     ['Der Plan rechnet seit 10.11. 10:35 ohne die Ansage fuer den Ofen und die Sterne der Geraete -- in diesem Teil des Programms steckt ein Fehler, der Rest laeuft normal weiter']),
    ('h_teil_fehlt', 'unlesbar', _ve(teile_fehl=[None, {'teil': 'x', 'seit': None, 'text': 'x'}, {'seit': '{T-3600}'}]), []),
    ('h_teil_fehlt', 'ohne Plan still', {'aus.verteiler': {'lu': 2760, 'a': {'teile_fehl': [{'teil': 'sterne', 'seit': '{T-3600}', 'text': 'die Sterne der Geraete'}]}}}, []),
    ('h_ww_fuehler', 'WW unlesbar', _ve(eingang_ersatz='WW-Fuehler unlesbar seit 70 min'), ['Warmwasser-Fuehler (Ohmpilot) laenger als 60 min unlesbar']),
    ('h_ww_fuehler', 'ohne Plan still', {'aus.verteiler': {'lu': 2760, 'a': {'eingang_ersatz': 'WW-Fuehler unlesbar'}}}, []),
    ('h_ww_fuehler', 'anderer Ersatz', _ve(eingang_ersatz='Puffer kalt'), []),
    ('h_wetter', '12 h Speicher', {'aus.waermeplan_48h': {'a': {'wetter_quelle': 'Speicher', 'wetter_stand': '{T-43200}', 'wetter_reicht_bis': '{T+86400}'}}},
     ['Wetterdienst seit 09.11. 23:35 nicht erreichbar -- der Waermeplan rechnet mit der gespeicherten Vorhersage, Vorrat bis 11.11. 11:35']),
    ('h_wetter', '11.9 h', {'aus.waermeplan_48h': {'a': {'wetter_quelle': 'Speicher', 'wetter_stand': '{T-42840}'}}}, []),
    ('h_wetter', 'ohne Vorrat', {'aus.waermeplan_48h': {'a': {'wetter_quelle': 'Speicher', 'wetter_stand': '{T-50000}'}}},
     ['Wetterdienst seit 09.11. 21:41 nicht erreichbar -- der Waermeplan rechnet mit der gespeicherten Vorhersage']),
    ('h_wp_manager_aktiv', 'aus', {'wp_manager_aktiv': {'s': 'off'}}, ['{o:wp_manager_aktiv} ist off (Handpolitik)']),
    ('h_wp_manager_aktiv', 'an', {'wp_manager_aktiv': {'s': 'on', 'lc': 60}}, []),
    ('h_wp_manager_aktiv', 'fehlt', {'wp_manager_aktiv': None}, ['{o:wp_manager_aktiv} ist unknown (Handpolitik)']),
    ('h_prognose_quelle', 'heute Speicher', {'pv.prognose_rest_kwh': {'a': {'quelle': 'speicher'}}}, ['Prognose-Quelle heute: speicher']),
    ('h_prognose_quelle', 'beide ohne', {'pv.prognose_rest_kwh': {'a': {'quelle': DEL}}, 'pv.prognose_morgen_kwh': None},
     ['Prognose-Quelle heute: None', 'Prognose-Quelle morgen: None']),
    ('h_prognose_quelle', 'morgen open-meteo', {'pv.prognose_morgen_kwh': {'s': '0', 'a': {'quelle': 'open-meteo'}}}, []),
    ('h_wp_aufnahme', 'geschaetzt', {'wp.aufnahme_w': {'a': {'quelle': ' geschaetzt '}}}, ['{o:wp.aufnahme_w} geschaetzt: 3EM liefert nicht']),
    ('h_wp_aufnahme', 'gemessen', {'wp.aufnahme_w': {'a': {'quelle': 'geschaetzt?'}}}, []),
    ('h_aussen_quellen', 'eine', {'aussen_quellen': {'s': '1', 'lc': 600}}, ['nur 1 von 2 Aussenfuehlern ETA/ISG (seit 10 min)']),
    ('h_aussen_quellen', 'eins komma fuenf', {'aussen_quellen': {'s': '1.5'}}, ['nur 1.5 von 2 Aussenfuehlern']),
    ('h_aussen_quellen', 'keine (Befund, kein Hinweis)', {'aussen_quellen': {'s': '0'}}, []),
    ('h_aussen_quellen', 'tot', {'aussen_quellen': {'s': 'unknown'}}, []),
    ('h_tagesbedarf', 'ohne stand', {'tagesbedarf_dyn': {'a': {'stand': DEL}}}, ['Tagesbedarf-Schatten: noch kein Lauf']),
    ('h_text_leck', 'Fachwort', _ve(text_leck='Z4b'), ['Anzeige: Fachwort im Verteiler-Text (Z4b)']),
    ('h_text_leck', 'leer', _ve(text_leck=''), []),
    ('h_3em', 'unavailable', {'wp.leistung_gemessen_w': {'s': 'unavailable'}}, ['3EM unlesbar: {o:wp.leistung_gemessen_w} = unavailable']),
    ('h_3em', 'Null gilt', {'wp.leistung_gemessen_w': {'s': '0'}}, []),
    ('h_evcc_preis', 'fester Tarif in evcc', _EA(art='evcc_fest'), ['evcc kennt die wechselnden Strompreise nicht']),
    ('h_evcc_preis', 'fester Preis in der App', _EA(art='app_fest'), ['evcc rechnet mit wechselnden Strompreisen, die App mit einem festen']),
    ('h_evcc_preis', 'andere Stunden', _EA(art='zeit'), ['evcc haelt andere Stunden fuer billig als die App, im Mittel sind sie 4,2 ct je kWh teurer']),
    ('h_evcc_preis', 'andere Hoehe', _EA(art='hoehe'), ['evcc rechnet mit einem anderen Strompreis als die App, im Mittel 15,1 statt 29,3 ct je kWh']),
    ('h_evcc_preis', 'andere Hoehe, keine Preisgrenze', _EA({'preisgrenze': False}, art='hoehe'), []),
    ('h_evcc_preis', 'evcc laedt hier nicht', _EA({'auto': False}, art='zeit'), []),
    ('h_evcc_preis', 'passt', _EA(art=None), []),
    ('h_evcc_solar', 'unbekannte Form', _EA({'solar_fremd': True}, art=None), ['evcc nennt seine Solarprognose in einer Form']),
    ('h_evcc_solar', 'bekannte Form', _EA({'solar_fremd': False}, art=None), []),
    ('h_evcc_solar', '16 min alt', _EA({'solar_fremd': True, 'stand': '{T-960}'}, art=None), []),
    ('h_evcc_preis', '16 min alt', _EA({'stand': '{T-960}'}, art='zeit'), []),
    ('h_kosten_zeuge', 'ohne status', {'netz_saldo': {'a': {'status': DEL}}}, ['Kosten-Zeuge: kein status']),
    ('h_kosten_zeuge', 'FEHLER', {'netz_saldo': {'a': {'status': 'FEHLER: Tibber tot'}}}, ['Kosten-Zeuge: FEHLER: Tibber tot']),
    ('h_kosten_zeuge', 'OK', {'netz_saldo': {'s': '-3.1', 'a': {'status': 'OK'}}}, []),
    ('h_deckel_pausen', 'zweimal', {'aus.deckel_pausen_heute': {'s': '2.0'}}, ['deckel_politik heute 2x pausiert']),
    ('h_deckel_pausen', 'null', {'aus.deckel_pausen_heute': {'s': '0'}}, []),
    ('h_kaelte_voraus', 'fehlt', {'aus.kaelte_voraus': None}, ['Kaelte-Voraus: Entity fehlt']),
    ('h_kaelte_voraus', '60 min', {'aus.kaelte_voraus': {'lu': 3600}}, []),
    ('h_kaelte_voraus', '61 min', {'aus.kaelte_voraus': {'lu': 3660}}, ['Kaelte-Voraus still seit 61 min (Grenze 60)']),
    ('h_kaelte_voraus', 'alles faul', {'aus.kaelte_voraus': {'a': {'betrieb': DEL, 'fehler': 'Open-Meteo tot', 'version': 'X_V1'}}},
     ['Kaelte-Voraus: betrieb = None', 'Kaelte-Voraus meldet: Open-Meteo tot', 'Kaelte-Voraus: fremde Version X_V1']),
    ('h_kaelte_voraus', 'fehler None', {'aus.kaelte_voraus': {'a': {'fehler': None}}}, []),
    ('h_luefter_kreisfolge', 'fehlt', {'luefter_kreisfolge': None}, ['Luefter Kreisfolge: Entity fehlt']),
    ('h_luefter_ueberschuss', 'fehlt', {'luefter_ueberschuss': None}, ['Luefter Ueberschuss: Entity fehlt']),
    ('h_auto_deckel', 'Schatten und evcc tot', {'aus.byd_manager_modus': {'a': {'auto_deckel_betrieb': 'schatten', 'evcc_tot': True}}},
     ['Auto-Deckel im Schatten', 'evcc-Quelle tot']),
    ('h_auto_deckel', 'Manager tot', {'aus.byd_manager_modus': {'s': 'unavailable', 'a': {'auto_deckel_betrieb': 'schatten'}}}, []),
    ('h_regler_schatten', 'Schatten', {'aus.byd_manager_modus': {'a': {'regler_betrieb': 'schatten'}}}, ['Regler-Grenze im Schatten']),
    ('h_regler_schatten', 'scharf-frei', {'aus.byd_manager_modus': {'a': {'regler_betrieb': 'scharf-frei'}}}, []),
    ('h_verteiler', 'fremde Version', _ve(version='X9'), ['Verteiler: fremde Version X9 (FAMILIE, 7.7)']),
    ('h_verteiler', 'ohne Version, abw', _ve(version=DEL, abw_status='3 Abweichungen'), ['Verteiler: fremde Version None', 'Verteiler-Abweichungszaehler: 3 Abweichungen']),
    ('h_verteiler', 'abw OK', _ve(abw_status='OK: 0'), []),
    ('h_anlauf_fehlt', 'fehlt', {'anlauf': None}, ['Anlauf-Marker fehlt ({e:anlauf})']),
    ('h_verteiler_geraete', 'AUSFALL', _ve(geraete_status='AUSFALL: Sauna'), ['Verteiler-Geraete: AUSFALL: Sauna']),
    ('h_verteiler_geraete', 'OK', _ve(geraete_status='OK: 2 Geraete'), []),
    ('h_lauf_protokoll', 'fehlt', {'aus.wp_letzter_lauf': None}, ['Lauf-Protokoll: Sensor fehlt']),
    ('h_lauf_protokoll', 'ohne stand, status FEHLER', {'aus.wp_letzter_lauf': {'s': 'FEHLER', 'a': {'stand': DEL, 'status': 'FEHLER: x'}}},
     ['Lauf-Protokoll: kein Zeitstempel (FEHLER)', 'Lauf-Protokoll: status FEHLER: x']),
    ('h_lauf_protokoll', '45 min', {'aus.wp_letzter_lauf': {'a': {'stand': '{T-2700}'}}}, []),
    ('h_lauf_protokoll', '46 min', {'aus.wp_letzter_lauf': {'a': {'stand': '{T-2760}'}}}, ['Lauf-Protokoll still seit 46 min (Grenze 45)']),
    ('h_wortliste', 'FEHLT', _ve(klartext='FEHLT'), ['Wortliste: klartext = FEHLT']),
    ('h_wortliste', 'ohne Plan still', {'aus.verteiler': {'a': {'klartext': 'FEHLT', 'status': 'AUSFALL'}}}, []),
    ('h_platte', 'HAOS aus', {'host_disk_free': {'s': 'unavailable'}}, ['Platte {l:platte:0}: {e:host_disk_free} ist unavailable']),
    ('h_platte', 'HAOS fehlt', {'host_disk_free': None}, ['Platte {l:platte:0}: {e:host_disk_free} ist nicht aktiv']),
    ('h_platte', 'LXC status', _pz(status='FEHLER: df'), ['Platte {l:platte:1}: status FEHLER: df']),
    ('h_platte', 'wenig frei (Befund, kein Hinweis)', {'host_disk_free': {'s': '0.5'}, 'aus.platte_frei': {'a': {'status': 'OK: df'}}}, []),
    ('h_delta2_leer', 'leer offline', {'d2.status': {'s': 'offline', 'lc': 3600}, 'd2.soc': {'s': '20'}}, ['Delta 2 leer und offline seit 10:35']),
    ('h_delta2_leer', '21 %', {'d2.status': {'s': 'offline'}, 'd2.soc': {'s': '21'}}, []),
    ('h_delta2_leer', 'Ladung unlesbar', {'d2.status': {'s': 'offline'}, 'd2.soc': {'s': 'unknown'}}, []),
    ('h_starts', 'unlesbar', {'starts_echt': {'a': {'tag': '{D-1}'}}, 'starts_heute': {'s': 'unavailable'}}, ['Starts-Zaehler unlesbar: {e:starts_heute} = unavailable']),
    ('h_starts', '4 Starts, 61 min', {'starts_echt': {'s': '4'}, 'wp.verdichter': {'lc': 3660}}, ['WP heute 4 Verdichterstarts (Grenze 3)']),
    ('h_starts', '4 Starts, 60 min', {'starts_echt': {'s': '4'}, 'wp.verdichter': {'lc': 3600}}, []),
    ('h_starts', '3 Starts', {'starts_echt': {'s': '3'}, 'wp.verdichter': {'lc': 9000}}, []),
    ('h_kern', 'fehlt, Neustart 27 h', {'aus.modell': None, 'anlauf': {'lc': 97200}}, ['Kern: {e:aus.modell} fehlt seit dem Neustart vor 27 h']),
    ('h_kern', 'fehlt, Neustart 26 h', {'aus.modell': None, 'anlauf': {'lc': 93600}}, []),
    ('h_kern', 'ohne stand', {'aus.modell': {'a': {'stand': DEL}}}, ['Kern: {e:aus.modell} ohne Zeitstempel']),
    ('h_kern', 'still 27 h', {'aus.modell': {'a': {'stand': '{T-97200}'}}}, ['Kern still seit 27 h (Grenze 26)']),
    ('h_kern', 'PRUEFEN mit hinweis', {'aus.modell': {'s': 'PRUEFEN', 'a': {'hinweis': 'Nachtbilanz 30 % daneben -- pruefen'}}}, ['Nachtbilanz 30 % daneben']),
    ('h_kern', 'PRUEFEN leerer hinweis', {'aus.modell': {'s': 'PRUEFEN', 'a': {'hinweis': ''}}}, []),
    ('h_kern', 'FEHLER ohne hinweis', {'aus.modell': {'s': 'FEHLER: x', 'a': {'nacht_text': 'Influx'}}}, ['Kern: FEHLER: x -- Influx']),
    ('h_kern', 'FEHLER ohne Text, fremd', {'aus.modell': {'s': 'FEHLER', 'a': {'version': 'X'}}}, ['Kern: FEHLER -- -', 'Kern: fremde Version X']),
    ('h_verteiler_akku', 'Rueckfall', _ve(entlade_quelle='RUECKFALL 0,9'), ['Verteiler-Akku im Rueckfall: RUECKFALL 0,9']),
    ('h_verteiler_akku', 'Lernen von Hand angehalten', _ve(entlade_quelle='Rueckfall 0.950 = byd_wirkungsgrad: Lerner-Status AUS: von Hand angehalten'), []),
    ('h_verteiler_akku', 'ohne Plan still', {'aus.verteiler': {'a': {'entlade_quelle': 'X', 'status': 'FEHLER'}}}, []),
    ('h_rechner_langsam', 'fast an der Grenze', _ve(rechen_knapp={'dauer_s': 128, 'frist_s': 150, 'ohne': []}), ['Dein Rechner ist fuer den Plan knapp: Er braucht 128 von hoechstens 150 Sekunden. Ein schnellerer Rechner hilft']),
    ('h_rechner_langsam', 'ohne die Autos', _ve(rechen_knapp={'dauer_s': 110, 'frist_s': 150, 'ohne': ['die Autos']}), ['Dein Rechner ist fuer den Plan knapp: Er braucht 110 von hoechstens 150 Sekunden, und die Autos rechnet er deshalb nicht genau mit. Ein schnellerer Rechner hilft']),
    ('h_rechner_langsam', 'schnell genug', _ve(), []),
    ('h_rechner_langsam', 'kaputtes Feld', _ve(rechen_knapp={'dauer_s': None}), []),
    ('h_kurzlauf', 'Quelle fehlt', {'wp_letzter_verdichterlauf': None}, ['Kurzlauf-Quelle fehlt: {e:wp_letzter_verdichterlauf}']),
    ('h_kurzlauf', 'Sitzung 20 min, 67 min her', _KZ, ['WP heute Kurzlauf: Sitzung 20.0 min um 10:08 (Grenze 30 min)']),
    ('h_kurzlauf', 'Sitzung 20 min, 50 min her (Befund)', {'wp_letzte_sitzung': {'s': '20.0', 'a': {'start': '{T-4200}', 'ende': '{T-3000}'}}}, []),
    ('h_kurzlauf', 'Sitzung 30 min', {'wp_letzte_sitzung': {'s': '30.0', 'a': {'start': '{T-5800}', 'ende': '{T-4000}'}}}, []),
    ('h_kurzlauf', 'Sitzung gestern', {'wp_letzte_sitzung': {'s': '20.0', 'a': {'start': '{T-48000}', 'ende': '{T-46800}'}}}, []),
    ('h_kurzlauf', 'nach HA-Start', dict(_KZ, _vorher={'letzter_start': '{T-5700}'}), []),
    ('h_kurzlauf', 'HA-Start lange her', dict(_KZ, _vorher={'letzter_start': '{T-5900}'}), ['WP heute Kurzlauf: Sitzung 20.0 min']),
    ('h_kurzlauf', 'ohne SG4', _KO, ['WP heute Kurzlauf ohne SG4: Verdichter 12.5 min um 10:15 (Grenze 30 min)']),
    ('h_kurzlauf', 'ohne SG4, war an', {'wp_letzter_verdichterlauf': dict(_KO['wp_letzter_verdichterlauf'], a=dict(_KO['wp_letzter_verdichterlauf']['a'], sg4_an=True))}, []),
    ('h_kurzlauf', 'Quelle tot', {'wp_letzter_verdichterlauf': {'s': 'unknown'}}, []),
    ('h_cron_puls', 'alle da', lambda t: _pz(puls=_puls_alle(t)), []),
    ('h_cron_puls', 'einer fehlt', lambda t: _pz(puls={j: [1, 0] for j in _jobs(t)[1:]}), ['Cron {j:1min}: noch kein Lebenszeichen (~/puls/{j:1min} fehlt)']),
    ('h_cron_puls', 'Faelle', lambda t: _pz(puls=_puls_alle(t, **{_jobs(t)[0]: [-3.6, 0], _jobs(t)[1]: [1, 2], _jobs(t)[2]: [1, 'kaputt'], _jobs(t)[3]: 'x'})),
     ['Cron {j:1min}: Puls-Zeit 4 min in der Zukunft', 'Cron {j:5min}: letzter Lauf rc=2', 'Cron {j:std}: Puls-Datei kaputt', 'Cron {j:tag}: Puls unlesbar (x)']),
    ('h_cron_puls', 'drei Werte, Objekt', lambda t: _pz(puls=_puls_alle(t, **{_jobs(t)[0]: [1, 0, 1], _jobs(t)[1]: {'a': 1, 'b': 2}})), ['Cron {j:1min}: Puls unlesbar ([1, 0, 1])']),
    ('h_cron_puls', 'Status FEHLER', lambda t: _pz(puls={}, puls_status='FEHLER'), []),
    ('h_cron_puls', 'Zeuge alt', lambda t: _pz(puls={}, publiziert_um='{T-2760}'), []),
    ('h_zeuge_fehler', 'drei FEHLER', _pz(freigaben_status='FEHLER: a', rollen_status='FEHLER: b', treiber_status='FEHLER: c'),
     ['Freigaben nicht pruefbar: FEHLER: a (platte.py PLATTE_V4)', 'Rollen nicht pruefbar: FEHLER: b', 'Ob die Geraete der Vorgabe aus dem Plan folgen, ist nicht pruefbar: FEHLER: c']),
    ('h_zeuge_fehler', 'Zeuge alt', _pz(freigaben_status='FEHLER: a', publiziert_um='{T-2760}'), []),
    ('h_evcc', 'FEHLER', _pz(evcc_hut={'status': 'FEHLER: x', 'stand': '{T-60}'}), ['Ob evcc den Hausakku mitsteuert, ist nicht pruefbar']),
    ('h_evcc', 'nie gelesen', _pz(evcc_hut={'status': 'NICHT LESBAR', 'stand': None}), ['evcc nicht lesbar, Zeitpunkt der letzten Lesung unbekannt']),
    ('h_evcc', 'unvollstaendig 46', _pz(evcc_hut={'status': 'UNVOLLSTAENDIG', 'stand': '{T-2880}'}), ['evcc antwortet unvollstaendig seit 46 min']),
    ('h_evcc', 'unvollstaendig 45', _pz(evcc_hut={'status': 'UNVOLLSTAENDIG', 'stand': '{T-2820}'}), []),
    ('h_evcc', 'alt 46', _pz(evcc_hut={'status': 'OK', 'stand': '{T-2880}'}), ['evcc nicht lesbar seit 46 min (Grenze 45)']),
    ('h_evcc', 'nicht lesbar 45', _pz(evcc_hut={'status': 'NICHT LESBAR', 'stand': '{T-2820}'}), []),
    ('h_evcc', 'AUS', _pz(evcc_hut={'status': 'AUS: kein Auto', 'stand': None}), []),
    ('h_evcc', 'frisch OK', _pz(evcc_hut={'status': 'OK', 'stand': '{T-120}'}), []),
    ('h_ecoflow_erreichbar', 'unavailable 2x', {'ecoflow_ziel_modus': {'a': {'schreibfehler_folge': 2, 'schreibfehler_letzter': 'Modus unavailable', 'schreibfehler_seit': '2026-11-10T10:05:00'}}},
     ['EcoFlow beim Schreiben nicht erreichbar: 2 scharfe Laeufe in Folge (seit 10:05): Modus unavailable -- haelt der Ausfall ueber 120 min']),
    ('h_ecoflow_erreichbar', 'unavailable 1x', {'ecoflow_ziel_modus': {'a': {'schreibfehler_folge': 1, 'schreibfehler_letzter': 'unavailable'}}}, []),
    ('h_ecoflow_erreichbar', 'Delta leer', {'ecoflow_ziel_modus': {'a': {'schreibfehler_folge': 3, 'schreibfehler_letzter': 'unavailable'}},
                                            'd2.status': {'s': 'offline'}, 'd2.soc': {'s': '5'}}, []),
    ('h_ecoflow_erreichbar', 'alter Sensor', {'ecoflow_ziel_modus': None, 'ecoflow_modus_alt': {'s': 'ok', 'a': {'schreibfehler_folge': 2, 'schreibfehler_letzter': 'UNAVAILABLE x'}}},
     ['EcoFlow beim Schreiben nicht erreichbar: 2 scharfe']),
    ('h_ha_fehler', 'fehlt', {'ha_fehler': None}, ['HA-Fehler-Zaehler der Steuerung fehlt ({e:ha_fehler}, HA_FEHLER_STEUERUNG_V1)']),
    ('h_ha_fehler', 'im Fenster (Befund)', {'ha_fehler': {'s': '1', 'a': {'letzter': '{H-1800} Logger x: kaputt'}}}, []),
    ('h_ha_fehler', 'nach dem Fenster', {'ha_fehler': {'s': '2', 'a': {'letzter': '{H-3720} Logger x: kaputt'}}}, ['HA-Fehler steuernder Logger heute: 2 -- zuletzt ']),
    ('h_ha_fehler', 'ohne Uhrzeit', {'ha_fehler': {'s': '1', 'a': {'letzter': 'kaputt'}}}, ['HA-Fehler steuernder Logger heute: 1 -- zuletzt kaputt']),
    ('h_ha_fehler', 'gestern', {'ha_fehler': {'s': '5', 'a': {'tag': '{D-1}', 'letzter': 'x'}}}, []),
    ('h_rechenpaket', 'fehlt', {'aus.verteiler': {'a': {'gemeinsam': {'status': 'RUECKFALL', 'seit': '2026-11-10T08:35:00+01:00', 'technik': "Loeser fehlt: nicht installiert (No module named 'numpy')"}}}}, ['Das Rechenpaket f\u00fcr den gemeinsamen Plan fehlt -- die App plant seit 10.11. 08:35 nach den einfachen Regeln weiter']),
    ('h_rechenpaket', 'Prozessor', {'aus.verteiler': {'a': {'gemeinsam': {'status': 'RUECKFALL', 'technik': 'Loeser fehlt: dieser Prozessor kann es nicht (sse4_2)'}}}}, ['Das Rechenpaket f\u00fcr den gemeinsamen Plan l\u00e4uft auf diesem Prozessor nicht ']),
    ('h_rechenpaket', 'anderer Rueckfall', {'aus.verteiler': {'a': {'gemeinsam': {'status': 'RUECKFALL', 'technik': 'keine Loesung: Time limit reached'}}}}, []),
    ('h_rechenpaket', 'einen Tag lang', {'aus.verteiler': {'a': {'gemeinsam': {'status': 'RUECKFALL', 'grund': 'die Rechnung wurde nicht rechtzeitig fertig', 'technik': 'keine Loesung: Time limit reached', 'seit': '2026-11-09T11:35:00+01:00'}}}}, ['Der gemeinsame Plan f\u00fcr die Akkus kommt seit 09.11. 11:35 nicht zustande (die Rechnung wurde nicht rechtzeitig fertig) -- ']),
    ('h_rechenpaket', 'einen Tag lang knapp', {'aus.verteiler': {'a': {'gemeinsam': {'status': 'OK', 'knapp_seit': '2026-11-09T11:35:00+01:00'}}}}, ['Der gemeinsame Plan f\u00fcr die Akkus wird seit 09.11. 11:35 nicht rechtzeitig fertig -- ']),
    ('h_rechenpaket', 'noch keinen Tag knapp', {'aus.verteiler': {'a': {'gemeinsam': {'status': 'OK', 'knapp_seit': '2026-11-09T11:36:00+01:00'}}}}, []),
    ('h_rechenpaket', 'noch keinen Tag', {'aus.verteiler': {'a': {'gemeinsam': {'status': 'RUECKFALL', 'grund': 'x', 'technik': 'keine Loesung: Time limit reached', 'seit': '2026-11-09T11:36:00+01:00'}}}}, []),
    ('h_rechenpaket', 'die Waerme, einen Tag lang', {'aus.verteiler': {'a': {'gemeinsam': {'status': 'OK', 'waerme': {'status': 'RUECKFALL', 'grund': 'die Rechnung meldet einen Fehler', 'technik': 'FEHLER: KeyError: 1', 'seit': '2026-11-09T08:35:00+01:00'}}}}}, ['Der gemeinsame Plan f\u00fcr die W\u00e4rme kommt seit 09.11. 08:35 nicht zustande (die Rechnung meldet einen Fehler) -- ']),
    ('h_rechenpaket', 'fehlt, nur Waerme im Haus', {'aus.verteiler': {'a': {'gemeinsam': {'status': 'AUS', 'waerme': {'status': 'RUECKFALL', 'technik': 'Loeser fehlt: x'}}}}}, ['Das Rechenpaket f\u00fcr den gemeinsamen Plan fehlt -- ']),
    ('h_rechenpaket', 'gerechnet', {'aus.verteiler': {'a': {'gemeinsam': {'status': 'OK', 'technik': None}}}}, []),
    ('h_rechenpaket', 'ohne Akku', {'aus.verteiler': {'a': {'gemeinsam': {'status': 'AUS', 'technik': 'Loeser fehlt: x'}}}}, []),
    ('h_rechenpaket', 'alter Plan', {'aus.verteiler': {'lu': 2760, 'a': {'gemeinsam': {'status': 'RUECKFALL', 'technik': 'Loeser fehlt: x'}}}}, []),
    ('h_holz_aus', '32 Tage', {'regler.holz_aus_bis': {'a': {'timestamp': '{E+2764800}'}}}, ['Kein Holz bis 12.12.2026 11:35 liegt mehr als 31 Tage voraus']),
    ('h_holz_aus', 'aktiv', {'regler.holz_aus_bis': {'a': {'timestamp': '{E+86400}'}}, 'aus.verteiler': {'a': {'wp_netz': {'aktiv': True, 'kwh_heute': 3.25}}}},
     ['Kein Holz bis 11.11. 11:35: die W\u00e4rmepumpe darf Strom aus dem Netz nehmen (heute 3,25 kWh)']),
    ('h_holz_aus', 'aktiv ohne kWh', {'regler.holz_aus_bis': {'a': {'timestamp': '{E+86400}'}}, 'aus.verteiler': {'a': {'wp_netz': {'aktiv': True}}}},
     ['Kein Holz bis 11.11. 11:35: die W\u00e4rmepumpe darf Strom aus dem Netz nehmen (heute 0 kWh)']),
    ('h_holz_aus', 'Plan ohne', {'regler.holz_aus_bis': {'a': {'timestamp': '{E+86400}'}}}, ['Kein Holz bis 11.11. 11:35 ist eingetragen, aber der Plan rechnet noch nicht damit']),
    ('h_holz_aus', 'Plan ohne, kein Plan', {'regler.holz_aus_bis': {'a': {'timestamp': '{E+86400}'}}, 'aus.verteiler': {'lu': 2760}}, []),
    ('h_holz_aus', 'vorbei', {'regler.holz_aus_bis': {'a': {'timestamp': '{E-60}'}}}, []),
    ('h_urlaub', '32 Tage', {'regler.urlaub_bis': {'a': {'timestamp': '{E+2764800}'}}}, ['Urlaub bis 12.12.2026 11:35 liegt mehr als 31 Tage voraus']),
    ('h_urlaub', 'ab unlesbar', {'regler.urlaub_bis': {'a': {'timestamp': '{E+86400}'}}, 'regler.urlaub_ab': {'a': {'timestamp': DEL}}}, ['Urlaub ab unlesbar']),
    ('h_urlaub', 'ab nach bis', {'regler.urlaub_bis': {'a': {'timestamp': '{E+86400}'}}, 'regler.urlaub_ab': {'a': {'timestamp': '{E+90000}'}}},
     ['Urlaub ab 11.11. 12:35 liegt nicht vor Urlaub bis 11.11. 11:35']),
    ('h_urlaub', 'vor dem Absenken', {'regler.urlaub_bis': {'a': {'timestamp': '{E+864000}'}}, 'regler.urlaub_ab': {'a': {'timestamp': '{E+86400}'}}},
     ['Urlaub ab 11.11. 11:35 bis 20.11. 11:35 -- normal bis 11.11. 05:35, dann abgesenkt']),
    ('h_urlaub', 'aktiv, Vorheizen spaeter', _u(**{'aus.verteiler': {'a': {'urlaub': {'aktiv': True, 'vorheizen_ab': '{T+43200}'}}}}),
     ['Urlaub bis 11.11. 11:35 -- Haus abgesenkt, Vorheizen ab 10.11. 23:35']),
    ('h_urlaub', 'aktiv, Vorheizen laeuft', _u(**{'aus.verteiler': {'a': {'urlaub': {'aktiv': True, 'vorheizen_ab': '{T-60}'}}}}),
     ['Urlaub bis 11.11. 11:35 -- Vorheizen laeuft']),
    ('h_urlaub', 'Plan ohne', U_AN, ['Urlaub bis 11.11. 11:35 gesetzt, aber der Plan rechnet ohne']),
    ('h_urlaub', 'nicht abgesenkt', _u(**{'aus.verteiler': {'a': {'urlaub': {'aktiv': True, 'vorheizen_ab': '{T-60}'}}}, 'regler.urlaub_abgesenkt': {'s': 'on', 'lc': 660},
                                        'hk.schieber_stellwert': {'s': '0'}, 'urlaub_hand': {'s': 'off'}}),
     ['Urlaub bis 11.11. 11:35 -- Vorheizen laeuft', 'Urlaub: das Haus ist nicht abgesenkt (Schieber 0 %)']),
    ('h_urlaub', 'abgesenkt 10 min', _u(**{'aus.verteiler': {'a': {'urlaub': {'aktiv': True, 'vorheizen_ab': '{T-60}'}}}, 'regler.urlaub_abgesenkt': {'s': 'on', 'lc': 600}}),
     ['Urlaub bis 11.11. 11:35 -- Vorheizen laeuft']),
    ('h_urlaub', 'abgesenkt, unten', _u(**{'aus.verteiler': {'a': {'urlaub': {'aktiv': True, 'vorheizen_ab': '{T-60}'}}}, 'regler.urlaub_abgesenkt': {'s': 'on', 'lc': 660},
                                         'hk.schieber_stellwert': {'s': '-100'}}), ['Urlaub bis 11.11. 11:35 -- Vorheizen laeuft']),
    ('h_urlaub', 'abgesenkt, Hand', _u(**{'aus.verteiler': {'a': {'urlaub': {'aktiv': True, 'vorheizen_ab': '{T-60}'}}}, 'regler.urlaub_abgesenkt': {'s': 'on', 'lc': 660},
                                        'urlaub_hand': {'s': 'on'}}), ['Urlaub bis 11.11. 11:35 -- Vorheizen laeuft']),
    ('h_urlaub', 'abgesenkt, Estrich', _u(**{'aus.verteiler': {'a': {'urlaub': {'aktiv': True, 'vorheizen_ab': '{T-60}'}}}, 'regler.urlaub_abgesenkt': {'s': 'on', 'lc': 660},
                                           'hk.schieber_stellwert': {'s': '20'}, 'regler.estrich_an': {'s': 'on'}, 'regler.estrich_ziel': {'s': '20.0'}}),
     ['Urlaub bis 11.11. 11:35 -- Vorheizen laeuft']),
    ('h_urlaub', 'vorbei', {'regler.urlaub_bis': {'a': {'timestamp': '{E-60}'}}, 'regler.urlaub_ab': {'a': {'timestamp': '{E-86400}'}}}, []),
    ('h_notabschaltung', 'lesbar', {'_extra': {'notabschaltung': [{'name': 'WP', 'blind': False}]}}, []),   # ZEUGE_APP_V1
    ('h_notabschaltung', 'seit gestern nicht', {'_extra': {'notabschaltung': [{'name': 'WP', 'blind': True, 'grund': 'mit Kennwort geschuetzt'}]}},
     ['WP: Ob der Schalter noch von selbst ausgeht, wenn Home Assistant ausfaellt, ist seit ueber einem Tag nicht pruefbar (mit Kennwort geschuetzt)']),
    ('h_zeuge_fehler', 'App ihr eigener Zeuge', {'_melder': 'integration', '_extra': {'zeuge': {'treiber_status': 'FEHLER: x'}}}, ['Ob die Geraete der Vorgabe aus dem Plan folgen, ist nicht pruefbar: FEHLER: x']),
    ('h_eta_schieber', 'fehlt', {'hk.schieber_stellwert': None}, ['ETA-Schieber Haus fehlt {t:eta_schieber_klammer} -- der Haus-Wunsch kommt nicht an']),
    ('h_eta_schieber', 'unlesbar 61 min', {'hk.schieber_stellwert': {'s': 'unavailable', 'lc': 3660}}, ['ETA-Schieber Haus unlesbar (unavailable) seit 10:34']),
    ('h_eta_schieber', 'unlesbar 60 min', {'hk.schieber_stellwert': {'s': 'unavailable', 'lc': 3600}}, []),
    ('h_heizkreis', 'fehlt', {'heizkreis_zeuge': None}, ['Heizkreis-Zeuge fehlt ({e:heizkreis_zeuge}, gebaeude.yaml V3)']),
    ('h_heizkreis', 'unavailable', {'heizkreis_zeuge': {'s': 'unavailable', 'lc': 60}}, ['Heizkreis-Zeuge unlesbar (unavailable seit 11:34)']),
    ('h_heizkreis', 'unknown 35 min', {'heizkreis_zeuge': {'s': 'unknown', 'lc': 2100}}, []),
    ('h_heizkreis', 'unknown 36 min', {'heizkreis_zeuge': {'s': 'unknown', 'lc': 2160}}, ['Heizkreis-Zeuge unlesbar (unknown seit 10:59)']),
    ('h_heizkreis', 'unknown 35,5 min', {'heizkreis_zeuge': {'s': 'unknown', 'lc': 2130}}, ['Heizkreis-Zeuge unlesbar (unknown seit ']),
    ('h_heizkreis', 'zu wenig, Puffer reicht nicht', {'heizkreis_zeuge': {'s': 'on', 'lc': 600}, 'hk.mischer_soll_c': {'s': '35.04'}, 'hk.vorlauf_c': {'s': '31.26'},
                                                      'puffer.oben_c': {'s': '38.5'}},
     ['Haus-Heizkreis bekommt zu wenig seit 10:55: Vorlauf 31.3 statt 35.0 C, Puffer oben 38.5 C -- der Puffer reicht nicht']),
    ('h_heizkreis', 'zu wenig, Reserve 2', {'heizkreis_zeuge': {'s': 'on', 'lc': 600}, 'hk.mischer_soll_c': {'s': '35'}, 'hk.vorlauf_c': {'s': '31'},
                                            'puffer.oben_c': {'s': '38.5'}, 'regler.holz_reserve_k': {'s': '2'}},
     ['Haus-Heizkreis bekommt zu wenig seit 10:55: Vorlauf 31.0 statt 35.0 C, Puffer oben 38.5 C -- der Puffer reicht, Mischer oder Pumpe pruefen']),
    ('h_heizkreis', 'zu wenig, unklar', {'heizkreis_zeuge': {'s': 'on', 'lc': 600}, 'hk.mischer_soll_c': {'s': '35'}},
     ['Haus-Heizkreis bekommt zu wenig seit 10:55: Vorlauf - statt 35.0 C, Puffer oben - C -- Ursache unklar']),
    ('h_verteiler_rueckfall', 'alle drei', _ve(kurve='RUECKFALL Code', aufheiz='Wunsch nicht gelesen', stellschrauben='RUECKFALL Datei'),
     ['Verteiler: Heizkurve im Rueckfall -- RUECKFALL Code', 'Verteiler: Aufheizen gesperrt -- Wunsch nicht gelesen', 'Stellschrauben im Rueckfall -- RUECKFALL Datei']),
    ('h_verteiler_rueckfall', 'gute Werte', _ve(kurve='OK', aufheiz='aus: kein Bedarf', stellschrauben='OK'), []),
    ('h_lastprofil', 'ZU WENIG', {'aus.zeitreihe_plan_48h': {'a': {'last_quelle': 'ZU WENIG: Startprofil 3 kWh/Tag'}}},
     ['Lastprofil der Planung noch aus der Angabe des Standorts: Startprofil 3 kWh/Tag']),
    ('h_lastprofil', 'das gemessene Profil gilt weiter', {'aus.zeitreihe_plan_48h': {'a': {'last_quelle': 'ZU WENIG: Verlauf fehlt . das Lastprofil vom 1.1. gilt weiter'}}},
     ['Lastprofil der Planung: Verlauf fehlt . das Lastprofil vom 1.1. gilt weiter']),
    ('h_lastprofil', 'Quelle tot am ersten Tag', {'aus.zeitreihe_plan_48h': {'a': {'last_quelle': 'ZU WENIG: Verbrauch nicht gemessen (x) . Startprofil'}}},
     ['Lastprofil der Planung: Verbrauch nicht gemessen (x) . Startprofil']),
    ('h_lastprofil', 'Plan alt', {'aus.zeitreihe_plan_48h': {'a': {'last_quelle': 'ZU WENIG: x', 'publiziert_um': '{T-2760}'}}}, []),
]


def faelle_h_pruefen(nur=None, tab=None, kat=None, laut=False):
    """Selbsttest der Hinweise: BASIS still (Hinweise), dann jede Lage aus FAELLE_H -> [(hinweis, fall, grund)]"""
    tab = tab or TAB_TEST
    kat = kat or Katalog(KatAttrappe())
    j = ts(SELBST_UHR)
    fehl = []

    def lage(mods):
        m = mods(tab) if callable(mods) else mods
        L = Lage(baue_zustaende(fall_spec({k: v for k, v in m.items() if not k.startswith('_')}, tab), j, tab, kat), j, tab, kat)
        L.vorher = _wert(m.get('_vorher') or {}, j)
        L.extra = _wert(m.get('_extra') or {}, j)
        if '_melder' in m:
            L.melder = m['_melder']
        return L
    eh = rechne_hinweise(lage({}))
    laut_ = [k for k, r in eh.items() if r['texte'] or r['np']]
    if laut_:
        fehl.append(('*', 'BASIS still (Hinweise)', 'schlagen an: %s' % ', '.join('%s %s' % (k, (eh[k]['np'] or eh[k]['texte'][0])[:60]) for k in laut_)))
    for h, name, mods, erw in FAELLE_H:
        if nur is not None and h not in nur:
            continue
        L = lage(mods)
        r = rechne_hinweise(L)[h]
        if YAML_ABBAU and h in ABGEBAUT:
            erw = []   # YAML_ABBAU_V1
        if r['np'] and not (r['np'] == OHNE_RECHNER_GRUND and '_melder' in (mods if isinstance(mods, dict) else {}) and not erw):
            ok, grund = False, 'nicht pruefbar: %s' % r['np']
        else:
            ew = [erwartung_text(e, L, tab) for e in erw]
            ok = len(ew) == len(r['texte']) and all(t.startswith(e) for t, e in zip(r['texte'], ew))
            grund = 'erwartet %r, war %r' % (ew, r['texte'])
        if not ok:
            fehl.append((h, name, grund[:400]))
        if laut:
            print('  %s %s: %s' % ('ok  ' if ok else 'FEHL', h, name))
    return fehl



TAB_TEST = {   # Standort-Tabelle des Selbsttests (kuenstliche Namen; das Gate nimmt die echte)
    'fassung': NAMEN_FASSUNG,
    'listen': {'pv_zaehler': [['Dach A', 'pv.zaehler_tag[0]', True], ['Dach B', 'pv.zaehler_tag[1]', False], ['Dach C', 'pv.zaehler_tag[2]', True], ['Summe', 'pv.heute_kwh', False]],
               'lxc': [['m_haus', 'byd_pool', 'lauf', 'hausakku'], ['m_deckel', 'deckel_grund', 'lauf', 'hausakku'], ['m_zusatz', 'ecoflow_ziel_modus', 'lauf', 'zusatzakku'],
                       ['m_reihe', 'aus.zeitreihe_plan_48h', 'publiziert_um', None], ['m_strahl', 'aus.zeitstrahl', 'stand', None]],
               'kpi': [['K1', 'kpi_holz'], ['K2', 'kpi_waerme_signal'], ['K3', 'kpi_morgen'], ['K4', 'kpi_autarkie'], ['K5', 'kpi_solar'], ['K6', 'akku.deckel_effektiv']],
               'platte': [['P1', 'host_disk_free'], ['P2', 'aus.platte_frei']], 'ng_temps': ['ng_temp_werkstatt', 'ng_temp_garage', 'ng_temp_raum3'],
               'puls_jobs': [['j1', '1min'], ['j5', '5min'], ['js', 'std'], ['jt', 'tag']]},
    'texte': {'luefter_schalter': 'Schalter X', 'freigabe_klammer': '(Klammer K)'},
}
_TAB_NAMEN = ('automation_wp_steuerung', 'automation_wp_heartbeat', 'pv_rest_real', 'pv_morgen_real', 'sonne', 'pv_leistung_solarnet', 'wr_ausfall',
              'pv_prognose_ausfall', 'byd_pool', 'deckel_grund', 'ecoflow_ziel_modus', 'ecoflow_modus_alt', 'counter_stopp_heartbeat', 'wp_pth_kw',
              'isg_sole', 'isg_vorlauf', 'isg_volumenstrom', 'wp_thermisch_live', 'aussen_quellen', 'tagesbedarf_dyn', 'luefter_politik', 'luefter_tor',
              'luefter_kreisfolge', 'luefter_ueberschuss', 'luefter_aktor', 'luefter_automat', 'luefter_kreis_max', 'anlauf', 'systemcheck', 'kreis_ng',
              'kreis_haus', 'haus_mittel', 'haus_min', 'haus_max', 'host_disk_free', 'starts_echt', 'starts_heute', 'wp_netzbezug_dauer',
              'isg_soll_abweichung', 'wp_manager_aktiv', 'ha_fehler', 'motor_schweigt', 'kpi_holz', 'kpi_waerme_signal', 'kpi_morgen', 'kpi_autarkie',
              'kpi_solar', 'ng_temp_werkstatt', 'ng_temp_garage', 'ng_temp_raum3', 'wp_netzbezug_leistung', 'luefter_automatik', 'wp_letzter_verdichterlauf',
              'wp_letzte_sitzung')
TAB_TEST['namen'] = dict({k: 'sensor' + '.t_' + k for k in _TAB_NAMEN}, eta_praefix='sensor' + '.t_eta_', isg_praefix='sensor' + '.t_isg_',
                         isg_entry='KENNUNG' + '0TEST')
TAB_TEST_H = ('netz_saldo', 'heizkreis_zeuge', 'urlaub_hand')   # kuenstliche Namen wie _TAB_NAMEN
TAB_TEST_TEXTE_H = {'eta_schieber_klammer': '(Klammer E)'}
TAB_TEST['namen'].update({k: 'sensor' + '.t_' + k for k in TAB_TEST_H})
TAB_TEST['texte'].update(TAB_TEST_TEXTE_H)
BASIS = basis_mit_h(BASIS)



class KatAttrappe:
    """Katalog fuer den Selbsttest: jeder Schluessel bekannt, Rolle -> kuenstlicher Name; fehlt -> RolleFehlt"""
    class RolleFehlt(LookupError):
        pass

    def __init__(self, fehlt=()):
        self.fehlt = set(fehlt)

    def katalog(self):
        return {'eintraege': _KatAlle()}

    def ent(self, k):
        if k in self.fehlt:
            raise self.RolleFehlt(k)
        return 'sensor' + '.k_' + k.replace('.', '_')

    def liste(self, k):
        if k in self.fehlt:
            raise self.RolleFehlt(k)
        return ['sensor' + '.k_' + k.replace('.', '_') + '_' + str(i) for i in range(3)]


class _KatAlle:
    def __contains__(self, k):
        return True


_TOK = re.compile(r'\{(T|E|EI|H|D)([+-][0-9]+)?\}')


def _wert(v, j):
    """Zeit-Platzhalter der Faelle -> Werte (siehe Kopf des Selbsttests)"""
    if isinstance(v, dict):
        return {k: _wert(x, j) for k, x in v.items()}
    if isinstance(v, list):
        return [_wert(x, j) for x in v]
    if not isinstance(v, str):
        return v
    m = _TOK.fullmatch(v)
    if m and m.group(1) == 'E':
        return float(j + int(m.group(2) or 0))

    def ers(x):
        art, d = x.group(1), int(x.group(2) or 0)
        if art == 'T':
            return dt.datetime.fromtimestamp(j + d).astimezone().isoformat()
        if art == 'EI':
            return str(int(j + d))
        if art == 'H':
            return tsc(j + d, '%H:%M')
        if art == 'D':
            return tsc(j + d * 86400, '%Y-%m-%d')
        return str(j + d)
    return _TOK.sub(ers, v)


_WF_H = 1794304800                      # WAERME_FEHLT_V1: Beginn der Stunde von SELBST_UHR
_WF_TEXT = 'Das Haus kann kalt werden: '


_WF_KALT = 'Das Haus kann kalt werden: Es ist kuehler als sonst'


def _wf_raum(w=21.0, tage=3, steht_h=1, jetzt=None, heute=None, ab=1, fort_h=None):
    """RAUM_FEHLT_V1: der Merker des Raums: tage Tage davor jede Stunde w (oder w(Stunde), oder je Tag einer), der juengste vor ab Tagen, dazu seit wann der letzte Wert so steht"""
    t0 = _WF_H + 2100
    return {'raum': {'tage': dict({dt.datetime.fromtimestamp(t0 - 86400 * (k + ab - 1)).strftime('%Y-%m-%d'): [w(h - dt.datetime.fromtimestamp(t0).hour) if callable(w) else w[k - 1] if ist_liste(w) else w for h in range(24)] for k in range(1, tage + 1)},
                                  **({} if heute is None else {dt.datetime.fromtimestamp(t0).strftime('%Y-%m-%d'): [heute] * 24})), 'wert': jetzt, 'seit': t0 - 3600 * steht_h, 'fort': None if fort_h is None else t0 - 3600 * fort_h}}


def _wf(min_=116, std=None, an=None, um='{E-300}', lc=3600, wp='off', oben='35', vt=None, wm=None, haus=None, kanal=None, ab=None, merk=None, **mods):
    """ein Haus bei -5 C aussen: Kurve 29,2/43 C -> die Heizung braucht 39,55 C, unter 37,55 C fehlt Waerme; die Pause dauert schon eine Stunde, min_ Minuten stehen im Merker (dieser Takt bringt 5 dazu)"""
    v = {'wp_netz': {'aktiv': True, 'grund': 'kein Netz noetig'}, 'urlaub': {'aktiv': False}, 'kurve': 'OK: Kurve 29.2/43 C, Deckel 53 . Schieber 0 % . oben 35.0 . Soll -',
         'holz_ladung': {'ladungen': [], 'raum_c': None, 'grenze_c': 20.5}}
    w = {'zeiten': ['{T%+d}' % (3600 * k - 2100) for k in range(-1, 47)], 't_aussen': [20.0, -5.0] + [20.0] * 46, 'waermebedarf_kwh': [0.0, 3.0] + [0.0] * 46, 'abbrand_kwh': [2.0, 0.0] + [2.0] * 46}
    lu = (vt or {}).pop('_lu', 60)
    m = dict({'std': {str(_WF_H - 7200): min_} if std is None else std, 'um': um}, **(merk or {}))
    k = {'stand': '{T-40}', 'sperre_steht': True}   # der Kanal des Treibers
    if an is not None:
        m['an'] = an
    if ab is not None:
        m['aus_ab'] = ab
    return dict({'wp.verdichter': {'s': wp, 'lc': lc}, 'puffer.oben_c': {'s': oben}, 'aus.verteiler': {'lu': lu, 'a': dict(v, **(vt or {}))}, 'aus.waermeplan_48h': {'a': dict(w, **(wm or {}))},
                 '_extra': {} if haus == '-' else {'waerme_fehlt': dict({'deckel_c': 45.0, 'holz': False, 'kanal': dict(k, **(kanal or {}))}, **(haus or {}))}, '_vorher': {'waerme_fehlt': m}}, **mods)


_WF_R = lambda rc, la=(), grenze=20.5: {'holz_ladung': {'ladungen': list(la), 'raum_c': rc, 'grenze_c': grenze}}
_WF_K = lambda k, soll='-', d=75, vor='OK': {'kurve': '%s: Kurve %s C, Deckel %s . Schieber 0 %% . oben 35.0 . Soll %s' % (vor, k, d, soll)}
FAELLE += [   # WAERME_FEHLT_V1 (WAECHTER_V17)
    ('waerme_fehlt', 'gilt an diesem Haus nicht', _wf(900, haus='-'), []),
    ('waerme_fehlt', '116 + 5 min', _wf(), [_WF_TEXT]),
    ('waerme_fehlt', '115 + 5 min = genau die Schwelle', _wf(115), [_WF_TEXT]),
    ('waerme_fehlt', '114 + 5 min', _wf(114), []),
    ('waerme_fehlt', 'auf mehrere Stunden verteilt', _wf(std={str(_WF_H - 3600 * k): 29 for k in (2, 5, 9, 23)}), [_WF_TEXT]),
    ('waerme_fehlt', 'dieselbe Stunde zaehlt weiter', _wf(std={str(_WF_H): 116}), [_WF_TEXT]),
    ('waerme_fehlt', 'sie laeuft', _wf(wp='on'), []),
    ('waerme_fehlt', 'sie meldet sich nicht', _wf(wp='unavailable'), []),
    ('waerme_fehlt', 'Pause 30 min', _wf(lc=1800), []),
    ('waerme_fehlt', 'Pause 31 min', _wf(lc=1860), [_WF_TEXT]),
    ('waerme_fehlt', 'Puffer 37,5 C', _wf(oben='37.5'), [_WF_TEXT]),
    ('waerme_fehlt', 'Puffer 37,6 C', _wf(oben='37.6'), []),
    ('waerme_fehlt', 'Puffer tot', _wf(oben='unavailable'), []),
    ('waerme_fehlt', 'Kurve ueber dem Ladeziel, Puffer 44,9 C', _wf(oben='44.9', vt=_WF_K('38/65')), [_WF_TEXT]),
    ('waerme_fehlt', 'Kurve ueber dem Ladeziel, Puffer 45 C', _wf(oben='45', vt=_WF_K('38/65')), []),
    ('waerme_fehlt', 'Deckel der Heizkurve 34 C', _wf(vt=_WF_K('29.2/43', d=34)), []),
    ('waerme_fehlt', 'der Heizungsregler will nur 34 C', _wf(vt=_WF_K('29.2/43', '34.0')), []),
    ('waerme_fehlt', 'der Heizungsregler will 41 C', _wf(oben='38.9', vt=_WF_K('29.2/43', '41.0')), [_WF_TEXT]),
    ('waerme_fehlt', 'Heizkurve unbekannt', _wf(vt=_WF_K('29.2/43', vor='RUECKFALL Kurve,Schieber')), []),
    ('waerme_fehlt', 'nur der Schieber unbekannt', _wf(vt=_WF_K('29.2/43', vor='RUECKFALL Schieber')), [_WF_TEXT]),
    ('waerme_fehlt', 'die Fuehler im Puffer schweigen (oben -)', _wf(vt={'kurve': 'OK: Kurve 29.2/43 C, Deckel 53 . Schieber 0 % . oben - . Soll -'}), []),
    ('waerme_fehlt', 'aussen 7,9 C, Puffer zu kalt', _wf(oben='26', wm={'t_aussen': [-5.0, 7.9] + [-5.0] * 46}), [_WF_TEXT]),
    ('waerme_fehlt', 'aussen 8 C: das Haus kuehlt so schnell nicht aus', _wf(oben='26', wm={'t_aussen': [-5.0, 8.0] + [-5.0] * 46}), []),
    ('waerme_fehlt', 'die App sperrt sie nicht, sie steht trotzdem', _wf(kanal={'sperre_steht': False}), []),
    ('waerme_fehlt', 'ein Treiber, der es nicht sagt', _wf(kanal={'sperre_steht': None, 'status': 'OK: steht auf gesperrt (Absicht)', 'soll': {'wort': 'gesperrt'}}), []),
    ('waerme_fehlt', 'der Treiber schweigt seit gut 10 min', _wf(kanal={'stand': '{T-601}'}), []),
    ('waerme_fehlt', 'der Treiber meldete sich vor 10 min', _wf(kanal={'stand': '{T-600}'}), [_WF_TEXT]),
    ('waerme_fehlt', 'der Treiber meldet eine Minute voraus', _wf(kanal={'stand': '{T+60}'}), [_WF_TEXT]),
    ('waerme_fehlt', 'der Treiber meldet aus der Zukunft (Uhr verstellt)', _wf(kanal={'stand': '{T+61}'}), []),
    ('waerme_fehlt', 'Kanal ohne Zeit', _wf(kanal={'stand': None}), []),
    ('waerme_fehlt', 'der Verdichter kommt aus einer schwankenden Leistung: im Merker steht er seit 31 min', _wf(lc=20, ab='{E-1860}'), [_WF_TEXT]),
    ('waerme_fehlt', 'im Merker steht er seit 30 min', _wf(lc=20, ab='{E-1800}'), []),
    ('waerme_fehlt', 'im Merker steht er lange, aber die App stand dazwischen', _wf(125, lc=20, ab='{E-9000}', um='{E-660}', an=False, std={str(_WF_H - 3600): 119}), []),
    ('waerme_fehlt', 'ohne Kanal', _wf(haus={'kanal': None}), []),
    ('waerme_fehlt', 'ohne Kurve', _wf(vt={'kurve': None}), []),
    ('waerme_fehlt', 'Raum an der Grenze', _wf(vt=_WF_R(20.5)), []),
    ('waerme_fehlt', 'Raum darunter', _wf(vt=_WF_R(20.4)), [_WF_TEXT]),
    ('waerme_fehlt', 'Raum: 1,0 K kuehler als sonst, Puffer warm genug', _wf(oben='45', vt=_WF_R(19.5), merk=_wf_raum(20.5)), [_WF_KALT]),
    ('waerme_fehlt', 'Raum: 0,9 K kuehler als sonst', _wf(oben='45', vt=_WF_R(19.6), merk=_wf_raum(20.5)), []),
    ('waerme_fehlt', 'Raum: kuehler als sonst, aber 20,0 C', _wf(oben='45', vt=_WF_R(20.0), merk=_wf_raum(22.0)), []),
    ('waerme_fehlt', 'Raum: kuehler als sonst, 19,9 C', _wf(oben='45', vt=_WF_R(19.9), merk=_wf_raum(22.0)), [_WF_KALT]),
    ('waerme_fehlt', 'Raum: kuehler als sonst, aber an der Grenze dieses Hauses', _wf(oben='45', vt=_WF_R(19.0, grenze=19.0), merk=_wf_raum(22.0)), []),
    ('waerme_fehlt', 'Raum: heizt morgens sonst eine Stunde spaeter auf', _wf(oben='45', vt=_WF_R(19.0), merk=_wf_raum(lambda h: 19.0 if h <= -1 else 21.0)), []),
    ('waerme_fehlt', 'Raum: der Wert hing, eben bewegt er sich wieder', _wf(oben='45', vt=_WF_R(19.0), merk=_wf_raum(21.0, steht_h=12, jetzt=19.1)), [_WF_KALT]),
    ('waerme_fehlt', 'Raum: was sie kennt, ist acht bis zehn Tage alt', _wf(oben='45', vt=_WF_R(19.0), merk=_wf_raum(21.0, ab=8)), []),
    ('waerme_fehlt', 'Raum: was sie kennt, ist fuenf bis sieben Tage alt', _wf(oben='45', vt=_WF_R(19.0), merk=_wf_raum(21.0, ab=5)), [_WF_KALT]),
    ('waerme_fehlt', 'Raum: Tage aus der Zukunft (die Uhr ging vor)', _wf(oben='45', vt=_WF_R(19.0), merk=_wf_raum(21.0, ab=-4)), []),
    ('waerme_fehlt', 'Raum: erst zwei Tage bekannt', _wf(oben='45', vt=_WF_R(19.0), merk=_wf_raum(21.0, tage=2)), []),
    ('waerme_fehlt', 'Raum: der Tag heute zaehlt nicht zum Ueblichen', _wf(oben='45', vt=_WF_R(19.0), merk=_wf_raum(21.0, tage=2, heute=21.0)), []),
    ('waerme_fehlt', 'Raum: sieben Tage bekannt', _wf(oben='45', vt=_WF_R(19.8), merk=_wf_raum(21.0, tage=7)), [_WF_KALT]),
    ('waerme_fehlt', 'Raum: nachts immer kuehler, jetzt wie sonst um diese Zeit', _wf(oben='45', vt=_WF_R(19.0), merk=_wf_raum(lambda h: 19.0 if abs(h) <= 1 else 22.0)), []),
    ('waerme_fehlt', 'Raum: am Tag sonst so kuehl, um diese Zeit nicht', _wf(oben='45', vt=_WF_R(19.0), merk=_wf_raum(lambda h: 21.0 if abs(h) <= 1 else 19.0)), [_WF_KALT]),
    ('waerme_fehlt', 'Raum: der Fuehler haengt seit 12 h', _wf(oben='45', vt=_WF_R(19.0), merk=_wf_raum(21.0, steht_h=12, jetzt=19.0)), []),
    ('waerme_fehlt', 'Raum: derselbe Wert seit 11 h', _wf(oben='45', vt=_WF_R(19.0), merk=_wf_raum(21.0, steht_h=11, jetzt=19.0)), [_WF_KALT]),
    ('waerme_fehlt', 'Raum: Fuehler tot', _wf(oben='45', vt=_WF_R(None), merk=_wf_raum(21.0)), []),
    ('waerme_fehlt', 'Raum: sie laeuft, es ist kuehler als sonst', _wf(oben='45', vt=_WF_R(19.0), merk=_wf_raum(21.0), wp='on'), []),
    ('waerme_fehlt', 'Raum: auch kurze Pausen zaehlen', _wf(oben='45', vt=_WF_R(19.0), merk=_wf_raum(21.0), lc=60), [_WF_KALT]),
    ('waerme_fehlt', 'Raum: an zwei Tagen (Wochenende) war es um diese Zeit auch so kuehl', _wf(oben='45', vt=_WF_R(19.0), merk=_wf_raum([19.0, 19.0, 21.0, 21.0, 21.0, 21.0, 21.0], tage=7)), []),
    ('waerme_fehlt', 'Raum: nur an einem Tag war es auch so kuehl', _wf(oben='45', vt=_WF_R(19.0), merk=_wf_raum([19.0, 21.0, 21.0, 21.0], tage=4)), [_WF_KALT]),
    ('waerme_fehlt', 'Raum: draussen 8 C', _wf(oben='45', vt=_WF_R(19.0), merk=_wf_raum(21.0), wm={'t_aussen': [-5.0, 8.0] + [-5.0] * 46}), []),
    ('waerme_fehlt', 'Raum: das Haus heizt kaum', _wf(oben='45', vt=_WF_R(19.0), merk=_wf_raum(21.0), wm={'waermebedarf_kwh': [3.0, 0.3] + [3.0] * 46}), []),
    ('waerme_fehlt', 'Raum: ohne lesbare Heizkurve', _wf(oben='45', vt=dict(_WF_R(19.0), kurve=None), merk=_wf_raum()), [_WF_KALT]),
    ('waerme_fehlt', 'Raum: Puffer unlesbar', _wf(oben='unavailable', vt=_WF_R(19.0), merk=_wf_raum()), [_WF_KALT]),
    ('waerme_fehlt', 'Raum: Puffer zu kalt, Haus wie sonst', _wf(vt=_WF_R(20.4), merk=_wf_raum()), [_WF_TEXT + 'Die App']),
    ('waerme_fehlt', 'Raum: gemeldet wegen Puffer, der Satz bleibt', _wf(oben='45', an=True, vt=_WF_R(19.0), merk=_wf_raum()), [_WF_TEXT + 'Die App']),
    ('waerme_fehlt', 'Raum: gemeldet wegen Raum, der Satz bleibt', _wf(an=True, vt=_WF_R(20.4), merk=dict(_wf_raum(), kalt=True)), [_WF_KALT]),
    ('waerme_fehlt', 'Raum: Merker kaputt', _wf(oben='45', vt=_WF_R(19.0), merk={'raum': {'tage': {'x': [1], 'y': 3}, 'seit': 'x'}}), []),
    ('waerme_fehlt', 'Holz ist in 12 h geplant', _wf(haus={'holz': True}, vt=_WF_R(None, ['12.11. 06:00', '10.11. 23:35'])), []),
    ('waerme_fehlt', 'Holz ist erst in gut 12 h geplant', _wf(haus={'holz': True}, vt=_WF_R(None, ['10.11. 23:36', '12.11. 06:00'])), [_WF_TEXT]),
    ('waerme_fehlt', 'die Holzladung laeuft wohl seit einer Stunde', _wf(haus={'holz': True}, vt=_WF_R(None, ['10.11. 10:35'])), []),
    ('waerme_fehlt', 'die Holzladung fiel aus', _wf(haus={'holz': True}, vt=_WF_R(None, ['10.11. 10:34'])), [_WF_TEXT]),
    ('waerme_fehlt', 'Zeit der Holzladung unlesbar', _wf(haus={'holz': True}, vt=_WF_R(None, ['heute abend'])), []),
    ('waerme_fehlt', 'Holz brennt', _wf(haus={'holz': True}, wm={'abbrand_kwh': [0.0, 0.5] + [0.0] * 46}), []),
    ('waerme_fehlt', 'Holzkessel, aber niemand soll heizen', _wf(haus={'holz': True}), [_WF_TEXT]),
    ('waerme_fehlt', 'Netz gesperrt', _wf(vt={'wp_netz': {'aktiv': False, 'grund': 'aus'}}), []),
    ('waerme_fehlt', 'Urlaub', _wf(vt={'urlaub': {'aktiv': True}}), []),
    ('waerme_fehlt', 'Urlaub eingetragen, das Haus heizt noch wie immer', _wf(vt={'urlaub': {'aktiv': True, 'absenken_ab': '{T+86400}'}}), [_WF_TEXT]),
    ('waerme_fehlt', 'Raum: Urlaub', _wf(oben='45', vt=dict(_WF_R(17.0), urlaub={'aktiv': True}), merk=_wf_raum(21.0)), []),
    ('waerme_fehlt', 'Raum: der Urlaub kommt erst', _wf(oben='45', vt=dict(_WF_R(19.0), urlaub={'aktiv': True, 'absenken_ab': '{T+86400}'}), merk=_wf_raum(21.0)), [_WF_KALT]),
    ('waerme_fehlt', 'Raum: seit 23 h aus dem Urlaub zurueck', _wf(oben='45', vt=_WF_R(19.0), merk=_wf_raum(21.0, fort_h=23)), []),
    ('waerme_fehlt', 'Raum: seit 24 h aus dem Urlaub zurueck', _wf(oben='45', vt=_WF_R(19.0), merk=_wf_raum(21.0, fort_h=24)), [_WF_KALT]),
    ('waerme_fehlt', 'angehalten', _wf(vt={'wp_angehalten': {'seit': 'x'}}), []),
    ('waerme_fehlt', 'Ruhezeit', _wf(vt={'wp_ruhe': {'bis': '06:00'}}), []),
    ('waerme_fehlt', 'Plan im Ausfall', _wf(vt={'status': 'AUSFALL: x'}), []),
    ('waerme_fehlt', 'Plan meldet kein OK', _wf(vt={'status': 'FEHLER: nicht OK'}), []),
    ('waerme_fehlt', 'Home Assistant startet gerade', _wf(anlauf={'lc': 840}), []),
    ('waerme_fehlt', 'Home Assistant laeuft genau so lange, wie der Anlauf dauert', _wf(anlauf={'lc': S['anlauf_min'] * 60}), []),
    ('waerme_fehlt', 'Plan 44 min alt', _wf(vt={'_lu': 2640}), [_WF_TEXT]),
    ('waerme_fehlt', 'Plan 46 min alt', _wf(vt={'_lu': 2760}), []),
    ('waerme_fehlt', 'das Haus heizt wenig', _wf(wm={'waermebedarf_kwh': [0.0, 0.31] + [0.0] * 46}), [_WF_TEXT]),
    ('waerme_fehlt', 'das Haus heizt kaum', _wf(wm={'waermebedarf_kwh': [3.0, 0.3] + [3.0] * 46}), []),
    ('waerme_fehlt', 'die Stunde beginnt gerade', _wf(std={str(_WF_H + 2100): 116}, wm={'zeiten': ['{T%+d}' % (3600 * k) for k in range(-1, 47)]}), [_WF_TEXT]),
    ('waerme_fehlt', 'Waermeplan zu kurz', _wf(wm={'t_aussen': [-5.0] * 47}), []),
    ('waerme_fehlt', 'Waermeplan von gestern', _wf(wm={'zeiten': ['{T%+d}' % (3600 * k - 200000) for k in range(48)]}), []),
    ('waerme_fehlt', 'die App stand 10 min', _wf(110, um='{E-600}'), [_WF_TEXT]),
    ('waerme_fehlt', 'die App stand 11 min', _wf(119, um='{E-660}'), []),
    ('waerme_fehlt', 'erster Takt', _wf(119, um=None), []),
    ('waerme_fehlt', 'gemeldet, Rest 60 min', _wf(60, an=True, wp='on'), [_WF_TEXT]),
    ('waerme_fehlt', 'gemeldet, Rest 59 min', _wf(59, an=True, wp='on'), []),
    ('waerme_fehlt', 'nicht gemeldet, Rest 60 min', _wf(60, an=False, wp='on'), []),
    ('waerme_fehlt', 'nach 25 Stunden vergessen', _wf(std={str(_WF_H + 2100 - 90000): 300, str(_WF_H - 3600): 100}), []),
    ('waerme_fehlt', 'Stunden aus der Zukunft (Uhr verstellt)', _wf(std={str(_WF_H + 7200): 300, str(_WF_H - 3600): 100}), []),
    ('waerme_fehlt', 'der letzte Takt liegt in der Zukunft: nichts dazu, nichts weg', _wf(121, um='{E+600}'), [_WF_TEXT]),
    ('waerme_fehlt', 'kurz davor zaehlt es noch', _wf(std={str(_WF_H + 2160 - 90000): 20, str(_WF_H - 3600): 100}), [_WF_TEXT]),
    ('waerme_fehlt', 'zwei Takte kurz nacheinander', _wf(119.99, um='{E-1}'), [_WF_TEXT]),
    ('waerme_fehlt', 'Merker kaputt', _wf(std='x'), []),
]


def _ws(ab=8160, raum=19.5, kanal=None, merk=None, lc=30000, **k):
    """STEHT_SELBST_V1: dasselbe Haus, die App haelt die Waermepumpe nicht an, sie steht trotzdem seit ab Sekunden; der Puffer waere warm genug"""
    return _wf(0, lc=lc, oben=k.pop('oben', '45'), vt=dict(_WF_R(raum), **(k.pop('vt', None) or {})), kanal=dict({'sperre_steht': False, 'am_geraet_aus': None, 'geraet_aus_merk': None}, **(kanal or {})),
               merk=dict(_wf_raum(20.5), **dict({'steht_ab': '{E-%d}' % ab, 'kuehl_ab': '{E-3600}'}, **(merk or {}))), **k)


_WS_TEXT = 'Das Haus kann kalt werden: Es ist kuehler als sonst, und die Waermepumpe steht seit Stunden, ohne dass die App sie anhaelt.'
FAELLE += [   # STEHT_SELBST_V1 (24.12.2026)
    ('waerme_fehlt', 'steht von selbst: 136 min, 1,0 K kuehler als sonst', _ws(), [_WS_TEXT]),
    ('waerme_fehlt', 'steht von selbst: 135 min, vielleicht eine Sperrzeit', _ws(8100), []),
    ('waerme_fehlt', 'steht von selbst: der Verdichter lief vor 135 min noch', _ws(20000, lc=8100, merk={'aus_ab': '{E-8100}'}), []),
    ('waerme_fehlt', 'steht von selbst: wie lange, weiss sie noch nicht', _ws(merk={'steht_ab': None}), []),
    ('waerme_fehlt', 'steht von selbst: erst 59 min kuehler, vielleicht nur gelueftet', _ws(merk={'kuehl_ab': '{E-3540}'}), []),
    ('waerme_fehlt', 'steht von selbst: eben erst kuehler', _ws(merk={'kuehl_ab': None}), []),
    ('waerme_fehlt', 'steht von selbst: 0,9 K kuehler als sonst', _ws(raum=19.6), []),
    ('waerme_fehlt', 'steht von selbst: nur der Puffer ist kalt', _ws(raum=20.2, oben='30'), []),
    ('waerme_fehlt', 'steht von selbst: schon gemeldet, der Raum erholt sich', _ws(raum=20.2, merk={'steht': True}), [_WS_TEXT]),
    ('waerme_fehlt', 'steht von selbst: schon gemeldet, jetzt ist es warm', _ws(raum=20.5, merk={'steht': True}), []),
    ('waerme_fehlt', 'steht von selbst: schon gemeldet, draussen ist es mild', _ws(wm={'t_aussen': [8.0] * 48}, merk={'steht': True}), []),
    ('waerme_fehlt', 'steht von selbst: schon gemeldet, jetzt laeuft sie', _ws(wp='on', merk={'steht': True}), []),
    ('waerme_fehlt', 'steht von selbst: am Geraet ausgeschaltet', _ws(kanal={'am_geraet_aus': '{T-9000}'}), []),
    ('waerme_fehlt', 'steht von selbst: am Geraet ausgeschaltet, gerade nicht lesbar', _ws(kanal={'geraet_aus_merk': '{T-9000}'}), []),
    ('waerme_fehlt', 'steht von selbst: die App haelt sie an, noch keine zwei Stunden', _ws(kanal={'sperre_steht': True}), []),
    ('waerme_fehlt', 'steht von selbst: der Treiber sagt nichts dazu', _ws(kanal={'sperre_steht': None}), []),
    ('waerme_fehlt', 'steht von selbst: der Treiber kann ihre Griffe nicht lesen', _ws(kanal={'status': 'FEHLER: Griff unlesbar'}), []),
    ('waerme_fehlt', 'steht von selbst: eine andere Regel stellt sie', _ws(kanal={'status': 'STOPP: FREMD'}), []),
    ('waerme_fehlt', 'steht von selbst: kein Fuehler oben im Puffer', _ws(oben='unavailable'), [_WS_TEXT]),
    ('waerme_fehlt', 'steht von selbst: die Auskunft ist alt', _ws(kanal={'stand': '{T-601}'}), []),
    ('waerme_fehlt', 'steht von selbst: der Plan nimmt gerade kein Netz', _ws(vt={'wp_netz': {'aktiv': False}}), [_WS_TEXT]),
    ('waerme_fehlt', 'steht von selbst: im Urlaub', _ws(vt={'urlaub': {'aktiv': True}}), []),
    ('waerme_fehlt', 'steht von selbst: 8 C draussen', _ws(wm={'t_aussen': [8.0] * 48}), []),
    ('waerme_fehlt', 'steht von selbst: gleich kommt Holz', _ws(haus={'holz': True}, vt=_WF_R(19.5, ['10.11. 13:00'])), []),
    ('wp_haengt', 'ohne eigenen Rechner ist eine satte Waermepumpe kein Fehler', {'_melder': 'integration', 'wp.sg4': {'s': 'on', 'lc': 9000}, 'wp.verdichter': {'s': 'off', 'lc': 9000}}, []),
]


_LF_KURZ = 'Der Hausakku hat nicht aus dem Netz geladen'
_LF_TEXT = 'Der Hausakku hat nicht aus dem Netz geladen, obwohl der Plan es wollte (ab 10.11. 11:10). '
_LF_OK = 'OK: steht auf laden (Absicht)'


def _lf(min_=16, lade='0', kanal=None, haus=None, zeile=None, sw=None, vor=None, soc='50', ziel=None, einheit='W', eigen=None, folge=0, byd='scharf', **mods):
    """der Hausakku soll seit 20 min mit 3 kW aus dem Netz laden und tut es nicht; min_ Minuten stehen im Merker (dieser Takt bringt 5 dazu)"""
    z = dict({'ab': '{T-400}', 'bis': '{T+500}', 'wort': 'laden', 'zusatz': {'ladeleistung_w': 3000}}, **(zeile or {}))
    A = {'hausakku': dict({'status': 'OK', 'zeilen': [{'ab': '{T-1300}', 'bis': '{T-400}', 'wort': 'frei', 'zusatz': {}}, z]}, **(sw or {}))}
    if ziel is not None:
        A['ladeziel'] = {'zeilen': [{'ab': '{T-400}', 'bis': None, 'wort': 'frei', 'zusatz': {'ladeziel_pct': ziel}}]}
    if eigen:   # wie byd_manager.py: der Kanal nennt den Wunsch, die Begruendung die Entscheidung
        haus = {'weg': 'eigen'}
        kanal = {'status': 'OK: Hausakku aus der Absicht (Drossel -, Grenze -, Netzladen 3000 W, Auto 0 W; gleich)'}
        mods['aus.byd_manager_modus'] = {'s': 'scharf', 'a': {'begruendung': '[Netzladen %s] [Viertel] frei' % (eigen if ':' in eigen else eigen + ': 3000 W (x)'), 'schreibfehler_folge': folge, 'betrieb': byd}}
    H = dict({'weg': 'evcc', 'scharf': True, 'absicht': A, 'not_aus': False, 'kanal': dict({'stand': '{T-40}', 'betrieb': 'scharf', 'status': _LF_OK, 'meldungen': []}, **(kanal or {}))}, **(haus or {}))
    m = dict({'um': '{E-300}', 'soll': True, 'min': min_, 'ok': 0.0, 'ab': '{E-1500}', 'zuletzt': '{E-300}', 'grund': 'folgt', 'an': False}, **(vor or {}))
    return dict({'akku.soc': {'s': soc}, 'akku.lade_w': {'s': lade, 'a': {'unit_of_measurement': einheit}}, 'netz.w': {'s': lade, 'a': {'unit_of_measurement': einheit}}, '_extra': {'laden_fehlt': H}, '_vorher': {'laden_fehlt': m}}, **mods)


_LF = lambda g: [_LF_TEXT + LADEN_FEHLT_TEXT[g]]   # noqa: E731
_LF_NEIN = {'status': 'FEHLER: evcc antwortet nicht'}
_LF_AN = {'an': True, 'min': 40.0}
_LF_WP = {'meldungen': ['Schutz netzladen_gesperrt_bei_wp greift: x unlesbar (unavailable)']}
_LF_HAND = 'PAUSE: Handvorrang -- Hand: x steht auf a, zuletzt geschrieben b (seit 60 s, Pause 900 s) -- nichts geschrieben'


def _lf_haengt(lade_s, soc_s, netz):
    m = _lf(**{'netz.w': {'s': netz, 'a': {'unit_of_measurement': 'W'}}})
    m['akku.lade_w'], m['akku.soc'] = dict(m['akku.lade_w'], lu=lade_s), dict(m['akku.soc'], lu=soc_s)
    return m


def _lf_evcc(grund, reif=(), stunden=2):
    """evcc antwortet nicht (Lage aus eingang_tot), und die Meldung des Akkus steht schon mit diesem Grund"""
    e, f = _et(dict(_EV), eingang={'evcc': '{E-%d}' % (3600 * stunden + 200), 'evcc_tot': '{E-%d}' % (3600 * stunden + 60)}), _lf(vor=dict(_LF_AN, grund=grund), kanal=_LF_NEIN)
    return dict(e, _vorher=dict(e['_vorher'], befund_reif=reif, **f['_vorher']), **{k: f[k] for k in ('akku.soc', 'akku.lade_w', '_extra')})


_VF = lambda kanal=None, vor=None, **k: {'_extra': dict({'geraete': [{'id': 'p', 'name': 'Poolpumpe', 'stellweg': 'ding_p', 'scharf': True, 'kanal': dict({   # noqa: E731
    'stand': '{T-30}', 'betrieb': 'scharf', 'status': 'OK: frei (Normalzustand)', 'soll': {'p': 'off'}, 'absicht_soll': {'wort': 'frei', 'quelle': 'Normalzustand', 'grund': 'Absicht alt (45 min, Grenze 30)'}}, **(kanal or {}))}]}, **k),
    '_vorher': {'vorgabe_fehlt': {'ding_p': dict({'seit': '{E-1200}', 'um': '{E-300}', 'ganz': True, 'grund': 'x'}, **(vor or {}))}}}
_VF_T = 'Ohne gueltigen Auftrag aus dem Plan seit '
FAELLE += [   # VORGABE_FEHLT_V1
    ('vorgabe_fehlt', 'nichts eingeschaltet', {'_extra': {}}, []),
    ('vorgabe_fehlt', '20 min ohne Auftrag', _VF(), [_VF_T]),
    ('vorgabe_fehlt', 'erst 19 min', _VF(vor={'seit': '{E-1140}'}), []),
    ('vorgabe_fehlt', 'der erste Takt', _VF(vor={'um': '{E-721}'}), []),
    ('vorgabe_fehlt', 'nach 12 min ohne Takt', _VF(vor={'um': '{E-720}'}), [_VF_T]),
    ('vorgabe_fehlt', 'Merker aus der Zukunft', _VF(vor={'um': '{E+60}'}), []),
    ('vorgabe_fehlt', 'Merker verdreht', _VF(vor={'seit': '{E-1200}', 'um': '{E-1260}'}), []),
    ('vorgabe_fehlt', 'der Auftrag gilt, Kanal 5 min alt', _VF({'stand': '{T-300}', 'absicht_soll': {'wort': 'frei', 'quelle': 'Absicht', 'grund': 'x'}}), []),
    ('vorgabe_fehlt', 'der Auftrag galt, Kanal aelter: der letzte Stand zaehlt', _VF({'stand': '{T-301}', 'absicht_soll': {'wort': 'frei', 'quelle': 'Absicht', 'grund': 'x'}}), [_VF_T]),
    ('vorgabe_fehlt', 'der Auftrag gilt, Kanal eine Minute voraus', _VF({'stand': '{T+60}', 'absicht_soll': {'wort': 'frei', 'quelle': 'Absicht', 'grund': 'x'}}), []),
    ('vorgabe_fehlt', 'Kanal aus der Zukunft', _VF({'stand': '{T+61}'}, {'um': '{E-721}'}), []),
    ('vorgabe_fehlt', 'die Automatik ist aus', _VF({'betrieb': 'schatten'}), []),
    ('vorgabe_fehlt', 'der Auftrag gilt', _VF({'absicht_soll': {'wort': 'frei', 'quelle': 'Absicht', 'grund': 'x'}}), []),
    ('vorgabe_fehlt', 'steht nicht im Plan', _VF({'status': 'NICHT GESTELLT: Stellweg ding_p fehlt in der Absicht (kein Ding an seinem Platz)', 'absicht_soll': None}), [_VF_T]),
    ('vorgabe_fehlt', 'der ganze Plan: ein anderer sagt es schon', _VF(absicht_lage={'bytes': 1, 'fehler': 'FEHLER: x', 'weg': []}), []),
    ('vorgabe_fehlt', 'kein Plan', dict(_VF(), **{'aus.verteiler': {'a': {'status': 'FEHLER: x'}}}), []),
    ('vorgabe_fehlt', 'eben gestartet', dict(_VF(), anlauf={'s': 'ok', 'lc': 900}), []),
    ('vorgabe_fehlt', 'der eigene Rechner sagt es schon', dict(_VF(), **{'aus.platte_frei': {'a': {'treiber_status': 'BEFUND', 'treiber_befunde': [{'text': 'Die Vorgabe aus dem Plan kommt nicht an -- x', 'art': 'plan', 'stellweg': 'hausakku'}]}}}), []),
    ('vorgabe_fehlt', 'dort nur ein Geraet', dict(_VF({'absicht_soll': {'wort': 'frei', 'quelle': 'Normalzustand', 'grund': 'keine Zeile fuer jetzt (0 Zeilen)'}}),
                                                  **{'aus.platte_frei': {'a': {'treiber_status': 'BEFUND', 'treiber_befunde': [{'text': 'Die Vorgabe aus dem Plan kommt nicht an -- x', 'art': 'plan', 'stellweg': 'hausakku'}]}}}), [_VF_T]),
    ('vorgabe_fehlt', 'Datei der Schalter unlesbar', {'_extra': {'sperre_lage': {'ruht': 'alle', 'kaputt': 'Die App stellt nichts mehr: x'}}}, ['Die App stellt nichts mehr: x']),
    ('vorgabe_fehlt', 'Waermepumpe: Datei unlesbar', {'_extra': {'sperre_lage': {'kaputt': SPERRE_WP_KAPUTT + 'x'}}}, [SPERRE_WP_KAPUTT]),
    ('vorgabe_fehlt', 'das sagt schon der eigene Rechner', {'_extra': {'sperre_lage': {'kaputt': SPERRE_WP_KAPUTT + 'x'}}, 'aus.platte_frei': {'a': {'wp_sperre': {'kaputt': True, 'seit': None}}}}, []),
    ('vorgabe_fehlt', 'nur der Not-Aus', {'_extra': {'sperre_lage': {'ruht': 'not_aus'}}}, []),
    ('vorgabe_fehlt', 'der Planer schweigt seit 20 min', dict(_VF(), **{'aus.verteiler': {'lu': 1200}}), [_VF_T]),
    ('vorgabe_fehlt', 'der Planer schweigt seit 21 min: gleich heisst es Kein Plan', dict(_VF(), **{'aus.verteiler': {'lu': 1260}}), []),
    ('vorgabe_fehlt', 'ebenso, aber es stand schon da', (lambda x: dict(x, _vorher=dict(x['_vorher'], befunde=[_VF_T + 'x']), **{'aus.verteiler': {'lu': 1260}}))(_VF()), [_VF_T]),
]
FAELLE_H += [   # TEIL_FEHLT_V1: mit _VF
    ('h_teil_fehlt', 'die fehlende Vorgabe steht schon da', dict(_VF(), **_ve(teile_fehl=[{'teil': 'x', 'seit': '{T-1200}', 'text': 'die Vorgabe', 'stellwege': ['ding_p']}, {'teil': 'y', 'seit': '{T-1200}', 'text': 'die Sterne', 'stellwege': []}])),
     ['Der Plan rechnet seit 10.11. 11:15 ohne die Sterne -- in diesem']),
]
_AG = lambda geraete=None, **k: {'_extra': dict({'absicht_lage': dict({'bytes': 9000, 'fehler': None, 'weg': []}, **k)}, **({'geraete': geraete} if geraete else {}))}   # noqa: E731
FAELLE += [   # ABSICHT_GROSS_V1 (P1-B38)
    ('absicht_gross', 'kein frischer Plan', {'_extra': {}}, []),
    ('absicht_gross', 'uebliche Groesse', _AG(), []),
    ('absicht_gross', 'knapp unter der Warnung', _AG(bytes=ABSICHT_WARN_B - 1), []),
    ('absicht_gross', 'an der Warnung', _AG(bytes=ABSICHT_WARN_B), ['Der Plan wird bald zu gross: sehr viele Geraete']),
    ('absicht_gross', 'nach dem Kuerzen wieder klein', _AG(eng=True), ['Der Plan wird bald zu gross: sehr viele Geraete']),
    ('absicht_gross', 'ein Geraet ohne Auftrag', _AG([{'id': 'p', 'name': 'Poolpumpe', 'stellweg': 'ding_p'}], bytes=60000, weg=['ding_p']), ['Der Plan ist zu gross, einige Geraete stehen ohne Auftrag: Poolpumpe -- nicht']),
    ('absicht_gross', 'zwei ohne Auftrag', _AG(weg=['ding_p', 'hausakku']), ['Der Plan ist zu gross, einige Geraete stehen ohne Auftrag: ding_p, Hausakku -- nicht']),
    ('absicht_gross', 'viele ohne Auftrag', _AG(weg=['a', 'b', 'c', 'd', 'e']), ['Der Plan ist zu gross, einige Geraete stehen ohne Auftrag: a, b, c und 2 weitere -- nicht']),
    ('absicht_gross', 'die Automatik des Geraets ist aus', _AG([{'id': 'p', 'name': 'Poolpumpe', 'stellweg': 'ding_p', 'scharf': False}], bytes=60000, weg=['ding_p']), ['Der Plan wird bald zu gross: sehr viele Geraete']),
    ('absicht_gross', 'nicht gebildet', _AG(bytes=60000, fehler='FEHLER: ValueError: x', weg=['a']), ['Der Plan erreicht die Geraete nicht: FEHLER: ValueError: x -- alle']),
]
FAELLE += [   # LADEN_FEHLT_V1 (WAECHTER_V18)
    ('einrichtung_gilt', 'es gibt keine Aenderungen, oder sie gelten', {}, []),
    ('einrichtung_gilt', 'ein Geraet passt nicht', {'_extra': {'einrichtung': {'grund': 'Ding x1: y', 'unlesbar': False, 'geraete': {'x1': 'Pumpe'}}}},
     ['Spaetere Aenderungen an der Einrichtung gelten nicht, die Geraete von dort steuert niemand -- es passt nicht: Pumpe. Bitte bei Konfigurieren, Geraete entfernen und neu hinzufuegen']),
    ('einrichtung_gilt', 'die Datei ist beschaedigt', {'_extra': {'einrichtung': {'grund': '', 'unlesbar': True, 'geraete': {}}}},
     ['Spaetere Aenderungen an der Einrichtung gelten nicht -- die Datei ist beschaedigt, bitte die App aus einer Sicherung von Home Assistant wiederherstellen']),
    ('laden_fehlt', 'gilt an diesem Haus nicht', _lf(900, _extra={}), []),
    ('laden_fehlt', '16 + 5 min', _lf(), _LF('folgt')),
    ('laden_fehlt', '15 + 5 min = genau die Schwelle', _lf(15), _LF('folgt')),
    ('laden_fehlt', '14 + 5 min', _lf(14), []),
    ('laden_fehlt', 'im letzten Takt sollte er noch nicht laden', _lf(vor={'soll': False}), []),
    ('laden_fehlt', 'die App stand 10 min', _lf(10, vor={'um': '{E-600}'}), _LF('folgt')),
    ('laden_fehlt', 'die App stand 11 min', _lf(19, vor={'um': '{E-660}'}), []),
    ('laden_fehlt', 'der letzte Takt liegt in der Zukunft', _lf(vor={'um': '{E+300}'}), []),
    ('laden_fehlt', 'er laedt', _lf(lade='2900'), []),
    ('laden_fehlt', 'er laedt, der Zaehler nennt kW', _lf(lade='2.9', einheit='kW'), []),
    ('laden_fehlt', 'er laedt langsamer als geplant', _lf(lade='600'), []),
    ('laden_fehlt', 'er laedt kaum', _lf(lade='599'), _LF('folgt')),
    ('laden_fehlt', 'kleine Leistung geplant, der Wert rauscht', _lf(lade='49', zeile={'zusatz': {'ladeleistung_w': 100}}), _LF('folgt')),
    ('laden_fehlt', 'kleine Leistung geplant, er laedt', _lf(lade='50', zeile={'zusatz': {'ladeleistung_w': 100}}), []),
    ('laden_fehlt', 'seine Leistung ist nicht lesbar', _lf(lade='unavailable'), []),
    ('laden_fehlt', 'sein Ladestand ist nicht lesbar', _lf(soc='unavailable'), []),
    ('laden_fehlt', 'eigener Rechner: fast voll', _lf(soc='92', eigen='scharf', **{'akku.deckel_effektiv': {'s': '100'}}), []),
    ('laden_fehlt', 'eigener Rechner: noch nicht fast voll', _lf(soc='91.9', eigen='scharf', **{'akku.deckel_effektiv': {'s': '100'}}), _LF('folgt')),
    ('laden_fehlt', 'ab 75 % kann es seine eigene Obergrenze sein, die niemand kennt', _lf(soc='75'), []),
    ('laden_fehlt', 'knapp unter 75 %', _lf(soc='74.9'), _LF('folgt')),
    ('laden_fehlt', 'Leistung und Ladestand haengen seit 20 min, das Haus zieht aber Strom fuers Laden', _lf_haengt(1200, 1200, '2400'), []),
    ('laden_fehlt', 'der Ladestand kam vor gut 19 min, das Laden kaeme an', _lf_haengt(1200, 1199, '2400'), _LF('folgt')),
    ('laden_fehlt', 'beide haengen, das Haus zieht zu wenig fuers Laden', _lf_haengt(1200, 1200, '2399'), _LF('folgt')),
    ('laden_fehlt', 'nur die Leistung haengt, der Ladestand steigt um 2', _lf(vor={'tief': 48.0}, **{'akku.lade_w': {'s': '0', 'lu': 1200, 'a': {'unit_of_measurement': 'W'}}}), []),
    ('laden_fehlt', 'der Ladestand pendelt um 1', _lf(vor={'tief': 49.0}, **{'akku.lade_w': {'s': '0', 'lu': 1200, 'a': {'unit_of_measurement': 'W'}}}), _LF('folgt')),
    ('laden_fehlt', 'ein Takt ohne lesbaren Standort vergisst nichts', _lf(vor=_LF_AN, haus={'weg': None}), _LF('folgt')),
    ('laden_fehlt', 'der Grund im Merker ist kein Text', _lf(vor=dict(_LF_AN, grund=[1], oben=['x', None], tief='x')), [_LF_TEXT + LADEN_FEHLT_TEXT['nein']]),
    ('laden_fehlt', 'der Merker ist keine Zahl', _lf(vor={'min': 'nan', 'ok': [], 'ab': 'x', 'zuletzt': None}), []),
    ('laden_fehlt', 'eigener Rechner: kurz vor dem Ladeziel 70', _lf(soc='67', ziel=70, eigen='scharf'), []),
    ('laden_fehlt', 'eigener Rechner: noch nicht kurz vor dem Ladeziel 70', _lf(soc='66.9', ziel=70, eigen='scharf'), _LF('folgt')),
    ('laden_fehlt', 'eigener Rechner, Ladeziel 100', _lf(soc='92', ziel=100, eigen='scharf'), []),
    ('laden_fehlt', 'der Plan will jetzt nur halten', _lf(zeile={'wort': 'halten', 'zusatz': {'entladen_max_w': 0}}), []),
    ('laden_fehlt', 'Laden mit 0 W', _lf(zeile={'zusatz': {'ladeleistung_w': 0}}), []),
    ('laden_fehlt', 'die Zeile beginnt genau jetzt', _lf(zeile={'ab': '{T+0}'}), _LF('folgt')),
    ('laden_fehlt', 'die Zeile endet genau jetzt', _lf(zeile={'bis': '{T+0}'}), []),
    ('laden_fehlt', 'die Zeile beginnt gleich', _lf(zeile={'ab': '{T+1}'}), []),
    ('laden_fehlt', 'Absicht gilt nicht', _lf(haus={'absicht': None}), []),
    ('laden_fehlt', 'der Stellweg meldet einen Ausfall', _lf(sw={'status': 'AUSFALL: x'}), []),
    ('laden_fehlt', 'Not-Aus', _lf(haus={'not_aus': True}), []),
    ('laden_fehlt', 'Home Assistant laeuft genau so lange, wie der Anlauf dauert', _lf(anlauf={'lc': S['anlauf_min'] * 60}), []),
    ('laden_fehlt', 'die Waermepumpe ist freigegeben', _lf(**{'wp.sg4': {'s': 'on'}}), []),
    ('laden_fehlt', 'das Auto laedt', _lf(**{'auto.laedt': {'s': 'on'}}), []),
    ('laden_fehlt', 'die App stellt ihn nur zum Schein', _lf(kanal={'betrieb': 'schatten'}, vor=_LF_AN), []),
    ('laden_fehlt', 'niemand stellt ihn', _lf(haus={'kanal': None, 'scharf': False}, vor=_LF_AN), []),
    ('laden_fehlt', 'evcc: der Treiber lief noch nie, die App soll ihn aber stellen', _lf(haus={'kanal': None}), _LF('steht')),
    ('laden_fehlt', 'evcc: der Treiber schweigt seit gut 10 min', _lf(kanal={'stand': '{T-601}'}, haus={'scharf': False}), _LF('steht')),
    ('laden_fehlt', 'evcc: der Treiber meldete sich vor 10 min', _lf(kanal={'stand': '{T-600}'}), _LF('folgt')),
    ('laden_fehlt', 'der Treiber meldet aus der Zukunft', _lf(kanal={'stand': '{T+61}'}), _LF('steht')),
    ('laden_fehlt', 'der Treiber meldet eine Minute voraus', _lf(kanal={'stand': '{T+60}'}), _LF('folgt')),
    ('laden_fehlt', 'Home Assistant: der Treiber schweigt (das meldet geraet_zeuge)', _lf(kanal={'stand': '{T-601}'}, haus={'weg': 'ha_profil'}), []),
    ('laden_fehlt', 'eigener Rechner: er schweigt (das meldet die LXC-Schleife)', _lf(kanal={'stand': '{T-601}'}, haus={'weg': 'eigen'}), []),
    ('laden_fehlt', 'eigener Rechner: der Akku folgt nicht', _lf(eigen='scharf'), _LF('folgt')),
    ('laden_fehlt', 'evcc antwortet nicht', _lf(kanal=_LF_NEIN), _LF('nein')),
    ('laden_fehlt', 'Home Assistant: FEHLER im Kanal (das meldet geraet_zeuge)', _lf(kanal=_LF_NEIN, haus={'weg': 'ha_profil'}), []),
    ('laden_fehlt', 'Home Assistant: abgelehnt ohne den Waechter', _lf(kanal={'status': 'ABGELEHNT: Netzladen nur mit dem Waechter in Home Assistant: x'}, haus={'weg': 'ha_profil'}), _LF('waechter')),
    ('laden_fehlt', 'Home Assistant: anders abgelehnt', _lf(kanal={'status': 'ABGELEHNT: x: 3000.0 W ueber dem Maximum 2000.0'}, haus={'weg': 'ha_profil'}), _LF('abgelehnt')),
    ('laden_fehlt', 'die Integration ist zu alt fuer den Schutz', _lf(kanal={'status': 'ABGELEHNT: x: die Integration schuetzt den Akku nicht (ohne y)'}), _LF('waechter')),
    ('laden_fehlt', 'der Mensch hat ihn von Hand gestellt', _lf(kanal={'status': 'PAUSE: Handvorrang -- x'}), []),
    ('laden_fehlt', 'eigener Rechner: das Netzladen ist nicht freigegeben', _lf(eigen='schatten'), _LF('frei')),
    ('laden_fehlt', 'eigener Rechner: gesperrt (Deckel, Auto, Waermepumpe)', _lf(eigen='gesperrt'), []),
    ('laden_fehlt', 'eigener Rechner: er arbeitet ohne den Plan', _lf(eigen='gesperrt: fail-safe'), _LF('sicher')),
    ('laden_fehlt', 'eigener Rechner: er wartet auf die Freigabe', _lf(eigen='scharf', byd='scharf-wartet-freigabe'), []),
    ('laden_fehlt', 'eigener Rechner: der erste Schreibfehler', _lf(eigen='scharf', folge=1), []),
    ('laden_fehlt', 'eigener Rechner: Fehler beim Entscheiden', _lf(eigen='fehler'), _LF('nein')),
    ('laden_fehlt', 'eigener Rechner: er sagt nichts zum Netzladen', _lf(haus={'weg': 'eigen'}), []),
    ('laden_fehlt', 'eigener Rechner: der wirksame Deckel liegt unter dem Wunsch', _lf(soc='69', ziel=80, eigen='scharf', **{'akku.deckel_effektiv': {'s': '70'}}), []),
    ('laden_fehlt', 'eigener Rechner: der Wechselrichter nimmt nichts an (das meldet byd_schreibt)', _lf(eigen='scharf', folge=4, vor=_LF_AN), []),
    ('laden_fehlt', 'Home Assistant: ein Ladeziel im Plan gilt dort nicht am Geraet', _lf(soc='74', ziel=70, haus={'weg': 'ha_profil'}), _LF('folgt')),
    ('laden_fehlt', 'Auto nicht lesbar: der Schutz haelt ihn dauernd an', _lf(kanal={'meldungen': ['Schutz netzladen_gesperrt_bei_auto greift: x unlesbar (unavailable)']}), _LF('schutz')),
    ('laden_fehlt', 'eine Schutzregel ist kaputt', _lf(kanal={'meldungen': ['Schutz netzladen_gesperrt_bei_netzgrenze greift: Schutzregel netzladen_gesperrt_bei_netzgrenze gescheitert (KeyError) -- Normalzustand']}), _LF('schutz')),
    ('laden_fehlt', 'der Treiber kann Laden gar nicht', _lf(kanal={'meldungen': ['Schutz netzladen_gesperrt_bei_wp greift: Laden aus dem Netz stellt der evcc-Treiber nie']}), _LF('nein')),
    ('laden_fehlt', 'eine Regel des Nutzers stellt ihn', _lf(kanal={'status': 'STOPP: FREMD: HA-Regel x steht auf on -- die App schreibt nicht -- stellt nicht'}, haus={'weg': 'ha_profil'}), _LF('fremd')),
    ('laden_fehlt', 'Home Assistant: nach dem Umschalten nicht bedienbar', _lf(kanal={'status': 'OK: Normalzustand -- x wird nach dem Umschalten nicht bedienbar'}, haus={'weg': 'ha_profil'}), _LF('nein')),
    ('laden_fehlt', 'der Treiber stellt den Normalzustand', _lf(kanal={'status': 'OK: Normalzustand -- x'}), _LF('nein')),
    ('laden_fehlt', 'der Treiber steht noch auf dem Wort von eben', _lf(kanal={'status': 'OK: steht auf frei (Absicht)'}), []),
    ('laden_fehlt', 'gerade geschrieben', _lf(kanal={'status': 'OK: laden geschrieben (Absicht)'}), _LF('folgt')),
    ('laden_fehlt', 'der Kanal hat nur seine Kurzform', _lf(kanal={'betrieb': None, 'status': 'FEHLER: Kanal nur Minimalform'}), _LF('nein')),
    ('laden_fehlt', 'Kurzform, und die App soll ihn gar nicht stellen', _lf(kanal={'betrieb': None}, haus={'scharf': False}), []),
    ('laden_fehlt', 'ein zweiter Schreiber', _lf(kanal={'status': 'STOPP: zweiter Schreiber: evcc-Optimierer -- stellt nicht mehr'}), _LF('springt')),
    ('laden_fehlt', 'die dritte Handpause in Folge', _lf(kanal={'status': _LF_HAND}, vor={'pausen': ['{E-4000}', '{E-2000}']}), _LF('springt')),
    ('laden_fehlt', 'gerade neu geschrieben, nach drei Handpausen', _lf(vor={'pausen': ['{E-6000}', '{E-4000}', '{E-2000}']}), _LF('springt')),
    ('laden_fehlt', 'drei Handpausen von vorgestern, er folgt heute nicht', _lf(vor={'pausen': ['{E-170000}', '{E-168000}', '{E-166000}']}), _LF('folgt')),
    ('laden_fehlt', 'evcc antwortet erst seit einer Stunde nicht, das meldet noch niemand', _lf_evcc('nein', stunden=1), _LF('nein')),
    ('laden_fehlt', 'die zweite Handpause', _lf(kanal={'status': _LF_HAND}, vor={'pausen': ['{E-2000}']}), []),
    ('laden_fehlt', 'dieselbe Handpause wie im Takt davor', _lf(kanal={'status': _LF_HAND}, vor={'pausen': ['{E-4000}', '{E-130}']}), []),
    ('laden_fehlt', 'zwei Handpausen von vorgestern', _lf(kanal={'status': _LF_HAND}, vor={'pausen': ['{E-170000}', '{E-168000}']}), []),
    ('laden_fehlt', 'evcc antwortet nicht, das meldet schon eingang_tot', _lf_evcc('nein'), []),
    ('laden_fehlt', 'evcc antwortet nicht, der Akku folgte aber schon vorher nicht, und das ist gemeldet', _lf_evcc('folgt', [LADEN_FEHLT_KEY]), _LF('folgt')),
    ('laden_fehlt', 'die Waermepumpe ist nicht lesbar, das meldet schon sg4_schalter', _lf(vor=_LF_AN, kanal=_LF_WP, **{'wp.sg4': {'s': 'unavailable', 'lc': 7260}}), []),
    ('laden_fehlt', 'die Waermepumpe ist fuer den Treiber nicht lesbar, sonst schon', _lf(vor=dict(_LF_AN, grund='schutz'), kanal=_LF_WP), _LF('schutz')),
    ('laden_fehlt', 'eine Schutzregel haelt ihn an', _lf(kanal={'meldungen': ['x', 'Schutz netzladen_gesperrt_bei_netzgrenze greift: 8.0 kW im Haus']}), []),
    ('laden_fehlt', 'ein Schalt-Test laeuft', _lf(kanal={'status': 'STOPP: TEST: Stellweg-Test laeuft bis 12:00 -- nichts gestellt -- stellt nicht'}), []),
    ('laden_fehlt', 'das Ladeziel ist erreicht', _lf(kanal={'meldungen': ['Ladeziel erreicht']}), []),
    ('laden_fehlt', 'Kanal ohne Meldungen', _lf(kanal={'meldungen': None}), _LF('folgt')),
    ('laden_fehlt', 'gemeldet, der Plan will jetzt nichts', _lf(vor=_LF_AN, sw={'zeilen': []}), _LF('folgt')),
    ('laden_fehlt', 'gemeldet, seit 96 h nichts mehr geplant', _lf(vor=dict(_LF_AN, zuletzt='{E-345600}'), sw={'zeilen': []}), _LF('folgt')),
    ('laden_fehlt', 'gemeldet, seit gut 96 h nichts mehr geplant', _lf(vor=dict(_LF_AN, zuletzt='{E-345601}'), sw={'zeilen': []}), []),
    ('laden_fehlt', 'ein Viertel vor 36 h', _lf(vor={'zuletzt': '{E-129600}'}), _LF('folgt')),
    ('laden_fehlt', 'ein Viertel vor gut 36 h', _lf(vor={'zuletzt': '{E-129601}'}), []),
    ('laden_fehlt', 'gemeldet, die Uhr sprang zurueck', _lf(vor=dict(_LF_AN, zuletzt='{E+1}'), sw={'zeilen': []}), []),
    ('laden_fehlt', 'gemeldet, der Grund bleibt der erste', _lf(vor=_LF_AN, kanal=_LF_NEIN), _LF('folgt')),
    ('laden_fehlt', 'gemeldet, er laedt seit 7 min', _lf(vor=dict(_LF_AN, ok=2.0), lade='2900'), _LF('folgt')),
    ('laden_fehlt', 'gemeldet, er laedt seit 8 min', _lf(vor=dict(_LF_AN, ok=3.0), lade='2900'), []),
    ('laden_fehlt', 'Merker kaputt', _lf(_vorher={'laden_fehlt': 'x'}), []),
    ('laden_fehlt', 'dieselbe Ursache meldet schon der Zeuge des Rechners', _lf(vor=_LF_AN, **{'aus.platte_frei': {'a': {'treiber_status': 'BEFUND: 1', 'treiber_befunde': [{'text': 'Hausakku folgt der Vorgabe aus dem Plan nicht, obwohl freigegeben: x', 'art': 'x', 'stellweg': 'hausakku'}],
                                                                                                                   'publiziert_um': '{T-60}'}}}), []),
]


def fall_spec(mods, tab):
    """BASIS + Aenderungen -> {verweis: spec}"""
    m = mods(tab) if callable(mods) else mods
    spec = {k: dict(v, a=dict(v.get('a') or {})) for k, v in BASIS.items()}
    for ref, x in m.items():
        if ref.startswith('_'):
            spec[ref] = x
            continue
        if x is None:
            spec.pop(ref, None)
            continue
        b = spec.get(ref, {'s': 'ok', 'a': {}})
        for k in ('s', 'lc', 'lu'):
            if k in x:
                b[k] = x[k]
        if 'A' in x:
            b['a'] = dict(x['A'])
        for k, v in (x.get('a') or {}).items():
            if v == DEL:
                b['a'].pop(k, None)
            else:
                b['a'][k] = v
        spec[ref] = b
    return spec


def baue_zustaende(spec, j, tab, kat):
    """{verweis: spec} -> {entity_id: zustand wie /api/states}; ein Verweis, der hier nicht da ist, fehlt einfach"""
    L0 = Lage({}, j, tab, kat)
    Z = {}
    for ref, sp in spec.items():
        if ref.startswith('_'):
            continue
        try:
            if '+' in ref:
                p, x = ref.split('+', 1)
                eid = L0.n(p) + x
            else:
                eid = L0.n(ref)
        except NichtDa:
            continue
        lu = sp.get('lu', 60)
        lc = sp.get('lc', lu)
        Z[eid] = {'entity_id': eid, 'state': _wert(str(sp.get('s', 'ok')), j), 'attributes': _wert(sp.get('a') or {}, j),
                  'last_changed': dt.datetime.fromtimestamp(j - lc, dt.timezone.utc).isoformat(),
                  'last_updated': dt.datetime.fromtimestamp(j - lu, dt.timezone.utc).isoformat()}
    return Z


def fall_lage(mods, tab, kat, j):
    """WAECHTER_V3: Lage eines Falls mit Vortakt (_vorher) und Config-Entry (_ce, Vorgabe 'loaded')"""
    sp = fall_spec(mods, tab)
    ce = sp.get('_ce', 'loaded')
    ex = {'isg_entry': None if ce == '?' else ce_lage(None if ce == '-' else ce)}
    ex.update(_wert(sp.get('_extra') or {}, j))   # WAECHTER_V10: was ein Fall ausserhalb von /api/states braucht (Geraete, Absicht, Not-Aus)
    Z = baue_zustaende(sp, j, tab, kat)
    for eid, x in (sp.get('_roh') or {}).items():   # WAECHTER_V10: Zustaende ohne Verweis (der Kontakt eines Geraets)
        Z[eid] = {'entity_id': eid, 'state': str(x.get('s')), 'attributes': _wert(x.get('a') or {}, j), 'last_changed': dt.datetime.fromtimestamp(j - x.get('lc', 60), dt.timezone.utc).isoformat(),
                  'last_updated': dt.datetime.fromtimestamp(j - x.get('lc', 60), dt.timezone.utc).isoformat()}
    L = Lage(Z, j, tab, kat, vorher=_wert(sp.get('_vorher') or {}, j), extra=ex)
    if '_melder' in sp:   # EINGANG_TOT_V1: Regeln, die nur an einem Haus ohne Rechner gelten
        L.melder = sp['_melder']
    return L


def erwartung_text(e, L, tab):
    """Platzhalter in Erwartungen: {o:REF} {e:REF} {l:LISTE:i} {t:TEXT} {j:KLASSE} {n:LISTE}"""
    def ers(x):
        art, a = x.group(1), x.group(2)
        if art == 'o':
            return obj(L.n(a))
        if art == 'e':
            return L.n(a)
        if art == 'l':
            n, i = a.split(':')
            return str(L.liste(n)[int(i)][0])
        if art == 't':
            return L.text(a)
        if art == 'j':
            return _job(tab, a)
        if art == 'n':
            return str(len(L.liste(a)))
        return x.group(0)
    return re.sub(r'\{([oeltjn]):([a-z0-9_.:\[\]]+)\}', ers, e)


def faelle_pruefen(nur=None, tab=None, kat=None, laut=False):
    """-> Liste der Fehlschlaege [(regel, fall, grund)]. nur: Menge von Regeln (fuer die Mutanten des Gates); immer dabei: die gesunde BASIS"""
    tab = tab or TAB_TEST
    kat = kat or Katalog(KatAttrappe())
    j = ts(SELBST_UHR)
    fehl = []
    L = fall_lage({}, tab, kat, j)
    erg = rechne(L)
    laut_ = [k for k, r in erg.items() if r['texte'] or r['np']]
    if laut_:
        fehl.append(('*', 'BASIS gesund', 'schlagen an: %s' % ', '.join('%s %s' % (k, (erg[k]['np'] or erg[k]['texte'][0])[:60]) for k in laut_)))
    for regel_, name, mods, erw in FAELLE:
        if nur is not None and regel_ not in nur:
            continue
        L = fall_lage(mods, tab, kat, j)
        r = rechne(L)[regel_]
        if YAML_ABBAU and (regel_ in ABGEBAUT or (regel_ == 'luefter_aktor' and isinstance(mods, dict) and 'luefter_automat' in mods)):
            erw = []   # YAML_ABBAU_V1: die Lage der alten HA-Logik loest nichts mehr aus
        if erw == 'np':
            ok = r['np'] is not None
            grund = 'erwartet nicht pruefbar, war %r' % (r['texte'],)
        elif r['np']:
            ok, grund = False, 'nicht pruefbar: %s' % r['np']
        else:
            ew = [erwartung_text(e, L, tab) for e in erw]
            ok = len(ew) == len(r['texte']) and all(t.startswith(e) for t, e in zip(r['texte'], ew))
            grund = 'erwartet %r, war %r' % (ew, r['texte'])
        if not ok:
            fehl.append((regel_, name, grund[:400]))
        if laut:
            print('  %s %s: %s' % ('ok  ' if ok else 'FEHL', regel_, name))
    if nur is None or any(k.startswith('h_') for k in nur):   # WAECHTER_V3: die Hinweis-Lagen (fuer die Mutanten des Gates)
        fehl += faelle_h_pruefen(nur=None if nur is None else {k for k in nur if k.startswith('h_')}, tab=tab, kat=kat)
    if nur is None or 'reife' in nur:   # WAECHTER_V3: die Reife-Lagen (Merker, reif, neu)
        for name, mods, erw in FAELLE_R:
            L = fall_lage(mods, tab, kat, j)
            m_, r_, n_ = reife(L, liste_befunde(rechne(L)))
            if (len(m_), len(r_), len(n_)) != erw:
                fehl.append(('reife', name, 'erwartet %s, war %s' % (erw, (len(m_), len(r_), len(n_)))))
    return fehl


def selbsttest():
    alt_tz = os.environ.get('TZ')
    os.environ['TZ'] = 'Europe/Berlin'
    time.tzset()
    ok = []

    def ck(b, t):
        ok.append(bool(b))
        print('  %s %s' % ('ok  ' if b else 'FEHL', t))

    tmp = tempfile.mkdtemp(prefix='waechter_selbsttest_')
    try:
        # 1 Filter wie HA
        ck(fl('2.5') == 2.5 and fl('x', -1) == -1 and fl(None, 7) == 7, 'float-Filter mit Vorgabe')
        try:
            fl('x')
            ck(False, 'float ohne Vorgabe wirft')
        except ValueError:
            ck(True, 'float ohne Vorgabe wirft')
        ck(ii('5') == 5 and ii('5.7') == 5 and ii(-0.5) == 0 and ii(5.9) == 5 and ii('x', -1) == -1 and ii(float('inf'), 3) == 3, 'int-Filter wie jinja2 do_int')
        ck(rnd(2.5) == 2 and isinstance(rnd(2.6), int) and rnd(0.125, 2) == 0.12 and rnd(6.06, 1) == 6.1, 'round: 0 Stellen int, sonst float')
        ck(isnum('1') and not isnum('nan') and not isnum('inf') and not isnum(None) and not isnum('x'), 'is_number')
        ck(ts('2026-11-10T10:35:00+00:00') == 1794306900.0 and ts(None, 0) == 0 and ts(12345, 0) == 0 and ts('19.09. 14:40:00', 0) == 0, 'as_timestamp: ISO, sonst Vorgabe')
        ck(ts('2026-11-10 11:35:00') == ts(SELBST_UHR), 'as_timestamp: naive Zeit ist Ortszeit')
        ck(tsc(ts(SELBST_UHR), '%H:%M %d.%m.') == '11:35 10.11.', 'timestamp_custom in Ortszeit')
        w = worte('Waechter Luefter Aussenfuehler Fuehler ueber Rueckfall ausserhalb')
        ck(w == 'W' + _AE + 'chter L' + _UE + 'fter Au' + _SZ + 'enf' + _UE + 'hler F' + _UE + 'hler ' + _UE + 'ber R' + _UE + 'ckfall au' + _SZ + 'erhalb'
           and worte('ueber_x') == 'ueber_x'
           and [worte(x) for x in ('(zaehlt', 'geschaetzten.', 'Ueber', 'x.ueber y', 'ueber.x', 'ha --ausfuehren', 'geraet_laeuft', 'Michael', 'gross', 'Prozess')]
           == ['(z' + _AE + 'hlt', 'gesch' + _AE + 'tzten.', _UUE + 'ber', 'x.ueber y', 'ueber.x', 'ha --ausfuehren', 'geraet_laeuft', 'Michael', 'gro' + _SZ, 'Prozess'] and all(rueck(worte(x)) == x for x in WORTE_VOR)
           and worte('a ueber b ausserhalb c').count(_UE) == 1 and rueck(worte('der Luefter faellt')) == 'der Luefter faellt', 'Wortliste vor- und rueckwaerts')
        fehlt = worte_fehlen()
        ck(worte_fehlen(['def f():\n    \"laeuftx in der Doku\"\n    return "Abc verstaerkt den x.laeuftx, die neue Steuerung"\n']) == ['verstaerkt'], 'WORTE_GANZ_V1: die Suche findet ein neues Wort')
        ck(fehlt == [], 'WORTE_GANZ_V1: Woerter ohne Umlaut in Texten, die ein Mensch sieht -- in WORTE_UM eintragen: %s' % fehlt[:9])
        ck(norm('seit 47 min, 6.5 kW') == 'seit # min, #.# kW', 'Ziffern als #')
        # 2 Namen
        L = Lage({}, 0, TAB_TEST, Katalog(KatAttrappe(fehlt=('heizstab.w',))))
        ck(L.n('wp.sg4').startswith('sensor' + '.k_') and L.n('pv.zaehler_tag[2]').endswith('_2') and L.n('isg_sole') == TAB_TEST['namen']['isg_sole'], 'Verweise: Rolle, Listen-Rolle, Tabelle')
        for ref in ('heizstab.w', 'pv.zaehler_tag[3]', 'gibt_es_nicht', 'A B'):
            try:
                L.n(ref)
                ck(False, 'Verweis %s -> nicht da' % ref)
            except NichtDa:
                ck(True, 'Verweis %s -> nicht da' % ref)
        ck(Lage({}, 0, TAB_TEST, None).n_opt('wp.sg4') is None and Lage({}, 0, {}, None).n_opt('isg_sole') is None, 'ohne Katalog bzw. ohne Tabelle: nicht da')
        # 3 die Faelle je Regel (feste Uhr)
        fehl = faelle_pruefen()
        abgedeckt = set(f[0] for f in FAELLE)
        ck(not fehl, 'Faelle: %d Lagen, %d Fehlschlaege%s' % (len(FAELLE) + 1, len(fehl), ''.join('\n      %s / %s: %s' % x for x in fehl[:12])))
        ck(abgedeckt == set(k for k, _, _ in REGELN), 'jede Regel hat Faelle (ohne: %s)' % sorted(set(k for k, _, _ in REGELN) - abgedeckt))
        an = collections.Counter(f[0] for f in FAELLE if f[3] and f[3] != 'np')
        aus = collections.Counter(f[0] for f in FAELLE if not f[3])
        ck(all(an[k] > 0 for k, _, _ in REGELN), 'jede Regel hat eine Lage mit Befund (ohne: %s)' % sorted(k for k, _, _ in REGELN if not an[k]))
        # SYSCHECK_V72: der Schalter wp_sperre_v1 aus -> die Regel schweigt auch bei kaputt und frischem Zeugen (wie das YAML)
        S['wp_sperre_v1'] = False
        try:
            fw = faelle_pruefen(nur={'wp_sperre'})
        finally:
            S['wp_sperre_v1'] = True
        ck(len(fw) == sum(1 for f in FAELLE if f[0] == 'wp_sperre' and f[3]) > 0 and all(x[2].endswith(', war []') for x in fw),
           'Schalter wp_sperre_v1 aus: jede Befund-Lage der Regel wp_sperre schweigt (%d)' % len(fw))
        ck(sum(1 for k, _, _ in REGELN if aus[k] > 0) >= len(REGELN) - 12, 'fast jede Regel hat eine Lage ohne Befund neben der BASIS (%d von %d)' % (sum(1 for k, _, _ in REGELN if aus[k] > 0), len(REGELN)))
        fh = faelle_h_pruefen()
        ck(not fh, 'Hinweise: %d Lagen, %d Fehlschlaege%s' % (len(FAELLE_H) + 1, len(fh), ''.join('\n      %s / %s: %s' % x for x in fh[:12])))
        hk = set(k for k, _, _ in HINWEISE)
        ck(set(f[0] for f in FAELLE_H) == hk, 'jeder Hinweis hat Faelle (ohne: %s)' % sorted(hk - set(f[0] for f in FAELLE_H)))
        ck(all(any(f[0] == k and f[3] for f in FAELLE_H) and any(f[0] == k and not f[3] for f in FAELLE_H) for k in hk if k not in ('h_luefter_kreisfolge', 'h_luefter_ueberschuss', 'h_anlauf_fehlt', 'h_tagesbedarf')),
           'jeder Hinweis hat eine Lage an und eine still (ausser den vier Fehlt-Hinweisen: still ist die BASIS)')
        L0 = Lage(baue_zustaende(fall_spec({'wp_manager_aktiv': {'s': 'off'}, 'anlauf': {'lc': 900}}, TAB_TEST), ts(SELBST_UHR), TAB_TEST, Katalog(KatAttrappe())),
                  ts(SELBST_UHR), TAB_TEST, Katalog(KatAttrappe()))
        ck(not any(r['texte'] for r in rechne_hinweise(L0).values()), 'Anlauf 15 min: keine Hinweise (SYSCHECK_V39)')
        # 4 nicht pruefbar = nicht da (nie tot)
        j = ts(SELBST_UHR)
        tab2 = json.loads(json.dumps(TAB_TEST))
        del tab2['namen']['isg_soll_abweichung']
        del tab2['texte']['luefter_schalter']
        kat2 = Katalog(KatAttrappe(fehlt=('heizstab.w', 'd2.ladegrenze')))
        L = Lage(baue_zustaende(fall_spec({'luefter_automat': {'s': 'off'}}, tab2), j, tab2, kat2), j, tab2, kat2)
        e2 = rechne(L)
        ck(e2['isg_soll']['np'] and 'Standort-Tabelle' in e2['isg_soll']['np'] and e2['ohmpilot']['np'] and 'nicht zugeordnet' in e2['ohmpilot']['np'],
           'Name fehlt in der Tabelle bzw. Rolle nicht zugeordnet -> nicht pruefbar mit Grund')
        ck((e2['luefter_aktor']['np'] if not YAML_ABBAU else e2['luefter_aktor']['np'] is None) and e2['ausfall']['np'] is None and e2['ausfall']['texte'] == [], 'fehlender Text -> nicht pruefbar (YAML_ABBAU: der Text gehoerte zum Automaten -> pruefbar); fehlende Zusatz-Rolle beim Ausfall -> nicht da, kein Befund')
        L = Lage(baue_zustaende(fall_spec({}, TAB_TEST), j, TAB_TEST, Katalog(KatAttrappe())), j, TAB_TEST, None)
        e3 = rechne(L)
        ck(e3['sg_ready']['np'] and e3['luefter_tor']['np'] is None and e3['luefter_tor']['texte'] == [], 'ohne Katalog: Rollen-Regeln nicht pruefbar, reine Tabellen-Regeln rechnen')
        L = Lage(baue_zustaende(fall_spec({}, TAB_TEST), j, TAB_TEST, Katalog(KatAttrappe())), j, {}, Katalog(KatAttrappe()))
        e4 = rechne(L)
        ck(sum(1 for r in e4.values() if r['np']) >= 25 and e4['sg_ready']['np'] is None, 'ohne Standort-Tabelle: ihre Regeln nicht pruefbar, Katalog-Regeln rechnen (%d np)' % sum(1 for r in e4.values() if r['np']))

        def boom(L_):
            raise ZeroDivisionError('x')
        REGELN.append(('boom', boom, ()))
        try:
            e5 = rechne(Lage({}, j, TAB_TEST, Katalog(KatAttrappe())))
            ck(e5['boom']['np'].startswith('Fehler: ZeroDivisionError') and 'sg_ready' in e5, 'ein Fehler in einer Regel kostet nur diese Regel')
        finally:
            REGELN.pop()
        # 4b Reife (WAECHTER_V3)
        rf = []
        for name, mods, (nm, nr, nn) in FAELLE_R:
            Lr = fall_lage(mods, TAB_TEST, Katalog(KatAttrappe()), j)
            er = rechne(Lr)
            m_, r_, n_ = reife(Lr, liste_befunde(er))
            if (len(m_), len(r_), len(n_)) != (nm, nr, nn):
                rf.append('%s: %s statt %s' % (name, (len(m_), len(r_), len(n_)), (nm, nr, nn)))
        ck(not rf, 'Reife: %d Lagen (Merker, reif, neu) wie erwartet%s' % (len(FAELLE_R), ''.join('\n      ' + x for x in rf)))
        Lr = fall_lage(_mit(BYR, {'_vorher': {'befund_merk': [[K_BYR, '{T-900}', '{T-300}', 'alter Text']]}}), TAB_TEST, Katalog(KatAttrappe()), j)
        m_, r_, n_ = reife(Lr, liste_befunde(rechne(Lr)))
        ck(m_[0][1] == _wert('{T-900}', j) and ts(m_[0][2]) == j and n_ == [BYR_T], 'Reife: seit bleibt, zuletzt jetzt, gemeldet wird der Text wie gerade gesehen')
        ck(liste_befunde({'motor_schweigt': {'texte': ['M']}, **{k: {'texte': ['x'] if k == 'platte' else []} for k, _, _ in REGELN if k != 'motor_schweigt'}}) == ['M', 'x'],
           'Liste der Befunde: der Text des stummen Motors vorn')
        Lr2 = fall_lage(_mit(BYR, {'_vorher': {'befunde': []}}), TAB_TEST, Katalog(KatAttrappe()), j)
        Lr2.riegel = {'befunde': ['BYD-Manager im R' + _UE + 'ckfall: q'], 'befund_reif': []}
        Lr2.Z = baue_zustaende(fall_spec(_mit(BYR, {'aus.verteiler': {'lu': 1260}}), TAB_TEST), j, TAB_TEST, Katalog(KatAttrappe()))
        Lr2._zc = {}
        ck(rechne(Lr2)['byd_rueckfall']['texte'] and code_nr('WAECHTER_V10') == 10 and code_nr('x') == 0 and vortakt({}, {'befunde': ['a']}, False) == {'saat': 'leer'}
           and vortakt({'code': 'WAECHTER_V3', 'saat': 'leer', 'stand': {'befunde': []}}, {'befunde': ['a']}, True)['saat'] is True,
           'Riegel aus dem YAML-Vortakt (Parallelphase); Fassung als Zahl; keine Saat aus einem alten YAML-Sensor')
        # 4d Vortakt: eigener Stand ab V3, sonst Saat aus dem YAML; letzter_start aus dem YAML
        ya = {'befunde': ['BYD-Manager im R' + _UE + 'ckfall: x'], 'befund_merk': [['k', 'a', 'b', 'c']], 'befund_reif': ['k'], 'luefter_soll_seit': '-',
              'netz_ok_zuletzt': '', 'letzter_start': '2026-11-10T08:00:00+01:00'}
        v1 = vortakt({'code': 'WAECHTER_V2', 'stand': {'befunde': ['eigen']}}, ya)
        v2 = vortakt({'code': 'WAECHTER_V3', 'stand': {'befunde': ['eigen'], 'letzter_start': 'alt'}}, ya)
        v3 = vortakt({'code': 'WAECHTER_V3', 'stand': {'befunde': ['eigen'], 'letzter_start': 'alt'}}, {})
        ck(v1['saat'] and v1['befunde'] == ['BYD-Manager im Rueckfall: x'] and v1['befund_reif'] == ['k'] and v1['letzter_start'] == ya['letzter_start']
           and not v2['saat'] and v2['befunde'] == ['eigen'] and v2['letzter_start'] == ya['letzter_start'] and v3['letzter_start'] == 'alt',
           'Vortakt: Saat aus dem YAML vor V3, danach der eigene Stand; letzter_start aus dem YAML, solange es ihn gibt')
        # 4e Config-Entry: Vorlage und Antwort
        ck('KENNUNG' in ce_vorlage('KENNUNG') and 'config_entry_attr' in ce_vorlage('K') and ce_aus_text('{"ne": true, "txt": "WP-Anbindung: ISG-Entry not_loaded"}') == {'ne': True, 'txt': 'Waermepumpe: Ihre Verbindung zu Home Assistant ist ausgeschaltet oder nicht geladen'}
           and ce_aus_text('{"ne": true, "txt": "WP-Anbindung: ISG-Entry FEHLT"}')['txt'] == ce_satz(None) and ce_satz('ganz_neu').endswith('steht nicht (ganz_neu)')
           and ce_aus_text('kaputt') is None and ce_aus_text('{"ne": 1, "txt": "x"}') is None and ce_lage('loaded') == {'ne': False, 'txt': 'Waermepumpe: Ihre Verbindung zu Home Assistant steht'},
           'Config-Entry: Vorlage mit Kennung, Antwort streng gelesen')
        # 5 Zuordnung und Vergleich
        L = fall_lage({'kreis_haus': None, 'kreis_ng': {'s': 'unavailable'}, 'luefter_tor': {'lu': 960}}, TAB_TEST, Katalog(KatAttrappe()), j)   # V12: Tor statt Politik (YAML_ABBAU_V1)
        e6 = rechne(L)
        alle_py = [worte(t) for r in e6.values() for t in r['texte']]
        ck(len(alle_py) == 3, 'Vergleichslage: drei Befunde (%d)' % len(alle_py))
        ya = [re.sub('16 min', '17 min', t) for t in alle_py] + ['etwas ganz anderes']
        v = vergleich(e6, ya, L)
        z = v['zahlen']
        ck(z['gleich'] == len(REGELN) and z['anders'] == 0 and z['yaml_ohne_regel'] == 1 and z['yaml_mehrdeutig'] == 0 and not v['nicht_portiert'],
           'Vergleich: Ziffern egal, Wortliste, fremder Text ohne Regel (%s)' % z)
        vb = vergleich(e6, ya[:-1] + ['BYD-Manager im R' + _UE + 'ckfall: x'], L)
        ck(vb['regeln']['byd_rueckfall']['vergleich'] == 'anders' and vb['regeln']['byd_rueckfall']['gruppe'] == 'B' and vb['regeln']['isg_entry']['gruppe'] == 'C',
           'Vergleich V3: ein Befund der Gruppe B nur im YAML -> anders an seiner Regel, Gruppen B/C benannt')
        v2 = vergleich(e6, ya[1:], L, vorher={'regeln': {k: {'anders_folge': 1} for k, _, _ in REGELN}})
        ka = [k for k, r in v2['regeln'].items() if r['vergleich'] == 'anders']
        ck(len(ka) == 1 and v2['regeln'][ka[0]]['anders_folge'] == 2 and v2['zahlen']['anders_stehend'] == 1 and v2['regeln']['sg_ready']['anders_folge'] == 0,
           'Vergleich: fehlt dem YAML ein Text -> anders, Folge aus der Vordatei (%s)' % ka)
        v3 = vergleich(e6, ya + [alle_py[0]], L)
        ck(v3['zahlen']['anders'] == 1, 'Vergleich: doppelter YAML-Text -> anders (Multimenge)')
        v4 = vergleich(e6, None, L)
        ck(v4['zahlen']['offen'] == len(REGELN) and v4['zahlen']['gleich'] == 0, 'YAML nicht lesbar -> alles offen')
        # Muster: jede Erwartung jedes Falls trifft genau ihre Regel (keine Mehrdeutigkeit)
        mehr, falsch = [], []
        for regel_, name, mods, erw in FAELLE:
            if not erw or erw == 'np':
                continue
            L = fall_lage(mods, TAB_TEST, Katalog(KatAttrappe()), j)
            zu, ohne, me = zuordnen([worte(t) for t in rechne(L)[regel_]['texte']], L)
            if me:
                mehr.append((regel_, name))
            if ohne or any(zu[k] for k in zu if k != regel_):
                falsch.append((regel_, name))
        ck(not mehr and not falsch, 'Muster: jeder Befund-Text aller Faelle trifft genau seine Regel (mehrdeutig %s, falsch %s)' % (mehr[:5], falsch[:5]))
        # 6 der eigene Sensor
        sy = TAB_TEST['namen']['systemcheck']
        # 7 (WAECHTER_V4) ein Lauf mit HA-Attrappe: der Motor schreibt den Sensor; nie neben einem lebenden YAML-Sensor; HA-Start; Meldung einmal
        home = os.path.join(tmp, 'home')
        Zh = baue_zustaende(fall_spec(BYR, TAB_TEST), j, TAB_TEST, Katalog(KatAttrappe()))
        Zh[sy] = {'state': '0', 'last_changed': '2026-11-10T10:34:00+00:00', 'last_updated': '2026-11-10T10:34:00+00:00',
                  'attributes': {'befunde': [], 'stand': dt.datetime.fromtimestamp(j - 60).astimezone().isoformat(), 'version': 'SYSTEMCHECK_V72'}}
        gesetzt = []

        def setze_(eid, zst, at):
            gesetzt.append((eid, zst, json.loads(json.dumps(at))))
        ce_ok = lambda t: '{"ne": false, "txt": "WP-Anbindung: ISG-Entry loaded"}'
        d, p = lauf(home, j, lies=lambda: Zh, namen=TAB_TEST, katalog=Katalog(KatAttrappe()), ce=ce_ok, setze=setze_, frei=True)
        ck(d['ok'] and not gesetzt and d['meldet'] is False and 'lebt noch' in d['gesendet']['grund'], 'V4: frischer YAML-Sensor -> der Motor schreibt nicht (nie zwei Schreiber)')
        del Zh[sy]
        an_lc = Zh[TAB_TEST['namen']['anlauf']]['last_changed']
        d, p = lauf(home, j + 300, lies=lambda: Zh, namen=TAB_TEST, katalog=Katalog(KatAttrappe()), ce=ce_ok, setze=setze_, frei=True)
        dd = json.load(open(p, encoding='ascii'))
        raw = open(p, 'rb').read()
        e0, z0, a0 = gesetzt[-1]
        ck(d['meldet'] is True and e0 == sy and z0 == '1' and a0['befunde'] == [worte(BYR_T)] and a0['quelle'] == 'motor' and a0['version'] == SENSOR_FASSUNG
           and a0['ampel'] == 'rot' and a0['text'] == '1 Befund' and a0['befund_neu'] == [] and ts(a0['letzter_start']) == ts(an_lc) and a0['icon'] == 'mdi:shield-alert'
           and a0['n_hinweise'] == 0 and a0['platte'].startswith('P1 ') and a0['delta2'].startswith(obj(Katalog(KatAttrappe()).ent('d2.status')) + ' '),
           'V4: Sensor geschrieben -- Zahl, Wortliste, quelle motor, version, ampel, text; HA-Start = Anlauf-Marker')
        ck(sum(b > 127 for b in raw) == 0 and oct(os.stat(p).st_mode & 0o777) == '0o644' and not [x for x in os.listdir(os.path.dirname(p)) if x.startswith('.waechter_')]
           and dd['code'] == VERSION and dd['meldet'] is True, 'Datei: ASCII, Modus 644, kein Rest der atomaren Schreibung, meldet')
        Zh[sy] = {'state': z0, 'last_changed': '2026-11-10T10:40:00+00:00', 'last_updated': '2026-11-10T10:40:00+00:00', 'attributes': dict(a0, letzter_start='2026-11-10T07:00:00+01:00')}
        neu = []
        for k in range(1, 6):
            d, p = lauf(home, j + 300 + 300 * k, lies=lambda: Zh, namen=TAB_TEST, katalog=Katalog(KatAttrappe()), ce=ce_ok, setze=setze_, frei=True)
            neu.append(sum(1 for t in gesetzt[-1][2]['befund_neu'] if t == worte(BYR_T)))
            Zh[sy]['attributes'] = dict(gesetzt[-1][2])
        ck(neu == [0, 1, 0, 0, 0] and gesetzt[-1][2]['letzter_start'] == '2026-11-10T07:00:00+01:00' and d['saat'] is False,
           'V4: der Befund reift nach 15 min und wird genau einmal gemeldet (%s); letzter_start bleibt, solange der eigene Sensor steht' % neu)
        x0 = len(gesetzt)
        # MELDUNG_NACH_V1 (Zweitpruefer e4112c): scheitert der POST im Reife-Takt, meldet der naechste Takt
        home9 = os.path.join(tmp, 'home9')
        Z9 = baue_zustaende(fall_spec(BYR, TAB_TEST), j, TAB_TEST, Katalog(KatAttrappe()))
        g9 = []
        n9 = []
        for k in range(6):
            kaputt = (k == 3)

            def s9(eid, zst, at, kaputt=kaputt):
                if kaputt:
                    raise OSError('weg')
                g9.append(at)
                Z9[sy] = {'state': zst, 'last_changed': '2026-11-10T10:40:00+00:00', 'last_updated': '2026-11-10T10:40:00+00:00', 'attributes': dict(at)}
            d9, _ = lauf(home9, j + 300 * k, lies=lambda: Z9, namen=TAB_TEST, katalog=Katalog(KatAttrappe()), ce=ce_ok, setze=s9, frei=True)
            n9.append(None if kaputt else sum(1 for t in g9[-1]['befund_neu'] if t == worte(BYR_T)))
        ck(n9 == [0, 0, 0, None, 1, 0], 'V4: POST im Reife-Takt gescheitert -> der naechste Takt meldet (%s)' % n9)
        os.remove(os.path.join(home9, AUSGABE))
        d9, _ = lauf(home9, j + 2100, lies=lambda: Z9, namen=TAB_TEST, katalog=Katalog(KatAttrappe()), ce=ce_ok, setze=s9, frei=True)
        ck(d9['saat'] is True and K_BYR in d9['stand']['befund_reif'] and BYR_T not in d9['stand']['befund_neu'], 'V4: Standdatei weg -> Saat aus dem eigenen Sensor, keine zweite Meldung')
        v3 = {'code': 'WAECHTER_V3', 'meldet': False, 'stand': {'befunde': [], 'letzter_start': '2026-11-10T06:00:00+01:00'}}
        ck(vortakt_v4(v3, Lage({}, j, TAB_TEST, None))['letzter_start'] == '2026-11-10T06:00:00+01:00',
           'V4: beim Wechsel bleibt der HA-Start aus dem V3-Stand (nicht der Reload)')
        v4n = {'code': 'WAECHTER_V4', 'meldet': False, 'je_geschrieben': True, 'stand': {'befunde': [], 'letzter_start': '2026-11-10T06:00:00+01:00'}}
        Za = baue_zustaende(fall_spec({'anlauf': {'lc': 600}}, TAB_TEST), j, TAB_TEST, Katalog(KatAttrappe()))
        ck(ts(vortakt_v4(v4n, Lage(Za, j, TAB_TEST, Katalog(KatAttrappe())))['letzter_start']) == j - 600,
           'V4: HA-Neustart nach einem Lauf mit meldet false -> letzter_start = Anlauf-Marker (Zweitpruefer)')

        def setze_kaputt(eid, zst, at):
            raise OSError('HA weg')
        d, p = lauf(home, j + 2400, lies=lambda: Zh, namen=TAB_TEST, katalog=Katalog(KatAttrappe()), ce=ce_ok, setze=setze_kaputt, frei=True)
        ck(d['ok'] and d['meldet'] is False and d['gesendet']['grund'].startswith('OSError') and len(gesetzt) == x0 and json.load(open(p))['stand']['befund_reif'],
           'V4: Schreiben scheitert -> Datei steht, meldet false (der Melder sieht den alten stand und meldet TOT nach 25 min)')
        ck(BYR_T in d['stand']['befunde'] and worte(BYR_T) not in d['anzeige']['jung'], 'UNREIF_GELB_V1: scheitert das Schreiben, bleibt ein reifer Befund rot')
        ck(nachlauf(0, home, j + 2460) == 0, 'Nachlauf V4: rc 0 (Vergleich offen, nichts stehend anders)')
        x1 = len(gesetzt)
        dq, _ = lauf(os.path.join(tmp, 'home_app'), j, lies=lambda: Zh, namen=TAB_TEST, katalog=Katalog(KatAttrappe()), ce=ce_ok, setze=setze_,
                     frei=meldet_frei(os.path.join(tmp, 'app_ohne_freigabe.json')))
        mp = os.path.join(tmp, 'm.json')
        json.dump({'fassung': MELDE_FASSUNG, 'meldet': True}, open(mp, 'w'))
        m_ok = meldet_frei(mp)
        json.dump({'fassung': MELDE_FASSUNG, 'meldet': 'ja'}, open(mp, 'w'))
        ck(len(gesetzt) == x1 and dq['meldet'] is False and 'nicht freigegeben' in dq['gesendet']['grund'] and m_ok and not meldet_frei(mp)
           and not meldet_frei(os.path.join(tmp, 'fehlt.json')), 'V4: ohne Freigabe-Datei (wie in der App) rechnet er nur; Freigabe streng gelesen')
        # V5 MELDE_MARKER_V2: die vier Faelle (App V1, App V2 ohne ZUSTAND_URL, App V2 mit, Rechner V2) und der Rechner wie V4
        m1, m2 = os.path.join(tmp, 'm1.json'), os.path.join(tmp, 'm2.json')
        json.dump({'fassung': MELDE_FASSUNG, 'meldet': True}, open(m1, 'w'))
        json.dump({'fassung': MELDE_FASSUNG_APP, 'meldet': True}, open(m2, 'w'))
        app_mit, app_ohne, app_leer, rechner = {'ES_IN_APP': '1', 'ZUSTAND_URL': 'http://127.0.0.1:8773'}, {'ES_IN_APP': '1'}, {'ES_IN_APP': '1', 'ZUSTAND_URL': ' '}, {}
        ck(not meldet_frei(m1, app_mit), 'V5: App mit Marker V1 (liegengeblieben, Fassung eines Rechners) -> rechnet nur')
        ck(not meldet_frei(m2, app_ohne) and not meldet_frei(m2, app_leer), 'V5: App mit Marker V2, aber ohne ZUSTAND_URL (auch leer) -> rechnet nur (nie am Schreibtor vorbei)')
        ck(meldet_frei(m2, app_mit), 'V5: App mit Marker V2 und ZUSTAND_URL -> schreibt')
        ck(not meldet_frei(m2, rechner) and not meldet_frei(m2, {'ES_IN_APP': '0', 'ZUSTAND_URL': 'http://x'}), 'V5: Rechner (ohne ES_IN_APP=1) mit Marker V2 -> rechnet nur')
        ck(meldet_frei(m1, rechner) and meldet_frei(m1, {'ZUSTAND_URL': 'http://x'}), 'V5: Rechner mit Marker V1 -> schreibt wie V4 (ZUSTAND_URL egal)')
        json.dump({'fassung': MELDE_FASSUNG_APP, 'meldet': 'ja'}, open(m2, 'w'))
        ck(not meldet_frei(m2, app_mit), 'V5: Marker V2 mit meldet nicht genau true -> rechnet nur')
        os.environ['ES_IN_APP'], os.environ['ZUSTAND_URL'] = '1', 'http://127.0.0.1:8773'
        try:
            json.dump({'fassung': MELDE_FASSUNG_APP, 'meldet': True}, open(m2, 'w'))
            ck(meldet_frei(m2) and not meldet_frei(m1), 'V5: ohne env liest meldet_frei die Umgebung des Prozesses (wie im Takt)')
        finally:
            os.environ.pop('ES_IN_APP', None)
            os.environ.pop('ZUSTAND_URL', None)
        Zh2 = baue_zustaende(fall_spec({}, TAB_TEST), j, TAB_TEST, Katalog(KatAttrappe()))
        Lx = Lage(Zh2, j, TAB_TEST, Katalog(KatAttrappe()))
        zs, at = sensor_attrs(Lx, {'befunde': ['a', 'b'], 'hinweise': ['h'], 'befund_merk': [], 'befund_reif': [], 'befund_neu': [], 'letzter_start': None})
        ck(zs == '2' and at['text'] == '2 Befunde ' + chr(183) + ' 1 Hinweis' and at['ampel'] == 'rot' and at['luefter_soll_seit'] == '-' and at['netz_ok_zuletzt'] == ''
           and at['letzter_start'] == 'unbekannt', 'V4: Text und Vorgaben wie das YAML')

        # der echte Leseweg: basis.zugang (Umgebung) + basis.ha gegen eine HA-Attrappe auf 127.0.0.1; das Token entsteht hier und geht nirgends hin
        import secrets
        import threading
        from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
        tok = secrets.token_hex(16)
        gesehen = []

        class HAx(BaseHTTPRequestHandler):
            def log_message(self, *a):
                return

            def do_GET(self):
                gesehen.append((self.path, self.headers.get('Authorization') == 'Bearer ' + tok))
                if self.path != '/api/states' or self.headers.get('Authorization') != 'Bearer ' + tok:
                    self.send_response(401)
                    self.end_headers()
                    return
                b = json.dumps([dict(v, entity_id=k) for k, v in Zh.items()]).encode()
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Content-Length', str(len(b)))
                self.end_headers()
                self.wfile.write(b)
        srv = ThreadingHTTPServer(('127.0.0.1', 0), HAx)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        alt_env = {k: os.environ.get(k) for k in ('HASS_URL', 'HASS_TOKEN')}
        try:
            os.environ['HASS_URL'] = 'http://127.0.0.1:%d/api' % srv.server_address[1]
            os.environ['HASS_TOKEN'] = tok
            oben = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            if oben not in sys.path:
                sys.path.insert(0, oben)
            home2 = os.path.join(tmp, 'home2')
            d4, p4 = lauf(home2, j, namen=TAB_TEST, katalog=Katalog(KatAttrappe()))
            ck(d4['ok'] and d4['zustaende'] == len(Zh) and gesehen == [('/api/states', True)] and tok not in open(p4).read(),
               'echter Leseweg: ein GET /api/states mit Bearer aus der Umgebung, Token nicht in der Datei (%s)' % [g[0] for g in gesehen])
            from basis import evcc_quelle as EQ   # EVCC_ABGLEICH_V1: was die App aus evcc holt, liegt nur in ihrer Ablage, nie in HA
            ea_, abl_ = [], os.path.join(tmp, 'ablage_app'); os.makedirs(abl_)
            es_ = {'state': 'OK', 'attributes': {'stand': iso(j - 60), 'preisgrenze': True}, 'entity_id': EQ.EIDS['evcc.abgleich'], 'last_changed': iso(j - 60), 'last_updated': iso(j - 60)}
            for ab_ in (3600, -60):   # frisch, danach verfallen
                with open(os.path.join(abl_, es_['entity_id'] + '.json'), 'w') as f:
                    json.dump({'eid': es_['entity_id'], 'overlay': es_, 'verfall': {'s': 900, 'ab': iso(time.time() + ab_), 'zustand': dict(es_, state='unavailable', attributes={})}}, f)
                os.environ['ES_ABLAGE'] = abl_
                try:
                    ea_.append((lauf(os.path.join(tmp, 'home_ablage'), j, namen=TAB_TEST, katalog=Katalog(KatAttrappe()))[0].get('evcc_abgleich') or {}).get('preisgrenze'))
                finally:
                    os.environ.pop('ES_ABLAGE', None)
            ck(ea_ == [True, None], 'evcc_abgleich: der Waechter der App liest ihn aus ihrer Ablage, nach dem Verfall nicht mehr (%s)' % ea_)
            os.environ['HASS_TOKEN'] = 'falsch-' + tok[:4]
            d5, _ = lauf(home2, j, namen=TAB_TEST, katalog=Katalog(KatAttrappe()))
            ck(d5['ok'] is False and d5['grund'] == 'HA nicht lesbar (HTTPError)', 'falsches Token -> ok false (HTTPError), kein Befund aus Luft')
        finally:
            srv.shutdown()
            srv.server_close()
            for k, v in alt_env.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v

        def tot():
            raise OSError('Verbindung')
        d3, _ = lauf(home, j + 900, lies=tot, namen=TAB_TEST, katalog=Katalog(KatAttrappe()))
        ck(d3['ok'] is False and d3['grund'] == 'HA nicht lesbar (OSError)' and json.load(open(p))['ok'] is False, 'HA nicht lesbar -> Datei mit ok false und Grund (ohne Adresse)')
        ck(nachlauf(1, home, j + 960) == 1, 'Nachlauf: ok false -> rc 1')
        selbsttest_geraete(ck, tmp, j, Zh, ce_ok)   # GERAET_ZEUGE_V1 (WAECHTER_V6)
        selbsttest_evcc_kanal(ck, tmp, j, Zh, ce_ok)   # EVCC_KANAL_V1
        globals()['YAML_ABBAU'] = False   # YAML_ABBAU_V1: der Umschaltstand bleibt der Rueckweg -- mit dem Schalter aus wie V11 pruefen
        try:
            selbsttest_umschalt(ck, tmp, j)   # UMSCHALT_STAND_V1 (WAECHTER_V8)
        finally:
            globals()['YAML_ABBAU'] = True
        selbsttest_abbau(ck, j)   # YAML_ABBAU_V1 (WAECHTER_V12)
        selbsttest_eingang(ck, tmp, j)   # EINGANG_TOT_V1 (WAECHTER_V16)
        selbsttest_akku_blind(ck, j)   # AKKU_BLIND_MELDEN_V1
        selbsttest_schlaf_mit_pv(ck, j)   # SCHLAF_MIT_PV_V1
        selbsttest_steht(ck, j)   # STEHT_V1
        selbsttest_fremd_klar(ck, tmp, j)   # FREMD_KLAR_V1
        selbsttest_einrichtung_gilt(ck, tmp)
        selbsttest_waerme_fehlt(ck, tmp, j)   # WAERME_FEHLT_V1 (WAECHTER_V17)
        selbsttest_absicht_gross(ck, tmp, j)   # ABSICHT_GROSS_V1
        selbsttest_vorgabe_fehlt(ck, tmp, j)   # VORGABE_FEHLT_V1
        from basis import anschluss as anschluss_
        anschluss_.mit_last(selbsttest_last_wartet, ck, tmp, j)
        selbsttest_evcc_abgleich(ck, tmp, j)   # EVCC_ABGLEICH_V1
        selbsttest_laden_fehlt(ck, tmp, j)   # LADEN_FEHLT_V1 (WAECHTER_V18)
        selbsttest_zeuge_app(ck, tmp, j)   # ZEUGE_APP_V1
        selbsttest_ohne_rechner(ck, tmp, j)   # OHNE_RECHNER_V1 (WAECHTER_V13)
        selbsttest_test_frist(ck, tmp, j)   # TEST_FRIST_V1 (WAECHTER_V13)
        selbsttest_urlaub_alle(ck, j)   # URLAUB_ALLE_V1
        selbsttest_folge(ck, j)   # GERAET_MELDUNG_V1, FORMEL_ZEUGE_V1 (WAECHTER_V7)
        selbsttest_ladeschalter(ck, tmp, j)   # LADESCHALTER_KANAL_V1 (WAECHTER_V10)
        # 8 Datenschutz und Geheimnis: der Code traegt keinen Entity-Namen, keine Adresse, keinen Klarnamen
        src = open(os.path.abspath(__file__), encoding='ascii').read()
        ent = re.findall(r'\b(?:sensor|binary_sensor|switch|input_number|input_boolean|input_text|input_datetime|counter|automation|select|number|sun|button|climate)\.[a-z0-9_]+', src)
        ent = [e for e in ent if e != 'sun.sun']   # HAs eigene Sonne, ueberall gleich benannt, kein Geraet (wie in zeitreihe.py und grundlast.py)
        ck(not ent, 'kein Entity-Name im Code (%d)' % len(ent))
        ck(not re.search(r'(?<![\d.])(?:10|172|192)\.\d{1,3}\.\d{1,3}\.\d{1,3}', src) and not re.search('dah' + 'me|dan' + 'iel', src, re.I), 'keine private Adresse, kein Orts- oder Klarname')
        ck(not re.search('(?i)(tok' + 'en|pass' + 'word|sec' + 'ret)' + r'\s*[:=]\s*["\'][^"\']{6,}', src), 'kein Geheimnis-Literal')
    finally:
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)
        if alt_tz is None:
            os.environ.pop('TZ', None)
        else:
            os.environ['TZ'] = alt_tz
        time.tzset()
    n = sum(ok)
    print('WAECHTER SELBSTTEST %d ok / %d FEHL' % (n, len(ok) - n))
    return 0 if n == len(ok) else 1


if __name__ == '__main__':
    sys.exit(main())
