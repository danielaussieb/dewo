# -*- coding: ascii -*-
"""basis.akku_ha -- AKKU_HA_V1 (20.12.2026, Paket nach 28, Bauform doku claude/BAU_2026-12-70_AKKU_HA.md): der Hausakku eines fremden Standorts
ueber die Entities seiner Hersteller-Integration in Home Assistant (number, select, switch) -- Steller ha_profil am Stellweg hausakku.

Ein Geraet (anlage.json dinge[].geraet, Fassung GERAET_V1) mit schalten.art 'akku' und stellweg 'hausakku'. Der Geraete-Treiber
(basis/treiber_geraet.py --alle) fuehrt es wie jedes Geraet mit Steller ha_profil (App, Stellweg-Test, Schreibtor, Schutz ohne App), nur die
Regel ist hier: das Wort der Absicht (ABSICHT_V1 hausakku: frei | halten | nicht_laden | laden mit den Zusaetzen entladen_max_w, laden_max_w,
ladeleistung_w) wird in GRIFFE uebersetzt. Ein Griff ist eine Faehigkeit des Geraets, eine Liste von Setzungen {entity, wert[, einheit, nenn_w,
spannung_v]} -- wert eine feste Zahl/Option/on|off oder '$w' (die Leistung der Zeile in W, in die Einheit der Entity umgerechnet):
  halten           entladen_max_w == 0     (Entladen sperren: Entladegrenze 0, Modus 'hold', Min-SoC hoch ...)
  entladen_grenze  entladen_max_w  > 0     ($w = Entladegrenze)
  nicht_laden      laden_max_w == 0        (Laden sperren)
  laden_grenze     laden_max_w  > 0        ($w = Ladegrenze)
  netzladen        ladeleistung_w          ($w = Ladeleistung aus dem Netz; Modus + Leistung)
Fehlt der noetige Griff, lehnt der Treiber die Zeile ab (Rahmen: ABGELEHNT, Normalzustand) -- nie ein stiller Ersatz; der Verteiler (V152
AKKU_KANN_V1) plant nur, was die Griffe koennen. Zwei aktive Griffe mit verschiedenem Ziel an derselben Entity: abgelehnt.
Normalzustand 'frei': jede Entity, die wir gestellt haben, geht auf ihren Grundwert (basis) zurueck -- den Wert, der vor unserer ersten Aenderung
stand (je Entity einmal gemerkt, im Zustand und in der Ablage akku_basis.json). Eine Entity, die wir nie gestellt haben, fassen wir nie an.
Einheit von '$w' (AKKU_EINHEIT_V1): die Einheit der Setzung, sonst unit_of_measurement der Entity; beide da und verschieden -> abgelehnt.
  W, kW, MW ueber basis.norm.umrechnen; '%' = Anteil der Nennleistung (nenn_w der Setzung, Pflicht); 'A' = W / spannung_v (Pflicht).
  Gerundet zur sicheren Seite: abgerundet auf step (Vorgabe 1), gegen min/max der Entity: unter min oder ueber max -> abgelehnt (nie gekappt).
Hand: steht an einer von uns gestellten Entity ein anderer Wert als unserer (und nicht der gerade verlangte), vergisst der Treiber diese
  Entity (ihr Wert ist jetzt der des Menschen) und meldet Hand -> der Rahmen pausiert hand_pause_s (schutz.hand_min, Vorgabe 15 min).
Herzschlag (HERZSCHLAG_V1 wie TREIBER_ENTITY): jeder gestellte Nicht-Grundwert traegt bis = jetzt + ablauf_s (schutz.ablauf_s, Vorgabe 900 s),
  je Lauf erneuert; Laufluecke -> Nachsorge stellt den Grundwert, dieselbe Zeile stellt danach nicht wieder. MOTOR_STOPP_V1, TEST_SPERRE_V1,
  RUECKZUG_V1 (mit Karenz) und FREMD_HA_V1 (ha_regel) wie der Geraete-Treiber.
Schutz des Stellwegs (Katalog hausakku): netzladen_gesperrt_bei_wp (Rolle wp.sg4 'on' oder unlesbar), _bei_auto (Rolle auto.laedt 'on' oder
  unlesbar), _ohne_ladestand (Rolle akku.soc fehlt oder keine Zahl) -- nur fuer Zeilen mit ladeleistung_w; totmann_je_fenster im Geraet.
Schutz ohne App (Integration, GESICHT AKKU_SCHUTZ_V1): der Kanal traegt basis {entity: Grundwert} und stellt_hier {entity: Wert} unserer
  Nicht-Grundwerte -- schweigt die App, stellt die Integration jede noch stehende Entity auf ihren Grundwert.
Schreibreihenfolge: erst die Ruecknahmen (in umgekehrter Griff-Reihenfolge), dann die neuen Werte in Griff-Reihenfolge (Leistung vor Modus).
Schalter AKKU (Rueckweg: sed -i 's/^AKKU = True/AKKU = False/' basis/akku_ha.py -> ein Geraet mit art akku endet mit FEHLER, stellt nichts).
Aufruf: python3 -B ~/basis/akku_ha.py --selbsttest | --mutanten     (ohne Netz, nur Temp-Ordner)
"""
import datetime as dt
import json
import math
import os
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from basis import treiber as rahmen   # noqa: E402

FASSUNG = 'AKKU_HA_V1'
AKKU = True
ART = 'akku'
STELLWEG = 'hausakku'
GRIFFE = ('halten', 'entladen_grenze', 'nicht_laden', 'laden_grenze', 'netzladen')
ZUSAETZE = ('entladen_max_w', 'laden_max_w', 'ladeleistung_w')
AUSKUNFT = ('auto_budget_kwh', 'auto_hart_pct', 'auto_status', 'auto_stand', 'auto_soc_pct', 'auto_version')   # Stellweg-Zusatz: nur Auskunft
DOMAINS = {'number': 'zahl', 'input_number': 'zahl', 'select': 'auswahl', 'input_select': 'auswahl', 'switch': 'schalter', 'input_boolean': 'schalter'}
ABLAUF_S_VORGABE = 900.0
HAND_PAUSE_S_VORGABE = 900.0
ZURUECK_WARTE_S = 10.0
TOL = 1e-6
BASIS_DATEI = 'akku_basis.json'
BASIS_FASSUNG = 'AKKU_BASIS_V1'
ROLLEN = (('soc', 'akku.soc'), ('wp', 'wp.sg4'), ('auto', 'auto.laedt'))
WAECHTER_PFLICHT = True   # AKKU_WAECHTER_V1: Netzladen nur, solange <ordner>/waechter.json frisch ist und akku AKKU_SCHUTZ_V1 traegt (die Integration stellt
# ohne App jede eigene Entity auf ihren Grundwert). Rueckweg: sed -i 's/^WAECHTER_PFLICHT = True/WAECHTER_PFLICHT = False/' basis/akku_ha.py -- nie ohne Grund:
# ohne Waechter bliebe ein Netzladen nach einem Ausfall der App stehen (number-Entities laufen nie von selbst ab).
WAECHTER_FRISCH_S = 180.0   # wie treiber_evcc: die Integration fragt je 30 s, der Motor schreibt hoechstens je 60 s
WAECHTER_AKKU = 'AKKU_SCHUTZ_V1'
UNLESBAR = ('unavailable', 'unknown', '', None)
SOLL_DOMAINS = ('climate', 'water_heater')   # GRIFF_SOLL_V1 (WP_HA_V1): Soll-Temperatur als Zahl (Attribut temperature, Dienst set_temperature) -- nur
# fuer Griffe der Waermepumpe (basis/wp_ha.py); griffe() des Akkus kennt sie nicht (DOMAINS), lesen und schreiben koennen sie hier fuer beide.


def ist_akku(g):
    sch = (g or {}).get('schalten') if isinstance((g or {}).get('schalten'), dict) else {}
    return sch.get('art') == ART


def _zahl(v):
    if isinstance(v, bool) or v is None:
        return None
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def _state(W, eid):
    z = (W or {}).get(eid)
    return z.get('state') if isinstance(z, dict) else None


def _attr(W, eid, a):
    z = (W or {}).get(eid)
    return ((z.get('attributes') or {}) if isinstance(z, dict) else {}).get(a)


def domain_art(eid):
    return DOMAINS.get(str(eid).split('.', 1)[0]) if isinstance(eid, str) and '.' in eid else None


# ---------------- rein: Griffe ----------------
def griffe(g):
    """-> (griffe {name: [setzung]}, fehler [text]) aus schalten.griffe; rein. Eine Setzung: entity mit bekannter Domain, wert (Zahl, Text oder
    '$w'), '$w' nur an einer Zahl-Entity; an einem Schalter wert 'on'|'off'. Eine Entity in zwei Griffen ist erlaubt (Fronius: Grenze 0 und
    Grenze $w), Konflikte prueft erst soll_werte."""
    sch = (g or {}).get('schalten') or {}
    roh = sch.get('griffe')
    F, G = [], {}
    if not isinstance(roh, dict) or not roh:
        return {}, ['schalten.griffe fehlt oder leer']
    for n, L in roh.items():
        if n not in GRIFFE:
            F.append('Griff %s unbekannt (kennt: %s)' % (n, ', '.join(GRIFFE)))
            continue
        if not isinstance(L, list) or not L:
            F.append('Griff %s: keine Setzungen' % n)
            continue
        ok = []
        for s in L:
            if not isinstance(s, dict) or not isinstance(s.get('entity'), str):
                F.append('Griff %s: Setzung ohne entity' % n)
                continue
            a = domain_art(s['entity'])
            w = s.get('wert')
            if a is None:
                F.append('Griff %s: %s -- Domain nicht stellbar' % (n, s['entity']))
            elif w == '$w' and a != 'zahl':
                F.append('Griff %s: $w nur an einer Zahl (%s)' % (n, s['entity']))
            elif w == '$w' and n in ('halten', 'nicht_laden'):
                F.append('Griff %s: braucht einen festen Wert, kein $w' % n)
            elif w != '$w' and a == 'zahl' and _zahl(w) is None:
                F.append('Griff %s: %s braucht eine Zahl' % (n, s['entity']))
            elif a == 'schalter' and w not in ('on', 'off'):
                F.append('Griff %s: %s braucht on oder off' % (n, s['entity']))
            elif a == 'auswahl' and (not isinstance(w, str) or not w):
                F.append('Griff %s: %s braucht eine Option' % (n, s['entity']))
            elif w == '$w' and s.get('einheit') == '%' and not (_zahl(s.get('nenn_w')) or 0) > 0:
                F.append('Griff %s: Einheit %% braucht nenn_w > 0' % n)
            elif w == '$w' and s.get('einheit') == 'A' and not (_zahl(s.get('spannung_v')) or 0) > 0:
                F.append('Griff %s: Einheit A braucht spannung_v > 0' % n)
            else:
                ok.append(dict(s))
        if ok and len(ok) == len(L):
            G[n] = ok
    if n_netz_ohne_w(G):
        F.append('Griff netzladen: keine Setzung mit $w (die Ladeleistung ginge verloren)')
        G.pop('netzladen', None)
    return G, F


