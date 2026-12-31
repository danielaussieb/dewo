# -*- coding: ascii -*-
"""basis.treiber_entity -- TREIBER_ENTITY_V1 (01.12.2026, Nacht-Auftrag 8, Buendel e3312f; ENTITY_V1, HERZSCHLAG_V1, MOTOR_STOPP_V1, TAKT_SCHUTZ_V1,
TEST_SPERRE_V1, NICHT_SCHARF_FRISCH_V1): der generische Home-Assistant-Treiber fuer EINE Entity mit dem Steller ha_profil -- fuer Geraete fremder
Standorte, die evcc nicht stellt (Steckdose einer Warmwasser-WP, SG-Ready-Kontakt, Betriebsart, Sollwert). Laeuft im unveraenderten Rahmen
basis/treiber.py (Absicht, wer stellt, Dreifach-Sperre + nicht_scharf, Handvorrang, Faehigkeiten, Fehlerkanal) wie basis/treiber_ha.py.
Am Referenzstandort nirgends scharf: kein Marker, kein Takt, kein Katalog-Eintrag; der Referenzstandort stellt mit eigen.

Arten (aus der Domain der Entity): Schalter switch/input_boolean (Ziel "on"/"off", Dienste turn_on/turn_off), Zahl number/input_number (Ziel
eine Zahl oder "$wert" = zusatz.wert der Zeile; set_value, gegen min/max geprueft, auf step gerundet), Auswahl select/input_select (Ziel eine
Option; select_option; fehlt die Option in attributes.options: ABGELEHNT, nie ein Ersatz).
Beschreibung (das Ding; --ding DATEI.json oder Feld 'geraet' des Stellwegs): {"entity": "<domain.name>" | "rolle": "<Katalog-Schluessel>",
  "woerter": {"<wort>": <ziel>, ...}, "ablauf_s": 300, "min_lauf_s": 0, "min_pause_s": 300}. Der Normalzustand des Stellwegs (normal.wort) muss
  in woerter stehen und ein festes Ziel haben. Fehlt min_pause_s: MIN_PAUSE_S_VORGABE (Verdichterschutz 3-5 min, Recherche R 01.12.).
HERZSCHLAG_V1: jeder von uns gestellte und bestaetigte Wert ausser dem Normalwert traegt e_bis = jetzt + ablauf_s (Zustand, Kanal-Feld
  'ablauf'), je Lauf erneuert, solange er steht. Steht ein anderer als der Normalwert und ist e_bis vorbei (Laufluecke) oder fehlt (erster Lauf,
  fremd): pruefe() lehnt jedes Nicht-Normal-Wort ab; war der Wert unserer und ist e_bis vorbei, stellt die Nachsorge -- nur scharf hinter der
  Dreifach-Sperre, beim Schalter nach dem Mindestlauf -- den Normalwert, und dieselbe Zeile (ab) stellt danach nicht wieder (Zeilen-Sperre).
  Ohne frische Absicht stellt die Kette selbst den Normalzustand (Rahmen).
MOTOR_STOPP_V1: <motor>/lauf/zustand.json (basis.treiber.motor_ordner) fehlt, ist unlesbar, sagt laeuft false oder ist aelter als MOTOR_STILL_S
  (18 min wie SCHUTZ_AUSSEN_V1): kein Nicht-Normal-Wort; steht unser Wert, stellt die Nachsorge den Normalwert (Schalter: nach dem Mindestlauf).
  Geordnetes Beenden (SIGTERM, Ende von --dauer): Normalwert, nur wenn die Entity noch auf unserem Wert steht.
FREMD_V1 (Zweitpruefer e3312f, technisch entschieden): ein Wert, der weder der Normalwert ist noch von uns gesetzt und bestaetigt wurde (Hand,
  anderes System, erster Lauf), fasst der Treiber nie an -- auch nicht mit dem Normalzustand (pruefe: ABGELEHNT 'fremder Wert'); er stellt nur
  zurueck, was er selbst gesetzt hat (Kette, Nachsorge, Beenden). Widerlegt, wenn ein Standort den Grundzustand auch gegen eine fremde Hand
  braucht -- dann ein eigener Kennwert. Eine liegengebliebene eigene Sendung (e_verlangt, z. B. nach einem Absturz) gilt als eigen mit dem
  Ablauf ab IHRER Sendung, nicht ab dem Lesen (KANN-5).
TAKT_SCHUTZ_V1 (nur Schalter): ein von uns gestartetes 'on' haelt min_lauf_s (ein Aus davor: ABGELEHNT mit Uhrzeit); nach einem 'off'
  (unser oder gesehen, HA last_changed) startet 'on' erst nach min_pause_s (ABGELEHNT mit Uhrzeit). Hand bleibt Hand (Rahmen: PAUSE).
TEST_SPERRE_V1 (wie die Manager, Vertrag mit werkzeug/stellweg_test_ha.py): gilt <ordner>/<stellweg>/test.json, liest der Treiber nur und stellt
  nichts (STOPP 'TEST: ...').
NICHT_SCHARF_FRISCH_V1: die Schleife liest den Standort je Lauf neu (basis.anlage.neu_laden) -- nicht_scharf und der Steller gelten im naechsten Lauf.
Aufruf:
  python3 -B ~/basis/treiber_entity.py --selbsttest                (HA-Attrappe, feste Uhr, ohne Netz, nur ein Temp-Ordner)
  python3 -B ~/basis/treiber_entity.py --stellweg NAME --ding DATEI.json [--scharf] [--einmal] [--takt S] [--dauer S] [--ordner DIR]
          [--absicht DATEI] [--wer-stellt DATEI.json (nur ohne --scharf)]
    HA-Zugang aus ~/.wp_env (basis.zugang). Scharf nur mit --scharf UND Marker <ordner>/<stellweg>/SCHARF_OK UND Steller ha_profil am Standort
    UND nicht in nicht_scharf; sonst Schatten. Kein Cron, kein Marker in diesem Buendel.
"""
import datetime as dt
import json
import math
import os
import signal
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from basis import treiber as rahmen   # noqa: E402

