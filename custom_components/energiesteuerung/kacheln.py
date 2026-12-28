# -*- coding: ascii -*-
"""kacheln.py -- EIGENE_KACHEL_V1 (27.12.2026): was ein Haus ausser den Teilen, die die App kennt, auf der Seite sehen will -- Zisterne, Raeume, Zirkulation.

Jede Kachel ist eine Angabe aus der Einrichtung (optionen.py, Schritte kacheln und kachel): Name, Bild, grosser Wert, Fuellstand in Prozent und weitere Werte aus Home
Assistant. Mit "bei" steht sie nicht als eigene Kachel da, sondern im Fenster eines Teils (alle Raeume im Fenster des Hauses). Sie zeigt nur: die App plant und schaltet
damit nichts. Antippen eines Werts oeffnet ihn in Home Assistant.

KACHEL_SCHALTER_V1 (28.12.2026): freiwillig steht ein Schalter dabei (Feld schalter), den der Mensch auf der Kachel oder in ihrem Fenster selbst ein- und ausschaltet. Geschaltet
wird aus der Seite ueber Home Assistant, mit den Rechten dessen, der tippt; die App schaltet ihn nie. Was die App selbst stellt, nimmt die Einrichtung nicht an.

Abgelegt in /config/energiesteuerung/kacheln.json, geschrieben nur aus der Einrichtung (nur Admin). Form: {'version', 'kacheln': [{'id', 'name', 'bild', 'bei', 'haupt',
'pegel', 'schalter', 'werte': [Entity], 'still': True}]}; bild, bei, haupt, pegel und schalter fehlen, wenn nichts gewaehlt ist. Ein Wasser-, Rauch- oder Gasmelder auf der Kachel meldet sich auch
oben auf der Seite; mit still nicht (Regensensor).

KACHEL_NAME_V1 (27.12.2026): die Kacheln der Teile, die die App kennt, lassen sich umbenennen (optionen.py, Schritt kacheln_namen). Dafuer steht daneben 'namen':
{Kennung: Name}; eine zusammengelegte Kachel hat die Kennung '@' und ihre Teile. Ohne Eintrag gilt der Name aus NAMEN bzw. aus der Einrichtung. Nur Anzeige."""
from __future__ import annotations

import json
import os
import re
import shutil
import tempfile
from typing import Any

VERSION = 'KACHELN_V1'
DATEI = ('energiesteuerung', 'kacheln.json')
VORHER = 'kacheln.vorher.json'
MAX_KACHELN, MAX_WERTE, MAX_NAME, MAX_BYTES = 30, 30, 40, 100_000
BILDER = {'tropfen': 'Tropfen', 'wasserhahn': 'Wasserhahn', 'zisterne': 'Speicher oder Zisterne', 'zirkulation': 'Kreislauf', 'heizkoerper': 'Heizk\u00f6rper',
          'geb': 'Haus', 'blitz': 'Strom', 'flamme': 'Feuer', 'solar': 'Sonne'}   # Sinnbilder des Anlagenbilds (SINNBILD)
ARTEN = ('sensor', 'binary_sensor', 'switch', 'light', 'fan', 'climate', 'cover', 'valve', 'water_heater', 'humidifier', 'number', 'select', 'button', 'datetime', 'date', 'time',
         'input_boolean', 'input_number', 'input_select', 'input_datetime', 'input_button', 'timer', 'counter', 'schedule', 'person')
# KACHEL_NAME_V1: wie die Kachel eines Platzes ohne eigenen Namen heisst; dieselben Worte wie kurz in KACHEL (anlagenbild.js), test_kachel_namen.py vergleicht beide
NAMEN = {'netz': 'Netz', 'pv': 'PV', 'pv_zusatzakku': 'PV am Zusatzakku', 'hausakku': 'Akku', 'zusatzakku': 'Zusatzakku', 'auto': 'Auto', 'waermepumpe': 'W\u00e4rmepumpe', 'heizstab': 'Heizstab',
         'holzkessel': 'Holzkessel', 'heizkessel': 'Heizkessel', 'solarthermie': 'Solarthermie', 'puffer': 'Puffer', 'warmwasser': 'Warmwasser', 'haus': 'Wohnhaus', 'nebengebaeude': 'Nebengeb\u00e4ude'}
