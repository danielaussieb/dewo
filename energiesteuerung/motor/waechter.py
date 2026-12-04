# -*- coding: ascii -*-
"""waechter.py -- WAECHTER_V2 (03.12.2026, Buendel e3512c): die Regel wp_sperre (SYSCHECK_V72 WP_ANHALTEN_V1, Schalter wp_sperre_v1) portiert --
eine unlesbare Sperr-Datei der Waermepumpe ist ein Befund, wenn der frische LXC-Zeuge (Attribut wp_sperre, platte.py PLATTE_V11) sie meldet;
angehalten und heil ist still. Die Dateiform bleibt WAECHTER_V1 (DATEI_FASSUNG: der Motor, die App-Probe und der Vorlauf lesen sie;
erster_lauf und Folgen laufen weiter), die Code-Fassung steht im neuen Feld code und in der Log-Zeile. Rueckweg: ein --zurueck e3512c.
V1 (01.12.2026, Bauplan S8 Teil 1, Buendel e3312d): der Waechter im Motor, lesend und parallel zum YAML.

Die Befund-Regeln des HA-Pakets systemcheck.yaml (SYSTEMCHECK_V71) Regel fuer Regel als Python. Teil 1 meldet NICHTS, loest nichts ab
und schreibt nichts an HA oder an Geraete: er liest alle Zustaende (GET /api/states, Zugang aus der Umgebung bzw. ~/.wp_env ueber
basis.zugang -- nie ein Token in Code, Log oder Ausgabe), rechnet die portierten Regeln (Gruppe A, siehe SCHNITT) und vergleicht sie
mit dem Attribut befunde des Systemcheck-Sensors (Name aus der Tabelle): je Regel gleich/anders/offen. Ergebnis atomar nach ~/motor/lauf/waechter.json;
der Motor zeigt es unter GET /api/v1/waechter (MOTOR_V6, WAECHTER_KANAL_V1). Abnahme spaeter: eine Woche gleich.

Namen: Rollen statt Namen. Ein Eingang ist ein Katalog-Schluessel (basis.anlage.ent()/liste(): Rolle, eigen, ableitung) oder ein
Schluessel der Standort-Tabelle ~/motor/waechter_namen.json (WAECHTER_NAMEN_V1; Standort-Datei wie anlage.json, nie im Repository):
dort stehen die Namen, die der Katalog (noch) nicht kennt, Beschriftungen und Text-Bausteine des Standorts. Dieser Code traegt keinen
Entity-Namen eines Standorts. Fehlt ein Name in der Tabelle oder eine Rolle am Standort, ist die Regel "nicht pruefbar: nicht da" --
nie "tot". Ein toter Wert ist nie 0.

Texte: wortgleich zum YAML (ASCII wie dort), verglichen nach derselben Wortliste wie das Attribut befunde (WORTE) und mit Ziffern als #
(eine Minute Versatz zwischen YAML-Takt und Waechter-Takt aendert nur Zahlen). YAML-Texte werden den Regeln per Muster zugeordnet.
Filter HA-treu: float/int/round/as_timestamp/timestamp_custom wie homeassistant.helpers.template (2026.11).

Aufrufe (Interpreter ~/wp/bin/python -B bzw. python3.11):
  waechter.py --cron                     ein Lauf (Takt des Motors, 1-59/5, timeout 240); letzte Zeile 'WAECHTER ...'
  waechter.py --datei Z.json [--uhr ISO] [--namen N.json] [--json]   die Regeln gegen einen Zustands-Auszug (offline, lesend)
  waechter.py --nachlauf MIN             liest ~/motor/lauf/waechter.json: 'NACHLAUF ANDERS n ...' (rc 0 erst nach MIN Minuten Laufzeit)
  waechter.py --selbsttest               ohne Netz, ohne HA, feste Uhr; letzte Zeile 'WAECHTER SELBSTTEST n ok / m FEHL'
"""
import argparse
import collections
import datetime as dt
import json
import math
import os
import re
import sys
import tempfile
import time
import traceback

VERSION = 'WAECHTER_V2'                      # Code-Fassung (Feld code der Datei, Log-Zeile)
DATEI_FASSUNG = 'WAECHTER_V1'                # Dateiform (Feld fassung): unveraendert seit V1 -- motor.py WAECHTER_FASSUNG prueft sie
NAMEN_DATEI = 'waechter_namen.json'          # neben diesem Skript (live ~/motor/), Standort-Datei
NAMEN_FASSUNG = 'WAECHTER_NAMEN_V1'
AUSGABE = os.path.join('motor', 'lauf', 'waechter.json')   # unter dem Heimordner
YAML_ALTER_MAX_S = 900                       # Systemcheck-Sensor aelter (Attribut stand) -> Vergleich offen (3 x YAML-Takt 5 min)
HA_ZEIT_S = 20                               # Zeitgrenze des einen GET /api/states

# ---- Schwellen und Schalter: dieselben Namen und Werte wie die variables in systemcheck.yaml (SYSTEMCHECK_V72); das Gate vergleicht ----
S = {
    'p_th_soll': 6.5, 'faktor_max_min': 15, 'quellen_max_std': 6, 'heartbeat_max_min': 15, 'sg4_karenz_s': 180, 'lxc_max_min': 45,
    'schatten_max_min': 60, 'dyn_max_std': 26, 'sole_max_min': 15, 'zeuge_max_min': 45, 'pv_tag_max_kwh': 200, 'luefter_max_min': 15,
    'floor_wp_max_min': 30, 'ohm_min_w': 50, 'ohm_frier_min': 15, 'anlauf_min': 15, 'platte_min_gb': 5, 'd2_leer_pct': 20,
    'd2_schlaf_max_std': 24, 'takt_max_starts': 3, 'takt_frisch_min': 60, 'haenger_min': 75, 'ohne_sg4_min': 10, 'quelle_netz_max_min': 10,
    'quelle_eta_max_min': 60, 'quelle_isg_max_min': 60, 'wunsch_eta_max_min': 15, 'wp_expire_s': 2400, 'wp_verteiler_max_min': 45,
    'wetter_vorrat_min_h': 6, 'influx_max_min': 30, 'sperre_v1': True, 'not_aus_max_h': 12, 'motor_schweigt_v1': True,
    'sg4_auto_off_min_s': 600, 'sg4_auto_off_max_s': 1200, 'byd_schreibfehler_max': 2, 'eco_schreibfehler_max': 2, 'puls_1min_max_min': 16,
    'puls_5min_max_min': 20, 'puls_std_max_min': 180, 'puls_tag_max_min': 1500, 'ausfall_max_min': 120, 'ha_fehler_ab': 1,
    'ha_fehler_befund_min': 60, 'wp_sperre_v1': True,
}
KB_MAX_MIN = 15          # Kreis-Beobachter (im YAML eine lokale Variable kb_max_min)
PREIS_MAX_MIN = 45       # Preisregel (lokal v21max)
TOT = ('unavailable', 'unknown', 'none', '')

# ---- Wortliste am Ausgang (WAECHTER_WORTE_V1 im YAML, REGELN 11.83): dieselbe Folge; Umlaute als chr(), die Datei bleibt ASCII ----
_AE, _OE, _UE, _UUE, _SZ = chr(228), chr(246), chr(252), chr(220), chr(223)
WORTE = [('Waechter', 'W' + _AE + 'chter'), ('Luefter', 'L' + _UE + 'fter'), ('Aussenfuehler', 'Au' + _SZ + 'enf' + _UE + 'hler'),
         ('Fuehler', 'F' + _UE + 'hler'), ('Kaelte', 'K' + _AE + 'lte'), ('Waerme', 'W' + _AE + 'rme'), ('Ueberschuss', _UUE + 'berschuss'),
         ('Rueckfall', 'R' + _UE + 'ckfall'), ('Rueckweg', 'R' + _UE + 'ckweg'), ('Geraete', 'Ger' + _AE + 'te'), ('Zaehler', 'Z' + _AE + 'hler'),
         ('Entitaeten', 'Entit' + _AE + 'ten'), ('Verlaeufe', 'Verl' + _AE + 'ufe'), (' ueber ', ' ' + _UE + 'ber '), (' fuers ', ' f' + _UE + 'rs '),
         (' zaehlt', ' z' + _AE + 'hlt'), (' gezaehlt', ' gez' + _AE + 'hlt'), (' geprueft', ' gepr' + _UE + 'ft'), (' pruefbar', ' pr' + _UE + 'fbar'),
         (' pruefen', ' pr' + _UE + 'fen'), (' frueher', ' fr' + _UE + 'her'), (' faellt', ' f' + _AE + 'llt'), (' haengt', ' h' + _AE + 'ngt'),
         (' gestoert', ' gest' + _OE + 'rt'), (' laedt', ' l' + _AE + 'dt'), (' entlaedt', ' entl' + _AE + 'dt'), (' schlaeft', ' schl' + _AE + 'ft'),
         (' traegt', ' tr' + _AE + 'gt'), (' unveraendert', ' unver' + _AE + 'ndert'), (' ausserhalb', ' au' + _SZ + 'erhalb')]


def worte(t):
    for a, b in WORTE:
        t = t.replace(a, b)
    return t


def rueck(t):
    """nur fuer die Zuordnung zu einer Regel (nie fuer den Vergleich): die Wortliste rueckwaerts"""
    for a, b in reversed(WORTE):
        t = t.replace(b, a)
    return t


def norm(t):
    return re.sub('[0-9]+', '#', t)


# ---- HA-treue Filter (homeassistant.helpers.template, 2026.11) ----
_KEIN = object()


class NichtDa(Exception):
    """ein Eingang ist an diesem Standort nicht da (Rolle nicht zugeordnet, Name nicht in der Tabelle) -> nicht pruefbar"""


def fl(x, d=_KEIN):
    """float-Filter: float(x), sonst d (ohne d: Fehler wie HA)"""
    try:
        return float(x)
    except (ValueError, TypeError, OverflowError):
        if d is _KEIN:
            raise ValueError('float %r' % (x,))
        return d


def ii(x, d=_KEIN):
    """int-Filter (jinja2 do_int mit HA-Rahmen): str -> int(x, 10), sonst int(x); scheitert das: int(float(x)); sonst d"""
    try:
        try:
            return int(x, 10) if isinstance(x, str) else int(x)
        except (TypeError, ValueError):
            return int(float(x))
    except (TypeError, ValueError, OverflowError):
        if d is _KEIN:
            raise ValueError('int %r' % (x,))
        return d


def rnd(x, n=0):
    """round-Filter: Python round; bei 0 Stellen int (wie HA)"""
    v = round(float(x), n)
    return int(v) if n == 0 else v


def isnum(x):
    try:
        v = float(x)
    except (ValueError, TypeError, OverflowError):
        return False
    return math.isfinite(v)


def ts(x, d=_KEIN):
    """as_timestamp: datetime oder ISO-Text (naiv = Ortszeit) -> Sekunden; sonst d"""
    try:
        if isinstance(x, dt.datetime):
            return x.timestamp()
        return dt.datetime.fromisoformat(str(x)).timestamp()
    except (ValueError, TypeError, OverflowError):
        if d is _KEIN:
            raise ValueError('as_timestamp %r' % (x,))
        return d


def tsc(t, f):
    """timestamp_custom(f) in Ortszeit"""
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).astimezone().strftime(f)


def js(x):
    """'| string' bzw. '~' in Jinja"""
    return str(x)


def obj(eid):
    return eid.split('.')[1]


def ist_liste(x):
    """Jinja: is iterable and is not string and is not mapping (JSON: Liste)"""
    return isinstance(x, (list, tuple))


# ---- Lage: Zustaende (wie /api/states), Uhr, Namen ----
class Zst:
    __slots__ = ('entity_id', 'state', 'attributes', 'last_changed', 'last_updated')

    def __init__(self, eid, d):
        self.entity_id = eid
        self.state = str(d.get('state'))
        a = d.get('attributes')
        self.attributes = dict(a) if isinstance(a, dict) else {}
        self.last_updated = d.get('last_updated')
        self.last_changed = d.get('last_changed') if d.get('last_changed') is not None else d.get('last_updated')


class Katalog:
    """Katalog-Schluessel ueber basis.anlage (oder eine Attrappe mit ent/liste/katalog und RolleFehlt)"""

    def __init__(self, anlage):
        self.A = anlage

    def kennt(self, k):
        try:
            return k in self.A.katalog()['eintraege']
        except Exception:
            return False

    def ent(self, k):
        try:
            return self.A.ent(k)
        except self.A.RolleFehlt:
            raise NichtDa('Rolle %s ist hier nicht zugeordnet' % k)

    def liste(self, k):
        try:
            return self.A.liste(k)
        except self.A.RolleFehlt:
            raise NichtDa('Rolle %s ist hier nicht zugeordnet' % k)


REF_RE = re.compile(r'^([a-z0-9_]+(?:\.[a-z0-9_]+)?)(?:\[([0-9]+)\])?$')


class Lage:
    def __init__(self, zustaende, jetzt, namen=None, katalog=None):
        self.Z = zustaende if isinstance(zustaende, dict) else {}
        self.jetzt = float(jetzt)
        self.tab = namen if isinstance(namen, dict) else {}
        self.kat = katalog
        self._c = {}
        self._zc = {}

    # -- Namen --
    def n(self, ref):
        """Eingang -> entity_id. Katalog-Schluessel (mit Punkt, Listen-Rolle mit [i]) oder Tabellen-Schluessel. NichtDa, wenn nicht da."""
        m = REF_RE.match(str(ref))
        if not m:
            raise NichtDa('Verweis %r unlesbar' % (ref,))
        k, idx = m.group(1), m.group(2)
        if '.' in k:
            if self.kat is None:
                raise NichtDa('Katalog nicht lesbar')
            if not self.kat.kennt(k):
                raise NichtDa('Schluessel %s nicht im Katalog' % k)
            if idx is not None:
                l = self.kat.liste(k)
                if int(idx) >= len(l):
                    raise NichtDa('Rolle %s hat hier keinen Eintrag %s' % (k, idx))
                return l[int(idx)]
            return self.kat.ent(k)
        e = (self.tab.get('namen') or {}).get(k)
        if not isinstance(e, str) or not e:
            raise NichtDa('%s steht nicht in der Standort-Tabelle' % k)
        return e

    def n_opt(self, ref):
        try:
            return self.n(ref)
        except NichtDa:
            return None

    def nl(self, k):
        """Listen-Rolle des Katalogs -> [entity_id]"""
        if self.kat is None:
            raise NichtDa('Katalog nicht lesbar')
        if not self.kat.kennt(k):
            raise NichtDa('Schluessel %s nicht im Katalog' % k)
        return list(self.kat.liste(k))

    def liste(self, name):
        l = (self.tab.get('listen') or {}).get(name)
        if not isinstance(l, list) or not l:
            raise NichtDa('Liste %s steht nicht in der Standort-Tabelle' % name)
        return l

    def text(self, name, vorgabe=None):
        t = (self.tab.get('texte') or {}).get(name)
        if isinstance(t, str) and t:
            return t
        if vorgabe is None:
            raise NichtDa('Text %s steht nicht in der Standort-Tabelle' % name)
        return vorgabe

    # -- Zustaende (states.x.y / states() / state_attr() / is_state()) --
    def z(self, eid):
        if eid is None:
            return None
        if eid not in self._zc:
            d = self.Z.get(eid)
            self._zc[eid] = Zst(eid, d) if isinstance(d, dict) else None
        return self._zc[eid]

    def s(self, eid):
        z = self.z(eid)
        return z.state if z is not None else 'unknown'

    def a(self, eid, k):
        z = self.z(eid)
        return z.attributes.get(k) if z is not None else None

    def min_seit(self, t):
        """((jetzt - as_timestamp(t, 0)) / 60) | int"""
        return ii((self.jetzt - ts(t, 0)) / 60)

    def heute(self):
        return tsc(self.jetzt, '%Y-%m-%d')

    # -- gemeinsame Vorrechnungen (wie die Kopfzeilen der Befunde im YAML) --
    def anlauf_min(self):
        """v39am: Minuten seit dem Anlauf-Merker (last_changed); fehlt er -- auch in der Tabelle --: 9999 (kein Schweigen)"""
        if 'anlauf' not in self._c:
            o = self.z(self.n_opt('anlauf'))
            self._c['anlauf'] = self.min_seit(o.last_changed) if o is not None else 9999
        return self._c['anlauf']

    def u55kein(self):
        if 'u55' not in self._c:
            v = self.z(self.n('aus.verteiler'))
            self._c['u55'] = (v is None or self.min_seit(v.last_updated) > S['lxc_max_min']
                              or not js(v.attributes.get('status')).startswith('OK'))
        return self._c['u55']

    def u63(self):
        """-> (ohne_hausakku, ohne_zusatzakku) aus dem Verteiler (SYSCHECK_V63 OHNE_DING_V1)"""
        if 'u63' not in self._c:
            v = self.z(self.n('aus.verteiler'))
            a = js(v.attributes.get('z4b_status')) if v is not None else ''
            b = js(v.attributes.get('delta2_status')) if v is not None else ''
            self._c['u63'] = (a.startswith('OK: kein Hausakku') or a.startswith('OK: kein Akku-Manager'), b.startswith('AUS: kein Zusatzakku'))
        return self._c['u63']

    def platte(self):
        """-> (Zustand des LXC-Zeugen oder None, Minuten seit publiziert_um oder 9999)"""
        p = self.z(self.n('aus.platte_frei'))
        return p, (self.min_seit(p.attributes.get('publiziert_um')) if p is not None else 9999)

    def u70(self):
        """SYSCHECK_V70 SPERRE_V1: Lage des Not-Aus aus dem Attribut sperre des LXC-Zeugen. Teil 1 braucht nur Not-Aus-Zeit und Absturz;
        'Hausakku gesperrt' und die gesperrten Stellwege lesen nur die Regeln der Gruppe B (V43/V26/V68) -- sie kommen mit Teil 2."""
        if 'u70' not in self._c:
            p, pm = self.platte()
            s = p.attributes.get('sperre') if p is not None else None
            r = {'ok': False, 'na': 0, 'absturz': [], 's': s, 'pm': pm, 'p': p}
            if S['sperre_v1'] and isinstance(s, dict) and pm <= S['lxc_max_min']:
                r['ok'] = True
                r['na'] = ts(s.get('not_aus_seit'), 0) if isinstance(s.get('not_aus_seit'), str) else 0
                b = s.get('absturz')
                r['absturz'] = [x for x in b if isinstance(x, str)] if ist_liste(b) else []
            self._c['u70'] = r
        return self._c['u70']


# ---- Regeln (Gruppe A). Jede: Lage -> Liste Texte (ASCII wie im YAML). Muster ordnen YAML-Texte (rueck()) der Regel zu. ----
REGELN = []


def regel(schluessel, *muster):
    def deko(f):
        REGELN.append((schluessel, f, muster))
        return f
    return deko


@regel('sg_ready', r'^WP-Leseseite tot: ')
def r_sg_ready(L):   # WP-LESESEITE (MASTER 55)
    sg = L.s(L.n('wp.sg_zustand'))
    return [] if sg in ('1', '2', '3', '4') else ['WP-Leseseite tot: sg_ready = ' + sg]


@regel('sg4_schalter', r'^SG4-Schalter ')
def r_sg4_schalter(L):   # SYSCHECK_V50
    esw, esg = L.n('wp.sg4'), L.n('wp.sg_zustand')
    sg, sw = L.s(esg), L.s(esw)
    if sw not in ('on', 'off'):
        return ['SG4-Schalter nicht lesbar: ' + sw]
    if sg in ('1', '2', '3', '4') and ((sw == 'on') != (sg == '4')):
        t = max(ts(L.z(esw).last_changed, 0), ts(L.z(esg).last_changed, 0))
        if L.jetzt - t >= S['sg4_karenz_s']:
            return ['SG4-Schalter ' + sw + ', ISG meldet ' + sg]
    return []


@regel('wp_automationen', r'^[a-z0-9_]+ nicht an: ')
def r_wp_automationen(L):
    out = []
    for k in ('automation_wp_steuerung', 'automation_wp_heartbeat'):
        a = L.n(k)
        if L.s(a) != 'on':
            out.append(obj(a) + ' nicht an: ' + L.s(a))
    return out


@regel('heartbeat', r'^Heartbeat 2\.0')
def r_heartbeat(L):
    hb = L.a(L.n('automation_wp_heartbeat'), 'last_triggered')
    if hb is None:
        return ['Heartbeat 2.0: noch nie gelaufen']
    m = L.min_seit(hb)
    return ['Heartbeat 2.0 still seit ' + js(m) + ' min'] if m > S['heartbeat_max_min'] else []


@regel('faktor', r'^Faktor(-Sensor |: )')
def r_faktor(L):   # FAKTOR-KETTE (Div. 72/96)
    e = L.n('pv.faktor_7t')
    f_s = L.s(e)
    f = fl(f_s, -1)
    if f < 0:
        return ['Faktor-Sensor tot (' + f_s + ') -> Konsumenten rechnen 0,85']
    out = []
    fst = L.a(e, 'status')
    if fst is None:
        out.append('Faktor: kein status-Attribut')
    elif not js(fst).startswith('ok'):
        out.append('Faktor: ' + js(fst))
    fstand = L.a(e, 'stand')
    if fstand is None:
        out.append('Faktor: kein stand-Attribut')
    else:
        m = L.min_seit(fstand)
        if m > S['faktor_max_min']:
            out.append('Faktor-Sensor eingefroren seit ' + js(m) + ' min')
    return out


@regel('nenner', r'^Nenner (heute|morgen) tot: ', r'^<o:pv_rest_real>( tot: | = )', r'^<o:pv_morgen_real>( tot: | = )')
def r_nenner(L):
    f = fl(L.s(L.n('pv.faktor_7t')), -1)
    fe = 0.85 if f < 0 else min([f, 1.4])
    out = []
    for nk, kk, lab in (('pv.prognose_rest_kwh', 'pv_rest_real', 'heute'), ('pv.prognose_morgen_kwh', 'pv_morgen_real', 'morgen')):
        ne, ke = L.n(nk), L.n(kk)
        n_s, k_s = L.s(ne), L.s(ke)
        if n_s in TOT:
            out.append('Nenner ' + lab + ' tot: ' + n_s)
        elif k_s in TOT:
            out.append(obj(ke) + ' tot: ' + k_s)
        else:
            soll = rnd(fl(n_s, 0) * fe, 2)
            if abs(fl(k_s, 0) - soll) > 0.02:
                out.append(obj(ke) + ' = ' + k_s + ', soll ' + js(soll) + ' (Nenner x ' + js(fe) + ')')
    return out


@regel('pv_zaehler', r'^<L:pv_zaehler> tot: ')
def r_pv_zaehler(L):   # ZAEHLER (WR129_V1)
    sonne = fl(L.a(L.n('sonne'), 'elevation'), -10) > 3 and fl(L.s(L.n('pv_leistung_solarnet')), 0) > 300
    out = []
    for lab, ref, nur_sonne in L.liste('pv_zaehler'):
        st = L.s(L.n(ref))
        if st in TOT and (sonne or not nur_sonne):
            out.append(js(lab) + ' tot: ' + st)
    return out


@regel('fremde_waechter', r'^WR-Ausfall bei Sonne', r'^PV-Prognose seit ', r'^Waechter \S+ tot: ')
def r_fremde_waechter(L):
    out = []
    for k, t in (('wr_ausfall', 'WR-Ausfall bei Sonne (wr_waechter)'), ('pv_prognose_ausfall', 'PV-Prognose seit >12 h nicht live (pv_prognose_waechter)')):
        e = L.n(k)
        ws = L.s(e)
        if ws == 'on':
            out.append(t)
        elif ws != 'off':
            out.append('Waechter ' + obj(e) + ' tot: ' + ws)
    return out


@regel('lxc_frische', r'^LXC [^ :]+(: kein Zeitstempel \(| still seit )')
def r_lxc_frische(L):   # LXC 107 FRISCHE (Falle 18), SYSCHECK_V63
    oh, oz = L.u63()
    out = []
    for lab, ref, attr, ohne in L.liste('lxc'):
        e = L.n(ref)
        if (ohne == 'hausakku' and oh) or (ohne == 'zusatzakku' and oz):
            continue
        t = L.a(e, attr)
        if t is None:
            out.append('LXC ' + js(lab) + ': kein Zeitstempel (' + L.s(e) + ')')
        else:
            m = L.min_seit(t)
            if m > S['lxc_max_min']:
                out.append('LXC ' + js(lab) + ' still seit ' + js(m) + ' min')
    return out


@regel('wp_aufnahme', r'^<o:wp.aufnahme_w>[ :]')
def r_wp_aufnahme(L):   # Div. 87
    e = L.n('wp.aufnahme_w')
    o = obj(e)
    out = []
    wq = L.a(e, 'quelle')
    if wq is None:
        out.append(o + ': kein quelle-Attribut (' + L.s(e) + ')')
    elif js(wq).strip().startswith('AUSFALL'):
        out.append(o + ' ' + js(wq).strip() + ' -> Grundlast rechnet WP = 0 W')
    wst = L.a(e, 'stand')
    if wst is None:
        out.append(o + ': kein stand-Attribut')
    else:
        m = L.min_seit(wst)
        if m > S['faktor_max_min']:
            out.append(o + ' eingefroren seit ' + js(m) + ' min')
    return out


@regel('wp_bedarf', r'^<o:wp.bedarf_heute_kwh> ')
def r_wp_bedarf(L):   # DIV49_V1
    e = L.n('wp.bedarf_heute_kwh')
    bd = L.s(e)
    return [obj(e) + ' ' + bd + ': Mittelwert 24h unlesbar -> Sommer-Block/holz/bad_hk ohne Bedarf'] if bd in TOT else []


@regel('stopp_zaehler', r'^Stopp-Zaehler ')
def r_stopp_zaehler(L):   # MASTER 69.5
    out = []
    for k in ('zaehler.wp_stopp_hart', 'zaehler.wp_stopp_weich', 'counter_stopp_heartbeat'):
        e = L.n(k)
        if L.s(e) in TOT:
            out.append('Stopp-Zaehler ' + obj(e) + ' unlesbar: ' + L.s(e) + ' (Paket wp_stopp_zaehler.yaml?)')
    return out


@regel('open_meteo', r'^Open-Meteo-Prognose ')
def r_open_meteo(L):   # PRUEFPUNKT_PROGNOSE_V1
    l = L.nl('pv.prognose_morgen_daecher_kwh')
    if len(l) != 3:
        raise NichtDa('Prognose je Dach: %d statt 3 Eintraege' % len(l))
    a, b, c = [fl(L.s(e), -1) for e in l]
    out = []
    if a < 0 or b < 0 or c < 0:
        out.append('Open-Meteo-Prognose unlesbar: morgen a/b/c = ' + js(a) + ' / ' + js(b) + ' / ' + js(c))
    if a >= 0 and b >= 0 and c >= 0 and a + b + c <= 0:
        out.append('Open-Meteo-Prognose eingefroren: morgen a+b+c = ' + js(rnd(a + b + c, 2)) + ' kWh')
    return out


