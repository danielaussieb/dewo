# -*- coding: ascii -*-
"""werkzeug/stellweg_test_ha.py -- SCHALT_TEST_V1 (22.12.2026, Paket 39: in der App je Schritt eine Zeile ANZEIGE in Klartext fuer die Oberflaeche,
Vertrag basis/schalt_anzeige.py; am Rechner stumm, Ausgabe wie vorher). Vorher ERNEUERN_V1 (19.12.2026, Paket 20b, P2b: --erneuern -- der Test eines SCHARFEN Geraets in der App;
Vorbedingung dann: der Treiber traegt TEST_SPERRE_V1 und pausiert ueber test.json, die geschrieben wird, bevor die Geraete-Sperre abgewartet
wird; ohne --erneuern unveraendert "nicht scharf". Rueckweg: Schalter ERNEUERN unten auf False). Vorher APP_MOTOR_V1 (15.12.2026, Paket 13 / Bau 2b Strang B, BAU2B_V1 par. 3: der Stellweg-Test laeuft auch IN der App,
gestartet vom Motor der App ueber POST /api/v1/stellweg_test; Rueckweg: Schalter APP_MOTOR unten auf False -- dann wie vorher): nur wenn die Umgebung
ES_MOTOR_URL traegt (setzt allein der Motor der App, http://127.0.0.1:<port>) -- (a) "nicht scharf" liest das Werkzeug beim Motor dieser App
(GET <ES_MOTOR_URL>/api/v1/zustand, ohne Proxy) statt ueber SSH (geraet_umschalten.AppWeg gibt es in der App nicht); (b) Schritt 7 entfaellt: der
Bericht liegt schon dort, wo der Motor ihn zaehlt (--bericht ~/einrichtung/stellweg_test, Namen <stempel>_<stellweg>_bericht.json|bericht.txt|
sicherung.json nach GERAETE_T4_V1). Neu --treiber-heim DIR: test.json und die Geraete-Sperre liegen im Heim des Treibers (App: das Kettenheim), der
Zugang zu HA bleibt aus ~/.wp_env (HOME). Ohne ES_MOTOR_URL und ohne --treiber-heim (der Rechner): Ablauf, Bericht und Ausgabe Byte fuer Byte wie
vorher (STAND unveraendert).
Vorher STELLWEG_TEST_HA_V3 (12./13.12.2026, Bau 1 Strang B, GERAET_V1 par. 6, TEST_GERAET_V1): steht am Stellweg ein
Geraet (basis.anlage.geraete() bzw. treiber_geraet.geraete_holen: ding_<id> oder ein Katalog-Stellweg wie heizkurve), bildet der Test die
Beschreibung aus dem geraet-Block (Kontakte in Listenfolge bzw. die Zahl mit schalten.bestaetige) und testet JEDE schreibende Entity: Schalter --
unveraendert schreiben, harmlos aus->an->aus nur, wenn er jetzt aus ist (ein ohmscher Heizkoerper/Luefter; Profil-Geraete wie die WP testet V3
nie); Zahl -- denselben Wert neu schreiben und auf die Bestaetigung warten (schalten.bestaetige, hoechstens BESTAETIGE_S), dann +schritt und
zurueck, nur wenn die Bestaetigung kam (bleibt sie aus: Befund, kein 'bestanden'). Vorbedingungen: Steller ha_profil, basis/treiber_geraet.py
traegt TEST_SPERRE_V1, jede Entity lesbar; gewartet wird auf die freie Geraete-Sperre sperre_geraet_<stellweg>.lock (der Treiber laeuft mit
--alle fuer alle Geraete in EINEM Prozess und haelt sich an test.json). Sicherung mit allen Entities, Rueckweg wie V2 (--zurueck liest beide
Formen). Bericht im Vertrag STELLWEG_TEST_V1 (stand STELLWEG_TEST_HA_V3). Ohne Geraet am Stellweg: V2 unveraendert (stand STELLWEG_TEST_HA_V2).
PROFIL_RUHE_V1 (V5, Paket 9, Zweitpruefer Paket 8 Nr. 2): ein Profil-Geraet (WP) wird nur in Ruhe getestet -- Kontakt aus seit RUHE_PROFIL_S (180 s),
sonst KEIN TEST; vor JEDEM Senden neu gelesen: Kontakt noch in Ruhe und die Entity noch auf dem gesicherten Wert, sonst Abbruch ohne Senden; Schritt 5
schreibt an einem Profil-Geraet nie zurueck (gesendet wurde nur Unveraendertes -- ein anderer Wert ist eine fremde Aenderung).
APP_WELT_V1 (13.12.2026, Nacharbeit): der Treiber laeuft in der App (start.py GERAETE_TREIBER_V1). Vorbedingung: der Motor der App zeigt das Geraet
NICHT scharf (geraete.<stellweg>.scharf; sonst erst geraet_umschalten.py <id> ha) -- dann schreibt der Treiber der App nichts, was der Test sieht;
ein bestandener Bericht geht per SSH in <Konfigurationsordner der App>/stellweg_test/ (werkzeug/geraet_umschalten.py AppWeg, Ordner wie
werkzeug/u5_takt.py ac()); die App uebernimmt ihn je Minute (GERAETE_TEST_KONFIG_V1). Scheitert das Ablegen: rc 1, der Bericht bleibt hier.
TEST_SPERREN_V1 (13.12., Zweitpruefung M5): vor dem Test und vor JEDEM Schreiben prueft der Geraete-Teil geraet.umschalten_sperren -- eine wahre
oder unlesbare Bedingung sperrt (kein Test bzw. Abbruch ohne weiteres Schreiben).
Davor STELLWEG_TEST_HA_V2 (11.12.2026, Buendel e5912c, RESTPLAN Q1, DING_AUS_STANDORT_V1): --ding darf fehlen, wenn der
Stellweg am Standort seine Beschreibung selbst traegt (Stellweg je Geraet ding_<id>, basis.anlage ANLAGE_V20: Feld geraet von stellweg()); mit --ding
wie V1. DING_NUR_STANDORT_V1 (Zweitpruefer e5912c SOLL 3): traegt der Stellweg seine Beschreibung am Standort, wird NUR sie getestet -- eine
--ding-Datei, die davon abweicht (andere Entity, andere Woerter), ist kein Test (der Bericht zaehlte sonst fuer eine Entity, die nie getestet wurde).
Sonst unveraendert: STELLWEG_TEST_HA_V1 (01.12.2026, Nacht-Auftrag 8, Buendel e3312f): der Stellweg-Test fuer einen generischen
HA-Stellweg (basis/treiber_entity.py TREIBER_ENTITY_V1, Steller ha_profil) -- gleiches Muster wie werkzeug/stellweg_test.py STELLWEG_TEST_V2 (dort
d2/ladeziel/hausakku, unveraendert): test.json-Sperre, sichern, unveraendert schreiben, harmlos setzen, zuruecklesen mit Zeit, zurueckstellen.
Vertrag der Dateien wie dort: test.json und Bericht Fassung STELLWEG_TEST_V1, Bericht <ordner>/<stempel>_<stellweg>_bericht.json mit ergebnis
'bestanden' nur bei gutem Test (motor.py test_bestanden zaehlt ihn fuer den Steller ha_profil).

Aufruf (HOME = /root auf LXC 107):
  stellweg_test_ha.py --stellweg NAME [--ding DATEI.json] [--ausfuehren] [--bericht ORDNER]     (ohne --ding: die Beschreibung des Standorts)
  ... --echt [--trotz]    ECHT_TEST_V1: das Geraet wirklich laufen lassen und messen (trotz: einmal gegen eine Hausregel) . --vorschau: nur sagen, was gleich passiert
  stellweg_test_ha.py --zurueck SICHERUNG.json [--ausfuehren]      (der Rueckweg aus einer Sicherung)
  stellweg_test_ha.py --selbsttest                                 (HA-Attrappe, Standort-Attrappe, ohne Netz, nur ein Temp-Ordner)
Ohne --ausfuehren: nur Vorbedingungen und der Ablauf, den es fahren wuerde -- liest, schreibt nichts (keine test.json, kein Bericht).
rc 0 Test gut (bzw. Vorbedingungen erfuellt) . 1 kein Test (Vorbedingung, Aufruf) oder ein Schritt mit Befund, zurueckgestellt . 2 Zurueckstellen
gescheitert: der Befund nennt den Rueckweg, test.json bleibt bis 'bis' (der Treiber bleibt still).

Vorbedingungen (sonst kein Test, rc 1, Grund im Klartext): die Beschreibung passt (treiber_entity.beschreibung_pruefen mit dem Normal-Wort des
Stellwegs); der Steller laut basis.anlage.stellweg(NAME) ist ha_profil; der Treiber traegt TEST_SPERRE_V1 mit Schalter an und seine eigene Pruefung
erkennt eine Test-Datei; die Entity ist lesbar (tot ist nie 'nichts zu sichern') und von einer stellbaren Art.
Harmlos setzen: Zahl und Auswahl -- der Normalwert der Beschreibung, wenn er vom Ist abweicht und stellbar ist; Schalter -- nie (ein Aus und wieder
An verletzt die Mindestpause eines Verdichters; ein An ist nie harmlos): uebersprungen mit Grund, der Test beweist den Weg ueber 'unveraendert'.
Ablauf mit --ausfuehren (jede Ausnahme, SIGTERM/SIGINT/SIGHUP und die Gesamtfrist fuehren zu Schritt 5):
  0 test.json (bis = jetzt + 15 min), warten bis kein Treiber-Prozess fuer die Entity laeuft und seine Geraete-Sperre frei ist
  1 Ist lesen, Sicherung in den Bericht-Ordner, Rueckweg als EINE Zeile -- vor dem ersten Schreiben
  2 unveraendert schreiben (wirklich senden), zuruecklesen = gleich   3 harmlos setzen (oder mit Grund ueberspringen)   4 zuruecklesen
  5 zurueckstellen, zuruecklesen = gesichert   6 test.json weg, Bericht (JSON + Text)
FREMD_TEST_V1 (Zweitpruefer e3312f): Schritt 5 liest zuerst. Steht ein Wert, den weder der Test zuletzt gesetzt hat noch die Sicherung traegt
(fremde Hand waehrend des Tests), sendet er nichts (die Hand gilt; bei Schaltern die Mindestpause) -- rc 1, test.json weg, Befund im Bericht.
"""
import datetime as dt
import json
import math
import os
import re
import signal
import subprocess
import sys
import tempfile
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HIER))
from basis import treiber as rahmen          # noqa: E402
from basis import treiber_entity as te       # noqa: E402
from basis import schalt_anzeige as sa          # noqa: E402  (SCHALT_TEST_V1)

AKKU_TEST = True   # AKKU_TEST_V1. Rueckweg: sed -i 's/^AKKU_TEST = True/AKKU_TEST = False/' werkzeug/stellweg_test_ha.py -- dann kein Test fuer einen Akku (KEIN TEST)
KNOPF_ZU = True         # KNOPF_ZU_V1 (23.12.2026, Echtfall Geschirrspueler): startbereit, aber der einzige Start-Knopf gesperrt -> kein bestandener Test. Rueckweg: sed -i 's/^KNOPF_ZU = True/KNOPF_ZU = False/'
KNOPF_ZU_MAL = 6        # so oft im Abstand von 5 s noch einmal lesen: Status und Knopf kommen nicht in derselben Sekunde
FERNSTART_TEST = True   # FERNSTART_TEST_V1 (21.12.2026, HAUSHALT_POPUP_V1): ein Geraet mit Start-Knopf (schalten.art fernstart) testet nur LESEND -- es gibt keinen harmlosen
# Druck (ein Druck startet die Maschine). Bestanden, wenn der Knopf in HA existiert (nicht verfuegbar ist erlaubt: Miele gibt Start nur frei, wenn ein Programm bereit ist)
# und der Status lesbar ist; gedrueckt wird erst im Echtfall. Rueckweg: sed -i 's/^FERNSTART_TEST = True/FERNSTART_TEST = False/' werkzeug/stellweg_test_ha.py (dann KEIN TEST)
UNVERAENDERT_TEST = True   # UNVERAENDERT_TEST_V1 (V8, 21.12.2026): ein Geraet mit Betriebsarten (schalten.art betriebsart) und eine Waermepumpe ueber ihre Hersteller-Integration
# (art wp, Griffe) testen NUR mit dem unveraenderten Wert -- eine fremde Betriebsart oder Solltemperatur ist an einer Waermepumpe nie harmlos (Verdichterstart). Bis V7 war beides
# 'nichts zu testen', ein solches Geraet kam nie durch den Test und liess sich nie einschalten. Rueckweg: sed -i 's/^UNVERAENDERT_TEST = True/UNVERAENDERT_TEST = False/' werkzeug/stellweg_test_ha.py
LEISTUNG_TEST = True   # LEISTUNG_TEST_V1 (V8): stufenloser Leistungssteller (art leistung): unveraendert, dann -- nur wenn er auf 0 steht -- kurz die kleinste Leistung und zurueck auf 0.
# Rueckweg: sed -i 's/^LEISTUNG_TEST = True/LEISTUNG_TEST = False/' werkzeug/stellweg_test_ha.py (dann KEIN TEST)
WIRKUNG_OFFEN = True   # WIRKUNG_OFFEN_V1 (23.12.2026): wo der Test nur den bestehenden Wert noch einmal sendet, besteht er auch mit einem toten Relais -- dann sagt er, was er nicht
# geprueft hat (Bericht nicht_geprueft, Oberflaeche offen). Rueckweg: sed -i 's/^WIRKUNG_OFFEN = True/WIRKUNG_OFFEN = False/' werkzeug/stellweg_test_ha.py
OFFEN_WP = ('Gepr\u00fcft ist nur, dass Home Assistant den Befehl annimmt. Ob die W\u00e4rmepumpe wirklich folgt, zeigt erst das erste Schalten: '
            'Schau dann einmal nach.')
OFFEN_GERAET = ('Gepr\u00fcft ist nur, dass Home Assistant den Befehl annimmt. Ob das Ger\u00e4t wirklich folgt, zeigt erst das erste Schalten: '
                'Schau dann einmal nach.')
OFFEN_ARTEN = {'wp': OFFEN_WP, 'profil': OFFEN_WP, 'betriebsart': OFFEN_GERAET, 'thermostat': OFFEN_GERAET}
FERNSTART_KNOPF_DOM = ('button', 'input_button', 'script', 'select', 'input_select')   # START_WEGE_V1: Auswahl mit option; mit schalten.aktion ist der Kontakt der Status
ECHT = True   # ECHT_TEST_V1 (24.12.2026): --echt schaltet das Geraet wirklich und misst. Rueckweg: sed -i 's/^ECHT = True/ECHT = False/' werkzeug/stellweg_test_ha.py (dann wie vorher)
ECHT_AN_S, ECHT_AUS_S = 60.0, 20.0   # so lange laeuft (steht) ein Geraet ohne Mindestlauf (Mindestpause)
PAUSE_SATZ = 'Vor dem Einschalten h\u00e4lt die App die Pause des Ger\u00e4ts ein. Nach einem Neustart von Home Assistant z\u00e4hlt sie neu'   # last_changed ist dann der Neustart, nicht das letzte Ausschalten
ECHT_FOLGT_S = 120.0     # so lange darf die Messung brauchen, bis sie es zeigt
ECHT_ANLAUF_S = 900.0    # ein Verdichter laeuft nicht sofort an
ECHT_THERMO_S = 300.0
ECHT_WARTE_S = 900.0     # laenger wartet kein Test auf das Ende einer Pause: dann geht er spaeter
ECHT_MIN_W = 5.0
ECHT_STECKER_W = 20.0    # am Stecker: mehr zieht nur eine laufende Maschine
ECHT_WP_AN_W = 200.0
ECHT_LADE_W = 1000.0
ECHT_PROFIL_MEHR_S = 2700.0   # Anlauf, Nachlauf und das Zurueckstellen des Treibers
ECHT_PROFIL_NEIN_S = 150.0    # so lange kann im Kanal noch der Stand vor dem Auftrag stehen
TROTZ_WP = 'Die W\u00e4rmepumpe l\u00e4uft f\u00fcr diesen einen Test auch mit Strom aus dem Netz oder dem Akku. Danach gilt die Regel sofort wieder.'
ECHT_VOLL_PCT = 95.0
WER_VERSUCHE = 4         # WER_WAR_ES_V1: so oft fragt der Test das Logbuch, je 3 s Abstand (Home Assistant schreibt es alle 5 s)
ECHT_SPERRE_S = 300.0    # so oft verlaengert ein langer Lauf die Test-Sperre (sie gilt hoechstens 15 min: stirbt der Test, stellt der Treiber bald wieder)
OFFEN_FEST = ('Der Befehl ist angekommen. Das Ger\u00e4t meldet aber durchgehend \u201eheizt\u201c, und kein Sensor misst seinen Strom: Hast du geh\u00f6rt oder gesehen, dass es aufgeh\u00f6rt hat, ist alles gut.')   # TEST_FEST_V1
OFFEN_MESSUNG = ('Das Ger\u00e4t meldet, dass es geschaltet hat. Ob es wirklich lief, misst hier kein Sensor: Hast du es geh\u00f6rt oder gesehen, ist alles gut.')
OFFEN_FREIGABE = ('Sperren und Freigeben kommen an. Der Heizstab hat gerade nicht geheizt: Ob er beim Sperren wirklich ausgeht, zeigt sich erst, wenn er heizt.')   # FREIGABE_TEST_V1
OFFEN_FREIGABE_BLIND = 'Sperren und Freigeben kommen an. Ob der Heizstab beim Sperren wirklich ausgeht, misst hier kein Sensor.'
FREIGABE_HEIZT_W = 100.0   # darunter ist es der Ruhestrom seines Reglers, kein Heizen
OFFEN_STECKER = ('Der Strom geht an und aus. Ob die Maschine danach von allein losl\u00e4uft, zeigt erst der erste Start mit gew\u00e4hltem Programm.')
VORSCHAU = 'VORSCHAU '   # ECHT_TEST_V1: so faengt die eine Zeile an, die der Motor liest
OFFEN_LADEN = 'Ob der Akku wirklich aus dem Netz l\u00e4dt, blieb ungepr\u00fcft (%s). Mach den Test sp\u00e4ter noch einmal.'   # GRIFF_MINUS_V1
OFFEN_RUHT = 'Der Akku ruhte gerade. Ob er folgt, l\u00e4sst sich nur messen, w\u00e4hrend er l\u00e4dt oder entl\u00e4dt: Mach den Test dann noch einmal.'
OFFEN_START = sa.OFFEN_START
WIRKUNG_TEST = True   # WIRKUNG_TEST_V1 (22.12.2026): waehrend der Griff steht, muss die gemessene Leistung des Akkus folgen. Rueckweg: sed -i 's/^WIRKUNG_TEST = True/WIRKUNG_TEST = False/' werkzeug/stellweg_test_ha.py
WIRKUNG_WARTE_S = 90.0   # so lange wartet der Test auf die Messung
WIRKUNG_AB_W = 300.0     # darunter ruht der Akku, dann ist nichts zu messen
SPAET_WARTE_S = 40.0     # SPAET_V1: so lange wartet der Test, bis eine Einstellung nach dem Umschalten da ist
AKKU_PROBE = ('halten', 'nicht_laden')   # AKKU_TEST_V1: der Griff, den der Test kurz setzt (zuerst halten)
FASSUNG = 'STELLWEG_TEST_V1'           # Vertrag der Dateien (test.json, Sicherung, Bericht) wie stellweg_test.py
STAND = 'STELLWEG_TEST_HA_V2'
STAND_V3 = 'STELLWEG_TEST_HA_V9'   # V9 WIRKUNG_TEST_V1, KNOPF_V1, SPAET_V1, GRIFF_MODUS_V1 (22.12.2026): der Griff muss am Akku wirken, wenn er gerade arbeitet; V8 UNVERAENDERT_TEST_V1 (Betriebsarten, WP ueber Griffe), LEISTUNG_TEST_V1 (21.12.2026); V7 FERNSTART_TEST_V1 (21.12.2026): Start-Knopf nur lesend (Knopf vorhanden, Status lesbar), nie gedrueckt; V6 AKKU_TEST_V1 (Hausakku ueber HA-Entities): je Entity unveraendert, dann den Griff halten (sonst nicht_laden) setzen, nachlesen, zurueck; V5 PROFIL_RUHE_V1 (Paket 9): die WP nur in Ruhe (Kontakt seit RUHE_PROFIL_S aus), vor jedem Senden neu gelesen; V4 PROFIL_TEST_V1 (Bau 1b): Profil-Geraet (WP) nur unveraendert; V3       # TEST_GERAET_V1: Bericht und Sicherung eines Geraets
BESTAETIGE_S = 150.0                   # TEST_GERAET_V1: so lange darf die Bestaetigung einer Zahl (ETA) brauchen
RUHE_S = 20.0                          # RUECK_SYNC_RUHE_V1 (Echtfall 13.12. 15:18, Heizkurve): erst zurueckstellen, wenn Zahl UND Bestaetigung so lange
RUHE_MAX_S = 120.0                     # ruhig auf dem harmlosen Wert stehen -- der Rueck-Sync ETA -> Wunsch (3 s nach der ETA) schrieb sonst den harmlosen
                                       # Wert zurueck, nachdem der Test schon zurueckgestellt hatte
RUHE_PROFIL_S = 180.0                  # PROFIL_RUHE_V1 (Paket 9, Zweitpruefer Paket 8 Nr. 2): die WP wird nur getestet, wenn ihr Kontakt so lange aus ist --
                                       # dann laeuft keine Sitzung und die HA-Regel (Heartbeat B) hat die Ruhe-Parameter schon gesetzt
GESAMT_GERAET_S = 660.0                # TEST_GERAET_V1: Gesamtfrist (unter BIS_MIN, damit test.json bis zum Ende gilt)
BIS_MIN = 15
GESAMT_S = 300.0
WARTE_TREIBER_S = 240.0
ZURUECK_WARTE_S = 10.0
SICHERUNG_MAX_H = 24.0
RUECKWEG_WARTET = 3   # RUECKSTELL_V1: Rueckgabe von --zurueck, solange Mindestlauf oder Mindestpause noch laeuft
RUECKWEG_NIE = 4      # RUECKSTELL_V1: die Sicherung ist unlesbar oder zu alt -- nur dann gibt die App auf (rc 1 ist auch jede Ausnahme)
ZEILEN = []
ERNEUERN = True   # ERNEUERN_V1 (Paket 20b). Rueckweg: sed -i 's/^ERNEUERN = True/ERNEUERN = False/' werkzeug/stellweg_test_ha.py
APP_MOTOR = True   # APP_MOTOR_V1. Rueckweg: sed -i 's/^APP_MOTOR = True/APP_MOTOR = False/' werkzeug/stellweg_test_ha.py


