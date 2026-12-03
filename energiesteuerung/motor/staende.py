# -*- coding: ascii -*-
"""motor/staende.py -- STAENDE_V1 / SELBSTTEST_GERAETE_V1 (01.12.2026, S4B2 B5, Buendel e3212c): der Selbsttest des Motors gegen
Schnittstellen-Brueche. Je Akku-Stellweg die Staende, die sein Schreibweg braucht, gemessen und mit der gelernten Liste ~/motor/staende.json
verglichen. Welcher Weg gilt, sagt der Katalog (stellwege.<n>.adapter), nie der Name:
  adapter d2        die Stellglieder des EcoFlow-Managers ueber ihre Rollen (d2.modus, d2.last_w, d2.ladegrenze; basis.anlage.ent): Integration der
                    Stellglied-Entity (HA WebSocket config/entity_registry/get -> platform), deren Version (manifest/get), je Stellglied da/fehlt und
                    Einheit, und ob die Optionsliste der Betriebsart jedes Wort enthaelt, das der Manager schreibt (ecoflow_ost_manager.py MODES,
                    VERT_AUFTRAG, FAILSAFE per Syntaxbaum gelesen).
  adapter hausakku  was der Gen24 ueber seine lokale Schnittstelle als Firmware meldet: GET <pfad> ohne Anmeldung (wie byd_fronius_poll), unter
                    ~/gen24.lock, das Feld aus ~/motor/motor.json "gen24_version": {"pfad": "/components/readable", "feld": "a.b.c"}. Ohne
                    Eintrag: NICHT PRUEFBAR (das Feld ist bei Claude nicht gemessen -- 'motor.py --gen24-felder' zeigt die Kandidaten live).
  Steller evcc      nicht gebaut (am Referenzstandort nicht): NICHT PRUEFBAR. [BEREINIGT_V1]
GEN24_FELDER_V1 (STAENDE_V2, 01.12.2026, Buendel e3312e): adapter hausakku prueft immer die Feldnamen-Menge (nie Werte) der zwei
Schreib-Schnittstellen des Gen24 (/api/config/batteries, /api/config/timeofuse) aus ~/motor/lauf/gen24_felder.json -- die Datei schreibt
gen24_config_poll.py (GEN24_CONFIG_POLL_V3, taeglich 06:20 unter ~/gen24.lock, in derselben Sitzung wie bisher); der Motor fragt den Gen24 dafuer
nie selbst. Datei fehlt, unlesbar, aelter als 26 h, Zeitstempel in der Zukunft, ein Teil nicht gelesen: NICHT PRUEFBAR. Merkmale
gen24.felder.batteries / gen24.felder.timeofuse = sortierte Namensliste; ein Name dazu oder weg: UNBEKANNT (Grund nennt die Namen). Unter einer
leeren Liste ([leer]) sind die Elementnamen nicht sichtbar -- sie zaehlen dann auf keiner Seite. Das Firmware-Feld (gen24_version) bleibt
zusaetzlich, nur mit Eintrag in motor.json. staende.json bleibt FASSUNG STAENDE_V1 (eine Liste ist ein gueltiger Wert).
Ergebnis je Stellweg: OK (alles wie gelernt) | UNBEKANNT (ein Merkmal anders, fehlt, oder ein gebrauchtes Wort fehlt in der Optionsliste) |
NICHT PRUEFBAR (Netz/HA/Gen24 antwortet nicht, unavailable, nicht gelernt) | NICHT EINGERICHTET (ohne motor.json gen24_version: kein
Abschalten, keine WARNUNG -- 'Gen24-Version nicht eingerichtet') -- nur UNBEKANNT schaltet ab (motor.py).
Nur Standardbibliothek; websocket (wie mitschnitt.py) nur im Live-Leser."""
import ast
import datetime   # GEN24_FELDER_V1
import json
import os
import re
import tempfile

