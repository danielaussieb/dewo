# -*- coding: ascii -*-
"""basis.plan_sicher -- PLAN_SICHER_V1 (29.12.2026, Paket nach 67, Wunsch vom Betreiber: "umso sicherer der Plan ist, weniger verblasst"): wie sicher ist jede Viertelstunde des Plans?

Zwei Fragen je Viertelstunde, beide ohne feste Grenze fuer Sonne, Preis oder Jahreszeit:
  1. Kommt derselbe Plan heraus, wenn wenig Sonne und viel Verbrauch kommen (knapp), und auch, wenn viel Sonne und wenig Verbrauch kommen (reichlich)?
  2. Stand in den Plaenen der letzten drei Stunden dasselbe?
  2 = beides ja (sicher), 1 = eines (eher sicher), 0 = keines (noch offen). Mit weniger als vier frueheren Plaenen (Neustart) entscheidet nur Frage 1.

Zwei Spuren: strom = Hausakku, Waermepumpe, Heizstab, Autos; waerme = Waermepumpe und Holz (Puffer, Warmwasser). Das Holz zaehlt nicht zum Strom: ob jemand anheizt, plant keine App.
GEMESSEN (593 Laeufe an einem Haus 22. bis 29.12.2026, Akku im Plan gegen den Plan, als das Viertel da war; bis 12 h voraus): sicher traf 89 bis 93 %, eher 58 bis 84 %, offen 43 bis 55 %.
An nachgestellten Wochen Juni, April, Oktober, Maerz: 98 bis 100 % gegen 74 bis 92 %; drei Viertel der Stunden sind dort sicher.
SICHER_KLAMMER_V1 (Paket nach 71, Nutzer 30.12.2026: "sicher, voraussichtlich so und noch sehr unsicher"): Die Seite zeigt sicher als Klammer mit Haken, voraussichtlich gestrichelt, den Rest ohne. Ob die Woerter stimmen, misst jedes Haus selbst:
  "Fest" ist, was drei Stunden am Stueck (ab jetzt: eine) in beiden Rechnungen und in den Plaenen der letzten drei Stunden gleich ist, "halbfest", was so lange in einem von beiden gleich ist. Einmal je Stunde merkt sich die App beides;
  ist das Viertel da, zaehlt sie, ob der Plan dann wirklich dasselbe tat. Je Abstand (bis 6, 12, 24, 48 h) gilt, was in diesem Haus zuletzt so oft stimmte: fest ab 90 % (weiter als 12 h: 95 %) sicher, fest oder halbfest ab 75 % voraussichtlich, sonst bleibt es offen.
  GEMESSEN (506 Laeufe an einem Haus, 22. bis 29.12.2026): fest bis 6 h 95, bis 12 h 94, bis 24 h 86, danach 61 %; halbfest 80, 66, 63, 48 %; der Rest rund 50 %. Nachgestellte Wochen Maerz, April, Juni: fest 99 bis 100 % bis 48 h; kalter Januar 100, 99, 87, 81 %.
Nur fuer die Anzeige: gerechnet wird, wenn Plan und Auftraege schon geschrieben sind. Kein Steuerweg liest das Ergebnis.
Nur Standardbibliothek, rein. Aufruf: python3 -B basis/plan_sicher.py --selbsttest
"""
import json
import os
import re

