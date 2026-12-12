# -*- coding: ascii -*-
"""basis.treiber_evcc -- TREIBER_EVCC_V4 (01.12.2026, Nacht-Auftrag 8, Buendel e3312f, NICHT_SCHARF_FRISCH_V1); V3 (EW2 par. 2, T2; Sitzung EW1-4,
14.11.2026; V2 nach dem Gegner; V3 21.11.2026, Buendel e0912c: die vier Punkte vor dem ersten Scharfschalten): Geraeteteil fuer einen Stromspeicher ueber den externen Batteriemodus von evcc, Bindung
REST direkt (gemessen an evcc 0.319.0). Laeuft nur im Treiber-Rahmen basis/treiber.py (TREIBER_RAHMEN_V2: Absicht, wer stellt,
Dreifach-Sperre, Handvorrang, Fehlerkanal).

V3 (je ein Schalter am Zeilenanfang, aus = V2):
  FOLGE_PRUEFEN_V1    batteryMode muss dem externen Modus ein Intervall + FOLGE_KARENZ_S nach dem Setzen folgen (evcc setzt batteryMode nur,
                      wenn es die Batterie stellen konnte: core/site_battery.go 0.319.0, updateBatteryMode). Folgt er nicht: FEHLER im Kanal,
                      DELETE (der harmlose Zustand: kein externer Modus von uns, evcc befiehlt der Batterie von selbst wieder normal und
                      versucht das je Takt weiter), danach FOLGE_RUHE_S nichts stellen (STOPP im Kanal). Erlaubt und gemeldet ist nur
                      FOLGE_ERLAUBT: extern charge, batteryMode hold (HEMS gedimmt, par. 14a) -- der Treiber sendet charge nie.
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
  SCHLEIFE_SCHUTZ_V1  die Schleife reicht dem Rahmen die Schutzregeln des Stellwegs (SCHUTZ_IMPL; ohne sie galt jede Regel als unbekannt =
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
  python3 -B ~/basis/treiber_evcc.py --lauf --evcc http://HOST:7070 --stellweg NAME [--wer-stellt DATEI.json] [--scharf]
          [--ordner DIR] [--absicht DATEI] [--takt S] [--dauer S] [--einmal]
    Schleife alle --takt s (Vorgabe 5, erlaubt 1-10) bis SIGTERM/SIGINT oder --dauer; am Ende geordnetes Beenden. Scharf nur mit --scharf
    UND Marker <ordner>/<stellweg>/SCHARF_OK UND Steller evcc am Standort; sonst Schatten ('wuerde schreiben'). rc 0 Ende, 2 Aufruf
    falsch, 3 ein anderer Treiber-Prozess laeuft schon (prozessweite Sperre).
"""
import errno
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