@regel('pth_soll', r'^<o:wp_pth_kw> = ')
def r_pth_soll(L):   # SOLLWERTE
    e = L.n('wp_pth_kw')
    p = L.s(e)
    return [obj(e) + ' = ' + p + ', soll ' + js(S['p_th_soll'])] if abs(fl(p, -1) - S['p_th_soll']) > 0.001 else []


@regel('kennfeld', r'^Kennfeld-Quelle ', r'^P_th tot bei laufendem Verdichter')
def r_kennfeld(L):   # KENNFELD-KETTE (Div. 124)
    out = []
    for lab, k in (('Sole', 'isg_sole'), ('Vorlauf', 'isg_vorlauf'), ('Volumenstrom', 'isg_volumenstrom')):
        st = L.s(L.n(k))
        if st in TOT:
            out.append('Kennfeld-Quelle ' + lab + ' tot: ' + st + ' -> COP und P_th still weg')
    pth = L.s(L.n('wp_thermisch_live'))
    if L.s(L.n('wp.verdichter')) == 'on' and pth in TOT:
        out.append('P_th tot bei laufendem Verdichter: ' + pth + ' -> Oktober-Eichung ohne Messwert')
    return out


@regel('aussenfuehler', r'^n-Sensor Aussenfuehler', r'^KEIN Aussenfuehler', r'^nur \S+ von 2 Aussenfuehlern')
def r_aussenfuehler(L):   # MASTER 101
    o = L.z(L.n('aussen_quellen'))
    s = o.state if o is not None else 'none'
    if o is None or s in TOT:
        return ['n-Sensor Aussenfuehler unlesbar: ' + s + ' -> die Zahl der Quellen ist blind']
    if ii(s, -1) == 0:
        return ['KEIN Aussenfuehler lesbar (n = 0) -- Aussentemperatur blind']
    if ii(s, -1) < 2:
        std = (L.jetzt - ts(o.last_changed, 0)) / 3600
        if std > S['quellen_max_std']:
            return ['nur ' + s + ' von 2 Aussenfuehlern ETA/ISG, seit ' + js(rnd(std, 1)) + ' h']
    return []


@regel('pv_guete', r'^<o:regler.pv_guete_p25> = ')
def r_pv_guete(L):   # DIE EINE BANDQUELLE
    e = L.n('regler.pv_guete_p25')
    pg = fl(L.s(e), -1)
    return [obj(e) + ' = ' + L.s(e) + ' (ausserhalb 0,5..1,2) -> Band-Leser auf Ausfallweg'] if (pg < 0.5 or pg > 1.2) else []


@regel('b2_quelle', r'^(<o:regler.wp_bedarf_gerade_a>|<o:regler.wp_bedarf_gerade_b>|<o:regler.wp_heizgrenze>) = ')
def r_b2_quelle(L):   # SYSCHECK_V16 B2_QUELLE_V1
    out = []
    for k, lo, hi in (('regler.wp_bedarf_gerade_a', 50, 200), ('regler.wp_bedarf_gerade_b', 2, 12), ('regler.wp_heizgrenze', 10, 20)):
        e = L.n(k)
        sv = L.s(e)
        if not isnum(sv) or not (lo <= fl(sv) <= hi):
            out.append(obj(e) + ' = ' + sv + ' (unlesbar oder ausserhalb ' + js(lo) + '..' + js(hi) + ') -> Bedarf-Leser auf unknown/ABBRUCH')
    return out


@regel('tagesbedarf', r'^Tagesbedarf-Schatten')
def r_tagesbedarf(L):   # TAGESBEDARF_DYN_V1
    e = L.n('tagesbedarf_dyn')
    o = L.z(e)
    if o is None:
        return ['Tagesbedarf-Schatten FEHLT: ' + e + ' nicht in der Registry (Paket ' + obj(e) + '.yaml?)']
    out = []
    dst = o.attributes.get('stand')
    if dst is not None:
        dh = (L.jetzt - ts(dst, 0)) / 3600
        if dh > S['dyn_max_std']:
            out.append('Tagesbedarf-Schatten seit ' + js(rnd(dh, 1)) + ' h ohne Lauf (Trigger 00:00:30 verpasst?) -> Tage gehen verloren')
        dfs = js(o.attributes.get('fehler'))
        if dfs in ('', 'None', 'none', 'unknown', 'unavailable') or dfs.startswith('FEHLT'):
            out.append('Tagesbedarf-Schatten: Fehlerkanal ' + dfs)
    return out


@regel('delta2', r'^Delta 2 ')
def r_delta2(L):   # Div. 149, SYSCHECK_V34, V60
    oh, oz = L.u63()
    es, ec = L.n('d2.status'), L.n('d2.soc')
    d2 = L.s(es)
    soc = fl(L.s(ec), 100)
    o = L.z(es)
    h = (L.jetzt - ts(o.last_changed, 0)) / 3600 if o is not None else 9999
    if d2.lower() not in ('online', 'on') and not oz:
        if soc > S['d2_leer_pct']:
            return ['Delta 2 offline (' + obj(es) + ' = ' + d2 + ') -> ecoflow_ost_manager im Fail-safe storage, kein Entladen (Div. 149; EcoFlow-App: Delta 2 ins WLAN)']
        if h > S['d2_schlaf_max_std']:
            return ['Delta 2 seit ' + js(ii(rnd(h, 0))) + ' h leer und offline -- wacht nicht auf (Balkon-PV? WLAN? Div. 272)']
    return []


@regel('luefter_politik', r'^Luefter-Politik')
def r_luefter_politik(L):   # SYSCHECK_V15 (urteil) + V25 (Alter, Version)
    e = L.n('luefter_politik')
    out = []
    lu = L.a(e, 'urteil')
    if lu is None:
        out.append('Luefter-Politik: Attribut urteil nicht lesbar (Sensor tot oder Paket weg)')
    elif 'FEHLER' in js(lu):
        out.append('Luefter-Politik: ' + js(lu))
    return out + _luefter_v25(L, e)


def _luefter_v25(L, e):
    lp = L.z(e)
    if lp is None:
        return ['Luefter-Politik: Entity fehlt -- die Automation schaltet nie ein']
    out = []
    m = L.min_seit(lp.last_updated)
    if m > S['luefter_max_min']:
        out.append('Luefter-Politik eingefroren seit ' + js(m) + ' min (Grenze ' + js(S['luefter_max_min']) + ') -- die Automation schaltet AUS, und das sieht aus wie kein Bedarf')
    v = lp.attributes.get('version')
    if v is None or 'LUEFTER_POLITIK_V' not in js(v):
        out.append('Luefter-Politik: fremde Version ' + js(v) + ' -- geprueft wird die FAMILIE, nicht die Nummer (7.7)')
    return out


@regel('pv_wh', r'^<o:pv.heute_kwh>(: | steht auf )')
def r_pv_wh(L):   # SYSCHECK_V15 Div. 139, V39 Anlauf
    if L.anlauf_min() <= S['anlauf_min']:
        return []
    e = L.n('pv.heute_kwh')
    out = []
    u = L.a(e, 'unit_of_measurement')
    if u is None:
        out.append(obj(e) + ': keine Einheit -- Entity fehlt (Div. 139)')
    elif u != 'kWh':
        out.append(obj(e) + ': Einheit ' + js(u) + ' statt kWh (Div. 139)')
    w = fl(L.s(e), -1)
    if w > S['pv_tag_max_kwh']:
        out.append(obj(e) + ' steht auf ' + js(w) + ' -- ueber ' + js(S['pv_tag_max_kwh']) + ', also Wh statt kWh (Div. 139)')
    return out


@regel('deckel_zeuge', r'^Deckel-Zeuge')
def r_deckel_zeuge(L):   # SYSCHECK_V15 DECKEL-KETTE, V63
    oh, oz = L.u63()
    e = L.n('aus.deckel_zeuge')
    dz = L.s(e)
    if oh:
        return []
    if dz in TOT:
        return ['Deckel-Zeuge: ' + e + ' leer oder tot -- deckel_zeuge.py laeuft nicht, rc- und Pausen-Zweige sind blind']
    m = L.min_seit(dz.split(' | ')[0])
    if m > S['zeuge_max_min'] or m < 0:
        return ['Deckel-Zeuge seit ' + js(m) + ' min ohne Lauf (Grenze ' + js(S['zeuge_max_min']) + ') -- rc- und Pausen-Zweige sind blind']
    if ' | OK' not in dz:
        return ['Deckel-Zeuge meldet: ' + dz]
    return []


@regel('deckel_rc', r'^gen24_soc_set rc=')
def r_deckel_rc(L):
    out = []
    n1 = ii(L.s(L.n('aus.deckel_rc1_heute')), 0)
    if n1 > 0:
        out.append('gen24_soc_set rc=1 heute ' + js(n1) + 'x: Nachlese weicht nach fuenf Versuchen ab, der HA-Spiegel wurde nicht synchronisiert (Div. 150)')
    n2 = ii(L.s(L.n('aus.deckel_rc2_heute')), 0)
    if n2 > 0:
        out.append('gen24_soc_set rc=2 heute ' + js(n2) + 'x: HA-Sync HTTP-Fehler -- der Gen24 ist gesetzt, HA zeigt den alten Stand (Div. 150)')
    return out


@regel('kreis_ng', r'^Kreis-Beobachter(?! Haus)', r'^NG-Arbeitspunkt ', r'^NG-Pumpe: ')
def r_kreis_ng(L):   # SYSCHECK_V17
    e = L.n('kreis_ng')
    o = L.z(e)
    if o is None:
        return ['Kreis-Beobachter FEHLT: ' + e + ' nicht in der Registry (Paket ' + obj(e) + '.yaml weg?) -- NG-Pumpenlaufzeit wird nicht gezaehlt']
    if o.state in TOT:
        return ['Kreis-Beobachter unlesbar: ' + o.state + ' -- NG-Pumpenlaufzeit wird nicht gezaehlt']
    out = []
    st = o.attributes.get('stand')
    if st is None:
        out.append('Kreis-Beobachter: kein stand-Attribut -- sein Alter ist nicht pruefbar')
    else:
        m = L.min_seit(st)
        if m > KB_MAX_MIN or m < 0:
            out.append('Kreis-Beobachter eingefroren seit ' + js(m) + ' min (Grenze ' + js(KB_MAX_MIN) + ') -- die Laufminuten des Tages fehlen')
    for a in ('fehler', 'abweichung', 'pumpe_unbekannt'):
        if o.attributes.get(a) is None:
            out.append('Kreis-Beobachter: kein ' + a + '-Attribut -- der Zweig darauf ist blind (Fassung vor KREIS_BEOBACHTER_V1?)')
    kf = o.attributes.get('fehler')
    if kf is not None and js(kf) != 'OK':
        out.append('Kreis-Beobachter: ' + js(kf))
    ka = o.attributes.get('abweichung')
    if ka is not None and js(ka).strip() != '':
        out.append('NG-Arbeitspunkt weicht vom SOLL ab: ' + js(ka))
    kp = o.attributes.get('pumpe_unbekannt')
    if kp is not None and js(kp).lower() == 'true':
        out.append('NG-Pumpe: unbekannter Rohtext ' + js(o.attributes.get('pumpe_roh')) + ' -- die Laufzeit zaehlt NICHT weiter')
    return out


@regel('kreis_haus', r'^Kreis-Beobachter Haus', r'^Haus-Pumpe: ')
def r_kreis_haus(L):   # SYSCHECK_V18
    e = L.n('kreis_haus')
    o = L.z(e)
    if o is None:
        return ['Kreis-Beobachter Haus FEHLT: ' + e + ' nicht in der Registry (Paket ' + obj(L.n('kreis_ng')) + '.yaml vor V3?) -- die Haus-Pumpenlaufzeit wird nicht gezaehlt']
    if o.state in TOT:
        return ['Kreis-Beobachter Haus unlesbar: ' + o.state + ' -- die Haus-Pumpenlaufzeit wird nicht gezaehlt']
    out = []
    st = o.attributes.get('stand')
    if st is None:
        out.append('Kreis-Beobachter Haus: kein stand-Attribut -- sein Alter ist nicht pruefbar')
    else:
        m = L.min_seit(st)
        if m > KB_MAX_MIN or m < 0:
            out.append('Kreis-Beobachter Haus eingefroren seit ' + js(m) + ' min (Grenze ' + js(KB_MAX_MIN) + ') -- die Laufminuten des Tages fehlen')
    for a in ('fehler', 'pumpe_unbekannt'):
        if o.attributes.get(a) is None:
            out.append('Kreis-Beobachter Haus: kein ' + a + '-Attribut -- der Zweig darauf ist blind (Fassung vor KREIS_BEOBACHTER_V3?)')
    kf = o.attributes.get('fehler')
    if kf is not None and js(kf) != 'OK':
        out.append('Kreis-Beobachter Haus: ' + js(kf))
    kp = o.attributes.get('pumpe_unbekannt')
    if kp is not None and js(kp).lower() == 'true':
        out.append('Haus-Pumpe: unbekannter Rohtext ' + js(o.attributes.get('pumpe_roh')) + ' -- die Laufzeit zaehlt NICHT weiter')
    return out


@regel('raumtemp', r'^Hausmittel ', r'^Raumtemperatur widerspricht sich')
def r_raumtemp(L):   # SYSCHECK_V18 Div. 159
    wm, wi, wa = L.s(L.n('haus_mittel')), L.s(L.n('haus_min')), L.s(L.n('haus_max'))
    if wm in TOT:
        return ['Hausmittel unlesbar: ' + wm + ' -- Raumtemperatur-Anzeige und Bad-Regelung haben keinen Bezug mehr']
    if wi in TOT or wa in TOT:
        return ['Hausmittel lebt, aber Min/Max stehen auf ' + wi + '/' + wa + ' -- das Attribut werte fehlt oder ist leer (Div. 159)']
    m, mi, ma = fl(wm, -999), fl(wi, -999), fl(wa, -999)
    if mi > m + 0.15 or ma < m - 0.15:
        return ['Raumtemperatur widerspricht sich: min ' + js(mi) + ' / mittel ' + js(m) + ' / max ' + js(ma) + ' -- zwei Fuehlerlisten statt einer (Div. 159)']
    return []


@regel('kennlinie', r'^Kennlinie ')
def r_kennlinie(L):   # SYSCHECK_V19 Div. 158
    p = L.n('aus.zeitreihe_plan_48h')
    ks = L.a(p, 'kennlinie_status')
    if ks is None:
        return ['Kennlinie fehlt: Plan-Sensor hat kein Attribut kennlinie_status -- deckel_politik rechnet den ALTEN Weg, der Fixpunkt ist inaktiv (Div. 158)']
    if ks != 'OK':
        return ['Kennlinie meldet ' + js(ks) + ' -- deckel_politik rechnet den ALTEN Weg, der Fixpunkt ist inaktiv (Div. 158)']
    n = sum(1 for k in ('engpass_70', 'engpass_80', 'engpass_90', 'engpass_100', 'netz_70', 'netz_80', 'netz_90', 'netz_100') if L.a(p, k) is None)
    if n > 0:
        return ['Kennlinie meldet OK, aber ' + js(n) + ' von 8 Feldern fehlen (engpass_/netz_ 70..100) -- deckel_politik faellt still auf den alten Weg zurueck (Div. 158)']
    return []


@regel('preisregel', r'^Preisregel')
def r_preisregel(L):   # SYSCHECK_V21 Div. 169
    p = L.n('aus.zeitreihe_plan_48h')
    pu = L.a(p, 'publiziert_um')
    alt = 9999 if pu is None else L.min_seit(pu)
    if alt > PREIS_MAX_MIN:
        return []
    s = L.a(p, 'wp_rang_status')
    if s is None:
        return ['Preisregel fehlt: Plan-Sensor hat kein Attribut wp_rang_status -- der Sommer-Block liegt wieder starr auf dem Uhrzeitfenster (Div. 169)']
    t = js(s)
    if t[:7] == 'FEHLER:':
        return ['Preisregel gestoert: ' + t + ' -- der Sommer-Block faellt still auf das Uhrzeitfenster zurueck (Div. 169)']
    if t[:10] == 'AUS: preis':
        return ['Preisregel ohne Preise: ' + t + ' -- die Rangfolge ruht, es gilt das Uhrzeitfenster (Div. 169)']
    out = []
    if t == 'OK':
        tag = L.a(p, 'wp_rang_tag')
        if js(tag) != L.heute():
            out.append('Preisregel: wp_rang_tag ' + js(tag) + ' ist nicht heute -- der Leser verwirft den Rang und nimmt das Uhrzeitfenster (Div. 169)')
        r = L.a(p, 'wp_rang')
        if r is None or len(r) == 0:
            out.append('Preisregel widerspricht sich: Status OK, aber wp_rang ist leer -- der Sommer-Block nimmt das Uhrzeitfenster (Div. 169)')
    return out


@regel('kpi', r'^KPI-Kachel ')
def r_kpi(L):   # SYSCHECK_V24, V64
    oh, oz = L.u63()
    deckel = L.n_opt('akku.deckel_effektiv')
    out = []
    for lab, ref in L.liste('kpi'):
        e = L.n(ref)
        ks = L.s(e)
        if ks in TOT and not (oh and e == deckel):
            out.append("KPI-Kachel '" + js(lab) + "' blind: " + e + ' ist ' + ks + ' -- die Leiste zeigt einen Strich, sonst meldet es nichts')
    return out


@regel('luefter_tor', r'^Luefter Tor-Sperre')
def r_luefter_tor(L):   # SYSCHECK_V25, V30
    lt = L.z(L.n('luefter_tor'))
    if lt is None:
        return ['Luefter Tor-Sperre: Entity fehlt -- die Automation faellt auf gesperrt, der Luefter laeuft nie']
    out = []
    m = L.min_seit(lt.last_updated)
    if m > S['luefter_max_min']:
        out.append('Luefter Tor-Sperre eingefroren seit ' + js(m) + ' min (Grenze ' + js(S['luefter_max_min']) + ') -- die Automation schaltet AUS')
    if lt.attributes.get('sperre') is None:
        out.append('Luefter Tor-Sperre: Attribut sperre fehlt -- die Automation faellt auf gesperrt')
    if 'FEHLER' in js(lt.attributes.get('urteil')) and L.anlauf_min() > S['anlauf_min']:
        out.append('Luefter Tor-Sperre: ' + js(lt.attributes.get('urteil')))
    v = lt.attributes.get('version')
    if v is None or 'LUEFTER_TOR_V' not in js(v):
        out.append('Luefter Tor-Sperre: fremde Version ' + js(v) + ' (FAMILIE, 7.7)')
    return out


@regel('luefter_kreisfolge', r'^Luefter Kreisfolge')
def r_luefter_kreisfolge(L):   # SYSCHECK_V25
    lk = L.z(L.n('luefter_kreisfolge'))
    if lk is None:
        return []
    out = []
    m = L.min_seit(lk.last_updated)
    if m > S['luefter_max_min']:
        out.append('Luefter Kreisfolge eingefroren seit ' + js(m) + ' min -- Grund 2 faellt weg (Grund 1 traegt weiter); 250-500 kWh_th je Winter haengen daran')
    if js(lk.attributes.get('kreis_roh')) == 'FEHLT':
        out.append('Luefter Kreisfolge: der Kreiszeuge fehlt -- Grund 2 kann nie ausloesen')
    d = fl(lk.attributes.get('deckel'), -1)
    if d < 10.0 or d > 20.0:
        out.append('Luefter Kreisfolge: Deckel ' + js(d) + ' ausserhalb 10..20 -- ' + L.n('luefter_kreis_max') + ' nicht gesetzt, Grund 2 aus')
    v = lk.attributes.get('version')
    if v is None or 'LUEFTER_KREISFOLGE_V' not in js(v):
        out.append('Luefter Kreisfolge: fremde Version ' + js(v) + ' (FAMILIE, 7.7)')
    return out


@regel('luefter_ueberschuss', r'^Luefter Ueberschuss')
def r_luefter_ueberschuss(L):   # SYSCHECK_V33
    lu = L.z(L.n('luefter_ueberschuss'))
    if lu is None:
        return []
    out = []
    m = L.min_seit(lu.last_updated)
    if m > S['luefter_max_min']:
        out.append('Luefter Ueberschuss eingefroren seit ' + js(m) + ' min -- Grund 3 faellt weg (Grund 1 und 2 tragen weiter)')
    v = lu.attributes.get('version')
    if v is None or 'LUEFTER_UEBERSCHUSS_V' not in js(v):
        out.append('Luefter Ueberschuss: fremde Version ' + js(v) + ' (FAMILIE, 7.7)')
    return out


@regel('luefter_aktor', r'^Luefter-Aktor', r'^Luefter-Automat')
def r_luefter_aktor(L):   # SYSCHECK_V25
    ea, eb = L.n('luefter_aktor'), L.n('luefter_automat')
    out = []
    x = L.z(ea)
    if x is None:
        out.append('Luefter-Aktor: ' + ea + ' fehlt -- die Automation schaltet ins Leere')
    elif x.state in TOT:
        out.append('Luefter-Aktor ist ' + x.state + ' -- der Shelly Plus 1PM Mini ist nicht erreichbar, es wird nicht geluftet')
    a = L.z(eb)
    if a is None:
        out.append('Luefter-Automat: die Automation fehlt -- niemand schaltet den Aktor (13b.20)')
    elif a.state != 'on':
        out.append('Luefter-Automat ist ' + a.state + ' -- der Luefter wird nicht mehr geschaltet (' + L.text('luefter_schalter') + ', nicht diese Automation)')
    return out


@regel('auto_deckel', r'^Auto-Deckel(: byd_manager ohne | fehler)')
def r_auto_deckel(L):   # SYSCHECK_V26 (ohne den Rueckfall-Zweig: Gruppe B)
    m = L.z(L.n('aus.byd_manager_modus'))
    if m is None or m.state in TOT:
        return []
    b = m.attributes.get('auto_deckel_betrieb')
    if b is None:
        return ['Auto-Deckel: byd_manager ohne auto_deckel_betrieb -- Fassung vor AUTO_DECKEL_V1 (Rueckweg gefahren?), beim Laden sperrt F1']
    if js(b).startswith('fehler'):
        return ['Auto-Deckel ' + js(b) + ' -- beim Laden sperrt F1 wie frueher']
    return []


@regel('auto_freigabe', r'^Freigabe fuers Auto: ')
def r_auto_freigabe(L):   # SYSCHECK_V26/V41
    a = L.a(L.n('aus.verteiler'), 'auto_frei')
    return ['Freigabe fuers Auto: ' + js(a.get('auto_fehler'))] if (isinstance(a, dict) and a.get('auto_fehler') != 'OK') else []


@regel('regler_grenze', r'^Regler-Grenze')
def r_regler_grenze(L):   # SYSCHECK_V27
    m = L.z(L.n('aus.byd_manager_modus'))
    if m is None or m.state in TOT:
        return []
    b = m.attributes.get('regler_betrieb')
    if b is None:
        return ['Regler-Grenze: byd_manager ohne regler_betrieb -- Fassung vor ENTLADE_BM_V1 (Rueckweg gefahren?)']
    if js(b).startswith('fehler'):
        return ['Regler-Grenze ' + js(b) + ' -- kein Regler-Fenster, der Akku entlaedt frei']
    return []


@regel('floor_wp', r'^Floor WP')
def r_floor_wp(L):   # SYSCHECK_V27, V64
    oh, oz = L.u63()
    e = L.n('akku.floor_wp')
    f = L.z(e)
    if oh:
        return []
    if f is None:
        return ['Floor WP: Entity fehlt -- ' + obj(e) + '.yaml weg? (die WP-Leser fallen auf 100 %)']
    if f.state in TOT:
        return ['Floor WP unlesbar: ' + f.state]
    if not js(f.attributes.get('version')).startswith('FLOOR_WP_V'):
        return ['Floor WP: fremde Version ' + js(f.attributes.get('version')) + ' (FAMILIE FLOOR_WP_V, 7.7)']
    q = js(f.attributes.get('quelle'))
    a = L.min_seit(f.last_changed)
    if q.startswith('FAIL-SAFE') and a > S['floor_wp_max_min']:
        return ['Floor WP im Fail-safe seit ' + js(a) + ' min (' + q + ') -- die WP bekommt keinen Akku']
    return []


@regel('ohmpilot', r'^Ohmpilot-Leistung ')
def r_ohmpilot(L):   # SYSCHECK_V28
    o = L.z(L.n('heizstab.w'))
    if o is None or o.state in TOT or not (fl(o.state, 0) > S['ohm_min_w']):
        return []
    a = L.min_seit(o.last_changed)
    if a > S['ohm_frier_min']:
        return ['Ohmpilot-Leistung steht seit ' + js(a) + ' min bei ' + o.state + ' W -- eingefroren? WP-Start und -Stopp rechnen damit, Netzbezug bleibt verdeckt (Div. 228)']
    return []


@regel('platte', r'^Platte knapp: ')
def r_platte(L):   # SYSCHECK_V32 (2)
    out = []
    for lab, ref in L.liste('platte'):
        v = L.s(L.n(ref))
        if v not in TOT and fl(v, 9999) < S['platte_min_gb']:
            out.append('Platte knapp: ' + js(lab) + ' ' + v + ' GB frei (Grenze ' + js(S['platte_min_gb']) + ' GB)')
    return out


@regel('wp_taktet', r'^WP taktet: ')
def r_wp_taktet(L):   # SYSCHECK_V35, V65
    e = L.z(L.n('starts_echt'))
    ok = e is not None and e.attributes.get('tag') == L.heute() and isnum(e.state)
    n = ii(e.state, -1) if ok else ii(L.s(L.n('starts_heute')), -1)
    c = L.z(L.n('wp.verdichter'))
    cm = L.min_seit(c.last_changed) if c is not None else 9999
    if n > S['takt_max_starts'] and cm <= S['takt_frisch_min']:
        return ['WP taktet: ' + js(n) + ' Verdichterstarts heute (Grenze ' + js(S['takt_max_starts']) + '), letzter Wechsel vor ' + js(cm) + ' min -- Lauf-Protokoll lesen']
    return []


@regel('wp_haengt', r'^WP-Sitzung haengt')
def r_wp_haengt(L):   # SYSCHECK_V36
    s, c = L.z(L.n('wp.sg4')), L.z(L.n('wp.verdichter'))
    if s is None or c is None or s.state != 'on' or c.state != 'off':
        return []
    t1, t2 = ts(s.last_changed, 0), ts(c.last_changed, 0)
    m = ii((L.jetzt - max(t1, t2)) / 60)
    if m > S['haenger_min']:
        return ['WP-Sitzung haengt: SG4 an seit ' + tsc(t1, '%H:%M') + ', Verdichter aus seit ' + tsc(t2, '%H:%M') + ' -- ' + js(m) + ' min unveraendert (Grenze ' + js(S['haenger_min']) + '); der Stopp greift nicht -- SG4 von Hand aus, Lauf-Protokoll lesen']
    return []


