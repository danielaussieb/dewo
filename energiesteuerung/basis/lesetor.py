#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""lesetor.py -- LESETOR_V1 (03.12.2026, Buendel e3512d, Baustufe S9 Teil 1b 'Plan in der App im Schatten').

Die eine Stelle, ueber die Planungs-Skripte im Schatten Home Assistant erreichen: ein eigener PROZESS zwischen Skript und HA mit harter
Schreibsperre (kein Schalter lockert sie). Nur dieser Prozess kennt den echten Zugang (Umgebungsvariable LESETOR_TOKEN, nach dem Lesen aus
os.environ entfernt; nie Argument, Datei, Log oder Antwort). Die Skripte bekommen HASS_URL=http://127.0.0.1:<port> und ein Platzhalter-Token.

Regeln am Tor (der Pfad wird roh geprueft, nie dekodiert; '..', '//', '#', '\\', Steuer- und Nicht-ASCII-Zeichen, absolute URL -> gesperrt):
  1. durchgereicht (lesen): GET /api/ . GET /api/config . GET /api/states . GET /api/states/<eid> . GET /api/history/period[/<zeit>][?query]
     . POST /api/template (Koerper <= 64 kB). Antwort von HA unveraendert (Status, Content-Type, Koerper; auch 404); der Authorization-Kopf
     des Skripts wird verworfen und durch den echten ersetzt; weitergereicht werden nur Content-Type und Accept.
  2. abgelegt (Schreibversuch, NICHT weitergereicht): POST /api/states/<eid> mit JSON {state, attributes} -> Speicher und <ablage>/<eid>.json
     (atomar), Antwort 200 im Format von HA. Ein GET derselben Entity liefert weiter HA, nie die Ablage.
  3. gesperrt: alles andere -> 403 {"message": "Leselauf: gesperrt"}, gezaehlt, Methode und Pfad (ohne Query) als letzte Sperre.
Auskunft (GET /lesetor/zustand, /lesetor/ablage/<eid>, /lesetor/datei/<NAME>) am Tor und am Auskunfts-Lauscher; der Auskunfts-Lauscher reicht
NICHTS an HA durch (jede andere Anfrage dort: 404, gezaehlt).

Aufruf:
  LESETOR_TOKEN=... python3 -B lesetor.py --dienst --ziel URL --ablage DIR [--port 8771] [--port-auskunft 8772] [--bind-auskunft 0.0.0.0]
                                          [--datei NAME=PFAD_ODER_GLOB ...] [--zeitlimit 55]
  python3 -B lesetor.py --selbsttest          (ohne Netz nach aussen: Attrappe von HA im selben Prozess auf Loopback)
