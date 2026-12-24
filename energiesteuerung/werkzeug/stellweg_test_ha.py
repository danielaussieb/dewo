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
ZEILEN = []
ERNEUERN = True   # ERNEUERN_V1 (Paket 20b). Rueckweg: sed -i 's/^ERNEUERN = True/ERNEUERN = False/' werkzeug/stellweg_test_ha.py
APP_MOTOR = True   # APP_MOTOR_V1. Rueckweg: sed -i 's/^APP_MOTOR = True/APP_MOTOR = False/' werkzeug/stellweg_test_ha.py


def say(s=''):
    ZEILEN.append(str(s))
    print(s)
    sys.stdout.flush()


class KeinTest(Exception):
    def __init__(self, text, klar=None):   # klar: SCHALT_TEST_V1, der Grund fuer die Oberflaeche (ohne Entity-Namen)
        Exception.__init__(self, text)
        self.klar = klar


class Abbruch(Exception):
    pass


def jetzt():
    return dt.datetime.now(dt.timezone.utc).astimezone()


class Lauf(object):
    """ein Test; ha: zustand/dienst wie basis.ha.HA; anlage_mod: basis.anlage (oder Attrappe); home: das HOME (treiber/, einrichtung/)"""

    def __init__(self, ha, anlage_mod, home, uhr=None, schlaf=None, prozesse=None):
        self.ha, self.anlage_mod, self.home = ha, anlage_mod, home
        self.uhr, self.schlaf = uhr or time.time, schlaf or time.sleep
        self.prozesse = prozesse or self._pgrep
        self.ende = None
        self.anzeige = sa.Anzeige(stumm=True)   # SCHALT_TEST_V1: laut nur in der App (main)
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
        except FileNotFoundError:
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
        if isinstance(s, dict) and s.get('fassung') == FASSUNG and s.get('stand') == STAND_V3 and isinstance(s.get('entities'), dict):   # TEST_GERAET_V1
            return self.zurueck_aus_geraet(s, ausfuehren)
        if not isinstance(s, dict) or s.get('fassung') != FASSUNG or s.get('stand') != STAND or not isinstance(s.get('entity'), str):
            say('KEIN RUECKWEG: Sicherung unlesbar oder nicht von diesem Werkzeug (%s)' % (g or 'Fassung'))
            return 1
        try:
            alter_h = (self.uhr() - rahmen.parse_iso(s['gesichert_am']).timestamp()) / 3600.0
        except Exception:
            alter_h = None
        if alter_h is None or alter_h > SICHERUNG_MAX_H or alter_h < -0.1:
            say('KEIN RUECKWEG: Sicherung nicht aus den letzten %.0f h' % SICHERUNG_MAX_H)
            return 1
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
    def zurueck_aus_geraet(self, s, ausfuehren):
        try:
            alter_h = (self.uhr() - rahmen.parse_iso(s['gesichert_am']).timestamp()) / 3600.0
        except Exception:
            alter_h = None
        if alter_h is None or alter_h > SICHERUNG_MAX_H or alter_h < -0.1:
            say('KEIN RUECKWEG: Sicherung nicht aus den letzten %.0f h' % SICHERUNG_MAX_H)
            return 1
        rc = 0
        for eid, w in sorted(s['entities'].items(), key=lambda q_: (0 if q_[0] in (s.get('spaet') or ()) else 1, q_[0])):   # erst was nur nach dem Umschalten da ist
            try:
                ist = self.lesen(eid)
            except IOError as e:
                if eid in (s.get('spaet') or ()):   # mit ihrem Schalter schon wieder weg
                    say('RUECKWEG %s: nicht mehr da (%s)' % (eid, e))
                    continue
                raise
            say('RUECKWEG %s: steht auf %s, gesichert %s' % (eid, ist['wert'], w))
            if ausfuehren and not self.gleich(eid, ist['wert'], w, ist['attr']):
                self.schreiben(eid, w)
                g_, w_, d_ = self.zurueck(eid, w, ist['attr'])
                rc = rc if g_ else 2
        say('ERGEBNIS %s' % ('NUR PRUEFEN' if not ausfuehren else ('OK' if rc == 0 else 'FEHLER')))
        return rc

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
            a = self.app = MotorHier(os.environ['ES_MOTOR_URL'])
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
        except KeinTest as x:
            say('KEIN TEST: %s' % x)
            A_.scheitert(x.klar or 'Der Test geht jetzt nicht')
            return 1
        for t in texte:
            say('  Vorbedingung: %s' % t)
        A_.fertig('vor', True, 'Der Test geht jetzt')
        A_.plan(anzeige_plan(b, ist0, self._art))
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
        t_start = self.uhr()

        def schritt(nr, text, ok, klar=None):
            B['schritte'].append({'nr': nr, 'ok': ok, 'zeit_s': round(self.uhr() - t_start, 1), 'text': str(text)[:300]})
            say('SCHRITT %s: %s -- %s' % (nr, {True: 'ok', False: 'FEHLER', None: 'uebersprungen'}[ok], text))
            if klar:   # SCHALT_TEST_V1: Klartext fuer die Oberflaeche (ohne: der Schritt steht dort nicht)
                A_.fertig(nr, ok, klar)
            if sig:
                raise Abbruch('Signal %s' % sig[0])
            if self.uhr() - t_start > GESAMT_GERAET_S:
                raise Abbruch('Gesamtfrist %.0f s' % GESAMT_GERAET_S)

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
                    raise Abbruch('%s steht jetzt auf %s statt %s -- fremde Aenderung, nichts gesendet' % (eid, cur_['wert'], w))
            zuletzt[eid] = w
            alle_.setdefault(eid, []).append(w)   # RUECK_SYNC_RUHE_V1: jeder Wert, den der Test gesendet hat
            self.schreiben(eid, w)
            return self.zurueck(eid, w, attr)
        try:
            try:
                A_.los(0)
                self.test_json_schreiben(name)
                schritt(0, 'test.json bis +%d min; %s' % (BIS_MIN, self.warte_geraet(name)), True, 'Steuerung f\u00fcr dieses Ger\u00e4t angehalten')
                A_.los(1)
                ist = dict((e['entity'], self.lesen(e['entity'])) for e in b['entities'])
                gesichert = {'fassung': FASSUNG, 'stand': STAND_V3, 'stellweg': name, 'entities': dict((k, v['wert']) for k, v in ist.items()),
                             'gesichert_am': B['geprueft_am']}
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
                    A_.los(nr)
                    g_, w_, d_ = senden(eid, w0, at)
                    schritt(nr, '%s unveraendert %s gesendet, zurueckgelesen %s nach %.1f s' % (eid, w0, w_, d_), g_,
                            '%s\u201e%s\u201c noch einmal gesendet: %s' % (nm, wt(w0), 'angekommen (%s)' % sa.dauer_text(d_) if g_ else 'zeigt %s' % wt(w_)))
                    if not g_:
                        raise Abbruch('%s unveraendert nicht zurueckgelesen' % eid)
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
                if WIRKUNG_OFFEN and b['art'] in OFFEN_ARTEN:   # WIRKUNG_OFFEN_V1
                    B['nicht_geprueft'] = OFFEN_ARTEN[b['art']]
                    A_.fertig('3', None, 'Ob das Ger\u00e4t folgt: nicht gepr\u00fcft', offen=B['nicht_geprueft'])
                if b['art'] == 'fernstart':   # FERNSTART_TEST_V1: nichts senden -- noch einmal lesen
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
                A_.scheitert()   # SCHALT_TEST_V1: der Schritt, der gerade lief
            A_.los('5')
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
                        befund = befund or 'fremde Aenderung waehrend des Tests'
                        rc = max(rc, 1)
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
            fr_ = befund == 'fremde Aenderung waehrend des Tests' or any(q_.get('nr') == 5 and q_.get('ok') is None for q_ in B['schritte'])   # SCHALT_TEST_V1
            A_.fertig('5', False if rc == 2 else (None if fr_ else True), 'Zur\u00fcckstellen gescheitert \u2013 bitte das Ger\u00e4t von Hand auf den alten Stand stellen' if rc == 2
                      else ('Jemand hat das Ger\u00e4t w\u00e4hrend des Tests verstellt \u2013 dieser Stand bleibt' if fr_ else
                            ('Alles steht wieder wie vorher' if b['entities'] else 'Am Ger\u00e4t wurde nichts ver\u00e4ndert')))
            A_.los('6')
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
        P.append(('2', 'Start-Knopf und Zustand des Ger\u00e4ts lesen'))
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


class MotorHier(object):   # APP_MOTOR_V1: der Motor der App, in der das Werkzeug laeuft (nur 127.0.0.1, ohne Proxy, nur GET zustand)
    def __init__(self, url):
        import urllib.parse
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


def main(argv):
    if '--selbsttest' in argv:
        return selbsttest()
    if '--mutanten' in argv:   # TEST_GERAET_V1
        return mutanten()
    home = os.path.expanduser('~')
    try:
        from basis import zugang, ha as ha_mod, anlage
        url, tok = zugang.ha_zugang()
        ha = ha_mod.HA(url, tok, timeout=te.HTTP_TIMEOUT_S)
    except Exception as e:
        print('KEIN TEST: HA-Zugang oder Standort nicht lesbar (%s)' % rahmen.fehler_text(e, 100))
        return 1
    L = Lauf(ha, anlage, home)
    L.heim_treiber = _arg(argv, '--treiber-heim')   # APP_MOTOR_V1: None ohne Argument (Rechner)
    L.erneuern = erneuern_aus(argv)   # ERNEUERN_V1
    L.anzeige = anzeige_fuer(argv)   # SCHALT_TEST_V1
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