@regel('sole', r'^Sole-Fuehler ')
def r_sole(L):   # SYSCHECK_V38, V28
    c, so = L.z(L.n('wp.verdichter')), L.z(L.n('isg_sole'))
    if c is None or c.state != 'on' or so is None or so.state in TOT:
        return []
    cm, sm = L.min_seit(c.last_changed), L.min_seit(so.last_updated)
    v, p = L.z(L.n('isg_vorlauf')), L.z(L.n('wp.puffer_c'))
    nm = min([L.min_seit(v.last_updated) if v is not None else 9999, L.min_seit(p.last_updated) if p is not None else 9999])
    g = S['sole_max_min']
    if cm > g and sm > g and nm > g:
        return ['Sole-Fuehler seit ' + js(sm) + ' min unveraendert, Vorlauf und Puffer seit ' + js(nm) + ' min, bei laufendem Verdichter (seit ' + js(cm) + ' min) -- Modbus eingefroren? (Div. 124)']
    return []


@regel('wp_ohne_sg4', r'^WP heizt ohne SG4')
def r_wp_ohne_sg4(L):   # SYSCHECK_V43 (a)
    ma = L.s(L.n('wp_manager_aktiv')) == 'on'
    s, c = L.z(L.n('wp.sg4')), L.z(L.n('wp.verdichter'))
    if not (ma and s is not None and c is not None and s.state == 'off' and c.state == 'on'):
        return []
    t1, t2 = ts(s.last_changed, 0), ts(c.last_changed, 0)
    if (L.jetzt - max(t1, t2)) / 60 > S['ohne_sg4_min']:
        return ['WP heizt ohne SG4: Verdichter an seit ' + tsc(t2, '%H:%M') + ', SG4 aus seit ' + tsc(t1, '%H:%M') + ' -- die WPM folgt dem Stopp nicht (Ruhewerte nicht angekommen?), Netzstrom droht']
    return []


@regel('netz_waechter', r'^WP-Netzbezug-Waechter ')
def r_netz_waechter(L):   # SYSCHECK_V43 (der Teil ohne Merker; 'WP zieht Netz' ist Gruppe B)
    e = L.n('wp_netzbezug_dauer')
    n = L.z(e)
    if n is None or n.state not in ('on', 'off'):
        return ['WP-Netzbezug-Waechter fehlt oder unlesbar (' + e + ': ' + (n.state if n is not None else 'fehlt') + ') -- Netzstrom der WP bliebe still']
    return []


@regel('holz_aus', r'^Holz aus: ')
def r_holz_aus(L):   # SYSCHECK_V48 NETZ_WP_V1
    h = fl(L.a(L.n('regler.holz_aus_bis'), 'timestamp'), 0)
    v = L.z(L.n('aus.verteiler'))
    w = v.attributes.get('wp_netz') if v is not None else None
    j = L.jetzt
    if (h > j and h <= j + 31 * 86400 and isinstance(w, dict) and w.get('aktiv') and w.get('reicht') == False   # noqa: E712 (wie Jinja: == false)
            and (j - ts(v.attributes.get('stand'), 0)) / 60 <= 30):
        return ['Holz aus: die WP schafft es nicht allein -- ab ' + js(w.get('luecke_ab') or '?') + ' bleibt der Puffer trotz WP aus dem Netz unter der Holz-Grenze (Holz aus bis ' + tsc(h, '%d.%m. %H:%M') + '): Holz anheizen oder das Datum frueher setzen']
    return []


@regel('urlaub', r'^Urlaub: ')
def r_urlaub(L):   # SYSCHECK_V49 URLAUB_V1
    j = L.jetzt
    u = fl(L.a(L.n('regler.urlaub_bis'), 'timestamp'), 0)
    ba = fl(L.a(L.n('regler.urlaub_ab'), 'timestamp'), 9999999999)
    bg = ba - fl(L.s(L.n('regler.urlaub_auslauf_h')), 6) * 3600
    if not (u > j and u <= j + 31 * 86400 and ba < u):
        return []
    out = []
    v = L.z(L.n('aus.verteiler'))
    a = v.attributes.get('urlaub') if v is not None else None
    f = v is not None and (j - ts(v.attributes.get('stand'), 0)) / 60 <= 30 and js(v.attributes.get('status')).startswith('OK')
    g = fl(L.s(L.n('regler.urlaub_notgrenze_c')), 14)
    r = L.s(L.n('haus.eg_c'))
    vh = L.s(L.n('regler.urlaub_vorheizen')) == 'on' and L.s(L.n('regler.urlaub_vorheizen_bis')) == js(ii(u))
    if j >= bg and not vh and isnum(r) and fl(r) < g and not (f and isinstance(a, dict) and a.get('not_ab')):
        out.append('Urlaub: das Wohnhaus hat ' + r + ' C, unter der Notgrenze ' + js(g) + ' C, und der Plan heizt nicht nach -- Plan und WP pruefen oder heizen lassen')
    if f and isinstance(a, dict) and a.get('aktiv') and a.get('warm') == False:   # noqa: E712
        out.append('Urlaub: bis zur Ankunft ' + tsc(u, '%d.%m. %H:%M') + ' wird das Haus nicht warm -- Vorheizen mindestens hoeher setzen')
    n = [fl(x) for x in [L.s(L.n(ref)) for ref in L.liste('ng_temps')] if isnum(x)]
    if j >= bg and len(n) > 0 and min(n) < 10:
        out.append('Urlaub: im Nebengebaeude nur ' + js(min(n)) + ' C (unter 10 C, Frostschutz) -- NG-Kreis pruefen')
    return out


@regel('wunsch_eta', r'^Haus-Wunsch ')
def r_wunsch_eta(L):   # SYSCHECK_V52 WUNSCH_ETA_V1
    ew = L.n('regler.heizkurve_haus_wunsch')
    w, e = L.z(ew), L.z(L.n_opt('hk.schieber_stellwert'))
    if w is None or not isnum(w.state):
        return ['Haus-Wunsch fehlt oder unlesbar (' + ew + ': ' + (w.state if w is not None else 'fehlt') + ') -- Urlaub und Estrich schreiben ins Leere']
    if e is not None and isnum(e.state) and fl(w.state) != fl(e.state):
        t = max(ts(w.last_changed, 0), ts(e.last_changed, 0))
        if (L.jetzt - t) / 60 > S['wunsch_eta_max_min']:
            return ['Haus-Wunsch ' + js(fl(w.state)) + ', ETA-Schieber ' + js(fl(e.state)) + ' seit ' + tsc(t, '%H:%M') + ' -- die ETA nimmt den Wert nicht an (Stepper oder ETA pruefen)']
    return []


@regel('isg_soll', r'^ISG-Soll')
def r_isg_soll(L):   # SYSCHECK_V43 (c)
    e = L.n('isg_soll_abweichung')
    i = L.z(e)
    if i is None or i.state not in ('on', 'off'):
        return ['ISG-Soll-Waechter fehlt oder unlesbar (' + e + ': ' + (i.state if i is not None else 'fehlt') + ')']
    if L.s(L.n('wp_manager_aktiv')) == 'on' and i.state == 'on':
        return ['ISG-Sollwerte stimmen nicht seit ' + tsc(ts(i.last_changed, 0) - 900, '%H:%M') + ': ' + js(i.attributes.get('abweichung'))[:140] + ' -- der Heizkurven-Trick kommt nicht an (Entity umbenannt nach HACS-Update?)']
    return []


@regel('netzzaehler', r'^Netzzaehler eingefroren')
def r_netzzaehler(L):   # SYSCHECK_V43 Frische
    z = L.z(L.n('netz.w'))
    if z is None or z.state in TOT:
        return []
    m = L.min_seit(z.last_updated)
    if m > S['quelle_netz_max_min']:
        return ['Netzzaehler eingefroren: seit ' + js(m) + ' min ohne neuen Wert (Grenze ' + js(S['quelle_netz_max_min']) + ') -- Netz- und Akku-Stopp der WP sind blind']
    return []


@regel('eta_isg', r'^(ETA|ISG)( eingefroren: |: keine Entitaeten gefunden)')
def r_eta_isg(L):   # SYSCHECK_V43 Frische: juengster Wert der ganzen Integration (states.sensor)
    pe, pi = L.n('eta_praefix'), L.n('isg_praefix')
    eta = isg = 0
    for eid, d in L.Z.items():
        if not eid.startswith('sensor.') or not isinstance(d, dict):
            continue
        if eid.startswith(pe):
            eta = max([eta, ts(L.z(eid).last_updated, 0)])
        elif eid.startswith(pi):
            isg = max([isg, ts(L.z(eid).last_updated, 0)])
    out = []
    for lab, t, g, txt in (('ETA', eta, S['quelle_eta_max_min'], 'Puffer-Bestand, Holz und Start/Stopp rechnen mit alten Werten (poll_guard aufgegeben?)'),
                           ('ISG', isg, S['quelle_isg_max_min'], 'SG-Ready-Zustand und Puffer unten stehen fest, Starts brechen ab')):
        if t == 0:
            out.append(lab + ': keine Entitaeten gefunden -- Integration weg?')
        elif (L.jetzt - t) / 60 > g:
            out.append(lab + ' eingefroren: seit ' + js(ii((L.jetzt - t) / 60)) + ' min kein neuer Wert (Grenze ' + js(g) + ') -- ' + txt)
    return out


@regel('kein_plan', r'^Kein Plan: ')
def r_kein_plan(L):   # SYSCHECK_V43 Verteiler + V55 EINE_URSACHE_V1
    ev = L.n('aus.verteiler')
    v = L.z(ev)
    o = L.z(L.n('aus.waermeplan_48h'))
    w = o.attributes.get('publiziert_um') if o is not None else None
    st = ts(w, 0) if w is not None else ((ts(o.last_changed, 0) - S['wp_expire_s']) if (o is not None and o.state == 'unavailable') else 0)
    alt = st <= 0 or (L.jetzt - st) / 60 > S['wp_verteiler_max_min']
    wtxt = (('der Waermeplan fehlt oder ist veraltet' if alt else 'der Waermeplan ist fehlerhaft') + ' (Stand ' + ('etwa ' if (w is None and st > 0) else '')
            + (tsc(st, '%d.%m. %H:%M') if st > 0 else 'unbekannt') + ')')
    folge = ' -- solange laufen WP, Hausakku, Auto-Laden und Balkonakku nach Sicherheitsregeln (die WP startet nur bei Einspeisung)'
    if v is None:
        return ['Kein Plan: der Verteiler fehlt (' + ev + ')' + folge] if L.anlauf_min() > S['anlauf_min'] else []
    vm = L.min_seit(v.last_updated)
    vs = js(v.attributes.get('status'))
    if vm > S['lxc_max_min']:
        return ['Kein Plan: der Verteiler rechnet seit ' + js(vm) + ' min nicht (Grenze ' + js(S['lxc_max_min']) + ')' + folge]
    if not vs.startswith('OK'):
        if 'Waermeplan' in vs:
            return ['Kein Plan: ' + wtxt + folge]
        if alt:
            return ['Kein Plan: ' + wtxt + ', dazu meldet der Verteiler ' + vs[:120] + folge]
        return ['Kein Plan: ' + vs[:120] + folge]
    return []


@regel('not_aus', r'^Akku-Steuerung seit ')
def r_not_aus(L):   # SYSCHECK_V70 SPERRE_V1
    u = L.u70()
    if u['na'] > 0 and (L.jetzt - u['na']) / 3600 > S['not_aus_max_h']:
        return ['Akku-Steuerung seit ' + tsc(u['na'], '%H:%M') + ' angehalten (mehr als ' + js(S['not_aus_max_h']) + ' h): Hausakku, Ladeziel und Balkonakku stehen im Grundzustand']
    return []


ANZEIGE = {'hausakku': 'Hausakku', 'ladeziel': 'Ladeziel', 'd2': 'Balkonakku'}


@regel('motor_absturz', r'^Nach einem Absturz des Motors ')
def r_motor_absturz(L):   # SYSCHECK_V70 SPERRE_V1
    a = L.u70()['absturz']
    if len(a) > 0:
        return ['Nach einem Absturz des Motors stellt ' + ', '.join(ANZEIGE.get(x, x) for x in a) + ' nicht mehr nach Plan -- ein Admin schaltet es wieder an']
    return []


@regel('wp_sperre', r'^Waermepumpe angehalten, aber die Sperre ist unlesbar')
def r_wp_sperre(L):   # SYSCHECK_V72 WP_ANHALTEN_V1
    """angehalten ist still (auch nach 12 h); ein Befund nur, wenn der frische LXC-Zeuge (lxc_max_min) die Sperr-Datei unlesbar meldet.
    Zeuge alt, fehlt, Attribut fehlt oder kein Objekt: still. kaputt wie im YAML mit == (Jinja: 1 == true gilt, 'true' nicht)."""
    p, pm = L.platte()
    w = p.attributes.get('wp_sperre') if p is not None else None
    if not (S['wp_sperre_v1'] and isinstance(w, dict) and w.get('kaputt') == True and pm <= S['lxc_max_min']):   # noqa: E712
        return []
    sz = ts(w.get('seit'), 0)
    return ['Waermepumpe angehalten, aber die Sperre ist unlesbar (seit ' + (tsc(sz, '%H:%M') if sz > 0 else '?')
            + ') -- sie bleibt aus, bis ein Admin sie wieder nach Plan schaltet']


SELBST_WORT = {'integration': 'die Anbindung', 'integration_version': 'die Version der Anbindung', 'abgabe.einheit': 'die Einheit der Abgabeleistung',
               'ladegrenze.einheit': 'die Einheit der Ladegrenze', 'modus.optionen': 'die Betriebsarten', 'gen24.firmware': 'die Firmware des Wechselrichters'}


@regel('selbsttest_geraete', r'^Nach einem Update kennt die Steuerung ')
def r_selbsttest_geraete(L):   # SYSCHECK_V71 SELBSTTEST_GERAETE_V1
    u = L.u70()
    s, p, pm = u['s'], u['p'], u['pm']
    l = s.get('selbsttest') if (S['motor_schweigt_v1'] and isinstance(s, dict) and p is not None and pm <= S['lxc_max_min']) else None
    if not ist_liste(l):
        return []
    a = s.get('aus') if isinstance(s.get('aus'), dict) else {}
    out = []
    for n in l:
        if not isinstance(n, str):
            continue
        g = js(a.get(n)) if isinstance(a.get(n), str) else ''
        m = g[12:].split(' ')[0] if g.startswith('Selbsttest: ') else ''
        w = SELBST_WORT.get(m, ('ein Stellglied' if m.endswith('.entity') else (m if m else 'einen Stand')))
        x = ANZEIGE.get(n, n)
        out.append('Nach einem Update kennt die Steuerung ' + w + ' am ' + x + ' nicht -- ' + x + ' stellt nur noch den Grundzustand, bis ein Stellweg-Test besteht')
    return out


@regel('lxc_zeuge', r'^LXC-Zeuge ', r'^Influx', r'^SG4-Totmann ')
def r_lxc_zeuge(L):   # SYSCHECK_V44 (1)(2)
    e = L.n('aus.platte_frei')
    p, pm = L.platte()
    if p is None:
        return ['LXC-Zeuge fehlt (' + e + ') -- platte.py laeuft nicht: Influx- und SG4-Totmann-Pruefung blind'] if L.anlauf_min() > S['anlauf_min'] else []
    if pm > S['lxc_max_min']:
        return ['LXC-Zeuge platte.py still seit ' + js(pm) + ' min (Grenze ' + js(S['lxc_max_min']) + ') -- Influx- und SG4-Totmann-Pruefung blind']
    out = []
    i_s = p.attributes.get('influx_status')
    if i_s is not None:
        ia = fl(p.attributes.get('influx_alter_min'), -1)
        if not js(i_s).startswith('OK'):
            out.append('Influx: ' + js(i_s)[:120] + ' -- die Messreihen fuer Kalibrierung und Modell enden still')
        elif ia < 0 or ia > S['influx_max_min']:
            out.append('Influx schreibt nicht: juengster Netzzaehler-Punkt ' + js(ii(ia)) + ' min alt (Grenze ' + js(S['influx_max_min']) + ') -- HA-Integration InfluxDB pruefen, sonst fehlt die Messsaison')
    ss = p.attributes.get('sg4_status')
    if ss is not None:
        so = fl(p.attributes.get('sg4_auto_off_s'), -1)
        lo, hi = S['sg4_auto_off_min_s'], S['sg4_auto_off_max_s']
        if not js(ss).startswith('OK'):
            out.append('SG4-Totmann ungeprueft: ' + js(ss)[:120])
        elif so < lo or so > hi:
            out.append('SG4-Totmann ' + ('aus' if so <= 0 else ('zu kurz' if so < lo else 'zu lang')) + ': auto_off ' + js(ii(so)) + ' s am Shelly (SOLL ' + js(lo) + '..' + js(hi) + ') -- '
                       + ('SG4 faellt mitten im Lauf ab' if 0 < so < lo else 'bei totem HA heizt die WP weiter'))
    return out


@regel('byd_schreibt', r'^BYD-Manager schreibt nicht: ')
def r_byd_schreibt(L):   # SYSCHECK_V44 (3)
    b = L.z(L.n('aus.byd_manager_modus'))
    if b is None or b.state in TOT or b.attributes.get('schreibfehler_folge') is None:
        return []
    n = ii(b.attributes.get('schreibfehler_folge'), 0)
    if n >= S['byd_schreibfehler_max']:
        return ['BYD-Manager schreibt nicht: ' + js(n) + ' scharfe Laeufe in Folge mit Gen24-Fehler (seit ' + js(b.attributes.get('schreibfehler_seit'))[11:16] + '): ' + js(b.attributes.get('schreibfehler_letzter'))[:100]]
    return []


@regel('wetter_vorrat', r'^Wetter-Vorrat ')
def r_wetter_vorrat(L):   # SYSCHECK_V55 WETTER_SPEICHER_V1
    e = L.n('aus.waermeplan_48h')
    r = L.a(e, 'wetter_reicht_bis')
    if (L.a(e, 'wetter_quelle') == 'Speicher' and r is not None and ts(r, 0) > 0 and (ts(r, 0) - L.jetzt) / 3600 < S['wetter_vorrat_min_h']
            and not L.u55kein()):
        return ['Wetter-Vorrat reicht nur noch bis ' + tsc(ts(r, 0), '%d.%m. %H:%M') + ' -- der Wetterdienst ist seit ' + tsc(ts(L.a(e, 'wetter_stand'), 0), '%d.%m. %H:%M') + ' nicht erreichbar, danach steht der Waermeplan und mit ihm der Plan']
    return []


@regel('waermeplan', r'^Waermeplan (still seit|ohne Zeitstempel)')
def r_waermeplan(L):   # SYSCHECK_V44 (4), V55
    e = L.n('aus.waermeplan_48h')
    if L.u55kein():
        return []
    w = L.a(e, 'publiziert_um')
    if w is None:
        return ['Waermeplan ohne Zeitstempel (' + e + ') -- der Verteiler plant ohne frischen Waermebedarf'] if L.anlauf_min() > S['anlauf_min'] else []
    m = L.min_seit(w)
    if m > S['schatten_max_min']:
        return ['Waermeplan still seit ' + js(m) + ' min (Grenze ' + js(S['schatten_max_min']) + ') -- waermefelder.py (Cron 5-59/15) laeuft nicht, der Verteiler plant mit altem Waermebedarf']
    return []


@regel('cron_puls', r'^Cron')
def r_cron_puls(L):   # SYSCHECK_V45 (1), V59
    jobs = L.liste('puls_jobs')
    p, pm = L.platte()
    pu = p.attributes.get('puls') if p is not None else None
    if not (pm <= S['lxc_max_min'] and pu is not None):
        return []
    if not isinstance(pu, dict) or not js(p.attributes.get('puls_status')).startswith('OK'):
        return ['Cron-Lebenszeichen blind: ' + js(p.attributes.get('puls_status'))[:120] + ' -- ' + js(len(jobs)) + ' Cron-Jobs ohne Waechter (cron_puls.py --puls-init)']
    g = {'1min': S['puls_1min_max_min'], '5min': S['puls_5min_max_min'], 'std': S['puls_std_max_min'], 'tag': S['puls_tag_max_min']}
    out = []
    for j, kl in jobs:
        x = pu.get(j)
        gg = g.get(kl, S['puls_1min_max_min'])
        if ist_liste(x) and len(x) == 2 and isinstance(x[0], (int, float)) and x[0] > gg:
            out.append('Cron ' + js(j) + ' ohne Lebenszeichen seit ' + js(ii(x[0])) + ' min (Grenze ' + js(gg) + ') -- Job tot oder Cron-Zeile weg (~/puls/' + js(j) + ')')
    return out


@regel('freigabe', r'^Freigabe fehlt: ')
def r_freigabe(L):   # SYSCHECK_V57 FREIGABE_V1
    p, pm = L.platte()
    if not (pm <= S['lxc_max_min'] and js(p.attributes.get('freigaben_status')).startswith('FEHLT')):
        return []
    f = p.attributes.get('freigaben_fehlen')
    it = isinstance(f, (list, tuple, dict))
    t = (', '.join(js(x) for x in f) if it else js(f))[:150]
    alle_treiber = ist_liste(f) and len(f) > 0 and all(re.match('^treiber/', js(x)) for x in f)
    k = L.text('freigabe_klammer', '(Marker-Datei weg; neu anlegen ist Sache des Admins)')
    return ['Freigabe fehlt: ' + t + ((' -- dieser Teil liest den Plan wieder auf dem alten Weg ' + k) if alle_treiber else (' -- dieser Teil steuert nicht mehr ' + k))]


@regel('rollen', r'^Rolle')
def r_rollen(L):   # SYSCHECK_V62 ROLLEN_V1
    p, pm = L.platte()
    if not (pm <= S['lxc_max_min'] and L.anlauf_min() > S['anlauf_min'] and js(p.attributes.get('rollen_status')).startswith('BEFUND')):
        return []
    r = p.attributes.get('rollen_befunde')
    if ist_liste(r) and len(r) > 0:
        return [('Rolle ' + js(x)[:140] + ' -- Zuordnung oder Quelle pruefen') if ': ' in js(x) else ('Rollen: ' + js(x)[:40] + ' ohne brauchbaren Wert -- die Liste steht im Zeugen (platte.py)') for x in r]
    return ['Rollen: ' + js(p.attributes.get('rollen_status'))[:100] + ' -- welche, steht nicht im Zeugen (platte.py)']


@regel('ausfall', r'^Ausfall: ')
def r_ausfall(L):   # SYSCHECK_V45 (2), V63
    oh, oz = L.u63()
    es, ec = L.n_opt('d2.status'), L.n_opt('d2.soc')
    d2leer = L.s(es).lower() not in ('online', 'on') and fl(L.s(ec), 100) <= S['d2_leer_pct']
    out = []
    for ref, txt, d2 in (('netz.w', 'Netzzaehler (Gen24): der Zeuge der harten Regel (WP zieht Netz) und die Stopp-Klauseln Netz/Akku sind blind', False),
                         ('d2.modus', 'EcoFlow-Modus: ecoflow_ost_manager kann nicht schalten', True),
                         ('d2.ladegrenze', 'EcoFlow-Ladegrenze: ecoflow_ost_manager kann sie nicht setzen', True)):
        if d2 and oz:
            continue
        e = L.n_opt(ref) if d2 else L.n(ref)
        if e is None:
            continue
        z = L.z(e)
        if z is None:
            if L.anlauf_min() > S['anlauf_min']:
                out.append('Ausfall: ' + e + ' fehlt -- ' + txt)
        elif z.state in ('unavailable', 'unknown') and not (d2 and d2leer):
            m = L.min_seit(z.last_changed)
            if m > S['ausfall_max_min']:
                out.append('Ausfall: ' + e + ' ' + z.state + ' seit ' + js(m) + ' min (Grenze ' + js(S['ausfall_max_min']) + ') -- ' + txt)
    return out


@regel('ecoflow_schreibt', r'^EcoFlow-Manager schreibt nicht: ')
def r_ecoflow_schreibt(L):   # SYSCHECK_V45 (3)
    e = L.z(L.n('ecoflow_ziel_modus'))
    if e is None:
        e = L.z(L.n('ecoflow_modus_alt'))
    if e is None or e.state in TOT or e.attributes.get('schreibfehler_folge') is None:
        return []
    n = ii(e.attributes.get('schreibfehler_folge'), 0)
    letzt = js(e.attributes.get('schreibfehler_letzter'))
    if n >= S['eco_schreibfehler_max'] and 'unavailable' not in letzt.lower():
        return ['EcoFlow-Manager schreibt nicht: ' + js(n) + ' scharfe Laeufe in Folge mit Schreibfehler (seit ' + js(e.attributes.get('schreibfehler_seit'))[11:16] + '): ' + letzt[:100]]
    return []


@regel('ha_fehler', r'^Fehler in der Steuerung um ')
def r_ha_fehler(L):   # SYSCHECK_V56 R09_BEFUND_V1
    f = L.z(L.n('ha_fehler'))
    if f is None or f.attributes.get('tag') != L.heute() or ii(f.state, 0) < S['ha_fehler_ab']:
        return []
    l = js(f.attributes.get('letzter'))
    t = 0
    if re.match('([01][0-9]|2[0-3]):[0-5][0-9] ', l):
        h = dt.datetime.fromtimestamp(L.jetzt).astimezone()
        t = h.replace(hour=int(l[:2]), minute=int(l[3:5]), second=0, microsecond=0).timestamp()
    if t > 0 and t <= L.jetzt + 60 and (L.jetzt - t) / 60 <= S['ha_fehler_befund_min']:
        return ['Fehler in der Steuerung um ' + l[:5] + ' (' + js(ii(f.state, 0)) + ' heute): ' + l[6:150] + ' -- Einzelheiten in ha core logs']
    return []


@regel('lastprofil', r'^Lastprofil der Planung ')
def r_lastprofil(L):   # SYSCHECK_V67 LAST_QUELLE_V1
    e = L.n('aus.zeitreihe_plan_48h')
    pu, q = L.a(e, 'publiziert_um'), L.a(e, 'last_quelle')
    if q is None or pu is None or (L.jetzt - ts(pu, 0)) / 60 > S['lxc_max_min']:
        return []
    t = js(q)
    if not (t == 'OK' or t.startswith('OK:') or t.startswith('ZU WENIG')):
        return ['Lastprofil der Planung gestoert: ' + t[:100] + ' -- die 48-h-Reihe rechnet ohne gemessene Grundlast']
    return []


@regel('motor_schweigt', r'^Motor antwortet nicht seit ', '<T:motor_schweigt>')
def r_motor_schweigt(L):   # SYSCHECK_V71 SCHUTZ_AUSSEN_V1 -- der Text; der Filter auf die uebrigen Befunde steht in rechne()
    s = L.z(L.n('motor_schweigt'))
    if not (S['motor_schweigt_v1'] and s is not None and s.state == 'on'):
        return []
    t = s.attributes.get('text')
    if isinstance(t, str) and len(t) > 0:
        return [t[:220]]
    sz = ts(s.attributes.get('seit'), 0)
    return [('Motor antwortet nicht seit ' + (tsc(sz, '%H:%M') if sz > 0 else '?'))[:220]]