FASSUNG = 'PLAN_SICHER_V1'
DATEI = 'sicherheit.json'       # im Ordner des Verteilers; nie plan_*.json, so heissen dort die Plaene und jeder Leser nimmt den juengsten
SZENARIEN = (('knapp', 0.6, 1.3), ('reichlich', 1.4, 0.75))   # Name, Sonne mal, Verbrauch mal
RUECK_VIERTEL = 12              # so weit zurueck zaehlen fruehere Plaene
MIN_PLAENE = 4                  # weniger sagen nichts
NAH_VIERTEL = 96                # weiter als 24 h voraus heisst nichts mehr sicher (an einem Haus im Winter traf sicher dort nur noch 55 bis 61 %)
SPUREN = ('strom', 'waerme')
KLAMMER_VIERTEL, KLAMMER_JETZT, KLAMMER_VOR = 12, 4, 8   # so lang ist eine Klammer mindestens; laeuft sie schon, reicht eine Stunde; gestrichelt nie unter zwei
STUFEN_H = (24, 48, 96, 192)    # Abstaende in Vierteln, je Abstand zaehlt die App getrennt
TREFFER_MIN = (0.9, 0.9, 0.95, 0.95)   # so oft muss es je Abstand fuer sicher gestimmt haben; weit voraus strenger, weil dort ganze Tage auf einmal danebenliegen
TREFFER_VOR = 0.75              # und fuer voraussichtlich
TREFFER_NEU = (0.75, 0.5)       # und an den letzten drei Tagen zusammen: sicher, voraussichtlich (sonst traegen gute Wochen zwei ganz falsche Tage mit)
TREFFER_TAGE = (3, 3, 7, 7)     # so viele Tage gezaehlt und so lange dabei: Fehler kommen tageweise (Wetter), weit voraus an ganzen Tagen
TAG_MIN = 16                    # ein Tag, an dem weniger verschiedene Viertel verglichen sind, zaehlt nicht mit
TREFFER_FENSTER = 28            # Tage, aelteres faellt weg


def _z(R, k, i):
    v = R.get(k)
    try:
        return float(v[i] or 0.0)
    except (TypeError, IndexError, ValueError, KeyError):
        return 0.0


def spuren(R, reserve_kwh=0.0, n=None):
    """Reihen des Plans -> {'strom': Zeichen je Viertel, 'waerme': ...}. Gleiches Zeichen = der Zeitstrahl zeigt dasselbe Tun."""
    n = len(R.get('netz') or R.get('wp_an') or ()) if n is None else n
    s, w = [], []
    for i in range(n):
        if _z(R, 'netzladen', i) > 0.03: a = 1        # laedt aus dem Netz
        elif _z(R, 'akku_ein', i) > 0.025: a = 2      # laedt mit Sonne
        elif _z(R, 'akku_aus', i) > 0.02: a = 3       # versorgt das Haus
        elif _z(R, 'netz', i) > 0.02 and _z(R, 'soc', i) > reserve_kwh + 0.4: a = 4   # spart auf
        else: a = 0                                   # ruht
        p = 1 if _z(R, 'wp_an', i) else 0
        s.append(chr(48 + 8 * a + 4 * p + 2 * (_z(R, 'ohm', i) > 0.02) + (_z(R, 'auto', i) > 0.05)))
        w.append(chr(48 + p + 2 * (_z(R, 'holz', i) > 0.05)))
    return {'strom': ''.join(s), 'waerme': ''.join(w)}


def stufen(eigen, andere, frueher, q, nah=NAH_VIERTEL):
    """eigen = Zeichen je Viertel ab q (Nummer des Viertels), andere = dieselbe Spur je Szenario, frueher = [[q, Zeichen], ...] -> '2' '1' '0' je Viertel."""
    alt = [(a, z) for a, z in frueher if q - RUECK_VIERTEL <= a < q]
    o = []
    for i, x in enumerate(eigen):
        fest = bool(andere) and all(i < len(z) and z[i] == x for z in andere)
        da = [z[i + q - a] for a, z in alt if i + q - a < len(z)]
        ruhig = all(z == x for z in da) if len(da) >= MIN_PLAENE else fest
        o.append(str(min(int(fest) + int(ruhig), 2 if i <= nah else 1)))
    return ''.join(o)


def tut_was(plaene):
    """Plant irgendeiner etwas zu tun? Ohne Akku, Waermepumpe, Heizstab und Auto ist jeder Plan gleich: das heisst nicht sicher, sondern sagt nichts (Fund beim Gegenlesen)."""
    return any(set(z['strom']) - {'0'} for z in plaene)


