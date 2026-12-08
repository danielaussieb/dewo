# -*- coding: utf-8 -*-
"""Pruefstand alt gegen neu (REGELN §11.90 e, UMBAU_ZIELBILD §5).

Ein Umzug oder Griff gilt erst, wenn alter und neuer Job auf denselben Eingaben gleich rechnen -- ueber die ganze Kette
(Abfrage -> Rechnung -> Aufruf -> Datei), jede Antwort einmal festgelegt und beiden gegeben -- und jeder Mutant beisst.

  HAAttrappe(welt)   HTTP auf 127.0.0.1 wie HA: /api/config, /api/states[/<eid>], /api/services/<d>/<s>, /api/template,
                     /api/history/period/<start> (end_time wird wie bei HA gelesen: '+' ist ein Leerzeichen -> 400), dazu
                     fremde Pfade (Open-Meteo ...). Jeder Aufruf wird aufgezeichnet (Methode, Pfad, Koerper, Auth, Art).
  lauf(...)          startet ein Skript in einer Kapsel (eigener Prozess) -- siehe KAPSEL. -> rc, stdout, stderr, Aufrufe,
                     Zeitgrenzen, Dateien
  vergleiche(...)    nach benannten Normierungen (gewollte Textabweichungen, REGELN_TECHNIK §11.57).
  pruefe(...)        Szenarien x (alt, neu) + Mutanten -> Bericht; rc 0 nur, wenn alles gleich bzw. wie benannt abweicht und
                     jeder Mutant beisst. Eine gewollte Verhaltensaenderung ist ein Szenario mit benannter Abweichung: es
                     MUSS verschieden sein, und seine Soll-Pruefung muss bestehen.
  netzsperre()       dieselbe Netzregel im eigenen Prozess (fuer Selbsttests, die Jobs gegen die Attrappe fahren).

Die Kapsel ist ein Zaun gegen Versehen auf Python-Ebene, keine Sandbox: sie faengt open/os.*/socket/subprocess ab, nicht
io.FileIO, ctypes oder C-Erweiterungen. Die Prueflinge sind unsere eigenen Jobs; was sie anders anfassen, scheitert laut
oder taucht im Vergleich auf. Auf LXC 107 laufen InfluxDB (8086) und Kuma (3001) auf 127.0.0.1 -- darum gilt die Freigabe
nur fuer die Ports der Attrappen, nicht fuer 127.0.0.1 an sich (Pruefbefund W2, 15.10.).
Die Attrappe traegt nie zugangsdatenaehnliche Werte (REGELN_TECHNIK §7.3): Token 'attrappe'.
"""
import contextlib
import copy
import datetime as _dt
import hashlib
import http.server
import inspect
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import urllib.parse

TOKEN = ('attrappe')
PRAEFIX = 'pruefstand_'
HOME_VIRTUELL = '/root'           # das HOME, das der Pruefling sieht (wie auf LXC 107); physisch ein Temp-Ordner
LOOPBACK = ('127.0.0.1', 'localhost', '::1')
PROXY_VARIABLEN = ('http_proxy', 'https_proxy', 'all_proxy', 'no_proxy', 'HTTP_PROXY', 'HTTPS_PROXY', 'ALL_PROXY',
                   'NO_PROXY')
ATTRAPPEN_PORTS = set()           # Ports der laufenden HA-Attrappen dieses Prozesses (netzsperre gibt nur sie frei)

