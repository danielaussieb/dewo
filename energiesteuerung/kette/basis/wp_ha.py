# -*- coding: ascii -*-
"""basis.wp_ha -- WP_HA_V1 (21.12.2026, Paket 29, Bauform doku claude/BAU_2026-12-71_WP_HERSTELLER.md): die Waermepumpe eines fremden Standorts
ueber die Entities ihrer Hersteller-Integration in Home Assistant (ViCare, HeishaMon, MELCloud, Luxtronik, Stiebel ISG, EMS-ESP, myUplink, Modbus
...) -- Steller ha_profil am Stellweg sg_ready, ohne SG-Ready-Kontakt.

Ein Geraet (anlage.json dinge[].geraet, Fassung GERAET_V1) mit schalten.art 'wp' und stellweg 'sg_ready'. Der Geraete-Treiber
(basis/treiber_geraet.py --alle, WP_WEICHE_V1) fuehrt es wie jedes Geraet mit Steller ha_profil (App, Schreibtor, Schutz ohne App). Die Mechanik
der Werte (Grundwert je Entity, Hand, Herzschlag, Ablage, Nachsorge, Rueckzug) ist die der Griffe des Hausakkus (basis/akku_ha.py AKKU_HA_V1,
Klasse AkkuTeil) -- hier stehen nur die Woerter der Waermepumpe und ihr Schutz. Die Ablage heisst wie dort akku_basis.json (Schreibtor und
Integration lesen dieselbe Form).

Griffe (schalten.griffe {griff: [setzung]}):
  anheben   Wort frei (Pflicht)       die Waermepumpe heizt mehr: Heizkurve verschieben, Soll anheben, Betriebsart Komfort, Anforderung an ...
  sperren   Wort gesperrt (optional)  die Waermepumpe heizt nicht: Betriebsart Standby/Aus, Anforderung aus; ohne Griff gilt gesperrt wie normal
Eine Setzung: {entity, wert} (fester Wert: Zahl an number/input_number/climate/water_heater, Option an select/input_select, on|off an
switch/input_boolean) oder {entity, plus: K} (nur an einer Zahl: Grundwert + K, abgerundet auf den Schritt der Entity; ragt
das ueber ihr min/max, gilt der letzte Schritt davor (WP_GRENZE_V1), steht sie schon dort: abgelehnt; ein fester wert ausserhalb: abgelehnt). climate und water_heater stellen die Soll-Temperatur (Attribut temperature, Dienst set_temperature).
Woerter des Stellwegs sg_ready (wie TREIBER_HA_V3 SgReadyGeraet, fuer den Kontakt gebaut):
  frei      -> anheben. Zusaetze: netz_erlaubt (True = kein Netz-Stopp), schwelle_w (Start nur bei gemessener Einspeisung >= schwelle_w; ohne
               nur ohne Netzbezug ueber STOPP_NETZ_W), gilt_bis (danach normal, kein neuer Start), anhebung (Auskunft), stopp_akku_zuerst (nur
               False passt). Auskunft: startschranke_c, akku_untergrenze_pct.
  gesperrt  -> sperren (ohne Griff: Grundwerte).  normal -> Grundwerte (die Waermepumpe regelt selbst).
Schutz (Katalog stellwege.sg_ready.schutz), nur in die harmlose Richtung:
  stopp_bei_netzbezug  angehoben, Wort frei ohne netz_erlaubt, Netzbezug (Rolle netz.w, > 0 Bezug) ueber STOPP_NETZ_W seit STOPP_NETZ_DAUER_S,
                       oder Netzwert unlesbar/aelter als NETZ_MAX_ALTER_S -> Grundwerte. Ein Start wartet ebenso (ABGELEHNT 'Start wartet').
  mindestlauf          ein angehobener Lauf haelt min_lauf_min (schutz.min_lauf_min, sonst MIN_LAUF_MIN_VORGABE; ohne frische Absicht hoechstens
                       MIN_LAUF_OHNE_ABSICHT_MIN): gesperrt/normal davor -> ABGELEHNT mit Uhrzeit, ausser der Netz-Stopp ist faellig.
  totmann_schalter     gilt_bis vorbei -> Grundwerte (nach dem Mindestlauf); der Herzschlag je Wert (schutz.ablauf_s, Vorgabe 900 s) wie am Akku.
Waechter (WP_WAECHTER_V1): Integrations-Werte laufen nie von selbst ab -- anheben und sperren nur, solange <ordner>/waechter.json frisch ist und
  wp WP_SCHUTZ_V1 traegt (die Integration stellt ohne App jede eigene Entity auf ihren Grundwert, GESICHT WP_SCHUTZ_V1); sonst ABGELEHNT.
fail-safe: der Grundzustand (Grundwerte) -- die Waermepumpe regelt selbst. Ein Standort mit Ziel netz_fuer_wp nie braucht den Griff sperren
  (anlage.pruefe), sonst ist das Ziel dort nicht durchsetzbar.
Schalter WP_HA (Rueckweg: sed -i 's/^WP_HA = True/WP_HA = False/' basis/wp_ha.py -> ein Geraet mit art wp endet mit FEHLER, stellt nichts).
Aufruf: python3 -B ~/basis/wp_ha.py --selbsttest | --mutanten     (ohne Netz, nur Temp-Ordner)
"""
import datetime as dt
import json
import math
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from basis import treiber as rahmen   # noqa: E402
from basis import akku_ha as ak   # noqa: E402

FASSUNG = 'WP_HA_V1'
WP_HA = True
ART = 'wp'
STELLWEG = 'sg_ready'
GRIFFE = ('anheben', 'sperren')
WOERTER = ('frei', 'gesperrt', 'normal')
AUS = ('gesperrt', 'normal')
ZUSAETZE = ['schwelle_w', 'netz_erlaubt', 'stopp_akku_zuerst', 'gilt_bis', 'anhebung']
AUSKUNFT = ['startschranke_c', 'akku_untergrenze_pct']
SCHUTZ = ('stopp_bei_netzbezug', 'mindestlauf', 'totmann_schalter')
DOMAINS = dict(ak.DOMAINS, climate='zahl', water_heater='zahl')   # GRIFF_SOLL_V1: Soll-Temperatur als Zahl
STOPP_NETZ_W = 100.0          # wie TREIBER_HA_V3
STOPP_NETZ_DAUER_S = 120.0
NETZ_MAX_ALTER_S = 600.0
MIN_LAUF_MIN_VORGABE = 30.0
MIN_LAUF_OHNE_ABSICHT_MIN = 30.0
ABLAUF_S_VORGABE = 900.0
HAND_PAUSE_S_VORGABE = 900.0
WAECHTER_PFLICHT = True   # WP_WAECHTER_V1. Rueckweg: sed -i 's/^WAECHTER_PFLICHT = True/WAECHTER_PFLICHT = False/' basis/wp_ha.py -- nie ohne Grund
WAECHTER_WP = 'WP_SCHUTZ_V1'
ANGEHOBEN_GENAU = True   # ANGEHOBEN_GENAU_V1 (Zweitpruefer 20.12.): angehoben nur mit dem Wert von anheben. Rueckweg: sed -i 's/^ANGEHOBEN_GENAU = True/ANGEHOBEN_GENAU = False/' basis/wp_ha.py
ROLLEN = (('netz', 'netz.w'),)
TOL = 1e-6
WP_GRENZE = True   # WP_GRENZE_V1 (22.12.2026): plus geht hoechstens bis an die Grenze des Geraets. Rueckweg: sed -i 's/^WP_GRENZE = True/WP_GRENZE = False/' basis/wp_ha.py -> ragt es darueber, wird abgelehnt


def ist_wp_ha(g):
    sch = (g or {}).get('schalten') if isinstance((g or {}).get('schalten'), dict) else {}
    return sch.get('art') == ART


_zahl, _state, _attr, _gleich = ak._zahl, ak._state, ak._attr, ak._gleich


def domain_art(eid):
    return DOMAINS.get(str(eid).split('.', 1)[0]) if isinstance(eid, str) and '.' in eid else None


def _grenzen(W, eid):
    """-> (min, max, step) der Zahl-Entity: number (min/max/step) bzw. climate/water_heater (min_temp/max_temp/target_temp_step, Schritt 0,5)"""
    if str(eid).split('.', 1)[0] in ak.SOLL_DOMAINS:
        return _zahl(_attr(W, eid, 'min_temp')), _zahl(_attr(W, eid, 'max_temp')), _zahl(_attr(W, eid, 'target_temp_step')) or 0.5
    return _zahl(_attr(W, eid, 'min')), _zahl(_attr(W, eid, 'max')), _zahl(_attr(W, eid, 'step')) or 1.0


