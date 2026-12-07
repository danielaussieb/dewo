#!/usr/bin/env python3
# -*- coding: ascii -*-
"""schreibtor.py -- SCHREIBTOR_V1 (07.12.2026, Buendel e4312c, RESTPLAN P3 Teil A, Auftrag BAU_2026-12-39 Abschnitt 1.2). Abgelegt: nichts
startet es, kein Leser, nichts scharf. Rueckweg: ein --zurueck e4312c.

Die EINE Schreibstelle der App zu Home Assistant: ein eigener PROZESS zwischen einem stellenden Skript und HA. Das Lesetor bleibt rein lesend
(es legt Zustaende nur ab); geschrieben wird nur hier, und nur an die Stellglieder eines Stellwegs, der gerade scharf ist. Nur dieser Prozess
kennt den echten Zugang (aus einem Dateideskriptor, nie Umgebung, Argument, Datei, Log oder Antwort); die Skripte bekommen nur die Adresse
http://127.0.0.1:<port>. Der Prozess bindet nur 127.0.0.1.

Regeln (das Anfrageziel wird roh aus der Anfragezeile geprueft, nie dekodiert):
  1. Pfad: beginnt mit genau einem '/', nur druckbares ASCII, kein '..', '//', '%', '#', '?', '\\' (also auch keine Query, keine absolute URL)
     -> sonst 403.
  2. Erlaubt ist nur POST /api/services/<domain>/<dienst> fuer ein Stellglied aus STELLGLIEDER (je Stellweg: Rollen-Schluessel, Domain,
     Dienst, Wertfeld). Die Entity kommt aus den Rollen des Standorts (basis.anlage.ent, Ordner --anlage), nie aus einem Namen; eine Rolle,
     die sich nicht aufloesen laesst (oder deren Entity nicht zur Domain passt), sperrt nur ihr Glied (Grund in der Auskunft). Die Zuordnung
     wird neu gelesen, sobald sich anlage.json oder katalog.json aendern.
  3. Koerper (Content-Length 1..4096, kein Transfer-Encoding): ein JSON-Objekt mit genau 'entity_id' (die Entity des Glieds, ein String) und
     genau dem Wertfeld des Glieds -- option: String 1..100 druckbares ASCII; value: endliche Zahl 0..10000 (bool ist keine Zahl). Kein
     JSON, NaN/Infinity: 400. Alles andere: 403. Nie weitergereicht.
  4. Scharf: --scharf-datei wird JE ANFRAGE frisch gelesen (JSON {"fassung": 1, "stellwege": {"<stellweg>": {"scharf": true, "bis": <epoch s>,
     "grund": "..."}}}); fail-closed: fehlt, unlesbar, keine regulaere Datei, kein Objekt, falsche Fassung, scharf nicht genau true, bis fehlt,
     keine Zahl, abgelaufen oder mehr als BIS_MAX_S in der Zukunft -> 403 mit Grund. Die Datei schreibt die App (nicht dieses Werkzeug).
  5. Weitergereicht: POST <ziel><pfad> mit dem echten Zugang (Authorization: Bearer) und Content-Type application/json, Koerper kanonisch neu
     serialisiert; Status und Koerper von HA zurueck. Frist FRIST_HA s; Fehler oder Zeitablauf -> 502, gezaehlt.
  6. Einziges GET: /schreibtor/zustand (Auskunft, ohne Zugang). Jede andere Methode oder jeder andere Pfad: 403 {"message": "Schreibtor: gesperrt"}.
Fehlerkanal (unabhaengig vom Betriebsmodus): jede Anfrage als eine JSON-Zeile mit echtem Zeitstempel (Ortszeit mit Offset) in
<kanal>/schreibtor.jsonl (Methode, Pfad ohne Query, entity_id, entscheidung durch|gesperrt|fehler, grund, ha_status); ueber KANAL_MAX Bytes
rotiert nach schreibtor.jsonl.1. Dazu <kanal>/schreibtor_zustand.json (atomar, beim Start und nach jeder Anfrage): version, start, pid, port,
zaehler {durch, gesperrt, fehler}, letzte_sperre, letzter_fehler, glieder je Stellweg (Entity oder Grund), scharf je Stellweg (mit Grund).

Aufruf:
  python3 -B schreibtor.py --dienst --ziel URL --zugang-fd N --anlage DIR --scharf-datei PFAD --kanal DIR [--port 8773]
  python3 -B schreibtor.py --selbsttest      (HA-Attrappe im selben Prozess auf Loopback, Zugang ueber eine Pipe)
Nur Standardbibliothek, Python >= 3.8.
"""
import argparse
import datetime
import http.client
import http.server
import json
import math
import os
import re
import select
import shutil
import socket
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

VERSION = 'SCHREIBTOR_V1'
HOST = '127.0.0.1'                      # fest: nie ein anderes Netz
PORT = 8773
STELLGLIEDER = {'d2': (('d2.modus', 'select', 'select_option', 'option'),
                       ('d2.last_w', 'number', 'set_value', 'value'),
                       ('d2.ladegrenze', 'number', 'set_value', 'value'))}
KOERPER_MAX = 4096
SCHARF_MAX = 65536
FRIST_HA = 15.0
BIS_MAX_S = 1800.0
WERT_MIN, WERT_MAX = 0.0, 10000.0
OPTION_MAX = 100
KANAL_MAX = 2000000
ZUGANG_FD_MAX = 8192
ZUGANG_FD_S = 10.0
PR_SET_DUMPABLE, PR_GET_DUMPABLE = 4, 3
GESPERRT = 'Schreibtor: gesperrt'
_DIENST = re.compile(r'^/api/services/([a-z_]{1,40})/([a-z_]{1,40})$')