V71_FILTER = re.compile(r'^(Kein Plan: |LXC |Waermeplan still|Waermeplan ohne Zeitstempel|Deckel-Zeuge seit |Die Vorgabe aus dem Plan kommt nicht an|Vorgabe aus dem Plan: )|.*: ob die Vorgabe aus dem Plan befolgt wird')

# ---- nicht portiert (Gruppe B: braucht einen Merker im Motor; C: bleibt bei HA) -- ihre YAML-Texte werden nur zugeordnet und gezaehlt ----
NICHT_PORTIERT = [
    ('auto_deckel_rueckfall', 'B', 'Vortakt-Befunde (V69 HALTEN) und Not-Aus-Nachlauf', (r'^Auto-Deckel scharf, aber im R',)),
    ('byd_rueckfall', 'B', 'Vortakt-Befunde (V69 HALTEN)', (r'^BYD-Manager im R',)),
    ('treiber_kanal', 'B', 'Vortakt-Befunde (V68 HALTEN) und Folge-Unterdrueckung', (r'^Vorgabe aus dem Plan: ', r'^Die Vorgabe aus dem Plan kommt nicht an', r'^.*: ob die Vorgabe aus dem Plan befolgt wird',
                                                                                   r'^.* folgt der Vorgabe aus dem Plan nicht, obwohl freigegeben: ', r'^.* stellt nach Sicherheitsregeln: ')),
    ('evcc_hut', 'B', 'HALTEN aus befund_reif (V66)', (r'^evcc kann den Hausakku mitsteuern',)),
    ('luefter_folge', 'B', 'Merker luefter_soll_seit (V32)', (r'^Luefter folgt der Politik nicht',)),
    ('wp_zieht_netz', 'B', 'Merker netz_ok_zuletzt (V48)', (r'^WP zieht Netz: ',)),
    ('wp_kurzlauf', 'B', 'Merker letzter_start = HA-Start (V37/V46)', (r'^WP Kurzlauf',)),
    ('isg_entry', 'C', 'Zustand des Config-Entry steht nicht in /api/states', (r'^WP-Anbindung: ISG-Entry ',)),
]


def muster_aufloesen(ms, L):
    """Platzhalter: <o:REF> Objekt-Id, <e:REF> Entity, <L:LISTE> Beschriftungen der Liste, <T:motor_schweigt> der Text des Motor-Sensors"""
    out = []
    for m in ms:
        try:
            def ers(x):
                art, ref = x.group(1), x.group(2)
                if art == 'o':
                    return re.escape(obj(L.n(ref)))
                if art == 'e':
                    return re.escape(L.n(ref))
                if art == 'L':
                    return '(' + '|'.join(re.escape(js(z[0])) for z in L.liste(ref)) + ')'
                if art == 'T':
                    t = L.a(L.n(ref), 'text')
                    if not (isinstance(t, str) and t):
                        raise NichtDa('kein Text')
                    return re.escape(t[:220]) + '$'
                raise NichtDa(art)
            out.append(re.compile(re.sub(r'<([oeLT]):([a-z0-9_.\[\]]+)>', ers, m)))
        except NichtDa:
            continue
    return out


def rechne(L):
    """-> {schluessel: {'texte': [...], 'np': None|Grund}} fuer alle Regeln der Gruppe A, mit dem Filter V71 am Ende"""
    erg = {}
    for k, f, _ in REGELN:
        try:
            erg[k] = {'texte': [js(t) for t in f(L)], 'np': None}
        except NichtDa as e:
            erg[k] = {'texte': [], 'np': 'nicht da: %s' % e}
        except Exception as e:
            erg[k] = {'texte': [], 'np': 'Fehler: %s: %s' % (type(e).__name__, str(e)[:120])}
    if erg.get('motor_schweigt', {}).get('texte'):
        for k, r in erg.items():
            if k != 'motor_schweigt':
                r['texte'] = [t for t in r['texte'] if not V71_FILTER.match(t)]
    return erg


def zuordnen(yaml_texte, L):
    """YAML-Texte -> ({schluessel: [texte]}, ohne_regel[], mehrdeutig[])"""
    alle = [(k, muster_aufloesen(ms, L)) for k, _, ms in REGELN] + [(k, muster_aufloesen(ms, L)) for k, _, _, ms in NICHT_PORTIERT]
    zu = collections.OrderedDict((k, []) for k, _ in alle)
    ohne, mehr = [], []
    for y in yaml_texte:
        u = rueck(js(y))
        t = [k for k, ms in alle if any(m.match(u) for m in ms)]
        if not t:
            ohne.append(js(y))
            continue
        if len(t) > 1:
            mehr.append(js(y))
        zu[t[0]].append(js(y))
    return zu, ohne, mehr


def vergleich(erg, yaml_texte, L, vorher=None):
    """-> Ergebnis-Dict (ohne Kopf): je Regel befund/texte/yaml/vergleich/anders_folge, nicht portierte, Zahlen"""
    lesbar = yaml_texte is not None
    zu, ohne, mehr = zuordnen(yaml_texte or [], L)
    vr = (vorher or {}).get('regeln') if isinstance(vorher, dict) else None
    vr = vr if isinstance(vr, dict) else {}
    regeln = collections.OrderedDict()
    z = collections.Counter()
    for k, _, _ in REGELN:
        r = erg[k]
        py = [worte(t) for t in r['texte']]
        ya = zu.get(k, [])
        if r['np']:
            bef, vg = 'nicht_pruefbar', 'offen'
        else:
            bef = 'ja' if py else 'nein'
            vg = ('gleich' if collections.Counter(map(norm, py)) == collections.Counter(map(norm, ya)) else 'anders') if lesbar else 'offen'
        alt = vr.get(k) if isinstance(vr.get(k), dict) else {}
        af = (ii(alt.get('anders_folge'), 0) + 1) if vg == 'anders' else 0
        regeln[k] = {'gruppe': 'A', 'befund': bef, 'grund': r['np'], 'texte': py, 'yaml': ya, 'vergleich': vg, 'anders_folge': af}
        z[bef] += 1
        z[vg] += 1
        if af >= 2:
            z['anders_stehend'] += 1
    np_ = collections.OrderedDict()
    for k, g, grund, _ in NICHT_PORTIERT:
        np_[k] = {'gruppe': g, 'grund': grund, 'yaml': zu.get(k, [])}
    zahlen = {'regeln': len(REGELN), 'befund': z['ja'], 'ohne_befund': z['nein'], 'nicht_pruefbar': z['nicht_pruefbar'], 'gleich': z['gleich'],
              'anders': z['anders'], 'anders_stehend': z['anders_stehend'], 'offen': z['offen'], 'nicht_portiert': len(NICHT_PORTIERT),
              'yaml_befunde': len(yaml_texte or []), 'yaml_ohne_regel': len(ohne), 'yaml_mehrdeutig': len(mehr)}
    return {'regeln': regeln, 'nicht_portiert': np_, 'yaml_ohne_regel': ohne, 'yaml_mehrdeutig': mehr, 'zahlen': zahlen}


def yaml_lesen(L):
    """-> (Texte oder None, Kopf) aus dem Systemcheck-Sensor (Name aus der Tabelle); None = nicht vergleichbar (fehlt, alt, kein Attribut)"""
    e = L.n_opt('systemcheck')
    o = L.z(e)
    if o is None:
        return None, {'lesbar': False, 'grund': 'sensor nicht da' if e else 'nicht in der Standort-Tabelle'}
    b = o.attributes.get('befunde')
    st = ts(o.attributes.get('stand'), 0)
    k = {'lesbar': False, 'version': o.attributes.get('version'), 'stand': o.attributes.get('stand'), 'alter_s': int(L.jetzt - st) if st > 0 else None}
    if not ist_liste(b):
        k['grund'] = 'kein Attribut befunde'
        return None, k
    if st <= 0 or L.jetzt - st > YAML_ALTER_MAX_S:
        k['grund'] = 'YAML-Waechter steht (stand alt oder fehlt)'
        return None, k
    k['lesbar'] = True
    k['grund'] = None
    return [js(x) for x in b], k


# ---- Laufzeit ----
def heim():
    return os.path.expanduser('~')


def namen_lesen(pfad=None):
    """-> (Tabelle, Fehler oder None). Fehlt sie: leere Tabelle (alle Namen 'nicht da'), Fehler genannt."""
    p = pfad or os.path.join(os.path.dirname(os.path.abspath(__file__)), NAMEN_DATEI)
    try:
        with open(p, encoding='utf-8') as f:
            d = json.load(f)
    except FileNotFoundError:
        return {}, 'Standort-Tabelle fehlt'
    except (OSError, ValueError) as e:
        return {}, 'Standort-Tabelle unlesbar (%s)' % type(e).__name__
    if not isinstance(d, dict) or d.get('fassung') != NAMEN_FASSUNG:
        return {}, 'Standort-Tabelle in fremder Fassung'
    return d, None


def katalog_laden():
    """basis.anlage aus dem Ordner ueber diesem Skript (live ~/basis; ein Kandidat liest seinen eigenen) -> (Katalog oder None, Fehler)"""
    oben = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if oben not in sys.path:
        sys.path.insert(0, oben)
    try:
        from basis import anlage
        anlage.katalog()
        return Katalog(anlage), None
    except Exception as e:
        return None, 'Katalog nicht lesbar (%s)' % type(e).__name__


def ha_lesen():
    """-> {entity_id: zustand} ueber basis.zugang/basis.ha (ein GET /api/states, Zeitgrenze HA_ZEIT_S)"""
    from basis import ha, zugang
    return ha.HA(*zugang.ha_zugang(), timeout=HA_ZEIT_S).zustaende()


def schreibe_atomar(pfad, d):
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix='.waechter_', dir=os.path.dirname(pfad))
    try:
        with os.fdopen(fd, 'w', encoding='ascii') as f:
            json.dump(d, f, ensure_ascii=True, sort_keys=False, indent=1)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, 0o644)
        os.replace(tmp, pfad)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def vorher_lesen(pfad):
    try:
        with open(pfad, encoding='ascii') as f:
            d = json.load(f)
        return d if isinstance(d, dict) and d.get('fassung') == DATEI_FASSUNG else None
    except (OSError, ValueError):
        return None


def lauf(home=None, jetzt=None, lies=None, namen=None, katalog=None):
    """ein Takt -> (Ergebnis-Dict, Pfad). lies/namen/katalog fuer den Selbsttest; live: HA, Tabelle, basis.anlage."""
    home = home or heim()
    pfad = os.path.join(home, AUSGABE)
    t0 = time.time()
    jetzt = time.time() if jetzt is None else jetzt
    vorher = vorher_lesen(pfad)
    kopf = {'fassung': DATEI_FASSUNG, 'code': VERSION, 'gerechnet_um': dt.datetime.fromtimestamp(jetzt).astimezone().isoformat(timespec='seconds'),
            'erster_lauf': (vorher or {}).get('erster_lauf') or dt.datetime.fromtimestamp(jetzt).astimezone().isoformat(timespec='seconds'),
            'laeufe': ii((vorher or {}).get('laeufe'), 0) + 1, 'meldet': False}
    fehl = []
    if namen is None:
        namen, nf = namen_lesen()
        if nf:
            fehl.append(nf)
    if katalog is None:
        katalog, kf = katalog_laden()
        if kf:
            fehl.append(kf)
    try:
        Z = (lies or ha_lesen)()
        if not isinstance(Z, dict) or not Z:
            raise ValueError('keine Zustaende')
    except Exception as e:
        d = dict(kopf, ok=False, grund='HA nicht lesbar (%s)' % type(e).__name__, hinweise=fehl, dauer_s=round(time.time() - t0, 2))
        schreibe_atomar(pfad, d)
        return d, pfad
    L = Lage(Z, jetzt, namen, katalog)
    erg = rechne(L)
    yt, yk = yaml_lesen(L)
    v = vergleich(erg, yt, L, vorher)
    d = dict(kopf, ok=True, grund=None, hinweise=fehl, yaml=yk, zustaende=len(Z), **v)
    d['dauer_s'] = round(time.time() - t0, 2)
    schreibe_atomar(pfad, d)
    return d, pfad


def zeile(d):
    if not d.get('ok'):
        return 'WAECHTER %s FEHL %s' % (VERSION, d.get('grund'))
    z = d['zahlen']
    return ('WAECHTER %s %s regeln %d befund %d nicht_pruefbar %d gleich %d anders %d (stehend %d) offen %d . yaml %d ohne_regel %d mehrdeutig %d . %.1f s'
            % (VERSION, d['gerechnet_um'][11:19], z['regeln'], z['befund'], z['nicht_pruefbar'], z['gleich'], z['anders'], z['anders_stehend'], z['offen'],
               z['yaml_befunde'], z['yaml_ohne_regel'], z['yaml_mehrdeutig'], d.get('dauer_s') or 0))


def auszug_zustaende(aus):
    """Zustands-Auszug (eingang/zustaende.json: state, last_updated, unit_of_measurement ...) -> Form von /api/states (wie waechter_stand)"""
    Z = {}
    for e, v in aus.items():
        if not isinstance(v, dict):
            continue
        if 'attributes' in v:
            Z[e] = dict(v)
        else:
            lu = v.get('last_updated') or '2026-11-10T09:07:06+00:00'
            Z[e] = {'state': v.get('state'), 'last_updated': lu, 'last_changed': lu,
                    'attributes': {k: v[k] for k in ('unit_of_measurement', 'device_class', 'state_class', 'friendly_name') if k in v}}
    return Z


def nachlauf(min_ab, home=None, jetzt=None):
    """ein-Nachlauf: 'NACHLAUF ANDERS n ...' -- rc 0 erst, wenn der Waechter seit min_ab Minuten laeuft, frisch ist und kein Vergleich stehend anders ist"""
    pfad = os.path.join(home or heim(), AUSGABE)
    jetzt = time.time() if jetzt is None else jetzt
    d = vorher_lesen(pfad)
    if d is None:
        print('NACHLAUF FEHL: keine Datei der Fassung %s' % DATEI_FASSUNG)
        return 1
    seit = (jetzt - ts(d.get('erster_lauf'), jetzt)) / 60
    alter = (jetzt - ts(d.get('gerechnet_um'), 0)) / 60
    z = d.get('zahlen') or {}
    print('NACHLAUF ANDERS %s (stehend %s) GLEICH %s OFFEN %s von %s Regeln . seit %.0f min, Datei %.0f min alt, ok %s'
          % (z.get('anders'), z.get('anders_stehend'), z.get('gleich'), z.get('offen'), z.get('regeln'), seit, alter, d.get('ok')))
    if not d.get('ok') or alter > 12:
        return 1
    if seit < min_ab:
        return 1
    return 0 if z.get('anders_stehend') == 0 else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description='Waechter im Motor (lesend, parallel zum YAML)')
    ap.add_argument('--cron', action='store_true')
    ap.add_argument('--datei')
    ap.add_argument('--uhr')
    ap.add_argument('--namen')
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--nachlauf', type=float)
    ap.add_argument('--selbsttest', action='store_true')
    a = ap.parse_args(argv)
    if a.selbsttest:
        return selbsttest()
    if a.nachlauf is not None:
        return nachlauf(a.nachlauf)
    if a.datei:
        with open(a.datei, encoding='utf-8') as f:
            Z = auszug_zustaende(json.load(f))
        namen, nf = namen_lesen(a.namen)
        kat, kf = katalog_laden()
        jetzt = ts(a.uhr) if a.uhr else time.time()
        L = Lage(Z, jetzt, namen, kat)
        erg = rechne(L)
        if a.json:
            print(json.dumps({k: v for k, v in erg.items()}, ensure_ascii=True, indent=1))
        else:
            for k, v in erg.items():
                print('%-20s %s %s' % (k, 'NP ' + v['np'] if v['np'] else ('JA ' if v['texte'] else 'nein'), ' | '.join(v['texte'])[:200]))
            print('DATEI regeln %d befund %d nicht_pruefbar %d%s' % (len(erg), sum(1 for v in erg.values() if v['texte']), sum(1 for v in erg.values() if v['np']),
                                                                     ''.join(' (%s)' % x for x in (nf, kf) if x)))
        return 0
    if a.cron:
        try:
            d, _ = lauf()
        except Exception:
            traceback.print_exc()
            print('WAECHTER %s FEHL Ausnahme' % VERSION)
            return 1
        print(zeile(d))
        return 0
    ap.print_help()
    return 2


# ---- Selbsttest: feste Lagen je Regel (an/aus/nicht pruefbar), feste Uhr, Ortszeit Europe/Berlin ----
# Eine Lage ist BASIS (alles gesund: jede Regel schweigt) plus Aenderungen je Fall. Eingaenge als Verweise (Katalog- oder Tabellen-
# Schluessel, 'praefix+rest' fuer die Integrations-Praefixe), Zeiten relativ zur Uhr: {T-120} ISO-Zeit, {E+60} Sekunden (Zahl),
# {EI+60} Sekunden als Text (ganzzahlig), {H-600} HH:MM, {D} / {D-1} Datum, {DEL} Attribut entfernen. Das Gate ein/claude/
# waechter_motor_gate.py stellt dieselben Lagen mit den echten Namen des Standorts und vergleicht je Regel mit dem YAML.
SELBST_UHR = '2026-11-10T11:35:00+01:00'
DEL = '{DEL}'

BASIS = {
    'wp.sg_zustand': {'s': '2', 'lc': 3600}, 'wp.sg4': {'s': 'off', 'lc': 3600}, 'wp.verdichter': {'s': 'off', 'lc': 3600},
    'automation_wp_steuerung': {'s': 'on'}, 'automation_wp_heartbeat': {'s': 'on', 'a': {'last_triggered': '{T-300}'}},
    'pv.faktor_7t': {'s': '0.9', 'a': {'status': 'ok', 'stand': '{T-60}'}},
    'pv.prognose_rest_kwh': {'s': '10.0'}, 'pv_rest_real': {'s': '9.0'}, 'pv.prognose_morgen_kwh': {'s': '20.0'}, 'pv_morgen_real': {'s': '18.0'},
    'pv.zaehler_tag[0]': {'s': '5.0'}, 'pv.zaehler_tag[1]': {'s': '5.0'}, 'pv.zaehler_tag[2]': {'s': '5.0'},
    'pv.heute_kwh': {'s': '15.0', 'a': {'unit_of_measurement': 'kWh'}},
    'sonne': {'s': 'above_horizon', 'a': {'elevation': 20}}, 'pv_leistung_solarnet': {'s': '2000'},
    'wr_ausfall': {'s': 'off'}, 'pv_prognose_ausfall': {'s': 'off'},
    'byd_pool': {'s': 'ok', 'a': {'lauf': '{T-300}'}}, 'deckel_grund': {'s': 'ok', 'a': {'lauf': '{T-300}'}},
    'ecoflow_ziel_modus': {'s': 'ok', 'a': {'lauf': '{T-300}', 'schreibfehler_folge': 0}},
    'aus.zeitreihe_plan_48h': {'s': 'ok', 'a': {'publiziert_um': '{T-300}', 'kennlinie_status': 'OK', 'engpass_70': 1, 'engpass_80': 1, 'engpass_90': 1,
                                                'engpass_100': 1, 'netz_70': 1, 'netz_80': 1, 'netz_90': 1, 'netz_100': 1, 'wp_rang_status': 'OK',
                                                'wp_rang_tag': '{D}', 'wp_rang': [1, 2], 'last_quelle': 'OK: gemessen'}},
    'aus.zeitstrahl': {'s': 'ok', 'a': {'stand': '{T-300}'}},
    'aus.verteiler': {'s': 'OK', 'lu': 300, 'a': {'status': 'OK', 'z4b_status': 'OK', 'delta2_status': 'OK', 'stand': '{T-300}', 'auto_frei': {'auto_fehler': 'OK'}}},
    'wp.aufnahme_w': {'s': '0', 'a': {'quelle': 'Messung', 'stand': '{T-60}'}}, 'wp.bedarf_heute_kwh': {'s': '30'},
    'zaehler.wp_stopp_hart': {'s': '0'}, 'zaehler.wp_stopp_weich': {'s': '0'}, 'counter_stopp_heartbeat': {'s': '0'},
    'pv.prognose_morgen_daecher_kwh[0]': {'s': '5.0'}, 'pv.prognose_morgen_daecher_kwh[1]': {'s': '5.0'}, 'pv.prognose_morgen_daecher_kwh[2]': {'s': '5.0'},
    'wp_pth_kw': {'s': '6.5'}, 'isg_sole': {'s': '5.0'}, 'isg_vorlauf': {'s': '30.0'}, 'isg_volumenstrom': {'s': '1.0'}, 'wp_thermisch_live': {'s': '0'},
    'aussen_quellen': {'s': '2'}, 'regler.pv_guete_p25': {'s': '0.8'},
    'regler.wp_bedarf_gerade_a': {'s': '100'}, 'regler.wp_bedarf_gerade_b': {'s': '5'}, 'regler.wp_heizgrenze': {'s': '15'},
    'tagesbedarf_dyn': {'s': '10', 'a': {'stand': '{T-3600}', 'fehler': 'OK'}},
    'd2.status': {'s': 'online', 'lc': 3600}, 'd2.soc': {'s': '50'}, 'd2.modus': {'s': 'storage'}, 'd2.ladegrenze': {'s': '80'},
    'luefter_politik': {'s': '0.5', 'a': {'urteil': 'aus | kein Bedarf', 'version': 'LUEFTER_POLITIK_V3'}},
    'luefter_tor': {'s': '999', 'a': {'sperre': 'false', 'urteil': 'frei', 'version': 'LUEFTER_TOR_V2'}},
    'luefter_kreisfolge': {'s': '0', 'a': {'kreis_roh': 'an', 'deckel': 15, 'version': 'LUEFTER_KREISFOLGE_V1'}},
    'luefter_ueberschuss': {'s': '0', 'a': {'version': 'LUEFTER_UEBERSCHUSS_V1'}},
    'luefter_aktor': {'s': 'off'}, 'luefter_automat': {'s': 'on'}, 'luefter_kreis_max': {'s': '15'},
    'anlauf': {'s': 'an', 'lc': 7200},
    'kreis_ng': {'s': '5', 'a': {'stand': '{T-60}', 'fehler': 'OK', 'abweichung': '', 'pumpe_unbekannt': False, 'pumpe_roh': 'aus'}},
    'kreis_haus': {'s': '5', 'a': {'stand': '{T-60}', 'fehler': 'OK', 'pumpe_unbekannt': False, 'pumpe_roh': 'aus'}},
    'haus_mittel': {'s': '21.0'}, 'haus_min': {'s': '20.5'}, 'haus_max': {'s': '21.5'},
    'aus.deckel_zeuge': {'s': '{T-300} | OK | Zeuge'}, 'aus.deckel_rc1_heute': {'s': '0'}, 'aus.deckel_rc2_heute': {'s': '0'},
    'kpi_holz': {'s': 'nein'}, 'kpi_waerme_signal': {'s': '1'}, 'kpi_morgen': {'s': '2'}, 'kpi_autarkie': {'s': '80'}, 'kpi_solar': {'s': '30'},
    'akku.deckel_effektiv': {'s': '80'},
    'aus.byd_manager_modus': {'s': 'scharf', 'a': {'auto_deckel_betrieb': 'scharf', 'regler_betrieb': 'scharf', 'schreibfehler_folge': 0, 'verteiler_betrieb': 'scharf'}},
    'akku.floor_wp': {'s': '30', 'lc': 3600, 'a': {'version': 'FLOOR_WP_V2', 'quelle': 'Plan'}},
    'heizstab.w': {'s': '0'}, 'host_disk_free': {'s': '20'},
    'aus.platte_frei': {'s': '13', 'a': {'publiziert_um': '{T-120}', 'influx_status': 'OK', 'influx_alter_min': 1, 'sg4_status': 'OK', 'sg4_auto_off_s': 1200,
                                         'puls_status': 'OK', 'puls': {}, 'freigaben_status': 'OK: 13 Freigaben da', 'rollen_status': 'OK', 'treiber_status': 'OK',
                                         'sperre': {'not_aus_seit': None, 'aus': {}, 'absturz': [], 'selbsttest': []}}},
    'starts_echt': {'s': '1', 'a': {'tag': '{D}'}}, 'starts_heute': {'s': '1'},
    'wp_manager_aktiv': {'s': 'on'}, 'wp_netzbezug_dauer': {'s': 'off'}, 'isg_soll_abweichung': {'s': 'off', 'a': {'abweichung': ''}},
    'regler.holz_aus_bis': {'s': 'x', 'a': {'timestamp': 0}}, 'regler.urlaub_bis': {'s': 'x', 'a': {'timestamp': 0}}, 'regler.urlaub_ab': {'s': 'x', 'a': {'timestamp': 0}},
    'regler.urlaub_auslauf_h': {'s': '6'}, 'regler.urlaub_notgrenze_c': {'s': '14'}, 'regler.urlaub_vorheizen': {'s': 'off'}, 'regler.urlaub_vorheizen_bis': {'s': ''},
    'haus.eg_c': {'s': '20.0'}, 'ng_temp_werkstatt': {'s': '15'}, 'ng_temp_garage': {'s': '15'}, 'ng_temp_raum3': {'s': '15'},
    'regler.heizkurve_haus_wunsch': {'s': '0', 'lc': 3600}, 'hk.schieber_stellwert': {'s': '0', 'lc': 3600},
    'netz.w': {'s': '100', 'lu': 30}, 'eta_praefix+a': {'s': '50'}, 'isg_praefix+a': {'s': '50'},
    'aus.waermeplan_48h': {'s': 'ok', 'a': {'publiziert_um': '{T-300}', 'wetter_quelle': 'Dienst', 'wetter_stand': '{T-300}'}},
    'ha_fehler': {'s': '0', 'a': {'tag': '{D}', 'letzter': ''}}, 'motor_schweigt': {'s': 'off'},
}

U_AN = {'regler.urlaub_bis': {'a': {'timestamp': '{E+86400}'}}, 'regler.urlaub_ab': {'a': {'timestamp': '{E-3600}'}}}   # Urlaub laeuft (ab vorbei)


def _u(**k):
    return dict(U_AN, **k)


def _job(tab, kl):
    return [j for j, k in tab['listen']['puls_jobs'] if k == kl][0]


def _pl(**a):
    return {'aus.platte_frei': {'a': a}}


def _sp(**s):
    return {'aus.platte_frei': {'a': {'sperre': dict({'not_aus_seit': None, 'aus': {}, 'absturz': [], 'selbsttest': []}, **s)}}}


