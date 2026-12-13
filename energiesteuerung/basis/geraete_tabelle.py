# -*- coding: ascii -*-
"""basis/geraete_tabelle.py -- GERAETE_TABELLE_V1 (12./13.12.2026, Bau 1 Geraetekern, Strang D1; Vertrag ein/claude/GERAET_V1.md par. 0-2, 4, 5).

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
"""
import json
import math
import os
import re
import stat
import sys

FASSUNG = 'GERAETE_TABELLE_V1'
GERAET_FASSUNG = 'GERAET_V1'
STELLER_APP = 'ha_profil'
DING_VOR = 'ding_'
SCHALTER_DOMAINS = ('switch',)                 # GERAETE_TABELLE_V1: Kontakte nur an Schaltern (GERAET_V1 par. 2.1, Bau 1)
ZAHL_DOMAINS = ('input_number', 'number')      # GERAETE_TABELLE_V1: Zahl nur an Zahl-Helfern bzw. Zahl-Entities
ARTEN = ('schalter', 'zahl', 'empfehlung')
DATEI_MAX = 4 * 1024 * 1024
KANAL_MAX = 262144
_ID = re.compile(r'^[a-z0-9_]{1,60}\Z')
_EID = re.compile(r'^([a-z_]+)\.[a-z0-9_]{1,200}\Z')
_AUTO = re.compile(r'^automation\.[a-z0-9_]{1,200}\Z')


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


def _glieder(g):
    """GERAET_V1 par. 2.1 -> (glieder, grund oder None) aus dem gemischten Block (ohne Steller-Pruefung)."""
    s = g.get('schalten')
    if not isinstance(s, dict):
        return [], 'schalten fehlt'
    art = s.get('art')
    if art not in ARTEN:
        return [], 'schalten.art unbekannt'
    if s.get('profil') not in (None, ''):
        return [], 'Profil %s: die Schrittfolge stellt die App in Bau 1 nicht (Bau 1b)' % str(s.get('profil'))[:40]
    if art == 'empfehlung':
        return [], None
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
        for x in roh:
            e = {'id': None, 'name': None, 'stellweg': None, 'steller': None, 'nicht_scharf': None, 'ha_regel': [], 'ha_regel_ids': [], 'art': None,
                 'glieder': [], 'entities': [], 'grund': None, 'app': False, 'normal': None}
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
            e['name'] = str(G.get('name') or i)[:80]
            sw = G.get('stellweg')
            sw = DING_VOR + i if sw in (None, '') else sw
            if not isinstance(sw, str) or not _ID.match(sw) or (sw.startswith(DING_VOR) and sw != DING_VOR + i):
                e['grund'] = e['grund'] or 'stellweg ungueltig'
                continue
            e['stellweg'] = sw
            if G.get('fassung') != GERAET_FASSUNG:
                e['grund'] = e['grund'] or 'Fassung nicht %s' % GERAET_FASSUNG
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
            gl, gg = _glieder(G)
            e['entities'] = sorted({z['entity_id'] for z in gl})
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
            for x_ in e['entities']:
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