# ---------------- Selbsttest ----------------
def selbsttest():
    import shutil
    import types
    ok, fehl = [0], []

    def chk(text, bed):
        if bed:
            ok[0] += 1
        else:
            fehl.append(text)
            print('FEHL ' + text)
    tmp = tempfile.mkdtemp(prefix='stellweg_test_ha_st_')
    try:
        def welt(eid, state, woerter, steller='ha_profil', **attr):
            h = te.HaAttrappe(1764590400.0)
            h.setze(eid, state, **attr)
            A = types.SimpleNamespace(stellweg=lambda n: {'name': n, 'steller': steller, 'normal': {'wort': 'normal', 'zusatz': {}}, 'schutz': []},
                                      ent=lambda r: eid)
            home = tempfile.mkdtemp(dir=tmp)
            L = Lauf(h, A, home, uhr=h.uhr, schlaf=h.schlaf, prozesse=lambda: [])
            return h, L, home, {'entity': eid, 'woerter': woerter}

        def lauf(L, b, home, ausf=True):
            del ZEILEN[:]
            rc = L.test('x', b, ausf, os.path.join(home, 'bericht'))
            return rc, list(ZEILEN)

        def bericht(home):
            d = os.path.join(home, 'bericht')
            f = [x for x in sorted(os.listdir(d)) if x.endswith('_bericht.json')] if os.path.isdir(d) else []
            return rahmen.json_lesen(os.path.join(d, f[-1]))[0] if f else None
        # Zahl: unveraendert, harmlos = Normalwert, zurueck
        h, L, home, b = welt('number.ww_soll', '55.0', {'normal': 50, 'anheben': '$wert'}, min=40, max=60, step=0.5)
        rc, z = lauf(L, b, home, ausf=False)
        chk('ohne --ausfuehren: rc 0, nichts gesendet, keine test.json, kein Bericht', rc == 0 and h.log == [] and not os.path.exists(L.test_pfad('x'))
            and bericht(home) is None)
        rc, z = lauf(L, b, home)
        B = bericht(home)
        chk('Zahl: unveraendert 55, harmlos 50, zurueck 55; Bericht bestanden (%s)' % [x[3] for x in h.log], rc == 0
            and [json.loads(x[3])['value'] for x in h.log] == [55.0, 50, 55.0] and h.z['number.ww_soll']['state'] == '55.0'
            and isinstance(B, dict) and B.get('ergebnis') == 'bestanden' and B.get('fassung') == FASSUNG and B.get('steller') == 'ha_profil'
            and B.get('stellweg') == 'x' and not os.path.exists(L.test_pfad('x')))
        chk('RUECKWEG-Zeile vor dem ersten Schreiben', [i for i, x in enumerate(z) if x.startswith('RUECKWEG:')][:1] < [i for i, x in enumerate(z) if x.startswith('SCHRITT 2')][:1]
            and any(x.startswith('RUECKWEG:') for x in z))
        # Schalter: nur unveraendert, harmlos uebersprungen
        h, L, home, b = welt('switch.ww_wp', 'on', {'normal': 'off', 'frei': 'on'})
        rc, z = lauf(L, b, home)
        chk('Schalter an: nur unveraendert (turn_on), harmlos uebersprungen, bestanden (%s)' % [x[2] for x in h.log], rc == 0
            and [x[2] for x in h.log] == ['turn_on', 'turn_on'] and bericht(home).get('ergebnis') == 'bestanden'
            and any('SCHRITT 3: uebersprungen -- Schalter' in x for x in z))
        # Auswahl
        h, L, home, b = welt('select.wp_modus', 'Boost', {'normal': 'Auto', 'boost': 'Boost'}, options=['Auto', 'Boost'])
        rc, z = lauf(L, b, home)
        chk('Auswahl: unveraendert Boost, harmlos Auto, zurueck Boost (%s)' % [json.loads(x[3]).get('option') for x in h.log], rc == 0
            and [json.loads(x[3]).get('option') for x in h.log] == ['Boost', 'Auto', 'Boost'])
        # Vorbedingungen
        h, L, home, b = welt('switch.ww_wp', 'on', {'normal': 'off'}, steller='eigen')
        rc, z = lauf(L, b, home)
        chk('Steller eigen: KEIN TEST, nichts gesendet', rc == 1 and h.log == [] and any('KEIN TEST: Steller am Standort ist eigen' in x for x in z))
        h, L, home, b = welt('switch.ww_wp', 'unavailable', {'normal': 'off'})
        rc, z = lauf(L, b, home)
        chk('Entity unavailable: KEIN TEST (tot ist nie nichts zu sichern)', rc == 1 and h.log == [] and any('KEIN TEST: Entity nicht lesbar' in x for x in z))
        h, L, home, b = welt('switch.ww_wp', 'on', {'frei': 'on'})
        rc, z = lauf(L, b, home)
        chk('Beschreibung ohne Normal-Wort: KEIN TEST', rc == 1 and h.log == [] and any('Normal-Wort' in x for x in z))
        h, L, home, b = welt('switch.ww_wp', 'on', {'normal': 'off'})
        L.prozesse = lambda: ['4711']
        L.schlaf = lambda s: setattr(h, 't', h.t + 60)
        rc, z = lauf(L, b, home)
        chk('Treiber laeuft: Abbruch nach der Wartezeit, nichts gesendet, test.json weg', rc == 1 and h.log == [] and not os.path.exists(L.test_pfad('x'))
            and any('Treiber laeuft noch' in x for x in z))
        # Ausnahme in Schritt 3 -> zurueckgestellt
        h, L, home, b = welt('number.ww_soll', '55.0', {'normal': 50}, min=40, max=60, step=0.5)
        echt = L.schreiben
        n = [0]

        def schreiben_wirft(eid, w):
            n[0] += 1
            if n[0] == 2:
                raise IOError('Test: HA weg')
            return echt(eid, w)
        L.schreiben = schreiben_wirft
        rc, z = lauf(L, b, home)
        chk('Ausnahme beim harmlosen Setzen: zurueckgestellt, rc 1, Bericht ABBRUCH (%s)' % [json.loads(x[3])['value'] for x in h.log], rc == 1
            and [json.loads(x[3])['value'] for x in h.log] == [55.0, 55.0] and bericht(home).get('ergebnis') == 'ABBRUCH' and not os.path.exists(L.test_pfad('x')))
        # Zurueckstellen scheitert -> rc 2, test.json bleibt
        h, L, home, b = welt('number.ww_soll', '55.0', {'normal': 50}, min=40, max=60, step=0.5)
        echt2 = L.schreiben
        n2 = [0]

        def klebt_ab_3(eid, w):
            n2[0] += 1
            if n2[0] >= 3:
                h.klebt.add(eid)
            return echt2(eid, w)
        L.schreiben = klebt_ab_3
        rc, z = lauf(L, b, home)
        chk('Zurueckstellen scheitert: rc 2, test.json bleibt, Rueckweg genannt', rc == 2 and os.path.exists(L.test_pfad('x'))
            and any(x.startswith('BEFUND: Zurueckstellen gescheitert') for x in z) and bericht(home).get('ergebnis') == 'ZURUECKSTELLEN GESCHEITERT')
        h.klebt.clear()
        L.schreiben = echt2
        sich = [x for x in sorted(os.listdir(os.path.join(home, 'bericht'))) if x.endswith('_sicherung.json')][-1]
        del ZEILEN[:]
        rc = L.zurueck_aus(os.path.join(home, 'bericht', sich), True)
        chk('--zurueck aus der Sicherung: steht wieder auf 55', rc == 0 and h.z['number.ww_soll']['state'] == '55.0')
        # FREMD_TEST_V1: Schalter, nach Schritt 2 schaltet eine Hand aus -> Schritt 5 sendet nichts, rc 1
        h, L, home, b = welt('switch.ww_wp', 'on', {'normal': 'off', 'frei': 'on'})
        echt3 = L.zurueck
        n3 = [0]

        def zurueck_hand(eid, wert, attr):
            r_ = echt3(eid, wert, attr)
            n3[0] += 1
            if n3[0] == 1:
                h.setze(eid, 'off')
            return r_
        L.zurueck = zurueck_hand
        rc, z = lauf(L, b, home)
        chk('fremde Aenderung vor dem Zurueckstellen (Schalter von Hand aus): nichts gesendet, rc 1, test.json weg (%s)' % [x[2] for x in h.log],
            rc == 1 and [x[2] for x in h.log] == ['turn_on'] and h.z['switch.ww_wp']['state'] == 'off' and not os.path.exists(L.test_pfad('x'))
            and any(x.startswith('SCHRITT 5: uebersprungen -- fremde Aenderung') for x in z) and bericht(home).get('ergebnis') == 'ABBRUCH')
        # der Treiber erkennt die test.json des Werkzeugs (Vertrag)
        h, L, home, b = welt('switch.ww_wp', 'on', {'normal': 'off'})
        L.test_json_schreiben('x')
        gilt, text = te.test_sperre('x', os.path.dirname(L.test_pfad('x')), dt.datetime.fromtimestamp(h.t, dt.timezone.utc))
        chk('Vertrag: der Treiber erkennt die test.json des Werkzeugs (%s)' % text, gilt and text.startswith('TEST: Stellweg-Test laeuft bis'))
        chk('Bericht im Vertrag von motor.py test_bestanden (Fassung, stellweg, steller, ergebnis)', FASSUNG == 'STELLWEG_TEST_V1')
        # DING_AUS_STANDORT_V1
        A2 = types.SimpleNamespace(stellweg=lambda n: {'ding_x': {'name': n, 'steller': 'ha_profil', 'geraet': {'entity': 'switch.test_x', 'woerter': {'aus': 'off'}}}, 'alt': {'name': n, 'steller': 'eigen'}}[n])
        b_, g_ = ding_aus_standort(A2, 'ding_x')
        chk('ohne --ding: die Beschreibung kommt vom Standort (als Kopie)', b_ == {'entity': 'switch.test_x', 'woerter': {'aus': 'off'}} and g_ is None and b_ is not A2.stellweg('ding_x')['geraet'])
        b_, g_ = ding_aus_standort(A2, 'alt')
        chk('ohne --ding: ein Stellweg ohne Beschreibung -> kein Test mit Grund', b_ is None and '--ding' in g_)
        A3 = types.SimpleNamespace(stellweg=lambda n: {'name': n, 'steller': te.STELLER, 'normal': {'wort': 'aus', 'zusatz': {}}, 'schutz': [],
                                                       'geraet': {'entity': 'switch.test_x', 'woerter': {'aus': 'off', 'an': 'on'}, 'ablauf_s': 300}}, ent=lambda k: k)
        for tag_, b3_ in (('andere Entity', {'entity': 'switch.test_fremd', 'woerter': {'aus': 'off', 'an': 'on'}, 'ablauf_s': 300}), ('andere Woerter', {'entity': 'switch.test_x', 'woerter': {'aus': 'on', 'an': 'off'}, 'ablauf_s': 300})):
            try:
                Lauf(None, A3, '.').vorbedingungen('ding_x', b3_); gr_ = None
            except KeinTest as x_:
                gr_ = str(x_)
            except Exception as x_:
                gr_ = 'ANDERS %s' % type(x_).__name__
            chk('Stellweg mit Beschreibung am Standort, --ding mit %s -> kein Test' % tag_, gr_ is not None and 'nur die Entity des Standorts' in gr_)
        try:
            Lauf(None, A3, '.').vorbedingungen('ding_x', dict(A3.stellweg('ding_x')['geraet'])); gr_ = ''
        except Exception as x_:
            gr_ = str(x_)
        chk('Stellweg mit Beschreibung am Standort, dieselbe Beschreibung -> diese Vorbedingung haelt nicht auf', 'nur die Entity des Standorts' not in gr_)
        b_, g_ = ding_aus_standort(A2, 'gibt_es_nicht')
        chk('ohne --ding: unbekannter Stellweg -> kein Test mit Grund', b_ is None and 'kennt den Stellweg' in g_)
        _selbsttest_geraet(chk, tmp)   # TEST_GERAET_V1
    except Exception:
        import traceback
        chk('Ausnahme im Selbsttest: %s' % traceback.format_exc()[-600:].replace('\n', ' | '), False)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('%s SELBSTTEST: %d ok / %d FEHL' % (STAND_V3, ok[0], len(fehl)))
    return 1 if fehl else 0


class _AppAttrappe(object):   # APP_WELT_V1: Motor und Konfigurationsordner der App
    def __init__(self, scharf=False, ablegen_ok=True, lesbar=True):
        self.scharf, self.ablegen_ok, self.lesbar, self.abgelegt = scharf, ablegen_ok, lesbar, []

    def zustand(self):
        if not self.lesbar:
            raise IOError('weg')
        return {'geraete': {'ding_bad_hk': {'scharf': self.scharf}, 'ding_luefter': {'scharf': self.scharf}, 'heizkurve': {'scharf': self.scharf}}}

    def bericht_ablegen(self, pfad):
        if not self.ablegen_ok:
            raise IOError('SSH weg')
        self.abgelegt.append(os.path.basename(pfad))
        return '/addon_configs/x_energiesteuerung/stellweg_test/' + os.path.basename(pfad)