FASSUNG = 'TREIBER_ENTITY_V1'
STELLER = 'ha_profil'
TAKT_S = 60.0
HTTP_TIMEOUT_S = 8.0
ZURUECK_WARTE_S = 10.0
ABLAUF_S_VORGABE = 300.0
MIN_LAUF_S_VORGABE = 0.0
MIN_PAUSE_S_VORGABE = 300.0
MOTOR_NEUSTART_S = 300.0   # MOTOR_NEUSTART_V1: so lange nach einem geordneten Stopp gilt er nicht als weg (die App wird getauscht oder neu gestartet); ein wartendes Geraet an der Steckdose liefe sonst zu frueh an
MOTOR_STILL_S = 1080.0
ARTEN = {'switch': 'schalter', 'input_boolean': 'schalter', 'number': 'zahl', 'input_number': 'zahl', 'select': 'auswahl', 'input_select': 'auswahl'}
WERT = '$wert'

TEST_SPERRE = True   # TEST_SPERRE_V1: waehrend eines Stellweg-Tests (werkzeug/stellweg_test_ha.py) stellt dieser Treiber nichts
TEST_SPERRE_MAX_MIN = 15   # TEST_SPERRE_V1: so weit darf bis hoechstens voraus liegen
TEST_SPERRE_FASSUNG = 'STELLWEG_TEST_V1'   # TEST_SPERRE_V1: die Fassung der Datei ~/treiber/<stellweg>/test.json


def test_sperre_wort(v):   # TEST_SPERRE_V1
    return ''.join(c_ for c_ in str(v) if c_.isascii() and (c_.isalnum() or c_ == '_'))[:20] or '-'   # TEST_SPERRE_V1


def test_sperre(stellweg, ordner, jetzt=None):   # TEST_SPERRE_V1
    # TEST_SPERRE_V1: -> (gilt, text) wie in den Managern (ecoflow_ost_manager.py v3.20): (True, 'TEST: Stellweg-Test laeuft bis HH:MM -- nichts
    # gestellt') | (False, None) ohne Datei | (False, 'Test-Datei ignoriert: <grund>'). Wirft nie.
    pfad = os.path.join(ordner, 'test.json')   # TEST_SPERRE_V1
    try:   # TEST_SPERRE_V1
        if not os.path.lexists(pfad):   # TEST_SPERRE_V1
            return False, None   # TEST_SPERRE_V1
        with open(pfad) as f_:   # TEST_SPERRE_V1
            t_ = json.load(f_)   # TEST_SPERRE_V1
        if not isinstance(t_, dict):   # TEST_SPERRE_V1
            return False, 'Test-Datei ignoriert: kein Objekt'   # TEST_SPERRE_V1
        if t_.get('fassung') != TEST_SPERRE_FASSUNG:   # TEST_SPERRE_V1
            return False, 'Test-Datei ignoriert: fremde Fassung (%s)' % test_sperre_wort(t_.get('fassung'))   # TEST_SPERRE_V1
        if t_.get('stellweg') != stellweg:   # TEST_SPERRE_V1
            return False, 'Test-Datei ignoriert: falscher Stellweg (%s)' % test_sperre_wort(t_.get('stellweg'))   # TEST_SPERRE_V1
        if not isinstance(t_.get('bis'), str):   # TEST_SPERRE_V1
            return False, 'Test-Datei ignoriert: bis fehlt oder ist kein Text'   # TEST_SPERRE_V1
        bis_ = dt.datetime.fromisoformat(t_['bis'])   # TEST_SPERRE_V1
        if bis_.tzinfo is None or bis_.utcoffset() is None:   # TEST_SPERRE_V1
            return False, 'Test-Datei ignoriert: bis ohne Zeitzone'   # TEST_SPERRE_V1
        rest_s = (bis_ - (jetzt or dt.datetime.now(dt.timezone.utc))).total_seconds()   # TEST_SPERRE_V1
        hm_ = bis_.astimezone().strftime('%H:%M')   # TEST_SPERRE_V1
        if rest_s <= 0:   # TEST_SPERRE_V1
            return False, 'Test-Datei ignoriert: abgelaufen (bis %s)' % hm_   # TEST_SPERRE_V1
        if rest_s > TEST_SPERRE_MAX_MIN * 60:   # TEST_SPERRE_V1
            return False, 'Test-Datei ignoriert: bis %s liegt mehr als %d min voraus' % (hm_, TEST_SPERRE_MAX_MIN)   # TEST_SPERRE_V1
        return True, 'TEST: Stellweg-Test laeuft bis %s -- nichts gestellt' % hm_   # TEST_SPERRE_V1
    except Exception as e_:   # TEST_SPERRE_V1
        return False, 'Test-Datei ignoriert: unlesbar (%s)' % type(e_).__name__   # TEST_SPERRE_V1


def _zahl(v):
    if isinstance(v, bool):
        return None
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def _hhmm(w):
    return dt.datetime.fromtimestamp(w, dt.timezone.utc).astimezone().strftime('%H:%M:%S')


