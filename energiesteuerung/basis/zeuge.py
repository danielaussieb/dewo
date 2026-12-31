# -*- coding: ascii -*-
"""basis.zeuge -- ZEUGE_APP_V1 (25.12.2026): was bisher nur ein eigener Rechner neben der App sah (platte.py), misst die App selbst. Leser: motor/waechter.py.

(1) kanaele(): stellen Hausakku, Ladeziel und Zusatzakku, was der Plan vorgibt? Quelle ist die Auskunft der App (<heim>/stellwege.json, APP_STELLWEGE_V1), das Urteil dasselbe wie
    in platte.py _app_einer/_kanal_urteil. Alle anderen Geraete prueft der Waechter schon an ihrem eigenen Kanal.
(2) sperre(): Not-Aus, nach Absturz oder Selbsttest abgeschaltete Stellwege (basis.treiber.sperre_lesen), nur fuer diese drei.
(3) notabschaltung(): manche Schalter gehen nach fester Zeit von selbst aus. Das ist der einzige Schutz, der wirkt, wenn Home Assistant samt App ausfaellt, und niemand merkt es, wenn er
    nach einem Update oder Zuruecksetzen fehlt. Shelly sagt den Wert selbst (nur GET, nur im eigenen Netz, ohne Zugangsdaten); die Adresse kennt Home Assistant. Gemeldet wird nur eine
    AENDERUNG: gab es die Zeit nie, ist das kein Fehler. Eine gewollte neue Zeit gilt nach ANNEHMEN_S als richtig.
(4) platz(): freier Speicher auf dem Geraet, auf dem Home Assistant und die App laufen.

Alles nur lesend (ausser dem eigenen Merker), nichts wirft nach aussen. Nur Standardbibliothek. Aufruf: python3 -B basis/zeuge.py --selbsttest | --mutanten
"""
import datetime as dt
import ipaddress
import json
import os
import re
import shutil
import sys
import tempfile
import threading
import time
import urllib.parse
import urllib.request

FASSUNG = 'ZEUGE_APP_V1'
AUSKUNFT, AUSKUNFT_FASSUNG = 'stellwege.json', 'APP_STELLWEGE_V1'
STELLWEGE = (('hausakku', 'Hausakku'), ('ladeziel', 'Ladeziel des Hausakkus'), ('d2', 'Zusatzakku'))   # nur sie stellt die App ueber ihre Manager
# eine Ursache, eine Meldung: steht im Waechter schon ein Befund mit diesem Anfang, schweigt der Eintrag (wie platte.py TREIBER)
FOLGE = {('hausakku', 'rueckfall'): ['BYD-Manager im Rueckfall'], ('ladeziel', 'ohne_ziel'): ['LXC zeitreihe']}
AUSKUNFT_MAX_MIN = 30    # die App schreibt sie mindestens alle 15 min
KANAL_MAX_MIN = 45       # wie lxc_max_min im Waechter; die Manager laufen alle 15 min
ZUKUNFT_MIN = 5
NACH_MIN = 5             # so lange nach dem Abschalten darf ein laufender Manager noch fertig werden
SPIEL_MIN = 20
MAX_BYTES = 4 * 1024 * 1024
PLAN_RE = re.compile(r'^RUECKFALL: (?:Absicht: |Verteiler-Stand der |Verteiler: stand unlesbar \(|Verteiler meldet \(|Verteiler nicht lesbar: )'
                     r'(?:keine Absicht \(|Absicht ist kein Objekt|Absicht hat Fassung |Absicht ohne echten Zeitstempel|Absicht alt \(|'
                     r'Absicht-Zeitstempel [0-9]+ min in der Zukunft|Absicht meldet |Plan der Absicht meldet |Absicht ohne stellwege)')
ENDE_RE = re.compile(r' -- (?:eigene Rechnung\Z|alte Politik\Z|Normalzustand\b)')
OHNE_ZIEL = 'nicht gefragt -- '

