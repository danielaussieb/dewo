# -*- coding: ascii -*-
"""Diagnose der Energiesteuerung (DIAGNOSE_V1, INTEGRATION_V19, 01.12.2026, Buendel e3312b; Nacht-Auftrag Nr. 4): HAs Menue "Diagnose herunterladen".

Inhalt: was jemand braucht, um einen Fehler zu verstehen -- ohne Haushaltsdaten. Fassungen (Integration, Gesicht, Dialog, Motor, Schnittstelle,
Katalog, Anzeige-Modell), der Eintrag (Quelle, Zustand), welche Dateien unter /config/energiesteuerung liegen (nur ja/nein), der Koordinator (letzter
Abruf, letzter Erfolg und Ausfall mit Zeit, Fehler als Klartext), der Motor ueber die vorhandenen LESENDEN GET-Pfade (gesund, zustand, takte, lernen
-- gesicht.motor_holen, kein neuer Pfad, kein POST), die Schutz-Lage (angehalten, scharf je Stellweg, Selbsttest), die Zahl der Entities der
Integration und ihre Zustandsklassen, je Rolle des Standorts (Schluessel wie pv.w) liefert | tot | fehlt -- nie eine Entity-ID.
Schwaerzung: eine Allowlist -- jedes Feld wird einzeln uebernommen, Texte gehen durch schwaerzen() (Adressen, IPs, Host:Port, Entity-IDs, lange
Hex-Folgen, E-Mail, die Namen des Hauses: Standortname, Nutzer, Geraete, Dinge des Anzeige-Modells, Koordinaten); danach async_redact_data mit
SCHWARZ als zweite Sicherung. Schreibt nichts, ruft keinen Dienst.
DIAGNOSE_V5 (19.12.2026, Paket P2, MELDER_V1): dazu der Teil melder -- wer meldet (rechner | integration | unbekannt, mit Klartext und Grund aus
dem Waechter), Stand und Alter des Waechters, Befunde (geschwaerzt), wie viele gemeldet, TOT gemeldet, im Anlauf, Zahl der Handys und Fehler, die
letzten Aktionen des Melders (Art, Kennung, ok, Fehler; nie ein Text einer Meldung). Liest nur den Melder im Speicher."""
from __future__ import annotations

import asyncio
import os
import re
from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from . import gesicht as _g
from .entwurf import DATEI_ENTWURF, INTEGRATION_VERSION, ORDNER

DIAGNOSE_VERSION = 'DIAGNOSE_V5'   # V5 MELDER_V1 (Teil melder, Paket P2). V4 (02.12., Abnahme e3312b live rot, LERNER_OHNE_TEXT_V1): je Lerner kein Text mehr -- er wird aus Notizen der Daten gebaut (Quelle eines Startwerts mit dem Namen einer Person, die HA nicht kennt; Schwaerzen findet sie nicht); status, n, n_min, stand bleiben. V3 (Nachpruefer e3312b, VORSILBE_V1): Stichwort auch mit Vorsilbe/Endung (db_passwort=, mqtt_pw:, motor_schluessel=, kennwort=), mit Schema (Authorization: Bearer|Basic ...), in JSON-Form ("token": ...), Wert in Anfuehrungszeichen (auch offen bis Zeilenende, mit maskiertem Zeichen) und Wert bis zum naechsten Leerraum (auch ueber , und ;). V2 (Zweitpruefer e3312b): alle Texte durch schwaerzen(), Rollen-Schluessel nur aus dem Katalog, mehr Stichwoerter, UUID
DIAGNOSE_PFADE = ('/api/v1/gesund', '/api/v1/zustand', '/api/v1/takte', '/api/v1/lernen')   # lesend (SCHNITTSTELLE.md Abschnitt 1), sonst keiner
DATEIEN = ('motor.json', 'anzeige.json', 'anzeige_app.json', 'anordnung.json', 'kacheln.json', '.motor_schluessel', DATEI_ENTWURF)   # nur: liegt sie da?
SCHWARZ = {'adresse', 'url', 'host', 'port', 'entity_id', 'entity_ids', 'entry_id', 'unique_id', 'device_id', 'config_entry_id', 'von', 'user_id',
           'name_by_user', 'latitude', 'longitude', 'token', 'password', 'pfad', 'befehl', 'kurz', 'plan', 'belege', 'reihen', 'abweichungen', 'merkmale'}
