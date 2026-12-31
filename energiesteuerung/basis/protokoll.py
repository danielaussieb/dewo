# -*- coding: ascii -*-
"""basis.protokoll -- PROTOKOLL_V1 (19.12.2026, Paket 19 P2, Abnahme-MUSS START par. 3 a2 Punkte 1-6; Betreiber 18.12. 18:26/18:29/20:03:
"echtes vollstaendiges Protokoll in und von der App und Integration ... ohne LXC oder Zugang", Knopf fuer alle, "lesbar, vollstaendig, effizient,
nichts laeuft voll, zuordenbar, keine Luecken").

Zwei Teile, eine Wahrheit fuer das Format:
  Schreiber  (start.py der App, ein Prozess root): jede Zeile mit Zeit, Quelle und Lauf-ID nach <wurzel>/<quelle>/<JJJJ-MM-TT>.log
             Zeile = "<JJJJ-MM-TTTHH:MM:SS.mmm+HHMM> <lauf> <text>"   (lauf '-' ohne Lauf; die Zeit lokal mit Versatz, ein Lauf eine ID)
             Marken (beginnen mit '=== '): START, STOPP, LAUF <id> start, LAUF <id> ende rc=<rc> dauer=<s>, GEKUERZT, GEDROSSELT.
             pflege(): abgeschlossene Tage gz (<tag>.log.gz), Gesamtbudget BUDGET_B und hoechstens TAGE_MAX Tage -- aelteste zuerst weg, jede
             Kuerzung eine Zeile in der Quelle 'protokoll'. Eine Quelle schreibt hoechstens TAG_QUELLE_MAX_B je Tag (danach eine Zeile GEDROSSELT,
             am naechsten Tag die Zahl der verworfenen Zeilen). Der Schreiber wirft nie (ein Fehler kostet die Zeile, nie den Lauf).
  Export     (Motor der App, GET /api/v1/protokoll mit Schluessel): ein tgz -- oben UEBERSICHT.txt (Klartext: Zeitraum, Fassungen, Luecken, Fehler je
             Quelle), LUECKEN.txt, FASSUNGEN.tsv, darunter die Rohdaten (Protokoll-Tage, Lauf-Logs, Zustaende, Standort, Plaene, Mitschnitte),
             INDEX.tsv, MD5SUMS, FEHLT.txt. Ohne Geheimnisse: Dateien mit Geheimnis-Namen nie, bekannte Werte und Muster geschwaerzt, am Ende jedes
             Glied noch einmal durchsucht -- ein Fund nimmt das Glied heraus (fail closed, Zeile in FEHLT.txt).
             PROTOKOLL_V2 (23.12.2026, WEITERGABE_V1): dazu ohne Namen und genauen Standort (basis/weitergabe.py, dieselbe Schwaerzung wie in der
             Integration): Personen als 'Nutzer 1', Koordinaten auf eine Nachkommastelle, auch in den Mitschnitten.
Nur Standardbibliothek. Kein Leser rechnet mit dem Protokoll; es steuert nichts.
"""
import calendar
import functools
import gzip
import shutil
import hashlib
import io
import json
import os
import re
import tarfile
import threading
import time
import zlib

try:
    from . import weitergabe as _w
except ImportError:   # als einzelne Datei geladen (Gates)
    import weitergabe as _w

VERSION = 'PROTOKOLL_V2'
ORDNER = 'protokoll'
BUDGET_B = 100 * 1024 * 1024        # Gesamtbudget aller Tagesdateien (gz zaehlt mit seiner Groesse auf der Platte)
TAGE_MAX = 30                       # aelter: weg
TAG_QUELLE_MAX_B = 16 * 1024 * 1024  # je Quelle und Tag (offen, ungepackt) -- danach GEDROSSELT
ZEILE_MAX = 2000                    # Zeichen je Zeile (Rest abgeschnitten, Marke ' [...]')
MARKE = '=== '
QUELLE_FORM = re.compile(r'[^a-z0-9_]+')
TAG_DATEI = re.compile(r'^(\d{4}-\d{2}-\d{2})\.log(\.gz)?\Z')
ZEILE_FORM = re.compile(r'^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}[+-]\d{4}) (\S+) (.*)$')
LAUF_FORM = re.compile(r'^=== LAUF (\S+) (start|ende)(?: rc=(\S+))?(?: dauer=(\S+))?')
FEHLER_FORM = re.compile(r'\bFEHLER\b|\bTraceback\b|\bABBRUCH\b|\bVERWEIGERT\b|\bException\b|=== LAUF \S+ ende rc=(?!0\b)')

# ---------------------------------------------------------------- Geheimnisse (Export)
GEHEIM_NAME = re.compile(r'(^|/)\.|token|secret|passw|cred|schluessel|(^|/)(tibber|gen24|eta|evcc|options|rechner|startwerte)\.json$|'
                         r'\.(pem|key|crt)$|wp_env', re.I)
GEHEIM_ENV = re.compile(r'token|pass|secret|key|schluessel|zugang|cred|auth', re.I)
GEHEIM_JSON_KEY = re.compile(r'token|passw|secret|api_?key|zugang|cred|auth', re.I)
JWT = re.compile(r'eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}')
BEARER = re.compile(r'(Bearer\s+)[A-Za-z0-9._~+/=-]{8,}')
GEHEIM_RX = re.compile(r'(?P<kw>(?<![A-Za-z0-9])\w{0,40}?(?:TOKEN|PASSWORD|PASSWORT|PASSWD|(?<!ENG)PASS|PWD|PW|SECRET|GEHEIMNIS|KENNWORT|API_?KEY|KEY|SCHLUESSEL|AUTH)\w{0,20}["\']?\s*[:=]\s*(?:(?:Bearer|Basic|Token|Digest|Negotiate)\s+)?)(?:"(?:[^"\\\n]|\\.)*"?|\'(?:[^\'\\\n]|\\.)*\'?|[^\s"\']{3,})'
                       r'|(?P<b>\bBearer\s+)[\w.-]{6,}'
                       r'|eyJ[\w-]{10,}\.[\w.-]*|-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?(?:-----END [A-Z ]*PRIVATE KEY-----|$)', re.I)   # wortgleich diagnostics.py _GEHEIM (Integration, DIAGNOSE_V1)
