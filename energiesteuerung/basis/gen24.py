# -*- coding: utf-8 -*-
"""Gen24 (Fronius Symo GEN24): Digest-Sitzung des Webinterface-Kunden (UMBAU_PLAN S3, b1510e).

Ein Verfahren fuer alle Gen24-Werkzeuge (vorher je eine Kopie in gen24_soc_set, gen24_backup_set, gen24_config_poll,
byd_manager): erste Anfrage ohne Kopf; bei 401 die Herausforderung aus X-WWW-Authenticate (bzw. WWW-Authenticate,
Authentication-Info) und die Kombinationen (HA1, Digest) in fester Reihenfolge, die zuletzt erfolgreiche zuerst.
Die Anfragen sind byte-gleich mit den bisherigen Kopien (requests.Session, Koerper json.dumps, Content-Type nur mit
Koerper, Zeitgrenze je Werkzeug). Zugang aus der Umgebung/~/.wp_env (basis.zugang): GEN24_HOST, GEN24_USER,
GEN24_PASSWORD -- das Passwort wird nie ausgegeben.
GEN24_ADRESSE_V1 (01.12.2026, Buendel e3312a): keine Adresse im Code. Der Host kommt aus GEN24_HOST (Umgebung/~/.wp_env), sonst aus
der Adresse gen24 des Standorts (basis.anlage.adresse, Katalog V32); fehlt beides, scheitert host_aus/aus_umgebung laut (KeyError mit
Grund), und eine Sitzung ohne Host scheitert bei der ersten Anfrage laut -- nie eine stille Vorgabe.
Fehler werden NICHT umverpackt (requests.exceptions.*), so bleiben die Texte der Werkzeuge gleich.
"""
import hashlib
import json
import os
import re

FASSUNG = 'GEN24_ADRESSE_V1'   # vorher stand hier eine feste Adresse (HOST_VORGABE) -- sie liegt jetzt im Standort
GRUND_OHNE_ADRESSE = 'Gen24-Adresse fehlt: weder GEN24_HOST in der Umgebung noch die Adresse gen24 im Standort'
USER_VORGABE = 'customer'
KOMBOS = (('MD5', 'SHA256'), ('SHA256', 'SHA256'), ('MD5', 'MD5'), ('SHA256', 'MD5'))


def _h(algo, s):
    return (hashlib.sha256 if 'SHA' in algo else hashlib.md5)(s.encode()).hexdigest()


def herausforderung(r):
    """-> dict der Digest-Herausforderung einer Antwort oder None"""
    ch = (r.headers.get('X-WWW-Authenticate') or r.headers.get('X-Www-Authenticate')
          or r.headers.get('WWW-Authenticate') or r.headers.get('Authentication-Info'))
    return dict(re.findall(r'(\w+)="?([^",]+)"?', ch)) if ch else None


def kopf(f, methode, pfad, kombo, user, pw, cnonce=None):
    """Authorization-Kopf (qop=auth, nc=00000001); cnonce: 16 Hex aus os.urandom wie bisher"""
    realm = f.get('realm', 'Webinterface area')
    nonce = f.get('nonce', '')
    cnonce = cnonce or hashlib.md5(os.urandom(8)).hexdigest()[:16]
    ha1 = _h(kombo[0], '%s:%s:%s' % (user, realm, pw))
    ha2 = _h(kombo[1], '%s:%s' % (methode, pfad))
    resp = _h(kombo[1], '%s:%s:%s:%s:%s:%s' % (ha1, nonce, '00000001', cnonce, 'auth', ha2))
    return ('Digest username="%s", realm="%s", nonce="%s", uri="%s", algorithm="%s", '
            'qop=auth, nc=00000001, cnonce="%s", response="%s"'
            % (user, realm, nonce, pfad, f.get('algorithm', kombo[1]), cnonce, resp))