def jetzt_iso(t=None):
    return datetime.datetime.fromtimestamp(time.time() if t is None else t).astimezone().isoformat(timespec='seconds')


# ------------------------------------------------------ Zugang (wie das Lesetor: ZUGANG_FD_V1, NICHT_AUSLESBAR_V1)
def _prctl(op, arg):
    import ctypes
    libc = ctypes.CDLL(None, use_errno=True)
    r = libc.prctl(ctypes.c_int(op), ctypes.c_ulong(arg), ctypes.c_ulong(0), ctypes.c_ulong(0), ctypes.c_ulong(0))
    return r, ctypes.get_errno()


def nicht_auslesbar():
    """-> None (gesetzt und nachgelesen) oder Grund."""
    try:
        r, e = _prctl(PR_SET_DUMPABLE, 0)
        if r != 0:
            return 'prctl abgelehnt (errno %d)' % e
        return None if _prctl(PR_GET_DUMPABLE, 0)[0] == 0 else 'prctl ohne Wirkung'
    except Exception as x:
        return 'prctl nicht verfuegbar (%s)' % type(x).__name__


def zugang_aus_fd(fd, frist=ZUGANG_FD_S):
    """Zugang aus Dateideskriptor fd bis EOF (hoechstens ZUGANG_FD_MAX Bytes, frist s), fd danach immer zu. -> (zugang, None) | (None, Grund)."""
    if fd < 0 or fd in (0, 1, 2):
        return None, 'Dateideskriptor %d unzulaessig' % fd
    try:
        os.fstat(fd)
    except OSError:
        return None, 'Dateideskriptor %d nicht offen' % fd
    teile, n = [], 0
    try:
        ende = time.monotonic() + frist
        while True:
            rest = ende - time.monotonic()
            if rest <= 0:
                return None, 'kein Ende am Dateideskriptor %d in %g s' % (fd, frist)
            if not select.select([fd], [], [], rest)[0]:
                continue
            x = os.read(fd, 4096)
            if not x:
                break
            n += len(x)
            if n > ZUGANG_FD_MAX:
                return None, 'Zugang am Dateideskriptor %d laenger als %d B' % (fd, ZUGANG_FD_MAX)
            teile.append(x)
    except (OSError, ValueError) as x:
        return None, 'Dateideskriptor %d nicht lesbar (%s)' % (fd, type(x).__name__)
    finally:
        try:
            os.close(fd)
        except OSError:
            pass
    try:
        z = b''.join(teile).decode('ascii').strip()
    except UnicodeDecodeError:
        return None, 'Zugang nicht ASCII'
    if not z or any(not (33 <= ord(c) <= 126) for c in z):
        return None, 'Zugang leer oder mit Leer-/Steuerzeichen'
    return z, None


def ziel_pruefen(url):
    """--ziel: http(s)://host[:port][/pfad] ohne Zugang, Query, Fragment. -> Basis ohne '/' am Ende. ValueError mit festem Text."""
    if not isinstance(url, str) or not url or any(not (33 <= ord(c) <= 126) for c in url) or '?' in url or '#' in url or '@' in url:
        raise ValueError('--ziel: http(s)://host[:port][/pfad] ohne Zugang, Query, Fragment')
    u = urllib.parse.urlsplit(url)
    if u.scheme not in ('http', 'https') or not u.netloc:
        raise ValueError('--ziel: http(s)://host[:port][/pfad] ohne Zugang, Query, Fragment')
    return url.rstrip('/')


# ------------------------------------------------------ Regeln
def regel(methode, roh):
    """-> (art, domain, dienst, grund): art in auskunft | dienst | gesperrt (Pfad roh, nie dekodiert)."""
    if not isinstance(roh, str) or not roh.startswith('/') or roh.startswith('//'):
        return 'gesperrt', None, None, 'Pfad beginnt nicht mit genau einem /'
    if any(not (33 <= ord(c) <= 126) for c in roh) or any(s in roh for s in ('..', '//', '%', '#', '?', '\\')):
        return 'gesperrt', None, None, 'Pfad mit unerlaubten Zeichen'
    if methode == 'GET' and roh == '/schreibtor/zustand':
        return 'auskunft', None, None, None
    m = _DIENST.match(roh)
    if methode == 'POST' and m:
        return 'dienst', m.group(1), m.group(2), None
    return 'gesperrt', None, None, 'Methode oder Pfad nicht erlaubt'


def _kein_nan(x):
    raise ValueError('NaN/Infinity')


def koerper_lesen(b):
    """-> (dict, None) | (None, (status, grund))."""
    try:
        d = json.loads(b.decode('utf-8'), parse_constant=_kein_nan)
    except (ValueError, UnicodeDecodeError):
        return None, (400, 'Koerper ist kein gueltiges JSON')
    if not isinstance(d, dict):
        return None, (403, 'Koerper ist kein Objekt')
    return d, None


def wert_pruefen(feld, v):
    """-> None (passt) oder Grund."""
    if feld == 'option':
        if not isinstance(v, str) or not 1 <= len(v) <= OPTION_MAX or any(not (32 <= ord(c) <= 126) for c in v):
            return 'option: Text 1..%d druckbares ASCII' % OPTION_MAX
        return None
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(float(v)) or not WERT_MIN <= float(v) <= WERT_MAX:
        return 'value: endliche Zahl %g..%g' % (WERT_MIN, WERT_MAX)
    return None