TEXT_MAX = 300
_URL = re.compile(r'\b[a-zA-Z][a-zA-Z0-9+.-]*://\S+')
_MAIL = re.compile(r'\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b')
_IP4 = re.compile(r'(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])')
_IP6 = re.compile(r'(?<![\w:])(?:[0-9a-fA-F]{0,4}:){2,7}[0-9a-fA-F]{0,4}(?![\w:])')
_HOSTPORT = re.compile(r'(?<![\w.:-])(?!\d{4}-\d\d-\d\dT)(?=[\w.-]*[a-zA-Z])[\w][\w.-]*:\d{2,5}\b')   # nie ein Zeitstempel (2026-12-01T20:00)
_ENT = re.compile(r'\b[a-z][a-z0-9_]*\.(?!(?:json|txt|py|tgz|gz|log|csv|md|yaml|js)\b)[a-z0-9_]{2,}')
_HEX = re.compile(r'(?<![0-9a-fA-F])[0-9a-fA-F]{24,}(?![0-9a-fA-F])')
_UUID = re.compile(r'(?<![0-9a-fA-F-])[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}(?![0-9a-fA-F-])')
_ROLLE = re.compile(r'[a-z_]+(?:\.[a-z0-9_]+)+')   # Form eines Katalog-Schluessels; gilt nur, wenn der Katalog ihn kennt (eine Entity-ID hat dieselbe Form)
_GEHEIM = re.compile(r'(?P<kw>(?<![A-Za-z0-9])\w{0,40}?(?:TOKEN|PASSWORD|PASSWORT|PASSWD|(?<!ENG)PASS|PWD|PW|SECRET|GEHEIMNIS|KENNWORT|API_?KEY|KEY|SCHLUESSEL|AUTH)\w{0,20}["\']?\s*[:=]\s*(?:(?:Bearer|Basic|Token|Digest|Negotiate)\s+)?)(?:"(?:[^"\\\n]|\\.)*"?|\'(?:[^\'\\\n]|\\.)*\'?|[^\s"\']{3,})'
                     r'|(?P<b>\bBearer\s+)[\w.-]{6,}'
                     r'|eyJ[\w-]{10,}\.[\w.-]*|-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?(?:-----END [A-Z ]*PRIVATE KEY-----|$)', re.I)   # wie ein.py GEHEIM, nur breiter
_TOT = ('unavailable', 'unknown')
_KENNUNG = re.compile(r'[a-z][a-z0-9_]{0,39}')
ABRUF = 'abruf_fehler'   # Marke einer Motor-Antwort, die nicht kam (nie ein Feld des Motors)


def schwaerzen(t: Any, namen: tuple[str, ...] = ()) -> str | None:
    """Ein Text -> ohne Geheimnisse (Token, Bearer, Passwort, Schluessel), Adressen, IPs, Host:Port, Entity-IDs, lange Hex-Folgen, E-Mail und ohne die
    Namen in namen (ganzes Wort, gross/klein egal).
    None bleibt None; alles andere wird Text (hoechstens TEXT_MAX Zeichen)."""
    if t is None:
        return None
    s = str(t)
    s = _GEHEIM.sub(lambda m: (m.group('kw') or m.group('b') or '') + '<geheim>', s)
    s = _URL.sub('<adresse>', s)
    s = _MAIL.sub('<mail>', s)
    s = _IP4.sub('<ip>', s)
    s = _IP6.sub(lambda m: '<ip>' if (m.group(0).count(':') >= 3 or '::' in m.group(0)) else m.group(0), s)
    s = _HOSTPORT.sub('<adresse>', s)
    s = _ENT.sub('<entity>', s)
    s = _UUID.sub('<uuid>', s)
    s = _HEX.sub('<hex>', s)
    for n in sorted(namen, key=len, reverse=True):   # ab 5 Zeichen als Wortanfang (auch mit Endung), kuerzer als ganzes Wort -- wie diagnose_gate
        s = re.sub(r'(?<!\w)' + re.escape(n) + (r'(?!\w)' if len(n) < 5 else ''), '<name>', s, flags=re.I)
    return s[:TEXT_MAX]


def _skalar(x: Any) -> bool:
    return x is None or isinstance(x, (bool, int, float))


def kennung(n: Any) -> str:
    """Eine Kennung des Katalogs bzw. des Motors (Stellweg, Lerner): nur [a-z][a-z0-9_]*, sonst '<anders>' -- nie mit Namen geschwaerzt (Schluessel bleiben eindeutig)."""
    return n if isinstance(n, str) and _KENNUNG.fullmatch(n) else '<anders>'