def say(s=''):
    ZEILEN.append(str(s))
    try:
        print(s)
        sys.stdout.flush()
    except OSError:   # die Platte ist voll: das Protokoll darf das Zurueckstellen nicht verhindern
        pass


SATT = (('heizstab', 'Vielleicht ist das Wasser gerade warm genug'), ('entfeucht', 'Vielleicht ist die Luft gerade trocken genug'))


def satt_satz(g):
    """TEST_SATT_V1: ein Geraet mit eigenem Regler (Wasser warm, Luft trocken) laeuft trotz Freigabe nicht an -- der Satz sagt das dazu. Rein, wirft nie."""
    v = '%s %s' % ((g or {}).get('profil'), (g or {}).get('vorlage'))
    t = next((t_ for w_, t_ in SATT if w_ in v), None)
    return '' if t is None else '. ' + t + ', dann sp\u00e4ter noch einmal testen'


class KeinTest(Exception):
    def __init__(self, text, klar=None, ab=None, trotz=None):   # klar: SCHALT_TEST_V1, der Grund fuer die Oberflaeche (ohne Entity-Namen). ECHT_TEST_V1: ab = wann es geht, trotz = was "trotzdem" bedeutet
        Exception.__init__(self, text)
        self.klar, self.ab, self.trotz = klar, ab, trotz


class Abbruch(Exception):
    def __init__(self, text, klar=None):
        Exception.__init__(self, text)
        self.klar = klar


def jetzt():
    return dt.datetime.now(dt.timezone.utc).astimezone()


class _WerteJetzt(dict):   # ECHT_TEST_V1: {entity: Zustand} fuer die Pruefungen des Treibers, jede Entity erst beim Fragen und dann einmal gelesen
    def __init__(self, ha):
        dict.__init__(self)
        self._ha = ha

    def __bool__(self):
        return True

    def get(self, eid, vorgabe=None):
        if eid not in self:
            try:
                self[eid] = self._ha.zustand(eid) if isinstance(eid, str) else None
            except Exception:
                self[eid] = None
        return self[eid] if self[eid] is not None else vorgabe

    def __getitem__(self, eid):
        return dict.__getitem__(self, eid) if eid in self else self.get(eid)


def _uhr_text(t):
    d = dt.datetime.fromtimestamp(t, dt.timezone.utc).astimezone()
    return d.strftime('%H:%M') if d.date() == dt.datetime.now().date() else d.strftime('%d.%m. %H:%M')


def _dauer_min(s):
    m = int(math.ceil(s / 60.0 - 1e-9))
    return 'etwa eine Minute' if m <= 1 else 'etwa %d Minuten' % m


