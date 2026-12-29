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
    def weich(last): h = H([10, 40], last); h['strom'].update(netz_weich_kw=[2.0, None], netz_weich_ct=1000.0); r = loese(h); return r['status'], rd(r['netz'])
    ck(weich([3.0, 1.0]) == ('OK', [2, 1]) and rd(loese(H([10, 40], [3.0, 1.0]))['netz']) == [3, 0], 'weiche Netzgrenze: der Speicher hilft in der billigen Stunde, statt fuer die teure zu warten: %s' % (weich([3.0, 1.0]),))
    ck(weich([5.0, 1.0]) == ('OK', [4, 1]), '... reicht er nicht, bleibt so wenig wie moeglich darueber: %s' % (weich([5.0, 1.0]),))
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
    zw = H([30, 30, 5, 30, 30, 30], 0.0, 0.5, [A(jetzt_kwh=1.0)], geraete=[dict(name=x_, profil_kwh_h=[2.0], erlaubt=[k_ in (0, 2) for k_ in range(6)]) for x_ in 'ab']); r = loese(zw, luecke=0, luecke_ct=0.001)
    ck(r['geraete'] == {'a': 2, 'b': 2} and r['stromspeicher']['a']['laden'][2] < 1e-6, 'zwei Geraete nehmen mehr als die Sonne gibt: beide duerfen in die billige Stunde, der Speicher laedt dort nichts: %s' % r['geraete'])
    zf = dict(zw, geraete=[dict(z_, erlaubt=[k_ == (0 if z_['name'] == 'a' else 2) for k_ in range(6)]) for z_ in zw['geraete']]); an_ = r['rechner'].anders(r['x'], 'a', 0); g_ = loese(zf, luecke=0, luecke_ct=0.001)['ct'] - r['ct']
    ck(an_ is not None and abs(an_ - g_) < 0.05 and r['rechner'].anders(r['x'], 'a', 1) is None and abs(r['rechner'].rechne()['ct'] - r['ct']) < 0.01, 'ein Geraet jetzt statt spaeter: %.2f ct teurer (genau %.2f), danach steht alles wie vorher' % (an_ or 0, g_))
    zw = H([30, 30, 5, 30, 30, 30], 0.0, 0.5, [A(jetzt_kwh=1.0)], waermespeicher=[dict(name='p', jetzt_kwh=0.0, min_kwh=0.0, max_kwh=20.0, bedarf_kwh=[0, 0, 0, 0, 0, 6.0])], erzeuger=[dict(name='wp', ziele={'p': dict(el_kwh=2.0, th_kwh=6.0)})],
           geraete=[dict(name='a', profil_kwh_h=[2.0], erlaubt=[k_ in (0, 2) for k_ in range(6)])]); r = loese(zw, luecke=0, luecke_ct=0.001)
    ck(r['geraete'] == {'a': 2} and r['erzeuger']['wp']['an'] == [0, 0, 1, 0, 0, 0], 'Waermepumpe und Geraet zusammen in der billigen Stunde trotz Sonne: %s, %s' % (r['geraete'], r['erzeuger']['wp']['an']))
    # ---- Auto als Speicher ueber viele Fahrten (GEMEINSAM_AUTO_V1)
    C = lambda **k: dict(dict(name='1', stand_kwh=10.0, min_kwh=0.0, max_kwh=30.0, fahrt_kwh=[0, 0, 8.0, 0], eta=0.8, max_kw=10.0, erlaubt=[1, 1, 0, 1], fehlt_ct=90.0), **k); L_ = lambda r: rd(r['autos']['1']['laden']); S_ = lambda r: rd(r['autos']['1']['stand'])
    r = loese(H([30, 10, 5, 20], 0.0, sp=[], autos=[C(min_kwh=[0, 0, 0, 10.0])])); ck(L_(r) == [0, 10, 0, 0] and S_(r) == [10, 18, 10, 10] and r['autos']['1']['fehlt'] < 1e-6, 'Auto: laedt die Fahrt in der billigsten Stunde vor, in der es da ist: %s %s' % (L_(r), S_(r)))
    r = loese(H([30, 10, 5, 20], 0.0, sp=[], autos=[C(min_kwh=[0, 0, 0, 10.0], max_kwh=14.0)])); ck(L_(r) == [0, 5, 0, 5], '... nie ueber das Ladelimit, der Rest danach: %s' % L_(r))
    r = loese(H([30, 10, 5, 20], 0.0, sp=[], autos=[C(stand_kwh=2.0, erlaubt=0.0)])); ck(r['status'] == 'OK' and abs(r['autos']['1']['fehlt'] - 6.0) < 1e-6, '... ohne Gelegenheit zu laden geht die Rechnung auf und sagt, was fehlt: %s' % r['autos'])
    h_ = H([-40, 20], 0.0, pv=[4.0, 0.0], sp=[], autos=[C(fahrt_kwh=0.0, erlaubt=[1.0, 1.0], min_kwh=12.4, max_kwh=12.4)]); q = loese(h_); h_['strom']['ein_zaehler'] = True; r = loese(h_)
    ck(sum(r['netz']) < 1e-6 and abs(L_(r)[0] - 3.0) < 1e-6 and abs(sum(r['export']) - 1.0) < 1e-6 and sum(q['netz']) > 1.0, 'ein Zaehler: neben der eigenen Sonne kauft er nicht, auch nicht bei minus 40 ct: %s, ohne die Angabe %s' % (rd(r['netz']), rd(q['netz'])))
    zk_ = lambda p_, pv_, **k: loese(dict(dt_h=[0.25] * 4, strom=dict(preis_ct=p_, einspeisung_ct=8.0, pv_kwh=pv_, last_kwh=0.0, ein_zaehler=True, netz_max_kw=11.0), stromspeicher=[A(jetzt_kwh=5.0, laden_kw=5.0, entladen_kw=0.0, ende_ct=20.0, **k)],
                                     autos=[C(stand_kwh=30.0, max_kwh=32.0, fahrt_kwh=0.0, eta=0.85, max_kw=11.0, erlaubt=1.0, ende_ct=17.0)]), luecke_ct=0.0, luecke=0)
    r = zk_([-42.0] * 4, 1.6); a = r['stromspeicher']['a']['laden']; ck(len([1 for x in r['netz'] if x > 1e-6]) == 1 and abs(sum(r['netz']) - (2.0 / 0.85 - 1.6)) < 1e-6 and all(x < 1e-6 or y < 1e-6 for x, y in zip(a, r['netz'])) and abs(sum(a) - 3.75) < 1e-6,
        'ein Zaehler: zieht das Auto aus dem Netz, laedt der Hausakku in dieser Zeit nicht, auch nicht bei minus 42 ct: Netz %s, Akku %s' % (rd(r['netz']), rd(a)))
    r = zk_([-42.0, -42.0, -42.0, 5.0], [1.6, 1.6, 1.6, 0.0], netz=dict(max_kw=[0, 0, 0, 5.0], min_kwh=0.0)); ck(rd(r['stromspeicher']['a']['laden'])[3] == rd(r['netz'])[3] == 1.25 and abs(sum(r['netz']) - 1.25 - (2.0 / 0.85 - 1.6)) < 1e-6, '... wo er selbst aus dem Netz laden darf, laedt er: %s' % rd(r['netz']))
    for p_ in (-42.0, 5.0):
        r = loese(dict(dt_h=[0.25] * 4, strom=dict(preis_ct=p_, einspeisung_ct=8.0, pv_kwh=0.3, last_kwh=0.0, ein_zaehler=True, netz_max_kw=11.0),
                  stromspeicher=[A(jetzt_kwh=2.0, laden_kw=5.0, entladen_kw=0.0, ende_ct=20.0, netz=dict(max_kw=5.0, min_kwh=0.1))]), luecke_ct=0.0, luecke=0)
        ck(rd(r['stromspeicher']['a']['laden']) == [1.25] * 4 and rd(r['netz']) == [0.95] * 4, '... und nimmt die Sonne daneben mit (%d ct): Laden %s, Netz %s' % (p_, rd(r['stromspeicher']['a']['laden']), rd(r['netz'])))
    r = loese(H([40, 40], 0.0, sp=[A(jetzt_kwh=9.0)], autos=[C(fahrt_kwh=0.0, erlaubt=1.0, min_kwh=[0, 14.0], akku_anteil=0.4)])); ck(abs(sum(r['netz']) - 3.0) < 1e-6 and abs(sum(L_(r)) - 5.0) < 1e-6, '... hoechstens 40 Prozent der Ladung aus dem Speicher: Netz %s' % rd(r['netz']))
    r = loese(H([30, 30], 0.0, dt=0.25, sp=[], autos=[C(fahrt_kwh=0.0, erlaubt=[1.0, 0.5], min_kwh=[0, 13.0])])); ck(L_(r) == [2.5, 1.25], '... halb da, halb so viel: %s' % L_(r))
    I_ = lambda **k: C(**dict(dict(fahrt_kwh=0.0, erlaubt=1.0, min_kwh=0.0, stand_kwh=10.0, max_kwh=20.0, eta=1.0, immer_kw=2.0), **k))
    r = loese(H([10, 30, 40, 50, 20, 5], 0.0, sp=[], autos=[I_()]), luecke_ct=0.0); ck(L_(r) == [10, 0, 0, 0, 0, 0], 'Auto laedt immer wenigstens 2 kW: jetzt voll laden ist billiger als weiter mit 2 kW: %s' % L_(r))
    r = loese(H([50, 40, 30, 20, 5, 5], 0.0, sp=[], autos=[I_()]), luecke_ct=0.0); ck(L_(r)[:4] == [2, 2, 2, 2] and abs(sum(L_(r)) - 10.0) < 1e-6, '... spaeter billiger: bis dahin trotzdem 2 kW: %s' % L_(r))
    r = loese(H([50, 5, 40, 30], 0.0, sp=[], autos=[I_(max_kwh=22.0, fahrt_kwh=[0, 0, 4.0, 0], erlaubt=[1, 1, 0, 1])]), luecke_ct=0.0); ck(L_(r) == [2, 2, 0, 2], '... nach der Fahrt wieder: %s' % L_(r))
    r = loese(H([25, 40, 40, 40, 40, 18], 0.0, sp=[], autos=[I_(max_kwh=20.0, immer_bis_kwh=14.0, min_kwh=[0, 0, 0, 0, 0, 20.0])]), luecke_ct=0.0); ck(L_(r) == [4, 0, 0, 0, 0, 6], '... nur bis zum Ladelimit, das Ladeziel darueber ist frei: %s' % L_(r))
    h_ = H([40, 40], 0.0, sp=[A(jetzt_kwh=9.0)], autos=[I_(max_kwh=40.0, akku_anteil=0.25, akku_fest=1.5)]); r = loese(h_, luecke_ct=0.0); ck(L_(r) == [2, 2] and sum(r['netz']) < 1e-6, '... die Mindestladung kommt ganz aus dem Speicher: Netz %s' % rd(r['netz']))
    r = loese(H([10, 30, 40, 50, 20, 5], 0.0, sp=[], autos=[I_()]), luecke_ct=0.0); R_ = r['rechner']; R_.fest(r['x']); R_.frei_voll('1', 2.0); j_ = R_.g['autos'][0]['p'][0]; w_ = []
    for x_ in (2.0, 10.0): R_.grenze(j_, x_, x_); w_.append(R_.rechne()['ct'])
    ck(abs(w_[1] - 100.0) < 1e-6 and abs(w_[0] - (20 + 240)) < 1e-6, '... was jetzt voll laden wert ist, mit freiem Ende: %s' % w_)
    h_ = lambda o: loese(H([40, 40], 0.0, sp=[A(jetzt_kwh=9.0)], autos=[C(fahrt_kwh=0.0, erlaubt=1.0, min_kwh=[0, 13.2], ohne_akku=o)])); r = h_(False); q = h_(True)
    ck(sum(r['netz']) < 1e-6 and abs(sum(q['netz']) - 4.0) < 1e-6 and sum(q['stromspeicher']['a']['entladen']) < 1e-6, '... aus dem Hausakku nur, wo er es darf: %s %s' % (rd(r['netz']), rd(q['netz'])))
    # ---- Waerme (GEMEINSAM_WAERME_V1)
    def W(preis, bedarf, sp=(), wp=(), pv=0.0, last=0.0, **k):
        K = len(preis); return dict(dict(dt_h=[1.0] * K, strom=dict(preis_ct=preis, pv_kwh=pv, last_kwh=last), waermespeicher=[dict(dict(name='p', jetzt_kwh=6.0, max_kwh=20.0, bedarf_kwh=bedarf, fehlt_ct=60.0), **dict(sp))],
                                erzeuger=[dict(dict(name='wp', ziele={'p': dict(dict(el_kwh=2.0, th_kwh=6.0), **dict(wp).pop('ziel', {}))}), **{a_: b_ for a_, b_ in dict(wp).items() if a_ != 'ziel'})]), **k)
    an = lambda r: r['erzeuger']['wp']['an']; stand = lambda r, z='p': rd(r['waermespeicher'][z]['stand'])
    pr = [30.0, 10.0, 30.0, 30.0]
    r = loese(W(pr, 2.0, sp=dict(weich_kwh=4.0, weich_ct=0.0, weich_hoechstens=0.0))); ck(an(r) in ([1, 0, 0, 1], [1, 0, 1, 0]) or min(stand(r)) >= 4 - 1e-6, 'nie kaelter: keine Stunde unter der Untergrenze, auch wenn es sonst billiger waere: %s' % stand(r))
    r = loese(W([40.0, 40.0, 40.0, 10.0], 2.0, sp=dict(weich_kwh=4.0, weich_ct=0.0, weich_hoechstens=6.0))); ck(an(r) == [0, 0, 0, 1] and stand(r)[:3] == [4, 2, 0], 'so kalt wie heute darf es sein (2 + 4 kWh mal Stunde), dann wartet sie auf den billigen Strom: %s' % stand(r))
    r = loese(W([40.0, 40.0, 40.0, 10.0], 2.0, sp=dict(weich_kwh=4.0, weich_ct=0.0, weich_hoechstens=5.0, fehlt_hoechstens=0.0))); ck(sum(an(r)[:3]) >= 1, '... eine kWh-Stunde weniger erlaubt: sie laeuft frueher: %s' % an(r))
    r = loese(W([10.0, 10.0, 60.0, 60.0], [1.0, 1.0, 6.0, 6.0], sp=dict(jetzt_kwh=7.0), wp=dict(ziel=dict(bis_kwh=8.0)))); ck(all(not a_ or s_ <= 8 + 1e-6 for a_, s_ in zip(an(r), stand(r))), 'laedt nie ueber das Ladeziel: %s %s' % (an(r), stand(r)))
    r = loese(W([10.0] * 4, 2.0, wp=dict(ziel=dict(bis_kwh=10.0, platz_kwh=9.0), start_ct=1.0))); ck(an(r)[0] == 0 and an(r)[1] == 0, 'startet nicht, solange zu wenig Platz ist: %s' % an(r))
    r = loese(W([30.0] * 3, 2.0, sp=dict(jetzt_kwh=0.0), wp=dict(ziel=dict(el_je_kwh=0.1, th_je_kwh=0.2)))); q = r['erzeuger']['wp']['ziele']['p']; ck(an(r)[0] == 1 and abs(q['th'][0] - 6.0) < 1e-6 and (not an(r)[1] or abs(q['th'][1] - (6 - 0.2 * stand(r)[0])) < 1e-3), 'waermerer Speicher, weniger Waerme je Lauf: %s' % rd(q['th']))
    w = W([30.0] * 3, [0.0, 0.0, 3.0], sp=dict(jetzt_kwh=0.0), wp=dict(daneben=['b'])); w['waermespeicher'].append(dict(name='b', jetzt_kwh=0.0, max_kwh=3.0, bedarf_kwh=[0.0, 0.0, 3.0], fehlt_ct=60.0)); r = loese(w)
    ck(sum(an(r)) == 1 and sum(r['waermespeicher']['p']['fehlt'] + r['waermespeicher']['b']['fehlt']) < 1e-6, 'ein Lauf fuellt Puffer und Boiler nebeneinander: %s' % an(r))
    w = W([30.0] * 4, 0.5, sp=dict(jetzt_kwh=0.5), wp=dict(erlaubt=False)); w['feuer'] = [dict(name='holz', ziel='p', ladung_kwh=4.0, dauer_h=2.0, preis_ct=5.0, gang_ct=[0.0, 0.0, 0.0, 9.0], dazu_kwh=1.0, hoechstens=1)]; r = loese(w)
    ck(len(r['feuer']['holz']) == 1 and r['feuer']['holz'][0] <= 1 and sum(r['waermespeicher']['p']['fehlt']) < 1e-6 and stand(r)[1] >= 2.5 - 1e-6, 'Feuer, bevor es fehlt, und es heizt das Haus mit: %s %s' % (r['feuer'], stand(r)))
    w['feuer'][0]['muss'] = [3]; r = loese(w); ck(r['feuer']['holz'] == [3], 'ein angesagtes Feuer bleibt')
    w = W([30.0] * 3, 0.0, sp=dict(jetzt_kwh=5.0, ende_ct=9.0), pv=2.0, wp=dict(erlaubt=False)); w['heizstab'] = [dict(name='hs', ziel='p', max_kw=2.0, bis_kwh=8.0)]; r = loese(w); ck(rd(r['heizstab']['hs']) != [2, 2, 2] and max(stand(r)) <= 8 + 1e-6, 'der Heizstab hoert an seiner Grenze auf: %s' % stand(r))
    w = W([30.0] * 4, 1.5, wp=dict(netz='nie', akku_frei_kwh=2.0, akku_je_kwh=2.0), sp=dict(jetzt_kwh=0.0)); w['stromspeicher'] = [dict(name='a', jetzt_kwh=9.0, min_kwh=0.0, max_kwh=9.0, laden_kw=5.0, entladen_kw=5.0)]; r = loese(w)
    ck(sum(an(r)) == 1, 'der Haushalt zuerst: aus dem Akku nur, was nach ihm frei ist, ein Lauf statt zwei: %s' % an(r)); w['erzeuger'][0]['akku_voll'] = [0, 2]; r = loese(w); ck(sum(an(r)) == 2 and sum(an(r)[:2]) == 1, '... nach dem naechsten vollen Akku wieder: %s' % an(r))
    r = loese(W([30.0, 30.0, 30.0], 0.0, sp=dict(jetzt_kwh=0.0, ende_ct=8.0), pv=0.8, wp=dict(stufenlos=0.3, start_ct=1.0, ziel=dict(el_je_kwh=0.02, th_je_kwh=0.05)))); ck(an(r) == [1, 1, 1] and sum(r['netz']) < 1e-6, 'stufenlos: laeuft mit der Sonne mit, auch wenn die Leistung am Speicher haengt: %s %s' % (an(r), rd(r['netz'])))
    r = loese(W([90.0] * 3, 0.0, wp=dict(muss=[True, True, False], start_ct=1.0))); ck(an(r) == [1, 1, 0], 'ein Lauf, den niemand abbricht: %s' % an(r))
    r = loese(W([90.0] * 4, [1.0, 1.0, 1.0, 1.0], sp=dict(jetzt_kwh=5.0, weich_kwh=8.0, weich_ct=80.0, fehlt_bis_kwh=2.0), wp=dict(erlaubt=False))); ck(stand(r) == [4, 3, 2, 1] or stand(r) == [4, 3, 2, 2], 'was fehlt, macht den Speicher nicht voller: %s' % stand(r))
    r = loese(W([30.0, 10.0, 10.0, 30.0], 0.0, sp=dict(jetzt_kwh=0.0, ende_ct=8.0), wp=dict(netz_nie=[False, True, False, False]))); ck(an(r)[1] == 0 and an(r)[2] == 1, 'kein Netz in den gesperrten Stunden: %s' % an(r))
    r = loese(W([90.0, 10.0, 90.0], 0.0, sp=dict(jetzt_kwh=0.0, max_kwh=5.0, ende_ct=20.0), wp=dict(min_lauf_h=2.0, kurz_ct=3.0, start_ct=1.0))); ck(an(r) == [0, 1, 0], 'voll vor dem Mindestlauf: der Lauf darf enden, wo es einen Preis hat: %s' % an(r))
    zf = random.Random(9); schlecht = []; geholt = [0.0, 0.0]   # vom bekannten Plan aus: nie teurer als er, und nie besser als die ganze Aufgabe
    for v in range(12):
        K = 16; w = W([zf.uniform(5, 45) for _ in range(K)], [zf.uniform(0.5, 2.5) for _ in range(K)], sp=dict(weich_kwh=3.0, weich_ct=2.0), wp=dict(start_ct=8.0, min_lauf_h=2.0, min_pause_h=1.0, ziel=dict(bis_kwh=17.0))); plan = {'an': {'wp': [1 if k % 6 < 2 else 0 for k in range(K)]}}
        g_ = loese(w); r = loese(w, plan=plan, fenster=dict(breite_h=6.0, vor_h=3.0, je_s=1.0)); f_ = loese(w, plan=plan, fenster=dict(ende_s=0.0))
        geholt[0] += f_['ct'] - r['ct']; geholt[1] += f_['ct'] - g_['ct']
        if not (g_['status'] == r['status'] == f_['status'] == 'OK' and an(f_) == plan['an']['wp'] and g_['ct'] - 0.6 <= r['ct'] <= f_['ct'] + 1e-6 and abs(r['start_ct'] - f_['ct']) < 1e-4): schlecht.append((v, g_.get('ct'), r.get('ct'), f_.get('ct')))
    ck(not schlecht, '12 Zufallsaufgaben vom bekannten Plan aus: nie teurer als er, nie besser als das Optimum: %s' % schlecht[:3])
    ck(geholt[0] > 0.8 * geholt[1] > 1.0, '... und Stueck fuer Stueck holt er das meiste von dem, was die ganze Aufgabe holt: %.1f von %.1f ct' % tuple(geholt))
    x_ = Rechner(w, 5.0); vor_ = (list(x_.m.lo), list(x_.m.hi), list(x_.h.getLp().integrality_)); x_.fenster(plan, je_s=1.0); lp_ = x_.h.getLp()
    ck((x_.m.lo, x_.m.hi, list(lp_.integrality_)) == vor_ and list(lp_.col_lower_) == vor_[0] and list(lp_.col_upper_) == vor_[1], 'nach der Suche in Stuecken ist jede Entscheidung wieder frei wie vorher')
    a_ = Rechner(w, 60.0); b_ = Rechner(w, 60.0); y_, z_ = (q.fenster(plan, je_s=60.0, arbeit=3, stuecke=2) for q in (a_, b_)); e_ = Rechner(w, 60.0).fenster(plan, je_s=60.0, arbeit=3, stuecke=0)
    ck(y_['x'] == z_['x'] and y_['stuecke'] == 2 and not y_['uhr'] and e_['ct'] == e_['start_ct'] and e_['stuecke'] == 0, 'nach Arbeit begrenzt: zweimal dieselbe Loesung, und nach zwei Stuecken ist Schluss: %s' % [y_['ct'], z_['ct'], y_['stuecke'], y_['uhr']])
    ck(Rechner(w, 60.0).fenster(plan, je_s=60.0, ende_s=0.0, arbeit=3, stuecke=2)['uhr'], 'greift die Notbremse, steht es in der Loesung')
    ck(a_.rechne()['fertig'] == 'Optimal', '... und danach rechnet er wieder ohne Grenze')
    K = 48; w = W([zf.uniform(5, 45) for _ in range(K)], [zf.uniform(0.5, 2.5) for _ in range(K)], sp=dict(weich_kwh=3.0, weich_ct=2.0), wp=dict(start_ct=8.0, min_lauf_h=2.0, ziel=dict(bis_kwh=17.0))); b_ = Rechner(w, 60.0, luecke_ct=5.0); y_ = b_.rechne(); u_ = b_.h.getRunTime()
    b_.zeit_s = u_ * 0.9; b_.fest(y_['x']); z_ = b_.rechne(); ck(z_['status'] == 'OK' and z_['ct'] <= y_['ct'] + 0.01, 'hat die Suche ihre Zeit verbraucht (%.2f s), geht das Nachrechnen trotzdem (%.3f s): %s' % (u_, z_['zeit_s'], z_['status']))
    print('%s SELBSTTEST: %d ok, %d FEHL' % (FASSUNG, n[0], n[1])); return 1 if n[1] else 0


if __name__ == '__main__':
    if '--selbsttest' in sys.argv: sys.exit(selbsttest())
    print(__doc__); sys.exit(2)
