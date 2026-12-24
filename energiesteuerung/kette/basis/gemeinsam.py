"""gemeinsam.py (GEMEINSAM_V1, 24.12.2026) -- der gemeinsame Rechenkern: ein Haus, eine Rechnung.

Alle Speicher, Erzeuger, Geraete und Autos stehen als Bausteine in EINEM gemischt-ganzzahligen linearen Programm ueber einen gemeinsamen Zeitraum
(ENTSCHEIDUNGEN E322, REGELN 2.8). Der Kern kennt nur Grundgroessen: kWh, kW, Cent, an/aus. Er kennt keinen Standort, kein Geraet und keine Entitaet;
die Uebersetzung aus dem Haus und zurueck in den Plan macht der Verteiler (vt_12_gemeinsam.py).

loese(haus, ...) -> dict. Wirft nie: fehlt der Loeser, reicht die Zeit nicht oder ist die Aufgabe nicht loesbar, steht der Grund in 'status', und
der Aufrufer bleibt bei seinem bisherigen Plan.

Eingang `haus` (alle Reihen haben die Laenge K, eine Zahl gilt fuer jeden Schritt):
  dt_h            Laenge jedes Schritts in Stunden; Schritte duerfen nach hinten laenger werden
  strom           preis_ct, einspeisung_ct, pv_kwh, last_kwh, netz_max_kw, einspeise_max_kw; netz_max_kw darf eine Reihe sein; netz_min_kwh (kommt immer aus dem Netz)
  stromspeicher   [{name, jetzt_kwh, min_kwh, max_kwh, laden_kw, entladen_kw, eta_laden, eta_entladen, verschleiss_ct, netzladen, ende_ct,
                    entladen_min_kwh (muss abgeben), zufluss_kwh (eigene Sonne), verlust_kwh (Ruheverlust), reserve_kwh (nach einer Abgabe muss noch so viel darin sein; der Ruheverlust darf weiter darunter ziehen, bis min_kwh), fein,
                    ueberlauf: [{k, streuung_kwh, ct}] (am Ende von Schritt k, dem Hoechststand eines Tages: kommt mehr Sonne als vorhergesagt, geht verloren, was nicht mehr hineinpasst; ct je kWh), warten_ct_h (was eine kWh je Stunde Aufheben kostet),
                    netz: {max_kw, min_kwh, beginn_ct, marge_ct, frueh_ct_h (bei gleichem Preis lieber jetzt laden), laeuft, fein}}]   netz = Laden aus dem Netz als eigene Entscheidung an/aus, ohne Abgabe im selben Schritt
  waermespeicher  [{name, jetzt_kwh, min_kwh, max_kwh, zufluss_kwh, bedarf_kwh, fehlt_ct, fehlt_max_kwh, fehlt_tau_h, ende_ct}]
  erzeuger        [{name, ziele: {speicher: {el_kwh, th_kwh, el_je_kwh, th_je_kwh}}, netz: 'nie'|'preis', stufenlos, min_lauf_h, min_pause_h, start_ct, an, an_h, aus_h,
                    erlaubt, fein}]
  feuer           [{name, ziel, ladung_kwh, dauer_h, preis_ct, gang_ct, erlaubt, hoechstens}]
  heizstab        [{name, ziel, max_kw, nur_ueberschuss}]
  geraete         [{name, profil_kwh_h, dauer_h, erlaubt, fehlt_ct}]
  autos           [{name, bedarf_kwh, min_kw, max_kw, erlaubt, bis_k, fehlt_ct, fein}]
"""
import math
import os
import sys
import time

FASSUNG = 'GEMEINSAM_V1'
INF = float('inf')
UEBERLAUF = ((1.6, 0.14), (0.6, 0.29))   # (Abstand zum vollen Speicher in Streuungen, Steigung): hoechstens 0,02 Streuungen neben dem genauen Erwartungswert

PROZESSOR_BRAUCHT = ('ssse3', 'sse4_1', 'sse4_2', 'popcnt')


def _prozessor(ort='/proc/cpuinfo'):
    """RECHENPAKET_V1 -> '' oder was dem Prozessor fuer das Paket fehlt. Auf amd64 brauchen beide Pakete SSE4.2; ohne stirbt schon der Import (SIGILL, etwa in einer virtuellen
    Maschine vom Typ kvm64), das faengt kein except, und der ganze Planlauf waere weg. ARM hat keine Zeile flags und kann es immer."""
    try:
        with open(ort, encoding='ascii', errors='replace') as f: z = next((x for x in f if x.startswith('flags')), None)
    except OSError:
        return ''
    return ' '.join(x for x in PROZESSOR_BRAUCHT if x not in z.split()) if z else ''


def _paket():
    """RECHENPAKET_V1 -> (highspy, numpy) oder ImportError in Klartext."""
    f = _prozessor()
    if f: raise ImportError('dieser Prozessor kann es nicht (%s)' % f)
    try:
        import numpy
        import highspy
    except ImportError as e:
        raise ImportError('nicht installiert (%s)' % str(e).split('\n')[0][:80])
    except Exception as e:
        raise ImportError('laedt nicht (%s: %s)' % (type(e).__name__, str(e).split('\n')[0][:80]))
    return highspy, numpy


class _Modell:
    """Spalten und Zeilen eines linearen Programms, ohne fremde Pakete zusammengestellt."""

    def __init__(self):
        self.lo, self.hi, self.c, self.ganz, self.zeilen, self.fest = [], [], [], [], [], 0.0

    def neu(self, lo=0.0, hi=INF, c=0.0, ganz=False):
        self.lo.append(float(lo)); self.hi.append(float(max(lo, hi))); self.c.append(float(c)); self.ganz.append(bool(ganz))
        return len(self.c) - 1

    def zeile(self, lo, hi, glieder):
        z = {}
        for j, a in glieder:
            if a: z[j] = z.get(j, 0.0) + a
        self.zeilen.append((float(lo), float(hi), z))