MERKER, MERKER_FASSUNG = os.path.join('motor', 'notabschaltung.json'), 'NOTABSCHALTUNG_V1'
LESEN_S = 1740.0         # alle halbe Stunde (der Waechter laeuft alle 5 min)
NOCHMAL_S = 240.0        # nach einer Abweichung oder einem Fehlschlag beim naechsten Lauf wieder
BLIND_S = 86400.0        # so lange nicht lesbar, dann ein Hinweis
ANNEHMEN_S = 7 * 86400.0  # so lange gemeldet, dann ist die neue Zeit gewollt; gezaehlt wird nur, waehrend die App laeuft
TAKT_MAX_S = 3600.0      # so viel zaehlt hoechstens zwischen zwei Lesungen
BEHALTEN_S = 30 * 86400.0  # so lange bleibt gemerkt, was gerade kein Schalter der App ist (ausgeschaltet, Liste nicht lesbar)
GRUND_LAENGE = 80
FRIST_S, STUECK_S, GERAETE_MAX = 4.0, 3.0, 12
ENTITY_RE = re.compile(r'switch\.[a-z0-9_]{1,200}\Z')


# ---------------------------------------------------------------- (1) und (2): die Stellwege der App
def _zeit(s):
    try:
        t = dt.datetime.fromisoformat(s.replace('Z', '+00:00')) if isinstance(s, str) else None
        return t if t is not None and t.tzinfo is not None else None
    except ValueError:
        return None


def _laie(s, n=110):
    return ' '.join(str(s).replace('Absicht', 'Vorgabe').replace('Stellweg', 'Teil').split())[:n]


def _iso(t):
    return t.isoformat(timespec='seconds')


def _ohne_ende(g):
    """der Grund eines Rueckfalls ohne sein Ende (' -- Normalzustand ...')"""
    schutz = len('nicht gefragt') if g.startswith(OHNE_ZIEL) else -1
    e = [m.start() for m in ENDE_RE.finditer(g) if m.start() != schutz]
    return g[:e[-1]] if e else g


def urteil(a, name, jetzt, stand, absicht):
    """ein Eintrag der Auskunft -> None (folgt dem Plan) | 'gesperrt' | 'nachlauf' | (art, text, stand, grund). absicht() -> (gut True|False|None, Zeitstempel, Grund) der Vorgabe von jetzt"""
    unklar = name + ': ob die Vorgabe aus dem Plan befolgt wird, ist unklar: '
    k = a.get('kanal')
    if a.get('scharf') is not True:
        if a.get('gesperrt') is not True:
            g = a.get('grund') or 'ohne Grund'
            return 'app', unklar + 'eingeschaltet, stellt aber nicht. Meist hilft es, die App neu zu starten (' + _laie(g, 60) + ')', None, g
        st = _zeit(k.get('stand')) if isinstance(k, dict) else None
        if (st is not None and re.match(r'OK\b', str(k.get('status'))) and k.get('betrieb') == 'scharf' and st > stand - dt.timedelta(minutes=SPIEL_MIN)):
            seit = _zeit(a.get('gesperrt_seit'))
            if seit is not None and st >= seit + dt.timedelta(minutes=NACH_MIN):
                return ('sperre_ignoriert', '%s stellt weiter nach Plan, obwohl abgeschaltet (abgeschaltet seit %s, letzte Meldung %s)'
                        % (name, seit.astimezone().strftime('%H:%M'), st.astimezone().strftime('%H:%M')), _iso(st), 'gesperrt')
        return 'gesperrt'
    if not isinstance(k, dict):
        return 'fehlt', unklar + 'die Meldung fehlt', None, 'fehlt'
    st = _zeit(k.get('stand'))
    if st is None:
        return 'unlesbar', unklar + 'die Meldung hat keinen echten Zeitstempel', None, 'stand'
    alter = (jetzt - st).total_seconds() / 60.0
    if alter > KANAL_MAX_MIN:
        return 'alt', unklar + 'letzte Meldung vor %d min (Grenze %d)' % (alter, KANAL_MAX_MIN), _iso(st), 'alt'
    if alter < -ZUKUNFT_MIN:
        return 'unlesbar', unklar + 'der Zeitstempel der Meldung liegt %d min in der Zukunft' % -alter, _iso(st), 'zukunft'
    s = k.get('status')
    if not isinstance(s, str) or not s.strip():
        return 'unlesbar', unklar + 'die Meldung hat keinen Status', _iso(st), 'status'
    if re.match(r'OK\b', s):
        return None
    if s.startswith('SCHATTEN'):
        return 'schatten', '%s folgt der Vorgabe aus dem Plan nicht, obwohl freigegeben: %s' % (name, _laie(s[len('SCHATTEN'):].lstrip(': '))), _iso(st), s
    if not s.startswith('RUECKFALL'):
        return 'unlesbar', unklar + 'die Meldung sagt ' + _laie(s), _iso(st), s
    g = _ohne_ende(s[len('RUECKFALL'):].lstrip(': '))
    if g.startswith(OHNE_ZIEL):
        return 'ohne_ziel', '%s stellt nach Sicherheitsregeln: die Rechnung hatte kein Ziel -- %s' % (name, _laie(g[len(OHNE_ZIEL):])), _iso(st), g
    if PLAN_RE.match(s):
        gut, a_stand, a_grund = absicht()
        if gut is True and a_stand is not None and a_stand > st:
            return 'nachlauf'   # die Vorgabe ist wieder gut: der naechste Lauf liest sie
        if gut is not True:
            return 'plan', name, _iso(st), a_grund if gut is False else g
    return 'rueckfall', '%s stellt nach Sicherheitsregeln: %s -- die Vorgabe aus dem Plan gilt dort gerade nicht' % (name, _laie(g)), _iso(st), g