# ---------------- rein: Griffe ----------------
def griffe(g):
    """-> (griffe {name: [setzung]}, fehler [text]) aus schalten.griffe; rein. anheben ist Pflicht. Eine Setzung: entity mit bekannter Domain und
    entweder wert (fest) oder plus (Zahl, nur an einer Zahl-Entity). Eine Entity darf in beiden Griffen stehen (anheben +3 K, sperren 5 Grad C)."""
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
        ok, ents = [], set()
        for s in L:
            if not isinstance(s, dict) or not isinstance(s.get('entity'), str):
                F.append('Griff %s: Setzung ohne entity' % n)
                continue
            a = domain_art(s['entity'])
            w, p = s.get('wert'), s.get('plus')
            if a is None:
                F.append('Griff %s: %s -- Domain nicht stellbar' % (n, s['entity']))
            elif s['entity'] in ents:
                F.append('Griff %s: %s zweimal' % (n, s['entity']))
            elif ('wert' in s) == ('plus' in s):
                F.append('Griff %s: %s braucht genau eins von wert oder plus' % (n, s['entity']))
            elif 'plus' in s and (a != 'zahl' or _zahl(p) is None or _zahl(p) == 0):
                F.append('Griff %s: plus nur an einer Zahl, als Zahl ungleich 0 (%s)' % (n, s['entity']))
            elif 'wert' in s and a == 'zahl' and _zahl(w) is None:
                F.append('Griff %s: %s braucht eine Zahl' % (n, s['entity']))
            elif 'wert' in s and a == 'schalter' and w not in ('on', 'off'):
                F.append('Griff %s: %s braucht on oder off' % (n, s['entity']))
            elif 'wert' in s and a == 'auswahl' and (not isinstance(w, str) or not w):
                F.append('Griff %s: %s braucht eine Option' % (n, s['entity']))
            else:
                ok.append(dict(s))
                ents.add(s['entity'])
        if ok and len(ok) == len(L):
            G[n] = ok
    if 'anheben' not in G and not any(x.startswith('Griff anheben') for x in F):
        F.append('Griff anheben fehlt (Pflicht)')
    return G, F


def kann(g):
    """die Faehigkeiten des Geraets (Namen der gueltigen Griffe, Reihenfolge GRIFFE)"""
    G = griffe(g)[0]
    return [n for n in GRIFFE if n in G]


def soll_werte(G, griff, W, basis):
    """-> (ziele {entity: wert}, reihe [entity], fehler|None) fuer einen Griff. Rein. basis {entity: Grundwert} (der Merker; fehlt er, gilt der
    Wert jetzt). plus: Grundwert + K, abgerundet auf den Schritt (zur Grundwert-Seite hin), WP_GRENZE_V1 (22.12.2026, Heizkurve
    -5 bis 5 auf -1: minus 5 lehnte die Sperre ganz ab): ueber min/max hinaus nur bis zum letzten Schritt davor; ohne Platz fuer einen Schritt abgelehnt."""
    if griff not in G:
        return {}, [], 'Faehigkeit %s fehlt am Geraet (kann: %s)' % (griff, ', '.join(x for x in GRIFFE if x in G) or 'nichts')
    Z, R = {}, []
    for s in G[griff]:
        eid = s['entity']
        if 'plus' in s:
            b = _zahl((basis or {}).get(eid))
            b = ak.ist_wert(W, eid) if b is None else b
            if b is None:
                return {}, [], '%s: Grundwert unlesbar' % eid
            lo, hi, st = _grenzen(W, eid)
            st = st if st > 0 else 1.0
            k = float(s['plus']) / st
            k = math.floor(k + 1e-9) if k > 0 else math.ceil(k - 1e-9)
            if k == 0:
                return {}, [], '%s: plus %s kleiner als der Schritt %s' % (eid, s['plus'], st)
            if WP_GRENZE and k > 0 and hi is not None and b + k * st > hi + TOL:
                k = math.floor((hi - b) / st + 1e-9)
                if k <= 0:
                    return {}, [], '%s: steht mit %s schon am Maximum %s' % (eid, b, hi)
            elif WP_GRENZE and k < 0 and lo is not None and b + k * st < lo - TOL:
                k = math.ceil((lo - b) / st - 1e-9)
                if k >= 0:
                    return {}, [], '%s: steht mit %s schon am Minimum %s' % (eid, b, lo)
            v = round(b + k * st, 6)
        elif domain_art(eid) == 'zahl':
            v = _zahl(s['wert'])
            lo, hi, _st = _grenzen(W, eid)
        else:
            v, lo, hi = s['wert'], None, None
        if lo is not None and v < lo - TOL:
            return {}, [], '%s: %s unter dem Minimum %s' % (eid, v, lo)
        if hi is not None and v > hi + TOL:
            return {}, [], '%s: %s ueber dem Maximum %s' % (eid, v, hi)
        if domain_art(eid) == 'auswahl':
            o = _attr(W, eid, 'options')
            if isinstance(o, list) and v not in o:
                return {}, [], '%s: Option %s gibt es nicht (%s)' % (eid, v, ', '.join(str(x) for x in o)[:80])
        Z[eid] = v
        R.append(eid)
    return Z, R, None


def wp_waechter(ordner, jetzt):
    """WP_WAECHTER_V1: -> (frisch, grund). <ordner>/waechter.json {fassung WAERME_WAECHTER_V1, stand, wp WP_SCHUTZ_V1} hoechstens
    ak.WAECHTER_FRISCH_S alt; nie ueber einen Verweis. Wirft nie."""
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
        if d.get('wp') != WAECHTER_WP:
            return False, 'die Integration schuetzt die Waermepumpe nicht (ohne %s)' % WAECHTER_WP
        a = jetzt - dt.datetime.fromisoformat(d['stand']).timestamp()
        if not -60 <= a <= ak.WAECHTER_FRISCH_S:
            return False, 'der Waechter in Home Assistant meldet sich seit %.0f s nicht' % a
        return True, None
    except Exception as e:   # noqa: BLE001
        return False, 'waechter.json unlesbar (%s)' % type(e).__name__


def netz_w(W, eid, faktor, jetzt):
    """-> (W mit > 0 Bezug, None) | (None, grund). Einheit nach unit_of_measurement (W, kW, MW; ohne: W), Alter aus last_reported/last_updated
    (toter Wert gilt nie als 0). Rein."""
    if not eid:
        return None, 'Rolle netz.w hier nicht zugeordnet'
    z = (W or {}).get(eid)
    if not isinstance(z, dict):
        return None, 'Netzleistung %s fehlt in HA' % eid
    w = _zahl(z.get('state'))
    if w is None:
        return None, 'Netzleistung %s: %s' % (eid, str(z.get('state'))[:20])
    st = []
    for k in ('last_reported', 'last_updated'):
        try:
            st.append(rahmen.parse_iso(z.get(k)).timestamp())
        except Exception:
            pass
    if not st:
        return None, 'Netzleistung %s ohne Zeitstempel' % eid
    alter = jetzt - max(st)
    if alter > NETZ_MAX_ALTER_S:
        return None, 'Netzleistung %s seit %.0f s ohne Meldung (Grenze %.0f s)' % (eid, alter, NETZ_MAX_ALTER_S)
    u = (z.get('attributes') or {}).get('unit_of_measurement') or 'W'
    if u != 'W':
        try:
            from basis import norm
            w = norm.umrechnen(w, u, 'W')
        except Exception:
            return None, 'Netzleistung %s: Einheit %s nicht in W umrechenbar' % (eid, u)
    return w * (faktor or 1), None


def _hhmm(t):
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).astimezone().strftime('%H:%M')


