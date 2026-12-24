# -*- coding: utf-8 -*-
"""HA-REST-Zugriff (urllib, ohne Fremdpakete).

Fehler werden NICHT umverpackt: ein HTTP-Fehler kommt als urllib.error.HTTPError, ein Netzfehler als urllib.error.URLError
bzw. socket.timeout -- so bleiben Fehlertexte der Jobs beim Umzug gleich. Einzige Ausnahme: zustand() gibt bei 404 None.
Koerper werden mit json.dumps(daten) (Standard-Trenner, ASCII) gesendet -- byte-gleich zu den bisherigen Jobs.
Zeitstempel in Abfragen sind immer gequotet ('+' wird sonst zum Leerzeichen, REGELN_TECHNIK §11.22).
SCHREIB_URL_HA_V1 (07.12.2026, Buendel e4812d, RESTPLAN P4-A2): steht in der Umgebung SCHREIB_URL (nur in der App: das Schreibtor), geht ein
Dienst-Aufruf (POST /api/services/...) dorthin -- gelesen wird weiter ueber die eigene Adresse (das Lesetor). Ohne SCHREIB_URL (Rechner) wie bisher.
ZUSTAND_URL_V1 (09.12.2026, Buendel e5412a, Auftrag BAU_2026-12-47 A1): steht in der Umgebung ZUSTAND_URL (nur in der App, nur in einem Lauf, dessen
Schreiber frei ist: das Schreibtor), geht ein POST /api/states/<eid> dorthin. Ohne ZUSTAND_URL wie bisher. Rueckweg: ein --zurueck e5412a.
ABSENDER_V1 (23.12.2026): fuer(stellweg) -> derselbe Zugang, dessen Dienst-Aufrufe ans Schreibtor den Kopf X-Stellweg tragen. Das Tor schreibt damit
nur seine Liste (welches Geraet, welcher Grund), es entscheidet nichts danach. An Home Assistant selbst geht der Kopf nie.
NORM_HA_V1 (20.12.2026, Thread Normierung, doku BAU_2026-12-70): traegt der Standort eine Normierung (anlage.json normierung), sind die
Norm-Entities (sensor.es_norm_*, binary_sensor.es_norm_*) hier wie HA-Entities lesbar: zustaende() haengt sie an, zustand(eid) rechnet sie aus
den Quellen, verlauf() bildet ihre Reihen aus den Reihen der Quellen -- nur, wenn die Gegenseite sie nicht schon liefert (das Lesetor rechnet sie
selbst; dann gilt seine Antwort). Gerechnet wird in basis/norm.py. Ohne Normierung, ohne lesbaren Standort oder mit NORM_HA = False: wie bisher.
APP_QUELLEN_V1 (24.12.2026): was die App selbst holt (Boersenpreis, Solar-Prognose, Werte aus evcc), legt sie nur in ihr Lesetor, in HA steht es nie. Motor und
Waechter der App lesen HA direkt; sie bekommen diese Entities aus der Ablage des Lesetors (Umgebung ES_ABLAGE, setzt start.py motor_umgebung), sonst hiesse es am
Haus mit eigenem Boersenpreis nach zwei Stunden immer 'Keine Werte: Strompreis'. Was HA selbst kennt, gewinnt. Ohne ES_ABLAGE (Rechner, Kette): wie bisher.
"""
import copy
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request

NORM_HA = True   # NORM_HA_V1. Rueckweg: sed -i 's/^NORM_HA = True/NORM_HA = False/' basis/ha.py
APP_QUELLEN = True   # APP_QUELLEN_V1. Rueckweg: sed -i 's/^APP_QUELLEN = True/APP_QUELLEN = False/' basis/ha.py
APP_QUELLEN_RE = re.compile(r'sensor\.es_(?:boersenpreis|pv_ersatz|pv_evcc|evcc_[a-z0-9_]{1,60})')   # basis/boersenpreis.py, pv_ersatz.py, evcc_quelle.py -- nie die Ausgaben der Kette
ABSENDER = True   # ABSENDER_V1. Rueckweg: sed -i 's/^ABSENDER = True/ABSENDER = False/' basis/ha.py