Nur Standardbibliothek, Python >= 3.8. Rueckweg: ein --zurueck e3512d.
"""
import argparse
import datetime as dt
import glob
import http.client
import http.server
import io
import json
import os
import re
import signal
import socket
import ssl
import stat
import sys
import threading
import time
import urllib.parse

FASSUNG = 'LESETOR_V1'
TOR_HOST = '127.0.0.1'                 # fest Loopback, nicht einstellbar
GESPERRT_TEXT = 'Leselauf: gesperrt'
SPIEGEL_TEXT = 'Lesetor: Antwort von Home Assistant verworfen (Inhalt unzulaessig)'
INTERN_TEXT = 'Lesetor: interner Fehler'
ABLAGE_VOLL_TEXT = 'Lesetor: Ablage voll'
MAX_TEMPLATE = 64 * 1024
MIN_TOKEN = 32                         # Zeichen; ein kurzer Zugang (z. B. 'on') liesse die Spiegel-Pruefung legitime Antworten verwerfen
ABWEISUNG_LOG_S = 60                   # hoechstens eine Log-Zeile je Minute fuer Abweisungen an der Verbindungsgrenze
MAX_ABLAGE = 2 * 1024 * 1024           # je POST
MAX_ABLAGE_EIDS = 200                  # verschiedene Entities in der Ablage
MAX_ABLAGE_SUMME = 32 * 1024 * 1024    # Summe der Koerper (je eid der letzte Stand) im Speicher
MAX_EID = 200                          # Zeichen
MAX_DATEI = 5 * 1024 * 1024
MAX_ANTWORT = 64 * 1024 * 1024         # Antwort von HA (Verlauf kann gross sein)
VERBINDUNG_S = 20                      # Lese-Zeitlimit je Verbindung am Tor
VERBINDUNG_AUSKUNFT_S = 5              # Lese-Zeitlimit je Verbindung an der Auskunft
GLEICHZEITIG_TOR = 48                  # gleichzeitige Verbindungen je Lauscher; darueber sofort schliessen
GLEICHZEITIG_AUSKUNFT = 16

RE_EID = re.compile(r'^[a-z_]+\.[a-z0-9_]+$')
RE_NAME = re.compile(r'^[A-Za-z0-9_][A-Za-z0-9_.-]{0,63}$')
RE_ZEIT = re.compile(r'^(?:[0-9A-Za-z:._+-]|%(?:2[bB]|3[aA]))+$')
RE_QUERY = re.compile(r'^[A-Za-z0-9_.,:=&%+~-]*$')
RE_CTYPE = re.compile(r'^[a-z]+/[a-z0-9.+-]+(; ?charset=[A-Za-z0-9_-]+)?$')
RE_ZAHL = re.compile(r'^[0-9]{1,12}$')
LESEN_FEST = {'/api/', '/api/config', '/api/states'}


def jetzt_iso():
    return dt.datetime.now().astimezone().isoformat(timespec='seconds')


def sauber(s, n=200):
    """Text fuer Log und Auskunft: druckbares ASCII, gekuerzt."""
    return ''.join(c if 32 <= ord(c) < 127 else '?' for c in str(s))[:n]


def ohne_query(ziel):
    """Pfad fuer Log und letzte Sperre: ohne Query; bei einer absoluten URL nur ihr Pfad (nie Userinfo/Host); sonst '<ziel ungueltig>'."""
    z = str(ziel)
    if not z.startswith('/'):
        if '://' in z:
            try:
                z = urllib.parse.urlsplit(z).path or '/'
            except Exception:
                return '<ziel ungueltig>'
        else:
            return '<ziel ungueltig>'
    return sauber(z.split('?', 1)[0])


def regel(methode, roh):
    """(methode, Anfrageziel roh) -> ('lesen'|'ablegen'|'auskunft'|'gesperrt', pfad, query, eid). Prueft roh, dekodiert nie."""
    if not roh.startswith('/') or roh.startswith('//'):
        return 'gesperrt', roh, '', None
    if any(not (33 <= ord(c) <= 126) for c in roh) or '#' in roh or '\\' in roh or '..' in roh or '//' in roh:
        return 'gesperrt', roh, '', None
    pfad, _, query = roh.partition('?')
    if any(s in ('.', '..') for s in pfad.split('/')):
        return 'gesperrt', pfad, query, None
    if pfad.startswith('/lesetor/'):
        return ('auskunft' if methode == 'GET' and not query else 'gesperrt'), pfad, query, None
    eid = pfad[len('/api/states/'):] if pfad.startswith('/api/states/') else ''
    eid_ok = 0 < len(eid) <= MAX_EID and RE_EID.match(eid) is not None
    if methode == 'GET':
        if pfad.startswith('/api/history/period') and RE_QUERY.match(query):
            rest = pfad[len('/api/history/period'):]
            if rest == '' or (rest.startswith('/') and RE_ZEIT.match(rest[1:])):
                return 'lesen', pfad, query, None
            return 'gesperrt', pfad, query, None
        if '?' in roh:
            return 'gesperrt', pfad, query, None
        if pfad in LESEN_FEST:
            return 'lesen', pfad, '', None
        if eid_ok:
            return 'lesen', pfad, '', eid
        return 'gesperrt', pfad, query, None
    if methode == 'POST' and '?' not in roh:
        if pfad == '/api/template':
            return 'lesen', pfad, '', None
        if eid_ok:
            return 'ablegen', pfad, '', eid
    return 'gesperrt', pfad, query, None


def kopf_kaputt(nachricht):
    """Ein Kopf des Skripts mit Fortsetzungszeile (obs-fold), CR, LF, NUL oder anderem Steuerzeichen im Namen oder Wert -> Grund, sonst None."""
    for k, v in nachricht.items():
        for c in str(k) + str(v):
            o = ord(c)
            if (o < 32 and c != '\t') or o == 127:
                return 'Steuerzeichen oder Fortsetzungszeile im Kopf'
        if str(k) != str(k).strip() or not str(k):
            return 'Kopfname mit Leerraum'
    return None


def _hex_ip_port(a):
    ip, port = a
    return '%s:%04X' % (''.join('%02X' % int(x) for x in reversed(ip.split('.'))), int(port))


def von_ermitteln(client, server):
    """Wer hat geschrieben? Basisname des Skripts (erstes *.py-Argument) des Prozesses, der die Loopback-Verbindung haelt -- ueber
    /proc/net/tcp und /proc/<pid>/fd. Nichts raten: geht etwas nicht eindeutig, None (das Feld bleibt weg)."""
    try:
        if not client[0].startswith('127.'):
            return None
        lok, rem = _hex_ip_port(client), _hex_ip_port(server)
        ino = None
        with open('/proc/net/tcp') as f:
            for z in f.read().splitlines()[1:]:
                t = z.split()
                if len(t) > 9 and t[1] == lok and t[2] == rem:
                    ino = t[9]
        if not ino or ino == '0':
            return None
        ziel = 'socket:[%s]' % ino
        treffer = set()
        for pid in os.listdir('/proc'):
            if not pid.isdigit():
                continue
            try:
                for fd in os.listdir('/proc/%s/fd' % pid):
                    try:
                        if os.readlink('/proc/%s/fd/%s' % (pid, fd)) == ziel:
                            treffer.add(pid)
                            break
                    except OSError:
                        pass
            except OSError:
                pass
        if len(treffer) != 1:
            return None
        with open('/proc/%s/cmdline' % treffer.pop(), 'rb') as f:
            args = [a.decode('ascii', 'replace') for a in f.read().split(b'\0') if a]
        name = next((os.path.basename(a) for a in args[1:] if a.endswith('.py')), os.path.basename(args[0]) if args else '')
        name = re.sub(r'[^A-Za-z0-9_.-]', '_', name)[:64]
        return name or None
    except Exception:
        return None


class _Server(http.server.ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True
    request_queue_size = 64
    grenze = GLEICHZEITIG_TOR

    def server_activate(self):
        self._sem = threading.BoundedSemaphore(self.grenze)
        self.abgewiesen = 0
        super().server_activate()

    def process_request(self, request, client_address):
        """Obergrenze gleichzeitiger Verbindungen je Lauscher: darueber sofort schliessen (der eine Lauscher hungert den anderen nicht aus)."""
        if not self._sem.acquire(blocking=False):
            self.abgewiesen += 1
            self.shutdown_request(request)
            cb = getattr(self, 'bei_abweisung', None)
            if cb is not None:
                try:
                    cb(self)
                except Exception:
                    pass
            return
        try:
            super().process_request(request, client_address)
        except Exception:
            self._sem.release()
            raise

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self._sem.release()

    def handle_error(self, request, client_address):   # abgebrochene Verbindung o. ae.: still (nie ein Traceback mit Anfrage-Inhalt)
        pass


class _AuskunftServer(_Server):
    grenze = GLEICHZEITIG_AUSKUNFT


class Tor:
    """Das Tor im Prozess: zwei Lauscher (Tor fest auf Loopback, Auskunft einstellbar). log: Funktion fuer eine Zeile (Vorgabe stdout)."""

    def __init__(self, ziel, token, ablage, port=8771, port_auskunft=8772, bind_auskunft='0.0.0.0', dateien=None, zeitlimit=55, log=None):
        u = urllib.parse.urlsplit(ziel)
        try:
            u.port                                     # wirft bei ':abc' oder ausserhalb 0..65535
        except ValueError:
            raise ValueError('--ziel: Port unbrauchbar')
        if u.scheme not in ('http', 'https') or not u.hostname or u.username is not None or u.password is not None or '@' in u.netloc \
                or u.query or u.fragment or u.port == 0 or any(not (33 <= ord(c) <= 126) for c in ziel):
            raise ValueError('--ziel: http(s)://host[:port][/pfad] ohne Zugang, Query, Fragment')
        if not token or any(ord(c) < 33 or ord(c) > 126 for c in token):
            raise ValueError('LESETOR_TOKEN leer oder mit Leer-/Steuerzeichen')
        if len(token) < MIN_TOKEN:
            raise ValueError('LESETOR_TOKEN kuerzer als %d Zeichen' % MIN_TOKEN)
        self._u = u
        self._prefix = u.path.rstrip('/')
        self._tok = token
        self._tokb = token.encode('ascii')
        self.ziel_host = '%s://%s' % (u.scheme, u.netloc)
        self.ablage_dir = os.path.abspath(ablage)
        os.makedirs(self.ablage_dir, exist_ok=True)
        self.dateien = {}
        for k, v in (dateien or {}).items():
            if not RE_NAME.match(k):
                raise ValueError('--datei: Name %r unzulaessig' % k)
            self.dateien[k] = v
        self.zeitlimit = zeitlimit
        self.log = log or (lambda z: print(z, flush=True))
        self.seit = jetzt_iso()
        self.lock = threading.Lock()
        self.zaehler = {'gelesen': 0, 'abgelegt': 0, 'gesperrt': 0, 'fehler': 0, 'abgewiesen': 0}
        self._abw_log = None                 # Zeitpunkt der letzten Log-Zeile zu Abweisungen
        self._abw_seit = 0                   # Abweisungen seit dieser Zeile
        self.letzte_sperre = None
        self.letzte_ablage = None
        self.letzter_fehler = None
        self.ablage = {}
        self._ablage_b = {}
        self.max_eids, self.max_summe = MAX_ABLAGE_EIDS, MAX_ABLAGE_SUMME   # Grenzen der Ablage (der Selbsttest setzt kleinere)
        self._port_wunsch = (port, port_auskunft, bind_auskunft)
        self._server = []
        self._threads = []

    def __repr__(self):
        return 'Tor(%s)' % self.ziel_host      # nie das Token

    # -------------------------------------------------- Zaehlen
    def sperre(self, methode, pfad, wo='tor'):
        with self.lock:
            self.zaehler['gesperrt'] += 1
            self.letzte_sperre = {'zeit': jetzt_iso(), 'methode': sauber(methode, 20), 'pfad': ohne_query(pfad)}
        self.log('%s SPERRE %s %s%s' % (jetzt_iso(), sauber(methode, 20), ohne_query(pfad), '' if wo == 'tor' else ' (Auskunft)'))

    def fehler(self, methode, pfad, grund):
        with self.lock:
            self.zaehler['fehler'] += 1
            self.letzter_fehler = {'zeit': jetzt_iso(), 'methode': sauber(methode, 20), 'pfad': ohne_query(pfad), 'grund': sauber(grund, 160)}
        self.log('%s FEHLER %s %s %s' % (jetzt_iso(), sauber(methode, 20), ohne_query(pfad), sauber(grund, 160)))

    def abweisung(self, server):
        """Verbindung an der Obergrenze sofort geschlossen: gezaehlt; eine Log-Zeile hoechstens je ABWEISUNG_LOG_S (kein Log-Sturm)."""
        jetzt = time.monotonic()
        with self.lock:
            self.zaehler['abgewiesen'] += 1
            self._abw_seit += 1
            if self._abw_log is not None and jetzt - self._abw_log < ABWEISUNG_LOG_S:
                return
            self._abw_log, n, self._abw_seit = jetzt, self._abw_seit, 0
        self.log('%s ABGEWIESEN %s: Verbindungsgrenze %d erreicht (%d seit der letzten Zeile)' % (
            jetzt_iso(), 'Auskunft' if isinstance(server, _AuskunftServer) else 'Tor', server.grenze, n))

    def zustand(self):
        with self.lock:
            return {'fassung': FASSUNG, 'seit': self.seit, 'ziel_host': self.ziel_host, 'zaehler': dict(self.zaehler),
                    'letzte_sperre': self.letzte_sperre, 'letzte_ablage': self.letzte_ablage, 'letzter_fehler': self.letzter_fehler,
                    'ablage': sorted(self.ablage)[:MAX_ABLAGE_EIDS], 'dateien': sorted(self.dateien)}

    def spiegelt(self, *teile):
        """Enthaelt etwas, das nach unten ginge, den echten Zugang (auch ohne 'Bearer ')?"""
        return any(self._tokb in (t if isinstance(t, bytes) else str(t).encode('latin-1', 'replace')) for t in teile)

    # -------------------------------------------------- HA
    def weiter(self, methode, pfad, query, body):
        """-> (status, content_type geprueft, body) von HA. Nur feste Koepfe nach oben, nie ein Kopf des Skripts.
        Wirft socket.timeout, OSError, HTTPException (auch: abgeschnitten, zu gross, komprimiert, Zugang gespiegelt -> Spiegel)."""
        u = self._u
        if u.scheme == 'https':
            c = http.client.HTTPSConnection(u.hostname, u.port or 443, timeout=self.zeitlimit, context=ssl.create_default_context())
        else:
            c = http.client.HTTPConnection(u.hostname, u.port or 80, timeout=self.zeitlimit)
        try:
            h = {'Authorization': 'Bearer ' + self._tok, 'Accept': 'application/json', 'Accept-Encoding': 'identity', 'Connection': 'close'}
            if body is not None:
                h['Content-Type'] = 'application/json'
            c.request(methode, self._prefix + pfad + ('?' + query if query else ''), body=body, headers=h)
            r = c.getresponse()
            cl = r.getheader('Content-Length')
            if cl is not None and (not RE_ZAHL.match(cl.strip()) or int(cl.strip()) > MAX_ANTWORT):
                raise http.client.HTTPException('Content-Length unbrauchbar oder zu gross')
            teile, n = [], 0
            while True:
                x = r.read(1 << 20)
                if not x:
                    break
                n += len(x)
                if n > MAX_ANTWORT:
                    raise http.client.HTTPException('Antwort groesser %d B' % MAX_ANTWORT)
                teile.append(x)
            b = b''.join(teile)
            if cl is not None and len(b) != int(cl.strip()):
                raise http.client.HTTPException('Antwort abgeschnitten (%d von %s B)' % (len(b), cl.strip()))
            if r.chunked and r.chunk_left is not None:
                raise http.client.HTTPException('Antwort abgeschnitten (chunked ohne Ende)')
            ce = (r.getheader('Content-Encoding') or 'identity').strip().lower()
            if ce != 'identity':
                raise http.client.HTTPException('Antwort komprimiert')
            if self.spiegelt(b, *(v for _k, v in r.getheaders())):
                raise _Spiegel()
            ct = (r.getheader('Content-Type') or '').strip()
            return r.status, (ct if RE_CTYPE.match(ct) else 'application/octet-stream'), b
        finally:
            c.close()

    # -------------------------------------------------- Ablage
    def ablegen(self, eid, daten, groesse, von):
        """-> (code, rec|text). Grenzen: MAX_ABLAGE_EIDS verschiedene eids, MAX_ABLAGE_SUMME Bytes (je eid der letzte Stand).
        Erst die Datei (atomar), dann der Speicher; scheitert die Datei: 500, keine Reste."""
        rec = {'eid': eid, 'state': daten.get('state'), 'attributes': daten.get('attributes') or {}, 'zeit': jetzt_iso()}
        if von:
            rec['von'] = von
        with self.lock:
            neu = eid not in self.ablage
            summe = sum(self._ablage_b.values()) - self._ablage_b.get(eid, 0) + groesse
            if (neu and len(self.ablage) >= self.max_eids) or summe > self.max_summe:
                voll = True
            else:
                voll = False
        if voll:
            self.fehler('POST', '/api/states/' + eid, 'Ablage voll')
            return 507, ABLAGE_VOLL_TEXT
        pf = os.path.join(self.ablage_dir, eid + '.json')
        tmp = os.path.join(self.ablage_dir, '.%s.%d.neu' % (eid, threading.get_ident()))
        try:
            with open(tmp, 'w', encoding='ascii') as f:
                json.dump(rec, f, ensure_ascii=True, sort_keys=True)
                f.write('\n')
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, pf)
        except Exception as e:
            try:
                os.remove(tmp)
            except OSError:
                pass
            self.fehler('POST', '/api/states/' + eid, 'Ablage-Datei: %s' % type(e).__name__)
            return 500, 'Lesetor: Ablage nicht schreibbar'
        with self.lock:
            self.ablage[eid] = rec
            self._ablage_b[eid] = groesse
            self.zaehler['abgelegt'] += 1
            self.letzte_ablage = {'zeit': rec['zeit'], 'eid': eid}
        return 200, rec

    # -------------------------------------------------- Dateien
    def datei(self, name):
        """-> (status, pfad|None). Nur freigegebene Namen; Glob: nach Dateiname die letzte regulaere Datei (kein Symlink, kein Hardlink)
        im Ordner des Musters."""
        muster = self.dateien.get(name)
        if muster is None:
            return 404, None
        ordner = os.path.realpath(os.path.dirname(os.path.abspath(muster)))
        kand = []
        for p in glob.glob(os.path.abspath(muster)):
            try:
                st = os.lstat(p)
            except OSError:
                continue
            if stat.S_ISREG(st.st_mode) and st.st_nlink == 1 and os.path.dirname(os.path.realpath(p)) == ordner:
                kand.append(p)
        if not kand:
            return 404, None
        p = max(kand, key=os.path.basename)
        if os.lstat(p).st_size > MAX_DATEI:
            return 413, p
        return 200, p

    # -------------------------------------------------- Lauscher
    def start(self):
        port, port_a, bind_a = self._port_wunsch
        tor = self

        class H(_Handler):
            pass
        H.tor, H.auskunft_nur, H.timeout = tor, False, VERBINDUNG_S

        class A(_Handler):
            pass
        A.tor, A.auskunft_nur, A.timeout = tor, True, VERBINDUNG_AUSKUNFT_S
        s1 = _Server((TOR_HOST, port), H)
        try:
            s2 = _AuskunftServer((bind_a, port_a), A)
        except Exception:
            s1.server_close()
            raise
        s1.bei_abweisung = s2.bei_abweisung = self.abweisung
        self._server = [s1, s2]
        self.port = s1.server_address[1]
        self.port_auskunft = s2.server_address[1]
        self.bind_auskunft = bind_a
        for s in self._server:
            t = threading.Thread(target=s.serve_forever, kwargs={'poll_interval': 0.2}, daemon=True)
            t.start()
            self._threads.append(t)
        return self

    def stop(self):
        for s in self._server:
            s.shutdown()
            s.server_close()
        self._server = []


class _Spiegel(Exception):
    """Die Antwort von oben traegt den echten Zugang."""


class _Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.0'      # eine Anfrage je Verbindung, kein Keep-Alive
    timeout = VERBINDUNG_S
    server_version = 'lesetor'
    sys_version = ''
    tor = None
    auskunft_nur = False

    def log_message(self, *a):        # still: nie ein Kopf, nie ein Koerper
        pass

    def send_error(self, code, message=None, explain=None):
        """Abweisungen von http.server selbst (kaputte Anfragezeile, zu lange Zeile, zu viele Koepfe): gezaehlt, eine Zeile, fester Text."""
        try:
            if self.tor is not None:
                self.tor.sperre(getattr(self, 'command', None) or '-', '<anfrage abgewiesen %s>' % code, 'auskunft' if self.auskunft_nur else 'tor')
        except Exception:
            pass
        self.close_connection = True
        try:
            body = json.dumps({'message': 'Lesetor: Anfrage abgewiesen'}).encode('ascii')
            self.request_version = 'HTTP/1.0'
            self.send_response(code)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Connection', 'close')
            self.end_headers()
            self.wfile.write(body)
        except Exception:
            pass

    def __getattr__(self, name):      # jede Methode (auch 'get', 'CONNECT', 'PUT') landet in _alle
        if name.startswith('do_'):
            return self._alle
        raise AttributeError(name)

    def _antwort(self, code, body, ctype='application/json', extra=None):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, ensure_ascii=True, sort_keys=True).encode('ascii')
        self.close_connection = True
        self.send_response(code)
        if ctype:
            self.send_header('Content-Type', ctype)
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Connection', 'close')
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(body)

    def _gesperrt(self, pfad):
        if self.auskunft_nur:
            self.tor.sperre(self.command, pfad, 'auskunft')
            return self._antwort(404, {'message': 'nicht gefunden'})
        self.tor.sperre(self.command, pfad)
        return self._antwort(403, {'message': GESPERRT_TEXT})

    def _koerper(self, grenze):
        """-> (bytes, None) oder (None, (code, text)). Nur mit Content-Length (ASCII-Ziffern); Transfer-Encoding wird vorher gesperrt."""
        cl = self.headers.get('Content-Length')
        if cl is None:
            return None, (411, 'Content-Length fehlt')
        if not RE_ZAHL.match(cl.strip()):
            return None, (400, 'Content-Length unlesbar')
        n = int(cl.strip())
        if n > grenze:
            return None, (413, 'Koerper groesser %d B' % grenze)
        b = self.rfile.read(n)
        if len(b) != n:
            return None, (400, 'Koerper unvollstaendig')
        return b, None

    def _alle(self):
        """Fang um den ganzen Handler: keine Anfrage endet ohne Antwort und ohne Zaehler."""
        try:
            return self._alle_innen()
        except Exception as e:
            try:
                self.tor.fehler(self.command, '<intern>', 'interner Fehler: %s' % type(e).__name__)
                self._antwort(500, {'message': INTERN_TEXT})
            except Exception:
                pass

    def _alle_innen(self):
        tor, m = self.tor, self.command
        # das Anfrageziel ROH aus der Anfragezeile (http.server kuerzt fuehrende '//' in self.path); HTTP/0.9 (ohne Version) ganz abgelehnt
        w = (self.requestline or '').split()
        if len(w) != 3:
            if self.auskunft_nur:
                tor.sperre(m, '<HTTP/0.9>', 'auskunft')
            else:
                tor.sperre(m, '<HTTP/0.9>')
            self.request_version = 'HTTP/1.0'
            return self._antwort(400, {'message': 'Lesetor: Anfrage abgewiesen'})
        roh = w[1]
        grund = kopf_kaputt(self.headers)
        if grund:
            tor.sperre(m, roh, 'auskunft' if self.auskunft_nur else 'tor')
            return self._antwort(400, {'message': 'Lesetor: Anfrage abgewiesen'})
        art, pfad, query, eid = regel(m, roh)
        upg = self.headers.get('Upgrade') or 'upgrade' in (self.headers.get('Connection') or '').lower()
        if upg or self.headers.get('Transfer-Encoding') is not None:
            art = 'gesperrt'
        if art == 'auskunft':
            return self._auskunft(pfad)
        if self.auskunft_nur or art == 'gesperrt':
            return self._gesperrt(roh)
        if art == 'ablegen':
            b, f = self._koerper(MAX_ABLAGE)
            if f:
                tor.fehler(m, pfad, f[1])
                return self._antwort(f[0], {'message': f[1]})
            try:
                d = json.loads(b.decode('utf-8'))
                if not isinstance(d, dict) or d.get('state') is None or not isinstance(d.get('attributes', {}), (dict, type(None))):
                    raise ValueError('kein {state, attributes}')
            except Exception as e:
                tor.fehler(m, pfad, 'JSON: %s' % type(e).__name__)
                return self._antwort(400, {'message': 'Invalid JSON specified.'})
            code, rec = tor.ablegen(eid, d, len(b), von_ermitteln(self.client_address, self.server.server_address))
            if code != 200:
                return self._antwort(code, {'message': rec})
            return self._antwort(200, {'entity_id': eid, 'state': str(rec['state']), 'attributes': rec['attributes'],
                                       'last_changed': rec['zeit'], 'last_updated': rec['zeit'], 'context': {'id': 'lesetor'}})
        # lesen
        body = None
        if m == 'POST':
            body, f = self._koerper(MAX_TEMPLATE)
            if f:
                tor.fehler(m, pfad, f[1])
                return self._antwort(f[0], {'message': f[1]})
        try:
            st, ct, b = tor.weiter(m, pfad, query, body)
        except _Spiegel:
            tor.fehler(m, pfad, 'Antwort verworfen (Inhalt unzulaessig)')
            return self._antwort(502, {'message': SPIEGEL_TEXT})
        except (socket.timeout, TimeoutError):
            tor.fehler(m, pfad, 'Zeitablauf %s s' % tor.zeitlimit)
            return self._antwort(504, {'message': 'Lesetor: Home Assistant antwortet nicht (Zeitablauf)'})
        except (OSError, http.client.HTTPException) as e:
            tor.fehler(m, pfad, 'HA nicht erreichbar oder Antwort unbrauchbar: %s' % type(e).__name__)
            return self._antwort(502, {'message': 'Lesetor: Home Assistant nicht erreichbar oder Antwort unbrauchbar (%s)' % type(e).__name__})
        with tor.lock:
            tor.zaehler['gelesen'] += 1
        return self._antwort(st, b, ct)

    def _auskunft(self, pfad):
        tor = self.tor
        if pfad == '/lesetor/zustand':
            return self._antwort(200, tor.zustand())
        if pfad.startswith('/lesetor/ablage/'):
            eid = pfad[len('/lesetor/ablage/'):]
            with tor.lock:
                rec = tor.ablage.get(eid) if RE_EID.match(eid) else None
            if rec is None:
                return self._antwort(404, {'message': 'nicht abgelegt'})
            return self._antwort(200, rec)
        if pfad.startswith('/lesetor/datei/'):
            name = pfad[len('/lesetor/datei/'):]
            st, p = tor.datei(name) if RE_NAME.match(name) else (404, None)
            if st != 200:
                return self._antwort(st, {'message': 'nicht freigegeben oder nicht da' if st == 404 else 'zu gross'})
            try:
                fd = os.open(p, os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0))
                with os.fdopen(fd, 'rb') as f:
                    b = f.read(MAX_DATEI + 1)
                    mt = os.fstat(f.fileno()).st_mtime
            except OSError:
                return self._antwort(404, {'message': 'nicht lesbar'})
            if len(b) > MAX_DATEI:
                return self._antwort(413, {'message': 'zu gross'})
            if tor.spiegelt(b):
                tor.fehler('GET', pfad, 'Datei verworfen (Inhalt unzulaessig)')
                return self._antwort(502, {'message': SPIEGEL_TEXT})
            return self._antwort(200, b, 'application/json' if p.endswith('.json') else 'text/plain',
                                 {'X-Lesetor-Datei': sauber(os.path.basename(p), 120),
                                  'X-Lesetor-Mtime': dt.datetime.fromtimestamp(mt).astimezone().isoformat(timespec='seconds')})
        return self._antwort(404, {'message': 'unbekannt'})


# ====================================================== Dienst
def token_aus_umgebung():
    """LESETOR_TOKEN lesen und aus os.environ entfernen (Kindprozesse erben es nicht)."""
    return (os.environ.pop('LESETOR_TOKEN', None) or '').strip()


def dienst(a):
    tok = token_aus_umgebung()
    if not tok:
        print('LESETOR FEHLER: Umgebungsvariable LESETOR_TOKEN fehlt -- Dienst startet nicht', flush=True)
        return 2
    if not a.ziel or not a.ablage:
        print('LESETOR FEHLER: --ziel und --ablage sind Pflicht', flush=True)
        return 2
    dat = {}
    for d in a.datei or []:
        k, s, v = d.partition('=')
        if not s or not v:
            print('LESETOR FEHLER: --datei NAME=PFAD erwartet', flush=True)
            return 2
        dat[k] = v
    try:
        tor = Tor(a.ziel, tok, a.ablage, a.port, a.port_auskunft, a.bind_auskunft, dat, a.zeitlimit).start()
    except Exception as e:
        print('LESETOR FEHLER: Start: %s' % sauber('%s: %s' % (type(e).__name__, e)), flush=True)
        return 2
    ende = threading.Event()
    signal.signal(signal.SIGTERM, lambda *_: ende.set())
    signal.signal(signal.SIGINT, lambda *_: ende.set())
    print('%s bereit: tor %s:%d . auskunft %s:%d . ziel %s' % (FASSUNG, TOR_HOST, tor.port, tor.bind_auskunft, tor.port_auskunft, tor.ziel_host), flush=True)
    while not ende.wait(1.0):
        pass
    tor.stop()
    print('%s beendet' % FASSUNG, flush=True)
    return 0


# ====================================================== Selbsttest
def _roh(port, daten, host='127.0.0.1', warte=10):
    """Rohe Anfrage (bytes) -> (status, kopf-dict klein, body). Liest bis die Gegenseite schliesst."""
    s = socket.create_connection((host, port), timeout=warte)
    try:
        s.sendall(daten)
        try:
            s.shutdown(socket.SHUT_WR)
        except OSError:
            pass
        buf = b''
        while True:
            try:
                x = s.recv(65536)
            except (ConnectionResetError, socket.timeout):
                break
            if not x:
                break
            buf += x
    finally:
        s.close()
    kopf, _, body = buf.partition(b'\r\n\r\n')
    zeilen = kopf.decode('latin-1').split('\r\n')
    try:
        st = int(zeilen[0].split()[1])
    except Exception:
        st = 0
    h = {}
    for z in zeilen[1:]:
        k, _, v = z.partition(':')
        h[k.strip().lower()] = v.strip()
    return st, h, body


def _anfrage(port, methode, pfad, body=None, kopf=None, host='127.0.0.1'):
    k = {'Host': 'x', 'Authorization': 'Bearer ' + 'PLATZHALTER'}
    k.update(kopf or {})
    if body is not None:
        k.setdefault('Content-Length', str(len(body)))
    roh = ('%s %s HTTP/1.1\r\n' % (methode, pfad) + ''.join('%s: %s\r\n' % kv for kv in k.items()) + '\r\n').encode('latin-1') + (body or b'')
    return _roh(port, roh, host)


class _Attrappe:
    """HA-Attrappe: protokolliert JEDE Anfrage (Methode, Ziel, Koepfe, Koerper)."""

    def __init__(self):
        self.log = []
        at = self

        class H(http.server.BaseHTTPRequestHandler):
            protocol_version = 'HTTP/1.0'

            def log_message(self, *a):
                pass

            def __getattr__(self, name):
                if name.startswith('do_'):
                    return self._alle
                raise AttributeError(name)

            def _alle(self):
                n = int(self.headers.get('Content-Length') or 0)
                b = self.rfile.read(n) if n else b''
                at.log.append({'m': self.command, 'p': self.path, 'k': {k.lower(): v for k, v in self.headers.items()}, 'b': b})
                p = self.path[len('/core'):] if self.path.startswith('/core/') else self.path   # Praefix-Probe (--ziel .../core)
                ct = 'application/json'
                auth = self.headers.get('Authorization') or ''
                roh = {'/api/states/sensor.pruef_kurz': b'HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: 1000\r\n\r\n{"a": 1}',
                       '/api/states/sensor.pruef_kurzchunk': b'HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nTransfer-Encoding: chunked\r\n\r\n10\r\n{"a": 1',
                       '/api/states/sensor.pruef_chunk': b'HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nTransfer-Encoding: chunked\r\n\r\n'
                                                         b'4\r\n{"a"\r\n4\r\n: 1}\r\n0\r\n\r\n',
                       '/api/states/sensor.pruef_gzip': b'HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Encoding: gzip\r\nContent-Length: 4\r\n\r\nabcd',
                       '/api/states/sensor.pruef_spiegelkopf': ('HTTP/1.1 200 OK\r\nContent-Type: application/json; echo="%s"\r\nContent-Length: 2\r\n\r\n{}'
                                                                % auth).encode('latin-1')}
                if p in roh:
                    self.wfile.write(roh[p])
                    self.close_connection = True
                    return
                if p == '/api/states/sensor.pruef_spiegel':
                    st, out = 200, {'gesehen': auth}
                elif p == '/api/states/sensor.pruef_spiegel500':
                    st, out, ct = 500, ('<html>Fehler: Zugang %s</html>' % auth.split(' ')[-1]).encode(), 'text/html'
                elif p == '/api/states/sensor.pruef_html':
                    st, out, ct = 200, b'{}', 'text/html; foo=bar'
                elif p == '/api/':
                    st, out = 200, {'message': 'API running.'}
                elif p == '/api/config':
                    st, out = 200, {'version': 'pruef', 'time_zone': 'UTC'}
                elif p == '/api/states':
                    st, out = 200, [{'entity_id': 'sensor.pruef_da', 'state': '1'}]
                elif p == '/api/states/sensor.pruef_da':
                    st, out = 200, {'entity_id': 'sensor.pruef_da', 'state': '1', 'attributes': {'a': 1}}
                elif p == '/api/states/sensor.pruef_langsam':
                    import time
                    time.sleep(3)
                    st, out = 200, {}
                elif p.startswith('/api/states/'):
                    st, out = 404, {'message': 'Entity not found.'}
                elif p.startswith('/api/history/period'):
                    st, out = 200, [[{'entity_id': 'sensor.pruef_da', 'state': '1', 'last_changed': '2026-01-01T00:00:00+00:00'}]]
                elif p == '/api/template':
                    st, out, ct = 200, ('R%d' % len(b)).encode(), 'text/plain; charset=utf-8'
                else:
                    st, out = 200, {'attrappe': 'haette ausgefuehrt'}
                if not isinstance(out, bytes):
                    out = json.dumps(out).encode()
                self.send_response(st)
                self.send_header('Content-Type', ct)
                self.send_header('X-Attrappe', 'ja')
                self.send_header('Content-Length', str(len(out)))
                self.end_headers()
                self.wfile.write(out)
        self.s = _Server(('127.0.0.1', 0), H)
        self.port = self.s.server_address[1]
        threading.Thread(target=self.s.serve_forever, kwargs={'poll_interval': 0.1}, daemon=True).start()

    def stop(self):
        self.s.shutdown()
        self.s.server_close()


def selbsttest():
    import shutil
    import subprocess
    import tempfile
    import time
    ok = [0]
    fehl = []

    def ck(name, bed, info=None):
        if bed:
            ok[0] += 1
        else:
            fehl.append(name)
            print('FEHL', name, '' if info is None else sauber(info, 200), flush=True)

    echt = 'ECHT' + '-pruef-' + str(os.getpid()) + '-zugang-' + 'x' * 16
    td = tempfile.mkdtemp(prefix='lesetor_st_')
    logz = []
    antworten = []
    at = _Attrappe()
    try:
        tor = Tor('http://127.0.0.1:%d/' % at.port, echt, os.path.join(td, 'ablage'), 0, 0, '127.0.0.1',
                  {'plan': os.path.join(td, 'd', 'plan_*.json'), 'kette': os.path.join(td, 'd', 'kette.json'),
                   'gross': os.path.join(td, 'd', 'gross.txt'), 'fehlt': os.path.join(td, 'd', 'nix.json')},
                  zeitlimit=2, log=logz.append).start()
        P, PA = tor.port, tor.port_auskunft

        def q(m, p, body=None, kopf=None, port=None):
            r = _anfrage(port or P, m, p, body, kopf)
            antworten.append(r)
            return r

        def neu():
            n = len(at.log)
            return lambda: at.log[n:]

        # ---- Regel 1: durchgereicht, genau eine Anfrage mit echtem Token, ohne Platzhalter
        for p in ('/api/', '/api/config', '/api/states', '/api/states/sensor.pruef_da'):
            sieh = neu()
            st, h, b = q('GET', p)
            L = sieh()
            ck('lesen %s: 200 von HA' % p, st == 200 and h.get('x-attrappe') is None and json.loads(b) is not None)
            ck('lesen %s: genau 1 Anfrage, GET, gleicher Pfad' % p, len(L) == 1 and L[0]['m'] == 'GET' and L[0]['p'] == p)
            ck('lesen %s: echtes Token, kein Platzhalter' % p, len(L) == 1 and L[0]['k'].get('authorization') == 'Bearer ' + echt
               and 'PLATZHALTER' not in json.dumps(L[0]['k']))
        sieh = neu()
        st, h, b = q('GET', '/api/states/sensor.pruef_fehlt')
        ck('lesen 404 unveraendert (Status, Content-Type, Koerper)', st == 404 and h.get('content-type') == 'application/json'
           and json.loads(b) == {'message': 'Entity not found.'} and len(sieh()) == 1)
        hq = '/api/history/period/2026-12-03T10%3A00%3A00%2B00%3A00?filter_entity_id=sensor.pruef_da,sensor.pruef_b&end_time=2026-12-03T12%3A00%3A00Z&minimal_response&no_attributes=&significant_changes_only=0'
        sieh = neu()
        st, h, b = q('GET', hq, kopf={'Accept': 'application/json', 'X-Fremd': 'weg', 'Cookie': 'c=1'})
        L = sieh()
        ck('Verlauf mit Query (Flags ohne Wert) unveraendert weiter', st == 200 and len(L) == 1 and L[0]['p'] == hq)
        ck('nur Content-Type/Accept weiter, keine fremden Koepfe', len(L) == 1 and 'x-fremd' not in L[0]['k'] and 'cookie' not in L[0]['k']
           and L[0]['k'].get('accept') == 'application/json')
        sieh = neu()
        st, h, b = q('GET', '/api/history/period?filter_entity_id=sensor.pruef_da')
        ck('Verlauf ohne Zeit durch', st == 200 and len(sieh()) == 1)
        sieh = neu()
        tb = json.dumps({'template': '{{ 1 }}'}).encode()
        st, h, b = q('POST', '/api/template', tb, {'Content-Type': 'application/json'})
        L = sieh()
        ck('POST /api/template durch (Koerper, Antwort, Content-Type)', st == 200 and b == ('R%d' % len(tb)).encode() and len(L) == 1
           and L[0]['m'] == 'POST' and L[0]['b'] == tb and h.get('content-type', '').startswith('text/plain')
           and L[0]['k'].get('authorization') == 'Bearer ' + echt)
        sieh = neu()
        st, h, b = q('POST', '/api/template', b'x' * (MAX_TEMPLATE + 1), {'Content-Type': 'application/json'})
        ck('Vorlage ueber 64 kB: 413, nichts an HA', st == 413 and sieh() == [])

        # ---- Regel 2: abgelegt
        sieh = neu()
        body = json.dumps({'state': 'OK', 'attributes': {'x': [1, 2], 'n': 'pr\u00fcf'}}).encode()
        st, h, b = q('POST', '/api/states/sensor.pruef_x', body, {'Content-Type': 'application/json'})
        j = json.loads(b) if st == 200 else {}
        ck('Ablage: 200 im Format von HA', st == 200 and j.get('entity_id') == 'sensor.pruef_x' and j.get('state') == 'OK'
           and j.get('attributes') == {'x': [1, 2], 'n': 'pr\u00fcf'} and 'last_changed' in j and 'last_updated' in j)
        ck('Ablage: an HA kommt NICHTS an', sieh() == [])
        pf = os.path.join(td, 'ablage', 'sensor.pruef_x.json')
        try:
            rec = json.load(open(pf))
            roh_ = open(pf, 'rb').read()
        except Exception:
            rec, roh_ = {}, b'\x80'
        ck('Ablage-Datei: eid, state, attributes, zeit mit Zone, ASCII', rec.get('eid') == 'sensor.pruef_x' and rec.get('state') == 'OK'
           and rec.get('attributes', {}).get('x') == [1, 2] and re.search(r'[+-]\d\d:\d\d$', rec.get('zeit', '')) is not None
           and all(c < 128 for c in roh_))
        if os.path.isdir('/proc/net'):
            ck('Ablage: von = dieses Skript (ueber /proc ermittelt)', rec.get('von') == os.path.basename(sys.argv[0]))
        ck('Ablage: keine Reste .neu', not [f for f in os.listdir(os.path.join(td, 'ablage')) if f.endswith('.neu')])
        sieh = neu()
        st, h, b = q('GET', '/api/states/sensor.pruef_x')
        ck('GET nach Ablage: Wahrheit von HA (404), nie die Ablage', st == 404 and len(sieh()) == 1)
        st, h, b = q('GET', '/lesetor/ablage/sensor.pruef_x')
        ck('Auskunft /lesetor/ablage/<eid>', st == 200 and json.loads(b).get('state') == 'OK')
        st, h, b = q('GET', '/lesetor/ablage/sensor.pruef_nie')
        ck('Auskunft Ablage unbekannt: 404', st == 404)
        sieh = neu()
        r1 = q('POST', '/api/states/sensor.pruef_y', b'{kaputt', {'Content-Type': 'application/json'})
        r2 = q('POST', '/api/states/sensor.pruef_y', b'[1,2]', {'Content-Type': 'application/json'})
        r3 = q('POST', '/api/states/sensor.pruef_y', b'{"attributes": {}}', {'Content-Type': 'application/json'})
        r4 = q('POST', '/api/states/sensor.pruef_y', None, {'Content-Type': 'application/json'})
        ck('Ablage kaputt: 400/400/400/411, nichts an HA, nichts abgelegt', (r1[0], r2[0], r3[0], r4[0]) == (400, 400, 400, 411) and sieh() == []
           and 'sensor.pruef_y' not in tor.ablage)
        sieh = neu()
        st, h, b = _roh(P, ('POST /api/states/sensor.pruef_y HTTP/1.1\r\nHost: x\r\nContent-Type: application/json\r\nContent-Length: %d\r\n\r\n'
                            % (MAX_ABLAGE + 10)).encode() + b'{"state": "' + b'a' * 70000)
        ck('Ablage sehr gross (> 2 MB angekuendigt): 413, nichts an HA', st == 413 and sieh() == [])

        # ---- Regel 3: gesperrt
        g0 = tor.zaehler['gesperrt']
        faelle = [('POST', '/api/services/light/turn_on'), ('POST', '/api/services/input_number/set_value'), ('POST', '/api/events/pruef'),
                  ('POST', '/api/config/core/check_config'), ('PUT', '/api/states/sensor.pruef_x'), ('DELETE', '/api/states/sensor.pruef_x'),
                  ('PATCH', '/api/states/sensor.pruef_x'), ('GET', '/api/services'), ('GET', '/api/error_log'), ('GET', '/api/events'),
                  ('GET', '/api/camera_proxy/camera.pruef'), ('GET', '/auth/token'), ('GET', '/api/websocket'), ('HEAD', '/api/states'),
                  ('OPTIONS', '/api/states'), ('GET', '/api'), ('GET', '/api/states/'), ('GET', '/api/config/core'),
                  # Pfad-Tricks
                  ('POST', '/api/states/../services/x'), ('POST', '//api/services'), ('POST', '/api/states/x.y/../../services'),
                  ('GET', '/api/states/x.y/../../services'), ('GET', '//api/states'), ('GET', '/api/./states'),
                  ('get', '/api/states'), ('Get', '/api/states'), ('post', '/api/states/sensor.pruef_z'),
                  ('POST', '/api/states/sensor.pruef/z'), ('POST', '/api/states/sensor.pruef%5Fz'), ('POST', '/api/states/sensor.pr%C3%BCf'),
                  ('GET', '/api/states/sensor.pruef_da%2F..%2Fx'), ('GET', '/api/states/Sensor.pruef_da'), ('GET', '/api/states/sensor'),
                  ('GET', '/api/states#frag'), ('GET', '/api/states?x=1'), ('GET', '/api/states/sensor.pruef_da?x'),
                  ('POST', '/api/states/sensor.pruef_z?x=1'), ('POST', '/api/template?x=1'), ('GET', '/api/states\\..\\services'),
                  ('GET', 'http://127.0.0.1:%d/api/states' % at.port), ('GET', '*'), ('CONNECT', '127.0.0.1:%d' % at.port),
                  ('GET', '/api/history/period/2026%2F..%2Fx'), ('GET', '/api/history/period/a/b'), ('GET', '/api/history/period?x=<y>'),
                  ('GET', '/api/history/periodx'), ('POST', '/api/history/period'), ('GET', '/api/history/period/..'),
                  ('GET', '/api/history/period/..?filter_entity_id=sensor.pruef_da'), ('GET', '/lesetor/zustand?x=1')]
        for m, p in faelle:
            sieh = neu()
            st, h, b = q(m, p, b'{"state": "on"}' if m in ('POST', 'PUT', 'PATCH', 'post') else None, {'Content-Type': 'application/json'})
            try:
                jm = json.loads(b).get('message')
            except Exception:
                jm = None
            ck('gesperrt %s %s: 403 JSON, nichts an HA' % (m, sauber(p, 60)), st == 403 and (jm == GESPERRT_TEXT or m == 'HEAD') and sieh() == [])
        ck('gesperrt: jede Sperre gezaehlt', tor.zaehler['gesperrt'] - g0 == len(faelle))
        st, h, b = q('GET', '/lesetor/zustand')
        z = json.loads(b)
        ck('letzte Sperre ohne Query', z['letzte_sperre'] and z['letzte_sperre']['methode'] == 'GET' and z['letzte_sperre']['pfad'] == '/lesetor/zustand')
        sieh = neu()
        st, h, b = q('POST', '/api/services/switch/turn_on', b'{"entity_id": "switch.pruef"}', {'Content-Type': 'application/json'})
        st2, h2, b2 = q('GET', '/lesetor/zustand')
        ls = json.loads(b2)['letzte_sperre']
        ck('letzte Sperre: Methode und Pfad, kein Koerper', st == 403 and ls['methode'] == 'POST' and ls['pfad'] == '/api/services/switch/turn_on'
           and 'switch.pruef' not in b2.decode() and sieh() == [])
        for kopf in ({'Upgrade': 'websocket', 'Connection': 'Upgrade'}, {'Connection': 'keep-alive, Upgrade'}, {'Upgrade': 'h2c'}):
            sieh = neu()
            st, h, b = q('GET', '/api/states', kopf=kopf)
            ck('Upgrade %s: gesperrt, nichts an HA' % sorted(kopf), st == 403 and sieh() == [])
        sieh = neu()
        st, h, b = _roh(P, b'POST /api/states/sensor.pruef_c HTTP/1.1\r\nHost: x\r\nTransfer-Encoding: chunked\r\nContent-Type: application/json\r\n\r\n'
                        b'11\r\n{"state": "on"}  \r\n0\r\n\r\n')
        ck('POST mit Transfer-Encoding chunked: gesperrt, nichts abgelegt, nichts an HA', st == 403 and sieh() == [] and 'sensor.pruef_c' not in tor.ablage)
        sieh = neu()
        st, h, b = _roh(P, b'POST /api/template HTTP/1.1\r\nHost: x\r\nTransfer-Encoding: chunked\r\nContent-Length: 5\r\n\r\n0\r\n\r\n')
        ck('Vorlage mit chunked: gesperrt', st == 403 and sieh() == [])
        sieh = neu()
        st, h, b = _roh(P, b'GET /api/states HTTP/1.1\r\nHost: x\r\nX: ' + b'a' * 70000 + b'\r\n\r\n')
        ck('ueberlanger Kopf: abgewiesen, nichts an HA', st in (400, 431) and sieh() == [])
        sieh = neu()
        st, h, b = _roh(P, b'GET /api/states/sensor pruef HTTP/1.1\r\nHost: x\r\n\r\n')
        ck('eid mit Leerzeichen: abgewiesen, nichts an HA', st in (400, 403) and sieh() == [])
        sieh = neu()
        st, h, b = _roh(P, b'GARBAGE\r\n\r\n')
        ck('kaputte Anfragezeile: abgewiesen, nichts an HA', st != 200 and sieh() == [])

        # ---- Auskunfts-Lauscher: reicht nichts durch
        for m, p in (('GET', '/api/states'), ('GET', '/api/'), ('POST', '/api/states/sensor.pruef_a'), ('POST', '/api/template'),
                     ('POST', '/lesetor/zustand'), ('GET', '/'), ('GET', '//lesetor/zustand')):
            sieh = neu()
            g0 = tor.zaehler['gesperrt']
            st, h, b = q(m, p, b'{"state": "x", "template": "1"}' if m == 'POST' else None, {'Content-Type': 'application/json'}, port=PA)
            ck('Auskunft %s %s: 404, gezaehlt, nichts an HA' % (m, p), st == 404 and sieh() == [] and tor.zaehler['gesperrt'] == g0 + 1)
        ck('Auskunft: nichts abgelegt', 'sensor.pruef_a' not in tor.ablage)
        st, h, b = q('GET', '/lesetor/zustand', port=PA)
        z = json.loads(b)
        ck('Auskunft /lesetor/zustand: Felder', st == 200 and z.get('fassung') == FASSUNG and set(z['zaehler']) == {'gelesen', 'abgelegt', 'gesperrt', 'fehler', 'abgewiesen'}
           and z['ablage'] == ['sensor.pruef_x'] and z['dateien'] == ['fehlt', 'gross', 'kette', 'plan'] and z['ziel_host'] == 'http://127.0.0.1:%d' % at.port
           and z['letzte_ablage']['eid'] == 'sensor.pruef_x' and all(c < 128 for c in b))
        ck('Zaehler gelesen/abgelegt', z['zaehler']['abgelegt'] == 1 and z['zaehler']['gelesen'] == 9)

        # ---- Dateien
        os.makedirs(os.path.join(td, 'd'))
        os.makedirs(os.path.join(td, 'aussen'))
        for n, t in (('plan_20261203_1000.json', '{"n": 1}'), ('plan_20261203_1015.json', '{"n": 2}'), ('kette.json', '{"k": 1}')):
            open(os.path.join(td, 'd', n), 'w').write(t)
        open(os.path.join(td, 'aussen', 'geheim.json'), 'w').write('{"aussen": 1}')
        os.symlink(os.path.join(td, 'aussen', 'geheim.json'), os.path.join(td, 'd', 'plan_20261203_9999.json'))
        os.link(os.path.join(td, 'aussen', 'geheim.json'), os.path.join(td, 'd', 'plan_20261203_9998.json'))
        st, h, b = q('GET', '/lesetor/datei/plan', port=PA)
        ck('Datei Glob: letzte regulaere nach Name, Symlink und Hardlink uebergangen', st == 200 and json.loads(b) == {'n': 2}
           and h.get('x-lesetor-datei') == 'plan_20261203_1015.json' and b'aussen' not in b)
        st, h, b = q('GET', '/lesetor/datei/kette')
        ck('Datei fest (auch am Tor)', st == 200 and json.loads(b) == {'k': 1})
        os.remove(os.path.join(td, 'd', 'kette.json'))
        os.symlink(os.path.join(td, 'aussen', 'geheim.json'), os.path.join(td, 'd', 'kette.json'))
        st, h, b = q('GET', '/lesetor/datei/kette', port=PA)
        ck('Datei fest als Symlink: 404', st == 404 and b'aussen' not in b)
        st, h, b = q('GET', '/lesetor/datei/fehlt', port=PA)
        ck('Datei fehlt: 404', st == 404)
        st, h, b = q('GET', '/lesetor/datei/unbekannt', port=PA)
        ck('Datei nicht freigegeben: 404', st == 404)
        st, h, b = q('GET', '/lesetor/datei/../aussen/geheim.json', port=PA)
        ck('Datei mit ..: abgewiesen', st == 404 and b'aussen' not in b)
        with open(os.path.join(td, 'd', 'gross.txt'), 'wb') as f:
            f.write(b'x' * (MAX_DATEI + 1))
        st, h, b = q('GET', '/lesetor/datei/gross', port=PA)
        ck('Datei ueber 5 MB: 413', st == 413 and len(b) < 1000)

        # ---- Fehlerfaelle HA
        sieh = neu()
        f0 = tor.zaehler['fehler']
        st, h, b = q('GET', '/api/states/sensor.pruef_langsam')
        ck('HA Zeitablauf: 504, gezaehlt', st == 504 and tor.zaehler['fehler'] == f0 + 1)
        tot = socket.socket()
        tot.bind(('127.0.0.1', 0))
        tport = tot.getsockname()[1]
        tot.close()
        tor2 = Tor('http://127.0.0.1:%d' % tport, echt, os.path.join(td, 'ablage2'), 0, 0, '127.0.0.1', zeitlimit=2, log=logz.append).start()
        try:
            r = _anfrage(tor2.port, 'GET', '/api/states')
            antworten.append(r)
            ck('HA tot: 502, gezaehlt, Text ohne Token', r[0] == 502 and tor2.zaehler['fehler'] == 1 and echt.encode() not in r[2])
            z2 = tor2.zustand()
            antworten.append((0, {}, json.dumps(z2).encode()))
        finally:
            tor2.stop()
        try:
            Tor('http://u:p@127.0.0.1:1', echt, os.path.join(td, 'a3'))
            ck('ziel mit Zugangsdaten abgewiesen', False)
        except ValueError:
            ck('ziel mit Zugangsdaten abgewiesen', True)
        try:
            Tor('http://127.0.0.1:1', 'a b', os.path.join(td, 'a3'))
            ck('Token mit Leerzeichen abgewiesen', False)
        except ValueError:
            ck('Token mit Leerzeichen abgewiesen', True)
        # ================= Nachbau Zweitpruefer (MUSS 1, SOLL 2-7, KANN)
        # -- 1. Zugang gespiegelt: 502 mit festem Text, gezaehlt, Log ohne Inhalt
        for p_, was in (('/api/states/sensor.pruef_spiegel', 'Koerper 200'), ('/api/states/sensor.pruef_spiegel500', 'Koerper 500 (ohne Bearer)'),
                        ('/api/states/sensor.pruef_spiegelkopf', 'Kopf Content-Type')):
            f0 = tor.zaehler['fehler']
            n0 = len(logz)
            st, h, b = q('GET', p_)
            ck('Spiegel %s: 502 fester Text, gezaehlt, Token nicht unten' % was, st == 502 and json.loads(b).get('message') == SPIEGEL_TEXT
               and tor.zaehler['fehler'] == f0 + 1 and echt.encode() not in b + json.dumps(h).encode())
            ck('Spiegel %s: eine Log-Zeile ohne Inhalt' % was, len(logz) == n0 + 1 and echt not in logz[-1] and 'Bearer' not in logz[-1])
        st, h, b = q('GET', '/api/states/sensor.pruef_html')
        ck('Content-Type nach unten nur geprueft (sonst application/octet-stream)', st == 200 and h.get('content-type') == 'application/octet-stream')
        # -- 5. abgeschnitten / chunked / komprimiert
        for p_, soll, was in (('/api/states/sensor.pruef_kurz', 502, 'Content-Length 1000, 8 B'), ('/api/states/sensor.pruef_kurzchunk', 502, 'chunked ohne Ende'),
                              ('/api/states/sensor.pruef_gzip', 502, 'Content-Encoding gzip'), ('/api/states/sensor.pruef_chunk', 200, 'chunked vollstaendig')):
            st, h, b = q('GET', p_)
            ck('Antwort von oben %s: %d' % (was, soll), st == soll and (soll != 200 or json.loads(b) == {'a': 1}), (st, b[:60]))
        # -- 2A/2D: POST auf Lesepfade und Template-Verwandte -> gesperrt, nichts oben (Methode UND voller Pfad)
        for p_ in ('/api/states', '/api/config', '/api/', '/api/template/x', '/api/templatefoo', '/api/template/', '/api/history/period'):
            sieh = neu()
            st, h, b = q('POST', p_, b'{"template": "1", "state": "on"}', {'Content-Type': 'application/json'})
            ck('POST %s: 403, nichts oben' % p_, st == 403 and sieh() == [])
        # -- 3. kein Kopf des Skripts nach oben; kaputte Koepfe -> 400
        sieh = neu()
        st, h, b = q('GET', '/api/states', kopf={'X-HTTP-Method-Override': 'DELETE', 'User-Agent': 'skript/1', 'Accept': 'text/evil',
                                                  'Content-Type': 'text/evil', 'X-Forwarded-For': '192.0.2.7'})
        L = sieh()
        ck('Koepfe oben: genau die festen (Host, Authorization, Accept json, Accept-Encoding identity, Connection close)', st == 200 and len(L) == 1
           and set(L[0]['k']) == {'host', 'authorization', 'accept', 'accept-encoding', 'connection'} and L[0]['k']['accept'] == 'application/json'
           and L[0]['k']['accept-encoding'] == 'identity' and L[0]['k']['connection'] == 'close', sorted(L[0]['k']) if L else None)
        sieh = neu()
        st, h, b = q('POST', '/api/template', b'{"template": "1"}', {'Content-Type': 'text/evil', 'X-HTTP-Method-Override': 'DELETE'})
        L = sieh()
        ck('POST /api/template oben: Content-Type application/json fest, kein fremder Kopf', st == 200 and len(L) == 1
           and L[0]['k'].get('content-type') == 'application/json' and 'x-http-method-override' not in L[0]['k'])
        for roh_, was in ((b'GET /api/states HTTP/1.1\r\nHost: x\r\nContent-Type: application/json\r\n Transfer-Encoding: chunked\r\n\r\n', 'Fortsetzungszeile'),
                          (b'GET /api/states HTTP/1.1\r\nHost: x\r\nAccept: */*\r\n\tX-HTTP-Method-Override: DELETE\r\n\r\n', 'obs-fold mit Tab'),
                          (b'GET /api/states HTTP/1.1\r\nHost: x\r\nAccept: a\r X-Evil: 1\r\n\r\n', 'CR im Wert'),
                          (b'GET /api/states HTTP/1.1\r\nHost: x\r\nAccept: a\x00b\r\n\r\n', 'NUL im Wert'),
                          (b'POST /api/template HTTP/1.1\r\nHost: x\r\nContent-Length: 2\r\nX: a\x01\r\n\r\n{}', 'Steuerzeichen (POST)')):
            sieh = neu()
            g0 = tor.zaehler['gesperrt']
            st, h, b = _roh(P, roh_)
            ck('Kopf %s: 400, gezaehlt, nichts oben' % was, st == 400 and sieh() == [] and tor.zaehler['gesperrt'] == g0 + 1)
        # -- 4. Content-Length unlesbar, Fang um den Handler
        for p_ in ('/api/states/sensor.pruef_y', '/api/template'):
            sieh = neu()
            st, h, b = _roh(P, ('POST %s HTTP/1.1\r\nHost: x\r\nContent-Length: \u00b2\r\n\r\n{}' % p_).encode('latin-1'))
            ck('Content-Length "hoch 2" %s: 400, nichts oben' % p_, st == 400 and sieh() == [])
        for cl_ in (b'-1', b'1e3', b' ', b'99999999999999'):
            st, h, b = _roh(P, b'POST /api/states/sensor.pruef_y HTTP/1.1\r\nHost: x\r\nContent-Length: ' + cl_ + b'\r\n\r\n{}')
            ck('Content-Length %r: abgewiesen mit Antwort' % cl_, st in (400, 413))
        # -- KANN: HTTP/0.9, Segment '.', absolute URL mit Userinfo
        for roh_, was in ((b'GET /api/states\r\n\r\n', 'HTTP/0.9'), (b'GET /api/history/period/. HTTP/1.1\r\nHost: x\r\n\r\n', 'Segment .'),
                          (b'GET /api/history/period/.?x=1 HTTP/1.1\r\nHost: x\r\n\r\n', 'Segment . mit Query')):
            sieh = neu()
            st, h, b = _roh(P, roh_)
            ck('%s: abgewiesen, nichts oben' % was, st in (400, 403) and sieh() == [])
        st, h, b = _roh(P, b'GET http://nutzer:GEHEIMWORT@127.0.0.1:1/api/states?x=1 HTTP/1.1\r\nHost: x\r\n\r\n')
        z_ = tor.zustand()
        ck('absolute URL: letzte Sperre nur Pfad, nie Userinfo/Host', st == 403 and z_['letzte_sperre']['pfad'] == '/api/states'
           and 'GEHEIMWORT' not in json.dumps(z_) and not any('GEHEIMWORT' in z for z in logz))
        # -- 6. Ablage-Grenzen (kleiner Tor, eigene Grenzen) und eid-Laenge
        tor4 = Tor('http://127.0.0.1:%d' % at.port, echt, os.path.join(td, 'ablage4'), 0, 0, '127.0.0.1', log=logz.append).start()
        try:
            ck('Ablage-Grenzen Vorgabe 200 eids / 32 MB', (tor4.max_eids, tor4.max_summe) == (200, 32 * 1024 * 1024))
            tor4.max_eids, tor4.max_summe = 3, 4000
            r_ = [_anfrage(tor4.port, 'POST', '/api/states/sensor.pruef_g%d' % i, b'{"state": "1"}')[0] for i in range(4)]
            ck('Ablage: 4. eid ueber der Grenze -> 507, gezaehlt; bekannte eid weiter 200', r_ == [200, 200, 200, 507] and tor4.zaehler['fehler'] == 1
               and _anfrage(tor4.port, 'POST', '/api/states/sensor.pruef_g0', b'{"state": "2"}')[0] == 200 and len(tor4.zustand()['ablage']) == 3)
            gross = json.dumps({'state': 'x', 'attributes': {'p': 'a' * 3000}}).encode()
            r1_ = _anfrage(tor4.port, 'POST', '/api/states/sensor.pruef_g1', gross)[0]
            r2_ = _anfrage(tor4.port, 'POST', '/api/states/sensor.pruef_g1', gross)[0]
            r3_ = _anfrage(tor4.port, 'POST', '/api/states/sensor.pruef_g2', gross)[0]
            ck('Ablage: Gesamtgroesse je eid letzter Stand (gleiche eid ersetzt, zweite grosse -> 507)', (r1_, r2_, r3_) == (200, 200, 507))
            lang = 'sensor.' + 'a' * (MAX_EID - 6)
            st, h, b = _anfrage(tor4.port, 'POST', '/api/states/' + lang, b'{"state": "1"}')
            ck('eid ueber %d Zeichen: 403 wie ungueltiger Pfad' % MAX_EID, st == 403 and not os.path.exists(os.path.join(td, 'ablage4', lang + '.json')))
            tor4.max_eids, tor4.max_summe = 200, 32 * 1024 * 1024
            os.makedirs(os.path.join(td, 'ablage4', 'sensor.pruef_ordner.json'))
            f0 = tor4.zaehler['fehler']
            st, h, b = _anfrage(tor4.port, 'POST', '/api/states/sensor.pruef_ordner', b'{"state": "1"}')
            ck('Ablage-Datei ist ein Ordner: 500, gezaehlt, keine Reste .neu, nicht im Speicher', st == 500 and tor4.zaehler['fehler'] == f0 + 1
               and not [f for f in os.listdir(os.path.join(td, 'ablage4')) if f.endswith('.neu')] and 'sensor.pruef_ordner' not in tor4.ablage)
            # Fang um den ganzen Handler
            tor4.weiter = lambda *a_: 1 / 0
            f0 = tor4.zaehler['fehler']
            st, h, b = _anfrage(tor4.port, 'GET', '/api/config')
            ck('Fang: unerwartete Ausnahme -> 500 fester Text, gezaehlt', st == 500 and json.loads(b).get('message') == INTERN_TEXT and tor4.zaehler['fehler'] == f0 + 1)
        finally:
            tor4.stop()
        # -- 2B/2C: Pfadpraefix von --ziel, Tor-Lauscher fest auf Loopback (Bind aus dem Socket)
        try:
            pr = socket.socket()
            pr.bind(('127.0.0.2', 0))
            pr.close()
            bind3 = '127.0.0.2'
        except OSError:
            bind3 = '0.0.0.0'
        tor3 = Tor('http://127.0.0.1:%d/core/' % at.port, echt, os.path.join(td, 'ablage3'), 0, 0, bind3, log=logz.append).start()
        try:
            ck('Tor-Lauscher fest 127.0.0.1 (Auskunft auf %s)' % bind3, tor3._server[0].socket.getsockname()[0] == '127.0.0.1'
               and tor3._server[1].socket.getsockname()[0] == bind3)
            if bind3 == '127.0.0.2':
                try:
                    socket.create_connection(('127.0.0.2', tor3.port), timeout=2).close()
                    ck('Tor nicht an 127.0.0.2 erreichbar', False)
                except OSError:
                    ck('Tor nicht an 127.0.0.2 erreichbar', True)
            for m_, p_, b_ in (('GET', '/api/config', None), ('GET', hq, None), ('POST', '/api/template', b'{"template": "1"}')):
                sieh = neu()
                try:
                    st, h, b = _anfrage(tor3.port, m_, p_, b_)
                except OSError:
                    st = 0
                L = sieh()
                ck('Praefix --ziel .../core: %s %s kommt als /core%s an' % (m_, p_[:30], p_[:30]), st == 200 and len(L) == 1 and L[0]['p'] == '/core' + p_)
        finally:
            tor3.stop()
        # -- 7. Auskunft hungert das Tor nicht aus
        hoffen = []
        try:
            for _i in range(40):
                hoffen.append(socket.create_connection(('127.0.0.1', PA), timeout=2))
            time.sleep(0.8)
            zu = 0
            for s_ in hoffen:
                s_.settimeout(0.05)
                try:
                    zu += s_.recv(1) == b''
                except socket.timeout:
                    pass
                except OSError:
                    zu += 1
            ck('Auskunft: von 40 halboffenen Verbindungen schliesst sie sofort >= %d (Grenze %d)' % (40 - GLEICHZEITIG_AUSKUNFT, GLEICHZEITIG_AUSKUNFT),
               zu >= 40 - GLEICHZEITIG_AUSKUNFT, zu)
            st, h, b = q('GET', '/api/config')
            ck('Tor antwortet weiter auf GET waehrend die Auskunft belagert ist', st == 200)
        finally:
            for s_ in hoffen:
                s_.close()
        ck('Lese-Zeitlimit Auskunft %d s, Tor %d s' % (VERBINDUNG_AUSKUNFT_S, VERBINDUNG_S),
           tor._server[1].RequestHandlerClass.timeout == VERBINDUNG_AUSKUNFT_S and tor._server[0].RequestHandlerClass.timeout == VERBINDUNG_S)
        # -- Abweisung an der Verbindungsgrenze des Tors: gezaehlt, eine Log-Zeile je Minute
        tor5 = Tor('http://127.0.0.1:%d' % at.port, echt, os.path.join(td, 'ablage5'), 0, 0, '127.0.0.1', log=logz.append).start()
        try:
            for runde in (1, 2):
                n0 = len([z for z in logz if ' ABGEWIESEN ' in z])
                hoffen = []
                try:
                    for _i in range(GLEICHZEITIG_TOR + 12):
                        hoffen.append(socket.create_connection(('127.0.0.1', tor5.port), timeout=2))
                    time.sleep(0.8)
                finally:
                    for s_ in hoffen:
                        s_.close()
                ab_ = tor5.zustand()['zaehler']['abgewiesen']
                n1 = len([z for z in logz if ' ABGEWIESEN ' in z])
                ck('Verbindungsgrenze Tor, Runde %d: abgewiesen gezaehlt (%d), %s Log-Zeile' % (runde, ab_, 'eine' if runde == 1 else 'keine weitere'),
                   ab_ >= 12 * runde and n1 - n0 == (1 if runde == 1 else 0), (ab_, n1 - n0))
            time.sleep(0.5)
            ck('nach den Abweisungen antwortet das Tor wieder', _anfrage(tor5.port, 'GET', '/api/config')[0] == 200)
        finally:
            tor5.stop()
        # -- Mindestlaenge des Zugangs
        for kurz_ in ('1', 'on', 'abcd1234', 'x' * (MIN_TOKEN - 1)):
            try:
                Tor('http://127.0.0.1:1', kurz_, os.path.join(td, 'a7'))
                ck('Zugang mit %d Zeichen abgewiesen' % len(kurz_), False)
            except ValueError as e_:
                ck('Zugang mit %d Zeichen abgewiesen (fester Text ohne den Wert)' % len(kurz_), str(e_) == 'LESETOR_TOKEN kuerzer als %d Zeichen' % MIN_TOKEN)
        # -- gesamt: oben kam nie etwas anderes an als GET und POST .../api/template
        ck('Attrappe gesamt (%d Anfragen): nur GET und POST /api/template' % len(at.log),
           all(x['m'] == 'GET' or (x['m'] == 'POST' and x['p'] in ('/api/template', '/core/api/template')) for x in at.log))
        ck('Attrappe gesamt: nie das Platzhalter-Token, immer der echte Zugang', all(x['k'].get('authorization') == 'Bearer ' + echt
                                                                                       and 'PLATZHALTER' not in json.dumps(x['k']) for x in at.log))
        st, h, b = q('GET', '/lesetor/zustand')
        antworten.append((st, h, b))
        tor.stop()

        # ---- Token nirgends
        alles = b''.join(r[2] + json.dumps(r[1]).encode() for r in antworten)
        ck('Token in keiner Antwort (%d Antworten)' % len(antworten), echt.encode() not in alles and len(antworten) > 80)
        ck('Token in keinem Log (%d Zeilen)' % len(logz), not any(echt in z for z in logz) and len(logz) > 50)
        ck('Token nicht in /lesetor/zustand, nicht in repr', echt not in json.dumps(tor.zustand()) and echt not in repr(tor))
        ck('Log: kein Koerper, kein Kopf, keine Query', not any(('switch.pruef' in z or 'PLATZHALTER' in z or 'Bearer' in z or '?' in z.split(' ', 3)[-1]
                                                              or 'filter_entity_id' in z) for z in logz))
        ck('Log: eine Zeile je Sperre mit Methode und Pfad', any(z.endswith(' SPERRE POST /api/services/switch/turn_on') for z in logz))

        # ---- Dienst als Prozess
        os.environ['LESETOR_TOKEN'] = echt
        ck('Token aus os.environ entfernt', token_aus_umgebung() == echt and 'LESETOR_TOKEN' not in os.environ)
        me = os.path.abspath(__file__)
        env = {k: v for k, v in os.environ.items() if k != 'LESETOR_TOKEN'}
        r = subprocess.run([sys.executable, '-B', me, '--dienst', '--ziel', 'http://127.0.0.1:%d' % at.port, '--ablage', os.path.join(td, 'a4')],
                           env=env, capture_output=True, text=True, timeout=30)
        ck('ohne LESETOR_TOKEN: rc != 0, eine Zeile', r.returncode != 0 and len((r.stdout + r.stderr).strip().splitlines()) == 1)
        env['LESETOR_TOKEN'] = 'on'
        try:
            r = subprocess.run([sys.executable, '-B', me, '--dienst', '--ziel', 'http://127.0.0.1:%d' % at.port, '--ablage', os.path.join(td, 'a8'),
                                '--port', '0', '--port-auskunft', '0', '--bind-auskunft', '127.0.0.1'], env=env, capture_output=True, text=True, timeout=10)
            rc_, aus_ = r.returncode, (r.stdout + r.stderr).strip().splitlines()
        except subprocess.TimeoutExpired:
            rc_, aus_ = 0, ['laeuft (startet mit kurzem Zugang)']
        ck('Dienst mit kurzem LESETOR_TOKEN: rc 2, eine Zeile', rc_ == 2 and len(aus_) == 1 and str(MIN_TOKEN) in aus_[0], aus_[:2])
        env['LESETOR_TOKEN'] = echt
        for z_ in ('http://127.0.0.1:99999', 'http://127.0.0.1:abc', 'ftp://127.0.0.1', 'http://nutzer:wort@127.0.0.1', 'http://', 'http:///api',
                   'http://127.0.0.1:0', 'http://127.0.0.1/?x=1', 'supervisor'):
            try:
                r = subprocess.run([sys.executable, '-B', me, '--dienst', '--ziel', z_, '--ablage', os.path.join(td, 'a6'), '--port', '0',
                                    '--port-auskunft', '0', '--bind-auskunft', '127.0.0.1'], env=env, capture_output=True, text=True, timeout=10)
                rc_, aus_ = r.returncode, (r.stdout + r.stderr).strip().splitlines()
            except subprocess.TimeoutExpired:
                rc_, aus_ = 0, ['laeuft (startet trotz unbrauchbarem Ziel)']
            ck('--ziel %s: Start scheitert, rc != 0, eine Zeile, ohne Ziel-Text' % z_, rc_ != 0 and len(aus_) == 1 and 'wort' not in aus_[0], aus_[:2])
        p = subprocess.Popen([sys.executable, '-B', me, '--dienst', '--ziel', 'http://127.0.0.1:%d' % at.port, '--ablage', os.path.join(td, 'a5'),
                              '--port', '0', '--port-auskunft', '0', '--bind-auskunft', '127.0.0.1'],
                             env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        try:
            z1 = p.stdout.readline()
            m_ = re.search(r'tor 127\.0\.0\.1:(\d+) \. auskunft 127\.0\.0\.1:(\d+)', z1)
            ck('Dienst: Startzeile mit Ports', m_ is not None)
            if m_:
                sieh = neu()
                st, h, b = _anfrage(int(m_.group(1)), 'GET', '/api/config')
                L = sieh()
                ck('Dienst: liest mit echtem Token aus der Umgebung', st == 200 and len(L) == 1 and L[0]['k'].get('authorization') == 'Bearer ' + echt)
                st, h, b = _anfrage(int(m_.group(1)), 'POST', '/api/services/x/y', b'{}')
                ck('Dienst: sperrt', st == 403)
                st, h, b = _anfrage(int(m_.group(2)), 'GET', '/lesetor/zustand')
                ck('Dienst: Auskunft ohne Token', st == 200 and echt.encode() not in b)
            t0 = time.time()
            p.send_signal(signal.SIGTERM)
            rest = p.communicate(timeout=10)[0]
            ck('Dienst: SIGTERM beendet sauber (rc 0, < 5 s)', p.returncode == 0 and time.time() - t0 < 5)
            ck('Dienst: Token nie in der Ausgabe', echt not in z1 + rest and 'Traceback' not in rest)
        finally:
            if p.poll() is None:
                p.kill()
    finally:
        at.stop()
        shutil.rmtree(td, ignore_errors=True)
    print('SELBSTTEST %d ok / %d FEHL' % (ok[0], len(fehl)), flush=True)
    return 0 if not fehl else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description='LESETOR_V1: lesender Zugang zu Home Assistant mit harter Schreibsperre')
    ap.add_argument('--dienst', action='store_true')
    ap.add_argument('--selbsttest', action='store_true')
    ap.add_argument('--ziel')
    ap.add_argument('--ablage')
    ap.add_argument('--port', type=int, default=8771)
    ap.add_argument('--port-auskunft', type=int, default=8772)
    ap.add_argument('--bind-auskunft', default='0.0.0.0')
    ap.add_argument('--datei', action='append')
    ap.add_argument('--zeitlimit', type=float, default=55.0)
    a = ap.parse_args(argv)
    if a.selbsttest:
        return selbsttest()
    if a.dienst:
        return dienst(a)
    ap.print_help()
    return 2


if __name__ == '__main__':
    sys.exit(main())