# (Regel, Fall, Aenderungen oder Funktion(Tabelle) -> Aenderungen, Erwartung: [Textanfaenge] genau so viele, oder 'np')
FAELLE = [
    ('sg_ready', 'sg 5', {'wp.sg_zustand': {'s': '5'}}, ['WP-Leseseite tot: sg_ready = 5']),
    ('sg_ready', 'sg fehlt', {'wp.sg_zustand': None}, ['WP-Leseseite tot: sg_ready = unknown']),
    ('sg_ready', 'sg 4 gilt', {'wp.sg_zustand': {'s': '4'}, 'wp.sg4': {'s': 'on'}}, []),
    ('sg4_schalter', 'Schalter unlesbar', {'wp.sg4': {'s': 'unavailable'}}, ['SG4-Schalter nicht lesbar: unavailable']),
    ('sg4_schalter', 'Abweichung 179 s', {'wp.sg4': {'s': 'on', 'lc': 179}}, []),
    ('sg4_schalter', 'Abweichung 180 s', {'wp.sg4': {'s': 'on', 'lc': 180}}, ['SG4-Schalter on, ISG meldet 2']),
    ('sg4_schalter', 'ISG juenger', {'wp.sg4': {'s': 'on', 'lc': 3600}, 'wp.sg_zustand': {'lc': 100}}, []),
    ('sg4_schalter', 'aus bei 4', {'wp.sg4': {'s': 'off', 'lc': 600}, 'wp.sg_zustand': {'s': '4', 'lc': 600}}, ['SG4-Schalter off, ISG meldet 4']),
    ('sg4_schalter', 'an bei 4', {'wp.sg4': {'s': 'on', 'lc': 600}, 'wp.sg_zustand': {'s': '4', 'lc': 600}}, []),
    ('sg4_schalter', 'ISG tot', {'wp.sg4': {'s': 'on', 'lc': 600}, 'wp.sg_zustand': {'s': 'unknown'}}, []),
    ('wp_automationen', 'Steuerung aus', {'automation_wp_steuerung': {'s': 'off'}}, ['{o:automation_wp_steuerung} nicht an: off']),
    ('wp_automationen', 'Heartbeat fehlt', {'automation_wp_heartbeat': None}, ['{o:automation_wp_heartbeat} nicht an: unknown']),
    ('heartbeat', '15 min', {'automation_wp_heartbeat': {'a': {'last_triggered': '{T-900}'}}}, []),
    ('heartbeat', '16 min', {'automation_wp_heartbeat': {'a': {'last_triggered': '{T-960}'}}}, ['Heartbeat 2.0 still seit 16 min']),
    ('heartbeat', 'nie', {'automation_wp_heartbeat': {'a': {'last_triggered': DEL}}}, ['Heartbeat 2.0: noch nie gelaufen']),
    ('faktor', 'tot', {'pv.faktor_7t': {'s': 'unavailable'}}, ['Faktor-Sensor tot (unavailable) -> Konsumenten rechnen 0,85']),
    ('faktor', 'negativ', {'pv.faktor_7t': {'s': '-0.5'}}, ['Faktor-Sensor tot (-0.5)']),
    ('faktor', 'null gilt', {'pv.faktor_7t': {'s': '0'}}, []),
    ('faktor', 'ohne status', {'pv.faktor_7t': {'a': {'status': DEL}}}, ['Faktor: kein status-Attribut']),
    ('faktor', 'status FEHLER', {'pv.faktor_7t': {'a': {'status': 'FEHLER x'}}}, ['Faktor: FEHLER x']),
    ('faktor', 'ohne stand', {'pv.faktor_7t': {'a': {'stand': DEL}}}, ['Faktor: kein stand-Attribut']),
    ('faktor', 'stand 15 min', {'pv.faktor_7t': {'a': {'stand': '{T-900}'}}}, []),
    ('faktor', 'stand 16 min', {'pv.faktor_7t': {'a': {'stand': '{T-960}'}}}, ['Faktor-Sensor eingefroren seit 16 min']),
    ('nenner', 'Nenner heute tot', {'pv.prognose_rest_kwh': {'s': 'unknown'}}, ['Nenner heute tot: unknown']),
    ('nenner', 'Nenner morgen tot', {'pv.prognose_morgen_kwh': {'s': 'none'}}, ['Nenner morgen tot: none']),
    ('nenner', 'real tot', {'pv_rest_real': {'s': 'unavailable'}}, ['{o:pv_rest_real} tot: unavailable']),
    ('nenner', 'real weicht ab', {'pv_rest_real': {'s': '9.03'}}, ['{o:pv_rest_real} = 9.03, soll 9.0 (Nenner x 0.9)']),
    ('nenner', 'real knapp gleich', {'pv_rest_real': {'s': '9.01'}}, []),
    ('nenner', 'Faktor gedeckelt', {'pv.faktor_7t': {'s': '2.0'}}, ['{o:pv_rest_real} = 9.0, soll 14.0 (Nenner x 1.4)', '{o:pv_morgen_real} = 18.0, soll 28.0']),
    ('nenner', 'Faktor tot', {'pv.faktor_7t': {'s': 'unavailable'}}, ['{o:pv_rest_real} = 9.0, soll 8.5 (Nenner x 0.85)', '{o:pv_morgen_real} = 18.0, soll 17.0']),
    ('pv_zaehler', 'Dach A tot bei Sonne', {'pv.zaehler_tag[0]': {'s': 'unavailable'}}, ['{l:pv_zaehler:0} tot: unavailable']),
    ('pv_zaehler', 'Dach A tot, Sonne 3 Grad', {'pv.zaehler_tag[0]': {'s': 'unavailable'}, 'sonne': {'a': {'elevation': 3}}}, []),
    ('pv_zaehler', 'Dach A tot, Sonne 4 Grad', {'pv.zaehler_tag[0]': {'s': 'unavailable'}, 'sonne': {'a': {'elevation': 4}}}, ['{l:pv_zaehler:0} tot']),
    ('pv_zaehler', 'Dach A tot, 300 W', {'pv.zaehler_tag[0]': {'s': 'unavailable'}, 'pv_leistung_solarnet': {'s': '300'}}, []),
    ('pv_zaehler', 'Dach A tot, 301 W', {'pv.zaehler_tag[0]': {'s': 'unavailable'}, 'pv_leistung_solarnet': {'s': '301'}}, ['{l:pv_zaehler:0} tot']),
    ('pv_zaehler', 'Dach B tot nachts', {'pv.zaehler_tag[1]': {'s': 'unknown'}, 'sonne': {'a': {'elevation': -10}}}, ['{l:pv_zaehler:1} tot: unknown']),
    ('pv_zaehler', 'Tag tot', {'pv.heute_kwh': {'s': ''}}, ['{l:pv_zaehler:3} tot: ']),
    ('pv_zaehler', 'ohne Sonne-Entity', {'sonne': None, 'pv.zaehler_tag[2]': {'s': 'unknown'}}, []),
    ('fremde_waechter', 'WR an', {'wr_ausfall': {'s': 'on'}}, ['WR-Ausfall bei Sonne (wr_waechter)']),
    ('fremde_waechter', 'Prognose an', {'pv_prognose_ausfall': {'s': 'on'}}, ['PV-Prognose seit >12 h nicht live (pv_prognose_waechter)']),
    ('fremde_waechter', 'Prognose tot', {'pv_prognose_ausfall': {'s': 'unavailable'}}, ['Waechter {o:pv_prognose_ausfall} tot: unavailable']),
    ('fremde_waechter', 'WR fehlt', {'wr_ausfall': None}, ['Waechter {o:wr_ausfall} tot: unknown']),
    ('lxc_frische', '45 min', {'byd_pool': {'a': {'lauf': '{T-2700}'}}}, []),
    ('lxc_frische', '46 min', {'byd_pool': {'a': {'lauf': '{T-2760}'}}}, ['LXC {l:lxc:0} still seit 46 min']),
    ('lxc_frische', 'ohne Zeitstempel', {'byd_pool': {'a': {'lauf': DEL}}}, ['LXC {l:lxc:0}: kein Zeitstempel (ok)']),
    ('lxc_frische', 'ohne Hausakku', {'byd_pool': {'a': {'lauf': DEL}}, 'deckel_grund': None, 'aus.verteiler': {'a': {'z4b_status': 'OK: kein Hausakku'}}}, []),
    ('lxc_frische', 'ohne Akku-Manager', {'deckel_grund': {'a': {'lauf': '{T-9999}'}}, 'aus.verteiler': {'a': {'z4b_status': 'OK: kein Akku-Manager hier'}}}, []),
    ('lxc_frische', 'Hausakku-Status AUSFALL', {'deckel_grund': {'a': {'lauf': '{T-2760}'}}, 'aus.verteiler': {'a': {'z4b_status': 'AUSFALL: kein Hausakku'}}}, ['LXC {l:lxc:1} still seit 46 min']),
    ('lxc_frische', 'ohne Zusatzakku', {'ecoflow_ziel_modus': {'a': {'lauf': DEL}}, 'aus.verteiler': {'a': {'delta2_status': 'AUS: kein Zusatzakku'}}}, []),
    ('lxc_frische', 'Zusatzakku still', {'ecoflow_ziel_modus': {'a': {'lauf': DEL}}}, ['LXC {l:lxc:2}: kein Zeitstempel']),
    ('lxc_frische', 'Strahl still', {'aus.zeitstrahl': {'a': {'stand': '{T-2760}'}}}, ['LXC {l:lxc:4} still seit 46 min']),
    ('lxc_frische', 'Reihe fehlt', {'aus.zeitreihe_plan_48h': None}, ['LXC {l:lxc:3}: kein Zeitstempel (unknown)']),
    ('wp_aufnahme', 'ohne quelle', {'wp.aufnahme_w': {'a': {'quelle': DEL}}}, ['{o:wp.aufnahme_w}: kein quelle-Attribut (0)']),
    ('wp_aufnahme', 'AUSFALL', {'wp.aufnahme_w': {'a': {'quelle': ' AUSFALL: Shelly '}}}, ['{o:wp.aufnahme_w} AUSFALL: Shelly -> Grundlast rechnet WP = 0 W']),
    ('wp_aufnahme', 'ohne stand', {'wp.aufnahme_w': {'a': {'stand': DEL}}}, ['{o:wp.aufnahme_w}: kein stand-Attribut']),
    ('wp_aufnahme', '15 min', {'wp.aufnahme_w': {'a': {'stand': '{T-900}'}}}, []),
    ('wp_aufnahme', '16 min', {'wp.aufnahme_w': {'a': {'stand': '{T-960}'}}}, ['{o:wp.aufnahme_w} eingefroren seit 16 min']),
    ('wp_bedarf', 'unknown', {'wp.bedarf_heute_kwh': {'s': 'unknown'}}, ['{o:wp.bedarf_heute_kwh} unknown: Mittelwert 24h unlesbar']),
    ('wp_bedarf', 'leer', {'wp.bedarf_heute_kwh': {'s': ''}}, ['{o:wp.bedarf_heute_kwh} : Mittelwert']),
    ('wp_bedarf', 'null gilt', {'wp.bedarf_heute_kwh': {'s': '0'}}, []),
    ('stopp_zaehler', 'hart tot', {'zaehler.wp_stopp_hart': {'s': 'unavailable'}}, ['Stopp-Zaehler {o:zaehler.wp_stopp_hart} unlesbar: unavailable (Paket wp_stopp_zaehler.yaml?)']),
    ('stopp_zaehler', 'Heartbeat fehlt', {'counter_stopp_heartbeat': None}, ['Stopp-Zaehler {o:counter_stopp_heartbeat} unlesbar: unknown']),
    ('open_meteo', 'a unlesbar', {'pv.prognose_morgen_daecher_kwh[0]': {'s': 'unavailable'}}, ['Open-Meteo-Prognose unlesbar: morgen a/b/c = -1 / 5.0 / 5.0']),
    ('open_meteo', 'alle null', {'pv.prognose_morgen_daecher_kwh[0]': {'s': '0'}, 'pv.prognose_morgen_daecher_kwh[1]': {'s': '0'}, 'pv.prognose_morgen_daecher_kwh[2]': {'s': '0'}},
     ['Open-Meteo-Prognose eingefroren: morgen a+b+c = 0.0 kWh']),
    ('open_meteo', 'fast null', {'pv.prognose_morgen_daecher_kwh[0]': {'s': '0'}, 'pv.prognose_morgen_daecher_kwh[1]': {'s': '0'}, 'pv.prognose_morgen_daecher_kwh[2]': {'s': '0.1'}}, []),
    ('pth_soll', '6.6', {'wp_pth_kw': {'s': '6.6'}}, ['{o:wp_pth_kw} = 6.6, soll 6.5']),
    ('pth_soll', 'tot', {'wp_pth_kw': {'s': 'unavailable'}}, ['{o:wp_pth_kw} = unavailable, soll 6.5']),
    ('pth_soll', 'fast gleich', {'wp_pth_kw': {'s': '6.5005'}}, []),
    ('pth_soll', 'knapp daneben', {'wp_pth_kw': {'s': '6.5012'}}, ['{o:wp_pth_kw} = 6.5012, soll 6.5']),
    ('kennfeld', 'Sole tot', {'isg_sole': {'s': 'unavailable'}}, ['Kennfeld-Quelle Sole tot: unavailable -> COP und P_th still weg']),
    ('kennfeld', 'Volumenstrom fehlt', {'isg_volumenstrom': None}, ['Kennfeld-Quelle Volumenstrom tot: unknown']),
    ('kennfeld', 'P_th tot im Lauf', {'wp.verdichter': {'s': 'on'}, 'wp_thermisch_live': {'s': 'unavailable'}}, ['P_th tot bei laufendem Verdichter: unavailable']),
    ('kennfeld', 'P_th tot ohne Lauf', {'wp_thermisch_live': {'s': 'unavailable'}}, []),
    ('aussenfuehler', 'fehlt', {'aussen_quellen': None}, ['n-Sensor Aussenfuehler unlesbar: none -> die Zahl der Quellen ist blind']),
    ('aussenfuehler', 'unknown', {'aussen_quellen': {'s': 'unknown'}}, ['n-Sensor Aussenfuehler unlesbar: unknown']),
    ('aussenfuehler', 'null', {'aussen_quellen': {'s': '0'}}, ['KEIN Aussenfuehler lesbar (n = 0)']),
    ('aussenfuehler', 'eine 6 h', {'aussen_quellen': {'s': '1', 'lc': 21600}}, []),
    ('aussenfuehler', 'eine 6,1 h', {'aussen_quellen': {'s': '1', 'lc': 21960}}, ['nur 1 von 2 Aussenfuehlern ETA/ISG, seit 6.1 h']),
    ('aussenfuehler', 'zwei', {'aussen_quellen': {'s': '2', 'lc': 99999}}, []),
    ('pv_guete', '0.5 gilt', {'regler.pv_guete_p25': {'s': '0.5'}}, []),
    ('pv_guete', '0.49', {'regler.pv_guete_p25': {'s': '0.49'}}, ['{o:regler.pv_guete_p25} = 0.49 (ausserhalb 0,5..1,2)']),
    ('pv_guete', '1.2 gilt', {'regler.pv_guete_p25': {'s': '1.2'}}, []),
    ('pv_guete', '1.21', {'regler.pv_guete_p25': {'s': '1.21'}}, ['{o:regler.pv_guete_p25} = 1.21']),
    ('pv_guete', 'tot', {'regler.pv_guete_p25': {'s': 'unknown'}}, ['{o:regler.pv_guete_p25} = unknown']),
    ('b2_quelle', 'a 50 gilt', {'regler.wp_bedarf_gerade_a': {'s': '50'}}, []),
    ('b2_quelle', 'a 49.9', {'regler.wp_bedarf_gerade_a': {'s': '49.9'}}, ['{o:regler.wp_bedarf_gerade_a} = 49.9 (unlesbar oder ausserhalb 50..200)']),
    ('b2_quelle', 'a 200.1', {'regler.wp_bedarf_gerade_a': {'s': '200.1'}}, ['{o:regler.wp_bedarf_gerade_a} = 200.1']),
    ('b2_quelle', 'b 12 gilt', {'regler.wp_bedarf_gerade_b': {'s': '12'}}, []),
    ('b2_quelle', 'b 1.9', {'regler.wp_bedarf_gerade_b': {'s': '1.9'}}, ['{o:regler.wp_bedarf_gerade_b} = 1.9 (unlesbar oder ausserhalb 2..12)']),
    ('b2_quelle', 'Heizgrenze 21', {'regler.wp_heizgrenze': {'s': '21'}}, ['{o:regler.wp_heizgrenze} = 21 (unlesbar oder ausserhalb 10..20)']),
    ('b2_quelle', 'a unlesbar', {'regler.wp_bedarf_gerade_a': {'s': 'inf'}}, ['{o:regler.wp_bedarf_gerade_a} = inf']),
    ('tagesbedarf', 'fehlt', {'tagesbedarf_dyn': None}, ['Tagesbedarf-Schatten FEHLT: {e:tagesbedarf_dyn} nicht in der Registry (Paket {o:tagesbedarf_dyn}.yaml?)']),
    ('tagesbedarf', 'ohne stand still', {'tagesbedarf_dyn': {'a': {'stand': DEL, 'fehler': 'FEHLT: x'}}}, []),
    ('tagesbedarf', '26 h', {'tagesbedarf_dyn': {'a': {'stand': '{T-93600}'}}}, []),
    ('tagesbedarf', '26,1 h', {'tagesbedarf_dyn': {'a': {'stand': '{T-93960}'}}}, ['Tagesbedarf-Schatten seit 26.1 h ohne Lauf']),
    ('tagesbedarf', 'ohne fehler', {'tagesbedarf_dyn': {'a': {'fehler': DEL}}}, ['Tagesbedarf-Schatten: Fehlerkanal None']),
    ('tagesbedarf', 'fehler FEHLT', {'tagesbedarf_dyn': {'a': {'fehler': 'FEHLT: Reihe'}}}, ['Tagesbedarf-Schatten: Fehlerkanal FEHLT: Reihe']),
    ('tagesbedarf', 'fehler leer', {'tagesbedarf_dyn': {'a': {'fehler': ''}}}, ['Tagesbedarf-Schatten: Fehlerkanal ']),
    ('delta2', 'offline voll', {'d2.status': {'s': 'offline'}}, ['Delta 2 offline ({o:d2.status} = offline) -> ecoflow_ost_manager im Fail-safe storage']),
    ('delta2', 'offline leer 24 h', {'d2.status': {'s': 'offline', 'lc': 86400}, 'd2.soc': {'s': '20'}}, []),
    ('delta2', 'offline leer 24 h 1 min', {'d2.status': {'s': 'offline', 'lc': 86460}, 'd2.soc': {'s': '20'}}, ['Delta 2 seit 24 h leer und offline']),
    ('delta2', 'offline 21 %', {'d2.status': {'s': 'offline', 'lc': 60}, 'd2.soc': {'s': '21'}}, ['Delta 2 offline ({o:d2.status} = offline)']),
    ('delta2', 'offline 20 % kurz', {'d2.status': {'s': 'offline', 'lc': 60}, 'd2.soc': {'s': '20'}}, []),
    ('delta2', 'ON gross', {'d2.status': {'s': 'ON'}}, []),
    ('delta2', 'ohne Zusatzakku', {'d2.status': {'s': 'offline'}, 'aus.verteiler': {'a': {'delta2_status': 'AUS: kein Zusatzakku'}}}, []),
    ('delta2', 'Ladung unlesbar', {'d2.status': {'s': 'unavailable'}, 'd2.soc': {'s': 'unavailable'}}, ['Delta 2 offline ({o:d2.status} = unavailable)']),
    ('luefter_politik', 'ohne urteil', {'luefter_politik': {'a': {'urteil': DEL}}}, ['Luefter-Politik: Attribut urteil nicht lesbar']),
    ('luefter_politik', 'urteil FEHLER', {'luefter_politik': {'a': {'urteil': 'aus | FEHLER: x'}}}, ['Luefter-Politik: aus | FEHLER: x']),
    ('luefter_politik', '15 min', {'luefter_politik': {'lu': 900}}, []),
    ('luefter_politik', '16 min', {'luefter_politik': {'lu': 960}}, ['Luefter-Politik eingefroren seit 16 min (Grenze 15)']),
    ('luefter_politik', 'fremde Version', {'luefter_politik': {'a': {'version': 'X_V1'}}}, ['Luefter-Politik: fremde Version X_V1']),
    ('luefter_politik', 'fehlt', {'luefter_politik': None}, ['Luefter-Politik: Attribut urteil nicht lesbar', 'Luefter-Politik: Entity fehlt']),
    ('pv_wh', 'Anlauf 15 min', {'anlauf': {'lc': 900}, 'pv.heute_kwh': {'a': {'unit_of_measurement': 'Wh'}}}, []),
    ('pv_wh', 'Wh', {'anlauf': {'lc': 960}, 'pv.heute_kwh': {'a': {'unit_of_measurement': 'Wh'}}}, ['{o:pv.heute_kwh}: Einheit Wh statt kWh (Div. 139)']),
    ('pv_wh', 'ohne Einheit', {'pv.heute_kwh': {'a': {'unit_of_measurement': DEL}}}, ['{o:pv.heute_kwh}: keine Einheit']),
    ('pv_wh', '200 gilt', {'pv.heute_kwh': {'s': '200'}}, []),
    ('pv_wh', '200.5', {'pv.heute_kwh': {'s': '200.5'}}, ['{o:pv.heute_kwh} steht auf 200.5 -- ueber 200']),
    ('pv_wh', 'ohne Anlauf-Merker', {'anlauf': None, 'pv.heute_kwh': {'s': '5000'}}, ['{o:pv.heute_kwh} steht auf 5000.0']),
    ('deckel_zeuge', 'tot', {'aus.deckel_zeuge': {'s': 'unknown'}}, ['Deckel-Zeuge: {e:aus.deckel_zeuge} leer oder tot']),
    ('deckel_zeuge', '45 min', {'aus.deckel_zeuge': {'s': '{T-2700} | OK'}}, []),
    ('deckel_zeuge', '46 min', {'aus.deckel_zeuge': {'s': '{T-2760} | OK'}}, ['Deckel-Zeuge seit 46 min ohne Lauf (Grenze 45)']),
    ('deckel_zeuge', 'Zukunft', {'aus.deckel_zeuge': {'s': '{T+120} | OK'}}, ['Deckel-Zeuge seit -2 min']),
    ('deckel_zeuge', 'eben gelaufen', {'aus.deckel_zeuge': {'s': '{T-30} | OK'}}, []),
    ('deckel_zeuge', 'meldet', {'aus.deckel_zeuge': {'s': '{T-60} | FEHLER rc'}}, ['Deckel-Zeuge meldet: ']),
    ('deckel_zeuge', 'ohne Hausakku', {'aus.deckel_zeuge': {'s': 'unknown'}, 'aus.verteiler': {'a': {'z4b_status': 'OK: kein Hausakku'}}}, []),
    ('deckel_rc', 'rc1', {'aus.deckel_rc1_heute': {'s': '1'}}, ['gen24_soc_set rc=1 heute 1x']),
    ('deckel_rc', 'rc2 2.0', {'aus.deckel_rc2_heute': {'s': '2.0'}}, ['gen24_soc_set rc=2 heute 2x']),
    ('deckel_rc', 'rc tot', {'aus.deckel_rc1_heute': {'s': 'unknown'}}, []),
    ('deckel_rc', 'rc2 einmal', {'aus.deckel_rc2_heute': {'s': '1'}}, ['gen24_soc_set rc=2 heute 1x']),
    ('kreis_ng', 'fehlt', {'kreis_ng': None}, ['Kreis-Beobachter FEHLT: {e:kreis_ng} nicht in der Registry (Paket {o:kreis_ng}.yaml weg?)']),
    ('kreis_ng', 'unlesbar', {'kreis_ng': {'s': 'unavailable'}}, ['Kreis-Beobachter unlesbar: unavailable']),
    ('kreis_ng', 'ohne stand', {'kreis_ng': {'a': {'stand': DEL}}}, ['Kreis-Beobachter: kein stand-Attribut']),
    ('kreis_ng', '15 min', {'kreis_ng': {'a': {'stand': '{T-900}'}}}, []),
    ('kreis_ng', '16 min', {'kreis_ng': {'a': {'stand': '{T-960}'}}}, ['Kreis-Beobachter eingefroren seit 16 min (Grenze 15)']),
    ('kreis_ng', 'Zukunft', {'kreis_ng': {'a': {'stand': '{T+120}'}}}, ['Kreis-Beobachter eingefroren seit -2 min']),
    ('kreis_ng', 'eben', {'kreis_ng': {'a': {'stand': '{T-30}'}}}, []),
    ('kreis_ng', 'ohne fehler', {'kreis_ng': {'a': {'fehler': DEL}}}, ['Kreis-Beobachter: kein fehler-Attribut']),
    ('kreis_ng', 'fehler', {'kreis_ng': {'a': {'fehler': 'Pumpe?'}}}, ['Kreis-Beobachter: Pumpe?']),
    ('kreis_ng', 'Abweichung', {'kreis_ng': {'a': {'abweichung': ' 3 K '}}}, ['NG-Arbeitspunkt weicht vom SOLL ab:  3 K ']),
    ('kreis_ng', 'Abweichung leer', {'kreis_ng': {'a': {'abweichung': '  '}}}, []),
    ('kreis_ng', 'Pumpe unbekannt', {'kreis_ng': {'a': {'pumpe_unbekannt': True}}}, ['NG-Pumpe: unbekannter Rohtext aus']),
    ('kreis_ng', 'Pumpe TRUE', {'kreis_ng': {'a': {'pumpe_unbekannt': 'TRUE'}}}, ['NG-Pumpe: ']),
    ('kreis_haus', 'fehlt', {'kreis_haus': None}, ['Kreis-Beobachter Haus FEHLT: {e:kreis_haus} nicht in der Registry (Paket {o:kreis_ng}.yaml vor V3?)']),
    ('kreis_haus', 'unlesbar', {'kreis_haus': {'s': 'unknown'}}, ['Kreis-Beobachter Haus unlesbar: unknown']),
    ('kreis_haus', 'ohne stand', {'kreis_haus': {'a': {'stand': DEL}}}, ['Kreis-Beobachter Haus: kein stand-Attribut']),
    ('kreis_haus', '15 min', {'kreis_haus': {'a': {'stand': '{T-900}'}}}, []),
    ('kreis_haus', '16 min', {'kreis_haus': {'a': {'stand': '{T-960}'}}}, ['Kreis-Beobachter Haus eingefroren seit 16 min']),
    ('kreis_haus', 'Zukunft', {'kreis_haus': {'a': {'stand': '{T+180}'}}}, ['Kreis-Beobachter Haus eingefroren seit -3 min']),
    ('kreis_haus', 'eben', {'kreis_haus': {'a': {'stand': '{T-30}'}}}, []),
    ('kreis_haus', 'ohne pumpe_unbekannt', {'kreis_haus': {'a': {'pumpe_unbekannt': DEL}}}, ['Kreis-Beobachter Haus: kein pumpe_unbekannt-Attribut']),
    ('kreis_haus', 'fehler', {'kreis_haus': {'a': {'fehler': 'X'}}}, ['Kreis-Beobachter Haus: X']),
    ('kreis_haus', 'Pumpe unbekannt', {'kreis_haus': {'a': {'pumpe_unbekannt': 'true'}}}, ['Haus-Pumpe: unbekannter Rohtext aus']),
    ('raumtemp', 'Mittel tot', {'haus_mittel': {'s': 'unknown'}}, ['Hausmittel unlesbar: unknown']),
    ('raumtemp', 'Min tot', {'haus_min': {'s': 'unavailable'}}, ['Hausmittel lebt, aber Min/Max stehen auf unavailable/21.5']),
    ('raumtemp', 'Max tot', {'haus_max': {'s': ''}}, ['Hausmittel lebt, aber Min/Max stehen auf 20.5/']),
    ('raumtemp', 'Min 21.1 gilt', {'haus_min': {'s': '21.1'}}, []),
    ('raumtemp', 'Min 21.2', {'haus_min': {'s': '21.2'}}, ['Raumtemperatur widerspricht sich: min 21.2 / mittel 21.0 / max 21.5']),
    ('raumtemp', 'Max 20.9 gilt', {'haus_max': {'s': '20.9'}}, []),
    ('raumtemp', 'Max 20.8', {'haus_max': {'s': '20.8'}}, ['Raumtemperatur widerspricht sich: min 20.5 / mittel 21.0 / max 20.8']),
    ('kennlinie', 'fehlt', {'aus.zeitreihe_plan_48h': {'a': {'kennlinie_status': DEL}}}, ['Kennlinie fehlt: Plan-Sensor hat kein Attribut kennlinie_status']),
    ('kennlinie', 'FEHLER', {'aus.zeitreihe_plan_48h': {'a': {'kennlinie_status': 'FEHLER: x'}}}, ['Kennlinie meldet FEHLER: x']),
    ('kennlinie', 'ein Feld', {'aus.zeitreihe_plan_48h': {'a': {'netz_90': DEL}}}, ['Kennlinie meldet OK, aber 1 von 8 Feldern fehlen']),
    ('kennlinie', 'zwei Felder', {'aus.zeitreihe_plan_48h': {'a': {'engpass_70': DEL, 'netz_100': DEL}}}, ['Kennlinie meldet OK, aber 2 von 8 Feldern fehlen']),
    ('preisregel', 'ohne Status', {'aus.zeitreihe_plan_48h': {'a': {'wp_rang_status': DEL}}}, ['Preisregel fehlt: Plan-Sensor hat kein Attribut wp_rang_status']),
    ('preisregel', 'alter Plan still', {'aus.zeitreihe_plan_48h': {'a': {'wp_rang_status': DEL, 'publiziert_um': '{T-2760}'}}}, []),
    ('preisregel', 'Plan 45 min', {'aus.zeitreihe_plan_48h': {'a': {'wp_rang_status': DEL, 'publiziert_um': '{T-2700}'}}}, ['Preisregel fehlt']),
    ('preisregel', 'FEHLER', {'aus.zeitreihe_plan_48h': {'a': {'wp_rang_status': 'FEHLER: Tibber'}}}, ['Preisregel gestoert: FEHLER: Tibber']),
    ('preisregel', 'ohne Preise', {'aus.zeitreihe_plan_48h': {'a': {'wp_rang_status': 'AUS: preise fehlen'}}}, ['Preisregel ohne Preise: AUS: preise fehlen']),
    ('preisregel', 'Abend still', {'aus.zeitreihe_plan_48h': {'a': {'wp_rang_status': 'AUS: keine Kandidatenstunde heute'}}}, []),
    ('preisregel', 'Tag gestern', {'aus.zeitreihe_plan_48h': {'a': {'wp_rang_tag': '{D-1}'}}}, ['Preisregel: wp_rang_tag 2026-11-09 ist nicht heute']),
    ('preisregel', 'Rang leer', {'aus.zeitreihe_plan_48h': {'a': {'wp_rang': []}}}, ['Preisregel widerspricht sich: Status OK, aber wp_rang ist leer']),
    ('preisregel', 'Rang fehlt', {'aus.zeitreihe_plan_48h': {'a': {'wp_rang': DEL}}}, ['Preisregel widerspricht sich']),
    ('kpi', 'K1 tot', {'kpi_holz': {'s': 'unavailable'}}, ["KPI-Kachel '{l:kpi:0}' blind: {e:kpi_holz} ist unavailable"]),
    ('kpi', 'Deckel tot', {'akku.deckel_effektiv': {'s': 'unknown'}}, ["KPI-Kachel '{l:kpi:5}' blind: {e:akku.deckel_effektiv} ist unknown"]),
    ('kpi', 'Deckel tot ohne Hausakku', {'akku.deckel_effektiv': {'s': 'unknown'}, 'aus.verteiler': {'a': {'z4b_status': 'OK: kein Hausakku'}}}, []),
    ('luefter_tor', 'fehlt', {'luefter_tor': None}, ['Luefter Tor-Sperre: Entity fehlt']),
    ('luefter_tor', '15 min', {'luefter_tor': {'lu': 900}}, []),
    ('luefter_tor', '16 min', {'luefter_tor': {'lu': 960}}, ['Luefter Tor-Sperre eingefroren seit 16 min (Grenze 15)']),
    ('luefter_tor', 'ohne sperre', {'luefter_tor': {'a': {'sperre': DEL}}}, ['Luefter Tor-Sperre: Attribut sperre fehlt']),
    ('luefter_tor', 'FEHLER nach Anlauf', {'luefter_tor': {'a': {'urteil': 'gesperrt | FEHLER: stand'}}, 'anlauf': {'lc': 960}}, ['Luefter Tor-Sperre: gesperrt | FEHLER: stand']),
    ('luefter_tor', 'FEHLER im Anlauf', {'luefter_tor': {'a': {'urteil': 'gesperrt | FEHLER: stand'}}, 'anlauf': {'lc': 900}}, []),
    ('luefter_tor', 'fremde Version', {'luefter_tor': {'a': {'version': DEL}}}, ['Luefter Tor-Sperre: fremde Version None (FAMILIE, 7.7)']),
    ('luefter_kreisfolge', 'fehlt still', {'luefter_kreisfolge': None}, []),
    ('luefter_kreisfolge', '16 min', {'luefter_kreisfolge': {'lu': 960}}, ['Luefter Kreisfolge eingefroren seit 16 min']),
    ('luefter_kreisfolge', '15 min', {'luefter_kreisfolge': {'lu': 900}}, []),
    ('luefter_kreisfolge', 'Kreiszeuge fehlt', {'luefter_kreisfolge': {'a': {'kreis_roh': 'FEHLT'}}}, ['Luefter Kreisfolge: der Kreiszeuge fehlt']),
    ('luefter_kreisfolge', 'Deckel 10 gilt', {'luefter_kreisfolge': {'a': {'deckel': 10}}}, []),
    ('luefter_kreisfolge', 'Deckel 9.9', {'luefter_kreisfolge': {'a': {'deckel': 9.9}}}, ['Luefter Kreisfolge: Deckel 9.9 ausserhalb 10..20 -- {e:luefter_kreis_max} nicht gesetzt']),
    ('luefter_kreisfolge', 'Deckel 20 gilt', {'luefter_kreisfolge': {'a': {'deckel': 20}}}, []),
    ('luefter_kreisfolge', 'Deckel 20.5', {'luefter_kreisfolge': {'a': {'deckel': 20.5}}}, ['Luefter Kreisfolge: Deckel 20.5']),
    ('luefter_kreisfolge', 'ohne Deckel', {'luefter_kreisfolge': {'a': {'deckel': DEL}}}, ['Luefter Kreisfolge: Deckel -1 ']),
    ('luefter_kreisfolge', 'fremde Version', {'luefter_kreisfolge': {'a': {'version': 'LUEFTER_V9'}}}, ['Luefter Kreisfolge: fremde Version LUEFTER_V9']),
    ('luefter_ueberschuss', 'fehlt still', {'luefter_ueberschuss': None}, []),
    ('luefter_ueberschuss', '16 min', {'luefter_ueberschuss': {'lu': 960}}, ['Luefter Ueberschuss eingefroren seit 16 min']),
    ('luefter_ueberschuss', '15 min', {'luefter_ueberschuss': {'lu': 900}}, []),
    ('luefter_ueberschuss', 'fremde Version', {'luefter_ueberschuss': {'a': {'version': DEL}}}, ['Luefter Ueberschuss: fremde Version None']),
    ('luefter_aktor', 'Aktor fehlt', {'luefter_aktor': None}, ['Luefter-Aktor: {e:luefter_aktor} fehlt']),
    ('luefter_aktor', 'Aktor tot', {'luefter_aktor': {'s': 'unavailable'}}, ['Luefter-Aktor ist unavailable']),
    ('luefter_aktor', 'Automat fehlt', {'luefter_automat': None}, ['Luefter-Automat: die Automation fehlt']),
    ('luefter_aktor', 'Automat aus', {'luefter_automat': {'s': 'off'}}, ['Luefter-Automat ist off -- der Luefter wird nicht mehr geschaltet ({t:luefter_schalter}, nicht diese Automation)']),
    ('auto_deckel', 'ohne Betrieb', {'aus.byd_manager_modus': {'a': {'auto_deckel_betrieb': DEL}}}, ['Auto-Deckel: byd_manager ohne auto_deckel_betrieb']),
    ('auto_deckel', 'fehler', {'aus.byd_manager_modus': {'a': {'auto_deckel_betrieb': 'fehler: Regler'}}}, ['Auto-Deckel fehler: Regler -- beim Laden sperrt F1 wie frueher']),
    ('auto_deckel', 'Rueckfall ist B', {'aus.byd_manager_modus': {'a': {'auto_deckel_betrieb': 'scharf-rueckfall'}}}, []),
    ('auto_deckel', 'Manager tot', {'aus.byd_manager_modus': {'s': 'unavailable', 'a': {'auto_deckel_betrieb': DEL}}}, []),
    ('auto_freigabe', 'Fehler', {'aus.verteiler': {'a': {'auto_frei': {'auto_fehler': 'Plan alt'}}}}, ['Freigabe fuers Auto: Plan alt']),
    ('auto_freigabe', 'leer', {'aus.verteiler': {'a': {'auto_frei': {}}}}, ['Freigabe fuers Auto: None']),
    ('auto_freigabe', 'kein Objekt', {'aus.verteiler': {'a': {'auto_frei': 'x'}}}, []),
    ('regler_grenze', 'ohne Betrieb', {'aus.byd_manager_modus': {'a': {'regler_betrieb': DEL}}}, ['Regler-Grenze: byd_manager ohne regler_betrieb']),
    ('regler_grenze', 'fehler', {'aus.byd_manager_modus': {'a': {'regler_betrieb': 'fehler-x'}}}, ['Regler-Grenze fehler-x -- kein Regler-Fenster']),
    ('regler_grenze', 'Manager tot', {'aus.byd_manager_modus': {'s': 'unknown', 'a': {'regler_betrieb': DEL}}}, []),
    ('floor_wp', 'fehlt', {'akku.floor_wp': None}, ['Floor WP: Entity fehlt -- {o:akku.floor_wp}.yaml weg?']),
    ('floor_wp', 'fehlt ohne Hausakku', {'akku.floor_wp': None, 'aus.verteiler': {'a': {'z4b_status': 'OK: kein Hausakku'}}}, []),
    ('floor_wp', 'unlesbar', {'akku.floor_wp': {'s': 'unknown'}}, ['Floor WP unlesbar: unknown']),
    ('floor_wp', 'fremde Version', {'akku.floor_wp': {'a': {'version': 'X'}}}, ['Floor WP: fremde Version X (FAMILIE FLOOR_WP_V, 7.7)']),
    ('floor_wp', 'Fail-safe 30 min', {'akku.floor_wp': {'lc': 1800, 'a': {'quelle': 'FAIL-SAFE: Plan'}}}, []),
    ('floor_wp', 'Fail-safe 31 min', {'akku.floor_wp': {'lc': 1860, 'a': {'quelle': 'FAIL-SAFE: Plan'}}}, ['Floor WP im Fail-safe seit 31 min (FAIL-SAFE: Plan)']),
    ('ohmpilot', '50 W', {'heizstab.w': {'s': '50', 'lc': 3600}}, []),
    ('ohmpilot', '51 W 15 min', {'heizstab.w': {'s': '51', 'lc': 900}}, []),
    ('ohmpilot', '51 W 16 min', {'heizstab.w': {'s': '51', 'lc': 960}}, ['Ohmpilot-Leistung steht seit 16 min bei 51 W']),
    ('ohmpilot', 'tot', {'heizstab.w': {'s': 'unavailable', 'lc': 9999}}, []),
    ('platte', '5 GB gilt', {'host_disk_free': {'s': '5'}}, []),
    ('platte', '4.9 GB', {'host_disk_free': {'s': '4.9'}}, ['Platte knapp: {l:platte:0} 4.9 GB frei (Grenze 5 GB)']),
    ('platte', 'LXC 4 GB', {'aus.platte_frei': {'s': '4'}}, ['Platte knapp: {l:platte:1} 4 GB frei']),
    ('platte', 'unlesbar still', {'host_disk_free': {'s': 'unknown'}}, []),
    ('wp_taktet', '4 Starts 60 min', {'starts_echt': {'s': '4'}}, ['WP taktet: 4 Verdichterstarts heute (Grenze 3), letzter Wechsel vor 60 min']),
    ('wp_taktet', '4 Starts 61 min', {'starts_echt': {'s': '4'}, 'wp.verdichter': {'lc': 3660}}, []),
    ('wp_taktet', '3 Starts', {'starts_echt': {'s': '3'}}, []),
    ('wp_taktet', 'echt von gestern', {'starts_echt': {'s': '9', 'a': {'tag': '{D-1}'}}, 'starts_heute': {'s': '5'}}, ['WP taktet: 5 Verdichterstarts']),
    ('wp_taktet', 'echt unlesbar', {'starts_echt': {'s': 'unknown'}, 'starts_heute': {'s': '4'}}, ['WP taktet: 4 ']),
    ('wp_haengt', '75 min', {'wp.sg4': {'s': 'on', 'lc': 4500}, 'wp.verdichter': {'s': 'off', 'lc': 9000}}, []),
    ('wp_haengt', '76 min', {'wp.sg4': {'s': 'on', 'lc': 4560}, 'wp.verdichter': {'s': 'off', 'lc': 9000}},
     ['WP-Sitzung haengt: SG4 an seit 10:19, Verdichter aus seit 09:05 -- 76 min unveraendert (Grenze 75)']),
    ('wp_haengt', 'Verdichter juenger', {'wp.sg4': {'s': 'on', 'lc': 9000}, 'wp.verdichter': {'s': 'off', 'lc': 100}}, []),
    ('sole', 'eingefroren', {'wp.verdichter': {'s': 'on', 'lc': 960}, 'isg_sole': {'lu': 960}, 'isg_vorlauf': {'lu': 960}, 'wp.puffer_c': {'s': '40', 'lu': 960}},
     ['Sole-Fuehler seit 16 min unveraendert, Vorlauf und Puffer seit 16 min, bei laufendem Verdichter (seit 16 min)']),
    ('sole', 'Puffer lebt', {'wp.verdichter': {'s': 'on', 'lc': 960}, 'isg_sole': {'lu': 960}, 'isg_vorlauf': {'lu': 960}, 'wp.puffer_c': {'s': '40', 'lu': 900}}, []),
    ('sole', 'Lauf 15 min', {'wp.verdichter': {'s': 'on', 'lc': 900}, 'isg_sole': {'lu': 960}, 'isg_vorlauf': {'lu': 960}, 'wp.puffer_c': {'s': '40', 'lu': 960}}, []),
    ('sole', 'Sole lebt', {'wp.verdichter': {'s': 'on', 'lc': 960}, 'isg_sole': {'lu': 900}, 'isg_vorlauf': {'lu': 960}, 'wp.puffer_c': {'s': '40', 'lu': 960}}, []),
    ('sole', 'ohne Vorlauf', {'wp.verdichter': {'s': 'on', 'lc': 960}, 'isg_sole': {'lu': 960}, 'isg_vorlauf': None, 'wp.puffer_c': {'s': '40', 'lu': 960}}, ['Sole-Fuehler seit 16 min']),
    ('sole', 'ohne Nachbarn', {'wp.verdichter': {'s': 'on', 'lc': 960}, 'isg_sole': {'lu': 960}, 'isg_vorlauf': None, 'wp.puffer_c': None}, ['Sole-Fuehler seit 16 min unveraendert, Vorlauf und Puffer seit 9999 min']),
    ('sole', 'Sole tot', {'wp.verdichter': {'s': 'on', 'lc': 960}, 'isg_sole': {'s': 'unavailable', 'lu': 960}, 'isg_vorlauf': {'lu': 960}, 'wp.puffer_c': {'s': '40', 'lu': 960}}, []),
    ('wp_ohne_sg4', '11 min', {'wp.sg4': {'s': 'off', 'lc': 660}, 'wp.verdichter': {'s': 'on', 'lc': 700}}, ['WP heizt ohne SG4: Verdichter an seit 11:23, SG4 aus seit 11:24']),
    ('wp_ohne_sg4', '10 min', {'wp.sg4': {'s': 'off', 'lc': 600}, 'wp.verdichter': {'s': 'on', 'lc': 700}}, []),
    ('wp_ohne_sg4', 'Handbetrieb', {'wp.sg4': {'s': 'off', 'lc': 6600}, 'wp.verdichter': {'s': 'on', 'lc': 7000}, 'wp_manager_aktiv': {'s': 'off'}}, []),
    ('netz_waechter', 'fehlt', {'wp_netzbezug_dauer': None}, ['WP-Netzbezug-Waechter fehlt oder unlesbar ({e:wp_netzbezug_dauer}: fehlt)']),
    ('netz_waechter', 'unlesbar', {'wp_netzbezug_dauer': {'s': 'unavailable'}}, ['WP-Netzbezug-Waechter fehlt oder unlesbar ({e:wp_netzbezug_dauer}: unavailable)']),
    ('netz_waechter', 'an ist B', {'wp_netzbezug_dauer': {'s': 'on'}}, []),
    ('holz_aus', 'schafft es nicht', {'regler.holz_aus_bis': {'a': {'timestamp': '{E+3600}'}},
                                       'aus.verteiler': {'a': {'wp_netz': {'aktiv': True, 'reicht': False, 'luecke_ab': '18:00'}, 'stand': '{T-1800}'}}},
     ['Holz aus: die WP schafft es nicht allein -- ab 18:00 bleibt der Puffer trotz WP aus dem Netz unter der Holz-Grenze (Holz aus bis 10.11. 12:35)']),
    ('holz_aus', 'Plan 31 min', {'regler.holz_aus_bis': {'a': {'timestamp': '{E+3600}'}},
                                 'aus.verteiler': {'a': {'wp_netz': {'aktiv': True, 'reicht': False}, 'stand': '{T-1860}'}}}, []),
    ('holz_aus', 'reicht 0', {'regler.holz_aus_bis': {'a': {'timestamp': '{E+3600}'}}, 'aus.verteiler': {'a': {'wp_netz': {'aktiv': 1, 'reicht': 0}}}}, ['Holz aus: die WP schafft es nicht allein -- ab ?']),
    ('holz_aus', 'reicht offen', {'regler.holz_aus_bis': {'a': {'timestamp': '{E+3600}'}}, 'aus.verteiler': {'a': {'wp_netz': {'aktiv': True, 'reicht': None}}}}, []),
    ('holz_aus', 'nicht aktiv', {'regler.holz_aus_bis': {'a': {'timestamp': '{E+3600}'}}, 'aus.verteiler': {'a': {'wp_netz': {'aktiv': False, 'reicht': False}}}}, []),
    ('holz_aus', '31 Tage', {'regler.holz_aus_bis': {'a': {'timestamp': '{E+2678400}'}}, 'aus.verteiler': {'a': {'wp_netz': {'aktiv': True, 'reicht': False}}}}, ['Holz aus: ']),
    ('holz_aus', 'ueber 31 Tage', {'regler.holz_aus_bis': {'a': {'timestamp': '{E+2678401}'}}, 'aus.verteiler': {'a': {'wp_netz': {'aktiv': True, 'reicht': False}}}}, []),
    ('urlaub', 'Haus unter Notgrenze', _u(**{'haus.eg_c': {'s': '13.9'}}), ['Urlaub: das Wohnhaus hat 13.9 C, unter der Notgrenze 14.0 C']),
    ('urlaub', 'Haus an Notgrenze', _u(**{'haus.eg_c': {'s': '14'}}), []),
    ('urlaub', 'Vorheizen', _u(**{'haus.eg_c': {'s': '12'}, 'regler.urlaub_vorheizen': {'s': 'on'}, 'regler.urlaub_vorheizen_bis': {'s': '{EI+86400}'}}), []),
    ('urlaub', 'Vorheizen anderes Ende', _u(**{'haus.eg_c': {'s': '12'}, 'regler.urlaub_vorheizen': {'s': 'on'}, 'regler.urlaub_vorheizen_bis': {'s': '{EI+90000}'}}), ['Urlaub: das Wohnhaus hat 12']),
    ('urlaub', 'Notblock geplant', _u(**{'haus.eg_c': {'s': '12'}, 'aus.verteiler': {'a': {'urlaub': {'not_ab': '10:00'}}}}), []),
    ('urlaub', 'Notblock, Plan alt', _u(**{'haus.eg_c': {'s': '12'}, 'aus.verteiler': {'a': {'urlaub': {'not_ab': '10:00'}, 'stand': '{T-1860}'}}}), ['Urlaub: das Wohnhaus hat 12']),
    ('urlaub', 'vor dem Absenken', {'regler.urlaub_bis': {'a': {'timestamp': '{E+86400}'}}, 'regler.urlaub_ab': {'a': {'timestamp': '{E+43200}'}}, 'haus.eg_c': {'s': '12'},
                                    'ng_temp_garage': {'s': '5'}}, []),
    ('urlaub', 'Absenken beginnt', {'regler.urlaub_bis': {'a': {'timestamp': '{E+86400}'}}, 'regler.urlaub_ab': {'a': {'timestamp': '{E+21600}'}}, 'haus.eg_c': {'s': '12'}},
     ['Urlaub: das Wohnhaus hat 12']),
    ('urlaub', 'nicht warm', _u(**{'aus.verteiler': {'a': {'urlaub': {'aktiv': True, 'warm': False}}}}), ['Urlaub: bis zur Ankunft 11.11. 11:35 wird das Haus nicht warm']),
    ('urlaub', 'nicht warm, Plan alt', _u(**{'aus.verteiler': {'a': {'urlaub': {'aktiv': True, 'warm': False}, 'stand': '{T-1860}'}}}), []),
    ('urlaub', 'NG kalt', _u(**{'ng_temp_raum3': {'s': '9.5'}}), ['Urlaub: im Nebengebaeude nur 9.5 C (unter 10 C, Frostschutz)']),
    ('urlaub', 'NG kalt, nur einer lesbar', _u(**{'ng_temp_raum3': {'s': '9'}, 'ng_temp_garage': None, 'ng_temp_werkstatt': {'s': 'unavailable'}}), ['Urlaub: im Nebengebaeude nur 9.0 C']),
    ('urlaub', 'NG 10 gilt', _u(**{'ng_temp_raum3': {'s': '10'}}), []),
    ('urlaub', 'NG unlesbar', _u(**{'ng_temp_raum3': {'s': 'unknown'}, 'ng_temp_garage': None}), []),
    ('urlaub', 'ueber 31 Tage', {'regler.urlaub_bis': {'a': {'timestamp': '{E+2678401}'}}, 'regler.urlaub_ab': {'a': {'timestamp': '{E-3600}'}}, 'haus.eg_c': {'s': '12'}}, []),
    ('urlaub', 'ab nach bis', {'regler.urlaub_bis': {'a': {'timestamp': '{E+3600}'}}, 'regler.urlaub_ab': {'a': {'timestamp': '{E+7200}'}}, 'haus.eg_c': {'s': '12'}}, []),
    ('wunsch_eta', 'Wunsch fehlt', {'regler.heizkurve_haus_wunsch': None}, ['Haus-Wunsch fehlt oder unlesbar ({e:regler.heizkurve_haus_wunsch}: fehlt)']),
    ('wunsch_eta', 'Wunsch unlesbar', {'regler.heizkurve_haus_wunsch': {'s': 'unknown'}}, ['Haus-Wunsch fehlt oder unlesbar ({e:regler.heizkurve_haus_wunsch}: unknown)']),
    ('wunsch_eta', '16 min verschieden', {'regler.heizkurve_haus_wunsch': {'s': '1', 'lc': 960}}, ['Haus-Wunsch 1.0, ETA-Schieber 0.0 seit 11:19']),
    ('wunsch_eta', '15 min verschieden', {'regler.heizkurve_haus_wunsch': {'s': '1', 'lc': 900}}, []),
    ('wunsch_eta', 'Schieber unlesbar', {'regler.heizkurve_haus_wunsch': {'s': '1', 'lc': 9600}, 'hk.schieber_stellwert': {'s': 'unavailable'}}, []),
    ('isg_soll', 'fehlt', {'isg_soll_abweichung': None}, ['ISG-Soll-Waechter fehlt oder unlesbar ({e:isg_soll_abweichung}: fehlt)']),
    ('isg_soll', 'an', {'isg_soll_abweichung': {'s': 'on', 'lc': 600, 'a': {'abweichung': 'Kurve 0.4 statt 0.2'}}}, ['ISG-Sollwerte stimmen nicht seit 11:10: Kurve 0.4 statt 0.2']),
    ('isg_soll', 'an im Handbetrieb', {'isg_soll_abweichung': {'s': 'on'}, 'wp_manager_aktiv': {'s': 'off'}}, []),
    ('netzzaehler', '10 min', {'netz.w': {'lu': 600}}, []),
    ('netzzaehler', '11 min', {'netz.w': {'lu': 660}}, ['Netzzaehler eingefroren: seit 11 min ohne neuen Wert (Grenze 10)']),
    ('netzzaehler', 'tot still', {'netz.w': {'s': 'unavailable', 'lu': 9999}}, []),
    ('eta_isg', 'ETA 60 min', {'eta_praefix+a': {'lu': 3600}}, []),
    ('eta_isg', 'ETA 61 min', {'eta_praefix+a': {'lu': 3660}}, ['ETA eingefroren: seit 61 min kein neuer Wert (Grenze 60)']),
    ('eta_isg', 'ISG 60 min', {'isg_sole': {'lu': 3600}, 'isg_vorlauf': {'lu': 3600}, 'isg_volumenstrom': {'lu': 3600}, 'isg_praefix+a': {'lu': 3600},
                                'wp.sg_zustand': {'lu': 3600, 'lc': 3600}, 'isg_soll_abweichung': {'lu': 3600}}, []),
    ('eta_isg', 'ISG 61 min', {'isg_sole': {'lu': 3660}, 'isg_vorlauf': {'lu': 3660}, 'isg_volumenstrom': {'lu': 3660}, 'isg_praefix+a': {'lu': 3660},
                                'wp.sg_zustand': {'lu': 3660, 'lc': 3660}, 'isg_soll_abweichung': {'lu': 3660}}, ['ISG eingefroren: seit 61 min kein neuer Wert (Grenze 60) -- SG-Ready-Zustand']),
    ('eta_isg', 'ETA weg', {'eta_praefix+a': None}, ['ETA: keine Entitaeten gefunden -- Integration weg?']),
    ('kein_plan', 'Verteiler fehlt', {'aus.verteiler': None}, ['Kein Plan: der Verteiler fehlt ({e:aus.verteiler}) -- solange laufen WP']),
    ('kein_plan', 'Verteiler fehlt im Anlauf', {'aus.verteiler': None, 'anlauf': {'lc': 900}}, []),
    ('kein_plan', 'Verteiler 45 min', {'aus.verteiler': {'lu': 2700}}, []),
    ('kein_plan', 'Verteiler 46 min', {'aus.verteiler': {'lu': 2760}}, ['Kein Plan: der Verteiler rechnet seit 46 min nicht (Grenze 45)']),
    ('kein_plan', 'Waermeplan fehlerhaft', {'aus.verteiler': {'a': {'status': 'FEHLER: Waermeplan kaputt'}}}, ['Kein Plan: der Waermeplan ist fehlerhaft (Stand 10.11. 11:30) -- solange']),
    ('kein_plan', 'Verteiler-Fehler, Plan alt', {'aus.verteiler': {'a': {'status': 'FEHLER: x'}}, 'aus.waermeplan_48h': {'a': {'publiziert_um': '{T-2760}'}}},
     ['Kein Plan: der Waermeplan fehlt oder ist veraltet (Stand 10.11. 10:49), dazu meldet der Verteiler FEHLER: x -- solange']),
    ('kein_plan', 'Verteiler-Fehler', {'aus.verteiler': {'a': {'status': 'FEHLER: x'}}}, ['Kein Plan: FEHLER: x -- solange']),
    ('kein_plan', 'Waermeplan abgelaufen', {'aus.verteiler': {'a': {'status': 'FEHLER: Waermeplan'}}, 'aus.waermeplan_48h': {'s': 'unavailable', 'lc': 600, 'A': {}}},
     ['Kein Plan: der Waermeplan fehlt oder ist veraltet (Stand etwa 10.11. 10:45)']),
    ('kein_plan', 'Waermeplan abgelaufen 45 min', {'aus.verteiler': {'a': {'status': 'FEHLER: Waermeplan'}}, 'aus.waermeplan_48h': {'s': 'unavailable', 'lc': 300, 'A': {}}},
     ['Kein Plan: der Waermeplan ist fehlerhaft (Stand etwa 10.11. 10:50)']),
    ('kein_plan', 'Waermeplan abgelaufen 45 min 1 s', {'aus.verteiler': {'a': {'status': 'FEHLER: Waermeplan'}}, 'aus.waermeplan_48h': {'s': 'unavailable', 'lc': 301, 'A': {}}},
     ['Kein Plan: der Waermeplan fehlt oder ist veraltet (Stand etwa 10.11. 10:49)']),
    ('kein_plan', 'Waermeplan fehlt', {'aus.verteiler': {'a': {'status': 'FEHLER: Waermeplan'}}, 'aus.waermeplan_48h': None}, ['Kein Plan: der Waermeplan fehlt oder ist veraltet (Stand unbekannt)']),
    ('kein_plan', 'ohne Status', {'aus.verteiler': {'a': {'status': DEL}}}, ['Kein Plan: None -- solange']),
    ('not_aus', '12 h', _sp(not_aus_seit='{T-43200}'), []),
    ('not_aus', '12 h 1 min', _sp(not_aus_seit='{T-43260}'), ['Akku-Steuerung seit 23:34 angehalten (mehr als 12 h)']),
    ('not_aus', 'Zeuge alt', dict(_sp(not_aus_seit='{T-86400}'), **{'aus.platte_frei': {'a': {'publiziert_um': '{T-2760}', 'sperre': {'not_aus_seit': '{T-86400}'}}}}), []),
    ('not_aus', 'Zahl statt Zeit', _sp(not_aus_seit=12345), []),
    ('motor_absturz', 'zwei', _sp(absturz=['hausakku', 'd2']), ['Nach einem Absturz des Motors stellt Hausakku, Balkonakku nicht mehr nach Plan']),
    ('motor_absturz', 'fremd', _sp(absturz=['x', 3]), ['Nach einem Absturz des Motors stellt x nicht mehr']),
    ('motor_absturz', 'Text statt Liste', _sp(absturz='hausakku'), []),
    ('selbsttest_geraete', 'Version', _sp(selbsttest=['d2'], aus={'d2': 'Selbsttest: integration_version 1 -> 2 (unbekannt)'}),
     ['Nach einem Update kennt die Steuerung die Version der Anbindung am Balkonakku nicht -- Balkonakku stellt nur noch den Grundzustand']),
    ('selbsttest_geraete', 'Stellglied', _sp(selbsttest=['hausakku'], aus={'hausakku': 'Selbsttest: abgabe.entity a -> b'}), ['Nach einem Update kennt die Steuerung ein Stellglied am Hausakku']),
    ('selbsttest_geraete', 'ohne Grund', _sp(selbsttest=['ladeziel']), ['Nach einem Update kennt die Steuerung einen Stand am Ladeziel']),
    ('selbsttest_geraete', 'anderes Merkmal', _sp(selbsttest=['x'], aus={'x': 'Selbsttest: foo 1'}), ['Nach einem Update kennt die Steuerung foo am x nicht -- x stellt']),
    ('selbsttest_geraete', 'Zeuge alt', dict(_sp(selbsttest=['d2']), **{'aus.platte_frei': {'a': {'publiziert_um': '{T-2760}', 'sperre': {'selbsttest': ['d2']}}}}), []),
    ('selbsttest_geraete', 'Text statt Liste', _sp(selbsttest='d2'), []),
    ('wp_sperre', 'nicht angehalten', _pl(wp_sperre={'angehalten': False, 'seit': None, 'von': None, 'rolle': None, 'kaputt': False}), []),
    ('wp_sperre', 'angehalten 13 h', _pl(wp_sperre={'angehalten': True, 'seit': '{T-46800}', 'von': 'x', 'rolle': 'Nutzer', 'kaputt': False}), []),
    ('wp_sperre', 'kaputt', _pl(wp_sperre={'angehalten': True, 'seit': '{T-3600}', 'von': None, 'rolle': None, 'kaputt': True}),
     ['Waermepumpe angehalten, aber die Sperre ist unlesbar (seit 10:35) -- sie bleibt aus, bis ein Admin sie wieder nach Plan schaltet']),
    ('wp_sperre', 'kaputt ohne seit', _pl(wp_sperre={'angehalten': True, 'seit': None, 'kaputt': True}), ['Waermepumpe angehalten, aber die Sperre ist unlesbar (seit ?)']),
    ('wp_sperre', 'kaputt seit 1 s nach 1970', _pl(wp_sperre={'angehalten': True, 'seit': '1970-01-01T00:00:01+00:00', 'kaputt': True}),
     ['Waermepumpe angehalten, aber die Sperre ist unlesbar (seit 01:00)']),
    ('wp_sperre', 'kaputt Zeuge 45 min', _pl(publiziert_um='{T-2700}', wp_sperre={'angehalten': True, 'seit': '{T-3600}', 'kaputt': True}),
     ['Waermepumpe angehalten, aber die Sperre ist unlesbar (seit 10:35)']),
    ('wp_sperre', 'kaputt Zeuge alt', _pl(publiziert_um='{T-2760}', wp_sperre={'angehalten': True, 'seit': '{T-3600}', 'kaputt': True}), []),
    ('wp_sperre', 'kaputt Zeuge ohne Zeit', _pl(publiziert_um=DEL, wp_sperre={'angehalten': True, 'seit': '{T-3600}', 'kaputt': True}), []),
    ('wp_sperre', 'kaputt als Text', _pl(wp_sperre={'angehalten': True, 'seit': '{T-3600}', 'kaputt': 'true'}), []),
    ('wp_sperre', 'Attribut null', _pl(wp_sperre=None), []),
    ('wp_sperre', 'Attribut Text', _pl(wp_sperre='kaputt'), []),
    ('wp_sperre', 'Zeuge fehlt', {'aus.platte_frei': None}, []),
    ('lxc_zeuge', 'fehlt', {'aus.platte_frei': None}, ['LXC-Zeuge fehlt ({e:aus.platte_frei}) -- platte.py laeuft nicht']),
    ('lxc_zeuge', 'fehlt im Anlauf', {'aus.platte_frei': None, 'anlauf': {'lc': 900}}, []),
    ('lxc_zeuge', '45 min', _pl(publiziert_um='{T-2700}'), []),
    ('lxc_zeuge', '46 min', _pl(publiziert_um='{T-2760}'), ['LXC-Zeuge platte.py still seit 46 min (Grenze 45)']),
    ('lxc_zeuge', 'Influx FEHLER', _pl(influx_status='FEHLER: 401'), ['Influx: FEHLER: 401 -- die Messreihen']),
    ('lxc_zeuge', 'Influx 30 min', _pl(influx_alter_min=30), []),
    ('lxc_zeuge', 'Influx 31 min', _pl(influx_alter_min=31), ['Influx schreibt nicht: juengster Netzzaehler-Punkt 31 min alt (Grenze 30)']),
    ('lxc_zeuge', 'Influx 0 min', _pl(influx_alter_min=0), []),
    ('lxc_zeuge', 'Influx negativ', _pl(influx_alter_min=-1), ['Influx schreibt nicht: juengster Netzzaehler-Punkt -1 min']),
    ('lxc_zeuge', 'ohne Influx', _pl(influx_status=DEL, influx_alter_min=99), []),
    ('lxc_zeuge', 'SG4 FEHLER', _pl(sg4_status='FEHLER: Shelly'), ['SG4-Totmann ungeprueft: FEHLER: Shelly']),
    ('lxc_zeuge', 'SG4 600', _pl(sg4_auto_off_s=600), []),
    ('lxc_zeuge', 'SG4 599', _pl(sg4_auto_off_s=599), ['SG4-Totmann zu kurz: auto_off 599 s am Shelly (SOLL 600..1200) -- SG4 faellt mitten im Lauf ab']),
    ('lxc_zeuge', 'SG4 1201', _pl(sg4_auto_off_s=1201), ['SG4-Totmann zu lang: auto_off 1201 s am Shelly (SOLL 600..1200) -- bei totem HA heizt die WP weiter']),
    ('lxc_zeuge', 'SG4 1 s', _pl(sg4_auto_off_s=1), ['SG4-Totmann zu kurz: auto_off 1 s am Shelly (SOLL 600..1200) -- SG4 faellt mitten im Lauf ab']),
    ('lxc_zeuge', 'SG4 aus', _pl(sg4_auto_off_s=0), ['SG4-Totmann aus: auto_off 0 s am Shelly (SOLL 600..1200) -- bei totem HA']),
    ('lxc_zeuge', 'ohne SG4', _pl(sg4_status=DEL, sg4_auto_off_s=0), []),
    ('byd_schreibt', '1 Fehler', {'aus.byd_manager_modus': {'a': {'schreibfehler_folge': 1}}}, []),
    ('byd_schreibt', '2 Fehler', {'aus.byd_manager_modus': {'a': {'schreibfehler_folge': 2, 'schreibfehler_seit': '2026-11-10T10:15:00+01:00', 'schreibfehler_letzter': 'Modbus 503'}}},
     ['BYD-Manager schreibt nicht: 2 scharfe Laeufe in Folge mit Gen24-Fehler (seit 10:15): Modbus 503']),
    ('byd_schreibt', 'ohne Zaehler', {'aus.byd_manager_modus': {'a': {'schreibfehler_folge': DEL}}}, []),
    ('byd_schreibt', 'Manager tot', {'aus.byd_manager_modus': {'s': 'unavailable', 'a': {'schreibfehler_folge': 5}}}, []),
    ('wetter_vorrat', 'knapp 6 h', {'aus.waermeplan_48h': {'a': {'wetter_quelle': 'Speicher', 'wetter_reicht_bis': '{T+21540}', 'wetter_stand': '{T-7200}'}}},
     ['Wetter-Vorrat reicht nur noch bis 10.11. 17:34 -- der Wetterdienst ist seit 10.11. 09:35 nicht erreichbar']),
    ('wetter_vorrat', '6 h', {'aus.waermeplan_48h': {'a': {'wetter_quelle': 'Speicher', 'wetter_reicht_bis': '{T+21600}'}}}, []),
    ('wetter_vorrat', 'Dienst', {'aus.waermeplan_48h': {'a': {'wetter_quelle': 'Dienst', 'wetter_reicht_bis': '{T+60}'}}}, []),
    ('wetter_vorrat', 'kein Plan', {'aus.waermeplan_48h': {'a': {'wetter_quelle': 'Speicher', 'wetter_reicht_bis': '{T+60}'}}, 'aus.verteiler': {'lu': 2760}}, []),
    ('waermeplan', 'ohne Zeitstempel', {'aus.waermeplan_48h': {'a': {'publiziert_um': DEL}}}, ['Waermeplan ohne Zeitstempel ({e:aus.waermeplan_48h})']),
    ('waermeplan', 'ohne Zeitstempel im Anlauf', {'aus.waermeplan_48h': {'a': {'publiziert_um': DEL}}, 'anlauf': {'lc': 900}}, []),
    ('waermeplan', '60 min', {'aus.waermeplan_48h': {'a': {'publiziert_um': '{T-3600}'}}}, []),
    ('waermeplan', '61 min', {'aus.waermeplan_48h': {'a': {'publiziert_um': '{T-3660}'}}}, ['Waermeplan still seit 61 min (Grenze 60)']),
    ('waermeplan', 'kein Plan', {'aus.waermeplan_48h': {'a': {'publiziert_um': '{T-9999}'}}, 'aus.verteiler': {'a': {'status': 'FEHLER'}}}, []),
    ('cron_puls', '1min 16', lambda t: _pl(puls={_job(t, '1min'): [16, 0]}), []),
    ('cron_puls', '1min 16.1', lambda t: _pl(puls={_job(t, '1min'): [16.1, 0]}), ['Cron {j:1min} ohne Lebenszeichen seit 16 min (Grenze 16)']),
    ('cron_puls', '5min 20.5', lambda t: _pl(puls={_job(t, '5min'): [20.5, 0]}), ['Cron {j:5min} ohne Lebenszeichen seit 20 min (Grenze 20)']),
    ('cron_puls', 'std 180', lambda t: _pl(puls={_job(t, 'std'): [180, 0]}), []),
    ('cron_puls', 'std 181', lambda t: _pl(puls={_job(t, 'std'): [181, 1]}), ['Cron {j:std} ohne Lebenszeichen seit 181 min (Grenze 180)']),
    ('cron_puls', 'tag 1500', lambda t: _pl(puls={_job(t, 'tag'): [1500, 0]}), []),
    ('cron_puls', 'tag 1501', lambda t: _pl(puls={_job(t, 'tag'): [1501, 0]}), ['Cron {j:tag} ohne Lebenszeichen seit 1501 min (Grenze 1500)']),
    ('cron_puls', 'blind', _pl(puls_status='FEHLER: ~/puls fehlt'), ['Cron-Lebenszeichen blind: FEHLER: ~/puls fehlt -- {n:puls_jobs} Cron-Jobs ohne Waechter']),
    ('cron_puls', 'kein Objekt', _pl(puls='kaputt'), ['Cron-Lebenszeichen blind: OK']),
    ('cron_puls', 'ohne Attribut', _pl(puls=DEL, puls_status='FEHLER'), []),
    ('cron_puls', 'Zeuge alt', lambda t: _pl(publiziert_um='{T-2760}', puls={_job(t, 'tag'): [9999, 0]}), []),
    ('cron_puls', 'Text statt Zahl', lambda t: _pl(puls={_job(t, 'tag'): ['init', 'init']}), []),
    ('cron_puls', 'drei Werte', lambda t: _pl(puls={_job(t, 'tag'): [9999, 0, 1]}), []),
    ('freigabe', 'eine Datei', _pl(freigaben_status='FEHLT: 1 von 13', freigaben_fehlen=['byd_manager/SCHARF_OK']),
     ['Freigabe fehlt: byd_manager/SCHARF_OK -- dieser Teil steuert nicht mehr {t:freigabe_klammer}']),
    ('freigabe', 'Treiber', _pl(freigaben_status='FEHLT: 2 von 13', freigaben_fehlen=['treiber/a', 'treiber/b']),
     ['Freigabe fehlt: treiber/a, treiber/b -- dieser Teil liest den Plan wieder auf dem alten Weg {t:freigabe_klammer}']),
    ('freigabe', 'ein Treiber', _pl(freigaben_status='FEHLT: 1 von 13', freigaben_fehlen=['treiber/a']), ['Freigabe fehlt: treiber/a -- dieser Teil liest den Plan wieder auf dem alten Weg']),
    ('freigabe', 'gemischt', _pl(freigaben_status='FEHLT', freigaben_fehlen=['treiber/a', 'x']), ['Freigabe fehlt: treiber/a, x -- dieser Teil steuert nicht mehr']),
    ('freigabe', 'Text', _pl(freigaben_status='FEHLT', freigaben_fehlen='a/b'), ['Freigabe fehlt: a/b -- dieser Teil steuert nicht mehr']),
    ('freigabe', 'leere Liste', _pl(freigaben_status='FEHLT', freigaben_fehlen=[]), ['Freigabe fehlt:  -- dieser Teil steuert nicht mehr']),
    ('freigabe', 'Zeuge alt', _pl(freigaben_status='FEHLT', freigaben_fehlen=['x'], publiziert_um='{T-2760}'), []),
    ('rollen', 'zwei', _pl(rollen_status='BEFUND: 2 von 40', rollen_befunde=['wp.el_w: fehlt', 'haus.eg_c']),
     ['Rolle wp.el_w: fehlt -- Zuordnung oder Quelle pruefen', 'Rollen: haus.eg_c ohne brauchbaren Wert -- die Liste steht im Zeugen (platte.py)']),
    ('rollen', 'eine', _pl(rollen_status='BEFUND: 1 von 40', rollen_befunde=['netz.w: unavailable']), ['Rolle netz.w: unavailable -- Zuordnung oder Quelle pruefen']),
    ('rollen', 'ohne Liste', _pl(rollen_status='BEFUND: 2 von 40', rollen_befunde=[]), ['Rollen: BEFUND: 2 von 40 -- welche, steht nicht im Zeugen (platte.py)']),
    ('rollen', 'im Anlauf', dict(_pl(rollen_status='BEFUND: 1', rollen_befunde=['a: b']), anlauf={'lc': 900}), []),
    ('ausfall', 'Netz fehlt', {'netz.w': None}, ['Ausfall: {e:netz.w} fehlt -- Netzzaehler (Gen24)']),
    ('ausfall', 'Netz fehlt im Anlauf', {'netz.w': None, 'anlauf': {'lc': 900}}, []),
    ('ausfall', 'Netz 120 min', {'netz.w': {'s': 'unavailable', 'lc': 7200}}, []),
    ('ausfall', 'Netz 121 min', {'netz.w': {'s': 'unavailable', 'lc': 7260}}, ['Ausfall: {e:netz.w} unavailable seit 121 min (Grenze 120) -- Netzzaehler']),
    ('ausfall', 'EcoFlow-Modus', {'d2.modus': {'s': 'unknown', 'lc': 7260}}, ['Ausfall: {e:d2.modus} unknown seit 121 min (Grenze 120) -- EcoFlow-Modus']),
    ('ausfall', 'EcoFlow schlaeft', {'d2.modus': {'s': 'unknown', 'lc': 7260}, 'd2.status': {'s': 'offline'}, 'd2.soc': {'s': '20'}}, []),
    ('ausfall', 'ohne Zusatzakku', {'d2.modus': {'s': 'unknown', 'lc': 7260}, 'aus.verteiler': {'a': {'delta2_status': 'AUS: kein Zusatzakku'}}}, []),
    ('ausfall', 'Ladegrenze fehlt', {'d2.ladegrenze': None}, ['Ausfall: {e:d2.ladegrenze} fehlt -- EcoFlow-Ladegrenze']),
    ('ecoflow_schreibt', '2 Fehler', {'ecoflow_ziel_modus': {'a': {'schreibfehler_folge': 2, 'schreibfehler_seit': '2026-11-10T10:15:00+01:00', 'schreibfehler_letzter': 'Modus E1'}}},
     ['EcoFlow-Manager schreibt nicht: 2 scharfe Laeufe in Folge mit Schreibfehler (seit 10:15): Modus E1']),
    ('ecoflow_schreibt', 'unavailable', {'ecoflow_ziel_modus': {'a': {'schreibfehler_folge': 3, 'schreibfehler_letzter': 'x Unavailable'}}}, []),
    ('ecoflow_schreibt', '1 Fehler', {'ecoflow_ziel_modus': {'a': {'schreibfehler_folge': 1}}}, []),
    ('ecoflow_schreibt', 'alter Sensor', {'ecoflow_ziel_modus': None, 'ecoflow_modus_alt': {'s': 'ok', 'a': {'schreibfehler_folge': 2}}}, ['EcoFlow-Manager schreibt nicht: 2 ']),
    ('ecoflow_schreibt', 'Ziel tot', {'ecoflow_ziel_modus': {'s': 'unknown'}, 'ecoflow_modus_alt': {'s': 'ok', 'a': {'schreibfehler_folge': 2}}}, []),
    ('ha_fehler', 'vor 10 min', {'ha_fehler': {'s': '1', 'a': {'letzter': '{H-600} Fehler in x'}}}, ['Fehler in der Steuerung um 11:25 (1 heute): Fehler in x -- Einzelheiten in ha core logs']),
    ('ha_fehler', 'vor 60 min', {'ha_fehler': {'s': '2', 'a': {'letzter': '{H-3600} y'}}}, ['Fehler in der Steuerung um 10:35 (2 heute): y']),
    ('ha_fehler', 'vor 61 min', {'ha_fehler': {'s': '2', 'a': {'letzter': '{H-3660} y'}}}, []),
    ('ha_fehler', 'in 1 min', {'ha_fehler': {'s': '1', 'a': {'letzter': '{H+60} y'}}}, ['Fehler in der Steuerung um 11:36']),
    ('ha_fehler', 'in 2 min', {'ha_fehler': {'s': '1', 'a': {'letzter': '{H+120} y'}}}, []),
    ('ha_fehler', 'gestern', {'ha_fehler': {'s': '1', 'a': {'tag': '{D-1}', 'letzter': '{H-600} y'}}}, []),
    ('ha_fehler', 'null', {'ha_fehler': {'s': '0', 'a': {'letzter': '{H-600} y'}}}, []),
    ('ha_fehler', 'ohne Uhrzeit', {'ha_fehler': {'s': '1', 'a': {'letzter': 'Fehler'}}}, []),
    ('lastprofil', 'FEHLER', {'aus.zeitreihe_plan_48h': {'a': {'last_quelle': 'FEHLER: x'}}}, ['Lastprofil der Planung gestoert: FEHLER: x -- die 48-h-Reihe']),
    ('lastprofil', 'OK', {'aus.zeitreihe_plan_48h': {'a': {'last_quelle': 'OK'}}}, []),
    ('lastprofil', 'ZU WENIG', {'aus.zeitreihe_plan_48h': {'a': {'last_quelle': 'ZU WENIG: Startprofil'}}}, []),
    ('lastprofil', 'OKAY', {'aus.zeitreihe_plan_48h': {'a': {'last_quelle': 'OKAY'}}}, ['Lastprofil der Planung gestoert: OKAY']),
    ('lastprofil', 'alter Plan', {'aus.zeitreihe_plan_48h': {'a': {'last_quelle': 'FEHLER', 'publiziert_um': '{T-2760}'}}}, []),
    ('lastprofil', 'ohne Attribut', {'aus.zeitreihe_plan_48h': {'a': {'last_quelle': DEL}}}, []),
    ('motor_schweigt', 'Text', {'motor_schweigt': {'s': 'on', 'a': {'text': 'Motor antwortet nicht seit 11:10 -- Akkus im Grundzustand'}}},
     ['Motor antwortet nicht seit 11:10 -- Akkus im Grundzustand']),
    ('motor_schweigt', 'ohne Text', {'motor_schweigt': {'s': 'on', 'a': {'seit': '{T-3600}'}}}, ['Motor antwortet nicht seit 10:35']),
    ('motor_schweigt', 'Text ein Zeichen', {'motor_schweigt': {'s': 'on', 'a': {'text': 'X'}}}, ['X']),
    ('motor_schweigt', 'leerer Text', {'motor_schweigt': {'s': 'on', 'a': {'text': '', 'seit': '{T-60}'}}}, ['Motor antwortet nicht seit 11:34']),
    ('motor_schweigt', 'ohne seit', {'motor_schweigt': {'s': 'on'}}, ['Motor antwortet nicht seit ?']),
    ('motor_schweigt', 'aus', {'motor_schweigt': {'s': 'off', 'a': {'text': 'x'}}}, []),
    ('kein_plan', 'Folge des Motors', {'motor_schweigt': {'s': 'on'}, 'aus.verteiler': {'lu': 2760}}, []),
    ('lxc_frische', 'Folge des Motors', {'motor_schweigt': {'s': 'on'}, 'byd_pool': {'a': {'lauf': '{T-2760}'}}}, []),
    ('lxc_zeuge', 'kein Folge des Motors', {'motor_schweigt': {'s': 'on'}, 'aus.platte_frei': {'a': {'publiziert_um': '{T-2760}'}}}, ['LXC-Zeuge platte.py still']),
    ('deckel_zeuge', 'Folge des Motors', {'motor_schweigt': {'s': 'on'}, 'aus.deckel_zeuge': {'s': '{T-2760} | OK'}}, []),
    ('deckel_zeuge', 'meldet trotz Motor', {'motor_schweigt': {'s': 'on'}, 'aus.deckel_zeuge': {'s': '{T-60} | FEHLER'}}, ['Deckel-Zeuge meldet: ']),
    ('waermeplan', 'Folge des Motors', {'motor_schweigt': {'s': 'on'}, 'aus.waermeplan_48h': {'a': {'publiziert_um': '{T-3660}'}}}, []),
]