FASSUNG = 'TREIBER_EVCC_V4'   # NICHT_SCHARF_FRISCH_V1 (V3: e0912c)
# Schalter V3 (aus = V2). Rueckweg je Regel, Pfad live ~/basis/treiber_evcc.py:
FOLGE_PRUEFEN = True     # FOLGE_PRUEFEN_V1: sed -i 's/^FOLGE_PRUEFEN = True/FOLGE_PRUEFEN = False/' ~/basis/treiber_evcc.py
FREI_BUDGET = True       # FREI_BUDGET_V1: sed -i 's/^FREI_BUDGET = True/FREI_BUDGET = False/' ~/basis/treiber_evcc.py
PROZESS_SPERRE = True    # PROZESS_SPERRE_V1: sed -i 's/^PROZESS_SPERRE = True/PROZESS_SPERRE = False/' ~/basis/treiber_evcc.py
SCHLEIFE_SCHUTZ = True   # SCHLEIFE_SCHUTZ_V1: sed -i 's/^SCHLEIFE_SCHUTZ = True/SCHLEIFE_SCHUTZ = False/' ~/basis/treiber_evcc.py
LESE_NACHLAUF = True     # LESE_NACHLAUF_V1: sed -i 's/^LESE_NACHLAUF = True/LESE_NACHLAUF = False/' ~/basis/treiber_evcc.py
NICHT_SCHARF_FRISCH = True   # NICHT_SCHARF_FRISCH_V1: sed -i 's/^NICHT_SCHARF_FRISCH = True/NICHT_SCHARF_FRISCH = False/' ~/basis/treiber_evcc.py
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
FOLGE_ERLAUBT = (('charge', 'hold'),)   # (extern, batteryMode): evcc haelt statt zu laden, wenn das HEMS dimmt (par. 14a); gemeldet
HTTP_TIMEOUT_S = 8.0     # Gesamtzeit je Anfrage (auch bei tropfender Antwort)
INTERVALL_RUECKFALL_S = 30.0   # traegt /api/state kein interval: evccs Vorgabe; gemeldet
INTERVALL_MAX_S = 120.0
WIRKUNG_W = 100.0        # Wirkungsprobe 'halten': entlaedt die Batterie mehr (evcc: + = Entladung), ist die Wirkung fraglich
ABBILD = (('frei', ('normal',)), ('halten', ('hold', 'holddischarge')))   # Kandidaten je Wort; welcher gilt, sagt evcc (modes)
AUSKUNFT = ['auto_budget_kwh', 'auto_hart_pct', 'auto_status', 'auto_stand', 'auto_soc_pct', 'auto_version']   # ABSICHT_V1 hausakku: Auskunft
NICHT_VERFUEGBAR = ['Leistungsgrenze', 'Ladeziel', 'laden mit Ladeleistung', 'nicht_laden']
_URL = re.compile(r'^https?://[A-Za-z0-9][A-Za-z0-9.-]*(:[0-9]{1,5})?\Z')
_NICHT_GESETZT = (None, '', 'unknown')


def http_std(methode, url, timeout):
    """-> (HTTP-Code, Text). Netzfehler werfen. timeout ist die GESAMTzeit der Anfrage (die Antwort wird in Stuecken gegen eine Uhr gelesen)."""
    ende = time.monotonic() + timeout
    req = urllib.request.Request(url, method=methode)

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