def _felder(d: Any, schluessel: tuple[str, ...], namen: tuple[str, ...], kennungen: tuple[str, ...] = ()) -> dict[str, Any] | None:
    """Allowlist: genau diese Felder eines Objekts; Zahlen/Wahrheitswerte/None wie sie sind, Text geschwaerzt (Felder in kennungen als Kennung),
    alles andere nur seine Art."""
    if not isinstance(d, dict):
        return None
    out: dict[str, Any] = {}
    for k in schluessel:
        if k not in d:
            continue
        v = d[k]
        out[k] = v if _skalar(v) else (kennung(v) if k in kennungen else schwaerzen(v, namen) if isinstance(v, str) else type(v).__name__)
    return out


def namen_des_hauses(hass: HomeAssistant, anz: dict | None, users: list[Any]) -> tuple[str, ...]:
    """Die Namen, die nie in der Diagnose stehen: Standortname, Nutzer, Geraete (Registry), Dinge des Anzeige-Modells (Name, Text), Koordinaten."""
    n: set[str] = set()
    for x in (hass.config.location_name,):
        if isinstance(x, str):
            n.add(x)
            n.update(w for w in re.split(r'[\s/,;()-]+', x) if len(w) >= 3)
    for u in users:
        if getattr(u, 'name', None):
            n.add(u.name)
            n.update(w for w in re.split(r'\s+', u.name) if len(w) >= 3)
    for d in dr.async_get(hass).devices:   # iterieren liefert die Eintraege (die Abbildung ist seit HA 2026.10 veraltet)
        for x in (d.name_by_user, d.name):
            if isinstance(x, str):
                n.add(x)
    for d in (anz or {}).get('dinge') or []:
        if isinstance(d, dict):
            for x in (d.get('name'), d.get('text')):
                if isinstance(x, str):
                    n.add(x)
    for k in (hass.config.latitude, hass.config.longitude):
        if isinstance(k, (int, float)) and not isinstance(k, bool):
            n.update({str(k), '%.4f' % k, '%.3f' % k, '%.2f' % k})
    return tuple(sorted(x for x in n if isinstance(x, str) and len(x.strip()) >= 3))


def _zeit(t: Any) -> str | None:
    try:
        return t.isoformat()
    except AttributeError:
        return None


def zustand_teil(z: Any, namen: tuple[str, ...]) -> dict[str, Any] | None:
    """GET /api/v1/zustand -> die Felder, die einen Fehler erklaeren (Abschnitt 2), ohne Rollen-Werte, Mitschnitt-Reihen und Personen."""
    if not isinstance(z, dict):
        return None
    out = _felder(z, ('schnittstelle', 'version', 'um', 'betrieb', 'scharf', 'status', 'grund', 'gestartet_um', 'herzschlag_um', 'herzschlag_alter_s',
                      'laeuft'), namen) or {}
    out['neustart'] = _felder(z.get('neustart'), ('um', 'grund'), namen)
    out['crontab'] = _felder(z.get('crontab'), ('zeilen', 'quelle', 'gelesen_um'), namen)
    ll = z.get('leselauf')
    out['leselauf'] = _felder(ll, ('tag', 'gleich', 'fehlt', 'extra', 'ohne_beleg', 'offen', 'quelle', 'fremde_starts'), namen)
    if isinstance(ll, dict) and isinstance(ll.get('abweichungen'), list) and out['leselauf'] is not None:
        out['leselauf']['abweichungen_anzahl'] = len(ll['abweichungen'])
    fe = z.get('fehler') if isinstance(z.get('fehler'), list) else []
    out['fehler'] = {'anzahl': len(fe), 'letzte': [_felder(x, ('um', 'text'), namen) for x in fe[-5:]]}
    mi = z.get('mitschnitt')
    out['mitschnitt'] = _felder(mi, ('aktiv', 'tage', 'platz_b', 'grenze_b', 'aeltester_tag', 'fehler'), namen)
    if isinstance(mi, dict) and out['mitschnitt'] is not None:
        out['mitschnitt']['reihen_anzahl'] = len(mi['reihen']) if isinstance(mi.get('reihen'), list) else None
        out['mitschnitt']['verbindung'] = mi.get('verbindung') if _skalar(mi.get('verbindung')) else type(mi.get('verbindung')).__name__   # fehlt sie: None (S3-Gate e3312b: KeyError -> HTTP 500)
    return out


