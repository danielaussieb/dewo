# -*- coding: utf-8 -*-
"""puffer_schaetzer.py -- PUFFER_SCHAETZER_V1 (31.12.2026): wie warm ist der Puffer in jeder Hoehe, wenn er nur wenige Fuehler hat?

Bis dahin zaehlte jeder Fuehler ganz fuer sein Stueck des Puffers (bei dreien je ein Drittel). Die Grenze zwischen warmem und kaltem Wasser wandert aber stetig: Solange sie zwischen zwei Fuehlern
liegt, aendert sich keiner, und erreicht sie einen, stuerzt der gerechnete Inhalt ab. Am 23.12. fielen in fuenf Stunden 56 kWh, das Haus verbrauchte 27.

Das Verfahren ist fuer jede Zahl und jede Lage der Fuehler dasselbe, auch fuer einen einzigen:
1. weiterrechnen: Seit dem vorigen Lauf ist oben Waerme entnommen worden (das Haus), das Wasser kam kuehl unten zurueck; Erzeuger ziehen unten kaltes Wasser ab und legen es dort hinein, wo es gleich warm
   ist. So wandert die Grenze im Kopf mit, auch wo kein Fuehler sitzt.
2. messen: Zeigt ein Fuehler etwas anderes als das gerechnete Bild, liegt entweder die Grenze anders (das Bild wird verschoben) oder das Wasser ist anders warm (das Bild wird waermer oder kaelter).
   Welcher Anteil wie viel zaehlt, entscheidet, wie unsicher die Lage gerade ist: An einer steilen Grenze sagt ein Fuehler die Lage auf wenige Prozent genau, im gleich warmen Wasser nichts.
3. Unsicherheit: Sie waechst mit der Waerme, die seither floss, und schrumpft, wenn die Grenze einen Fuehler erreicht.

Rein: keine Datei, kein Netz, kein Import ausser math. Schichten von oben nach unten, Hoehen 0 = ganz oben, 1 = ganz unten."""
import math

VERSION = 'PUFFER_SCHAETZER_V1'
N = 200              # so viele Schichten rechnet er. Bei 50 verwischt das Rechnen selbst die Grenze: am gemessenen Haus lag er dann mit einem Fuehler oben 7,4 statt 4,2 kWh daneben
HOEHE = {'oben': 1.0 / 6.0, 'oben_mitte': 1.0 / 3.0, 'mitte': 0.5, 'mitte_unten': 2.0 / 3.0, 'unten': 5.0 / 6.0}   # ohne Angabe: gleichmaessig verteilt
HUB_K = {'wp': 6.0, 'solar': 10.0, 'heiss': 45.0}   # so viel waermer kommt das Wasser vom Erzeuger zurueck (Waermepumpe, Kollektor, Kessel oder Heizstab)
MESS_K = 1.5         # so genau trifft ein Fuehler das Wasser, das ihn umgibt
FORM = 0.08          # so weit liegt das gerechnete Bild sonst daneben, als Teil des Abstands von warm zu kalt
KORR_H = 2.0         # so lange haengen solche Abweichungen zusammen (zwei Messungen in zehn Minuten sind nicht zwei Beweise)
FLUSS_REL = 0.2      # so ungenau ist die Waerme bekannt, die floss
LAGE_MAX = 0.25      # hoechste Unsicherheit der Lage (Teil der Hoehe)
LAGE_START = 0.15    # ohne Vorgeschichte
FUEHLER_LAGE = 0.05  # so genau ist bekannt, wo der Fuehler sitzt
DURCH = 3.0          # floss seit dem vorigen Lauf ein Drittel des Puffers durch, zaehlt dort, wo ein Fuehler sitzt, nur noch er: in kleinen Puffern liegt die Rechnung sonst dauernd ein Kelvin daneben
STEH_C = 20.0        # so warm ist es um den Puffer
SCHRITT_H = 0.25


def _lage(T, h):
    p = min(max(h * len(T) - 0.5, 0.0), len(T) - 1.0); i = min(int(p), len(T) - 2); f = p - i
    return (1.0 - f) * T[i] + f * T[i + 1]


def _geschichtet(T):
    """Warmes Wasser steigt: Was falsch herum liegt, mischt sich."""
    st = []
    for t in T:
        s, n = t, 1
        while st and st[-1][0] * n < s * st[-1][1]: a, b = st.pop(); s += a; n += b
        st.append((s, n))
    return [s / n for s, n in st for _ in range(n)]


def anteile(hoehen):
    """so viel des Puffers steht fuer jeden Fuehler (bis zur Mitte zum naechsten); drei gleichmaessig verteilte -> je ein Drittel."""
    h = sorted(hoehen); g = [0.0] + [(a + b) / 2.0 for a, b in zip(h, h[1:])] + [1.0]; b = [y - x for x, y in zip(g, g[1:])]
    return [sum(q for x, q in zip(h, b) if x == y) / hoehen.count(y) for y in hoehen]