MAX_NAMEN, MAX_KENNUNG = 100, 400
SCHALTER_ARTEN = ('switch', 'input_boolean', 'light', 'fan')   # KACHEL_SCHALTER_V1: kennen nur an und aus, dieselben wie SCHALTER_ART im Bild
ID = re.compile(r'[a-z0-9_]{1,40}')
ENTITY = re.compile(r'(?:%s)\.[a-z0-9_]+' % '|'.join(ARTEN))
FELDER = ('id', 'name', 'bild', 'bei', 'haupt', 'pegel', 'schalter', 'werte', 'still')


def pruefen(d: Any) -> str:
    """'' = gut, sonst der Grund. Rein."""
    if not isinstance(d, dict) or d.get('version') != VERSION or not isinstance(d.get('kacheln'), list) or set(d) - {'version', 'kacheln', 'namen'}:
        return 'Form falsch'
    if len(d['kacheln']) > MAX_KACHELN:
        return 'mehr als %d Kacheln' % MAX_KACHELN
    n = d.get('namen', {})
    if not isinstance(n, dict) or len(n) > MAX_NAMEN or not all(1 <= len(i) <= MAX_KENNUNG and isinstance(w, str) and w.strip() and len(w) <= MAX_NAME for i, w in n.items()):
        return 'Namen unbrauchbar'
    schon = set()
    for k in d['kacheln']:
        if not isinstance(k, dict) or set(k) - set(FELDER):
            return 'eine Kachel hat die falsche Form'
        if not isinstance(k.get('id'), str) or not ID.fullmatch(k['id']) or k['id'] in schon:
            return 'eine Kennung ist unbrauchbar oder doppelt'
        schon.add(k['id'])
        if not isinstance(k.get('name'), str) or not k['name'].strip() or len(k['name']) > MAX_NAME:
            return '%s: Name fehlt oder ist zu lang' % k['id']
        w = k.get('werte', [])
        if not isinstance(w, list) or len(w) > MAX_WERTE:
            return '%s: Werte sind keine Liste oder zu viele' % k['id']
        E = [k[f] for f in ('haupt', 'pegel', 'schalter') if f in k] + w
        if not E or not all(isinstance(e, str) and ENTITY.fullmatch(e) for e in E):
            return '%s: ein Wert fehlt oder ist unbrauchbar' % k['id']
        if 'schalter' in k and k['schalter'].split('.')[0] not in SCHALTER_ARTEN:
            return '%s: Schalter unbrauchbar' % k['id']
        if 'still' in k and k['still'] is not True:
            return '%s: still ist nicht wahr' % k['id']
        if 'bild' in k and k['bild'] not in BILDER:
            return '%s: Bild unbekannt' % k['id']
        if 'bei' in k and not (isinstance(k['bei'], str) and 1 <= len(k['bei']) <= 80):
            return '%s: Teil unbrauchbar' % k['id']
    return '' if len(json.dumps(d)) <= MAX_BYTES else 'zu gross'


def alles(pfad: str) -> tuple[list[dict[str, Any]], dict[str, str], str]:
    """-> (Kacheln, Namen, '') oder ([], {}, Grund); fehlt die Datei: ([], {}, '')."""
    if not os.path.isfile(pfad):
        return [], {}, ''
    try:
        with open(pfad, encoding='utf-8') as f:
            d = json.load(f)
    except (OSError, ValueError, RecursionError) as x:
        return [], {}, 'Eigene Kacheln unlesbar (%s)' % type(x).__name__
    g = pruefen(d)
    return ([], {}, 'Eigene Kacheln unbrauchbar (%s)' % g) if g else (d['kacheln'], d.get('namen', {}), '')


def lesen(pfad: str) -> tuple[list[dict[str, Any]], str]:
    """-> (Kacheln, '') oder ([], Grund)."""
    L, _n, g = alles(pfad)
    return L, g


def gruppe(ids: list[str]) -> str:
    """Kennung einer zusammengelegten Kachel; die Reihenfolge der Teile ist gleich (wie gruppenKennung im Bild)"""
    return '@' + '+'.join(sorted(ids))