def _selbsttest_geraet(chk, tmp):   # TEST_GERAET_V1: drei Testgeraete (Heizkoerper mit zwei Kontakten, Luefter, Heizkurve mit Bestaetigung)
    from basis import treiber_geraet as tg
    D = tg._testgeraete()

    class A(object):
        def __init__(self, steller='ha_profil'):
            self.st = steller

        def geraete(self):
            return [D['luefter'], D['bad_hk'], D['haus'], D['waermepumpe']]

        def stellweg(self, n):
            return {'name': n, 'platz': None, 'steller': self.st, 'normal': {'wort': 'aus', 'zusatz': {}, 'text': 'x'}, 'schutz': []}

        def profil(self, gid):   # PROFIL_TEST_V1: das aufgeloeste Profil der Test-WP (Kontakt, zwei Zahlen, eine Auswahl, ein Zaehler, eine Meldung)
            k = 'switch.test_wp_kontakt'
            return {'ein': [{'dienst': 'switch.turn_on', 'entity': k, 'bestaetige': {'entity': 'sensor.test_wp_isg', 'wert': '4', 'frist_s': 120},
                             'ohne_bestaetigung': [{'dienst': 'persistent_notification.create', 'entity': None}, {'dienst': 'switch.turn_off', 'entity': k}]},
                            {'dienst': 'number.set_value', 'entity': 'number.test_wp_steigung', 'wert': 3}, {'dienst': 'number.set_value', 'entity': 'number.test_wp_komfort', 'wert': 30}],
                    'aus': [{'dienst': 'switch.turn_off', 'entity': k}, {'dienst': 'counter.increment', 'entity': None}, {'dienst': 'number.set_value', 'entity': 'number.test_wp_steigung', 'wert': 1},
                            {'dienst': 'select.select_option', 'entity': 'select.test_wp_art', 'wert': 'program'}]}

    def welt(steller='ha_profil', eta_folgt=True):
        h = tg.HaAttrappe(1765540800.0)
        for e, st in (('switch.test_b_oben', 'off'), ('switch.test_b_unten', 'on'),
                      ('switch.test_l_kontakt', 'off'), ('switch.test_wp_kontakt', 'off'), ('select.test_wp_art', 'program')):
            h.setze(e, st)
        h.setze('number.test_wp_steigung', '1.0', min=0, max=5, step=0.1)
        h.setze('number.test_wp_komfort', '5.0', min=5, max=30, step=0.5)
        h.setze('input_number.test_h_wunsch', '60.0', min=-100, max=100, step=10)
        h.setze('number.test_h_bestaetigt', '60.0')
        if eta_folgt:
            h.nach_dienst = lambda eid, neu: h.setze('number.test_h_bestaetigt', neu) \
                if eid == 'input_number.test_h_wunsch' else None
        home = tempfile.mkdtemp(dir=tmp)
        L_ = Lauf(h, A(steller), home, uhr=h.uhr, schlaf=h.schlaf, prozesse=lambda: ['1234'])
        L_.app = _AppAttrappe()
        return h, L_, home

    def bericht(home):
        d = os.path.join(home, 'b')
        f = [x for x in sorted(os.listdir(d)) if x.endswith('_bericht.json')] if os.path.isdir(d) else []
        return rahmen.json_lesen(os.path.join(d, f[-1]))[0] if f else None
    # PROFIL_TEST_V1 (V4): die WP -- jede Entity nur unveraendert, nie SG4 an, Zaehler und Meldung nie; bestanden
    h, L, home = welt()
    h.setze('switch.test_wp_kontakt', 'off', lc=h.t - 600)   # PROFIL_RUHE_V1: Kontakt seit 10 min aus = Ruhe
    L.app.zustand = lambda: {'geraete': {'sg_ready': {'scharf': False}}}
    _d0 = h.dienst

    def _dienst(domain, dienst, daten, _d0=_d0, h=h):   # die Attrappe kennt select_option nicht: hier wie HA (Zustand = Option)
        if dienst == 'select_option':
            h.log.append((h.t, domain, dienst, json.dumps(daten, sort_keys=True)))
            h.setze(daten['entity_id'], daten['option'])
            return
        return _d0(domain, dienst, daten)
    h.dienst = _dienst
    gw = geraet_am_stellweg(L.anlage_mod, 'sg_ready')
    del ZEILEN[:]
    rc = L.test_geraet('sg_ready', gw, True, os.path.join(home, 'b'))
    Bw = bericht(home)
    seqw = [(json.loads(x[3])['entity_id'], x[2], json.loads(x[3]).get('value', json.loads(x[3]).get('option'))) for x in h.log]
    chk('PROFIL_TEST_V1: WP -- Kontakt aus unveraendert, Steigung 1, Komfort 5, Betriebsart program je unveraendert, nie an, bestanden (%s)' % seqw,
        rc == 0 and Bw and Bw['ergebnis'] == 'bestanden' and [x[0] for x in seqw] == ['switch.test_wp_kontakt', 'number.test_wp_steigung', 'number.test_wp_komfort', 'select.test_wp_art']
        and all(x[1] != 'turn_on' for x in seqw) and Bw['entities'] == ['switch.test_wp_kontakt', 'number.test_wp_steigung', 'number.test_wp_komfort', 'select.test_wp_art'])
    # AKKU_TEST_V1 (V6): Hausakku -- je Entity unveraendert, dann Griff halten setzen (Zahl 0, Option hold), nachlesen, umgekehrt zurueck; bestanden
    h, L, home = welt()
    h.setze('number.test_a_ent', '5000.0', min=0, max=10000, step=1)
    h.setze('number.test_a_lad', '3000.0', min=0, max=10000, step=1)
    h.setze('select.test_a_modus', 'auto')
    L.app.zustand = lambda: {'geraete': {'hausakku': {'scharf': False}}}
    GA = {'id': 'akku', 'stellweg': 'hausakku', 'schalten': {'art': 'akku', 'griffe': {
        'halten': [{'entity': 'number.test_a_ent', 'wert': 0}, {'entity': 'select.test_a_modus', 'wert': 'hold'}],
        'laden_grenze': [{'entity': 'number.test_a_lad', 'wert': '$w'}]}}}
    n0 = len(h.log)
    del ZEILEN[:]
    rc = L.test_geraet('hausakku', GA, True, os.path.join(home, 'b'))
    Ba = bericht(home)
    seqa = [(json.loads(x[3])['entity_id'], json.loads(x[3]).get('value', json.loads(x[3]).get('option'))) for x in h.log[n0:]]
    chk('AKKU_TEST_V1: unveraendert je Entity, Griff halten (0, hold), zurueck (auto, 5000), bestanden, Stand wie vorher (%s)' % seqa,
        rc == 0 and Ba and Ba['ergebnis'] == 'bestanden' and seqa == [('number.test_a_ent', 5000.0), ('select.test_a_modus', 'auto'), ('number.test_a_lad', 3000.0),
                                                                    ('number.test_a_ent', 0), ('select.test_a_modus', 'hold'), ('select.test_a_modus', 'auto'), ('number.test_a_ent', 5000.0)]
        and h.z['select.test_a_modus']['state'] == 'auto' and float(h.z['number.test_a_ent']['state']) == 5000.0)
    GB = {'id': 'akku', 'stellweg': 'hausakku', 'schalten': {'art': 'akku', 'griffe': {'laden_grenze': [{'entity': 'number.test_a_lad', 'wert': '$w'}]}}}
    del ZEILEN[:]
    chk('AKKU_TEST_V1: ohne Griff halten/nicht_laden -> KEIN TEST (rc 1), nichts gesendet', L.test_geraet('hausakku', GB, True, os.path.join(home, 'b')) == 1
        and any('KEIN TEST' in z for z in ZEILEN) and len(h.log) == n0 + 7)
    # KNOPF_V1, SPAET_V1, WIRKUNG_TEST_V1 (V9): Homevolt (Betriebsart erst nach Local mode da), Sofar (Knopf uebernimmt), die Messung sagt, ob der Akku folgt
    GH = {'id': 'akku', 'stellweg': 'hausakku', 'schalten': {'art': 'akku', 'griffe': {'halten': [{'entity': 'switch.test_h_lokal', 'wert': 'on'}, {'entity': 'select.test_h_art', 'wert': 'solar'}]}}}
    GS = {'id': 'akku', 'stellweg': 'hausakku', 'schalten': {'art': 'akku', 'griffe': {'halten': [
        {'entity': 'number.test_s_min', 'wert': 0}, {'entity': 'button.test_s_update', 'wert': 'press'}, {'entity': 'select.test_s_art', 'wert': 'passiv'}]}}}
    for nam, G_, folgt, leer, soll_rc in (('spaet', GH, True, False, 0), ('knopf', GS, True, False, 0), ('folgt nicht', GH, False, False, 1), ('ruht', GH, False, True, 0)):
        h, L, home = welt()
        h.setze('switch.test_h_lokal', 'off')
        h.setze('select.test_h_art', 'idle')
        h.setze('number.test_s_min', '-5000.0', min=-9000, max=9000, step=1)
        h.setze('button.test_s_update', 'unknown')
        h.setze('select.test_s_art', 'selbst')
        L.app.zustand = lambda: {'geraete': {'hausakku': {'scharf': False}}}
        am0, z0_ = L.anlage_mod, h.zustand

        class _AM(object):
            def __getattr__(self, n_, am0=am0):
                return getattr(am0, n_)

            def ent(self, r_, am0=am0):
                return 'sensor.test_leistung' if r_ in ('akku.entlade_w', 'akku.lade_w') else am0.ent(r_)
        L.anlage_mod = _AM()

        def _zust(eid, h=h, z0_=z0_, folgt=folgt, leer=leer):
            if eid == 'sensor.test_leistung':
                gestellt = h.z['select.test_h_art']['state'] == 'solar' or h.z['select.test_s_art']['state'] == 'passiv'
                return {'state': '40' if leer or (folgt and gestellt) else '1.8', 'attributes': {'unit_of_measurement': 'W' if leer or (folgt and gestellt) else 'kW'}}
            z_ = z0_(eid)
            return dict(z_, state='unavailable') if eid == 'select.test_h_art' and h.z['switch.test_h_lokal']['state'] != 'on' else z_
        h.zustand = _zust
        n0 = len(h.log)
        del ZEILEN[:]
        rc = L.test_geraet('hausakku', G_, True, os.path.join(home, 'b'))
        sq = [(json.loads(x[3])['entity_id'].split('.')[0], x[2], json.loads(x[3]).get('option', json.loads(x[3]).get('value'))) for x in h.log[n0:]]
        zu = {'spaet': [('switch', 'turn_off', None), ('switch', 'turn_on', None), ('select', 'select_option', 'solar'), ('select', 'select_option', 'idle'), ('switch', 'turn_off', None)],
              'knopf': [('number', 'set_value', -5000.0), ('select', 'select_option', 'selbst'), ('number', 'set_value', 0), ('button', 'press', None), ('select', 'select_option', 'passiv'),
                        ('select', 'select_option', 'selbst'), ('number', 'set_value', -5000.0), ('button', 'press', None)]}.get(nam, sq)
        t4 = ' '.join(z_ for z_ in ZEILEN if 'SCHRITT 4w' in z_)
        chk('AKKU_TEST %s: rc %s, Reihenfolge, alles zurueck (%s | %s)' % (nam, rc, sq, t4[:90]), rc == soll_rc and sq == zu and h.z['switch.test_h_lokal']['state'] == 'off' and h.z['select.test_h_art']['state'] == 'idle'
            and h.z['select.test_s_art']['state'] == 'selbst' and float(h.z['number.test_s_min']['state']) == -5000.0
            and {'spaet': ': ok', 'knopf': ': ok', 'folgt nicht': 'FEHLER', 'ruht': 'uebersprungen'}[nam] in t4)
        if nam == 'folgt nicht':   # Rueckweg aus der Datei: was mit seinem Schalter schon wieder weg ist, haelt die anderen nicht auf
            h.setze('number.test_s_min', '7', min=-9000, max=9000, step=1)
            rc = L.zurueck_aus_geraet({'gesichert_am': rahmen.iso(dt.datetime.fromtimestamp(L.uhr(), dt.timezone.utc)), 'spaet': ['select.test_h_art'],
                                       'entities': {'number.test_s_min': '-5000.0', 'select.test_h_art': 'idle', 'switch.test_h_lokal': 'off'}}, True)
            chk('AKKU_TEST Rueckweg aus der Datei: die spaete Einstellung ist weg, der Rest geht zurueck (rc %s)' % rc, rc == 0 and float(h.z['number.test_s_min']['state']) == -5000.0)
    # FERNSTART_TEST_V1 (V7): Start-Knopf nur lesend -- bestanden ohne einen einzigen Dienst; Knopf fehlt oder Status unlesbar -> KEIN TEST
    h, L, home = welt()
    h.setze('button.test_fs_start', 'unavailable')
    h.setze('sensor.test_fs_status', 'off')
    L.app.zustand = lambda: {'geraete': {'ding_fs': {'scharf': False}}}
    GF = {'id': 'fs', 'stellweg': 'ding_fs', 'schalten': {'art': 'fernstart', 'normal': 'aus', 'kontakte': [{'id': 'start', 'entity': 'button.test_fs_start', 'ziel': None}],
                                                       'status': {'entity': 'sensor.test_fs_status', 'bereit': ['programmed'], 'laeuft': ['in_use']}}}
    n0 = len(h.log)
    del ZEILEN[:]
    rc = L.test_geraet('ding_fs', GF, True, os.path.join(home, 'b'))
    Bf = bericht(home)
    chk('FERNSTART_TEST_V1: Knopf vorhanden (nicht verfuegbar), Status lesbar -> bestanden, kein Dienst gerufen (%s)' % (h.log[n0:],),
        rc == 0 and Bf and Bf['ergebnis'] == 'bestanden' and len(h.log) == n0 and Bf['entities'] == ['button.test_fs_start', 'sensor.test_fs_status'])
    h.setze('sensor.test_fs_status', 'programmed')   # KNOPF_ZU_V1 (Echtfall 23.12.): startbereit, der einzige Weg bleibt gesperrt
    del ZEILEN[:]
    sch_, n_sch = L.schlaf, []
    L.schlaf = lambda s: n_sch.append(s)
    chk('KNOPF_ZU_V1: startbereit, Start-Knopf bleibt gesperrt -> nicht bestanden, mit Rat, kein Dienst', L.test_geraet('ding_fs', GF, True, os.path.join(home, 'b')) == 1
        and any('bleibt unavailable' in z for z in ZEILEN) and len(h.log) == n0 and n_sch == [5.0] * KNOPF_ZU_MAL)
    GP = dict(GF, schalten=dict(GF['schalten'], programm={'entity': 'sensor.test_fs_status'}))
    chk('KNOPF_ZU_V1: mit eingerichtetem Programm zaehlt der Knopf nicht', L.test_geraet('ding_fs', GP, True, os.path.join(home, 'b')) == 0 and len(h.log) == n0)
    L.schlaf = lambda s: h.setze('button.test_fs_start', 'unknown')
    chk('KNOPF_ZU_V1: der Knopf kommt etwas spaeter -> bestanden', L.test_geraet('ding_fs', GF, True, os.path.join(home, 'b')) == 0 and len(h.log) == n0)
    L.schlaf = sch_
    h.z.pop('button.test_fs_start', None)
    del ZEILEN[:]
    chk('FERNSTART_TEST_V1: Knopf fehlt in HA -> KEIN TEST (rc 1), kein Dienst', L.test_geraet('ding_fs', GF, True, os.path.join(home, 'b')) == 1
        and any('KEIN TEST' in z for z in ZEILEN) and len(h.log) == n0)
    h.setze('button.test_fs_start', 'unknown')
    h.setze('sensor.test_fs_status', 'unavailable')
    del ZEILEN[:]
    chk('FERNSTART_TEST_V1: Status nicht lesbar -> KEIN TEST (rc 1)', L.test_geraet('ding_fs', GF, True, os.path.join(home, 'b')) == 1 and len(h.log) == n0)
    def _ha_weg(eid):
        raise IOError('HA nicht erreichbar')
    h.zustand = _ha_weg
    del ZEILEN[:]
    try:
        rc = L.test_geraet('ding_fs', GF, True, os.path.join(home, 'b'))
    except Exception as x:
        rc = repr(x)
    chk('FERNSTART_TEST_V1: HA nicht erreichbar -> KEIN TEST mit Grund, kein Absturz (%s)' % rc, rc == 1 and any('KEIN TEST: Start-Knopf nicht lesbar' in z for z in ZEILEN)
        and len(h.log) == n0)
    _selbsttest_anzeige(chk, welt, GA, GF)   # SCHALT_TEST_V1
    _selbsttest_unveraendert(chk, welt, bericht)   # UNVERAENDERT_TEST_V1, LEISTUNG_TEST_V1 (V8)
    _selbsttest_profil_ruhe(chk, welt, bericht)   # PROFIL_RUHE_V1 (V5)
    _selbsttest_profil_luecke(chk, welt, bericht)   # ZP Paket 9 MUSS
    # APP_MOTOR_V1: in der App -- test.json und Sperre im Heim des Treibers, nicht scharf beim Motor dieser App, Schritt 7 entfaellt
    h, L, home = welt()
    kh_ = tempfile.mkdtemp(dir=tmp)
    L.heim_treiber = kh_
    L.app = MotorHier('http://127.0.0.1:1')
    L.app.zustand = lambda: {'geraete': {'ding_bad_hk': {'scharf': False}}}
    g = geraet_am_stellweg(L.anlage_mod, 'ding_bad_hk')
    del ZEILEN[:]
    t_pfade = []
    _tj = L.test_json_schreiben

    def _tj2(name, _tj=_tj):
        _tj(name)
        t_pfade.append(L.test_pfad(name))
    L.test_json_schreiben = _tj2
    rc = L.test_geraet('ding_bad_hk', g, True, os.path.join(home, 'b'))
    B = bericht(home)
    chk('APP_MOTOR_V1: test.json im Heim des Treibers (--treiber-heim), Bericht im Ordner --bericht, Schritt 7 ohne Ablegen, bestanden (%s)' % t_pfade,
        rc == 0 and B and B['ergebnis'] == 'bestanden' and t_pfade == [os.path.join(kh_, 'treiber', 'ding_bad_hk', 'test.json')]
        and not os.path.exists(t_pfade[0]) and any('liegt schon dort, wo der Motor ihn zaehlt' in z for z in ZEILEN)
        and sorted(os.listdir(os.path.join(home, 'b')))[0].endswith('_ding_bad_hk_bericht.json')
        and all(f_.endswith(('_ding_bad_hk_bericht.json', '_ding_bad_hk_bericht.txt', '_ding_bad_hk_sicherung.json')) for f_ in os.listdir(os.path.join(home, 'b'))))
    h, L, home = welt()
    L.heim_treiber = os.path.join(tmp, 'kh_sperre')
    os.makedirs(os.path.join(L.heim_treiber, 'treiber'))
    import fcntl
    fh_ = open(os.path.join(L.heim_treiber, 'treiber', 'sperre_geraet_ding_bad_hk.lock'), 'a')
    fcntl.flock(fh_, fcntl.LOCK_EX)
    try:
        chk('APP_MOTOR_V1: die Geraete-Sperre im Heim des Treibers zaehlt', L.sperre_frei_geraet('ding_bad_hk') is False)
    finally:
        fh_.close()
    h, L, home = welt()
    chk('APP_MOTOR_V1: ohne --treiber-heim test.json unter HOME (wie vorher)', L.test_pfad('x') == os.path.join(home, 'treiber', 'x', 'test.json'))
    for u_ in ('http://192.0.2.2:8770', 'https://127.0.0.1:8770', 'http://127.0.0.1:8770/x'):
        try:
            MotorHier(u_)
            ok_ = False
        except KeinTest:
            ok_ = True
        chk('APP_MOTOR_V1: ES_MOTOR_URL nur http://127.0.0.1:<port> (%s)' % u_, ok_)
    alt_ = os.environ.get('ES_MOTOR_URL')
    os.environ['ES_MOTOR_URL'] = 'http://127.0.0.1:9'
    try:
        L3 = Lauf(None, None, '.')
        chk('APP_MOTOR_V1: mit ES_MOTOR_URL fragt app_weg den Motor dieser App', isinstance(L3.app_weg(), MotorHier))
        L4 = Lauf(None, None, '.')
        try:
            L4.app_nicht_scharf('ding_x')
            ok_ = False
        except KeinTest as x_:
            ok_ = 'Motor der App nicht lesbar' in str(x_)
        chk('APP_MOTOR_V1: Motor nicht erreichbar -> KEIN TEST (nie still)', ok_)
    finally:
        if alt_ is None:
            os.environ.pop('ES_MOTOR_URL', None)
        else:
            os.environ['ES_MOTOR_URL'] = alt_
    h, L, home = welt()
    g = geraet_am_stellweg(L.anlage_mod, 'ding_bad_hk')
    del ZEILEN[:]
    rc = L.test_geraet('ding_bad_hk', g, True, os.path.join(home, 'b'))
    B = bericht(home)
    seq = [(json.loads(x[3])['entity_id'][-5:], x[2]) for x in h.log]
    chk('V3 Bad (zwei Kontakte): oben aus -> unveraendert, an, aus; unten an -> nur unveraendert; bestanden (%s)' % seq, rc == 0 and B['ergebnis'] == 'bestanden'
        and seq == [('_oben', 'turn_off'), ('_oben', 'turn_on'), ('_oben', 'turn_off'), ('unten', 'turn_on')] and B['steller'] == 'ha_profil'
        and B['stand'] == STAND_V3 and B['stellweg'] == 'ding_bad_hk' and not os.path.exists(L.test_pfad('ding_bad_hk')))
    Hs = dict(D['haus'], umschalten_sperren=[{'entity': 'input_boolean.test_h_abgesenkt', 'op': '==', 'wert': 'on', 'unlesbar': 'wahr', 'text': 'abgesenkt'}])
    for text_, st_ in (('Sperre an', 'on'), ('Sperre unlesbar', None)):
        h2, L2, home2 = welt()
        if st_:
            h2.setze('input_boolean.test_h_abgesenkt', st_)
        del ZEILEN[:]
        rc2 = L2.test_geraet('heizkurve', Hs, True, os.path.join(home2, 'b'))
        chk('TEST_SPERREN_V1 (M5): %s -> kein Test, nichts gesendet' % text_, rc2 == 1 and h2.log == [] and any('umschalten_sperren' in z for z in ZEILEN))
    Hs2 = dict(D['haus'], umschalten_sperren=[{'entity': 'input_boolean.test_h_fehlt', 'op': '==', 'wert': 'on', 'unlesbar': 'falsch', 'text': 'x'}])
    h2, L2, home2 = welt()
    del ZEILEN[:]
    rc2 = L2.test_geraet('heizkurve', Hs2, True, os.path.join(home2, 'b'))
    chk('TEST_SPERREN_V1 (M5): unlesbar = gesperrt, auch wenn die Bedingung unlesbar falsch sagt', rc2 == 1 and h2.log == [])
    h2, L2, home2 = welt()
    h2.setze('input_boolean.test_h_abgesenkt', 'off')
    alt_nd = h2.nach_dienst

    def nd2(eid, neu, h2=h2, alt_nd=alt_nd):
        alt_nd(eid, neu)
        h2.setze('input_boolean.test_h_abgesenkt', 'on')   # waehrend des Tests beginnt der Urlaub
    h2.nach_dienst = nd2
    del ZEILEN[:]
    rc2 = L2.test_geraet('heizkurve', Hs, True, os.path.join(home2, 'b'))
    chk('TEST_SPERREN_V1 (M5): Sperre kommt waehrend des Tests -> Abbruch, kein weiterer Testwert (%s)' % [json.loads(x[3]).get('value') for x in h2.log],
        rc2 == 1 and [json.loads(x[3]).get('value') for x in h2.log] == [60.0])
    h2, L2, home2 = welt()
    h2.setze('input_boolean.test_h_abgesenkt', 'off')
    del ZEILEN[:]
    rc2 = L2.test_geraet('heizkurve', Hs, True, os.path.join(home2, 'b'))
    chk('TEST_SPERREN_V1 (M5): Sperre aus -> Test laeuft', rc2 == 0)
    chk('APP_WELT_V1: bestandener Bericht in den Konfigurationsordner der App gelegt', L.app.abgelegt and L.app.abgelegt[0].endswith('_ding_bad_hk_bericht.json'))
    for text_, app_ in (('App zeigt das Geraet scharf', _AppAttrappe(scharf=True)), ('Motor der App unlesbar', _AppAttrappe(lesbar=False))):
        h2, L2, home2 = welt()
        L2.app = app_
        del ZEILEN[:]
        rc2 = L2.test_geraet('ding_bad_hk', geraet_am_stellweg(L2.anlage_mod, 'ding_bad_hk'), True, os.path.join(home2, 'b'))
        chk('APP_WELT_V1: %s -> kein Test, nichts gesendet' % text_, rc2 == 1 and h2.log == [] and app_.abgelegt == [])
    h2, L2, home2 = welt()   # ERNEUERN_V1: scharf + --erneuern -> der Test laeuft, test.json liegt vor dem ersten Senden, am Ende weg
    L2.app = _AppAttrappe(scharf=True)
    L2.erneuern = True
    tj_ = []
    _dienst = h2.dienst

    def _dienst_merk(*a, **k):
        tj_.append(os.path.exists(L2.test_pfad('ding_bad_hk')))
        return _dienst(*a, **k)
    h2.dienst = _dienst_merk
    del ZEILEN[:]
    rc2 = L2.test_geraet('ding_bad_hk', geraet_am_stellweg(L2.anlage_mod, 'ding_bad_hk'), True, os.path.join(home2, 'b'))
    chk('ERNEUERN_V1: scharf mit --erneuern -> Test bestanden, jedes Senden unter test.json, danach test.json weg (%s %s)' % (rc2, tj_),
        rc2 == 0 and h2.log != [] and tj_ and all(tj_) and not os.path.exists(L2.test_pfad('ding_bad_hk')) and bericht(home2)['ergebnis'] == 'bestanden')
    h2, L2, home2 = welt()
    L2.app = _AppAttrappe(scharf=True)
    L2.erneuern = True
    del ZEILEN[:]
    _alt_ts = te.TEST_SPERRE
    te.TEST_SPERRE = False
    try:
        rc2 = L2.test_geraet('ding_bad_hk', geraet_am_stellweg(L2.anlage_mod, 'ding_bad_hk'), True, os.path.join(home2, 'b'))
    finally:
        te.TEST_SPERRE = _alt_ts
    chk('ERNEUERN_V1: --erneuern nur, wenn genannt', erneuern_aus(['--stellweg', 'x', '--erneuern']) and not erneuern_aus(['--stellweg', 'x', '--ausfuehren']))
    chk('ERNEUERN_V1: scharf mit --erneuern, aber der Treiber liest keine Test-Sperre -> kein Test, nichts gesendet', rc2 == 1 and h2.log == [])
    h2, L2, home2 = welt()
    L2.app = _AppAttrappe(ablegen_ok=False)
    del ZEILEN[:]
    rc2 = L2.test_geraet('ding_bad_hk', geraet_am_stellweg(L2.anlage_mod, 'ding_bad_hk'), True, os.path.join(home2, 'b'))
    chk('APP_WELT_V1: Ablegen in der App scheitert -> rc 1, Bericht bleibt hier', rc2 == 1 and bericht(home2)['ergebnis'] == 'bestanden'
        and any('nicht in der App' in z for z in ZEILEN))
    h2, L2, home2 = welt(eta_folgt=False)
    h2.setze('number.test_h_bestaetigt', '50.0')
    del ZEILEN[:]
    L2.test_geraet('heizkurve', geraet_am_stellweg(L2.anlage_mod, 'heizkurve'), True, os.path.join(home2, 'b'))
    chk('APP_WELT_V1: nicht bestanden -> nichts in die App gelegt', L2.app.abgelegt == [])
    chk('V3 Bad: Endstand = Sicherung', h.z['switch.test_b_oben']['state'] == 'off' and h.z['switch.test_b_unten']['state'] == 'on')
    h, L, home = welt()
    del ZEILEN[:]
    rc = L.test_geraet('heizkurve', geraet_am_stellweg(L.anlage_mod, 'heizkurve'), True, os.path.join(home, 'b'))
    B = bericht(home)
    vals = [json.loads(x[3]).get('value') for x in h.log]
    chk('V3 Heizkurve: 60 neu, Bestaetigung, 70, Bestaetigung, 60 zurueck; bestanden (%s)' % vals, rc == 0 and vals == [60.0, 70.0, 60.0] and B['ergebnis'] == 'bestanden')
    class HaSync(tg.HaAttrappe):   # RUECK_SYNC_RUHE_V1: wie heizkurve_stepper.yaml -- Wunsch -> ETA (for 2 s, ETA meldet nach ETA_S), ETA -> Wunsch (for 3 s)
        ETA_S = 0.5   # die ETA-Entity zeigt den gesendeten Wert sofort (optimistisch) -- so trat das Echo am 13.12. auf
        W_, E_ = 'input_number.test_h_wunsch', 'number.test_h_bestaetigt'

        def __init__(self, t):
            tg.HaAttrappe.__init__(self, t)
            self.ereig = []

        def plane(self, dt_, fn):
            self.nr_ = getattr(self, 'nr_', 0) + 1
            self.ereig.append((self.t + dt_, self.nr_, fn))

        def _bis(self, ziel):
            while True:
                f = sorted((x for x in self.ereig if x[0] <= ziel), key=lambda y: (y[0], y[1]))
                if not f:
                    break
                self.ereig.remove(f[0])
                self.t = max(self.t, f[0][0])
                f[0][2]()
            self.t = max(self.t, ziel)

        def uhr(self):
            self._bis(self.t)
            return self.t

        def schlaf(self, s_):
            self._bis(self.t + s_)

        def wert(self, e):
            return self.z[e]['state']

        def wunsch_geaendert(self):
            t_ = self.t
            self.plane(2.0, lambda: self.stepper(t_))

        def stepper(self, t_):
            if self.z[self.W_]['lc'] > t_ + 1e-9 or self.wert(self.W_) == self.wert(self.E_):
                return   # for 2 s gebrochen oder nichts zu tun
            w = self.wert(self.W_)
            self.plane(self.ETA_S, lambda: self.eta(w))

        def eta(self, w):
            if self.wert(self.E_) != w:
                self.setze(self.E_, w)
                t_ = self.t
                self.plane(3.0, lambda: self.sync(t_))

        def sync(self, t_):
            if self.z[self.E_]['lc'] > t_ + 1e-9 or self.wert(self.E_) == self.wert(self.W_):
                return
            self.setze(self.W_, self.wert(self.E_), min=-100, max=100, step=10)
            self.wunsch_geaendert()

    for phase_ in (0.0, 0.5, 1.0, 1.5):
        hs_ = HaSync(1765540800.0 + phase_)
        for e_, st_ in (('switch.test_b_oben', 'off'), ('switch.test_b_unten', 'on'), ('switch.test_l_kontakt', 'off')):
            hs_.setze(e_, st_)
        hs_.setze(hs_.W_, '60.0', min=-100, max=100, step=10)
        hs_.setze(hs_.E_, '60.0')
        hs_.nach_dienst = lambda eid, neu, hs_=hs_: hs_.wunsch_geaendert() if eid == hs_.W_ else None
        homes_ = tempfile.mkdtemp(dir=tmp)
        Ls_ = Lauf(hs_, A(), homes_, uhr=hs_.uhr, schlaf=hs_.schlaf, prozesse=lambda: ['1234'])
        Ls_.app = _AppAttrappe()
        del ZEILEN[:]
        rcs_ = Ls_.test_geraet('heizkurve', geraet_am_stellweg(Ls_.anlage_mod, 'heizkurve'), True, os.path.join(homes_, 'b'))
        hs_.schlaf(60.0)
        chk('RUECK_SYNC_RUHE_V1 (Echtfall 13.12.): Stepper + Rueck-Sync, Phase %.1f s -> bestanden, danach Wunsch und ETA wieder 60 (rc %s, %s/%s)' % (
            phase_, rcs_, hs_.wert(hs_.W_), hs_.wert(hs_.E_)), rcs_ == 0 and hs_.wert(hs_.W_) == '60.0' and hs_.wert(hs_.E_) == '60.0')
    h, L, home = welt(eta_folgt=False)
    h.setze('number.test_h_bestaetigt', '50.0')
    del ZEILEN[:]
    rc = L.test_geraet('heizkurve', geraet_am_stellweg(L.anlage_mod, 'heizkurve'), True, os.path.join(home, 'b'))
    vals = [json.loads(x[3]).get('value') for x in h.log]
    chk('V3 Heizkurve, ETA zeigt den Wunsch nicht: kein +schritt, nicht bestanden (%s)' % vals, rc == 1 and vals == [60.0] and bericht(home)['ergebnis'] == 'ABBRUCH')
    h, L, home = welt(eta_folgt=False)
    del ZEILEN[:]
    rc = L.test_geraet('heizkurve', geraet_am_stellweg(L.anlage_mod, 'heizkurve'), True, os.path.join(home, 'b'))
    vals = [json.loads(x[3]).get('value') for x in h.log]
    chk('V3 Heizkurve, ETA folgt +schritt nicht: zurueck auf 60, nicht bestanden (%s)' % vals, rc == 1 and vals == [60.0, 70.0, 60.0]
        and bericht(home)['ergebnis'] == 'ABBRUCH' and h.z['input_number.test_h_wunsch']['state'] == '60.0')
    h, L, home = welt()
    del ZEILEN[:]
    rc = L.test_geraet('ding_luefter', geraet_am_stellweg(L.anlage_mod, 'ding_luefter'), False, os.path.join(home, 'b'))
    chk('V3 ohne --ausfuehren: nichts gesendet, keine test.json', rc == 0 and h.log == [] and not os.path.exists(L.test_pfad('ding_luefter')))
    h, L, home = welt(steller='eigen')
    del ZEILEN[:]
    rc = L.test_geraet('ding_luefter', geraet_am_stellweg(L.anlage_mod, 'ding_luefter'), True, os.path.join(home, 'b'))
    chk('V3 Steller eigen -> kein Test', rc == 1 and h.log == [] and any('Steller' in z for z in ZEILEN))
    h, L, home = welt()
    del ZEILEN[:]
    A.profil = lambda self_, gid: (_ for _ in ()).throw(ValueError('Platzhalter $rolle:wp.x unaufloesbar'))   # V4: Profil nicht aufloesbar -> kein Test
    try:
        rc = L.test_geraet('sg_ready', geraet_am_stellweg(L.anlage_mod, 'sg_ready'), True, os.path.join(home, 'b'))
    finally:
        del A.profil
    chk('V4 Profil-Geraet (WP) mit unaufloesbarem Profil -> kein Test, nichts gesendet', rc == 1 and h.log == [] and any('Profil' in z for z in ZEILEN))
    h, L, home = welt()
    h.nach_dienst = lambda eid, neu: h.setze('switch.test_l_kontakt', 'on') if neu == 'off' and eid.endswith('test_l_kontakt') and len(h.log) == 3 else None
    del ZEILEN[:]
    rc = L.test_geraet('ding_luefter', geraet_am_stellweg(L.anlage_mod, 'ding_luefter'), True, os.path.join(home, 'b'))
    chk('V3 Luefter: harmlos aus nicht zurueckgelesen -> ABBRUCH, Zurueckstellen versucht', rc in (1, 2) and bericht(home)['ergebnis'] != 'bestanden')
    h, L, home = welt()
    del ZEILEN[:]
    L.test_geraet('ding_bad_hk', geraet_am_stellweg(L.anlage_mod, 'ding_bad_hk'), True, os.path.join(home, 'b'))
    sp = [x for x in os.listdir(os.path.join(home, 'b')) if x.endswith('_sicherung.json')][0]
    h.setze('switch.test_b_unten', 'off')
    del ZEILEN[:]
    rc = L.zurueck_aus(os.path.join(home, 'b', sp), True)
    chk('V3 Rueckweg aus der Sicherung (alle Entities)', rc == 0 and h.z['switch.test_b_unten']['state'] == 'on')
    p = os.path.join(home, 'treiber', 'sperre_geraet_ding_bad_hk.lock')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    import fcntl
    fh = open(p, 'a')
    fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
    try:
        chk('V3 Geraete-Sperre belegt -> nicht frei', L.sperre_frei_geraet('ding_bad_hk') is False)
    finally:
        fcntl.flock(fh, fcntl.LOCK_UN)
        fh.close()
    chk('V3 Geraete-Sperre frei', L.sperre_frei_geraet('ding_bad_hk') is True)
    fh = open(p, 'a')
    fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
    n_ = [0]

    def schlaf_(x):
        h.schlaf(x)
        n_[0] += 1
        if n_[0] == 3:
            fcntl.flock(fh, fcntl.LOCK_UN)
    L.schlaf = schlaf_
    t_ = h.t
    L.warte_geraet('ding_bad_hk')
    fh.close()
    chk('V3 wartet, bis die Geraete-Sperre frei ist (3 s)', h.t - t_ >= 3.0)


