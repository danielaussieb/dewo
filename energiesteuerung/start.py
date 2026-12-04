# -*- coding: ascii -*-
"""start.py -- Startskript der App "DEWO Energiesteuerung" (APP_START_V4, 03.12.2026, Bauplan S9 Teil 1b "Planer in der App im Schatten", Buendel
e3512f; vorher APP_START_V3 e3412d, APP_START_V2 DEWO_V1 01.12.2026, APP_START_V1 Stufe 1). Rueckweg: ein --zurueck e3512f (Vorlage) bzw. in der App
die Option stuetze_von leeren (Schatten aus) oder App 0.3.0 aus dem Teil-Backup.
Neu in V4:
  KETTE_SCHATTEN_V1  der Planer (verteiler.py, zeitstrahl.py) rechnet im Schatten mit -- NUR am eigenen Standort (nie am Pruefstandort, auch nicht
                     mit gesetzter Option) und nur mit der Option stuetze_von (host:port des Motors auf dem Rechner des Standorts, im eigenen Netz;
                     leer = aus, die App ist dann wie 0.3.0). Der Kettencode kommt zur Laufzeit vom Rechner (GET /api/v1/stuetze, STUETZE_V1), nie aus
                     dem Repository; die App prueft jede Datei selbst (Pfad relativ, ohne '..', ohne Punkt, nie Marker/Schluessel/Stellweg-Test, md5,
                     Groesse) und rechnet nur, wenn ALLE code-Dateien mit richtiger md5 liegen. Kettenheim /data/kette (HOME der Skripte), Standort
                     ueber ANLAGE_DIR=/data/anlage und den Verweis /data/kette/anlage -> /data/anlage. HA nur ueber das Lesetor (basis/lesetor.py,
                     eigener Prozess, 127.0.0.1:8771; Schreibversuche abgelegt, nie weitergereicht); die Skripte sehen nur HASS_URL=Tor und einen
                     Platzhalter, nie den Zugang der App. Takt 7-59/15 Verteiler (90 s), 9-59/15 Zeitstrahl (60 s), vor jedem Lauf die Stuetze
                     abgleichen; Status /data/kette_status.json. Der Motor der App, /data/motor, T4, Discovery, Waechter-Takt: wie V3.
  PLAN_EIGEN_V1      die Auskunft verteiler_plan liefert nur einen Plan, den die App SELBST gerechnet hat: nach jedem Verteiler-Lauf mit rc 0 die
                     neu geschriebene plan_*.json (nie ein Saat-Name aus /data/kette_saat.json) als Kopie /data/kette_plan.json; kette_status.json
                     traegt plan_datei/plan_md5 dieses Laufs (sonst null). Lesetor-Startfehler (rc 2): Neustart erst nach wachsender Pause (10 s x3
                     bis 600 s), Grund in lesetor.startfehler. Motor und Skripte ohne SUPERVISOR_TOKEN und HASSIO_TOKEN (der Supervisor setzt beide).
  APP_T4_V4          dazu: stuetze_von nur host:port (Host privates IPv4-Netz RFC 1918 oder Name ohne Schema/Pfad/Zugang; Port 1-65535) --
                     sonst verweigert NUR der Schatten (die App laeuft wie 0.3.0 und meldet den Grund im Protokoll und im Status).
Neu in V3 (e3412d):
  EIGEN_STANDORT_V1  ohne Option pruefstandort nimmt die App den Standort aus ihrem Konfigurationsordner (map addon_config, in der App /config,
                     nur lesend): /config/anlage.json -> /data/anlage/anlage.json bei jedem Start (atomar); /config/waechter_namen.json ->
                     /data/motor/waechter_namen.json (die Standort-Tabelle des Waechters). Beide Dateien gehoeren dem Standort, nie dem Repository.
  APP_T4_V3          T4 kennt zwei Arten: der Pruefstandort aus Attrappen (wie V1/V2) und ein eigener Standort -- der nur im LESELAUF:
                     motor.json (wirksam: Vorgabe + /data) "betrieb" leselauf, "selbsttest_geraete" false (der Motor fragt nie ein Geraet,
                     auch den Gen24 nicht), Mitschnitt-Grenze hoechstens 300 MB, keine Geraeteadresse im Standort (adressen leer, keine
                     IP und keine URL im Text). Fuer beide: jeder Stellweg in nicht_scharf mit Grund, kein SCHARF_OK, kein Stellweg-Test, kein
                     Schluessel des Schreibwegs (/data/motor/.schluessel -- ohne ihn antwortet jeder POST des Motors 503).
  DISCOVERY_OPTION_V1 Option discovery (Vorgabe an): aus -> die App meldet sich nicht bei der Integration (kein "entdeckt" in HA).
  WAECHTER_TAKT_V1   eigener Standort mit Standort-Tabelle: der Waechter des Motors (motor/waechter.py --cron, lesend: ein GET /api/states)
                     laeuft wie auf dem Rechner zu den Minuten 1-59/5 (dazu einmal beim Start), timeout 240 s, ueber den Verweis
                     /data/motor/waechter.py -> Code der App (er findet seine Tabelle neben sich und schreibt /data/motor/lauf/waechter.json,
                     die der Motor unter GET /api/v1/waechter ausliefert). Kein Motor-Code geaendert.

Die App traegt den Motor (motor/, basis/) als DIESELBEN Dateien wie der Rechner, auf dem er bisher laeuft (eine Wahrheit). Dieses Skript
passt nur die Umgebung an, nie den Motor:
  HOME=/data (alles, was der Motor unter ~ liest und schreibt, liegt in /data und kommt mit in die Sicherung der App),
  ~/basis -> Verweis auf den Code der App (der Motor laedt ~/basis), ANLAGE_DIR=/data/anlage,
  ~/.wp_env mit dem Zugang ueber den Supervisor-Proxy (0600; bei jedem Start neu; von der Sicherung ausgenommen, config.yaml backup_exclude),
  ~/motor/motor.json: fehlende Schluessel aus der Vorgabe der App (vorhandene bleiben -- /data ist die Wahrheit),
  keine Crontab: der Motor findet als `crontab` den Ordner ohne_cron/ (Antwort wie cron ohne Crontab) -> Leselauf ohne Takte, Status OK.
  Was es in der App nicht gibt (Crontab, Journal, systemd, das Fuehren der Takte, der Geraete-Selbsttest) meldet der Motor als "nicht da",
  nicht als Fehler: Leselauf, 0 Takte, Quelle Dateien, selbsttest_geraete false in der Vorgabe.
Reihenfolge: Optionen -> Standort (/data/anlage: Katalog der App immer aktuell; mit Option pruefstandort der Pruefstandort der App) ->
T4-Pruefung VOR dem Motorstart (sonst VERWEIGERT, rc 1) -> Umgebung -> Messungen B3/B4 (nur lesen) -> Motor -> nach dem ersten
Lebenszeichen Discovery an den Supervisor -> Zustand des Motors bei jeder Aenderung ins Protokoll. SIGTERM/SIGINT gehen an den Motor;
er hat 50 s fuer seinen sauberen Stopp.

T4 Pruefstandort (wie V1): 'standort' beginnt mit 'Pruefstandort', jede Entity heisst <domain>.pruef_..., keine Adresse ausser
Beispiel/Loopback. T4 eigener Standort: siehe APP_T4_V3. Gemeinsam: siehe APP_T4_V3.

Aufrufe:  start.py                       der Dienst (CMD der App)
          start.py --t4 ANLAGE_DIR [DATA_DIR] [--stuetze-von HOST:PORT]   nur die T4-Pruefung; vorletzte Zeile 'ART pruefstandort|eigen',
                                         letzte 'T4 OK' (rc 0) oder 'T4 VERWEIGERT' (rc 1); motor.json wirksam = Vorgabe der App +
                                         DATA_DIR/motor/motor.json; mit --stuetze-von davor eine Zeile 'SCHATTEN an|aus: Grund' (V4, aendert rc nicht)
Umgebung (nur fuer Proben ausserhalb der App): ES_DATA (/data), ES_APP (Ordner dieser Datei), ES_SUPERVISOR (http://supervisor),
ES_PY (Interpreter des Motors, Vorgabe dieser), ES_WARTE_GESUND (60), ES_KONFIG (/config, der Konfigurationsordner der App);
V4: ES_TOR_PORT (8771), ES_AUSKUNFT_PORT (8772), ES_AUSKUNFT_BIND (0.0.0.0), ES_KETTE_SOFORT (1 = ein Lauf gleich nach dem Start),
ES_KETTE_TAKT_S (Sekunden zwischen erzwungenen Laeufen statt der Minuten 7/9), ES_KETTE_ZEIT_S (Zeitlimit beider Schritte); nur Proben.
"""
import hashlib
import ipaddress
import datetime
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from urllib.parse import urlsplit

VERSION = 'APP_START_V4'   # S9 Teil 1b (e3512f): KETTE_SCHATTEN_V1, APP_T4_V4; V3 (e3412d): EIGEN_STANDORT_V1, APP_T4_V3, DISCOVERY_OPTION_V1, WAECHTER_TAKT_V1
APP = os.environ.get('ES_APP') or os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get('ES_DATA') or '/data'
KONFIG = os.environ.get('ES_KONFIG') or '/config'   # EIGEN_STANDORT_V1: map addon_config (nur lesend) -- hier legt der Standort seine Dateien ab
GRENZE_MB_MAX = 300           # APP_T4_V3: der Mitschnitt darf die Platte des Geraets nicht fuellen
WAECHTER_TAKT_MIN, WAECHTER_VERSATZ, WAECHTER_ZEIT_S = 5, 1, 240   # WAECHTER_TAKT_V1: wie die Takt-Liste des Rechners (1-59/5, timeout 240)
SUP = (os.environ.get('ES_SUPERVISOR') or 'http://supervisor').rstrip('/')
PY = os.environ.get('ES_PY') or sys.executable
PORT_VORGABE = 8770
STOPP_S = 50
SERVICE = 'energiesteuerung'
OHNE_CRON = 'ohne_cron'   # DEWO_V1: Ordner mit `crontab` (Antwort wie cron ohne Crontab), steht im PATH des Motors vorn
BEISPIEL_NETZE = [ipaddress.ip_network(n) for n in ('127.0.0.0/8', '192.0.2.0/24', '198.51.100.0/24', '203.0.113.0/24', '0.0.0.0/32', '::1/128', '2001:db8::/32')]
BEISPIEL_NAMEN = ('.example', '.invalid', '.test', '.localhost', '.example.com', '.example.net', '.example.org')
EID_PRUEF = re.compile(r'^[a-z_]+\.pruef_[a-z0-9_]+\Z')
EID_IRGEND = re.compile(r'\b(?:sensor|binary_sensor|switch|number|select|input_number|input_boolean|input_select|input_text|input_datetime|button|'
                        r'climate|water_heater|light|cover|fan|counter|timer|automation|script|weather|device_tracker|person|zone|sun|update)\.[a-z0-9_]+')