# ---------------- das Geraet ----------------
def _teil_klasse():
    from basis import treiber_geraet as tg
    Basis = ak._teil_klasse() if not ak._KLASSE else ak._KLASSE[0]

    class WpHaTeil(Basis):
        """die Waermepumpe ueber Griffe (Rahmen-Schnittstelle basis.treiber); die Werte-Mechanik erbt sie vom Hausakku"""

        def _reset(self):
            tg.GeraetTeil._reset(self)
            self.G, self.G_fehler = griffe(self.g)
            self._ziele, self._reihe, self._teile, self._soll_fehler = {}, [], [], None
            self._schutz_grund = None
            self.rollen = getattr(self, 'rollen', None) or {}
            self._an, self._netz, self._netz_grund, self._netz_faellig = False, None, None, None
            self._gilt_bis, self._frei_nein = None, None   # _ohne_absicht setzt lauf() vor dem Rahmen (bleibt ueber _reset)

        def art(self):
            return ART

        def werte_lesen(self):
            W = Basis.werte_lesen(self)
            e = self.rollen.get('netz')
            if e and e not in W:
                self._frist()
                z = self.ha.zustand(e)
                if isinstance(z, dict):
                    W[e] = z
            return W

        def faehigkeiten(self):
            return {'woerter': list(WOERTER), 'zusaetze': list(ZUSAETZE), 'auskunft': list(AUSKUNFT),
                    'nicht_verfuegbar': [n for n in GRIFFE if n not in self.G]}

        def _P(self):
            z = self._z if isinstance(getattr(self, '_z', None), dict) else {}
            P = z.get('g_wph')
            if not isinstance(P, dict):
                P = z['g_wph'] = {}
            return P

        def _min_lauf_s(self):
            ml = _zahl((self.g.get('schutz') or {}).get('min_lauf_min'))
            if isinstance((self.g.get('schutz') or {}).get('min_lauf_min'), dict):
                ml = _zahl(self.g['schutz']['min_lauf_min'].get('vorgabe'))
            s = (ml if ml is not None and ml > 0 else MIN_LAUF_MIN_VORGABE) * 60.0
            return min(s, MIN_LAUF_OHNE_ABSICHT_MIN * 60.0) if getattr(self, '_ohne_absicht', False) else s

        def _mindestlauf_rest(self):
            ls = _zahl(self._P().get('lauf_start'))
            if not self._an or ls is None:
                return 0.0
            return max(0.0, ls + self._min_lauf_s() - self.uhr())

        def _gesperrter_wert(self, eid, basis):
            """der Wert, den der Griff sperren an dieser Entity stellt, oder None"""
            G = {'sperren': [s for s in self.G.get('sperren') or [] if s['entity'] == eid]}
            return soll_werte(G, 'sperren', self._werte, {eid: basis})[0].get(eid)

        def _angehoben(self, zustand):
            """steht ein Wert des Griffs anheben, den wir geschrieben haben (nicht der Grundwert)? ANGEHOBEN_GENAU_V1 (Zweitpruefer): nur der Wert, den
            anheben dort stellt -- steht dieselbe Entity auch in sperren, ist ihr gesperrter Wert keine Anhebung (sonst liefe ein Start bei Netzbezug
            an der Start-Sperre vorbei). Bei plus zaehlt jeder geschriebene Wert zwischen Grundwert und Grundwert + plus (die Grenze des Geraets kann sich aendern),
            ausser dem, den sperren dort stellt (Grundwert 38, plus 5, gesperrt fest 40)."""
            M = zustand.get('g_akku') if isinstance(zustand.get('g_akku'), dict) else {}
            for s in self.G.get('anheben') or []:
                m = M.get(s['entity'])
                if isinstance(m, dict) and m.get('geschrieben') is not None and not _gleich(m.get('geschrieben'), m.get('basis')) \
                        and _gleich(ak.ist_wert(self._werte, s['entity']), m.get('geschrieben')):
                    if not ANGEHOBEN_GENAU:
                        return True
                    if 'plus' in s:   # WP_GRENZE_V1: gekappt an der Grenze, und die kann sich seither verschoben haben -- zwischen Grundwert und Grundwert + plus
                        g, b, k = _zahl(m.get('geschrieben')), _zahl(m.get('basis')), _zahl(s['plus'])
                        if None not in (g, b, k) and (b < g <= b + k + TOL if k > 0 else b + k - TOL <= g < b) and not _gleich(g, self._gesperrter_wert(s['entity'], b)):
                            return True
                    elif _gleich(m.get('geschrieben'), s.get('wert')):
                        return True
            return False

        def lesen(self, zustand):
            r = Basis.lesen(self, zustand)
            if not WP_HA:
                return {'ok': False, 'fehler': 'WP_HA aus (Schalter) -- stellt nichts'}
            if not r.get('ok') or not isinstance(self._werte, dict):
                return r
            t = self._jetzt
            P = self._P()
            self._an = self._angehoben(zustand)
            if self._an:
                P.setdefault('lauf_start', t)
            else:
                P.pop('lauf_start', None)
            w, gn = netz_w(self._werte, self.rollen.get('netz'), getattr(self, 'faktor_netz', None) or 1, t)
            self._netz, self._netz_grund = w, gn
            if w is None:
                P.pop('netz_ueber_seit', None)
                self._netz_faellig = 'Netzleistung nicht lesbar (%s) -- toter Wert gilt nie als 0' % gn
            elif w > STOPP_NETZ_W:
                seit = P.setdefault('netz_ueber_seit', t)
                self._netz_faellig = ('Netzbezug %.0f W seit %.0f s (Schwelle %.0f W, %.0f s)' % (w, t - seit, STOPP_NETZ_W, STOPP_NETZ_DAUER_S)
                                      if t - seit >= STOPP_NETZ_DAUER_S else None)
            else:
                P.pop('netz_ueber_seit', None)
                self._netz_faellig = None
            if not self._an:
                self._netz_faellig = None
            r.setdefault('roh', {})
            if isinstance(r['roh'], dict):
                r['roh'].update({'angehoben': self._an, 'netz_w': w, 'netz_grund': gn, 'lauf_start': P.get('lauf_start')})
            self._ablage_sync()
            return r

        def pruefe(self, wort, zusatz):
            """ABGELEHNT (nichts geschrieben) nur, wo das harmlos ist: ein Start, der wartet (Grundwert steht), und der Mindestlauf eines
            angehobenen Laufs. Was einen stehenden angehobenen Lauf nicht mehr traegt (Waechter weg, Zusatz kaputt, nicht stellbar), lehnt hier
            nicht ab -- entscheiden stellt dann die Grundwerte (FREI_NEIN_V1: nie bleibt eine Anhebung stehen, weil eine Pruefung nein sagt)."""
            if self.G_fehler:
                return 'Griffe fehlerhaft: %s' % '; '.join(self.G_fehler)[:200]
            zusatz = zusatz or {}
            self._frei_nein = None
            if wort in AUS:
                rest = self._mindestlauf_rest()
                if rest > 0 and not (self._netz_faellig or self._motor or self._abgelaufen or self._waechter_grund()):
                    return 'Mindestlauf: %s erst ab %s (Lauf seit %.0f min, Mindestlauf %.0f min)' % (
                        wort, _hhmm(self.uhr() + rest), (self.uhr() - float(self._P()['lauf_start'])) / 60.0, self._min_lauf_s() / 60.0)
                return None
            if wort != 'frei':
                return 'Wort %s unbekannt' % wort
            f = self._frei_grund(zusatz)
            if f and self._an:
                self._frei_nein = f
                return None
            return f

        def _frei_grund(self, zusatz):
            for k in ('netz_erlaubt', 'stopp_akku_zuerst', 'anhebung'):
                if k in zusatz and not isinstance(zusatz[k], bool):
                    return 'Zusatz %s=%r ist kein ja/nein' % (k, zusatz[k])
            if zusatz.get('stopp_akku_zuerst') is True:
                return 'stopp_akku_zuerst bei frei widerspricht sich'
            if 'gilt_bis' in zusatz:
                try:
                    self._gilt_bis = rahmen.iso(rahmen.parse_iso(zusatz['gilt_bis']))
                except Exception:
                    return 'Zusatz gilt_bis=%r ist kein Zeitstempel mit Zeitzone' % (zusatz['gilt_bis'],)
            sw_ = None
            if 'schwelle_w' in zusatz:
                sw_ = _zahl(zusatz['schwelle_w'])
                if sw_ is None or sw_ < 0:
                    return 'Zusatz schwelle_w=%r ist keine Leistung >= 0' % (zusatz['schwelle_w'],)
            _z, _r, f = soll_werte(self.G, 'anheben', self._werte, self.basis_kanal(self._z or {}))
            if f:
                return f
            wg = self._waechter_grund()
            if wg:
                return wg
            if not self._an and zusatz.get('netz_erlaubt') is not True:   # Start-Sperre (harmlos: der Grundwert bleibt)
                w = self._netz
                if w is None:
                    return 'Start wartet: Netzleistung nicht lesbar (%s)' % self._netz_grund
                if sw_ is not None and -w < sw_:
                    return 'Start wartet: Einspeisung %.0f W unter der Schwelle %.0f W' % (-w, sw_)
                if sw_ is None and w > STOPP_NETZ_W:
                    return 'Start wartet: Netzbezug %.0f W ueber %.0f W' % (w, STOPP_NETZ_W)
            return None

        def _waechter_grund(self):
            if not WAECHTER_PFLICHT:
                return None
            ok, g = wp_waechter(os.path.dirname(self.ablage) if getattr(self, 'ablage', None) else None, self.uhr())
            return None if ok else 'Waermepumpe nur mit dem Waechter in Home Assistant: %s' % g

        def schutz(self):
            return {'stopp_bei_netzbezug': self._schutz_netz, 'mindestlauf': self._schutz_mindestlauf, 'totmann_schalter': self._schutz_totmann}

        def _schutz_netz(self, soll, _lage):
            if soll.get('wort') != 'frei' or not self._an:
                return False, 'nicht noetig (%s, Wort %s)' % ('angehoben' if self._an else 'Grundwert', soll.get('wort'))
            if (soll.get('zusatz') or {}).get('netz_erlaubt') is True:
                return False, 'Netz erlaubt (Plan)'
            if self._netz_faellig:
                return True, self._netz_faellig
            return False, 'kein Netzbezug ueber %.0f W' % STOPP_NETZ_W

        def _schutz_mindestlauf(self, _soll, _lage):
            return False, 'im Geraet: gesperrt/normal vor dem Ende wartet (ABGELEHNT mit Uhrzeit)'

        def _schutz_totmann(self, soll, _lage):
            if soll.get('wort') != 'frei' or self._gilt_bis is None:
                return False, 'nicht noetig'
            if rahmen.parse_iso(self._gilt_bis).timestamp() > self.uhr():
                return False, 'gilt bis %s' % self._gilt_bis
            rest = self._mindestlauf_rest()
            if rest > 0:
                return False, 'gilt_bis vorbei, Mindestlauf haelt bis %s' % _hhmm(self.uhr() + rest)
            return True, 'Freigabe gilt_bis %s vorbei' % self._gilt_bis

        def entscheiden(self, soll, zustand):
            grund, teile, Z, R = None, [], {}, []
            wort = soll.get('wort') if soll else None
            grund_wert = None   # das Wort der Zeile wird nicht gestellt, sondern die Grundwerte (der Kanal-Status sagt es, AKKU kanal_fertig)
            if soll and soll.get('quelle') == 'Absicht' and wort == 'frei' and self._frei_nein:
                grund = grund_wert = 'frei nicht mehr stellbar: %s -- Grundwerte' % self._frei_nein
            elif soll and soll.get('quelle') == 'Absicht' and wort == 'gesperrt' and 'sperren' in self.G and self._waechter_grund():
                grund = grund_wert = 'sperren nicht stellbar: %s -- Grundwerte' % self._waechter_grund()
            elif soll and soll.get('quelle') == 'Absicht' and wort in ('frei', 'gesperrt'):
                griff = 'anheben' if wort == 'frei' else 'sperren'
                if griff in self.G:
                    Z, R, f = soll_werte(self.G, griff, self._werte, self.basis_kanal(zustand))
                    if f:
                        Z, R, grund = {}, [], 'nicht stellbar: %s -- Normalzustand' % f
                        grund_wert = grund
                    else:
                        teile = [griff]
                        grund = 'Absicht ab %s: %s' % (str(soll.get('ab'))[11:16], griff)
                else:
                    grund = grund_wert = 'gesperrt ohne Griff sperren -- Grundwerte (die Waermepumpe regelt selbst)'
            else:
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
            self._schutz_grund = schutz or grund_wert
            if schutz:
                Z, R, teile, grund = {}, [], [], schutz
            ziele = dict(self._normal_ziele(zustand))
            ziele.update(Z)
            self._ziele, self._reihe, self._teile = ziele, R, teile
            self._E = {'soll': dict(ziele), 'grund': grund, 'stufe': len(teile), 'teile': {'griffe': list(teile), 'netz_w': self._netz,
                                                                                        'angehoben': self._an}, 'zustand': {}, 'fehler': False}
            return self._E

        def zuruecklesen(self, soll, zustand):
            r = Basis.zuruecklesen(self, soll, zustand)
            self._z = zustand
            if r.get('ok'):
                self._an = self._angehoben(zustand)
                P = self._P()
                if self._an:
                    P.setdefault('lauf_start', self.uhr())
                else:
                    P.pop('lauf_start', None)
            return r

    return WpHaTeil