def _reihe(x, K, sonst=0.0):
    if x is None: x = sonst
    if isinstance(x, (int, float, bool)): return [x] * K
    x = list(x)
    if len(x) != K: raise ValueError('Reihe hat %d statt %d Schritte' % (len(x), K))
    return x


def _zurueck(dt, k, h):
    """-> erster Schritt j, der hoechstens h Stunden vor dem Ende von Schritt k beginnt (Fenster fuer Mindestlauf und Pause)."""
    s = 0.0; j = k
    while j >= 0:
        s += dt[j]
        if s >= h - 1e-9: return j
        j -= 1
    return 0


def _deckung(dt, k, h):
    """-> [(Schritt, Anteil des Schritts)] eines Laufs ueber h Stunden ab dem Beginn von Schritt k (was hinter dem Ende liegt, faellt weg)."""
    o = []; r = h; j = k
    while r > 1e-9 and j < len(dt):
        a = min(r, dt[j]); o.append((j, a / dt[j])); r -= a; j += 1
    return o


def baue(haus):
    """-> (Modell, Griffe): das lineare Programm und die Spaltennummern je Groesse."""
    m = _Modell(); dt = list(haus['dt_h']); K = len(dt); g = {'K': K, 'dt': dt}
    s = haus['strom']; preis = _reihe(s['preis_ct'], K); einsp = _reihe(s.get('einspeisung_ct'), K); pv = _reihe(s.get('pv_kwh'), K); last = _reihe(s.get('last_kwh'), K)
    netz_max = _reihe(60.0 if s.get('netz_max_kw') is None else s['netz_max_kw'], K); e_max = s.get('einspeise_max_kw'); imin = _reihe(s.get('netz_min_kwh'), K)
    netto = [pv[k] - last[k] for k in range(K)]; ueber = [max(0.0, x) for x in netto]
    # Einspeisen lohnt nie mehr als Kaufen: sonst wuerde die Rechnung Strom im Kreis verkaufen (ausser dort, wo ohnehin nichts gekauft werden kann)
    ein = [min(einsp[k], preis[k] - 0.05) if netz_max[k] > 0 else einsp[k] for k in range(K)]
    imp = [m.neu(imin[k], max(imin[k], netz_max[k] * dt[k]), preis[k]) for k in range(K)]
    exp = [m.neu(0, ueber[k] if e_max is None else min(ueber[k], e_max * dt[k]), -ein[k]) for k in range(K)]   # eingespeist wird nur Sonne, nie aus einem Speicher
    weg = [m.neu(0, max(0.0, pv[k]), 0.0) for k in range(K)]   # abgeregelt
    bus = [[(imp[k], 1.0), (exp[k], -1.0), (weg[k], -1.0)] for k in range(K)]
    zug = [[] for _ in range(K)]   # steuerbare Verbraucher im Schritt: (an-Spalte, volle Aufnahme kWh)
    nimmt = [[] for _ in range(K)]   # dieselben mit dem, was sie wirklich aufnehmen: (Spalte, kWh je Einheit)
    ohne_netz = []   # (an-Spalte, Schritt): laeuft er, darf kein Netzstrom fliessen
    g.update(imp=imp, exp=exp, weg=weg, preis=preis, einsp=einsp, netto=netto)

    # ---- Stromspeicher
    g['stromspeicher'] = []; zeit = [0.0]
    for d in dt: zeit.append(zeit[-1] + d)
    for b in haus.get('stromspeicher') or ():
        el, ee = b.get('eta_laden', 0.95), b.get('eta_entladen', 0.95); v = b.get('verschleiss_ct', 0.0); lo = _reihe(b.get('min_kwh'), K); hi = _reihe(b.get('max_kwh'), K)
        lkw, ekw = _reihe(b['laden_kw'], K), _reihe(b['entladen_kw'], K); muss = _reihe(b.get('entladen_min_kwh'), K); zu, verl = _reihe(b.get('zufluss_kwh'), K), _reihe(b.get('verlust_kwh'), K); wt = b.get('warten_ct_h', 0.0)
        # aufheben kostet je Stunde ein wenig: spaetere Abgabe ist etwas teurer; frueh laden ist umsonst (die Sonne laedt den Speicher, sobald sie da ist)
        lad = [m.neu(0, lkw[k] * dt[k], 1e-3 * zeit[k]) for k in range(K)]; ent = [m.neu(muss[k], max(muss[k], ekw[k] * dt[k]), v + wt * zeit[k]) for k in range(K)]
        soc = [m.neu(min(lo[k], b['jetzt_kwh']) if b.get('min_weich', True) else lo[k], max(hi[k], b['jetzt_kwh']), 0.0) for k in range(K)]
        ueb = [m.neu(0, zu[k], 0.0) if zu[k] > 0 else None for k in range(K)]   # eigene Sonne, die nicht mehr hineinpasst
        fehl = []
        for k in range(K):
            r = zu[k] - verl[k] + (0 if k else b['jetzt_kwh'])
            m.zeile(r, r, [(soc[k], 1.0), (lad[k], -el), (ent[k], 1.0 / ee)] + ([(soc[k - 1], -1.0)] if k else []) + ([(ueb[k], 1.0)] if ueb[k] is not None else []))
            bus[k] += [(ent[k], 1.0), (lad[k], -1.0)]
            if b.get('min_weich', True) and lo[k] > b['jetzt_kwh'] + 1e-9: fehl.append((k, lo[k]))
        rs = b.get('reserve_kwh'); ab = [None] * K
        if rs is not None:   # Abgeben ist je Schritt eine Entscheidung: nur wenn danach die Reserve noch darin ist
            rs = _reihe(rs, K)
            for k in range(K):
                u = ekw[k] * dt[k]
                if u > 1e-9 and rs[k] > lo[k] + 1e-6:
                    ab[k] = m.neu(0, 1, 0.0, k < b.get('fein', K)); m.zeile(-INF, 0, [(ent[k], 1.0), (ab[k], -u)]); m.zeile(lo[k], INF, [(soc[k], 1.0), (ab[k], lo[k] - rs[k])])
        for u in b.get('ueberlauf') or ():   # was im Mittel ueberlaeuft, wenn die Sonne um streuung_kwh schwankt (Normalverteilung), als zwei Geraden
            for z_, a_ in UEBERLAUF: o_ = m.neu(0, INF, a_ * u['ct']); m.zeile(z_ * u['streuung_kwh'] - hi[u['k']], INF, [(o_, 1.0), (soc[u['k']], -1.0)])
        for k, l_ in fehl:   # eine Untergrenze ueber dem heutigen Stand: so bald wie moeglich, nicht um jeden Preis
            f = m.neu(0, INF, 200.0 * dt[k]); m.zeile(l_, INF, [(soc[k], 1.0), (f, 1.0)])
        m.c[soc[-1]] -= b.get('ende_ct', 0.0) - wt * zeit[-1]
        nl = z = None; n_ = b.get('netz')
        if n_:   # Laden aus dem Netz: je Schritt an oder aus, mindestens min_kwh, nie zugleich mit der Abgabe; ein Beginn (mit seinem Ende) kostet
            nkw = _reihe(n_['max_kw'], K); fein = n_.get('fein', K); mn = n_.get('min_kwh', 0.0); nl = []; z = []; vor = 1.0 if n_.get('laeuft') else 0.0
            for k in range(K):
                ok = nkw[k] > 0 and nkw[k] * dt[k] >= mn
                nk = m.neu(0, nkw[k] * dt[k] if ok else 0.0, n_.get('marge_ct', 0.0) + n_.get('frueh_ct_h', 0.0) * zeit[k]); zk = m.neu(0, 1 if ok else 0, 0.0, ok and k < fein); nl.append(nk); z.append(zk)
                if ok:
                    m.zeile(-INF, 0, [(nk, 1.0), (zk, -nkw[k] * dt[k])])
                    if mn and k < fein: m.zeile(0, INF, [(nk, 1.0), (zk, -mn)])
                    if ekw[k] > 0: m.zeile(-INF, max(muss[k], ekw[k] * dt[k]), [(ent[k], 1.0), (zk, ekw[k] * dt[k])])
                    m.zeile(0, INF, [(lad[k], 1.0), (nk, -1.0)]); m.zeile(0, INF, [(imp[k], 1.0), (nk, -1.0)])   # aus dem Netz heisst: es kommt auch aus dem Netz, nicht von der eigenen Sonne
                    if n_.get('beginn_ct'):
                        s_ = m.neu(0, 1, n_['beginn_ct']); vork = z[k - 1] if k else None
                        m.zeile(-vor if k == 0 else 0, INF, [(s_, 1.0), (zk, -1.0)] + ([(vork, 1.0)] if vork is not None else []))
        g['stromspeicher'].append(dict(name=b['name'], lad=lad, ent=ent, soc=soc, ab=ab, nl=nl, z=z, netzladen=bool(b.get('netzladen', True)) and not n_))

    # ---- Waermespeicher
    g['waermespeicher'] = {}; warm = {}
    for w in haus.get('waermespeicher') or ():
        lo = _reihe(w.get('min_kwh'), K); hi = _reihe(w.get('max_kwh'), K); zu = _reihe(w.get('zufluss_kwh'), K); ab = _reihe(w.get('bedarf_kwh'), K); fc = w.get('fehlt_ct', 100.0)
        jetzt = w['jetzt_kwh']; E = [m.neu(-INF, max(hi[k], jetzt), 0.0) for k in range(K)]; fehl = [m.neu(0, INF, fc) for k in range(K)]; ueb = [m.neu(0, INF, 0.01) for k in range(K)]
        bil = []
        for k in range(K):
            r = zu[k] - ab[k] + (0.0 if k else jetzt)
            bil.append([r, [(E[k], 1.0), (fehl[k], -1.0), (ueb[k], 1.0)] + ([(E[k - 1], -1.0)] if k else [])])
            m.lo[E[k]] = min(lo[k], jetzt - 1e-6 if k == 0 else lo[k])
        fm = w.get('fehlt_max_kwh')
        if fm is not None:   # die Schuld am Haus: was fehlt, kuehlt es aus; sie ist begrenzt und klingt nur mit der Zeit ab
            tau = w.get('fehlt_tau_h', 100.0); sc = [m.neu(0, INF, 0.0) for _ in range(K)]; zuv = [m.neu(0, INF, 60.0 * dt[k]) for k in range(K)]
            for k in range(K):
                m.zeile(w.get('fehlt_jetzt_kwh', 0.0) if k == 0 else 0, INF, [(sc[k], 1.0), (fehl[k], -1.0)] + ([(sc[k - 1], -math.exp(-dt[k] / tau))] if k else []))
                m.zeile(-INF, fm, [(sc[k], 1.0), (zuv[k], -1.0)])
        m.c[E[-1]] -= w.get('ende_ct', 0.0)
        warm[w['name']] = dict(E=E, bil=bil, hi=[max(h, jetzt) for h in hi], lo=lo, jetzt=jetzt); g['waermespeicher'][w['name']] = dict(E=E, fehl=fehl, ueb=ueb)

    # ---- an/aus- und stufenlose Waermeerzeuger mit Strom (Waermepumpen)
    g['erzeuger'] = []
    for e in haus.get('erzeuger') or ():
        erl = _reihe(e.get('erlaubt'), K, True); fein = e.get('fein', K); st = e.get('stufenlos'); war = 1.0 if e.get('an') else 0.0
        an = [m.neu(0, 1 if erl[k] else 0, 0.0, k < fein) for k in range(K)]; start = [m.neu(0, 1, e.get('start_ct', 0.0)) for _ in range(K)]
        teil = {}; elk = [[] for _ in range(K)]
        ziele = list(e['ziele'].items())
        for zn, z in ziele:
            x = an if len(ziele) == 1 else [m.neu(0, 1 if erl[k] else 0, 0.0, k < fein) for k in range(K)]
            el0 = _reihe(z['el_kwh'], K); th0 = _reihe(z['th_kwh'], K); e1 = z.get('el_je_kwh', 0.0); t1 = z.get('th_je_kwh', 0.0); W = warm[zn]; q = []; el = []
            for k in range(K):
                top = W['hi'][k]; bot = min(W['lo'][k], W['jetzt']); vor = W['E'][k - 1] if k else None; qk = m.neu(0, INF, 0.0); q.append(qk); W['bil'][k][1].append((qk, -1.0))
                # Waerme und Aufnahme haengen daran, wie voll der Speicher ist: th = th0 - th1*E, el = el0 + el1*E (gilt nur, wenn sie laeuft)
                m.zeile(-INF, 0, [(qk, 1.0), (x[k], -(th0[k] - t1 * bot))])
                if t1:
                    if vor is None: m.zeile(-INF, 0, [(qk, 1.0), (x[k], -(th0[k] - t1 * W['jetzt']))])
                    else: m.zeile(-INF, t1 * top, [(qk, 1.0), (x[k], -(th0[k] - t1 * top)), (vor, t1)])
                if st:
                    ek = m.neu(0, INF, 0.0); m.zeile(0, INF, [(ek, 1.0), (x[k], -st * el0[k])]); m.zeile(-INF, 0, [(ek, 1.0), (x[k], -el0[k])]); m.zeile(-INF, 0, [(qk, 1.0), (ek, -th0[k] / max(1e-9, el0[k]))]); el.append((ek, 1.0))
                elif e1:
                    ek = m.neu(0, INF, 0.0)
                    if vor is None: m.zeile(0, INF, [(ek, 1.0), (x[k], -(el0[k] + e1 * W['jetzt']))])
                    else: m.zeile(0, INF, [(ek, 1.0), (x[k], -(el0[k] + e1 * bot))]); m.zeile(-e1 * top, INF, [(ek, 1.0), (x[k], -(el0[k] + e1 * top)), (vor, -e1)])
                    el.append((ek, 1.0))
                else: el.append((x[k], el0[k]))
                bus[k].append((el[k][0], -el[k][1])); nimmt[k].append(el[k]); elk[k].append((x[k], el0[k] + e1 * W['jetzt'] * (0 if st else 1)))
            teil[zn] = dict(x=x, q=q, el=el)
        if len(ziele) > 1:
            for k in range(K): m.zeile(0, 0, [(an[k], 1.0)] + [(teil[zn]['x'][k], -1.0) for zn, _z in ziele])
        ml = e.get('min_lauf_h', 0.0); mp = e.get('min_pause_h', 0.0); t = 0.0
        for k in range(K):
            m.zeile(-war if k == 0 else 0, INF, [(start[k], 1.0), (an[k], -1.0)] + ([(an[k - 1], 1.0)] if k else []))
            if ml > dt[k]: m.zeile(-INF, 0, [(start[j], 1.0) for j in range(_zurueck(dt, k, ml), k + 1)] + [(an[k], -1.0)])
            if mp > 0:
                j = _zurueck(dt, k, mp)
                if j > 0: m.zeile(-INF, 1, [(start[i], 1.0) for i in range(j, k + 1)] + [(an[j - 1], 1.0)])
            if war and t < ml - e.get('an_h', 99.0) - 1e-9 and erl[k]: m.lo[an[k]] = 1.0   # der Mindestlauf, den der vorige Plan begann
            if not war and t < mp - e.get('aus_h', 99.0) - 1e-9: m.hi[an[k]] = min(m.hi[an[k]], 0.0)
            t += dt[k]
            zug[k] += elk[k]
            if e.get('netz') == 'nie': ohne_netz.append((an[k], k))
        g['erzeuger'].append(dict(name=e['name'], an=an, start=start, teil=teil))

    # ---- Feuer (Holz, das ein Mensch anzuendet)
    g['feuer'] = []
    for f in haus.get('feuer') or ():
        erl = _reihe(f.get('erlaubt'), K, True); z = []
        for k in range(K):
            if not erl[k]: continue
            d = _deckung(dt, k, f['dauer_h']); voll = sum(dt[j] * a for j, a in d) / f['dauer_h']
            x = m.neu(0, 1, f.get('gang_ct', 0.0) + f['ladung_kwh'] * voll * f.get('preis_ct', 0.0), True); z.append((k, x, d))
            for j, a in d: warm[f['ziel']]['bil'][j][1].append((x, -f['ladung_kwh'] * dt[j] * a / f['dauer_h']))
        for k in range(K):   # ein Feuer nach dem anderen
            zugleich = [(x, 1.0) for _k, x, d in z if any(j == k for j, _a in d)]
            if len(zugleich) > 1: m.zeile(-INF, 1, zugleich)
        if f.get('hoechstens') is not None and z: m.zeile(-INF, f['hoechstens'], [(x, 1.0) for _k, x, _d in z])
        g['feuer'].append(dict(name=f['name'], z=z))

    # ---- Heizstab
    g['heizstab'] = []
    for h in haus.get('heizstab') or ():
        p = [m.neu(0, min(h['max_kw'] * dt[k], ueber[k] if h.get('nur_ueberschuss', True) else INF), 0.0) for k in range(K)]
        for k in range(K):
            bus[k].append((p[k], -1.0)); warm[h['ziel']]['bil'][k][1].append((p[k], -1.0))
            if not h.get('nur_ueberschuss', True): nimmt[k].append((p[k], 1.0))
        g['heizstab'].append(dict(name=h['name'], p=p))

    # ---- Haushaltsgeraete: einmal starten, im Fenster
    g['geraete'] = []
    for a in haus.get('geraete') or ():
        erl = _reihe(a.get('erlaubt'), K, True); prof = a['profil_kwh_h']; d_h = a.get('dauer_h') or len(prof); z = []   # profil_kwh_h: Leistung in kW je gleich langem Stueck
        for k in range(K):
            if not erl[k]: continue
            x = m.neu(0, 1, 0.0, True); z.append((k, x)); stk = d_h / len(prof); pos = 0.0; j = k; rest = dt[k]; verb = {}
            for pw in prof:
                r = stk
                while r > 1e-9 and j < K:
                    y = min(r, rest); verb[j] = verb.get(j, 0.0) + pw * y; r -= y; rest -= y
                    if rest <= 1e-9: j += 1; rest = dt[j] if j < K else 0.0
            for j, e_ in verb.items(): bus[j].append((x, -e_)); zug[j].append((x, e_)); nimmt[j].append((x, e_))
        if z:
            f = m.neu(0, 1, a.get('fehlt_ct', 1000.0)); m.zeile(1, 1, [(x, 1.0) for _k, x in z] + [(f, 1.0)])
        g['geraete'].append(dict(name=a['name'], z=z))

    # ---- Autos
    g['autos'] = []
    for a in haus.get('autos') or ():
        erl = _reihe(a.get('erlaubt'), K, True); fein = a.get('fein', K); p = []; on = []
        for k in range(K):
            ok = bool(erl[k]) and k <= a.get('bis_k', K - 1); pk = m.neu(0, a['max_kw'] * dt[k] if ok else 0, 0.0); p.append(pk); bus[k].append((pk, -1.0)); nimmt[k].append((pk, 1.0))
            if a.get('min_kw') and ok:
                x = m.neu(0, 1, a.get('wechsel_ct', 0.0), k < fein); on.append((k, x)); m.zeile(0, INF, [(pk, 1.0), (x, -a['min_kw'] * dt[k])]); m.zeile(-INF, 0, [(pk, 1.0), (x, -a['max_kw'] * dt[k])])
        f = m.neu(0, INF, a.get('fehlt_ct', 60.0)); m.zeile(a['bedarf_kwh'], a['bedarf_kwh'], [(x, 1.0) for x in p] + [(f, 1.0)])
        g['autos'].append(dict(name=a['name'], p=p, on=on, fehlt=f))

    # ---- zusammensetzen
    for W in warm.values():
        for r, gl in W['bil']: m.zeile(r, r, gl)
    for k in range(K): m.zeile(-netto[k], -netto[k], bus[k])
    for x, k in ohne_netz:   # laeuft der Erzeuger, kommt nichts aus dem Netz -- auch nicht fuer den Haushalt (die Steuerung misst am Zaehler)
        M = max(0.0, -netto[k]) + sum(p for _x, p in zug[k]) + sum(a['max_kw'] * dt[k] for a in haus.get('autos') or ()) + sum(max(_reihe(b['laden_kw'], K)) * dt[k] for b in haus.get('stromspeicher') or ()); m.hi[imp[k]] = min(m.hi[imp[k]], max(M, 1e-3))
        m.zeile(-INF, m.hi[imp[k]], [(imp[k], 1.0), (x, m.hi[imp[k]])])
    if g['stromspeicher']:   # was Speicher abgeben, geht ins Haus: nie in einen anderen Speicher, nie ins Netz
        for k in range(K):
            m.zeile(-INF, max(0.0, -netto[k], sum(m.lo[b['ent'][k]] for b in g['stromspeicher'])), [(b['ent'][k], 1.0) for b in g['stromspeicher']] + [(j, -a) for j, a in nimmt[k]])
    nur_sonne = [b for b in g['stromspeicher'] if not b['netzladen']]
    if nur_sonne:   # ohne Netzladen laden alle Speicher zusammen nur, was nach Haushalt und laufenden Geraeten uebrig ist; was aus dem Netz kommt, zaehlt extra
        for k in range(K):
            m.zeile(-INF, ueber[k], [(b['lad'][k], 1.0) for b in nur_sonne] + [(b['nl'][k], -1.0) for b in nur_sonne if b['nl']] + [(x, min(p, ueber[k])) for x, p in zug[k]])
    return m, g


