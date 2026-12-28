# -*- coding: ascii -*-
"""basis/geraete_tabelle.py -- GERAETE_TABELLE_V9 FERNSTART_TOR_V1 (22.12.2026): schalten art fernstart (Haushaltsgeraet, das der Hersteller startet, z. B. Miele) ->
EIN Glied: der Start-Knopf (button/input_button.press, script.turn_on), kontakt und teil "start". Bis V8 war die Art hier unbekannt: kein Glied, app False,
damit weder Schalt-Test noch Einschalten noch Start. Ohne scharf laesst das Schreibtor ihn nie durch (ein Druck ist kein Rueckzug).

basis/geraete_tabelle.py -- GERAETE_TABELLE_V5 BETRIEBSART_V1 (20.12.2026, Paket 24): schalten art betriebsart -> EIN Glied (select_option bzw. set_operation_mode, Werte = Normal + Stufen, Ruhe = Normal). V4 GERAET_OHNE_HA_V1 (19.12.2026, YAML-Abbau): $fremd_aus erkennt das Profil-Geraet auch an
'geraet:<id>' in schutz.fremd_aus des anderen Geraets -- nur, wenn basis.anlage GERAET_OHNE_HA traegt und True ist (ANLAGE_V24; derselbe Schalter,
Rueckweg dort). Ohne den Schalter wie V3.
basis/geraete_tabelle.py -- GERAETE_TABELLE_V3 GERAET_V2_FASSUNG_V1 (15.12.2026, Paket 13 Strang D, BAU2B_V1 par. 2): ein Geraet der Fassung
GERAET_V2 (akku_bis_pct, netz_bis_ct, ziel einmal mit modus) gilt wie GERAET_V1; die Stellglieder bleiben dieselben (schalten). Schalter
GERAET_V2_ZULASSEN (Rueckweg: sed -i 's/^GERAET_V2_ZULASSEN = True/GERAET_V2_ZULASSEN = False/' basis/geraete_tabelle.py -> nur GERAET_V1 wie V2).
schalten.normal 'an' (NORMAL_AN_V1): normal_lesen gibt dafuer weiter None (kein Rueckzug ohne scharf am Schreibtor), bis das Schreibtor 'an' kennt.
basis/geraete_tabelle.py -- GERAETE_TABELLE_V1 (12./13.12.2026, Bau 1 Geraetekern, Strang D1; Vertrag ein/claude/GERAET_V1.md par. 0-2, 4, 5).

Die EINE Stelle, an der die App-Seite (start.py, basis/schreibtor.py, motor/motor.py, motor/waechter.py) die Geraete des Standorts liest: je Ding
mit Block 'geraet' (anlage.json dinge[]) ein Eintrag mit Stellweg, Steller, Umschalter-Regeln (ha_regel) und den Stellgliedern, die die App
schreiben darf. Nur lesend, nur Standardbibliothek, wirft nie aus tabelle() (Fehler stehen je Geraet im Feld grund bzw. in fehler).

Regeln (fail-closed: was nicht genau passt, gibt KEIN Stellglied):
  - Stellweg: geraet.stellweg (Katalog-Stellweg, z. B. heizkurve) oder ding_<id> (GERAET_V1 par. 1); id nur a-z, 0-9, _.
  - Steller: die App stellt nur, wenn anlage.json stellwege.<stellweg> woertlich 'ha_profil' traegt (keine Vorgabe des Katalogs fuehrt dorthin)
    UND -- mit anlage_mod -- basis.anlage.stellweg(<stellweg>) denselben Steller nennt (der Katalog muss ha_profil erlauben, GERAET_V1 par. 1).
  - Stellglieder (GERAET_V1 par. 2.1): schalten.art schalter -> je Kontakt switch.turn_on und switch.turn_off (Koerper nur entity_id; nur
    Domain switch); art zahl -> <domain>.set_value value fuer input_number/number, nur mit schalten.bereich [lo, hi] (endlich, lo < hi);
    art empfehlung -> keines. Ein Profil (Schrittfolge, WP, Bau 1b) gibt hier kein Stellglied (Grund genannt).
  - Vorlage: katalog.geraete_vorlagen.<vorlage> fuellt fehlende Felder (tiefes Mischen, das Geraet gewinnt, Listen werden ersetzt).
  - Nie zwei Schreiber: zwei Geraete an einem Stellweg oder dieselbe schreibende Entity an zwei Geraeten -> beide ohne Stellglied (Grund).
Kanal je Geraet: <heim>/treiber/<stellweg>/kanal.json (der Treiber basis/treiber_geraet.py schreibt ihn; GERAET_V1 par. 4) -- kanal_lesen()
folgt nie einem Verweis.

Aufruf: python3 -B geraete_tabelle.py --selbsttest | --mutanten | --zeige ANLAGE_DIR

GERAETE_TABELLE_V2 (13.12.2026, Bau 1b Strang G, Vertrag WP_GERAET.md par. 5; Rueckweg: Schalter PROFIL_GLIEDER unten auf False -- dann wie V1:
ein Profil gibt kein Glied): PROFIL_GLIEDER_V1 -- die Glieder eines Geraets mit Profil (schalten.profil, WP) sind die Entities aller Schritte des
Profils, aufgeloest ueber basis.anlage.profil(id) (ohne basis.anlage: kein Glied, Grund), je mit genau den Diensten und Werten der Schritte:
  - switch.turn_on nur an einem Kontakt des Geraets, switch.turn_off am Kontakt oder an einem Kontakt eines anderen Geraets, das eine ha_regel
    dieses Geraets in schutz.fremd_aus nennt ($fremd_aus, teil 'fremd_aus'; aus anlage.json nachgerechnet, nicht dem Profil geglaubt);
  - number|input_number.set_value (feld value) nur die Zahlen des Profils an dieser Entity (werte), select.select_option (feld option) nur seine
    Woerter, counter.increment (ohne Feld) nur an den Zaehlern des Profils (entity/entity_je_grund) und am Zaehler des Zweigs C
    (geraet.ziel.e.zaehler_heartbeat, teil 'zaehler', ZAEHLER_HEARTBEAT_V1; kein counter.* -> kein Glied);
  - persistent_notification.* gibt nie ein Glied (Meldungen gehen in den Kanal, WP_GERAET par. 8); jeder andere Dienst, eine Entity in fremder
    Domain, ein turn_on an einer fremden Entity, ein Wert, der keine endliche Zahl bzw. kein Text ist -> das Geraet bekommt KEIN Glied (Grund).
  - ruhe je Glied mit Wert = die Werte derselben Entity in den Folgen aus und halten.aus (der Normalwert eines Profil-Glieds, RUECKZUG_PROFIL_V1 im
    Schreibtor). entities = die eigenen Glieder (nie zwei Schreiber), fremd_aus = die abzuwerfenden Kontakte (eigenes Feld, erlaubte Ausnahme).
"""
import json
import math
import os
import re
import stat
import sys

try:
    from basis.geraet_satz import name_klar   # NAME_KLAR_V1
except ImportError:   # direkt aufgerufen
    from geraet_satz import name_klar

FASSUNG = 'GERAETE_TABELLE_V13'   # V13 (28.12.2026): SMART_TOR_V1 (Start-Knopf neben der Aktion mit Programm). V12 (Paket 53, 25.12.2026): GERAET_RUECKFALL_V1 (Laufzeit im Geraet). V11 (Paket 46, 24.12.2026): START_NIE_V1 (Programme, die niemand aus der Ferne startet). V10 (22.12.2026): STROMHEIZUNG_V1 (schalten.art thermostat) . V9 (22.12.2026, Paket 44): NAME_KLAR_V1, FERNSTART_TOR_V1 . V8: LEISTUNG_V1 . V7 (21.12.2026, Paket 29): WP_HA_V1 . V6 (20.12.2026): AKKU_HA_V1 . V5 (20.12.2026): BETRIEBSART_V1 . V4 (19.12.2026): GERAET_OHNE_HA_V1 . V3 (15.12.2026, Paket 13): GERAET_V2_FASSUNG_V1
GERAET_FASSUNG = 'GERAET_V1'
GERAET_V2_ZULASSEN = True   # GERAET_V2_FASSUNG_V1 (Paket 13). Rueckweg: sed -i 's/^GERAET_V2_ZULASSEN = True/GERAET_V2_ZULASSEN = False/' basis/geraete_tabelle.py
GERAET_FASSUNGEN = ('GERAET_V1', 'GERAET_V2')   # GERAET_V2_FASSUNG_V1: BAU2B_V1 par. 2 -- V1 gilt weiter
STELLER_APP = 'ha_profil'
DING_VOR = 'ding_'
SCHALTER_DOMAINS = ('switch',)                 # GERAETE_TABELLE_V1: Kontakte nur an Schaltern (GERAET_V1 par. 2.1, Bau 1)
ZAHL_DOMAINS = ('input_number', 'number')      # GERAETE_TABELLE_V1: Zahl nur an Zahl-Helfern bzw. Zahl-Entities
LEISTUNG = True   # LEISTUNG_V1 (V8, 21.12.2026): schalten.art leistung -- EIN Glied set_value, Bereich 0 bis hoechste Leistung, Normal 0. Rueckweg: sed -i 's/^LEISTUNG = True/LEISTUNG = False/' basis/geraete_tabelle.py (dann ohne Glied)
FERNSTART = True   # FERNSTART_TOR_V1 (V9): der Start-Knopf eines Haushaltsgeraets. Rueckweg: sed -i 's/^FERNSTART = True/FERNSTART = False/' basis/geraete_tabelle.py (dann ohne Glied)
START_AKTION = True   # START_AKTION_V1 (22.12.2026): Programm + Start in einem Befehl, dazu Wecken. Rueckweg: sed -i 's/^START_AKTION = True/START_AKTION = False/' basis/geraete_tabelle.py (dann ohne Glied)
START_NIE = {('miele', 'set_program'): (214, 215)}   # START_NIE_V1 (Zweitpruefer Paket 44): Maschinenpflege und Salz nachspuelen eines Geschirrspuelers (nur ihn startet die App mit Nummer) -- auch das Schreibtor laesst sie nie durch, selbst wenn sie in der Liste stehen
START_NIE_NAMEN = ('no_program', 'maintenance', 'rinse_salt')   # wie programm.py NIE
SMART_TOR = True   # SMART_TOR_V1 (28.12.2026): neben der Aktion mit Programm auch der Start-Knopf -- wartet das Geraet auf SmartStart, drueckt der Treiber zuerst ihn. Rueckweg: sed -i 's/^SMART_TOR = True/SMART_TOR = False/' basis/geraete_tabelle.py
START_AKTIONEN = {('miele', 'set_program'): ('device_id', 'program_id')}   # die einzigen Dienste ohne entity_id: Feld des Geraets, Feld der Nummer (wie treiber_geraet FS_AKTIONEN)
START_OHNE_NUMMER = {('home_connect', 'start_selected_program'): 'device_id'}   # START_WEGE_V1 (schalten.aktion): startet das am Geraet Gewaehlte (wie treiber_geraet FS_STARTAKTIONEN)
START_AUSWAHL = ('select', 'input_select')   # START_WEGE_V1: eine Auswahl, deren option das Geraet startet (Samsung run, LG start)
_HEX32 = re.compile(r'^[0-9a-f]{32}\Z')
KNOPF_DIENSTE = {'button': 'press', 'input_button': 'press', 'script': 'turn_on'}   # wie treiber_geraet FS_DIENSTE
ARTEN = ('schalter', 'zahl', 'empfehlung', 'betriebsart', 'akku', 'wp', 'leistung', 'fernstart', 'thermostat')   # BETRIEBSART_V1 (Paket 24): eine Auswahl-Entity, je Stufe eine Betriebsart; AKKU_HA_V1: Hausakku ueber Griffe
AKKU_GLIEDER = True   # AKKU_HA_V1 (V6). Rueckweg: sed -i 's/^AKKU_GLIEDER = True/AKKU_GLIEDER = False/' basis/geraete_tabelle.py -- ein Akku-Geraet ohne Glied
AKKU_DIENSTE = {'number': (('set_value', 'value'),), 'input_number': (('set_value', 'value'),), 'select': (('select_option', 'option'),),
                'input_select': (('select_option', 'option'),), 'switch': (('turn_on', None), ('turn_off', None)),
                'input_boolean': (('turn_on', None), ('turn_off', None)), 'button': (('press', None),), 'input_button': (('press', None),)}   # AKKU_HA_V1: gleich basis/akku_ha.py DOMAINS; KNOPF_V1 (22.12.2026): dazu der Knopf, der Zahlen uebernimmt
