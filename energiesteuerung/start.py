# -*- coding: ascii -*-
"""start.py -- Startskript der App "DEWO Energiesteuerung" (APP_START_V3, 03.12.2026, Bauplan S9 Teil 1a "der Referenzstandort zieht um", Buendel e3412d;
vorher APP_START_V2 DEWO_V1 01.12.2026, APP_START_V1 Stufe 1). Rueckweg: ein --zurueck e3412d (Vorlage) bzw. App 0.2.0 aus dem Teil-Backup.
Neu in V3:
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
          start.py --t4 ANLAGE_DIR [DATA_DIR]   nur die T4-Pruefung; vorletzte Zeile 'ART pruefstandort|eigen', letzte 'T4 OK' (rc 0) oder
                                         'T4 VERWEIGERT' (rc 1); motor.json wirksam = Vorgabe der App + DATA_DIR/motor/motor.json
Umgebung (nur fuer Proben ausserhalb der App): ES_DATA (/data), ES_APP (Ordner dieser Datei), ES_SUPERVISOR (http://supervisor),
ES_PY (Interpreter des Motors, Vorgabe dieser), ES_WARTE_GESUND (60), ES_KONFIG (/config, der Konfigurationsordner der App).
"""
import ipaddress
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
import urllib.request
from urllib.parse import urlsplit

VERSION = 'APP_START_V3'   # S9 Teil 1a (e3412d): EIGEN_STANDORT_V1, APP_T4_V3, DISCOVERY_OPTION_V1, WAECHTER_TAKT_V1 (V2: DEWO_V1, V1: Stufe 1)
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
    with urllib.request.urlopen(req, timeout=zeit) as r:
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
    for k in ('SUPERVISOR_TOKEN', 'HASS_URL', 'HASS_TOKEN'):   # der Motor liest den Zugang nur aus ~/.wp_env der App (basis/zugang.py: die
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

    def weiter(nr, _f):
        if not stopp.is_set():
            log('Signal %d -> Motor stoppt' % nr)
        stopp.set()
        try:
            kind.send_signal(signal.SIGTERM)
        except OSError:
            pass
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
    return 0 if stopp.is_set() and rc in (0, -signal.SIGTERM) else (rc if rc and rc > 0 else 1)


def main(argv):
    if len(argv) >= 2 and argv[1] == '--t4':
        ad = argv[2]
        dd = argv[3] if len(argv) > 3 else os.path.dirname(os.path.abspath(ad))
        art, g = t4_lage(ad, dd)
        for x in g:
            print('  ' + x)
        print('ART %s' % (art or '-'))
        print('T4 %s' % ('VERWEIGERT' if g else 'OK'))
        return 1 if g else 0
    return dienst()


if __name__ == '__main__':
    sys.exit(main(sys.argv))