def beschreibung_pruefen(b, normal_wort=None):
    """-> (beschreibung mit Vorgaben, None) oder (None, Grund). Prueft nur die Form; ob die Ziele zur Entity passen, prueft lesen()."""
    if not isinstance(b, dict):
        return None, 'Beschreibung: kein Objekt'
    e, r = b.get('entity'), b.get('rolle')
    if (e is None) == (r is None):
        return None, 'Beschreibung: genau eines von entity und rolle'
    if e is not None and (not isinstance(e, str) or e.split('.', 1)[0] not in ARTEN or '.' not in e):
        return None, 'Beschreibung: entity %r ist keine stellbare Entity (%s)' % (e, ', '.join(sorted(ARTEN)))
    if r is not None and (not isinstance(r, str) or not r.strip()):
        return None, 'Beschreibung: rolle %r' % (r,)
    w = b.get('woerter')
    if not isinstance(w, dict) or not w or any(not isinstance(k, str) or not k for k in w):
        return None, 'Beschreibung: woerter fehlt oder kaputt'
    for k, z in w.items():
        if isinstance(z, bool) or not (isinstance(z, str) and z) and _zahl(z) is None:
            return None, 'Beschreibung: Ziel von %s ist weder Text noch Zahl (%r)' % (k, z)
    aus = dict(b)
    for k, v in (('ablauf_s', ABLAUF_S_VORGABE), ('min_lauf_s', MIN_LAUF_S_VORGABE), ('min_pause_s', MIN_PAUSE_S_VORGABE)):
        x = b.get(k, v)
        if _zahl(x) is None or x < 0 or (k == 'ablauf_s' and not 30 <= x <= 3600):
            return None, 'Beschreibung: %s=%r (%s)' % (k, x, '30..3600 s' if k == 'ablauf_s' else '>= 0 s')
        aus[k] = float(x)
    if normal_wort is not None:
        if normal_wort not in w:
            return None, 'Beschreibung: das Normal-Wort %s fehlt in woerter' % normal_wort
        if w[normal_wort] == WERT:
            return None, 'Beschreibung: das Normal-Wort %s braucht ein festes Ziel' % normal_wort
    return aus, None


def motor_grund(jetzt_s, ordner=None):
    """MOTOR_STOPP_V1: -> None (der Motor laeuft) oder der Grund, warum er als gestoppt gilt. Wirft nie."""
    p = os.path.join(ordner or rahmen.motor_ordner(), 'lauf', 'zustand.json')
    try:
        with open(p, encoding='utf-8') as f:
            z = json.load(f)
    except FileNotFoundError:
        return 'Motor-Zustand fehlt'
    except Exception as e:
        return 'Motor-Zustand unlesbar (%s)' % type(e).__name__
    if not isinstance(z, dict):
        return 'Motor-Zustand kein Objekt'
    try:
        u = rahmen.parse_iso(z.get('um')).timestamp()
    except Exception:
        u = None
    if z.get('laeuft') is not True:
        if z.get('status') == 'GESTOPPT' and u is not None and 0 <= jetzt_s - u <= MOTOR_NEUSTART_S:   # MOTOR_NEUSTART_V1
            return None
        return 'Motor gestoppt (%s)' % str(z.get('status'))[:30]
    if u is None:
        return 'Motor-Zustand ohne Zeitstempel'
    if jetzt_s - u > MOTOR_STILL_S:
        return 'Motor schweigt seit %.0f min' % ((jetzt_s - u) / 60.0)
    return None