_KLASSE = []


def WpHaTeil(*a, **k):
    if not _KLASSE:
        _KLASSE.append(_teil_klasse())
    return _KLASSE[0](*a, **k)


def ist_teil(dev):
    return bool(_KLASSE) and isinstance(dev, _KLASSE[0])


def rollen_holen(anlage_mod=None):
    """-> {netz: entity|None}. Wirft nie."""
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
    """WP_HA_V1: ein Lauf fuer die Waermepumpe ueber Griffe (statt treiber_geraet.geraet_lauf): Rahmen-Lauf + Nachsorge + Kanal. Wirft nie."""
    from basis import treiber_geraet as tg
    ordner = ordner or rahmen.ordner_std()
    t = t or rahmen.jetzt()
    ap = absicht or rahmen.absicht_std()
    name = g.get('stellweg') or 'ding_%s' % g.get('id')
    d = os.path.join(ordner, rahmen._sauber_name(name))
    if teil is not None and ist_teil(teil):
        dev = teil
    elif teil is not None:
        dev = WpHaTeil(ha, g, name, uhr=teil.uhr, schlaf=teil.schlaf, mono=teil.mono, motor_ordner=teil.motor_ordner, max_s=teil.max_s)
    else:
        dev = WpHaTeil(ha, g, name)
    dev.g0 = g
    dev.ablage = d
    dev.rollen = rollen_holen(anlage_mod)
    try:
        dev.faktor_netz = anlage_mod.faktor('netz.w') if anlage_mod is not None and hasattr(anlage_mod, 'faktor') else None
    except Exception:
        dev.faktor_netz = None
    try:
        if name != STELLWEG:
            raise ValueError('eine Waermepumpe ueber Griffe steht am Stellweg %s, nicht %s' % (STELLWEG, name))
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
    sw['hand_pause_s'] = hm * 60.0 if hm is not None and hm >= 0 else HAND_PAUSE_S_VORGABE
    motor_aus = tg.motor_scharf_grund(name, True)
    dev.motor_sofort = tg.motor_sofort(name, True)
    if motor_aus:
        sw['nicht_scharf'] = 'Motor: %s' % motor_aus
    a, _ga = rahmen.absicht_lesen(ap, t)
    zl = rahmen.soll_aus_absicht(a, name, t)[0] if a is not None else None
    dev._zeile = zl.get('ab') if zl else None
    dev.umfeld = {}
    dev.uebernahme = tg._darf_vorab(name, scharf, sw, d, anlage_mod, sw)
    dev._ohne_absicht = zl is None
    erg = rahmen.lauf(name, dev, scharf, sw, dev.schutz(), ordner, ap, t, None, anlage_mod)
    try:
        erg = dev.nachsorge(name, erg, d, ordner, rueckzug)
    except Exception as e:
        erg['status'] = 'FEHLER: Nachsorge: %s (Lauf: %s)' % (rahmen.fehler_text(e, 100), str(erg.get('status'))[:100])
    erg = ak.kanal_fertig(dev, d, erg)
    try:   # die Felder, die fuer die Waermepumpe anders heissen (art, kann) -- derselbe Kanal, einmal neu geschrieben
        erg['art'] = ART
        erg['fassung_wp'] = FASSUNG
        erg.pop('fassung_akku', None)
        erg['kann'] = [n for n in GRIFFE if n in dev.G]
        rahmen._kanal(d, erg)
    except Exception as e:
        erg.setdefault('meldungen', []).append('Kanal WP: %s' % rahmen.fehler_text(e, 100))
    return erg


