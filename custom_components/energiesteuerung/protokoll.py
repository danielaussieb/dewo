# -*- coding: ascii -*-
"""protokoll.py -- IPROTOKOLL_V1 (19.12.2026, Paket 19 P2, Integration 1.19.0; Betreiber 18.12. 18:26/18:29: Protokoll von App UND Integration
herunterladen, ohne LXC oder Zugang, Knopf fuer jeden angemeldeten Nutzer).

(1) Eigenes Protokoll der Integration unter /config/energiesteuerung/protokoll/integration.log (rotierend, MAX_B je Datei, BACKUPS alte Dateien;
    uebersteht HA-Neustarts). Geschrieben ueber eine Warteschlange (QueueHandler -> QueueListener mit eigenem Faden): nie Datei-Arbeit in der
    Ereignisschleife. Darin: alle Meldungen des Loggers der Integration ab WARNING (wie im HA-Log) und eigene Zeilen ab INFO ueber prot()
    (Logger 'energiesteuerung_protokoll', propagate aus: nie im HA-Log). Marken: === START (HA-Start bzw. Laden des Eintrags) / === STOPP.
(2) GET /api/energiesteuerung/protokoll?tage=N|alles (HomeAssistantView, requires_auth: jeder angemeldete Nutzer, auch ohne Admin; ohne Anmeldung
    401). Holt den Export der App (GET /api/v1/protokoll des Hauptmotors mit dem Schluessel) und packt ihn mit dem Protokoll der Integration,
    ihren Fassungen (md5) und dem Uhrvergleich App/HA in EIN tgz: oben UEBERSICHT.txt, darunter app/ und integration/, INDEX.tsv, MD5SUMS,
    FEHLT.txt. Ist die App nicht erreichbar, kommt der Teil der Integration trotzdem (FEHLT nennt den Grund).
(3) WebSocket energiesteuerung/protokoll_link {tage}: ein signierter Pfad (2 min gueltig) fuer den Knopf der Seite -- ein normaler Download, auch
    in der Handy-App. Ohne require_admin.
Schwaerzen wie die App (bekannter Schluessel, JWT, Bearer, token/password=...). Schreibt nur unter /config/energiesteuerung/protokoll/.
Schalter PROTOKOLL in __init__.py (Rueckweg sed auf False: kein Protokoll, kein Pfad, kein Kommando -- wie 1.18.0).
"""
from __future__ import annotations

import asyncio
import datetime as dt
import hashlib
import io
import json
import logging
import logging.handlers
import os
import queue
import re
import tarfile
import time
from typing import Any

VERSION = 'IPROTOKOLL_V1'
DOMAIN = 'energiesteuerung'
ORDNER = ('energiesteuerung', 'protokoll')
DATEI = 'integration.log'
ENTWURF_DATEI = 'anlage_entwurf.json'   # der Entwurf der Einrichtung (entwurf.py) liegt in /config/energiesteuerung/
MAX_B = 1024 * 1024
BACKUPS = 9
URL = '/api/energiesteuerung/protokoll'
LINK_S = 120
MOTOR_PFAD = '/api/v1/protokoll'
MOTOR_ZEIT_S = 240
MOTOR_MAX_B = 100 * 1024 * 1024   # Zweitpruefer e7512b MUSS 1: das Paket liegt bis zu dreimal im Speicher von HA -- 7 Tage messen ~11 MB
TAGE_MAX = 400
PROT_LOGGER = 'energiesteuerung_protokoll'
HAUPT_LOGGER = 'custom_components.energiesteuerung'
DATA_KEY = 'energiesteuerung_protokoll'
GESCHWAERZT = '<GEHEIM>'
JWT = re.compile(r'eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}')
BEARER = re.compile(r'(Bearer\s+)[A-Za-z0-9._~+/=-]{8,}')
GEHEIM_RX = re.compile(r'(?P<kw>(?<![A-Za-z0-9])\w{0,40}?(?:TOKEN|PASSWORD|PASSWORT|PASSWD|PASS|PWD|PW|SECRET|GEHEIMNIS|KENNWORT|API_?KEY|KEY|SCHLUESSEL|AUTH)\w{0,20}["\']?\s*[:=]\s*(?:(?:Bearer|Basic|Token|Digest|Negotiate)\s+)?)(?:"(?:[^"\\\n]|\\.)*"?|\'(?:[^\'\\\n]|\\.)*\'?|[^\s"\']{3,})'
                       r'|(?P<b>\bBearer\s+)[\w.-]{6,}'
                       r'|eyJ[\w-]{10,}\.[\w.-]*|-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?(?:-----END [A-Z ]*PRIVATE KEY-----|$)', re.I)   # wortgleich diagnostics.py _GEHEIM (Integration, DIAGNOSE_V1)
