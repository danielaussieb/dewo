# -*- coding: ascii -*-
"""zugang_app.py -- ZUGANG_APP_V1 (19.12.2026, Paket 20d, PAKET20 P1.7): Zugaenge und Schalter der App ohne Datei von Hand.

Was bisher als Datei im Konfigurationsordner der App liegen musste (evcc.json, tibber.json, schreiber.json), kann die Oberflaeche setzen: die
Integration schickt den Wert an den Motor (POST /api/v1/zugang, nur Admin, mit Schluessel), der Motor prueft ihn hier und legt ihn atomar unter
<Datenordner der App>/zugang/<datei> ab (Ordner 0700, Datei 0600, root). start.py liest ihn dort, wenn im Konfigurationsordner keine Datei
dieses Namens liegt -- die Datei im Konfigurationsordner geht immer vor (ein Standort mit eigenem Rechner): eine Quelle je Zugang, nie zwei Schreiber.
Ein gesetzter Wert gilt nach dem naechsten Start der App (start.py liest beim Start). Nie ein Wert in einer Antwort, einem Grund oder im Protokoll;
die Auskunft nennt je Zugang nur Quelle (konfig | app | keine) und bei evcc die Adresse (kein Geheimnis), nie das Tibber-Token.

Die Form-Regeln sind dieselben wie in start.py (evcc_lage, tibber_lage, schalter_lesen) -- Gleichheit belegt ein/claude/zugang_gleich.py
(dieselben Eingaben, dasselbe Urteil gut/schlecht). start.py bleibt die Stelle, die beim Lesen entscheidet.

Rein bis auf die Datei-Funktionen (schreiben, loeschen, quelle, auskunft); nur Standardbibliothek. Aufruf: python3 -B basis/zugang_app.py --selbsttest
"""
import ipaddress
import json
import os
import re
import stat
import sys
import tempfile

FASSUNG = 'ZUGANG_APP_V1'
ORDNER = 'zugang'                      # unter dem Datenordner der App (/data)
DATEIEN = {'evcc': 'evcc.json', 'tibber': 'tibber.json', 'schreiber': 'schreiber.json'}
EVCC_WEG = 'evcc_weg'                  # EVCC_WEG_V1 (22.12.2026): leere Datei daneben -- der Mensch hat die Adresse der App entfernt; das naechste Uebernehmen traegt sie nicht wieder ein
TEXT = {'evcc': 'Die evcc-Adresse', 'tibber': 'Der Tibber-Zugang', 'schreiber': 'Die Liste, was die App f\u00fchrt'}   # Klartext fuer die Oberflaeche
DATEI_MAX = 4096                       # wie start.py KONFIG_DATEI_MAX
EVCC_URL = re.compile(r'^http://([A-Za-z0-9.-]{1,253})(?::([0-9]{1,5}))?\Z')   # wie start.py EVCC_URL
HOST_NAME = re.compile(r'^(?=.{1,253}\Z)[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)*\Z')   # wie start.py
TIBBER_TOKEN_FORM = re.compile(r'^[!#-\[\]-~]{20,200}\Z')   # wie start.py
SCHREIBER_FASSUNG = 'SCHREIBER_V1'
SCHREIBER_NAMEN = ('kaelte_voraus', 'tibber', 'poll_guard', 'deckel_zeuge', 'wp_laeufe', 'zeitstrahl', 'verteiler', 'modell', 'waechter', 'geraete')   # start.py SCHREIBER_NAMEN + GERAETE
# Die Vorgabe fuer einen Standort ohne eigenen Rechner: die App fuehrt alles, was sie kann (Planer, Kern, Anzeige, Waechter, Preise, Geraete).
SCHREIBER_OHNE_RECHNER = ('tibber', 'zeitstrahl', 'verteiler', 'modell', 'waechter', 'wp_laeufe', 'geraete')


def evcc_url_ok(u):
    """dieselbe Regel wie start.py evcc_lage: http://host[:port], host IPv4 oder Name (nicht nur Ziffern und Punkte), Port 1..65535."""
    m = EVCC_URL.match(u) if isinstance(u, str) else None
    if not m:
        return False
    h = m.group(1)
    try:
        ip_ = ipaddress.IPv4Address(h)
    except ValueError:
        ip_ = None
    if ip_ is None and (not HOST_NAME.match(h) or re.fullmatch(r'[0-9.]+', h)):
        return False
    return not (m.group(2) and not 1 <= int(m.group(2)) <= 65535)