def schutz_teil(z: Any, namen: tuple[str, ...]) -> dict[str, Any] | None:
    """zustand.schutz -> angehalten ja/nein (seit), Schluessel am Motor da, je Stellweg scharf und warum, Selbsttest je Stellweg -- ohne Personen."""
    s = z.get('schutz') if isinstance(z, dict) else None
    if not isinstance(s, dict):
        return None
    na = s.get('not_aus')
    out: dict[str, Any] = {'angehalten': na is not None, 'angehalten_seit': schwaerzen(na.get('seit'), namen) if isinstance(na, dict) else None,
                           'angehalten_grund': schwaerzen(na.get('grund'), namen) if isinstance(na, dict) else None,
                           'schluessel_am_motor': s.get('schluessel') is True, 'fehler': schwaerzen(s.get('fehler'), namen)}
    sw = s.get('stellwege') if isinstance(s.get('stellwege'), dict) else {}
    out['stellwege'] = {}
    for n, v in sorted(sw.items()):
        if not isinstance(v, dict):
            continue
        e = _felder(v, ('scharf', 'seit', 'grund', 'an_moeglich', 'an_grund', 'marker', 'freigabe', 'sperre_wirkt', 'steller'), namen) or {}
        e['test'] = _felder(v.get('test'), ('bestanden_am', 'gilt_bis'), namen)
        e['kanal'] = _felder(v.get('kanal'), ('status', 'stand', 'betrieb'), namen)
        out['stellwege'][kennung(n)] = e
    out['nicht_im_not_aus'] = [kennung(x) for x in s.get('nicht_im_not_aus') or [] if isinstance(x, str)]
    st = s.get('selbsttest')
    if isinstance(st, dict):
        out['selbsttest'] = {'um': schwaerzen(st.get('um'), namen) if isinstance(st.get('um'), str) else (st.get('um') if _skalar(st.get('um')) else None),
                             'stellwege': {kennung(n): _felder(v, ('status', 'grund'), namen) for n, v in sorted((st.get('stellwege') or {}).items())
                                           if isinstance(v, dict)} if isinstance(st.get('stellwege'), dict) else None}
    else:
        out['selbsttest'] = None
    return out


def lernen_teil(d: Any, namen: tuple[str, ...]) -> dict[str, Any] | None:
    if not isinstance(d, dict):
        return None
    out = _felder(d, ('schnittstelle', 'version', 'um', 'status', 'grund', 'lauf'), namen) or {}
    out['lerner'] = [_felder(x, ('name', 'status', 'n', 'n_min', 'stand'), namen, ('name',))   # LERNER_OHNE_TEXT_V1: kein freier Text aus den Daten
                     for x in d.get('lerner') or [] if isinstance(x, dict)][:40]
    return out


def takte_teil(d: Any, namen: tuple[str, ...]) -> dict[str, Any] | None:
    if not isinstance(d, dict):
        return None
    out = _felder(d, ('schnittstelle', 'version', 'um'), namen) or {}
    out['crontab'] = _felder(d.get('crontab'), ('zeilen', 'quelle', 'gelesen_um'), namen)
    out['takte_anzahl'] = len(d['takte']) if isinstance(d.get('takte'), list) else None
    return out


def rollen_teil(anz: Any, zustand_von, kat: Any = None) -> dict[str, Any]:
    """Je Rolle des Anzeige-Modells (Schluessel des Katalogs) liefert | tot | fehlt -- nie die Entity. Eine Liste: das schlechteste ihrer Glieder.
    Als Schluessel steht nur, was die Form eines Katalog-Schluessels hat UND im Katalog steht; alles andere zaehlt nur (fremd)."""
    rollen: dict[str, str] = {}
    abl: dict[str, str] = {}
    ohne = fremd = 0
    bekannt = (kat or {}).get('eintraege') if isinstance(kat, dict) and isinstance(kat.get('eintraege'), dict) else {}
    gut = lambda k: isinstance(k, str) and _ROLLE.fullmatch(k) is not None and k in bekannt
    rang = {'liefert': 0, 'tot': 1, 'fehlt': 2}

    def urteil(ids: list[str]) -> str:
        w = 'liefert'
        for i in ids:
            s = zustand_von(i)
            u = 'fehlt' if s is None else ('tot' if s in _TOT else 'liefert')
            w = u if rang[u] > rang[w] else w
        return w

    def ids_von(r: dict) -> list[str]:
        v = r.get('entity_ids') if isinstance(r.get('entity_ids'), list) else [r.get('entity_id')]
        return [x for x in v if isinstance(x, str) and x]

    for d in (anz or {}).get('dinge') or [] if isinstance(anz, dict) else []:
        for r in ((d or {}).get('rollen') or {}).values() if isinstance(d, dict) else []:
            if not isinstance(r, dict) or not ids_von(r):
                continue
            k = r.get('schluessel')
            if not isinstance(k, str) or not k:
                ohne += 1
                continue
            if not gut(k):
                fremd += 1
                continue
            u = urteil(ids_von(r))
            rollen[k] = u if rang[u] > rang.get(rollen.get(k, 'liefert'), 0) or k not in rollen else rollen[k]
    for k, r in sorted(((anz or {}).get('ableitungen') or {}).items() if isinstance(anz, dict) else []):
        if isinstance(r, dict) and ids_von(r):
            if not gut(k):
                fremd += 1
                continue
            abl[k] = urteil(ids_von(r))
    zahl = {u: sum(1 for x in rollen.values() if x == u) for u in rang}
    return {'rollen': dict(sorted(rollen.items())), 'ableitungen': abl, 'ohne_schluessel': ohne, 'fremd': fremd, 'zahl': zahl}