TAB_TEST = {   # Standort-Tabelle des Selbsttests (kuenstliche Namen; das Gate nimmt die echte)
    'fassung': NAMEN_FASSUNG,
    'listen': {'pv_zaehler': [['Dach A', 'pv.zaehler_tag[0]', True], ['Dach B', 'pv.zaehler_tag[1]', False], ['Dach C', 'pv.zaehler_tag[2]', True], ['Summe', 'pv.heute_kwh', False]],
               'lxc': [['m_haus', 'byd_pool', 'lauf', 'hausakku'], ['m_deckel', 'deckel_grund', 'lauf', 'hausakku'], ['m_zusatz', 'ecoflow_ziel_modus', 'lauf', 'zusatzakku'],
                       ['m_reihe', 'aus.zeitreihe_plan_48h', 'publiziert_um', None], ['m_strahl', 'aus.zeitstrahl', 'stand', None]],
               'kpi': [['K1', 'kpi_holz'], ['K2', 'kpi_waerme_signal'], ['K3', 'kpi_morgen'], ['K4', 'kpi_autarkie'], ['K5', 'kpi_solar'], ['K6', 'akku.deckel_effektiv']],
               'platte': [['P1', 'host_disk_free'], ['P2', 'aus.platte_frei']], 'ng_temps': ['ng_temp_werkstatt', 'ng_temp_garage', 'ng_temp_raum3'],
               'puls_jobs': [['j1', '1min'], ['j5', '5min'], ['js', 'std'], ['jt', 'tag']]},
    'texte': {'luefter_schalter': 'Schalter X', 'freigabe_klammer': '(Klammer K)'},
}
_TAB_NAMEN = ('automation_wp_steuerung', 'automation_wp_heartbeat', 'pv_rest_real', 'pv_morgen_real', 'sonne', 'pv_leistung_solarnet', 'wr_ausfall',
              'pv_prognose_ausfall', 'byd_pool', 'deckel_grund', 'ecoflow_ziel_modus', 'ecoflow_modus_alt', 'counter_stopp_heartbeat', 'wp_pth_kw',
              'isg_sole', 'isg_vorlauf', 'isg_volumenstrom', 'wp_thermisch_live', 'aussen_quellen', 'tagesbedarf_dyn', 'luefter_politik', 'luefter_tor',
              'luefter_kreisfolge', 'luefter_ueberschuss', 'luefter_aktor', 'luefter_automat', 'luefter_kreis_max', 'anlauf', 'systemcheck', 'kreis_ng',
              'kreis_haus', 'haus_mittel', 'haus_min', 'haus_max', 'host_disk_free', 'starts_echt', 'starts_heute', 'wp_netzbezug_dauer',
              'isg_soll_abweichung', 'wp_manager_aktiv', 'ha_fehler', 'motor_schweigt', 'kpi_holz', 'kpi_waerme_signal', 'kpi_morgen', 'kpi_autarkie',
              'kpi_solar', 'ng_temp_werkstatt', 'ng_temp_garage', 'ng_temp_raum3')