def _absicht(steller_home, jetzt):
    try:
        from basis import treiber as T
        a, g = T.absicht_lesen(os.path.join(steller_home, 'verteiler', 'absicht.json'), jetzt)
        return (False, None, str(g)) if a is None else (True, _zeit(a.get('stand')), str(g))
    except Exception as x:   # noqa: BLE001
        return None, None, 'Absicht nicht pruefbar (%s)' % type(x).__name__


def _json(pfad):
    if os.path.islink(pfad) or os.path.getsize(pfad) > MAX_BYTES:
        raise ValueError('Verweis oder zu gross')
    with open(pfad, encoding='utf-8') as f:
        return json.load(f)


def kanaele(home, steller_home, jetzt, absicht=None):
    """-> {'treiber_status', 'treiber_befunde', 'eingerichtet': [stellweg]}. jetzt: datetime mit Zeitzone. Was noch nie lief (neues Haus, vor dem
    ersten Schalt-Test), nennt die Auskunft nicht eingerichtet; was der Mensch ausschaltete, gesperrt. Wirft nie."""
    try:
        try:
            d = _json(os.path.join(home, AUSKUNFT))
        except FileNotFoundError:
            return {'treiber_status': 'OK: 0 geprueft', 'treiber_befunde': [], 'eingerichtet': []}
        sw = d.get('stellwege') if isinstance(d, dict) and d.get('fassung') == AUSKUNFT_FASSUNG else None
        if not isinstance(sw, dict):
            return {'treiber_status': 'FEHLER: die App gibt keine Auskunft (fremd oder kaputt)', 'treiber_befunde': [], 'eingerichtet': []}
        da = [(n, w) for n, w in STELLWEGE if isinstance(sw.get(n), dict) and sw[n].get('eingerichtet') is True]
        namen = [n for n, _w in da]
        if not da:
            return {'treiber_status': 'OK: 0 geprueft', 'treiber_befunde': [], 'eingerichtet': []}
        st = _zeit(d.get('stand'))
        alter = (jetzt - st).total_seconds() / 60.0 if st is not None else None
        if alter is None or not -ZUKUNFT_MIN <= alter <= AUSKUNFT_MAX_MIN:
            return {'treiber_status': 'FEHLER: die Auskunft der App ist ' + ('ohne Zeit' if alter is None else '%d min alt' % alter if alter > 0 else 'aus der Zukunft'),
                    'treiber_befunde': [], 'eingerichtet': namen}
        merk = []

        def vorgabe():
            if not merk:
                merk.append((absicht or _absicht)(steller_home, jetzt))
            return merk[0]
        bef, plan, n = [], [], 0
        for s_, name in da:
            u = urteil(sw[s_], name, jetzt, st, vorgabe)
            n += 1
            if not isinstance(u, tuple):
                continue
            if u[0] == 'plan':
                plan.append((s_,) + u)
            else:
                bef.append({'stellweg': s_, 'art': u[0], 'text': u[1][:220], 'stand': u[2], 'folge': FOLGE.get((s_, u[0]), [])})
        k = len(bef) + len(plan)
        if plan:   # eine Ursache, eine Meldung
            w = [p[2] for p in plan]
            wer = w[0] + ' stellt' if len(w) == 1 else ', '.join(w[:-1]) + ' und ' + w[-1] + ' stellen'
            bef.append({'stellweg': '+'.join(p[0] for p in plan), 'art': 'plan', 'stand': min(p[3] for p in plan), 'folge': [],
                        'text': ('Die Vorgabe aus dem Plan kommt nicht an -- %s nach Sicherheitsregeln (%s)' % (wer, _laie(plan[0][4], 90)))[:220]})
        return {'treiber_status': 'BEFUND: %d von %d' % (k, n) if bef else 'OK: %d geprueft' % n, 'treiber_befunde': bef, 'eingerichtet': namen}
    except Exception as x:   # noqa: BLE001
        return {'treiber_status': 'FEHLER: %s' % type(x).__name__, 'treiber_befunde': [], 'eingerichtet': []}


