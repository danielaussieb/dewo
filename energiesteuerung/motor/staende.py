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
  Steller evcc      EVCC_STAND_V1 (STAENDE_V3), siehe unten. (V2: nicht gebaut, immer NICHT PRUEFBAR.)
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
EVCC_STAND_V1 (STAENDE_V3, 11.12.2026, Buendel e5912b, BAUPLAN par. 4 Nr. 5): fuer jeden Akku-Stellweg mit Steller evcc (Standort, nicht der Name)
misst der Motor GET /api/state der evcc (Adresse EVCC_URL, Umgebung vor ~/.wp_env; geprueft und gelesen mit basis/treiber_evcc.py: dieselbe
URL-Regel, dieselbe Anfrage http_std, dieselbe Modusliste modes_aus, dasselbe ABBILD). Merkmale: evcc.version, evcc.modi (gemeinsame Modi der
steuerbaren Batterien), evcc.modi.gebraucht (je Wort des Treibers ein Kandidat aus ABBILD in der Liste), evcc.felder (welche der EVCC_FELDER da
sind). Urteil (evcc_urteil): Fassung weder in EVCC_GEPRUEFT (die Fassungen, die der Pruefstand ein/claude/treiber_demo.py ganz bestanden hat)
noch gleich dem gelernten Stand (staende.json, nach bestandenem Stellweg-Test) -> UNBEKANNT 'Selbsttest: evcc X nicht geprueft'; ein Feld aus
EVCC_FELDER fehlt, ein Wort ohne Modus -> UNBEKANNT; beim gelernten Stand zaehlt dazu jede Abweichung wie bei den anderen Adaptern.
batteryModeExternal steht NICHT in EVCC_FELDER: es fehlt nach jedem evcc-Start, bis ein externer Modus gesetzt wurde (gemessen 11.12. an 0.319.0
und 0.320.0 --demo) -- es gilt ueber die Fassung als bekannt, nie ueber die Anwesenheit im Augenblick. Kein JSON, keine Batterie in /api/state
(evcc startet), keine steuerbare Batterie, evcc nicht erreichbar, keine Adresse: NICHT PRUEFBAR (nie aus; dreimal WARNUNG). VOLLSTAENDIG_V1
(Zweitpruefung 2): fehlt version, battery (mit Geraeten), batteryMode oder interval (EVCC_KERN), ist die Antwort unvollstaendig -> NICHT PRUEFBAR,
auch bei unbekannter Fassung; UNBEKANNT nur aus einer vollstaendigen Antwort (Fassung, weiteres Feld, Modus, gelernter Stand).
Nur Standardbibliothek; websocket (wie mitschnitt.py) nur im Live-Leser."""
import ast
import datetime   # GEN24_FELDER_V1
import json
import os
import re
import tempfile

VERSION = 'STAENDE_V3'   # EVCC_STAND_V1, VOLLSTAENDIG_V1 (V2: GEN24_FELDER_V1, e3312e; V1: SELBSTTEST_GERAETE_V1, e3212c)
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
EVCC_GEPRUEFT = ('0.319.0', '0.320.0')   # EVCC_STAND_V1: ein/claude/treiber_demo.py TREIBER_DEMO_V4 mit TREIBER_EVCC_V4 50 ok / 0 FEHL (11.12.;
#   0.320.0: halten heisst holddischarge, der Treiber waehlt es aus modes)
EVCC_FELDER = ('batteryMode', 'battery', 'interval', 'optimizer', 'optimizerAutomatic', 'batteryDischargeControl', 'version')   # EVCC_STAND_V1
EVCC_NACH_START = ('batteryModeExternal',)   # EVCC_STAND_V1: fehlt nach jedem evcc-Start -- bekannt ueber die Fassung, nie geprueft
EVCC_KERN = ('version', 'battery', 'batteryMode', 'interval')   # VOLLSTAENDIG_V1: fehlt eines, ist die Antwort unvollstaendig (NICHT PRUEFBAR)
MODI_GUT = 'alle Modi da'   # EVCC_STAND_V1
EVCC_PRE = 'evcc.'   # EVCC_STAND_V1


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


def messen_evcc(st, modes_aus, abbild):   # EVCC_STAND_V1
    """st = /api/state (dict), modes_aus/abbild aus basis/treiber_evcc.py -> {merkmal: wert}; kein JSON-Objekt: NICHT PRUEFBAR. Wirft sonst nie:
    was fehlt, steht als None im Merkmal (das Urteil entscheidet)."""
    if not isinstance(st, dict):
        raise NichtPruefbar('evcc: /api/state ist kein JSON-Objekt')
    bat = st.get('battery')
    devs = bat.get('devices') if isinstance(bat, dict) else None
    modi = None
    if isinstance(devs, list) and devs:
        modi, _g = modes_aus(st)
    v = st.get('version')
    m = {EVCC_PRE + 'version': None if v is None else str(v)[:40],
         EVCC_PRE + 'modi': None if modi is None else sorted(modi),
         EVCC_PRE + 'felder': sorted(f for f in EVCC_FELDER if f in st)}
    fehlt = []
    if modi is not None:
        for wort, kand in abbild:
            if not any(k in modi for k in kand):
                fehlt.append('%s (%s)' % (wort, '|'.join(kand)))
    m[EVCC_PRE + 'modi.gebraucht'] = None if modi is None else (MODI_GUT if not fehlt else 'fehlt: ' + ', '.join(fehlt))
    m[EVCC_PRE + 'batterie'] = 'keine' if not (isinstance(devs, list) and devs) else ('steuerbar' if modi is not None else 'nicht steuerbar')
    return m


def evcc_urteil(gem, gelernt_n, geprueft=None):   # EVCC_STAND_V1
    """-> (abweichungen [(merkmal, alt, neu)], grund) -- ([], '') = OK. VOLLSTAENDIG_V1 (Zweitpruefung 2): eine unvollstaendige Antwort (version,
    battery mit Geraeten, batteryMode oder interval fehlt -- evcc startet) ist NICHT PRUEFBAR, nie UNBEKANNT; UNBEKANNT nur aus einer vollstaendigen
    Antwort. Reihenfolge: Vollstaendigkeit, Fassung, steuerbare Batterie, weitere Felder, Modi, gelernter Stand."""
    geprueft = EVCC_GEPRUEFT if geprueft is None else geprueft
    v = gem.get(EVCC_PRE + 'version')
    gl = gelernt_n if isinstance(gelernt_n, dict) and gelernt_n.get(EVCC_PRE + 'version') is not None else None
    unvollstaendig = [f for f in EVCC_KERN if (f == 'battery' and gem.get(EVCC_PRE + 'batterie') == 'keine') or (f == 'version' and v is None)
                      or (f not in ('battery', 'version') and f not in (gem.get(EVCC_PRE + 'felder') or []))]   # VOLLSTAENDIG_V1
    if unvollstaendig:
        raise NichtPruefbar('evcc-Antwort unvollstaendig (fehlt: %s) -- evcc startet?' % ', '.join(unvollstaendig))
    if v not in geprueft and (gl is None or gl.get(EVCC_PRE + 'version') != v):
        alt = gl.get(EVCC_PRE + 'version') if gl else ', '.join(geprueft) or 'keine'
        return [(EVCC_PRE + 'version', alt, v)], '%s evcc %s nicht geprueft' % (GRUND_ANFANG, 'ohne Fassung' if v is None else v)
    if gem.get(EVCC_PRE + 'batterie') != 'steuerbar':
        raise NichtPruefbar('evcc %s: keine steuerbare Batterie (der Treiber stellt dann nicht)' % v)
    fehlt = [f for f in EVCC_FELDER if f not in (gem.get(EVCC_PRE + 'felder') or [])]
    if fehlt:
        return [(EVCC_PRE + 'felder', list(EVCC_FELDER), gem.get(EVCC_PRE + 'felder'))], '%s evcc %s Feld fehlt: %s' % (GRUND_ANFANG, v, ', '.join(fehlt))
    g = gem.get(EVCC_PRE + 'modi.gebraucht')
    if g != MODI_GUT:
        return [(EVCC_PRE + 'modi.gebraucht', MODI_GUT, g)], '%s evcc %s Modus %s (evcc nennt %s)' % (
            GRUND_ANFANG, v, str(g), ', '.join(gem.get(EVCC_PRE + 'modi') or []) or 'keinen')
    if v not in geprueft:
        ab = vergleichen(gl, gem)
        if ab:
            return ab, grund(ab[0])
    return [], ''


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


# -- EVCC_STAND_V1: Mutanten (die Schutzpruefung ausgeschaltet) und Selbsttest der reinen Teile; der Motor prueft den Weg bis 'aus' (motor.py)
MUTANTEN = (('Vergleich aus', "    if v not in geprueft and (gl is None or gl.get(EVCC_PRE + 'version') != v):\n", "    if False:\n"),
            ('Liste leer', "EVCC_GEPRUEFT" " = (", "EVCC_GEPRUEFT" " = () and ("),   # getrennte Literale: die Stelle steht so nur einmal in der Datei
            ('Modus-Pruefung aus', "    if g != MODI_GUT:\n", "    if False:\n"),
            ('Feld-Pruefung aus', "    if fehlt:\n        return [(EVCC_PRE + 'felder'", "    if False:\n        return [(EVCC_PRE + 'felder'"),
            ('gelernter Vergleich aus', "        ab = vergleichen(gl, gem)\n", "        ab = []\n"),
            ('Vollstaendigkeit aus', "    if unvollstaendig:\n        raise NichtPruefbar(", "    if False:\n        raise NichtPruefbar("),
            ('batteryModeExternal als gebrauchtes Feld', "'batteryDischargeControl', 'version'" ")   # EVCC_STAND_V1\n",
             "'batteryDischargeControl', 'version', 'batteryModeExternal')\n"))


def mutant_laden(name):   # EVCC_STAND_V1: -> Modul aus dieser Datei mit genau einer Ersetzung (wirft, wenn die Stelle nicht genau einmal da ist)
    import types
    q = open(os.path.abspath(__file__), encoding='ascii').read()
    alt, neu = [(a, n) for x, a, n in MUTANTEN if x == name][0]
    if q.count(alt) != 1:
        raise ValueError('Mutant %s: Stelle %d-mal' % (name, q.count(alt)))
    mod = types.ModuleType('staende_mutant')
    mod.__file__ = os.path.abspath(__file__)
    exec(compile(q.replace(alt, neu), 'staende_mutant', 'exec'), mod.__dict__)
    return mod


MODI_0320 = ('normal', 'holddischarge', 'charge', 'holdcharge')   # EVCC_STAND_V1: gemessen 11.12. an 0.320.0 --demo


def evcc_attrappe(version='0.319.0', modi=('normal', 'hold', 'charge', 'holdcharge'), ext=None, ohne=(), batterie=True):   # EVCC_STAND_V1
    """/api/state wie evcc 0.319.0 --demo nach dem Start (gemessen 11.12.: batteryModeExternal fehlt, bis ein externer Modus gesetzt wurde)"""
    st = {'version': version, 'interval': 3, 'batteryMode': 'unknown', 'optimizer': False, 'optimizerAutomatic': 'off',
          'batteryDischargeControl': False, 'battery': {'power': 0, 'soc': 50, 'devices': [{'controllable': True, 'modes': list(modi)}]}}
    if ext is not None:
        st['batteryModeExternal'] = ext
    if not batterie:
        st.pop('battery')
    for f in ohne:
        st.pop(f, None)
    return st


def evcc_proben(S, te_):   # EVCC_STAND_V1: -> [(probe, ok)] an Modul S (0.321.0 = eine Fassung, die keiner geprueft hat)
    def urteil(st, gl=None):
        try:
            ab, g = S.evcc_urteil(S.messen_evcc(st, te_.modes_aus, te_.ABBILD), gl)
            return ('UNBEKANNT' if ab else 'OK'), g
        except S.NichtPruefbar as e:
            return 'NICHT PRUEFBAR', str(e)
        except Exception as e:   # im Motor: 'nicht lesbar' = NICHT PRUEFBAR, nie aus -- also rot, nicht wirft
            return 'FEHLER', '%s: %s' % (type(e).__name__, str(e)[:60])
    gl = S.messen_evcc(evcc_attrappe('0.321.0'), te_.modes_aus, te_.ABBILD)
    return [('(i) gepruefte Fassung 0.319.0 nach dem Start (batteryModeExternal fehlt) -> OK', urteil(evcc_attrappe()) == ('OK', '')),
            ('(i) gepruefte Fassung mit externem Modus hold -> OK', urteil(evcc_attrappe(ext='hold')) == ('OK', '')),
            ('(i) gepruefte Fassung 0.320.0 (Modi wie 0.320.0 --demo, halten = holddischarge) -> OK',
             urteil(evcc_attrappe('0.320.0', modi=MODI_0320)) == ('OK', '')),
            ('(ii) 0.321.0 ohne gelernten Stand -> UNBEKANNT nicht geprueft',
             urteil(evcc_attrappe('0.321.0')) == ('UNBEKANNT', 'Selbsttest: evcc 0.321.0 nicht geprueft')),
            ('(ii) ohne Fassung (unvollstaendig) -> NICHT PRUEFBAR', urteil(evcc_attrappe(ohne=('version',)))[0] == 'NICHT PRUEFBAR'),
            ('VOLLSTAENDIG_V1 leere Antwort {} -> NICHT PRUEFBAR', urteil({})[0] == 'NICHT PRUEFBAR'),
            ('VOLLSTAENDIG_V1 ohne batteryMode / ohne interval -> NICHT PRUEFBAR', urteil(evcc_attrappe(ohne=('batteryMode',)))[0] == 'NICHT PRUEFBAR'
             and urteil(evcc_attrappe(ohne=('interval',)))[0] == 'NICHT PRUEFBAR'),
            ('VOLLSTAENDIG_V1 vollstaendig mit 0.321.0 -> UNBEKANNT', urteil(evcc_attrappe('0.321.0'))[0] == 'UNBEKANNT'),
            ('(iii) Modus hold fehlt -> UNBEKANNT', urteil(evcc_attrappe(modi=('normal', 'charge'))) ==
             ('UNBEKANNT', 'Selbsttest: evcc 0.319.0 Modus fehlt: halten (hold|holddischarge) (evcc nennt charge, normal)')),
            ('(iii) Modus normal fehlt -> UNBEKANNT', urteil(evcc_attrappe(modi=('hold', 'charge')))[0] == 'UNBEKANNT'),
            ('(iii) Feld optimizer fehlt -> UNBEKANNT', urteil(evcc_attrappe(ohne=('optimizer',))) ==
             ('UNBEKANNT', 'Selbsttest: evcc 0.319.0 Feld fehlt: optimizer')),
            ('(iv) 0.321.0 gelernt -> OK, auch nach dem Start', urteil(evcc_attrappe('0.321.0'), gl) == ('OK', '')
             and urteil(evcc_attrappe('0.321.0', ext='unknown'), gl) == ('OK', '')),
            ('(iv) gelernt 0.321.0, Modi anders -> UNBEKANNT', urteil(evcc_attrappe('0.321.0', modi=('normal', 'hold')), gl)[0] == 'UNBEKANNT'),
            ('(iv) gelernt 0.321.0, heute 0.321.1 -> UNBEKANNT', urteil(evcc_attrappe('0.321.1'), gl) ==
             ('UNBEKANNT', 'Selbsttest: evcc 0.321.1 nicht geprueft')),
            ('Neustart: bekannte Fassung ohne Batterie -> NICHT PRUEFBAR', urteil(evcc_attrappe(batterie=False))[0] == 'NICHT PRUEFBAR'),
            ('unbekannte Fassung ohne Batterie (unvollstaendig) -> NICHT PRUEFBAR', urteil(evcc_attrappe('0.321.0', batterie=False))[0] == 'NICHT PRUEFBAR'),
            ('keine steuerbare Batterie -> NICHT PRUEFBAR', urteil(dict(evcc_attrappe(), battery={'devices': [{'controllable': False}]}))[0] == 'NICHT PRUEFBAR')]


def selbsttest():   # EVCC_STAND_V1
    import sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from basis import treiber_evcc as te_
    ok, fehl = 0, 0
    for t, b in evcc_proben(sys.modules[__name__], te_):
        print('%s %s' % ('ok  ' if b else 'FEHL', t))
        ok, fehl = ok + bool(b), fehl + (not b)
    rot = 0
    for name, _a, _n in MUTANTEN:
        try:
            r = [t for t, b in evcc_proben(mutant_laden(name), te_) if not b]
        except Exception as e:
            r = ['wirft %s' % type(e).__name__]
        rot += bool(r)
        print('%s Mutant %s -> %s' % ('ok  ' if r else 'FEHL', name, ('rot: ' + r[0][:70]) if r else 'GRUEN (die Pruefung wirkt nicht)'))
        ok, fehl = ok + bool(r), fehl + (not r)
    print('Mutanten %d rot / %d' % (rot, len(MUTANTEN)))
    print('STAENDE_SELBSTTEST %d ok / %d FEHL' % (ok, fehl))
    return 0 if not fehl else 1


if __name__ == '__main__':
    import sys
    if '--selbsttest' in sys.argv:
        sys.exit(selbsttest())
    print(__doc__)