def bilden(q, eigen, szenarien, frueher):
    """eigen und jedes Szenario = spuren(...); frueher = Liste [q, {'strom', 'waerme'}] -> {'strom': Stufen, 'waerme': Stufen}."""
    return {k: stufen(eigen[k], [z[k] for z in szenarien], [(a, z[k]) for a, z in frueher], q) for k in SPUREN}


def _laeufe(a):
    """[(Wert, von, bis)] gleicher Abschnitte"""
    o, i = [], 0
    while i < len(a):
        j = i
        while j < len(a) and a[j] == a[i]: j += 1
        o.append((a[i], i, j)); i = j
    return o


def klammern(st, ab='2'):
    """Stufen je Viertel -> True, wo eine Klammer stuende (Stufe ab oder hoeher). Ein einzelnes anderes Viertel zwischen je einer festen Stunde zaehlt mit, kurze Stuecke nicht."""
    a = [x >= ab for x in st]; L = _laeufe(a); fest = [(v and e - b >= KLAMMER_JETZT) for v, b, e in L]
    for k in range(1, len(L) - 1):
        v, b, e = L[k]
        if not v and e - b == 1 and fest[k - 1] and fest[k + 1]: a[b] = True
    o = [False] * len(a)
    for v, b, e in _laeufe(a):
        if v and e - b >= (KLAMMER_VIERTEL if b else KLAMMER_JETZT): o[b:e] = [True] * (e - b)
    return o


def _band(i):
    return next((k for k, h in enumerate(STUFEN_H) if i <= h), None)


FAECHER = 2 * len(STUFEN_H)     # je Tag: erst fest je Abstand, dann halbfest je Abstand


def treffer_lesen(d):
    """Zaehler aus der Datei -> {'seit', 'bis', 'tage': {Tag: [[Treffer, Zahl, verschiedene Viertel] je Fach]}, 'offen': [[q, Zeichen fest, Zeichen halbfest]]}; Unlesbares faellt weg. Wirft nie."""
    t = d.get('treffer') if isinstance(d, dict) else None
    if not isinstance(t, dict): return {'seit': None, 'bis': None, 'tage': {}, 'offen': []}
    ganz = lambda x: isinstance(x, int) and not isinstance(x, bool)
    tage, offen = {}, []
    for k, v in t['tage'].items() if isinstance(t.get('tage'), dict) else ():
        if re.fullmatch('[0-9]{1,9}', str(k)) and isinstance(v, list) and len(v) == FAECHER and all(isinstance(x, list) and len(x) == 3 and all(map(ganz, x)) and 0 <= x[0] <= x[1] and 0 <= x[2] <= x[1] for x in v): tage[str(k)] = [list(x) for x in v]
    for x in t['offen'] if isinstance(t.get('offen'), list) else ():
        if isinstance(x, list) and len(x) == 3 and ganz(x[0]) and all(isinstance(z, str) for z in x[1:]): offen.append(list(x))
    return {'seit': t['seit'] if ganz(t.get('seit')) else None, 'bis': t['bis'] if ganz(t.get('bis')) else None, 'tage': tage, 'offen': offen}