class EntityGeraet(object):
    """Geraeteteil fuer den Rahmen; ha: zustand(eid) -> dict|None, dienst(domain, dienst, daten)"""
    treiber = STELLER

    def __init__(self, ha, beschreibung, name, uhr=None, schlaf=None, mono=None, anlage_mod=None, motor_ordner=None):
        self.ha, self.b0, self.name = ha, beschreibung, name
        self.uhr, self.schlaf, self.mono = uhr or time.time, schlaf or time.sleep, mono or time.monotonic
        self.anlage_mod, self.motor_ordner = anlage_mod, motor_ordner
        self.sperre_name = 'ha_entity_' + rahmen._sauber_name(name)
        self.ablage = None
        self._zeile = None
        self._ende = None
        self._b = None
        self._reset()

    def _reset(self):
        self._lesen_ok, self._eid, self._art, self._wert, self._attr = False, None, None, None, {}
        self._bis_vorher, self._motor, self._z, self._notiz = None, None, {}, []

    # --- Hilfen ---
    def speichern(self):
        """vom Rahmen ersetzt"""

    def zeitgrenze(self, s):
        self._ende = None if s is None else self.mono() + s

    def _frist(self):
        if self._ende is not None and self.mono() >= self._ende:
            raise TimeoutError('Gesamt-Zeitgrenze des Laufs erreicht')

    def _warte(self, s):
        if self._ende is not None and self.mono() + s > self._ende:
            raise TimeoutError('Gesamt-Zeitgrenze des Laufs erreicht (Warten %.1f s)' % s)
        self.schlaf(s)

    def beschreibung(self):
        b = self.b0() if callable(self.b0) else self.b0
        b2, g = beschreibung_pruefen(b, None)
        if b2 is None:
            raise ValueError(g)
        self._b = b2
        return b2

    def _normal_holen(self):
        """das Normal-Wort des Stellwegs (gereicht oder Standort); None, wenn er nicht lesbar ist (dann stellt der Rahmen ohnehin nichts)"""
        try:
            sw, _g = rahmen.stellweg_holen(self.name, getattr(self, '_gereicht', None), self.anlage_mod)
        except Exception:
            sw = None
        self._normal_wort = (sw or {}).get('normal', {}).get('wort') if sw else getattr(self, '_normal_wort_vorgabe', None)
        return self._normal_wort

    def _entity(self, b):
        if b.get('entity'):
            return b['entity']
        a = self.anlage_mod
        if a is None:
            from basis import anlage as a
        return a.ent(b['rolle'])

    def _gleich(self, a, b):
        if self._art == 'zahl':
            x, y = _zahl(a), _zahl(b)
            if x is None or y is None:
                return False
            st = _zahl(self._attr.get('step'))
            return abs(x - y) <= max(1e-6, (st or 0) / 2.0 - 1e-9)
        return a is not None and str(a) == str(b)

    def _normal_ziel(self):
        return self._b['woerter'].get(getattr(self, '_normal_wort', None)) if getattr(self, '_normal_wort', None) else None

    def ziel_fuer(self, wort, zusatz):
        """-> (ziel, None) oder (None, Grund)"""
        z = self._b['woerter'].get(wort)
        if z is None:
            return None, 'Wort %s kennt diese Entity nicht (kann: %s)' % (wort, ', '.join(sorted(self._b['woerter'])))
        if self._art == 'schalter':
            return (z, None) if z in ('on', 'off') else (None, 'Ziel %r ist kein on/off' % (z,))
        if self._art == 'auswahl':
            opt = self._attr.get('options') or []
            if not isinstance(z, str) or z == WERT:
                return None, 'Ziel %r ist keine Option' % (z,)
            return (z, None) if z in opt else (None, 'Option %s fehlt in der Auswahl der Entity (nie ein Ersatz)' % z)
        if z == WERT:
            v = _zahl((zusatz or {}).get('wert'))
            if v is None:
                return None, 'Zusatz wert fehlt oder ist keine Zahl (%r)' % ((zusatz or {}).get('wert'),)
        else:
            v = _zahl(z)
            if v is None:
                return None, 'Ziel %r ist keine Zahl' % (z,)
        st = _zahl(self._attr.get('step'))
        mi, ma = _zahl(self._attr.get('min')), _zahl(self._attr.get('max'))
        if mi is None or ma is None:
            return None, 'Entity ohne min/max -- nicht stellbar'
        if st:
            v = round(mi + round((v - mi) / st) * st, 6)
        if v < mi - 1e-9 or v > ma + 1e-9:
            return None, 'Wert %s ausserhalb %s..%s' % (v, mi, ma)
        return v, None

    # --- Schnittstelle des Rahmens ---
    def faehigkeiten(self):
        w = (self._b or {}).get('woerter') or {}
        return {'woerter': sorted(w), 'zusaetze': ['wert'] if WERT in w.values() else [], 'auskunft': [], 'nicht_verfuegbar': []}

    def schutz(self):
        """die Schutzregeln, die ein Katalog fuer einen solchen Stellweg nennen kann -- sie wirken im Geraet (pruefe/Nachsorge), der Rahmen
        bekommt sie als bekannt (sonst gaelte jede als unbekannt = immer Normalzustand)"""
        im = lambda soll, lage: (False, 'im Geraet (pruefe/Nachsorge)')   # noqa: E731
        return {'mindestlauf': im, 'mindestpause': im, 'totmann_schalter': im, 'herzschlag': im}

    def lesen(self, zustand):
        self._reset()
        self._z = zustand
        t = self.uhr()
        try:
            b = self.beschreibung()
            eid = self._eid = self._entity(b)
        except Exception as e:
            return {'ok': False, 'fehler': 'Beschreibung/Standort: %s' % rahmen.fehler_text(e, 140)}
        self._normal_holen()
        if self._normal_wort is not None and (self._normal_wort not in b['woerter'] or b['woerter'][self._normal_wort] == WERT):
            return {'ok': True, 'wort': None, 'roh': {'entity': eid}, 'zweiter': None, 'hand': None, 'frist_tot': None, 'stellbar': False,
                    'grund': 'Normal-Wort %s ohne festes Ziel in der Beschreibung' % self._normal_wort, 'hinweise': []}
        if TEST_SPERRE and self.ablage:
            gilt, text = test_sperre(self.name, self.ablage, dt.datetime.fromtimestamp(t, dt.timezone.utc))   # TEST_SPERRE_V1 (Uhr des Treibers)
            if gilt:
                self._lesen_ok = False
                return {'ok': True, 'wort': None, 'roh': {'entity': eid, 'test': text}, 'zweiter': None, 'hand': None, 'frist_tot': None,
                        'stellbar': False, 'grund': text, 'hinweise': []}
        dom = eid.split('.', 1)[0]
        self._art = ARTEN.get(dom)
        try:
            self._frist()
            z = self.ha.zustand(eid)
        except Exception as e:
            return {'ok': False, 'fehler': 'HA: %s' % rahmen.fehler_text(e, 140)}
        if not isinstance(z, dict):
            return {'ok': False, 'fehler': 'Entity %s fehlt in HA' % eid}
        st = z.get('state')
        if st in (None, 'unavailable', 'unknown'):
            return {'ok': False, 'fehler': 'Entity %s steht auf %s' % (eid, st)}
        self._attr = z.get('attributes') if isinstance(z.get('attributes'), dict) else {}
        if self._art is None:
            return {'ok': True, 'wort': None, 'roh': {'entity': eid}, 'zweiter': None, 'hand': None, 'frist_tot': None, 'stellbar': False,
                    'grund': 'Domain %s nicht stellbar' % dom, 'hinweise': []}
        if self._art == 'schalter':
            if st not in ('on', 'off'):
                return {'ok': False, 'fehler': 'Schalter %s steht auf %s' % (eid, str(st)[:20])}
            wert = st
        elif self._art == 'zahl':
            wert = _zahl(st)
            if wert is None:
                return {'ok': False, 'fehler': 'Zahl %s steht auf %s' % (eid, str(st)[:20])}
        else:
            if not isinstance(self._attr.get('options'), list):
                return {'ok': False, 'fehler': 'Auswahl %s ohne Optionsliste' % eid}
            wert = st
        self._wert = wert
        nz = self._normal_ziel()
        if nz is not None and self._art != 'auswahl':
            _n, gn = self.ziel_fuer(self._normal_wort, {})
            if gn:
                return {'ok': True, 'wort': None, 'roh': {'entity': eid}, 'zweiter': None, 'hand': None, 'frist_tot': None, 'stellbar': False,
                        'grund': 'Normalwert nicht stellbar: %s' % gn, 'hinweise': []}
        hinweise = []
        v, g = zustand.get('e_verlangt'), zustand.get('e_geschrieben')
        if v is not None and self._gleich(wert, v) and (g is None or not self._gleich(g, v)):   # VERLANGT_V1 wie treiber_ha: spaet bestaetigt
            self._bestaetigen(zustand, v, zustand.get('e_verlangt_wand', t), _zahl(zustand.get('e_verlangt_wand')))   # FREMD_V1/KANN-5: Ablauf ab der Sendung
            g = v
            hinweise.append('eigene Sendung %s bestaetigt (spaet oder ohne gesicherten Zustand)' % v)
        hand = None
        if g is not None and not self._gleich(wert, g):
            hand = 'Entity steht auf %s, zuletzt geschrieben %s' % (wert, g)
            for k in ('e_geschrieben', 'e_verlangt', 'e_verlangt_wand', 'e_bis', 'e_lauf_start'):
                zustand.pop(k, None)
            g = None
        elif v is not None and not self._gleich(wert, v):
            hinweise.append('Befehl %s noch nicht angekommen (Entity %s) -- keine Hand, wird wiederholt' % (v, wert))
        unser_nicht_normal = g is not None and self._gleich(wert, g) and nz is not None and not self._gleich(wert, nz)   # HERZSCHLAG_V1
        self._bis_vorher = _zahl(zustand.get('e_bis'))
        if unser_nicht_normal:
            if self._bis_vorher is not None and self._bis_vorher >= t:
                zustand['e_bis'] = t + self._b['ablauf_s']   # HERZSCHLAG_V1: je Lauf erneuert, solange unser Wert steht und der Ablauf nicht vorbei ist
        else:
            zustand.pop('e_bis', None)
        if self._art == 'schalter':   # TAKT_SCHUTZ_V1
            if wert == 'off':
                zustand.pop('e_lauf_start', None)
                if _zahl(zustand.get('e_aus_seit')) is None:
                    try:
                        zustand['e_aus_seit'] = rahmen.parse_iso(z.get('last_changed')).timestamp()
                    except Exception:
                        zustand['e_aus_seit'] = t
            else:
                zustand.pop('e_aus_seit', None)
        self._motor = motor_grund(t, self.motor_ordner)   # MOTOR_STOPP_V1
        kanon = self._normal_wort if nz is not None and self._gleich(wert, nz) else None
        for k in sorted(self._b['woerter']):
            zz = self._b['woerter'][k]
            if kanon is None and zz != WERT and self._gleich(wert, zz):
                kanon = k
        zl = (zustand.get('zuletzt') or {})
        if hand or not zl.get('wort'):
            wort = kanon or 'wert=%s' % wert
        else:
            zz, _g2 = self.ziel_fuer(zl['wort'], zl.get('zusatz') or {}) if zl['wort'] in self._b['woerter'] else (None, 'x')
            wort = zl['wort'] if zz is not None and self._gleich(wert, zz) else None
        self._lesen_ok = True
        roh = {'entity': eid, 'art': self._art, 'wert': wert, 'verlangt': zustand.get('e_verlangt'), 'geschrieben': zustand.get('e_geschrieben'),
               'bis': zustand.get('e_bis'), 'bis_vorher': self._bis_vorher, 'motor': self._motor, 'lauf_start': zustand.get('e_lauf_start'),
               'aus_seit': zustand.get('e_aus_seit')}
        return {'ok': True, 'wort': wort, 'roh': roh, 'zweiter': None, 'hand': hand, 'frist_tot': None, 'stellbar': True, 'grund': None,
                'hinweise': hinweise}

    def _ablauf_faellig(self):   # HERZSCHLAG_V1
        nz = self._normal_ziel()
        if nz is None or self._gleich(self._wert, nz):
            return None
        if self._bis_vorher is None:
            return 'Wert %s ohne Ablaufzeit des Treibers (erster Lauf oder fremd)' % self._wert
        if self._bis_vorher < self.uhr():
            return 'Ablaufzeit %s vorbei (Laufluecke des Treibers)' % _hhmm(self._bis_vorher)
        return None

    def _lauf_rest(self):   # TAKT_SCHUTZ_V1
        ls = _zahl(self._z.get('e_lauf_start'))
        if self._art != 'schalter' or self._wert != 'on' or ls is None:
            return 0.0
        return max(0.0, ls + self._b['min_lauf_s'] - self.uhr())

    def _pause_rest(self):   # TAKT_SCHUTZ_V1
        a = _zahl(self._z.get('e_aus_seit'))
        if self._art != 'schalter' or self._wert != 'off' or a is None:
            return 0.0
        return max(0.0, a + self._b['min_pause_s'] - self.uhr())

    def _fremd(self):   # FREMD_V1
        nz = self._normal_ziel()
        if nz is None or self._gleich(self._wert, nz):
            return None
        g = self._z.get('e_geschrieben')
        if g is not None and self._gleich(self._wert, g):
            return None
        return 'fremder Wert %s (nicht vom Treiber gesetzt) -- der Treiber fasst ihn nicht an' % self._wert

    def pruefe(self, wort, zusatz):
        ziel, g = self.ziel_fuer(wort, zusatz)
        if g:
            return g
        fr = self._fremd()   # FREMD_V1: auch nicht mit dem Normalzustand
        if fr:
            return fr
        nz = self._normal_ziel()
        if nz is None or not self._gleich(ziel, nz):
            if self._motor:   # MOTOR_STOPP_V1
                return '%s -- nur der Normalzustand' % self._motor
            fa = self._ablauf_faellig()   # HERZSCHLAG_V1
            if fa:
                return 'Herzschlag: %s -- zurueck auf den Normalwert' % fa
            if self._zeile is not None and self._zeile == self._z.get('e_sperr_zeile'):   # HERZSCHLAG_V1: Zeilen-Sperre
                return 'die Zeile ab %s hat der Ablauf schon beendet -- kein neuer Wert aus derselben Zeile' % self._zeile
        if self._art == 'schalter':   # TAKT_SCHUTZ_V1
            if ziel == 'off' and self._wert == 'on':
                r = self._lauf_rest()
                if r > 0:
                    return 'Mindestlauf: aus erst ab %s (Mindestlauf %.0f s)' % (_hhmm(self.uhr() + r), self._b['min_lauf_s'])
            if ziel == 'on' and self._wert == 'off':
                r = self._pause_rest()
                if r > 0:
                    return 'Mindestpause: an erst ab %s (Mindestpause %.0f s)' % (_hhmm(self.uhr() + r), self._b['min_pause_s'])
        return None

    def abweichung(self, soll, ist, zustand):
        ziel, _g = self.ziel_fuer(soll['wort'], soll.get('zusatz') or {})
        abw = ziel is None or not self._gleich(self._wert, ziel)
        if zustand.get('e_verlangt') is not None and (not abw or not self._gleich(zustand['e_verlangt'], ziel)):   # VERLANGT_REST_V1
            zustand.pop('e_verlangt', None)
            zustand.pop('e_verlangt_wand', None)
        return abw

    def _verlangen(self, zustand, ziel):
        zustand['e_verlangt'] = ziel
        zustand['e_verlangt_wand'] = self.uhr()

    def _dienst(self, ziel, gesendet):
        self._frist()
        dom = self._eid.split('.', 1)[0]
        if self._art == 'schalter':
            dienst, daten = 'turn_' + ziel, {'entity_id': self._eid}
        elif self._art == 'zahl':
            dienst, daten = 'set_value', {'entity_id': self._eid, 'value': ziel}
        else:
            dienst, daten = 'select_option', {'entity_id': self._eid, 'option': ziel}
        t0 = self.mono()
        a = self.ha.dienst(dom, dienst, daten)
        gesendet.append({'dienst': '%s.%s' % (dom, dienst), 'daten': dict(daten), 'antwort': str(a or '')[:60], 'dauer_s': round(self.mono() - t0, 2)})

    def schreiben(self, soll, ist, zustand):
        ziel, g = self.ziel_fuer(soll['wort'], soll.get('zusatz') or {})
        if g:
            return {'ok': False, 'fehler': g, 'gesendet': []}
        gesendet = []
        self._verlangen(zustand, ziel)
        self.speichern()
        self._dienst(ziel, gesendet)
        return {'ok': True, 'gesendet': gesendet}

    def _bestaetigen(self, zustand, ziel, wand=None, bis_ab=None):
        t = self.uhr()
        zustand['e_geschrieben'] = ziel
        nz = self._normal_ziel()
        if nz is not None and not self._gleich(ziel, nz):
            zustand['e_bis'] = (t if bis_ab is None else min(t, bis_ab)) + self._b['ablauf_s']   # HERZSCHLAG_V1 (KANN-5: spaete Bestaetigung ab der Sendung)
            self._bis_vorher = zustand['e_bis']
        else:
            zustand.pop('e_bis', None)
        if self._art == 'schalter':   # TAKT_SCHUTZ_V1
            if ziel == 'on':
                zustand['e_lauf_start'] = wand if wand is not None else zustand.get('e_verlangt_wand', t)
                zustand.pop('e_aus_seit', None)
            else:
                zustand['e_aus_seit'] = t
                zustand.pop('e_lauf_start', None)

    def _warte_auf(self, ziel):
        t0 = self.mono()
        while True:
            self._frist()
            z = self.ha.zustand(self._eid)
            st = z.get('state') if isinstance(z, dict) else None
            w = _zahl(st) if self._art == 'zahl' else st
            if self._gleich(w, ziel):
                return True, w, self.mono() - t0
            if self.mono() - t0 >= ZURUECK_WARTE_S:
                return False, w, self.mono() - t0
            self._warte(0.5)

    def zuruecklesen(self, soll, zustand):
        ziel, _g = self.ziel_fuer(soll['wort'], soll.get('zusatz') or {})
        ok, w, dauer = self._warte_auf(ziel)
        if not ok:
            return {'ok': False, 'fehler': 'Entity %s steht nach %.0f s auf %s statt %s -- wird wiederholt' % (self._eid, dauer, w, ziel)}
        self._wert = w
        self._bestaetigen(zustand, ziel)
        return {'ok': True, 'hinweise': ['Entity %s auf %s nach %.1f s' % (self._eid, ziel, dauer)]}

    def nachsorge(self, name, erg, d, ordner):
        """HERZSCHLAG_V1/MOTOR_STOPP_V1: endet die Kette nicht mit OK und steht UNSER Nicht-Normal-Wert bei vorbeiem Ablauf oder gestopptem Motor,
        stellt der Treiber -- nur scharf hinter der Dreifach-Sperre, Schalter nach dem Mindestlauf -- den Normalwert. -> erg (Kanal neu)"""
        st_ = str(erg.get('status'))
        nz = self._normal_ziel()
        sp_ = erg.get('sperre') or {}
        ns = sp_.get('nicht_scharf')   # NICHT_SCHARF_FRISCH_V1: sperrt NUR nicht_scharf, nimmt der Treiber seinen eigenen Wert zurueck
        darf = erg.get('betrieb') == 'scharf' or bool(ns and sp_.get('scharf_aufruf') and sp_.get('marker') and sp_.get('steller_passt'))
        if (not self._lesen_ok or (st_.startswith('OK') and not ns) or not darf or erg.get('steller') != STELLER or nz is None
                or not os.path.exists(os.path.join(d, rahmen.MARKER))):
            return erg
        g = self._z.get('e_geschrieben')
        if g is None or not self._gleich(self._wert, g) or self._gleich(self._wert, nz):
            return erg
        t = self.uhr()
        if ns:
            grund, sperr = 'nicht scharf: %s' % ns, False
        elif self._motor:
            grund, sperr = 'Motor-Stopp: %s' % self._motor, False
        elif self._bis_vorher is not None and self._bis_vorher < t:
            grund, sperr = 'Herzschlag: Ablaufzeit %s vorbei' % _hhmm(self._bis_vorher), True
        else:
            return erg
        r = self._lauf_rest()
        if r > 0:
            erg['meldungen'].append('Schutz nach dem Lauf faellig (%s), Mindestlauf haelt bis %s' % (grund, _hhmm(t + r)))
            rahmen._kanal(d, erg)
            return erg
        sp = rahmen.Sperre(os.path.join(ordner, 'sperre_%s.lock' % rahmen._sauber_name(self.sperre_name)))
        if not sp.nehmen():
            erg['status'] = 'FEHLER: Schutz nach dem Lauf (%s): Geraete-Sperre %s (Lauf: %s)' % (grund, sp.grund, st_[:100])
            rahmen._kanal(d, erg)
            return erg
        try:
            zp = os.path.join(d, 'zustand.json')
            z, _g = rahmen.json_lesen(zp)
            z = z if isinstance(z, dict) else {}
            self._z = z
            self.zeitgrenze(rahmen.LAUF_MAX_S)
            gesendet = []
            self._verlangen(z, nz)
            rahmen.atomar(zp, z)
            self._dienst(nz, gesendet)
            ok, w, _dauer = self._warte_auf(nz)
            if ok:
                self._wert = w
                self._bestaetigen(z, nz)
            if sperr and (erg.get('soll') or {}).get('ab') is not None:
                z['e_sperr_zeile'] = erg['soll']['ab']
            rahmen.atomar(zp, z)
            erg['schutz_nach'] = {'grund': grund, 'gesendet': gesendet, 'bestaetigt': ok}
            erg['geschrieben'] = True
            erg['meldungen'].append('Schutz nach dem Lauf: %s' % grund)
            erg['status'] = ('SCHUTZ: %s -- Normalwert %s gestellt (Lauf: %s)' % (grund, nz, st_[:100]) if ok else
                             'FEHLER: SCHUTZ: %s -- Normalwert %s verlangt, steht noch auf %s (Lauf: %s)' % (grund, nz, w, st_[:100]))
        except Exception as e:
            erg['status'] = 'FEHLER: Schutz nach dem Lauf (%s): %s (Lauf: %s)' % (grund, rahmen.fehler_text(e, 100), st_[:80])
        finally:
            self.zeitgrenze(None)
            sp.lassen()
        rahmen._kanal(d, erg)
        return erg

    def beenden(self, zustand):
        """geordnetes Beenden: der Normalwert, nur wenn die Entity noch auf unserem Wert steht"""
        gesendet = []
        unser = zustand.get('e_geschrieben') if zustand.get('e_geschrieben') is not None else zustand.get('e_verlangt')
        try:
            if self._b is None or self._eid is None:
                self.beschreibung()
                self._eid = self._entity(self._b)
                self._art = ARTEN.get(self._eid.split('.', 1)[0])
            if getattr(self, '_normal_wort', None) is None:
                self._normal_holen()
            nz = self._normal_ziel()
            if unser is None or nz is None or self._gleich(unser, nz):
                return {'ok': True, 'gesendet': gesendet, 'text': 'nichts von uns gestellt'}
            z = self.ha.zustand(self._eid)
            st = z.get('state') if isinstance(z, dict) else None
            w = _zahl(st) if self._art == 'zahl' else st
            if not self._gleich(w, unser):
                for k in ('e_geschrieben', 'e_verlangt', 'e_bis'):
                    zustand.pop(k, None)
                return {'ok': True, 'gesendet': gesendet, 'text': 'Entity steht nicht mehr auf unserem Wert (%s)' % w}
            self._verlangen(zustand, nz)
            self._dienst(nz, gesendet)
        except Exception as e:
            return {'ok': False, 'fehler': 'Beenden: %s' % rahmen.fehler_text(e, 100), 'gesendet': gesendet}
        self._wert = nz
        self._bestaetigen(zustand, nz)
        return {'ok': True, 'gesendet': gesendet}

    def ablauf(self, zustand):   # HERZSCHLAG_V1: -> Wandzeit, bis zu der unser Nicht-Normal-Wert gilt, oder None
        nz = self._normal_ziel()
        g, v = zustand.get('e_geschrieben'), zustand.get('e_verlangt')
        if g is not None and nz is not None and not self._gleich(g, nz) and _zahl(zustand.get('e_bis')) is not None:
            return _zahl(zustand['e_bis'])
        if v is not None and nz is not None and not self._gleich(v, nz) and _zahl(zustand.get('e_verlangt_wand')) is not None:
            return _zahl(zustand['e_verlangt_wand']) + (self._b or {}).get('ablauf_s', ABLAUF_S_VORGABE)
        return None