# ---------------- Selbsttest ----------------
class _Ha(ak._Ha):
    """die HA-Attrappe des Akkus + climate/water_heater.set_temperature (Attribut temperature) + Alter je Entity (alt {eid: s})"""

    def __init__(self, t):
        ak._Ha.__init__(self, t)
        self.alt = {}

    def zustand(self, eid):
        z = ak._Ha.zustand(self, eid)
        if isinstance(z, dict) and eid in self.alt:
            iso_ = dt.datetime.fromtimestamp(self.t - self.alt[eid], dt.timezone.utc).isoformat()
            z['last_changed'] = z['last_updated'] = iso_
        return z

    def dienst(self, domain, dienst, daten):
        if dienst != 'set_temperature':
            return ak._Ha.dienst(self, domain, dienst, daten)
        if self.weg:
            raise ConnectionRefusedError(111, 'Connection refused')
        eid = daten.get('entity_id')
        self.log.append((domain, dienst, json.dumps(daten, sort_keys=True)))
        if eid not in self.z or eid.split('.', 1)[0] != domain or domain not in ak.SOLL_DOMAINS:
            raise IOError('HTTP 400: %s' % eid)
        if eid not in self.klebt:
            self.z[eid]['attributes']['temperature'] = float(daten['temperature'])
        return '[]'


class _Anlage(object):
    def __init__(self, steller='ha_profil', rollen=None):
        self.st = steller
        self.R = rollen if rollen is not None else {'netz.w': 'sensor.t_netz'}

    def stellweg(self, name):
        return {'name': name, 'platz': 'waermepumpe', 'steller': self.st, 'normal': {'wort': 'normal', 'zusatz': {}, 'text': 'normal'},
                'schutz': [{'name': n, 'text': n} for n in SCHUTZ]}

    def nicht_scharf(self):
        return {}

    def ent(self, r):
        if r not in self.R:
            raise KeyError(r)
        return self.R[r]


def _geraet(sperren=True):
    G = {'anheben': [{'entity': 'climate.t_wp', 'plus': 3}, {'entity': 'water_heater.t_ww', 'wert': 55}]}
    if sperren:
        G['sperren'] = [{'entity': 'select.t_modus', 'wert': 'standby'}]
    return {'fassung': 'GERAET_V1', 'id': 'wp', 'stellweg': 'sg_ready', 'name': 'Waermepumpe', 'schalten': {'art': 'wp', 'griffe': G},
            'schutz': {'ablauf_s': 900, 'min_lauf_min': 30}}


def _welt(t):
    h = _Ha(t)
    h.setze('climate.t_wp', 'heat', temperature=21, min_temp=10, max_temp=30, target_temp_step=0.5, current_temperature=20.5)
    h.setze('water_heater.t_ww', 'heat_pump', temperature=48, min_temp=40, max_temp=60)
    h.setze('select.t_modus', 'auto', options=['auto', 'standby'])
    h.setze('sensor.t_netz', -800, unit_of_measurement='W')
    return h