KAPSEL = r'''# Kapsel des Pruefstands (basis.pruefstand) -- laeuft vor dem Pruefling im selben Prozess
import builtins, io, json, os, runpy, socket, subprocess, sys
_cfg = json.loads(os.environ.pop('PRUEFSTAND_KAPSEL'))
for _k in ('http_proxy', 'https_proxy', 'all_proxy', 'no_proxy', 'HTTP_PROXY', 'HTTPS_PROXY', 'ALL_PROXY', 'NO_PROXY'):
    os.environ.pop(_k, None)
# ---- Netz: Namen nur loopback; Verbindungen nur zu 127.0.0.1/::1 UND nur zu den freigegebenen Ports (Attrappe, toter Port)
_namen = ('127.0.0.1', 'localhost', '::1')
_ports = set(_cfg.get('ports') or ())
def _name_ok(h):
    h = h.decode() if isinstance(h, bytes) else h
    return h is None or h in _namen
def _adr_ok(sock, adr):
    if sock.family not in (socket.AF_INET, socket.AF_INET6):
        return True
    return isinstance(adr, tuple) and adr[0] in ('127.0.0.1', '::1', 'localhost') and adr[1] in _ports
_gai = socket.getaddrinfo
def _getaddrinfo(host, *a, **k):
    if not _name_ok(host):
        raise OSError('PRUEFSTAND: Netz gesperrt (%s)' % (host,))
    return _gai(host, *a, **k)
socket.getaddrinfo = _getaddrinfo
for _n in ('gethostbyname', 'gethostbyname_ex', 'gethostbyaddr'):
    setattr(socket, _n, (lambda f: (lambda h: f(h) if _name_ok(h) else (_ for _ in ()).throw(
        OSError('PRUEFSTAND: Netz gesperrt (%s)' % (h,)))))(getattr(socket, _n)))
_gni = socket.getnameinfo
def _getnameinfo(adr, *a, **k):
    if not _name_ok(adr[0]):
        raise OSError('PRUEFSTAND: Netz gesperrt (%s)' % (adr[0],))
    return _gni(adr, *a, **k)
socket.getnameinfo = _getnameinfo
_con, _sto, _smg = socket.socket.connect, socket.socket.sendto, socket.socket.sendmsg
def _connect(self, adr):
    if not _adr_ok(self, adr):
        raise OSError('PRUEFSTAND: Netz gesperrt (%s)' % (adr,))
    return _con(self, adr)
def _sendto(self, daten, *a):
    if not _adr_ok(self, a[-1]):
        raise OSError('PRUEFSTAND: Netz gesperrt (%s)' % (a[-1],))
    return _sto(self, daten, *a)
def _sendmsg(self, puffer, *a):
    if len(a) >= 3 and a[2] is not None and not _adr_ok(self, a[2]):
        raise OSError('PRUEFSTAND: Netz gesperrt (%s)' % (a[2],))
    return _smg(self, puffer, *a)
socket.socket.connect = _connect
# eigene Hoerer des Prueflings (paho baut sich ein socketpair ueber 127.0.0.1) duerfen angesprochen werden (V3)
_lis = socket.socket.listen
def _listen(self, *a):
    r = _lis(self, *a)
    try:
        _ports.add(self.getsockname()[1])
    except OSError:
        pass
    return r
socket.socket.listen = _listen
socket.socket.connect_ex = lambda self, adr: _connect(self, adr) or 0
socket.socket.sendto = _sendto
socket.socket.sendmsg = _sendmsg
if _cfg.get('host'):
    socket.gethostname = lambda: _cfg['host']
# ---- Prozesse: gesperrt (ein Werkzeug-Aufruf wird spaeter als Attrappe gestellt, nie echt gestartet)
def _kein_prozess(*a, **k):
    raise PermissionError('PRUEFSTAND: subprocess gesperrt')
subprocess.Popen.__init__ = _kein_prozess
for _n in ('system', 'posix_spawn', 'posix_spawnp', 'execv', 'execve', 'fork', 'forkpty'):
    if hasattr(os, _n):
        setattr(os, _n, _kein_prozess)
# ---- Prozess-Attrappe (V3, b1510f): subprocess.run nach Regeln {enthaelt, rc, aus, err}; jeder Aufruf steht im Protokoll
_prozregeln = _cfg.get('prozesse') or []
_prozlog = []
if _prozregeln:
    def _run(args, *a, **k):
        liste = [str(x) for x in args] if isinstance(args, (list, tuple)) else [str(args)]
        t = ' '.join(liste)
        for _r in _prozregeln:
            if _r['enthaelt'] in t:
                _prozlog.append(liste)
                aus, err = _r.get('aus', ''), _r.get('err', '')
                if not (k.get('text') or k.get('universal_newlines') or k.get('encoding')):
                    aus, err = aus.encode(), err.encode()
                fang = k.get('capture_output')
                return subprocess.CompletedProcess(args, _r.get('rc', 0), aus if (fang or k.get('stdout') is not None) else None,
                                                   err if (fang or k.get('stderr') is not None) else None)
        raise PermissionError('PRUEFSTAND: subprocess gesperrt (%s)' % t[:80])
    subprocess.run = _run
# ---- Uhr
import datetime as _dt, time as _time
_EP = float(_cfg['epoch'])
if _cfg.get('uhr', 'fest') == 'laeuft':
    _m0 = _time.monotonic()
    _jetzt = lambda: _EP + (_time.monotonic() - _m0)
else:
    _jetzt = lambda: _EP
_DT = _dt.datetime
class _Uhr(_DT):
    # fromtimestamp einer Unterklasse verliert in CPython das fold (zweites 02:30 am 25.10.) -- darum ueber _DT
    @classmethod
    def fromtimestamp(cls, t, tz=None):
        b = _DT.fromtimestamp(t, tz)
        return cls(b.year, b.month, b.day, b.hour, b.minute, b.second, b.microsecond, b.tzinfo, fold=b.fold)
    @classmethod
    def now(cls, tz=None):
        return cls.fromtimestamp(_jetzt(), tz)
    @classmethod
    def utcnow(cls):
        b = _DT.fromtimestamp(_jetzt(), _dt.timezone.utc)
        return cls(b.year, b.month, b.day, b.hour, b.minute, b.second, b.microsecond)
    @classmethod
    def today(cls):
        return cls.now()
_dt.datetime = _Uhr
# ---- Zufall: os.urandom fest (Zaehler -> sha256), damit alt und neu dieselben Digest-cnonces senden (b1510e, S3)
import hashlib as _hl
_zz = [0]
def _urandom(n):
    out = b''
    while len(out) < n:
        _zz[0] += 1
        out += _hl.sha256(b'pruefstand %d' % _zz[0]).digest()
    return out[:n]
os.urandom = _urandom
_lt, _gt, _sf = _time.localtime, _time.gmtime, _time.strftime
_time.time = _jetzt
_time.localtime = lambda s=None: _lt(_jetzt() if s is None else s)
_time.gmtime = lambda s=None: _gt(_jetzt() if s is None else s)
_time.strftime = lambda f, t=None: _sf(f, _lt(_jetzt()) if t is None else t)
# ---- Pfade: Weiche (laengster Praefix zuerst; das virtuelle HOME liegt physisch im Temp-Ordner), sonst Verbot
_weiche = sorted((_cfg.get('pfade') or {}).items(), key=lambda kv: -len(kv[0]))
_verboten = tuple(_cfg.get('verboten') or ())
def _p(x):
    # normieren (bytes, relativ, mehrfache /), dann die Weiche (laengster Praefix), dann das Verbot
    if isinstance(x, int):
        return x
    try:
        s = os.fspath(x)
    except TypeError:
        return x
    b = isinstance(s, bytes)
    t = os.fsdecode(s) if b else s
    a = '/' + os.path.abspath(t).lstrip('/')
    for alt, neu in _weiche:
        if a == alt or a.startswith(alt.rstrip('/') + '/'):
            r = neu + a[len(alt):]
            return os.fsencode(r) if b else r
    for v in _verboten:
        if a == v.rstrip('/') or a.startswith(v.rstrip('/') + '/'):
            raise PermissionError('PRUEFSTAND: verbotener Pfad %s' % t)
    return x
_PFAD_SCHLUESSEL = ('file', 'path', 'src', 'dst', 'name', 'database')
def _huelle(f, n=1):
    # Pfad-Argumente (auch als Schluesselwort) umlenken; ein OSError nennt den Pfad, den der Pruefling gab
    def w(*a, **k):
        a = list(a)
        paare = []
        for i in range(min(n, len(a))):
            neu = _p(a[i])
            paare.append((a[i], neu))
            a[i] = neu
        for s in _PFAD_SCHLUESSEL:
            if s in k:
                neu = _p(k[s])
                paare.append((k[s], neu))
                k[s] = neu
        try:
            return f(*a, **k)
        except OSError as e:
            for orig, neu in paare:
                if neu is not orig:
                    if getattr(e, 'filename', None) == neu:
                        e.filename = os.fspath(orig)
                    if getattr(e, 'filename2', None) == neu:
                        e.filename2 = os.fspath(orig)
            raise
    return w
_open = builtins.open
builtins.open = io.open = _huelle(_open)
class _FileIO(io.FileIO):
    def __init__(self, name, *a, **k):
        super().__init__(_p(name), *a, **k)
io.FileIO = _FileIO
try:
    import sqlite3 as _sq
    _sq.connect = _huelle(_sq.connect)
except Exception:
    pass
for _n in ('exists', 'lexists', 'isfile', 'isdir', 'islink', 'getsize', 'getmtime'):
    setattr(os.path, _n, _huelle(getattr(os.path, _n)))
for _n in ('stat', 'lstat', 'open', 'listdir', 'scandir', 'remove', 'unlink', 'mkdir', 'makedirs', 'rmdir', 'chmod',
           'access', 'utime', 'truncate', 'chdir', 'chown', 'readlink', 'symlink', 'link'):
    setattr(os, _n, _huelle(getattr(os, _n)))
for _n in ('replace', 'rename'):
    setattr(os, _n, _huelle(getattr(os, _n), 2))
# ---- Zeitgrenze je Verbindung (wird verglichen)
_netz = []
_cc = socket.create_connection
def _create_connection(adr, *a, **k):
    t = a[0] if a else k.get('timeout', socket._GLOBAL_DEFAULT_TIMEOUT)
    _netz.append(None if t is socket._GLOBAL_DEFAULT_TIMEOUT else t)
    return _cc(adr, *a, **k)
socket.create_connection = _create_connection
if _cfg.get('netzlog'):
    import atexit
    def _netz_schreiben():
        with _open(_cfg['netzlog'], 'w') as f:
            json.dump(_netz, f)
    atexit.register(_netz_schreiben)
# ---- URL-Weiche
_urls = _cfg.get('urls') or {}
def _u(s):
    for alt, neu in _urls.items():
        if s.startswith(alt):
            return neu + s[len(alt):]
    return s
import urllib.request as _ur
_uo = _ur.urlopen
def _urlopen(u, *a, **k):
    if isinstance(u, str):
        u = _u(u)
    else:
        u.full_url = _u(u.full_url)
    return _uo(u, *a, **k)
_ur.urlopen = _urlopen
try:
    import requests.sessions as _rs
    _rq = _rs.Session.request
    def _request(self, method, url, *a, **k):
        _netz.append(k.get('timeout'))          # requests (urllib3) baut seine Verbindung ohne socket.create_connection
        return _rq(self, method, _u(url), *a, **k)
    _rs.Session.request = _request
except Exception:
    pass
if _cfg.get('prozlog'):
    import atexit
    def _proz_schreiben():
        with _open(_cfg['prozlog'], 'w') as f:
            json.dump(_prozlog, f)
    atexit.register(_proz_schreiben)
_skript = _cfg['skript']
sys.argv = [_skript] + list(_cfg.get('args') or [])
sys.path[0] = os.path.dirname(os.path.abspath(_skript))
runpy.run_path(_skript, run_name='__main__')
'''