def scharf_lage(pfad, stellweg, jetzt=None):
    """-> (True, Text) nur, wenn die Datei den Stellweg jetzt scharf nennt; sonst (False, Grund). Fail-closed bei jedem Fehler."""
    jetzt = time.time() if jetzt is None else jetzt
    try:
        fd = os.open(pfad, os.O_RDONLY | os.O_NONBLOCK | getattr(os, 'O_NOFOLLOW', 0))
    except FileNotFoundError:
        return False, 'scharf-Datei fehlt'
    except OSError as x:
        return False, 'scharf-Datei nicht lesbar (%s)' % type(x).__name__
    try:
        import stat as _st
        if not _st.S_ISREG(os.fstat(fd).st_mode):
            return False, 'scharf-Datei ist keine regulaere Datei'
        b = os.read(fd, SCHARF_MAX + 1)
    except OSError as x:
        return False, 'scharf-Datei nicht lesbar (%s)' % type(x).__name__
    finally:
        os.close(fd)
    if len(b) > SCHARF_MAX:
        return False, 'scharf-Datei zu gross'
    try:
        d = json.loads(b.decode('utf-8'), parse_constant=_kein_nan)
    except (ValueError, UnicodeDecodeError):
        return False, 'scharf-Datei kaputt'
    if not isinstance(d, dict) or d.get('fassung') != 1 or not isinstance(d.get('stellwege'), dict):
        return False, 'scharf-Datei: kein Objekt mit fassung 1 und stellwege'
    e = d['stellwege'].get(stellweg)
    if not isinstance(e, dict):
        return False, 'Stellweg %s nicht in der scharf-Datei' % stellweg
    if e.get('scharf') is not True:
        return False, 'Stellweg %s nicht scharf' % stellweg
    bis = e.get('bis')
    if isinstance(bis, bool) or not isinstance(bis, (int, float)) or not math.isfinite(float(bis)):
        return False, 'Stellweg %s: bis fehlt oder keine Zahl' % stellweg
    if bis <= jetzt:
        return False, 'Stellweg %s: scharf abgelaufen (%s)' % (stellweg, jetzt_iso(bis))
    if bis > jetzt + BIS_MAX_S:
        return False, 'Stellweg %s: bis mehr als %d s voraus' % (stellweg, BIS_MAX_S)
    return True, 'scharf bis %s' % jetzt_iso(bis)


def glieder_aufloesen(anlage_dir):
    """-> {stellweg: [{rolle, domain, dienst, feld, entity_id|None, grund|None}]} ueber basis.anlage (Ordner anlage_dir)."""
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    alt = os.environ.get('ANLAGE_DIR')
    os.environ['ANLAGE_DIR'] = anlage_dir
    out = {}
    try:
        from basis import anlage as A
        A.neu_laden()
        for sw, gl in STELLGLIEDER.items():
            out[sw] = []
            for rolle, dom, dienst, feld in gl:
                g = {'rolle': rolle, 'domain': dom, 'dienst': dienst, 'feld': feld, 'entity_id': None, 'grund': None}
                try:
                    eid = A.ent(rolle)
                    if not isinstance(eid, str) or not re.match(r'^%s\.[a-z0-9_]{1,200}$' % dom, eid):
                        g['grund'] = 'Rolle %s: Entity passt nicht zur Domain %s' % (rolle, dom)
                    else:
                        g['entity_id'] = eid
                except Exception as x:
                    g['grund'] = 'Rolle %s nicht aufloesbar (%s: %s)' % (rolle, type(x).__name__, str(x)[:120])
                out[sw].append(g)
        A.neu_laden()
    finally:
        if alt is None:
            os.environ.pop('ANLAGE_DIR', None)
        else:
            os.environ['ANLAGE_DIR'] = alt
    return out