HEX64 = re.compile(r'\b[0-9a-fA-F]{64}\b')

_L = logging.getLogger(PROT_LOGGER)
_L.propagate = False   # schon beim Laden des Moduls (Zweitpruefer KANN 4): nie ins HA-Log, auch mit PROTOKOLL False
_SPERRE: list = []   # ein Export zugleich (Zweitpruefer KANN 1); asyncio.Lock erst in der Ereignisschleife


class _Zeit(logging.Formatter):
    def formatTime(self, record, datefmt=None):   # noqa: N802 -- Name aus logging
        t = dt.datetime.fromtimestamp(record.created).astimezone()
        return t.strftime('%Y-%m-%dT%H:%M:%S') + '.%03d' % int(record.msecs) + t.strftime('%z')


def prot(text: str) -> None:
    """Eine Zeile ins Protokoll der Integration (nie ins HA-Log). Wirft nie."""
    try:
        _L.info('%s', text)
    except Exception:   # noqa: BLE001
        pass


def _handler_bauen(ordner: str) -> logging.Handler:
    os.makedirs(ordner, mode=0o700, exist_ok=True)
    h = logging.handlers.RotatingFileHandler(os.path.join(ordner, DATEI), maxBytes=MAX_B, backupCount=BACKUPS, encoding='utf-8')
    h.setFormatter(_Zeit('%(asctime)s %(levelname)s %(name)s %(message)s'))
    return h


async def einrichten(hass, entry, version: str) -> None:
    """Aus async_setup_entry, VOR dem Gesicht. Einmal je HA-Prozess: Handler, Pfad, Kommando; je Laden des Eintrags die Marke START."""
    d = hass.data.setdefault(DATA_KEY, {})
    if not d.get('handler'):
        try:
            fh = await hass.async_add_executor_job(_handler_bauen, hass.config.path(*ORDNER))
            q: queue.SimpleQueue = queue.SimpleQueue()
            qh = logging.handlers.QueueHandler(q)
            lis = logging.handlers.QueueListener(q, fh, respect_handler_level=False)
            lis.start()
            _L.setLevel(logging.INFO)
            _L.propagate = False
            _L.addHandler(qh)
            haupt = logging.getLogger(HAUPT_LOGGER)
            qh2 = logging.handlers.QueueHandler(q)
            qh2.setLevel(logging.WARNING)
            haupt.addHandler(qh2)
            d.update(handler=(qh, qh2, lis, fh))
            from homeassistant.const import EVENT_HOMEASSISTANT_STOP

            async def _stopp(_e):   # eine Koroutine: HA ruft sie in der Ereignisschleife (nie ein Lambda im Executor)
                await schliessen(hass)
            hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, _stopp)
        except Exception as x:   # noqa: BLE001 -- ein Protokoll-Fehler kostet nie den Eintrag
            logging.getLogger(HAUPT_LOGGER).error('Protokoll der Integration aus: %s', x)
    if not d.get('pfad'):
        try:
            hass.http.register_view(ProtokollView())
            from homeassistant.components import websocket_api
            websocket_api.async_register_command(hass, ws_protokoll_link)
            d['pfad'] = True
        except Exception as x:   # noqa: BLE001
            logging.getLogger(HAUPT_LOGGER).error('Protokoll-Download nicht angelegt: %s', x)
    from homeassistant.const import __version__ as ha_version
    prot('=== START Integration %s %s HA %s Eintrag %s' % (version, VERSION, ha_version, entry.entry_id[:8]))


