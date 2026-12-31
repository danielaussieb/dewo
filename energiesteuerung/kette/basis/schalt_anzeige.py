# -*- coding: ascii -*-
"""basis.schalt_anzeige -- SCHALT_TEST_V1 (22.12.2026, Paket 39, Nutzer 21.12. 20:26: beim Schalt-Test sieht man nicht, was gerade passiert).

Ein Vertrag fuer alle Schalt-Tests (Stellweg-Tests): was der Test tut, Schritt fuer Schritt in Klartext, waehrend er laeuft.
  Schreiber  die Werkzeuge (werkzeug/stellweg_test_ha.py, basis/treiber_evcc.py --rahmen-test/--waerme-test): je Schritt EINE Zeile in ihr Protokoll
             (stdout, das der Motor in ~/motor/lauf/stellweg_test_<sw>.log leitet):  ANZEIGE {json}
               {"plan": [["k", "Text"], ...]}        die geplanten Schritte (ein zweiter Plan haengt an)
               {"los": "k", "text": "...", "um": iso}                 Schritt k laeuft (Text optional: was er gerade sieht)
               {"fertig": "k", "ok": true|false|null, "text": "...", "um": iso}   null = uebersprungen; dazu "offen": "...", was der Test nicht pruefen kann
  Leser      motor/motor.py: lesen() -> die Schritte mit Stand offen|laeuft|ok|fehler|uebersprungen; abschluss() nach dem Ende.
             eigen_lesen(): dasselbe aus dem Protokoll von werkzeug/stellweg_test.py (Tests der App an Hausakku, Ladeziel, Zusatzakku; das Werkzeug
             liegt in der Stuetze und schreibt sein eigenes Format -- es bleibt unveraendert).
Das Schreiben wirft nie und haelt den Test nie auf: eine Anzeige ist nie ein Grund, dass ein Test scheitert. Die Texte tragen keine Zugangsdaten und
keine Adressen (der Aufrufer gibt nur Namen und Werte)."""
import datetime as dt
import json
import re
import sys

FASSUNG = 'SCHALT_TEST_V1'
MARKE = 'ANZEIGE '
TEXT_MAX = 200
SCHRITTE_MAX = 60
OFFEN_START = 'Geschaltet wurde noch nichts: Der erste echte Start steht noch aus.'   # das Werkzeug schreibt es, der Motor nimmt es nach dem ersten gelungenen Start zurueck (FS_ECHT_V1)
OFFEN_LERNEN = 'Noch anlernen: Sobald die Automatik an ist, folge den Schritten \u201eAnlernen\u201c unter \u201eSchalt-Tests ansehen\u201c. Geht Schritt 1 nicht weiter, bleibt es bei 30 Minuten Ruhe vor jedem Start.'   # ANLERNEN_V1
LERN_BEREIT = ('Anlernen 1 von 3: Ger\u00e4t einschalten und f\u00fcnf Minuten stehen lassen, ohne Start zu dr\u00fccken', 'Anlernen 1 von 3: Startbereit gemessen%s')   # ANLERNEN_V2: (zu tun, erledigt)
LERN_AUS = ('Anlernen 2 von 3: Am Ger\u00e4t selbst ganz ausschalten und zwei Minuten warten', 'Anlernen 2 von 3: Ganz aus gemessen (0 W)')
LERN_WEITER = ('Anlernen 3 von 3: Beim ersten echten Start pr\u00fcft die App, ob das Ger\u00e4t nach der Strompause von selbst weiterl\u00e4uft', 'Anlernen 3 von 3: Nach der Strompause lief das Ger\u00e4t von selbst weiter',
               'Anlernen 3 von 3: Beim letzten Start lief das Ger\u00e4t nach der Strompause nicht von selbst weiter. Dr\u00fccke Start dann noch einmal, wenn die App sich meldet')
LERN_NIE = 'Anlernen nicht m\u00f6glich: \u201eStartbereit\u201c%s l\u00e4sst sich hier nicht sicher von \u201eaus\u201c unterscheiden. Das Ger\u00e4t braucht vor jedem Start 30 Minuten Ruhe'
GELERNT = 'Die App unterscheidet \u201eaus\u201c und \u201estartbereit\u201c: War das Ger\u00e4t ganz aus, reichen f\u00fcnf Minuten'
LIEF_ECHT = 'Die App hat das Ger\u00e4t seitdem selbst gestartet, und es lief'