def pv_paar(D: Any) -> tuple[str, str] | None:
    """PV_EINE_KACHEL_V1 (28.12.2026): stehen die Module am Zusatzakku in der PV-Kachel, dann (ihre Kennung, die der PV), sonst None. D = Dinge des Anzeige-Modells;
    dieselbe Regel wie _pvZusammen im Bild: die PV hat einen Messwert, selbst oder an einer Flaeche."""
    hat = lambda d: any(e for r in (d.get('rollen') or {}).values() if isinstance(r, dict) for e in r.get('entity_ids') or [r.get('entity_id')]) or any(isinstance(f, dict) and f.get('ids') for f in d.get('flaechen') or [])
    je = {p: next((d['id'] for d in D or [] if isinstance(d, dict) and d.get('platz') == p and isinstance(d.get('id'), str) and (p != 'pv' or hat(d))), None) for p in ('pv_zusatzakku', 'pv')}
    return (je['pv_zusatzakku'], je['pv']) if all(je.values()) else None


def namen_pv(N: dict[str, str], paar: tuple[str, str] | None, A: Any = None) -> dict[str, str]:
    """hatte die PV-Kachel keinen eigenen Namen oder ist sie in der Anordnung A noch mit den Modulen am Zusatzakku zusammengelegt, heisst sie wie diese Gruppe (wie namenPv im Bild). Rein."""
    if not paar:
        return N
    von, nach = paar
    aus, dazu = {}, []
    gilt = any(von in g and nach in g for art in ('quer', 'hoch') for g in ((A or {}).get(art) or {}).get('gruppen') or [])
    for k, n in N.items():
        t = k[1:].split('+') if k[:1] == '@' else []
        if von not in t:
            aus[k] = n
            continue
        neu = list(dict.fromkeys(nach if i == von else i for i in t))
        dazu.append((gruppe(neu) if len(neu) > 1 else nach, n))
    for k, n in dazu:
        if k not in aus or gilt and k == nach:
            aus[k] = n
    return aus


def schreiben(pfad: str, L: list[dict[str, Any]], namen: dict[str, str] | None = None) -> None:
    """ersetzt die Datei in einem Zug; ohne namen bleiben die gespeicherten; die vorige Fassung bleibt als Kopie liegen. Unbrauchbares wirft ValueError, dann bleibt alles, wie es war."""
    n = alles(pfad)[1] if namen is None else namen
    d = {'version': VERSION, 'kacheln': L, **({'namen': n} if n else {})}
    g = pruefen(d)
    if g:
        raise ValueError(g)
    ordner = os.path.dirname(pfad)
    os.makedirs(ordner, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix='.kacheln.', suffix='.tmp', dir=ordner)
    try:
        with os.fdopen(fd, 'w', encoding='ascii') as f:
            f.write(json.dumps(d, ensure_ascii=True, indent=1) + '\n')
        os.chmod(tmp, 0o644)   # lesbar wie die Nachbarn im Ordner
        if os.path.isfile(pfad):
            shutil.copyfile(pfad, os.path.join(ordner, VORHER))
        os.replace(tmp, pfad)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def kennung(L: list[dict[str, Any]]) -> str:
    """eine freie Kennung; sie bleibt, auch wenn die Kachel spaeter anders heisst, damit ihr Platz im Bild gilt"""
    da = {k['id'] for k in L}
    return next('eigen_%d' % n for n in range(1, MAX_KACHELN + 2) if 'eigen_%d' % n not in da)


def bauen(ein: dict[str, Any], kid: str) -> tuple[dict[str, Any] | None, dict[str, str]]:
    """die Antworten des Formulars -> (Kachel, {}) oder (None, {Feld: Fehler}). Rein."""
    name = ' '.join(str(ein.get('name') or '').split())
    werte = list(dict.fromkeys(e for e in ein.get('werte') or [] if isinstance(e, str)))
    k: dict[str, Any] = {'id': kid, 'name': name}
    for f in ('bild', 'bei', 'haupt', 'pegel', 'schalter'):
        if isinstance(ein.get(f), str) and ein[f] and not (f in ('bild', 'bei') and ein[f] == 'ohne'):
            k[f] = ein[f]
    k['werte'] = [e for e in werte if e not in (k.get('haupt'), k.get('pegel'))]
    if ein.get('melden') is False:
        k['still'] = True
    if not name:
        return None, {'name': 'kachel_name'}
    if len(name) > MAX_NAME:
        return None, {'name': 'kachel_lang'}
    if len(k['werte']) > MAX_WERTE:
        return None, {'werte': 'kachel_viele'}
    if not (k['werte'] or k.get('haupt') or k.get('pegel') or k.get('schalter')):
        return None, {'haupt': 'kachel_leer'}
    return (k, {}) if not pruefen({'version': VERSION, 'kacheln': [k]}) else (None, {'base': 'kachel_falsch'})
