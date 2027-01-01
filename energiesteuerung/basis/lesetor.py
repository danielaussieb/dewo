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
import math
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
ALTER_ECHT = True                      # ALTER_ECHT_V1 (01.01.2027, frischer Blick 3): GET /api/states nennt last_reported eingefroren -- Home Assistant merkt sich je Zustand die fertige Antwort und
                                       # gibt sie wieder aus, bis sich der Wert aendert (mit 2026.12.0 gemessen). Ein Fuehler, der jede Minute dieselbe Zahl meldet, galt darum nach drei Stunden als
                                       # ausgefallen. Eine Vorlage sieht die echte Zeit: das Tor fragt sie fuer alle Entities des Standorts und setzt sie ein. False: wie bis 31.12.2026
ALTER_FRISCH_S, ALTER_FRIST_S, ALTER_PAUSE_S, ALTER_MAX_EIDS = 20, 2.0, 120, 1500   # so lange gilt eine Antwort . laenger wartet niemand darauf (die Treiber geben nach 5 s auf) . nach einem Fehler . je Frage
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
RE_EID_GANZ = re.compile(r'^(?!.+__)[a-z][a-z0-9_]*(?<!_)\.(?!_)[a-z0-9_]+(?<!_)\Z')   # ALTER_ECHT_V1: streng wie Home Assistant, sonst scheitert die ganze Vorlage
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
        self._alter, self._alter_lock = {'zeit': {}, 'um': 0.0, 'ab': 0.0, 'fehler': None, 'von': None, 'eids': []}, threading.Lock()   # ALTER_ECHT_V1
        self.unecht = {}                       # FUEHLER_ECHT_V1: {eid: zuletzt als "misst nicht" gelesen}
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
                    'alter': {'n': len(self._alter['zeit']), 'fehler': self._alter['fehler']},   # ALTER_ECHT_V1
                    'evcc': dict(self.evcc, letzter=dict(self.evcc['letzter']) if self.evcc['letzter'] else None),
                    **({'norm': dict(self.norm, eids=list(self.norm['eids']), unecht=dict(self.unecht))} if self.norm_gewollt else {})}   # NORM_TOR_V1: nur mit --norm-anlage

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
            z = json.loads(o.decode('utf-8')) if o is not None else self.mit_alter(self._norm_json_holen('/api/states/' + q))   # ALTER_ECHT_V1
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

    def standort_eids(self):
        """ALTER_ECHT_V1: jede Entity, die der Standort irgendwo nennt (Rollen, Geraete, Quellen der Normierung)"""
        d = self._norm_json('anlage.json')
        if self._alter['von'] is not d:
            E, L = set(), [d]
            while L:
                x = L.pop()
                if isinstance(x, dict):
                    L.extend(x.values())
                elif isinstance(x, list):
                    L.extend(x)
                elif isinstance(x, str) and RE_EID_GANZ.match(x) and not _norm.ist_norm(x):
                    E.add(x)
            self._alter.update(von=d, eids=sorted(E)[:ALTER_MAX_EIDS])
        return self._alter['eids']

    def alter_echt(self):
        """ALTER_ECHT_V1: {eid: Sekunden, wann sie sich zuletzt gemeldet hat}. Eine Frage hoechstens alle ALTER_FRISCH_S; scheitert sie, gelten die Zeiten der letzten weiter (zu alt, nie zu
        jung). Wirft nie und beruehrt AUSSETZER_V1 nicht."""
        A = self._alter
        if not (ALTER_ECHT and self.norm_dir):
            return {}
        if not self._alter_lock.acquire(timeout=ALTER_FRIST_S + 1.0):
            return A['zeit']
        try:
            if A['um'] <= time.time() < A['ab']:   # um: die Uhr sprang zurueck
                return A['zeit']
            merk = {k: getattr(self._tls, k, None) for k in ('ende', 'aus', 'gestoert')}
            try:
                E = self.standort_eids()
                if not E:
                    return {}
                rest = merk['ende'] - time.monotonic() if merk['ende'] is not None else ALTER_FRIST_S
                self._tls.ende = time.monotonic() + min(ALTER_FRIST_S, max(1.0, rest))
                t = '{%% for e in %s %%}{%% set z = states[e] %%}{%% if z %%}{{ e }} {{ z.last_reported.timestamp() }};{%% endif %%}{%% endfor %%}' % json.dumps(E)
                st, _ct, b = self.weiter('POST', '/api/template', '', json.dumps({'template': t}).encode('utf-8'))
                if st != 200:
                    raise ValueError('Status %s' % st)
                Z = {}
                for x in b.decode('utf-8').split(';'):
                    e, _l, s = x.strip().partition(' ')
                    if s and RE_EID_GANZ.match(e):
                        Z[e] = float(s)
                if not all(math.isfinite(s) for s in Z.values()):
                    raise ValueError('keine Zeit')
                A.update(zeit=Z, um=time.time(), ab=time.time() + ALTER_FRISCH_S, fehler=None)
            except Exception as x:
                A.update(um=time.time(), ab=time.time() + ALTER_PAUSE_S, fehler=type(x).__name__)
            finally:
                for k, w in merk.items():
                    setattr(self._tls, k, w)
            return A['zeit']
        finally:
            self._alter_lock.release()

    def mit_alter(self, z, Z=None):
        """ALTER_ECHT_V1: Zustand (dict) von HA -> derselbe, last_reported auf die echte Zeit gestellt; nie zurueck. z selbst, wenn nichts zu tun ist."""
        s = (self.alter_echt() if Z is None else Z).get(z.get('entity_id')) if isinstance(z, dict) else None
        alt = [t for t in (_norm._zeit(z.get(k)) for k in ('last_updated', 'last_reported')) if t] if s is not None else []
        return z if s is None or not alt or s <= max(alt).timestamp() else dict(z, last_reported=dt.datetime.fromtimestamp(s, dt.timezone.utc).isoformat())

    def alter_setzen(self, eid, b):
        """ALTER_ECHT_V1: Antwort von HA (bytes) auf einen Zustand oder (eid None) die Liste -> dieselbe mit den echten Zeiten; jeder andere Eintrag bleibt Byte fuer Byte. Wirft nie."""
        try:
            Z = self.alter_echt()
            if not Z or eid is not None and eid not in Z:
                return b
            d = json.loads(b.decode('utf-8'))
            if eid is not None:
                y = self.mit_alter(d, Z)
                return b if y is d else json.dumps(y, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
            neu = {x['entity_id']: y for x, y in ((x, self.mit_alter(x, Z)) for x in d if isinstance(x, dict)) if y is not x}
            return self.liste_ersetzen(b, {e: json.dumps(y, ensure_ascii=False, separators=(',', ':')).encode('utf-8') for e, y in neu.items()})[0] if neu else b
        except Exception as x:
            self._alter['fehler'] = type(x).__name__
            return b

    def echt(self, eid, b):
        """FUEHLER_ECHT_V1: Antwort (bytes) auf einen Zustand oder (eid None) die Liste -> dieselbe; eine Temperatur, die an ihrem Ort niemand messen kann, steht darin als unavailable.
        Ohne --norm-anlage und ohne solche Fuehler b selbst. Wirft nie: was hier nicht zu lesen ist, geht hinaus, wie es kam."""
        try:
            sp = _norm.echt_spec(self._norm_json('anlage.json'), self._norm_json('katalog.json')) if self.norm_dir else {}
            if not sp or eid is not None and eid not in sp:
                return b
            z = json.loads(b.decode('utf-8'))
            neu = {}
            for x in [z] if eid is not None else z:
                y = _norm.echt_zustand(x, sp[x['entity_id']]) if isinstance(x, dict) and x.get('entity_id') in sp else x
                if y is not x:
                    neu[x['entity_id']] = json.dumps(y, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
            with self.lock:
                for e in [eid] if eid is not None else sp:
                    self.unecht.pop(e, None)
                self.unecht.update({e: jetzt_iso() for e in neu})
            return b if not neu else neu[eid] if eid is not None else self.liste_ersetzen(b, neu)[0]
        except Exception as e:
            self.norm_fehler('Fuehler nicht geprueft: %s' % type(e).__name__)
            return b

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
        return self.liste_ersetzen(b, ov)

    def liste_ersetzen(self, b, ov):
        """Listen-Antwort (bytes) und {eid: Bytes des Eintrags} -> (bytes, Zahl): ersetzt oder hinten angehaengt, alle anderen Eintraege byte-gleich."""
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
                    r_ = (200, tor.echt(eid, tor.norm_einzeln(eid, sp)))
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
        if m == 'GET' and st == 200 and (eid is not None or pfad == '/api/states'):
            b = tor.alter_setzen(eid, b)   # ALTER_ECHT_V1: vor dem Overlay und vor den Norm-Entities, die ihr Alter aus den Quellen nehmen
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
        if m == 'GET' and st == 200 and (eid is not None or pfad == '/api/states'):
            b = tor.echt(eid, b)   # FUEHLER_ECHT_V1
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


def __getattr__(name):   # PRUEFTEIL_V1: Selbsttest und Attrappen liegen in pruef/lesetor_teil.py und kommen erst, wenn jemand sie braucht
    if name not in ('selbsttest',):
        raise AttributeError(name)
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'lesetor', name)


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
        return __getattr__('selbsttest')()
    if a.dienst:
        return dienst(a)
    ap.print_help()
    return 2


if __name__ == '__main__':
    sys.exit(main())