# ---------------- Lauf, Schleife, Aufruf ----------------
def standort_frisch():   # NICHT_SCHARF_FRISCH_V1
    try:
        from basis import anlage as _a
        f = getattr(_a, 'neu_laden', None)
        if f is not None:
            f()
    except Exception:
        pass


def entity_lauf(name, geraet, scharf=False, gereicht=None, ordner=None, absicht=None, t=None, anlage_mod=None):
    """ein Lauf = Rahmen-Lauf + Nachsorge + Kanal-Feld ablauf. Wirft nie."""
    ordner = ordner or rahmen.ordner_std()
    t = t or rahmen.jetzt()
    ap = absicht or rahmen.absicht_std()
    d = os.path.join(ordner, rahmen._sauber_name(name))
    geraet.ablage = d
    geraet._gereicht = gereicht
    geraet._zeile = None
    try:
        a, _g = rahmen.absicht_lesen(ap, t)
        s_ = rahmen.soll_aus_absicht(a, name, t)[0] if a is not None else None
        geraet._zeile = s_.get('ab') if s_ else None
    except Exception:
        geraet._zeile = None
    erg = rahmen.lauf(name, geraet, scharf, gereicht, geraet.schutz(), ordner, ap, t, None, anlage_mod)
    try:
        erg = geraet.nachsorge(name, erg, d, ordner)
    except Exception as e:
        erg['status'] = 'FEHLER: Nachsorge: %s (Lauf: %s)' % (rahmen.fehler_text(e, 100), str(erg.get('status'))[:100])
        rahmen._kanal(d, erg)
    return ablauf_in_kanal(geraet, d, erg)