GESCHWAERZT = '<GEHEIM>'
WERT_MIN = 6                        # kuerzere bekannte Werte werden nicht gesucht (Fehltreffer)

# ---------------------------------------------------------------- Export: Grenzen
EXPORT_DATEI_MAX_B = 8 * 1024 * 1024     # je Rohdatei
EXPORT_ROH_MAX_B = 300 * 1024 * 1024     # ungepackt zusammen (dann nichts mehr ausser Pflichtteilen, Zeile in FEHLT)
EXPORT_PROT_MAX_B = 200 * 1024 * 1024    # Protokoll-Tage ungepackt (Zweitpruefer e7512a: der Export laeuft im Motor -- nie GB im Speicher); juengste zuerst
MITSCHNITT_TAGE_VORGABE = 3              # Mitschnitte des Planers: so viele Tage (bei 'alles': alle, im Rahmen von EXPORT_ROH_MAX_B)
DATEN_ENDUNG = ('.json', '.log', '.fehler', '.timeout', '.csv', '.txt', '.tsv')
NIE_ORDNER = {'__pycache__', 'lesetor', 'schreibtor', 'node_modules', 'archiv'}
CODE_ENDUNG = ('.py', '.js', '.sh')
TAKT_LUECKE_FAKTOR = 2.5                 # eine Luecke ist laenger als 2,5 x das uebliche Intervall der Quelle (mindestens LUECKE_MIN_S)
LUECKE_MIN_S = 600


def _iso(t):
    lt = time.localtime(t)
    z = time.strftime('%z', lt) or '+0000'
    return '%s.%03d%s' % (time.strftime('%Y-%m-%dT%H:%M:%S', lt), int((t - int(t)) * 1000) % 1000, z)


def _tag(t):
    return time.strftime('%Y-%m-%d', time.localtime(t))


def quelle_name(q):
    q = QUELLE_FORM.sub('_', str(q or '').lower()).strip('_')[:40]
    return q or 'unbekannt'


def zeit_aus(ts):
    """'2026-12-19T03:07:12.345+0100' -> epoch (float) oder None."""
    try:
        haupt, rest = ts[:19], ts[19:]
        ms = int(rest[1:4])
        vz = 1 if rest[4] == '+' else -1
        off = vz * (int(rest[5:7]) * 3600 + int(rest[7:9]) * 60)
        st = time.strptime(haupt, '%Y-%m-%dT%H:%M:%S')
        return calendar.timegm(st) - off + ms / 1000.0
    except (ValueError, IndexError):
        return None


class Schreiber:
    """Der eine Schreiber der App (start.py). wurzel = <DATA>/protokoll. Wirft nie."""

    def __init__(self, wurzel, uhr=time.time, budget_b=BUDGET_B, tage_max=TAGE_MAX, tag_max_b=TAG_QUELLE_MAX_B):
        self.wurzel = wurzel
        self.uhr = uhr
        self.budget_b, self.tage_max, self.tag_max_b = budget_b, tage_max, tag_max_b
        self.lock = threading.RLock()
        self.offen = {}          # quelle -> [tag, fileobj, bytes]
        self.verworfen = {}      # quelle -> [tag, n]
        self.fehler = 0
        self.zeilen = 0
        try:
            os.makedirs(wurzel, mode=0o700, exist_ok=True)
        except OSError:
            self.fehler += 1

    def _datei(self, q, tag):
        o = self.offen.get(q)
        if o is not None and o[0] == tag:
            return o
        if o is not None:
            try:
                o[1].close()
            except OSError:
                pass
            self.offen.pop(q, None)
        d = os.path.join(self.wurzel, q)
        os.makedirs(d, mode=0o700, exist_ok=True)
        p = os.path.join(d, tag + '.log')
        fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_APPEND | getattr(os, 'O_NOFOLLOW', 0), 0o600)
        f = os.fdopen(fd, 'ab', buffering=0)
        o = [tag, f, os.fstat(fd).st_size]
        self.offen[q] = o
        v = self.verworfen.pop(q, None)
        if v and v[0] != tag and v[1]:
            self._roh(o, '%s - %sGEDROSSELT %s: %d Zeilen verworfen (mehr als %d B an einem Tag)\n' % (
                _iso(self.uhr()), MARKE, v[0], v[1], self.tag_max_b))
        elif v and v[0] == tag:
            self.verworfen[q] = v
        return o

    def _roh(self, o, s):
        b = s.encode('utf-8', 'replace')
        o[1].write(b)
        o[2] += len(b)

    def zeile(self, quelle, text, lauf='-'):
        try:
            t = self.uhr()
            q = quelle_name(quelle)
            ts = _iso(t)
            teile = str(text).splitlines() or ['']
            with self.lock:
                o = self._datei(q, _tag(t))
                v = self.verworfen.get(q)
                if v is not None and v[0] == o[0]:
                    v[1] += len(teile)
                    return
                for z in teile:
                    if len(z) > ZEILE_MAX:
                        z = z[:ZEILE_MAX] + ' [...]'
                    if o[2] >= self.tag_max_b:
                        self._roh(o, '%s - %sGEDROSSELT ab hier bis Mitternacht: mehr als %d B an diesem Tag\n' % (ts, MARKE, self.tag_max_b))
                        self.verworfen[q] = [o[0], 1]
                        return
                    self._roh(o, '%s %s %s\n' % (ts, lauf or '-', z))
                    self.zeilen += 1
        except Exception:   # noqa: BLE001 -- ein Fehler kostet die Zeile, nie den Lauf
            self.fehler += 1

    def marke(self, quelle, text, lauf='-'):
        self.zeile(quelle, MARKE + text, lauf)

    def schliessen(self):
        with self.lock:
            for o in self.offen.values():
                try:
                    o[1].close()
                except OSError:
                    pass
            self.offen.clear()

    def tage(self):
        """-> [(tag, quelle, pfad, bytes)] aller Tagesdateien, sortiert (aelteste zuerst)."""
        aus = []
        try:
            quellen = sorted(os.listdir(self.wurzel))
        except OSError:
            return aus
        for q in quellen:
            d = os.path.join(self.wurzel, q)
            if not os.path.isdir(d) or os.path.islink(d):
                continue
            for n in sorted(os.listdir(d)):
                m = TAG_DATEI.match(n)
                if not m:
                    continue
                p = os.path.join(d, n)
                try:
                    aus.append((m.group(1), q, p, os.lstat(p).st_size))
                except OSError:
                    pass
        aus.sort()
        return aus

    def pflege(self):
        """gz der abgeschlossenen Tage, dann Alter und Budget. -> {'gepackt', 'weg', 'summe_b'}. Wirft nie."""
        info = {'gepackt': 0, 'weg': 0, 'summe_b': 0}
        try:
            heute = _tag(self.uhr())
            with self.lock:
                for tag, q, p, _b in self.tage():
                    if tag < heute and p.endswith('.log'):
                        o = self.offen.get(q)
                        if o is not None and o[0] == tag:
                            try:
                                o[1].close()
                            except OSError:
                                pass
                            self.offen.pop(q, None)
                        if self._packen(p):
                            info['gepackt'] += 1
                grenze = _tag(self.uhr() - self.tage_max * 86400)
                alle = self.tage()
                for tag, q, p, b in list(alle):
                    if tag < grenze:
                        if self._weg(p):
                            info['weg'] += 1
                            alle.remove((tag, q, p, b))
                            self.marke('protokoll', 'GEKUERZT %s/%s (%d B): aelter als %d Tage' % (q, tag, b, self.tage_max))
                summe = sum(x[3] for x in alle)
                while summe > self.budget_b and alle:
                    tag, q, p, b = alle.pop(0)
                    if tag >= heute:
                        alle.insert(0, (tag, q, p, b))
                        break
                    if self._weg(p):
                        info['weg'] += 1
                        summe -= b
                        self.marke('protokoll', 'GEKUERZT %s/%s (%d B): Budget %d B voll (zusammen %d B)' % (q, tag, b, self.budget_b, summe + b))
                info['summe_b'] = summe
        except Exception:   # noqa: BLE001
            self.fehler += 1
        return info

    def _packen(self, p):
        z = p + '.gz'
        tmp = z + '.neu'
        try:
            with open(tmp, 'wb') as roh:
                if os.path.isfile(z) and not os.path.islink(z):   # Zweitpruefer e7512a: liegt der Tag schon gepackt, haengt der Rest als weiteres
                    with open(z, 'rb') as alt:                      # gzip-Glied an (gzip liest Glieder hintereinander) -- nie die alte Datei ersetzen
                        shutil.copyfileobj(alt, roh, 1 << 20)
                with open(p, 'rb') as f, gzip.GzipFile(fileobj=roh, mode='wb', compresslevel=6) as g:
                    while True:
                        b = f.read(1 << 20)
                        if not b:
                            break
                        g.write(b)
            os.chmod(tmp, 0o600)
            os.replace(tmp, z)
            os.remove(p)
            return True
        except OSError:
            try:
                os.remove(tmp)
            except OSError:
                pass
            self.fehler += 1
            return False

    def _weg(self, p):
        try:
            os.remove(p)
            return True
        except OSError:
            self.fehler += 1
            return False