def pruefe(name, wert):
    """(name, wert) -> (dict fuer die Datei, None) oder (None, Grund ohne Wert). wert: evcc {'url'} oder die URL als Text; tibber {'token'} oder der Text;
    schreiber {'fassung', 'an'} oder die Liste der Namen oder 'ohne_rechner' (die Vorgabe SCHREIBER_OHNE_RECHNER)."""
    if name not in DATEIEN:
        return None, 'unbekannter Zugang (evcc, tibber oder schreiber)'
    if name == 'evcc':
        u = wert.get('url') if isinstance(wert, dict) and set(wert) == {'url'} else (wert.strip() if isinstance(wert, str) else None)
        if not evcc_url_ok(u):
            return None, 'evcc: bitte eine Adresse wie http://homeassistant.local:7070 (ohne Pfad, ohne Passwort)'
        return {'url': u}, None
    if name == 'tibber':
        t = wert.get('token') if isinstance(wert, dict) and set(wert) == {'token'} else (wert.strip() if isinstance(wert, str) else None)
        if not isinstance(t, str) or not TIBBER_TOKEN_FORM.match(t):
            return None, 'Tibber: der Zugangsschl\u00fcssel hat 20 bis 200 Zeichen, ohne Leerzeichen und Anf\u00fchrungszeichen'
        return {'token': t}, None
    if wert == 'ohne_rechner':
        an = list(SCHREIBER_OHNE_RECHNER)
    elif isinstance(wert, dict) and set(wert) == {'fassung', 'an'} and wert.get('fassung') == SCHREIBER_FASSUNG:
        an = wert.get('an')
    elif isinstance(wert, list):
        an = wert
    else:
        return None, 'schreiber: erwartet eine Liste der Teile, die die App fuehrt'
    if not isinstance(an, list) or not all(isinstance(n_, str) for n_ in an):
        return None, 'schreiber: erwartet eine Liste von Namen'
    if any(n_ not in SCHREIBER_NAMEN for n_ in an):
        return None, 'schreiber: unbekannter Teil'
    if len(set(an)) != len(an):
        return None, 'schreiber: ein Teil doppelt'
    return {'fassung': SCHREIBER_FASSUNG, 'an': [n_ for n_ in SCHREIBER_NAMEN if n_ in an]}, None


def bytes_von(d):
    """die Bytes der Datei (ASCII, wie start.py liest: tibber.json und schreiber.json encoding ascii)."""
    return (json.dumps(d, ensure_ascii=True, sort_keys=True) + '\n').encode('ascii')


RECHNER_ZEICHEN = ('anlage.json', 'rechner.json', '.motor_schluessel')   # wie motor.py _rechner_da: mit Rechner gelten nur die Dateien im Konfigurationsordner


def ordner(data):
    return os.path.join(data, ORDNER)


def ordner_ok(data):
    """der Ordner der App-Zugaenge ist ein echter Ordner (kein Verweis) -- sonst gilt keiner seiner Werte (Zweitpruefer 20d B11)."""
    o = ordner(data)
    return os.path.isdir(o) and not os.path.islink(o)


def rechner_da(konfig):
    """liegt ein Zeichen des Rechners im Konfigurationsordner? Dann gelten die Werte der App nicht (Zweitpruefer 20d B10). Unlesbar = ja."""
    try:
        return any(os.path.lexists(os.path.join(konfig, n_)) for n_ in RECHNER_ZEICHEN)
    except (OSError, ValueError):
        return True


def quelle(konfig, data, name):
    """-> 'konfig' (Datei im Konfigurationsordner, sie gilt), 'app' (nur unter data/zugang) oder None. Ein Verweis zaehlt als vorhanden (lexists)."""
    d_ = DATEIEN[name]
    if os.path.lexists(os.path.join(konfig, d_)):
        return 'konfig'
    if not rechner_da(konfig) and ordner_ok(data) and os.path.lexists(os.path.join(ordner(data), d_)):
        return 'app'
    return None


def entfernt(data, name):
    """EVCC_WEG_V1: hat der Mensch diesen Zugang entfernt (und seitdem nicht neu gesetzt)? Nur evcc: nur seine Adresse traegt die App von selbst ein."""
    return name == 'evcc' and ordner_ok(data) and os.path.lexists(os.path.join(ordner(data), EVCC_WEG))