def _selbsttest_unveraendert(chk, welt, bericht):   # UNVERAENDERT_TEST_V1, LEISTUNG_TEST_V1 (V8)
    def lauf(name, G, setzen):
        h, L, home = welt()
        setzen(h)
        alt = h.dienst

        def dienst(dom, dn, daten):   # die Attrappe um water_heater/climate ergaenzt
            if dn in ('set_operation_mode', 'set_temperature'):
                h.log.append((h.t, dom, dn, json.dumps(daten, sort_keys=True)))
                z = h.z[daten['entity_id']]
                if dn == 'set_operation_mode':
                    z['state'] = daten['operation_mode']
                else:
                    z['attributes']['temperature'] = daten['temperature']
                return []
            return alt(dom, dn, daten)
        h.dienst = dienst
        L.app.zustand = lambda: {'geraete': {name: {'scharf': False}}}
        n0 = len(h.log)
        del ZEILEN[:]
        rc = L.test_geraet(name, G, True, os.path.join(home, 'b'))
        return rc, [(x[1], x[2], json.loads(x[3])) for x in h.log[n0:]], bericht(home), list(ZEILEN), h

    B = {'id': 'ww', 'stellweg': 'ding_ww', 'schalten': {'art': 'betriebsart', 'entity': 'water_heater.t_ww', 'normal': 'eco', 'stufen': [{'id': 'wp', 'wert': 'heat_pump'}]}}
    rc, log, be, zl, h = lauf('ding_ww', B, lambda h: h.setze('water_heater.t_ww', 'eco', temperature=48))
    chk('UNVERAENDERT_TEST_V1: Betriebsart am Warmwasserbereiter -> bestanden, genau ein Dienst mit der bestehenden Betriebsart (%s)' % (log,),
        rc == 0 and be['ergebnis'] == 'bestanden' and len(log) == 1 and log[0][1] == 'set_operation_mode' and log[0][2]['operation_mode'] == 'eco')
    rc, log, be, zl, h = lauf('ding_ww', dict(B, schalten=dict(B['schalten'], entity='select.t_ww')), lambda h: h.setze('select.t_ww', 'eco', options=['eco', 'heat_pump']))
    chk('UNVERAENDERT_TEST_V1: Betriebsart an einer Auswahl -> bestanden, ein Dienst (%s)' % (log,), rc == 0 and len(log) == 1 and log[0][1] == 'select_option')
    rc, log, be, zl, h = lauf('ding_ww', B, lambda h: h.setze('water_heater.t_ww', 'unavailable'))
    chk('UNVERAENDERT_TEST_V1: Betriebsart nicht lesbar -> KEIN TEST, nichts gesendet', rc == 1 and not log and any('KEIN TEST' in z for z in zl))
    chk('WIRKUNG_OFFEN_V1: Betriebsart: der Bericht nennt, was er nicht geprueft hat', lauf('ding_ww', B, lambda h: h.setze('water_heater.t_ww', 'eco', temperature=48))[2].get('nicht_geprueft') == OFFEN_GERAET)
    W = {'id': 'wp', 'stellweg': 'sg_ready', 'schalten': {'art': 'wp', 'normal': 'frei', 'griffe': {
        'anheben': [{'entity': 'climate.t_wp', 'plus': 2}, {'entity': 'number.t_soll', 'plus': 2}], 'sperren': [{'entity': 'switch.t_sperre', 'wert': 'on'}, {'entity': 'climate.t_wp', 'wert': 15}]}}}

    def wset(h, **x):
        h.setze('climate.t_wp', 'heat', **dict({'temperature': 21.5, 'min_temp': 10, 'max_temp': 30, 'target_temp_step': 0.5}, **x))
        h.setze('number.t_soll', '35', min=20, max=60, step=1)
        h.setze('switch.t_sperre', 'off')
    rc, log, be, zl, h = lauf('sg_ready', W, wset)
    chk('UNVERAENDERT_TEST_V1: Waermepumpe ueber Griffe -> bestanden, je Entity einmal der bestehende Wert, die Sperre nie an (%s)' % (log,),
        rc == 0 and be['ergebnis'] == 'bestanden' and len(log) == 3 and log[0][1] == 'set_temperature' and log[0][2]['temperature'] == 21.5
        and [x[1] for x in log[1:]] == ['set_value', 'turn_off'] and float(log[1][2]['value']) == 35.0)
    chk('WIRKUNG_OFFEN_V1: Waermepumpe: bestanden, aber der Bericht sagt, dass ihre Reaktion nicht geprueft ist', be.get('nicht_geprueft') == OFFEN_WP)
    rc, log, be, zl, h = lauf('sg_ready', W, lambda h: wset(h, temperature=None))
    chk('UNVERAENDERT_TEST_V1: ohne Solltemperatur -> KEIN TEST mit Grund', rc == 1 and not log and any('keine Solltemperatur' in z for z in zl))
    TH = {'id': 'th', 'stellweg': 'ding_th', 'schalten': {'art': 'thermostat', 'entity': 'climate.t_th', 'normal': 'frei', 'profil': None}, 'waerme': {'bauart': 'raum', 'kw': 2, 'plus_k': 1.5}}
    rc, log, be, zl, h = lauf('ding_th', TH, lambda h: h.setze('climate.t_th', 'heat', temperature=20.5, min_temp=5, max_temp=30))
    chk('STROMHEIZUNG_V1: Thermostat -> bestanden, genau einmal die bestehende Soll-Temperatur (%s)' % (log,), rc == 0 and be['ergebnis'] == 'bestanden' and len(log) == 1 and log[0][1] == 'set_temperature' and log[0][2]['temperature'] == 20.5)
    rc, log, be, zl, h = lauf('ding_th', TH, lambda h: h.setze('climate.t_th', 'off', temperature=20.5, min_temp=5, max_temp=30))
    chk('STROMHEIZUNG_V1: Thermostat aus -> KEIN TEST, nichts gesendet', rc == 1 and not log and any('KEIN TEST' in z for z in zl))
    H = {'id': 'hz', 'stellweg': 'ding_hz', 'leistung': {'art': 'stufenlos', 'w': 6000}, 'schalten': {'art': 'leistung', 'entity': 'number.t_hz', 'normal': 'aus', 'einheit': None, 'min_w': 0, 'schritt_w': 50}}
    rc, log, be, zl, h = lauf('ding_hz', H, lambda h: h.setze('number.t_hz', '0', min=0, max=6000, step=100, unit_of_measurement='W'))
    chk('LEISTUNG_TEST_V1: von 0 -> unveraendert 0, kleinste Leistung aufs Raster (100 W), zurueck auf 0 (%s)' % (log,),
        rc == 0 and [float(x[2]['value']) for x in log] == [0.0, 100.0, 0.0] and float(h.z['number.t_hz']['state']) == 0.0)
    chk('WIRKUNG_OFFEN_V1: wer kurz verstellt wurde, traegt keinen Vorbehalt', 'nicht_geprueft' not in be)
    rc, log, be, zl, h = lauf('ding_hz', H, lambda h: h.setze('number.t_hz', '0', min=0, max=6, step=0.1, unit_of_measurement='kW'))
    chk('LEISTUNG_TEST_V1: in kW -> 0.1 kW (%s)' % (log,), rc == 0 and [float(x[2]['value']) for x in log] == [0.0, 0.1, 0.0])
    rc, log, be, zl, h = lauf('ding_hz', H, lambda h: h.setze('number.t_hz', '2000', min=0, max=6000, step=100, unit_of_measurement='W'))
    chk('LEISTUNG_TEST_V1: laeuft gerade -> nur unveraendert (%s)' % (log,), rc == 0 and [float(x[2]['value']) for x in log] == [2000.0])
    rc, log, be, zl, h = lauf('ding_hz', H, lambda h: h.setze('number.t_hz', '500', min=500, max=6000, step=100, unit_of_measurement='W'))
    chk('LEISTUNG_TEST_V1: die Zahl kann nicht auf 0 -> KEIN TEST, nichts gesendet', rc == 1 and not log and any('nicht auf 0' in z for z in zl))
    rc, log, be, zl, h = lauf('ding_hz', H, lambda h: h.setze('number.t_hz', '0', min=0, max=16, step=1, unit_of_measurement='A'))
    chk('LEISTUNG_TEST_V1: Einheit unbekannt -> KEIN TEST, nichts gesendet', rc == 1 and not log and any('Einheit' in z for z in zl))


