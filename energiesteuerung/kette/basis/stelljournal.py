# -*- coding: ascii -*-
"""basis.stelljournal -- STELLJOURNAL_V1 (22.12.2026, Nutzer 22.12. 09:20: in der App sehen, was sie wann wie regelt).

Ein Vertrag fuer alles, was die App an einem Geraet verstellt: wann, womit, vorher, gesetzt, zurueckgelesen, warum. Wiederholungen desselben Werts
(Herzschlag) sind keine Aenderung und stehen nicht drin.
  Schreiber  basis/schreibtor.py (alles, was ueber Home Assistant und an den Wechselrichter geht), basis/treiber.py (evcc: Geraete mit gestellt()),
             werkzeug/stellweg_test_ha.py und die Tests in basis/treiber_evcc.py (Schalt-Tests, die am Schreibtor vorbei gehen).
             Je Aenderung EINE JSON-Zeile:
               {"id", "um", "sw", "weg": "ha"|"wechselrichter"|"evcc", "ziel": Entity oder Feld, "feld": was es ist, "name", "einheit",
                "vorher", "gesetzt", "ok": true|false, "fehler", "wort", "grund" (roh, aus der Absicht), "test": true|fehlt}
             und spaeter hoechstens eine Nachlese dazu: {"zu": id, "gelesen": Wert, "um"}.
  Leser      motor/motor.py: lesen() -> Zeilen mit Nachlese, vorgaenge() -> was ein Mensch als EINE Handlung sieht, mit einem Satz und der Technik.
Das Schreiben wirft nie und haelt nichts auf: ein Eintrag ist nie ein Grund, dass ein Stellbefehl scheitert. Keine Zugangsdaten, keine Adressen.
Rueckweg: sed -i 's/^STELLJOURNAL = True/STELLJOURNAL = False/' basis/stelljournal.py -- dann schreibt niemand, und der Motor nennt den Pfad nicht."""
import datetime as dt
import json
import math
import os
import re
import stat
import sys
import tempfile
import threading

STELLJOURNAL = True
FASSUNG = 'STELLJOURNAL_V1'
DATEI = 'stellt.jsonl'
DATEI_MAX = 1000000          # Bytes je Datei, dann .1 (zusammen Wochen: am Referenzstandort rund 60 Zeilen am Tag)
ZEILE_MAX = 3000
ABSICHT_MAX = 4000000
TAGE = 7
VORGAENGE_MAX = 500
JE_STELLWEG_MAX = 200        # ein staendig nachgeregeltes Geraet verdraengt die anderen nicht
PAUSE_S = 150.0              # Befehle an dasselbe Geraet mit hoechstens dieser Luecke sind eine Handlung (die Startfolge der WP wartet bis 120 s)
TEST_PAUSE_S = 300.0
D2_WORT = {'Prioritize power supply': 'liefern', 'Prioritize power storage': 'speichern'}
WAS = {'d2.modus': 'Betriebsart', 'd2.last_w': 'Abgabeleistung', 'd2.ladegrenze': 'Ladegrenze',
       'BAT_M0_SOC_MAX': 'Obere Ladegrenze', 'BAT_M0_SOC_MIN': 'Untere Ladegrenze', 'BAT_M0_SOC_MODE': 'Ladegrenzen gelten',
       'HYB_BACKUP_RESERVED': 'Reserve f\u00fcr Stromausfall', 'HYB_BACKUP_CRITICALSOC': 'Warnschwelle f\u00fcr Stromausfall',
       'HYB_EM_MODE': 'Energiemanagement', 'HYB_EM_POWER': 'Zielwert am Netzanschluss', 'HYB_EVU_CHARGEFROMGRID': 'Laden aus dem Netz',
       'timeofuse': 'Zeitfenster', 'residual': 'Reserve beim Autoladen', 'prio': 'Vorrang f\u00fcr den Hausakku', 'preisgrenze': 'Preisgrenze f\u00fcrs Autoladen', 'ladeplan': 'Ladeplan in evcc', 'modus': 'Lademodus',
       'batteriemodus': 'Akku-Betriebsart', 'start': 'Start-Knopf', 'wecken': 'Einschalten vor dem Start'}
EINHEIT = {'BAT_M0_SOC_MAX': '%', 'BAT_M0_SOC_MIN': '%', 'HYB_BACKUP_RESERVED': '%', 'HYB_BACKUP_CRITICALSOC': '%', 'HYB_EM_POWER': 'W',
           'residual': 'W', 'prio': '%', 'preisgrenze': 'ct', 'd2.last_w': 'W', 'd2.ladegrenze': '%'}
WEG = {'ha': 'Home Assistant', 'wechselrichter': 'direkt am Wechselrichter', 'evcc': 'evcc'}
FENSTER = {'DISCHARGE_MAX': 'Entladen h\u00f6chstens %s W', 'CHARGE_MAX': 'Laden h\u00f6chstens %s W', 'CHARGE_MIN': 'Laden mit mindestens %s W'}
_schloss = threading.Lock()
_nr = [0]


def jetzt():
    return dt.datetime.now(dt.timezone.utc).astimezone()


def iso(t):
    return t.replace(microsecond=0).isoformat()


def zeit(s):
    """ISO mit Zone -> datetime oder None"""
    try:
        t = dt.datetime.fromisoformat(s)
        return t if t.tzinfo is not None else None
    except (TypeError, ValueError):
        return None


def zahl(x):
    if isinstance(x, bool):
        return None
    try:
        f = float(x)
        return f if math.isfinite(f) else None
    except (TypeError, ValueError, OverflowError):
        return None


def _eins(f):
    return str([zahl(x) if zahl(x) is not None else x for x in f] if isinstance(f, list) else f)


def gleich(a, b):
    """dieselbe Stellung? Zahlen als Zahlen ('800.0' = 800), Fenster ohne Reihenfolge, sonst der Text. None (nicht gelesen) ist nie gleich."""
    if a is None or b is None:
        return False
    if isinstance(a, list) or isinstance(b, list):
        return isinstance(a, list) and isinstance(b, list) and sorted(map(_eins, a)) == sorted(map(_eins, b))
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    x, y = zahl(a), zahl(b)
    return abs(x - y) <= 1e-6 if x is not None and y is not None else str(a) == str(b)


def fenster(tou):
    """timeofuse des Wechselrichters -> [[Art, W, von, bis], ...] der aktiven Fenster; None, wenn unlesbar"""
    if not isinstance(tou, dict) or not isinstance(tou.get('timeofuse'), list):
        return None
    out = []
    for e in tou['timeofuse']:
        if not isinstance(e, dict):
            return None
        if e.get('Active') is True:
            z = e.get('TimeTable') if isinstance(e.get('TimeTable'), dict) else {}
            out.append([str(e.get('ScheduleType')), zahl(e.get('Power')), str(z.get('Start')), str(z.get('End'))])
    return out


