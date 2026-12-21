#!/usr/bin/env python3
# -*- coding: ascii -*-
"""werkzeug/stellweg_test.py -- STELLWEG_TEST_V1 (22.11.2026, EW10 Teil b, Buendel e1212b; der Betreiber 22.11.: der Test ist ein Werkzeug auf dem
Rechner der Steuerung, er darf an den Geraeten des Standorts laufen -- je ein eigener Akt des Betreibers).
Werkzeug-Stand STELLWEG_TEST_V2 (22.11.2026, Buendel e1312c, Kleinfunde nach dem echten evcc-Test 22.11.; die Fassung der Dateien test.json,
Sicherung und Bericht bleibt STELLWEG_TEST_V1 -- der Vertrag mit den Managern und mit einrichtung.py --anwenden):
  WIRKUNG_ZEIT_V1  Wirkungsprobe am Hausakku als Folge von Lesungen (alle 5 s) ab dem Setzen bis unter 100 W oder bis zum Fenster (evcc 180 s,
                   Gen24 60 s; evcc haelt den Modus waehrenddessen ueber den Treiber); nach dem Zurueckstellen weiter lesen, bis die Entladung
                   wieder ueber 100 W ist (evcc 120 s, Gen24 60 s). Ergebnis: Wirkung im Fenster = OK (Bericht ergebnis 'bestanden'); erst nach
                   dem Fenster = BEFUND WIRKUNG ZU SPAET, keine = BEFUND WIRKUNG FEHLT (je rc 1). Ohne Entladung > 200 W zu Beginn: nicht pruefbar.
  ERGEBNIS_V1      der Bericht eines guten Tests traegt ergebnis 'bestanden' (vorher 'OK' -- einrichtung.py --anwenden zaehlt nur 'bestanden').
  ZURUECK_LEER_V1  --zurueck am Hausakku legt nur die leere TOU-Liste zurueck (der Test setzt nur auf einer leeren Liste ein Fenster); nie Fenster aus einer Datei.
  SIGNAL_ZWEI_V1   ein Signal waehrend des Zurueckstellens (auch ein zweites nach dem ersten): das Zurueckstellen laeuft zu Ende, danach
                   rc mindestens 1 und ERGEBNIS ABBRUCH (vorher rc 0 und OK ohne Hinweis -- gemessen am Gate V2, kein Tod am Signal).

Beweist an EINEM Stellweg am echten Geraet, dass der Schreibweg traegt und der Rueckweg stimmt: sichern, unveraendert schreiben, harmlos
setzen, zuruecklesen, zurueckstellen. Waehrend des Tests haelt die Test-Sperre (TEST_SPERRE_V1, Buendel e1212a) den Manager des Stellwegs still.

Aufruf (HOME = /root auf LXC 107, Interpreter ~/wp/bin/python -B):
  stellweg_test.py --stellweg d2|ladeziel|hausakku [--steller evcc --evcc http://HOST:PORT] [--ausfuehren] [--bericht ORDNER]
  stellweg_test.py --zurueck SICHERUNG.json [--ausfuehren]     (der Rueckweg aus einer Sicherung, dieselben Schreibwege)
  stellweg_test.py --selbsttest                                (ohne Netz, schreibt nur in einen Temp-Ordner)
Ohne --ausfuehren: nur Vorbedingungen und der Ablauf, den es fahren wuerde -- liest, schreibt nichts (auch keine test.json, keinen Bericht).
rc 0 Test gut (bzw. Vorbedingungen erfuellt) . 1 kein Test (Vorbedingung, Aufruf, Abbruch vor dem ersten Schreiben) oder ein Schritt
mit Befund, zurueckgestellt . 2 Zurueckstellen gescheitert: der Befund nennt den Rueckweg, test.json bleibt bis 'bis' (der Manager bleibt still).

Vorbedingungen (sonst kein Test, rc 1, Grund im Klartext): der Manager des Stellwegs traegt TEST_SPERRE_V1 und der Schalter steht an, und
seine eigene Pruefung (test_sperre aus der Datei) erkennt die Test-Datei; der Steller laut basis.anlage.stellweg(name) ist eigen (mit
--steller evcc am Hausakku: der Katalog darf eigen sagen -- dann ist der Test des Betreibers ausdruecklicher Akt fuer einen begrenzten Test, so im
Bericht); das Geraet ist lesbar (tot ist nie 'nichts zu sichern'); Schutzregeln: Hausakku kein Test, waehrend das Auto laedt oder SG4 an ist;
Ladeziel nie unter dem Ladestand, Modus des Gen24 manual; Delta 2 online. Mit --steller evcc dazu: steuerbare Batterie mit einem Modus fuer
'halten' in battery.devices[].modes, Optimierer und Netzladegrenze aus, kein fremder externer Modus, TOU-Liste am Gen24 leer (Leseweg von
byd_manager) -- vorher UND nachher.

Ablauf mit --ausfuehren (jede Ausnahme, SIGTERM/SIGINT/SIGHUP und die Gesamtfrist 10 min fuehren zu Schritt 5):
  0 test.json (bis = jetzt + 12 min) schreiben, dann warten, bis kein Lauf des Managers mehr laeuft und seine Sperre frei ist
    (Gen24: ~/gen24.lock; Delta 2: ~/takt/ecoflow.lock -- der 15-min-Cron-Lauf nimmt keine Sperre, darum zusaetzlich pgrep)
  1 Ist-Stand am Geraet lesen, Sicherung mit Zeitstempel in den Bericht-Ordner, Rueckweg als EINE Zeile auf stdout -- vor dem ersten Schreiben
  2 unveraendert schreiben (wirklich senden), zuruecklesen = gleich   3 harmlos setzen (oder mit Grund ueberspringen)
  4 zuruecklesen (+ Wirkungsprobe am Hausakku)   5 zurueckstellen, zuruecklesen = gesichert   6 test.json weg, Bericht (JSON + Text)
Schreibwege = die des Managers: Delta 2 ueber die HA-Dienste und nachlese() aus ecoflow_ost_manager.py; Ladeziel mit gen24_soc_set.py unter
flock ~/gen24.lock (tool_aufruf aus deckel_manager.py; das unveraenderte Senden, das das Werkzeug verweigert, mit demselben POST ueber
basis.gen24); Hausakku ueber basis.gen24 mit nur_daten/_fenster aus byd_manager.py; evcc ueber basis/treiber_evcc.py (schreiben, zuruecklesen,
beenden). Nie: Waermepumpe, Laden aus dem Netz, Entladen ins Auto, ein Wert ausserhalb der Grenzen.
"""
import ast
import datetime as dt
import fcntl
import importlib.util
import json
import math
import os
import signal
import subprocess
import sys
import tempfile
import time

HOME = os.path.expanduser('~')
if HOME not in sys.path:
    sys.path.insert(0, HOME)

FASSUNG = 'STELLWEG_TEST_V1'
STAND = 'STELLWEG_TEST_V2'    # Werkzeug-Stand (WIRKUNG_ZEIT_V1, ERGEBNIS_V1, ZURUECK_LEER_V1, SIGNAL_ZWEI_V1); FASSUNG bleibt der Vertrag der Dateien
GESAMT_S = 600.0             # Gesamtfrist je Test: spaetestens Start + 10 min beginnt das Zurueckstellen, auch in einem haengenden Schritt (SIGALRM)
try:                          # NACHBESSERUNG_V1: STELLWEG_TEST_FRIST_S darf die Frist nur VERKUERZEN (das Gate prueft so den haengenden Schritt)
    GESAMT_S = max(1.0, min(GESAMT_S, float(os.environ.get('STELLWEG_TEST_FRIST_S') or GESAMT_S)))
except ValueError:
    pass
RUECK_S = 240.0               # Zeitgrenze fuer Zurueckstellen + Zuruecklesen: Start + 10 min + 4 min = 14 min < bis (Start + 15 min)
BIS_MIN = 15                  # test.json gilt bis Start + 15 min -- die Grenze der Manager (TEST_SPERRE_MAX_MIN); der Stempel ist abgerundet
SICHERUNG_MAX_H = 24.0        # --zurueck nimmt nur Sicherungen dieses Werkzeugs, hoechstens so alt
WARTE_MANAGER_S = 240.0       # so lange wird auf einen laufenden Manager-Lauf gewartet
MANAGER = {'hausakku': 'byd_manager.py', 'ladeziel': 'deckel_manager.py', 'd2': 'ecoflow_ost_manager.py'}
SPERRE = {'hausakku': 'gen24.lock', 'ladeziel': 'gen24.lock', 'd2': os.path.join('takt', 'ecoflow.lock')}
# Delta 2: Schritt 3 = Ist + die kleinste Stufe des Geraets (Attribut step der Entity, am Maximum Ist - step); ohne lesbare Stufe kein Schritt 3
HALTEN_MIN = 5                # Hausakku: ein Fenster 'nicht entladen' bis jetzt + 5 min
ENTLADEN_W, RUHE_W = 200.0, 100.0   # Wirkungsprobe Hausakku (Leistung > 0 = Entladung, Rolle akku.w_evcc bzw. evcc battery.power)
# WIRKUNG_ZEIT_V1: Fenster ab dem Setzen (bis unter RUHE_W) und Frist nach dem Zurueckstellen (bis wieder ueber RUHE_W), je Weg. Gemessen 22.11.:
# Gen24 wirkte nach 10-15 s (Fenster 60 s = das Vierfache); evcc wirkt ein bis zwei Takte (30 s) spaeter, auch nach dem DELETE (Fenster 180 s =
# sechs Takte; danach 120 s = vier Takte). Alles passt in die Fristen: Start + 240 s Warten + ~40 s Schritt 2 + 180 s < GESAMT_S; die Folge nach
# dem Zurueckstellen endet spaetestens Start + GESAMT_S + RUECK_S (14 min) < bis.
WIRKUNG_MAX_S = {'gen24': 60.0, 'evcc': 180.0}
WIEDER_MAX_S = {'gen24': 60.0, 'evcc': 120.0}
try:                          # WIRKUNG_ZEIT_V1: STELLWEG_TEST_WIRKUNG_S "F[,N]" darf Fenster (F) und Frist danach (N) nur VERKUERZEN (Gate)
    _wz = [float(x) for x in (os.environ.get('STELLWEG_TEST_WIRKUNG_S') or '').split(',') if x.strip()]
    if _wz:
        for _k in WIRKUNG_MAX_S:
            WIRKUNG_MAX_S[_k] = max(1.0, min(WIRKUNG_MAX_S[_k], _wz[0]))
            WIEDER_MAX_S[_k] = max(1.0, min(WIEDER_MAX_S[_k], _wz[1] if len(_wz) > 1 else _wz[0]))
except ValueError:
    pass