MUTANTEN = [   # TEST_GERAET_V1: --mutanten -- jede muss den Selbsttest rot machen
    ("if WIRKUNG_OFFEN and b['art'] in OFFEN_ARTEN:   # WIRKUNG_OFFEN_V1\n                    B", "if False:\n                    B", 'WIRKUNG_OFFEN_V1: der Vorbehalt fehlt'),
    ("if WIRKUNG_OFFEN and b['art'] in OFFEN_ARTEN:   # WIRKUNG_OFFEN_V1\n                    B['nicht_geprueft'] = OFFEN_ARTEN[b['art']]", "if WIRKUNG_OFFEN:\n                    B['nicht_geprueft'] = OFFEN_WP", 'WIRKUNG_OFFEN_V1: Vorbehalt an jedem Geraet'),
    ("if KNOPF_ZU and ist0[", "if False and ist0[", 'KNOPF_ZU_V1: bestanden, obwohl sich nichts starten laesst'),
    ("if not sch.get('programm') and not sch.get('aktion') else []", "", 'KNOPF_ZU_V1: der Knopf zaehlt auch mit Programm'),
    ("                        self.schlaf(5.0)\n", "                        break\n", 'KNOPF_ZU_V1: kein zweiter Blick auf den Knopf'),
    ("            if (z or {}).get('state') == 'off':\n                raise KeinTest('Thermostat", "            if False:\n                raise KeinTest('Thermostat", 'STROMHEIZUNG_V1: ausgeschaltetes Thermostat nie anfassen'),
    ("                    if b['art'] in ('betriebsart', 'wp', 'thermostat'):   # UNVERAENDERT_TEST_V1", "                    if False:   # UNVERAENDERT_TEST_V1", 'UNVERAENDERT_TEST_V1: an der Waermepumpe nie ein anderer Wert'),
    ("                    if b['art'] == 'leistung' and w0 != 0:", "                    if False:", 'LEISTUNG_TEST_V1: im Lauf nur unveraendert'),
    ("round(math.ceil(w / st - 1e-9) * st, 4) if st", "round(w, 4) if st", 'LEISTUNG_TEST_V1: kleinste Leistung aufs Raster'),
    ("                raise IOError('%s nennt keine Solltemperatur (steht auf %s)' % (eid, st))", "                w = 20.0", 'UNVERAENDERT_TEST_V1: ohne Solltemperatur kein Test'),
    ("            A_.scheitert(x.klar or 'Der Test geht jetzt nicht')", "            A_.scheitert('Der Test geht jetzt nicht')", 'SCHALT_TEST_V1: kein Test nennt den Grund'),
    ("                A_.scheitert()   # SCHALT_TEST_V1", "                pass   # SCHALT_TEST_V1", 'SCHALT_TEST_V1: der Schritt, in dem es brach'),
    ("            if gesagt is False or gesagt != ist:", "            if True:", 'SCHALT_TEST_V1: Zwischenstand je Wert, nicht je Abfrage'),
    ("        A_.plan(anzeige_plan(b, ist0, self._art))\n", "", 'SCHALT_TEST_V1: der Plan steht vorher da'),
    ("    return sa.Anzeige(stumm=not (APP_MOTOR and os.environ.get('ES_MOTOR_URL') and '--ausfuehren' in argv))", "    return sa.Anzeige()", 'SCHALT_TEST_V1: am Rechner stumm'),
    ("                    for j, (eid, _w1) in enumerate(reversed(P_)):", "                    for j, (eid, _w1) in enumerate([]):", 'AKKU_TEST_V1: nach dem Griff umgekehrt zurueck'),
    ("                            if not gut_:\n", "                            if False:\n", 'WIRKUNG_TEST_V1: folgt der Akku nicht, ist der Test nicht bestanden'),
    ("                    if b['art'] == 'akku' and self.spaet(b, e['entity']):", "                    if False:", 'SPAET_V1: erst nach dem Umschalten da'),
    ("                                gesichert['entities'][eid] = v_['wert']\n", "", 'SPAET_V1: was erst mit dem Umschalten da ist, geht nach einem Abbruch zurueck'),
    ("                if eid in (s.get('spaet') or ()):   # mit", "                if False:   # mit", 'SPAET_V1: Rueckweg aus der Datei haengt an der verschwundenen Einstellung'),
    ("                    self.druecken(KN_)\n", "                    pass\n", 'KNOPF_V1: nach dem Zurueckstellen druecken'),
    ("AKKU_PROBE = ('halten', 'nicht_laden')", "AKKU_PROBE = ('nicht_laden',)", 'AKKU_TEST_V1: Probe halten zuerst'),
    ("                    if b['art'] == 'akku':   # AKKU_TEST_V1: der harmlose Schritt ist der Griff (unten), nicht je Entity\n                        continue", "                    if False:\n                        continue", 'AKKU_TEST_V1: kein harmloser Wert je Entity'),
    ("        return (getattr(self, 'heim_treiber', None) if APP_MOTOR else None) or self.home\n", "        return self.home\n", 'APP_MOTOR_V1: test.json im Heim des Treibers'),
    ("        return '%s (liegt schon dort, wo der Motor ihn zaehlt)' % pfad", "        raise IOError('kein SSH in der App')", 'APP_MOTOR_V1: in der App kein Ablegen per SSH'),
    ("        if u.scheme != 'http' or u.hostname not in ('127.0.0.1', 'localhost') or u.path not in ('', '/') or u.query:", "        if False:", 'APP_MOTOR_V1: nur der Motor auf 127.0.0.1'),
    ("                        if w0 != 'off':", "                        if False:", 'Schalter harmlos nur, wenn aus'),
    ("                        if not gb:\n                            raise Abbruch('die Bestaetigung (%s)", "                        if False:\n                            raise Abbruch('die Bestaetigung (%s)", 'Zahl: Bestaetigung Pflicht'),
    ("                    if b['art'] == 'profil':   # PROFIL_TEST_V1: kein harmloser Wert", "                    if False:   # PROFIL_TEST_V1: kein harmloser Wert", 'PROFIL_TEST_V1: an der WP nie ein harmloser Wert (V5: ersetzt den toten V3-Mutanten)'),
    ("        if sw.get('steller') != te.STELLER:\n            raise KeinTest('Steller am Standort ist %s, nicht %s' % (sw.get('steller'), te.STELLER))\n        sch",
     "        if False:\n            raise KeinTest('Steller am Standort ist %s, nicht %s' % (sw.get('steller'), te.STELLER))\n        sch", 'Steller ha_profil (Geraet)'),
    ("                    if cur is not None and self.gleich(eid, cur['wert'], w0, cur['attr']):\n                        B['schritte']", "                    if False:\n                        B['schritte']", 'Zurueckstellen nur bei Abweichung'),
    ("    while not self.sperre_frei_geraet(name):", "    while False:", 'Geraete-Sperre abwarten'),
    ("        if isinstance(e, dict) and e.get('scharf') is True:\n            raise KeinTest", "        if False:\n            raise KeinTest", 'APP_WELT_V1 App nicht scharf'),
    ("scharf') is True and ERNEUERN and self.erneuern:   # ERNEUERN_V1", "scharf') is True and ERNEUERN:   # ERNEUERN_V1", 'ERNEUERN_V1 nur mit --erneuern'),
    ("    return '--erneuern' in argv\n", "    return True\n", 'ERNEUERN_V1 Schalter aus der Befehlszeile'),
    ("            if rc == 0:   # APP_WELT_V1", "            if False:   # APP_WELT_V1", 'APP_WELT_V1 Bericht in die App'),
    ("            if sp_:\n                raise KeinTest('jetzt nicht testen", "            if False:\n                raise KeinTest('jetzt nicht testen", 'M5 Sperre vor dem Test'),
    ("            if sp_:\n                raise Abbruch('Sperre waehrend des Tests", "            if False:\n                raise Abbruch('Sperre waehrend des Tests", 'M5 Sperre vor jedem Schreiben'),
    ("            if w_ or unl:\n                wahr.append", "            if w_:\n                wahr.append", 'M5 unlesbar = gesperrt'),
    ("                    rc = 1\n            say('ERGEBNIS", "                    pass\n            say('ERGEBNIS", 'APP_WELT_V1 Ablegen gescheitert -> rc 1'),
    ("        if aus_s < RUHE_PROFIL_S:", "        if False:", 'PROFIL_RUHE_V1: Ruhe-Frist'),
    ("        if st != 'off':\n            return False, 'Kontakt %s steht auf %s", "        if False:\n            return False, 'Kontakt %s steht auf %s", 'PROFIL_RUHE_V1: Kontakt an ist keine Ruhe'),
    ("                if not ok_r:\n                    raise KeinTest(", "                if False:\n                    raise KeinTest(", 'PROFIL_RUHE_V1: Vorbedingung'),
    ("                if not ok_r:\n                    raise Abbruch('WP nicht mehr in Ruhe", "                if False:\n                    raise Abbruch('WP nicht mehr in Ruhe", 'PROFIL_RUHE_V1: Ruhe vor jedem Senden'),
    ("                if not self.gleich(eid, cur_['wert'], w, cur_['attr']):", "                if False:", 'PROFIL_RUHE_V1: Wert vor jedem Senden'),
    ("if b['art'] == 'profil' or (cur is not None and eid in zuletzt", "if (cur is not None and b['art'] == 'profil') or (cur is not None and eid in zuletzt", 'PROFIL_RUHE_V1: Schritt 5 nie zurueck, auch unlesbar (ZP Paket 9 MUSS)'),
    ("if b['art'] == 'profil' or (cur is not None and eid in zuletzt", "if (cur is not None and eid in zuletzt", 'PROFIL_RUHE_V1: Schritt 5 schreibt am Profil-Geraet nie zurueck'),
]


