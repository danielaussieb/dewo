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
"""
import json
import os
import urllib.error
import urllib.parse
import urllib.request


class HA:
    def __init__(self, url, token, timeout=30):
        self.url = str(url).rstrip('/')
        self._tok = token
        self.timeout = timeout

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

    def zustand(self, eid):
        """-> dict (state, attributes, last_changed, ...) oder None bei 404."""
        try:
            return self.json('/api/states/' + eid)
        except urllib.error.HTTPError as x:
            if x.code == 404:
                return None
            raise

    def zustaende(self):
        """Sammel-GET: alle Zustaende -> {entity_id: zustand}"""
        return {z['entity_id']: z for z in (self.json('/api/states') or []) if isinstance(z, dict) and 'entity_id' in z}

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
        beide gequotet. -> Liste je Entity (wie HA)."""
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