IPV4 = re.compile(r'(?<![\d.])(\d{1,3}(?:\.\d{1,3}){3})(?![\d.])')


def log(text):
    print('[energiesteuerung] %s' % text, flush=True)


# ---------------------------------------------------------------- T4
def _ip_beispiel(s):
    try:
        a = ipaddress.ip_address(s)
    except ValueError:
        return None
    return any(a in n for n in BEISPIEL_NETZE if n.version == a.version)


def _host_beispiel(h):
    h = (h or '').lower().rstrip('.')
    if not h:
        return False
    b = _ip_beispiel(h)
    if b is not None:
        return b
    return h == 'localhost' or h in ('example.com', 'example.net', 'example.org') or h.endswith(BEISPIEL_NAMEN)


def _entities(d):
    out = []
    for x in d.get('dinge') or []:
        for v in ((x or {}).get('rollen') or {}).values():
            out += v if isinstance(v, list) else [v]
    for v in (d.get('zuordnung') or {}).values():
        out += v if isinstance(v, list) else [v]
    return [e for e in out if e is not None]


def motor_cfg_wirksam(data_dir):
    """APP_T4_V3: motor.json, wie motor_json() sie beim Start bildet -- die Vorgabe der App, darueber was in data_dir/motor/motor.json steht
    (vorhandene Schluessel gewinnen; eine kaputte Datei ersetzt motor_json() durch die Vorgabe). Schreibt nichts."""
    try:
        v = json.load(open(os.path.join(APP, 'vorgabe', 'motor.json'), encoding='utf-8'))
        v = v if isinstance(v, dict) else {}
    except (OSError, ValueError):
        v = {}
    try:
        d = json.load(open(os.path.join(data_dir, 'motor', 'motor.json'), encoding='utf-8'))
        d = d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        d = {}
    return dict(v, **d)


def t4_art(d):
    """APP_T4_V3: 'pruefstandort' (Attrappen) oder 'eigen' (der Standort eines Hauses)."""
    return 'pruefstandort' if str((d or {}).get('standort') or '').startswith('Pruefstandort') else 'eigen'


def t4_lage(anlage_dir, data_dir, cfg=None):
    """APP_T4_V3 -> (art, Gruende). Leer = Start erlaubt. Nennt nie einen gefundenen Wert, nur Schluessel und Zahlen."""
    g = []
    pa, pk = os.path.join(anlage_dir, 'anlage.json'), os.path.join(anlage_dir, 'katalog.json')
    try:
        text = open(pa, encoding='utf-8').read()
        d = json.loads(text)
    except (OSError, ValueError) as x:
        return None, ['anlage.json fehlt oder ist kein JSON (%s)' % type(x).__name__]
    try:
        k = json.load(open(pk, encoding='utf-8'))
    except (OSError, ValueError) as x:
        return None, ['katalog.json fehlt oder ist kein JSON (%s)' % type(x).__name__]
    if not isinstance(d, dict):
        return None, ['anlage.json ist kein Objekt']
    art = t4_art(d)
    adr = d.get('adressen') or {}
    ips = [i for i in IPV4.findall(text) if _ip_beispiel(i) is not True]
    if art == 'pruefstandort':
        E = _entities(d)
        schlecht = [e for e in E if not (isinstance(e, str) and EID_PRUEF.match(e))]
        if schlecht:
            g.append('%d Entities ohne Praefix pruef_ in dinge/zuordnung' % len(schlecht))
        fremd = sorted({m for m in EID_IRGEND.findall(text) if not EID_PRUEF.match(m)})
        if fremd:
            g.append('%d Entity-Kennungen ohne Praefix pruef_ im Text von anlage.json' % len(fremd))
        if not isinstance(adr, dict):
            g.append('adressen ist kein Objekt')
        else:
            n = 0
            for _name, url in adr.items():
                try:
                    h = urlsplit(str(url)).hostname
                except ValueError:
                    h = None
                if not _host_beispiel(h):
                    n += 1
            if n:
                g.append('%d Adressen, die keine Beispiel- oder Loopback-Adresse sind' % n)
        if ips:
            g.append('%d IP-Adressen im Text von anlage.json, die keine Beispiel- oder Loopback-Adresse sind' % len(ips))
    c = motor_cfg_wirksam(data_dir) if cfg is None else cfg   # APP_T4_V3 (Zweitpruefer e3412d KANN-4): Leselauf und kein Geraete-Selbsttest fuer BEIDE Arten
    if str(c.get('betrieb', 'leselauf')) != 'leselauf':
        g.append('nur im Leselauf: motor.json "betrieb" ist nicht leselauf')
    if c.get('selbsttest_geraete') is not False:
        g.append('nur ohne Geraete-Selbsttest: motor.json "selbsttest_geraete" ist nicht false')
    if art != 'pruefstandort':   # APP_T4_V3: eigener Standort -- dazu ohne Geraeteadresse, Mitschnitt begrenzt
        if c.get('mitschnitt'):
            gr = c.get('mitschnitt_grenze_mb', GRENZE_MB_MAX)
            if isinstance(gr, bool) or not isinstance(gr, (int, float)) or not 0 < gr <= GRENZE_MB_MAX:
                g.append('Mitschnitt-Grenze motor.json "mitschnitt_grenze_mb" nicht zwischen 0 und %d MB' % GRENZE_MB_MAX)
        if adr:
            g.append('eigener Standort im Leselauf ohne Geraeteadresse: %d Eintraege in adressen' % (len(adr) if isinstance(adr, dict) else 1))
        if ips:
            g.append('%d IP-Adressen im Text von anlage.json (eigener Standort: keine Geraeteadresse)' % len(ips))
        if '://' in text:
            g.append('%d URLs im Text von anlage.json (eigener Standort: keine Geraeteadresse)' % text.count('://'))
    SW = sorted((k.get('stellwege') or {}) if isinstance(k, dict) else {})
    NS = d.get('nicht_scharf')
    if not isinstance(NS, dict):
        g.append('nicht_scharf fehlt (jeder Stellweg muss nicht scharf sein)')
    else:
        offen = [s for s in SW if not (isinstance(NS.get(s), str) and NS[s].strip())]
        if offen:
            g.append('nicht_scharf: %d von %d Stellwegen ohne Eintrag mit Grund (%s)' % (len(offen), len(SW), ', '.join(offen)))
    if not SW:
        g.append('Katalog ohne stellwege')
    marker, tests = 0, 0
    for w, dirs, files in os.walk(data_dir):
        marker += sum(1 for f in files + dirs if f == 'SCHARF_OK')   # Zweitpruefer e3412d KANN-3: auch als Ordner/Verweis (motor.py: os.path.exists)
        if os.path.basename(w) == 'stellweg_test' and (files or dirs):
            tests += 1
    if marker:
        g.append('%d Marker-Dateien SCHARF_OK unter %s' % (marker, data_dir))
    if tests:
        g.append('Stellweg-Test unter %s vorhanden' % data_dir)
    if os.path.lexists(os.path.join(data_dir, 'motor', '.schluessel')):   # APP_T4_V3: ohne Schluessel antwortet jeder POST des Motors 503
        g.append('Schluessel des Schreibwegs unter %s/motor vorhanden' % data_dir)
    return art, g


def t4_pruefen(anlage_dir, data_dir, cfg=None):
    """-> Liste der Gruende (leer = Start erlaubt); wie V2 aufrufbar (T4-Probe des Referenzstandorts)."""
    return t4_lage(anlage_dir, data_dir, cfg)[1]


def pruefe_basis(anlage_dir):
    """basis.anlage.pruefe() am Standort (nur Bericht, kein Startgrund): -> (n Befunde, erster) oder (None, Fehler)."""
    try:
        os.environ['ANLAGE_DIR'] = anlage_dir
        if APP not in sys.path:
            sys.path.insert(0, APP)
        from basis import anlage as a
        a.neu_laden()
        f = a.pruefe()
        return len(f), (f[0] if f else '')
    except Exception as x:   # noqa: BLE001 -- nur Bericht
        return None, '%s: %s' % (type(x).__name__, str(x)[:160])


# ---------------------------------------------------------------- Vorbereitung
def optionen():
    p = os.environ.get('ES_OPTIONEN') or os.path.join(DATA, 'options.json')
    try:
        d = json.load(open(p, encoding='utf-8'))
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def _kopie_atomar(quelle, ziel):
    """DEWO_V1: ziel = quelle (Temp-Datei + os.replace, 644). -> True, wenn sich etwas geaendert hat."""
    neu = open(quelle, 'rb').read()
    try:
        if open(ziel, 'rb').read() == neu:
            return False
    except OSError:
        pass
    os.makedirs(os.path.dirname(ziel), exist_ok=True)
    with open(ziel + '.neu', 'wb') as f:
        f.write(neu)
    os.chmod(ziel + '.neu', 0o644)
    os.replace(ziel + '.neu', ziel)
    return True


def standort(o, ad):
    """DEWO_V1: /data/anlage vorbereiten. -> None (weiter) oder Grund (VERWEIGERT). Der Katalog ist Teil der App (dieselbe Datei wie der Motor
    sie kennt) und wird bei jedem Start aktuell gehalten; der Standort (anlage.json) gehoert dem Nutzer -- mit der Option pruefstandort
    ist er der Pruefstandort der App und wird dann ebenfalls aktuell gehalten (die Attrappe folgt dem Katalog: jeder Stellweg nicht scharf).
    EIGEN_STANDORT_V1: ohne die Option kommt er aus dem Konfigurationsordner der App (KONFIG/anlage.json, dazu KONFIG/waechter_namen.json),
    sonst bleibt der in /data; ohne beides VERWEIGERT."""
    if o.get('pruefstandort') is True:
        if _kopie_atomar(os.path.join(APP, 'pruefstandort_attrappe', 'anlage.json'), os.path.join(ad, 'anlage.json')):
            log('Pruefstandort der App nach %s geschrieben (Option pruefstandort)' % ad)
    else:
        if os.path.isfile(os.path.join(KONFIG, 'anlage.json')):
            if _kopie_atomar(os.path.join(KONFIG, 'anlage.json'), os.path.join(ad, 'anlage.json')):
                log('Standort aus dem Konfigurationsordner der App nach %s geschrieben' % ad)
            else:
                log('Standort aus dem Konfigurationsordner der App: unveraendert')
        if os.path.isfile(os.path.join(KONFIG, 'waechter_namen.json')):
            if _kopie_atomar(os.path.join(KONFIG, 'waechter_namen.json'), os.path.join(DATA, 'motor', 'waechter_namen.json')):
                log('Standort-Tabelle des Waechters aus dem Konfigurationsordner der App geschrieben')
        if not os.path.isfile(os.path.join(ad, 'anlage.json')):
            return ('kein Standort unter %s -- anlage.json in den Konfigurationsordner der App legen (in der App %s) oder Option '
                    'pruefstandort: true' % (ad, KONFIG))
    if _kopie_atomar(os.path.join(APP, 'anlage', 'katalog.json'), os.path.join(ad, 'katalog.json')):
        log('Katalog der App nach %s geschrieben' % ad)
    return None