def lern_schritte(l_):
    """ANLERNEN_V2: lern_stand (treiber_geraet) -> (Schritte fuer die Anzeige, was noch offen ist | None). Rein."""
    b, a, w = l_.get('bereit'), l_.get('aus'), l_.get('weiter')
    w_ = ' (%s W)' % wert_text(l_['bereit_w']) if l_.get('bereit_w') is not None else ''
    s = lambda t, st: {'text': t, 'stand': st, 'um': None}   # noqa: E731
    dritter = s(LERN_WEITER[0 if w is None else 1 if w else 2], 'offen' if w is None else 'ok' if w else 'entfallen')
    if b is None:
        return [s(LERN_NIE % w_, 'entfallen'), dict(dritter, text=dritter['text'].replace('Anlernen 3 von 3: ', ''))], None
    L = [s(LERN_BEREIT[1] % w_ if b else LERN_BEREIT[0], 'ok' if b else 'laeuft'),
         s(LERN_AUS[1] if a else LERN_AUS[0], 'ok' if a else 'laeuft' if b else 'offen'), dritter]
    return L + ([s(GELERNT, 'ok')] if a else []), None if b else OFFEN_LERNEN


STAENDE = ('offen', 'laeuft', 'ok', 'fehler', 'uebersprungen', 'entfallen')


def jetzt_iso():
    return dt.datetime.now(dt.timezone.utc).astimezone().replace(microsecond=0).isoformat()


def text_kurz(t):
    """ein Text fuer die Anzeige: eine Zeile, druckbar, hoechstens TEXT_MAX Zeichen; sonst ''"""
    if not isinstance(t, str):
        return ''
    t = ' '.join(''.join(c if c.isprintable() else ' ' for c in t).split())
    return t if len(t) <= TEXT_MAX else t[:TEXT_MAX - 1].rstrip() + '\u2026'


def wert_text(w):
    """ein Wert, wie ein Mensch ihn liest: on -> an, off -> aus, 30.0 -> 30, 21.5 -> 21,5"""
    if w is None:
        return 'nichts'
    if isinstance(w, bool):
        return 'an' if w else 'aus'
    s = str(w)
    if s in ('on', 'off'):
        return {'on': 'an', 'off': 'aus'}[s]
    if s in ('unavailable', 'unknown', ''):
        return 'nicht erreichbar'
    try:
        f = float(s)
    except (TypeError, ValueError):
        return s
    if f != f or f in (float('inf'), float('-inf')):
        return 'keine Zahl'
    return ('%d' % f) if f == int(f) else ('%.2f' % f).rstrip('0').rstrip('.').replace('.', ',')


def dauer_text(s):
    try:
        s = float(s)
    except (TypeError, ValueError):
        return ''
    return ('nach %d s' % round(s)) if s >= 1 else 'sofort'


class Anzeige(object):
    """schreibt die Zeilen; aus = Funktion(str) (Vorgabe stdout, sofort geleert), stumm = nichts (Werkzeug von Hand am Rechner: Ausgabe wie vorher)"""

    def __init__(self, aus=None, stumm=False, um=None):
        self.aus, self.stumm, self.um = aus, stumm, um or jetzt_iso
        self.offen = None   # der Schritt, der gerade laeuft

    def _raus(self, d):
        if self.stumm:
            return
        try:
            z = MARKE + json.dumps(d, ensure_ascii=True, sort_keys=True)
            if self.aus is not None:
                self.aus(z)
            else:
                sys.stdout.write(z + '\n')
                sys.stdout.flush()
        except Exception:   # noqa: BLE001 -- nie ein Grund, dass der Test scheitert
            pass

    def plan(self, schritte):
        self._raus({'plan': [[str(k), text_kurz(t)] for k, t in schritte]})

    def los(self, k, text=None):
        self.offen = str(k)
        self._raus(dict({'los': str(k), 'um': self.um()}, **({'text': text_kurz(text)} if text else {})))

    def fertig(self, k, ok, text=None, offen=None, fremd=None):   # fremd: WER_WAR_ES_V1
        self.offen = None
        self._raus(dict({'fertig': str(k), 'ok': ok if ok is None else bool(ok), 'um': self.um()}, **({'text': text_kurz(text)} if text else {}), **({'offen': text_kurz(offen)} if offen else {}),
                        **({'fremd': text_kurz(fremd)} if fremd is not None else {})))

    def sieht(self, text):
        """was der laufende Schritt gerade sieht (Zwischenstand beim Warten)"""
        if self.offen is not None:
            self.los(self.offen, text)

    def scheitert(self, text=None, fremd=None):
        """der laufende Schritt ist gescheitert (Ausnahme, Abbruch) -- laeuft keiner, nichts"""
        if self.offen is not None:
            self.fertig(self.offen, False, text, fremd=fremd)