def n_netz_ohne_w(G):
    return 'netzladen' in G and not any(s.get('wert') == '$w' for s in G['netzladen'])


def entities(G):
    """alle Entities der Griffe in Griff-Reihenfolge (GRIFFE, dann Setzung), ohne Doppel. GRIFF_SOLL_V1: danach die Griffe, die GRIFFE nicht kennt
    (Waermepumpe: anheben, sperren), in ihrer Reihenfolge."""
    out = []
    for n in list(GRIFFE) + [k for k in G if k not in GRIFFE]:
        for s in G.get(n) or []:
            if s['entity'] not in out:
                out.append(s['entity'])
    return out


def kann(g):
    """AKKU_KANN_V1: die Faehigkeiten des Geraets (Namen der gueltigen Griffe) -- dieselbe Liste liest der Verteiler (vt_08 V152)."""
    return [n for n in GRIFFE if n in griffe(g)[0]]


def teile_der_zeile(zusatz):
    """-> ([(griff, w|None)], fehler) aus dem Zusatz der Zeile (rein)"""
    T, F = [], []
    for k in sorted(zusatz or {}):
        v = zusatz[k]
        if k not in ZUSAETZE:
            continue
        if v is None:
            continue
        x = _zahl(v)
        if x is None or x < 0:
            F.append('%s=%r ist keine Leistung >= 0' % (k, v))
            continue
        if k == 'entladen_max_w':
            T.append(('halten', None) if x == 0 else ('entladen_grenze', x))
        elif k == 'laden_max_w':
            T.append(('nicht_laden', None) if x == 0 else ('laden_grenze', x))
        elif x > 0:
            T.append(('netzladen', x))
    return T, F


def einheit_wert(w, s, W):
    """AKKU_EINHEIT_V1: Leistung w (W) -> Wert in der Einheit der Entity, abgerundet auf step, gegen min/max. -> (wert, None) | (None, grund)"""
    eid = s['entity']
    eu, ue = s.get('einheit'), _attr(W, eid, 'unit_of_measurement')
    if eu and ue and eu != ue:
        try:
            from basis import norm
            gleich = norm.einheit(eu) == norm.einheit(ue)
        except Exception:
            gleich = False
        if not gleich:
            return None, '%s: Einheit der Setzung %s, die Entity sagt %s' % (eid, eu, ue)
    u = eu or ue
    if not u:
        return None, '%s: keine Einheit (weder Setzung noch Entity)' % eid
    if u == '%':
        nw = _zahl(s.get('nenn_w'))
        if not nw or nw <= 0:
            return None, '%s: %% ohne nenn_w' % eid
        x = w / nw * 100.0
    elif u == 'A':
        sv = _zahl(s.get('spannung_v'))
        if not sv or sv <= 0:
            return None, '%s: A ohne spannung_v' % eid
        x = w / sv
    else:
        try:
            from basis import norm
            x = norm.umrechnen(w, 'W', u)
        except Exception as e:
            return None, '%s: Einheit %s nicht umrechenbar (%s)' % (eid, u, str(e)[:60])
    st = _zahl(_attr(W, eid, 'step')) or 1.0
    st = st if st > 0 else 1.0
    lo, hi = _zahl(_attr(W, eid, 'min')), _zahl(_attr(W, eid, 'max'))
    x = math.floor(x / st + 1e-9) * st
    x = round(x, 6)
    if lo is not None and x < lo - TOL:
        return None, '%s: %s %s unter dem Minimum %s' % (eid, x, u, lo)
    if hi is not None and x > hi + TOL:
        return None, '%s: %s %s ueber dem Maximum %s' % (eid, x, u, hi)
    return x, None


def soll_werte(G, zusatz, W):
    """-> (ziele {entity: wert}, reihe [entity], teile [griff], fehler|None). Rein. Leerer Zusatz (frei) -> keine Ziele."""
    T, F = teile_der_zeile(zusatz)
    if F:
        return {}, [], [], '; '.join(F)
    Z, R, teile = {}, [], []
    for n, w in T:
        if n not in G:
            return {}, [], [], 'Faehigkeit %s fehlt am Geraet (kann: %s)' % (n, ', '.join(x for x in GRIFFE if x in G) or 'nichts')
        teile.append(n)
        for s in G[n]:
            eid = s['entity']
            if s.get('wert') == '$w':
                v, gr = einheit_wert(w, s, W)
                if gr:
                    return {}, [], [], gr
            elif domain_art(eid) == 'zahl':
                v = _zahl(s['wert'])
            else:
                v = s['wert']
            if eid in Z and not _gleich(Z[eid], v):
                return {}, [], [], '%s: zwei Griffe wollen %s und %s' % (eid, Z[eid], v)
            if eid not in Z:
                R.append(eid)
            Z[eid] = v
    return Z, R, teile, None


def _gleich(a, b):
    x, y = _zahl(a), _zahl(b)
    if x is not None and y is not None:
        return abs(x - y) <= TOL
    return str(a) == str(b)


def ist_wert(W, eid):
    """der Wert der Entity in der Form, in der wir ihn stellen (Zahl fuer number, Text sonst); None = unlesbar"""
    if str(eid).split('.', 1)[0] in SOLL_DOMAINS:   # GRIFF_SOLL_V1: die Soll-Temperatur (Attribut), der Zustand ist die Betriebsart
        return None if _state(W, eid) in UNLESBAR else _zahl(_attr(W, eid, 'temperature'))
    s = _state(W, eid)
    if s in UNLESBAR:
        return None
    if domain_art(eid) == 'zahl':
        return _zahl(s)
    return str(s)


def dienst_fuer(eid, wert):
    """-> (domain, dienst, daten)"""
    dom = eid.split('.', 1)[0]
    if dom in SOLL_DOMAINS:   # GRIFF_SOLL_V1
        return dom, 'set_temperature', {'entity_id': eid, 'temperature': wert}
    a = DOMAINS[dom]
    if a == 'zahl':
        return dom, 'set_value', {'entity_id': eid, 'value': wert}
    if a == 'auswahl':
        return dom, 'select_option', {'entity_id': eid, 'option': wert}
    return dom, 'turn_on' if wert == 'on' else 'turn_off', {'entity_id': eid}


def akku_waechter(ordner, jetzt):
    """AKKU_WAECHTER_V1: -> (frisch, grund). <ordner>/waechter.json {fassung WAERME_WAECHTER_V1, stand, akku AKKU_SCHUTZ_V1} hoechstens
    WAECHTER_FRISCH_S alt; nie ueber einen Verweis. Wirft nie."""
    p = os.path.join(ordner or '', 'waechter.json')
    try:
        if not ordner or not os.path.lexists(p):
            return False, 'der Waechter in Home Assistant hat sich nie gemeldet'
        if os.path.islink(p):
            return False, 'waechter.json ist ein Verweis'
        with open(p, encoding='ascii') as f:
            d = json.loads(f.read(4096))
        if not isinstance(d, dict) or d.get('fassung') != 'WAERME_WAECHTER_V1' or not isinstance(d.get('stand'), str):
            return False, 'waechter.json: fremde Fassung'
        if d.get('akku') != WAECHTER_AKKU:
            return False, 'die Integration schuetzt den Akku nicht (ohne %s)' % WAECHTER_AKKU
        a = jetzt - dt.datetime.fromisoformat(d['stand']).timestamp()
        if not -60 <= a <= WAECHTER_FRISCH_S:
            return False, 'der Waechter in Home Assistant meldet sich seit %.0f s nicht' % a
        return True, None
    except Exception as e:   # noqa: BLE001
        return False, 'waechter.json unlesbar (%s)' % type(e).__name__


def schutz_netzladen(werte, rollen, soll):
    """-> {name: (greift, text)} fuer die drei Netzlade-Regeln; greift nur fuer eine Zeile mit ladeleistung_w > 0 (rein)"""
    netz = (_zahl((soll or {}).get('zusatz', {}).get('ladeleistung_w')) or 0) > 0
    out = {}
    for name, rolle, an_text in (('netzladen_gesperrt_bei_wp', 'wp', 'die Waermepumpe ist freigegeben'), ('netzladen_gesperrt_bei_auto', 'auto', 'das Auto laedt')):
        eid = (rollen or {}).get(rolle)
        if not netz:
            out[name] = (False, 'kein Netzladen')
        elif eid is None:
            out[name] = (False, 'Rolle nicht zugeordnet')
        else:
            st = _state(werte, eid)
            out[name] = (True, an_text) if st == 'on' else ((True, '%s unlesbar (%s)' % (eid, st)) if st in UNLESBAR else (False, '%s %s' % (eid, st)))
    eid = (rollen or {}).get('soc')
    if not netz:
        out['netzladen_gesperrt_ohne_ladestand'] = (False, 'kein Netzladen')
    elif eid is None or _zahl(_state(werte, eid)) is None:
        out['netzladen_gesperrt_ohne_ladestand'] = (True, 'Ladestand nicht lesbar')
    else:
        out['netzladen_gesperrt_ohne_ladestand'] = (False, 'Ladestand %s %%' % _state(werte, eid))
    out['totmann_je_fenster'] = (False, 'im Geraet (Herzschlag je Wert)')
    return out