def env_schreiben(tk):
    p = os.path.join(DATA, '.wp_env')
    fd = os.open(p + '.neu', os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w', encoding='ascii') as f:
        f.write('HASS_URL=%s/core\n' % SUP)
        f.write('HASS_' + 'TOKEN=' + tk + '\n')
    os.chmod(p + '.neu', 0o600)
    os.replace(p + '.neu', p)


def basis_verweis():
    """DEWO_V1: der Motor laedt ~/basis (prueft ~/basis/anlage.py) -- in der App ist das der Code der App, nie eine Kopie."""
    z, q = os.path.join(DATA, 'basis'), os.path.join(APP, 'basis')
    if os.path.islink(z) and os.readlink(z) == q:
        return
    if os.path.islink(z) or os.path.isfile(z):
        os.remove(z)
    elif os.path.isdir(z):
        shutil.rmtree(z)
    os.symlink(q, z)
    log('~/basis verweist auf den Code der App')


def motor_json():
    """/data/motor/motor.json: fehlende Schluessel aus der Vorgabe der App, vorhandene bleiben (/data ist die Wahrheit). -> port"""
    z = os.path.join(DATA, 'motor', 'motor.json')
    v = json.load(open(os.path.join(APP, 'vorgabe', 'motor.json'), encoding='utf-8'))
    try:
        d = json.load(open(z, encoding='utf-8'))
        if not isinstance(d, dict):
            raise ValueError('kein Objekt')
        alt = True
    except (OSError, ValueError):
        d, alt = {}, False
    neu = sorted(k for k in v if k not in d)
    if neu or not alt:
        for k in neu:
            d[k] = v[k]
        os.makedirs(os.path.dirname(z), exist_ok=True)
        with open(z + '.neu', 'w', encoding='ascii') as f:
            f.write(json.dumps(d, ensure_ascii=True, indent=1, sort_keys=True) + '\n')
        os.replace(z + '.neu', z)
        log('motor.json %s (Schluessel aus der Vorgabe der App: %s)' % ('ergaenzt' if alt else 'angelegt', ', '.join(neu)))
    try:
        return int(d.get('port', PORT_VORGABE))
    except (ValueError, TypeError):
        return PORT_VORGABE


def messung_b3(ziele):
    """B3: je Ziel host:port (Option lan_probe, mehrere mit Komma) ein TCP-Connect -- nichts gesendet."""
    if not ziele:
        log('MESSUNG B3 aus (Option lan_probe leer)')
        return
    for i, ziel in enumerate(z.strip() for z in ziele.split(',') if z.strip()):
        try:
            h, p = ziel.rsplit(':', 1)
            p = int(p)
        except ValueError:
            log('MESSUNG B3 Ziel %d ungueltig (erwartet host:port)' % (i + 1))
            continue
        t0 = time.time()
        try:
            with socket.create_connection((h, p), timeout=3):
                log('MESSUNG B3 Ziel %d TCP-Connect ins LAN: verbunden (%.0f ms)' % (i + 1, (time.time() - t0) * 1000))
        except socket.timeout:
            log('MESSUNG B3 Ziel %d TCP-Connect ins LAN: Zeitablauf 3 s' % (i + 1))
        except OSError as x:
            log('MESSUNG B3 Ziel %d TCP-Connect ins LAN: %s' % (i + 1, type(x).__name__))


def messung_b4():
    """B4: ist homeassistant_config gemappt? Nur lesen (Liste, os.access) -- nichts geschrieben."""
    for p in ('/homeassistant', '/config'):
        if os.path.isdir(p):
            try:
                n = len(os.listdir(p))
            except OSError as x:
                n = type(x).__name__
            log('MESSUNG B4 %s da . Eintraege %s . configuration.yaml %s . beschreibbar laut os.access %s' % (
                p, n, 'ja' if os.path.isfile(os.path.join(p, 'configuration.yaml')) else 'nein', 'ja' if os.access(p, os.W_OK) else 'nein'))
        else:
            log('MESSUNG B4 %s fehlt' % p)


def http_json(url, daten=None, tk=None, zeit=10):
    kopf = {'Content-Type': 'application/json'}
    if tk:
        kopf['Authorization'] = 'Bearer ' + tk
    req = urllib.request.Request(url, data=None if daten is None else json.dumps(daten).encode(), headers=kopf, method='GET' if daten is None else 'POST')
    with _OHNE_PROXY.open(req, timeout=zeit) as r:   # OHNE_UMWEG_V1 (V4): Supervisor und Motor -- ohne Proxy, ohne Umleitung
        return r.status, json.loads(r.read().decode('utf-8') or '{}')


def discovery(tk, port, version):
    host = socket.gethostname()
    cfg = {'host': host, 'port': port, 'schnittstelle': 1, 'version': version, 'app': VERSION}
    if not tk:
        log('DISCOVERY nicht gesendet: kein Token der App')
        return
    try:
        code, d = http_json(SUP + '/discovery', {'service': SERVICE, 'config': cfg}, tk)
        log('DISCOVERY gesendet: host %s port %d -> HTTP %s %s' % (host, port, code, (d.get('result') if isinstance(d, dict) else '?')))
    except urllib.error.HTTPError as x:
        log('DISCOVERY abgelehnt: HTTP %s' % x.code)
    except Exception as x:   # noqa: BLE001
        log('DISCOVERY fehlgeschlagen: %s' % type(x).__name__)


def motor_umgebung(ad):
    """DEWO_V1: die Umgebung des Motors -- HOME=/data, Code der App im PYTHONPATH, ohne_cron/ vorn im PATH, kein Token in der Umgebung."""
    env = dict(os.environ, HOME=DATA, ANLAGE_DIR=ad, PYTHONPATH=APP, PYTHONDONTWRITEBYTECODE='1',
               PATH=os.path.join(APP, OHNE_CRON) + os.pathsep + (os.environ.get('PATH') or '/usr/local/bin:/usr/bin:/bin'))
    for k in ('SUPERVISOR_TOKEN', 'HASSIO_TOKEN', 'HASS_URL', 'HASS_TOKEN'):   # der Motor liest den Zugang nur aus ~/.wp_env der App (basis/zugang.py: die
        env.pop(k, None)                                     # Umgebung gewinnt -- ein HASS_* von aussen haette Vorrang vor der Datei)
    return env


# ---------------------------------------------------------------- Waechter (WAECHTER_TAKT_V1)
def waechter_verweis():
    """/data/motor/waechter.py -> Code der App. Der Waechter findet seine Standort-Tabelle neben dem Pfad, mit dem er gestartet wird
    (abspath, nicht realpath), und laedt basis aus dem Ordner darueber (/data/basis -> Code der App) -- wie ~/motor/ auf dem Rechner."""
    z, q = os.path.join(DATA, 'motor', 'waechter.py'), os.path.join(APP, 'motor', 'waechter.py')
    if os.path.islink(z) and os.readlink(z) == q:
        return z
    if os.path.lexists(z):
        os.remove(z)
    os.symlink(q, z)
    return z


def waechter_lauf(env):
    """ein Lauf wie der Takt des Rechners -> (rc, letzte Zeile). Ausgabe nach /data/motor/lauf/waechter.log (ueberschrieben)."""
    lp = os.path.join(DATA, 'motor', 'lauf', 'waechter.log')
    os.makedirs(os.path.dirname(lp), exist_ok=True)
    with open(lp, 'w', encoding='utf-8') as f:
        try:
            rc = subprocess.run([PY, '-B', os.path.join(DATA, 'motor', 'waechter.py'), '--cron'], env=env, cwd=DATA, stdout=f,
                                stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, timeout=WAECHTER_ZEIT_S).returncode
        except subprocess.TimeoutExpired:
            rc = 'Zeit %d s' % WAECHTER_ZEIT_S
    try:
        z = [x for x in open(lp, encoding='utf-8', errors='replace').read().splitlines() if x.strip()]
    except OSError:
        z = []
    return rc, (z[-1][:200] if z else '-')


def waechter_takt(stopp, env, kind):
    """einmal beim Start, dann zu den Minuten WAECHTER_VERSATZ, +WAECHTER_TAKT_MIN, ... (1-59/5); ins Protokoll nur der erste Lauf und Fehler."""
    erster, letzte = True, None
    while not stopp.is_set() and kind.poll() is None:
        jetzt = time.time()
        m = int(jetzt // 60)
        if erster or (time.localtime(jetzt).tm_min % WAECHTER_TAKT_MIN == WAECHTER_VERSATZ and m != letzte):
            letzte = m
            rc, z = waechter_lauf(env)
            if erster or rc != 0 or ' FEHL' in z:
                log('WAECHTER rc %s . %s' % (rc, z))
            erster = False
        stopp.wait(5)


# ---------------------------------------------------------------- Schatten (KETTE_SCHATTEN_V1, APP_T4_V4)
KETTE = os.path.join(DATA, 'kette')                     # HOME der Planungs-Skripte (Kettenheim)
KETTE_STATUS = os.path.join(DATA, 'kette_status.json')  # Status je Lauf (das Lesetor liefert ihn als Datei kette_status aus)
KETTE_PLAN = os.path.join(DATA, 'kette_plan.json')      # PLAN_EIGEN_V1: Kopie des letzten Plans, den die App SELBST gerechnet hat (Auskunft verteiler_plan)
KETTE_SAAT = os.path.join(DATA, 'kette_saat.json')      # PLAN_EIGEN_V1: Namen der Saat-Dateien aus der Stuetze (nie ein eigener Plan)
TOR_MIN_ZUGANG = 32                                     # das Lesetor startet mit einem kuerzeren Zugang nicht (rc 2)
KETTE_STAND = os.path.join(DATA, 'kette_stuetze.json')  # was die Stuetze geliefert hat (ausserhalb des Kettenheims: nie von dort ueberschreibbar)
LT_ABLAGE = os.path.join(DATA, 'lesetor', 'ablage')
TOR_PORT = int(os.environ.get('ES_TOR_PORT') or 8771)
AUSKUNFT_PORT = int(os.environ.get('ES_AUSKUNFT_PORT') or 8772)
AUSKUNFT_BIND = os.environ.get('ES_AUSKUNFT_BIND') or '0.0.0.0'
KETTE_SCHRITTE = (('verteiler', 7, 90, 'verteiler/cron.log'), ('zeitstrahl', 9, 60, 'zeitstrahl.log'))   # Minute % 15, Zeitlimit s (wie takt.py), Log
_ZEIT_PROBE = float(os.environ.get('ES_KETTE_ZEIT_S') or 0)   # nur Proben: ein kuerzeres Zeitlimit fuer beide Schritte
if _ZEIT_PROBE > 0:
    KETTE_SCHRITTE = tuple((n_, m_, _ZEIT_PROBE, l_) for n_, m_, _z, l_ in KETTE_SCHRITTE)
STUETZE_ZEIT_S = 15
STUETZE_ABRUF_S = float(os.environ.get('ES_STUETZE_ABRUF_S') or 30)      # FRIST_V1: Gesamtfrist je Abruf (ES_: nur Proben)
STUETZE_ABGLEICH_S = float(os.environ.get('ES_STUETZE_ABGLEICH_S') or 120)   # FRIST_V1: Gesamtfrist je Abgleich
TOR_NEUSTART_S = 10
TOR_PAUSE_MAX_S = 600   # Startfehler des Lesetors (rc 2): Pause waechst x3 bis hierher, nie ein Neustart im Sekundentakt
STUETZE_DATEI_MAX = 5 * 1024 * 1024
STUETZE_SUMME_MAX = 40 * 1024 * 1024
STUETZE_N_MAX = 400   # wie der Motor (STUETZE_V1)
STUETZE_LISTE_MAX = 2 * 1024 * 1024
HEIM_MAX_MB = 500                                       # Kettenheim groesser -> kein Lauf (die Platte des Geraets fuellt sich nicht still)
LOG_MAX_B, LOG_REST_B = 1024 * 1024, 256 * 1024
ARTEN = ('code', 'wert', 'saat', 'marke')
NIE_TEIL = {'SCHARF_OK', 'Z4_OK', '__pycache__'}   # Marker: T4 zaehlt sie unter /data (Start-Hindernis der App) -- die Stuetze liefert keine
AUSLASSEN_TEIL = {'stellweg_test'}   # Berichte der Stellweg-Tests: T4 verweigert den Start, wenn unter /data einer liegt -> nie abgelegt, nur gezaehlt
NIE_OBEN = {'anlage', 'kette_status.json'}   # anlage/ = Verweis auf den Standort der App (/data/anlage) -- nie aus der Stuetze
NIE_WORT_S = re.compile(r'token|secret|passw|cred|schluessel|key', re.I)   # wie die Verbote des Motors (STUETZE_V1)
# wortgleich aus motor/motor.py STUETZE_V1 (MOTOR_V9): Marker als ANFANG jedes Glieds, feste Dateien, Spiegel-Muster
STUETZE_MARKER_NEIN = ('SCHARF_OK', 'Z4_OK')
STUETZE_FEST_NEIN = ('motor/not_aus.json', 'motor/scharf.json', 'motor/staende.json', 'motor/motor.json', 'motor/stuetze.json')
STUETZE_SPIEGEL_NEIN = re.compile(r'(^|/)(\.[^/]*|wp|archiv|influx\w*|haos_out|__pycache__|node_modules)(/|$)|\.(log|gz|tgz|pkl|sqlite|db|bak\w*)$'
                                  r'|\.bak_|\.vor_|token|secret|passw|cred', re.I)
PFAD_ZEICHEN = re.compile(r'^[A-Za-z0-9_][A-Za-z0-9_.+-]{0,127}\Z')
HOST_NAME = re.compile(r'^(?=.{1,253}\Z)[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)*\Z')
PRIVAT = [ipaddress.IPv4Network((a_ << 24 | b_ << 16, p_)) for a_, b_, p_ in ((10, 0, 8), (172, 16, 12), (192, 168, 16))]   # RFC 1918 (ohne Adress-Text)
MD5_LEER = hashlib.md5(b'').hexdigest()
class _KeinUmweg(urllib.request.HTTPRedirectHandler):
    """OHNE_UMWEG_V1: eine Umleitung (301/302/303/307/308) wird nie befolgt -- sie ist ein Fehler (kein Lauf, Grund im Status)."""
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise urllib.error.HTTPError(req.full_url, code, 'Umleitung nicht erlaubt', headers, fp)


_OHNE_PROXY = urllib.request.build_opener(urllib.request.ProxyHandler({}), _KeinUmweg)   # nie ueber einen Proxy, nie einer Umleitung nach


def jetzt_iso():
    return datetime.datetime.now().astimezone().isoformat(timespec='seconds')


class SchattenFehler(Exception):
    """Grund, warum kein Lauf stattfindet (ein Satz, ohne Inhalt einer Datei, ohne Zugang)."""


def stuetze_von_pruefen(s):
    """APP_T4_V4: Option stuetze_von -> (host, port, None) oder (None, None, Grund). Leer -> (None, None, None) = aus."""
    s = str(s or '').strip()
    if not s:
        return None, None, None
    if '://' in s or '/' in s or '@' in s or '?' in s or '#' in s or any(c.isspace() for c in s):
        return None, None, 'stuetze_von: nur host:port, ohne Schema, Pfad oder Zugangsdaten'
    h, sep, p = s.rpartition(':')
    if not sep or not h or not p.isdigit() or not 1 <= int(p) <= 65535 or len(p) > 5:
        return None, None, 'stuetze_von: host:port mit Port 1-65535'
    try:
        a = ipaddress.ip_address(h)
    except ValueError:
        a = None
    if a is not None:
        if a.version != 4 or not any(a in n for n in PRIVAT):
            return None, None, 'stuetze_von: IP-Adresse nicht aus einem privaten IPv4-Netz (RFC 1918)'
    elif (re.fullmatch(r'[0-9.]+', h) or not HOST_NAME.match(h) or h.lower() == 'localhost' or h.lower().endswith('.localhost')
          or any(re.fullmatch(r'\d+|0x[0-9a-f]*', x, re.I) for x in h.split('.'))):   # S2: 0x7f.1, reine Zahl, Oktett mit fuehrender Null
        return None, None, 'stuetze_von: Host ist weder eine private IPv4-Adresse noch ein gueltiger Name'
    return h, int(p), None


def schatten_lage(o, art):
    """-> (an, host, port, Satz). Der Schatten laeuft NUR am eigenen Standort mit gueltiger Option; sonst ist die App wie 0.3.0."""
    roh = str(o.get('stuetze_von') or '').strip()
    if not roh:
        return False, None, None, 'aus (Option stuetze_von leer)'
    if o.get('pruefstandort') is True or art != 'eigen':
        return False, None, None, 'aus: am Pruefstandort rechnet der Planer nie (Option stuetze_von wird nicht beachtet)'
    h, p, g = stuetze_von_pruefen(roh)
    if g:
        return False, None, None, 'VERWEIGERT (T4): %s -- die App laeuft ohne Schatten' % g
    return True, h, p, 'an: Stuetze von %s:%d' % (h, p)


def pfad_pruefen(p):
    """Pfad aus dem Verzeichnis der Stuetze -> None (gut) oder Grund. Die App vertraut dem Rechner nicht blind."""
    if not isinstance(p, str) or not p or len(p) > 255:
        return 'Pfad leer oder zu lang'
    if p.startswith('/') or '\\' in p or '//' in p or p.endswith('/'):
        return 'Pfad nicht relativ oder mit leerem Teil'
    teile = p.split('/')
    for t in teile:
        if t in ('.', '..'):
            return 'Pfad mit ..'
        if t.startswith('.'):
            return 'Punkt-Datei oder -Ordner'
        if not PFAD_ZEICHEN.match(t):
            return 'Zeichen im Pfad nicht erlaubt'
        if t in NIE_TEIL:
            return 'Name %s nie im Kettenheim' % t
    if teile[0] in NIE_OBEN:
        return 'Name %s nie aus der Stuetze' % teile[0]
    if NIE_WORT_S.search(p) or STUETZE_SPIEGEL_NEIN.search(p):
        return 'Schluessel-Name oder verbotenes Muster'
    if any(t.upper().startswith(STUETZE_MARKER_NEIN) for t in teile):   # wie der Motor: SCHARF_OK.txt, Z4_OK_alt/ ...
        return 'Marker eines Stellwegs (Name beginnt mit SCHARF_OK/Z4_OK)'
    if p in STUETZE_FEST_NEIN:
        return 'Datei des Schreibwegs oder des Motors'
    if teile[-1].endswith(('.pyc', '.neu')):
        return 'Endung nicht erlaubt'
    return None


def _hole(url, grenze, frist):
    """ein Abruf ohne Proxy und ohne Umleitung; FRIST_V1: hoechstens STUETZE_ABRUF_S je Abruf und nie ueber die Frist des Abgleichs."""
    ende = min(time.time() + STUETZE_ABRUF_S, frist)
    rq = urllib.request.Request(url, headers={'Accept': 'application/json, application/octet-stream'})
    with _OHNE_PROXY.open(rq, timeout=max(1.0, min(STUETZE_ZEIT_S, ende - time.time()))) as r:
        teile, n = [], 0
        while True:
            if time.time() > ende:
                raise SchattenFehler('Stuetze: Abruf ueber %d s bzw. Abgleich ueber %d s -- abgebrochen' % (STUETZE_ABRUF_S, STUETZE_ABGLEICH_S))
            blk = r.read1(65536)
            if not blk:
                break
            teile.append(blk)
            n += len(blk)
            if n > grenze:
                raise SchattenFehler('Antwort groesser %d B' % grenze)
        return r.status, dict((k.lower(), v) for k, v in r.headers.items()), b''.join(teile)


def _env_json(name):
    try:
        d = json.loads(os.environ.get(name) or '{}')
        return d if isinstance(d, dict) else {}
    except ValueError:
        return {}


def aufloesen(host):
    """-> Liste der IPv4-Adressen des Hosts. ES_AUFLOESUNG (nur Proben, wie ES_SUPERVISOR) ersetzt die Namensaufloesung."""
    fest = _env_json('ES_AUFLOESUNG').get(host)
    if isinstance(fest, list):
        return [str(x) for x in fest]
    try:
        ipaddress.IPv4Address(host)
        return [host]
    except ValueError:
        pass
    try:
        return sorted({x[4][0] for x in socket.getaddrinfo(host, None, socket.AF_INET, socket.SOCK_STREAM)})
    except (OSError, UnicodeError):
        return []


def adresse_pruefen(host):
    """ZIEL_GEPRUEFT_V1 (S2): vor JEDEM Abgleich den Host aufloesen; ALLE Adressen muessen privates IPv4 sein (RFC 1918), nie die eigene
    Adresse der App, nie Supervisor/Home Assistant und nicht deren internes Netz (/23 um den Supervisor). -> die eine Adresse, mit der verbunden
    wird (kein zweites Aufloesen). Wirft SchattenFehler."""
    A = aufloesen(host)
    if not A:
        raise SchattenFehler('Stuetze: Host nicht aufloesbar')
    fremd = set()
    for n in ('supervisor', 'homeassistant'):
        fremd |= set(aufloesen(n))
    eigen = set(aufloesen(socket.gethostname()))
    netze = []
    for x in fremd:
        try:
            netze.append(ipaddress.IPv4Network((int(ipaddress.IPv4Address(x)) & 0xFFFFFE00, 23)))
        except ValueError:
            pass
    for x in A:
        try:
            a = ipaddress.IPv4Address(x)
        except ValueError:
            raise SchattenFehler('Stuetze: Host loest nicht auf IPv4 auf')
        if not any(a in n for n in PRIVAT) or a.is_loopback or a.is_link_local:
            raise SchattenFehler('Stuetze: Host loest auf eine Adresse ausserhalb der privaten Netze auf')
        if x in eigen or x in fremd or any(a in n for n in netze):
            raise SchattenFehler('Stuetze: Host ist die App selbst, der Supervisor oder Home Assistant')
    return sorted(A)[0]


def _sicher_ordner(rel_ordner, basis_echt):
    """Ordner unter KETTE anlegen; kein Teil darf ein Verweis sein (ausser /data/kette/basis, solange der Code der App gilt -> dann Fehler)."""
    d = KETTE
    for t in [x for x in rel_ordner.split('/') if x]:
        d = os.path.join(d, t)
        if os.path.islink(d):
            if d == os.path.join(KETTE, 'basis') and basis_echt:
                os.remove(d)
            else:
                raise SchattenFehler('Verweis im Pfad unter dem Kettenheim')
        if os.path.lexists(d) and not os.path.isdir(d):
            raise SchattenFehler('Datei statt Ordner im Pfad unter dem Kettenheim')
        if not os.path.isdir(d):
            os.mkdir(d, 0o755)
    if not (os.path.realpath(d) + '/').startswith(os.path.realpath(KETTE) + '/'):
        raise SchattenFehler('Pfad fuehrt aus dem Kettenheim')
    return d


def _ziel(rel):
    z = os.path.join(KETTE, *rel.split('/'))
    if not (os.path.realpath(os.path.dirname(z)) + '/').startswith(os.path.realpath(KETTE) + '/') or os.path.islink(z) or os.path.isdir(z):
        raise SchattenFehler('Ziel kein einfacher Pfad im Kettenheim')
    return z


def _md5_lokal(rel):
    try:
        z = _ziel(rel)
    except SchattenFehler:
        return None
    if not os.path.isfile(z):
        return None
    h = hashlib.md5()
    with open(z, 'rb') as f:
        for blk in iter(lambda: f.read(65536), b''):
            h.update(blk)
    return h.hexdigest()


def _schreiben(rel, b, basis_echt, mtime=None):
    d = _sicher_ordner(os.path.dirname(rel), basis_echt)
    z = _ziel(rel)
    tmp = os.path.join(d, '.%s.stuetze_neu' % os.path.basename(rel))
    with open(tmp, 'wb') as f:
        f.write(b)
        f.flush()
        os.fsync(f.fileno())
    os.chmod(tmp, 0o644)
    if mtime is not None:   # mtime aus dem Verzeichnis: zeitstrahl waehlt den juengsten Plan nach mtime (Abholzeit waere falsch)
        os.utime(tmp, (mtime, mtime))
    os.replace(tmp, z)


def _loeschen(rel):
    try:
        z = _ziel(rel)
    except SchattenFehler:
        return False
    if os.path.isfile(z):
        os.remove(z)
        return True
    return False


def verweise_heim(basis_echt):
    """/data/kette/anlage -> /data/anlage (Standort der App; zeitstrahl liest ~/anlage/katalog.json); /data/kette/basis -> Code der App,
    solange die Stuetze kein basis/ liefert (sonst ein echter Ordner aus der Stuetze)."""
    os.makedirs(KETTE, exist_ok=True)
    for name, q, soll in (('anlage', os.path.join(DATA, 'anlage'), True), ('basis', os.path.join(APP, 'basis'), not basis_echt)):
        z = os.path.join(KETTE, name)
        if not soll:
            if os.path.islink(z):
                os.remove(z)
            continue
        if os.path.islink(z) and os.readlink(z) == q:
            continue
        if os.path.islink(z) or os.path.isfile(z):
            os.remove(z)
        elif os.path.isdir(z):
            shutil.rmtree(z)
        os.symlink(q, z)


def _atomar_json(p, d):
    with open(p + '.neu', 'w', encoding='ascii') as f:
        f.write(json.dumps(d, ensure_ascii=True, sort_keys=True, indent=1) + '\n')
        f.flush()
        os.fsync(f.fileno())
    os.replace(p + '.neu', p)


def code_md5(dateien):
    """md5 ueber '\n'.join(sorted('<pfad>:<md5>')) aller code-Dateien, UTF-8, ohne Zeilenende am Schluss -- dieselbe Rechnung wie
    werkzeug/s9_vergleich.py V2 auf dem Rechner (SCHNITTSTELLE.md Abschnitt 11)."""
    return hashlib.md5('\n'.join(sorted('%s:%s' % (d['pfad'], d['md5']) for d in dateien if d['art'] == 'code')).encode('utf-8')).hexdigest()


def _stand_lesen():
    try:
        s = json.load(open(KETTE_STAND, encoding='ascii'))
        s = s if isinstance(s, dict) else {}
    except (OSError, ValueError):
        s = {}
    s['geliefert'] = s.get('geliefert') if isinstance(s.get('geliefert'), dict) else {}
    return s


def reste_raeumen():
    """REST_RAEUMEN_V1 (S3): Reste eines abgebrochenen Schreibens (*.stuetze_neu im Kettenheim, *.neu der App-Dateien) weg; nur Dateien."""
    for p in (KETTE_STATUS, KETTE_STAND, KETTE_SAAT, KETTE_PLAN):
        if os.path.isfile(p + '.neu') and not os.path.islink(p + '.neu'):
            os.remove(p + '.neu')
    for w, _d, fs in os.walk(KETTE):
        for f in fs:
            if f.startswith('.') and f.endswith('.stuetze_neu') and os.path.isfile(os.path.join(w, f)):
                os.remove(os.path.join(w, f))


def stuetze_abgleichen(host, port):
    """Verzeichnis holen, jede Angabe selbst pruefen, Dateien je Art abgleichen (atomar je Datei). -> Info fuer den Status.
    Wirft SchattenFehler(Grund): dann kein Lauf.
    BUCHFUEHRUNG_V1 (MUSS 2): /data/kette_stuetze.json 'geliefert' traegt JEDE Datei, die die Stuetze je geliefert hat -- ergaenzt (atomar) BEVOR
    die Datei geschrieben wird, ein Eintrag geht nur mit dem Loeschen der Datei weg. Jeder Abgleich loescht zuerst, was das aktuelle Verzeichnis
    nicht mehr nennt (code, wert, marke) -- auch nach einem gescheiterten oder per SIGKILL abgebrochenen Abgleich. saat: geholt, solange
    'saat_fertig' fehlt; das setzt erst der erste VOLLSTAENDIG erfolgreiche Abgleich."""
    frist = time.time() + STUETZE_ABGLEICH_S
    ip = adresse_pruefen(host)
    ziel = _env_json('ES_VERBINDE').get(ip, ip)   # nur Proben: die gepruefte Adresse auf eine Attrappe abbilden
    basis_url = 'http://%s:%d/api/v1/stuetze' % (ziel, port)
    reste_raeumen()
    try:
        st, _k, b = _hole(basis_url, STUETZE_LISTE_MAX, frist)
        d = json.loads(b.decode('utf-8'))
    except urllib.error.HTTPError as x:
        raise SchattenFehler('Stuetze antwortet HTTP %s%s' % (x.code, ' (Umleitung -- nie befolgt)' if 300 <= x.code < 400 else ''))
    except SchattenFehler:
        raise
    except (OSError, ValueError, UnicodeDecodeError) as x:
        raise SchattenFehler('Stuetze nicht erreichbar (%s)' % type(x).__name__)
    if not isinstance(d, dict) or d.get('schnittstelle') != 1 or d.get('fassung') != 'STUETZE_V1' or not isinstance(d.get('dateien'), list):
        raise SchattenFehler('Stuetze: Verzeichnis nicht STUETZE_V1')
    L = d['dateien']
    v_ = d.get('verweigert', 0)
    if isinstance(v_, bool) or not isinstance(v_, int) or v_ != 0:   # der Rechner hielt Treffer auf: sonst rechnete die App womoeglich mit fehlendem Code
        raise SchattenFehler('Stuetze: %s Treffer verweigert -- kein Lauf' % (v_ if isinstance(v_, int) else '?'))
    if len(L) > STUETZE_N_MAX:
        raise SchattenFehler('Stuetze: mehr als %d Dateien' % STUETZE_N_MAX)
    gesehen, summe = set(), 0
    for e in L:
        if not isinstance(e, dict):
            raise SchattenFehler('Stuetze: Eintrag kein Objekt')
        g = pfad_pruefen(e.get('pfad'))
        if g:
            raise SchattenFehler('Stuetze: %s (Eintrag %d)' % (g, L.index(e) + 1))
        if e.get('art') not in ARTEN:
            raise SchattenFehler('Stuetze: Art unbekannt (Eintrag %d)' % (L.index(e) + 1))
        n = e.get('bytes')
        if isinstance(n, bool) or not isinstance(n, int) or n < 0 or n > STUETZE_DATEI_MAX:
            raise SchattenFehler('Stuetze: Groesse unzulaessig (Eintrag %d)' % (L.index(e) + 1))
        if not isinstance(e.get('md5'), str) or not re.fullmatch(r'[0-9a-f]{32}', e['md5']):
            raise SchattenFehler('Stuetze: md5 unzulaessig (Eintrag %d)' % (L.index(e) + 1))
        if e['art'] == 'marke' and (n != 0 or e['md5'] != MD5_LEER):
            raise SchattenFehler('Stuetze: Marke nicht leer (Eintrag %d)' % (L.index(e) + 1))
        mt = e.get('mtime')
        if mt is not None and (isinstance(mt, bool) or not isinstance(mt, (int, float)) or not 0 <= mt < 4102444800):
            raise SchattenFehler('Stuetze: mtime unzulaessig (Eintrag %d)' % (L.index(e) + 1))
        if e['pfad'] in gesehen:
            raise SchattenFehler('Stuetze: Pfad doppelt')
        gesehen.add(e['pfad'])
        summe += n
    aus = [e for e in L if any(x in AUSLASSEN_TEIL for x in e['pfad'].split('/'))]
    L = [e for e in L if e not in aus]   # nur die Anzeige des Zeitstrahls (Test-Berichte) fehlt dann in der App; gezaehlt im Status
    if summe > STUETZE_SUMME_MAX:
        raise SchattenFehler('Stuetze: zusammen mehr als %d MB' % (STUETZE_SUMME_MAX // 1048576))
    code = [e for e in L if e['art'] == 'code']
    for name in ('verteiler.py', 'zeitstrahl.py'):
        if not any(e['pfad'] == name for e in code):
            raise SchattenFehler('Stuetze: code ohne %s' % name)
    stand = _stand_lesen()
    G = stand['geliefert']
    jetzt_da = {e['pfad'] for e in L}
    weg = 0
    for rel in sorted(G):   # BUCHFUEHRUNG_V1: zuerst loeschen, was nicht mehr genannt ist (nie ein Eintrag ohne Loeschen verloren)
        if G[rel] in ('code', 'wert', 'marke') and rel not in jetzt_da:
            if isinstance(rel, str) and '..' not in rel.split('/') and not rel.startswith('/'):
                weg += 1 if _loeschen(rel) else 0
            del G[rel]
            _atomar_json(KETTE_STAND, stand)
    basis_echt = any(e['pfad'].startswith('basis/') for e in code)
    verweise_heim(basis_echt)
    geholt = 0
    saat_fertig = stand.get('saat_fertig') is True

    def buchen(rel, art):
        if art != 'saat' and G.get(rel) != art:
            G[rel] = art
            _atomar_json(KETTE_STAND, stand)
    for e in L:
        rel, art = e['pfad'], e['art']
        if art == 'marke':
            if _md5_lokal(rel) != MD5_LEER:
                buchen(rel, art)
                _schreiben(rel, b'', basis_echt, e.get('mtime'))
            continue
        if art == 'saat' and (saat_fertig or _md5_lokal(rel) is not None):
            continue   # eigener Zustand des Planers: nur bis zum ersten vollstaendigen Abgleich geholt, danach schreibt die App ihn fort
        if art in ('code', 'wert') and _md5_lokal(rel) == e['md5']:
            buchen(rel, art)
            continue
        try:
            st, kopf, b = _hole(basis_url + '/datei?' + urllib.parse.urlencode({'pfad': rel}), STUETZE_DATEI_MAX, frist)
        except urllib.error.HTTPError as x:
            raise SchattenFehler('Stuetze: Datei HTTP %s (%s)%s' % (x.code, art, ' (Umleitung -- nie befolgt)' if 300 <= x.code < 400 else ''))
        except SchattenFehler:
            raise
        except OSError as x:
            raise SchattenFehler('Stuetze: Datei nicht lesbar (%s)' % type(x).__name__)
        m = hashlib.md5(b).hexdigest()
        if m != e['md5'] or len(b) != e['bytes'] or kopf.get('x-stuetze-md5', m) != m:
            raise SchattenFehler('Stuetze: md5 oder Groesse falsch (%s, Eintrag %d)' % (art, L.index(e) + 1))
        buchen(rel, art)
        _schreiben(rel, b, basis_echt, e.get('mtime'))
        geholt += 1
        if art == 'saat':   # PLAN_EIGEN_V1: Saat-Namen merken -- ein Saat-Plan des Rechners ist nie der Plan der App
            try:
                alt_s = json.load(open(KETTE_SAAT, encoding='ascii'))
                alt_s = alt_s if isinstance(alt_s, list) else []
            except (OSError, ValueError):
                alt_s = []
            _atomar_json(KETTE_SAAT, sorted(set(alt_s) | {rel}))
    falsch = [e['pfad'] for e in code if _md5_lokal(e['pfad']) != e['md5']]
    if falsch:
        raise SchattenFehler('Code unvollstaendig: %d von %d code-Dateien ohne richtige md5' % (len(falsch), len(code)))
    stand.update(fassung='KETTE_STAND_V2', saat_fertig=True)
    _atomar_json(KETTE_STAND, stand)
    return {'von': '%s:%d' % (host, port), 'adresse': ip, 'stand': d.get('stand'), 'code_md5': code_md5(L), 'n_code': len(code),
            'n_wert': sum(1 for e in L if e['art'] == 'wert'), 'n_marke': sum(1 for e in L if e['art'] == 'marke'),
            'n_saat': sum(1 for e in L if e['art'] == 'saat'), 'geholt': geholt, 'geloescht': weg, 'ausgelassen': len(aus),
            'fehler': None}


def heim_pruefen():
    """vor jedem Lauf: kein Marker, kein Stellweg-Test im Kettenheim (T4 zaehlt sie unter /data), Groesse unter HEIM_MAX_MB. -> MB"""
    n = 0
    for w, dirs, files in os.walk(KETTE):
        for x in files + dirs:
            if x in ('SCHARF_OK', 'Z4_OK', 'stellweg_test'):
                raise SchattenFehler('Marker oder Stellweg-Test im Kettenheim (%s)' % x)
        for f in files:
            try:
                n += os.lstat(os.path.join(w, f)).st_size
            except OSError:
                pass
    mb = round(n / 1048576.0, 1)
    if mb > HEIM_MAX_MB:
        raise SchattenFehler('Kettenheim %.0f MB > %d MB' % (mb, HEIM_MAX_MB))
    return mb


def pfad_ohne_influx():
    """PATH der Skripte: die ueblichen Ordner des Abbilds, ohne einen Ordner, in dem ein Programm 'influx' liegt."""
    return os.pathsep.join(d for d in ('/usr/local/bin', '/usr/bin', '/bin') if not os.path.exists(os.path.join(d, 'influx')))


def plaene_jetzt():
    """PLAN_EIGEN_V1: {Name: (Groesse, mtime_ns)} der plan_*.json im Kettenheim"""
    d = os.path.join(KETTE, 'verteiler')
    out = {}
    try:
        for x in os.listdir(d):
            if re.fullmatch(r'plan_[A-Za-z0-9_]+\.json', x) and os.path.isfile(os.path.join(d, x)) and not os.path.islink(os.path.join(d, x)):
                s_ = os.stat(os.path.join(d, x))
                out[x] = (s_.st_size, s_.st_mtime_ns)
    except OSError:
        pass
    return out


def plan_eigen(vorher, rc):
    """PLAN_EIGEN_V1: der Plan, den DIESER Verteiler-Lauf neu geschrieben hat (rc 0, neu oder geaendert, kein Saat-Name) -> Kopie nach
    /data/kette_plan.json (atomar) und {plan_datei, plan_md5}; sonst beide None (die Kopie des letzten eigenen Plans bleibt)."""
    if rc != 0 or vorher is None:
        return {'plan_datei': None, 'plan_md5': None}
    try:
        saat = {x.rsplit('/', 1)[-1] for x in json.load(open(KETTE_SAAT, encoding='ascii'))}
    except (OSError, ValueError, TypeError):
        saat = set()
    neu = sorted(n for n, w in plaene_jetzt().items() if vorher.get(n) != w and n not in saat)
    if not neu:
        return {'plan_datei': None, 'plan_md5': None}
    b = open(os.path.join(KETTE, 'verteiler', neu[-1]), 'rb').read()
    with open(KETTE_PLAN + '.neu', 'wb') as f:
        f.write(b)
        f.flush()
        os.fsync(f.fileno())
    os.replace(KETTE_PLAN + '.neu', KETTE_PLAN)
    return {'plan_datei': neu[-1], 'plan_md5': hashlib.md5(b).hexdigest()}


def skript_umgebung(tz):
    """Umgebung der Planungs-Skripte -- neu gebaut, nichts aus der Umgebung der App (kein SUPERVISOR_TOKEN, HASSIO_TOKEN, MQTT_*, TIBBER_TOKEN, EVCC_URL)."""
    env = {'HOME': KETTE, 'PATH': pfad_ohne_influx(), 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8', 'PYTHONPATH': KETTE,
           'PYTHONDONTWRITEBYTECODE': '1', 'PYTHONNOUSERSITE': '1', 'HASS_URL': 'http://127.0.0.1:%d' % TOR_PORT, 'HASS_TOKEN': 'lesetor',
           'ANLAGE_DIR': os.path.join(DATA, 'anlage'), 'LOGNAME': 'root', 'USER': 'root'}
    if tz:
        env['TZ'] = tz
    return env


def tz_gueltig(tz):
    if not isinstance(tz, str) or not tz or not re.fullmatch(r'[A-Za-z0-9_+-]+(?:/[A-Za-z0-9_+-]+)*', tz):
        return False
    try:
        import zoneinfo
        zoneinfo.ZoneInfo(tz)
        return True
    except Exception:   # noqa: BLE001
        return False


class Schatten:
    """Der Planer im Schatten: Lesetor (Kindprozess), Abgleich der Stuetze, Laeufe von verteiler.py und zeitstrahl.py, Status. Wirft nie in den
    Dienst hinein -- der Motor der App merkt nichts davon (eigene Prozesse, eigenes Heim)."""

    def __init__(self, host, port, tk, stopp):
        self.host, self.port, self.tk, self.stopp = host, port, tk, stopp
        self.tor = None
        self.tor_start = 0.0
        self.tor_zuletzt = None
        self.tor_letzte, self.tor_startfehler, self.tor_pause = None, None, TOR_NEUSTART_S
        self.plan = {'plan_datei': None, 'plan_md5': None}
        self.kind = None
        self.sperre = threading.Lock()
        self.stuetze = {'von': '%s:%d' % (host, port), 'stand': None, 'code_md5': None, 'n_code': 0, 'n_wert': 0, 'n_saat': 0, 'fehler': 'noch kein Abgleich'}
        self.schritte = {}
        self.tz, self.tz_quelle = None, None
        self.letzt_log = {}

    def melde(self, schluessel, text, immer=False):
        if immer or self.letzt_log.get(schluessel) != text:
            log(text)
        self.letzt_log[schluessel] = text

    # ---- Lesetor
    def tor_starten(self):
        os.makedirs(LT_ABLAGE, exist_ok=True)
        env = {'LESETOR_TOKEN': self.tk, 'PATH': pfad_ohne_influx(), 'HOME': os.path.join(DATA, 'lesetor'), 'PYTHONDONTWRITEBYTECODE': '1', 'LANG': 'C.UTF-8'}
        if self.tz:
            env['TZ'] = self.tz
        cmd = [PY, '-B', os.path.join(APP, 'basis', 'lesetor.py'), '--dienst', '--ziel', SUP + '/core', '--ablage', LT_ABLAGE,
               '--port', str(TOR_PORT), '--port-auskunft', str(AUSKUNFT_PORT), '--bind-auskunft', AUSKUNFT_BIND,
               '--datei', 'verteiler_plan=' + KETTE_PLAN,   # PLAN_EIGEN_V1: nur ein Plan, den die App selbst gerechnet hat
               '--datei', 'plan_anzeige=' + os.path.join(KETTE, 'zeitstrahl', 'plan_anzeige.json'),
               '--datei', 'kette_status=' + KETTE_STATUS]
        self.tor = subprocess.Popen(cmd, env=env, cwd=os.path.join(DATA, 'lesetor'), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    stdin=subprocess.DEVNULL, text=True, errors='replace')
        self.tor_start = time.time()

        def weiterreichen(p):
            for z in p.stdout:
                z = z.rstrip('\n')
                if z:
                    self.tor_letzte = z[:200]
                    log('LESETOR %s' % z[:300])
        threading.Thread(target=weiterreichen, args=(self.tor,), name='lesetor_log', daemon=True).start()

    def tor_zustand(self):
        """-> Zustand des Lesetors (dict) oder None (tot / antwortet nicht)."""
        if self.tor is None or self.tor.poll() is not None:
            return None
        try:
            with _OHNE_PROXY.open('http://127.0.0.1:%d/lesetor/zustand' % TOR_PORT, timeout=5) as r:
                d = json.loads(r.read().decode('utf-8'))
            return d if isinstance(d, dict) and str(d.get('fassung', '')).startswith('LESETOR') else None
        except Exception:   # noqa: BLE001
            return None

    def tor_wache(self):
        """stirbt das Tor, wird es neu gestartet (hoechstens alle TOR_NEUSTART_S); -> Zustand oder None"""
        if self.stopp.is_set():
            return None
        if self.tor is not None and self.tor.poll() is not None:
            if self.tor.returncode == 2:   # Startfehler (Ziel, Zugang, Port belegt): Neustart erst nach wachsender Pause (10, 30, 90 ... 600 s)
                self.tor_startfehler = 'Lesetor startet nicht (rc 2): %s' % (self.tor_letzte or '-')
                self.tor_pause = min(self.tor_pause * 3, TOR_PAUSE_MAX_S)
                self.melde('tor', 'SCHATTEN %s -- kein Lauf, naechster Versuch in %d s' % (self.tor_startfehler, self.tor_pause))
            else:
                self.melde('tor', 'SCHATTEN Lesetor beendet (rc %s) -- kein Lauf ohne Tor, Neustart' % self.tor.returncode)
            self.tor = None
        if self.tor is None and time.time() - self.tor_start >= self.tor_pause:
            self.tor_starten()
            for _i in range(50):
                if self.tor_zustand() is not None or self.tor.poll() is not None or self.stopp.is_set():
                    break
                time.sleep(0.2)
        z = self.tor_zustand()
        self.melde('tor', 'SCHATTEN Lesetor laeuft (Tor 127.0.0.1:%d, Auskunft %s:%d)' % (TOR_PORT, AUSKUNFT_BIND, AUSKUNFT_PORT) if z
                   else 'SCHATTEN Lesetor antwortet nicht -- kein Lauf')
        if z:
            self.tor_zuletzt = z
            self.tor_startfehler, self.tor_pause = None, TOR_NEUSTART_S
        return z

    # ---- Zeitzone
    def zeitzone(self):
        """Zeitzone der Skripte (zeitstrahl rechnet in Ortszeit): die, die Home Assistant meldet (GET /api/config time_zone ueber das Tor);
        sonst TZ der App (der Supervisor setzt TZ = seine Zeitzone, supervisor/docker/app.py); nie fest im Code."""
        try:
            with _OHNE_PROXY.open('http://127.0.0.1:%d/api/config' % TOR_PORT, timeout=10) as r:
                tz = (json.loads(r.read().decode('utf-8')) or {}).get('time_zone')
        except Exception:   # noqa: BLE001
            tz = None
        if tz_gueltig(tz):
            self.tz, self.tz_quelle = tz, 'Home Assistant /api/config'
            return
        tz = os.environ.get('TZ') or ''
        if tz_gueltig(tz):
            self.tz, self.tz_quelle = tz, 'Umgebung der App (Supervisor)'
        else:
            self.tz, self.tz_quelle = None, 'keine (HA ohne time_zone, TZ fehlt) -- die Skripte rechnen Ortszeit als UTC'

    # ---- Status
    def status_schreiben(self):
        """-> True, wenn der Status geschrieben ist (S3: sonst kein Lauf; Reste raeumt der naechste Abgleich)."""
        z = self.tor_zustand() or self.tor_zuletzt or {}
        d = {'fassung': 'KETTE_SCHATTEN_V1', 'stand': jetzt_iso(), 'app': VERSION, 'stuetze': dict(self.stuetze),
             'schritte': [self.schritte[n] for n, _m, _z, _l in KETTE_SCHRITTE if n in self.schritte],
             'lesetor': dict((z.get('zaehler') or {}), lebt=self.tor_zustand() is not None, fassung=z.get('fassung')),
             'tz': {'wert': self.tz, 'quelle': self.tz_quelle}, 'plan_datei': self.plan['plan_datei'], 'plan_md5': self.plan['plan_md5']}
        d['lesetor'] = {k_: (int(v_) if isinstance(v_, int) and not isinstance(v_, bool) else v_) for k_, v_ in d['lesetor'].items()}
        if self.tor_startfehler:
            d['lesetor']['startfehler'] = self.tor_startfehler
        try:
            if os.path.isfile(KETTE_STATUS + '.neu') and not os.path.islink(KETTE_STATUS + '.neu'):
                os.remove(KETTE_STATUS + '.neu')   # Rest eines abgebrochenen Schreibens
            _atomar_json(KETTE_STATUS, d)
            if str(self.letzt_log.get('status') or '').startswith('SCHATTEN Status nicht'):
                self.melde('status', 'SCHATTEN Status wieder schreibbar')
            return True
        except OSError as x:
            self.melde('status', 'SCHATTEN Status nicht geschrieben (%s) -- kein Lauf, bis er wieder geschrieben werden kann' % type(x).__name__)
            return False

    # ---- ein Lauf
    def skript(self, name, zeit, logrel):
        p = os.path.join(KETTE, *logrel.split('/'))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        try:
            if os.path.getsize(p) > LOG_MAX_B:
                with open(p, 'rb') as f:
                    f.seek(-LOG_REST_B, 2)
                    rest = f.read()
                with open(p, 'wb') as f:
                    f.write(rest)
        except OSError:
            pass
        t0 = time.time()
        with open(p, 'a', encoding='utf-8') as f:
            with self.sperre:
                if self.stopp.is_set():
                    return 'gestoppt', 0.0
                self.kind = subprocess.Popen([PY, '-B', os.path.join(KETTE, name + '.py'), '--apply', '--cron'], env=skript_umgebung(self.tz),
                                             cwd=KETTE, stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)
            try:
                rc = self.kind.wait(timeout=zeit)
            except subprocess.TimeoutExpired:
                self.beende_kind()
                rc = 'Zeit %d s' % zeit
            finally:
                with self.sperre:
                    self.kind = None
        return rc, round(time.time() - t0, 1)

    def beende_kind(self):
        k = self.kind
        if k is None or k.poll() is not None:
            return
        try:
            os.killpg(k.pid, signal.SIGTERM)
        except OSError:
            pass
        try:
            k.wait(timeout=5)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(k.pid, signal.SIGKILL)
            except OSError:
                pass
            k.wait()

    def lauf(self, name, zeit, logrel):
        """Abgleich der Stuetze, Tor, Heim pruefen, dann das Skript. Nie zwei Laeufe zugleich (ein Faden). Ein Fehler -> kein Lauf, Status mit Grund."""
        ende = None
        if name == 'verteiler':
            self.plan = {'plan_datei': None, 'plan_md5': None}   # S1: plan_datei/plan_md5 gelten nur fuer einen Plan DIESES Verteiler-Schritts
        try:
            if not self.status_schreiben():   # S3: ohne schreibbaren Status nie ein Lauf (der alte Status sagte sonst rc 0)
                raise SchattenFehler('Status nicht schreibbar (Platte voll?) -- kein Lauf')
            try:
                try:
                    info = stuetze_abgleichen(self.host, self.port)
                except SchattenFehler as x:   # ein Log kann seit dem Verzeichnis gewachsen sein (X-Stuetze-MD5 anders): einmal neu, dann gilt der Fehler
                    if 'md5 oder Groesse falsch' not in str(x) or self.stopp.is_set():
                        raise
                    time.sleep(1)
                    info = stuetze_abgleichen(self.host, self.port)
            except Exception as x:   # noqa: BLE001 -- K: jeder Fehler des Abgleichs (auch ohne Praefix, auch OSError) steht in stuetze.fehler
                g_ = str(x)[:200] if isinstance(x, SchattenFehler) else 'Abgleich: %s: %s' % (type(x).__name__, str(x)[:160])
                self.stuetze = dict(self.stuetze, fehler=g_)
                raise SchattenFehler(g_)
            if info.get('geloescht'):
                log('SCHATTEN Stuetze: %d Dateien geloescht (das Verzeichnis nennt sie nicht mehr)' % info['geloescht'])
            alt = self.stuetze.get('code_md5')
            self.stuetze = info
            if alt != info['code_md5']:
                self.melde('code', 'SCHATTEN Code der Stuetze %s: %d code-, %d wert-, %d saat-Dateien, code_md5 %s' % (
                    'geholt' if alt is None else 'neu', info['n_code'], info['n_wert'], info['n_saat'], info['code_md5']), immer=True)
            self.melde('stuetze', 'SCHATTEN Stuetze ok')
            if self.tor_wache() is None:
                raise SchattenFehler(self.tor_startfehler or 'Lesetor lebt nicht -- kein Lauf ohne Tor')
            mb = heim_pruefen()
            self.stuetze['heim_mb'] = mb
            vorher = plaene_jetzt() if name == 'verteiler' else None
            rc, dauer = self.skript(name, zeit, logrel)
            ende = jetzt_iso()
            zg = None
            if not isinstance(rc, int):   # Zeitlimit: rc bleibt eine Zahl oder null (Pflicht-Zahlen des Vergleichs), der Grund steht in fehler
                zg, rc = 'Zeitlimit %d s ueberschritten -- beendet, nicht nachgeholt' % zeit, None
            self.schritte[name] = {'name': name, 'rc': rc, 'dauer_s': dauer, 'ende': ende, 'fehler': zg}
            if name == 'verteiler':   # PLAN_EIGEN_V1
                self.plan = plan_eigen(vorher, rc)
                self.schritte[name].update(self.plan)
            self.melde('lauf_' + name, 'SCHATTEN %s rc %s' % (name, rc) if zg is None else 'SCHATTEN %s %s' % (name, zg), immer=False if rc == 0 else True)
        except SchattenFehler as x:
            g = str(x)[:200]
            self.schritte[name] = {'name': name, 'rc': None, 'dauer_s': 0.0, 'ende': None, 'fehler': g}
            self.melde('stuetze' if g.startswith(('Stuetze', 'Code')) else 'lauf_' + name, 'SCHATTEN kein Lauf %s: %s' % (name, g))
        except Exception as x:   # noqa: BLE001 -- nie in den Dienst hinein
            g = '%s: %s' % (type(x).__name__, str(x)[:160])
            self.schritte[name] = {'name': name, 'rc': None, 'dauer_s': 0.0, 'ende': None, 'fehler': g}
            self.melde('lauf_' + name, 'SCHATTEN kein Lauf %s: %s' % (name, g))
        self.status_schreiben()

    def takt(self):
        """Faden: Tor starten, dann zu den Minuten 7/9 (je Viertel) bzw. im Proben-Takt; das Tor wird alle 5 s bewacht."""
        try:
            os.makedirs(KETTE, exist_ok=True)
            self.tor_starten()
            for _i in range(50):
                if self.tor_zustand() is not None or self.stopp.is_set():
                    break
                time.sleep(0.2)
            self.zeitzone()
            log('SCHATTEN Zeitzone der Skripte %s (%s)' % (self.tz or '-', self.tz_quelle))
            self.tor_wache()
            self.status_schreiben()
            sofort = os.environ.get('ES_KETTE_SOFORT') == '1'
            takt_s = float(os.environ.get('ES_KETTE_TAKT_S') or 0)
            letzte, naechster = {}, time.time() + takt_s
            while not self.stopp.is_set():
                if sofort or (takt_s and time.time() >= naechster):
                    sofort, naechster = False, time.time() + takt_s
                    for name, _m, zeit, lg in KETTE_SCHRITTE:
                        if not self.stopp.is_set():
                            self.lauf(name, zeit, lg)
                elif not takt_s:
                    jetzt = time.time()
                    m = int(jetzt // 60)
                    for name, minute, zeit, lg in KETTE_SCHRITTE:
                        if time.localtime(jetzt).tm_min % 15 == minute and letzte.get(name) != m:
                            letzte[name] = m
                            self.lauf(name, zeit, lg)   # ueberzieht ein Lauf, wird nichts nachgeholt (die Minute ist dann vorbei)
                self.tor_wache()
                self.stopp.wait(2 if takt_s else 5)
        except Exception as x:   # noqa: BLE001
            log('SCHATTEN Faden beendet: %s' % type(x).__name__)

    def signalisieren(self):
        """aus dem Signal-Handler (blockiert nicht): laufendes Skript (Prozessgruppe) und Tor bekommen SIGTERM."""
        with self.sperre:
            k = self.kind
        for p_, gruppe in ((k, True), (self.tor, False)):
            if p_ is not None and p_.poll() is None:
                try:
                    if gruppe:
                        os.killpg(p_.pid, signal.SIGTERM)
                    else:
                        p_.terminate()
                except OSError:
                    pass

    def ende(self):
        """nach dem Motor: warten, wer nicht endet, bekommt SIGKILL (hoechstens 5 s je Prozess)."""
        self.stopp.set()
        with self.sperre:
            pass   # ein Start, der gerade laeuft, sieht danach stopp und startet nichts mehr
        self.beende_kind()
        t = self.tor
        if t is not None and t.poll() is None:
            t.terminate()
            try:
                t.wait(timeout=5)
            except subprocess.TimeoutExpired:
                t.kill()
                t.wait()


# ---------------------------------------------------------------- Dienst
def dienst():
    log('%s startet . Daten %s' % (VERSION, DATA))
    o = optionen()
    ad = os.path.join(DATA, 'anlage')
    grund = standort(o, ad)
    if grund:
        log('VERWEIGERT: %s' % grund)
        return 1
    art, g = t4_lage(ad, DATA)
    if g:
        for x in g:
            log('VERWEIGERT (T4): %s' % x)
        log('VERWEIGERT: %s -- Motor startet nicht' % ('der Pruefstandort ist nicht sauber' if art == 'pruefstandort' else
                                                       'ein eigener Standort nur im Leselauf, ohne Geraeteadresse und ohne Schreibweg'
                                                       if art == 'eigen' else 'der Standort ist nicht lesbar'))
        return 1
    if art == 'eigen':
        log('T4 OK: eigener Standort im Leselauf -- liest und zeichnet auf, stellt nichts; ohne Geraeteadresse, ohne Geraete-Selbsttest, '
            'jeder Stellweg nicht scharf, kein Marker, kein Stellweg-Test, kein Schluessel')
    else:
        log('T4 OK: Pruefstandort aus Attrappen, jeder Stellweg nicht scharf, kein Marker, kein Stellweg-Test')
    n, erster = pruefe_basis(ad)
    log('Standort pruefe(): %s' % ('%d Befunde%s' % (n, (' . erster: ' + erster) if erster else '') if n is not None else 'nicht lesbar: ' + erster))
    tk = os.environ.get('SUPERVISOR_TOKEN') or ''
    if tk:
        env_schreiben(tk)
        log('.wp_env geschrieben (0600, HASS_URL Supervisor-Proxy)')
    else:
        log('FEHLER: kein SUPERVISOR_TOKEN -- homeassistant_api in config.yaml? Mitschnitt ohne Zugang')
    basis_verweis()
    port = motor_json()
    log('Crontab: in der App keine (der Motor liest im Leselauf 0 Takte); Journal und systemd: nicht da')
    messung_b3(str(o.get('lan_probe') or '').strip())
    messung_b4()
    kind = subprocess.Popen([PY, '-B', os.path.join(APP, 'motor', 'motor.py'), '--dienst'], env=motor_umgebung(ad), cwd=DATA)
    log('Motor gestartet (pid %d, Port %d)' % (kind.pid, port))
    stopp = threading.Event()
    sch = []   # KETTE_SCHATTEN_V1: der Schatten (falls an) -- bekommt das Signal mit

    def weiter(nr, _f):
        if not stopp.is_set():
            log('Signal %d -> Motor stoppt' % nr)
        stopp.set()
        try:
            kind.send_signal(signal.SIGTERM)
        except OSError:
            pass
        for s_ in sch:
            s_.signalisieren()
    for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(s, weiter)

    def beobachten():
        url = 'http://127.0.0.1:%d/api/v1/' % port
        ende = time.time() + int(os.environ.get('ES_WARTE_GESUND') or 60)
        version = None
        while not stopp.is_set() and kind.poll() is None:
            try:
                _c, d = http_json(url + 'gesund', zeit=3)
                version = d.get('version')
                break
            except Exception:   # noqa: BLE001
                if time.time() > ende:
                    log('FEHLER: Motor antwortet nicht binnen %s s -- keine Discovery' % os.environ.get('ES_WARTE_GESUND', 60))
                    return
                stopp.wait(2)
        if version is None:
            return
        log('Motor lebt (%s)' % version)
        if o.get('discovery', True) is False:   # DISCOVERY_OPTION_V1
            log('DISCOVERY aus (Option discovery: false) -- die App meldet sich nicht bei der Integration, in Home Assistant aendert sich nichts')
        else:
            discovery(tk, port, version)
        alt = None
        while not stopp.is_set() and kind.poll() is None:
            try:
                _c, d = http_json(url + 'zustand', zeit=5)
                ms = d.get('mitschnitt') or {}
                neu = (d.get('status'), d.get('grund'), ms.get('verbindung'))
                if neu != alt:
                    log('MOTOR status %s . grund %s . scharf %s . betrieb %s . Takte %s . Mitschnitt %s' % (
                        neu[0], neu[1], d.get('scharf'), d.get('betrieb'), (d.get('crontab') or {}).get('zeilen'), neu[2]))
                    alt = neu
            except Exception as x:   # noqa: BLE001
                log('MOTOR Zustand nicht lesbar: %s' % type(x).__name__)
            stopp.wait(60)
    threading.Thread(target=beobachten, name='beobachten', daemon=True).start()
    if art == 'eigen' and os.path.isfile(os.path.join(DATA, 'motor', 'waechter_namen.json')):   # WAECHTER_TAKT_V1
        waechter_verweis()
        log('Waechter des Motors laeuft lesend zu den Minuten %d-59/%d (Standort-Tabelle da)' % (WAECHTER_VERSATZ, WAECHTER_TAKT_MIN))
        threading.Thread(target=waechter_takt, args=(stopp, motor_umgebung(ad), kind), name='waechter', daemon=True).start()
    elif art == 'eigen':
        log('Waechter des Motors: nicht da (keine Standort-Tabelle waechter_namen.json im Konfigurationsordner der App)')
    an, sh, sp, satz = schatten_lage(o, art)   # KETTE_SCHATTEN_V1 / APP_T4_V4
    if an and not tk:
        an, satz = False, 'aus: kein SUPERVISOR_TOKEN (das Lesetor braucht den Zugang der App)'
    elif an and len(tk) < TOR_MIN_ZUGANG:
        an, satz = False, 'aus: Zugang der App kuerzer als %d Zeichen -- das Lesetor startet damit nicht' % TOR_MIN_ZUGANG
    log('SCHATTEN %s' % satz)
    if an:
        sch.append(Schatten(sh, sp, tk, stopp))
        threading.Thread(target=sch[0].takt, name='schatten', daemon=True).start()
    while kind.poll() is None:
        try:
            kind.wait(timeout=1)
        except subprocess.TimeoutExpired:
            pass
        if stopp.is_set():
            try:
                kind.wait(timeout=STOPP_S)
            except subprocess.TimeoutExpired:
                log('Motor nach %d s nicht gestoppt -> SIGKILL' % STOPP_S)
                kind.kill()
                kind.wait()
    rc = kind.returncode
    log('Motor beendet rc %s%s' % (rc, ' (nach Signal)' if stopp.is_set() else ''))
    nach_signal = stopp.is_set()
    for s_ in sch:
        s_.ende()
        log('SCHATTEN beendet (Lesetor und laufende Skripte gestoppt)')
    if not nach_signal:
        stopp.clear()
    return 0 if stopp.is_set() and rc in (0, -signal.SIGTERM) else (rc if rc and rc > 0 else 1)


def main(argv):
    if len(argv) >= 2 and argv[1] == '--t4':
        sv = None
        if '--stuetze-von' in argv:   # APP_T4_V4: die Option wie in der App pruefen (eigener Standort, nie Pruefstandort)
            i = argv.index('--stuetze-von')
            sv = argv[i + 1] if i + 1 < len(argv) else ''
            argv = argv[:i] + argv[i + 2:]
        ad = argv[2]
        dd = argv[3] if len(argv) > 3 else os.path.dirname(os.path.abspath(ad))
        art, g = t4_lage(ad, dd)
        for x in g:
            print('  ' + x)
        if sv is not None:
            an, _h, _p, satz = schatten_lage({'stuetze_von': sv}, art)
            print('SCHATTEN %s' % satz)
        print('ART %s' % (art or '-'))
        print('T4 %s' % ('VERWEIGERT' if g else 'OK'))
        return 1 if g else 0
    return dienst()


if __name__ == '__main__':
    sys.exit(main(sys.argv))