class EchtTeil(object):
    """ECHT_TEST_V1 (24.12.2026, Betreiber: "ein Test ist ein Test"): der Test, den ein Mensch startet, schaltet das Geraet wirklich und misst, ob es folgt.
    echt_lage sagt vorher, was passiert und wie lange (dieselbe Rechnung zeigt die Oberflaeche ueber --vorschau), echt_fahren tut es. Steht das Geraet schon
    an, geht es kurz aus und wieder an; geht das nicht, sagt der Test, wann. Mindestlauf und Mindestpause gelten immer; was das Haus vorgibt (Freigabe, Sperren,
    Zeitfenster, kein Netzstrom fuer die Waermepumpe) haelt auf, bis jemand fuer diesen einen Lauf "trotzdem" sagt."""
    echt, trotz = False, False

    # --- Fragen an die Beschreibung ---
    def _min_s(self, g, feld, W):
        from basis import treiber_geraet as tg
        try:
            return (te._zahl(tg.verweis((g.get('schutz') or {}).get(feld), W, self.uhr())) or 0.0) * 60.0
        except Exception:
            raise KeinTest('schutz.%s nicht lesbar' % feld, 'Eine Schutzzeit des Ger\u00e4ts ist gerade nicht lesbar')

    def _nenn_w(self, g, W):
        from basis import treiber_geraet as tg
        w = (g.get('leistung') or {}).get('w')
        try:
            L = [te._zahl(tg.verweis(x, W, self.uhr())) for x in (w if isinstance(w, list) else [w])]
        except Exception:
            return None
        L = [x for x in L if x]
        return max(L) if L else None

    def _rolle_w(self, ro):
        try:
            from basis import norm
            am = self.anlage_mod or __import__('basis.anlage', fromlist=['ent'])
            z = self.ha.zustand(am.ent(ro))
            w, u = te._zahl((z or {}).get('state')), ((z or {}).get('attributes') or {}).get('unit_of_measurement') or 'W'
            w = w if w is None or u in ('W', '%') else norm.umrechnen(w, u, 'W')
            return None if w is None else w * (am.faktor(ro) if hasattr(am, 'faktor') else 1)
        except Exception:
            return None

    def gemessen_w(self, g, art):
        """-> was das Geraet jetzt aufnimmt (W) oder None: kein Sensor eingetragen oder nicht lesbar"""
        m = (g.get('leistung') or {}).get('messung')
        L = [x for x in (m if isinstance(m, list) else [m]) if isinstance(x, str) and x]
        if not L:
            return self._rolle_w('wp.el_w') if art == 'wp' else None
        try:
            from basis import norm
            s = 0.0
            for e in L:
                z = self.ha.zustand(e)
                w, u = te._zahl((z or {}).get('state')), ((z or {}).get('attributes') or {}).get('unit_of_measurement') or 'W'
                s += w if u == 'W' else norm.umrechnen(w, u, 'W')
            return s
        except Exception:
            return None

    def _bed_klar(self, b):
        n = b.get('entity') if isinstance(b, dict) else None
        if not isinstance(n, str):
            return 'eine Regel, die du f\u00fcr das Ger\u00e4t eingestellt hast'
        z = _WerteJetzt(self.ha).get(n) or {}
        at, w = z.get('attributes') or {}, sa.wert_text(z.get('state'))
        if te._zahl(z.get('state')) is not None and at.get('unit_of_measurement'):   # EINHEIT_FRAGE_V1 (Paket 53): 31 \u00b0C, nicht nur 31
            w = '%s %s' % (w, at['unit_of_measurement'])
        return '\u201e%s\u201c steht auf %s' % (at.get('friendly_name') or n, w)

    def hausregeln(self, g, W):
        """-> [(Satz, Zeitpunkt oder None)]: was das Haus gerade verbietet (Freigabe, Sperren, Zeitfenster) -- kein Geraeteschutz, darum mit "trotzdem" zu uebergehen"""
        from basis import treiber_geraet as tg
        sz, t, out = g.get('schutz') or {}, self.uhr(), []
        fm = te._zahl(sz.get('frische_min'))
        if sz.get('freigabe') and not tg.bedingung(sz['freigabe'], W, t, fm)[0]:
            out.append(('nicht freigegeben: %s' % self._bed_klar(sz['freigabe']), None))
        for s_ in sz.get('sperren') or []:
            if tg.bedingung(s_, W, t, fm)[0]:
                out.append(('gesperrt: %s' % self._bed_klar(s_), None))
        zf = sz.get('zeitfenster')
        hm = dt.datetime.fromtimestamp(t).strftime('%H:%M')
        if zf and not any(a <= hm < b if a <= b else (hm >= a or hm < b) for a, b in zf):
            a = min((x for x, _b in zf if x > hm), default=min(x for x, _b in zf))
            d = dt.datetime.fromtimestamp(t).replace(hour=int(a[:2]), minute=int(a[3:5]), second=0, microsecond=0)
            out.append(('au\u00dferhalb der erlaubten Zeit', (d if a > hm else d + dt.timedelta(days=1)).timestamp()))
        return out

    def plan_ab(self, name, worte):
        """-> wann der Plan das Geraet das naechste Mal laufen laesst (Sekunden) oder None"""
        try:
            with open(os.path.join(self.treiber_heim(), 'verteiler', 'absicht.json'), encoding='utf-8') as f:
                Z = json.load(f)['stellwege'][name]['zeilen']
            L = [rahmen.parse_iso(z['ab']).timestamp() for z in Z if z.get('wort') in worte]
            return min(x for x in L if x > self.uhr())
        except Exception:
            return None

    def im_plan(self, name):
        try:
            with open(os.path.join(self.treiber_heim(), 'verteiler', 'absicht.json'), encoding='utf-8') as f:
                return bool(json.load(f)['stellwege'][name]['zeilen'])
        except Exception:
            return False

    def _schutz_wartet(self, seit, frist_s, satz):
        """Geraeteschutz: haelt eine Mindestzeit noch, geht der Test erst danach (ohne Zeitstempel zaehlt sie ab jetzt)"""
        if frist_s <= 0:
            return
        ab = (self.uhr() if seit is None else seit) + frist_s
        if ab > self.uhr():
            raise KeinTest('Schutzzeit bis %s' % _uhr_text(ab), satz, ab=ab)

    def vorschau(self, name, g):
        """-> {geht, was, dauer_min, grund, ab, trotz} fuer die Frage vor dem Test: liest nur, schreibt nichts"""
        out = {'geht': False, 'was': None, 'dauer_min': None, 'grund': None, 'ab': None, 'trotz': None}
        try:
            b = self.beschreibung_geraet(name, g)
            if self.sperren_geraet(g):
                raise KeinTest('umschalten_sperren', 'Eine Sperre des Ger\u00e4ts ist gerade aktiv')
            if b['art'] == 'fernstart' and not isinstance(self.ha.zustand(b['knopf']), dict):
                raise KeinTest('Knopf fehlt', 'Der Start-Knopf fehlt in Home Assistant (bei Miele: Eintrag \u201eStart\u201c aktivieren)')
            for e in [x['entity'] for x in b['entities']] + ([b['status']] if b['art'] == 'fernstart' else []):
                try:
                    self.lesen(e)
                except Exception as x:
                    if not (b['art'] == 'akku' and self.spaet(b, e)):
                        raise KeinTest(rahmen.fehler_text(x, 100), 'Das Ger\u00e4t ist gerade nicht erreichbar')
            self.probe_steht_schon(b)
            self.grenze_haelt(b)
            E = self.echt_lage(name, g, b)
            n = str(g.get('name') or 'Das Ger\u00e4t')
            if E is None:
                E = {'was': '%s l\u00e4uft jetzt noch nicht an: Die App pr\u00fcft erst den Weg dorthin. Schalte danach die Automatik ein und teste noch einmal, dann l\u00e4uft sie wirklich.' % n if b['art'] == 'profil' else
                     '%s wird gleich kurz um einen Schritt verstellt und wieder zur\u00fcckgestellt.' % n, 'dauer_s': 420.0 if b.get('bestaetige') else 60.0}
            out.update(geht=True, was=E['was'], dauer_min=E.get('probe_min') or max(1, int(math.ceil(E['dauer_s'] / 60.0))))
        except KeinTest as x:
            out.update(grund=x.klar or 'Der Test geht jetzt nicht', ab=None if x.ab is None else rahmen.iso(dt.datetime.fromtimestamp(x.ab, dt.timezone.utc).astimezone()), trotz=x.trotz)
        except Exception as x:   # noqa: BLE001
            out.update(grund='Home Assistant antwortet gerade nicht', fehler=rahmen.fehler_text(x, 120))
        return out

    def probe_steht_schon(self, b):
        """STEHT_SCHON_V1: steht der Akku schon auf allen Werten, die der Test gleich setzt, dann wuerde er nichts zeigen -- KeinTest. Beim Erneuern haelt vielleicht die App selbst den Griff"""
        P = [(e, w) for e, w in b['probe'][1] if e.split('.', 1)[0] not in ('button', 'input_button')] if b['art'] == 'akku' and not self.erneuern else []
        if P and self._steht_auf(P):
            raise KeinTest('Griff %s steht schon' % b['probe'][0], 'Der Akku steht schon auf dieser Einstellung, so zeigt der Test nichts. Stell ihn am Ger\u00e4t auf Normalbetrieb. Ist er das schon, ist '
                           'unter Konfigurieren die falsche Einstellung gew\u00e4hlt')

    def grenze_haelt(self, b):
        """SOLL_GRENZE_V1 (Gesamtpruefung 24.12.2026): steht die Soll-Temperatur ausserhalb dessen, was das Geraet selbst angibt (15 Grad bei mindestens 16), lehnt Home Assistant schon
        denselben Wert ab, und nach dem Test liesse er sich nicht zuruecksetzen -- KeinTest, und der Satz nennt die Grenze"""
        for e in [x['entity'] for x in b['entities']] if b['art'] in ('thermostat', 'wp') else []:
            if self.felder.get(e) != 'temperature':
                continue
            z = self.lesen(e)
            w, lo, hi = te._zahl(z['wert']), te._zahl(z['attr'].get('min')), te._zahl(z['attr'].get('max'))
            unten = w is not None and lo is not None and w < lo - 1e-6
            if unten or w is not None and hi is not None and w > hi + 1e-6:
                raise KeinTest('%s steht auf %s, erlaubt %s bis %s' % (e, w, lo, hi), 'Die Temperatur steht auf %s Grad, das Ger\u00e4t nimmt aber nur %s %s Grad an. Stell sie am Ger\u00e4t um, dann geht der Test'
                               % (sa.wert_text(w), 'mindestens' if unten else 'h\u00f6chstens', sa.wert_text(lo if unten else hi)))

    def _steht_auf(self, P):
        for e, w in P:
            try:
                z = self.lesen(e)
            except Exception:   # noqa: BLE001 -- nicht lesbar (SPAET_V1: erst nach dem Umschalten da) heisst: steht nicht
                return False
            if not self.gleich(e, z['wert'], w, z['attr']):
                return False
        return True

    # --- was der Test tun wird ---
    def echt_lage(self, name, g, b, W=None):
        """-> {was, dauer_s, laeufe: [{setze: [(entity, wert)], an, soll_w, warte_s, halten_s, text, folgt?}], misst} oder None (diese Art stellt schon im alten Ablauf echt).
        KeinTest, wenn es jetzt nicht geht (ab: wann, trotz: was \"trotzdem\" bedeutet). Liest nur."""
        W = W or _WerteJetzt(self.ha)
        art, sch, t = b['art'], g.get('schalten') or {}, self.uhr()
        if art == 'zahl':
            return None
        if art == 'profil':
            return self._lage_profil(name, g, W)
        R = self.hausregeln(g, W)
        if R and not self.trotz:
            ab = [x for _s, x in R]
            raise KeinTest('Hausregel: %s' % '; '.join(s for s, _x in R), 'Gerade h\u00e4lt eine Regel deines Hauses das Ger\u00e4t auf (%s)' % '; '.join(s for s, _x in R),
                           ab=max(ab) if all(ab) else None, trotz='Das Ger\u00e4t l\u00e4uft f\u00fcr diesen einen Test, obwohl die Regel es gerade verbietet. Danach gilt sie sofort wieder.')
        if art == 'akku':
            return self._lage_akku(g, b)
        if art == 'fernstart':
            return self._lage_fernstart(name, g, b, W)
        nenn, p = self._nenn_w(g, W), self.gemessen_w(g, art)
        lauf_s, pause_s = self._min_s(g, 'min_lauf_min', W), self._min_s(g, 'pause_min', W)
        ls = {'laeufe': [], 'misst': p is not None, 'name': str(g.get('name') or 'Das Ger\u00e4t')}
        from basis import treiber_geraet as tg
        frei_g = tg.freigabe_nur(g)
        if frei_g:   # FREIGABE_TEST_V1: "an" heisst hier freigegeben, nicht laufend; Mindestzeiten hat nur der Plan (gegen Flattern), das Geraet braucht keine Pause
            lauf_s = pause_s = 0.0
            ls.update(frei_g=True, offen=OFFEN_FREIGABE if p is not None else OFFEN_FREIGABE_BLIND)   # gilt nur, wenn echt_fahren nichts messen konnte

        def seit(e):
            return tg._t((W.get(e.split('@', 1)[0]) or {}).get('last_changed'))

        def lauf(setze, an, teil=1, warte_s=ECHT_FOLGT_S, halten_s=None, folgt=None, text=None, frei_zurueck=False):
            h = halten_s if halten_s is not None else max(ECHT_AN_S, lauf_s) if an else max(ECHT_AUS_S, pause_s)
            ls['laeufe'].append({'setze': setze, 'an': an, 'soll_w': max(ECHT_MIN_W, 0.2 * (nenn or 0.0) / teil), 'warte_s': warte_s, 'halten_s': h, 'folgt': folgt, 'text': text or '',
                                 'frei_zurueck': frei_zurueck, 'schutz_s': halten_s or 0.0 if halten_s is not None else lauf_s if an else pause_s})

        if art == 'schalter':
            stecker = (g.get('ziel') or {}).get('modus') == 'start_planen'   # STECKER_MODUS_V1: ziel.art heisst immer einmal, der Modus sagt es; am Stecker haengt eine Maschine mit eigenem Programm: ohne Beladung zieht sie nichts
            if stecker and p is not None and p > ECHT_STECKER_W:
                raise KeinTest('die Maschine laeuft (%.0f W)' % p, 'Die Maschine l\u00e4uft gerade. Der Test geht, sobald sie fertig ist')
            n, hin = len(b['entities']), []
            for e in b['entities']:
                eid = e['entity']
                w0 = (W.get(eid) or {}).get('state')
                if w0 == 'on':
                    if pause_s > ECHT_WARTE_S:
                        raise KeinTest('laeuft, Pause %d min' % (pause_s / 60.0), 'Das Ger\u00e4t l\u00e4uft gerade und br\u00e4uchte nach dem Ausschalten %d Minuten Pause. Der Test geht, sobald es '
                                       'aus ist und die Pause vorbei ist' % round(pause_s / 60.0))
                    self._schutz_wartet(seit(eid), lauf_s, 'Das Ger\u00e4t l\u00e4uft gerade und soll nach dem Einschalten eine Mindestzeit durchlaufen')
                else:
                    self._schutz_wartet(seit(eid), pause_s, PAUSE_SATZ)
                hin.append(w0 == 'on')
                nm = ((W.get(eid) or {}).get('attributes') or {}).get('friendly_name') if n > 1 else None
                lauf([(eid, 'off' if w0 == 'on' else 'on')], w0 != 'on', teil=n, text='%s: ' % nm if nm else '')
            ls['stecker'] = stecker
            if stecker:   # die Steckdose ist an, die Maschine darin laeuft deshalb noch nicht
                ls['was'] = ('Der Strom an der Steckdose von %s geht gleich kurz aus und dann wieder an.' if all(hin) else 'Der Strom an der Steckdose von %s geht gleich kurz an und dann wieder aus.') % ls['name']
            elif frei_g:
                ls['was'] = ('%s: Die App sperrt das Heizen gleich kurz und gibt es dann wieder frei.' if all(hin) else '%s: Die App gibt das Heizen gleich kurz frei und sperrt es dann wieder.' if not any(hin) else
                             '%s: Die App schaltet die Freigabe gleich kurz um und stellt sie dann zur\u00fcck.') % ls['name']
            else:
                ls['was'] = ('%s l\u00e4uft gerade: Es geht kurz aus und dann wieder an.' if all(hin) else '%s schaltet sich gleich wirklich ein und geht danach wieder aus.') % ls['name']
        elif art == 'leistung':
            eid, w0 = b['entities'][0]['entity'], None
            w0 = te._zahl((W.get(eid) or {}).get('state'))
            if w0:
                lauf([(eid, 0.0)], False)
                ls['was'] = '%s l\u00e4uft gerade: Es geht kurz auf 0 und dann wieder auf den alten Wert.' % ls['name']
            else:
                nenn = None   # die kleinste Leistung, nicht die groesste
                lauf([(eid, b['schritt'])], True)
                ls['was'] = '%s l\u00e4uft gleich wirklich mit kleiner Leistung und geht danach wieder auf 0.' % ls['name']
        elif art == 'betriebsart':
            eid = b['entities'][0]['entity']
            w0, S = (W.get(eid) or {}).get('state'), [s.get('wert') for s in sch.get('stufen') or [] if isinstance(s, dict)]
            if not S:
                raise KeinTest('Betriebsart ohne Stufen')
            an = w0 not in S
            if an:
                self._schutz_wartet(seit(eid), pause_s, PAUSE_SATZ)
                lauf([(eid, S[0])], True, warte_s=ECHT_ANLAUF_S)
            else:
                if pause_s > ECHT_WARTE_S:
                    raise KeinTest('laeuft, Pause %d min' % (pause_s / 60.0), 'Das Ger\u00e4t l\u00e4uft gerade und br\u00e4uchte danach eine lange Pause. Der Test geht, sobald es aus ist')
                self._schutz_wartet(seit(eid), lauf_s, 'Das Ger\u00e4t l\u00e4uft gerade und soll eine Mindestzeit durchlaufen')
                lauf([(eid, sch.get('normal'))], False)
            ls['was'] = ('%s geht gleich wirklich auf \u201e%s\u201c und danach zur\u00fcck auf \u201e%s\u201c.') % (ls['name'], ls['laeufe'][0]['setze'][0][1], w0)
        elif art == 'thermostat':
            self._lage_thermostat(g, b, W, ls, lauf, p, nenn)
        elif art == 'wp':
            self._lage_wp(name, g, W, ls, lauf, p, nenn, lauf_s)
        ls['dauer_s'] = sum(x['halten_s'] + (0 if x['frei_zurueck'] else 30.0) for x in ls['laeufe']) + 30.0
        if not ls['misst'] and not any(x['folgt'] for x in ls['laeufe']):
            ls['ohne_messung'] = True
        return ls

    def _lage_thermostat(self, g, b, W, ls, lauf, p=None, nenn=None):
        from basis import wp_ha as wh
        eid = b['entities'][0]['entity']
        A = (W.get(eid) or {}).get('attributes') or {}
        raum, soll, st = te._zahl(A.get('current_temperature')), te._zahl(A.get('temperature')), te._zahl(A.get('target_temp_step')) or 0.5
        lo, hi = te._zahl(A.get('min_temp')), te._zahl(A.get('max_temp'))
        G, F = wh.griffe_thermostat(g)
        if F or soll is None:
            raise KeinTest('Thermostat: %s' % ('; '.join(F) or 'ohne Soll-Temperatur'))
        if (W.get(eid) or {}).get('state') in ('cool', 'dry', 'fan_only') or W[eid].get('state') != 'heat' and A.get('hvac_action') in ('cooling', 'drying', 'fan'):   # TEST_HEIZT_V1: gestellt wird nur das Heizen; ein kuehlendes Geraet hielte fuer den Test nur an
            raise KeinTest('steht auf %s' % W[eid]['state'], 'Das Ger\u00e4t steht gerade nicht auf Heizen. Der Test geht, sobald du es auf Heizen stellst')
        heizt = lambda: str(((_WerteJetzt(self.ha).get(eid) or {}).get('attributes') or {}).get('hvac_action'))
        kennt = A.get('hvac_action') is not None
        if heizt() == 'heating' if kennt else p is not None and p >= max(ECHT_MIN_W, 0.2 * (nenn or 0.0)):   # THERMO_HEIZT_V1: ohne hvac_action sagt es der Strom
            z = math.floor((min(soll, raum if raum is not None else soll) - 2.0) / st) * st
            z = z if lo is None else max(lo, z)
            if z > soll - 1e-6:   # SOLL_GRENZE_V1: tiefer geht es nicht, derselbe Wert zeigt nichts
                raise KeinTest('heizt und steht schon auf dem Minimum %s' % lo, 'Das Thermostat heizt gerade und steht schon auf seiner kleinsten Temperatur (%s Grad). Der Test geht, sobald der Raum warm genug ist' % sa.wert_text(soll))
            lauf([(eid, z)], False, warte_s=ECHT_THERMO_S, folgt=(lambda: heizt() != 'heating') if kennt else None, frei_zurueck=True)
            ls['laeufe'][-1]['meldet_fest'] = kennt and not (g.get('leistung') or {}).get('messung')   # TEST_FEST_V1
            ls['was'] = '%s heizt gerade: Die Temperatur geht kurz auf %s Grad herunter und dann zur\u00fcck.' % (ls['name'], sa.wert_text(z))
            return
        z = max(soll + (te._zahl((g.get('waerme') or {}).get('plus_k')) or 1.0), (raum if raum is not None else soll) + 2.0)
        z = math.ceil(z / st - 1e-9) * st
        z = z if hi is None else min(hi, z)
        if z <= (raum if raum is not None else soll) + 1e-6:
            raise KeinTest('Raum schon bei %s, mehr als %s geht nicht' % (raum, hi), 'Der Raum ist schon so warm, dass das Thermostat nicht mehr heizt. Der Test geht, wenn es k\u00fchler ist')
        lauf([(eid, z)], True, warte_s=ECHT_THERMO_S, folgt=(lambda: heizt() == 'heating') if kennt else None, frei_zurueck=True)
        ls['was'] = '%s stellt sich gleich auf %s Grad und heizt wirklich, danach geht die Temperatur zur\u00fcck auf %s Grad.' % (ls['name'], sa.wert_text(z), sa.wert_text(soll))

    def _lage_wp(self, name, g, W, ls, lauf, p, nenn, lauf_s):
        from basis import wp_ha as wh
        am = self.anlage_mod or __import__('basis.anlage', fromlist=['ziel'])
        if p is not None and p > max(ECHT_WP_AN_W, 0.2 * (nenn or 0.0)):
            raise KeinTest('die Waermepumpe laeuft (%.0f W)' % p, 'Die W\u00e4rmepumpe l\u00e4uft gerade. Der Test geht, sobald sie steht')
        lauf_s = lauf_s or wh.MIN_LAUF_MIN_VORGABE * 60.0
        if self.erneuern and self._wp_steht_an(name, g, W, ls, lauf, lauf_s):
            return
        try:
            nie = am.ziel('netz_fuer_wp') == 'nie'
        except Exception:
            nie = False
        netz = self._rolle_w('netz.w')
        if nie and not self.trotz and not (netz is not None and -netz >= 0.8 * (nenn or wh.LEISTUNG_OHNE_ANGABE_W)):
            raise KeinTest('kein Netzstrom fuer die Waermepumpe', 'In deinem Haus darf die W\u00e4rmepumpe keinen Netzstrom nehmen, und die Sonne reicht gerade nicht', ab=self.plan_ab(name, ('frei',)),
                           trotz=TROTZ_WP)
        G, F = wh.griffe(g)
        Z, R, f = wh.soll_werte(G, 'anheben', W, {})
        if f:
            raise KeinTest('Griff anheben: %s' % f, 'Die W\u00e4rmepumpe l\u00e4sst sich gerade nicht h\u00f6her stellen (%s)' % f)
        if not self.erneuern and self._steht_auf([(e, Z[e]) for e in R]):   # STEHT_SCHON_V1
            raise KeinTest('Griff anheben steht schon', 'Die W\u00e4rmepumpe steht schon auf dieser Einstellung, so zeigt der Test nichts. Stell sie am Ger\u00e4t auf Normalbetrieb. Ist sie das schon, ist '
                           'unter Konfigurieren die falsche Einstellung gew\u00e4hlt')
        lauf([(e, Z[e]) for e in R], True, warte_s=ECHT_ANLAUF_S, halten_s=lauf_s, frei_zurueck=True)
        ls['was'] = 'Die W\u00e4rmepumpe springt gleich wirklich an. Damit sie nicht zu kurz l\u00e4uft, dauert das %d Minuten. Danach regelt sie wieder selbst.' % round(lauf_s / 60.0)

    def _wp_steht_an(self, name, g, W, ls, lauf, lauf_s):
        """WP_STEHT_AN_V1 (Gesamtpruefung 24.12.2026): "Noch einmal testen", waehrend sie schon freigegeben ist -- einschalten zeigt dann nichts. Mit dem Griff sperren geht der Test
        in die Gegenrichtung: anhalten, Mindestpause, wieder frei. Ohne ihn geht er erst, wenn die App sie zurueckgestellt hat. -> True, wenn der Lauf feststeht"""
        from basis import wp_ha as wh, treiber_geraet as tg
        G, _F = wh.griffe(g)
        try:   # hebt sie die App gerade an, zaehlt "um 3 Grad hoeher" ab dem Grundwert, den ihr Treiber sich gemerkt hat, nicht ab dem Wert von jetzt
            with open(os.path.join(self.treiber_heim(), 'treiber', name, 'kanal.json'), encoding='utf-8') as fh:
                B = json.load(fh).get('basis')
        except Exception:   # noqa: BLE001 -- noch kein Kanal: dann hat die App auch nichts angehoben
            B = None
        B = B if isinstance(B, dict) else {}
        Z, R, f = wh.soll_werte(G, 'anheben', W, B)
        if f or not self._steht_auf([(e, Z[e]) for e in R]):
            return False
        Zs, Rs, fs = wh.soll_werte(G, 'sperren', W, B) if 'sperren' in G else ({}, [], 'ohne Griff sperren')
        if fs or self._steht_auf([(e, Zs[e]) for e in Rs]):
            raise KeinTest('Griff anheben steht schon, %s' % (fs or 'sperren steht auch'), 'Die W\u00e4rmepumpe ist gerade schon eingeschaltet, so zeigt der Test nichts. Er geht, sobald die App sie '
                           'wieder zur\u00fcckgestellt hat', ab=self.plan_ab(name, ('normal', 'gesperrt')))
        S = [tg._t((W.get(e.split('@', 1)[0]) or {}).get('last_changed')) for e in R]
        self._schutz_wartet(None if None in S else max(S), lauf_s, 'Die W\u00e4rmepumpe ist gerade erst eingeschaltet worden und soll eine Mindestzeit durchlaufen')
        pause_s = self._min_s(g, 'pause_min', W) or wh.MIN_PAUSE_MIN_VORGABE * 60.0
        ls['misst'] = False   # sie nimmt gerade keinen Strom auf (sonst ginge der Test nicht) oder niemand misst ihn: am Anhalten ist nichts zu messen
        lauf([(e, Zs[e]) for e in Rs], False, halten_s=pause_s)
        ls['was'] = 'Die W\u00e4rmepumpe ist gerade eingeschaltet. Die App h\u00e4lt sie gleich an und gibt sie nach %d Minuten Pause wieder frei. Danach regelt sie wieder nach Plan.' % round(pause_s / 60.0)
        return True

    def _lage_profil(self, name, g, W):
        """die Waermepumpe mit eigenem Ablauf: laufen laesst sie nur ihr Treiber (PROBE_V1), nie dieses Werkzeug. Ob es jetzt geht, sagt seine Regel selbst"""
        from basis import treiber_geraet as tg, geraet_satz as gs
        t = self.uhr()
        if (((self.app_weg().zustand().get('geraete') or {}).get(name)) or {}).get('scharf') is not True:
            return None   # laufen laesst sie nur ihr Treiber, und der stellt erst mit eingeschalteter Automatik: bis dahin der stille Test mit Vorbehalt
        if (W.get(tg.wp_kontakt(g)) or {}).get('state') == 'on':
            raise KeinTest('die Waermepumpe laeuft', 'Die W\u00e4rmepumpe l\u00e4uft gerade. Der Test geht, sobald sie steht und ihre Pause vorbei ist')
        dauer = int(min(60, max(1, math.ceil(tg._probe_ml(g, W, tg.wp_w(g, W, tg.wp_regel_holen()), t)))))
        try:
            with open(os.path.join(self.treiber_heim(), 'treiber', name, 'zustand.json'), encoding='utf-8') as f:
                Z = json.load(f)
        except Exception:
            Z = {}

        def iso(x):
            return rahmen.iso(dt.datetime.fromtimestamp(x, dt.timezone.utc).astimezone())
        E = tg.entscheide_wp(g, W, Z, t, probe={'art': 'wp', 'seit': iso(t), 'bis': iso(t + dauer * 60), 'seit_t': t, 'bis_t': t + dauer * 60, 'aktiv': True, 'trotz_sperre': self.trotz})
        pr = E.get('probe') or {}
        if pr.get('phase') != 'laeuft':
            haus, m, ab = (E.get('teile') or {}).get('probe_haus') is True, re.search(r'Pause bis (\d\d):(\d\d)', str(pr.get('grund'))), None
            if m:
                d = dt.datetime.fromtimestamp(t).replace(hour=int(m.group(1)), minute=int(m.group(2)), second=0, microsecond=0)
                ab = (d if d.timestamp() > t else d + dt.timedelta(days=1)).timestamp()
            raise KeinTest('Regel der Waermepumpe: %s' % (pr.get('grund') or E.get('grund')), 'Die W\u00e4rmepumpe darf gerade nicht anlaufen: %s' % gs.grund_klartext(pr.get('grund') or E.get('grund') or ''),
                           ab=self.plan_ab(name, ('frei',)) if haus else ab, trotz=TROTZ_WP if haus else None)
        misst = self.gemessen_w(g, 'wp') is not None
        return {'laeufe': [], 'misst': misst, 'ohne_messung': not misst, 'name': str(g.get('name') or 'Die W\u00e4rmepumpe'), 'dauer_s': dauer * 60.0 + ECHT_PROFIL_MEHR_S, 'probe_min': dauer,
                'was': 'Die W\u00e4rmepumpe springt gleich wirklich an. Damit sie nicht zu kurz l\u00e4uft, dauert das etwa %d Minuten. Danach regelt die App sie wieder nach Plan.' % dauer}

    def profil_fahren(self, name, g, E, schritt, sig):
        """gibt dem Treiber den befristeten Auftrag und sieht zu: angelaufen (gemessen), durchgelaufen, wieder aus"""
        from basis import geraet_satz as gs
        A, t0, max_w, lief, letzt, K, fertig = self.app_weg(), self.uhr(), 0.0, False, None, {}, False
        self.anzeige.los('7a')
        self.test_json_weg(name)   # der Treiber muss jetzt stellen duerfen
        try:
            A.probe(name, E['probe_min'], self.trotz)
            while self.uhr() - t0 < E['probe_min'] * 60.0 + ECHT_PROFIL_MEHR_S:
                self.schlaf(10.0)
                if sig:
                    raise Abbruch('Signal %s' % sig[0])
                na = rahmen.sperre_lesen(self.home).get('not_aus') or {}
                if na.get('art') == rahmen.NUR_ZEIGEN:
                    raise Abbruch('angehalten: %s' % na.get('grund'), 'Jemand hat die Steuerung w\u00e4hrend des Tests auf \u201eNur zeigen\u201c gestellt')
                try:
                    K = (((A.zustand().get('geraete') or {}).get(name) or {}).get('probe') or {}).get('kanal') or {}
                except Exception:
                    continue
                max_w, ph = max(max_w, self.gemessen_w(g, 'wp') or 0.0), K.get('phase')
                if ph == 'abgelehnt' and not lief and self.uhr() - t0 > ECHT_PROFIL_NEIN_S:
                    raise Abbruch('Treiber lehnt ab: %s' % K.get('grund'), gs.probe_klartext(K))
                if not lief and (max_w > ECHT_WP_AN_W or not E['misst']) and ph in ('laeuft', 'endet', 'fertig'):
                    lief = True
                    schritt('7a', 'laeuft nach %.0f s (%.0f W)' % (self.uhr() - t0, max_w), True, 'Die W\u00e4rmepumpe l\u00e4uft wirklich (%d W)' % round(max_w) if E['misst'] else 'Die W\u00e4rmepumpe ist eingeschaltet')
                    self.anzeige.los('7b')
                if ph == 'fertig' and self.uhr() - t0 > ECHT_PROFIL_NEIN_S:
                    fertig = True
                    break
                m = max(0, int(math.ceil((E['probe_min'] * 60.0 - (self.uhr() - t0)) / 60.0)))
                if lief and m != letzt:
                    letzt = m
                    self.anzeige.los('7b', 'Laufen lassen (noch %d min)' % m if m else 'Warten, bis sie wieder aus ist')
            if not lief:
                schritt('7a', 'nie angelaufen (hoechstens %.0f W, %s)' % (max_w, K.get('grund')), False, 'Der Befehl ist gegeben, aber die W\u00e4rmepumpe l\u00e4uft nicht an (%d W)' % round(max_w))
                raise Abbruch('die Waermepumpe laeuft nicht an')
            schritt('7b', 'Ende: %s (%s)' % (K.get('phase'), K.get('grund')), fertig, 'Durchgelaufen und wieder aus' if fertig else 'Sie ist nicht rechtzeitig wieder ausgegangen, bitte nachsehen')
            if not fertig:
                raise Abbruch('die Waermepumpe geht nicht aus')
        except BaseException:
            try:
                A.probe(name, None, False)   # Auftrag weg: der Treiber beendet einen Lauf nach dem Mindestlauf selbst
            except Exception as x:
                say('BEFUND: Auftrag nicht zurueckgenommen (%s) -- er endet von selbst nach %d min' % (rahmen.fehler_text(x, 80), E['probe_min']))
            raise

    def _lage_akku(self, g, b):
        n = b['probe'][0]
        w = self.akku_leistung(n)
        ls = {'laeufe': [], 'misst': w is not None, 'name': str(g.get('name') or 'Der Akku'), 'dauer_s': 180.0}
        ls['was'] = 'Der Akku h\u00f6rt gleich kurz auf zu %s und arbeitet danach weiter wie vorher.' % ('entladen' if n == 'halten' else 'laden')
        ls['ohne_messung'] = w is None
        G = b.get('griffe') or {}
        if w is None or (w >= WIRKUNG_AB_W and 'netzladen' not in G):
            return ls
        arbeitet = w >= WIRKUNG_AB_W   # GRIFF_MINUS_V1 (01.01.2027): das Laden aus dem Netz wird immer mitgeprueft -- an der falschen Richtung (Plus statt Minus) entlaedt er sonst die ganze Nacht
        ls['ohne_messung'], ls['offen'] = True, OFFEN_RUHT
        from basis import akku_ha as ak
        soc = self._rolle_w('akku.soc')
        if arbeitet:
            ls['offen'] = OFFEN_LADEN % ('sein Ladestand ist nicht lesbar' if soc is None else 'er ist gerade voll' if soc >= ECHT_VOLL_PCT else 'seine Ladeleistung misst kein Sensor')
        W = _WerteJetzt(self.ha)
        lade = self.akku_leistung('nicht_laden')
        if 'netzladen' in G and lade is not None and lade >= ECHT_LADE_W * 0.4:   # er laedt schon, meist mit Sonne: daran waere nicht zu sehen, ob der Befehl laedt oder entlaedt
            ls['offen'] = OFFEN_LADEN % 'er l\u00e4dt gerade schon'
        elif 'netzladen' in G and soc is not None and soc < ECHT_VOLL_PCT and lade is not None:
            Z, R, _teile, f = ak.soll_werte(G, {'ladeleistung_w': ECHT_LADE_W}, W)
            if not f and Z:
                ls['laden'], ls['ohne_messung'] = [(e, Z[e]) for e in R], False
                ls['was'] = ls['was'].replace(' und arbeitet danach weiter wie vorher.', '. Danach l\u00e4dt er etwa eine Minute wirklich, auch aus dem Netz, und arbeitet dann weiter wie vorher.') if arbeitet else 'Der Akku ruht gerade. Er l\u00e4dt gleich etwa eine Minute wirklich, auch aus dem Netz, und arbeitet danach weiter wie vorher.'
            elif f:
                ls['offen'] = OFFEN_LADEN % ('die Einstellung nimmt die Ladeleistung nicht an: %s' % str(f)[:120])
        return ls

    def lief_echt(self, name, g):
        """FS_ECHT_V1: hat der Treiber es schon einmal selbst gestartet, und es lief?"""
        from basis import treiber_geraet as tg
        try:
            with open(os.path.join(self.treiber_heim(), 'treiber', name, 'zustand.json'), encoding='utf-8') as f:
                return tg.fs_lief_echt(g, json.load(f))
        except Exception:   # noqa: BLE001
            return False

    def _lage_fernstart(self, name, g, b, W):
        """dieselben Fragen wie der Treiber (fernstart_lage, fs_nebenbei, fs_nummer): der Test startet genau dann, wenn auch die Automatik starten koennte"""
        from basis import treiber_geraet as tg
        sch, S = g.get('schalten') or {}, (g.get('schalten') or {}).get('status') or {}
        st = (W.get(b['status']) or {}).get('state')
        try:
            with open(os.path.join(self.treiber_heim(), 'treiber', name, 'zustand.json'), encoding='utf-8') as f:
                Z = json.load(f)
        except Exception:
            Z = {}
        M = Z.get('g_einmal') if isinstance(Z, dict) else None
        bis = tg.fs_eben_gesendet(os.path.join(self.treiber_heim(), 'treiber', name), Z, self.uhr())   # TEST_START_V1: ob es laeuft, sagt gleich der Status; hier zaehlt nur ein Befehl, der noch unterwegs sein kann
        if bis is not None:
            raise KeinTest('eben gestartet oder geweckt', 'Das Ger\u00e4t hat gerade erst einen Startbefehl bekommen. Bitte warte, ob es anl\u00e4uft', ab=bis)
        aktiv, bereit, lage = tg.fernstart_lage(g, W, self.gemessen_w(g, 'fernstart'), tg.FS_WACH_W)   # dieselbe Frage wie nach dem Start: was jetzt schon laeuft, wuerde sonst als Anlauf gelten
        if aktiv:
            raise KeinTest('laeuft (%s)' % lage, 'Das Ger\u00e4t l\u00e4uft gerade. Der Test geht, sobald es fertig ist')
        if str(st) == tg.FS_SMART:   # SMARTSTART_V1
            raise KeinTest('Status %s' % st, 'Am Ger\u00e4t ist schon ein sp\u00e4terer Start eingestellt. Der Test geht wieder, wenn es fertig ist oder du ihn dort abbrichst')
        bekannt = [str(x) for k, v in (('bereit', tg.FS_BEREIT), ('laeuft', tg.FS_LAEUFT), ('schlaf', tg.FS_SCHLAF)) for x in (S.get(k) or v)] + list(tg.FS_WACH) + list(tg.FS_ENDE) + list(tg.FS_AUS)
        if str(st) not in bekannt:
            raise KeinTest('Status %s ist keiner der eingetragenen Werte' % st, 'Der eingetragene Zustand meldet \u201e%s\u201c. Das passt zu keinem Zustand dieses Ger\u00e4ts, vielleicht ist der falsche '
                           'Sensor eingetragen' % sa.wert_text(st))
        P, nr, prog = tg.fs_programm(g), None, None
        fehlt = tg.fs_nebenbei(g, W)
        if tg.fs_schlaeft(g, W) or str(st) in tg.FS_AUS:
            raise KeinTest('Geraet aus (%s)' % st, 'Das Ger\u00e4t ist aus. Schalte es ein, w\u00e4hl ein Programm und schlie\u00df die T\u00fcr, dann geht der Test')
        if P:
            prog = (W.get(P['entity']) or {}).get('state')
            nr = tg.fs_nummer(g, prog)
            if nr is None:
                raise KeinTest('Programm %s ohne Nummer' % prog, 'Das gew\u00e4hlte Programm (%s) kann die App nicht starten. W\u00e4hl am Ger\u00e4t ein anderes' % sa.wert_text(prog))
            bereit = fehlt is None
        if not bereit or fehlt:
            raise KeinTest('nicht startbereit: %s' % (fehlt or lage), 'Das Ger\u00e4t ist nicht startbereit%s. W\u00e4hl ein Programm, schlie\u00df die T\u00fcr und schalte den Fernstart ein, dann geht der Test'
                           % (': %s' % fehlt if fehlt else ''))
        dom, dn, daten, f = tg.fs_befehl(g, nr)
        if f:
            raise KeinTest(f)
        try:
            da = {x['domain']: x['services'] for x in self.ha.json('/api/services')}
        except Exception:   # noqa: BLE001 -- ohne die Liste entscheidet der Start selbst
            da = None
        if da is not None and dn not in da.get(dom, {}):
            raise KeinTest('Dienst %s.%s fehlt' % (dom, dn), 'Home Assistant kennt den Startbefehl des Ger\u00e4ts nicht. Vielleicht ist seine Integration zu alt oder gerade nicht geladen')
        return {'laeufe': [], 'misst': True, 'name': str(g.get('name') or 'Das Ger\u00e4t'), 'dauer_s': 120.0, 'befehl': (dom, dn, daten), 'programm': prog,
                'was': '%s startet gleich wirklich%s und verbraucht Wasser und Strom. Das Programm l\u00e4uft danach ganz durch, stoppen kannst du es am Ger\u00e4t. Bitte vorher einr\u00e4umen.%s'
                       % (str(g.get('name') or 'Das Ger\u00e4t'), ' das Programm \u201e%s\u201c' % sa.wert_text(prog) if prog else '', ' Der geplante Start entf\u00e4llt dann.' if isinstance(M, dict) and M.get('phase') == 'wartet' else '')}

    # --- tun ---
    def _weiter(self, name, g, sig):
        """in jeder Wartezeit: Signal, Not-Aus und Sperren beenden den Lauf (zurueckgestellt wird danach immer); die Test-Sperre des Treibers lebt nur, solange dieser Test lebt"""
        if sig:
            raise Abbruch('Signal %s' % sig[0])
        na = rahmen.sperre_lesen(self.home).get('not_aus')
        if na:
            raise Abbruch('angehalten: %s' % na.get('grund'), 'Jemand hat die Steuerung w\u00e4hrend des Tests angehalten')
        sp = self.sperren_geraet(g)
        if sp:
            raise Abbruch('Sperre waehrend des Tests: %s' % '; '.join(sp), 'Eine Sperre des Ger\u00e4ts ist w\u00e4hrend des Tests dazugekommen')
        if self.uhr() - self._tj_um >= ECHT_SPERRE_S:
            self.test_json_schreiben(name)
            self._tj_um = self.uhr()

    def wer_war_es(self, eid, wert, ab, bis, sig=()):
        """WER_WAR_ES_V1 (30.12.2026, zweites Haus: eine eigene Automation schaltete waehrend des Tests dazwischen, der Test nannte sie nicht) -> der Name der Automation oder des
        Skripts, das eid zwischen ab (der Test hat gesendet) und bis (er merkt es) zuletzt auf wert gestellt hat, sonst ''. Home Assistant nennt es im Logbuch (gemessen an 2026.12: context_domain, context_name am
        Eintrag der Aenderung) und schreibt dort erst nach einigen Sekunden, darum bis WER_VERSUCHE mal. Eine geaenderte Solltemperatur steht nicht im Logbuch. Wirft nie, liest nur."""
        if self._feld(eid) == 'temperature' or self._feld(eid) == 'hvac_mode' and '@' not in eid:
            return ''
        z_ = lambda t: time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t))   # noqa: E731

        def drin(x):   # das Logbuch nimmt nur ganze Sekunden: genau zaehlt die Zeit am Eintrag, sonst gaelte unser eigenes Zurueckstellen gleich danach mit
            try:
                return ab <= dt.datetime.fromisoformat(str(x.get('when')).replace('Z', '+00:00')).timestamp() <= bis
            except ValueError:
                return False
        for i in range(WER_VERSUCHE):
            if sig:   # die App geht aus
                return ''
            try:
                L = self.ha.json('/api/logbook/%s?entity=%s&end_time=%s' % (z_(ab), eid.split('@', 1)[0], z_(bis + 1)))
                e = next((x for x in reversed(L) if isinstance(x, dict) and x.get('entity_id') == eid.split('@', 1)[0] and x.get('state') is not None and drin(x)), None)   # nur die letzte Aenderung zaehlt
                if e is not None and self.gleich(eid, e['state'], wert):
                    return sa.text_kurz(e.get('context_name'))[:80] if e.get('context_domain') in ('automation', 'script') else ''
            except Exception:   # noqa: BLE001 -- ohne Logbuch bleibt der Name weg
                return ''
            if i + 1 < WER_VERSUCHE:
                self.schlaf(3.0)
        return ''

    def fremder(self, eid, wert, text):
        """-> Abbruch. Wer es war, fragt der Test erst nach dem Zurueckstellen: das wartet auf nichts."""
        self._verdacht = (eid, wert, self._gesendet.get(eid, self._test_ab), self.uhr(), True)
        return Abbruch(text, 'Etwas anderes hat das Ger\u00e4t w\u00e4hrend des Tests verstellt')

    def _steht(self, setze):
        for eid, w in setze:
            try:
                z = self.lesen(eid)
            except Exception:
                continue   # kurz nicht erreichbar: kein Beweis fuer eine fremde Hand
            if not self.gleich(eid, z['wert'], w, z['attr']):
                raise self.fremder(eid, z['wert'], '%s steht jetzt auf %s statt %s' % (eid, z['wert'], w))

    def echt_fahren(self, name, g, art, E, ist, senden, schritt, sig, merke=lambda frueh, **mehr: None):
        """faehrt E['laeufe']: stellen, sehen, dass es folgt, halten, zurueck, sehen, dass es folgt. Abbruch, sobald etwas nicht stimmt."""
        self._tj_um = self.uhr()
        frei = E.get('stecker')

        def warte(bis_s, ziel, text, k, setze):
            t0, letzt = self.uhr(), None
            while True:
                if ziel is not None and ziel():
                    return True
                rest = bis_s - (self.uhr() - t0)
                if rest <= 0:
                    return False
                m = int(math.ceil(rest / 60.0))
                if text and m != letzt:
                    letzt = m
                    self.anzeige.los(k, text % ('noch %d min' % m if m > 1 else 'noch unter einer Minute'))
                self._weiter(name, g, sig)
                self._steht(setze)
                self.schlaf(min(3.0, max(0.5, rest)))
        for i, L in enumerate(E['laeufe']):
            nr, an, t0 = '7.%d' % (i + 1), L['an'], self.uhr()
            p0, soll_w = self.gemessen_w(g, art) if E['misst'] else None, L['soll_w']
            if E.get('frei_g'):   # FREIGABE_TEST_V1: messbar ist nur das Sperren, solange er heizt; nach dem Freigeben heizt er, wann der Wechselrichter will
                p0 = None if an or p0 is None or p0 < FREIGABE_HEIZT_W else p0
                soll_w = 0.5 * (p0 or 0.0) / len(E['laeufe'])   # gedrosselt heizt er mit wenig: am Vorher messen, nicht an der Nennleistung
            merke(t0 + L['schutz_s'], pause=not an)   # RUECKSTELL_V1: bis dahin haelt der Geraeteschutz, auch wenn der Test vorher endet
            for eid, w in L['setze']:
                self.anzeige.los(nr + 'a')
                g_, w_, d_ = senden(eid, w, ist[eid]['attr'])
                if not g_:
                    schritt(nr + 'a', '%s auf %s gesendet, zurueckgelesen %s' % (eid, w, w_), False, '%sgeschaltet, das Ger\u00e4t meldet %s' % (L['text'], sa.wert_text(w_)))
                    raise Abbruch('%s nicht zurueckgelesen' % eid)
            schritt(nr + 'a', '%s gesendet und zurueckgelesen' % ', '.join('%s = %s' % x for x in L['setze']), True, '%s%s: angekommen' % (L['text'], ('Freigegeben' if an else 'Gesperrt') if E.get('frei_g') else 'Eingeschaltet' if an else 'Ausgeschaltet'))
            t0 = self.uhr()
            misst = L['folgt'] or (p0 is not None)

            def folgt(an=an, p0=p0, L=L):
                if L['folgt'] is not None and L['folgt']():
                    return True
                p = self.gemessen_w(g, art) if p0 is not None else None
                self._p = p if p is not None else self._p
                return p is not None and (p - p0 >= soll_w if an else (p0 - p >= soll_w or p <= ECHT_MIN_W))
            self._p, gut = p0, None
            if not an and p0 is not None and p0 <= ECHT_MIN_W and not L['folgt']:   # stand an, zog aber nichts: am Aus ist nichts zu messen
                misst = False
            self.anzeige.los(nr + 'b')
            if misst:
                gut = warte(L['warte_s'], folgt, 'Warten, bis das Ger\u00e4t ' + ('wirklich l\u00e4uft' if an else 'wirklich aus ist') + ' (%s)', nr + 'b', L['setze'])
                zahl = '' if p0 is None or self._p is None else ' (%d W, vorher %d W)' % (round(self._p), round(p0))
                if gut:
                    schritt(nr + 'b', 'folgt nach %.0f s%s' % (self.uhr() - t0, zahl), True, ('Es l\u00e4uft wirklich' if an else 'Es ist wirklich aus') + zahl)
                elif L.get('meldet_fest'):   # TEST_FEST_V1: manche Klimageraete melden "heizt", sobald Heizen gewaehlt ist; der Befehl ist zurueckgelesen, mehr ist ohne Strommesser nicht zu sehen
                    schritt(nr + 'b', 'meldet weiter heating, niemand misst', None, 'Der Befehl ist angekommen. Ob es wirklich aufh\u00f6rt zu heizen, misst hier kein Sensor')
                    E['ohne_messung'], E['offen'] = True, OFFEN_FEST
                elif frei:
                    schritt(nr + 'b', 'am Stecker keine Aufnahme%s' % zahl, None, 'Der Strom ist an, die Maschine zieht gerade keinen')
                    E['ohne_messung'] = True
                else:
                    merke(None)   # gemessen: es hat gar nicht umgeschaltet, da haelt kein Schutz
                    schritt(nr + 'b', 'folgt nicht nach %.0f s%s' % (self.uhr() - t0, zahl), False, ('Der Befehl kommt an, aber das Ger\u00e4t l\u00e4uft nicht an' + zahl + satt_satz(g) if an else 'Der Befehl kommt an, aber das Ger\u00e4t geht nicht aus' + zahl))
                    raise Abbruch('%s: das Geraet folgt nicht' % nr)
            else:
                schritt(nr + 'b', 'keine Messung', None, ('Er darf heizen, wann es passt' if an else 'Er heizt gerade nicht, am Sperren ist nichts zu messen' if E['misst'] else 'Ob er ausgeht, misst hier kein Sensor') if E.get('frei_g') else 'Ob es folgt, misst hier kein Sensor')
                E['ohne_messung'] = True
            self.anzeige.los(nr + 'c')
            warte(L['halten_s'] - (self.uhr() - t0), None, (('Kurz freigegeben lassen' if an else 'Kurz gesperrt lassen') if E.get('frei_g') else 'Laufen lassen' if an else 'Kurz aus lassen') + ' (%s)', nr + 'c', L['setze'])
            schritt(nr + 'c', 'gehalten %.0f s' % (self.uhr() - t0), True, '%s: %s' % (('Freigegeben' if an else 'Gesperrt') if E.get('frei_g') else 'Gelaufen' if an else 'Aus gewesen', _dauer_min(self.uhr() - t0)))
            self.anzeige.los(nr + 'd')
            p1 = self.gemessen_w(g, art) if gut and not L['frei_zurueck'] and p0 is not None else None
            for eid, _w in reversed(L['setze']):
                g_, w_, d_ = senden(eid, ist[eid]['wert'], ist[eid]['attr'])
                if not g_:
                    schritt(nr + 'd', '%s zurueck, zurueckgelesen %s' % (eid, w_), False, 'Zur\u00fcckgestellt, das Ger\u00e4t meldet %s' % sa.wert_text(w_))
                    raise Abbruch('%s nicht zurueck' % eid)
            merke(None)
            zur = [(e, ist[e]['wert']) for e, _w in L['setze']]
            if p1 is not None and an:
                ok_ = warte(ECHT_FOLGT_S, lambda: (self.gemessen_w(g, art) if self.gemessen_w(g, art) is not None else p1) <= max(p0 + ECHT_MIN_W, p1 - L['soll_w']), 'Warten, bis das Ger\u00e4t wieder aus ist (%s)', nr + 'd', zur)
                schritt(nr + 'd', 'zurueck, Aufnahme faellt: %s' % ok_, ok_, 'Wieder aus, es zieht keinen Strom mehr' if ok_ else 'Ausgeschaltet, das Ger\u00e4t zieht aber weiter Strom')
                if not ok_:
                    raise Abbruch('%s: das Geraet geht nicht wieder aus' % nr)
            else:
                schritt(nr + 'd', 'zurueck auf %s' % ', '.join('%s = %s' % x for x in zur), True, 'Zur\u00fcck auf den Stand von vorher')

    def fernstart_fahren(self, name, g, b, E, schritt, sig):
        """drueckt genau einmal und wartet, bis das Geraet wirklich laeuft; danach laeuft das Programm ohne die App zu Ende"""
        from basis import treiber_geraet as tg
        self._tj_um = self.uhr()
        self.anzeige.los('7a')
        dom, dn, daten = E['befehl']
        self._weiter(name, g, sig)
        try:   # der Treiber ruht erst jetzt: hat er oder ein Mensch in der Zwischenzeit gestartet, umgewaehlt oder die Tuer geoeffnet?
            neu = self._lage_fernstart(name, g, b, _WerteJetzt(self.ha))
        except KeinTest as x:
            raise Abbruch('vor dem Start: %s' % x, x.klar)
        if neu['befehl'] != E['befehl']:
            raise Abbruch('Programm gewechselt: %s statt %s' % (neu['programm'], E['programm']), 'Am Ger\u00e4t ist inzwischen ein anderes Programm gew\u00e4hlt. Bitte noch einmal testen')
        um = self.uhr()

        def halte_fest(**mehr):   # TEST_START_V1
            rahmen.atomar(os.path.join(self.treiber_heim(), 'treiber', name, tg.FS_TEST_START), dict({'fassung': 'TEST_START_V1', 'um': um}, **mehr))
        halte_fest()   # vor dem Senden: endet der Test danach irgendwie, sendet der Treiber nie noch einmal
        try:
            self.ha.dienst(dom, dn, daten)
            offen = None
        except OSError as x:   # START_ANTWORT_V1 (wie WECK_ANTWORT_V1, 24.12.: Zeit abgelaufen und HTTP 500, die Maschine reagierte trotzdem): ob es laeuft, sagt das Geraet
            if 400 <= (getattr(x, 'code', None) or 0) < 500:   # Home Assistant hat den Befehl abgelehnt, er ging nicht hinaus
                halte_fest(kein_lauf=self.uhr())   # eine neue Wahl am Geraet darf sofort wieder starten
                raise Abbruch('Start abgelehnt: %s' % rahmen.fehler_text(x, 80), 'Home Assistant hat den Start abgelehnt, das Ger\u00e4t ist nicht gestartet')
            offen = str(x)[:40]
        schritt('7a', '%s.%s gesendet%s' % (dom, dn, '' if offen is None else ', ohne Bestaetigung: %s' % offen), True, 'Start gesendet' if offen is None else 'Start gesendet, Home Assistant hat ihn nicht best\u00e4tigt')
        t0 = self.uhr()
        self.anzeige.los('7b')
        try:
            while True:
                W = _WerteJetzt(self.ha)
                aktiv, _b, lage = tg.fernstart_lage(g, W, self.gemessen_w(g, 'fernstart'), tg.FS_WACH_W)
                if aktiv:
                    halte_fest(lief=self.uhr())   # TEST_LIEF_V1: sonst haelt der Treiber die naechste Waesche drei Stunden lang fuer diesen Lauf
                    break
                if self.uhr() - t0 > tg.FS_ANLAUF_S:
                    halte_fest(kein_lauf=self.uhr())   # zehn Minuten zugesehen: ab jetzt darf eine neue Wahl am Geraet wieder starten
                    schritt('7b', 'kein Lauf nach %.0f s (%s)' % (self.uhr() - t0, lage), False, 'Der Start ist gesendet, aber das Ger\u00e4t l\u00e4uft nicht an. Bitte dort nachsehen')
                    raise Abbruch('das Geraet laeuft nicht an')
                self._weiter(name, g, sig)
                self.schlaf(5.0)
        except Exception as x:
            raise Abbruch(str(x)[:120] if isinstance(x, Abbruch) else rahmen.fehler_text(x, 120), '%sDer Start war schon gesendet: L\u00e4uft das Ger\u00e4t nicht, starte es bitte von Hand, die App tut es %d Stunden lang nicht' % (x.klar + '. ' if getattr(x, 'klar', None) else '', tg.FS_NACH_S // 3600))   # TEST_START_V1
        schritt('7b', 'laeuft nach %.0f s (%s)' % (self.uhr() - t0, lage), True,
                'Das Ger\u00e4t l\u00e4uft wirklich. Nicht dabei: %sdie Nachricht aufs Handy, sie kommt erst beim Einplanen' % ('das Aufwecken, wenn es sich ausgeschaltet hat, und ' if (g.get('schalten') or {}).get('wecken') else ''))

    def akku_laden(self, name, g, E, ist, senden, schritt, sig):
        """der Akku ruhte: er laedt kurz mit kleiner Leistung, und die Messung muss es zeigen"""
        self._tj_um = self.uhr()
        self.anzeige.los('7a')
        gesetzt = []
        vor = self.akku_leistung('nicht_laden')
        if vor is not None and vor >= ECHT_LADE_W * 0.4:   # GRIFF_MINUS_V1: inzwischen laedt er schon von selbst -- daran waere nicht zu sehen, was der Befehl tut
            E['ohne_messung'], E['offen'] = True, OFFEN_LADEN % 'er l\u00e4dt gerade schon'
            schritt('7a', 'Laden nicht geprueft: er laedt schon mit %.0f W' % vor, None, 'Der Akku l\u00e4dt gerade schon von selbst. Ob er auch aus dem Netz l\u00e4dt, ist daran nicht zu sehen')
            return
        for eid, w in E['laden']:
            if eid not in ist:
                raise Abbruch('Laden: %s ist nicht gesichert' % eid)
            gesetzt.append(eid)
            g_, w_, _d = senden(eid, w, ist[eid]['attr'])
            if not g_:
                schritt('7a', '%s auf %s, zurueckgelesen %s' % (eid, w, w_), False, 'Laden kurz einschalten: das Ger\u00e4t meldet %s' % sa.wert_text(w_))
                raise Abbruch('Laden: %s nicht zurueckgelesen' % eid)
        t0, w = self.uhr(), None
        while self.uhr() - t0 < WIRKUNG_WARTE_S:
            w = self.akku_leistung('nicht_laden')
            if w is not None and w >= ECHT_LADE_W * 0.4:
                break
            self._weiter(name, g, sig)
            self.schlaf(3.0)
        gut = w is not None and w >= ECHT_LADE_W * 0.4
        schritt('7a', 'Laden: %s W nach %.0f s' % ('?' if w is None else '%.0f' % w, self.uhr() - t0), gut if w is not None else None,
                'Der Akku l\u00e4dt wirklich (%d W)' % round(w) if gut else 'Ob der Akku l\u00e4dt, misst hier kein Sensor' if w is None else 'Der Befehl kommt an, aber der Akku l\u00e4dt nicht (%d W)%s' % (round(w), '. Gibt er stattdessen Strom ab, sind bei der Einrichtung Plus und Minus vertauscht' if any((te._zahl((ist[e_].get('attr') or {}).get('min')) or 0) < 0 for e_, _w in E['laden']) else ''))
        for eid in reversed(gesetzt):
            g_, w_, _d = senden(eid, ist[eid]['wert'], ist[eid]['attr'])
            if not g_:
                raise Abbruch('%s nicht zurueck' % eid)
        if w is not None and not gut:
            raise Abbruch('Laden steht, der Akku folgt nicht')


class Lauf(EchtTeil):
    """ein Test; ha: zustand/dienst wie basis.ha.HA; anlage_mod: basis.anlage (oder Attrappe); home: das HOME (treiber/, einrichtung/)"""

    def __init__(self, ha, anlage_mod, home, uhr=None, schlaf=None, prozesse=None):
        self.ha, self.anlage_mod, self.home = ha, anlage_mod, home
        self.uhr, self.schlaf = uhr or time.time, schlaf or time.sleep
        self.prozesse = prozesse or self._pgrep
        self.ende = None
        self.anzeige = sa.Anzeige(stumm=True)   # SCHALT_TEST_V1: laut nur in der App (main)
        self._test_ab = None   # WER_WAR_ES_V1: seit wann dieser Test laeuft
        self._verdacht, self._gesendet = None, {}   # WER_WAR_ES_V1: (entity, gelesener Wert, gesendet, gemerkt, sicher etwas anderes); {entity: wann zuletzt gesendet}
        self.felder = {}   # UNVERAENDERT_TEST_V1: {entity: 'operation_mode' | 'temperature'} je Test, aus dem Block
        self.stelljournal, self.stellweg_name, self.gelesen_zuletzt, self.eintraege = None, None, {}, {}   # STELLJOURNAL_V1
        self.erneuern = False   # ERNEUERN_V1: True nur mit --erneuern (der Motor der App setzt es fuer ein scharfes Geraet)

    # --- Lesen und Schreiben an der Entity ---
    def _feld(self, eid):
        """GRIFF_MODUS_V1: <entity>@modus ist die Betriebsart eines climate/water_heater (auch fuer --zurueck aus der Sicherung)"""
        if isinstance(eid, str) and eid.endswith('@modus'):
            return 'hvac_mode' if eid.startswith('climate.') else 'operation_mode'
        return self.felder.get(eid)

    def _art(self, eid):
        f = self._feld(eid)   # UNVERAENDERT_TEST_V1: water_heater/climate -- Betriebsart (Zustand) oder Solltemperatur (Attribut)
        if f is not None:
            return 'zahl' if f == 'temperature' else 'auswahl'
        return te.ARTEN.get(eid.split('.', 1)[0])

    def lesen(self, eid):
        r = self._lesen(eid)
        self.gelesen_zuletzt[eid] = r   # STELLJOURNAL_V1: der Wert vor dem naechsten Stellen
        return r

    def _lesen(self, eid):
        z = self.ha.zustand(eid.split('@', 1)[0])
        if not isinstance(z, dict):
            raise IOError('Entity %s fehlt in HA' % eid)
        st = z.get('state')
        if st in (None, 'unavailable', 'unknown'):
            raise IOError('Entity %s steht auf %s' % (eid, st))
        a = z.get('attributes') if isinstance(z.get('attributes'), dict) else {}
        art = self._art(eid)
        if self.felder.get(eid) == 'temperature':   # UNVERAENDERT_TEST_V1: die Solltemperatur steht im Attribut
            w = te._zahl(a.get('temperature'))
            if w is None:
                raise IOError('%s nennt keine Solltemperatur (steht auf %s)' % (eid, st))
            return {'wert': w, 'attr': dict(a, step=a.get('target_temp_step'), min=a.get('min_temp'), max=a.get('max_temp'))}
        if art == 'zahl':
            w = te._zahl(st)
            if w is None:
                raise IOError('Zahl %s steht auf %s' % (eid, st))
        elif art == 'schalter':
            if st not in ('on', 'off'):
                raise IOError('Schalter %s steht auf %s' % (eid, st))
            w = st
        else:
            w = st
        return {'wert': w, 'attr': a}

    def gleich(self, eid, a, b, attr=None):
        if self._art(eid) == 'zahl':
            x, y = te._zahl(a), te._zahl(b)
            st = te._zahl((attr or {}).get('step')) or 0
            return x is not None and y is not None and abs(x - y) <= max(1e-6, st / 2.0 - 1e-9)
        return a is not None and str(a) == str(b)

    # --- STELLJOURNAL_V1: was der Test stellt, sieht der Nutzer in der App (der Motor nennt den Ordner in ES_STELLT; sonst stumm). Wirft nie. ---
    def _journal(self, eid, wert, ok, fehler=None):
        try:
            if self.stelljournal is None or self.stellweg_name is None:
                return
            v = self.gelesen_zuletzt.get(eid) or {}
            a = v.get('attr') or {}
            f = self._feld(eid)
            self.eintraege[eid] = self.stelljournal.eintrag(self.stellweg_name, 'ha', eid.split('@', 1)[0], f or ('kontakt' if self._art(eid) == 'schalter' else 'wert'), v.get('wert'), wert, ok=ok, fehler=fehler,
                                                            name=a.get('friendly_name'), einheit='\u00b0C' if f == 'temperature' else a.get('unit_of_measurement'), test=True)
        except Exception:   # noqa: BLE001
            pass

    def _nachlese(self, eid, ist):
        i = self.eintraege.pop(eid, None)
        if i is not None:
            self.stelljournal.gelesen(i, ist)

    def schreiben(self, eid, wert):
        try:
            self._schreiben(eid, wert)
        except Exception as x:
            self._journal(eid, wert, False, rahmen.fehler_text(x, 80))
            raise
        self._journal(eid, wert, True)

    def _schreiben(self, eid, wert):
        art, dom = self._art(eid), eid.split('.', 1)[0]
        f = self._feld(eid)
        if f is not None:   # UNVERAENDERT_TEST_V1
            self.ha.dienst(dom, 'set_temperature' if f == 'temperature' else 'set_hvac_mode' if f == 'hvac_mode' else 'set_operation_mode', {'entity_id': eid.split('@', 1)[0], f: wert})
        elif art == 'schalter':
            self.ha.dienst(dom, 'turn_' + wert, {'entity_id': eid})
        elif art == 'zahl':
            self.ha.dienst(dom, 'set_value', {'entity_id': eid, 'value': wert})
        else:
            self.ha.dienst(dom, 'select_option', {'entity_id': eid, 'option': wert})

    def zurueck(self, eid, wert, attr):
        """zuruecklesen bis ZURUECK_WARTE_S -> (gleich, ist, dauer_s)"""
        t0 = self.uhr()
        while True:
            ist = self.lesen(eid)['wert']
            if self.gleich(eid, ist, wert, attr):
                self._nachlese(eid, ist)
                return True, ist, self.uhr() - t0
            if self.uhr() - t0 >= ZURUECK_WARTE_S:
                self._nachlese(eid, ist)
                return False, ist, self.uhr() - t0
            self.schlaf(1.0)

    # --- Akku: spaete Einstellungen, Knopf, Wirkung ---
    def spaet(self, b, eid):
        """SPAET_V1: steht in einem Griff davor ein Oeffner, der lesbar ist? (wie basis/akku_ha.py)"""
        try:
            from basis import akku_ha as ak
            for o in ak.oeffner(b.get('griffe') or {}, eid):
                try:
                    self.lesen(o)
                    return True
                except Exception:
                    continue
        except Exception:
            pass
        return False

    def warte_da(self, eid, max_s):
        """-> gelesener Wert, None = da, aber ohne Wert ('unknown'); wirft, wenn sie nicht kommt"""
        t0 = self.uhr()
        while True:
            try:
                return self.lesen(eid)
            except Exception:
                z = self.ha.zustand(eid)
                if self.uhr() - t0 >= max_s:
                    if isinstance(z, dict) and z.get('state') == 'unknown':
                        return None
                    raise
            self.schlaf(1.0)

    def druecken(self, knoepfe):   # KNOPF_V1
        for k in knoepfe:
            self.ha.dienst(k.split('.', 1)[0], 'press', {'entity_id': k})

    def akku_leistung(self, griff):
        """WIRKUNG_TEST_V1: -> W, die der Griff abstellen soll (halten: Abgabe, nicht_laden: Aufnahme), oder None (nicht gemessen)"""
        ro = 'akku.entlade_w' if griff == 'halten' else 'akku.lade_w'
        try:
            from basis import norm
            am = self.anlage_mod or __import__('basis.anlage', fromlist=['ent'])
            z = self.ha.zustand(am.ent(ro))
            w = te._zahl((z or {}).get('state'))
            u = ((z or {}).get('attributes') or {}).get('unit_of_measurement') or 'W'
            w = w if w is None or u == 'W' else norm.umrechnen(w, u, 'W')
            return None if w is None else w * (am.faktor(ro) if hasattr(am, 'faktor') else 1)
        except Exception:
            return None

    # --- Test-Datei und Treiber ---
    def treiber_heim(self):   # APP_MOTOR_V1: --treiber-heim (App: das Kettenheim), sonst HOME
        return (getattr(self, 'heim_treiber', None) if APP_MOTOR else None) or self.home

    def test_pfad(self, name):
        return os.path.join(self.treiber_heim(), 'treiber', name, 'test.json')

    def test_json_schreiben(self, name):
        p = self.test_pfad(name)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        j = dt.datetime.fromtimestamp(self.uhr(), dt.timezone.utc).astimezone().replace(microsecond=0)
        rahmen.atomar(p, {'fassung': FASSUNG, 'stellweg': name, 'von': j.isoformat(), 'bis': (j + dt.timedelta(minutes=BIS_MIN)).isoformat(),
                          'pid': os.getpid(), 'steller': te.STELLER})

    def test_json_weg(self, name):
        try:
            os.remove(self.test_pfad(name))
        except OSError:
            pass
        return not os.path.exists(self.test_pfad(name))

    def _pgrep(self):
        try:
            r = subprocess.run(['pgrep', '-f', 'treiber_entity.py'], capture_output=True, text=True, timeout=10)
        except (OSError, subprocess.SubprocessError):
            return ['pgrep nicht lesbar']
        return [x for x in r.stdout.split() if x.strip() and int(x) != os.getpid()]

    def sperre_frei(self, name):
        import fcntl
        p = os.path.join(self.treiber_heim(), 'treiber', 'sperre_%s.lock' % rahmen._sauber_name('ha_entity_' + rahmen._sauber_name(name)))
        if not os.path.exists(p):
            return True
        try:
            with open(p, 'a') as fh:
                fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
                fcntl.flock(fh, fcntl.LOCK_UN)
            return True
        except BlockingIOError:
            return False

    def warte_treiber(self, name):
        t0 = self.uhr()
        while True:
            lf, fr = self.prozesse(), self.sperre_frei(name)
            if not lf and fr:
                return 'kein Treiber-Prozess, Geraete-Sperre frei (nach %.0f s)' % (self.uhr() - t0)
            if self.uhr() - t0 > WARTE_TREIBER_S:
                raise Abbruch('Treiber laeuft noch (%s, Sperre %s nach %.0f s)' % (lf[:3], 'frei' if fr else 'belegt', WARTE_TREIBER_S))
            self.schlaf(1.0)

    def treiber_pruefen(self):
        """der Treiber traegt TEST_SPERRE_V1 mit Schalter an, und seine eigene Pruefung erkennt eine Test-Datei"""
        p = te.__file__
        t = open(p, encoding='ascii').read()
        if '# TEST_SPERRE_V1' not in t or not any(z.startswith('TEST_SPERRE = True') for z in t.splitlines()):
            raise KeinTest('basis/treiber_entity.py: TEST_SPERRE_V1 fehlt oder ist aus -- der Treiber wuerde waehrend des Tests weiter stellen')
        d = tempfile.mkdtemp(prefix='sth_probe_')
        try:
            j = dt.datetime.now(dt.timezone.utc)
            rahmen.atomar(os.path.join(d, 'test.json'), {'fassung': FASSUNG, 'stellweg': 'probe', 'bis': (j + dt.timedelta(minutes=5)).isoformat()})
            gilt, _t = te.test_sperre('probe', d, j)
        finally:
            import shutil
            shutil.rmtree(d, ignore_errors=True)
        if not gilt:
            raise KeinTest('die Test-Sperre des Treibers erkennt die Test-Datei nicht')
        return 'Treiber traegt TEST_SPERRE_V1, Schalter an, erkennt die Test-Datei'

    # --- Vorbedingungen und Plan ---
    def vorbedingungen(self, name, b_roh):
        try:
            sw = self.anlage_mod.stellweg(name)
        except Exception as e:
            raise KeinTest('Standort kennt den Stellweg %s nicht (%s)' % (name, rahmen.fehler_text(e, 100)))
        if sw.get('steller') != te.STELLER:
            raise KeinTest('Steller am Standort ist %s, nicht %s' % (sw.get('steller'), te.STELLER))
        g_ = sw.get('geraet')   # DING_NUR_STANDORT_V1
        if isinstance(g_, dict) and b_roh != g_:
            raise KeinTest('der Stellweg %s traegt seine Beschreibung am Standort -- die uebergebene weicht ab; getestet wird nur die Entity des Standorts (ohne --ding)' % name)
        normal = (sw.get('normal') or {}).get('wort')
        b, g = te.beschreibung_pruefen(b_roh, normal)
        if b is None:
            raise KeinTest(g)
        eid = b['entity'] if b.get('entity') else self.anlage_mod.ent(b['rolle'])
        if self._art(eid) is None:
            raise KeinTest('Entity %s ist von keiner stellbaren Art' % eid)
        texte = [self.treiber_pruefen()]
        try:
            ist = self.lesen(eid)
        except Exception as e:
            raise KeinTest('Entity nicht lesbar: %s -- tot ist nie "nichts zu sichern"' % rahmen.fehler_text(e, 120))
        return b, eid, normal, ist, texte

    def harmlos(self, b, eid, normal, ist):
        """-> (wert, None) oder (None, Grund zum Ueberspringen)"""
        art = self._art(eid)
        if art == 'schalter':
            return None, 'Schalter: ein Aus und wieder An verletzt die Mindestpause, ein An ist nie harmlos -- der Weg ist mit unveraendert bewiesen'
        nz = b['woerter'][normal]
        if self.gleich(eid, ist['wert'], nz, ist['attr']):
            return None, 'Ist = Normalwert %s -- nichts Harmloses zu setzen' % nz
        if art == 'auswahl' and nz not in (ist['attr'].get('options') or []):
            return None, 'Normalwert %s fehlt in der Auswahl' % nz
        if art == 'zahl':
            mi, ma = te._zahl(ist['attr'].get('min')), te._zahl(ist['attr'].get('max'))
            if mi is None or ma is None or not mi <= te._zahl(nz) <= ma:
                return None, 'Normalwert %s ausserhalb min/max der Entity' % nz
            nz = te._zahl(nz)
        return nz, None

    # --- Ablauf ---
    def test(self, name, b_roh, ausfuehren, bericht_ordner):
        say('STELLWEG-TEST %s (%s) %s' % (name, STAND, 'AUSFUEHREN' if ausfuehren else 'nur pruefen'))
        try:
            b, eid, normal, ist, texte = self.vorbedingungen(name, b_roh)
        except KeinTest as e:
            say('KEIN TEST: %s' % e)
            return 1
        for t in texte:
            say('  Vorbedingung: %s' % t)
        h, hg = self.harmlos(b, eid, normal, ist)
        say('  Entity %s (%s) steht auf %s; harmlos: %s' % (eid, self._art(eid), ist['wert'], h if hg is None else 'uebersprungen (%s)' % hg))
        if not ausfuehren:
            say('ERGEBNIS NUR PRUEFEN: Vorbedingungen erfuellt -- mit --ausfuehren: test.json, sichern, unveraendert, harmlos, zurueckstellen')
            return 0
        stempel = dt.datetime.fromtimestamp(self.uhr(), dt.timezone.utc).astimezone().strftime('%Y%m%d_%H%M%S')
        basis = os.path.join(bericht_ordner, '%s_%s' % (stempel, name))
        B = {'fassung': FASSUNG, 'stand': STAND, 'stellweg': name, 'steller': te.STELLER, 'entity': eid,
             'geprueft_am': dt.datetime.fromtimestamp(self.uhr(), dt.timezone.utc).astimezone().isoformat(timespec='seconds'), 'schritte': []}
        sig = []

        def _sig(n, _f):
            sig.append(n)
        alt = {}
        for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
            try:
                alt[s] = signal.signal(s, _sig)
            except ValueError:
                pass
        gesichert, rc, befund, geschrieben = None, 0, None, False
        zuletzt = [None]   # FREMD_TEST_V1: der Wert, den der Test zuletzt gesendet hat
        t_start = self.uhr()

        def schritt(nr, text, ok):
            B['schritte'].append({'nr': nr, 'ok': ok, 'zeit_s': round(self.uhr() - t_start, 1), 'text': str(text)[:300]})
            say('SCHRITT %s: %s -- %s' % (nr, {True: 'ok', False: 'FEHLER', None: 'uebersprungen'}[ok], text))
            if sig:
                raise Abbruch('Signal %s' % sig[0])
            if self.uhr() - t_start > GESAMT_S:
                raise Abbruch('Gesamtfrist %.0f s' % GESAMT_S)
        try:
            try:
                self.test_json_schreiben(name)
                schritt(0, 'test.json bis +%d min; %s' % (BIS_MIN, self.warte_treiber(name)), True)
                ist = self.lesen(eid)
                gesichert = {'fassung': FASSUNG, 'stand': STAND, 'stellweg': name, 'entity': eid, 'wert': ist['wert'],
                             'gesichert_am': B['geprueft_am']}
                os.makedirs(bericht_ordner, exist_ok=True)
                rahmen.atomar(basis + '_sicherung.json', gesichert)
                say('RUECKWEG: python3 -B %s --zurueck %s --ausfuehren' % (os.path.abspath(__file__), basis + '_sicherung.json'))
                schritt(1, 'gesichert: %s = %s' % (eid, ist['wert']), True)
                geschrieben = True
                t0 = self.uhr()
                zuletzt[0] = ist['wert']   # FREMD_TEST_V1
                self.schreiben(eid, ist['wert'])
                g_, w_, d_ = self.zurueck(eid, ist['wert'], ist['attr'])
                schritt(2, 'unveraendert %s gesendet, zurueckgelesen %s nach %.1f s' % (ist['wert'], w_, d_), g_)
                if not g_:
                    raise Abbruch('unveraendert nicht zurueckgelesen')
                if hg is None:
                    zuletzt[0] = h   # FREMD_TEST_V1
                    self.schreiben(eid, h)
                    g_, w_, d_ = self.zurueck(eid, h, ist['attr'])
                    schritt(3, 'harmlos %s gesendet' % h, True)
                    schritt(4, 'zurueckgelesen %s nach %.1f s (seit dem ersten Senden %.1f s)' % (w_, d_, self.uhr() - t0), g_)
                    if not g_:
                        raise Abbruch('harmlos nicht zurueckgelesen')
                else:
                    schritt(3, hg, None)
                    schritt(4, 'kein harmloser Wert gesetzt', None)
            except (Abbruch, Exception) as e:
                befund = 'ABBRUCH: %s' % rahmen.fehler_text(e, 160)
                rc = 1
                say(befund)
            # 5 zurueckstellen (immer, wenn gesichert)
            fremd = None
            if gesichert is not None and geschrieben:   # FREMD_TEST_V1: erst lesen
                try:
                    w0 = self.lesen(eid)['wert']
                    if not self.gleich(eid, w0, zuletzt[0], ist['attr']) and not self.gleich(eid, w0, gesichert['wert'], ist['attr']):
                        fremd = w0
                except Exception:
                    fremd = None   # nicht lesbar: zurueckstellen wie sonst (scheitert es, rc 2)
            if fremd is not None:   # FREMD_TEST_V1
                B['schritte'].append({'nr': 5, 'ok': None, 'text': 'fremde Aenderung (steht auf %s, zuletzt gesetzt %s) -- nichts zurueckgestellt' % (fremd, zuletzt[0])})
                say('SCHRITT 5: uebersprungen -- fremde Aenderung waehrend des Tests (steht auf %s, zuletzt gesetzt %s, gesichert %s) -- nichts gesendet'
                    % (fremd, zuletzt[0], gesichert['wert']))
                befund = befund or 'fremde Aenderung waehrend des Tests'
                rc = max(rc, 1)
            elif gesichert is not None and geschrieben:
                try:
                    self.schreiben(eid, gesichert['wert'])
                    g_, w_, d_ = self.zurueck(eid, gesichert['wert'], ist['attr'])
                except Exception as e:
                    g_, w_, d_ = False, 'Fehler %s' % rahmen.fehler_text(e, 80), 0.0
                B['schritte'].append({'nr': 5, 'ok': g_, 'text': 'zurueckgestellt auf %s, zurueckgelesen %s nach %.1f s' % (gesichert['wert'], w_, d_)})
                say('SCHRITT 5: %s -- zurueckgestellt auf %s, gelesen %s' % ('ok' if g_ else 'FEHLER', gesichert['wert'], w_))
                if not g_:
                    say('BEFUND: Zurueckstellen gescheitert -- Rueckweg: python3 -B %s --zurueck %s --ausfuehren; test.json bleibt bis +%d min'
                        % (os.path.abspath(__file__), basis + '_sicherung.json', BIS_MIN))
                    rc = 2
            if rc != 2:
                self.test_json_weg(name)
            if sig and rc == 0:
                rc = 1
            B['ergebnis'] = 'bestanden' if rc == 0 else ('ABBRUCH' if rc == 1 else 'ZURUECKSTELLEN GESCHEITERT')
            B['befund'] = befund
            os.makedirs(bericht_ordner, exist_ok=True)
            rahmen.atomar(basis + '_bericht.json', B)
            with open(basis + '_bericht.txt', 'w') as f:
                f.write('\n'.join(ZEILEN) + '\n')
            say('SCHRITT 6: test.json %s, Bericht %s' % ('weg' if rc != 2 else 'bleibt', basis + '_bericht.json'))
            say('ERGEBNIS %s' % ('OK -- bestanden' if rc == 0 else B['ergebnis']))
            return rc
        finally:
            for s, hd in alt.items():
                signal.signal(s, hd)

    def zurueck_aus(self, pfad, ausfuehren):
        s, g = rahmen.json_lesen(pfad)
        if isinstance(s, dict) and s.get('fassung') == FASSUNG and str(s.get('stand')).startswith('STELLWEG_TEST_HA_V') and isinstance(s.get('entities'), dict):   # TEST_GERAET_V1
            return self.zurueck_aus_geraet(s, ausfuehren, pfad)
        if not isinstance(s, dict) or s.get('fassung') != FASSUNG or s.get('stand') != STAND or not isinstance(s.get('entity'), str):
            say('KEIN RUECKWEG: Sicherung unlesbar oder nicht von diesem Werkzeug (%s)' % (g or 'Fassung'))
            return RUECKWEG_NIE
        try:
            alter_h = (self.uhr() - rahmen.parse_iso(s['gesichert_am']).timestamp()) / 3600.0
        except Exception:
            alter_h = None
        if alter_h is None or alter_h > SICHERUNG_MAX_H or alter_h < -0.1:
            say('KEIN RUECKWEG: Sicherung nicht aus den letzten %.0f h' % SICHERUNG_MAX_H)
            return RUECKWEG_NIE if alter_h is None or alter_h > 0 else RUECKWEG_WARTET
        eid = s['entity']
        ist = self.lesen(eid)
        say('RUECKWEG %s: steht auf %s, gesichert %s' % (eid, ist['wert'], s.get('wert')))
        if not ausfuehren:
            say('ERGEBNIS NUR PRUEFEN')
            return 0
        self.schreiben(eid, s['wert'])
        g_, w_, d_ = self.zurueck(eid, s['wert'], ist['attr'])
        say('ERGEBNIS %s (gelesen %s nach %.1f s)' % ('OK' if g_ else 'FEHLER', w_, d_))
        return 0 if g_ else 2

    # --- TEST_GERAET_V1: ein Geraet am Stellweg ---
    def zurueck_aus_geraet(self, s, ausfuehren, pfad=None):
        try:
            alter_h = (self.uhr() - rahmen.parse_iso(s['gesichert_am']).timestamp()) / 3600.0
        except Exception:
            alter_h = None
        if alter_h is None or alter_h > SICHERUNG_MAX_H:
            say('KEIN RUECKWEG: Sicherung nicht aus den letzten %.0f h' % SICHERUNG_MAX_H)
            return RUECKWEG_NIE
        if alter_h < -0.1:   # nach einem Stromausfall stellt sich die Uhr oft erst nach
            say('RUECKWEG WARTET: die Uhr des Rechners geht noch nach')
            return RUECKWEG_WARTET
        if s.get('art') == 'profil':   # an der Waermepumpe mit eigenem Ablauf stellt nur ihr Treiber
            say('ERGEBNIS OK -- nichts zurueckzustellen (das macht der Treiber)')
            return 0
        self.felder = dict(s['felder']) if isinstance(s.get('felder'), dict) else {}   # RUECKSTELL_V1: ohne sie ginge die Solltemperatur als Auswahl hinaus
        name, sicher, frueh, rc = s.get('stellweg'), s.get('gesendet') if isinstance(s.get('gesendet'), dict) and not s.get('erledigt') else {}, te._zahl(s.get('frueh')), 0
        if ausfuehren and isinstance(name, str):
            try:
                self.test_json_schreiben(name)   # solange der Rueckweg offen ist, haelt der Treiber still (hoechstens BIS_MIN ab dem letzten Versuch)
            except OSError as e:   # Platte voll: zurueckgestellt wird trotzdem
                say('RUECKWEG: test.json nicht geschrieben (%s)' % rahmen.fehler_text(e, 60))
        if ausfuehren and frueh is not None and 0 < frueh - self.uhr() <= SICHERUNG_MAX_H * 3600.0:
            say('RUECKWEG WARTET: der Geraeteschutz haelt noch bis %s' % _uhr_text(frueh))
            return RUECKWEG_WARTET
        for eid, w in sorted(s['entities'].items(), key=lambda q_: (0 if q_[0] in (s.get('spaet') or ()) else 1, q_[0])):   # erst was nur nach dem Umschalten da ist
            try:
                try:
                    ist = self.lesen(eid)
                except IOError as e:
                    if eid in (s.get('spaet') or ()):   # mit ihrem Schalter schon wieder weg
                        say('RUECKWEG %s: nicht mehr da (%s)' % (eid, e))
                        continue
                    raise
                say('RUECKWEG %s: steht auf %s, gesichert %s' % (eid, ist['wert'], w))
                if not ausfuehren or self.gleich(eid, ist['wert'], w, ist['attr']):
                    continue
                if sicher.get(eid) and not any(self.gleich(eid, ist['wert'], v_, ist['attr']) for v_ in sicher[eid]):   # FREMD_TEST_V1: jemand hat es inzwischen anders gestellt
                    say('RUECKWEG %s: von Hand verstellt, bleibt' % eid)
                    continue
                self.schreiben(eid, w)
                rc = rc if self.zurueck(eid, w, ist['attr'])[0] else 2
            except Exception as e:   # noqa: BLE001 -- eins nicht erreichbar: die anderen trotzdem
                say('RUECKWEG %s: FEHLER %s' % (eid, rahmen.fehler_text(e, 120)))
                rc = 2
        if ausfuehren and rc == 0 and s.get('knoepfe'):   # KNOPF_V1: der Akku uebernimmt die Zahlen erst damit
            try:
                self.druecken(s['knoepfe'])
            except Exception as e:   # noqa: BLE001
                say('RUECKWEG Knopf: FEHLER %s' % rahmen.fehler_text(e, 120))
                rc = 2
        if ausfuehren and rc == 0:
            try:
                if pfad:
                    rahmen.atomar(pfad, dict(s, erledigt='Rueckweg'))
            except OSError as e:
                say('RUECKWEG: erledigt nicht vermerkt (%s)' % rahmen.fehler_text(e, 60))
            if isinstance(name, str):
                self.test_json_weg(name)
        say('ERGEBNIS %s' % ('NUR PRUEFEN' if not ausfuehren else ('OK' if rc == 0 else 'FEHLER')))
        return rc

    def schutzrest(self, name, gesichert, zuletzt, sig):
        """RUECKSTELL_V1: endet der Test vor der Mindestlaufzeit (oder Mindestpause), wartet er sie ab, bevor er zurueckstellt. Ein Signal (die App geht aus) wartet nicht: aus ist dann der
        sichere Stand, und wieder EIN schaltet erst der naechste Start der App (rc 2). Verstellt jemand das Geraet oder steht es schon wieder wie vorher, ist nichts abzuwarten."""
        frueh, letzt, um = te._zahl(gesichert.get('frueh')), None, self.uhr()
        while frueh is not None and self.uhr() < frueh and not sig:
            for eid, w in zuletzt.items():
                try:
                    z = self.lesen(eid)
                except Exception:   # noqa: BLE001 -- kurz nicht erreichbar
                    continue
                if not self.gleich(eid, z['wert'], w, z['attr']):
                    return
            m = int(math.ceil((frueh - self.uhr()) / 60.0))
            if m != letzt:
                letzt = m
                self.anzeige.los('5', 'Zur\u00fcckstellen, sobald der Schutz des Ger\u00e4ts es erlaubt (noch %d min)' % m)
            if self.uhr() - um >= ECHT_SPERRE_S:
                try:
                    self.test_json_schreiben(name)
                except OSError:   # Platte voll: weiter bis zum Zurueckstellen
                    pass
                um = self.uhr()
            self.schlaf(min(5.0, max(0.5, frueh - self.uhr())))

    def app_faehrt(self):
        return bool(APP_MOTOR and os.environ.get('ES_MOTOR_URL'))

    def sperre_frei_geraet(self, name):
        import fcntl
        p = os.path.join(self.treiber_heim(), 'treiber', 'sperre_geraet_%s.lock' % rahmen._sauber_name(name))
        if not os.path.exists(p):
            return True
        try:
            with open(p, 'a') as fh:
                fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
                fcntl.flock(fh, fcntl.LOCK_UN)
            return True
        except BlockingIOError:
            return False

    def warte_geraet(self, name):
        t0 = self.uhr()
        while not self.sperre_frei_geraet(name):
            if self.uhr() - t0 > WARTE_TREIBER_S:
                raise Abbruch('Geraete-Sperre nach %.0f s belegt' % WARTE_TREIBER_S)
            self.schlaf(1.0)
        return 'Geraete-Sperre frei (nach %.0f s); der Treiber haelt sich an test.json' % (self.uhr() - t0)

    def treiber_geraet_pruefen(self):
        from basis import treiber_geraet as tg
        t = open(tg.__file__, encoding='ascii').read()
        if '# TEST_SPERRE_V1' not in t or not te.TEST_SPERRE:
            raise KeinTest('basis/treiber_geraet.py: TEST_SPERRE_V1 fehlt oder ist aus -- der Treiber wuerde waehrend des Tests weiter stellen')
        return self.treiber_pruefen().replace('Treiber traegt', 'Entity-Treiber traegt') + '; treiber_geraet.py liest dieselbe Sperre'

    def beschreibung_geraet(self, name, g):
        """-> {art, entities: [{entity, kontakt?}], bestaetige, schritt} aus dem geraet-Block; KeinTest bei einem Geraet, das V3 nicht testet"""
        from basis import treiber_geraet as tg
        sw = tg.stellweg_des_geraets(name, g, self.anlage_mod)
        if sw.get('steller') != te.STELLER:
            raise KeinTest('Steller am Standort ist %s, nicht %s' % (sw.get('steller'), te.STELLER))
        sch = g.get('schalten') or {}
        self.felder = {}   # UNVERAENDERT_TEST_V1
        if sch.get('profil'):   # PROFIL_TEST_V1 (V4, Bau 1b): Kontakt und Profil-Parameter NUR unveraendert senden -- an der WP nie ein harmloser Wert
            try:
                pr = (self.anlage_mod or __import__('basis.anlage', fromlist=['profil'])).profil(g.get('id'))
            except Exception as x:
                raise KeinTest('Profil des Geraets nicht aufloesbar: %s' % rahmen.fehler_text(x, 100))
            E = [{'entity': k['entity'], 'kontakt': k.get('id')} for k in sch.get('kontakte') or []]
            if len(E) != 1:
                raise KeinTest('Profil-Geraet mit %d Kontakten -- erwartet genau einen' % len(E))
            gesehen = {E[0]['entity']}

            def _schritte(L_):
                for s_ in L_ or []:
                    yield s_
                    for t_ in _schritte(s_.get('ohne_bestaetigung')):
                        yield t_
            for s_ in list(_schritte(pr.get('ein'))) + list(_schritte(pr.get('aus'))):
                eid = s_.get('entity')
                if s_.get('dienst') in ('number.set_value', 'select.select_option') and isinstance(eid, str) and eid not in gesehen:
                    gesehen.add(eid)
                    E.append({'entity': eid, 'kontakt': None})
            return {'art': 'profil', 'entities': E, 'bestaetige': None, 'schritt': None}
        if sch.get('art') == 'schalter':
            E = [{'entity': k['entity'], 'kontakt': k.get('id')} for k in sch.get('kontakte') or []]
            if not E:
                raise KeinTest('Geraet ohne Kontakte')
            return {'art': 'schalter', 'entities': E, 'bestaetige': None, 'schritt': None}
        if sch.get('art') == 'zahl':
            return {'art': 'zahl', 'entities': [{'entity': sch.get('entity')}], 'bestaetige': sch.get('bestaetige'), 'schritt': te._zahl(sch.get('schritt'))}
        if sch.get('art') == 'akku' and AKKU_TEST:   # AKKU_TEST_V1: alle Entities der Griffe; Probe = Griff halten (Entladen sperren), sonst nicht_laden -- beides harmlos
            G = sch.get('griffe') if isinstance(sch.get('griffe'), dict) else {}
            E, ids = [], set()
            for L in G.values():
                for z in L if isinstance(L, list) else []:
                    e = z.get('entity') if isinstance(z, dict) else None
                    if isinstance(e, str) and e not in ids and e.split('.', 1)[0] not in ('button', 'input_button'):   # KNOPF_V1: ein Knopf hat keinen Wert
                        ids.add(e)
                        E.append({'entity': e, 'kontakt': None})
            pr = next(((n, G[n]) for n in AKKU_PROBE if isinstance(G.get(n), list) and G[n]), None)
            if not E or pr is None:
                raise KeinTest('Akku ohne Griff %s -- nichts Harmloses zu testen' % ' oder '.join(AKKU_PROBE))
            if any(not isinstance(z, dict) or z.get('wert') == '$w' or not isinstance(z.get('entity'), str) for z in pr[1]):
                raise KeinTest('Griff %s mit $w oder ohne entity' % pr[0])
            return {'art': 'akku', 'entities': E, 'bestaetige': None, 'schritt': None, 'probe': (pr[0], [(z['entity'], z['wert']) for z in pr[1]]), 'griffe': G}
        if sch.get('art') == 'betriebsart' and UNVERAENDERT_TEST:   # UNVERAENDERT_TEST_V1
            e = sch.get('entity')
            if isinstance(e, str) and e.split('.', 1)[0] == 'water_heater':
                self.felder[e] = 'operation_mode'
            return {'art': 'betriebsart', 'entities': [{'entity': e}], 'bestaetige': None, 'schritt': None}
        if sch.get('art') == 'wp' and UNVERAENDERT_TEST:   # UNVERAENDERT_TEST_V1: jede Entity der Griffe einmal
            E = []
            for L in (sch.get('griffe') if isinstance(sch.get('griffe'), dict) else {}).values():
                for z in L if isinstance(L, list) else []:
                    e = z.get('entity') if isinstance(z, dict) else None
                    if isinstance(e, str) and e.split('.', 1)[0] in ('climate', 'water_heater') and isinstance(z.get('wert'), str) and te._zahl(z['wert']) is None:   # GRIFF_MODUS_V1
                        e = e + '@modus'
                    if isinstance(e, str) and e not in [x['entity'] for x in E]:
                        E.append({'entity': e, 'kontakt': None})
                        if e.split('.', 1)[0] in ('climate', 'water_heater') and '@' not in e:
                            self.felder[e] = 'temperature'
            if not E:
                raise KeinTest('Waermepumpe ohne Griffe')
            return {'art': 'wp', 'entities': E, 'bestaetige': None, 'schritt': None}
        if sch.get('art') == 'thermostat' and UNVERAENDERT_TEST:   # STROMHEIZUNG_V1: nur die bestehende Soll-Temperatur noch einmal senden, nie an einem ausgeschalteten Thermostat
            e = sch.get('entity')
            if not isinstance(e, str) or e.split('.', 1)[0] != 'climate':
                raise KeinTest('Thermostat ohne climate-Entity')
            z = self.ha.zustand(e)
            if (z or {}).get('state') == 'off':
                raise KeinTest('Thermostat %s ist aus' % e, 'Das Thermostat ist aus \u2013 bitte einschalten und noch einmal versuchen')
            self.felder[e] = 'temperature'
            return {'art': 'thermostat', 'entities': [{'entity': e}], 'bestaetige': None, 'schritt': None}
        if sch.get('art') == 'leistung' and LEISTUNG_TEST:   # LEISTUNG_TEST_V1: die kleinste Leistung des Treibers, in der Einheit der Entity, aufs Raster gehoben
            e, V = sch.get('entity'), tg._LsHa(self.ha)
            V.g = g
            try:
                z = V.echt()
                st = te._zahl(((z or {}).get('attributes') or {}).get('step')) or 0.0
                if (te._zahl(((z or {}).get('attributes') or {}).get('min')) or 0.0) > 0:
                    raise IOError('kann nicht auf 0 gestellt werden, kleinster Wert %s' % z['attributes']['min'])
                w = tg.ls_werte(g)['unten_w'] * V.faktor(z)
            except Exception as x:
                raise KeinTest('Leistungssteller nicht pruefbar: %s' % rahmen.fehler_text(x, 100))
            w = round(math.ceil(w / st - 1e-9) * st, 4) if st else round(w, 4)
            return {'art': 'leistung', 'entities': [{'entity': e}], 'bestaetige': None, 'schritt': w}
        if sch.get('art') == 'fernstart' and FERNSTART_TEST:   # FERNSTART_TEST_V1: nur lesen
            k_ = [k.get('entity') for k in sch.get('kontakte') or [] if isinstance(k, dict)]
            st_ = (sch.get('status') or {}).get('entity') if isinstance(sch.get('status'), dict) else None
            if len(k_) != 1 or not isinstance(k_[0], str) or (sch.get('aktion') is None and k_[0].split('.', 1)[0] not in FERNSTART_KNOPF_DOM) or not isinstance(st_, str):
                raise KeinTest('Fernstart ohne genau einen Start-Knopf oder ohne Status')
            neben = [(x.get('entity'), t_) for x, t_ in [(sch.get('programm'), 'Das Programm'), (sch.get('wecken'), 'Der Schalter zum Einschalten')]   # START_AKTION_V1: nur lesen
                     + [(b_, 'Die Freigabe am Ger\u00e4t') for b_ in sch['status'].get('nur_wenn') or []] if isinstance(x, dict)]
            nur_knopf = [str(x) for x in sch['status'].get('bereit') or tg.FS_BEREIT] if not sch.get('programm') and not sch.get('aktion') else []   # KNOPF_ZU_V1: hier haengt der Start allein am Knopf
            return {'art': 'fernstart', 'entities': [], 'knopf': k_[0], 'status': st_, 'neben': neben, 'nur_knopf': nur_knopf, 'bestaetige': None, 'schritt': None}
        raise KeinTest('schalten.art %s: nichts zu testen' % sch.get('art'))

    def ruhe(self, eid, best, wert, k=None):   # RUECK_SYNC_RUHE_V1: -> (ok, Sekunden bis zur Ruhe)
        t0 = self.uhr()
        self.anzeige.los(k or 'ruhe', 'Warten, bis der Wert %s ruhig steht (%d s)' % (sa.wert_text(wert), RUHE_S))   # SCHALT_TEST_V1
        seit = None
        while True:
            try:
                a_, b_ = te._zahl(self.lesen(eid)['wert']), te._zahl(self.lesen(best)['wert'])
            except Exception:
                a_ = b_ = None
            gut = a_ is not None and b_ is not None and abs(a_ - te._zahl(wert)) < 1e-6 and abs(b_ - te._zahl(wert)) < 1e-6
            seit = (seit if seit is not None else self.uhr()) if gut else None
            if seit is not None and self.uhr() - seit >= RUHE_S:
                return True, self.uhr() - t0
            if self.uhr() - t0 >= RUHE_MAX_S:
                return False, self.uhr() - t0
            self.schlaf(2.0)

    def warte_bestaetigung(self, eid, wert, k=None):
        t0 = self.uhr()
        gesagt = False   # SCHALT_TEST_V1: der Zwischenstand je geaendertem Wert, nicht je Abfrage
        while True:
            try:
                ist = self.lesen(eid)['wert']
            except Exception:
                ist = None
            if gesagt is False or gesagt != ist:
                gesagt = ist
                self.anzeige.los(k or 'best', 'Warten, bis das Ger\u00e4t %s best\u00e4tigt (es meldet %s, h\u00f6chstens %d s)' % (sa.wert_text(wert), sa.wert_text(ist), BESTAETIGE_S))
            if ist is not None and te._zahl(ist) is not None and abs(te._zahl(ist) - te._zahl(wert)) < 1e-6:
                return True, ist, self.uhr() - t0
            if self.uhr() - t0 >= BESTAETIGE_S:
                return False, ist, self.uhr() - t0
            self.schlaf(2.0)

    def app_weg(self):   # APP_WELT_V1
        a = getattr(self, 'app', None)
        if a is None and APP_MOTOR and os.environ.get('ES_MOTOR_URL'):   # APP_MOTOR_V1: in der App -- der Motor dieser App
            a = self.app = MotorHier(os.environ['ES_MOTOR_URL'], self.home)
        if a is None:
            sys.path.insert(0, HIER)
            import geraet_umschalten as gu
            a = self.app = gu.AppWeg(self.home)
        return a

    def app_nicht_scharf(self, name):   # APP_WELT_V1: der Treiber der App darf das Geraet waehrend des Tests nicht stellen
        try:
            z = self.app_weg().zustand()
        except Exception as x:
            raise KeinTest('Motor der App nicht lesbar (%s) -- ohne ihn ist nicht sicher, dass der Treiber der App still ist' % rahmen.fehler_text(x, 80),
                           'Die App antwortet gerade nicht \u2013 bitte gleich noch einmal versuchen')
        e = (z.get('geraete') or {}).get(name) if isinstance(z.get('geraete'), dict) else None
        if isinstance(e, dict) and e.get('scharf') is True and ERNEUERN and self.erneuern:   # ERNEUERN_V1
            return 'Motor der App: %s scharf -- Erneuern: der Treiber der App pausiert ueber test.json (TEST_SPERRE_V1), bis der Test fertig ist' % name
        if isinstance(e, dict) and e.get('scharf') is True:
            raise KeinTest('der Motor der App zeigt %s scharf -- erst geraet_umschalten.py <id> ha --ausfuehren, dann testen' % name,
                           'Das Ger\u00e4t l\u00e4uft gerade nach Plan \u2013 erst ausschalten, dann testen')
        return 'Motor der App: %s nicht scharf (der Treiber der App stellt nicht)' % name

    def sperren_geraet(self, g):   # TEST_SPERREN_V1 (M5): geraet.umschalten_sperren -- eine wahre ODER unlesbare Bedingung sperrt
        from basis import treiber_geraet as tg
        wahr = []
        for b in g.get('umschalten_sperren') or []:
            try:
                z = self.ha.zustand(b.get('entity'))
            except Exception:
                z = None
            w_, unl, tx = tg.bedingung(b, {b.get('entity'): z} if isinstance(z, dict) else {}, self.uhr())
            if w_ or unl:
                wahr.append('%s%s' % (tx, ' (unlesbar)' if unl else ''))
        return wahr

    def profil_ruhe(self, kontakt):   # PROFIL_RUHE_V1: -> (ok, Text); unlesbar oder ohne Zeitstempel ist nie Ruhe
        from basis import treiber_geraet as tg
        try:
            z = self.ha.zustand(kontakt)
        except Exception as x:
            return False, 'Kontakt %s nicht lesbar (%s)' % (kontakt, rahmen.fehler_text(x, 60))
        st = z.get('state') if isinstance(z, dict) else None
        lc = tg._t(z.get('last_changed')) if isinstance(z, dict) else None
        if st != 'off':
            return False, 'Kontakt %s steht auf %s -- die WP laeuft oder ist unlesbar' % (kontakt, st)
        if lc is None:
            return False, 'Kontakt %s ohne Zeitstempel' % kontakt
        aus_s = self.uhr() - lc
        if aus_s < RUHE_PROFIL_S:
            return False, 'Kontakt %s erst seit %.0f s aus (Ruhe ab %.0f s)' % (kontakt, aus_s, RUHE_PROFIL_S)
        return True, 'WP in Ruhe: Kontakt seit %.0f s aus' % aus_s

    def test_geraet(self, name, g, ausfuehren, bericht_ordner):
        say('STELLWEG-TEST %s (%s, Geraet %s) %s' % (name, STAND_V3, g.get('id'), 'AUSFUEHREN' if ausfuehren else 'nur pruefen'))
        A_ = self.anzeige   # SCHALT_TEST_V1
        A_.plan([('vor', 'Pr\u00fcfen, ob der Test jetzt geht')])
        A_.los('vor')
        try:
            b = self.beschreibung_geraet(name, g)
            texte = [self.treiber_geraet_pruefen(), self.app_nicht_scharf(name)]
            sp_ = self.sperren_geraet(g)   # TEST_SPERREN_V1
            if sp_:
                raise KeinTest('jetzt nicht testen: %s (umschalten_sperren)' % '; '.join(sp_),
                               'Jetzt nicht m\u00f6glich: eine Sperre des Ger\u00e4ts ist aktiv \u2013 sp\u00e4ter noch einmal versuchen')
            if b['art'] == 'profil':   # PROFIL_RUHE_V1: nie neben einer laufenden Sitzung der HA-Regel
                ok_r, tx_r = self.profil_ruhe(b['entities'][0]['entity'])
                if not ok_r:
                    raise KeinTest('jetzt nicht testen: %s (PROFIL_RUHE_V1)' % tx_r,
                                   'Die W\u00e4rmepumpe l\u00e4uft oder lief gerade noch \u2013 sie muss %d Minuten stillstehen' % round(RUHE_PROFIL_S / 60.0))
                texte.append(tx_r)
            ist0 = {}
            for e in b['entities']:
                if not isinstance(e['entity'], str) or self._art(e['entity']) not in (('schalter', 'zahl', 'auswahl') if b['art'] in ('profil', 'akku', 'betriebsart', 'wp', 'thermostat') else ('schalter', 'zahl')):
                    raise KeinTest('Entity %r ist kein Schalter und keine Zahl' % (e['entity'],))
                try:
                    ist0[e['entity']] = self.lesen(e['entity'])
                except Exception as x:
                    if b['art'] == 'akku' and self.spaet(b, e['entity']):   # SPAET_V1: erst nach dem Umschalten da
                        continue
                    raise KeinTest('Entity nicht lesbar: %s -- tot ist nie "nichts zu sichern"' % rahmen.fehler_text(x, 120), 'Das Ger\u00e4t ist gerade nicht erreichbar')
            self.probe_steht_schon(b)
            self.grenze_haelt(b)
            if b['art'] == 'akku':
                b['entities'] = [e for e in b['entities'] if e['entity'] in ist0]
            if b['bestaetige']:
                try:
                    self.lesen(b['bestaetige'])
                except Exception as x:
                    raise KeinTest('Bestaetigung nicht lesbar: %s' % rahmen.fehler_text(x, 120), 'Die R\u00fcckmeldung des Ger\u00e4ts ist gerade nicht lesbar')
            if b['art'] == 'fernstart':   # FERNSTART_TEST_V1: der Knopf muss in HA existieren (jeder Zustand), der Status lesbar sein
                try:
                    kz0 = self.ha.zustand(b['knopf'])
                except Exception as x:   # HA nicht erreichbar: KEIN TEST statt Absturz ohne Grund (Zweitpruefer Paket 38)
                    raise KeinTest('Start-Knopf nicht lesbar: %s' % rahmen.fehler_text(x, 120), 'Home Assistant antwortet gerade nicht')
                if not isinstance(kz0, dict):
                    raise KeinTest('Start-Knopf %s fehlt in Home Assistant (bei Miele: Eintrag Start aktivieren)' % b['knopf'],
                                   'Der Start-Knopf fehlt in Home Assistant (bei Miele: Eintrag \u201eStart\u201c aktivieren)')
                try:
                    ist0[b['status']] = self.lesen(b['status'])
                except Exception as x:
                    raise KeinTest('Status nicht lesbar: %s' % rahmen.fehler_text(x, 120), 'Der Zustand des Ger\u00e4ts ist gerade nicht lesbar')
                if KNOPF_ZU and ist0[b['status']]['wert'] in b['nur_knopf']:   # KNOPF_ZU_V1: startbereit, und trotzdem gibt HA den einzigen Weg zum Start nicht frei
                    for _i in range(KNOPF_ZU_MAL):
                        if not isinstance(kz0, dict) or kz0.get('state') != 'unavailable':
                            break
                        self.schlaf(5.0)
                        try:
                            kz0 = self.ha.zustand(b['knopf']) or kz0
                        except Exception:
                            continue
                    if kz0.get('state') == 'unavailable':
                        raise KeinTest('Status %s, aber Start-Knopf %s bleibt unavailable' % (ist0[b['status']]['wert'], b['knopf']),
                                       'Das Ger\u00e4t ist startbereit, l\u00e4sst sich aber nicht aus der Ferne starten. Schlie\u00df die T\u00fcr und schalte am Ger\u00e4t den Fernstart ein. Ist beides schon so, sieh unter Konfigurieren nach, was noch fehlt')
                for e_, t_ in b.get('neben') or []:   # START_AKTION_V1: muss es geben (jeder Zustand: das Programm ist unknown, solange das Geraet schlaeft)
                    try:
                        nz = self.ha.zustand(e_)
                    except Exception as x:
                        raise KeinTest('%s nicht lesbar: %s' % (e_, rahmen.fehler_text(x, 120)), 'Home Assistant antwortet gerade nicht')
                    if not isinstance(nz, dict):
                        raise KeinTest('%s fehlt in Home Assistant' % e_, '%s fehlt in Home Assistant (%s)' % (t_, e_))
            E_ = self.echt_lage(name, g, b) if ECHT and self.echt else None   # ECHT_TEST_V1
        except KeinTest as x:
            say('KEIN TEST: %s' % x)
            A_.scheitert((x.klar or 'Der Test geht jetzt nicht') + ('. Es geht ab %s' % _uhr_text(x.ab) if x.ab else ''))
            return 1
        for t in texte:
            say('  Vorbedingung: %s' % t)
        A_.fertig('vor', True, 'Der Test geht jetzt')
        A_.plan(echt_plan_text(b, E_) if E_ else anzeige_plan(b, ist0, self._art))
        if b['art'] == 'fernstart':   # FERNSTART_TEST_V1
            say('  Start-Knopf %s steht auf %s; Status %s steht auf %s' % (b['knopf'], kz0.get('state'), b['status'], ist0[b['status']]['wert']))
        for e in b['entities']:
            say('  Entity %s (%s) steht auf %s%s' % (e['entity'], self._art(e['entity']), ist0[e['entity']]['wert'],
                                                     ('; Bestaetigung %s' % b['bestaetige']) if b['bestaetige'] else ''))
        if not ausfuehren:
            say('ERGEBNIS NUR PRUEFEN: Vorbedingungen erfuellt -- mit --ausfuehren: test.json, sichern, je Entity unveraendert und harmlos, zurueckstellen')
            return 0
        stempel = dt.datetime.fromtimestamp(self.uhr(), dt.timezone.utc).astimezone().strftime('%Y%m%d_%H%M%S')
        basis = os.path.join(bericht_ordner, '%s_%s' % (stempel, name))
        B = {'fassung': FASSUNG, 'stand': STAND_V3, 'stellweg': name, 'steller': te.STELLER, 'geraet': g.get('id'),
             'entities': [e['entity'] for e in b['entities']] + ([b['knopf'], b['status']] if b['art'] == 'fernstart' else []),
             'geprueft_am': dt.datetime.fromtimestamp(self.uhr(), dt.timezone.utc).astimezone().isoformat(timespec='seconds'), 'schritte': []}
        sig, alt = [], {}

        def _sig(n, _f):
            sig.append(n)
        for s_ in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
            try:
                alt[s_] = signal.signal(s_, _sig)
            except ValueError:
                pass
        gesichert, rc, befund, zuletzt, alle_, spaet_ = None, 0, None, {}, {}, []
        t_start = self._test_ab = self.uhr()
        fremd5 = self._verdacht = None   # WER_WAR_ES_V1
        self._gesendet = {}

        def schritt(nr, text, ok, klar=None):
            B['schritte'].append({'nr': nr, 'ok': ok, 'zeit_s': round(self.uhr() - t_start, 1), 'text': str(text)[:300]})
            say('SCHRITT %s: %s -- %s' % (nr, {True: 'ok', False: 'FEHLER', None: 'uebersprungen'}[ok], text))
            if klar:   # SCHALT_TEST_V1: Klartext fuer die Oberflaeche (ohne: der Schritt steht dort nicht)
                A_.fertig(nr, ok, klar)
            if sig:
                raise Abbruch('Signal %s' % sig[0])
            if self.uhr() - t_start > GESAMT_GERAET_S + (E_ or {}).get('dauer_s', 0.0) + sum(x_['warte_s'] for x_ in (E_ or {}).get('laeufe') or []):
                raise Abbruch('Gesamtfrist %.0f s' % GESAMT_GERAET_S)

        def merke(frueh=None, **mehr):   # RUECKSTELL_V1: die Sicherung traegt alles, was der Rueckweg in einem neuen Prozess braucht
            if gesichert is not None:
                gesichert.update(mehr, frueh=frueh)
                rahmen.atomar(basis + '_sicherung.json', gesichert)

        def senden(eid, w, attr):
            sp_ = self.sperren_geraet(g)   # TEST_SPERREN_V1: vor JEDEM Schreiben
            if sp_:
                raise Abbruch('Sperre waehrend des Tests: %s -- nichts mehr gesendet' % '; '.join(sp_))
            if b['art'] == 'profil':   # PROFIL_RUHE_V1: vor JEDEM Senden neu gelesen -- Ruhe und der Wert, der gesendet werden soll
                ok_r, tx_r = self.profil_ruhe(b['entities'][0]['entity'])
                if not ok_r:
                    raise Abbruch('WP nicht mehr in Ruhe: %s -- nichts mehr gesendet' % tx_r)
                try:
                    cur_ = self.lesen(eid)
                except Exception as x:
                    raise Abbruch('%s vor dem Senden nicht lesbar (%s) -- nichts gesendet' % (eid, rahmen.fehler_text(x, 60)))
                if not self.gleich(eid, cur_['wert'], w, cur_['attr']):
                    raise self.fremder(eid, cur_['wert'], '%s steht jetzt auf %s statt %s -- fremde Aenderung, nichts gesendet' % (eid, cur_['wert'], w))
            zuletzt[eid] = w
            alle_.setdefault(eid, []).append(w)   # RUECK_SYNC_RUHE_V1: jeder Wert, den der Test gesendet hat
            merke((gesichert or {}).get('frueh'), gesendet=alle_)
            self._gesendet[eid] = self.uhr()
            self.schreiben(eid, w)
            r_ = self.zurueck(eid, w, attr)
            self._verdacht = self._verdacht if r_[0] else (eid, r_[1], self._gesendet[eid], self.uhr(), False)   # WER_WAR_ES_V1: folgt es nur nicht, oder hat es etwas sofort zurueckgeschaltet?
            return r_
        try:
            try:
                A_.los(0)
                self.test_json_schreiben(name)
                schritt(0, 'test.json bis +%d min; %s' % (BIS_MIN, self.warte_geraet(name)), True, 'Steuerung f\u00fcr dieses Ger\u00e4t angehalten')
                A_.los(1)
                ist = dict((e['entity'], self.lesen(e['entity'])) for e in b['entities'])
                gesichert = {'fassung': FASSUNG, 'stand': STAND_V3, 'stellweg': name, 'entities': dict((k, v['wert']) for k, v in ist.items()),
                             'gesichert_am': B['geprueft_am'], 'art': b['art'], 'felder': dict(self.felder),
                             'knoepfe': [k_ for k_, _w in b['probe'][1] if k_.split('.', 1)[0] in ('button', 'input_button')] if b['art'] == 'akku' else []}
                os.makedirs(bericht_ordner, exist_ok=True)
                rahmen.atomar(basis + '_sicherung.json', gesichert)
                say('RUECKWEG: python3 -B %s --zurueck %s --ausfuehren' % (os.path.abspath(__file__), basis + '_sicherung.json'))
                N_ = anzeige_namen(b, ist)   # SCHALT_TEST_V1: der Name aus Home Assistant; bei genau einer Entity keiner
                schritt(1, 'gesichert: %s' % ', '.join('%s = %s' % (k, v) for k, v in sorted(gesichert['entities'].items())), True,
                        'Heutiger Stand gemerkt%s' % (': ' + ', '.join('%s%s' % (N_[e_['entity']], sa.wert_text(ist[e_['entity']]['wert'])) for e_ in b['entities'][:4]) if b['entities'] else ''))
                for i, e in enumerate(b['entities']):
                    eid, w0, at = e['entity'], ist[e['entity']]['wert'], ist[e['entity']]['attr']
                    nr = '2.%d' % (i + 1)
                    nm, wt = N_[eid], sa.wert_text   # SCHALT_TEST_V1
                    still_ = E_ is not None   # ECHT_TEST_V1: vor dem echten Lauf laeuft das still mit
                    if not still_:
                        A_.los(nr)
                    g_, w_, d_ = senden(eid, w0, at)
                    schritt(nr, '%s unveraendert %s gesendet, zurueckgelesen %s nach %.1f s' % (eid, w0, w_, d_), g_, None if still_ and g_ else
                            '%s\u201e%s\u201c noch einmal gesendet: %s' % (nm, wt(w0), 'angekommen (%s)' % sa.dauer_text(d_) if g_ else 'zeigt %s' % wt(w_)))
                    if not g_:
                        raise Abbruch('%s unveraendert nicht zurueckgelesen' % eid)
                    if E_ is not None and E_['laeufe']:   # ECHT_TEST_V1: der echte Lauf kommt danach, fuer alle zusammen
                        continue
                    nr = '3.%d' % (i + 1)
                    if b['art'] == 'profil':   # PROFIL_TEST_V1: kein harmloser Wert an der WP (SG4 an startet eine Sitzung, die Parameter tragen die Heizkurve)
                        schritt(nr, '%s: Profil-Geraet -- nur unveraendert gesendet, kein harmloser Wert' % eid, None)
                        continue
                    if b['art'] in ('betriebsart', 'wp', 'thermostat'):   # UNVERAENDERT_TEST_V1
                        schritt(nr, '%s: nur unveraendert gesendet -- ein anderer Wert waere hier nicht harmlos' % eid, None)
                        continue
                    if b['art'] == 'leistung' and w0 != 0:   # LEISTUNG_TEST_V1
                        schritt(nr, '%s steht auf %s -- die kleine Leistung wird nur von 0 aus geprueft' % (eid, w0), None, 'Kurz verstellen \u00fcbersprungen: das Ger\u00e4t l\u00e4uft gerade')
                        continue
                    if b['art'] == 'akku':   # AKKU_TEST_V1: der harmlose Schritt ist der Griff (unten), nicht je Entity
                        continue
                    if b['art'] == 'schalter':
                        if w0 != 'off':
                            schritt(nr, '%s steht an -- harmlos (aus->an->aus) nur, wenn er aus ist' % eid, None, '%sKurz einschalten \u00fcbersprungen: ist schon an' % nm)
                            continue
                        A_.los(nr + 'a')
                        g_, w_, d_ = senden(eid, 'on', at)
                        schritt(nr + 'a', '%s an gesendet, zurueckgelesen %s nach %.1f s' % (eid, w_, d_), g_,
                                '%sEingeschaltet: %s' % (nm, 'meldet an (%s)' % sa.dauer_text(d_) if g_ else 'meldet %s' % wt(w_)))
                        A_.los(nr + 'b')
                        g2, w2, d2 = senden(eid, 'off', at)
                        schritt(nr + 'b', '%s aus gesendet, zurueckgelesen %s nach %.1f s' % (eid, w2, d2), g2,
                                '%sWieder ausgeschaltet: %s' % (nm, 'meldet aus (%s)' % sa.dauer_text(d2) if g2 else 'meldet %s' % wt(w2)))
                        if not (g_ and g2):
                            raise Abbruch('%s harmlos nicht zurueckgelesen' % eid)
                        continue
                    if b['bestaetige']:
                        gb, wb, db = self.warte_bestaetigung(b['bestaetige'], w0, nr + 'a')
                        schritt(nr + 'a', 'Bestaetigung %s = %s nach %.0f s (soll %s)' % (b['bestaetige'], wb, db, w0), gb, bestaetigt_text(gb, wb, w0, db))
                        if not gb:
                            raise Abbruch('die Bestaetigung (%s) zeigt den Wert nicht -- der Weg ist nicht bewiesen' % b['bestaetige'])
                    st = b['schritt'] or te._zahl(at.get('step'))
                    mi, ma = te._zahl(at.get('min')), te._zahl(at.get('max'))
                    if not st:
                        schritt(nr + 'b', 'ohne schritt -- kein harmloser Wert', None, 'Kurz verstellen \u00fcbersprungen: die Schrittweite fehlt')
                        continue
                    w1 = w0 + st if ma is None or w0 + st <= ma + 1e-9 else w0 - st
                    if mi is not None and w1 < mi - 1e-9:
                        schritt(nr + 'b', 'Bereich zu eng fuer +-%s' % st, None, 'Kurz verstellen \u00fcbersprungen: der Bereich ist zu eng')
                        continue
                    A_.los(nr + 'b', 'Kurz auf %s stellen' % wt(w1))
                    g_, w_, d_ = senden(eid, w1, at)
                    schritt(nr + 'b', '%s harmlos %s gesendet, zurueckgelesen %s nach %.1f s' % (eid, w1, w_, d_), g_,
                            'Kurz auf %s gestellt: %s' % (wt(w1), 'angekommen (%s)' % sa.dauer_text(d_) if g_ else 'zeigt %s' % wt(w_)))
                    if not g_:
                        raise Abbruch('%s harmlos nicht zurueckgelesen' % eid)
                    if b['bestaetige']:
                        gb, wb, db = self.warte_bestaetigung(b['bestaetige'], w1, nr + 'c')
                        schritt(nr + 'c', 'Bestaetigung %s = %s nach %.0f s (soll %s)' % (b['bestaetige'], wb, db, w1), gb, bestaetigt_text(gb, wb, w1, db))
                        if not gb:
                            raise Abbruch('die Bestaetigung folgt dem harmlosen Wert nicht')
                        gr, dr = self.ruhe(eid, b['bestaetige'], w1, nr + 'r')   # RUECK_SYNC_RUHE_V1
                        schritt(nr + 'r', '%s und Bestaetigung ruhig auf %s seit %.0f s (nach %.0f s)' % (eid, w1, RUHE_S, dr), gr, ruhe_text(gr, w1))
                        if not gr:
                            raise Abbruch('der harmlose Wert kommt nicht zur Ruhe (Rueck-Sync?)')
                    A_.los(nr + 'd')
                    g_, w_, d_ = senden(eid, w0, at)
                    schritt(nr + 'd', '%s zurueck auf %s, zurueckgelesen %s nach %.1f s' % (eid, w0, w_, d_), g_,
                            'Zur\u00fcck auf %s: %s' % (wt(w0), 'angekommen (%s)' % sa.dauer_text(d_) if g_ else 'zeigt %s' % wt(w_)))
                    if b['bestaetige']:
                        gb, wb, db = self.warte_bestaetigung(b['bestaetige'], w0, nr + 'e')
                        schritt(nr + 'e', 'Bestaetigung %s = %s nach %.0f s (soll %s)' % (b['bestaetige'], wb, db, w0), gb, bestaetigt_text(gb, wb, w0, db))
                        if not gb:
                            raise Abbruch('die Bestaetigung kehrt nicht zurueck')
                        gr, dr = self.ruhe(eid, b['bestaetige'], w0, nr + 'f')   # RUECK_SYNC_RUHE_V1 (Zweitpruefer SOLL 4): auch der Rueckweg muss zur Ruhe kommen
                        schritt(nr + 'f', '%s und Bestaetigung ruhig auf %s seit %.0f s (nach %.0f s)' % (eid, w0, RUHE_S, dr), gr, ruhe_text(gr, w0))
                        if not gr:
                            raise Abbruch('der Rueckweg kommt nicht zur Ruhe (Rueck-Sync?)')
                if E_ is not None:   # ECHT_TEST_V1
                    if E_['laeufe']:
                        self.echt_fahren(name, g, b['art'], E_, ist, senden, schritt, sig, merke)
                    elif E_.get('probe_min'):
                        merke(erledigt='Treiber')
                        gesichert = None   # ab hier stellt nur ihr Treiber: dieses Werkzeug schreibt an ihr nichts zurueck
                        self.profil_fahren(name, g, E_, schritt, sig)
                    elif E_.get('befehl'):
                        self.fernstart_fahren(name, g, b, E_, schritt, sig)
                    elif E_.get('laden'):
                        self.akku_laden(name, g, E_, ist, senden, schritt, sig)
                    if not self.im_plan(name):
                        A_.fertig('8', None, 'Der Plan nennt das Ger\u00e4t noch nicht. Er wird alle paar Minuten neu gerechnet, schau gleich noch einmal nach')
                    else:
                        A_.fertig('8', True, 'Der Plan kennt das Ger\u00e4t')
                    if E_.get('ohne_messung'):
                        B['nicht_geprueft'] = E_.get('offen') or (OFFEN_STECKER if E_.get('stecker') else OFFEN_MESSUNG)
                        A_.fertig('3', None, 'Ob der Heizstab beim Sperren ausgeht: nicht gemessen' if E_.get('frei_g') else 'Ob das Ger\u00e4t wirklich lief: nicht gemessen', offen=B['nicht_geprueft'])
                    B['echt'] = True
                elif ECHT and self.echt and b['art'] == 'zahl':   # sie wird oben schon verstellt, bestaetigt und zurueckgestellt
                    B['echt'] = True
                elif b['art'] == 'fernstart' and ECHT and not schon_echt(bericht_ordner, name) and not self.lief_echt(name, g):
                    B['nicht_geprueft'] = OFFEN_START
                    A_.fertig('3', None, 'Der erste echte Start steht noch aus', offen=OFFEN_START)
                elif WIRKUNG_OFFEN and b['art'] in OFFEN_ARTEN and not schon_echt(bericht_ordner, name):   # WIRKUNG_OFFEN_V1
                    B['nicht_geprueft'] = OFFEN_ARTEN[b['art']]
                    A_.fertig('3', None, 'Ob das Ger\u00e4t folgt: nicht gepr\u00fcft', offen=B['nicht_geprueft'])
                if b['art'] == 'fernstart' and E_ is None:   # FERNSTART_TEST_V1: nichts senden -- noch einmal lesen
                    A_.los('2')
                    kz_ = self.ha.zustand(b['knopf'])
                    if not isinstance(kz_, dict):
                        raise Abbruch('Start-Knopf %s fehlt in Home Assistant' % b['knopf'])
                    sw_ = self.lesen(b['status'])['wert']
                    schritt('2', 'Start-Knopf %s vorhanden (%s), Status %s lesbar (%s) -- nichts gedrueckt: ein Druck startet die Maschine, er kommt erst im Echtfall'
                            % (b['knopf'], kz_.get('state'), b['status'], sw_), True,
                            'Start-Knopf vorhanden, das Ger\u00e4t meldet \u201e%s\u201c. Gedr\u00fcckt wird nichts: das w\u00fcrde die Maschine starten' % sa.wert_text(sw_))
                if b['art'] == 'akku':   # AKKU_TEST_V1: Griff setzen (Reihenfolge der Setzungen), nachlesen, je Entity zurueck (umgekehrt)
                    n_, P_ = b['probe']
                    KN_ = [k_ for k_, _w in P_ if k_.split('.', 1)[0] in ('button', 'input_button')]   # KNOPF_V1
                    NA_ = lambda x_: N_.get(x_) if x_ in N_ else '%s: ' % x_
                    vor_ = self.akku_leistung(n_) if WIRKUNG_TEST else None
                    for j, (eid, w1) in enumerate(P_):
                        nr = '4.%d' % (j + 1)
                        A_.los(nr)
                        if eid in KN_:
                            self.druecken([eid])
                            schritt(nr, 'Griff %s: %s gedrueckt' % (n_, eid), True, 'Werte \u00fcbernehmen: gedr\u00fcckt')
                            continue
                        w1 = te._zahl(w1) if self._art(eid) == 'zahl' else w1
                        if eid not in ist:   # SPAET_V1
                            v_ = self.warte_da(eid, SPAET_WARTE_S)
                            ist[eid] = v_ if v_ is not None else {'wert': None, 'attr': {}}
                            if v_ is not None and v_['wert'] is not None:   # auch sie gehoert zur Sicherung (Zweitpruefer B4)
                                gesichert['entities'][eid] = v_['wert']
                                spaet_.insert(0, eid)
                                gesichert['spaet'] = list(spaet_)
                                rahmen.atomar(basis + '_sicherung.json', gesichert)
                        g_, w_, d_ = senden(eid, w1, ist[eid]['attr'])
                        schritt(nr, 'Griff %s: %s auf %s gesendet, zurueckgelesen %s nach %.1f s' % (n_, eid, w1, w_, d_), g_,
                                '%sKurz auf \u201e%s\u201c gestellt: %s' % (NA_(eid), sa.wert_text(w1), 'angekommen (%s)' % sa.dauer_text(d_) if g_ else 'zeigt %s' % sa.wert_text(w_)))
                        if not g_:
                            raise Abbruch('Griff %s: %s nicht zurueckgelesen' % (n_, eid))
                    if WIRKUNG_TEST:   # WIRKUNG_TEST_V1
                        A_.los('4w')
                        tut = 'gibt keinen Strom mehr ab' if n_ == 'halten' else 'l\u00e4dt nicht mehr'
                        if vor_ is None or vor_ < WIRKUNG_AB_W:
                            schritt('4w', 'Wirkung nicht messbar: Leistung davor %s W' % ('?' if vor_ is None else '%.0f' % vor_), None,
                                    'Ob der Akku folgt, war nicht zu messen: %s' % ('seine Leistung ist nicht zugeordnet' if vor_ is None else 'er war gerade in Ruhe'))
                        else:
                            t0_, w_ = self.uhr(), vor_
                            while self.uhr() - t0_ < WIRKUNG_WARTE_S:
                                w_ = self.akku_leistung(n_)
                                if w_ is not None and w_ < WIRKUNG_AB_W / 2.0:
                                    break
                                self.schlaf(3.0)
                            gut_ = w_ is not None and w_ < WIRKUNG_AB_W / 2.0
                            schritt('4w', 'Wirkung: davor %.0f W, jetzt %s W nach %.0f s' % (vor_, '?' if w_ is None else '%.0f' % w_, self.uhr() - t0_), gut_,
                                    'Der Akku %s' % tut if gut_ else 'Die Einstellung steht, aber der Akku folgt nicht (noch %s W) \u2013 unter \u201eKonfigurieren\u201c eine andere Einstellung w\u00e4hlen' % ('?' if w_ is None else '%.0f' % w_))
                            if not gut_:
                                raise Abbruch('Griff %s steht, der Akku folgt nicht' % n_)
                    for j, (eid, _w1) in enumerate(reversed(P_)):
                        nr = '4.%dz' % (j + 1)
                        A_.los(nr)
                        if eid in KN_ or ist[eid]['wert'] is None:
                            schritt(nr, '%s: nichts zurueckzustellen' % eid, None, 'Zur\u00fcckstellen: hier nicht n\u00f6tig')
                            continue
                        w0 = ist[eid]['wert']
                        g_, w_, d_ = senden(eid, w0, ist[eid]['attr'])
                        schritt(nr, '%s zurueck auf %s, zurueckgelesen %s nach %.1f s' % (eid, w0, w_, d_), g_,
                                '%sZur\u00fcck auf \u201e%s\u201c: %s' % (NA_(eid), sa.wert_text(w0), 'angekommen (%s)' % sa.dauer_text(d_) if g_ else 'zeigt %s' % sa.wert_text(w_)))
                        if not g_:
                            raise Abbruch('%s nicht zurueck' % eid)
                        if eid in spaet_:   # steht wieder wie vorher; mit dem Schalter davor ist sie gleich wieder weg
                            spaet_.remove(eid)
                            gesichert['entities'].pop(eid)
                    self.druecken(KN_)
            except (Abbruch, Exception) as x:
                befund = 'ABBRUCH: %s' % rahmen.fehler_text(x, 160)
                rc = 1
                say(befund)
                A_.scheitert(getattr(x, 'klar', None))   # SCHALT_TEST_V1: der Schritt, der gerade lief
            A_.los('5')
            if gesichert is not None and b['art'] != 'profil':
                self.schutzrest(name, gesichert, zuletzt, sig)
            # 5 zurueckstellen (jede gesicherte Entity, FREMD_TEST_V1 je Entity)
            if gesichert is not None:
                for eid, w0 in sorted(gesichert['entities'].items(), key=lambda q_: (spaet_.index(q_[0]) if q_[0] in spaet_ else len(spaet_), q_[0])):   # was erst mit dem Umschalten da war, zuerst
                    try:
                        cur = self.lesen(eid)
                    except Exception:
                        cur = None
                    if cur is not None and self.gleich(eid, cur['wert'], w0, cur['attr']):
                        B['schritte'].append({'nr': 5, 'ok': True, 'text': '%s steht auf dem gesicherten %s' % (eid, w0)})
                        continue
                    if b['art'] == 'profil' or (cur is not None and eid in zuletzt and not any(self.gleich(eid, cur['wert'], v_, cur['attr']) for v_ in alle_.get(eid, []))):   # PROFIL_RUHE_V1 (Zweitpruefer Paket 9 MUSS): am Profil-Geraet NIE zurueckschreiben -- auch nicht, wenn der Wert unlesbar ist (gesendet wurde nur Unveraendertes)   # RUECK_SYNC_RUHE_V1: ein eigener Wert (Echo) ist nicht fremd
                        B['schritte'].append({'nr': 5, 'ok': None, 'text': '%s: fremde Aenderung oder unlesbar (steht auf %s) -- nichts gesendet' % (eid, (cur or {}).get('wert'))})
                        say('SCHRITT 5: %s uebersprungen -- fremde Aenderung oder unlesbar waehrend des Tests (steht auf %s)' % (eid, (cur or {}).get('wert')))
                        if cur is not None and eid in zuletzt and not (self._verdacht or (False,))[-1]:
                            self._verdacht = (eid, cur['wert'], self._gesendet.get(eid, t_start), self.uhr(), True)
                        befund = befund or 'fremde Aenderung waehrend des Tests'
                        rc = max(rc, 1)
                        continue
                    if sig and gesichert.get('pause') and self.uhr() < (te._zahl(gesichert.get('frueh')) or 0):   # die Mindestpause laeuft noch
                        B['schritte'].append({'nr': 5, 'ok': False, 'text': '%s: wieder ein erst nach der Mindestpause' % eid})
                        say('SCHRITT 5: %s bleibt bis %s aus (Mindestpause), dann stellt die App ihn zurueck' % (eid, _uhr_text(gesichert['frueh'])))
                        rc = 2
                        continue
                    try:
                        self.schreiben(eid, w0)
                        g_, w_, d_ = self.zurueck(eid, w0, (cur or {}).get('attr') or {})
                    except Exception as x:
                        g_, w_ = False, 'Fehler %s' % rahmen.fehler_text(x, 80)
                    B['schritte'].append({'nr': 5, 'ok': g_, 'text': '%s zurueckgestellt auf %s, gelesen %s' % (eid, w0, w_)})
                    say('SCHRITT 5: %s -- %s zurueckgestellt auf %s, gelesen %s' % ('ok' if g_ else 'FEHLER', eid, w0, w_))
                    if not g_:
                        rc = 2
                if rc == 2:
                    say('BEFUND: Zurueckstellen gescheitert -- Rueckweg: python3 -B %s --zurueck %s --ausfuehren; test.json bleibt bis +%d min'
                        % (os.path.abspath(__file__), basis + '_sicherung.json', BIS_MIN))
            if b['art'] == 'akku' and rc != 0:   # KNOPF_V1: nach dem Abbruch auch die zurueckgestellten Zahlen uebernehmen
                try:
                    self.druecken([k_ for k_, _w in b['probe'][1] if k_.split('.', 1)[0] in ('button', 'input_button')])
                except Exception as x:
                    say('SCHRITT 5: FEHLER -- Knopf nicht gedrueckt (%s)' % rahmen.fehler_text(x, 80))
                    rc = 2
            if befund is not None and self._verdacht is not None:   # WER_WAR_ES_V1: erst jetzt, das Geraet steht schon wieder, und die Steuerung ist frei
                if rc != 2:
                    merke(erledigt='Test')
                    self.test_json_weg(name)
                fremd5 = self.wer_war_es(*self._verdacht[:4], sig=sig) or ('' if self._verdacht[4] else None)
                if fremd5:
                    say('SCHRITT 5: dazwischen geschaltet hat %s' % fremd5)
            fr_ = befund == 'fremde Aenderung waehrend des Tests' or any(q_.get('nr') == 5 and q_.get('ok') is None for q_ in B['schritte'])   # SCHALT_TEST_V1
            A_.fertig('5', False if rc == 2 else (None if fr_ else True), 'Zur\u00fcckstellen noch nicht best\u00e4tigt \u2013 die App versucht es jede Minute weiter' if rc == 2 and self.app_faehrt()
                      else 'Zur\u00fcckstellen gescheitert \u2013 bitte das Ger\u00e4t von Hand auf den alten Stand stellen' if rc == 2
                      else ('%s hat das Ger\u00e4t w\u00e4hrend des Tests verstellt \u2013 dieser Stand bleibt' % ('\u201e%s\u201c' % fremd5 if fremd5 else 'Etwas anderes') if fr_ else '\u201e%s\u201c hat dazwischen geschaltet. Alles steht wieder wie vorher' % fremd5 if fremd5 and b['entities'] else
                            ('Alles steht wieder wie vorher' if b['entities'] else 'Das Programm l\u00e4uft jetzt ohne die App zu Ende' if E_ is not None and rc == 0 else 'Am Ger\u00e4t wurde nichts ver\u00e4ndert')), fremd=fremd5)
            A_.los('6')
            if rc != 2:
                merke(erledigt='Test')
                self.test_json_weg(name)
            if sig and rc == 0:
                rc = 1
            B['ergebnis'] = 'bestanden' if rc == 0 else ('ABBRUCH' if rc == 1 else 'ZURUECKSTELLEN GESCHEITERT')
            B['befund'] = befund
            os.makedirs(bericht_ordner, exist_ok=True)
            rahmen.atomar(basis + '_bericht.json', B)
            with open(basis + '_bericht.txt', 'w') as f:
                f.write('\n'.join(ZEILEN) + '\n')
            say('SCHRITT 6: test.json %s, Bericht %s' % ('weg' if rc != 2 else 'bleibt', basis + '_bericht.json'))
            A_.fertig('6', rc != 2, 'Steuerung wieder frei, Ergebnis gespeichert' if rc != 2 else 'Die Steuerung bleibt noch bis zu %d Minuten angehalten' % BIS_MIN)
            if rc == 0:   # APP_WELT_V1: der bestandene Bericht in den Konfigurationsordner der App
                try:
                    say('SCHRITT 7: ok -- Bericht in der App: %s (sie uebernimmt ihn binnen einer Minute)' % self.app_weg().bericht_ablegen(basis + '_bericht.json'))
                except Exception as x:
                    say('SCHRITT 7: FEHLER -- Bericht nicht in die App gelegt (%s); er liegt hier: %s' % (rahmen.fehler_text(x, 100), basis + '_bericht.json'))
                    rc = 1
            say('ERGEBNIS %s' % ('OK -- bestanden' if rc == 0 else (B['ergebnis'] if B['ergebnis'] != 'bestanden' else 'bestanden, aber nicht in der App')))
            return rc
        finally:
            for s_, hd in alt.items():
                signal.signal(s_, hd)


def schon_echt(ordner, name):   # ECHT_TEST_V1: lief dieses Geraet schon einmal wirklich im Test? (nach einem Tausch raeumt der Motor die Berichte weg)
    try:
        for f in sorted(os.listdir(ordner), reverse=True):
            if f.endswith('_%s_bericht.json' % name):
                d = rahmen.json_lesen(os.path.join(ordner, f))[0] or {}
                if d.get('stellweg') == name and d.get('echt') is True and d.get('ergebnis') == 'bestanden' and not d.get('nicht_geprueft'):
                    return True
    except OSError:
        pass
    return False


def echt_plan_text(b, E):   # ECHT_TEST_V1: die Schritte, die der Mensch sieht
    P = [('0', 'Steuerung f\u00fcr dieses Ger\u00e4t anhalten'), ('1', 'Heutigen Stand merken')]
    if E.get('probe_min'):
        P += [('7a', 'Warten, bis die W\u00e4rmepumpe wirklich l\u00e4uft'), ('7b', 'Laufen lassen (etwa %d Minuten)' % E['probe_min'])]
    if b['art'] == 'fernstart':
        P += [('7a', 'Start senden'), ('7b', 'Warten, bis das Ger\u00e4t wirklich l\u00e4uft')]
    elif b['art'] == 'akku':
        P += [('4.%d' % (j + 1), 'Kurz verstellen') for j in range(len(b['probe'][1]))] + [('4w', 'Messen, ob der Akku folgt')] + [('4.%dz' % (j + 1), 'Zur\u00fcckstellen') for j in range(len(b['probe'][1]))]
        P += [('7a', 'Kurz laden und messen')] if E.get('laden') else []
    for i, L in enumerate(E['laeufe']):
        n = '7.%d' % (i + 1)
        if E.get('frei_g'):   # FREIGABE_TEST_V1
            P += [(n + 'a', L['text'] + ('Freigeben' if L['an'] else 'Sperren')), (n + 'b', 'Messen, ob der Heizstab folgt'),
                  (n + 'c', 'Kurz %s lassen (%s)' % ('freigegeben' if L['an'] else 'gesperrt', _dauer_min(L['halten_s']))), (n + 'd', 'Zur\u00fcck auf den Stand von vorher')]
            continue
        P += [(n + 'a', L['text'] + ('Einschalten' if L['an'] else 'Ausschalten')), (n + 'b', 'Messen, ob das Ger\u00e4t folgt'),
              (n + 'c', '%s lassen (%s)' % ('Laufen' if L['an'] else 'Aus', _dauer_min(L['halten_s']))), (n + 'd', 'Zur\u00fcck auf den Stand von vorher')]
    return P + [('8', 'Pr\u00fcfen, ob der Plan das Ger\u00e4t kennt'), ('5', 'Alles auf den alten Stand stellen'), ('6', 'Steuerung wieder freigeben, Ergebnis speichern')]


def anzeige_namen(b, ist):   # SCHALT_TEST_V1: {entity: 'Name: '} aus Home Assistant; steht nur eine Entity da, ist klar, welche ('')
    if len(b['entities']) < 2:
        return dict((e['entity'], '') for e in b['entities'])
    out = {}
    for e in b['entities']:
        n = ((ist.get(e['entity']) or {}).get('attr') or {}).get('friendly_name')
        out[e['entity']] = '%s: ' % (n if isinstance(n, str) and n.strip() else e['entity']).strip()
    return out


def anzeige_plan(b, ist, art):   # SCHALT_TEST_V1: die Schritte in der Reihenfolge des Ablaufs (test_geraet), Schluessel = Schritt-Nummern
    N, P = anzeige_namen(b, ist), [('0', 'Steuerung f\u00fcr dieses Ger\u00e4t anhalten'), ('1', 'Heutigen Stand merken')]
    for i, e in enumerate(b['entities']):
        eid, n = e['entity'], i + 1
        w0 = (ist.get(eid) or {}).get('wert')
        P.append(('2.%d' % n, '%s\u201e%s\u201c noch einmal senden' % (N[eid], sa.wert_text(w0))))
        if b['art'] == 'schalter':
            P += [('3.%d' % n + 'a', '%sKurz einschalten' % N[eid]), ('3.%d' % n + 'b', '%sWieder ausschalten' % N[eid])] if w0 == 'off' else [('3.%d' % n, '%sKurz einschalten' % N[eid])]
        elif b['art'] == 'leistung' and w0 != 0:   # LEISTUNG_TEST_V1
            P.append(('3.%d' % n, 'Kurz verstellen'))
        elif b['art'] in ('zahl', 'leistung'):
            best = [('a', 'Best\u00e4tigung vom Ger\u00e4t abwarten')] if b['bestaetige'] else []
            P += [('3.%d%s' % (n, k), t) for k, t in best + [('b', 'Kurz verstellen')] + (
                [('c', 'Best\u00e4tigung vom Ger\u00e4t abwarten'), ('r', 'Warten, bis der Wert ruhig steht')] if b['bestaetige'] else []) + [
                ('d', 'Zur\u00fcck auf %s' % sa.wert_text(w0))] + ([('e', 'Best\u00e4tigung vom Ger\u00e4t abwarten'), ('f', 'Warten, bis der Wert ruhig steht')] if b['bestaetige'] else [])]
    if b['art'] == 'fernstart':
        P += [('3', 'Erster echter Start')] * ECHT + [('2', 'Start-Knopf und Zustand des Ger\u00e4ts lesen')]
    if WIRKUNG_OFFEN and b['art'] in OFFEN_ARTEN:   # WIRKUNG_OFFEN_V1
        P.append(('3', 'Ob das Ger\u00e4t folgt'))
    if b['art'] == 'akku':
        G = b['probe'][1]
        P += [('4.%d' % (j + 1), 'Werte \u00fcbernehmen' if w_ == 'press' else '%sKurz auf \u201e%s\u201c stellen' % (N.get(e_, ''), sa.wert_text(w_))) for j, (e_, w_) in enumerate(G)]
        P += [('4w', 'Messen, ob der Akku folgt')] if WIRKUNG_TEST else []
        P += [('4.%dz' % (j + 1), '%sZur\u00fcckstellen' % N.get(e_, '')) for j, (e_, _w) in enumerate(reversed(G))]
    return P + [('5', 'Pr\u00fcfen, ob alles wieder wie vorher steht'), ('6', 'Steuerung wieder freigeben, Ergebnis speichern')]


def bestaetigt_text(gut, ist, soll, dauer):   # SCHALT_TEST_V1
    return 'Das Ger\u00e4t best\u00e4tigt %s (%s)' % (sa.wert_text(soll), sa.dauer_text(dauer)) if gut else 'Das Ger\u00e4t meldet %s statt %s (%s)' % (
        sa.wert_text(ist), sa.wert_text(soll), sa.dauer_text(dauer))


def ruhe_text(gut, wert):   # SCHALT_TEST_V1
    return ('%s steht ruhig' if gut else '%s kommt nicht zur Ruhe \u2013 etwas anderes verstellt den Wert') % sa.wert_text(wert)


class MotorHier(object):   # APP_MOTOR_V1: der Motor der App, in der das Werkzeug laeuft (nur 127.0.0.1, ohne Proxy; GET zustand, ECHT_TEST_V1: POST probe)
    def __init__(self, url, home=None):
        import urllib.parse
        self.home = home
        u = urllib.parse.urlsplit(url)
        if u.scheme != 'http' or u.hostname not in ('127.0.0.1', 'localhost') or u.path not in ('', '/') or u.query:
            raise KeinTest('ES_MOTOR_URL ist nicht http://127.0.0.1:<port>')
        self.url = url.rstrip('/')

    def zustand(self):
        import urllib.request
        op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with op.open(self.url + '/api/v1/zustand', timeout=10) as r:
            d = json.loads(r.read(4 * 1024 * 1024).decode('utf-8'))
        if not isinstance(d, dict):
            raise IOError('Zustand des Motors ist kein Objekt')
        return d

    def probe(self, name, minuten, trotz):   # ECHT_TEST_V1: befristeter Auftrag an den Treiber (minuten None: Auftrag weg)
        import urllib.error
        import urllib.request
        with open(os.path.join(rahmen.motor_ordner(self.home), '.schluessel'), encoding='ascii') as f:
            s = f.read(200).strip()
        d = {'stellweg': name, 'von': 'Schalt-Test'}
        d.update({'ende': True} if minuten is None else {'dauer_min': minuten, 'trotz_sperre': bool(trotz)})
        q = urllib.request.Request(self.url + '/api/v1/probe', data=json.dumps(d).encode('ascii'), headers={'Content-Type': 'application/json', 'X-Motor-Schluessel': s}, method='POST')
        op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        try:
            with op.open(q, timeout=15) as r:
                return json.loads(r.read(65536).decode('utf-8'))
        except urllib.error.HTTPError as x:
            try:
                g = json.loads(x.read(65536).decode('utf-8'))
            except ValueError:
                g = {}
            raise Abbruch('der Motor nimmt den Auftrag nicht: HTTP %s %s' % (x.code, g.get('grund') or g.get('fehler')))

    def bericht_ablegen(self, pfad):   # Schritt 7: in der App liegt der Bericht schon dort, wo der Motor ihn zaehlt (--bericht)
        return '%s (liegt schon dort, wo der Motor ihn zaehlt)' % pfad


def geraet_am_stellweg(anlage_mod, name):   # TEST_GERAET_V1
    """-> das Geraet am Stellweg name oder None; wirft bei einem kaputten Standort (dann kein Test)"""
    from basis import treiber_geraet as tg
    for g in tg.geraete_holen(anlage_mod):
        if g.get('stellweg') == name:
            return g
    return None


def _arg(argv, name, vorgabe=None):
    if name in argv:
        i = argv.index(name)
        if i + 1 < len(argv):
            return argv[i + 1]
    return vorgabe


def ding_aus_standort(anlage_mod, name):   # DING_AUS_STANDORT_V1
    """-> (Beschreibung, None) aus dem Feld geraet des Stellwegs am Standort (ein Stellweg je Geraet traegt sie selbst) oder (None, Grund). Wirft nie."""
    try:
        sw = anlage_mod.stellweg(name)
    except Exception as e:
        return None, 'Standort kennt den Stellweg %s nicht (%s)' % (name, rahmen.fehler_text(e, 100))
    g = sw.get('geraet') if isinstance(sw, dict) else None
    if not isinstance(g, dict):
        return None, 'der Stellweg %s traegt am Standort keine Beschreibung -- mit --ding DATEI.json' % name
    return dict(g), None


def anzeige_fuer(argv):   # SCHALT_TEST_V1: laut nur, wenn der Motor der App den Test faehrt (ES_MOTOR_URL) und er wirklich stellt
    return sa.Anzeige(stumm=not (APP_MOTOR and os.environ.get('ES_MOTOR_URL') and '--ausfuehren' in argv))


def journal_fuer(argv):   # STELLJOURNAL_V1: nur wenn der Motor der App den Test faehrt und den Ordner nennt
    try:
        o = os.environ.get('ES_STELLT')
        if o and '--ausfuehren' in argv:
            from basis import stelljournal
            return stelljournal.Journal(o)
    except Exception:   # noqa: BLE001
        pass
    return None


def erneuern_aus(argv):   # ERNEUERN_V1: nur das Wort --erneuern schaltet es ein
    return '--erneuern' in argv


def __getattr__(name):   # PRUEFTEIL_V1: der Selbsttest liegt in ../basis/pruef/stellweg_test_ha_teil.py und kommt erst, wenn jemand ihn braucht
    if name not in ('selbsttest', 'mutanten', 'MUTANTEN'):
        raise AttributeError(name)
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'basis', 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'stellweg_test_ha', name)


def main(argv):
    if '--selbsttest' in argv:
        return __getattr__('selbsttest')()
    if '--mutanten' in argv:   # TEST_GERAET_V1
        return __getattr__('mutanten')()
    home = os.path.expanduser('~')
    try:
        from basis import zugang, ha as ha_mod, anlage
        url, tok = zugang.ha_zugang()
        ha = ha_mod.HA(url, tok, timeout=te.HTTP_TIMEOUT_S)
    except Exception as e:
        say('KEIN TEST: HA-Zugang oder Standort nicht lesbar (%s)' % rahmen.fehler_text(e, 100))
        return 2 if '--zurueck' in argv else 1   # RUECKSTELL_V1: der Rueckweg kommt wieder
    L = Lauf(ha, anlage, home)
    L.heim_treiber = _arg(argv, '--treiber-heim')   # APP_MOTOR_V1: None ohne Argument (Rechner)
    L.erneuern = erneuern_aus(argv)   # ERNEUERN_V1
    L.anzeige = anzeige_fuer(argv)   # SCHALT_TEST_V1
    L.echt, L.trotz = '--echt' in argv, '--trotz' in argv   # ECHT_TEST_V1
    L.stelljournal, L.stellweg_name = journal_fuer(argv), _arg(argv, '--stellweg')   # STELLJOURNAL_V1
    if _arg(argv, '--zurueck'):
        return L.zurueck_aus(_arg(argv, '--zurueck'), '--ausfuehren' in argv)
    name, ding = _arg(argv, '--stellweg'), _arg(argv, '--ding')
    if not name:
        print(__doc__)
        return 1
    if not ding:   # TEST_GERAET_V1: steht ein Geraet am Stellweg, testet V3 dessen Entities
        try:
            gg = geraet_am_stellweg(anlage, name)
        except Exception as e:
            print('KEIN TEST: Geraete des Standorts nicht lesbar (%s)' % rahmen.fehler_text(e, 100))
            return 1
        if gg is not None and '--vorschau' in argv:   # ECHT_TEST_V1: was gleich passiert, eine Zeile fuer den Motor
            print(VORSCHAU + json.dumps(L.vorschau(name, gg), ensure_ascii=True, sort_keys=True))
            return 0
        if gg is not None:
            return L.test_geraet(name, gg, '--ausfuehren' in argv, _arg(argv, '--bericht', os.path.join(home, 'einrichtung', 'stellweg_test')))
    if ding:
        b, g = rahmen.json_lesen(ding)
        g = None if b is not None else '--ding %s' % g
    else:   # DING_AUS_STANDORT_V1
        b, g = ding_aus_standort(anlage, name)
    if b is None:
        print('KEIN TEST: %s' % g)
        return 1
    return L.test(name, b, '--ausfuehren' in argv, _arg(argv, '--bericht', os.path.join(home, 'einrichtung', 'stellweg_test')))


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