def hoehen(H):
    """H = [(Vorgabe, Angabe oder None)] von oben nach unten -> die Hoehen, mit denen gerechnet wird. Fuehler ohne Angabe weichen aus, wenn ein eingetragener ueber ihre Vorgabe hinaus sitzt; liegen die
    eingetragenen verkehrt herum (der obere unter dem mittleren), kann das nicht stimmen: dann alle Vorgaben."""
    E = [(i, a) for i, (_v, a) in enumerate(H) if a is not None]; steigt = lambda X: all(b > a for a, b in zip(X, X[1:]))
    if not steigt([a for _i, a in E]): return [v for v, _a in H]
    X = [v if a is None else a for v, a in H]
    if steigt(X): return X
    G = [(-1, 0.0)] + E + [(len(H), 1.0)]
    return [a if a is not None else next(p + (q - p) * (i - m) / (n - m) for (m, p), (n, q) in zip(G, G[1:]) if m < i < n) for i, (_v, a) in enumerate(H)]


def start(mess, rl):
    """ohne Vorgeschichte: zwischen den Fuehlern gleichmaessig, unter dem tiefsten so kalt wie der Ruecklauf. mess = [(Hoehe, C)]"""
    P = sorted(mess); rl = min([rl] + [t for _, t in P])
    if P[-1][0] < 0.7: P.append((1.0, rl))
    T = []
    for i in range(N):
        x = (i + 0.5) / N
        if x <= P[0][0]: T.append(P[0][1])
        elif x >= P[-1][0]: T.append(P[-1][1])
        else: T.append(next(u + (v - u) * (x - a) / (b - a) for (a, u), (b, v) in zip(P, P[1:]) if x <= b))
    return {'fassung': VERSION, 't': _geschichtet(T), 'lage': LAGE_START, 'rl': rl}


def _weiter(T, kwh_k, dt_h, aus_kw, laden, rl, steh_kw):
    """-> (Schichten nach dt_h Stunden, welcher Teil des Puffers dabei durchfloss)"""
    n = len(T); c = kwh_k / n; x = 0.0; rest = aus_kw * dt_h; i = 0
    while rest > 1e-9 and i < n and T[i] > rl + 0.5:
        e = (T[i] - rl) * c; m = min(1.0, rest / e); x += m; rest -= m * e; i += 1
    if x > 0.0:
        E = T + [rl] * (int(x) + 2); k = int(x); f = x - k; T = [(1.0 - f) * E[j + k] + f * E[j + k + 1] for j in range(n)]
    for kw, hub, bis in laden:
        r = kw * dt_h
        while r > 1e-9:
            u = T[-1]; z = min(u + hub, bis); d = z - u
            if d < 0.2: break
            f = min(0.5, r / (c * d)); j = 0
            while j < n - 1 and T[j] >= z: j += 1
            T = T[:j] + [q * (1.0 - f) + y * f for q, y in zip(T[j:], [z] + T[j:])]; r -= f * c * d; x += f
    s = sum(max(0.0, t - STEH_C) for t in T) * c
    v = min(1.0, steh_kw * dt_h / s) if s > 1e-9 else 0.0
    return _geschichtet([t - v * max(0.0, t - STEH_C) for t in T]), x / n


def weiter(Z, mess, dt_h, kwh_k, aus_kw, laden, rl, steh_kw):
    """Z = Zustand vom vorigen Lauf vor dt_h Stunden (None: ohne Vorgeschichte), mess = [(Hoehe, C)] mindestens einer, aus_kw = was das Haus seither oben entnahm, laden = [(kW, Quelle, hoechstens C)]
    mit einer Quelle aus HUB_K, rl = so kalt kommt das Wasser aus dem Haus zurueck, steh_kw = was der Puffer selbst verliert -> neuer Zustand {'t': Schichten von oben nach unten, 'lage': Unsicherheit}"""
    rl = min([rl] + [t for _, t in mess])
    if not Z: return start(mess, rl)
    T = list(Z['t']); sh = Z['lage']; ho = min(mess); k = max(1, int(math.ceil(dt_h / SCHRITT_H - 1e-6)))
    deckel = ho[1] + 3.0 if ho[1] > rl + 20.0 else None   # oben ist schon warm: waermer als dort laedt gerade niemand
    wg = 0.0
    for _ in range(k):
        la = [(kw, HUB_K[q], min(bis, deckel) if q == 'heiss' and deckel else bis) for kw, q, bis in laden if kw > 0.0]
        T, w = _weiter(T, kwh_k, dt_h / k, max(0.0, aus_kw), la, rl, max(0.0, steh_kw))
        wg += w; sh = min(LAGE_MAX, math.sqrt(sh * sh + FLUSS_REL ** 2 * w * 0.05 + 1.6e-5 * dt_h / k) + FLUSS_REL * w * 0.5)
    return _messen(T, sh, sorted(mess), dt_h, rl, wg)