# ---------------- das Geraet ----------------
def _teil_klasse():
    from basis import treiber_geraet as tg

    class AkkuTeil(tg.GeraetTeil):
        """der Hausakku ueber Griffe (Rahmen-Schnittstelle basis.treiber)"""

        def _reset(self):
            tg.GeraetTeil._reset(self)
            self.G, self.G_fehler = griffe(self.g)
            self._ziele, self._reihe, self._teile, self._soll_fehler = {}, [], [], None
            self._schutz_grund = None
            self.rollen = getattr(self, 'rollen', None) or {}

        def art(self):
            return ART

        def ablauf_s(self):
            return _zahl((self.g.get('schutz') or {}).get('ablauf_s')) or ABLAUF_S_VORGABE

        def schreib_entities(self):
            return entities(self.G)

        def _merk_entities(self):
            """NOT_RUECKZUG_V1: die Entities mit eigenem Merker, die (nach einer Aenderung der Griffe) keinem Griff mehr gehoeren"""
            M = self._z.get('g_akku') if isinstance(getattr(self, '_z', None), dict) and isinstance(self._z.get('g_akku'), dict) else {}
            return [e for e in M if isinstance(e, str) and e not in entities(self.G)]

        def werte_lesen(self):
            W = {}
            for e in entities(self.G) + self._merk_entities() + [x for x in self.rollen.values() if x]:
                self._frist()
                z = self.ha.zustand(e)
                if isinstance(z, dict):
                    W[e] = z
            return W

        def faehigkeiten(self):
            w = ['frei'] + [x for x, n in (('halten', 'halten'), ('nicht_laden', 'nicht_laden'), ('laden', 'netzladen')) if n in self.G]
            return {'woerter': w, 'zusaetze': list(ZUSAETZE), 'auskunft': list(AUSKUNFT),
                    'nicht_verfuegbar': [n for n in GRIFFE if n not in self.G]}

        def pruefe(self, wort, zusatz):
            if self.G_fehler:
                return 'Griffe fehlerhaft: %s' % '; '.join(self.G_fehler)[:200]
            _z, _r, _t, f = soll_werte(self.G, zusatz, self._werte)
            if not f and WAECHTER_PFLICHT and (_zahl((zusatz or {}).get('ladeleistung_w')) or 0) > 0:   # AKKU_WAECHTER_V1: sichtbar als ABGELEHNT
                ok_w, gw = akku_waechter(os.path.dirname(self.ablage) if getattr(self, 'ablage', None) else None, self.uhr())
                f = None if ok_w else 'Netzladen nur mit dem Waechter in Home Assistant: %s' % gw
            return f

        def schutz(self):
            def regel(name):
                def f(soll, _lage):
                    return schutz_netzladen(self._werte, self.rollen, soll)[name]
                return f
            return dict((n, regel(n)) for n in ('netzladen_gesperrt_bei_wp', 'netzladen_gesperrt_bei_auto', 'netzladen_gesperrt_ohne_ladestand',
                                                 'totmann_je_fenster'))

        def ist_kurz(self):
            return dict((e, _state(self._werte, e)) for e in entities(self.G))

        # --- Merker je Entity: zustand['g_akku'][eid] = {basis, geschrieben, bis, verlangt, wand} ---
        def _M(self, zustand):
            M = zustand.get('g_akku')
            if not isinstance(M, dict):
                M = zustand['g_akku'] = {}
            return M

        def _ablage_lesen(self):
            if not self.ablage:
                return {}
            p = os.path.join(self.ablage, BASIS_DATEI)
            if os.path.islink(p):
                return {}
            d, _g = rahmen.json_lesen(p)
            if not isinstance(d, dict) or d.get('fassung') != BASIS_FASSUNG or not isinstance(d.get('basis'), dict):
                return {}
            gs = d.get('geschrieben') if isinstance(d.get('geschrieben'), dict) else {}   # ABLAGE_GESCHRIEBEN_V1
            return dict((e, (b, gs.get(e))) for e, b in d['basis'].items())

        def _ablage_sync(self, _zz=None):
            if not self.ablage:
                return
            M = self._M(self._z) if isinstance(self._z, dict) else {}
            B = dict((e, m['basis']) for e, m in M.items() if isinstance(m, dict) and 'basis' in m)
            GS = dict((e, [x for x in (m.get('geschrieben'), m.get('verlangt')) if x is not None]) for e, m in M.items()
                      if isinstance(m, dict) and 'basis' in m and (m.get('verlangt') is not None or m.get('geschrieben') is not None))
            p = os.path.join(self.ablage, BASIS_DATEI)
            if B:   # ABLAGE_GESCHRIEBEN_V1 (Zweitpruefer 6): dazu der zuletzt von uns geschriebene/verlangte Wert -- nach Zustandsverlust erkennt das die Hand
                rahmen.atomar(p, dict({'fassung': BASIS_FASSUNG, 'basis': B}, **({'geschrieben': GS} if GS else {})))
            elif os.path.exists(p) and not os.path.islink(p):
                os.remove(p)

        def lesen(self, zustand):
            self._reset()
            self._z = zustand
            t = self._jetzt = self.uhr()
            if tg.te.TEST_SPERRE and self.ablage:   # TEST_SPERRE_V1
                gilt, text = tg.te.test_sperre(self.name, self.ablage, dt.datetime.fromtimestamp(t, dt.timezone.utc))
                if gilt:
                    return {'ok': True, 'wort': None, 'roh': {'test': text}, 'zweiter': None, 'hand': None, 'frist_tot': None, 'stellbar': False,
                            'grund': text, 'hinweise': []}
            if not AKKU:
                return {'ok': False, 'fehler': 'AKKU aus (Schalter) -- stellt nichts'}
            kaputt = 'Griffe: %s' % '; '.join(self.G_fehler or ['keine'])[:200] if (self.G_fehler or not self.G) else None
            try:
                self._werte = self.werte_lesen()
                self._fremd = self.fremd_grund()
            except Exception as e:
                return {'ok': False, 'fehler': 'HA: %s' % rahmen.fehler_text(e, 140)}
            fehlt = [e for e in entities(self.G) if ist_wert(self._werte, e) is None]
            self._motor = tg.te.motor_grund(t, self.motor_ordner)   # MOTOR_STOPP_V1
            if kaputt or fehlt:   # NOT_RUECKZUG_V1 (Zweitpruefer 1): stellt nichts Neues -- aber was von uns lesbar noch steht, geht nach dem Ablauf zurueck
                self._not_ablauf(zustand, t)
                return {'ok': False, 'fehler': kaputt or 'unlesbar: %s' % ', '.join(fehlt)[:200]}
            M = self._M(zustand)
            hin, hand = [], None
            for e in list(M):   # Merker von Entities, die keinem Griff mehr gehoeren: vergessen (der Standort aenderte die Griffe)
                if e not in entities(self.G) or not isinstance(M[e], dict):
                    M.pop(e, None)
                    hin.append('Merker %s vergessen (gehoert keinem Griff mehr)' % e)
            if not M:   # Zustand verloren: die Grundwerte aus der Ablage -- der Wert gilt als unserer, ohne Ablauf (die Nachsorge stellt ihn zurueck)
                for e, (b, gs) in self._ablage_lesen().items():
                    if e in entities(self.G) and not _gleich(ist_wert(self._werte, e), b):
                        if isinstance(gs, list) and gs and not any(_gleich(ist_wert(self._werte, e), x) for x in gs):   # ABLAGE_GESCHRIEBEN_V1: nicht unser Wert -- die Hand gilt
                            hand = hand or 'Hand: %s steht auf %s, zuletzt geschrieben %s' % (e, ist_wert(self._werte, e), gs)
                            continue
                        M[e] = {'basis': b, 'geschrieben': ist_wert(self._werte, e), 'bis': None}
                        hin.append('Grundwert %s=%s aus %s uebernommen' % (e, b, BASIS_DATEI))
            for e, m in list(M.items()):
                ist = ist_wert(self._werte, e)
                v = m.get('verlangt')
                if v is not None and _gleich(ist, v) and not _gleich(m.get('geschrieben'), v):   # eigene Sendung bestaetigt (spaet)
                    self._bestaetigt(m, v, _zahl(m.get('wand')))
                    hin.append('%s: eigene Sendung bestaetigt (spaet)' % e)
                g = m.get('geschrieben')
                if g is not None and not _gleich(ist, g) and not (v is not None and _gleich(ist, v)):
                    if self._fremd:   # FREMD_REIN_V1: waehrend die HA-Regel stellt, keine Hand -- unsere Merker sind hinfaellig
                        M.pop(e, None)
                        hin.append('FREMD: %s steht auf %s -- eigener Merker vergessen' % (e, ist))
                        continue
                    hand = hand or 'Hand: %s steht auf %s, zuletzt geschrieben %s' % (e, ist, g)
                    M.pop(e, None)   # der Wert des Menschen gilt -- der Grundwert entsteht neu beim naechsten eigenen Griff
                    continue
                if g is not None and _gleich(ist, g) and not _gleich(g, m.get('basis')) and not self._fremd:   # HERZSCHLAG_V1
                    bis = _zahl(m.get('bis'))
                    if bis is not None and bis >= t:
                        m['bis'] = t + self.ablauf_s()
                    else:
                        self._abgelaufen.append(e)
            self._ablage_sync()
            self._ok = True
            return {'ok': True, 'wort': (zustand.get('zuletzt') or {}).get('wort'), 'roh': {'ist': self.ist_kurz()}, 'zweiter': None,
                    'hand': hand, 'frist_tot': None, 'stellbar': self._fremd is None, 'grund': self._fremd, 'hinweise': hin}

        def _not_ablauf(self, zustand, t):
            """NOT_RUECKZUG_V1: Griffe kaputt oder eine Entity unlesbar -- eigene, lesbar noch stehende Nicht-Grundwerte, deren Ablauf vorbei ist (oder ohne
            Ablauf), kommen in _abgelaufen; die Nachsorge (Herzschlag) stellt sie auf den Grundwert. Merker bleiben, nichts wird vergessen."""
            if self._fremd:
                return
            M = self._M(zustand)
            for e, m in M.items():
                if not isinstance(m, dict) or 'basis' not in m:
                    continue
                ist, g = ist_wert(self._werte, e), m.get('geschrieben')
                if ist is None or g is None or not _gleich(ist, g) or _gleich(g, m.get('basis')):
                    continue
                bis = _zahl(m.get('bis'))
                if bis is None or bis < t:
                    self._abgelaufen.append(e)
            self._ok = True

        def _bestaetigt(self, m, ziel, wand=None):
            m['geschrieben'] = ziel
            m.pop('verlangt', None)
            m.pop('wand', None)
            if _gleich(ziel, m.get('basis')):
                m['bis'] = None
            else:
                m['bis'] = (self.uhr() if wand is None else min(self.uhr(), wand)) + self.ablauf_s()

        def _normal_ziele(self, zustand):
            M = self._M(zustand)
            return dict((e, m['basis']) for e, m in M.items() if 'basis' in m and not _gleich(ist_wert(self._werte, e), m['basis']))

        def entscheiden(self, soll, zustand):
            grund, teile = None, []
            if soll and soll.get('quelle') == 'Absicht':
                Z, R, teile, f = soll_werte(self.G, soll.get('zusatz') or {}, self._werte)
                if not f and WAECHTER_PFLICHT and (_zahl((soll.get('zusatz') or {}).get('ladeleistung_w')) or 0) > 0:   # AKKU_WAECHTER_V1
                    ok_w, gw = akku_waechter(os.path.dirname(self.ablage) if getattr(self, 'ablage', None) else None, self.uhr())
                    if not ok_w:
                        f = 'Netzladen nur mit dem Waechter in Home Assistant: %s' % gw
                if f:
                    Z, R, teile, grund = {}, [], [], 'nicht stellbar: %s -- Normalzustand' % f
                else:
                    grund = 'Absicht ab %s: %s' % (str(soll.get('ab'))[11:16], ', '.join(teile) or 'frei')
            else:
                Z, R = {}, []
                grund = 'Normalzustand (%s)' % ((soll or {}).get('quelle') or 'ohne Absicht')
            schutz = None
            if self._motor:
                schutz = '%s -- nur der Normalzustand' % self._motor
            elif self._abgelaufen:
                schutz = 'Herzschlag: Ablauf vorbei (Laufluecke) -- zurueck auf den Grundwert'
                if self._zeile is not None and Z:
                    zustand['g_sperr_zeile'] = self._zeile
            elif self._zeile is not None and self._zeile == zustand.get('g_sperr_zeile') and Z:
                schutz = 'die Zeile ab %s hat der Ablauf schon beendet -- kein neuer Wert aus derselben Zeile' % self._zeile
            self._schutz_grund = schutz
            if schutz:
                Z, R, teile, grund = {}, [], [], schutz
            N = self._normal_ziele(zustand)
            ziele = dict(N)
            ziele.update(Z)
            self._ziele, self._reihe, self._teile = ziele, R, teile
            self._E = {'soll': dict(ziele), 'grund': grund, 'stufe': len(teile), 'teile': {'griffe': list(teile)}, 'zustand': {}, 'fehler': False}
            return self._E

        def abweichung(self, soll, ist, zustand):
            E = self.entscheiden(soll, zustand)
            M = self._M(zustand)
            ziel = E['soll']
            zurueck = [e for e in reversed(entities(self.G)) if e in ziel and e not in self._reihe and not _gleich(ist_wert(self._werte, e), ziel[e])]
            neu = [e for e in self._reihe if not _gleich(ist_wert(self._werte, e), ziel[e])]
            self._diff = [(e, ziel[e]) for e in zurueck + neu]
            del M
            return bool(self._diff)

        def _senden(self, eid, ziel, gesendet):
            self._frist()
            self._vor_dienst()   # FREMD_HA_V1: vor JEDEM schreibenden Dienst
            dom, dn, daten = dienst_fuer(eid, ziel)
            a = self.ha.dienst(dom, dn, daten)
            gesendet.append({'dienst': '%s.%s' % (dom, dn), 'daten': dict(daten), 'antwort': str(a or '')[:60]})

        def schreiben(self, soll, ist, zustand):
            gesendet = []
            M = self._M(zustand)
            for eid, ziel in self._diff:
                m = M.setdefault(eid, {})
                if 'basis' not in m:
                    m['basis'] = ist_wert(self._werte, eid)   # der Grundwert: der Wert vor unserer ersten Aenderung
                m['verlangt'], m['wand'] = ziel, self.uhr()
                self._ablage_sync()
                self.speichern()
                self._senden(eid, ziel, gesendet)
            return {'ok': True, 'gesendet': gesendet}

        def zuruecklesen(self, soll, zustand):
            t0 = self.mono()
            M = self._M(zustand)
            offen = list(self._diff)
            while offen:
                self._frist()
                rest = []
                for eid, ziel in offen:
                    z = self.ha.zustand(eid)
                    W1 = {eid: z} if isinstance(z, dict) else {}
                    if _gleich(ist_wert(W1, eid), ziel):
                        m = M.setdefault(eid, {})
                        self._bestaetigt(m, ziel, _zahl(m.get('wand')))
                        if _gleich(ziel, m.get('basis')):
                            M.pop(eid, None)   # zurueck auf dem Grundwert: vergessen
                        if isinstance(z, dict):
                            self._werte[eid] = z
                    else:
                        rest.append((eid, ziel))
                offen = rest
                if offen and self.mono() - t0 >= ZURUECK_WARTE_S:
                    self._ablage_sync()
                    return {'ok': False, 'fehler': '%s nach %.0f s nicht auf dem Soll -- wird wiederholt' % (', '.join(x[0] for x in offen), self.mono() - t0)}
                if offen:
                    self._warte(0.5)
            self._ablage_sync()
            return {'ok': True, 'hinweise': ['bestaetigt nach %.1f s' % (self.mono() - t0)]}

        def _unsere_nicht_normal(self, zustand):
            M = zustand.get('g_akku') if isinstance(zustand.get('g_akku'), dict) else {}
            r = []
            for e in list(reversed(entities(self.G))) + list(reversed(self._merk_entities())):   # NOT_RUECKZUG_V1: auch Merker ohne Griff
                m = M.get(e)
                if not isinstance(m, dict) or 'basis' not in m:
                    continue
                g, b = m.get('geschrieben'), m.get('basis')
                ist = ist_wert(self._werte, e) if self._werte else None
                if g is not None and _gleich(ist, g) and not _gleich(g, b):
                    r.append((e, b, None))
            return r

        def _normal_stellen(self, zustand, liste, grund):
            gesendet = []
            self._z = zustand   # die Ablage folgt diesem Zustand (Nachsorge: GeraetTeil.nachsorge ruft danach _ablage_sync)
            M = self._M(zustand)
            for eid, ziel, _k in liste:
                m = M.setdefault(eid, {})
                m['verlangt'], m['wand'] = ziel, self.uhr()
                self._senden(eid, ziel, gesendet)
            self._diff = [(e, z_) for e, z_, _k in liste]
            r = self.zuruecklesen(None, zustand) if gesendet else {'ok': True}
            return r.get('ok'), gesendet

        def beenden(self, zustand):
            try:
                self._reset()
                self._z = zustand
                self._werte = self.werte_lesen()
                L = self._unsere_nicht_normal(zustand)
                if not L:
                    return {'ok': True, 'gesendet': [], 'text': 'nichts von uns gestellt'}
                gesendet = []
                M = self._M(zustand)
                for eid, ziel, _k in L:
                    M[eid]['verlangt'], M[eid]['wand'] = ziel, self.uhr()
                    self._senden(eid, ziel, gesendet)
                    try:   # BEENDEN_BESTAETIGT_V1: der Merker faellt erst, wenn sie auf dem Grundwert steht -- sonst gaelte nach dem Neustart unser Wert als Grundwert
                        z = self.ha.zustand(eid)
                    except Exception:   # noqa: BLE001 -- nicht lesbar: der Merker bleibt
                        continue
                    if isinstance(z, dict):
                        self._werte[eid] = z
                        if _gleich(ist_wert(self._werte, eid), ziel):
                            M.pop(eid, None)
                self._ablage_sync()
                return {'ok': True, 'gesendet': gesendet}
            except Exception as e:
                return {'ok': False, 'fehler': 'Beenden: %s' % rahmen.fehler_text(e, 100), 'gesendet': []}

        def ablauf(self, zustand):
            M = zustand.get('g_akku') if isinstance(zustand.get('g_akku'), dict) else {}
            B = [_zahl(m.get('bis')) for m in M.values() if isinstance(m, dict) and not _gleich(m.get('geschrieben'), m.get('basis'))]
            B = [b for b in B if b is not None]
            return min(B) if B else None

        def stellt_hier(self, zustand):
            return dict((e, ist_wert(self._werte, e)) for e, _b, _k in self._unsere_nicht_normal(zustand))

        def basis_kanal(self, zustand):
            M = zustand.get('g_akku') if isinstance(zustand.get('g_akku'), dict) else {}
            return dict((e, m['basis']) for e, m in M.items() if isinstance(m, dict) and 'basis' in m)

    return AkkuTeil