VERSION = 'STAENDE_V2'   # GEN24_FELDER_V1 (V1: SELBSTTEST_GERAETE_V1, e3212c)
FASSUNG = 'STAENDE_V1'   # die Datei staende.json (unveraendert in V2)
DATEI = 'staende.json'
D2_ROLLEN = (('modus', 'd2.modus'), ('abgabe', 'd2.last_w'), ('ladegrenze', 'd2.ladegrenze'))
WOERTER_NAMEN = ('MODES', 'VERT_AUFTRAG', 'FAILSAFE')
OPTIONEN_GUT = 'alle Woerter da'
GRUND_ANFANG = 'Selbsttest:'
NICHT_PRUEFBAR_FOLGE = 3
FELDER_DATEI = 'gen24_felder.json'   # GEN24_FELDER_V1: ~/motor/lauf/, von gen24_config_poll.py
FELDER_FASSUNG = 'GEN24_FELDER_V1'   # GEN24_FELDER_V1
FELDER_TEILE = ('batteries', 'timeofuse')   # GEN24_FELDER_V1: /api/config/<teil>
FELDER_MERKMAL = 'gen24.felder.'   # GEN24_FELDER_V1
FELDER_ALTER_S = 26 * 3600   # GEN24_FELDER_V1: taeglich 06:20 gelesen, der Selbsttest 03:17 sieht sie ~21 h alt
FELDER_ZUKUNFT_S = 600   # GEN24_FELDER_V1
LEER = '[leer]'   # GEN24_FELDER_V1: so steht eine leere Liste in der Namensliste (eine volle: '[]')


class NichtPruefbar(Exception):
    pass


class NichtEingerichtet(NichtPruefbar):   # das Merkmal ist an diesem Standort nicht eingerichtet: still (keine WARNUNG)
    pass


def manager_woerter(pfad):
    """die Options-Woerter, die ecoflow_ost_manager.py schreibt (Zeichenketten in MODES, VERT_AUFTRAG, FAILSAFE) -> sortierte Liste"""
    try:
        t = ast.parse(open(pfad, encoding='utf-8').read())
    except (OSError, SyntaxError, ValueError) as e:
        raise NichtPruefbar('Manager nicht lesbar (%s)' % type(e).__name__)
    w = set()
    for k in t.body:
        if isinstance(k, ast.Assign) and any(isinstance(x, ast.Name) and x.id in WOERTER_NAMEN for x in k.targets):
            for c in ast.walk(k.value):
                if isinstance(c, ast.Constant) and isinstance(c.value, str) and (not isinstance(k.value, ast.Dict) or c in k.value.values):
                    w.add(c.value)
    if not w:
        raise NichtPruefbar('keine Options-Woerter im Manager gefunden')
    return sorted(w)


def messen_d2(ha, ent, woerter):
    """ha: zustand(eid) -> dict | None (fehlt), registry(eid) -> dict | None, manifest(domain) -> dict | None; Transportfehler werfen.
    ent(rolle) -> entity_id oder wirft (Rolle fehlt am Standort). -> {merkmal: wert}. Nachbesserung (Zweitpruefer e3212c): JEDER Lesefehler -- ent()
    wirft, Registry/Manifest ohne Antwort (nicht gefunden), Entity fehlt, unavailable/unknown, keine Optionsliste -- ist NICHT PRUEFBAR, nie
    UNBEKANNT; UNBEKANNT nur aus einem gelesenen Wert (Version, Einheit, Wort fehlt in einer gelesenen Optionsliste)."""
    m, eids = {}, {}
    for r, rolle in D2_ROLLEN:
        try:
            eids[r] = ent(rolle)
        except Exception as e:
            raise NichtPruefbar('Rolle %s nicht lesbar (%s)' % (rolle, type(e).__name__))
    reg = ha.registry(eids['modus'])
    if not isinstance(reg, dict) or not isinstance(reg.get('platform'), str):
        raise NichtPruefbar('%s nicht in der Entity-Registry' % eids['modus'])
    m['integration'] = reg['platform']
    man = ha.manifest(reg['platform'])
    if not isinstance(man, dict):
        raise NichtPruefbar('manifest/get %s ohne Antwort' % reg['platform'])
    m['integration_version'] = man.get('version')   # eine Kern-Integration ohne Version: None (gelesen)
    for r, _rolle in D2_ROLLEN:
        z = ha.zustand(eids[r])
        if not isinstance(z, dict):
            raise NichtPruefbar('%s fehlt in HA (in diesem Lauf)' % eids[r])
        if str(z.get('state')) in ('unavailable', 'unknown'):
            raise NichtPruefbar('%s ist %s' % (eids[r], z.get('state')))
        a = z.get('attributes') if isinstance(z.get('attributes'), dict) else {}
        if r == 'modus':
            if not isinstance(a.get('options'), list):
                raise NichtPruefbar('%s ohne Optionsliste' % eids[r])
            fehlt = [x for x in woerter if x not in a['options']]
            m['modus.optionen'] = OPTIONEN_GUT if not fehlt else 'fehlt: %s' % ', '.join(fehlt)
        else:
            m['%s.einheit' % r] = a.get('unit_of_measurement')
    return m


