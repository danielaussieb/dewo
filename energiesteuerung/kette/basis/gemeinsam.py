"""gemeinsam.py (GEMEINSAM_V1, 24.12.2026) -- der gemeinsame Rechenkern: ein Haus, eine Rechnung.

Alle Speicher, Erzeuger, Geraete und Autos stehen als Bausteine in EINEM gemischt-ganzzahligen linearen Programm ueber einen gemeinsamen Zeitraum
(ENTSCHEIDUNGEN E322, REGELN 2.8). Der Kern kennt nur Grundgroessen: kWh, kW, Cent, an/aus. Er kennt keinen Standort, kein Geraet und keine Entitaet;
die Uebersetzung aus dem Haus und zurueck in den Plan macht der Verteiler (vt_12_gemeinsam.py).

loese(haus, ...) -> dict. Wirft nie: fehlt der Loeser, reicht die Zeit nicht oder ist die Aufgabe nicht loesbar, steht der Grund in 'status', und
der Aufrufer bleibt bei seinem bisherigen Plan.

Eingang `haus` (alle Reihen haben die Laenge K, eine Zahl gilt fuer jeden Schritt):
  dt_h            Laenge jedes Schritts in Stunden; Schritte duerfen nach hinten laenger werden
  strom           preis_ct, einspeisung_ct, pv_kwh, last_kwh, netz_max_kw, einspeise_max_kw; netz_max_kw darf eine Reihe sein; netz_min_kwh (kommt immer aus dem Netz)
                  netz_weich_kw (Reihe, None = dort keine): lieber nicht mehr aus dem Netz als so viel, jede kWh darueber kostet netz_weich_ct
                  ein_zaehler: True -- wo Kaufen weniger kostet, als Einspeisen bringt, geht nie beides zugleich (sonst kauft die Rechnung neben der eigenen Sonne)
  stromspeicher   [{name, jetzt_kwh, min_kwh, max_kwh, laden_kw, entladen_kw, eta_laden, eta_entladen, verschleiss_ct, netzladen, ende_ct,
                    entladen_min_kwh (muss abgeben), zufluss_kwh (eigene Sonne), verlust_kwh (Ruheverlust), reserve_kwh (nach einer Abgabe muss noch so viel darin sein; der Ruheverlust darf weiter darunter ziehen, bis min_kwh), fein,
                    ueberlauf: [{k, streuung_kwh, ct}] (am Ende von Schritt k, dem Hoechststand eines Tages: kommt mehr Sonne als vorhergesagt, geht verloren, was nicht mehr hineinpasst; ct je kWh), warten_ct_h (was eine kWh je Stunde Aufheben kostet),
                    netz: {max_kw, min_kwh, beginn_ct, marge_ct, frueh_ct_h (bei gleichem Preis lieber jetzt laden), laeuft, fein}}]   netz = Laden aus dem Netz als eigene Entscheidung an/aus, ohne Abgabe im selben Schritt
  waermespeicher  [{name, jetzt_kwh, min_kwh, max_kwh, zufluss_kwh, bedarf_kwh, fehlt_ct, fehlt_max_kwh, fehlt_tau_h, ende_ct,
                    weich_kwh, weich_ct, weich_hoechstens, weich_mehr_ct, weich_bis_k, fehlt_hoechstens, fehlt_bis_kwh}]
                  weich_kwh: darunter ist er zu kalt zum Heizen oder Duschen, der Inhalt faellt trotzdem weiter; jede kWh darunter kostet weich_ct je Stunde
                  weich_hoechstens (kWh mal Stunden), fehlt_hoechstens (kWh): zusammen in den ersten weich_bis_k Schritten nie mehr; jede weitere kostet weich_mehr_ct
                  fehlt_bis_kwh: in diesen Schritten fehlt hoechstens der Bedarf, und nur solange nicht mehr als so viel im Speicher ist (ohne Angabe darf immer etwas fehlen)
  erzeuger        [{name, ziele: {speicher: {el_kwh, th_kwh, el_je_kwh, th_je_kwh, bis_kwh, platz_kwh, platz_ct}}, netz: 'nie'|'preis', stufenlos, min_lauf_h, min_pause_h, start_ct,
                    an, an_h, aus_h, erlaubt, muss, start_erlaubt, netz_nie, kurz_ct, fein, daneben,
                    akku_frei_kwh, akku_je_kwh, akku_voll, netz_not_ct}]
                  muss: je Schritt, wo er laufen muss (ein Lauf, den niemand abbricht); stufenlos: kleinster Anteil der vollen Aufnahme, darueber waehlt der Loeser
                  netz_nie: je Schritt, wo auch mit netz 'preis' keins erlaubt ist
                  akku_frei_kwh: wo kein Netz erlaubt ist, nimmt er neben der Sonne hoechstens so viel aus dem Akku, zusammengezaehlt seit dem letzten vollen Akku (akku_voll: [Schritt]); so viel braucht
                  der Haushalt bis dahin nicht. akku_je_kwh: hoechstens je Schritt. None in der Reihe: dort gilt die Grenze nicht
                  netz_not_ct: je kWh, um die er diese beiden Grenzen verfehlt (ein bekannter Plan passt auf Bruchteile nicht genau); ohne Angabe sind sie fest
                  kurz_ct: ein Lauf darf vor dem Mindestlauf enden (der Speicher ist voll), das kostet so viel je Schritt; ohne Angabe nie
                  bis_kwh: voller laedt er den Speicher nicht (Feuer und Sonne schon); platz_kwh: so viel Platz bis dahin braucht ein Start (platz_ct: je kWh, die fehlt; ohne Angabe fest)
                  daneben: [speicher] -- seine Waerme fuellt im selben Lauf auch diese Speicher, der Loeser teilt sie auf (Boiler neben dem Puffer)
  feuer           [{name, ziel, ladung_kwh, dauer_h, preis_ct, gang_ct, erlaubt, hoechstens, muss, dazu_kwh, daneben}]
                  muss: [Schritt] -- schon angesagt; dazu_kwh: so viel mehr gibt das Feuer je Schritt, solange es brennt (es heizt das Haus mit); daneben: wie oben
  heizstab        [{name, ziel, max_kw, nur_ueberschuss, bis_kwh, fein}]   bis_kwh: voller laedt er den Speicher nicht (Feuer und Sonne schon)
  geraete         [{name, profil_kwh_h, dauer_h, erlaubt, fehlt_ct, start_ct}]   start_ct: was ein Start in diesem Schritt zusaetzlich kostet (haelt einen angesagten Start)
  autos           [{name, bedarf_kwh, min_kw, max_kw, erlaubt, bis_k, fehlt_ct, fein}]
                  oder als Speicher ueber viele Fahrten: {name, stand_kwh, min_kwh, max_kwh, fahrt_kwh, eta, max_kw, erlaubt, fehlt_ct, ende_ct, ohne_akku, akku_anteil, immer_kw, immer_bis_kwh, immer_fein, akku_fest, hoechstens_kw}
                  hoechstens_kw: je Schritt, wo weniger als max_kw geht (nie unter immer_kw)
                  erlaubt: Anteil des Schritts, in dem es steckt; fahrt_kwh: was eine Fahrt in diesem Schritt verbraucht; min_kwh: weniger darf am Ende des Schritts nicht darin sein (fehlt_ct je kWh);
                  ohne_akku: was ein Stromspeicher abgibt, geht nie in dieses Auto. akku_anteil (0..1 je Schritt): hoechstens dieser Teil der Ladung kommt aus Stromspeichern -- eine Wallbox,
                  die nur voll oder gar nicht laedt, zieht mehr, als der Speicher gibt; der Rest kommt aus dem Netz
                  immer_kw: solange es steckt und nicht voll ist (immer_bis_kwh, sonst max_kwh), laedt es wenigstens so; in den ersten immer_fein Schritten genau, danach genaehert (je voller, desto weniger);
                  akku_fest: kWh je Schritt, die dabei zusaetzlich zu akku_anteil aus Stromspeichern kommen duerfen
  fahrplaene      [{name, plaene: [{last_kwh: [kWh je Schritt], ct}]}]   FAHRPLAN_V1: ein Verbraucher mit eigener Rechnung (Regler, Frist, Temperatur): genau einer seiner fertigen Plaene gilt.
                  ct = was dieser Plan ausser dem Strom kostet (Starts, zu kalt, Rest am Ende). Woher die Plaene kommen: loese_mit()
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
        self.lo, self.hi, self.c, self.ganz, self.schritt, self.zeilen, self.fest = [], [], [], [], [], [], 0.0

    def neu(self, lo=0.0, hi=INF, c=0.0, ganz=False, schritt=0):
        self.lo.append(float(lo)); self.hi.append(float(max(lo, hi))); self.c.append(float(c)); self.ganz.append(bool(ganz)); self.schritt.append(schritt)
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
    eins = [bool(s.get('ein_zaehler')) and ueber[k] > 1e-9 and netz_max[k] > 0 and preis[k] <= einsp[k] + 0.05 for k in range(K)]   # hier entscheidet eine Ja-Nein-Groesse, in welche Richtung der Zaehler laeuft
    ein = [min(einsp[k], preis[k] - 0.05) if netz_max[k] > 0 and not eins[k] else einsp[k] for k in range(K)]
    imp = [m.neu(imin[k], max(imin[k], netz_max[k] * dt[k]), preis[k]) for k in range(K)]
    for k, w in enumerate(_reihe(s.get('netz_weich_kw'), K, INF)):
        if w is not None and w * dt[k] < m.hi[imp[k]] - 1e-9: m.zeile(-INF, w * dt[k], [(imp[k], 1.0), (m.neu(0, INF, s['netz_weich_ct']), -1.0)])
    exp = [m.neu(0, ueber[k] if e_max is None else min(ueber[k], e_max * dt[k]), -ein[k]) for k in range(K)]   # eingespeist wird nur Sonne, nie aus einem Speicher
    weg = [m.neu(0, max(0.0, pv[k]), 0.0) for k in range(K)]   # abgeregelt
    bus = [[(imp[k], 1.0), (exp[k], -1.0), (weg[k], -1.0)] for k in range(K)]
    g['kauf'] = {}   # {Schritt: Spalte, 1 = der Zaehler darf dort beziehen, 0 = einspeisen}
    for k in range(K):
        if eins[k]: y = g['kauf'][k] = m.neu(0, 1, 0.0, True, k); m.zeile(-INF, 0, [(imp[k], 1.0), (y, -m.hi[imp[k]])]); m.zeile(-INF, max(0.0, pv[k]), [(exp[k], 1.0), (weg[k], 1.0), (y, max(0.0, pv[k]))])
    zug = [[] for _ in range(K)]   # steuerbare Verbraucher im Schritt: (an-Spalte, volle Aufnahme kWh)
    wer = [{} for _ in range(K)]   # {Verbraucher: das Meiste, was er dem Ueberschuss dieses Schritts nehmen kann}
    nimmt = [[] for _ in range(K)]   # dieselben mit dem, was sie wirklich aufnehmen: (Spalte, kWh je Einheit)
    ohne_netz = []   # (an-Spalte, Schritt, Preis der Notluft oder None): laeuft er, darf kein Netzstrom fliessen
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
                nk = m.neu(0, nkw[k] * dt[k] if ok else 0.0, n_.get('marge_ct', 0.0) + n_.get('frueh_ct_h', 0.0) * zeit[k]); zk = m.neu(0, 1 if ok else 0, 0.0, ok and k < fein, k); nl.append(nk); z.append(zk)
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
        jetzt = w['jetzt_kwh']; E = [m.neu(-INF, max(hi[k], jetzt), 0.0) for k in range(K)]; fehl = [m.neu(0, INF, fc * (1.05 - 0.05 * k / K)) for k in range(K)]; ueb = [m.neu(0, INF, 6.0 - 3.0 * k / K) for k in range(K)]   # weg darf nur, was ohnehin kommt und keinen Platz hat (Sonne, Feuer): sonst kuehlte die Rechnung den Speicher aus, damit die Waermepumpe sparsamer laeuft; und so spaet wie moeglich
       
        bil = []; weich = None if w.get('weich_kwh') is None else _reihe(w['weich_kwh'], K); wct = _reihe(w.get('weich_ct'), K)
        kh = []; kbis = w.get('weich_bis_k', K); fbis = None if w.get('fehlt_bis_kwh') is None else _reihe(w['fehlt_bis_kwh'], K)
        for k in range(K):
            if weich is not None and weich[k] > lo[k] and (wct[k] > 0 or w.get('weich_hoechstens') is not None):
                u = m.neu(0, INF, wct[k] * dt[k]); m.zeile(weich[k], INF, [(E[k], 1.0), (u, 1.0)])
                if k < kbis: kh.append((u, dt[k]))
            r = zu[k] - ab[k] + (0.0 if k else jetzt); m.hi[ueb[k]] = max(0.0, zu[k]) + sum(f['ladung_kwh'] * dt[k] / f['dauer_h'] + _reihe(f.get('dazu_kwh'), K)[k] for f in haus.get('feuer') or () if w['name'] in [f['ziel']] + list(f.get('daneben') or ()))
            bil.append([r, [(E[k], 1.0), (fehl[k], -1.0), (ueb[k], 1.0)] + ([(E[k - 1], -1.0)] if k else [])])
            m.lo[E[k]] = min(lo[k], jetzt - 1e-6 if k == 0 else lo[k])
            if fbis is not None and ab[k] > 0 and k < kbis:   # was fehlt, ist nie mehr als der Bedarf, und es fehlt nur, solange der Speicher zu kalt ist: sonst waere es Waerme aus dem Nichts
                y = m.neu(0, 1, 0.0, True, k); m.hi[fehl[k]] = ab[k]; m.zeile(-INF, 0, [(fehl[k], 1.0), (y, -ab[k])]); h_ = max(hi[k], jetzt); b_ = min(h_, max(lo[k], fbis[k])); m.zeile(-INF, h_, [(E[k], 1.0), (y, h_ - b_), (m.neu(0, INF, 100.0), -1.0)])
        if kh and w.get('weich_hoechstens') is not None: m.zeile(-INF, w['weich_hoechstens'], kh + [(m.neu(0, INF, w.get('weich_mehr_ct', 100.0)), -1.0)])
        if w.get('fehlt_hoechstens') is not None: m.zeile(-INF, w['fehlt_hoechstens'], [(f, 1.0) for f in fehl[:kbis]] + [(m.neu(0, INF, 5.0 * fc), -1.0)])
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
        an = [m.neu(0, 1 if erl[k] else 0, 0.0, k < fein, k) for k in range(K)]; start = [m.neu(0, 1, e.get('start_ct', 0.0)) for _ in range(K)]
        teil = {}; elk = [[] for _ in range(K)]; se = _reihe(e.get('start_erlaubt'), K, True); nn = _reihe(e.get('netz_nie'), K, False); mu = _reihe(e.get('muss'), K, False)
        for k in range(K):
            if not se[k]: m.hi[start[k]] = 0.0
            if mu[k]: m.lo[an[k]] = m.hi[an[k]] = 1.0
        ziele = list(e['ziele'].items())
        for zn, z in ziele:
            x = an if len(ziele) == 1 else [m.neu(0, 1 if erl[k] else 0, 0.0, k < fein, k) for k in range(K)]
            el0 = _reihe(z['el_kwh'], K); th0 = _reihe(z['th_kwh'], K); e1 = z.get('el_je_kwh', 0.0); t1 = z.get('th_je_kwh', 0.0); W = warm[zn]; q = []; el = []; neb = {}
            s_ = min(W['hi'][0], max(min(W['lo'][0], W['jetzt']), W['jetzt'])); elv = [el0[k] + e1 * (W['hi'][k] if st else 0.0) for k in range(K)]   # stufenlos: so viel nimmt sie hoechstens auf
            for k in range(K):
                ab_ = []
                top = W['hi'][k]; bot = min(W['lo'][k], W['jetzt']); vor = W['E'][k - 1] if k else None; qk = m.neu(0, INF, 0.0); q.append(qk); W['bil'][k][1].append((qk, -1.0))
                # Waerme und Aufnahme haengen daran, wie voll der Speicher ist: th = th0 - th1*E, el = el0 + el1*E (gilt nur, wenn sie laeuft)
                m.zeile(-INF, 0, [(qk, 1.0), (x[k], -(th0[k] - t1 * bot))])
                if t1:
                    if vor is None: m.zeile(-INF, 0, [(qk, 1.0), (x[k], -(th0[k] - t1 * W['jetzt']))])
                    else: m.zeile(-INF, t1 * top, [(qk, 1.0), (x[k], -(th0[k] - t1 * top)), (vor, t1)])
                if t1 and not st:   # voll heizt sie; nur im letzten Schritt eines Laufs hoert sie mitten darin auf (der Speicher ist voll) und spart dann auch den Strom. Sonst nur gegen Aufpreis
                    kl, kx = m.neu(0, INF, 25.0), m.neu(0, INF, 150.0); bus[k].append((kl, el0[k] / th0[k] if th0[k] > 0 else 0.0))
                    if vor is None: m.zeile(0, INF, [(qk, 1.0), (kl, 1.0), (kx, 1.0), (x[k], -(th0[k] - t1 * W['jetzt']))])
                    else: m.zeile(0, INF, [(qk, 1.0), (kl, 1.0), (kx, 1.0), (x[k], -th0[k]), (vor, t1)])
                    m.zeile(-INF, 0, [(kl, 1.0), (x[k], -th0[k])])
                    if k + 1 < K: m.zeile(-INF, th0[k], [(kl, 1.0), (x[k + 1], th0[k])])
                if st:
                    voll_e = max(1e-9, el0[k] + e1 * s_); ek = m.neu(0, INF, 0.0); m.zeile(0, INF, [(ek, 1.0), (x[k], -st * voll_e)]); m.zeile(-INF, 0, [(ek, 1.0), (x[k], -max(elv[k], st * voll_e))]); m.zeile(-INF, 0, [(qk, 1.0), (ek, -max(0.0, th0[k] - t1 * s_) / voll_e)]); el.append((ek, 1.0))
                    if e1 and vor is not None: m.zeile(-INF, -e1 * bot, [(ek, 1.0), (x[k], -max(el0[k] + e1 * bot, st * voll_e)), (vor, -e1)])   # so viel, wie sie bei diesem Speicher aufnimmt
                elif e1:
                    ek = m.neu(0, INF, 0.0)
                    if vor is None: m.zeile(0, INF, [(ek, 1.0), (x[k], -(el0[k] + e1 * W['jetzt']))])
                    else: m.zeile(0, INF, [(ek, 1.0), (x[k], -(el0[k] + e1 * bot))]); m.zeile(-e1 * top, INF, [(ek, 1.0), (x[k], -(el0[k] + e1 * top)), (vor, -e1)])
                    el.append((ek, 1.0))
                else: el.append((x[k], el0[k]))
                if z.get('bis_kwh') is not None and top > z['bis_kwh'] + 1e-9:
                    m.zeile(-INF, top, [(W['E'][k], 1.0), (x[k], top - z['bis_kwh']), (m.neu(0, INF, 40.0), -1.0)]); q_top = top
                else: q_top = top if z.get('bis_kwh') is None else max(top, z['bis_kwh'])
                if z.get('platz_kwh') and vor is not None: m.zeile(-INF, q_top, [(vor, 1.0), (start[k], q_top - min(z.get('bis_kwh', q_top), q_top) + z['platz_kwh'])] + ([(m.neu(0, INF, z['platz_ct']), -1.0)] if z.get('platz_ct') else []))
                if z.get('platz_kwh') and vor is None and not war and W['jetzt'] > z.get('bis_kwh', q_top) - z['platz_kwh'] + 1e-9:
                    if z.get('platz_ct'): m.c[start[k]] += z['platz_ct']
                    else: m.hi[start[k]] = 0.0
                for zd in e.get('daneben') or ():   # was er dem zweiten Speicher gibt, fehlt dem ersten
                    y = m.neu(0, INF, 0.0); warm[zd]['bil'][k][1].append((y, -1.0)); W['bil'][k][1].append((y, 1.0)); neb.setdefault(zd, []).append(y); ab_ += [(y, 1.0)]
                if ab_: m.zeile(-INF, 0, ab_ + [(qk, -1.0)])
                bus[k].append((el[k][0], -el[k][1])); nimmt[k].append(el[k]); elk[k].append((x[k], elv[k] if st else el0[k] + e1 * W['jetzt']))
            teil[zn] = dict(x=x, q=q, el=el, neb=neb)
        if len(ziele) > 1:
            for k in range(K): m.zeile(0, 0, [(an[k], 1.0)] + [(teil[zn]['x'][k], -1.0) for zn, _z in ziele])
        ml = e.get('min_lauf_h', 0.0); mp = e.get('min_pause_h', 0.0); t = 0.0
        for k in range(K):
            m.zeile(-war if k == 0 else 0, INF, [(start[k], 1.0), (an[k], -1.0)] + ([(an[k - 1], 1.0)] if k else []))
            if ml > dt[k]: m.zeile(-INF, 0, [(start[j], 1.0) for j in range(_zurueck(dt, k, ml), k + 1)] + [(an[k], -1.0)] + ([(m.neu(0, 1, e['kurz_ct']), -1.0)] if e.get('kurz_ct') else []))
            if mp > 0:
                j = _zurueck(dt, k, mp)
                if j > 0: m.zeile(-INF, 1, [(start[i], 1.0) for i in range(j, k + 1)] + [(an[j - 1], 1.0)])
            if war and t < ml - e.get('an_h', 99.0) - 1e-9 and erl[k]: m.lo[an[k]] = 1.0   # der Mindestlauf, den der vorige Plan begann
            if not war and t < mp - e.get('aus_h', 99.0) - 1e-9: m.hi[an[k]] = min(m.hi[an[k]], 0.0)
            t += dt[k]
            zug[k] += elk[k]; wer[k][('e', len(g['erzeuger']))] = max([0.0] + [p for _x, p in elk[k]])
            if e.get('netz') == 'nie' or nn[k]: ohne_netz.append((an[k], k, e.get('netz_not_ct')))
        fr = e.get('akku_frei_kwh')
        if fr is not None:   # der Haushalt zuerst: ueber die Sonne hinaus nur, was der Akku nach ihm uebrig hat
            fr = _reihe(fr, K); nb = _reihe(e.get('akku_je_kwh'), K, INF); voll_ = set(e.get('akku_voll') or ()); lauf_ = []
            for k in range(K):
                if not (e.get('netz') == 'nie' or nn[k]) or fr[k] is None: lauf_ = []; continue
                if k in voll_: lauf_ = []
                a_ = m.neu(0, max(0.0, min(fr[k], nb[k])), 0.0); m.zeile(-INF, ueber[k], [t_ for zn in teil for t_ in [teil[zn]['el'][k]]] + [(a_, -1.0)] + ([(m.neu(0, INF, e['netz_not_ct']), -1.0)] if e.get('netz_not_ct') else [])); lauf_.append((a_, 1.0))
                if len(lauf_) > 1 and fr[k] < 1e9: m.zeile(-INF, fr[k], list(lauf_))
        g['erzeuger'].append(dict(name=e['name'], an=an, start=start, teil=teil))

    # ---- Feuer (Holz, das ein Mensch anzuendet)
    g['feuer'] = []
    for f in haus.get('feuer') or ():
        erl = _reihe(f.get('erlaubt'), K, True); z = []; dazu = _reihe(f.get('dazu_kwh'), K); gang = _reihe(f.get('gang_ct'), K); gibt = [[] for _ in range(K)]; neb = {}
        for k in range(K):
            if not erl[k]: continue
            d = _deckung(dt, k, f['dauer_h']); voll = sum(dt[j] * a for j, a in d) / f['dauer_h']
            x = m.neu(0, 1, gang[k] + (f['ladung_kwh'] * voll + sum(dazu[j] * a for j, a in d)) * f.get('preis_ct', 0.0), True, k); z.append((k, x, d))
            if k in (f.get('muss') or ()): m.lo[x] = 1.0
            for j, a in d:
                w_ = f['ladung_kwh'] * dt[j] * a / f['dauer_h'] + dazu[j] * a; warm[f['ziel']]['bil'][j][1].append((x, -w_)); gibt[j].append((x, w_))
        for k in range(K):   # ein Feuer nach dem anderen
            zugleich = [(x, 1.0) for _k, x, d in z if any(j == k for j, _a in d)]
            if len(zugleich) > 1: m.zeile(-INF, 1, zugleich)
        if f.get('hoechstens') is not None and z: m.zeile(-INF, f['hoechstens'], [(x, 1.0) for _k, x, _d in z])
        for zd in f.get('daneben') or ():
            neb[zd] = [m.neu(0, INF if gibt[k] else 0, 0.0) for k in range(K)]
            for k in range(K): warm[zd]['bil'][k][1].append((neb[zd][k], -1.0)); warm[f['ziel']]['bil'][k][1].append((neb[zd][k], 1.0))
        for k in range(K):
            if neb and gibt[k]: m.zeile(-INF, 0, [(neb[zd][k], 1.0) for zd in neb] + [(x, -w_) for x, w_ in gibt[k]])
        g['feuer'].append(dict(name=f['name'], z=z, neb=neb))

    # ---- Heizstab
    g['heizstab'] = []
    for h in haus.get('heizstab') or ():
        p = [m.neu(0, min(h['max_kw'] * dt[k], ueber[k] if h.get('nur_ueberschuss', True) else INF), 0.0) for k in range(K)]
        for k in range(K):
            bus[k].append((p[k], -1.0)); warm[h['ziel']]['bil'][k][1].append((p[k], -1.0))
            if not h.get('nur_ueberschuss', True): nimmt[k].append((p[k], 1.0))
        W = warm[h['ziel']]; bis = h.get('bis_kwh')
        for k in range(K):
            if bis is None or W['hi'][k] <= bis + 1e-9 or m.hi[p[k]] <= 0: continue
            y = m.neu(0, 1, 0.0, k < h.get('fein', K), k); m.zeile(-INF, 0, [(p[k], 1.0), (y, -m.hi[p[k]])]); m.zeile(-INF, W['hi'][k], [(W['E'][k], 1.0), (y, W['hi'][k] - bis)])
        g['heizstab'].append(dict(name=h['name'], p=p))

    # ---- Haushaltsgeraete: einmal starten, im Fenster
    g['geraete'] = []
    for a in haus.get('geraete') or ():
        erl = _reihe(a.get('erlaubt'), K, True); prof = a['profil_kwh_h']; d_h = a.get('dauer_h') or len(prof); z = []; sct = _reihe(a.get('start_ct'), K)   # profil_kwh_h: Leistung in kW je gleich langem Stueck
        for k in range(K):
            if not erl[k] and k: continue
            x = m.neu(0, 1 if erl[k] else 0, sct[k], True, k); z.append((k, x)); stk = d_h / len(prof); pos = 0.0; j = k; rest = dt[k]; verb = {}
            for pw in prof:
                r = stk
                while r > 1e-9 and j < K:
                    y = min(r, rest); verb[j] = verb.get(j, 0.0) + pw * y; r -= y; rest -= y
                    if rest <= 1e-9: j += 1; rest = dt[j] if j < K else 0.0
            for j, e_ in verb.items(): bus[j].append((x, -e_)); zug[j].append((x, e_)); nimmt[j].append((x, e_)); nr = ('g', len(g['geraete'])); wer[j][nr] = max(wer[j].get(nr, 0.0), e_)
        if z:
            f = m.neu(0, 1, a.get('fehlt_ct', 1000.0)); m.zeile(1, 1, [(x, 1.0) for _k, x in z] + [(f, 1.0)])
        g['geraete'].append(dict(name=a['name'], z=z))

    # ---- Autos
    g['autos'] = []; dazu = [0.0] * K
    for a in haus.get('autos') or ():
        if a.get('stand_kwh') is not None:
            erl = _reihe(a.get('erlaubt'), K, 1.0); lo = _reihe(a.get('min_kwh'), K); hi = max(a['max_kwh'], a['stand_kwh']); weg_ = _reihe(a.get('fahrt_kwh'), K); et = a.get('eta', 1.0); teil_ = _reihe(a.get('akku_anteil'), K, 1.0); mx = [min(a['max_kw'], x) for x in _reihe(a.get('hoechstens_kw'), K, a['max_kw'])]
            p = [m.neu(0, mx[k] * dt[k] * float(erl[k]), 0.0) for k in range(K)]; c = [m.neu(0, hi, 0.0) for k in range(K)]; f = [m.neu(0, INF, a.get('fehlt_ct', 60.0)) for k in range(K)]
            for k in range(K):   # was fehlt, kommt teuer dazu (von unterwegs): so geht die Rechnung immer auf
                r = (0.0 if k else a['stand_kwh']) - weg_[k]; m.zeile(r, r, [(c[k], 1.0), (p[k], -et), (f[k], -1.0)] + ([(c[k - 1], -1.0)] if k else [])); m.lo[c[k]] = min(lo[k], hi)
                bus[k].append((p[k], -1.0))
                if not a.get('ohne_akku'): nimmt[k].append((p[k], teil_[k]))
            voll = []; im_ = 0.0; hv = min(hi, a.get('immer_bis_kwh', hi)); im = a.get('immer_kw') or 0.0; af = _reihe(a.get('akku_fest'), K)
            for k in range(K if im > 0 else 0):
                e_ = min(im, a['max_kw']) * dt[k] * float(erl[k])
                if e_ <= 0: continue
                fein = k < a.get('immer_fein', K); im_ += e_; v = m.neu(0, 1, 0.0, fein, k); m.zeile(e_, INF, [(p[k], 1.0), (v, e_)]); u_ = min(hv, a['stand_kwh'] + et * im_) if fein and not any(weg_[:k + 1]) else 0.0; m.zeile(u_, INF, [(c[k], 1.0), (v, u_ - hv)])   # v = 1: voll; bis dahin lud es jeden Schritt wenigstens so (enger gefasst rechnet es schneller)
                if fein and voll and voll[-1][0] == k - 1 and not weg_[k]: m.zeile(0, INF, [(v, 1.0), (voll[-1][1], -1.0)])
                if fein: voll.append((k, v))
                if af[k] > 0 and not a.get('ohne_akku'): nimmt[k].append((v, -af[k])); dazu[k] += af[k]
            m.c[c[-1]] -= a.get('ende_ct', 0.0); g['autos'].append(dict(name=a['name'], p=p, on=[], fehlt=f, stand=c, voll=[v for _k, v in voll])); continue
        erl = _reihe(a.get('erlaubt'), K, True); fein = a.get('fein', K); p = []; on = []
        for k in range(K):
            ok = bool(erl[k]) and k <= a.get('bis_k', K - 1); pk = m.neu(0, a['max_kw'] * dt[k] if ok else 0, 0.0); p.append(pk); bus[k].append((pk, -1.0)); nimmt[k].append((pk, 1.0))
            if a.get('min_kw') and ok:
                x = m.neu(0, 1, a.get('wechsel_ct', 0.0), k < fein, k); on.append((k, x)); m.zeile(0, INF, [(pk, 1.0), (x, -a['min_kw'] * dt[k])]); m.zeile(-INF, 0, [(pk, 1.0), (x, -a['max_kw'] * dt[k])])
        f = m.neu(0, INF, a.get('fehlt_ct', 60.0)); m.zeile(a['bedarf_kwh'], a['bedarf_kwh'], [(x, 1.0) for x in p] + [(f, 1.0)])
        g['autos'].append(dict(name=a['name'], p=p, on=on, fehlt=f))

    # ---- Fahrplaene: der Verbraucher rechnet selbst, hier wird gewaehlt
    g['fahrplaene'] = []
    for a in haus.get('fahrplaene') or ():
        z = []; hat = {}
        for p in a['plaene']:
            L = _reihe(p['last_kwh'], K); x = m.neu(0, 1, p.get('ct', 0.0), len(a['plaene']) > 1); z.append(x)
            for k in range(K):
                if L[k] > 1e-9: bus[k].append((x, -L[k])); zug[k].append((x, L[k])); nimmt[k].append((x, L[k])); hat[k] = max(hat.get(k, 0.0), L[k])
        for k, e_ in hat.items(): wer[k][('f', len(g['fahrplaene']))] = e_
        g['fahrplaene'].append(dict(name=a['name'], z=z, zeile=len(m.zeilen))); m.zeile(1, 1, [(x, 1.0) for x in z])

    # ---- zusammensetzen
    for W in warm.values():
        for r, gl in W['bil']: m.zeile(r, r, gl)
    g['preis_zeilen'] = [[(len(m.zeilen) + k, 1.0)] for k in range(K)]   # FAHRPLAN_V1: [(Zeile, Vorzeichen)] je Schritt, in denen eine kWh mehr Last steht; ihre Schattenpreise zusammen sind der Preis dieser kWh
    for k in range(K): m.zeile(-netto[k], -netto[k], bus[k])
    for x, k, not_ in ohne_netz:   # laeuft der Erzeuger, kommt nichts aus dem Netz -- auch nicht fuer den Haushalt (die Steuerung misst am Zaehler)
        M = max(0.0, -netto[k]) + sum(p for _x, p in zug[k]) + sum(a['max_kw'] * dt[k] for a in haus.get('autos') or ()) + sum(max(_reihe(b['laden_kw'], K)) * dt[k] for b in haus.get('stromspeicher') or ()); m.hi[imp[k]] = min(m.hi[imp[k]], max(M, 1e-3))
        m.zeile(-INF, m.hi[imp[k]], [(imp[k], 1.0), (x, m.hi[imp[k]])] + ([(m.neu(0, INF, not_), -1.0)] if not_ else []))
    if g['stromspeicher']:   # was Speicher abgeben, geht ins Haus: nie in einen anderen Speicher, nie ins Netz
        for k in range(K):
            g['preis_zeilen'][k].append((len(m.zeilen), 1.0))
            m.zeile(-INF, max(0.0, -netto[k], sum(m.lo[b['ent'][k]] for b in g['stromspeicher'])) + dazu[k], [(b['ent'][k], 1.0) for b in g['stromspeicher']] + [(j, -a) for j, a in nimmt[k]])
    nur_sonne = [b for b in g['stromspeicher'] if not b['netzladen']]
    g['rest'] = []   # [(Spalte, Ueberschuss, [(an-Spalte, Aufnahme)])]: 1 = nach den laufenden Verbrauchern ist noch Sonne uebrig
    if nur_sonne:   # ohne Netzladen laden alle Speicher zusammen nur, was nach Haushalt und laufenden Geraeten uebrig ist; was aus dem Netz kommt, zaehlt extra
        for k in range(K):
            lad = [(b['lad'][k], 1.0) for b in nur_sonne] + [(b['nl'][k], -1.0) for b in nur_sonne if b['nl']]
            einer = ueber[k] <= 1e-9 or sum(min(p, ueber[k]) for p in wer[k].values()) <= ueber[k] + 1e-9
            if ueber[k] > 1e-9: g['preis_zeilen'][k].append((len(m.zeilen) + (0 if einer else 1), -1.0))
            if einer: m.zeile(-INF, ueber[k], lad + [(x, min(p, ueber[k])) for x, p in zug[k]]); continue
            y = m.neu(0, 1, 0.0, True); M = sum(wer[k].values()); g['rest'].append((y, ueber[k], list(zug[k])))   # mehrere zugleich nehmen mehr als die Sonne gibt: dann bleibt nichts, nicht weniger als nichts
            m.zeile(-INF, 0, lad + [(y, -ueber[k])]); m.zeile(-INF, ueber[k] + M, lad + [(x, p) for x, p in zug[k]] + [(y, M)])
        for k, y in g['kauf'].items():   # ZAEHLER_AKKU_V1: bezieht das Haus gerade, ist keine Sonne uebrig; ein Speicher, der nur Ueberschuss laedt, laedt dann nicht (sonst wartet das Auto auf eine Stunde, in der angeblich beide zugleich aus dem Netz laden)
            m.zeile(-INF, ueber[k], [(b['lad'][k], 1.0) for b in nur_sonne] + [(j, a) for b in nur_sonne if b['nl'] for j, a in ((b['nl'][k], -1.0), (b['z'][k], -ueber[k]))] + [(y, ueber[k])])   # laedt er selbst aus dem Netz, nimmt er die Sonne daneben mit
    return m, g


def startpunkt(g, m, an=None, feuer=None):
    """-> {Spalte: 0/1} fuer die ganzzahligen Groessen eines bekannten Plans (an: {erzeuger: [0/1 je Schritt]}, feuer: {name: [Schritt]}); den Rest rechnet der Loeser aus. So beginnt er beim Plan von heute."""
    o = {}
    for e in g['erzeuger']:
        r = (an or {}).get(e['name'])
        if r is None: continue
        for k, j in enumerate(e['an']):
            if m.ganz[j]: o[j] = min(m.hi[j], max(m.lo[j], float(round(r[k]))))
            if m.ganz[e['start'][k]]: o[e['start'][k]] = float(round(r[k]) > (round(r[k - 1]) if k else 0))
    for f in g['feuer']:
        r = (feuer or {}).get(f['name'])
        if r is not None:
            for k, x, _d in f['z']: o[x] = float(k in r)
    return o


ZEIT_UM = 'Time limit reached'   # so nennt es HiGHS


class Rechner:
    """Die Aufgabe im Loeser, um sie mit geaenderten Grenzen noch einmal zu rechnen (was kostet die andere Entscheidung, Luecken schliessen). Wirft; loese() faengt."""

    def __init__(self, haus, zeit_s=20.0, luecke=0.002, luecke_ct=0.5, kerne=1, ganzzahlig=True):
        highspy, np = _paket(); self.hs, self.zeit_s, self.luecke_ct, t0 = highspy, float(zeit_s), float(luecke_ct), time.time()
        m, g = baue(haus); self.m, self.g = m, g; n = len(m.c); z = m.zeilen
        if not ganzzahlig: m.ganz = [False] * n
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

    def fenster(self, plan, breite_h=8.0, vor_h=4.0, je_s=0.8, ende_s=None, arbeit=None, stuecke=None):
        """Von einem bekannten Plan aus verbessern: zuerst rechnet er genau so, wie plan sagt ({'an': {Erzeuger: [0/1]}, 'feuer': {Name: [Schritt]}}), dann darf sich nacheinander je ein Stueck von breite_h Stunden
        frei aendern (vor_h weiter das naechste), alles ausserhalb bleibt stehen. Jeder Schritt ist hoechstens so teuer wie der vorige, also endet er nie schlechter als plan. Runden, bis eine nichts mehr bringt oder
        ende_s Sekunden um sind. Fuer Haeuser mit kleinem Puffer: dort findet der Loeser die ganze Aufgabe in Sekunden nicht. -> wie rechne(), dazu 'start_ct' (der Plan selbst).
        arbeit, stuecke: nach so vielen Haltepunkten des Loesers endet ein Stueck, nach so vielen Stuecken die Suche. So haengt das Ergebnis nicht davon ab, wie schnell der Rechner gerade ist; die Sekunden sind
        dann nur die Notbremse, und griff sie, steht 'uhr' in der Loesung."""
        t0 = time.time(); zahl = [0]; gerechnet = 0; uhr = False
        if arbeit:
            def halt(e): zahl[0] += 1; e.interrupt(zahl[0] >= arbeit)
            self.h.cbMipInterrupt.subscribe(halt)
        m, h, HV, g = self.m, self.h, self.hs.HighsVarType, self.g; ende_s = self.zeit_s if ende_s is None else ende_s; lo0, hi0 = list(m.lo), list(m.hi); vor = startpunkt(g, m, plan.get('an'), plan.get('feuer')); ganz = list(self.ganz)
        def fest(j, v): self.grenze(j, v, v); h.changeColIntegrality(int(j), HV.kContinuous)
        def frei(j): self.grenze(j, lo0[j], hi0[j]); h.changeColIntegrality(int(j), HV.kInteger)
        for j in ganz:
            if j in vor: fest(j, min(hi0[j], max(lo0[j], vor[j])))
        h.setOptionValue('time_limit', max(0.5, min(ende_s or self.zeit_s, 4 * je_s))); o = self.rechne(); uhr = o.get('fertig') == ZEIT_UM
        if o['status'] == 'OK':
            o['start_ct'] = o['ct']; zeit = [0.0]
            for d in g['dt']: zeit.append(zeit[-1] + d)
            letzt = max([m.schritt[j] for j in ganz], default=-1); bis_h = zeit[letzt + 1]; offen = []; t = 0.0
            while t < bis_h:   # wo die Schritte grob sind, greift ein Stueck weiter: sonst waeren es viele Rechnungen um je zwei, drei Entscheidungen
                d = next(x for k, x in enumerate(g['dt']) if zeit[k + 1] > t + 1e-9); offen.append((t, max(breite_h, 8 * d))); t += max(vor_h, 4 * d)
            alle = list(offen); vorige = o['ct']
            for j in ganz:
                if j not in vor: fest(j, float(round(o['x'][j])))
            while alle and (stuecke is None or gerechnet < stuecke):
                if time.time() - t0 >= ende_s: uhr = True; break
                a, br = alle.pop(0); stueck = [j for j in ganz if a <= zeit[m.schritt[j]] < a + br]
                for j in stueck: self.grenze(j, lo0[j], hi0[j])
                rest = max(0.3, min(je_s, ende_s - (time.time() - t0))); h.setOptionValue('time_limit', h.getRunTime() + rest); r = self.rechne()   # erst ohne Ganzzahligkeit, das dauert Millisekunden: ist selbst dort nichts zu holen, lohnt das Stueck nicht. (Ohne ganze Zahlen zaehlt der Loeser die Zeit ab seinem ersten Lauf, mit ganzen je Lauf.)
                h.setOptionValue('time_limit', rest)
                if r['status'] != 'OK' or r['fertig'] != 'Optimal' or r['ct'] < o['ct'] - self.luecke_ct:
                    for j in stueck: h.changeColIntegrality(int(j), HV.kInteger)
                    zahl[0] = 0; gerechnet += 1; uhr = uhr or r.get('fertig') == ZEIT_UM; r = self.rechne(o['x']); uhr = uhr or r.get('fertig') == ZEIT_UM
                else: r = {'status': 'nichts zu holen'}
                if r['status'] == 'OK' and r['ct'] <= o['ct'] + 1e-6: r['start_ct'] = o['start_ct']; o = r
                for j in stueck: fest(j, float(round(o['x'][j])))
                if not alle and vorige - o['ct'] > 1.0: alle = list(offen); vorige = o['ct']
        for j in ganz: frei(j)
        if arbeit: self.h.cbMipInterrupt.unsubscribe(halt)
        h.setOptionValue('time_limit', self.zeit_s); o['uhr'] = uhr; o['stuecke'] = gerechnet; o['zeit_s'] = round(time.time() - t0, 3); return o

    def preise(self, unten=False):
        """unten: vorsichtig gerechnet, nie mehr, als eine kWh wirklich kostet (fuer die Schranke): ohne den Teil, der nur gilt, solange die Sonne fuer das Geraet reicht. FAHRPLAN_V1, nach rechne() ohne ganze Zahlen (fest() oder ganzzahlig=False) -> ([ct je kWh mehr Last je Schritt], {Fahrplan: was sein jetziger Plan kostet}): was Netz, Sonne und Speicher zusammen dafuer verlangen"""
        d = self.h.getSolution().row_dual
        return [sum(v * d[z] for z, v in L if not unten or v > 0) for L in self.g['preis_zeilen']], {a['name']: d[a['zeile']] for a in self.g['fahrplaene']}

    def grenze(self, j, lo, hi):
        self.h.changeColBounds(int(j), float(lo), float(hi)); self.m.lo[j], self.m.hi[j] = lo, hi

    def fest(self, x):
        """die an/aus-Entscheidungen der Loesung x festhalten: ab jetzt ist es ein rein lineares Programm, jede weitere Rechnung dauert Millisekunden"""
        self.frei = [(j, self.m.lo[j], self.m.hi[j]) for j in self.ganz]   # wie es vor dem Festhalten war
        for j in self.ganz:
            v = float(round(x[j])); self.h.changeColIntegrality(int(j), self.hs.HighsVarType.kContinuous); self.grenze(j, v, v)
        self.h.setOptionValue('time_limit', self.h.getRunTime() + self.zeit_s); self.ganz = []; self._rest(x)   # ohne ganze Zahlen zaehlt der Loeser die Zeit ab seinem ersten Lauf: hat die Suche sie verbraucht, scheiterte sonst jede Nachrechnung sofort

    def frei_voll(self, name, zeit_s, luecke_ct=0.1):
        """nach fest(): wann das Auto name voll ist (immer_kw), entscheidet der Loeser wieder selbst -- wer jetzt mehr laedt, ist frueher voll"""
        self.frei_stellen([(j, 0.0, 1.0) for j in next(a.get('voll') or [] for a in self.g['autos'] if a['name'] == name)], zeit_s, luecke_ct)

    def frei_stellen(self, spalten, zeit_s, luecke_ct=0.1):
        """nach fest(): diese an/aus-Entscheidungen [(Spalte, von, bis)] trifft der Loeser wieder selbst, bis zum naechsten fest()"""
        for j, lo, hi in spalten:
            if j not in self.ganz: self.h.changeColIntegrality(int(j), self.hs.HighsVarType.kInteger); self.grenze(j, lo, hi); self.ganz.append(j)
        self.h.setOptionValue('time_limit', float(zeit_s)); self.h.setOptionValue('mip_abs_gap', float(luecke_ct))

    def _rest(self, x):
        for y, u, zg in self.g['rest']:   # folgt aus dem, was laeuft: so stimmt es auch fuer jede weitere Rechnung mit anderen Speicher-Grenzen
            v = 1.0 if u - sum(p * x[j] for j, p in zg) > 1e-6 else 0.0; self.grenze(y, v, v)

    def anders(self, x, name, k):
        """-> was der Plan mehr kostet (ct, ohne start_ct), wenn das Geraet name in Schritt k startet statt wie in x und nur die Speicher darauf reagieren (Schritt 0 geht immer:
        jetzt von Hand); None, wenn es dort nicht darf oder nicht aufgeht. Haelt die an/aus-Entscheidungen fest wie fest(); die Grenzen kommen danach zurueck."""
        if self.ganz: self.fest(x)
        z = next((dict(a['z']) for a in self.g['geraete'] if a['name'] == name), {}); von = next((j for j, y in z.items() if x[y] > 0.5), None)
        if k not in z or von is None: return None
        if k == von: return 0.0
        a = self.rechne()
        if a['status'] != 'OK': return None
        neu = list(x); neu[z[von]] = 0.0; neu[z[k]] = 1.0; nl = {j for s in self.g['stromspeicher'] for j in s['z'] or ()}; nl = [w for w in self.frei if w[0] in nl]
        alt = [(j, self.m.lo[j], self.m.hi[j]) for j in [z[von], z[k]] + [y for y, _u, _z in self.g['rest']] + [w[0] for w in nl]]
        try:
            self.grenze(z[von], 0.0, 0.0); self.grenze(z[k], 1.0, 1.0); self._rest(neu); b = self.rechne()
            if nl:   # der Speicher darf fuer diesen Start auch zu anderen Zeiten aus dem Netz laden
                for j, lo, hi in nl: self.h.changeColIntegrality(int(j), self.hs.HighsVarType.kInteger); self.grenze(j, lo, hi)
                c = self.rechne(b.get('x'))
                if c['status'] == 'OK' and (b['status'] != 'OK' or c['ct'] < b['ct']): b = c
        finally:
            for j, _lo, _hi in nl: self.h.changeColIntegrality(int(j), self.hs.HighsVarType.kContinuous)
            for j, lo, hi in alt: self.grenze(j, lo, hi)
        return b['ct'] - a['ct'] - self.m.c[z[k]] + self.m.c[z[von]] if b['status'] == 'OK' else None


def loese(haus, zeit_s=20.0, luecke=0.002, luecke_ct=0.5, kerne=1, start=None, plan=None, fenster=None):
    """-> {'status': 'OK' | Grund, 'ct', 'schranke_ct', 'offen_ct', 'zeit_s', Reihen ..., 'rechner'}; wirft nie. plan = {'an', 'feuer'}, fenster = {'breite_h', 'vor_h', 'je_s', 'ende_s', 'arbeit', 'stuecke'}: siehe Rechner.fenster."""
    t0 = time.time()
    try:
        _paket()
    except ImportError as e:
        return {'status': 'Loeser fehlt: %s' % e, 'fassung': FASSUNG}
    try:
        r = Rechner(haus, zeit_s, luecke, luecke_ct, kerne); ng = len(r.ganz); o = r.fenster(plan, **(fenster or {})) if plan else r.rechne(start)
        o.update(fassung=FASSUNG, bau_s=round(r.bau_s, 3), zeit_s=round(time.time() - t0, 3), spalten=len(r.m.c), ganz=ng, zeilen=len(r.m.zeilen), rechner=r)
        if o['status'] == 'OK': o.update(ausgabe(r.g, o['x']))
        return o
    except Exception as e:
        return {'status': 'FEHLER: %s: %s' % (type(e).__name__, e), 'zeit_s': round(time.time() - t0, 3), 'fassung': FASSUNG}


def loese_mit(haus, geber, zeit_s=6.0, luecke=1e-4, luecke_ct=0.05, runden=12, nach=8, wahl=4, uhr=time.time, schranke=False):
    """FAHRPLAN_V1: Verbraucher mitrechnen, die ihre eigene Rechnung haben (Warmwasser, Heizung mit Regler, alles, was sich nicht in wenige gerade Zeilen fassen laesst).
    geber = [{'name', 'plan': der Plan, wie er ohne diese Rechnung waere {last_kwh, ct, ...}, 'antwort': f([ct je kWh je Schritt]) -> der guenstigste eigene Plan zu diesen Preisen {last_kwh, ct, ...} oder None}].
    Hin und her: Das Haus nennt Preise (was eine kWh in jedem Schritt wirklich kostet, mit Akku, Sonne und allen anderen), jeder Verbraucher antwortet mit seinem besten Plan dazu, und mit den neuen Plaenen
    zusammen rechnet das Haus neue Preise, bis keiner mehr etwas Besseres hat (runden). Dann gilt je Verbraucher genau ein Plan: der beste von allen, und von dort aus noch einmal hin und her mit den Preisen
    genau bei dieser Wahl (nach). Zuletzt rechnet der Loeser alles zusammen, je Verbraucher mit seinen besten Plaenen (wahl). Der Plan von heute ist immer dabei: Das Ergebnis ist nach dieser Rechnung nie teurer.
    -> wie loese(), dazu 'fahrplaene' {Name: der gewaehlte Plan}, 'heute_ct' (alle bei ihrem Plan von heute), 'heute' (diese Loesung, wenn eine andere gewaehlt ist), 'runden', 'plaene' (wie viele zur Wahl standen), 'geber_fehler' {Name: Grund} (wer keine Antwort geben konnte).
    schranke: dazu 'unten_ct' -- billiger geht es mit keinem Plan, auch mit keinem, den hier niemand vorschlug (nur zum Pruefen, kostet eine Runde mehr; -INF, wenn ein Verbraucher zu diesen Preisen nichts vorschlaegt). Wirft nie."""
    t0 = uhr(); P = {a['name']: [a['plan']] for a in geber}; f = {a['name']: a['antwort'] for a in geber}; n = 0; kaputt = {}; rest = lambda: zeit_s - (uhr() - t0)
    mit = lambda W=None: dict(haus, fahrplaene=[{'name': k, 'plaene': v if W is None else [v[j] for j in W[k]]} for k, v in P.items()])

    def fragen(r, W=None):
        """-> True, wenn einer zu diesen Preisen einen Plan hat, der billiger ist als der Mix, bei Wahl W als sein gewaehlter"""
        pr, jetzt = r.preise(); neu = False
        if W is not None: jetzt = {k: P[k][v[0]]['ct'] + sum(a * b for a, b in zip(pr, P[k][v[0]]['last_kwh'])) for k, v in W.items()}
        for k in P:
            if rest() <= 0: break
            if k in kaputt: continue
            try: p = f[k](pr)
            except Exception as e: kaputt[k] = '%s: %s' % (type(e).__name__, e); continue   # der eine behaelt, was er hat, die anderen verhandeln weiter
            if p is not None and p['ct'] + sum(a * b for a, b in zip(pr, p['last_kwh'])) < jetzt[k] - luecke_ct and all(p['last_kwh'] != q['last_kwh'] for q in P[k]): P[k].append(p); neu = True
        return neu

    def bester(r, W, o):
        """je Verbraucher der beste eigene Plan, waehrend die anderen bei ihrer Wahl bleiben -> {Name: [Nummern, der beste zuerst]}; r steht danach auf der Wahl. Die angemeldeten Geraete starten wie in o"""
        z = {a['name']: a['z'] for a in r.g['fahrplaene']}
        for a, b in zip(r.g['geraete'], o['rechner'].g['geraete']):
            for (_k, y), (_l, x) in zip(a['z'], b['z']): v = float(round(o['x'][x])); r.grenze(y, v, v)
        def nur(k, j):
            for i, y in enumerate(z[k]): v = 1.0 if i == j else 0.0; r.grenze(y, v, v)
        for k in W: nur(k, W[k][0])
        R = dict(W); alt = None
        while alt != {k: v[0] for k, v in R.items()} and rest() > 0:
            alt = {k: v[0] for k, v in R.items()}
            for k in W:
                ct = {}
                for j in range(len(P[k])):
                    if rest() <= 0 and ct: break
                    nur(k, j); a = r.rechne(); ct[j] = a['ct'] if a['status'] == 'OK' else INF
                L = sorted(ct, key=lambda j: (ct[j], j)); h = R[k][0]
                if ct.get(h, INF) <= ct[L[0]] + 1e-6: L.remove(h) if h in L else None; L.insert(0, h)   # bei Gleichstand bleibt es
                R[k] = L; nur(k, L[0])
            if len(W) == 1: break
        r.rechne(); return R
    try:
        o = loese(mit(), max(0.5, rest()), luecke, luecke_ct)
        if o['status'] != 'OK': return o
        heute = o['ct']; erst = o; W = {k: [0] for k in P}; o['rechner'].fest(o['x']); a = o['rechner'].rechne(); weiter = a['status'] == 'OK' and fragen(o['rechner'], W)
        while weiter and n < runden and rest() > 0:   # die Rechnung ohne ganze Zahlen dauert Millisekunden: sie sammelt die Plaene, die zusammen passen
            r = Rechner(mit(), max(0.5, rest()), luecke, luecke_ct, ganzzahlig=False); n += 1
            weiter = r.rechne()['status'] == 'OK' and fragen(r)
        for _ in range(nach if any(len(v) > 1 for v in P.values()) else 0):
            if rest() <= 0: break
            r = Rechner(mit(), max(0.5, rest()), luecke, luecke_ct, ganzzahlig=False); n += 1; W = bester(r, W, o)
            if rest() <= 0 or not fragen(r, W): break
        w = {k: 0 for k in P}
        if any(v != [0] for v in W.values()):
            W = {k: v[:wahl if haus.get('geraete') or len(P) > 1 else 1] for k, v in W.items()}; b = loese(mit(W), max(0.5, rest()), luecke, luecke_ct)
            if b['status'] == 'OK' and b['ct'] < o['ct'] - 1e-6: o = b; w = {a['name']: W[a['name']][next((j for j, y in enumerate(a['z']) if o['x'][y] > 0.5), 0)] for a in o['rechner'].g['fahrplaene']}
        if schranke:
            r = Rechner(mit(), 60.0, luecke, luecke_ct, ganzzahlig=False); u = r.rechne()['ct']; pr, jetzt = r.preise(unten=True)
            for k in P: p = f[k](pr); u += -INF if p is None else min(0.0, p['ct'] + sum(a * b for a, b in zip(pr, p['last_kwh'])) - jetzt[k])
            o['unten_ct'] = u
        o.update(fahrplaene={k: P[k][j] for k, j in w.items()}, heute_ct=heute, heute=None if o is erst else erst, runden=n, plaene={k: len(v) for k, v in P.items()}, geber_fehler=kaputt, zeit_s=round(uhr() - t0, 3)); return o
    except Exception as e:
        return {'status': 'FEHLER: %s: %s' % (type(e).__name__, e), 'zeit_s': round(uhr() - t0, 3), 'fassung': FASSUNG}


def ausgabe(g, x):
    """-> die Reihen der Loesung in Klartext-Schluesseln."""
    r = lambda sp: [x[j] for j in sp]
    o = {'netz': r(g['imp']), 'export': r(g['exp']), 'abgeregelt': r(g['weg'])}
    o['stromspeicher'] = {b['name']: dict({'laden': r(b['lad']), 'entladen': r(b['ent']), 'stand': r(b['soc'])}, **({'aus_netz': r(b['nl'])} if b['nl'] else {})) for b in g['stromspeicher']}
    o['waermespeicher'] = {n: {'stand': r(w['E']), 'fehlt': r(w['fehl']), 'ueber': r(w['ueb'])} for n, w in g['waermespeicher'].items()}
    o['erzeuger'] = {e['name']: {'an': [int(round(v)) if abs(v - round(v)) < 1e-4 else round(v, 3) for v in r(e['an'])], 'ziele': {z: {'an': r(t['x']), 'th': r(t['q']), 'daneben': {n: r(y) for n, y in t['neb'].items()}, 'el': [x[j] * a for j, a in t['el']]} for z, t in e['teil'].items()}} for e in g['erzeuger']}
    o['feuer'] = {f['name']: [k for k, j, _d in f['z'] if x[j] > 0.5] for f in g['feuer']}
    o['heizstab'] = {h['name']: r(h['p']) for h in g['heizstab']}
    o['geraete'] = {a['name']: ([k for k, j in a['z'] if x[j] > 0.5] or [None])[0] for a in g['geraete']}
    o['autos'] = {a['name']: dict({'laden': r(a['p']), 'fehlt': x[a['fehlt']]} if 'stand' not in a else {'laden': r(a['p']), 'fehlt': sum(r(a['fehlt'])), 'stand': r(a['stand'])}) for a in g['autos']}
    return o


def __getattr__(name):   # PRUEFTEIL_V1: Selbsttest und Attrappen liegen in pruef/gemeinsam_teil.py und kommen erst, wenn jemand sie braucht
    if name not in ('selbsttest',):
        raise AttributeError(name)
    import importlib.util as ilu
    s = ilu.spec_from_file_location('_pruefteil', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pruef', '__init__.py'))
    m = ilu.module_from_spec(s)
    s.loader.exec_module(m)
    return m.dazu(globals(), 'gemeinsam', name)


if __name__ == '__main__':
    if '--selbsttest' in sys.argv: sys.exit(__getattr__('selbsttest')())
    print(__doc__); sys.exit(2)
