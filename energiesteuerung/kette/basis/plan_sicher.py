# -*- coding: ascii -*-
"""basis.plan_sicher -- PLAN_SICHER_V1 (29.12.2026, Paket nach 67, Wunsch vom Betreiber: "umso sicherer der Plan ist, weniger verblasst"): wie sicher ist jede Viertelstunde des Plans?

Zwei Fragen je Viertelstunde, beide ohne feste Grenze fuer Sonne, Preis oder Jahreszeit:
  1. Kommt derselbe Plan heraus, wenn wenig Sonne und viel Verbrauch kommen (knapp), und auch, wenn viel Sonne und wenig Verbrauch kommen (reichlich)?
  2. Stand in den Plaenen der letzten drei Stunden dasselbe?
  2 = beides ja (sicher), 1 = eines (eher sicher), 0 = keines (noch offen). Mit weniger als vier frueheren Plaenen (Neustart) entscheidet nur Frage 1.

Zwei Spuren: strom = Hausakku, Waermepumpe, Heizstab, Autos; waerme = Waermepumpe und Holz (Puffer, Warmwasser). Das Holz zaehlt nicht zum Strom: ob jemand anheizt, plant keine App.
GEMESSEN (593 Laeufe an einem Haus 22. bis 29.12.2026, Akku im Plan gegen den Plan, als das Viertel da war; bis 12 h voraus): sicher traf 89 bis 93 %, eher 58 bis 84 %, offen 43 bis 55 %.
An nachgestellten Wochen Juni, April, Oktober, Maerz: 98 bis 100 % gegen 74 bis 92 %; drei Viertel der Stunden sind dort sicher.
Nur fuer die Anzeige: gerechnet wird, wenn Plan und Auftraege schon geschrieben sind. Kein Steuerweg liest das Ergebnis.
Nur Standardbibliothek, rein. Aufruf: python3 -B basis/plan_sicher.py --selbsttest
"""
import json
import os

FASSUNG = 'PLAN_SICHER_V1'
DATEI = 'sicherheit.json'       # im Ordner des Verteilers; nie plan_*.json, so heissen dort die Plaene und jeder Leser nimmt den juengsten
SZENARIEN = (('knapp', 0.6, 1.3), ('reichlich', 1.4, 0.75))   # Name, Sonne mal, Verbrauch mal
RUECK_VIERTEL = 12              # so weit zurueck zaehlen fruehere Plaene
MIN_PLAENE = 4                  # weniger sagen nichts
NAH_VIERTEL = 96                # weiter als 24 h voraus heisst nichts mehr sicher (an einem Haus im Winter traf sicher dort nur noch 55 bis 61 %)
SPUREN = ('strom', 'waerme')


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


def stufen(eigen, andere, frueher, q):
    """eigen = Zeichen je Viertel ab q (Nummer des Viertels), andere = dieselbe Spur je Szenario, frueher = [[q, Zeichen], ...] -> '2' '1' '0' je Viertel."""
    alt = [(a, z) for a, z in frueher if q - RUECK_VIERTEL <= a < q]
    o = []
    for i, x in enumerate(eigen):
        fest = bool(andere) and all(i < len(z) and z[i] == x for z in andere)
        da = [z[i + q - a] for a, z in alt if i + q - a < len(z)]
        ruhig = all(z == x for z in da) if len(da) >= MIN_PLAENE else fest
        o.append(str(min(int(fest) + int(ruhig), 2 if i <= NAH_VIERTEL else 1)))
    return ''.join(o)


def tut_was(plaene):
    """Plant irgendeiner etwas zu tun? Ohne Akku, Waermepumpe, Heizstab und Auto ist jeder Plan gleich: das heisst nicht sicher, sondern sagt nichts (Fund beim Gegenlesen)."""
    return any(set(z['strom']) - {'0'} for z in plaene)


def bilden(q, eigen, szenarien, frueher):
    """eigen und jedes Szenario = spuren(...); frueher = Liste [q, {'strom', 'waerme'}] -> {'strom': Stufen, 'waerme': Stufen}."""
    return {k: stufen(eigen[k], [z[k] for z in szenarien], [(a, z[k]) for a, z in frueher], q) for k in SPUREN}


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
    return dict(z, fassung=FASSUNG, ab=ab, schritt=900)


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
    with tempfile.TemporaryDirectory() as td:
        ck('keine Datei', lesen(td) is None and frueher(None) == [])
        d = {'fassung': FASSUNG, 'status': 'OK', 'plan': 'P1', 'q': 100, 'stufen': {'strom': '2210', 'waerme': '2222'}, 'plaene': m + [['x', 1], [1], None, [5, {'strom': 1}]]}
        schreiben(td, d); g = lesen(td)
        ck('Hin und zurueck, Kaputtes faellt weg', len(frueher(g)) == len(m), frueher(g))
        ck('fuer die Seite ab dem laufenden Viertel', anzeige(g, 'P1', 101 * 900, 99) == {'strom': '210', 'waerme': '222', 'fassung': FASSUNG, 'ab': 101 * 900, 'schritt': 900}, anzeige(g, 'P1', 101 * 900, 99))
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