EVCC_INTERVALLE = 2           # evcc: 'halten' zwei evcc-Intervalle lang, wenn die Wirkung nicht pruefbar ist (sonst haelt die Folge)
LESE_TAKT_S = 5.0
BERICHT_VORGABE = os.path.join(HOME, 'einrichtung', 'stellweg_test')
ZEILEN = []
T0 = [time.monotonic()]
LOG = [None]                  # NACHBESSERUNG_V1: <bericht>_ausgabe.txt -- jede Zeile auch dort (das Terminal kann weg sein)
AUSGABE = [True]


def say(s=''):
    """NACHBESSERUNG_V1: wirft nie -- geht das Terminal weg (PTY zu: EIO, Pipe zu: EPIPE), steht der Rest nur noch in der Logdatei und im Bericht"""
    ZEILEN.append(s)
    if LOG[0]:
        try:
            with open(LOG[0], 'a') as f_:
                f_.write(s + '\n')
        except Exception:
            pass
    if AUSGABE[0]:
        try:
            print(s)
            sys.stdout.flush()
        except (OSError, ValueError):
            AUSGABE[0] = False
            try:
                sys.stdout = open(os.devnull, 'w')     # sonst scheitert das Leeren beim Beenden (rc 120)
                sys.stderr = open(os.devnull, 'w')
            except Exception:
                pass


class Abbruch(Exception):
    pass


class KeinTest(Exception):
    pass


_IN_RUECK = [False]
_SIGNALE = []


def _signal(nr, _f):
    _SIGNALE.append(nr)       # SIGNAL_ZWEI_V1: gezaehlt wird jedes; eines waehrend des Zurueckstellens bricht nicht ab, macht aber rc mindestens 1
    if not _IN_RUECK[0]:
        raise Abbruch('Signal %d' % nr)


def signale_an():
    for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(s, _signal)
    signal.signal(signal.SIGPIPE, signal.SIG_IGN)      # NACHBESSERUNG_V1: eine Pipe zu ist ein Schreibfehler, kein Tod
    signal.signal(signal.SIGALRM, _alarm)


_ALARM = [None]               # Text der laufenden Zeitgrenze (None = keine)


def _alarm(_nr, _f):
    if _ALARM[0]:
        t, _ALARM[0] = _ALARM[0], None
        raise Abbruch(t)


def frist_scharf(sekunden, text):
    """NACHBESSERUNG_V1: Zeitgrenze per SIGALRM -- bricht auch einen haengenden Schritt ab (HTTP, flock, Werkzeug-Aufruf)"""
    _ALARM[0] = text
    signal.setitimer(signal.ITIMER_REAL, max(0.05, sekunden))


def frist_aus():
    _ALARM[0] = None
    signal.setitimer(signal.ITIMER_REAL, 0)


def frist():
    if time.monotonic() - T0[0] > GESAMT_S:
        raise Abbruch('Gesamtfrist %.0f s erreicht' % GESAMT_S)


def schlafe(s):
    ende = time.monotonic() + s
    while True:
        if not _IN_RUECK[0]:
            frist()
        r = ende - time.monotonic()
        if r <= 0:
            return
        time.sleep(min(r, 1.0))


def zahl(v):
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    if isinstance(v, bool) or x != x:
        return None
    return x


def jetzt():
    return dt.datetime.now().astimezone()


# ------------------------------------------------------------------ Funktionen der Manager (Syntaxbaum, kein Import: die Manager laufen beim Laden)
def aus_datei(pfad, namen, ns=None):
    """-> Namensraum mit den genannten Funktionen und Zuweisungen aus pfad (per Syntaxbaum)"""
    with open(pfad, encoding='utf-8') as f:
        t = ast.parse(f.read())
    body = [k for k in t.body if (isinstance(k, ast.FunctionDef) and k.name in namen) or
            (isinstance(k, ast.Assign) and any(isinstance(x, ast.Name) and x.id in namen for x in k.targets))]
    gefunden = set(k.name if isinstance(k, ast.FunctionDef) else k.targets[0].id for k in body)
    if gefunden != set(namen):
        raise KeinTest('%s: %s fehlen' % (os.path.basename(pfad), sorted(set(namen) - gefunden)))
    ns = dict(ns or {})
    ns.setdefault('os', os); ns.setdefault('sys', sys); ns.setdefault('json', json); ns.setdefault('dt', dt)
    exec(compile(ast.Module(body=body, type_ignores=[]), pfad, 'exec'), ns)
    return ns


def lade_modul(pfad, name):
    sp = importlib.util.spec_from_file_location(name, pfad)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


# ------------------------------------------------------------------ Test-Datei und Manager-Sperre
def test_pfad(stellweg):
    return os.path.join(HOME, 'treiber', stellweg, 'test.json')


def test_json_schreiben(stellweg, steller):
    p = test_pfad(stellweg)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    j = jetzt().replace(microsecond=0)
    o = {'fassung': FASSUNG, 'stellweg': stellweg, 'von': j.isoformat(), 'bis': (j + dt.timedelta(minutes=BIS_MIN)).isoformat(),
         'pid': os.getpid(), 'steller': steller}
    tmp = p + '.neu'
    with open(tmp, 'w') as f:
        json.dump(o, f)
    os.replace(tmp, p)
    return o


def test_json_weg(stellweg):
    try:
        os.remove(test_pfad(stellweg))
        return True
    except FileNotFoundError:
        return True
    except OSError:
        return False


def manager_pruefen(stellweg):
    """-> Text; wirft KeinTest, wenn der Manager die Sperre nicht traegt oder sie aus ist"""
    p = os.path.join(HOME, MANAGER[stellweg])
    try:
        with open(p, encoding='utf-8') as f:
            t = f.read()
    except OSError as e:
        raise KeinTest('%s nicht lesbar (%s)' % (MANAGER[stellweg], type(e).__name__))
    if '# TEST_SPERRE_V1' not in t:
        raise KeinTest('%s traegt TEST_SPERRE_V1 nicht -- der Manager wuerde waehrend des Tests weiter stellen' % MANAGER[stellweg])
    if not any(z.startswith('TEST_SPERRE = True') for z in t.splitlines()):
        raise KeinTest('%s: Schalter TEST_SPERRE ist aus -- der Manager wuerde waehrend des Tests weiter stellen' % MANAGER[stellweg])
    return '%s traegt TEST_SPERRE_V1, Schalter an' % MANAGER[stellweg]


def sperre_erkennt(stellweg, ordner_fuer_probe):
    """die eigene Pruefung des Managers (test_sperre aus seiner Datei) erkennt eine Test-Datei in ordner_fuer_probe"""
    ns = aus_datei(os.path.join(HOME, MANAGER[stellweg]), ('test_sperre', 'test_sperre_wort', 'TEST_SPERRE_MAX_MIN', 'TEST_SPERRE_FASSUNG'))
    return ns['test_sperre'](stellweg, ordner_fuer_probe)


def laeuft(stellweg):
    try:
        r = subprocess.run(['pgrep', '-f', os.path.join(HOME, MANAGER[stellweg])], capture_output=True, text=True, timeout=10)   # voller Pfad: Cron (~ aufgeloest), Kette und Auto-Wecker rufen ihn so
    except (OSError, subprocess.SubprocessError):
        return ['pgrep nicht lesbar']
    return [x for x in r.stdout.split() if x.strip() and int(x) != os.getpid()]


def sperre_frei(stellweg):
    p = os.path.join(HOME, SPERRE[stellweg])
    if not os.path.exists(p):
        return True
    try:
        with open(p, 'a') as fh:
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
            fcntl.flock(fh, fcntl.LOCK_UN)
        return True
    except BlockingIOError:
        return False


def warte_manager(stellweg):
    t0 = time.monotonic()
    while True:
        frist()
        lf, fr = laeuft(stellweg), sperre_frei(stellweg)
        if not lf and fr:
            return 'kein Lauf von %s, Sperre ~/%s frei (nach %.0f s)' % (MANAGER[stellweg], SPERRE[stellweg], time.monotonic() - t0)
        if time.monotonic() - t0 > WARTE_MANAGER_S:
            raise Abbruch('Lauf von %s endet nicht (%s, Sperre %s nach %.0f s)' % (MANAGER[stellweg], lf, 'frei' if fr else 'belegt', WARTE_MANAGER_S))
        schlafe(1.0)


# ------------------------------------------------------------------ Geraete
class Geraet(object):
    name = '?'
    stellweg = '?'
    wirkung = 'keine Wirkungsprobe an diesem Stellweg'

    def schutz(self, ist):
        return []

    def nachher(self, sicherung, ist):
        return []

    def zuruecklesen(self, wert):
        """am Geraet zuruecklesen; ein Geraet uebernimmt asynchron -- bis zu fuenfmal mit 1 s Pause (wie die Nachlese von gen24_soc_set.py)"""
        ist = self.lesen()
        for _i in range(4):
            if self.gleich(ist, wert):
                break
            schlafe(1.0)
            ist = self.lesen()
        return ist