MODUS_DIENSTE = {'climate': ('set_hvac_mode', 'hvac_mode'), 'water_heater': ('set_operation_mode', 'operation_mode')}   # GRIFF_MODUS_V1: gleich basis/akku_ha.py MODUS_DIENST
AKKU_GRIFFE = ('halten', 'entladen_grenze', 'nicht_laden', 'laden_grenze', 'netzladen')   # AKKU_HA_V1: gleich basis/akku_ha.py GRIFFE
AKKU_BEREICH = [-1000000.0, 1000000.0]   # AKKU_HA_V1: Zahl-Glied ohne schalten.bereiche[entity] -- Grenzen der Entity prueft der Treiber (min/max), HA selbst
WP_GLIEDER = True   # WP_HA_V1 (V7): die Waermepumpe ueber Griffe (basis/wp_ha.py) -- Glieder wie am Akku (teil akku = Griff-Glied mit Grundwert in
# akku_basis.json), dazu climate/water_heater.set_temperature (feld temperature). Rueckweg: sed -i 's/^WP_GLIEDER = True/WP_GLIEDER = False/' basis/geraete_tabelle.py
WP_DIENSTE = dict(AKKU_DIENSTE, climate=(('set_temperature', 'temperature'),), water_heater=(('set_temperature', 'temperature'),))   # gleich basis/wp_ha.py DOMAINS
WP_GRIFFE = ('anheben', 'sperren', 'leistung')   # WP_HA_V1: gleich basis/wp_ha.py GRIFFE; WP_LEISTUNG_V1: leistung stellt eine Zahl mit $w
THERMOSTAT = True   # STROMHEIZUNG_V1 (V10): EIN Glied climate.set_temperature, Grundwert in akku_basis.json wie bei der Waermepumpe ueber Griffe. Rueckweg: sed -i 's/^THERMOSTAT = True/THERMOSTAT = False/' basis/geraete_tabelle.py (dann ohne Glied)
THERMOSTAT_BEREICH = [0.0, 40.0]
AKKU_NORMAL = 'akku_basis'   # AKKU_HA_V1: Rueckzug ohne scharf nur auf den Grundwert je Entity (<heim>/treiber/<sw>/akku_basis.json, Schreibtor AKKU_TOR_V1)
BA_DIENSTE = {'select': ('select_option', 'option'), 'input_select': ('select_option', 'option'), 'water_heater': ('set_operation_mode', 'operation_mode')}   # BETRIEBSART_V1: gleich basis/treiber_geraet.py
DATEI_MAX = 4 * 1024 * 1024
KANAL_MAX = 262144
_ID = re.compile(r'^[a-z0-9_]{1,60}\Z')
_EID = re.compile(r'^([a-z_]+)\.[a-z0-9_]{1,200}\Z')
_AUTO = re.compile(r'^automation\.[a-z0-9_]{1,200}\Z')
PROFIL_GLIEDER = True   # PROFIL_GLIEDER_V1 (V2). Rueckweg: sed -i 's/^PROFIL_GLIEDER = True/PROFIL_GLIEDER = False/' basis/geraete_tabelle.py
PROFIL_DIENSTE = {'switch.turn_on': None, 'switch.turn_off': None, 'number.set_value': 'value', 'input_number.set_value': 'value',
                  'select.select_option': 'option', 'counter.increment': None}   # PROFIL_GLIEDER_V1: Dienst -> Wertfeld; sonst kein Glied
PROFIL_MELDUNG = 'persistent_notification.'   # PROFIL_GLIEDER_V1: nie ein Glied


