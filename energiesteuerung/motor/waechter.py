# -*- coding: ascii -*-
"""waechter.py -- WAECHTER_V13 (19.12.2026, Bruder-Paket P2): OHNE_RECHNER_V1 -- die Datei sagt, wer meldet (Feld melder {wer, grund}: rechner |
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
import collections
import datetime as dt
import json
import math
import os
import re
import sys
import tempfile
import time
import traceback

VERSION = 'WAECHTER_V15'                     # Code-Fassung (Feld code der Datei, Log-Zeile); V15 OHNE_TEIL_STILL_V1: heizt eine Waermepumpe das Haus, gehoert der Waermeplan immer dazu (Paket 43); V14 REIF_OHNE_NAME_V1, OHNE_TEIL_STILL_V1 (22.12.2026, fremde Haeuser); V13 OHNE_RECHNER_V1; V12 YAML_ABBAU_V1; V11 LADESCHALTER_KURZ_V1 (KANN D); V10 speicher_ladeschalter (LADESCHALTER_KANAL_V1, Verteiler V142); V9 speicher_nachladen (Verteiler V141); V8 UMSCHALT_STAND_V1; V7 GERAET_MELDUNG_V1/FORMEL_ZEUGE_V1; V6 GERAET_ZEUGE_V1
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
    'floor_wp_max_min': 30, 'ohm_min_w': 50, 'ohm_frier_min': 15, 'anlauf_min': 15, 'platte_min_gb': 5, 'd2_leer_pct': 20,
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
         ('Entitaeten', 'Entit' + _AE + 'ten'), ('Verlaeufe', 'Verl' + _AE + 'ufe'), (' ueber ', ' ' + _UE + 'ber '), (' fuers ', ' f' + _UE + 'rs '),
         (' zaehlt', ' z' + _AE + 'hlt'), (' gezaehlt', ' gez' + _AE + 'hlt'), (' geprueft', ' gepr' + _UE + 'ft'), (' pruefbar', ' pr' + _UE + 'fbar'),
         (' pruefen', ' pr' + _UE + 'fen'), (' frueher', ' fr' + _UE + 'her'), (' faellt', ' f' + _AE + 'llt'), (' haengt', ' h' + _AE + 'ngt'),
         (' gestoert', ' gest' + _OE + 'rt'), (' laedt', ' l' + _AE + 'dt'), (' entlaedt', ' entl' + _AE + 'dt'), (' schlaeft', ' schl' + _AE + 'ft'),
         (' traegt', ' tr' + _AE + 'gt'), (' unveraendert', ' unver' + _AE + 'ndert'), (' ausserhalb', ' au' + _SZ + 'erhalb')]


def worte(t):
    for a, b in WORTE:
        t = t.replace(a, b)
    return t


def rueck(t):
    """nur fuer die Zuordnung zu einer Regel (nie fuer den Vergleich): die Wortliste rueckwaerts"""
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
            return self.kat.ent(k)
        e = (self.tab.get('namen') or {}).get(k)
        if not isinstance(e, str) or not e:
            raise NichtDa('%s steht nicht in der Standort-Tabelle' % k)
        return e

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

    def ohne_teile(self):
        """OHNE_TEIL_STILL_V1: die Teile, die es an diesem Standort nicht gibt -> set der Plaetze, aus dem Status des Verteilers ('OK . ohne puffer, waermepumpe: ...';
        in HA steht statt des Punktes der Mittelpunkt U+00B7)"""
        v = self.z(self.n('aus.verteiler'))
        m = re.match('OK [.\u00b7] ohne ([a-z_, ]+):', js(v.attributes.get('status'))) if v is not None else None
        return {x.strip() for x in m.group(1).split(',')} if m else set()

    def platte(self):
        """-> (Zustand des LXC-Zeugen oder None, Minuten seit publiziert_um oder 9999)"""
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


@regel('isg_entry', r'^WP-Anbindung: ISG-Entry ')
def r_isg_entry(L):   # WP-LESESEITE (MASTER 55), Gruppe C seit WAECHTER_V3: config_entry_attr(<Kennung>, 'state') rechnet HA (POST /api/template)
    L.n('isg_entry')   # Kennung des Config-Entry aus der Standort-Tabelle; fehlt sie: nicht pruefbar
    e = L.extra.get('isg_entry')
    if not (isinstance(e, dict) and isinstance(e.get('ne'), bool) and isinstance(e.get('txt'), str)):
        raise NichtDa('Zustand des Config-Entry nicht gelesen')
    return [e['txt']] if e['ne'] else []


def ce_vorlage(kennung):
    """WAECHTER_V3: die Vorlage, mit der HA den Zweig der ISG-Anbindung genau wie das YAML rechnet (Kennung aus der Tabelle, nie im Code)"""
    k = json.dumps(str(kennung))
    return ("{% set x = config_entry_attr(" + k + ", 'state') %}{{ {'ne': (x != 'loaded'), "
            "'txt': ('WP-Anbindung: ISG-Entry ' ~ (x if x is not none else 'FEHLT'))} | to_json }}")


def ce_aus_text(s):
    """Antwort von POST /api/template -> {ne, txt}; sonst None"""
    try:
        d = json.loads(s)
    except (TypeError, ValueError):
        return None
    if isinstance(d, dict) and isinstance(d.get('ne'), bool) and isinstance(d.get('txt'), str):
        return {'ne': d['ne'], 'txt': d['txt'][:220]}
    return None


def ce_lage(zustand):
    """Selbsttest/Gate: der Zustand des Entry (Text oder None) -> {ne, txt} wie die Vorlage (StrEnum: Vergleich und Text wie der Wert)"""
    return {'ne': zustand != 'loaded', 'txt': 'WP-Anbindung: ISG-Entry ' + ('FEHLT' if zustand is None else js(zustand))}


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


@regel('pv_wh', r'^<o:pv.heute_kwh>(: | steht auf )')
def r_pv_wh(L):   # SYSCHECK_V15 Div. 139, V39 Anlauf
    if L.anlauf_min() <= S['anlauf_min']:
        return []
    e = L.n('pv.heute_kwh')
    out = []
    u = L.a(e, 'unit_of_measurement')
    if u is None:
        out.append(obj(e) + ': keine Einheit -- Entity fehlt (Div. 139)')
    elif u != 'kWh':
        out.append(obj(e) + ': Einheit ' + js(u) + ' statt kWh (Div. 139)')
    w = fl(L.s(e), -1)
    if w > S['pv_tag_max_kwh']:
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


@regel('holz_aus', r'^Holz aus: ')
def r_holz_aus(L):   # SYSCHECK_V48 NETZ_WP_V1
    h = fl(L.a(L.n('regler.holz_aus_bis'), 'timestamp'), 0)
    v = L.z(L.n('aus.verteiler'))
    w = v.attributes.get('wp_netz') if v is not None else None
    j = L.jetzt
    if (h > j and h <= j + 31 * 86400 and isinstance(w, dict) and w.get('aktiv') and w.get('reicht') == False   # noqa: E712 (wie Jinja: == false)
            and (j - ts(v.attributes.get('stand'), 0)) / 60 <= 30):
        return ['Holz aus: die WP schafft es nicht allein -- ab ' + js(w.get('luecke_ab') or '?') + ' bleibt der Puffer trotz WP aus dem Netz unter der Holz-Grenze (Holz aus bis ' + tsc(h, '%d.%m. %H:%M') + '): Holz anheizen oder das Datum frueher setzen']
    return []


@regel('urlaub', r'^Urlaub: ')
def r_urlaub(L):   # SYSCHECK_V49 URLAUB_V1
    j = L.jetzt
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


@regel('netzzaehler', r'^Netzzaehler eingefroren')
def r_netzzaehler(L):   # SYSCHECK_V43 Frische
    z = L.z(L.n('netz.w'))
    if z is None or z.state in TOT:
        return []
    m = L.min_seit(z.last_updated)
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


@regel('kein_plan', r'^Kein Plan: ')
def r_kein_plan(L):   # SYSCHECK_V43 Verteiler + V55 EINE_URSACHE_V1
    ev = L.n('aus.verteiler')
    v = L.z(ev)
    o = L.z(L.n('aus.waermeplan_48h'))
    w = o.attributes.get('publiziert_um') if o is not None else None
    st = ts(w, 0) if w is not None else ((ts(o.last_changed, 0) - S['wp_expire_s']) if (o is not None and o.state == 'unavailable') else 0)
    alt = st <= 0 or (L.jetzt - st) / 60 > S['wp_verteiler_max_min']
    wtxt = (('der Waermeplan fehlt oder ist veraltet' if alt else 'der Waermeplan ist fehlerhaft') + ' (Stand ' + ('etwa ' if (w is None and st > 0) else '')
            + (tsc(st, '%d.%m. %H:%M') if st > 0 else 'unbekannt') + ')')
    folge = ' -- solange laufen WP, Hausakku, Auto-Laden und Balkonakku nach Sicherheitsregeln (die WP startet nur bei Einspeisung)'
    if v is None:
        return ['Kein Plan: der Verteiler fehlt (' + ev + ')' + folge] if L.anlauf_min() > S['anlauf_min'] else []
    vm = L.min_seit(v.last_updated)
    vs = js(v.attributes.get('status'))
    if vm > S['lxc_max_min']:
        return ['Kein Plan: der Verteiler rechnet seit ' + js(vm) + ' min nicht (Grenze ' + js(S['lxc_max_min']) + ')' + folge]
    if not vs.startswith('OK'):
        if 'Waermeplan' in vs:
            return ['Kein Plan: ' + wtxt + folge]
        if alt:
            return ['Kein Plan: ' + wtxt + ', dazu meldet der Verteiler ' + vs[:120] + folge]
        return ['Kein Plan: ' + vs[:120] + folge]
    return []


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


@regel('not_aus', r'^Akku-Steuerung seit ')
def r_not_aus(L):   # SYSCHECK_V70 SPERRE_V1
    u = L.u70()
    if u['na'] > 0 and (L.jetzt - u['na']) / 3600 > S['not_aus_max_h']:
        return ['Akku-Steuerung seit ' + tsc(u['na'], '%H:%M') + ' angehalten (mehr als ' + js(S['not_aus_max_h']) + ' h): Hausakku, Ladeziel und Balkonakku stehen im Grundzustand']
    return []


ANZEIGE = {'hausakku': 'Hausakku', 'ladeziel': 'Ladeziel', 'd2': 'Balkonakku'}


@regel('motor_absturz', r'^Nach einem Absturz des Motors ')
def r_motor_absturz(L):   # SYSCHECK_V70 SPERRE_V1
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
        w = SELBST_WORT.get(m, ('ein Stellglied' if m.endswith('.entity') else (m if m else 'einen Stand')))
        x = ANZEIGE.get(n, n)
        out.append('Nach einem Update kennt die Steuerung ' + w + ' am ' + x + ' nicht -- ' + x + ' stellt nur noch den Grundzustand, bis ein Stellweg-Test besteht')
    return out


@regel('lxc_zeuge', r'^LXC-Zeuge ', r'^Influx', r'^SG4-Totmann ')
def r_lxc_zeuge(L):   # SYSCHECK_V44 (1)(2)
    e = L.n('aus.platte_frei')
    p, pm = L.platte()
    if p is None:
        return ['LXC-Zeuge fehlt (' + e + ') -- platte.py laeuft nicht: Influx- und SG4-Totmann-Pruefung blind'] if L.anlauf_min() > S['anlauf_min'] else []
    if pm > S['lxc_max_min']:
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
    if ss is not None:
        so = fl(p.attributes.get('sg4_auto_off_s'), -1)
        lo, hi = S['sg4_auto_off_min_s'], S['sg4_auto_off_max_s']
        if not js(ss).startswith('OK'):
            out.append('SG4-Totmann ungeprueft: ' + js(ss)[:120])
        elif so < lo or so > hi:
            out.append('SG4-Totmann ' + ('aus' if so <= 0 else ('zu kurz' if so < lo else 'zu lang')) + ': auto_off ' + js(ii(so)) + ' s am Shelly (SOLL ' + js(lo) + '..' + js(hi) + ') -- '
                       + ('SG4 faellt mitten im Lauf ab' if 0 < so < lo else 'bei totem HA heizt die WP weiter'))
    return out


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
            and not L.u55kein()):
        return ['Wetter-Vorrat reicht nur noch bis ' + tsc(ts(r, 0), '%d.%m. %H:%M') + ' -- der Wetterdienst ist seit ' + tsc(ts(L.a(e, 'wetter_stand'), 0), '%d.%m. %H:%M') + ' nicht erreichbar, danach steht der Waermeplan und mit ihm der Plan']
    return []


@regel('waermeplan', r'^Waermeplan (still seit|ohne Zeitstempel)')
def r_waermeplan(L):   # SYSCHECK_V44 (4), V55
    e = L.n('aus.waermeplan_48h')
    if L.u55kein():
        return []
    w = L.a(e, 'publiziert_um')
    if L.z(e) is None and 'puffer' in L.ohne_teile() and ('waermepumpe' in L.ohne_teile() or not L.waermebedarf_da()):
        return []   # OHNE_TEIL_STILL_V1: ohne Puffer rechnet waermefelder.py nur mit Waermepumpe und Waermebedarf; gab es den Sensor nie, ist das dort Absicht. Verstummt er, sagt es 'still seit'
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


NACH_V68 = ('evcc_hut', 'ausfall', 'ecoflow_schreibt', 'ha_fehler', 'lastprofil', 'motor_schweigt')   # im YAML hinter V68: nicht in ns.b, wenn V68 rechnet


@regel('treiber_kanal', r'^Vorgabe aus dem Plan: ', r'^Die Vorgabe aus dem Plan kommt nicht an', r'^.*: ob die Vorgabe aus dem Plan befolgt wird',
       r'^.* folgt der Vorgabe aus dem Plan nicht, obwohl freigegeben: ', r'^.* stellt nach Sicherheitsregeln: ')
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
    for x in tl:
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
EVCC_MODUS = {'normal': 'auf frei', 'hold': 'auf halten', 'charge': 'auf laden', 'holdcharge': 'auf halten und laden', 'discharge': 'auf entladen'}


@regel('evcc_hut', r'^evcc kann den Hausakku mitsteuern')
def r_evcc_hut(L):   # SYSCHECK_V66 EIN_HUT_V1, Gruppe B seit WAECHTER_V3 (HALTEN aus befund_reif des Vortakts)
    p, pm = L.platte()
    h = p.attributes.get('evcc_hut') if p is not None else None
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


@regel('ausfall', r'^Ausfall: ')
def r_ausfall(L):   # SYSCHECK_V45 (2), V63
    oh, oz = L.u63()
    es, ec = L.n_opt('d2.status'), L.n_opt('d2.soc')
    d2leer = L.s(es).lower() not in ('online', 'on') and fl(L.s(ec), 100) <= S['d2_leer_pct']
    out = []
    for ref, txt, d2 in (('netz.w', 'Netzzaehler (Gen24): der Zeuge der harten Regel (WP zieht Netz) und die Stopp-Klauseln Netz/Akku sind blind', False),
                         ('d2.modus', 'EcoFlow-Modus: ecoflow_ost_manager kann nicht schalten', True),
                         ('d2.ladegrenze', 'EcoFlow-Ladegrenze: ecoflow_ost_manager kann sie nicht setzen', True)):
        if d2 and oz:
            continue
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


SPEICHER_NACHLADEN = True   # WAECHTER_V9: Rueckweg sed -i 's/^SPEICHER_NACHLADEN = True/SPEICHER_NACHLADEN = False/' motor/waechter.py
NACHLADEN_BEFUND = 'Nachladen wirkt nicht'   # WAECHTER_V9: das Wort des Verteilers (vt_03 _SS_TEXT_WIRKT, Anfang)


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
GERAET_MERKER = 'geraet_zeuge_seit'   # Feld des Stands (Vortakt): {id: iso} seit wann der Zeuge abweicht -- nur mit Geraeten im Stand
GERAET_NIEMAND_MIN = 30   # NIEMAND_STELLT_V1: alte Regel aus und App nicht scharf laenger als eine halbe Stunde
GERAET_NIEMAND_MERKER = 'geraet_niemand_seit'   # NIEMAND_STELLT_V1: Feld des Stands {id: iso} -- nur mit Geraeten im Stand
YAML_ABBAU = True          # YAML_ABBAU_V1 (WAECHTER_V12). Rueckweg: sed -i 's/^YAML_ABBAU = True/YAML_ABBAU = False/' motor/waechter.py
ABGEBAUT = ('wp_automationen', 'heartbeat', 'luefter_politik', 'luefter_kreisfolge', 'luefter_ueberschuss', 'luefter_folge',
            'h_luefter_kreisfolge', 'h_luefter_ueberschuss')   # YAML_ABBAU_V1: Pruefungen der alten HA-Logik -- still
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


def geraet_niemand(k, jetzt):   # NIEMAND_STELLT_V1
    """Kanal k (dict) -> True, wenn er frisch ist, kein FEHLER meldet, die alte HA-Regel aus ist (Status ohne FREMD:) und der Treiber nicht scharf lief"""
    t = ts(k.get('stand'), 0)
    st = js(k.get('status'))
    return t > 0 and jetzt - t <= GERAET_KANAL_MAX_S and not st.startswith('FEHLER') and 'FREMD:' not in st and k.get('betrieb') != 'scharf'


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


def r_geraet_zeuge(L):   # GERAET_ZEUGE_V1
    """je Geraet mit Steller ha_profil (L.extra['geraete']): hoechstens eine Kanal-Ursache, dazu der Zeuge (> GERAET_ZEUGE_MIN)."""
    G = L.extra.get('geraete')
    if not isinstance(G, list):
        raise NichtDa('keine Geraete gelesen')
    out = []
    alt = L.vorher.get(GERAET_MERKER) if isinstance(L.vorher.get(GERAET_MERKER), dict) else {}
    for g in G:
        i, k, nm = js(g.get('id')), g.get('kanal'), js(g.get('name'))
        if not isinstance(k, dict):
            out.append('Geraetekanal ' + i + ' fehlt (' + nm + ') -- der Treiber der App laeuft nicht: ' + js(g.get('kanal_grund') or 'unlesbar')[:80])
            continue
        t = ts(k.get('stand'), 0)
        if t <= 0 or L.jetzt - t > GERAET_KANAL_MAX_S:
            out.append('Geraetekanal ' + i + ' alt: ' + (js(ii((L.jetzt - t) / 60)) + ' min' if t > 0 else 'ohne Zeitstempel') + ' (' + nm + ') -- der Treiber der App laeuft nicht')
            continue
        st = js(k.get('status'))
        if st.startswith('FEHLER'):
            out.append('Geraetekanal ' + i + ' meldet FEHLER (' + nm + '): ' + st[6:].lstrip(': ')[:120])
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
        if geraet_niemand(k, L.jetzt):   # NIEMAND_STELLT_V1
            nalt = L.vorher.get(GERAET_NIEMAND_MERKER) if isinstance(L.vorher.get(GERAET_NIEMAND_MERKER), dict) else {}
            seit = ts(nalt.get(i), 0)
            if seit > 0 and L.jetzt - seit > GERAET_NIEMAND_MIN * 60:
                out.append('Niemand stellt ' + i + ' (' + nm + '): alte HA-Regel aus, App nicht scharf seit ' + js(ii((L.jetzt - seit) / 60)) + ' min -- ' +
                           st[:80] + ' -- Rueckweg: geraet_umschalten.py ' + i + ' ha --ausfuehren')
    return out


def geraet_niemand_merker(L):   # NIEMAND_STELLT_V1
    """der Merker des Stands: {id: iso} seit wann niemand das Geraet stellt (Vortakt bleibt, neu = jetzt); sonst weg"""
    alt = L.vorher.get(GERAET_NIEMAND_MERKER) if isinstance(L.vorher.get(GERAET_NIEMAND_MERKER), dict) else {}
    neu = {}
    for g in L.extra.get('geraete') or []:
        k = g.get('kanal')
        if isinstance(k, dict) and geraet_niemand(k, L.jetzt):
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


GERAET_REGEL = ('geraet_zeuge', r_geraet_zeuge, (r'^Geraetekanal ', r'^Geraetezeuge ', r'^Niemand stellt ', r'^Geraetemeldung ', r'^Geraeteformel '))   # NIEMAND_STELLT_V1: dritte Ursache; V7: Meldung, Formel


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
TEST_MAX_BYTES = 4 * 64 * 1024   # wie motor.py SCHUTZ_MAX_BYTES * 4


def test_jung(home, stellweg, steller, jetzt):   # TEST_FRIST_V1: wie motor.py _test_best -> mtime des juengsten bestandenen Tests oder None. Wirft nie.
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
                and isinstance(steller, str) and B.get('steller') == steller and -TEST_VOR_S <= jetzt - mt <= TEST_TAGE * 86400):
            if best is None or mt > best:
                best = mt
    return best


def r_test_frist(L):   # TEST_FRIST_V1
    """je scharfem Geraet (L.extra['geraete'], Feld test_mtime): kein bestandener Test in TEST_TAGE oder juenger als TEST_FRIST_TAGE nicht -> Befund"""
    G = L.extra.get('geraete')
    if not isinstance(G, list):
        raise NichtDa('keine Geraete gelesen')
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
                    'scharf': bool(e.get('app')) and scharf_eintrag(home, e['stellweg'])})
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


@regel('motor_schweigt', r'^Motor antwortet nicht seit ', '<T:motor_schweigt>')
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


@hinweis('h_ww_fuehler', r'^Warmwasser-Fuehler \(Ohmpilot\) laenger als 60 min unlesbar')
def h_ww_fuehler(L):   # SYSCHECK_V58 EINGANG_LETZT_V1
    e = L.a(L.n('aus.verteiler'), 'eingang_ersatz')
    if not L.u55kein() and isinstance(e, str) and 'WW-Fuehler unlesbar' in e:
        return ['Warmwasser-Fuehler (Ohmpilot) laenger als 60 min unlesbar -- der Plan nimmt das Warmwasser als voll an (Heizstab nur fuer den Abfluss)']
    return []


@hinweis('h_wetter', r'^Wetterdienst seit ')
def h_wetter(L):   # SYSCHECK_V55 WETTER_SPEICHER_V1
    e = L.n('aus.waermeplan_48h')
    s = L.a(e, 'wetter_stand')
    if L.a(e, 'wetter_quelle') == 'Speicher' and s is not None and ts(s, 0) > 0 and (L.jetzt - ts(s, 0)) / 3600 >= S['wetter_hinweis_h']:
        r = ts(L.a(e, 'wetter_reicht_bis'), 0)
        return ['Wetterdienst seit ' + tsc(ts(s, 0), '%d.%m. %H:%M') + ' nicht erreichbar -- der Waermeplan rechnet mit der gespeicherten Vorhersage'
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


@hinweis('h_anlauf_fehlt', r'^Anlauf-Marker fehlt ')
def h_anlauf_fehlt(L):   # SYSCHECK_V30
    e = L.n('anlauf')
    if L.z(e) is None:
        return ['Anlauf-Marker fehlt (' + e + ') -- nach jedem Reload meldet die Tor-Sperre einen Takt lang FEHLER (Div. 240)']
    return []


@hinweis('h_verteiler_geraete', r'^Verteiler-Geraete: ')
def h_verteiler_geraete(L):   # SYSCHECK_V30
    v = L.z(L.n('aus.verteiler'))
    g = v.attributes.get('geraete_status') if v is not None else None
    return ['Verteiler-Geraete: ' + js(g)[:160]] if (g is not None and not js(g).startswith('OK')) else []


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


@hinweis('h_verteiler_akku', r'^Verteiler-Akku im Rueckfall: ')
def h_verteiler_akku(L):   # SYSCHECK_V35 (3)
    v = L.z(L.n('aus.verteiler'))
    if v is not None and not L.u55kein():
        q = js(v.attributes.get('entlade_quelle'))
        if not q.startswith('OK'):
            return ['Verteiler-Akku im Rueckfall: ' + q[:160]]
    return []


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
            out.append(t + s[:120] + ' (platte.py ' + v + ')')
    return out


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


@hinweis('h_holz_aus', r'^Holz aus bis ')
def h_holz_aus(L):   # SYSCHECK_V48 NETZ_WP_V1 (Hinweis)
    h = fl(L.a(L.n('regler.holz_aus_bis'), 'timestamp'), 0)
    j = L.jetzt
    if h > j + 31 * 86400:
        return ['Holz aus bis ' + tsc(h, '%d.%m.%Y %H:%M') + ' liegt mehr als 31 Tage voraus -- gilt nicht, Datum pruefen']
    if h > j:
        w = L.a(L.n('aus.verteiler'), 'wp_netz')
        if isinstance(w, dict) and w.get('aktiv'):
            return ['Holz aus bis ' + tsc(h, '%d.%m. %H:%M') + ' -- die WP heizt notfalls aus dem Netz (heute ' + js(fl(w.get('kwh_heute'), 0)) + ' kWh)']
        if not L.u55kein():
            return ['Holz aus bis ' + tsc(h, '%d.%m. %H:%M') + ' gesetzt, aber der Plan rechnet ohne (Verteiler ohne wp_netz) -- die WP heizt nicht aus dem Netz']
    return []


@hinweis('h_urlaub', r'^Urlaub (bis|ab) ', r'^Urlaub: das Haus ist nicht abgesenkt')
def h_urlaub(L):   # SYSCHECK_V49 URLAUB_V1, V52 ESTRICH_URLAUB_V1 (Hinweis)
    j = L.jetzt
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
        r = fl(L.s(L.n('regler.holz_reserve_k')), 4)
        if not (isnum(so) and isnum(vi) and isnum(po)):
            u = 'Ursache unklar (Soll, Vorlauf oder Puffer oben unlesbar)'
        else:
            u = 'der Puffer reicht nicht' if fl(po) < fl(so) + r else 'der Puffer reicht, Mischer oder Pumpe pruefen'
        return ['Haus-Heizkreis bekommt zu wenig seit ' + tsc(ts(z.last_changed, 0) - 1800, '%H:%M') + ': Vorlauf ' + (js(rnd(fl(vi, 0), 1)) if isnum(vi) else '-')
                + ' statt ' + (js(rnd(fl(so, 0), 1)) if isnum(so) else '-') + ' C, Puffer oben ' + (po if isnum(po) else '-') + ' C -- ' + u]
    return []


@hinweis('h_verteiler_rueckfall', r'^Verteiler: (Heizkurve im Rueckfall|Aufheizen gesperrt) -- ', r'^Stellschrauben im Rueckfall -- ')
def h_verteiler_rueckfall(L):   # SYSCHECK_V53 (Fehlerkanaele des Verteilers V88)
    v = L.z(L.n('aus.verteiler'))
    if v is None:
        return []
    out = []
    k, a, st = v.attributes.get('kurve'), v.attributes.get('aufheiz'), v.attributes.get('stellschrauben')
    if isinstance(k, str) and k.startswith('RUECKFALL'):
        out.append('Verteiler: Heizkurve im Rueckfall -- ' + k[:120])
    if isinstance(a, str) and ('unlesbar' in a or 'nicht gelesen' in a or 'unbekannt' in a or 'FEHLER' in a):
        out.append('Verteiler: Aufheizen gesperrt -- ' + a[:110])
    if isinstance(st, str) and st.startswith('RUECKFALL'):
        out.append('Stellschrauben im Rueckfall -- ' + st[:120])
    return out


@hinweis('h_lastprofil', r'^Lastprofil der Planung noch aus der Angabe des Standorts: ')
def h_lastprofil(L):   # SYSCHECK_V67 LAST_QUELLE_V1 (Hinweis)
    e = L.n('aus.zeitreihe_plan_48h')
    pu, q = L.a(e, 'publiziert_um'), L.a(e, 'last_quelle')
    if q is not None and pu is not None and (L.jetzt - ts(pu, 0)) / 60 <= S['lxc_max_min'] and js(q).startswith('ZU WENIG'):
        return ['Lastprofil der Planung noch aus der Angabe des Standorts: ' + js(q)[10:160]]
    return []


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
# (dann hierher) oder eine dieser Groessen an einem Standort ohne Rechner von der App kommt (dann heraus).
OHNE_RECHNER_STILL = ('faktor', 'wp_aufnahme', 'wp_bedarf', 'pv_guete', 'b2_quelle', 'deckel_zeuge', 'kennlinie', 'floor_wp', 'wunsch_eta', 'lxc_zeuge',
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
    return OHNE_RECHNER and getattr(L, 'melder', None) == 'integration' and k in OHNE_RECHNER_STILL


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
            erg[k] = {'texte': [js(t) for t in f(L)], 'np': None}
        except NichtDa as e:
            erg[k] = {'texte': [], 'np': 'nicht da: %s' % e}
        except Exception as e:
            erg[k] = {'texte': [], 'np': 'Fehler: %s: %s' % (type(e).__name__, str(e)[:120])}
        if k not in NACH_V68:
            L.bisher += erg[k]['texte']   # WAECHTER_V3: was im YAML vor V68 in ns.b steht
    if erg.get('motor_schweigt', {}).get('texte'):
        for k, r in erg.items():
            if k != 'motor_schweigt':
                r['texte'] = [t for t in r['texte'] if not V71_FILTER.match(t)]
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
            erg[k] = {'texte': [js(t) for t in f(L)], 'np': None}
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


def vergleich(erg, yaml_texte, L, vorher=None, herb=None, yaml_hin=None, reife_v=None):
    """-> Ergebnis-Dict (ohne Kopf): je Regel und je Hinweis befund/texte/yaml/vergleich/anders_folge, die Reife als Eintrag 'reife',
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
    if reife_v is not None:
        alt = vr.get('reife') if isinstance(vr.get('reife'), dict) else {}
        af = (ii(alt.get('anders_folge'), 0) + 1) if reife_v['vergleich'] == 'anders' else 0
        regeln['reife'] = dict(reife_v, anders_folge=max(af, 2) if reife_v['vergleich'] == 'anders' else 0)   # eine verpasste/zusaetzliche Meldung steht immer
        z[reife_v['vergleich']] += 1
        if reife_v['vergleich'] == 'anders':
            z['anders_stehend'] += 1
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