async def entladen(hass) -> None:
    prot('=== STOPP Integration (Eintrag entladen)')


async def schliessen(hass) -> None:
    """Beim Beenden von HA: Listener stoppen (schreibt den Rest)."""
    d = hass.data.get(DATA_KEY) or {}
    h = d.pop('handler', None)
    if h:
        qh, qh2, lis, fh = h
        prot('=== STOPP HA faehrt herunter')
        _L.removeHandler(qh)
        logging.getLogger(HAUPT_LOGGER).removeHandler(qh2)
        await hass.async_add_executor_job(lis.stop)
        await hass.async_add_executor_job(fh.close)


# ---------------------------------------------------------------- Download
def schwaerzen(text: str, werte: tuple[str, ...] = ()) -> tuple[str, int]:
    n = 0
    for w in werte:
        if w and len(w) >= 6 and w in text:
            n += text.count(w)
            text = text.replace(w, GESCHWAERZT)
    for rx in (JWT, HEX64):
        text, k = rx.subn(GESCHWAERZT, text)
        n += k
    text, k = BEARER.subn(r'\1' + GESCHWAERZT, text)
    n += k

    def kv(m):
        nonlocal n
        v = m.group(0)[len(m.group('kw') or m.group('b') or ''):]
        if GESCHWAERZT in v or v.strip('"\'') in ('', 'null', 'None', 'none', '-'):
            return m.group(0)
        n += 1
        return (m.group('kw') or m.group('b') or '') + GESCHWAERZT
    return GEHEIM_RX.sub(kv, text), n


def fassungen(ordner: str) -> list[tuple[str, str, str, int]]:
    aus = []
    for d, dirs, files in os.walk(ordner):
        dirs[:] = sorted(x for x in dirs if x != '__pycache__' and not x.startswith('.'))
        for n in sorted(files):
            if not n.endswith(('.py', '.js', '.json')):
                continue
            p = os.path.join(d, n)
            with open(p, 'rb') as f:
                b = f.read()
            m = re.search(rb"^(?:VERSION|[A-Z_]*VERSION)\s*=\s*['\"]([^'\"]{1,80})['\"]", b, re.M) or \
                re.search(rb'"version":\s*"([^"]{1,40})"', b) or re.search(rb'^// \S+ -- .*?\(([A-Z_]+_V\d+)', b, re.M)
            aus.append((os.path.relpath(p, ordner), m.group(1).decode('ascii', 'replace') if m else '-', hashlib.md5(b).hexdigest(), len(b)))
    return aus