def _zeilen(roh):
    for z in str(roh or '').splitlines():
        z = z.strip()
        if z.startswith(MARKE):
            try:
                d = json.loads(z[len(MARKE):])
            except ValueError:   # eine halbe Zeile (der Test schreibt gerade)
                continue
            if isinstance(d, dict):
                yield d


def lesen(roh):
    """Protokoll -> [{'text', 'stand', 'um'}] in der Reihenfolge des Plans ([] ohne Zeilen). Rein, wirft nie. Hoechstens ein Schritt laeuft: der
    zuletzt begonnene, sonst der erste offene nach dem letzten fertigen."""
    L, I, zuletzt = [], {}, None

    def _e(k, text=''):
        if k not in I:
            if len(L) >= SCHRITTE_MAX:
                return None
            I[k] = len(L)
            L.append({'text': text_kurz(text) or k, 'stand': 'offen', 'um': None})
        return L[I[k]]
    for d in _zeilen(roh):
        if isinstance(d.get('plan'), list):
            for p in d['plan']:
                if isinstance(p, list) and len(p) == 2 and isinstance(p[0], str):
                    _e(p[0], p[1])
            continue
        for art in ('los', 'fertig'):
            k = d.get(art)
            if not isinstance(k, str):
                continue
            e = _e(k, d.get('text'))
            if e is None:
                continue
            if text_kurz(d.get('text')):
                e['text'] = text_kurz(d['text'])
            um = d.get('um') if isinstance(d.get('um'), str) else None
            if art == 'los':
                if e['stand'] != 'laeuft':   # Zwischenstaende aendern den Text, nicht den Beginn
                    e['um'] = um
                e['stand'] = 'laeuft'
            else:
                e['stand'] = {True: 'ok', False: 'fehler'}.get(d.get('ok'), 'uebersprungen')
                e['um'] = um
                if text_kurz(d.get('offen')):   # WIRKUNG_OFFEN_V1
                    e['offen'] = text_kurz(d['offen'])
                if isinstance(d.get('fremd'), str):   # WER_WAR_ES_V1: etwas anderes hat waehrend des Tests geschaltet; '' = der Name ist nicht bekannt
                    e['fremd'] = text_kurz(d['fremd'])
            zuletzt = I[k]
    laeuft = [i for i, e in enumerate(L) if e['stand'] == 'laeuft']
    for i in laeuft[:-1]:   # nie als erledigt ausgeben, was sein Ende nicht gemeldet hat
        L[i]['stand'] = 'uebersprungen'
    if L and not laeuft:
        n = next((i for i in range(0 if zuletzt is None else zuletzt + 1, len(L)) if L[i]['stand'] == 'offen'), None)
        if n is not None and not (zuletzt is not None and L[zuletzt]['stand'] == 'fehler'):
            L[n]['stand'] = 'laeuft'
            L[n]['um'] = L[zuletzt]['um'] if zuletzt is not None else None
            L[n]['vermutet'] = True   # kein 'los' dafuer gelesen: der naechste in der Reihe
    return L


def abschluss(L, phase):
    """nach dem Ende laeuft nichts mehr: laufend -> fehler (der Test brach dort ab; ein nur vermuteter Schritt nicht, wenn schon einer rot ist) bzw. bei
    'bestanden' ok, offen -> entfallen. Rein."""
    out, rot = [], any(e['stand'] == 'fehler' for e in L)
    for e in L:
        e = dict(e)
        v = e.pop('vermutet', False)
        if phase != 'laeuft':
            if e['stand'] == 'laeuft':
                e['stand'] = 'ok' if phase == 'bestanden' else ('fehler' if e.get('um') and not (v and rot) else 'entfallen')
            elif e['stand'] == 'offen':
                e['stand'] = 'entfallen'
        out.append(e)
    return out