def ablauf_in_kanal(geraet, d, erg):   # HERZSCHLAG_V1: Kanal-Feld 'ablauf' (ISO mit Zone oder None)
    try:
        z, _g = rahmen.json_lesen(os.path.join(d, 'zustand.json'))
        x = geraet.ablauf(z if isinstance(z, dict) else {})
        erg['ablauf'] = None if x is None else rahmen.iso(dt.datetime.fromtimestamp(x, dt.timezone.utc).astimezone())
    except Exception as e:
        erg['ablauf'] = None
        erg.setdefault('meldungen', []).append('Ablauf nicht bestimmbar: %s' % rahmen.fehler_text(e, 80))
    rahmen._kanal(d, erg)
    return erg


def schleife(geraet, name, scharf, gereicht, ordner, absicht, takt=TAKT_S, dauer=None, einmal=False, aus=print, uhr=None, schlaf=None, jetzt=None):
    uhr, schlaf = uhr or time.time, schlaf or time.sleep
    stopp = [False]

    def _halt(_s, _f):
        stopp[0] = True
    alt = {}
    for s in (signal.SIGTERM, signal.SIGINT):
        try:
            alt[s] = signal.signal(s, _halt)
        except ValueError:
            pass
    ende = None if dauer is None else uhr() + dauer
    letztes = None
    try:
        while not stopp[0]:
            standort_frisch()   # NICHT_SCHARF_FRISCH_V1
            try:
                e = entity_lauf(name, geraet, scharf, gereicht, ordner, absicht, jetzt() if jetzt else None)
            except Exception as ex:
                e = {'stand': rahmen.iso(rahmen.jetzt()), 'status': 'FEHLER: Schleife: %s' % rahmen.fehler_text(ex)}
            if e['status'] != letztes:
                aus('%s %s' % (e['stand'], e['status']))
                letztes = e['status']
            if einmal:
                break
            weiter = uhr() + takt
            while not stopp[0] and uhr() < weiter and (ende is None or uhr() < ende):
                schlaf(0.2)
            if ende is not None and uhr() >= ende:
                break
    finally:
        standort_frisch()   # NICHT_SCHARF_FRISCH_V1
        b = rahmen.beenden(name, geraet, scharf, gereicht, ordner, jetzt() if jetzt else None)
        ablauf_in_kanal(geraet, os.path.join(ordner or rahmen.ordner_std(), rahmen._sauber_name(name)), b)
        aus('%s %s' % (b['stand'], b['status']))
        for s, h in alt.items():
            signal.signal(s, h)
    return 0