class D2(Geraet):
    """Delta 2: Abgabeleistung (Rolle d2.last_w) ueber dieselben HA-Dienste und dieselbe Nachlese wie ecoflow_ost_manager.py"""
    name, stellweg = 'Delta 2 (Abgabeleistung)', 'd2'

    def __init__(self):
        from basis import zugang
        self.m = lade_modul(os.path.join(HOME, 'ecoflow_ost_manager.py'), 'st_ecoflow')
        self.E = zugang.umgebung()

    def lesen(self):
        S = {z['entity_id']: z for z in self.m.api(self.E, '/api/states') if isinstance(z, dict) and 'entity_id' in z}
        z = S.get(self.m.D2_PW) or {}
        a = z.get('attributes') or {}
        return {'wert': zahl(z.get('state')), 'roh': z.get('state'), 'status': (S.get(self.m.STATUS) or {}).get('state'),
                'betriebsart': (S.get(self.m.SEL) or {}).get('state'), 'min': zahl(a.get('min')), 'max': zahl(a.get('max')),
                'step': zahl(a.get('step')), 'step_roh': a.get('step')}

    def stufe(self, ist):
        s_ = ist.get('step')
        return s_ if s_ is not None and s_ > 0 else None

    def lesbar(self, ist):
        if ist['wert'] is None:
            return 'Abgabeleistung nicht lesbar (%r)' % (ist['roh'],)
        return None

    def schutz(self, ist):
        if str(ist.get('status') or '').lower() not in ('online', 'on'):
            return ['Delta 2 nicht online (%s)' % ist.get('status')]
        return []

    def harmlos(self, ist):
        st = self.stufe(ist)      # die kleinste Stufe, die das Geraet annimmt -- aus HA, nie geraten
        if st is None:
            return None, 'Stufe der Abgabeleistung nicht lesbar (Attribut step %r) -- Schritt 3 uebersprungen' % (ist.get('step_roh'),)
        hi = min(x for x in (ist.get('max'), self.m.D2_PW_MAX) if x is not None)
        lo = max(0.0, ist.get('min') or 0.0)          # Katalog d2.last_w: bereich [0, offen]
        w = ist['wert']
        n = w + st if w + st <= hi else w - st
        if not lo <= n <= hi:
            return None, 'kein Wert %s +-%g W (Stufe) in %.0f..%.0f W -- Schritt 3 uebersprungen' % (w, st, lo, hi)
        return n, '%.0f -> %.0f W, Stufe %g W (Betriebsart bleibt %s)' % (w, n, st, ist.get('betriebsart'))

    def pruefe_sicherung(self, s, ist):
        w = zahl(s.get('wert'))
        hi = min(x for x in (ist.get('max'), self.m.D2_PW_MAX) if x is not None)
        lo = max(0.0, ist.get('min') or 0.0)
        if w is None or not lo <= w <= hi:
            return ['Abgabeleistung %r ausserhalb %.0f..%.0f W (Katalog d2.last_w ab 0, Attribute min/max, D2_PW_MAX)' % (s.get('wert'), lo, hi)]
        return []

    def schreiben(self, wert, unveraendert=False):
        self.m.api(self.E, '/api/services/number/set_value', {'entity_id': self.m.D2_PW, 'value': wert})
        v, n = self.m.nachlese(self.E, self.m.D2_PW, self.m._gleich_zahl(wert))
        return 'number/set_value %s W gesendet, Nachlese %s (Versuch %d)' % (wert, v, n)

    def gleich(self, ist, wert):
        """gleich = innerhalb einer halben Stufe (ohne lesbare Stufe: genau)"""
        if ist['wert'] is None:
            return False
        st = self.stufe(ist)
        return abs(float(ist['wert']) - float(wert)) <= (st / 2.0 if st else 0.0)

    def nachher(self, sicherung, ist):
        if 'betriebsart' in sicherung and ist.get('betriebsart') != sicherung.get('betriebsart'):
            return ['Betriebsart %s statt %s' % (ist.get('betriebsart'), sicherung.get('betriebsart'))]
        return []

    def rueckweg(self, sich_pfad, sicherung):
        return '~/wp/bin/python -B ~/werkzeug/stellweg_test.py --zurueck %s --ausfuehren   (Delta 2 Abgabeleistung zurueck auf %s W)' % (
            sich_pfad, sicherung.get('wert'))


class _Gen24Teil(object):
    def __init__(self):
        from basis import gen24, ha, zugang
        self.gen24 = gen24
        self.E = zugang.umgebung()
        self.G = gen24.aus_umgebung(self.E, timeout=12)
        self.ha = ha.HA(*zugang.ha_zugang(env=self.E), timeout=15)
        from basis import anlage
        self.anlage = anlage

    def sitzung(self, fn):
        """unter ~/gen24.lock wie byd_manager (sperre_nehmen 45 s), Login, fn(), Logout"""
        fh, warum = self.gen24.sperre_nehmen(os.path.join(HOME, 'gen24.lock'), 45)
        if fh is None:
            raise IOError(warum)
        try:
            r = self.G.anfrage('GET', '/api/commands/Login')
            if r.status_code != 200:
                raise IOError('Gen24-Login HTTP %d' % r.status_code)
            try:
                return fn()
            finally:
                try:
                    self.G.anfrage('GET', '/api/commands/Logout')
                except Exception:
                    pass
        finally:
            fh.close()

    def ha_zustand(self, schluessel):
        try:
            eid = self.anlage.ent(schluessel)
        except Exception as e:
            return None, 'Rolle %s: %s' % (schluessel, type(e).__name__)
        try:
            z = self.ha.zustand(eid)
        except Exception as e:
            return None, '%s nicht lesbar (%s)' % (schluessel, type(e).__name__)
        if not isinstance(z, dict):
            return None, '%s fehlt in HA' % schluessel
        return z, None


class Ladeziel(_Gen24Teil, Geraet):
    """Ladeziel BAT_M0_SOC_MAX am Gen24 -- gesetzt mit gen24_soc_set.py unter flock ~/gen24.lock (tool_aufruf aus deckel_manager.py)"""
    name, stellweg = 'Ladeziel (BAT_M0_SOC_MAX am Gen24)', 'ladeziel'

    def __init__(self):
        _Gen24Teil.__init__(self)
        ns = aus_datei(os.path.join(HOME, 'deckel_manager.py'), ('tool_aufruf', 'GEN24_SPERRE_S', 'GEN24_SPERRE', 'HOME'))
        self.tool_aufruf = ns['tool_aufruf']

    def lesen(self):
        def g():
            r = self.G.anfrage('GET', '/api/config/batteries')
            if r.status_code != 200:
                raise IOError('Gen24 /api/config/batteries HTTP %d' % r.status_code)
            return r.json()
        j = self.sitzung(g)
        soc, f1 = self.ha_zustand('akku.soc')
        sp, f2 = self.ha_zustand('regler.gen24_soc_max')
        sl, f3 = self.ha_zustand('regler.gen24_soc_max_ziel')
        return {'wert': zahl(j.get('BAT_M0_SOC_MAX')), 'min': zahl(j.get('BAT_M0_SOC_MIN')), 'modus': j.get('BAT_M0_SOC_MODE'),
                'soc': zahl((soc or {}).get('state')), 'soc_fehler': f1, 'spiegel': zahl((sp or {}).get('state')), 'spiegel_fehler': f2,
                'slider': zahl((sl or {}).get('state')), 'slider_fehler': f3}

    def lesbar(self, ist):
        if ist['wert'] is None:
            return 'BAT_M0_SOC_MAX am Gen24 nicht lesbar'
        return None

    def schutz(self, ist):
        b = []
        if ist.get('modus') != 'manual':
            b.append('BAT_M0_SOC_MODE %s statt manual -- gen24_soc_set.py setzt manual, der Rueckweg stimmte nicht' % ist.get('modus'))
        if ist.get('soc') is None or not 0 <= ist['soc'] <= 100:
            b.append('Ladestand nicht lesbar (%s) -- die Grenze Ladestand ist nicht pruefbar' % (ist.get('soc_fehler') or ist.get('soc')))
        w = ist.get('wert')
        if w is None or not 20 <= w <= 100 or w != int(w):   # NACHBESSERUNG_V1 (a): gen24_soc_set.py nimmt nur ganze 20..100 -- sonst stimmte der Rueckweg nicht
            b.append('Ladeziel %s ausserhalb dessen, was gen24_soc_set.py zuruecksetzen kann (ganze Zahl 20..100)' % w)
        elif ist.get('min') is not None and ist['min'] >= w:
            b.append('BAT_M0_SOC_MIN %s nicht unter dem Ladeziel %s (gen24_soc_set.py verlangt min < max)' % (ist['min'], w))
        return b

    def pruefe_sicherung(self, s, ist):
        w = zahl(s.get('wert'))
        if w is None or w != int(w) or not 20 <= w <= 100:
            return ['Ladeziel %r keine ganze Zahl 20..100' % (s.get('wert'),)]
        if ist.get('soc') is not None and w < math.ceil(ist['soc']):
            return ['Ladeziel %.0f unter dem Ladestand %.1f %% -- nie unter den Ladestand' % (w, ist['soc'])]
        if ist.get('min') is not None and w <= ist['min']:
            return ['Ladeziel %.0f nicht ueber BAT_M0_SOC_MIN %s' % (w, ist['min'])]
        return []

    def harmlos(self, ist):
        w = ist['wert']
        n = w + 1 if w < 100 else w - 1
        if ist.get('min') is not None and n <= ist['min']:
            return None, 'Ladeziel %.0f nicht ueber BAT_M0_SOC_MIN %s -- Schritt 3 uebersprungen' % (n, ist['min'])
        if n < math.ceil(ist['soc']):
            return None, 'Ladeziel %.0f laege unter dem Ladestand %.1f %% -- Schritt 3 uebersprungen' % (n, ist['soc'])
        if not 20 <= n <= 100:
            return None, 'Ladeziel %.0f ausserhalb 20..100 (Guard des Werkzeugs)' % n
        return n, '%.0f -> %.0f %% (Ladestand %.1f %%)' % (w, n, ist['soc'])

    def schreiben(self, wert, unveraendert=False):
        if unveraendert:      # gen24_soc_set.py sagt bei gleichem Wert 'Nichts zu tun' -- derselbe POST wie das Werkzeug ueber basis.gen24
            delta = {'BAT_M0_SOC_MODE': 'manual', 'BAT_M0_SOC_MAX': int(wert)}

            def p():
                w = self.G.anfrage('POST', '/api/config/batteries', delta)
                if w.status_code != 200:
                    raise IOError('POST /api/config/batteries HTTP %d' % w.status_code)
                try:
                    ok = w.json().get('writeSuccess', [])
                except ValueError:
                    ok = []
                fehl = [k for k in delta if k not in ok]
                if fehl:
                    raise IOError('writeSuccess fehlt fuer %s' % fehl)
                return 'POST %s -> writeSuccess' % delta
            return self.sitzung(p)
        cmd = self.tool_aufruf(os.path.join(HOME, 'gen24_soc_set.py'), ['--max', str(int(wert))])
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        letzte = (r.stdout.strip().splitlines() or ['-'])[-1]
        if r.returncode != 0:
            raise IOError('gen24_soc_set.py --max %d rc %d: %s' % (int(wert), r.returncode, letzte[:120]))
        return 'gen24_soc_set.py --max %d --apply rc 0: %s' % (int(wert), letzte[:120])

    def gleich(self, ist, wert):
        return ist['wert'] is not None and float(ist['wert']) == float(wert)

    def nachher(self, sicherung, ist):
        b = []
        if ist.get('spiegel') != sicherung.get('wert'):      # Hand-Adoption des Deckels vergleicht den Spiegel mit last_applied
            b.append('HA-Spiegel regler.gen24_soc_max %s statt %s' % (ist.get('spiegel'), sicherung.get('wert')))
        if 'slider' in sicherung and ist.get('slider') != sicherung.get('slider'):
            b.append('Slider regler.gen24_soc_max_ziel %s statt %s' % (ist.get('slider'), sicherung.get('slider')))
        if ('modus' in sicherung or 'min' in sicherung) and (ist.get('modus') != sicherung.get('modus') or ist.get('min') != sicherung.get('min')):
            b.append('Gen24 min/Modus %s/%s statt %s/%s' % (ist.get('min'), ist.get('modus'), sicherung.get('min'), sicherung.get('modus')))
        return b

    def rueckweg(self, sich_pfad, sicherung):
        return 'flock -w 45 ~/gen24.lock ~/wp/bin/python ~/gen24_soc_set.py --max %d --apply' % int(sicherung['wert'])