def paket_bauen(app_tgz: bytes | None, app_grund: str | None, app_info: dict, prot_ordner: str, int_ordner: str, ha: dict,
                werte: tuple[str, ...], jetzt: float) -> tuple[bytes, dict]:
    """Das eine tgz (Executor). -> (bytes, info)."""
    buf = io.BytesIO()
    idx: list[tuple[str, int, str]] = []
    fehlt: list[str] = []
    n_geschw = 0
    with tarfile.open(fileobj=buf, mode='w:gz', compresslevel=6) as t:
        def dazu(name: str, b: bytes, mt: float | None = None) -> None:
            ti = tarfile.TarInfo(name)
            ti.size = len(b)
            ti.mtime = int(mt or jetzt)
            ti.mode = 0o644
            t.addfile(ti, io.BytesIO(b))
            idx.append((name, len(b), hashlib.md5(b).hexdigest()))
        app_ueb = ''
        if app_tgz is not None:
            try:
                with tarfile.open(fileobj=io.BytesIO(app_tgz), mode='r:gz') as a:
                    for m in a.getmembers():
                        if not m.isfile() or not m.name.startswith('app/') or '..' in m.name.split('/'):
                            continue
                        b = a.extractfile(m).read()
                        if m.name == 'app/UEBERSICHT.txt':
                            app_ueb = b.decode('utf-8', 'replace')
                        dazu(m.name, b, m.mtime)
            except (tarfile.TarError, OSError, EOFError) as x:
                fehlt.append('app/: Paket der App nicht lesbar (%s)' % type(x).__name__)
                app_grund = app_grund or 'Paket nicht lesbar'
        else:
            fehlt.append('app/: %s' % (app_grund or 'nicht geholt'))
        # Protokoll der Integration
        dateien = []
        try:
            dateien = sorted(n for n in os.listdir(prot_ordner) if n.startswith(DATEI))
        except OSError:
            fehlt.append('integration/protokoll/: kein Ordner %s' % prot_ordner)
        for n in dateien:
            p = os.path.join(prot_ordner, n)
            try:
                with open(p, 'rb') as f:
                    roh = f.read(MAX_B * 2)
                tx, k = schwaerzen(roh.decode('utf-8', 'replace'), werte)
                n_geschw += k
                dazu('integration/protokoll/' + n, tx.encode('utf-8'), os.path.getmtime(p))
            except OSError:
                fehlt.append('integration/protokoll/%s: nicht lesbar' % n)
        # IPROTOKOLL_V1: der Entwurf der Einrichtung (ohne ihn kann niemand ohne Zugang den Standort bauen) -- geschwaerzt wie das Protokoll
        ep = os.path.join(os.path.dirname(prot_ordner), ENTWURF_DATEI)
        if os.path.isfile(ep) and not os.path.islink(ep):
            try:
                with open(ep, 'rb') as f:
                    tx, k = schwaerzen(f.read(MAX_B * 2).decode('utf-8', 'replace'), werte)
                n_geschw += k
                dazu('integration/einrichtung/' + ENTWURF_DATEI, tx.encode('utf-8'), os.path.getmtime(ep))
            except OSError:
                fehlt.append('integration/einrichtung/%s: nicht lesbar' % ENTWURF_DATEI)
        else:
            fehlt.append('integration/einrichtung/%s: kein Entwurf (Einrichtung noch nicht gesendet)' % ENTWURF_DATEI)
        fa = fassungen(int_ordner)
        dazu('integration/FASSUNGEN.tsv', ('datei\tversion\tmd5\tbytes\n' + ''.join('%s\t%s\t%s\t%d\n' % x for x in fa)).encode('utf-8'))
        dazu('integration/ha.json', json.dumps(ha, ensure_ascii=True, indent=1, sort_keys=True, default=str).encode('ascii'))
        starts = []
        for n in dateien:
            try:
                with open(os.path.join(prot_ordner, n), 'rb') as f:
                    for z in f.read(MAX_B * 2).decode('utf-8', 'replace').splitlines():
                        if '=== START Integration' in z:
                            starts.append(z[:28])
            except OSError:
                pass
        uhr = app_info.get('uhr_abweichung_s')
        z = ['DEWO Energiesteuerung -- Protokoll (App und Integration)', '',
             'Erstellt: %s (Home Assistant %s, Zeitzone %s)' % (dt.datetime.fromtimestamp(jetzt).astimezone().isoformat(timespec='seconds'),
                                                                ha.get('ha_version'), ha.get('zeitzone')),
             'Angefordert von: %s . Zeitraum: %s' % (ha.get('nutzer'), ha.get('tage')),
             'Integration: %s (%s) . App: %s' % (ha.get('integration_version'), VERSION, 'erreicht' if app_tgz is not None else 'NICHT erreicht -- ' + str(app_grund)),
             'Uhrvergleich App - HA: %s' % ('%+.1f s%s' % (uhr, ' (mehr als 60 s: Uhren pruefen)' if abs(uhr) > 60 else '') if uhr is not None else 'nicht gemessen'),
             'HA-Starts laut Protokoll der Integration: %s' % (', '.join(sorted(starts)[-15:]) or 'keine'),
             'Geschwaerzte Stellen (Integration): %d' % n_geschw, '',
             'Aufbau: app/ (Protokoll und Daten der App, darin app/UEBERSICHT.txt) . integration/protokoll/ (Protokoll der Integration, rotierend) .',
             'integration/einrichtung/ (Entwurf der Einrichtung, wenn gesendet) .',
             'integration/FASSUNGEN.tsv . integration/ha.json . FEHLT.txt . INDEX.tsv . MD5SUMS', '']
        if fehlt:
            z += ['Was fehlt:'] + ['  ' + x for x in fehlt] + ['']
        if app_ueb:
            z += ['---------------- Teil der App ----------------', app_ueb]
        dazu('UEBERSICHT.txt', '\n'.join(z).encode('utf-8'))
        dazu('FEHLT.txt', ('\n'.join(fehlt) + '\n' if fehlt else 'nichts\n').encode('utf-8'))
        dazu('INDEX.tsv', ('pfad\tbytes\tmd5\n' + ''.join('%s\t%d\t%s\n' % x for x in idx)).encode('utf-8'))
        dazu('MD5SUMS', ''.join('%s  %s\n' % (x[2], x[0]) for x in idx if x[0] != 'INDEX.tsv').encode('utf-8'))
    b = buf.getvalue()
    return b, {'bytes': len(b), 'glieder': len(idx), 'app': app_tgz is not None, 'geschwaerzt': n_geschw}