def normal_lesen(s_):
    """RUECKZUG_V1: schalten.normal -> 'aus' (schalter) | 'basis' (zahl) | endliche Zahl (zahl) | None (unbekannt: kein Rueckzug ohne scharf)."""
    if not isinstance(s_, dict):
        return None
    n = s_.get('normal')
    if s_.get('art') == 'schalter':
        return 'aus' if n in (None, 'aus') else None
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
    lu = {'fassung': 'GERAET_V1', 'vorlage': 'luefter_abwaerme', 'name': 'Luefter', 'stellweg': None, 'ha_regel': ['automation.luefter_automat'],
          'schalten': {'art': 'schalter', 'kontakte': [{'id': 'luefter', 'entity': 'switch.luefter', 'ziel': None}], 'normal': 'aus', 'profil': None}}
    bad = {'fassung': 'GERAET_V1', 'name': 'Bad', 'ha_regel': ['automation.bad_hk'],
           'schalten': {'art': 'schalter', 'kontakte': [{'id': 'oben', 'entity': 'switch.bad_oben'}, {'id': 'unten', 'entity': 'switch.bad_unten'}],
                        'normal': 'aus', 'profil': None}}
    hk = {'fassung': 'GERAET_V1', 'name': 'Heizkurve', 'stellweg': 'heizkurve', 'ha_regel': ['automation.urlaub_haus_absenken'],
          'schalten': {'art': 'zahl', 'entity': 'input_number.hk_wunsch', 'bereich': [-100, 100], 'normal': 'basis', 'profil': None}}
    wp = {'fassung': 'GERAET_V1', 'name': 'WP', 'stellweg': 'sg_ready', 'ha_regel': ['automation.wp'],
          'schalten': {'art': 'schalter', 'kontakte': [{'id': 'sg4', 'entity': 'switch.sg4'}], 'normal': 'aus', 'profil': 'stiebel_wpm_sg4'}}
    d = {'standort': 'Test', 'dinge': [{'id': 'netz', 'art': 'netz'}, {'id': 'luefter', 'geraet': lu}, {'id': 'bad_hk', 'geraet': bad},
                                       {'id': 'haus', 'geraet': hk}, {'id': 'waermepumpe', 'geraet': wp}],
         'stellwege': {'ding_luefter': 'ha_profil', 'ding_bad_hk': 'ha_profil', 'heizkurve': 'ha_profil', 'sg_ready': 'eigen'},
         'nicht_scharf': {'ding_bad_hk': 'Test steht aus'}}
    k = {'geraete_vorlagen': {'luefter_abwaerme': {'rang': 40, 'schalten': {'normal': 'aus', 'art': 'zahl'}}}}
    return d, k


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
           == [('turn_on', None), ('turn_off', None)] and L['glieder'][0]['entity_id'] == 'switch.luefter')
        ck('Vorlage fuellt, das Geraet gewinnt (art schalter bleibt, rang aus der Vorlage zaehlt nicht fuer Glieder)', L['art'] == 'schalter')
        B = ge(T, 'bad_hk')
        ck('Bad: vier Glieder, nicht_scharf mit Grund (die Tabelle sperrt nicht, das tut die App)', len(B['glieder']) == 4 and B['nicht_scharf'] == 'Test steht aus' and B['app'])
        H = ge(T, 'haus')
        ck('Heizkurve: Katalog-Stellweg heizkurve, set_value value mit Bereich -100..100', H['stellweg'] == 'heizkurve' and H['glieder'] ==
           [{'domain': 'input_number', 'dienst': 'set_value', 'feld': 'value', 'entity_id': 'input_number.hk_wunsch', 'bereich': [-100.0, 100.0], 'kontakt': None}])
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
        d['dinge'][1]['geraet']['schalten']['kontakte'][0]['entity'] = 'light.luefter'
        ck('Kontakt an light.*: kein Glied', not ge(lauf(d), 'luefter')['app'])
        d = copy.deepcopy(d0)
        d['dinge'][3]['geraet']['schalten']['entity'] = 'switch.hk'
        ck('Zahl an switch.*: kein Glied', not ge(lauf(d), 'haus')['app'])
        d = copy.deepcopy(d0)
        del d['dinge'][3]['geraet']['schalten']['bereich']
        ck('Zahl ohne Bereich: kein Glied', not ge(lauf(d), 'haus')['app'] and 'bereich' in ge(lauf(d), 'haus')['grund'])
        ck('RUECKZUG_V1: normal je Geraet -- Schalter aus, Zahl basis', ge(T, 'luefter')['normal'] == 'aus' and ge(T, 'haus')['normal'] == 'basis')
        ck('RUECKZUG_V1: normal_lesen -- Zahl 0 -> 0.0, Zahl ohne normal/bool/nan/Text -> None, Schalter "an" -> None',
           normal_lesen({'art': 'zahl', 'normal': 0}) == 0.0 and normal_lesen({'art': 'zahl'}) is None and normal_lesen({'art': 'zahl', 'normal': True}) is None
           and normal_lesen({'art': 'zahl', 'normal': float('nan')}) is None and normal_lesen({'art': 'zahl', 'normal': 'aus'}) is None
           and normal_lesen({'art': 'schalter', 'normal': 'an'}) is None and normal_lesen({'art': 'schalter'}) == 'aus' and normal_lesen(None) is None)
        d = copy.deepcopy(d0)
        d['dinge'][3]['geraet']['schalten']['bereich'] = [5, 5]
        ck('Bereich lo == hi: kein Glied', not ge(lauf(d), 'haus')['app'])
        d = copy.deepcopy(d0)
        d['stellwege']['sg_ready'] = 'ha_profil'
        ck('Profil (WP) mit ha_profil: kein Glied, Grund Bau 1b', not ge(lauf(d), 'waermepumpe')['app'] and 'Bau 1b' in ge(lauf(d), 'waermepumpe')['grund'])
        # zwei Schreiber
        d = copy.deepcopy(d0)
        d['dinge'][2]['geraet']['schalten']['kontakte'][1]['entity'] = 'switch.luefter'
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
        d['dinge'][1]['geraet']['ha_regel'] = ['script.x']
        ck('ha_regel nicht automation.*: kein Glied', not ge(lauf(d), 'luefter')['app'])
        d = copy.deepcopy(d0)
        d['dinge'][1]['geraet']['fassung'] = 'GERAET_V0'
        ck('fremde Fassung: kein Glied', not ge(lauf(d), 'luefter')['app'])
        d = copy.deepcopy(d0)
        d['dinge'][1]['geraet']['vorlage'] = 'gibt_es_nicht'
        ck('unbekannte Vorlage: kein Glied', not ge(lauf(d), 'luefter')['app'])
        d = copy.deepcopy(d0)
        d['dinge'][1]['id'] = 'Luefter-1'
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
    ("                SW.get(e['stellweg']) == STELLER_APP)", "                True)", 'Steller nur woertlich ha_profil im Standort'),
    ("if not m or m.group(1) not in SCHALTER_DOMAINS:", "if not m:", 'Kontakte nur an switch.*'),
    ("    if not (isinstance(b, list) and len(b) == 2 and _zahl(b[0]) and _zahl(b[1]) and float(b[0]) < float(b[1])):", "    if False:", 'Zahl nur mit gueltigem Bereich'),
    ("            if len({id(e) for e in L}) > 1:", "            if len({id(e) for e in L}) > 2:", 'dieselbe Entity an zwei Geraeten'),
    ("            if len(L) > 1:\n                for e in L:\n                    e['grund'], e['glieder'] = 'zwei Geraete", "            if len(L) > 9:\n                for e in L:\n                    e['grund'], e['glieder'] = 'zwei Geraete", 'zwei Geraete an einem Stellweg'),
    ("                if raw == STELLER_APP and st_a != STELLER_APP:", "                if False:", 'basis.anlage muss ha_profil bestaetigen'),
    ("    if s.get('profil') not in (None, ''):", "    if False:", 'Profil gibt kein Glied'),
    ("                    e['grund'] = e['grund'] or 'Standort: Geraet %s: %s' % (i, str(x_)[:120])", "                    pass", 'Befund in basis.anlage.geraet sperrt das Geraet'),
    ("            if not stat.S_ISDIR(os.lstat(teil).st_mode):", "            if not os.path.isdir(teil):", 'Kanal: nie einem Ordner-Verweis folgen'),
    ("        return 'aus' if n in (None, 'aus') else None", "        return 'aus'", 'RUECKZUG_V1: Schalter-Normal nur aus'),
    ("        if isinstance(n, (int, float)) and not isinstance(n, bool) and math.isfinite(float(n)):", "        if isinstance(n, (int, float)):", 'RUECKZUG_V1: Zahl-Normal endlich, kein bool'),
]


def mutanten():
    """jede Regel absichtlich kaputt -> der Selbsttest muss rot werden (rc != 0)."""
    import subprocess
    import tempfile
    src = open(os.path.abspath(__file__), encoding='ascii').read()
    kopf = src[:src.index('MUTANTEN = [')]
    rot = schlecht = 0
    for alt, neu, was in MUTANTEN:
        if kopf.count(alt) != 1:
            print('  FEHL Mutant nicht eindeutig: %s' % was)
            schlecht += 1
            continue
        fd, p = tempfile.mkstemp(suffix='.py', prefix='mut_gt_')
        with os.fdopen(fd, 'w', encoding='ascii') as f:
            f.write(src.replace(alt, neu, 1))
        r = subprocess.run([sys.executable, '-B', p, '--selbsttest'], capture_output=True, text=True, timeout=120)
        os.remove(p)
        beisst = r.returncode != 0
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