class EvccGeraet(object):
    treiber = 'evcc'

    def __init__(self, basis_url, http=None, uhr=None, schlaf=None, mono=None):
        if not isinstance(basis_url, str) or not _URL.match(basis_url.rstrip('/')):
            raise ValueError('evcc-Adresse muss http://host[:port] sein (ohne Pfad, ohne Zugangsdaten)')
        self.url = basis_url.rstrip('/')
        self.sperre_name = 'evcc_' + re.sub(r'[^A-Za-z0-9]+', '_', self.url.split('://', 1)[1])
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
        -> (ok, Text)"""
        self._ruhe_setzen(zustand, text)
        try:
            code, _t = self._senden('DELETE', '/api/batterymode', 'Folge-Befund: batteryMode folgt nicht', gesendet)
        except Exception as e:
            return False, 'DELETE gescheitert (%s) -- der Modus verfaellt nach 60 s von selbst; Ruhe %.0f s' % (rahmen.fehler_text(e, 80), FOLGE_RUHE_S)
        if code != 200:
            return False, 'DELETE HTTP %s -- der Modus verfaellt nach 60 s von selbst; Ruhe %.0f s' % (code, FOLGE_RUHE_S)
        zustand['evcc_modus'] = None
        return True, 'geloescht -- evcc befiehlt der Batterie selbst wieder normal; Ruhe %.0f s' % FOLGE_RUHE_S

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
        for w, kandidaten in ABBILD:
            if w == wort:
                for k in kandidaten:
                    if k in (self._modes or []):
                        return k
        return None   # kein Modus -> Ablehnung (nie ein Ersatz)

    def wort_fuer(self, modus):
        for w, _k in ABBILD:
            if modus is not None and self.modus_fuer(w) == modus:
                return w
        return None

    # --- Schnittstelle zum Rahmen ---
    def faehigkeiten(self):
        return {'woerter': [w for w, _k in ABBILD if self.modus_fuer(w)], 'zusaetze': ['entladen_max_w'], 'auskunft': list(AUSKUNFT),
                'nicht_verfuegbar': list(NICHT_VERFUEGBAR), 'modi_evcc': list(self._modes or [])}

    def pruefe(self, wort, zusatz):
        for k in sorted(zusatz):
            v = zusatz[k]
            if v is None:
                continue
            if k == 'entladen_max_w' and wort == 'halten' and v == 0:
                continue
            return 'Leistungsgrenze nicht verfuegbar (%s=%s): evcc stellt nur Modi' % (k, v)
        return None

    def lesen(self, zustand):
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
        opt, oa = st.get('optimizer'), st.get('optimizerAutomatic')
        if opt not in (None, False) or oa not in (None, False, '', 'off'):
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
        roh = {'batteryMode': bm, 'batteryModeExternal': ext if gesetzt else ('fehlt' if feld_fehlt else 'nicht gesetzt'),
               'interval': self._interval, 'battery_power_w': bat.get('power'), 'modes': modes, 'optimizer': opt, 'optimizerAutomatic': oa,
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
            if not self._gestartet:
                warum = 'Start des Treibers'
            elif s is not None and s > LUECKE_S:
                warum = 'Sendeluecke %.1f s' % s
            else:
                warum = 'kein eigener laufender Modus (extern %s)' % (ist.get('roh') or {}).get('batteryModeExternal')
            ok, text = self._loeschen_und_takt(warum, zustand, gesendet)
            if not ok:
                return False, 'Loesch-Regel (%s): %s -- nicht gesetzt' % (warum, text)
        zustand['evcc_geplant'] = {'modus': modus, 'wand': self.uhr()}
        self.speichern()
        tw, tm = self.uhr(), self.mono()       # Zeitstempel VOR dem Senden
        code, antwort = self._senden('POST', '/api/batterymode/' + modus, 'Erneuern' if direkt and ist.get('ext') == modus else 'setzen', gesendet)
        if code != 200:
            zustand.pop('evcc_geplant', None)
            return False, 'POST /api/batterymode/%s HTTP %s: %s' % (modus, code, (antwort or '')[:80])
        self._voll = not (direkt and ist.get('ext') == modus)
        if FOLGE_PRUEFEN and self._voll:
            zustand['evcc_folge'] = {'modus': modus, 'ab': tw, 'ok': False}      # FOLGE_PRUEFEN_V1: ab hier muss batteryMode folgen
        zustand['evcc_modus'] = modus
        zustand['evcc_gesendet_wand'] = tw
        self._mono_send = tm
        zustand['evcc_antwort'] = (antwort or '').strip()[:40]
        zustand.pop('evcc_geplant', None)
        self._gestartet = True
        return True, text

    def schreiben(self, soll, ist, zustand):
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
            return {'ok': False, 'fehler': 'DELETE HTTP %s' % code, 'gesendet': gesendet}
        zustand['evcc_modus'] = None
        return {'ok': True, 'gesendet': gesendet}


# ---------------- Schutzregeln des Stellwegs (SCHLEIFE_SCHUTZ_V1) ----------------
def _schutz_kein_netzladen(soll, lage):
    """Regeln 'kein Laden aus dem Netz, solange ...': der evcc-Treiber kennt nur frei und halten und laedt nie aus dem Netz; evccs eigene
    Netzladegrenze ist ein zweiter Schreiber (STOPP). Die Regel greift nur, wenn doch ein Laden verlangt waere."""
    if soll.get('wort') == 'laden' or (soll.get('zusatz') or {}).get('ladeleistung_w') is not None:
        return True, 'Laden aus dem Netz stellt der evcc-Treiber nie'
    return False, ''


def _schutz_totmann(soll, lage):
    """Regel 'laeuft von selbst ab, wenn es nicht erneuert wird': das leistet evcc (60 s nach der letzten Sendung); der Waechter frist_tot
    meldet und heilt einen Modus ohne Frist. Die Regel aendert das Soll nie."""
    return False, ''


SCHUTZ_IMPL = {'netzladen_gesperrt_bei_wp': _schutz_kein_netzladen, 'netzladen_gesperrt_bei_auto': _schutz_kein_netzladen,
               'netzladen_gesperrt_ohne_ladestand': _schutz_kein_netzladen, 'totmann_je_fenster': _schutz_totmann}


# ---------------- prozessweite Sperre (PROZESS_SPERRE_V1) ----------------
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
        inhalt = json.dumps({'pid': os.getpid(), 'seit': rahmen.iso(rahmen.jetzt()), 'evcc': self.url, 'fassung': FASSUNG}, sort_keys=True).encode('ascii')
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


def normal_bei_nicht_scharf(name, geraet, ordner, e):   # NICHT_SCHARF_FRISCH_V1
    """Sperrt den Lauf NUR nicht_scharf (Aufruf scharf, Marker da, Steller evcc) und steht im Zustand ein Modus von uns, nimmt geraet.beenden ihn
    zurueck (DELETE nur, wenn evcc noch unseren Modus traegt) -- unter der Geraete-Sperre. -> e (Status und Kanal neu). Wirft nie."""
    try:
        sp = e.get('sperre') or {}
        ns = sp.get('nicht_scharf')
        if not ns or not (sp.get('scharf_aufruf') and sp.get('marker') and sp.get('steller_passt')):
            return e
        o = ordner or rahmen.ordner_std()
        d = os.path.join(o, rahmen._sauber_name(name))
        zp = os.path.join(d, 'zustand.json')
        z, _g = rahmen.json_lesen(zp)
        if not isinstance(z, dict) or not z.get('evcc_modus'):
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


# ---------------- Schleife ----------------
def schleife(geraet, name, scharf, gereicht, ordner, absicht, takt=TAKT_S, dauer=None, einmal=False, aus=print, wer_pfad=None,
             uhr=None, schlaf=None, jetzt=None, beobachter=None):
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
            w = wer()
            if NICHT_SCHARF_FRISCH:   # NICHT_SCHARF_FRISCH_V1
                standort_frisch()
            try:
                e = rahmen.lauf(name, geraet, scharf, w, SCHUTZ_IMPL if SCHLEIFE_SCHUTZ else None, ordner, absicht, jetzt() if jetzt else None,
                                {'treiber': 'evcc'})
            except Exception as ex:      # rahmen.lauf wirft nie; wenn doch, endet die Schleife nicht
                e = {'stand': rahmen.iso(rahmen.jetzt()), 'status': 'FEHLER: Schleife: %s' % rahmen.fehler_text(ex)}
            if NICHT_SCHARF_FRISCH:   # NICHT_SCHARF_FRISCH_V1
                e = normal_bei_nicht_scharf(name, geraet, ordner, e)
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
            b = rahmen.beenden(name, geraet, scharf, wer(), ordner, jetzt() if jetzt else None)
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


def main(argv):
    if '--selbsttest' in argv:
        return selbsttest()
    if '--lauf' not in argv:
        print(__doc__)
        return 2
    url, name = _arg(argv, '--evcc'), _arg(argv, '--stellweg')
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
        geraet = EvccGeraet(url)
    except ValueError as e:
        print('FEHLER: %s' % rahmen.fehler_text(e))
        return 2
    return schleife(geraet, name, '--scharf' in argv, gereicht, _arg(argv, '--ordner'), _arg(argv, '--absicht'), takt, dauer, '--einmal' in argv,
                    wer_pfad=ws)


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
            st = {'battery': {'power': self.power, 'capacity': 13.4, 'soc': 49,
                              'devices': [{'name': 'battery', 'power': self.power, 'capacity': 13.4, 'soc': 49, 'minSoc': 0, 'maxSoc': 100,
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
        chk('Faehigkeiten: Leistungsgrenze und Ladeziel nicht verfuegbar, auto_* nur Auskunft', 'Leistungsgrenze' in e['faehigkeiten']['nicht_verfuegbar']
            and 'Ladeziel' in e['faehigkeiten']['nicht_verfuegbar'] and e['faehigkeiten']['woerter'] == ['frei', 'halten']
            and 'auto_budget_kwh' in e['faehigkeiten']['auskunft'] and e['faehigkeiten']['zusaetze'] == ['entladen_max_w'])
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
        for wort, z, szus in (('nicht_laden', {'laden_max_w': 0}, None), ('frei', {'laden_max_w': 2500}, None), ('laden', {'ladeleistung_w': 3000}, None),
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
        for text, kw in (('Automatik an (optimizerAutomatic)', {'automatik': 'on'}), ('Optimierer an (optimizer)', {'optimizer': True}),
                         ('Netzladegrenze gesetzt', {'netzgrenze': 0.25}), ('Netzladegrenze 0 gesetzt', {'netzgrenze': 0}),
                         ('Entladesperre an', {'entladesperre': True})):
            f16, g16, o16, s16 = neu(**kw)
            e = lauf(g16, o16, s16)
            chk('%s -> STOPP, nichts gesendet (%s)' % (text, e['status']), e['status'].startswith('STOPP: zweiter Schreiber') and f16.schreibt() == [])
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
            chk('P1 anderer Stellweg-Name, dasselbe evcc: abgewiesen (%s)' % g3_[:80], ok3 is False and 'prozess_evcc_127_0_0_1_7070.lock' in g3_ and p3.fds == [])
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
            # S6 Schutzregeln des Stellwegs: die vier des Katalogs sind bekannt (kein Dauer-Normalzustand); eine unbekannte -> Normalzustand
            vier = [{'name': n_, 'text': n_} for n_ in ('netzladen_gesperrt_bei_wp', 'netzladen_gesperrt_bei_auto', 'netzladen_gesperrt_ohne_ladestand',
                                                         'totmann_je_fenster')]
            f, g, o, s = neu()
            s['schutz'] = list(vier)
            quellen = []
            rc, aus_ = schl(f, g, o, s, 70, 5.0, lambda e_: quellen.append((e_.get('soll') or {}).get('quelle')))
            chk('S6 Schleife mit den vier Schutzregeln des Katalogs, 70 s: in JEDEM Lauf halten aus der Absicht, nie Normalzustand (%d Laeufe; %s)' % (
                len(quellen), arten(f)), 'OK: halten geschrieben (Absicht)' in aus_[0] and len(quellen) >= 10 and set(quellen) == {'Absicht'}
                and arten(f) == ['DELETE', 'POST hold', 'POST hold', 'POST hold', 'DELETE'] and not any('Normalzustand' in x or 'Schutz' in x for x in aus_))
            chk('S6 SCHUTZ_IMPL kennt genau diese vier', sorted(SCHUTZ_IMPL) == sorted(x['name'] for x in vier))
            f, g, o, s = neu()
            s['schutz'] = vier + [{'name': 'neue_regel', 'text': 'x'}]
            quellen = []
            rc, aus_ = schl(f, g, o, s, 40, 5.0, lambda e_: quellen.append((e_.get('soll') or {}).get('quelle')))
            chk('S6 unbekannte Schutzregel: in jedem Lauf Normalzustand, gemeldet (%s; %d Laeufe)' % (aus_[0][26:90], len(quellen)),
                'Normalzustand (Schutz neue_regel)' in aus_[0] and 'POST hold' not in arten(f) and len(quellen) >= 6
                and set(quellen) == {'Normalzustand (Schutz neue_regel)'})
            chk('S6 Netzlade-Regel greift, wenn doch Laden verlangt waere', _schutz_kein_netzladen({'wort': 'laden', 'zusatz': {}}, None)[0] is True
                and _schutz_kein_netzladen({'wort': 'halten', 'zusatz': {'ladeleistung_w': 100}}, None)[0] is True
                and _schutz_kein_netzladen({'wort': 'halten', 'zusatz': {'entladen_max_w': 0}}, None)[0] is False and _schutz_totmann({}, None)[0] is False)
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
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('%s SELBSTTEST: %d ok / %d FEHL' % (FASSUNG, ok[0], len(fehl)))
    return 1 if fehl else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