REIFE_FENSTER_S = 720    # eine neu gereifte Meldung hat ihr Gegenstueck binnen 12 min (Takte 5 min, eine Minute versetzt, Reife je Takt)
REIFE_URTEIL_S = 1200    # ohne Gegenstueck nach 20 min: anders (eine Meldung zu viel oder zu wenig)
REIFE_HALTE_S = 3600     # so lange bleiben Meldungen im Protokoll


def reife_vergleich(L, neu, yaml_neu, yaml_stand, vorher):
    """WAECHTER_V3: die Meldungen (befund_neu) des Motors gegen die des YAML-Sensors. Protokoll im Feld reife_log der Datei.
    -> (Eintrag fuer regeln['reife'], neues Protokoll)"""
    j = L.jetzt
    a = (vorher or {}).get('reife_log') if isinstance(vorher, dict) else None
    log = {'motor': [], 'yaml': [], 'yaml_stand': None}
    if isinstance(a, dict):
        for k in ('motor', 'yaml'):
            log[k] = [[fl(x[0], 0), js(x[1]), bool(x[2]), bool(x[3])] for x in (a.get(k) if ist_liste(a.get(k)) else [])
                      if ist_liste(x) and len(x) == 4 and j - fl(x[0], 0) <= REIFE_HALTE_S]
        log['yaml_stand'] = a.get('yaml_stand')
    for t in neu:
        log['motor'].append([j, norm(worte(t)), False, False])
    if yaml_neu is not None and yaml_stand != log['yaml_stand']:
        for t in yaml_neu:
            log['yaml'].append([ts(yaml_stand, j), norm(js(t)), False, False])
        log['yaml_stand'] = yaml_stand
    for m in log['motor']:
        if m[2]:
            continue
        for y in log['yaml']:
            if not y[2] and y[1] == m[1] and abs(fl(y[0], 0) - fl(m[0], 0)) <= REIFE_FENSTER_S:
                m[2] = y[2] = True
                break
    ohne = []
    for x in log['motor'] + log['yaml']:
        if not x[2] and not x[3] and j - fl(x[0], 0) > REIFE_URTEIL_S:
            x[3] = True
            ohne.append(('Motor: ' if x in log['motor'] else 'YAML: ') + x[1])
    steht = [x for x in log['motor'] + log['yaml'] if x[3] and not x[2]]   # geurteilt ohne Gegenstueck: anders, solange es im Protokoll steht
    vg = 'anders' if (ohne or steht) else ('offen' if yaml_neu is None else 'gleich')
    e = {'gruppe': 'R', 'befund': 'ja' if neu else 'nein', 'grund': None, 'texte': [worte(t) for t in neu], 'yaml': list(yaml_neu or []),
         'vergleich': vg, 'ohne_gegenstueck': ohne}
    return e, log