def _absicht(pfad, t, wort, zusatz=None):
    ab = dt.datetime.fromtimestamp(t - (t % 900), dt.timezone.utc).astimezone()
    z = {'ab': rahmen.iso(ab), 'bis': rahmen.iso(ab + dt.timedelta(minutes=15)), 'wort': wort, 'zusatz': zusatz or {}, 'grund': {'text': 'test'}}
    a = {'fassung': rahmen.ABSICHT_FASSUNG, 'verteiler': 'TEST', 'stand': rahmen.iso(dt.datetime.fromtimestamp(t, dt.timezone.utc).astimezone()),
         'status': 'OK', 'plan_status': 'OK', 'stellwege': {'sg_ready': {'platz': 'waermepumpe', 'status': 'OK', 'zeilen': [z],
                                                                          'zusatz': {'startschranke_c': 30.0}}}}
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
    G, F = griffe(_geraet())
    chk('Griffe gueltig (%s)' % F, not F and sorted(G) == ['anheben', 'sperren'])
    chk('kann(): anheben, sperren', kann(_geraet()) == ['anheben', 'sperren'] and kann(_geraet(False)) == ['anheben'])
    gb = _geraet()
    gb['schalten']['griffe'] = {'sperren': [{'entity': 'select.t_modus', 'plus': 1}], 'xyz': [{'entity': 'number.t', 'wert': 1}]}
    G2, F2 = griffe(gb)
    chk('plus an select, unbekannter Griff, anheben fehlt -> drei Fehler (%s)' % F2, len(F2) == 3 and not G2 and any('Pflicht' in x for x in F2))
    gb['schalten']['griffe'] = {'anheben': [{'entity': 'climate.t_wp', 'plus': 3, 'wert': 24}]}
    chk('wert und plus zugleich -> Fehler', 'anheben' not in griffe(gb)[0])
    gb['schalten']['griffe'] = {'anheben': [{'entity': 'sensor.t', 'wert': 1}]}
    chk('sensor nicht stellbar -> Fehler', 'anheben' not in griffe(gb)[0])
    W = _welt(1e9)
    Wz = dict((e, W.zustand(e)) for e in W.z)
    Z, R, f = soll_werte(G, 'anheben', Wz, {})
    chk('anheben: climate 21 + 3 = 24, water_heater 55 (%s)' % Z, f is None and Z == {'climate.t_wp': 24.0, 'water_heater.t_ww': 55.0} and R == ['climate.t_wp', 'water_heater.t_ww'])
    chk('plus rechnet vom Grundwert (Merker 20), nicht vom Wert jetzt', soll_werte(G, 'anheben', Wz, {'climate.t_wp': 20.0})[0]['climate.t_wp'] == 23.0)
    Gs = {'anheben': [{'entity': 'climate.t_wp', 'plus': 1.2}]}
    chk('plus 1,2 bei Schritt 0,5 -> 1,0 (abgerundet) -> 22', soll_werte(Gs, 'anheben', Wz, {})[0] == {'climate.t_wp': 22.0})
    Gn = {'anheben': [{'entity': 'climate.t_wp', 'plus': -2.7}]}
    chk('plus -2,7 -> -2,5 (zum Grundwert hin) -> 18,5', soll_werte(Gn, 'anheben', Wz, {})[0] == {'climate.t_wp': 18.5})
    chk('fester Wert 40 ueber max_temp 30 -> abgelehnt', 'Maximum' in str(soll_werte({'anheben': [{'entity': 'climate.t_wp', 'wert': 40}]}, 'anheben', Wz, {})[2]))
    kurve = lambda st, plus, schritt=1, b=None: soll_werte({'sperren': [{'entity': 'number.k', 'plus': plus}]}, 'sperren', {'number.k': {'state': str(st), 'attributes': {'min': -5, 'max': 5, 'step': schritt}}}, b or {})
    chk('WP_GRENZE_V1: Heizkurve -5 bis 5 auf -1, minus 5 -> -5; auf 3, plus 3 -> 5; auf 0 -> -5', [kurve(-1, -5)[0], kurve(3, 3)[0], kurve(0, -5)[0]] == [{'number.k': -5.0}, {'number.k': 5.0}, {'number.k': -5.0}])
    chk('WP_GRENZE_V1: der Schritt der Entity gilt auch an der Grenze (0,5 -> 4,5 bzw. -4,5)', [kurve(0.5, 9, 2)[0], kurve(-0.5, -9, 2)[0]] == [{'number.k': 4.5}, {'number.k': -4.5}])
    chk('WP_GRENZE_V1: schon an der Grenze -> abgelehnt', 'Maximum' in str(kurve(5, 3)[2]) and 'Minimum' in str(kurve(-5, -5)[2]) and 'Maximum' in str(kurve(4.5, 3)[2]))
    chk('WP_GRENZE_V1: vom Grundwert gerechnet, nicht vom gesperrten Wert', kurve(-5, -5, b={'number.k': -1})[0] == {'number.k': -5.0})
    chk('plus 0,3 unter dem Schritt -> abgelehnt', 'Schritt' in str(soll_werte({'anheben': [{'entity': 'climate.t_wp', 'plus': 0.3}]}, 'anheben', Wz, {})[2]))
    chk('Option, die es nicht gibt -> abgelehnt', 'Option' in str(soll_werte({'sperren': [{'entity': 'select.t_modus', 'wert': 'aus'}]}, 'sperren', Wz, {})[2]))
    Wk = dict(Wz)
    Wk['sensor.t_netz'] = dict(Wk['sensor.t_netz'], state='0.5', attributes={'unit_of_measurement': 'kW'})
    chk('netz_w: 0,5 kW -> 500 W', netz_w(Wk, 'sensor.t_netz', 1, 1e9)[0] == 500.0)
    chk('netz_w: Faktor -1 kehrt um', netz_w(Wk, 'sensor.t_netz', -1, 1e9)[0] == -500.0)
    chk('netz_w: 700 s alt -> unlesbar', netz_w(Wk, 'sensor.t_netz', 1, 1e9 + 700)[0] is None)
    Wk['sensor.t_netz'] = dict(Wk['sensor.t_netz'], state='unavailable')
    chk('netz_w: unavailable -> unlesbar (nie 0)', netz_w(Wk, 'sensor.t_netz', 1, 1e9)[0] is None)
    chk('netz_w: Rolle fehlt -> unlesbar', netz_w(Wk, None, 1, 1e9)[0] is None)
    # --- Lauf ---
    tmp = tempfile.mkdtemp(prefix='wp_ha_')
    mo = os.path.join(tmp, 'motor')
    os.makedirs(os.path.join(mo, 'lauf'))
    os.environ[rahmen.MOTOR_ORDNER_ENV] = mo
    tr = os.path.join(tmp, 'treiber')
    ap = os.path.join(tmp, 'absicht.json')
    wj = os.path.join(tr, 'waechter.json')
    t0 = 1798714800.0 + 60
    h = _welt(t0)
    an = _Anlage()
    g = _geraet()
    os.makedirs(os.path.join(tr, 'sg_ready'))
    open(os.path.join(tr, 'sg_ready', rahmen.MARKER), 'w').close()
    tg_alt = (tg.motor_scharf_grund, tg.motor_sofort)
    tg.motor_scharf_grund = lambda n, wp=False: None
    tg.motor_sofort = lambda n, wp=False: False

    def frisch(wp=WAECHTER_WP, alt_s=0):
        rahmen.atomar(os.path.join(mo, 'lauf', 'zustand.json'), {'laeuft': True, 'um': rahmen.iso(dt.datetime.fromtimestamp(h.t, dt.timezone.utc).astimezone())})
        if wp is not False:
            rahmen.atomar(wj, dict({'fassung': 'WAERME_WAECHTER_V1', 'stand': rahmen.iso(dt.datetime.fromtimestamp(h.t - alt_s, dt.timezone.utc).astimezone())},
                                   **({'wp': wp} if wp else {})))

    def lauf_(wort=None, zusatz=None, scharf=True, geraet=None):
        if wort:
            _absicht(ap, h.t, wort, zusatz)
        dev = WpHaTeil(h, geraet or g, 'sg_ready', uhr=h.uhr, schlaf=h.schlaf, mono=h.uhr, motor_ordner=mo)
        e = lauf(geraet or g, h, scharf, tr, ap, dt.datetime.fromtimestamp(h.t, dt.timezone.utc).astimezone(), an, teil=dev)
        return e

    def T(eid):
        return h.z[eid]['attributes'].get('temperature') if eid.split('.')[0] in ak.SOLL_DOMAINS else h.z[eid]['state']
    try:
        frisch(wp=False)
        n = len(h.log)
        e = lauf_('frei')
        chk('frei ohne waechter.json -> ABGELEHNT, nichts gesendet (%s)' % e['status'], str(e['status']).startswith('ABGELEHNT') and 'Waechter' in e['status']
            and len(h.log) == n)
        frisch(wp='')
        chk('waechter.json ohne wp -> nein', not wp_waechter(tr, h.t)[0] and WAECHTER_WP in wp_waechter(tr, h.t)[1])
        frisch(alt_s=300)
        chk('waechter.json 300 s alt -> nein', not wp_waechter(tr, h.t)[0])
        frisch()
        chk('waechter frisch mit wp -> ja', wp_waechter(tr, h.t) == (True, None))
        h.setze('sensor.t_netz', 500, unit_of_measurement='W')
        e = lauf_('frei')
        chk('Start bei Netzbezug 500 W -> ABGELEHNT Start wartet (%s)' % e['status'], 'Start wartet' in str(e['status']) and len(h.log) == n)
        e = lauf_('frei', {'netz_erlaubt': True, 'anhebung': True})
        chk('netz_erlaubt: Start trotz Bezug (%s)' % e['status'], T('climate.t_wp') == 24.0)
        e = lauf_('normal')
        chk('normal waehrend Mindestlauf -> ABGELEHNT mit Uhrzeit (%s)' % e['status'], 'Mindestlauf' in str(e['status']) and T('climate.t_wp') == 24.0)
        h.alt['sensor.t_netz'] = 700
        e = lauf_('frei')
        chk('angehoben, Netzwert 700 s alt, ohne netz_erlaubt -> Stopp sofort (toter Wert) (%s)' % e['status'], T('climate.t_wp') == 21.0
            and 'stopp_bei_netzbezug' in ' '.join(e['meldungen']))
        h.alt.clear()
        h.setze('sensor.t_netz', -800, unit_of_measurement='W')
        e = lauf_('frei', {'schwelle_w': 1000})
        chk('schwelle_w 1000 bei 800 W Einspeisung -> Start wartet', 'Schwelle' in str(e['status']) and T('climate.t_wp') == 21.0)
        e = lauf_('frei', {'schwelle_w': 500})
        chk('Start aus Einspeisung: climate 24, water_heater 55 (%s)' % e['status'], str(e['status']).startswith('OK') and T('climate.t_wp') == 24.0
            and T('water_heater.t_ww') == 55.0)
        chk('Dienst set_temperature mit temperature', any(x[1] == 'set_temperature' and '"temperature": 24.0' in x[2] for x in h.log))
        chk('Kanal: art wp, kann, basis und stellt_hier (%s %s)' % (e.get('basis'), e.get('stellt_hier')), e.get('art') == 'wp' and e.get('kann') == ['anheben', 'sperren']
            and e.get('basis') == {'climate.t_wp': 21.0, 'water_heater.t_ww': 48.0} and e.get('stellt_hier') == {'climate.t_wp': 24.0, 'water_heater.t_ww': 55.0}
            and e.get('fassung_wp') == FASSUNG)
        kj = json.load(open(os.path.join(tr, 'sg_ready', 'kanal.json')))
        chk('kanal.json traegt art wp und basis', kj.get('art') == 'wp' and kj.get('basis') == e.get('basis'))
        n = len(h.log)
        e = lauf_('frei', {'schwelle_w': 500})
        chk('zweiter Lauf: steht, nichts gesendet; schwelle gilt nur beim Start', str(e['status']).startswith('OK: steht') and len(h.log) == n)
        h.setze('sensor.t_netz', 600, unit_of_measurement='W')
        h.schlaf(60)
        frisch()
        e = lauf_('frei')
        chk('Bezug 600 W seit 0 s -> haelt noch', T('climate.t_wp') == 24.0)
        h.schlaf(100)
        frisch()
        e = lauf_('frei')
        chk('Bezug seit 100 s (< 120 s) -> haelt noch', T('climate.t_wp') == 24.0)
        h.schlaf(30)
        frisch()
        e = lauf_('frei')
        chk('Bezug seit 130 s -> Stopp trotz Mindestlauf: Grundwerte 21/48 (%s)' % e['status'], T('climate.t_wp') == 21.0 and T('water_heater.t_ww') == 48.0
            and e.get('stellt_hier') == {})
        h.setze('sensor.t_netz', -900, unit_of_measurement='W')
        h.schlaf(60)
        frisch()
        e = lauf_('frei')
        chk('wieder Einspeisung -> neuer Start', T('climate.t_wp') == 24.0)
        for i in range(3):
            h.schlaf(500)
            frisch()
            e = lauf_('normal')
        chk('Mindestlauf 30 min: nach 25 min noch angehoben (%s)' % e['status'], T('climate.t_wp') == 24.0 and 'Mindestlauf' in str(e['status']))
        h.schlaf(400)
        frisch()
        e = lauf_('normal')
        chk('nach 31 min: normal -> Grundwerte (%s)' % e['status'], T('climate.t_wp') == 21.0 and T('water_heater.t_ww') == 48.0)
        e = lauf_('gesperrt')
        chk('gesperrt: Modus standby (%s)' % e['status'], T('select.t_modus') == 'standby' and T('climate.t_wp') == 21.0)
        e = lauf_('frei')
        chk('frei nach gesperrt: Modus zurueck auf auto, anheben (%s)' % e['status'], T('select.t_modus') == 'auto' and T('climate.t_wp') == 24.0)
        frisch(wp='')
        e = lauf_('frei')
        chk('FREI_NEIN_V1: angehoben, Waechter ohne wp -> Grundwerte, Status sagt es (%s)' % e['status'], T('climate.t_wp') == 21.0
            and str(e['status']).startswith('OK: Normalzustand -- frei nicht mehr stellbar'))
        e = lauf_('gesperrt')
        chk('gesperrt ohne Waechter -> Grundwerte, nie standby (%s)' % e['status'], T('select.t_modus') == 'auto')
        frisch()
        e = lauf_('frei', {'netz_erlaubt': True})
        chk('Vorlage: angehoben', T('climate.t_wp') == 24.0)
        rahmen.atomar(os.path.join(mo, 'lauf', 'zustand.json'), {'laeuft': False, 'um': rahmen.iso(dt.datetime.fromtimestamp(h.t, dt.timezone.utc).astimezone())})
        e = lauf_('normal')
        chk('Motor steht im Mindestlauf -> Grundwerte im Lauf selbst, Mindestlauf haelt nicht (%s)' % e['status'], T('climate.t_wp') == 21.0
            and str(e['status']).startswith('OK: Normalzustand -- Motor'))
        h.schlaf(2000)
        frisch()
        gb_ = rahmen.iso(dt.datetime.fromtimestamp(h.t + 600, dt.timezone.utc).astimezone())
        e = lauf_('frei', {'gilt_bis': gb_, 'netz_erlaubt': True})
        chk('gilt_bis in 10 min: angehoben', T('climate.t_wp') == 24.0)
        for i in range(4):
            h.schlaf(500)
            frisch()
            e = lauf_('frei', {'gilt_bis': gb_, 'netz_erlaubt': True})
            if i == 1:   # Zweitpruefer: nach 1000 s ist gilt_bis (600 s) vorbei, der Mindestlauf (30 min) noch nicht
                chk('gilt_bis vorbei, Mindestlauf haelt, kein Fehler (%s)' % e['status'], T('climate.t_wp') == 24.0 and str(e['status']).startswith('OK'))
        chk('gilt_bis vorbei und Mindestlauf um -> totmann_schalter: Grundwerte (%s)' % e['meldungen'][-1:], T('climate.t_wp') == 21.0
            and 'totmann_schalter' in ' '.join(e['meldungen']))
        h.schlaf(900)
        frisch()
        e = lauf_('frei', {'netz_erlaubt': True})
        h.z['climate.t_wp']['attributes']['temperature'] = 22.0
        n = len(h.log)
        e = lauf_('frei', {'netz_erlaubt': True})
        chk('Hand: 22 statt 24 -> PAUSE, nichts gesendet (%s)' % e['status'], str(e['status']).startswith('PAUSE') and len(h.log) == n)
        h.z['climate.t_wp']['attributes']['temperature'] = 21.0
        for i in range(4):   # die Handpause (900 s) in Laeufen je 240 s -- der Herzschlag des Warmwassers lebt weiter
            h.schlaf(240)
            frisch()
            e = lauf_('frei', {'netz_erlaubt': True})
        chk('nach der Handpause: anheben vom Grundwert des Menschen (21 + 3) (%s %s)' % (e['status'], T('climate.t_wp')), T('climate.t_wp') == 24.0)
        h.schlaf(60)
        frisch()
        e = lauf_('gesperrt', geraet=_geraet(False))
        chk('gesperrt ohne Griff sperren (Mindestlauf um? nein: 1 min) -> ABGELEHNT Mindestlauf (%s)' % e['status'], 'Mindestlauf' in str(e['status']))
        n = len(h.log)
        for i in range(4):
            h.schlaf(500)
            frisch()
            e = lauf_('gesperrt', geraet=_geraet(False))
        chk('gesperrt ohne Griff sperren -> Grundwerte, nicht abgelehnt, nie ein anderer Wert gesendet (%s)' % e['status'],
            str(e['status']).startswith('OK: Normalzustand -- gesperrt ohne Griff') and T('select.t_modus') == 'auto' and T('climate.t_wp') == 21.0
            and T('water_heater.t_ww') == 48.0 and all(json.loads(x[2]).get('temperature') in (21.0, 48.0) for x in h.log[n:]))
        # Zweitpruefer 20.12.: die Ausnahmen vom Mindestlauf und eine Entity in beiden Griffen
        h.schlaf(2000)
        frisch()
        e = lauf_('frei', {'netz_erlaubt': True})
        frisch(wp='')
        e = lauf_('normal')
        chk('Mindestlauf haelt nicht ohne Waechter: normal -> Grundwerte (%s)' % e['status'], T('climate.t_wp') == 21.0)
        g60 = _geraet()
        g60['schutz']['min_lauf_min'] = 60
        h.schlaf(2000)
        frisch()
        e = lauf_('frei', {'netz_erlaubt': True}, geraet=g60)
        h.schlaf(500)
        frisch()
        e = lauf_('normal', geraet=g60)
        chk('min_lauf_min 60 aus dem Geraet: nach 8 min ABGELEHNT bis zur Uhrzeit (%s)' % e['status'], 'Mindestlauf 60 min' in str(e['status']) and T('climate.t_wp') == 24.0)
        h.schlaf(1000)
        frisch()
        e = lauf_('normal', geraet=g60)
        chk('Laufluecke (Herzschlag abgelaufen) im Mindestlauf: normal -> Grundwerte, nicht abgelehnt (%s)' % e['status'], T('climate.t_wp') == 21.0 and 'ABGELEHNT' not in str(e['status']))
        gs = _geraet()
        gs['schalten']['griffe'] = {'anheben': [{'entity': 'climate.t_wp', 'plus': 3}], 'sperren': [{'entity': 'climate.t_wp', 'plus': -5}]}
        h.schlaf(2000)
        frisch()
        e = lauf_('gesperrt', geraet=gs)
        chk('eine Entity in beiden Griffen: gesperrt = 16 (%s)' % e['status'], T('climate.t_wp') == 16.0)
        h.setze('sensor.t_netz', 2500, unit_of_measurement='W')
        h.schlaf(60)
        frisch()
        e = lauf_('frei', geraet=gs)
        chk('ANGEHOBEN_GENAU_V1: gesperrter Wert ist keine Anhebung -> Start bei 2500 W Bezug wartet (%s)' % e['status'], 'Start wartet' in str(e['status'])
            and T('climate.t_wp') == 16.0)
        h.schlaf(60)
        frisch()
        e = lauf_('normal', geraet=gs)
        chk('ANGEHOBEN_GENAU_V1: normal nach gesperrt ohne Mindestlauf -> Grundwert 21 (%s)' % e['status'], T('climate.t_wp') == 21.0)
        dv = WpHaTeil(h, g, 'sg_ready', uhr=h.uhr, schlaf=h.schlaf, mono=h.uhr, motor_ordner=mo)

        def steht(gesch, setz, grund=45.0, ist=None, zu=None):
            dv.G = {'anheben': [dict(setz, entity='number.k')], 'sperren': [dict(zu or {'plus': -5}, entity='number.k')]}
            dv._werte = {'number.k': {'state': str(gesch if ist is None else ist), 'attributes': {'min': 20, 'max': 47, 'step': 1}}}
            return dv._angehoben({'g_akku': {'number.k': {'geschrieben': gesch, 'basis': grund}}})
        chk('WP_GRENZE_V1: gehoben bis 48, danach max 47 -> bleibt eine Anhebung (sonst griffe der Netz-Stopp nicht)', steht(48.0, {'plus': 5}) and steht(50.0, {'plus': 5}) and steht(41.0, {'plus': -5}))
        chk('WP_GRENZE_V1: gesperrter Wert, Grundwert, mehr als plus und Hand sind keine', not any([steht(40.0, {'plus': 5}), steht(45.0, {'plus': 5}), steht(51.0, {'plus': 5}), steht(48.0, {'plus': 5}, ist=49), steht(39.0, {'plus': -5}), steht(46.0, {'plus': -5})]))
        chk('ANGEHOBEN_GENAU_V1: gesperrt fest 40, Grundwert 38, plus 5 -> 40 ist gesperrt, 41 und 43 sind angehoben (auch andersherum und mit sperren plus)', not steht(40.0, {'plus': 5}, 38.0, zu={'wert': 40})
            and steht(41.0, {'plus': 5}, 38.0, zu={'wert': 40}) and steht(43.0, {'plus': 5}, 38.0, zu={'wert': 40}) and not steht(40.0, {'plus': -5}, 42.0, zu={'wert': 40})
            and not steht(40.0, {'plus': 5}, 38.0, zu={'plus': 2}) and steht(43.0, {'plus': 5}, 38.0, zu={'plus': 2}))
        chk('ANGEHOBEN_GENAU_V1: fester Wert von anheben', steht(46.0, {'wert': 46}) and not steht(40.0, {'wert': 46}))
        h.setze('sensor.t_netz', -800, unit_of_measurement='W')
        n = len(h.log)
        e = lauf_('frei', {'netz_erlaubt': True}, scharf=False)
        chk('ohne --scharf: Schatten, nichts gesendet', str(e['status']).startswith('SCHATTEN') and len(h.log) == n)
        an.st = 'eigen'
        e = lauf_('frei', {'netz_erlaubt': True})
        chk('Steller eigen (Kontakt): FREMD, nichts gesendet', str(e['status']).startswith('FREMD') and len(h.log) == n)
        an.st = 'ha_profil'
        gx = _geraet()
        gx['stellweg'] = 'hausakku'
        e = lauf(gx, h, True, tr, ap, dt.datetime.fromtimestamp(h.t, dt.timezone.utc).astimezone(), an)
        chk('Stellweg nicht sg_ready -> FEHLER, stellt nichts', str(e['status']).startswith('FEHLER') and len(h.log) == n)
        dev = WpHaTeil(h, g, 'sg_ready')
        chk('Faehigkeiten: frei/gesperrt/normal, Zusaetze wie SG-Ready', dev.faehigkeiten()['woerter'] == ['frei', 'gesperrt', 'normal']
            and 'schwelle_w' in dev.faehigkeiten()['zusaetze'] and 'startschranke_c' in dev.faehigkeiten()['auskunft'])
    finally:
        tg.motor_scharf_grund, tg.motor_sofort = tg_alt
        os.environ.pop(rahmen.MOTOR_ORDNER_ENV, None)
    print('%s SELBSTTEST: %d ok / %d FEHL' % (FASSUNG, ok[0], len(fehl)))
    return 0 if not fehl else 1