class Hausakku(_Gen24Teil, Geraet):
    """Hausakku am Gen24: TOU-Liste ueber basis.gen24 (Leseweg und Schreibweg von byd_manager, nur_daten/_fenster aus seiner Datei)"""
    name, stellweg = 'Hausakku (TOU-Liste am Gen24)', 'hausakku'
    wirkung = ('Wirkungsprobe (WIRKUNG_ZEIT_V1): entlud der Akku vorher > %.0f W, Lesungen alle %.0f s -- die Entladung muss binnen %.0f s nach dem Setzen '
               'unter %.0f W fallen; nach dem Zurueckstellen bis %.0f s weiter, bis sie wieder da ist' % (ENTLADEN_W, LESE_TAKT_S, WIRKUNG_MAX_S['gen24'], RUHE_W,
                                                                                                       WIEDER_MAX_S['gen24']))

    def __init__(self):
        _Gen24Teil.__init__(self)
        self.byd = aus_datei(os.path.join(HOME, 'byd_manager.py'), ('nur_daten', '_fenster', 'WOCHENTAGE'))

    def tou(self):
        def g():
            r = self.G.anfrage('GET', '/api/config/timeofuse')
            if r.status_code != 200:
                raise IOError('Gen24 /api/config/timeofuse HTTP %d' % r.status_code)
            return self.byd['nur_daten'](r.json()['timeofuse'])
        return self.sitzung(g)

    def leistung(self):
        z, f = self.ha_zustand('akku.w_evcc')
        return zahl((z or {}).get('state')), f

    art = 'gen24'             # WIRKUNG_ZEIT_V1: Schluessel fuer WIRKUNG_MAX_S / WIEDER_MAX_S
    t_post = None             # WIRKUNG_ZEIT_V1: monotone Zeit vor dem letzten POST (Setzen bzw. Zurueckstellen)

    def lesung(self):
        """WIRKUNG_ZEIT_V1: eine Lesung der Leistung in der Folge waehrend des Haltens -> (W | None, Fehler)"""
        return self.leistung()

    def lesung_nach(self):
        """WIRKUNG_ZEIT_V1: eine Lesung nach dem Zurueckstellen (nur lesen) -> (W | None, Fehler)"""
        return self.leistung()

    def halten_ohne_probe(self):
        """ohne pruefbare Wirkung: das Fenster steht bis jetzt + HALTEN_MIN; nichts zu halten"""
        return None

    def lesen(self):
        t = self.tou()
        au, f1 = self.ha_zustand('auto.laedt')
        sg, f2 = self.ha_zustand('wp.sg4')
        p, f3 = self.leistung()
        return {'wert': t, 'auto_laedt': (au or {}).get('state'), 'auto_fehler': f1, 'sg4': (sg or {}).get('state'), 'sg4_fehler': f2,
                'leistung_w': p, 'leistung_fehler': f3}

    def lesbar(self, ist):
        return None if isinstance(ist.get('wert'), list) else 'TOU-Liste nicht lesbar'

    def schutz(self, ist):
        b = []
        if ist.get('auto_laedt') != 'off':
            b.append('Auto laedt bzw. nicht lesbar (%s) -- kein Test am Hausakku' % (ist.get('auto_fehler') or ist.get('auto_laedt')))
        if ist.get('sg4') != 'off':
            b.append('SG4 an bzw. nicht lesbar (%s) -- kein Test am Hausakku' % (ist.get('sg4_fehler') or ist.get('sg4')))
        return b

    def harmlos(self, ist):
        if ist['wert']:
            return None, 'TOU-Liste nicht leer (%d Fenster) -- kein Fenster dazu, Schritt 3 uebersprungen' % len(ist['wert'])
        f = self.byd['_fenster']('DISCHARGE_MAX', 0, dt.datetime.now(), HALTEN_MIN)
        return [f], 'ein Fenster nicht entladen (DISCHARGE_MAX 0 W) %s-%s' % (f['TimeTable']['Start'], f['TimeTable']['End'])

    def pruefe_sicherung(self, s, ist):
        """nur eine TOU-Liste aus Fenstern DISCHARGE_MAX/CHARGE_MAX in der Form von byd_manager -- nie CHARGE_MIN (Netzladen) aus einer Datei.
        ZURUECK_LEER_V1: und nur die LEERE Liste -- der Test setzt nur auf einer leeren Liste ein Fenster (DISCHARGE_MAX 0, Schritt 3); eine Liste mit
        Fenstern hat er nur unveraendert gesendet, die stellt byd_manager nach dem Test selbst. Nie Fenster (Leistung, Zeiten) aus einer Datei."""
        L = s.get('wert')
        if not isinstance(L, list) or len(L) > 4:
            return ['TOU-Liste fehlt oder mehr als 4 Fenster (%s)' % type(L).__name__]
        if L:
            return ['Sicherung mit %d Fenstern: --zurueck legt am Hausakku nur die leere TOU-Liste zurueck (der Test setzt nur auf einer leeren Liste ein '
                    'Fenster) -- nie Fenster aus einer Datei; die Fenster stellt byd_manager nach dem Test selbst' % len(L)]
        b = []
        for i, f in enumerate(L):
            if not isinstance(f, dict):
                b.append('Fenster %d kein Objekt' % i); continue
            if f.get('ScheduleType') not in ('DISCHARGE_MAX', 'CHARGE_MAX'):
                b.append('Fenster %d %r -- nur DISCHARGE_MAX/CHARGE_MAX, nie Netzladen aus einer Datei' % (i, f.get('ScheduleType')))
            p_ = f.get('Power')
            if isinstance(p_, bool) or not isinstance(p_, int) or not 0 <= p_ <= 20000:
                b.append('Fenster %d Power %r' % (i, p_))
            tt, wd = f.get('TimeTable'), f.get('Weekdays')
            if not isinstance(tt, dict) or not all(isinstance(tt.get(k), str) and len(tt.get(k)) == 5 and tt.get(k)[2] == ':' for k in ('Start', 'End')):
                b.append('Fenster %d TimeTable %r' % (i, tt))
            if not isinstance(wd, dict) or not all(isinstance(v, bool) for v in wd.values()) or set(wd) - set(self.byd['WOCHENTAGE']):
                b.append('Fenster %d Weekdays %r' % (i, wd))
            if not isinstance(f.get('Active'), bool) or set(f) - {'Active', 'Power', 'ScheduleType', 'TimeTable', 'Weekdays'}:
                b.append('Fenster %d Felder %s' % (i, sorted(f)))
        return b

    def schreiben(self, liste, unveraendert=False):
        def p():
            self.t_post = time.monotonic()      # WIRKUNG_ZEIT_V1: die Zeit zaehlt ab dem Senden
            w = self.G.anfrage('POST', '/api/config/timeofuse', {'timeofuse': liste})
            if w.status_code != 200:
                raise IOError('POST /api/config/timeofuse HTTP %d' % w.status_code)
            try:
                ok = w.json().get('writeSuccess', [])
            except ValueError:
                ok = []
            if 'timeofuse' not in ok:
                raise IOError('writeSuccess ohne timeofuse (%s)' % ok)
            return 'POST timeofuse (%d Fenster) -> writeSuccess' % len(liste)
        return self.sitzung(p)

    def gleich(self, ist, wert):
        return ist.get('wert') == wert

    def zuruecklesen(self, wert):
        """wie NACHLESE_V2 des byd_manager: der Gen24 legt die Liste asynchron an -- bis zu dreimal lesen"""
        ist = self.lesen()
        for _i in range(2):
            if self.gleich(ist, wert):
                break
            schlafe(3.0)
            ist = self.lesen()
        return ist

    def wirkungsprobe(self, vorher):
        """WIRKUNG_ZEIT_V1: Folge von Lesungen alle LESE_TAKT_S ab dem Setzen (t_post), bis die Entladung unter RUHE_W faellt oder das Fenster
        WIRKUNG_MAX_S[art] um ist; waehrenddessen haelt lesung() den Modus (evcc). -> (True | False | None, Text); self.wk traegt Folge und Zeiten."""
        p0 = vorher.get('leistung_w')
        fen = WIRKUNG_MAX_S[self.art]
        self.wk = wk = {'start_w': p0, 'fenster_s': fen, 'grenze_w': RUHE_W, 'folge': [], 'unter_s': None, 'ergebnis': 'nicht pruefbar'}
        if p0 is None or p0 <= ENTLADEN_W:
            wk['grund'] = ('Leistung nicht lesbar (%s)' % (vorher.get('leistung_fehler') or '-') if p0 is None else
                           'keine Entladung zu Beginn (%.0f W, pruefbar ab %.0f W)' % (p0, ENTLADEN_W))
            self.halten_ohne_probe()
            return None, 'Wirkung nicht pruefbar: %s' % wk['grund']
        t_setz = self.t_post if self.t_post is not None else time.monotonic()
        self._t_setz = t_setz
        wk['ergebnis'] = 'offen'
        while True:
            p, _f = self.lesung()
            t = time.monotonic() - t_setz
            wk['folge'].append([round(t, 1), p])
            if p is not None and p < RUHE_W:
                wk['unter_s'], wk['ergebnis'] = round(t, 1), 'im Fenster'
                return True, 'Wirkung: Entladung %.0f W -> %.0f W nach %.0f s (Fenster %.0f s)' % (p0, p, t, fen)
            if t >= fen:
                break
            schlafe(min(LESE_TAKT_S, max(0.2, fen - t)))
        wk['ergebnis'] = 'keine im Fenster'
        return False, 'keine Wirkung im Fenster: Entladung %.0f W, nach %.0f s noch %s W (Grenze %.0f W) -- nach dem Zurueckstellen wird weiter gelesen' % (
            p0, fen, p, RUHE_W)

    def folge_nach(self, ende_mono):
        """WIRKUNG_ZEIT_V1: nach dem Zurueckstellen (t_post) weiter lesen, nur lesen. Kam die Wirkung im Fenster: bis die Entladung wieder ueber RUHE_W
        ist. Kam sie nicht: faellt die Entladung jetzt unter RUHE_W, wirkte der Stellweg erst nach dem Fenster (dann weiter bis wieder da). Endet
        spaetestens nach WIEDER_MAX_S[art] bzw. ende_mono, bei einem Signal sofort. Schreibt in self.wk."""
        wk = self.wk
        t_frei = self.t_post if self.t_post is not None else time.monotonic()
        t_setz = getattr(self, '_t_setz', None)
        frist_n = WIEDER_MAX_S[self.art]
        wk.update(nach_frist_s=frist_n, folge_nach=[], wieder_s=None)
        n_sig = len(_SIGNALE)
        unten = wk.get('unter_s') is not None
        while True:
            p, _f = self.lesung_nach()
            t = time.monotonic() - t_frei
            wk['folge_nach'].append([round(t, 1), p])
            if not unten and p is not None and p < RUHE_W:     # die Wirkung kommt erst jetzt: nach dem Fenster
                unten = True
                wk['unter_nach_s'] = round(t, 1)
                if t_setz is not None:
                    wk['unter_s'] = round(time.monotonic() - t_setz, 1)
                wk['ergebnis'] = 'zu spaet'
            elif unten and p is not None and p > RUHE_W:
                wk['wieder_s'] = round(t, 1)
                break
            if t >= frist_n or time.monotonic() >= ende_mono or len(_SIGNALE) > n_sig:
                break
            schlafe(min(LESE_TAKT_S, max(0.2, min(frist_n - t, ende_mono - time.monotonic()))))
        return wk

    def rueckweg(self, sich_pfad, sicherung):
        n = len(sicherung.get('wert') or [])
        if n:   # ZURUECK_LEER_V1: --zurueck legt nur die leere Liste zurueck
            return ('kein --zurueck: die TOU-Liste stand vor dem Test auf %d Fenstern, der Test sendet sie nur unveraendert -- stimmt sie nach dem Test nicht, '
                    'stellt byd_manager sie nach dem Ende von test.json selbst' % n)
        return '~/wp/bin/python -B ~/werkzeug/stellweg_test.py --zurueck %s --ausfuehren   (TOU-Liste zurueck auf leer)' % sich_pfad