_KLASSE = []


def AkkuTeil(*a, **k):
    if not _KLASSE:
        _KLASSE.append(_teil_klasse())
    return _KLASSE[0](*a, **k)


def ist_teil(dev):
    return bool(_KLASSE) and isinstance(dev, _KLASSE[0])


def rollen_holen(anlage_mod=None):
    """-> {soc, wp, auto: entity|None} -- eine Rolle ohne Zuordnung ist None. Wirft nie."""
    out = {}
    try:
        if anlage_mod is None:
            from basis import anlage as anlage_mod
    except Exception:
        anlage_mod = None
    for k, r in ROLLEN:
        try:
            out[k] = anlage_mod.ent(r) if anlage_mod is not None else None
        except Exception:
            out[k] = None
    return out


def lauf(g, ha, scharf=False, ordner=None, absicht=None, t=None, anlage_mod=None, teil=None, rueckzug=False):
    """AKKU_HA_V1: ein Lauf fuer das Akku-Geraet (statt treiber_geraet.geraet_lauf): Rahmen-Lauf + Nachsorge + Kanal. Wirft nie."""
    from basis import treiber_geraet as tg
    ordner = ordner or rahmen.ordner_std()
    t = t or rahmen.jetzt()
    ap = absicht or rahmen.absicht_std()
    name = g.get('stellweg') or 'ding_%s' % g.get('id')
    d = os.path.join(ordner, rahmen._sauber_name(name))
    if teil is not None and ist_teil(teil):
        dev = teil
    elif teil is not None:   # ein Teil anderer Art (der Standort wechselte die Art): dieselbe Uhr, dasselbe Budget
        dev = AkkuTeil(ha, g, name, uhr=teil.uhr, schlaf=teil.schlaf, mono=teil.mono, motor_ordner=teil.motor_ordner, max_s=teil.max_s)
    else:
        dev = AkkuTeil(ha, g, name)
    dev.g0 = g
    dev.ablage = d
    dev.rollen = rollen_holen(anlage_mod)
    try:
        sw = tg.stellweg_des_geraets(name, g, anlage_mod)
    except Exception as e:
        erg = {'fassung': FASSUNG, 'stellweg': name, 'treiber': tg.STELLER, 'stand': rahmen.iso(t), 'betrieb': 'schatten', 'meldungen': [],
               'status': 'FEHLER: Standort: %s -- stellt nichts' % rahmen.fehler_text(e, 120), 'soll': None, 'ist': None, 'geschrieben': False,
               'wuerde_schreiben': False, 'art': ART}
        os.makedirs(d, exist_ok=True)
        rahmen._kanal(d, erg)
        return erg
    dev._normal_wort = sw['normal']['wort']
    hm = _zahl((g.get('schutz') or {}).get('hand_min'))
    sw['hand_pause_s'] = hm * 60.0 if hm is not None and hm >= 0 else HAND_PAUSE_S_VORGABE   # Hand am Akku: Vorgabe 15 min (nie 0)
    motor_aus = tg.motor_scharf_grund(name, False)
    dev.motor_sofort = tg.motor_sofort(name, False)
    if motor_aus:
        sw['nicht_scharf'] = 'Motor: %s' % motor_aus
    a, _ga = rahmen.absicht_lesen(ap, t)
    zl = rahmen.soll_aus_absicht(a, name, t)[0] if a is not None else None
    dev._zeile = zl.get('ab') if zl else None
    dev.umfeld = {}
    dev.uebernahme = tg._darf_vorab(name, scharf, sw, d, anlage_mod, sw)
    erg = rahmen.lauf(name, dev, scharf, sw, dev.schutz(), ordner, ap, t, None, anlage_mod)
    try:
        erg = dev.nachsorge(name, erg, d, ordner, rueckzug)
    except Exception as e:
        erg['status'] = 'FEHLER: Nachsorge: %s (Lauf: %s)' % (rahmen.fehler_text(e, 100), str(erg.get('status'))[:100])
    return kanal_fertig(dev, d, erg)