TAB_TEST['namen'] = dict({k: 'sensor' + '.t_' + k for k in _TAB_NAMEN}, eta_praefix='sensor' + '.t_eta_', isg_praefix='sensor' + '.t_isg_')


class KatAttrappe:
    """Katalog fuer den Selbsttest: jeder Schluessel bekannt, Rolle -> kuenstlicher Name; fehlt -> RolleFehlt"""
    class RolleFehlt(LookupError):
        pass

    def __init__(self, fehlt=()):
        self.fehlt = set(fehlt)

    def katalog(self):
        return {'eintraege': _KatAlle()}

    def ent(self, k):
        if k in self.fehlt:
            raise self.RolleFehlt(k)
        return 'sensor' + '.k_' + k.replace('.', '_')

    def liste(self, k):
        if k in self.fehlt:
            raise self.RolleFehlt(k)
        return ['sensor' + '.k_' + k.replace('.', '_') + '_' + str(i) for i in range(3)]


class _KatAlle:
    def __contains__(self, k):
        return True


_TOK = re.compile(r'\{(T|E|EI|H|D)([+-][0-9]+)?\}')


def _wert(v, j):
    """Zeit-Platzhalter der Faelle -> Werte (siehe Kopf des Selbsttests)"""
    if isinstance(v, dict):
        return {k: _wert(x, j) for k, x in v.items()}
    if isinstance(v, list):
        return [_wert(x, j) for x in v]
    if not isinstance(v, str):
        return v
    m = _TOK.fullmatch(v)
    if m and m.group(1) == 'E':
        return float(j + int(m.group(2) or 0))

    def ers(x):
        art, d = x.group(1), int(x.group(2) or 0)
        if art == 'T':
            return dt.datetime.fromtimestamp(j + d).astimezone().isoformat()
        if art == 'EI':
            return str(int(j + d))
        if art == 'H':
            return tsc(j + d, '%H:%M')
        if art == 'D':
            return tsc(j + d * 86400, '%Y-%m-%d')
        return str(j + d)
    return _TOK.sub(ers, v)