def _json_datei(pfad, grenze=DATEI_MAX):
    """-> (obj, None) | (None, Grund). Folgt keinem Verweis, nur regulaere Dateien."""
    try:
        fd = os.open(pfad, os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_NONBLOCK', 0))
    except FileNotFoundError:
        return None, 'fehlt'
    except OSError as x:
        return None, 'nicht lesbar (%s)' % type(x).__name__
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            return None, 'keine regulaere Datei'
        b = b''
        while len(b) <= grenze:
            s = os.read(fd, grenze + 1 - len(b))
            if not s:
                break
            b += s
    except OSError as x:
        return None, 'nicht lesbar (%s)' % type(x).__name__
    finally:
        os.close(fd)
    if len(b) > grenze:
        return None, 'zu gross'
    try:
        return json.loads(b.decode('utf-8')), None
    except (ValueError, UnicodeDecodeError):
        return None, 'kaputt'


def mischen(vorlage, geraet):
    """GERAET_V1 par. 2: tiefes Mischen -- Objekte rekursiv, das Geraet gewinnt, alles andere (auch Listen) ersetzt das Geraet."""
    if not isinstance(vorlage, dict) or not isinstance(geraet, dict):
        return geraet
    out = dict(vorlage)
    for k, v in geraet.items():
        out[k] = mischen(vorlage.get(k), v) if isinstance(v, dict) and isinstance(vorlage.get(k), dict) else v
    return out


def _zahl(v):
    return not isinstance(v, bool) and isinstance(v, (int, float)) and math.isfinite(float(v))


def _text_zahl(v):
    """AKKU_WERTE_V1: ein Text wie "0" oder "-5.5" -> float, sonst None"""
    try:
        x = float(v) if isinstance(v, str) else None
    except ValueError:
        return None
    return x if x is not None and math.isfinite(x) else None


def _profil_schritte(prof):
    """PROFIL_GLIEDER_V1: -> [(folge, Schritt)] aller Folgen (ein, aus, halten.ein, halten.aus) samt ohne_bestaetigung."""
    r = []
    H = prof.get('halten') if isinstance(prof.get('halten'), dict) else {}
    for n, L in (('ein', prof.get('ein')), ('aus', prof.get('aus')), ('halten.ein', H.get('ein')), ('halten.aus', H.get('aus'))):
        for x in (L if isinstance(L, list) else []):
            if isinstance(x, dict):
                r.append((n, x))
                r += [(n, u) for u in (x.get('ohne_bestaetigung') if isinstance(x.get('ohne_bestaetigung'), list) else []) if isinstance(u, dict)]
    return r


def _profil_glieder(s, prof, fremd, zaehler=()):
    """PROFIL_GLIEDER_V1 (V2): schalten s, das aufgeloeste Profil prof, fremd = die erlaubten Kontakte anderer Geraete ($fremd_aus) -> (glieder, grund).
    Fail-closed: was nicht genau passt, gibt dem Geraet kein Glied."""
    if s.get('art') != 'schalter':
        return [], 'Profil nur an schalten.art schalter'
    ks = s.get('kontakte')
    if not isinstance(ks, list) or not ks:
        return [], 'schalten.kontakte fehlt'
    kid = {}
    for k in ks:
        e = k.get('entity') if isinstance(k, dict) else None
        m = _EID.match(e) if isinstance(e, str) else None
        if not isinstance(k, dict) or not isinstance(k.get('id'), str) or not _ID.match(k['id']) or k['id'] in kid.values() or not m or m.group(1) not in SCHALTER_DOMAINS:
            return [], 'ein Kontakt ohne gueltige id oder nicht an %s' % '/'.join(SCHALTER_DOMAINS)
        kid[e] = k['id']
    if not isinstance(prof, dict):
        return [], 'Profil nicht aufgeloest'
    je, reihe = {}, []
    for folge, x in _profil_schritte(prof):
        d = x.get('dienst')
        if d is None:
            continue
        if not isinstance(d, str):
            return [], 'Profil: Dienst %r' % (d,)
        if d.startswith(PROFIL_MELDUNG):
            continue   # nie ein Glied (WP_GERAET par. 5/8)
        if d not in PROFIL_DIENSTE:
            return [], 'Profil: Dienst %s gibt kein Glied' % d[:60]
        dom, dn = d.split('.', 1)
        feld = PROFIL_DIENSTE[d]
        E = x.get('entity')
        E = list(E) if isinstance(E, list) else ([] if E is None else [E])
        if isinstance(x.get('entity_je_grund'), dict):
            E += list(x['entity_je_grund'].values())
        if not E:
            return [], 'Profil: %s ohne Entity' % d
        if feld is not None and 'wert' not in x:
            return [], 'Profil: %s ohne wert' % d
        if feld is None and 'wert' in x:
            return [], 'Profil: %s mit wert' % d
        w = x.get('wert')
        if feld == 'value' and not _zahl(w):
            return [], 'Profil: %s mit einem Wert, der keine endliche Zahl ist' % d
        if feld == 'option' and (not isinstance(w, str) or not w):
            return [], 'Profil: %s mit einem Wort, das kein Text ist' % d
        for e in E:
            m = _EID.match(e) if isinstance(e, str) else None
            if not m or m.group(1) != dom:
                return [], 'Profil: %s an %s -- Entity nicht in der Domain %s' % (d, str(e)[:80], dom)
            teil = 'kontakt' if e in kid else None
            if d == 'switch.turn_on' and teil is None:
                return [], 'Profil: switch.turn_on an %s -- kein Kontakt des Geraets' % e
            if d == 'switch.turn_off' and teil is None:
                if e not in fremd:
                    return [], 'Profil: switch.turn_off an %s -- weder Kontakt noch $fremd_aus' % e
                teil = 'fremd_aus'
            schl = (e, d)
            if schl not in je:
                je[schl] = {'domain': dom, 'dienst': dn, 'feld': feld, 'entity_id': e, 'bereich': None, 'kontakt': kid.get(e),
                            'werte': [] if feld else None, 'ruhe': [] if feld else None, 'teil': teil or 'profil'}
                reihe.append(schl)
            g = je[schl]
            if feld and w not in g['werte']:
                g['werte'].append(w)
            if feld and folge in ('aus', 'halten.aus') and w not in g['ruhe']:
                g['ruhe'].append(w)
    if not reihe:
        return [], 'Profil ohne schreibenden Schritt'
    for e in zaehler:   # ZAEHLER_HEARTBEAT_V1: der Zaehler des Zweigs C (geraet.ziel.e.zaehler_heartbeat) -- counter.increment, nur counter.*
        m = _EID.match(e) if isinstance(e, str) else None
        if not m or m.group(1) != 'counter':
            return [], 'ziel.e.zaehler_heartbeat ist kein counter.*'
        if (e, 'counter.increment') not in je:
            je[(e, 'counter.increment')] = {'domain': 'counter', 'dienst': 'increment', 'feld': None, 'entity_id': e, 'bereich': None, 'kontakt': None,
                                             'werte': None, 'ruhe': None, 'teil': 'zaehler'}
            reihe.append((e, 'counter.increment'))
    return [je[k] for k in reihe], None


def _glieder(g, prof=None, fremd=()):
    """GERAET_V1 par. 2.1 -> (glieder, grund oder None) aus dem gemischten Block (ohne Steller-Pruefung). V2: mit Profil die Glieder der Schritte
    (prof = basis.anlage.profil(id), fremd = die Kontakte, die $fremd_aus sein duerfen)."""
    s = g.get('schalten')
    if not isinstance(s, dict):
        return [], 'schalten fehlt'
    art = s.get('art')
    if art not in ARTEN:
        return [], 'schalten.art unbekannt'
    if s.get('profil') not in (None, ''):
        if not PROFIL_GLIEDER:
            return [], 'Profil %s: die Schrittfolge stellt die App nicht (PROFIL_GLIEDER aus)' % str(s.get('profil'))[:40]
        zi = g.get('ziel') if isinstance(g.get('ziel'), dict) else {}
        hb = (zi.get('e') or {}).get('zaehler_heartbeat') if zi.get('art') == 'speicher' and isinstance(zi.get('e'), dict) else None
        return _profil_glieder(s, prof, set(fremd), [hb] if hb is not None else [])
    if art == 'empfehlung':
        return [], None
    if art == 'fernstart':   # FERNSTART_TOR_V1
        if not FERNSTART:
            return [], 'Start-Knopf aus (FERNSTART)'
        ks = s.get('kontakte')
        k = ks[0] if isinstance(ks, list) and len(ks) == 1 and isinstance(ks[0], dict) else {}
        m = _EID.match(k['entity']) if isinstance(k.get('entity'), str) else None
        ak = s.get('aktion')
        o = k.get('option')
        wahl = bool(START_AKTION and m and m.group(1) in START_AUSWAHL and isinstance(o, str) and 0 < len(o) <= 60 and all(32 <= ord(c) != 127 for c in o))
        if k.get('id') != 'start' or not m or not (m.group(1) in KNOPF_DIENSTE or wahl or ak is not None):
            return [], 'schalten.kontakte: genau ein Start-Knopf (%s)' % '/'.join(sorted(KNOPF_DIENSTE))
        W = []
        if s.get('wecken') is not None:   # START_AKTION_V1: das schlafende Geraet einschalten, nie ausschalten
            we = s['wecken'].get('entity') if isinstance(s['wecken'], dict) else None
            mw = _EID.match(we) if isinstance(we, str) else None
            if not mw or mw.group(1) != 'switch':
                return [], 'schalten.wecken: kein Schalter'
            W = [{'domain': 'switch', 'dienst': 'turn_on', 'feld': None, 'entity_id': we, 'bereich': None, 'kontakt': None, 'teil': 'wecken'}]
        KN = [{'domain': m.group(1), 'dienst': KNOPF_DIENSTE[m.group(1)], 'feld': None, 'entity_id': k['entity'], 'bereich': None, 'kontakt': 'start', 'teil': 'start'}] if m.group(1) in KNOPF_DIENSTE else []
        if ak is not None:   # START_WEGE_V1: nur bekannte Dienste, genau dieses Geraet, nie zugleich ein Programm
            d = tuple(ak['dienst'].split('.', 1)) if isinstance(ak, dict) and isinstance(ak.get('dienst'), str) else None
            if not START_AKTION or d not in START_OHNE_NUMMER or s.get('programm') is not None or not isinstance(ak.get('geraet'), str) or not _HEX32.match(ak['geraet']):
                return [], 'schalten.aktion: unbekannt, ohne Geraete-Kennung oder neben einem Programm'
            return [{'domain': d[0], 'dienst': d[1], 'feld': None, 'entity_id': 'geraet:' + ak['geraet'], 'ziel_feld': START_OHNE_NUMMER[d], 'ziel': ak['geraet'], 'bereich': None,
                     'kontakt': 'start', 'teil': 'start'}] + W, None
        if s.get('programm') is not None:   # START_AKTION_V1: die Aktion des Herstellers setzt das Programm und startet -- sie ersetzt den Knopf, ausser das Geraet wartet auf SmartStart (SMART_TOR_V1); welchen der beiden, entscheidet der Treiber
            p = s['programm'] if isinstance(s['programm'], dict) else {}
            a = p.get('aktion') if isinstance(p.get('aktion'), dict) else {}
            d = tuple(a['dienst'].split('.', 1)) if isinstance(a.get('dienst'), str) else None
            N = p.get('nummern')
            if not START_AKTION or d not in START_AKTIONEN:
                return [], 'schalten.programm: Aktion unbekannt (%s)' % ', '.join('.'.join(x) for x in sorted(START_AKTIONEN))
            if not isinstance(a.get('geraet'), str) or not _HEX32.match(a['geraet']):
                return [], 'schalten.programm: Geraete-Kennung fehlt'
            if not isinstance(N, dict) or not N or any(isinstance(x, bool) or not isinstance(x, int) or not 0 < x <= 99999 for x in N.values()):
                return [], 'schalten.programm: keine Programmnummern'
            gut = sorted({x for n, x in N.items() if n not in START_NIE_NAMEN and x not in START_NIE.get(d, ())})   # START_NIE_V1
            if not gut:
                return [], 'schalten.programm: keine Programmnummern'
            zf, pf = START_AKTIONEN[d]
            if SMART_TOR:
                W = KN + W
            return [{'domain': d[0], 'dienst': d[1], 'feld': pf, 'entity_id': 'geraet:' + a['geraet'], 'ziel_feld': zf, 'ziel': a['geraet'], 'bereich': None, 'kontakt': 'start',
                     'werte': gut, 'ruhe': None, 'teil': 'start'}] + W, None
        if wahl:
            return [{'domain': m.group(1), 'dienst': 'select_option', 'feld': 'option', 'entity_id': k['entity'], 'bereich': None, 'kontakt': 'start', 'werte': [o], 'ruhe': None, 'teil': 'start'}] + W, None
        return KN + W, None
    if art == 'akku':   # AKKU_HA_V1: je Entity der Griffe ihre Dienste (Zahl set_value, Auswahl select_option, Schalter an/aus), teil 'akku'
        return _akku_glieder(s)
    if art == 'wp':   # WP_HA_V1 (V7): dieselben Griff-Glieder, Griffe anheben/sperren, Soll-Temperatur dazu
        if not WP_GLIEDER:
            return [], 'Waermepumpe ueber Griffe aus (WP_GLIEDER)'
        return _akku_glieder(s, WP_GRIFFE, WP_DIENSTE)
    if art == 'thermostat':   # STROMHEIZUNG_V1: nur die Soll-Temperatur, nie die Betriebsart
        e = s.get('entity')
        p = (g.get('waerme') or {}).get('plus_k') if isinstance(g.get('waerme'), dict) else None
        if not THERMOSTAT:
            return [], 'Thermostat aus (THERMOSTAT)'
        if not isinstance(e, str) or not _EID.match(e) or not e.startswith('climate.'):
            return [], 'schalten.entity ist kein Thermostat (climate)'
        if not _zahl(p) or p <= 0:
            return [], 'waerme.plus_k fehlt'
        return _akku_glieder({'griffe': {'anheben': [{'entity': e, 'plus': p}]}, 'bereiche': {e: THERMOSTAT_BEREICH}}, WP_GRIFFE, WP_DIENSTE)
    if art == 'betriebsart':   # BETRIEBSART_V1: EIN Glied -- Dienst der Domain, Werte = Normal + Stufen, Ruhe = Normal
        e = s.get('entity')
        m = _EID.match(e) if isinstance(e, str) else None
        if not m or m.group(1) not in BA_DIENSTE:
            return [], 'schalten.entity ist keine Auswahl (%s)' % '/'.join(sorted(BA_DIENSTE))
        n = s.get('normal'); S = s.get('stufen')
        if not isinstance(n, str) or not n:
            return [], 'schalten.normal (die Normal-Betriebsart) fehlt'
        if not isinstance(S, list) or not S or any(not isinstance(x, dict) or not isinstance(x.get('wert'), str) or not x['wert'] or x['wert'] == n for x in S):
            return [], 'schalten.stufen ohne Betriebsart je Stufe'
        dn, feld = BA_DIENSTE[m.group(1)]
        W = [n] + [x['wert'] for x in S]
        if len(set(W)) != len(W):
            return [], 'schalten.stufen: eine Betriebsart doppelt'
        return [{'domain': m.group(1), 'dienst': dn, 'feld': feld, 'entity_id': e, 'bereich': None, 'kontakt': None,
                 'werte': W, 'ruhe': [n], 'teil': 'betriebsart'}], None
    if art == 'leistung':   # LEISTUNG_V1 (V8): die Leistung als Zahl in der Einheit der Entity; ohne Angabe der Einheit der weiteste Bereich (HA und Treiber pruefen genauer)
        e = s.get('entity')
        m = _EID.match(e) if isinstance(e, str) else None
        le = g.get('leistung') if isinstance(g.get('leistung'), dict) else {}
        w = le.get('w')
        if not LEISTUNG:
            return [], 'Leistungssteller aus (LEISTUNG)'
        if not m or m.group(1) not in ZAHL_DOMAINS:
            return [], 'schalten.entity ist keine Zahl (%s)' % '/'.join(ZAHL_DOMAINS)
        if not _zahl(w) or w <= 0:
            return [], 'leistung.w (die hoechste Leistung) fehlt'
        if s.get('einheit') not in (None, 'W', 'kW', '%'):
            return [], 'schalten.einheit unbekannt (W, kW, %)'
        oben = {'W': float(w), 'kW': float(w) / 1000.0, '%': 100.0}.get(s.get('einheit'), max(float(w), 100.0))
        return [{'domain': m.group(1), 'dienst': 'set_value', 'feld': 'value', 'entity_id': e, 'bereich': [0.0, oben], 'kontakt': None}], None
    if art == 'schalter':
        ks = s.get('kontakte')
        if not isinstance(ks, list) or not ks:
            return [], 'schalten.kontakte fehlt'
        out, ids = [], set()
        for k in ks:
            if not isinstance(k, dict) or not isinstance(k.get('id'), str) or not _ID.match(k['id']) or k['id'] in ids:
                return [], 'ein Kontakt ohne gueltige, eindeutige id'
            ids.add(k['id'])
            e = k.get('entity')
            m = _EID.match(e) if isinstance(e, str) else None
            if not m or m.group(1) not in SCHALTER_DOMAINS:
                return [], 'Kontakt %s: Entity ist kein Schalter (%s)' % (k['id'], '/'.join(SCHALTER_DOMAINS))
            for dienst in ('turn_on', 'turn_off'):
                out.append({'domain': m.group(1), 'dienst': dienst, 'feld': None, 'entity_id': e, 'bereich': None, 'kontakt': k['id']})
        return out, None
    e = s.get('entity')
    m = _EID.match(e) if isinstance(e, str) else None
    if not m or m.group(1) not in ZAHL_DOMAINS:
        return [], 'schalten.entity ist keine Zahl (%s)' % '/'.join(ZAHL_DOMAINS)
    b = s.get('bereich')
    if not (isinstance(b, list) and len(b) == 2 and _zahl(b[0]) and _zahl(b[1]) and float(b[0]) < float(b[1])):
        return [], 'schalten.bereich [min, max] fehlt oder ist kaputt -- ohne Bereich kein Stellglied'
    return [{'domain': m.group(1), 'dienst': 'set_value', 'feld': 'value', 'entity_id': e, 'bereich': [float(b[0]), float(b[1])], 'kontakt': None}], None


def _akku_glieder(s, griffe_=None, dienste_=None):
    """AKKU_HA_V1: schalten.griffe {griff: [{entity, wert, ...}]} -> (glieder, Grund). Jede Entity einmal, in der Reihenfolge der Griffe.
    Zahl: bereich aus schalten.bereiche[entity] ([min, max]) oder AKKU_BEREICH. Die Pruefung der Werte (Einheit, min/max, Option) macht der Treiber."""
    if not AKKU_GLIEDER:
        return [], 'Hausakku ueber Griffe aus (AKKU_GLIEDER)'
    AG, AD = griffe_ or AKKU_GRIFFE, dienste_ or AKKU_DIENSTE   # WP_HA_V1: die Griffe und Dienste der Waermepumpe
    G = s.get('griffe')
    if not isinstance(G, dict) or not G:
        return [], 'schalten.griffe fehlt'
    BE = s.get('bereiche') if isinstance(s.get('bereiche'), dict) else {}
    out, ids, fest, frei, lauf = [], [], {}, set(), set()
    for n, L in G.items():
        if n not in AG or not isinstance(L, list) or not L:
            return [], 'schalten.griffe: Griff %s unbekannt oder leer' % str(n)[:40]
        for z in L:
            e = z.get('entity') if isinstance(z, dict) else None
            m = _EID.match(e) if isinstance(e, str) else None
            if not m or m.group(1) not in AD:
                return [], 'Griff %s: Entity nicht stellbar (%s)' % (n, '/'.join(sorted(AD)))
            if m.group(1) in MODUS_DIENSTE and isinstance(z.get('wert'), str) and _text_zahl(z['wert']) is None:   # GRIFF_MODUS_V1: ein Text dort ist die Betriebsart -- eigenes Glied
                e = e + '@modus'
            if e not in ids:
                ids.append(e)
            if z.get('ablauf') is True:   # GERAET_RUECKFALL_V1: die Laufzeit im Geraet, die der Treiber alle paar Minuten erneuert
                lauf.add(e)
            w_ = z.get('wert')   # AKKU_WERTE_V1 (Zweitpruefer 3): je Entity die festen Werte der Griffe und ob ein Griff sie mit $w (Leistung) stellt
            if w_ == '$w' or 'plus' in z:   # WP_HA_V1: plus (Grundwert + K) ist wie $w eine freie Zahl im Bereich
                frei.add(e)
            elif (isinstance(w_, (int, float)) and not isinstance(w_, bool)) or (m.group(1) in ('number', 'input_number', 'climate', 'water_heater') and _text_zahl(w_) is not None):
                fest.setdefault(e, []).append(float(w_))   # AKKU_WERTE_V1: an einer Zahl-Entity auch ein Text wie "0" als Zahl (wie akku_ha.griffe)
            elif isinstance(w_, str):
                fest.setdefault(e, []).append(w_)
    for k in ids:
        e, d = k.split('@', 1)[0], k.split('.', 1)[0]
        b = None
        if k != e:   # GRIFF_MODUS_V1
            out.append({'domain': d, 'dienst': MODUS_DIENSTE[d][0], 'feld': MODUS_DIENSTE[d][1], 'entity_id': e, 'bereich': None, 'kontakt': None, 'werte': None, 'ruhe': None, 'teil': 'akku',
                        'akku_werte': list(dict.fromkeys(fest.get(k, []))), 'akku_frei': False})
            continue
        if AD[d][0][1] in ('value', 'temperature'):
            b = BE.get(e, AKKU_BEREICH)
            if not isinstance(b, list) or len(b) != 2 or not all(_zahl(x) for x in b) or float(b[0]) >= float(b[1]):
                return [], 'schalten.bereiche[%s] [min, max] ist kaputt' % e
            b = [float(b[0]), float(b[1])]
        for dn, feld in AD[d]:
            out.append(dict({'domain': d, 'dienst': dn, 'feld': feld, 'entity_id': e, 'bereich': b, 'kontakt': None, 'werte': None, 'ruhe': None, 'teil': 'akku',
                             'akku_werte': list(dict.fromkeys(fest.get(e, []))), 'akku_frei': e in frei}, **({'ablauf': True} if e in lauf else {})))   # AKKU_WERTE_V1
    return out, None


def _bloecke(roh, VL, anlage_mod):
    """PROFIL_GLIEDER_V1: -> {id: Block} der Dinge mit geraet (basis.anlage.geraet, sonst die Vorlage des Katalogs gemischt). Wirft nie."""
    B = {}
    for x in roh:
        i = x.get('id') if isinstance(x, dict) else None
        if not isinstance(i, str) or not _ID.match(i) or not isinstance(x.get('geraet'), dict):
            continue
        G = None
        if anlage_mod is not None and hasattr(anlage_mod, 'geraet'):
            try:
                G = anlage_mod.geraet(i)
            except Exception:   # noqa: BLE001
                G = None
        if not isinstance(G, dict):
            v = VL.get(x['geraet'].get('vorlage'))
            v = v.get('vorschlag') if isinstance(v, dict) and isinstance(v.get('vorschlag'), dict) else v
            G = mischen(v if isinstance(v, dict) else {}, x['geraet'])
        B[i] = G
    return B


def _fremd_kontakte(BL, i, hr):
    """PROFIL_GLIEDER_V1: die Kontakte der anderen Geraete, die eine ha_regel von i in schutz.fremd_aus nennen (GERAET_V1 par. 1; = $fremd_aus)."""
    hr = {a for a in (hr or []) if isinstance(a, str)}
    r = set()
    for n, G in BL.items():
        su = G.get('schutz') if n != i and isinstance(G.get('schutz'), dict) else {}
        fa = su.get('fremd_aus') if isinstance(su.get('fremd_aus'), list) else []
        if hr & {a for a in fa if isinstance(a, str)}:
            for k in ((G.get('schalten') or {}).get('kontakte') or []) if isinstance(G.get('schalten'), dict) else []:
                if isinstance(k, dict) and isinstance(k.get('entity'), str) and _EID.match(k['entity']):
                    r.add(k['entity'])
    return r


def _steller_anlage(anlage_mod, sw):
    """-> (steller, Grund oder None) ueber basis.anlage.stellweg (wirft nie)."""
    try:
        st = anlage_mod.stellweg(sw).get('steller')
        return (st if isinstance(st, str) else None), None
    except Exception as x:   # noqa: BLE001 -- fail-closed
        return None, 'Standort: stellweg(%s) nicht lesbar (%s: %s)' % (sw, type(x).__name__, str(x)[:100])


def tabelle(anlage_dir, anlage_mod=None):
    """-> {'fassung', 'geraete': [Eintrag], 'fehler': [Text]}. Eintrag: {id, name, stellweg, steller, nicht_scharf, ha_regel, ha_regel_ids, art,
    glieder, entities, grund, app}; app = die App darf dieses Geraet stellen (Steller ha_profil, kein Grund). Ohne Geraete: geraete []. Wirft nie."""
    T = {'fassung': FASSUNG, 'geraete': [], 'fehler': []}
    try:
        d, g_ = _json_datei(os.path.join(anlage_dir, 'anlage.json'))
        if d is None:
            T['fehler'].append('anlage.json %s' % g_)
            return T
        if not isinstance(d, dict):
            T['fehler'].append('anlage.json ist kein Objekt')
            return T
        D = d.get('dinge') if isinstance(d.get('dinge'), list) else []
        roh = [x for x in D if isinstance(x, dict) and 'geraet' in x]
        if not roh:
            return T
        k, gk = _json_datei(os.path.join(anlage_dir, 'katalog.json'))
        VL = (k.get('geraete_vorlagen') if isinstance(k, dict) else None) or {}
        VL = VL if isinstance(VL, dict) else {}
        SW = d.get('stellwege') if isinstance(d.get('stellwege'), dict) else {}
        NS = d.get('nicht_scharf') if isinstance(d.get('nicht_scharf'), dict) else {}
        BL = _bloecke(roh, VL, anlage_mod)   # PROFIL_GLIEDER_V1: je id der Block (fuer $fremd_aus)
        for x in roh:
            e = {'id': None, 'name': None, 'stellweg': None, 'steller': None, 'nicht_scharf': None, 'ha_regel': [], 'ha_regel_ids': [], 'art': None,
                 'glieder': [], 'entities': [], 'grund': None, 'app': False, 'normal': None, 'fremd_aus': [], 'profil': None}
            T['geraete'].append(e)
            i = x.get('id')
            if not isinstance(i, str) or not _ID.match(i):
                e['grund'] = 'Ding ohne gueltige id (a-z, 0-9, _)'
                continue
            e['id'] = i
            G = x.get('geraet')
            if not isinstance(G, dict):
                e['grund'] = 'geraet ist kein Objekt'
                continue
            vl = G.get('vorlage')
            if vl is not None and not isinstance(VL.get(vl), dict) and k is not None:
                e['grund'] = 'Vorlage %s nicht im Katalog' % str(vl)[:40]
            G = mischen(VL.get(vl) if isinstance(VL.get(vl), dict) else {}, G)
            if anlage_mod is not None and hasattr(anlage_mod, 'geraet'):   # GERAETE_QUELLE_V1: der Block aus basis.anlage.geraet (ANLAGE_V21) --
                try:                                                       # dieselbe Wahrheit wie der Treiber; ein Befund dort sperrt das Geraet
                    GA = anlage_mod.geraet(i)
                    if isinstance(GA, dict):
                        G = GA
                except Exception as x_:   # noqa: BLE001 -- fail-closed
                    e['grund'] = e['grund'] or 'Standort: Geraet %s: %s' % (i, str(x_)[:120])
            e['name'] = name_klar(G.get('name') or i)[:80]
            sw = G.get('stellweg')
            sw = DING_VOR + i if sw in (None, '') else sw
            if not isinstance(sw, str) or not _ID.match(sw) or (sw.startswith(DING_VOR) and sw != DING_VOR + i):
                e['grund'] = e['grund'] or 'stellweg ungueltig'
                continue
            e['stellweg'] = sw
            if G.get('fassung') not in (GERAET_FASSUNGEN if GERAET_V2_ZULASSEN else (GERAET_FASSUNG,)):   # GERAET_V2_FASSUNG_V1
                e['grund'] = e['grund'] or 'Fassung nicht %s' % ' oder '.join(GERAET_FASSUNGEN if GERAET_V2_ZULASSEN else (GERAET_FASSUNG,))
            hr = G.get('ha_regel', [])
            if not isinstance(hr, list) or not all(isinstance(a, str) and _AUTO.match(a) for a in hr):
                e['grund'] = e['grund'] or 'ha_regel ist keine Liste von automation.*'
                hr = []
            e['ha_regel'] = list(hr)
            hi = G.get('ha_regel_ids', [])
            e['ha_regel_ids'] = [str(a)[:80] for a in hi] if isinstance(hi, list) else []
            s_ = G.get('schalten')
            e['art'] = s_.get('art') if isinstance(s_, dict) and s_.get('art') in ARTEN else None
            e['normal'] = normal_lesen(s_)   # RUECKZUG_V1: der Normalwert (Schreibtor: Rueckzug ohne scharf nur dorthin)
            prof, pg = None, None
            if isinstance(s_, dict) and s_.get('profil') not in (None, '') and PROFIL_GLIEDER:   # PROFIL_GLIEDER_V1: das aufgeloeste Profil
                e['profil'] = str(s_.get('profil'))[:60]
                if anlage_mod is None or not hasattr(anlage_mod, 'profil'):
                    pg = 'Profil %s: ohne basis.anlage nicht aufloesbar -- kein Glied' % e['profil']
                else:
                    try:
                        prof = anlage_mod.profil(i)
                    except Exception as x_:   # noqa: BLE001 -- fail-closed
                        pg = 'Profil %s: %s' % (e['profil'], str(x_)[:120])
            kenn = list(hr) + (['geraet:' + i] if getattr(anlage_mod, 'GERAET_OHNE_HA', False) is True else [])   # GERAET_OHNE_HA_V1 (V4)
            gl, gg = _glieder(G, prof, _fremd_kontakte(BL, i, kenn)) if pg is None else ([], pg)
            e['entities'] = sorted({z['entity_id'] for z in gl if z.get('teil') != 'fremd_aus' and not z.get('ziel_feld')})
            e['fremd_aus'] = sorted({z['entity_id'] for z in gl if z.get('teil') == 'fremd_aus'})
            raw = SW.get(sw)
            e['steller'] = raw if isinstance(raw, str) else None
            if anlage_mod is not None:
                st_a, ga = _steller_anlage(anlage_mod, sw)
                e['steller'] = st_a if st_a is not None else e['steller']
                if raw == STELLER_APP and st_a != STELLER_APP:
                    e['grund'] = e['grund'] or ga or 'Standort nennt den Steller %s, basis.anlage %s' % (raw, st_a)
            if sw in NS:
                e['nicht_scharf'] = str(NS.get(sw))[:160] or 'nicht scharf'
            if raw != STELLER_APP:
                continue   # die App stellt nicht: keine Stellglieder
            if gg:
                e['grund'] = e['grund'] or gg
            if e['grund'] is None:
                e['glieder'] = gl
        # GERAETE_TABELLE_V1: nie zwei Schreiber -- ein Stellweg je Geraet, eine schreibende Entity je Geraet
        je_sw, je_e = {}, {}
        for e in T['geraete']:
            if e['stellweg']:
                je_sw.setdefault(e['stellweg'], []).append(e)
            for x_ in e['entities'] + [z['entity_id'] for z in e['glieder'] if z.get('ziel_feld')]:   # START_AKTION_V1: auch das Geraet der Aktion nur einmal
                je_e.setdefault(x_, []).append(e)
        for sw, L in sorted(je_sw.items()):
            if len(L) > 1:
                for e in L:
                    e['grund'], e['glieder'] = 'zwei Geraete am Stellweg %s -- nie zwei Schreiber' % sw, []
        for x_, L in sorted(je_e.items()):
            if len({id(e) for e in L}) > 1:
                for e in L:
                    e['grund'], e['glieder'] = 'Entity %s an %d Geraeten -- nie zwei Schreiber' % (x_, len(L)), []
        for e in T['geraete']:
            e['app'] = e['steller'] == STELLER_APP and e['grund'] is None and e['stellweg'] is not None and (
                SW.get(e['stellweg']) == STELLER_APP)
            if not e['app']:
                e['glieder'] = []
    except Exception as x:   # noqa: BLE001 -- wirft nie: dann ohne Stellglieder
        T['fehler'].append('Tabelle nicht lesbar (%s: %s)' % (type(x).__name__, str(x)[:120]))
        for e in T['geraete']:
            e['app'], e['glieder'] = False, []
    return T


NORMAL_AN_TOR = True   # NORMAL_AN_TOR_V1 (Strang B, BAU2B NORMAL_AN_V1): schalten.normal 'an' -> 'an'. Rueckweg: sed -i 's/^NORMAL_AN_TOR = True/NORMAL_AN_TOR = False/' basis/geraete_tabelle.py


def normal_lesen(s_):
    """RUECKZUG_V1: schalten.normal -> 'aus' (schalter) | 'basis' (zahl) | endliche Zahl (zahl) | None (unbekannt: kein Rueckzug ohne scharf)."""
    if not isinstance(s_, dict):
        return None
    n = s_.get('normal')
    if s_.get('art') == 'schalter':
        return 'aus' if n in (None, 'aus') else ('an' if n == 'an' and NORMAL_AN_TOR else None)   # NORMAL_AN_TOR_V1 (Strang B): Rueckzug auf 'an' (Schreibtor RUECKZUG_AN_V1)
    if s_.get('art') in ('akku', 'wp', 'thermostat'):   # AKKU_HA_V1, WP_HA_V1, STROMHEIZUNG_V1: der Grundwert je Entity aus der Ablage des Treibers
        return AKKU_NORMAL
    if s_.get('art') == 'leistung':   # LEISTUNG_V1 (V8): Normal ist immer Leistung 0
        return 0.0 if n in (None, 'aus') else None
    if s_.get('art') == 'betriebsart':   # BETRIEBSART_V1: der Name der Normal-Betriebsart
        return n if isinstance(n, str) and n else None
    if s_.get('art') == 'zahl':
        if n == 'basis':
            return 'basis'
        if isinstance(n, (int, float)) and not isinstance(n, bool) and math.isfinite(float(n)):
            return float(n)
    return None


def stellwege(tab, nur_app=False):
    """-> die Stellwege der Geraete (sortiert); nur_app: nur die, die die App stellen darf."""
    return sorted({e['stellweg'] for e in (tab or {}).get('geraete') or [] if e.get('stellweg') and (e.get('app') or not nur_app)})


def kanal_lesen(heim, sw):
    """-> (Kanal dict, None) | (None, Grund) -- <heim>/treiber/<sw>/kanal.json; nie einem Verweis folgend (auch nicht im Ordner)."""
    if not isinstance(sw, str) or not _ID.match(sw):
        return None, 'Stellweg ungueltig'
    try:
        for teil in (os.path.join(heim, 'treiber'), os.path.join(heim, 'treiber', sw)):
            if not stat.S_ISDIR(os.lstat(teil).st_mode):
                return None, 'Ordner %s ist kein Ordner' % os.path.basename(teil)
    except FileNotFoundError:
        return None, 'fehlt'
    except OSError as x:
        return None, 'nicht lesbar (%s)' % type(x).__name__
    k, g = _json_datei(os.path.join(heim, 'treiber', sw, 'kanal.json'), KANAL_MAX)
    if k is None:
        return None, g
    if not isinstance(k, dict):
        return None, 'kein Objekt'
    return k, None


# ------------------------------------------------------------------ Selbsttest
def _schreibe(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='ascii') as f:
        json.dump(d, f)


class _Anlage(object):
    """Attrappe von basis.anlage: stellweg(name) -> {'steller'} aus einer Tabelle (KeyError fuer unbekannt)."""
    def __init__(self, st, wirf=None):
        self.st, self.wirf = st, wirf

    def stellweg(self, n):
        if self.wirf:
            raise self.wirf
        if n not in self.st:
            raise KeyError(n)
        return {'steller': self.st[n]}


def _geraete_fall():
    lu = {'fassung': 'GERAET_V1', 'vorlage': 'luefter_abwaerme', 'name': 'Luefter', 'stellweg': None, 'ha_regel': ['automation.test_luefter_automat'],
          'schalten': {'art': 'schalter', 'kontakte': [{'id': 'luefter', 'entity': 'switch.test_luefter', 'ziel': None}], 'normal': 'aus', 'profil': None}}
    bad = {'fassung': 'GERAET_V1', 'name': 'Bad', 'ha_regel': ['automation.test_bad_hk'],
           'schalten': {'art': 'schalter', 'kontakte': [{'id': 'oben', 'entity': 'switch.test_bad_oben'}, {'id': 'unten', 'entity': 'switch.test_bad_unten'}],
                        'normal': 'aus', 'profil': None}}
    hk = {'fassung': 'GERAET_V1', 'name': 'Heizkurve', 'stellweg': 'heizkurve', 'ha_regel': ['automation.test_urlaub_haus_absenken'],
          'schalten': {'art': 'zahl', 'entity': 'input_number.test_hk_wunsch', 'bereich': [-100, 100], 'normal': 'basis', 'profil': None}}
    wp = {'fassung': 'GERAET_V1', 'name': 'WP', 'stellweg': 'sg_ready', 'ha_regel': ['automation.test_wp'],
          'schalten': {'art': 'schalter', 'kontakte': [{'id': 'sg4', 'entity': 'switch.test_sg4'}], 'normal': 'aus', 'profil': 'stiebel_wpm_sg4'}}
    d = {'standort': 'Test', 'dinge': [{'id': 'netz', 'art': 'netz'}, {'id': 'luefter', 'geraet': lu}, {'id': 'bad_hk', 'geraet': bad},
                                       {'id': 'haus', 'geraet': hk}, {'id': 'waermepumpe', 'geraet': wp}],
         'stellwege': {'ding_luefter': 'ha_profil', 'ding_bad_hk': 'ha_profil', 'heizkurve': 'ha_profil', 'sg_ready': 'eigen'},
         'nicht_scharf': {'ding_bad_hk': 'Test steht aus'}}
    k = {'geraete_vorlagen': {'luefter_abwaerme': {'rang': 40, 'schalten': {'normal': 'aus', 'art': 'zahl'}}}}
    return d, k


def _profil_fall():
    """PROFIL_GLIEDER_V1: ein aufgeloestes Profil in der Form von basis.anlage.profil() (wie stiebel_wpm_sg4 am Referenzstandort, Namen erfunden)"""
    m = {'dienst': 'persistent_notification.create', 'entity': None, 'wert': {'title': 't', 'message': 'm'}, 'bei_fehler': 'weiter'}
    return {'text': 'Probe', 'ein': [
        {'dienst': 'switch.turn_off', 'entity': ['switch.test_bad_oben', 'switch.test_bad_unten'], 'bei_fehler': 'abbrechen'},
        {'dienst': 'switch.turn_on', 'entity': 'switch.test_sg4', 'bestaetige': {'entity': 'sensor.test_sg', 'wert': '4', 'frist_s': 120},
         'ohne_bestaetigung': [m, {'dienst': 'switch.turn_off', 'entity': 'switch.test_sg4', 'bei_fehler': 'abbrechen'}], 'bei_fehler': 'abbrechen', 'warte_s': 5},
        {'dienst': 'number.set_value', 'entity': 'number.test_wpm_steigung', 'wert': 3, 'bei_fehler': 'weiter'},
        {'dienst': 'number.set_value', 'entity': 'number.test_wpm_komfort', 'wert': 30, 'bei_fehler': 'weiter'}],
        'aus': [{'dienst': 'switch.turn_off', 'entity': 'switch.test_sg4', 'bei_fehler': 'abbrechen'},
                {'dienst': 'counter.increment', 'entity': None, 'entity_je_grund': {'hart': 'counter.test_wp_hart', 'weich': 'counter.test_wp_weich', 'satt': 'counter.test_wp_weich'}},
                {'dienst': None, 'entity': None, 'bestaetige': {'entity': 'sensor.test_sg', 'wert': '1', 'frist_s': 120}, 'ohne_bestaetigung': [m]},
                {'dienst': 'number.set_value', 'entity': 'number.test_wpm_steigung', 'wert': 1},
                {'dienst': 'number.set_value', 'entity': 'number.test_wpm_komfort', 'wert': 5},
                {'dienst': 'select.select_option', 'entity': 'select.test_wpm_betriebsart', 'wert': 'program'}],
        'halten': {'ein': [{'dienst': 'switch.turn_on', 'entity': 'switch.test_sg4'}, m, {'dienst': 'number.set_value', 'entity': 'number.test_wpm_steigung', 'wert': 3}],
                   'aus': [{'dienst': 'switch.turn_off', 'entity': 'switch.test_sg4'}, m, {'dienst': 'number.set_value', 'entity': 'number.test_wpm_steigung', 'wert': 1},
                           {'dienst': 'select.select_option', 'entity': 'select.test_wpm_betriebsart', 'wert': 'program'}]}}


def selbsttest():
    import copy
    import shutil
    import tempfile
    ok = [0, 0]

    def ck(t, b):
        ok[0 if b else 1] += 1
        print('  %s %s' % ('ok  ' if b else 'FEHL', t))
    td = tempfile.mkdtemp(prefix='geraete_tabelle_')
    try:
        d0, k0 = _geraete_fall()

        def lauf(d, k=k0, A=None):
            _schreibe(os.path.join(td, 'a', 'anlage.json'), d)
            _schreibe(os.path.join(td, 'a', 'katalog.json'), k)
            return tabelle(os.path.join(td, 'a'), A)

        def ge(T, i):
            return next((e for e in T['geraete'] if e['id'] == i), None)
        A0 = _Anlage({'ding_luefter': 'ha_profil', 'ding_bad_hk': 'ha_profil', 'heizkurve': 'ha_profil', 'sg_ready': 'eigen'})
        T = lauf(d0, A=A0)
        ck('vier Geraete, ohne fehler', len(T['geraete']) == 4 and not T['fehler'])
        L = ge(T, 'luefter')
        ck('Luefter: ding_luefter, ha_profil, app, zwei Glieder (turn_on/turn_off, Koerper ohne Wert)',
           L['stellweg'] == 'ding_luefter' and L['steller'] == 'ha_profil' and L['app'] and [(g['dienst'], g['feld']) for g in L['glieder']]
           == [('turn_on', None), ('turn_off', None)] and L['glieder'][0]['entity_id'] == 'switch.test_luefter')
        ck('Vorlage fuellt, das Geraet gewinnt (art schalter bleibt, rang aus der Vorlage zaehlt nicht fuer Glieder)', L['art'] == 'schalter')
        B = ge(T, 'bad_hk')
        ck('Bad: vier Glieder, nicht_scharf mit Grund (die Tabelle sperrt nicht, das tut die App)', len(B['glieder']) == 4 and B['nicht_scharf'] == 'Test steht aus' and B['app'])
        H = ge(T, 'haus')
        ck('Heizkurve: Katalog-Stellweg heizkurve, set_value value mit Bereich -100..100', H['stellweg'] == 'heizkurve' and H['glieder'] ==
           [{'domain': 'input_number', 'dienst': 'set_value', 'feld': 'value', 'entity_id': 'input_number.test_hk_wunsch', 'bereich': [-100.0, 100.0], 'kontakt': None}])
        W = ge(T, 'waermepumpe')
        ck('WP: Steller eigen -> nicht app, keine Glieder, kein Grund', not W['app'] and W['glieder'] == [] and W['steller'] == 'eigen' and W['grund'] is None)
        ck('stellwege(nur_app)', stellwege(T, True) == ['ding_bad_hk', 'ding_luefter', 'heizkurve'] and 'sg_ready' in stellwege(T))
        # ohne Geraete: leer
        T2 = lauf({'standort': 'x', 'dinge': [{'id': 'netz'}]})
        ck('ohne Geraete: geraete [] und keine fehler', T2 == {'fassung': FASSUNG, 'geraete': [], 'fehler': []})
        # Steller nur woertlich ha_profil im Standort
        d = copy.deepcopy(d0)
        d['stellwege'].pop('ding_luefter')
        T3 = lauf(d, A=_Anlage({'ding_luefter': 'ha_profil', 'ding_bad_hk': 'ha_profil', 'heizkurve': 'ha_profil', 'sg_ready': 'eigen'}))
        ck('ohne Eintrag stellwege: die App stellt nie (auch wenn basis.anlage ha_profil sagte)', not ge(T3, 'luefter')['app'] and ge(T3, 'luefter')['glieder'] == [])
        T4 = lauf(d0, A=_Anlage({'ding_luefter': 'niemand', 'ding_bad_hk': 'ha_profil', 'heizkurve': 'ha_profil', 'sg_ready': 'eigen'}))
        ck('basis.anlage widerspricht (Katalog erlaubt ha_profil nicht): kein Glied, Grund', not ge(T4, 'luefter')['app'] and 'basis.anlage' in ge(T4, 'luefter')['grund'])
        class _AnlageG(_Anlage):
            def geraet(self, i):
                if i == 'luefter':
                    raise ValueError('Pflichtfelder fehlen')
                if i == 'haus':   # der Block aus basis.anlage gilt (hier: anderer Bereich)
                    return mischen(d0['dinge'][3]['geraet'], {'schalten': {'bereich': [-50, 50]}})
                return None
        T5g = lauf(d0, A=_AnlageG(A0.st))
        ck('basis.anlage.geraet: Befund am Luefter -> nur er ohne Glied; der Block aus basis.anlage gilt (Heizkurve -50..50)',
           not ge(T5g, 'luefter')['app'] and 'Pflichtfelder' in ge(T5g, 'luefter')['grund'] and ge(T5g, 'bad_hk')['app']
           and ge(T5g, 'haus')['glieder'][0]['bereich'] == [-50.0, 50.0])
        T5 = lauf(d0, A=_Anlage({}, wirf=ValueError('kaputt')))
        ck('basis.anlage wirft: kein Geraet stellbar', not any(e['app'] for e in T5['geraete']))
        # Domains
        d = copy.deepcopy(d0)
        d['dinge'][1]['geraet']['schalten']['kontakte'][0]['entity'] = 'light.test_luefter'
        ck('Kontakt an light.*: kein Glied', not ge(lauf(d), 'luefter')['app'])
        d = copy.deepcopy(d0)
        d['dinge'][3]['geraet']['schalten']['entity'] = 'switch.test_hk'
        ck('Zahl an switch.*: kein Glied', not ge(lauf(d), 'haus')['app'])
        d = copy.deepcopy(d0)
        del d['dinge'][3]['geraet']['schalten']['bereich']
        ck('Zahl ohne Bereich: kein Glied', not ge(lauf(d), 'haus')['app'] and 'bereich' in ge(lauf(d), 'haus')['grund'])
        ck('RUECKZUG_V1: normal je Geraet -- Schalter aus, Zahl basis', ge(T, 'luefter')['normal'] == 'aus' and ge(T, 'haus')['normal'] == 'basis')
        ck('RUECKZUG_V1: normal_lesen -- Zahl 0 -> 0.0, Zahl ohne normal/bool/nan/Text -> None, Schalter "an" -> "an" (NORMAL_AN_TOR_V1), "egal" -> None',
           normal_lesen({'art': 'zahl', 'normal': 0}) == 0.0 and normal_lesen({'art': 'zahl'}) is None and normal_lesen({'art': 'zahl', 'normal': True}) is None
           and normal_lesen({'art': 'zahl', 'normal': float('nan')}) is None and normal_lesen({'art': 'zahl', 'normal': 'aus'}) is None
           and normal_lesen({'art': 'schalter', 'normal': 'an'}) == ('an' if NORMAL_AN_TOR else None) and normal_lesen({'art': 'schalter', 'normal': 'egal'}) is None and normal_lesen({'art': 'schalter'}) == 'aus' and normal_lesen(None) is None)
        # BETRIEBSART_V1: ein Glied je Geraet mit Betriebsarten
        SB = {'art': 'betriebsart', 'entity': 'water_heater.test_ww', 'normal': 'eco', 'stufen': [{'id': 'wp', 'wert': 'heat_pump'}, {'id': 'hs', 'wert': 'electric'}]}
        gl, gr = _glieder({'schalten': SB})
        ck('BETRIEBSART_V1: water_heater -> ein Glied set_operation_mode, Werte normal+Stufen, Ruhe normal (%s)' % gr,
           gr is None and gl == [{'domain': 'water_heater', 'dienst': 'set_operation_mode', 'feld': 'operation_mode', 'entity_id': 'water_heater.test_ww', 'bereich': None, 'kontakt': None,
                                  'werte': ['eco', 'heat_pump', 'electric'], 'ruhe': ['eco'], 'teil': 'betriebsart'}])
        gl, gr = _glieder({'schalten': dict(SB, entity='select.test_ww')})
        ck('BETRIEBSART_V1: select -> select_option option', gr is None and (gl[0]['dienst'], gl[0]['feld']) == ('select_option', 'option'))
        ck('BETRIEBSART_V1: kaputt -> kein Glied (Domain, normal, Stufe ohne Wert, Stufe = normal, doppelt)',
           all(_glieder({'schalten': dict(SB, **x)})[0] == [] and _glieder({'schalten': dict(SB, **x)})[1] for x in
               ({'entity': 'switch.test_ww'}, {'normal': None}, {'stufen': [{'id': 'wp', 'wert': None}]}, {'stufen': [{'id': 'wp', 'wert': 'eco'}]},
                {'stufen': [{'id': 'a', 'wert': 'x'}, {'id': 'b', 'wert': 'x'}]}, {'stufen': []})))
        ck('BETRIEBSART_V1: normal_lesen -> Name der Normal-Betriebsart, sonst None', normal_lesen(SB) == 'eco' and normal_lesen(dict(SB, normal='')) is None)
        # AKKU_HA_V1 (V6): Hausakku ueber Griffe -- je Entity ihre Dienste, teil akku, Normal akku_basis
        SA = {'art': 'akku', 'griffe': {'halten': [{'entity': 'number.t_entladen', 'wert': 0}, {'entity': 'select.t_modus', 'wert': 'hold'}],
                                        'entladen_grenze': [{'entity': 'number.t_entladen', 'wert': '$w'}],
                                        'nicht_laden': [{'entity': 'switch.t_laden', 'wert': 'off'}]},
              'bereiche': {'number.t_entladen': [0, 10000]}}
        gl, gr = _glieder({'schalten': SA})
        ck('AKKU_HA_V1: Glieder je Entity einmal, Zahl mit Bereich, Auswahl, Schalter an+aus (%s)' % gr,
           gr is None and [(g['entity_id'], g['dienst'], g['feld'], g['bereich'], g['teil']) for g in gl] == [
               ('number.t_entladen', 'set_value', 'value', [0.0, 10000.0], 'akku'), ('select.t_modus', 'select_option', 'option', None, 'akku'),
               ('switch.t_laden', 'turn_on', None, None, 'akku'), ('switch.t_laden', 'turn_off', None, None, 'akku')]
           and all(g['werte'] is None and g['ruhe'] is None for g in gl))
        glt, _gr = _glieder({'schalten': {'art': 'akku', 'griffe': {'halten': [{'entity': 'number.t_e', 'wert': '0'}]}}})
        ck('AKKU_WERTE_V1: fester Text "0" an einer Zahl-Entity -> Zahl 0.0', [g['akku_werte'] for g in glt] == [[0.0]])
        ck('AKKU_WERTE_V1: je Entity die festen Werte und $w (Zahl 0 + $w, Auswahl hold, Schalter off)', [(g['entity_id'], g['akku_werte'], g['akku_frei']) for g in gl] == [
               ('number.t_entladen', [0.0], True), ('select.t_modus', ['hold'], False), ('switch.t_laden', ['off'], False), ('switch.t_laden', ['off'], False)])
        gl, gr = _glieder({'schalten': dict(SA, bereiche={})})
        ck('AKKU_HA_V1: Zahl ohne bereiche -> AKKU_BEREICH', gr is None and gl[0]['bereich'] == AKKU_BEREICH)
        ck('AKKU_HA_V1: kaputt -> kein Glied (Griff unbekannt, leer, Domain sensor, Bereich lo>=hi, griffe fehlt)',
           all(_glieder({'schalten': dict(SA, **x)})[0] == [] and _glieder({'schalten': dict(SA, **x)})[1] for x in
               ({'griffe': {'zaubern': [{'entity': 'number.t_x', 'wert': 1}]}}, {'griffe': {'halten': []}},
                {'griffe': {'halten': [{'entity': 'sensor.t_x', 'wert': 1}]}}, {'bereiche': {'number.t_entladen': [5, 5]}}, {'griffe': None})))
        ck('AKKU_HA_V1: normal_lesen -> akku_basis', normal_lesen(SA) == AKKU_NORMAL)
        SL = {'art': 'leistung', 'entity': 'number.t_heiz', 'normal': 'aus', 'einheit': 'W'}

        def gl_(w=6000, **x):
            return _glieder({'schalten': dict(SL, **x), 'leistung': {'art': 'stufenlos', 'w': w}})
        ck('LEISTUNG_V1: ein Glied set_value, Bereich 0..hoechste Leistung in der Einheit der Entity (W, kW, %, ohne Angabe)',
           [(g['entity_id'], g['dienst'], g['feld'], g['bereich']) for g in gl_()[0]] == [('number.t_heiz', 'set_value', 'value', [0.0, 6000.0])]
           and gl_(einheit='kW')[0][0]['bereich'] == [0.0, 6.0] and gl_(einheit='%')[0][0]['bereich'] == [0.0, 100.0]
           and gl_(einheit=None)[0][0]['bereich'] == [0.0, 6000.0] and gl_(50, einheit=None)[0][0]['bereich'] == [0.0, 100.0])
        ck('LEISTUNG_V1: kaputt -> kein Glied (Schalter-Entity, ohne hoechste Leistung, 0, bool, fremde Einheit)',
           all(x[0] == [] and x[1] for x in (gl_(entity='switch.t'), gl_(None), gl_(0), gl_(True), gl_(einheit='A'))))
        SF = lambda *K, **m_: dict({'art': 'fernstart', 'kontakte': [{'id': i_, 'entity': e_} for i_, e_ in K], 'normal': 'aus'}, **m_)   # noqa: E731  FERNSTART_TOR_V1
        ck('FERNSTART_TOR_V1: ein Glied, genau der Start-Knopf (button, input_button, script)', [[(g_['domain'], g_['dienst'], g_['feld'], g_['entity_id'], g_['kontakt'], g_['teil'])
            for g_ in _glieder({'schalten': SF(('start', e_))})[0]] for e_ in ('button.a_start', 'input_button.b', 'script.c')] == [
            [('button', 'press', None, 'button.a_start', 'start', 'start')], [('input_button', 'press', None, 'input_button.b', 'start', 'start')], [('script', 'turn_on', None, 'script.c', 'start', 'start')]])
        ck('FERNSTART_TOR_V1: kaputt -> kein Glied (Schalter, zwei Knoepfe, andere id, ohne Entity, ohne Kontakt)', all(
            _glieder({'schalten': x_})[0] == [] and _glieder({'schalten': x_})[1] for x_ in (SF(('start', 'switch.a')), SF(('start', 'button.a'), ('stop', 'button.b')), SF(('stop', 'button.a')),
                                                                                    SF(('start', None)), SF(), SF(kontakte=None))))
        PA = {'entity': 'sensor.p', 'standard': 'eco', 'aktion': {'dienst': 'miele.set_program', 'geraet': 'a' * 32}, 'nummern': {'eco': 200, 'power_wash': 204}}   # START_AKTION_V1
        ck('START_AKTION_V1, SMART_TOR_V1: die Aktion, der Start-Knopf, dazu Wecken nur turn_on', [(g_['domain'], g_['dienst'], g_['entity_id'], g_['teil'], g_.get('ziel'), g_.get('werte'))
            for g_ in _glieder({'schalten': SF(('start', 'button.a'), programm=PA, wecken={'entity': 'switch.s'})})[0]]
            == [('miele', 'set_program', 'geraet:' + 'a' * 32, 'start', 'a' * 32, [200, 204]), ('button', 'press', 'button.a', 'start', None, None), ('switch', 'turn_on', 'switch.s', 'wecken', None, None)])
        W_ = lambda **N_: [g_.get('werte') for g_ in _glieder({'schalten': SF(('start', 'button.a'), programm=dict(PA, nummern=N_))})[0] if g_.get('ziel_feld')]   # noqa: E731
        ck('START_NIE_V1: Maschinenpflege und Salz kommen nie ans Tor, nach Name und nach Nummer', (W_(eco=200, maintenance=214, rinse_salt=215), W_(eco=200, a=214, b=215), W_(eco=200, maintenance=999), W_(maintenance=214), W_(a=215))
           == ([[200]], [[200]], [[200]], [], []))
        ck('START_AKTION_V1: Wecken auch ohne Programm', [g_['teil'] for g_ in _glieder({'schalten': SF(('start', 'button.a'), wecken={'entity': 'switch.s'})})[0]] == ['start', 'wecken'])
        ck('START_AKTION_V1: kaputt -> kein Glied', all(_glieder({'schalten': SF(('start', 'button.a'), **x_)})[0] == [] for x_ in (
            {'wecken': {'entity': 'light.s'}}, {'wecken': {}}, {'wecken': 'switch.s'}, {'programm': dict(PA, aktion={'dienst': 'homeassistant.turn_on', 'geraet': 'a' * 32})},
            {'programm': dict(PA, aktion={'dienst': 'miele.set_program', 'geraet': 'x'})}, {'programm': dict(PA, nummern={})}, {'programm': dict(PA, nummern={'eco': True})}, {'programm': dict(PA, nummern={'eco': 0})}, {'programm': 'eco'})))
        S_W = lambda e_='select.a', o_='run', **m_: SF(kontakte=[dict({'id': 'start', 'entity': e_}, **({} if o_ is None else {'option': o_}))], **m_)   # noqa: E731  START_WEGE_V1
        AK = {'dienst': 'home_connect.start_selected_program', 'geraet': 'b' * 32}
        ck('START_WEGE_V1: Auswahl mit ihrer Option, Dienst des Herstellers mit seinem Geraet', [[(g_['domain'], g_['dienst'], g_['feld'], g_['entity_id'], g_['teil'], g_.get('werte'), g_.get('ziel'))
            for g_ in _glieder({'schalten': x_})[0]] for x_ in (S_W(), S_W('sensor.st', None, aktion=AK))] == [
            [('select', 'select_option', 'option', 'select.a', 'start', ['run'], None)], [('home_connect', 'start_selected_program', None, 'geraet:' + 'b' * 32, 'start', None, 'b' * 32)]])
        ck('START_WEGE_V1: kaputt -> kein Glied', all(_glieder({'schalten': x_})[0] == [] for x_ in (S_W(o_=None), S_W(o_=''), S_W(o_='a\n'), S_W(o_=1), S_W('switch.a'), S_W('sensor.a'),
            S_W('sensor.a', None, aktion=dict(AK, geraet='x')), S_W('sensor.a', None, aktion=dict(AK, dienst='homeassistant.restart')), S_W('sensor.a', None, aktion='x'), S_W('button.a', None, aktion=AK, programm=PA))))
        ck('FERNSTART_TOR_V1: kein Normalwert (ein Druck ist kein Rueckzug)', normal_lesen(SF(('start', 'button.a'))) is None)
        ck('LEISTUNG_V1: normal_lesen -> 0.0, sonst None', normal_lesen(SL) == 0.0 and normal_lesen(dict(SL, normal='an')) is None)
        SW = {'art': 'wp', 'griffe': {'anheben': [{'entity': 'climate.t_wp', 'plus': 3}, {'entity': 'water_heater.t_ww', 'wert': 55}],
                                      'sperren': [{'entity': 'select.t_modus', 'wert': 'standby'}]}}
        gl, gr = _glieder({'schalten': SW})
        ck('WP_HA_V1: Glieder set_temperature (feld temperature, plus frei, fester Wert 55), Auswahl; teil akku (%s)' % gr,
           gr is None and [(g['entity_id'], g['dienst'], g['feld'], g['teil'], g['akku_werte'], g['akku_frei']) for g in gl] == [
               ('climate.t_wp', 'set_temperature', 'temperature', 'akku', [], True), ('water_heater.t_ww', 'set_temperature', 'temperature', 'akku', [55.0], False),
               ('select.t_modus', 'select_option', 'option', 'akku', ['standby'], False)])
        gl, gr = _glieder({'schalten': {'art': 'wp', 'griffe': {'anheben': [{'entity': 'climate.t_wp', 'plus': 3}], 'sperren': [{'entity': 'climate.t_wp', 'wert': 'off'}, {'entity': 'water_heater.t_ww', 'wert': 'off'}]}}})
        ck('GRIFF_MODUS_V1: ein Text an climate/water_heater ist die Betriebsart -- eigenes Glied neben der Soll-Temperatur (%s)' % gr,
           gr is None and [(g['domain'], g['dienst'], g['feld'], g['entity_id'], g['akku_werte'], g['akku_frei'], g['bereich'], g['teil']) for g in gl if g['dienst'] != 'set_temperature'] == [
               ('climate', 'set_hvac_mode', 'hvac_mode', 'climate.t_wp', ['off'], False, None, 'akku'), ('water_heater', 'set_operation_mode', 'operation_mode', 'water_heater.t_ww', ['off'], False, None, 'akku')]
           and [(g['entity_id'], g['akku_werte'], g['akku_frei']) for g in gl if g['dienst'] == 'set_temperature'] == [('climate.t_wp', [], True)])
        gl, gr = _glieder({'schalten': dict(SA, griffe={'halten': [{'entity': 'number.t_entladen', 'wert': 0}, {'entity': 'button.t_neu', 'wert': 'press'}]})})
        ck('KNOPF_V1: der Knopf ist ein Glied button.press am Akku (%s)' % gr, gr is None and [(g['entity_id'], g['dienst'], g['feld'], g['teil']) for g in gl] == [
            ('number.t_entladen', 'set_value', 'value', 'akku'), ('button.t_neu', 'press', None, 'akku')])
        gl, gr = _glieder({'schalten': dict(SA, griffe={'netzladen': [{'entity': 'number.t_w', 'wert': '$w'}, {'entity': 'select.t_m', 'wert': 'x'}, {'entity': 'number.t_ab', 'wert': 900, 'erneuern_s': 300, 'ablauf': True}]})})
        ck('GERAET_RUECKFALL_V1: die Laufzeit ist als solche markiert, nur ihr Wert ist erlaubt', gr is None and [(g['entity_id'], g.get('ablauf'), g['akku_werte'], g['akku_frei']) for g in gl] == [
            ('number.t_w', None, [], True), ('select.t_m', None, ['x'], False), ('number.t_ab', True, [900.0], False)])
        ck('WP_HA_V1: normal_lesen -> akku_basis', normal_lesen(SW) == AKKU_NORMAL)
        gl, gr = _glieder({'schalten': dict(SW, griffe=dict(SW['griffe'], leistung=[{'entity': 'number.t_kw', 'wert': '$w', 'einheit': 'kW'}]))})
        ck('WP_LEISTUNG_V1: die Leistung ist ein Glied mit freier Zahl (%s)' % gr, gr is None and [(g['entity_id'], g['dienst'], g['akku_frei']) for g in gl][-1] == ('number.t_kw', 'set_value', True))
        ST = {'schalten': {'art': 'thermostat', 'entity': 'climate.t_bad', 'normal': 'frei', 'profil': None}, 'waerme': {'bauart': 'raum', 'kw': 2, 'plus_k': 1.5}}
        gl, gr = _glieder(ST)
        ck('STROMHEIZUNG_V1: Thermostat -> ein Glied set_temperature, Grundwert akku_basis (%s)' % gr, gr is None and [(g['entity_id'], g['dienst'], g['feld'], g['teil'], g['akku_frei'], g['bereich']) for g in gl] == [
            ('climate.t_bad', 'set_temperature', 'temperature', 'akku', True, [0.0, 40.0])] and normal_lesen(ST['schalten']) == AKKU_NORMAL)
        ck('STROMHEIZUNG_V1: falsche Entity oder ohne plus_k -> kein Glied', not _glieder(dict(ST, schalten=dict(ST['schalten'], entity='water_heater.t')))[0] and not _glieder(dict(ST, waerme={'plus_k': 0}))[0] and not _glieder(dict(ST, waerme=None))[0])
        ck('WP_HA_V1: Akku-Griff an der WP und climate am Akku -> kein Glied', not _glieder({'schalten': dict(SW, griffe={'halten': [{'entity': 'number.t', 'wert': 0}]})})[0]
           and not _glieder({'schalten': dict(SA, griffe={'halten': [{'entity': 'climate.t', 'wert': 20}]})})[0])
        d = copy.deepcopy(d0)
        d['dinge'][3]['geraet']['schalten']['bereich'] = [5, 5]
        ck('Bereich lo == hi: kein Glied', not ge(lauf(d), 'haus')['app'])
        # PROFIL_GLIEDER_V1 (V2): die Glieder eines Geraets mit Profil
        d = copy.deepcopy(d0)
        d['stellwege']['sg_ready'] = 'ha_profil'
        ck('V2 Profil ohne basis.anlage: kein Glied, Grund', not ge(lauf(d), 'waermepumpe')['app'] and 'ohne basis.anlage' in ge(lauf(d), 'waermepumpe')['grund'])
        d['dinge'][2]['geraet']['schutz'] = {'fremd_aus': ['automation.test_wp']}
        P0 = _profil_fall()

        class _AnlageP(_Anlage):
            def __init__(self, st, prof, wirf_p=None):
                _Anlage.__init__(self, st)
                self.prof, self.wirf_p = prof, wirf_p

            def profil(self, i):
                if self.wirf_p:
                    raise self.wirf_p
                return copy.deepcopy(self.prof) if i == 'waermepumpe' else None
        AP = dict(A0.st, sg_ready='ha_profil')
        TP = lauf(d, A=_AnlageP(AP, P0))
        W = ge(TP, 'waermepumpe')
        kurz = [(g['entity_id'], g['dienst'], g['feld'], g['werte'], g['ruhe'], g['teil']) for g in W['glieder']]
        ck('V2 Profil: WP app mit den Gliedern der Schritte (Reihenfolge der ersten Nennung, Werte und Ruhe je Entity) %s' % kurz[:3], W['app'] and W['grund'] is None and kurz == [
            ('switch.test_bad_oben', 'turn_off', None, None, None, 'fremd_aus'), ('switch.test_bad_unten', 'turn_off', None, None, None, 'fremd_aus'),
            ('switch.test_sg4', 'turn_on', None, None, None, 'kontakt'), ('switch.test_sg4', 'turn_off', None, None, None, 'kontakt'),
            ('number.test_wpm_steigung', 'set_value', 'value', [3, 1], [1], 'profil'), ('number.test_wpm_komfort', 'set_value', 'value', [30, 5], [5], 'profil'),
            ('counter.test_wp_hart', 'increment', None, None, None, 'profil'), ('counter.test_wp_weich', 'increment', None, None, None, 'profil'),
            ('select.test_wpm_betriebsart', 'select_option', 'option', ['program'], ['program'], 'profil')])
        ck('V2 Profil: Kontakt-Glieder tragen die Kontakt-id, Profil-Glieder keinen Bereich', all(g['kontakt'] == 'sg4' for g in W['glieder'] if g['teil'] == 'kontakt')
           and all(g['bereich'] is None for g in W['glieder']) and W['profil'] == 'stiebel_wpm_sg4')
        ck('V2 Profil: keine Meldung als Glied (persistent_notification)', not any(g['domain'] == 'persistent_notification' for g in W['glieder']))
        ck('V2 Profil: entities ohne $fremd_aus, fremd_aus eigenes Feld; Bad bleibt app (erlaubte Ausnahme, keine zwei Schreiber)',
           W['fremd_aus'] == ['switch.test_bad_oben', 'switch.test_bad_unten'] and 'switch.test_bad_oben' not in W['entities'] and 'counter.test_wp_hart' in W['entities'] and ge(TP, 'bad_hk')['app'])
        ck('V2 Profil: normal des Geraets aus', W['normal'] == 'aus')
        d_hb = copy.deepcopy(d)
        d_hb['dinge'][4]['geraet']['ziel'] = {'art': 'speicher', 'regel': 'r', 'e': {'zaehler_heartbeat': 'counter.test_wp_hb'}}
        Whb = ge(lauf(d_hb, A=_AnlageP(AP, P0)), 'waermepumpe')
        ck('ZAEHLER_HEARTBEAT_V1: ziel.e.zaehler_heartbeat -> ein Glied counter.increment (teil zaehler) dazu', Whb['app'] and [(g['entity_id'], g['dienst'], g['teil']) for g in Whb['glieder']][-1]
           == ('counter.test_wp_hb', 'increment', 'zaehler') and len(Whb['glieder']) == len(W['glieder']) + 1 and 'counter.test_wp_hb' in Whb['entities'])
        d_hb['dinge'][4]['geraet']['ziel']['e']['zaehler_heartbeat'] = 'counter.test_wp_hart'
        ck('ZAEHLER_HEARTBEAT_V1: derselbe Zaehler wie im Profil -> kein zweites Glied', len(ge(lauf(d_hb, A=_AnlageP(AP, P0)), 'waermepumpe')['glieder']) == len(W['glieder']))
        d_hb['dinge'][4]['geraet']['ziel']['e']['zaehler_heartbeat'] = 'input_number.test_wp_hb'
        ck('ZAEHLER_HEARTBEAT_V1: kein counter.* -> kein Glied', not ge(lauf(d_hb, A=_AnlageP(AP, P0)), 'waermepumpe')['app'])
        TPw = lauf(d, A=_AnlageP(AP, P0, wirf_p=ValueError('Platzhalter')))
        ck('V2 Profil: basis.anlage.profil wirft -> kein Glied, Grund', not ge(TPw, 'waermepumpe')['app'] and 'Platzhalter' in ge(TPw, 'waermepumpe')['grund'])
        d_ohne = copy.deepcopy(d)
        del d_ohne['dinge'][2]['geraet']['schutz']
        ck('V2 Profil: turn_off an einem Kontakt eines Geraets ohne fremd_aus -> kein Glied', not ge(lauf(d_ohne, A=_AnlageP(AP, P0)), 'waermepumpe')['app'])
        d_and = copy.deepcopy(d)
        d_and['dinge'][2]['geraet']['schutz'] = {'fremd_aus': ['automation.test_andere']}
        ck('V2 Profil: fremd_aus nennt eine andere Automation -> kein Glied', not ge(lauf(d_and, A=_AnlageP(AP, P0)), 'waermepumpe')['app'])
        # GERAET_OHNE_HA_V1 (V4): die WP ohne ha_regel, das Bad nennt sie als geraet:<id>
        d_k = copy.deepcopy(d)
        d_k['dinge'][4]['geraet']['ha_regel'] = []
        d_k['dinge'][4]['geraet']['ha_regel_ids'] = []
        d_k['dinge'][2]['geraet']['schutz'] = {'fremd_aus': ['geraet:waermepumpe']}
        A_k = _AnlageP(AP, P0); A_k.GERAET_OHNE_HA = True
        Wk = ge(lauf(d_k, A=A_k), 'waermepumpe')
        ck('V4 GERAET_OHNE_HA_V1: fremd_aus geraet:<id> -> dieselben Glieder wie ueber die ha_regel', Wk['app'] and Wk['fremd_aus'] == W['fremd_aus'] and len(Wk['glieder']) == len(W['glieder']))
        ck('V4: ohne den Schalter in basis.anlage (V23) -> kein Glied', not ge(lauf(d_k, A=_AnlageP(AP, P0)), 'waermepumpe')['app'])
        A_k.GERAET_OHNE_HA = False
        ck('V4: Schalter False -> kein Glied', not ge(lauf(d_k, A=A_k), 'waermepumpe')['app'])
        A_k.GERAET_OHNE_HA = True
        d_k['dinge'][2]['geraet']['schutz'] = {'fremd_aus': ['geraet:bad_hk']}
        ck('V4: fremd_aus nennt ein anderes Geraet -> kein Glied', not ge(lauf(d_k, A=A_k), 'waermepumpe')['app'])
        for tag_, aend_ in (('turn_on an $fremd_aus', lambda P: P['ein'][0].update(dienst='switch.turn_on')),
                            ('fremder Dienst', lambda P: P['aus'].append({'dienst': 'light.turn_on', 'entity': 'light.test_x'})),
                            ('script', lambda P: P['aus'].append({'dienst': 'script.turn_on', 'entity': 'script.test_x'})),
                            ('set_value an select', lambda P: P['aus'].append({'dienst': 'number.set_value', 'entity': 'select.test_wpm_betriebsart', 'wert': 1})),
                            ('set_value Wert Text', lambda P: P['aus'][3].update(wert='abc')),
                            ('set_value Wert bool', lambda P: P['aus'][3].update(wert=True)),
                            ('set_value ohne Wert', lambda P: P['aus'][3].pop('wert')),
                            ('select Wort Zahl', lambda P: P['aus'][5].update(wert=1)),
                            ('increment an switch', lambda P: P['aus'][1]['entity_je_grund'].update(hart='switch.test_x')),
                            ('increment mit Wert', lambda P: P['aus'][1].update(wert=1)),
                            ('turn_on an fremder Entity', lambda P: P['halten']['ein'][0].update(entity='switch.test_anders')),
                            ('turn_off ohne Entity', lambda P: P['aus'][0].update(entity=None)),
                            ('Entity kaputt', lambda P: P['aus'][3].update(entity='number.Gross'))):
            P = copy.deepcopy(P0)
            aend_(P)
            Tm = lauf(d, A=_AnlageP(AP, P))
            ck('V2 Profil kaputt (%s): kein Glied, Grund' % tag_, not ge(Tm, 'waermepumpe')['app'] and ge(Tm, 'waermepumpe')['glieder'] == [] and ge(Tm, 'waermepumpe')['grund'])
        P = copy.deepcopy(P0)
        P['aus'].append({'dienst': 'persistent_notification.create', 'entity': None, 'wert': {'title': 't', 'message': 'm'}})
        ck('V2 Profil: eine weitere Meldung aendert die Glieder nicht', [g['entity_id'] for g in ge(lauf(d, A=_AnlageP(AP, P)), 'waermepumpe')['glieder']] == [g['entity_id'] for g in W['glieder']])
        ck('V2 Profil: Steller eigen -> kein Glied (das Profil wird nicht gelesen)', not ge(lauf(d, A=_AnlageP(dict(AP, sg_ready='eigen'), P0)), 'waermepumpe')['app']
           or d['stellwege'].get('sg_ready') != 'eigen')
        d_e = copy.deepcopy(d)
        d_e['stellwege']['sg_ready'] = 'eigen'
        ck('V2 Profil: Standort sg_ready eigen -> kein Glied', not ge(lauf(d_e, A=_AnlageP(dict(AP, sg_ready='eigen'), P0)), 'waermepumpe')['app'])
        d_z = copy.deepcopy(d)
        d_z['dinge'][3]['geraet']['schalten']['entity'] = 'number.test_wpm_steigung'
        Tz = lauf(d_z, A=_AnlageP(AP, P0))
        ck('V2 Profil: Profil-Entity zugleich die Zahl eines anderen Geraets -> beide ohne Glied', not ge(Tz, 'waermepumpe')['app'] and not ge(Tz, 'haus')['app']
           and 'zwei Schreiber' in ge(Tz, 'waermepumpe')['grund'])
        # zwei Schreiber
        d = copy.deepcopy(d0)
        d['dinge'][2]['geraet']['schalten']['kontakte'][1]['entity'] = 'switch.test_luefter'
        T6 = lauf(d)
        ck('dieselbe Entity an zwei Geraeten: beide ohne Glied', not ge(T6, 'luefter')['app'] and not ge(T6, 'bad_hk')['app'] and 'zwei Schreiber' in ge(T6, 'luefter')['grund'])
        d = copy.deepcopy(d0)
        d['dinge'][2]['geraet']['stellweg'] = 'heizkurve'
        T7 = lauf(d)
        ck('zwei Geraete an einem Stellweg: beide ohne Glied', not ge(T7, 'haus')['app'] and not ge(T7, 'bad_hk')['app'])
        d = copy.deepcopy(d0)
        d['dinge'][2]['geraet']['stellweg'] = 'ding_luefter'
        ck('fremder ding_-Name als stellweg: ungueltig', ge(lauf(d), 'bad_hk')['grund'] == 'stellweg ungueltig')
        d = copy.deepcopy(d0)
        d['dinge'][1]['geraet']['ha_regel'] = ['script.test_x']
        ck('ha_regel nicht automation.*: kein Glied', not ge(lauf(d), 'luefter')['app'])
        d = copy.deepcopy(d0)
        d['dinge'][1]['geraet']['fassung'] = 'GERAET_V0'
        ck('fremde Fassung: kein Glied', not ge(lauf(d), 'luefter')['app'])
        d = copy.deepcopy(d0)
        d['dinge'][1]['geraet']['fassung'] = 'GERAET_V2'
        t_v1, t_v2 = ge(lauf(d0), 'luefter'), ge(lauf(d), 'luefter')
        ck('GERAET_V2_FASSUNG_V1: Fassung GERAET_V2 gilt wie GERAET_V1 (dieselben Glieder, kein Grund)', bool(t_v2['app']) and t_v2['app'] == t_v1['app']
           and t_v2['grund'] == t_v1['grund'])
        d = copy.deepcopy(d0)
        d['dinge'][1]['geraet']['vorlage'] = 'gibt_es_nicht'
        ck('unbekannte Vorlage: kein Glied', not ge(lauf(d), 'luefter')['app'])
        d = copy.deepcopy(d0)
        d['dinge'][1]['id'] = 'Luefter-1'
        ck('NAME_KLAR_V1: der Name traegt seine Umlaute', ge(lauf(d0), 'luefter')['name'] == 'L\u00fcfter')
        ck('kaputte id: kein Glied, kein Stellweg', ge(lauf(d), None) is not None and stellwege(lauf(d)) == ['ding_bad_hk', 'heizkurve', 'sg_ready'])
        ck('mischen: tief, Geraet gewinnt, Listen ersetzt', mischen({'a': {'b': 1, 'c': [1]}, 'x': 1}, {'a': {'c': [2]}}) == {'a': {'b': 1, 'c': [2]}, 'x': 1})
        # Datei
        os.remove(os.path.join(td, 'a', 'anlage.json'))
        ck('anlage.json fehlt: fehler, keine Geraete', tabelle(os.path.join(td, 'a'))['fehler'] == ['anlage.json fehlt'])
        os.symlink(os.path.join(td, 'x.json'), os.path.join(td, 'a', 'anlage.json'))
        ck('anlage.json als Verweis: nicht gelesen', tabelle(os.path.join(td, 'a'))['geraete'] == [])
        # Kanal
        h = os.path.join(td, 'heim')
        ck('Kanal fehlt', kanal_lesen(h, 'ding_luefter') == (None, 'fehlt'))
        _schreibe(os.path.join(h, 'treiber', 'ding_luefter', 'kanal.json'), {'status': 'OK', 'stand': 'x'})
        ck('Kanal gelesen', kanal_lesen(h, 'ding_luefter') == ({'status': 'OK', 'stand': 'x'}, None))
        ck('Kanal: Stellweg mit ../ abgewiesen', kanal_lesen(h, '../x')[0] is None)
        os.makedirs(os.path.join(td, 'woanders'))
        _schreibe(os.path.join(td, 'woanders', 'kanal.json'), {'status': 'OK'})
        os.symlink(os.path.join(td, 'woanders'), os.path.join(h, 'treiber', 'ding_bad_hk'))
        ck('Kanal-Ordner als Verweis: nicht gelesen', kanal_lesen(h, 'ding_bad_hk')[0] is None)
        with open(os.path.join(h, 'treiber', 'ding_luefter', 'kanal.json'), 'w') as f:
            f.write('[1]')
        ck('Kanal kein Objekt', kanal_lesen(h, 'ding_luefter') == (None, 'kein Objekt'))
    finally:
        shutil.rmtree(td, ignore_errors=True)
    print('SELBSTTEST %s: %d ok / %d FEHL' % (FASSUNG, ok[0], ok[1]))
    return 0 if ok[1] == 0 else 1


MUTANTEN = [
    (' if n not in START_NIE_NAMEN and x not in', ' if x not in', 'START_NIE_V1: nach dem Namen'), (' and x not in START_NIE.get(d, ())})', '})', 'START_NIE_V1: nach der Nummer'),
    ("            if not gut:", "            if False:", 'START_NIE_V1: nichts uebrig -> kein Glied'),
    ("                e = e + '@modus'", "                pass", 'GRIFF_MODUS_V1: Betriebsart als eigenes Glied'),
    ("'feld': MODUS_DIENSTE[d][1], 'entity_id': e", "'feld': MODUS_DIENSTE[d][1], 'entity_id': k", 'GRIFF_MODUS_V1: das Glied nennt die Entity'),
    ("'input_boolean': (('turn_on', None), ('turn_off', None)), 'button': (('press', None),), 'input_button': (('press', None),)}", "'input_boolean': (('turn_on', None), ('turn_off', None))}", 'KNOPF_V1: der Knopf ist ein Glied'),
    ("d not in START_OHNE_NUMMER or ", "d is None or ", 'START_WEGE_V1: nur bekannte Dienste'),
    ("or s.get('programm') is not None or not isinstance(ak", "or not isinstance(ak", 'START_WEGE_V1: nie neben einem Programm'),
    ("(m.group(1) in KNOPF_DIENSTE or wahl or ak is not None)", "m", 'START_WEGE_V1: Auswahl nur mit Option'),
    ("'werte': [o], 'ruhe': None, 'teil': 'start'", "'werte': None, 'ruhe': None, 'teil': 'start'", 'START_WEGE_V1: nur die eine Option'),
    ("            if SMART_TOR:\n", "            if False:\n", 'SMART_TOR_V1: der Start-Knopf fehlt neben der Aktion'),
    ("d not in START_AKTIONEN:", "d is None:", 'START_AKTION_V1: nur bekannte Aktionen'),
    ("not _HEX32.match(a['geraet'])", "not a['geraet']", 'START_AKTION_V1: Kennung des Geraets'),
    ("if not mw or mw.group(1) != 'switch':", "if not mw:", 'START_AKTION_V1: Wecken nur am Schalter'),
    ("        if k.get('id') != 'start' or not m or not (", "        if not m or not (", 'FERNSTART_TOR_V1: nur der Kontakt start'),
    ("len(ks) == 1 and isinstance(ks[0], dict)", "isinstance(ks[0], dict)", 'FERNSTART_TOR_V1: genau ein Knopf'),
    ("'bereich': None, 'kontakt': 'start', 'teil': 'start'}] if m.group(1)", "'bereich': None, 'kontakt': 'start'}] if m.group(1)", 'FERNSTART_TOR_V1: teil start (das Schreibtor laesst ein Skript sonst als Rueckzug an durch)'),
    ("        return 0.0 if n in (None, 'aus') else None", "        return None", 'LEISTUNG_V1: Normal 0 (Rueckzug ohne scharf)'),
    ("'kW': float(w) / 1000.0", "'kW': float(w)", 'LEISTUNG_V1: Bereich in kW'),
    ("        if not _zahl(w) or w <= 0:", "        if False:", 'LEISTUNG_V1: ohne hoechste Leistung kein Glied'),
    ("        if not m or m.group(1) not in BA_DIENSTE:", "        if not m:", 'BETRIEBSART_V1: nur Auswahl-Domains'),
    ("                 'werte': W, 'ruhe': [n], 'teil': 'betriebsart'}], None", "                 'werte': W, 'ruhe': W, 'teil': 'betriebsart'}], None", 'BETRIEBSART_V1: Ruhe nur die Normal-Betriebsart'),
    ("        if not isinstance(S, list) or not S or any(not isinstance(x, dict) or not isinstance(x.get('wert'), str) or not x['wert'] or x['wert'] == n for x in S):", "        if not isinstance(S, list) or not S:", 'BETRIEBSART_V1: Stufe braucht eigene Betriebsart'),
    ("(['geraet:' + i] if getattr(anlage_mod, 'GERAET_OHNE_HA', False) is True else [])", "([])", 'V4: $fremd_aus kennt geraet:<id>'),
    ("getattr(anlage_mod, 'GERAET_OHNE_HA', False) is True", "True", 'V4: nur mit dem Schalter in basis.anlage'),
    ("    if G.get('fassung') not in (GERAET_FASSUNGEN if GERAET_V2_ZULASSEN else (GERAET_FASSUNG,)):", "    if G.get('fassung') != GERAET_FASSUNG:", 'GERAET_V2 nicht angenommen'),
    ("GERAET_FASSUNGEN = ('GERAET_V1', 'GERAET_V2')", "GERAET_FASSUNGEN = ('GERAET_V1', 'GERAET_V2', 'GERAET_V0')", 'fremde Fassung angenommen'),
    ("                SW.get(e['stellweg']) == STELLER_APP)", "                True)", 'Steller nur woertlich ha_profil im Standort'),
    ("if not m or m.group(1) not in SCHALTER_DOMAINS:", "if not m:", 'Kontakte nur an switch.*'),
    ("    if not (isinstance(b, list) and len(b) == 2 and _zahl(b[0]) and _zahl(b[1]) and float(b[0]) < float(b[1])):", "    if False:", 'Zahl nur mit gueltigem Bereich'),
    ("            if len({id(e) for e in L}) > 1:", "            if len({id(e) for e in L}) > 2:", 'dieselbe Entity an zwei Geraeten'),
    ("            if len(L) > 1:\n                for e in L:\n                    e['grund'], e['glieder'] = 'zwei Geraete", "            if len(L) > 9:\n                for e in L:\n                    e['grund'], e['glieder'] = 'zwei Geraete", 'zwei Geraete an einem Stellweg'),
    ("                if raw == STELLER_APP and st_a != STELLER_APP:", "                if False:", 'basis.anlage muss ha_profil bestaetigen'),
    ("        if not PROFIL_GLIEDER:\n            return [], 'Profil %s", "        if True:\n            return [], 'Profil %s", 'V2: Profil gibt Glieder (Rueckweg-Schalter)'),
    ("                    pg = 'Profil %s: ohne basis.anlage nicht aufloesbar -- kein Glied' % e['profil']", "                    pass", 'V2: ohne basis.anlage kein Profil-Glied'),
    ("                        pg = 'Profil %s: %s' % (e['profil'], str(x_)[:120])", "                        pass", 'V2: profil() wirft -> kein Glied'),
    ("        if d not in PROFIL_DIENSTE:", "        if False:", 'V2: nur die Dienste der Liste'),
    ("            if not m or m.group(1) != dom:", "            if not m:", 'V2: Entity in der Domain des Dienstes'),
    ("            if d == 'switch.turn_on' and teil is None:", "            if False:", 'V2: turn_on nur am Kontakt'),
    ("                if e not in fremd:", "                if False:", 'V2: turn_off nur am Kontakt oder $fremd_aus'),
    ("        if feld == 'value' and not _zahl(w):", "        if False:", 'V2: set_value nur endliche Zahlen'),
    ("        if feld == 'option' and (not isinstance(w, str) or not w):", "        if False:", 'V2: select nur Text'),
    ("        if feld is None and 'wert' in x:", "        if False:", 'V2: increment ohne Wert'),
    ("        if d.startswith(PROFIL_MELDUNG):\n            continue", "        if False:\n            continue", 'V2: Meldung nie ein Glied'),
    ("            if feld and folge in ('aus', 'halten.aus') and w not in g['ruhe']:", "            if feld and w not in g['ruhe']:", 'V2: Ruhe nur aus den Aus-Folgen'),
    ("        if hr & {a for a in fa if isinstance(a, str)}:", "        if fa:", 'V2: $fremd_aus nur mit eigener ha_regel'),
    ("        if not m or m.group(1) != 'counter':\n            return [], 'ziel.e.zaehler_heartbeat", "        if not m:\n            return [], 'ziel.e.zaehler_heartbeat", 'ZAEHLER_HEARTBEAT_V1: nur counter.*'),
    ("        return _profil_glieder(s, prof, set(fremd), [hb] if hb is not None else [])", "        return _profil_glieder(s, prof, set(fremd), [])", 'ZAEHLER_HEARTBEAT_V1: der Zaehler des Zweigs C ist ein Glied'),
    ("            e['entities'] = sorted({z['entity_id'] for z in gl if z.get('teil') != 'fremd_aus' and not z.get('ziel_feld')})", "            e['entities'] = sorted({z['entity_id'] for z in gl if not z.get('ziel_feld')})", 'V2: $fremd_aus nicht in entities'),
    ("                    e['grund'] = e['grund'] or 'Standort: Geraet %s: %s' % (i, str(x_)[:120])", "                    pass", 'Befund in basis.anlage.geraet sperrt das Geraet'),
    ("            if not stat.S_ISDIR(os.lstat(teil).st_mode):", "            if not os.path.isdir(teil):", 'Kanal: nie einem Ordner-Verweis folgen'),
    ("        return 'aus' if n in (None, 'aus') else ('an' if n == 'an' and NORMAL_AN_TOR else None)", "        return 'aus'", 'RUECKZUG_V1: Schalter-Normal nur aus'),
    ("        if isinstance(n, (int, float)) and not isinstance(n, bool) and math.isfinite(float(n)):", "        if isinstance(n, (int, float)):", 'RUECKZUG_V1: Zahl-Normal endlich, kein bool'),
    ("        if n not in AG or not isinstance(L, list) or not L:", "        if not isinstance(L, list):", 'AKKU_HA_V1: nur bekannte, nicht leere Griffe'),
    ("            if not m or m.group(1) not in AD:", "            if not m:", 'AKKU_HA_V1: nur stellbare Domains'),
    ("            if e not in ids:\n                ids.append(e)", "            ids.append(e)", 'AKKU_HA_V1: jede Entity einmal'),
    ("            b = BE.get(e, AKKU_BEREICH)", "            b = AKKU_BEREICH", 'AKKU_HA_V1: Bereich je Entity'),
    ("WP_GRIFFE = ('anheben', 'sperren', 'leistung')", "WP_GRIFFE = ('anheben', 'sperren')", 'WP_LEISTUNG_V1: Griff leistung'),
    ("        return _akku_glieder(s, WP_GRIFFE, WP_DIENSTE)", "        return _akku_glieder(s)", 'WP_HA_V1: Griffe und Dienste der Waermepumpe'),
    ("    if s_.get('art') in ('akku', 'wp', 'thermostat'):", "    if s_.get('art') in ('akku', 'thermostat'):", 'WP_HA_V1: Normal akku_basis'),
    ("        if not WP_GLIEDER:\n            return [], 'Waermepumpe", "        if True:\n            return [], 'Waermepumpe", 'WP_HA_V1: Rueckweg-Schalter'),
    ("**({'ablauf': True} if e in lauf else {})", "**{}", 'GERAET_RUECKFALL_V1: die Laufzeit markiert'),
    ("            if w_ == '$w' or 'plus' in z:", "            if True:", 'AKKU_WERTE_V1: $w nur, wo ein Griff ihn stellt'),
    ("or float(b[0]) >= float(b[1]):", "or float(b[0]) > float(b[1]):", 'AKKU_HA_V1: Bereich lo < hi'),
    ("        return AKKU_NORMAL", "        return None", 'AKKU_HA_V1: Normal akku_basis'),
    ("    if s_.get('art') in ('akku', 'wp', 'thermostat'):", "    if s_.get('art') in ('akku', 'wp'):", 'STROMHEIZUNG_V1: Normal akku_basis'),
    ("or not e.startswith('climate.'):\n            return [], 'schalten.entity ist kein Thermostat", "or False:\n            return [], 'schalten.entity ist kein Thermostat", 'STROMHEIZUNG_V1: nur climate'),
    ("        if not _zahl(p) or p <= 0:", "        if False:", 'STROMHEIZUNG_V1: plus_k Pflicht'),
    ("    if not AKKU_GLIEDER:\n        return [], 'Hausakku", "    if True:\n        return [], 'Hausakku", 'AKKU_HA_V1: Rueckweg-Schalter'),
]


def mutanten():
    """jede Regel absichtlich kaputt -> der Selbsttest muss rot werden (rc != 0)."""
    import subprocess
    import tempfile
    src = open(os.path.abspath(__file__), encoding='ascii').read()
    kopf = src[:src.index('MUTANTEN = [')]
    rot = schlecht = 0
    env = dict(os.environ, PYTHONPATH=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # die Kopie liegt ausserhalb von basis/ und braucht geraet_satz
    for alt, neu, was in [('', '', None)] + MUTANTEN:   # None: die unveraenderte Kopie muss gruen sein, sonst beisst keine Gegenprobe
        if was is not None and kopf.count(alt) != 1:
            print('  FEHL Mutant nicht eindeutig: %s' % was)
            schlecht += 1
            continue
        fd, p = tempfile.mkstemp(suffix='.py', prefix='mut_gt_')
        with os.fdopen(fd, 'w', encoding='ascii') as f:
            f.write(src.replace(alt, neu, 1))
        r = subprocess.run([sys.executable, '-B', p, '--selbsttest'], capture_output=True, text=True, timeout=120, env=env)
        os.remove(p)
        beisst = r.returncode != 0
        if was is None:
            print('  %s unveraenderte Kopie' % ('FEHL' if beisst else 'gruen'))
            schlecht += beisst
            continue
        print('  %s %s' % ('rot ' if beisst else 'LEBT', was))
        rot += beisst
        schlecht += 0 if beisst else 1
    print('MUTANTEN %s: %d rot / %d leben' % (FASSUNG, rot, schlecht))
    return 0 if schlecht == 0 else 1


if __name__ == '__main__':
    if '--selbsttest' in sys.argv:
        sys.exit(selbsttest())
    if '--mutanten' in sys.argv:
        sys.exit(mutanten())
    if '--zeige' in sys.argv and len(sys.argv) > 2:
        print(json.dumps(tabelle(sys.argv[sys.argv.index('--zeige') + 1]), indent=1, ensure_ascii=True))
        sys.exit(0)
    print(__doc__)
    sys.exit(2)