class HausakkuEvcc(Hausakku):
    """Hausakku ueber evcc (externer Batteriemodus; basis/treiber_evcc.py): frei = unveraendert, halten zwei evcc-Intervalle"""
    name, stellweg = 'Hausakku ueber evcc (Batteriemodus)', 'hausakku'
    art = 'evcc'
    wirkung = ('Wirkungsprobe (WIRKUNG_ZEIT_V1): entlud die Batterie vorher > %.0f W (evcc battery.power), Lesungen alle %.0f s bei gehaltenem Modus -- '
               'die Entladung muss binnen %.0f s nach dem Setzen unter %.0f W fallen; nach dem DELETE bis %.0f s weiter, bis sie wieder da ist' % (
                   ENTLADEN_W, LESE_TAKT_S, WIRKUNG_MAX_S['evcc'], RUHE_W, WIEDER_MAX_S['evcc']))

    def __init__(self, url):
        Hausakku.__init__(self)
        from basis import treiber_evcc
        self.te = treiber_evcc
        self.g = treiber_evcc.EvccGeraet(url)
        self.url = self.g.url
        self.z = {}

    def lesen(self):
        ist = Hausakku.lesen(self)
        ev = self.g.lesen(self.z)
        ist['tou'] = ist.pop('wert')
        ist['evcc'] = ev
        roh = ev.get('roh') or {}
        ist['wert'] = 'frei' if ev.get('ok') and not ev.get('gesetzt') else ('extern %s' % roh.get('batteryModeExternal'))
        ist['leistung_w'] = zahl(roh.get('battery_power_w'))
        return ist

    def lesbar(self, ist):
        ev = ist.get('evcc') or {}
        if not ev.get('ok'):
            return 'evcc nicht lesbar (%s)' % ev.get('fehler')
        if not isinstance(ist.get('tou'), list):
            return 'TOU-Liste am Gen24 nicht lesbar'
        return None

    def schutz(self, ist):
        b = Hausakku.schutz(self, ist)
        ev = ist['evcc']
        if not ev.get('stellbar'):
            b.append('evcc stellt nicht: %s' % ev.get('grund'))
        if ev.get('zweiter'):
            b.append('zweiter Schreiber in evcc: %s' % ev.get('zweiter'))
        if ev.get('gesetzt'):
            b.append('fremder externer Modus %s steht in evcc' % ev.get('ext'))
        if self.g.modus_fuer('halten') is None:
            b.append('kein Modus fuer halten in battery.devices[].modes (%s)' % (ev.get('roh') or {}).get('modes'))
        if ist.get('tou'):
            b.append('TOU-Liste am Gen24 nicht leer (%d Fenster) -- zwei Steller am BYD' % len(ist['tou']))
        return b

    def harmlos(self, ist):
        if zahl(ist.get('leistung_w')) is not None and ist['leistung_w'] > ENTLADEN_W:   # WIRKUNG_ZEIT_V1
            return 'halten', 'Modus %s (Name aus battery.devices[].modes), gehalten bis die Entladung unter %.0f W faellt, hoechstens %.0f s' % (
                self.g.modus_fuer('halten'), RUHE_W, WIRKUNG_MAX_S['evcc'])
        return 'halten', 'Modus %s (Name aus battery.devices[].modes) fuer %d evcc-Intervalle (%.0f s)' % (
            self.g.modus_fuer('halten'), EVCC_INTERVALLE, EVCC_INTERVALLE * self.g.intervall_s())

    def schreiben(self, wort, unveraendert=False):
        soll = {'wort': wort, 'zusatz': {}}
        ist = self.g.lesen(self.z)
        r = self.g.schreiben(soll, ist, self.z)
        if not r.get('ok'):
            raise IOError('evcc %s: %s' % (wort, r.get('fehler')))
        zr = self.g.zuruecklesen(soll, self.z)
        if not zr.get('ok'):
            raise IOError('evcc %s zuruecklesen: %s' % (wort, zr.get('fehler')))
        self.letzt = zr
        h = '; '.join(zr.get('hinweise') or []) or 'ok'
        if wort == 'halten':      # WIRKUNG_ZEIT_V1: gehalten wird in der Folge (Schritt 4, lesung()), ohne pruefbare Wirkung zwei Intervalle (halten_ohne_probe)
            self.t_post = self.g._mono_send if self.g._mono_send is not None else time.monotonic()   # Zeit vor dem POST (Treiber)
            self.soll_halten = soll
            if 'FRAGLICH' in h:
                h += ' (Lesung des Treibers direkt nach dem Setzen -- die Wirkung entscheidet die Folge in Schritt 4)'
        return 'evcc %s: %s' % (wort, h)

    def _halten(self, ist):
        """den Modus halten: Hand/zweiter Schreiber -> IOError; erneuern, wenn der Treiber es verlangt (alle 20-30 s, vor der 60-s-Frist von evcc)"""
        if ist.get('hand') or ist.get('zweiter'):
            raise IOError('evcc waehrend halten: %s' % (ist.get('hand') or ist.get('zweiter')))
        if self.g.abweichung(self.soll_halten, ist, self.z):
            r = self.g.schreiben(self.soll_halten, ist, self.z)
            if not r.get('ok'):
                raise IOError('evcc halten erneuern: %s' % r.get('fehler'))
            self.erneuert = getattr(self, 'erneuert', 0) + 1

    def lesung(self):
        """WIRKUNG_ZEIT_V1: lesen, halten (erneuern ueber den Treiber), battery.power"""
        ist = self.g.lesen(self.z)
        if not ist.get('ok'):
            raise IOError('evcc waehrend halten nicht lesbar: %s' % ist.get('fehler'))
        self._halten(ist)
        return zahl((ist.get('roh') or {}).get('battery_power_w')), None

    def lesung_nach(self):
        """WIRKUNG_ZEIT_V1: nach dem DELETE nur lesen (GET /api/state, battery.power)"""
        try:
            st = self.g._state()
        except Exception as e:
            return None, type(e).__name__
        bat = st.get('battery') if isinstance(st.get('battery'), dict) else {}
        return zahl(bat.get('power')), None

    def halten_ohne_probe(self):
        """wie bis STELLWEG_TEST_V1: zwei evcc-Intervalle halten, erneuern, wenn der Treiber es verlangt"""
        ende = time.monotonic() + EVCC_INTERVALLE * self.g.intervall_s()
        while time.monotonic() < ende:
            schlafe(min(LESE_TAKT_S, max(0.0, ende - time.monotonic())))
            self._halten(self.g.lesen(self.z))

    def gleich(self, ist, wert):
        ev = ist.get('evcc') or {}
        if wert == 'frei':
            return ev.get('ok') and not ev.get('gesetzt')
        return ev.get('ok') and ev.get('ext') == self.g.modus_fuer(wert)

    def zuruecklesen(self, wert):
        return self.lesen()

    def beenden(self):
        try:
            self.g.lesen(self.z)      # uebernimmt eine eigene Sendung, deren Antwort ein Abbruch verschluckt hat (evcc_geplant) -- dann loescht beenden sie
        except Exception:
            pass
        self.t_post = time.monotonic()      # WIRKUNG_ZEIT_V1: die Frist nach dem Zurueckstellen zaehlt ab dem DELETE
        r = self.g.beenden(self.z)
        if not r.get('ok'):
            raise IOError('evcc DELETE: %s' % r.get('fehler'))
        st = self.g._state()
        ext = st.get('batteryModeExternal')
        if ext not in (None, '', 'unknown'):
            raise IOError('nach DELETE steht batteryModeExternal %s' % ext)
        return 'DELETE /api/batterymode, batteryModeExternal %s' % (ext if ext is not None else 'fehlt')

    def nachher(self, sicherung, ist):
        b = []
        if ist.get('tou'):
            b.append('TOU-Liste am Gen24 nach dem Test nicht leer (%d Fenster)' % len(ist['tou']))
        return b

    def rueckweg(self, sich_pfad, sicherung):
        return 'curl -s -X DELETE %s/api/batterymode   (evcc regelt wieder selbst; der Modus verfaellt sonst nach 60 s)' % self.url


# ------------------------------------------------------------------ Vorbedingungen
def steller_pruefen(stellweg, mit_evcc):
    from basis import anlage
    try:
        s = anlage.stellweg(stellweg)
    except Exception as e:
        raise KeinTest('Steller von %s nicht lesbar (%s: %s)' % (stellweg, type(e).__name__, str(e)[:80]))
    st = s.get('steller')
    if mit_evcc:
        if stellweg != 'hausakku':
            raise KeinTest('--steller evcc nur am Hausakku')
        if st not in ('eigen', 'evcc'):
            raise KeinTest('Steller hausakku laut Standort %s -- kein Test mit evcc' % st)
        return st, ('Steller laut Standort %s; Test mit evcc als des Betreibers ausdruecklicher Akt fuer einen begrenzten Test' % st if st == 'eigen'
                    else 'Steller laut Standort evcc')
    if st != 'eigen':
        raise KeinTest('Steller %s laut Standort %s -- dieses Werkzeug testet nur den eigenen Schreibweg' % (stellweg, st))
    return st, 'Steller laut Standort eigen'


def geraet_fuer(stellweg, evcc_url):
    if evcc_url:
        return HausakkuEvcc(evcc_url)
    return {'d2': D2, 'ladeziel': Ladeziel, 'hausakku': Hausakku}[stellweg]()