def mutanten():
    """jede Mutante muss mindestens einen Selbsttest-Fall kippen"""
    import subprocess
    quelle = open(os.path.abspath(__file__)).read()
    M = [('plus aufgerundet', 'k = math.floor(k + 1e-9) if k > 0 else math.ceil(k - 1e-9)', 'k = math.ceil(k - 1e-9) if k > 0 else math.floor(k + 1e-9)'),
         ('plus vom Wert jetzt', "            b = _zahl((basis or {}).get(eid))\n", "            b = None\n"),
         ('Kappen statt Ablehnen', "            return {}, [], '%s: %s ueber dem Maximum %s' % (eid, v, hi)", "            v = hi"),
         ('Anhebung an der alten Grenze', "(b < g <= b + k + TOL if k > 0 else b + k - TOL <= g < b)", "g == b + k"),
         ('gesperrter Wert als Anhebung', "(b < g <= b + k + TOL if k > 0 else b + k - TOL <= g < b)", "True"),
         ('gesperrter Wert zwischen Grundwert und plus', " and not _gleich(g, self._gesperrter_wert(s['entity'], b)):", ":"),
         ('Anhebung nach unten', "(b < g <= b + k + TOL if k > 0 else b + k - TOL <= g < b)", "b < g <= b + abs(k)"),
         ('fester Wert egal', "                    elif _gleich(m.get('geschrieben'), s.get('wert')):", "                    else:"),
         ('Grenze oben', "            if WP_GRENZE and k > 0 and hi", "            if False and hi"),
         ('Grenze unten', "            elif WP_GRENZE and k < 0 and lo", "            elif False and lo"),
         ('Schritt an der Grenze', "                k = math.floor((hi - b) / st + 1e-9)", "                k = (hi - b) / st"),
         ('Schritt an der unteren Grenze', "                k = math.ceil((lo - b) / st - 1e-9)", "                k = (lo - b) / st"),
         ('schon oben', "                if k <= 0:", "                if False:"),
         ('schon unten', "                if k >= 0:", "                if False:"),
         ('Netz-Stopp aus', "            if self._netz_faellig:\n                return True, self._netz_faellig", "            if False:\n                return True, self._netz_faellig"),
         ('Netz-Dauer 0', "                                      if t - seit >= STOPP_NETZ_DAUER_S else None)", "                                      if True else None)"),
         ('toter Netzwert gilt als 0', "            self._netz_faellig = 'Netzleistung nicht lesbar (%s) -- toter Wert gilt nie als 0' % gn", "            self._netz_faellig = None"),
         ('Netz-Alter egal', "    if alter > NETZ_MAX_ALTER_S:", "    if False:"),
         ('Start ohne Netz-Sperre', "            if not self._an and zusatz.get('netz_erlaubt') is not True:", "            if False:"),
         ('Mindestlauf aus', "                if rest > 0 and not (self._netz_faellig", "                if False and not (self._netz_faellig"),
         ('Mindestlauf schlaegt Netz-Stopp', "                if rest > 0 and not (self._netz_faellig or self._motor", "                if rest > 0 and not (self._motor"),
         ('Mindestlauf schlaegt Motor-Stopp', "not (self._netz_faellig or self._motor or self._abgelaufen", "not (self._netz_faellig or self._abgelaufen"),
         ('Waechter ohne wp', "        if d.get('wp') != WAECHTER_WP:", "        if False:"),
         ('Waechter alt', "        if not -60 <= a <= ak.WAECHTER_FRISCH_S:", "        if not -60 <= a:"),
         ('Waechter nie gefragt', "            wg = self._waechter_grund()\n            if wg:\n                return wg", "            wg = None\n            if wg:\n                return wg"),
         ('FREI_NEIN aus (Anhebung bleibt)', "            if f and self._an:\n                self._frei_nein = f\n                return None", "            if False:\n                return None"),
         ('sperren ohne Waechter', "wort == 'gesperrt' and 'sperren' in self.G and self._waechter_grund():", "wort == 'gesperrt' and False:"),
         ('gilt_bis aus', "            return True, 'Freigabe gilt_bis %s vorbei' % self._gilt_bis", "            return False, 'Freigabe gilt_bis %s vorbei' % self._gilt_bis"),
         ('gesperrt ohne Griff hebt an', "                    grund = grund_wert = 'gesperrt ohne Griff sperren", "                    Z, R, _f = soll_werte(self.G, 'anheben', self._werte, {})\n                    grund = grund_wert = 'gesperrt ohne Griff sperren"),
         ('Stellweg egal', "        if name != STELLWEG:", "        if False:"),
         ('angehoben ungenau (gesperrter Wert)', "                    if not ANGEHOBEN_GENAU:\n                        return True", "                    if True:\n                        return True"),
         ('Mindestlauf schlaegt fehlenden Waechter', "self._abgelaufen or self._waechter_grund()):", "self._abgelaufen):"),
         ('Mindestlauf schlaegt Laufluecke', "self._motor or self._abgelaufen or self._waechter_grund()", "self._motor or self._waechter_grund()"),
         ('gilt_bis schlaegt Mindestlauf', "            if rest > 0:\n                return False, 'gilt_bis vorbei", "            if False:\n                return False, 'gilt_bis vorbei"),
         ('min_lauf_min des Geraets egal', "            s = (ml if ml is not None and ml > 0 else MIN_LAUF_MIN_VORGABE) * 60.0", "            s = MIN_LAUF_MIN_VORGABE * 60.0"),
         ('Netz-Faktor ignoriert', "    return w * (faktor or 1), None", "    return w, None")]
    M = [('Kontrolle (unveraendert, darf nicht kippen)', "FASSUNG = 'WP_HA_V1'", "FASSUNG = 'WP_HA_V1'")] + M
    gekippt, kontrolle = 0, False
    kopf, rumpf = quelle.split('\n# ---------------- Selbsttest ----------------', 1)
    here = os.path.dirname(os.path.abspath(__file__))
    for n, a, b in M:
        if kopf.count(a) != 1:
            print('  FEHL Mutante %s: Stelle nicht eindeutig (%d)' % (n, kopf.count(a)))
            continue
        d = tempfile.mkdtemp(prefix='wp_mut_')
        os.makedirs(os.path.join(d, 'basis'))
        for f in os.listdir(here):
            if f.endswith('.py') and f != 'wp_ha.py':
                os.symlink(os.path.join(here, f), os.path.join(d, 'basis', f))
        open(os.path.join(d, 'basis', 'wp_ha.py'), 'w').write(kopf.replace(a, b) + '\n# ---------------- Selbsttest ----------------' + rumpf)
        r = subprocess.run([sys.executable, '-B', os.path.join(d, 'basis', 'wp_ha.py'), '--selbsttest'], capture_output=True, text=True, timeout=300)
        kipp = r.returncode != 0
        if a == b:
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