# ================================================================ Lesen (Export und protokoll_lesen.py)
def zeilen_lesen(pfad):
    """-> Text einer Tagesdatei (.log oder .log.gz), utf-8 mit Ersatz."""
    op = gzip.open if pfad.endswith('.gz') else open
    with op(pfad, 'rb') as f:
        return f.read().decode('utf-8', 'replace')


def luecken(texte, jetzt, von, app_starts=(), ha_starts=()):
    """texte: {quelle: [text je Tag]} -> dict mit je Quelle Laeufe, Intervall (Median), Luecken, abgebrochene Laeufe, Fehlerzeilen.
    Eine Luecke: zwischen zwei Laufbeginnen (oder vom letzten bis jetzt) mehr als max(LUECKE_MIN_S, TAKT_LUECKE_FAKTOR x Median); ein
    App- oder HA-Start in der Luecke wird genannt. Abgebrochen: ein 'start' ohne 'ende' (ausser dem laufenden letzten)."""
    aus = {}
    starts_all = sorted(set(app_starts) | set(ha_starts))
    for q, tt in sorted(texte.items()):
        beginn, ende, fehl, n_z = {}, {}, 0, 0
        for text in tt:
            for z in text.splitlines():
                n_z += 1
                m = ZEILE_FORM.match(z)
                if not m:
                    continue
                if FEHLER_FORM.search(m.group(3)):
                    fehl += 1
                ml = LAUF_FORM.match(m.group(3))
                if ml:
                    t = zeit_aus(m.group(1))
                    if t is None:
                        continue
                    if ml.group(2) == 'start':
                        beginn[ml.group(1)] = t
                    else:
                        ende[ml.group(1)] = (t, ml.group(3))
        ts = sorted(t for t in beginn.values() if t >= von)
        e = {'laeufe': len(ts), 'zeilen': n_z, 'fehlerzeilen': fehl, 'intervall_s': None, 'luecken': [], 'abgebrochen': [],
             'rc_nicht_0': sum(1 for i, (t, rc) in ende.items() if rc not in (None, '0') and beginn.get(i, 0) >= von)}
        if len(ts) >= 3:
            d = sorted(b - a for a, b in zip(ts, ts[1:]))
            med = d[len(d) // 2]
            e['intervall_s'] = round(med, 1)
            grenze = max(LUECKE_MIN_S, TAKT_LUECKE_FAKTOR * med)
            for a, b in list(zip(ts, ts[1:])) + [(ts[-1], jetzt)]:
                if b - a > grenze:
                    gruende = [_iso(s) for s in starts_all if a - 60 <= s <= b + 600]
                    e['luecken'].append({'von': _iso(a), 'bis': _iso(b), 'min': round((b - a) / 60.0, 1),
                                         'erwartet': int((b - a) // med) - 1 if med > 0 else None,
                                         'neustart': gruende[:5]})
        letzte = max(beginn.items(), key=lambda kv: kv[1])[0] if beginn else None
        for i, t in sorted(beginn.items(), key=lambda kv: kv[1]):
            if t >= von and i not in ende and i != letzte:
                e['abgebrochen'].append({'lauf': i, 'start': _iso(t)})
        aus[q] = e
    return aus


def _starts(texte, quelle, wort):
    """Zeitpunkte der Marken '=== <wort>' einer Quelle."""
    aus = []
    for text in texte.get(quelle, ()):
        for z in text.splitlines():
            m = ZEILE_FORM.match(z)
            if m and m.group(3).startswith(MARKE + wort):
                t = zeit_aus(m.group(1))
                if t is not None:
                    aus.append(t)
    return aus


def _wert_rahmen(kw, v):
    """JSON_LESBAR_V1 (24.12.2026), rein: (Wert ohne Rahmen, was davor, was danach stehen bleibt). Anfuehrungszeichen, Komma und Klammern gehoeren nicht zum
    Geheimnis: ohne sie war jede Datei mit "schluessel": true oder "engpass": null kein JSON mehr (Export 24.12.: Zustand des Motors und alle Plaene).
    Eine nackte Zahl hinter einem JSON-Schluessel bekommt Anfuehrungszeichen."""
    if v[:1] in ('"', "'"):
        zu = len(v) > 1 and v.endswith(v[0])
        return (v[1:-1] if zu else v[1:]).strip('"\''), v[0], v[0] if zu else ''
    if not re.sub(r'true|false|null|[][{},:;]', '', v):   # leere Liste, leeres Objekt, nur Wahrheitswerte
        return '', '', ''
    rest = v.rstrip(',;}])')
    q = '"' if re.search(r'"\s*:\s*$', kw) else ''
    if q and v[0] == '[':   # eine Liste nackter Zahlen bleibt eine Liste
        return rest[1:], '["', q + (v[len(rest):] or '')
    return rest, q, q + v[len(rest):]


# PROTOKOLL_FLINK_V1 (26.12.2026): GEHEIM_RX, BEARER und JWT brauchen eins dieser Woerter; der lange Ausdruck laeuft nur, wo eins steht ('Engpass' ist keins).
_GEHEIM_WO = ('token', 'passwor', 'passwd', 'pwd', 'pw', 'secret', 'geheimnis', 'kennwort', 'key', 'schluessel', 'auth', 'bearer', 'eyj',
              '\u017f', '\u0131', 'i\u0307')   # die letzten drei: Sonderformen von s und i, die re.I gleichsetzt, lower() aber nicht


def _geheim_moeglich(t):
    k = t.lower()
    return any(x in k for x in _GEHEIM_WO) or 'pass' in k.replace('engpass', '')


@functools.lru_cache(maxsize=20000)
def _meint_geheimnis(k):
    return GEHEIM_RX.search('%s: xxxxxx' % k) is not None


class _Geheim:
    def __init__(self, werte):
        self.werte = sorted({w for w in werte if isinstance(w, str) and len(w) >= WERT_MIN}, key=len, reverse=True)
        self.n = 0
        self._sauber = set()   # PROTOKOLL_ZUEGIG_V1: kurze Texte ohne Fund (Schluessel, Zustaende), in jeder Zeile dieselben

    def schwaerzen(self, text):
        if text in self._sauber:
            return text, 0
        n0, vorher = self.n, text
        for w in self.werte:
            if w in text:
                self.n += text.count(w)
                text = text.replace(w, GESCHWAERZT)
        if not _geheim_moeglich(text):
            if len(vorher) <= 200 and text == vorher and len(self._sauber) < 200000:
                self._sauber.add(vorher)
            return text, self.n - n0
        text, k = JWT.subn(GESCHWAERZT, text)
        self.n += k
        text, k = BEARER.subn(r'\1' + GESCHWAERZT, text)
        self.n += k

        def kv(m):
            kw = m.group('kw') or m.group('b') or ''
            v, vorn, hinten = _wert_rahmen(kw, m.group(0)[len(kw):])
            if GESCHWAERZT in v or v in ('', 'null', 'None', 'none', 'true', 'false', '-'):
                return m.group(0)
            self.n += 1
            return kw + vorn + GESCHWAERZT + hinten
        text = GEHEIM_RX.sub(kv, text)
        if len(vorher) <= 200 and text == vorher and self.n == n0 and len(self._sauber) < 200000:
            self._sauber.add(vorher)
        return text, self.n - n0

    def fund(self, b):
        """-> Grund (str) oder None: ein bekannter Wert oder ein JWT in Bytes."""
        for w in self.werte:
            if w.encode('utf-8', 'replace') in b:
                return 'bekannter geheimer Wert'
        try:
            t = b.decode('utf-8', 'replace')
        except Exception:   # noqa: BLE001
            t = ''
        if JWT.search(t):
            return 'Muster JWT'
        return None


def _unter_schluessel(g, v):   # der Wert eines Schluessels, dessen Name ein Geheimnis meint
    if isinstance(v, (list, tuple)):
        return [_unter_schluessel(g, x) for x in v]
    if isinstance(v, (str, int, float)) and not isinstance(v, bool) and v not in ('', GESCHWAERZT):
        g.n += 1
        return GESCHWAERZT
    return _werte_schwaerzen(g, v)


def _einmalig(paare):
    """JSON_LESBAR_V1: ein doppelter Schluessel -> ValueError; json.loads behielte nur den letzten Wert, der erste ginge ungesehen hinaus."""
    d = dict(paare)
    if len(d) != len(paare):
        raise ValueError('Schluessel doppelt')
    return d


def _json_schwaerzen(g, t):
    """JSON_LESBAR_V1: eine JSON-Datei Wert fuer Wert (auch JSON als Text in JSON) -> (Text, True); kein JSON -> (t, False). Unveraendert, wenn nichts darin stand."""
    try:
        x = json.loads(t, object_pairs_hook=_einmalig)
        neu = _werte_schwaerzen(g, x)
        return (t if neu == x else json.dumps(neu, ensure_ascii=True, indent=1 if '\n' in t.strip() else None)), True
    except (ValueError, RecursionError):
        return t, False


def _werte_schwaerzen(g, x):
    """x (dict, list, Text, Zahl) mit geschwaerzten Texten, Wert fuer Wert: so bleibt eine JSON-Zeile eine JSON-Zeile, auch wenn ein Text auf 'key:' endet."""
    if isinstance(x, dict):
        return {g.schwaerzen(str(k))[0]: _unter_schluessel(g, v) if _meint_geheimnis(k) else _werte_schwaerzen(g, v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_werte_schwaerzen(g, v) for v in x]
    return g.schwaerzen(x)[0] if isinstance(x, str) else x


def geheime_werte(env=None, dateien=(), extra=()):
    """Werte, die nie in den Export duerfen: Umgebung (Namen mit token/pass/key/...), Inhalte geheimer JSON-Dateien (Werte unter
    Schluesseln mit token/passw/...; ganze Zeichenketten der Datei), .wp_env-Zeilen, extra (z. B. der Schluessel des Motors)."""
    w = set(x for x in extra if isinstance(x, str))
    for k, v in (env or {}).items():
        if GEHEIM_ENV.search(k) and isinstance(v, str):
            w.add(v)
    for p in dateien:
        try:
            with open(p, 'rb') as f:
                roh = f.read(1 << 20).decode('utf-8', 'replace')
        except OSError:
            continue
        if p.endswith('.json'):
            try:
                _json_werte(json.loads(roh), w, GEHEIM_NAME.search(os.path.basename(p)) is not None)
            except ValueError:
                pass
        for z in roh.splitlines():
            if '=' in z and not z.lstrip().startswith('#'):
                k, _s, v = z.partition('=')
                if GEHEIM_ENV.search(k):
                    w.add(v.strip().strip('"\''))
    return {x for x in w if len(x) >= WERT_MIN}


def _json_werte(d, w, alles, schl=''):
    if isinstance(d, dict):
        for k, v in d.items():
            _json_werte(v, w, alles, str(k))
    elif isinstance(d, list):
        for v in d:
            _json_werte(v, w, alles, schl)
    elif isinstance(d, str) and (alles or GEHEIM_JSON_KEY.search(schl)):
        w.add(d)


def fassungen(wurzeln):
    """[(rel, VERSION-Zeile, md5, bytes)] aller Code-Dateien (py/js) unter den Wurzeln {name: pfad}."""
    aus = []
    for name, w in sorted(wurzeln.items()):
        if not w or not os.path.isdir(w):
            continue
        for d, dirs, files in os.walk(w):
            dirs[:] = sorted(x for x in dirs if x not in NIE_ORDNER and not x.startswith('.'))
            for n in sorted(files):
                if not n.endswith(('.py', '.js')) or GEHEIM_NAME.search(n):
                    continue
                p = os.path.join(d, n)
                try:
                    with open(p, 'rb') as f:
                        b = f.read()
                except OSError:
                    continue
                m = re.search(rb"^(?:VERSION|[A-Z_]*VERSION)\s*=\s*['\"]([^'\"]{1,80})['\"]", b, re.M)
                aus.append(('%s/%s' % (name, os.path.relpath(p, w)), m.group(1).decode('ascii', 'replace') if m else '-',
                            hashlib.md5(b).hexdigest(), len(b)))
    return aus


VON_ORDNER = ('daten/motor/', 'zustand/')   # in den Dateien des Motors nennt "von" die Person, die bedient hat
WETTER_DATEI = 'waermefelder_om.json'       # der Wetter-Speicher des Waermeplans: dort steht der Standort


def _weitergabe(home, zusatz, namen, orte):
    """WEITERGABE_V1: wer und wo -- was der Aufrufer nennt, dazu was in den Dateien steht, die Personen und den Standort nennen. Wirft nie."""
    w = _w.Weitergabe(namen, orte)
    dateien = [(os.path.join(home, *o, WETTER_DATEI), False) for o in (('kette',), ())]
    for d, dirs, files in os.walk(os.path.join(home, 'motor')):
        dirs[:] = sorted(x for x in dirs if x not in NIE_ORDNER and x != 'mitschnitt' and not os.path.islink(os.path.join(d, x)))
        dateien += [(os.path.join(d, n), True) for n in sorted(files) if n.endswith(DATEN_ENDUNG) and not GEHEIM_NAME.search(n)]
    for p, von in dateien:
        try:
            if os.path.isfile(p) and not os.path.islink(p):
                with open(p, 'rb') as f:
                    w.sammeln(f.read(EXPORT_DATEI_MAX_B).decode('utf-8', 'replace'), von=von)
        except OSError:
            pass
    w.sammeln(json.dumps(zusatz or {}, ensure_ascii=True, default=str), von=True)
    return w


class _Paket:
    def __init__(self, praefix, geheim, roh_max, w=None):
        self.w = w or _w.Weitergabe()   # WEITERGABE_V1: Namen und Standort
        self.buf = io.BytesIO()
        self.tar = tarfile.open(fileobj=self.buf, mode='w:gz', compresslevel=6)
        self.praefix = praefix
        self.geheim = geheim
        self.index = []          # (pfad, bytes, md5, art, quelle)
        self.fehlt = []
        self.roh = 0
        self.roh_max = roh_max
        self.raus = 0
        self.autos = False   # STECKER_GESAGT_V1

    def dazu(self, rel, b, art, quelle='', mtime=None, text=True, pflicht=False, geheim_fertig=False):
        if not pflicht and self.roh + len(b) > self.roh_max:
            self.fehlt.append('%s: ausgelassen -- Export voll (%d MB ungepackt)' % (rel, self.roh_max // 1048576))
            return False
        if text:
            t = b.decode('utf-8', 'replace')
            if not geheim_fertig:   # sonst schon Wert fuer Wert (_werte_schwaerzen)
                t, ist_json = _json_schwaerzen(self.geheim, t) if rel.endswith('.json') else (t, False)
                if not ist_json:
                    t, _n = self.geheim.schwaerzen(t)
            if art not in ('index', 'md5'):   # deren Pfade sind schon ohne Namen, die Pruefsummen bleiben unberuehrt
                t = self.w.text(t, von=rel.startswith(VON_ORDNER))
            b = t.encode('utf-8')
        roh = b
        if rel.endswith('.gz'):
            try:
                roh = gzip.decompress(b)
            except (OSError, EOFError, zlib.error):   # was niemand lesen kann, kann auch niemand pruefen
                self.fehlt.append('%s: nicht lesbar (beschaedigt)' % rel)
                return False
        f = self.geheim.fund(roh)
        if f is not None:   # fail closed: das Glied faellt heraus
            self.fehlt.append('%s: herausgenommen -- %s gefunden' % (rel, f))
            self.raus += 1
            return False
        if not text:   # Mitschnitt: nur neu packen, wenn etwas darin stand
            try:
                neu = self.w.binaer(roh)
            except ValueError as x:
                self.fehlt.append('%s: herausgenommen -- %s' % (rel, x))
                self.raus += 1
                return False
            if neu != roh:
                b = gzip.compress(neu, 6, mtime=0) if rel.endswith('.gz') else neu
        rel = self.w.text(rel)
        ti = tarfile.TarInfo(self.praefix + rel)
        ti.size = len(b)
        ti.mtime = int(mtime if mtime is not None else time.time())
        ti.mode = 0o644
        self.tar.addfile(ti, io.BytesIO(b))
        self.autos = self.autos or (art == 'daten' and ANGESTECKT.search(b) is not None)
        self.roh += len(b)
        self.index.append((rel, len(b), hashlib.md5(b).hexdigest(), art, self.w.text(quelle)))
        return True

    def schliessen(self):
        self.tar.close()
        return self.buf.getvalue()


ANGESTECKT = re.compile(rb'"angesteckt": ?(?:true|false)')   # STECKER_GESAGT_V1: die Plaene sagen je Viertelstunde, ob ein Auto steckt, und gerade "false" verraet, wann es fort ist. In einem Haus ohne Auto steht das Feld nicht. Der Mitschnitt daneben ist gepackt und kommt nie ohne Plaene. Ohne das laesst sich ein Plan nicht nachrechnen, darum bleibt es drin und die UEBERSICHT sagt es
RAHMEN_ZUSTAND = re.compile(r'(^|/)treiber/evcc_rahmen/zustand\.json')
PRIVAT_DATEI = re.compile(r'(^|/)(fahrten|fahrtag|fahrplan|evcc_geraete|autos|mitapp_stand|gestellt)\.json|(^|/)geraete\.csv')   # FAHRTEN_BLEIBEN_V1 (24.12.2026): Abfahrt und Rueckkehr der Autos auf die Minute (vt_15) -- ein Bewegungsprofil, das den Standort nie verlaesst; MIT_APP_V1, GESTELLT_V1: auch der Rechenstand und der Strom je Ladepunkt nicht, dort stehen Autos und Ladepunkte mit Namen


def _dateien(basis, von, ausser_ordner=()):
    """-> [(rel, pfad, mtime, bytes)] der Rohdaten unter basis: Endungen DATEN_ENDUNG, ohne Geheimnis-Namen, ohne Code, ohne Verweise."""
    aus = []
    if not os.path.isdir(basis):
        return aus
    for d, dirs, files in os.walk(basis):
        dirs[:] = sorted(x for x in dirs if x not in NIE_ORDNER and x not in ausser_ordner and not x.startswith('.')
                         and not os.path.islink(os.path.join(d, x)))
        for n in sorted(files):
            p = os.path.join(d, n)
            rel = os.path.relpath(p, basis)
            if GEHEIM_NAME.search(rel) or PRIVAT_DATEI.search(rel.replace(os.sep, '/')) or n.endswith(CODE_ENDUNG) or not n.endswith(DATEN_ENDUNG) or os.path.islink(p):
                continue
            try:
                st = os.lstat(p)
            except OSError:
                continue
            if not n.endswith('.json') and st.st_mtime < von:   # Logs ausserhalb des Zeitraums nicht; Zustaende immer
                continue
            if n.startswith('plan_') and n.endswith('.json') and st.st_mtime < von:
                continue
            aus.append((rel, p, st.st_mtime, st.st_size))
    return aus


def export(home, tage=7, jetzt=None, geheim=(), zusatz=None, roh_max=EXPORT_ROH_MAX_B, wurzeln=None, praefix='app/',
           mitschnitt_tage=None, kopf=None, stellt=None, stellt_fehlt=()):
    """Das Paket der App. home = HOME des Motors (App: /data). tage: int (1..400) oder None = alles. zusatz: {name: obj} -> zustand/<name>.json.
    wurzeln: {name: pfad} fuer FASSUNGEN (Code-Dateien). kopf: (Namen, Orte), die die Integration kennt (weitergabe.kopf_lesen);
    None: eine aeltere Integration, dann gilt nur, was in den Dateien steht.
    stellt (STELLT_EXPORT_V1): was die App verstellt hat, Eintraege aus basis/stelljournal.py lesen() -> stellt/<Stellweg>.jsonl; None: nicht da.
    stellt_fehlt: Saetze, was davon nicht lesbar war (FEHLT.txt und UEBERSICHT).
    -> (tgz bytes, info)."""
    jetzt = time.time() if jetzt is None else jetzt
    von = 0.0 if tage is None else jetzt - int(tage) * 86400
    mt = (None if tage is None else min(int(tage), MITSCHNITT_TAGE_VORGABE)) if mitschnitt_tage is None else mitschnitt_tage
    g = _Geheim(geheim)
    w = _weitergabe(home, zusatz, *(kopf or ((), ())))
    pk = _Paket(praefix, g, roh_max, w)
    # 1 Protokoll-Tage
    wurzel = os.path.join(home, ORDNER)
    texte = {}
    s = Schreiber.__new__(Schreiber)
    s.wurzel = wurzel
    tag_von = _tag(von) if tage is not None else '0000-00-00'
    n_tage = 0
    prot_b = 0
    for tag, q, p, _b in sorted(s.tage(), key=lambda x: (x[0], x[1]), reverse=True):   # juengste zuerst: die Grenze trifft das Aelteste
        if tag < tag_von:
            continue
        if prot_b >= EXPORT_PROT_MAX_B:
            pk.fehlt.append('protokoll/%s/%s: nicht im Paket (Protokoll-Tage zusammen ueber %d MB -- weniger Tage waehlen)'
                            % (q, os.path.basename(p), EXPORT_PROT_MAX_B // 1048576))
            continue
        try:
            t = zeilen_lesen(p)
        except (OSError, EOFError):
            pk.fehlt.append('protokoll/%s/%s: nicht lesbar' % (q, os.path.basename(p)))
            continue
        b_ = t.encode('utf-8')
        prot_b += len(b_)
        texte.setdefault(q, []).insert(0, t)   # je Quelle wieder aelteste zuerst
        pk.dazu('protokoll/%s/%s.log' % (q, tag), b_, 'protokoll', q, os.path.getmtime(p), pflicht=True)
        n_tage += 1
    if not os.path.isdir(wurzel):
        pk.fehlt.append('protokoll/: kein Protokoll-Ordner (App vor 0.22.0 oder nie gestartet)')
    # 2 Zustaende des Motors (vom Aufrufer)
    for name, obj in sorted((zusatz or {}).items()):
        pk.dazu('zustand/%s.json' % name, json.dumps(obj, ensure_ascii=True, indent=1, sort_keys=True, default=str).encode('ascii'),
                'zustand', name, jetzt, pflicht=True)
    # 2b Was die App verstellt hat, je Stellweg (STELLT_EXPORT_V1)
    je, stellt_n = {}, {}
    for e in stellt or ():
        je.setdefault(str(e.get('sw')), []).append(_werte_schwaerzen(g, {k: v for k, v in e.items() if not k.startswith('_')}))
    for sw, zz in sorted(je.items()):
        q = basis = w.text(quelle_name(sw))   # zwei Stellwege koennen ohne Namen gleich heissen: dann mit Nummer
        while q in stellt_n:
            q = '%s_%d' % (basis, int(q[len(basis) + 1:] or 1) + 1)
        stellt_n[q] = len(zz)
        if not pk.dazu('stellt/%s.jsonl' % q, ''.join(json.dumps(z, ensure_ascii=True, sort_keys=True, default=str) + '\n' for z in zz).encode('ascii'),
                'stellt', q, jetzt, pflicht=True, geheim_fertig=True):
            stellt_n[q] = 0   # herausgenommen, FEHLT.txt sagt warum
    pk.fehlt.extend('stellt/: %s' % x for x in stellt_fehlt)
    # 3 Rohdaten unter home (ohne Mitschnitte, ohne Protokoll-Ordner)
    for rel, p, mtime, b in _dateien(home, von, ausser_ordner=('eingang', 'mitschnitt', ORDNER, 'kette_code')):
        if b > EXPORT_DATEI_MAX_B:
            pk.fehlt.append('daten/%s: ausgelassen -- %d MB (mehr als %d MB je Datei)' % (rel, b // 1048576, EXPORT_DATEI_MAX_B // 1048576))
            continue
        try:
            with open(p, 'rb') as f:
                roh = f.read(EXPORT_DATEI_MAX_B + 1)
        except OSError:
            pk.fehlt.append('daten/%s: nicht lesbar' % rel)
            continue
        if RAHMEN_ZUSTAND.search(rel.replace(os.sep, '/')):   # FAHRPLAN_V1: welche Ladeplaene der Autos die App gerade ausgesetzt hat, mit Namen und Uhrzeit
            try:
                z_ = json.loads(roh)
                if z_['rahmen'].pop('plaene', None) is not None:
                    roh = json.dumps(z_, ensure_ascii=True, sort_keys=True).encode('ascii')
            except (ValueError, KeyError, TypeError, AttributeError):
                if b'plaene' in roh:
                    pk.fehlt.append('daten/%s: nicht lesbar' % rel)
                    continue
        pk.dazu('daten/' + rel, roh, 'daten', rel.split('/')[0], mtime)
    if any(os.path.isfile(os.path.join(home, *x)) for x in (('motor', 'fahrtag.json'), ('verteiler', 'fahrplan.json'), ('kette', 'verteiler', 'fahrplan.json'))):
        pk.fehlt.append('fahrtag.json, fahrplan.json: mit Absicht nicht dabei (an welchen Tagen ein Auto gebraucht wird)')
    if any(os.path.isfile(os.path.join(home, *x, 'verteiler', 'evcc_geraete.json')) for x in ((), ('kette',))):   # KEIN_AUTO_V1
        pk.fehlt.append('daten/verteiler/evcc_geraete.json: mit Absicht nicht dabei (Namen von Geraeten in evcc, die kein Auto sind)')
    if any(os.path.isfile(os.path.join(home, *x, 'verteiler', 'fahrten.json')) for x in ((), ('kette',))):
        pk.fehlt.append('daten/verteiler/fahrten.json: mit Absicht nicht dabei (die gelernten Fahrten der Autos)')
    if any(os.path.isfile(os.path.join(home, *x, 'grundlast', 'autos.json')) for x in ((), ('kern',))):   # AUTOS_V1
        pk.fehlt.append('daten/grundlast/autos.json: mit Absicht nicht dabei (Name, Ladestand und Ladeplan der Autos)')
    # 4 Mitschnitte des Planers (die juengsten Tage)
    if mt != 0:
        mvon = 0.0 if mt is None else jetzt - mt * 86400
        n_m = 0
        for d in sorted({os.path.join(home, 'kette', 'verteiler', 'eingang'), os.path.join(home, 'verteiler', 'eingang')}):
            if not os.path.isdir(d):
                continue
            for n in sorted(os.listdir(d), reverse=True):
                p = os.path.join(d, n)
                if not n.endswith('.pkl.gz') or os.path.islink(p):
                    continue
                try:
                    st = os.lstat(p)
                    if st.st_mtime < mvon:
                        continue
                    with open(p, 'rb') as f:
                        roh = f.read(EXPORT_DATEI_MAX_B + 1)
                except OSError:
                    continue
                if pk.dazu('mitschnitt/verteiler/' + n, roh, 'mitschnitt', 'verteiler', st.st_mtime, text=False):
                    n_m += 1
        if n_m == 0:
            pk.fehlt.append('mitschnitt/verteiler: keine Mitschnitte im Zeitraum (oder Export voll)')
    # 5 Fassungen
    fa = fassungen(wurzeln or {})
    pk.dazu('FASSUNGEN.tsv', ('datei\tversion\tmd5\tbytes\n' + ''.join('%s\t%s\t%s\t%d\n' % x for x in fa)).encode('utf-8'),
            'fassung', '', jetzt, pflicht=True)
    # 6 Luecken und Uebersicht
    app_starts = _starts(texte, 'app', 'START')
    lu = luecken(texte, jetzt, von, app_starts=app_starts)
    pk.dazu('LUECKEN.json', json.dumps(lu, indent=1, sort_keys=True).encode('ascii'), 'luecken', '', jetzt, pflicht=True)
    info = {'version': VERSION, 'tage': tage, 'von': _iso(von) if tage is not None else 'alles', 'bis': _iso(jetzt),
            'protokoll_tage': n_tage, 'quellen': sorted(texte), 'app_starts': [_iso(x) for x in app_starts[-20:]],
            'stellt': None if stellt is None else stellt_n, 'stellt_ab': min((str(e.get('um')) for e in stellt or ()), default=None), 'stellt_fehlt': len(stellt_fehlt),
            'geschwaerzt': g.n, 'herausgenommen': pk.raus, 'autos': pk.autos, 'weitergabe': _w.VERSION, 'namen_ersetzt': w.n, 'nutzer_n': w.zahl.get('nutzer', 0), 'namen_aus_ha': kopf is not None, 'namen_allein': w.allein, 'luecken_n': sum(len(e['luecken']) for e in lu.values()),
            'abgebrochen_n': sum(len(e['abgebrochen']) for e in lu.values())}
    pk.dazu('UEBERSICHT.txt', uebersicht(info, lu, fa, pk.fehlt).encode('utf-8'), 'uebersicht', '', jetzt, pflicht=True)
    pk.dazu('FEHLT.txt', ('\n'.join(pk.fehlt) + '\n' if pk.fehlt else 'nichts\n').encode('utf-8'), 'fehlt', '', jetzt, pflicht=True)
    idx = 'pfad\tbytes\tmd5\tart\tquelle\n' + ''.join('%s\t%d\t%s\t%s\t%s\n' % x for x in pk.index)
    pk.dazu('INDEX.tsv', idx.encode('utf-8'), 'index', '', jetzt, pflicht=True)
    pk.dazu('MD5SUMS', ''.join('%s  %s\n' % (x[2], x[0]) for x in pk.index).encode('utf-8'), 'md5', '', jetzt, pflicht=True)
    b = pk.schliessen()
    info['bytes'] = len(b)
    info['roh_bytes'] = pk.roh
    if isinstance(info['stellt'], dict):   # im Kopf der Antwort (hoechstens 3000 Zeichen) nur die Zahl
        info['stellt'] = sum(info['stellt'].values())
    info['glieder'] = len(pk.index)
    return b, info


def uebersicht(info, lu, fa, fehlt):
    """Klartext oben im Paket: Zeitraum, Fassungen, Luecken, Fehler je Quelle."""
    z = ['DEWO Energiesteuerung -- Protokoll der App (%s)' % VERSION, '',
         'Zeitraum: %s bis %s%s' % (info['von'], info['bis'], ' (alles)' if info['tage'] is None else ' (%s Tage)' % info['tage']),
         'Protokoll-Tage: %d, Quellen: %s' % (info['protokoll_tage'], ', '.join(info['quellen']) or '-'),
         'App-Starts im Zeitraum: %s' % (', '.join(info['app_starts']) or 'keine'),
         'Verstellt hat die App: %s' % (
             ('nicht bekannt' if info['stellt'] is None else ', '.join('%s %d mal' % x for x in info['stellt'].items()) or
              ('nichts gefunden' if info['stellt_fehlt'] else 'nichts'))
             + (' (erster Eintrag %s)' % info['stellt_ab'] if info['stellt_ab'] else '')
             + (' -- NICHT VOLLSTAENDIG, siehe FEHLT.txt' if info['stellt_fehlt'] else '')),
         'Geschwaerzte Stellen: %d . herausgenommene Dateien (Geheimnis gefunden): %d' % (info['geschwaerzt'], info['herausgenommen']),
         ('Zum Weitergeben: Personen heissen Nutzer 1, Nutzer 2, ..., der Standort steht nur auf rund 10 km genau (%d Stellen ersetzt)'
          if info['namen_aus_ha'] else 'VOR DEM WEITERGEBEN DURCHSEHEN: Namen koennen noch darin stehen, die Integration ist aelter als die App (%d Stellen ersetzt)')
         % info['namen_ersetzt'] + _w.allein_satz(info['namen_allein'])]
    if info.get('autos'):
        z.append('Enthalten sind auch die Zeiten, zu denen ein Auto an der Wallbox steckte oder fehlte. Daran laesst sich erkennen, wann jemand unterwegs ist.')
    z.append('')
    wichtig = [x for x in fa if x[1] != '-' and (x[0].endswith(('start.py', 'motor.py', 'verteiler.py', 'waechter.py', 'treiber_geraet.py', 'protokoll.py'))
                                                 or '/kette/' not in '/' + x[0])][:25]
    z.append('Fassungen (Auszug; alle mit md5 in FASSUNGEN.tsv):')
    for x in wichtig:
        z.append('  %-40s %-28s %s' % (x[0][-40:], x[1][:28], x[2][:8]))
    z += ['', 'Laeufe je Quelle (Luecken = laenger als %.1f x das uebliche Intervall, mind. %d min):' % (TAKT_LUECKE_FAKTOR, LUECKE_MIN_S // 60)]
    z.append('  %-22s %7s %9s %6s %6s %8s %7s' % ('Quelle', 'Laeufe', 'Takt min', 'Luecken', 'abgebr', 'rc!=0', 'Fehler'))
    for q, e in sorted(lu.items()):
        z.append('  %-22s %7d %9s %6d %6d %8d %7d' % (q[:22], e['laeufe'], '%.1f' % (e['intervall_s'] / 60.0) if e['intervall_s'] else '-',
                                                     len(e['luecken']), len(e['abgebrochen']), e['rc_nicht_0'], e['fehlerzeilen']))
    for q, e in sorted(lu.items()):
        for l_ in e['luecken'][:10]:
            z.append('  LUECKE %-15s %s bis %s (%s min%s)' % (q[:15], l_['von'], l_['bis'], l_['min'],
                                                            ', Neustart ' + ', '.join(l_['neustart']) if l_['neustart'] else ''))
        for a in e['abgebrochen'][:10]:
            z.append('  ABGEBROCHEN %-10s Lauf %s ab %s (kein Ende im Protokoll)' % (q[:10], a['lauf'], a['start']))
    z += ['', 'Was fehlt (FEHLT.txt): %s' % ('nichts' if not fehlt else '%d Zeilen, erste: %s' % (len(fehlt), fehlt[0][:140])), '',
          'Aufbau: protokoll/<Quelle>/<Tag>.log (Zeile = Zeit Lauf-ID Text) . daten/ (Zustaende, Plaene, Lauf-Logs, Standort) . mitschnitt/ .',
          'stellt/<Stellweg>.jsonl (was die App verstellt hat: wann, vorher, gesetzt, zurueckgelesen, warum) .',
          'zustand/ (Motor) . FASSUNGEN.tsv . LUECKEN.json . INDEX.tsv . MD5SUMS']
    return '\n'.join(z) + '\n'