def _arg(argv, name, vorgabe=None):
    if name in argv:
        i = argv.index(name)
        if i + 1 < len(argv):
            return argv[i + 1]
    return vorgabe


def __getattr__(name):   # PRUEFTEIL_V1: Selbsttest und Attrappen liegen in pruef/treiber_entity_teil.py und kommen erst, wenn jemand sie braucht
    if name not in ('selbsttest', 'HaAttrappe'):
        raise AttributeError(name)
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'treiber_entity', name)


def main(argv):
    if '--selbsttest' in argv:
        return __getattr__('selbsttest')()
    name, ding = _arg(argv, '--stellweg'), _arg(argv, '--ding')
    if not name:
        print(__doc__)
        return 2
    if '--wer-stellt' in argv and '--scharf' in argv:
        print('FEHLER: --wer-stellt nur ohne --scharf (scharf sagt allein der Standort, wer stellt)')
        return 2
    gereicht = None
    ws = _arg(argv, '--wer-stellt')
    if ws:
        gereicht, g = rahmen.json_lesen(ws)
        if gereicht is None:
            print('FEHLER: --wer-stellt %s' % g)
            return 2
    if ding:
        b, g = rahmen.json_lesen(ding)
        if b is None:
            print('FEHLER: --ding %s' % g)
            return 2
        quelle = b
    else:
        def quelle():
            sw, g_ = rahmen.stellweg_holen(name, gereicht, None)
            if sw is None or not isinstance(sw.get('geraet'), dict):
                raise ValueError('der Stellweg traegt keine Beschreibung (Feld geraet) -- --ding DATEI')
            return sw['geraet']
    try:
        from basis import zugang, ha as ha_mod
        url, tok = zugang.ha_zugang()
        ha = ha_mod.HA(url, tok, timeout=HTTP_TIMEOUT_S)
    except Exception as e:
        ha = _OhneZugang(rahmen.fehler_text(e, 80))
    try:
        takt = float(_arg(argv, '--takt', TAKT_S))
        d = _arg(argv, '--dauer')
        dauer = None if d is None else float(d)
    except ValueError as e:
        print('FEHLER: %s' % rahmen.fehler_text(e))
        return 2
    return schleife(EntityGeraet(ha, quelle, name), name, '--scharf' in argv, gereicht, _arg(argv, '--ordner'), _arg(argv, '--absicht'), takt,
                    dauer, '--einmal' in argv)


class _OhneZugang(object):
    def __init__(self, grund):
        self.grund = grund

    def zustand(self, eid):
        raise IOError('HA-Zugang fehlt (%s)' % self.grund)

    def dienst(self, domain, dienst, daten):
        raise IOError('HA-Zugang fehlt (%s)' % self.grund)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