# ------------------------------------------------------ Tor
class Tor(object):
    def __init__(self, ziel, zugang, anlage_dir, scharf_datei, kanal_dir, port=PORT):
        self.ziel, self._zugang = ziel_pruefen(ziel), zugang
        self.anlage_dir, self.scharf_datei, self.kanal_dir = anlage_dir, scharf_datei, kanal_dir
        self.lock = threading.Lock()
        self.zaehler = {'durch': 0, 'gesperrt': 0, 'fehler': 0}
        self.letzte_sperre = self.letzter_fehler = None
        self.start = jetzt_iso()
        self._stand = None
        self.glieder = {}
        os.makedirs(kanal_dir, exist_ok=True)
        self.server = http.server.ThreadingHTTPServer((HOST, port), Anfrage)
        self.server.daemon_threads = True
        self.server.tor = self
        self.port = self.server.server_address[1]
        self.glieder_frisch()
        self.zustand_schreiben()

    def _anlage_stand(self):
        st = []
        for n in ('anlage.json', 'katalog.json'):
            try:
                s = os.stat(os.path.join(self.anlage_dir, n))
                st.append((s.st_mtime_ns, s.st_size, s.st_ino))
            except OSError:
                st.append(None)
        return tuple(st)

    def glieder_frisch(self):
        s = self._anlage_stand()
        if s != self._stand:
            self.glieder = glieder_aufloesen(self.anlage_dir)
            self._stand = s
        return self.glieder

    def glied_zu(self, domain, dienst, eid):
        for sw, gl in self.glieder_frisch().items():
            for g in gl:
                if g['domain'] == domain and g['dienst'] == dienst and g['entity_id'] is not None and g['entity_id'] == eid:
                    return sw, g
        return None, None

    def zustand(self):
        sch = {}
        for sw in STELLGLIEDER:
            ok, txt = scharf_lage(self.scharf_datei, sw)
            sch[sw] = {'scharf': ok, 'grund': txt}
        return {'version': VERSION, 'start': self.start, 'stand': jetzt_iso(), 'pid': os.getpid(), 'port': self.port,
                'zaehler': dict(self.zaehler), 'letzte_sperre': self.letzte_sperre, 'letzter_fehler': self.letzter_fehler,
                'glieder': self.glieder_frisch(), 'scharf': sch}

    def zustand_schreiben(self):
        p = os.path.join(self.kanal_dir, 'schreibtor_zustand.json')
        t = p + '.neu'
        with open(t, 'w', encoding='ascii') as f:
            json.dump(self.zustand(), f, ensure_ascii=True, indent=1)
        os.replace(t, p)

    def kanal(self, methode, pfad, eid, entscheidung, grund, ha_status=None):
        z = {'zeit': jetzt_iso(), 'methode': methode, 'pfad': pfad, 'entity_id': eid, 'entscheidung': entscheidung, 'grund': grund,
             'ha_status': ha_status}
        with self.lock:
            self.zaehler[entscheidung] += 1
            if entscheidung == 'gesperrt':
                self.letzte_sperre = {'zeit': z['zeit'], 'methode': methode, 'pfad': pfad, 'grund': grund}
            elif entscheidung == 'fehler' or (ha_status is not None and ha_status >= 400):
                self.letzter_fehler = {'zeit': z['zeit'], 'pfad': pfad, 'entity_id': eid, 'grund': grund, 'ha_status': ha_status}
            p = os.path.join(self.kanal_dir, 'schreibtor.jsonl')
            try:
                if os.path.getsize(p) > KANAL_MAX:
                    os.replace(p, p + '.1')
            except OSError:
                pass
            with open(p, 'a', encoding='ascii') as f:
                f.write(json.dumps(z, ensure_ascii=True, sort_keys=True) + '\n')
            self.zustand_schreiben()

    def weiter(self, pfad, d):
        """-> (status, bytes) von HA; wirft bei Netz-/Zeitfehler."""
        rq = urllib.request.Request(self.ziel + pfad, data=json.dumps(d, ensure_ascii=True).encode('ascii'), method='POST',
                                    headers={'Authorization': 'Bearer ' + self._zugang, 'Content-Type': 'application/json'})
        try:
            with urllib.request.urlopen(rq, timeout=FRIST_HA) as r:
                return r.status, r.read(1 << 20)
        except urllib.error.HTTPError as e:
            try:
                b = e.read(1 << 20)
            except Exception:
                b = b''
            return e.code, b


class Anfrage(http.server.BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    server_version = 'Schreibtor'
    sys_version = ''

    def log_message(self, *a):
        pass

    def _antwort(self, status, obj=None, roh=None):
        b = roh if roh is not None else json.dumps(obj, ensure_ascii=True).encode('ascii')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(b)))
        self.send_header('Connection', 'close')
        self.end_headers()
        self.wfile.write(b)
        self.close_connection = True

    def _sperre(self, pfad, grund, status=403, eid=None):
        self.server.tor.kanal(self.command, pfad, eid, 'gesperrt', grund)
        return self._antwort(status, {'message': GESPERRT, 'grund': grund})

    def _alle(self):
        tor = self.server.tor
        try:
            w = (self.requestline or '').split()
            if len(w) != 3:
                self.request_version = 'HTTP/1.0'
                return self._sperre('<HTTP/0.9>', 'Anfragezeile unvollstaendig', 400)
            roh = w[1]
            pfad_k = roh.split('?', 1)[0][:200]
            art, dom, dienst, grund = regel(self.command, roh)
            if self.headers.get('Transfer-Encoding') is not None or self.headers.get('Upgrade') is not None:
                return self._sperre(pfad_k, 'Transfer-Encoding/Upgrade')
            if art == 'auskunft':
                return self._antwort(200, tor.zustand())
            if art == 'gesperrt':
                return self._sperre(pfad_k, grund)
            cl = self.headers.get_all('Content-Length') or []
            if len(cl) != 1 or not cl[0].strip().isdigit():
                return self._sperre(pfad_k, 'Content-Length fehlt oder mehrfach', 400)
            n = int(cl[0].strip())
            if not 1 <= n <= KOERPER_MAX:
                return self._sperre(pfad_k, 'Koerper leer oder groesser %d B' % KOERPER_MAX, 413)
            d, f = koerper_lesen(self.rfile.read(n))
            if f:
                return self._sperre(pfad_k, f[1], f[0])
            eid = d.get('entity_id')
            if not isinstance(eid, str):
                return self._sperre(pfad_k, 'entity_id kein einzelner Text')
            sw, g = tor.glied_zu(dom, dienst, eid)
            if g is None:
                return self._sperre(pfad_k, 'kein Stellglied fuer %s/%s mit dieser Entity' % (dom, dienst), eid=eid)
            if set(d) != {'entity_id', g['feld']}:
                return self._sperre(pfad_k, 'Felder: genau entity_id und %s' % g['feld'], eid=eid)
            wg = wert_pruefen(g['feld'], d[g['feld']])
            if wg:
                return self._sperre(pfad_k, wg, eid=eid)
            ok, txt = scharf_lage(tor.scharf_datei, sw)
            if not ok:
                return self._sperre(pfad_k, txt, eid=eid)
            try:
                st, b = tor.weiter(pfad_k, {'entity_id': eid, g['feld']: d[g['feld']]})
            except Exception as x:
                tor.kanal(self.command, pfad_k, eid, 'fehler', 'HA nicht erreichbar (%s)' % type(x).__name__)
                return self._antwort(502, {'message': 'Schreibtor: HA nicht erreichbar'})
            tor.kanal(self.command, pfad_k, eid, 'durch', '%s %s' % (sw, txt), st)
            return self._antwort(st, roh=b)
        except Exception as x:
            try:
                tor.kanal(self.command, '<intern>', None, 'fehler', 'interner Fehler (%s)' % type(x).__name__)
                self._antwort(500, {'message': 'Schreibtor: interner Fehler'})
            except Exception:
                pass

    do_GET = do_POST = do_PUT = do_DELETE = do_PATCH = do_HEAD = do_OPTIONS = _alle