def fall_spec(mods, tab):
    """BASIS + Aenderungen -> {verweis: spec}"""
    m = mods(tab) if callable(mods) else mods
    spec = {k: dict(v, a=dict(v.get('a') or {})) for k, v in BASIS.items()}
    for ref, x in m.items():
        if x is None:
            spec.pop(ref, None)
            continue
        b = spec.get(ref, {'s': 'ok', 'a': {}})
        for k in ('s', 'lc', 'lu'):
            if k in x:
                b[k] = x[k]
        if 'A' in x:
            b['a'] = dict(x['A'])
        for k, v in (x.get('a') or {}).items():
            if v == DEL:
                b['a'].pop(k, None)
            else:
                b['a'][k] = v
        spec[ref] = b
    return spec


def baue_zustaende(spec, j, tab, kat):
    """{verweis: spec} -> {entity_id: zustand wie /api/states}; ein Verweis, der hier nicht da ist, fehlt einfach"""
    L0 = Lage({}, j, tab, kat)
    Z = {}
    for ref, sp in spec.items():
        try:
            if '+' in ref:
                p, x = ref.split('+', 1)
                eid = L0.n(p) + x
            else:
                eid = L0.n(ref)
        except NichtDa:
            continue
        lu = sp.get('lu', 60)
        lc = sp.get('lc', lu)
        Z[eid] = {'entity_id': eid, 'state': _wert(str(sp.get('s', 'ok')), j), 'attributes': _wert(sp.get('a') or {}, j),
                  'last_changed': dt.datetime.fromtimestamp(j - lc, dt.timezone.utc).isoformat(),
                  'last_updated': dt.datetime.fromtimestamp(j - lu, dt.timezone.utc).isoformat()}
    return Z


def erwartung_text(e, L, tab):
    """Platzhalter in Erwartungen: {o:REF} {e:REF} {l:LISTE:i} {t:TEXT} {j:KLASSE} {n:LISTE}"""
    def ers(x):
        art, a = x.group(1), x.group(2)
        if art == 'o':
            return obj(L.n(a))
        if art == 'e':
            return L.n(a)
        if art == 'l':
            n, i = a.split(':')
            return str(L.liste(n)[int(i)][0])
        if art == 't':
            return L.text(a)
        if art == 'j':
            return _job(tab, a)
        if art == 'n':
            return str(len(L.liste(a)))
        return x.group(0)
    return re.sub(r'\{([oeltjn]):([a-z0-9_.:\[\]]+)\}', ers, e)


def faelle_pruefen(nur=None, tab=None, kat=None, laut=False):
    """-> Liste der Fehlschlaege [(regel, fall, grund)]. nur: Menge von Regeln (fuer die Mutanten des Gates); immer dabei: die gesunde BASIS"""
    tab = tab or TAB_TEST
    kat = kat or Katalog(KatAttrappe())
    j = ts(SELBST_UHR)
    fehl = []
    L = Lage(baue_zustaende(fall_spec({}, tab), j, tab, kat), j, tab, kat)
    erg = rechne(L)
    laut_ = [k for k, r in erg.items() if r['texte'] or r['np']]
    if laut_:
        fehl.append(('*', 'BASIS gesund', 'schlagen an: %s' % ', '.join('%s %s' % (k, (erg[k]['np'] or erg[k]['texte'][0])[:60]) for k in laut_)))
    for regel_, name, mods, erw in FAELLE:
        if nur is not None and regel_ not in nur:
            continue
        L = Lage(baue_zustaende(fall_spec(mods, tab), j, tab, kat), j, tab, kat)
        r = rechne(L)[regel_]
        if erw == 'np':
            ok = r['np'] is not None
            grund = 'erwartet nicht pruefbar, war %r' % (r['texte'],)
        elif r['np']:
            ok, grund = False, 'nicht pruefbar: %s' % r['np']
        else:
            ew = [erwartung_text(e, L, tab) for e in erw]
            ok = len(ew) == len(r['texte']) and all(t.startswith(e) for t, e in zip(r['texte'], ew))
            grund = 'erwartet %r, war %r' % (ew, r['texte'])
        if not ok:
            fehl.append((regel_, name, grund[:400]))
        if laut:
            print('  %s %s: %s' % ('ok  ' if ok else 'FEHL', regel_, name))
    return fehl


def selbsttest():
    alt_tz = os.environ.get('TZ')
    os.environ['TZ'] = 'Europe/Berlin'
    time.tzset()
    ok = []

    def ck(b, t):
        ok.append(bool(b))
        print('  %s %s' % ('ok  ' if b else 'FEHL', t))

    tmp = tempfile.mkdtemp(prefix='waechter_selbsttest_')
    try:
        # 1 Filter wie HA
        ck(fl('2.5') == 2.5 and fl('x', -1) == -1 and fl(None, 7) == 7, 'float-Filter mit Vorgabe')
        try:
            fl('x')
            ck(False, 'float ohne Vorgabe wirft')
        except ValueError:
            ck(True, 'float ohne Vorgabe wirft')
        ck(ii('5') == 5 and ii('5.7') == 5 and ii(-0.5) == 0 and ii(5.9) == 5 and ii('x', -1) == -1 and ii(float('inf'), 3) == 3, 'int-Filter wie jinja2 do_int')
        ck(rnd(2.5) == 2 and isinstance(rnd(2.6), int) and rnd(0.125, 2) == 0.12 and rnd(6.06, 1) == 6.1, 'round: 0 Stellen int, sonst float')
        ck(isnum('1') and not isnum('nan') and not isnum('inf') and not isnum(None) and not isnum('x'), 'is_number')
        ck(ts('2026-11-10T10:35:00+00:00') == 1794306900.0 and ts(None, 0) == 0 and ts(12345, 0) == 0 and ts('19.09. 14:40:00', 0) == 0, 'as_timestamp: ISO, sonst Vorgabe')
        ck(ts('2026-11-10 11:35:00') == ts(SELBST_UHR), 'as_timestamp: naive Zeit ist Ortszeit')
        ck(tsc(ts(SELBST_UHR), '%H:%M %d.%m.') == '11:35 10.11.', 'timestamp_custom in Ortszeit')
        w = worte('Waechter Luefter Aussenfuehler Fuehler ueber Rueckfall ausserhalb')
        ck(w == 'W' + _AE + 'chter L' + _UE + 'fter Au' + _SZ + 'enf' + _UE + 'hler F' + _UE + 'hler ' + _UE + 'ber R' + _UE + 'ckfall au' + _SZ + 'erhalb'
           and worte('ueber_x') == 'ueber_x'
           and worte('a ueber b ausserhalb c').count(_UE) == 1 and rueck(worte('der Luefter faellt')) == 'der Luefter faellt', 'Wortliste vor- und rueckwaerts')
        ck(norm('seit 47 min, 6.5 kW') == 'seit # min, #.# kW', 'Ziffern als #')
        # 2 Namen
        L = Lage({}, 0, TAB_TEST, Katalog(KatAttrappe(fehlt=('heizstab.w',))))
        ck(L.n('wp.sg4').startswith('sensor' + '.k_') and L.n('pv.zaehler_tag[2]').endswith('_2') and L.n('isg_sole') == TAB_TEST['namen']['isg_sole'], 'Verweise: Rolle, Listen-Rolle, Tabelle')
        for ref in ('heizstab.w', 'pv.zaehler_tag[3]', 'gibt_es_nicht', 'A B'):
            try:
                L.n(ref)
                ck(False, 'Verweis %s -> nicht da' % ref)
            except NichtDa:
                ck(True, 'Verweis %s -> nicht da' % ref)
        ck(Lage({}, 0, TAB_TEST, None).n_opt('wp.sg4') is None and Lage({}, 0, {}, None).n_opt('isg_sole') is None, 'ohne Katalog bzw. ohne Tabelle: nicht da')
        # 3 die Faelle je Regel (feste Uhr)
        fehl = faelle_pruefen()
        abgedeckt = set(f[0] for f in FAELLE)
        ck(not fehl, 'Faelle: %d Lagen, %d Fehlschlaege%s' % (len(FAELLE) + 1, len(fehl), ''.join('\n      %s / %s: %s' % x for x in fehl[:12])))
        ck(abgedeckt == set(k for k, _, _ in REGELN), 'jede Regel hat Faelle (ohne: %s)' % sorted(set(k for k, _, _ in REGELN) - abgedeckt))
        an = collections.Counter(f[0] for f in FAELLE if f[3] and f[3] != 'np')
        aus = collections.Counter(f[0] for f in FAELLE if not f[3])
        ck(all(an[k] > 0 for k, _, _ in REGELN), 'jede Regel hat eine Lage mit Befund (ohne: %s)' % sorted(k for k, _, _ in REGELN if not an[k]))
        # SYSCHECK_V72: der Schalter wp_sperre_v1 aus -> die Regel schweigt auch bei kaputt und frischem Zeugen (wie das YAML)
        S['wp_sperre_v1'] = False
        try:
            fw = faelle_pruefen(nur={'wp_sperre'})
        finally:
            S['wp_sperre_v1'] = True
        ck(len(fw) == sum(1 for f in FAELLE if f[0] == 'wp_sperre' and f[3]) > 0 and all(x[2].endswith(', war []') for x in fw),
           'Schalter wp_sperre_v1 aus: jede Befund-Lage der Regel wp_sperre schweigt (%d)' % len(fw))
        ck(sum(1 for k, _, _ in REGELN if aus[k] > 0) >= len(REGELN) - 12, 'fast jede Regel hat eine Lage ohne Befund neben der BASIS (%d von %d)' % (sum(1 for k, _, _ in REGELN if aus[k] > 0), len(REGELN)))
        # 4 nicht pruefbar = nicht da (nie tot)
        j = ts(SELBST_UHR)
        tab2 = json.loads(json.dumps(TAB_TEST))
        del tab2['namen']['isg_soll_abweichung']
        del tab2['texte']['luefter_schalter']
        kat2 = Katalog(KatAttrappe(fehlt=('heizstab.w', 'd2.ladegrenze')))
        L = Lage(baue_zustaende(fall_spec({'luefter_automat': {'s': 'off'}}, tab2), j, tab2, kat2), j, tab2, kat2)
        e2 = rechne(L)
        ck(e2['isg_soll']['np'] and 'Standort-Tabelle' in e2['isg_soll']['np'] and e2['ohmpilot']['np'] and 'nicht zugeordnet' in e2['ohmpilot']['np'],
           'Name fehlt in der Tabelle bzw. Rolle nicht zugeordnet -> nicht pruefbar mit Grund')
        ck(e2['luefter_aktor']['np'] and e2['ausfall']['np'] is None and e2['ausfall']['texte'] == [], 'fehlender Text -> nicht pruefbar; fehlende Zusatz-Rolle beim Ausfall -> nicht da, kein Befund')
        L = Lage(baue_zustaende(fall_spec({}, TAB_TEST), j, TAB_TEST, Katalog(KatAttrappe())), j, TAB_TEST, None)
        e3 = rechne(L)
        ck(e3['sg_ready']['np'] and e3['luefter_tor']['np'] is None and e3['luefter_tor']['texte'] == [], 'ohne Katalog: Rollen-Regeln nicht pruefbar, reine Tabellen-Regeln rechnen')
        L = Lage(baue_zustaende(fall_spec({}, TAB_TEST), j, TAB_TEST, Katalog(KatAttrappe())), j, {}, Katalog(KatAttrappe()))
        e4 = rechne(L)
        ck(sum(1 for r in e4.values() if r['np']) >= 25 and e4['sg_ready']['np'] is None, 'ohne Standort-Tabelle: ihre Regeln nicht pruefbar, Katalog-Regeln rechnen (%d np)' % sum(1 for r in e4.values() if r['np']))

        def boom(L_):
            raise ZeroDivisionError('x')
        REGELN.append(('boom', boom, ()))
        try:
            e5 = rechne(Lage({}, j, TAB_TEST, Katalog(KatAttrappe())))
            ck(e5['boom']['np'].startswith('Fehler: ZeroDivisionError') and 'sg_ready' in e5, 'ein Fehler in einer Regel kostet nur diese Regel')
        finally:
            REGELN.pop()
        # 5 Zuordnung und Vergleich
        L = Lage(baue_zustaende(fall_spec({'kreis_haus': None, 'kreis_ng': {'s': 'unavailable'}, 'luefter_politik': {'lu': 960}}, TAB_TEST), j, TAB_TEST, Katalog(KatAttrappe())),
                 j, TAB_TEST, Katalog(KatAttrappe()))
        e6 = rechne(L)
        alle_py = [worte(t) for r in e6.values() for t in r['texte']]
        ck(len(alle_py) == 3, 'Vergleichslage: drei Befunde (%d)' % len(alle_py))
        ya = [re.sub('16 min', '17 min', t) for t in alle_py] + ['BYD-Manager im R' + _UE + 'ckfall: x', 'WP-Anbindung: ISG-Entry FEHLT', 'etwas ganz anderes']
        v = vergleich(e6, ya, L)
        z = v['zahlen']
        ck(z['gleich'] == len(REGELN) and z['anders'] == 0 and z['yaml_ohne_regel'] == 1 and z['yaml_mehrdeutig'] == 0 and v['nicht_portiert']['byd_rueckfall']['yaml']
           and v['nicht_portiert']['isg_entry']['yaml'], 'Vergleich: Ziffern egal, Wortliste, nicht portierte zugeordnet, fremder Text ohne Regel (%s)' % z)
        v2 = vergleich(e6, ya[1:], L, vorher={'regeln': {k: {'anders_folge': 1} for k, _, _ in REGELN}})
        ka = [k for k, r in v2['regeln'].items() if r['vergleich'] == 'anders']
        ck(len(ka) == 1 and v2['regeln'][ka[0]]['anders_folge'] == 2 and v2['zahlen']['anders_stehend'] == 1 and v2['regeln']['sg_ready']['anders_folge'] == 0,
           'Vergleich: fehlt dem YAML ein Text -> anders, Folge aus der Vordatei (%s)' % ka)
        v3 = vergleich(e6, ya + [alle_py[0]], L)
        ck(v3['zahlen']['anders'] == 1, 'Vergleich: doppelter YAML-Text -> anders (Multimenge)')
        v4 = vergleich(e6, None, L)
        ck(v4['zahlen']['offen'] == len(REGELN) and v4['zahlen']['gleich'] == 0, 'YAML nicht lesbar -> alles offen')
        # Muster: jede Erwartung jedes Falls trifft genau ihre Regel (keine Mehrdeutigkeit)
        mehr, falsch = [], []
        for regel_, name, mods, erw in FAELLE:
            if not erw or erw == 'np':
                continue
            L = Lage(baue_zustaende(fall_spec(mods, TAB_TEST), j, TAB_TEST, Katalog(KatAttrappe())), j, TAB_TEST, Katalog(KatAttrappe()))
            zu, ohne, me = zuordnen([worte(t) for t in rechne(L)[regel_]['texte']], L)
            if me:
                mehr.append((regel_, name))
            if ohne or any(zu[k] for k in zu if k != regel_):
                falsch.append((regel_, name))
        ck(not mehr and not falsch, 'Muster: jeder Befund-Text aller Faelle trifft genau seine Regel (mehrdeutig %s, falsch %s)' % (mehr[:5], falsch[:5]))
        # 6 YAML lesen
        sy = TAB_TEST['namen']['systemcheck']
        Z = {sy: {'state': '1', 'attributes': {'befunde': ['a'], 'stand': dt.datetime.fromtimestamp(j - 400).astimezone().isoformat(), 'version': 'SYSTEMCHECK_V71'}}}
        t, k = yaml_lesen(Lage(Z, j, TAB_TEST, None))
        ck(t == ['a'] and k['lesbar'] and k['alter_s'] == 400, 'YAML lesen: Texte und Alter')
        Z[sy]['attributes']['stand'] = dt.datetime.fromtimestamp(j - 901).astimezone().isoformat()
        ck(yaml_lesen(Lage(Z, j, TAB_TEST, None))[0] is None, 'YAML aelter als 15 min -> nicht vergleichbar')
        Z[sy]['attributes']['befunde'] = 'kaputt'
        ck(yaml_lesen(Lage(Z, j, TAB_TEST, None))[0] is None and yaml_lesen(Lage({}, j, TAB_TEST, None))[1]['grund'] == 'sensor nicht da', 'YAML ohne Liste bzw. ohne Sensor -> nicht vergleichbar')
        # 7 ein Lauf mit HA-Attrappe: Datei, Folge, HA tot
        home = os.path.join(tmp, 'home')
        Zh = baue_zustaende(fall_spec({'kreis_ng': {'s': 'unavailable'}}, TAB_TEST), j, TAB_TEST, Katalog(KatAttrappe()))
        Zh[sy] = {'state': '1', 'last_changed': '2026-11-10T10:34:00+00:00', 'last_updated': '2026-11-10T10:34:00+00:00',
                  'attributes': {'befunde': [], 'stand': dt.datetime.fromtimestamp(j - 60).astimezone().isoformat(), 'version': 'SYSTEMCHECK_V71'}}
        d, p = lauf(home, j, lies=lambda: Zh, namen=TAB_TEST, katalog=Katalog(KatAttrappe()))
        dd = json.load(open(p, encoding='ascii'))
        raw = open(p, 'rb').read()
        ck(dd['ok'] and dd['fassung'] == DATEI_FASSUNG == 'WAECHTER_V1' and dd['code'] == VERSION and dd['regeln']['kreis_ng']['befund'] == 'ja' and dd['regeln']['kreis_ng']['vergleich'] == 'anders'
           and dd['regeln']['kreis_ng']['anders_folge'] == 1 and dd['zahlen']['anders'] == 1 and dd['meldet'] is False and dd['laeufe'] == 1, 'Lauf: Datei mit Befund, Vergleich, Folge 1')
        ck(sum(b > 127 for b in raw) == 0 and oct(os.stat(p).st_mode & 0o777) == '0o644' and not [x for x in os.listdir(os.path.dirname(p)) if x.startswith('.waechter_')],
           'Datei: ASCII, Modus 644, kein Rest der atomaren Schreibung')
        d2_, _ = lauf(home, j + 300, lies=lambda: Zh, namen=TAB_TEST, katalog=Katalog(KatAttrappe()))
        ck(d2_['regeln']['kreis_ng']['anders_folge'] == 2 and d2_['zahlen']['anders_stehend'] == 1 and d2_['laeufe'] == 2 and d2_['erster_lauf'] == dd['erster_lauf'],
           'zweiter Lauf: Folge 2, erster Lauf bleibt')
        rc = nachlauf(5, home, j + 300 + 60)
        ck(rc == 1, 'Nachlauf: stehend anders -> rc 1')
        Zh[sy]['attributes']['befunde'] = [worte(t) for t in d2_['regeln']['kreis_ng']['texte']]
        lauf(home, j + 600, lies=lambda: Zh, namen=TAB_TEST, katalog=Katalog(KatAttrappe()))
        ck(nachlauf(5, home, j + 660) == 0 and nachlauf(30, home, j + 660) == 1, 'Nachlauf: gleich -> rc 0 erst nach MIN Minuten')

        # der echte Leseweg: basis.zugang (Umgebung) + basis.ha gegen eine HA-Attrappe auf 127.0.0.1; das Token entsteht hier und geht nirgends hin
        import secrets
        import threading
        from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
        tok = secrets.token_hex(16)
        gesehen = []

        class HAx(BaseHTTPRequestHandler):
            def log_message(self, *a):
                return

            def do_GET(self):
                gesehen.append((self.path, self.headers.get('Authorization') == 'Bearer ' + tok))
                if self.path != '/api/states' or self.headers.get('Authorization') != 'Bearer ' + tok:
                    self.send_response(401)
                    self.end_headers()
                    return
                b = json.dumps([dict(v, entity_id=k) for k, v in Zh.items()]).encode()
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Content-Length', str(len(b)))
                self.end_headers()
                self.wfile.write(b)
        srv = ThreadingHTTPServer(('127.0.0.1', 0), HAx)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        alt_env = {k: os.environ.get(k) for k in ('HASS_URL', 'HASS_TOKEN')}
        try:
            os.environ['HASS_URL'] = 'http://127.0.0.1:%d/api' % srv.server_address[1]
            os.environ['HASS_TOKEN'] = tok
            oben = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            if oben not in sys.path:
                sys.path.insert(0, oben)
            home2 = os.path.join(tmp, 'home2')
            d4, p4 = lauf(home2, j, namen=TAB_TEST, katalog=Katalog(KatAttrappe()))
            ck(d4['ok'] and d4['zustaende'] == len(Zh) and gesehen == [('/api/states', True)] and tok not in open(p4).read(),
               'echter Leseweg: ein GET /api/states mit Bearer aus der Umgebung, Token nicht in der Datei (%s)' % [g[0] for g in gesehen])
            os.environ['HASS_TOKEN'] = 'falsch-' + tok[:4]
            d5, _ = lauf(home2, j, namen=TAB_TEST, katalog=Katalog(KatAttrappe()))
            ck(d5['ok'] is False and d5['grund'] == 'HA nicht lesbar (HTTPError)', 'falsches Token -> ok false (HTTPError), kein Befund aus Luft')
        finally:
            srv.shutdown()
            srv.server_close()
            for k, v in alt_env.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v

        def tot():
            raise OSError('Verbindung')
        d3, _ = lauf(home, j + 900, lies=tot, namen=TAB_TEST, katalog=Katalog(KatAttrappe()))
        ck(d3['ok'] is False and d3['grund'] == 'HA nicht lesbar (OSError)' and json.load(open(p))['ok'] is False, 'HA nicht lesbar -> Datei mit ok false und Grund (ohne Adresse)')
        ck(nachlauf(1, home, j + 960) == 1, 'Nachlauf: ok false -> rc 1')
        # 8 Datenschutz und Geheimnis: der Code traegt keinen Entity-Namen, keine Adresse, keinen Klarnamen
        src = open(os.path.abspath(__file__), encoding='ascii').read()
        ent = re.findall(r'\b(?:sensor|binary_sensor|switch|input_number|input_boolean|input_text|input_datetime|counter|automation|select|number|sun|button|climate)\.[a-z0-9_]+', src)
        ck(not ent, 'kein Entity-Name im Code (%d)' % len(ent))
        ck(not re.search(r'(?<![\d.])(?:10|172|192)\.\d{1,3}\.\d{1,3}\.\d{1,3}', src) and not re.search('dah' + 'me|dan' + 'iel', src, re.I), 'keine private Adresse, kein Orts- oder Klarname')
        ck(not re.search('(?i)(tok' + 'en|pass' + 'word|sec' + 'ret)' + r'\s*[:=]\s*["\'][^"\']{6,}', src), 'kein Geheimnis-Literal')
    finally:
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)
        if alt_tz is None:
            os.environ.pop('TZ', None)
        else:
            os.environ['TZ'] = alt_tz
        time.tzset()
    n = sum(ok)
    print('WAECHTER SELBSTTEST %d ok / %d FEHL' % (n, len(ok) - n))
    return 0 if n == len(ok) else 1


if __name__ == '__main__':
    sys.exit(main())