def yaml_lesen(L):
    """-> (Texte oder None, Kopf) aus dem Systemcheck-Sensor (Name aus der Tabelle); None = nicht vergleichbar (fehlt, alt, kein Attribut)"""
    e = L.n_opt('systemcheck')
    o = L.z(e)
    if o is None:
        return None, {'lesbar': False, 'grund': 'sensor nicht da' if e else 'nicht in der Standort-Tabelle'}
    b = o.attributes.get('befunde')
    st = ts(o.attributes.get('stand'), 0)
    k = {'lesbar': False, 'version': o.attributes.get('version'), 'stand': o.attributes.get('stand'), 'alter_s': int(L.jetzt - st) if st > 0 else None}
    if not ist_liste(b):
        k['grund'] = 'kein Attribut befunde'
        return None, k
    if st <= 0 or L.jetzt - st > YAML_ALTER_MAX_S:
        k['grund'] = 'YAML-Waechter steht (stand alt oder fehlt)'
        return None, k
    k['lesbar'] = True
    k['grund'] = None
    return [js(x) for x in b], k


YAML_STAND_FELDER = ('befunde', 'befund_merk', 'befund_reif', 'luefter_soll_seit', 'netz_ok_zuletzt')


def yaml_attr(L):
    """WAECHTER_V3: die Attribute des YAML-Sensors, die V3 braucht -> dict (leer, wenn der Sensor fehlt). Texte unveraendert (Wortliste)."""
    o = L.z(L.n_opt('systemcheck'))
    if o is None:
        return {}
    a = o.attributes
    return {k: a.get(k) for k in ('befunde', 'hinweise', 'befund_neu', 'befund_merk', 'befund_reif', 'luefter_soll_seit', 'netz_ok_zuletzt', 'letzter_start', 'stand')}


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
    return ha.HA(*zugang.ha_zugang(), timeout=HA_ZEIT_S).zustaende()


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
            for k in ('stand', 'reife_log', 'regeln'):
                if k in vorher:
                    d[k] = vorher[k]
        schreibe_atomar(pfad, d)
        return d, pfad
    L0 = Lage(Z, jetzt, namen, katalog)
    ex_ = {'isg_entry': ce_lesen(L0, ce)}
    ge_ = (geraete or geraete_lesen)(katalog, home) if GERAET_ZEUGE else None   # GERAET_ZEUGE_V1: None = keine Geraete der App -> wie V5
    geraete_regel(ge_ is not None)
    if ge_ is not None:
        ex_['geraete'] = ge_
        if LADESCHALTER_KANAL and any(isinstance(g_, dict) and g_.get('ladeschalter') for g_ in ge_):   # WAECHTER_V10: Absicht und Not-Aus fuer den Ladeschalter
            sh_ = os.environ.get('MOTOR_STELLER_HOME') or ''
            sh_ = sh_ if os.path.isabs(sh_) else (home or heim())
            ex_['absicht_stellwege'] = ladeschalter_absicht(os.path.join(sh_, 'verteiler', 'absicht.json'), jetzt)
            ex_['not_aus'] = os.path.lexists(os.path.join(home or heim(), 'motor', 'not_aus.json'))
    L = Lage(Z, jetzt, namen, katalog, vorher=vortakt_v4(vorher, L0), extra=ex_)
    L.melder = wer_   # OHNE_RECHNER_V1
    erg = rechne(L)
    herb = rechne_hinweise(L, liste_befunde(erg))
    stand = stand_rechnen(L, erg, herb)
    v = vergleich(erg, None, L, vorher, herb, None, None)   # V4: kein YAML mehr zum Vergleich (der Sensor ist der eigene)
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
    d['meldet'] = pub['ok']
    d['anzeige'] = anzeige_teil(stand)   # OHNE_RECHNER_V1: die Texte in der Wortliste fuer die Integration (Systemcheck-Sensor, Melder)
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
            andere = [k for k, r in list(e.items()) + list(h.items()) if k not in OHNE_RECHNER_STILL and r['np'] == OHNE_RECHNER_GRUND]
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
    nur = {k: w for k, w in TAB_TEST.items() if k != 'namen'}
    nur['namen'] = {k: w for k, w in TAB_TEST['namen'].items() if k != 'systemcheck'}
    neu_, reif_ = [], []
    for k in range(6):
        d, _ = lauf(home=os.path.join(tmp, 'reif_ohne_name'), jetzt=j + 300 * k, lies=lambda: zr_, namen=nur, katalog=kat, setze=lambda *a: None, frei=False, geraete=lambda k_, hh: None,
                    env={'ES_IN_APP': '1', 'ES_RECHNER': 'nein'})
        neu_.append(sum(1 for t in d['stand']['befund_neu'] if t == BYR_T)); reif_.append(K_BYR in d['stand']['befund_reif'])
    ck(neu_ == [0, 0, 0, 1, 0, 0] and reif_ == [False] * 3 + [True] * 3 and d['meldet'] is False and d['gesendet']['grund'].startswith('nicht freigegeben'),
       'ohne Rechner: der Befund wird reif und einmal neu, obwohl kein Name fuer den Sensor da ist (%s %s %s)' % (neu_, reif_, d['gesendet']))
    globals()['OHNE_RECHNER'] = False
    try:
        L = fall_lage({'_vorher': {}}, TAB_TEST, kat, j)
        L.melder = 'integration'
        ck(all((rechne(L).get(k) or {}).get('np') != OHNE_RECHNER_GRUND for k in OHNE_RECHNER_STILL), 'OHNE_RECHNER False: alles rechnet wie V12')
    finally:
        globals()['OHNE_RECHNER'] = True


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
        return {'id': 'bad', 'name': 'Bad-HK', 'stellweg': 'ding_bad', 'kanal': k, 'kanal_grund': None}

    def r(gs, vorher=None):
        return r_geraet_zeuge(Lage({}, j, TAB_TEST, None, vorher=vorher or {}, extra={'geraete': gs}))
    ck(r([G()]) == [], 'geraet_zeuge: Kanal frisch, kein Zeuge -> still')
    ck(r([dict(G(), kanal=None, kanal_grund='fehlt')]) == ['Geraetekanal bad fehlt (Bad-HK) -- der Treiber der App laeuft nicht: fehlt'], 'geraet_zeuge: Kanal fehlt')
    ck(r([G(stand=I(-299))]) == [] and r([G(stand=I(-301))])[0].startswith('Geraetekanal bad alt: 5 min'), 'geraet_zeuge: Kanal 299 s still, 301 s alt')
    ck(r([G(stand=None)])[0].startswith('Geraetekanal bad alt: ohne Zeitstempel'), 'geraet_zeuge: Kanal ohne stand -> alt')
    ck(r([G(status='FEHLER: Lesetor tot')]) == ['Geraetekanal bad meldet FEHLER (Bad-HK): Lesetor tot'], 'geraet_zeuge: Kanal FEHLER')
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
    # NIEMAND_STELLT_V1: alte Regel aus, App nicht scharf > 30 min (eigener Merker)
    NM = GERAET_NIEMAND_MERKER
    ns = r([G(betrieb='schatten', status='RUECKZUG: Test abgelaufen')], {NM: {'bad': I(-31 * 60)}})
    ck(len(ns) == 1 and ns[0].startswith('Niemand stellt bad (Bad-HK): alte HA-Regel aus, App nicht scharf seit 31 min') and 'geraet_umschalten.py bad ha' in ns[0],
       'niemand: 31 min nicht scharf, Regel aus -> ein Befund (%s)' % ns)
    ck(r([G(betrieb='schatten')], {NM: {'bad': I(-29 * 60)}}) == [] and r([G(betrieb='schatten')], {NM: {'bad': I(-30 * 60)}}) == [], 'niemand: 29 und genau 30 min -> still')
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
    ck(isinstance(gl, list) and [g_['id'] for g_ in gl] == ['a', 'b'] and gl[0]['kanal'] == {'status': 'OK', 'stand': I(-30)} and gl[1]['kanal'] is None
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
    ("        elif (L.jetzt - m) / 86400 > TEST_FRIST_TAGE:", "        elif (L.jetzt - m) / 86400 > TEST_TAGE:", 'V13 Frist: 28 Tage'),
    ("        if not isinstance(g, dict) or g.get('scharf') is not True or", "        if not isinstance(g, dict) or", 'V13 Frist: nur scharf'),
    ("        if not isnum(m):\n            out.append('Schalt-Test von ' + nm + ' abgelaufen", "        if not isnum(m):\n            continue\n            out.append('Schalt-Test von ' + nm + ' abgelaufen", 'V13 Frist: abgelaufen meldet'),
    ("            if best is None or mt > best:\n                best = mt", "            if best is None:\n                best = mt", 'V13 Frist: der juengste Test'),
    ("and B.get('ergebnis') == 'bestanden' and B.get('stellweg') == stellweg", "and B.get('stellweg') == stellweg", 'V13 Frist: nur bestanden'),
    ("    if an and TEST_FRIST and not drin:\n        REGELN.append(TEST_REGEL)", "    if False:\n        REGELN.append(TEST_REGEL)", 'V13 Frist: in der Liste'),
    ("    return OHNE_RECHNER and getattr(L, 'melder', None) == 'integration' and k in OHNE_RECHNER_STILL", "    return OHNE_RECHNER and k in OHNE_RECHNER_STILL", 'V13: nur ohne Rechner still'),
    ("    return OHNE_RECHNER and getattr(L, 'melder', None) == 'integration' and k in OHNE_RECHNER_STILL", "    return False", 'V13: ohne Rechner schweigt die Liste'),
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
    ("            neu[i] = alt.get(i) if ts(alt.get(i), 0) > 0 else iso(L.jetzt)\n    return neu\n\n\nGERAET_REGEL", "            neu[i] = iso(L.jetzt)\n    return neu\n\n\nGERAET_REGEL", 'Merker bleibt ueber die Takte'),
    ("    if an and not drin:", "    if not drin:", 'Regel nur mit Geraeten in der Liste'),
    ("    if isinstance(L.extra.get('geraete'), list):   # GERAET_ZEUGE_V1", "    if True:   # GERAET_ZEUGE_V1", 'Merker nur mit Geraeten im Stand'),
    ("        if st.startswith('FEHLER'):", "        if st.startswith('FEHLERX'):", 'Kanal FEHLER meldet'),
    ("        if e.get('steller') != GT.STELLER_APP or not e.get('stellweg'):", "        if not e.get('stellweg'):", 'nur Geraete mit Steller ha_profil'),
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
]