def sperre(home, da, lesen=None):
    """-> das Attribut sperre wie von platte.py: {not_aus_seit, not_aus_von, aus, absturz, nachlauf, selbsttest}, die letzten vier nur fuer die Stellwege in da; None, wenn die
    Sperre nicht lesbar ist (das meldet der Waechter selbst). Wirft nie."""
    try:
        if lesen is None:
            from basis import treiber as T
            lesen = T.sperre_lesen
        sp = lesen(home)
        na = sp.get('not_aus')
        if sp.get('alle_aus') or na is not None and not na.get('seit'):
            return None
        e = {n: str((x or {}).get('grund') or '') for n, x in (sp.get('eintraege') or {}).items() if n in da}
        # der Waechter liest aus dem Grund, was sich geaendert hat ('Selbsttest: <Merkmal> ...'); sperre_lesen nennt in 'aus' nur Zeit und Person
        aus = {n: (e.get(n) if (e.get(n) or '').startswith('Selbsttest:') else g) for n, g in (sp.get('aus') or {}).items() if n in da}
        return {'not_aus_seit': na.get('seit') if na else None, 'not_aus_von': na.get('von') if na else None, 'aus': aus, 'nachlauf': [],
                'absturz': sorted(n for n, g in e.items() if g.startswith('Motor nach Absturz')), 'selbsttest': sorted(n for n, g in e.items() if g.startswith('Selbsttest:'))}
    except Exception:   # noqa: BLE001
        return None


# ---------------------------------------------------------------- (3) Notabschaltung am Schalter
def vorlage(entities):
    """die Vorlage fuer POST /api/template -> [[entity, Hersteller, Adresse], ...]"""
    return ('{% set o = namespace(l=[]) %}{% for e in ' + json.dumps([e for e in entities if ENTITY_RE.match(e)][:GERAETE_MAX])
            + " %}{% set o.l = o.l + [[e, device_attr(e, 'manufacturer'), device_attr(e, 'configuration_url')]] %}{% endfor %}{{ o.l | to_json }}")


def adresse(url):
    """configuration_url -> 'http://host[:port]' oder None: nur http, nur im eigenen Netz, ohne Zugangsdaten"""
    try:
        u = urllib.parse.urlsplit(url)
        if u.scheme != 'http' or u.username or u.password or not u.hostname:
            return None
        h, port = u.hostname, u.port
        try:
            ip = ipaddress.ip_address(h)
            if ip.version != 4 or not ip.is_private or ip.is_loopback or ip.is_unspecified or ip.is_link_local or ip.is_multicast:
                return None
        except ValueError:
            if re.match(r'(0x|[0-9]+(\.|\Z))', h) or not re.match(r'[a-z0-9-]{1,63}(\.local|\.lan|\.fritz\.box|\.home\.arpa)?\Z', h) or h == 'localhost':
                return None
        return 'http://' + h + (':%d' % port if port else '')
    except (TypeError, ValueError, AttributeError):
        return None


def _hole(url):
    """GET -> JSON; ohne Proxy, ohne Umleitung, Gesamtfrist FRIST_S, hoechstens 256 kB. Wirft."""
    erg, ende = {}, time.monotonic() + FRIST_S

    class KeinUmweg(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k):
            return None

    def tu():
        try:
            op = urllib.request.build_opener(urllib.request.ProxyHandler({}), KeinUmweg())
            with op.open(urllib.request.Request(url, headers={'Accept': 'application/json'}), timeout=STUECK_S) as f:
                b = b''
                while len(b) <= 262144 and time.monotonic() < ende:
                    s = f.read1(65536)
                    if not s:
                        break
                    b += s
            erg['j'] = json.loads(b.decode('utf-8', 'replace'))
        except Exception as x:   # noqa: BLE001
            erg['x'] = type(x).__name__
    th = threading.Thread(target=tu, daemon=True)
    th.start()
    th.join(FRIST_S)
    if 'j' not in erg:
        raise OSError(erg.get('x') or 'keine Antwort')
    return erg['j']


