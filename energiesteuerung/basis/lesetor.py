#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""lesetor.py -- LESETOR_V3 (04.12.2026, Buendel e3712c, Vertrag S9R Abschnitt 1; Rueckweg ein --zurueck e3712c). V3 = V2 + drei Teile:
ZUGANG_FD_V1 --zugang-fd N (Zugang aus Dateideskriptor N bis EOF, nie ueber die Umgebung; beide Wege zugleich: rc 2). NICHT_AUSLESBAR_V1 prctl
PR_SET_DUMPABLE 0 vor dem Lesen des Zugangs (Auskunft schutz). EVCC_LESEN_V1 --evcc URL [--evcc-port 7070]: nur GET /api/state lesend an evcc.
Nacharbeit (Zweitpruefung): --evcc-datei PFAD (URL nie in cmdline; Datei 0600 des Tors, sonst ohne evcc + Grund), Gesamtfrist je Anfrage
(--evcc-frist, auch Kopf), unbrauchbare URL immer mit festem Text, doppeltes Content-Length am evcc-Port 400.
V2 = V1 + OVERLAY_V1: hat ein Skript dieses Tors fuer <eid> einen gueltigen Zustand abgelegt (POST /api/states/<eid>), liefert das Tor ab dann
fuer GENAU diese eid den abgelegten Zustand statt des HA-Zustands -- bei GET /api/states/<eid> (ohne Anfrage an HA) und im Listen-GET
/api/states (dort ersetzt; kennt HA die eid nicht, hinten angehaengt; alle anderen Eintraege byte-gleich von HA). Form wie HA (State.as_dict):
entity_id, state (str, <= 255 Zeichen), attributes, last_changed (nur neu, wenn sich state aendert oder force_update), last_reported (jeder POST),
last_updated (neu, wenn sich state oder attributes aendern), context {id, parent_id, user_id}; Zeiten UTC. Ein Koerper, der kein gueltiger Zustand
ist (kaputt, ohne state, zu gross, state > 255 Zeichen oder Liste/Objekt, NaN, nicht als UTF-8 darstellbar), kommt nie ins Overlay (Antwort
wie V1 -- ausser NaN/Ueberlauf: 400, siehe Nacharbeit --, Grund in der Auskunft unter overlay.letzte_abweisung; ein frueherer Overlay-Stand der eid bleibt, wie HA bei einem abgelehnten POST).
Das Overlay ueberlebt einen Neustart des Tors (aus <ablage>/<eid>.json, nur Saetze mit gueltigem Overlay-Teil; echtes Alter bleibt sichtbar).
/api/template und /api/history sehen das Overlay NICHT (das rendert bzw. liefert HA). Abschaltbar: --kein-overlay = Verhalten von V1 (keine
Wiederherstellung, Ablage-Saetze ohne Overlay-Teil, GET = HA). Auskunft: /lesetor/zustand.overlay {an, fassung, zaehler, letzte_abweisung,
eids{eid: {alter_s, md5, geliefert, last_changed, last_updated, verfall_s, verfall_ab, verfallen}}} (md5 ueber die ausgelieferten Bytes).
VERFALL_V1 (Nacharbeit e3612a, 04.12.): traegt der POST den Kopf X-Lesetor-Verfall-S: <Sekunden> (1..9999999; 0 = aus, wie HA expire_after),
liefert das Overlay ab <Zeit des POST> + S die Form, die HA einem abgelaufenen MQTT-Sensor gibt (mqtt/sensor.py _value_is_expired ->
available False -> helpers/entity.py: state 'unavailable', attributes nur VERFALL_BLEIBT, Zeitregeln wie ein HA-Schreiben zum Ablaufzeitpunkt);
jeder neue POST stellt den Ablauf neu (wie jede MQTT-Nachricht). Ohne Kopf kein Verfall. Unbrauchbarer Kopf: 400, nichts abgelegt (Grund).
Ueberlebt den Neustart wie das Overlay (Satz-Teil 'verfall'). Bei --kein-overlay wird der Kopf nicht beachtet (V1).
WS_LESEN_V1 (Nacharbeit e3612a, 04.12.): GET /api/websocket mit Upgrade am Tor-Port = WebSocket wie HA, oben ueber <ziel>/api/websocket
(wie der Motor der App). Das Tor meldet sich oben mit dem echten Zugang an (vor dem 101; scheitert das: 502/504, kein WebSocket), gibt dem
Skript auth_required und auth_ok von HA weiter (der Zugang des Skripts wird nicht benutzt, geht nie nach oben) und reicht je Nachricht NUR
Befehle der Freigabeliste WS_LESEN durch (kanonisch neu serialisiert, nur das eine Ergebnis mit derselben id zurueck); jeder andere Befehl
(auch jedes subscribe_*): Ergebnis success false, code 'unauthorized', nichts oben, gezaehlt als Sperre. Antwort mit dem Zugang: Fehler-
ergebnis (Spiegel). Nur Standardbibliothek (RFC 6455 im Tor, ohne Erweiterungen). Auskunft: /lesetor/zustand.ws.
Nacharbeit nach Zweitpruefung (04.12., Kennung bleibt; --kein-overlay = V1 ausser der Spiegel-Pruefung in (2)): mit Overlay (1) POST mit NaN/Infinity/
-Infinity oder Zahl ausserhalb float (1e999), auch in attributes -> 400 'Invalid JSON specified.' wie HA, nichts abgelegt; (4) unbrauchbarer
Kopf X-Lesetor-Verfall-S (nicht genau einmal 0..9999999 ganze Sekunden) -> 400, nichts abgelegt. (2) Wiederherstellung prueft den Zugang
auch nach dem Dekodieren (\\uXXXX, verschachtelt) -> Satz verworfen, FEHLER-Zeile und letzter_fehler; /lesetor/ablage/<eid> mit Spiegel-
Pruefung (502, auch ohne Overlay). (3) Wiederherstellung liest nur regulaere Dateien (lstat vor dem Oeffnen, O_NONBLOCK|O_NOFOLLOW); FIFO u. a.: verworfen, gemeldet.
--- V1 (03.12.2026, Buendel e3512d, Baustufe S9 Teil 1b 'Plan in der App im Schatten'):

Die eine Stelle, ueber die Planungs-Skripte im Schatten Home Assistant erreichen: ein eigener PROZESS zwischen Skript und HA mit harter
Schreibsperre (kein Schalter lockert sie). Nur dieser Prozess kennt den echten Zugang (Umgebungsvariable LESETOR_TOKEN, nach dem Lesen aus
os.environ entfernt; nie Argument, Datei, Log oder Antwort). Die Skripte bekommen HASS_URL=http://127.0.0.1:<port> und ein Platzhalter-Token.

Regeln am Tor (der Pfad wird roh geprueft, nie dekodiert; '..', '//', '#', '\\', Steuer- und Nicht-ASCII-Zeichen, absolute URL -> gesperrt):
  1. durchgereicht (lesen): GET /api/ . GET /api/config . GET /api/states . GET /api/states/<eid> . GET /api/history/period[/<zeit>][?query]
     . POST /api/template (Koerper <= 64 kB). Antwort von HA unveraendert (Status, Content-Type, Koerper; auch 404); der Authorization-Kopf
     des Skripts wird verworfen und durch den echten ersetzt; weitergereicht werden nur Content-Type und Accept.
  2. abgelegt (Schreibversuch, NICHT weitergereicht): POST /api/states/<eid> mit JSON {state, attributes} -> Speicher und <ablage>/<eid>.json
     (atomar), Antwort 200 im Format von HA. V1/--kein-overlay: ein GET derselben Entity liefert weiter HA; V2: das Overlay (siehe oben).
  3. gesperrt: alles andere -> 403 {"message": "Leselauf: gesperrt"}, gezaehlt, Methode und Pfad (ohne Query) als letzte Sperre.
Auskunft (GET /lesetor/zustand, /lesetor/ablage/<eid>, /lesetor/datei/<NAME>) am Tor und am Auskunfts-Lauscher; der Auskunfts-Lauscher reicht
NICHTS an HA durch (jede andere Anfrage dort: 404, gezaehlt).