def _norm_spec():
    """NORM_HA_V1: -> (norm-Modul, {norm_eid: (schluessel, form, eintrag)}) dieses Standorts; (None, {}) ohne Normierung oder ohne Standort.
    Eine kaputte Normierung gibt {} (die Norm-Entities fehlen dann -- fail-safe; pruefe() nennt den Fehler)."""
    if not NORM_HA:
        return None, {}
    try:
        try:
            from . import anlage as _a
        except ImportError:
            import anlage as _a
        _n = getattr(_a, '_norm', None)   # derselbe Lader wie anlage.py (basis/norm.py neben der Datei)
        if _n is None:
            return None, {}
        return _n, _a.norm_quellen()
    except Exception:
        return None, {}


def _app_quelle(eid):
    """APP_QUELLEN_V1: -> Zustand einer Entity, die die App selbst holt, wie ihn das Lesetor ausliefert (nach Ablauf 'unavailable'), oder None. Wirft nie."""
    d = str(os.environ.get('ES_ABLAGE') or '').strip()
    if not APP_QUELLEN or not d or not APP_QUELLEN_RE.fullmatch(str(eid)):
        return None
    import datetime as _dt
    try:
        with open(os.path.join(d, eid + '.json'), encoding='utf-8') as f:
            r = json.load(f)
        v = r.get('verfall')
        z = v['zustand'] if v and _dt.datetime.fromisoformat(v['ab']) <= _dt.datetime.now(_dt.timezone.utc) else r['overlay']
        return z if z['entity_id'] == eid and isinstance(z['state'], str) and isinstance(z['attributes'], dict) else None
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError):
        return None


def _app_eids(n, sp):
    """APP_QUELLEN_V1: -> [entity_id], die dieser Standort nennt (Rolle oder Quelle einer Normierung) und die die App selbst holt. Wirft nie."""
    if not APP_QUELLEN or not os.environ.get('ES_ABLAGE'):
        return []
    E = {q for _k, f, _e in sp.values() for q in n.quellen(f)}
    try:
        try:
            from . import anlage as _a
        except ImportError:
            import anlage as _a
        S = _a.standort()
        E |= {e for R in [S.get('zuordnung')] + [d.get('rollen') for d in S.get('dinge') or []] if isinstance(R, dict) for e in R.values() if isinstance(e, str)}
    except Exception:
        pass
    return sorted(e for e in E if isinstance(e, str) and APP_QUELLEN_RE.fullmatch(e))


def _tz(name):
    try:
        import zoneinfo
        return zoneinfo.ZoneInfo(name) if name else None
    except Exception:
        return None