# ------------------------------------------------------------------------------------------------ HA-Attrappe

class HAAttrappe:
    """welt = {'konfig': {...}, 'zustaende': {eid: {'state':..,'attributes':{..}}}, 'verlauf': {eid: [..]},
    'fremd': {pfad_praefix: {'json': obj} | {'text': str, 'art': ..} | {'status': 503} | callable(methode, pfad, query,
    koerper, kopfzeilen) -> (status, bytes, art[, {kopf: wert}])}, 'stoerung': {'POST /api/states/sensor.x': 500 | 'abbruch'}, 'vorlage': ''}"""

    def __init__(self, welt=None):
        self.welt = copy.deepcopy(welt or {})
        self.welt.setdefault('zustaende', {})
        self.aufrufe = []
        self._srv = None
        self.url = None
        self.port = None

    def __enter__(self):
        return self.start()

    def __exit__(self, *a):
        self.stop()

    def start(self):
        att = self

        class H(http.server.BaseHTTPRequestHandler):
            protocol_version = 'HTTP/1.1'

            def log_message(self, *a):
                pass

            def _antwort(self, status, koerper=b'', art='application/json', kopf=None):
                if isinstance(koerper, str):
                    koerper = koerper.encode('utf-8')
                self.send_response(status)
                for kk, kv in (kopf or {}).items():
                    self.send_header(kk, kv)
                self.send_header('Content-Type', art)
                self.send_header('Content-Length', str(len(koerper)))
                self.end_headers()
                self.wfile.write(koerper)

            def _fehler(self, status):
                text = {400: 'Bad Request', 401: 'Unauthorized', 404: 'Not Found', 500: 'Internal Server Error',
                        503: 'Service Unavailable'}.get(status, 'Fehler')
                k = ('{"message": "%s"}' % text).encode()
                self.send_response(status, text)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Content-Length', str(len(k)))
                self.end_headers()
                self.wfile.write(k)

            def _bearbeite(self, methode):
                n = int(self.headers.get('Content-Length') or 0)
                roh = self.rfile.read(n) if n else b''
                att.aufrufe.append({'methode': methode, 'pfad': self.path, 'koerper': roh.decode('utf-8', 'replace'),
                                    'auth': self.headers.get('Authorization', ''),
                                    'art': self.headers.get('Content-Type', '')})
                teile = urllib.parse.urlsplit(self.path)
                pfad, query = teile.path, teile.query
                w = att.welt
                st = (w.get('stoerung') or {}).get('%s %s' % (methode, pfad))
                if st == 'abbruch':                     # Verbindung ohne Antwort schliessen (Client: RemoteDisconnected)
                    self.close_connection = True
                    return None
                if st:
                    return self._fehler(st)
                for praefix, spez in (w.get('fremd') or {}).items():
                    if pfad.startswith(praefix):
                        if callable(spez):
                            try:                            # 4 Argumente (S1) oder 5 (mit den Kopfzeilen der Anfrage)
                                n_arg = len(inspect.signature(spez).parameters)
                            except (TypeError, ValueError):
                                n_arg = 4
                            r = spez(methode, pfad, query, roh, dict(self.headers)) if n_arg >= 5 else \
                                spez(methode, pfad, query, roh)
                            s, k, a = r[0], r[1], r[2]
                            if len(r) > 3:                  # Antwort mit eigenen Kopfzeilen (z. B. 401 + Digest)
                                return self._antwort(s, k, a, r[3])
                            return self._antwort(s, k, a) if s == 200 else self._fehler(s)
                        if spez.get('status', 200) != 200:
                            return self._fehler(spez['status'])
                        if 'text' in spez:
                            return self._antwort(200, spez['text'], spez.get('art', 'text/plain'))
                        return self._antwort(200, json.dumps(spez.get('json')))
                if not self.headers.get('Authorization', '').startswith('Bearer '):
                    return self._fehler(401)
                if pfad == '/api/config' and methode == 'GET':
                    return self._antwort(200, json.dumps(w['konfig'])) if 'konfig' in w else self._fehler(404)
                if pfad == '/api/states' and methode == 'GET':
                    return self._antwort(200, json.dumps([dict(z, entity_id=e) for e, z in w['zustaende'].items()]))
                if pfad.startswith('/api/states/'):
                    eid = pfad[len('/api/states/'):]
                    if methode == 'GET':
                        z = w['zustaende'].get(eid)
                        return self._antwort(200, json.dumps(dict(z, entity_id=eid))) if z is not None else self._fehler(404)
                    if methode == 'DELETE':
                        return self._antwort(200, '{}') if w['zustaende'].pop(eid, None) is not None else self._fehler(404)
                    try:
                        d = json.loads(roh.decode('utf-8'))
                    except ValueError:
                        return self._fehler(400)
                    neu = eid not in w['zustaende']
                    w['zustaende'][eid] = {'state': str(d.get('state')), 'attributes': d.get('attributes') or {}}
                    return self._antwort(201 if neu else 200, json.dumps(dict(w['zustaende'][eid], entity_id=eid)))
                if pfad.startswith('/api/services/') and methode == 'POST':
                    dom, _, dienst = pfad[len('/api/services/'):].partition('/')
                    try:
                        d = json.loads(roh.decode('utf-8') or '{}')
                    except ValueError:
                        return self._fehler(400)
                    eid = d.get('entity_id')
                    if isinstance(eid, str) and dienst in ('set_value', 'select_option'):
                        wert = d.get('value', d.get('option'))
                        w['zustaende'].setdefault(eid, {'state': '', 'attributes': {}})['state'] = str(wert)
                    elif isinstance(eid, str) and dienst in ('turn_on', 'turn_off'):
                        w['zustaende'].setdefault(eid, {'state': '', 'attributes': {}})['state'] = dienst[5:]
                    return self._antwort(200, '[]')
                if pfad == '/api/template' and methode == 'POST':
                    return self._antwort(200, w.get('vorlage', ''), 'text/plain')
                if pfad.startswith('/api/history/period/') and methode == 'GET':
                    q = urllib.parse.parse_qs(query, keep_blank_values=True)    # wie HA: '+' -> Leerzeichen
                    try:
                        _dt.datetime.fromisoformat(urllib.parse.unquote(pfad[len('/api/history/period/'):]))
                        if 'end_time' in q:
                            _dt.datetime.fromisoformat(q['end_time'][0])
                    except ValueError:
                        return self._fehler(400)
                    eids = (q.get('filter_entity_id') or [''])[0].split(',')
                    return self._antwort(200, json.dumps([w.get('verlauf', {}).get(e, []) for e in eids if e]))
                return self._fehler(404)

            def do_GET(self):
                self._bearbeite('GET')

            def do_POST(self):
                self._bearbeite('POST')

            def do_DELETE(self):
                self._bearbeite('DELETE')

        self._srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H)
        self._srv.daemon_threads = True
        self.port = self._srv.server_address[1]
        ATTRAPPEN_PORTS.add(self.port)
        threading.Thread(target=self._srv.serve_forever, kwargs={'poll_interval': 0.05}, daemon=True).start()
        self.url = 'http://127.0.0.1:%d' % self.port
        return self

    def stop(self):
        if self._srv:
            self._srv.shutdown()
            self._srv.server_close()
            self._srv = None
            ATTRAPPEN_PORTS.discard(self.port)