def kanal_fertig(dev, d, erg):
    """Kanal-Felder wie GERAET_V1 par. 4 (grund, stufe, soll, ist, ablauf, stellt_hier) und basis {entity: Grundwert} (AKKU_SCHUTZ_V1). Wirft nie."""
    try:
        z, _g = rahmen.json_lesen(os.path.join(d, 'zustand.json'))
        z = z if isinstance(z, dict) else {}
        if erg.get('geschrieben') and dev._werte:
            for e_ in dev.schreib_entities():
                try:
                    zz_ = dev.ha.zustand(e_)
                    if isinstance(zz_, dict):
                        dev._werte[e_] = zz_
                except Exception:
                    pass
        E = dev._E
        erg['art'] = ART
        sg_ = getattr(dev, '_schutz_grund', None)
        if sg_ and str(erg.get('status')).startswith('OK'):   # der Rahmen nennt das Wort der Zeile -- gestellt wurde der Grundwert
            erg['status'] = 'OK: Normalzustand -- %s (%s)' % (sg_[:160], 'Grundwert gestellt' if erg.get('geschrieben') else 'steht schon')
        erg['fassung_akku'] = FASSUNG
        erg['absicht_soll'] = erg.get('soll') if isinstance(erg.get('soll'), dict) and 'wort' in (erg.get('soll') or {}) else erg.get('absicht_soll')
        erg['grund'] = (E or {}).get('grund') if E else (erg.get('status') if not str(erg.get('status')).startswith('OK') else None)
        erg['stufe'] = (E or {}).get('stufe')
        erg['soll'] = (E or {}).get('soll')
        erg['teile'] = (E or {}).get('teile')
        erg['wuerde'] = bool(erg.get('wuerde_schreiben'))
        erg['ist'] = dev.ist_kurz() if dev._werte else None
        x = None if dev._fremd else dev.ablauf(z)
        erg['ablauf'] = None if x is None else rahmen.iso(dt.datetime.fromtimestamp(x, dt.timezone.utc).astimezone())
        erg['stellt_hier'] = dev.stellt_hier(z) if (dev._werte and not dev._fremd) else {}
        erg['basis'] = dev.basis_kanal(z) if not dev._fremd else {}
        erg['kann'] = [n for n in GRIFFE if n in dev.G]
        erg['probe'] = None
        erg['einmal'] = None
    except Exception as e:
        erg.setdefault('meldungen', []).append('Kanal-Felder: %s' % rahmen.fehler_text(e, 100))
    rahmen._kanal(d, erg)
    return erg


# ---------------- Selbsttest ----------------
class _Ha(object):
    """HA-Attrappe: number (min/max/step/unit), select (options), switch; klebt = Entity folgt nicht"""

    def __init__(self, t):
        self.t, self.z, self.log, self.klebt, self.weg = float(t), {}, [], set(), False

    def uhr(self):
        return self.t

    def schlaf(self, s):
        self.t += s

    def setze(self, eid, state, **attr):
        self.z[eid] = {'state': str(state), 'attributes': dict(attr)}

    def zustand(self, eid):
        if self.weg:
            raise ConnectionRefusedError(111, 'Connection refused')
        z = self.z.get(eid)
        if z is None:
            return None
        iso_ = dt.datetime.fromtimestamp(self.t, dt.timezone.utc).isoformat()
        return {'entity_id': eid, 'state': z['state'], 'attributes': json.loads(json.dumps(z['attributes'])), 'last_changed': iso_, 'last_updated': iso_}

    def dienst(self, domain, dienst, daten):
        if self.weg:
            raise ConnectionRefusedError(111, 'Connection refused')
        eid = daten.get('entity_id')
        self.log.append((domain, dienst, json.dumps(daten, sort_keys=True)))
        if eid not in self.z or eid.split('.', 1)[0] != domain:
            raise IOError('HTTP 400: %s' % eid)
        if dienst == 'set_value':
            neu = str(float(daten['value']))
        elif dienst == 'select_option':
            if daten['option'] not in (self.z[eid]['attributes'].get('options') or []):
                raise IOError('HTTP 400: Option %s' % daten['option'])
            neu = daten['option']
        elif dienst in ('turn_on', 'turn_off'):
            neu = 'on' if dienst == 'turn_on' else 'off'
        else:
            raise IOError('HTTP 400: Dienst %s' % dienst)
        if eid not in self.klebt:
            self.z[eid]['state'] = neu
        return '[]'


class _Anlage(object):
    def __init__(self, steller='ha_profil', rollen=None):
        self.st = steller
        self.R = rollen if rollen is not None else {'akku.soc': 'sensor.t_soc', 'wp.sg4': 'switch.t_sg4', 'auto.laedt': 'binary_sensor.t_auto'}

    def stellweg(self, name):
        return {'name': name, 'platz': 'hausakku', 'steller': self.st, 'normal': {'wort': 'frei', 'zusatz': {}, 'text': 'frei'},
                'schutz': [{'name': n, 'text': n} for n in ('netzladen_gesperrt_bei_wp', 'netzladen_gesperrt_bei_auto', 'netzladen_gesperrt_ohne_ladestand',
                                                            'totmann_je_fenster')]}

    def nicht_scharf(self):
        return {}

    def ent(self, r):
        if r not in self.R:
            raise KeyError(r)
        return self.R[r]


def _geraet_victron():
    return {'fassung': 'GERAET_V1', 'id': 'akku', 'stellweg': 'hausakku', 'name': 'Hausakku',
            'schalten': {'art': 'akku', 'griffe': {
                'halten': [{'entity': 'number.t_min_soc', 'wert': 100}],
                'nicht_laden': [{'entity': 'switch.t_kein_laden', 'wert': 'on'}],
                'laden_grenze': [{'entity': 'number.t_ladestrom', 'wert': '$w', 'einheit': 'A', 'spannung_v': 50}],
                'netzladen': [{'entity': 'number.t_netz_soll', 'wert': '$w'}, {'entity': 'select.t_modus', 'wert': 'extern'}]}},
            'schutz': {'ablauf_s': 900}}


def _geraet_fronius():
    return {'fassung': 'GERAET_V1', 'id': 'akku', 'stellweg': 'hausakku', 'name': 'Hausakku',
            'schalten': {'art': 'akku', 'griffe': {
                'halten': [{'entity': 'number.t_entlade_pct', 'wert': 0}, {'entity': 'switch.t_entlade_begrenzen', 'wert': 'on'}],
                'entladen_grenze': [{'entity': 'number.t_entlade_pct', 'wert': '$w', 'nenn_w': 10000}, {'entity': 'switch.t_entlade_begrenzen', 'wert': 'on'}]}},
            'schutz': {'ablauf_s': 900}}


