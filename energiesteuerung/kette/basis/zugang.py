# -*- coding: utf-8 -*-
"""Zugang: ~/.wp_env lesen (eine Semantik), HA-Zugang, Influx-Zugang, Maschinen-Waechter.

Semantik (UMBAU_ZIELBILD §3): die Umgebung gewinnt vor der Datei (wie 12 von 21 Ladern; jede Cron-Zeile, die nicht selbst
liest, laedt die Datei vorher). Innerhalb der Datei gilt wie in der Shell ('. ~/.wp_env') der letzte Eintrag eines
Schluessels. Ein Wert wird nie ausgegeben; Fehlertexte nennen nur Schluesselnamen.
"""
import os
import re
import socket

WP_ENV = '~/.wp_env'
INFLUX_CFG = '~/.influxdbv2/configs'
MASCHINE = 'influxdb'


class ZugangFehlt(Exception):
    """Ein Zugangswert fehlt; args[0] nennt die fehlenden Schluessel (nie Werte)."""


def env_datei(pfad=WP_ENV):
    """export-Zeilen einer env-Datei -> dict (der letzte Eintrag gilt, wie in der Shell). BOM, CRLF, 'export ',
    Kommentare, Anfuehrungszeichen. Fehlt sie: {}."""
    p = os.path.expanduser(pfad)
    if not os.path.exists(p):
        return {}
    d = {}
    with open(p, encoding='utf-8', errors='replace') as f:
        for roh in f:
            z = roh.lstrip('\ufeff').strip()
            if not z or z.startswith('#') or '=' not in z:
                continue
            if z.startswith('export '):
                z = z[7:]
            k, v = z.split('=', 1)
            k = k.strip()
            if k:
                d[k] = v.strip().strip('"').strip("'").rstrip('\r')
    return d


def umgebung(pfad=WP_ENV, basis=None):
    """os.environ (oder basis) + Datei; die Umgebung gewinnt -- ein leerer oder nur aus Leerraum bestehender Wert der
    Umgebung zaehlt als fehlend, dann traegt die Datei."""
    d = dict(os.environ if basis is None else basis)
    for k, v in env_datei(pfad).items():
        if not str(d.get(k) or '').strip():
            d[k] = v
    return d


def ha_zugang(env=None, pfad=WP_ENV, umg=None):
    """-> (url ohne Leerraum, ohne '/' und ohne '/api' am Ende, token ohne Leerraum). Fehlt einer: ZugangFehlt.
    env: ein fertiges dict (keine Datei). Ohne env: die Umgebung (umg, Vorgabe os.environ); nur wenn dort HASS_URL oder
    HASS_TOKEN fehlt, ergaenzt die Datei pfad (die Umgebung gewinnt) -- eine unlesbare Datei stoert also nicht, solange
    die Umgebung vollstaendig ist (wie bei Jobs, die bisher nur die Umgebung lasen)."""
    if env is None:
        u = os.environ if umg is None else umg
        voll = str(u.get('HASS_URL') or '').strip() and str(u.get('HASS_TOKEN') or '').strip()
        env = u if voll else umgebung(pfad, basis=u)
    e = env
    url = str(e.get('HASS_URL') or '').strip().rstrip('/')
    if url.endswith('/api'):
        url = url[:-4]
    tok = str(e.get('HASS_TOKEN') or '').strip()
    fehlt = [n for n, w in (('HASS_URL', url), ('HASS_TOKEN', tok)) if not w]
    if fehlt:
        raise ZugangFehlt('/'.join(fehlt))
    return url, tok


def influx_zugang(text=None, pfad=INFLUX_CFG):
    """~/.influxdbv2/configs (TOML-Bloecke [name] mit url/token/org/active) -> (url, token, org) des EINEN aktiven Blocks
    (wie platte.py PLATTE_V3). Sonst ValueError mit Grund (ohne Werte)."""
    if text is None:
        p = os.path.expanduser(pfad)
        if not os.path.exists(p):
            raise ValueError('%s fehlt' % pfad)
        with open(p, encoding='utf-8', errors='replace') as f:
            text = f.read()
    bloecke, name = {}, None
    for z in text.splitlines():
        m = re.match(r'\s*\[(.+?)\]\s*$', z)
        if m:
            name = m.group(1)
            bloecke[name] = {}
            continue
        m = re.match(r'\s*(\w+)\s*=\s*"?([^"]*?)"?\s*$', z)
        if m and name is not None:
            bloecke[name][m.group(1)] = m.group(2)
    aktiv = [n for n, b in bloecke.items() if b.get('active', '').lower() == 'true']
    if len(aktiv) != 1:
        raise ValueError('%d aktive Bloecke in %s, erwartet 1' % (len(aktiv), pfad))
    b = bloecke[aktiv[0]]
    fehlt = [k for k in ('url', 'token', 'org') if not b.get(k)]
    if fehlt:
        raise ValueError('%s fehlt in %s' % ('/'.join(fehlt), pfad))
    return b['url'].rstrip('/'), b['token'], b['org']


def in_der_app():
    """MASCHINE_APP_V1 (09.12.2026, Buendel e5412a, Auftrag BAU_2026-12-47 A2): True nur mit ES_IN_APP=1 in der Umgebung -- die App setzt es
    fuer Laeufe, die sie selbst fuehrt (start.py); auf dem Rechner ist es nie gesetzt. Rueckweg: ein --zurueck e5412a."""
    return os.environ.get('ES_IN_APP') == '1'


def maschine(name=MASCHINE):
    """-> (True, '') auf der genannten Maschine, sonst (False, gefundener Name). MASCHINE_APP_V1: in der App (ES_IN_APP=1) gilt die Maschine."""
    h = socket.gethostname()
    return (h == name or in_der_app(), h)


def wp_env_da(pfad=WP_ENV):
    """Maschinen-Zeuge nach REGELN §11.46: die Datei ~/.wp_env existiert. MASCHINE_APP_V1: in der App (ES_IN_APP=1) gilt der Zeuge."""
    return in_der_app() or os.path.exists(os.path.expanduser(pfad))