# ---------------- werkzeug/stellweg_test.py (Tests der App an hausakku, ladeziel, d2) ----------------
EIGEN_KOPF = re.compile(r'^== STELLWEG_TEST_V\d+ \(Werkzeug [^)]*\) (\d\d)\.(\d\d)\. (\d\d):(\d\d):(\d\d) Stellweg ([a-z0-9_]+)\b.*AUSFUEHREN')
EIGEN_SCHRITT = re.compile(r'^SCHRITT (\d+b?) (.*?): (ok|FEHLER|uebersprungen) \(([\d.]+) s\) -- (.*)$')
EIGEN_ENDE = re.compile(r'^STELLWEG_TEST_V\d+ ERGEBNIS [a-z0-9_]+: (.*) \(rc (\d+)\)\s*$')
EIGEN_KEIN = re.compile(r'^STELLWEG_TEST_V\d+ KEIN TEST [^:]*: (.*)$')
EIGEN_WIRKUNG = re.compile(r'Entladung (-?\d+) W -> (-?\d+) W nach (\d+) s')
EIGEN_WIEDER = re.compile(r'Entladung wieder ueber \d+ W nach ([\d.]+) s')
EIGEN_PLAN = (('0', 'Steuerung f\u00fcr den Akku anhalten', 'Steuerung angehalten'),
              ('1', 'Heutigen Stand merken', 'Heutiger Stand gemerkt'),
              ('2', 'Denselben Wert noch einmal senden', 'Denselben Wert noch einmal gesendet: angekommen'),
              ('3', 'Kurz einen anderen Wert setzen', 'Kurz einen anderen Wert gesetzt'),
              ('4', 'Nachlesen, ob das Ger\u00e4t folgt', 'Das Ger\u00e4t zeigt den neuen Wert'),
              ('5', 'Zur\u00fcck auf den Stand von vorher', 'Zur\u00fcck auf den Stand von vorher'),
              ('5b', 'Pr\u00fcfen, ob der Akku wieder arbeitet', 'Der Akku arbeitet wieder'),
              ('6', 'Steuerung wieder freigeben', 'Steuerung l\u00e4uft wieder'))
EIGEN_NUR_MIT = {'5b': ('hausakku',)}


def eigen_lesen(roh, jetzt=None):
    """der juengste Lauf im Protokoll von werkzeug/stellweg_test.py -> {stellweg, start (iso), ende (bool), rc, kein_test, grund, schritte} oder None.
    Die Kopfzeile traegt kein Jahr: das juengste Datum, das nicht mehr als einen Tag vor uns liegt. Rein, wirft nie."""
    kopf, rest = None, []
    for z in str(roh or '').splitlines():
        m = EIGEN_KOPF.match(z)
        if m:
            kopf, rest = m, []
        elif kopf is not None:
            rest.append(z.rstrip())
    if kopf is None:
        return None
    j = jetzt or dt.datetime.now(dt.timezone.utc).astimezone()
    tag, mon, h, mi, s = [int(x) for x in kopf.groups()[:5]]
    start = None
    for jahr in (j.year + 1, j.year, j.year - 1):
        try:
            t = dt.datetime(jahr, mon, tag, h, mi, s).astimezone()
        except ValueError:
            continue
        if t <= j + dt.timedelta(days=1):
            start = t
            break
    sw = kopf.group(6)
    out = {'stellweg': sw, 'start': start.isoformat() if start else None, 'ende': False, 'rc': None, 'kein_test': False, 'grund': None, 'schritte': []}
    D, kaputt = {}, None
    um = start
    for z in rest:
        m = EIGEN_SCHRITT.match(z)
        if m:
            k, _n, st, dauer, text = m.groups()
            if um is not None:
                um = um + dt.timedelta(seconds=float(dauer))
            D[k] = (st, text, um.replace(microsecond=0).isoformat() if um else None)
            continue
        m = EIGEN_ENDE.match(z)
        if m:
            out['ende'], out['rc'] = True, int(m.group(2))
            if out['rc'] != 0 and out['grund'] is None:
                out['grund'] = text_kurz(kaputt or m.group(1))
            continue
        m = EIGEN_KEIN.match(z)
        if m:
            out.update(ende=True, rc=1, kein_test=True, grund=text_kurz(m.group(1)))
            continue
        if z.startswith(('ABBRUCH', 'BEFUND')):
            kaputt = z
    L = []
    for k, vor, nach in EIGEN_PLAN:
        if k in EIGEN_NUR_MIT and sw not in EIGEN_NUR_MIT[k]:
            continue
        if k not in D:
            L.append({'text': vor, 'stand': 'offen', 'um': None})
            continue
        st, text, um_ = D[k]
        t = nach if st == 'ok' else vor
        m = EIGEN_WIRKUNG.search(text) if k == '4' else None
        if m and st == 'ok':
            t = 'Der Akku folgt: Entladung %s W \u2192 %s W nach %s s' % m.groups()
        m = EIGEN_WIEDER.search(text) if k == '5b' else None
        if m and st == 'ok':
            t = 'Der Akku arbeitet wieder (nach %d s)' % round(float(m.group(1)))
        if st == 'uebersprungen' and k == '3':
            t = 'Anderer Wert \u00fcbersprungen: jetzt gibt es keinen harmlosen'
        L.append({'text': text_kurz(t), 'stand': {'ok': 'ok', 'FEHLER': 'fehler'}.get(st, 'uebersprungen'), 'um': um_})
    if not out['ende']:
        n = next((i for i, e in enumerate(L) if e['stand'] == 'offen'), None)
        if n is not None:
            L[n]['stand'] = 'laeuft'
            L[n]['um'] = L[n - 1]['um'] if n else out['start']
            L[n]['vermutet'] = True
    out['schritte'] = [] if out['kein_test'] else L
    return out