def zaehlen(t, q, tut):
    """Das Viertel q ist da, der Plan tut darin 'tut' (Zeichen der Spur strom): stimmte, was frueher fest oder halbfest war? Jedes Viertel zaehlt einmal. -> neuer Zaehler"""
    tage = {k: v for k, v in t['tage'].items() if 0 <= q // 96 - int(k) < TREFFER_FENSTER}
    t = {'seit': q if t['seit'] is None or t['seit'] > q or not tage else t['seit'], 'bis': t['bis'], 'tage': tage, 'offen': [x for x in t['offen'] if 0 <= q - x[0] < STUFEN_H[-1]]}
    if tut and (t['bis'] is None or t['bis'] < q or t['bis'] > q + 4):   # weit in der Zukunft gezaehlt: die Uhr stand falsch
        heute = [list(x) for x in tage.get(str(q // 96)) or [[0, 0, 0]] * FAECHER]; davor = [x[1] for x in heute]
        for u, *zz in t['offen']:
            i = q - u
            for m, z in enumerate(zz):
                if 1 <= i < len(z) and z[i] != ' ': f = heute[m * len(STUFEN_H) + _band(i)]; f[0] += z[i] == tut; f[1] += 1
        for f, n in zip(heute, davor): f[2] += f[1] > n
        tage[str(q // 96)] = heute; t['bis'] = q   # auch ohne Vergleich: der Tag war da
    return t


def _summe(t, faecher, letzte=None):
    """-> [Treffer, Zahl, Tage] ueber diese Faecher, auf Wunsch nur die letzten Tage; ein Tag mit zu wenig verglichenen Vierteln in einem Fach zaehlt dort nicht"""
    g = [(k, v[f]) for k, v in sorted(t['tage'].items(), key=lambda x: int(x[0])) for f in faecher if v[f][2] >= TAG_MIN]
    if letzte: g = g[-letzte:]
    return [sum(x[0] for _k, x in g), sum(x[1] for _k, x in g), len({k for k, _x in g})]


def zeigen(t, q, eigen, st):
    """-> (Zaehler samt dem jetzt Festen, Feld klammer fuer die Seite: z = 2 sicher, 1 voraussichtlich, 0 offen je Viertel). st = Stufen der Spur strom ohne die Grenze bei 24 h"""
    fest = klammern(st); halb = [x and not y for x, y in zip(klammern(st, '1'), fest)]; B = len(STUFEN_H)
    if any(fest + halb) and (not t['offen'] or q - t['offen'][-1][0] >= 4): t = dict(t, offen=t['offen'] + [[q] + [''.join(c if k else ' ' for c, k in zip(eigen, kl)).rstrip() for kl in (fest, halb)]])
    wort = []
    for f in range(FAECHER):
        (h, n, tage), (h3, n3, _t) = _summe(t, [f]), _summe(t, [f], TREFFER_TAGE[0]); m = TREFFER_TAGE[f % B]; da = tage >= m and q - t['seit'] >= 96 * m
        w = 2 if da and f < B and h >= TREFFER_MIN[f] * n and h3 >= TREFFER_NEU[0] * n3 else 1 if da and h >= TREFFER_VOR * n and h3 >= TREFFER_NEU[1] * n3 else 0
        wort.append(min(w, wort[-1]) if f % B else w)   # weiter voraus nie mehr als naeher dran
    z = [0 if _band(i) is None else wort[_band(i)] if x else wort[B + _band(i)] if y else 0 for i, (x, y) in enumerate(zip(fest, halb))]
    for w, lang in ((2, KLAMMER_JETZT), (1, KLAMMER_VOR)):   # an der Grenze eines Abstands bleibt kein Rest stehen: zu kurz sicher heisst voraussichtlich, zu kurz voraussichtlich offen
        for v, b, e in _laeufe(z):
            if v == w and e - b < lang: z[b:e] = [w - 1] * (e - b)
    traf = []
    for w in (2, 1):
        h, n, _t = _summe(t, [f for f in range(FAECHER) if wort[f] == w]); traf.append(100 * h // n if n else None)
    if None not in traf and traf[1] >= traf[0]: traf[1] = None   # 'sicher 94 %, voraussichtlich 96 %' verstuende niemand: halbfest bleibt halbfest
    rest = TREFFER_TAGE[0] - min((q - t['seit']) // 96, sum(int(k) < q // 96 for k in t['tage']))   # so viele Tage vergleicht die App noch
    return t, {'z': ''.join(map(str, z)), 'lernt': 0 if any(wort) else max(0, rest), 'traf': traf}


def lesen(ordner):
    """-> die Datei als dict oder None. Wirft nie."""
    try:
        with open(os.path.join(ordner, DATEI), encoding='ascii') as f:
            d = json.load(f)
        return d if isinstance(d, dict) and d.get('fassung') == FASSUNG else None
    except (OSError, ValueError):
        return None


def frueher(d):
    """Die gemerkten Plaene aus der Datei; Unlesbares faellt weg."""
    out = []
    for x in (d or {}).get('plaene') or []:
        try:
            a, z = int(x[0]), x[1]
            if all(isinstance(z[k], str) for k in SPUREN): out.append((a, z))
        except (TypeError, ValueError, KeyError, IndexError):
            continue
    return out


def schreiben(ordner, d):
    p = os.path.join(ordner, DATEI)
    with open(p + '.neu', 'w', encoding='ascii') as f:
        json.dump(d, f, ensure_ascii=True, separators=(',', ':'))
    os.replace(p + '.neu', p)


def merken(alt, q, eigen):
    """Die Plaene der letzten drei Stunden, je Viertel der juengste."""
    return [[a, z] for a, z in alt if q - RUECK_VIERTEL <= a < q] + [[q, eigen]]


def anzeige(d, plan_stand, ab, n):
    """Fuer die Seite: nur, wenn die Stufen zu genau diesem Plan gehoeren -> {'fassung', 'ab', 'schritt', 'strom', 'waerme'} ab Epochensekunde ab, sonst None."""
    if not isinstance(d, dict) or d.get('status') != 'OK' or not plan_stand or d.get('plan') != plan_stand:
        return None
    try:
        k = ab // 900 - int(d['q'])
        z = {s: d['stufen'][s][k:k + n] for s in SPUREN}
    except (TypeError, ValueError, KeyError):
        return None
    if k < 0 or not all(z.values()) or any(set(v) - set('012') for v in z.values()):
        return None
    o = dict(z, fassung=FASSUNG, ab=ab, schritt=900); kl = d.get('klammer')
    if isinstance(kl, dict) and isinstance(kl.get('z'), str) and kl['z'][k:k + n] and not set(kl['z']) - set('012'):   # SICHER_KLAMMER_V1
        o['klammer'] = {'z': kl['z'][k:k + n], 'lernt': kl.get('lernt') or 0, 'traf': kl.get('traf')}
    return o


def selbsttest():
    import tempfile
    n = [0, 0]

    def ck(was, gut, ist=None):
        n[0 if gut else 1] += 1
        if not gut: print('FEHL %s: %r' % (was, ist))
    N = 8
    R = {k: [0.0] * N for k in ('netz', 'akku_ein', 'akku_aus', 'soc', 'wp_an', 'ohm', 'holz', 'auto', 'netzladen')}
    for k, i, v in (('netzladen', 0, 1.0), ('akku_ein', 1, .5), ('akku_aus', 2, .2), ('netz', 3, .2), ('soc', 3, 5.0), ('netz', 4, .2), ('soc', 4, 1.0), ('wp_an', 5, 1), ('holz', 6, 3.0), ('auto', 7, 1.0)): R[k][i] = v
    s = spuren(R, 1.0)
    ck('jedes Tun hat sein Zeichen', s['strom'] == ''.join(chr(48 + x) for x in (8, 16, 24, 32, 0, 4, 0, 1)), s)
    ck('Holz und Waermepumpe stehen in der Waerme, Holz nicht im Strom', s['waerme'] == '00000120', s)
    ck('leere und fehlende Reihen', spuren({}, 1.0) == {'strom': '', 'waerme': ''} and spuren({'netz': [None, .1]}, 0.0)['strom'] == '00', spuren({'netz': [None, .1]}, 0.0))
    alt = [(100 - k, 'x' * k + 'aabb') for k in range(1, 6)]
    ck('gleich in beiden Rechnungen und frueher: sicher', stufen('aabb', ['aabb', 'aabb'], alt, 100) == '2222')
    ck('eine Rechnung anders: eher', stufen('aabb', ['aabb', 'aacb'], alt, 100) == '2212', stufen('aabb', ['aabb', 'aacb'], alt, 100))
    ck('frueher einmal anders: eher', stufen('aabb', ['aabb', 'aabb'], alt[1:] + [(99, 'xaabc')], 100) == '2221')
    ck('beides anders: offen', stufen('aabb', ['aabb', 'aabc'], alt[1:] + [(99, 'xaabc')], 100) == '2220')
    ck('frueher zaehlt dieselbe Uhrzeit, nicht dieselbe Stelle', stufen('ab', ['ab'], [(100 - k, 'z' * k + 'ab') for k in range(1, 5)], 100) == '22')
    ck('zu wenige fruehere Plaene: die Rechnungen entscheiden', stufen('aa', ['aa', 'ab'], alt[:3], 100) == '20' and stufen('aa', ['aa', 'ab'], alt[:4], 100) == '21')
    ck('aelter als drei Stunden zaehlt nicht', stufen('ab', ['ab'], [(80 - k, 'z' * 60) for k in range(6)], 100) == '22')
    ck('weiter als 24 h voraus nie sicher', stufen('a' * 120, ['a' * 120], [], 0) == '2' * 97 + '1' * 23)
    ck('ohne Rechnungen nie sicher', stufen('aabb', [], alt, 100) == '1111')
    ck('ein kuerzeres Szenario ist nicht gleich', stufen('aabb', ['aab'], [], 100) == '2220')
    e = {'strom': 'aabb', 'waerme': '0000'}
    ck('beide Spuren getrennt', bilden(100, e, [e, dict(e, strom='aabc')], []) == {'strom': '2220', 'waerme': '2222'})
    ck('ein Haus, in dem nichts zu steuern ist, sagt nichts', not tut_was([{'strom': '000', 'waerme': '020'}] * 3) and tut_was([{'strom': '000'}, {'strom': '040'}]) and not tut_was([]))
    m = merken([(q, e) for q in range(80, 101)], 100, e)
    ck('gemerkt werden nur drei Stunden, je Viertel einer', [x[0] for x in m] == list(range(88, 101)), [x[0] for x in m])
    ck('die Datei heisst nie wie ein Plan', not DATEI.startswith('plan_'))
    # SICHER_KLAMMER_V1
    K = lambda s: ''.join('x' if x else '.' for x in klammern(s))
    ck('Klammer: drei Stunden am Stueck, ab jetzt reicht eine', K('2222' + '0' * 4 + '2' * 11 + '1' + '2' * 0 + '0' * 3 + '2' * 12) == 'xxxx' + '.' * 19 + 'x' * 12, K('2222' + '0' * 4 + '2' * 11 + '1' + '0' * 3 + '2' * 12))
    ck('Klammer: ein Viertel reisst sie nicht, zwei schon, Zittern ist keine', K('0' + '2' * 8 + '1' + '2' * 8) == '.' + 'x' * 17 and K('0' + '2' * 8 + '11' + '2' * 8) == '.' * 19 and K('0' + '20' * 20) == '.' * 41)
    leer = treffer_lesen(None); ck('ohne Datei beginnt das Zaehlen', leer == {'seit': None, 'bis': None, 'tage': {}, 'offen': []})
    ck('Klammer ab Stufe 1 nimmt die sicheren mit', [klammern('1' * 6 + '2' * 6 + '0', x).count(True) for x in '21'] == [0, 12])
    def lauf(tage, falsch=lambda q, i: False, st='2' * 192, q0=96 * 200):
        t = treffer_lesen(None); w = None
        for q in range(q0, q0 + 96 * tage):
            t = zaehlen(treffer_lesen(json.loads(json.dumps({'treffer': t}))), q, 'H')
            t, w = zeigen(t, q, ''.join('P' if falsch(q, i) else 'H' for i in range(192)), st)
        return t, w
    t1, w1 = lauf(1); ck('am ersten Tag keine Klammer, die Seite sagt wie lange noch', w1 == {'z': '0' * 192, 'lernt': 3, 'traf': [None, None]}, w1)
    t3, w3 = lauf(4); ck('nach drei gezaehlten Tagen Klammern bis 12 h, weiter noch nicht', w3 == {'z': '2' * 49 + '0' * 143, 'lernt': 0, 'traf': [100, None]}, w3)
    t9, w9 = lauf(10); ck('nach sieben Tagen auch weiter, wenn es stimmt', w9['z'] == '2' * 192, w9)
    tf, wf = lauf(10, lambda q, i: i > 48); ck('was weit voraus nicht stimmt, bekommt keine', wf == {'z': '2' * 49 + '0' * 143, 'lernt': 0, 'traf': [100, None]}, wf)
    tg, wg = lauf(10, lambda q, i: (q + i) % 5 == 0); ck('vier von fuenf ist nur voraussichtlich', set(wg['z']) == {'1'} and wg['traf'][0] is None and 78 <= wg['traf'][1] <= 81, wg)
    tg, wg = lauf(10, lambda q, i: (q + i) % 3 == 0); ck('zwei von drei reichen fuer nichts, und die Seite wartet nicht mehr', wg == {'z': '0' * 192, 'lernt': 0, 'traf': [None, None]}, wg)
    th, wh = lauf(10, st='2' * 24 + '1' * 168); ck('halbfest wird nie sicher, auch wenn es immer stimmte', wh['z'] == '2' * 24 + '1' * 168 and wh['traf'] == [100, None], wh)
    th, wh = lauf(10, lambda q, i: i >= 24, '2' * 24 + '1' * 168); ck('fest und halbfest zaehlen getrennt', wh['z'] == '2' * 24 + '0' * 168, wh)
    ck('stuendlich gemerkt, hoechstens 48 h', len(t9['offen']) == 48 and len(json.dumps(t9)) < 16000, (len(t9['offen']), len(json.dumps(t9))))
    ck('dasselbe Viertel zaehlt nur einmal', zaehlen(t9, t9['bis'], 'H')['tage'] == t9['tage'] and zaehlen(t9, t9['bis'] + 1, 'H')['tage'] != t9['tage'])
    ck('nach langer Pause beginnt die Merkliste neu', zaehlen(t9, t9['bis'] + 500, 'H')['offen'] == [] and (lambda x: len(x['tage']) == 1 and x['seit'] == x['bis'])(zaehlen(t9, t9['bis'] + 96 * 40, 'H')))
    ck('ging die Uhr vor, zaehlt es wieder ab der richtigen Zeit', zaehlen(t9, t9['bis'] - 96, 'H')['bis'] == t9['bis'] - 96)
    ck('Kaputtes im Zaehler faellt weg', treffer_lesen({'treffer': {'seit': 'x', 'bis': True, 'tage': {'1': [[2, 1, 1]] * 8, 'a': 1, '2': [[1, 2, 1]] * 8, '3': [[1, 2, 1]] * 4, '4': [[1, 2]] * 8}, 'offen': [[1, 2, 3], 3, [5, 'H'], [6, 'H', '']]}}) == {'seit': None, 'bis': None, 'tage': {'2': [[1, 2, 1]] * 8}, 'offen': [[6, 'H', '']]} and treffer_lesen({'treffer': {'tage': 3, 'offen': 'x'}})['tage'] == {})
    for std in (0, 18, 22):   # gegengelesen 30.12.: drei angebrochene Tage sind keine drei Tage
        ab = 96 * 200 + 4 * std; erst = [None, None]; t = treffer_lesen(None)
        for q in range(ab, ab + 96 * 9):
            t = zaehlen(t, q, 'H'); t, w = zeigen(t, q, 'H' * 192, '2' * 192); erst = [q - ab if x is None and w['z'][i] == '2' else x for x, i in zip(erst, (10, 60))]
            if w['lernt'] == 0 and '2' not in w['z']: erst = ['weder Klammer noch Wartezeit'] * 2
        ck('die ersten Klammern nach drei bis vier vollen Tagen, weiter voraus nach sieben bis acht (Start %d Uhr)' % std, 288 <= erst[0] <= 384 and 672 <= erst[1] <= 768, erst)
    T = lambda *f: {'seit': 0, 'bis': None, 'offen': [], 'tage': {str(k): [[x, 100, 50] for x in f] for k in range(200, 209)}}
    voll = '2' * 192, 'H' * 192; zg = lambda t: zeigen(t, 96 * 209, voll[1], voll[0])[1]
    ck('ein Tag mit wenigen verglichenen Vierteln zaehlt nicht', '2' not in zg({'seit': 0, 'bis': None, 'offen': [], 'tage': {str(k): [[90, 90, 15]] * 8 for k in range(200, 209)}})['z'])
    ck('weiter voraus nie mehr als naeher dran', zg(T(88, 92, 96, 96, 50, 50, 50, 50))['z'] == '1' * 192, zg(T(88, 92, 96, 96, 50, 50, 50, 50)))
    ck('voraussichtlich nie mit mehr Prozent als sicher', zg(T(91, 91, 94, 60, 50, 50, 50, 50))['traf'] == [91, None] and zg(T(94, 94, 86, 60, 50, 50, 50, 50))['traf'] == [94, 86])
    alt = T(*[100] * 8); alt['tage'].update({str(k): [[0, 100, 50]] * 8 for k in (207, 208)}); alt['tage'].update({str(k): [[100, 100, 50]] * 8 for k in range(182, 200)}); ck('zwei ganz falsche Tage nehmen das Wort sofort weg, auch nach guten Wochen', zg(alt)['z'] == '0' * 192 and _summe(alt, [0])[0] >= 0.9 * _summe(alt, [0])[1], zg(alt))
    ck('kein Rest an der Grenze', zeigen(t3, 96 * 210, 'H' * 192, '0' * 46 + '2' * 146)[1]['z'] == '0' * 192, zeigen(t3, 96 * 210, 'H' * 192, '0' * 46 + '2' * 146)[1])
    with tempfile.TemporaryDirectory() as td:
        ck('keine Datei', lesen(td) is None and frueher(None) == [])
        d = {'fassung': FASSUNG, 'status': 'OK', 'plan': 'P1', 'q': 100, 'stufen': {'strom': '2210', 'waerme': '2222'}, 'plaene': m + [['x', 1], [1], None, [5, {'strom': 1}]]}
        schreiben(td, d); g = lesen(td)
        ck('Hin und zurueck, Kaputtes faellt weg', len(frueher(g)) == len(m), frueher(g))
        ck('fuer die Seite ab dem laufenden Viertel', anzeige(g, 'P1', 101 * 900, 99) == {'strom': '210', 'waerme': '222', 'fassung': FASSUNG, 'ab': 101 * 900, 'schritt': 900}, anzeige(g, 'P1', 101 * 900, 99))
        ck('die Klammern gehen mit, ab dem laufenden Viertel', anzeige(dict(g, klammer={'z': '0120', 'lernt': 0, 'traf': [94, 83]}), 'P1', 101 * 900, 99).get('klammer') == {'z': '120', 'lernt': 0, 'traf': [94, 83]} and 'klammer' not in anzeige(dict(g, klammer={'z': '01x0'}), 'P1', 101 * 900, 99))
        ck('zu einem anderen Plan: nichts', anzeige(g, 'P2', 101 * 900, 99) is None and anzeige(g, None, 101 * 900, 99) is None and anzeige(None, 'P1', 90900, 9) is None)
        ck('vor dem Plan, dahinter, Fehler: nichts', anzeige(g, 'P1', 99 * 900, 9) is None and anzeige(g, 'P1', 200 * 900, 9) is None and anzeige(dict(g, status='FEHLER: x'), 'P1', 90900, 9) is None)
        ck('fremde Zeichen: nichts', anzeige(dict(g, stufen={'strom': '29', 'waerme': '22'}), 'P1', 90000, 9) is None)
        open(os.path.join(td, DATEI), 'w').write('{kaputt'); ck('kaputte Datei', lesen(td) is None)
    print('PLAN_SICHER SELBSTTEST %d ok / %d FEHL' % tuple(n))
    return not n[1]


if __name__ == '__main__':
    import sys
    if '--selbsttest' in sys.argv:
        sys.exit(0 if selbsttest() else 1)
    print(__doc__)