def _selbsttest_anzeige(chk, welt, GA, GF):   # SCHALT_TEST_V1: was die Oberflaeche waehrend des Tests und danach zeigt
    journal_ = []

    def fahre(sw, g=None, vor=None, folgt=True):
        h, L, home = welt(eta_folgt=folgt)
        _s0 = h.setze

        def _setze(eid, state, *a, **k):   # wie am Standort: jede Entity traegt ihren Namen
            k.setdefault('friendly_name', eid.split('.')[1].replace('test_', '').replace('_', ' ').title())
            return _s0(eid, state, *a, **k)
        h.setze = _setze
        for e in list(h.z):
            if isinstance(h.z[e], dict):
                h.z[e].setdefault('attributes', {}).setdefault('friendly_name', e.split('.')[1].replace('test_', '').replace('_', ' ').title())
        h.setze('switch.test_wp_kontakt', 'off', lc=h.t - 600)
        for e, st in (('number.test_a_ent', '5000.0'), ('number.test_a_lad', '3000.0')):
            h.setze(e, st, min=0, max=10000, step=1, friendly_name='Entladen' if e.endswith('ent') else 'Laden')
        h.setze('select.test_a_modus', 'auto', friendly_name='Modus')
        h.setze('button.test_fs_start', 'unknown')
        h.setze('sensor.test_fs_status', 'programmed')
        h.setze('number.test_a_hz', '0', min=0, max=6000, step=10, friendly_name='Heizstab')   # LEISTUNG_TEST_V1
        L.app.zustand = lambda: {'geraete': {sw: {'scharf': False}}}
        d0 = h.dienst

        def _dienst(domain, dienst, daten):
            if dienst == 'select_option':
                h.setze(daten['entity_id'], daten['option'], friendly_name='Modus')
                return
            return d0(domain, dienst, daten)
        h.dienst = _dienst
        Z = []
        verlauf = []

        def aus(z):
            Z.append(z)
            verlauf.append([e['stand'] for e in sa.lesen('\n'.join(Z))])
        L.anzeige = sa.Anzeige(aus=aus, um=lambda: '2026-12-22T08:00:00+01:00')
        from basis import stelljournal as sj_   # STELLJOURNAL_V1
        L.stelljournal, L.stellweg_name = sj_.Journal(home), sw
        journal_.append((sj_, L.stelljournal.pfad))
        if vor:
            vor(h, L)
        del ZEILEN[:]
        rc = L.test_geraet(sw, g or geraet_am_stellweg(L.anlage_mod, sw), True, os.path.join(home, 'b'))
        E = sa.abschluss(sa.lesen('\n'.join(Z)), 'bestanden' if rc == 0 else 'fehl')
        if os.environ.get('ANZEIGE_ZEIGEN'):
            print('--- %s rc %s' % (sw, rc))
            for e in E:
                print('    %-13s %s' % (e['stand'], e['text'].encode('ascii', 'replace').decode()))
        return rc, E, verlauf
    GW_ = {'id': 'ba', 'stellweg': 'ding_ba', 'schalten': {'art': 'betriebsart', 'entity': 'select.test_a_modus', 'normal': 'auto', 'stufen': [{'id': 'wp', 'wert': 'hold'}]}}
    GP_ = {'id': 'wph', 'stellweg': 'sg_ready', 'schalten': {'art': 'wp', 'normal': 'frei', 'griffe': {'anheben': [{'entity': 'number.test_a_ent', 'plus': 2}, {'entity': 'select.test_a_modus', 'wert': 'hold'}]}}}
    GL_ = {'id': 'hz', 'stellweg': 'ding_hz', 'leistung': {'art': 'stufenlos', 'w': 6000}, 'schalten': {'art': 'leistung', 'entity': 'number.test_a_hz', 'normal': 'aus', 'einheit': 'W'}}
    for sw, g, n in (('ding_ba', GW_, 7), ('sg_ready', GP_, 8), ('ding_hz', GL_, 8), ('ding_bad_hk', None, 10), ('ding_luefter', None, 8), ('heizkurve', None, 13), ('sg_ready', None, 10), ('hausakku', GA, 13), ('ding_fs', GF, 6)):
        rc, E, V = fahre(sw, g)
        chk('SCHALT_TEST_V1 %s: bestanden, %d Schritte, jeder fertig, keiner blieb offen (%s)' % (sw, n, [e['stand'] for e in E]),
            rc == 0 and len(E) == n and all(e['stand'] in ('ok', 'uebersprungen') for e in E) and all(e['text'] and len(e['text']) <= sa.TEXT_MAX for e in E))
        chk('SCHALT_TEST_V1 %s: zu jeder Zeit laeuft hoechstens ein Schritt, der Plan steht vor dem ersten Schalten' % sw,
            all(v.count('laeuft') <= 1 for v in V) and max(len(v) for v in V[:4]) == n and any('laeuft' in v[1:] for v in V))
        chk('WIRKUNG_OFFEN_V1 %s: Vorbehalt genau dort, wo nichts verstellt wurde' % sw, [e.get('offen') for e in E if e.get('offen')] == ({'ding_ba': [OFFEN_GERAET], 'sg_ready': [OFFEN_WP]}.get(sw) or []))
        chk('SCHALT_TEST_V1 %s: Klartext ohne Entity-Namen' % sw, not any(w in e['text'] for e in E for w in ('.test_', 'test.json', 'SCHRITT', 'unavailable')))
    rc, E, V = fahre('heizkurve')
    sj_, p_ = journal_[-1]   # STELLJOURNAL_V1: in der App steht, welche Entity der Test von wo nach wo gestellt hat und was sie danach meldete
    v_ = sj_.vorgaenge(sj_.lesen([p_]), {'heizkurve': 'Heizkurve'})
    chk('STELLJOURNAL_V1 Test Zahl: ein Vorgang, jeder Schritt mit Entity, vorher, gesetzt und nachgelesen; am Ende wieder der Ausgangswert (%s)' % v_,
        len(v_) == 1 and v_[0]['art'] == 'test' and len(v_[0]['technik']) >= 2 and all(x['bestaetigt'] and '.' in x['ziel'] and x['vorher'] != 'nicht gelesen' for x in v_[0]['technik'])
        and v_[0]['technik'][-1]['gesetzt'] == v_[0]['technik'][0]['vorher'])
    fahre('ding_bad_hk')
    v_ = sj_.vorgaenge(sj_.lesen([journal_[-1][1]]))
    chk('STELLJOURNAL_V1 Test Schalter: beide Kontakte stehen da (%s)' % v_, len(v_) == 1 and len(set(x['ziel'] for x in v_[0]['technik'])) == 2)
    rc, E, V = fahre('heizkurve')
    T = [e['text'] for e in E]
    chk('SCHALT_TEST_V1 Zahl: Werte stehen im Text (%s)' % T[2:6], any('60' in t for t in T[2:4]) and any('70' in t for t in T) and T[-2] == 'Alles steht wieder wie vorher')
    zw = []
    rc, E, V = fahre('heizkurve', folgt=False, vor=lambda h, L: setattr(L.anzeige, '_raus', (lambda r_: (lambda d: (zw.append(d), r_(d))[1]))(L.anzeige._raus)))
    st = [e['stand'] for e in E]
    chk('SCHALT_TEST_V1 Bestaetigung bleibt aus: der Schritt ist rot mit Soll und Ist, der Rest entfaellt, das Ende steht da (%s)' % st,
        rc == 1 and st.count('fehler') == 1 and 'entfallen' in st and st[-2:] == ['ok', 'ok'] and 'statt' in E[st.index('fehler')]['text'])
    chk('SCHALT_TEST_V1 beim Warten sagt der Test, was er sieht -- je Wert einmal, nicht je Abfrage', 1 <= sum(1 for d in zw if 'es meldet' in str(d.get('text'))) <= 4)
    rc, E, V = fahre('ding_bad_hk', vor=lambda h, L: setattr(L.app, 'zustand', lambda: {'geraete': {'ding_bad_hk': {'scharf': True}}}))
    chk('SCHALT_TEST_V1 kein Test: genau ein roter Schritt mit dem Grund (%s)' % E, rc == 1 and [e['stand'] for e in E] == ['fehler'] and 'erst ausschalten' in E[0]['text'])
    rc, E, V = fahre('ding_fs', GF, vor=lambda h, L: h.z.pop('button.test_fs_start'))
    chk('SCHALT_TEST_V1 Start-Knopf fehlt: der Grund steht da (%s)' % E, rc == 1 and [e['stand'] for e in E] == ['fehler'] and 'Start-Knopf fehlt' in E[0]['text'])
    rc, E, V = fahre('sg_ready', vor=lambda h, L: h.setze('switch.test_wp_kontakt', 'on'))
    chk('SCHALT_TEST_V1 Waermepumpe laeuft: der Grund steht da (%s)' % E, rc == 1 and [e['stand'] for e in E] == ['fehler'] and 'stillstehen' in E[0]['text'])

    def tot(h, L):
        def kaputt(eid, w):
            raise IOError('weg')
        L.schreiben = kaputt
    rc, E, V = fahre('ding_luefter', vor=tot)
    chk('SCHALT_TEST_V1 Senden scheitert: der laufende Schritt ist rot (%s)' % [e['stand'] for e in E], rc == 1 and E[3]['stand'] == 'fehler' and E[-1]['stand'] == 'ok'
        and all(v[3] in ('offen', 'laeuft', 'fehler') for v in V if len(v) > 3) and any(v[3] == 'fehler' and 'laeuft' in v[4:] for v in V if len(v) > 4))
    alt = os.environ.pop('ES_MOTOR_URL', None)
    try:
        leise = anzeige_fuer(['--ausfuehren']).stumm
        os.environ['ES_MOTOR_URL'] = 'http://127.0.0.1:1'
        chk('SCHALT_TEST_V1 laut nur in der App und nur beim echten Test', leise and not anzeige_fuer(['--ausfuehren']).stumm and anzeige_fuer([]).stumm)
    finally:
        os.environ.pop('ES_MOTOR_URL', None)
        if alt is not None:
            os.environ['ES_MOTOR_URL'] = alt