def shelly_aus_s(basis, hole):
    """-> [Sekunden bis zum Selbst-Aus (0: keines)] je Kanal, gelesen am Geraet. Welcher zur Entity gehoert, sagt Home Assistant hier nicht: es zaehlen alle. Wirft LookupError mit Grund, wenn es das nicht sagt."""
    i = hole(basis + '/shelly')
    if not isinstance(i, dict) or not ({'type', 'gen', 'app', 'model'} & set(i)):
        raise LookupError('kein Shelly')
    if i.get('auth') is True or i.get('auth_en') is True:
        raise LookupError('mit Kennwort geschuetzt')
    if int(i.get('gen') or 1) >= 2:
        c = hole(basis + '/rpc/Shelly.GetConfig')
        K = [float(x.get('auto_off_delay') or 0) if x.get('auto_off') is True else 0.0 for n, x in sorted(c.items()) if n.startswith('switch:') and isinstance(x, dict)]
    else:
        K = [float(x.get('auto_off') or 0) for x in hole(basis + '/settings').get('relays') or []]
    if not K:
        raise LookupError('kein Schalter')
    return K


def _zahlen(x):
    return [float(y) for y in x] if isinstance(x, list) and all(isinstance(y, (int, float)) and not isinstance(y, bool) and 0 <= y < 1e9 for y in x) else []


def _zeitpunkt(x, jetzt):
    return x if isinstance(x, (int, float)) and not isinstance(x, bool) and x <= jetzt else None


def _sauber(m, jetzt):
    """ein Eintrag des Merkers, jedes Feld mit brauchbarem Wert"""
    m = m if isinstance(m, dict) else {}
    soll = _zahlen(m.get('soll'))
    return {'soll': soll if any(soll) else [], 'ist': _zahlen(m.get('ist')), 'gelesen': _zeitpunkt(m.get('gelesen'), jetzt), 'versuch': _zeitpunkt(m.get('versuch'), jetzt),
            'grund': m['grund'] if isinstance(m.get('grund'), str) else None, 'ab': _zeitpunkt(m.get('ab'), jetzt), 'dauer': (_zahlen([m.get('dauer')]) or [0.0])[0]}


def merken(m, K, grund, jetzt):
    """rein: der Merker eines Geraets nach einer Lesung (K: Sekunden je Kanal, oder None mit Grund) -> neuer Merker {soll, ist, gelesen, versuch, grund, ab, dauer}. ab: seit wann eine
    Zeit anders ist, dauer: wie lange die App das schon sieht. Was im alten Merker kaputt ist, faengt von vorn an."""
    n = _sauber(m, jetzt)
    v = n['versuch']
    n.update(versuch=jetzt, grund=None)
    if K is None:
        n['grund'] = str(grund)[:GRUND_LAENGE]
        if n['gelesen'] is None and n['soll']:
            n['gelesen'] = jetzt
        return n
    alt = n['soll'] if len(n['soll']) == len(K) else [0.0] * len(K)   # andere Bauart: von vorn
    neu, anders = [], False
    for a, s in zip(alt, K):
        if s > 0 and (a <= 0 or a / 2.0 <= s <= a * 2.0):   # zum ersten Mal gesehen, oder etwa wie bisher
            neu.append(s)
        else:
            neu.append(a)
            anders = anders or a > 0   # gab es nie eine, ist nichts anders
    if anders:
        n['dauer'] = n['dauer'] + min(jetzt - v, TAKT_MAX_S) if n['ab'] is not None and v is not None else 0.0
        n['ab'] = n['ab'] if n['ab'] is not None else jetzt
        if n['dauer'] >= ANNEHMEN_S:
            neu, anders = list(K), False
    if not anders:
        n.update(ab=None, dauer=0.0)
    n.update(soll=neu if any(neu) else [], ist=list(K), gelesen=jetzt)
    return n