class Rechner:
    """Die Aufgabe im Loeser, um sie mit geaenderten Grenzen noch einmal zu rechnen (was kostet die andere Entscheidung, Luecken schliessen). Wirft; loese() faengt."""

    def __init__(self, haus, zeit_s=20.0, luecke=0.002, luecke_ct=0.5, kerne=1):
        highspy, np = _paket(); self.hs, t0 = highspy, time.time()
        m, g = baue(haus); self.m, self.g = m, g; n = len(m.c); z = m.zeilen
        lp = highspy.HighsLp(); lp.num_col_ = n; lp.num_row_ = len(z); lp.col_cost_ = np.array(m.c); lp.col_lower_ = np.array(m.lo); lp.col_upper_ = np.array(m.hi)
        lp.row_lower_ = np.array([r[0] for r in z]); lp.row_upper_ = np.array([r[1] for r in z]); st = [0]; ix = []; va = []
        for _l, _h, gl in z: ix += gl.keys(); va += gl.values(); st.append(len(ix))
        lp.a_matrix_.format_ = highspy.MatrixFormat.kRowwise; lp.a_matrix_.start_ = np.array(st, dtype=np.int32); lp.a_matrix_.index_ = np.array(ix, dtype=np.int32); lp.a_matrix_.value_ = np.array(va)
        lp.integrality_ = [highspy.HighsVarType.kInteger if x else highspy.HighsVarType.kContinuous for x in m.ganz]
        h = self.h = highspy.Highs()
        for k_, v_ in (('output_flag', False), ('threads', int(kerne)), ('time_limit', float(zeit_s)), ('mip_rel_gap', float(luecke)), ('mip_abs_gap', float(luecke_ct))): h.setOptionValue(k_, v_)
        h.passModel(lp); self.ganz = [j for j in range(n) if m.ganz[j]]; self.bau_s = time.time() - t0

    def rechne(self, start=None):
        """-> {'status', 'ct', 'schranke_ct', 'offen_ct', 'zeit_s', 'fertig', 'x'}"""
        t0 = time.time(); h = self.h
        if start is not None:
            so = self.hs.HighsSolution(); so.col_value = list(start); h.setSolution(so)
        h.run(); info = h.getInfo(); ms = h.getModelStatus(); x = list(h.getSolution().col_value)
        if info.primal_solution_status != 2 or not x: return {'status': 'keine Loesung: %s' % h.modelStatusToString(ms), 'zeit_s': round(time.time() - t0, 3)}
        ob = info.objective_function_value; sch = info.mip_dual_bound if self.ganz else ob
        return {'status': 'OK', 'ct': ob, 'schranke_ct': sch, 'offen_ct': max(0.0, ob - sch), 'zeit_s': round(time.time() - t0, 3), 'fertig': h.modelStatusToString(ms), 'x': x}

    def grenze(self, j, lo, hi):
        self.h.changeColBounds(int(j), float(lo), float(hi)); self.m.lo[j], self.m.hi[j] = lo, hi

    def fest(self, x):
        """die an/aus-Entscheidungen der Loesung x festhalten: ab jetzt ist es ein rein lineares Programm, jede weitere Rechnung dauert Millisekunden"""
        for j in self.ganz:
            v = float(round(x[j])); self.h.changeColIntegrality(int(j), self.hs.HighsVarType.kContinuous); self.grenze(j, v, v)
        self.ganz = []