def feld(j, pfad):
    """'a.b.c' in verschachteltem JSON -> Wert oder KeyError"""
    o = j
    for t in pfad.split('.'):
        if isinstance(o, list) and t.isdigit():
            o = o[int(t)]
        elif isinstance(o, dict) and t in o:
            o = o[t]
        else:
            raise KeyError(t)
    return o


def messen_gen24(hole, cfg):
    """hole(pfad) -> JSON (wirft bei Netz-/HTTP-Fehler); cfg = motor.json gen24_version {pfad, feld} -> {'gen24.firmware': wert | None}"""
    if not (isinstance(cfg, dict) and isinstance(cfg.get('pfad'), str) and isinstance(cfg.get('feld'), str)):
        raise NichtEingerichtet('Gen24-Version nicht eingerichtet (motor.json gen24_version; motor.py --gen24-felder zeigt das Feld)')
    j = hole(cfg['pfad'])
    try:
        v = feld(j, cfg['feld'])
    except (KeyError, IndexError):
        v = None
    return {'gen24.firmware': None if v is None else str(v)[:80]}


def messen_gen24_felder(pfad, jetzt):   # GEN24_FELDER_V1
    """die Datei von gen24_config_poll.py -> {'gen24.felder.<teil>': [namen]}; jeder Mangel an der Datei NICHT PRUEFBAR (nie UNBEKANNT)"""
    try:
        with open(pfad, encoding='utf-8') as f:
            d = json.load(f)
    except FileNotFoundError:
        raise NichtPruefbar('Gen24-Felder: Datei fehlt (gen24_config_poll 06:20 noch nicht gelaufen)')
    except (OSError, ValueError) as e:
        raise NichtPruefbar('Gen24-Felder: Datei unlesbar (%s)' % type(e).__name__)
    if not isinstance(d, dict) or d.get('fassung') != FELDER_FASSUNG or not isinstance(d.get('pfade'), dict):
        raise NichtPruefbar('Gen24-Felder: Datei unlesbar (Fassung)')
    try:
        u = datetime.datetime.fromisoformat(str(d.get('um')))
        if u.tzinfo is None:
            raise ValueError('ohne Zone')
        alter = jetzt - u.timestamp()
    except (TypeError, ValueError):
        raise NichtPruefbar('Gen24-Felder: Datei ohne lesbaren Zeitstempel')
    if alter > FELDER_ALTER_S:
        raise NichtPruefbar('Gen24-Felder %.0f h alt (Grenze %d h)' % (alter / 3600.0, FELDER_ALTER_S // 3600))
    if alter < -FELDER_ZUKUNFT_S:
        raise NichtPruefbar('Gen24-Felder: Zeitstempel in der Zukunft')
    m = {}
    for t in FELDER_TEILE:
        e = d['pfade'].get(t)
        if not isinstance(e, dict):
            raise NichtPruefbar('Gen24-Felder: %s fehlt in der Datei' % t)
        f = e.get('felder')
        if e.get('fehler') is not None or not isinstance(f, list) or not f or not all(isinstance(x, str) for x in f):
            raise NichtPruefbar('Gen24-Felder: %s nicht gelesen (%s)' % (t, str(e.get('fehler') or 'ohne Felder')[:60]))
        m[FELDER_MERKMAL + t] = sorted(set(f))
    return m


def messen_hausakku(datei, jetzt, hole, cfg):   # GEN24_FELDER_V1
    """adapter hausakku: die Feldnamen aus der Datei, dazu -- nur mit motor.json gen24_version -- das Firmware-Feld (GET am Gen24)"""
    m = messen_gen24_felder(datei, jetzt)
    if cfg is None:
        return m
    try:
        m.update(messen_gen24(hole, cfg))
    except NichtEingerichtet as e:   # ein Eintrag, der nicht passt, verdeckt nie die Feldpruefung
        raise NichtPruefbar('motor.json gen24_version unlesbar (%s)' % str(e)[:80])
    return m


def felder_diff(alt, neu):   # GEN24_FELDER_V1
    """-> (dazu, weg) zweier Namenslisten. Ist eine Liste auf einer Seite leer ('X[leer]'), zaehlen die Namen ihrer Elemente ('X[].') auf
    keiner Seite (dort nicht sichtbar); 'X[leer]' und 'X[]' sind derselbe Name."""
    leer = set(x[:-len(LEER)] for x in list(alt) + list(neu) if x.endswith(LEER))

    def norm(menge):
        o = set()
        for x in menge:
            if x.endswith(LEER):
                o.add(x[:-len(LEER)] + '[]')
            elif not any(x.startswith(L + '[].') for L in leer):
                o.add(x)
        return o
    a, n = norm(alt), norm(neu)
    return sorted(n - a), sorted(a - n)


def _namen(liste, platz):   # GEN24_FELDER_V1: Namen bis platz Zeichen (der erste immer, gekuerzt), der Rest gezaehlt
    o = ''
    for i, x in enumerate(liste):
        if not o:
            o = x[:platz]
        elif len(o) + 2 + len(x) > platz:
            return o + ' +%d' % (len(liste) - i)
        else:
            o += ', ' + x
    return o


def vergleichen(gelernt, gemessen):
    """-> [(merkmal, alt, neu)] -- jedes gelernte Merkmal, das anders ist oder fehlt; eine Optionsliste ohne ein gebrauchtes Wort immer.
    GEN24_FELDER_V1: zwei Namenslisten sind gleich, wenn felder_diff nichts findet."""
    aus = [(k, v, gemessen.get(k)) for k, v in sorted(gelernt.items()) if gemessen.get(k, '#fehlt') != v]
    aus = [a for a in aus if not (isinstance(a[1], list) and isinstance(a[2], list) and felder_diff(a[1], a[2]) == ([], []))]   # GEN24_FELDER_V1
    o = gemessen.get('modus.optionen')
    if o is not None and o != OPTIONEN_GUT and 'modus.optionen' not in [a[0] for a in aus]:
        aus.append(('modus.optionen', OPTIONEN_GUT, o))
    return aus


def grund(diff):
    k, alt, neu = diff
    if isinstance(alt, list) and isinstance(neu, list):   # GEN24_FELDER_V1: welche Namen dazu/weg
        dazu, weg = felder_diff(alt, neu)
        t2 = '; '.join(x for x in (('dazu: ' + _namen(dazu, 40)) if dazu else '', ('weg: ' + _namen(weg, 40)) if weg else '') if x)   # hoechstens 160
        return '%s %s %s (unbekannt)' % (GRUND_ANFANG, k, t2)
    t = lambda x: 'fehlt' if x is None else ('%d Felder' % len(x) if isinstance(x, list) else str(x)[:40])   # GEN24_FELDER_V1: Liste gezaehlt
    return '%s %s %s -> %s (unbekannt)' % (GRUND_ANFANG, k, t(alt), t(neu))


def lesen(ort):
    """~/motor/staende.json -> {stellweg: {merkmal: wert}} oder None (fehlt/kaputt)"""
    try:
        with open(os.path.join(ort, DATEI), encoding='utf-8') as f:
            d = json.load(f)
    except (OSError, ValueError):
        return None
    if not isinstance(d, dict) or d.get('fassung') != FASSUNG or not isinstance(d.get('stellwege'), dict):
        return None
    return {k: v for k, v in d['stellwege'].items() if isinstance(v, dict)}


def schreiben(ort, stellwege, um):
    p = os.path.join(ort, DATEI)
    fd, tmp = tempfile.mkstemp(prefix='.staende.', suffix='.neu', dir=ort)
    try:
        os.fchmod(fd, 0o644)
        with os.fdopen(fd, 'w', encoding='ascii') as f:
            json.dump({'fassung': FASSUNG, 'um': um, 'stellwege': stellwege}, f, ensure_ascii=True, indent=1, sort_keys=True)
            f.write('\n')
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, p)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def kandidaten(j, muster=re.compile(r'version|firmware|revision|^sw|_sw', re.I), pfad=''):
    """fuer --gen24-felder: alle Pfade, deren Schluessel nach Version/Firmware aussehen -> [(pfad, wert)]"""
    aus = []
    if isinstance(j, dict):
        for k, v in j.items():
            p = (pfad + '.' + str(k)) if pfad else str(k)
            if muster.search(str(k)) and not isinstance(v, (dict, list)):
                aus.append((p, v))
            aus += kandidaten(v, muster, p)
    elif isinstance(j, list):
        for i, v in enumerate(j[:50]):
            aus += kandidaten(v, muster, '%s.%d' % (pfad, i))
    return aus


class HaLeser:
    """live: REST fuer Zustaende (basis.ha), WebSocket (wie mitschnitt.py) fuer Entity-Registry und manifest/get"""
    def __init__(self, home, ha_mod, zugang_mod, zeit=15):
        self.url, self._tok = zugang_mod.ha_zugang(pfad=os.path.join(home, '.wp_env'))
        self.rest = ha_mod.HA(self.url, self._tok, timeout=zeit)
        self.zeit, self.ws, self.n = zeit, None, 0

    def __repr__(self):
        return 'HaLeser(%s)' % self.url   # nie das Token

    def _frage(self, msg):
        if self.ws is None:
            import websocket
            self.ws = websocket.create_connection(self.url.replace('http', 'ws', 1) + '/api/websocket', timeout=self.zeit)
            if json.loads(self.ws.recv()).get('type') != 'auth_required':
                raise RuntimeError('HA: kein auth_required')
            self.ws.send(json.dumps({'type': 'auth', 'access_token': self._tok}))
            if json.loads(self.ws.recv()).get('type') != 'auth_ok':
                raise RuntimeError('HA: Anmeldung abgelehnt')
        self.n += 1
        self.ws.send(json.dumps(dict(msg, id=self.n)))
        while True:
            m = json.loads(self.ws.recv())
            if m.get('id') == self.n and m.get('type') == 'result':
                return m

    def zustand(self, eid):
        return self.rest.zustand(eid)

    def registry(self, eid):
        m = self._frage({'type': 'config/entity_registry/get', 'entity_id': eid})
        if not m.get('success'):
            if (m.get('error') or {}).get('code') == 'not_found':
                return None
            raise RuntimeError('entity_registry/get: %s' % (m.get('error') or {}).get('code'))
        return m.get('result')

    def manifest(self, domain):
        m = self._frage({'type': 'manifest/get', 'integration': domain})
        if not m.get('success'):
            if (m.get('error') or {}).get('code') == 'not_found':
                return None
            raise RuntimeError('manifest/get: %s' % (m.get('error') or {}).get('code'))
        return m.get('result')

    def zu(self):
        try:
            if self.ws is not None:
                self.ws.close()
        except Exception:
            pass