def _messen(T, sh, mess, dt_h, rl, wg=0.0):
    kon = max(T[0], max(t for _, t in mess)) - rl; sT = math.hypot(MESS_K, FORM * kon) * math.sqrt(max(1.0, KORR_H / max(dt_h, 0.02))); D = []
    s2 = sh * sh + FUEHLER_LAGE ** 2
    for h, t in mess:
        b = None
        for k in range(-60, 61):
            d = k * 0.01
            if 0.0 <= h + d <= 1.0:
                e = t - _lage(T, h + d); c = d * d / s2 + (e / sT) ** 2
                if b is None or c < b[0]: b = (c, d, e)
        D.append((h, b[1] * sh * sh / s2, b[2]))
    def feld(x, j):
        if x <= D[0][0]: return D[0][j] * (1.0 if j == 1 else math.exp((x - D[0][0]) / 0.15))
        if x >= D[-1][0]: return D[-1][j] * (1.0 if j == 1 else math.exp((D[-1][0] - x) / 0.15))
        a, b = next((a, b) for a, b in zip(D, D[1:]) if x <= b[0]); return a[j] + (b[j] - a[j]) * (x - a[0]) / (b[0] - a[0]) if b[0] > a[0] else a[j]
    g = min(1.0, max(dt_h / 0.5, DURCH * wg)); X = [(i + 0.5) / len(T) for i in range(len(T))]
    neu = _geschichtet([_lage(T, min(1.0, max(0.0, x + feld(x, 1)))) + g * feld(x, 2) for x in X])
    steil = max(abs(_lage(neu, h + 0.03) - _lage(neu, h - 0.03)) for h, _ in mess) / 0.06
    sh = max(0.005, 1.0 / math.sqrt(1.0 / (sh * sh) + 1.0 / (FUEHLER_LAGE ** 2 + (sT / max(steil, 1e-6)) ** 2)))
    return {'fassung': VERSION, 't': neu, 'lage': sh, 'rl': rl}


def inhalt(Z, kwh_k, bezug_c):
    """kWh ueber dem Bezug"""
    return kwh_k / len(Z['t']) * sum(max(0.0, t - bezug_c) for t in Z['t'])


def temperatur(Z, hoehe):
    return _lage(Z['t'], hoehe)


def nutzbar(Z, kwh_k, soll_c, ab_hoehe=HOEHE['oben'], rl_c=None):
    """so viele kWh kann das Haus noch entnehmen, bis das Wasser oben kaelter als soll_c ist. Was ueber dem obersten Fuehler liegt, zaehlt nicht mit: Zeigt er, dass es kuehl wird, ist es zu spaet.
    rl_c = so kalt kommt das Wasser zurueck; ohne Angabe so kalt wie der kaelteste Fuehler. Der Plan gibt es an: sonst zaehlte ein Puffer, der unten kaelter wird, als voller."""
    n = len(Z['t']); i0 = int(min(ab_hoehe, HOEHE['oben']) * n); rl = Z['rl'] if rl_c is None else min(rl_c, soll_c)
    return kwh_k / n * sum(t - rl for t in Z['t'][i0:] if t >= soll_c)


def unsicher(Z, kwh_k):
    """so viele kWh kann es mehr oder weniger sein (eine Standardabweichung)"""
    return Z['lage'] * kwh_k * max(0.0, Z['t'][0] - Z['rl'])


def gelesen(d):
    """ein gespeicherter Zustand, geprueft -> Z oder None"""
    try:
        T = [float(t) for t in d['t']]; l = float(d['lage']); r = float(d['rl'])
        if d.get('fassung') == VERSION and len(T) == N and all(-10.0 < t < 130.0 for t in T) and 0.0 < l <= LAGE_MAX and -10.0 < r < 130.0: return {'fassung': VERSION, 't': T, 'lage': l, 'rl': r}
    except (KeyError, TypeError, ValueError): pass
    return None


def zum_merken(Z): return {'fassung': Z['fassung'], 't': [round(t, 2) for t in Z['t']], 'lage': round(Z['lage'], 4), 'rl': round(Z['rl'], 2)}


def __getattr__(name):   # PRUEFTEIL_V1: Selbsttest und Attrappen liegen in pruef/puffer_schaetzer_teil.py und kommen erst, wenn jemand sie braucht
    if name not in ('selbsttest',):
        raise AttributeError(name)
    import os
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'puffer_schaetzer', name)


if __name__ == '__main__':
    import sys
    sys.exit(__getattr__('selbsttest')() if '--selbsttest' in sys.argv else 2)