def melder_teil(hass: HomeAssistant, entry: ConfigEntry, namen: tuple[str, ...]) -> dict[str, Any]:
    """DIAGNOSE_V5: der Stand des Melders (melder.py MELDER_V1) -- wer meldet, Waechter-Stand, gemeldet, letzte Aktionen; Texte geschwaerzt. Wirft nie."""
    try:
        from . import melder as _m
        m = _m.geladen(hass, entry)
        if m is None:
            return {'geladen': False}
        return dict(m.diagnose(lambda t: schwaerzen(t, namen)), geladen=True)
    except Exception as x:   # noqa: BLE001 -- die Diagnose stirbt nie am Melder
        return {'geladen': None, 'fehler': schwaerzen('%s: %s' % (type(x).__name__, x), namen)}


def ohmpilot_teil(hass: HomeAssistant, entry: ConfigEntry) -> dict[str, Any] | None:
    """STILLE_WERTE_V1: nur Zahlen aus dem Geraet; ohne Ohmpilot None. Wirft nie."""
    try:
        from . import ohmpilot_ha as _ohm
        g = _ohm.holen(hass, entry)
        return None if g is None else {x: g.o.werte.get(x) for x in ('status', 'modus', 'soll', 'uhr', 'w')}
    except Exception as x:   # noqa: BLE001 -- die Diagnose stirbt nie am Ohmpiloten
        return {'fehler': type(x).__name__}


async def _motor(hass: HomeAssistant, k: Any) -> dict[str, Any]:
    """Die vier LESENDEN Pfade des Motors, gleichzeitig, je mit gesicht.motor_holen (nur GET, Zeitablauf ZEIT_S). -> {pfad: Antwort | {'fehler': Text}}"""
    if k is None or not getattr(k, 'adresse', None):
        return {p: {ABRUF: 'Motor nicht eingerichtet'} for p in DIAGNOSE_PFADE}
    s = async_get_clientsession(hass)
    res = await asyncio.gather(*[_g.motor_holen(s, k.adresse, p) for p in DIAGNOSE_PFADE], return_exceptions=True)
    return {p: (r if isinstance(r, dict) else {ABRUF: '%s: %s' % (type(r).__name__, r)}) for p, r in zip(DIAGNOSE_PFADE, res)}