BEISPIEL_EIGEN = """== STELLWEG_TEST_V1 (Werkzeug STELLWEG_TEST_V2) 20.12. 18:00:00 Stellweg hausakku, AUSFUEHREN
SCHRITT 0 test.json und Sperre: ok (0.0 s) -- alt
STELLWEG_TEST_V1 ERGEBNIS hausakku: ABBRUCH: alt (rc 1)
== STELLWEG_TEST_V1 (Werkzeug STELLWEG_TEST_V2) 21.12. 19:26:07 Stellweg hausakku, AUSFUEHREN
VORBEDINGUNG ok: Steller eigen
SCHRITT 0 test.json und Sperre: ok (0.0 s) -- bis 19:41; Sperre frei (nach 0 s)
SCHRITT 1 sichern: ok (0.1 s) -- Sicherung x
SCHRITT 2 unveraendert schreiben: ok (0.1 s) -- POST timeofuse (0 Fenster) -> writeSuccess; zurueckgelesen gleich
SCHRITT 3 harmlos setzen: ok (0.2 s) -- ein Fenster nicht entladen (DISCHARGE_MAX 0 W) 19:26-19:31; POST timeofuse (1 Fenster) -> writeSuccess
SCHRITT 4 zuruecklesen: ok (20.1 s) -- gleich dem gesetzten Wert; Wirkung: Entladung 623 W -> -2 W nach 20 s (Fenster 60 s)
SCHRITT 5 zurueckstellen: ok (0.2 s) -- POST timeofuse (0 Fenster) -> writeSuccess; zurueckgelesen gleich dem gesicherten Stand
WIRKUNG: Wirkung im Fenster: unter 100 W nach 20.2 s (Fenster 60 s); Entladung wieder ueber 100 W nach 30.2 s
SCHRITT 5b Entladung nach dem Zurueckstellen: ok (30.0 s) -- Wirkung im Fenster: unter 100 W nach 20.2 s; Entladung wieder ueber 100 W nach 30.2 s
SCHRITT 6 test.json weg, Bericht: ok (0.0 s) -- entfernt
STELLWEG_TEST_V1 ERGEBNIS hausakku: OK (rc 0)
"""