def mutanten():   # GERAET_ZEUGE_V1
    import shutil
    import subprocess
    src = open(os.path.abspath(__file__), encoding='ascii').read()
    kopf = src[:src.index('MUTANTEN = [')]
    wurzel = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    rot = leben = 0
    for alt, neu, was in MUTANTEN:
        if kopf.count(alt) != 1:
            print('  FEHL Mutant nicht eindeutig: %s' % was)
            leben += 1
            continue
        td = tempfile.mkdtemp(prefix='mut_waechter_')
        try:
            for o_ in ('motor', 'basis'):
                shutil.copytree(os.path.join(wurzel, o_), os.path.join(td, o_), ignore=shutil.ignore_patterns('__pycache__', 'lauf', 'pruef'))
            with open(os.path.join(td, 'motor', 'waechter.py'), 'w', encoding='ascii') as f:
                f.write(src.replace(alt, neu, 1))
            r = subprocess.run([sys.executable, '-B', os.path.join(td, 'motor', 'waechter.py'), '--selbsttest'], capture_output=True, text=True, timeout=600)
        finally:
            shutil.rmtree(td, ignore_errors=True)
        b = r.returncode != 0
        print('  %s %s' % ('rot ' if b else 'LEBT', was))
        rot, leben = rot + b, leben + (not b)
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
     ['Holz aus: die WP schafft es nicht allein -- ab 18:00 bleibt der Puffer trotz WP aus dem Netz unter der Holz-Grenze (Holz aus bis 10.11. 12:35)']),
    ('holz_aus', 'Plan 31 min', {'regler.holz_aus_bis': {'a': {'timestamp': '{E+3600}'}},
                                 'aus.verteiler': {'a': {'wp_netz': {'aktiv': True, 'reicht': False}, 'stand': '{T-1860}'}}}, []),
    ('holz_aus', 'reicht 0', {'regler.holz_aus_bis': {'a': {'timestamp': '{E+3600}'}}, 'aus.verteiler': {'a': {'wp_netz': {'aktiv': 1, 'reicht': 0}}}}, ['Holz aus: die WP schafft es nicht allein -- ab ?']),
    ('holz_aus', 'reicht offen', {'regler.holz_aus_bis': {'a': {'timestamp': '{E+3600}'}}, 'aus.verteiler': {'a': {'wp_netz': {'aktiv': True, 'reicht': None}}}}, []),
    ('holz_aus', 'nicht aktiv', {'regler.holz_aus_bis': {'a': {'timestamp': '{E+3600}'}}, 'aus.verteiler': {'a': {'wp_netz': {'aktiv': False, 'reicht': False}}}}, []),
    ('holz_aus', '31 Tage', {'regler.holz_aus_bis': {'a': {'timestamp': '{E+2678400}'}}, 'aus.verteiler': {'a': {'wp_netz': {'aktiv': True, 'reicht': False}}}}, ['Holz aus: ']),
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
    ('motor_absturz', 'zwei', _sp(absturz=['hausakku', 'd2']), ['Nach einem Absturz des Motors stellt Hausakku, Balkonakku nicht mehr nach Plan']),
    ('motor_absturz', 'fremd', _sp(absturz=['x', 3]), ['Nach einem Absturz des Motors stellt x nicht mehr']),
    ('motor_absturz', 'Text statt Liste', _sp(absturz='hausakku'), []),
    ('selbsttest_geraete', 'Version', _sp(selbsttest=['d2'], aus={'d2': 'Selbsttest: integration_version 1 -> 2 (unbekannt)'}),
     ['Nach einem Update kennt die Steuerung die Version der Anbindung am Balkonakku nicht -- Balkonakku stellt nur noch den Grundzustand']),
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
    ('waermeplan', 'ohne Puffer, mit Waermepumpe, Sensor da', {'aus.waermeplan_48h': {'a': {'publiziert_um': DEL}}, 'aus.verteiler': {'a': {'status': 'OK \u00b7 ohne puffer: Groesse null'}}}, ['Waermeplan ohne Zeitstempel ({e:aus.waermeplan_48h})']),
    ('waermeplan', 'mit Puffer, nie ein Plan', {'aus.waermeplan_48h': None, 'aus.verteiler': {'a': {'status': 'OK \u00b7 ohne hausakku, waermepumpe: Groesse null'}}}, ['Waermeplan ohne Zeitstempel ({e:aus.waermeplan_48h})']),
    ('waermeplan', 'still, auch ohne Puffer und Waermepumpe', {'aus.waermeplan_48h': {'a': {'publiziert_um': '{T-3660}'}}, 'aus.verteiler': {'a': {'status': 'OK . ohne puffer, waermepumpe: Groesse null'}}}, ['Waermeplan still seit 61 min (Grenze 60)']),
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
    ('isg_entry', 'Fehler beim Einrichten', {'_ce': 'setup_error'}, ['WP-Anbindung: ISG-Entry setup_error']),
    ('isg_entry', 'Entry fehlt', {'_ce': '-'}, ['WP-Anbindung: ISG-Entry FEHLT']),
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
    ('auto_deckel_rueckfall', 'nur Balkonakku gesperrt', _mit(ADR, _sp(aus={'d2': 'aus'})), ['Auto-Deckel scharf, aber im Rueckfall']),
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
                                                                                            {'art': 'rueckfall', 'text': 'Balkonakku stellt nach Sicherheitsregeln: b', 'folge': ['Ladeziel folgt']}]),
     ['Ladeziel folgt der Vorgabe aus dem Plan nicht']),
    ('treiber_kanal', 'Stellweg gesperrt', _mit(_sp(aus={'hausakku': 'aus'}), _pl(treiber_status='BEFUND', treiber_befunde=[{'art': 'rueckfall', 'stellweg': 'hausakku', 'text': 'Hausakku stellt nach Sicherheitsregeln: r'}])), []),
    ('treiber_kanal', 'zwei Stellwege, einer gesperrt', _mit(_sp(aus={'hausakku': 'aus'}), _pl(treiber_status='BEFUND', treiber_befunde=[{'art': 'rueckfall', 'stellweg': 'hausakku+d2', 'text': 'Hausakku stellt nach Sicherheitsregeln: r'}])),
     ['Hausakku stellt nach Sicherheitsregeln: r']),
    ('treiber_kanal', 'Not-Aus', _mit(_sp(not_aus_seit='{T-600}'), _pl(treiber_status='BEFUND', treiber_befunde=[{'art': 'ohne_ziel', 'stellweg': 'd2', 'text': 'Balkonakku stellt nach Sicherheitsregeln: n'}])), []),
    ('treiber_kanal', 'Abweichung trotz Not-Aus', _mit(_sp(not_aus_seit='{T-600}'), _pl(treiber_status='BEFUND', treiber_befunde=[{'art': 'abweichung', 'stellweg': 'd2', 'text': 'Balkonakku folgt der Vorgabe aus dem Plan nicht, obwohl freigegeben: n'}])),
     ['Balkonakku folgt der Vorgabe']),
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
FAELLE_H = [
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
    ('h_verteiler_akku', 'ohne Plan still', {'aus.verteiler': {'a': {'entlade_quelle': 'X', 'status': 'FEHLER'}}}, []),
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
    ('h_holz_aus', '32 Tage', {'regler.holz_aus_bis': {'a': {'timestamp': '{E+2764800}'}}}, ['Holz aus bis 12.12.2026 11:35 liegt mehr als 31 Tage voraus']),
    ('h_holz_aus', 'aktiv', {'regler.holz_aus_bis': {'a': {'timestamp': '{E+86400}'}}, 'aus.verteiler': {'a': {'wp_netz': {'aktiv': True, 'kwh_heute': 3.25}}}},
     ['Holz aus bis 11.11. 11:35 -- die WP heizt notfalls aus dem Netz (heute 3.25 kWh)']),
    ('h_holz_aus', 'aktiv ohne kWh', {'regler.holz_aus_bis': {'a': {'timestamp': '{E+86400}'}}, 'aus.verteiler': {'a': {'wp_netz': {'aktiv': True}}}},
     ['Holz aus bis 11.11. 11:35 -- die WP heizt notfalls aus dem Netz (heute 0 kWh)']),
    ('h_holz_aus', 'Plan ohne', {'regler.holz_aus_bis': {'a': {'timestamp': '{E+86400}'}}}, ['Holz aus bis 11.11. 11:35 gesetzt, aber der Plan rechnet ohne']),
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
        if r['np']:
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
        Z[eid] = {'entity_id': eid, 'state': str(x.get('s')), 'attributes': {}, 'last_changed': dt.datetime.fromtimestamp(j - x.get('lc', 60), dt.timezone.utc).isoformat(),
                  'last_updated': dt.datetime.fromtimestamp(j - x.get('lc', 60), dt.timezone.utc).isoformat()}
    return Lage(Z, j, tab, kat, vorher=_wert(sp.get('_vorher') or {}, j), extra=ex)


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
           and worte('a ueber b ausserhalb c').count(_UE) == 1 and rueck(worte('der Luefter faellt')) == 'der Luefter faellt', 'Wortliste vor- und rueckwaerts')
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
        # 4c Reife-Vergleich mit dem YAML (Meldungen)
        Lq = Lage({}, j, TAB_TEST, None)
        e1, g1 = reife_vergleich(Lq, ['A 1'], None, None, None)
        e2, g2 = reife_vergleich(Lage({}, j + 300, TAB_TEST, None), [], ['A 2'], '2026-11-10T11:39:00+01:00', {'reife_log': g1})
        e3, g3 = reife_vergleich(Lage({}, j + 1500, TAB_TEST, None), [], [], '2026-11-10T11:59:00+01:00', {'reife_log': g2})
        ck(e1['vergleich'] == 'offen' and e2['vergleich'] == 'gleich' and e3['vergleich'] == 'gleich' and g2['motor'][0][2] and g2['yaml'][0][2], 'Reife-Vergleich: Meldung im Motor, 4 min spaeter im YAML -> gepaart, gleich')
        f1, h1 = reife_vergleich(Lq, ['B 1'], [], '2026-11-10T11:35:00+01:00', None)
        f2, h2 = reife_vergleich(Lage({}, j + 1260, TAB_TEST, None), [], [], '2026-11-10T11:55:00+01:00', {'reife_log': h1})
        f3, h3 = reife_vergleich(Lage({}, j + 1560, TAB_TEST, None), [], [], '2026-11-10T12:00:00+01:00', {'reife_log': h2})
        f4, h4 = reife_vergleich(Lage({}, j + 3660, TAB_TEST, None), [], [], '2026-11-10T12:35:00+01:00', {'reife_log': h3})
        ck(f2['vergleich'] == 'anders' and f2['ohne_gegenstueck'] == ['Motor: B #'] and f3['vergleich'] == 'anders' and f3['ohne_gegenstueck'] == []
           and f4['vergleich'] == 'gleich', 'Reife-Vergleich: Meldung nur im Motor -> nach 20 min anders, steht bis 60 min im Protokoll, dann gleich')
        Lr2 = fall_lage(_mit(BYR, {'_vorher': {'befunde': []}}), TAB_TEST, Katalog(KatAttrappe()), j)
        Lr2.riegel = {'befunde': ['BYD-Manager im R' + _UE + 'ckfall: q'], 'befund_reif': []}
        Lr2.Z = baue_zustaende(fall_spec(_mit(BYR, {'aus.verteiler': {'lu': 1260}}), TAB_TEST), j, TAB_TEST, Katalog(KatAttrappe()))
        Lr2._zc = {}
        ck(rechne(Lr2)['byd_rueckfall']['texte'] and code_nr('WAECHTER_V10') == 10 and code_nr('x') == 0 and vortakt({}, {'befunde': ['a']}, False) == {'saat': 'leer'}
           and vortakt({'code': 'WAECHTER_V3', 'saat': 'leer', 'stand': {'befunde': []}}, {'befunde': ['a']}, True)['saat'] is True,
           'Riegel aus dem YAML-Vortakt (Parallelphase); Fassung als Zahl; keine Saat aus einem alten YAML-Sensor')
        k1, l1 = reife_vergleich(Lq, [], ['C 1'], '2026-11-10T11:35:00+01:00', None)
        k2, l2 = reife_vergleich(Lage({}, j + 300, TAB_TEST, None), [], ['C 1'], '2026-11-10T11:35:00+01:00', {'reife_log': l1})
        k3, l3 = reife_vergleich(Lage({}, j + 600, TAB_TEST, None), ['C 9'], [], '2026-11-10T11:44:00+01:00', {'reife_log': l2})
        ck(len(l2['yaml']) == 1 and k3['vergleich'] == 'gleich' and l3['motor'][0][2], 'Reife-Vergleich: derselbe YAML-Stand zaehlt einmal; Motor 10 min spaeter -> gepaart')
        k4, l4 = reife_vergleich(Lage({}, j + 900, TAB_TEST, None), ['D 1'], [], '2026-11-10T11:49:00+01:00', {'reife_log': {'motor': [[j - 4000, 'X', False, False], 'kaputt'], 'yaml': 7}})
        ck(len(l4['motor']) == 1 and l4['yaml'] == [], 'Reife-Vergleich: altes und kaputtes Protokoll faellt weg')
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
        ck('KENNUNG' in ce_vorlage('KENNUNG') and 'config_entry_attr' in ce_vorlage('K') and ce_aus_text('{"ne": true, "txt": "WP-Anbindung: ISG-Entry not_loaded"}') == {'ne': True, 'txt': 'WP-Anbindung: ISG-Entry not_loaded'}
           and ce_aus_text('kaputt') is None and ce_aus_text('{"ne": 1, "txt": "x"}') is None and ce_lage('loaded') == {'ne': False, 'txt': 'WP-Anbindung: ISG-Entry loaded'},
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
            L = Lage(baue_zustaende(fall_spec(mods, TAB_TEST), j, TAB_TEST, Katalog(KatAttrappe())), j, TAB_TEST, Katalog(KatAttrappe()))
            zu, ohne, me = zuordnen([worte(t) for t in rechne(L)[regel_]['texte']], L)
            if me:
                mehr.append((regel_, name))
            if ohne or any(zu[k] for k in zu if k != regel_):
                falsch.append((regel_, name))
        ck(not mehr and not falsch, 'Muster: jeder Befund-Text aller Faelle trifft genau seine Regel (mehrdeutig %s, falsch %s)' % (mehr[:5], falsch[:5]))
        # 6 YAML lesen
        sy = TAB_TEST['namen']['systemcheck']
        Z = {sy: {'state': '1', 'attributes': {'befunde': ['a'], 'stand': dt.datetime.fromtimestamp(j - 400).astimezone().isoformat(), 'version': 'SYSTEMCHECK_V71'}}}
        t, k = yaml_lesen(Lage(Z, j, TAB_TEST, None))
        ck(t == ['a'] and k['lesbar'] and k['alter_s'] == 400, 'YAML lesen: Texte und Alter')
        Z[sy]['attributes']['stand'] = dt.datetime.fromtimestamp(j - 901).astimezone().isoformat()
        ck(yaml_lesen(Lage(Z, j, TAB_TEST, None))[0] is None, 'YAML aelter als 15 min -> nicht vergleichbar')
        Z[sy]['attributes']['befunde'] = 'kaputt'
        ck(yaml_lesen(Lage(Z, j, TAB_TEST, None))[0] is None and yaml_lesen(Lage({}, j, TAB_TEST, None))[1]['grund'] == 'sensor nicht da', 'YAML ohne Liste bzw. ohne Sensor -> nicht vergleichbar')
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
        globals()['YAML_ABBAU'] = False   # YAML_ABBAU_V1: der Umschaltstand bleibt der Rueckweg -- mit dem Schalter aus wie V11 pruefen
        try:
            selbsttest_umschalt(ck, tmp, j)   # UMSCHALT_STAND_V1 (WAECHTER_V8)
        finally:
            globals()['YAML_ABBAU'] = True
        selbsttest_abbau(ck, j)   # YAML_ABBAU_V1 (WAECHTER_V12)
        selbsttest_ohne_rechner(ck, tmp, j)   # OHNE_RECHNER_V1 (WAECHTER_V13)
        selbsttest_test_frist(ck, tmp, j)   # TEST_FRIST_V1 (WAECHTER_V13)
        selbsttest_folge(ck, j)   # GERAET_MELDUNG_V1, FORMEL_ZEUGE_V1 (WAECHTER_V7)
        selbsttest_ladeschalter(ck, tmp, j)   # LADESCHALTER_KANAL_V1 (WAECHTER_V10)
        # 8 Datenschutz und Geheimnis: der Code traegt keinen Entity-Namen, keine Adresse, keinen Klarnamen
        src = open(os.path.abspath(__file__), encoding='ascii').read()
        ent = re.findall(r'\b(?:sensor|binary_sensor|switch|input_number|input_boolean|input_text|input_datetime|counter|automation|select|number|sun|button|climate)\.[a-z0-9_]+', src)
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