# ------------------------------------------------------ Dienst
def dienst(a):
    g = nicht_auslesbar()
    if g:
        print('HINWEIS %s: nicht auslesbar: %s' % (VERSION, g), flush=True)
    if a.zugang_fd is None:
        print('FEHLER %s: --zugang-fd fehlt' % VERSION)
        return 2
    z, g = zugang_aus_fd(a.zugang_fd)
    if g:
        print('FEHLER %s: %s' % (VERSION, g))
        return 2
    for k in ('ziel', 'anlage', 'scharf_datei', 'kanal'):
        if not getattr(a, k):
            print('FEHLER %s: --%s fehlt' % (VERSION, k.replace('_', '-')))
            return 2
    try:
        tor = Tor(a.ziel, z, a.anlage, a.scharf_datei, a.kanal, a.port)
    except Exception as x:
        print('FEHLER %s: %s: %s' % (VERSION, type(x).__name__, str(x)[:200]))
        return 2
    print('%s laeuft auf %s:%d' % (VERSION, HOST, tor.port), flush=True)
    try:
        tor.server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


# ------------------------------------------------------ Selbsttest
def _roh(port, daten, warte=10):
    s = socket.create_connection((HOST, port), timeout=warte)
    try:
        s.sendall(daten)
        teile = []
        while True:
            x = s.recv(65536)
            if not x:
                break
            teile.append(x)
        return b''.join(teile)
    finally:
        s.close()


def _status(antwort):
    try:
        return int(antwort.split(b' ', 2)[1])
    except Exception:
        return None


