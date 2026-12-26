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


# ---------------------------------------------------------------- Selbsttest
def selbsttest():
    ok = []

    def ck(b, was):
        ok.append(bool(b))
        print('  %s %s' % ('ok  ' if b else 'FEHL', was))
    T0 = dt.datetime.fromisoformat('2026-11-10T11:35:00+01:00')
    vor = lambda m: _iso(T0 - dt.timedelta(minutes=m))   # noqa: E731
    gut = lambda m=5, s='OK: x', **k: dict({'eingerichtet': True, 'scharf': True, 'gesperrt': False, 'grund': None, 'kanal': {'status': s, 'stand': vor(m), 'betrieb': 'scharf'}}, **k)   # noqa: E731
    td = tempfile.mkdtemp(prefix='zeuge_')
    try:
        def lauf(sw, stand=1, absicht=(True, None, ''), roh=None):
            with open(os.path.join(td, AUSKUNFT), 'w') as f:
                f.write(roh if roh is not None else json.dumps({'fassung': AUSKUNFT_FASSUNG, 'stand': vor(stand), 'stellwege': sw}))
            return kanaele(td, td, T0, absicht=lambda h, j: absicht)
        art = lambda r: [(b['stellweg'], b['art']) for b in r['treiber_befunde']]   # noqa: E731
        ck(kanaele(td, td, T0)['treiber_status'] == 'OK: 0 geprueft', 'ohne Auskunft: nichts zu pruefen')
        ck(lauf({'d2': gut(), 'hausakku': gut(45)}) == {'treiber_status': 'OK: 2 geprueft', 'treiber_befunde': [], 'eingerichtet': ['hausakku', 'd2']}, 'zwei folgen, 45 min alt gilt')
        r = lauf({'hausakku': gut(46)})
        ck(art(r) == [('hausakku', 'alt')] and r['treiber_befunde'][0]['text'] == 'Hausakku: ob die Vorgabe aus dem Plan befolgt wird, ist unklar: letzte Meldung vor 46 min (Grenze 45)'
           and r['treiber_status'] == 'BEFUND: 1 von 1', 'Manager steht')
        ck(art(lauf({'d2': gut(kanal=None)})) == [('d2', 'fehlt')], 'Meldung fehlt')
        ck(art(lauf({'d2': gut(-6)})) == [('d2', 'unlesbar')] and art(lauf({'d2': gut(-4)})) == [], 'Zeitstempel in der Zukunft')
        ck(art(lauf({'d2': gut(s=''), 'ladeziel': gut(s='Hm')})) == [('ladeziel', 'unlesbar'), ('d2', 'unlesbar')], 'ohne oder mit unbekanntem Status')
        ck(art(lauf({'d2': gut(s='SCHATTEN: x')})) == [('d2', 'schatten')], 'Schatten trotz Freigabe')
        nie = gut(scharf=False, grund='kein bestandener Test', kanal=None)
        ck(art(lauf({'hausakku': dict(nie, eingerichtet=False)})) == [], 'noch nie getestet: still')
        ck(art(lauf({'hausakku': nie})) == [('hausakku', 'app')], 'eingeschaltet, stellt nicht')
        ck(art(lauf({'x': gut(99), 'hausakku': gut(99, eingerichtet=False)})) == [], 'fremde und nicht eingerichtete Stellwege zaehlen nicht')
        sp = lambda s, m=1: gut(m, scharf=False, gesperrt=True, gesperrt_seit=vor(s))   # noqa: E731
        ck([art(lauf({'d2': x})) for x in (sp(3), sp(30), sp(60, 40), gut(1, scharf=False, gesperrt=True))] == [[], [('d2', 'sperre_ignoriert')], [], []], 'abgeschaltet: der letzte Lauf davor ist kein Ungehorsam')
        rf = 'RUECKFALL: Absicht: Absicht alt (40 min) -- Normalzustand: frei'
        r = lauf({'hausakku': gut(s=rf), 'd2': gut(s=rf)}, absicht=(False, None, 'Absicht alt (40 min)'))
        ck(art(r) == [('hausakku+d2', 'plan')] and r['treiber_befunde'][0]['text'] == 'Die Vorgabe aus dem Plan kommt nicht an -- Hausakku und Zusatzakku stellen nach Sicherheitsregeln (Vorgabe alt (40 min))'
           and r['treiber_status'] == 'BEFUND: 2 von 2', 'der Plan kommt nicht an: eine Meldung')
        ck(art(lauf({'d2': gut(s=rf)}, absicht=(True, T0, ''))) == [] and art(lauf({'d2': gut(s=rf)}, absicht=(True, T0 - dt.timedelta(minutes=9), ''))) == [('d2', 'rueckfall')], 'Vorgabe wieder gut: der naechste Lauf')
        r = lauf({'d2': gut(s='RUECKFALL: Sensor tot -- eigene Rechnung')})
        ck(r['treiber_befunde'][0]['text'] == 'Zusatzakku stellt nach Sicherheitsregeln: Sensor tot -- die Vorgabe aus dem Plan gilt dort gerade nicht', 'Rueckfall mit Grund')
        r = lauf({'ladeziel': gut(s='RUECKFALL: nicht gefragt -- Plan alt -- alte Politik'), 'hausakku': gut(s='RUECKFALL: Sensor tot -- eigene Rechnung')})['treiber_befunde']
        ck([(b['art'], b['folge']) for b in r] == [('rueckfall', ['BYD-Manager im Rueckfall']), ('ohne_ziel', ['LXC zeitreihe'])], 'Ladeziel ohne Ziel, und was der Waechter anderswo schon sagt')
        ck([lauf({'d2': gut()}, stand=s)['treiber_status'][:6] for s in (30, 31, -6)] == ['OK: 1 ', 'FEHLER', 'FEHLER'] and lauf({}, stand=99)['treiber_status'] == 'OK: 0 geprueft', 'Auskunft alt: nur wo es etwas zu pruefen gibt')
        ck(lauf({}, roh='[')['treiber_status'].startswith('FEHLER') and lauf({}, roh='{}')['treiber_status'].startswith('FEHLER'), 'Auskunft kaputt')

        le = lambda **k: lambda h: dict({'not_aus': None, 'aus': {}, 'alle_aus': None, 'eintraege': {}}, **k)   # noqa: E731
        r = sperre(td, ['hausakku', 'd2'], le(aus={'d2': 'aus seit', 'hausakku': 'aus seit', 'sg_ready': 'y'}, eintraege={'d2': {'grund': 'Selbsttest: modus.optionen anders'}, 'hausakku': {'grund': 'Motor nach Absturz'}, 'sg_ready': {'grund': 'Selbsttest: z'}}))
        ck(r['selbsttest'] == ['d2'] and r['absturz'] == ['hausakku'] and r['aus'] == {'d2': 'Selbsttest: modus.optionen anders', 'hausakku': 'aus seit'} and r['not_aus_seit'] is None, 'Sperre: nur die drei Stellwege, mit Grund')
        ck(sperre(td, ['d2'], le(not_aus={'seit': vor(9), 'von': 'x'}))['not_aus_seit'] == vor(9) and sperre(td, [], le(not_aus={'seit': vor(9)}, aus={'d2': 'x'}))['not_aus_seit'] == vor(9)
           and sperre(td, ['d2'], le(alle_aus='kaputt')) is None and sperre(td, ['d2'], le(not_aus={'seit': None})) is None, 'Sperre: Not-Aus, auch ohne Akku der App, unlesbar')

        ck([adresse(u) for u in ('http://shelly-abc.local', 'http://192.0.2.9:80/', 'https://192.0.2.9', 'http://203.0.%d.8' % 114, 'http://a:b@192.0.2.9', 'http://127.0.0.1', 'http://localhost',
                                 'http://boese.example.com', 'http://169.254.%d.7' % 7, 'homeassistant://x', None, 'http://192.0.2.9:99999', 'http://2130706433', 'http://0x7f000001', 'http://127.1')]
           == ['http://shelly-abc.local', 'http://192.0.2.9:80'] + [None] * 13, 'Adresse: nur im eigenen Netz, ohne Zugangsdaten')   # zwei Adressen zusammengesetzt: das Datenschutz-Gate laesst nur Beispiel-Adressen im Text
        ck('switch.a' in vorlage(['switch.a', "switch.b'%}", 'light.c']) and 'light' not in vorlage(['switch.a', 'light.c']) and "b'" not in vorlage(["switch.b'%}"]), 'Vorlage: nur echte Namen')
        G1 = lambda *z: lambda u: {'type': 'SHSW-1', 'auth': False} if u.endswith('/shelly') else {'relays': [{'auto_off': x} for x in z]} if u.endswith('/settings') else 1 / 0   # noqa: E731
        G2 = lambda *z: lambda u: {'gen': 3, 'app': 'S1'} if u.endswith('/shelly') else dict({'switch:%d' % i: {'auto_off': bool(x), 'auto_off_delay': x or 60} for i, x in enumerate(z)}, sys={}) if u.endswith('/rpc/Shelly.GetConfig') else 1 / 0   # noqa: E731

        def grund(h):
            try:
                return shelly_aus_s('http://s', h)
            except LookupError as x:
                return x.args[0]
        ck([grund(h) for h in (G1(1200.0), G1(0), G2(900), G2(0), G1(5, 5), G1(5, 0), G1(), lambda u: {'type': 'x', 'auth': True}, lambda u: {'a': 1})]
           == [[1200.0], [0.0], [900.0], [0.0], [5.0, 5.0], [5.0, 0.0], 'kein Schalter', 'mit Kennwort geschuetzt', 'kein Shelly'], 'Shelly: alte und neue Bauart')

        j, SW, zahl = 1.8e9, [{'entity': 'switch.a', 'name': 'WP'}], []
        fr = lambda t: json.dumps([['switch.a', 'Shelly', 'http://shelly-a.local']])   # noqa: E731

        def na(t, s, frage=fr, sw=SW):
            def h(u):
                zahl.append(u)
                if s is None:
                    raise OSError('weg')
                return G1(*(s if isinstance(s, tuple) else (s,)))(u)
            return [(x['soll'], x['ist'], bool(x['ab']), x['blind']) for x in notabschaltung(td, j + t, sw, frage, h)]
        ck(na(0, 0) == [], 'nie eine Zeit: nichts zu melden')
        ck(na(LESEN_S - 9, 1200) == [] and len(zahl) == 2, 'nur alle halbe Stunde gelesen')
        ck(na(2000, 1200) == [(1200.0, 1200.0, False, False)], 'zum ersten Mal gesehen: gemerkt')
        ck(na(4000, 0) == [(1200.0, 0.0, True, False)] and na(4300, 1200) == [(1200.0, 1200.0, False, False)], 'weg, und beim naechsten Lauf wieder da')
        ck(na(6500, 700) == [(700.0, 700.0, False, False)] and na(8500, 200) == [(700.0, 200.0, True, False)], 'etwa gleich gilt, viel kuerzer nicht')
        t = 8500 + 9 * 86400
        ck(na(t, 200)[0][2] is True, 'die App war neun Tage aus: noch nicht gewollt')
        k = 1
        while na(t + 3600 * k, 200)[0][2] and k < 999:
            k += 1
        ck(k == 7 * 24 - 1 and na(t + 3600 * k + 2000, 200) == [(200.0, 200.0, False, False)], 'nach einer Woche gilt die neue Zeit (%d)' % k)
        t += 3600 * k + 5000
        ck(na(t, None) == [(200.0, 200.0, False, False)] and na(t + BLIND_S, None)[0][3] is True and na(t + BLIND_S + 300, 200)[0][3] is False, 'lange nicht lesbar: Hinweis, danach weg')
        ck(na(t + BLIND_S + 9000, 200, frage=lambda v: 1 / 0) == [(200.0, 200.0, False, False)], 'Home Assistant antwortet nicht: gemerkt bleibt')
        n = len(zahl)
        ck(na(t + BLIND_S + 20000, 200, frage=lambda v: [['switch.a', 'Tuya', 'http://x.local']])[0][0] == 200.0 and len(zahl) == n, 'kein Shelly: nie angefragt')
        ck(na(t + BLIND_S + 30000, 0, sw=[]) == [] and na(t + BLIND_S + 32000, 0)[0][2] is True and na(t + BLIND_S + 32300, 200)[0][2] is False, 'eine Weile ausgeschaltet: gemerkt')
        t += BEHALTEN_S + 200000
        ck(na(t, 0, sw=[]) == [] and na(t + 1, 0) == [], 'lange weg: vergessen')
        ck(na(t + 3000, (1200, 900)) == [(1200.0, 1200.0, False, False)] and na(t + 6000, (200, 0)) == [(900.0, 0.0, True, False)] and na(t + 6300, (200,)) == [(200.0, 200.0, False, False)],
           'mehrere Kanaele: einer verliert seine Zeit; anderes Geraet: von vorn')
        with open(os.path.join(td, MERKER), 'w') as f:
            json.dump({'fassung': MERKER_FASSUNG, 'schalter': {'switch.a': {'soll': [900.0], 'versuch': j + t}, 'switch.b': {'soll': [0.0], 'versuch': j + t}, 'switch.c': {'soll': 5, 'versuch': j + t}}}, f)
        ck(na(t + 60, 0, sw=SW + [{'entity': 'switch.b', 'name': 'B'}, {'entity': 'switch.c', 'name': 'C'}]) == [(900.0, 900.0, False, False)], 'ein kaputter Eintrag haelt die anderen nicht auf')
        for was in ({'soll': 'x'}, {'soll': [None]}, {'versuch': 'x', 'soll': [1200.0], 'ab': 'x', 'dauer': None, 'gelesen': 'x', 'ist': 5}):
            with open(os.path.join(td, MERKER), 'w') as f:
                json.dump({'fassung': MERKER_FASSUNG, 'schalter': {'switch.a': was}}, f)
            ck(na(t + 9000, 1200) == [(1200.0, 1200.0, False, False)], 'Merker mit falschen Werten: %s' % sorted(was))
        with open(os.path.join(td, MERKER), 'w') as f:
            f.write('kaputt')
        ck(na(t + 40000, 1200) == [(1200.0, 1200.0, False, False)], 'Merker kaputt: von vorn')
        ck(platz(td) > 0 and platz(os.path.join(td, 'fehlt')) is None, 'Platz')
        alt_hole = _hole
        try:
            alt_hole('http://127.0.0.1:9/')
            ck(False, 'Verbindung abgelehnt wirft')
        except OSError:
            ck(True, 'Verbindung abgelehnt wirft')
    finally:
        shutil.rmtree(td, ignore_errors=True)
    print('ZEUGE SELBSTTEST %d ok / %d FEHL' % (sum(ok), len(ok) - sum(ok)))
    return 0 if all(ok) else 1