def selbsttest():
    f = []

    def ck(b, t):
        f.append(bool(b))
        print('  %s %s' % ('ok  ' if b else 'FEHL', t))
    Z = []
    a = Anzeige(aus=Z.append, um=lambda: '2026-12-22T08:00:00+01:00')
    ck(lesen('') == [] and lesen(None) == [], 'leeres Protokoll -> keine Schritte')
    a.plan([('0', 'Steuerung anhalten'), ('1', 'Stand merken'), ('2', 'Wert senden')])
    L = lesen('\n'.join(Z))
    ck([e['stand'] for e in L] == ['laeuft', 'offen', 'offen'], 'Plan ohne Beginn -> der erste laeuft (%s)' % L)
    a.los('0', 'Warte 90 s')
    a.sieht('Warte noch 30 s')
    L = lesen('\n'.join(Z))
    ck(L[0] == {'text': 'Warte noch 30 s', 'stand': 'laeuft', 'um': '2026-12-22T08:00:00+01:00'}, 'Zwischenstand aendert den Text, der Schritt laeuft weiter')
    a.fertig('0', True, 'Steuerung angehalten')
    L = lesen('\n'.join(['SCHRITT 0: ok'] + Z + ['ANZEIGE {"los": "1", "te']))
    ck([e['stand'] for e in L] == ['ok', 'laeuft', 'offen'] and L[0]['text'] == 'Steuerung angehalten', 'fertig -> der naechste laeuft; eine halbe Zeile stoert nicht')
    a.fertig('1', None, 'nichts zu merken')
    ck('offen' not in lesen('\n'.join(Z))[1] and lesen('\n'.join(Z[:-1] + [MARKE + json.dumps({'fertig': '1', 'ok': None, 'offen': 'Nur gesendet.'})]))[1].get('offen') == 'Nur gesendet.',
       'WIRKUNG_OFFEN_V1: was der Test nicht prueft, haengt am Schritt')
    a.los('2')
    a.scheitert('Ger\u00e4t antwortet nicht')
    a.plan([('5', 'Zur\u00fcck')])
    L = lesen('\n'.join(Z))
    ck([e['stand'] for e in L] == ['ok', 'uebersprungen', 'fehler', 'offen'], 'nach einem Fehler laeuft nichts von selbst weiter (%s)' % [e['stand'] for e in L])
    ck([e['stand'] for e in abschluss(L, 'fehl')] == ['ok', 'uebersprungen', 'fehler', 'entfallen'], 'nach dem Ende: offen -> entfallen')
    ck(abschluss([{'text': 'x', 'stand': 'laeuft', 'um': 'u'}], 'fehl')[0]['stand'] == 'fehler'
       and abschluss([{'text': 'x', 'stand': 'laeuft', 'um': 'u'}], 'bestanden')[0]['stand'] == 'ok'
       and abschluss([{'text': 'x', 'stand': 'laeuft', 'um': None}], 'laeuft')[0]['stand'] == 'laeuft', 'nach dem Ende laeuft kein Schritt mehr')
    v = {'text': 'x', 'stand': 'laeuft', 'um': 'u', 'vermutet': True}
    ck(abschluss([dict(v)], 'fehl') == [{'text': 'x', 'stand': 'fehler', 'um': 'u'}]
       and [e['stand'] for e in abschluss([{'text': 'r', 'stand': 'fehler', 'um': 'u'}, dict(v)], 'fehl')] == ['fehler', 'entfallen'],
       'ein vermuteter Schritt wird nur rot, wenn sonst keiner rot ist')
    ck(a.offen is None and a.scheitert('x') is None and len(Z) == 8, 'scheitert ohne laufenden Schritt schreibt nichts (%d)' % len(Z))
    s = Anzeige(aus=Z.append, stumm=True)
    s.plan([('0', 'x')])
    ck(len(Z) == 8, 'stumm schreibt nichts')

    def wirft(_z):
        raise OSError('Pipe zu')
    Anzeige(aus=wirft).fertig('0', True)
    ck(True, 'eine gescheiterte Ausgabe wirft nicht')
    ck(all(ord(c) < 128 for z in Z for c in z), 'die Zeilen sind ASCII (jede Umgebung kann sie schreiben)')
    ck([wert_text(x) for x in ('on', 'off', '30.0', 21.5, None, 'unavailable', 'halten', True)] == ['an', 'aus', '30', '21,5', 'nichts', 'nicht erreichbar', 'halten', 'an'], 'Werte in Klartext')
    ck(len(text_kurz('x' * 500)) == TEXT_MAX and text_kurz('a\n b\x07c') == 'a b c' and text_kurz(5) == '', 'Text: eine Zeile, gekuerzt, druckbar')
    ck(len(lesen('\n'.join('ANZEIGE ' + json.dumps({'los': 'k%d' % i}) for i in range(500)))) == SCHRITTE_MAX, 'hoechstens %d Schritte' % SCHRITTE_MAX)
    ck(lesen('ANZEIGE [1]\nANZEIGE {"plan": [1, ["a"], [2, "x"]]}\nANZEIGE {"los": 5}') == [], 'fremde Formen zaehlen nicht')
    j = dt.datetime(2026, 12, 21, 21, 0).astimezone()
    E = eigen_lesen(BEISPIEL_EIGEN, j)
    ck(E['stellweg'] == 'hausakku' and E['start'].startswith('2026-12-21T19:26:07') and E['ende'] and E['rc'] == 0 and E['grund'] is None, 'Test der App: Kopf und Ergebnis des juengsten Laufs')
    ck([e['stand'] for e in E['schritte']] == ['ok'] * 8 and E['schritte'][4]['text'] == 'Der Akku folgt: Entladung 623 W \u2192 -2 W nach 20 s'
       and E['schritte'][6]['text'] == 'Der Akku arbeitet wieder (nach 30 s)' and E['schritte'][4]['um'].startswith('2026-12-21T19:26:27'), 'Test der App: Werte und Zeiten in Klartext')
    halb = BEISPIEL_EIGEN.split('SCHRITT 4 zur')[0]
    E = eigen_lesen(halb, j)
    ck(not E['ende'] and [e['stand'] for e in E['schritte']] == ['ok'] * 4 + ['laeuft'] + ['offen'] * 3, 'Test der App laeuft: Schritt 4 laeuft')
    E = eigen_lesen(halb.replace('Stellweg hausakku', 'Stellweg d2') + 'SCHRITT 4 zuruecklesen: FEHLER (1.0 s) -- ANDERS\nABBRUCH: Abbruch: x\nSCHRITT 5 zurueckstellen: ok (0.2 s) -- x\nSTELLWEG_TEST_V1 ERGEBNIS d2: BEFUND in Schritt 4 (rc 1)\n', j)
    ck(E['rc'] == 1 and E['grund'] == 'ABBRUCH: Abbruch: x' and [e['stand'] for e in E['schritte']][4:] == ['fehler', 'ok', 'offen'], 'Test der App gescheitert: der Schritt und der Grund; ohne 5b am Zusatzakku')
    E = eigen_lesen('== STELLWEG_TEST_V1 (Werkzeug X) 31.12. 10:11:00 Stellweg d2, AUSFUEHREN\nSTELLWEG_TEST_V1 KEIN TEST d2: Akku nicht erreichbar\n', dt.datetime(2027, 1, 1, 0, 5).astimezone())
    ck(E['kein_test'] and E['schritte'] == [] and E['grund'] == 'Akku nicht erreichbar' and E['start'].startswith('2026-12-31'), 'kein Test: der Grund; Jahreswechsel')
    ck(eigen_lesen('== STELLWEG_TEST_V1 (Werkzeug X) 21.12. 10:11:00 Stellweg d2, nur pruefen (schreibt nichts)\n') is None and eigen_lesen('') is None, 'nur geprueft ist kein Test')
    l_ = lambda *x: lern_schritte(dict(zip(('bereit', 'bereit_w', 'aus', 'weiter'), x)))   # noqa: E731
    r_ = [([y['stand'] for y in x[0]], x[1] is not None) for x in (l_(False, None, False, None), l_(True, 1.2, False, None), l_(True, 1.2, True, None), l_(True, 1.2, True, True), l_(True, 1.2, True, False), l_(None, None, False, True))]
    ck(r_ == [(['laeuft', 'offen', 'offen'], True), (['ok', 'laeuft', 'offen'], False), (['ok', 'ok', 'offen', 'ok'], False), (['ok'] * 4, False), (['ok', 'ok', 'entfallen', 'ok'], False), (['entfallen', 'ok'], False)],
       'ANLERNEN_V2 Schritt fuer Schritt: einschalten, ausschalten, erster Lauf (%s)' % r_)
    ck('(1,2 W)' in l_(True, 1.2, False, None)[0][0]['text'] and l_(True, None, False, None)[0][0]['text'].endswith('gemessen') and all(len(x) <= TEXT_MAX for x in LERN_BEREIT + LERN_AUS + LERN_WEITER + (LERN_NIE, GELERNT, OFFEN_LERNEN)), 'ANLERNEN_V2 der Messwert steht da, ohne ihn keine leere Klammer, kein Text zu lang')
    n = sum(1 for x in f if not x)
    print('SCHALT_TEST_SELBSTTEST %d ok / %d FEHL' % (len(f) - n, n))
    return 1 if n else 0


if __name__ == '__main__':
    sys.exit(selbsttest())