def _welt(t):
    h = _Ha(t)
    h.setze('number.t_min_soc', 10, min=5, max=100, step=1, unit_of_measurement='%')
    h.setze('switch.t_kein_laden', 'off')
    h.setze('number.t_ladestrom', 100, min=0, max=200, step=1, unit_of_measurement='A')
    h.setze('number.t_netz_soll', 30, min=-15000, max=15000, step=10, unit_of_measurement='W')
    h.setze('select.t_modus', 'optimiert', options=['optimiert', 'extern'])
    h.setze('number.t_entlade_pct', 100, min=-100, max=100, step=1, unit_of_measurement='%')
    h.setze('switch.t_entlade_begrenzen', 'off')
    h.setze('sensor.t_soc', 55, unit_of_measurement='%')
    h.setze('switch.t_sg4', 'off')
    h.setze('binary_sensor.t_auto', 'off')
    return h


def _absicht(pfad, t, zusatz, wort=None, status='OK'):
    ab = dt.datetime.fromtimestamp(t - (t % 900), dt.timezone.utc).astimezone()
    z = {'ab': rahmen.iso(ab), 'bis': rahmen.iso(ab + dt.timedelta(minutes=15)), 'wort': wort or rahmen.wort_regel_hausakku(zusatz), 'zusatz': zusatz,
         'grund': {'laden': 'test', 'entladen': 'test'}}
    a = {'fassung': rahmen.ABSICHT_FASSUNG, 'verteiler': 'TEST', 'stand': rahmen.iso(dt.datetime.fromtimestamp(t, dt.timezone.utc).astimezone()),
         'status': 'OK', 'plan_status': 'OK', 'stellwege': {'hausakku': {'platz': 'hausakku', 'status': status, 'zeilen': [z],
                                                                           'zusatz': {'auto_budget_kwh': 1.0}}}}
    rahmen.atomar(pfad, a)