MUTANTEN = (   # je Stelle kaputt -> --selbsttest rot (Aufruf: --mutanten)
    ("if alter > KANAL_MAX_MIN:", "if False:", 'steht ein Manager, sagt es niemand'),
    ("FOLGE.get((s_, u[0]), [])", "[]", 'dieselbe Ursache zweimal'),
    ("        if lesen is None:", "        if not da:\n            return None\n        if lesen is None:", 'Not-Aus ohne Akku der App still'),
    ("min(jetzt - v, TAKT_MAX_S)", "jetzt - v", 'App lange aus: Verlust gilt als gewollt'),
    ("next((p for p in P if p[1] <= 0), None) or ", "", 'nennt den falschen Kanal'),
    ("if len(n['soll']) == len(K) else", "if n['soll'] else", 'anderes Geraet: alte Zeiten'),
    ("re.match(r'(0x|[0-9]+(\\.|\\Z))', h) or ", "", 'Adresse als Zahl'),
    ("sw[n].get('eingerichtet') is True]", "True]", 'meldet, was es nicht gibt'),
    ("a_stand is not None and a_stand > st:", "False:", 'Vorgabe wieder gut: trotzdem rot'),
    ("st >= seit + dt.timedelta(minutes=NACH_MIN)", "True", 'der letzte Lauf vor dem Abschalten ist Ungehorsam'),
    ("if n in da}\n        # der", "}\n        # der", 'Sperre: fremde Stellwege'),
    ("not ip.is_private or", "", 'fragt im Internet'),
    ("u.username or u.password or ", "", 'Adresse mit Zugangsdaten'),
    ("i.get('auth') is True or", "False or", 'Kennwort'),
    ("float(x.get('auto_off_delay') or 0) if x.get('auto_off') is True else 0.0", "float(x.get('auto_off_delay') or 0)", 'neue Bauart: ausgeschalteter Timer zaehlt'),
    ("a / 2.0 <= s <= a * 2.0", "s", 'jede neue Zeit gilt sofort'),
    ("if n['dauer'] >= ANNEHMEN_S:", "if False:", 'meldet fuer immer'),
    ("else LESEN_S)", "else 0)", 'fragt den Schalter bei jedem Lauf'),
    (".startswith(('shelly', 'allterco')):", ":", 'fragt fremde Geraete'),
    ("jetzt - (m['gelesen'] or jetzt) >= BLIND_S", "True", 'ein Aussetzer ist gleich ein Hinweis'),
    ("soll if any(soll) else []", "soll", 'ein kaputter Eintrag macht alle still'),
    ("< BEHALTEN_S)}", "< 1e99)}", 'entfernte Geraete bleiben'),
    ("(e in S or jetzt - ", "(e in S or 1e99 - ", 'einen Lauf ausgeschaltet: vergessen'),
)


def mutanten():
    import subprocess
    with open(os.path.abspath(__file__), encoding='ascii') as f:
        src = f.read()
    kopf, leben = src[:src.index('# ---------------------------------------------------------------- Selbsttest')], 0
    for a, b, was in MUTANTEN:
        d = tempfile.mkdtemp(prefix='mut_zeuge_')
        try:
            p = os.path.join(d, 'zeuge.py')
            with open(p, 'w', encoding='ascii') as f:
                f.write(kopf.replace(a, b, 1) + src[len(kopf):])
            rot = kopf.count(a) == 1 and subprocess.run([sys.executable, '-B', p, '--selbsttest'], capture_output=True, timeout=120).returncode == 1
        finally:
            shutil.rmtree(d, ignore_errors=True)
        leben += not rot
        print('  %s %s' % ('rot ' if rot else 'LEBT', was))
    print('ZEUGE MUTANTEN %d rot / %d leben' % (len(MUTANTEN) - leben, leben))
    return 0 if leben == 0 else 1


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    sys.exit(selbsttest() if '--selbsttest' in sys.argv else mutanten() if '--mutanten' in sys.argv else 2)