# ------------------------------------------------------------------------------------------------ MQTT-Attrappe (V3)

class MqttAttrappe:
    """MQTT 3.1.1 auf 127.0.0.1: CONNECT -> CONNACK, PUBLISH (QoS 0/1, PUBACK), PINGREQ -> PINGRESP, DISCONNECT.
    nachrichten: [(topic, payload_text, retain, qos)] in Eingangsreihenfolge; connects: [(client_id, user)] -- nie ein
    Passwort."""

    def __init__(self):
        self.nachrichten = []
        self.connects = []
        self.port = None
        self._srv = None
        self._offen = 0
        self._sperre = threading.Lock()

    def start(self):
        att = self
        import socketserver

        class H(socketserver.BaseRequestHandler):
            def handle(self):
                s = self.request
                s.settimeout(30)
                with att._sperre:
                    att._offen += 1
                try:
                    while True:
                        k = _lies(s, 1)
                        if not k:
                            return
                        art, flags = k[0] >> 4, k[0] & 15
                        n, mul = 0, 1
                        while True:
                            b = _lies(s, 1)
                            if not b:
                                return
                            n += (b[0] & 127) * mul
                            mul *= 128
                            if not b[0] & 128:
                                break
                        rumpf = _lies(s, n) if n else b''
                        if art == 1:
                            i = 2 + int.from_bytes(rumpf[0:2], 'big') + 4      # Protokollname, Ebene, Flags, Keepalive
                            cf = rumpf[i - 3]
                            lc = int.from_bytes(rumpf[i:i + 2], 'big')
                            cid = rumpf[i + 2:i + 2 + lc].decode('utf-8', 'replace')
                            j = i + 2 + lc
                            user = ''
                            if cf & 4:                                         # Will
                                for _ in range(2):
                                    j += 2 + int.from_bytes(rumpf[j:j + 2], 'big')
                            if cf & 128:
                                lu = int.from_bytes(rumpf[j:j + 2], 'big')
                                user = rumpf[j + 2:j + 2 + lu].decode('utf-8', 'replace')
                            att.connects.append((cid, user))
                            s.sendall(b'\x20\x02\x00\x00')
                        elif art == 3:
                            qos = (flags >> 1) & 3
                            lt = int.from_bytes(rumpf[0:2], 'big')
                            topic = rumpf[2:2 + lt].decode('utf-8', 'replace')
                            j = 2 + lt
                            pid = None
                            if qos:
                                pid = rumpf[j:j + 2]
                                j += 2
                            att.nachrichten.append((topic, rumpf[j:].decode('utf-8', 'replace'), bool(flags & 1), qos))
                            if qos == 1:
                                s.sendall(b'\x40\x02' + pid)
                        elif art == 12:
                            s.sendall(b'\xd0\x00')
                        elif art == 14:
                            return
                except OSError:
                    return
                finally:
                    with att._sperre:
                        att._offen -= 1

        def _lies(s, n):
            b = b''
            while len(b) < n:
                t = s.recv(n - len(b))
                if not t:
                    return b
                b += t
            return b

        class Srv(socketserver.ThreadingTCPServer):
            daemon_threads = True
            allow_reuse_address = True
        self._srv = Srv(('127.0.0.1', 0), H)
        self.port = self._srv.server_address[1]
        ATTRAPPEN_PORTS.add(self.port)
        threading.Thread(target=self._srv.serve_forever, kwargs={'poll_interval': 0.05}, daemon=True).start()
        return self

    def warte_ruhe(self, max_s=3.0):
        import time as _t
        t0 = _t.time()
        while self._offen and _t.time() - t0 < max_s:
            _t.sleep(0.05)

    def stop(self):
        if self._srv:
            self._srv.shutdown()
            self._srv.server_close()
            ATTRAPPEN_PORTS.discard(self.port)
            self._srv = None


# ------------------------------------------------------------------------------------------------ Netzsperre im Prozess

