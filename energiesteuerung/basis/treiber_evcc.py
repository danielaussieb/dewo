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

FASSUNG = 'TREIBER_EVCC_V12'   # V12 (Paket 76, 31.12.2026): FREMD_GERAET_V1, EVCC_ZURUECK_V1; aeltere Fassungen: ein/claude/geschichte/treiber_evcc.md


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
        try:   # EVCC_ZURUECK_V1: auch das gehoert in den Kanal, sonst weiss niemand, dass der eigene Wert noch steht
            if e.get('fassung'):
                rahmen._kanal(d, e)
        except Exception:   # noqa: BLE001 -- der Ordner ist nicht bestimmbar
            pass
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


def __getattr__(name):   # PRUEFTEIL_V1: Selbsttest und Attrappen liegen in pruef/treiber_evcc_teil.py und kommen erst, wenn jemand sie braucht
    if name not in ('selbsttest', 'EvccAttrappe', '_WaermeAttrappe', '_RahmenAttrappe'):
        raise AttributeError(name)
    import importlib   # nicht als import geschrieben: die Import-Kette der App soll den Ordner nicht mitnehmen
    return importlib.import_module('basis.pruef').dazu(globals(), 'treiber_evcc', name)


def main(argv):
    if '--selbsttest' in argv:
        return __getattr__('selbsttest')()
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


def abbruch_text(ex):
    """ABSAGE_KLAR_V1: warum der Test des Hausakkus mittendrin aufhoerte, in Worten fuer Bewohner. Vorher stand dort nur "Beim Stellen abgebrochen", der Grund stand allein im Bericht. Rein."""
    t = str(ex)
    if isinstance(ex, KeyboardInterrupt):
        return 'Abgebrochen: Die App wurde w\u00e4hrend des Tests beendet'
    if t.startswith('Not-Aus'):
        return 'Abgebrochen: Die App wurde w\u00e4hrend des Tests angehalten'
    m = re.match(r'evcc lehnt (\S+) ab \(HTTP (\S+)\)$', t)
    if m:
        was = {'charge': 'Laden aus dem Netz', 'hold': 'Entladen sperren', 'holddischarge': 'Entladen sperren', 'holdcharge': 'Laden sperren'}.get(m.group(1), m.group(1))
        return 'evcc hat \u201e%s\u201c abgelehnt (HTTP %s)' % (was, m.group(2))
    m = re.match(r'(?:GET /api/state )?HTTP (\S+)$', t)
    if m:
        return 'Abgebrochen: evcc meldet einen Fehler (HTTP %s)' % m.group(1)
    if isinstance(ex, OSError):
        return 'Abgebrochen: evcc hat w\u00e4hrend des Tests nicht geantwortet'
    return 'Abgebrochen: evcc hat etwas Unerwartetes geantwortet' if isinstance(ex, ValueError) else 'Abgebrochen: Etwas ging schief, der Grund steht im Protokoll'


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
        a_.scheitert(abbruch_text(ex))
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


# ---------------- Selbsttest ----------------


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