def vorbedingungen(stellweg, evcc_url):
    """-> (geraet, ist, texte); wirft KeinTest mit Grund"""
    texte = [manager_pruefen(stellweg)]
    with tempfile.TemporaryDirectory(prefix='st_probe_') as d:
        tmp_o = {'fassung': FASSUNG, 'stellweg': stellweg, 'bis': (jetzt() + dt.timedelta(minutes=BIS_MIN)).isoformat(), 'pid': os.getpid()}
        with open(os.path.join(d, 'test.json'), 'w') as f:
            json.dump(tmp_o, f)
        try:
            g_, t_ = sperre_erkennt(stellweg, d)
        except KeinTest:
            raise
        except Exception as e:
            raise KeinTest('test_sperre aus %s nicht ausfuehrbar (%s)' % (MANAGER[stellweg], type(e).__name__))
        if not g_:
            raise KeinTest('die Sperre von %s erkennt die Test-Datei nicht (%s)' % (MANAGER[stellweg], t_))
    texte.append('die Sperre von %s erkennt die Test-Datei (%s)' % (MANAGER[stellweg], t_))
    st, t2 = steller_pruefen(stellweg, bool(evcc_url))
    texte.append(t2)
    try:
        g = geraet_fuer(stellweg, evcc_url)
        ist = g.lesen()
    except KeinTest:
        raise
    except Exception as e:
        raise KeinTest('Geraet nicht lesbar (%s: %s) -- tot ist nie "nichts zu sichern"' % (type(e).__name__, str(e)[:120]))
    lb = g.lesbar(ist)
    if lb:
        raise KeinTest(lb)
    texte.append('%s lesbar: %s' % (g.name, kurz(ist)))
    b = g.schutz(ist)
    if b:
        raise KeinTest('Schutzregel: ' + '; '.join(b))
    texte.append('Schutzregeln eingehalten')
    return g, ist, texte, st


def kurz(ist):
    return json.dumps({k: v for k, v in ist.items() if k not in ('evcc',) and not k.endswith('_fehler')}, default=str, sort_keys=True)[:240]


# ------------------------------------------------------------------ Bericht
class Bericht(object):
    def __init__(self, ordner, stellweg, steller):
        self.ordner = ordner
        self.stempel = jetzt().strftime('%Y%m%d_%H%M%S')
        self.basis = os.path.join(ordner, '%s_%s' % (self.stempel, stellweg))
        self.d = {'fassung': FASSUNG, 'stellweg': stellweg, 'steller': steller, 'geprueft_am': jetzt().isoformat(timespec='seconds'),
                  'schritte': [], 'kann': [], 'kann_nicht': [],
                  'zeiten': 'Frist: Zurueckstellen beginnt spaetestens Start + %.0f s, es hat hoechstens %.0f s (Zeitgrenze) -> fertig vor Start + %.0f s '
                            '< test.json bis Start + %d s' % (GESAMT_S, RUECK_S, GESAMT_S + RUECK_S, BIS_MIN * 60)}
        try:                  # NACHBESSERUNG_V1: ab hier jede Zeile auch in <basis>_ausgabe.txt
            os.makedirs(ordner, exist_ok=True)
            with open(self.basis + '_ausgabe.txt', 'w') as f_:
                f_.write('\n'.join(ZEILEN) + ('\n' if ZEILEN else ''))
            LOG[0] = self.basis + '_ausgabe.txt'
        except Exception:
            pass

    def schritt(self, nr, name, ok, t0, text):
        e = {'nr': nr, 'name': name, 'ok': ok, 'dauer_s': round(time.monotonic() - t0, 1), 'text': str(text)[:400]}
        self.d['schritte'].append(e)
        say('SCHRITT %s %s: %s (%.1f s) -- %s' % (nr, name, {True: 'ok', False: 'FEHLER', None: 'uebersprungen'}[ok], e['dauer_s'], e['text']))

    def sicherung(self, inhalt):
        os.makedirs(self.ordner, exist_ok=True)
        p = self.basis + '_sicherung.json'
        tmp = p + '.neu'
        with open(tmp, 'w') as f:
            json.dump(inhalt, f, indent=1, default=str)
        os.replace(tmp, p)
        return p

    def schreiben(self):
        os.makedirs(self.ordner, exist_ok=True)
        with open(self.basis + '_bericht.json', 'w') as f:
            json.dump(self.d, f, indent=1, default=str)
        with open(self.basis + '_bericht.txt', 'w') as f:
            f.write('\n'.join(ZEILEN) + '\n')
        return self.basis + '_bericht.json'


# ------------------------------------------------------------------ Ablauf
def plan_text(g, ist):
    n, grund = g.harmlos(ist)
    return ['0 test.json bis jetzt + %d min, warten auf ~/%s und laufende %s' % (BIS_MIN, SPERRE[g.stellweg], MANAGER[g.stellweg]),
            '1 sichern: %s' % kurz(ist),
            '2 unveraendert schreiben: %s' % (ist['wert'] if not isinstance(ist['wert'], list) else '%d Fenster' % len(ist['wert'])),
            '3 harmlos: %s' % (grund if n is not None else 'uebersprungen -- ' + grund),
            '4 zuruecklesen; %s' % g.wirkung,
            '5 zurueckstellen auf den gesicherten Stand, zuruecklesen = gesichert',
            '6 test.json weg, Bericht']


def zurueckstellen(g, sicherung, bericht, schreib_seit):
    """Schritt 5 -> (ok, text). Laeuft ohne Signale; prueft am Geraet, dass der gesicherte Stand steht."""
    _IN_RUECK[0] = True
    t0 = time.monotonic()
    try:
        frist_scharf(RUECK_S, 'Zeitgrenze Zurueckstellen %.0f s erreicht' % RUECK_S)
        if isinstance(g, HausakkuEvcc):
            text = g.beenden()
            ist = g.lesen()
            ok = g.gleich(ist, 'frei')
        else:
            if not schreib_seit[0]:
                ist = g.lesen()
                ok = g.gleich(ist, sicherung['wert'])
                text = 'nichts geschrieben -- Stand %s' % ('= gesichert' if ok else 'ANDERS als gesichert')
            else:
                text = g.schreiben(sicherung['wert'])      # Ladeziel: gen24_soc_set.py (auch 'Nichts zu tun' zieht den HA-Spiegel nach)
                ist = g.zuruecklesen(sicherung['wert'])
                ok = g.gleich(ist, sicherung['wert'])
        nb = g.nachher(sicherung, ist) if ok else []
        if nb:
            ok = False
        text = '%s; zurueckgelesen %s%s' % (text, 'gleich dem gesicherten Stand' if ok else 'ANDERS: %s' % kurz(ist), ('; ' + '; '.join(nb)) if nb else '')
    except BaseException as e:
        ok, text = False, 'Zurueckstellen gescheitert: %s: %s' % (type(e).__name__, str(e)[:200])
    finally:
        frist_aus()
    bericht.schritt(5, 'zurueckstellen', ok, t0, text)
    return ok, text