Aufruf:
  LESETOR_TOKEN=... python3 -B lesetor.py --dienst --ziel URL --ablage DIR [--port 8771] [--port-auskunft 8772] [--bind-auskunft 0.0.0.0]
                                          [--datei NAME=PFAD_ODER_GLOB ...] [--zeitlimit 55] [--kein-overlay]
                                          [--evcc http://host[:port] | --evcc-datei PFAD] [--evcc-port 7070] [--evcc-frist 10]
  python3 -B lesetor.py --dienst --zugang-fd N ...   (V3: Zugang aus Dateideskriptor N statt LESETOR_TOKEN)
  python3 -B lesetor.py --selbsttest          (ohne Netz nach aussen: Attrappe von HA im selben Prozess auf Loopback)
Nur Standardbibliothek, Python >= 3.8. Rueckweg: ein --zurueck e3712c (V2: ein --zurueck e3612a; V1: ein --zurueck e3512d).
Schalter V3 (aus = Verhalten V2): sed -i 's/^ZUGANG_FD = True/ZUGANG_FD = False/' . 's/^NICHT_AUSLESBAR = True/NICHT_AUSLESBAR = False/'
  . 's/^EVCC_LESEN = True/EVCC_LESEN = False/' (je in basis/lesetor.py).
"""
import argparse
import base64
import datetime as dt
import glob
import hashlib
import http.client
import http.server
import io
import json
import os
import re
import select
import signal
import socket
import ssl
import stat
import sys
import threading
import time
import urllib.parse

FASSUNG = 'LESETOR_V3'
NORM_TOR = True                        # NORM_TOR_V1 (20.12.2026, doku BAU_2026-12-70): --norm-anlage DIR rechnet die Norm-Entities des Standorts
                                       # (basis/norm.py) bei GET /api/states/<norm-eid>, im Listen-GET und in /api/history. False: wie V3.
NORM_TOR_FASSUNG = 'NORM_TOR_V1'


def _norm_laden():
    """NORM_V1: basis/norm.py neben dieser Datei -- als Paket-Teil, sonst ueber den Pfad (der Verteiler und Gates laden basis-Dateien per
    Dateipfad, ohne Paket); fehlt die Datei (allein kopiert), None: ohne Normierung im Standort aendert sich nichts, mit ihr nennt pruefe() es."""
    try:
        from . import norm as n
        return n
    except ImportError:
        pass
    import importlib.util as _ilu
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'norm.py')
    m = sys.modules.get('es_basis_norm')
    if m is not None and getattr(m, '__file__', None) == p:
        return m
    if not os.path.isfile(p):
        return None
    sp = _ilu.spec_from_file_location('es_basis_norm', p)
    m = _ilu.module_from_spec(sp)
    sp.loader.exec_module(m)
    sys.modules['es_basis_norm'] = m
    return m


_norm = _norm_laden()   # NORM_TOR_V1
AUSSETZER = True                       # AUSSETZER_V1 (24.12.2026, BAU 90 §8, Paket 53): kurzer Aussetzer von HA. Ein Planer schickt an GET den Kopf X-Lesetor-Letzt: <Sekunden>
                                       # und bekommt dafuer eine zweite Frage und, wenn auch die scheitert, den letzten gelesenen Zustand (Tor.fest). Ohne den Kopf (Treiber,
                                       # Waechter, Geraete) aendert sich nichts. False: der Kopf wird nicht beachtet, wie LESETOR_V3
LETZT_KOPF, ALTER_KOPF, WEG_KOPF = 'X-Lesetor-Letzt', 'X-Lesetor-Alter-S', 'X-Lesetor-Weg'
AUSSETZER_PAUSE_S = 1.0                # vor der zweiten Frage
AUSSETZER_SCHNELL_S = 3.0              # eine zweite Frage nur, wenn die erste schnell scheiterte
AUSSETZER_FRIST_S = 8.0                # je Frage nach einem Zustand (zwei Fragen und die Pause bleiben unter den 20 s des Verteilers)
AUS_WEG = 3                            # so viele verschiedene Fragen in Folge ohne Antwort: HA ist weg
LETZT_MAX_S = 86400                    # laenger wird nichts gemerkt
LETZT_404_S = 1200                     # 404 auf etwas, das eben noch da war (HA startet neu)
LETZT_MAX_B = 256 * 1024               # je Zustand
LETZT_MAX_EIDS = 500
LETZT_SCHREIB_S = 60
ZUGANG_FD = True                       # ZUGANG_FD_V1: --zugang-fd N (False: Option abgewiesen, rc 2 -- wie V2, das sie nicht kannte)
NICHT_AUSLESBAR = True                 # NICHT_AUSLESBAR_V1: prctl(PR_SET_DUMPABLE, 0) im Dienst (False: wie V2)
EVCC_LESEN = True                      # EVCC_LESEN_V1: --evcc oeffnet den lesenden evcc-Weg (False: --evcc nicht beachtet, kein Port, wie V2)
ZUGANG_FD_S = 5                        # so lange wartet der Dienst hoechstens auf EOF am Zugangs-fd
ZUGANG_FD_MAX = 4096                   # Bytes
PR_SET_DUMPABLE, PR_GET_DUMPABLE = 4, 3   # linux/prctl.h
EVCC_FASSUNG = 'EVCC_LESEN_V1'
EVCC_PORT = 7070                       # wie AUTO_EVCC_PORT des Verteilers (vt_03): der Verteiler der App fragt http://127.0.0.1:7070/api/state
EVCC_PFAD = '/api/state'
EVCC_FRIST_S = 10                      # wie AUTO_EVCC_TIMEOUT_S des Verteilers
MAX_EVCC = 2 * 1024 * 1024             # Antwort von evcc
GLEICHZEITIG_EVCC = 8
EVCC_GESPERRT_TEXT = 'Lesetor: evcc nur lesend (GET /api/state)'
OVERLAY_FASSUNG = 'OVERLAY_V1'
MAX_STATE = 255                        # Zeichen, wie HA (MAX_LENGTH_STATE_STATE; laenger -> HA 400 'Invalid state specified.')
HA_FELDER = ('entity_id', 'state', 'attributes', 'last_changed', 'last_reported', 'last_updated', 'context')   # Reihenfolge wie HA State.as_dict
_CROCKFORD = '0123456789ABCDEFGHJKMNPQRSTVWXYZ'
VERFALL_FASSUNG = 'VERFALL_V1'
VERFALL_KOPF = 'X-Lesetor-Verfall-S'
RE_VERFALL = re.compile(r'^[0-9]{1,7}$')
# Attribute, die HA einem nicht verfuegbaren Zustand laesst (helpers/entity.py __async_calculate_state, HA 2026.12: capability_attributes
# -- sensor: state_class bzw. options; group_entities -- und die festen EntityStateAttribute ausser latitude/longitude/restored, die eine
# Entitaet ohne Ort und ohne Wiederherstellung nicht setzt); state_attributes (sensor: last_reset) und extra_state_attributes fallen weg.
VERFALL_BLEIBT = ('state_class', 'options', 'group_entities', 'unit_of_measurement', 'assumed_state', 'attribution', 'device_class',
                  'entity_picture', 'icon', 'friendly_name', 'supported_features')
WS_FASSUNG = 'WS_LESEN_V1'
WS_LESEN = ('energy/solar_forecast', 'recorder/statistics_during_period')   # lesend; gemessen in zeitreihe.py (ws_call), 04.12.2026
WS_GUID = '258EAFA5-E914-47DA-95CA-C5AB0DC85B11'
MAX_WS = 16 * 1024 * 1024              # je WebSocket-Nachricht
WS_FREMD_MAX = 200                     # Nachrichten oben ohne passende id, bevor das Tor die Sitzung beendet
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
RE_TOT = re.compile(rb'"state": *"(unavailable|unknown)"')   # AUSSETZER_V1
RE_NAME = re.compile(r'^[A-Za-z0-9_][A-Za-z0-9_.-]{0,63}$')
RE_ZEIT = re.compile(r'^(?:[0-9A-Za-z:._+-]|%(?:2[bB]|3[aA]))+$')
RE_QUERY = re.compile(r'^[A-Za-z0-9_.,:=&%+~-]*$')
RE_CTYPE = re.compile(r'^[a-z]+/[a-z0-9.+-]+(; ?charset=[A-Za-z0-9_-]+)?$')
RE_ZAHL = re.compile(r'^[0-9]{1,12}$')
LESEN_FEST = {'/api/', '/api/config', '/api/states'}


def jetzt_iso():
    return dt.datetime.now().astimezone().isoformat(timespec='seconds')


def iso_utc(ts):
    """Zeitpunkt wie HA ihn zeigt: UTC, isoformat (Mikrosekunden, wenn nicht 0), '+00:00'."""
    return dt.datetime.fromtimestamp(ts, dt.timezone.utc).isoformat()


def ulid(ts):
    """Kontext-id wie HA (ulid_at_time): 26 Zeichen Crockford-Base32 aus 48 bit Millisekunden + 80 bit Zufall."""
    n = (int(ts * 1000) & ((1 << 48) - 1)) << 80 | int.from_bytes(os.urandom(10), 'big')
    return ''.join(_CROCKFORD[(n >> (5 * i)) & 31] for i in range(25, -1, -1))


def ha_bytes(ov):
    """Zustand -> Bytes wie HA (orjson: kompakt, UTF-8 ohne Escapes, Reihenfolge HA_FELDER). Wirft ValueError (NaN, Surrogat)."""
    return json.dumps(ov, ensure_ascii=False, separators=(',', ':'), allow_nan=False).encode('utf-8')


class NichtEndlich(ValueError):
    """POST-Koerper mit NaN/Infinity/-Infinity (JSON-Erweiterung) oder einer Zahl ausserhalb float (1e999 -> inf): kein Zustand (HA: 400)."""


def _json_konstante(x):
    raise NichtEndlich('JSON-Erweiterung %s' % x)


def _json_float(s):
    f = float(s)
    if f != f or f in (float('inf'), float('-inf')):
        raise NichtEndlich('Zahl ausserhalb float')
    return f


def json_endlich(text):
    """json.loads wie HA (orjson): NaN/Infinity/-Infinity und Ueberlauf-Zahlen werfen NichtEndlich (an jeder Stelle, auch verschachtelt)."""
    return json.loads(text, parse_constant=_json_konstante, parse_float=_json_float)


def traegt(x, nadel):
    """-> True, wenn eine Zeichenkette in x (Schluessel oder Wert, beliebig verschachtelt; nach dem JSON-Dekodieren) nadel enthaelt."""
    stapel = [x]
    while stapel:
        y = stapel.pop()
        if isinstance(y, str):
            if nadel in y:
                return True
        elif isinstance(y, dict):
            stapel.extend(y.keys())
            stapel.extend(y.values())
        elif isinstance(y, (list, tuple)):
            stapel.extend(y)
    return False


class _Laut(ValueError):
    """Ablage-Satz beim Neustart verworfen, und das darf nie still sein (Zugang im Satz, keine regulaere Datei): FEHLER-Zeile + letzter_fehler."""


def overlay_bilden(eid, d, alt, ts):
    """OVERLAY_V1: Koerper eines POST (dict, von V1 schon angenommen) -> (Zustand wie HA, bytes) oder wirft ValueError(Grund).
    alt = bisheriger Overlay-Zustand der eid oder None. Zeitregeln wie HA (core.States.async_set_internal)."""
    st = d.get('state')
    if st is None:
        raise ValueError('kein state')
    if isinstance(st, (dict, list)):
        raise ValueError('state ist Liste/Objekt')
    if not isinstance(st, (str, int, float)):
        raise ValueError('state unbrauchbar')
    st = str(st)                                       # HA: str(new_state); True -> 'True', 1.5 -> '1.5'
    if len(st) > MAX_STATE:
        raise ValueError('state laenger %d Zeichen' % MAX_STATE)
    at = d.get('attributes') or {}
    if not isinstance(at, dict):
        raise ValueError('attributes kein Objekt')
    kraft = bool(d.get('force_update', False))
    jetzt = iso_utc(ts)
    gleich_st = alt is not None and alt['state'] == st and not kraft
    gleich_at = alt is not None and alt['attributes'] == at
    if gleich_st and gleich_at:                        # HA: nur last_reported neu, Kontext bleibt
        ov = dict(alt)
        ov['last_reported'] = jetzt
    else:
        ov = {'entity_id': eid, 'state': st, 'attributes': at, 'last_changed': alt['last_changed'] if gleich_st else jetzt,
              'last_reported': jetzt, 'last_updated': jetzt, 'context': {'id': ulid(ts), 'parent_id': None, 'user_id': None}}
    ov = {k: ov[k] for k in HA_FELDER}
    try:
        b = ha_bytes(ov)
    except (ValueError, UnicodeError):
        raise ValueError('nicht als JSON/UTF-8 darstellbar (NaN, Surrogat)')
    return ov, b


def overlay_satz_pruefen(eid, ov):
    """Overlay-Teil eines Ablage-Satzes (Wiederherstellung) -> (Zustand in HA-Reihenfolge, bytes, ts last_reported) oder wirft ValueError."""
    if not isinstance(ov, dict) or set(ov) != set(HA_FELDER):
        raise ValueError('Felder')
    if ov['entity_id'] != eid or not isinstance(ov['state'], str) or len(ov['state']) > MAX_STATE or not isinstance(ov['attributes'], dict):
        raise ValueError('entity_id/state/attributes')
    ts = {}
    for k in ('last_changed', 'last_reported', 'last_updated'):
        v = ov[k]
        if not isinstance(v, str) or not v.endswith('+00:00'):
            raise ValueError(k)
        ts[k] = dt.datetime.fromisoformat(v).timestamp()
    c = ov['context']
    if not isinstance(c, dict) or set(c) != {'id', 'parent_id', 'user_id'} or not isinstance(c['id'], str) or not c['id']:
        raise ValueError('context')
    ov = {k: ov[k] for k in HA_FELDER}
    ov['context'] = {'id': c['id'], 'parent_id': c['parent_id'], 'user_id': c['user_id']}
    try:
        b = ha_bytes(ov)
    except (ValueError, UnicodeError):
        raise ValueError('nicht darstellbar')
    return ov, b, ts['last_reported']


def verfall_bilden(eid, ov, sek, ts):
    """VERFALL_V1: Zustand nach Ablauf (POST-Zeit ts + sek), wie HA ihn zum Ablaufzeitpunkt schreibt (state unavailable, nur VERFALL_BLEIBT
    der Attribute, Zeitregeln wie overlay_bilden gegen den bisherigen Zustand ov). -> ({s, ab, zustand}, ab_ts, bytes)"""
    ab = ts + sek
    x, b = overlay_bilden(eid, {'state': 'unavailable', 'attributes': {k: ov['attributes'][k] for k in VERFALL_BLEIBT if k in ov['attributes']}}, ov, ab)
    return {'s': sek, 'ab': iso_utc(ab), 'zustand': x}, ab, b


def verfall_satz_pruefen(eid, vf):
    """Verfall-Teil eines Ablage-Satzes (Wiederherstellung) -> (Teil, ab_ts, bytes) oder wirft ValueError."""
    if not isinstance(vf, dict) or set(vf) != {'s', 'ab', 'zustand'}:
        raise ValueError('Verfall: Felder')
    if type(vf['s']) is not int or not 0 < vf['s'] <= 9999999 or not isinstance(vf['ab'], str) or not vf['ab'].endswith('+00:00'):
        raise ValueError('Verfall: s/ab')
    x, b, ts = overlay_satz_pruefen(eid, vf['zustand'])
    if x['state'] != 'unavailable' or abs(dt.datetime.fromisoformat(vf['ab']).timestamp() - ts) > 0.001:
        raise ValueError('Verfall: Zustand')
    return {'s': vf['s'], 'ab': vf['ab'], 'zustand': x}, ts, b


# ====================================================== WebSocket (WS_LESEN_V1, RFC 6455, nur Standardbibliothek, keine Erweiterungen)
class WsFehler(Exception):
    """Protokollfehler oder Ende der Gegenseite."""


def ws_accept(schluessel):
    return base64.b64encode(hashlib.sha1((schluessel + WS_GUID).encode('ascii')).digest()).decode('ascii')


def _ws_maske(daten, m):
    n = len(daten)
    if not n:
        return daten
    return (int.from_bytes(daten, 'big') ^ int.from_bytes((m * (n // 4 + 1))[:n], 'big')).to_bytes(n, 'big')


def ws_senden(sock, daten, op=1, client=False):
    """Ein Rahmen (FIN). client=True: maskiert (Client -> Server), sonst unmaskiert."""
    n = len(daten)
    mb = 0x80 if client else 0
    k = bytes([0x80 | op])
    if n < 126:
        k += bytes([mb | n])
    elif n < 65536:
        k += bytes([mb | 126]) + n.to_bytes(2, 'big')
    else:
        k += bytes([mb | 127]) + n.to_bytes(8, 'big')
    if client:
        m = os.urandom(4)
        k += m
        daten = _ws_maske(daten, m)
    sock.sendall(k + daten)


def _ws_genau(sock, n):
    teile, rest = [], n
    while rest:
        x = sock.recv(min(rest, 1 << 20))
        if not x:
            raise WsFehler('Verbindung zu')
        teile.append(x)
        rest -= len(x)
    return b''.join(teile)


def ws_lesen(sock, client=False, grenze=MAX_WS):
    """-> (op, bytes) einer ganzen Nachricht (Fragmente zusammengesetzt); Ping wird beantwortet, Pong uebergangen; Close -> (8, Koerper).
    client=True: die Gegenseite ist ein Server (Rahmen unmaskiert), sonst muss jeder Rahmen maskiert sein. Wirft WsFehler/OSError."""
    teile, op0, summe = [], None, 0
    while True:
        b0, b1 = _ws_genau(sock, 2)
        fin, rsv, op, mask, n = b0 & 0x80, b0 & 0x70, b0 & 0x0F, b1 & 0x80, b1 & 0x7F
        if rsv:
            raise WsFehler('RSV gesetzt (Erweiterung)')
        if bool(mask) == client:
            raise WsFehler('Maskierung falsch')
        if n == 126:
            n = int.from_bytes(_ws_genau(sock, 2), 'big')
        elif n == 127:
            n = int.from_bytes(_ws_genau(sock, 8), 'big')
        if n > grenze or summe + n > grenze:
            raise WsFehler('Nachricht groesser %d B' % grenze)
        m = _ws_genau(sock, 4) if mask else None
        d = _ws_genau(sock, n)
        if m:
            d = _ws_maske(d, m)
        if op >= 8:
            if not fin or n > 125 or op not in (8, 9, 10):
                raise WsFehler('Steuerrahmen unzulaessig')
            if op == 8:
                return 8, d
            if op == 9:
                ws_senden(sock, d, 10, client)
            continue
        if op == 0:
            if op0 is None:
                raise WsFehler('Fortsetzung ohne Anfang')
        elif op in (1, 2):
            if op0 is not None:
                raise WsFehler('neue Nachricht mitten im Fragment')
            op0 = op
        else:
            raise WsFehler('Opcode unbekannt')
        teile.append(d)
        summe += n
        if fin:
            return op0, b''.join(teile)


class WsOben:
    """Client-Seite des Tors zu HA: Handschlag, Anmeldung mit dem echten Zugang, dann JSON-Nachrichten. Wirft OSError/WsFehler/ValueError."""

    def __init__(self, u, praefix, token, zeitlimit):
        port = u.port or (443 if u.scheme == 'https' else 80)
        s = socket.create_connection((u.hostname, port), timeout=zeitlimit)
        try:
            if u.scheme == 'https':
                s = ssl.create_default_context().wrap_socket(s, server_hostname=u.hostname)
            key = base64.b64encode(os.urandom(16)).decode('ascii')
            host = u.hostname + ('' if u.port is None else ':%d' % u.port)
            s.sendall(('GET %s/api/websocket HTTP/1.1\r\nHost: %s\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: %s\r\n'
                       'Sec-WebSocket-Version: 13\r\n\r\n' % (praefix, host, key)).encode('ascii'))
            kopf = b''
            while b'\r\n\r\n' not in kopf:
                x = s.recv(1)                  # byteweise bis zum Kopfende: nichts vom ersten Rahmen verschlucken
                if not x or len(kopf) > 16384:
                    raise WsFehler('Handschlag oben ohne Antwort')
                kopf += x
            zeilen = kopf.decode('latin-1').split('\r\n')
            w0 = zeilen[0].split()
            if len(w0) < 2 or w0[1] != '101':
                raise WsFehler('Handschlag oben: Status %s' % sauber(w0[1] if len(w0) > 1 else '?', 10))
            h = {z.partition(':')[0].strip().lower(): z.partition(':')[2].strip() for z in zeilen[1:] if ':' in z}
            if h.get('sec-websocket-accept') != ws_accept(key):
                raise WsFehler('Handschlag oben: Accept falsch')
            if h.get('sec-websocket-extensions'):
                raise WsFehler('Handschlag oben: Erweiterung nicht angeboten')
            self.s = s
            self.auth_required = self.lesen_roh()
            if json.loads(self.auth_required.decode('utf-8')).get('type') != 'auth_required':
                raise WsFehler('oben kein auth_required')
            self.senden({'type': 'auth', 'access_token': token})
            self.auth_ok = self.lesen_roh()
            if json.loads(self.auth_ok.decode('utf-8')).get('type') != 'auth_ok':
                raise WsFehler('Anmeldung oben abgelehnt')
        except BaseException:
            s.close()
            raise

    def senden(self, obj):
        ws_senden(self.s, json.dumps(obj).encode('utf-8'), 1, True)

    def lesen_roh(self):
        op, d = ws_lesen(self.s, client=True)
        if op == 8:
            raise WsFehler('oben geschlossen')
        if op != 1:
            raise WsFehler('oben kein Text')
        return d

    def zu(self):
        try:
            ws_senden(self.s, b'\x03\xe8', 8, True)
        except OSError:
            pass
        try:
            self.s.close()
        except OSError:
            pass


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


# ------------------------------------------------------ V3: NICHT_AUSLESBAR_V1, ZUGANG_FD_V1, EVCC_LESEN_V1
def _prctl(op, arg):
    import ctypes
    libc = ctypes.CDLL(None, use_errno=True)
    r = libc.prctl(ctypes.c_int(op), ctypes.c_ulong(arg), ctypes.c_ulong(0), ctypes.c_ulong(0), ctypes.c_ulong(0))
    return r, ctypes.get_errno()


def ist_auslesbar():
    """NICHT_AUSLESBAR_V1: -> False nur, wenn der Kernel PR_GET_DUMPABLE 0 meldet; sonst True (auch wenn nicht feststellbar)."""
    try:
        return _prctl(PR_GET_DUMPABLE, 0)[0] != 0
    except Exception:
        return True


def nicht_auslesbar():
    """NICHT_AUSLESBAR_V1: Prozess nicht auslesbar machen (/proc/<pid>/environ, mem, ptrace nur noch root mit CAP_SYS_PTRACE).
    -> None (gesetzt und nachgelesen) oder Grund (der Dienst laeuft trotzdem)."""
    if not NICHT_AUSLESBAR:
        return 'abgeschaltet (NICHT_AUSLESBAR = False)'
    try:
        r, e = _prctl(PR_SET_DUMPABLE, 0)
    except Exception as x:
        return 'prctl nicht verfuegbar (%s)' % type(x).__name__
    if r != 0:
        return 'prctl abgelehnt (errno %d)' % e
    return None if ist_auslesbar() is False else 'prctl ohne Wirkung'


def zugang_aus_fd(fd, frist=None):
    """ZUGANG_FD_V1: Zugang aus Dateideskriptor fd bis EOF lesen (hoechstens ZUGANG_FD_MAX Bytes, hoechstens frist s), fd danach immer zu.
    -> (zugang, None) oder (None, Grund ohne Inhalt)."""
    frist = ZUGANG_FD_S if frist is None else frist
    if fd < 0 or fd in (1, 2):
        return None, 'Dateideskriptor %d unzulaessig' % fd
    teile, n = [], 0
    try:
        os.fstat(fd)
    except OSError:
        return None, 'Dateideskriptor %d nicht offen' % fd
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
        return b''.join(teile).decode('ascii').strip(), None
    except UnicodeDecodeError:
        return None, 'Zugang am Dateideskriptor %d nicht ASCII' % fd


def evcc_url_pruefen(url):
    """EVCC_LESEN_V1: --evcc -> urlsplit; nur http://host[:port] (ohne Pfad ausser '/', Zugang, Query, Fragment). ValueError ohne den Wert."""
    if not isinstance(url, str) or not url or any(not (33 <= ord(c) <= 126) for c in url) or '?' in url or '#' in url:
        raise ValueError('--evcc: http://host[:port] ohne Pfad, Zugang, Query, Fragment')
    try:                                               # Nacharbeit (a): urlsplit/hostname werfen mit dem Wert im Text ('[name]') -> fester Text
        u = urllib.parse.urlsplit(url)
        host = u.hostname
    except ValueError:
        raise ValueError('--evcc: http://host[:port] ohne Pfad, Zugang, Query, Fragment')
    try:
        u.port
    except ValueError:
        raise ValueError('--evcc: Port unbrauchbar')
    if u.scheme != 'http' or not host or u.username is not None or u.password is not None or '@' in u.netloc \
            or u.path not in ('', '/') or u.query or u.fragment or u.port == 0:
        raise ValueError('--evcc: http://host[:port] ohne Pfad, Zugang, Query, Fragment')
    return u


EVCC_DATEI_MAX = 4096                  # Bytes


def evcc_aus_datei(pfad):
    """Nacharbeit (c) --evcc-datei: JSON {"url": "..."} beim Start lesen -> (url, None) oder (None, Grund ohne Wert und ohne Pfad).
    Nur eine regulaere Datei (kein Symlink), Eigentuemer = der Tor-Prozess (in der App root), Rechte genau 0600, <= 4096 B."""
    try:
        fd = os.open(pfad, os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_NONBLOCK', 0))
    except FileNotFoundError:
        return None, 'evcc-datei fehlt'
    except OSError as e:
        return None, 'evcc-datei nicht lesbar (%s)' % type(e).__name__
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            return None, 'evcc-datei keine regulaere Datei'
        if st.st_uid != os.geteuid() or stat.S_IMODE(st.st_mode) != 0o600:
            return None, 'evcc-datei: Eigentuemer muss der Tor-Prozess sein und Rechte 0600 (ist %04o)' % stat.S_IMODE(st.st_mode)
        b = os.read(fd, EVCC_DATEI_MAX + 1)
    except OSError as e:
        return None, 'evcc-datei nicht lesbar (%s)' % type(e).__name__
    finally:
        os.close(fd)
    if len(b) > EVCC_DATEI_MAX:
        return None, 'evcc-datei groesser %d B' % EVCC_DATEI_MAX
    try:
        d = json.loads(b.decode('utf-8'))
    except ValueError:
        return None, 'evcc-datei kein JSON'
    if not isinstance(d, dict) or not isinstance(d.get('url'), str):
        return None, 'evcc-datei ohne {"url": "..."}'
    try:
        evcc_url_pruefen(d['url'])
    except ValueError:
        return None, 'evcc-datei: url unbrauchbar (http://host[:port] ohne Pfad, Zugang, Query, Fragment)'
    return d['url'], None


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


class _EvccServer(_Server):
    grenze = GLEICHZEITIG_EVCC


def _hist_start(pfad):
    """/api/history/period[/<start>] -> start (aware datetime); ohne start wie HA: jetzt minus ein Tag."""
    r = pfad[len('/api/history/period'):].lstrip('/')
    t = _norm._zeit(urllib.parse.unquote(r)) if r else None
    return t if t is not None else dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=1)


class Tor:
    """Das Tor im Prozess: zwei Lauscher (Tor fest auf Loopback, Auskunft einstellbar). log: Funktion fuer eine Zeile (Vorgabe stdout)."""

    def __init__(self, ziel, token, ablage, port=8771, port_auskunft=8772, bind_auskunft='0.0.0.0', dateien=None, zeitlimit=55, log=None,
                 overlay=True, evcc=None, evcc_port=EVCC_PORT, zugang_weg=None, evcc_quelle=None, evcc_grund=None, norm_anlage=None):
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
        # OVERLAY_V1: nur eids, die dieses Tor selbst abgelegt hat; je eid Zustand (HA-Form), ausgelieferte Bytes, Zeit des letzten POST
        self.overlay_an = bool(overlay)
        self.overlay = {}
        self._ov_b = {}
        self._ov_ts = {}
        self._ov_geliefert = {}
        self.ov_zaehler = {'einzeln': 0, 'liste': 0, 'uebernommen': 0, 'nicht_uebernommen': 0, 'wiederhergestellt': 0, 'nicht_wiederhergestellt': 0}
        self.ov_letzte_abweisung = None
        self._ov_vf = {}                     # VERFALL_V1: eid -> (Satz-Teil {s, ab, zustand}, ab_ts, ausgelieferte Bytes nach Ablauf)
        self.ws = {'fassung': WS_FASSUNG, 'erlaubt': list(WS_LESEN), 'sitzungen': 0, 'befehle': 0, 'gesperrt': 0, 'fehler': 0, 'letzter': None}
        self._schreib = threading.Lock()     # ein POST nach dem anderen (last_changed haengt am vorigen Stand)
        self._port_wunsch = (port, port_auskunft, bind_auskunft)
        # EVCC_LESEN_V1: lesender evcc-Weg nur mit --evcc (und Schalter an); die URL steht nie in Auskunft oder Log
        self.evcc_geraete = None              # KEIN_AUTO_V1: Pfad der Wahl (--evcc-geraete)
        self._evcc_u = evcc_url_pruefen(evcc) if (evcc is not None and EVCC_LESEN) else None
        if not (isinstance(evcc_port, int) and 0 <= evcc_port <= 65535):
            raise ValueError('--evcc-port: 0..65535')
        self._evcc_port = evcc_port
        self.evcc_frist = EVCC_FRIST_S
        self.evcc = {'fassung': EVCC_FASSUNG, 'an': False, 'port': None, 'anfragen': 0, 'gesperrt': 0, 'fehler': 0, 'letzter': None,
                     'quelle': (evcc_quelle or 'argument') if self._evcc_u is not None else None,   # Nacharbeit (c): datei | argument
                     'grund': evcc_grund if self._evcc_u is None else None}                       # warum aus (nie die URL)
        if evcc is not None and not EVCC_LESEN:
            self.evcc['grund'] = 'abgeschaltet (EVCC_LESEN = False)'
        self.zugang_weg = zugang_weg          # ZUGANG_FD_V1: 'fd' | 'umgebung' (Dienst); None im Prozess (Selbsttest)
        self._server = []
        self._threads = []
        # NORM_TOR_V1: der Ordner mit anlage.json und katalog.json des Standorts (nur gelesen); None/Schalter aus: keine Norm-Entities
        self.norm_dir = os.path.abspath(norm_anlage) if (norm_anlage and NORM_TOR and _norm is not None) else None
        self._norm_c = {}                      # pfad -> (mtime_ns, groesse, dict)
        self._norm_basis = {}                  # (eid, datum) -> Stand um Mitternacht
        self._norm_tz = (0.0, None)            # (Zeit, tzinfo) aus /api/config, eine Stunde gemerkt
        self.norm = {'fassung': NORM_TOR_FASSUNG, 'an': self.norm_dir is not None, 'eids': [], 'einzeln': 0, 'liste': 0, 'verlauf': 0, 'fehler': 0,
                     'letzter_fehler': None if (self.norm_dir or not norm_anlage) else
                     {'zeit': jetzt_iso(), 'grund': 'basis/norm.py fehlt neben dem Lesetor' if _norm is None else 'NORM_TOR aus'}}
        self.norm_gewollt = bool(norm_anlage)
        # AUSSETZER_V1: letzter gelesener Zustand je eid und die eids, die es zuletzt nicht gab; ueberlebt den Neustart des Tors
        self._tls = threading.local()
        self._letzt, self._fehlt, self._folge, self._letzt_neu = {}, {}, [], False
        self.letzt_datei = self.ablage_dir + '_letzt.json'   # neben der Ablage, nie darin
        self.aussetzer = {'fassung': 'AUSSETZER_V1', 'an': AUSSETZER, 'gestoert': 0, 'zweite_gut': 0, 'letzter': 0, 'fehlt': 0, 'weg': 0, 'zuletzt': None}
        if AUSSETZER:
            self.letzt_laden()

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

    def ws_sperre(self, typ):
        """WS-Befehl ausserhalb der Freigabeliste: Sperre wie am Tor (gezaehlt, eine Log-Zeile), dazu ws.gesperrt."""
        with self.lock:
            self.ws['gesperrt'] += 1
        self.sperre('WS', '/api/websocket ' + sauber(typ, 80).replace('?', '_'))

    def ws_fehler(self, grund):
        with self.lock:
            self.ws['fehler'] += 1
        self.fehler('WS', '/api/websocket', grund)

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
            jetzt_iso(), 'Auskunft' if isinstance(server, _AuskunftServer) else ('evcc' if isinstance(server, _EvccServer) else 'Tor'), server.grenze, n))

    def evcc_sperre(self, methode, pfad):
        """EVCC_LESEN_V1: alles ausser GET /api/state am evcc-Port -- Sperre wie am Tor (zaehler.gesperrt, letzte_sperre), dazu evcc.gesperrt."""
        with self.lock:
            self.zaehler['gesperrt'] += 1
            self.evcc['gesperrt'] += 1
            self.letzte_sperre = {'zeit': jetzt_iso(), 'methode': sauber(methode, 20), 'pfad': ohne_query(pfad)}
        self.log('%s SPERRE %s %s (evcc)' % (jetzt_iso(), sauber(methode, 20), ohne_query(pfad)))

    def zustand(self):
        jetzt = time.time()
        with self.lock:
            eids = {}
            for e in sorted(self.overlay)[:MAX_ABLAGE_EIDS]:
                w, wb = self._wirksam(e, jetzt)
                vf = self._ov_vf.get(e)
                eids[e] = {'alter_s': max(0, int(jetzt - self._ov_ts[e])), 'md5': hashlib.md5(wb).hexdigest(), 'geliefert': self._ov_geliefert.get(e, 0),
                           'last_changed': w['last_changed'], 'last_updated': w['last_updated'], 'verfall_s': vf[0]['s'] if vf else None,
                           'verfall_ab': vf[0]['ab'] if vf else None, 'verfallen': bool(vf) and jetzt >= vf[1]}
            ov = {'an': self.overlay_an, 'fassung': OVERLAY_FASSUNG, 'verfall': VERFALL_FASSUNG, 'zaehler': dict(self.ov_zaehler),
                  'letzte_abweisung': self.ov_letzte_abweisung, 'eids': eids}
            return {'fassung': FASSUNG, 'seit': self.seit, 'ziel_host': self.ziel_host, 'zaehler': dict(self.zaehler),
                    'letzte_sperre': self.letzte_sperre, 'letzte_ablage': self.letzte_ablage, 'letzter_fehler': self.letzter_fehler,
                    'ablage': sorted(self.ablage)[:MAX_ABLAGE_EIDS], 'dateien': sorted(self.dateien), 'overlay': ov,
                    'ws': dict(self.ws, erlaubt=list(WS_LESEN)),
                    'schutz': {'dumpable': ist_auslesbar(), 'zugang_weg': self.zugang_weg},   # NICHT_AUSLESBAR_V1: jetzt nachgelesen
                    'aussetzer': dict(self.aussetzer, gemerkt=len(self._letzt)),   # AUSSETZER_V1
                    'evcc': dict(self.evcc, letzter=dict(self.evcc['letzter']) if self.evcc['letzter'] else None),
                    **({'norm': dict(self.norm, eids=list(self.norm['eids']))} if self.norm_gewollt else {})}   # NORM_TOR_V1: nur mit --norm-anlage

    # -------------------------------------------------- Norm-Entities (NORM_TOR_V1)
    def _norm_json(self, name):
        p = os.path.join(self.norm_dir, name)
        st = os.stat(p)
        c = self._norm_c.get(p)
        if c and c[0] == st.st_mtime_ns and c[1] == st.st_size:
            return c[2]
        with open(p, encoding='utf-8') as f:
            d = json.load(f)
        self._norm_c[p] = (st.st_mtime_ns, st.st_size, d)
        return d

    def norm_spec(self):
        """-> {norm_eid: (schluessel, form, eintrag)} des Standorts; {} ohne --norm-anlage, ohne Normierung oder wenn die Dateien nicht lesbar sind
        (dann fehlen die Norm-Entities: der Leser sieht 404 bzw. keinen Eintrag -- fail-safe, Grund in der Auskunft)."""
        if not self.norm_dir:
            return {}
        try:
            sp = _norm.spec_aus(self._norm_json('anlage.json'), self._norm_json('katalog.json'))
        except Exception as e:
            self.norm_fehler('Standort nicht lesbar (%s)' % type(e).__name__)
            return {}
        with self.lock:
            self.norm['eids'] = sorted(sp)
        return sp

    def norm_fehler(self, grund):
        with self.lock:
            self.norm['fehler'] += 1
            self.norm['letzter_fehler'] = {'zeit': jetzt_iso(), 'grund': sauber(grund, 160)}

    def _norm_json_holen(self, pfad, query=''):
        """GET an HA -> JSON oder None (kein 200, kaputt). Wirft wie weiter()."""
        st, _ct, b = self.weiter('GET', pfad, query, None)
        if st != 200:
            return None
        try:
            return json.loads(b.decode('utf-8'))
        except (ValueError, UnicodeError):
            return None

    def norm_tz(self):
        t, tz = self._norm_tz
        if time.time() - t < (3600 if tz is not None else 60):   # Zweitpruefer: eine unbekannte Zone nur kurz merken
            return tz
        tz = None
        try:
            import zoneinfo
            c = self._norm_json_holen('/api/config')
            tz = zoneinfo.ZoneInfo(c['time_zone']) if isinstance(c, dict) and c.get('time_zone') else None
        except Exception:
            tz = None
        self._norm_tz = (time.time(), tz)
        return tz

    def norm_zeit(self, sp):
        """-> {basis, jetzt, tz} fuer norm.zustaende_dazu; basis (Stand um Mitternacht) je Tag gemerkt, nur fuer zaehler tag."""
        jetzt = dt.datetime.now(dt.timezone.utc)
        tz = self.norm_tz()
        zq = _norm.zaehler_quellen(sp)
        basis = None
        if zq and tz is not None:   # ohne Zeitzone keine Mitternacht: zaehler tag bleibt unavailable (Grund 'Stand um Mitternacht unbekannt')
            m = _norm.mitternacht(jetzt, tz)
            tag = m.date().isoformat()
            fehlt = [q for q in zq if (q, tag) not in self._norm_basis]
            if fehlt:
                q_ = 'filter_entity_id=%s&end_time=%s&minimal_response&no_attributes' % (','.join(fehlt), urllib.parse.quote((m + dt.timedelta(seconds=1)).isoformat()))
                a = self._norm_json_holen('/api/history/period/' + urllib.parse.quote(m.isoformat()), q_)
                for e, v in _norm.basis_aus_verlauf(a).items():
                    self._norm_basis[(e, tag)] = v
                for k in [k for k in self._norm_basis if k[1] != tag]:
                    del self._norm_basis[k]
            basis = {q: self._norm_basis.get((q, tag)) for q in zq}
        return {'basis': basis, 'jetzt': jetzt, 'tz': tz}

    def norm_einzeln(self, eid, sp):
        """GET /api/states/<norm-eid> -> Bytes des Zustands (aus den Quellen, je eine Anfrage an HA). Wirft wie weiter()."""
        k, f, e = sp[eid]
        Z = {}
        for q in _norm.quellen(f):
            o = self.overlay_holen(q)   # NORM_OVERLAY_V1 (22.12.2026): eine Quelle der App (sensor.es_boersenpreis) steht nur im Overlay, nie in HA -- wie im Listen-GET
            z = json.loads(o.decode('utf-8')) if o is not None else self._norm_json_holen('/api/states/' + q)
            if isinstance(z, dict):
                Z[q] = z
        z = _norm.zustaende_dazu(Z, {eid: sp[eid]}, **self.norm_zeit({eid: sp[eid]}))[eid]
        with self.lock:
            self.norm['einzeln'] += 1
        return json.dumps(z, ensure_ascii=False, separators=(',', ':')).encode('utf-8')

    def norm_liste(self, b, sp):
        """Listen-Antwort (bytes, schon mit Overlay) -> bytes mit den Norm-Entities hinten angehaengt (nur die, die die Liste nicht traegt);
        alle anderen Bytes unveraendert. ValueError, wenn die Liste nicht zu lesen ist."""
        L = json.loads(b.decode('utf-8'))
        if not isinstance(L, list):
            raise ValueError('keine Liste')
        Z = {x['entity_id']: x for x in L if isinstance(x, dict) and isinstance(x.get('entity_id'), str)}
        neu = _norm.zustaende_dazu(Z, {e: v for e, v in sp.items() if e not in Z}, **self.norm_zeit(sp))
        if not neu:
            return b
        s = b.decode('utf-8').rstrip(' \t\r\n')
        if not s.endswith(']'):
            raise ValueError('Liste kaputt')
        teil = ','.join(json.dumps(neu[e], ensure_ascii=False, separators=(',', ':')) for e in sorted(neu))
        with self.lock:
            self.norm['liste'] += 1
        return (s[:-1] + (',' if Z or L else '') + teil + ']').encode('utf-8')

    def norm_verlauf(self, pfad, query, sp):
        """GET /api/history/period... mit Norm-Entities in filter_entity_id -> (status, bytes): HA mit den Quellen gefragt, die Reihen der
        Norm-Entities daraus gebildet; None, wenn keine Norm-Entity gefragt ist. Wirft wie weiter()."""
        teile = query.split('&') if query else []
        idx = [i for i, t in enumerate(teile) if t.startswith('filter_entity_id=')]
        if len(idx) != 1:
            return None
        eids = [x for x in urllib.parse.unquote(teile[idx[0]][len('filter_entity_id='):]).split(',') if x]
        if not any(e in sp for e in eids):
            return None
        neu, gefragt = _norm.verlauf_eids(eids, sp)
        teile[idx[0]] = 'filter_entity_id=' + ','.join(neu)
        st, _ct, b = self.weiter('GET', pfad, '&'.join(teile), None)
        if st != 200:
            return st, b
        a = json.loads(b.decode('utf-8'))
        ein = {}
        for e in gefragt:
            for q in _norm.quellen(sp[e][1]):
                if q not in ein:
                    z = self._norm_json_holen('/api/states/' + q)
                    ein[q] = ((z.get('attributes') or {}).get('unit_of_measurement')) if isinstance(z, dict) and isinstance(z.get('attributes'), dict) else None
        flags = {t.split('=', 1)[0] for t in teile}
        tz = self.norm_tz()
        ab = None
        tag_ = [e for e in gefragt if (sp[e][1] or {}).get('zaehler') == 'tag'] if isinstance(gefragt, list) else []
        if tag_ and tz is not None:   # Zweitpruefer: zaehler tag braucht die Quellen ab Mitternacht des ersten Tags -- eigene Anfrage, die anderen Reihen bleiben wie gefragt
            ab = _hist_start(pfad)
            ende = next((urllib.parse.unquote(t[len('end_time='):]) for t in teile if t.startswith('end_time=')), None)
            ende = _norm._zeit(ende) if ende else ab + dt.timedelta(days=1)   # HA: ohne end_time ein Tag ab start
            qs_ = []
            for e in tag_:
                for q in _norm.quellen(sp[e][1]):
                    if q not in qs_:
                        qs_.append(q)
            m = _norm.mitternacht(ab, tz)
            t2 = ['filter_entity_id=' + ','.join(qs_), 'end_time=' + urllib.parse.quote(ende.isoformat())] + [t for t in teile if t.split('=', 1)[0] in ('minimal_response', 'no_attributes')]
            st2, _ct2, b2 = self.weiter('GET', '/api/history/period/' + urllib.parse.quote(m.isoformat()), '&'.join(t2), None)
            if st2 != 200:
                return st2, b2
            a = (a if isinstance(a, list) else []) + json.loads(b2.decode('utf-8'))   # spaeter gewinnt: die Quellen ab Mitternacht
        qa_, voll = _norm.attribut_quellen(gefragt, sp), None
        if qa_:   # ATTRIBUT_V1: die Temperatur steht in den Attributen jedes Punkts -- eigene Anfrage ohne die Sparschalter, die anderen Reihen bleiben wie gefragt
            t3 = ['filter_entity_id=' + ','.join(qa_)] + [t for i, t in enumerate(teile) if i != idx[0] and t.split('=', 1)[0] not in ('minimal_response', 'no_attributes')]
            st3, _ct3, b3 = self.weiter('GET', pfad, '&'.join(t3), None)
            if st3 != 200:
                return st3, b3
            voll = json.loads(b3.decode('utf-8'))
        V = _norm.verlauf_bilden(a, eids, sp, ein, 'minimal_response' in flags, 'no_attributes' in flags, tz, ab, voll)
        with self.lock:
            self.norm['verlauf'] += 1
        return 200, json.dumps(V, ensure_ascii=False, separators=(',', ':')).encode('utf-8')

    def _wirksam(self, eid, jetzt):
        """(unter self.lock) -> (Zustand, Bytes), die jetzt gelten: nach Ablauf des Verfalls die Form von HA fuer einen abgelaufenen Sensor."""
        vf = self._ov_vf.get(eid)
        if vf is not None and jetzt >= vf[1]:
            return vf[0]['zustand'], vf[2]
        return self.overlay[eid], self._ov_b[eid]

    # -------------------------------------------------- Overlay (OVERLAY_V1)
    def overlay_nicht(self, eid, grund):
        """Ein POST kommt nicht ins Overlay: gezaehlt, Grund in der Auskunft, eine Log-Zeile (ohne Inhalt). Bei --kein-overlay: nichts."""
        if not self.overlay_an:
            return
        with self.lock:
            self.ov_zaehler['nicht_uebernommen'] += 1
            self.ov_letzte_abweisung = {'zeit': jetzt_iso(), 'eid': sauber(eid, MAX_EID), 'grund': sauber(grund, 160)}
        self.log('%s OVERLAY NICHT %s: %s' % (jetzt_iso(), sauber(eid, MAX_EID), sauber(grund, 160)))

    def overlay_holen(self, eid):
        """-> ausgelieferte Bytes des Overlay-Zustands der eid (und gezaehlt) oder None (die eid hat kein Overlay / Overlay aus)."""
        if not self.overlay_an:
            return None
        with self.lock:
            b = self._wirksam(eid, time.time())[1] if eid in self.overlay else None
            if b is not None:
                self.ov_zaehler['einzeln'] += 1
                self._ov_geliefert[eid] = self._ov_geliefert.get(eid, 0) + 1
            return b

    def liste_mischen(self, b):
        """Listen-Antwort von HA (bytes) -> bytes mit Overlay: Eintraege der Overlay-eids ersetzt, fehlende hinten angehaengt (nach eid),
        alle anderen Eintraege byte-gleich. Ohne Overlay-eids: b unveraendert. Wirft ValueError, wenn die Liste nicht zu lesen ist."""
        jetzt = time.time()
        with self.lock:
            ov = {e: self._wirksam(e, jetzt)[1] for e in self.overlay}
        if not self.overlay_an or not ov:
            return b, 0
        s = b.decode('utf-8')                          # strikt: kein UTF-8 -> ValueError
        dec = json.JSONDecoder()
        ws = ' \t\r\n'

        def weiter_ws(i):
            while i < len(s) and s[i] in ws:
                i += 1
            return i
        i = weiter_ws(0)
        if i >= len(s) or s[i] != '[':
            raise ValueError('keine Liste')
        i = weiter_ws(i + 1)
        eintraege = []                                 # (anfang, ende, eid) je Eintrag im Text
        if i < len(s) and s[i] == ']':
            zu = i
        else:
            while True:
                obj, j = dec.raw_decode(s, i)          # wirft JSONDecodeError (ValueError)
                if not isinstance(obj, dict) or not isinstance(obj.get('entity_id'), str):
                    raise ValueError('Eintrag ohne entity_id')
                eintraege.append((i, j, obj['entity_id']))
                i = weiter_ws(j)
                if i < len(s) and s[i] == ',':
                    i = weiter_ws(i + 1)
                    continue
                if i < len(s) and s[i] == ']':
                    zu = i
                    break
                raise ValueError('Liste kaputt')
        if s[zu + 1:].strip(ws):
            raise ValueError('Daten nach der Liste')
        teile, pos, gesehen = [], 0, set()
        for a, e_, e in eintraege:
            if e in ov:
                teile += [s[pos:a], ov[e].decode('utf-8')]
                pos = e_
                gesehen.add(e)
        teile.append(s[pos:zu])
        neu = [ov[e].decode('utf-8') for e in sorted(ov) if e not in gesehen]
        if neu:
            teile.append((',' if eintraege else '') + ','.join(neu))
        teile.append(s[zu:])
        return ''.join(teile).encode('utf-8'), len(gesehen) + len(neu)

    def wiederherstellen(self):
        """Beim Start (nur mit Overlay): Ablage-Saetze <eid>.json mit gueltigem Overlay-Teil zurueck in Ablage und Overlay (Grenzen wie POST)."""
        if not self.overlay_an:
            return
        try:
            namen = sorted(os.listdir(self.ablage_dir))
        except OSError:
            namen = []
        for f in namen:
            if not f.endswith('.json'):
                continue
            eid = f[:-5]
            try:
                if not (0 < len(eid) <= MAX_EID and RE_EID.match(eid)):
                    raise ValueError('Name')
                p = os.path.join(self.ablage_dir, f)
                st0 = os.lstat(p)                      # Nacharbeit: vor dem Oeffnen -- eine FIFO o. ae. liesse den Start sonst ewig haengen
                if not stat.S_ISREG(st0.st_mode):
                    raise _Laut('keine regulaere Datei (Typ %o)' % stat.S_IFMT(st0.st_mode))
                fd = os.open(p, os.O_RDONLY | getattr(os, 'O_NONBLOCK', 0) | getattr(os, 'O_NOFOLLOW', 0))
                with os.fdopen(fd, 'rb') as h:
                    st = os.fstat(h.fileno())
                    if not stat.S_ISREG(st.st_mode) or (st.st_dev, st.st_ino) != (st0.st_dev, st0.st_ino):
                        raise _Laut('keine regulaere Datei (beim Oeffnen getauscht)')
                    if st.st_size > 2 * MAX_ABLAGE + 65536:
                        raise ValueError('keine Datei oder zu gross')
                    roh = h.read(2 * MAX_ABLAGE + 65537)
                if self.spiegelt(roh):
                    raise _Laut('Inhalt unzulaessig')
                rec = json.loads(roh.decode('ascii'))
                if traegt(rec, self._tok):             # Nacharbeit: der Zugang auch als \uXXXX-Escape (nach dem Dekodieren, verschachtelt)
                    raise _Laut('Inhalt unzulaessig (nach dem Dekodieren)')
                if not isinstance(rec, dict) or rec.get('eid') != eid or 'overlay' not in rec:
                    raise ValueError('kein Satz mit Overlay')
                ov, b, ts = overlay_satz_pruefen(eid, rec['overlay'])
                vf = verfall_satz_pruefen(eid, rec['verfall']) if 'verfall' in rec else None
                groesse = len(json.dumps({'state': rec.get('state'), 'attributes': rec.get('attributes')}).encode('utf-8'))
                with self.lock:
                    if len(self.ablage) >= self.max_eids or sum(self._ablage_b.values()) + groesse > self.max_summe:
                        raise ValueError('Ablage voll')
                    self.ablage[eid] = rec
                    self._ablage_b[eid] = groesse
                    self.overlay[eid], self._ov_b[eid], self._ov_ts[eid] = ov, b, ts
                    if vf is not None:
                        self._ov_vf[eid] = vf
                    self.ov_zaehler['wiederhergestellt'] += 1
            except Exception as e:
                with self.lock:
                    self.ov_zaehler['nicht_wiederhergestellt'] += 1
                self.log('%s OVERLAY NICHT WIEDERHERGESTELLT %s: %s' % (jetzt_iso(), sauber(f, 120), sauber(str(e) if isinstance(e, ValueError) else type(e).__name__, 80)))
                if isinstance(e, _Laut):
                    self.fehler('START', '/ablage/' + sauber(f, 120), 'Ablage-Satz verworfen: %s' % e)

    def spiegelt(self, *teile):
        """Enthaelt etwas, das nach unten ginge, den echten Zugang (auch ohne 'Bearer ')?"""
        return any(self._tokb in (t if isinstance(t, bytes) else str(t).encode('latin-1', 'replace')) for t in teile)

    # -------------------------------------------------- HA
    def weiter(self, methode, pfad, query, body):
        """-> (status, content_type geprueft, body) von HA. Nur feste Koepfe nach oben, nie ein Kopf des Skripts.
        Wirft socket.timeout, OSError, HTTPException (auch: abgeschnitten, zu gross, komprimiert, Zugang gespiegelt -> Spiegel)."""
        u = self._u
        ende = getattr(self._tls, 'ende', None)            # AUSSETZER_V1: nur waehrend fest() gesetzt
        zeit = self.zeitlimit if ende is None else min(self.zeitlimit, max(1.0, ende - time.monotonic()))
        self._tls.aus = True                               # bis die Antwort ganz da ist
        if u.scheme == 'https':
            c = http.client.HTTPSConnection(u.hostname, u.port or 443, timeout=zeit, context=ssl.create_default_context())
        else:
            c = http.client.HTTPConnection(u.hostname, u.port or 80, timeout=zeit)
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
            if r.status >= 500:                            # AUSSETZER_V1: je Anfrage eines Skripts ein Merker (eine Norm-Entity fragt mehrere Quellen)
                self._tls.gestoert = True
            self._tls.aus = False
            return r.status, (ct if RE_CTYPE.match(ct) else 'application/octet-stream'), b
        finally:
            if self._tls.aus:
                self._tls.gestoert = True
            c.close()

    # -------------------------------------------------- AUSSETZER_V1: zweite Frage und letzter Zustand
    def letzt_kopf(self, kopf):
        """-> so viele Sekunden darf der letzte Zustand alt sein (0: nur die zweite Frage); None: ohne Kopf, unbrauchbar oder abgeschaltet -- wie LESETOR_V3"""
        k = kopf.get_all(LETZT_KOPF) or []
        if not AUSSETZER or len(k) != 1 or not re.match(r'^[0-9]{1,5}$', k[0].strip(), re.A):
            return None
        return min(int(k[0].strip()), LETZT_MAX_S)

    def fest(self, hole, eid, pfad, sek):
        """hole() -> Antwort des Handlers. Aussetzer (HA antwortet nicht oder mit 5xx, auch bei einer Quelle einer Norm-Entity): einmal nachfragen, dann der letzte
        gelesene Zustand dieser eid, hoechstens sek alt, mit seinen eigenen Zeiten und dem Kopf X-Lesetor-Alter-S; gab es die eid zuletzt nicht (404): wieder 404.
        Sonst der Fehler. AUS_WEG verschiedene Fragen in Folge ohne Antwort: HA ist weg -- der Fehler mit dem Kopf X-Lesetor-Weg, keine zweite Frage, nie der letzte
        Zustand (aus lauter alten Werten wird kein Plan). Nur Zustaende zaehlen dafuer: ein Verlauf oder die Liste kann scheitern, waehrend HA sonst antwortet (Datenbank
        kaputt); sie bekommen nur die zweite Frage. Was die App selbst abgelegt hat, wird nie gemerkt: raeumt sie die Ablage, ist es weg. -> (Antwort, Koepfe)."""
        for versuch in (0, 1):
            t0 = time.monotonic()
            self._tls.gestoert = False
            self._tls.ende = t0 + AUSSETZER_FRIST_S if eid is not None else None
            try:
                r = hole()
            finally:
                self._tls.ende = None
            aus = self._tls.gestoert
            if not aus:
                break
            with self.lock:
                self.aussetzer['gestoert'] += 1
                weg = len(self._folge) >= AUS_WEG
            if versuch or weg or time.monotonic() - t0 > AUSSETZER_SCHNELL_S:
                break
            time.sleep(AUSSETZER_PAUSE_S)
        jetzt = time.time()
        with self.lock:
            if not aus:
                self._folge = []
                if versuch:
                    self.aussetzer['zweite_gut'] += 1
            elif eid is not None:
                if eid not in self._folge:
                    self._folge = (self._folge + [eid])[-AUS_WEG:]
                if len(self._folge) >= AUS_WEG:
                    self.aussetzer['weg'] += 1
                    return r, {WEG_KOPF: '1'}
            if eid is None:
                return r, None
            z = self._letzt.get(eid)
            alter = jetzt - z['um'] if z else None
            if eid in self.overlay:
                self._letzt_neu = self._letzt.pop(eid, None) is not None or self._letzt_neu
                return r, None
            if not aus and r[0] == 200:
                if sek > 0 and len(r[1]) <= LETZT_MAX_B and not (alter is not None and 0 <= alter <= sek and RE_TOT.search(r[1])):   # 'unavailable' verdraengt keinen guten Zustand
                    self._letzt[eid] = {'um': jetzt, 'b': r[1]}
                    self._letzt_neu = True
                self._fehlt.pop(eid, None)
            elif z is not None and 0 <= alter <= (sek if aus else min(sek, LETZT_404_S)):   # 404 auf etwas, das eben noch da war: HA startet neu
                self.aussetzer['letzter'] += 1
                self.aussetzer['zuletzt'] = {'zeit': jetzt_iso(), 'eid': eid, 'alter_s': int(alter)}
                return (200, z['b'], 'application/json'), {ALTER_KOPF: str(int(alter))}
            elif aus and eid in self._fehlt:
                self.aussetzer['fehlt'] += 1
                return (404, {'message': 'Entity not found.'}), None
            elif not aus and r[0] == 404:
                self._fehlt[eid] = jetzt
                self._letzt.pop(eid, None)
                self._letzt_neu = True
        return r, None

    def letzt_laden(self):
        """letzt.json neben der Ablage -- unlesbar oder falsche Form: leer (dann gibt es nur die zweite Frage)"""
        try:
            fd = os.open(self.letzt_datei, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
            with os.fdopen(fd, 'rb') as f:
                if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
                    return
                d = json.loads(f.read(MAX_ANTWORT).decode('utf-8'))
            jetzt = time.time()
            for e, z in d['letzt'].items():
                b = z['b'].encode('utf-8')
                if RE_EID.match(e) and 0 <= jetzt - float(z['um']) <= LETZT_MAX_S and json.loads(z['b'])['entity_id'] == e and not self.spiegelt(b) and not traegt(json.loads(z['b']), self._tok):
                    self._letzt[e] = {'um': float(z['um']), 'b': b}
            self._fehlt = {e: float(u) for e, u in d['fehlt'].items() if RE_EID.match(e) and e not in self._letzt}
        except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError):
            pass

    def letzt_schreiben(self):
        """hoechstens alle LETZT_SCHREIB_S (Faden) und beim Ende; atomar, 0600. Wirft nie."""
        with self.lock:
            if not self._letzt_neu:
                return
            jetzt = time.time()
            self._letzt = {e: z for e, z in sorted(self._letzt.items(), key=lambda x: -x[1]['um'])[:LETZT_MAX_EIDS] if jetzt - z['um'] <= LETZT_MAX_S}
            self._fehlt = dict(sorted(self._fehlt.items(), key=lambda x: -x[1])[:LETZT_MAX_EIDS])
            d = {'fassung': 'AUSSETZER_V1', 'letzt': {e: {'um': z['um'], 'b': z['b'].decode('utf-8', 'replace')} for e, z in self._letzt.items()}, 'fehlt': dict(self._fehlt)}
            self._letzt_neu = False
        try:
            tmp = self.letzt_datei + '.neu'
            fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o600)
            with os.fdopen(fd, 'w', encoding='utf-8') as f:
                json.dump(d, f)
            os.replace(tmp, self.letzt_datei)
        except OSError as e:
            self.fehler('-', 'letzt.json', 'nicht geschrieben: %s' % type(e).__name__)

    # -------------------------------------------------- Ablage
    def ablegen(self, eid, daten, groesse, von, verfall=None):
        """-> (code, rec|text). Grenzen: MAX_ABLAGE_EIDS verschiedene eids, MAX_ABLAGE_SUMME Bytes (je eid der letzte Stand).
        Erst die Datei (atomar), dann der Speicher; scheitert die Datei: 500, keine Reste.
        OVERLAY_V1 (nur mit Overlay): der Satz traegt zusaetzlich 'overlay' = Zustand wie HA (neu, oder bei ungueltigem Koerper der bisherige).
        VERFALL_V1: verfall = Wert des Kopfes X-Lesetor-Verfall-S oder None; Satz-Teil 'verfall' {s, ab, zustand} (bei ungueltig: der bisherige)."""
        with self._schreib:
            return self._ablegen(eid, daten, groesse, von, verfall)

    def _ablegen(self, eid, daten, groesse, von, verfall=None):
        rec = {'eid': eid, 'state': daten.get('state'), 'attributes': daten.get('attributes') or {}, 'zeit': jetzt_iso()}
        if von:
            rec['von'] = von
        ov = ovb = grund = vf = None
        if self.overlay_an:
            ts = time.time()
            with self.lock:
                alt = self.overlay.get(eid)
                alt_vf = self._ov_vf.get(eid)
                alt_w = self._wirksam(eid, ts)[0] if alt is not None else None
            try:
                sek = None
                if verfall is not None:
                    if not RE_VERFALL.match(verfall.strip()):
                        raise ValueError('Kopf %s unbrauchbar' % VERFALL_KOPF)
                    sek = int(verfall.strip()) or None          # 0 = kein Verfall (wie HA expire_after 0)
                ov, ovb = overlay_bilden(eid, daten, alt_w, ts)   # gegen den jetzt geltenden Zustand (nach Ablauf: unavailable)
                rec['overlay'] = ov
                if sek:
                    vf = verfall_bilden(eid, ov, sek, ts)
                    rec['verfall'] = vf[0]
            except ValueError as e:
                ov = ovb = vf = None
                grund = str(e)
                if alt is not None:
                    rec['overlay'] = alt
                    if alt_vf is not None:
                        rec['verfall'] = alt_vf[0]
        with self.lock:
            neu = eid not in self.ablage
            summe = sum(self._ablage_b.values()) - self._ablage_b.get(eid, 0) + groesse
            if (neu and len(self.ablage) >= self.max_eids) or summe > self.max_summe:
                voll = True
            else:
                voll = False
        if voll:
            self.fehler('POST', '/api/states/' + eid, 'Ablage voll')
            self.overlay_nicht(eid, 'Ablage voll')
            return 507, ABLAGE_VOLL_TEXT
        pf = os.path.join(self.ablage_dir, eid + '.json')
        tmp = os.path.join(self.ablage_dir, '.%s.%d.neu' % (eid, threading.get_ident()))
        try:
            with open(tmp, 'w', encoding='ascii') as f:
                json.dump(rec, f, ensure_ascii=True, sort_keys=not self.overlay_an)   # mit Overlay: Reihenfolge der Attribute bleibt (Bytes wie HA)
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
            self.overlay_nicht(eid, 'Ablage-Datei nicht schreibbar')
            return 500, 'Lesetor: Ablage nicht schreibbar'
        with self.lock:
            self.ablage[eid] = rec
            self._ablage_b[eid] = groesse
            self.zaehler['abgelegt'] += 1
            self.letzte_ablage = {'zeit': rec['zeit'], 'eid': eid}
            if ov is not None:
                self.overlay[eid], self._ov_b[eid], self._ov_ts[eid] = ov, ovb, ts
                if vf is not None:
                    self._ov_vf[eid] = vf
                else:
                    self._ov_vf.pop(eid, None)
                self.ov_zaehler['uebernommen'] += 1
        if grund is not None:
            self.overlay_nicht(eid, grund)
        return 200, rec

    # -------------------------------------------------- evcc (EVCC_LESEN_V1)
    def evcc_holen(self):
        """GET <evcc>/api/state -> (status, bytes, None) oder (None, None, Grund). Nur feste Koepfe, nie ein Kopf, Koerper oder Query des
        Skripts; Frist evcc_frist gesamt; hoechstens MAX_EVCC Bytes; abgeschnitten, komprimiert oder mit dem Zugang -> Grund. Gezaehlt."""
        u, t0 = self._evcc_u, time.monotonic()
        st = b = grund = None
        c = http.client.HTTPConnection(u.hostname, u.port or 80, timeout=self.evcc_frist)
        abgelaufen, waechter = threading.Event(), None

        def ab():                                      # Nacharbeit (b): Gesamtfrist auch fuer Kopf und tropfende Antworten
            abgelaufen.set()
            try:
                c.sock.shutdown(socket.SHUT_RDWR)
            except Exception:
                pass
        try:
            c.connect()                                # Verbinden hoechstens evcc_frist
            rest = self.evcc_frist - (time.monotonic() - t0)
            if rest <= 0:
                raise socket.timeout('Frist')
            waechter = threading.Timer(rest, ab)
            waechter.daemon = True
            waechter.start()
            c.request('GET', EVCC_PFAD, headers={'Accept': 'application/json', 'Accept-Encoding': 'identity', 'Connection': 'close'})
            r = c.getresponse()
            cl = r.getheader('Content-Length')
            if cl is not None and (not RE_ZAHL.match(cl.strip()) or int(cl.strip()) > MAX_EVCC):
                raise http.client.HTTPException('Content-Length unbrauchbar oder groesser %d B' % MAX_EVCC)
            teile, n = [], 0
            while True:
                if time.monotonic() - t0 > self.evcc_frist:
                    raise socket.timeout('Frist')
                x = r.read1(65536)
                if not x:
                    break
                n += len(x)
                if n > MAX_EVCC:
                    raise http.client.HTTPException('Antwort groesser %d B' % MAX_EVCC)
                teile.append(x)
            b = b''.join(teile)
            if cl is not None and len(b) != int(cl.strip()):
                raise http.client.HTTPException('Antwort abgeschnitten (%d von %s B)' % (len(b), cl.strip()))
            if r.chunked and r.chunk_left is not None:
                raise http.client.HTTPException('Antwort abgeschnitten (chunked ohne Ende)')
            if (r.getheader('Content-Encoding') or 'identity').strip().lower() != 'identity':
                raise http.client.HTTPException('Antwort komprimiert')
            if self.spiegelt(b, *(v for _k, v in r.getheaders())):
                raise http.client.HTTPException('Antwort verworfen (Inhalt unzulaessig)')
            st = r.status
        except (socket.timeout, TimeoutError):
            grund = 'Zeitablauf %g s' % self.evcc_frist
        except http.client.HTTPException as e:
            grund = sauber(str(e), 120) if str(e) and type(e) is http.client.HTTPException else 'Antwort unbrauchbar: %s' % type(e).__name__
        except OSError as e:
            grund = 'nicht erreichbar: %s' % type(e).__name__
        finally:
            if waechter is not None:
                waechter.cancel()
            c.close()
        if abgelaufen.is_set() or (grund is None and time.monotonic() - t0 > self.evcc_frist):
            grund, st, b = 'Zeitablauf %g s' % self.evcc_frist, None, None
        ms = int((time.monotonic() - t0) * 1000)
        with self.lock:
            self.evcc['anfragen'] += 1
            self.evcc['letzter'] = {'zeit': jetzt_iso(), 'status': 502 if grund else st, 'ms': ms, 'grund': grund}
            if grund:
                self.evcc['fehler'] += 1
        if grund:
            self.log('%s FEHLER EVCC GET %s %s' % (jetzt_iso(), EVCC_PFAD, grund))
            return None, None, grund
        return st, b, None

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
        self.wiederherstellen()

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
        if self._evcc_u is not None:                       # EVCC_LESEN_V1: ohne --evcc kein Port
            class E(_EvccHandler):
                pass
            E.tor, E.auskunft_nur, E.timeout = tor, True, VERBINDUNG_AUSKUNFT_S
            try:
                s3 = _EvccServer((TOR_HOST, self._evcc_port), E)
            except Exception:
                s1.server_close()
                s2.server_close()
                raise
            s3.bei_abweisung = self.abweisung
            self._server.append(s3)
            self.evcc['an'], self.evcc['port'] = True, s3.server_address[1]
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
        if upg and not self.auskunft_nur and m == 'GET' and roh == '/api/websocket' and self.headers.get('Transfer-Encoding') is None:
            return self._ws()                          # WS_LESEN_V1: nur dieser eine Pfad, nur am Tor-Port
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
                tor.overlay_nicht(eid, f[1])
                return self._antwort(f[0], {'message': f[1]})
            try:   # Nacharbeit: mit Overlay wie HA (orjson) ohne NaN/Infinity/Ueberlauf; --kein-overlay = V1 (json.loads)
                d = json_endlich(b.decode('utf-8')) if tor.overlay_an else json.loads(b.decode('utf-8'))
                if not isinstance(d, dict) or d.get('state') is None or not isinstance(d.get('attributes', {}), (dict, type(None))):
                    raise ValueError('kein {state, attributes}')
            except Exception as e:
                tor.fehler(m, pfad, 'JSON: %s' % type(e).__name__)
                tor.overlay_nicht(eid, 'kein gueltiger Zustand (JSON: %s)' % ('NaN/Infinity oder Zahl ausserhalb float' if isinstance(e, NichtEndlich)
                                                                               else type(e).__name__))
                return self._antwort(400, {'message': 'Invalid JSON specified.'})
            vk = self.headers.get_all(VERFALL_KOPF) or []
            if tor.overlay_an and vk and (len(vk) != 1 or not RE_VERFALL.match(vk[0].strip())):   # Nacharbeit: nie still 200 mit altem Overlay
                g_ = 'Kopf %s unbrauchbar (genau einmal, ganze Sekunden 0..9999999)' % VERFALL_KOPF
                tor.fehler(m, pfad, g_)
                tor.overlay_nicht(eid, g_)
                return self._antwort(400, {'message': 'Lesetor: ' + g_})
            code, rec = tor.ablegen(eid, d, len(b), von_ermitteln(self.client_address, self.server.server_address), self.headers.get(VERFALL_KOPF))
            if code != 200:
                return self._antwort(code, {'message': rec})
            return self._antwort(200, {'entity_id': eid, 'state': str(rec['state']), 'attributes': rec['attributes'],
                                       'last_changed': rec['zeit'], 'last_updated': rec['zeit'], 'context': {'id': 'lesetor'}})
        body = None
        if m == 'POST':
            body, f = self._koerper(MAX_TEMPLATE)
            if f:
                tor.fehler(m, pfad, f[1])
                return self._antwort(f[0], {'message': f[1]})
        sek = tor.letzt_kopf(self.headers) if m == 'GET' else None   # AUSSETZER_V1: nur wer den Kopf schickt (die Planer), bekommt die zweite Frage und den letzten Zustand
        if sek is not None:
            r_, extra = tor.fest(lambda: self._lesen(m, pfad, query, eid, None), eid, pfad, sek)
            return self._antwort(*r_, extra=extra)
        return self._antwort(*self._lesen(m, pfad, query, eid, body))

    def _lesen(self, m, pfad, query, eid, body):
        """der lesende Weg -> (Status, Koerper[, Content-Type]); AUSSETZER_V1 ruft ihn bei einem Aussetzer ein zweites Mal"""
        tor = self.tor
        # lesen -- OVERLAY_V1: GET /api/states/<eid> einer eid, die dieses Tor abgelegt hat: der abgelegte Zustand, nichts an HA
        if m == 'GET' and eid is not None:
            ob = tor.overlay_holen(eid)
            if ob is not None:
                if tor.spiegelt(ob):
                    tor.fehler(m, pfad, 'Overlay verworfen (Inhalt unzulaessig)')
                    return (502, {'message': SPIEGEL_TEXT})
                return (200, ob, 'application/json')
        sp = tor.norm_spec() if (tor.norm_dir and m == 'GET') else {}   # NORM_TOR_V1
        if sp and (eid in sp or pfad.startswith('/api/history/period')):
            try:
                if eid in sp:
                    r_ = (200, tor.norm_einzeln(eid, sp))
                else:
                    r_ = tor.norm_verlauf(pfad, query, sp)
            except _Spiegel:
                tor.fehler(m, pfad, 'Antwort verworfen (Inhalt unzulaessig)')
                return (502, {'message': SPIEGEL_TEXT})
            except (socket.timeout, TimeoutError):
                tor.fehler(m, pfad, 'Zeitablauf %s s' % tor.zeitlimit)
                return (504, {'message': 'Lesetor: Home Assistant antwortet nicht (Zeitablauf)'})
            except (OSError, http.client.HTTPException, ValueError, UnicodeError, AttributeError, TypeError, KeyError) as e:
                tor.norm_fehler('Norm-Entity nicht gebildet: %s' % type(e).__name__)
                return (502, {'message': 'Lesetor: Norm-Entity nicht gebildet (%s)' % type(e).__name__})
            if r_ is not None:
                if tor.spiegelt(r_[1]):
                    tor.fehler(m, pfad, 'Antwort verworfen (Inhalt unzulaessig)')
                    return (502, {'message': SPIEGEL_TEXT})
                with tor.lock:
                    tor.zaehler['gelesen'] += 1
                return (r_[0], r_[1], 'application/json')
        try:
            st, ct, b = tor.weiter(m, pfad, query, body)
        except _Spiegel:
            tor.fehler(m, pfad, 'Antwort verworfen (Inhalt unzulaessig)')
            return (502, {'message': SPIEGEL_TEXT})
        except (socket.timeout, TimeoutError):
            tor.fehler(m, pfad, 'Zeitablauf %s s' % tor.zeitlimit)
            return (504, {'message': 'Lesetor: Home Assistant antwortet nicht (Zeitablauf)'})
        except (OSError, http.client.HTTPException) as e:
            tor.fehler(m, pfad, 'HA nicht erreichbar oder Antwort unbrauchbar: %s' % type(e).__name__)
            return (502, {'message': 'Lesetor: Home Assistant nicht erreichbar oder Antwort unbrauchbar (%s)' % type(e).__name__})
        with tor.lock:
            tor.zaehler['gelesen'] += 1
        if m == 'GET' and pfad == '/api/states' and st == 200 and tor.overlay_an:
            try:
                b2, n_ov = tor.liste_mischen(b)
                if len(b2) > MAX_ANTWORT:
                    raise ValueError('Liste mit Overlay groesser %d B' % MAX_ANTWORT)
            except (ValueError, UnicodeError) as e:   # ohne Overlay ausliefern hiesse: still die Werte von HA statt der abgelegten
                tor.fehler(m, pfad, 'Liste nicht mit dem Overlay zusammenfuehrbar: %s' % type(e).__name__)
                return (502, {'message': 'Lesetor: Liste von Home Assistant nicht mit dem Overlay zusammenfuehrbar'})
            if n_ov:
                if tor.spiegelt(b2):
                    tor.fehler(m, pfad, 'Overlay verworfen (Inhalt unzulaessig)')
                    return (502, {'message': SPIEGEL_TEXT})
                with tor.lock:
                    tor.ov_zaehler['liste'] += 1
                b = b2
        if sp and m == 'GET' and pfad == '/api/states' and st == 200:   # NORM_TOR_V1: die Norm-Entities hinten an die Liste
            try:
                b3 = tor.norm_liste(b, sp)
                if len(b3) > MAX_ANTWORT:
                    raise ValueError('Liste mit Norm-Entities groesser %d B' % MAX_ANTWORT)
            except _Spiegel:
                tor.fehler(m, pfad, 'Antwort verworfen (Inhalt unzulaessig)')
                return (502, {'message': SPIEGEL_TEXT})
            except (socket.timeout, TimeoutError, OSError, http.client.HTTPException, ValueError, UnicodeError, AttributeError, TypeError, KeyError) as e:
                tor.norm_fehler('Liste ohne Norm-Entities: %s' % type(e).__name__)   # ohne sie ausliefern hiesse: die Rolle fehlt still
                return (502, {'message': 'Lesetor: Liste nicht mit den Norm-Entities zusammenfuehrbar (%s)' % type(e).__name__})
            if b3 is not b:
                if tor.spiegelt(b3):
                    tor.fehler(m, pfad, 'Antwort verworfen (Inhalt unzulaessig)')
                    return (502, {'message': SPIEGEL_TEXT})
                b = b3
        return (st, b, ct)

    def _ws(self):
        """WS_LESEN_V1: WebSocket wie HA gegenueber dem Skript; oben eine eigene Sitzung mit dem echten Zugang; nur Befehle aus WS_LESEN."""
        tor, h = self.tor, self.headers
        key = (h.get('Sec-WebSocket-Key') or '').strip()
        try:
            key_ok = len(base64.b64decode(key, validate=True)) == 16
        except Exception:
            key_ok = False
        if ((h.get('Upgrade') or '').strip().lower() != 'websocket' or 'upgrade' not in [t.strip().lower() for t in (h.get('Connection') or '').split(',')]
                or (h.get('Sec-WebSocket-Version') or '').strip() != '13' or not key_ok or (h.get('Content-Length') or '0').strip() != '0'):
            return self._gesperrt('/api/websocket')
        try:
            oben = WsOben(tor._u, tor._prefix, tor._tok, tor.zeitlimit)
        except (socket.timeout, TimeoutError):
            tor.ws_fehler('Zeitablauf %s s' % tor.zeitlimit)
            return self._antwort(504, {'message': 'Lesetor: Home Assistant antwortet nicht (WebSocket, Zeitablauf)'})
        except Exception as e:
            tor.ws_fehler('oben nicht erreichbar oder abgelehnt: %s' % type(e).__name__)
            return self._antwort(502, {'message': 'Lesetor: WebSocket von Home Assistant nicht erreichbar oder abgelehnt (%s)' % type(e).__name__})
        sock = self.connection
        self.close_connection = True
        try:
            if tor.spiegelt(oben.auth_required, oben.auth_ok):
                tor.ws_fehler('Anmeldung verworfen (Inhalt unzulaessig)')
                return self._antwort(502, {'message': SPIEGEL_TEXT})
            self.wfile.write(('HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: %s\r\n\r\n'
                              % ws_accept(key)).encode('ascii'))
            self.wfile.flush()
            with tor.lock:
                tor.ws['sitzungen'] += 1
            ws_senden(sock, oben.auth_required)
            op, d = ws_lesen(sock)
            try:
                a = json.loads(d.decode('utf-8')) if op == 1 else None
            except ValueError:
                a = None
            if not isinstance(a, dict) or a.get('type') != 'auth':
                ws_senden(sock, json.dumps({'type': 'auth_invalid', 'message': 'Lesetor: zuerst auth'}).encode('ascii'))
                return
            ws_senden(sock, oben.auth_ok)              # der Zugang des Skripts wird nicht benutzt und geht nie nach oben
            while True:
                op, d = ws_lesen(sock)
                if op == 8:
                    ws_senden(sock, b'\x03\xe8', 8)
                    return
                if op != 1:
                    raise WsFehler('Nachricht kein Text')
                try:
                    msg = json.loads(d.decode('utf-8'))
                except ValueError:
                    msg = None
                if not isinstance(msg, dict) or type(msg.get('id')) is not int:
                    tor.ws_sperre('<ohne id>')
                    ws_senden(sock, json.dumps({'type': 'result', 'success': False, 'error': {'code': 'invalid_format',
                                                                                              'message': 'Lesetor: Nachricht ohne id'}}).encode('ascii'))
                    return
                typ = msg.get('type')
                if not isinstance(typ, str) or typ not in WS_LESEN:
                    tor.ws_sperre(typ)
                    ws_senden(sock, json.dumps({'id': msg['id'], 'type': 'result', 'success': False,
                                                'error': {'code': 'unauthorized', 'message': GESPERRT_TEXT}}).encode('ascii'))
                    continue
                oben.senden(msg)                       # kanonisch neu serialisiert (doppelte Schluessel: es gilt der gepruefte)
                for _i in range(WS_FREMD_MAX):
                    r_ = oben.lesen_roh()
                    try:
                        rj = json.loads(r_.decode('utf-8'))
                    except ValueError:
                        rj = None
                    if isinstance(rj, dict) and rj.get('id') == msg['id'] and rj.get('type') == 'result':
                        break
                else:
                    raise WsFehler('oben keine Antwort mit dieser id')
                if tor.spiegelt(r_):
                    tor.ws_fehler('Antwort verworfen (Inhalt unzulaessig)')
                    r_ = json.dumps({'id': msg['id'], 'type': 'result', 'success': False,
                                     'error': {'code': 'lesetor', 'message': SPIEGEL_TEXT}}).encode('ascii')
                else:
                    with tor.lock:
                        tor.ws['befehle'] += 1
                        tor.ws['letzter'] = {'zeit': jetzt_iso(), 'typ': typ}
                ws_senden(sock, r_)
        except (WsFehler, OSError, ValueError) as e:
            tor.ws_fehler('Sitzung beendet: %s' % (str(e) if isinstance(e, WsFehler) else type(e).__name__))
        finally:
            oben.zu()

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
            b = json.dumps(rec, ensure_ascii=True, sort_keys=True).encode('ascii')   # dieselben Bytes wie V1
            if tor.spiegelt(b) or traegt(rec, tor._tok):     # Nacharbeit: Spiegel-Pruefung wie an den anderen Ausgaengen
                tor.fehler('GET', pfad, 'Ablage-Satz verworfen (Inhalt unzulaessig)')
                return self._antwort(502, {'message': SPIEGEL_TEXT})
            return self._antwort(200, b)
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