def loese(haus, zeit_s=20.0, luecke=0.002, luecke_ct=0.5, kerne=1, start=None):
    """-> {'status': 'OK' | Grund, 'ct', 'schranke_ct', 'offen_ct', 'zeit_s', Reihen ..., 'rechner'}; wirft nie."""
    t0 = time.time()
    try:
        _paket()
    except ImportError as e:
        return {'status': 'Loeser fehlt: %s' % e, 'fassung': FASSUNG}
    try:
        r = Rechner(haus, zeit_s, luecke, luecke_ct, kerne); ng = len(r.ganz); o = r.rechne(start)
        o.update(fassung=FASSUNG, bau_s=round(r.bau_s, 3), zeit_s=round(time.time() - t0, 3), spalten=len(r.m.c), ganz=ng, zeilen=len(r.m.zeilen), rechner=r)
        if o['status'] == 'OK': o.update(ausgabe(r.g, o['x']))
        return o
    except Exception as e:
        return {'status': 'FEHLER: %s: %s' % (type(e).__name__, e), 'zeit_s': round(time.time() - t0, 3), 'fassung': FASSUNG}


def ausgabe(g, x):
    """-> die Reihen der Loesung in Klartext-Schluesseln."""
    r = lambda sp: [x[j] for j in sp]
    o = {'netz': r(g['imp']), 'export': r(g['exp']), 'abgeregelt': r(g['weg'])}
    o['stromspeicher'] = {b['name']: dict({'laden': r(b['lad']), 'entladen': r(b['ent']), 'stand': r(b['soc'])}, **({'aus_netz': r(b['nl'])} if b['nl'] else {})) for b in g['stromspeicher']}
    o['waermespeicher'] = {n: {'stand': r(w['E']), 'fehlt': r(w['fehl']), 'ueber': r(w['ueb'])} for n, w in g['waermespeicher'].items()}
    o['erzeuger'] = {e['name']: {'an': [int(round(v)) if abs(v - round(v)) < 1e-4 else round(v, 3) for v in r(e['an'])], 'ziele': {z: {'an': r(t['x']), 'th': r(t['q']), 'el': [x[j] * a for j, a in t['el']]} for z, t in e['teil'].items()}} for e in g['erzeuger']}
    o['feuer'] = {f['name']: [k for k, j, _d in f['z'] if x[j] > 0.5] for f in g['feuer']}
    o['heizstab'] = {h['name']: r(h['p']) for h in g['heizstab']}
    o['geraete'] = {a['name']: ([k for k, j in a['z'] if x[j] > 0.5] or [None])[0] for a in g['geraete']}
    o['autos'] = {a['name']: {'laden': r(a['p']), 'fehlt': x[a['fehlt']]} for a in g['autos']}
    return o