def _kanal(m):
    """der Kanal, um den es geht -> (soll, ist): der seine Zeit verlor, sonst einer mit anderer, sonst der erste mit einer"""
    P = [(a, b) for a, b in zip(m['soll'], m['ist'] if len(m['ist']) == len(m['soll']) else m['soll']) if a > 0]
    return next((p for p in P if p[1] <= 0), None) or next((p for p in P if not p[0] / 2.0 <= p[1] <= p[0] * 2.0), P[0])


def notabschaltung(home, jetzt, schalter, frage, hole=None):
    """schalter: [{'entity', 'name'}]; frage(vorlage) -> Antwort von Home Assistant. -> [{entity, name, soll, ist, ab, blind}] fuer alle Schalter, von denen man eine Zeit kennt.
    Der Merker <home>/motor/notabschaltung.json traegt, was galt. Wirft nie."""
    try:
        p = os.path.join(home, MERKER)
        try:
            alt = _json(p)
            alt = alt['schalter'] if alt.get('fassung') == MERKER_FASSUNG and isinstance(alt.get('schalter'), dict) else {}
        except (OSError, ValueError, KeyError, AttributeError, TypeError):
            alt = {}
        S = {x['entity']: x['name'] for x in schalter if isinstance(x.get('entity'), str) and ENTITY_RE.match(x['entity'])}
        M = {e: _sauber(m, jetzt) for e, m in alt.items() if isinstance(m, dict) and (e in S or jetzt - (_zeitpunkt(m.get('versuch'), jetzt) or 0) < BEHALTEN_S)}

        def faellig(m):
            v = m.get('versuch')
            return not isinstance(v, (int, float)) or v > jetzt + 60 or jetzt - v >= (NOCHMAL_S if m.get('ab') or m.get('grund') and m.get('soll') else LESEN_S)
        F = [e for e in sorted(S) if faellig(M.get(e) or {})][:GERAETE_MAX]
        if F:
            A = {}
            try:
                r = frage(vorlage(F))
                r = json.loads(r) if isinstance(r, str) else r
                A = {x[0]: x for x in r if isinstance(x, list) and len(x) == 3}
            except Exception:   # noqa: BLE001 -- Home Assistant antwortet gerade nicht
                pass
            for e in F:
                x, b, s, g = A.get(e), None, None, 'Home Assistant nennt das Geraet nicht'
                if x and str(x[1]).lower().startswith(('shelly', 'allterco')):
                    b = adresse(x[2])
                    g = 'ohne Adresse im eigenen Netz'
                elif x:
                    g = 'kein Shelly'
                if b:
                    try:
                        s, g = shelly_aus_s(b, hole or _hole), None
                    except LookupError as y:
                        g = str(y.args[0])
                    except Exception as y:   # noqa: BLE001
                        g = 'antwortet nicht (%s)' % type(y).__name__
                M[e] = merken(M.get(e), s, g, jetzt)
        if F or M != alt:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            fd, tmp = tempfile.mkstemp(prefix='.notabschaltung_', dir=os.path.dirname(p))
            try:
                with os.fdopen(fd, 'w', encoding='ascii') as f:
                    json.dump({'fassung': MERKER_FASSUNG, 'schalter': M}, f, sort_keys=True, indent=1)
                os.replace(tmp, p)
            except BaseException:
                os.unlink(tmp)
                raise
        return [dict(zip(('soll', 'ist'), _kanal(m)), ab=m['ab'], grund=m['grund'], entity=e, name=S[e], blind=bool(m['grund'] and jetzt - (m['gelesen'] or jetzt) >= BLIND_S))
                for e, m in sorted(M.items()) if e in S and m.get('soll')]
    except Exception:   # noqa: BLE001
        return []


# ---------------------------------------------------------------- (4) Platz
def platz(ordner):
    """-> freier Speicher in GB (GiB wie df) oder None"""
    try:
        return round(shutil.disk_usage(ordner).free / 1024.0 ** 3, 1)
    except OSError:
        return None


def __getattr__(name):   # PRUEFTEIL_V1: Selbsttest und Attrappen liegen in pruef/zeuge_teil.py und kommen erst, wenn jemand sie braucht
    if name not in ('selbsttest', 'mutanten', 'MUTANTEN'):
        raise AttributeError(name)
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'zeuge', name)


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    sys.exit(__getattr__('selbsttest')() if '--selbsttest' in sys.argv else __getattr__('mutanten')() if '--mutanten' in sys.argv else 2)