def _dateien(conf: str) -> dict[str, Any]:
    o = os.path.join(conf, ORDNER)
    return {n: os.path.isfile(os.path.join(o, n)) for n in DATEIEN}


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: ConfigEntry) -> dict[str, Any]:
    """HAs Diagnose des Eintrags (diagnostics-Plattform). Liest nur."""
    k = (hass.data.get(_g.DOMAIN) or {}).get(entry.entry_id)
    res = await hass.async_add_executor_job(_g.anzeige_lesen, hass.config.path(*_g.ANZEIGE_DATEI))
    anz = res.get('anzeige') if res.get('ok') else None
    kat = await hass.async_add_executor_job(_g.katalog_lesen)
    dateien = await hass.async_add_executor_job(_dateien, hass.config.path())
    users = await hass.auth.async_get_users()
    namen = namen_des_hauses(hass, anz, users)
    M = await _motor(hass, k)
    z = M['/api/v1/zustand']
    manifest = None
    try:
        from homeassistant.loader import async_get_integration
        manifest = (await async_get_integration(hass, _g.DOMAIN)).version
    except Exception:   # noqa: BLE001 -- die Fassung ist nur eine Angabe
        manifest = None
    fassungen = {'diagnose': DIAGNOSE_VERSION, 'integration': INTEGRATION_VERSION, 'manifest': str(manifest) if manifest else None, 'gesicht': _g.VERSION,
                 'schnittstelle_soll': _g.SCHNITTSTELLE, 'katalog': schwaerzen(kat.get('version'), namen) if isinstance(kat.get('version'), str) else None,
                 'anzeige_modell': schwaerzen(anz.get('version'), namen) if isinstance(anz, dict) and isinstance(anz.get('version'), str) else None,
                 'anzeige_katalog': schwaerzen(anz.get('katalog_version'), namen) if isinstance(anz, dict) and isinstance(anz.get('katalog_version'), str) else None,
                 'motor': schwaerzen(z.get('version'), namen) if isinstance(z.get('version'), str) else None,
                 'schnittstelle_motor': z.get('schnittstelle') if _skalar(z.get('schnittstelle')) else None}
    koord: dict[str, Any] = {'geladen': k is not None}
    if k is not None:
        aus = getattr(k, 'aussen', None)
        x = k.last_exception
        koord.update({'letzter_abruf_ok': bool(k.last_update_success), 'abfrage_s': _g.ABFRAGE_S, 'adresse_fehler': schwaerzen(k.fehler, namen),
                      'letzter_erfolg_um': _zeit(aus.letzt_ok[1]) if aus is not None and aus.letzt_ok else None,
                      'ausfall_seit': _zeit(aus.ausfall[1]) if aus is not None and aus.ausfall else None,
                      'fehler_art': type(x).__name__ if x is not None else None, 'fehler': schwaerzen(x, namen) if x is not None else None,
                      'motor_um': schwaerzen((k.data or {}).get('um'), namen) if isinstance(k.data, dict) and isinstance((k.data or {}).get('um'), str) else None,
                      'stellwege_mit_test': [kennung(n) for n in k.stellwege]})
        if aus is not None:
            at = aus.attribute()
            koord['aussen'] = {'minuten': aus.minuten(), 'grenze_min': at.get('grenze_min'), 'text': schwaerzen(at.get('text'), namen),
                               'gestellt': [{'ok': e.get('ok'), 'ist': schwaerzen(e.get('ist'), namen)} for e in at.get('gestellt') or []]}
    ents = er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)
    klassen: dict[str, int] = {'wert': 0, 'nicht verfuegbar': 0, 'unbekannt': 0, 'ohne Zustand': 0}
    je: dict[str, int] = {}
    for e in ents:
        s = hass.states.get(e.entity_id)
        c = 'ohne Zustand' if s is None else {'unavailable': 'nicht verfuegbar', 'unknown': 'unbekannt'}.get(s.state, 'wert')
        klassen[c] += 1
        je[e.domain] = je.get(e.domain, 0) + 1
    zv = lambda i: (lambda s: None if s is None else s.state)(hass.states.get(i))
    out = {
        'fassungen': fassungen,
        'eintrag': {'quelle': entry.source, 'zustand': getattr(entry.state, 'value', str(entry.state)), 'adresse_aus_app': isinstance(entry.data.get('adresse'), str),
                    'neu_konfigurierbar': True},
        'dateien': dateien,
        'anzeige_modell': {'ok': bool(res.get('ok')), 'grund': schwaerzen(res.get('grund'), namen) if not res.get('ok') else None},
        'koordinator': koord,
        'motor': {n: ({ABRUF: schwaerzen(M[p][ABRUF], namen)} if ABRUF in M[p] else f(M[p], namen))
                  for n, p, f in (('gesund', '/api/v1/gesund', lambda d, nm: _felder(d, ('ok', 'version', 'schnittstelle', 'um'), nm)),
                                  ('zustand', '/api/v1/zustand', zustand_teil), ('takte', '/api/v1/takte', takte_teil), ('lernen', '/api/v1/lernen', lernen_teil))},
        'schutz': schutz_teil(z, namen),
        'entities': {'anzahl': len(ents), 'zustaende': klassen, 'je_art': dict(sorted(je.items()))},
        'standort': rollen_teil(anz, zv, kat),
        'melder': melder_teil(hass, entry, namen),   # DIAGNOSE_V5
        'ohmpilot': ohmpilot_teil(hass, entry),   # STILLE_WERTE_V1: die Rohwerte zum Nachmessen, frueher Attribute am Sensor Status
    }
    return async_redact_data(out, SCHWARZ)