def selbsttest():
    """Faelle mit bekannter Antwort. Ohne den Loeser wird nur geprueft, dass der Kern das sagt, statt zu werfen."""
    import random
    n = [0, 0]

    def ck(ok, text):
        n[0 if ok else 1] += 1; print('  %s %s' % ('ok  ' if ok else 'FEHL', text))
    A = lambda **k: dict(dict(name='a', jetzt_kwh=2.0, min_kwh=1.0, max_kwh=10.0, laden_kw=4.0, entladen_kw=4.0, eta_laden=0.9, eta_entladen=1.0, verschleiss_ct=0.0, netzladen=False), **k)
    H = lambda preis, last, pv=0.0, sp=None, dt=1.0, **k: dict(dict(dt_h=[dt] * len(preis), strom=dict(preis_ct=preis, einspeisung_ct=8.0, pv_kwh=pv, last_kwh=last), stromspeicher=sp if sp is not None else [A()]), **k)
    import tempfile
    global _prozessor
    with tempfile.TemporaryDirectory() as td:   # RECHENPAKET_V1
        def cpu(t):
            with open(os.path.join(td, 'cpu'), 'w', encoding='ascii') as f: f.write(t)
            return os.path.join(td, 'cpu')
        ck([_prozessor(cpu(t)) for t in ('processor\t: 0\nflags\t\t: fpu sse sse2 pni cx16 hypervisor\n', 'flags\t\t: fpu sse2 ssse3 cx16 sse4_1 sse4_2 popcnt avx\n', 'processor\t: 0\nFeatures\t: fp asimd evtstrm crc32\n')]
           == ['ssse3 sse4_1 sse4_2 popcnt', '', ''] and _prozessor(os.path.join(td, 'fehlt')) == '', 'Prozessor: ohne SSE4.2 fehlt etwas, ARM und unlesbar sperren nichts')
        p0 = _prozessor
        try: _prozessor = lambda: 'sse4_2'; r = loese(H([20, 40, 30], 1.0))
        finally: _prozessor = p0
        ck(r['status'] == 'Loeser fehlt: dieser Prozessor kann es nicht (sse4_2)', 'auf so einem Prozessor wird gar nicht erst geladen: ' + r['status'])
        alt = {k: sys.modules.pop(k) for k in list(sys.modules) if k.split('.')[0] in ('highspy', 'numpy')}
        try:
            sys.path.insert(0, td); os.makedirs(os.path.join(td, 'numpy'))
            for t, w in (("raise ImportError('libstdc++ fehlt')\n", 'nicht installiert (libstdc++ fehlt)'), ("raise RuntimeError('baseline')\n", 'laedt nicht (RuntimeError: baseline)')):
                for k in [k for k in sys.modules if k.split('.')[0] in ('highspy', 'numpy')]: del sys.modules[k]
                with open(os.path.join(td, 'numpy', '__init__.py'), 'w') as f: f.write(t + '#' * len(w) + '\n')
                r = loese(H([20, 40, 30], 1.0)); ck(r['status'] == 'Loeser fehlt: ' + w, 'kaputtes Paket: ' + r['status'])
        finally:
            sys.path.remove(td)
            for k in [k for k in sys.modules if k.split('.')[0] in ('highspy', 'numpy')]: del sys.modules[k]
            sys.modules.update(alt)
    r = loese(H([20, 40, 30], 1.0))
    if r['status'] != 'OK':
        ck(r['status'].startswith('Loeser fehlt'), 'ohne highspy: der Kern sagt es und wirft nicht: ' + r['status']); print('%s SELBSTTEST ohne Loeser: %d ok, %d FEHL' % (FASSUNG, n[0], n[1])); return 1 if n[1] else 0
    rd = lambda L: [round(x, 3) for x in L]
    a = r['stromspeicher']['a']; ck(rd(a['entladen']) == [0, 1, 0] and rd(r['netz']) == [1, 0, 1], 'eine kWh Vorrat geht an die teuerste Stunde: %s' % rd(a['entladen']))
    N_ = lambda **k: dict(dict(max_kw=4.0, min_kwh=0.25, beginn_ct=4.0, marge_ct=1.0), **k)
    r = loese(H([10, 40, 40], [0, 2, 2], sp=[A(jetzt_kwh=1.0, netz=N_())])); a = r['stromspeicher']['a']; ck(rd(a['aus_netz'])[0] == 4.0 and abs(sum(a['entladen']) - 3.6) < 1e-6, 'billig laden, teuer abgeben, mit Verlust: %s %s' % (rd(a['aus_netz']), rd(a['entladen'])))
    r = loese(H([35, 40, 40], [0, 2, 2], sp=[A(jetzt_kwh=1.0, netz=N_())])); ck(sum(r['stromspeicher']['a']['aus_netz']) < 1e-9, 'der Preisabstand traegt den Verlust nicht: kein Laden')
    r = loese(H([10, 40], [0, 0.1], sp=[A(jetzt_kwh=1.0, netz=N_(beginn_ct=0.0))])); ck(sum(r['stromspeicher']['a']['aus_netz']) in (0.0,) or min(x for x in r['stromspeicher']['a']['aus_netz'] if x > 1e-9) >= 0.25 - 1e-6, 'nie weniger als die Mindestmenge')
    r = loese(H([20, 20, 20, 60], [0, 0, 0, 2], sp=[A(jetzt_kwh=1.0, netz=N_(beginn_ct=0.0, frueh_ct_h=0.01))]), luecke_ct=1e-4, luecke=1e-6); ck(rd(r['stromspeicher']['a']['aus_netz'])[:3] == [2.222, 0, 0], 'bei gleichem Preis laedt er frueher: %s' % rd(r['stromspeicher']['a']['aus_netz']))
    r = loese(H([10, 11, 12, 40], [0, 0, 0, 3], sp=[A(jetzt_kwh=1.0, laden_kw=1.0, netz=N_(max_kw=1.0, laeuft=True))])); ck(rd(r['stromspeicher']['a']['aus_netz'])[:3] == [1, 1, 1], 'ein laufender Block geht weiter')
    r = loese(H([20, 40], 1.0, sp=[A(jetzt_kwh=2.0, entladen_min_kwh=[1.0, 0.0])])); ck(rd(r['stromspeicher']['a']['entladen']) == [1, 0], 'was der Speicher abgeben muss, gibt er ab')
    r = loese(H([30, 30, 30], 1.0, sp=[A(warten_ct_h=0.05)])); ck(rd(r['stromspeicher']['a']['entladen']) == [1, 0, 0], 'bei gleichem Preis lieber jetzt')
    r = loese(H([1, 1], [0, 0], pv=[3.0, 0], sp=[A(jetzt_kwh=5.0, verschleiss_ct=0.0)])); ck(rd(r['export']) == [3, 0] or abs(sum(r['export']) - 3) < 1e-6, 'eingespeist wird nur Sonne, nie der Speicher: %s' % rd(r['export']))
    r = loese(H([25.0, 25.0], [0, 3.0], pv=[2.0, 0], sp=[A(jetzt_kwh=0.0, netz=N_(beginn_ct=0.0, marge_ct=-1.0))])); ck(sum(r['stromspeicher']['a']['aus_netz']) < 1e-6, '... und die eigene Sonne gibt sich nicht als Netzladung aus')
    a_ = lambda s: loese(H([30.0, 30.5, 8.0, 31.0], [1.0, 0, 0, 2.0], pv=[0, 0, 1.0, 0], sp=[A(jetzt_kwh=2.0, max_kwh=3.2, ueberlauf=[dict(k=2, streuung_kwh=s, ct=20.0)])]))['stromspeicher']['a']['entladen'][0]
    ck(a_(0.0) < 0.01 and a_(2.0) > 0.99, 'fuer 1 ct wird nur aufgehoben, wenn sicher ist, dass der Speicher bis dahin nicht vollaeuft')
    from math import erf, exp, pi, sqrt
    ck(max(abs(sum(a * max(0.0, z - x / 20) for z, a in UEBERLAUF) - (exp(-(x / 20) ** 2 / 2) / sqrt(2 * pi) - x / 20 * (1 - erf(x / 20 / sqrt(2))) / 2)) for x in range(0, 61)) < 0.03, '... die zwei Geraden treffen den Erwartungswert')
    k2 = dict(name='b', jetzt_kwh=0.5, min_kwh=0.2, max_kwh=1.0, laden_kw=0.0, entladen_kw=0.4, eta_laden=1.0, eta_entladen=1.0, zufluss_kwh=[0, 0.5, 0, 0], verlust_kwh=0.0, netzladen=False, min_weich=False)
    r = loese(H([20, 30, 40, 50], 1.0, sp=[A(jetzt_kwh=2.0), k2])); a, b = r['stromspeicher']['a']['entladen'], r['stromspeicher']['b']['entladen']
    ck(rd(b)[3] == 0.4 and rd(b)[2] == 0.4 and abs(sum(a) - 1) < 1e-6 and rd(r['netz'])[3] == 0.0, 'zwei Speicher zusammen: teuerste Stunde ganz gedeckt, der kleine nutzt seine eigene Sonne: %s %s' % (rd(a), rd(b)))
    r = loese(H([10, 60], [0, 2], sp=[A(jetzt_kwh=5.0, netzladen=True, ende_ct=1.0), dict(k2, max_kwh=9.0, laden_kw=4.0, entladen_kw=4.0, netzladen=True, ende_ct=40.0, zufluss_kwh=0.0)])); a, b = r['stromspeicher']['a'], r['stromspeicher']['b']
    ck(rd(a['entladen'])[0] == 0.0 and rd(b['laden'])[0] == rd(r['netz'])[0] == 4.0 and sum(a['entladen']) + sum(b['entladen']) <= 2 + 1e-6, 'ein Speicher laedt nie den anderen: %s %s %s' % (rd(a['entladen']), rd(b['laden']), rd(r['netz'])))
    z = random.Random(7); schlecht = []
    for v in range(40):   # Zufall: Bilanz, Grenzen, nie zugleich laden und abgeben, nie teurer als ohne Speicher
        K = 48; pr = [z.uniform(5, 45) for _ in range(K)]; pv = [max(0, z.gauss(0, 1)) for _ in range(K)]; la = [z.uniform(0, 1) for _ in range(K)]
        sp = [A(jetzt_kwh=z.uniform(1, 10), verschleiss_ct=3.0, netz=N_() if v % 2 else None), dict(k2, zufluss_kwh=z.uniform(0, 0.1))]; r = loese(H(pr, la, pv=pv, sp=sp, dt=0.5))
        if r['status'] != 'OK': schlecht.append((v, r['status'])); continue
        a, b = r['stromspeicher']['a'], r['stromspeicher']['b']; s = sp[0]['jetzt_kwh']
        for k in range(K):
            s += 0.9 * a['laden'][k] - a['entladen'][k]; bil = pv[k] + r['netz'][k] + a['entladen'][k] + b['entladen'][k] - la[k] - a['laden'][k] - r['export'][k] - r['abgeregelt'][k]
            if abs(bil) > 1e-5 or abs(s - a['stand'][k]) > 1e-5 or not 1 - 1e-5 <= s <= 10 + 1e-5 or (v % 2 and a['aus_netz'][k] > 1e-6 and a['entladen'][k] > 1e-6) or r['export'][k] > max(0, pv[k] - la[k]) + 1e-6: schlecht.append((v, k, bil, s)); break
        if v % 2 == 0 and sum(a['laden'][k] > max(0, pv[k] - la[k]) + 1e-6 for k in range(K)): schlecht.append((v, 'laedt aus dem Netz'))
    ck(not schlecht, '40 Zufallsaufgaben: Bilanz, Grenzen, kein Netzladen ohne Erlaubnis %s' % schlecht[:2])
    r = Rechner(H([20, 40, 30], 1.0)); x = r.rechne(); j = r.g['stromspeicher'][0]['ent'][1]; r.grenze(j, 0, 0); y = r.rechne(); ck(abs(y['ct'] - x['ct'] - 10) < 1e-6, 'die andere Entscheidung nachgerechnet: 10 ct teurer')
    w = dict(dt_h=[1.0] * 6, strom=dict(preis_ct=[30.0] * 6, einspeisung_ct=8.0, pv_kwh=[0, 0, 4, 4, 0, 0], last_kwh=0.3), waermespeicher=[dict(name='p', jetzt_kwh=6.0, min_kwh=0.0, max_kwh=30.0, bedarf_kwh=2.0, fehlt_ct=50.0)],
             erzeuger=[dict(name='wp', netz='nie', start_ct=5.0, ziele={'p': dict(el_kwh=2.0, th_kwh=6.0)})]); r = loese(w); ck(r['erzeuger']['wp']['an'] in ([0, 0, 1, 0, 0, 0], [0, 0, 0, 1, 0, 0]), 'Waermepumpe ohne Netzstrom: laeuft nur in der Sonne: %s' % r['erzeuger']['wp']['an'])
    print('%s SELBSTTEST: %d ok, %d FEHL' % (FASSUNG, n[0], n[1])); return 1 if n[1] else 0


if __name__ == '__main__':
    if '--selbsttest' in sys.argv: sys.exit(selbsttest())
    print(__doc__); sys.exit(2)