class _EvccHandler(_Handler):
    """EVCC_LESEN_V1: Lauscher 127.0.0.1:<evcc-port>. Durch geht nur GET /api/state (Query egal, nie weitergegeben) als eigener GET an evcc;
    alles andere (Methode, Pfad, Upgrade, Transfer-Encoding, Koerper, kaputter Kopf, HTTP/0.9) -> 403, nichts oben, Sperre."""

    def send_error(self, code, message=None, explain=None):
        try:
            if self.tor is not None:
                self.tor.evcc_sperre(getattr(self, 'command', None) or '-', '<anfrage abgewiesen %s>' % code)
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

    def _alle(self):
        try:
            return self._alle_innen()
        except Exception as e:
            try:
                with self.tor.lock:
                    self.tor.evcc['fehler'] += 1
                self.tor.log('%s FEHLER EVCC %s <intern> interner Fehler: %s' % (jetzt_iso(), sauber(self.command, 20), type(e).__name__))
                self._antwort(500, {'message': INTERN_TEXT})
            except Exception:
                pass

    def _alle_innen(self):
        tor, m = self.tor, self.command
        w = (self.requestline or '').split()
        if len(w) != 3:
            self.request_version = 'HTTP/1.0'
        roh = w[1] if len(w) == 3 else '<HTTP/0.9>'
        upg = self.headers.get('Upgrade') or 'upgrade' in (self.headers.get('Connection') or '').lower()
        if len(self.headers.get_all('Content-Length') or []) > 1:   # Nacharbeit (KANN): doppelte Laenge -> 400, Sperre
            tor.evcc_sperre(m, roh)
            return self._antwort(400, {'message': 'Lesetor: Anfrage abgewiesen'})
        if (len(w) != 3 or m != 'GET' or roh.split('?', 1)[0] != EVCC_PFAD or kopf_kaputt(self.headers) or upg
                or self.headers.get('Transfer-Encoding') is not None or (self.headers.get('Content-Length') or '0').strip() != '0'):
            tor.evcc_sperre(m, roh)
            return self._antwort(403, {'message': EVCC_GESPERRT_TEXT})
        st, b, grund = tor.evcc_holen()
        if grund is not None:
            return self._antwort(502, {'message': 'Lesetor: evcc nicht erreichbar oder Antwort unbrauchbar (%s)' % grund})
        if tor.evcc_geraete and st == 200:             # KEIN_AUTO_V1: was der Nutzer in evcc als "kein Auto" kennzeichnet
            try:
                import evcc_geraete as eg
                b = eg.anwenden(b, eg.lesen(tor.evcc_geraete), eg.lesen_aus(tor.evcc_geraete))   # LADEPUNKT_WAHL_V1
            except Exception as e:   # nie ohne evcc wegen der Wahl
                tor.log('%s LESETOR WARNUNG: evcc-Geraete: %s' % (jetzt_iso(), type(e).__name__))
        return self._antwort(st, b, 'application/json')


