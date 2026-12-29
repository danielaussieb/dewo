# -*- coding: ascii -*-
"""basis.treiber_evcc -- TREIBER_EVCC_V10 (29.12.2026, NICHT_LADEN_V1; V9 28.12.2026, FAHRPLAN_V1; V8 27.12.2026, AUTO_FUEHRT_EVCC_V1; V6 23.12.2026, EVCC_NETZLADEN_V1: Wort laden = Modus charge, wenn evcc ihn fuer den Akku nennt; Ende am
Ladeziel der Zeile; Schutzregeln Waermepumpe, Auto, Ladestand, Hausanschluss; AKKU_TEST_V1: Schalt-Test des Hausakkus). V5 (19.12.2026): Rahmen und
Waerme-Ladepunkt; den Lademodus der Autos stellt nur evcc (AUTO_FUEHRT_EVCC_V1, 27.12.2026: der nie gestartete Weg EVCC_LADEPUNKTE_V1 ist ausgebaut);
V4 (01.12.2026, Nacht-Auftrag 8, Buendel e3312f, NICHT_SCHARF_FRISCH_V1); V3 (EW2 par. 2, T2; Sitzung EW1-4,
14.11.2026; V2 nach dem Gegner; V3 21.11.2026, Buendel e0912c: die vier Punkte vor dem ersten Scharfschalten): Geraeteteil fuer einen Stromspeicher ueber den externen Batteriemodus von evcc, Bindung
REST direkt (gemessen an evcc 0.319.0). Laeuft nur im Treiber-Rahmen basis/treiber.py (TREIBER_RAHMEN_V2: Absicht, wer stellt,
Dreifach-Sperre, Handvorrang, Fehlerkanal).

V3 (je ein Schalter am Zeilenanfang, aus = V2):
  FOLGE_PRUEFEN_V1    batteryMode muss dem externen Modus ein Intervall + FOLGE_KARENZ_S nach dem Setzen folgen (evcc setzt batteryMode nur,
                      wenn es die Batterie stellen konnte: core/site_battery.go 0.319.0, updateBatteryMode). Folgt er nicht: FEHLER im Kanal,
                      DELETE (der harmlose Zustand: kein externer Modus von uns, evcc befiehlt der Batterie von selbst wieder normal und
                      versucht das je Takt weiter), danach FOLGE_RUHE_S nichts stellen (STOPP im Kanal). Erlaubt und gemeldet ist nur
                      FOLGE_ERLAUBT: extern charge, batteryMode hold (HEMS gedimmt, par. 14a) -- seit V6 auch holddischarge.
  FREI_BUDGET_V1      frei = normal senden, Wirkung abwarten, DELETE -- das DELETE kommt immer bei laufender 60-s-Frist: dauert die Wirkung
                      laenger als ERNEUERN_S, wird normal erneuert; jede Anfrage hat ihre Gesamtzeit; kam das DELETE spaeter als LUECKE_S
                      nach der letzten Sendung an, gilt der Modus als abgelaufen (Zeitregel der Loesch-Regel). Die Laufluecke zaehlt ab dem
                      ENDE des letzten Laufs (vorher ab dessen Anfang: bei Lauf + Takt > 50 s kam frei nie zur Ruhe).
  PROZESS_SPERRE_V1   --lauf haelt fuer die ganze Laufzeit flock auf <ordner>/<stellweg>/prozess.lock UND <ordner>/prozess_<evcc>.lock; ein
                      zweiter Prozess (auch Schatten, auch --einmal) bricht mit Grund ab (rc 3) und stellt nichts.
  LESE_NACHLAUF_V1    /api/state zeigt eine Sendung nicht sofort (evcc veroeffentlicht den Zustand nach dem POST/DELETE verzoegert; gemessen
                      21.11. am Demo-evcc unter Last: der alte Stand direkt nach HTTP 200). Das Zuruecklesen und das Warten von frei lesen
                      deshalb bis LESE_NACHLAUF_S nach, bevor sie 'nicht uebernommen' bzw. 'steht nicht mehr' melden (V2: sofort FEHLER).
  NICHT_SCHARF_FRISCH_V1 (V4) die Schleife liest den Standort je Lauf neu (basis.anlage.neu_laden vor jedem Lauf und vor dem Beenden): ein
                      Eintrag nicht_scharf oder ein anderer Steller gilt im naechsten Lauf, nicht erst nach einem Neustart (vorher blieb der Stand
                      des Prozessstarts im Speicher). Sperrt NUR nicht_scharf (Aufruf scharf, Marker da, Steller evcc) und traegt evcc noch
                      UNSEREN externen Modus, nimmt der Treiber ihn sofort zurueck (geraet.beenden: DELETE nur auf unseren Modus) -- der
                      Normalzustand (evcc regelt selbst) gleich statt nach der 60-s-Frist; ein fremder Modus bleibt. Status 'NICHT SCHARF: <grund>
                      -- Normalzustand: ...' im Kanal. Schalter aus = V3.
  SCHLEIFE_SCHUTZ_V1  die Schleife reicht dem Rahmen die Schutzregeln des Stellwegs (schutz() des Geraets; ohne sie galt jede Regel als unbekannt =
                      immer Normalzustand), liest --wer-stellt je Lauf neu, nimmt nur --takt TAKT_MIN_S..TAKT_MAX_S und erneuert so, dass
                      zwischen zwei Sendungen 20-30 s liegen; ein Lauf, der wirft, beendet die Schleife nicht.

Gemessen an evcc 0.319.0 (Demo und Wegwerf-Instanzen; Gegner E1-E7): ein externer Modus verfaellt 60 s nach dem POST (batteryModeExternal
sofort 'unknown'); batteryMode folgt erst im Batterie-Schritt des naechsten evcc-Takts. Ein POST zwischen einem ABLAUF und diesem Schritt
setzt den Modus OHNE Frist (er bleibt fuer immer; Erneuern heilt nicht, nur DELETE und danach ein Takt). Ein DELETE bei LAUFENDER Frist ist
sauber. Nach einem evcc-Start fehlt das Feld batteryModeExternal, batteryMode ist 'unknown'; nach DELETE/Ablauf ist es 'unknown' (Feld da).

Was er tut (Auflagen EW2 par. 2 und Nachbesserung):
  - Modusnamen aus battery.devices[].modes (nur steuerbare; mehrere: die gemeinsamen). ABBILD nennt je Wort nur Kandidaten; gesendet wird
    nur ein Name, den evcc in modes nennt. halten -> hold ODER holddischarge. Fehlt der Modus: Ablehnung mit Meldung (nie ein Ersatz).
  - halten: POST und Erneuern alle ERNEUERN_S (direkt nur, solange UNSER Modus mit laufender Frist steht und die letzte Sendung hoechstens
    LUECKE_S zurueckliegt). Sonst Loesch-Regel: DELETE, dann warten, bis evcc den geloeschten Zustand ZEIGT (batteryModeExternal weg UND
    ein Takt gesehen = batteryMode hat den alten Wert verlassen), hoechstens 3 Intervalle + 2 s; kommt es nicht: FEHLER, NICHT setzen.
    Ist der Takt unsichtbar (batteryMode war 'normal' oder 'unknown'): frisch gestartetes evcc (Feld fehlt vor und nach dem DELETE) hat
    keine Frist offen -> sofort; nach einem Ablauf unseres 'normal' Zeitregel bis Ablauf + 3 Intervalle + 5 s; sonst ein Intervall + 1 s.
  - laden (V6): POST charge und Erneuern wie halten. evcc laedt immer mit der vollen Leistung des Akkus und hoert nur an dessen eigener Grenze auf;
    deshalb verlangt die Zeile laden_bis_pct, und ist der Ladestand erreicht, gilt bis zum Ende der Zeile halten. ladeleistung_w ist nur Auskunft.
  - nicht_laden (NICHT_LADEN_V1): POST holdcharge und Erneuern wie halten, nur wo evcc den Modus nennt. Folgt batteryMode nicht oder laedt der Akku trotzdem
    weiter, kennt der Treiber das Wort eine Weile nicht (_nl_ruhe); halten und laden bleiben.
  - frei: IMMER aktiv -- POST normal (mit derselben Loesch-Regel), warten bis batteryMode 'normal' zeigt (= evcc hat der Batterie normal
    befohlen), dann DELETE bei laufender Frist (gibt evccs eigene Logik frei, laesst keinen Modus ablaufen). Wiederholt nach jedem Start
    des Treibers, jedem evcc-Neustart (Feld fehlt) und jeder Laufluecke > LUECKE_S; dazwischen steht nichts, was ablaufen koennte.
    (V3: Zeitbudget und Laufluecke ab dem Ende des Laufs, s. FREI_BUDGET_V1.)
  - Waechter: traegt evcc UNSEREN Modus laenger als 60 s + Intervall + 2 s nach unserer letzten Sendung -> frist_tot (Rahmen: FEHLER und
    Heilung: DELETE, Takt abwarten; nie OK).
  - Hand: ein fremder externer Modus oder unser Modus vor Fristende weg (Feld da, ohne dass wir geloescht haben) -> 'hand' (Rahmen: PAUSE
    fuer hand_pause_s). evcc-Neustart (Feld fehlt) und Ablauf sind keine Hand.
  - Geordnetes Beenden = DELETE (nur wenn evcc noch unseren Modus traegt). Zweiter Schreiber (optimizer/optimizerAutomatic,
    batteryGridChargeLimit != null, batteryDischargeControl): STOPP. Keine steuerbare Batterie: stellt nicht.
  - Zuruecklesen: Antwortwert, batteryModeExternal, batteryMode nach einem gesehenen Takt, Wirkungsprobe an der Batterieleistung;
    batteryMode != extern: in V2 erlaubt und gemeldet, in V3 ein Befund (s. FOLGE_PRUEFEN_V1); ersetzt evcc den Modus: FEHLER.
  - Fristen mit monotoner Uhr im Prozess, ueber Prozesse mit Wanduhr; Zeitstempel VOR dem Senden; die Sendeabsicht wird vor dem POST
    gesichert (eine eigene Waise ist keine Hand). Gesamt-Zeitgrenze je Lauf (vom Rahmen) und je Anfrage (auch bei tropfender Antwort).
  - Schreibt nie Einstellungen an evcc: nur POST/DELETE auf /api/batterymode. Die evcc-Adresse ist ein Argument (kein Katalog-Eintrag).
Aufruf:
  python3 -B ~/basis/treiber_evcc.py --selbsttest                    (ohne evcc, ohne Netz, schreibt nur in einen Temp-Ordner)
  python3 -B ~/basis/treiber_evcc.py --akku-test [--ausfuehren] [--bericht DIR] [--erneuern --treiber-heim DIR]   (Adresse aus EVCC_URL)
  python3 -B ~/basis/treiber_evcc.py --lauf --evcc http://HOST:7070 --stellweg NAME [--wer-stellt DATEI.json] [--scharf]
          [--ordner DIR] [--absicht DATEI] [--takt S] [--dauer S] [--einmal] [--rueckzug] [--mit-eltern]
    Schleife alle --takt s (Vorgabe 5, erlaubt 1-10) bis SIGTERM/SIGINT oder --dauer; am Ende geordnetes Beenden. Scharf nur mit --scharf
    UND Marker <ordner>/<stellweg>/SCHARF_OK UND Steller evcc am Standort; sonst Schatten ('wuerde schreiben'). rc 0 Ende, 2 Aufruf
    falsch, 3 ein anderer Treiber-Prozess laeuft schon (prozessweite Sperre).
"""
import copy
import errno
import hashlib
import fcntl
import json
import os
import re
import shutil
import signal
import sys
import tempfile
import time
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from basis import treiber as rahmen   # noqa: E402
from basis import fahrplan   # noqa: E402

FASSUNG = 'TREIBER_EVCC_V10'   # V10 (Paket 67, 29.12.2026): NICHT_LADEN_V1. V9 (Paket 66, 28.12.2026): Ladeplaene nach Fahrtagen (FAHRPLAN_V1). V8 (Paket 65, 27.12.2026): der nie gestartete Weg fuer den Lademodus der Autos ist ausgebaut (AUTO_FUEHRT_EVCC_V1), sonst wie V7. (V4: NICHT_SCHARF_FRISCH_V1 e3312f; V3: e0912c)


def evcc_kennung(url):
    """ADRESSE_RAUS_V1 (Paket 24, ZP 10): die Kennung einer evcc-Adresse fuer Sperrdateien und Auskunft -- md5-8 statt Host und Port."""
    return hashlib.md5(str(url).encode('utf-8')).hexdigest()[:8]
def optimierer_stellt(st):
    """OPT_NUR_RAT_V1 (Protokoll eines fremden Hauses, 25.12.2026): stellt evccs Optimierer selbst etwas, ist er also ein zweiter Schreiber? evcc stellt damit nur, wenn seine Automatik
    nicht auf 'off' steht (core/site.go Automatic(), gelesen in 0.319.0 und im Stand vom 25.12.2026; auch die Ladepunkte haengen daran); sonst zeigt er nur Vorschlaege. Deshalb kein
    zweiter Schreiber nur, wenn evcc ausdruecklich 'off' sagt und keinen Ladepunkt optimizerControlled nennt. Fehlt das Feld (aelteres evcc) oder steht etwas anderes darin: wie bisher
    anhalten, sobald der Optimierer an ist."""
    if st.get('optimizer') in (None, False) and st.get('optimizerAutomatic') in (None, False, '', 'off'):
        return False
    lps = st.get('loadpoints')
    return not (OPT_NUR_RAT and st.get('optimizerAutomatic') == 'off' and not any(isinstance(lp, dict) and lp.get('optimizerControlled') for lp in (lps if isinstance(lps, list) else [])))


# Schalter V3 (aus = V2). Rueckweg je Regel, Pfad live ~/basis/treiber_evcc.py:
FOLGE_PRUEFEN = True     # FOLGE_PRUEFEN_V1: sed -i 's/^FOLGE_PRUEFEN = True/FOLGE_PRUEFEN = False/' ~/basis/treiber_evcc.py
FREI_BUDGET = True       # FREI_BUDGET_V1: sed -i 's/^FREI_BUDGET = True/FREI_BUDGET = False/' ~/basis/treiber_evcc.py
OPT_NUR_RAT = True       # OPT_NUR_RAT_V1 (25.12.2026): sed -i 's/^OPT_NUR_RAT = True/OPT_NUR_RAT = False/' ~/basis/treiber_evcc.py
STOPP_ZURUECK = True     # STOPP_ZURUECK_V1 (25.12.2026): haelt die App an (zweiter Schreiber, der Plan nennt den Stellweg nicht, abgelehnt), geht unser Wert in evcc einmal auf den davor zurueck; was dort
                         # nicht von uns steht, bleibt. Rueckweg: sed -i 's/^STOPP_ZURUECK = True/STOPP_ZURUECK = False/' ~/basis/treiber_evcc.py
PROZESS_SPERRE = True    # PROZESS_SPERRE_V1: sed -i 's/^PROZESS_SPERRE = True/PROZESS_SPERRE = False/' ~/basis/treiber_evcc.py
SCHLEIFE_SCHUTZ = True   # SCHLEIFE_SCHUTZ_V1: sed -i 's/^SCHLEIFE_SCHUTZ = True/SCHLEIFE_SCHUTZ = False/' ~/basis/treiber_evcc.py
LESE_NACHLAUF = True     # LESE_NACHLAUF_V1: sed -i 's/^LESE_NACHLAUF = True/LESE_NACHLAUF = False/' ~/basis/treiber_evcc.py
NICHT_SCHARF_FRISCH = True   # NICHT_SCHARF_FRISCH_V1: sed -i 's/^NICHT_SCHARF_FRISCH = True/NICHT_SCHARF_FRISCH = False/' ~/basis/treiber_evcc.py
EINMAL_OHNE_BEENDEN = True   # EINMAL_OHNE_BEENDEN_V1 (App-Lauf je Minute): mit --einmal kein geordnetes Beenden bei Rahmen und Waerme (sonst stellte jeder
                             # Lauf den Normalzustand); den Rueckzug macht RUECKZUG_V1 im naechsten Lauf, faellt die App aus, der Waechter in HA.
                             # Rueckweg: sed -i 's/^EINMAL_OHNE_BEENDEN = True/EINMAL_OHNE_BEENDEN = False/' ~/basis/treiber_evcc.py
FRIST_S = 60.0           # gemessen: evcc laesst den externen Modus 60 s nach dem POST verfallen
ERNEUERN_S = 25.0        # Auflage: alle 20-30 s erneuern
LUECKE_S = 50.0          # Auflage: nach einer Sendeluecke > ~50 s erst loeschen
TAKT_S = 5.0             # Schleife: so oft wird gelesen; erneuert wird nur, wenn ERNEUERN_S um ist
TAKT_MIN_S, TAKT_MAX_S = 1.0, 10.0   # SCHLEIFE_SCHUTZ_V1: nur dieser Takt haelt 'Erneuern alle 20-30 s' und Lauf + Takt < LUECKE_S
ERNEUERN_BIS_S = 30.0    # SCHLEIFE_SCHUTZ_V1: spaetestens so lange nach der letzten Sendung (Schwelle = min(ERNEUERN_S, 30 s - Takt))
LESE_NACHLAUF_S = 3.0    # LESE_NACHLAUF_V1: so lange nach einer Sendung darf /api/state noch den alten Stand zeigen
FOLGE_KARENZ_S = 10.0    # FOLGE_PRUEFEN_V1: batteryMode muss ein Intervall + so viele s nach dem Setzen gefolgt sein (gemessen am
                         # evcc 0.319.0 mit Intervall 30 s: bis 30.3 s; der Batterie-Schritt kommt nach den Zaehlern des Takts)
FOLGE_WARTE_MAX_S = 20.0 # FOLGE_PRUEFEN_V1: so lange wartet das Zuruecklesen hoechstens im Lauf; den Rest prueft der naechste Lauf
FOLGE_RUHE_S = 900.0     # FOLGE_PRUEFEN_V1: nach einem Folge-Befund so lange nichts stellen (wie die Ruhe nach einem Handgriff)
FOLGE_ERLAUBT = (('charge', 'hold'), ('charge', 'holddischarge'))   # (extern, batteryMode): evcc haelt statt zu laden, wenn das HEMS dimmt (par. 14a); gemeldet
HTTP_TIMEOUT_S = 8.0     # Gesamtzeit je Anfrage (auch bei tropfender Antwort)
INTERVALL_RUECKFALL_S = 30.0   # traegt /api/state kein interval: evccs Vorgabe; gemeldet
INTERVALL_MAX_S = 120.0
WIRKUNG_W = 100.0        # Wirkungsprobe 'halten': entlaedt die Batterie mehr (evcc: + = Entladung), ist die Wirkung fraglich
ABBILD = (('frei', ('normal',)), ('halten', ('hold', 'holddischarge')))   # Kandidaten je Wort; welcher gilt, sagt evcc (modes)
AUSKUNFT = ['auto_budget_kwh', 'auto_hart_pct', 'auto_status', 'auto_stand', 'auto_soc_pct', 'auto_version']   # ABSICHT_V1 hausakku: Auskunft
KANN = (('laden', ('charge',)),)   # EVCC_NETZLADEN_V1: Woerter, die nur manche Batterie kann -- evcc nennt charge in modes; fehlt es, gibt es das Wort nicht (nie ein Ersatz)
NETZLADEN = True          # EVCC_NETZLADEN_V1 (23.12.2026): laden -> charge, bis der Ladestand laden_bis_pct der Zeile erreicht ist, dann halten bis zum Ende der Zeile.
                          # Rueckweg: sed -i 's/^NETZLADEN = True/NETZLADEN = False/' ~/basis/treiber_evcc.py (dann kennt er nur frei und halten, der Plan rechnet kein Netzladen)
LADE_EINMAL_S = 12 * 3600.0       # eine einzelne Messung ueber der eingetragenen Ladeleistung gilt fuer diese Nacht
LADE_BESTAETIGT_S = 7 * 86400.0    # eine nach ueber einer Stunde bestaetigte gilt eine Woche
KANN_FRISCH_S = 3600.0
ZIEL_WIEDER_PCT = 3.0     # so weit muss der Ladestand unter das erreichte Ladeziel fallen, bis derselbe Block noch einmal laedt
HA_FRISCH_S = 15.0        # so lange gilt eine gelesene Rolle (Waermepumpe, Auto) fuer die Schutzregeln
AKKU_APP = 'AKKU_EVCC_APP_V1'   # Marke fuer die App: dieser Treiber darf am Hausakku als Dauerlauf stellen (start.py prueft sie)
NICHT_VERFUEGBAR = ['Leistungsgrenze', 'Ladeziel im Geraet', 'Ladeleistung (evcc laedt mit der vollen Leistung des Akkus)']   # dazu nicht_laden, wo es fehlt (faehigkeiten)
KANN_SPERREN = (('nicht_laden', ('holdcharge',)),)   # NICHT_LADEN_V1
NICHT_LADEN = True        # NICHT_LADEN_V1 (28.12.2026): nicht_laden -> holdcharge (Laden gesperrt, Entladen frei), nur wo evcc den Modus fuer jeden steuerbaren Akku nennt (in /api/state ab evcc 0.318.0, gemessen 0.308 bis 0.321.1; davor nennt es gar keine Modi, dann stellt der Treiber wie bisher nichts). Verlass ist
                          # nur auf diese Liste: gemessen an 0.321.1 nimmt evcc holdcharge auch fuer einen Akku an, der es nicht kann (HTTP 200, batteryMode holdcharge), und stellt ihn still auf normal.
                          # Rueckweg: sed -i 's/^NICHT_LADEN = True/NICHT_LADEN = False/' ~/basis/treiber_evcc.py (dann kennt er das Wort nicht, der Plan sperrt das Laden hier nie)
NL_RUHE_S = 24 * 3600.0   # wirkte es am Akku nicht, kennt der Treiber das Wort so lange nicht: das Haus laeuft weiter wie ohne. Nahm evcc es nur einmal nicht an (Aussetzer), FOLGE_RUHE_S
NL_TEST_TAKT_S = 60.0     # regelt evcc noch seltener, laesst der Schalt-Test diesen Schritt weg (er wartet je Schritt mehrere Takte)
NL_WIRKUNG_S = 300.0      # so lange steht die Sperre UND laedt der Akku am Stueck, bevor das zaehlt (wie WIRKUNG_NACH_S in akku_ha.py)
NL_WIRKUNG_W = 300.0      # darunter gilt er als ruhig (wie WIRKUNG_W dort)
_URL = re.compile(r'^https?://[A-Za-z0-9][A-Za-z0-9.-]*(:[0-9]{1,5})?\Z')
_NICHT_GESETZT = (None, '', 'unknown')


def http_std(methode, url, timeout, inhalt=None):
    """-> (HTTP-Code, Text). Netzfehler werfen. timeout ist die GESAMTzeit der Anfrage (die Antwort wird in Stuecken gegen eine Uhr gelesen)."""
    ende = time.monotonic() + timeout
    req = urllib.request.Request(url, method=methode, data=None if inhalt is None else inhalt.encode('utf-8'), headers={} if inhalt is None else {'Content-Type': 'application/json'})

    def lies(r):
        teile = []
        while True:
            if time.monotonic() > ende:
                raise TimeoutError('Antwort nach %.0f s nicht vollstaendig' % timeout)
            b = r.read1(4096) if hasattr(r, 'read1') else r.read(4096)
            if not b:
                return b''.join(teile).decode('utf-8', 'replace')
            teile.append(b)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.getcode(), lies(r)
    except urllib.error.HTTPError as e:
        try:
            body = lies(e)
        except Exception:
            body = ''
        return e.code, body


def modes_aus(state):
    """-> (modi | None, grund): die Modi aller steuerbaren Batterien (gemeinsame, Reihenfolge der ersten)"""
    bat = state.get('battery')
    devs = bat.get('devices') if isinstance(bat, dict) else None
    if not isinstance(devs, list):
        devs = []
    ctrl = [d for d in devs if isinstance(d, dict) and d.get('controllable') is True]
    if not ctrl:
        return None, 'keine steuerbare Batterie in evcc (battery.devices: %d, steuerbar: 0)' % len(devs)
    erste = [m for m in (ctrl[0].get('modes') or []) if isinstance(m, str)]
    gemeinsam = [m for m in erste if all(m in (d.get('modes') or []) for d in ctrl[1:])]
    return gemeinsam, ''


def _abbild():
    """Wort -> Kandidaten, je nach Schalter: was nur manche Batterie kann, steht nach frei und halten"""
    return ABBILD + (KANN if NETZLADEN else ()) + (KANN_SPERREN if NICHT_LADEN else ())


class EvccGeraet(object):
    treiber = 'evcc'

    def __init__(self, basis_url, http=None, uhr=None, schlaf=None, mono=None, ha=None, anlage_mod=None):
        if not isinstance(basis_url, str) or not _URL.match(basis_url.rstrip('/')):
            raise ValueError('evcc-Adresse muss http://host[:port] sein (ohne Pfad, ohne Zugangsdaten)')
        self.url = basis_url.rstrip('/')
        self._ha, self._anlage, self._rollen_zuletzt, self._lage, self._z = ha, anlage_mod, {}, {}, None   # EVCC_NETZLADEN_V1
        self.ablage = None   # <ordner>/<stellweg> (setzt schleife) -- dort test.json des Schalt-Tests
        self.halt = None     # AKKU_EVCC_APP_V1 (setzt schleife): () -> None | Grund, warum gerade nichts mehr gesetzt werden darf (Ende, Marker weg, Not-Aus)
        self._nl_aus = None   # NICHT_LADEN_V1: Grund, warum das Sperren des Ladens hier ruht
        self.laden_geprueft = None   # None: ohne App | True | False: hat der Schalt-Test das Laden aus dem Netz bestanden (EVCC_AKKU_LADEN der App)?
        self.sperre_name = 'evcc_' + evcc_kennung(self.url)   # ADRESSE_RAUS_V1: nie die Adresse im Dateinamen
        self.http = http or http_std
        self.uhr = uhr or time.time          # Wanduhr: nur fuer Fristen ueber Prozessgrenzen
        self.mono = mono or time.monotonic   # monotone Uhr: Fristen im Prozess
        self.schlaf = schlaf or time.sleep
        self._modes, self._start_modes, self._interval = None, None, None
        self._gestartet, self._frei_ok, self._voll = False, False, False
        self._mono_send, self._mono_lauf, self._ende = None, None, None
        self._frei_text = ''
        self.takt_s = TAKT_S       # SCHLEIFE_SCHUTZ_V1: die Schleife traegt ihren Takt ein (Schwelle des Erneuerns)
        self._heil_folge = None    # FOLGE_PRUEFEN_V1: Text des Folge-Befunds dieses Laufs (heilen() loescht und setzt die Ruhe)

    def speichern(self):
        """vom Rahmen ersetzt: sichert den Zustand sofort"""

    # --- Zeit ---
    def zeitgrenze(self, s):
        self._ende = None if s is None else self.mono() + s

    def _rest(self):
        if self._ende is None:
            return HTTP_TIMEOUT_S
        r = self._ende - self.mono()
        if r <= 0:
            raise TimeoutError('Gesamt-Zeitgrenze des Laufs erreicht')
        return min(HTTP_TIMEOUT_S, r)

    def _schlafen(self, s):
        if self._ende is not None and self.mono() + s > self._ende:
            raise TimeoutError('Gesamt-Zeitgrenze des Laufs erreicht (Warten %.1f s)' % s)
        self.schlaf(s)

    def seit_senden(self, zustand):
        if self._mono_send is not None:
            return self.mono() - self._mono_send
        w = zustand.get('evcc_gesendet_wand')
        return None if w is None else self.uhr() - w

    def intervall_s(self):
        return self._interval if self._interval else INTERVALL_RUECKFALL_S

    def _takt_grenze(self):
        return 3 * self.intervall_s() + 2.0

    def _spur(self, zustand):
        """FREI_BUDGET_V1: Ende eines Geraete-Schritts -- die Laufluecke zaehlt ab hier, nicht ab dem Anfang des Laufs"""
        if FREI_BUDGET:
            self._mono_lauf = self.mono()
            zustand['evcc_lauf_wand'] = self.uhr()

    def _folge_grenze(self):
        """FOLGE_PRUEFEN_V1: so lange nach dem Setzen darf batteryMode noch abweichen (ein evcc-Intervall + Karenz)"""
        return self.intervall_s() + FOLGE_KARENZ_S

    def _ruhe_setzen(self, zustand, text):
        """FOLGE_PRUEFEN_V1: nach einem Folge-Befund FOLGE_RUHE_S nichts stellen"""
        zustand['evcc_folge_ruhe'] = {'seit': self.uhr(), 'bis': self.uhr() + FOLGE_RUHE_S, 'text': str(text)[:200]}
        zustand.pop('evcc_folge', None)
        self._gestartet = False      # naechstes Setzen wieder mit Loesch-Regel
        self._frei_ok = False

    def _folge_befund(self, zustand, text, gesendet):
        """FOLGE_PRUEFEN_V1: batteryMode folgt unserem Modus nicht -> DELETE (harmlos: evcc befiehlt selbst wieder normal), Ruhe.
        -> (ok, Text). NICHT_LADEN_V1: nimmt der Akku nur das Sperren des Ladens nicht an, ruht allein dieses Wort, halten und laden gehen weiter."""
        if NICHT_LADEN and zustand.get('evcc_modus') in KANN_SPERREN[0][1]:
            ruhe = self._nl_ruhe(zustand, 'evcc konnte das Laden des Akkus nicht sperren', True)
            zustand.pop('evcc_folge', None)
            self._gestartet = self._frei_ok = False
            ruhe = 'das Sperren des Ladens ruht %.0f min' % (ruhe / 60)
        else:
            self._ruhe_setzen(zustand, text)
            ruhe = 'Ruhe %.0f s' % FOLGE_RUHE_S
        try:
            code, _t = self._senden('DELETE', '/api/batterymode', 'Folge-Befund: batteryMode folgt nicht', gesendet)
        except Exception as e:
            return False, 'DELETE gescheitert (%s) -- der Modus verfaellt nach 60 s von selbst; %s' % (rahmen.fehler_text(e, 80), ruhe)
        if code != 200:
            return False, 'DELETE HTTP %s -- der Modus verfaellt nach 60 s von selbst; %s' % (code, ruhe)
        self._freigegeben(zustand.get('evcc_modus'))
        zustand['evcc_modus'] = None
        return True, 'geloescht -- evcc befiehlt der Batterie selbst wieder normal; %s' % ruhe

    # --- evcc lesen ---
    def _anfrage(self, methode, pfad):
        return self.http(methode, self.url + pfad, self._rest())

    def _state(self):
        code, text = self._anfrage('GET', '/api/state')
        if code != 200:
            raise IOError('GET /api/state HTTP %s' % code)
        d = json.loads(text)
        if isinstance(d, dict) and isinstance(d.get('result'), dict) and 'battery' not in d:
            d = d['result']
        if not isinstance(d, dict):
            raise ValueError('/api/state ist kein Objekt')
        iv = d.get('interval')
        self._interval = float(iv) if isinstance(iv, (int, float)) and not isinstance(iv, bool) and 0 < iv <= INTERVALL_MAX_S else None
        return d

    def modus_fuer(self, wort):
        for w, kandidaten in _abbild():
            if w == wort:
                for k in kandidaten:
                    if k in (self._modes or []):
                        return k
        return None   # kein Modus -> Ablehnung (nie ein Ersatz)

    def wort_fuer(self, modus):
        for w, _k in _abbild():
            if modus is not None and self.modus_fuer(w) == modus:
                return w
        return None

    # --- Schnittstelle zum Rahmen ---
    def faehigkeiten(self):
        laden = bool(self.modus_fuer('laden')) and self.laden_geprueft is not False   # nie ein Laden, das der Schalt-Test nicht gesehen hat
        sperren = self.sperrt_laden()
        return {'woerter': [w for w, _k in _abbild() if self.modus_fuer(w) and (w != 'laden' or laden) and (w != 'nicht_laden' or sperren)],
                'zusaetze': ['entladen_max_w'] + (['laden_max_w'] if sperren else []) + (['ladeleistung_w', 'laden_bis_pct'] if laden else []), 'auskunft': list(AUSKUNFT),
                'nicht_verfuegbar': list(NICHT_VERFUEGBAR) + ([] if sperren else ['nicht_laden']), 'modi_evcc': list(self._modes or []),
                'laden_ungeprueft': bool(self.modus_fuer('laden')) and self.laden_geprueft is False}   # LADEN_OFFEN_TEXT_V1: evcc kann es, der Schalt-Test hat es noch nicht bestaetigt

    def pruefe(self, wort, zusatz):
        for k in sorted(zusatz):
            v = zusatz[k]
            if v is None:
                continue
            if k == 'entladen_max_w' and wort == 'halten' and v == 0:
                continue
            if k == 'laden_max_w' and wort == 'nicht_laden' and v == 0:   # NICHT_LADEN_V1
                continue
            if wort == 'laden' and k in ('ladeleistung_w', 'laden_bis_pct') and _zahl(v) and v > 0 and (k != 'laden_bis_pct' or v <= 100):   # EVCC_NETZLADEN_V1: die Leistung ist Auskunft
                continue
            return 'Leistungsgrenze nicht verfuegbar (%s=%s): evcc stellt nur Modi' % (k, v)
        if wort == 'laden' and zusatz.get('laden_bis_pct') is None:   # ohne Ziel luede evcc mit voller Leistung bis zum Ende der Zeile
            return 'Laden aus dem Netz ohne Ladeziel (laden_bis_pct fehlt)'
        return None

    # --- NICHT_LADEN_V1 ---
    def sperrt_laden(self):
        """kann evcc das Laden an jedem steuerbaren Akku sperren, und hat es hier zuletzt auch gewirkt?"""
        return bool(self.modus_fuer('nicht_laden')) and not self._nl_aus

    def _nl_ruhe(self, zustand, grund, aussetzer=False):
        """das Sperren des Ladens hat hier nicht gewirkt: das Wort gilt NL_RUHE_S lang als nicht vorhanden. aussetzer: evcc nahm es nicht an -- beim ersten Mal nur
        FOLGE_RUHE_S wie beim Halten, beim zweiten Mal binnen NL_RUHE_S ganz. -> Sekunden"""
        t, vor = self.uhr(), zustand.get('evcc_nl_vor')
        if aussetzer:
            self._nl_stand(zustand)
            if self._nl_aus:   # es ruht schon: derselbe Vorfall (das DELETE ging verloren) zaehlt nicht zweimal
                return zustand['evcc_nl_aus']['bis'] - t
        dauer = FOLGE_RUHE_S if aussetzer and not (_zahl(vor) and 0 <= t - vor <= NL_RUHE_S) else NL_RUHE_S
        if aussetzer:
            zustand['evcc_nl_vor'] = t
        zustand['evcc_nl_aus'] = {'bis': t + dauer, 'grund': str(grund)[:200]}
        zustand.pop('evcc_nl', None)
        self._nl_aus = str(grund)[:200]
        return dauer

    def _nl_stand(self, zustand):
        """gilt noch eine Ruhe? Vor jedem Lesen: auch ohne Antwort von evcc nennt der Kanal das Wort dann nicht"""
        a, t = zustand.get('evcc_nl_aus'), self.uhr()
        if a is not None and not (isinstance(a, dict) and _zahl(a.get('bis')) and t < a['bis'] <= t + NL_RUHE_S):   # vorbei oder unlesbar
            zustand.pop('evcc_nl_aus', None)
            a = None
        self._nl_aus = str(a.get('grund')) if a else None

    def _nl_lesen(self, zustand, sperrt):
        """je Lauf: laedt der Akku, obwohl unsere Sperre steht (sperrt)? -> Hinweis | None"""
        t, w = self.uhr(), self._lage.get('akku_steuerbar')
        if not sperrt or self._nl_aus or w is None or w >= -NL_WIRKUNG_W:   # akku > 0 Entladung
            zustand.pop('evcc_nl', None)
        else:
            m = zustand.get('evcc_nl')
            if not (_zahl(m) and 0 <= t - m):
                m = zustand['evcc_nl'] = t
            if t - m >= NL_WIRKUNG_S:
                self._nl_ruhe(zustand, 'der Akku laedt weiter (%.0f W), obwohl evcc das Laden sperrt' % -w)
        return 'Laden sperren: %s -- bleibt aus, sonst laeuft alles weiter' % self._nl_aus if self._nl_aus else None

    def vorrang(self, a, ga, t):
        """Vom Rahmen vor dem Soll gerufen: der Plan ist bis zu 30 min alt. Kann evcc das Laden inzwischen nicht mehr sperren, gilt fuer seine Zeilen nicht_laden frei,
        also das, was der naechste Plan ohnehin will -- nie ABGELEHNT. a bleibt, zurueck kommt eine Kopie."""
        if not NICHT_LADEN or self.sperrt_laden() or not isinstance(a, dict) or not isinstance(a.get('stellwege'), dict):
            return a, ga
        S, n = dict(a['stellwege']), 0
        for k, s in S.items():
            if isinstance(s, dict) and s.get('platz') == 'hausakku' and isinstance(s.get('zeilen'), list):
                Z = []
                for z in s['zeilen']:
                    if isinstance(z, dict) and z.get('wort') == 'nicht_laden' and isinstance(z.get('zusatz'), dict):
                        z, n = dict(z, wort='frei', zusatz={k_: v_ for k_, v_ in z['zusatz'].items() if k_ != 'laden_max_w'}), n + 1
                    Z.append(z)
                S[k] = dict(s, zeilen=Z)
        return (dict(a, stellwege=S), '%s; Laden sperren geht hier gerade nicht, dafuer frei' % ga) if n else (a, ga)

    # --- EVCC_NETZLADEN_V1 ---
    def soll_anpassen(self, soll, ist, zustand):
        """Vom Rahmen nach den Schutzregeln gerufen: ist das Ladeziel der Zeile erreicht, gilt bis zu ihrem Ende halten (evcc selbst kennt nur seine eigene
        obere Grenze). -> (soll, Meldung | None)"""
        if soll.get('wort') != 'laden':
            zustand.pop('evcc_ladeziel', None)
            return soll, None
        ziel, soc = (soll.get('zusatz') or {}).get('laden_bis_pct'), self._lage.get('soc')
        m = zustand.get('evcc_ladeziel') if isinstance(zustand.get('evcc_ladeziel'), dict) else {}
        if not (_zahl(ziel) and _zahl(soc)):   # die Schutzregel haette schon gegriffen
            return dict(soll, wort='frei', zusatz={}, quelle='Normalzustand (Ladestand oder Ladeziel unlesbar)'), 'Ladestand oder Ladeziel unlesbar -- laedt nicht'
        if soc >= ziel or (m.get('erreicht') and soc > ziel - ZIEL_WIEDER_PCT):
            zustand['evcc_ladeziel'] = {'ziel': ziel, 'erreicht': m.get('erreicht') or self.uhr()}
            w = 'halten' if self.modus_fuer('halten') else 'frei'
            return dict(soll, wort=w, zusatz={'entladen_max_w': 0} if w == 'halten' else {}, quelle='%s (Ladeziel erreicht)' % soll.get('quelle')), \
                'Ladeziel erreicht: %.0f %% (Ladestand %.0f %%) -- %s' % (ziel, soc, w)   # 'Ladeziel erreicht' liest auch motor/waechter.py (WAECHTER_V18)
        zustand['evcc_ladeziel'] = {'ziel': ziel, 'erreicht': None}
        return soll, None

    def _lage_lesen(self, st, bat):
        """aus /api/state, was die Schutzregeln und das Ladeziel brauchen; was fehlt, ist None. Leistungen in W: netz > 0 Bezug, akku > 0 Entladung."""
        def z(v):
            return float(v) if _zahl(v) else None
        devs = [d for d in (bat.get('devices') or []) if isinstance(d, dict) and d.get('controllable') is True] if isinstance(bat.get('devices'), list) else []
        S = [(z(d.get('soc')), z(d.get('capacity'))) for d in devs]   # nur was evcc steuert: nur das laedt; nach Kapazitaet, wo jeder Akku sie nennt
        soc = None
        if S and all(s_ is not None and 0 <= s_ <= 100 for s_, _k in S):   # evcc zeigt in battery.soc 0, wenn kein Geraet einen Ladestand nennt
            G = [k_ for _s, k_ in S] if all(k_ is not None and k_ > 0 for _s, k_ in S) else [1.0] * len(S)
            soc = round(sum(s_ * g_ for (s_, _k), g_ in zip(S, G)) / sum(G), 2)
        L = {'soc': soc,
             'netz': z(st['grid'].get('power')) if isinstance(st.get('grid'), dict) else z(st.get('gridPower')), 'akku': z(bat.get('power')), 'auto': None, 'waerme': None}
        P = [z(d.get('power')) for d in devs]
        L['akku_steuerbar'] = sum(P) if P and all(p_ is not None for p_ in P) else L['akku']
        for lp in st.get('loadpoints') if isinstance(st.get('loadpoints'), list) else []:
            if isinstance(lp, dict) and lp.get('charging') is True:
                k = 'waerme' if lp.get('chargerFeatureHeating') is True else 'auto'
                L[k] = str(lp.get('title') or 'Ladepunkt')[:40]
        return L

    def _rolle(self, name):
        """-> (zugeordnet, Zustand als Text | None): eine Rolle des Standorts aus Home Assistant, HA_FRISCH_S lang gemerkt. Wirft nie."""
        alt = self._rollen_zuletzt.get(name)
        if alt and 0 <= self.mono() - alt[0] < HA_FRISCH_S:
            return alt[1]
        try:
            if self._anlage is None:
                from basis import anlage as _a
                self._anlage = _a
            eid = self._anlage.ent(name)
        except LookupError:   # ROLLE_FEHLT_V1: anlage wirft RolleFehlt (LookupError, kein KeyError), wo es das Geraet nicht gibt -- mit KeyError lud der Akku ohne SG-Ready-Kontakt nie
            eid = None
        except Exception:
            return True, None   # der Standort ist unlesbar: nie als 'nicht zugeordnet' durchwinken
        w = (False, None)
        if eid:
            try:
                if self._ha is None:
                    from basis.ha import HA
                    from basis import zugang
                    self._ha = HA(*zugang.ha_zugang(), timeout=5)
                z = self._ha.zustand(eid)
                w = (True, str(z.get('state')) if isinstance(z, dict) else None)
            except Exception:
                w = (True, None)
        self._rollen_zuletzt[name] = (self.mono(), w)
        return w

    def schutz(self):
        """die Schutzregeln des Stellwegs hausakku. Sie greifen nur, wenn die Zeile aus dem Netz laden will."""
        def nur_laden(f):
            def g(soll, lage):
                if (soll or {}).get('wort') != 'laden':
                    return False, 'kein Netzladen'
                return f(soll)
            return g

        def an_aus(rolle, eigen, text):
            def f(soll):
                if self._lage.get(eigen):
                    return True, '%s (evcc: %s)' % (text, self._lage[eigen])
                da, st = self._rolle(rolle)
                if not da:
                    return False, 'Rolle nicht zugeordnet'
                return (True, text) if st == 'on' else (False, '%s %s' % (rolle, st)) if st == 'off' else (True, '%s unlesbar (%s)' % (rolle, st))
            return nur_laden(f)

        def ladestand(soll):
            s = self._lage.get('soc')
            return (True, 'Ladestand nicht lesbar') if s is None else (False, 'Ladestand %.0f %%' % s)
        return {'netzladen_gesperrt_bei_wp': an_aus('wp.sg4', 'waerme', 'die Waermepumpe ist freigegeben'),
                'netzladen_gesperrt_bei_auto': an_aus('auto.laedt', 'auto', 'das Auto laedt'),
                'netzladen_gesperrt_ohne_ladestand': nur_laden(ladestand),
                'netzladen_gesperrt_bei_netzgrenze': nur_laden(self._netzgrenze), 'totmann_je_fenster': _schutz_totmann}

    def _netzgrenze(self, soll):
        """ANSCHLUSS_V1 mit evcc: gerechnet wird mit der vollen Ladeleistung des Akkus, denn evcc laedt nie mit weniger."""
        from basis import anschluss
        try:
            if self._anlage is None:
                from basis import anlage as _a
                self._anlage = _a
            grenze = anschluss.grenze_kw(self._anlage)
        except Exception:
            grenze = 0.0   # Standort unlesbar: der Akku laedt nicht aus dem Netz
        voll = _zahl_oder((soll.get('zusatz') or {}).get('ladeleistung_w'), 0.0)
        try:
            voll = max(voll, 1000.0 * _zahl_oder(self._anlage.kennwert('hausakku', 'lade_kw'), 8.0))
        except Exception:
            voll = max(voll, 8000.0)
        a, st_ = self._lage.get('akku'), self._lage.get('akku_steuerbar', self._lage.get('akku'))   # steuerbar: nur das laedt, wenn wir laden
        a, st_ = (None, None) if a is None or st_ is None else (a, st_)
        z = self._z if isinstance(self._z, dict) else {}
        laeuft = z.get('evcc_modus') == 'charge' and st_ is not None and st_ < -WIRKUNG_W
        voll = max(voll, self._lade_gemessen(z, -st_ if laeuft and -st_ > voll else None))
        return anschluss.akku_urteil(z.setdefault('evcc_netz', {}), self.uhr(), grenze, voll, self._lage.get('netz'),
                                     None if a is None else max(0.0, -st_), laeuft, None if a is None else max(0.0, st_) + max(0.0, a - st_))

    def _lade_gemessen(self, z, w):
        """-> W: so viel hat der Akku schon mehr geladen, als der Standort nennt (z. B. mehrere Akkus an einem evcc); 0 ohne. w: eben gemessen, sonst None.
        Eine einzelne Messung gilt LADE_EINMAL_S (ein Ausreisser sperrt das Laden nicht fuer immer), eine spaeter bestaetigte LADE_BESTAETIGT_S."""
        t, m = self.uhr(), z.get('evcc_lade_max') if isinstance(z.get('evcc_lade_max'), dict) else {}
        gilt = _zahl(m.get('w')) and _zahl(m.get('wand')) and 0 <= t - m['wand'] <= (LADE_BESTAETIGT_S if m.get('n') == 2 else LADE_EINMAL_S)
        if w is not None:
            kennt = _zahl(m.get('w')) and _zahl(m.get('wand')) and 0 <= t - m['wand'] <= LADE_BESTAETIGT_S   # solange sie gilt, laedt er nicht: bestaetigt wird sie erst danach
            if kennt and 0.8 * m['w'] <= w <= 1.25 * m['w']:
                if t - m['wand'] > 3600.0:
                    m['n'], m['wand'] = 2, t
                m['w'] = max(m['w'], w)
            elif not gilt or w > m['w']:
                m = {'w': w, 'wand': t, 'n': 1}
            z['evcc_lade_max'], gilt = m, True
        return m['w'] if gilt else 0.0

    def lesen(self, zustand):
        """wie _lesen; dazu die zuletzt gelesenen Modi (hoechstens KANN_FRISCH_S alt): ein Aussetzer von evcc oder der Schalt-Test nimmt dem Plan nicht das Laden"""
        self._nl_stand(zustand)   # NICHT_LADEN_V1
        r = self._lesen(zustand)
        if r.get('ok') and 'test' not in (r.get('roh') or {}):
            zustand['evcc_modi'] = {'modi': list(self._modes or []), 'wand': self.uhr()}
            return r
        m = zustand.get('evcc_modi') if isinstance(zustand.get('evcc_modi'), dict) else {}
        if _zahl(m.get('wand')) and 0 <= self.uhr() - m['wand'] <= KANN_FRISCH_S:
            vor, self._modes = self._modes, m.get('modi') or []
            r['faehigkeiten'] = self.faehigkeiten()
            self._modes = vor
        return r

    def _lesen(self, zustand):
        self._z = zustand
        if ERNEUERN_EVCC and self.ablage:   # AKKU_TEST_V1: waehrend des Schalt-Tests stellt der Treiber nichts (wie die Waerme); sein Modus verfaellt in evcc
            from basis import treiber_entity as te_
            gilt, text = te_.test_sperre(os.path.basename(self.ablage), self.ablage)
            if gilt:
                self._lage, self._frei_ok = {}, False
                return {'ok': True, 'fehler': None, 'wort': None, 'roh': {'test': text}, 'zweiter': None, 'hand': None, 'frist_tot': None,
                        'stellbar': False, 'grund': text, 'hinweise': []}
        try:
            st = self._state()
        except Exception as e:
            return {'ok': False, 'fehler': 'evcc nicht erreichbar: %s' % rahmen.fehler_text(e, 120)}
        hinweise = []
        modes, gm = modes_aus(st)
        if modes is not None and self._start_modes is None:
            self._start_modes = list(modes)
        elif modes is not None and modes != self._start_modes:
            hinweise.append('evcc-Modi geaendert: %s -> %s' % (self._start_modes, modes))
        self._modes = modes
        if self._interval is None:
            hinweise.append('evcc nennt kein interval -- Wartezeit %.0f s angenommen' % INTERVALL_RUECKFALL_S)
        # Laufluecke (der Treiber lief nicht): frei wird danach wieder aktiv gesetzt
        luecke = (self.mono() - self._mono_lauf) if self._mono_lauf is not None else (
            None if zustand.get('evcc_lauf_wand') is None else self.uhr() - zustand['evcc_lauf_wand'])
        if luecke is not None and luecke > LUECKE_S:
            self._frei_ok = False
            hinweise.append('Laufluecke %.0f s' % luecke)
        self._mono_lauf = self.mono()
        zustand['evcc_lauf_wand'] = self.uhr()
        ext = st.get('batteryModeExternal')
        feld_fehlt = ext is None
        gesetzt = ext not in _NICHT_GESETZT
        bm = st.get('batteryMode')
        s = self.seit_senden(zustand)
        unser = zustand.get('evcc_modus')
        gp = zustand.get('evcc_geplant')
        if gesetzt and ext != unser and isinstance(gp, dict) and gp.get('modus') == ext and self.uhr() - float(gp.get('wand', 0)) < FRIST_S:
            unser = zustand['evcc_modus'] = ext       # eigene Waise: POST kam an, der Zustand wurde nicht mehr geschrieben
            zustand['evcc_gesendet_wand'] = gp['wand']
            s = self.seit_senden(zustand)
            hinweise.append('eigene Sendung %s ohne gesicherten Zustand uebernommen' % ext)
        unklar = None
        if FREI_BUDGET and isinstance(gp, dict) and unser and gp.get('modus') == unser:
            try:
                unklar = float(gp.get('wand'))   # FREI_BUDGET_V1: Sendung ohne Antwort (langsames evcc) -- sie kann angekommen sein
            except (TypeError, ValueError):
                unklar = None
        zustand.pop('evcc_geplant', None)
        hand = None
        if unser and feld_fehlt:
            hinweise.append('evcc neu gestartet: unser Modus %s ist weg' % unser)
            zustand['evcc_modus'] = unser = None
            self._frei_ok = False
        elif unser and not gesetzt and s is not None and s >= FRIST_S - 1.0:
            zustand['evcc_abgelaufen'] = {'modus': unser, 'wand': float(zustand.get('evcc_gesendet_wand') or self.uhr()) + FRIST_S}
            if unklar is not None and unklar + FRIST_S > zustand['evcc_abgelaufen']['wand']:
                zustand['evcc_abgelaufen']['wand'] = min(unklar + FRIST_S, self.uhr())   # FREI_BUDGET_V1: der spaetere Ablauf gilt
            hinweise.append('unser Modus %s ist abgelaufen (%.0f s nach der letzten Sendung)' % (unser, s))
            zustand['evcc_modus'] = unser = None
        if gesetzt and ext != unser:
            hand = 'fremder externer Modus %s (Hand oder anderer Schreiber)' % ext
            zustand['evcc_modus'] = None
        elif unser and not gesetzt:
            hand = 'unser Modus %s ist %.0f s nach der Sendung weg, vor Fristende (von Hand geloescht)' % (unser, s if s is not None else -1)
            zustand['evcc_modus'] = None
        ab = zustand.get('evcc_abgelaufen')
        if isinstance(ab, dict) and self.uhr() > float(ab.get('wand', 0)) + 3 * self.intervall_s() + 5.0:
            zustand.pop('evcc_abgelaufen', None)
        frist_tot = None
        if gesetzt and ext == unser and s is not None and s > FRIST_S + self.intervall_s() + 2.0:
            frist_tot = 'evcc traegt unseren Modus %s seit %.0f s ohne Erneuern -- die 60-s-Frist von evcc wirkt nicht' % (ext, s)
        zweiter = []
        fw = fremd_akku(zustand, self.uhr(), ext if gesetzt and hand is not None else None)   # FREMD_AKKU_V1
        if fw:
            zweiter.append(fw)
        opt, oa = st.get('optimizer'), st.get('optimizerAutomatic')
        if optimierer_stellt(st):
            zweiter.append('evcc-Optimierer an (optimizer=%s, optimizerAutomatic=%s)' % (opt, oa))
        gcl = st.get('batteryGridChargeLimit')
        if gcl is not None:
            zweiter.append('evcc-Netzladegrenze gesetzt (batteryGridChargeLimit=%s)' % gcl)
        if st.get('batteryDischargeControl') is True:
            zweiter.append('evcc-Entladesperre an (batteryDischargeControl)')
        self._heil_folge, ruhe = None, None
        if FOLGE_PRUEFEN:      # FOLGE_PRUEFEN_V1
            ru = zustand.get('evcc_folge_ruhe')
            if isinstance(ru, dict):
                try:
                    bis = float(ru.get('bis'))
                except (TypeError, ValueError):
                    bis = self.uhr() + FOLGE_RUHE_S      # unlesbar: die Ruhe gilt neu, nie still vorbei
                    zustand['evcc_folge_ruhe'] = {'seit': self.uhr(), 'bis': bis, 'text': 'Ruhe-Eintrag unlesbar'}
                if self.uhr() < bis:
                    ruhe = 'Ruhe nach Folge-Befund bis %s (%s)' % (time.strftime('%H:%M:%S', time.localtime(bis)), str(ru.get('text'))[:140])
                else:
                    zustand.pop('evcc_folge_ruhe', None)
                    hinweise.append('Ruhe nach Folge-Befund vorbei (%.0f s)' % FOLGE_RUHE_S)
            unser_jetzt = zustand.get('evcc_modus')
            if gesetzt and unser_jetzt and ext == unser_jetzt:
                fo = zustand.get('evcc_folge')
                if not isinstance(fo, dict) or fo.get('modus') != ext or not isinstance(fo.get('ab'), (int, float)) or isinstance(fo.get('ab'), bool):
                    fo = zustand['evcc_folge'] = {'modus': ext, 'ab': float(zustand.get('evcc_gesendet_wand') or self.uhr()), 'ok': False}
                if bm == ext:
                    fo['ok'] = True
                elif (ext, bm) in FOLGE_ERLAUBT:
                    hinweise.append('batteryMode %s bei externem Modus %s (evcc dimmt, par. 14a; erlaubt, gemeldet)' % (bm, ext))
                else:
                    if fo.get('ok'):         # folgte schon, weicht jetzt ab: die Uhr laeuft ab dieser Lesung
                        fo['ok'], fo['ab'] = False, self.uhr()
                    dauer = self.uhr() - fo['ab']
                    if dauer > self._folge_grenze():
                        self._heil_folge = ('batteryMode %s folgt dem externen Modus %s seit %.0f s nicht (Grenze ein Intervall + %.0f s = %.0f s; '
                                            'evcc konnte die Batterie nicht stellen)' % (bm, ext, dauer, FOLGE_KARENZ_S, self._folge_grenze()))
                    else:
                        hinweise.append('batteryMode %s folgt dem externen Modus %s noch nicht (%.0f s, Grenze %.0f s)' % (bm, ext, dauer, self._folge_grenze()))
            elif not gesetzt:
                zustand.pop('evcc_folge', None)
        elif gesetzt and bm != ext:
            hinweise.append('batteryMode %s, batteryModeExternal %s (Dimmen o. a.; erlaubt)' % (bm, ext))
        bat = st.get('battery') if isinstance(st.get('battery'), dict) else {}
        self._lage = self._lage_lesen(st, bat)
        nl_ = self._nl_lesen(zustand, gesetzt and ext == zustand.get('evcc_modus') and ext in KANN_SPERREN[0][1]) if NICHT_LADEN else None   # NICHT_LADEN_V1
        if nl_:
            hinweise.append(nl_)
        roh = {'batteryMode': bm, 'batteryModeExternal': ext if gesetzt else ('fehlt' if feld_fehlt else 'nicht gesetzt'),
               'interval': self._interval, 'battery_power_w': bat.get('power'), 'battery_soc_pct': self._lage['soc'], 'modes': modes, 'optimizer': opt, 'optimizerAutomatic': oa,
               'batteryGridChargeLimit': 'nicht gesetzt' if gcl is None else gcl, 'batteryDischargeControl': st.get('batteryDischargeControl')}
        if frist_tot:
            self._heil_folge = None      # der Waechter (Modus ohne Frist) geht vor
        self._spur(zustand)
        return {'ok': True, 'wort': self.wort_fuer(ext) if gesetzt else None, 'gesetzt': gesetzt, 'feld_fehlt': feld_fehlt, 'ext': ext if gesetzt else None,
                'roh': roh, 'zweiter': '; '.join(zweiter) or None, 'hand': hand, 'frist_tot': frist_tot or self._heil_folge,
                'stellbar': modes is not None and ruhe is None, 'grund': gm or ruhe, 'hinweise': hinweise}

    def abweichung(self, soll, ist, zustand):
        ziel = self.modus_fuer(soll['wort'])
        if soll['wort'] == 'frei':
            if ist.get('gesetzt'):
                return True          # unser Modus steht (fremde sind Hand): aktiv normal, dann loeschen
            return not self._frei_ok or bool(ist.get('feld_fehlt'))
        if ist.get('ext') != ziel or zustand.get('evcc_modus') != ziel:
            return True
        s = self.seit_senden(zustand)
        if SCHLEIFE_SCHUTZ:      # SCHLEIFE_SCHUTZ_V1: Schwelle so, dass die naechste Sendung spaetestens ERNEUERN_BIS_S nach der letzten geht
            return s is None or s >= min(ERNEUERN_S, ERNEUERN_BIS_S - self.takt_s)
        return s is None or s >= ERNEUERN_S      # Erneuern (Totmann)

    def _senden(self, methode, pfad, warum, gesendet):
        t0 = self.mono()
        try:
            code, text = self._anfrage(methode, pfad)
        except Exception as e:
            if FREI_BUDGET:      # FREI_BUDGET_V1: eine Sendung ohne Antwort kann angekommen sein -- sie wird genannt
                gesendet.append({'methode': methode, 'pfad': pfad, 'http': None, 'antwort': 'ohne Antwort: %s' % rahmen.fehler_text(e, 60), 'warum': warum,
                                 'dauer_s': round(self.mono() - t0, 2)})
            raise
        gesendet.append({'methode': methode, 'pfad': pfad, 'http': code, 'antwort': (text or '').strip()[:80], 'warum': warum,
                         'dauer_s': round(self.mono() - t0, 2)})
        return code, text

    def _warte_bm(self, bedingung, grenze):
        """-> (True, Sekunden, batteryMode, ext) sobald bedingung(bm, ext) gilt; (False, ...) nach grenze s"""
        t0 = self.mono()
        while True:
            st = self._state()
            bm, ext = st.get('batteryMode'), st.get('batteryModeExternal')
            if bedingung(bm, ext):
                return True, self.mono() - t0, bm, ext
            if self.mono() - t0 > grenze:
                return False, self.mono() - t0, bm, ext
            self._schlafen(0.25)

    def _loeschen_und_takt(self, warum, zustand, gesendet):
        """Loesch-Regel: DELETE, dann warten, bis evcc den geloeschten Zustand zeigt. -> (ok, Text)"""
        pre = self._state()
        pre_bm = pre.get('batteryMode')
        code, text = self._senden('DELETE', '/api/batterymode', 'Loesch-Regel: ' + warum, gesendet)
        if code != 200:
            return False, 'DELETE /api/batterymode HTTP %s: %s' % (code, (text or '')[:80])
        zustand['evcc_modus'] = None
        self.speichern()
        if pre_bm not in ('normal', 'unknown', None, ''):
            ok, dauer, bm, ext = self._warte_takt(pre_bm)
            if not ok:
                return False, 'evcc zeigt nach %.1f s keinen Takt (batteryMode bleibt %s, extern %s)' % (dauer, bm, ext)
            return True, 'Takt gesehen nach %.1f s (batteryMode %s -> %s)' % (dauer, pre_bm, bm)
        nach = self._state()
        if nach.get('batteryModeExternal') is None and pre.get('batteryModeExternal') is None:
            return True, 'evcc frisch gestartet (batteryModeExternal fehlt, batteryMode %s): keine Frist offen, kein Warten' % pre_bm
        ab = zustand.get('evcc_abgelaufen')
        if isinstance(ab, dict) and ab.get('modus') == 'normal':
            warte = float(ab['wand']) + 3 * self.intervall_s() + 5.0 - self.uhr()
            regel = 'unser normal lief ab, Takt unsichtbar -- Zeitregel bis Ablauf + 3 Intervalle + 5 s'
        else:
            warte = self.intervall_s() + 1.0
            regel = 'Takt unsichtbar (batteryMode war %s), kein Ablauf offen -- ein Intervall + 1 s' % pre_bm
        if warte > 0:
            self._schlafen(warte)
        st = self._state()
        if st.get('batteryModeExternal') not in _NICHT_GESETZT:
            return False, 'nach dem Warten steht wieder ein externer Modus (%s)' % st.get('batteryModeExternal')
        return True, '%s (%.1f s)' % (regel, max(warte, 0.0))

    def _warte_takt(self, pre_bm):
        return self._warte_bm(lambda bm, ext: ext in _NICHT_GESETZT and bm != pre_bm, self._takt_grenze())

    def _setzen(self, modus, ist, zustand, gesendet):
        """POST modus: direkt nur bei unserem laufenden Modus (Erneuern/Wechsel in der Frist), sonst erst die Loesch-Regel. -> (ok, Text)"""
        s = self.seit_senden(zustand)
        unser = zustand.get('evcc_modus')
        direkt = self._gestartet and ist.get('gesetzt') and ist.get('ext') == unser and s is not None and s <= LUECKE_S
        text = 'direkt (unser %s laeuft, %.0f s)' % (unser, s) if direkt else ''
        if not direkt:
            zustand['evcc_wir'] = True   # FREMD_AKKU_V1: ab hier stellt die App; ein fremder Modus danach ist ein neuer Eingriff
            if not self._gestartet:
                warum = 'Start des Treibers'
            elif s is not None and s > LUECKE_S:
                warum = 'Sendeluecke %.1f s' % s
            else:
                warum = 'kein eigener laufender Modus (extern %s)' % (ist.get('roh') or {}).get('batteryModeExternal')
            ok, text = self._loeschen_und_takt(warum, zustand, gesendet)
            if not ok:
                return False, 'Loesch-Regel (%s): %s -- nicht gesetzt' % (warum, text)
            halt = self.halt() if self.halt is not None and modus != 'normal' else None
            if halt:   # die Loesch-Regel wartete einen Takt (bis rund 30 s): was inzwischen gesperrt ist, geht nicht mehr hinaus
                return False, '%s -- nicht gesetzt' % halt
        zustand['evcc_geplant'] = {'modus': modus, 'wand': self.uhr()}
        self.speichern()
        tw, tm = self.uhr(), self.mono()       # Zeitstempel VOR dem Senden
        code, antwort = self._senden('POST', '/api/batterymode/' + modus, 'Erneuern' if direkt and ist.get('ext') == modus else 'setzen', gesendet)
        if code != 200:
            zustand.pop('evcc_geplant', None)
            if NICHT_LADEN and modus in KANN_SPERREN[0][1]:   # evcc lehnt es ab, obwohl es den Modus nennt: nicht je Lauf neu versuchen
                self._nl_ruhe(zustand, 'evcc lehnt das Sperren des Ladens ab (HTTP %s)' % code, True)
            return False, 'POST /api/batterymode/%s HTTP %s: %s' % (modus, code, (antwort or '')[:80])
        self._voll = not (direkt and ist.get('ext') == modus)
        if FOLGE_PRUEFEN and self._voll:
            zustand['evcc_folge'] = {'modus': modus, 'ab': tw, 'ok': False}      # FOLGE_PRUEFEN_V1: ab hier muss batteryMode folgen
        zustand['evcc_modus'] = modus
        zustand['evcc_gesendet_wand'] = tw
        zustand['evcc_eigene'] = dict(zustand['evcc_eigene'] if isinstance(zustand.get('evcc_eigene'), dict) else {}, **{modus: tw})   # FREMD_AKKU_V1
        self._mono_send = tm
        zustand['evcc_antwort'] = (antwort or '').strip()[:40]
        zustand.pop('evcc_geplant', None)
        self._gestartet = True
        return True, text

    def schreiben(self, soll, ist, zustand):
        w, self.gestellt = {'ok': False, 'fehler': 'abgebrochen'}, []
        try:   # STELLJOURNAL_V1: die Akku-Betriebsart, die gelten soll; dasselbe erneuert (Frist 60 s) ist keine Aenderung
            w = self._schreiben_spur(soll, ist, zustand)
            return w
        finally:
            vor_ = (ist or {}).get('ext')
            self.gestellt = [{'ziel': 'batteryMode', 'feld': 'batteriemodus', 'vorher': 'normal' if vor_ in _NICHT_GESETZT else vor_, 'gesetzt': self.modus_fuer(soll['wort']),
                              'fehler': None if w.get('ok') else str(w.get('fehler'))[:80]}] + self.gestellt

    def _freigegeben(self, unser, fehler=None):   # STELLJOURNAL_V1: unser Modus ist zurueckgenommen
        self.gestellt = (getattr(self, 'gestellt', None) or []) + [{'ziel': 'batteryMode', 'feld': 'batteriemodus', 'vorher': unser, 'gesetzt': 'normal', 'fehler': fehler, 'frei': True}]

    def _schreiben_spur(self, soll, ist, zustand):
        gesendet = []
        if not FREI_BUDGET:
            return self._schreiben(soll, ist, zustand, gesendet)
        try:                     # FREI_BUDGET_V1: auch ein Lauf, der wirft, nennt, was er gesendet hat; die Laufluecke zaehlt ab dem Ende
            return self._schreiben(soll, ist, zustand, gesendet)
        except Exception as e:
            return {'ok': False, 'fehler': rahmen.fehler_text(e), 'gesendet': gesendet}
        finally:
            self._spur(zustand)

    def _schreiben(self, soll, ist, zustand, gesendet):
        ziel = self.modus_fuer(soll['wort'])
        if ziel is None or ziel not in (self._modes or []):
            return {'ok': False, 'fehler': 'Modus fuer %s nicht in battery.devices[].modes -- abgelehnt' % soll['wort'], 'gesendet': gesendet}
        if soll['wort'] != 'frei':
            ok, text = self._setzen(ziel, ist, zustand, gesendet)
            return {'ok': ok, 'fehler': None if ok else text, 'text': text, 'gesendet': gesendet}
        # frei: aktiv normal, Wirkung abwarten, dann loeschen (evccs eigene Logik)
        if FREI_BUDGET:
            return self._frei_budget(ziel, ist, zustand, gesendet)
        if not (ist.get('ext') == ziel and zustand.get('evcc_modus') == ziel):
            ok, text = self._setzen(ziel, ist, zustand, gesendet)
            if not ok:
                return {'ok': False, 'fehler': text, 'gesendet': gesendet}
        ok, dauer, bm, ext = self._warte_bm(lambda b, e: b == ziel, self._takt_grenze())
        self._frei_text = 'batteryMode %s nach %.1f s' % (bm, dauer)
        code, text = self._senden('DELETE', '/api/batterymode', 'frei: evcc regelt wieder selbst', gesendet)
        if code != 200:
            return {'ok': False, 'fehler': 'frei: DELETE HTTP %s (normal laeuft nach 60 s ab)' % code, 'gesendet': gesendet}
        zustand['evcc_modus'] = None
        zustand['evcc_frei_wand'] = self.uhr()
        if not ok:
            return {'ok': False, 'fehler': 'frei: evcc zeigt nach %.1f s nicht batteryMode %s (sondern %s) -- geloescht, Wirkung offen' % (dauer, ziel, bm),
                    'gesendet': gesendet}
        self._frei_ok = True
        return {'ok': True, 'gesendet': gesendet}

    def _frei_budget(self, ziel, ist, zustand, gesendet):
        """FREI_BUDGET_V1: normal senden, Wirkung abwarten (hoechstens die Folge-Grenze; laeuft die Frist dabei auf ERNEUERN_S, wird
        normal erneuert), dann DELETE bei LAUFENDER Frist. Die 60-s-Grenze von evcc reisst nicht: zwischen zwei Sendungen liegen
        hoechstens ERNEUERN_S + eine Anfrage (HTTP_TIMEOUT_S) + 0.25 s."""
        if not (ist.get('ext') == ziel and zustand.get('evcc_modus') == ziel):
            ok, text = self._setzen(ziel, ist, zustand, gesendet)
            if not ok:
                return {'ok': False, 'fehler': text, 'gesendet': gesendet}
        grenze = self._folge_grenze() if FOLGE_PRUEFEN else self._takt_grenze()
        t0 = self.mono()
        gefolgt, erneuert = False, 0
        while True:
            st = self._state()
            bm, ext = st.get('batteryMode'), st.get('batteryModeExternal')
            s = self.seit_senden(zustand)
            if ext != ziel and LESE_NACHLAUF and s is not None and s < LESE_NACHLAUF_S:      # LESE_NACHLAUF_V1: noch der alte Stand?
                self._schlafen(0.25)
                continue
            if ext != ziel:
                return {'ok': False, 'fehler': 'frei: %s steht nicht mehr (extern %s nach %.1f s) -- nichts geloescht' % (ziel, ext, self.mono() - t0),
                        'gesendet': gesendet}
            if bm == ziel:
                gefolgt = True
                break
            if self.mono() - t0 > grenze:
                break
            s = self.seit_senden(zustand)
            if s is None or s >= ERNEUERN_S:
                ok, text = self._setzen(ziel, {'gesetzt': True, 'ext': ext, 'roh': {'batteryModeExternal': ext}}, zustand, gesendet)
                if not ok:
                    return {'ok': False, 'fehler': 'frei: Erneuern von %s gescheitert (%s) -- laeuft nach 60 s ab' % (ziel, text), 'gesendet': gesendet}
                erneuert += 1
            self._schlafen(0.25)
        dauer = self.mono() - t0
        self._frei_text = 'batteryMode %s nach %.1f s%s' % (bm, dauer, ', dabei %d-mal erneuert' % erneuert if erneuert else '')
        code, text = self._senden('DELETE', '/api/batterymode', 'frei: evcc regelt wieder selbst', gesendet)
        if code != 200:
            return {'ok': False, 'fehler': 'frei: DELETE HTTP %s (normal laeuft nach 60 s ab)' % code, 'gesendet': gesendet}
        s = self.seit_senden(zustand)
        if s is not None and s > LUECKE_S:       # das DELETE kam spaet: die Frist kann vorher abgelaufen sein -> Zeitregel der Loesch-Regel
            zustand['evcc_abgelaufen'] = {'modus': ziel, 'wand': min(float(zustand.get('evcc_gesendet_wand') or self.uhr()) + FRIST_S, self.uhr())}
            self._frei_text += '; DELETE erst %.0f s nach der letzten Sendung -- gilt als abgelaufen' % s
        zustand['evcc_modus'] = None
        zustand['evcc_frei_wand'] = self.uhr()
        zustand.pop('evcc_folge', None)
        if not gefolgt:
            if FOLGE_PRUEFEN:
                text = 'frei: batteryMode %s folgt %s nach %.1f s nicht (Grenze ein Intervall + %.0f s)' % (bm, ziel, dauer, FOLGE_KARENZ_S)
                self._ruhe_setzen(zustand, text)
                return {'ok': False, 'fehler': '%s -- geloescht, Ruhe %.0f s' % (text, FOLGE_RUHE_S), 'gesendet': gesendet}
            return {'ok': False, 'fehler': 'frei: evcc zeigt nach %.1f s nicht batteryMode %s (sondern %s) -- geloescht, Wirkung offen' % (dauer, ziel, bm),
                    'gesendet': gesendet}
        self._frei_ok = True
        return {'ok': True, 'gesendet': gesendet}

    def zuruecklesen(self, soll, zustand):
        try:
            return self._zuruecklesen(soll, zustand)
        finally:
            self._spur(zustand)

    def _zuruecklesen(self, soll, zustand):
        hinweise = []
        if soll['wort'] == 'frei':
            st = self._state()
            ext, bm = st.get('batteryModeExternal'), st.get('batteryMode')
            if ext not in _NICHT_GESETZT and LESE_NACHLAUF:      # LESE_NACHLAUF_V1
                _ok, dauer, bm, ext = self._warte_bm(lambda b, e: e in _NICHT_GESETZT, LESE_NACHLAUF_S)
                if ext in _NICHT_GESETZT:
                    hinweise.append('/api/state zeigte das DELETE erst nach %.1f s' % dauer)
            if ext not in _NICHT_GESETZT:
                return {'ok': False, 'fehler': 'nach frei steht extern %s' % ext}
            hinweise.append('frei: normal gesetzt, %s, dann geloescht -- evcc regelt selbst (extern %s, batteryMode %s)' % (self._frei_text, ext, bm))
            return {'ok': True, 'hinweise': hinweise}
        ziel = zustand.get('evcc_modus')
        try:
            a = json.loads(zustand.get('evcc_antwort') or '')
        except Exception:
            return {'ok': False, 'fehler': 'Antwort von evcc unlesbar: %r' % zustand.get('evcc_antwort')}
        if isinstance(a, bool) or not isinstance(a, (int, str)):
            return {'ok': False, 'fehler': 'Antwort von evcc ist kein Modus: %r' % (a,)}
        if isinstance(a, str) and a != ziel:
            return {'ok': False, 'fehler': 'evcc antwortet %s statt %s (Ersatz)' % (a, ziel)}
        st = self._state()
        ext = st.get('batteryModeExternal')
        if ext != ziel and LESE_NACHLAUF:      # LESE_NACHLAUF_V1: evcc veroeffentlicht den Zustand verzoegert -- kurz nachlesen
            _ok, dauer, _bm, ext = self._warte_bm(lambda b, e: e == ziel, LESE_NACHLAUF_S)
            if ext == ziel:
                hinweise.append('/api/state zeigte %s erst nach %.1f s' % (ziel, dauer))
        if ext != ziel:
            return {'ok': False, 'fehler': 'batteryModeExternal %s statt %s -- evcc hat ersetzt oder nicht uebernommen' % (ext, ziel)}
        if self._voll and FOLGE_PRUEFEN:      # FOLGE_PRUEFEN_V1
            ok, dauer, bm, ext = self._warte_bm(lambda b, e: b == ziel or e != ziel or (ziel, b) in FOLGE_ERLAUBT,
                                                min(self._folge_grenze(), FOLGE_WARTE_MAX_S))
            if ext != ziel:
                return {'ok': False, 'fehler': 'nach dem Takt batteryModeExternal %s statt %s' % (ext, ziel)}
            fo = zustand.get('evcc_folge')
            if bm == ziel:
                if isinstance(fo, dict):
                    fo['ok'] = True
                hinweise.append('batteryMode %s nach %.1f s' % (bm, dauer))
            elif (ziel, bm) in FOLGE_ERLAUBT:
                hinweise.append('batteryMode %s bei externem Modus %s (evcc dimmt, par. 14a; erlaubt, gemeldet)' % (bm, ziel))
            elif dauer > self._folge_grenze():
                text = 'batteryMode %s folgt dem externen Modus %s nach %.1f s nicht (Grenze ein Intervall + %.0f s; evcc konnte die Batterie nicht stellen)' % (
                    bm, ziel, dauer, FOLGE_KARENZ_S)
                g2 = []          # das DELETE des Befunds steht im Kanal unter zurueck.gesendet
                _ok, t2 = self._folge_befund(zustand, text, g2)
                return {'ok': False, 'fehler': '%s -- %s' % (text, t2), 'gesendet': g2}
            else:
                hinweise.append('batteryMode %s folgt %s nach %.1f s noch nicht -- geprueft wird ein Intervall + %.0f s nach dem Setzen (naechster Lauf)' % (
                    bm, ziel, dauer, FOLGE_KARENZ_S))
        elif self._voll:
            ok, dauer, bm, ext = self._warte_bm(lambda b, e: b == ziel or e != ziel, self._takt_grenze())
            if ext != ziel:
                return {'ok': False, 'fehler': 'nach dem Takt batteryModeExternal %s statt %s' % (ext, ziel)}
            if bm != ziel:
                hinweise.append('batteryMode %s statt %s nach %.1f s (Dimmen o. a.; erlaubt, gemeldet)' % (bm, ziel, dauer))
            else:
                hinweise.append('batteryMode %s nach %.1f s' % (bm, dauer))
        if self._voll:
            st = self._state()
            bat = st.get('battery') if isinstance(st.get('battery'), dict) else {}
            p = bat.get('power')
            if not isinstance(p, (int, float)) or isinstance(p, bool):
                hinweise.append('Wirkungsprobe: Batterieleistung nicht lesbar')
            elif soll['wort'] == 'halten' and p > WIRKUNG_W:
                hinweise.append('Wirkungsprobe FRAGLICH: Batterie entlaedt %.0f W trotz halten' % p)
            elif soll['wort'] == 'nicht_laden' and p < -WIRKUNG_W:
                hinweise.append('Wirkungsprobe: Batterie laedt noch (%.0f W)' % -p)
            elif soll['wort'] == 'laden' and p > -WIRKUNG_W:
                hinweise.append('Wirkungsprobe: Batterie laedt noch nicht (%.0f W)' % p)
            else:
                hinweise.append('Wirkungsprobe: Batterieleistung %.0f W' % p)
        return {'ok': True, 'hinweise': hinweise, 'antwort': a}

    def heilen(self, zustand):
        """unser Modus hat seine Frist ueberlebt: DELETE, Takt abwarten. -> {'ok', 'gesendet', 'text' | 'fehler'}"""
        gesendet = []
        unser = zustand.get('evcc_modus')
        if FOLGE_PRUEFEN and self._heil_folge:      # FOLGE_PRUEFEN_V1: kein Modus ohne Frist, sondern batteryMode folgt nicht
            try:
                ok, text = self._folge_befund(zustand, self._heil_folge, gesendet)
                return {'ok': ok, 'gesendet': gesendet, 'text': text, 'fehler': None if ok else text}
            finally:
                self._heil_folge = None
                self._spur(zustand)
        pre = self._state()
        if pre.get('batteryModeExternal') != unser:
            return {'ok': True, 'gesendet': gesendet, 'text': 'nicht mehr da'}
        code, _t = self._senden('DELETE', '/api/batterymode', 'Heilung: Modus ohne Frist', gesendet)
        if code != 200:
            return {'ok': False, 'fehler': 'DELETE HTTP %s' % code, 'gesendet': gesendet}
        self._freigegeben(unser)
        zustand['evcc_modus'] = None
        zustand.pop('evcc_abgelaufen', None)
        ok, dauer, bm, _e = self._warte_takt(pre.get('batteryMode'))
        if not ok and pre.get('batteryMode') != 'normal':
            return {'ok': False, 'fehler': 'geloescht, aber nach %.1f s kein Takt (batteryMode %s)' % (dauer, bm), 'gesendet': gesendet}
        self._gestartet = False      # naechstes Setzen wieder mit Loesch-Regel
        return {'ok': True, 'gesendet': gesendet, 'text': 'geloescht, batteryMode %s nach %.1f s' % (bm, dauer)}

    def beenden(self, zustand):
        gesendet = []
        unser = zustand.get('evcc_modus')
        if not unser:
            return {'ok': True, 'gesendet': gesendet, 'text': 'nichts von uns gesetzt'}
        try:
            ext = self._state().get('batteryModeExternal')
        except Exception as e:
            return {'ok': False, 'fehler': 'evcc nicht erreichbar: %s (der Modus verfaellt nach 60 s von selbst)' % rahmen.fehler_text(e, 80),
                    'gesendet': gesendet}
        if ext != unser:
            zustand['evcc_modus'] = None
            return {'ok': True, 'gesendet': gesendet, 'text': 'evcc traegt nicht mehr unseren Modus (%s) -- nichts geloescht' % ext}
        code, text = self._senden('DELETE', '/api/batterymode', 'geordnetes Beenden', gesendet)
        if code != 200:
            self._freigegeben(unser, 'HTTP %s' % code)
            return {'ok': False, 'fehler': 'DELETE HTTP %s' % code, 'gesendet': gesendet}
        self._freigegeben(unser)
        zustand['evcc_modus'] = None
        return {'ok': True, 'gesendet': gesendet}


# ---------------- Schutzregeln des Stellwegs (SCHLEIFE_SCHUTZ_V1) ----------------
def _schutz_totmann(soll, lage):
    """Regel 'laeuft von selbst ab, wenn es nicht erneuert wird': das leistet evcc (60 s nach der letzten Sendung); der Waechter frist_tot
    meldet und heilt einen Modus ohne Frist. Die Regel aendert das Soll nie."""
    return False, ''


# ---------------- prozessweite Sperre (PROZESS_SPERRE_V1) ----------------
def _schutzregeln(geraet):
    """die Schutzregeln, die das Geraet selbst pruefen kann; ein Name des Katalogs, der hier fehlt, haelt den Rahmen im Normalzustand"""
    return geraet.schutz() if hasattr(geraet, 'schutz') else {'totmann_je_fenster': _schutz_totmann}


class ProzessSperre(object):
    """flock fuer die ganze Laufzeit des Prozesses auf <ordner>/<stellweg>/prozess.lock (derselbe Stellweg) UND
    <ordner>/prozess_<evcc>.lock (dasselbe evcc unter anderem Stellweg-Namen). Ohne Warten: wer sie nicht bekommt, stellt nichts."""

    def __init__(self, ordner, name, geraet):
        self.pfade = [os.path.join(ordner, rahmen._sauber_name(name), 'prozess.lock'),
                      os.path.join(ordner, 'prozess_%s.lock' % rahmen._sauber_name(geraet.sperre_name))]
        self.fds = []
        self.url = geraet.url

    def nehmen(self):
        """-> (True, '') | (False, Grund)"""
        for pfad in self.pfade:
            try:
                os.makedirs(os.path.dirname(pfad), exist_ok=True)
                fd = os.open(pfad, os.O_RDWR | os.O_CREAT, 0o600)
            except OSError as e:
                self.lassen()
                return False, 'Sperrdatei %s nicht zu oeffnen (%s)' % (pfad, rahmen.fehler_text(e, 80))
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError as e:
                wer = ''
                try:
                    wer = os.pread(fd, 300, 0).decode('ascii', 'replace').strip().replace('\n', ' ')
                except OSError:
                    pass
                os.close(fd)
                self.lassen()
                if e.errno in (errno.EAGAIN, errno.EACCES):
                    return False, 'ein anderer Treiber-Prozess haelt %s (%s)' % (pfad, wer[:160] or 'ohne Angabe')
                return False, 'flock-Fehler %s an %s' % (errno.errorcode.get(e.errno, e.errno), pfad)
            self.fds.append(fd)
        inhalt = json.dumps({'pid': os.getpid(), 'seit': rahmen.iso(rahmen.jetzt()), 'evcc': evcc_kennung(self.url), 'fassung': FASSUNG}, sort_keys=True).encode('ascii')
        for fd in self.fds:
            try:
                os.ftruncate(fd, 0)
                os.pwrite(fd, inhalt + b'\n', 0)
            except OSError:
                pass             # die Angabe ist Auskunft; die Sperre haelt auch ohne sie
        return True, ''

    def lassen(self):
        for fd in self.fds:
            try:
                fcntl.flock(fd, fcntl.LOCK_UN)
            except OSError:
                pass
            os.close(fd)
        self.fds = []


def takt_pruefen(takt):
    """SCHLEIFE_SCHUTZ_V1 -> None | Grund: nur TAKT_MIN_S..TAKT_MAX_S haelt 'Erneuern alle 20-30 s'"""
    if isinstance(takt, bool) or not isinstance(takt, (int, float)) or takt != takt or not TAKT_MIN_S <= takt <= TAKT_MAX_S:
        return '--takt %r nicht erlaubt (%.0f-%.0f s): sonst haelt das Erneuern alle 20-30 s nicht' % (takt, TAKT_MIN_S, TAKT_MAX_S)
    return None


# ---------------- Standort frisch und Normalzustand bei 'nicht scharf' (NICHT_SCHARF_FRISCH_V1) ----------------
def standort_frisch():   # NICHT_SCHARF_FRISCH_V1
    """basis.anlage vergisst Katalog und Standort (neu_laden): der naechste Lauf liest nicht_scharf und den Steller von der Platte. Wirft nie --
    scheitert der Import, scheitert der Rahmen beim Lesen ebenso und stellt nichts (fail-safe)."""
    try:
        from basis import anlage as _a
        f = getattr(_a, 'neu_laden', None)
        if f is not None:
            f()
    except Exception:
        pass


def normal_bei_nicht_scharf(name, geraet, ordner, e, rueckzug=False):   # NICHT_SCHARF_FRISCH_V1; RUECKZUG_V1: rueckzug wie ein scharfer Aufruf, nur zum Zuruecknehmen
    """Sperrt den Lauf NUR nicht_scharf (Aufruf scharf, Marker da, Steller evcc) und steht im Zustand ein Modus von uns, nimmt geraet.beenden ihn
    zurueck (DELETE nur, wenn evcc noch unseren Modus traegt) -- unter der Geraete-Sperre. -> e (Status und Kanal neu). Wirft nie."""
    try:
        sp = e.get('sperre') or {}
        ns = sp.get('nicht_scharf')
        o = ordner or rahmen.ordner_std()
        d = os.path.join(o, rahmen._sauber_name(name))
        zp = os.path.join(d, 'zustand.json')
        z, _g = rahmen.json_lesen(zp)
        # ZP-Nr. 4: Rahmen und Waerme haben in evcc keine Ablaufzeit -- unser Wert geht auch bei fehlendem Marker zurueck (nur eigene Werte)
        ohne_ablauf = isinstance(z, dict) and any(isinstance(z.get(k_), dict) and any(z[k_].get(f_) for f_ in ('wir', 'gesendet', 'preis', 'preis_weg', 'plaene')) for k_ in ('rahmen', 'waerme'))
        ohne_ablauf = ohne_ablauf or (isinstance(z, dict) and bool(z.get('evcc_modus')))   # AKKU_EVCC_APP_V1: auch der Akku gleich, nicht erst nach 60 s (Laden aus dem Netz)
        if ohne_ablauf and (sp.get('scharf_aufruf') or rueckzug) and sp.get('steller_passt') and (ns or not sp.get('marker')):
            ns = ns or 'Marker fehlt'
        elif not ns or not (sp.get('scharf_aufruf') and sp.get('marker') and sp.get('steller_passt')):
            return e
        if not isinstance(z, dict) or not (z.get('evcc_modus') or ohne_ablauf):
            return e
        gs = rahmen.Sperre(os.path.join(o, 'sperre_%s.lock' % rahmen._sauber_name(geraet.sperre_name)))
        if not gs.nehmen():
            e['status'] = 'FEHLER: NICHT SCHARF: %s -- Geraete-Sperre %s, unser Modus verfaellt nach 60 s von selbst' % (ns, gs.grund)
            rahmen._kanal(d, e)
            return e
        try:
            if hasattr(geraet, 'zeitgrenze'):
                geraet.zeitgrenze(rahmen.LAUF_MAX_S)
            z, _g = rahmen.json_lesen(zp)
            z = z if isinstance(z, dict) else {}
            r = geraet.beenden(z)
            rahmen.atomar(zp, z)
        finally:
            if hasattr(geraet, 'zeitgrenze'):
                geraet.zeitgrenze(None)
            gs.lassen()
        e['nicht_scharf_normal'] = r
        e['geschrieben'] = bool(e.get('geschrieben')) or bool(r.get('gesendet'))
        if r.get('ok'):
            e['status'] = 'NICHT SCHARF: %s -- Normalzustand: %s' % (ns, 'unser Modus zurueckgenommen (DELETE)' if r.get('gesendet') else r.get('text'))
        else:
            e['status'] = 'FEHLER: NICHT SCHARF: %s -- Zuruecknehmen gescheitert: %s' % (ns, r.get('fehler'))
        rahmen._kanal(d, e)
    except Exception as x:
        e['status'] = 'FEHLER: NICHT SCHARF: %s' % rahmen.fehler_text(x)
    return e


def akku_halt(ablage, name, home=None):
    """AKKU_EVCC_APP_V1: darf am Hausakku jetzt noch etwas gesetzt werden? -> None | Grund. Fragt Marker, Not-Aus und die Freigabe der Seite. Wirft nie."""
    if ablage and not os.path.exists(os.path.join(ablage, rahmen.MARKER)):
        return 'Freigabe zurueckgenommen'
    sp = rahmen.sperre_lesen(home)
    g = sp['not_aus']['grund'] if sp.get('not_aus') else sp.get('alle_aus') or (sp.get('aus') or {}).get(name)
    return str(g) if g else None


def akku_ende(name, geraet, scharf, ordner, b):
    """AKKU_EVCC_APP_V1: Ende des scharfen Dauerlaufs am Hausakku. Hat die App vorher den Marker entfernt oder stellt ihn im Standort jemand anders,
    nahm rahmen.beenden nichts zurueck -- was noch von uns in evcc steht, geht trotzdem gleich zurueck (DELETE nur bei unserem Modus). -> b"""
    if not (NICHT_SCHARF_FRISCH and scharf and type(geraet) is EvccGeraet and b.get('betrieb') == 'schatten'):
        return b
    b['sperre'] = {'scharf_aufruf': True, 'steller_passt': True, 'marker': False, 'nicht_scharf': None}
    return normal_bei_nicht_scharf(name, geraet, ordner, b)


# ---------------- Schleife ----------------
def schleife(geraet, name, scharf, gereicht, ordner, absicht, takt=TAKT_S, dauer=None, einmal=False, aus=print, wer_pfad=None,
             uhr=None, schlaf=None, jetzt=None, beobachter=None, rueckzug=False, eltern=None):
    """Die Schleife und der Einzellauf (--einmal) gehen denselben Weg: je Lauf rahmen.lauf mit den Schutzregeln des Stellwegs.
    wer_pfad: die Datei von --wer-stellt, je Lauf neu gelesen; uhr/schlaf/jetzt/beobachter nur fuer Pruefungen. -> rc (0, 2 Aufruf, 3 Sperre)"""
    if not PROZESS_SPERRE and not SCHLEIFE_SCHUTZ:
        return _schleife_v2(geraet, name, scharf, gereicht, ordner, absicht, takt, dauer, einmal, aus)
    uhr, schlaf = uhr or time.time, schlaf or time.sleep
    ordner = ordner or rahmen.ordner_std()
    if SCHLEIFE_SCHUTZ:
        g = takt_pruefen(takt)
        if g:
            aus('FEHLER: %s' % g)
            return 2
        geraet.takt_s = float(takt)
    if isinstance(geraet, EvccRahmen):   # FAHRPLAN_V1
        geraet.auftrag = os.path.join(os.path.dirname(os.path.abspath(absicht or rahmen.absicht_std())), fahrplan.AUFTRAG)
    if isinstance(geraet, EvccWaerme):   # ERNEUERN_EVCC_V1
        geraet.ablage = os.path.join(ordner, rahmen._sauber_name(name))
    elif type(geraet) in (EvccRahmen, EvccGeraet):   # RAHMEN_WAECHTER_V1, AKKU_TEST_V1, ANSCHLUSS_LAST_V1
        geraet.ablage = os.path.join(ordner, rahmen._sauber_name(name))
    geraet.anschluss_scharf = bool(scharf)   # ANSCHLUSS_LAST_V1
    if type(geraet) is EvccGeraet and os.environ.get('EVCC_AKKU_LADEN') in ('ja', 'nein'):   # AKKU_EVCC_APP_V1
        geraet.laden_geprueft = os.environ['EVCC_AKKU_LADEN'] == 'ja'
    sperre = None
    if PROZESS_SPERRE:
        sperre = ProzessSperre(ordner, name, geraet)
        ok, g = sperre.nehmen()
        if not ok:
            aus('FEHLER: prozessweite Sperre: %s -- dieser Prozess stellt nichts' % g)
            try:
                rahmen.atomar(os.path.join(ordner, rahmen._sauber_name(name), 'prozess_abgewiesen.json'),
                              {'fassung': FASSUNG, 'stand': rahmen.iso(rahmen.jetzt()), 'pid': os.getpid(), 'grund': g[:300]})
            except Exception:
                pass
            return 3
    stopp = [False]

    def _halt(_s, _f):
        stopp[0] = True
    alt = {}
    for s in (signal.SIGTERM, signal.SIGINT):
        try:
            alt[s] = signal.signal(s, _halt)
        except ValueError:       # nicht im Hauptfaden (Pruefung): ohne Signal
            pass
    ende = None if dauer is None else uhr() + dauer
    letztes = None
    if type(geraet) is EvccGeraet:   # AKKU_EVCC_APP_V1
        geraet.halt = lambda: 'Ende des Treibers' if stopp[0] else akku_halt(geraet.ablage, name)

    def wer():
        """SCHLEIFE_SCHUTZ_V1: --wer-stellt je Lauf neu -- ein Wechsel des Stellers gilt im naechsten Lauf, nicht erst nach einem Neustart"""
        if not (SCHLEIFE_SCHUTZ and wer_pfad):
            return gereicht
        w, g = rahmen.json_lesen(wer_pfad)
        if not isinstance(w, dict):
            return {'name': None, 'fehler': '--wer-stellt %s: %s' % (wer_pfad, g or 'kein Objekt')}
        return w
    try:
        while not stopp[0]:
            if eltern is not None and os.getppid() != eltern:   # AKKU_EVCC_APP_V1: ohne die App, die ihn haelt, endet der Dauerlauf (und nimmt seinen Modus zurueck)
                aus('%s Elternprozess weg -- Ende' % rahmen.iso(rahmen.jetzt()))
                break
            w = wer()
            if NICHT_SCHARF_FRISCH:   # NICHT_SCHARF_FRISCH_V1
                standort_frisch()
            if type(geraet) is EvccRahmen:   # FAHRPLAN_V1
                try:
                    geraet.schatten = not (scharf and os.path.exists(os.path.join(geraet.ablage, rahmen.MARKER))) or rahmen.nicht_scharf_holen(name, w, geraet.anschluss_anlage) is not None
                except Exception:
                    geraet.schatten = True
            try:
                e = rahmen.lauf(name, geraet, scharf, w, _schutzregeln(geraet) if SCHLEIFE_SCHUTZ else None, ordner, absicht, jetzt() if jetzt else None,
                                {'treiber': 'evcc'})
            except Exception as ex:      # rahmen.lauf wirft nie; wenn doch, endet die Schleife nicht
                e = {'stand': rahmen.iso(rahmen.jetzt()), 'status': 'FEHLER: Schleife: %s' % rahmen.fehler_text(ex)}
            if NICHT_SCHARF_FRISCH:   # NICHT_SCHARF_FRISCH_V1
                e = normal_bei_nicht_scharf(name, geraet, ordner, e, rueckzug)
            if isinstance(w, dict) and w.get('fehler') and not rahmen.ist_ok(e['status']):
                e['status'] = '%s (%s)' % (e['status'], str(w['fehler'])[:160])
            if e['status'] != letztes:
                aus('%s %s' % (e['stand'], e['status']))
                letztes = e['status']
            if beobachter is not None:
                beobachter(e)
            if einmal:
                break
            weiter = uhr() + takt
            while not stopp[0] and uhr() < weiter and (ende is None or uhr() < ende):
                schlaf(0.2)
            if ende is not None and uhr() >= ende:
                break
    finally:
        try:
            if NICHT_SCHARF_FRISCH:   # NICHT_SCHARF_FRISCH_V1
                standort_frisch()
            if einmal and EINMAL_OHNE_BEENDEN and (isinstance(geraet, EvccWaerme) or (RAHMEN_APP and type(geraet) is EvccRahmen) or (type(geraet) is EvccGeraet and not scharf)):   # EINMAL_OHNE_BEENDEN_V1 (ZP 9; RAHMEN_APP_V1: der Rahmen im App-Lauf je Minute ebenso; AKKU_EVCC_APP_V1: der Akku im Schatten -- sein Kanal nennt dem Plan, was evcc kann)
                aus('%s einmal: ohne Beenden' % rahmen.iso(rahmen.jetzt()))
            else:
                b = rahmen.beenden(name, geraet, scharf, wer(), ordner, jetzt() if jetzt else None)
                b = akku_ende(name, geraet, scharf, ordner, b)
                aus('%s %s' % (b['stand'], b['status']))
        finally:
            for s, h in alt.items():
                signal.signal(s, h)
            if sperre is not None:
                sperre.lassen()
    return 0


def _schleife_v2(geraet, name, scharf, gereicht, ordner, absicht, takt=TAKT_S, dauer=None, einmal=False, aus=print):
    """die Schleife von V2 (PROZESS_SPERRE und SCHLEIFE_SCHUTZ aus)"""
    stopp = [False]

    def _halt(_s, _f):
        stopp[0] = True
    alt = {}
    for s in (signal.SIGTERM, signal.SIGINT):
        alt[s] = signal.signal(s, _halt)
    ende = None if dauer is None else time.time() + dauer
    letztes = None
    try:
        while not stopp[0]:
            e = rahmen.lauf(name, geraet, scharf, gereicht, None, ordner, absicht)
            if e['status'] != letztes:
                aus('%s %s' % (e['stand'], e['status']))
                letztes = e['status']
            if einmal:
                break
            weiter = time.time() + takt
            while not stopp[0] and time.time() < weiter and (ende is None or time.time() < ende):
                time.sleep(0.2)
            if ende is not None and time.time() >= ende:
                break
    finally:
        b = rahmen.beenden(name, geraet, scharf, gereicht, ordner)
        aus('%s %s' % (b['stand'], b['status']))
        for s, h in alt.items():
            signal.signal(s, h)
    return 0


def _arg(argv, name, vorgabe=None):
    if name in argv:
        i = argv.index(name)
        if i + 1 < len(argv):
            return argv[i + 1]
    return vorgabe


def vorschau(welcher, url, http=None, schlaf=None, **k):
    """ECHT_TEST_V1: die Frage vor dem Test, wie werkzeug/stellweg_test_ha.py --vorschau -- liest nur. -> {geht, was, dauer_min, grund, ab, trotz}. Wirft nie."""
    out, L = {'geht': False, 'was': None, 'dauer_min': None, 'grund': None, 'ab': None, 'trotz': None}, []
    try:
        z_ = _schalt_test().Anzeige(aus=L.append)
        if welcher == 'waerme':
            r = waerme_stellweg_test(url, http=http, schlaf=schlaf, zeige=z_, echt=True, **k)
            was, d_ = ('Die W\u00e4rmepumpe springt gleich wirklich an. Damit sie nicht zu kurz l\u00e4uft, dauert das etwa %d Minuten. Danach regelt evcc sie wieder wie vorher.'
                       % round(WAERME_MIN_LAUF_S / 60)), round((WAERME_MIN_LAUF_S + 300) / 60)
        elif welcher == 'akku':
            r = akku_stellweg_test(url, http=http, schlaf=schlaf, zeige=z_, erneuern=False, **k)
            was, d_ = 'Der Hausakku gibt gleich kurz keinen Strom ab. Darf er bei dir aus dem Netz laden, l\u00e4dt er danach ein bis zwei Minuten. Dann regelt evcc ihn wieder.', 5
        else:
            r = rahmen_stellweg_test(url, http=http, schlaf=schlaf, zeige=z_)
            was, d_ = 'evcc bekommt gleich kurz einen um 100 W h\u00f6heren Wert f\u00fcr die Reserve und danach wieder den alten.', 1
        if r.get('ok') is False:
            satz = next((e.get('text') for e in reversed([json.loads(x.split(' ', 1)[1]) for x in L]) if e.get('ok') is False), None)
            out['grund'], out['trotz'] = satz or 'Die Ladesteuerung (evcc) antwortet gerade nicht', r.get('trotz')
        else:
            out.update(geht=True, was=was, dauer_min=int(d_))
    except Exception as ex:   # noqa: BLE001
        out.update(grund='Die Ladesteuerung (evcc) antwortet gerade nicht', fehler=rahmen.fehler_text(ex, 120))
    return out


def main(argv):
    if '--selbsttest' in argv:
        return selbsttest()
    if '--vorschau' in argv:
        print('VORSCHAU ' + json.dumps(vorschau('waerme' if '--waerme-test' in argv else 'akku' if '--akku-test' in argv else 'rahmen', _arg(argv, '--evcc') or os.environ.get('EVCC_URL')),
                                       ensure_ascii=True, sort_keys=True))
        return 0
    if '--rahmen-test' in argv:   # EVCC_RAHMEN_V1: Stellweg-Test des Rahmens (ohne --ausfuehren nur lesen); RAHMEN_APP_V1: Adresse aus der Umgebung, Bericht, Sperre
        th_ = _arg(argv, '--treiber-heim') if RAHMEN_APP and '--erneuern' in argv else None
        if '--erneuern' in argv and not th_:   # Zweitpruefer 5/10: an einem scharfen Stellweg nie ohne Sperre testen
            print('BEFUND --erneuern ohne Sperre (%s) -- kein Test' % ('RAHMEN_APP aus' if not RAHMEN_APP else '--treiber-heim fehlt'))
            return 1
        sw_ = rahmen._sauber_name(_arg(argv, '--stellweg') or 'evcc_rahmen')
        r = rahmen_stellweg_test(_arg(argv, '--evcc') or (os.environ.get('EVCC_URL') if RAHMEN_APP else None), '--ausfuehren' in argv,
                                 bericht=_arg(argv, '--bericht') if RAHMEN_APP else None, sperre_ordner=os.path.join(th_, 'treiber', sw_) if th_ else None,
                                 stellweg=sw_, zeige=_schalt_test().Anzeige() if '--ausfuehren' in argv else None)   # SCHALT_TEST_V1: live ins Protokoll
        print(json.dumps(r, ensure_ascii=True))
        if r.get('ok') is False:   # der Motor nimmt die letzte Zeile mit BEFUND als Grund (motor.py _test_ende)
            print('BEFUND %s' % str(r.get('grund'))[:280])
        return 0 if r.get('ok') is not False else 2 if str(r.get('grund')).startswith('ZURUECKSETZEN') else 1   # 2: die App stellt weiter zurueck (RUECKSTELL_V1)
    if '--akku-test' in argv:   # AKKU_TEST_V1: Schalt-Test des Hausakkus ueber evcc (ohne --ausfuehren nur lesen)
        th_ = _arg(argv, '--treiber-heim')   # auch der erste Test sperrt: sonst hielte der Lauf je Minute ihn fuer eine fremde Hand
        if '--erneuern' in argv and not th_:
            print('BEFUND --erneuern ohne Sperre (--treiber-heim fehlt) -- kein Test')
            return 1
        sw_ = rahmen._sauber_name(_arg(argv, '--stellweg') or 'hausakku')
        r = akku_stellweg_test(_arg(argv, '--evcc') or os.environ.get('EVCC_URL'), '--ausfuehren' in argv, _arg(argv, '--bericht'),
                               sperre_ordner=os.path.join(th_, 'treiber', sw_) if th_ else None, stellweg=sw_, erneuern='--erneuern' in argv, echt='--echt' in argv,
                               zeige=_schalt_test().Anzeige() if '--ausfuehren' in argv else None)   # SCHALT_TEST_V1
        print(json.dumps(r, ensure_ascii=True))
        if r.get('ok') is False:   # der Motor nimmt die letzte Zeile mit BEFUND als Grund (motor.py _test_ende)
            print('BEFUND %s' % str(r.get('grund'))[:280])
        return 0 if r.get('ok') is not False else 1
    if '--waerme-test' in argv:   # WAERME_TEST_V1: Stellweg-Test sg_ready mit Steller evcc (ohne --ausfuehren nur lesen)
        lpw = _arg(argv, '--ladepunkt')
        try:
            th_ = _arg(argv, '--treiber-heim') if '--erneuern' in argv else None   # ERNEUERN_EVCC_V1: test.json unter <heim>/treiber/<stellweg>
            sw_ = rahmen._sauber_name(_arg(argv, '--stellweg') or 'sg_ready')   # Zweitpruefer 11: der Name des Stellwegs, nicht fest
            r = waerme_stellweg_test(_arg(argv, '--evcc') or os.environ.get('EVCC_URL'), int(lpw) if lpw else None, '--ausfuehren' in argv, _arg(argv, '--bericht'),
                                     sperre_ordner=os.path.join(th_, 'treiber', sw_) if th_ else None, echt='--echt' in argv, trotz='--trotz' in argv, stellweg=sw_,
                                     zeige=_schalt_test().Anzeige() if '--ausfuehren' in argv else None)   # SCHALT_TEST_V1
        except ValueError as e:
            r = {'ok': False, 'schritte': [], 'grund': rahmen.fehler_text(e)}
        print(json.dumps(r, ensure_ascii=True))
        if r.get('ok') is False:   # der Motor nimmt die letzte Zeile mit BEFUND als Grund (motor.py _test_ende)
            print('BEFUND %s' % str(r.get('grund'))[:280])
        return 0 if r.get('ok') is not False else 2 if str(r.get('grund')).startswith('ZURUECKSETZEN') else 1   # 2: die App stellt weiter zurueck (RUECKSTELL_V1)
    if '--zurueck' in argv:   # RUECKSTELL_V1
        th_, sw_ = _arg(argv, '--treiber-heim'), _arg(argv, '--stellweg')
        return (rahmen_zurueck if (rahmen.json_lesen(_arg(argv, '--zurueck'))[0] or {}).get('art') == 'rahmen' else waerme_zurueck)(_arg(argv, '--evcc') or os.environ.get('EVCC_URL'), _arg(argv, '--zurueck'), ausfuehren='--ausfuehren' in argv, ordner=os.path.join(th_, 'treiber', sw_) if th_ and sw_ else None)
    if '--lauf' not in argv:
        print(__doc__)
        return 2
    url, name = _arg(argv, '--evcc') or os.environ.get('EVCC_URL') or None, _arg(argv, '--stellweg')   # EVCC_WAERME_APP_V1: die App gibt die Adresse ueber die Umgebung (wie dem Motor)
    if not url or not name:
        print('FEHLER: --evcc und --stellweg noetig')
        return 2
    gereicht = None
    ws = _arg(argv, '--wer-stellt')
    if ws:
        gereicht, g = rahmen.json_lesen(ws)
        if gereicht is None:
            print('FEHLER: --wer-stellt %s' % g)
            return 2
    d = _arg(argv, '--dauer')
    if not PROZESS_SPERRE and not SCHLEIFE_SCHUTZ:
        return schleife(EvccGeraet(url), name, '--scharf' in argv, gereicht, _arg(argv, '--ordner'), _arg(argv, '--absicht'),
                        float(_arg(argv, '--takt', TAKT_S)), None if d is None else float(d), '--einmal' in argv)
    try:
        takt, dauer = float(_arg(argv, '--takt', TAKT_S)), None if d is None else float(d)
        lpw = _arg(argv, '--ladepunkt')   # EVCC_WAERME_V1: Nummer des Waerme-Ladepunkts (sonst der einzige)
        if name == 'auto':   # AUTO_FUEHRT_EVCC_V1 (27.12.2026): den Lademodus eines Autos stellt nur evcc
            raise ValueError('Stellweg auto: das Laden fuehrt evcc, diese App stellt den Lademodus nicht')
        geraet = (EvccRahmen(url) if name == 'evcc_rahmen'   # EVCC_RAHMEN_V1
                  else EvccWaerme(url, int(lpw) if lpw else None) if name == 'sg_ready'   # EVCC_WAERME_V1
                  else EvccGeraet(url))
    except ValueError as e:
        print('FEHLER: %s' % rahmen.fehler_text(e))
        return 2
    return schleife(geraet, name, '--scharf' in argv, gereicht, _arg(argv, '--ordner'), _arg(argv, '--absicht'), takt, dauer, '--einmal' in argv,
                    wer_pfad=ws, rueckzug='--rueckzug' in argv,   # RUECKZUG_V1
                    eltern=os.getppid() if '--mit-eltern' in argv else None)


LP_NACHLAUF_S = 3.0      # wie LESE_NACHLAUF_S: /api/state zeigt einen neuen Wert verzoegert


# ---------------- ANSCHLUSS_LAST_V1 (24.12.2026): die Grenze am Hausanschluss fuer das, was die App ueber evcc einschaltet ----------------
LAST_QUELLE = 'Hausanschluss'


class _Hausanschluss(object):
    """Beigabe fuer EvccRahmen und EvccWaerme; die Regel und die Abstimmung mit den anderen Lasten stehen in basis/anschluss.py"""
    ablage, anschluss_scharf, anschluss_anlage, _last_st = None, False, None, None   # die ersten beiden setzt schleife, _last_st lesen()

    def _last_lage(self):
        """-> {max_kw, netz_w, akku_w} aus dem Zustand von evcc oder None (keine Grenze, oder dieser Treiber stellt nicht). Wirft nie."""
        try:
            if not (self.anschluss_scharf and self.ablage and isinstance(self._last_st, dict) and os.path.exists(os.path.join(self.ablage, rahmen.MARKER))) \
                    or rahmen.nicht_scharf_holen(os.path.basename(self.ablage), None, self.anschluss_anlage) is not None:
                return None
            from basis import anschluss
            a = self.anschluss_anlage
            if a is None:
                from basis import anlage as a
            max_kw = anschluss.last_grenze_kw(a)
            if max_kw is None:
                return None
            st = self._last_st
            n = st['grid'].get('power') if isinstance(st.get('grid'), dict) else st.get('gridPower')
            b = st['battery'].get('power') if isinstance(st.get('battery'), dict) else st.get('batteryPower')   # > 0 Entladung
            return {'max_kw': max_kw, 'netz_w': n if _zahl(n) else None, 'akku_w': max(0.0, -b) if _zahl(b) and anschluss.grenze_kw(a) is not None else 0.0}
        except Exception:   # noqa: BLE001 -- ein unlesbarer Standort haelt nichts an
            return None

    def _last_urteil(self, A, rang, w, fest=False):
        from basis import anschluss
        return anschluss.last_urteil(os.path.dirname(self.ablage), os.path.basename(self.ablage), rang, self.uhr(), A['max_kw'], A['netz_w'], w is not None, w or 0.0, True, fest, A['akku_w'])

    def _last_start(self, w):
        from basis import anschluss
        anschluss.last_start(os.path.dirname(self.ablage), os.path.basename(self.ablage), self.uhr(), w)

    def _lp_w(self, nr):
        """was der Ladepunkt gerade zieht, in W, oder None"""
        w = (dict(enumerate(self._last_st.get('loadpoints') or [], 1)).get(int(nr)) or {}).get('chargePower')
        return float(w) if _zahl(w) else None

    def _lp_nenn_w(self, nr):
        """was ein Auto dort hoechstens zieht: Strom mal Phasen (evcc: 0 = schaltet selbst um)"""
        lp = dict(enumerate(self._last_st.get('loadpoints') or [], 1)).get(int(nr)) or {}
        a = next((float(lp[k]) for k in ('effectiveMaxCurrent', 'maxCurrent') if _zahl(lp.get(k)) and lp[k] > 0), 16.0)
        p = next((int(lp[k]) for k in ('phasesConfigured', 'phasesActive') if _zahl(lp.get(k)) and 1 <= lp[k] <= 3), 3)
        return a * p * 230.0


# ---------------- EVCC_RAHMEN_V1 (Nutzer 19.12.2026 15:14: Rahmen-Modell -- evcc laedt die Autos, die App gibt den Rahmen) ----------------
RAHMEN_FASSUNG = 'EVCC_RAHMEN_V1'
RAHMEN_WOERTER = ('frei', 'rahmen')
RAHMEN_MAX_W = 12000      # Deckel der Reserve, die die App zur Reserve des Menschen legt (faellt die App aus, bleibt hoechstens so viel stehen)
RAHMEN_TOL_W = 100        # kleinere Aenderungen der Reserve werden nicht geschrieben (evcc speichert jeden neuen Wert)
RAHMEN_HAND_S = 900       # Hand-Pause, im eigenen Zustand
RAHMEN_FELDER = (('residual', 'residualPower', '/api/residualpower/'), ('prio', 'prioritySoc', '/api/prioritysoc/'))
RAHMEN_WAECHTER_PFLICHT = True   # RAHMEN_WAECHTER_V1 (Thread B, nach Paket 23): im Lauf hebt der Treiber den Rahmen nur, solange <ordner>/waechter.json frisch ist
# UND rahmen RAHMEN_WAECHTER_V1 traegt (die Integration nimmt dann bei App-Ausfall unsere Werte in evcc auf die des Menschen zurueck); sonst wie frei.
# Rueckweg: sed -i 's/^RAHMEN_WAECHTER_PFLICHT = True/RAHMEN_WAECHTER_PFLICHT = False/' basis/treiber_evcc.py (dann bleibt bei App-Ausfall unsere Reserve stehen)
RAHMEN_WAECHTER_FASSUNG = 'RAHMEN_WAECHTER_V1'
RAHMEN_LUECKE_S = 300.0   # RAHMEN_LUECKE_V1: wie WAERME_LUECKE_S
RAHMEN_APP = True   # RAHMEN_APP_V1 (Thread B, nach Paket 24): der Rahmen laeuft im Minutenlauf der App (--einmal ohne Beenden, Rueckzug wie die Waerme), der
# Stellweg-Test schreibt einen Bericht (STELLWEG_TEST_V1, steller eigen) und pausiert den scharfen Treiber ueber test.json (--erneuern). Rueckweg:
# sed -i 's/^RAHMEN_APP = True/RAHMEN_APP = False/' basis/treiber_evcc.py (dann beendet --einmal den Rahmen wie vorher, der Test ohne Bericht)


# ---------------- PREISGRENZE_V1 (24.12.2026, doku BAU_2026-12-104 Stufe 4): je Ladepunkt die Preisgrenze von evcc (smartCostLimit), aus der gemeinsamen Rechnung (Zusatz preisgrenzen) ----------------
# evcc laedt das Auto im Modus Smart mit voller Leistung, solange sein Strompreis die Grenze nicht uebersteigt, hoechstens bis zum Ladelimit. Der Plan sagt je Ladepunkt laden | nicht | egal;
# geschrieben wird nur, wenn evcc JETZT etwas anderes taete, und nie weniger als die Grenze des Menschen. evcc kennt kein Ablaufen: der Waechter in Home Assistant nimmt die Grenze zurueck,
# wenn die App ausfaellt (PREIS_WAECHTER_V1 in waechter.json; ohne diese Meldung setzt der Treiber keine).
PREISGRENZE = True   # Rueckweg: sed -i 's/^PREISGRENZE = True/PREISGRENZE = False/' basis/treiber_evcc.py (dann nimmt er nur noch zurueck, was er gesetzt hat)
PREIS_WAECHTER_FASSUNG = 'PREIS_WAECHTER_V1'
PREIS_TOL = 5e-5          # EUR je kWh; gesendet werden vier Stellen
PREIS_MAX_EUR = 2.0
PREIS_HAND_S = 6 * 3600.0   # aendert jemand die Grenze einer Wallbox von Hand, laesst die App diese eine so lange in Ruhe (Reserve, Vorfahrt und die anderen Wallboxen laufen weiter)
PREIS_HALTEN_S = 1800.0    # so lange nach der letzten Rechnung bleibt die Grenze stehen, wenn eine ausfaellt: sonst ein neuer Wert hin und einer zurueck
PREIS_WEG_S = 24 * 3600.0   # so lange wartet unser Eintrag auf einen Ladepunkt, den evcc nicht mehr nennt; danach gilt er als entfernt
PREIS_NR = re.compile(r'[1-9][0-9]?')
# FAHRPLAN_V1 (27.12.2026, doku BAU_2026-12-113): Zusatz fahrplaene -- die Ladeplaene der Autos in evcc nach Fahrtagen aussetzen und ergaenzen (Regeln: basis/fahrplan.py). Ohne diesen Zusatz
# stellt der Treiber alles zurueck; aussetzen darf er nur, wenn der Waechter in Home Assistant es zuruecknehmen kann (plan PLAN_WAECHTER_V1 in waechter.json).
FAHRPLAN = True   # Rueckweg: sed -i 's/^FAHRPLAN = True/FAHRPLAN = False/' basis/treiber_evcc.py (dann nimmt er nur noch zurueck, was er gestellt hat)
PLAN_WAECHTER_FASSUNG = 'PLAN_WAECHTER_V1'


def _pg_gleich(a, b):
    return a is b or (_zahl(a) and _zahl(b) and abs(a - b) <= PREIS_TOL)


def preis_lage(state):
    """-> ({'1': Grenze | None, ...}, evccs Strompreis jetzt | None, {'1': Titel}). Ladepunkte ohne das Feld (andere Fassung) fehlen. Rechnet evcc in Gramm CO2, gilt auch die
    Grenze in Gramm: dann kein Preis. Rein."""
    L, T = {}, {}
    for k, lp in enumerate(state.get('loadpoints') or []):
        if isinstance(lp, dict) and 'smartCostLimit' in lp and (lp['smartCostLimit'] is None or _zahl(lp['smartCostLimit'])):
            L[str(k + 1)] = None if lp['smartCostLimit'] is None else float(lp['smartCostLimit'])
            T[str(k + 1)] = str(lp.get('title') or '')
    t = state.get('tariffGrid')
    return L, float(t) if state.get('smartCostAvailable') is True and state.get('smartCostType') != 'co2' and _zahl(t) else None, T


def _pg_text(v, mensch):
    """unsere Werte mit vier Stellen, den des Menschen so genau, wie er war"""
    t = repr(float(v))
    return t if v == mensch and 'e' not in t else '%.4f' % v


def _pg_unser(p, v):
    """steht dort ein Wert von uns (gesetzt oder gesendet)?"""
    return 'wir' in p and _pg_gleich(v, p['wir']) or p.get('gesendet') is not None and _pg_gleich(v, p['gesendet'][0])


def preis_zuordnen(z, L, T, jetzt=0.0):
    """evcc zaehlt die Ladepunkte nur durch: kommt einer dazu oder aendert sich die Reihenfolge, gehoert unser Eintrag zu einer anderen Nummer. Gesucht wird nach dem Titel und danach, wo
    unser Wert steht; haengt der Wert an der Nummer und nur die Titel wandern, bleibt auch der Eintrag dort. Ein Ladepunkt, den es gerade nicht gibt, wartet hoechstens PREIS_WEG_S in
    z['preis_weg'], bis er wiederkommt. Die Ruhe nach einem Handgriff (preis_hand) wandert mit dem Titel. Rein."""
    P = z.get('preis') if isinstance(z.get('preis'), dict) else {}
    weg = z.get('preis_weg') if isinstance(z.get('preis_weg'), dict) else {}
    H = z.get('preis_hand') if isinstance(z.get('preis_hand'), dict) else {}
    if not L or not (P or weg or H):
        return
    dort = lambda ti: [n for n in sorted(T, key=int) if ti and T[n] == ti]
    offen = [(nr, P[nr]) for nr in sorted(P, key=int)] + [(None, p) for p in weg.values() if jetzt - p.get('weg_seit', jetzt) <= PREIS_WEG_S]
    neu = {}

    def nimm(e, n):
        neu[n] = dict({k: v for k, v in e[1].items() if k != 'weg_seit'}, **({'titel': T[n]} if T.get(n) else {}))
        offen.remove(e)
    for ti in {e[1].get('titel') for e in offen}:   # mehrere mit gleichem Titel: stehen unsere Werte in derselben Reihenfolge da, gehoeren sie so zusammen
        Es = [e for e in offen if e[1].get('titel') == ti]
        S = [n for n in dort(ti) if any(_pg_unser(e[1], L[n]) for e in Es)]
        if len(S) == len(Es) and all(_pg_unser(e[1], L[n]) for e, n in zip(Es, S)):
            for e, n in zip(Es, S):
                nimm(e, n)
    for e in list(offen):   # derselbe Titel, unser Wert, dieselbe Nummer
        if e[0] in dort(e[1].get('titel')) and e[0] not in neu and _pg_unser(e[1], L[e[0]]):
            nimm(e, e[0])
    for e in list(offen):   # derselbe Titel, unser Wert, einzige andere Nummer
        S = [n for n in dort(e[1].get('titel')) if n not in neu and _pg_unser(e[1], L[n])]
        if len(S) == 1:
            nimm(e, S[0])
    for e in list(offen):   # der Titel ist ein anderer, aber unser Wert steht noch an der Nummer; oder kein Titel
        if e[0] is not None and e[0] not in neu and (not e[1].get('titel') or e[0] in L and _pg_unser(e[1], L[e[0]])):
            nimm(e, e[0])
    for e in list(offen):   # der Titel ist da, unser Wert nirgends: ein Handgriff, das klaert preis_abgleich
        S = [n for n in dort(e[1].get('titel')) if n not in neu]
        if S and e[0] is None:
            offen.remove(e)
        elif S:
            nimm(e, e[0] if e[0] in S else S[0])
    warten = {}
    for nr, p in offen:
        k = p.get('titel') or nr
        while k in warten:
            k += '+'
        warten[k] = dict(p, weg_seit=min(p.get('weg_seit', jetzt), jetzt))
    hand = {}
    for nr, h in H.items():
        S = dort(h.get('titel')) if isinstance(h, dict) else []
        hand[S[0] if len(S) == 1 else nr] = h
    for k, v in (('preis', neu), ('preis_weg', warten), ('preis_hand', hand)):
        if v:
            z[k] = v
        else:
            z.pop(k, None)


def preis_abgleich(z, L, luecke, jetzt=0.0):
    """z['preis'] = {Nummer: {mensch, wir, seit[, gesendet, gesendet_seit]}} gegen evcc -> Text der Hand oder None. Steht dort weder unser Wert noch der gesendete, fuehrt der Mensch: unser
    Eintrag faellt weg, und dieser Ladepunkt hat PREIS_HAND_S lang Ruhe (z['preis_hand']). Nach einer Laufluecke war es der Waechter."""
    P = z.get('preis') if isinstance(z.get('preis'), dict) else {}
    hand = {}
    for nr in list(P):
        p = P[nr]
        if nr not in L:
            continue   # evcc startet noch
        g, gs = p.pop('gesendet', None), p.pop('gesendet_seit', None)
        if g is not None and _pg_gleich(L[nr], g[0]):   # die Antwort ging verloren: es steht
            p.update(wir=g[0], seit=gs)
        if _pg_gleich(L[nr], p.get('mensch')):
            if 'wir' in p and not _pg_gleich(p['wir'], L[nr]) and not luecke:
                hand[nr] = p.get('titel')
            del P[nr]
        elif not ('wir' in p and _pg_gleich(L[nr], p['wir'])):
            hand[nr] = p.get('titel')
            del P[nr]
    if P:
        z['preis'] = P
    else:
        z.pop('preis', None)
    H = {n: h for n, h in (z.get('preis_hand') if isinstance(z.get('preis_hand'), dict) else {}).items() if isinstance(h, dict) and _zahl(h.get('bis')) and 0 < h['bis'] - jetzt <= PREIS_HAND_S}
    H.update((n, {'bis': jetzt + PREIS_HAND_S, 'titel': ti}) for n, ti in hand.items())
    if H:
        z['preis_hand'] = H
    else:
        z.pop('preis_hand', None)
    return 'Preisgrenze am Ladepunkt %s von Hand ge\u00e4ndert' % ', '.join(sorted(hand)) if hand else None


def preis_ziele(z, L, tarif, W):
    """-> {Nummer: neue Grenze | None}: nur was sich aendern muss. W = Zusatz preisgrenzen ({} = alles zurueck auf den Menschen). Rein."""
    P, o = z.get('preis') or {}, {}
    for nr, ist in L.items():
        p, e = P.get(nr), W.get(nr)
        mensch = p.get('mensch') if p else ist
        ziel = ist
        if not isinstance(e, dict) or tarif is None:
            ziel = mensch
        else:
            tut = ist is not None and tarif <= ist + 1e-9
            wort = e.get('wort') if e.get('wort') != 'laden' or _zahl(e.get('eur')) and abs(e['eur']) <= PREIS_MAX_EUR else 'nicht'
            if wort == 'laden' and not tut and nr not in (z.get('preis_hand') or {}):
                ziel = max(round(float(e['eur']), 4), mensch if mensch is not None else -PREIS_MAX_EUR)
            elif wort == 'nicht':   # PREIS_ZURUECK_V1: unsere geht auch dann gleich zurueck, wenn evcc mit ihr gerade nicht laedt: sonst steht sie stundenlang dort, und faellt der Preis, laedt evcc bis zum naechsten Takt
                ziel = mensch
        if not _pg_gleich(ziel, ist):
            o[nr] = ziel
    return o


def _wir_setzen(z, neu, jetzt):
    """RAHMEN_WAECHTER_V1: z['wir'] = neu; wir_seit = Zeitpunkt unseres Setzens (neu bei jedem anderen Wert) -- der Lauf, den der Waechter einmal
    zuruecknimmt (ein spaeter gleicher Wert des Menschen ist ein neuer Lauf nur, wenn wir ihn setzen)."""
    alt = z.get('wir')
    if not isinstance(neu, dict):
        z['wir'] = None
        z.pop('wir_seit', None)
        return
    if not (isinstance(alt, dict) and _rahmen_gleich(alt, neu) and _zahl(z.get('wir_seit'))):
        z['wir_seit'] = round(float(jetzt), 3)
    z['wir'] = neu


def _antwort(txt):
    """ANTWORT_ALT_V1 (24.12.2026): was evcc auf ein Schreiben antwortet -> der neue Wert. Bis 0.206 steckt er in {"result": ...}, seit 0.207 steht er allein da
    (server/http_site_handler.go, jsonResult). Vorher galt an einem aelteren evcc jedes Schreiben als misslungen, obwohl es stand."""
    j = json.loads(txt)
    return j['result'] if isinstance(j, dict) and set(j) == {'result'} else j


def _zahl(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and x == x


def _zahl_oder(x, sonst):
    return float(x) if _zahl(x) else sonst


def rahmen_lage(state):
    """-> {residual, prio} aus /api/state; wirft, wenn ein Feld fehlt (evcc startet, andere Fassung)"""
    if not isinstance(state, dict):
        raise RuntimeError('evcc /api/state ist kein Objekt')
    out = {}
    for k, feld, _p in RAHMEN_FELDER:
        if not _zahl(state.get(feld)):
            raise RuntimeError('evcc meldet %s nicht (%r)' % (feld, state.get(feld)))
        out[k] = float(state[feld])
    return out


def _rahmen_gleich(a, b):
    return isinstance(a, dict) and isinstance(b, dict) and abs(a.get('residual', 0) - b.get('residual', 0)) <= 1.0 and abs(a.get('prio', 0) - b.get('prio', 0)) <= 1.0   # ZP-Nr. 11: wir senden gerundet


class EvccRahmen(_Hausanschluss):
    """EVCC_RAHMEN_V1: der Stellweg evcc_rahmen. evcc behaelt Wallboxen, Lademodus, Ziele und Plaene; der Treiber setzt nur
    residualPower = Reserve des Menschen + reserve_w der Absicht (gedeckelt) und prioritySoc = max(Wert des Menschen, prioritaet_soc der Absicht).
    Er senkt nie unter die Werte des Menschen. Aendert jemand die Werte in evcc, ist das Hand: neue Werte des Menschen, Pause RAHMEN_HAND_S.
    frei und Beenden: zurueck auf die Werte des Menschen."""
    treiber = 'eigen'

    def __init__(self, basis_url, http=None, uhr=None, schlaf=None, mono=None):
        if not isinstance(basis_url, str) or not _URL.match(basis_url.rstrip('/')):
            raise ValueError('evcc-Adresse muss http://host[:port] sein (ohne Pfad, ohne Zugangsdaten)')
        self.url = basis_url.rstrip('/')
        self.sperre_name = 'evcc_rahmen_' + evcc_kennung(self.url)   # ADRESSE_RAUS_V1: nie die Adresse im Dateinamen
        self.http = http or http_std
        self.uhr = uhr or time.time
        self.mono = mono or time.monotonic
        self.schlaf = schlaf or time.sleep
        self._ende = None
        self._ziel = {}
        self.takt_s = TAKT_S
        self.ablage = None   # RAHMEN_WAECHTER_V1: <ordner>/<stellweg> (setzt schleife) -- daneben waechter.json
        self._pflicht_grund = None
        self._preis = ({}, None, {})   # PREISGRENZE_V1
        self._pziel = {}
        self.schatten = False   # setzt schleife je Lauf: dieser Lauf stellt nichts
        self._fz, self._fziel, self.auftrag = {}, {}, None   # FAHRPLAN_V1: Autos in evcc, was sich aendern muss, <verteiler>/fahrplan.json (setzt schleife)
        self._vor, self._vor_w = {}, 0.0   # ANSCHLUSS_RAHMEN_V1: {Ladepunkt: volle Ladeleistung}, dazu was schon laedt

    def speichern(self):
        """vom Rahmen ersetzt"""

    def zeitgrenze(self, s):
        self._ende = None if s is None else self.mono() + s

    def _rest(self):
        if self._ende is None:
            return HTTP_TIMEOUT_S
        r = self._ende - self.mono()
        if r <= 0:
            raise TimeoutError('Gesamt-Zeitgrenze des Laufs erreicht')
        return min(HTTP_TIMEOUT_S, r)

    def _state(self):
        c, txt = self.http('GET', self.url + '/api/state', self._rest())
        if c != 200:
            raise RuntimeError('evcc /api/state HTTP %s' % c)
        j = json.loads(txt)
        return j.get('result', j) if isinstance(j, dict) else {}

    def faehigkeiten(self):
        return {'woerter': list(RAHMEN_WOERTER), 'zusaetze': ['reserve_w', 'prioritaet_soc', 'preisgrenzen', 'fahrplaene'], 'auskunft': [],
                'nicht_verfuegbar': ['Lademodus', 'Ladeziel', 'bufferSoc']}

    def pruefe(self, wort, zusatz):
        if wort not in RAHMEN_WOERTER:
            return 'Wort %s: nur %s' % (wort, ', '.join(RAHMEN_WOERTER))
        z = zusatz or {}
        if wort == 'rahmen':
            if not _zahl(z.get('reserve_w')) or z['reserve_w'] < 0:
                return 'Zusatz reserve_w: Zahl >= 0'
            if 'prioritaet_soc' in z and (not _zahl(z['prioritaet_soc']) or not 0 <= z['prioritaet_soc'] <= 100):
                return 'Zusatz prioritaet_soc: 0..100'
            pg = z.get('preisgrenzen', {})   # PREISGRENZE_V1
            if not isinstance(pg, dict) or not all(PREIS_NR.fullmatch(str(k)) and isinstance(e, dict) and e.get('wort') in ('laden', 'nicht', 'egal')
                                                   and (e['wort'] != 'laden' or _zahl(e.get('eur'))) for k, e in pg.items()):
                return 'Zusatz preisgrenzen: je Ladepunkt laden (mit eur), nicht oder egal'
            if not isinstance(z.get('fahrplaene', False), bool):   # FAHRPLAN_V1
                return 'Zusatz fahrplaene: ja oder nein'
        return None

    def lesen(self, zustand):
        self._ist = None   # STOPP_ZURUECK_V1: bleibt leer, solange ein Schalt-Test laeuft
        if RAHMEN_APP and ERNEUERN_EVCC and self.ablage:   # RAHMEN_APP_V1: waehrend des Stellweg-Tests stellt der Treiber nichts (wie die Waerme)
            from basis import treiber_entity as te_
            gilt, text = te_.test_sperre(os.path.basename(self.ablage), self.ablage)
            if gilt:
                if isinstance(zustand.get('rahmen'), dict):   # Zweitpruefer 7: der Treiber lief (keine Laufluecke fuer RAHMEN_LUECKE_V1)
                    zustand['rahmen']['lauf_t'] = self.uhr()
                return {'ok': True, 'fehler': None, 'wort': None, 'roh': {'test': text}, 'zweiter': None, 'hand': None, 'frist_tot': None,
                        'stellbar': False, 'grund': text, 'hinweise': []}
        st = self._last_st = self._state()
        ist = rahmen_lage(st)
        spur_ = self._test_spur(ist) if RAHMEN_APP and ERNEUERN_EVCC and self.ablage else None   # RAHMEN_TEST_SPUR_V1
        self._buffer = float(st['bufferSoc']) if _zahl(st.get('bufferSoc')) else None   # PRIO_UNTER_BUFFER_V1
        if not isinstance(zustand.get('rahmen'), dict):
            zustand['rahmen'] = {}
        z = zustand['rahmen']
        hinweise, hand = [], None
        if spur_:   # RAHMEN_TEST_SPUR_V1: der Test starb mit gehobener Reserve -- der Wert ist unserer (keine Hand), der Mensch bleibt bzw. ist der Wert davor
            if not isinstance(z.get('mensch'), dict) or not isinstance(z.get('wir'), dict):
                z['mensch'] = dict(spur_['vorher'])
            _wir_setzen(z, dict(ist), self.uhr())
            hinweise.append('ein abgebrochener Stellweg-Test liess die Reserve gehoben -- der Treiber nimmt sie zurueck')
        g = z.pop('gesendet', None)
        gs_ = z.pop('gesendet_seit', None)
        if isinstance(g, dict) and _rahmen_gleich(ist, g):   # die Antwort auf unser Setzen ging verloren: es steht, also ist es unseres
            _wir_setzen(z, g, gs_ if _zahl(gs_) else self.uhr())
        lt_ = z.get('lauf_t')   # RAHMEN_LUECKE_V1 (Zweitpruefer 3): lief der Treiber so lange nicht, war die Ruecknahme der Waechter, kein Mensch
        luecke = _zahl(lt_) and self.uhr() - float(lt_) > RAHMEN_LUECKE_S
        z['lauf_t'] = self.uhr()
        if isinstance(z.get('wir'), dict) and not _rahmen_gleich(ist, z['wir']) and luecke and isinstance(z.get('mensch'), dict) and all(
                _rahmen_gleich({k_: ist[k_]}, {k_: z['mensch'].get(k_)}) or _rahmen_gleich({k_: ist[k_]}, {k_: z['wir'].get(k_)}) for k_, _f, _p in RAHMEN_FELDER):
            _wir_setzen(z, None if _rahmen_gleich(ist, z['mensch']) else dict(ist), self.uhr())   # der Waechter stellte zurueck: keine Hand, keine Pause
            hinweise.append('Rahmen nach einer Laufluecke auf den Werten des Menschen (Waechter in Home Assistant)')
        if isinstance(z.get('wir'), dict) and not _rahmen_gleich(ist, z['wir']):
            hand = 'evcc steht auf Reserve %.0f W / Vorfahrt %.0f %%, wir hatten %.0f W / %.0f %% gestellt' % (
                ist['residual'], ist['prio'], z['wir'].get('residual', 0), z['wir'].get('prio', 0))
            # RAHMEN_HAND_FELD_V1: nur das Feld, das der Mensch geaendert hat, wird sein neuer Wert; ein Feld, das noch auf unserem Wert steht,
            # bleibt unseres (frei/beenden setzen es auf seinen alten Wert zurueck, statt unsere Vorfahrt fuer immer stehen zu lassen)
            m_ = dict(z.get('mensch') or {}); w_ = z['wir']
            for k_, _f, _p in RAHMEN_FELDER:
                if not _rahmen_gleich({k_: ist[k_]}, {k_: w_.get(k_)}) or not _zahl(m_.get(k_)):
                    m_[k_] = ist[k_]
            z['mensch'] = m_
            _wir_setzen(z, None if _rahmen_gleich(ist, m_) else dict(ist), self.uhr())
            z['hand_bis'] = self.uhr() + RAHMEN_HAND_S
        if not isinstance(z.get('wir'), dict):
            z['mensch'] = dict(ist)   # solange wir nichts gestellt haben, sind es die Werte des Menschen
        self._preis = preis_lage(st)   # PREISGRENZE_V1
        preis_zuordnen(z, self._preis[0], self._preis[2], self.uhr())
        hp_ = preis_abgleich(z, self._preis[0], luecke, self.uhr())
        if hp_:
            hinweise.append('%s: die App laesst diese Wallbox %.0f h in Ruhe' % (hp_, PREIS_HAND_S / 3600.0))
        self._fz = fahrplan.fahrzeuge(st)   # FAHRPLAN_V1
        if isinstance(z.get('plaene'), dict) and fahrplan.abgleich(self._fz, z['plaene'], self._jetzt(), fahrplan.ort(), luecke):
            hinweise.append('Ladeplan in evcc von Hand geaendert: er gilt, bis seine Zeit vorbei ist')
        zweiter = fremd_wiederholt(z, self.uhr, bool(hand))   # FREMD_WIEDERHOLT_V1
        if optimierer_stellt(st):
            zweiter = 'evcc-Optimierer an (optimizer/optimizerAutomatic)'
        self._ist = dict(ist)
        return {'ok': True, 'fehler': None, 'wort': None, 'roh': ist, 'zweiter': zweiter, 'hand': hand, 'frist_tot': None,
                'stellbar': True, 'grund': None, 'hinweise': hinweise}

    def _ziele(self, soll, ist, zustand):
        z = zustand['rahmen']
        m = z.get('mensch') or {}
        roh = ist.get('roh') or {}
        if not _zahl(m.get('residual')) or not _zahl(m.get('prio')):
            return {}
        self._pflicht_grund = None
        if soll.get('wort') == 'rahmen' and RAHMEN_WAECHTER_PFLICHT and self.ablage and type(self) is EvccRahmen:   # RAHMEN_WAECHTER_V1
            ok_w, self._pflicht_grund = rahmen_waechter_frisch(os.path.dirname(self.ablage), self.uhr())
            if not ok_w:
                soll = dict(soll, wort='frei')   # ohne Waechter in HA kein Rahmen ueber den des Menschen
        if self._pflicht_grund:
            z['ohne_waechter'] = self._pflicht_grund   # sichtbar im Zustand des Treibers
        else:
            z.pop('ohne_waechter', None)
        if soll.get('wort') == 'rahmen':
            if (z.get('hand_bis') or 0) > self.uhr():
                return {}
            zs = dict((soll.get('stellweg_zusatz') or {}), **(soll.get('zusatz') or {}))
            r = max(0.0, min(float(zs.get('reserve_w') or 0), RAHMEN_MAX_W))
            p = zs.get('prioritaet_soc')
            ziel = {'residual': m['residual'] + r, 'prio': max(m['prio'], float(p)) if _zahl(p) else m['prio']}
            b_ = getattr(self, '_buffer', None)   # PRIO_UNTER_BUFFER_V1: evcc lehnt prioritySoc > bufferSoc ab (core/site_api.go SetPrioritySoc, 0.321.1)
            if _zahl(b_) and b_ > 0 and ziel['prio'] > b_:
                ziel['prio'] = max(m['prio'], float(b_))
        elif isinstance(z.get('wir'), dict):
            ziel = dict(m)   # frei: zurueck auf die Werte des Menschen
        else:
            return {}
        w = {}
        if abs(ziel['residual'] - roh.get('residual', 0)) >= RAHMEN_TOL_W or (ziel['residual'] == m['residual'] and abs(ziel['residual'] - roh.get('residual', 0)) >= 0.5):
            w['residual'] = ziel['residual']
        if abs(ziel['prio'] - roh.get('prio', 0)) >= 0.5:
            w['prio'] = ziel['prio']
        return w

    def soll_anpassen(self, soll, ist, zustand):
        """ANSCHLUSS_RAHMEN_V1: das Laden, das unsere Preisgrenze ausloest, weicht wie jede andere Last der Grenze am Hausanschluss: zieht das Haus zu viel, geht sie zurueck auf die des
        Menschen; eine neue wartet, bis die volle Ladeleistung hineinpasst (evcc laedt darauf hin immer voll). Was der Mensch oder evcc selbst laedt, bleibt."""
        self._vor = {}
        A = self._last_lage() if PREISGRENZE and type(self) is EvccRahmen else None
        L, tarif, _T = self._preis
        if A is None or tarif is None:
            return soll, None
        from basis import anschluss
        z = zustand.get('rahmen') or {}
        P = z.get('preis') or {}
        LP = dict((str(k), lp) for k, lp in enumerate(self._last_st.get('loadpoints') or [], 1) if isinstance(lp, dict))
        tut = lambda g: g is not None and tarif <= g + 1e-9
        fuehrt = lambda nr: (LP.get(nr) or {}).get('mode') not in ('now', 'off') and (LP.get(nr) or {}).get('planActive') is not True
        w = sum(self._lp_w(nr) or 0.0 for nr, p in P.items() if nr in L and fuehrt(nr) and tut(L[nr]) and not tut(p.get('mensch')))
        u = self._last_urteil(A, anschluss.RANG_VORLADEN, w if w > 100.0 else None)
        W = dict((soll.get('stellweg_zusatz') or {}), **(soll.get('zusatz') or {})).get('preisgrenzen') or {}
        if soll.get('wort') != 'rahmen':
            return soll, None
        text = None
        if u['ab']:
            weg = set(nr for nr in P if not tut(P[nr].get('mensch'))) | set(nr for nr, e in W.items() if e.get('wort') == 'laden')
            if weg:
                text, W = u['text'], dict(W, **dict((nr, {'wort': 'nicht'}) for nr in weg))
        else:
            neu = sorted((nr for nr, v in preis_ziele(z, L, tarif, W).items() if (W.get(nr) or {}).get('wort') == 'laden' and tut(v) and fuehrt(nr) and LP[nr].get('connected')), key=lambda nr: (-W[nr]['eur'], int(nr)))
            b_ = self._last_st['battery'].get('power') if isinstance(self._last_st.get('battery'), dict) else self._last_st.get('batteryPower')
            halt = max(0.0, float(b_)) if self._last_st.get('batteryDischargeControl') is True and _zahl(b_) and w <= 100.0 else 0.0   # laedt ein Auto schnell, gibt der Hausakku nichts mehr ab: das kommt am Zaehler dazu
            dazu = lambda: halt + sum(max(0.0, self._lp_nenn_w(nr) - (self._lp_w(nr) or 0.0)) for nr in neu)   # was es schon mit der Sonne laedt, zeigt der Zaehler
            while neu and anschluss.last_passt(u, dazu()):
                text = anschluss.last_passt(u, dazu())
                W = dict(W, **{neu.pop(): {'wort': 'nicht'}})
            self._vor, self._vor_w = dict((nr, self._lp_nenn_w(nr)) for nr in neu), w   # als Last zaehlt es erst, wenn evcc die Grenze hat (_preise_schreiben)
        return (soll, None) if text is None else (dict(soll, zusatz=dict(soll.get('zusatz') or {}, preisgrenzen=W)), text)

    def _preis_ziele(self, soll, zustand):
        """PREISGRENZE_V1: ohne Waechter, der sie zuruecknimmt, ohne Zeile rahmen oder ausgeschaltet: zurueck auf die Grenze des Menschen"""
        z = zustand['rahmen']
        z.pop('ohne_preis_waechter', None)
        W = {}
        if soll.get('wort') == 'rahmen' and PREISGRENZE and type(self) is EvccRahmen:
            zs_ = dict((soll.get('stellweg_zusatz') or {}), **(soll.get('zusatz') or {}))
            W = zs_.get('preisgrenzen') or {}
            if W:
                z['preis_t'] = round(float(self.uhr()), 3)
            halten = not W and bool(z.get('preis')) and _zahl(z.get('preis_t')) and 0 <= self.uhr() - z['preis_t'] <= PREIS_HALTEN_S
            if (W or halten) and RAHMEN_WAECHTER_PFLICHT and self.ablage:
                ok_w, g_ = rahmen_waechter_frisch(os.path.dirname(self.ablage), self.uhr(), preis=True)
                if not ok_w:
                    W, halten = {}, False
                    z['ohne_preis_waechter'] = g_
            if halten:
                return {}
        return preis_ziele(z, self._preis[0], self._preis[1], W)

    def _jetzt(self):
        return rahmen._dt.datetime.fromtimestamp(self.uhr()).astimezone()

    def _plan_ziele(self, soll, zustand):
        """FAHRPLAN_V1: was an den Ladeplaenen zu tun ist. Ohne Zeile rahmen, ohne Zusatz, ausgeschaltet oder ohne Waechter: alles zurueck. Was ausgesetzt werden soll, wird zuerst angesagt."""
        z, t = zustand['rahmen'], self._jetzt()
        z.pop('ohne_plan_waechter', None)
        W = {}
        if soll.get('wort') == 'rahmen' and FAHRPLAN and type(self) is EvccRahmen:
            a_ = fahrplan.lesen(self.auftrag) if dict((soll.get('stellweg_zusatz') or {}), **(soll.get('zusatz') or {})).get('fahrplaene') is True and self.auftrag else {}
            W = fahrplan.tage(a_, t) if fahrplan.anpassen(a_) else {}
            if W:   # KEIN_AUTO_V1: spaeter als anderes Geraet angekreuzt -> wie ohne Signal, Ausgesetztes geht zurueck
                kein = fahrplan.kein_auto(os.path.dirname(self.auftrag))
                W = {k: x for k, x in W.items() if k not in kein}
        if not W and not z.get('plaene'):
            return {}
        w_t = self.uhr()
        if W and RAHMEN_WAECHTER_PFLICHT and self.ablage:
            ok_w, g_ = rahmen_waechter_frisch(os.path.dirname(self.ablage), self.uhr(), plan=True)
            w_t = waechter_stand(os.path.dirname(self.ablage)) if ok_w else None
            if not ok_w:
                W, z['ohne_plan_waechter'] = {}, g_
        elif W:
            w_t = float('inf')   # Tests ohne Ablage
        Z = z.setdefault('plaene', {})
        D = fahrplan.ziele(self._fz, W, Z, t, fahrplan.ort())
        if self.schatten:   # ohne Schalten auch nichts ansagen: der Waechter in Home Assistant hielte sonst einen von Hand ausgeschalteten Plan fuer unseren
            if fahrplan.unangesagt(Z):
                self.speichern()
            Z = copy.deepcopy(Z)
            fahrplan.ansagen(self._fz, D, Z, t, fahrplan.ort())
            if not z['plaene']:
                z.pop('plaene')
            return fahrplan.reif(D, Z, float('inf'))
        if fahrplan.ansagen(self._fz, D, Z, t, fahrplan.ort()):
            self.speichern()
        D = fahrplan.reif(D, Z, w_t)
        if not Z:
            z.pop('plaene', None)
        return D

    def _plaene_schreiben(self, soll, ist, zustand):
        if self.schatten:   # gerade erst umgeschaltet: nichts davon ist angesagt
            return {'ok': False, 'gesendet': False, 'text': '', 'fehler': 'Ladeplaene erst im naechsten Lauf'}
        z = zustand.setdefault('rahmen', {})
        Z, nr = z.setdefault('plaene', {}), dict((k, i) for i, k in enumerate(sorted(self._fz), 1))

        def http(m, u, b):
            return self.http(m, u, self._rest()) if b is None else self.http(m, u, self._rest(), b)
        gut, fehler = [], []
        for k, feld, vor, wert, f in fahrplan.schreiben(self._fziel, Z, http, self._state, self.speichern, self.url):
            (fehler if f else gut).append('Ladeplan Auto %d: %s' % (nr[k], f or 'angepasst'))   # nie der Name und nie, ob gefahren wird: das hier landet im Protokoll
            self.gestellt.append({'ziel': 'Auto %d' % nr[k], 'feld': 'ladeplan', 'vorher': None, 'gesetzt': 'angepasst', 'fehler': f})
        if not Z:
            z.pop('plaene', None)
        self.speichern()
        return {'ok': not fehler, 'gesendet': bool(gut), 'text': ', '.join(gut), 'fehler': ' . '.join(fehler) or None}

    def abweichung(self, soll, ist, zustand):
        self._ziel = self._ziele(soll, ist, zustand)
        self._pziel = self._preis_ziele(soll, zustand)
        self._fziel = self._plan_ziele(soll, zustand)
        self._roh = dict(ist.get('roh') or {})
        return bool(self._ziel or self._pziel or self._fziel)

    def schreiben(self, soll, ist, zustand):
        """erst Reserve und Vorfahrt, dann die Preisgrenzen, dann die Ladeplaene; jeder Teil steht fuer sich"""
        self.gestellt = []   # STELLJOURNAL_V1
        R_ = [f(soll, ist, zustand) for f, z_ in ((self._werte_schreiben, self._ziel), (self._preise_schreiben, self._pziel), (self._plaene_schreiben, self._fziel)) if z_]
        return {'ok': all(r['ok'] for r in R_), 'gesendet': any(r['gesendet'] for r in R_), 'text': ', '.join(r['text'] for r in R_ if r['text']), 'fehler': ' . '.join(r['fehler'] for r in R_ if r['fehler']) or None}

    def _preise_schreiben(self, soll, ist, zustand):
        """PREISGRENZE_V1: je Ladepunkt ein POST (Grenze) oder DELETE (keine Grenze); vor dem Senden steht im Zustand, was kommt"""
        z = zustand.setdefault('rahmen', {})
        gut, fehler = [], []
        for nr, v in sorted(self._pziel.items()):
            P = z.setdefault('preis', {})
            p = P.setdefault(nr, dict({'mensch': self._preis[0].get(nr)}, **({'titel': self._preis[2][nr]} if self._preis[2].get(nr) else {})))
            p.update(gesendet=[v], gesendet_seit=round(float(self.uhr()), 3))
            self.speichern()
            try:
                if v is not None and not (_zahl(v) and abs(v) <= PREIS_MAX_EUR) and not _pg_gleich(v, p['mensch']):
                    raise ValueError('%r nicht sendbar' % (v,))
                pf = '%s/api/loadpoints/%s/smartcostlimit' % (self.url, nr)
                c, txt = self.http('DELETE', pf, self._rest()) if v is None else self.http('POST', '%s/%s' % (pf, _pg_text(v, p['mensch'])), self._rest())
                if c != 200 or not _pg_gleich(_antwort(txt), v):
                    raise RuntimeError('HTTP %s, Antwort %s' % (c, txt[:60]))
                seit = p.pop('gesendet_seit')
                p.pop('gesendet')
                if _pg_gleich(v, p['mensch']):
                    del P[nr]
                else:
                    p.update(wir=v, seit=seit)
                if v is not None and nr in self._vor:
                    self._vor_w += self._vor.pop(nr)
                    self._last_start(self._vor_w)
                gut.append('Preisgrenze %s->%s' % (nr, 'keine' if v is None else '%.4f' % v))
                f_ = None
            except Exception as e:
                f_ = rahmen.fehler_text(e, 80)
                fehler.append('Preisgrenze %s: %s' % (nr, f_))
            ct = lambda x: 'keine' if x is None else round(100.0 * x, 1)
            self.gestellt.append({'ziel': 'Ladepunkt %s' % nr, 'feld': 'preisgrenze', 'vorher': ct(self._preis[0].get(nr)), 'gesetzt': ct(v), 'fehler': f_})
        if not z.get('preis'):
            z.pop('preis', None)
        self.speichern()
        return {'ok': not fehler, 'gesendet': bool(gut), 'text': ', '.join(gut), 'fehler': ' . '.join(fehler) or None}

    def loslassen(self, zustand, pause=False):
        """PREISGRENZE_V1: der Treiber stellt gerade nicht (Hand an der Reserve, zweiter Schreiber) -- unsere Preisgrenzen bleiben solange nicht stehen. STOPP_ZURUECK_V1: ausser in der kurzen
        Pause nach einem Handgriff auch unsere Reserve und Vorfahrt nicht. Ruft basis/treiber.py. -> None (nichts von uns) | Ergebnis"""
        self._vor = {}
        z, ist = zustand.get('rahmen') or {}, getattr(self, '_ist', None)
        self._ziel, self._pziel = {}, preis_ziele(z, self._preis[0], self._preis[1], {}) if z.get('preis') else {}
        self._fziel = self._plan_ziele({'wort': 'frei'}, zustand) if z.get('plaene') else {}   # FAHRPLAN_V1
        if STOPP_ZURUECK and not pause and ist is not None and isinstance(z.get('wir'), dict):
            self._ziel, self._roh = self._ziele({'wort': 'frei'}, {'roh': ist}, zustand), ist
        return self.schreiben({'wort': 'frei'}, {}, zustand) if self._ziel or self._pziel or self._fziel else None

    def _werte_schreiben(self, soll, ist, zustand):
        z = zustand.setdefault('rahmen', {})
        neu = dict(getattr(self, '_roh', {}) or {}, **self._ziel)
        z['gesendet'] = neu
        z['gesendet_seit'] = round(float(self.uhr()), 3)   # RAHMEN_WAECHTER_V1: verliert sich die Antwort, ist das der Lauf
        self.speichern()
        gesendet, fehler, ok_ = [], [], {}
        for k, _feld, pfad in RAHMEN_FELDER:
            if k not in self._ziel:
                continue
            v = self._ziel[k]
            if not _zahl(v) or (k == 'prio' and not 0 <= v <= 100) or (k == 'residual' and not -50000 <= v <= RAHMEN_MAX_W + 50000):
                fehler.append('%s %r nicht sendbar' % (k, v)); continue
            try:
                c, txt = self.http('POST', '%s%s%s' % (self.url, pfad, ('%d' % round(v)) if k == 'prio' else ('%.0f' % v)), self._rest())
                if c != 200 or not _zahl(_antwort(txt)) or abs(float(_antwort(txt)) - round(v)) >= 0.5:
                    raise RuntimeError('HTTP %s, Antwort %s' % (c, txt[:60]))
                gesendet.append('%s->%.0f' % (k, v))
                ok_[k] = float(round(v))
                f_ = None
            except Exception as e:
                f_ = rahmen.fehler_text(e, 80)
                fehler.append('%s: %s' % (k, f_))
            self.gestellt.append({'ziel': _feld, 'feld': k, 'vorher': (getattr(self, '_roh', None) or {}).get(k), 'gesetzt': float(round(v)), 'fehler': f_})
        if not fehler:
            z.pop('gesendet', None)
            z.pop('gesendet_seit', None)
            _wir_setzen(z, None if _rahmen_gleich(neu, z.get('mensch')) else neu, self.uhr())
        elif ok_:   # ZP-Nr. 1: Teil-Erfolg -- was jetzt steht, ist unseres (sonst hielte der naechste Lauf unsere Reserve fuer die des Menschen)
            teil = dict(getattr(self, '_roh', {}) or {}, **ok_)
            _wir_setzen(z, None if _rahmen_gleich(teil, z.get('mensch')) else teil, self.uhr())
        self.speichern()
        return {'ok': not fehler, 'gesendet': bool(gesendet), 'text': ', '.join(gesendet), 'fehler': ' . '.join(fehler) or None}

    def zuruecklesen(self, soll, zustand):
        t0 = self.mono()
        while True:
            st = self._state()
            ist, L_ = rahmen_lage(st), preis_lage(st)[0]
            falsch = ['%s steht auf %.0f statt %.0f' % (k, ist[k], v) for k, v in sorted(self._ziel.items()) if abs(ist[k] - round(v)) >= 0.5]
            falsch += ['Preisgrenze %s steht auf %s statt %s' % (nr, L_.get(nr), v) for nr, v in sorted(self._pziel.items()) if not _pg_gleich(L_.get(nr), v)]
            falsch += fahrplan.falsch(fahrplan.fahrzeuge(st), self._fziel)   # FAHRPLAN_V1
            if not falsch:
                return {'ok': True, 'hinweise': []}
            if self.mono() - t0 >= LP_NACHLAUF_S:
                return {'ok': False, 'fehler': 'nicht uebernommen: ' + '; '.join(falsch)}
            self.schlaf(0.5)

    def _test_spur(self, ist):
        """RAHMEN_TEST_SPUR_V1: test.json (Sperre abgelaufen) mit gesendet/vorher eines Tests, der zwischen Heben und Zuruecksetzen starb -> {'vorher'},
        wenn evcc noch auf dem gehobenen Wert steht, sonst None; test.json ist danach weg. Wirft nie."""
        tj_ = os.path.join(self.ablage, 'test.json')
        try:
            if os.path.islink(tj_) or not os.path.exists(tj_):
                return None
            with open(tj_, encoding='utf-8') as f:
                t_ = json.loads(f.read(4096))
        except (OSError, ValueError):
            return None
        if not (isinstance(t_, dict) and t_.get('fassung') == 'STELLWEG_TEST_V1' and isinstance(t_.get('gesendet'), dict)):
            return None
        _test_json_weg(tj_)
        v_ = t_.get('vorher')
        if not (isinstance(v_, dict) and _zahl(v_.get('residual')) and _zahl(v_.get('prio'))):
            return None
        return {'vorher': {'residual': float(v_['residual']), 'prio': float(v_['prio'])}} if _rahmen_gleich(ist, t_['gesendet']) else None

    def beenden(self, zustand):
        """der Rueckzug raeumt auch im Lauf ohne Schalten am echten Merkzettel auf, nicht an der Kopie aus _plan_ziele"""
        alt, self.schatten = self.schatten, False
        try:
            return self._beenden(zustand)
        finally:
            self.schatten = alt

    def _beenden(self, zustand):
        """geordnetes Ende: haben WIR gestellt, zurueck auf die Werte des Menschen"""
        if RAHMEN_APP and ERNEUERN_EVCC and self.ablage:   # Zweitpruefer 3: waehrend des Stellweg-Tests auch kein Rueckzug -- der Test setzt selbst zurueck
            from basis import treiber_entity as te_
            gilt, text = te_.test_sperre(os.path.basename(self.ablage), self.ablage)
            if gilt:
                return {'ok': True, 'gesendet': False, 'text': 'Stellweg-Test laeuft -- Rueckzug im naechsten Lauf (%s)' % text}
        z = zustand.get('rahmen') if isinstance(zustand.get('rahmen'), dict) else {}
        if isinstance(z.get('gesendet'), dict) or (RAHMEN_APP and ERNEUERN_EVCC and self.ablage and os.path.lexists(os.path.join(self.ablage, 'test.json'))):
            # ZP-Nr. 7: Antwort verloren -- erst lesen (erkennt unseren Wert); RAHMEN_TEST_SPUR_V1: ebenso die Spur eines abgebrochenen Tests
            self.lesen(zustand)
            z = zustand.get('rahmen') or {}
        if (not isinstance(z.get('wir'), dict) or not isinstance(z.get('mensch'), dict)) and not z.get('preis') and not z.get('preis_weg') and not z.get('plaene'):
            return {'ok': True, 'gesendet': False, 'text': 'nichts von uns gestellt'}
        st = self._state()
        ist = {'roh': rahmen_lage(st)}
        self._preis = preis_lage(st)   # PREISGRENZE_V1
        preis_zuordnen(z, self._preis[0], self._preis[2], self.uhr())
        preis_abgleich(z, self._preis[0], False, self.uhr())
        self._pziel = self._preis_ziele({'wort': 'frei'}, zustand)
        self._fz = fahrplan.fahrzeuge(st)   # FAHRPLAN_V1
        fahrplan.abgleich(self._fz, z.get('plaene') or {}, self._jetzt(), fahrplan.ort())
        self._fziel = self._plan_ziele({'wort': 'frei'}, zustand)
        self._ziel = self._ziele({'wort': 'frei'}, ist, zustand)
        self._roh = ist['roh']
        if not self._ziel and not self._pziel and not self._fziel:
            _wir_setzen(z, None, self.uhr())
            w = {'ok': True, 'gesendet': False, 'text': 'steht schon auf den Werten des Menschen'}
        else:
            w = self.schreiben({'wort': 'frei'}, ist, zustand)
        if w['ok'] and (z.get('preis') or z.get('preis_weg')):   # evcc startet noch und nennt den Ladepunkt nicht: im naechsten Lauf noch einmal
            w = dict(w, ok=False, fehler='evcc nennt Ladepunkt %s nicht, die Preisgrenze ist noch nicht zurueckgenommen' % ', '.join(sorted(dict(z.get('preis') or {}, **(z.get('preis_weg') or {})))))
        if w['ok'] and z.get('plaene') and fahrplan.offen(z['plaene'], self.uhr()):
            w = dict(w, ok=False, fehler='evcc nennt ein Auto nicht, sein Ladeplan ist noch nicht wieder eingeschaltet')
        elif w['ok'] and z.get('plaene') is not None:   # ein einmaliger Plan vergeht von selbst; der ausgesetzte eines Autos, das evcc nicht mehr nennt, bleibt gemerkt
            z['plaene'] = {k: x for k, x in z['plaene'].items() if fahrplan.offen({k: x})}
            if not z['plaene']:
                z.pop('plaene')
            self.speichern()
        return w


class _KeinTest(Exception):   # RAHMEN_APP_V1: die Sperre liess sich nicht setzen -- kein Test, kein Bericht
    pass


def _anzeige(zeige):   # SCHALT_TEST_V1: ohne Anzeige eine stumme
    if zeige is not None:
        return zeige
    return _schalt_test().Anzeige(stumm=True)


def _anzeige_probe():   # SCHALT_TEST_V1 (Selbsttest): (Anzeige, Funktion -> Schritte am Ende)
    sa_, z_ = _schalt_test(), []
    return sa_.Anzeige(aus=z_.append, um=lambda: '2026-12-22T08:00:00+01:00'), lambda phase: sa_.abschluss(sa_.lesen('\n'.join(z_)), phase)


def _schalt_test():   # SCHALT_TEST_V1
    try:
        from basis import schalt_anzeige as t_
    except ImportError:   # als Skript gestartet (basis/ liegt im Suchpfad)
        import schalt_anzeige as t_
    return t_


def _test_journal(sw):   # STELLJOURNAL_V1: der Motor nennt den Ordner (ES_STELLT); am Rechner und im Selbsttest ohne: stumm
    o_ = os.environ.get('ES_STELLT')
    try:
        if o_:
            from basis import stelljournal as sj
            return rahmen.journal_zeilen(sj.Journal(o_), os.environ.get('ES_STELLT_NAME') or sw, test=True)
    except Exception:   # noqa: BLE001
        pass
    return lambda L, gelesen: None


def rahmen_stellweg_test(url, ausfuehren=False, http=None, schlaf=None, bericht=None, sperre_ordner=None, jetzt=None, stellweg='evcc_rahmen', zeige=None):
    """EVCC_RAHMEN_V1 Stellweg-Test: lesen, (nur mit ausfuehren) die Reserve um 100 W anheben, zuruecklesen, den alten Wert zuruecksetzen
    (immer, auch nach einem Fehler oder SIGTERM), zuruecklesen. Nur ohne evcc-Optimierer. RAHMEN_APP_V1: sperre_ordner -> test.json (der scharfe Treiber
    pausiert, ERNEUERN_WARTE_S gewartet); bericht = Ordner: <stempel>_<stellweg>_bericht.json (STELLWEG_TEST_V1, steller eigen; nur nach einem ausgefuehrten
    Test). -> {'ok', 'schritte', 'grund', 'bericht'}. Wirft nie."""
    s = []
    jr_ = _test_journal(stellweg or 'evcc_rahmen')
    a_ = _anzeige(zeige)   # SCHALT_TEST_V1: je Schritt eine Zeile fuer die Oberflaeche
    a_.plan([('lesen', 'Heutige Werte lesen')] + ([('pause', 'Steuerung des Rahmens anhalten')] if sperre_ordner and RAHMEN_APP else [])
            + [('heben', 'Reserve kurz um 100 W anheben und nachlesen'), ('zurueck', 'Zur\u00fcck auf den alten Wert und nachlesen'), ('bericht', 'Ergebnis speichern')])
    a_.los('lesen')
    schlaf = schlaf or time.sleep
    try:
        g = EvccRahmen(url, http=http, schlaf=schlaf)
    except Exception as ex:
        a_.scheitert('Die Ladesteuerung (evcc) ist nicht erreichbar')
        return {'ok': False, 'schritte': s, 'grund': rahmen.fehler_text(ex, 120), 'bericht': None}
    try:
        st = g._state()
        ist = rahmen_lage(st)
        s.append('gelesen: Reserve %.0f W, Vorfahrt %.0f %%' % (ist['residual'], ist['prio']))
        if optimierer_stellt(st):
            a_.scheitert('Die Ladesteuerung (evcc) plant selbst (Optimierer an) \u2013 dort erst ausschalten')
            return {'ok': False, 'schritte': s, 'grund': 'evcc-Optimierer an -- erst in evcc ausschalten', 'bericht': None}
        if not ausfuehren:
            return {'ok': None, 'schritte': s + ['nur gelesen (ohne --ausfuehren)'], 'grund': None, 'bericht': None}
        a_.fertig('lesen', True, 'Heutige Werte: Reserve %.0f W, Vorfahrt f\u00fcr den Hausakku bis %.0f %%' % (ist['residual'], ist['prio']))
    except Exception as ex:
        a_.scheitert('Die Ladesteuerung (evcc) antwortet nicht')
        return {'ok': False, 'schritte': s, 'grund': rahmen.fehler_text(ex, 120), 'bericht': None}
    tj = None
    alt_ = {}

    def _halt(_s, _f):   # wie WAERME_TEST: SIGTERM/SIGINT in der Wartezeit oder zwischen Heben und Zuruecksetzen -> finally setzt zurueck, test.json weg
        raise KeyboardInterrupt('Signal %s' % _s)
    for sg_ in (signal.SIGTERM, signal.SIGINT):   # RAHMEN_TEST_SIGNAL_V1 (Zweitpruefer 4): vor der Sperre, damit ein Signal in der Wartezeit sie nicht liegen laesst
        try:
            alt_[sg_] = signal.signal(sg_, _halt)
        except ValueError:   # nicht im Hauptfaden (Pruefung)
            pass
    z = {'rahmen': {'mensch': dict(ist), 'wir': None}}
    gestellt, ergebnis, sich = False, None, None
    try:
        if sperre_ordner and RAHMEN_APP:   # RAHMEN_APP_V1: der scharfe Treiber pausiert, bevor wir stellen; danach frisch gelesen
            a_.los('pause', 'Steuerung des Rahmens anhalten (dauert %d s)' % ERNEUERN_WARTE_S)
            try:
                os.makedirs(sperre_ordner, exist_ok=True)
                tj = os.path.join(sperre_ordner, 'test.json')
                t0 = jetzt() if jetzt else rahmen.jetzt()
                bis_ = rahmen.iso(t0 + rahmen._dt.timedelta(seconds=ERNEUERN_SPERRE_S))
                _test_json(tj, {'fassung': 'STELLWEG_TEST_V1', 'stellweg': os.path.basename(sperre_ordner), 'bis': bis_})
                s.append('erneuern: Treiber pausiert (test.json), %d s gewartet' % ERNEUERN_WARTE_S)
                schlaf(ERNEUERN_WARTE_S)
                ist = rahmen_lage(g._state())
                z = {'rahmen': {'mensch': dict(ist), 'wir': None}}
                # RAHMEN_TEST_SPUR_V1 (Zweitpruefer 2, wie ERNEUERN_NOW_V1): stirbt der Test zwischen Heben und Zuruecksetzen, findet der Treiber nach
                # Ablauf der Sperre hier den gehobenen Wert -- er nimmt ihn als seinen (nicht als Hand) und der Plan bzw. frei nimmt ihn zurueck
                _test_json(tj, {'fassung': 'STELLWEG_TEST_V1', 'stellweg': os.path.basename(sperre_ordner), 'bis': bis_,
                                   'gesendet': {'residual': ist['residual'] + 100, 'prio': ist['prio']}, 'vorher': dict(ist)})
                a_.fertig('pause', True, 'Steuerung des Rahmens angehalten')
            except (KeyboardInterrupt, Exception) as ex:   # noqa: BLE001
                _test_json_weg(tj)
                tj = None
                raise _KeinTest(rahmen.fehler_text(ex, 120) if not isinstance(ex, KeyboardInterrupt) else 'abgebrochen (%s)' % ex)
        a_.los('heben', 'Reserve kurz auf %.0f W stellen' % (ist['residual'] + 100))
        g._ziel, g._roh = {'residual': ist['residual'] + 100}, dict(ist)
        if bericht:   # RUECKSTELL_V1: vor dem Heben -- stirbt der Test, nimmt die App es damit zurueck
            t_s = jetzt() if jetzt else rahmen.jetzt()
            sw_s = rahmen._sauber_name(stellweg or 'evcc_rahmen')
            sich_d = {'fassung': 'STELLWEG_TEST_V1', 'steller': 'evcc', 'art': 'rahmen', 'stellweg': sw_s, 'gesichert_am': rahmen.iso(t_s), 'vorher': dict(ist),
                      'gesendet': {'residual': ist['residual'] + 100, 'prio': ist['prio']}}
            os.makedirs(bericht, exist_ok=True)
            sich = os.path.join(bericht, '%s_%s_sicherung.json' % (t_s.strftime('%Y%m%d_%H%M%S'), sw_s))
            rahmen.atomar(sich, sich_d)
        gestellt = True
        w = g.schreiben({'wort': 'rahmen'}, {'roh': ist}, z)
        r = g.zuruecklesen({}, z) if w.get('ok') else {'ok': False, 'fehler': w.get('fehler')}
        jr_(g.gestellt, r.get('ok'))
        s.append('Reserve +100 W: %s' % ('zurueckgelesen' if r.get('ok') else 'FEHLER ' + str(r.get('fehler'))))
        a_.fertig('heben', r.get('ok'), ('Reserve auf %.0f W gestellt und nachgelesen' if r.get('ok') else 'Reserve sollte auf %.0f W, der Wert kam nicht an') % (ist['residual'] + 100))
        if not r.get('ok'):
            ergebnis = r.get('fehler')
    except _KeinTest as ex:
        ergebnis = 'KEIN TEST: %s' % ex
    except (KeyboardInterrupt, Exception) as ex_r:   # RAHMEN_TEST_ABBRUCH_V1
        ergebnis = ('abgebrochen (%s)' % ex_r) if isinstance(ex_r, KeyboardInterrupt) else rahmen.fehler_text(ex_r, 120)
    finally:
        for sg_ in alt_:
            signal.signal(sg_, signal.SIG_IGN)
        if ergebnis:   # SCHALT_TEST_V1: abgebrochen mitten in einem Schritt
            a_.scheitert('Beim Anheben der Reserve abgebrochen' if gestellt else 'Die Steuerung lie\u00df sich nicht anhalten')
        if gestellt:
            a_.los('zurueck', 'Zur\u00fcck auf %.0f W' % ist['residual'])
            try:
                g._ziel, g._roh = {'residual': ist['residual']}, dict(ist, residual=ist['residual'] + 100)
                w = g.schreiben({'wort': 'frei'}, {}, z)
                r = g.zuruecklesen({}, z) if w.get('ok') else {'ok': False, 'fehler': w.get('fehler')}
                jr_(g.gestellt, r.get('ok'))
            except Exception as ex:
                r = {'ok': False, 'fehler': rahmen.fehler_text(ex, 120)}
            s.append('Reserve %.0f W zurueck: %s' % (ist['residual'], 'zurueckgelesen' if r.get('ok') else 'FEHLER ' + str(r.get('fehler'))))
            a_.fertig('zurueck', r.get('ok'), ('Zur\u00fcck auf %.0f W, nachgelesen' if r.get('ok') else 'Zur\u00fcckstellen gescheitert \u2013 bitte die Reserve dort von Hand auf %.0f W stellen') % ist['residual'])
            if not r.get('ok'):
                ergebnis = 'ZURUECKSETZEN GESCHEITERT (residualPower in evcc von Hand auf %.0f stellen): %s' % (ist['residual'], r.get('fehler'))
            elif sich:
                _erledigt(sich, sich_d, 'Test')
            if r.get('ok') and tj:
                _test_json_weg(tj)   # erst nach dem Zuruecksetzen -- der Treiber nimmt den Plan wieder auf; gescheitert: die Spur bleibt fuer den Treiber
        else:
            _test_json_weg(tj)
        for sg_, h_ in alt_.items():
            signal.signal(sg_, h_)
    if ergebnis and str(ergebnis).startswith('KEIN TEST'):
        return {'ok': False, 'schritte': s, 'grund': ergebnis, 'bericht': None}
    out = {'ok': ergebnis is None, 'schritte': s, 'grund': ergebnis, 'bericht': None}
    if bericht and RAHMEN_APP:
        a_.los('bericht')
        try:
            t = jetzt() if jetzt else rahmen.jetzt()
            sw_ = rahmen._sauber_name(stellweg or 'evcc_rahmen')
            os.makedirs(bericht, exist_ok=True)
            pf = os.path.join(bericht, '%s_%s_bericht.json' % (t.strftime('%Y%m%d_%H%M%S'), sw_))
            rahmen.atomar(pf, {'fassung': 'STELLWEG_TEST_V1', 'stellweg': sw_, 'steller': 'eigen', 'ergebnis': 'bestanden' if out['ok'] else 'gescheitert',
                               'geprueft_am': rahmen.iso(t), 'pruefer': RAHMEN_FASSUNG, 'schritte': s, 'grund': ergebnis})
            out['bericht'] = pf
            a_.fertig('bericht', True, 'Ergebnis gespeichert')
        except Exception as ex:   # noqa: BLE001
            a_.fertig('bericht', False, 'Ergebnis nicht gespeichert')
            out['grund'] = (ergebnis + ' . ' if ergebnis else '') + 'Bericht nicht geschrieben: %s' % rahmen.fehler_text(ex, 80)
            out['ok'] = False
    return out


ERNEUERN_EVCC = True   # ERNEUERN_EVCC_V1 (App-Paket nach 22, Thread B Rest 6): der Test des Waerme-Ladepunkts auch an einem SCHARFEN Stellweg (die App
                       # erneuert ihn selbst): test.json im Heim des Treibers (der Treiber stellt dann nichts, TEST_SPERRE wie treiber_entity), warten,
                       # nur wenn der Ladepunkt dann auf off steht testen, test.json weg. Rueckweg: sed -i 's/^ERNEUERN_EVCC = True/ERNEUERN_EVCC = False/' basis/treiber_evcc.py
ERNEUERN_SPERRE_S = 840.0   # bis in test.json (unter TEST_SPERRE_MAX_MIN 15 min, sonst ignoriert der Treiber sie)
ERNEUERN_WARTE_S = 90.0     # ein Lauf des Treibers (Takt 1 min + Zeitlimit 25 s) ist danach sicher vorbei bzw. hat die Sperre gesehen


def _test_json_weg(p):
    try:
        if p and os.path.lexists(p):
            os.remove(p)
    except OSError:
        pass


ECHT = True   # ECHT_TEST_V1 (24.12.2026): --echt laesst die Waermepumpe ihren Mindestlauf laufen und misst, dass der Akku wirklich laedt. Rueckweg: sed -i 's/^ECHT = True/ECHT = False/' basis/treiber_evcc.py
ECHT_ANLAUF_S = 900.0      # ein Verdichter laeuft nicht sofort an
ECHT_WP_AN_W = 200.0
ECHT_AKKU_W = 300.0
ECHT_AKKU_S = 120.0
ECHT_SPERRE_S = 300.0      # so oft wird test.json im langen Lauf verlaengert
OFFEN_LAUF = 'Die W\u00e4rmepumpe ist freigegeben worden. Ob sie wirklich lief, misst hier kein Sensor: Hast du es geh\u00f6rt oder gesehen, ist alles gut.'
OFFEN_AKKU = 'evcc hat den Befehl an den Hausakku gegeben. Er stand gerade still, darum war keine Wirkung zu messen.'


def _wp_strom(st, nr, rolle):
    """-> (Leistung der Waermepumpe in W, wirklich gemessen?): was evcc am Ladepunkt misst, sonst die Rolle wp.el_w. evcc zeigt auch ohne Zaehler 0 W."""
    try:
        w = st['loadpoints'][nr - 1].get('chargePower')
    except (KeyError, IndexError, TypeError, AttributeError):
        w = None
    w = float(w) if _zahl(w) else 0.0
    try:
        w2 = rolle() if rolle else None
    except Exception:   # noqa: BLE001
        w2 = None
    return max(w, w2 or 0.0), w > 0 or w2 is not None


def _rolle_wp_w():   # der Stromzaehler der Waermepumpe aus Home Assistant, wo er eingetragen ist. Wirft nie.
    try:
        from basis import anlage, norm, zugang
        from basis.ha import HA
        z = HA(*zugang.ha_zugang(), timeout=5).zustand(anlage.ent('wp.el_w'))
        return float(norm.umrechnen(float(z['state']), (z.get('attributes') or {}).get('unit_of_measurement') or 'W', 'W'))
    except Exception:   # noqa: BLE001
        return None


def waerme_stellweg_test(url, lp_nr=None, ausfuehren=False, bericht=None, http=None, schlaf=None, jetzt=None, sperre_ordner=None, zeige=None, echt=False, mono=None, rolle=None, home=None, trotz=False,
                         netz_nie=None, stellweg='sg_ready', netz_w=None):
    """WAERME_TEST_V1 (EVCC_WAERME_APP_V1) Stellweg-Test sg_ready mit Steller evcc: lesen (Waerme-Ladepunkt, Modus off, kein evcc-Optimierer), nur mit
    ausfuehren: now senden, zuruecklesen, off senden (IMMER, auch nach einem Fehler), zuruecklesen. bericht = Ordner: <stempel>_sg_ready_bericht.json
    (STELLWEG_TEST_V1, steller evcc; nur nach einem ausgefuehrten Test). -> {'ok', 'schritte', 'grund', 'bericht'}. Wirft nie."""
    s, grund, gestellt, nr, sich = [], None, False, None, None
    jr_ = _test_journal(os.path.basename(sperre_ordner) if sperre_ordner else 'sg_ready')
    a_ = _anzeige(zeige)   # SCHALT_TEST_V1
    a_.plan([('lesen', 'Heutigen Stand der W\u00e4rmepumpe lesen')] + ([('pause', 'Steuerung der W\u00e4rmepumpe anhalten')] if sperre_ordner and ERNEUERN_EVCC else [])
            + ([('an', 'Freigabe einschalten und nachlesen'), ('lauf', 'Warten, bis die W\u00e4rmepumpe wirklich l\u00e4uft'),
                ('halten', 'Laufen lassen (etwa %d Minuten)' % round(WAERME_MIN_LAUF_S / 60))] if echt and ECHT else [('an', 'Freigabe kurz einschalten und nachlesen')])
            + [('aus', 'Freigabe wieder ausschalten und nachlesen'), ('bericht', 'Ergebnis speichern')])
    a_.los('lesen')
    try:
        g = EvccWaerme(url, lp_nr=lp_nr, http=http, schlaf=schlaf)
    except Exception as ex:
        a_.scheitert('Die Ladesteuerung (evcc) ist nicht erreichbar')
        return {'ok': False, 'schritte': s, 'grund': rahmen.fehler_text(ex, 120), 'bericht': None}
    schlaf = schlaf or time.sleep

    def modus():
        return g._lp(g._state())[1].get('mode')

    def senden(m):
        try:
            c, txt = g.http('POST', '%s/api/loadpoints/%d/mode/%s' % (g.url, nr, m), g._rest())
        except Exception:   # STELLJOURNAL_V1: ohne Antwort weiss niemand, was jetzt gilt
            jr_([dict(zeile_, vorher=vor_[0], gesetzt=m, fehler='keine Antwort von evcc')], False)
            vor_[0] = None
            raise
        if c != 200 or _antwort(txt) != m:
            jr_([dict(zeile_, vorher=vor_[0], gesetzt=m, fehler='HTTP %s' % c)], False)
            raise RuntimeError('HTTP %s, Antwort %s' % (c, str(txt)[:60]))

    def folgt(m):
        ok = False
        for _ in range(4):
            schlaf(LESE_NACHLAUF_S / 3.0)
            if modus() == m:
                ok = True
                break
        jr_([dict(zeile_, vorher=vor_[0], gesetzt=m, fehler=None)], ok)   # STELLJOURNAL_V1
        vor_[0] = m
        return ok
    vor_, zeile_ = ['off'], {'ziel': 'Ladepunkt', 'feld': 'modus'}
    try:
        st = g._state()
        nr, lp = g._lp(st)
        zeile_['ziel'] = 'Ladepunkt %d' % nr
        s.append('gelesen: Waerme-Ladepunkt %d (%s), Modus %s' % (nr, str(lp.get('title') or '-')[:40], lp.get('mode')))
        if optimierer_stellt(st) or lp.get('optimizerControlled'):
            a_.scheitert('Die Ladesteuerung (evcc) plant selbst (Optimierer an) \u2013 dort erst ausschalten')
            return {'ok': False, 'schritte': s, 'grund': 'evcc-Optimierer an -- erst in evcc ausschalten', 'bericht': None}
        if lp.get('mode') != 'off':
            a_.scheitert('Die W\u00e4rmepumpe ist gerade freigegeben \u2013 der Test geht nur, wenn sie aus ist')
            return {'ok': False, 'schritte': s, 'grund': ('KEIN TEST: Ladepunkt steht auf %s (der Plan heizt gerade) -- n\u00e4chster Versuch sp\u00e4ter' if sperre_ordner and ERNEUERN_EVCC
                                                      else 'Ladepunkt steht auf %s -- erst in evcc auf Aus stellen, dann testen') % lp.get('mode'), 'bericht': None}
        if echt and ECHT and not trotz and (_netz_nie() if netz_nie is None else netz_nie) and not _sonne_reicht(st, netz_w or _rolle_netz_w):   # wie werkzeug/stellweg_test_ha.py _lage_wp
            a_.scheitert(NETZ_NIE_SATZ)
            return {'ok': False, 'schritte': s, 'grund': 'KEIN TEST: kein Netzstrom fuer die Waermepumpe, und die Sonne reicht gerade nicht', 'bericht': None, 'trotz': NETZ_NIE_TROTZ}
        if not ausfuehren:
            return {'ok': None, 'schritte': s + ['nur gelesen (ohne --ausfuehren)'], 'grund': None, 'bericht': None}
        a_.fertig('lesen', True, 'Heutiger Stand: Freigabe aus')
    except Exception as ex:
        a_.scheitert('Die Ladesteuerung (evcc) antwortet nicht')
        return {'ok': False, 'schritte': s, 'grund': rahmen.fehler_text(ex, 120), 'bericht': None}
    tj = None
    if sperre_ordner and ERNEUERN_EVCC:   # ERNEUERN_EVCC_V1: der scharfe Treiber pausiert, bevor wir stellen
        a_.los('pause', 'Steuerung der W\u00e4rmepumpe anhalten (dauert %d s)' % ERNEUERN_WARTE_S)
        try:
            os.makedirs(sperre_ordner, exist_ok=True)
            tj = os.path.join(sperre_ordner, 'test.json')
            t0 = jetzt() if jetzt else rahmen.jetzt()
            _test_json(tj, {'fassung': 'STELLWEG_TEST_V1', 'stellweg': os.path.basename(sperre_ordner), 'bis': rahmen.iso(t0 + rahmen._dt.timedelta(seconds=ERNEUERN_SPERRE_S))})
            s.append('erneuern: Treiber pausiert (test.json), %d s gewartet' % ERNEUERN_WARTE_S)
            schlaf(ERNEUERN_WARTE_S)
            m_ = modus()
            if m_ != 'off':
                _test_json_weg(tj)
                a_.scheitert('Der Plan hat die W\u00e4rmepumpe gerade freigegeben \u2013 n\u00e4chster Versuch sp\u00e4ter')
                return {'ok': False, 'schritte': s, 'grund': 'KEIN TEST: Ladepunkt steht auf %s (der Plan heizt gerade) -- n\u00e4chster Versuch sp\u00e4ter' % m_, 'bericht': None}
            a_.fertig('pause', True, 'Steuerung der W\u00e4rmepumpe angehalten')
        except Exception as ex:
            _test_json_weg(tj)
            a_.scheitert('Die Steuerung lie\u00df sich nicht anhalten')
            return {'ok': False, 'schritte': s, 'grund': 'KEIN TEST: %s' % rahmen.fehler_text(ex, 120), 'bericht': None}
    stopp_, offen_ = [], None
    halt_ = (lambda: _test_json(tj, {'fassung': 'STELLWEG_TEST_V1', 'stellweg': os.path.basename(sperre_ordner), 'gesendet': 'now',
                                     'bis': rahmen.iso((jetzt() if jetzt else rahmen.jetzt()) + rahmen._dt.timedelta(seconds=ERNEUERN_SPERRE_S))})) if tj else None

    def _halt(_s, _f):   # ZP 2: SIGTERM/SIGINT zwischen now und off -> finally stellt off
        stopp_.append(_s)
        raise KeyboardInterrupt('Signal %s' % _s)
    alt_ = {}
    for sg_ in (signal.SIGTERM, signal.SIGINT):
        try:
            alt_[sg_] = signal.signal(sg_, _halt)
        except ValueError:   # nicht im Hauptfaden (Pruefung)
            pass
    try:
        gestellt = True
        if halt_:   # ERNEUERN_NOW_V1: stirbt der Test zwischen now und off, nimmt der Treiber das now als seines (und der Plan nimmt es zurueck)
            halt_()
        a_.los('an')
        t0_ = (jetzt() if jetzt else rahmen.jetzt())
        if bericht:   # RUECKSTELL_V1: vor dem now -- stirbt der Test, nimmt die App es damit zurueck
            os.makedirs(bericht, exist_ok=True)
            sich = os.path.join(bericht, '%s_%s_sicherung.json' % (t0_.strftime('%Y%m%d_%H%M%S'), stellweg))
            sich_d = {'fassung': 'STELLWEG_TEST_V1', 'steller': 'evcc', 'stellweg': stellweg, 'ladepunkt': nr, 'gesichert_am': rahmen.iso(t0_),
                      'frueh': rahmen.iso(t0_ + rahmen._dt.timedelta(seconds=WAERME_MIN_LAUF_S)) if echt and ECHT else None}
            rahmen.atomar(sich, sich_d)
        senden('now')
        ok_ = folgt('now')
        s.append('now: %s' % ('zurueckgelesen' if ok_ else 'FEHLER: evcc zeigt nicht now'))
        a_.fertig('an', ok_, 'Freigabe eingeschaltet und nachgelesen' if ok_ else 'Freigabe eingeschaltet, sie kam nicht an')
        if not ok_:
            grund = 'evcc zeigt nach now nicht now'
        elif echt and ECHT:
            grund, offen_ = _waerme_laufen(g, nr, a_, s, schlaf, mono or time.monotonic, rolle or _rolle_wp_w, home,
                                           halt_)
    except (Exception, KeyboardInterrupt) as ex:
        if isinstance(ex, KeyboardInterrupt):
            stopp_.append(ex)
        grund = 'now: %s' % (('abgebrochen (%s)' % ex) if isinstance(ex, KeyboardInterrupt) else rahmen.fehler_text(ex, 120))
        a_.scheitert('Beim Einschalten der Freigabe abgebrochen')
    finally:
        if gestellt and grund and echt and ECHT and not stopp_ and 'laeuft nach der Freigabe nicht an' not in grund:   # RUECKSTELL_V1: erst der Mindestlauf, dann aus
            try:
                _mindestlauf(modus, t0_, jetzt or rahmen.jetzt, schlaf, a_, s, halt_)
            except (Exception, KeyboardInterrupt):
                pass   # ein Signal oder evcc weg: sofort weiter zum Ausschalten
        for sg_, h_ in alt_.items():   # das Zuruecksetzen laeuft ohne Unterbrechung durch ein zweites Signal
            signal.signal(sg_, signal.SIG_IGN)
        if gestellt:
            a_.los('aus')
            try:
                senden('off')
                ok_ = folgt('off')
            except Exception as ex:
                ok_, grund = False, 'ZURUECKSETZEN GESCHEITERT (Ladepunkt in evcc von Hand auf Aus): %s' % rahmen.fehler_text(ex, 120)
            s.append('off: %s' % ('zurueckgelesen' if ok_ else 'FEHLER'))
            a_.fertig('aus', ok_, 'Freigabe wieder aus, nachgelesen' if ok_ else 'Ausschalten gescheitert \u2013 bitte den Ladepunkt der W\u00e4rmepumpe von Hand auf Aus stellen')
        for sg_, h_ in alt_.items():
            signal.signal(sg_, h_)
        if gestellt and not ok_ and not (grund or '').startswith('ZURUECKSETZEN'):   # auch ohne Signale (nicht im Hauptfaden)
            grund = 'ZURUECKSETZEN GESCHEITERT (Ladepunkt in evcc von Hand auf Aus): evcc zeigt nicht off'
    if gestellt and ok_ and sich:
        _erledigt(sich, sich_d, 'Test')
    if not gestellt or ok_:   # RUECKSTELL_V1: steht evcc nicht auf off, bleibt die Datei -- die App versucht es weiter, danach nimmt der Treiber das now als seines
        _test_json_weg(tj)   # ERNEUERN_EVCC_V1: erst nach off -- der Treiber nimmt den Plan wieder auf
    r = {'ok': grund is None, 'schritte': s, 'grund': grund, 'bericht': None}
    if bericht:
        a_.los('bericht')
        try:
            t = jetzt() if jetzt else rahmen.jetzt()
            os.makedirs(bericht, exist_ok=True)
            pf = os.path.join(bericht, '%s_sg_ready_bericht.json' % t.strftime('%Y%m%d_%H%M%S'))
            rahmen.atomar(pf, {'fassung': 'STELLWEG_TEST_V1', 'stellweg': 'sg_ready', 'steller': 'evcc', 'ergebnis': 'bestanden' if r['ok'] else 'gescheitert',
                               'geprueft_am': rahmen.iso(t), 'pruefer': WAERME_FASSUNG, 'ladepunkt': nr, 'schritte': s, 'grund': grund,
                               **dict({'echt': True} if echt and ECHT and r['ok'] else {}, **({'nicht_geprueft': offen_} if offen_ else {}))})
            r['bericht'] = pf
            a_.fertig('bericht', True, 'Ergebnis gespeichert')
        except Exception as ex:
            a_.fertig('bericht', False, 'Ergebnis nicht gespeichert')
            r['ok'], r['grund'] = False, 'Bericht nicht geschrieben: %s' % rahmen.fehler_text(ex, 120)
    return r


NETZ_NIE_SATZ = 'In deinem Haus darf die W\u00e4rmepumpe keinen Netzstrom nehmen, und die Sonne reicht gerade nicht'
NETZ_NIE_TROTZ = 'Die W\u00e4rmepumpe l\u00e4uft f\u00fcr diesen einen Test auch mit Strom aus dem Netz oder dem Akku. Danach gilt die Regel sofort wieder.'


def _netz_nie():   # die feste Hausregel "kein Netzstrom fuer die Waermepumpe". Wirft nie.
    try:
        from basis import anlage
        return anlage.ziel('netz_fuer_wp') == 'nie'
    except Exception:   # noqa: BLE001
        return False


def _rolle_netz_w():   # Netzbezug aus Home Assistant (+ = Bezug) oder None. Wirft nie.
    try:
        from basis import anlage, norm, zugang
        from basis.ha import HA
        z = HA(*zugang.ha_zugang(), timeout=5).zustand(anlage.ent('netz.w'))
        return float(norm.umrechnen(float(z['state']), (z.get('attributes') or {}).get('unit_of_measurement') or 'W', 'W')) * anlage.faktor('netz.w')
    except Exception:   # noqa: BLE001
        return None


def _sonne_reicht(st, netz_w):   # wird gerade so viel eingespeist, wie eine Waermepumpe ungefaehr braucht? evcc zuerst, sonst Home Assistant; ohne Messung nein
    from basis import wp_ha
    w = (st.get('grid') or {}).get('power') if isinstance(st.get('grid'), dict) else st.get('gridPower')
    w = float(w) if _zahl(w) else netz_w()
    return w is not None and -w >= 0.8 * wp_ha.LEISTUNG_OHNE_ANGABE_W


def _mindestlauf(modus, seit, jetzt, schlaf, a_, s, halt=None):
    """RUECKSTELL_V1: der Test endet frueher -- der Verdichter laeuft trotzdem seine Mindestzeit. Nimmt jemand die Freigabe selbst zurueck, ist nichts abzuwarten."""
    letzt = None
    while True:
        rest = WAERME_MIN_LAUF_S - (jetzt() - seit).total_seconds()
        if rest <= 0:
            return
        try:
            if modus() != 'now':
                return
        except Exception:   # noqa: BLE001 -- evcc antwortet kurz nicht: der Verdichter laeuft trotzdem weiter
            pass
        m = int(-(-rest // 60))
        if m != letzt:
            letzt = m
            if halt:   # der Treiber haelt so lange still
                try:
                    halt()
                except OSError:
                    pass
            a_.los('aus', 'Ausschalten nach der Mindestlaufzeit (noch %d min)' % m)
            s.append('Mindestlauf: noch %d min' % m) if len(s) < 30 else None
        schlaf(min(10.0, max(1.0, rest)))


def _sag(z):   # Protokoll; eine volle Platte haelt das Zurueckstellen nicht auf
    try:
        print(z, flush=True)
    except OSError:
        pass


def _alter_s(d, t):
    try:
        return (t - rahmen.parse_iso(d['gesichert_am'])).total_seconds()
    except Exception:   # noqa: BLE001
        return None


def _erledigt(pfad, d, wer):
    try:
        if pfad:
            rahmen.atomar(pfad, dict(d, erledigt=wer))
    except OSError:
        pass   # dann stellt die App noch einmal zurueck: harmlos


def rahmen_zurueck(url, pfad, http=None, schlaf=None, jetzt=None, ausfuehren=False, ordner=None):
    """RUECKSTELL_V1: nimmt die um 100 W gehobene Reserve eines gestorbenen Rahmen-Tests zurueck. Rueckgabe wie waerme_zurueck. Am scharfen Rahmen macht das sein Treiber (RAHMEN_TEST_SPUR_V1)."""
    d, _g = rahmen.json_lesen(pfad)
    v, g_ = ((d.get(k) or {}) if isinstance(d, dict) else {} for k in ('vorher', 'gesendet'))
    if not (isinstance(d, dict) and d.get('art') == 'rahmen' and all(_zahl(x.get(k)) for x in (v, g_) for k in ('residual', 'prio'))):
        _sag('KEIN RUECKWEG: Sicherung unlesbar oder nicht von diesem Werkzeug')
        return 4
    alt_s = _alter_s(d, jetzt() if jetzt else rahmen.jetzt())
    if alt_s is None or alt_s > 86400:
        _sag('KEIN RUECKWEG: Sicherung nicht aus den letzten 24 h')
        return 4
    if ordner and os.path.exists(os.path.join(ordner, 'test.json')):
        _sag('ERGEBNIS OK: der Treiber nimmt den Wert selbst zurueck')
        _erledigt(pfad if ausfuehren else None, d, 'Treiber')
        return 0
    try:
        g = EvccRahmen(url, http=http, schlaf=schlaf)
        ist = rahmen_lage(g._state())
        _sag('RUECKWEG Reserve steht auf %.0f W, gesichert %.0f W' % (ist['residual'], v['residual']))
        if not ausfuehren:
            return 0
        if abs(ist['residual'] - g_['residual']) < RAHMEN_TOL_W / 2.0:   # die Reserve hat seitdem niemand anders gestellt (die Vorfahrt fasst der Test nicht an)
            g._ziel, g._roh = {'residual': float(v['residual'])}, dict(ist)
            z = {'rahmen': {'mensch': dict(v), 'wir': None}}
            w = g.schreiben({'wort': 'frei'}, {}, z)
            r = g.zuruecklesen({}, z) if w.get('ok') else w
            if not r.get('ok'):
                _sag('ERGEBNIS FEHLER: %s' % str(r.get('fehler'))[:120])
                return 2
        _erledigt(pfad, d, 'Rueckweg')
        _sag('ERGEBNIS OK')
        return 0
    except Exception as ex:   # noqa: BLE001
        _sag('ERGEBNIS FEHLER: %s' % rahmen.fehler_text(ex, 120))
        return 2


def waerme_zurueck(url, pfad, http=None, schlaf=None, jetzt=None, ausfuehren=False, ordner=None):
    """RUECKSTELL_V1: der Rueckweg in einem neuen Prozess (motor.py _tests_zurueck). -> 0 steht auf off, 2 nicht bestaetigt, 3 Mindestlauf noch nicht vorbei, 4 Sicherung
    unbrauchbar oder aelter als ein Tag (dann gilt ein now nicht mehr als unseres)"""
    d, _g = rahmen.json_lesen(pfad)
    t = jetzt() if jetzt else rahmen.jetzt()
    if not isinstance(d, dict) or d.get('steller') != 'evcc' or not isinstance(d.get('ladepunkt'), int):
        _sag('KEIN RUECKWEG: Sicherung unlesbar oder nicht von diesem Werkzeug')
        return 4
    alt_s = _alter_s(d, t)
    if alt_s is None or alt_s > 86400:
        _sag('KEIN RUECKWEG: Sicherung nicht aus den letzten 24 h')
        return 4
    if alt_s < -360:
        _sag('RUECKWEG WARTET: die Uhr des Rechners geht noch nach')
        return 3
    tj = os.path.join(ordner, 'test.json') if ordner else None
    try:
        x_ = rahmen.json_lesen(tj)[0] if tj and os.path.exists(tj) else None
        if x_ is None and ordner and os.path.exists(os.path.join(ordner, rahmen.MARKER)) and (((rahmen.json_lesen(os.path.join(ordner, 'zustand.json'))[0] or {}).get('waerme')) or {}).get('wir') == 'now':
            _sag('ERGEBNIS OK: der Treiber fuehrt die Freigabe schon als seine')
            if ausfuehren:
                _erledigt(pfad, d, 'Treiber')
            return 0
        if isinstance(x_, dict) and ausfuehren:   # solange der Rueckweg offen ist, haelt der Treiber still
            try:
                _test_json(tj, dict(x_, bis=rahmen.iso(t + rahmen._dt.timedelta(seconds=ERNEUERN_SPERRE_S))))
            except OSError:   # Platte voll: zurueckgestellt wird trotzdem
                pass
        if d.get('frueh') and 0 < (rahmen.parse_iso(d['frueh']) - t).total_seconds() <= WAERME_MIN_LAUF_S:
            _sag('RUECKWEG WARTET: Mindestlauf bis %s' % d['frueh'][11:16])
            return 3
        g = EvccWaerme(url, lp_nr=d['ladepunkt'], http=http, schlaf=schlaf)
        lies = lambda: g._lp(g._state())[1].get('mode')
        m = lies()
        _sag('RUECKWEG Ladepunkt %d steht auf %s' % (d['ladepunkt'], m))
        if not ausfuehren:
            return 0
        if m == 'now':   # etwas anderes hat seitdem jemand gestellt
            c, txt = g.http('POST', '%s/api/loadpoints/%d/mode/off' % (g.url, d['ladepunkt']), g._rest())
            for _ in range(4):
                if lies() == 'off':
                    break
                (schlaf or time.sleep)(LESE_NACHLAUF_S / 3.0)
            else:
                _sag('ERGEBNIS FEHLER: evcc zeigt nicht off (HTTP %s)' % c)
                return 2
        _erledigt(pfad, d, 'Rueckweg')
        if tj:
            _test_json_weg(tj)
        _sag('ERGEBNIS OK')
        return 0
    except Exception as ex:   # noqa: BLE001
        _sag('ERGEBNIS FEHLER: %s' % rahmen.fehler_text(ex, 120))
        return 2


def _waerme_laufen(g, nr, a_, s, schlaf, uhr, rolle, home, sperre):
    """ECHT_TEST_V1: der Waerme-Ladepunkt steht auf now -- zusehen, bis sie wirklich Strom nimmt, dann den Mindestlauf abwarten. -> (Grund | None, was offen bleibt | None)"""
    t0, gesperrt, an, misst, letzt = uhr(), uhr(), None, False, None
    a_.los('lauf')
    while True:
        schlaf(10.0)
        t = uhr()
        if sperre and t - gesperrt >= ECHT_SPERRE_S:
            sperre()
            gesperrt = t
        na = rahmen.sperre_lesen(home).get('not_aus')
        if na:
            a_.scheitert('Die Steuerung ist w\u00e4hrend des Tests angehalten worden')
            return 'Not-Aus -- %s' % na['grund'], None
        st = g._state()
        if g._lp(st)[1].get('mode') != 'now':
            a_.scheitert('Jemand hat die Freigabe w\u00e4hrend des Tests in evcc zur\u00fcckgenommen')
            return 'Ladepunkt nicht mehr auf now', None
        w, m = _wp_strom(st, nr, rolle)
        misst = misst or m
        if an is None and w > ECHT_WP_AN_W:
            an = t
            s.append('laeuft nach %.0f s mit %.0f W' % (t - t0, w))
            a_.fertig('lauf', True, 'Die W\u00e4rmepumpe l\u00e4uft wirklich (%d W)' % round(w))
            a_.los('halten')
        if an is None and t - t0 >= ECHT_ANLAUF_S:
            if misst:
                s.append('laeuft nicht an (%.0f W)' % w)
                a_.fertig('lauf', False, 'Freigegeben, aber die W\u00e4rmepumpe l\u00e4uft nicht an. Ist ihr Speicher schon warm, geht der Test sp\u00e4ter')
                return 'die Waermepumpe laeuft nach der Freigabe nicht an (%.0f W)' % w, None
            an = t0
            a_.fertig('lauf', None, 'Freigegeben. Ob sie l\u00e4uft, misst hier kein Sensor', offen=OFFEN_LAUF)
            a_.los('halten')
        if an is not None:
            rest = max(0, int(-(-(an + WAERME_MIN_LAUF_S - t) // 60)))
            if rest != letzt:
                letzt = rest
                a_.sieht('Laufen lassen (noch %d min)' % rest)
            if t - an >= WAERME_MIN_LAUF_S:
                a_.fertig('halten', True, 'Mindestens %d Minuten freigegeben' % round(WAERME_MIN_LAUF_S / 60))
                return None, None if misst else OFFEN_LAUF


AKKU_TEST = 'AKKU_TEST_V1'


def _test_json(pfad, obj):
    """test.json der Schalt-Tests: der Test laeuft in der App als root, der Treiber als Nutzer der Kette -- er muss sie lesen koennen, sonst pausiert er nicht."""
    rahmen.atomar(pfad, obj, 0o644)


def akku_stellweg_test(url, ausfuehren=False, bericht=None, http=None, schlaf=None, jetzt=None, sperre_ordner=None, stellweg='hausakku', zeige=None,
                       netzladen=None, ha=None, anlage_mod=None, uhr=None, mono=None, erneuern=True, home=None, echt=False):
    """AKKU_TEST_V1 (EVCC_NETZLADEN_V1) Schalt-Test des Hausakkus mit Steller evcc: lesen (steuerbar, kein zweiter Schreiber, kein fremder Modus), nur mit
    ausfuehren: halten senden und nachlesen; darf der Akku aus dem Netz laden (netzladen; Vorgabe der Baustein des Standorts) und kennt er in evcc das
    Laden, auch laden senden und nachlesen -- nur wenn keine Schutzregel dagegen spricht. Am Ende IMMER DELETE, auch nach einem Fehler; stirbt der Test,
    verfaellt der Modus in evcc nach 60 s von selbst. bericht = Ordner: <stempel>_<stellweg>_bericht.json (STELLWEG_TEST_V1, steller evcc; nur nach einem
    ausgefuehrten Test). -> {'ok', 'schritte', 'grund', 'bericht', 'laden'}. Wirft nie."""
    s, grund, gestellt, laden_, sperren_ = [], None, False, 'nicht erlaubt', None
    schlaf_, uhr_ = schlaf or time.sleep, mono or time.monotonic
    jr_ = _test_journal(stellweg)
    zeile_ = {'ziel': 'batteryMode', 'feld': 'batteriemodus'}
    if netzladen is None:
        try:
            if anlage_mod is None:
                from basis import anlage as anlage_mod
            netzladen = bool(anlage_mod.hat('netzladen'))
        except Exception:   # noqa: BLE001 -- Standort unlesbar: das Laden wird nicht probiert
            netzladen = False
    sperren = bool(sperre_ordner and ERNEUERN_EVCC)
    pause = sperren and erneuern
    a_ = _anzeige(zeige)   # SCHALT_TEST_V1
    a_.plan([('lesen', 'Heutigen Stand des Hausakkus lesen')] + ([('pause', 'Steuerung des Hausakkus anhalten')] if pause else [])
            + [('halten', 'Entladen kurz sperren und nachlesen')] + ([('sperren', 'Laden kurz sperren und nachlesen')] if NICHT_LADEN else []) + ([('laden', 'Kurz aus dem Netz laden und nachlesen')] if netzladen else [])
            + [('zurueck', 'Hausakku wieder an evcc \u00fcbergeben und nachlesen'), ('bericht', 'Ergebnis speichern')])
    a_.los('lesen')

    alt_ = {}

    def _halt(_s, _f):   # SIGTERM/SIGINT: test.json muss weg und ein gesetzter Modus zurueck
        raise KeyboardInterrupt('Signal %s' % _s)

    def signale_zurueck():
        for sg_, h_ in alt_.items():
            signal.signal(sg_, h_)
        alt_.clear()

    def aus(g_, text, ok=False):
        signale_zurueck()
        a_.scheitert(text)
        return {'ok': ok, 'schritte': s, 'grund': g_, 'bericht': None, 'laden': None}
    try:
        g = EvccGeraet(url, http=http, schlaf=schlaf, mono=mono, uhr=uhr, ha=ha, anlage_mod=anlage_mod)
        ist = g.lesen({})
    except Exception as ex:
        return aus(rahmen.fehler_text(ex, 120), 'Die Ladesteuerung (evcc) ist nicht erreichbar')
    if not ist.get('ok'):
        return aus(ist.get('fehler'), 'Die Ladesteuerung (evcc) ist nicht erreichbar')
    s.append('gelesen: Modi %s, Ladestand %s %%' % (', '.join(g._modes or []) or 'keine', g._lage.get('soc')))
    if not ist.get('stellbar') or not g.modus_fuer('halten'):
        return aus('evcc kann diesen Akku nicht steuern (%s)' % (ist.get('grund') or 'kein Halten in den Modi'), 'evcc kann diesen Akku nicht steuern')
    if ist.get('zweiter'):
        return aus('zweiter Schreiber: %s -- erst in evcc ausschalten' % ist['zweiter'], 'In evcc steuert schon etwas anderes den Hausakku \u2013 dort erst ausschalten')

    def fremd(z):
        return z.get('hand') if z.get('gesetzt') else None
    if fremd(ist) and not pause:
        return aus('KEIN TEST: %s -- n\u00e4chster Versuch sp\u00e4ter' % ist['hand'], 'Der Hausakku wird gerade von anderer Stelle gesteuert \u2013 n\u00e4chster Versuch sp\u00e4ter')
    if not ausfuehren:
        return {'ok': None, 'schritte': s + ['nur gelesen (ohne --ausfuehren)'], 'grund': None, 'bericht': None, 'laden': None}
    a_.fertig('lesen', True, 'evcc kann den Hausakku steuern')
    tj = None
    for sg_ in (signal.SIGTERM, signal.SIGINT):   # vor test.json: sonst bliebe der Treiber nach einem Abbruch in der Pause gesperrt
        try:
            alt_[sg_] = signal.signal(sg_, _halt)
        except ValueError:   # nicht im Hauptfaden (Pruefung)
            pass
    if pause:   # der scharfe Treiber pausiert; sein Modus verfaellt in evcc von selbst
        warten_ = int(max(ERNEUERN_WARTE_S, FRIST_S + 2 * g.intervall_s() + 15.0))   # ein Lauf, der gerade schreibt, braucht bis zu zwei Takte von evcc
        a_.los('pause', 'Steuerung des Hausakkus anhalten (dauert %d s)' % warten_)
        try:
            os.makedirs(sperre_ordner, exist_ok=True)
            tj = os.path.join(sperre_ordner, 'test.json')
            t0 = jetzt() if jetzt else rahmen.jetzt()
            _test_json(tj, {'fassung': 'STELLWEG_TEST_V1', 'stellweg': os.path.basename(sperre_ordner), 'bis': rahmen.iso(t0 + rahmen._dt.timedelta(seconds=ERNEUERN_SPERRE_S))})
            schlaf_(warten_)
            s.append('erneuern: Treiber pausiert (test.json), %d s gewartet' % warten_)
            ist = g.lesen({})
            if not ist.get('ok') or fremd(ist) or ist.get('zweiter'):
                _test_json_weg(tj)
                return aus('KEIN TEST: %s -- n\u00e4chster Versuch sp\u00e4ter' % (ist.get('fehler') or ist.get('zweiter') or ist.get('hand')),
                           'Der Hausakku wird gerade von anderer Stelle gesteuert \u2013 n\u00e4chster Versuch sp\u00e4ter')
            a_.fertig('pause', True, 'Steuerung des Hausakkus angehalten')
        except (Exception, KeyboardInterrupt) as ex:
            _test_json_weg(tj)
            return aus('KEIN TEST: %s' % (ex if isinstance(ex, KeyboardInterrupt) else rahmen.fehler_text(ex, 120)), 'Die Steuerung lie\u00df sich nicht anhalten')
    elif sperren:   # der erste Test: der Treiber stellt noch nichts, soll ihn aber nicht fuer eine fremde Hand halten
        tj = os.path.join(sperre_ordner, 'test.json')
        try:
            os.makedirs(sperre_ordner, exist_ok=True)
            _test_json(tj, {'fassung': 'STELLWEG_TEST_V1', 'stellweg': os.path.basename(sperre_ordner),
                            'bis': rahmen.iso((jetzt() if jetzt else rahmen.jetzt()) + rahmen._dt.timedelta(seconds=ERNEUERN_SPERRE_S))})
        except (Exception, KeyboardInterrupt) as ex:
            _test_json_weg(tj)
            return aus('KEIN TEST: %s' % (ex if isinstance(ex, KeyboardInterrupt) else rahmen.fehler_text(ex, 120)), 'Die Steuerung lie\u00df sich nicht anhalten')
    warte_s = 2 * g.intervall_s() + 15.0   # evcc uebernimmt den Modus im naechsten eigenen Takt
    vor_ = ['normal']

    def stelle(m):
        """POST m, bis batteryMode folgt (die 60-s-Frist wird dabei erneuert). -> True | False; wirft, wenn evcc ablehnt oder Not-Aus kommt"""
        t0, letzte = uhr_(), None
        ok = False
        while True:
            na_ = rahmen.sperre_lesen(home).get('not_aus')
            if na_:
                raise RuntimeError('Not-Aus -- %s' % na_['grund'])
            if letzte is None or uhr_() - letzte >= ERNEUERN_S:
                letzte = uhr_()
                c, txt = g.http('POST', g.url + '/api/batterymode/' + m, HTTP_TIMEOUT_S)
                if c != 200:
                    jr_([dict(zeile_, vorher=vor_[0], gesetzt=m, fehler='HTTP %s' % c)], False)
                    raise RuntimeError('evcc lehnt %s ab (HTTP %s)' % (m, c))
            schlaf_(1.0)
            st = g._state()
            if st.get('batteryModeExternal') == m and st.get('batteryMode') == m:
                ok = True
                break
            if uhr_() - t0 > warte_s:
                break
        jr_([dict(zeile_, vorher=vor_[0], gesetzt=m, fehler=None)], ok)
        vor_[0] = m
        return ok

    def wirkt(m, gut):   # ECHT_TEST_V1: der Modus steht -- folgt die gemessene Leistung des Akkus? Der Modus wird dabei erneuert. -> (gut?, W | None)
        t0, letzte, w = uhr_(), uhr_(), None
        while True:
            na_ = rahmen.sperre_lesen(home).get('not_aus')
            if na_:
                raise RuntimeError('Not-Aus -- %s' % na_['grund'])
            if uhr_() - letzte >= ERNEUERN_S:
                letzte = uhr_()
                c, _t = g.http('POST', g.url + '/api/batterymode/' + m, HTTP_TIMEOUT_S)
                if c != 200:
                    raise RuntimeError('evcc lehnt %s ab (HTTP %s)' % (m, c))
            st = g._state()
            w = g._lage_lesen(st, st['battery'] if isinstance(st.get('battery'), dict) else {}).get('akku_steuerbar')
            if w is not None and gut(w):
                return True, w
            if uhr_() - t0 > ECHT_AKKU_S:
                return False, w
            schlaf_(3.0)

    def frei():
        c, txt = g.http('DELETE', g.url + '/api/batterymode', HTTP_TIMEOUT_S)
        if c != 200:
            raise RuntimeError('HTTP %s' % c)
        t0 = uhr_()
        while True:
            schlaf_(1.0)
            st = g._state()
            if st.get('batteryModeExternal') in _NICHT_GESETZT and st.get('batteryMode') not in ('holddischarge', 'hold', 'charge', 'holdcharge'):
                jr_([dict(zeile_, vorher=vor_[0], gesetzt='normal', fehler=None)], True)
                return True
            if uhr_() - t0 > warte_s:
                jr_([dict(zeile_, vorher=vor_[0], gesetzt='normal', fehler=None)], False)
                return False
    ok_, offen_ = False, OFFEN_AKKU if echt and ECHT else None
    try:
        gestellt = True
        a_.los('halten')
        if not ist.get('feld_fehlt'):   # Loesch-Regel: ein POST zwischen einem Ablauf und dem naechsten Takt gilt ohne Frist -- erst loeschen, einen Takt warten
            g.http('DELETE', g.url + '/api/batterymode', HTTP_TIMEOUT_S)
            schlaf_(g.intervall_s() + 1.0)
        vor_w = g._lage.get('akku_steuerbar')
        ok_ = stelle(g.modus_fuer('halten'))
        s.append('halten: %s' % ('zurueckgelesen' if ok_ else 'FEHLER: batteryMode folgt nicht'))
        folgt_ = True
        if ok_ and echt and ECHT and vor_w is not None and vor_w >= ECHT_AKKU_W:
            folgt_, w_ = wirkt(g.modus_fuer('halten'), lambda x: x < vor_w / 2)
            offen_ = None
            s.append('halten wirkt: %s (%.0f W, vorher %.0f W)' % ('ja' if folgt_ else 'NEIN', w_, vor_w))
            a_.fertig('halten', folgt_, 'Entladen gesperrt: Der Akku gibt keinen Strom mehr ab' if folgt_ else 'Entladen gesperrt, aber der Akku gibt weiter Strom ab (%d W)' % round(w_))
        else:
            a_.fertig('halten', ok_, 'Entladen gesperrt und nachgelesen' if ok_ else 'Entladen gesperrt, es kam beim Akku nicht an')
        if not ok_ or not folgt_:
            grund = 'evcc uebernimmt das Halten nicht' if not ok_ else 'der Akku folgt dem Halten nicht'
        elif NICHT_LADEN:   # NICHT_LADEN_V1: nur Auskunft, nie ein Grund zum Scheitern -- geht es nicht, laeuft das Haus wie ohne
            a_.los('sperren')
            if not g.modus_fuer('nicht_laden'):
                sperren_ = 'kann nicht'
                a_.fertig('sperren', None, 'Das Laden kann evcc bei diesem Akku nicht sperren \u2013 die App plant es dann auch nicht')
            elif g.intervall_s() > NL_TEST_TAKT_S:
                sperren_ = 'nicht geprueft'
                a_.fertig('sperren', None, 'Laden sperren nicht gepr\u00fcft, evcc regelt nur alle %.0f Sekunden \u2013 die App pr\u00fcft es im Betrieb' % g.intervall_s())
            else:
                try:
                    da_, w_ = stelle(g.modus_fuer('nicht_laden')), None
                    if da_ and echt and ECHT and vor_w is not None and vor_w <= -ECHT_AKKU_W:   # er lud gerade: hoert er damit auf?
                        da_, w_ = wirkt(g.modus_fuer('nicht_laden'), lambda x: x > vor_w / 2)
                        s.append('nicht laden wirkt: %s (%.0f W, vorher %.0f W)' % ('ja' if da_ else 'NEIN', w_, vor_w))
                except Exception as ex:   # auch eine verlorene Antwort: der Test geht weiter
                    if str(ex).startswith('Not-Aus'):
                        raise
                    da_, w_ = False, None
                sperren_ = 'bestanden' if da_ else 'gescheitert'
                a_.fertig('sperren', True if da_ else None, 'Laden gesperrt, es kam beim Akku nicht an \u2013 klappt es auch im Betrieb nicht, l\u00e4sst die App es weg' if not da_ else 'Laden gesperrt und nachgelesen' if w_ is None
                          else 'Laden gesperrt: Der Akku nimmt keinen Strom mehr auf')
            s.append('nicht laden: %s' % sperren_)
        if grund is None and netzladen:
            a_.los('laden')
            if not g.modus_fuer('laden'):
                laden_ = 'kann nicht'
                a_.fertig('laden', None, 'Dieser Akku kann \u00fcber evcc nicht aus dem Netz laden \u2013 die App plant es auch nicht')
            else:
                g.lesen({})   # frische Lage fuer die Schutzregeln
                soll = {'wort': 'laden', 'zusatz': {}}
                halt = [t for n, f in sorted(g.schutz().items()) if n != 'totmann_je_fenster' for greift, t in (f(soll, {}),) if greift]
                if _zahl(g._lage.get('soc')) and g._lage['soc'] >= 95:
                    halt.append('der Akku ist fast voll')
                if halt:
                    laden_ = 'uebersprungen: %s' % '; '.join(halt)
                    a_.fertig('laden', None, 'Laden aus dem Netz jetzt nicht probiert: %s' % halt[0])
                else:
                    ok_ = stelle(g.modus_fuer('laden'))
                    folgt_, w_ = wirkt(g.modus_fuer('laden'), lambda x: x < -ECHT_AKKU_W) if ok_ and echt and ECHT and vor_w is not None else (True, None)
                    laden_ = 'bestanden' if ok_ and folgt_ else 'gescheitert'
                    if w_ is not None:
                        offen_ = None
                        s.append('laden wirkt: %s (%.0f W)' % ('ja' if folgt_ else 'NEIN', w_))
                    a_.fertig('laden', ok_ and folgt_, 'Laden aus dem Netz kam beim Akku nicht an' if not ok_ else 'Laden aus dem Netz gestartet und nachgelesen' if w_ is None
                              else 'Der Akku l\u00e4dt wirklich (%d W)' % round(-w_) if folgt_ else 'evcc meldet Laden, aber der Akku l\u00e4dt nicht')
                    if not ok_ or not folgt_:
                        grund = 'evcc uebernimmt das Laden aus dem Netz nicht' if not ok_ else 'der Akku laedt nicht, obwohl evcc es meldet'
            s.append('laden: %s' % laden_)
    except (Exception, KeyboardInterrupt) as ex:
        grund = 'abgebrochen (%s)' % ex if isinstance(ex, KeyboardInterrupt) else rahmen.fehler_text(ex, 120)
        a_.scheitert('Beim Stellen abgebrochen')
    finally:
        for sg_ in alt_:   # das Zuruecknehmen laeuft ohne Unterbrechung durch ein zweites Signal
            signal.signal(sg_, signal.SIG_IGN)
        if gestellt:
            a_.los('zurueck')
            zu_ = None
            for _ in range(3):   # eine einzelne verlorene Antwort laesst den Akku nicht laden
                try:
                    zu_ = frei()
                    break
                except Exception as ex:
                    zu_ = rahmen.fehler_text(ex, 120)
                    schlaf_(1.0)
            ok_ = zu_ is True
            if not ok_:
                grund = 'ZURUECKNEHMEN GESCHEITERT (der Modus verfaellt in evcc nach 60 s): %s' % (zu_ or 'evcc zeigt weiter unseren Modus')
            s.append('frei: %s' % ('zurueckgelesen' if ok_ else 'FEHLER'))
            a_.fertig('zurueck', ok_, 'evcc regelt den Hausakku wieder selbst' if ok_ else 'Zur\u00fcckgeben nicht best\u00e4tigt \u2013 evcc gibt den Akku nach einer Minute von selbst frei', offen=offen_ if grund is None else None)
        _test_json_weg(tj)   # vor den Signalen: ein Abbruch genau dazwischen liesse sie liegen
        signale_zurueck()
    r = {'ok': grund is None, 'schritte': s, 'grund': grund, 'bericht': None, 'laden': laden_}
    if bericht:
        a_.los('bericht')
        try:
            t = jetzt() if jetzt else rahmen.jetzt()
            os.makedirs(bericht, exist_ok=True)
            pf = os.path.join(bericht, '%s_%s_bericht.json' % (t.strftime('%Y%m%d_%H%M%S'), stellweg))
            rahmen.atomar(pf, {'fassung': 'STELLWEG_TEST_V1', 'stellweg': stellweg, 'steller': 'evcc', 'ergebnis': 'bestanden' if r['ok'] else 'gescheitert',
                               'geprueft_am': rahmen.iso(t), 'pruefer': AKKU_TEST, 'laden': laden_, 'nicht_laden': sperren_, 'schritte': s, 'grund': grund,
                               **dict({'echt': True} if echt and ECHT and r['ok'] else {}, **({'nicht_geprueft': offen_} if offen_ and r['ok'] else {}))})
            r['bericht'] = pf
            a_.fertig('bericht', True, 'Ergebnis gespeichert')
        except Exception as ex:
            a_.fertig('bericht', False, 'Ergebnis nicht gespeichert')
            r['ok'], r['grund'] = False, 'Bericht nicht geschrieben: %s' % rahmen.fehler_text(ex, 120)
    return r


# ---------------- EVCC_WAERME_V1 (Nutzer 19.12.2026: Waerme ueber evcc -- evcc nur als Treiber, die Regeln rechnet die App) ----------------
# Stellweg sg_ready mit Steller evcc: die App schaltet den Waerme-Ladepunkt von evcc (chargerFeatureHeating, z. B. SG-Ready-Relais) NUR an/aus:
#   frei     -> Modus 'now'  (evcc: Enable(true) = SG-Ready Boost / Anhebung)
#   normal   -> Modus 'off'  (Enable(false) = SG-Ready Normal: das Geraet regelt selbst)
#   gesperrt -> Modus 'off'  (Sperren kann evcc ueber die API nicht -- Hinweis je Lauf; die Einrichtung erlaubt evcc an der WP nur, wo sie Netz darf)
# Nie 'pv', 'minpv' oder 'smart' (evccs eigene PV-/Preis-Logik entscheidet nie mit). Steht der Ladepunkt auf so einem Modus, ohne dass wir etwas
# gestellt haben, ist evcc ein zweiter Schreiber (Befund, nichts gestellt). evcc kennt fuer den Ladepunkt-Modus KEINE Ablaufzeit (0.321.1 gemessen):
# die Schutzregel totmann_schalter greift deshalb immer, solange kein Totmann ausserhalb der App eingerichtet ist (Schalter WAERME_TOTMANN_AUSSEN,
# Karte an den Betreiber 19.12.) -- bis dahin stellt der Treiber nie 'now', nur den Normalzustand. Seit Paket 24 steht der Waechter in HA (WAERME_WAECHTER_V1).
WAERME_FASSUNG = 'EVCC_WAERME_V1'
FREMD_FENSTER_S = 6 * 3600.0     # FREMD_WIEDERHOLT_V1: so lange zaehlen Handgriffe an Rahmen/Waerme
FREMD_AKKU_N = 3                 # FREMD_AKKU_V1 (25.12.2026): so oft nimmt ein fremder Modus der App den Hausakku wieder weg, dann ist es ein Programm und kein Mensch. Rueckweg: 10 ** 9
FREMD_AKKU_RUHE_S = 3600.0       # so lange kein fremder Modus: das Programm ist aus (in evcc verfaellt er nach 60 s), die App stellt wieder
FREMD_EIGEN_S = 30.0             # so lange kann evcc nach einer Sendung noch unseren Modus davor zeigen
FREMD_AB_N = 2                   # ab so vielen Handgriffen im Fenster ist es kein Mensch mehr, sondern ein zweiter Schreiber (z. B. eine HA-Automation)


def fremd_akku(z, t, ext):
    """FREMD_AKKU_V1: ein anderes Programm (EOS connect, eine Automation) stellt denselben Hausakku ueber evcc. Nach jeder Handpause stellt die App wieder; nimmt der fremde Modus
    ext (None = keiner) ihr den Akku jedes Mal wieder weg, ist es ein zweiter Schreiber. Gezaehlt wird nur, wenn die App davor selbst stellen wollte (evcc_wir, nie im Schatten),
    und nie unser eigener Modus von eben. z ist der Zustand des Treibers -> Text oder None."""
    f = z.get('evcc_fremd') if isinstance(z.get('evcc_fremd'), dict) else {}
    n, zul = f.get('n') if _zahl(f.get('n')) and 0 <= f['n'] < 1000 else 0, f.get('zuletzt') if _zahl(f.get('zuletzt')) else None
    ab = f.get('ab') if _zahl(f.get('ab')) else None
    if zul is None or not 0 <= t - zul < FREMD_AKKU_RUHE_S:
        n = 0
    elif n >= FREMD_AKKU_N and not (ab is not None and 0 <= t - ab < FREMD_FENSTER_S):   # ein fremder Modus kann in evcc ohne Frist stehen bleiben: alle sechs Stunden ein neuer Versuch
        n = FREMD_AKKU_N - 1
    if ext is not None:
        zul, wann = t, (z.get('evcc_eigene') if isinstance(z.get('evcc_eigene'), dict) else {}).get(ext)
        if z.get('evcc_wir') and not (_zahl(wann) and 0 <= t - wann < FREMD_EIGEN_S):
            z['evcc_wir'], n = False, n + 1
            ab = t
    z['evcc_fremd'] = {'n': n, 'zuletzt': zul, 'ab': ab} if n else {}
    if n >= FREMD_AKKU_N:
        return '%d Aenderungen von aussen -- ein anderes Programm stellt denselben Hausakku; erst abschalten, nach einer Stunde Ruhe stellt die App wieder' % n
    return None


def fremd_wiederholt(z, uhr, neu):
    """FREMD_WIEDERHOLT_V1 (19.12.: es gibt Haeuser, da schreibt eine Automation prioritySoc/bufferSoc je 15 min): merkt Handgriffe im Zustand z
    (neu True = eben einer) -> Text des zweiten Schreibers oder None. Ruhe FREMD_FENSTER_S lang hebt es von selbst auf."""
    t = uhr()
    L = [x for x in (z.get('hand_log') if isinstance(z.get('hand_log'), list) else []) if _zahl(x) and t - x < FREMD_FENSTER_S]
    if neu:
        L.append(t)
    z['hand_log'] = L[-10:]
    if len(L) >= FREMD_AB_N:
        return ('%d Aenderungen von aussen in %d h -- ein zweiter Schreiber (z. B. eine Automation) stellt dieselben Werte; erst abschalten'
                % (len(L), FREMD_FENSTER_S / 3600))
    return None
WAERME_AUSKUNFT = ('startschranke_c', 'akku_untergrenze_pct')   # wie wp_ha.AUSKUNFT: nennt der Plan, sobald das Haus einen Puffer oder Akku hat -- fehlten sie, war jede Zeile ABGELEHNT
WAERME_WOERTER = ('frei', 'gesperrt', 'normal')
WAERME_MODUS = {'frei': 'now', 'normal': 'off', 'gesperrt': 'off'}
WAERME_SENDBAR = ('now', 'off')
WAERME_MIN_LAUF_S = 1800.0       # ein gestarteter Lauf haelt mindestens so lange 'now' (wie der Verteiler, 2 Viertel)
WAERME_NETZ_W = 200.0            # Netzbezug ueber diesem Wert (zweimal hintereinander gelesen) -> Stopp, wenn die Zeile kein Netz erlaubt
START_SONNE = True              # START_SONNE_V1 (25.12.2026): schwelle_w ist im Plan die Einspeisung, die vor dem Start da sein muss (wie wp_ha), nie ein erlaubter Netzbezug: laufend gilt immer
                                # WAERME_NETZ_W. Rueckweg: sed -i 's/^START_SONNE = True /START_SONNE = False/' basis/treiber_evcc.py
WAERME_HAND_S = 900
WAERME_NETZ_SPERRE_S = 900.0     # ZP-Nr. 9: nach einem Netzbezug-Stopp so lange kein neues now
WAERME_TOTMANN_AUSSEN = True    # WAERME_WAECHTER_V1 (Paket 24, E286): der Waechter der Integration (gesicht.py WAERME_WAECHTER) stellt den Ladepunkt auf 'off', wenn die App 5 min schweigt oder der Kanal steht. Rueckweg: sed -i 's/^WAERME_TOTMANN_AUSSEN = True .*/WAERME_TOTMANN_AUSSEN = False/' basis/treiber_evcc.py
WAECHTER_LAUFZEIT = True   # WAECHTER_LAUFZEIT_V1 (Paket 24, Zweitpruefer 4): der Totmann aussen gilt im Lauf nur, solange <ordner>/waechter.json frisch ist
                           # (der Motor legt sie ab, wenn die Integration mit ihrem Waechter fragt) -- sonst kein now. Rueckweg: sed -i 's/^WAECHTER_LAUFZEIT = True/WAECHTER_LAUFZEIT = False/' basis/treiber_evcc.py
WAECHTER_FRISCH_S = 180.0   # die Integration fragt je 30 s, der Motor schreibt hoechstens je 60 s
START_ANGESAGT = True   # START_ANGESAGT_V1 (P1-C19): die Integration fragt alle 30 s. Starb die App in den Sekunden nach now, kannte ihr Waechter dieses now nicht, und es blieb stehen.
                        # Jetzt sagt der Treiber den Start an und sendet erst, wenn die Integration danach gefragt hat (1 bis 2 min). Rueckweg: sed -i 's/^START_ANGESAGT = True/START_ANGESAGT = False/' basis/treiber_evcc.py
ANGESAGT_S = 150.0      # so lange nicht mehr verlangt: die Ansage verfaellt
ANGESAGT_NACH_S = 5.0   # die Meldung der Integration muss mindestens so viel juenger sein als die Ansage
START_WARTET = 'Start wartet: angesagt, Home Assistant sichert ihn gleich ab'
WAECHTER_FASSUNG = 'WAERME_WAECHTER_V1'
WAERME_LUECKE_S = 300.0   # WAERME_LUECKE_V1 (Zweitpruefer 8): lief der Treiber so lange nicht, war ein off danach der Waechter, kein Mensch


def rahmen_waechter_frisch(ordner, jetzt, preis=False, plan=False):
    """RAHMEN_WAECHTER_V1: -> (frisch, grund). waechter_frisch und dazu rahmen RAHMEN_WAECHTER_V1 in waechter.json (nur eine Integration, deren Waechter
    auch den Rahmen zuruecknimmt); preis: dazu preis PREIS_WAECHTER_V1 (PREISGRENZE_V1); plan: dazu plan PLAN_WAECHTER_V1 (FAHRPLAN_V1). Wirft nie."""
    ok, g = waechter_frisch(ordner, jetzt)
    if not ok:
        return False, g
    try:
        with open(os.path.join(ordner, 'waechter.json'), encoding='ascii') as f:
            d = json.loads(f.read(4096))
        if not isinstance(d, dict) or d.get('rahmen') != RAHMEN_WAECHTER_FASSUNG:
            return False, 'der Waechter in Home Assistant nimmt den Rahmen nicht zurueck (Integration zu alt)'
        if preis and d.get('preis') != PREIS_WAECHTER_FASSUNG:
            return False, 'der Waechter in Home Assistant nimmt die Preisgrenze nicht zurueck (Integration zu alt)'
        if plan and d.get('plan') != PLAN_WAECHTER_FASSUNG:
            return False, 'der Waechter in Home Assistant schaltet ausgesetzte Ladeplaene nicht wieder ein (Integration zu alt)'
        return True, None
    except Exception as e:   # noqa: BLE001
        return False, 'waechter.json unlesbar (%s)' % type(e).__name__


def waechter_frisch(ordner, jetzt):
    """WAECHTER_LAUFZEIT_V1: -> (frisch, grund). <ordner>/waechter.json {fassung WAERME_WAECHTER_V1, stand} hoechstens WAECHTER_FRISCH_S alt; nie ueber
    einen Verweis. Wirft nie."""
    p = os.path.join(ordner or '', 'waechter.json')
    try:
        if not ordner or not os.path.lexists(p):
            return False, 'der Waechter in Home Assistant hat sich nie gemeldet'
        if os.path.islink(p):
            return False, 'waechter.json ist ein Verweis'
        with open(p, encoding='ascii') as f:
            d = json.loads(f.read(4096))
        if not isinstance(d, dict) or d.get('fassung') != WAECHTER_FASSUNG or not isinstance(d.get('stand'), str):
            return False, 'waechter.json: fremde Fassung'
        a = jetzt - rahmen._dt.datetime.fromisoformat(d['stand']).timestamp()
        if not -60 <= a <= WAECHTER_FRISCH_S:
            return False, 'der Waechter in Home Assistant meldet sich seit %.0f s nicht' % a
        return True, None
    except Exception as e:   # noqa: BLE001
        return False, 'waechter.json unlesbar (%s)' % type(e).__name__


def waechter_stand(ordner):
    """START_ANGESAGT_V1: -> wann die Integration zuletzt gefragt hat (Unix-Zeit) oder None. Nach waechter_frisch gefragt. Wirft nie."""
    try:
        with open(os.path.join(ordner, 'waechter.json'), encoding='ascii') as f:
            return rahmen._dt.datetime.fromisoformat(json.loads(f.read(4096))['stand']).timestamp()
    except Exception:   # noqa: BLE001
        return None


FORT_S = 3600.0   # EVCC_WELCHER_V1: so lange muss unser Waermeerzeuger in einer vollstaendigen Antwort von evcc fehlen, bis unser now als erledigt gilt
FORT_STUMM_S = 3 * 86400.0   # ... und so lange, wenn evcc keine oder unvollstaendige Ladepunkte nennt (nach einem Fehler startet es alle 15 Minuten neu, bis die Wallbox wieder da ist)


def waerme_name(lp):
    """EVCC_WELCHER_V1: so heisst ein Waerme-Ladepunkt -- hier und in der Einrichtung (gesicht.py evcc_waerme) gleich. '' ohne Namen: dann ist er nicht waehlbar, denn seine Stelle in der Liste wechselt."""
    return ' '.join(str(lp.get('title') or '').split())


def waerme_gewaehlt():
    """EVCC_WELCHER_V1 (24.12.2026, zwei Waermeerzeuger in evcc: Heizung und Warmwasser): der Name, den der Mensch beim Uebernehmen als Waermepumpe gewaehlt hat (Kennwert evcc_name),
    oder None. Wirft nie -- ist der Standort unlesbar, stellt schon der Rahmen nichts."""
    try:
        from basis import anlage as _a
        w = [d['kennwerte']['evcc_name'] for d in _a.dinge() if d.get('platz') == 'waermepumpe' and (d.get('kennwerte') or {}).get('evcc_name')]
        return ' '.join(str(w[0]).split()) or None if len(w) == 1 else None
    except Exception:   # noqa: BLE001
        return None


class EvccWaerme(EvccRahmen):
    """EVCC_WAERME_V1: der Waerme-Ladepunkt von evcc als Schalter der Waermepumpe (oder eines Heizstabs). Nur an ('now') und aus ('off')."""
    treiber = 'evcc'   # WAERME_STELLT_V1 (P1-B32): der Standort nennt an sg_ready evcc; geerbt war 'eigen' -- jeder Lauf endete mit FREMD und stellte nichts

    def __init__(self, basis_url, lp_nr=None, http=None, uhr=None, schlaf=None, mono=None, totmann_aussen=None):
        EvccRahmen.__init__(self, basis_url, http=http, uhr=uhr, schlaf=schlaf, mono=mono)
        self.sperre_name = 'evcc_waerme_' + evcc_kennung(self.url)   # ADRESSE_RAUS_V1: nie die Adresse im Dateinamen
        if lp_nr is not None and (isinstance(lp_nr, bool) or not isinstance(lp_nr, int) or lp_nr < 1):
            raise ValueError('Ladepunkt-Nummer: ganze Zahl ab 1')
        self.lp_nr = lp_nr
        self.gewaehlt = waerme_gewaehlt   # EVCC_WELCHER_V1
        self._totmann_vorgabe = None if totmann_aussen is None else bool(totmann_aussen)
        self._totmann_grund = None
        self.ablage = None   # ERNEUERN_EVCC_V1: <ordner>/<stellweg> (setzt schleife) -- dort test.json des Stellweg-Tests
        self._netz = []
        self._netz_bis = None
        self._nr = None
        self._weg = False   # EVCC_WELCHER_V1: dieser Lauf schaltet nur den bisherigen Waermeerzeuger aus
        self._zw, self._modus = None, None   # START_ANGESAGT_V1: zustand['waerme'] und der Modus dieses Laufs (setzt lesen)

    @property
    def totmann_aussen(self):
        """WAERME_TOTMANN_AUSSEN, im Lauf (ablage gesetzt) nur mit frischem waechter.json (WAECHTER_LAUFZEIT_V1); eine Vorgabe im Aufruf gewinnt."""
        if self._totmann_vorgabe is not None:
            return self._totmann_vorgabe
        if not WAERME_TOTMANN_AUSSEN:
            self._totmann_grund = None
            return False
        if not (WAECHTER_LAUFZEIT and self.ablage):
            return True
        ok, self._totmann_grund = waechter_frisch(os.path.dirname(self.ablage), self.uhr())
        return ok

    def _lp(self, st):
        L = st.get('loadpoints')
        if not isinstance(L, list):
            raise RuntimeError('evcc /api/state ohne loadpoints')
        w = [(i + 1, lp) for i, lp in enumerate(L) if isinstance(lp, dict) and lp.get('chargerFeatureHeating') is True]
        if self.lp_nr is not None:
            w = [x for x in w if x[0] == self.lp_nr]
            if not w:
                raise RuntimeError('Ladepunkt %d ist kein Waerme-Ladepunkt in evcc' % self.lp_nr)
        n = self.gewaehlt() if w and self.lp_nr is None else None
        if n is not None:   # EVCC_WELCHER_V1: der gewaehlte oder keiner -- nie der andere, auch wenn er allein uebrig ist
            w = [x for x in w if waerme_name(x[1]) == n]
            if len(w) != 1:
                raise RuntimeError(('in evcc heissen zwei Waermeerzeuger "%s", bitte dort verschieden benennen' if w else 'in evcc fehlt der Waermeerzeuger "%s", bitte in der Einrichtung waehlen') % n[:28])   # der Systemcheck zeigt 100 Zeichen
        if len(w) != 1:
            if len({waerme_name(x[1]) for x in w} - {''}) < len(w):
                raise RuntimeError('bitte jedem Waermeerzeuger in evcc einen eigenen Namen geben, dann in der Einrichtung waehlen')
            raise RuntimeError('in evcc stehen %d Waermeerzeuger, welcher die Waermepumpe ist, fragt die Einrichtung' % len(w) if w else 'kein Waerme-Ladepunkt in evcc')
        nr, lp = w[0]
        if lp.get('mode') not in ('off', 'now', 'minpv', 'pv', 'smart'):
            raise RuntimeError('Waerme-Ladepunkt %d: Modus %r unbekannt' % (nr, lp.get('mode')))
        return nr, lp

    def _waehle(self, st, z):
        """EVCC_WELCHER_V1 (24.12.2026): -> ((Nummer, Ladepunkt), weg). weg: dort steht noch unser now, aber er ist nicht (mehr) der, den die App schaltet -- umbenannt, anders gewaehlt, nicht mehr
        eindeutig: erst geht er aus, dann gilt der neue oder kommt der Grund. Wirft, wo nur der Mensch sagen kann, welcher es ist. Vorher blieb der Treiber nach so einer Aenderung in evcc stehen, und
        unser now mit ihm."""
        T = lambda lp: str(lp.get('title') or lp.get('name') or '')
        try:
            neu, grund = self._lp(st), None
        except RuntimeError as x:
            neu, grund = None, x
        v = next((x for x in enumerate(st.get('loadpoints') or [], 1) if z.get('vermisst') and isinstance(x[1], dict) and x[1].get('chargerFeatureHeating') is True and T(x[1]) == z['vermisst'] and x[1].get('mode')), None)
        if v is not None and (v[1]['mode'] != 'now' or z.get('wir') is None and z.get('gesendet') is None):   # er war aus evcc verschwunden, waehrend unser now stand (dort abgeschaltet und wieder eingeschaltet)
            z.pop('vermisst')
            if v[1]['mode'] == 'now':
                z.update(nr=v[0], titel=T(v[1]), wir='now', seit=self.uhr() - WAERME_MIN_LAUF_S)
        nr, titel, fort = z.get('nr'), z.get('titel'), z.pop('fort_seit', None)
        ohne_wahl = self.lp_nr is not None or self.gewaehlt() is None
        gleich = nr is None or neu is not None and T(neu[1]) == (titel or '') and (bool(titel) or neu[0] == nr)
        if nr is not None and 'now' in (z.get('wir'), z.get('gesendet')):
            W = [(i + 1, lp) for i, lp in enumerate(st.get('loadpoints') or []) if isinstance(lp, dict) and lp.get('chargerFeatureHeating') is True]
            N = sorted((x for x in W if titel and T(x[1]) == titel), key=lambda x: x[0] != nr)   # heissen zwei so, zuerst der an seiner Stelle: der andere laeuft vielleicht, weil der Mensch ihn eingeschaltet hat
            alt = next((x for x in N + [y for y in W if y[0] == nr] if x[1].get('mode') == 'now'), None)   # am Namen erkannt, sonst an der Nummer
            if alt is not None and (neu is None or alt[0] != neu[0] or not gleich and ohne_wahl):
                return alt, True
            if alt is None and not gleich:
                L = [lp for lp in st.get('loadpoints') or [] if isinstance(lp, dict)]
                da = bool(N) or any(x[0] == nr for x in W)
                aus = any(titel and T(lp) == titel and lp.get('disabled') is True for lp in L)   # in evcc deaktiviert: ohne Modus und Merkmal, wieder aktiviert steht er auf now wie zuvor (gemessen an 0.319.0)
                voll = bool(L) and all(lp.get('mode') for _n, lp in W) and not any(titel and T(lp) == titel and lp.get('chargerFeatureHeating') is not True and lp.get('disabled') is not True for lp in L)
                laeuft = not N and any(lp.get('mode') == 'now' for _n, lp in W)
                t = self.uhr()
                fort = fort if _zahl(fort) and fort <= t else t
                if not (da and voll) and (not titel or t - fort < (FORT_S if voll else FORT_STUMM_S)):   # evcc startet gerade, oder er fehlt ganz: er kann mit unserem now wiederkommen, also nichts vergessen
                    if not aus:   # deaktiviert laeuft keine Frist
                        z['fort_seit'] = fort
                    if not voll:
                        raise grund or RuntimeError('evcc meldet noch nicht, ob jeder Waermeerzeuger an oder aus ist')
                    if laeuft and not aus:
                        raise RuntimeError('bitte den laufenden Waermeerzeuger in evcc ausschalten, vermutlich hat ihn die App eingeschaltet')
                    vergessen = neu is not None and not ohne_wahl   # der Mensch hat danach einen anderen gewaehlt
                elif da and laeuft:
                    raise RuntimeError('bitte den laufenden Waermeerzeuger in evcc ausschalten, vermutlich hat ihn die App eingeschaltet')
                else:
                    vergessen = True
                if vergessen:
                    if titel and not N:
                        z['vermisst'] = titel
                    for k in ('wir', 'seit', 'gesendet', 'gesendet_seit', 'fort_seit'):
                        z.pop(k, None)
        if grund is not None or not gleich and ohne_wahl:
            n = next((waerme_name(lp) for lp in st.get('loadpoints') or [] if isinstance(lp, dict) and lp.get('disabled') is True and waerme_name(lp) and waerme_name(lp) == (self.gewaehlt() or titel)), None)
            if n is not None:
                raise RuntimeError('"%s" ist in evcc deaktiviert, bitte dort aktivieren oder in der Einrichtung waehlen' % n[:18])
        if grund is not None:
            raise grund
        if not gleich:
            if ohne_wahl:   # ZP-Nr. 5: nie still einen anderen Ladepunkt fuer unseren halten
                n = waerme_name(neu[1])
                raise RuntimeError('in evcc heisst der Waermeerzeuger jetzt "%s", bitte in der Einrichtung waehlen' % n[:18] if n else 'in evcc hat der Waermeerzeuger keinen Namen, bitte dort einen geben')
            z.pop('angesagt', None)
        return neu, False

    def faehigkeiten(self):
        return {'woerter': list(WAERME_WOERTER), 'zusaetze': ['netz_erlaubt', 'schwelle_w', 'gilt_bis', 'anhebung', 'stopp_akku_zuerst'], 'auskunft': list(WAERME_AUSKUNFT),
                'nicht_verfuegbar': ['Sperren der Waermepumpe (gesperrt wirkt wie normal)', 'Temperatur-Startschranke', 'Akku-Untergrenze']}

    def pruefe(self, wort, zusatz):
        if wort not in WAERME_WOERTER:
            return 'Wort %s: nur %s' % (wort, ', '.join(WAERME_WOERTER))
        return self._start_wartet(wort, zusatz or {}) or self._ansage(wort)

    def _start_wartet(self, wort, zusatz):
        """START_SONNE_V1: -> warum die ausgeschaltete Waermepumpe ohne Netzstrom noch nicht startet (Saetze wie wp_ha), sonst None. Laeuft sie, entscheidet _schutz_netz."""
        if not START_SONNE or WAERME_MODUS[wort] != 'now' or self._modus != 'off' or zusatz.get('netz_erlaubt') is True or ((self._zw or {}).get('hand_bis') or 0) > self.uhr() or not self.totmann_aussen:
            return None
        w = self._netz[-1] if self._netz else None
        if w is None:
            return 'Start wartet: Netzleistung nicht lesbar'
        s = zusatz.get('schwelle_w')
        if s is None:
            return 'Start wartet: Netzbezug %.0f W ueber %.0f W' % (w, WAERME_NETZ_W) if w > WAERME_NETZ_W else None
        if not _zahl(s) or s < 0:
            return 'Zusatz schwelle_w=%r ist keine Leistung >= 0' % (s,)
        st = self._last_st if isinstance(self._last_st, dict) else {}
        b = st['battery'].get('power') if isinstance(st.get('battery'), dict) else st.get('batteryPower')   # > 0 Entladung
        b = max(0.0, -float(b)) if _zahl(b) else 0.0   # was der Hausakku gerade laedt, bekommt sie auch: der Plan gibt sie erst frei, wenn der Akku sein Teil hat; was er abgibt, zaehlt nicht als Sonne
        return 'Start wartet: Einspeisung %.0f W unter der Schwelle %.0f W' % (b - w, s) if b - w < s else None

    def _ansage(self, wort):
        """START_ANGESAGT_V1: -> START_WARTET, solange der Waechter in Home Assistant von diesem Start noch nichts weiss, sonst None."""
        z = self._zw
        if not (START_ANGESAGT and WAECHTER_LAUFZEIT and self.ablage and self._totmann_vorgabe is None) or z is None:
            return None
        if WAERME_MODUS[wort] != 'now' or self._modus != 'off' or not self.totmann_aussen or (z.get('hand_bis') or 0) > self.uhr():
            z.pop('angesagt', None)
            return None
        t, a = self.uhr(), z.get('angesagt')
        if not (isinstance(a, dict) and _zahl(a.get('seit')) and a['seit'] <= t):
            a = {'seit': t}
        z['angesagt'] = dict(a, zuletzt=t)
        self.speichern()   # der Motor liest es sofort: die naechste Frage der Integration nimmt es mit
        s_ = waechter_stand(os.path.dirname(self.ablage))
        return None if s_ is not None and s_ >= a['seit'] + ANGESAGT_NACH_S else START_WARTET

    def schutz(self):
        return {'stopp_bei_netzbezug': self._schutz_netz, 'mindestlauf': self._schutz_mindestlauf, 'totmann_schalter': self._schutz_totmann}

    def soll_anpassen(self, soll, ist, zustand):   # ANSCHLUSS_LAST_V1
        A = self._last_lage()
        z = zustand.get('waerme')
        if A is None or self._weg or not isinstance(z, dict) or not isinstance(self._nr, int):
            return soll, None
        from basis import anschluss
        unser = z.get('wir') == 'now' and (ist.get('roh') or {}).get('modus') == 'now'
        m, nenn = self._lp_w(self._nr), self._nenn_w()
        fest = unser and 0 <= self.uhr() - float(z.get('seit') or 0) < WAERME_MIN_LAUF_S
        u = self._last_urteil(A, anschluss.RANG_WP, (nenn if m is None else m) if unser else None, fest)
        text = u['text']
        if soll.get('wort') != 'frei' and not (u['ab'] and unser):   # im Mindestlauf haelt der Plan sie noch an: auch das endet, wenn sonst nichts mehr geht
            return soll, None
        if not u['ab'] and (ist.get('roh') or {}).get('modus') == 'off':
            text = anschluss.last_passt(u, nenn)
            if text is None:
                self._last_start(nenn)
        if text is not None and soll.get('wort') == 'frei':   # sie wartet: die Unwichtigeren machen ihr Platz
            anschluss.last_will(os.path.dirname(self.ablage), os.path.basename(self.ablage), self.uhr(), nenn)
        return (soll, None) if text is None else (dict(soll, wort='normal', zusatz={}, quelle=LAST_QUELLE, grund=text), text)

    def _nenn_w(self):
        from basis import wp_ha
        return wp_ha._aufnahme_w(self.anschluss_anlage) or wp_ha.AUFNAHME_W_VORGABE

    def _schutz_netz(self, soll, lage):
        zs = soll.get('zusatz') or {}
        if soll.get('wort') != 'frei' or zs.get('netz_erlaubt') is True:
            return False, ''
        s_ = float(zs['schwelle_w']) if not START_SONNE and _zahl(zs.get('schwelle_w')) and zs['schwelle_w'] >= 0 else WAERME_NETZ_W
        if (self._netz_bis or 0) > self.uhr():
            return True, 'Netzbezug-Stopp haelt bis %s' % time.strftime('%H:%M', time.localtime(self._netz_bis))
        n = self._netz[-2:]
        if len(n) == 2 and all(x is not None and x > s_ for x in n):
            self._netz_bis = self.uhr() + WAERME_NETZ_SPERRE_S
            return True, 'Netzbezug %.0f W ueber %.0f W' % (n[-1], s_)
        if not n or n[-1] is None:
            return True, 'Netzleistung von evcc unlesbar'
        return False, ''

    def _schutz_mindestlauf(self, soll, lage):
        return False, ''   # der Mindestlauf haelt 'now' (in _ziele); eine Schutzregel darf nur zum Normalzustand hin wirken

    def _schutz_totmann(self, soll, lage):
        if soll.get('wort') == 'frei' and not self.totmann_aussen:
            return True, 'kein Totmann ausserhalb der App: evcc haelt ein an ohne Ablauf' + (' (%s)' % self._totmann_grund if self._totmann_grund else '')
        return False, ''

    def lesen(self, zustand):
        self._zw = None
        if ERNEUERN_EVCC and self.ablage:   # ERNEUERN_EVCC_V1: waehrend des Tests stellt der Treiber nichts (wie treiber_entity TEST_SPERRE_V1)
            from basis import treiber_entity as te_
            gilt, text = te_.test_sperre(os.path.basename(self.ablage), self.ablage)
            if gilt:
                return {'ok': True, 'fehler': None, 'wort': None, 'roh': {'test': text}, 'zweiter': None, 'hand': None, 'frist_tot': None,
                        'stellbar': False, 'grund': text, 'hinweise': []}
        st = self._last_st = self._state()
        if not isinstance(zustand.get('waerme'), dict):
            zustand['waerme'] = {}
        z = zustand['waerme']
        (nr, lp), self._weg = self._waehle(st, z)
        self._nr = nr
        g_ = st.get('grid') if isinstance(st.get('grid'), dict) else {}
        modus = lp['mode']
        z['nr'], z['titel'] = nr, z.get('titel') if self._weg else str(lp.get('title') or lp.get('name') or '')
        alt_n = z.get('netz') if isinstance(z.get('netz'), list) else []   # ZP-Nr. 10: die Messungen ueberleben --einmal
        self._netz = (alt_n[-1:] + [float(g_['power']) if _zahl(g_.get('power')) else None])[-2:]
        z['netz'] = self._netz
        if _zahl(z.get('netz_bis')) and (self._netz_bis or 0) < z['netz_bis']:
            self._netz_bis = float(z['netz_bis'])
        hand = None
        self._zw, self._modus = z, modus   # START_ANGESAGT_V1
        a_ = z.get('angesagt')
        if a_ is not None and not (isinstance(a_, dict) and _zahl(a_.get('zuletzt')) and 0 <= self.uhr() - a_['zuletzt'] <= ANGESAGT_S):
            z.pop('angesagt')
        g = z.pop('gesendet', None)
        gs = z.pop('gesendet_seit', None)
        if ERNEUERN_EVCC and self.ablage:   # ERNEUERN_NOW_V1 (Zweitpruefer 10): ein Test, der zwischen now und off starb -- sein now ist unseres
            tj_ = os.path.join(self.ablage, 'test.json')
            try:
                with open(tj_, encoding='utf-8') as f:
                    t_ = json.loads(f.read(4096)) if not os.path.islink(tj_) else None
            except (OSError, ValueError):
                t_ = None
            if isinstance(t_, dict) and t_.get('fassung') == 'STELLWEG_TEST_V1' and t_.get('gesendet') == 'now':
                if modus == 'now' and z.get('wir') != 'now':   # kein Lauf des Plans: ohne Mindestlauf, der Plan nimmt es sofort zurueck
                    z['wir'], z['seit'] = 'now', self.uhr() - WAERME_MIN_LAUF_S
                _test_json_weg(tj_)
        lt_ = z.get('lauf_t')
        luecke = _zahl(lt_) and self.uhr() - float(lt_) > WAERME_LUECKE_S   # WAERME_LUECKE_V1
        z['lauf_t'] = self.uhr()
        if g == modus and g == 'now':   # die Antwort auf unser now ging verloren: es steht, also ist es unseres (seit dem Senden)
            z['wir'] = 'now'
            z['seit'] = float(gs) if _zahl(gs) else self.uhr()
        if g == modus == 'off' and z.get('wir') == 'now':   # STOPP_ZURUECK_V1: die Antwort auf unser off ging verloren -- keine Hand
            z['wir'] = None
            z.pop('seit', None)
        if z.get('wir') == 'now' and modus == 'off' and luecke:   # WAERME_LUECKE_V1: der Treiber stand, der Waechter stellte aus -- keine Hand
            z['wir'] = None
            z.pop('seit', None)
        elif z.get('wir') == 'now' and modus != 'now':
            hand = 'Waerme-Ladepunkt %d steht auf %s, wir hatten now gestellt' % (nr, modus)
            z['wir'] = None
            z.pop('seit', None)
            z['hand_bis'] = self.uhr() + WAERME_HAND_S
        zweiter = fremd_wiederholt(z, self.uhr, bool(hand))   # FREMD_WIEDERHOLT_V1
        if z.get('wir') is None and modus in ('pv', 'minpv', 'smart'):
            zweiter = 'evcc regelt den Waerme-Ladepunkt %d selbst (Modus %s) -- in evcc auf Aus stellen' % (nr, modus)
        if lp.get('optimizerControlled') is True:
            zweiter = 'evcc-Optimierer fuehrt den Waerme-Ladepunkt %d' % nr
        return {'ok': True, 'fehler': None, 'wort': None, 'roh': {'modus': modus, 'nr': nr},   # Hand erkennt der Treiber selbst (gesperrt und normal sind beide off)
                'zweiter': zweiter, 'hand': hand, 'frist_tot': None, 'stellbar': True, 'grund': None, 'hinweise': []}

    def _ziele(self, soll, ist, zustand):
        z = zustand.get('waerme') or {}
        if self._netz_bis:
            z['netz_bis'] = self._netz_bis
        roh = ist.get('roh') or {}
        if self._weg:   # EVCC_WELCHER_V1: am bisherigen steht noch unser now
            return {'modus': 'off'}
        ziel = WAERME_MODUS.get(soll.get('wort'))
        if ziel is None:
            return {}
        if ziel == 'now' and not self.totmann_aussen:   # ZP-Nr. 2: der Treiber prueft den Totmann selbst (nicht nur ueber die Schutzliste)
            ziel = 'off'
        if ziel == 'now' and (z.get('hand_bis') or 0) > self.uhr():
            return {}
        if ziel == 'off' and z.get('wir') == 'now' and (soll.get('quelle') == 'Absicht' or rahmen.sperre_lesen().get('not_aus')) and self.totmann_aussen:   # ZP-Nr. 3: nur der frische Plan
            # haelt den Mindestlauf -- und NUR_ZEIGEN_V1: haelt ein Mensch an, laeuft der Verdichter ihn auch zu Ende
            if 0 <= self.uhr() - float(z.get('seit') or 0) < WAERME_MIN_LAUF_S:   # Mindestlauf: ein gestarteter Lauf haelt
                return {}
        if roh.get('modus') == ziel:
            return {}
        if z.get('wir') is None and roh.get('modus') not in WAERME_SENDBAR:
            return {}   # fremder Modus: nie anfassen (zweiter Schreiber, Befund aus lesen)
        if ziel == 'off' and z.get('wir') != 'now' and roh.get('modus') == 'now':
            return {}   # ein 'now' des Menschen ist seins: wir stellen nur zurueck, was wir gestellt haben
        return {'modus': ziel}

    def abweichung(self, soll, ist, zustand):
        self._ziel = self._ziele(soll, ist, zustand)
        return bool(self._ziel)

    def schreiben(self, soll, ist, zustand):
        z = zustand.setdefault('waerme', {})
        m = self._ziel.get('modus')
        if m not in WAERME_SENDBAR or not isinstance(self._nr, int):
            return {'ok': False, 'gesendet': False, 'text': '', 'fehler': 'Modus %r nicht sendbar' % (m,)}
        z['gesendet'] = m
        z['gesendet_seit'] = self.uhr()
        self.speichern()
        self.gestellt = [{'ziel': 'Ladepunkt %d' % self._nr, 'feld': 'modus', 'vorher': ((ist or {}).get('roh') or {}).get('modus'), 'gesetzt': m, 'fehler': None}]   # STELLJOURNAL_V1
        try:
            c, txt = self.http('POST', '%s/api/loadpoints/%d/mode/%s' % (self.url, self._nr, m), self._rest())
            if c != 200 and m == 'off':   # STOPP_ZURUECK_V1: klar abgelehnt, nicht verloren -- steht er danach auf off, war es ein Mensch
                z.pop('gesendet', None)
                z.pop('gesendet_seit', None)
            if c != 200 or _antwort(txt) != m:
                raise RuntimeError('HTTP %s, Antwort %s' % (c, txt[:60]))
        except Exception as e:
            self.gestellt[0]['fehler'] = rahmen.fehler_text(e, 80)
            return {'ok': False, 'gesendet': False, 'text': '', 'fehler': 'Modus %s: %s' % (m, rahmen.fehler_text(e, 80))}
        z.pop('gesendet', None)
        z.pop('gesendet_seit', None)
        z.pop('angesagt', None)
        if m == 'now':
            z['wir'] = 'now'
            z['seit'] = self.uhr()
        else:
            z['wir'] = None
            z.pop('seit', None)
        self.speichern()
        h = ' (Sperren geht ueber evcc nicht -- das Geraet regelt selbst)' if soll.get('wort') == 'gesperrt' else ''
        return {'ok': True, 'gesendet': True, 'text': 'Waerme-Ladepunkt %d -> %s%s' % (self._nr, m, h), 'fehler': None}

    def zuruecklesen(self, soll, zustand):
        t0 = self.mono()
        m = (self._ziel or {}).get('modus')
        while True:
            lp = dict(enumerate(self._state().get('loadpoints') or [], 1)).get(self._nr) or {}
            if lp.get('mode') == m:
                return {'ok': True, 'hinweise': []}
            if self.mono() - t0 >= LP_NACHLAUF_S:
                return {'ok': False, 'fehler': 'nicht uebernommen: Modus %s statt %s' % (lp.get('mode'), m)}
            self.schlaf(0.5)

    def loslassen(self, zustand, pause=False):
        """STOPP_ZURUECK_V1: steht dort noch unser now, geht der Waermeerzeuger aus, nach dem Mindestlauf (wie beim Plan; so taktet er auch nicht, wenn der Grund kommt und geht). Im Schalt-Test ist self._zw leer.
        -> None (nichts von uns, oder er laeuft noch) | Ergebnis"""
        if not STOPP_ZURUECK or pause or self._zw is None or self._zw.get('wir') != 'now' or self._modus != 'now':
            return None
        if self.totmann_aussen and 0 <= self.uhr() - float(self._zw.get('seit') or 0) < WAERME_MIN_LAUF_S:   # ohne den Waechter in Home Assistant gleich
            return None
        self._ziel = {'modus': 'off'}
        return self.schreiben({'wort': 'normal'}, {'roh': {'modus': self._modus}}, zustand)

    def beenden(self, zustand):
        z = (zustand or {}).get('waerme') or {}
        if z.get('wir') != 'now' and z.get('gesendet') != 'now':   # ZP-Nr. 7: auch nach verlorener Antwort
            return {'ok': True, 'gesendet': False, 'text': 'nichts von uns gestellt'}
        ist = self.lesen(zustand)
        if (zustand.get('waerme') or {}).get('wir') != 'now':
            return {'ok': True, 'gesendet': False, 'text': 'nichts von uns gestellt'}
        self._ziel = {'modus': 'off'}
        return self.schreiben({'wort': 'normal'}, ist, zustand)


# ---------------- EVCC_SOLL_V1: was in evcc aus sein muss, damit es nie zwei Schreiber gibt (Einrichtung und Waechter) ----------------
EVCC_SOLL_FASSUNG = 'EVCC_SOLL_V1'


def evcc_soll_pruefen(state, hausakku_steller, wp_steller=None):
    """-> [{feld, text, steht, braucht, setzbar, ok, hinweis}] -- rein, wirft nie. hausakku_steller: der Steller des Stellwegs hausakku am Standort
    (eigen, evcc = unser Treiber ueber batterymode, ha_profil: die App fuehrt ihn, evccs eigene Akku-Logik muss aus sein; niemand: keine Pflicht).
    wp_steller: wer die Waermepumpe fuehrt ('app' oder 'evcc'; None = nicht gefragt): fuehrt die App, darf evcc keinen Waerme-Ladepunkt stellen."""
    out = []
    st = state if isinstance(state, dict) else {}

    def p(feld, text, steht, braucht, ok, setzbar, hinweis=None):
        out.append({'feld': feld, 'text': text, 'steht': steht, 'braucht': braucht, 'ok': bool(ok), 'setzbar': setzbar, 'hinweis': hinweis})
    if hausakku_steller in ('eigen', 'evcc', 'ha_profil'):   # die App fuehrt den Hausakku (evcc = unser Treiber ueber evccs batterymode)
        v = st.get('batteryDischargeControl')
        p('batteryDischargeControl', 'Entladesperre des Hausakkus durch evcc', v, False, v is False, True)
        v = st.get('batteryGridChargeLimit')
        p('batteryGridChargeLimit', 'Netzladen des Hausakkus durch evcc', v, None, v is None, True)
    v1, v2 = st.get('optimizer'), st.get('optimizerAutomatic')
    p('optimizer', 'evcc-Optimierer', {'optimizer': v1, 'optimizerAutomatic': v2}, 'aus', not optimierer_stellt(st), False,
      'in evcc unter Einstellungen (Admin-Passwort) ausschalten')
    if wp_steller == 'app':
        heiz = [str(lp.get('title') or k + 1) for k, lp in enumerate(st.get('loadpoints') or []) if isinstance(lp, dict) and lp.get('chargerFeatureHeating')
                and str(lp.get('mode') or '') != 'off']
        p('waerme_ladepunkt', 'W\u00e4rmepumpe als Ladepunkt in evcc', heiz or None, None, not heiz, False,
          'in evcc den W\u00e4rme-Ladepunkt auf Aus stellen oder entfernen -- sonst stellen evcc und die App die W\u00e4rmepumpe')
    return out


# ---------------- Attrappe (Antwortformen aufgezeichnet an evcc 0.319.0 --demo, 14.11.2026) ----------------
class EvccAttrappe(object):
    """Bildet nach (gemessen an 0.319.0, Demo und Gegner E1-E7): /api/state (batteryModeExternal fehlt nach dem Start, nach DELETE/Ablauf
    'unknown'), POST /api/batterymode/<m> (200 und die Zahl des Modus, unbekannter Name 400), DELETE (200, '0'). Ablauf genau 60 s nach
    dem POST; batteryMode folgt im Batterie-Schritt des naechsten Takts (Schritte alle interval s, einzeln verzoegerbar). Ein POST zwischen
    einem ABLAUF und dem naechsten Schritt setzt OHNE Frist (tot); ein POST auf einen toten Modus bleibt tot; DELETE raeumt tot, aber
    nicht das offene Ablauf-Fenster (erst der Schritt). Batterie-Befehle (befehle) wie die Senke des Gegners. Schalter fuer Faelle, die
    die Demo nicht kann: Automatik, 409, holddischarge, keine steuerbare Batterie, eingefroren (keine Takte), Verzoegerung.
    V3: batterie_tot (evcc kann die Batterie nicht stellen: batteryMode bleibt, wie in updateBatteryMode bei einem Fehler von
    applyBatteryMode), langsam {Methode: s} (die Antwort kommt so viel spaeter), spaet {Methode: s} (die Anfrage kommt so viel spaeter an),
    haengt (Methoden: die Anfrage wirkt, die Antwort kommt nie -- TimeoutError), traege s (so lange nach einem POST/DELETE zeigt
    /api/state noch den externen Modus von vorher -- wie am Demo-evcc unter Last gemessen); gezaehlt: ablaeufe (die 60-s-Frist lief ab),
    loeschen_frist (je DELETE: lief eine Frist?)."""
    AUFZAHLUNG = ['unknown', 'normal', 'hold', 'charge', 'holdcharge', 'discharge']   # Antwortzahlen wie gemessen (0.319.0)

    def __init__(self, modes=('normal', 'hold', 'charge', 'holdcharge'), interval=3, steuerbar=True, optimizer=False,
                 automatik='off', netzgrenze=None, entladesperre=False, post_code=None, weg=False, dimmen=None, ersetzt=None,
                 antwort=None, mit_interval=True):
        self.t = 1000.0
        self.modes, self.interval, self.steuerbar = list(modes), interval, steuerbar
        self.naechster = self.t + interval
        self.optimizer, self.automatik, self.netzgrenze, self.entladesperre = optimizer, automatik, netzgrenze, entladesperre
        self.post_code, self.weg, self.dimmen, self.ersetzt, self.antwort, self.mit_interval = post_code, weg, dimmen, ersetzt, antwort, mit_interval
        self.ext, self.frist, self.fenster, self.tot, self.bm, self.power = None, None, False, False, 'unknown', 0
        self.eingefroren = False
        self.batterie_tot, self.langsam, self.spaet, self.haengt = False, {}, {}, ()
        self.ablaeufe, self.loeschen_frist = 0, []
        self.soc, self.netz, self.laedt_w, self.lps = 49, 300, 0, []   # EVCC_NETZLADEN_V1: laedt_w > 0 -> bei charge laedt der Akku damit
        self.sonne_w, self.sperre_wirkt = 0, True   # NICHT_LADEN_V1: mit so viel laedt die Sonne den Akku, ausser bei holdcharge (sperre_wirkt)
        self.traege, self._vorher = 0.0, None      # _vorher: (bis wann, externer Modus vor der letzten Sendung)
        self.log, self.befehle = [], []
        self.aufzahlung = list(self.AUFZAHLUNG) + [m for m in self.modes if m not in self.AUFZAHLUNG]

    def uhr(self):
        return self.t

    def schlaf(self, s):
        self.t += s

    def verzoegere(self, s):
        self._fort()
        self.naechster += s

    def neustart(self):
        self.ext, self.frist, self.fenster, self.tot, self.bm = None, None, False, False, 'unknown'
        self.naechster = self.t + self.interval

    def _fort(self):
        while True:
            ev = []
            if self.frist is not None and self.frist <= self.t:
                ev.append((self.frist, 0))
            if not self.eingefroren and self.naechster <= self.t:
                ev.append((self.naechster, 1))
            if not ev:
                return
            _z, art = min(ev)
            if art == 0:
                self.ext, self.frist, self.fenster = 'unknown', None, True
                self.ablaeufe += 1
            else:
                self.fenster = False
                if self.batterie_tot:
                    neu = self.bm
                elif self.ext not in (None, 'unknown'):
                    neu = self.dimmen or self.ext
                elif self.ext == 'unknown':
                    neu = 'normal'
                else:
                    neu = self.bm
                if neu != self.bm:
                    self.befehle.append(neu)
                self.bm = neu
                self.naechster += self.interval

    def http(self, methode, url, timeout):
        if self.weg:
            raise ConnectionRefusedError(111, 'Connection refused')
        self.t += self.spaet.get(methode, 0.0)
        self._fort()
        pfad = '/' + url.split('://', 1)[1].split('/', 1)[1]
        self.log.append((round(self.t, 2), methode, pfad))
        code, text = self._antwort(methode, pfad)
        self.t += self.langsam.get(methode, 0.0)
        if methode in self.haengt:
            raise TimeoutError('Antwort nach %.0f s nicht vollstaendig' % timeout)
        return code, text

    def _antwort(self, methode, pfad):
        if methode == 'GET' and pfad == '/api/state':
            pw = -self.laedt_w if self.laedt_w and self.bm == 'charge' else self.power
            if self.sonne_w and self.bm != 'charge':
                pw = 0 if self.bm == 'holdcharge' and self.sperre_wirkt else -self.sonne_w
            st = {'grid': {'power': self.netz + (self.laedt_w if self.bm == 'charge' else 0)}, 'loadpoints': self.lps,
                  'battery': {'power': pw, 'capacity': 13.4, 'soc': self.soc,
                              'devices': [{'name': 'battery', 'power': pw, 'capacity': 13.4, 'soc': self.soc, 'minSoc': 0, 'maxSoc': 100,
                                           'controllable': self.steuerbar, 'modes': list(self.modes) if self.steuerbar else []}]},
                  'batteryMode': self.bm, 'batteryGridChargeLimit': self.netzgrenze, 'batteryDischargeControl': self.entladesperre,
                  'optimizer': self.optimizer, 'optimizerAutomatic': self.automatik}
            if self.mit_interval:
                st['interval'] = self.interval
            if self.ext is not None:
                st['batteryModeExternal'] = self.ext
            if self._vorher is not None and self.t < self._vorher[0]:
                st.pop('batteryModeExternal', None)
                if self._vorher[1] is not None:
                    st['batteryModeExternal'] = self._vorher[1]
            return 200, json.dumps(st)
        if methode == 'POST' and pfad.startswith('/api/batterymode/'):
            m = pfad.rsplit('/', 1)[1]
            if self.post_code:
                return self.post_code, '{"error":"conflict"}'
            if m not in self.aufzahlung:
                return 400, '{"error":"%s does not belong to BatteryMode values"}' % m
            tot = self.fenster or (self.tot and self.ext not in (None, 'unknown'))
            self._vorher = (self.t + self.traege, self.ext) if self.traege else None
            self.ext = self.ersetzt or m
            self.tot = tot
            self.frist = None if tot else self.t + 60.0
            return 200, self.antwort if self.antwort is not None else str(self.aufzahlung.index(m))
        if methode == 'DELETE' and pfad == '/api/batterymode':
            self.loeschen_frist.append(self.frist is not None)
            self._vorher = (self.t + self.traege, self.ext) if self.traege else None
            if self.ext is not None:             # gemessen: auf einem frisch gestarteten evcc bewirkt DELETE nichts (Feld fehlt weiter)
                self.ext, self.frist, self.tot = 'unknown', None, False
            return 200, '0'
        return 404, '404 page not found'

    def schreibt(self):
        return [x for x in self.log if x[1] != 'GET']

    def bis_ablauf(self):
        """Uhr genau auf den Ablauf der laufenden Frist + 0.05 s stellen (noch vor dem naechsten Schritt, wenn der nicht zusammenfaellt)"""
        self.t = self.frist - 0.001
        self._fort()
        if self.frist <= self.naechster <= self.frist + 0.05:
            self.naechster += 0.1
        self.t = self.frist + 0.05
        self._fort()


# ---------------- Selbsttest ----------------

def _aelter(g):
    """ANTWORT_ALT_V1: derselbe Treiber an einem evcc bis 0.206, das jede Antwort in {"result": ...} packt"""
    http_ = g.http

    def http(methode, url, timeout):
        c, txt = http_(methode, url, timeout)
        return c, json.dumps({'result': json.loads(txt)}) if c == 200 else txt
    g.http = http
    return g


class _RahmenAttrappe(object):
    """EVCC_RAHMEN_V1: evcc-Site mit residualPower/prioritySoc und den Pflicht-Feldern (Antworten gemessen an 0.321.1 --demo, 19.12.2026)."""

    def __init__(self, residual=0.0, prio=0.0, optimierer=False):
        self.st = {'residualPower': residual, 'prioritySoc': prio, 'bufferSoc': 0, 'batteryDischargeControl': True, 'batteryGridChargeLimit': 0.2,
                   'optimizer': False, 'optimizerAutomatic': 'on' if optimierer else 'off',
                   'loadpoints': [{'title': 'Carport', 'mode': 'smart', 'connected': True, 'chargerFeatureHeating': False},
                                  {'title': 'Heat pump', 'mode': 'pv', 'connected': True, 'chargerFeatureHeating': True}]}
        self.post = []
        self.t = 1000.0
        self.verliere = 0
        self.tot = False
        self.fehl_auf = None   # ZP-Nr. 1: dieses Feld antwortet 500 (nichts gesetzt)

    def uhr(self):
        return self.t

    def schlaf(self, s):
        self.t += s

    def http(self, methode, url, timeout):
        if self.tot:
            raise ConnectionError('evcc weg')
        if methode == 'GET' and url.endswith('/api/state'):
            return 200, json.dumps(self.st)
        m = re.match(r'^.*/api/loadpoints/([12])/(smartcostlimit)(?:/(-?[0-9.]+))?$', url)   # PREISGRENZE_V1 (server/http.go 0.321.1: POST Wert, DELETE null; Antwort der neue Wert)
        if m and 'smartcostlimit' != self.fehl_auf:
            v = float(m.group(3)) if methode == 'POST' and m.group(3) else None
            if (methode == 'DELETE') == bool(m.group(3)) or methode == 'GET':
                return 405, ''
            self.st['loadpoints'][int(m.group(1)) - 1]['smartCostLimit'] = v
            self.post.append(('grenze' + m.group(1), v))
            if self.verliere > 0:
                self.verliere -= 1
                raise TimeoutError('Antwort verloren')
            return 200, json.dumps(v)
        m = re.match(r'^.*/api/(residualpower|prioritysoc|batterydischargecontrol|batterygridchargelimit)(?:/(-?[0-9.]+|true|false))?$', url)
        if not m:
            return 500 if self.fehl_auf else 404, ''
        k, v = m.group(1), m.group(2)
        if k == self.fehl_auf:
            return 500, ''
        if k == 'prioritysoc' and v is not None and self.st.get('bufferSoc') and float(v) > float(self.st['bufferSoc']):
            return 400, '{"error": "priority soc must be smaller or equal than buffer soc"}'   # wie evcc 0.321.1
        feld = {'residualpower': 'residualPower', 'prioritysoc': 'prioritySoc', 'batterydischargecontrol': 'batteryDischargeControl',
                'batterygridchargelimit': 'batteryGridChargeLimit'}[k]
        if methode == 'DELETE' and k == 'batterygridchargelimit':
            self.st[feld] = None
        elif methode == 'POST' and v is not None:
            self.st[feld] = (v == 'true') if k == 'batterydischargecontrol' else float(v)
        else:
            return 405, ''
        self.post.append((k, self.st[feld]))
        if self.verliere > 0:
            self.verliere -= 1
            raise TimeoutError('Antwort verloren')
        return 200, json.dumps(self.st[feld])


class _WaermeAttrappe(object):
    """EVCC_WAERME_V1: evcc mit Waerme-Ladepunkt(en) (Antwortform von POST loadpoints/<n>/mode gemessen an 0.321.1 --demo: der Modus als JSON-Text)."""

    def __init__(self, modus='off', zwei=False, netz=0.0):
        self.st = {'grid': {'power': netz}, 'loadpoints': [{'title': 'Carport', 'mode': 'smart', 'chargerFeatureHeating': False},
                                                           {'title': 'Heat pump', 'mode': modus, 'chargerFeatureHeating': True}]}
        if zwei:
            self.st['loadpoints'].append({'title': 'Heizstab', 'mode': 'off', 'chargerFeatureHeating': True})
        self.post = []
        self.t = 1000.0
        self.verliere = 0

    def uhr(self):
        return self.t

    def schlaf(self, s):
        self.t += s

    def http(self, methode, url, timeout):
        if methode == 'GET' and url.endswith('/api/state'):
            return 200, json.dumps(self.st)
        m = re.match(r'^.*/api/loadpoints/([0-9]+)/mode/([a-z]+)$', url)
        if methode != 'POST' or not m or not 1 <= int(m.group(1)) <= len(self.st['loadpoints']):
            return 404, ''
        self.st['loadpoints'][int(m.group(1)) - 1]['mode'] = m.group(2)
        self.post.append((int(m.group(1)), m.group(2)))
        if self.verliere > 0:
            self.verliere -= 1
            raise TimeoutError('Antwort verloren')
        return 200, json.dumps(m.group(2))


def _selbsttest_waerme(chk, tmp, t):   # EVCC_WAERME_V1
    sw = {'name': 'sg_ready', 'platz': 'waermepumpe', 'steller': 'evcc', 'normal': {'wort': 'normal', 'zusatz': {}, 'text': 'Geraet regelt selbst'},
          'schutz': [{'name': 'stopp_bei_netzbezug', 'text': 't'}, {'name': 'mindestlauf', 'text': 't'}, {'name': 'totmann_schalter', 'text': 't'}],
          'hand_pause_s': 900}

    class _Ohne(object):
        def nicht_scharf(self):
            return {}

    ap = os.path.join(tmp, 'absicht_waerme.json')
    letzte = [None]

    def absicht(wort, dt_s=0, **zs):   # die Absicht ist frisch zur Zeit des naechsten Laufs (lauf stempelt sie neu)
        letzte[0] = (wort, zs)
        z = {'ab': rahmen.iso(t - rahmen._dt.timedelta(minutes=5)), 'bis': rahmen.iso(t + rahmen._dt.timedelta(hours=3)), 'wort': wort, 'zusatz': zs}
        rahmen.atomar(ap, {'fassung': 'ABSICHT_V1', 'verteiler': 'VERTEILER_V145', 'stand': rahmen.iso(t + rahmen._dt.timedelta(seconds=dt_s)), 'status': 'OK',
                           'plan_status': 'OK', 'stellwege': {'sg_ready': {'platz': 'waermepumpe', 'status': 'OK', 'zusatz': {'startschranke_c': 45.0, 'akku_untergrenze_pct': 20}, 'zeilen': [z]}}})

    def neu(totmann=True, lp_nr=None, **kw):
        o = tempfile.mkdtemp(dir=tmp)
        os.makedirs(os.path.join(o, 'sg_ready')); open(os.path.join(o, 'sg_ready', rahmen.MARKER), 'w').close()
        f = _WaermeAttrappe(**kw)
        g = EvccWaerme('http://127.0.0.1:7070', lp_nr=lp_nr, http=f.http, uhr=f.uhr, schlaf=f.schlaf, mono=f.uhr, totmann_aussen=totmann)
        return f, g, o

    def lauf(f, g, o, dt_s=0):
        f.t = 1000.0 + dt_s
        absicht(letzte[0][0], dt_s, **letzte[0][1])
        return rahmen.lauf('sg_ready', g, True, sw, g.schutz(), o, ap, t + rahmen._dt.timedelta(seconds=dt_s), anlage_mod=_Ohne())

    from basis import wp_ha as wh_
    f_ = EvccWaerme('http://127.0.0.1:7070').faehigkeiten()
    fehlen_ = sorted((set(wh_.AUSKUNFT) - set(f_['auskunft'])) | (set(x_ for x_ in wh_.ZUSAETZE if not x_.startswith('leistung_')) - set(f_['zusaetze'])))
    chk('WAERME_STELLT_V1 der evcc-Treiber versteht jeden Zusatz, den der Plan an sg_ready schreibt, wie wp_ha (ohne die Leistung, die nur dessen Griff kennt): fehlen %s' % fehlen_, not fehlen_)
    chk('WAERME_WAECHTER_V1 Totmann aussen ab Paket 24 an (Waechter in HA)', EvccWaerme('http://127.0.0.1:7070').totmann_aussen is True)
    # W1 ohne Totmann ausserhalb: frei -> Schutz totmann_schalter, nie now
    f, g, o = neu(totmann=False)
    absicht('frei', netz_erlaubt=True)
    e = lauf(f, g, o)
    chk('W1 ohne Totmann aussen: frei stellt nie now (%s, %s)' % (f.post, e.get('status')), f.post == [] and 'totmann' in json.dumps(e, ensure_ascii=True))
    # W2 mit Totmann: frei -> now am Waerme-Ladepunkt 2
    f, g, o = neu()
    absicht('frei', netz_erlaubt=True)
    e = lauf(f, g, o)
    chk('W2 frei -> Ladepunkt 2 now (%s, %s)' % (f.post, e.get('status')), f.post == [(2, 'now')] and str(e.get('status')).startswith('OK'))
    e = lauf(f, g, o, 30)
    chk('W2b steht -> nichts gesendet (%s)' % e.get('status'), f.post == [(2, 'now')])
    f, g, o = neu()
    _aelter(g)
    absicht('frei', netz_erlaubt=True)
    e = lauf(f, g, o)
    chk('W2c ANTWORT_ALT_V1: evcc bis 0.206, dasselbe now und kein Fehler (%s, %s)' % (f.post, e.get('status')), f.post == [(2, 'now')] and str(e.get('status')).startswith('OK'))
    # STOPP_ZURUECK_V1: haelt die App an, geht ihr now einmal auf off; ein now des Menschen bleibt
    def ohne_zeile():   # der gute Plan nennt den Stellweg nicht
        p_ = json.load(open(ap, encoding='utf-8'))
        p_['stellwege'] = {}
        rahmen.atomar(ap, p_)
    absicht('frei', netz_erlaubt=True)
    f, g, o = neu()
    lauf(f, g, o)
    f.st['loadpoints'][1]['optimizerControlled'] = True
    e = lauf(f, g, o, 60)
    chk('STOPP_ZURUECK_V1 Waerme: im Mindestlauf bleibt sie an (%s, %s)' % (f.post, e.get('status')), f.post == [(2, 'now')] and str(e.get('status')).startswith('STOPP'))
    e = lauf(f, g, o, 1860)
    chk('STOPP_ZURUECK_V1 Waerme: zweiter Schreiber, waehrend unser now steht -> STOPP und nach dem Mindestlauf off (%s, %s)' % (f.post, e.get('status')), f.post == [(2, 'now'), (2, 'off')] and str(e.get('status')).startswith('STOPP') and 'zurueckgenommen' in json.dumps(e['meldungen']) and str((e.get('schreiben') or {}).get('text')).endswith(' -> off'))
    f.st['loadpoints'][1]['mode'] = 'now'   # jetzt stellt es der andere
    e = lauf(f, g, o, 1920); lauf(f, g, o, 3900)
    chk('STOPP_ZURUECK_V1 Waerme: nur einmal, das now des anderen bleibt (%s, %s)' % (f.post, e.get('status')), len(f.post) == 2 and str(e.get('status')).startswith('STOPP'))
    f, g, o = neu(modus='now')
    f.st['loadpoints'][1]['optimizerControlled'] = True
    lauf(f, g, o); lauf(f, g, o, 1860)
    chk('STOPP_ZURUECK_V1 Waerme: ein now des Menschen bleibt (%s)' % f.post, f.post == [])
    f, g, o = neu()
    lauf(f, g, o)
    f.st['loadpoints'][1]['optimizerControlled'] = True
    h_, f_weg = g.http, []
    g.http = lambda m_, u_, t_: (f_weg.append(u_), (500, ''))[1] if m_ == 'POST' else h_(m_, u_, t_)
    e = lauf(f, g, o, 1860)
    g.http = h_
    lauf(f, g, o, 1920)
    chk('STOPP_ZURUECK_V1 Waerme: evcc nimmt off nicht an -> gemeldet, im naechsten Lauf noch einmal (%s, %s)' % (f.post, e['meldungen']), len(f_weg) == 1 and 'nicht zurueckgenommen' in json.dumps(e['meldungen']) and f.post == [(2, 'now'), (2, 'off')])
    f, g, o = neu()
    lauf(f, g, o)

    def lauf_ohne(dt_s):
        f.t = 1000.0 + dt_s
        absicht('frei', dt_s, netz_erlaubt=True); ohne_zeile()
        return rahmen.lauf('sg_ready', g, True, sw, g.schutz(), o, ap, t + rahmen._dt.timedelta(seconds=dt_s), anlage_mod=_Ohne())
    e = lauf_ohne(1860)
    chk('STOPP_ZURUECK_V1 Waerme: der Plan nennt sie nicht -> off (%s, %s)' % (f.post, e.get('status')), f.post == [(2, 'now'), (2, 'off')] and str(e.get('status')).startswith('NICHT GESTELLT'))
    f, g, o = neu()
    for k_ in range(60):   # der Plan nennt sie jede zweite Minute nicht
        lauf_ohne(60 * k_) if k_ % 2 else lauf(f, g, o, 60 * k_)
    chk('STOPP_ZURUECK_V1 Waerme: der Grund kommt und geht eine Stunde lang -> sie taktet nicht (%s)' % f.post, len(f.post) <= 4)
    f, g, o = neu()
    lauf(f, g, o)
    g.http = lambda m_, u_, t_, h2_=g.http: (500, '') if m_ == 'POST' else h2_(m_, u_, t_)
    e = lauf_ohne(1860)
    chk('STOPP_ZURUECK_V1 Waerme: nicht zurueckgenommen und sonst still -> FEHLER (%s)' % e.get('status'), str(e.get('status')).startswith('FEHLER: nicht zurueckgenommen') and 'NICHT GESTELLT' in str(e.get('status')))
    f, g, o = neu()
    lauf(f, g, o)
    f.verliere = 1
    lauf_ohne(1860)
    e = lauf(f, g, o, 1920)
    chk('STOPP_ZURUECK_V1 Waerme: Antwort auf unser off verloren -> keine Hand, der Plan geht weiter (%s, %s)' % (f.post, e.get('status')), f.post == [(2, 'now'), (2, 'off'), (2, 'now')] and str(e.get('status')).startswith('OK'))
    f, g, o = neu()
    lauf(f, g, o)
    h_ = g.http
    g.http = lambda m_, u_, t_: (500, '') if m_ == 'POST' else h_(m_, u_, t_)
    lauf_ohne(1860)
    g.http = h_
    f.st['loadpoints'][1]['mode'] = 'off'   # ein Mensch
    e = lauf(f, g, o, 1920)
    chk('STOPP_ZURUECK_V1 Waerme: evcc lehnt unser off ab, dann schaltet ein Mensch aus -> seine Pause gilt (%s, %s)' % (f.post, e.get('status')), f.post == [(2, 'now')] and str(e.get('status')).startswith('PAUSE'))
    f, g, o = neu(totmann=False)
    f.st['loadpoints'][1]['mode'] = 'now'
    rahmen.atomar(os.path.join(o, 'sg_ready', 'zustand.json'), {'waerme': {'wir': 'now', 'seit': 990.0, 'nr': 2, 'titel': 'Heat pump'}})
    lauf_ohne(0)
    chk('STOPP_ZURUECK_V1 Waerme: ohne den Waechter in Home Assistant gleich off (%s)' % f.post, f.post == [(2, 'off')])
    f, g, o = neu()
    lauf(f, g, o)
    f.st['loadpoints'][1]['optimizerControlled'] = True
    f.t = 2860.0
    e = rahmen.lauf('sg_ready', g, False, sw, g.schutz(), o, ap, t, anlage_mod=_Ohne())
    chk('STOPP_ZURUECK_V1 Waerme: im Schatten nichts gesendet (%s, %s)' % (f.post, e.get('status')), f.post == [(2, 'now')])
    g.ablage = os.path.join(o, 'sg_ready')
    from basis import treiber_entity as te_z
    alt_z, te_z.test_sperre = te_z.test_sperre, lambda *_a: (True, 'Schalt-Test laeuft')
    try:
        e = lauf(f, g, o, 1860)
    finally:
        te_z.test_sperre = alt_z
    chk('STOPP_ZURUECK_V1 Waerme: waehrend eines Schalt-Tests nichts gesendet (%s, %s)' % (f.post, e.get('status')), f.post == [(2, 'now')] and 'Schalt-Test' in str(e.get('status')))
    f, g, o = neu()
    absicht('frei', netz_erlaubt=True)
    lauf(f, g, o)
    # W3 Mindestlauf: normal vor 30 min haelt now, danach off
    absicht('normal')
    lauf(f, g, o, 600)
    chk('W3 normal nach 10 min -> haelt now (Mindestlauf) (%s)' % f.post, f.post == [(2, 'now')])
    lauf(f, g, o, 1900)
    chk('W3b normal nach 31 min -> off (%s)' % f.post, f.post == [(2, 'now'), (2, 'off')])
    # W4 Netzbezug zweimal ueber der Schwelle, Zeile ohne Netz -> off auch im Mindestlauf
    f, g, o = neu()
    absicht('frei')
    lauf(f, g, o)
    f.st['grid']['power'] = 900.0
    lauf(f, g, o, 60)
    chk('W4a einmal Netzbezug -> haelt (%s)' % f.post, f.post == [(2, 'now')])
    e = lauf(f, g, o, 120)
    chk('W4 zweimal Netzbezug -> off trotz Mindestlauf (%s, %s)' % (f.post, e.get('status')), f.post == [(2, 'now'), (2, 'off')])
    f, g, o = neu(netz=900.0)
    absicht('frei', netz_erlaubt=True)
    lauf(f, g, o); lauf(f, g, o, 60)
    chk('W4b netz_erlaubt -> bleibt now (%s)' % f.post, f.post == [(2, 'now')])
    f, g, o = neu()
    f.st['grid'] = {}
    absicht('frei')
    lauf(f, g, o)
    chk('W4c Netz unlesbar, Zeile ohne Netz -> kein now (%s)' % f.post, f.post == [])
    # START_SONNE_V1: schwelle_w ist die Einspeisung vor dem Start, nie ein erlaubter Netzbezug
    def sonne(vor, nach, zs, minuten=46, ab=2, akku=None, **kw):   # -> (Modus je Minute, letzter Lauf, Attrappe, Treiber, Ordner)
        f, g, o = neu(netz=vor, **kw)
        if akku is not None:
            f.st.update(akku)
        absicht('frei', **zs)
        v = []
        for i_ in range(minuten):
            if i_ >= ab:
                f.st['grid']['power'] = nach
            e = lauf(f, g, o, 60 * i_)
            v.append(f.st['loadpoints'][1]['mode'])
        return v, str(e.get('status')), f, g, o
    OHNE = {'netz_erlaubt': False}
    for was, vor, nach, sw_, an_, st_ in (('Wolke, 1500 W Bezug', -2500.0, 1500.0, 2000, 3, 'Einspeisung -1500 W unter der Schwelle 2000 W'), ('ohne Schwelle', -2500.0, 1500.0, None, 3, 'Netzbezug 1500 W ueber 200 W'),
                                          ('2100 W Bezug', -2500.0, 2100.0, 2000, 3, 'Einspeisung -2100 W'), ('schon vorher 1500 W Bezug', 1500.0, 1500.0, 2000, 0, 'Einspeisung -1500 W'),
                                          ('aus dem Akku, 60 W Bezug', 0.0, 60.0, 0, 46, 'OK: steht'), ('die Sonne reicht nicht', -1900.0, -1900.0, 2000, 0, 'Einspeisung 1900 W unter der Schwelle 2000 W'),
                                          ('laeuft: die Schwelle gilt nur vor dem Start', -2500.0, 150.0, 2000, 46, 'OK: steht'), ('die Sonne kommt', 300.0, -2000.0, 2000, 44, 'OK: steht'),
                                          ('Netz unlesbar', None, None, 2000, 0, 'Netzleistung nicht lesbar')):
        v, e, f = sonne(vor, nach, dict(OHNE, **({} if sw_ is None else {'schwelle_w': sw_})))[:3]
        chk('START_SONNE_V1 %s: %d von 46 Minuten an (%s, %s)' % (was, v.count('now'), f.post, e), v.count('now') == an_ and st_ in e and len(f.post) == (0 if not an_ else 1 if an_ > 3 else 2))
    AK = lambda w_: {'battery': {'power': w_, 'soc': 50}}
    for was, netz_, akku_, an_, st_ in (('der Akku laedt 3000 W', (0.0, 0.0), AK(-3000.0), 46, 'OK: steht'), ('der Akku laedt nur 1000 W', (0.0, 0.0), AK(-1000.0), 0, 'Einspeisung 1000 W unter der Schwelle 2000 W'),
                                        ('der Akku laedt 5000 W aus dem Netz', (5000.0, 5000.0), AK(-5000.0), 0, 'Einspeisung 0 W'), ('der Akku gibt 3000 W ab', (0.0, 0.0), AK(3000.0), 0, 'Einspeisung 0 W'),
                                        ('der Akku gibt 3000 W ab, davon 1900 ins Netz', (-1900.0, -1900.0), AK(3000.0), 0, 'Einspeisung 1900 W'), ('der Akku laedt 3000 W, dann 1500 W Bezug', (0.0, 1500.0), AK(-3000.0), 3, None),
                                        ('evcc nennt den Akku in der alten Form', (0.0, 0.0), {'batteryPower': -3000.0}, 46, 'OK: steht'), ('Akku ohne Wert', (-2500.0, -2500.0), AK(None), 46, 'OK: steht')):
        v, e, f = sonne(netz_[0], netz_[1], dict(OHNE, schwelle_w=2000), akku=akku_)[:3]
        chk('START_SONNE_V1 %s: %d von 46 Minuten an (%s, %s)' % (was, v.count('now'), f.post, e), v.count('now') == an_ and (st_ or '') in e)
    f, g, o = neu(netz=-2500.0)
    absicht('frei', schwelle_w=2000, **OHNE)
    lauf(f, g, o)
    f.st['grid'] = {}
    e = lauf(f, g, o, 60)
    chk('W4g die Netzleistung verschwindet, waehrend sie laeuft -> off (%s, %s)' % (f.post, e.get('status')), f.post == [(2, 'now'), (2, 'off')])
    v, e, f = sonne(1500.0, 1500.0, {'netz_erlaubt': True, 'schwelle_w': 2000})[:3]
    chk('START_SONNE_V1 mit erlaubtem Netz wartet sie nicht (%s)' % f.post, v.count('now') == 46)
    v, e, f, g, o = sonne(-2500.0, -2500.0, dict(OHNE, schwelle_w=2000), 3)
    absicht('normal')
    f.st['grid']['power'] = 0.0
    lauf(f, g, o, 600); n_ = list(f.post); lauf(f, g, o, 1900)
    chk('START_SONNE_V1 der Mindestlauf bleibt (%s)' % f.post, n_ == [(2, 'now')] and f.post == [(2, 'now'), (2, 'off')])
    v, e, f, g, o = sonne(-2500.0, -2500.0, dict(OHNE, schwelle_w=2000), 3)
    f.st['loadpoints'][1]['mode'] = 'off'   # ein Mensch
    f.st['grid']['power'] = 500.0
    e = [str(lauf(f, g, o, x_).get('status')) for x_ in (180, 960, 1200)]
    chk('START_SONNE_V1 die Pause des Menschen gilt weiter, danach zaehlt die Sonne (%s, %s)' % (f.post, e), f.post == [(2, 'now')] and [x_[:9] for x_ in e] == ['PAUSE: Ha', 'PAUSE: Ha', 'ABGELEHNT'])
    v, e, f = sonne(500.0, 500.0, dict(OHNE, schwelle_w=2000), 1, totmann=False)[:3]
    chk('START_SONNE_V1 ohne den Waechter in Home Assistant nennt sie den Waechter, nicht die Sonne (%s)' % e, f.post == [] and 'Start wartet' not in e)
    f, g, o = neu(modus='now', netz=1500.0)
    absicht('frei', schwelle_w=2000, **OHNE)
    lauf(f, g, o); lauf(f, g, o, 60); lauf(f, g, o, 120)
    chk('START_SONNE_V1 ein now des Menschen bleibt auch bei Bezug (%s)' % f.post, f.post == [])
    f, g, o = neu(netz=-2500.0)
    absicht('frei', schwelle_w='x', **OHNE)
    e = lauf(f, g, o)
    chk('START_SONNE_V1 eine Schwelle ohne Zahl startet nichts (%s)' % e.get('status'), f.post == [] and 'keine Leistung' in str(e.get('status')))
    # W5 Hand: der Mensch stellt off, waehrend wir now halten -> Pause, kein neues now
    f, g, o = neu()
    absicht('frei', netz_erlaubt=True)
    lauf(f, g, o)
    f.st['loadpoints'][1]['mode'] = 'off'
    e = lauf(f, g, o, 60)
    chk('W5 Hand -> PAUSE, kein now (%s, %s)' % (f.post, e.get('status')), f.post == [(2, 'now')] and str(e.get('status')).startswith('PAUSE'))
    # W5c WAERME_LUECKE_V1: der Treiber stand > 300 s, der Waechter stellte off -> keine Hand, der Plan darf wieder now
    f, g, o = neu()
    absicht('frei', netz_erlaubt=True)
    lauf(f, g, o)
    f.st['loadpoints'][1]['mode'] = 'off'
    e = lauf(f, g, o, 400)
    chk('W5c nach Luecke 400 s: off war der Waechter -> keine Hand, wieder now (%s, %s)' % (f.post, e.get('status')),
        f.post == [(2, 'now'), (2, 'now')] and not str(e.get('status')).startswith('PAUSE'))
    # W6 evcc regelt selbst (pv) -> zweiter Schreiber, nichts
    f, g, o = neu(modus='pv')
    absicht('frei', netz_erlaubt=True)
    e = lauf(f, g, o)
    chk('W6 Modus pv ohne uns -> STOPP zweiter Schreiber (%s, %s)' % (f.post, e.get('status')), f.post == [] and str(e.get('status')).startswith('STOPP'))
    chk('W6b fremder Modus pv -> kein Ziel, auch ohne den Rahmen davor', g._ziele({'wort': 'normal'}, {'roh': {'modus': 'pv', 'nr': 2}}, {'waerme': {}}) == {}
        and g._ziele({'wort': 'frei'}, {'roh': {'modus': 'minpv', 'nr': 2}}, {'waerme': {}}) == {})
    # W7 ein now des Menschen bleibt bei normal
    f, g, o = neu(modus='now')
    absicht('normal')
    e = lauf(f, g, o)
    chk('W7 now des Menschen bei normal -> nicht angefasst (%s)' % f.post, f.post == [])
    # W8 gesperrt -> off mit Hinweis
    f, g, o = neu()
    absicht('frei', netz_erlaubt=True)
    lauf(f, g, o)
    absicht('gesperrt')
    e = lauf(f, g, o, 1900)
    chk('W8 gesperrt -> off, Hinweis Sperren geht nicht (%s)' % f.post, f.post == [(2, 'now'), (2, 'off')] and 'Sperren geht' in json.dumps(e, ensure_ascii=True))
    # W9 zwei Waerme-Ladepunkte: ohne Nummer Fehler, mit Nummer der richtige
    f, g, o = neu(zwei=True)
    absicht('frei', netz_erlaubt=True)
    e = lauf(f, g, o)
    chk('W9 zwei Waerme-Ladepunkte ohne Nummer -> nichts (%s, %s)' % (f.post, e.get('status')), f.post == [] and not str(e.get('status')).startswith('OK'))
    f, g, o = neu(zwei=True, lp_nr=3)
    absicht('frei', netz_erlaubt=True)
    lauf(f, g, o)
    chk('W9b Nummer 3 -> Ladepunkt 3 now (%s)' % f.post, f.post == [(3, 'now')])
    # W9c EVCC_WELCHER_V1: der beim Uebernehmen gewaehlte Name -- nur dieser Eintrag, nie der andere; der Name wandert mit, wenn sich die Reihenfolge aendert
    for name, alle, soll, wort in (('Heizstab', None, [(3, 'now')], None), ('Heat pump', None, [(2, 'now')], None), ('Ladepunkt 2', ['', 'Heizstab'], [], 'fehlt der Waermeerzeuger "Ladepunkt 2"'), ('Heizstab', ['', 'Heizstab'], [(3, 'now')], None),
                                   ('Heizstab', ['Heizstab', 'Heat  pump '], [(2, 'now')], None), ('Heat pump', ['Heizstab', ' Heat  pump '], [(3, 'now')], None),
                                   ('Therme', None, [], 'fehlt der Waermeerzeuger "Therme"'), ('Heizstab', ['Heizstab', 'Heizstab'], [], 'zwei Waermeerzeuger "Heizstab"'), (None, None, [], '2 Waermeerzeuger'), (None, ['', 'Heizstab'], [], 'einen eigenen Namen'), (None, ['a', 'a'], [], 'einen eigenen Namen')):
        f, g, o = neu(zwei=True)
        g.gewaehlt = lambda n_=name: n_
        for lp_, t_ in zip(f.st['loadpoints'][1:], alle or ()):
            lp_['title'] = t_
        absicht('frei', netz_erlaubt=True)
        e = lauf(f, g, o)
        chk('W9c gewaehlt %r unter %s -> %s (%s, %s)' % (name, alle, soll, f.post, str(e.get('grund') or e.get('fehler') or e.get('status'))[:160]), f.post == soll and (wort is None or wort in json.dumps(e, ensure_ascii=False).replace('\\"', '"')))
    lang_ = 'Luft-Wasser-Waermepumpe im Keller hinten links neben der Treppe'
    for titel_, alt_t in (([lang_, lang_], None), (['a', 'b'], None), (['a', None], None), ([lang_], 'Heat pump')):   # der Systemcheck zeigt hinter "Geraet nicht lesbar: RuntimeError: " 100 Zeichen
        g = EvccWaerme('http://127.0.0.1:7070')
        g.gewaehlt = lambda n_=(None if None in titel_ or alt_t else lang_): n_
        st_ = {'loadpoints': [{'title': t_, 'mode': 'now', 'chargerFeatureHeating': True} for t_ in titel_]}
        for z_ in ({'nr': 1, 'titel': alt_t} if alt_t else {}, {'nr': 9, 'titel': 'x', 'wir': 'now'}):
            try:
                g._waehle(st_, z_)
                x_ = 'kein Fehler'
            except RuntimeError as ex_:
                x_ = str(ex_)
            chk('W9g der Satz passt in den Systemcheck: %d Zeichen, %s' % (len(x_), x_), ('bitte' in x_ or 'fragt die Einrichtung' in x_) and len(x_) <= 100 and ' -- ' not in x_)
    f, g, o = neu()
    g.gewaehlt = lambda: 'Therme'
    absicht('frei', netz_erlaubt=True)
    lauf(f, g, o)
    chk('W9d nur noch ein anderer Waermeerzeuger da -> nichts (%s)' % f.post, f.post == [])
    f, g, o = neu(zwei=True, lp_nr=3)
    g.gewaehlt = lambda: 'Heat pump'
    absicht('frei', netz_erlaubt=True)
    lauf(f, g, o)
    chk('W9e die Nummer aus dem Aufruf geht vor (%s)' % f.post, f.post == [(3, 'now')])
    from basis import anlage as an_
    alt_ = an_.dinge
    try:
        for D_, soll in (([{'platz': 'waermepumpe', 'kennwerte': {'evcc_name': ' Heat  pump '}}, {'platz': 'heizstab', 'kennwerte': {'evcc_name': 'x'}}], 'Heat pump'), ([{'platz': 'waermepumpe', 'kennwerte': {}}], None),
                         ([{'platz': 'waermepumpe'}], None), ([], None), (None, None)):
            an_.dinge = lambda d_=D_: d_
            chk('W9f waerme_gewaehlt %s -> %r' % (D_, soll), waerme_gewaehlt() == soll)
    finally:
        an_.dinge = alt_
    # W10 beenden: nur unser now -> off
    f, g, o = neu()
    absicht('frei', netz_erlaubt=True)
    lauf(f, g, o)
    rahmen.beenden('sg_ready', g, True, sw, o, anlage_mod=_Ohne())
    chk('W10 beenden -> off (%s)' % f.post, f.post == [(2, 'now'), (2, 'off')])
    f, g, o = neu(modus='now')
    absicht('normal')
    lauf(f, g, o)
    rahmen.beenden('sg_ready', g, True, sw, o, anlage_mod=_Ohne())
    chk('W10b beenden laesst ein fremdes now stehen (%s)' % f.post, f.post == [])
    f, g, o = neu()
    absicht('frei', netz_erlaubt=True)
    lauf(f, g, o)
    f.st['loadpoints'][1]['mode'] = 'pv'
    rahmen.beenden('sg_ready', g, True, sw, o, anlage_mod=_Ohne())
    chk('W10c beenden nach Hand (pv) -> nichts gesendet (%s)' % f.post, f.post == [(2, 'now')])
    # W11 Antwort verloren -> unser now erkannt, kein Hand, normal nach Mindestlauf -> off
    f, g, o = neu()
    f.verliere = 1
    absicht('frei', netz_erlaubt=True)
    lauf(f, g, o)
    absicht('normal')
    e = lauf(f, g, o, 1900)
    chk('W11 Antwort verloren -> unser now, spaeter off (%s, %s)' % (f.post, e.get('status')), f.post == [(2, 'now'), (2, 'off')])
    # W1b ZP-Nr. 2: Schutzliste ohne totmann_schalter -> trotzdem nie now
    f, g, o = neu(totmann=False)
    absicht('frei', netz_erlaubt=True)
    f.t = 1000.0
    rahmen.lauf('sg_ready', g, True, dict(sw, schutz=[]), g.schutz(), o, ap, t, anlage_mod=_Ohne())
    chk('W1b ohne Totmann, Schutzliste leer -> nie now (%s)' % f.post, f.post == [])
    # W3c ZP-Nr. 3: Normalzustand (Not-Aus, Absicht alt) haelt den Mindestlauf nicht
    alt_m = os.environ.get('TREIBER_MOTOR_ORDNER')
    os.environ['TREIBER_MOTOR_ORDNER'] = mo_ = tempfile.mkdtemp(dir=tmp)
    rahmen.atomar(os.path.join(mo_, 'not_aus.json'), {'fassung': 'NOT_AUS_V1', 'seit': '2026-12-24T01:00:00+01:00', 'von': 'x', 'art': 'nur_zeigen'})
    try:
        g3_ = neu()[1]
        z3_ = [g3_._ziele({'wort': 'normal', 'quelle': 'Normalzustand'}, {'roh': {'modus': 'now', 'nr': 2}}, {'waerme': {'wir': 'now', 'seit': g3_.uhr() - s_}}) for s_ in (120.0, WAERME_MIN_LAUF_S + 1, -7200.0)]
    finally:
        os.environ.pop('TREIBER_MOTOR_ORDNER')
        if alt_m is not None:
            os.environ['TREIBER_MOTOR_ORDNER'] = alt_m
    chk('W3d NUR_ZEIGEN_V1: angehalten nach 2 min -> der Lauf endet erst nach dem Mindestlauf (%s)' % z3_, z3_ == [{}, {'modus': 'off'}, {'modus': 'off'}])
    chk('W3c Normalzustand -> off trotz Mindestlauf', g._ziele({'wort': 'normal', 'quelle': 'Normalzustand'}, {'roh': {'modus': 'now', 'nr': 2}}, {'waerme': {'wir': 'now', 'seit': f.t}})
        == {'modus': 'off'})
    # W4d ZP-Nr. 9: nach einem Netzbezug-Stopp 15 min kein neues now
    f, g, o = neu()
    absicht('frei')
    lauf(f, g, o)
    f.st['grid']['power'] = 900.0
    lauf(f, g, o, 60); lauf(f, g, o, 120)
    f.st['grid']['power'] = 0.0
    lauf(f, g, o, 180); lauf(f, g, o, 240)
    chk('W4d nach dem Stopp kein neues now (%s)' % f.post, f.post == [(2, 'now'), (2, 'off')])
    lauf(f, g, o, 1100); lauf(f, g, o, 1130)
    chk('W4e nach 15 min wieder now (%s)' % f.post, f.post == [(2, 'now'), (2, 'off'), (2, 'now')])
    # W4f ZP-Nr. 10: je Lauf ein neuer Prozess (--einmal) -- der Stopp greift trotzdem
    f, g, o = neu()
    absicht('frei')
    lauf(f, g, o)
    f.st['grid']['power'] = 900.0
    for i_ in (60, 120):
        g = EvccWaerme('http://127.0.0.1:7070', http=f.http, uhr=f.uhr, schlaf=f.schlaf, mono=f.uhr, totmann_aussen=True)
        lauf(f, g, o, i_)
    chk('W4f --einmal: zweimal Netzbezug -> off (%s)' % f.post, f.post == [(2, 'now'), (2, 'off')])
    # W5c FREMD_WIEDERHOLT_V1: zweimal von aussen auf off -> STOPP zweiter Schreiber
    f, g, o = neu()
    absicht('frei', netz_erlaubt=True)
    lauf(f, g, o)
    f.st['loadpoints'][1]['mode'] = 'off'
    lauf(f, g, o, 60)
    lauf(f, g, o, 1000)
    f.st['loadpoints'][1]['mode'] = 'off'
    e = lauf(f, g, o, 1100)
    chk('W5c zweimal von aussen -> STOPP (%s, %s)' % (f.post, e.get('status')), f.post == [(2, 'now'), (2, 'now')] and str(e.get('status')).startswith('STOPP'))
    # W5b ZP-Nr. 5: Ladepunkt-Nummer gewechselt -> Fehler, nichts gestellt
    f, g, o = neu()
    absicht('frei', netz_erlaubt=True)
    lauf(f, g, o)
    f.st['loadpoints'].insert(0, {'title': 'Neu', 'mode': 'off', 'chargerFeatureHeating': False})
    e = lauf(f, g, o, 60)
    chk('W5b derselbe Name an anderer Stelle -> es bleibt unserer (%s, %s)' % (f.post, e.get('status')), f.post == [(2, 'now')] and str(e.get('status')).startswith('OK'))
    absicht('normal')
    lauf(f, g, o, 2000)
    chk('W5b2 und wird dort ausgeschaltet (%s)' % f.post, f.post == [(2, 'now'), (3, 'off')])
    f, g, o = neu()
    absicht('frei', netz_erlaubt=True)
    lauf(f, g, o)
    f.st['loadpoints'][1]['title'] = 'Therme'
    e = lauf(f, g, o, 60)
    chk('W5b3 anderer Name, keiner gewaehlt -> erst geht unser now aus (%s, %s)' % (f.post, e.get('status')), f.post == [(2, 'now'), (2, 'off')] and str(e.get('status')).startswith('OK'))
    e = lauf(f, g, o, 120)
    chk('W5b3b dann FEHLER mit dem Ausweg (%s, %s)' % (f.post, e.get('status')), f.post == [(2, 'now'), (2, 'off')] and str(e.get('status')).startswith('FEHLER') and 'jetzt \\"Therme' in json.dumps(e))
    f, g, o = neu()
    absicht('normal')
    lauf(f, g, o)
    f.st['loadpoints'][1]['title'] = 'Therme'
    absicht('frei', netz_erlaubt=True)
    e = lauf(f, g, o, 60)
    chk('W5b4 dasselbe, ohne dass etwas von uns steht -> auch FEHLER: wer das ist, weiss nur der Mensch (%s, %s)' % (f.post, e.get('status')), f.post == [] and str(e.get('status')).startswith('FEHLER'))
    # W5d EVCC_WELCHER_V1: der Mensch waehlt einen anderen -- erst geht der bisherige aus, dann gilt der neue; ein now des Menschen bleibt
    zs_ = lambda o_: json.load(open(os.path.join(o_, 'sg_ready', 'zustand.json')))['waerme']

    def umzug(vorher, weg=None, titel=None):
        f_, g_, o_ = neu(zwei=True)
        g_.gewaehlt = lambda: 'Heat pump'
        absicht('frei', netz_erlaubt=True)
        if vorher:
            lauf(f_, g_, o_)
        else:
            absicht('normal'); lauf(f_, g_, o_); absicht('frei', netz_erlaubt=True)
        g_.gewaehlt = lambda: 'Heizstab'
        if weg:
            f_.st['loadpoints'][1]['mode'] = weg
        if titel:
            f_.st['loadpoints'][1]['title'] = titel
        return f_, g_, o_
    f, g, o = umzug(True)
    e = lauf(f, g, o, 60)
    chk('W5d unser now am bisherigen -> der geht zuerst aus, auch im Mindestlauf (%s, %s)' % (f.post, e.get('status')), f.post == [(2, 'now'), (2, 'off')] and str(e.get('status')).startswith('OK') and zs_(o)['nr'] == 2)
    lauf(f, g, o, 120)
    chk('W5d2 danach der neue (%s)' % f.post, f.post == [(2, 'now'), (2, 'off'), (3, 'now')] and zs_(o)['nr'] == 3 and zs_(o)['titel'] == 'Heizstab')
    f, g, o = umzug(True)
    rahmen.beenden('sg_ready', g, True, sw, o, anlage_mod=_Ohne())
    chk('W5d3 der Rueckzug schaltet den bisherigen aus (%s)' % f.post, f.post == [(2, 'now'), (2, 'off')])
    f, g, o = umzug(False, weg='now')
    lauf(f, g, o, 60)
    chk('W5d4 am bisherigen steht nichts von uns -> sein now bleibt, der neue gilt sofort (%s)' % f.post, f.post == [(3, 'now')])
    f, g, o = umzug(True)
    f.st['loadpoints'][2]['mode'] = 'now'
    e = lauf(f, g, o, 60)
    chk('W5d8 der neue laeuft schon von Hand -> geprueft wird der bisherige (%s, %s)' % (f.post, e.get('status')), f.post == [(2, 'now'), (2, 'off')] and str(e.get('status')).startswith('OK'))
    f, g, o = umzug(True, weg='off')
    lauf(f, g, o, 60)
    chk('W5d5 der bisherige ist schon aus -> der neue gilt sofort (%s, %s)' % (f.post, zs_(o).get('hand_bis')), f.post == [(2, 'now'), (3, 'now')] and not zs_(o).get('hand_bis'))
    f, g, o = umzug(True, titel='Umbenannt')
    lauf(f, g, o, 60)
    lauf(f, g, o, 120)
    chk('W5d6 der bisherige heisst jetzt anders -> an seiner Nummer erkannt, aus, dann der neue (%s)' % f.post, f.post == [(2, 'now'), (2, 'off'), (3, 'now')])
    f, g, o = umzug(True, titel='Umbenannt')
    f.st['loadpoints'].insert(0, {'title': 'Neu', 'mode': 'now', 'chargerFeatureHeating': False})
    e = lauf(f, g, o, 60)
    chk('W5d7 umbenannt und verschoben -> niemand weiss, wem das now gehoert, der Mensch schaltet aus (%s, %s)' % (f.post, e.get('status')), f.post == [(2, 'now')] and 'laufenden Waermeerzeuger in evcc ausschalten' in json.dumps(e))
    f.st['loadpoints'][2]['mode'] = 'off'
    lauf(f, g, o, 120)
    chk('W5d7b danach geht es von selbst weiter (%s)' % f.post, f.post == [(2, 'now'), (4, 'now')])
    # W5e Gegenleser: unser now steht, und in evcc aendert sich etwas -- es geht immer erst aus, dann kommt der Grund; auch im Rueckzug
    heiz_ = lambda t_, m_='off': {'title': t_, 'mode': m_, 'chargerFeatureHeating': True}

    def um_dazu(L):
        L.append(heiz_('Heizstab'))

    def um_gleich(L):
        L.append(heiz_('Heat pump'))

    def um_name(L):
        L[1]['title'] = 'Therme'

    def um_tausch(L):
        L[1]['title'] = 'Heizstab'; L.append(heiz_('Heat pump'))
    for wie, wahl, tun, danach in (('umbenannt', 'Heat pump', um_name, 'fehlt der Waermeerzeuger'), ('ohne Wahl, ein zweiter dazu', None, um_dazu, '2 Waermeerzeuger'), ('ein zweiter mit demselben Namen', 'Heat pump', um_gleich, 'heissen zwei'),
                                   ('gewaehlt ist einer, den es nicht gibt', 'Kessel', um_dazu, 'fehlt der Waermeerzeuger'), ('die Namen getauscht', 'Heat pump', um_tausch, None)):
        for rueckzug in (False, True):
            f, g, o = neu()
            g.gewaehlt = (lambda n_: lambda: n_)(None if wahl is None else 'Heat pump')
            absicht('frei', netz_erlaubt=True)
            lauf(f, g, o)
            tun(f.st['loadpoints']); g.gewaehlt = (lambda n_: lambda: n_)(wahl)
            if rueckzug:
                rahmen.beenden('sg_ready', g, True, sw, o, anlage_mod=_Ohne())
            else:
                lauf(f, g, o, 60)
            chk('W5e %s%s -> unser now geht aus (%s)' % (wie, ', Rueckzug' if rueckzug else '', f.post), f.post == [(2, 'now'), (2, 'off')])
        e = lauf(f, g, o, 120)
        chk('W5e danach %s (%s, %s)' % (danach or 'der richtige', f.post, e.get('status')), f.post[2:] == ([] if danach else [(3, 'now')]) and (danach is None or danach in json.dumps(e)))
    f, g, o = umzug(True)
    f.st['loadpoints'].insert(1, heiz_('Boiler', 'now'))
    lauf(f, g, o, 60)
    lauf(f, g, o, 120)
    chk('W5e3 anders gewaehlt und verschoben -> am Namen erkannt, der fremde an seiner alten Stelle bleibt an (%s)' % f.post, f.post == [(2, 'now'), (3, 'off'), (4, 'now')])
    # W5f Gegenleser: startet evcc nach einem Fehler, antwortet es bis zu 15 Minuten ohne Ladepunkte, ohne Merkmale oder ohne Modus -- unser now ist danach noch unseres
    for wie, luecke in (('ohne loadpoints', lambda s_: s_.pop('loadpoints')), ('Liste leer', lambda s_: s_.update(loadpoints=[])), ('ohne Merkmal', lambda s_: [x.pop('chargerFeatureHeating', None) for x in s_['loadpoints']]),
                        ('ohne Modus', lambda s_: [x.pop('mode', None) for x in s_['loadpoints']]), ('nur der andere', lambda s_: s_.update(loadpoints=[s_['loadpoints'][0], {'title': 'Auto 2', 'mode': 'off'}, heiz_('Boiler')])),
                        ('der andere, noch ohne Modus', lambda s_: s_.update(loadpoints=[s_['loadpoints'][0], dict(heiz_('Boiler'), mode='')]))):
        for wahl in ('Heat pump', None):
            f, g, o = neu()
            g.gewaehlt = (lambda n_: lambda: n_)(wahl)
            absicht('frei', netz_erlaubt=True)
            lauf(f, g, o)
            heil = json.loads(json.dumps(f.st))
            luecke(f.st)
            e = lauf(f, g, o, 60)
            mitte = list(f.post) if json.load(open(os.path.join(o, 'sg_ready', 'zustand.json'), encoding='utf-8'))['waerme'].get('wir') == 'now' else 'unser now vergessen, der Waechter wuesste nichts davon'
            f.st.clear(); f.st.update(heil)
            absicht('normal')
            lauf(f, g, o, 3600)
            chk('W5f evcc %s, Wahl %s -> danach geht unser now aus (%s, %s)' % (wie, wahl, f.post, str(e.get('grund') or e.get('fehler') or e.get('status'))[:90]), mitte == [(2, 'now')] and f.post == [(2, 'now'), (2, 'off')])
    # W5j Gegenleser: fehlt er ganz, gilt unser now nach einer Stunde als erledigt -- wer danach an seine Stelle kommt und vom Menschen eingeschaltet wird, bleibt an; kommt er selbst mit unserem now wieder, geht er aus. Solange evcc keine Ladepunkte nennt, erst nach drei Tagen
    for name, (wie, rest, wahl, stunden, bleibt) in ((n_, x_) for n_ in ('Boiler', 'Heat pump') for x_ in (('aus evcc entfernt', 1, None, 1.1, True), ('gerade erst entfernt', 1, None, 0.9, False), ('entfernt, mit Wahl', 1, 'Heat pump', 1.1, True), ('evcc startet seit zwei Tagen nicht', 0, None, 48, False), ('evcc nennt seit vier Tagen nichts', 0, None, 96, True))):
        f, g, o = neu()
        g.gewaehlt = (lambda n_: lambda: n_)(wahl)
        absicht('frei', netz_erlaubt=True)
        lauf(f, g, o)
        heil = json.loads(json.dumps(f.st['loadpoints']))
        f.st['loadpoints'] = heil[:rest]
        absicht('normal')
        lauf(f, g, o, 60)
        lauf(f, g, o, 60 + stunden * 1800)
        lauf(f, g, o, 60 + stunden * 3600)
        f.st['loadpoints'] = heil[:1] + [heiz_(name, 'now')]
        lauf(f, g, o, 120 + stunden * 3600)
        lauf(f, g, o, 180 + stunden * 3600)
        bleibt = bleibt and name == 'Boiler'
        chk('W5j %s, Wahl %s, dann laeuft dort %s -> %s (%s)' % (wie, wahl, name, 'das now danach bleibt' if bleibt else 'unser now geht aus', f.post), f.post == [(2, 'now')] + ([] if bleibt else [(2, 'off')]))
    # W5k ihm fehlt nur das Merkmal, und der Mensch waehlt derweil einen anderen: erst geht unseres aus
    f, g, o = neu(zwei=True)
    g.gewaehlt = lambda: 'Heat pump'
    absicht('frei', netz_erlaubt=True)
    lauf(f, g, o)
    f.st['loadpoints'][1].pop('chargerFeatureHeating')
    lauf(f, g, o, 60)
    g.gewaehlt = lambda: 'Heizstab'
    e = lauf(f, g, o, 120)
    mitte = list(f.post)
    f.st['loadpoints'][1]['chargerFeatureHeating'] = True
    lauf(f, g, o, 180)
    lauf(f, g, o, 240)
    chk('W5k ohne Merkmal, dann anders gewaehlt -> erst geht unseres aus (%s, %s)' % (f.post, e.get('status')), mitte == [(2, 'now')] and f.post == [(2, 'now'), (2, 'off'), (3, 'now')] and 'meldet noch nicht' in json.dumps(e))
    # W5l Gegenleser: in evcc deaktiviert -- der Platz bleibt ohne Modus und Merkmal, wieder aktiviert steht unser now noch da: es geht aus, auch nach Tagen und auch, wenn der Mensch derweil einen anderen waehlte (der laeuft gleich)
    for wahl, danach in (('Heat pump', None), (None, None), ('Heat pump', 'Heizstab')):
        f, g, o = neu(zwei=wahl is not None)
        g.gewaehlt = (lambda n_: lambda: n_)(wahl)
        absicht('frei', netz_erlaubt=True)
        lauf(f, g, o)
        unser = f.st['loadpoints'][1]
        f.st['loadpoints'][1] = {'name': 'lp-2', 'title': 'Heat pump', 'disabled': True}
        e = lauf(f, g, o, 60)
        if danach:
            g.gewaehlt = (lambda n_: lambda: n_)(danach)
            lauf(f, g, o, 120)
        absicht('normal')
        lauf(f, g, o, 7200)
        lauf(f, g, o, 4 * 86400)
        merkt = danach or json.load(open(os.path.join(o, 'sg_ready', 'zustand.json'), encoding='utf-8'))['waerme'].get('wir') == 'now'   # der Waechter braucht es, falls die App derweil steht
        f.st['loadpoints'][1] = unser
        lauf(f, g, o, 4 * 86400 + 60)
        lauf(f, g, o, 4 * 86400 + 120)
        x_ = json.dumps(e, ensure_ascii=False)
        chk('W5l deaktiviert, Wahl %s, danach %s -> unser now geht aus, sobald er wieder da ist (%s)' % (wahl, danach, f.post), merkt and '\\"Heat pump\\" ist in evcc deaktiviert' in x_ and f.post == [(2, 'now')] + ([(3, 'now'), (3, 'off')] if danach else []) + [(2, 'off')])
    # W5n Gegenleser: ein aelteres evcc nennt keinen Namen -- am Namen ist er nicht wiederzuerkennen, also bleibt unser now gemerkt
    f, g, o = neu()
    f.st['loadpoints'][1]['title'] = ''
    absicht('frei', netz_erlaubt=True)
    lauf(f, g, o)
    unser = f.st['loadpoints'].pop(1)
    absicht('normal')
    for t_ in (60, 3000, 7200):
        lauf(f, g, o, t_)
    f.st['loadpoints'].append(unser)
    lauf(f, g, o, 7260)
    chk('W5n ohne Namen, nach zwei Stunden wieder da -> unser now geht aus (%s)' % f.post, f.post == [(2, 'now'), (2, 'off')])
    # W5m Gegenleser: fehlte er, waehrend die App schon den anderen schaltet, und kommt er ausgeschaltet wieder, gehoert ein spaeteres now dort dem Menschen
    f, g, o = neu(zwei=True)
    g.gewaehlt = lambda: 'Heat pump'
    absicht('frei', netz_erlaubt=True)
    lauf(f, g, o)
    unser = dict(f.st['loadpoints'].pop(1), mode='off')
    g.gewaehlt = lambda: 'Heizstab'
    lauf(f, g, o, 60)
    f.st['loadpoints'].append(unser)
    lauf(f, g, o, 120)
    unser['mode'] = 'now'
    lauf(f, g, o, 180)
    absicht('normal')
    lauf(f, g, o, 7200)
    lauf(f, g, o, 7260)
    chk('W5m kommt ausgeschaltet wieder, der Mensch schaltet ihn ein -> bleibt an (%s)' % f.post, f.post == [(2, 'now'), (2, 'now'), (2, 'off')])
    f, g, o = neu()
    g.gewaehlt = lambda: 'Heat pump'
    absicht('frei', netz_erlaubt=True)
    lauf(f, g, o)
    f.st['loadpoints'].insert(1, heiz_('Boiler'))
    lauf(f, g, o, 60)
    f.st['loadpoints'][1].update(title='Heat pump', mode='now')
    lauf(f, g, o, 60)
    e = lauf(f, g, o, 60)
    chk('W5g zwei heissen jetzt gleich, beide an -> unseres geht aus, das des Menschen nicht, dann der Grund (%s, %s)' % (f.post, e.get('status')), f.post == [(2, 'now'), (3, 'off')] and 'heissen zwei' in json.dumps(e))
    f, g, o = neu()
    g.gewaehlt = lambda: 'Heat pump'
    absicht('frei', netz_erlaubt=True)
    lauf(f, g, o)
    f.st['loadpoints'].insert(1, heiz_('Heat pump'))
    lauf(f, g, o, 60)
    chk('W5g2 ein zweiter gleichen Namens rueckt an seine Stelle -> unseres geht trotzdem aus (%s)' % f.post, f.post == [(2, 'now'), (3, 'off')])
    f, g, o = neu()
    g.gewaehlt = lambda: None
    absicht('frei', netz_erlaubt=True)
    lauf(f, g, o)
    f.st['loadpoints'][1].update(title='', mode='off')
    e = lauf(f, g, o, 60)
    chk('W5h ohne Namen -> der Grund sagt, wo er hingehoert (%s)' % e.get('status'), f.post == [(2, 'now')] and 'keinen Namen, bitte dort einen geben' in json.dumps(e))
    f, g, o = neu()
    g.gewaehlt = lambda: None
    for x_ in f.st['loadpoints']:
        x_.pop('title', None); x_.pop('name', None)
    absicht('normal')
    lauf(f, g, o)
    f.st['loadpoints'].insert(0, {'mode': 'off'})
    absicht('frei', netz_erlaubt=True)
    e = lauf(f, g, o, 60)
    chk('W5i nie benannt und an eine andere Stelle gerueckt -> nichts, der Grund (%s, %s)' % (f.post, e.get('status')), f.post == [] and 'keinen Namen, bitte dort einen geben' in json.dumps(e))
    # W10d ZP-Nr. 7: Beenden direkt nach verlorener Antwort -> off
    f, g, o = neu()
    f.verliere = 1
    absicht('frei', netz_erlaubt=True)
    lauf(f, g, o)
    rahmen.beenden('sg_ready', g, True, sw, o, anlage_mod=_Ohne())
    chk('W10d Beenden nach verlorener Antwort -> off (%s)' % f.post, f.post == [(2, 'now'), (2, 'off')])
    # W10e ZP-Nr. 4: Marker weg, unser now steht -> zurueck auf off (evcc hat keine Ablaufzeit)
    f, g, o = neu()
    absicht('frei', netz_erlaubt=True)
    lauf(f, g, o)
    os.remove(os.path.join(o, 'sg_ready', rahmen.MARKER))
    e = normal_bei_nicht_scharf('sg_ready', g, o, {'status': 'SCHATTEN', 'sperre': {'scharf_aufruf': True, 'marker': False, 'steller_passt': True}})
    chk('W10e Marker weg -> unser now zurueck (%s, %s)' % (f.post, e.get('status')), f.post == [(2, 'now'), (2, 'off')])
    # W13 EINMAL_OHNE_BEENDEN_V1 / RUECKZUG_V1: der App-Lauf je Minute (--einmal) laesst unser now stehen; fehlt der Marker, nimmt der naechste
    # Lauf mit --rueckzug (ohne --scharf) es zurueck; ohne --rueckzug und ohne --scharf bleibt es (dann greift der Waechter in HA)
    def einmal(f, g, o, scharf=True, rueckzug=False, dt_s=0):
        f.t = 1000.0 + dt_s
        absicht(letzte[0][0], dt_s, **letzte[0][1])
        aus = []
        alt_ = rahmen.lauf
        rahmen.lauf = lambda *a_, **k_: alt_(*a_, anlage_mod=_Ohne(), **k_)
        try:
            rc = schleife(g, 'sg_ready', scharf, sw, o, ap, 5.0, None, True, aus.append, None, f.uhr, f.schlaf,
                          lambda: t + rahmen._dt.timedelta(seconds=dt_s), None, rueckzug)
        finally:
            rahmen.lauf = alt_
        return rc, aus
    f, g, o = neu()
    absicht('frei', netz_erlaubt=True)
    rc, aus = einmal(f, g, o)
    chk('W13 einmal: frei -> now, kein Beenden (%s, %s)' % (f.post, aus[-1:]), rc == 0 and f.post == [(2, 'now')] and 'ohne Beenden' in aus[-1])
    rc, aus = einmal(f, g, o, dt_s=60)
    chk('W13b zweiter Lauf: haelt now ohne Senden (%s)' % f.post, f.post == [(2, 'now')])
    os.remove(os.path.join(o, 'sg_ready', rahmen.MARKER))
    rc, aus = einmal(f, g, o, scharf=False, rueckzug=False, dt_s=120)
    chk('W13c ohne Marker, ohne --scharf, ohne --rueckzug -> bleibt (%s)' % f.post, f.post == [(2, 'now')])
    rc, aus = einmal(f, g, o, scharf=False, rueckzug=True, dt_s=180)
    chk('W13d ohne Marker, --rueckzug -> off (%s, %s)' % (f.post, aus[:1]), f.post == [(2, 'now'), (2, 'off')])
    rc, aus = einmal(f, g, o, scharf=False, rueckzug=True, dt_s=240)
    chk('W13e danach Ruhe (%s)' % f.post, f.post == [(2, 'now'), (2, 'off')])
    f, g, o = neu()
    f.st['loadpoints'][1]['mode'] = 'now'
    absicht('normal')
    os.remove(os.path.join(o, 'sg_ready', rahmen.MARKER))
    rc, aus = einmal(f, g, o, scharf=False, rueckzug=True)
    chk('W13f Rueckzug laesst das now des Menschen stehen (%s)' % f.post, f.post == [])
    # W14 WAERME_TEST_V1: der Stellweg-Test now -> off, Bericht nur nach Ausfuehren; off immer
    f = _WaermeAttrappe()
    r = waerme_stellweg_test('http://127.0.0.1:7070', http=f.http, schlaf=f.schlaf)
    chk('W14 nur lesen: nichts gesendet, ok None (%s)' % f.post, f.post == [] and r['ok'] is None)
    bo = tempfile.mkdtemp(dir=tmp)
    r = waerme_stellweg_test('http://127.0.0.1:7070', ausfuehren=True, bericht=bo, http=f.http, schlaf=f.schlaf, jetzt=lambda: t)
    B = rahmen.json_lesen(r['bericht'])[0] if r.get('bericht') else {}
    os.environ['ES_STELLT'], os.environ['ES_STELLT_NAME'] = bo, 'sg_ready'   # STELLJOURNAL_V1
    try:
        waerme_stellweg_test('http://127.0.0.1:7070', ausfuehren=True, http=f.http, schlaf=f.schlaf)
        f_ = _RahmenAttrappe(residual=200.0)
        os.environ.pop('ES_STELLT_NAME')
        rahmen_stellweg_test('http://127.0.0.1:7070', True, http=f_.http, schlaf=f_.schlaf)
    finally:
        os.environ.pop('ES_STELLT', None)
        os.environ.pop('ES_STELLT_NAME', None)
    from basis import stelljournal as sj_
    Z_ = [(x_['sw'], x_['ziel'], x_['vorher'], x_['gesetzt'], x_.get('gelesen'), x_.get('test')) for x_ in sj_.lesen([os.path.join(bo, sj_.DATEI)])]
    f.post[2:] = []
    chk('W14e STELLJOURNAL_V1: die Tests schreiben mit, was sie in evcc stellen (%s)' % Z_, Z_ == [
        ('sg_ready', 'Ladepunkt 2', 'off', 'now', 'now', True), ('sg_ready', 'Ladepunkt 2', 'now', 'off', 'off', True),
        ('evcc_rahmen', 'residualPower', 200.0, 300.0, 300.0, True), ('evcc_rahmen', 'residualPower', 300.0, 200.0, 200.0, True)])
    ge_ = EvccGeraet.__new__(EvccGeraet)   # STELLJOURNAL_V1: die Ruecknahme unseres Akku-Modus steht im Journal, auch die gescheiterte; fremder Modus nicht
    ge_._state = lambda: {'batteryModeExternal': 'hold'}
    R_ = []
    for c_, u_ in ((200, 'hold'), (500, 'hold'), (200, 'charge')):
        ge_.gestellt = []
        ge_._senden = lambda *a, c_=c_: (c_, '')
        ge_.beenden({'evcc_modus': u_})
        R_.append([(x_['vorher'], x_['gesetzt'], x_['fehler']) for x_ in ge_.gestellt])
    chk('W14f STELLJOURNAL_V1: Ruecknahme des Akku-Modus (%s)' % R_, R_ == [[('hold', 'normal', None)], [('hold', 'normal', 'HTTP 500')], []])
    chk('W14b ausgefuehrt: now, off, Bericht bestanden steller evcc (%s, %s)' % (f.post, r.get('grund')),
        r['ok'] is True and f.post == [(2, 'now'), (2, 'off')] and B.get('fassung') == 'STELLWEG_TEST_V1' and B.get('steller') == 'evcc'
        and B.get('stellweg') == 'sg_ready' and B.get('ergebnis') == 'bestanden')
    # W17 ECHT_TEST_V1: ein richtiger Lauf, gemessen
    for text, anlauf, w_, rolle_, hand, erw, offen in (('laeuft', 120, 1500.0, None, False, True, None), ('laeuft nicht an, der Zaehler sagt 0', 0, 0.0, 5.0, False, False, None),
                                                       ('kein Zaehler', 0, 0.0, None, False, True, OFFEN_LAUF), ('nur der Zaehler aus Home Assistant', 0, 0.0, 1400.0, False, True, None),
                                                       ('jemand nimmt die Freigabe zurueck', 120, 1500.0, None, True, False, None)):
        f = _WaermeAttrappe()
        so_ = tempfile.mkdtemp(dir=tmp)
        bis_ = []

        def http_(m_, u_, z_, f=f, anlauf=anlauf, w_=w_, hand=hand, so_=so_, bis_=bis_):
            lp_ = f.st['loadpoints'][1]
            if hand and f.post and f.t - f.t_an > 600 and len(f.post) == 1:
                lp_['mode'] = 'off'
            lp_['chargePower'] = w_ if lp_['mode'] == 'now' and f.t - getattr(f, 't_an', f.t) >= anlauf else 0
            a = f.__class__.http(f, m_, u_, z_)
            if m_ == 'POST' and u_.endswith('now'):
                f.t_an = f.t
            x_ = rahmen.json_lesen(os.path.join(so_, 'test.json'))[0]
            bis_.append((f.t, rahmen.parse_iso(x_['bis']).timestamp() if x_ else None))
            return a
        f.http = http_
        t_f = f.t
        r = waerme_stellweg_test('http://127.0.0.1:7070', ausfuehren=True, bericht=bo, http=f.http, schlaf=f.schlaf, mono=f.uhr, jetzt=lambda: t + rahmen._dt.timedelta(seconds=f.t - t_f),
                                 sperre_ordner=so_, echt=True, netz_nie=False, rolle=lambda: rolle_ if rolle_ is None or f.st['loadpoints'][1]['mode'] == 'now' else 0.0, home=tmp)
        B = rahmen.json_lesen(r['bericht'])[0]
        gedeckt = all(b_ is None or b_ - (t.timestamp() + x_ - t_f) > 60 for x_, b_ in bis_)
        chk('W17 %s: %s (%s; %s; %s s)' % (text, r['ok'], r['grund'], f.post, round(f.t - f.t_an)), r['ok'] is erw and f.post == [(2, 'now'), (2, 'off')] and gedeckt
            and B.get('echt') is (True if erw else None) and B.get('nicht_geprueft') == offen and (not erw or f.t - f.t_an >= WAERME_MIN_LAUF_S) and not os.path.exists(os.path.join(so_, 'test.json')))
    f, f2 = _WaermeAttrappe(), _WaermeAttrappe(modus='now')
    v, v2 = (vorschau('waerme', 'http://127.0.0.1:7070', x_.http, x_.schlaf, netz_nie=False) for x_ in (f, f2))
    chk('W17 Vorschau liest nur (%s; %s)' % (v, v2), v['geht'] and v['dauer_min'] == 35 and not f.post and not v2['geht'] and 'gerade freigegeben' in v2['grund'])
    # RUECKSTELL_V1: Hausregel, Mindestlauf nach Abbruch, Rueckweg in einem neuen Prozess
    for netz_, nie_, trotz_, geht_ in ((0.0, True, False, False), (-5000.0, True, False, True), (0.0, False, False, True), (0.0, True, True, True)):
        f = _WaermeAttrappe(netz=netz_)
        v = vorschau('waerme', 'http://127.0.0.1:7070', f.http, f.schlaf, netz_nie=nie_, trotz=trotz_)
        chk('W18 kein Netzstrom fuer die WP: Netz %s, Regel %s, trotzdem %s -> %s (%s)' % (netz_, nie_, trotz_, v['geht'], v['grund']),
            v['geht'] is geht_ and v['trotz'] == (None if geht_ else NETZ_NIE_TROTZ) and v['grund'] == (None if geht_ else NETZ_NIE_SATZ))
    for netz_, rolle_, geht_ in ((None, -5000.0, True), (None, 300.0, False), (None, None, False)):   # evcc nennt kein Netz: Home Assistant; ohne Messung nein
        f = _WaermeAttrappe(netz=netz_)
        v = vorschau('waerme', 'http://127.0.0.1:7070', f.http, f.schlaf, netz_nie=True, netz_w=lambda: rolle_)
        chk('W18b ohne Netz in evcc, HA sagt %s -> %s' % (rolle_, v['geht']), v['geht'] is geht_)
    f = _WaermeAttrappe()
    r = waerme_stellweg_test('http://127.0.0.1:7070', ausfuehren=True, http=f.http, schlaf=f.schlaf, mono=f.uhr, jetzt=lambda: t + rahmen._dt.timedelta(seconds=f.t), echt=True, netz_nie=True)
    chk('W18c der Lauf selbst haelt die Regel auch ein (%s)' % f.post, f.post == [] and r['ok'] is False and r['grund'].startswith('KEIN TEST'))

    def lauf_(ab_, art_, weg_=False):   # nach ab_ Sekunden Not-Aus (art_), ein Signal (art_ None) oder off scheitert (weg_)
        f = _WaermeAttrappe()
        so_, bo_, ho_ = tempfile.mkdtemp(dir=tmp), tempfile.mkdtemp(dir=tmp), tempfile.mkdtemp(dir=tmp)
        t_f, an_ = f.t, []

        def http_(m_, u_, z_):
            f.st['loadpoints'][1]['chargePower'] = 1500.0 if f.st['loadpoints'][1]['mode'] == 'now' else 0
            if weg_ and u_.endswith('/off'):
                return 500, ''
            if u_.endswith('/now'):
                an_.append(f.t)
                S_ = [x_ for x_ in os.listdir(bo_) if x_.endswith('_sicherung.json')]
                an_.append(rahmen.json_lesen(os.path.join(bo_, S_[0]))[0] if S_ else None)
            if u_.endswith('/off'):
                an_.append(f.t)
            return f.__class__.http(f, m_, u_, z_)

        def schlaf_(s_):
            f.schlaf(s_)
            if ab_ and an_ and f.t - an_[0] >= ab_:
                if art_ is None:
                    if len(an_) == 2:   # nur einmal: beim Ausschalten sind die Signale stumm
                        an_.append(None)
                        raise KeyboardInterrupt('Signal 15')
                    return
                os.makedirs(os.path.join(ho_, 'motor'), exist_ok=True)
                rahmen.atomar(os.path.join(ho_, 'motor', 'not_aus.json'), {'fassung': 'NOT_AUS_V1', 'aktiv': True, 'art': art_, 'seit': rahmen.iso(t), 'von': 'x'})
        try:
            r = waerme_stellweg_test('http://127.0.0.1:7070', ausfuehren=True, bericht=bo_, http=http_, schlaf=schlaf_, mono=f.uhr, jetzt=lambda: t + rahmen._dt.timedelta(seconds=f.t - t_f),
                                     sperre_ordner=so_, echt=True, netz_nie=False, rolle=lambda: None, home=ho_)
        except BaseException as ex_:   # das Signal darf nie aus dem Test hinaus
            r = {'ok': None, 'grund': 'Ausnahme %s' % type(ex_).__name__}
        S_ = [os.path.join(bo_, x_) for x_ in os.listdir(bo_) if x_.endswith('_sicherung.json')]
        return f, r, an_, S_[0], so_
    f, r, an_, S_, so_ = lauf_(300, 'nur_zeigen')
    chk('W19 Nur zeigen nach 5 min im Test: erst nach dem Mindestlauf aus (%s; %s)' % (an_[2] - an_[0], r['grund']), r['ok'] is False and f.post == [(2, 'now'), (2, 'off')]
        and WAERME_MIN_LAUF_S <= an_[2] - an_[0] <= WAERME_MIN_LAUF_S + 120 and rahmen.json_lesen(S_)[0]['erledigt'] == 'Test' and not os.path.exists(os.path.join(so_, 'test.json')))
    chk('W19b die Sicherung liegt VOR dem now da, noch offen (%s)' % an_[1], bool(an_[1]) and an_[1]['ladepunkt'] == 2 and 'erledigt' not in an_[1] and bool(an_[1]['frueh']))
    f, r, an_, S_, so_ = lauf_(300, None)
    chk('W19c ein Signal: sofort aus (%s; %s)' % (an_[3] - an_[0], r['grund']), r['ok'] is False and f.post == [(2, 'now'), (2, 'off')] and an_[3] - an_[0] < 400)
    f, r, an_, S_, so_ = lauf_(None, None, weg_=True)
    tj_ = os.path.join(so_, 'test.json')
    chk('W19d off scheitert: die Sicherung bleibt offen, der Treiber bleibt still (%s)' % r['grund'], r['grund'].startswith('ZURUECKSETZEN') and 'erledigt' not in rahmen.json_lesen(S_)[0] and os.path.exists(tj_))
    z_ = lambda f_, pf_, ordn_=None, dt_=3600.0, http_=None: waerme_zurueck('http://127.0.0.1:7070', pf_, http=http_ or f_.http, schlaf=f_.schlaf, jetzt=lambda: t + rahmen._dt.timedelta(seconds=dt_),
                                                                            ausfuehren=True, ordner=ordn_)
    f.post = []
    R_ = [z_(f, S_, so_, dt_=300.0), list(f.post), z_(f, S_, so_, http_=lambda m_, u_, to_: (500, '') if m_ == 'POST' else f.http(m_, u_, to_)), 'erledigt' in rahmen.json_lesen(S_)[0], os.path.exists(tj_),
          z_(f, S_, so_), list(f.post), rahmen.json_lesen(S_)[0].get('erledigt'), os.path.exists(tj_)]
    chk('W20 Rueckweg: vor dem Mindestlauf wartet er, unbestaetigt bleibt er offen, dann aus (%s)' % R_, R_ == [3, [], 2, False, True, 0, [(2, 'off')], 'Rueckweg', False])
    f = _WaermeAttrappe(modus='pv')
    pf_ = os.path.join(so_, 's.json')
    rahmen.atomar(pf_, {'steller': 'evcc', 'ladepunkt': 2, 'gesichert_am': rahmen.iso(t)})
    chk('W20b Rueckweg: hat inzwischen jemand anderes gestellt, bleibt es (%s)' % f.post, z_(f, pf_) == 0 and f.post == [])
    f = _WaermeAttrappe(modus='now')
    rahmen.atomar(pf_, {'steller': 'evcc', 'ladepunkt': 2, 'gesichert_am': rahmen.iso(t)})
    open(os.path.join(so_, rahmen.MARKER), 'w').close()
    rahmen.atomar(os.path.join(so_, 'zustand.json'), {'waerme': {'wir': 'now'}})
    chk('W20c Rueckweg: fuehrt der Treiber das now schon, stellt nur er (%s)' % f.post, z_(f, pf_, so_) == 0 and f.post == [])
    rahmen.atomar(pf_, {'steller': 'ha', 'ladepunkt': 2, 'gesichert_am': rahmen.iso(t)})
    os.remove(os.path.join(so_, 'zustand.json'))
    chk('W20d Rueckweg: fremde oder kaputte Sicherung -> aufgegeben, nichts gesendet', z_(f, pf_) == 4 and z_(f, pf_ + 'x') == 4 and f.post == [])
    f = _WaermeAttrappe(modus='now')
    rahmen.atomar(pf_, {'steller': 'evcc', 'ladepunkt': 2, 'gesichert_am': rahmen.iso(t)})
    R_ = [z_(f, pf_, dt_=2 * 86400.0), z_(f, pf_, dt_=-3600.0), list(f.post)]
    chk('W20e Rueckweg: nach zwei Tagen ist ein now nicht mehr unseres; geht die Uhr nach, wartet er (%s)' % R_, R_ == [4, 3, []])
    f = _WaermeAttrappe(modus='now')
    t_f, n_ = f.t, [0]

    def weg_():   # evcc antwortet zweimal nicht
        n_[0] += 1
        if n_[0] in (3, 4):
            raise TimeoutError('weg')
        return 'now'
    _mindestlauf(weg_, t, lambda: t + rahmen._dt.timedelta(seconds=f.t - t_f), f.schlaf, _schalt_test().Anzeige(stumm=True), [])
    chk('W19e evcc antwortet kurz nicht: der Mindestlauf haelt (%.0f s)' % (f.t - t_f), WAERME_MIN_LAUF_S <= f.t - t_f <= WAERME_MIN_LAUF_S + 11)
    # RUECKSTELL_V1 am Rahmen
    for fall_ in ('gut', 'stirbt', 'fremd', 'alt', 'Treiber', 'Vorfahrt'):
        f = _RahmenAttrappe(residual=200.0)
        bo_ = tempfile.mkdtemp(dir=tmp)
        if fall_ == 'gut':
            r = rahmen_stellweg_test('http://127.0.0.1:7070', True, http=f.http, schlaf=f.schlaf, bericht=bo_, jetzt=lambda: t)
        else:
            def tot_(m_, u_, to_, f=f):   # nach dem Heben kommt nichts mehr an
                if m_ == 'POST' and f.st['residualPower'] == 300.0:
                    raise TimeoutError('weg')
                return f.http(m_, u_, to_)
            r = rahmen_stellweg_test('http://127.0.0.1:7070', True, http=tot_, schlaf=f.schlaf, bericht=bo_, jetzt=lambda: t)
        S_ = [os.path.join(bo_, x_) for x_ in os.listdir(bo_) if x_.endswith('_sicherung.json')][0]
        R_ = [f.st['residualPower'], rahmen.json_lesen(S_)[0].get('erledigt')]
        if fall_ == 'fremd':
            f.st['residualPower'] = 500.0
        if fall_ == 'Vorfahrt':
            f.st['prioritySoc'] = 55.0
        if fall_ == 'Treiber':
            open(os.path.join(bo_, 'test.json'), 'w').close()
        if fall_ != 'gut':
            k_ = dict(schlaf=f.schlaf, jetzt=lambda: t + rahmen._dt.timedelta(days=2 if fall_ == 'alt' else 0), ausfuehren=True, ordner=bo_)
            R_ += [str(r['grund'])[:13], rahmen_zurueck('http://127.0.0.1:7070', S_, http=lambda *a_: (500, ''), **k_), rahmen_zurueck('http://127.0.0.1:7070', S_, http=f.http, **k_), f.st['residualPower']]
        chk('R20 RUECKSTELL_V1 Rahmen-Test, %s (%s)' % (fall_, R_), R_ == {'gut': [200.0, 'Test'], 'stirbt': [300.0, None, 'ZURUECKSETZEN', 2, 0, 200.0], 'fremd': [300.0, None, 'ZURUECKSETZEN', 2, 0, 500.0],
                                                                          'alt': [300.0, None, 'ZURUECKSETZEN', 4, 4, 300.0], 'Treiber': [300.0, None, 'ZURUECKSETZEN', 0, 0, 300.0], 'Vorfahrt': [300.0, None, 'ZURUECKSETZEN', 2, 0, 200.0]}[fall_]
            and (fall_ != 'Vorfahrt' or f.st['prioritySoc'] == 55.0))
    f = _WaermeAttrappe(modus='pv')
    az_, ae_ = _anzeige_probe()
    r = waerme_stellweg_test('http://127.0.0.1:7070', ausfuehren=True, bericht=bo, http=f.http, schlaf=f.schlaf, zeige=az_)
    E_ = ae_('fehl')
    chk('W16d SCHALT_TEST_V1: schon freigegeben -> gleich beim Lesen rot (%s)' % E_[0], [e_['stand'] for e_ in E_] == ['fehler'] + ['entfallen'] * 3 and 'freigegeben' in E_[0]['text'])
    chk('W14c Ladepunkt nicht off -> abgelehnt, nichts gesendet (%s)' % f.post, f.post == [] and r['ok'] is False and 'Aus' in r['grund'])
    f = _WaermeAttrappe()
    f.verliere = 1
    r = waerme_stellweg_test('http://127.0.0.1:7070', ausfuehren=True, http=f.http, schlaf=f.schlaf)
    chk('W14d now ohne Antwort -> off trotzdem, gescheitert (%s, %s)' % (f.post, r.get('grund')), f.post == [(2, 'now'), (2, 'off')] and r['ok'] is False)
    f = _WaermeAttrappe()
    alt_http = f.http

    def http_off_kaputt(m_, u_, to_):
        if m_ == 'POST' and u_.endswith('/off'):
            return 500, ''
        return alt_http(m_, u_, to_)
    az_, ae_ = _anzeige_probe()
    r = waerme_stellweg_test('http://127.0.0.1:7070', ausfuehren=True, bericht=bo, http=http_off_kaputt, schlaf=f.schlaf, jetzt=lambda: t, zeige=az_)
    E_ = ae_('fehl')
    chk('W16b SCHALT_TEST_V1: Ausschalten gescheitert -> rot mit dem Handgriff (%s)' % E_[2], [e_['stand'] for e_ in E_] == ['ok', 'ok', 'fehler', 'ok'] and 'von Hand' in E_[2]['text'])
    B = rahmen.json_lesen(r['bericht'])[0] if r.get('bericht') else {}
    chk('W14e off scheitert -> ZURUECKSETZEN GESCHEITERT, Bericht gescheitert (%s)' % r.get('grund'),
        r['ok'] is False and str(r.get('grund')).startswith('ZURUECKSETZEN') and B.get('ergebnis') == 'gescheitert')
    f = _WaermeAttrappe()
    alt_h2 = f.http

    def http_abbruch(m_, u_, to_):   # ZP 2: ein Signal nach dem now (wie SIGTERM der App) -> off trotzdem
        r_ = alt_h2(m_, u_, to_)
        if m_ == 'POST' and u_.endswith('/now'):
            raise KeyboardInterrupt('Signal 15')
        return r_
    try:
        r = waerme_stellweg_test('http://127.0.0.1:7070', ausfuehren=True, http=http_abbruch, schlaf=f.schlaf)
    except BaseException as ex_:   # das Signal darf nie aus dem Test hinaus
        r = {'ok': None, 'grund': 'Ausnahme %s' % type(ex_).__name__}
    chk('W14f Abbruch nach now -> off gesendet, gescheitert (%s, %s)' % (f.post, r.get('grund')), f.post == [(2, 'now'), (2, 'off')] and r['ok'] is False and 'abgebrochen' in str(r.get('grund')))
    # W15 ERNEUERN_EVCC_V1: Test an einem scharfen Stellweg -- test.json waehrend des Tests, danach weg; der Treiber stellt solange nichts
    f = _WaermeAttrappe()
    so_ = os.path.join(tempfile.mkdtemp(dir=tmp), 'treiber', 'sg_ready')
    tj_ = os.path.join(so_, 'test.json')
    alt_h3, da_ = f.http, []

    def http_merkt(m_, u_, to_):
        if m_ == 'POST':
            da_.append(os.path.exists(tj_))
        return alt_h3(m_, u_, to_)
    t1_ = f.t
    az_, ae_ = _anzeige_probe()
    r = waerme_stellweg_test('http://127.0.0.1:7070', ausfuehren=True, bericht=bo, http=http_merkt, schlaf=f.schlaf, jetzt=lambda: t, sperre_ordner=so_, zeige=az_)
    E_ = ae_('bestanden')
    chk('W16 SCHALT_TEST_V1: fuenf Schritte, alle ok, Freigabe an und wieder aus im Klartext (%s)' % [e_['text'] for e_ in E_],
        [e_['stand'] for e_ in E_] == ['ok'] * 5 and 'eingeschaltet' in E_[2]['text'] and 'wieder aus' in E_[3]['text'] and not any(w_ in e_['text'] for e_ in E_ for w_ in ('now', 'off')))
    chk('W15 erneuern: test.json waehrend now/off, gewartet, danach weg, bestanden (%s, %s)' % (da_, r.get('grund')),
        r['ok'] is True and da_ == [True, True] and not os.path.exists(tj_) and f.t - t1_ >= ERNEUERN_WARTE_S and f.post == [(2, 'now'), (2, 'off')])
    f = _WaermeAttrappe()
    alt_h4, n_get = f.http, [0]

    def http_heizt(m_, u_, to_):   # nach dem Warten steht der Ladepunkt auf now (der Plan hatte gerade gestartet)
        if m_ == 'GET':
            n_get[0] += 1
            if n_get[0] >= 2:
                f.st['loadpoints'][1]['mode'] = 'now'
        return alt_h4(m_, u_, to_)
    az_, ae_ = _anzeige_probe()
    r = waerme_stellweg_test('http://127.0.0.1:7070', ausfuehren=True, bericht=bo, http=http_heizt, schlaf=f.schlaf, jetzt=lambda: t, sperre_ordner=so_, zeige=az_)
    E_ = ae_('fehl')
    chk('W16c SCHALT_TEST_V1: kein Test -> der Grund am Schritt, der Rest entfaellt (%s)' % E_[1], [e_['stand'] for e_ in E_] == ['ok', 'fehler', 'entfallen', 'entfallen', 'entfallen'] and 'sp\u00e4ter' in E_[1]['text'])
    chk('W15b erneuern: Ladepunkt nach dem Warten auf now -> KEIN TEST, nichts gesendet, test.json weg, kein Bericht (%s)' % r.get('grund'),
        r['ok'] is False and str(r.get('grund')).startswith('KEIN TEST') and f.post == [] and not os.path.exists(tj_) and r.get('bericht') is None)
    f = _WaermeAttrappe(modus='now')
    r = waerme_stellweg_test('http://127.0.0.1:7070', ausfuehren=True, http=f.http, schlaf=f.schlaf, sperre_ordner=so_)
    chk('W15c erneuern: Ladepunkt schon auf now -> KEIN TEST ohne test.json (%s)' % r.get('grund'),
        r['ok'] is False and str(r.get('grund')).startswith('KEIN TEST') and f.post == [] and not os.path.exists(tj_))
    f, g, o = neu()
    rahmen.atomar(os.path.join(o, 'sg_ready', 'test.json'), {'fassung': 'STELLWEG_TEST_V1', 'stellweg': 'sg_ready',
                                                               'bis': rahmen.iso(rahmen._dt.datetime.now(rahmen._dt.timezone.utc) + rahmen._dt.timedelta(seconds=600))})
    absicht('frei', netz_erlaubt=True)
    rc, aus = einmal(f, g, o)
    chk('W15d Treiber mit gueltiger test.json: stellt nichts, Grund TEST (%s, %s)' % (f.post, aus[-2:]), f.post == [] and any('TEST' in a_ for a_ in aus))
    os.remove(os.path.join(o, 'sg_ready', 'test.json'))
    rc, aus = einmal(f, g, o)
    chk('W15e ohne test.json: frei -> now wie vorher (%s)' % f.post, f.post == [(2, 'now')])
    # W16 WAECHTER_LAUFZEIT_V1: im Lauf (Schleife) now nur mit frischem waechter.json
    f, g, o = neu(totmann=None)
    absicht('frei', netz_erlaubt=True)
    rc, aus = einmal(f, g, o)
    chk('W16 ohne waechter.json: frei -> kein now, Grund nennt den Waechter (%s, %s)' % (f.post, g._totmann_grund), f.post == [] and 'nie gemeldet' in str(g._totmann_grund))
    wj_ = os.path.join(o, 'waechter.json')
    rahmen.atomar(wj_, {'fassung': 'WAERME_WAECHTER_V1', 'stand': rahmen._dt.datetime.fromtimestamp(1000.0, rahmen._dt.timezone.utc).isoformat()})
    gef_ = lambda s_: rahmen.atomar(wj_, {'fassung': 'WAERME_WAECHTER_V1', 'stand': rahmen._dt.datetime.fromtimestamp(s_, rahmen._dt.timezone.utc).isoformat()})
    zu_ = lambda o_: json.load(open(os.path.join(o_, 'sg_ready', 'zustand.json')))['waerme']
    kn_ = lambda o_: json.load(open(os.path.join(o_, 'sg_ready', 'kanal.json')))['status']
    rc, aus = einmal(f, g, o)
    chk('W16a START_ANGESAGT_V1: der Waechter lebt, kennt den Start aber noch nicht -> angesagt, nichts gesendet (%s, %s)' % (kn_(o), zu_(o).get('angesagt')),
        f.post == [] and START_WARTET in kn_(o) and zu_(o)['angesagt'] == {'seit': 1000.0, 'zuletzt': 1000.0} and zu_(o).get('wir') is None)
    gef_(1003.0)
    rc, aus = einmal(f, g, o, dt_s=60)
    chk('W16a2 die Frage kam zu kurz nach der Ansage -> wartet weiter, die Ansage behaelt ihren Beginn (%s)' % zu_(o).get('angesagt'), f.post == [] and zu_(o)['angesagt'] == {'seit': 1000.0, 'zuletzt': 1060.0})
    gef_(1030.0)
    rc, aus = einmal(f, g, o, dt_s=120)
    chk('W16b danach gefragt -> now, die Ansage ist weg (%s)' % f.post, f.post == [(2, 'now')] and zu_(o)['wir'] == 'now' and 'angesagt' not in zu_(o))
    for n_, wort_, dt_, post_ in (('W16b2 die Zeile wechselt vor dem Start auf normal -> die Ansage ist weg', 'normal', 60.0, []),
                                  ('W16b3 zehn Minuten nicht verlangt -> neu angesagt, nicht gesendet', 'frei', 600.0, [])):
        f, g, o = neu(totmann=None)
        wj_ = os.path.join(o, 'waechter.json')
        gef_(1000.0); absicht('frei', netz_erlaubt=True)
        einmal(f, g, o)
        gef_(1000.0 + dt_ - 20.0); absicht(wort_, netz_erlaubt=True)
        einmal(f, g, o, dt_s=dt_)
        chk('%s (%s, %s)' % (n_, f.post, zu_(o).get('angesagt')), f.post == post_ and (zu_(o).get('angesagt') or {}).get('seit') == (None if wort_ == 'normal' else 1000.0 + dt_))
    for m__ in ('pv', 'now'):
        f, g, o = neu(modus=m__, totmann=None)
        wj_ = os.path.join(o, 'waechter.json'); gef_(1000.0); absicht('frei', netz_erlaubt=True); einmal(f, g, o)
        chk('W16b4 der Ladepunkt steht schon auf %s, nicht von uns -> nichts angesagt, sonst naehme der Waechter es zurueck' % m__, 'angesagt' not in zu_(o) and f.post == [])
    f.t = 1000.0 + 200
    chk('W16c waechter.json 200 s alt -> Totmann aus', g.totmann_aussen is False and 'meldet sich' in str(g._totmann_grund))
    rahmen.atomar(wj_, {'fassung': 'WAECHTER_V1', 'stand': rahmen._dt.datetime.fromtimestamp(1000.0, rahmen._dt.timezone.utc).isoformat()})
    f.t = 1000.0
    chk('W16d fremde Fassung -> Totmann aus', g.totmann_aussen is False)
    os.remove(wj_)
    os.symlink(os.path.join(o, 'woanders.json'), wj_)
    rahmen.atomar(os.path.join(o, 'woanders.json'), {'fassung': 'WAERME_WAECHTER_V1', 'stand': rahmen._dt.datetime.fromtimestamp(1000.0, rahmen._dt.timezone.utc).isoformat()})
    chk('W16e Verweis -> Totmann aus', g.totmann_aussen is False)
    # W17 ERNEUERN_NOW_V1: der Test starb zwischen now und off (test.json abgelaufen, gesendet now) -> das now ist unseres, der Plan (normal) nimmt es zurueck
    f, g, o = neu(modus='now')
    rahmen.atomar(os.path.join(o, 'sg_ready', 'test.json'), {'fassung': 'STELLWEG_TEST_V1', 'stellweg': 'sg_ready', 'gesendet': 'now',
                                                               'bis': rahmen.iso(rahmen._dt.datetime.now(rahmen._dt.timezone.utc) - rahmen._dt.timedelta(seconds=60))})
    absicht('normal')
    rc, aus = einmal(f, g, o)
    chk('W17 abgelaufener Test mit now -> unseres, off, test.json weg (%s, %s)' % (f.post, aus[-1:]),
        f.post == [(2, 'off')] and not os.path.lexists(os.path.join(o, 'sg_ready', 'test.json')))
    f, g, o = neu(modus='now')
    absicht('normal')
    rc, aus = einmal(f, g, o)
    chk('W17b ohne test.json: now des Menschen bleibt (%s)' % f.post, f.post == [])
    # W17c der Test schreibt gesendet now VOR dem now
    f = _WaermeAttrappe()
    so2_ = os.path.join(tempfile.mkdtemp(dir=tmp), 'treiber', 'sg_ready')
    tj2_, vor_ = os.path.join(so2_, 'test.json'), []
    alt_h5 = f.http

    def http_vor(m_, u_, to_):
        if m_ == 'POST' and u_.endswith('/now'):
            vor_.append(json.load(open(tj2_)).get('gesendet'))
        return alt_h5(m_, u_, to_)
    r = waerme_stellweg_test('http://127.0.0.1:7070', ausfuehren=True, http=http_vor, schlaf=f.schlaf, jetzt=lambda: t, sperre_ordner=so2_)
    chk('W17c Test: test.json traegt gesendet now vor dem now, danach weg (%s)' % vor_, r['ok'] is True and vor_ == ['now'] and not os.path.exists(tj2_))
    # W12 Waerme kennt nur frei/gesperrt/normal
    chk('W12 pruefe: anheben abgelehnt', EvccWaerme('http://127.0.0.1:7070').pruefe('anheben', {}) is not None)


def _selbsttest_rahmen(chk, tmp, t):   # EVCC_RAHMEN_V1
    sw = {'name': 'evcc_rahmen', 'platz': 'auto', 'steller': 'eigen', 'normal': {'wort': 'frei', 'zusatz': {}, 'text': 'Werte des Menschen'},
          'schutz': [], 'hand_pause_s': 900}

    class _Ohne(object):
        def nicht_scharf(self):
            return {}

    ap = os.path.join(tmp, 'absicht_rahmen.json')

    def absicht(wort, reserve=None, prio=None):
        zs = {}
        if reserve is not None:
            zs['reserve_w'] = reserve
        if prio is not None:
            zs['prioritaet_soc'] = prio
        z = {'ab': rahmen.iso(t - rahmen._dt.timedelta(minutes=5)), 'bis': rahmen.iso(t + rahmen._dt.timedelta(hours=2)), 'wort': wort, 'zusatz': zs}
        rahmen.atomar(ap, {'fassung': 'ABSICHT_V1', 'verteiler': 'VERTEILER_V144', 'stand': rahmen.iso(t), 'status': 'OK', 'plan_status': 'OK',
                           'stellwege': {'evcc_rahmen': {'platz': 'auto', 'status': 'OK', 'zeilen': [z]}}})

    def neu(marker=True, **kw):
        o = tempfile.mkdtemp(dir=tmp)
        if marker:
            os.makedirs(os.path.join(o, 'evcc_rahmen')); open(os.path.join(o, 'evcc_rahmen', rahmen.MARKER), 'w').close()
        f = _RahmenAttrappe(**kw)
        return f, EvccRahmen('http://127.0.0.1:7070', http=f.http, uhr=f.uhr, schlaf=f.schlaf, mono=f.uhr), o

    def lauf(g, o, scharf=True, dt_s=0):
        return rahmen.lauf('evcc_rahmen', g, scharf, sw, None, o, ap, t + rahmen._dt.timedelta(seconds=dt_s), anlage_mod=_Ohne())

    # R1 Reserve 2500 W auf die 300 W des Menschen, Vorfahrt 30 auf die 20 des Menschen
    f, g, o = neu(residual=300.0, prio=20.0)
    absicht('rahmen', 2500, 30)
    e = lauf(g, o)
    chk('R1 rahmen -> residual 2800, prio 30 (%s, %s)' % (f.post, e.get('status')), sorted(f.post) == [('prioritysoc', 30.0), ('residualpower', 2800.0)]
        and str(e.get('status')).startswith('OK'))
    e = lauf(g, o, dt_s=30)
    chk('R1b steht schon -> nichts gesendet (%s)' % e.get('status'), len(f.post) == 2 and str(e.get('status')).startswith('OK'))
    f2, g2, o2 = neu(residual=300.0, prio=20.0)
    e = lauf(_aelter(g2), o2)
    chk('R1c ANTWORT_ALT_V1: evcc bis 0.206, dieselben Werte und kein Fehler (%s, %s)' % (f2.post, e.get('status')), sorted(f2.post) == [('prioritysoc', 30.0), ('residualpower', 2800.0)]
        and str(e.get('status')).startswith('OK'))
    # R2 frei -> zurueck auf die Werte des Menschen
    absicht('frei')
    lauf(g, o, dt_s=60)
    chk('R2 frei -> 300 W / 20 %% zurueck (%s)' % f.post[2:], sorted(f.post[2:]) == [('prioritysoc', 20.0), ('residualpower', 300.0)])
    # R3 nie unter den Menschen, Deckel
    f, g, o = neu(residual=300.0, prio=50.0)
    absicht('rahmen', 99999, 10)
    lauf(g, o)
    chk('R3 Vorfahrt nie unter dem Menschen, Reserve gedeckelt (%s)' % f.post, f.post == [('residualpower', 300.0 + RAHMEN_MAX_W)])
    # R4 kleine Aenderung unter der Toleranz -> nichts
    f, g, o = neu()
    absicht('rahmen', 50)
    lauf(g, o)
    chk('R4 50 W -> nicht geschrieben (%s)' % f.post, f.post == [])
    # R5 Hand: Mensch aendert die Reserve, waehrend wir stehen -> Pause, seine Werte gelten
    f, g, o = neu(residual=0.0, prio=0.0)
    absicht('rahmen', 2000)
    lauf(g, o)
    f.st['residualPower'] = 500.0
    e = lauf(g, o, dt_s=30)
    chk('R5 Hand -> PAUSE, nichts gesendet (%s)' % e.get('status'), str(e.get('status')).startswith('PAUSE') and len(f.post) == 1)
    z = rahmen.json_lesen(os.path.join(o, 'evcc_rahmen', 'zustand.json'))[0] or {}
    chk('R5b Werte des Menschen nach Hand = 500 W (%s)' % ((z.get('rahmen') or {}).get('mensch')), ((z.get('rahmen') or {}).get('mensch') or {}).get('residual') == 500.0)
    # R5d RAHMEN_HAND_FELD_V1: der Mensch aendert nur die Reserve -- unsere Vorfahrt 30 bleibt unsere, frei setzt sie auf seine 10 zurueck, seine 800 W bleiben
    f, g, o = neu(residual=500.0, prio=10.0)
    absicht('rahmen', 1000, 30)
    lauf(g, o)
    f.st['residualPower'] = 800.0
    e = lauf(g, o, dt_s=30)
    z = (rahmen.json_lesen(os.path.join(o, 'evcc_rahmen', 'zustand.json'))[0] or {}).get('rahmen') or {}
    chk('R5d Hand nur an der Reserve -> PAUSE, Mensch 800 W / 10 %% (%s, %s)' % (e.get('status'), z.get('mensch')),
        str(e.get('status')).startswith('PAUSE') and z.get('mensch') == {'residual': 800.0, 'prio': 10.0} and len(f.post) == 2)
    absicht('frei')
    lauf(g, o, dt_s=60)
    chk('R5e0 frei in der Hand-Pause -> nichts gesendet (%s)' % f.post[2:], f.post[2:] == [])
    lauf(g, o, dt_s=960)
    chk('R5e frei nach der Hand-Pause -> nur die Vorfahrt zurueck auf 10, die 800 W des Menschen bleiben (%s)' % f.post[2:], f.post[2:] == [('prioritysoc', 10.0)] and f.st['residualPower'] == 800.0)
    zr = {'rahmen': {'mensch': {'residual': 500.0, 'prio': 0.0}, 'wir': None, 'hand_bis': f.t + 100}}
    chk('R5c Hand-Pause im eigenen Zustand -> kein Ziel', g._ziele({'wort': 'rahmen', 'zusatz': {'reserve_w': 2000}}, {'roh': {'residual': 500.0, 'prio': 0.0}}, zr) == {})
    # R6c ZP-Nr. 1: nur residual gelingt, prio scheitert -> die Reserve zaehlt nie doppelt, frei setzt beides zurueck
    f, g, o = neu(residual=300.0, prio=20.0)
    f.fehl_auf = 'prioritysoc'
    absicht('rahmen', 2000, 30)
    lauf(g, o)
    f.fehl_auf = None
    for i_ in range(3):
        lauf(g, o, dt_s=30 * (i_ + 1))
    chk('R6c Teil-Erfolg -> Reserve bleibt 2300, Vorfahrt kommt nach (%s)' % f.post, f.st['residualPower'] == 2300.0 and f.st['prioritySoc'] == 30.0
        and [x for x in f.post if x[0] == 'residualpower'] == [('residualpower', 2300.0)])
    absicht('frei')
    lauf(g, o, dt_s=200)
    chk('R6d frei nach Teil-Erfolg -> 300 W / 20 %% (%s)' % ((f.st['residualPower'], f.st['prioritySoc']),), f.st['residualPower'] == 300.0 and f.st['prioritySoc'] == 20.0)
    # R6e ZP-Nr. 11: der Mensch steht auf 100,5 W -- unser gerundeter Wert ist keine Hand
    f, g, o = neu(residual=100.5, prio=0.0)
    absicht('rahmen', 2000)
    lauf(g, o)
    e = lauf(g, o, dt_s=30)
    chk('R6e halbe Watt des Menschen -> keine Hand (%s)' % e.get('status'), not str(e.get('status')).startswith('PAUSE') and f.post == [('residualpower', 2100.0)])
    # R6f ZP-Nr. 7: Beenden direkt nach verlorener Antwort -> zurueck
    f, g, o = neu(residual=300.0, prio=0.0)
    f.verliere = 1
    absicht('rahmen', 2000)
    lauf(g, o)
    rahmen.beenden('evcc_rahmen', g, True, sw, o, anlage_mod=_Ohne())
    chk('R6f Beenden nach verlorener Antwort -> 300 W zurueck (%s)' % f.post, f.st['residualPower'] == 300.0)
    # R8 PRIO_UNTER_BUFFER_V1: Vorfahrt nie ueber bufferSoc (evcc lehnt das ab)
    f, g, o = neu(residual=0.0, prio=20.0)
    f.st['bufferSoc'] = 50
    absicht('rahmen', 0, 70)
    lauf(g, o)
    chk('R8 Vorfahrt 70 bei bufferSoc 50 -> 50 (%s)' % f.post, f.post == [('prioritysoc', 50.0)])
    # R7 FREMD_WIEDERHOLT_V1: eine Automation schreibt prioritySoc zurueck -> nach dem zweiten Mal STOPP zweiter Schreiber
    f, g, o = neu(residual=0.0, prio=20.0)
    absicht('rahmen', 0, 60)

    def lauf_t(dt_s):
        f.t = 1000.0 + dt_s
        return lauf(g, o, dt_s=dt_s)
    lauf_t(0)
    f.st['prioritySoc'] = 35.0   # die Automation
    e1 = lauf_t(60)
    lauf_t(1000)                 # nach der Pause stellen wir wieder an
    f.st['prioritySoc'] = 40.0   # die Automation wieder
    e2 = lauf_t(1100)
    n_post = len(f.post)
    e3 = lauf_t(1700)
    chk('R7 zweimal von aussen -> STOPP zweiter Schreiber, danach nichts gestellt (%s / %s / %s)' % (e1.get('status'), e2.get('status'), e3.get('status')),
        str(e1.get('status')).startswith('PAUSE') and str(e2.get('status')).startswith('STOPP') and str(e3.get('status')).startswith('STOPP') and len(f.post) == n_post)
    e4 = lauf_t(1100 + FREMD_FENSTER_S + 60)
    chk('R7b nach 6 h Ruhe -> kein STOPP mehr (%s)' % e4.get('status'), not str(e4.get('status')).startswith('STOPP'))
    # R6 Antwort verloren -> unser Wert erkannt, keine Hand; frei setzt zurueck
    f, g, o = neu()
    f.verliere = 1
    absicht('rahmen', 2000)
    lauf(g, o)
    absicht('frei')
    e = lauf(g, o, dt_s=30)
    chk('R6 Antwort verloren -> keine Hand, frei setzt 0 zurueck (%s, %s)' % (f.post, e.get('status')), f.post == [('residualpower', 2000.0), ('residualpower', 0.0)]
        and not str(e.get('status')).startswith('PAUSE'))
    # R7 Optimierer -> STOPP; R8 ohne Marker -> SCHATTEN; R9 evcc tot -> Fehler
    f, g, o = neu(optimierer=True)
    absicht('rahmen', 2000)
    e = lauf(g, o)
    chk('R7 evcc-Optimierer -> STOPP (%s)' % e.get('status'), f.post == [] and str(e.get('status')).startswith('STOPP'))
    # STOPP_ZURUECK_V1: haelt die App an, stehen Reserve und Vorfahrt wieder wie davor; was inzwischen jemand anders gestellt hat, bleibt
    f, g, o = neu(residual=300.0, prio=20.0)
    absicht('rahmen', 1500, 60)
    lauf(g, o)
    f.st['optimizerAutomatic'] = 'on'
    e = lauf(g, o, dt_s=30)
    chk('STOPP_ZURUECK_V1 Rahmen: zweiter Schreiber -> STOPP, Reserve und Vorfahrt des Menschen (%s, %s)' % (f.post[2:], e.get('status')), sorted(f.post[2:]) == [('prioritysoc', 20.0), ('residualpower', 300.0)] and str(e.get('status')).startswith('STOPP') and 'zurueckgenommen' in json.dumps(e['meldungen']))
    f.st['residualPower'] = 1800.0   # derselbe Wert wie unserer, jetzt von jemand anderem
    lauf(g, o, dt_s=60); lauf(g, o, dt_s=90)
    chk('STOPP_ZURUECK_V1 Rahmen: nur einmal (%s)' % f.post, len(f.post) == 4)
    f, g, o = neu(residual=300.0, prio=20.0)
    lauf(g, o)
    f.st['prioritySoc'] = 35.0
    e = lauf(g, o, dt_s=30)
    chk('STOPP_ZURUECK_V1 Rahmen: in der Pause nach einem Handgriff bleibt die Reserve (%s, %s)' % (f.post, e.get('status')), len(f.post) == 2 and str(e.get('status')).startswith('PAUSE'))
    f.st['optimizerAutomatic'] = 'on'
    lauf(g, o, dt_s=60)
    chk('STOPP_ZURUECK_V1 Rahmen: STOPP danach -> nur unsere Reserve geht zurueck, die fremde Vorfahrt 35 bleibt (%s)' % f.post, f.post[2:] == [('residualpower', 300.0)] and f.st['prioritySoc'] == 35.0)
    f, g, o = neu(residual=300.0, prio=20.0)
    lauf(g, o)
    f.st.update(optimizerAutomatic='on', prioritySoc=45.0)   # beides zugleich
    lauf(g, o, dt_s=30)
    chk('STOPP_ZURUECK_V1 Rahmen: fremder Wert und Optimierer im selben Lauf -> die 45 bleibt (%s)' % f.post, f.post[2:] == [('residualpower', 300.0)])
    f, g, o = neu(residual=300.0, prio=20.0)
    lauf(g, o); lauf(g, o, dt_s=15)   # der zweite Lauf hat unsere Reserve gelesen
    f.st['optimizerAutomatic'] = 'on'
    g.ablage = os.path.join(o, 'evcc_rahmen')
    from basis import treiber_entity as te_z
    alt_z, te_z.test_sperre = te_z.test_sperre, lambda *_a: (True, 'Schalt-Test laeuft')
    try:
        e = lauf(g, o, dt_s=30)
    finally:
        te_z.test_sperre = alt_z
    chk('STOPP_ZURUECK_V1 Rahmen: waehrend eines Schalt-Tests nichts gesendet (%s, %s)' % (f.post, e.get('status')), len(f.post) == 2 and 'Schalt-Test' in str(e.get('status')))
    absicht('rahmen', 2000)
    f, g, o = neu(marker=False)
    e = lauf(g, o)
    chk('R8 ohne Marker -> SCHATTEN (%s)' % e.get('status'), f.post == [] and str(e.get('status')).startswith('SCHATTEN'))
    f, g, o = neu()
    f.tot = True
    e = lauf(g, o)
    chk('R9 evcc tot -> nicht OK, nichts gesendet (%s)' % e.get('status'), f.post == [] and not str(e.get('status')).startswith('OK'))
    # R10 Beenden -> zurueck
    f, g, o = neu(residual=100.0)
    absicht('rahmen', 3000)
    lauf(g, o)
    rahmen.beenden('evcc_rahmen', g, True, sw, o, anlage_mod=_Ohne())
    chk('R10 Beenden -> 100 W zurueck (%s)' % f.post, f.post == [('residualpower', 3100.0), ('residualpower', 100.0)])
    # R11 Zusatz kaputt -> ABGELEHNT
    f, g, o = neu()
    absicht('rahmen', -5)
    e = lauf(g, o)
    chk('R11 reserve_w negativ -> ABGELEHNT (%s)' % e.get('status'), f.post == [] and str(e.get('status')).startswith('ABGELEHNT'))
    # R12 Stellweg-Test: +100 und zurueck; evcc antwortet nach dem Setzen nicht mehr -> Ruecksetzen versucht und gemeldet
    f = _RahmenAttrappe(residual=200.0)
    r = rahmen_stellweg_test('http://127.0.0.1:7070', True, http=f.http, schlaf=f.schlaf)
    chk('R12 Test -> 300 und zurueck 200 (%s)' % f.post, r.get('ok') is True and f.post == [('residualpower', 300.0), ('residualpower', 200.0)])
    f = _RahmenAttrappe()
    r = rahmen_stellweg_test('http://127.0.0.1:7070', False, http=f.http, schlaf=f.schlaf)
    chk('R12b Test ohne ausfuehren -> nur gelesen', r.get('ok') is None and f.post == [])
    # R13 Pflichten: App fuehrt den Akku -> Entladesperre und Netzladen muessen aus; Optimierer nur Hinweis
    f = _RahmenAttrappe()
    P = evcc_soll_pruefen(f.st, 'eigen', 'app')
    d = {x['feld']: x for x in P}
    chk('R13 Pruefung: Sperre/Netzladen/Waerme-Ladepunkt nicht ok, Optimierer ok (%s)' % sorted((k, v['ok']) for k, v in d.items()),
        not d['batteryDischargeControl']['ok'] and not d['batteryGridChargeLimit']['ok'] and d['optimizer']['ok'] and not d['waerme_ladepunkt']['ok']
        and d['optimizer']['setzbar'] is False and d['waerme_ladepunkt']['setzbar'] is False)
    chk('R13c Hausakku-Steller niemand -> keine Akku-Pflicht', [x['feld'] for x in evcc_soll_pruefen(f.st, 'niemand')] == ['optimizer'])
    chk('R13e Hausakku ueber evcc (unser Treiber) -> Akku-Pflicht gilt', [x['feld'] for x in evcc_soll_pruefen(f.st, 'evcc')] == ['batteryDischargeControl', 'batteryGridChargeLimit', 'optimizer'])
    chk('R13d Optimierer an -> nicht ok', not [x for x in evcc_soll_pruefen(dict(f.st, optimizerAutomatic='on'), 'niemand') if x['feld'] == 'optimizer'][0]['ok'])
    # R14 RAHMEN_WAECHTER_V1: wir_seit = Zeitpunkt unseres Setzens; im Lauf (ablage) nur mit frischem waechter.json, das rahmen RAHMEN_WAECHTER_V1 traegt
    f, g, o = neu(residual=300.0, prio=20.0)
    absicht('rahmen', 2500, 30)
    lauf(g, o)
    zr_ = lambda: (rahmen.json_lesen(os.path.join(o, 'evcc_rahmen', 'zustand.json'))[0] or {}).get('rahmen') or {}
    s1_ = zr_().get('wir_seit')
    chk('R14 erstes Setzen -> wir_seit = Uhr (%s)' % s1_, s1_ == 1000.0)
    f.t = 1030.0
    lauf(g, o, dt_s=30)
    chk('R14b gleicher Wert -> wir_seit bleibt (%s)' % zr_().get('wir_seit'), zr_().get('wir_seit') == 1000.0)
    absicht('rahmen', 3500, 30)
    f.t = 1060.0
    lauf(g, o, dt_s=60)
    chk('R14c anderer Wert -> neuer Lauf (%s)' % zr_().get('wir_seit'), zr_().get('wir_seit') == 1060.0 and f.st['residualPower'] == 3800.0)
    absicht('frei')
    lauf(g, o, dt_s=90)
    chk('R14d frei -> wir None, wir_seit weg (%s)' % zr_(), zr_().get('wir') is None and 'wir_seit' not in zr_())
    # R14e Antwort verloren: der Lauf ist der Zeitpunkt des Sendens
    f, g, o = neu(residual=0.0, prio=0.0)
    absicht('rahmen', 2000)
    f.verliere = 1
    lauf(g, o)
    zg_ = (rahmen.json_lesen(os.path.join(o, 'evcc_rahmen', 'zustand.json'))[0] or {}).get('rahmen') or {}
    f.t = 1100.0
    lauf(g, o, dt_s=30)
    zr2_ = (rahmen.json_lesen(os.path.join(o, 'evcc_rahmen', 'zustand.json'))[0] or {}).get('rahmen') or {}
    chk('R14e Antwort verloren -> gesendet_seit, danach wir mit wir_seit des Sendens (%s / %s)' % (zg_.get('gesendet_seit'), zr2_.get('wir_seit')),
        zg_.get('gesendet_seit') == 1000.0 and isinstance(zr2_.get('wir'), dict) and zr2_.get('wir_seit') == 1000.0 and 'gesendet_seit' not in zr2_)
    # R15 Pflicht im Lauf: ohne waechter.json kein Rahmen, Grund im Zustand
    f, g, o = neu(residual=300.0, prio=20.0)
    g.ablage = os.path.join(o, 'evcc_rahmen')
    absicht('rahmen', 2500, 30)
    lauf(g, o)
    chk('R15 ohne waechter.json -> nichts gesendet, Grund im Zustand (%s, %s)' % (f.post, zr_.__name__), f.post == []
        and 'nie gemeldet' in str(((rahmen.json_lesen(os.path.join(o, 'evcc_rahmen', 'zustand.json'))[0] or {}).get('rahmen') or {}).get('ohne_waechter')))
    wj_ = os.path.join(o, 'waechter.json')
    iso_ = lambda x: rahmen._dt.datetime.fromtimestamp(x, rahmen._dt.timezone.utc).isoformat()
    rahmen.atomar(wj_, {'fassung': 'WAERME_WAECHTER_V1', 'stand': iso_(f.t)})
    lauf(g, o, dt_s=30)
    chk('R15b Waechter ohne Rahmen (Integration zu alt) -> nichts gesendet (%s)' % f.post, f.post == [])
    rahmen.atomar(wj_, {'fassung': 'WAERME_WAECHTER_V1', 'stand': iso_(f.t), 'rahmen': 'RAHMEN_WAECHTER_V1'})
    lauf(g, o, dt_s=60)
    zo_ = (rahmen.json_lesen(os.path.join(o, 'evcc_rahmen', 'zustand.json'))[0] or {}).get('rahmen') or {}
    chk('R15c Waechter mit Rahmen frisch -> Rahmen gesetzt, kein Grund (%s)' % f.post, sorted(f.post) == [('prioritysoc', 30.0), ('residualpower', 2800.0)]
        and 'ohne_waechter' not in zo_)
    f.t += WAECHTER_FRISCH_S + 1
    lauf(g, o, dt_s=90)
    chk('R15d Waechter verstummt -> zurueck auf die Werte des Menschen (%s)' % f.post[2:], sorted(f.post[2:]) == [('prioritysoc', 20.0), ('residualpower', 300.0)])
    global RAHMEN_WAECHTER_PFLICHT
    alt_ = RAHMEN_WAECHTER_PFLICHT
    RAHMEN_WAECHTER_PFLICHT = False
    try:
        lauf(g, o, dt_s=120)
        chk('R15e Schalter aus -> Rahmen ohne Waechter (%s)' % f.post[4:], len(f.post) == 6)
    finally:
        RAHMEN_WAECHTER_PFLICHT = alt_
    chk('R15f Pflicht nur fuer den Rahmen, nie fuer die Waerme', EvccWaerme('http://127.0.0.1:7070')._ziele.__func__ is not EvccRahmen._ziele)
    zw_ = {}
    _wir_setzen(zw_, {'residual': 1.0, 'prio': 2.0}, 10.0)
    _wir_setzen(zw_, {'residual': 1.0, 'prio': 2.0}, 20.0)
    s_a = zw_.get('wir_seit')
    _wir_setzen(zw_, {'residual': 500.0, 'prio': 2.0}, 30.0)
    s_b = zw_.get('wir_seit')
    _wir_setzen(zw_, None, 40.0)
    chk('R15g _wir_setzen: gleicher Wert behaelt seit, anderer neu, None raeumt (%s %s %s)' % (s_a, s_b, zw_), s_a == 10.0 and s_b == 30.0 and zw_ == {'wir': None})
    # R16 PREISGRENZE_V1: je Ladepunkt laden | nicht | egal gegen evccs Strompreis; nie unter die Grenze des Menschen, nur schreiben, was etwas aendert
    def pg(wort='laden', eur=0.25, w2=None):
        o_ = {'1': {'wort': wort, 'eur': eur if wort == 'laden' else None}}
        if w2:
            o_['2'] = {'wort': w2, 'eur': None}
        return o_

    def pabsicht(W, wort='rahmen'):
        z = {'ab': rahmen.iso(t - rahmen._dt.timedelta(minutes=5)), 'bis': rahmen.iso(t + rahmen._dt.timedelta(hours=2)), 'wort': wort, 'zusatz': dict({'reserve_w': 0}, **({'preisgrenzen': W} if W is not None else {}))}
        rahmen.atomar(ap, {'fassung': 'ABSICHT_V1', 'verteiler': 'VERTEILER_V167', 'stand': rahmen.iso(t), 'status': 'OK', 'plan_status': 'OK', 'stellwege': {'evcc_rahmen': {'platz': 'auto', 'status': 'OK', 'zeilen': [z]}}})

    def pneu(mensch=None, tarif=0.24, ablage=True, **kw):
        f, g, o = neu(**kw)
        f.st.update(tariffGrid=tarif, smartCostAvailable=True)
        for lp in f.st['loadpoints']:
            lp['smartCostLimit'] = None
        f.st['loadpoints'][0]['smartCostLimit'] = mensch
        if ablage:
            g.ablage = os.path.join(o, 'evcc_rahmen')
        return f, g, o

    def wach(f, o, **kw):
        rahmen.atomar(os.path.join(o, 'waechter.json'), dict({'fassung': 'WAERME_WAECHTER_V1', 'stand': iso_(f.t), 'rahmen': 'RAHMEN_WAECHTER_V1', 'preis': 'PREIS_WAECHTER_V1'}, **kw))
    zst = lambda o: (rahmen.json_lesen(os.path.join(o, 'evcc_rahmen', 'zustand.json'))[0] or {}).get('rahmen') or {}
    f, g, o = pneu()
    wach(f, o)
    pabsicht(pg())
    e = lauf(g, o)
    chk('R16 laden -> Grenze 0,25 am Ladepunkt 1, sonst nichts (%s, %s)' % (f.post, zst(o).get('preis')), f.post == [('grenze1', 0.25)] and str(e.get('status')).startswith('OK')
        and zst(o)['preis'] == {'1': {'mensch': None, 'wir': 0.25, 'seit': 1000.0, 'titel': 'Carport'}})
    f2, g2, o2 = pneu()
    wach(f2, o2)
    e = lauf(_aelter(g2), o2)
    chk('R16a ANTWORT_ALT_V1: evcc bis 0.206, dieselbe Grenze und kein Fehler (%s, %s)' % (f2.post, e.get('status')), f2.post == [('grenze1', 0.25)] and str(e.get('status')).startswith('OK') and zst(o2)['preis']['1'].get('wir') == 0.25)
    from basis import stelljournal as sj_
    with open(os.path.join(o, 'evcc_rahmen', sj_.DATEI), encoding='utf-8') as fh_:
        J_ = [x_ for x_ in map(json.loads, fh_) if x_.get('feld') == 'preisgrenze']
    chk('R16b im Tagebuch: %s' % sj_.satz(J_), [(x['feld'], x['vorher'], x['gesetzt']) for x in J_] == [('preisgrenze', 'keine', 25.0)] and '25' in sj_.satz(J_) and 'ct' in sj_.satz(J_))
    pabsicht(pg(eur=0.26))
    lauf(g, o, dt_s=30)
    chk('R16c evcc laedt schon -> der neue Wert wird nicht geschrieben', len(f.post) == 1)
    f.st['tariffGrid'] = 0.30
    pabsicht(pg('egal'))
    lauf(g, o, dt_s=60)
    chk('R16d egal, der Preis liegt ueber der Grenze -> bleibt stehen', len(f.post) == 1)
    f.st['tariffGrid'] = 0.20
    pabsicht(pg('egal'))
    lauf(g, o, dt_s=90)
    chk('R16e egal -> bleibt stehen', len(f.post) == 1)
    pabsicht(pg('nicht'))
    lauf(g, o, dt_s=120)
    chk('R16f nicht laden, aber evcc wuerde -> keine Grenze mehr, wie der Mensch (%s)' % f.post[1:], f.post[1:] == [('grenze1', None)] and 'preis' not in zst(o))
    f, g, o = pneu()
    wach(f, o)
    pabsicht(pg())
    lauf(g, o)
    f.st['tariffGrid'] = 0.53
    pabsicht(pg('nicht'))
    lauf(g, o, dt_s=60)
    lauf(g, o, dt_s=90)
    chk('R16f2 PREIS_ZURUECK_V1: nicht laden, der Preis liegt ohnehin ueber der Grenze -> sie geht gleich zurueck, einmal (%s)' % f.post, f.post == [('grenze1', 0.25), ('grenze1', None)] and 'preis' not in zst(o))
    f, g, o = pneu(mensch=0.22)
    wach(f, o)
    pabsicht(pg(eur=0.21))
    f.st['tariffGrid'] = 0.20
    lauf(g, o)
    chk('R16g die Grenze des Menschen reicht -> nichts gesendet', f.post == [])
    pabsicht(pg('nicht'))
    lauf(g, o, dt_s=30)
    chk('R16h nicht laden, aber der Mensch will es unter 22 ct -> bleibt', f.post == [])
    f.st['tariffGrid'] = 0.24
    pabsicht(pg(eur=0.27, w2='nicht'))
    lauf(g, o, dt_s=60)
    pabsicht(None)
    f.t += PREIS_HALTEN_S - 10
    wach(f, o)
    lauf(g, o, dt_s=80)
    chk('R16i0 eine Rechnung faellt aus -> die Grenze bleibt noch stehen', f.post == [('grenze1', 0.27)])
    f.t += 20
    wach(f, o)
    lauf(g, o, dt_s=90)
    chk('R16i ohne Rechnung (kein Zusatz) -> zurueck auf die 22 ct des Menschen (%s)' % f.post, f.post == [('grenze1', 0.27), ('grenze1', 0.22)])
    pabsicht(pg(eur=0.27))
    lauf(g, o, dt_s=120)
    f.st['loadpoints'][0]['smartCostLimit'] = 0.19
    e = lauf(g, o, dt_s=150)
    chk('R16j von Hand geaendert -> diese Wallbox hat Ruhe, der Rahmen laeuft weiter (%s)' % zst(o), len(f.post) == 3 and 'preis' not in zst(o) and str(e.get('status')).startswith('OK') and 'Preisgrenze am Ladepunkt 1' in json.dumps(e))
    f.t += PREIS_HAND_S - 10
    wach(f, o)
    lauf(g, o, dt_s=180)
    chk('R16k0 waehrend der Pause nichts', len(f.post) == 3)
    f.t += 20
    wach(f, o)
    lauf(g, o, dt_s=200)
    chk('R16k nach der Pause gilt wieder der Plan, der neue Wert ist der des Menschen', len(f.post) == 4 and zst(o)['preis']['1']['mensch'] == 0.19)
    rahmen.beenden('evcc_rahmen', g, True, sw, o, anlage_mod=_Ohne())
    chk('R16l Beenden -> 0,19 (%s)' % f.post[4:], f.post[4:] == [('grenze1', 0.19)] and 'preis' not in zst(o))
    f, g, o = pneu()
    wach(f, o, preis='x')
    pabsicht(pg())
    lauf(g, o)
    chk('R17 die Integration nimmt die Grenze nicht zurueck -> keine Grenze, Grund im Zustand (%s)' % zst(o).get('ohne_preis_waechter'), f.post == [] and 'Preisgrenze nicht' in str(zst(o).get('ohne_preis_waechter')))
    wach(f, o)
    lauf(g, o, dt_s=30)
    f.t += WAECHTER_FRISCH_S + 1
    lauf(g, o, dt_s=60)
    chk('R17b Waechter verstummt -> zurueck (%s)' % f.post, f.post == [('grenze1', 0.25), ('grenze1', None)])
    f, g, o = pneu()
    wach(f, o)
    pabsicht(pg())
    f.verliere = 1
    e = lauf(g, o)
    z1 = zst(o).get('preis')
    lauf(g, o, dt_s=30)
    chk('R18 Antwort verloren -> erkannt, nicht noch einmal gesendet, keine Hand (%s / %s)' % (z1, zst(o)), f.post == [('grenze1', 0.25)] and z1['1'].get('gesendet') == [0.25] and zst(o)['preis']['1'] == {'mensch': None, 'wir': 0.25, 'seit': 1000.0, 'titel': 'Carport'})
    f.verliere = 1
    pabsicht(pg('nicht'))
    lauf(g, o, dt_s=60)
    lauf(g, o, dt_s=90)
    chk('R18b dasselbe beim Zuruecknehmen (%s)' % zst(o), f.post[1:] == [('grenze1', None)] and 'preis' not in zst(o))
    f, g, o = pneu()
    wach(f, o)
    pabsicht(pg())
    f.fehl_auf = 'smartcostlimit'
    e = lauf(g, o)
    f.fehl_auf = None
    e2 = lauf(g, o, dt_s=30)
    chk('R18c evcc lehnt ab -> gemeldet, danach neu versucht (%s)' % e.get('status'), 'Preisgrenze 1' in json.dumps(e) and f.post == [('grenze1', 0.25)] and str(e2.get('status')).startswith('OK'))
    f.t += RAHMEN_LUECKE_S + 1   # die App stand, der Waechter stellte zurueck
    f.st['loadpoints'][0]['smartCostLimit'] = None
    f.st['tariffGrid'] = 0.40
    pabsicht(pg('nicht'))
    lauf(g, o, dt_s=60)
    chk('R18d nach einer Laufluecke auf dem Wert des Menschen -> der Waechter, keine Hand (%s)' % zst(o), 'preis' not in zst(o))
    chk('R18e preis_abgleich: mit Luecke keine Hand, ohne Luecke Hand', [preis_abgleich({'preis': {'1': {'mensch': 0.2, 'wir': 0.25, 'seit': 1.0}}}, {'1': 0.2}, l_) is None for l_ in (True, False)] == [True, False])
    zz_ = {'preis': {'1': {'mensch': 0.05, 'wir': 0.3108, 'seit': 1.0}, '2': {'mensch': None, 'wir': 0.173, 'seit': 1.0}}}; nn_ = {'1': {'wort': 'nicht'}, '2': {'wort': 'nicht'}}
    chk('R18i PREIS_ZURUECK_V1: sagt der Plan nicht mehr laden, steht bei jedem Strompreis gleich wieder die Grenze des Menschen', [preis_ziele(zz_, {'1': 0.3108, '2': 0.173}, t_, nn_) for t_ in (0.53, 0.25, 0.15)] == [{'1': 0.05, '2': None}] * 3)
    chk('R18j seine eigene Grenze bleibt, wo evcc mit ihr nicht laedt, und egal laesst unsere stehen', preis_ziele({}, {'1': 0.05}, 0.53, nn_) == {} and preis_ziele(zz_, {'1': 0.3108, '2': 0.173}, 0.53, {'1': {'wort': 'egal'}, '2': {'wort': 'egal'}}) == {})
    chk('R18f preis_ziele: nie unter die Grenze des Menschen', preis_ziele({'preis': {'1': {'mensch': 0.2, 'wir': 0.25, 'seit': 1.0}}}, {'1': 0.25}, 0.3, {'1': {'wort': 'laden', 'eur': 0.15}}) == {'1': 0.2})
    f, g, o = pneu(residual=100.0)
    wach(f, o)
    f.st['smartCostAvailable'] = False
    pabsicht(pg())
    lauf(g, o)
    chk('R19 evcc ohne wechselnden Preis -> nichts gesendet', f.post == [])
    del f.st['loadpoints'][0]['smartCostLimit']
    f.st['smartCostAvailable'] = True
    lauf(g, o, dt_s=30)
    chk('R19b evcc ohne dieses Feld -> nichts gesendet', f.post == [])
    n_ = EvccRahmen('http://127.0.0.1:7070')
    chk('R19c kaputter Zusatz -> abgelehnt', all(n_.pruefe('rahmen', {'reserve_w': 0, 'preisgrenzen': x}) for x in ([], {'0': {'wort': 'nicht'}}, {'1': {'wort': 'x'}}, {'1': {'wort': 'laden', 'eur': None}}, {'1/mode': {'wort': 'nicht'}}, {'1': {'wort': 'laden', 'eur': 'x'}}))
        and n_.pruefe('rahmen', {'reserve_w': 0, 'preisgrenzen': pg(w2='egal')}) is None)
    # R27 FAHRPLAN_V1: ein Ladeplan in evcc wird an einem freien Tag ausgesetzt und danach wieder eingeschaltet (Regeln: Selbsttest von basis/fahrplan.py)
    tag_ = lambda n_: rahmen._dt.datetime.fromtimestamp(t.timestamp() + 86400 * n_, fahrplan.ort())
    zl_ = lambda an_=True: {'weekdays': [(tag_(1).weekday() + 1) % 7], 'time': '07:00', 'soc': 80, 'active': an_}

    def fabsicht(F, wort='rahmen', **kw):
        rahmen.atomar(os.path.join(tmp, fahrplan.AUFTRAG), dict({'fassung': fahrplan.DATEI_FASSUNG, 'stand': rahmen.iso(t), 'anpassen': True, 'autos': F or {}}, **kw))
        z = {'ab': rahmen.iso(t - rahmen._dt.timedelta(minutes=5)), 'bis': rahmen.iso(t + rahmen._dt.timedelta(hours=2)), 'wort': wort, 'zusatz': dict({'reserve_w': 0}, **({'fahrplaene': True} if F is not None else {}))}
        rahmen.atomar(ap, {'fassung': 'ABSICHT_V1', 'verteiler': 'VERTEILER_V167', 'stand': rahmen.iso(t), 'status': 'OK', 'plan_status': 'OK', 'stellwege': {'evcc_rahmen': {'platz': 'auto', 'status': 'OK', 'zeilen': [z]}}})

    def fneu(plan=PLAN_WAECHTER_FASSUNG):
        f, g, o = pneu()
        g.auftrag = os.path.join(tmp, fahrplan.AUFTRAG)
        f.t = t.timestamp()   # die Regeln rechnen mit Wochentagen
        f.st['vehicles'], h_, seit_ = {'auto_x': {'repeatingPlans': [zl_()], 'plan': None}}, f.http, f.t

        def http(m_, u_, t_, b_=None):
            if m_ == 'POST' and u_.endswith('/api/vehicles/auto_x/plan/repeating'):
                f.st['vehicles']['auto_x']['repeatingPlans'] = json.loads(b_)
                f.post.append(('wochenplan', [x['active'] for x in json.loads(b_)]))
                return 200, b_
            if m_ == 'POST' and '/api/vehicles/auto_x/plan/soc/' in u_:
                f.st['vehicles']['auto_x']['plan'] = {'soc': int(u_.split('/')[-2]), 'time': u_.split('/')[-1]}
                f.post.append(('einmal', int(u_.split('/')[-2])))
                return 200, json.dumps(f.st['vehicles']['auto_x']['plan'])
            return h_(m_, u_, t_)
        f.http = g.http = http
        wach(f, o, **({'plan': plan} if plan else {}))

        def weiter(s=60.0):   # ein Lauf, danach meldet sich der Waechter
            e = lauf(g, o, dt_s=f.t - seit_)
            f.t += s
            wach(f, o, **({'plan': plan} if plan else {}))
            return e
        return f, g, o, weiter
    frei_, faehrt_ = ({'auto_x': {'tage': {tag_(1).date().isoformat(): b_}}} for b_ in (False, True))
    f, g, o, weiter = fneu()
    fabsicht(frei_)
    weiter()
    chk('R27 zuerst angesagt, noch nichts geschrieben (%s)' % zst(o).get('plaene'), f.post == [] and zst(o)['plaene']['auto_x']['aus'])
    e = weiter()
    chk('R27a danach ausgesetzt, zurueckgelesen (%s, %s)' % (f.post, e.get('status')), f.post == [('wochenplan', [False])] and str(e.get('status')).startswith('OK'))
    with open(os.path.join(o, 'evcc_rahmen', sj_.DATEI), encoding='utf-8') as fh_:
        J_ = [x_ for x_ in map(json.loads, fh_) if x_.get('feld') == 'ladeplan']
    chk('R27b im Tagebuch und im Kanal ohne den Namen des Autos: %s' % sj_.satz(J_), len(J_) == 1 and 'auto_x' not in json.dumps([J_, e]) and 'Ladeplan' in sj_.satz(J_))
    weiter()
    chk('R27c steht -> nichts mehr', len(f.post) == 1)
    fabsicht(None)
    weiter()
    chk('R27d ohne den Zusatz wieder an (%s)' % f.post, f.post[1:] == [('wochenplan', [True])] and not zst(o).get('plaene'))
    f, g, o, weiter = fneu()
    fabsicht(frei_)
    weiter()
    weiter()
    kp_ = os.path.join(tmp, 'evcc_geraete.json')
    rahmen.atomar(kp_, {'fassung': 'EVCC_GERAETE_V1', 'geraete': {'auto_x': {'name': 'M\u00e4her', 'um': '', 'von': ''}}})
    fabsicht(frei_)
    weiter()
    weiter()
    chk('R27k als anderes Geraet angekreuzt: der Ladeplan ist wieder an und bleibt es (%s)' % f.post, f.post == [('wochenplan', [False]), ('wochenplan', [True])] and not zst(o).get('plaene'))
    os.unlink(kp_)
    for was_, tu_ in (('frei', lambda: fabsicht(None, 'frei')), ('beenden', None), ('Marker weg', None)):
        f, g, o, weiter = fneu()
        fabsicht(frei_)
        weiter(); weiter()
        if tu_:
            tu_(); weiter()
        elif was_ == 'beenden':
            rahmen.beenden('evcc_rahmen', g, True, sw, o, t, anlage_mod=_Ohne())
        else:
            normal_bei_nicht_scharf('evcc_rahmen', g, o, {'status': 'SCHATTEN', 'sperre': {'scharf_aufruf': True, 'steller_passt': True, 'marker': False}})
        chk('R27e %s -> wieder an (%s)' % (was_, f.post), f.post == [('wochenplan', [False]), ('wochenplan', [True])])
    f, g, o, weiter = fneu(plan=None)
    fabsicht(frei_)
    weiter(); weiter()
    chk('R27f ohne Waechter, der es zuruecknimmt, bleibt der Ladeplan (%s)' % zst(o).get('ohne_plan_waechter'), f.post == [] and zst(o).get('ohne_plan_waechter'))
    f, g, o, weiter = fneu()
    f.st['vehicles']['auto_x']['repeatingPlans'] = [dict(zl_(), weekdays=[(tag_(3).weekday() + 1) % 7])]
    fabsicht(faehrt_)
    e = weiter()
    chk('R27g faehrt ohne Plan -> ein einmaliger (%s, %s)' % (f.post, e.get('status')), f.post == [('einmal', 80)] and str(e.get('status')).startswith('OK'))
    f, g, o, weiter = fneu()   # ein Lauf ohne Schalten sagt nichts an
    fabsicht(frei_)
    weiter()
    a_ = bool(zst(o).get('plaene'))
    g.schatten = True
    e = [weiter(), weiter()][1]
    chk('R27l ohne Schalten nichts angesagt, auch die alte Ansage faellt weg, nichts gesendet (%s, %s)' % (zst(o).get('plaene'), f.post), a_ and not zst(o).get('plaene') and f.post == [])
    g.schatten = False
    weiter(), weiter()
    g.schatten = True
    weiter()
    s_ = zst(o)['plaene']['auto_x']['aus']
    fabsicht(None)
    g.schatten = False
    weiter()
    chk('R27m schon ausgesetzt bleibt gemerkt und kommt zurueck (%s)' % f.post, s_ and f.post == [('wochenplan', [False]), ('wochenplan', [True])] and not zst(o).get('plaene'))
    f, g, o, weiter = fneu()   # evcc nimmt das Aussetzen nicht an, dann ohne Schalten: der Rueckzug raeumt auf, die Hand bleibt
    fabsicht(frei_)
    h_n = g.http
    g.http = lambda m_, u_, t_, b_=None: (500, '') if u_.endswith('/plan/repeating') else h_n(m_, u_, t_, b_)
    weiter(), weiter()
    g.http, g.schatten = h_n, True
    z_ = json.load(open(os.path.join(o, 'evcc_rahmen', 'zustand.json')))
    v_ = bool(z_['rahmen'].get('plaene'))
    e = g.beenden(z_)
    chk('R27n nie angekommen, dann Rueckzug ohne Schalten: Merkzettel leer (%s, %s)' % (e, f.post), v_ and e['ok'] and not z_['rahmen'].get('plaene') and g.schatten is True and f.post == [])
    chk('R27h kaputter Zusatz -> abgelehnt', all(n_.pruefe('rahmen', {'reserve_w': 0, 'fahrplaene': x}) for x in ([], 1, 'ja')) and n_.pruefe('rahmen', {'reserve_w': 0, 'fahrplaene': True}) is None)
    for was_, kw_ in (('Schalter aus', {'anpassen': False}), ('Signal zu alt', {'stand': rahmen.iso(t - rahmen._dt.timedelta(hours=2))}), ('fremde Datei', {'fassung': 'x'})):
        f, g, o, weiter = fneu()
        fabsicht(frei_, **kw_)
        weiter(); weiter()
        chk('R27i %s -> evcc bleibt, wie es ist (%s)' % (was_, f.post), f.post == [])
    # R25 (zweite Runde 24.12.): Marker weg oder nicht_scharf, ohne dass Reserve oder Vorfahrt gestellt waeren
    for was_, sp_ in (('Marker weg', {'marker': False}), ('nicht scharf', {'marker': True, 'nicht_scharf': 'Nur zeigen'})):
        f, g, o = pneu(mensch=0.10)
        wach(f, o)
        pabsicht(pg(eur=0.30))
        lauf(g, o)
        normal_bei_nicht_scharf('evcc_rahmen', g, o, {'status': 'SCHATTEN', 'sperre': dict({'scharf_aufruf': True, 'steller_passt': True}, **sp_)})
        chk('R25 %s -> die Preisgrenze geht zurueck (%s)' % (was_, f.post), f.post == [('grenze1', 0.30), ('grenze1', 0.10)])
    # R26 der Stellweg fehlt in der Absicht / der Zusatz ist kaputt
    for was_ in ('fehlt', 'kaputt'):
        f, g, o = pneu(mensch=0.10)
        wach(f, o)
        pabsicht(pg(eur=0.30))
        lauf(g, o)
        if was_ == 'kaputt':
            pabsicht({'1': {'wort': 'quatsch', 'eur': None}})
        else:
            j_ = rahmen.json_lesen(ap)[0]
            j_['stellwege'] = {}
            rahmen.atomar(ap, j_)
        e = lauf(g, o, dt_s=60)
        chk('R26 Absicht %s -> die Preisgrenze geht zurueck (%s, %s)' % (was_, e.get('status'), f.post), str(e.get('status')).startswith(('NICHT GESTELLT', 'ABGELEHNT')) and f.post == [('grenze1', 0.30), ('grenze1', 0.10)])
    # R27 der Ladepunkt fehlt beim Beenden, ein anderer ist da
    f, g, o = pneu(mensch=0.10)
    wach(f, o)
    pabsicht(pg(eur=0.30))
    lauf(g, o)
    f.st['loadpoints'][0].update(title='Hof')
    f.st['loadpoints'][1].update(title='Garage')
    lauf(g, o, dt_s=30)
    a_ = f.st['loadpoints'].pop(0)
    z1 = rahmen.json_lesen(os.path.join(o, 'evcc_rahmen', 'zustand.json'))[0]
    w1, w2 = g.beenden(z1), g.beenden(z1)
    f.st['loadpoints'].append(a_)
    w3 = g.beenden(z1)
    chk('R27 Beenden, waehrend die Wallbox fehlt -> nicht fertig, bis sie wieder da ist, auch an anderer Stelle (%s / %s / %s)' % (w1, w3, f.post), not w1['ok'] and not w2['ok'] and w3['ok'] and f.post == [('grenze1', 0.30), ('grenze2', 0.10)])
    f.st['loadpoints'].pop()
    z1['rahmen']['preis_weg'] = {'Hof': {'mensch': 0.1, 'wir': 0.3, 'titel': 'Hof', 'weg_seit': f.t - PREIS_WEG_S - 1}}
    chk('R27b nach einem Tag gilt sie als entfernt', g.beenden(z1)['ok'] and 'preis_weg' not in z1['rahmen'])
    # R28 waehrend des Haltens faellt der Waechter aus
    f, g, o = pneu(mensch=0.10)
    wach(f, o)
    pabsicht(pg(eur=0.30))
    lauf(g, o)
    pabsicht(None)
    f.t += 600
    lauf(g, o, dt_s=60)
    chk('R28 ohne Waechter wird auch nicht gehalten (%s)' % f.post, f.post == [('grenze1', 0.30), ('grenze1', 0.10)])
    # R29 die Ruhe nach einem Handgriff gehoert zur Wallbox, nicht zur Nummer
    f, g, o = pneu(mensch=0.10)
    wach(f, o)
    pabsicht(pg(eur=0.30))
    f.st['loadpoints'][0]['title'] = 'Hof'
    lauf(g, o)
    f.st['loadpoints'][0]['smartCostLimit'] = 0.12
    lauf(g, o, dt_s=30)
    f.st['loadpoints'].insert(0, dict(f.st['loadpoints'][0], title='Neu', smartCostLimit=None))
    pabsicht({'1': {'wort': 'laden', 'eur': 0.30}, '2': {'wort': 'laden', 'eur': 0.30}})
    lauf(g, o, dt_s=60)
    chk('R29 Hand, danach kommt eine Wallbox davor -> die von Hand gestellte hat weiter Ruhe, die neue nicht (%s)' % f.post, f.post == [('grenze1', 0.30), ('grenze1', 0.30)] and list(zst(o)['preis_hand']) == ['2'])
    # R20 (Zweitpruefer 24.12.): die Grenze bleibt nie stehen
    f, g, o = pneu(mensch=0.10)
    wach(f, o)
    pabsicht(pg(eur=0.30))
    lauf(g, o)
    f.st['loadpoints'].insert(0, dict(f.st['loadpoints'][0], title='Neu', smartCostLimit=None))
    pabsicht(dict(pg('nicht'), **{'2': {'wort': 'nicht', 'eur': None}}))
    lauf(g, o, dt_s=30)
    chk('R20 ein neuer Ladepunkt davor -> die Grenze des Menschen kommt am richtigen zurueck (%s)' % f.post, f.post == [('grenze1', 0.30), ('grenze2', 0.10)] and 'preis' not in zst(o))
    z_ = lambda **k: dict({'mensch': None, 'wir': 0.3, 'titel': 'A'}, **k)

    def zu(z, L, T):
        z = json.loads(json.dumps(z))
        preis_zuordnen(z, L, T)
        return z
    chk('R20b getauscht, der Wert wandert mit', zu({'preis': {'1': z_()}}, {'1': None, '2': 0.3}, {'1': 'B', '2': 'A'}) == {'preis': {'2': z_()}})
    chk('R20c getauscht, der Wert haengt in evcc an der Nummer -> der Eintrag bleibt dort', zu({'preis': {'1': z_()}}, {'1': 0.3, '2': None}, {'1': 'B', '2': 'A'}) == {'preis': {'1': z_(titel='B')}})
    chk('R20d umbenannt', zu({'preis': {'1': z_()}}, {'1': 0.3}, {'1': 'C'}) == {'preis': {'1': z_(titel='C')}})
    w_ = zu({'preis': {'2': z_()}}, {'1': 0.1}, {'1': 'B'})
    chk('R20e der Ladepunkt fehlt -> der Eintrag wartet und kommt mit ihm wieder', w_ == {'preis_weg': {'A': z_(weg_seit=0.0)}} and zu(w_, {'1': 0.1, '2': None, '3': 0.3}, {'1': 'B', '2': 'C', '3': 'A'}) == {'preis': {'3': z_()}})
    chk('R20f zwei tauschen beide', zu({'preis': {'1': z_(), '2': z_(wir=0.2, titel='B')}}, {'1': 0.2, '2': 0.3}, {'1': 'B', '2': 'A'}) == {'preis': {'2': z_(), '1': z_(wir=0.2, titel='B')}})
    chk('R20h drei gleiche Titel, eine neue davor -> der Eintrag folgt unserem Wert', zu({'preis': {'1': z_(titel='W')}}, {'1': None, '2': 0.3, '3': None}, {'1': 'Neu', '2': 'W', '3': 'W'}) == {'preis': {'2': z_(titel='W')}}
        and zu({'preis': {'1': z_(titel='W'), '2': z_(titel='W', mensch=0.1)}}, {'1': None, '2': 0.3, '3': 0.3}, {'1': 'W', '2': 'W', '3': 'W'}) == {'preis': {'2': z_(titel='W'), '3': z_(titel='W', mensch=0.1)}})
    chk('R20l zwei gleiche Titel, eine neue davor, getauscht und ein Handgriff', zu({'preis': {'1': z_(titel='W'), '2': z_(titel='W', wir=0.2)}}, {'1': None, '2': 0.12, '3': 0.3}, {'1': 'Neu', '2': 'W', '3': 'W'}) == {'preis': {'3': z_(titel='W'), '2': z_(titel='W', wir=0.2)}})
    chk('R20m die Uhr springt zurueck -> der Eintrag wartet weiter', zu({'preis_weg': {'A': z_(weg_seit=10.0)}}, {'1': 0.1}, {'1': 'B'}) == {'preis_weg': {'A': z_(weg_seit=0.0)}})
    chk('R20i eine Wallbox entfernt, beide standen gleich -> die andere behaelt ihren Eintrag', zu({'preis': {'1': z_(mensch=0.1), '2': z_(titel='B')}}, {'1': 0.3}, {'1': 'B'}) == {'preis': {'1': z_(titel='B')}, 'preis_weg': {'A': z_(mensch=0.1, weg_seit=0.0)}})
    chk('R20j sie kommt mit einem anderen Wert wieder -> der gilt', zu({'preis_weg': {'A': z_(weg_seit=0.0)}}, {'1': 0.12}, {'1': 'A'}) == {})
    chk('R20k zwei gleiche Titel fehlen -> beide warten', len(zu({'preis': {'2': z_(), '3': z_(mensch=0.1)}}, {'1': None}, {'1': 'B'})['preis_weg']) == 2)
    chk('R20g evcc startet noch, ohne Titel, gleiche Titel -> unveraendert', all(zu({'preis': {'1': p_}}, L_, T_) == {'preis': {'1': p_}} for p_, L_, T_ in ((z_(), {}, {}), ({'mensch': None, 'wir': 0.3}, {'1': 0.3}, {'1': ''}), (z_(), {'1': 0.3, '2': 0.3}, {'1': 'A', '2': 'A'}))))
    f, g, o = pneu()
    wach(f, o)
    pabsicht(pg(w2='nicht'))
    lauf(g, o)
    f.st['loadpoints'][1]['smartCostLimit'] = 0.11   # Hand an der zweiten Wallbox, dann der evcc-Optimierer
    e = lauf(g, o, dt_s=30)
    chk('R21 Hand an einer Wallbox: die andere und der Rahmen laufen weiter (%s)' % e.get('status'), str(e.get('status')).startswith('OK') and '1' in zst(o)['preis'])
    f.st['optimizerAutomatic'] = 'on'
    e = lauf(g, o, dt_s=60)
    chk('R21b zweiter Schreiber -> STOPP, unsere Grenze ist zurueckgenommen (%s, %s)' % (e.get('status'), f.post), str(e.get('status')).startswith('STOPP') and f.post == [('grenze1', 0.25), ('grenze1', None)] and 'zurueckgenommen' in json.dumps(e))
    lauf(g, o, dt_s=90)
    chk('R21c ... einmal', len(f.post) == 2)
    f, g, o = pneu()
    wach(f, o)
    pabsicht(pg())
    lauf(g, o)
    f.st['residualPower'] = 900.0   # Hand an der Reserve: der Rahmen pausiert
    zv_ = zst(o)
    pabsicht({'1': {'wort': 'laden', 'eur': 0.25}})
    g2_ = json.loads(json.dumps(zv_))
    g2_['wir'] = {'residual': 500.0, 'prio': 0.0}
    zp_ = os.path.join(o, 'evcc_rahmen', 'zustand.json')
    rahmen.atomar(zp_, dict(rahmen.json_lesen(zp_)[0], rahmen=g2_))
    e = lauf(g, o, dt_s=30)
    chk('R21d Pause -> die Grenze bleibt solange nicht stehen (%s, %s)' % (e.get('status'), f.post), str(e.get('status')).startswith('PAUSE') and f.post == [('grenze1', 0.25), ('grenze1', None)])
    f, g, o = pneu()
    wach(f, o)
    pabsicht(pg())
    lauf(g, o)
    lp_, f.st['loadpoints'] = f.st['loadpoints'], []
    z1 = rahmen.json_lesen(os.path.join(o, 'evcc_rahmen', 'zustand.json'))[0]
    w1 = g.beenden(z1)
    f.st['loadpoints'] = lp_
    w2 = g.beenden(z1)
    chk('R22 Beenden, waehrend evcc startet -> nicht fertig, danach zurueck (%s / %s)' % (w1, w2), w1['ok'] is False and w2['ok'] is True and f.post == [('grenze1', 0.25), ('grenze1', None)])
    f, g, o = pneu()
    wach(f, o)
    f.st.update(smartCostType='co2', tariffGrid=200.0)
    pabsicht(pg())
    lauf(g, o)
    chk('R23 evcc rechnet in Gramm CO2 -> keine Preisgrenze', f.post == [])
    f, g, o = pneu(mensch=0.21544)
    wach(f, o)
    pabsicht(pg())
    lauf(g, o)
    pabsicht(pg('laden', eur=9.0))
    f.st['tariffGrid'] = 0.23
    lauf(g, o, dt_s=30)
    chk('R24 der Mensch bekommt genau seinen Wert zurueck; ein unsinniger Preis zaehlt wie nicht (%s)' % f.post, f.post == [('grenze1', 0.25), ('grenze1', 0.21544)])
    global PREISGRENZE
    PREISGRENZE = False
    try:
        f, g, o = pneu()
        wach(f, o)
        pabsicht(pg())
        lauf(g, o)
        chk('R19d Schalter aus -> keine Grenze', f.post == [])
    finally:
        PREISGRENZE = True
    f, g, o = neu(residual=300.0, prio=20.0)
    aus_ = []
    try:
        schleife(g, 'evcc_rahmen', False, None, o, ap, TAKT_S, None, True, uhr=f.uhr, schlaf=f.schlaf, aus=aus_.append)
    except Exception:   # noqa: BLE001 -- hier zaehlt nur die Ablage
        pass
    chk('R15h schleife setzt die Ablage des Rahmens (%s)' % g.ablage, g.ablage == os.path.join(o, 'evcc_rahmen'))
    # R17 RAHMEN_APP_V1: der App-Lauf je Minute (--einmal) laesst unseren Rahmen stehen (kein Beenden); ohne Schalter beendet er wie vorher
    for an_ in (True, False):
        global RAHMEN_APP
        alt_ra = RAHMEN_APP
        RAHMEN_APP = an_
        try:
            f, g, o = neu(residual=300.0, prio=20.0)
            absicht('rahmen', 2500, 30)
            rahmen.atomar(os.path.join(o, 'waechter.json'), {'fassung': 'WAERME_WAECHTER_V1', 'stand': rahmen._dt.datetime.fromtimestamp(f.t, rahmen._dt.timezone.utc).isoformat(),
                                                           'rahmen': 'RAHMEN_WAECHTER_V1'})
            aus_ = []
            alt_l = rahmen.lauf
            rahmen.lauf = lambda *a_, **k_: alt_l(*a_, anlage_mod=_Ohne(), **k_)
            try:
                schleife(g, 'evcc_rahmen', True, sw, o, ap, TAKT_S, None, True, uhr=f.uhr, schlaf=f.schlaf, aus=aus_.append, jetzt=lambda: t)
            finally:
                rahmen.lauf = alt_l
            if an_:
                chk('R17 einmal im App-Lauf -> Rahmen gesetzt, kein Beenden (%s, %s)' % (f.st['residualPower'], aus_),
                    f.st['residualPower'] == 2800.0 and any('ohne Beenden' in x for x in aus_))
                chk('R17d mit Marker und scharf sagt der Lauf Ladeplaene an', g.schatten is False)
            else:
                chk('R17b Schalter aus -> einmal beendet, zurueck auf den Menschen (%s)' % f.st['residualPower'], f.st['residualPower'] == 300.0)
            if an_:   # R17c Rueckzug (--einmal --rueckzug ohne --scharf, Marker weg): unser Rahmen geht zurueck auf den Menschen
                os.remove(os.path.join(o, 'evcc_rahmen', rahmen.MARKER))
                alt_l = rahmen.lauf
                rahmen.lauf = lambda *a_, **k_: alt_l(*a_, anlage_mod=_Ohne(), **k_)
                try:
                    schleife(g, 'evcc_rahmen', False, sw, o, ap, TAKT_S, None, True, uhr=f.uhr, schlaf=f.schlaf, aus=aus_.append, jetzt=lambda: t, rueckzug=True)
                except TypeError as ex_:
                    aus_.append('TypeError %s' % ex_)
                finally:
                    rahmen.lauf = alt_l
                chk('R17c Rueckzug ohne scharf -> zurueck auf 300 W / 20 %% (%s)' % ((f.st['residualPower'], f.st['prioritySoc']),),
                    f.st['residualPower'] == 300.0 and f.st['prioritySoc'] == 20.0)
                chk('R17e ohne scharf oder Marker nicht', g.schatten is True)
        finally:
            RAHMEN_APP = alt_ra
    # R18 RAHMEN_APP_V1 Stellweg-Test mit Sperre und Bericht (steller eigen); die Sperre haelt den Treiber an
    f, g, o = neu(residual=300.0, prio=20.0)
    so_ = os.path.join(o, 'evcc_rahmen')
    be_ = os.path.join(o, 'bericht')
    gesehen_ = []
    schlaf0_ = f.schlaf

    def schlaf_(x):
        gesehen_.append(os.path.exists(os.path.join(so_, 'test.json')))
        schlaf0_(x)
    az_, ae_ = _anzeige_probe()
    r = rahmen_stellweg_test('http://127.0.0.1:7070', True, http=f.http, schlaf=schlaf_, bericht=be_, sperre_ordner=so_, zeige=az_)
    E_ = ae_('bestanden')
    chk('R19 SCHALT_TEST_V1: fuenf Schritte, alle ok, die Werte stehen im Text (%s)' % [e_['text'] for e_ in E_],
        [e_['stand'] for e_ in E_] == ['ok'] * 5 and '300 W' in E_[0]['text'] and '400 W' in E_[2]['text'] and '300 W' in E_[3]['text'])
    bj_ = rahmen.json_lesen(r.get('bericht') or os.path.join(o, 'x'))[0] or {}
    chk('R18 Test mit Sperre: +100 und zurueck, Bericht steller eigen, test.json weg (%s, %s)' % (f.post, bj_.get('steller')),
        r.get('ok') is True and f.post == [('residualpower', 400.0), ('residualpower', 300.0)] and bj_.get('fassung') == 'STELLWEG_TEST_V1'
        and bj_.get('stellweg') == 'evcc_rahmen' and bj_.get('steller') == 'eigen' and bj_.get('ergebnis') == 'bestanden' and not os.path.exists(os.path.join(so_, 'test.json'))
        and gesehen_[:1] == [True])
    f2 = _RahmenAttrappe(residual=300.0, prio=20.0)
    f2.fehl_auf = 'residualpower'
    az_, ae_ = _anzeige_probe()
    r2 = rahmen_stellweg_test('http://127.0.0.1:7070', True, http=f2.http, schlaf=f2.schlaf, bericht=be_, zeige=az_)
    E_ = ae_('fehl')
    chk('R19b SCHALT_TEST_V1: Stellen gescheitert -> genau dieser Schritt rot (%s)' % [e_['stand'] for e_ in E_], [e_['stand'] for e_ in E_][:2] == ['ok', 'fehler'] and E_[3]['stand'] == 'ok')
    bj2_ = rahmen.json_lesen(r2.get('bericht') or os.path.join(o, 'x'))[0] or {}
    chk('R18b Test gescheitert -> Bericht gescheitert (%s)' % bj2_.get('ergebnis'), r2.get('ok') is False and bj2_.get('ergebnis') == 'gescheitert')
    f, g, o = neu(residual=300.0, prio=20.0)
    g.ablage = os.path.join(o, 'evcc_rahmen')
    rahmen.atomar(os.path.join(o, 'waechter.json'), {'fassung': 'WAERME_WAECHTER_V1', 'stand': rahmen._dt.datetime.fromtimestamp(f.t, rahmen._dt.timezone.utc).isoformat(), 'rahmen': 'RAHMEN_WAECHTER_V1'})
    rahmen.atomar(os.path.join(o, 'evcc_rahmen', 'test.json'), {'fassung': 'STELLWEG_TEST_V1', 'stellweg': 'evcc_rahmen', 'bis': rahmen.iso(rahmen.jetzt() + rahmen._dt.timedelta(minutes=10))})
    absicht('rahmen', 2500, 30)
    lauf(g, o)
    chk('R18c test.json -> der Treiber stellt nichts (%s)' % f.post, f.post == [])
    os.remove(os.path.join(o, 'evcc_rahmen', 'test.json'))
    lauf(g, o, dt_s=30)
    chk('R18d test.json weg -> Rahmen wieder gestellt (%s)' % f.post, sorted(f.post) == [('prioritysoc', 30.0), ('residualpower', 2800.0)])
    # R18e RAHMEN_TEST_SIGNAL_V1: Abbruch (Signal) zwischen Heben und Zuruecksetzen -> zurueck, test.json weg, Ergebnis abgebrochen
    f, g, o = neu(residual=300.0, prio=20.0)
    so_ = os.path.join(o, 'evcc_rahmen')
    http0_ = f.http

    def http_ab(m_, u_, to_):
        r_ = http0_(m_, u_, to_)
        if m_ == 'POST' and u_.endswith('/400'):
            raise KeyboardInterrupt('Signal 15')
        return r_
    try:
        az_, ae_ = _anzeige_probe()
        r = rahmen_stellweg_test('http://127.0.0.1:7070', True, http=http_ab, schlaf=f.schlaf, sperre_ordner=so_, zeige=az_)
    except KeyboardInterrupt:   # der Abbruch darf nie aus dem Test heraus (sonst kein Ergebnis, kein BEFUND)
        r = {'ok': 'durchgereicht'}
    chk('R18e Signal nach dem Heben -> zurueck auf 300, test.json weg, abgebrochen (%s, %s)' % (f.post, r.get('grund')),
        r.get('ok') is False and 'abgebrochen' in str(r.get('grund')) and f.st['residualPower'] == 300.0 and not os.path.exists(os.path.join(so_, 'test.json')))
    E_ = ae_('fehl')
    chk('R19c SCHALT_TEST_V1: Abbruch mitten drin -> rot, das Zurueckstellen gruen (%s)' % [e_['stand'] for e_ in E_], [e_['stand'] for e_ in E_] == ['ok', 'ok', 'fehler', 'ok', 'entfallen'] and 'abgebrochen' in E_[2]['text'])
    # R18f Signal in der Wartezeit -> KEIN TEST, nichts gestellt, test.json weg
    f, g, o = neu(residual=300.0, prio=20.0)
    so_ = os.path.join(o, 'evcc_rahmen')

    def schlaf_ab(x):
        raise KeyboardInterrupt('Signal 15')
    r = rahmen_stellweg_test('http://127.0.0.1:7070', True, http=f.http, schlaf=schlaf_ab, sperre_ordner=so_, bericht=os.path.join(o, 'b'))
    chk('R18f Signal in der Wartezeit -> KEIN TEST, nichts gesendet, test.json weg, kein Bericht (%s, %s)' % (f.post, r.get('grund')),
        r.get('ok') is False and str(r.get('grund')).startswith('KEIN TEST') and f.post == [] and not os.path.exists(os.path.join(so_, 'test.json'))
        and r.get('bericht') is None)
    # R18g RAHMEN_TEST_SPUR_V1: der Test starb gehoben (SIGKILL), Sperre abgelaufen -> der Treiber nimmt den Wert als seinen und frei setzt zurueck
    for scharf_vor in (False, True):
        f, g, o = neu(residual=300.0, prio=20.0)
        g.ablage = os.path.join(o, 'evcc_rahmen')
        rahmen.atomar(os.path.join(o, 'waechter.json'), {'fassung': 'WAERME_WAECHTER_V1', 'stand': rahmen._dt.datetime.fromtimestamp(f.t, rahmen._dt.timezone.utc).isoformat(), 'rahmen': 'RAHMEN_WAECHTER_V1'})
        v_ = {'residual': 300.0, 'prio': 20.0}
        if scharf_vor:
            absicht('rahmen', 2500, 30)
            lauf(g, o)
            v_ = {'residual': 2800.0, 'prio': 30.0}
        f.st['residualPower'] = v_['residual'] + 100
        rahmen.atomar(os.path.join(o, 'evcc_rahmen', 'test.json'), {'fassung': 'STELLWEG_TEST_V1', 'stellweg': 'evcc_rahmen', 'bis': rahmen.iso(rahmen.jetzt() - rahmen._dt.timedelta(minutes=1)),
                                                                   'gesendet': {'residual': v_['residual'] + 100, 'prio': v_['prio']}, 'vorher': v_})
        absicht('frei')
        n0_ = len(f.post)
        e = lauf(g, o, dt_s=30)
        chk('R18g%s Spur eines toten Tests -> keine Hand, frei setzt 300 W / 20 %% zurueck, test.json weg (%s, %s)' % ('2' if scharf_vor else '', e.get('status'), f.post[n0_:]),
            not str(e.get('status')).startswith('PAUSE') and f.st['residualPower'] == 300.0 and f.st['prioritySoc'] == 20.0
            and not os.path.exists(os.path.join(o, 'evcc_rahmen', 'test.json')))
    # R18h Rueckzug (beenden) waehrend der Sperre schreibt nicht; nach dem Test (Spur) nimmt beenden die gehobene Reserve zurueck
    f, g, o = neu(residual=300.0, prio=20.0)
    g.ablage = os.path.join(o, 'evcc_rahmen')
    z_ = {'rahmen': {'mensch': {'residual': 300.0, 'prio': 20.0}, 'wir': {'residual': 2800.0, 'prio': 30.0}}}
    f.st['residualPower'], f.st['prioritySoc'] = 2900.0, 30.0
    rahmen.atomar(os.path.join(o, 'evcc_rahmen', 'test.json'), {'fassung': 'STELLWEG_TEST_V1', 'stellweg': 'evcc_rahmen', 'bis': rahmen.iso(rahmen.jetzt() + rahmen._dt.timedelta(minutes=10)),
                                                               'gesendet': {'residual': 2900.0, 'prio': 30.0}, 'vorher': {'residual': 2800.0, 'prio': 30.0}})
    b1_ = g.beenden(z_)
    chk('R18h beenden waehrend des Tests -> nichts gesendet (%s, %s)' % (b1_.get('text'), f.post), f.post == [] and b1_.get('gesendet') is False)
    rahmen.atomar(os.path.join(o, 'evcc_rahmen', 'test.json'), {'fassung': 'STELLWEG_TEST_V1', 'stellweg': 'evcc_rahmen', 'bis': rahmen.iso(rahmen.jetzt() - rahmen._dt.timedelta(minutes=1)),
                                                               'gesendet': {'residual': 2900.0, 'prio': 30.0}, 'vorher': {'residual': 2800.0, 'prio': 30.0}})
    g.beenden(z_)
    chk('R18h2 beenden nach totem Test -> 300 W / 20 %% (%s)' % f.post, f.st['residualPower'] == 300.0 and f.st['prioritySoc'] == 20.0)
    f, g, o = neu(residual=400.0, prio=20.0)   # R18h3: der Treiber hatte nichts gestellt (wir leer), der Test starb gehoben -- nur die Spur kennt den Wert davor
    g.ablage = os.path.join(o, 'evcc_rahmen')
    rahmen.atomar(os.path.join(o, 'evcc_rahmen', 'test.json'), {'fassung': 'STELLWEG_TEST_V1', 'stellweg': 'evcc_rahmen', 'bis': rahmen.iso(rahmen.jetzt() - rahmen._dt.timedelta(minutes=1)),
                                                               'gesendet': {'residual': 400.0, 'prio': 20.0}, 'vorher': {'residual': 300.0, 'prio': 20.0}})
    g.beenden({})
    chk('R18h3 beenden, wir leer, Spur -> zurueck auf 300 W (%s)' % f.post, f.st['residualPower'] == 300.0)
    # R16 RAHMEN_LUECKE_V1: der Treiber stand > 300 s, der Waechter setzte auf den Menschen zurueck -> keine Hand, keine Pause, der Plan hebt wieder
    f, g, o = neu(residual=300.0, prio=20.0)
    absicht('rahmen', 2500, 30)
    lauf(g, o)
    f.t += RAHMEN_LUECKE_S + 10
    f.st['residualPower'], f.st['prioritySoc'] = 300.0, 20.0
    e = lauf(g, o, dt_s=30)
    zl_ = (rahmen.json_lesen(os.path.join(o, 'evcc_rahmen', 'zustand.json'))[0] or {}).get('rahmen') or {}
    chk('R16 Ruecknahme durch den Waechter nach Luecke -> keine Hand, wieder gehoben (%s, %s)' % (e.get('status'), f.post[2:]),
        not str(e.get('status')).startswith('PAUSE') and not zl_.get('hand_log') and sorted(f.post[2:]) == [('prioritysoc', 30.0), ('residualpower', 2800.0)])
    f, g, o = neu(residual=300.0, prio=20.0)
    absicht('rahmen', 2500, 30)
    lauf(g, o)
    f.t += 30
    f.st['residualPower'] = 300.0
    e = lauf(g, o, dt_s=30)
    chk('R16b ohne Luecke bleibt es Hand (%s)' % e.get('status'), str(e.get('status')).startswith('PAUSE'))
    f, g, o = neu(residual=300.0, prio=20.0)
    absicht('rahmen', 2500, 30)
    lauf(g, o)
    f.t += RAHMEN_LUECKE_S + 10
    f.st['residualPower'] = 900.0
    e = lauf(g, o, dt_s=30)
    chk('R16c nach Luecke ein dritter Wert -> Hand (%s)' % e.get('status'), str(e.get('status')).startswith('PAUSE'))


def _selbsttest_last(chk, tmp, t):   # ANSCHLUSS_LAST_V1: die Grenze am Hausanschluss am Auto und an der Waermepumpe ueber evcc
    from basis import anschluss

    class Haus(object):
        kw, netzladen = 11.0, False

        def nicht_scharf(self):
            return {}

        def einstellung(self, _k):
            return self.kw, 'app'

        def hat(self, _b):
            return self.netzladen

        def stellweg(self, _n):
            return {'steller': 'evcc'}

        def kennwert(self, _p, n):
            return {'aufnahme_kw': 3.0}.get(n)

    class Welt(object):
        def __init__(self, name, wort, klasse, grund, lps, **zus):
            self.o, self.name, self.wort, self.zus, self.grund, self.lps, self.min, self.a = tempfile.mkdtemp(dir=tmp), name, wort, zus, grund, lps, 0, Haus()
            os.makedirs(os.path.join(self.o, name)); open(os.path.join(self.o, name, rahmen.MARKER), 'w').close()
            self.t, self.akku, self.spur = 1.0e9, 0.0, ''
            self.g = klasse('http://127.0.0.1:7070', http=self.http, uhr=lambda: self.t, schlaf=lambda s_: None, mono=lambda: self.t, **({'totmann_aussen': True} if klasse is EvccWaerme else {}))
            self.g.ablage, self.g.anschluss_scharf, self.g.anschluss_anlage = os.path.join(self.o, name), True, self.a

        def http(self, methode, url, _timeout):
            for lp in self.lps:
                lp['chargePower'] = lp['_w'] if lp['mode'] == 'now' and lp.get('connected') is not False else 0.0
            if methode == 'GET':
                last = None if self.grund is None else self.grund + sum(lp['chargePower'] for lp in self.lps) - self.akku
                return 200, json.dumps({'loadpoints': self.lps, 'grid': {} if last is None else {'power': last}, 'battery': {'power': self.akku}})
            m = re.match(r'^.*/api/loadpoints/([0-9]+)/mode/([a-z]+)$', url)
            self.lps[int(m.group(1)) - 1]['mode'] = m.group(2)
            return 200, json.dumps(m.group(2))

        def minuten(self, n):
            ap = os.path.join(self.o, 'absicht.json')
            sw = {'name': self.name, 'platz': self.name, 'steller': self.g.treiber, 'normal': {'wort': 'frei' if self.name == 'auto' else 'normal', 'zusatz': {}, 'text': 'x'}, 'schutz': [], 'hand_pause_s': 900}
            for _ in range(n):
                self.t += 60.0; self.min += 1
                j = t + rahmen._dt.timedelta(minutes=self.min)
                z = {'ab': rahmen.iso(j - rahmen._dt.timedelta(minutes=5)), 'bis': rahmen.iso(j + rahmen._dt.timedelta(hours=2)), 'wort': self.wort, 'zusatz': self.zus}
                rahmen.atomar(ap, {'fassung': 'ABSICHT_V1', 'verteiler': 'VERTEILER_V144', 'stand': rahmen.iso(j), 'status': 'OK', 'plan_status': 'OK',
                                   'stellwege': {self.name: {'platz': self.name, 'status': 'OK', 'zeilen': [z]}}})
                self.e = rahmen.lauf(self.name, self.g, True, sw, self.g.schutz() if self.name == 'sg_ready' else None, self.o, ap, j, anlage_mod=self.a)
                self.spur += ''.join('L' if lp['mode'] == 'now' else '-' for lp in self.lps) + ' '
            return self.spur.split()

    class Vor(Welt):   # ANSCHLUSS_RAHMEN_V1: die App setzt nur die Preisgrenze, evcc laedt darauf hin voll
        tarif, gibt, sperrt, preis_w, kaputt = 0.2, 0.0, False, 'PREIS_WAECHTER_V1', False

        def http(self, methode, url, _timeout):
            for lp in self.lps:
                g = lp['smartCostLimit']
                lp['chargePower'] = 0.0 if not lp['connected'] else lp['_w'] if lp['mode'] == 'now' or g is not None and g >= self.tarif else lp.get('_sonne', 0.0)
            m = re.match(r'^.*/api/loadpoints/([0-9]+)/smartcostlimit(?:/([-0-9.]+))?$', url)
            if m and self.kaputt in (True, m.group(1)):
                return 500, 'x'
            if m:
                self.lps[int(m.group(1)) - 1]['smartCostLimit'] = None if methode == 'DELETE' else float(m.group(2))
                return 200, json.dumps(self.lps[int(m.group(1)) - 1]['smartCostLimit'])
            return 200, json.dumps({'loadpoints': self.lps, 'grid': {'power': self.grund + sum(lp['chargePower'] - lp.get('_sonne', 0.0) for lp in self.lps)}, 'battery': {'power': self.gibt}, 'batteryDischargeControl': self.sperrt, 'residualPower': 0, 'prioritySoc': 0,
                                    'smartCostAvailable': True, 'smartCostType': 'price', 'tariffGrid': self.tarif})

        def minuten(self, n):
            s_ = []
            for _ in range(n):
                rahmen.atomar(os.path.join(self.o, 'waechter.json'), {'fassung': 'WAERME_WAECHTER_V1', 'stand': rahmen.iso(rahmen._dt.datetime.fromtimestamp(self.t + 60.0, t.tzinfo)), 'rahmen': 'RAHMEN_WAECHTER_V1', 'preis': self.preis_w})
                Welt.minuten(self, 1)
                s_.append(''.join('-' if lp['smartCostLimit'] is None else 'M' if lp['smartCostLimit'] == lp.get('_mensch') else 'L' for lp in self.lps))
            return s_

    def vor(grund, a=None, b=None, w1='laden', w2='laden'):
        lps = [dict({'title': x, 'mode': 'pv', 'connected': True, 'chargerFeatureHeating': False, 'effectiveMaxCurrent': 16, 'phasesConfigured': 1, 'smartCostLimit': None, '_w': 3680.0}, **(k or {})) for x, k in (('A', a), ('B', b))]
        return Vor('evcc_rahmen', 'rahmen', EvccRahmen, grund, lps, reserve_w=0, preisgrenzen={'1': {'wort': w1, 'eur': 0.25}, '2': {'wort': w2, 'eur': 0.3}})
    w = vor(500.0); s_ = w.minuten(3)
    chk('ANSCHLUSS_RAHMEN: zwei Autos passen hinein, beide laden vor (%s, %s)' % (' '.join(s_), w.e.get('status')), s_ == ['LL'] * 3)
    j_ = anschluss._last_lesen(os.path.join(w.o, 'evcc_rahmen', anschluss.LAST_DATEI))
    chk('ANSCHLUSS_RAHMEN: ... und tragen sich als Last ein (%s)' % j_, (j_.get('an'), j_.get('w'), j_.get('rang')) == (True, 7360, anschluss.RANG_VORLADEN))
    w = vor(5000.0); s_ = w.minuten(5)
    chk('ANSCHLUSS_RAHMEN: nur eines passt -> das mit der hoeheren Grenze, das andere wartet (%s, %s)' % (' '.join(s_), w.e['meldungen']), s_ == ['-L'] * 5 and any('Hausanschluss' in m for m in w.e['meldungen']))
    w.grund = 500.0; s_ = w.minuten(4)
    chk('ANSCHLUSS_RAHMEN: ... und laedt, sobald Platz ist (%s)' % ' '.join(s_), s_[-1] == 'LL')
    w.grund = 9000.0; s_ = w.minuten(14)
    chk('ANSCHLUSS_RAHMEN: zu viel im Haus -> nach gut einer Minute ist die Grenze zurueck, eine Viertelstunde lang (%s)' % ' '.join(s_), s_[:3] in (['LL', 'LL', '--'], ['LL', '--', '--']) and set(s_[3:]) == {'--'})
    w.grund = 500.0; s_ = w.minuten(5)
    chk('ANSCHLUSS_RAHMEN: ... danach wieder (%s)' % ' '.join(s_), s_[-1] == 'LL')
    w = vor(500.0, a={'smartCostLimit': 0.22, '_mensch': 0.22}, w2='nicht'); w.minuten(2); w.grund = 9000.0; s_ = w.minuten(4)
    j_ = anschluss._last_lesen(os.path.join(w.o, 'evcc_rahmen', anschluss.LAST_DATEI))
    chk('ANSCHLUSS_RAHMEN: laedt es auf die Grenze des Menschen hin, bleibt sie, und das ist nicht unsere Last (%s, %s)' % (' '.join(s_), j_), s_ == ['M-'] * 4 and j_.get('an') is False)
    w = vor(500.0, a={'smartCostLimit': 0.15, '_mensch': 0.15}, w2='nicht'); s_ = w.minuten(2); w.grund = 9000.0; s_ += w.minuten(4)
    chk('ANSCHLUSS_RAHMEN: hatte der Mensch eine kleinere, steht danach wieder seine (%s)' % ' '.join(s_), s_[:2] == ['L-'] * 2 and s_[-1] == 'M-')
    w = vor(500.0, a={'smartCostLimit': 0.15}, w2='nicht'); w.minuten(2); w.tarif = 0.1; w.minuten(1); w.grund = 9000.0; s_ = w.minuten(4)
    chk('ANSCHLUSS_RAHMEN: ist der Strom inzwischen so billig, dass auch seine Grenze laedt, ist es nicht mehr unsere Last (%s)' % ' '.join(s_), anschluss._last_lesen(os.path.join(w.o, 'evcc_rahmen', anschluss.LAST_DATEI)).get('ab', 0) is None)
    w = vor(500.0, w2='nicht'); s_ = w.minuten(2); w.lps[0]['mode'] = 'now'; w.grund = 9000.0; w.minuten(4)
    chk('ANSCHLUSS_RAHMEN: Schnell in evcc ist nie unsere Last', w.lps[0]['mode'] == 'now' and anschluss._last_lesen(os.path.join(w.o, 'evcc_rahmen', anschluss.LAST_DATEI)).get('ab', 0) is None)
    w = vor(8000.0, a={'_sonne': 3000.0}, w2='nicht'); s_ = w.minuten(3)
    chk('ANSCHLUSS_RAHMEN: laedt es schon mit der Sonne, zaehlt nur, was dazukommt (%s)' % ' '.join(s_), s_ == ['L-'] * 3)
    last = lambda w: anschluss._last_lesen(os.path.join(w.o, 'evcc_rahmen', anschluss.LAST_DATEI))
    w = vor(500.0); w.preis_w = None; s_ = w.minuten(3); v = vor(500.0); v.kaputt = True; s_ += v.minuten(3)
    chk('ANSCHLUSS_RAHMEN: nimmt evcc die Grenze nicht an oder fehlt der Waechter, haelt niemand den Platz frei (%s, %s, %s)' % (' '.join(s_), last(w), last(v)), s_ == ['--'] * 6 and not last(w).get('start') and not last(v).get('start') and last(w).get('um') and last(v).get('um'))
    w = vor(500.0); w.kaputt = '2'; s_ = w.minuten(1); j_ = last(w); chk('ANSCHLUSS_RAHMEN: nimmt nur eine Wallbox die Grenze an, zaehlt nur diese (%s, %s)' % (' '.join(s_), j_), s_ == ['L-'] and j_.get('w') == 3680)
    w = vor(500.0, a={'smartCostLimit': 0.22}, w1='nicht'); w.kaputt = True; w.minuten(1); w.g._vor_vorher = dict(w.g._vor); w.g.soll_anpassen({'wort': 'frei', 'zusatz': {}}, {}, {})
    chk('ANSCHLUSS_RAHMEN: ein gescheiterter Versuch wirkt nicht nach (%s, %s)' % (w.g._vor_vorher, w.g._vor), w.g._vor_vorher == {'2': 3680.0} and w.g._vor == {})
    w = vor(500.0); w.minuten(1); j_ = last(w); chk('ANSCHLUSS_RAHMEN: ... sonst schon, ab der ersten Minute (%s)' % j_, bool(j_.get('start')) and j_.get('w') == 7360)
    w = vor(4500.0, w2='nicht'); w.gibt = 5000.0; s_ = w.minuten(2); w.sperrt = True; w.lps[0]['smartCostLimit'] = None; w2_ = vor(4500.0, w2='nicht'); w2_.gibt, w2_.sperrt = 5000.0, True; s_ += w2_.minuten(2)
    chk('ANSCHLUSS_RAHMEN: sperrt evcc beim schnellen Laden den Hausakku, zaehlt dessen Leistung mit (%s)' % ' '.join(s_), s_ == ['L-', 'L-', '--', '--'])
    w = vor(4500.0, w2='nicht'); w.minuten(3); os.makedirs(os.path.join(w.o, 'sg_ready')); s_ = []
    for _ in range(6):
        anschluss._last_schreiben(os.path.join(w.o, 'sg_ready', anschluss.LAST_DATEI), {'um': w.t + 60.0, 'rang': anschluss.RANG_WP, 'an': False, 'w': 0, 'will': w.t + 60.0, 'will_w': 3000, 'will_seit': w.t - 600.0}); s_ += w.minuten(1)
    chk('ANSCHLUSS_RAHMEN: will die Waermepumpe laufen und passt nur eines, geht sie vor (%s)' % ' '.join(s_), s_[-1] == '--')
    w = vor(9000.0, a={'smartCostLimit': 0.25}); w.a.kw = 0; s_ = w.minuten(3)
    chk('ANSCHLUSS_RAHMEN: ohne Eintrag wie bisher (%s)' % ' '.join(s_), s_ == ['LL'] * 3 and not os.path.exists(os.path.join(w.o, 'evcc_rahmen', anschluss.LAST_DATEI)))

    def wp(grund, **zus):
        return Welt('sg_ready', 'frei', EvccWaerme, grund, [{'title': 'WP', 'mode': 'off', 'chargerFeatureHeating': True, '_w': 3000.0}], **dict({'netz_erlaubt': True}, **zus))
    w = wp(9000.0); s_ = w.minuten(4)
    chk('ANSCHLUSS_LAST Waerme: 3 kW passen nicht mehr hinein -> der Start wartet (%s)' % w.e.get('status'), set(s_) == {'-'})
    j_ = anschluss._last_lesen(os.path.join(w.o, 'sg_ready', anschluss.LAST_DATEI))
    chk('ANSCHLUSS_LAST Waerme: ... und meldet sich als wartend, damit Unwichtigeres ihr Platz macht (%s)' % j_, j_.get('will_w') == 3000 and w.t - j_['will'] < 1 and w.t - j_['will_seit'] == 180)
    w.grund = 500.0; s_ = w.minuten(3)
    chk('ANSCHLUSS_LAST Waerme: ... dann laeuft sie', s_[-1] == 'L')
    w.grund = 9000.0; s_ = w.minuten(5)[7:]
    chk('ANSCHLUSS_LAST Waerme: zu viel im Haus -> aus (%s)' % ' '.join(s_), 'L-' in ''.join(s_) and s_[-1] == '-' and s_.count('L') <= 2)
    w.grund = 500.0; s_ = w.minuten(18)
    chk('ANSCHLUSS_LAST Waerme: nach der Pause wieder an', s_[-1] == 'L')
    w = wp(None); s_ = w.minuten(4)
    chk('ANSCHLUSS_LAST Waerme: ohne Netzleistung haelt nichts auf (%s, %s)' % (' '.join(s_), w.e.get('status')), s_[-1] == 'L')
    w = wp(5000.0); w.a.netzladen = True; w.akku = -5000.0; s_ = w.minuten(4)
    chk('ANSCHLUSS_LAST Waerme: laedt der Hausakku gerade, zaehlt er nicht gegen sie, er weicht selbst (%s, %s)' % (' '.join(s_), w.e.get('status')), s_[-1] == 'L')
    w = wp(9000.0); w.g.anschluss_scharf = False; w.minuten(3)
    chk('ANSCHLUSS_LAST Waerme: wer nicht stellt, traegt sich nicht ein', not os.path.exists(os.path.join(w.o, 'sg_ready', anschluss.LAST_DATEI)))
    anschluss.LAST = False
    w = wp(9000.0); s_ = w.minuten(4)
    chk('ANSCHLUSS_LAST Waerme: Rueckweg LAST = False -> wie ohne Grenze (%s)' % ' '.join(s_), s_[-1] == 'L' and not os.path.exists(os.path.join(w.o, 'sg_ready', anschluss.LAST_DATEI)))
    anschluss.LAST = True


class _AnlageAttrappe(object):   # EVCC_NETZLADEN_V1
    """Standort fuer die Schutzregeln: rollen {Rolle: Entity}, lade_kw, Hausanschluss in kW (None: keiner genannt)"""

    def __init__(self, rollen=None, lade_kw=5.0, netz_max_kw=None, netzladen=True, kaputt=False):
        self.rollen, self.lade_kw, self.netz_max_kw, self.netzladen, self.kaputt = rollen or {}, lade_kw, netz_max_kw, netzladen, kaputt

    def ent(self, name):
        if self.kaputt:
            raise ValueError('Standort kaputt')
        if name not in self.rollen:   # wie der echte Standort: RolleFehlt ist kein KeyError
            from basis.anlage import RolleFehlt
            raise RolleFehlt('anlage: Rolle %s ist hier nicht zugeordnet' % name)
        return self.rollen[name]

    def kennwert(self, platz, name):
        return self.lade_kw

    def einstellung(self, name):
        if self.kaputt:
            raise ValueError('Standort kaputt')
        return self.netz_max_kw, None

    def stellweg(self, name):
        return {'steller': 'evcc'}

    def hat(self, name):
        return self.netzladen


class _HaAttrappe(object):
    def __init__(self, z=None):
        self.z, self.n = z or {}, 0

    def zustand(self, eid):
        self.n += 1
        if self.z.get(eid) is None:
            raise IOError('HTTP 404')
        return {'state': self.z[eid]}


def _selbsttest_nicht_laden(chk, tmp, t, absicht, geraet, neu, lauf, arten):   # NICHT_LADEN_V1
    NL = {'laden_max_w': 0}

    def lf(g, o, s):
        return rahmen.lauf('akku', g, True, s, None, o, os.path.join(tmp, 'absicht.json'), t + rahmen._dt.timedelta(seconds=g.uhr() - 1000.0))

    def woerter(e):
        return (e.get('faehigkeiten') or {}).get('woerter') or []
    absicht('nicht_laden', NL)
    f, g, o, s = neu()
    f.sonne_w = 2000
    e = lf(g, o, s)
    chk('NL1 nicht_laden -> holdcharge, der Akku nimmt keine Sonne mehr (%s; %s)' % (e['status'], arten(f)), e['status'].startswith('OK: nicht_laden geschrieben')
        and arten(f) == ['DELETE', 'POST holdcharge'] and f.bm == 'holdcharge')
    f.schlaf(10)
    e = lf(g, o, s)
    chk('NL1 10 s spaeter steht es, nichts gesendet (%s)' % e['status'], len(f.schreibt()) == 2 and e['status'].startswith('OK: steht'))
    f.schlaf(16)
    e = lf(g, o, s)
    chk('NL1 erneuert nach 26 s, verfaellt nie', arten(f, 2) == ['POST holdcharge'] and f.ablaeufe == 0 and not f.tot)
    absicht('halten', {'entladen_max_w': 0})
    f.schlaf(5)
    e = lf(g, o, s)
    chk('NL2 danach halten: direkt gewechselt (%s; %s)' % (e['status'], arten(f, 3)), arten(f, 3) == ['POST hold'] and f.ext == 'hold' and e['status'].startswith('OK: halten'))
    absicht('nicht_laden', NL)
    f.schlaf(5)
    e = lf(g, o, s)
    chk('NL2 und zurueck', f.ext == 'holdcharge' and e['status'].startswith('OK: nicht_laden'))
    absicht('frei', {})
    f.schlaf(5)
    e = lf(g, o, s)
    chk('NL2 frei gibt den Akku an evcc zurueck (%s)' % e['status'], arten(f)[-1] == 'DELETE' and e['status'].startswith('OK: frei') and f.ext == 'unknown')
    # evcc oder Akku kann es nicht: genau das Verhalten bei frei, nie ABGELEHNT, das Wort fehlt im Kanal
    for text, kw in (('evcc nennt holdcharge nicht', {'modes': ('normal', 'holddischarge', 'charge')}), ('nur halten', {'modes': ('normal', 'hold')})):
        absicht('nicht_laden', NL)
        f, g, o, s = neu(**kw)
        e = lf(g, o, s)
        absicht('frei', {})
        f2, g2, o2, s2 = neu(**kw)
        e2 = lf(g2, o2, s2)
        chk('NL3 %s: wie frei, nie abgelehnt (%s)' % (text, e['status']), arten(f) == arten(f2) and e['status'].startswith('OK: frei') and e['faehigkeiten'] == e2['faehigkeiten']
            and 'nicht_laden' not in woerter(e) and 'laden_max_w' not in e['faehigkeiten']['zusaetze'] and 'POST holdcharge' not in arten(f))

    def zwei(f, modes2):   # zweiter steuerbarer Akku mit eigener Liste
        h_ = f.http

        def http(m, u, z):
            c, x = h_(m, u, z)
            if m == 'GET':
                d = json.loads(x)
                d['battery']['devices'].append(dict(d['battery']['devices'][0], name='zwei', modes=list(modes2)))
                x = json.dumps(d)
            return c, x
        f.http = http
    absicht('nicht_laden', NL)
    for modes2, kann in ((('normal', 'hold', 'charge'), False), (('normal', 'hold', 'holdcharge'), True)):
        f, _g, o, s = neu()
        zwei(f, modes2)
        g = geraet(f)
        e = lf(g, o, s)
        chk('NL4 zwei Akkus, der zweite nennt %s: %s (%s)' % (list(modes2), 'sperren' if kann else 'nicht sperren', e['status']),
            ('POST holdcharge' in arten(f)) is kann and ('nicht_laden' in woerter(e)) is kann and e['status'].startswith('OK'))
    # der Akku folgt evcc nicht: nur dieses Wort ruht, halten geht sofort weiter
    f, g, o, s = neu()
    absicht('halten', {'entladen_max_w': 0})
    lf(g, o, s)
    absicht('nicht_laden', NL)
    f.batterie_tot = True
    st_ = []
    for _k in range(12):
        f.schlaf(5)
        st_.append(lf(g, o, s))
    e = st_[-1]
    z = rahmen.json_lesen(os.path.join(o, 'akku', 'zustand.json'))[0]
    chk('NL5 batteryMode folgt nicht: geloescht, nur das Wort ruht (%s; %s)' % (sorted({x['status'] for x in st_}), arten(f)), 'nicht_laden' not in woerter(e) and 'halten' in woerter(e)
        and 'evcc_ruhe' not in z and isinstance(z.get('evcc_nl_aus'), dict) and arten(f).count('POST holdcharge') <= 3 and f.ext == 'unknown')
    f.batterie_tot = False
    absicht('halten', {'entladen_max_w': 0})
    f.schlaf(5)
    e = lf(g, o, s)
    chk('NL5 halten geht gleich danach (%s)' % e['status'], e['status'].startswith('OK: halten') and f.ext == 'hold')
    chk('NL5 beim ersten Mal ruht es kurz wie das Halten', 0 < z['evcc_nl_aus']['bis'] - f.uhr() <= FOLGE_RUHE_S)
    absicht('frei', {})
    f.schlaf(FOLGE_RUHE_S)
    absicht('nicht_laden', NL)
    e = rahmen.lauf('akku', g, True, s, None, o, os.path.join(tmp, 'absicht.json'), t)
    chk('NL5 danach wieder versucht (%s)' % e['status'], e['status'].startswith('OK: nicht_laden') and f.ext == 'holdcharge')
    f.batterie_tot, f.bm = True, 'normal'
    for _k in range(12):
        f.schlaf(5)
        e = rahmen.lauf('akku', g, True, s, None, o, os.path.join(tmp, 'absicht.json'), t)
    z = rahmen.json_lesen(os.path.join(o, 'akku', 'zustand.json'))[0]
    chk('NL5 beim zweiten Mal am selben Tag ruht es einen Tag', 'nicht_laden' not in woerter(e) and (z.get('evcc_nl_aus') or {}).get('bis', 0) - f.uhr() > 20 * 3600)
    f3, g3, o3, s3 = neu()   # ein Vorfall, das DELETE geht verloren: er zaehlt einmal
    lf(g3, o3, s3)
    f3.batterie_tot, f3.bm, h4_ = True, 'normal', f3.http
    aus4_ = [True]
    f3.http = lambda m, u, z_: (500, 'x') if m == 'DELETE' and aus4_[0] else h4_(m, u, z_)
    g3 = geraet(f3)
    g3._gestartet = True
    for _k in range(12):
        f3.schlaf(5)
        lf(g3, o3, s3)
    z = rahmen.json_lesen(os.path.join(o3, 'akku', 'zustand.json'))[0]
    chk('NL5 ein Vorfall mit verlorenem DELETE zaehlt nur einmal', 0 < (z.get('evcc_nl_aus') or {}).get('bis', 0) - f3.uhr() <= FOLGE_RUHE_S)
    f3, g3, o3, s3 = neu()   # evcc nennt den Modus, lehnt ihn aber ab
    h5_ = f3.http
    f3.http = lambda m, u, z_: (500, 'x') if u.endswith('/holdcharge') else h5_(m, u, z_)
    g3 = geraet(f3)
    st_ = []
    for _k in range(40):
        st_.append(lf(g3, o3, s3))
        f3.schlaf(5)
    chk('NL5 evcc lehnt den Modus ab: ein Fehler, danach frei (%s)' % sorted({x['status'][:60] for x in st_}), sum(x['status'].startswith('FEHLER') for x in st_) == 1 and st_[-1]['status'].startswith('OK')
        and 'nicht_laden' not in woerter(st_[-1]) and 'halten' in woerter(st_[-1]))
    f.weg = True
    e = lf(geraet(f), o, s)
    chk('NL5 neu gestartet und evcc antwortet nicht: das Wort fehlt weiter (%s)' % e['status'][:60], 'halten' in woerter(e) and 'nicht_laden' not in woerter(e))
    # evcc meldet die Sperre, der Akku laedt trotzdem
    absicht('nicht_laden', NL)
    f, g, o, s = neu()
    f.sonne_w, f.sperre_wirkt = 2000, False
    weg = None
    for k in range(80):
        e = lf(g, o, s)
        if weg is None and 'nicht_laden' not in woerter(e):
            weg = f.uhr() - 1000.0
        f.schlaf(5)
    chk('NL6 laedt der Akku 5 min trotz Sperre, ruht das Wort, der Akku ist frei (nach %s s; %s)' % (weg, e['status']), weg is not None and NL_WIRKUNG_S <= weg <= NL_WIRKUNG_S + 30
        and e['status'].startswith('OK') and f.ext == 'unknown' and any('Laden sperren' in m for m in e['meldungen']))
    n = len(f.schreibt())
    e = lf(geraet(f), o, s)
    chk('NL6 ein Neustart des Treibers vergisst es nicht', 'nicht_laden' not in woerter(e) and 'POST holdcharge' not in arten(f, n))
    f.sperre_wirkt = True
    f.schlaf(NL_RUHE_S)
    e = lf(geraet(f), o, s)
    chk('NL6 nach einem Tag kennt der Treiber das Wort wieder', 'nicht_laden' in woerter(e))
    f, g, o, s = neu()
    f.sonne_w = 2000
    for k in range(80):   # 400 s: kurze Spitzen (jede zweite Messung) zaehlen nicht
        f.sperre_wirkt = bool(k % 2)
        e = lf(g, o, s)
        f.schlaf(5)
    chk('NL6 kurze Spitzen stoeren nicht', 'nicht_laden' in woerter(e) and f.ext == 'holdcharge')
    f, g, o, s = neu()
    f.power = -250
    for k in range(80):
        e = lf(g, o, s)
        f.schlaf(5)
    chk('NL6 ein Rest unter 300 W zaehlt nicht', 'nicht_laden' in woerter(e))
    f, _g, o, s = neu()   # zwei Akkus: der eigene ruht, ein nicht steuerbarer laedt
    h2_ = f.http

    def http2(m, u, z_):
        c, x = h2_(m, u, z_)
        if m == 'GET':
            d = json.loads(x)
            d['battery']['devices'].append(dict(d['battery']['devices'][0], name='fremd', power=-3000, controllable=False, modes=[]))
            d['battery']['power'] = -3000
            x = json.dumps(d)
        return c, x
    f.http = http2
    g = geraet(f)
    for k in range(80):
        e = lf(g, o, s)
        f.schlaf(5)
    chk('NL6 ein fremder Akku, der laedt, zaehlt nicht (%s)' % e['status'], 'nicht_laden' in woerter(e) and f.ext == 'holdcharge')
    f, g, o, s = neu()
    absicht('frei', {})
    f.sonne_w = 2000
    for k in range(80):
        e = lf(g, o, s)
        f.schlaf(5)
    chk('NL6 laden ohne Sperre ist kein Befund', 'nicht_laden' in woerter(e))
    for kaputt in ('x', {'bis': 'x'}, {'bis': 9e12}, {}):
        z = {'evcc_nl_aus': kaputt}
        g._nl_stand(z)
        chk('NL6 unlesbare Ruhe (%s) sperrt nie fuer immer' % (kaputt,), g._nl_aus is None and 'evcc_nl_aus' not in z)
    # die Absicht des Plans bleibt unveraendert
    A = {'stellwege': {'hausakku': {'platz': 'hausakku', 'zeilen': [{'wort': 'nicht_laden', 'zusatz': {'laden_max_w': 0}}, {'wort': 'halten', 'zusatz': {'entladen_max_w': 0}}]},
                       'boiler': {'platz': 'boiler', 'zeilen': [{'wort': 'nicht_laden', 'zusatz': {}}]}}}
    vor = json.dumps(A)
    g._nl_aus = 'x'
    b, ga = g.vorrang(A, 'da', t)
    chk('NL7 vorrang: Kopie, nur der Hausakku, nur dieses Wort', json.dumps(A) == vor and [z_['wort'] for z_ in b['stellwege']['hausakku']['zeilen']] == ['frei', 'halten']
        and b['stellwege']['hausakku']['zeilen'][0]['zusatz'] == {} and b['stellwege']['boiler'] == A['stellwege']['boiler'] and ga != 'da')
    chk('NL7 vorrang: Unlesbares geht durch', g.vorrang(None, 'g', t) == (None, 'g') and g.vorrang({'stellwege': 3}, 'g', t) == ({'stellwege': 3}, 'g'))
    # Schalter aus: wie vor NICHT_LADEN_V1
    try:
        globals()['NICHT_LADEN'] = False
        absicht('halten', {'entladen_max_w': 0})
        f, g, o, s = neu()
        e = lf(g, o, s)
        chk('NL8 Schalter aus: Faehigkeiten wie vorher', e['faehigkeiten']['woerter'] == ['frei', 'halten', 'laden'] and 'nicht_laden' in e['faehigkeiten']['nicht_verfuegbar']
            and e['faehigkeiten']['zusaetze'] == ['entladen_max_w', 'ladeleistung_w', 'laden_bis_pct'])
        f = EvccAttrappe()
        r = akku_stellweg_test('http://127.0.0.1:7070', True, http=f.http, schlaf=f.schlaf, mono=f.uhr, uhr=f.uhr, anlage_mod=_AnlageAttrappe(), ha=_HaAttrappe())
        chk('NL8 Schalter aus: der Schalt-Test wie vorher (%s)' % arten(f), r['ok'] is True and arten(f) == ['POST hold', 'POST charge', 'DELETE'])
    finally:
        globals()['NICHT_LADEN'] = True

    # Schalt-Test: nur Auskunft
    def test(f, echt=False):
        d = tempfile.mkdtemp(dir=tmp)
        a_, st_ = _anzeige_probe()
        r = akku_stellweg_test('http://127.0.0.1:7070', True, http=f.http, schlaf=f.schlaf, mono=f.uhr, uhr=f.uhr, zeige=a_, anlage_mod=_AnlageAttrappe(), ha=_HaAttrappe(), bericht=d, echt=echt)
        return r, rahmen.json_lesen(r['bericht'])[0], st_('bestanden' if r['ok'] else 'fehl')
    f = EvccAttrappe(modes=('normal', 'holddischarge', 'charge'))
    r, B, S = test(f)
    chk('NL9 Schalt-Test ohne holdcharge: bestanden, nichts Neues gesendet (%s; %s)' % (arten(f), B['nicht_laden']), r['ok'] is True and B['nicht_laden'] == 'kann nicht'
        and arten(f) == ['POST holddischarge', 'POST charge', 'DELETE'])
    for wirkt_, erw in ((True, 'bestanden'), (False, 'gescheitert')):
        f = EvccAttrappe()
        f.sonne_w, f.sperre_wirkt, f.laedt_w = 3000, wirkt_, 5000
        r, B, S = test(f, True)
        chk('NL9 echter Test mit Sonne, Sperre wirkt %s: %s, der Test besteht trotzdem (%s; %s)' % (wirkt_, B['nicht_laden'], r['grund'], arten(f)), r['ok'] is True and B['nicht_laden'] == erw
            and arten(f)[-1] == 'DELETE')
    f = EvccAttrappe()
    h1_, n_ = f.http, []

    def verloren(m, u, z):
        x = h1_(m, u, z)
        if u.endswith('/holdcharge') and not n_:
            n_.append(1)
            raise TimeoutError('weg')
        return x
    f.http = verloren
    r, B, S = test(f)
    chk('NL9 eine verlorene Antwort: der Test geht weiter und besteht (%s; %s; %s)' % (B['nicht_laden'], r['grund'], arten(f)), r['ok'] is True and B['laden'] == 'bestanden' and n_ and arten(f)[-1] == 'DELETE')
    f = EvccAttrappe(interval=120)
    r, B, S = test(f)
    chk('NL9 evcc regelt nur alle 120 s: der Schritt entfaellt (%s)' % arten(f), r['ok'] is True and B['nicht_laden'] == 'nicht geprueft' and 'POST holdcharge' not in arten(f))
    nh, f = tempfile.mkdtemp(dir=tmp), EvccAttrappe()
    os.makedirs(os.path.join(nh, 'motor'))
    h3_ = f.http

    def aus3(m, u, z):
        if u.endswith('/holdcharge'):
            rahmen.atomar(os.path.join(nh, 'motor', 'not_aus.json'), {'fassung': rahmen.NOT_AUS_FASSUNG, 'seit': rahmen.iso(rahmen.jetzt()), 'von': 'T'})
        return h3_(m, u, z)
    f.http = aus3
    r = akku_stellweg_test('http://127.0.0.1:7070', True, http=f.http, schlaf=f.schlaf, mono=f.uhr, uhr=f.uhr, anlage_mod=_AnlageAttrappe(netzladen=False), ha=_HaAttrappe(), home=nh)
    chk('NL9 Not-Aus waehrend des Sperrens: sofort zurueck (%s; %s)' % (r['grund'], arten(f)), r['ok'] is False and 'Not-Aus' in str(r['grund']) and arten(f) == ['POST hold', 'POST holdcharge', 'DELETE'])
    f = EvccAttrappe()
    h_ = f.http
    f.http = lambda m, u, z: (500, 'x') if u.endswith('/holdcharge') else h_(m, u, z)
    r, B, S = test(f)
    chk('NL9 evcc lehnt nur holdcharge ab: der Test besteht, Laden wird weiter geprueft (%s; %s)' % (B['nicht_laden'], arten(f)), r['ok'] is True and B['nicht_laden'] == 'gescheitert'
        and B['laden'] == 'bestanden' and arten(f)[-1] == 'DELETE')


def _selbsttest_akku_laden(chk, tmp, t, absicht, geraet, neu, lauf, arten, vier):   # EVCC_NETZLADEN_V1, AKKU_TEST_V1
    L = {'ladeleistung_w': 3000, 'laden_bis_pct': 60}

    def netz(rollen=None, ha=None, **kw):
        a = {k: kw.pop(k) for k in ('lade_kw', 'netz_max_kw', 'kaputt', 'netzladen') if k in kw}
        f, g, o, s = neu(**kw)
        g._anlage, g._ha = _AnlageAttrappe(rollen, **a), _HaAttrappe(ha)
        f.laedt_w = 5000
        return f, g, o, dict(s, schutz=list(vier))

    def lf(g, o, s):
        return rahmen.lauf('akku', g, True, s, _schutzregeln(g), o, os.path.join(tmp, 'absicht.json'), t + rahmen._dt.timedelta(seconds=g.uhr() - 1000.0))

    def lade(z=None):
        absicht('laden', L if z is None else z)
    lade()
    f, g, o, s = netz()
    e = lf(g, o, s)
    chk('N1 laden -> charge (%s; %s)' % (e['status'], arten(f)), e['status'] == 'OK: laden geschrieben (Absicht)' and arten(f) == ['DELETE', 'POST charge'])
    f.schlaf(26)
    e = lf(g, o, s)
    chk('N1 erneuert nach 26 s', arten(f, 2) == ['POST charge'] and f.ext == 'charge' and f.bm == 'charge')
    f.soc = 60
    f.schlaf(5)
    e = lf(g, o, s)
    chk('N2 Ladeziel erreicht -> halten, mit festem Wort in Status und Meldung (%s)' % e['status'], f.ext == 'hold' and 'Ladeziel erreicht' in e['status']
        and any(m.startswith('Ladeziel erreicht') for m in e['meldungen']))
    f.soc = 58
    f.schlaf(5)
    e = lf(g, o, s)
    chk('N2 2 Punkte darunter: weiter halten', f.ext == 'hold')
    f.soc = 57
    f.schlaf(5)
    e = lf(g, o, s)
    chk('N2 3 Punkte darunter: laedt wieder', f.ext == 'charge' and e['status'].startswith('OK: laden'))
    f, g, o, s = netz(modes=('normal', 'charge'))
    f.soc = 80
    e = lf(g, o, s)
    chk('N2 Ladeziel erreicht, Akku kann nicht halten -> frei (%s)' % e['status'], 'POST charge' not in arten(f) and e['status'].startswith('OK: frei'))
    f, g, o, s = netz(modes=('normal', 'hold'))
    e = lf(g, o, s)
    chk('N3 evcc nennt kein charge -> ABGELEHNT, nichts gesendet (%s)' % e['status'], e['status'].startswith('ABGELEHNT') and arten(f) == [])
    for text, z in (('ohne Ladeziel', {'ladeleistung_w': 3000}), ('Ladeziel 0', dict(L, laden_bis_pct=0)), ('Ladeziel 101', dict(L, laden_bis_pct=101)),
                    ('Ladeziel als Text', dict(L, laden_bis_pct='60')), ('mit Entladegrenze', dict(L, entladen_max_w=0))):
        lade(z)
        f, g, o, s = netz()
        e = lf(g, o, s)
        chk('N3 laden %s -> nichts gesendet (%s)' % (text, e['status'][:90]), 'POST charge' not in arten(f) and not e['status'].startswith('OK: laden'))
    lade()

    def gesperrt(e, name):
        return ('Schutz %s' % name) in e['status']
    AUTO = [{'title': 'Carport', 'charging': True, 'chargerFeatureHeating': False}]
    WP = [{'title': 'Heat pump', 'charging': True, 'chargerFeatureHeating': True}]
    R_ = {'wp.sg4': 'sensor.wp', 'auto.laedt': 'binary_sensor.auto'}
    for text, regel, kw, lps in (
            ('Waermepumpe frei (HA)', 'netzladen_gesperrt_bei_wp', dict(rollen=R_, ha={'sensor.wp': 'on', 'binary_sensor.auto': 'off'}), []),
            ('Waermepumpe unlesbar', 'netzladen_gesperrt_bei_wp', dict(rollen=R_, ha={'binary_sensor.auto': 'off'}), []),
            ('Waermepumpe unavailable', 'netzladen_gesperrt_bei_wp', dict(rollen=R_, ha={'sensor.wp': 'unavailable', 'binary_sensor.auto': 'off'}), []),
            ('Waermepumpe laeuft (evcc)', 'netzladen_gesperrt_bei_wp', {}, WP),
            ('Auto laedt (HA)', 'netzladen_gesperrt_bei_auto', dict(rollen=R_, ha={'sensor.wp': 'off', 'binary_sensor.auto': 'on'}), []),
            ('Auto laedt (evcc)', 'netzladen_gesperrt_bei_auto', {}, AUTO),
            ('Standort kaputt', 'netzladen_gesperrt_bei', dict(kaputt=True), []),
            ('Hausanschluss 5 kW, Haus 0,3 kW, Akku 5 kW', 'netzladen_gesperrt_bei_netzgrenze', dict(netz_max_kw=5.0), [])):
        f, g, o, s = netz(**kw)
        f.lps = lps
        e = lf(g, o, s)
        chk('N4 %s -> Normalzustand (%s)' % (text, e['status'][:110]), gesperrt(e, regel) and 'POST charge' not in arten(f))
        absicht('halten', {'entladen_max_w': 0})
        f, g, o, s = netz(**kw)
        f.lps = lps
        e = lf(g, o, s)
        chk('N4 %s: halten bleibt erlaubt, HA wird nicht gefragt' % text, f.ext == 'hold' and g._ha.n == 0)
        lade()
    f, g, o, s = netz(rollen=R_, ha={'sensor.wp': 'off', 'binary_sensor.auto': 'off'}, netz_max_kw=11.0)
    e = lf(g, o, s)
    chk('N4 Gegenprobe: alles frei, Anschluss 11 kW -> laedt (%s)' % e['status'], f.ext == 'charge' and g._ha.n == 2)
    f.lps = AUTO
    f.schlaf(5)
    e = lf(g, o, s)
    chk('N4 Auto beginnt beim Laden: sofort frei (%s)' % e['status'], gesperrt(e, 'netzladen_gesperrt_bei_auto') and f.ext != 'charge')
    f, g, o, s = netz(netz_max_kw=11.0)
    lf(g, o, s)
    f.schlaf(5)
    e = lf(g, o, s)
    chk('N4 Hausanschluss: das eigene Laden zaehlt nicht doppelt', f.ext == 'charge')
    f.netz = 7000
    f.schlaf(5)
    e = lf(g, o, s)
    chk('N4 Hausanschluss: das Haus zieht 7 kW dazu -> frei (%s)' % e['status'], gesperrt(e, 'netzladen_gesperrt_bei_netzgrenze') and f.ext != 'charge')
    f, g, o, s = netz()
    f.soc = None
    e = lf(g, o, s)
    chk('N5 kein Ladestand -> Normalzustand (%s)' % e['status'], gesperrt(e, 'netzladen_gesperrt_ohne_ladestand') and 'POST charge' not in arten(f))
    f, g, o, s = netz()
    lf(g, o, s)
    f.weg = True
    f.schlaf(61)
    lf(g, o, s)
    f.weg = False
    f._fort()
    chk('N6 evcc nicht erreichbar: der Modus verfaellt von selbst', f.ext == 'unknown')

    f, g, o, s = netz()
    aus_ = []
    schleife(g, 'akku', False, s, o, os.path.join(tmp, 'absicht.json'), einmal=True, aus=aus_.append, uhr=f.uhr, schlaf=f.schlaf, jetzt=lambda: t)
    K = rahmen.json_lesen(os.path.join(o, 'akku', 'kanal.json'))[0] or {}
    chk('N7 --einmal im Schatten: nichts gesendet, der Kanal nennt danach die Faehigkeiten (%s)' % K.get('status'), f.schreibt() == [] and 'laden' in ((K.get('faehigkeiten') or {}).get('woerter') or []))

    f, g, o, s = netz()
    lf(g, o, s)
    da = f.ext
    os.unlink(os.path.join(o, 'akku', rahmen.MARKER))
    b = akku_ende('akku', g, True, o, rahmen.beenden('akku', g, True, s, o, t))
    chk('N8 Marker weg, waehrend er laedt: evcc regelt sofort wieder selbst, nicht erst nach dem Ablauf (%s; %s)' % (b['status'], arten(f)), da == 'charge' and arten(f)[-1] == 'DELETE' and f.ext == 'unknown')

    # N8b ENDE_KANN_V1: der letzte Bericht vor dem Neustart nennt das Laden weiter, sonst haelt der erste Plan danach den Akku fuer nicht ladbar
    f, g, o, s = netz()
    lf(g, o, s)
    kp_ = os.path.join(o, 'akku', 'kanal.json')

    def ende_kann(nach_s, treiber=None):
        if treiber:
            K_ = rahmen.json_lesen(kp_)[0]
            K_['treiber'] = treiber
            rahmen.atomar(kp_, K_)
        b_ = rahmen.beenden('akku', g, True, s, o, t + rahmen._dt.timedelta(seconds=g.uhr() - 1000.0 + nach_s))
        return b_['status'], 'laden' in ((((rahmen.json_lesen(kp_)[0] or {}).get('faehigkeiten')) or {}).get('woerter') or [])
    r_ = [ende_kann(5), ende_kann(10)]
    lf(g, o, s)
    r_.append(ende_kann(3700))
    lf(g, o, s)
    r_.append(ende_kann(5, 'ha_profil'))
    chk('N8b nach dem Beenden nennt der Kanal, was der Akku eben noch konnte; nicht nach einer Stunde und nicht von einem anderen Treiber (%s)' % r_,
        r_[0][0] == 'BEENDET: zurueckgenommen' and [x_[1] for x_ in r_] == [True, True, False, False])

    # N9 Freigabe weg, Not-Aus oder Ende, waehrend die Loesch-Regel einen Takt wartet: nichts geht mehr hinaus
    heim = tempfile.mkdtemp(dir=tmp)
    os.makedirs(os.path.join(heim, 'motor'))
    f, g, o, s = netz(interval=30)
    f.ext = 'unknown'   # das Feld ist da: die Loesch-Regel wartet einen Takt
    g.ablage = os.path.join(o, 'akku')
    g.halt = lambda: akku_halt(g.ablage, 'akku', heim)
    alt_schlaf = g.schlaf

    def weg(x):
        if os.path.exists(os.path.join(g.ablage, rahmen.MARKER)):
            os.unlink(os.path.join(g.ablage, rahmen.MARKER))
        alt_schlaf(x)
    chk('N9 akku_halt: frei', g.halt() is None)
    g.schlaf = weg
    e = lf(g, o, s)
    chk('N9 Marker weg in der Loesch-Wartezeit: kein charge (%s; %s)' % (e['status'], arten(f)), 'POST charge' not in arten(f) and 'Freigabe' in e['status'])
    rahmen.atomar(os.path.join(heim, 'motor', 'not_aus.json'), {'fassung': rahmen.NOT_AUS_FASSUNG, 'seit': rahmen.iso(rahmen.jetzt()), 'von': 'T'})
    chk('N9 akku_halt: Not-Aus', 'Not-Aus' in str(akku_halt(None, 'akku', heim)))
    na_heim = heim

    # N10 der Schalt-Test hat das Laden nicht gesehen: nicht angeboten, nicht gestellt
    f, g, o, s = netz()
    g.laden_geprueft = False
    e = lf(g, o, s)
    chk('N10 Laden ungeprueft: nicht im Kanal, nichts gesendet (%s)' % e['status'], 'laden' not in e['faehigkeiten']['woerter'] and 'halten' in e['faehigkeiten']['woerter'] and 'POST charge' not in arten(f))
    r_ = [e['faehigkeiten'].get('laden_ungeprueft')]
    for w_ in (True, None):
        g.laden_geprueft = w_
        r_.append(g.faehigkeiten()['laden_ungeprueft'])
    g.laden_geprueft, g._modes = False, [x_ for x_ in g._modes if x_ != 'charge']
    chk('N10 LADEN_OFFEN_TEXT_V1: ungeprueft nur, wenn evcc laden kann und der Test es nicht gesehen hat (%s)' % r_, r_ == [True, False, False] and g.faehigkeiten()['laden_ungeprueft'] is False)
    # N11 ein Aussetzer von evcc nimmt dem Plan das Laden nicht, nach einer Stunde schon
    f, g, o, s = netz()
    lf(g, o, s)
    f.weg = True
    f.schlaf(40)
    e = lf(g, o, s)
    chk('N11 evcc kurz weg: der Kanal nennt laden weiter', e['status'].startswith('FEHLER') and 'laden' in (e.get('faehigkeiten') or {}).get('woerter', []))
    f.schlaf(KANN_FRISCH_S)
    e = lf(g, o, s)
    chk('N11 nach einer Stunde nicht mehr', not e.get('faehigkeiten'))
    # N12 mehrere Akkus: nur was evcc steuert, nach Kapazitaet; ohne Ladestand eines gesteuerten keiner
    dev = lambda soc, kap, st=True: {'soc': soc, 'capacity': kap, 'controllable': st}   # noqa: E731
    for text, D, erw in (('der zweite nicht steuerbar', [dev(95, 5), dev(20, 5, False)], 95.0), ('nach Kapazitaet', [dev(90, 15), dev(30, 5)], 75.0), ('ohne Kapazitaet', [dev(90, 0), dev(30, 5)], 60.0),
                         ('einer ohne Ladestand', [dev(90, 5), dev(None, 5)], None), ('keiner steuerbar', [dev(90, 5, False)], None)):
        chk('N12 Ladestand: %s' % text, g._lage_lesen({}, {'soc': 57.5, 'devices': D})['soc'] == erw)
    f, g, o, s = netz(netz_max_kw=11.0, lade_kw=5.0)
    g._z, g._lage = {'evcc_modus': 'charge'}, {'akku': -10000.0, 'netz': 13000.0}
    soll_ = {'wort': 'laden', 'zusatz': {}}
    chk('N12 zwei Akkus laden 10 statt 5 kW: gesperrt', g._netzgrenze(soll_)[0] is True)
    g._z['evcc_netz'], g._z['evcc_modus'], g._lage = {}, None, {'akku': 0.0, 'netz': 3000.0}
    chk('N12 und danach zaehlt die gemessene Leistung, nicht die eingetragene', g._netzgrenze(soll_)[0] is True)
    f.schlaf(LADE_EINMAL_S + 60)
    g._z.pop('evcc_netz')
    chk('N12 eine einzelne Messung (Ausreisser) sperrt nur diese Nacht', g._netzgrenze(soll_)[0] is False)
    g._lade_gemessen(g._z, 9500.0)   # in der naechsten Nacht wieder
    f.schlaf(3700)
    f.schlaf(5 * 86400)
    chk('N12 bestaetigt gilt sie eine Woche', g._lade_gemessen(g._z, None) == 10000.0)
    g._lade_gemessen(g._z, 60000.0)
    f.schlaf(LADE_EINMAL_S + 60)
    chk('N12 ein Ausreisser wird durch die alte Bestaetigung nicht haltbar', g._lade_gemessen(g._z, None) == 0.0)
    L_ = g._lage_lesen({'grid': {'power': 9000}}, {'power': -10000.0, 'devices': [dict(dev(50, 5), power=-4000.0), dict(dev(50, 5, False), power=-6000.0)]})
    g._z, g._lage = {'evcc_modus': 'charge'}, L_
    g._netzgrenze(soll_)
    chk('N12 ein zweiter, nicht steuerbarer Akku zaehlt nicht als eigene Ladeleistung', L_['akku_steuerbar'] == -4000.0 and 'evcc_lade_max' not in g._z)

    # AKKU_TEST_V1
    def test(f, anl=None, ha=None, **kw):
        a_, st_ = _anzeige_probe()
        r = akku_stellweg_test('http://127.0.0.1:7070', True, http=f.http, schlaf=f.schlaf, mono=f.uhr, uhr=f.uhr, zeige=a_,
                               anlage_mod=anl or _AnlageAttrappe(), ha=ha or _HaAttrappe(), **kw)
        return r, [x['stand'] for x in st_('bestanden' if r['ok'] else 'fehl')]
    bd = tempfile.mkdtemp(dir=tmp)
    f = EvccAttrappe()
    r, st_ = test(f, bericht=bd)
    B = rahmen.json_lesen(r['bericht'])[0]
    chk('T1 Schalt-Test: halten, laden, zurueck, Bericht (%s; %s; %s)' % (arten(f), r['grund'], st_), r['ok'] is True and arten(f) == ['POST hold', 'POST holdcharge', 'POST charge', 'DELETE'] and B['nicht_laden'] == 'bestanden'
        and B['stellweg'] == 'hausakku' and B['steller'] == 'evcc' and B['ergebnis'] == 'bestanden' and B['laden'] == 'bestanden' and set(st_) == {'ok'})
    f = EvccAttrappe(interval=30)
    r, st_ = test(f)
    chk('T1 Takt 30 s ebenso, nie laenger als 60 s ohne Erneuern (%s)' % arten(f), r['ok'] is True and f.ablaeufe == 0 and arten(f)[-1] == 'DELETE')
    for text, f, anl, erw in (('Netzladen nicht erlaubt', EvccAttrappe(), _AnlageAttrappe(netzladen=False), 'nicht erlaubt'),
                              ('Akku kann es nicht', EvccAttrappe(modes=('normal', 'hold')), None, 'kann nicht'),
                              ('Hausanschluss zu klein', EvccAttrappe(), _AnlageAttrappe(netz_max_kw=5.0), 'uebersprungen')):
        r, st_ = test(f, anl)
        chk('T2 %s: bestanden ohne Laden (%s; %s)' % (text, r['laden'], arten(f)), r['ok'] is True and r['laden'].startswith(erw) and arten(f) == ['POST hold'] + (['POST holdcharge'] if 'holdcharge' in f.modes else []) + ['DELETE'])
    for text, f in (('fremder Modus', EvccAttrappe()), ('Optimierer', EvccAttrappe(optimizer=True, automatik='battery')), ('Netzladegrenze', EvccAttrappe(netzgrenze=0.2)),
                    ('nicht steuerbar', EvccAttrappe(steuerbar=False)), ('evcc weg', EvccAttrappe(weg=True))):
        if text == 'fremder Modus':
            f.http('POST', 'http://x:1/api/batterymode/charge', 1)
        n = len(f.schreibt())
        r, st_ = test(f, bericht=bd)
        chk('T3 %s: kein Test, nichts gesendet, kein Bericht (%s)' % (text, r['grund']), r['ok'] is False and len(f.schreibt()) == n and r['bericht'] is None)
    f = EvccAttrappe()
    f.batterie_tot = True
    r, st_ = test(f, bericht=bd)
    chk('T4 der Akku folgt nicht: gescheitert, zurueckgenommen (%s; %s)' % (r['grund'], arten(f)), r['ok'] is False and arten(f)[-1] == 'DELETE' and 'POST charge' not in arten(f)
        and rahmen.json_lesen(r['bericht'])[0]['ergebnis'] == 'gescheitert' and 'fehler' in st_)
    f = EvccAttrappe(post_code=409)
    r, st_ = test(f)
    chk('T4 evcc lehnt ab: gescheitert, DELETE (%s)' % r['grund'], r['ok'] is False and arten(f)[-1] == 'DELETE')
    f = EvccAttrappe(interval=30)
    f.http('POST', 'http://x:1/api/batterymode/hold', 1)
    f.bis_ablauf()
    r, st_ = test(f)
    chk('T4 Start gleich nach einem Ablauf: erst loeschen, der Modus traegt eine Frist (%s)' % arten(f, 1), r['ok'] is True and not f.tot and arten(f, 1)[:2] == ['DELETE', 'POST hold'])
    # T7 ECHT_TEST_V1: gemessen, dass der Akku folgt
    for text, laedt, power, klebt, netz_, erw, offen in (('laedt wirklich', 4000, 0, False, True, True, None), ('evcc meldet Laden, der Akku laedt nicht', 0, 0, False, True, False, None),
                                                         ('entlaedt weiter', 0, 900, True, False, False, None), ('hoert auf zu entladen', 0, 900, False, False, True, None),
                                                         ('stand still, Netzladen nicht erlaubt', 0, 0, False, False, True, OFFEN_AKKU)):
        for echt_ in (True, False):
            f = EvccAttrappe()
            f.laedt_w, f.power = laedt, power
            if not klebt:
                h0_ = f.http

                def http_(m_, u_, z_, f=f, h0_=h0_, power=power):
                    f._fort()
                    f.power = 0 if f.bm in ('hold', 'holdcharge') else power
                    return h0_(m_, u_, z_)
                f.http = http_
            r, st_ = test(f, _AnlageAttrappe(netzladen=netz_), bericht=bd, echt=echt_)
            B = rahmen.json_lesen(r['bericht'])[0]
            chk('T7 %s, echt %s: %s (%s; %s; %s)' % (text, echt_, r['ok'], r['grund'], B.get('nicht_geprueft'), arten(f)), r['ok'] is (erw if echt_ else True) and arten(f)[-1] == 'DELETE' and f.ablaeufe == 0
                and B.get('echt') is (True if echt_ and erw else None) and B.get('nicht_geprueft') == (offen if echt_ else None))
    f = EvccAttrappe()
    v = vorschau('akku', 'http://127.0.0.1:7070', f.http, f.schlaf, mono=f.uhr, uhr=f.uhr, anlage_mod=_AnlageAttrappe(), ha=_HaAttrappe())
    f2 = EvccAttrappe(steuerbar=False)
    v2 = vorschau('akku', 'http://127.0.0.1:7070', f2.http, f2.schlaf, mono=f2.uhr, uhr=f2.uhr, anlage_mod=_AnlageAttrappe(), ha=_HaAttrappe())
    chk('T7 Vorschau liest nur (%s; %s)' % (v, v2), v['geht'] and 'Hausakku' in v['was'] and not f.schreibt() and not v2['geht'] and v2['grund'] == 'evcc kann diesen Akku nicht steuern')
    # T6 Not-Aus: vor dem Test nichts, mittendrin sofort zurueck
    f = EvccAttrappe()
    r, st_ = test(f, home=na_heim)
    chk('T6 Not-Aus: kein Modus gesendet (%s; %s)' % (r['grund'], arten(f)), r['ok'] is False and 'Not-Aus' in r['grund'] and not [x for x in arten(f) if x.startswith('POST')])
    f, nh = EvccAttrappe(interval=30), tempfile.mkdtemp(dir=tmp)
    os.makedirs(os.path.join(nh, 'motor'))
    t0_ = f.uhr()

    def aus_bei(x):
        f.schlaf(x)
        if f.uhr() - t0_ > 5:
            rahmen.atomar(os.path.join(nh, 'motor', 'not_aus.json'), {'fassung': rahmen.NOT_AUS_FASSUNG, 'seit': rahmen.iso(rahmen.jetzt()), 'von': 'T'})
    r = akku_stellweg_test('http://127.0.0.1:7070', True, http=f.http, schlaf=aus_bei, mono=f.uhr, uhr=f.uhr, anlage_mod=_AnlageAttrappe(), ha=_HaAttrappe(), home=nh)
    chk('T6 Not-Aus waehrend des Tests: kein Laden mehr, zurueckgenommen (%s; %s)' % (r['grund'], arten(f)), r['ok'] is False and 'POST charge' not in arten(f) and arten(f)[-1] == 'DELETE')
    # T7 der erste Test sperrt den Lauf je Minute: der haelt ihn nicht fuer eine Hand
    f, g, o, s = netz()
    g.ablage = os.path.join(o, 'akku')
    os.unlink(os.path.join(g.ablage, rahmen.MARKER))
    sch_, rechte = [], []

    def neben(x):
        if f.ext in ('hold', 'charge'):
            sch_.append(rahmen.lauf('akku', g, False, s, _schutzregeln(g), o, os.path.join(tmp, 'absicht.json'), t + rahmen._dt.timedelta(seconds=f.uhr() - 1000.0))['status'])
            rechte.append(os.stat(os.path.join(g.ablage, 'test.json')).st_mode & 0o777)
        f.schlaf(x)
    r = akku_stellweg_test('http://127.0.0.1:7070', True, http=f.http, schlaf=neben, mono=f.uhr, uhr=f.uhr, anlage_mod=_AnlageAttrappe(), ha=_HaAttrappe(), sperre_ordner=g.ablage,
                           stellweg='akku', erneuern=False)
    chk('T7 erster Test: ohne Wartezeit, der Nebenlauf sieht TEST statt Hand (%s)' % sorted(set(sch_)), r['ok'] is True and sch_ and all('TEST:' in x for x in sch_)
        and not (rahmen.json_lesen(os.path.join(g.ablage, 'zustand.json'))[0] or {}).get('hand_seit') and not os.path.exists(os.path.join(g.ablage, 'test.json')))
    chk('T7 test.json ist fuer den Nutzer der Kette lesbar', set(rechte) == {0o644})
    # erneuern: der scharfe Treiber pausiert, sein Modus verfaellt, der Test laeuft, test.json ist danach weg
    absicht('halten', {'entladen_max_w': 0})
    f, g, o, s = netz()
    g.ablage = os.path.join(o, 'akku')
    lf(g, o, s)
    n, pausen = len(f.schreibt()), []

    def schlaf(x):
        if x >= ERNEUERN_WARTE_S:
            pausen.append(lf(g, o, s)['status'])
        f.schlaf(x)
    a_, st_ = _anzeige_probe()
    r = akku_stellweg_test('http://127.0.0.1:7070', True, http=f.http, schlaf=schlaf, mono=f.uhr, uhr=f.uhr, zeige=a_, anlage_mod=_AnlageAttrappe(), ha=_HaAttrappe(),
                           sperre_ordner=g.ablage, stellweg='akku')
    chk('T5 erneuern: Treiber pausiert (%s), Test %s, %s' % (pausen, r['grund'], arten(f, n)), r['ok'] is True and arten(f, n) == ['DELETE', 'POST hold', 'POST holdcharge', 'POST charge', 'DELETE']
        and len(pausen) == 1 and 'TEST:' in pausen[0] and not os.path.exists(os.path.join(g.ablage, 'test.json')))
    e = lf(g, o, s)
    chk('T5 danach stellt der Treiber wieder, keine Hand (%s)' % e['status'], e['status'].startswith('OK: halten') and f.ext == 'hold')


def selbsttest():
    ok, fehl = [0], []

    def chk(text, bed):
        if bed:
            ok[0] += 1
        else:
            fehl.append(text)
            print('FEHL ' + text)

    def _l(f):
        return (f.schreibt() or [(None, None, None)])[-1]

    def arten(f, ab=0):
        return [x[1] + ('' if x[1] == 'DELETE' else ' ' + x[2].rsplit('/', 1)[1]) for x in f.schreibt()[ab:]]

    tmp = tempfile.mkdtemp(prefix='treiber_evcc_st_')
    try:
        t = rahmen.jetzt()
        ap = os.path.join(tmp, 'absicht.json')
        sw = {'name': 'akku', 'platz': 'hausakku', 'steller': 'evcc', 'normal': {'wort': 'frei', 'zusatz': {}, 'text': 'Normal'}, 'schutz': [],
              'hand_pause_s': 900}

        def absicht(wort, zusatz=None, sw_zusatz=None):
            s_ = {'platz': 'hausakku', 'status': 'OK', 'zeilen': [
                {'ab': rahmen.iso(t - rahmen._dt.timedelta(minutes=5)), 'bis': rahmen.iso(t + rahmen._dt.timedelta(hours=2)), 'wort': wort,
                 'zusatz': zusatz or {}}]}
            if sw_zusatz:
                s_['zusatz'] = sw_zusatz
            rahmen.atomar(ap, {'fassung': 'ABSICHT_V1', 'verteiler': 'VERTEILER_V124', 'stand': rahmen.iso(t), 'status': 'OK', 'plan_status': 'OK',
                               'stellwege': {'akku': s_}})

        def geraet(f):
            return EvccGeraet('http://127.0.0.1:7070', http=f.http, uhr=f.uhr, schlaf=f.schlaf, mono=f.uhr)

        def neu(marker=True, steller='evcc', **kw):
            o = tempfile.mkdtemp(dir=tmp)
            if marker:
                os.makedirs(os.path.join(o, 'akku'))
                open(os.path.join(o, 'akku', rahmen.MARKER), 'w').close()
            f = EvccAttrappe(**kw)
            return f, geraet(f), o, dict(sw, steller=steller)

        def lauf(g, o, s, scharf=True):
            return rahmen.lauf('akku', g, scharf, s, None, o, ap, t + rahmen._dt.timedelta(seconds=g.uhr() - 1000.0))

        def stillstand(f, s=200):
            f.schlaf(s)
            f._fort()
            return f.ext

        HA = {'entladen_max_w': 0}
        absicht('halten', HA)
        # E1 Start: DELETE, Takt sehen (batteryMode verlaesst unknown), dann POST hold; Zuruecklesen nach gesehenem Takt
        f, g, o, s = neu()
        e = lauf(g, o, s)
        sch = f.schreibt()
        chk('Start an frischem evcc: DELETE (bewirkt nichts), ohne Warten POST hold (%s; %s)' % (e['status'], arten(f)), e['status'].startswith('OK: halten geschrieben')
            and arten(f) == ['DELETE', 'POST hold'] and sch[1][0] < 1001.0)
        f1b, g1b, o1b, s1b = neu()
        f1b.http('DELETE', 'http://x:1/api/batterymode', 1)
        f1b.http('POST', 'http://x:1/api/batterymode/charge', 1)
        f1b.http('DELETE', 'http://x:1/api/batterymode', 1)
        f1b.schlaf(1)
        n = len(f1b.schreibt())
        e = lauf(g1b, o1b, s1b)
        chk('Start nach fremdem charge (geloescht, Takt noch offen): DELETE, Takt gesehen, POST (%s)' % [x for x in f1b.schreibt()[n:]],
            arten(f1b, n) == ['DELETE', 'POST hold'] and f1b.schreibt()[n + 1][0] >= 1003.0)
        chk('Zuruecklesen: batteryMode hold und Wirkungsprobe', any('batteryMode hold nach' in m for m in e['meldungen'])
            and any('Wirkungsprobe' in m for m in e['meldungen']) and f.bm == 'hold')
        chk('Faehigkeiten: laden, weil evcc charge nennt; Leistungsgrenze nicht verfuegbar, auto_* nur Auskunft', 'Leistungsgrenze' in e['faehigkeiten']['nicht_verfuegbar']
            and e['faehigkeiten']['woerter'] == ['frei', 'halten', 'laden', 'nicht_laden'] and 'nicht_laden' not in e['faehigkeiten']['nicht_verfuegbar']
            and 'auto_budget_kwh' in e['faehigkeiten']['auskunft'] and e['faehigkeiten']['zusaetze'] == ['entladen_max_w', 'laden_max_w', 'ladeleistung_w', 'laden_bis_pct'])
        fk, gk, ok_, sk = neu(modes=('normal', 'hold'))
        e = lauf(gk, ok_, sk)
        chk('Faehigkeiten: ohne charge kein laden, ohne holdcharge kein nicht_laden', e['faehigkeiten']['woerter'] == ['frei', 'halten'] and 'nicht_laden' in e['faehigkeiten']['nicht_verfuegbar'] and e['faehigkeiten']['zusaetze'] == ['entladen_max_w'])
        # E2 / E3 nichts, dann Erneuern direkt
        f.schlaf(10)
        e = lauf(g, o, s)
        chk('10 s spaeter: nichts gesendet (%s)' % e['status'], len(f.schreibt()) == 2 and e['status'].startswith('OK: steht'))
        f.schlaf(16)
        e = lauf(g, o, s)
        chk('Erneuern nach >= 25 s: nur POST (%s)' % arten(f, 2), arten(f, 2) == ['POST hold'] and e['status'].startswith('OK'))
        # E4 Totmann-Luecke: Lauf im Ablauf-Fenster -> DELETE, Takt sehen, POST; danach verfaellt der Modus wieder
        f2 = EvccAttrappe()
        f2.http('POST', 'http://x:1/api/batterymode/hold', 1)
        f2.bis_ablauf()
        f2.http('POST', 'http://x:1/api/batterymode/hold', 1)
        chk('Gegenprobe Attrappe: POST im Ablauf-Fenster bleibt ohne Frist', stillstand(f2, 300) == 'hold' and f2.frist is None)
        f2 = EvccAttrappe()
        f2.http('POST', 'http://x:1/api/batterymode/hold', 1)
        f2.bis_ablauf()
        f2.http('DELETE', 'http://x:1/api/batterymode', 1)
        f2.http('POST', 'http://x:1/api/batterymode/hold', 1)
        chk('Gegenprobe Attrappe: DELETE + POST im Ablauf-Fenster bleibt ohne Frist (E4)', stillstand(f2, 300) == 'hold')
        for text, iv, verzug in (('Intervall 3 s', 3, 0.0), ('Intervall 3 s, Takt 2.5 s verzoegert', 3, 2.5), ('Intervall 30 s', 30, 0.0),
                                 ('Intervall 30 s, Takt 2.5 s verzoegert', 30, 2.5)):
            f3, g3, o3, s3 = neu(interval=iv)
            lauf(g3, o3, s3)
            f3.bis_ablauf()
            if verzug:
                f3.verzoegere(verzug)
            n = len(f3.schreibt())
            e = lauf(g3, o3, s3)
            chk('%s: Lauf im Ablauf-Fenster -> DELETE, POST (%s; %s)' % (text, arten(f3, n), e['status']), arten(f3, n) == ['DELETE', 'POST hold']
                and e['status'].startswith('OK: halten'))
            chk('%s: ohne Erneuern verfaellt hold wieder (ext=%s)' % (text, f3.ext), stillstand(f3, 200) == 'unknown' and not f3.tot)
        # E5 Start-Regel allein: neues Objekt, unser hold laeuft (26 s), Erneuern faellig -> erst DELETE
        f4, g4, o4, s4 = neu()
        lauf(g4, o4, s4)
        f4.schlaf(26)
        n = len(f4.schreibt())
        e = lauf(geraet(f4), o4, s4)
        chk('Treiber-Neustart allein: DELETE vor POST (%s)' % arten(f4, n), arten(f4, n) == ['DELETE', 'POST hold'] and e['status'].startswith('OK'))
        # E6 Sendeluecke allein: gleiches Objekt, unser hold laeuft noch (55 s) -> erst DELETE
        f4.schlaf(55)
        n = len(f4.schreibt())
        g4b = geraet(f4)
        g4b._gestartet = True
        g4b._mono_send = f4.t - 55
        e = lauf(g4b, o4, s4)
        chk('Sendeluecke 55 s allein: DELETE vor POST (%s)' % arten(f4, n), arten(f4, n) == ['DELETE', 'POST hold'] and e['status'].startswith('OK'))
        # E7 evcc-Neustart: Feld fehlt -> DELETE, Takt (unknown -> normal), POST
        f4.schlaf(5)
        f4.neustart()
        n = len(f4.schreibt())
        e = lauf(g4b, o4, s4)
        chk('evcc-Neustart: DELETE, POST (%s)' % arten(f4, n), arten(f4, n) == ['DELETE', 'POST hold'] and f4.ext == 'hold'
            and not any('Hand' in m for m in e['meldungen']) and e['status'].startswith('OK'))
        # E8 Befund 1: evcc stirbt hart waehrend halten, danach frei -> aktiv normal (Batterie-Befehl normal), dann geloescht
        absicht('frei')
        f4.schlaf(5)
        f4.neustart()
        n, nb = len(f4.schreibt()), len(f4.befehle)
        e = lauf(g4b, o4, s4)
        chk('evcc hart neu waehrend halten, dann frei: DELETE, POST normal, DELETE (%s; %s)' % (arten(f4, n), e['status']),
            arten(f4, n) == ['DELETE', 'POST normal', 'DELETE'] and e['status'].startswith('OK: frei'))
        chk('... evcc befiehlt der Batterie normal, danach steht nichts (ext=%s, Befehle %s)' % (f4.ext, f4.befehle[nb:]),
            f4.befehle[nb:] == ['normal'] and f4.ext == 'unknown' and f4.frist is None and not f4.tot)
        n = len(f4.schreibt())
        f4.schlaf(10)
        e = lauf(g4b, o4, s4)
        chk('frei erledigt: naechster Lauf sendet nichts (%s)' % e['status'], len(f4.schreibt()) == n and e['status'].startswith('OK: steht'))
        absicht('halten', HA)
        f4.schlaf(5)
        n = len(f4.schreibt())
        e = lauf(g4b, o4, s4)
        chk('danach halten: DELETE, Zeitregel (Takt unsichtbar), POST (%s)' % arten(f4, n), arten(f4, n) == ['DELETE', 'POST hold']
            and e['status'].startswith('OK'))
        chk('... und ohne Erneuern verfaellt es (kein Modus ohne Frist)', stillstand(f4, 200) == 'unknown' and not f4.tot)
        # E9 frei beim Start des Treibers, obwohl nichts gesetzt ist -> aktiv; frei nach Laufluecke wieder aktiv
        absicht('frei')
        f5, g5, o5, s5 = neu()
        e = lauf(g5, o5, s5)
        chk('frei beim Start: DELETE, POST normal, DELETE (%s)' % arten(f5), arten(f5) == ['DELETE', 'POST normal', 'DELETE'] and e['status'].startswith('OK: frei'))
        f5.schlaf(70)
        n = len(f5.schreibt())
        e = lauf(g5, o5, s5)
        chk('frei nach Laufluecke 70 s wieder aktiv (%s)' % arten(f5, n), arten(f5, n) == ['DELETE', 'POST normal', 'DELETE'])
        f5.schlaf(5)
        n = len(f5.schreibt())
        e = lauf(g5, o5, s5)
        chk('frei ohne Luecke: nichts', len(f5.schreibt()) == n)
        # Normalzustand (Absicht alt) nach evcc-Absturz waehrend halten
        absicht('halten', HA)
        f5.schlaf(5)
        lauf(g5, o5, s5)
        f5.schlaf(5)
        f5.neustart()
        rahmen.atomar(ap, dict(rahmen.json_lesen(ap)[0], stand=rahmen.iso(t - rahmen._dt.timedelta(minutes=45))))
        n = len(f5.schreibt())
        e = lauf(g5, o5, s5)
        chk('Absicht alt nach evcc-Absturz waehrend halten -> Normalzustand aktiv: POST normal (%s)' % arten(f5, n), 'POST normal' in arten(f5, n)
            and f5.ext == 'unknown' and e['soll']['quelle'] == 'Normalzustand')
        absicht('halten', HA)
        # E10 frei bei unserem hold -> POST normal direkt (Frist laeuft), Wirkung, DELETE
        f6, g6, o6, s6 = neu()
        lauf(g6, o6, s6)
        absicht('frei')
        f6.schlaf(5)
        n = len(f6.schreibt())
        e = lauf(g6, o6, s6)
        chk('frei bei unserem hold: POST normal, DELETE (%s)' % arten(f6, n), arten(f6, n) == ['POST normal', 'DELETE'] and f6.ext == 'unknown'
            and f6.befehle[-1] == 'normal')
        absicht('halten', HA)
        # E11 Hand: fremder Modus -> PAUSE, auch nach evccs Ablauf; Hand-DELETE ebenso
        f7, g7, o7, s7 = neu()
        lauf(g7, o7, s7)
        f7.schlaf(5)
        f7.http('POST', 'http://x:1/api/batterymode/normal', 1)
        n = len(f7.schreibt())
        e = lauf(g7, o7, s7)
        chk('fremder externer Modus -> PAUSE (%s)' % e['status'], e['status'].startswith('PAUSE') and len(f7.schreibt()) == n)
        f7.schlaf(70)
        e = lauf(g7, o7, s7)
        chk('PAUSE gilt nach evccs Ablauf weiter, nichts geschrieben', e['status'].startswith('PAUSE') and len(f7.schreibt()) == n)
        f7c, g7c, o7c, s7c = neu()
        f7c.http('POST', 'http://x:1/api/batterymode/charge', 1)
        f7c.schlaf(5)
        e = lauf(g7c, o7c, s7c)
        chk('fremder Modus ohne eigenes Schreiben davor -> PAUSE (%s)' % e['status'], e['status'].startswith('PAUSE') and 'fremder externer Modus charge' in e['status']
            and len(f7c.schreibt()) == 1)
        # FREMD_AKKU_V1: ein Programm stellt denselben Akku immer wieder (EOS connect): zweimal Handpause, dann STOPP; einmal und danach Ruhe -> die App stellt wieder
        for fremd_, wort_, m_ in ((3, 'halten', 'normal'), (0, 'halten', 'normal'), (4, 'frei', 'hold'), (0, 'frei', 'hold')):   # je 60 s bleibt sein Modus in evcc ohne Frist stehen, je 80 s laeuft er ab
            absicht(wort_, HA) if wort_ == 'halten' else absicht(wort_)
            f7f, g7f, o7f, s7f = neu()
            s7f['hand_pause_s'] = 100
            S7, nach = [], None
            for k in range(90):   # 30 min
                if k == 3 or fremd_ and k > 3 and k % fremd_ == 0:
                    f7f.http('POST', 'http://x:1/api/batterymode/' + m_, 1)
                n = len(f7f.schreibt())
                e = lauf(g7f, o7f, s7f)
                w_ = e['status'].split(':')[0]
                if not S7 or S7[-1] != w_:
                    S7.append(w_)
                nach = len(f7f.schreibt()) - n
                f7f.schlaf(20)
            if fremd_:
                chk('FREMD_AKKU_V1 anderes Programm (Absicht %s): erst Pause, dann STOPP, nichts mehr gesendet (%s; %s)' % (wort_, S7, e['status']), S7 == ['OK', 'PAUSE', 'OK', 'PAUSE', 'OK', 'STOPP'] and nach == 0 and f7f.tot == (fremd_ == 3)
                    and 'zweiter Schreiber: 3 Aenderungen von aussen' in e['status'])
                for k in range(180 if fremd_ == 4 else 1000):   # eine Stunde lang kein fremder Modus, steht er noch, sechs: bis dahin haelt die App weiter an
                    e = lauf(g7f, o7f, s7f)
                    f7f.schlaf(19)
                chk('FREMD_AKKU_V1 nicht sofort wieder (%s)' % e['status'], e['status'].startswith('STOPP'))
                for k in range(30 if fremd_ == 4 else 100):
                    e = lauf(g7f, o7f, s7f)
                    f7f.schlaf(20)
                chk('FREMD_AKKU_V1 das andere Programm ist aus -> die App stellt wieder (%s)' % e['status'], e['status'].startswith('OK'))
            else:
                chk('FREMD_AKKU_V1 ein einzelner Eingriff bleibt eine Handpause (%s: %s)' % (wort_, S7), S7 == ['OK', 'PAUSE', 'OK'])
        absicht('halten', HA)
        # FREMD_AKKU_V1: im Schatten stellt das andere Programm zu Recht; danach zaehlt nichts davon. Dreimal ein Mensch im Abstand von 100 min ist kein Programm
        z7 = {}
        s7_ = [fremd_akku(z7, 1e9 + 20 * k, 'hold') for k in range(500)]
        chk('FREMD_AKKU_V1 im Schatten zaehlt nichts', not any(s7_) and not z7['evcc_fremd'])
        z7 = {}
        for k in range(5):
            z7['evcc_wir'] = True
            s7_.append(fremd_akku(z7, 1e9 + 6000 * k, 'hold'))
        chk('FREMD_AKKU_V1 fuenfmal ein Mensch mit langem Abstand: kein zweiter Schreiber', not any(s7_))
        z7 = {'evcc_eigene': {'hold': 1e9}}
        for k in range(5):
            z7.update(evcc_wir=True, evcc_eigene={'hold': 1e9 + 300 * k})
            s7_ += [fremd_akku(z7, 1e9 + 300 * k + d_, 'hold') for d_ in (1, 9, 29)] + [fremd_akku(z7, 1e9 + 300 * k + 31, None)]
        chk('FREMD_AKKU_V1 evcc zeigt noch unseren Modus von eben: kein fremder', not any(s7_))
        chk('FREMD_AKKU_V1 steht er danach immer noch, zaehlt er', [bool(fremd_akku(dict(z7, evcc_wir=True, evcc_fremd={'n': 2, 'zuletzt': 1e9 + 1200}), 1e9 + 1200 + d_, 'hold')) for d_ in (29, 31)] == [False, True])
        for iv_, je_ in ((10, 10), (30, 10), (30, 20), (30, 40)):   # traegere evcc, ein Programm, das sehr oft sendet: es kommt schon beim Loeschen dazwischen
            f7o, g7o, o7o, s7o = neu(interval=iv_)
            s7o['hand_pause_s'] = 100
            alt_ = f7o.schlaf

            def dazu(s, f_=f7o, je=je_, a=alt_):   # das andere Programm sendet auch, waehrend unser Treiber wartet
                while s > 0:
                    d_ = min(s, je - (f_.t % je) or je)
                    a(d_)
                    s -= d_
                    if f_.t % je < 1e-6 and f_.t > 60:
                        f_.http('POST', 'http://x:1/api/batterymode/charge', 1)
            f7o.schlaf = g7o._schlafen = dazu
            t7 = f7o.t
            while f7o.t - t7 < 3600 and not lauf(g7o, o7o, s7o)['status'].startswith('STOPP'):
                dazu(5)
            chk('FREMD_AKKU_V1 evcc alle %d s, das Programm alle %d s: STOPP nach %.0f min' % (iv_, je_, (f7o.t - t7) / 60), f7o.t - t7 < 1800)
        f8, g8, o8, s8 = neu()
        lauf(g8, o8, s8)
        f8.schlaf(10)
        f8.http('DELETE', 'http://x:1/api/batterymode', 1)
        n = len(f8.schreibt())
        e = lauf(g8, o8, s8)
        chk('Hand-DELETE vor Fristende -> PAUSE (%s)' % e['status'], e['status'].startswith('PAUSE') and len(f8.schreibt()) == n)
        f8b, g8b, o8b, s8b = neu()
        s8b['hand_pause_s'] = 100
        lauf(g8b, o8b, s8b)
        f8b.schlaf(5)
        f8b.http('POST', 'http://x:1/api/batterymode/charge', 1)
        lauf(g8b, o8b, s8b)
        f8b.schlaf(120)
        n = len(f8b.schreibt())
        e = lauf(g8b, o8b, s8b)
        chk('nach hand_pause_s wird wieder gestellt (%s)' % e['status'], e['status'].startswith('OK: halten') and len(f8b.schreibt()) > n)
        # E12 Waechter: unser Modus ohne Frist -> FEHLER, Heilung (DELETE, Takt), nie OK; danach wieder gestellt
        f9, g9, o9, s9 = neu()
        lauf(g9, o9, s9)
        g9._gestartet = True
        f9.frist, f9.tot = None, True
        f9.schlaf(70)
        n = len(f9.schreibt())
        e = lauf(g9, o9, s9)
        chk('Modus ueberlebt seine Frist -> FEHLER und Heilung (%s)' % e['status'], e['status'].startswith('FEHLER') and 'Frist' in e['status']
            and 'gelungen' in e['status'] and arten(f9, n) == ['DELETE'] and f9.ext == 'unknown')
        f9.schlaf(5)
        e = lauf(g9, o9, s9)
        chk('nach der Heilung wieder gesetzt, mit Frist', e['status'].startswith('OK: halten') and f9.frist is not None)
        # E13 eigene Waise (POST kam an, Zustand nicht geschrieben) ist keine Hand
        f10, g10, o10, s10 = neu()
        rahmen.atomar(os.path.join(o10, 'akku', 'zustand.json'), {'evcc_geplant': {'modus': 'hold', 'wand': f10.t}})
        f10.http('POST', 'http://x:1/api/batterymode/hold', 1)
        f10.schlaf(5)
        e = lauf(g10, o10, s10)
        chk('eigene Waise -> keine Hand (%s)' % e['status'], not e['status'].startswith('PAUSE') and e['status'].startswith('OK'))
        # E14 evcc zeigt keinen Takt (eingefroren) -> Loesch-Regel setzt NICHT, FEHLER
        f11, g11, o11, s11 = neu()
        lauf(g11, o11, s11)
        f11.schlaf(26)
        f11._fort()
        f11.eingefroren = True
        n = len(f11.schreibt())
        e = lauf(geraet(f11), o11, s11)
        chk('kein Takt nach DELETE -> FEHLER, kein POST (%s)' % e['status'], e['status'].startswith('FEHLER') and 'keinen Takt' in e['status']
            and arten(f11, n) == ['DELETE'])
        # E15 Treiber-Ende: scharf -> DELETE; Schatten -> nichts
        f12, g12, o12, s12 = neu()
        lauf(g12, o12, s12)
        rahmen.beenden('akku', g12, False, s12, o12)
        chk('Beenden im Schatten: kein DELETE', _l(f12)[1] == 'POST' and f12.ext == 'hold')
        b = rahmen.beenden('akku', g12, True, s12, o12)
        chk('Beenden scharf: DELETE (%s)' % b['status'], _l(f12)[1] == 'DELETE' and f12.ext == 'unknown')
        # E16 Schatten: ohne Marker / ohne --scharf / Steller niemand oder fremd -> kein POST/DELETE
        for text, kw, scharf in (('ohne Marker', {'marker': False}, True), ('ohne --scharf', {}, False), ('Steller niemand', {'steller': 'niemand'}, True),
                                 ('Steller fremd', {'steller': 'ha_profil'}, True)):
            f13, g13, o13, s13 = neu(**kw)
            e = lauf(g13, o13, s13, scharf)
            chk('%s: nichts an evcc geschrieben (%s)' % (text, e['status']), f13.schreibt() == [])
        # E17 nicht unterstuetzt -> abgelehnt, nichts gesendet
        f14, g14, o14, s14 = neu(modes=('normal', 'charge'))
        e = lauf(g14, o14, s14)
        chk('halten ohne hold/holddischarge -> ABGELEHNT (%s)' % e['status'], e['status'].startswith('ABGELEHNT') and f14.schreibt() == [])
        for wort, z, szus in (('nicht_laden', {'laden_max_w': 500}, None), ('nicht_laden', {'laden_max_w': 0, 'entladen_max_w': 0}, None), ('frei', {'laden_max_w': 2500}, None), ('laden', {'ladeleistung_w': 3000}, None),
                              ('halten', HA, {'ladeziel_pct': 80})):
            absicht(wort, z, szus)
            f14, g14, o14, s14 = neu()
            e = lauf(g14, o14, s14)
            chk('%s %s %s -> ABGELEHNT (%s)' % (wort, z, szus, e['status']), e['status'].startswith('ABGELEHNT') and f14.schreibt() == [])
        absicht('halten', HA, {'auto_budget_kwh': 4.0, 'auto_status': 'OK'})
        f14, g14, o14, s14 = neu()
        e = lauf(g14, o14, s14)
        chk('Stellweg-Zusatz auto_* als Auskunft: gestellt und gemeldet', e['status'].startswith('OK: halten') and any('Auskunft' in m for m in e['meldungen']))
        absicht('halten', HA)
        g14._modes = ['normal', 'hold']
        r = g14.schreiben({'wort': 'laden', 'zusatz': {}}, {'roh': {}}, {})
        chk('schreiben selbst sendet keinen Modus ausserhalb modes', not r['ok'] and r['gesendet'] == [])
        # E18 holddischarge statt hold
        f15, g15, o15, s15 = neu(modes=('normal', 'holddischarge', 'charge'))
        e = lauf(g15, o15, s15)
        chk('holddischarge statt hold (%s)' % e['status'], _l(f15)[2] == '/api/batterymode/holddischarge' and e['status'].startswith('OK'))
        # E19 zweiter Schreiber
        for text, kw in (('Automatik an (optimizerAutomatic)', {'automatik': 'on'}), ('Optimierer an, evcc nennt keine Automatik', {'optimizer': True, 'automatik': None}), ('Optimierer an, Automatik nur ein Bool', {'optimizer': True, 'automatik': False}),
                         ('Optimierer an, Automatik leer', {'optimizer': True, 'automatik': ''}), ('Optimierer und Automatik an', {'optimizer': True, 'automatik': 'full'}),
                         ('Netzladegrenze gesetzt', {'netzgrenze': 0.25}), ('Netzladegrenze 0 gesetzt', {'netzgrenze': 0}),
                         ('Entladesperre an', {'entladesperre': True})):
            f16, g16, o16, s16 = neu(**kw)
            e = lauf(g16, o16, s16)
            chk('%s -> STOPP, nichts gesendet (%s)' % (text, e['status']), e['status'].startswith('STOPP: zweiter Schreiber') and f16.schreibt() == [])
        f16, g16, o16, s16 = neu(optimizer=True)   # OPT_NUR_RAT_V1: Automatik 'off'
        e = lauf(g16, o16, s16)
        chk('OPT_NUR_RAT_V1 der Optimierer raet nur -> die App stellt (%s)' % e['status'], e['status'].startswith('OK') and len(f16.schreibt()) > 0)
        LP_ = [{'mode': 'pv'}, {'mode': 'pv', 'optimizerControlled': True}]
        chk('OPT_NUR_RAT_V1 stellt er einen Ladepunkt, ist er ein zweiter Schreiber, auch wenn die Automatik aus heisst', [optimierer_stellt(x) for x in (
            {'optimizer': True, 'optimizerAutomatic': 'off', 'loadpoints': LP_}, {'optimizer': True, 'optimizerAutomatic': 'off', 'loadpoints': LP_[:1]}, {'optimizer': True, 'optimizerAutomatic': 'off'},
            {'optimizer': False, 'optimizerAutomatic': 'full'}, {'optimizerAutomatic': 'off'}, {}, {'optimizer': True}, {'optimizer': 'x', 'optimizerAutomatic': 'Off'})] == [True, False, False, True, False, False, True, True])
        f16, g16, o16, s16 = neu()
        lauf(g16, o16, s16)
        f16.automatik = 'on'
        f16.schlaf(30)
        n = len(f16.schreibt())
        e = lauf(g16, o16, s16)
        chk('Automatik geht an, waehrend wir stellen -> nicht mehr erneuern', e['status'].startswith('STOPP') and len(f16.schreibt()) == n)
        # E20 409, evcc weg, keine steuerbare Batterie, Ersatz, Dimmen, Antwort, Wirkung, interval, Zeitgrenze
        f17, g17, o17, s17 = neu(post_code=409)
        e = lauf(g17, o17, s17)
        chk('HTTP 409 -> FEHLER im Kanal (%s)' % e['status'], e['status'].startswith('FEHLER: Schreiben') and '409' in e['status'])
        f17, g17, o17, s17 = neu(weg=True)
        t0 = time.time()
        e = lauf(g17, o17, s17)
        k, _ = rahmen.json_lesen(os.path.join(o17, 'akku', 'kanal.json'))
        chk('evcc weg -> FEHLER im Kanal, kein Haengen', e['status'].startswith('FEHLER: Geraet nicht lesbar') and k and time.time() - t0 < 5)
        f17, g17, o17, s17 = neu(steuerbar=False)
        e = lauf(g17, o17, s17)
        chk('keine steuerbare Batterie -> STOPP (%s)' % e['status'], e['status'].startswith('STOPP') and f17.schreibt() == [])
        f17, g17, o17, s17 = neu(ersetzt='normal')
        e = lauf(g17, o17, s17)
        chk('evcc ersetzt den Modus -> FEHLER (%s)' % e['status'], e['status'].startswith('FEHLER: Zuruecklesen'))
        f17, g17, o17, s17 = neu()
        lauf(g17, o17, s17)
        f17.ersetzt = 'normal'
        f17.schlaf(26)
        e = lauf(g17, o17, s17)
        chk('evcc ersetzt beim Erneuern -> FEHLER (%s)' % e['status'], e['status'].startswith('FEHLER: Zuruecklesen') and _l(f17)[1] == 'POST')
        f17, g17, o17, s17 = neu(antwort='"normal"')
        e = lauf(g17, o17, s17)
        chk('Antwortwert ein anderer Modus -> FEHLER', e['status'].startswith('FEHLER: Zuruecklesen') and 'Ersatz' in e['status'])
        f17, g17, o17, s17 = neu(dimmen='normal')
        e = lauf(g17, o17, s17)
        if FOLGE_PRUEFEN:      # FOLGE_PRUEFEN_V1: hold -> normal ist kein erlaubter Fall mehr
            chk('batteryMode normal bei extern hold -> FEHLER, geloescht (%s; %s)' % (e['status'], arten(f17)), e['status'].startswith('FEHLER: Zuruecklesen')
                and 'folgt dem externen Modus hold' in e['status'] and arten(f17) == ['DELETE', 'POST hold', 'DELETE'] and f17.ext == 'unknown')
        else:
            chk('Dimmen: batteryMode != extern -> OK und gemeldet', e['status'].startswith('OK: halten') and any('Dimmen' in m for m in e['meldungen']))
        f17, g17, o17, s17 = neu()
        f17.power = 800
        e = lauf(g17, o17, s17)
        chk('Wirkungsprobe meldet Entladen trotz halten', any('FRAGLICH' in m for m in e['meldungen']))
        f17, g17, o17, s17 = neu(mit_interval=False)
        e = lauf(g17, o17, s17)
        chk('ohne interval: Rueckfall gemeldet', any('kein interval' in m for m in e['meldungen']))
        f17, g17, o17, s17 = neu()
        g17.zeitgrenze(5)
        f17.schlaf(6)
        chk('Gesamt-Zeitgrenze je Lauf greift', 'Zeitgrenze' in str(g17.lesen({}).get('fehler')))
        # E21 Adresse ist ein Argument, ohne Zugangsdaten
        for u in ('http://user:pw@host:7070', 'http://host:7070/api', 'ftp://host'):
            try:
                EvccGeraet(u)
                chk('Adresse %s abgelehnt' % u, False)
            except ValueError:
                chk('Adresse abgelehnt', True)
        # E22 ohne wer stellt -> nichts
        class _Ohne(object):
            pass
        f18, g18, o18, _s = neu()
        e = rahmen.lauf('akku', g18, True, None, None, o18, ap, t, anlage_mod=_Ohne())
        chk('ohne wer stellt -> nichts gesendet', f18.schreibt() == [] and "wer stellt' noch nicht" in e['status'])

        # ================= V3 (e0912c) =================
        def zst(o):
            return rahmen.json_lesen(os.path.join(o, 'akku', 'zustand.json'))[0] or {}

        def sendezeiten(f, ab=0, art='POST'):
            return [x[0] for x in f.schreibt()[ab:] if x[1] == art]

        def abstaende(zeiten):
            return [round(b - a_, 1) for a_, b in zip(zeiten, zeiten[1:])]

        def t_von(f):
            return t + rahmen._dt.timedelta(seconds=f.uhr() - 1000.0)

        def schl(f, g, o, s, dauer, takt=5.0, beob=None, wer_pfad=None, einmal=False, scharf=True):
            aus = []
            rc = schleife(g, 'akku', scharf, s, o, ap, takt, dauer, einmal, aus.append, wer_pfad, f.uhr, f.schlaf, lambda: t_von(f), beob)
            return rc, aus

        absicht('halten', HA)
        if FOLGE_PRUEFEN:
            # F1 Intervall 3 s, evcc kann die Batterie nicht stellen: Befund schon im Zuruecklesen (ein Intervall + Karenz), DELETE, Ruhe
            f, g, o, s = neu()
            f.batterie_tot = True
            e = lauf(g, o, s)
            z = zst(o)
            chk('F1 batteryMode folgt nicht (Intervall 3 s): FEHLER, DELETE, Ruhe (%s; %s)' % (e['status'][:150], arten(f)),
                e['status'].startswith('FEHLER: Zuruecklesen: batteryMode unknown folgt dem externen Modus hold') and 'Ruhe 900 s' in e['status']
                and arten(f) == ['DELETE', 'POST hold', 'DELETE'] and f.ext == 'unknown' and isinstance(z.get('evcc_folge_ruhe'), dict)
                and z.get('evcc_modus') is None)
            zt = [x[0] for x in f.schreibt()] + [0.0, 0.0, 0.0]
            chk('F1 gewartet wurde ein Intervall + Karenz, nicht drei Intervalle (%.1f s)' % (zt[2] - zt[1]),
                3.0 + FOLGE_KARENZ_S <= zt[2] - zt[1] <= 4.0 + FOLGE_KARENZ_S < 3 * 3.0 + FOLGE_KARENZ_S)
            k, _ = rahmen.json_lesen(os.path.join(o, 'akku', 'kanal.json'))
            kg = ((k or {}).get('zurueck') or {}).get('gesendet') or []
            chk('F1 der Befund steht im Fehlerkanal, das DELETE unter gesendet (%s)' % [x.get('methode') for x in kg], isinstance(k, dict)
                and k.get('status') == e['status'] and k['sensor']['state'].startswith('FEHLER') and len(kg) == 1 and kg[0].get('methode') == 'DELETE'
                and kg[0].get('http') == 200 and 'Folge-Befund' in str(kg[0].get('warum')))
            f.batterie_tot = False
            n = len(f.schreibt())
            stat = []
            for _i in range(8):
                f.schlaf(100)
                stat.append(lauf(g, o, s)['status'])
            chk('F1 in der Ruhe (800 s): STOPP mit Grund, nichts gestellt (%s)' % stat[0][:120], all(x.startswith('STOPP: Ruhe nach Folge-Befund bis ') for x in stat)
                and len(set(stat)) == 1 and len(f.schreibt()) == n)
            f.schlaf(110)
            e = lauf(g, o, s)
            chk('F1 nach der Ruhe (900 s) wird wieder gestellt, mit Loesch-Regel (%s; %s)' % (e['status'], arten(f, n)), e['status'].startswith('OK: halten geschrieben')
                and arten(f, n) == ['DELETE', 'POST hold'] and any('Ruhe nach Folge-Befund vorbei' in m for m in e['meldungen'])
                and 'evcc_folge_ruhe' not in zst(o))
            # F2 Intervall 30 s: das Zuruecklesen wartet hoechstens 20 s; der Befund faellt in einem spaeteren Lauf (ein Intervall + Karenz)
            f, g, o, s = neu(interval=30)
            f.batterie_tot = True
            e = lauf(g, o, s)
            tp = sendezeiten(f)[0]
            chk('F2 Intervall 30 s: erster Lauf OK und gemeldet, Zuruecklesen wartet hoechstens 20 s (%.1f s; %s)' % (f.t - tp, e['status']),
                e['status'].startswith('OK: halten geschrieben') and any('noch nicht' in m for m in e['meldungen']) and f.t - tp <= FOLGE_WARTE_MAX_S + 1.0)
            folge, n = [], len(f.schreibt())
            while f.t - tp < 60 and not (folge and folge[-1][1].startswith('FEHLER')):
                f.schlaf(5)
                folge.append((round(f.t - tp, 1), lauf(g, o, s)['status']))
            chk('F2 Befund im ersten Lauf nach Intervall + Karenz: FEHLER, Heilung = DELETE (%s)' % [(a_, b[:40]) for a_, b in folge],
                folge[-1][1].startswith('FEHLER: batteryMode unknown folgt dem externen Modus hold seit') and 'Heilung gelungen: geloescht' in folge[-1][1]
                and 30.0 + FOLGE_KARENZ_S < folge[-1][0] <= 36.0 + FOLGE_KARENZ_S and all(b.startswith('OK') for _a, b in folge[:-1]) and arten(f, n)[-1] == 'DELETE' and f.ext == 'unknown')
            chk('F2 bis zum Befund hielt das Erneuern (kein Ablauf), danach Ruhe', f.ablaeufe == 0 and 'evcc_folge_ruhe' in zst(o))
            n = len(f.schreibt())
            f.schlaf(5)
            e = lauf(g, o, s)
            chk('F2 naechster Lauf: STOPP, nichts gestellt (%s)' % e['status'][:80], e['status'].startswith('STOPP: Ruhe nach Folge-Befund') and len(f.schreibt()) == n)
            # F3 gesund bei Intervall 30 s: nie ein Befund, das Erneuern laeuft
            f, g, o, s = neu(interval=30)
            stat = [lauf(g, o, s)['status']]
            for _i in range(40):
                f.schlaf(5)
                stat.append(lauf(g, o, s)['status'])
            chk('F3 gesund (Intervall 30 s, 200 s): nur OK, kein Ablauf, batteryMode hold (%s)' % sorted(set(x[:22] for x in stat)),
                all(x.startswith('OK') for x in stat) and f.ablaeufe == 0 and f.bm == 'hold' and zst(o).get('evcc_folge', {}).get('ok') is True)
            # F4 folgte schon, weicht spaeter ab: die Uhr laeuft ab der Lesung, Befund nach Intervall + Karenz
            f, g, o, s = neu()
            lauf(g, o, s)
            f.schlaf(5)
            lauf(g, o, s)
            f.batterie_tot, f.bm = True, 'normal'
            ta, folge = f.t, []
            while f.t - ta < 60 and not (folge and folge[-1][1].startswith('FEHLER')):
                f.schlaf(5)
                e = lauf(g, o, s)
                folge.append((round(f.t - ta, 1), e['status'], any('noch nicht' in m for m in e['meldungen'])))
            chk('F4 spaetere Abweichung: erst gemeldet, ein Intervall + Karenz nach der ersten Lesung FEHLER und DELETE (%s)' % [(a_, b[:24]) for a_, b, _c in folge],
                len(folge) >= 3 and all(b.startswith('OK') and c for _a, b, c in folge[:-1]) and folge[-1][1].startswith('FEHLER: batteryMode normal folgt')
                and 3.0 + FOLGE_KARENZ_S < folge[-1][0] - folge[0][0] <= 8.0 + FOLGE_KARENZ_S and f.ext == 'unknown')
            # F5 erlaubt und gemeldet: extern charge, batteryMode hold (par. 14a) -- kein Befund, auch nach langer Zeit
            f, g, o, s = neu(modes=('normal', 'hold', 'charge'), dimmen='hold')
            f.http('POST', 'http://x:1/api/batterymode/charge', 1)
            zz = {'evcc_modus': 'charge', 'evcc_gesendet_wand': f.t}
            f.schlaf(40)
            r = g.lesen(zz)
            chk('F5 charge -> hold ist erlaubt und gemeldet, kein Befund (%s)' % r.get('frist_tot'), r['ok'] and not r.get('frist_tot') and r['stellbar']
                and any('par. 14a' in m for m in r['hinweise']))
            zz = {'evcc_modus': 'charge', 'evcc_gesendet_wand': f.t - 40}
            f.dimmen = 'normal'
            f.bm = 'normal'
            r = g.lesen(zz)
            chk('F5 Gegenprobe: charge -> normal ist nicht erlaubt', bool(r.get('frist_tot')) and 'folgt dem externen Modus charge' in r['frist_tot'])
            # F6 Schatten: Befund gemeldet, nichts gesendet
            f, g, o, s = neu(interval=30)
            f.batterie_tot = True
            lauf(g, o, s)
            f.schlaf(15 + FOLGE_KARENZ_S)
            n = len(f.schreibt())
            e = lauf(g, o, s, False)
            chk('F6 Folge-Befund im Schatten: FEHLER gemeldet, nichts gesendet (%s)' % e['status'][-40:], e['status'].startswith('FEHLER: batteryMode')
                and 'nicht geheilt (Schatten)' in e['status'] and len(f.schreibt()) == n)
            # F7 DELETE scheitert beim Befund: Ruhe gilt trotzdem, der Modus verfaellt von selbst
            f, g, o, s = neu()
            f.batterie_tot = True
            alt_http = f.http

            def kein_delete(methode, url, timeout):
                if methode == 'DELETE' and f.ext == 'hold':
                    return 500, 'kaputt'
                return alt_http(methode, url, timeout)
            g.http = kein_delete
            e = lauf(g, o, s)
            g.http = alt_http
            chk('F7 DELETE scheitert: FEHLER nennt es, Ruhe gilt (%s)' % e['status'][-90:], 'DELETE HTTP 500' in e['status'] and 'evcc_folge_ruhe' in zst(o) and f.ext == 'hold')
            n = len(f.schreibt())
            f.schlaf(70)
            e = lauf(g, o, s)
            chk('F7 danach verfallen (60 s), weiter STOPP, nichts gestellt', f.ext == 'unknown' and e['status'].startswith('STOPP: Ruhe') and len(f.schreibt()) == n)
            # F8 Ruhe-Eintrag kaputt: gilt neu, nie still vorbei
            f, g, o, s = neu()
            rahmen.atomar(os.path.join(o, 'akku', 'zustand.json'), {'evcc_folge_ruhe': {'bis': 'morgen'}})
            e = lauf(g, o, s)
            chk('F8 Ruhe-Eintrag unlesbar -> Ruhe gilt neu (%s)' % e['status'][:60], e['status'].startswith('STOPP: Ruhe nach Folge-Befund') and f.schreibt() == [])
            if FREI_BUDGET:
                # F9 frei, die Batterie nimmt normal nicht an: geloescht, Ruhe, kein Dauerversuch
                absicht('frei')
                f, g, o, s = neu()
                f.batterie_tot = True
                e = lauf(g, o, s)
                chk('F9 frei ohne Wirkung: FEHLER, geloescht, Ruhe (%s; %s)' % (e['status'][:110], arten(f)), e['status'].startswith('FEHLER: Schreiben: frei: batteryMode unknown folgt normal')
                    and arten(f) == ['DELETE', 'POST normal', 'DELETE'] and f.ext == 'unknown' and 'evcc_folge_ruhe' in zst(o))
                zt = [x[0] for x in f.schreibt()] + [0.0, 0.0, 0.0]
                chk('F9 gewartet wurde ein Intervall + Karenz (%.1f s)' % (zt[2] - zt[1]), 3.0 + FOLGE_KARENZ_S <= zt[2] - zt[1] <= 4.0 + FOLGE_KARENZ_S)
                n = len(f.schreibt())
                f.schlaf(5)
                e = lauf(g, o, s)
                chk('F9 naechster Lauf: STOPP, nichts gesendet', e['status'].startswith('STOPP: Ruhe') and len(f.schreibt()) == n)
                absicht('halten', HA)

        if FREI_BUDGET:
            # B1 frei bei Intervall 30 s und spaetem Takt: normal wird erneuert, das DELETE trifft eine laufende Frist
            f, g, o, s = neu(interval=30)
            lauf(g, o, s)
            f.schlaf(5)
            lauf(g, o, s)
            absicht('frei')
            f.schlaf(5)
            f._fort()
            f.naechster = f.t + 33.0
            n, nl = len(f.schreibt()), len(f.loeschen_frist)
            e = lauf(g, o, s)
            zt = [x[0] for x in f.schreibt()[n:]]
            chk('B1 frei, Wirkung erst nach 33 s: POST normal, erneuert, DELETE bei laufender Frist (%s; %s; Abstaende %s)' % (e['status'], arten(f, n), abstaende(zt)),
                e['status'].startswith('OK: frei geschrieben') and arten(f, n) == ['POST normal', 'POST normal', 'DELETE'] and f.loeschen_frist[nl:] == [True]
                and f.ablaeufe == 0 and max(abstaende(zt)) <= ERNEUERN_S + 1.0 and any('1-mal erneuert' in m for m in e['meldungen']))
            # B2 langsame Antworten (jede Anfrage 7 s): die Frist reisst nie, das DELETE trifft sie
            for text, kw in (('GET 7 s', {'GET': 7.0}), ('alle 7 s', {'GET': 7.0, 'POST': 7.0, 'DELETE': 7.0})):
                absicht('halten', HA)
                f, g, o, s = neu(interval=30)
                lauf(g, o, s)
                absicht('frei')
                f.schlaf(5)
                f._fort()
                f.naechster = f.t + 36.0
                f.langsam = dict(kw)
                n, nl = len(f.schreibt()), len(f.loeschen_frist)
                e = lauf(g, o, s)
                zt = [x[0] for x in f.schreibt()[n:]]
                chk('B2 frei bei langsamen Antworten (%s): kein Ablauf, DELETE bei laufender Frist (%s; %s; Abstaende %s)' % (text, e['status'][:60], arten(f, n), abstaende(zt)),
                    f.ablaeufe == 0 and f.loeschen_frist[nl:] == [True] and arten(f, n)[-1] == 'DELETE' and max(abstaende(zt)) <= LUECKE_S
                    and f.ext == 'unknown')
            # B3 frei kommt zur Ruhe, auch wenn der Lauf lange dauert (Laufluecke zaehlt ab dem Ende des Laufs)
            absicht('halten', HA)
            f, g, o, s = neu(interval=30)
            lauf(g, o, s)
            f.schlaf(5)
            lauf(g, o, s)
            absicht('frei')
            f.schlaf(5)
            f._fort()
            f.naechster = f.t + 48.0
            g._gestartet = False             # wie nach einem Neustart des Treibers: Loesch-Regel + Wirkung = langer Lauf
            n, ta = len(f.schreibt()), f.t
            e = lauf(g, o, s)
            dauer = f.t - ta
            folge = []
            for _i in range(6):
                f.schlaf(5)
                folge.append(lauf(g, o, s)['status'])
            chk('B3 frei nach einem Lauf von %.0f s (+ Takt 5 s > 50 s): die Laeufe danach senden nichts (%s; %s)' % (dauer, arten(f, n), sorted(set(folge))),
                dauer + 5 > LUECKE_S and e['status'].startswith('OK: frei geschrieben') and arten(f, n) == ['DELETE', 'POST normal', 'DELETE']
                and all(x.startswith('OK: steht auf frei') for x in folge))
            # B4 Erneuern ohne Antwort (kam aber an): der spaetere Ablauf gilt
            absicht('halten', HA)
            f, g, o, s = neu()
            lauf(g, o, s)
            f.schlaf(26)
            f.haengt = ('POST',)
            e = lauf(g, o, s)
            f.haengt = ()
            t2 = ([0.0] + sendezeiten(f))[-1]
            chk('B4 POST ohne Antwort -> FEHLER, die Sendung ist genannt (%s)' % e['status'][:60], e['status'].startswith('FEHLER: Schreiben') and e['geschrieben'] is True
                and isinstance(zst(o).get('evcc_geplant'), dict))
            f.schlaf(70)
            f.eingefroren = True
            zz_ = zst(o)
            g.lesen(zz_)
            chk('B4 der Ablauf zaehlt ab der Sendung ohne Antwort (%.1f statt %.1f)' % (zz_.get('evcc_abgelaufen', {}).get('wand', 0), ([0.0, 0.0] + sendezeiten(f))[-2] + 60),
                abs(zz_.get('evcc_abgelaufen', {}).get('wand', 0) - (t2 + FRIST_S)) < 0.5)
            # B5 das DELETE von frei kommt spaet an: gilt als abgelaufen (Zeitregel beim naechsten Setzen)
            absicht('frei')
            f2, g2, o2, s2 = neu(interval=30)
            f2.http('POST', 'http://x:1/api/batterymode/hold', 1)
            f2.schlaf(31)
            f2._fort()
            zz = {'evcc_modus': 'hold', 'evcc_gesendet_wand': f2.t - 31, 'evcc_folge': {'modus': 'hold', 'ab': f2.t - 31, 'ok': True}}
            g2._gestartet, g2._mono_send = True, f2.t - 31
            ist = g2.lesen(zz)
            f2._fort()
            f2.naechster = f2.t + 22.0
            f2.spaet = {'DELETE': 30.0}
            r = g2.schreiben({'wort': 'frei', 'zusatz': {}}, ist, zz)
            chk('B5 DELETE 30 s unterwegs: frei gelingt, gilt als abgelaufen (%s; %s)' % (g2._frei_text[-60:], arten(f2)), r['ok'] and 'gilt als abgelaufen' in g2._frei_text
                and isinstance(zz.get('evcc_abgelaufen'), dict) and zz['evcc_abgelaufen'].get('modus') == 'normal' and f2.ablaeufe == 0)
            # B6 waehrend frei auf die Wirkung wartet, setzt jemand einen anderen Modus: nicht loeschen, FEHLER; danach Handvorrang
            f, g, o, s = neu(interval=30)
            alt_http, zaehl = f.http, [0]

            def mit_hand(methode, url, timeout):
                if methode == 'GET' and f.ext == 'normal':
                    zaehl[0] += 1
                    if zaehl[0] == 2:
                        alt_http('POST', 'http://x:1/api/batterymode/charge', 1)
                return alt_http(methode, url, timeout)
            g.http = mit_hand
            e = lauf(g, o, s)
            g.http = alt_http
            chk('B6 fremder Modus waehrend frei wartet: FEHLER, der fremde Modus bleibt stehen (%s; %s)' % (e['status'][:80], arten(f)),
                e['status'].startswith('FEHLER: Schreiben: frei: normal steht nicht mehr (extern charge') and f.ext == 'charge' and arten(f)[-1] == 'POST charge')
            f.schlaf(5)
            n = len(f.schreibt())
            e = lauf(g, o, s)
            chk('B6 naechster Lauf: PAUSE Handvorrang, nichts gesendet (%s)' % e['status'][:60], e['status'].startswith('PAUSE: Handvorrang') and len(f.schreibt()) == n)
            absicht('halten', HA)

        if LESE_NACHLAUF:
            # N1 /api/state zeigt die Sendung 1 s lang nicht: kein falscher FEHLER, gemeldet; frei ebenso
            absicht('halten', HA)
            f, g, o, s = neu()
            f.traege = 1.0
            e = lauf(g, o, s)
            chk('N1 traeges /api/state (1 s): halten OK, gemeldet (%s)' % e['status'][:70], e['status'].startswith('OK: halten geschrieben')
                and any('/api/state zeigte hold erst nach' in m for m in e['meldungen']) and f.ext == 'hold')
            f.schlaf(26)
            e = lauf(g, o, s)
            chk('N1 Erneuern bei traegem /api/state: OK', e['status'].startswith('OK: halten geschrieben') and arten(f)[-1] == 'POST hold')
            absicht('frei')
            f.schlaf(5)
            n = len(f.schreibt())
            e = lauf(g, o, s)
            chk('N1 frei bei traegem /api/state: OK, POST normal und DELETE (%s; %s)' % (e['status'][:60], arten(f, n)), e['status'].startswith('OK: frei geschrieben')
                and arten(f, n) == ['POST normal', 'DELETE'] and f.ext == 'unknown')
            f.schlaf(5)
            e = lauf(g, o, s)
            chk('N1 danach kein falscher Handvorrang (%s)' % e['status'][:50], e['status'].startswith('OK: steht auf frei'))
            absicht('halten', HA)
            # N2 Gegenprobe: uebernimmt evcc wirklich nicht (Ersatz), bleibt es beim FEHLER -- nach LESE_NACHLAUF_S
            f, g, o, s = neu(ersetzt='normal')
            f.traege = 1.0
            e = lauf(g, o, s)
            zt = [x[0] for x in f.log if x[1] == 'GET' and x[0] >= sendezeiten(f)[-1]]
            chk('N2 echter Ersatz bleibt FEHLER, nach %.1f s Nachlesen (%s)' % (zt[-1] - zt[0] if zt else -1, e['status'][:70]),
                e['status'].startswith('FEHLER: Zuruecklesen: batteryModeExternal normal statt hold') and zt and 3.0 <= zt[-1] - zt[0] <= 4.0)

        if PROZESS_SPERRE:
            # P1 zwei Sperren im selben Ordner
            f, g, o, s = neu()
            p1 = ProzessSperre(o, 'akku', g)
            chk('P1 erste Sperre', p1.nehmen() == (True, ''))
            p2 = ProzessSperre(o, 'akku', geraet(f))
            ok2, g2_ = p2.nehmen()
            chk('P1 zweite Sperre auf denselben Stellweg abgewiesen, Grund nennt Datei und pid (%s)' % g2_[:120], ok2 is False and 'prozess.lock' in g2_
                and '"pid": %d' % os.getpid() in g2_ and p2.fds == [])
            p3 = ProzessSperre(o, 'anderer_name', geraet(f))
            ok3, g3_ = p3.nehmen()
            chk('P1 anderer Stellweg-Name, dasselbe evcc: abgewiesen (%s)' % g3_[:80], ok3 is False and ('prozess_evcc_%s.lock' % evcc_kennung('http://127.0.0.1:7070')) in g3_ and '127' not in g3_.split('prozess_')[-1] and p3.fds == [])   # ADRESSE_RAUS_V1
            p4 = ProzessSperre(o, 'akku', EvccGeraet('http://localhost:7070', http=f.http, uhr=f.uhr, schlaf=f.schlaf, mono=f.uhr))
            ok4, g4_ = p4.nehmen()
            chk('P1 derselbe Stellweg, andere Schreibweise der Adresse: abgewiesen', ok4 is False and 'prozess.lock' in g4_)
            p5 = ProzessSperre(o, 'anderer_name', EvccGeraet('http://192.0.2.1:7070', http=f.http, uhr=f.uhr, schlaf=f.schlaf, mono=f.uhr))
            chk('P1 anderer Stellweg und anderes evcc: frei', p5.nehmen() == (True, ''))
            p5.lassen()
            # P2 die Schleife bricht ab, stellt nichts, schreibt nicht in den Kanal des laufenden Prozesses
            rc, aus_ = schl(f, g, o, s, 30)
            chk('P2 Schleife bei gehaltener Sperre: rc 3 mit Grund, nichts gesendet, Kanal unberuehrt (%s)' % (aus_[:1],), rc == 3 and f.schreibt() == [] and f.log == []
                and len(aus_) == 1 and aus_[0].startswith('FEHLER: prozessweite Sperre: ein anderer Treiber-Prozess haelt')
                and not os.path.exists(os.path.join(o, 'akku', 'kanal.json')) and os.path.exists(os.path.join(o, 'akku', 'prozess_abgewiesen.json')))
            rc, aus_ = schl(f, g, o, s, None, einmal=True, scharf=False)
            chk('P2 auch der Einzellauf und der Schatten: rc 3', rc == 3 and f.log == [])
            p1.lassen()
            rc, aus_ = schl(f, g, o, s, None, einmal=True)
            chk('P2 nach dem Ende des ersten: laeuft (rc %s, %s)' % (rc, aus_[:1]), rc == 0 and aus_ and 'OK: halten geschrieben' in aus_[0])
            pz = ProzessSperre(o, 'akku', g)
            chk('P2 die Schleife gibt die Sperre am Ende frei', pz.nehmen() == (True, ''))
            pz.lassen()

        if SCHLEIFE_SCHUTZ:
            # S1 Erneuern alle 20-30 s bei jedem erlaubten Takt, kein Ablauf, am Ende DELETE
            for takt in (1.0, 5.0, 10.0):
                f, g, o, s = neu()
                rc, aus_ = schl(f, g, o, s, 150, takt)
                ab = abstaende(sendezeiten(f))
                chk('S1 Schleife Takt %.0f s, 150 s: Erneuern alle 20-30 s (%s), kein Ablauf, Ende = DELETE' % (takt, ab), rc == 0 and len(ab) >= 4
                    and all(20.0 <= x <= 30.0 for x in ab) and f.ablaeufe == 0 and f.ext == 'unknown' and arten(f)[-1] == 'DELETE'
                    and 'BEENDET: zurueckgenommen' in aus_[-1])
            for takt in (0.5, 11.0, 60.0, True):
                f, g, o, s = neu()
                rc, aus_ = schl(f, g, o, s, 30, takt)
                chk('S1 Takt %r abgelehnt (rc 2), nichts gesendet' % (takt,), rc == 2 and f.log == [] and aus_ and aus_[0].startswith('FEHLER: --takt'))
            chk('S1 takt_pruefen: 1, 5 und 10 s erlaubt; 0.99, 10.01, nan, inf, None und Text nicht', all(takt_pruefen(x) is None for x in (1, 1.0, 5.0, 10))
                and all(takt_pruefen(x) for x in (0.99, 10.01, float('nan'), float('inf'), None, '5', False)))
            # S2 zweiter Schreiber waehrend der Schleife: nicht mehr stellen
            f, g, o, s = neu()
            marke = {}

            def b_zweiter(e):
                if f.t >= 1040 and 't' not in marke:
                    f.automatik, marke['t'], marke['n'] = 'on', f.t, len(f.schreibt())
            rc, aus_ = schl(f, g, o, s, 200, 5.0, b_zweiter)
            chk('S2 zweiter Schreiber in der Schleife: STOPP, danach kein POST mehr (%s)' % arten(f, marke['n']), any('STOPP: zweiter Schreiber' in x for x in aus_)
                and 'POST hold' not in arten(f, marke['n']) and f.ablaeufe == 1)
            # S3 Modus nicht unterstuetzt: abgelehnt in jedem Lauf
            f, g, o, s = neu(modes=('normal', 'charge'))
            rc, aus_ = schl(f, g, o, s, 60)
            chk('S3 Modus nicht unterstuetzt in der Schleife: ABGELEHNT, nichts gesendet (%s)' % aus_[0][26:80], aus_[0].split(' ', 1)[1].startswith('ABGELEHNT')
                and f.schreibt() == [])
            # S4 Handgriff waehrend der Schleife: Ruhe 900 s
            f, g, o, s = neu()
            marke = {}

            def b_hand(e):
                if f.t >= 1040 and 't' not in marke:
                    f.http('POST', 'http://x:1/api/batterymode/charge', 1)
                    marke['t'], marke['n'] = f.t, len(f.schreibt())
            rc, aus_ = schl(f, g, o, s, 1100, 5.0, b_hand)
            nach = [x for x in f.schreibt()[marke['n']:]]
            chk('S4 Handgriff in der Schleife: PAUSE, 900 s nichts gestellt, danach wieder (%s)' % [(round(x[0] - marke['t']), x[1]) for x in nach[:3]],
                any(' PAUSE: Handvorrang' in x for x in aus_) and nach and nach[0][0] - marke['t'] >= 900.0 and nach[0][0] - marke['t'] <= 915.0
                and arten(f, marke['n'])[:2] == ['DELETE', 'POST hold'])
            # S5 Absicht wird alt bzw. meldet nicht OK: Normalzustand (frei aktiv), dann Ruhe
            for text, aend in (('alt', {'stand': rahmen.iso(t - rahmen._dt.timedelta(minutes=45))}), ('status nicht OK', {'status': 'FEHLER: Test'}),
                               ('plan_status nicht OK', {'plan_status': 'FEHLER: Test'})):
                absicht('halten', HA)
                f, g, o, s = neu()
                marke = {}

                def b_alt(e):
                    if f.t >= 1040 and 't' not in marke:
                        rahmen.atomar(ap, dict(rahmen.json_lesen(ap)[0], **aend))
                        marke['t'], marke['n'] = f.t, len(f.schreibt())
                rc, aus_ = schl(f, g, o, s, 200, 5.0, b_alt)
                chk('S5 Absicht %s in der Schleife: Normalzustand frei (POST normal, DELETE), danach nichts (%s)' % (text, arten(f, marke['n'])),
                    arten(f, marke['n']) == ['POST normal', 'DELETE'] and any('OK: frei geschrieben (Normalzustand)' in x for x in aus_) and f.ext == 'unknown'
                    and f.ablaeufe == 0)
            absicht('halten', HA)
            # S6 Schutzregeln des Stellwegs: die des Katalogs sind bekannt (kein Dauer-Normalzustand); eine unbekannte -> Normalzustand
            vier = [{'name': n_, 'text': n_} for n_ in ('netzladen_gesperrt_bei_wp', 'netzladen_gesperrt_bei_auto', 'netzladen_gesperrt_ohne_ladestand',
                                                         'netzladen_gesperrt_bei_netzgrenze', 'totmann_je_fenster')]
            f, g, o, s = neu()
            s['schutz'] = list(vier)
            quellen = []
            rc, aus_ = schl(f, g, o, s, 70, 5.0, lambda e_: quellen.append((e_.get('soll') or {}).get('quelle')))
            chk('S6 Schleife mit den Schutzregeln des Katalogs, 70 s: in JEDEM Lauf halten aus der Absicht, nie Normalzustand (%d Laeufe; %s)' % (
                len(quellen), arten(f)), 'OK: halten geschrieben (Absicht)' in aus_[0] and len(quellen) >= 10 and set(quellen) == {'Absicht'}
                and arten(f) == ['DELETE', 'POST hold', 'POST hold', 'POST hold', 'DELETE'] and not any('Normalzustand' in x or 'Schutz' in x for x in aus_))
            chk('S6 schutz() kennt genau diese', sorted(neu()[1].schutz()) == sorted(x['name'] for x in vier))
            f, g, o, s = neu()
            s['schutz'] = vier + [{'name': 'neue_regel', 'text': 'x'}]
            quellen = []
            rc, aus_ = schl(f, g, o, s, 40, 5.0, lambda e_: quellen.append((e_.get('soll') or {}).get('quelle')))
            chk('S6 unbekannte Schutzregel: in jedem Lauf Normalzustand, gemeldet (%s; %d Laeufe)' % (aus_[0][26:90], len(quellen)),
                'Normalzustand (Schutz neue_regel)' in aus_[0] and 'POST hold' not in arten(f) and len(quellen) >= 6
                and set(quellen) == {'Normalzustand (Schutz neue_regel)'})
            _selbsttest_akku_laden(chk, tmp, t, absicht, geraet, neu, lauf, arten, vier)
            _selbsttest_nicht_laden(chk, tmp, t, absicht, geraet, neu, lauf, arten)
            absicht('halten', HA)
            # S7 --wer-stellt je Lauf neu: Steller wechselt auf niemand -> nicht mehr stellen; Datei kaputt -> FEHLER mit Grund
            for text, inhalt, muster in (('niemand', 'niemand', ' EMPFEHLUNG: Steller niemand'), ('unlesbar', None, ' FEHLER: wer stellt')):
                f, g, o, s = neu()
                wp = os.path.join(o, 'wer.json')
                rahmen.atomar(wp, s)
                marke = {}

                def b_wer(e):
                    if f.t >= 1040 and 't' not in marke:
                        if inhalt is None:
                            open(wp, 'w').write('{kaputt')
                        else:
                            rahmen.atomar(wp, dict(s, steller=inhalt))
                        marke['t'], marke['n'] = f.t, len(f.schreibt())
                rc, aus_ = schl(f, g, o, None, 200, 5.0, b_wer, wp)
                f._fort()
                chk('S7 --wer-stellt wird %s waehrend der Schleife: nicht mehr gestellt (%s; %s; %d)' % (text, arten(f, marke['n']), [x[26:] for x in aus_ if muster in x][:1], f.ablaeufe),
                    arten(f, marke['n']) == [] and any(muster in x for x in aus_) and f.ablaeufe == 1
                    and (inhalt is not None or any('--wer-stellt' in x for x in aus_)))
            # S8 Einzellauf geht denselben Weg; ein Lauf, der wirft, beendet die Schleife nicht
            f, g, o, s = neu(automatik='on')
            rc, aus_ = schl(f, g, o, s, None, einmal=True)
            chk('S8 --einmal bei zweitem Schreiber: STOPP, nichts gesendet', rc == 0 and 'STOPP: zweiter Schreiber' in aus_[0] and f.schreibt() == [])
            f, g, o, s = neu()
            echt, zahl_ = rahmen.lauf, [0]

            def wirft(*a, **k):
                zahl_[0] += 1
                if zahl_[0] == 2:
                    raise RuntimeError('Test')
                return echt(*a, **k)
            rahmen.lauf = wirft
            try:
                rc, aus_ = schl(f, g, o, s, 40)
            finally:
                rahmen.lauf = echt
            chk('S8 ein Lauf wirft: gemeldet, die Schleife laeuft weiter (%d Laeufe)' % zahl_[0], rc == 0 and zahl_[0] >= 6
                and any('FEHLER: Schleife: RuntimeError' in x for x in aus_) and f.ablaeufe == 0)
        if NICHT_SCHARF_FRISCH and SCHLEIFE_SCHUTZ:
            # S9 NICHT_SCHARF_FRISCH_V1: der Standort (hier eine Attrappe von basis.anlage, die wie das echte Modul bis neu_laden() den alten Stand
            # haelt) setzt waehrend der Schleife nicht_scharf -> der naechste Lauf sieht es, unser Modus wird sofort zurueckgenommen (DELETE), kein Ablauf
            import types as _ty
            import basis as _bp
            sw9 = dict(sw)
            fa = _ty.ModuleType('basis.anlage')
            fa.platte, fa.cache, fa.neu = {}, [None], [0]

            def _ns():
                if fa.cache[0] is None:
                    fa.cache[0] = dict(fa.platte)
                return dict(fa.cache[0])

            def _nl():
                fa.neu[0] += 1
                fa.cache[0] = None
            fa.nicht_scharf, fa.neu_laden, fa.stellweg = _ns, _nl, lambda n_: dict(sw9) if n_ == 'akku' else (_ for _ in ()).throw(KeyError(n_))
            alt_m, alt_a = sys.modules.get('basis.anlage'), getattr(_bp, 'anlage', None)
            sys.modules['basis.anlage'], _bp.anlage = fa, fa
            try:
                for text, scharf9, fremd in (('scharf', True, False), ('Schatten', False, False), ('fremder Modus', True, True)):
                    fa.platte, fa.cache[0], fa.neu[0] = {}, None, 0
                    f, g, o, s = neu()
                    marke = {}

                    def b_ns(e):
                        if f.t >= 1040 and 't' not in marke:
                            fa.platte = {'akku': 'Test: zweiter Schreiber'}
                            if fremd:
                                f.ext, f.frist = 'charge', f.t + 60.0
                            marke['t'], marke['n'] = f.t, len(f.schreibt())
                    rc, aus_ = schl(f, g, o, None, 120, 5.0, b_ns, scharf=scharf9)
                    f._fort()
                    nach = arten(f, marke.get('n', 0))
                    z9 = zst(o)
                    if scharf9 and not fremd:
                        chk('S9 nicht_scharf waehrend der Schleife (%s): im naechsten Lauf gelesen, unser Modus zurueckgenommen, kein Ablauf (%s; %s; %d)' % (
                            text, nach, [x[26:110] for x in aus_ if 'NICHT SCHARF' in x][:1], f.ablaeufe),
                            nach == ['DELETE'] and any('NICHT SCHARF: Test: zweiter Schreiber -- Normalzustand: unser Modus zurueckgenommen (DELETE)' in x for x in aus_)
                            and f.ablaeufe == 0 and fa.neu[0] >= 10 and not z9.get('evcc_modus'))
                        k9, _ = rahmen.json_lesen(os.path.join(o, 'akku', 'kanal.json'))
                        chk('S9 auch das Beenden liest frisch: nichts zurueckgenommen, nicht scharf genannt (%s)' % str((k9 or {}).get('status'))[:90],
                            isinstance(k9, dict) and str(k9.get('status')) == 'BEENDET: Schatten -- nichts zurueckgenommen (nicht scharf: Test: zweiter Schreiber)')
                    elif not scharf9:
                        chk('S9 nicht_scharf im Schatten: nie etwas gesendet (%s)' % arten(f), f.schreibt() == [] and fa.neu[0] >= 10)
                    else:
                        chk('S9 nicht_scharf, evcc traegt einen fremden Modus: nichts geloescht (%s; %s)' % (nach, f.ext), 'DELETE' not in nach
                            and 'POST hold' not in nach)
            finally:
                if alt_m is not None:
                    sys.modules['basis.anlage'] = alt_m
                else:
                    sys.modules.pop('basis.anlage', None)
                if alt_a is not None:
                    _bp.anlage = alt_a
                elif hasattr(_bp, 'anlage'):
                    del _bp.anlage
        chk('AUTO_FUEHRT_EVCC_V1: den Lademodus eines Autos stellt diese App nicht, auch nicht mit Steller eigen', main(['--lauf', '--evcc', 'http://127.0.0.1:7070', '--stellweg', 'auto', '--scharf', '--einmal', '--ordner', tmp]) == 2)
        try:
            _selbsttest_rahmen(chk, tmp, t)   # EVCC_RAHMEN_V1
            _selbsttest_waerme(chk, tmp, t)   # EVCC_WAERME_V1
            from basis import anschluss as anschluss_
            anschluss_.mit_last(_selbsttest_last, chk, tmp, t)   # ANSCHLUSS_LAST_V1
        except Exception as e_:
            chk('Selbsttest wirft: %s' % rahmen.fehler_text(e_, 200), False)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('%s SELBSTTEST: %d ok / %d FEHL' % (FASSUNG, ok[0], len(fehl)))
    return 1 if fehl else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