def _selbsttest_profil_ruhe(chk, welt, bericht):   # PROFIL_RUHE_V1 (V5, Paket 9): die WP nur in Ruhe, vor jedem Senden neu gelesen
    def wp_welt(kontakt='off', aus_s=600.0):
        h, L, home = welt()
        h.setze('switch.test_wp_kontakt', kontakt, lc=h.t - aus_s)
        L.app.zustand = lambda: {'geraete': {'sg_ready': {'scharf': False}}}
        _d0 = h.dienst

        def _dienst(domain, dienst, daten, _d0=_d0, h=h):
            if dienst == 'select_option':
                h.log.append((h.t, domain, dienst, json.dumps(daten, sort_keys=True)))
                h.setze(daten['entity_id'], daten['option'])
                return
            return _d0(domain, dienst, daten)
        h.dienst = _dienst
        return h, L, home, geraet_am_stellweg(L.anlage_mod, 'sg_ready')
    for kontakt, aus_s, was in (('off', 60.0, 'Kontakt erst 60 s aus'), ('on', 3600.0, 'Kontakt an (Sitzung)'), ('off', 179.0, 'Kontakt 179 s aus')):
        h, L, home, gw = wp_welt(kontakt, aus_s)
        del ZEILEN[:]
        rc = L.test_geraet('sg_ready', gw, True, os.path.join(home, 'b'))
        chk('PROFIL_RUHE_V1: %s -> KEIN TEST, nichts gesendet, kein test.json (rc %s)' % (was, rc),
            rc == 1 and h.log == [] and any('KEIN TEST' in z and 'PROFIL_RUHE_V1' in z for z in ZEILEN) and not os.path.exists(L.test_pfad('sg_ready')))
    h, L, home, gw = wp_welt('off', 180.0)
    del ZEILEN[:]
    rc = L.test_geraet('sg_ready', gw, False, os.path.join(home, 'b'))
    chk('PROFIL_RUHE_V1: Kontakt genau 180 s aus -> Ruhe (nur pruefen rc 0, Vorbedingung genannt)', rc == 0 and any('WP in Ruhe' in z for z in ZEILEN))
    # Sitzung beginnt mitten im Test: nach dem Kontakt schaltet die HA-Regel ihn an -> Abbruch vor der naechsten Entity, nichts zurueckgeschrieben
    h, L, home, gw = wp_welt()
    lesen_k = {'n': None}   # die Sitzung beginnt NACH dem Zuruecklesen des Kontakts (beim zweiten Lesen danach)
    h.nach_dienst = lambda eid, neu, lk=lesen_k: lk.update(n=0) if eid == 'switch.test_wp_kontakt' else None
    _z0 = h.zustand

    def _zustand(eid, _z0=_z0, lk=lesen_k, h=h):
        if eid == 'switch.test_wp_kontakt' and lk['n'] is not None:
            lk['n'] += 1
            if lk['n'] == 2:
                h.setze('switch.test_wp_kontakt', 'on')
        return _z0(eid)
    h.zustand = _zustand
    del ZEILEN[:]
    rc = L.test_geraet('sg_ready', gw, True, os.path.join(home, 'b'))
    Bw = bericht(home)
    sq = [(json.loads(x[3])['entity_id'], x[2]) for x in h.log]
    chk('PROFIL_RUHE_V1: Sitzung beginnt waehrend des Tests -> Abbruch, nur der Kontakt unveraendert gesendet, nie an, nichts zurueck (%s)' % sq,
        rc == 1 and Bw and Bw['ergebnis'] == 'ABBRUCH' and 'nicht mehr in Ruhe' in str(Bw.get('befund')) and sq == [('switch.test_wp_kontakt', 'turn_off')]
        and h.z['switch.test_wp_kontakt']['state'] == 'on')
    # die HA-Regel setzt waehrend des Tests einen Parameter -> Abbruch ohne Senden, und Schritt 5 schreibt den alten Wert NICHT zurueck
    h, L, home, gw = wp_welt()
    h.nach_dienst = lambda eid, neu, h=h: h.setze('number.test_wp_steigung', '3.0', min=0, max=5, step=0.1) if eid == 'switch.test_wp_kontakt' else None
    del ZEILEN[:]
    rc = L.test_geraet('sg_ready', gw, True, os.path.join(home, 'b'))
    Bw = bericht(home)
    sq = [(json.loads(x[3])['entity_id'], x[2]) for x in h.log]
    chk('PROFIL_RUHE_V1: Parameter fremd geaendert -> Abbruch ohne Senden, Schritt 5 schreibt nie zurueck, Steigung bleibt 3 (%s)' % sq,
        rc == 1 and Bw and 'fremde Aenderung' in str(Bw.get('befund')) and sq == [('switch.test_wp_kontakt', 'turn_off')]
        and h.z['number.test_wp_steigung']['state'] == '3.0')