def ausfuehren(stellweg, evcc_url, ordner):
    g, ist0, texte, st = vorbedingungen(stellweg, evcc_url)
    for t in texte:
        say('VORBEDINGUNG ok: %s' % t)
    steller = 'evcc' if evcc_url else 'eigen'
    bericht = Bericht(ordner, stellweg, steller)
    bericht.d['vorbedingungen'] = texte
    sicherung, sich_pfad = None, None
    geschrieben = [False]
    rc, ergebnis = 0, 'OK'
    signale_an()
    T0[0] = time.monotonic()
    fehler = [None]
    try:
     try:
        frist_scharf(GESAMT_S, 'Gesamtfrist %.0f s erreicht -- zurueckstellen' % GESAMT_S)
        t0 = time.monotonic()
        o = test_json_schreiben(stellweg, steller)
        bericht.d['test_json'] = o
        warte = warte_manager(stellweg)
        bericht.schritt(0, 'test.json und Sperre', True, t0, 'bis %s; %s' % (o['bis'][11:16], warte))
        t0 = time.monotonic()
        ist = g.lesen()
        lb = g.lesbar(ist)
        if lb:
            raise Abbruch('Geraet nach dem Warten nicht lesbar: %s' % lb)
        b = g.schutz(ist)
        if b:
            raise Abbruch('Schutzregel nach dem Warten: %s' % '; '.join(b))
        sicherung = dict(ist, fassung=FASSUNG, gesichert_am=jetzt().isoformat(timespec='seconds'), stellweg=stellweg, steller=steller,
                         evcc=(evcc_url or None) if evcc_url else None)
        if isinstance(g, D2):
            bericht.d['stufe_w'] = g.stufe(ist)      # die Stufe des Geraets (Attribut step), None = Schritt 3 entfaellt
        sich_pfad = bericht.sicherung(sicherung)
        rw = g.rueckweg(sich_pfad, sicherung)
        bericht.d['rueckweg'] = rw
        say('RUECKWEG: %s' % rw)
        bericht.schritt(1, 'sichern', True, t0, 'Sicherung %s' % sich_pfad)
        t0 = time.monotonic()
        geschrieben[0] = True
        w = 'frei' if isinstance(g, HausakkuEvcc) else ist['wert']
        tx = g.schreiben(w, unveraendert=True)
        ist2 = g.zuruecklesen(w)
        ok2 = g.gleich(ist2, w)
        bericht.schritt(2, 'unveraendert schreiben', ok2, t0, '%s; zurueckgelesen %s' % (tx, 'gleich' if ok2 else 'ANDERS: %s' % kurz(ist2)))
        (bericht.d['kann'] if ok2 else bericht.d['kann_nicht']).append('denselben Wert senden und zuruecklesen')
        if not ok2:
            raise Abbruch('Schritt 2: zurueckgelesen ungleich')
        t0 = time.monotonic()
        n, grund = g.harmlos(ist)
        if n is None:
            bericht.schritt(3, 'harmlos setzen', None, t0, grund)
            bericht.d['kann_nicht'].append('harmlos setzen nicht geprueft: %s' % grund)
        else:
            tx = g.schreiben(n)
            bericht.schritt(3, 'harmlos setzen', True, t0, '%s; %s' % (grund, tx))
            t0 = time.monotonic()
            ist4 = g.zuruecklesen(n)
            ok4 = g.gleich(ist4, n)
            wk_ok, wk = (g.wirkungsprobe(ist) if hasattr(g, 'wirkungsprobe') else (None, g.wirkung))
            ok = ok4 and wk_ok is not False
            bericht.schritt(4, 'zuruecklesen', ok, t0, '%s; %s' % ('gleich dem gesetzten Wert' if ok4 else 'ANDERS: %s' % kurz(ist4), wk))
            (bericht.d['kann'] if ok4 else bericht.d['kann_nicht']).append('einen anderen Wert setzen und zuruecklesen')
            if wk_ok is True:
                bericht.d['kann'].append('Wirkung am Geraet im Fenster')
            elif wk_ok is None and hasattr(g, 'wirkungsprobe'):      # WIRKUNG_ZEIT_V1: nicht pruefbar steht als 'kann nicht'
                bericht.d['kann_nicht'].append('Wirkung am Geraet nicht geprueft: %s' % wk)
            if not ok4:
                rc, ergebnis = 1, 'BEFUND in Schritt 4'
            elif wk_ok is False:      # WIRKUNG_ZEIT_V1: endgueltig nach der Folge nach dem Zurueckstellen (zu spaet oder fehlt)
                rc, ergebnis = 1, 'BEFUND WIRKUNG FEHLT'
     except BaseException as e:
        fehler[0] = e
    except BaseException as e:   # ein Signal/Alarm genau im Abbruch-Zweig
        fehler[0] = fehler[0] or e
    for _i in range(5):          # ab hier nimmt nichts mehr ein Signal an: der Weg zum Zurueckstellen haengt an keiner Ausgabe
        try:
            _IN_RUECK[0] = True
            frist_aus()
            break
        except BaseException as e:
            fehler[0] = fehler[0] or e
    if fehler[0] is not None:
        e = fehler[0]
        rc, ergebnis = 1, 'ABBRUCH: %s: %s' % (type(e).__name__, str(e)[:200])
        say('ABBRUCH: %s: %s' % (type(e).__name__, str(e)[:200]))
        bericht.d['abbruch'] = ergebnis
    ok5, text5 = zurueckstellen(g, sicherung or {'wert': ist0['wert']}, bericht, geschrieben)
    if not ok5 and geschrieben[0]:
        rc, ergebnis = 2, 'ZURUECK GESCHEITERT'
        say('BEFUND: der gesicherte Stand steht nicht wieder (%s). Rueckweg von Hand: %s . test.json bleibt bis %s (der Manager bleibt still).' % (
            text5, bericht.d.get('rueckweg') or '(keine Sicherung geschrieben -- es wurde nichts gesendet)', (bericht.d.get('test_json') or {}).get('bis', '?')[11:16]))
    else:
        (bericht.d['kann'] if ok5 else bericht.d['kann_nicht']).append('zurueckstellen und zuruecklesen')
        if not ok5:
            rc, ergebnis = max(rc, 1), ergebnis if rc else 'BEFUND: Stand nach dem Test anders'
        wk = getattr(g, 'wk', None)
        if ok5 and fehler[0] is None and isinstance(wk, dict) and wk.get('ergebnis') in ('im Fenster', 'keine im Fenster'):
            rc, ergebnis = folge_nach_schritt(g, bericht, rc, ergebnis)      # WIRKUNG_ZEIT_V1
        t0 = time.monotonic()
        weg = test_json_weg(stellweg)
        bericht.schritt(6, 'test.json weg, Bericht', weg, t0, '~/treiber/%s/test.json %s' % (stellweg, 'entfernt' if weg else 'NICHT entfernbar'))
    if _SIGNALE and rc == 0:      # SIGNAL_ZWEI_V1: ein Signal waehrend des Zurueckstellens -- zu Ende gebracht, aber nie 'bestanden'
        rc, ergebnis = 1, 'ABBRUCH: Signal %s waehrend des Zurueckstellens -- das Zurueckstellen wurde zu Ende gebracht' % ','.join(str(x) for x in _SIGNALE)
        say('ABBRUCH: %s' % ergebnis[9:])
    if isinstance(getattr(g, 'wk', None), dict):
        bericht.d['wirkung'] = g.wk      # WIRKUNG_ZEIT_V1: Folge (s seit dem Setzen, W), Zeit bis unter 100 W, Folge nach dem Zurueckstellen, Zeit bis wieder da
    bericht.d['werkzeug'] = STAND
    bericht.d['ergebnis'] = 'bestanden' if rc == 0 else ergebnis      # ERGEBNIS_V1: der Vertrag mit einrichtung.py --anwenden
    bericht.d['ergebnis_zeile'], bericht.d['rc'], bericht.d['signale'] = ergebnis, rc, list(_SIGNALE)
    try:
        bp = bericht.schreiben()
        say('BERICHT: %s' % bp)
    except Exception as e:
        say('BERICHT nicht schreibbar: %s' % e)
    say('STELLWEG_TEST_V1 ERGEBNIS %s: %s (rc %d)' % (stellweg, ergebnis, rc))
    return rc


def _folge_text(folge):
    return ' . '.join('%g s %s W' % (s_, '-' if w_ is None else '%.0f' % w_) for s_, w_ in folge)[:600]


def folge_nach_schritt(g, bericht, rc, ergebnis):
    """WIRKUNG_ZEIT_V1: nach dem Zurueckstellen weiter lesen (g.folge_nach), Schritt 5b und das Ergebnis der Wirkung -> (rc, ergebnis).
    Laeuft unter test.json (der Manager bleibt still) und endet spaetestens Start + GESAMT_S + RUECK_S (< bis); Signale beenden nur das Lesen."""
    t0 = time.monotonic()
    ende = T0[0] + GESAMT_S + RUECK_S
    try:
        frist_scharf(max(0.05, ende - time.monotonic()), 'Frist der Folge nach dem Zurueckstellen erreicht')
        g.folge_nach(ende)
    except BaseException as e:      # Zeitgrenze oder Lesefehler: die Folge endet hier, das Zurueckstellen steht schon
        g.wk['nach_abbruch'] = '%s: %s' % (type(e).__name__, str(e)[:120])
    finally:
        frist_aus()
    wk = g.wk
    if wk.get('ergebnis') in ('keine im Fenster', 'offen'):
        wk['ergebnis'] = 'offen' if (wk.get('nach_abbruch') or _SIGNALE) else 'fehlt'
    say('FOLGE beim Halten (s seit dem Setzen, W): %s' % _folge_text(wk['folge']))
    say('FOLGE nach dem Zurueckstellen (s seit dem Zurueckstellen, W): %s' % _folge_text(wk.get('folge_nach') or []))
    wd = ('wieder ueber %.0f W nach %g s' % (RUHE_W, wk['wieder_s']) if wk.get('wieder_s') is not None else
          'binnen %g s nicht wieder ueber %.0f W (Hinweis: der Haushalt kann sich geaendert haben)' % (wk.get('nach_frist_s') or 0, RUHE_W))
    e_ = wk['ergebnis']
    if e_ == 'im Fenster':
        text = 'Wirkung im Fenster: unter %.0f W nach %g s (Fenster %g s); Entladung %s' % (RUHE_W, wk['unter_s'], wk['fenster_s'], wd)
        ok = True
    elif e_ == 'zu spaet':
        text = ('WIRKUNG ZU SPAET: die Entladung fiel erst nach %g s unter %.0f W (%g s nach dem Zurueckstellen) -- nach dem Fenster von %g s; %s' % (
            wk['unter_s'], RUHE_W, wk['unter_nach_s'], wk['fenster_s'], wd))
        ok = False
        rc, ergebnis = max(rc, 1), 'BEFUND ' + text
        bericht.d['kann_nicht'].append('Wirkung am Geraet im Fenster (kam erst nach %g s)' % wk['unter_s'])
    elif e_ == 'fehlt':
        text = 'WIRKUNG FEHLT: die Entladung fiel weder im Fenster (%g s) noch %g s nach dem Zurueckstellen unter %.0f W' % (
            wk['fenster_s'], wk.get('nach_frist_s') or 0, RUHE_W)
        ok = False
        rc, ergebnis = max(rc, 1), 'BEFUND ' + text
        bericht.d['kann_nicht'].append('Wirkung am Geraet (keine)')
    else:
        text = 'Folge abgebrochen (%s) -- Wirkung offen' % (wk.get('nach_abbruch') or 'Signal')
        ok = False
        rc, ergebnis = max(rc, 1), 'BEFUND WIRKUNG OFFEN: ' + text
    say('WIRKUNG: %s' % text)
    bericht.schritt('5b', 'Entladung nach dem Zurueckstellen', ok, t0, text)
    return rc, ergebnis


def nur_pruefen(stellweg, evcc_url):
    g, ist, texte, _st = vorbedingungen(stellweg, evcc_url)
    for t in texte:
        say('VORBEDINGUNG ok: %s' % t)
    for z in plan_text(g, ist):
        say('PLAN %s' % z)
    say('STELLWEG_TEST_V1 PLAN %s: Vorbedingungen erfuellt -- nichts geschrieben (mit --ausfuehren faehrt es den Ablauf)' % stellweg)
    return 0


def sicherung_lesen(pfad):
    """NACHBESSERUNG_V1: nur eine Sicherung dieses Werkzeugs -- Fassung, Stellweg (im Inhalt und im Dateinamen), Alter <= 24 h; sonst KeinTest"""
    try:
        with open(pfad) as f:
            s = json.load(f)
    except Exception as e:
        raise KeinTest('Sicherung nicht lesbar (%s)' % type(e).__name__)
    if not isinstance(s, dict) or s.get('fassung') != FASSUNG:
        raise KeinTest('keine Sicherung von %s (fassung %r)' % (FASSUNG, s.get('fassung') if isinstance(s, dict) else None))
    sw = s.get('stellweg')
    if sw not in MANAGER:
        raise KeinTest('Sicherung ohne bekannten Stellweg (%r)' % (sw,))
    if not os.path.basename(pfad).endswith('_%s_sicherung.json' % sw):
        raise KeinTest('Dateiname passt nicht zum Stellweg %s' % sw)
    if _arg('--stellweg') and _arg('--stellweg') != sw:
        raise KeinTest('--stellweg %s, die Sicherung gilt %s' % (_arg('--stellweg'), sw))
    try:
        t = dt.datetime.fromisoformat(str(s.get('gesichert_am')))
        alter_h = (jetzt() - t).total_seconds() / 3600.0
    except Exception:
        raise KeinTest('gesichert_am unlesbar (%r)' % (s.get('gesichert_am'),))
    if not -5 / 60.0 <= alter_h <= SICHERUNG_MAX_H:
        raise KeinTest('Sicherung %.1f h alt (erlaubt 0..%.0f h)' % (alter_h, SICHERUNG_MAX_H))
    if s.get('evcc'):
        raise KeinTest('am evcc ist der Rueckweg die DELETE-Zeile im Bericht (der externe Modus verfaellt nach 60 s von selbst)')
    return s