async def app_holen(hass, tage: str) -> tuple[bytes | None, str | None, dict]:
    """GET /api/v1/protokoll des Hauptmotors mit dem Schluessel (ohne, wenn hier keiner liegt) -> (tgz | None, Grund, info). Wirft nie."""
    import aiohttp
    from homeassistant.helpers.aiohttp_client import async_get_clientsession
    from . import gesicht as G
    k = G._geladen(hass)
    if k is None or not k.adresse:
        return None, 'kein Motor eingerichtet (App nicht gefunden)', {}
    try:
        s = await hass.async_add_executor_job(G.schluessel_lesen, hass.config.path(*G.SCHLUESSEL_DATEI))
        s = await G.schluessel_app(hass, k.adresse, s)
    except Exception as x:   # noqa: BLE001
        return None, 'Schluessel nicht lesbar (%s)' % type(x).__name__, {}
    # ohne Schluessel (Pruefstandort): ohne Kopf fragen -- der Motor gibt den Export dann nur, wenn auch ER keinen Schluessel hat (MOTOR_V19)
    kopf = {G.SCHLUESSEL_KOPF: s} if s else {}
    t0 = time.time()
    try:
        async with asyncio.timeout(MOTOR_ZEIT_S):
            async with async_get_clientsession(hass).get(k.adresse + MOTOR_PFAD, params={'tage': tage}, headers=kopf,
                                                         allow_redirects=False) as r:
                if r.status != 200:
                    return None, 'App antwortet HTTP %s%s' % (r.status, ' (App vor 0.22.0?)' if r.status == 404 else
                                                              (' (Schluessel fehlt hier)' if r.status == 401 and not s else '')), {}
                b = bytearray()
                async for teil in r.content.iter_chunked(1 << 20):
                    b += teil
                    if len(b) > MOTOR_MAX_B:
                        return None, 'Paket der App groesser als %d MB -- weniger Tage waehlen' % (MOTOR_MAX_B // 1048576), {}
                info = {}
                try:
                    info = json.loads(r.headers.get('X-Protokoll-Info') or '{}')
                except ValueError:
                    pass
                try:
                    t_app = float(r.headers.get('X-App-Zeit') or 'x')
                    info['uhr_abweichung_s'] = round(t_app - (t0 + time.time()) / 2.0, 1)
                except ValueError:
                    pass
                return bytes(b), None, info
    except TimeoutError:
        return None, 'App antwortet nicht binnen %d s' % MOTOR_ZEIT_S, {}
    except aiohttp.ClientError as x:
        return None, 'App nicht erreichbar (%s)' % type(x).__name__, {}


def _tage(q: str | None) -> str | None:
    q = (q or '7').strip()
    if q == 'alles':
        return q
    if q.isdigit() and 1 <= int(q) <= TAGE_MAX:
        return str(int(q))
    return None


async def antwort_bauen(hass, user, tage: str) -> tuple[bytes, str]:
    from homeassistant.const import __version__ as ha_version
    app_tgz, grund, info = await app_holen(hass, tage)
    werte: tuple[str, ...] = ()
    try:
        from . import gesicht as G
        s = await hass.async_add_executor_job(G.schluessel_lesen, hass.config.path(*G.SCHLUESSEL_DATEI))
        werte = (s,) if s else ()
    except Exception:   # noqa: BLE001
        pass
    from . import gesicht as G2
    k = G2._geladen(hass)
    ha = {'ha_version': ha_version, 'zeitzone': str(hass.config.time_zone), 'integration_version': _manifest_version(), 'tage': tage,
          'nutzer': getattr(user, 'name', None) or '-', 'nutzer_admin': bool(getattr(user, 'is_admin', False)),
          'motor_adresse': getattr(k, 'adresse', None), 'app_info': info}
    jetzt = time.time()
    b, i = await hass.async_add_executor_job(paket_bauen, app_tgz, grund, info, hass.config.path(*ORDNER), os.path.dirname(__file__), ha, werte, jetzt)
    prot('EXPORT %s Tage fuer %s: %d B, App %s' % (tage, ha['nutzer'], len(b), 'ja' if app_tgz is not None else 'nein (%s)' % grund))
    return b, 'dewo_protokoll_%s.tgz' % time.strftime('%Y%m%d_%H%M', time.localtime(jetzt))


def _manifest_version() -> str:
    try:
        with open(os.path.join(os.path.dirname(__file__), 'manifest.json'), 'rb') as f:
            return str(json.loads(f.read().decode('utf-8')).get('version'))
    except (OSError, ValueError):
        return '-'


try:
    from homeassistant.components.http import HomeAssistantView as _View
except ImportError:   # ausserhalb von HA (Gates auf LXC 107): nur die Funktionen oben
    _View = object


class ProtokollView(_View):
    url = URL
    name = 'api:energiesteuerung:protokoll'
    requires_auth = True

    async def get(self, request):
        from aiohttp import web
        from homeassistant.components.http import KEY_HASS, KEY_HASS_USER
        hass = request.app[KEY_HASS]
        tage = _tage(request.query.get('tage'))
        if tage is None:
            return web.json_response({'fehler': 'tage 1..%d oder alles' % TAGE_MAX}, status=400)
        user = request.get(KEY_HASS_USER)
        if not _SPERRE:
            _SPERRE.append(asyncio.Lock())
        if _SPERRE[0].locked():
            return web.json_response({'fehler': 'ein Export laeuft schon -- gleich noch einmal'}, status=429)
        async with _SPERRE[0]:
            b, name = await antwort_bauen(hass, user, tage)
        return web.Response(body=b, headers={'Content-Type': 'application/gzip', 'Content-Disposition': 'attachment; filename="%s"' % name,
                                             'Cache-Control': 'no-store'})


def _ws():
    import voluptuous as vol
    from homeassistant.components import websocket_api

    from homeassistant.core import callback

    @websocket_api.websocket_command({vol.Required('type'): DOMAIN + '/protokoll_link', vol.Optional('tage', default='7'): str})
    @callback
    def ws_protokoll_link(hass, connection, msg):
        from homeassistant.components.http.auth import async_sign_path
        tage = _tage(msg.get('tage'))
        if tage is None:
            connection.send_error(msg['id'], 'invalid_format', 'tage 1..%d oder alles' % TAGE_MAX)
            return
        pfad = async_sign_path(hass, '%s?tage=%s' % (URL, tage), dt.timedelta(seconds=LINK_S), refresh_token_id=connection.refresh_token_id)
        connection.send_result(msg['id'], {'pfad': pfad, 'gueltig_s': LINK_S})
    return ws_protokoll_link


try:
    ws_protokoll_link = _ws()
except ImportError:   # ausserhalb von HA
    ws_protokoll_link = None