@contextlib.contextmanager
def netzsperre(ports=()):
    """Im eigenen Prozess wie in der Kapsel: Namen nur loopback, Verbindungen nur zu 127.0.0.1/::1 und dort nur zu den
    Ports laufender HA-Attrappen dieses Prozesses (und ports); die Proxy-Variablen sind waehrenddessen leer. Fuer
    Selbsttests, die einen Job gegen die Attrappe fahren: selbst ein Mutant, der den gestellten Zugang verfehlt,
    erreicht weder HA noch Open-Meteo noch einen Dienst auf 127.0.0.1 (InfluxDB, Kuma)."""
    alt = (socket.getaddrinfo, socket.gethostbyname, socket.gethostbyname_ex, socket.socket.connect,
           socket.socket.connect_ex, socket.socket.sendto)
    gai, ghn, ghe, con, cex, sto = alt

    def name_ok(h):
        h = h.decode() if isinstance(h, bytes) else h
        return h is None or h in LOOPBACK

    def adr_ok(sock, adr):
        if sock.family not in (socket.AF_INET, socket.AF_INET6):
            return True
        return isinstance(adr, tuple) and adr[0] in LOOPBACK and (adr[1] in ATTRAPPEN_PORTS or adr[1] in ports)

    def sperre(was):
        raise OSError('PRUEFSTAND: Netz gesperrt (%s)' % (was,))

    def _gai(host, *a, **k):
        return gai(host, *a, **k) if name_ok(host) else sperre(host)

    def _con(self, adr):
        return con(self, adr) if adr_ok(self, adr) else sperre(adr)

    def _cex(self, adr):
        return cex(self, adr) if adr_ok(self, adr) else sperre(adr)

    def _sto(self, daten, *a):
        return sto(self, daten, *a) if adr_ok(self, a[-1]) else sperre(a[-1])
    socket.getaddrinfo = _gai
    socket.gethostbyname = lambda h: ghn(h) if name_ok(h) else sperre(h)
    socket.gethostbyname_ex = lambda h: ghe(h) if name_ok(h) else sperre(h)
    socket.socket.connect, socket.socket.connect_ex, socket.socket.sendto = _con, _cex, _sto
    proxy = {k: os.environ.pop(k) for k in PROXY_VARIABLEN if k in os.environ}
    try:
        yield
    finally:
        (socket.getaddrinfo, socket.gethostbyname, socket.gethostbyname_ex, socket.socket.connect,
         socket.socket.connect_ex, socket.socket.sendto) = alt
        os.environ.update(proxy)


# ------------------------------------------------------------------------------------------------ Lauf in der Kapsel

def _sicher_weg(pfad):
    """loescht nur einen Arbeitsordner des Pruefstands (unter dem Temp-Ordner, Name beginnt mit 'pruefstand_')"""
    p = os.path.realpath(pfad)
    t = os.path.realpath(tempfile.gettempdir())
    teile = os.path.relpath(p, t).split(os.sep)
    if p.startswith(t + os.sep) and teile[0].startswith(PRAEFIX) and '..' not in teile:
        shutil.rmtree(p, ignore_errors=True)
    else:
        raise ValueError('Pruefstand: %s ist kein Arbeitsordner des Pruefstands' % pfad)


def _schnappschuss(wurzel):
    out = {}
    for dp, dn, fn in os.walk(wurzel):
        for f in fn:
            p = os.path.join(dp, f)
            with open(p, 'rb') as g:
                b = g.read()
            out[os.path.relpath(p, wurzel)] = (hashlib.md5(b).hexdigest(), b)
    return out


def _freier_port():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    port = s.getsockname()[1]
    s.close()
    return port