def zurueck_aus(pfad, ausfuehren_):
    """NACHBESSERUNG_V1: derselbe Rahmen wie der Test -- Vorbedingungen (Sperre, Steller, lesbar, Schutzregeln), Sicherung geprueft
    (Fassung, Alter, Werte), test.json, Manager abwarten, Signale, Frist; erst dann schreiben"""
    s = sicherung_lesen(pfad)
    sw = s['stellweg']
    g, ist, texte, _st = vorbedingungen(sw, None)
    b = g.pruefe_sicherung(s, ist)
    if b:
        raise KeinTest('Sicherung nicht angenommen: ' + '; '.join(b))
    for t in texte:
        say('VORBEDINGUNG ok: %s' % t)
    say('IST %s: %s' % (sw, kurz(ist)))
    say('GESICHERT %s: %s' % (sw, kurz(s)))
    if not ausfuehren_:
        say('STELLWEG_TEST_V1 ZURUECK %s: %s -- nichts geschrieben (mit --ausfuehren)' % (sw, 'steht schon' if g.gleich(ist, s['wert']) else 'wuerde zurueckstellen'))
        return 0
    bericht = Bericht(os.path.dirname(os.path.abspath(pfad)), sw, 'eigen')
    bericht.d['zurueck_aus'] = pfad
    signale_an()
    T0[0] = time.monotonic()
    fehler = [None]
    try:
     try:
        frist_scharf(GESAMT_S, 'Gesamtfrist %.0f s erreicht' % GESAMT_S)
        t0 = time.monotonic()
        o = test_json_schreiben(sw, 'eigen')
        bericht.d['test_json'] = o
        bericht.schritt(0, 'test.json und Sperre', True, t0, 'bis %s; %s' % (o['bis'][11:16], warte_manager(sw)))
        ist = g.lesen()
        b = g.schutz(ist) + g.pruefe_sicherung(s, ist)
        if b:
            raise Abbruch('nach dem Warten: %s' % '; '.join(b))
     except BaseException as e:
        fehler[0] = e
    except BaseException as e:
        fehler[0] = fehler[0] or e
    for _i in range(5):
        try:
            _IN_RUECK[0] = True
            frist_aus()
            break
        except BaseException as e:
            fehler[0] = fehler[0] or e
    if fehler[0] is not None:
        test_json_weg(sw)
        say('STELLWEG_TEST_V1 ZURUECK %s: ABBRUCH vor dem Schreiben (%s: %s) -- nichts geschrieben' % (sw, type(fehler[0]).__name__, str(fehler[0])[:160]))
        return 1
    ok, text = zurueckstellen(g, s, bericht, [True])
    if ok:
        test_json_weg(sw)
    sig = ok and bool(_SIGNALE)      # SIGNAL_ZWEI_V1: zu Ende gebracht, rc 1
    bericht.d['ergebnis'] = ('OK' if ok else 'GESCHEITERT') + (' (Signal %s waehrend des Zurueckstellens)' % ','.join(str(x) for x in _SIGNALE) if sig else '')
    bericht.d['werkzeug'], bericht.d['signale'] = STAND, list(_SIGNALE)
    try:
        bericht.schreiben()
    except Exception:
        pass
    say('STELLWEG_TEST_V1 ZURUECK %s: %s' % (sw, 'GESCHEITERT -- test.json bleibt bis %s' % o['bis'][11:16] if not ok else (
        'OK -- ABBRUCH: Signal %s waehrend des Zurueckstellens, zu Ende gebracht (rc 1)' % ','.join(str(x) for x in _SIGNALE) if sig else 'OK')))
    return 2 if not ok else (1 if sig else 0)


def _arg(name):
    a = sys.argv
    return a[a.index(name) + 1] if name in a and a.index(name) + 1 < len(a) else None


def selbsttest():
    """ohne Netz: Test-Datei, Bericht, Vorbedingung Manager, Ablauf an einem Geraet im Speicher (Abbruch in jedem Schritt -> zurueck)"""
    ok = [0, 0]

    def chk(n, c):
        ok[0 if c else 1] += 1
        print('  [%s] %s' % ('ok' if c else 'FEHLER', n))
    global HOME
    alt_home = HOME
    d = tempfile.mkdtemp(prefix='st_selbst_')
    try:
        HOME = d
        t = ''
        if os.path.isfile(os.path.join(alt_home, 'byd_manager.py')):
            with open(os.path.join(alt_home, 'byd_manager.py'), encoding='utf-8') as f:
                t = f.read()
        o = test_json_schreiben('hausakku', 'eigen')
        p = test_pfad('hausakku')
        j = json.load(open(p))
        chk('test.json: Fassung, Stellweg, bis = von + %d min, pid' % BIS_MIN, j['fassung'] == FASSUNG and j['stellweg'] == 'hausakku' and
            dt.datetime.fromisoformat(j['bis']) - dt.datetime.fromisoformat(j['von']) == dt.timedelta(minutes=BIS_MIN) and j['pid'] == os.getpid())
        chk('test.json weg', test_json_weg('hausakku') and not os.path.exists(p))

        class _Kaputt(object):   # NACHBESSERUNG_V1: das Terminal ist weg (EIO beim Schreiben)
            def write(self, *a):
                raise OSError(5, 'Input/output error')

            def flush(self):
                raise OSError(5, 'Input/output error')
        _so, _se = sys.stdout, sys.stderr
        LOG[0] = os.path.join(d, 'log.txt')
        sys.stdout = _Kaputt()
        try:
            say('Zeile bei totem Terminal'); say('noch eine')
            weg_ok = True
        except BaseException:
            weg_ok = False
        tot_erkannt = AUSGABE[0] is False
        sys.stdout, sys.stderr = _so, _se
        AUSGABE[0] = True
        chk('Terminal weg: say() wirft nicht, die Zeilen stehen in der Logdatei', weg_ok and tot_erkannt and
            open(LOG[0]).read() == 'Zeile bei totem Terminal\nnoch eine\n')
        LOG[0] = None
        if t and '# TEST_SPERRE_V1' in t:
            with open(os.path.join(d, 'byd_manager.py'), 'w') as f:
                f.write(t)
            chk('Manager mit TEST_SPERRE_V1 -> Vorbedingung ok', 'traegt TEST_SPERRE_V1' in manager_pruefen('hausakku'))
            os.makedirs(os.path.join(d, 'pr'))
            test_json_schreiben('hausakku', 'eigen')
            os.replace(p, os.path.join(d, 'pr', 'test.json'))
            chk('die eigene Pruefung des Managers erkennt die Datei des Werkzeugs', sperre_erkennt('hausakku', os.path.join(d, 'pr'))[0] is True)
            with open(os.path.join(d, 'byd_manager.py'), 'w') as f:
                f.write(t.replace('\nTEST_SPERRE = True', '\nTEST_SPERRE = False', 1))
            try:
                manager_pruefen('hausakku'); chk('Schalter aus -> KeinTest', False)
            except KeinTest as e:
                chk('Schalter aus -> KeinTest (%s)' % str(e)[:50], 'Schalter' in str(e))
        with open(os.path.join(d, 'byd_manager.py'), 'w') as f:
            f.write('VERSION = "v1.25"\n')
        try:
            manager_pruefen('hausakku'); chk('Manager ohne TEST_SPERRE_V1 -> KeinTest', False)
        except KeinTest as e:
            chk('Manager ohne TEST_SPERRE_V1 -> KeinTest', 'traegt TEST_SPERRE_V1 nicht' in str(e))

        class Mem(Geraet):
            name, stellweg = 'Speicher', 'd2'

            def __init__(s, fehler_bei=None):
                s.w, s.log, s.fehler_bei = 500.0, [], fehler_bei

            def lesen(s):
                return {'wert': s.w}

            def lesbar(s, ist):
                return None

            def harmlos(s, ist):
                return ist['wert'] + 10, '+10'

            def schreiben(s, w, unveraendert=False):
                s.log.append(w)
                if s.fehler_bei == len(s.log):
                    raise IOError('Attrappe wirft beim %d. Schreiben' % len(s.log))
                s.w = w
                return 'gesetzt %s' % w

            def gleich(s, ist, w):
                return ist['wert'] == w

            def zuruecklesen(s, w):
                return s.lesen()

            def rueckweg(s, a, b):
                return 'zurueck'
        global vorbedingungen, warte_manager
        vb, wm = vorbedingungen, warte_manager
        for fb, soll_rc in ((None, 0), (1, 1), (2, 1), (3, 2)):
            m = Mem(fb)
            vorbedingungen = lambda sw, e: (m, m.lesen(), ['Speicher'], 'eigen')
            warte_manager = lambda sw: 'frei'
            _IN_RUECK[0] = False
            rc = ausfuehren('d2', None, os.path.join(d, 'bericht'))
            if soll_rc < 2:
                chk('Ablauf (Fehler beim %s. Schreiben) -> rc %d, Stand zurueck 500, test.json weg (%s)' % (fb, soll_rc, m.log),
                    rc == soll_rc and m.w == 500.0 and not os.path.exists(test_pfad('d2')) and m.log[0] == 500.0)
            else:
                chk('Zurueckstellen scheitert -> rc 2, test.json bleibt (%s)' % (m.log,), rc == 2 and os.path.exists(test_pfad('d2')))
                test_json_weg('d2')
        vorbedingungen, warte_manager = vb, wm
        _IN_RUECK[0] = False
        chk('Bericht JSON und Text geschrieben', any(x.endswith('_bericht.json') for x in os.listdir(os.path.join(d, 'bericht'))))
    finally:
        HOME = alt_home
        import shutil
        shutil.rmtree(d, ignore_errors=True)
    print('STELLWEG_TEST_V1 SELBSTTEST: %d ok / %d FEHL' % tuple(ok))
    return 0 if ok[1] == 0 else 1


def main():
    if '--selbsttest' in sys.argv:
        return selbsttest()
    aus = '--ausfuehren' in sys.argv
    try:
        if _arg('--zurueck'):
            return zurueck_aus(_arg('--zurueck'), aus)
        sw = _arg('--stellweg')
        if sw not in MANAGER:
            say('Aufruf: stellweg_test.py --stellweg d2|ladeziel|hausakku [--steller evcc --evcc URL] [--ausfuehren] [--bericht ORDNER]')
            return 1
        st = _arg('--steller')
        evcc = _arg('--evcc')
        if st not in (None, 'evcc') or (st == 'evcc') != bool(evcc):
            say('STELLWEG_TEST_V1 KEIN TEST %s: --steller evcc braucht --evcc http://HOST:PORT (und umgekehrt)' % sw)
            return 1
        say('== %s (Werkzeug %s) %s Stellweg %s%s, %s' % (FASSUNG, STAND, jetzt().strftime('%d.%m. %H:%M:%S'), sw, ' ueber evcc' if evcc else '',
                                           'AUSFUEHREN' if aus else 'nur pruefen (schreibt nichts)'))
        if aus:
            return ausfuehren(sw, evcc, _arg('--bericht') or BERICHT_VORGABE)
        return nur_pruefen(sw, evcc)
    except KeinTest as e:
        say('STELLWEG_TEST_V1 KEIN TEST %s: %s' % (_arg('--stellweg') or '-', e))
        return 1


if __name__ == '__main__':
    sys.exit(main())