def _merken(data, weg):
    try:
        if weg:
            os.close(os.open(os.path.join(ordner(data), EVCC_WEG), os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_NOFOLLOW', 0), 0o600))
        else:
            os.unlink(os.path.join(ordner(data), EVCC_WEG))
    except (FileExistsError, FileNotFoundError):
        pass


def pfad(konfig, data, name):
    """der Pfad, den start.py liest: im Konfigurationsordner, sonst unter data/zugang, sonst der Konfigurationsordner (dann meldet der Leser 'fehlt')."""
    q = quelle(konfig, data, name)
    return os.path.join(ordner(data), DATEIEN[name]) if q == 'app' else os.path.join(konfig, DATEIEN[name])


def schreiben(konfig, data, name, wert):
    """-> (True, None) oder (False, Grund). Liegt die Datei im Konfigurationsordner, schreibt die App nie (der Konfigurationsordner gilt)."""
    if name not in DATEIEN:
        return False, 'unbekannter Zugang'
    if quelle(konfig, data, name) == 'konfig':
        return False, '%s steht im Konfigurationsordner der App und gilt von dort \u2013 hier nicht \u00e4nderbar' % TEXT[name]
    d, g = pruefe(name, wert)
    if d is None:
        return False, g
    o = ordner(data)
    try:
        os.mkdir(o, 0o700)
    except FileExistsError:
        pass
    st_ = os.lstat(o)
    if not stat.S_ISDIR(st_.st_mode):
        return False, 'Ordner zugang ist kein Ordner'
    os.chmod(o, 0o700)
    fd, t_ = tempfile.mkstemp(prefix='.' + DATEIEN[name] + '.', dir=o)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, 'wb') as f:
            f.write(bytes_von(d))
            f.flush()
            os.fsync(f.fileno())
        os.replace(t_, os.path.join(o, DATEIEN[name]))
    except BaseException:
        try:
            os.unlink(t_)
        except OSError:
            pass
        raise
    if name == 'evcc':
        _merken(data, False)
    return True, None


def loeschen(konfig, data, name):
    """-> (True, None) oder (False, Grund). Nur den Wert der App; die Datei im Konfigurationsordner bleibt immer."""
    if name not in DATEIEN:
        return False, 'unbekannter Zugang'
    if quelle(konfig, data, name) == 'konfig':
        return False, '%s steht im Konfigurationsordner der App \u2013 hier nicht l\u00f6schbar' % TEXT[name]
    if os.path.lexists(ordner(data)) and not ordner_ok(data):
        return False, 'Ordner zugang ist kein Ordner'
    try:
        os.unlink(os.path.join(ordner(data), DATEIEN[name]))
    except FileNotFoundError:
        return True, None
    if name == 'evcc':
        _merken(data, True)
    return True, None


def auskunft(konfig, data):
    """-> {name: {'quelle': konfig|app|None, ...}} ohne Geheimnis: bei evcc aus der App die Adresse, bei schreiber aus der App die Liste; tibber nie."""
    A = {}
    for n_ in DATEIEN:
        q = quelle(konfig, data, n_)
        e = {'quelle': q}
        if q is None and entfernt(data, n_):   # EVCC_WEG_V1
            e['entfernt'] = True
        if q == 'app' and n_ in ('evcc', 'schreiber'):
            try:
                with open(os.path.join(ordner(data), DATEIEN[n_]), encoding='ascii') as f:
                    d = json.loads(f.read(DATEI_MAX + 1))
                if n_ == 'evcc' and isinstance(d, dict) and evcc_url_ok(d.get('url')):
                    e['url'] = d['url']
                if n_ == 'schreiber' and isinstance(d, dict) and isinstance(d.get('an'), list):
                    e['an'] = [x for x in d['an'] if x in SCHREIBER_NAMEN]
            except (OSError, ValueError, UnicodeDecodeError):
                e['unlesbar'] = True
        A[n_] = e
    return A


def selbsttest():
    T = []
    def ck(c, n):
        T.append((bool(c), n))
    ck(pruefe('evcc', 'http://192.0.2.20:7070')[0] == {'url': 'http://192.0.2.20:7070'}, 'evcc: IPv4 mit Port')
    ck(pruefe('evcc', {'url': 'http://evcc.local'})[0] == {'url': 'http://evcc.local'}, 'evcc: Name ohne Port')
    for b_ in ('https://x:7070', 'http://u:p@x', 'http://x:7070/api', 'http://1.2.3', 'http://x:0', 'http://x:70000', '', None, {'url': 'http://x', 'p': 1}):
        ck(pruefe('evcc', b_)[0] is None, 'evcc: %r abgelehnt' % (b_,))
    tok = 'a' * 40
    ck(pruefe('tibber', tok)[0] == {'token': tok}, 'tibber: 40 Zeichen')
    for b_ in ('a' * 19, 'a' * 201, 'a b' * 10, 'a"' * 10, 'a\\' * 10, None):
        g_ = pruefe('tibber', b_)
        ck(g_[0] is None and (b_ is None or b_ not in g_[1]), 'tibber: %r abgelehnt, Grund ohne Wert' % ((b_ or '')[:6],))
    ck(pruefe('schreiber', 'ohne_rechner')[0] == {'fassung': 'SCHREIBER_V1', 'an': [n for n in SCHREIBER_NAMEN if n in SCHREIBER_OHNE_RECHNER]}, 'schreiber: Vorgabe ohne Rechner')
    ck(pruefe('schreiber', ['verteiler', 'tibber'])[0]['an'] == ['tibber', 'verteiler'], 'schreiber: Liste in fester Reihenfolge')
    for b_ in (['x'], ['tibber', 'tibber'], 'alles', {'an': []}, [1]):
        ck(pruefe('schreiber', b_)[0] is None, 'schreiber: %r abgelehnt' % (b_,))
    ck(pruefe('gen24', {})[0] is None, 'gen24 geht nicht ueber die Oberflaeche')
    with tempfile.TemporaryDirectory() as td:
        kf, da = os.path.join(td, 'konfig'), os.path.join(td, 'data')
        os.mkdir(kf); os.mkdir(da)
        ck(quelle(kf, da, 'evcc') is None and pfad(kf, da, 'evcc') == os.path.join(kf, 'evcc.json'), 'nichts da: Pfad im Konfigurationsordner')
        ck(schreiben(kf, da, 'tibber', tok) == (True, None), 'tibber geschrieben')
        p_ = os.path.join(da, ORDNER, 'tibber.json')
        ck(stat.S_IMODE(os.lstat(p_).st_mode) == 0o600 and stat.S_IMODE(os.lstat(os.path.join(da, ORDNER)).st_mode) == 0o700, 'Rechte 0600 / Ordner 0700')
        ck(json.load(open(p_)) == {'token': tok} and pfad(kf, da, 'tibber') == p_ and quelle(kf, da, 'tibber') == 'app', 'Inhalt, Pfad und Quelle app')
        ck('token' not in json.dumps(auskunft(kf, da)['tibber']) and tok not in json.dumps(auskunft(kf, da)), 'Auskunft ohne Token')
        ck(schreiben(kf, da, 'evcc', 'http://evcc:7070') == (True, None) and auskunft(kf, da)['evcc'] == {'quelle': 'app', 'url': 'http://evcc:7070'}, 'evcc in der Auskunft')
        ck(schreiben(kf, da, 'evcc', 'http://evcc:7070/x')[0] is False and json.load(open(os.path.join(da, ORDNER, 'evcc.json')))['url'] == 'http://evcc:7070', 'abgelehnt aendert nichts')
        open(os.path.join(kf, 'evcc.json'), 'w').write('{"url": "http://andere"}')
        ok_, g_ = schreiben(kf, da, 'evcc', 'http://evcc2:7070')
        ck(not ok_ and 'Konfigurationsordner' in g_ and pfad(kf, da, 'evcc') == os.path.join(kf, 'evcc.json') and quelle(kf, da, 'evcc') == 'konfig', 'Konfigurationsordner geht vor, die App schreibt nicht')
        ck(loeschen(kf, da, 'evcc')[0] is False and os.path.exists(os.path.join(kf, 'evcc.json')), 'loeschen laesst den Konfigurationsordner')
        ck(loeschen(kf, da, 'tibber') == (True, None) and quelle(kf, da, 'tibber') is None, 'loeschen des App-Werts')
        d2 = os.path.join(td, 'data2'); k2 = os.path.join(td, 'konfig2'); os.mkdir(d2); os.mkdir(k2)
        ck(loeschen(k2, d2, 'evcc') == (True, None) and not entfernt(d2, 'evcc'), 'EVCC_WEG_V1 nichts da, nichts entfernt')
        ck(schreiben(k2, d2, 'evcc', 'http://192.0.2.21:7070')[0] and not entfernt(d2, 'evcc') and loeschen(k2, d2, 'evcc')[0] and entfernt(d2, 'evcc') and loeschen(k2, d2, 'evcc')[0] and entfernt(d2, 'evcc')
           and not entfernt(d2, 'tibber') and quelle(k2, d2, 'evcc') is None and auskunft(k2, d2)['evcc'] == {'quelle': None, 'entfernt': True} and auskunft(k2, d2)['tibber'] == {'quelle': None}, 'EVCC_WEG_V1 entfernt bleibt gemerkt, auch nach dem zweiten Loeschen')
        ck(schreiben(k2, d2, 'evcc', 'http://192.0.2.22:7070')[0] and not entfernt(d2, 'evcc') and os.listdir(ordner(d2)) == ['evcc.json'], 'EVCC_WEG_V1 neu gesetzt: vergessen')
        ck(not [x for x in os.listdir(os.path.join(da, ORDNER)) if x.startswith('.')], 'keine Reste')
    f = [n for c, n in T if not c]
    for c, n in T:
        print(('ok    ' if c else 'FEHL  ') + n)
    print('ZUGANG_APP SELBSTTEST: %d ok / %d FEHL' % (len(T) - len(f), len(f)))
    return not f


if __name__ == '__main__':
    if sys.argv[1:] == ['--selbsttest']:
        sys.exit(0 if selbsttest() else 1)
    print(__doc__)
