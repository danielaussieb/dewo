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
IPROTOKOLL_V3 (25.12.2026, Paket 54): PROTOKOLL_FERTIG_V1 -- gepackt wird im Hintergrund, die Seite zeigt es an und holt die Datei erst, wenn sie fertig ist
(vorher "gestartet" vor dem Packen, und ein zweiter Klick lieferte eine protokoll.json); PROTOKOLL_ZUEGIG_V1 -- was die App schon geschwaerzt hat, laeuft
hier nicht noch einmal durch.
IPROTOKOLL_V2 (23.12.2026, Paket 46, WEITERGABE_V1): das Paket laesst sich weitergeben. Namen und Standort raus wie in der App (basis/weitergabe.py,
byte-gleich): die Integration kennt die Namen (Nutzer, Personen, Bereiche, Tibber-Wohnung) und die Koordinaten, nennt sie der App im Kopf
X-Protokoll-Namen und geht zuletzt selbst ueber alles, auch ueber den Teil einer aelteren App.
Schwaerzen wie die App (bekannter Schluessel, JWT, Bearer, token/password=...). Schreibt nur unter /config/energiesteuerung/protokoll/.
Schalter PROTOKOLL in __init__.py (Rueckweg sed auf False: kein Protokoll, kein Pfad, kein Kommando -- wie 1.18.0).
"""
from __future__ import annotations

import asyncio
import datetime as dt
import gzip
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
import zlib
from typing import Any

try:
    from .basis import weitergabe as _w
except ImportError:   # ausserhalb von HA (Gates): als einzelne Datei
    from basis import weitergabe as _w

VERSION = 'IPROTOKOLL_V3'
DOMAIN = 'energiesteuerung'
ORDNER = ('energiesteuerung', 'protokoll')
DATEI = 'integration.log'
ENTWURF_DATEI = 'anlage_entwurf.json'   # der Entwurf der Einrichtung (entwurf.py) liegt in /config/energiesteuerung/
MAX_B = 1024 * 1024
BACKUPS = 9
URL = '/api/energiesteuerung/protokoll'
LINK_S = 900   # so lange wie FERTIG_S (PROTOKOLL_APP_V1): in der App fuers Handy tippt der Mensch erst, wenn er wieder hinsieht
APP_BESETZT_N, APP_BESETZT_S = 130, 5   # packt die App gerade schon: so oft und in diesem Abstand noch einmal fragen
FERTIG_S = 900   # PROTOKOLL_FERTIG_V1: so lange liegt das fertige Paket bereit (Android fragt zweimal, erst die Seite, dann der Download-Dienst)
MOTOR_PFAD = '/api/v1/protokoll'
MOTOR_ZEIT_S = 600   # 'alles' (30 Tage) dauert auf einem kleinen Rechner Minuten
MOTOR_MAX_B = 100 * 1024 * 1024   # Zweitpruefer e7512b MUSS 1: das Paket liegt bis zu dreimal im Speicher von HA -- 7 Tage messen ~11 MB
TAGE_MAX = 400
MOTOR_TEILE = ('app/daten/motor/', 'app/zustand/')   # dort nennt "von" die Person, die bedient hat (wie basis/protokoll.py VON_ORDNER)
PROT_LOGGER = 'energiesteuerung_protokoll'
HAUPT_LOGGER = 'custom_components.energiesteuerung'
DATA_KEY = 'energiesteuerung_protokoll'
AUFTRAG_KEY = 'energiesteuerung_protokoll_auftrag'
GESCHWAERZT = '<GEHEIM>'
JWT = re.compile(r'eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}')
BEARER = re.compile(r'(Bearer\s+)[A-Za-z0-9._~+/=-]{8,}')
GEHEIM_RX = re.compile(r'(?P<kw>(?<![A-Za-z0-9])\w{0,40}?(?:TOKEN|PASSWORD|PASSWORT|PASSWD|(?<!ENG)PASS|PWD|PW|SECRET|GEHEIMNIS|KENNWORT|API_?KEY|KEY|SCHLUESSEL|AUTH)\w{0,20}["\']?\s*[:=]\s*(?:(?:Bearer|Basic|Token|Digest|Negotiate)\s+)?)(?:"(?:[^"\\\n]|\\.)*"?|\'(?:[^\'\\\n]|\\.)*\'?|[^\s"\']{3,})'
                       r'|(?P<b>\bBearer\s+)[\w.-]{6,}'
                       r'|eyJ[\w-]{10,}\.[\w.-]*|-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?(?:-----END [A-Z ]*PRIVATE KEY-----|$)', re.I)   # wortgleich diagnostics.py _GEHEIM (Integration, DIAGNOSE_V1)
HEX64 = re.compile(r'\b[0-9a-fA-F]{64}\b')

_L = logging.getLogger(PROT_LOGGER)
_L.propagate = False   # schon beim Laden des Moduls (Zweitpruefer KANN 4): nie ins HA-Log, auch mit PROTOKOLL False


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
        kw = m.group('kw') or m.group('b') or ''
        v, vorn, hinten = _wert_rahmen(kw, m.group(0)[len(kw):])
        if GESCHWAERZT in v or v in ('', 'null', 'None', 'none', 'true', 'false', '-'):
            return m.group(0)
        n += 1
        return kw + vorn + GESCHWAERZT + hinten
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


def _entpackt(b: bytes) -> bytes:
    try:
        return gzip.decompress(b)
    except (OSError, EOFError, zlib.error):
        return b''


def _app_glied(w: _w.Weitergabe, name: str, b: bytes, neu: dict[str, tuple[str, int, str] | None]) -> tuple[str, bytes] | None:
    """WEITERGABE_V1: ein Glied der App ohne Namen und genauen Standort (eine App ab PROTOKOLL_V2 hat das schon getan, dann aendert sich nichts).
    INDEX.tsv und MD5SUMS stehen im Paket der App zuletzt: ihre Zeilen folgen den Aenderungen. None: ein Mitschnitt, den niemand lesen kann."""
    kurz = name[4:]
    if kurz in ('INDEX.tsv', 'MD5SUMS'):
        z = []
        for x in b.decode('utf-8', 'replace').splitlines():
            t = x.split('\t') if kurz == 'INDEX.tsv' else x.split('  ', 1)
            k = t[0] if kurz == 'INDEX.tsv' else t[-1]
            n = neu.get(k)
            if k in neu and n is None:
                continue
            if n and kurz == 'INDEX.tsv':
                t = [n[0], str(n[1]), n[2]] + [w.text(y) for y in t[3:]]
            elif n:
                t = [n[2], n[0]]
            z.append(('\t' if kurz == 'INDEX.tsv' else '  ').join(t))
        b2 = ('\n'.join(z) + '\n').encode('utf-8')
    elif name.endswith('.gz'):
        try:
            roh = gzip.decompress(b)
            r2 = w.binaer(roh)
        except (OSError, EOFError, zlib.error, ValueError):
            neu[kurz] = None
            return None
        b2 = b if r2 == roh else gzip.compress(r2, 6, mtime=0)
    else:
        b2 = w.text(b.decode('utf-8', 'replace'), von=name.startswith(MOTOR_TEILE)).encode('utf-8')
    n2 = name if kurz in ('INDEX.tsv', 'MD5SUMS') else w.text(name)
    if b2 != b or n2 != name:
        neu[kurz] = (n2[4:], len(b2), hashlib.md5(b2).hexdigest())
        return n2, b2
    return name, b


def paket_bauen(app_tgz: bytes | None, app_grund: str | None, app_info: dict, prot_ordner: str, int_ordner: str, ha: dict,
                werte: tuple[str, ...], jetzt: float, w: _w.Weitergabe | None = None) -> tuple[bytes, dict]:
    """Das eine tgz (Executor). w: Namen und Standort, die nicht hinein duerfen. -> (bytes, info)."""
    w = w or _w.Weitergabe()
    buf = io.BytesIO()
    idx: list[tuple[str, int, str]] = []
    fehlt: list[str] = []
    n_geschw = 0
    with tarfile.open(fileobj=buf, mode='w:gz', compresslevel=6) as t:
        def dazu(name: str, b: bytes, mt: float | None = None, frei: bool = False) -> None:
            if not frei:   # WEITERGABE_V1: jedes Glied ohne Namen und genauen Standort (frei: schon gelaufen oder nur Pruefsummen)
                name, b = w.text(name), w.text(b.decode('utf-8', 'replace')).encode('utf-8')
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
                    neu: dict[str, tuple[str, int, str] | None] = {}   # Pfad unter app/ -> (Pfad, Bytes, md5), wenn hier noch etwas zu schwaerzen war
                    glieder = a.getmembers()
                    for m in glieder:   # zuerst: wer in den Dateien des Motors steht (eine aeltere App hat ihn noch in ihren Logs)
                        if m.isfile() and m.name.startswith(MOTOR_TEILE) and not m.name.endswith('.gz'):
                            w.sammeln(a.extractfile(m).read().decode('utf-8', 'replace'), von=True)
                    # PROTOKOLL_ZUEGIG_V1: eine App mit derselben Schwaerzung und unseren Namen hat jedes Glied schon geprueft -- ein zweites Mal dauerte Minuten
                    # und bremste Home Assistant. Kennt sie eine andere Fassung oder unsere Namen nicht, laeuft alles wie bisher noch einmal durch.
                    schon = app_info.get('weitergabe') == _w.VERSION and app_info.get('namen_aus_ha') is True and app_info.get('alle_namen') is True and not w.ohne
                    for m in glieder:
                        if not m.isfile() or not m.name.startswith('app/') or '..' in m.name.split('/'):
                            continue
                        roh = a.extractfile(m).read()
                        if schon:
                            w.nummern(_entpackt(roh) if m.name.endswith('.gz') else roh)
                        g = (m.name, roh) if schon else _app_glied(w, m.name, roh, neu)
                        if g is None:
                            fehlt.append('%s: herausgenommen -- nicht lesbar (beschaedigt)' % m.name)
                            continue
                        name, b = g
                        if name == 'app/UEBERSICHT.txt':
                            app_ueb = b.decode('utf-8', 'replace')
                        dazu(name, b, m.mtime, frei=True)
            except (tarfile.TarError, OSError, EOFError, zlib.error) as x:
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
             'Geschwaerzte Stellen (Integration): %d' % n_geschw,
             'Zum Weitergeben: Personen heissen Nutzer 1, Nutzer 2, ..., der Standort steht nur auf rund 10 km genau' + _w.allein_satz(w.allein) if not w.ohne else
             'VOR DEM WEITERGEBEN DURCHSEHEN: Namen koennen noch darin stehen (nicht gelesen: %s)' % ', '.join(w.ohne), '',
             'Aufbau: app/ (Protokoll und Daten der App, darin app/UEBERSICHT.txt) . integration/protokoll/ (Protokoll der Integration, rotierend) .',
             'integration/einrichtung/ (Entwurf der Einrichtung, wenn gesendet) .',
             'integration/FASSUNGEN.tsv . integration/ha.json . FEHLT.txt . INDEX.tsv . MD5SUMS', '']
        if fehlt:
            z += ['Was fehlt:'] + ['  ' + x for x in fehlt] + ['']
        if app_ueb:
            z += ['---------------- Teil der App ----------------', app_ueb if not w.ohne else app_ueb.replace('Zum Weitergeben:', 'Im Teil der App:')]
        dazu('UEBERSICHT.txt', '\n'.join(z).encode('utf-8'))
        dazu('FEHLT.txt', ('\n'.join(fehlt) + '\n' if fehlt else 'nichts\n').encode('utf-8'))
        dazu('INDEX.tsv', ('pfad\tbytes\tmd5\n' + ''.join('%s\t%d\t%s\n' % x for x in idx)).encode('utf-8'), frei=True)
        dazu('MD5SUMS', ''.join('%s  %s\n' % (x[2], x[0]) for x in idx if x[0] != 'INDEX.tsv').encode('utf-8'), frei=True)
    b = buf.getvalue()
    return b, {'bytes': len(b), 'glieder': len(idx), 'app': app_tgz is not None, 'geschwaerzt': n_geschw, 'namen_ersetzt': w.n}


def _namen_im_protokoll(prot_ordner: str, w: _w.Weitergabe) -> None:
    """wer im eigenen Protokoll steht, aber nicht mehr in Home Assistant (umbenannt, geloescht). Executor."""
    try:
        for n in sorted(x for x in os.listdir(prot_ordner) if x.startswith(DATEI)):
            with open(os.path.join(prot_ordner, n), 'rb') as f:
                w.sammeln(f.read(MAX_B * 2).decode('utf-8', 'replace'))
    except OSError:
        pass


_TIBBER_KENNUNG = re.compile(r'sensor\.(?:electricity_price|strompreis)_(\w{3,}?)(?:_\d)?\Z')   # (_2: der zweite gleichen Namens)


async def wer_und_wo(hass) -> _w.Weitergabe:
    """WEITERGABE_V1: was Home Assistant ueber die Bewohner und den Ort weiss -- nur zum Weglassen. Wirft nie: faellt eine Quelle aus, steht sie in
    w.ohne (und in der UEBERSICHT), die anderen gelten."""
    from homeassistant.util import slugify   # so heissen die Namen in Entities, auch aus anderen Schriften
    w = _w.Weitergabe()

    async def nutzer():
        for u in await hass.auth.async_get_users():
            if not u.system_generated:
                w.name_dazu(u.name, 'nutzer', slugify(u.name or ''))

    async def personen():
        for s in hass.states.async_all('person'):
            w.name_dazu(s.attributes.get('friendly_name'), 'nutzer', slugify(str(s.attributes.get('friendly_name') or '')))

    async def orte():
        w.ort_dazu(hass.config.latitude, hass.config.longitude)
        w.name_dazu(hass.config.location_name, 'ort', slugify(hass.config.location_name or ''))
        for s in hass.states.async_all('zone'):
            w.name_dazu(s.attributes.get('friendly_name'), 'ort', slugify(str(s.attributes.get('friendly_name') or '')))
            w.ort_dazu(s.attributes.get('latitude'), s.attributes.get('longitude'))

    async def tibber():   # die Wohnung heisst dort oft wie die Strasse
        from homeassistant.helpers import device_registry as dr, entity_registry as er
        for e in hass.config_entries.async_entries('tibber'):
            for d in dr.async_entries_for_config_entry(dr.async_get(hass), e.entry_id):
                for x in (d.name, d.name_by_user):
                    w.name_dazu(x, 'adresse', slugify(x or ''))
            for x in er.async_entries_for_config_entry(er.async_get(hass), e.entry_id):   # die Kennung traegt den Namen, den die Wohnung beim Einrichten hatte
                k = _TIBBER_KENNUNG.match(x.entity_id)
                if k and not set(k.group(1).split('_')) <= _w.WORT:
                    w.name_dazu(k.group(1).replace('_', ' '), 'adresse', k.group(1))

    async def protokoll():
        await hass.async_add_executor_job(_namen_im_protokoll, hass.config.path(*ORDNER), w)
    for f in (nutzer, personen, orte, tibber, protokoll):
        try:
            await f()
        except Exception as x:   # noqa: BLE001
            w.ohne.append(f.__name__)
            prot('WEITERGABE: %s nicht gelesen (%s)' % (f.__name__, type(x).__name__))
    return w


async def app_holen(hass, tage: str, w: _w.Weitergabe) -> tuple[bytes | None, str | None, dict]:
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
    kopf[_w.KOPF] = _w.kopf_bauen(w.liste, w.orte)   # WEITERGABE_V1: dieselben Nummern in beiden Teilen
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
                info['alle_namen'] = _w.kopf_lesen(kopf[_w.KOPF]) == ([tuple(x) for x in w.liste], [tuple(x) for x in w.orte])   # der Kopf ist begrenzt: fiel etwas weg, hier noch einmal schwaerzen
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


def auftrag(hass, user, tage: str) -> dict:
    """PROTOKOLL_FERTIG_V1: das Paket wird im Hintergrund gebaut, die Seite fragt nach (wo es steht) und holt die Datei erst, wenn sie da ist. Je Zeitraum
    ein Auftrag, gebaut wird einer nach dem anderen (die App packt nur einmal zugleich); wer waehrenddessen dasselbe will, bekommt denselben.
    -> {tage, seit, schritt, aufgabe, fertig (bytes, name) | None, fehler}"""
    alle = hass.data.setdefault(AUFTRAG_KEY, {})
    a = alle.get(tage)
    if a is not None and laeuft(a):
        return a
    fertige = sorted((x for x in alle.values() if not laeuft(x) and x is not a), key=lambda x: x['seit'])
    for x in ([a] if a is not None else []) + fertige[:-1]:   # der Speicher gehoert Home Assistant: hoechstens ein fertiges neben dem neuen
        _auftrag_weg(alle, x)
    vor = [x['aufgabe'] for x in alle.values() if laeuft(x)]
    a = {'tage': tage, 'nutzer': getattr(user, 'id', None), 'seit': time.time(), 'schritt': 'wartet' if vor else 'app', 'fertig': None, 'fehler': None}
    alle[tage] = a

    async def weg():
        await asyncio.sleep(FERTIG_S)
        a['weg'] = None
        _auftrag_weg(alle, a)

    async def lauf():
        try:
            if vor:
                await asyncio.wait(vor)
            a['schritt'] = 'app'
            a['fertig'] = await antwort_bauen(hass, user, tage, a)
            a['seit_fertig'] = time.time()
        except Exception as x:   # noqa: BLE001 -- die Seite nennt es
            logging.getLogger(__name__).exception('Protokoll nicht gebaut')
            a['fehler'] = 'nicht gebaut (%s)' % type(x).__name__
        except BaseException:
            a['fehler'] = 'abgebrochen'
            raise
        for x in sorted((x for x in alle.values() if not laeuft(x) and x is not a), key=lambda x: x['seit'])[:-1]:
            _auftrag_weg(alle, x)
        a['weg'] = hass.async_create_background_task(weg(), 'energiesteuerung protokoll aufraeumen')   # beim Beenden bricht HA sie selbst ab
    a['aufgabe'] = hass.async_create_background_task(lauf(), 'energiesteuerung protokoll')
    return a


def laeuft(a: dict) -> bool:
    return a['fertig'] is None and a['fehler'] is None


def wartet_noch(a: dict, nutzer: str | None) -> bool:
    """PROTOKOLL_FLINK_V1: fertig, aber noch von niemandem abgeholt (die Seite war zu, das Handy gesperrt): wer noch einmal
    tippt, bekommt es sofort. Nur derselbe Nutzer: sein Name steht darin."""
    return a['fertig'] is not None and not a.get('geholt') and a.get('nutzer') == nutzer and time.time() - a.get('seit_fertig', 0) < FERTIG_S / 2


def _auftrag_weg(alle: dict, a: dict) -> None:
    if alle.get(a['tage']) is a:
        alle.pop(a['tage'])
    if a.get('weg') is not None:
        a['weg'].cancel()


async def antwort_bauen(hass, user, tage: str, stand: dict | None = None) -> tuple[bytes, str]:
    from homeassistant.const import __version__ as ha_version
    w = await wer_und_wo(hass)
    for _i in range(APP_BESETZT_N):
        app_tgz, grund, info = await app_holen(hass, tage, w)
        if not (grund or '').startswith('App antwortet HTTP 429'):
            break
        await asyncio.sleep(APP_BESETZT_S)   # sie packt noch an einem frueheren Auftrag (Home Assistant startete mittendrin neu)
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
    if stand is not None:
        stand['schritt'] = 'packen'
    b, i = await hass.async_add_executor_job(paket_bauen, app_tgz, grund, info, hass.config.path(*ORDNER), os.path.dirname(__file__), ha, werte, jetzt, w)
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
        a = hass.data.get(AUFTRAG_KEY, {}).get(tage)
        if a is None or a['fehler'] is not None or (a['fertig'] is not None and request.query.get('fertig') != '1'):
            a = auftrag(hass, user, tage)
        if a['fertig'] is None:   # eine aeltere Seite (noch im Speicher des Browsers) holt direkt: sie wartet auf denselben Auftrag
            await asyncio.shield(a['aufgabe'])
        if a['fertig'] is None:
            return web.Response(status=500, text='Protokoll %s' % a['fehler'])
        b, name = a['fertig']
        a['geholt'] = True
        return web.Response(body=b, headers={'Content-Type': 'application/gzip', 'Content-Disposition': 'attachment; filename="%s"' % name,
                                             'Cache-Control': 'no-store'})


def _ws():
    import voluptuous as vol
    from homeassistant.components import websocket_api

    from homeassistant.core import callback

    @websocket_api.websocket_command({vol.Required('type'): DOMAIN + '/protokoll_link', vol.Optional('tage', default='7'): str, vol.Optional('warten'): bool, vol.Optional('neu'): bool})
    @callback
    def ws_protokoll_link(hass, connection, msg):
        from homeassistant.components.http.auth import async_sign_path
        tage = _tage(msg.get('tage'))
        if tage is None:
            connection.send_error(msg['id'], 'invalid_format', 'tage 1..%d oder alles' % TAGE_MAX)
            return
        fertig = ''
        if msg.get('warten'):   # PROTOKOLL_FERTIG_V1: erst bauen; die Seite fragt alle paar Sekunden wieder (neu: der Klick, danach nur noch nachfragen)
            a = hass.data.get(AUFTRAG_KEY, {}).get(tage)
            if a is None or (msg.get('neu') and not laeuft(a) and not wartet_noch(a, getattr(connection.user, 'id', None))):
                a = auftrag(hass, connection.user, tage)
            if a['fehler'] is not None:
                connection.send_error(msg['id'], 'failed', a['fehler'])
                return
            if a['fertig'] is None:
                connection.send_result(msg['id'], {'laeuft': True, 'seit_s': round(time.time() - a['seit'], 1), 'schritt': a['schritt']})
                return
            fertig = '&fertig=1'
        pfad = async_sign_path(hass, '%s?tage=%s%s' % (URL, tage, fertig), dt.timedelta(seconds=LINK_S), refresh_token_id=connection.refresh_token_id)
        connection.send_result(msg['id'], {'pfad': pfad, 'gueltig_s': LINK_S})
    return ws_protokoll_link


try:
    ws_protokoll_link = _ws()
except ImportError:   # ausserhalb von HA
    ws_protokoll_link = None