# ====================================================== Dienst
def token_aus_umgebung():
    """LESETOR_TOKEN lesen und aus os.environ entfernen (Kindprozesse erben es nicht)."""
    return (os.environ.pop('LESETOR_TOKEN', None) or '').strip()


def dienst(a):
    schutz_grund = nicht_auslesbar()                   # NICHT_AUSLESBAR_V1: zuerst, vor dem Lesen des Zugangs
    if schutz_grund is not None and NICHT_AUSLESBAR:
        print('%s LESETOR WARNUNG: Prozess bleibt auslesbar (PR_SET_DUMPABLE: %s) -- Dienst laeuft weiter' % (jetzt_iso(), schutz_grund), flush=True)
    weg = 'umgebung'
    if a.zugang_fd is not None:                        # ZUGANG_FD_V1
        if not ZUGANG_FD:
            print('LESETOR FEHLER: --zugang-fd abgeschaltet (ZUGANG_FD = False) -- Dienst startet nicht', flush=True)
            return 2
        if 'LESETOR_TOKEN' in os.environ:
            os.environ.pop('LESETOR_TOKEN', None)
            if a.zugang_fd >= 3 or a.zugang_fd == 0:
                try:
                    os.close(a.zugang_fd)
                except OSError:
                    pass
            print('LESETOR FEHLER: Zugang doppelt (Umgebung LESETOR_TOKEN und --zugang-fd) -- Dienst startet nicht', flush=True)
            return 2
        tok, g_ = zugang_aus_fd(a.zugang_fd)
        if g_ is not None:
            print('LESETOR FEHLER: --zugang-fd: %s -- Dienst startet nicht' % g_, flush=True)
            return 2
        if not tok:
            print('LESETOR FEHLER: --zugang-fd: Zugang leer -- Dienst startet nicht', flush=True)
            return 2
        weg = 'fd'
    else:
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
    evcc, quelle, e_grund = a.evcc, 'argument', None
    if a.evcc_datei is not None:                       # Nacharbeit (c): die URL nie im Aufruf (/proc/<pid>/cmdline), nur im Speicher
        if a.evcc is not None:
            print('LESETOR FEHLER: --evcc und --evcc-datei zugleich -- Dienst startet nicht', flush=True)
            return 2
        quelle = 'datei'
        if not EVCC_LESEN:
            e_grund = 'abgeschaltet (EVCC_LESEN = False)'
        else:
            evcc, e_grund = evcc_aus_datei(a.evcc_datei)
            if e_grund is not None:
                print('%s LESETOR WARNUNG: evcc aus: %s' % (jetzt_iso(), e_grund), flush=True)
    if not (0.5 <= a.evcc_frist <= 60):
        print('LESETOR FEHLER: --evcc-frist 0.5..60 s -- Dienst startet nicht', flush=True)
        return 2
    try:
        tor = Tor(a.ziel, tok, a.ablage, a.port, a.port_auskunft, a.bind_auskunft, dat, a.zeitlimit, overlay=not a.kein_overlay,
                  evcc=evcc, evcc_port=a.evcc_port, zugang_weg=weg, evcc_quelle=quelle, evcc_grund=e_grund, norm_anlage=a.norm_anlage)
        tor.evcc_frist, tor.evcc_geraete = a.evcc_frist, a.evcc_geraete
        tor.start()
    except Exception as e:
        print('LESETOR FEHLER: Start: %s' % sauber('%s: %s' % (type(e).__name__, e)), flush=True)
        return 2
    ende = threading.Event()
    signal.signal(signal.SIGTERM, lambda *_: ende.set())
    signal.signal(signal.SIGINT, lambda *_: ende.set())
    print('%s bereit: tor %s:%d . auskunft %s:%d . ziel %s%s . overlay %s' % (
        FASSUNG, TOR_HOST, tor.port, tor.bind_auskunft, tor.port_auskunft, tor.ziel_host,
        (' . evcc %s:%d' % (TOR_HOST, tor.evcc['port'])) if tor.evcc['an'] else '',
        ('an (%d wiederhergestellt, %d nicht)' % (tor.ov_zaehler['wiederhergestellt'], tor.ov_zaehler['nicht_wiederhergestellt'])) if tor.overlay_an else 'aus'),
        flush=True)
    n_ = 0
    while not ende.wait(1.0):
        n_ += 1
        if n_ % LETZT_SCHREIB_S == 0:
            tor.letzt_schreiben()
    tor.stop()
    tor.letzt_schreiben()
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
        self.liste, self.liste_status = None, 200
        self.ws_log, self.ws_zugang = [], None      # V2 WS_LESEN_V1: was die WS-Seite der Attrappe sah; der Zugang, den sie annimmt
        self.stoer = {}                             # AUSSETZER_V1: Pfad -> Liste von Status (je Anfrage einer; der letzte bleibt), 0 = Verbindung ohne Antwort zu
        self.zust, self.verlauf = {}, None          # NORM_TOR_V1: Quellen-Zustaende {eid: obj}; Verlauf-Funktion(pfad) -> Liste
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
                if p == '/api/websocket' and (self.headers.get('Upgrade') or '').lower() == 'websocket':
                    return self._ws_ha()
                ct = 'application/json'
                auth = self.headers.get('Authorization') or ''
                roh = {'/api/states/sensor.pruef_kurz': b'HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: 1000\r\n\r\n{"a": 1}',
                       '/api/states/sensor.pruef_kurzchunk': b'HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nTransfer-Encoding: chunked\r\n\r\n10\r\n{"a": 1',
                       '/api/states/sensor.pruef_chunk': b'HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nTransfer-Encoding: chunked\r\n\r\n'
                                                         b'4\r\n{"a"\r\n4\r\n: 1}\r\n0\r\n\r\n',
                       '/api/states/sensor.pruef_gzip': b'HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Encoding: gzip\r\nContent-Length: 4\r\n\r\nabcd',
                       '/api/states/sensor.pruef_spiegelkopf': ('HTTP/1.1 200 OK\r\nContent-Type: application/json; echo="%s"\r\nContent-Length: 2\r\n\r\n{}'
                                                                % auth).encode('latin-1')}
                q_ = at.stoer.get(p.split('?', 1)[0]) or at.stoer.get('*')   # AUSSETZER_V1
                c_ = (q_.pop(0) if len(q_) > 1 else q_[0]) if q_ else 200
                if c_ == 0:
                    self.close_connection = True
                    return
                if c_ != 200:
                    self.send_response(c_)
                    self.send_header('Content-Length', '0')
                    self.end_headers()
                    return
                if p in roh:
                    self.wfile.write(roh[p])
                    self.close_connection = True
                    return
                if p.startswith('/api/states/') and p[len('/api/states/'):] in at.zust:   # NORM_TOR_V1
                    st, out = 200, at.zust[p[len('/api/states/'):]]
                elif p.startswith('/api/history/period') and at.verlauf is not None:
                    st, out = 200, at.verlauf(p)
                elif p == '/api/states/sensor.pruef_spiegel':
                    st, out = 200, {'gesehen': auth}
                elif p == '/api/states/sensor.pruef_spiegel500':
                    st, out, ct = 500, ('<html>Fehler: Zugang %s</html>' % auth.split(' ')[-1]).encode(), 'text/html'
                elif p == '/api/states/sensor.pruef_html':
                    st, out, ct = 200, b'{}', 'text/html; foo=bar'
                elif p == '/api/':
                    st, out = 200, {'message': 'API running.'}
                elif p == '/api/config':
                    st, out = 200, {'version': 'pruef', 'time_zone': 'UTC'}
                elif p == '/api/states' and at.liste is not None:    # V2: Listen-Antwort vom Selbsttest gesetzt (roh, Status)
                    st, out = at.liste_status, at.liste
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
            def _ws_ha(self):
                """WS wie HA: auth_required, auth (nur at.ws_zugang), auth_ok; je Befehl vor dem Ergebnis eine fremde Nachricht und ein Ping,
                das Ergebnis in zwei Fragmenten (prueft Filter, Pong und Zusammensetzen im Tor)."""
                self.wfile.write(('HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: %s\r\n\r\n'
                                  % ws_accept(self.headers.get('Sec-WebSocket-Key', ''))).encode('ascii'))
                self.wfile.flush()
                self.close_connection = True
                s_ = self.connection
                at.ws_log.append(('verbunden', self.path, sorted(k.lower() for k in self.headers.keys())))
                try:
                    ws_senden(s_, b'{"type": "auth_required", "ha_version": "pruef"}')
                    op, d = ws_lesen(s_)
                    a = json.loads(d)
                    at.ws_log.append(('auth', a))
                    if a.get('access_token') != at.ws_zugang:
                        ws_senden(s_, b'{"type": "auth_invalid", "message": "Invalid access token or password"}')
                        return
                    ws_senden(s_, b'{"type": "auth_ok", "ha_version": "pruef"}')
                    while True:
                        op, d = ws_lesen(s_)
                        if op == 8:
                            ws_senden(s_, b'\x03\xe8', 8)
                            return
                        m = json.loads(d)
                        at.ws_log.append(('befehl', m, d))
                        typ = m.get('type')
                        if typ == 'energy/solar_forecast':
                            res = {'pruef_eintrag': {'wh_hours': {'2026-12-04T10:00:00+00:00': 100.0, '2026-12-04T11:00:00+00:00': 250.5}}}
                        elif typ == 'recorder/statistics_during_period':
                            res = {i: [{'start': 1764842400000, 'end': 1764846000000, 'mean': 512.5}] for i in m.get('statistic_ids') or []}
                            if 'sensor.pruef_spiegel' in res:
                                res['echo'] = at.ws_zugang
                        else:
                            res = {'attrappe': 'haette ausgefuehrt'}
                        ws_senden(s_, json.dumps({'id': 9999, 'type': 'event', 'event': {'a': 1}}).encode())
                        ws_senden(s_, b'p', 9)
                        out = json.dumps({'id': m.get('id'), 'type': 'result', 'success': True, 'result': res}).encode()
                        h1, h2 = out[:len(out) // 2], out[len(out) // 2:]
                        s_.sendall(bytes([0x01, len(h1)]) + h1 if len(h1) < 126 else bytes([0x01, 126]) + len(h1).to_bytes(2, 'big') + h1)
                        s_.sendall(bytes([0x80, len(h2)]) + h2 if len(h2) < 126 else bytes([0x80, 126]) + len(h2).to_bytes(2, 'big') + h2)
                except (WsFehler, OSError, ValueError):
                    pass

        self.s = _Server(('127.0.0.1', 0), H)
        self.port = self.s.server_address[1]
        threading.Thread(target=self.s.serve_forever, kwargs={'poll_interval': 0.1}, daemon=True).start()

    def stop(self):
        self.s.shutdown()
        self.s.server_close()


class _EvccAttrappe:
    """V3 EVCC_LESEN_V1: evcc-Attrappe; protokolliert JEDE Anfrage; Antwort nach self.modus (ok, 500, gross, genau, langsam, tropf, gzip,
    kurz, chunk, spiegel)."""
    KOERPER = b'{"result": {"loadpoints": [{"title": "Hof", "connected": true, "mode": "pv", "chargePower": 0}],\n "siteTitle": "pruef"}}'

    def __init__(self, spiegel=b''):
        self.log, self.modus = [], 'ok'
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
                at.log.append({'m': self.command, 'p': self.path, 'k': {k.lower(): v for k, v in self.headers.items()}, 'b': self.rfile.read(n) if n else b''})
                md, w = at.modus, self.wfile.write
                self.close_connection = True
                if md == 'langsam':
                    time.sleep(1.5)
                if md == 'kopftropf':           # Nacharbeit (b): schon der Kopf tropft (1 B je 0,2 s)
                    for c in b'HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: 2\r\n\r\n{}':
                        self.wfile.flush()
                        time.sleep(0.2)
                        w(bytes([c]))
                    return
                if md == 'kaputt':
                    return w(b'XYZ kaputt\r\n\r\n')
                if md == 'tropf':
                    w(b'HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: 20\r\n\r\n')
                    for c in b'{"a": 1234567890123}'[:12]:
                        self.wfile.flush()
                        time.sleep(0.2)
                        w(bytes([c]))
                    return
                if md == 'kurz':
                    return w(b'HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: 1000\r\n\r\n{"a": 1}')
                if md == 'chunk':
                    return w(b'HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nTransfer-Encoding: chunked\r\n\r\n4\r\n{"a"\r\n4\r\n: 1}\r\n0\r\n\r\n')
                if md == 'grossoffen':          # ohne Content-Length, Ende = Verbindungsende: nur die Zaehlung beim Lesen greift
                    w(b'HTTP/1.0 200 OK\r\nContent-Type: application/json\r\n\r\n')
                    for _i in range(MAX_EVCC // 65536 + 1):
                        w(b'x' * 65536)
                    return
                if md == 'gzip':
                    return w(b'HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Encoding: gzip\r\nContent-Length: 4\r\n\r\nabcd')
                st, ct, out = 200, 'application/json; charset=utf-8', at.KOERPER
                if md == '500':
                    st, ct, out = 500, 'text/plain', b'evcc: interner Fehler'
                elif md == 'gross':
                    out = b'"' + b'x' * (MAX_EVCC - 1) + b'"'
                elif md == 'genau':
                    out = b'"' + b'x' * (MAX_EVCC - 2) + b'"'
                elif md == 'spiegel':
                    out = b'{"echo": "' + spiegel + b'"}'
                self.send_response(st)
                self.send_header('Content-Type', ct)
                self.send_header('Content-Length', str(len(out)))
                self.end_headers()
                w(out)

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
    ev = _EvccAttrappe(echt.encode('ascii'))
    try:
        tor = Tor('http://127.0.0.1:%d/' % at.port, echt, os.path.join(td, 'ablage'), 0, 0, '127.0.0.1',
                  {'plan': os.path.join(td, 'd', 'plan_*.json'), 'kette': os.path.join(td, 'd', 'kette.json'),
                   'gross': os.path.join(td, 'd', 'gross.txt'), 'fehlt': os.path.join(td, 'd', 'nix.json')},
                  zeitlimit=2, log=logz.append, overlay=False).start()   # V2: die ganze V1-Reihe laeuft mit --kein-overlay = Verhalten V1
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
        ck('V2 ohne Overlay: Ablage-Satz in der Form von V1 (Schluessel eid, state, attributes, zeit, von?)',
           set(rec) <= {'eid', 'state', 'attributes', 'zeit', 'von'} and 'overlay' not in rec, sorted(rec))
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
        # ================= V2 OVERLAY_V1 (e3612a): je Weg, Zeitregeln wie HA, Liste, kaputte Koerper, Grenzen, Spiegel, Neustart, aus = V1
        def ov_q(t_, m, p, body=None, kopf=None):
            r = _anfrage(t_.port, m, p, body, kopf)
            antworten.append(r)
            return r

        def ov_get(t_, eid_):
            return json.loads(ov_q(t_, 'GET', '/api/states/' + eid_)[2])

        def zeit_ok(s_, t0_, t1_):
            try:
                return s_.endswith('+00:00') and t0_ - 1 <= dt.datetime.fromisoformat(s_).timestamp() <= t1_ + 1
            except Exception:
                return False
        ck('V2 Vorgabe: Overlay an (Tor ohne Angabe); das Haupttor dieses Selbsttests laeuft ohne',
           Tor('http://127.0.0.1:1', echt, os.path.join(td, 'a9')).overlay_an is True and tor.overlay_an is False)
        z_ = tor.zustand()['overlay']
        ck('V2 aus: Auskunft overlay.an false, keine eids, nichts gezaehlt', z_['an'] is False and z_['eids'] == {} and not any(z_['zaehler'].values()))
        ab6 = os.path.join(td, 'ablage6')
        tor6 = Tor('http://127.0.0.1:%d' % at.port, echt, ab6, 0, 0, '127.0.0.1', zeitlimit=2, log=logz.append).start()
        try:
            umlaut = 'pr' + chr(252) + 'f'
            body6 = json.dumps({'state': 'an', 'attributes': {'a': 1, 'n': umlaut}}).encode()
            t0_ = time.time()
            sieh = neu()
            r_on = ov_q(tor6, 'POST', '/api/states/sensor.pruef_ov', body6)
            r_off = q('POST', '/api/states/sensor.pruef_ov', body6)
            t1_ = time.time()
            j_on, j_off = json.loads(r_on[2]), json.loads(r_off[2])
            for j_ in (j_on, j_off):
                j_['last_changed'] = j_['last_updated'] = '<ZEIT>'
            ck('V2 POST-Antwort mit Overlay = ohne (Status, Content-Type, Inhalt bis auf Zeit), nichts an HA', r_on[0] == r_off[0] == 200
               and r_on[1].get('content-type') == r_off[1].get('content-type') and j_on == j_off and sieh() == [])
            sieh = neu()
            st, h, b = ov_q(tor6, 'GET', '/api/states/sensor.pruef_ov')
            j = json.loads(b) if st == 200 else {}
            ck('V2 GET Overlay-eid: 200 application/json, NICHTS an HA', st == 200 and h.get('content-type') == 'application/json' and sieh() == [],
               (st, h.get('content-type')))
            ck('V2 GET Overlay-eid: Form wie HA (Felder und Reihenfolge, context)', list(j) == list(HA_FELDER)
               and list(j.get('context', {})) == ['id', 'parent_id', 'user_id'], list(j))
            ck('V2 GET Overlay-eid: state/attributes = POST', j.get('entity_id') == 'sensor.pruef_ov' and j.get('state') == 'an'
               and j.get('attributes') == {'a': 1, 'n': umlaut})
            ck('V2 GET Overlay-eid: Zeiten UTC = Zeit des POST, alle drei gleich', zeit_ok(j.get('last_updated', ''), t0_, t1_)
               and j['last_changed'] == j['last_updated'] == j['last_reported'])
            ck('V2 GET Overlay-eid: context wie HA (ULID 26 Zeichen, parent_id/user_id null)', re.match(r'^[0-9A-HJKMNP-TV-Z]{26}$',
               j.get('context', {}).get('id') or '') is not None and j['context']['parent_id'] is None and j['context']['user_id'] is None)
            ck('V2 GET Overlay-eid: Bytes wie HA (kompakt, UTF-8 ohne Escape)', b == ha_bytes(j) and umlaut.encode('utf-8') in b and b', ' not in b)
            z6 = tor6.zustand()['overlay']
            e6 = z6['eids'].get('sensor.pruef_ov') or {}
            ck('V2 Auskunft: Alter, md5 der ausgelieferten Bytes, geliefert, Zaehler', z6['an'] is True and z6['fassung'] == OVERLAY_FASSUNG
               and e6.get('md5') == hashlib.md5(b).hexdigest() and 0 <= e6.get('alter_s', -1) <= 5 and e6.get('geliefert') == 1
               and z6['zaehler']['uebernommen'] == 1 and z6['zaehler']['einzeln'] == 1, z6)
            st, h, b_ = _anfrage(tor6.port_auskunft, 'GET', '/lesetor/zustand')
            antworten.append((st, h, b_))
            ck('V2 Auskunft ueber den Lauscher (8772): overlay.eids mit md5', st == 200
               and json.loads(b_)['overlay']['eids']['sensor.pruef_ov']['md5'] == hashlib.md5(b).hexdigest())
            rec6 = json.load(open(os.path.join(ab6, 'sensor.pruef_ov.json')))
            ck('V2 Ablage-Satz: Felder von V1 + overlay (= ausgelieferter Zustand)', rec6.get('state') == 'an' and rec6.get('overlay') == j
               and set(rec6) - {'overlay'} <= {'eid', 'state', 'attributes', 'zeit', 'von'})
            # -- Zeitregeln wie HA (core.States.async_set_internal)
            time.sleep(0.02)
            ov_q(tor6, 'POST', '/api/states/sensor.pruef_ov', body6)
            j2 = ov_get(tor6, 'sensor.pruef_ov')
            ck('V2 gleicher state + gleiche attributes: nur last_reported neu (last_changed, last_updated, context bleiben)',
               j2['last_changed'] == j['last_changed'] and j2['last_updated'] == j['last_updated'] and j2['context'] == j['context']
               and j2['last_reported'] > j['last_reported'])
            time.sleep(0.02)
            ov_q(tor6, 'POST', '/api/states/sensor.pruef_ov', json.dumps({'state': 'an', 'attributes': {'a': 2}}).encode())
            j3 = ov_get(tor6, 'sensor.pruef_ov')
            ck('V2 gleicher state, andere attributes: last_changed bleibt, last_updated neu, context neu', j3['last_changed'] == j['last_changed']
               and j3['last_updated'] > j['last_updated'] and j3['last_updated'] == j3['last_reported'] and j3['context']['id'] != j['context']['id']
               and j3['attributes'] == {'a': 2})
            time.sleep(0.02)
            ov_q(tor6, 'POST', '/api/states/sensor.pruef_ov', json.dumps({'state': 'aus', 'attributes': {'a': 2}}).encode())
            j4 = ov_get(tor6, 'sensor.pruef_ov')
            ck('V2 anderer state: last_changed = last_updated = last_reported = neu', j4['last_changed'] == j4['last_updated'] == j4['last_reported']
               and j4['last_changed'] > j3['last_changed'])
            time.sleep(0.02)
            ov_q(tor6, 'POST', '/api/states/sensor.pruef_ov', json.dumps({'state': 'aus', 'attributes': {'a': 2}, 'force_update': True}).encode())
            j5 = ov_get(tor6, 'sensor.pruef_ov')
            ck('V2 force_update bei gleichem state: last_changed neu wie HA', j5['last_changed'] > j4['last_changed'] and j5['last_changed'] == j5['last_updated'])
            ov_q(tor6, 'POST', '/api/states/sensor.pruef_zahl', b'{"state": 21.5}')
            ov_q(tor6, 'POST', '/api/states/sensor.pruef_bool', b'{"state": true, "attributes": null}')
            ov_q(tor6, 'POST', '/api/states/sensor.pruef_lang', json.dumps({'state': 'x' * MAX_STATE}).encode())
            ck('V2 state als str wie HA (21.5 -> "21.5", true -> "True"), attributes null -> {}, %d Zeichen angenommen' % MAX_STATE,
               ov_get(tor6, 'sensor.pruef_zahl')['state'] == '21.5' and ov_get(tor6, 'sensor.pruef_bool')['state'] == 'True'
               and ov_get(tor6, 'sensor.pruef_bool')['attributes'] == {} and ov_get(tor6, 'sensor.pruef_lang')['state'] == 'x' * MAX_STATE)
            # -- fremde eid, Vorlage, Verlauf: nie Overlay
            for p_, soll_ in (('/api/states/sensor.pruef_da', 200), ('/api/states/sensor.pruef_fehlt', 404)):
                sieh = neu()
                r6 = ov_q(tor6, 'GET', p_)
                r0 = q('GET', p_)
                L = sieh()
                ck('V2 fremde eid %s: von HA, Antwort = Tor ohne Overlay (Status, Content-Type, Koerper)' % p_[12:], len(L) == 2 and r6[0] == r0[0] == soll_
                   and r6[1].get('content-type') == r0[1].get('content-type') and r6[2] == r0[2])
            sieh = neu()
            tb_ = json.dumps({'template': "{{ states('sensor.pruef_ov') }}"}).encode()
            r6 = ov_q(tor6, 'POST', '/api/template', tb_, {'Content-Type': 'application/json'})
            L = sieh()
            ck('V2 /api/template mit Overlay-eid: an HA durchgereicht, unveraendert', r6[0] == 200 and r6[2] == ('R%d' % len(tb_)).encode()
               and len(L) == 1 and L[0]['b'] == tb_)
            sieh = neu()
            r6 = ov_q(tor6, 'GET', '/api/history/period?filter_entity_id=sensor.pruef_ov')
            ck('V2 Verlauf einer Overlay-eid: von HA (das Overlay hat keinen Verlauf)', r6[0] == 200 and len(sieh()) == 1)
            # -- Liste
            sieh = neu()
            st, h, b = ov_q(tor6, 'GET', '/api/states')
            L = sieh()
            ha_ = json.dumps([{'entity_id': 'sensor.pruef_da', 'state': '1'}]).encode()
            erw = ha_[:-1] + b',' + b','.join(tor6._ov_b[e_] for e_ in sorted(tor6.overlay)) + b']'
            ck('V2 Liste, HA kennt die Overlay-eids nicht: HA-Eintrag byte-gleich, Overlay hinten (nach eid), 1 Anfrage oben', st == 200 and len(L) == 1
               and b == erw and h.get('content-type') == 'application/json', b[:120])
            ov_q(tor6, 'POST', '/api/states/sensor.pruef_da', b'{"state": "ov"}')
            da_ = ov_q(tor6, 'GET', '/api/states/sensor.pruef_da')[2]
            vor_ = b'{"entity_id":"sensor.pruef_vor","state":"1.50","attributes":{"t":"' + chr(228).encode('utf-8') + b'","f":1e5}}'
            nach_ = b'{"entity_id":"sensor.pruef_nach","state":"x","attributes":{}}'
            at.liste = b'[' + vor_ + b' , {"entity_id": "sensor.pruef_da", "state": "1"},\n' + nach_ + b']'
            sieh = neu()
            st, h, b = ov_q(tor6, 'GET', '/api/states')
            erw = (b'[' + vor_ + b' , ' + da_ + b',\n' + nach_ + b',' + b','.join(tor6._ov_b[e_] for e_ in sorted(tor6.overlay) if e_ != 'sensor.pruef_da')
                   + b']')
            ck('V2 Liste, HA kennt eine Overlay-eid: an ihrer Stelle ersetzt, andere byte-gleich (Leerraum, UTF-8, 1e5), Rest angehaengt',
               st == 200 and b == erw and len(sieh()) == 1, b[:160])
            jl = json.loads(b) if st == 200 else []
            ck('V2 Liste: jede eid genau einmal', [x_['entity_id'] for x_ in jl].count('sensor.pruef_da') == 1 and len(jl) == 2 + len(tor6.overlay)
               and len({x_['entity_id'] for x_ in jl}) == len(jl))
            at.liste = b'[]'
            st, h, b = ov_q(tor6, 'GET', '/api/states')
            ck('V2 Liste leer von HA: nur die Overlay-Eintraege', st == 200 and b == b'[' + b','.join(tor6._ov_b[e_] for e_ in sorted(tor6.overlay)) + b']')
            at.liste = b' [ ] \n'
            st, h, b = ov_q(tor6, 'GET', '/api/states')
            ck('V2 Liste leer mit Leerraum: gueltiges JSON mit allen Overlay-Eintraegen', st == 200 and len(json.loads(b)) == len(tor6.overlay))
            r0 = q('GET', '/api/states')
            ck('V2 Tor ohne Overlay: Liste byte-gleich von HA (obwohl es eids abgelegt hat)', r0[0] == 200 and r0[2] == b' [ ] \n' and 'sensor.pruef_ov' in tor.ablage)
            ck('V2 Zaehler: liste und einzeln gezaehlt, gelesen nur fuer Anfragen oben', tor6.ov_zaehler['liste'] == 4 and tor6.ov_zaehler['einzeln'] >= 10)
            at.liste, at.liste_status = b'{"message": "kaputt"}', 500
            st, h, b = ov_q(tor6, 'GET', '/api/states')
            ck('V2 Liste mit HA-Status 500: unveraendert durchgereicht', st == 500 and b == b'{"message": "kaputt"}')
            at.liste_status = 200
            for roh_l, was in ((b'{"a": 1}', 'Objekt statt Liste'), (b'[{"entity_id": "sensor.x"', 'abgeschnitten'), (b'[{"state": "1"}]', 'ohne entity_id'),
                               (b'[1, 2]', 'Zahlen'), (b'[] x', 'Daten danach'), (b'[{"entity_id": "\xff"}]', 'kein UTF-8'), (b'', 'leer')):
                at.liste = roh_l
                f0 = tor6.zaehler['fehler']
                st, h, b = ov_q(tor6, 'GET', '/api/states')
                r0 = q('GET', '/api/states')
                ck('V2 Liste unlesbar (%s): mit Overlay 502 + gezaehlt (nie still die HA-Werte), ohne Overlay unveraendert' % was,
                   st == 502 and tor6.zaehler['fehler'] == f0 + 1 and r0[0] == 200 and r0[2] == roh_l, (st, r0[0]))
            at.liste = None
            # -- kaputte Koerper: nie ins Overlay, Antwort wie V1 (Tor ohne Overlay), Grund in der Auskunft
            sur = b'{"state": "' + b'\\' + b'ud800"}'
            for body_, was, soll_ in ((b'{kaputt', 'kaputtes JSON', 400), (b'{"attributes": {}}', 'ohne state', 400), (b'[1]', 'Liste', 400),
                                      (b'{"state": "1", "attributes": [1]}', 'attributes Liste', 400), (b'{"state": [1]}', 'state Liste', 200),
                                      (b'{"state": {"a": 1}}', 'state Objekt', 200), (json.dumps({'state': 'x' * (MAX_STATE + 1)}).encode(), 'state 256 Zeichen', 200),
                                      (sur, 'Surrogat', 200), (None, 'ohne Content-Length', 411)):
                n0 = tor6.ov_zaehler['nicht_uebernommen']
                sieh = neu()
                r6 = ov_q(tor6, 'POST', '/api/states/sensor.pruef_k', body_, {'Content-Type': 'application/json'})
                r0 = q('POST', '/api/states/sensor.pruef_k', body_, {'Content-Type': 'application/json'})
                la_ = tor6.zustand()['overlay']['letzte_abweisung'] or {}
                r6g = ov_q(tor6, 'GET', '/api/states/sensor.pruef_k')
                L = sieh()
                ck('V2 Koerper %s: Antwort %d wie ohne Overlay, nicht im Overlay, Grund in der Auskunft, GET = HA' % (was, soll_), r6[0] == r0[0] == soll_
                   and 'sensor.pruef_k' not in tor6.overlay and tor6.ov_zaehler['nicht_uebernommen'] == n0 + 1 and la_.get('eid') == 'sensor.pruef_k'
                   and bool(la_.get('grund')) and r6g[0] == 404 and len(L) == 1, (r6[0], r0[0], la_))
            # -- Nacharbeit (1): NaN/Infinity/-Infinity/Ueberlauf in state oder attributes (auch verschachtelt): mit Overlay 400 wie HA, nichts
            #    abgelegt (weder Overlay noch Ablage-Datei); ohne Overlay Verhalten V1 (200 + Ablage)
            for body_, was in ((b'{"state": NaN}', 'state NaN'), (b'{"state": Infinity}', 'state Infinity'), (b'{"state": -Infinity}', 'state -Infinity'),
                               (b'{"state": 1e999}', 'state 1e999'), (b'{"state": -1e999}', 'state -1e999'),
                               (b'{"state": "1", "attributes": {"x": NaN}}', 'Attribut NaN'),
                               (b'{"state": "1", "attributes": {"a": [{"b": 1e999}]}}', 'Attribut 1e999 verschachtelt'),
                               (b'{"state": "1", "attributes": {"x": -Infinity}}', 'Attribut -Infinity')):
                n0, f0 = tor6.ov_zaehler['nicht_uebernommen'], tor6.zaehler['fehler']
                r6 = ov_q(tor6, 'POST', '/api/states/sensor.pruef_nan', body_, {'Content-Type': 'application/json'})
                r0 = q('POST', '/api/states/sensor.pruef_nan', body_, {'Content-Type': 'application/json'})
                la_ = tor6.zustand()['overlay']['letzte_abweisung'] or {}
                ck('Nacharbeit Koerper %s: mit Overlay 400 Invalid JSON wie HA, nichts abgelegt, Grund; ohne Overlay 200 wie V1' % was,
                   r6[0] == 400 and json.loads(r6[2]) == {'message': 'Invalid JSON specified.'} and 'sensor.pruef_nan' not in tor6.overlay
                   and 'sensor.pruef_nan' not in tor6.ablage and not os.path.exists(os.path.join(ab6, 'sensor.pruef_nan.json'))
                   and tor6.ov_zaehler['nicht_uebernommen'] == n0 + 1 and tor6.zaehler['fehler'] == f0 + 1 and 'NaN/Infinity' in la_.get('grund', '')
                   and r0[0] == 200, (r6[0], r0[0], la_))
            r6 = ov_q(tor6, 'POST', '/api/states/sensor.pruef_fl', b'{"state": 1.5, "attributes": {"f": 2.25e3, "g": [1e-300, -0.0]}}')
            ck('Nacharbeit Gegenprobe: endliche Zahlen (auch 2.25e3, 1e-300, -0.0) bleiben gueltig', r6[0] == 200
               and ov_get(tor6, 'sensor.pruef_fl')['state'] == '1.5' and ov_get(tor6, 'sensor.pruef_fl')['attributes'] == {'f': 2250.0, 'g': [1e-300, -0.0]})
            n0 = tor6.ov_zaehler['nicht_uebernommen']
            st, h, b = _roh(tor6.port, ('POST /api/states/sensor.pruef_k HTTP/1.1\r\nHost: x\r\nContent-Type: application/json\r\nContent-Length: %d\r\n\r\n'
                                        % (MAX_ABLAGE + 10)).encode() + b'{"state": "' + b'a' * 70000)
            ck('V2 Koerper > 2 MB: 413, nicht im Overlay, gezaehlt', st == 413 and 'sensor.pruef_k' not in tor6.overlay and tor6.ov_zaehler['nicht_uebernommen'] == n0 + 1)
            ov_q(tor6, 'POST', '/api/states/sensor.pruef_k2', b'{"state": "gut"}')
            m0 = tor6.zustand()['overlay']['eids']['sensor.pruef_k2']['md5']
            r_ = ov_q(tor6, 'POST', '/api/states/sensor.pruef_k2', b'{"state": [1]}')
            rk = json.load(open(os.path.join(ab6, 'sensor.pruef_k2.json')))
            ck('V2 ungueltiger Koerper nach gueltigem: der bisherige Overlay-Stand bleibt (wie HA), Ablage wie V1 neu', r_[0] == 200
               and ov_get(tor6, 'sensor.pruef_k2')['state'] == 'gut' and tor6.zustand()['overlay']['eids']['sensor.pruef_k2']['md5'] == m0
               and rk['overlay']['state'] == 'gut' and rk['state'] == [1])
            ck('V2 Log: OVERLAY NICHT mit eid und Grund, ohne Inhalt', any(' OVERLAY NICHT sensor.pruef_k: ' in z for z in logz)
               and not any('OVERLAY' in z and ('aaaa' in z or 'xxxx' in z) for z in logz))
            # -- Neustart: das Overlay kommt aus der Ablage zurueck (dieselben Bytes), ohne Overlay nicht
            vorher = dict(tor6._ov_b)
            md5_v = {e_: v_['md5'] for e_, v_ in tor6.zustand()['overlay']['eids'].items()}
            ohne_ov = sorted(f for f in os.listdir(ab6) if f.endswith('.json') and 'overlay' not in json.load(open(os.path.join(ab6, f))))
        finally:
            tor6.stop()
        tor6b = Tor('http://127.0.0.1:%d' % at.port, echt, ab6, 0, 0, '127.0.0.1', zeitlimit=2, log=logz.append).start()
        try:
            sieh = neu()
            nachher = {e_: ov_q(tor6b, 'GET', '/api/states/' + e_)[2] for e_ in vorher}
            ck('V2 Neustart: jede Overlay-eid mit denselben Bytes (Zeiten, context), nichts an HA', nachher == vorher and sieh() == [] and len(vorher) >= 6)
            z_ = tor6b.zustand()
            ck('V2 Neustart: wiederhergestellt = Overlay-eids, Saetze ohne Overlay-Teil nicht (%d)' % len(ohne_ov),
               z_['overlay']['zaehler']['wiederhergestellt'] == len(vorher) and z_['overlay']['zaehler']['nicht_wiederhergestellt'] == len(ohne_ov) >= 1
               and sorted(z_['ablage']) == sorted(vorher) and {e_: v_['md5'] for e_, v_ in z_['overlay']['eids'].items()} == md5_v)
        finally:
            tor6b.stop()
        ab6x = os.path.join(td, 'ablage6x')
        shutil.copytree(ab6, ab6x)
        r_ov = json.load(open(os.path.join(ab6x, 'sensor.pruef_ov.json')))
        def satz_(e_, **ov_):
            return dict(r_ov, eid=e_, overlay=dict(r_ov['overlay'], entity_id=e_, **ov_))
        feld_ = satz_('sensor.pruef_feld')
        del feld_['overlay']['context']
        kaputt_ = {'sensor.pruef_fremd': dict(r_ov), 'sensor.pruef_feld': feld_, 'sensor.pruef_zeit': satz_('sensor.pruef_zeit', last_changed='2026-12-04T08:00:00+01:00'),
                   'sensor.pruef_tok': satz_('sensor.pruef_tok', state=echt), 'Sensor.Gross': satz_('Sensor.Gross'),
                   'sensor.pruef_eid2': dict(satz_('sensor.pruef_eid2'), eid='sensor.pruef_ov')}
        ck('V2 Gegenprobe: ein richtig gebauter fremder Satz wird wiederhergestellt (die 7 Abweisungen haben ihren Grund)',
           overlay_satz_pruefen('sensor.pruef_gut', satz_('sensor.pruef_gut')['overlay'])[0]['entity_id'] == 'sensor.pruef_gut')
        for e_, r_ in kaputt_.items():
            with open(os.path.join(ab6x, e_ + '.json'), 'w') as f_:
                json.dump(r_, f_)
        os.symlink(os.path.join(ab6, 'sensor.pruef_ov.json'), os.path.join(ab6x, 'sensor.pruef_link.json'))
        open(os.path.join(ab6x, '.sensor.pruef_ov.1.neu'), 'w').write('{}')
        tor6x = Tor('http://127.0.0.1:%d' % at.port, echt, ab6x, 0, 0, '127.0.0.1', zeitlimit=2, log=logz.append).start()
        try:
            zz_ = tor6x.zustand()['overlay']['zaehler']
            ck('V2 Neustart: falsche eid (Datei/Satz), Felder fehlen, Zeit nicht UTC, Zugang im Satz, Name, Symlink -> nicht wiederhergestellt (7)',
               sorted(tor6x.overlay) == sorted(vorher) and zz_['wiederhergestellt'] == len(vorher) and zz_['nicht_wiederhergestellt'] == len(ohne_ov) + 7, zz_)
            ck('V2 Neustart: Log ohne Inhalt der Saetze', not any(echt in z for z in logz))
        finally:
            tor6x.stop()
        tor6y = Tor('http://127.0.0.1:%d' % at.port, echt, ab6, 0, 0, '127.0.0.1', zeitlimit=2, log=logz.append)
        tor6y.max_eids = 2
        tor6y.start()
        try:
            ck('V2 Neustart: Ablage-Grenze gilt auch beim Wiederherstellen (2 eids)', len(tor6y.overlay) == 2 and len(tor6y.ablage) == 2
               and tor6y.ov_zaehler['wiederhergestellt'] == 2)
        finally:
            tor6y.stop()
        # -- Nacharbeit (2) und (3): Zugang als \uXXXX-Escape (state, verschachteltes Attribut, Schluessel) und Nicht-Regulaerdateien (FIFO, Ordner)
        #    -> nicht wiederhergestellt, FEHLER-Zeile + letzter_fehler; der Start haengt nicht (FIFO ohne Schreiber)
        ab6e = os.path.join(td, 'ablage6e')
        os.makedirs(ab6e)
        shutil.copy(os.path.join(ab6, 'sensor.pruef_ov.json'), ab6e)

        def esc_(s_, n_=None):
            return ''.join('\\u%04x' % ord(c_) for c_ in s_[:n_]) + (s_[n_:] if n_ else '')
        for e_, r_, n_ in (('sensor.pruef_tesc', satz_('sensor.pruef_tesc', state=echt), None),
                           ('sensor.pruef_tatt', satz_('sensor.pruef_tatt', attributes={'a': [{'b': 'vor ' + echt}]}), 1),
                           ('sensor.pruef_tkey', satz_('sensor.pruef_tkey', attributes={echt: 1}), 2)):
            t_ = json.dumps(r_, ensure_ascii=True)
            with open(os.path.join(ab6e, e_ + '.json'), 'w') as f_:
                f_.write(t_.replace(echt, esc_(echt, n_)))
        os.mkfifo(os.path.join(ab6e, 'sensor.pruef_fifo.json'))
        os.mkdir(os.path.join(ab6e, 'sensor.pruef_dir.json'))
        ck('Nacharbeit Grundlage: die Escape-Saetze tragen den Zugang nicht roh, dekodiert schon',
           not any(echt.encode() in open(os.path.join(ab6e, e_ + '.json'), 'rb').read() for e_ in ('sensor.pruef_tesc', 'sensor.pruef_tatt', 'sensor.pruef_tkey'))
           and all(echt in json.dumps(json.load(open(os.path.join(ab6e, e_ + '.json'))), ensure_ascii=False)
                   for e_ in ('sensor.pruef_tesc', 'sensor.pruef_tatt', 'sensor.pruef_tkey')))
        tor6e = Tor('http://127.0.0.1:%d' % at.port, echt, ab6e, 0, 0, '127.0.0.1', zeitlimit=2, log=logz.append)
        th_ = threading.Thread(target=tor6e.start, daemon=True)
        th_.start()
        th_.join(10)
        haengt_ = th_.is_alive()
        if haengt_:                                    # alte Fassung: os.open auf der FIFO blockiert -- Schreiber oeffnen, damit es weitergeht
            try:
                os.close(os.open(os.path.join(ab6e, 'sensor.pruef_fifo.json'), os.O_WRONLY | os.O_NONBLOCK))
            except OSError:
                pass
            th_.join(10)
        try:
            ck('Nacharbeit Neustart: FIFO als <eid>.json -> Start haengt nicht (< 10 s)', not haengt_)
            z_ = tor6e.zustand()
            ck('Nacharbeit Neustart: Zugang als Escape (state, Attribut verschachtelt, Schluessel), FIFO, Ordner -> nicht wiederhergestellt (5), '
               'je eine FEHLER-Zeile, letzter_fehler', sorted(tor6e.overlay) == ['sensor.pruef_ov'] and z_['overlay']['zaehler']['nicht_wiederhergestellt'] == 5
               and z_['zaehler']['fehler'] == 5 and 'verworfen' in (z_['letzter_fehler'] or {}).get('grund', '')
               and all(any(' FEHLER START /ablage/sensor.pruef_%s.json ' % k_ in z for z in logz) for k_ in ('tesc', 'tatt', 'tkey', 'fifo', 'dir')),
               (sorted(tor6e.overlay), z_['overlay']['zaehler'], z_['zaehler']['fehler']))
            sieh = neu()
            r_ = ov_q(tor6e, 'GET', '/api/states/sensor.pruef_tesc')
            ck('Nacharbeit Neustart: GET der verworfenen eid geht an HA, Zugang nie unten', r_[0] == 404 and len(sieh()) == 1 and echt.encode() not in r_[2])
            ck('Nacharbeit Neustart: Zugang in keinem Log', not any(echt in z for z in logz))
        finally:
            if tor6e._server:
                tor6e.stop()
        tor6z = Tor('http://127.0.0.1:%d' % at.port, echt, ab6, 0, 0, '127.0.0.1', zeitlimit=2, log=logz.append, overlay=False).start()
        try:
            sieh = neu()
            st, h, b = ov_q(tor6z, 'GET', '/api/states/sensor.pruef_ov')
            ck('V2 Neustart ohne Overlay: nichts wiederhergestellt (wie V1), GET = HA', st == 404 and len(sieh()) == 1 and tor6z.zustand()['ablage'] == []
               and tor6z.zustand()['overlay']['eids'] == {})
            ov_q(tor6z, 'POST', '/api/states/sensor.pruef_ov', b'{"state": "neu"}')
            ck('V2 ohne Overlay: neuer Ablage-Satz ohne Overlay-Teil (Form V1)', 'overlay' not in json.load(open(os.path.join(ab6, 'sensor.pruef_ov.json'))))
        finally:
            tor6z.stop()
        # -- Grenzen der Ablage gelten fuer das Overlay
        tor7 = Tor('http://127.0.0.1:%d' % at.port, echt, os.path.join(td, 'ablage7'), 0, 0, '127.0.0.1', zeitlimit=2, log=logz.append).start()
        try:
            tor7.max_eids, tor7.max_summe = 2, 4000
            r_ = [ov_q(tor7, 'POST', '/api/states/sensor.pruef_g%d' % i, b'{"state": "1"}')[0] for i in range(3)]
            sieh = neu()
            st, h, b = ov_q(tor7, 'GET', '/api/states/sensor.pruef_g2')
            ck('V2 Grenze eids: 3. eid 507, nicht im Overlay, GET = HA, Grund Ablage voll', r_ == [200, 200, 507] and sorted(tor7.overlay) == ['sensor.pruef_g0', 'sensor.pruef_g1']
               and st == 404 and len(sieh()) == 1 and (tor7.ov_letzte_abweisung or {}).get('grund') == 'Ablage voll')
            gross = json.dumps({'state': '2', 'attributes': {'p': 'a' * 5000}}).encode()
            st = ov_q(tor7, 'POST', '/api/states/sensor.pruef_g0', gross)[0]
            ck('V2 Grenze Summe: 507, der bisherige Overlay-Stand bleibt', st == 507 and ov_get(tor7, 'sensor.pruef_g0')['state'] == '1')
        finally:
            tor7.stop()
        # -- Spiegel-Pruefung auch fuer Overlay-Antworten (ein Skript, das den Zugang kennte, bekaeme ihn nie zurueck)
        tor8 = Tor('http://127.0.0.1:%d' % at.port, echt, os.path.join(td, 'ablage8'), 0, 0, '127.0.0.1', zeitlimit=2, log=logz.append).start()
        try:
            _anfrage(tor8.port, 'POST', '/api/states/sensor.pruef_sp', json.dumps({'state': '1', 'attributes': {'x': echt}}).encode())
            f0 = tor8.zaehler['fehler']
            r1 = ov_q(tor8, 'GET', '/api/states/sensor.pruef_sp')
            r2 = ov_q(tor8, 'GET', '/api/states')
            ck('V2 Spiegel: Overlay mit dem Zugang -> GET einzeln und Liste 502 fester Text, gezaehlt', r1[0] == r2[0] == 502
               and json.loads(r1[2]).get('message') == SPIEGEL_TEXT and tor8.zaehler['fehler'] == f0 + 2)
            # Nacharbeit (2): /lesetor/ablage/<eid> mit derselben Spiegel-Pruefung (Auskunfts-Lauscher und Tor-Port; auch ohne Overlay = V1-Tor)
            _anfrage(P, 'POST', '/api/states/sensor.pruef_spv1', json.dumps({'state': '1', 'attributes': {'x': [echt]}}).encode())
            f0, f0v = tor8.zaehler['fehler'], tor.zaehler['fehler']
            r3 = [_anfrage(t_.port_auskunft if a_ else t_.port, 'GET', '/lesetor/ablage/' + e_) for t_, e_ in ((tor8, 'sensor.pruef_sp'), (tor, 'sensor.pruef_spv1'))
                  for a_ in (True, False)]
            antworten.extend(r3)
            ck('Nacharbeit Spiegel: /lesetor/ablage/<eid> mit dem Zugang -> 502 fester Text, gezaehlt (Overlay-Tor und Tor ohne Overlay, je Port)',
               [x[0] for x in r3] == [502] * 4 and all(json.loads(x[2]).get('message') == SPIEGEL_TEXT for x in r3)
               and tor8.zaehler['fehler'] == f0 + 2 and tor.zaehler['fehler'] == f0v + 2, [x[0] for x in r3])
        finally:
            tor8.stop()
        tor8b = Tor('http://127.0.0.1:%d' % at.port, echt, os.path.join(td, 'ablage8'), 0, 0, '127.0.0.1', zeitlimit=2, log=logz.append).start()
        try:
            ck('V2 Spiegel: ein Satz mit dem Zugang wird beim Neustart nicht wiederhergestellt', tor8b.overlay == {} and tor8b.ov_zaehler['nicht_wiederhergestellt'] == 1)
        finally:
            tor8b.stop()
        # ================= V2 Nacharbeit WS_LESEN_V1: WebSocket nur fuer die Freigabeliste, Zugang nur oben, Spiegel
        at.ws_zugang = echt
        tor9 = Tor('http://127.0.0.1:%d/core' % at.port, echt, os.path.join(td, 'ablage9'), 0, 0, '127.0.0.1', zeitlimit=3, log=logz.append).start()
        u9 = urllib.parse.urlsplit('http://127.0.0.1:%d' % tor9.port)
        ws_unten = []

        def ws_get(c_):
            r_ = c_.lesen_roh()
            ws_unten.append(r_)
            antworten.append((0, {}, r_))
            return json.loads(r_)
        try:
            n0 = len(at.ws_log)
            c = WsOben(u9, '', 'PLATZHALTER-ws-skript-' + 'p' * 16, 5)
            ws_unten += [c.auth_required, c.auth_ok]
            L = at.ws_log[n0:]
            ck('WS Handschlag: Skript bekommt auth_required/auth_ok von HA (ha_version), oben /core/api/websocket',
               json.loads(c.auth_required).get('ha_version') == 'pruef' and json.loads(c.auth_ok).get('type') == 'auth_ok'
               and L and L[0][0] == 'verbunden' and L[0][1] == '/core/api/websocket')
            ck('WS oben: Anmeldung mit dem echten Zugang, nie dem des Skripts; Handschlag oben ohne Authorization und ohne Kopf des Skripts',
               len(L) >= 2 and L[1][1] == {'type': 'auth', 'access_token': echt} and 'PLATZHALTER' not in json.dumps([x[1] for x in at.ws_log])
               and set(L[0][2]) == {'host', 'upgrade', 'connection', 'sec-websocket-key', 'sec-websocket-version'}, L[:2])
            n0 = len(at.ws_log)
            c.senden({'id': 1, 'type': 'energy/solar_forecast'})
            r1 = ws_get(c)
            c.senden({'id': 2, 'type': 'recorder/statistics_during_period', 'statistic_ids': ['sensor.pruef_da'], 'period': 'hour', 'start_time': 'x'})
            r2 = ws_get(c)
            L = [x for x in at.ws_log[n0:] if x[0] == 'befehl']
            ck('WS freigegeben: energy/solar_forecast und recorder/statistics_during_period durch (Ergebnis mit derselben id, trotz fremder '
               'Nachricht, Ping und Fragmenten oben)', r1.get('id') == 1 and r1.get('success') is True and 'pruef_eintrag' in r1.get('result', {})
               and r2.get('id') == 2 and r2.get('result', {}).get('sensor.pruef_da', [{}])[0].get('mean') == 512.5 and len(L) == 2, (r1, r2))
            ck('WS oben: Befehl unveraendert im Inhalt (id, type, Parameter)', L and L[1][1] == {'id': 2, 'type': 'recorder/statistics_during_period',
               'statistic_ids': ['sensor.pruef_da'], 'period': 'hour', 'start_time': 'x'})
            g0, n0 = tor9.zaehler['gesperrt'], len(at.ws_log)
            verboten = ['call_service', 'subscribe_events', 'subscribe_trigger', 'subscribe_entities', 'config/entity_registry/update', 'auth',
                        'ping', 'execute_script', 'fire_event', 'energy/solar_forecastx', 'ENERGY/solar_forecast', 'recorder/import_statistics',
                        'render_template', 'get_states']
            gut = 0
            for i_, typ_ in enumerate(verboten, start=10):
                c.senden({'id': i_, 'type': typ_, 'domain': 'light', 'service': 'turn_on'})
                r_ = ws_get(c)
                gut += r_.get('id') == i_ and r_.get('success') is False and r_.get('error', {}).get('code') == 'unauthorized'
            c.senden({'id': 40, 'type': None})
            r_ = ws_get(c)
            gut += r_.get('success') is False
            ws_senden(c.s, b'{"id": 41, "type": "energy/solar_forecast", "type": "call_service"}', 1, True)
            r_ = ws_get(c)
            gut += r_.get('id') == 41 and r_.get('success') is False
            ck('WS gesperrt: %d Befehle ausserhalb der Liste (subscribe_*, Dienste, Schreiben, Vorlage, doppelter Schluessel) -> unauthorized, '
               'nichts oben, je gezaehlt' % (len(verboten) + 2), gut == len(verboten) + 2 and len(at.ws_log) == n0
               and tor9.zaehler['gesperrt'] == g0 + len(verboten) + 2 and tor9.zustand()['ws']['gesperrt'] == len(verboten) + 2, (gut, len(at.ws_log) - n0))
            ck('WS gesperrt: eine Log-Zeile je Sperre mit dem Befehlstyp', any(z.endswith(' SPERRE WS /api/websocket call_service') for z in logz))
            f0 = tor9.zaehler['fehler']
            c.senden({'id': 50, 'type': 'recorder/statistics_during_period', 'statistic_ids': ['sensor.pruef_spiegel']})
            r_ = ws_get(c)
            ck('WS Spiegel: Antwort von HA mit dem Zugang -> Fehlerergebnis mit festem Text, gezaehlt, Zugang nicht unten',
               r_.get('id') == 50 and r_.get('success') is False and r_.get('error', {}).get('message') == SPIEGEL_TEXT and tor9.zaehler['fehler'] == f0 + 1
               and echt.encode() not in ws_unten[-1])
            ws_senden(c.s, b'x', 9, True)
            p_ = _ws_genau(c.s, 2)
            _ws_genau(c.s, p_[1] & 0x7F)
            ck('WS Ping des Skripts -> Pong', p_[0] == 0x8A)
            roh_ = json.dumps({'id': 51, 'type': 'energy/solar_forecast'}).encode()
            m_ = os.urandom(4)
            c.s.sendall(bytes([0x01, 0x80 | 10]) + m_ + _ws_maske(roh_[:10], m_))
            c.s.sendall(bytes([0x80, 0x80 | (len(roh_) - 10)]) + m_ + _ws_maske(roh_[10:], m_))
            r_ = ws_get(c)
            ck('WS Nachricht des Skripts in zwei Fragmenten: zusammengesetzt, durch', r_.get('id') == 51 and r_.get('success') is True)
            z9 = tor9.zustand()['ws']
            ck('WS Auskunft: Fassung, Liste, Sitzungen, Befehle, gesperrt', z9['fassung'] == WS_FASSUNG and z9['erlaubt'] == list(WS_LESEN)
               and z9['sitzungen'] == 1 and z9['befehle'] == 3 and z9['letzter']['typ'] == 'energy/solar_forecast', z9)
            c.senden({'type': 'energy/solar_forecast'})
            r_ = ws_get(c)
            try:
                ende_ = ws_lesen(c.s, client=True)[0]
            except (WsFehler, OSError):
                ende_ = 'zu'
            ck('WS Nachricht ohne id: Fehler, Sitzung endet', r_.get('success') is False and r_.get('error', {}).get('code') == 'invalid_format' and ende_ in (8, 'zu'))
            c.zu()
            # Fehlverhalten des Skripts beendet nur seine Sitzung
            for was_, rahmen_ in (('unmaskiert', bytes([0x81, 2]) + b'{}'), ('binaer', bytes([0x82, 0x82]) + b'\x00\x00\x00\x00{}'),
                                  ('RSV gesetzt', bytes([0xC1, 0x82]) + b'\x00\x00\x00\x00{}')):
                c2 = WsOben(u9, '', 'PLATZHALTER-ws-skript-' + 'p' * 16, 5)
                f0 = tor9.ws['fehler']
                c2.s.sendall(rahmen_)
                try:
                    zu_ = c2.s.recv(10) == b''
                except OSError:
                    zu_ = True
                time.sleep(0.1)
                ck('WS Rahmen %s vom Skript: Sitzung beendet, gezaehlt' % was_, zu_ and tor9.ws['fehler'] == f0 + 1)
                c2.zu()
            # Handschlag-Fehler: nichts oben
            n0 = len(at.ws_log)
            k_ = base64.b64encode(os.urandom(16)).decode()
            for was_, anf_ in (('ohne Key', 'GET /api/websocket HTTP/1.1\r\nHost: x\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Version: 13\r\n\r\n'),
                               ('Version 8', 'GET /api/websocket HTTP/1.1\r\nHost: x\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: %s\r\n'
                                'Sec-WebSocket-Version: 8\r\n\r\n' % k_),
                               ('Upgrade h2c', 'GET /api/websocket HTTP/1.1\r\nHost: x\r\nUpgrade: h2c\r\nConnection: Upgrade\r\nSec-WebSocket-Key: %s\r\n'
                                'Sec-WebSocket-Version: 13\r\n\r\n' % k_),
                               ('mit Query', 'GET /api/websocket?x=1 HTTP/1.1\r\nHost: x\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: %s\r\n'
                                'Sec-WebSocket-Version: 13\r\n\r\n' % k_),
                               ('POST', 'POST /api/websocket HTTP/1.1\r\nHost: x\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: %s\r\n'
                                'Sec-WebSocket-Version: 13\r\nContent-Length: 0\r\n\r\n' % k_),
                               ('anderer Pfad', 'GET /api/websocketx HTTP/1.1\r\nHost: x\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: %s\r\n'
                                'Sec-WebSocket-Version: 13\r\n\r\n' % k_),
                               ('ohne Upgrade', 'GET /api/websocket HTTP/1.1\r\nHost: x\r\nSec-WebSocket-Key: %s\r\nSec-WebSocket-Version: 13\r\n\r\n' % k_)):
                st, h, b = _roh(tor9.port, anf_.encode())
                ck('WS Handschlag %s: 403, kein WebSocket, nichts oben' % was_, st == 403 and len(at.ws_log) == n0, st)
            st, h, b = _roh(tor9.port_auskunft, ('GET /api/websocket HTTP/1.1\r\nHost: x\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: %s\r\n'
                                                 'Sec-WebSocket-Version: 13\r\n\r\n' % k_).encode())
            ck('WS am Auskunfts-Lauscher: 404, nichts oben', st == 404 and len(at.ws_log) == n0)
            at.ws_zugang = 'anders-' + 'z' * 30
            f0 = tor9.ws['fehler']
            st, h, b = _roh(tor9.port, ('GET /api/websocket HTTP/1.1\r\nHost: x\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: %s\r\n'
                                        'Sec-WebSocket-Version: 13\r\n\r\n' % k_).encode())
            ck('WS oben Anmeldung abgelehnt: 502 vor dem Handschlag (kein 101), gezaehlt', st == 502 and tor9.ws['fehler'] == f0 + 1 and b'101' not in b[:20])
            at.ws_zugang = echt
        finally:
            tor9.stop()
        tor9b = Tor('http://127.0.0.1:%d/core' % tport, echt, os.path.join(td, 'ablage9b'), 0, 0, '127.0.0.1', zeitlimit=2, log=logz.append).start()
        try:
            st, h, b = _roh(tor9b.port, ('GET /api/websocket HTTP/1.1\r\nHost: x\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: %s\r\n'
                                         'Sec-WebSocket-Version: 13\r\n\r\n' % base64.b64encode(os.urandom(16)).decode()).encode())
            ck('WS HA tot: 502, gezaehlt', st == 502 and tor9b.ws['fehler'] == 1)
        finally:
            tor9b.stop()
        ck('WS: der Zugang in keiner Nachricht an das Skript (%d)' % len(ws_unten), len(ws_unten) >= 20 and not any(echt.encode() in x for x in ws_unten))

        # ================= V2 Nacharbeit VERFALL_V1: Kopf X-Lesetor-Verfall-S, Form wie HA bei abgelaufenem MQTT-Sensor
        ab10 = os.path.join(td, 'ablage10')
        tor10 = Tor('http://127.0.0.1:%d' % at.port, echt, ab10, 0, 0, '127.0.0.1', zeitlimit=2, log=logz.append).start()
        attr10 = {'x': 1, 'friendly_name': 'F', 'icon': 'mdi:x', 'unit_of_measurement': 'kW', 'device_class': 'power', 'state_class': 'measurement',
                  'last_reset': None, 'stand': 's'}
        body10 = json.dumps({'state': '21.5', 'attributes': attr10}).encode()
        try:
            def vpost(eid_, body_, s_=None):
                return ov_q(tor10, 'POST', '/api/states/' + eid_, body_, {VERFALL_KOPF: s_} if s_ is not None else None)
            vpost('sensor.pruef_vf', body10, '1')
            j0 = ov_get(tor10, 'sensor.pruef_vf')
            e0 = tor10.zustand()['overlay']['eids']['sensor.pruef_vf']
            ck('Verfall vor Ablauf: Zustand wie abgelegt, Auskunft verfall_s 1, nicht verfallen', j0['state'] == '21.5' and j0['attributes'] == attr10
               and e0['verfall_s'] == 1 and e0['verfallen'] is False)
            t_post = dt.datetime.fromisoformat(j0['last_reported']).timestamp()
            time.sleep(max(0.0, t_post + 1.05 - time.time()))
            sieh = neu()
            st, h, b = ov_q(tor10, 'GET', '/api/states/sensor.pruef_vf')
            j1 = json.loads(b)
            ck('Verfall nach Ablauf: state unavailable, nichts an HA', st == 200 and j1['state'] == 'unavailable' and sieh() == [])
            ck('Verfall: Attribute wie HA (nur state_class, unit, device_class, icon, friendly_name in dieser Reihenfolge; x, stand, last_reset weg)',
               list(j1['attributes'].items()) == [('state_class', 'measurement'), ('unit_of_measurement', 'kW'), ('device_class', 'power'), ('icon', 'mdi:x'),
                                                  ('friendly_name', 'F')], j1['attributes'])
            ck('Verfall: Zeiten = POST + 1 s (alle drei), context neu, Form wie HA', j1['last_changed'] == j1['last_updated'] == j1['last_reported']
               == iso_utc(t_post + 1) and j1['context']['id'] != j0['context']['id'] and list(j1) == list(HA_FELDER) and b == ha_bytes(j1))
            e1 = tor10.zustand()['overlay']['eids']['sensor.pruef_vf']
            st, h, bl = ov_q(tor10, 'GET', '/api/states')
            ck('Verfall: Liste und Auskunft zeigen die verfallene Form (md5 = ausgelieferte Bytes, verfallen)', b in bl
               and e1['md5'] == hashlib.md5(b).hexdigest() and e1['verfallen'] is True and e1['verfall_ab'] == iso_utc(t_post + 1))
            vpost('sensor.pruef_vf', body10, '100')
            j2 = ov_get(tor10, 'sensor.pruef_vf')
            ck('Verfall: neuer POST nach Ablauf mit altem Wert -> state zurueck, last_changed neu (Wechsel von unavailable, wie HA)',
               j2['state'] == '21.5' and j2['attributes'] == attr10 and j2['last_changed'] == j2['last_reported'] and j2['last_changed'] > j1['last_changed'])
            vpost('sensor.pruef_vf2', body10, '2')
            time.sleep(1.2)
            vpost('sensor.pruef_vf2', body10, '2')
            t2 = dt.datetime.fromisoformat(ov_get(tor10, 'sensor.pruef_vf2')['last_reported']).timestamp()
            time.sleep(1.2)
            j3 = ov_get(tor10, 'sensor.pruef_vf2')
            ck('Verfall: jeder POST stellt den Ablauf neu (wie jede MQTT-Nachricht)', j3['state'] == '21.5'
               and tor10.zustand()['overlay']['eids']['sensor.pruef_vf2']['verfall_ab'] == iso_utc(t2 + 2))
            vpost('sensor.pruef_vf3', body10, '1')
            vpost('sensor.pruef_vf3', body10)
            vpost('sensor.pruef_vf4', body10, '0')
            vpost('sensor.pruef_vf5', b'{"state": "unavailable", "attributes": {"friendly_name": "G", "x": 2}}', '1')
            j5a = ov_get(tor10, 'sensor.pruef_vf5')
            time.sleep(1.2)
            j5 = ov_get(tor10, 'sensor.pruef_vf5')
            ck('Verfall: ohne Kopf und mit 0 kein Verfall', ov_get(tor10, 'sensor.pruef_vf3')['state'] == '21.5' and ov_get(tor10, 'sensor.pruef_vf4')['state'] == '21.5'
               and tor10.zustand()['overlay']['eids']['sensor.pruef_vf3']['verfall_s'] is None)
            ck('Verfall eines schon unavailable abgelegten Zustands: last_changed bleibt, Attribute gekuerzt (wie HA)', j5['state'] == 'unavailable'
               and j5['last_changed'] == j5a['last_changed'] and j5['attributes'] == {'friendly_name': 'G'} and j5['last_updated'] > j5a['last_updated'])
            # Nacharbeit (4): unbrauchbarer Kopf -> 400 mit klarer Meldung, nichts abgelegt (weder Overlay noch Ablage), auch wenn die eid schon
            #   ein Overlay hat (vorher: 200 und still der alte Stand)
            vpost('sensor.pruef_vfa', body10, '5')
            m_vfa = tor10.zustand()['overlay']['eids']['sensor.pruef_vfa']['md5']
            d_vfa = open(os.path.join(ab10, 'sensor.pruef_vfa.json'), 'rb').read()
            for kopf_ in ('abc', '-1', '1.5', '12345678', ' ', '', '1e3', '+5', '0x10', '5 5'):
                for e_ in ('sensor.pruef_vfk', 'sensor.pruef_vfa'):
                    n0, f0 = tor10.ov_zaehler['nicht_uebernommen'], tor10.zaehler['fehler']
                    r_ = vpost(e_, json.dumps({'state': 'neu', 'attributes': {}}).encode(), kopf_)
                    la_ = tor10.zustand()['overlay']['letzte_abweisung'] or {}
                    ck('Nacharbeit Verfall-Kopf %r an %s: 400 mit Meldung, nichts abgelegt, Overlay/Ablage-Datei unveraendert, Grund' % (kopf_, e_[13:]),
                       r_[0] == 400 and VERFALL_KOPF in json.loads(r_[2]).get('message', '') and 'sensor.pruef_vfk' not in tor10.overlay
                       and 'sensor.pruef_vfk' not in tor10.ablage and not os.path.exists(os.path.join(ab10, 'sensor.pruef_vfk.json'))
                       and tor10.zustand()['overlay']['eids']['sensor.pruef_vfa']['md5'] == m_vfa
                       and open(os.path.join(ab10, 'sensor.pruef_vfa.json'), 'rb').read() == d_vfa
                       and tor10.ov_zaehler['nicht_uebernommen'] == n0 + 1 and tor10.zaehler['fehler'] == f0 + 1 and VERFALL_KOPF in la_.get('grund', ''),
                       (r_[0], r_[2][:80], la_))
            st, h, b = _roh(tor10.port, ('POST /api/states/sensor.pruef_vfk HTTP/1.1\r\nHost: x\r\nContent-Type: application/json\r\n%s: 5\r\n%s: 5\r\n'
                                         'Content-Length: 15\r\n\r\n{"state": "d2"}' % (VERFALL_KOPF, VERFALL_KOPF)).encode())
            ck('Nacharbeit Verfall-Kopf doppelt: 400, nichts abgelegt', st == 400 and 'sensor.pruef_vfk' not in tor10.ablage, st)
            r_ = vpost('sensor.pruef_vfg', body10, '9999999')
            ck('Nacharbeit Verfall-Kopf 9999999 (Obergrenze) bleibt gueltig', r_[0] == 200
               and tor10.zustand()['overlay']['eids']['sensor.pruef_vfg']['verfall_s'] == 9999999)
            vor_vf = {e_: ov_q(tor10, 'GET', '/api/states/' + e_)[2] for e_ in ('sensor.pruef_vf', 'sensor.pruef_vf5')}
            rec_ = json.load(open(os.path.join(ab10, 'sensor.pruef_vf5.json')))
            ck('Verfall: Ablage-Satz traegt verfall {s, ab, zustand}', set(rec_.get('verfall', {})) == {'s', 'ab', 'zustand'} and rec_['verfall']['s'] == 1)
        finally:
            tor10.stop()
        kaputt_vf = json.load(open(os.path.join(ab10, 'sensor.pruef_vf5.json')))
        kaputt_vf['eid'] = kaputt_vf['overlay']['entity_id'] = kaputt_vf['verfall']['zustand']['entity_id'] = 'sensor.pruef_vfx'
        kaputt_vf['verfall']['zustand']['state'] = 'an'
        with open(os.path.join(ab10, 'sensor.pruef_vfx.json'), 'w') as f_:
            json.dump(kaputt_vf, f_)
        tor10b = Tor('http://127.0.0.1:%d' % at.port, echt, ab10, 0, 0, '127.0.0.1', zeitlimit=2, log=logz.append).start()
        try:
            nach_vf = {e_: ov_q(tor10b, 'GET', '/api/states/' + e_)[2] for e_ in vor_vf}
            e_ = tor10b.zustand()['overlay']['eids']
            ck('Verfall nach Neustart: verfallene Form byte-gleich, laufender Verfall (100 s) mit demselben Ablauf, noch nicht verfallen',
               nach_vf == vor_vf and e_['sensor.pruef_vf']['verfall_s'] == 100 and e_['sensor.pruef_vf']['verfallen'] is False
               and e_['sensor.pruef_vf5']['verfallen'] is True, ([k_ for k_ in vor_vf if nach_vf.get(k_) != vor_vf[k_]], [z for z in logz if 'WIEDERHERGESTELLT' in z][-3:],
                                                                 {k_: e_.get(k_) for k_ in vor_vf}))
            ck('Verfall nach Neustart: Satz mit unbrauchbarem Verfall-Teil nicht wiederhergestellt', 'sensor.pruef_vfx' not in tor10b.overlay)
        finally:
            tor10b.stop()
        tor10c = Tor('http://127.0.0.1:%d' % at.port, echt, os.path.join(td, 'ablage10c'), 0, 0, '127.0.0.1', zeitlimit=2, log=logz.append,
                     overlay=False).start()
        try:
            ov_q(tor10c, 'POST', '/api/states/sensor.pruef_vf', body10, {VERFALL_KOPF: '1'})
            ck('Nacharbeit Verfall-Kopf unbrauchbar ohne Overlay: 200 und abgelegt wie V1 (Kopf ohne Wirkung)',
               ov_q(tor10c, 'POST', '/api/states/sensor.pruef_vfk', body10, {VERFALL_KOPF: 'abc'})[0] == 200 and 'sensor.pruef_vfk' in tor10c.ablage)
            ck('Verfall ohne Overlay: Kopf ohne Wirkung, Ablage-Satz wie V1', set(json.load(open(os.path.join(td, 'ablage10c', 'sensor.pruef_vf.json'))))
               <= {'eid', 'state', 'attributes', 'zeit', 'von'})
        finally:
            tor10c.stop()
        # -- gesamt: oben kam nie etwas anderes an als GET und POST .../api/template
        ck('Attrappe gesamt (%d Anfragen): nur GET und POST /api/template' % len(at.log),
           all(x['m'] == 'GET' or (x['m'] == 'POST' and x['p'] in ('/api/template', '/core/api/template')) for x in at.log))
        wsh = [x for x in at.log if x['p'].endswith('/api/websocket')]
        ck('Attrappe gesamt: nie das Platzhalter-Token, immer der echte Zugang (REST im Kopf; WS-Handschlag ohne Kopf, Zugang nur in auth: %d)' % len(wsh),
           all(x['k'].get('authorization') == 'Bearer ' + echt and 'PLATZHALTER' not in json.dumps(x['k']) for x in at.log if x not in wsh)
           and len(wsh) >= 5 and all('authorization' not in x['k'] for x in wsh))
        st, h, b = q('GET', '/lesetor/zustand')
        antworten.append((st, h, b))
        tor.stop()

        # ---- V3 EVCC_LESEN_V1 im Prozess (evcc-Attrappe; Frist 0,5 s statt 10)
        tor_e = Tor('http://127.0.0.1:%d/' % at.port, echt, os.path.join(td, 'ablage_e'), 0, 0, '127.0.0.1', zeitlimit=2, log=logz.append,
                    evcc='http://127.0.0.1:%d' % ev.port, evcc_port=0).start()
        try:
            tor_e.evcc_frist = 0.5
            PE = tor_e.evcc['port']
            ck('V3 evcc: dritter Lauscher nur auf 127.0.0.1, Auskunft an/port', len(tor_e._server) == 3 and tor_e._server[2].server_address[0] == '127.0.0.1'
               and tor_e.zustand()['evcc']['an'] is True and tor_e.zustand()['evcc']['port'] == PE and PE not in (tor_e.port, tor_e.port_auskunft))

            def qe(m, p, body=None, kopf=None, modus='ok'):
                ev.modus = modus
                n_ = len(ev.log)
                r = _anfrage(PE, m, p, body, kopf)
                antworten.append(r)
                return r, ev.log[n_:]
            (st, h, b), L = qe('GET', '/api/state')
            ck('V3 evcc GET /api/state: 200, Koerper byte-gleich, Content-Type application/json', st == 200 and b == _EvccAttrappe.KOERPER
               and h.get('content-type') == 'application/json', (st, h.get('content-type')))
            ck('V3 evcc oben: genau 1 GET /api/state, nur feste Koepfe (kein Authorization, kein Platzhalter), kein Koerper', len(L) == 1
               and L[0]['m'] == 'GET' and L[0]['p'] == '/api/state' and set(L[0]['k']) <= {'host', 'accept', 'accept-encoding', 'connection'}
               and 'PLATZHALTER' not in json.dumps(L[0]['k']) and echt not in json.dumps(L[0]['k']) and L[0]['b'] == b'', L[:1])
            (st, h, b), L = qe('GET', '/api/state?jq=x&a=1', kopf={'X-Eigen': 'k', 'Accept': 'text/html', 'Cookie': 'c=1'})
            ck('V3 evcc GET mit Query und eigenen Koepfen: durch, oben ohne Query und ohne die Koepfe', st == 200 and len(L) == 1 and L[0]['p'] == '/api/state'
               and 'x-eigen' not in L[0]['k'] and 'cookie' not in L[0]['k'] and L[0]['k'].get('accept') == 'application/json', L[:1])
            (st, h, b), L = qe('GET', '/api/state', modus='500')
            ck('V3 evcc 500 von oben: Status und Koerper unveraendert', st == 500 and b == b'evcc: interner Fehler' and len(L) == 1)
            (st, h, b), L = qe('GET', '/api/state', modus='chunk')
            ck('V3 evcc chunked: zusammengesetzt', st == 200 and b == b'{"a": 1}')
            (st, h, b), L = qe('GET', '/api/state', modus='genau')
            ck('V3 evcc Antwort genau 2 MB: durch', st == 200 and len(b) == MAX_EVCC)
            z0 = tor_e.zustand()['evcc']
            for md_, wort_ in (('gross', 'groesser'), ('grossoffen', 'groesser'), ('gzip', 'komprimiert'), ('kurz', 'abgeschnitten'), ('langsam', 'Zeitablauf'),
                               ('tropf', 'Zeitablauf'), ('spiegel', 'verworfen'), ('kopftropf', 'Zeitablauf'), ('kaputt', 'unbrauchbar')):
                t_ = time.time()
                (st, h, b), L = qe('GET', '/api/state', modus=md_)
                ck('V3 evcc %s: 502 mit Grund (%s), %.1f s, ohne evcc-Host:Port' % (md_, wort_, time.time() - t_), st == 502 and wort_.encode() in b
                   and echt.encode() not in b and (':%d' % ev.port).encode() not in b and len(L) == 1 and time.time() - t_ < 1.4, (st, b[:120]))
            z1 = tor_e.zustand()['evcc']
            ck('V3 evcc Auskunft: anfragen/fehler gezaehlt, letzter {zeit, status 502, ms, grund}', z1['anfragen'] - z0['anfragen'] == 9
               and z1['fehler'] - z0['fehler'] == 9 and z1['letzter']['status'] == 502 and isinstance(z1['letzter']['ms'], int)
               and 'unbrauchbar' in z1['letzter']['grund'] and z0['fehler'] == 0 and z0['anfragen'] == 5, (z0, z1))
            gs0, gg0 = tor_e.zustand()['zaehler']['gesperrt'], z1['gesperrt']
            sperr = [('POST', '/api/state', b'{}', None), ('POST', '/api/state', None, None), ('PUT', '/api/state', b'{}', None),
                     ('PUT', '/api/state', None, None), ('DELETE', '/api/state', None, None),
                     ('HEAD', '/api/state', None, None), ('PATCH', '/api/state', b'{}', None), ('OPTIONS', '/api/state', None, None),
                     ('CONNECT', '127.0.0.1:1', None, None), ('get', '/api/state', None, None), ('GET', '/api/state/', None, None),
                     ('GET', '/api/state/x', None, None), ('GET', '/api/statex', None, None), ('GET', '/API/state', None, None),
                     ('GET', '//api/state', None, None), ('GET', '/api/state#x', None, None), ('GET', 'http://127.0.0.1/api/state', None, None),
                     ('GET', '/api/../api/state', None, None), ('GET', '/api/%73tate', None, None), ('GET', '/api/', None, None),
                     ('GET', '/', None, None), ('GET', '/api/loadpoints/1/mode/now', None, None), ('POST', '/api/loadpoints/1/mode/now', b'', None),
                     ('GET', '/lesetor/zustand', None, None), ('GET', '/api/websocket', None, {'Upgrade': 'websocket', 'Connection': 'Upgrade'}),
                     ('GET', '/api/state', None, {'Upgrade': 'websocket', 'Connection': 'Upgrade'}),
                     ('GET', '/api/state', None, {'Transfer-Encoding': 'chunked'}), ('GET', '/api/state', b'abcde', None)]
            erg = []
            for m_, p_, b_, k_ in sperr:
                (st, h, b), L = qe(m_, p_, b_, k_)
                erg.append((m_, p_, st, len(L)))
            ck('V3 evcc gesperrt: %d Anfragen (andere Methoden, Pfade, Upgrade, Transfer-Encoding, Koerper) -> 403, oben nichts' % len(sperr),
               all(x[2] == 403 and x[3] == 0 for x in erg), [x for x in erg if x[2] != 403 or x[3]][:3])
            n_ = len(ev.log)
            (st, h, b), L = qe('GET', '/api/state', kopf={'X-A': 'a\r\n b'})
            st9, h9, b9 = _roh(PE, b'GET /api/state\r\n\r\n')
            st8 = _roh(PE, b'GET /api/state HTTP/1.1\r\nHost: x\r\nContent-Length: 0\r\nContent-Length: 5\r\n\r\nabcde')[0]
            ck('V3 evcc kaputter Kopf, HTTP/0.9: 403; doppeltes Content-Length: 400; oben nichts', st == 403 and st9 == 403 and st8 == 400
               and len(ev.log) == n_, (st, st9, st8))
            z2 = tor_e.zustand()
            ck('V3 evcc Sperren gezaehlt: evcc.gesperrt und zaehler.gesperrt je +%d, letzte_sperre ohne Query' % (len(sperr) + 3),
               z2['evcc']['gesperrt'] - gg0 == len(sperr) + 3 and z2['zaehler']['gesperrt'] - gs0 == len(sperr) + 3, (z2['evcc'], z2['zaehler']))
            ck('V3 evcc Log: je Sperre eine Zeile "(evcc)", je Fehler "FEHLER EVCC"', sum(1 for z in logz if z.endswith(' (evcc)')) == len(sperr) + 3
               and sum(1 for z in logz if ' FEHLER EVCC GET /api/state ' in z) == 9)
            st, h, b = _anfrage(tor_e.port, 'GET', '/api/state')
            ck('V3 evcc: am Tor-Port bleibt /api/state gesperrt (Regel wie V2)', st == 403)
            with tempfile.TemporaryDirectory() as tg:   # KEIN_AUTO_V1
                tor_e.evcc_geraete = os.path.join(tg, 'g.json')
                b0 = qe('GET', '/api/state')[0][2]
                with open(tor_e.evcc_geraete, 'w') as f:
                    f.write('{"geraete": {"db:2": {}}, "ladepunkte_aus": ["Hof"]}')
                alt_, _EvccAttrappe.KOERPER = _EvccAttrappe.KOERPER, b'{"loadpoints": [{"vehicleName": "db:2", "connected": true}, {"title": "Hof"}], "vehicles": {"db:1": {}, "db:2": {}}}'
                try:
                    (st, h, b), L = qe('GET', '/api/state')
                finally:
                    _EvccAttrappe.KOERPER, tor_e.evcc_geraete = alt_, None
                ck('KEIN_AUTO_V1: ohne Wahl unveraendert, mit Wahl steckt dort kein Auto', b0 == alt_ and st == 200
                   and json.loads(b)['loadpoints'][0]['connected'] is False and json.loads(b)['loadpoints'][1] == {'title': 'Hof', 'esAus': True, 'chargerFeatureIntegratedDevice': True} and json.loads(b)['vehicles'] == {'db:1': {}}, (b0, b))
            ev.modus = 'ok'
            ezu = json.dumps(tor_e.zustand())
            ck('V3 evcc: die URL nie in Auskunft oder Log', (':%d' % ev.port) not in ezu and not any((':%d' % ev.port) in z for z in logz))
            ck('V3 schutz im Prozess: dumpable true (hier nicht gesetzt), zugang_weg null', tor_e.zustand()['schutz'] == {'dumpable': True, 'zugang_weg': None},
               tor_e.zustand()['schutz'])
        finally:
            tor_e.stop()
        try:
            _anfrage(PE, 'GET', '/api/state')
            zu_ = False
        except OSError:
            zu_ = True
        ck('V3 evcc: nach stop ist der Port zu', zu_)
        # ohne --evcc: kein Port; Schalter EVCC_LESEN aus: --evcc nicht beachtet
        tor_o = Tor('http://127.0.0.1:%d/' % at.port, echt, os.path.join(td, 'ablage_o'), 0, 0, '127.0.0.1', log=logz.append).start()
        ck('V3 ohne --evcc: zwei Lauscher, evcc an false, port null', len(tor_o._server) == 2 and tor_o.zustand()['evcc'] ==
           {'fassung': 'EVCC_LESEN_V1', 'an': False, 'port': None, 'anfragen': 0, 'gesperrt': 0, 'fehler': 0, 'letzter': None, 'quelle': None,
            'grund': None})
        tor_o.stop()
        # Nacharbeit (d): evcc weg -- 502, der Host:Port nie in Antwort, Auskunft, Log
        weg_ = socket.socket()
        weg_.bind(('127.0.0.1', 0))
        wp_ = weg_.getsockname()[1]
        weg_.close()
        tor_o = Tor('http://127.0.0.1:%d/' % at.port, echt, os.path.join(td, 'ablage_o'), 0, 0, '127.0.0.1', log=logz.append,
                    evcc='http://127.0.0.1:%d' % wp_, evcc_port=0).start()
        try:
            st, h, b = _anfrage(tor_o.evcc['port'], 'GET', '/api/state')
            zw_ = json.dumps(tor_o.zustand())
        finally:
            tor_o.stop()
        ck('V3 evcc weg: 502 "nicht erreichbar", Host:Port nie in Antwort, Auskunft, Log', st == 502 and b'nicht erreichbar' in b
           and (':%d' % wp_).encode() not in b and (':%d' % wp_) not in zw_ and not any((':%d' % wp_) in z for z in logz)
           and json.loads(zw_)['evcc']['quelle'] == 'argument', (st, b[:100]))
        globals()['EVCC_LESEN'] = False
        try:
            tor_o = Tor('http://127.0.0.1:%d/' % at.port, echt, os.path.join(td, 'ablage_o'), 0, 0, '127.0.0.1', log=logz.append,
                        evcc='http://127.0.0.1:%d' % ev.port, evcc_port=0).start()
            ck('V3 Schalter EVCC_LESEN = False: --evcc nicht beachtet, zwei Lauscher', len(tor_o._server) == 2 and tor_o.evcc['an'] is False)
            tor_o.stop()
        finally:
            globals()['EVCC_LESEN'] = True
        T1, T2 = '--evcc: http://host[:port] ohne Pfad, Zugang, Query, Fragment', '--evcc: Port unbrauchbar'
        schlecht = ['http://[name]:1', 'http://[zz]', 'http://[::1', 'http://[::1]x:1', 'https://h', 'http://h/pfad', 'http://h:7070/api', 'http://u:p@h', 'http://u@h', 'http://h?x', 'http://h:7070/?', 'http://h#f',
                    'http://h:abc', 'http://h:0', 'http://h:70000', 'ftp://h', 'http://', 'h:7070', '', 'http://h :1', 'http://h/\u00e4', 'http:///x']
        erg = []
        for u_ in schlecht:
            try:
                evcc_url_pruefen(u_)
                erg.append((u_, 'angenommen'))
            except ValueError as e_:
                if str(e_) not in (T1, T2):
                    erg.append((u_, str(e_)))
        ck('V3 --evcc: %d unbrauchbare URLs abgewiesen, fester Text ohne den Wert' % len(schlecht), not erg, erg[:3])
        gut = []
        for u_ in ('http://h', 'http://h:7070', 'http://h:7070/', 'http://192.0.2.1:7070', 'http://[::1]:7070'):
            try:
                evcc_url_pruefen(u_)
                gut.append(u_)
            except ValueError:
                pass
        ck('V3 --evcc: 5 brauchbare URLs angenommen', len(gut) == 5, gut)
        for p_ in (-1, 65536):
            try:
                Tor('http://127.0.0.1:1/', echt, os.path.join(td, 'ablage_o'), 0, 0, '127.0.0.1', evcc='http://h', evcc_port=p_)
                ck('V3 --evcc-port %d abgewiesen' % p_, False)
            except ValueError:
                ck('V3 --evcc-port %d abgewiesen' % p_, True)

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
                ck('V2 Dienst: Overlay ist Vorgabe (Startzeile, Auskunft)', z1.rstrip().endswith(' . overlay an (0 wiederhergestellt, 0 nicht)')
                   and json.loads(b)['overlay']['an'] is True, z1[-60:])
                sieh = neu()
                _anfrage(int(m_.group(1)), 'POST', '/api/states/sensor.pruef_dienst', b'{"state": "d"}')
                st, h, b = _anfrage(int(m_.group(1)), 'GET', '/api/states/sensor.pruef_dienst')
                ck('V2 Dienst: GET nach POST = Overlay, nichts an HA', st == 200 and json.loads(b).get('state') == 'd' and sieh() == [])
            t0 = time.time()
            p.send_signal(signal.SIGTERM)
            rest = p.communicate(timeout=10)[0]
            ck('Dienst: SIGTERM beendet sauber (rc 0, < 5 s)', p.returncode == 0 and time.time() - t0 < 5)
            ck('Dienst: Token nie in der Ausgabe', echt not in z1 + rest and 'Traceback' not in rest)
        finally:
            if p.poll() is None:
                p.kill()
        for zusatz_, soll_z, soll_g in (([], ' . overlay an (1 wiederhergestellt, 0 nicht)', 0), (['--kein-overlay'], ' . overlay aus', 1)):
            p = subprocess.Popen([sys.executable, '-B', me, '--dienst', '--ziel', 'http://127.0.0.1:%d' % at.port, '--ablage', os.path.join(td, 'a5'),
                                  '--port', '0', '--port-auskunft', '0', '--bind-auskunft', '127.0.0.1'] + zusatz_,
                                 env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            try:
                z1 = p.stdout.readline()
                m_ = re.search(r'tor 127\.0\.0\.1:(\d+) \. auskunft 127\.0\.0\.1:(\d+)', z1)
                sieh = neu()
                st = _anfrage(int(m_.group(1)), 'GET', '/api/states/sensor.pruef_dienst')[0] if m_ else 0
                ck('V2 Dienst neu gestartet %s: Startzeile "%s", GET an HA: %d' % (' '.join(zusatz_) or '(Vorgabe)', soll_z.strip(), soll_g),
                   z1.rstrip().endswith(soll_z) and len(sieh()) == soll_g and st == (200 if soll_g == 0 else 404), (z1[-60:], st))
                p.send_signal(signal.SIGTERM)
                p.communicate(timeout=10)
            finally:
                if p.poll() is None:
                    p.kill()
        # ---- V3 Dienst: ZUGANG_FD_V1, NICHT_AUSLESBAR_V1, EVCC_LESEN_V1 am Prozess
        env_ohne = {k: v for k, v in env.items() if k != 'LESETOR_TOKEN'}
        basis_ = [sys.executable, '-B', me, '--dienst', '--ziel', 'http://127.0.0.1:%d' % at.port, '--port', '0', '--port-auskunft', '0',
                  '--bind-auskunft', '127.0.0.1']

        fd_ino = [None]

        def fd_start(daten, zusatz=(), env_=None, schliessen=True, ablage='a9'):
            r_fd, w_fd = os.pipe()
            fd_ino[0] = os.fstat(r_fd).st_ino
            p_ = subprocess.Popen(basis_ + ['--ablage', os.path.join(td, ablage), '--zugang-fd', str(r_fd)] + list(zusatz), env=env_ or env_ohne,
                                  pass_fds=(r_fd,), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            os.close(r_fd)
            if daten:
                os.write(w_fd, daten)
            if schliessen:
                os.close(w_fd)
                w_fd = None
            return p_, w_fd

        def environ_von(pid):
            try:
                with open('/proc/%d/environ' % pid, 'rb') as f:
                    return f.read()
            except OSError as e_:
                return type(e_).__name__.encode()

        def lauf_v3(p_, name, weg, evcc_port=None):
            """laufender Dienst: Startzeile, liest mit echtem Zugang, Auskunft schutz; -> (startzeile, auskunft, environ, rest)"""
            z1_ = p_.stdout.readline()
            m_ = re.search(r'tor 127\.0\.0\.1:(\d+) \. auskunft 127\.0\.0\.1:(\d+)', z1_)
            zu_, env_b = {}, b''
            if m_:
                sieh = neu()
                st, h, b = _anfrage(int(m_.group(1)), 'GET', '/api/config')
                L = sieh()
                ck('V3 Dienst %s: liest mit dem echten Zugang' % name, st == 200 and len(L) == 1 and L[0]['k'].get('authorization') == 'Bearer ' + echt)
                zu_ = json.loads(_anfrage(int(m_.group(2)), 'GET', '/lesetor/zustand')[2])
                env_b = environ_von(p_.pid)
                ck('V3 Dienst %s: Auskunft schutz {dumpable false, zugang_weg %s}' % (name, weg), zu_.get('schutz') == {'dumpable': False, 'zugang_weg': weg},
                   zu_.get('schutz'))
            else:
                ck('V3 Dienst %s: Startzeile' % name, False, z1_[-120:])
            p_.send_signal(signal.SIGTERM)
            rest_ = p_.communicate(timeout=10)[0]
            ck('V3 Dienst %s: SIGTERM rc 0, der Zugang nie in der Ausgabe' % name, p_.returncode == 0 and echt not in z1_ + rest_ and 'Traceback' not in rest_)
            return z1_, zu_, env_b, rest_

        p, _w = fd_start(echt.encode('ascii') + b'\n')
        try:
            z1, zf, envf, _r = lauf_v3(p, 'ueber --zugang-fd', 'fd')
        finally:
            if p.poll() is None:
                p.kill()
        ck('V3 ZUGANG_FD: Startzeile wie V2 (ohne evcc), /proc/<pid>/environ ohne den Zugang', z1.startswith('LESETOR_V3 bereit: tor 127.0.0.1:')
           and ' . evcc ' not in z1 and z1.rstrip().endswith(' . overlay an (0 wiederhergestellt, 0 nicht)') and len(envf) > 0 and echt.encode() not in envf
           and b'LESETOR_TOKEN' not in envf, z1[-80:])
        p = subprocess.Popen(basis_ + ['--ablage', os.path.join(td, 'a9')], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        try:
            _z, zu, envu, _r = lauf_v3(p, 'ueber die Umgebung', 'umgebung')
        finally:
            if p.poll() is None:
                p.kill()
        ck('V3 Gegenprobe: ueber die Umgebung steht der Zugang in /proc/<pid>/environ (Kernel-Kopie; darum fd)', echt.encode() in envu)

        def fd_fehl(name, daten, zusatz=(), env_=None, schliessen=True, wort='', grenze=10):
            t_ = time.time()
            p_, w_ = fd_start(daten, zusatz, env_, schliessen)
            try:
                out_ = p_.communicate(timeout=grenze)[0]
                rc_ = p_.returncode
            except subprocess.TimeoutExpired:
                p_.kill()
                out_, rc_ = p_.communicate()[0] + ' (laeuft)', 0
            finally:
                if w_ is not None:
                    os.close(w_)
            z_ = out_.strip().splitlines()
            ck('V3 ZUGANG_FD %s: rc 2, eine Zeile (%s), ohne den Zugang, %.1f s' % (name, wort, time.time() - t_), rc_ == 2 and len(z_) == 1
               and wort in z_[0] and echt not in out_ and 'Traceback' not in out_, out_[-160:])
        fd_fehl('doppelt (Umgebung und fd)', echt.encode(), env_=env, wort='doppelt')
        fd_fehl('zu kurz', b'kurz', wort=str(MIN_TOKEN))
        fd_fehl('leer', b'', wort='leer')
        fd_fehl('zu lang', b'x' * (ZUGANG_FD_MAX + 1), wort='laenger')
        fd_fehl('nicht ASCII', echt.encode() + b'\xc3\xa4', wort='ASCII')
        fd_fehl('Schreibende bleibt offen', echt.encode(), schliessen=False, wort='kein Ende', grenze=ZUGANG_FD_S + 8)
        for n_, wort_ in ((1, 'unzulaessig'), (2, 'unzulaessig'), (987, 'nicht offen'), (-3, 'unzulaessig')):
            r = subprocess.run(basis_ + ['--ablage', os.path.join(td, 'a9'), '--zugang-fd', str(n_)], env=env_ohne, capture_output=True, text=True,
                               timeout=10)
            aus_ = (r.stdout + r.stderr).strip().splitlines()
            ck('V3 ZUGANG_FD --zugang-fd %d: rc 2, eine Zeile (%s)' % (n_, wort_), r.returncode == 2 and len(aus_) == 1 and wort_ in aus_[0], aus_[:2])
        # EVCC_LESEN_V1 am Prozess
        ev.modus = 'ok'
        p, _w = fd_start(echt.encode(), ['--evcc', 'http://127.0.0.1:%d' % ev.port, '--evcc-port', '0'])
        try:
            z1 = p.stdout.readline()
            m_ = re.search(r'tor 127\.0\.0\.1:(\d+) \. auskunft 127\.0\.0\.1:(\d+) \. ziel \S+ \. evcc 127\.0\.0\.1:(\d+) \. overlay an \(', z1)
            ck('V3 Dienst --evcc: Startzeile nennt den evcc-Port (ohne URL)', m_ is not None and (':%d' % ev.port) not in z1, z1[-120:])
            fds_ = []
            for f_ in os.listdir('/proc/%d/fd' % p.pid):
                try:
                    fds_.append(os.readlink('/proc/%d/fd/%s' % (p.pid, f_)))
                except OSError:
                    pass
            ck('V3 ZUGANG_FD: der Zugangs-fd ist nach dem Lesen zu (/proc/<pid>/fd ohne die Pipe)', len(fds_) > 3 and 'pipe:[%d]' % fd_ino[0] not in fds_,
               fds_)
            if m_:
                n_ = len(ev.log)
                st, h, b = _anfrage(int(m_.group(3)), 'GET', '/api/state')
                ck('V3 Dienst --evcc: GET /api/state = evcc, oben 1 GET', st == 200 and b == _EvccAttrappe.KOERPER and len(ev.log) == n_ + 1)
                st2 = _anfrage(int(m_.group(3)), 'POST', '/api/state', b'{}')[0]
                zu = json.loads(_anfrage(int(m_.group(2)), 'GET', '/lesetor/zustand')[2])
                e_ = zu.get('evcc') or {}
                ck('V3 Dienst --evcc: POST 403; Auskunft evcc an, port, anfragen 1, gesperrt 1, fehler 0, letzter status 200; ohne URL', st2 == 403
                   and e_.get('an') is True and e_.get('port') == int(m_.group(3)) and e_.get('anfragen') == 1 and e_.get('gesperrt') == 1
                   and e_.get('fehler') == 0 and (e_.get('letzter') or {}).get('status') == 200 and (':%d' % ev.port) not in json.dumps(zu), e_)
            p.send_signal(signal.SIGTERM)
            rest = p.communicate(timeout=10)[0]
            ck('V3 Dienst --evcc: SIGTERM rc 0, URL nicht in der Ausgabe', p.returncode == 0 and (':%d' % ev.port) not in rest, rest[-120:])
        finally:
            if p.poll() is None:
                p.kill()
        for u_ in ('http://nutzer:wort@127.0.0.1:1', 'http://127.0.0.1:1/api/wort', 'https://127.0.0.1:1'):
            r = subprocess.run(basis_ + ['--ablage', os.path.join(td, 'a9'), '--evcc', u_], env=env, capture_output=True, text=True, timeout=10)
            aus_ = (r.stdout + r.stderr).strip().splitlines()
            ck('V3 Dienst --evcc unbrauchbar: rc 2, eine Zeile ohne den Wert', r.returncode == 2 and len(aus_) == 1 and 'wort' not in aus_[0]
               and '127.0.0.1:1' not in aus_[0], aus_[:2])
        # Nacharbeit (c) --evcc-datei: URL nie in cmdline; Datei 0600 des Tors, sonst ohne evcc mit Grund; beide zugleich rc 2
        ed_ = os.path.join(td, 'evcc.json')

        def ed_schreiben(inhalt, modus):
            with open(ed_, 'w') as f_:
                f_.write(inhalt)
            os.chmod(ed_, modus)
        for name_, inhalt_, modus_, soll_an, wort_ in (
                ('gut', json.dumps({'url': 'http://127.0.0.1:%d' % ev.port}), 0o600, True, None),
                ('0644', json.dumps({'url': 'http://127.0.0.1:%d' % ev.port}), 0o644, False, '0600'),
                ('0640', json.dumps({'url': 'http://127.0.0.1:%d' % ev.port}), 0o640, False, '0600'),
                ('kein JSON', 'http://127.0.0.1:%d' % ev.port, 0o600, False, 'kein JSON'),
                ('url unbrauchbar', json.dumps({'url': 'http://[name]:%d' % ev.port}), 0o600, False, 'url unbrauchbar'),
                ('ohne url', json.dumps({'adresse': 'http://127.0.0.1:%d' % ev.port}), 0o600, False, 'ohne'),
                ('fehlt', None, None, False, 'fehlt')):
            if inhalt_ is None:
                if os.path.exists(ed_):
                    os.remove(ed_)
            else:
                ed_schreiben(inhalt_, modus_)
            p, _w = fd_start(echt.encode(), ['--evcc-datei', ed_, '--evcc-port', '0'])
            try:
                z1 = p.stdout.readline()
                if 'bereit' not in z1:
                    z1 += p.stdout.readline()
                m_ = re.search(r'tor 127\.0\.0\.1:(\d+) \. auskunft 127\.0\.0\.1:(\d+)', z1)
                zu = json.loads(_anfrage(int(m_.group(2)), 'GET', '/lesetor/zustand')[2]) if m_ else {}
                e_ = zu.get('evcc') or {}
                cmdl = open('/proc/%d/cmdline' % p.pid, 'rb').read()
                st_ = _anfrage(e_['port'], 'GET', '/api/state')[0] if e_.get('port') else 0
                p.send_signal(signal.SIGTERM)
                rest = p.communicate(timeout=10)[0]
            finally:
                if p.poll() is None:
                    p.kill()
            alles_ = z1 + rest + json.dumps(zu)
            ok_ = (e_.get('an') is soll_an and (':%d' % ev.port) not in alles_ and ('%d' % ev.port).encode() not in cmdl and p.returncode == 0
                   and ed_ not in alles_)
            if soll_an:
                ok_ = ok_ and e_.get('quelle') == 'datei' and e_.get('grund') is None and st_ == 200
            else:
                ok_ = ok_ and wort_ in (e_.get('grund') or '') and e_.get('port') is None and ' LESETOR WARNUNG: evcc aus: ' in z1
            ck('V3 --evcc-datei %s: evcc %s, URL weder in cmdline noch Ausgabe/Auskunft%s' % (name_, 'an' if soll_an else 'aus', '' if soll_an else
               ', Grund (%s)' % wort_), ok_, (e_, z1[-120:]))
        ed_schreiben(json.dumps({'url': 'http://127.0.0.1:%d' % ev.port}), 0o600)
        for zusatz_, wort_ in ((['--evcc-datei', ed_, '--evcc', 'http://127.0.0.1:%d' % ev.port], 'zugleich'), (['--evcc-frist', '0.1'], 'frist')):
            try:
                r = subprocess.run(basis_ + ['--ablage', os.path.join(td, 'a9')] + zusatz_, env=env, capture_output=True, text=True, timeout=10)
                rc_, aus_ = r.returncode, (r.stdout + r.stderr).strip().splitlines()
            except subprocess.TimeoutExpired:
                rc_, aus_ = 0, ['laeuft (startet trotzdem)']
            ck('V3 Dienst %s: rc 2, eine Zeile ohne den Wert' % ' '.join(zusatz_[::2]), rc_ == 2 and len(aus_) == 1 and wort_ in aus_[0]
               and (':%d' % ev.port) not in aus_[0], aus_[:2])
        s_ = socket.socket()
        s_.bind(('127.0.0.1', 0))
        frei = s_.getsockname()[1]
        s_.close()
        p, _w = fd_start(echt.encode(), ['--evcc-port', str(frei)])
        try:
            z1 = p.stdout.readline()
            try:
                socket.create_connection(('127.0.0.1', frei), timeout=2).close()
                offen_ = True
            except OSError:
                offen_ = False
            ck('V3 Dienst ohne --evcc (mit --evcc-port): der Port ist zu, Startzeile ohne evcc', 'bereit' in z1 and ' . evcc ' not in z1 and not offen_)
            p.send_signal(signal.SIGTERM)
            p.communicate(timeout=10)
        finally:
            if p.poll() is None:
                p.kill()

        # ---- NORM_TOR_V1: Norm-Entities aus den Quellen (doku BAU_2026-12-70)
        na = os.path.join(td, 'norm')
        os.makedirs(na)
        kat = {'eintraege': {'netz.w': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': 'W', 'text': 'Netz'},
                             'pv.heute_kwh': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': 'kWh', 'text': 'PV heute'}}}
        anl = {'normierung': {'netz.w': {'paar': ['sensor.q_bezug', 'sensor.q_einsp']}, 'pv.heute_kwh': {'quelle': 'sensor.q_pv_ges', 'zaehler': 'tag'}}}
        for n_, d_ in (('katalog.json', kat), ('anlage.json', anl)):
            with open(os.path.join(na, n_), 'w', encoding='utf-8') as f_:
                json.dump(d_, f_)
        T0 = '2026-12-20T12:00:00+00:00'

        def zq(e, st_, u):
            return {'entity_id': e, 'state': st_, 'attributes': {'unit_of_measurement': u}, 'last_changed': T0, 'last_updated': T0}
        at.zust.update({'sensor.q_bezug': zq('sensor.q_bezug', '1.2', 'kW'), 'sensor.q_einsp': zq('sensor.q_einsp', '300', 'W'),
                        'sensor.q_pv_ges': zq('sensor.q_pv_ges', '12500', 'Wh')})
        vl = []

        def verlauf_(p_):
            vl.append(p_)
            if 'sensor.q_pv_ges' in p_ and 'end_time' in p_:   # Stand um Mitternacht
                return [[{'entity_id': 'sensor.q_pv_ges', 'state': '10000', 'last_changed': '2026-12-20T00:00:00+00:00'}]]
            return [[dict(zq('sensor.q_bezug', '1.0', 'kW'), last_changed='2026-12-20T10:00:00+00:00', last_updated='2026-12-20T10:00:00+00:00'),
                     {'state': '2.0', 'last_changed': '2026-12-20T11:00:00+00:00'}],
                    [dict(zq('sensor.q_einsp', '0', 'W'), last_changed='2026-12-20T10:00:00+00:00', last_updated='2026-12-20T10:00:00+00:00')],
                    [{'entity_id': 'sensor.pruef_da', 'state': '1', 'last_changed': '2026-12-20T10:00:00+00:00'}]]
        at.verlauf = verlauf_
        t0_ = Tor('http://127.0.0.1:%d/' % at.port, echt, os.path.join(td, 'ablage_0'), 0, 0, '127.0.0.1', {}, zeitlimit=2, log=logz.append,
                  overlay=False).start()
        try:
            st, h, b = q('GET', '/api/states/sensor.es_norm_netz_w', port=t0_.port)
            st2, h2, b2 = q('GET', '/lesetor/zustand', port=t0_.port_auskunft)
            ck('NORM ohne --norm-anlage: Norm-Entity unbekannt (404 von HA durch), keine Norm-Auskunft', st == 404 and st2 == 200
               and 'norm' not in json.loads(b2), (st, st2))
        finally:
            t0_.stop()
        tn = Tor('http://127.0.0.1:%d/' % at.port, echt, os.path.join(td, 'ablage_n'), 0, 0, '127.0.0.1', {}, zeitlimit=2, log=logz.append,
                 overlay=False, norm_anlage=na).start()
        try:
            PN = tn.port
            sieh = neu()
            st, h, b = q('GET', '/api/states/sensor.es_norm_netz_w', port=PN)
            j = json.loads(b) if st == 200 else {}
            L = sieh()
            ck('NORM einzeln paar kW/W: 1,2 kW - 300 W = 900 W', st == 200 and j.get('state') == '900.0' and j['attributes'].get('unit_of_measurement') == 'W'
               and j.get('entity_id') == 'sensor.es_norm_netz_w', (st, b[:200]))
            ck('NORM einzeln: an HA nur GET der Quellen (kein Verlauf ohne zaehler tag)', all(x['m'] == 'GET' for x in L)
               and {x['p'] for x in L} <= {'/api/states/sensor.q_bezug', '/api/states/sensor.q_einsp', '/api/config'}
               and '/api/states/sensor.es_norm_netz_w' not in {x['p'] for x in L}, [x['p'] for x in L])
            ck('NORM einzeln: Zeit der Quellen', j.get('last_updated') == T0, j.get('last_updated'))
            st, h, b = q('GET', '/api/states/sensor.es_norm_pv_heute_kwh', port=PN)
            j = json.loads(b) if st == 200 else {}
            ck('NORM zaehler tag Wh: 12500 Wh - 10000 Wh um 00:00 = 2,5 kWh', st == 200 and j.get('state') == '2.5', (st, b[:200]))
            ck('NORM zaehler tag: Mitternacht per Verlauf gefragt', any('sensor.q_pv_ges' in v and 'end_time' in v for v in vl), vl)
            n_v = len(vl)
            st, h, b = q('GET', '/api/states/sensor.es_norm_pv_heute_kwh', port=PN)
            ck('NORM zaehler tag: Mitternacht je Tag gemerkt (kein zweiter Verlauf)', st == 200 and len(vl) == n_v, vl[n_v:])
            roh_ = json.dumps([zq('sensor.q_bezug', '1.2', 'kW'), zq('sensor.q_einsp', '300', 'W'), {'entity_id': 'sensor.pruef_da', 'state': '1'}]).encode()
            at.liste, at.liste_status = roh_, 200
            st, h, b = q('GET', '/api/states', port=PN)
            Lj = json.loads(b) if st == 200 else []
            ids_ = [x.get('entity_id') for x in Lj]
            ck('NORM Liste: Norm-Entities hinten an, Rest unveraendert', st == 200 and ids_[:3] == ['sensor.q_bezug', 'sensor.q_einsp', 'sensor.pruef_da']
               and sorted(ids_[3:]) == ['sensor.es_norm_netz_w', 'sensor.es_norm_pv_heute_kwh'] and Lj[:3] == json.loads(roh_), ids_)
            ck('NORM Liste: Wert aus der Liste (1,2 kW - 300 W)', any(x.get('entity_id') == 'sensor.es_norm_netz_w' and x.get('state') == '900.0' for x in Lj))
            at.liste = None
            sieh = neu()
            hq_ = '/api/history/period/2026-12-20T09%3A00%3A00%2B00%3A00?filter_entity_id=sensor.es_norm_netz_w,sensor.pruef_da&minimal_response&no_attributes'
            st, h, b = q('GET', hq_, port=PN)
            V = json.loads(b) if st == 200 else []
            Lh = [x for x in sieh() if x['p'].startswith('/api/history')]
            ck('NORM Verlauf: HA mit den Quellen statt der Norm-Entity gefragt', len(Lh) == 1 and 'sensor.q_bezug' in urllib.parse.unquote(Lh[0]['p'])
               and 'sensor.q_einsp' in urllib.parse.unquote(Lh[0]['p']) and 'es_norm' not in Lh[0]['p'], [x['p'] for x in Lh])
            vn = [L_ for L_ in V if L_ and L_[0].get('entity_id') == 'sensor.es_norm_netz_w']
            ck('NORM Verlauf: Reihe der Norm-Entity in W (1000, 2000), Quellen nicht mit, pruef_da durch',
               len(V) == 2 and len(vn) == 1 and [x['state'] for x in vn[0]] == ['1000.0', '2000.0']
               and any(L_ and L_[0].get('entity_id') == 'sensor.pruef_da' for L_ in V), V)
            at.zust['sensor.q_einsp'] = zq('sensor.q_einsp', 'unavailable', 'W')
            st, h, b = q('GET', '/api/states/sensor.es_norm_netz_w', port=PN)
            j = json.loads(b) if st == 200 else {}
            ck('NORM Quelle unavailable: Norm-Entity unavailable mit Grund', st == 200 and j.get('state') == 'unavailable' and j['attributes'].get('grund'), b[:200])
            at.zust['sensor.q_einsp'] = zq('sensor.q_einsp', echt, 'W')
            st, h, b = q('GET', '/api/states/sensor.es_norm_netz_w', port=PN)
            ck('NORM Spiegel: Zugang in einer Quelle -> 502, nicht ausgeliefert', st == 502 and echt.encode() not in b, (st, b[:120]))
            at.zust['sensor.q_einsp'] = zq('sensor.q_einsp', '300', 'W')
            st, h, b = q('GET', '/lesetor/zustand', port=tn.port_auskunft)
            a_ = (json.loads(b) if st == 200 else {}).get('norm') or {}
            ck('NORM Auskunft: Fassung, eids, Zaehler', a_.get('fassung') == NORM_TOR_FASSUNG and a_.get('an') is True
               and a_.get('eids') == ['sensor.es_norm_netz_w', 'sensor.es_norm_pv_heute_kwh'] and a_.get('einzeln', 0) >= 3 and a_.get('liste') == 1
               and a_.get('verlauf') == 1, a_)
            # ATTRIBUT_V1: die Temperatur eines Boilers steht nur in einer Zusatzangabe; Home Assistant laesst sie im Verlauf mit no_attributes weg
            kat2 = {'eintraege': dict(kat['eintraege'], **{'ww.oben_c': {'gruppe': 'rolle', 'domain': ['sensor'], 'einheit': '\u00b0C', 'text': 'Warmwasser'}})}
            anl2 = {'normierung': dict(anl['normierung'], **{'ww.oben_c': {'quelle': 'water_heater.q_boiler', 'attribut': 'current_temperature', 'einheit': '\u00b0C'}})}
            for n_, d_ in (('katalog.json', kat2), ('anlage.json', anl2)):
                with open(os.path.join(na, n_), 'w', encoding='utf-8') as f_:
                    json.dump(d_, f_)
            wh_ = lambda st_, c_, lu_: {'entity_id': 'water_heater.q_boiler', 'state': st_, 'attributes': {'current_temperature': c_}, 'last_changed': '2026-12-20T09:00:00+00:00', 'last_updated': lu_}
            at.zust['water_heater.q_boiler'] = wh_('eco', 47.5, T0)
            vb = []

            def verlauf_wh(p_):
                vb.append(p_)
                L_ = [wh_('eco', 40, '2026-12-20T10:00:00+00:00'), wh_('eco', 44, '2026-12-20T11:00:00+00:00')] if 'water_heater.q_boiler' in p_ else []
                aus_ = [[{k_: v_ for k_, v_ in x_.items() if k_ != 'attributes' or 'no_attributes' not in p_} for x_ in L_]] if L_ else []
                return aus_ + (verlauf_(p_) if 'sensor.q_bezug' in p_ else [])
            at.verlauf = verlauf_wh
            st, h, b = q('GET', '/api/states/sensor.es_norm_ww_oben_c', port=PN)
            j = json.loads(b) if st == 200 else {}
            ck('ATTRIBUT_V1 einzeln: 47,5 Grad aus der Zusatzangabe', st == 200 and j.get('state') == '47.5' and j['attributes'].get('unit_of_measurement') == '\u00b0C', (st, b[:200]))
            st, h, b = q('GET', '/api/states', port=PN)
            j = {x_.get('entity_id'): x_ for x_ in json.loads(b)} if st == 200 else {}
            ck('ATTRIBUT_V1 Liste: traegt die Norm-Entity', 'sensor.es_norm_ww_oben_c' in j, sorted(j))
            hq_ = '/api/history/period/2026-12-20T09%3A00%3A00%2B00%3A00?filter_entity_id=sensor.es_norm_ww_oben_c,sensor.es_norm_netz_w&end_time=2026-12-20T12%3A00%3A00%2B00%3A00&minimal_response&no_attributes'
            st, h, b = q('GET', hq_, port=PN)
            j = {L_[0].get('entity_id'): L_ for L_ in json.loads(b)} if st == 200 else {}
            w_ = [(x_['last_changed'][11:16], x_['state']) for x_ in j.get('sensor.es_norm_ww_oben_c') or []]
            ck('ATTRIBUT_V1 Verlauf: Zusatzangabe mit eigener Zeit, die anderen Reihen wie gefragt', w_ == [('10:00', '40.0'), ('11:00', '44.0')] and [x_['state'] for x_ in j.get('sensor.es_norm_netz_w') or []] == ['1000.0', '2000.0'], (st, b[:300]))
            ck('ATTRIBUT_V1 Verlauf: genau eine eigene Anfrage ohne Sparschalter, nur nach dem Boiler, mit demselben Ende', len(vb) == 2 and sum('no_attributes' not in v_ and 'minimal_response' not in v_ and 'q_bezug' not in v_ and 'end_time=' in v_ for v_ in vb) == 1, vb)
            # KUEHLT_TOR_V1: der Verdichter meldet "cooling" als Text; die Rolle wp.kuehlt steht nicht in der Datei des Standorts, das Tor liefert sie trotzdem
            bs_ = {'gruppe': 'rolle', 'domain': ['binary_sensor'], 'einheit': None, 'platz': 'waermepumpe', 'text': 'WP'}
            kat3 = {'eintraege': dict(kat['eintraege'], **{'wp.verdichter': dict(bs_, feld='laeuft'), 'wp.kuehlt': dict(bs_, feld='kuehlt', aus_text='wp.verdichter', zustand_text={'an': ['cooling'], 'aus': ['heating'], 'sonst': 'aus'})})}
            anl3 = {'dinge': [{'platz': 'waermepumpe', 'rollen': {'laeuft': 'binary_sensor.es_norm_wp_verdichter'}}],
                    'normierung': dict(anl['normierung'], **{'wp.verdichter': {'quelle': 'sensor.q_text', 'an_wenn_text': ['heating', 'cooling']}})}
            for n_, d_ in (('katalog.json', kat3), ('anlage.json', anl3)):
                with open(os.path.join(na, n_), 'w', encoding='utf-8') as f_:
                    json.dump(d_, f_)
            for w_, soll_ in (('cooling', ['on', 'on']), ('heating', ['on', 'off'])):
                at.zust['sensor.q_text'] = {'entity_id': 'sensor.q_text', 'state': w_, 'attributes': {}, 'last_changed': T0, 'last_updated': T0}
                at.liste = json.dumps(list(at.zust.values())).encode()
                E_ = ['binary_sensor.es_norm_wp_verdichter', 'binary_sensor.es_norm_wp_kuehlt']
                e_ = [q('GET', '/api/states/' + x_, port=PN) for x_ in E_]
                L_ = {x_.get('entity_id'): x_.get('state') for x_ in json.loads(q('GET', '/api/states', port=PN)[2])}
                ck('KUEHLT_TOR_V1 %s: einzeln und Liste' % w_, [json.loads(x_[2]).get('state') if x_[0] == 200 else x_[0] for x_ in e_] == soll_ == [L_.get(x_) for x_ in E_], ([x_[:1] for x_ in e_], sorted(L_)))
            with open(os.path.join(na, 'anlage.json'), 'w', encoding='utf-8') as f_:
                f_.write('{kaputt')
            f0 = tn.norm['fehler']
            st, h, b = q('GET', '/api/states/sensor.es_norm_netz_w', port=PN)
            ck('NORM Standort kaputt: Norm-Entity fehlt (404), Fehler gezaehlt', st == 404 and tn.norm['fehler'] > f0, (st, tn.norm))
            sieh = neu()
            st, h, b = q('GET', '/api/states/sensor.pruef_da', port=PN)
            ck('NORM Standort kaputt: sonstiges Lesen unveraendert', st == 200 and len(sieh()) == 1)
        finally:
            tn.stop()
            at.zust.clear()
            at.verlauf = None
        # ---- AUSSETZER_V1 (24.12.2026): zweite Frage, letzter Zustand mit Alter, 404 aus dem Gedaechtnis, HA weg; ohne Kopf alles wie V3
        at.zust['sensor.au_a'] = {'entity_id': 'sensor.au_a', 'state': '7', 'attributes': {'friendly_name': 'A'}, 'last_reported': '2026-12-24T10:00:00+00:00'}
        at.zust['sensor.au_b'] = {'entity_id': 'sensor.au_b', 'state': '8', 'attributes': {}}
        pa_, pb_, pf_ = '/api/states/sensor.au_a', '/api/states/sensor.au_b', '/api/states/input_number.au_fehlt'
        global AUSSETZER_PAUSE_S
        pause_, AUSSETZER_PAUSE_S = AUSSETZER_PAUSE_S, 0.05
        ta = Tor('http://127.0.0.1:%d' % at.port, echt, os.path.join(td, 'au'), 0, 0, '127.0.0.1', log=lambda z_: None)
        ta.start()
        try:
            def au(p_, s_='1200', port_=None):
                neu_ = neu()
                st_, h_, b_ = q('GET', p_, kopf=({'X-Lesetor-Letzt': s_} if s_ is not None else None), port=port_ or ta.port)
                h_ = {str(k_).lower(): v_ for k_, v_ in (h_.items() if hasattr(h_, 'items') else h_)}
                return st_, h_.get('x-lesetor-alter-s'), h_.get('x-lesetor-weg'), b_, len(neu_())
            g0 = au(pa_, None)
            g1 = au(pa_)
            ck('AUSSETZER ohne Stoerung: mit und ohne Kopf dieselben Bytes, eine Frage, kein Kopf', g0 == g1 and g1[0] == 200 and g1[1:3] == (None, None) and g1[4] == 1, (g0, g1))
            for c_ in (500, 502, 503, 504, 0):
                at.stoer[pa_] = [c_, 200]
                x_ = au(pa_)
                ck('AUSSETZER %d, dann gut: zweite Frage, dieselben Bytes, kein Alter' % c_, x_ == g1[:4] + (2,), x_)
            at.stoer[pa_] = [503]
            ta._letzt['sensor.au_a']['um'] -= 300
            x_ = au(pa_)
            ck('AUSSETZER bleibt: der letzte Zustand mit seinen eigenen Zeiten, Alter 300 s genannt', x_[0] == 200 and x_[3] == g1[3] and 299 <= int(x_[1]) <= 303 and x_[2] is None and x_[4] == 2, x_)
            ck('AUSSETZER: das Alter waechst weiter, der Ersatz gilt nie als neu gelesen', 299 <= time.time() - ta._letzt['sensor.au_a']['um'] <= 310)
            x_ = au(pa_, '200')
            ck('AUSSETZER: aelter als erlaubt -> der Fehler', x_[0] == 503 and x_[1] is None, x_)
            x_ = au(pa_, '0')
            ck('AUSSETZER: Frist 0 (Ladestand) -> zweite Frage, nie der letzte Zustand', x_[0] == 503 and x_[4] == 2, x_)
            for k_ in (None, 'x', '-1', '123456', '1200, 5'):
                x_ = au(pa_, k_)
                ck('AUSSETZER: ohne brauchbaren Kopf (%r) wie V3 -- eine Frage, der Fehler' % (k_,), x_[0] == 503 and x_[4] == 1 and x_[1:3] == (None, None), x_)
            at.stoer.clear()
            au(pa_), au(pf_)
            at.stoer[pf_] = [503]
            x_ = au(pf_)
            ck('AUSSETZER: was es zuletzt nicht gab, gibt es auch bei einem Aussetzer nicht (404)', x_[0] == 404 and x_[4] == 2, x_)
            at.stoer['/api/states/input_number.au_nie'] = [503]
            ck('AUSSETZER: nie gefragt -> der Fehler, nichts erfunden', au('/api/states/input_number.au_nie')[0] == 503)
            at.stoer.clear()
            au(pb_)
            alt_ = at.zust.pop('sensor.au_b')
            x_ = au(pb_, '86400')
            ck('AUSSETZER: 404 auf etwas, das eben noch da war (HA startet) -> der letzte Zustand', x_[0] == 200 and x_[1] is not None and x_[4] == 1, x_)
            ta._letzt['sensor.au_b']['um'] -= LETZT_404_S + 5
            x_ = au(pb_, '86400')
            ck('AUSSETZER: nach 20 min gilt das 404, auch bei einer Frist von einem Tag', x_[0] == 404 and 'sensor.au_b' not in ta._letzt and 'sensor.au_b' in ta._fehlt, x_)
            at.zust['sensor.au_b'] = alt_
            ck('AUSSETZER: wieder da -> gelesen und gemerkt', au(pb_)[0] == 200 and 'sensor.au_b' in ta._letzt and 'sensor.au_b' not in ta._fehlt)
            ta.letzt_schreiben()
            tb = Tor('http://127.0.0.1:%d' % at.port, echt, os.path.join(td, 'au'), 0, 0, '127.0.0.1', log=lambda z_: None)
            ck('AUSSETZER: ein neues Tor kennt die letzten Zustaende und was es nicht gibt; Datei 0600 neben der Ablage',
               sorted(tb._letzt) == ['sensor.au_a', 'sensor.au_b'] and 'input_number.au_fehlt' in tb._fehlt and stat.S_IMODE(os.stat(ta.letzt_datei).st_mode) == 0o600
               and not os.path.exists(os.path.join(td, 'au', 'letzt.json')) and abs(tb._letzt['sensor.au_a']['um'] - ta._letzt['sensor.au_a']['um']) < 0.01)
            open(ta.letzt_datei, 'w').write('{kaputt')
            tb._letzt = {}
            tb.letzt_laden()
            ck('AUSSETZER: kaputte Datei -> leer, kein Absturz', tb._letzt == {})
            at.stoer['*'] = [502]
            r_ = [au(p_) for p_ in (pa_, pb_, '/api/states/sensor.au_c', pa_, pb_)]
            ck('AUSSETZER: HA ganz weg -> ab der dritten Frage der Fehler mit Kopf Weg, ohne zweite Frage und ohne letzten Zustand',
               [x_[0] for x_ in r_] == [200, 200, 502, 502, 502] and [x_[2] for x_ in r_] == [None, None, '1', '1', '1'] and [x_[4] for x_ in r_][3:] == [1, 1], r_)
            at.stoer.clear()
            ck('AUSSETZER: HA wieder da -> sofort wie immer', au(pa_) == g1 and ta._folge == [])
            at.stoer['/api/states'] = [503, 200]
            x_ = au('/api/states', '0')
            ck('AUSSETZER: auch die Liste bekommt die zweite Frage, gemerkt wird sie nicht', x_[0] == 200 and x_[4] == 2, x_[:3])
            at.stoer.clear()
            for z_ in ('unavailable', 'unknown'):
                at.zust['sensor.au_a']['state'], gut_ = z_, at.zust['sensor.au_a']['state']
                x_ = au(pa_)
                at.stoer[pa_] = [503]
                y_ = au(pa_)
                at.stoer.clear()
                at.zust['sensor.au_a']['state'] = gut_
                ck('AUSSETZER: %s kommt durch, verdraengt aber den letzten guten Zustand nicht' % z_, json.loads(x_[3])['state'] == z_ and y_[0] == 200 and json.loads(y_[3])['state'] == gut_, (x_, y_))
            au(pa_)
            at.stoer['/api/history/period/x'] = [500]
            for i_ in range(4):
                x_ = au('/api/history/period/x?filter_entity_id=sensor.h%d' % i_, '0')
            at.stoer[pa_] = [503]
            y_ = au(pa_)
            ck('AUSSETZER: Verlaeufe scheitern, Zustaende nicht -> HA gilt nie als weg', x_[0] == 500 and x_[2] is None and y_[0] == 200 and y_[1] is not None, (x_, y_))
            at.stoer.clear()
            with ta._schreib:
                ta._ablegen('sensor.au_b', {'state': 'abgelegt', 'attributes': {}}, 20, None)
            x_ = au(pb_)
            ck('AUSSETZER: was die App abgelegt hat, wird nie gemerkt (vorher Gemerktes faellt weg)', json.loads(x_[3])['state'] == 'abgelegt' and 'sensor.au_b' not in ta._letzt, x_)
            ck('AUSSETZER: Auskunft zaehlt', ta.zustand()['aussetzer']['letzter'] >= 4 and ta.zustand()['aussetzer']['weg'] == 3, ta.zustand()['aussetzer'])
        finally:
            AUSSETZER_PAUSE_S = pause_
            ta.stop()
            at.stoer.clear()
            at.zust.clear()
    finally:
        at.stop()
        ev.stop()
        shutil.rmtree(td, ignore_errors=True)
    print('SELBSTTEST %d ok / %d FEHL' % (ok[0], len(fehl)), flush=True)
    return 0 if not fehl else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description='LESETOR_V3: lesender Zugang zu Home Assistant mit harter Schreibsperre und Overlay der Ablage')
    ap.add_argument('--dienst', action='store_true')
    ap.add_argument('--selbsttest', action='store_true')
    ap.add_argument('--ziel')
    ap.add_argument('--ablage')
    ap.add_argument('--port', type=int, default=8771)
    ap.add_argument('--port-auskunft', type=int, default=8772)
    ap.add_argument('--bind-auskunft', default='0.0.0.0')
    ap.add_argument('--datei', action='append')
    ap.add_argument('--zeitlimit', type=float, default=55.0)
    ap.add_argument('--kein-overlay', action='store_true', help='OVERLAY_V1 aus: Verhalten wie LESETOR_V1 (Vorgabe: Overlay an)')
    ap.add_argument('--zugang-fd', type=int, help='ZUGANG_FD_V1: Zugang aus diesem Dateideskriptor bis EOF (statt LESETOR_TOKEN)')
    ap.add_argument('--evcc', help='EVCC_LESEN_V1: http://host[:port] -- lesender Weg GET /api/state auf 127.0.0.1:<--evcc-port>')
    ap.add_argument('--evcc-port', type=int, default=EVCC_PORT)
    ap.add_argument('--evcc-datei', help='Nacharbeit: JSON {"url": "http://host[:port]"} (0600, Eigentuemer = Tor) statt --evcc; unbrauchbar -> ohne evcc')
    ap.add_argument('--evcc-frist', type=float, default=float(EVCC_FRIST_S), help='Gesamtfrist je evcc-Anfrage in s (0.5..60, Vorgabe 10)')
    ap.add_argument('--evcc-geraete', help='KEIN_AUTO_V1: Datei mit den Geraeten, die in evcc als Fahrzeug stehen und kein Auto sind (basis/evcc_geraete.py)')
    ap.add_argument('--norm-anlage', help='NORM_TOR_V1: Ordner mit anlage.json und katalog.json des Standorts -- Norm-Entities (basis/norm.py)')
    a = ap.parse_args(argv)
    if a.selbsttest:
        return selbsttest()
    if a.dienst:
        return dienst(a)
    ap.print_help()
    return 2


if __name__ == '__main__':
    sys.exit(main())