class Gen24:
    """eine Sitzung; kombo merkt die zuletzt erfolgreiche Kombination (wie das globale KOMBO der Werkzeuge)"""

    def __init__(self, host, user, pw, timeout=12, sitzung=None):
        import requests
        self.host = host
        self.user = user
        self._pw = pw
        self.timeout = timeout
        self.s = sitzung or requests.Session()
        self.kombo = None

    def __repr__(self):
        return 'Gen24(%s, %s)' % (self.host, self.user)        # nie das Passwort

    def anfrage(self, methode, pfad, daten=None):
        """-> requests.Response (auch 401, wenn keine Kombination passt)"""
        if not self.host:   # GEN24_ADRESSE_V1: ohne Adresse laut scheitern, nie eine stille Vorgabe
            raise KeyError(GRUND_OHNE_ADRESSE)
        url = 'http://%s%s' % (self.host, pfad)
        kw = {'timeout': self.timeout}
        if daten is not None:
            kw['data'] = json.dumps(daten)
            kw['headers'] = {'Content-Type': 'application/json'}
        r1 = self.s.request(methode, url, **kw)
        if r1.status_code != 401:
            return r1
        f = herausforderung(r1)
        if not f:
            return r1
        r = r1
        for k in ([self.kombo] if self.kombo else []) + list(KOMBOS):
            kw2 = dict(kw)
            kw2['headers'] = dict(kw.get('headers', {}))
            kw2['headers']['Authorization'] = kopf(f, methode, pfad, k, self.user, self._pw)
            r = self.s.request(methode, url, **kw2)
            if r.status_code != 401:
                self.kombo = k
                return r
            f = herausforderung(r) or f
        return r


def aus_umgebung(env, timeout=12, pw_pflicht=True):
    """-> Gen24 aus einem Zugang-dict (Host ueber host_aus, USER mit Vorgabe). pw_pflicht: fehlt GEN24_PASSWORD -> KeyError
    wie bisher E['GEN24_PASSWORD']; sonst None als Passwort (der Aufrufer prueft). GEN24_ADRESSE_V1: fehlt die Adresse -> KeyError."""
    pw = env['GEN24_PASSWORD'] if pw_pflicht else env.get('GEN24_PASSWORD')
    return Gen24(host_aus(env), env.get('GEN24_USER', USER_VORGABE), pw, timeout)


def host_aus(env, streng=True):
    """GEN24_ADRESSE_V1: -> Host[:Port] des Gen24. Reihenfolge: GEN24_HOST aus env (nicht leer) -> die Adresse gen24 des Standorts
    (basis.anlage.adresse, Basis-URL, hier ohne http://) -> streng: KeyError mit Grund; sonst None (dann scheitert die erste Anfrage
    der Sitzung laut, Gen24.anfrage). Nie eine stille Vorgabe."""
    h = env.get('GEN24_HOST')
    if isinstance(h, str) and h.strip():
        return h
    try:
        from . import anlage as a_
        return a_.adresse('gen24').split('://', 1)[1]
    except Exception as x:   # Katalog ohne gen24 (KeyError), am Standort nicht eingetragen (RolleFehlt), Standort unlesbar
        if streng:
            raise KeyError('%s (%s: %s)' % (GRUND_OHNE_ADRESSE, type(x).__name__, str(x)[:160])) from None
        return None


SPERRE = '~/gen24.lock'      # dieselbe Datei nehmen byd_manager, deckel_manager (flock(1) um die Werkzeuge) und die Crontab


def sperre_nehmen(pfad, warte_s):
    """GEN24_SPERRE_V1 (aus byd_manager v1.10): -> (offene, gesperrte Datei, None) -- der Aufrufer schliesst sie = gibt frei --
    oder (None, Grund). Wartet bis warte_s in Schritten von 0,5 s (fcntl im eigenen Prozess, kein flock(1): REGELN §11.119)."""
    import fcntl
    import time as _t
    try:
        fh = open(pfad, 'a')
    except OSError as ex:
        return None, 'FEHLER: Gen24-Sperre nicht oeffenbar (%s) - Skip (Revert heilt)' % ex
    t0 = _t.time()
    while True:
        try:
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return fh, None
        except BlockingIOError:
            if _t.time() - t0 >= warte_s:
                fh.close()
                return None, 'FEHLER: Gen24 belegt (%s %d s) - Skip (Revert heilt)' % (os.path.basename(pfad), warte_s)
            _t.sleep(0.5)