def selbsttest(mut=None):
    from basis import treiber_geraet as tg
    ok, fehl = [0], []

    def chk(text, b):
        if b:
            ok[0] += 1
        else:
            fehl.append(text)
        print('  %s %s' % ('ok  ' if b else 'FEHL', text))
    # --- rein ---
    G, F = griffe(_geraet_victron())
    chk('Griffe Victron gueltig (%s)' % F, not F and sorted(G) == ['halten', 'laden_grenze', 'netzladen', 'nicht_laden'])
    chk('kann() in Griff-Reihenfolge', kann(_geraet_victron()) == ['halten', 'nicht_laden', 'laden_grenze', 'netzladen'])
    gb = _geraet_victron()
    gb['schalten']['griffe']['halten'] = [{'entity': 'number.t_min_soc', 'wert': '$w'}]
    gb['schalten']['griffe']['xyz'] = [{'entity': 'number.t', 'wert': 1}]
    gb['schalten']['griffe']['nicht_laden'] = [{'entity': 'switch.t_kein_laden', 'wert': 1}]
    G2, F2 = griffe(gb)
    chk('Griffe: $w an halten, unbekannter Griff, Schalter ohne on/off -> drei Fehler (%d)' % len(F2), len(F2) == 3 and 'halten' not in G2 and 'nicht_laden' not in G2)
    gn = _geraet_victron()
    gn['schalten']['griffe']['netzladen'] = [{'entity': 'select.t_modus', 'wert': 'extern'}]
    chk('Griff netzladen ohne $w -> Fehler, Griff weg', 'netzladen' not in griffe(gn)[0] and any('netzladen' in x for x in griffe(gn)[1]))
    gu = _geraet_victron()
    gu['schalten']['griffe']['laden_grenze'] = [{'entity': 'number.t_ladestrom', 'wert': '$w', 'einheit': 'A'}]
    chk('Einheit A ohne spannung_v -> Fehler', 'laden_grenze' not in griffe(gu)[0])
    W = _welt(1e9)
    Wz = dict((e, W.zustand(e)) for e in W.z)
    T, Ft = teile_der_zeile({'entladen_max_w': 0, 'laden_max_w': 2500})
    chk('teile_der_zeile: 0 -> halten, 2500 -> laden_grenze', T == [('halten', None), ('laden_grenze', 2500.0)] and not Ft)
    chk('teile_der_zeile: negativ -> Fehler', bool(teile_der_zeile({'laden_max_w': -1})[1]))
    Z, R, te_, f = soll_werte(G, {'laden_max_w': 2575}, Wz)
    chk('A: 2575 W / 50 V = 51,5 A -> abgerundet 51 (%s)' % Z, f is None and Z == {'number.t_ladestrom': 51.0})
    Z, R, te_, f = soll_werte(G, {'ladeleistung_w': 3333}, Wz)
    chk('netzladen: W auf step 10 abgerundet (3330), dann Modus; Reihe Leistung vor Modus (%s %s)' % (Z, R),
        f is None and Z == {'number.t_netz_soll': 3330.0, 'select.t_modus': 'extern'} and R == ['number.t_netz_soll', 'select.t_modus'])
    Z, R, te_, f = soll_werte(G, {'ladeleistung_w': 20000}, Wz)
    chk('ueber dem Maximum -> abgelehnt, nie gekappt (%s)' % f, f is not None and 'Maximum' in f and not Z)
    Z, R, te_, f = soll_werte(G, {'entladen_max_w': 3000}, Wz)
    chk('entladen_grenze fehlt -> abgelehnt mit Namen (%s)' % f, f is not None and 'entladen_grenze' in f)
    Gf = griffe(_geraet_fronius())[0]
    Z, R, te_, f = soll_werte(Gf, {'entladen_max_w': 2345}, Wz)
    chk('%% Nenn: 2345 W von 10000 W = 23 %% (%s)' % Z, f is None and Z == {'number.t_entlade_pct': 23.0, 'switch.t_entlade_begrenzen': 'on'})
    Z, R, te_, f = soll_werte(Gf, {'entladen_max_w': 0}, Wz)
    chk('Fronius halten: 0 %% + Begrenzung an', f is None and Z == {'number.t_entlade_pct': 0.0, 'switch.t_entlade_begrenzen': 'on'})
    Gk = {'halten': [{'entity': 'number.t_entlade_pct', 'wert': 0}], 'nicht_laden': [{'entity': 'number.t_entlade_pct', 'wert': 5}]}
    chk('zwei Griffe, eine Entity, zwei Ziele -> abgelehnt', soll_werte(Gk, {'entladen_max_w': 0, 'laden_max_w': 0}, Wz)[3] is not None)
    Wk = dict(Wz)
    Wk['number.t_netz_soll'] = dict(Wk['number.t_netz_soll'], attributes={'min': 0, 'max': 15, 'step': 0.1, 'unit_of_measurement': 'kW'})
    chk('kW-Entity: 3333 W -> 3,3 kW', soll_werte(G, {'ladeleistung_w': 3333}, Wk)[0].get('number.t_netz_soll') == 3.3)
    Wx = dict(Wz)
    Wx['number.t_ladestrom'] = dict(Wx['number.t_ladestrom'], attributes={'min': 0, 'max': 200, 'unit_of_measurement': 'W'})
    chk('Einheit der Setzung (A) gegen Entity (W) -> abgelehnt', 'Einheit' in str(soll_werte(G, {'laden_max_w': 1000}, Wx)[3]))
    S = schutz_netzladen(Wz, {'soc': 'sensor.t_soc', 'wp': 'switch.t_sg4', 'auto': 'binary_sensor.t_auto'}, {'zusatz': {'ladeleistung_w': 3000}})
    chk('Schutz: WP aus, Auto aus, SoC lesbar -> keiner greift', not any(v[0] for v in S.values()))
    Ws = dict(Wz)
    Ws['switch.t_sg4'] = dict(Ws['switch.t_sg4'], state='on')
    Ws['binary_sensor.t_auto'] = dict(Ws['binary_sensor.t_auto'], state='unavailable')
    Ws['sensor.t_soc'] = dict(Ws['sensor.t_soc'], state='unknown')
    S = schutz_netzladen(Ws, {'soc': 'sensor.t_soc', 'wp': 'switch.t_sg4', 'auto': 'binary_sensor.t_auto'}, {'zusatz': {'ladeleistung_w': 3000}})
    chk('Schutz: WP an, Auto unlesbar, SoC unlesbar -> alle drei greifen', S['netzladen_gesperrt_bei_wp'][0] and S['netzladen_gesperrt_bei_auto'][0]
        and S['netzladen_gesperrt_ohne_ladestand'][0])
    chk('Schutz: ohne Netzladen greift nichts', not any(v[0] for v in schutz_netzladen(Ws, {'soc': 'sensor.t_soc'}, {'zusatz': {'entladen_max_w': 0}}).values()))
    # --- Lauf (Rahmen + Nachsorge + Kanal) ---
    tmp = tempfile.mkdtemp(prefix='akku_ha_')
    mo = os.path.join(tmp, 'motor')
    os.makedirs(os.path.join(mo, 'lauf'))
    os.environ[rahmen.MOTOR_ORDNER_ENV] = mo
    tr = os.path.join(tmp, 'treiber')
    ap = os.path.join(tmp, 'absicht.json')

    def motor_lebt(h):
        rahmen.atomar(os.path.join(mo, 'lauf', 'zustand.json'), {'laeuft': True, 'um': rahmen.iso(dt.datetime.fromtimestamp(h.t, dt.timezone.utc).astimezone())})
    t0 = 1798714800.0 + 60   # eine Viertelstunde + 1 min
    h = _welt(t0)
    motor_lebt(h)
    an = _Anlage()
    g = _geraet_victron()
    os.makedirs(os.path.join(tr, 'hausakku'))
    open(os.path.join(tr, 'hausakku', rahmen.MARKER), 'w').close()
    tg_alt = (tg.motor_scharf_grund, tg.motor_sofort)
    tg.motor_scharf_grund = lambda n, wp=False: None
    tg.motor_sofort = lambda n, wp=False: False

    def lauf_(scharf=True, teil=None, rueckzug=False):
        dev = teil or AkkuTeil(h, g, 'hausakku', uhr=h.uhr, schlaf=h.schlaf, mono=h.uhr, motor_ordner=mo)
        return lauf(g, h, scharf, tr, ap, dt.datetime.fromtimestamp(h.t, dt.timezone.utc).astimezone(), an, teil=dev, rueckzug=rueckzug), dev
    try:
        _absicht(ap, h.t, {'entladen_max_w': 0})
        e, dev = lauf_()
        chk('halten: min_soc 10 -> 100 geschrieben (%s)' % e['status'], str(e['status']).startswith('OK') and h.z['number.t_min_soc']['state'] == '100.0')
        chk('Kanal: art akku, stellt_hier und basis je Entity (%s %s)' % (e.get('stellt_hier'), e.get('basis')),
            e.get('art') == 'akku' and e.get('stellt_hier') == {'number.t_min_soc': 100.0} and e.get('basis') == {'number.t_min_soc': 10.0})
        chk('Kanal: ablauf = jetzt + 900 s', e.get('ablauf') is not None and abs(rahmen.parse_iso(e['ablauf']).timestamp() - (h.t + 900)) < 2)
        chk('Ablage akku_basis.json traegt den Grundwert', json.load(open(os.path.join(tr, 'hausakku', BASIS_DATEI)))['basis'] == {'number.t_min_soc': 10.0})
        n_log = len(h.log)
        e, dev = lauf_()
        chk('zweiter Lauf: steht schon, nichts gesendet', str(e['status']).startswith('OK: steht') and len(h.log) == n_log)
        _absicht(ap, h.t, {})
        e, dev = lauf_()
        chk('frei: zurueck auf den Grundwert 10, Merker vergessen (%s)' % e['status'], h.z['number.t_min_soc']['state'] == '10.0' and e.get('stellt_hier') == {}
            and e.get('basis') == {} and not os.path.exists(os.path.join(tr, 'hausakku', BASIS_DATEI)))
        _absicht(ap, h.t, {'ladeleistung_w': 3000})
        n_log = len(h.log)
        e, dev = lauf_()
        chk('AKKU_WAECHTER_V1: netzladen ohne waechter.json -> ABGELEHNT, nichts gesendet (%s)' % e['status'],
            str(e['status']).startswith('ABGELEHNT') and 'Waechter' in str(e['status']) and len(h.log) == n_log)
        wj = os.path.join(tr, 'waechter.json')

        def waechter(alt_s=0, akku=WAECHTER_AKKU):
            rahmen.atomar(wj, dict({'fassung': 'WAERME_WAECHTER_V1', 'stand': rahmen.iso(dt.datetime.fromtimestamp(h.t - alt_s, dt.timezone.utc).astimezone())},
                                   **({'akku': akku} if akku else {})))
        waechter(akku=None)
        chk('AKKU_WAECHTER_V1: waechter.json ohne akku -> kein Netzladen', not akku_waechter(tr, h.t)[0] and 'schuetzt den Akku nicht' in akku_waechter(tr, h.t)[1])
        waechter(alt_s=300)
        chk('AKKU_WAECHTER_V1: waechter.json 300 s alt -> kein Netzladen', not akku_waechter(tr, h.t)[0])
        waechter()
        chk('AKKU_WAECHTER_V1: frisch mit akku -> Netzladen erlaubt', akku_waechter(tr, h.t) == (True, None))
        e, dev = lauf_()
        chk('netzladen: Leistung vor Modus gesendet (%s)' % [x[1] for x in h.log[-2:]], [x[2] for x in h.log[-2:]] == [
            json.dumps({'entity_id': 'number.t_netz_soll', 'value': 3000.0}, sort_keys=True), json.dumps({'entity_id': 'select.t_modus', 'option': 'extern'}, sort_keys=True)])
        _absicht(ap, h.t, {})
        e, dev = lauf_()
        chk('zurueck: erst Modus, dann Leistung (umgekehrt) (%s)' % [x[2][:40] for x in h.log[-2:]],
            'select.t_modus' in h.log[-2][2] and 'number.t_netz_soll' in h.log[-1][2] and h.z['select.t_modus']['state'] == 'optimiert'
            and h.z['number.t_netz_soll']['state'] == '30.0')
        # NOT_RUECKZUG_V1 (Zweitpruefer 1): eine Entity wird unlesbar, waehrend Netzladen steht
        waechter()
        _absicht(ap, h.t, {'ladeleistung_w': 3000})
        e, dev = lauf_()
        chk('NOT_RUECKZUG_V1 Vorlage: netzladen steht (%s)' % e['status'], h.z['number.t_netz_soll']['state'] == '3000.0' and h.z['select.t_modus']['state'] == 'extern')
        h.setze('select.t_modus', 'unavailable', options=['optimiert', 'extern'])
        e, dev = lauf_()
        chk('NOT_RUECKZUG_V1: unlesbar vor dem Ablauf -> FEHLER, Leistung steht noch (%s)' % e['status'], str(e['status']).startswith('FEHLER')
            and h.z['number.t_netz_soll']['state'] == '3000.0')
        h.schlaf(901)
        motor_lebt(h)
        waechter()
        e, dev = lauf_()
        chk('NOT_RUECKZUG_V1: nach dem Ablauf geht die lesbare Leistung auf den Grundwert 30 (%s)' % e['status'], h.z['number.t_netz_soll']['state'] == '30.0')
        h.setze('select.t_modus', 'extern', options=['optimiert', 'extern'])
        _absicht(ap, h.t, {})
        e, dev = lauf_()
        chk('NOT_RUECKZUG_V1: wieder lesbar -> der Modus geht auf seinen Grundwert (%s)' % e['status'], h.z['select.t_modus']['state'] == 'optimiert'
            and h.z['number.t_netz_soll']['state'] == '30.0' and e.get('stellt_hier') == {})
        h.setze('switch.t_sg4', 'on')
        _absicht(ap, h.t, {'ladeleistung_w': 3000})
        e, dev = lauf_()
        chk('Schutz WP: kein Netzladen, Normalzustand (%s)' % e['status'], h.z['select.t_modus']['state'] == 'optimiert' and 'netzladen_gesperrt_bei_wp' in ' '.join(e['meldungen']))
        h.setze('switch.t_sg4', 'off')
        _absicht(ap, h.t, {'entladen_max_w': 3000})
        e, dev = lauf_()
        chk('Faehigkeit fehlt (entladen_grenze) -> ABGELEHNT, nichts geschrieben (%s)' % e['status'], str(e['status']).startswith('ABGELEHNT') and not e['geschrieben'])
        # Hand
        _absicht(ap, h.t, {'entladen_max_w': 0})
        e, dev = lauf_()
        h.setze('number.t_min_soc', 50, min=5, max=100, step=1, unit_of_measurement='%')
        n_log = len(h.log)
        e, dev = lauf_()
        chk('Hand: 50 statt 100 -> PAUSE, nichts gesendet, Merker weg (%s)' % e['status'], str(e['status']).startswith('PAUSE') and len(h.log) == n_log
            and e.get('stellt_hier') == {} and e.get('basis') == {})
        h.schlaf(901)
        motor_lebt(h)
        _absicht(ap, h.t, {'entladen_max_w': 0})
        e, dev = lauf_()
        chk('nach der Handpause: halten stellt wieder, Grundwert = Wert des Menschen (50) (%s)' % e.get('basis'), h.z['number.t_min_soc']['state'] == '100.0'
            and e.get('basis') == {'number.t_min_soc': 50.0})
        # Herzschlag: Laufluecke
        h.schlaf(1000)
        motor_lebt(h)
        _absicht(ap, h.t, {'entladen_max_w': 0})
        e, dev = lauf_()
        chk('Laufluecke 1000 s > Ablauf 900 s: zurueck auf 50, Zeile gesperrt (%s)' % e['status'], h.z['number.t_min_soc']['state'] == '50.0')
        e, dev = lauf_()
        chk('dieselbe Zeile stellt nicht wieder (%s)' % e.get('grund'), h.z['number.t_min_soc']['state'] == '50.0' and 'Ablauf' in str(e.get('grund')))
        # Motor-Stopp
        h.schlaf(900)
        motor_lebt(h)
        _absicht(ap, h.t, {'entladen_max_w': 0})
        e, dev = lauf_()
        chk('neue Zeile: halten', h.z['number.t_min_soc']['state'] == '100.0')
        rahmen.atomar(os.path.join(mo, 'lauf', 'zustand.json'), {'laeuft': False, 'um': rahmen.iso(dt.datetime.fromtimestamp(h.t, dt.timezone.utc).astimezone())})
        e, dev = lauf_()
        chk('Motor steht: zurueck auf den Grundwert, Status sagt es (%s)' % e['status'], h.z['number.t_min_soc']['state'] == '50.0'
            and str(e['status']).startswith('OK: Normalzustand -- Motor'))
        motor_lebt(h)
        # Rueckzug: Marker weg
        h.schlaf(900)
        motor_lebt(h)
        _absicht(ap, h.t, {'entladen_max_w': 0})
        e, dev = lauf_()
        os.remove(os.path.join(tr, 'hausakku', rahmen.MARKER))
        e, dev = lauf_()
        chk('Marker weg: Rueckzug wartet (Karenz), Wert steht noch (%s)' % e['status'], h.z['number.t_min_soc']['state'] == '100.0' and 'RUECKZUG wartet' in str(e['status']))
        h.schlaf(301)
        motor_lebt(h)
        e, dev = lauf_()
        chk('nach der Karenz: Rueckzug auf den Grundwert (%s)' % e['status'], h.z['number.t_min_soc']['state'] == '50.0' and str(e['status']).startswith('RUECKZUG'))
        open(os.path.join(tr, 'hausakku', rahmen.MARKER), 'w').close()
        # Schatten ohne --scharf
        h.schlaf(900)
        motor_lebt(h)
        _absicht(ap, h.t, {'entladen_max_w': 0})
        n_log = len(h.log)
        e, dev = lauf_(scharf=False)
        chk('ohne --scharf: Schatten, nichts gesendet (%s)' % e['status'], str(e['status']).startswith('SCHATTEN') and len(h.log) == n_log)
        # Steller fremd
        an.st = 'eigen'
        e, dev = lauf_()
        chk('Steller eigen: FREMD, nichts gesendet', str(e['status']).startswith('FREMD') and len(h.log) == n_log)
        an.st = 'ha_profil'
        # Zustand verloren: Ablage
        e, dev = lauf_()
        chk('halten (fuer Zustandsverlust)', h.z['number.t_min_soc']['state'] == '100.0')
        os.remove(os.path.join(tr, 'hausakku', 'zustand.json'))
        _absicht(ap, h.t, {})
        e, dev = lauf_()
        chk('Zustand verloren: Grundwert aus der Ablage, frei stellt 50 zurueck (%s)' % e['status'], h.z['number.t_min_soc']['state'] == '50.0')
        _absicht(ap, h.t, {'entladen_max_w': 0})
        e, dev = lauf_()
        chk('ABLAGE_GESCHRIEBEN_V1: die Ablage traegt den geschriebenen Wert (%s)' % json.load(open(os.path.join(tr, 'hausakku', BASIS_DATEI))).get('geschrieben'),
            json.load(open(os.path.join(tr, 'hausakku', BASIS_DATEI))).get('geschrieben') == {'number.t_min_soc': [100.0]})
        os.remove(os.path.join(tr, 'hausakku', 'zustand.json'))
        h.setze('number.t_min_soc', 70, min=5, max=100, step=1, unit_of_measurement='%')
        n_log = len(h.log)
        _absicht(ap, h.t, {})
        e, dev = lauf_()
        chk('ABLAGE_GESCHRIEBEN_V1: Zustand verloren, ein Mensch stellte 70 -> PAUSE, 70 bleibt (%s)' % e['status'], float(h.z['number.t_min_soc']['state']) == 70.0
            and len(h.log) == n_log and str(e['status']).startswith('PAUSE'))
        h.setze('number.t_min_soc', 50, min=5, max=100, step=1, unit_of_measurement='%')
        h.schlaf(901)
        motor_lebt(h)
        # unlesbar
        h.setze('switch.t_kein_laden', 'unavailable')
        e, dev = lauf_()
        chk('eine Griff-Entity unlesbar -> FEHLER, nichts gesendet', str(e['status']).startswith('FEHLER') and 'unlesbar' in str(e['status']))
        h.setze('switch.t_kein_laden', 'off')
        # Beenden
        _absicht(ap, h.t, {'laden_max_w': 0})
        e, dev = lauf_()
        chk('nicht_laden: Schalter an', h.z['switch.t_kein_laden']['state'] == 'on')
        zs = json.load(open(os.path.join(tr, 'hausakku', 'zustand.json')))
        r = dev.beenden(zs)
        rahmen.atomar(os.path.join(tr, 'hausakku', 'zustand.json'), zs)   # wie rahmen.beenden: der Zustand nach dem Beenden
        chk('Beenden: Schalter zurueck auf off', r.get('ok') and h.z['switch.t_kein_laden']['state'] == 'off')
        # BEENDEN_BESTAETIGT_V1: meldet das Geraet den Grundwert noch nicht, bleibt er gemerkt -- der naechste Start stellt ihn her
        _absicht(ap, h.t, {'laden_max_w': 0})
        e, dev = lauf_()
        zs = json.load(open(os.path.join(tr, 'hausakku', 'zustand.json')))
        h.klebt.add('switch.t_kein_laden')
        r = dev.beenden(zs)
        rahmen.atomar(os.path.join(tr, 'hausakku', 'zustand.json'), zs)
        h.klebt.clear()
        chk('BEENDEN_BESTAETIGT_V1: noch nicht zurueck -> der Grundwert bleibt gemerkt (%s)' % zs.get('g_akku'), ((zs.get('g_akku') or {}).get('switch.t_kein_laden') or {}).get('basis') == 'off')
        e, dev = lauf_()
        chk('BEENDEN_BESTAETIGT_V1: nach dem Neustart ist der Grundwert noch der alte (%s)' % e.get('basis'), (e.get('basis') or {}).get('switch.t_kein_laden') == 'off')
        zs = json.load(open(os.path.join(tr, 'hausakku', 'zustand.json')))
        dev.beenden(zs)
        rahmen.atomar(os.path.join(tr, 'hausakku', 'zustand.json'), zs)
        chk('BEENDEN_BESTAETIGT_V1: zurueck -> nichts mehr gemerkt', h.z['switch.t_kein_laden']['state'] == 'off' and not (zs.get('g_akku') or {}).get('switch.t_kein_laden'))
        # klebt: Bestaetigung bleibt aus
        h.klebt.add('number.t_min_soc')
        _absicht(ap, h.t, {'entladen_max_w': 0})
        e, dev = lauf_()
        chk('Entity folgt nicht -> FEHLER Zuruecklesen (%s)' % e['status'], str(e['status']).startswith('FEHLER: Zuruecklesen'))
        h.klebt.clear()
        chk('Faehigkeiten: Woerter frei, halten, nicht_laden, laden; entladen_grenze nicht verfuegbar',
            dev.faehigkeiten()['woerter'] == ['frei', 'halten', 'nicht_laden', 'laden'] and dev.faehigkeiten()['nicht_verfuegbar'] == ['entladen_grenze'])
    finally:
        tg.motor_scharf_grund, tg.motor_sofort = tg_alt
        os.environ.pop(rahmen.MOTOR_ORDNER_ENV, None)
    print('%s SELBSTTEST: %d ok / %d FEHL' % (FASSUNG, ok[0], len(fehl)))
    return 0 if not fehl else 1