def lauf(skript, args=(), zeit=None, welt=None, dateien=None, env=None, host='influxdb', pfade=None, urls=None,
         uhr='fest', timeout=180, python=None, wurzel=None, verboten=None, home=HOME_VIRTUELL, prozesse=None, mqtt=False, mtimes=None):
    """Startet skript in der Kapsel (eigener Prozess, python -B -E -s).
    zeit: zeitzonenbewusstes datetime (eingefrorene Uhr); host: Maschinenname; env: die GANZE Umgebung des Pruefllings
    neben PATH/HOME/TZ/LANG (nichts wird vererbt, keine Proxy-Variablen); dateien: {rel: str|bytes} im HOME;
    home: das HOME, das der Pruefling sieht (Vorgabe /root wie auf LXC 107) -- physisch ein Temp-Ordner, jeder Pfad
    darunter wird umgelenkt, Fehlertexte nennen den virtuellen Pfad; pfade: weitere Weichen {absolut: '{HOME}/...'};
    urls: {praefix: '{HA}...'}; verboten: Pfad-Praefixe, die laut scheitern (Vorgabe: das echte HOME des Pruefstands --
    die Weiche hat Vorrang, ein Pfad an ihr vorbei scheitert). Prozesse sind immer gesperrt.
    Netz: nur 127.0.0.1 zu den Ports der Attrappe und des toten Ports. Platzhalter: {HA} = URL der Attrappe, {HOME} =
    physisches HOME, {TOT} = URL auf einen geschlossenen Port. wurzel: fester Arbeitsordner (alt und neu gleich).
    -> {'rc', 'aus', 'err', 'aufrufe', 'zeitgrenzen': [s je Verbindung], 'dateien': {rel: (md5, bytes)} geaendert/neu,
        'geloescht': [rel]}
    V3 (b1510f): prozesse=[{'enthaelt': text, 'rc': n, 'aus': text, 'err': text}] -- subprocess.run eines passenden
    Aufrufs bekommt diese Antwort, jeder Aufruf steht in 'prozesse' des Ergebnisses; mqtt=True startet eine MQTT-Attrappe
    (Platzhalter {MQTT_PORT}), jede Nachricht steht in 'mqtt' als [topic, payload, retain, qos], die Anmeldungen in
    'mqtt_user'; mtimes={rel: datetime} setzt
    die Aenderungszeit gestellter Dateien (relativ zur eingefrorenen Uhr, z. B. das Alter einer Plan-Datei)."""
    zeit = zeit or _dt.datetime(2026, 10, 15, 9, 31, 0).astimezone()
    if wurzel:
        if os.path.exists(wurzel):
            _sicher_weg(wurzel)
        os.makedirs(wurzel)
        werk = wurzel
    else:
        werk = tempfile.mkdtemp(prefix=PRAEFIX)
    phys = os.path.join(werk, 'home')
    if os.path.realpath(phys).startswith(home.rstrip('/') + '/'):
        raise ValueError('Pruefstand: der Temp-Ordner liegt im virtuellen HOME %s' % home)
    os.makedirs(phys)
    kapsel = os.path.join(werk, 'kapsel.py')
    netzlog = os.path.join(werk, 'netz.json')
    prozlog = os.path.join(werk, 'prozesse.json')
    with open(kapsel, 'w', encoding='utf-8') as f:
        f.write(KAPSEL)
    if verboten is None:
        verboten = [os.path.expanduser('~').rstrip('/') + '/']
    tot_port = _freier_port()
    tot = 'http://127.0.0.1:%d' % tot_port
    mq = MqttAttrappe().start() if mqtt else None
    try:
        with HAAttrappe(welt) as ha:
            def ers(s):
                s = s.replace('{HA}', ha.url).replace('{HOME}', phys).replace('{TOT}', tot)
                return s.replace('{MQTT_PORT}', str(mq.port)) if mq else s

            def zurueck(s):
                return s.replace(ha.url, '{HA}').replace(phys, '{HOME}').replace(tot, '{TOT}')
            for rel, inhalt in (dateien or {}).items():
                p = os.path.join(phys, rel)
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p, 'wb') as g:
                    g.write(inhalt if isinstance(inhalt, bytes) else ers(inhalt).encode('utf-8'))
            for rel, t in (mtimes or {}).items():
                os.utime(os.path.join(phys, rel), (t.timestamp(), t.timestamp()))
            vorher = _schnappschuss(phys)
            umg = {'PATH': '/usr/local/bin:/usr/bin:/bin', 'HOME': home, 'TZ': 'Europe/Berlin', 'LANG': 'C.UTF-8',
                   'LC_ALL': 'C.UTF-8'}
            umg.update({k: ers(v) for k, v in (env or {}).items()})
            weichen = {home: phys}
            weichen.update({k: ers(v) for k, v in (pfade or {}).items()})
            umg['PRUEFSTAND_KAPSEL'] = json.dumps({'skript': os.path.abspath(skript), 'args': list(args),
                                                   'epoch': zeit.timestamp(), 'host': host, 'uhr': uhr,
                                                   'netzlog': netzlog, 'verboten': list(verboten),
                                                   'ports': [ha.port, tot_port] + ([mq.port] if mq else []),
                                                   'prozesse': prozesse or [], 'prozlog': prozlog,
                                                   'pfade': weichen,
                                                   'urls': {k: ers(v) for k, v in (urls or {}).items()}})
            try:
                p = subprocess.run([python or sys.executable, '-B', '-E', '-s', kapsel], env=umg, cwd=phys,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
                rc, aus, err = p.returncode, p.stdout.decode('utf-8', 'replace'), p.stderr.decode('utf-8', 'replace')
            except subprocess.TimeoutExpired:
                rc, aus, err = 'TIMEOUT', '', ''
            aufrufe = [dict(c, pfad=zurueck(c['pfad']), koerper=zurueck(c['koerper'])) for c in ha.aufrufe]
            aus, err = zurueck(aus), zurueck(err)
            nachher = _schnappschuss(phys)
        zeitgrenzen = None
        if os.path.exists(netzlog):
            with open(netzlog, encoding='utf-8') as f:
                zeitgrenzen = json.load(f)
        proz = None
        if os.path.exists(prozlog):
            with open(prozlog, encoding='utf-8') as f:
                proz = [[zurueck(x) for x in a] for a in json.load(f)]
        erg = {'rc': rc, 'aus': aus, 'err': err, 'aufrufe': aufrufe, 'zeitgrenzen': zeitgrenzen,
               'dateien': {r: v for r, v in nachher.items() if vorher.get(r, (None,))[0] != v[0]},
               'geloescht': sorted(r for r in vorher if r not in nachher), 'prozesse': proz}
        if mq:
            mq.warte_ruhe()
            erg['mqtt'] = [list(x) for x in mq.nachrichten]
            erg['mqtt_user'] = [u for _, u in mq.connects]
        return erg
    finally:
        if mq:
            mq.stop()
        _sicher_weg(werk)


# ------------------------------------------------------------------------------------------------ Vergleich

def traceback_rahmen(text):
    """Normierung: ein Traceback-Block wird auf Kopf + letzte Zeile gekuerzt (Rahmen und Zeilennummern sind Bauform)"""
    out, im = [], False
    for z in text.split('\n'):
        if z.startswith('Traceback (most recent call last):'):
            im = True
            out.append(z)
            continue
        if im and (z.startswith('  ') or z.strip() == '' or set(z.strip()) <= set('^~')):
            continue
        im = False
        out.append(z)
    return '\n'.join(out)


def _norm(text, normierungen):
    for name, fn in normierungen:
        text = fn(text)
    return text


def vergleiche(alt, neu, normierungen=()):
    """-> Liste der Unterschiede (leer = gleich). Normierungen [(name, fn(text)->text)] gelten fuer beide Seiten."""
    u = []

    def n(t):
        return _norm(t, normierungen)
    if alt['rc'] != neu['rc']:
        u.append('rc %s statt %s' % (neu['rc'], alt['rc']))
    if n(alt['aus']) != n(neu['aus']):
        u.append('stdout %s' % _erster_unterschied(n(alt['aus']), n(neu['aus'])))
    if n(alt['err']) != n(neu['err']):
        u.append('stderr %s' % _erster_unterschied(n(alt['err']), n(neu['err'])))
    aa = [(c['methode'], n(c['pfad']), n(c['koerper']), c['auth'], c['art']) for c in alt['aufrufe']]
    na = [(c['methode'], n(c['pfad']), n(c['koerper']), c['auth'], c['art']) for c in neu['aufrufe']]
    if aa != na:
        if len(aa) != len(na):
            u.append('Aufrufe: %d statt %d (%s)' % (len(na), len(aa), [x[:2] for x in na][:6]))
        else:
            for i, (x, y) in enumerate(zip(aa, na)):
                if x != y:
                    u.append('Aufruf %d %s %s: %s' % (i + 1, y[0], y[1][:60],
                                                      _erster_unterschied(' '.join(x), ' '.join(y))))
                    break
    if alt.get('zeitgrenzen') != neu.get('zeitgrenzen'):
        u.append('Zeitgrenzen %s statt %s' % (neu.get('zeitgrenzen'), alt.get('zeitgrenzen')))
    if sorted(alt['dateien']) != sorted(neu['dateien']):
        u.append('Dateien geschrieben: %s statt %s' % (sorted(neu['dateien']), sorted(alt['dateien'])))
    else:
        for r in sorted(alt['dateien']):
            if n(alt['dateien'][r][1].decode('utf-8', 'replace')) != n(neu['dateien'][r][1].decode('utf-8', 'replace')):
                u.append('Datei %s ungleich' % r)
    if alt['geloescht'] != neu['geloescht']:
        u.append('geloescht %s statt %s' % (neu['geloescht'], alt['geloescht']))
    if alt.get('prozesse') != neu.get('prozesse'):
        u.append('Prozesse %s statt %s' % (str(neu.get('prozesse'))[:120], str(alt.get('prozesse'))[:120]))
    am = [(x[0], n(x[1])) + tuple(x[2:]) for x in (alt.get('mqtt') or [])]
    nm = [(x[0], n(x[1])) + tuple(x[2:]) for x in (neu.get('mqtt') or [])]
    if alt.get('mqtt_user') != neu.get('mqtt_user'):
        u.append('MQTT-Anmeldung %s statt %s' % (neu.get('mqtt_user'), alt.get('mqtt_user')))
    if am != nm:
        if len(am) != len(nm):
            u.append('MQTT: %d statt %d Nachrichten (%s)' % (len(nm), len(am), [x[0] for x in nm][:5]))
        else:
            for x, y in zip(am, nm):
                if x != y:
                    u.append('MQTT %s: %s' % (y[0], _erster_unterschied(str(x), str(y))))
                    break
    return u


def _erster_unterschied(a, b):
    i = 0
    while i < min(len(a), len(b)) and a[i] == b[i]:
        i += 1
    return 'ab Zeichen %d: alt %r / neu %r' % (i, a[max(0, i - 20):i + 40], b[max(0, i - 20):i + 40])


# ------------------------------------------------------------------------------------------------ Pruefen

def pruefe(kennung, alt, neu, szenarien, normierungen=(), mutanten=(), aus=None, python=None):
    """szenarien: [(name, kw)] oder [(name, kw, (abweichung, soll))] -- kw fuer lauf(); soll(ea, en) -> [Problem] prueft
    eine benannte Verhaltensabweichung (das Szenario MUSS verschieden sein). normierungen: [(name, fn)] fuer gewollte
    Textabweichungen; je Normierung wird gezeigt, wo sie gebraucht wurde. mutanten: [(name, alt_text, neu_text)] -- genau
    eine Ersetzung im NEUEN Skript; sie muss in mindestens einem Szenario ein anderes Ergebnis als der neue Job geben.
    -> (rc, zeilen); rc 0 nur bei 0 verschieden und 0 ueberlebenden Mutanten"""
    a = aus or sys.stdout

    def sag(t):
        zeilen.append(t)
        a.write(t + '\n')
        a.flush()
    zeilen = []
    basis = tempfile.mkdtemp(prefix=PRAEFIX)
    wurzel = os.path.join(basis, 'w')
    neu_erg = {}
    gleich, benannt, verschieden = 0, 0, 0
    gebraucht = {name: [] for name, _ in normierungen}
    abw_gesehen = {}
    try:
        for sz in szenarien:
            name, kw = sz[0], sz[1]
            abw = sz[2] if len(sz) > 2 else None
            ea = lauf(alt, python=python, wurzel=wurzel, **kw)
            en = lauf(neu, python=python, wurzel=wurzel, **kw)
            neu_erg[name] = en
            u = vergleiche(ea, en, normierungen)
            if abw is not None:
                abw_name, soll = abw
                abw_gesehen.setdefault(abw_name, [])
                if not u:
                    verschieden += 1
                    sag('  %-30s VERSCHIEDEN  Abweichung %s nicht eingetreten (alt und neu gleich)' % (name, abw_name))
                    continue
                probleme = soll(ea, en)
                if probleme:
                    verschieden += 1
                    sag('  %-30s VERSCHIEDEN  Abweichung %s nicht wie benannt: %s | Diff: %s'
                        % (name, abw_name, ' | '.join(probleme)[:200], ' | '.join(u)[:200]))
                else:
                    benannt += 1
                    abw_gesehen[abw_name].append(name)
                    sag('  %-30s ABWEICHUNG %s wie benannt  (alt rc %s, neu rc %s; Diff: %s)'
                        % (name, abw_name, ea['rc'], en['rc'], ' | '.join(u)[:160]))
                continue
            if u:
                verschieden += 1
                sag('  %-30s VERSCHIEDEN  %s' % (name, ' | '.join(u)[:400]))
                continue
            gleich += 1
            for nn, fn in normierungen:
                if vergleiche(ea, en, [x for x in normierungen if x[0] != nn]):
                    gebraucht[nn].append(name)
            sag('  %-30s gleich  (rc %s, %d Aufrufe, %d Dateien)' % (name, ea['rc'], len(ea['aufrufe']), len(ea['dateien'])))
        for nn, wo in gebraucht.items():
            sag('  Normierung %-19s %s' % (nn, ('gebraucht in ' + ', '.join(wo)) if wo else 'nie gebraucht'))
        for an, wo in abw_gesehen.items():
            sag('  Abweichung %-19s %s' % (an, ('belegt in ' + ', '.join(wo)) if wo else 'NICHT BELEGT'))
        beissen, ueberleben = 0, 0
        with open(neu, encoding='utf-8') as f:
            quelle = f.read()
        for mname, alt_t, neu_t in mutanten:
            if quelle.count(alt_t) != 1:
                ueberleben += 1
                sag('  Mutant %-23s STELLE %d-mal (muss genau einmal)' % (mname, quelle.count(alt_t)))
                continue
            mp = os.path.join(os.path.dirname(os.path.abspath(neu)),
                              '_mutant_%d_%s.py' % (os.getpid(), re.sub(r'\W+', '_', mname)))
            trifft = None
            try:
                with open(mp, 'w', encoding='utf-8') as f:
                    f.write(quelle.replace(alt_t, neu_t))
                for sz in szenarien:
                    if vergleiche(neu_erg[sz[0]], lauf(mp, python=python, wurzel=wurzel, **sz[1]), normierungen):
                        trifft = sz[0]
                        break
            finally:
                if os.path.exists(mp):
                    os.unlink(mp)
            if trifft:
                beissen += 1
                sag('  Mutant %-23s beisst  (%s)' % (mname, trifft))
            else:
                ueberleben += 1
                sag('  Mutant %-23s UEBERLEBT' % mname)
    finally:
        _sicher_weg(basis)
    sag('PRUEFSTAND %s: %d gleich + %d benannt / %d verschieden . %d Mutanten beissen / %d ueberleben'
        % (kennung, gleich, benannt, verschieden, beissen, ueberleben))
    return (0 if verschieden == 0 and ueberleben == 0 and (gleich + benannt) > 0 else 1), zeilen


# ------------------------------------------------------------------------------------------------ Gen24-Attrappe (S3)

GEN24_PW = 'attrappe-gen24'        # nie ein echter Wert (REGELN_TECHNIK §7.3)


def gen24_welt(bat=None, **k):
    """Zustand einer gestellten Gen24: bat = /api/config/batteries; Schalter: login (HTTP-Status), lesen (Status),
    schreiben (Status), write_fehlt [Schluessel ohne writeSuccess], verzoegert (so viele Lesungen nach einem POST zeigen
    noch den alten Wert), nie (Schluessel, die ein POST nie uebernimmt), algo ('SHA256'|'MD5', Digest der Antwort),
    readable (JSON fuer /components/readable); V3: tou (Liste /api/config/timeofuse), tou_nie (ein POST wirkt nie)."""
    w = {'bat': dict(bat or {'BAT_M0_SOC_MIN': 5, 'BAT_M0_SOC_MAX': 100, 'BAT_M0_SOC_MODE': 'manual',
                              'HYB_BACKUP_RESERVED': 10, 'HYB_BACKUP_CRITICALSOC': 5, 'HYB_EVU_CHARGEFROMGRID': False}),
         'login': 200, 'lesen': 200, 'schreiben': 200, 'write_fehlt': [], 'verzoegert': 0, 'nie': [], 'algo': 'SHA256',
         'readable': None, 'log': [], 'anstehend': None, 'n_nonce': 0, 'tou': [], 'tou_nie': False}
    w.update(k)
    return w


class _Gen24Fremd:
    """aufrufbar wie eine fremd-Funktion; eine Tiefenkopie (HAAttrappe kopiert ihre Welt je Lauf) beginnt wieder beim
    Anfangszustand -- so sehen alter und neuer Job dieselbe Gen24, nicht die vom Vorlauf beschriebene."""

    def __init__(self, w, user, pw, praefix):
        self._anfang = copy.deepcopy(w)
        self.w = w
        self._f = _gen24_antwort(w, user, pw, praefix)
        self._args = (user, pw, praefix)

    def __call__(self, methode, pfad, query, roh, kopf):
        return self._f(methode, pfad, query, roh, kopf)

    def __deepcopy__(self, memo):
        return _Gen24Fremd(copy.deepcopy(self._anfang), *self._args)


def gen24_fremd(w, user='customer', pw=GEN24_PW, praefix='/gen24'):
    """-> aufrufbares Objekt fuer HAAttrappe-'fremd' unter praefix: jede /api-Anfrage ohne gueltigen Digest-Kopf -> 401
    mit X-WWW-Authenticate; der Kopf wird serverseitig nachgerechnet (HA1 = MD5, Antwort = w['algo'], wie die Gen24) --
    eine falsch gerechnete Antwort bleibt 401. Jede Anfrage steht in .w['log'] (Methode, Pfad, Koerper, mit_auth, Status).
    Direkt benutzt (ohne HAAttrappe-Kopie) schreibt es in w selbst."""
    return _Gen24Fremd(w, user, pw, praefix)


def _gen24_antwort(w, user, pw, praefix):
    import hashlib as _hl

    def h(a, s):
        return (_hl.sha256 if a == 'SHA256' else _hl.md5)(s.encode()).hexdigest()

    def antwort(methode, pfad, query, roh, kopf):
        p = pfad[len(praefix):] if pfad.startswith(praefix) else pfad
        k = {kk.lower(): vv for kk, vv in kopf.items()}
        auth = k.get('authorization', '')
        eintrag = {'m': methode, 'p': p, 'koerper': roh.decode('utf-8', 'replace'), 'auth': bool(auth),
                   'art': k.get('content-type', '')}
        w['log'].append(eintrag)

        def fertig(status, obj=None, kopfzeilen=None):
            eintrag['status'] = status
            b = json.dumps(obj if obj is not None else {}).encode()
            return (status, b, 'application/json', kopfzeilen or {})
        if p.startswith('/components/readable'):
            if w['readable'] is None:
                return fertig(404)
            return fertig(200, w['readable'])
        nonce = 'n%04d' % w['n_nonce']
        frage = {'X-WWW-Authenticate': 'Digest realm="Webinterface area", nonce="%s", algorithm="%s", qop="auth"'
                 % (nonce, w['algo'])}
        f = dict(re.findall(r'(\w+)="?([^",]+)"?', auth)) if auth.startswith('Digest ') else {}
        if not f:
            return fertig(401, {}, frage)
        ha1 = h('MD5', '%s:%s:%s' % (user, 'Webinterface area', pw))
        ha2 = h(w['algo'], '%s:%s' % (methode, f.get('uri', '')))
        soll = h(w['algo'], '%s:%s:%s:%s:%s:%s' % (ha1, f.get('nonce', ''), f.get('nc', ''), f.get('cnonce', ''),
                                                   f.get('qop', ''), ha2))
        if f.get('username') != user or f.get('uri') != p or f.get('response') != soll or f.get('nonce') != nonce:
            return fertig(401, {}, frage)
        w['n_nonce'] += 1
        if p == '/api/commands/Login':
            return fertig(w['login'])
        if p == '/api/commands/Logout':
            return fertig(200)
        if p == '/api/config/batteries' and methode == 'GET':
            if w['lesen'] != 200:
                return fertig(w['lesen'])
            if w['anstehend'] is not None:
                if w['anstehend'][0] <= 0:
                    w['bat'].update(w['anstehend'][1])
                    w['anstehend'] = None
                else:
                    w['anstehend'][0] -= 1
            return fertig(200, w['bat'])
        if p == '/api/config/timeofuse' and methode == 'GET':      # V3: Zeitfenster (byd_manager)
            return fertig(w['lesen'], {'timeofuse': w['tou']} if w['lesen'] == 200 else None)
        if p == '/api/config/timeofuse' and methode == 'POST':
            if w['schreiben'] != 200:
                return fertig(w['schreiben'])
            try:
                d = json.loads(roh.decode('utf-8'))
            except ValueError:
                return fertig(400)
            if not w['tou_nie']:
                w['tou'] = d.get('timeofuse', [])
            return fertig(200, {'writeSuccess': [] if 'timeofuse' in w['write_fehlt'] else ['timeofuse']})
        if p == '/api/config/batteries' and methode == 'POST':
            if w['schreiben'] != 200:
                return fertig(w['schreiben'])
            try:
                d = json.loads(roh.decode('utf-8'))
            except ValueError:
                return fertig(400)
            ueber = {kk: vv for kk, vv in d.items() if kk not in w['nie']}
            if w['verzoegert']:
                w['anstehend'] = [w['verzoegert'], ueber]
            else:
                w['bat'].update(ueber)
            return fertig(200, {'writeSuccess': [kk for kk in d if kk not in w['write_fehlt']]})
        return fertig(404)
    return antwort