def _selbsttest_profil_luecke(chk, welt, bericht):   # Zweitpruefer Paket 9 MUSS: Sitzung beginnt zwischen Vorbedingung und Sicherung, Kontakt in Schritt 5 unlesbar
    h, L, home = welt()
    h.setze('switch.test_wp_kontakt', 'off', lc=h.t - 600)
    L.app.zustand = lambda: {'geraete': {'sg_ready': {'scharf': False}}}
    w0 = L.warte_geraet

    def _warte(name, w0=w0, h=h):   # in der Luecke vor der Sicherung startet die HA-Regel eine Sitzung
        r = w0(name)
        h.setze('switch.test_wp_kontakt', 'on')
        return r
    L.warte_geraet = _warte
    _z0 = h.zustand
    n_ = {'n': 0}

    def _zustand(eid, _z0=_z0, h=h, n_=n_):   # nach dem Abbruch ist der Kontakt kurz unlesbar
        if eid == 'switch.test_wp_kontakt' and h.z['switch.test_wp_kontakt']['state'] == 'on':
            n_['n'] += 1
            if n_['n'] >= 3:
                return {'entity_id': eid, 'state': 'unavailable', 'attributes': {}, 'last_changed': None, 'last_updated': None}
        return _z0(eid)
    h.zustand = _zustand
    gw = geraet_am_stellweg(L.anlage_mod, 'sg_ready')
    del ZEILEN[:]
    rc = L.test_geraet('sg_ready', gw, True, os.path.join(home, 'b'))
    sq = [(json.loads(x[3])['entity_id'], x[2]) for x in h.log]
    chk('PROFIL_RUHE_V1 (ZP Paket 9 MUSS): Sitzung vor der Sicherung, Kontakt in Schritt 5 unlesbar -> Abbruch, NIE turn_on (%s)' % sq,
        rc == 1 and not any(x[1] == 'turn_on' for x in sq))


def mutanten():   # TEST_GERAET_V1
    import shutil
    hier = os.path.abspath(__file__)
    root = os.path.dirname(HIER)
    q = open(hier, encoding='ascii').read()
    i = q.index('\nMUTANTEN = [')
    code, rest = q[:i], q[i:]
    ok, fehl = 0, 0
    if subprocess.run([sys.executable, '-B', hier, '--selbsttest'], capture_output=True, text=True, timeout=300).returncode != 0:
        print('FEHL Grundlauf nicht gruen')
        print('%s MUTANTEN: 0 ok / 1 FEHL' % STAND_V3)
        return 1
    for alt, neu, was in MUTANTEN:
        if code.count(alt) != 1:
            print('FEHL Mutant %s: Stelle %d-mal' % (was, code.count(alt)))
            fehl += 1
            continue
        td = tempfile.mkdtemp(prefix='sth_mut_')
        try:
            os.makedirs(os.path.join(td, 'basis'))
            os.makedirs(os.path.join(td, 'werkzeug'))
            for f in ('__init__.py', 'treiber.py', 'treiber_entity.py', 'treiber_geraet.py', 'schalt_anzeige.py'):
                shutil.copy2(os.path.join(root, 'basis', f), os.path.join(td, 'basis', f))
            open(os.path.join(td, 'werkzeug', 'stellweg_test_ha.py'), 'w', encoding='ascii').write(code.replace(alt, neu) + rest)
            r = subprocess.run([sys.executable, '-B', os.path.join(td, 'werkzeug', 'stellweg_test_ha.py'), '--selbsttest'], capture_output=True, text=True, timeout=300)
            if r.returncode != 0:
                ok += 1
            else:
                fehl += 1
                print('FEHL Mutant beisst nicht: %s' % was)
        finally:
            shutil.rmtree(td, ignore_errors=True)
    print('%s MUTANTEN: %d ok / %d FEHL' % (STAND_V3, ok, fehl))
    return 1 if fehl else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