def _datei(pfad, hoechstens):
    """JSON einer einfachen Datei; das Tor laeuft als root und liest im Kettenheim: nie ueber einen Verweis, nie an einer Pipe haengen"""
    fd = os.open(pfad, os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_NONBLOCK', 0))
    with os.fdopen(fd, 'rb') as f:
        s = os.fstat(f.fileno())
        if not stat.S_ISREG(s.st_mode) or s.st_size > hoechstens:
            raise ValueError('keine einfache Datei')
        return json.loads(f.read(hoechstens).decode('utf-8'))


def absicht_grund(pfad, sw, t=None):
    """(wort, grund) der Zeile, die der Plan fuer diesen Stellweg jetzt nennt; (None, None), wenn es keine gibt. Wirft nie."""
    try:
        d = _datei(pfad, ABSICHT_MAX)
        t = t or jetzt()
        for z in d['stellwege'][sw]['zeilen']:
            ab, bis = zeit(z.get('ab')), zeit(z.get('bis'))
            if ab is not None and ab <= t and (bis is None or t < bis):
                g, s = z.get('grund'), z.get('satz')
                if isinstance(s, str) and s:   # GEMEINSAM_TEXT_V1: der fertige Satz; beim Hausakku neben dem Grund (grund_text prueft, ob er zum Gestellten passt)
                    g = dict(g, satz=s, wort=z.get('wort')) if isinstance(g, dict) else s
                return (z.get('wort') if isinstance(z.get('wort'), str) else None), (g if isinstance(g, (str, dict)) else None)
    except Exception:   # noqa: BLE001 -- ohne Plan kein Grund, aber der Eintrag bleibt
        pass
    return None, None


class Journal(object):
    """haengt Zeilen an ordner/stellt.jsonl. absicht = Pfad der absicht.json (Grund), treiber = Ordner treiber/ (test.json -> 'test'). Wirft nie."""

    def __init__(self, ordner, absicht=None, treiber=None, uhr=None):
        self.pfad = os.path.join(ordner, DATEI)
        self.absicht, self.treiber, self.uhr = absicht, treiber, uhr or jetzt
        self.fehler = None

    def _raus(self, d):
        try:
            b = (json.dumps(d, ensure_ascii=True, sort_keys=True) + '\n').encode('ascii')
            if len(b) > ZEILE_MAX:
                d = dict(d, grund=None, fehler=None)
                b = (json.dumps(d, ensure_ascii=True, sort_keys=True) + '\n').encode('ascii')
            with _schloss:
                try:
                    if os.path.getsize(self.pfad) > DATEI_MAX:
                        os.replace(self.pfad, self.pfad + '.1')
                except OSError:
                    pass
                fd = os.open(self.pfad, os.O_RDWR | os.O_CREAT | os.O_APPEND | getattr(os, 'O_NOFOLLOW', 0), 0o644)
                try:
                    n = os.fstat(fd).st_size
                    if n and os.pread(fd, 1, n - 1) != b'\n':   # die Platte war voll: eine halbe Zeile reisst die naechste nicht mit
                        b = b'\n' + b
                    return os.write(fd, b) == len(b)
                finally:
                    os.close(fd)
        except Exception as x:   # noqa: BLE001 -- nie ein Grund, dass ein Stellbefehl scheitert
            self.fehler = type(x).__name__
            return False

    def _test(self, sw):
        try:
            bis = zeit(_datei(os.path.join(self.treiber, sw, 'test.json'), 65536).get('bis'))
            return bis is None or self.uhr() < bis
        except Exception:   # noqa: BLE001
            return False

    def eintrag(self, sw, weg, ziel, feld, vorher, gesetzt, ok=True, fehler=None, name=None, einheit=None, wort=None, grund=None, test=None):
        """-> id des Eintrags oder None (keine Aenderung, Schalter aus, nicht schreibbar)"""
        try:
            if not STELLJOURNAL:
                return None
            test = bool(test if test is not None else (self.treiber and self._test(sw)))
            if not test and gleich(vorher, gesetzt):   # ein Schalt-Test stellt absichtlich auch denselben Wert: genau das soll man sehen
                return None
            t = self.uhr()
            if wort is None and grund is None and self.absicht:
                wort, grund = absicht_grund(self.absicht, sw, t)
            with _schloss:
                _nr[0] += 1
                i = '%d-%d-%d' % (int(t.timestamp()), os.getpid(), _nr[0])
            d = {'id': i, 'um': iso(t), 'sw': sw, 'weg': weg, 'ziel': ziel, 'feld': feld, 'vorher': vorher, 'gesetzt': gesetzt, 'ok': bool(ok),
                 'wort': wort, 'grund': grund}
            for k, v in (('name', name), ('einheit', einheit), ('fehler', fehler)):
                if isinstance(v, str) and v:
                    d[k] = v[:200]
            if test:
                d['test'] = True
            return i if self._raus(d) else None
        except Exception as x:   # noqa: BLE001
            self.fehler = type(x).__name__
            return None

    def gelesen(self, i, wert):
        if i is None or wert is None or not STELLJOURNAL:
            return False
        return self._raus({'zu': i, 'gelesen': wert, 'um': iso(self.uhr())})


# ---------------- lesen (Motor) ----------------
def lesen(pfade, ab=None, fehler=None):
    """Dateien (je mit .1) -> Eintraege nach Zeit, die Nachlese steht als 'gelesen' und 'gelesen_um' darin. ab = datetime.
    fehler (Liste oder None): bekommt je Datei, die da ist, aber nicht oder nicht ganz lesbar, einen Satz (eine fehlende Datei ist keiner). Wirft nie."""
    E, N = {}, {}
    fehler = [] if fehler is None else fehler
    for p in pfade:
        for q in (p + '.1', p):
            kurz, kaputt = '/'.join(q.split(os.sep)[-2:]), 0
            try:
                fd = os.open(q, os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_NONBLOCK', 0))
                with os.fdopen(fd, 'rb') as f:
                    if not stat.S_ISREG(os.fstat(fd).st_mode):
                        raise OSError('keine einfache Datei')
                    roh = f.read(2 * DATEI_MAX + ZEILE_MAX)
            except (FileNotFoundError, NotADirectoryError):   # neben den Ordnern der Stellwege liegen auch Dateien (waechter.json, Sperren)
                continue
            except OSError as x:
                fehler.append('%s nicht lesbar (%s)' % (kurz, type(x).__name__))
                continue
            for z in roh.decode('utf-8', 'replace').splitlines():
                if not z.strip():
                    continue
                try:
                    d = json.loads(z)
                except ValueError:   # halbe Zeile
                    kaputt += 1
                    continue
                t = zeit(d.get('um')) if isinstance(d, dict) else None
                if t is None:
                    kaputt += 1
                    continue
                if isinstance(d.get('zu'), str):
                    N[d['zu']] = d
                elif isinstance(d.get('id'), str) and isinstance(d.get('sw'), str) and isinstance(d.get('ziel'), str) and (ab is None or t >= ab):
                    d['_t'] = t
                    E[d['id']] = d
            if kaputt:
                fehler.append('%s: %d Zeilen nicht lesbar' % (kurz, kaputt))
    for i, d in N.items():
        if i in E:
            E[i].update(gelesen=d.get('gelesen'), gelesen_um=d.get('um'))
    return sorted(E.values(), key=lambda d: d['_t'])


def _de(x):
    f = zahl(x)
    if f is None:
        return str(x)
    return ('%d' % f) if f == int(f) else ('%.2f' % f).rstrip('0').rstrip('.').replace('.', ',')


def wert_text(feld, w, einheit=None):
    """ein Wert, wie ein Mensch ihn liest"""
    if w is None:
        return 'nicht gelesen'
    if isinstance(w, list):
        return ', '.join('%s (%s\u2013%s)' % (FENSTER.get(f[0], '%s W') % _de(f[1]), f[2], f[3]) if isinstance(f, list) and len(f) == 4 else str(f) for f in w) or 'kein Fenster'
    if isinstance(w, bool):
        return 'an' if w else 'aus'
    if w in ('on', 'off'):
        return {'on': 'an', 'off': 'aus'}[w]
    if feld in ('modus', 'batteriemodus'):
        return {'off': 'aus', 'now': 'sofort laden', 'pv': 'nur Sonne', 'minpv': 'Sonne und Mindeststrom', 'normal': 'normal', 'hold': 'h\u00e4lt', 'holddischarge': 'h\u00e4lt',
                'charge': 'l\u00e4dt aus dem Netz', 'holdcharge': 'l\u00e4dt nicht'}.get(w, str(w))
    if w in D2_WORT:
        return D2_WORT[w]
    e = einheit or EINHEIT.get(feld)
    return _de(w) + (' ' + e if e and zahl(w) is not None else '')


def _fenster_satz(vor, neu):
    a = {f[0]: f[1] for f in neu if isinstance(f, list) and len(f) == 4}
    if not a:
        return 'darf wieder frei laden und entladen'
    s = []
    if 'DISCHARGE_MAX' in a:
        s.append('h\u00e4lt seinen Strom zur\u00fcck' if not a['DISCHARGE_MAX'] else 'gibt h\u00f6chstens %s W ab' % _de(a['DISCHARGE_MAX']))
    if 'CHARGE_MIN' in a:
        s.append('l\u00e4dt mit mindestens %s W' % _de(a['CHARGE_MIN']))
    if 'CHARGE_MAX' in a:
        s.append('l\u00e4dt h\u00f6chstens mit %s W' % _de(a['CHARGE_MAX']) if a['CHARGE_MAX'] else 'l\u00e4dt gerade nicht')
    return ' und '.join(s) or 'bekommt ein neues Zeitfenster'


def satz(L):
    """Eintraege EINER Handlung -> der Satz hinter dem Namen des Geraets"""
    F = {}
    for d in L:
        F[d.get('feld')] = d
    w = lambda k, x='gesetzt': wert_text(k, F[k].get(x), F[k].get('einheit'))
    von = lambda k: '' if F[k].get('vorher') is None else ' (vorher %s)' % w(k, 'vorher')
    if 'start' in F:   # START_KNOPF_JOURNAL_V1: der Hersteller startet das Geraet, die App drueckt nur den Knopf
        return 'gestartet'
    if 'timeofuse' in F:
        return _fenster_satz(F['timeofuse'].get('vorher'), F['timeofuse'].get('gesetzt') or [])
    if 'd2.modus' in F:
        if F['d2.modus'].get('gesetzt') == 'Prioritize power supply':
            return 'gibt %sStrom ins Haus' % (w('d2.last_w') + ' ' if 'd2.last_w' in F else '')
        return 'speichert wieder'
    for k, t in (('d2.last_w', 'gibt %s ab%s'), ('d2.ladegrenze', 'l\u00e4dt bis %s%s'), ('BAT_M0_SOC_MAX', 'l\u00e4dt bis %s%s'),
                 ('BAT_M0_SOC_MIN', 'entl\u00e4dt bis %s%s'), ('HYB_BACKUP_RESERVED', 'h\u00e4lt %s f\u00fcr einen Stromausfall zur\u00fcck%s'),
                 ('residual', 'l\u00e4sst dem Haus %s Reserve%s'), ('prio', 'l\u00e4sst dem Hausakku Vorrang bis %s%s')):
        if k in F:
            return t % (w(k), von(k))
    if 'preisgrenze' in F:   # PREISGRENZE_V1
        return 'nimmt die Preisgrenze der App f\u00fcrs Auto zur\u00fcck' if F['preisgrenze'].get('gesetzt') == 'keine' else 'l\u00e4sst das Auto laden, solange der Strom h\u00f6chstens %s kostet' % w('preisgrenze')
    if 'ladeplan' in F:   # FAHRPLAN_V1
        return 'passt den Ladeplan in evcc an die Fahrtage an'   # ob gefahren wird, steht auf der Seite, nicht im Tagebuch: das geht ins Protokoll
    if 'modus' in F and F['modus'].get('name'):   # ein Auto-Ladepunkt traegt seinen Titel
        return {'now': 'l\u00e4dt jetzt', 'pv': 'l\u00e4dt wieder nur mit Sonne', 'off': 'l\u00e4dt nicht'}.get(F['modus'].get('gesetzt'), 'auf \u201e%s\u201c gestellt' % w('modus'))
    if 'modus' in F:
        return {'off': 'ausgeschaltet', 'now': 'eingeschaltet'}.get(F['modus'].get('gesetzt'), 'auf \u201e%s\u201c gestellt' % w('modus'))
    if 'batteriemodus' in F:
        return {'normal': 'darf wieder frei laden und entladen', 'hold': 'h\u00e4lt seinen Strom zur\u00fcck', 'holddischarge': 'h\u00e4lt seinen Strom zur\u00fcck', 'charge': 'l\u00e4dt aus dem Netz',
                'holdcharge': 'l\u00e4dt gerade nicht weiter'}.get(F['batteriemodus'].get('gesetzt'), 'auf \u201e%s\u201c gestellt' % w('batteriemodus'))
    S = [d for d in L if d.get('gesetzt') in ('on', 'off') and not str(d.get('ziel')).startswith('automation.')]
    S = [d for d in S if d.get('feld') == 'kontakt'] or S   # bei der WP zaehlt der Freigabe-Kontakt, nicht die Nebenschalter ihres Profils
    if S and all(d.get('feld') == 'fremd_aus' and d['gesetzt'] == 'off' for d in S):   # ABSENDER_V1: die WP macht Platz und schaltet ein ANDERES Geraet aus, nicht sich
        N = sorted({str(d['name']) for d in S if d.get('name')})
        return 'schaltet %s aus' % (' und '.join('\u201e%s\u201c' % n for n in N) if N else 'ein anderes Ger\u00e4t')
    if S:
        an = {d['ziel']: d['gesetzt'] == 'on' for d in S}
        if len(set(an.values())) == 1:
            return ('eingeschaltet' if list(an.values())[0] else 'ausgeschaltet') if len(an) == 1 or not list(an.values())[0] else 'eingeschaltet (%d Stufen)' % len(an)
        return 'umgeschaltet: %d von %d an' % (sum(an.values()), len(an))
    d = L[-1]
    if len(set(x['ziel'] for x in L)) > 1:
        return 'neu eingestellt (%d Werte)' % len(set(x['ziel'] for x in L))
    return 'auf %s gestellt%s' % (wert_text(d.get('feld'), d.get('gesetzt'), d.get('einheit')),
                                  '' if d.get('vorher') is None else ' (vorher %s)' % wert_text(d.get('feld'), d.get('vorher'), d.get('einheit')))


SONST = 'Genauer Grund nicht bekannt'   # geraet_satz.GRUND_SONST: sein Uebersetzer hat keinen Eintrag
EIGENE_REGEL = 'Nach der eingestellten Regel, nicht nach Plan'
SOFORT_WORT = 'Sofort gestartet, ohne auf eine g\u00fcnstige Zeit zu warten'
ZWISCHEN_AUS = 'War zwischendurch aus, aber nicht durch die App'
SELBST_AUS = 'Das Ger\u00e4t schaltet sich etwa %s selbst ab, die App hat es %d-mal wieder eingeschaltet'   # SELBST_AUS_V1 (25.12.2026): Schutz im Geraet (Shelly Auto-Aus)
SELBST_AUS_S = 150.0         # so weit duerfen die Abstaende auseinanderliegen: der Treiber merkt das Aus erst mit seinem naechsten Lauf
SCHONT = ('Laden sanft: ', 'Laden spaeter: ', 'Laden zuegig: ', 'Ladeziel ')   # LADEN_SPAET_V1: so beginnen die Gruende des Verteilers (z4b_drossel)
GRUENDE = (   # Rechensprache des Planers -> Klartext; was hier nicht steht und nach Rechensprache aussieht, wird nicht gezeigt
    (re.compile(r'GRENZE \d+ W: ([\d.]+) kWh fuer spaetere Viertel \(\+([\d.]+) ct/kWh'), lambda m: '%s kWh sind f\u00fcr teurere Stunden eingeplant (%s ct mehr je kWh)' % (_de(m.group(1)), _de(m.group(2)))),
    (re.compile(r'GRENZE \d+ W: Pflicht-Lauf aus dem Netz'), lambda m: 'Die W\u00e4rmepumpe l\u00e4uft gerade aus dem Netz, der Akku wird geschont'),
    (re.compile(r'^frei: kein Defizit'), lambda m: 'Das Haus braucht den Akku gerade nicht'),
    (re.compile(r'^frei: die WP laeuft'), lambda m: 'Die W\u00e4rmepumpe l\u00e4uft und soll keinen Netzstrom ziehen'),
    (re.compile(r'^frei: das Auto laedt'), lambda m: 'Das Auto l\u00e4dt'),
    (re.compile(r'^frei: Vorrat deckt'), lambda m: 'Der Vorrat reicht'),
    (re.compile(r'^frei: Bagatelle|^frei: Vorrat reicht nicht'), lambda m: 'Aufheben lohnt sich nicht mehr'),
    (re.compile(r'^frei: der Akku gibt hier'), lambda m: 'Der Akku ist leer'),
    (re.compile(r'^Laden wartet: Platz'), lambda m: 'Der Akku h\u00e4lt Platz f\u00fcr Sonnenstrom, der sonst nichts einbringt'),
    (re.compile(r'^Laden frei: hier bringt|^Laden nach dem Wert'), lambda m: 'Der Akku l\u00e4dt jetzt, weil Einspeisen gerade wenig bringt'),
    (re.compile(r'^Laden sanft: (\d+) W'), lambda m: 'Der Akku l\u00e4dt langsam (%s kW): Die Sonne reicht noch, und so altert er weniger' % _de('%.1f' % (int(m.group(1)) / 1000.0))),   # LADEN_SPAET_V1
    (re.compile(r'^Laden spaeter: Platz'), lambda m: 'Der Akku wartet noch mit dem Laden: Die Sonne reicht sp\u00e4ter auch, und so altert er weniger'),
    (re.compile(r'^Ladeziel (\d+) % erreicht'), lambda m: 'Der Akku ist mit %s %% weit genug geladen. Morgen f\u00fcllt die Sonne ihn wieder, und so altert er weniger' % m.group(1)),   # AKKU_MITTE_V1
    (re.compile(r'^Laden zuegig:'), lambda m: 'Der Akku l\u00e4dt z\u00fcgig, die Sonne reicht sp\u00e4ter nicht sicher'),
    (re.compile(r'^Laden frei: das Auto nimmt'), lambda m: 'Der Akku l\u00e4dt, was das Auto von der Sonne \u00fcbrig l\u00e4sst'),
    (re.compile(r'^Laden frei: unter der Untergrenze'), lambda m: 'Der Akku l\u00e4dt erst einmal die Reserve wieder auf'),
    (re.compile(r'Luecke geglaettet'), lambda m: 'F\u00fcr die kurze Zeit lohnt sich das Umschalten nicht'),   # JOURNAL_GRUND_V1 (24.12.2026, eine Woche Journal gelesen)
    (re.compile(r'Aufheizen: Haus ([\d.]+) C, normal ([\d.]+) C'), lambda m: 'Aufheizen: Im Haus sind es %s \u00b0C, normal sind %s \u00b0C' % (_de(m.group(1)), _de(m.group(2)))),
    (re.compile(r'^Netz ([\d.]+) kWh zu ([\d.]+) ct'), lambda m: 'Netzstrom ist gerade g\u00fcnstig (%s ct)' % _de(m.group(2))),
    (re.compile(r'^Start (?:\w+\.? )?\d\d:\d\d, fertig bis (.*?\d\d:\d\d)(?: \(([\d.]+) EUR)?'), lambda m: 'Fertig bis %s Uhr%s' % (m.group(1), ', Strom f\u00fcr etwa %s \u20ac' % m.group(2).replace('.', ',') if m.group(2) else '')),
    (re.compile(r'^Frist: Start jetzt, fertig bis (.*?\d\d:\d\d)'), lambda m: 'Damit es bis %s Uhr fertig ist' % m.group(1)),
    (re.compile(r'^Frist: Start spaetestens (\d\d:\d\d)'), lambda m: 'Start sp\u00e4testens %s Uhr, sonst wird es nicht rechtzeitig fertig' % m.group(1)),
    (re.compile(r'^Start .*Popup'), lambda m: 'Im Ger\u00e4te-Fenster angemeldet'),
    (re.compile(r'^Plan: der \u00dcberschuss geht jetzt an die W\u00e4rmepumpe'), lambda m: 'Der Sonnenstrom geht jetzt an die W\u00e4rmepumpe'),   # JOURNAL_GRUND_V2
    (re.compile(r'^Plan: der \u00dcberschuss geht jetzt ins Auto'), lambda m: 'Der Sonnenstrom geht jetzt ins Auto'),   # HEIZSTAB_FREIGABE_V1
    (re.compile(r'^Plan: der \u00dcberschuss reicht nicht f\u00fcr alle'), lambda m: 'Der Sonnenstrom reicht nicht f\u00fcr alle, ein Ger\u00e4t mit Vorrang nimmt ihn'),
    (re.compile(r'^Plan: jetzt ist nichts f\u00fcr dieses Ger\u00e4t'), lambda m: 'F\u00fcr dieses Ger\u00e4t ist jetzt kein Sonnenstrom \u00fcbrig'),
    (re.compile(r'^Plan: (\d+) W (?:\u00fcbrig|Einspeisung jetzt) \((?:l\u00e4uft|Warmwasser laden) ab (\d+) W\)'), lambda m: ('Genug Sonnenstrom \u00fcbrig (%s W)' % m.group(1)) if int(m.group(1)) >= int(m.group(2)) else 'Zu wenig Sonnenstrom \u00fcbrig (%s W, n\u00f6tig sind %s W)' % (m.group(1), m.group(2))),
    (re.compile(r'^Plan: nimmt, was sonst eingespeist'), lambda m: 'Nimmt Sonnenstrom, der sonst ins Netz ginge'),
    (re.compile(r'^Plan knapp'), lambda m: 'Die Sonne reicht heute knapp, der Akku l\u00e4dt ungebremst'),
    (re.compile(r'^speichert: ([\d.,]+) kWh frei'), lambda m: 'Nur noch %s kWh \u00fcber der Reserve' % _de(m.group(1).replace(',', '.'))),
    (re.compile(r'^(kein PV-\u00dcberschuss \u2013 den Akku braucht das Haus)'), lambda m: 'Kein Sonnenstrom \u00fcbrig, der Akku ist zuerst dran'),
    (re.compile(r'^Plan: ([\d.,]+) kWh Einspeisung in 48 h'), lambda m: 'In den n\u00e4chsten zwei Tagen gehen %s kWh ins Netz' % _de(m.group(1).replace(',', '.'))),
    (re.compile(r'^aus: Haus ([\d.]+) C, Grenze ([\d.]+) C'), lambda m: 'Keine Extra-W\u00e4rme: Im Haus sind es %s \u00b0C, ab %s \u00b0C gibt die App keine dazu' % (_de(m.group(1)), _de(m.group(2)))),
    (re.compile(r'^an: Haus ([\d.]+) C, Grenze ([\d.]+) C'), lambda m: 'Im Haus sind es %s \u00b0C, bis %s \u00b0C darf die App Extra-W\u00e4rme geben' % (_de(m.group(1)), _de(m.group(2)))),
)
AUS_VOM_PLAN = re.compile(r'^Plan: (?:der \u00dcberschuss (?:geht|reicht)|jetzt ist nichts|\d+ W )|^ausserhalb der Zeitfenster')   # JOURNAL_GRUND_V2: 'frei' mit diesem Grund schaltet ein laufendes Geraet ab (WW_WP_V2, UEBERSCHUSS_V1): das war der Plan
SOFORT_S = 300.0             # wie gesicht.sofort_bis: "jetzt starten" setzt die Frist auf wenige Minuten nach dem Antippen
_ROH = re.compile(r'(>=|<=|[a-z]_[a-z]|\bfuer\b|\bueber|\blaedt\b|\bkeine Regel des Planers\b| x f?\d)')


def _satz_passt(wort, L):
    """GEMEINSAM_TEXT_V1: wurde gestellt, was der Satz begruendet? Leer = alles frei, CHARGE_MIN = laden (Fenster des Akkus); andere Werte prueft grund_passt."""
    if any(d.get('feld') == 'batteriemodus' and {'normal': 'frei', 'hold': 'halten', 'holddischarge': 'halten', 'charge': 'laden', 'holdcharge': 'nicht_laden'}.get(str(d.get('gesetzt')), wort) != wort for d in L):   # evcc haelt, wo der Plan laedt (Ziel erreicht)
        return False
    F = [d['gesetzt'] for d in L if isinstance(d.get('gesetzt'), list)]
    laedt = any(isinstance(f, list) and f and str(f[0]) == 'CHARGE_MIN' for x in F for f in x)
    return not F or (wort == 'laden') == laedt and (wort == 'frei' or [] not in F)


def grund_text(g, L=()):
    """Grund aus der Absicht -> Klartext oder None (lieber keiner als Rechensprache)"""
    if isinstance(g, dict):
        laden = any(isinstance(d.get('gesetzt'), list) and d['gesetzt'] and all(str(f[0]).startswith('CHARGE') for f in d['gesetzt'] if isinstance(f, list) and f) for d in L)
        laden = laden or any(d.get('feld') == 'batteriemodus' and d.get('gesetzt') == 'holdcharge' for d in L)   # NICHT_LADEN_V1: zu erklaeren ist das Laden
        frei = any(d.get('gesetzt') == [] for d in L)
        if isinstance(g.get('satz'), str) and _satz_passt(g.get('wort'), L):   # GEMEINSAM_TEXT_V1
            return g['satz']
        if not L and str(g.get('laden')).startswith(SCHONT) and str(g.get('entladen')).startswith('frei: kein Defizit'):   # LADEN_SPAET_V1: die Sonne deckt das Haus, zu erklaeren ist das Laden
            laden = True
        g = (g.get('netzladen') or g.get('laden')) if laden else g.get('entladen')
        if frei and isinstance(g, str) and g.startswith('GRENZE'):   # freigegeben, aber der Plan nennt noch das Halten: kein Grund ist besser als der falsche
            return None
    if not isinstance(g, str) or not g.strip():
        return None
    g = ' '.join(g.split())
    for r, t in GRUENDE:
        m = r.search(g)
        if m:
            return t(m)
    g = re.split(r' \u00b7 ', g)[0].strip()
    if _ROH.search(g):
        return None
    g = re.sub(r'(\d)\.(\d)', r'\1,\2', g)
    return (g[:1].upper() + g[1:])[:160] or None


def _sofort(L):
    """JOURNAL_GRUND_V2: sofort gestartet ("jetzt starten")? Dann liegt die Frist im Grund schon beim Start oder kurz danach -- kein Programm ist so kurz."""
    d = next((x for x in reversed(L) if x.get('feld') in ('start', 'kontakt') and x.get('gesetzt') in (None, 'on')), None)
    m = re.search(r'^Frist: Start jetzt, fertig bis (?:\w+\.? )?(\d\d):(\d\d)$', d['grund'].strip()) if d is not None and isinstance(d.get('grund'), str) else None
    if m is None or not isinstance(d.get('_t'), dt.datetime):
        return False
    t = d['_t']
    ab = (int(m.group(1)) * 60 + int(m.group(2)) - t.hour * 60 - t.minute) % 1440   # Ortszeit wie im Grund
    return ab * 60 <= SOFORT_S


def _nur_verlaengert(L):
    """dieselben Fenster mit neuer Uhrzeit: keine neue Entscheidung"""
    k = lambda x: sorted((str(f[0]), zahl(f[1])) for f in x if isinstance(f, list) and len(f) == 4 and zahl(f[1]) is not None)
    selbe = lambda a, b: len(a) == len(b) and all(x[0] == y[0] and (x[1] == y[1] or x[0] == 'CHARGE_MIN' and abs(x[1] - y[1]) <= 0.1 * max(abs(x[1]), abs(y[1]))) for x, y in zip(a, b))   # JOURNAL_GRUND_V1: laden aus dem Netz rechnet jedes Viertel ein paar Watt anders
    return all(d.get('feld') == 'timeofuse' and isinstance(d.get('vorher'), list) and isinstance(d.get('gesetzt'), list) and d['vorher']
               and d.get('ok') is not False and selbe(k(d['vorher']), k(d['gesetzt'])) for d in L)


def grund_passt(L):
    """nennt der Plan das, was gestellt wurde? Rueckzug, Schutzregel und Normalzustand stellen anders als die laufende Planzeile: dann kein Grund."""
    st = [i for i, d in enumerate(L) if d.get('feld') == 'start']   # JOURNAL_GRUND_V2: zweimal gestartet (von Hand, dann die App): der letzte Start zaehlt
    for i, d in enumerate(L):
        if st and d.get('feld') == 'start' and i != st[-1]:
            continue
        w, g, k = d.get('wort'), d.get('gesetzt'), d.get('feld')
        if not isinstance(w, str):
            continue
        frei = w in ('frei', 'entladen')
        if k == 'd2.modus' and g in D2_WORT and (D2_WORT[g] == 'liefern') != frei:
            return False
        if k == 'batteriemodus' and ((g == 'normal') != (w in ('frei', 'normal')) or g == 'holdcharge' and w != 'nicht_laden'):
            return False
        if (k == 'start' or k in ('kontakt', 'modus') and g in ('on', 'now')) and w in ('aus', 'gesperrt'):
            return False
        if k == 'kontakt' and g == 'off' and w == 'frei' and str(d.get('sw')).startswith('ding_') and AUS_VOM_PLAN.search(str(d.get('grund') or '')):
            continue
        if k in ('start', 'kontakt') and w == 'frei' and str(d.get('sw')).startswith('ding_'):   # frei: die eigene Regel des Geraets hat geschaltet, nicht der Plan
            return False
        if k in ('kontakt', 'modus') and g == 'off' and w in ('frei', 'gern', 'vorladen', 'an'):
            return False
    return True


def folgt_nicht(d):
    """das Geraet hat den Befehl angenommen, zeigt danach aber noch den alten Wert. Eine gerundete Zahl ist kein Fehler."""
    g = d.get('gelesen')
    if d.get('ok') is False or g is None or gleich(g, d.get('gesetzt')):
        return False
    return gleich(g, d.get('vorher')) or zahl(g) is None or zahl(d.get('gesetzt')) is None


def start_offen(d):
    """START_ZWEIFEL_V1 (30.12.2026): der Start-Knopf eines Herstellers ging hinaus, Home Assistant meldete darauf aber selbst einen Fehler. Das Geraet laeuft
    dann oft trotzdem (Miele: drei Starts, dreimal HTTP 500, dreimal gelaufen). Ob es laeuft, sagt der Treiber: ohne Lauf meldet er es nach FS_ANLAUF_S selbst."""
    return d.get('feld') == 'start' and d.get('ok') is False and bool(re.match(r'HTTP 5\d\d$|HA nicht erreichbar$', str(d.get('fehler'))))


def technik(L):
    """Eintraege -> Zeilen der Technik; derselbe Befehl noch einmal zaehlt als Versuch"""
    out = []
    for d in L:
        a = out[-1] if out else None
        a = next((x for x in reversed(out) if x['ziel'] == d['ziel']), None)
        w = lambda x: wert_text(d.get('feld'), x, d.get('einheit'))
        if d.get('feld') == 'start':   # START_KNOPF_JOURNAL_V1: kein Wert davor, nichts nachzulesen
            out.append({'um': d['um'], 'weg': WEG.get(d.get('weg'), str(d.get('weg'))), 'ziel': d['ziel'], 'was': WAS['start'], 'vorher': '\u2013', 'gesetzt': 'gedr\u00fcckt', 'gelesen': None,
                        'bestaetigt': None, 'versuche': 1, 'ok': None if start_offen(d) else d.get('ok') is not False, 'fehler': d.get('fehler'), 'folgt': True, '_g': None, '_v': None})
            continue
        if a is not None and a['_g'] == d.get('gesetzt') and (a['_v'] == d.get('vorher') or not a['ok']):
            a['versuche'] += 1
            a.update(ok=d.get('ok') is not False, fehler=d.get('fehler'), folgt=True)
        else:
            out.append({'um': d['um'], 'weg': WEG.get(d.get('weg'), str(d.get('weg'))), 'ziel': d['ziel'], 'was': WAS.get(d.get('feld')) or d.get('name') or None,
                        'vorher': w(d.get('vorher')), 'gesetzt': w(d.get('gesetzt')), 'gelesen': None, 'bestaetigt': None, 'versuche': 1,
                        'ok': d.get('ok') is not False, 'fehler': d.get('fehler'), 'folgt': True, '_g': d.get('gesetzt'), '_v': d.get('vorher')})
            a = out[-1]
        if d.get('gelesen') is not None:
            a.update(gelesen=w(d['gelesen']), bestaetigt=gleich(d['gelesen'], d.get('gesetzt')), folgt=not folgt_nicht(d))
    for a in out:
        a.pop('_g')
        a.pop('_v')
    return out


def _schritt(t):
    return next((s.get('text') for s in t.get('schritte') or [] if isinstance(s, dict) and s.get('stand') == 'laeuft'), None) if t.get('phase') == 'laeuft' else None


def test_text(L):
    """was ein Schalt-Test gestellt hat, in einem Satz (die Einzelheiten stehen in der Technik)"""
    Z = {}
    for d in L:
        Z.setdefault(d['ziel'], []).append(d)
    S, W, gl = 0, [], 0
    for z in Z.values():
        a = z[0].get('vorher')
        neu = next((d for d in z if not gleich(a, d.get('gesetzt'))), None)
        if neu is None:
            gl += 1
        elif neu.get('gesetzt') in ('on', 'off'):
            S += 1
        else:
            w = lambda x: wert_text(neu.get('feld'), x, neu.get('einheit'))
            W.append('kurz %sauf %s gestellt' % ('' if a is None else 'von %s ' % w(a), w(neu.get('gesetzt'))))
    t = (['einmal kurz umgeschaltet' if S == 1 else '%d Schalter nacheinander kurz umgeschaltet' % S] if S else []) + (W if len(W) <= 1 else ['%d Werte kurz verstellt' % len(W)])
    if t:
        s = ', '.join(t) + (' und zur\u00fcck' if all(z[-1].get('ok') is not False and gleich(z[0].get('vorher'), z[-1].get('gesetzt')) for z in Z.values()) else '')
    else:
        s = 'denselben Wert noch einmal gestellt' if gl == 1 else 'dieselben %d Werte noch einmal gestellt' % gl
    return s[:1].upper() + s[1:]


def _selbst_aus(R):
    """SELBST_AUS_V1: R = [(Vorgang, Gruppe)] in der Reihenfolge der Zeit. Ging ein Geraet mehrmals nacheinander in gleichen Abstaenden zwischendurch aus, war es seine eigene
    Abschaltung: eine Zeile mit Zeit und Anzahl statt einer je Stunde. -> die Vorgaenge"""
    out, je = [], {}
    for v, g in R:
        je.setdefault(v['sw'], []).append((v, g))
    for sw, P in je.items():
        i = 0
        while i < len(P):
            j = i
            if i and P[i][0]['grund'] == ZWISCHEN_AUS and P[i - 1][1]['L'][-1].get('gesetzt') == 'on':
                ab = lambda n: (P[n][1]['L'][0]['_t'] - P[n - 1][1]['L'][0]['_t']).total_seconds()   # noqa: E731
                while ab(i) >= 2 * SELBST_AUS_S and j + 1 < len(P) and P[j + 1][0]['grund'] == ZWISCHEN_AUS and max(abs(ab(j + 1) - ab(n)) for n in range(i, j + 1)) <= SELBST_AUS_S:
                    j += 1
            v = P[i][0]
            if j > i:
                m = round((sum(ab(n) for n in range(i, j + 1)) / (j - i + 1) / 60.0 - 0.5) / 5.0) * 5
                E = [d for _v, g in P[i:j + 1] for d in g['L']]
                v = dict(P[j][0], id=v['id'], ab=v['um'], grund=SELBST_AUS % ('jede Stunde' if m == 60 else 'alle %d Minuten' % m, j - i + 1), technik=technik(E),
                         ok=all(x[0]['ok'] for x in P[i:j + 1]), folgt=P[j][0]['folgt'])
            out.append(v)
            i = j + 1
    return out


def vorgaenge(E, namen=None, tests=None, hoechstens=VORGAENGE_MAX, klartext=None, ab=None):
    """Eintraege -> Handlungen, die neueste zuerst: {um, sw, name, art: 'regelung'|'test', satz, grund, ok, ergebnis, technik}. tests = schalt_tests()
    des Motors; klartext(sw, grund) -> Text|None: der Uebersetzer der Geraete, zuerst gefragt. Der juengste Test je Stellweg traegt sein Ergebnis; ein Test ohne Eintraege (vor dem Journal) steht trotzdem da, wenn er nicht aelter als ab ist."""
    namen, tests = namen or {}, tests or {}
    offen, fertig = {}, []

    def selber_test(sw, a, b):   # ein langer Test mit einer Pause darin bleibt einer
        t = tests.get(sw) if isinstance(tests.get(sw), dict) else {}
        s, e = zeit(t.get('start')), zeit(t.get('stand'))
        return s is not None and s - dt.timedelta(seconds=5) <= a and (t.get('phase') == 'laeuft' or (e is not None and b <= e + dt.timedelta(seconds=5)))
    for d in E:
        te = d.get('test') is True
        g = offen.get(d['sw'])
        neu = (g is None or g['test'] != te or (d['_t'] - g['L'][-1]['_t']).total_seconds() > (TEST_PAUSE_S if te else PAUSE_S))
        if neu and te and g is not None and g['test'] and selber_test(d['sw'], g['L'][0]['_t'], d['_t']):
            neu = False
        if not neu and not te:   # dasselbe Ziel bekommt einen anderen Wert: eine neue Entscheidung
            a = next((x for x in reversed(g['L']) if x['ziel'] == d['ziel']), None)
            neu = a is not None and not gleich(a.get('gesetzt'), d.get('gesetzt'))
        if neu:
            g = {'test': te, 'L': []}
            offen[d['sw']] = g
            fertig.append((d['sw'], g))
        g['L'].append(d)
    roh, mit, stand = [], set(), {}
    for sw, g in fertig:
        L = g['L']
        if not g['test'] and _nur_verlaengert(L):
            continue
        v = {'id': L[0]['id'], 'um': L[0]['um'], 'sw': sw, 'name': namen.get(sw, sw), 'art': 'test' if g['test'] else 'regelung', 'grund': None, 'ergebnis': None,
             'technik': technik(L)}
        lief = any(x.get('feld') == 'start' and (x.get('ok') is not False or start_offen(x)) for x in L)   # JOURNAL_GRUND_V1: das Einschalten davor meldete einen Fehler, der Start kam danach trotzdem an (24.12.2026, erster Nachtlauf)
        v['ok'] = all(x['ok'] is not False for x in v['technik'] if not (lief and x['was'] == WAS['wecken']))
        v['folgt'] = all(x['folgt'] for x in v['technik'])
        if g['test']:
            v['grund'] = test_text(L)
            t = tests.get(sw) if isinstance(tests.get(sw), dict) else {}
            a, b = zeit(t.get('start')), zeit(t.get('stand'))
            if t.get('phase') in ('laeuft', 'bestanden', 'fehl') and a is not None and a - dt.timedelta(seconds=5) <= L[0]['_t'] and (b is None or t['phase'] == 'laeuft' or L[0]['_t'] <= b + dt.timedelta(seconds=5)):
                v.update(ergebnis=t['phase'], bis=t.get('stand'), schritt=_schritt(t), grund=t.get('grund') if t['phase'] == 'fehl' and t.get('grund') else v['grund'], um=t['start'])
                if t['phase'] == 'bestanden' and t.get('offen'):   # WIRKUNG_OFFEN_V1
                    v['grund'] = '. '.join(x for x in (v['grund'], t['offen']) if x)
                mit.add(sw)
            v['satz'] = 'Schalt-Test'
        else:
            g_ = next((x.get('grund') for x in reversed(L) if x.get('grund')), None)
            kt = klartext(sw, g_) if klartext is not None and isinstance(g_, str) else None
            if isinstance(kt, str) and SONST in kt:   # der Uebersetzer der Geraete kennt den Satz des Planers nicht
                kt = None
            v.update(satz=satz(L), grund=SOFORT_WORT if _sofort(L) else None if not grund_passt(L) else kt if isinstance(kt, str) and kt and kt != g_ else grund_text(g_, L))
            if v['grund'] is None and L[-1].get('wort') == 'frei' and L[-1].get('feld') == 'kontakt' and sw.startswith('ding_'):   # der Plan laesst dem Geraet seine eigene Regel
                a = stand.get(L[-1]['ziel'])
                v['grund'] = ZWISCHEN_AUS if a == 'on' and L[-1].get('gesetzt') == 'on' and L[-1].get('vorher') == 'off' else EIGENE_REGEL
            for x in L:
                if x.get('ok') is not False:
                    stand[x['ziel']] = x.get('gesetzt')
            if all(x.get('feld') == 'modus' and x.get('name') for x in L):
                v['name'] = ' und '.join(sorted(set(x['name'] for x in L)))
        roh.append((v, g))
    out = _selbst_aus(roh)
    for sw, t in tests.items():
        if sw not in mit and isinstance(t, dict) and t.get('phase') in ('laeuft', 'bestanden', 'fehl') and zeit(t.get('start')) is not None and not t.get('kein_test') and (ab is None or zeit(t['start']) >= ab):
            out.append({'id': 'test-%s' % sw, 'um': t['start'], 'sw': sw, 'name': t.get('name') or namen.get(sw, sw), 'art': 'test', 'satz': 'Schalt-Test', 'ok': t['phase'] != 'fehl', 'folgt': True,
                        'grund': t.get('grund') if t['phase'] == 'fehl' else t.get('offen') if t['phase'] == 'bestanden' else None, 'ergebnis': t['phase'], 'bis': t.get('stand'), 'schritt': _schritt(t), 'technik': []})
    out.sort(key=lambda v: zeit(v['um']), reverse=True)
    je, aus = {}, []
    for v in out:   # der juengste Test je Geraet faellt nie heraus: sein Ergebnis steht oben auf der Seite
        k = (v['sw'], v['art'])
        je[k] = je.get(k, 0) + 1
        if (len(aus) < hoechstens and je[k] <= JE_STELLWEG_MAX) or (v['art'] == 'test' and je[k] == 1):
            aus.append(v)
    return aus


# ---------------- Selbsttest ----------------
def selbsttest():
    import shutil
    f = []

    def ck(b, t):
        f.append(bool(b))
        print('  %s %s' % ('ok  ' if b else 'FEHL', t))
    td = tempfile.mkdtemp(prefix='stelljournal_')
    try:
        t0 = dt.datetime(2026, 12, 22, 5, 1, 10).astimezone()
        uhr = [t0]
        ab = os.path.join(td, 'absicht.json')
        z = lambda a, b, w, g: {'ab': a.isoformat(), 'bis': b.isoformat() if b else None, 'wort': w, 'grund': g}
        s = dt.timedelta(seconds=1)
        json.dump({'stellwege': {'d2': {'zeilen': [z(t0 - 9000 * s, t0 - 600 * s, 'halten', 'alt'), z(t0 - 600 * s, t0 + 300 * s, 'entladen', 'liefert ins Haus: h\u00f6chster Preis (35.1 ct) \u00b7 ~400 W')]},
                                'hausakku': {'zeilen': [z(t0 - 600 * s, None, 'halten', {'entladen': 'GRENZE 0 W: 0.54 kWh fuer spaetere Viertel (+3.2 ct/kWh, 0.02 EUR)', 'laden': 'Plan knapp (x)'})]}}}, open(ab, 'w'))
        J = Journal(td, absicht=ab, treiber=os.path.join(td, 'treiber'), uhr=lambda: uhr[0])
        S, L = 'Prioritize power storage', 'Prioritize power supply'
        ck(J.eintrag('d2', 'ha', 'number.w', 'd2.last_w', '800.0', 800) is None and not os.path.exists(J.pfad), 'derselbe Wert noch einmal: kein Eintrag')
        i1 = J.eintrag('d2', 'ha', 'number.w', 'd2.last_w', '800.0', 400, name='Leistung', einheit='W')
        uhr[0] = t0 + 3 * s
        J.eintrag('d2', 'ha', 'select.m', 'd2.modus', S, L)
        uhr[0] = t0 + 9 * s
        i2 = J.eintrag('d2', 'ha', 'select.m', 'd2.modus', S, L)
        J.gelesen(i1, '400.0')
        J.gelesen(i2, L)
        uhr[0] = t0 + 60 * s
        J.eintrag('hausakku', 'wechselrichter', 'timeofuse', 'timeofuse', [], [['DISCHARGE_MAX', 0, '05:02', '07:02']])
        E = lesen([J.pfad])
        ck(len(E) == 4 and E[0]['gelesen'] == '400.0' and E[0]['wort'] == 'entladen', 'vier Aenderungen, Nachlese und Wort dabei')
        V = vorgaenge(E, {'d2': 'Zusatzakku', 'hausakku': 'Hausakku'})
        ck([(v['name'], v['satz'], v['grund']) for v in V] == [('Hausakku', 'h\u00e4lt seinen Strom zur\u00fcck', '0,54 kWh sind f\u00fcr teurere Stunden eingeplant (3,2 ct mehr je kWh)'),
                                                              ('Zusatzakku', 'gibt 400 W Strom ins Haus', 'Liefert ins Haus: h\u00f6chster Preis (35,1 ct)')], 'S\u00e4tze und Gr\u00fcnde (%s)' % V)
        T = V[1]['technik']
        ck([(x['was'], x['vorher'], x['gesetzt'], x['gelesen'], x['bestaetigt'], x['versuche']) for x in T]
           == [('Abgabeleistung', '800 W', '400 W', '400 W', True, 1), ('Betriebsart', 'speichern', 'liefern', 'liefern', True, 2)], 'Technik: vorher, gesetzt, gelesen, Versuche (%s)' % T)
        uhr[0] = t0 + 100 * s
        J.eintrag('d2', 'ha', 'select.m', 'd2.modus', L, S)
        ck([v['satz'] for v in vorgaenge(lesen([J.pfad])) if v['sw'] == 'd2'] == ['speichert wieder', 'gibt 400 W Strom ins Haus'], 'gleich danach zur\u00fcck: zwei Handlungen')
        uhr[0] = t0 + 700 * s
        J.eintrag('hausakku', 'wechselrichter', 'timeofuse', 'timeofuse', [['DISCHARGE_MAX', 0.0, '05:02', '07:02']], [['DISCHARGE_MAX', 0, '05:12', '07:12']])
        ck(len([v for v in vorgaenge(lesen([J.pfad])) if v['sw'] == 'hausakku']) == 1, 'ein Fenster nur verl\u00e4ngert: keine neue Handlung')
        uhr[0] = t0 + 1300 * s
        J.eintrag('hausakku', 'wechselrichter', 'timeofuse', 'timeofuse', [['DISCHARGE_MAX', 0, '05:12', '07:12']], [])
        v = vorgaenge(lesen([J.pfad]))[0]
        ck(v['satz'] == 'darf wieder frei laden und entladen' and v['grund'] is None and v['technik'][0]['gesetzt'] == 'kein Fenster' and '05:12\u201307:12' in v['technik'][0]['vorher'], 'Fenster weg (%s)' % v)
        # Test
        os.makedirs(os.path.join(td, 'treiber', 'd2'))
        json.dump({'bis': (t0 + 5000 * s).isoformat()}, open(os.path.join(td, 'treiber', 'd2', 'test.json'), 'w'))
        for k, (a, b) in enumerate(((800, 700), (700, 800))):
            uhr[0] = t0 + (4000 + 5 * k) * s
            J.eintrag('d2', 'ha', 'number.w', 'd2.last_w', a, b)
        ck(J.eintrag('d2', 'ha', 'number.w', 'd2.last_w', 800, 800) is not None, 'im Schalt-Test steht auch derselbe Wert da')
        te = {'d2': {'phase': 'bestanden', 'start': (t0 + 3998 * s).isoformat(), 'stand': (t0 + 4011 * s).isoformat(), 'name': 'Zusatzakku'},
              'bad': {'phase': 'fehl', 'start': (t0 + 4500 * s).isoformat(), 'stand': None, 'name': 'Bad', 'grund': 'x'}, 'nie': {'phase': 'keiner', 'start': None}}
        V = vorgaenge(lesen([J.pfad]), None, te)
        ck([(v['sw'], v['art'], v['ergebnis'], len(v['technik'])) for v in V[:2]] == [('bad', 'test', 'fehl', 0), ('d2', 'test', 'bestanden', 3)], 'ein Test ist ein Vorgang mit Ergebnis (%s)' % V[:2])
        ck(V[1]['grund'] == 'Kurz von 800 W auf 700 W gestellt und zur\u00fcck' and V[1]['bis'] == te['d2']['stand'] and test_text([dict(ziel='a', vorher='off', gesetzt=x) for x in ('on', 'off')]
           + [dict(ziel='b', vorher='off', gesetzt=x) for x in ('on', 'off')]) == '2 Schalter nacheinander kurz umgeschaltet und zur\u00fcck' and test_text([dict(ziel='a', vorher=5, gesetzt=5.0)]) == 'Denselben Wert noch einmal gestellt', 'was ein Test gestellt hat, in einem Satz (%s)' % V[1]['grund'])
        ck(sum(v['art'] == 'test' for v in V) == 2, 'jeder Test steht genau einmal da')
        VO = vorgaenge(lesen([J.pfad]), None, dict(dict((k, dict(v, offen='Nur gesendet.')) for k, v in te.items()), ohne=dict(te['bad'], phase='bestanden', offen='Nur gesendet.')))
        ck(sorted((v['sw'], v['grund']) for v in VO if v['art'] == 'test') == [('bad', 'x'), ('d2', V[1]['grund'] + '. Nur gesendet.'), ('ohne', 'Nur gesendet.')],
           'WIRKUNG_OFFEN_V1: der bestandene Test sagt, was er nicht geprueft hat')
        uhr[0] = t0 + 6000 * s
        J.eintrag('d2', 'ha', 'number.w', 'd2.last_w', 800, 600)
        ck(vorgaenge(lesen([J.pfad]))[0]['art'] == 'regelung', 'abgelaufene test.json: kein Test')
        # Geraete
        K = lambda ziel, g, **k: dict({'id': ziel + str(g), 'um': t0.isoformat(), '_t': t0, 'sw': 'x', 'weg': 'ha', 'ziel': ziel, 'feld': 'kontakt', 'vorher': None, 'gesetzt': g}, **k)
        ck([satz(x) for x in ([K('switch.a', 'on')], [K('switch.a', 'off'), K('switch.b', 'off')], [K('switch.a', 'on'), K('switch.b', 'on')], [K('switch.a', 'on'), K('switch.b', 'off')],
                              [K('number.k', 20, vorher='30.0', einheit='%')], [K('switch.a', 'on'), K('number.k', 3)], [K('number.k', 3), K('number.l', 3)])]
           == ['eingeschaltet', 'ausgeschaltet', 'eingeschaltet (2 Stufen)', 'umgeschaltet: 1 von 2 an', 'auf 20 % gestellt (vorher 30 %)', 'eingeschaltet', 'neu eingestellt (2 Werte)'], 'S\u00e4tze der Ger\u00e4te')
        ck([satz([K('BAT', 100, feld='BAT_M0_SOC_MAX', vorher=70)]), satz([K('r', 500, feld='residual', vorher=0)]), satz([K('m', 'now', feld='modus', vorher='off')]), satz([K('b', 'hold', feld='batteriemodus')]), satz([K('b', 'holddischarge', feld='batteriemodus')]), satz([K('b', 'holdcharge', feld='batteriemodus')]), wert_text('batteriemodus', 'holdcharge')]
           == ['l\u00e4dt bis 100 % (vorher 70 %)', 'l\u00e4sst dem Haus 500 W Reserve (vorher 0 W)', 'eingeschaltet', 'h\u00e4lt seinen Strom zur\u00fcck', 'h\u00e4lt seinen Strom zur\u00fcck', 'l\u00e4dt gerade nicht weiter', 'l\u00e4dt nicht'], 'S\u00e4tze Wechselrichter und evcc')
        ck(grund_text('Rest 13.9 kWh x f1.39 >= 3.0') is None and grund_text('frei: kein Defizit in diesem Viertel') == 'Das Haus braucht den Akku gerade nicht' and grund_text(None) is None
           and grund_text('kein PV-\u00dcberschuss \u2013 den Akku braucht das Haus') == 'Kein Sonnenstrom \u00fcbrig, der Akku ist zuerst dran'
           and grund_text('speichert: 0,02 kWh frei, bis zum Netz-Viertel bleibt keine volle Leistungsstufe') == 'Nur noch 0,02 kWh \u00fcber der Reserve', 'Rechensprache wird nie gezeigt')
        ck(grund_text('aus: Haus 23.2 C, Grenze 23.0 C') == 'Keine Extra-W\u00e4rme: Im Haus sind es 23,2 \u00b0C, ab 23 \u00b0C gibt die App keine dazu'
           and grund_text('an: Haus 21.8 C, Grenze 23.0 C') == 'Im Haus sind es 21,8 \u00b0C, bis 23 \u00b0C darf die App Extra-W\u00e4rme geben', 'Raumgrenze: aus und an sagen Verschiedenes')
        v = vorgaenge([K('switch.a', 'on'), K('switch.z', 'off', feld='profil')], klartext=lambda s_, g_: 'nie')[0]
        ck(v['satz'] == 'eingeschaltet' and v['grund'] is None and vorgaenge([K('switch.a', 'on', grund='an: x')], klartext=lambda s_, g_: 'Klar')[0]['grund'] == 'Klar'
           and vorgaenge([K('Ladepunkt 1', 'now', feld='modus', name='Kona')])[0]['name'] == 'Kona', 'Freigabe-Kontakt z\u00e4hlt, \u00dcbersetzer der Ger\u00e4te, Name des Autos')
        ck(vorgaenge([K('switch.a', 'on', ok=False, fehler='HTTP 500')])[0]['ok'] is False, 'ein gescheiterter Befehl ist zu sehen')
        ck([vorgaenge([K('a', g, vorher=a_, gelesen=x)])[0]['folgt'] for g, a_, x in (('on', 'off', 'off'), ('on', 'off', 'on'), ('on', 'off', None), (47.3, 40, '47.5'), (47.3, 40, '40.0'), (0, 5, 'aus'))]
           == [False, True, True, True, False, False], 'angenommen, aber das Ger\u00e4t folgt nicht; gerundet ist kein Fehler')
        P = lambda k, g, w: vorgaenge([K('a', g, feld=k, wort=w, grund='Weil es passt')])[0]['grund']
        ck([P(*x) for x in (('d2.modus', S, 'entladen'), ('d2.modus', L, 'entladen'), ('d2.modus', S, 'halten'), ('batteriemodus', 'normal', 'halten'), ('batteriemodus', 'hold', 'halten'), ('batteriemodus', 'holddischarge', 'halten'), ('batteriemodus', 'holdcharge', 'nicht_laden'), ('batteriemodus', 'holdcharge', 'halten'),
                            ('kontakt', 'off', 'gern'), ('kontakt', 'on', 'gern'), ('kontakt', 'on', 'aus'), ('kontakt', 'off', 'gesperrt'), ('kontakt', 'off', None))]
           == [None, 'Weil es passt', 'Weil es passt', None, 'Weil es passt', 'Weil es passt', 'Weil es passt', None, None, 'Weil es passt', None, 'Weil es passt', 'Weil es passt'], 'der Grund des Plans steht nur da, wo der Plan das auch wollte')
        g_ = {'laden': 'Weil die Sonne reicht', 'entladen': 'Weil es passt'}
        ck([grund_text(g_, [K('b', x, feld='batteriemodus')]) for x in ('holdcharge', 'hold')] == ['Weil die Sonne reicht', 'Weil es passt'], 'NICHT_LADEN_V1: bei gesperrtem Laden steht der Grund fuers Laden da')
        ck(test_text([dict(ziel='a', vorher='off', gesetzt='on'), dict(ziel='a', vorher='on', gesetzt='off', ok=False)]) == 'Einmal kurz umgeschaltet', 'zur\u00fcck nur, wenn es geklappt hat')
        V = vorgaenge([dict(K('button.a_starten', None, _t=t0 + i_ * s, um=(t0 + i_ * s).isoformat(), feld='start', wort='gern', ok=i_ < 90), id='s%d' % i_) for i_ in (1, 90)])
        ck([(v['satz'], v['ok'], v['folgt'], [(x['was'], x['vorher'], x['gesetzt'], x['gelesen']) for x in v['technik']]) for v in V]
           == [('gestartet', o_, True, [('Start-Knopf', '\u2013', 'gedr\u00fcckt', None)]) for o_ in (False, True)], 'START_KNOPF_JOURNAL_V1: ein Druck ist ein Start, jeder steht einzeln da, nie \u201efolgt nicht\u201c (%s)' % V)
        Z_ = [vorgaenge([dict(K('button.a_starten', None, feld=f_, wort='gern', ok=False, fehler=e_), id='z')])[0] for f_, e_ in (('start', 'HTTP 500'), ('start', 'HTTP 504'), ('start', 'HA nicht erreichbar'), ('start', 'HTTP 403'), ('start', 'HTTP 404'), ('kontakt', 'HTTP 500'))]
        ck([(z_['ok'], z_['technik'][0]['ok']) for z_ in Z_] == [(True, None)] * 3 + [(False, False)] * 3, 'START_ZWEIFEL_V1: ein Fehler von Home Assistant nach dem Start-Knopf heisst nicht, dass das Geraet ihn nicht annahm; abgewiesen (4xx) und jeder andere Befehl schon (%s)' % [(z_['ok'], z_['technik'][0]['ok']) for z_ in Z_])
        G_ = lambda ok_, g_='Start 02:45, fertig bis 06:00 (0.15 EUR)': vorgaenge([dict(K('switch.strom', 'on', feld='wecken', wort='gern', grund=g_, ok=False, fehler='HTTP 500'), id='w'),
                                   dict(K('geraet:a', None, feld='start', wort='gern', grund=g_, ok=ok_, _t=t0 + 53 * s, um=(t0 + 53 * s).isoformat()), id='s')], klartext=lambda s_, x_: SONST)
        ck([(len(v_), v_[0]['satz'], v_[0]['ok'], v_[0]['grund']) for v_ in (G_(True), G_(False))] == [(1, 'gestartet', o_, 'Fertig bis 06:00 Uhr, Strom f\u00fcr etwa 0,15 \u20ac') for o_ in (True, False)],
           'JOURNAL_GRUND_V1: das Einschalten davor meldete HTTP 500, der Start kam an: kein \u201enicht angenommen\u201c; scheitert der Start selbst, steht es da')
        ck([grund_text(x_) for x_ in ('an +60 bis Haus 21.4 C . Aufheizen: Haus 20.6 C, normal 21.4 C', {'entladen': 'GRENZE 0 W: Luecke geglaettet (Gewinn 0.2 ct <= 4 ct Wechsel)'}, 'Frist: Start jetzt, fertig bis 17:11', 'Frist: Start spaetestens 04:39',
                                      'Start 03:00, fertig bis 06:00 (0.15 EUR, wenig Netzstrom)')]
           == ['Aufheizen: Im Haus sind es 20,6 \u00b0C, normal sind 21,4 \u00b0C', 'F\u00fcr die kurze Zeit lohnt sich das Umschalten nicht', 'Damit es bis 17:11 Uhr fertig ist',
               'Start sp\u00e4testens 04:39 Uhr, sonst wird es nicht rechtzeitig fertig', 'Fertig bis 06:00 Uhr, Strom f\u00fcr etwa 0,15 \u20ac'], 'JOURNAL_GRUND_V1: Gr\u00fcnde aus dem echten Journal')
        R_ = lambda sw_, *F: [(v_['satz'], v_['grund']) for v_ in vorgaenge([dict(K('switch.l', g_, vorher='off' if g_ == 'on' else 'on', wort='frei', grund='Plan: 0 kWh Einspeisung in 48 h (gern ab 5 kWh)', _t=t0 + i_ * 3600 * s, um=(t0 + i_ * 3600 * s).isoformat()), sw=sw_, id='r%d' % i_)
                                                              for i_, g_ in enumerate(F)], klartext=lambda s_, x_: SONST)][::-1]
        ck(R_('ding_l', 'on', 'on', 'off', 'on') == [('eingeschaltet', EIGENE_REGEL), ('eingeschaltet', ZWISCHEN_AUS), ('ausgeschaltet', EIGENE_REGEL), ('eingeschaltet', EIGENE_REGEL)] and R_('sg_ready', 'on')[0][1] not in (EIGENE_REGEL, None),
           'JOURNAL_GRUND_V1: die eigene Regel des Ger\u00e4ts nennt nie den Plan als Grund; ging es zwischendurch von allein aus, steht das da')
        # SELBST_AUS_V1: eine echte Nacht: jede Stunde aus, eine Minute spaeter wieder an
        N_ = lambda *M: [(v_['satz'], v_['grund'], v_['um'][11:16]) for v_ in vorgaenge([dict(K('switch.l', g_, vorher='off' if g_ == 'on' else 'on', wort='frei', grund='gesperrt: x', _t=t0 + m_ * 60 * s, um=(t0 + m_ * 60 * s).isoformat()), id='n%d' % m_, sw='ding_l')
                                                                                  for m_, g_ in M], klartext=lambda s_, x_: SONST)][::-1]
        ck(N_((0, 'on'), (61, 'on'), (122, 'on'), (182, 'on'), (243, 'on'), (271, 'off')) == [('eingeschaltet', EIGENE_REGEL, '05:01'), ('eingeschaltet', SELBST_AUS % ('jede Stunde', 4), '09:04'), ('ausgeschaltet', EIGENE_REGEL, '09:32')],
           'SELBST_AUS_V1: gleiche Abst\u00e4nde sind die eigene Abschaltung, eine Zeile mit Anzahl')
        ck([x_[1] for x_ in N_((0, 'on'), (61, 'on'), (150, 'on'), (180, 'on'))] == [EIGENE_REGEL] + [ZWISCHEN_AUS] * 3 and [x_[1] for x_ in N_((0, 'on'), (61, 'on'))] == [EIGENE_REGEL, ZWISCHEN_AUS]
           and [x_[1] for x_ in N_((0, 'on'), (31, 'on'), (62, 'on'))] == [EIGENE_REGEL, SELBST_AUS % ('alle 30 Minuten', 2)] and len(N_((0, 'on'), (3, 'on'), (6, 'on'), (9, 'on'))) == 4, 'SELBST_AUS_V1: verschiedene Abst\u00e4nde, ein einzelnes Mal und Minutentakt bleiben, wie sie sind')
        F_ = lambda w_: ['CHARGE_MIN', w_, '02:15', '02:45']
        T_ = lambda *P: len(vorgaenge([dict(K('akku', [b_], feld='timeofuse', vorher=[a_], wort='laden', grund={'netzladen': 'Netz 0.90 kWh zu 17.6 ct', 'laden': 'frei: Netzladung'}, _t=t0 + i_ * 900 * s, um=(t0 + i_ * 900 * s).isoformat()), id='f%d' % i_) for i_, (a_, b_) in enumerate(P)]))
        ck([T_((['DISCHARGE_MAX', 0.0, 'a', 'b'], F_(3586.0)), (F_(3586.0), F_(3491.0)), (F_(3491.0), F_(3506.0))), T_((F_(3500.0), F_(1500.0))), T_((['DISCHARGE_MAX', 100.0, 'a', 'b'], ['DISCHARGE_MAX', 95.0, 'a', 'b']))] == [1, 1, 1]
           and grund_text({'netzladen': 'Netz 0.90 kWh zu 17.6 ct', 'laden': 'frei: Netzladung'}, [{'gesetzt': [F_(3586.0)]}]) == 'Netzstrom ist gerade g\u00fcnstig (17,6 ct)', 'JOURNAL_GRUND_V1: Laden aus dem Netz steht einmal da, nicht jedes Viertel')
        # JOURNAL_GRUND_V2
        A_ = lambda g_, x_='off', sw_='ding_ww': vorgaenge([dict(K('switch.w', x_, vorher='on' if x_ == 'off' else 'off', wort='frei', grund=g_), sw=sw_)], klartext=lambda s_, y_: SONST)[0]['grund']
        ck([A_(x_) for x_ in ('Plan: der \u00dcberschuss geht jetzt an die W\u00e4rmepumpe', 'Plan: der \u00dcberschuss reicht nicht f\u00fcr alle, ein Ger\u00e4t mit Vorrang nimmt ihn', 'Plan: jetzt ist nichts f\u00fcr dieses Ger\u00e4t \u00fcbrig',
                              'Plan: 300 W \u00fcbrig (l\u00e4uft ab 600 W)', 'Plan: 300 W Einspeisung jetzt (Warmwasser laden ab 600 W)', 'nicht angemeldet', 'Plan: der \u00dcberschuss geht jetzt ins Auto')]
           == ['Der Sonnenstrom geht jetzt an die W\u00e4rmepumpe', 'Der Sonnenstrom reicht nicht f\u00fcr alle, ein Ger\u00e4t mit Vorrang nimmt ihn', 'F\u00fcr dieses Ger\u00e4t ist jetzt kein Sonnenstrom \u00fcbrig',
               'Zu wenig Sonnenstrom \u00fcbrig (300 W, n\u00f6tig sind 600 W)', 'Zu wenig Sonnenstrom \u00fcbrig (300 W, n\u00f6tig sind 600 W)', EIGENE_REGEL, 'Der Sonnenstrom geht jetzt ins Auto']
           and A_('Plan: der \u00dcberschuss geht jetzt an die W\u00e4rmepumpe', 'on') == EIGENE_REGEL and grund_text('Plan: 800 W \u00fcbrig (l\u00e4uft ab 600 W)') == 'Genug Sonnenstrom \u00fcbrig (800 W)',
           'JOURNAL_GRUND_V2: nimmt der Plan den Sonnenstrom weg, steht das als Grund da, nicht \u201enicht nach Plan\u201c')
        H_ = lambda g1_, g2_, s_=132: [v_['grund'] for v_ in vorgaenge([dict(K('button.sofort', None, feld='start', wort='frei', grund=g1_), id='h1', sw='ding_g'),
                                  dict(K('geraet:a', None, feld='start', wort='gern', grund=g2_, _t=t0 + s_ * s, um=(t0 + s_ * s).isoformat()), id='h2', sw='ding_g')])]
        ck((H_('nicht angemeldet', 'Frist: Start jetzt, fertig bis 05:04'), H_('nicht angemeldet', 'Frist: Start jetzt, fertig bis 07:00'), H_('nicht angemeldet', 'Frist: Start jetzt, fertig bis Fr. 05:04'))
           == ([SOFORT_WORT], ['Damit es bis 07:00 Uhr fertig ist'], [SOFORT_WORT]), 'JOURNAL_GRUND_V2: zweimal gestartet, der letzte Start nennt den Grund; sofort gestartet nennt nie die Frist von drei Minuten (%s)' % H_('nicht angemeldet', 'Frist: Start jetzt, fertig bis 05:04'))
        ck([grund_passt([dict(feld='start', gesetzt=None, wort=x)]) for x in ('gern', 'aus')] == [True, False], 'START_KNOPF_JOURNAL_V1: der Grund steht nur da, wenn der Plan den Start wollte')
        t1 = {'x': {'phase': 'bestanden', 'start': t0.isoformat(), 'stand': (t0 + 900 * s).isoformat()}}
        P2 = [K('a', 'on', test=True, _t=t0 + 2 * s), dict(K('a', 'off', test=True, _t=t0 + 600 * s), id='b')]
        ck([len(vorgaenge(P2, None, t1)), len(vorgaenge(P2)), len(vorgaenge([], None, t1)), len(vorgaenge([], None, t1, ab=t0 + s))] == [1, 2, 1, 0], 'ein Test mit langer Pause ist einer; ein alter Test ohne Eintr\u00e4ge steht nicht da')
        V = vorgaenge([dict(K('a', 1, test=True), id='t')] + [dict(K('a', i_, _t=t0 + (i_ + 9) * 600 * s, um=(t0 + (i_ + 9) * 600 * s).isoformat()), id='n%d' % i_) for i_ in range(300)], hoechstens=50)
        ck(len(V) == 51 and V[-1]['art'] == 'test', 'viele Regelungen verdr\u00e4ngen den letzten Test nicht')
        # robust
        os.mkfifo(os.path.join(td, 'pipe'))
        os.symlink(ab, os.path.join(td, 'verweis'))
        # GEMEINSAM_TEXT_V1: der fertige Satz geht vor, aber nur, wenn auch das gestellt wurde
        zs_ = lambda w_, g_: json.dump({'stellwege': {'x': {'zeilen': [{'ab': t0.isoformat(), 'bis': None, 'wort': w_, 'grund': g_, 'satz': 'Der Akku ist leer.'}]}}}, open(os.path.join(td, 'gs.json'), 'w'))
        gs_ = []
        for w_, g_, st_ in (('halten', {'entladen': 'GRENZE 0 W: Pflicht-Lauf aus dem Netz'}, [['DISCHARGE_MAX', 0.0, 0, 0]]), ('halten', {'entladen': 'GRENZE 0 W: Pflicht-Lauf aus dem Netz'}, []), ('laden', {'netzladen': 'Netz 0.90 kWh zu 17.6 ct'}, [['CHARGE_MIN', 900.0, 0, 0]]),
                            ('halten', {'netzladen': 'Netz 0.90 kWh zu 17.6 ct'}, [['CHARGE_MIN', 900.0, 0, 0]]), ('halten', 'alt', 'hold'), ('laden', {'laden': 'alt'}, 'charge'), ('laden', {'laden': 'x_y'}, 'hold')):
            zs_(w_, g_)
            gs_.append(grund_text(absicht_grund(os.path.join(td, 'gs.json'), 'x', t0)[1], [{'gesetzt': st_, 'feld': 'timeofuse' if isinstance(st_, list) else 'batteriemodus'}]))
        ck(gs_ == ['Der Akku ist leer.', None, 'Der Akku ist leer.', 'Netzstrom ist gerade g\u00fcnstig (17,6 ct)', 'Der Akku ist leer.', 'Der Akku ist leer.', None], 'GEMEINSAM_TEXT_V1 der Satz steht im Verlauf nur bei dem, was er begruendet (%s)' % gs_)
        ck([absicht_grund(os.path.join(td, x), 'd2', t0)[0] for x in ('pipe', 'verweis')] == [None, None] and absicht_grund(ab, 'd2', t0)[0] == 'entladen', 'Grund nur aus einer einfachen Datei, eine Pipe h\u00e4lt nichts auf')
        ck(Journal('/gibt/es/nicht').eintrag('d2', 'ha', 'a.b', 'x', 1, 2) is None and J.gelesen(None, 1) is False, 'nicht schreibbar: wirft nie')
        with open(J.pfad, 'ab') as g_:
            g_.write(b'{"id": "halb\n[1]\n{"id": 5}\n\xff\n{"id": "abgerissen')
        n = len(lesen([J.pfad]))
        J.eintrag('d2', 'ha', 'number.h', 'x', 1, 2)
        ck(len(lesen([J.pfad])) == n + 1, 'nach einer abgerissenen Zeile geht der n\u00e4chste Eintrag nicht verloren')
        n += 1
        ck(n == len(lesen([J.pfad, os.path.join(td, 'fehlt')])) and n > 5 and len(lesen([J.pfad], ab=t0 + 5000 * s)) == 2, 'halbe und fremde Zeilen st\u00f6ren nicht; ab wirkt')
        global DATEI_MAX
        alt_, DATEI_MAX = DATEI_MAX, 100
        J.eintrag('d2', 'ha', 'number.w', 'd2.last_w', 600, 500)
        DATEI_MAX = alt_
        ck(os.path.exists(J.pfad + '.1') and len(lesen([J.pfad])) == n + 1, 'volle Datei wandert nach .1, gelesen werden beide')
        ck(fenster({'timeofuse': [{'Active': True, 'Power': 0, 'ScheduleType': 'DISCHARGE_MAX', 'TimeTable': {'Start': '01:00', 'End': '02:00'}}, {'Active': False}]}) == [['DISCHARGE_MAX', 0.0, '01:00', '02:00']]
           and fenster({}) is None and fenster({'timeofuse': []}) == [], 'Fenster des Wechselrichters')
        fa = lambda z, n=None: dict({'ziel': z, 'feld': 'fremd_aus', 'gesetzt': 'off', 'vorher': 'on'}, **({'name': n} if n else {}))
        ck([satz([fa('switch.b', 'Heizk\u00f6rper Bad')]), satz([fa('switch.b')]), satz([fa('switch.b', 'B'), fa('switch.c', 'A')]), satz([fa('switch.b', 'B'), dict(fa('switch.wp'), feld='kontakt', gesetzt='on')])]
           == ['schaltet \u201eHeizk\u00f6rper Bad\u201c aus', 'schaltet ein anderes Ger\u00e4t aus', 'schaltet \u201eA\u201c und \u201eB\u201c aus', 'eingeschaltet'], 'ABSENDER_V1: macht die WP nur Platz, steht das Geraet da, das ausging')
        _ls = [grund_text({'laden': x, 'entladen': 'frei: kein Defizit in diesem Viertel'}) for x in ('Laden sanft: 1200 W von 6.0 kW, Platz 5.0 kWh bis zum Abend', 'Laden spaeter: Platz 5.0 kWh, die Sonne danach reicht',
                                                                                                          'Laden zuegig: die Sonne reicht spaeter nicht sicher (Platz 5.0 kWh', 'Laden frei: 3.0 kWh Platz')]
        ck(_ls[0] == 'Der Akku l\u00e4dt langsam (1,2 kW): Die Sonne reicht noch, und so altert er weniger' and _ls[1].startswith('Der Akku wartet noch mit dem Laden') and 'z\u00fcgig' in _ls[2]
           and _ls[3] == 'Das Haus braucht den Akku gerade nicht', 'LADEN_SPAET_V1: der Grund des Ladens in Klartext, sonst wie bisher (%s)' % _ls)
        ck(grund_text({'laden': 'Laden sanft: 1200 W von', 'entladen': 'GRENZE 0 W: 0.21 kWh fuer spaetere Viertel (+4.10 ct/kWh'}).startswith('0,21 kWh sind'), 'LADEN_SPAET_V1: haelt er fuer spaeter, erklaert der Satz das Halten')
        global STELLJOURNAL
        STELLJOURNAL = False
        ck(J.eintrag('d2', 'ha', 'a.b', 'x', 1, 2) is None, 'Schalter aus: kein Eintrag')
        STELLJOURNAL = True
    finally:
        shutil.rmtree(td, ignore_errors=True)
    n = sum(1 for x in f if not x)
    print('%s SELBSTTEST %d ok / %d FEHL' % (FASSUNG, len(f) - n, n))
    return 1 if n else 0


if __name__ == '__main__':
    sys.exit(selbsttest())