def selbsttest():
    ok, fehl = [0], [0]

    def ck(name, bed, info=''):
        if bed:
            ok[0] += 1
            print('  ok    %s' % name)
        else:
            fehl[0] += 1
            print('  FEHL  %s %s' % (name, str(info)[:300]))
    td = tempfile.mkdtemp(prefix='schreibtor_')
    zug = 'ZUGANG-' + os.urandom(12).hex()
    ha_log = []
    ha_art = ['ok']

    class HA(http.server.BaseHTTPRequestHandler):
        protocol_version = 'HTTP/1.1'

        def log_message(self, *a):
            pass

        def do_POST(self):
            n = int(self.headers.get('Content-Length') or 0)
            b = self.rfile.read(n)
            ha_log.append({'pfad': self.path, 'auth': self.headers.get('Authorization'), 'ct': self.headers.get('Content-Type'), 'koerper': b})
            st, kb = (500, b'{"message":"kaputt"}') if ha_art[0] == '500' else (200, b'[{"entity_id":"attrappe"}]')
            self.send_response(st)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(kb)))
            self.end_headers()
            self.wfile.write(kb)
        do_GET = do_POST
    ha = http.server.ThreadingHTTPServer((HOST, 0), HA)
    ha.daemon_threads = True
    threading.Thread(target=ha.serve_forever, daemon=True).start()
    tor = None
    try:
        an = os.path.join(td, 'anlage')
        os.makedirs(an)
        kat = {'version': 1, 'eintraege': {'d2.modus': {'gruppe': 'rolle', 'domain': ['select'], 'text': 'Betriebsart'},
                                           'd2.last_w': {'gruppe': 'rolle', 'domain': ['number'], 'text': 'Ausgangsleistung'},
                                           'd2.ladegrenze': {'gruppe': 'rolle', 'domain': ['number'], 'text': 'Ladegrenze'}}}
        json.dump(kat, open(os.path.join(an, 'katalog.json'), 'w'))
        json.dump({'version': 1, 'zuordnung': {'d2.modus': 'select.pruef_modus', 'd2.last_w': 'number.pruef_last'}}, open(os.path.join(an, 'anlage.json'), 'w'))
        sf = os.path.join(td, 'scharf.json')
        kd = os.path.join(td, 'kanal')

        def scharf(**k):
            e = {'scharf': True, 'bis': time.time() + 600, 'grund': 'Test'}
            e.update(k)
            json.dump({'fassung': 1, 'stellwege': {'d2': e}}, open(sf, 'w'))
        r, w = os.pipe()
        os.write(w, (zug + '\n').encode())
        os.close(w)
        z, g = zugang_aus_fd(r)
        ck('Zugang aus der Pipe bis EOF, fd danach zu', z == zug and g is None and _fd_zu(r), (g,))
        ck('Zugang: fd 0/1/2 abgewiesen', zugang_aus_fd(1)[0] is None)
        tor = Tor('http://%s:%d' % (HOST, ha.server_address[1]), z, an, sf, kd, 0)
        threading.Thread(target=tor.server.serve_forever, daemon=True).start()
        P = tor.port
        ck('bindet nur 127.0.0.1', tor.server.server_address[0] == '127.0.0.1')

        def post(pfad, d=None, roh_b=None, kopf=''):
            b = roh_b if roh_b is not None else json.dumps(d).encode()
            return _roh(P, ('POST %s HTTP/1.1\r\nHost: x\r\nContent-Type: application/json\r\nContent-Length: %d\r\n%s\r\n' % (pfad, len(b), kopf)).encode() + b)

        def neu_bei_ha(f):
            n0 = len(ha_log)
            a = f()
            return a, len(ha_log) - n0
        scharf()
        a, n = neu_bei_ha(lambda: post('/api/services/select/select_option', {'entity_id': 'select.pruef_modus', 'option': 'Prioritize power storage'}))
        ck('select_option erlaubt: bei HA mit echtem Zugang, Antwort zurueck', _status(a) == 200 and n == 1 and ha_log[-1]['auth'] == 'Bearer ' + zug and
           ha_log[-1]['pfad'] == '/api/services/select/select_option' and b'attrappe' in a and ha_log[-1]['ct'] == 'application/json', a[:200])
        ck('Koerper bei HA kanonisch: genau entity_id und option', json.loads(ha_log[-1]['koerper']) == {'entity_id': 'select.pruef_modus', 'option': 'Prioritize power storage'})
        a, n = neu_bei_ha(lambda: post('/api/services/number/set_value', {'entity_id': 'number.pruef_last', 'value': 800}))
        ck('set_value erlaubt (Ausgangsleistung 800)', _status(a) == 200 and n == 1 and json.loads(ha_log[-1]['koerper']) == {'entity_id': 'number.pruef_last', 'value': 800}, a[:200])
        faelle = [
            ('falsche Entity', '/api/services/number/set_value', {'entity_id': 'number.fremd', 'value': 1}, 403),
            ('zwei Entities (Liste)', '/api/services/number/set_value', {'entity_id': ['number.pruef_last', 'number.fremd'], 'value': 1}, 403),
            ('Zusatzfeld', '/api/services/number/set_value', {'entity_id': 'number.pruef_last', 'value': 1, 'x': 1}, 403),
            ('Wertfeld fehlt', '/api/services/number/set_value', {'entity_id': 'number.pruef_last'}, 403),
            ('Wert ausserhalb', '/api/services/number/set_value', {'entity_id': 'number.pruef_last', 'value': 10001}, 403),
            ('Wert negativ', '/api/services/number/set_value', {'entity_id': 'number.pruef_last', 'value': -1}, 403),
            ('bool ist keine Zahl', '/api/services/number/set_value', {'entity_id': 'number.pruef_last', 'value': True}, 403),
            ('Wert als Text', '/api/services/number/set_value', {'entity_id': 'number.pruef_last', 'value': '800'}, 403),
            ('option leer', '/api/services/select/select_option', {'entity_id': 'select.pruef_modus', 'option': ''}, 403),
            ('option nicht ASCII', '/api/services/select/select_option', {'entity_id': 'select.pruef_modus', 'option': 'a\u00e4'}, 403),
            ('Entity an falschem Dienst (select per set_value)', '/api/services/number/set_value', {'entity_id': 'select.pruef_modus', 'value': 1}, 403),
            ('anderer Dienst (switch/turn_on)', '/api/services/switch/turn_on', {'entity_id': 'select.pruef_modus'}, 403),
            ('select_option an der Zahl', '/api/services/select/select_option', {'entity_id': 'number.pruef_last', 'option': 'x'}, 403),
            ('Ladegrenze ohne Rolle gesperrt', '/api/services/number/set_value', {'entity_id': 'number.pruef_ladegrenze', 'value': 90}, 403),
            ('POST /api/states/x', '/api/states/select.pruef_modus', {'state': 'x'}, 403),
            ('Query', '/api/services/number/set_value?x=1', {'entity_id': 'number.pruef_last', 'value': 1}, 403),
            ('Prozent-Kodierung', '/api/services/number/set%5Fvalue', {'entity_id': 'number.pruef_last', 'value': 1}, 403),
            ('Doppel-Schraegstrich', '/api/services//number/set_value', {'entity_id': 'number.pruef_last', 'value': 1}, 403),
            ('Punkt-Punkt', '/api/services/../services/number/set_value', {'entity_id': 'number.pruef_last', 'value': 1}, 403),
            ('absolute URL', 'http://evil/api/services/number/set_value', {'entity_id': 'number.pruef_last', 'value': 1}, 403),
            ('Rueckstrich', '/api/services/number\\set_value', {'entity_id': 'number.pruef_last', 'value': 1}, 403),
        ]
        for name, pfad, d, soll in faelle:
            a, n = neu_bei_ha(lambda: post(pfad, d))
            ck('%s -> %d, nie bei HA' % (name, soll), _status(a) == soll and n == 0, a[:160])
        for name, roh_b, soll in (('kein JSON', b'{entity_id', 400), ('NaN', b'{"entity_id": "number.pruef_last", "value": NaN}', 400),
                                  ('kein Objekt', b'["number.pruef_last"]', 403)):
            a, n = neu_bei_ha(lambda: post('/api/services/number/set_value', roh_b=roh_b))
            ck('%s -> %d, nie bei HA' % (name, soll), _status(a) == soll and n == 0, a[:160])
        gross = json.dumps({'entity_id': 'number.pruef_last', 'value': 1, 'x': 'y' * 5000}).encode()
        a, n = neu_bei_ha(lambda: post('/api/services/number/set_value', roh_b=gross))
        ck('Koerper zu gross -> 413, nie bei HA', _status(a) == 413 and n == 0, a[:160])
        a, n = neu_bei_ha(lambda: _roh(P, b'GET /api/states HTTP/1.1\r\nHost: x\r\n\r\n'))
        ck('GET /api/states -> 403, nie bei HA', _status(a) == 403 and n == 0, a[:160])
        for m in ('PUT', 'DELETE'):
            a, n = neu_bei_ha(lambda: _roh(P, ('%s /api/services/number/set_value HTTP/1.1\r\nHost: x\r\nContent-Length: 0\r\n\r\n' % m).encode()))
            ck('%s -> 403, nie bei HA' % m, _status(a) == 403 and n == 0, a[:160])
        a, n = neu_bei_ha(lambda: _roh(P, b'POST /api/services/number/set_v\xc3\xa4lue HTTP/1.1\r\nHost: x\r\nContent-Length: 2\r\n\r\n{}'))
        ck('Nicht-ASCII im Pfad -> nie bei HA', _status(a) in (400, 403) and n == 0, a[:160])
        a, n = neu_bei_ha(lambda: post('/api/services/number/set_value', {'entity_id': 'number.pruef_last', 'value': 1}, kopf='Transfer-Encoding: chunked\r\n'))
        ck('Transfer-Encoding -> 403, nie bei HA', _status(a) == 403 and n == 0, a[:160])
        ok_d = {'entity_id': 'number.pruef_last', 'value': 100}
        for name, vor in (('scharf-Datei fehlt', lambda: os.remove(sf)), ('scharf false', lambda: scharf(scharf=False)),
                          ('scharf als Text "true"', lambda: scharf(scharf='true')), ('abgelaufen', lambda: scharf(bis=time.time() - 1)),
                          ('bis zu weit voraus', lambda: scharf(bis=time.time() + BIS_MAX_S + 60)), ('bis fehlt', lambda: scharf(bis=None)),
                          ('kaputt', lambda: open(sf, 'w').write('{"fassung": 1, "stellw')),
                          ('falsche Fassung', lambda: json.dump({'fassung': 2, 'stellwege': {'d2': {'scharf': True, 'bis': time.time() + 60}}}, open(sf, 'w'))),
                          ('anderer Stellweg scharf', lambda: json.dump({'fassung': 1, 'stellwege': {'hausakku': {'scharf': True, 'bis': time.time() + 60}}}, open(sf, 'w')))):
            vor()
            a, n = neu_bei_ha(lambda: post('/api/services/number/set_value', ok_d))
            ck('%s -> 403, nie bei HA' % name, _status(a) == 403 and n == 0, a[:160])
        os.remove(sf)
        os.symlink(os.path.join(td, 'woanders.json'), sf)
        json.dump({'fassung': 1, 'stellwege': {'d2': {'scharf': True, 'bis': time.time() + 60}}}, open(os.path.join(td, 'woanders.json'), 'w'))
        a, n = neu_bei_ha(lambda: post('/api/services/number/set_value', ok_d))
        ck('scharf-Datei als Verweis -> 403, nie bei HA', _status(a) == 403 and n == 0, a[:160])
        os.remove(sf)
        scharf()
        a, n = neu_bei_ha(lambda: post('/api/services/number/set_value', ok_d))
        ck('wieder scharf: frisch gelesen je Anfrage, durch', _status(a) == 200 and n == 1, a[:160])
        ha_art[0] = '500'
        a, n = neu_bei_ha(lambda: post('/api/services/number/set_value', ok_d))
        ck('HA antwortet 500 -> 500 durchgereicht', _status(a) == 500 and n == 1 and b'kaputt' in a and tor.letzter_fehler and tor.letzter_fehler.get('ha_status') == 500, a[:160])
        ha_art[0] = 'ok'
        f0 = tor.zaehler['fehler']
        tor.ziel = 'http://%s:%d' % (HOST, _freier_port())
        a = post('/api/services/number/set_value', ok_d)
        ck('HA weg -> 502, fehler gezaehlt', _status(a) == 502 and tor.zaehler['fehler'] == f0 + 1, a[:160])
        tor.ziel = 'http://%s:%d' % (HOST, ha.server_address[1])
        json.dump({'version': 1, 'zuordnung': {'d2.modus': 'select.pruef_modus', 'd2.last_w': 'number.pruef_last', 'd2.ladegrenze': 'number.pruef_lg'}},
                  open(os.path.join(an, 'anlage.json'), 'w'))
        st = os.stat(os.path.join(an, 'anlage.json'))
        os.utime(os.path.join(an, 'anlage.json'), ns=(st.st_atime_ns, st.st_mtime_ns + 5 * 10 ** 9))
        a, n = neu_bei_ha(lambda: post('/api/services/number/set_value', {'entity_id': 'number.pruef_lg', 'value': 90}))
        ck('geaenderte Zuordnung wird neu gelesen: Ladegrenze jetzt erlaubt', _status(a) == 200 and n == 1, a[:160])
        json.dump({'version': 1, 'zuordnung': {'d2.modus': 'number.falsch', 'd2.last_w': 'number.pruef_last'}}, open(os.path.join(an, 'anlage.json'), 'w'))
        os.utime(os.path.join(an, 'anlage.json'), ns=(st.st_atime_ns, st.st_mtime_ns + 9 * 10 ** 9))
        a, n = neu_bei_ha(lambda: post('/api/services/select/select_option', {'entity_id': 'number.falsch', 'option': 'x'}))
        gl = {g['rolle']: g for g in tor.glieder['d2']}
        ck('Entity passt nicht zur Domain: nur dieses Glied gesperrt, Grund da', _status(a) == 403 and n == 0 and gl['d2.modus']['entity_id'] is None and
           'Domain' in (gl['d2.modus']['grund'] or '') and gl['d2.last_w']['entity_id'] == 'number.pruef_last' and gl['d2.ladegrenze']['entity_id'] is None and
           'nicht aufloesbar' in (gl['d2.ladegrenze']['grund'] or ''), gl)
        a, n = neu_bei_ha(lambda: post('/api/services/number/set_value', ok_d))
        ck('die anderen Glieder bleiben erlaubt', _status(a) == 200 and n == 1)
        a = _roh(P, b'GET /schreibtor/zustand HTTP/1.1\r\nHost: x\r\n\r\n')
        zs = json.loads(a.split(b'\r\n\r\n', 1)[1])
        ck('Auskunft GET /schreibtor/zustand: Version, Zaehler, Glieder, scharf', _status(a) == 200 and zs['version'] == VERSION and zs['zaehler']['durch'] >= 5 and
           zs['zaehler']['gesperrt'] >= 30 and zs['scharf']['d2']['scharf'] is True and 'd2' in zs['glieder'], zs.get('zaehler'))
        kl = open(os.path.join(kd, 'schreibtor.jsonl')).read().splitlines()
        n_anfr = sum(tor.zaehler.values())
        ck('Kanal: je Anfrage eine Zeile mit Zeitstempel (Offset)', len(kl) == n_anfr and all(re.match(r'^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d\d:\d\d$', json.loads(x)['zeit']) for x in kl),
           (len(kl), n_anfr))
        ck('Kanal: Entscheidungen durch, gesperrt, fehler kommen vor', {json.loads(x)['entscheidung'] for x in kl} == {'durch', 'gesperrt', 'fehler'})
        zd = open(os.path.join(kd, 'schreibtor_zustand.json')).read()
        ck('Zustandsdatei nach jeder Anfrage aktuell', json.loads(zd)['zaehler'] == tor.zaehler, (json.loads(zd)['zaehler'], tor.zaehler))
        alles = zd + '\n'.join(kl) + a.decode('ascii', 'replace')
        ck('Zugang nie in Kanal, Zustand, Auskunft', zug not in alles)
        ck('Zugang nie in einer Antwort an das Skript (Fehlerfall 500)', zug.encode() not in post('/api/services/number/set_value', {'entity_id': 'number.x', 'value': 1}))
        tor.kanal_dir_alt = kd
        groesse = KANAL_MAX + 10
        with open(os.path.join(kd, 'schreibtor.jsonl'), 'a') as f:
            f.write('x' * groesse + '\n')
        post('/api/services/number/set_value', ok_d)
        ck('Kanal rotiert ueber der Grenze nach .1', os.path.exists(os.path.join(kd, 'schreibtor.jsonl.1')) and os.path.getsize(os.path.join(kd, 'schreibtor.jsonl')) < 2000)
        ck('regel: nur POST /api/services/<d>/<s> und GET Auskunft', regel('POST', '/api/services/a/b')[0] == 'dienst' and regel('GET', '/api/services/a/b')[0] == 'gesperrt'
           and regel('GET', '/schreibtor/zustand')[0] == 'auskunft' and regel('POST', '/schreibtor/zustand')[0] == 'gesperrt')
        ck('regel: Pfad-Tricks schon an der Zeichenpruefung gesperrt (doppelte Wand vor dem Muster)', all(
            regel('POST', x)[3] == 'Pfad mit unerlaubten Zeichen' for x in ('/api/services/a/../b', '/api/services/a/b?x=1', '/api/services/a%2Fb/c',
                                                                         '/api/services/a/b#x', '/api/services/a\\b/c', '/api/services/a//b')))
        ck('ziel: Zugang in der URL abgewiesen', _wirft(lambda: ziel_pruefen('http://a:b@h:1')) and _wirft(lambda: ziel_pruefen('ftp://h')) and ziel_pruefen('http://supervisor/core/') == 'http://supervisor/core')
    except Exception as x:
        import traceback
        traceback.print_exc()
        ck('Selbsttest ohne Ausnahme', False, '%s: %s' % (type(x).__name__, x))
    finally:
        if tor is not None:
            tor.server.shutdown()
            tor.server.server_close()
        ha.shutdown()
        ha.server_close()
        shutil.rmtree(td, ignore_errors=True)
    print('SELBSTTEST %s: %d ok / %d FEHL' % (VERSION, ok[0], fehl[0]))
    return 0 if fehl[0] == 0 else 1


def _fd_zu(fd):
    try:
        os.fstat(fd)
        return False
    except OSError:
        return True


def _freier_port():
    s = socket.socket()
    s.bind((HOST, 0))
    p = s.getsockname()[1]
    s.close()
    return p


def _wirft(f):
    try:
        f()
        return False
    except ValueError:
        return True


def main(argv=None):
    ap = argparse.ArgumentParser(description='Schreibtor: die eine Schreibstelle fuer die Stellglieder eines scharfen Stellwegs')
    ap.add_argument('--dienst', action='store_true')
    ap.add_argument('--selbsttest', action='store_true')
    ap.add_argument('--ziel')
    ap.add_argument('--zugang-fd', type=int)
    ap.add_argument('--anlage')
    ap.add_argument('--scharf-datei')
    ap.add_argument('--kanal')
    ap.add_argument('--port', type=int, default=PORT)
    a = ap.parse_args(argv)
    if a.selbsttest:
        return selbsttest()
    if a.dienst:
        return dienst(a)
    ap.error('--dienst oder --selbsttest')


if __name__ == '__main__':
    sys.exit(main())