class HA:
    def __init__(self, url, token, timeout=30):
        self.url = str(url).rstrip('/')
        self._tok = token
        self.timeout = timeout
        self.absender = None

    def fuer(self, stellweg):
        """ABSENDER_V1: -> derselbe Zugang im Namen dieses Stellwegs"""
        h = copy.copy(self)
        h.absender = stellweg if isinstance(stellweg, str) and re.fullmatch(r'[A-Za-z0-9_]{1,64}', stellweg) else None
        return h

    def _absender_kopf(self, r, pfad, daten):
        """ABSENDER_V1: nur an einem Dienst-Aufruf, der wirklich ans Schreibtor geht"""
        if ABSENDER and self.absender and daten is not None and str(pfad).startswith('/api/services/') and str(os.environ.get('SCHREIB_URL') or '').strip().rstrip('/'):
            r.add_header('X-Stellweg', self.absender)

    def __repr__(self):
        return 'HA(%s)' % self.url          # nie das Token

    def _ziel(self, pfad, daten):
        """SCHREIB_URL_HA_V1: Dienst-Aufrufe an SCHREIB_URL (Umgebung, wenn gesetzt), alles andere an die eigene Adresse.
        ZUSTAND_URL_V1: ein POST /api/states/<eid> an ZUSTAND_URL (Umgebung, wenn gesetzt)."""
        s = str(os.environ.get('SCHREIB_URL') or '').strip().rstrip('/')
        if s and daten is not None and str(pfad).startswith('/api/services/'):
            return s + pfad
        z = str(os.environ.get('ZUSTAND_URL') or '').strip().rstrip('/')   # ZUSTAND_URL_V1
        if z and daten is not None and str(pfad).startswith('/api/states/'):   # ZUSTAND_URL_V1
            return z + pfad   # ZUSTAND_URL_V1
        return self.url + pfad

    def anfrage(self, pfad, daten=None, methode=None, timeout=None):
        """-> Antworttext (utf-8, Fehler ersetzt). daten=None -> GET, sonst POST mit JSON."""
        r = urllib.request.Request(self._ziel(pfad, daten), method=methode)
        r.add_header('Authorization', 'Bearer ' + self._tok)
        self._absender_kopf(r, pfad, daten)
        if daten is not None:
            r.add_header('Content-Type', 'application/json')
            r.data = json.dumps(daten).encode('utf-8')
        with urllib.request.urlopen(r, timeout=self.timeout if timeout is None else timeout) as f:
            return f.read().decode('utf-8', 'replace')

    def roh(self, pfad, daten=None, methode=None, timeout=None):
        """-> (HTTP-Status, Antworttext) -- ein HTTP-Fehler (>= 400) kommt als Status zurueck statt als Ausnahme
        (fuer Jobs, die den Status ausgeben, wie bisher requests' status_code); Netzfehler bleiben Ausnahmen."""
        try:
            r = urllib.request.Request(self._ziel(pfad, daten), method=methode)
            r.add_header('Authorization', 'Bearer ' + self._tok)
            self._absender_kopf(r, pfad, daten)
            if daten is not None:
                r.add_header('Content-Type', 'application/json')
                r.data = json.dumps(daten).encode('utf-8')
            with urllib.request.urlopen(r, timeout=self.timeout if timeout is None else timeout) as f:
                return f.status, f.read().decode('utf-8', 'replace')
        except urllib.error.HTTPError as x:
            try:
                text = x.read().decode('utf-8', 'replace')
            except Exception:
                text = ''
            return x.code, text

    def json(self, pfad, daten=None, methode=None, timeout=None):
        """-> json.loads(Antworttext); ein leerer oder kaputter Text wirft ValueError (wie die bisherigen Jobs)"""
        return json.loads(self.anfrage(pfad, daten, methode, timeout))

    def konfig(self):
        return self.json('/api/config')

    def _zustand_roh(self, eid):
        try:
            return self.json('/api/states/' + eid)
        except urllib.error.HTTPError as x:
            if x.code == 404:
                return _app_quelle(eid)   # APP_QUELLEN_V1
            raise

    def zustand(self, eid):
        """-> dict (state, attributes, last_changed, ...) oder None bei 404. NORM_HA_V1: eine Norm-Entity, die die Gegenseite nicht kennt, aus den Quellen."""
        z = self._zustand_roh(eid)
        if z is not None or not str(eid).split('.', 1)[-1].startswith('es_norm_'):
            return z
        n, sp = _norm_spec()
        if eid not in sp:
            return None
        k, f, e = sp[eid]
        Z = {q: self._zustand_roh(q) for q in n.quellen(f)}
        return n.zustaende_dazu(Z, {eid: sp[eid]}, **self._norm_zeit(n, {eid: sp[eid]}))[eid]

    def _norm_zeit(self, n, sp):
        """NORM_HA_V1: -> {basis, jetzt, tz} fuer norm.zustaende_dazu (basis nur, wenn ein zaehler tag dabei ist; ein Fehler dabei: ohne basis)."""
        import datetime as _dt
        jetzt = _dt.datetime.now(_dt.timezone.utc)
        tz = None
        try:
            tz = _tz((self.konfig() or {}).get('time_zone'))
        except Exception:
            tz = None
        basis = None
        zq = n.zaehler_quellen(sp)
        if zq and tz is not None:   # ohne Zeitzone keine Mitternacht: zaehler tag bleibt unavailable
            try:
                m = n.mitternacht(jetzt, tz)
                basis = n.basis_aus_verlauf(self._verlauf_roh(zq, m, m + _dt.timedelta(seconds=1), True, True, False))   # nur der Stand um 00:00 (wie das Lesetor)
            except Exception:
                basis = None
        return {'basis': basis, 'jetzt': jetzt, 'tz': tz}

    def zustaende(self):
        """Sammel-GET: alle Zustaende -> {entity_id: zustand}. NORM_HA_V1: dazu die Norm-Entities, die die Gegenseite nicht schon liefert."""
        Z = {z['entity_id']: z for z in (self.json('/api/states') or []) if isinstance(z, dict) and 'entity_id' in z}
        n, sp = _norm_spec()
        for q in _app_eids(n, sp) if Z else ():   # APP_QUELLEN_V1; eine leere Antwort von HA bleibt leer
            z = _app_quelle(q) if q not in Z else None
            if z is not None:
                Z[q] = z
        fehlt = {e: v for e, v in sp.items() if e not in Z}
        if fehlt:
            Z.update(n.zustaende_dazu(Z, fehlt, **self._norm_zeit(n, fehlt)))
        return Z

    def setze(self, eid, state, attributes):
        """POST /api/states/<eid> -> Antworttext"""
        return self.anfrage('/api/states/' + eid, {'state': state, 'attributes': attributes})

    def dienst(self, domain, dienst, daten):
        """POST /api/services/<domain>/<dienst> -> Antworttext"""
        return self.anfrage('/api/services/%s/%s' % (domain, dienst), daten)

    def vorlage(self, text):
        return self.anfrage('/api/template', {'template': text})

    def verlauf(self, eids, start, ende, minimal=True, ohne_attribute=True, alle_wechsel=False):
        """GET /api/history/period/<start>?filter_entity_id=..&end_time=.. -- start/ende sind zeitzonenbewusste datetime;
        beide gequotet. -> Liste je Entity (wie HA). NORM_HA_V1: Norm-Entities aus den Reihen ihrer Quellen, wenn die Gegenseite sie nicht liefert."""
        if isinstance(eids, str):
            eids = [eids]
        n, sp = _norm_spec()
        gefragt = [e for e in eids if e in sp]
        if not gefragt:
            return self._verlauf_roh(eids, start, ende, minimal, ohne_attribute, alle_wechsel)
        a = self._verlauf_roh(eids, start, ende, minimal, ohne_attribute, alle_wechsel)
        da = {L[0].get('entity_id') for L in a if isinstance(L, list) and L and isinstance(L[0], dict)}
        if all(e in da for e in gefragt):
            return a   # die Gegenseite (Lesetor) hat sie gerechnet
        neu, _ = n.verlauf_eids(eids, sp)
        b = self._verlauf_roh(neu, start, ende, minimal, ohne_attribute, alle_wechsel)
        ein = {}
        for e in gefragt:
            for q in n.quellen(sp[e][1]):
                if q not in ein:
                    z = self._zustand_roh(q)
                    ein[q] = ((z or {}).get('attributes') or {}).get('unit_of_measurement') if isinstance(z, dict) else None
        tz = None
        try:
            tz = _tz((self.konfig() or {}).get('time_zone'))
        except Exception:
            tz = None
        ab = None
        tag_ = [e for e in gefragt if (sp[e][1] or {}).get('zaehler') == 'tag']
        if tag_ and tz is not None:   # zaehler tag: die Quellen ab Mitternacht des ersten Tags (eigene Anfrage), geschnitten bei start
            qs_ = []
            for e in tag_:
                for q in n.quellen(sp[e][1]):
                    if q not in qs_:
                        qs_.append(q)
            b = (b if isinstance(b, list) else []) + (self._verlauf_roh(qs_, n.mitternacht(start, tz), ende, minimal, ohne_attribute, alle_wechsel) or [])
            ab = start
        qa_ = n.attribut_quellen(gefragt, sp)   # ATTRIBUT_V1: die Temperatur steht in den Attributen jedes Punkts (wie das Lesetor)
        voll = self._verlauf_roh(qa_, start, ende, False, False, alle_wechsel) if qa_ else None
        return n.verlauf_bilden(b, eids, sp, ein, minimal, ohne_attribute, tz, ab, voll)

    def _verlauf_roh(self, eids, start, ende, minimal=True, ohne_attribute=True, alle_wechsel=False):
        if isinstance(eids, str):
            eids = [eids]
        teile = ['filter_entity_id=' + ','.join(eids), 'end_time=' + urllib.parse.quote(ende.isoformat())]
        if minimal:
            teile.append('minimal_response')
        if ohne_attribute:
            teile.append('no_attributes')
        if alle_wechsel:
            teile.append('significant_changes_only=0')
        return self.json('/api/history/period/%s?%s' % (urllib.parse.quote(start.isoformat()), '&'.join(teile))) or []