def mutanten():
    """jede Mutante muss mindestens einen Selbsttest-Fall kippen"""
    import subprocess
    quelle = open(os.path.abspath(__file__)).read()
    M = [('BEENDEN_BESTAETIGT_V1 Merker faellt sofort', "                        if _gleich(ist_wert(self._werte, eid), ziel):\n                            M.pop(eid, None)", '                        M.pop(eid, None)'),
         ('Abrunden -> Aufrunden', 'x = math.floor(x / st + 1e-9) * st', 'x = math.ceil(x / st - 1e-9) * st'),
         ('Kappen statt Ablehnen', "        return None, '%s: %s %s ueber dem Maximum %s' % (eid, x, u, hi)", '        x = hi'),
         ('Reihenfolge zurueck nicht umgekehrt', 'for e in reversed(entities(self.G)) if e in ziel', 'for e in entities(self.G) if e in ziel'),
         ('Hand vergisst nicht', '                    M.pop(e, None)   # der Wert des Menschen gilt', '                    pass   # der Wert des Menschen gilt'),
         ('Herzschlag aus', '                        self._abgelaufen.append(e)\n            self._ablage_sync()', '                        pass\n            self._ablage_sync()'),
         ('Ablage ohne geschrieben', "                        if isinstance(gs, list) and gs and not any(_gleich(ist_wert(self._werte, e), x) for x in gs):", "                        if False:"),
         ('Not-Rueckzug aus', '                if bis is None or bis < t:\n                    self._abgelaufen.append(e)', '                if False:\n                    self._abgelaufen.append(e)'),
         ('Schutz WP aus', "(True, an_text) if st == 'on' else", "(False, an_text) if st == 'on' else"),
         ('Grundwert nicht gemerkt', "                    m['basis'] = ist_wert(self._werte, eid)   # der Grundwert", "                    m['basis'] = ziel   # der Grundwert"),
         ('Konflikt erlaubt', "            if eid in Z and not _gleich(Z[eid], v):", "            if False:"),
         ('Waechter ohne akku', "        if d.get('akku') != WAECHTER_AKKU:", "        if False:"),
         ('Waechter alt', "        if not -60 <= a <= WAECHTER_FRISCH_S:", "        if not -60 <= a:"),
         ('Netzladen ohne Waechter', "                f = None if ok_w else 'Netzladen nur mit dem Waechter in Home Assistant: %s' % gw", "                f = None")]
    gekippt = 0
    M = [('Kontrolle (unveraendert, darf nicht kippen)', "FASSUNG = 'AKKU_HA_V1'", "FASSUNG = 'AKKU_HA_V1'")] + M
    kopf, rumpf = quelle.split('\ndef mutanten():', 1)   # die Stellen nur im Code vor den Mutanten suchen
    for n, a, b in M:
        if kopf.count(a) != 1:
            print('  FEHL Mutante %s: Stelle nicht eindeutig (%d)' % (n, kopf.count(a)))
            continue
        d = tempfile.mkdtemp(prefix='akku_mut_')
        os.makedirs(os.path.join(d, 'basis'))
        for f in os.listdir(os.path.dirname(os.path.abspath(__file__))):
            if f.endswith('.py') and f != 'akku_ha.py':
                os.symlink(os.path.join(os.path.dirname(os.path.abspath(__file__)), f), os.path.join(d, 'basis', f))
        open(os.path.join(d, 'basis', 'akku_ha.py'), 'w').write(kopf.replace(a, b) + '\ndef mutanten():' + rumpf)
        r = subprocess.run([sys.executable, '-B', os.path.join(d, 'basis', 'akku_ha.py'), '--selbsttest'], capture_output=True, text=True, timeout=300)
        kipp = r.returncode != 0
        if a == b:   # die Kontrolle: die unveraenderte Kopie muss bestehen, sonst beweist kein Kippen etwas
            print('  %s %s' % ('FEHL' if kipp else 'ok  ', n))
            kontrolle = not kipp
            continue
        gekippt += kipp
        print('  %s Mutante %s' % ('ok  ' if kipp else 'FEHL', n))
    print('%s MUTANTEN: %d/%d gekippt, Kontrolle %s' % (FASSUNG, gekippt, len(M) - 1, 'besteht' if kontrolle else 'KIPPT'))
    return 0 if gekippt == len(M) - 1 and kontrolle else 1


if __name__ == '__main__':
    if '--selbsttest' in sys.argv:
        sys.exit(selbsttest())
    if '--mutanten' in sys.argv:
        sys.exit(mutanten())
    print(__doc__)
    sys.exit(2)
