# vt_02_wasserfall -- Teil des Verteilers v64 (TEILER_V1, UMBAU_PLAN S5). Laeuft im Namensraum von ~/verteiler.py (exec in dessen globals),
# in der Reihenfolge der Liste _VT_TEILE dort. Nicht einzeln importieren; Schalter stehen in ~/verteiler.py.

# ---------------- PLAN_SCHNELL_V1 (19.10.2026): Vorbereitung einmal je Lauf ----------------
# Gemessen 19.10. (cProfile, Attrappe Sonne 13 Uhr): ~55 % jedes Versuchs gingen in die Vorbereitung (Stunden -> Viertel, Raster,
# Epochen), die fuer alle Versuche eines optimiere()-Laufs gleich ist -- nur der WP-Wunsch aendert sich. _VB ist nur waehrend
# optimiere() ein dict (sonst None): dieselben Eingaben -> dieselbe Liste (als Kopie), sonst rechnet alles wie vorher.
OPT_KERNE = 0          # 0 = automatisch (Kerne der Maschine, hoechstens 4); 1 = ohne Parallel
_VB = None

def _vb_hol(key, rechne):
    """PLAN_SCHNELL_V1: Ergebnis aus dem Vorbereitungsspeicher oder rechnen und merken (nur bei aktivem _VB)."""
    if _VB is None:
        return rechne()
    if key not in _VB:
        _VB[key] = rechne()
    return _VB[key]

def vorbereitet(f):
    """f() mit dem Vorbereitungsspeicher: mehrere Plaene nacheinander mit denselben Reihen (Ladeziel) rechnen Raster und Viertel nur einmal."""
    global _VB
    if _VB is not None: return f()
    _VB = {}
    try: return f()
    finally: _VB = None

def _q_epochen(q):
    """PLAN_SCHNELL_V1: int(t.timestamp()) je Viertel (wie bisher je Stelle gerechnet)."""
    return list(_vb_hol(('e', q[0], len(q)), lambda: tuple(int(t.timestamp()) for t in q)))

# ---------------- Zeitraster ----------------
def raster(t0):
    if _VB is not None:   # PLAN_SCHNELL_V1
        return list(_vb_hol(('r', t0), lambda: tuple(_raster(t0))))
    return _raster(t0)

def _raster(t0):
    """V34 RASTER_UTC_V1 (Div. 286): N Viertel ab t0 in echten 900 s, jedes mit fester Verschiebung (Vergleich und Differenz = echte Zeit)."""
    u0 = t0.astimezone(dt.timezone.utc); aus = []
    for i in range(N):
        t = (u0 + dt.timedelta(minutes=15 * i)).astimezone(TZ)
        aus.append(t.replace(tzinfo=dt.timezone(t.utcoffset())))
    return aus

def stunde_zu_viertel(zeiten_h, werte_h, q, name, teilen=1.0):
    if _VB is not None:   # PLAN_SCHNELL_V1: dieselben Stundenwerte auf dasselbe Raster -> dieselben Viertel (Fehler werden nie gemerkt)
        out, fehl = _vb_hol(('s', tuple(zeiten_h), tuple(werte_h), q[0], len(q), name, teilen),
                            lambda: (lambda o: (tuple(o[0]), o[1]))(_stunde_zu_viertel(zeiten_h, werte_h, q, name, teilen)))
        return list(out), fehl
    return _stunde_zu_viertel(zeiten_h, werte_h, q, name, teilen)

def _stunde_zu_viertel(zeiten_h, werte_h, q, name, teilen=1.0):
    """Ordnet jedem Viertel den Stundenwert seiner Stunde zu (Stundenmenge / 4 wenn teilen=4). LUECKE_NACHBARN_V1: fehlt mittendrin eine Stunde, liegt sie auf der geraden Linie
    zwischen ihren Nachbarn, davor gilt die erste, dahinter wie bisher die letzte (vorher trug sie den letzten Wert des Horizonts: mittags die Sonne von Mitternacht). Gezaehlt wird sie weiter als fehlend."""
    idx = {int(z.timestamp()) // 3600: w for z, w in zip(zeiten_h, werte_h)}   # V34: Stunde ueber die Epoche (Div. 286)
    S = sorted(h for h, w in idx.items() if w is not None); fuell = {}
    for a, b in zip(S, S[1:]):
        for h in range(a + 1, b): fuell[h] = idx[a] + (idx[b] - idx[a]) * (h - a) / float(b - a)
    out = []
    for t in q:
        h = int(t.timestamp()) // 3600
        if h not in idx:
            # hinter dem Horizont: letzten Wert halten, aber merken
            out.append(None)
        else:
            out.append(idx[h] / teilen)
    fehl = sum(1 for v in out if v is None)
    if fehl > N // 4:
        raise RuntimeError('%s: %d von %d Vierteln ohne Stundenwert' % (name, fehl, N))
    letzte = next((v for v in reversed(out) if v is not None), None)
    if letzte is None: raise RuntimeError('%s: leer' % name)
    return [(fuell[h] / teilen if h in fuell else idx[S[0]] / teilen if h < S[0] else letzte) if v is None else v for v, h in zip(out, [int(t.timestamp()) // 3600 for t in q])], fehl


def _weit_max(E):
    """WEIT_GROSS_V1 -> (kWh Sonne je Tag, kW Haushalt), ab denen Tage und Profil hinter dem Plan-Ende als unlesbar gelten (Watt statt kW). 400 kWh und 8 kW reichen dem Einfamilienhaus; ein groesseres
    hat das Zehnfache seiner eigenen Prognose im Plan als Grenze, sonst fiele dort die Vorschau weg. Rein, wirft nie."""
    try:
        pv, la = sum(float(x) for x in E.get('plan_pv_w') or ()) / 100.0, max([float(x) for x in E.get('plan_last_w') or ()] or [0.0]) / 100.0
        if math.isfinite(pv) and math.isfinite(la): return max(400.0, pv), max(8.0, la)
    except Exception: pass
    return 400.0, 8.0

PREIS_KEYS = ('ct', 'preis', 'preis_ct', 'total', 'wert', 'value', 'p')
_PREIS_CT_KEYS = ('ct', 'preis_ct')   # PREIS_CT_V1 (V152): diese Schluessel tragen ct/kWh
_PREIS_CT = True   # PREIS_CT_V1 (V152). Rueckweg: sed -i 's/^_PREIS_CT = True/_PREIS_CT = False/' verteiler_teile/v152/vt_02_wasserfall.py (dann wie V151: unter 3 mal 100)
ZEIT_KEYS = ('t', 'zeit', 'start', 'startsAt', 'starts_at', 'ts', 'von')

def preis_wert(v):
    """Ein Viertel-Eintrag kann Zahl, Text, dict oder Liste sein (gemessen 22.09.: dict). Liefert ct/kWh oder wirft mit Form."""
    if isinstance(v, bool): raise RuntimeError('Tibber Viertel: bool')
    if isinstance(v, (int, float)): x = float(v)
    elif isinstance(v, str): x = float(v)
    elif isinstance(v, dict):
        x = None
        for k in PREIS_KEYS:
            if k in v and isinstance(v[k], (int, float)) and not isinstance(v[k], bool):
                x = float(v[k])
                if _PREIS_CT and k in _PREIS_CT_KEYS: return x   # PREIS_CT_V1 (V152): der Schluessel sagt ct -- nie mal 100 (auch 1,5 ct oder -2 ct)
                break
        if x is None:
            nums = [float(w) for w in v.values() if isinstance(w, (int, float)) and not isinstance(w, bool)]
            if len(nums) != 1: raise RuntimeError('Tibber Viertel-Eintrag unklar, Schluessel %s' % sorted(v.keys()))
            x = nums[0]
    elif isinstance(v, (list, tuple)):
        nums = [float(w) for w in v if isinstance(w, (int, float)) and not isinstance(w, bool)]
        if len(nums) != 1: raise RuntimeError('Tibber Viertel-Eintrag als Liste unklar: %r' % (v,))
        x = nums[0]
    else: raise RuntimeError('Tibber Viertel-Eintrag von Typ %s' % type(v).__name__)
    if -3.0 < x < 3.0: x *= 100.0       # EUR/kWh -> ct/kWh (DIV292_V1, 07.10.2026: auch negative Preise; 0 bleibt 0)
    return x

def preis_zeit(v):
    if isinstance(v, dict):
        for k in ZEIT_KEYS:
            if k in v and isinstance(v[k], str):
                try: return floor_q(parse_iso(v[k]))
                except Exception: return None
    return None

def viertel_des_tags(tag):
    """DST_PREIS_V1: die Viertel eines Kalendertags in echter Zeit ab lokaler Mitternacht -- 92, 96 oder 100 Stueck."""
    m0 = dt.datetime(tag.year, tag.month, tag.day, tzinfo=TZ).astimezone(dt.timezone.utc)
    t1 = tag + dt.timedelta(days=1)
    m1 = dt.datetime(t1.year, t1.month, t1.day, tzinfo=TZ).astimezone(dt.timezone.utc)
    aus = []
    for i in range(int((m1 - m0).total_seconds()) // 900):
        t = (m0 + dt.timedelta(minutes=15 * i)).astimezone(TZ)
        aus.append(t.replace(tzinfo=dt.timezone(t.utcoffset())))
    return aus

_TIB = {}

def tibber_viertel(q, heute, morgen, status, abruf=None, info=None, prognose=None, zonen=None):
    """MERKEN_V1: dieselben Eingaben (repr aller Argumente) -> dasselbe Ergebnis aus dem Speicher (Kopien der Listen, hinweis wie gerechnet)."""
    if _VB is not None:   # PLAN_SCHNELL_V1: die Kennung je Lauf einmal bilden (dieselben Listen-Objekte, dasselbe Raster)
        schl = _vb_hol(('tr', q[0], len(q), id(heute), id(morgen), status, repr(abruf), id(prognose), repr(zonen)), lambda: repr((q, heute, morgen, status, abruf, prognose, zonen)))
    else:
        schl = repr((q, heute, morgen, status, abruf, prognose, zonen))
    if schl not in _TIB:
        if len(_TIB) > 20:
            _TIB.clear()
        _i = {}
        r = _tibber_viertel(q, heute, morgen, status, abruf, _i, prognose, zonen)   # wirft er, wird nichts gemerkt
        _TIB[schl] = (r, _i.get('hinweis'))
    (pr, qu), hw = _TIB[schl]
    if info is not None and hw is not None: info['hinweis'] = hw
    return list(pr), list(qu)

def _tibber_viertel(q, heute, morgen, status, abruf=None, info=None, prognose=None, zonen=None):
    """ct/kWh je Viertel. DST_PREIS_V1 (Review 05.10., M-01/R-13): der Tag von heute_viertel ist der Tag des Abrufs
    (viertel_abruf des Pollers), nicht der Tag von q[0] -- um 00:06 ist das noch gestern. Jede Liste traegt die Viertel
    ihres Kalendertags (92/96/100) in echter Zeit ab lokaler Mitternacht; ein 'HH:MM' im Eintrag muss dazu passen, sonst
    faellt die Liste weg. Ein Eintrag mit voller Zeit (ISO) zaehlt nach seiner Zeit. Hinter dem letzten bekannten Viertel:
    PREIS_PROGNOSE_V1 (V159) die Vorhersage prognose {Viertel (unix): ct} (markiert 'prognose'), ohne sie derselbe Tageszeitpunkt des juengsten
    bekannten Tags (markiert 'wiederholt'). info (dict) bekommt 'hinweis'. zonen (ZONEN_V1, V163): die Fenster 'Preis nach Uhrzeit' in den Listen -- sie haengen
    an Wochentag und Quartal, die Wiederholung tauscht deshalb das alte Fenster gegen das des Viertels."""
    q0d = q[0].date(); hinw = []
    tag_h = None
    if abruf:
        try: tag_h = parse_iso(abruf).date()
        except Exception: tag_h = None
    if tag_h is None:
        tag_h = q0d; hinw.append('Tag aus der Uhr')
    elif tag_h != q0d:
        if not str(status).startswith('GESCHAETZT'): hinw.append('Abruf vom %s' % tag_h.strftime('%d.%m.'))
    nach_zeit = {}
    for tagname, arr, tag in (('heute', heute, tag_h), ('morgen', morgen, tag_h + dt.timedelta(days=1))):
        if not isinstance(arr, list) or not arr: continue
        zeiten = viertel_des_tags(tag)
        voll = [preis_zeit(v) if v is not None else None for v in arr]
        if any(v is not None and z is None for v, z in zip(arr, voll)) and len(arr) != len(zeiten):
            hinw.append('%s %d statt %d verworfen' % (tagname, len(arr), len(zeiten))); continue
        neu = {}; bruch = None
        for k, v in enumerate(arr):
            if v is None: continue
            tz_ = voll[k]
            if tz_ is None:
                tz_ = zeiten[k]
                hm = v.get('t') if isinstance(v, dict) else None
                if isinstance(hm, str) and hm != tz_.strftime('%H:%M'):
                    bruch = '%s Viertel %d: %s statt %s' % (tagname, k, hm, tz_.strftime('%H:%M')); break
            neu[tz_] = preis_wert(v)
        if bruch: hinw.append(bruch + ' verworfen'); continue
        nach_zeit.update(neu)
    preise = []; quelle = []
    for t in q:
        v = nach_zeit.get(t)
        if v is not None:
            tag = 'heute' if t.date() == q0d else ('morgen' if t.date() == q0d + dt.timedelta(days=1) else 'spaeter')
        elif prognose and nach_zeit and int(t.timestamp()) in prognose:   # PREIS_PROGNOSE_V1 (V159): echte Preise gehen immer vor
            v = prognose[int(t.timestamp())]; tag = 'prognose'
        else:
            # Wiederholung: derselbe Tageszeitpunkt aus dem juengsten bekannten Tag
            # (28.03.: der Folgetag hat 02:xx, der bekannte nicht -> die naechste Tageszeit, bei Gleichstand der juengste Tag)
            mt = t.hour * 60 + t.minute
            alt = sorted(nach_zeit.items(), key=lambda zw: (abs(zw[0].hour * 60 + zw[0].minute - mt), -zw[0].timestamp()))
            v = alt[0][1] if alt else None
            if v is not None and zonen: v = float(v) + preis_fenster(zonen, t) - preis_fenster(zonen, alt[0][0])   # ZONEN_V1
            tag = 'wiederholt'
        if v is None: raise RuntimeError('Tibber Viertel fehlt fuer %s (status %s%s)' % (iso(t), status, (' . ' + ' . '.join(hinw)) if hinw else ''))
        preise.append(float(v)); quelle.append(tag)
    if info is not None: info['hinweis'] = ' . '.join(hinw)
    return preise, quelle

# ---------------- Modelle ----------------
def wp_pel_kw(t_isg):
    return (P['wp_pel_a_w'] + P['wp_pel_b_w_k'] * t_isg) / 1000.0

def wp_cop(t_isg, guetegrad, t_quelle=None):
    """QUELLE_V1 (V148): t_quelle = die Quellentemperatur dieses Viertels (wp_quelle_reihe); None = fest P['wp_sole_c'] wie V147."""
    t_vor = t_isg + P['wp_vorlauf_ueber_isg_k']
    c = guetegrad * (t_vor + 273.15) / max(1.0, t_vor - (P['wp_sole_c'] if t_quelle is None else t_quelle))
    return max(P['wp_cop_min'], min(P['wp_cop_max'], c))


# ---------------- QUELLE_V1 (V148, 19./20.12.2026): die Quellentemperatur im COP je Standort ----------------
# Ziel wp_quelle (Katalog ziele): sole | luft | ansaugluft; Rolle wp.quelle_c (optional, gelesen in vt_01 wp_quelle_lesen -> E['wp_quelle']).
# luft: je Viertel die Aussentemperatur des Waermeplans (E['wf_t_aussen'], je Stunde), sonst die Rolle, sonst fest. sole/ansaugluft: die Rolle
# (ein Wert fuer den Horizont: beide aendern sich traege), sonst fest. Fest = P['wp_sole_c'] (V147). Widerlegt, wenn der gelernte Guetegrad
# an einem Luft-Standort mit Quelle stark mit der Aussentemperatur wandert (dann fehlt ein Glied, etwa Abtauen).
_QUELLE = True   # Rueckweg: _QUELLE = False -- immer fest P['wp_sole_c'] wie V147
# Zweitpruefung V148: Luft gilt erst, wenn der Lerner dieselbe Quelle nimmt, sonst zaehlte die Kaelte doppelt. Das tut er seit MODELL_V41 (QUELLE_LERNER_V1, 20.12.2026);
# seit V157 rechnet der Plan damit: eine Luft-Waermepumpe galt bei Frost als rund 45 % zu stark, der Plan begann zu spaet, und das Duschwasser wurde ueber Nacht kalt.
_QUELLE_LUFT = True
_TQ_MERK = {}


def wp_quelle_reihe(E, q):
    """QUELLE_V1: -> (Liste je Viertel oder None, Text). None = fest P['wp_sole_c'] (wie V147)."""
    W = E.get('wp_quelle') if _QUELLE else None
    if not isinstance(W, dict):
        return None, 'fest %.1f C' % P['wp_sole_c']
    art, live = W.get('art'), W.get('live_c')
    if art == 'luft' and not _QUELLE_LUFT:
        return None, 'fest %.1f C (Aussenluft wartet auf den Lerner: der Guetegrad ist mit fester Quelle gelernt)' % P['wp_sole_c']
    if art == 'luft':
        ta, zt = E.get('wf_t_aussen'), E.get('wf_zeiten')
        if isinstance(ta, list) and len(ta) == 48 and isinstance(zt, list) and len(zt) == 48 and all(isinstance(x, (int, float)) and not isinstance(x, bool) and -40.0 <= x <= 45.0 for x in ta):
            r, _f = stunde_zu_viertel(zt, ta, q, 't_aussen', teilen=1.0)
            if len(r) == len(q) and all(isinstance(x, (int, float)) for x in r):
                return [float(x) for x in r], 'Aussenluft je Stunde (Waermeplan)'
    if isinstance(live, (int, float)) and not isinstance(live, bool):
        return [float(live)] * len(q), '%s %.1f C (Fuehler)' % ({'luft': 'Aussenluft', 'ansaugluft': 'Ansaugluft'}.get(art, 'Sole'), live)
    return None, 'fest %.1f C%s' % (P['wp_sole_c'], (' (%s ohne Fuehler)' % art) if art in ('luft', 'ansaugluft') else '')


def _tq_jetzt(E, jetzt):
    """QUELLE_V1: die Quellentemperatur jetzt (Raum fortschreiben) oder None."""
    try:
        r = wp_quelle_reihe(E, [jetzt])[0]
        return r[0] if r else None
    except Exception:
        return None


def _tq(E, q, i):
    """QUELLE_V1: die Quellentemperatur des Viertels i (einmal je (E, q) gerechnet) oder None."""
    m = _TQ_MERK.get('e')
    if m is None or m[0] is not E or m[1] is not q:
        m = _TQ_MERK['e'] = (E, q, wp_quelle_reihe(E, q)[0])
    r = m[2]
    return r[i] if r is not None and 0 <= i < len(r) else None

def _tq_liste(E, q):
    """KERN_SCHNELL_V1: _tq fuer alle Viertel des Plans; wo es keine gibt, die feste Quelle (wie wp_cop)"""
    return [P['wp_sole_c'] if t is None else t for t in (_tq(E, q, k) for k in range(N))]

LPL_ENDE_KW = 1.0             # so wenig nimmt ein Auto nach evccs Rechnung kurz vor 100 % (core/soc/estimator.go, minChargePower)


def _lpl_ende(kw, std, kwh):
    """LADEPLAN_VOLL_V1 (30.12.2026): evcc laedt mit voller Leistung und haelt nur am Ende Zeit frei, weil ein fast volles Auto weniger nimmt (und als Reserve). Bis dahin stand die Menge gleichmaessig ueber
    alle Viertel verteilt da, also mit einer Leistung, die es nie gibt (9 statt 11 kW). -> (so viele Stunden am Ende laedt es langsamer, mit so viel kW im Mittel). Rein."""
    fehlt = kw * std - kwh
    if fehlt <= 1e-3 or std <= 0: return 0.0, kw
    mitte = (kw + LPL_ENDE_KW) / 2.0; h = fehlt / (kw - mitte) if kw > mitte else std + 1.0
    return (h, mitte) if h <= std else (std, max(0.0, kwh) / std)   # so viel Reserve laesst sich nur gleichmaessig verteilen


def _ladeplan_viertel(L, q, preis):
    """LADEPLAN_VIERTEL_V1: evccs Ladeplan (lpl_lesen, vt_03) -> [kWh je Viertel]: seine eigenen Viertel, dazu die billigsten nach unserer Vorhersage fuer das, was evcc erst mit den
    naechsten Preisen verteilt. Reicht das Ziel ueber den Plan hinaus, entscheidet evcc spaeter. Rein."""
    d = dt.timedelta(minutes=15); voll = L['kw'] * DT_H; o = [0.0] * N; std = sum((b - a).total_seconds() for a, b in L['viertel']) / 3600.0; vor = 0.0
    q = [t.astimezone(dt.timezone.utc) for t in q]   # in Ortszeit liegt t + 15 Minuten in der Nacht der Zeitumstellung eine Stunde daneben
    langsam, kw_ende = _lpl_ende(L['kw'], std, L['kwh'] - L['offen_kwh'])   # LADEPLAN_VOLL_V1
    for a, b in L['viertel']:
        for i, t in enumerate(q[:N]):
            x, y = max(a, t), min(b, t + d)
            if y <= x: continue
            h = (y - x).total_seconds() / 3600.0; h0 = vor + (x - a).total_seconds() / 3600.0; schnell = min(h, max(0.0, std - langsam - h0))
            o[i] = min(voll, o[i] + schnell * L['kw'] + (h - schnell) * kw_ende)
        vor += (b - a).total_seconds() / 3600.0
    off = L['offen_kwh']
    if off > 0 and L['bis'] <= q[0] + N * d:
        ab = L['offen_ab'] or max(q[0], L['bis'] - dt.timedelta(hours=off / L['kw']))
        for i in sorted((i for i in range(1, len(o)) if q[i] < L['offen_bis']), key=lambda i: (preis[i], -i)):
            x = min(off, voll - o[i], voll * max(0.0, (min(L['offen_bis'], q[i] + d) - max(ab, q[i])).total_seconds()) / 900.0); o[i] += max(0.0, x); off -= max(0.0, x)
            if off <= 1e-6: break
    return o


# ---------------- V29 AUTO_LADUNG_V1: die Autolast je Viertel ----------------
def auto_profil(A, q, pv_kwh, last_kwh, preis, soc0, eta, floor_haus, deckel_kwh, auto0, kap):
    """V29: -> (fest, weich, info). fest = Last, die evcc unabhaengig vom Ueberschuss zieht (Schnell, Plan-Viertel, Preisgrenze,
    Mindestleistung bei 'Immer laden'; Viertel 0 = die gemessene Ladeleistung wie V15); weich = PV-Ueberschuss, dem evcc im Modus
    Smart folgt (ab der Mindestleistung; unter prioritySoc laedt zuerst der Hausakku). Der Akku laeuft grob mit (ohne WP -- die
    steht hinter dem Auto). EVCC_GRENZEN_V1: wie evcc -- die Reserve des Menschen (res_kw) bleibt dem Auto vorenthalten; ueber bufferStartSoc beginnt und
    ueber bufferSoc bleibt es mit der Mindestleistung, solange der Hausakku sie traegt (nur mit am_akku); unter dem Mindeststand laedt es sofort voll.
    AUTO_VORSCHAU_V1: 'vorschau' (vt_15) sagt, wann das Auto da ist, was es faehrt, was die gemeinsame Rechnung es laden laesst und welche Preisgrenze nach unserer gilt.
    Ohne gueltige Ladung (Status nicht OK, nicht angesteckt, Rest 0) wie V28: fest = [auto0, 0, ...]."""
    fest = [0.0] * N; weich = [0.0] * N
    fest[0] = auto0
    info = {'rest_kwh': 0.0, 'fest_kwh': round(auto0, 3), 'weich_kwh': 0.0, 'offen_kwh': 0.0, 'erstes': None, 'fertig': None}
    A = A or {}
    V = A.get('vorschau') or {}; A = dict(A, **V['erwartet']) if V.get('erwartet') and not A.get('angesteckt') else A   # ERWARTET_V1 (vt_15): unterwegs, zaehlt ab der ueblichen Rueckkehr
    rest = float(A.get('rest_kwh') or 0.0)
    if not str(A.get('status', '')).startswith('OK') or not A.get('angesteckt') or rest <= 1e-6 and not V:
        return fest, weich, info
    info['rest_kwh'] = round(rest, 2)
    LP = A.get('ladeplan'); teil = min(1.0, max(0.0, ((q[0] + dt.timedelta(minutes=15)) - LP['ab']).total_seconds() / 900.0)) if LP else 1.0   # auto0 zaehlt das ganze Viertel, der Ladeplan nur ab jetzt
    rest = max(0.0, rest - auto0 * teil)
    pmax_q = A['p_max_kw'] * DT_H; pmin_q = A['p_min_kw'] * DT_H
    p_akku = P['akku_p_max_kw'] * DT_H; e_akku = P['akku_entlade_max_kw'] * DT_H
    prio = kap * float(A.get('prio_soc') or 0.0) / 100.0
    res = max(0.0, float(A.get('res_kw') or 0.0)) * DT_H
    p_an, p_halt = (kap * float(A.get(k_) or 0.0) / 100.0 if A.get('am_akku') else 0.0 for k_ in ('puffer_start', 'puffer_soc'))
    pimm_q = (A.get('p_immer_kw') or A['p_min_kw']) * DT_H   # so wenig laedt evcc, wenn es nicht aufhoeren darf
    muss = 0.0   # kWh bis zum Mindeststand
    if A.get('min_soc') and A.get('soc') and A.get('ziel') and A['soc'] < min(A['min_soc'], A['ziel']):
        muss = max(0.0, float(A['rest_kwh']) * (min(A['min_soc'], A['ziel']) - A['soc']) / (max(A['ziel'], (LP or {}).get('soc') or 0.0) - A['soc']) - auto0)
    info.update({'pmin_q': pmin_q, 'pmax_q': pmax_q, 'prio_kwh': prio, 'res_q': res}); lief = auto0 > 1e-9
    grenze = A.get('preisgrenze')
    von, bis = A.get('plan_von'), A.get('plan_bis')
    s_ = soc0; lp_q = _ladeplan_viertel(LP, q, preis) if LP else None; lp_rest = max(0.0, LP['kwh'] - auto0 * teil) if LP else 0.0   # LADEPLAN_VIERTEL_V1
    if LP and LP['laeuft'] and not (grenze is not None and preis[0] <= grenze * 100.0 + 1e-9) and pv_kwh[0] - last_kwh[0] < pmin_q:   # nur der Ladeplan laedt: ist er vorher fertig, endet die Last mit ihm
        fest[0] = min(auto0, auto0 * (1.0 - teil) + max(LP['kwh'], min(pimm_q * teil, float(A['rest_kwh'])) if A.get('immer') else 0.0)); rest = max(rest, float(A['rest_kwh']) - max(0.0, fest[0] - auto0 * (1.0 - teil)))
    if LP and lp_q[0] > auto0 * teil:   # evccs Ladeplan laeuft in diesem Viertel, gemessen ist noch nichts: evcc beginnt binnen einer Minute
        x = min(lp_q[0] - auto0 * teil, lp_rest, rest); fest[0] += x; rest -= x; lp_rest -= x; muss -= x; lief = lief or x > 1e-9
    if A.get('gleich') and fest[0] < pmax_q:   # GEMEINSAM_AUTO_V1: der Plan sagt evcc jetzt an, voll zu laden: sonst fuellen Akku und Geraete dieses Viertel noch einmal. Die Leistung steht wie eine gemessene fuer das ganze Viertel, geladen wird nur in dem, was davon bleibt (gleich = Anteil)
        da = max(0.0, fest[0] - auto0 * (1.0 - A['gleich'])); x = min(max(0.0, pmax_q * A['gleich'] - da), rest); fest[0] = max(fest[0], (da + x) / A['gleich']); rest -= x; lp_rest -= x; muss -= x; lief = lief or x > 1e-9
    grenze = V.get('grenze', grenze); fort = 0.0
    if V: info.update(weg_kwh=round(sum(V['weg'][1:N]), 2), ab=next((i for i in range(1, N) if not V['da'][i]), None))   # was die Fahrten im Horizont kosten; bis wann es noch steckt (die Texte reden nur von der Ladung bis dahin)
    for i in range(1, N):
        if V:   # AUTO_VORSCHAU_V1: unterwegs laedt es nichts, zurueck fehlt ihm, was es gefahren ist
            rest += V['weg'][i]
            if V['da'][i] and fort: rest += fort; muss = max(0.0, rest - V['ueber_min']); fort = 0.0
            if not V['da'][i]: fort += rest; rest = 0.0; muss = 0.0
        elif rest <= 1e-6:
            break
        f_ = 0.0; w_ = 0.0; f_lp = min(lp_q[i], max(0.0, lp_rest - sum(lp_q[k] for k in range(i + 1, N) if lp_q[k] > 0 and preis[k] < preis[i])), rest) if LP and lp_q[i] > 0 else 0.0   # fehlt weniger als geplant, laesst evcc das teuerste Viertel weg
        if A.get('modus') == 'now':
            f_ = min(pmax_q, rest)
        elif (LP is None and von is not None and bis is not None and von <= q[i] < bis) or (grenze is not None and preis[i] <= grenze * 100.0 + 1e-9):
            f_ = min(pmax_q, rest)
        elif muss > 1e-9:
            f_ = min(pmax_q, muss, rest)
        elif V.get('kwh') and V['kwh'][i] > max(0.0, pv_kwh[i] - last_kwh[i] - res) + 0.05:   # hier laesst die gemeinsame Rechnung mehr laden als die Sonne
            f_ = min(V['kwh'][i], pmax_q, rest)
        f_ = max(f_, 0.0 if A.get('immer') and f_lp < pimm_q else f_lp)   # weniger als die Mindestladung legt der Ladeplan nie
        av = pv_kwh[i] - last_kwh[i]
        halt = A.get('immer') or s_ >= prio and pmin_q - av <= e_akku + 1e-9 and (p_an > 0 and s_ >= p_an or lief and p_halt > 0 and s_ > p_halt)
        x = min(f_, max(0.0, av)); av -= x
        if f_ - x > 1e-9:   # der Rest der festen Last aus dem Akku (grob) -- nur fuer den Vorausblick des Profils
            s_ = max(floor_haus, s_ - min(f_ - x, e_akku))
        if av < 0:
            s_ = max(floor_haus, s_ + max(av, -e_akku))
            if f_ <= 1e-9 and halt:   # 'Immer laden': die Mindestleistung auch ohne Ueberschuss
                f_ = min(pimm_q, rest); s_ = max(floor_haus, s_ - min(f_, e_akku))
        elif f_ <= 1e-9:
            b = 0.0
            if s_ < prio:
                b = min(av, p_akku, (prio - s_) / eta); s_ += b * eta; av -= b
            if av - res >= pmin_q - 1e-9:
                w_ = min(av - res, pmax_q, rest); av -= w_
            elif halt:   # ganz als feste Last: weich legt der Wasserfall erst ab der Mindestleistung
                f_ = min(max(pimm_q, min(av - res, pmin_q)), rest); x = min(av, f_); av -= x
                s_ = max(floor_haus, s_ - min(f_ - x, e_akku))
            if av > 0 and s_ < deckel_kwh:
                s_ = min(deckel_kwh, s_ + min(av, p_akku - b) * eta)
        fest[i] = f_; weich[i] = w_; rest -= f_ + w_; lp_rest -= f_ + w_; muss -= f_ + w_; lief = f_ + w_ > 1e-9
        if f_ + w_ > 1e-9:
            info['erstes'] = info['erstes'] or iso(q[i])
            if rest <= 1e-6:
                info['fertig'] = info['fertig'] or iso(echt_plus(q[i], 15))
    info['fest_kwh'] = round(sum(fest), 3); info['weich_kwh'] = round(sum(weich), 3); info['offen_kwh'] = round(max(0.0, rest + fort), 2)
    return fest, weich, info

# ---------------- der Wasserfall ----------------
# V30 EINE_RESERVE_V1: AUTO_FREI_V1 aus entlade_regler.py (ENTLADE_REGLER_V3), byte-gleich bis auf den Namen (in plane() heisst
# eine lokale Menge auto_frei). Wer sie aendert, aendert beide -- oder den Regler zuerst abbauen (Satellit 2).
def er_auto_frei(pool_kwh, pool_jetzt, pv_w, last_w, delta, cap, eta, tol=0.1, eps=0.005):
    """Wie viel darf JETZT aus dem Akku, ohne dass das Haus deshalb SPAETER
    auch nur eine Kilowattstunde mehr aus dem Netz zieht?

      s[i]    Planverlauf ueber dem Plan-Floor, Ende der Stunde i
      delta   Vorrat zwischen Plan-Floor und harter Grenze (Geraet/Notstrom)
      fehl    wie weit der echte Akku UNTER dem Plan liegt; Start = x
        + u   Stunden, in denen der Plan am Floor klebt und das Haus weiter
              zieht -- das traegt dann der Vorrat unter dem Floor
        - c   Stunden am Deckel: was der Plan dort NICHT mehr aufnimmt, fuellt
              die Luecke wieder (mit eta gerechnet; laedt der Plan mit
              kleinerem Wirkungsgrad, ist c um (eta - eta_plan) x Ueberschuss
              zu gross -- die Probe im Patcher misst eta_plan)
      Faellt der echte Akku unter die harte Grenze, zahlt das Netz.
    Zulaessig ist x, solange netz(x) nicht ueber netz(0) steigt: was das Haus
    OHNE Auto ohnehin aus dem Netz braucht, ist nicht die Schuld des Autos.
    PREISBLIND und damit konservativ: auch eine billige Stunde wird geschuetzt.
    Liefert (x_kwh, knapp_idx, voll_idx, netz0_kwh)."""
    n = min(len(pool_kwh), len(pv_w), len(last_w))
    if n == 0:
        return 0.0, -1, -1, 0.0
    s = [float(v) for v in pool_kwh[:n]]
    u = [0.0] * n
    c = [0.0] * n
    voll = -1
    vor = float(pool_jetzt)
    for i in range(n):
        net = (float(pv_w[i]) - float(last_w[i])) / 1000.0
        if s[i] <= 0.01 and net < 0:
            u[i] = max(0.0, -net - max(0.0, vor - s[i]))
        if s[i] >= cap - tol:
            if voll < 0:
                voll = i
            if net > 0:
                c[i] = max(0.0, net * eta - max(0.0, s[i] - vor))
        vor = s[i]

    def netz(x):
        fehl, summe, verlauf = x, 0.0, []
        for i in range(n):
            fehl = max(0.0, fehl + u[i] - c[i])
            lvl = s[i] + delta - fehl
            if lvl < 0.0:
                summe += -lvl
                fehl = s[i] + delta
            verlauf.append(summe)
        return summe, verlauf

    vorrat = max(0.0, float(pool_jetzt) + delta)
    n0, h0 = netz(0.0)
    # ER_SCHNELL_V1 (16.10.2026, Div. 307): die Bisektion fragt nur 'netz(x)[0] <= n0 + eps' -- unter() beantwortet genau diese
    # Frage ohne Verlaufsliste und bricht ab, sobald sie feststeht: (a) die Summe waechst nur, liegt sie schon ueber der Grenze,
    # bleibt sie es; (b) hat der Zustand (fehl, summe) nach Viertel i exakt den Wert des Pfads x = 0, laeuft der Rest gleich und
    # endet bei n0. Dieselben Ausdruecke in derselben Reihenfolge wie netz() -> dieselben Floats, dieselbe Antwort, dasselbe x.
    grenze = n0 + eps
    sd = [s[i] + delta for i in range(n)]
    f0, z0 = [0.0] * n, [0.0] * n
    fehl, summe = 0.0, 0.0
    for i in range(n):
        fehl = max(0.0, fehl + u[i] - c[i])
        lvl = s[i] + delta - fehl
        if lvl < 0.0:
            summe += -lvl
            fehl = s[i] + delta
        f0[i] = fehl; z0[i] = summe

    zs = list(zip(u, c, sd, f0, z0))   # OPT_UNTER_V1 (V143): die Spalten je Viertel einmal gebuendelt

    def unter(x):
        # OPT_UNTER_V1 (V143, Profil Nacht 62: 30 % der Rechenzeit lagen hier): dieselben Ausdruecke in derselben Reihenfolge wie bisher, nur ohne
        # Indizieren und ohne max-Aufruf -- max(0.0, t) ist 0.0, ausser t > 0.0 (auch bei -0.0 und nan), also dieselben Floats und dasselbe x.
        fehl, summe = x, 0.0
        for ui, ci, sdi, f0i, z0i in zs:
            fehl = fehl + ui - ci
            if not fehl > 0.0:
                fehl = 0.0
            lvl = sdi - fehl
            if lvl < 0.0:
                summe += -lvl
                if summe > grenze:
                    return False
                fehl = sdi
            if fehl == f0i and summe == z0i:
                return n0 <= grenze
        return summe <= grenze

    if unter(vorrat):
        x = vorrat
    else:
        a, b = 0.0, vorrat
        for _ in range(40):
            m = (a + b) / 2.0
            if unter(m):
                a = m
            else:
                b = m
        x = a
    _, hk = netz(min(vorrat, x + 0.05))
    knapp = next((i for i in range(n) if hk[i] > h0[i] + eps), -1)
    return x, knapp, voll, n0


def auto_frei_eigen(E, out):
    """V32 OHNE_REGLER_V1: AUTO_FREI_V1 wie im Entlade-Regler -- wie viel darf JETZT fuers Auto aus dem Akku, ohne dass der Haushalt
    spaeter mehr Netz zieht; Prognose-PV (nicht das Band), der Haushalt mit Erwartung (Reihen eines Vorlaufs von plane(), ohne WP
    und Auto), Pool ueber der statischen Untergrenze, delta bis zur harten Grenze. Wirft bei unlesbaren Eingaengen.
    -> (kwh, Attribut-dict mit den Schluesseln des Reglers, die byd_manager auto_deckel() und die Kachel lesen)."""
    fs = E.get('floor_static_pct'); hart = E.get('haus_floor_pct')
    if akku_nicht_stellen(E):   # AKKU_BLIND_V1 (V164): ohne Ladestand gibt niemand dem Auto Akkustrom frei; kein Fehler
        return 0.0, {'auto_version': 'AUTO_FREI_V1 (Verteiler)', 'auto_fehler': 'OK', 'auto_frei_kwh': 0.0, 'auto_status': 'nichts frei \u2014 der Ladestand des Akkus fehlt', 'stand': iso(out['jetzt']), 'soc_byd': None}
    if fs is None or hart is None: raise ValueError('statische oder harte Grenze unlesbar')
    if hart > fs + 1e-6: raise ValueError('harte Grenze %.1f ueber der statischen %.1f' % (hart, fs))
    R = out['R']; q = out['q']; kap = kap_plan(E); eta = E['eta']
    soc = kap * E['soc_pct'] / 100.0; fl = kap * fs / 100.0; de = kap * E['deckel_pct'] / 100.0; hk = kap * hart / 100.0
    pool0 = max(0.0, min(soc, de) - fl); delta = max(0.0, max(0.0, min(soc, de) - hk) - pool0); cap_ = max(0.0, de - fl)
    p_ = P['akku_p_max_kw'] * DT_H; e_ = P['akku_entlade_max_kw'] * DT_H; x_ = pool0; pool = []; pk = []; lk = []
    for j in range(N):
        d = R['pv'][j] - R['haushalt'][j]
        x_ = max(0.0, x_ + max(d, -e_)) if d < 0 else min(cap_, x_ + min(d, p_) * eta)
        pool.append(x_); pk.append(R['pv'][j] * 1000.0); lk.append(R['haushalt'][j] * 1000.0)   # Wh je Viertel (V31)
    x, ki, vi, n0 = er_auto_frei(pool, pool0, pk, lk, delta, cap_, eta)
    um = lambda i: echt_plus(q[i], 15).strftime('%H:%M') if 0 <= i < N else None
    voll = ('wieder voll gegen %s' % um(vi)) if vi >= 0 else 'in 48 h nicht wieder voll'
    if pool0 + delta < 0.05: txt = 'jetzt nichts frei \u2014 der Akku steht an der Grenze'
    elif x >= pool0 + delta - 0.05: txt = 'alles bis %.0f %% frei \u2014 %s' % (hart, voll)
    elif x < 0.05: txt = 'jetzt nichts frei \u2014 sonst fehlt es dem Haus gegen %s' % um(ki)
    else: txt = 'mehr nicht, sonst fehlt es dem Haus gegen %s \u2014 %s' % (um(ki), voll)
    return x, {'auto_version': 'AUTO_FREI_V1 (Verteiler)', 'auto_fehler': 'OK', 'auto_frei_kwh': round(x, 2), 'auto_hart_pct': hart,
               'auto_knapp_um': um(ki), 'auto_voll_um': um(vi), 'auto_status': txt, 'stand': iso(out['jetzt']), 'soc_byd': E['soc_pct']}


def akku_reicht(E, out):
    """AKKU_REICHT_V1 -> dict fuer die Akku-Kachel. Ab jetzt bis zum ersten Viertel, in dem der Plan den Akku aus PV laedt
    (sonne_um; None = nicht im Horizont): tiefster Stand in % der Plan-Kapazitaet (min_pct, min_um) und das erste Viertel,
    in dem der Haushalt Netz braucht (netz_um, None = reicht). Wirft nie."""
    if 'hausakku' in (E.get('dinge_null') or ()):   # SPEICHER_SUMME_V1 (V111): ohne Hausspeicher keine Reichweite (die Kapazitaet ist 0)
        return {'status': 'OK: kein Hausakku (%s)' % DINGE_NULL_TEXT if not E.get('akku_blind') else 'OK: ' + AKKU_BLIND_KURZ}   # AKKU_BLIND_V1
    try:
        R = out['R']; q = out['q']; kap = kap_plan(E)
        if not kap or kap <= 0:
            return {'status': 'FEHLER: Kapazitaet %s' % kap}
        si = next((i for i in range(N) if R['akku_ein'][i] > 0.02 and R['pv'][i] > R['haushalt'][i]), None)
        ende = si if si is not None else N
        a0 = 0
        if ende == 0:
            # AKKU_REICHT_V2: laedt der Plan nur noch im laufenden Viertel (der Lauf um :51 rechnet ab :45, die Sonne geht), zaehlt die
            # Entladestrecke danach -- sonst fiel die Kachel jeden Abend auf die Momentanlast (15.10. 17:00: 'reicht bis kurz nach 0')
            e1 = next((i for i in range(N) if not (R['akku_ein'][i] > 0.02 and R['pv'][i] > R['haushalt'][i])), None)
            if e1 is None or e1 > 1:
                return {'status': 'OK', 'laedt': True, 'sonne_um': iso(q[0]), 'min_pct': round(E['soc_pct'], 1), 'min_um': iso(q[0]), 'netz_um': None}
            a0 = e1
            si = next((i for i in range(e1, N) if R['akku_ein'][i] > 0.02 and R['pv'][i] > R['haushalt'][i]), None)
            ende = si if si is not None else N
        k = min(range(a0, ende), key=lambda i: R['soc'][i])
        _fh = out.get('floor_haus_kwh', out['floor_kwh'])   # HALTEN_IM_PLAN_V1: 'Netz ab' = der Akku ist leer, nicht: er haelt fuer spaeter
        ni = next((i for i in range(a0, ende) if netz_haus(R, i) > 0.01 and (not HALTEN_IM_PLAN or R['soc'][i] - _fh < 0.05)), None)
        return {'status': 'OK', 'laedt': False, 'sonne_um': iso(q[si]) if si is not None else None,
                'min_pct': round(R['soc'][k] / kap * 100.0, 1), 'min_um': iso(q[k]) if k is not None else None,
                'netz_um': iso(q[ni]) if ni is not None else None}
    except Exception as e:
        return {'status': ('FEHLER: %s' % e)[:120]}


def peak_waehle(i, q, puffer_i, pv, pv25, last, auto, zufluss, kmin, decke, pel_s, th, vorher=None, mn=None):
    """WP_PEAK_V1 -> (j, info) oder (None, grund). Kandidaten: jedes Startviertel j >= i am selben Tag. Zulaessig, wenn der Puffer
    von i bis j ohne WP ueber kmin + PEAK_LUFT_KWH bleibt, der Lauf ab j die Decke binnen PEAK_MAX_VIERTEL erreicht (Waerme th
    je Viertel, vorsichtig am Ziel unten gerechnet) und in jedem Viertel des Laufs plus PEAK_RESERVE_VIERTEL der p25-Ueberschuss
    (pv25 - Haushalt - Auto) die Aufnahme pel_s traegt. Gewaehlt: das groesste MITTEL des erwarteten Ueberschusses je Viertel des
    Laufs (PEAK_MITTEL_V1; V42: die Summe, die laengere Laeufe bevorzugte), bei Gleichstand das fruehere. zufluss[k] = Solar + Abbrand
    - Bedarf - Steh. vorher (PEAK_MITTEL_V1): der Start des Vorplans; ist er noch ein tragender Kandidat, bleibt er, wenn er hoechstens
    PEAK_HALTEN_KW unter dem besten liegt oder hoechstens PEAK_FEST_MIN vor q[i] beginnt."""
    if th <= 0 or pel_s <= 0:
        return None, 'Waerme oder Aufnahme je Viertel 0'
    n = len(q); tag = q[i].date(); p = puffer_i; best = None; n_ok = 0; letzt = None; kand = {}
    for j in range(i, n):
        if q[j].date() != tag:
            break
        if j > i:
            p += zufluss[j - 1]
            if p < kmin[j - 1] + PEAK_LUFT_KWH:
                break   # spaeter wird der Puffer nur knapper: kein spaeterer Start
        pp = p; L = 0
        while pp < decke and j + L < n and L < PEAK_MAX_VIERTEL:
            pp += th + zufluss[j + L]; L += 1
        if pp < decke:
            continue
        L = max(L, P['wp_min_lauf_viertel'] if mn is None else mn)   # PAAR_KERN_V1 (V117): der Kern gibt den Mindestlauf seines Paars (ohne Angabe der Code-Wert)
        ende = j + L + PEAK_RESERVE_VIERTEL
        if ende > n or q[ende - 1].date() != tag:
            continue
        if any(pv25[k] - last[k] - auto[k] < pel_s for k in range(j, ende)):
            continue
        n_ok += 1; letzt = j
        sc = sum(max(0.0, pv[k] - last[k] - auto[k]) for k in range(j, j + L))
        sc = sc / L   # PEAK_MITTEL_V1 (fest seit V143): kWh je Viertel -- jeder Start auf gleicher Grundlage
        kand[j] = (sc, L)
        if best is None or sc > best[1] + 1e-9:
            best = (j, sc, L)
    if best is None:
        return None, 'kein Start heute traegt Lauf + %d min auf p25' % (PEAK_RESERVE_VIERTEL * 15)
    wahl = 'neu'   # PEAK_MITTEL_V1: Haltelogik
    jv = next((j for j in kand if q[j] == vorher), None) if vorher is not None else None   # PEAK_HALTEN fest seit V143
    if jv is not None:
        tol = PEAK_HALTEN_KW * DT_H   # PEAK_MITTEL fest seit V143 (x * 1 = x)
        if jv == best[0]: wahl = 'gleich'
        elif (q[jv] - q[i]).total_seconds() <= PEAK_FEST_MIN * 60: best = (jv,) + kand[jv]; wahl = 'fest'
        elif kand[jv][0] >= best[1] - tol - 1e-9: best = (jv,) + kand[jv]; wahl = 'gehalten'
    mw = best[1]   # PEAK_MITTEL fest seit V143
    return best[0], {'start': q[best[0]], 'lauf_min': best[2] * 15, 'spaetestens': q[letzt], 'starts_ok': n_ok,
                     'wahl': wahl, 'mittel_kw': round(mw / DT_H, 2)}


def peak_vorher(outdir, jetzt):
    """PEAK_MITTEL_V1 -> (Start oder None, Kurztext). Der Peak-Start des juengsten Plans aus einem frueheren Viertel (hoechstens
    PEAK_VORHER_MIN alt), nur bei 'wartet' und einem Start heute nach jetzt. Wirft nie: ein Fehler heisst frei waehlen wie V42."""
    try:
        q0 = floor_q(jetzt)
        kand = sorted((x for x in os.listdir(outdir) if x.startswith('plan_') and x.endswith('.json')), reverse=True)
        for x in kand[:8]:
            with open(os.path.join(outdir, x)) as fh:
                d = json.load(fh)
            st = parse_iso(d['stand'])
            if floor_q(st) >= q0:
                continue                          # derselbe Viertel (Dry-Run, Doppellauf) zaehlt nicht
            if (q0 - floor_q(st)).total_seconds() > PEAK_VORHER_MIN * 60:
                return None, 'Vorplan aelter %d min' % PEAK_VORHER_MIN
            if (d.get('attr') or {}).get('waerme_weg'):   # WAERME_WEG_V1: er sagt zum Start nichts, der davor gilt
                continue
            pk = (d.get('attr') or {}).get('wp_peak') or {}
            if pk.get('entscheid') != 'wartet' or not pk.get('start'):
                return None, 'Vorplan %s: %s' % (st.strftime('%H:%M'), str(pk.get('entscheid'))[:20])
            t = parse_iso(pk['start'])
            if t < q0 or t.date() != jetzt.date():   # PEAK_JETZT_V1: der Start im laufenden Viertel gilt -- sonst wird aus 'wartet' nie 'jetzt'
                return None, 'Vorplan %s: Start %s vorbei' % (st.strftime('%H:%M'), t.strftime('%H:%M'))
            return t, 'Vorplan %s: Start %s' % (st.strftime('%H:%M'), t.strftime('%H:%M'))
        return None, 'kein Vorplan'
    except Exception as e:
        return None, ('FEHLER: %s' % e)[:60]


def peak_sperre(basis):
    """PEAK_OPT_V1 -> sortierte Viertel, in denen der Optimierer die WP nicht einschalten darf: jedes Viertel, in dem der
    Regelplan auf die Mittagsspitze wartet, und davor derselbe Tag, solange der Regelplan dort nicht laeuft. Sonst zieht
    der Optimierer den Lauf vor die Spitze (07.10.2026: die Solarthermie kommt dann obendrauf, mehr Puffer am Horizontende)."""
    R = basis['R']; q = basis['q']; g = R['grund_wp']; s = set()
    for i in range(len(g)):
        if str(g[i]).startswith('Peak: wartet'):
            k = i
            while k >= 0 and k not in s and not R['wp_an'][k] and q[k].date() == q[i].date():
                s.add(k); k -= 1
    return sorted(s)


# ---------------- V71 (21.10.2026): Holz ehrlich + Stellschrauben (BAU_HOLZ_NETZ 2, Betreiber 20.10. 18:16 / 18:27) ----------------
# HOLZ_BRUTTO_V1: waehrend eines Abbrands deckt das Holz das Haus, der Puffer steigt zusaetzlich um holz_ladung_kwh_h (88 Abbraende
#   Winter 25/26: netto 74-78 kWh in jedem Aussentemperaturband). Geplante Ladung: holz = min(Ladung + Bedarf, Platz bis zur Decke).
#   Laufender Abbrand (abbrand_kwh des Waermeplans, netto): der Bedarf zaehlt je Viertel nur zu (1 - Anteil des Abbrands) -- so rechnet
#   der Waermeplan selbst (fortschreibung.py: bed = bedarf x (1 - anteil)), er veroeffentlicht aber den vollen Bedarf. Holz-Reihe,
#   holz_kwh_48h und Tage sind brutto, holz_ladung traegt netto_kwh und haus_kwh.
#   Rueckweg: sed -i 's/^HOLZ_BRUTTO = True/HOLZ_BRUTTO = False/' ~/verteiler_teile/v141/vt_02_wasserfall.py
# PREIS_GETRENNT_V1: Holz kostet waerme_wert_eur_kwh x kWh + holz_gang_eur je geplante Ladung; die Weitsicht rechnet mit
#   waerme_wert_eur_kwh + holz_gang_eur / 100 (eine Ladung ~100 kWh). Rueckweg: sed -i 's/^PREIS_GETRENNT = True/PREIS_GETRENNT = False/' ~/verteiler_teile/v141/vt_02_wasserfall.py
# BRUECKE_MAX_V1 (= A, Betreiber 18:27 (2)): eine Strecke unter der Holz-Grenze dauert hoechstens holz_bruecke_max_h (Regler); laenger
#   -> Luecke ab dem Beginn der Strecke (auch einer Strecke vor dem Plan, raum.json traeg_seit), die Ladung kommt im spaetesten
#   Nachlege-Viertel bis dahin (holz_ladung_start). Die Raumgrenze bleibt zweite Grenze (dann ebenfalls ab Streckenbeginn), TRAEG_H
#   der Rueckfall ohne Raum. Eine Strecke, die vor der letzten Ladung begann, loest keine weitere aus (sie ist nicht mehr zu kuerzen).
#   Rueckweg: sed -i 's/^BRUECKE_MAX = True/BRUECKE_MAX = False/' ~/verteiler_teile/v141/vt_02_wasserfall.py
# STELLSCHRAUBEN_V1: Plan und Bewertung nehmen die Regler aus HA (lese_stellschrauben, vt_01), sonst die Code-Werte aus P.
# STOPP_PLATZ_V1: am WP-Stopp ist der Platz mindestens Decke - Dreiklang (der Dreiklang liegt nie ueber dem Inhalt). 20.10. 10:28,
#   11:47, 14:31: der Stopp bei ISG 20,3 C setzte den Platz auf (53,7 - 20,3) x 3,6 = 120 kWh -- Plan-Puffer 41 kWh gegen 5-6 kWh im
#   Dreiklang, die Strecke unter der Holz-Grenze (traeg_seit) begann je Stopp neu. Nur am kalten Stopp (ISG mehr als STOPP_KALT_K unter
#   Satt; gemessen 23.09.-20.10.: Satt-Stopps unten 51,9-54,8 C, kalte 20,3-34,8 C) -- am Satt-Stopp streut der Dreiklang 151-165 kWh
#   um die Decke, dort bleibt der Rest aus ISG (sonst sieht der Plan nach dem Satt-Stopp bis ~10 kWh Platz und startet zu frueh).
#   Rueckweg: sed -i 's/^STOPP_PLATZ = True/STOPP_PLATZ = False/' ~/verteiler_teile/v141/vt_02_wasserfall.py
HOLZ_BRUTTO = True
PREIS_GETRENNT = True
BRUECKE_MAX = True
STOPP_PLATZ = True
STOPP_KALT_K = 10.0   # STOPP_PLATZ_V1: so weit unter Satt ist ein Stopp kalt (gesetzt; widerlegt, wenn ein Satt-Stopp so tief endet)
# STOPP_PLATZ_V2 (22.10.2026, V74, Div. 317): V1 rechnete am kalten Stopp den Platz aus dem Dreiklang, nahm ihn aber nur, wenn er die Bilanz
#   VERKLEINERTE (if rest < raum). 21.10. 18:21: kalter Stopp (ISG 21,4 C, Dreiklang 9,0 kWh) -> Platz aus Dreiklang 152, Bilanz 117 blieb stehen;
#   der Plan sah den Puffer bis zum Morgen ~31 kWh zu voll (00:00 Plan 111,5, Dreiklang 79,3). Jetzt gilt am kalten Stopp der Platz aus dem
#   Dreiklang in beide Richtungen (die Bilanz zaehlt danach von dort weiter); am Satt-Stopp wie V71 (nur verkleinern, aus ISG).
#   Rueckweg: sed -i 's/^STOPP_PLATZ2 = True/STOPP_PLATZ2 = False/' ~/verteiler_teile/v141/vt_02_wasserfall.py
STOPP_PLATZ2 = True
# STOPP_SETZ_V1 (31.10.2026, V86, Div. 317 (c)/(d)): nach einem kalten Stopp setzt sich der Dreiklang erst -- gemessen 22.10. 18:06 87,4 -> 71,3 kWh
#   in 45 min, 31.10. 10:21 98,7 -> 84,4, 14:30 81,5 -> 64,5 in 25 min, 16:08 80,1 -> 61,2 in 45 min (Abfluss je ~4 kWh/h). Der Anker am ersten
#   Lauf nach dem Stopp lag 8-14 kWh zu hoch. Jetzt folgt der Platz in jedem Lauf bis STOPP_SETZ_MIN nach dem kalten Stopp dem Dreiklang
#   (beide Richtungen), solange die WP steht; danach zaehlt die Bilanz von dort weiter, der Abgleich ab der Sperre wie bisher.
#   Rueckweg: sed -i 's/^STOPP_SETZ = True/STOPP_SETZ = False/' ~/verteiler_teile/v141/vt_02_wasserfall.py
STOPP_SETZ = True
STOPP_SETZ_MIN = 60.0   # STOPP_SETZ_V1: gemessen 31.10./22.10.: nach 45-60 min noch 0,3-1,7 kWh je 15 min Fall (gesetzt; widerlegt, wenn der Dreiklang danach noch > 5 kWh mehr faellt als der Abfluss)
# PLATZ_ANKER_V1 (31.10.2026, V86): der gemessene Platz (Stopp-Anker) bekommt den Kern-Faktor nicht (platz_wirksam, vt_01; raum.json anker_kwh).
#   Rueckweg: sed -i 's/^PLATZ_ANKER = True/PLATZ_ANKER = False/' ~/verteiler_teile/v141/vt_02_wasserfall.py
PLATZ_ANKER = True
# NETZ_WP_V1 (21.10.2026, V72, BAU_HOLZ_NETZ 3, Betreiber 20.10. 18:16/18:27, 21.10. 11:30): "Holz aus bis" -- der Urlaubs-/Krankheitsschalter.
#   Im Normalbetrieb nie Netz fuer die WP. Ist input_datetime.holz_aus_bis aktiv (lese_holz_aus, holz_aus_lage), legt plane() vor der Frist
#   keine Ladung: jede Luecke (dieselbe Regel wie BRUECKE_MAX/Raum) schliesst ein Pflicht-Block -- der billigste zusammenhaengende Block
#   (Netz der WP x Tibber-Preis, bei Gleichstand der spaetere) mit Start vor dem Viertel, in dem die Luecke erkannt wird, ganz vor der Frist,
#   Laenge bis zur Decke (hoechstens NETZ_WP_MAX_H, mindestens der Mindestlauf); je Luecke ein Durchgang, hoechstens NETZ_WP_MAX_BLOECKE.
#   Im Pflicht-Viertel laeuft die WP aus PV zuerst, der Rest aus dem Netz, und der Akku haelt (Haushalt und Auto dort ebenfalls aus dem
#   Netz; z4b_grenze 0 W, keine Drossel). Ausnahmen nur dort: Start nur bei Tag, MINLAUF_AKKU, 'Aufnahme nicht ohne Netz deckbar', pruefe.
#   Nach der Frist wieder Holz. Datum nicht aktiv -> der Plan wie V71 (die Attribute wp_netz, wp_freigabe_netz kommen dazu).
#   Rueckweg: sed -i 's/^NETZ_WP = True/NETZ_WP = False/' ~/verteiler_teile/v141/vt_02_wasserfall.py
NETZ_WP = True
NETZ_WP_MAX_BLOECKE = 10
_PLANE_MAX_DURCHGAENGE = 6 * NETZ_WP_MAX_BLOECKE   # PLANE_ENDET_V1 (V135, 03.12.2026, e3512a): Guertel der Schleife in plane() -- gemessen hoechstens 7
#   Kern-Laeufe je plane() (Mitschnitt 23.11.-03.12., jede 8. Lage x 21 Abwandlungen Urlaub/Holz aus/Sperre/grundbedarf); ein Kern ~15 ms, 60 Durchgaenge ~1 s.
#   Erreicht: Schluss mit dem letzten Kern-Plan, der Status nennt es (main). Widerlegt, wenn ein echter Lauf am Guertel endet.
NETZ_WP_MAX_H = 6.0
# URLAUB_V1 (22.10.2026, V75, BAU_URLAUB, Betreiber 22.10. 14:38-17:30): 'Urlaub bis' -- niemand zu Hause, kein Holz, das Haus abgesenkt.
#   Ist input_datetime.urlaub_bis aktiv (lese_urlaub, urlaub_lage; nur mit NETZ_WP), gilt bis zur Ankunft der Netz-Weg von NETZ_WP_V1 mit zwei
#   Unterschieden: (1) vor dem Vorheizen (Absenk-Viertel) loest nur die Raum-Vorschau gegen die Notgrenze (urlaub_notgrenze_c) einen Pflicht-
#   Block aus (Notblock) -- keine Hoechstdauer der Ueberbrueckung; der Hauskreis zieht weniger (Anteil des Hauses am Bedarf x Absenk-Faktor
#   aus (20 - Absenkung - t) / (20 - t)) und die Holz-Grenze liegt tiefer (Vorlauf - URLAUB_VL); das Haus folgt der Absenkung mit tau.
#   (2) Ab vorheiz_ab gilt die Wohnhaus-Grenze wie sonst, das Haus steigt 1 K je URLAUB_H_JE_K; reicht die Sonne nicht, um den Puffer bis zur
#   Ankunft an die Decke zu bringen, kommen Vorheiz-Bloecke aus dem Netz (billigster Block je kWh Puffer bei der Ankunft, ab vorheiz_ab,
#   ganz vor der Ankunft, hoechstens URLAUB_FUELL_MAX). Holz-Ladungen erst nach der Ankunft. Datum nicht aktiv -> wie V74.
#   V81 URLAUB_OHNE_FUELLEN_V1 (29.10.2026, Betreiber 'a'): URLAUB_FUELL_MAX 0 -- kein Fuellziel aus dem Netz; das Haus wird ab vorheiz_ab warm, Netz
#   nur ueber den Luecken-Weg (Puffer vor der Ankunft unter der Holz-Grenze). Der Grund sagt 'Puffer bei Ankunft x kWh' (ohne '/Ziel').
#   'Urlaub ab' (Betreiber 22.10. 19:18/19:20): vor absenk_ab = Beginn - urlaub_auslauf_h (Vorgabe 6 h) rechnet der Plan normal -- Haus normal,
#   eine Luecke schliesst Holz (Ladung nur, wenn sie vor absenk_ab beginnt), kein Netz fuer die WP (ausser mit 'Holz aus bis'); ab absenk_ab
#   gilt (1). Weil die Absenk-Viertel schon im Plan stehen, baut er keinen Vorrat fuer die Abwesenheit auf.
#   Fest seit V105 (SCHALTER_ABBAU_V3, abgenommen); der Schalter URLAUB ist weg, Rueckweg nur ein --zurueck.

# ---------------- URLAUB_HAUS_V1 (23.10.2026, V78, Betreiber 07:47: "weiss der plan auch, dass wenn urlaub ist nicht mit den ueblichen
# wahrscheinlichkeiten der haushaltsgeraete zu planen braucht?") ----------------
# Ab dem echten Beginn ('Urlaub ab'; leer oder vorbei: ab sofort -- nicht ab Beginn - Auslauf, bis dahin ist Betreiber da) bis zur Ankunft rechnet
# der Plan den Haushalt mit der Grundlast: je Viertel hoechstens das Minimum des Kern-Profils (plan_profil_kw, Werktag und Wochenende; heute
# 0,36-0,39 kW = Kuehlgeraete und Bereitschaft), und ohne die Reserve fuer erwartete Geraete (erwartet_last). Angemeldete Geraete (zusatz_last)
# und der Live-Zuschlag bleiben. Profil fehlt oder unplausibel (ausser 0,05..2 kW) -> Haushalt wie sonst (V77, die sichere Seite), Grund in _urlaub_k.haus der Plan-Datei.
# Labor 23.10. (58 Mitschnitte, 7 Tage kalt): Haushalt 29,1 -> 18,1 kWh je 48 h, WP-Waerme 72 -> 92 kWh, Netz fuer die WP 5,3 -> 0 kWh.
# Widerlegt: im Urlaub zieht das Haus nachts messbar mehr als das Profil-Minimum (Netz bei leerem Akku) -> zurueck mit ein --zurueck (Schalter seit V105 weg).
# Fest seit V105 (SCHALTER_ABBAU_V3, abgenommen); der Schalter URLAUB_HAUS ist weg, Rueckweg nur ein --zurueck.
# URLAUB_HK_AUS_V1 (Div. 325, Betreiber: 'der hausbalken ist schon die ganze urlaubswoche so dass er mutmasslich
# gleich angehen wuerde, aber nie an war'): abgesenkt (Schieber -100) lief die Hauspumpe die ganze Woche nie; der Puffer fiel nachts nur um
# den Stehverlust (eine Nacht 21-07 Uhr 7,3 kWh in 10 h bei Steh 0,65 kWh/h; eine bis 2,9 C aussen 6,9 kWh) -- der Waermeplan
# setzt die Pumpe ab der naechsten Stunde aber an (4,0 kWh/h), V75 zog davon nur ~30 % ab: ein Plan am Abend sah den Puffer am
# Morgen danach bei 109,9 kWh, gemessen 137,1 (27,6 kWh Hausbedarf, der nicht floss). Jetzt: in den Absenk-Vierteln zieht der Hauskreis
# nichts ab URLAUB_HK_AUS_AB_C (2,9 C = der kaelteste Stand der Woche in den Mitschnitten); darunter die Formel von V75 (mehr Bedarf = die sichere Seite).
# Widerlegt: der naechste Urlaub zeigt abgesenkt mehr als ~0,3 kWh/h ueber Stehverlust + NG. Rueckweg:
# sed -i 's/^URLAUB_HK_AUS = True/URLAUB_HK_AUS = False/' ~/verteiler_teile/v83/vt_02_wasserfall.py
URLAUB_HK_AUS = True
URLAUB_HK_AUS_AB_C = 2.9
# HK_AUS_ZEIGEN_V1 (30.10.2026, Betreiber 30.10. 18:29: 'das diagramm zeigt trotzdem weiterhin dauerhaft als wuerde der haus heizkreis als naechstes
# angehen'): die Absenk-Viertel ohne Hauskreis (URLAUB_HK_AUS_V1) als Spannen [ab, bis) im Plan-Attribut hk_aus -- nur in der Plan-Datei
# (ger_ha_reihen nimmt es aus HA), Leser: zeitstrahl.py (ZS_HK_AUS_V1, die Haus-Leiste dort aus statt der Pumpen-Vorhersage des Waermeplans). Rechnet nichts.
# Rueckweg: sed -i 's/^HK_AUS_ZEIGEN = True/HK_AUS_ZEIGEN = False/' ~/verteiler_teile/v141/vt_02_wasserfall.py (kein Feld, der Zeitstrahl wie V5)
HK_AUS_ZEIGEN = True


def hk_aus_spannen(q, ks):
    """HK_AUS_ZEIGEN_V1: Viertel-Indizes -> [[ab, bis), ...] als iso, zusammenhaengende Viertel als eine Spanne. Rein, wirft nie."""
    try:
        s = []
        for k in sorted(int(x) for x in ks if 0 <= int(x) < len(q)):
            if s and s[-1][1] == k:
                s[-1][1] = k + 1
            else:
                s.append([k, k + 1])
        return [[iso(q[a]), iso(echt_plus(q[b - 1], 15))] for a, b in s]
    except Exception:
        return []

def urlaub_grundlast(E):
    """URLAUB_HAUS_V1 -> (kW oder None, Text). Das Minimum des Kern-Profils; rein."""
    prof = E.get('plan_profil_kw')
    try:
        w = [float(x) for v in (prof or {}).values() if isinstance(v, list) for x in v]
    except (TypeError, ValueError):
        w = []
    if not w:
        return None, 'Haus normal: kein Profil'
    gl = min(w)
    if not (0.05 <= gl <= 2.0):
        return None, 'Haus normal: Profil %.2f kW' % gl
    return gl, ''


# RESERVE_WEIT_V1 (30.10.2026, Betreiber 30.10. 08:17/08:25: 'noch weiter als die 48h?' . 'wir bauen gleich richtig'): die Reserve des
# Haushalts (F3, Betreiber 30.09.: 'der strom fuern haushalt muss reichen') rechnete nur bis zum Plan-Ende -- lag die naechste Aufladung
# dahinter (Dunkelflaute), galt der Akku als frei fuer die WP, obwohl der Haushalt ihn danach braucht (30.10. 08:21:
# frei 11,2 kWh, reserviert 0 -- dort war der Sonntag sonnig, V83 aendert diesen Fall nicht). Jetzt rechnet sie ueber das Plan-Ende weiter: PV aus der Tagesprognose (PLAN48 tage, bis 8 Tage) mal
# demselben Band wie im Horizont, der Haushalt aus dem Profil (im Urlaub bis zur Ankunft die Grundlast), hoechstens RESERVE_WEIT_TAGE;
# er_auto_frei zaehlt wie im Horizont nur, was nach dem naechsten Vollwerden noch fehlt (am Deckel fuellt die PV die Luecke wieder).
# Kommt die Aufladung vor dem Plan-Ende, aendert sich nichts. Die Auto-Freigabe (auto_frei_eigen) bleibt wie V82: ihre Uhrzeit-Attribute
# (auto_knapp_um) haben Leser in byd_manager und Kachel, die hinter dem Plan-Ende nicht geprueft sind. Schalter RESERVE_WEIT; Rueckweg:
# sed -i 's/^RESERVE_WEIT = True/RESERVE_WEIT = False/' ~/verteiler_teile/v83/vt_02_wasserfall.py
RESERVE_WEIT = True
RESERVE_WEIT_TAGE = 4
RESERVE_WEIT_SCHRITT = 4   # Viertel je Schritt hinter dem Plan-Ende (Stunden: die Tagesprognose ist stuendlich; haelt die Rechenzeit klein)

_RW_MERK = {}   # RESERVE_WEIT_V1: dieselben Eingaben -> dasselbe Ergebnis (je Prozess; Zweitpruefer V1: 256 gleiche Aufrufe je Lauf)

def reserve_weit(E, q_ende, k_pv, urlaub=None):
    try:
        _ul = (urlaub or {})
        sch = (RESERVE_WEIT, RESERVE_WEIT_TAGE, RESERVE_WEIT_SCHRITT, True, q_ende, round(float(k_pv), 9), _ul.get('bis'), _ul.get('ab'),
               id(E.get('plan_tage')), id(E.get('plan_profil_kw')), len(E.get('plan_tage') or ()), _weit_max(E))
        if sch in _RW_MERK and _RW_MERK[sch][0] is E.get('plan_tage') and _RW_MERK[sch][1] is E.get('plan_profil_kw'):
            return _RW_MERK[sch][2]
        r = _reserve_weit(E, q_ende, k_pv, urlaub)
        if len(_RW_MERK) > 200: _RW_MERK.clear()
        _RW_MERK[sch] = (E.get('plan_tage'), E.get('plan_profil_kw'), r)
        return r
    except Exception:
        return _reserve_weit(E, q_ende, k_pv, urlaub)

def _reserve_weit(E, q_ende, k_pv, urlaub=None):
    """RESERVE_WEIT_V1 -> (pv_kwh je Schritt, haushalt_kwh je Schritt, Text) ab dem Viertel nach q_ende; ein Schritt = RESERVE_WEIT_SCHRITT Viertel. Rein, wirft nie: Fehler oder aus ->
    ([], [], Grund) = wie V82. k_pv: Faktor auf die Plan-PV aus tage (die Reserve: min(1, Band / PV-Faktor) = roh x min(Faktor, Band) wie im
    Horizont; das Auto: 1,0). Die Prognose endet -> die Verlaengerung endet dort."""
    if not RESERVE_WEIT:
        return [], [], 'aus'
    try:
        tage = E.get('plan_tage'); prof = E.get('plan_profil_kw')
        if not isinstance(tage, dict) or not isinstance(prof, dict) or any(len(prof.get(k_) or []) != 24 for k_ in ('werktag', 'wochenende')):
            return [], [], 'RUECKFALL: ohne tage/profil_kw'
        k_pv = float(k_pv)
        if not 0.0 < k_pv <= 1.5:
            return [], [], 'RUECKFALL: PV-Faktor %.2f' % k_pv
        gl = None; u_bis = None; u_ab = None; pv_max, last_max = _weit_max(E)   # WEIT_GROSS_V1
        if urlaub is not None and urlaub.get('bis') is not None:   # wie im Horizont (URLAUB_HAUS_V1, fest seit V105): ab dem echten Beginn
            gl, _g = urlaub_grundlast(E); u_bis = urlaub['bis']; u_ab = urlaub.get('ab')
        t0 = (q_ende + dt.timedelta(minutes=15)).astimezone(dt.timezone.utc)
        pv = []; la = []; tag_ok = {}
        for k in range(96 * RESERVE_WEIT_TAGE):   # Viertel in UTC wie AKKU_WEITSICHT_V1 (Zeitumstellung)
            t = (t0 + dt.timedelta(minutes=15 * k)).astimezone(TZ); d = t.date()
            if d not in tag_ok:
                v = tage.get(d.isoformat())
                if not v or not 23 <= len(v) <= 25:
                    break
                v = [float(x) for x in v]
                if sum(v) > pv_max or min(v) < 0.0:
                    return [], [], 'RUECKFALL: tage unplausibel (%s)' % d
                tag_ok[d] = (v, dt.datetime(d.year, d.month, d.day, tzinfo=TZ))
            v, m0 = tag_ok[d]
            hi_ = int((t.astimezone(dt.timezone.utc) - m0.astimezone(dt.timezone.utc)).total_seconds() // 3600)
            ld = float(prof['wochenende' if d.weekday() >= 5 else 'werktag'][t.hour])
            if not 0.0 <= ld <= last_max:
                return [], [], 'RUECKFALL: profil unplausibel (%.1f kW)' % ld
            if gl is not None and t < u_bis and (u_ab is None or t >= u_ab):   # URLAUB_HAUS_V1 auch hinter dem Plan-Ende: vom Beginn bis zur Ankunft die Grundlast
                ld = min(ld, gl)
            pv.append(v[min(hi_, len(v) - 1)] * k_pv * DT_H); la.append(ld * DT_H)
        m_ = RESERVE_WEIT_SCHRITT; n_ = len(pv) // m_ * m_   # zu Schritten zusammenfassen (ein angebrochener Schritt am Ende faellt weg)
        pv = [sum(pv[i:i + m_]) for i in range(0, n_, m_)]; la = [sum(la[i:i + m_]) for i in range(0, n_, m_)]
        if not pv:
            return [], [], 'RUECKFALL: kein Tag nach dem Plan-Ende in tage'
        return pv, la, 'OK'
    except Exception as e:
        return [], [], ('FEHLER: %s: %s' % (type(e).__name__, e))[:100]


_HPF = {}; _HPF_SIG = {}; _HPF_ZAHL = [0, 0]   # MERKEN_V1: Ergebnisse, Kennungen der Eingaben, Treffer/gerechnet (je Prozess)


# AKKU_VOR_WP_V1 (03.11.2026, V89, Betreiber 03.11. 09:08 'eigentlich ist kein netzbezug mein hoechstes ziel' / 09:11 'dann bau mal bitte'):
# Tier 1 gab den PV-Ueberschuss an die WP, sobald er ihre Aufnahme deckte -- auch wenn der Akku dadurch fuer Abend, Nacht und Morgen
# nicht voll genug wurde; das fehlende holte der Haushalt dann aus dem Netz (Plan 03.11. 08:51: WP 1,8 kWh mittags, ab 20 Uhr 4,3 kWh
# Netz). Das war indirekt Netzstrom fuer die WP (Betreiber: Variante B). Jetzt rechnet akku_vor_wp() rueckwaerts, wie viel der Akku am Ende
# jedes Viertels haben muss, damit der Haushalt (mit dem festen Auto) bis zur naechsten Ladung nicht ans Netz muss: PV wie Tier 2
# (roh x Band p25, nie ueber der Plan-PV), hinter dem Plan-Ende die Verlaengerung von RESERVE_WEIT, unten die harte Grenze (floor_haus),
# oben das Ladeziel, Entlade- und Ladegrenze je Viertel; das weiche Auto nimmt nur Ueberschuss (nie den Akku), im Pflicht-Viertel nimmt
# die WP die PV zuerst (dort laedt die Rechnung nichts). Schritt 2c (nach dem Auto, vor der WP, nicht im Mindestlauf) laedt den Akku bis
# dahin; erst darueber bekommt die WP den Ueberschuss (Tier 1), Tier 2 wie V88; Mindestlauf und Z3-Bruecke messen an derselben Grenze.
# Die Steuerung startet nach dem Plan; eine laufende WP stoppt der Plan nur, wenn der Akku entlaedt (STAND 3.1) -- laeuft sie live laenger,
# sieht der naechste Plan den echten SoC. Pflicht-Viertel (Holz
# aus, Urlaub-Notlauf) bleiben wie V88. Rein, wirft nie: Fehler -> V88 mit Text.
# Rueckweg: sed -i 's/^AKKU_VOR_WP = True/AKKU_VOR_WP = False/' ~/verteiler_teile/v141/vt_02_wasserfall.py
AKKU_VOR_WP = True
# SONNE_JETZT_V1 (31.12.2026): bringt die Sonne gerade mehr als vorhergesagt, steht das schon in der Plan-PV; die Reserve des Haushalts rechnete trotzdem mit der alten Vorhersage mal Band und
# fuellte erst den Akku. Die Waermepumpe wartete, danach war der Akku voll und der Rest ging ins Netz. Jetzt wirkt das Band auf das Hoehere von beidem. An 160 echten Plaenen geprueft
# (9 bis 14 Uhr, sieben Tage): die Sonne blieb in 14 % der Faelle unter der Annahme, vorher in 8 %, das Band meint 25 %. Nur in Haeusern, die der neue Waermeplaner rechnet: fuer die uebrigen
# ist es nicht uebers Jahr gemessen, sie planen Zeichen fuer Zeichen wie vorher.
SONNE_JETZT = True
AVW_ZUSATZ = ' kWh in den Akku fuer Abend und Nacht'   # AKKU_VOR_WP_V2 (V90): das Ende des Grundes, an dem Z3 'Akku zuerst' erkennt

def akku_vor_wp(floor_eff, pv_kwh, pv_roh_kwh, band, last_kwh, a_fest, a_weich, rw_pv, rw_la, floor_haus, deckel_kwh, e_max, p_max, eta, pflicht):
    """AKKU_VOR_WP_V1 -> (floor_wp je Viertel = max(floor_eff, Bedarf am Viertelende), je Viertel True wo gehoben, Text). Rein: floor_eff
    bleibt unveraendert; Fehler oder aus -> (Kopie von floor_eff, alles False, Text)."""
    n = len(floor_eff)
    if not AKKU_VOR_WP:
        return list(floor_eff), [False] * n, 'aus (AKKU_VOR_WP = False)'
    try:
        b = band if (band is not None and 0.5 <= band <= 1.2) else None
        roh = pv_roh_kwh if pv_roh_kwh is not None else pv_kwh
        req = floor_haus
        for pv_j, la_j in reversed(list(zip(rw_pv, rw_la))):   # hinter dem Plan-Ende: Schritte zu RESERVE_WEIT_SCHRITT Vierteln
            d = pv_j - la_j
            if d < 0: req = min(deckel_kwh, req + min(-d, e_max * RESERVE_WEIT_SCHRITT))
            else: req = max(floor_haus, req - min(d, p_max * RESERVE_WEIT_SCHRITT) * eta)
        bed = [0.0] * (n + 1); bed[n] = req
        for j in range(n - 1, -1, -1):
            pv_j = pv_kwh[j] if b is None else min(pv_kwh[j], roh[j] * b)
            d = pv_j - last_kwh[j] - a_fest[j]
            if d > 0: d = max(0.0, d - a_weich[j])   # das weiche Auto nimmt nur Ueberschuss
            if pflicht[j] and d > 0: d = 0.0           # im Pflicht-Viertel nimmt die WP die PV zuerst
            if d < 0: bed[j] = min(deckel_kwh, bed[j + 1] + min(-d, e_max))
            else: bed[j] = max(floor_haus, bed[j + 1] - min(d, p_max) * eta)
        neu = list(floor_eff); hoch = [False] * n
        for i in range(n):
            if not pflicht[i] and bed[i + 1] > neu[i] + 1e-9:
                neu[i] = bed[i + 1]; hoch[i] = True
        hin = [x for x in ('' if b is not None else 'Band fehlt: Plan-PV', '' if rw_pv else 'nur bis zum Plan-Ende') if x]
        return neu, hoch, 'OK%s: Akku fuer Abend und Nacht jetzt %.1f kWh, %d Viertel hoeher' % ((' (%s)' % ', '.join(hin)) if hin else '', bed[1] if n else 0.0, sum(hoch))
    except Exception as ex:
        return list(floor_eff), [False] * len(floor_eff), ('FEHLER: %s -- wie V88' % ex)[:80]

# SCHICHT_START_V1 (20.11.2026, V131, Div. 351 b, Entscheidung 3 der Chronik EW7; Betreiber: die Holz-Zeit bei Schichtung frueher): der Dreiklang
#   (je Zone holz_kwh_je_k / 3 = 1,547 kWh/K ueber holz_t_bezug_c = 23 C, eine Zone darunter zaehlt 0) zaehlt eine duenne heisse Schicht oben ueber
#   kaltem Puffer als ganzes Drittel -- die Annahme von RAUM_DREIKLANG_V1 'der Dreiklang liegt nie ueber dem echten Inhalt' ist bei Schichtung
#   widerlegt (18.11. 21:00 Dreiklang 53,4 kWh, echt <= ~37; der Plan 16:45 startete mit 86,1 aus der Bilanz statt ~66). Geschichtet heisst: Mitte
#   und unten liegen zusammen hoechstens P['schicht_rest_k'] K ueber dem Bezug -- rest_k = Dreiklang / 1,547 - max(0, oben - 23), aus Dreiklang und
#   oben (derselbe Fuehler: lese_kurve oben_c = Rolle puffer.oben_c), kein neuer Eingang. Dann zaehlt das obere Drittel mit P['schicht_faktor']:
#   schicht_kwh = 1,547 x (Faktor x max(0, oben - 23) + max(0, rest_k)) = Dreiklang - (1 - Faktor) x 1,547 x max(0, oben - 23), und der Start ist
#   min(Start V130, schicht_kwh) -- eine Funktion puffer_start fuer den Plan (_plane_kern) und die Traegheit (raum_fortschreiben, traeg_seit).
#   Wirkt auch bei leerem Puffer: dort kappt sie die ungeeichte Bilanz auf ~den Dreiklang (19.11.: Bilanz 40-120 kWh ueber einem Dreiklang ~1-6).
#   Oben unlesbar oder still (lese_kurve, KURVE_LIVE_MAX_MIN), Dreiklang passt nicht zu oben (rest_k < SCHICHT_REST_MIN_K): die Regel greift nicht,
#   der Start wie V130, der Grund im Attribut schicht ('Schichtung ungeprueft: ...'). Greift sie, nennt das Attribut schicht den Start; sonst fehlt
#   es (Ausgabe wie V130). Waehrend eines Abbrands greift sie nicht (Hauptsitzung 20.11.: der Kessel waermt oben zuerst -- das ist Ladung, keine
#   Restwaerme): Merkmal ist dasselbe wie im Plan (HOLZ_BRUTTO_V1, BRUECKE_MAX_V1), abbrand_kwh des Waermeplans im laufenden Viertel > 0 (der
#   Waermeplan setzt es aus der Abgas-Schwelle, waermefelder.py FS_ABGAS > ABGAS_AN_C); Attribut schicht 'Abbrand laeuft ...', unlesbar: ungeprueft.
#   Rueckrechnung 1001 Mitschnitte 10.-20.11.: Holz nie spaeter (Chronik/LIESMICH).
#   Rueckweg: sed -i 's/^SCHICHT_START = True/SCHICHT_START = False/' ~/verteiler_teile/v141/vt_02_wasserfall.py
SCHICHT_START = True
# SCHICHT_WEICH_V1 (22.12.2026, BAU_2026-12-75 'Rest nach V157'): die Untergrenze kmin meint einen Puffer mit der ueblichen Schichtung (HOLZ_SCHICHT); schicht_kwh
#   gegen sie gehalten hiess 'Holz jetzt', sobald die duenne Schicht erkannt war, auch wenn oben noch Stunden reicht (22.12.: Signal 09:22 bei oben 39,3 C, unter
#   dem Soll erst 13:05; die Runde davor sagte noch 14:00). Bei Schichtung reicht die Waerme, solange OBEN Soll + Reserve traegt. Der Start ist darum die
#   Untergrenze plus dem Anteil schicht_faktor dessen, was im Dreiklang ueber dem Zustand 'oben genau so warm wie noetig, darunter kalt' liegt; ist oben
#   kuehler: schicht_kwh wie bisher. Zwischen schicht_rest_k und schicht_weich_k gleitend von der Bilanz (Start V130) dorthin.
#   Der Unterschied zu schicht_kwh ist ein ZUSCHLAG, keine Waerme im Puffer: was der Puffer danach dazubekommt (Holz, Waermepumpe, Sonne), arbeitet ihn zuerst ab (_plane_kern, _sx), danach steht der
#   Plan auf dem gemessenen Inhalt (sonst kam das zweite Holz bis 5 h zu spaet). 22.12. an echten Planlaeufen nachgerechnet: Zahlen in BAU_2026-12-75.
#   Rueckweg: SCHICHT_WEICH = False (Start wie SCHICHT_START_V1).
SCHICHT_WEICH = True
# SCHICHT_LAU_V1 (23.12.2026): 'geschichtet' hiess, Mitte und unten liegen zusammen hoechstens schicht_rest_k (5 K) ueber dem Bezug. Eine schwache Sonne oder das
#   Wasser aus dem Haus macht sie aber lau (23.12.: 28,7 C in der Mitte bei 31,3 C Soll): Von 09:50 bis 12:20 stiegen sie auf 7,6 K, die Regel liess los, und 'Holz' sprang von 14:30 auf 20:45. Lau heizt nicht. Solange keine der beiden
#   Schichten das Soll mit Reserve erreichen kann (zusammen hoechstens so viele K ueber dem Bezug, wie es allein ueber ihm liegt), traegt nur oben. Ist oben kuehler als das, zaehlt oben:
#   Ein gleichmaessig lauer Puffer (36, 35, 31 C) ist nicht geschichtet. schicht_rest_k ist die kleinste Grenze.
#   Neun gemessene Entladungen vom 05. bis 22.12., ab dem Augenblick, in dem die Mitte lau wird: kalt minus angesagt im Mittel 1,1 statt 3,6 h daneben.
#   Nur an einem Puffer, dessen untere Schicht die Waermepumpe allein hebt (nicht unten_netto). An einem anderen Haus galt der Puffer nach einer halben Stunde Laden wieder als durchmischt:
#   Die Waermepumpe lief in vielen kurzen Stuecken statt in einem (Gegenlesen 23.12.: 1000 l, 28 C zurueck aus dem Haus, vier Starts am Tag statt einem).
#   Rueckweg: SCHICHT_LAU = False (Grenze immer schicht_rest_k).
SCHICHT_LAU = True
# SCHICHT_GLEIT_V1 (24.12.2026): 5 K ueber der Grenze galt der Puffer als durchmischt und der Start wieder als die ganze Bilanz. Mittags waermte die Sonne die Mitte um ein paar Grad, und 'Holz'
#   sprang von 19:30 auf 12:15 am naechsten Tag, eine Stunde spaeter zurueck auf 08:00 (24.12.: 37 kWh mehr, wirklich kamen 4 dazu). Durchmischt ist er erst, wenn Mitte und unten so warm sind wie oben
#   abzueglich der ueblichen Schichtung (holz_schicht_k); bis dahin gleitet der Start. Nur wo SCHICHT_LAU gilt. Zwei echte Entladungen, 2 bis 12 h vorher: 22.12. (oben 40 C) 1,6 statt 1,5 h
#   daneben, 23.12. (oben 70 C nach dem Feuer) 2,4 statt 2,9 h, dort hoechstens 2,3 statt 11,2 h zu spaet. Grenzen: Endet ein Feuer, faellt der Start in einem Viertel um bis zu 28 kWh (im Abbrand greift die Regel nicht); an einem
#   Puffer um 35 C kann mehr Bilanz weniger Start geben, weil die uebliche Schichtung ueber 70 kWh abnimmt. Rueckweg: SCHICHT_GLEIT = False (Uebergang immer 5 K).
SCHICHT_GLEIT = True
SCHICHT_REST_MIN_K = -1.0   # SCHICHT_START_V1: rest_k darunter -> Dreiklang und oben passen nicht zusammen (10.-20.11. in 1001 Laeufen min -0,03 K)

def schicht_lage(E, t0=None, abbrand=True, grenze=None):
    """SCHICHT_START_V1 -> (schicht_kwh oder None, Text). None: die Regel greift nicht -- aus, kein Waermespeicher, nicht geschichtet, Abbrand
    laeuft (Text 'Abbrand laeuft ...'), oder ungeprueft (Text 'Schichtung ungeprueft ...'). t0 = das laufende Viertel (Plan: q[0]); den Abbrand
    prueft sie nur, wo sie sonst greifen wuerde (abbrand=False: ohne die Pruefung, fuer das Attribut). grenze: statt schicht_rest_k (SCHICHT_WEICH_V1).
    Wirft nie."""
    if not SCHICHT_START:
        return None, 'aus (SCHICHT_START = False)'
    try:
        if E.get('ohne_waermespeicher'):
            return None, 'kein Waermespeicher'
        kv = E.get('kurve')
        if not isinstance(kv, dict):   # lese_kurve nicht gelaufen (HOLZ_D_V2 und AUFHEIZ_V2 aus): wie HOLZ_D_V2 ohne Kurve -- V130
            return None, 'Puffer oben nicht gelesen (ohne Kurve)'
        o = kv.get('oben_c')
        if o is None:
            return None, ('Schichtung ungeprueft: Puffer oben %s' % (kv.get('oben_c_q') or 'unlesbar'))[:100]
        d = E.get('puffer_kwh')
        if d is None:
            return None, 'Schichtung ungeprueft: Dreiklang fehlt'
        o = float(o); d = float(d); kz = P['holz_kwh_je_k'] / 3.0
        if not (math.isfinite(o) and math.isfinite(d) and kz > 0.0):
            raise ValueError('keine Zahl (oben %r, Dreiklang %r)' % (o, d))
        ox = max(0.0, o - P['holz_t_bezug_c']); rest = d / kz - ox
        if rest < SCHICHT_REST_MIN_K:
            return None, ('Schichtung ungeprueft: Dreiklang %.1f kWh passt nicht zu oben %.1f C (Mitte und unten %.1f K)' % (d, o, rest))[:100]
        if rest > (P['schicht_rest_k'] if grenze is None else grenze):
            return None, 'nicht geschichtet: Mitte und unten %.1f K ueber %g C (Grenze %g K)' % (rest, P['holz_t_bezug_c'], round(P['schicht_rest_k'] if grenze is None else grenze, 1))
        s = kz * (P['schicht_faktor'] * ox + max(0.0, rest))
        if abbrand:   # SCHICHT_START_V1: dasselbe Merkmal wie der Plan -- abbrand_kwh des Waermeplans im laufenden Viertel > 0
            try:
                if t0 is None:
                    raise ValueError('kein Viertel')
                ab = float(stunde_zu_viertel(E['wf_zeiten'], E['wf_abbrand'], [t0], 'abbrand_kwh', teilen=4.0)[0][0])
                if not math.isfinite(ab):
                    raise ValueError('keine Zahl')
            except Exception as e:
                return None, ('Schichtung ungeprueft: Abbrand unlesbar (%s)' % e)[:100]
            if ab > 0.0:
                return None, ('Abbrand laeuft (%.2f kWh im Viertel laut Waermeplan): oben waermt die Ladung, Start wie V130' % ab)[:100]
        return s, 'oben %.1f C, Mitte und unten %.1f K ueber %g C' % (o, rest, P['holz_t_bezug_c'])
    except Exception as e:
        return None, ('Schichtung ungeprueft: %s' % e)[:100]

def schicht_grenze(E):
    """SCHICHT_LAU_V1 -> (Grenze in K: geschichtet, wenn Mitte und unten zusammen hoechstens so weit ueber dem Bezug liegen; so warm muss es oben sein (Soll + Reserve) oder None). Wirft nie."""
    try:
        km = float(holz_grenze_jetzt(E)); on = P['holz_t_bezug_c'] + km / P['holz_kwh_je_k'] + holz_schicht_k(km, E['kurve'].get('tab'))   # Umkehrung von _holz_grenze_ziel
        if not math.isfinite(on): raise ValueError('keine Zahl')
        return max(P['schicht_rest_k'], min(on, float(E['kurve']['oben_c'])) - P['holz_t_bezug_c']) if SCHICHT_LAU and not unten_netto(E) else P['schicht_rest_k'], on
    except Exception:
        return P['schicht_rest_k'], None

def schicht_start(E, p, t0=None, abbrand=True):
    """SCHICHT_WEICH_V1 -> (Start in kWh oder None, Text, Inhalt in kWh) wie schicht_lage; p = der Start ohne Schichtung (V130), Inhalt = der Start ohne den
    Zuschlag (<= Start). Wirft nie."""
    g, on = schicht_grenze(E); w = P['schicht_weich_k'] - P['schicht_rest_k']   # so breit ist der Uebergang
    if SCHICHT_GLEIT and SCHICHT_LAU and w > 0.0 and not unten_netto(E):   # SCHICHT_GLEIT_V1: bis Mitte und unten so warm sind wie in einem durchmischten Puffer
        try: w = max(w, 2.0 * (float(E['kurve']['oben_c']) - P['holz_t_bezug_c']) - 3.0 * holz_schicht_k(p, E['kurve'].get('tab')) - g)
        except Exception: pass   # oben unlesbar sagt schicht_lage
    s, t = schicht_lage(E, t0, abbrand, g + max(0.0, w) if SCHICHT_WEICH else None)
    if s is None or not SCHICHT_WEICH:
        return s, t, s
    try:
        kz = P['holz_kwh_je_k'] / 3.0; b = P['holz_t_bezug_c']; o = float(E['kurve']['oben_c']); d = float(E['puffer_kwh'])
        km = float(holz_grenze_jetzt(E))
        z = max(s, km + P['schicht_faktor'] * max(0.0, d - kz * (on - b))) if o >= on else s
        a = d / kz - max(0.0, o - b) - g
        a = min(1.0, a / w) if a > 0.0 else 0.0
        return a * max(p, z) + (1.0 - a) * z, t, a * max(p, s) + (1.0 - a) * s
    except Exception:
        s, t = schicht_lage(E, t0, abbrand); return s, t, s   # ohne lesbare Untergrenze wie SCHICHT_START_V1

HEISS_HUB_K = 50.0   # HEISS_OBEN_V1: um so viel waermer legt ein Feuer das Wasser von unten oben hinein (hoechstens die Hoechsttemperatur des Puffers)

def heiss_oben(E, decke):
    """HEISS_OBEN_V1 (V163): Waerme ueber der Ladetemperatur der Waermepumpe (nach Holz, Heizstab oder Solar oben im Puffer) nimmt ihr keinen Platz weg -- unten kann er
    trotzdem kalt sein. Vorher galt ein Puffer mit 65 C oben und 40 C unten als voll, und mittags ging die Sonne ins Netz. -> (diese Waerme in kWh, Puffer oben C);
    (0, None) am Referenzstandort, ohne je einen Fuehler oben und unten oder ohne lesbare Werte. Rein, wirft nie."""
    try:
        if not unten_netto(E) or not E.get('puffer_schicht') or decke <= 0.0: return 0.0, None
        kz = P['holz_kwh_je_k'] / 3.0; b = P['holz_t_bezug_c']; o = float(E['kurve']['oben_c']); u = float(E['isg_unten_c']); g = b + decke / P['holz_kwh_je_k']
        m = min(max(o, u), max(min(o, u), float(E['puffer_kwh']) / kz + 3.0 * b - o - u)); x = kz * sum(max(0.0, t - g) for t in (o, m, u))   # die Mitte aus dem Inhalt
        return (x, o) if math.isfinite(x) else (0.0, None)
    except Exception:
        return 0.0, None

# HOLZ_FAELLT_V1 (V173, 25.12.2026): solange es oben gleich heiss bleibt, sieht kein Fuehler, wie weit die heisse Schicht schon aufgebraucht ist; der Plan rechnet mit einer Annahme (SCHICHT_*).
#   Faellt es oben, geht sie zu Ende, und der gemessene Fall sagt es besser: am 25.12. war der Puffer um 16:15 leer, der Plan sagte um 13:07 noch 03:00 (nach einem kurzen Lauf der
#   Waermepumpe galten Mitte und unten wieder als mitgefuellt). Der Start reicht darum hoechstens so weit, wie es oben bei gleichem Fall je verbrauchter kWh bis zum Soll mit Reserve dauert.
#   Der Fall wird gegen Ende immer schneller, die Rechnung liegt also eher zu spaet als zu frueh. Nur wenn die Mitte nicht mehr traegt (sonst endet der Fall bei ihrer Temperatur:
#   21.12. 17:52, oben von 57 auf 40 C in zwei Stunden, danach stundenlang 40), nicht im Abbrand und nicht, solange die Waermepumpe laeuft.
#   An einem fremden Haus nicht, wenn der Fall vom Duschwasser kommen kann: der Verbrauch kennt nur dessen Stundenschnitt, ein Schub aus dem Puffer in den Boiler saehe aus wie ein
#   fast leerer Puffer (Start 59 statt 74 kWh bei 3000 l). Der gemessene Boiler verraet den Schub; ohne Fuehler und beim Kombispeicher gilt die Regel dort nicht. Rueckweg False
HOLZ_FAELLT = True
FALL_ALT_H = (0.5, 0.75, 1.25)   # der Punkt davor: mindestens, am liebsten, hoechstens so alt
FALL_MIN_K = 1.0                 # weniger ist kein Fall
FALL_BOILER_K = 0.5              # so viel waermer als am Punkt davor: der Boiler laedt aus dem Puffer


def boiler_schub(E, punkte):
    """HOLZ_FAELLT_V1 -> True: der Fall ueber diese Punkte kann vom Duschwasser kommen -- Kombispeicher, Boiler am Puffer ohne Fuehler oder von einem Punkt zum naechsten waermer."""
    if E.get('kombi_zapf_h'): return True
    b = [x[3] for x in punkte]
    return bool(E.get('ww_aus_puffer')) and (None in b or any(v - u >= FALL_BOILER_K for u, v in zip(b, b[1:])))


def oben_fall_merken(E, jetzt, alt):
    """HOLZ_FAELLT_V1 -> die Punkte [Zeit, oben C, seither verbraucht kWh, Boiler C oder None] fuer raum.json; setzt E oben_fall: K je kWh, die das Haus oben verbraucht, oder None. Wirft nie."""
    E['oben_fall'] = None
    try:
        o = float(E['kurve']['oben_c'])
        if not math.isfinite(o) or E['wf_abbrand'][0] > 0.0: return []
        r = [x for x in (alt or {}).get('oben_reihe') or [] if 0.0 <= (jetzt - parse_iso(x[0])).total_seconds() / 3600.0 <= FALL_ALT_H[2]]
        v = max(0.0, E['wf_bedarf'][0] + E['wf_steh'][0] + ww_abfluss_h(E, jetzt))
        q = r[-1][2] + v * (jetzt - parse_iso(r[-1][0])).total_seconds() / 3600.0 if r else 0.0
        b = E.get('ww_c') if not E.get('ww_ersatz') else None
        neu = [jetzt.isoformat(timespec='seconds'), round(o, 2), round(q, 3), None if b is None else round(float(b), 2)]
        alter = lambda x: (jetzt - parse_iso(x[0])).total_seconds() / 3600.0
        w = [x for x in r if alter(x) >= FALL_ALT_H[0]]
        if w:
            x = min(w, key=lambda y: abs(alter(y) - FALL_ALT_H[1]))
            if x[1] - o >= FALL_MIN_K and q - x[2] > 0.05 and not (unten_netto(E) and boiler_schub(E, r[r.index(x):] + [neu])): E['oben_fall'] = (x[1] - o) / (q - x[2])
        return r + [neu]
    except Exception:
        return []


def fall_start(E):
    """HOLZ_FAELLT_V1 -> so viele kWh hat der Puffer im Plan hoechstens (Untergrenze plus was bis zum Soll mit Reserve oben noch verbraucht wird), oder None: die Regel gilt nicht. Wirft nie."""
    try:
        f = E.get('oben_fall')
        if not HOLZ_FAELLT or not f or E.get('puffer_schicht') is False or (E.get('sg4') and E.get('verdichter')): return None
        on = schicht_grenze(E)[1]; o = float(E['kurve']['oben_c']); b = P['holz_t_bezug_c']
        if on is None or o < on: return None   # kuehler als noetig: das sagt schon die Untergrenze
        r = float(E['puffer_kwh']) / (P['holz_kwh_je_k'] / 3.0) - max(0.0, o - b)   # Mitte und unten zusammen ueber dem Bezug
        if r < SCHICHT_REST_MIN_K or b + r - min(max(0.0, float(E['isg_unten_c']) - b), 0.5 * r) >= on: return None
        return float(holz_grenze_jetzt(E)) + (o - on) / f
    except Exception:
        return None


# FUEHLER_STEHT_V1 (01.01.2027, frischer Blick 19): faellt ein Fuehler aus, zeigt Home Assistant manchmal seine letzte Zahl weiter (Batterie leer, Funk weg). Standen alle auf 50 Grad, galt der Puffer als voll,
#   die Waermepumpe blieb aus, und ein Haus fiel bei -8 Grad an einem Tag von 21 auf 15 Grad. Ging so viel Waerme ab, dass sich laengst einer haette bewegen muessen,
#   und alle zeigen noch dieselbe Zahl, zaehlen sie nicht mehr (fuehler_ruhen, puffer_schaetzer.haengen): Es gibt keinen Waermeplan, die Heizung regelt selbst (WAERME_WEG_V1), bis sich eine Zahl bewegt.
# PUFFER_BILD_V1 (31.12.2026): ein Puffer hat meist drei Fuehler oder weniger. Bis dahin zaehlte jeder ganz fuer sein Stueck: erreichte die Grenze zwischen warmem und kaltem Wasser einen Fuehler, fehlten im
#   Plan in wenigen Stunden bis zu 30 kWh, die das Haus nie verbraucht hatte, und 'Holz noetig ab' sprang um Stunden (22. bis 30.12.). Jetzt rechnet basis/puffer_schaetzer.py von Lauf zu Lauf mit, wie warm es
#   in jeder Hoehe ist, und gleicht es mit jedem Fuehler ab -- dasselbe Verfahren fuer einen, zwei, drei oder fuenf Fuehler. Daraus kommen der Inhalt und was davon warm genug fuers Haus ist.
#   Rueckweg: PUFFER_BILD = False (Dreiklang, SCHICHT_*, NUR_OBEN_* wie V186). Der Inhalt aus waermefelder.py (bestand_fuehler) zaehlt vier und fuenf Fuehler und eingetragene Hoehen auch dann.
PUFFER_BILD = True
FUEHLER_STEHT = True      # FUEHLER_STEHT_V1 (01.01.2027, frischer Blick 19): Rueckweg sed -i 's/^FUEHLER_STEHT = True/FUEHLER_STEHT = False/' verteiler_teile/v190/vt_02_wasserfall.py
BILD_LUECKE_H = 2.0       # laengere Luecke zwischen zwei Laeufen: neu anfangen, niemand weiss, was inzwischen lief
BILD_ERZEUGER_H = 1.0     # so lange gilt hoechstens weiter, was beim vorigen Lauf hineinfloss (Waermepumpe, Feuer, Sonne)
BILD_STAB = {True: 'solar', False: 'heiss'}   # so waermt ein Heizstab im Bild: mit einem Fuehler unten von unten nach oben, der zeigt, wenn es anders ist; ohne ihn oben, das ergibt nie zu viel Waerme unten
BILD_STAB_H = 2.5   # so lange, bis die Unsicherheit nach dem Heizstab zur Haelfte abgebaut ist: der ruhige Fuehler oben sagt nichts darueber, wo die Waerme liegt
BILD_ALT_MIN = 45.0       # so alt duerfen die Fuehler hoechstens sein: sie kommen mit dem Waermeplan, alle 15 min. Steht er, waeren sie eine Messung von vorhin, die jeder Lauf neu bestaetigt
BILD_KALT_K = 5.0         # so viel kaelter, als das Haus es oben braucht, kommt das Wasser zurueck. Gesetzt, wie im Kreis der Testhaeuser
BILD_RESERVE = 0.5        # so viel der Unsicherheit zieht der Plan von der Waerme ab, die fuers Haus noch reicht
BILD_UNTEN = True         # sitzt kein Fuehler unten, kommt 'unten' aus dem Bild
BILD_VERLAUF_H = 54.0     # so weit zurueck merkt er sich den Inhalt fuers Diagramm (heute und gestern)
_VT_PS = []


def puffer_rechner():
    if not _VT_PS:
        sp_ = _vt_ilu.spec_from_file_location('vt_puffer_schaetzer', os.path.join(os.path.dirname(os.path.dirname(_VT_ANLAGE_PY)), 'basis', 'puffer_schaetzer.py'))
        m_ = _vt_ilu.module_from_spec(sp_); sp_.loader.exec_module(m_); _VT_PS.append(m_)
    return _VT_PS[0]


def fuehler_haengt(eid, c):
    """FUEHLER_STEHT_V1 -> seit wann dieser Pufferfuehler auf c haengt (Zeit in s), None: er lebt. Gemerkt hat es puffer_bild() im Lauf davor. Wirft nie."""
    try:
        with open(os.path.join(OUTDIR, 'puffer_bild.json')) as fh_: return puffer_rechner().haengt_seit(json.load(fh_), eid, c) if FUEHLER_STEHT else None
    except Exception: return None


def puffer_fuehler_jetzt(ha, wpl, stand, jetzt):
    """PUFFER_BILD_V1 -> (Fuehler [[Hoehe, C], ...], True = hier und jetzt selbst gelesen). Sie kommen mit dem Waermeplan. Steht er laenger als BILD_ALT_MIN, liest der Verteiler dieselben Sensoren selbst:
    ein Haus ohne eigenen Sensor fuer den Inhalt rechnete sonst stundenlang mit dem vollen Puffer von vorhin. Was nichts liefert oder nicht stimmen kann, zaehlt nicht mit. Wirft nie.
    An dritter Stelle die Sensoren zu den Fuehlern, in derselben Reihe (None: nicht bekannt). FUEHLER_STEHT_V1: wer haengt, zaehlt nicht mit."""
    F = wpl.get('puffer_fuehler'); von = wpl.get('puffer_fuehler_von')
    if F and isinstance(von, list) and len(von) == len(F):
        X = [(x, e) for x, e in zip(F, von) if fuehler_haengt(e, x[1]) is None]; F, von = [x for x, _e in X], [e for _x, e in X]
    else: von = None
    try:
        if stand is not None and abs((jetzt - stand).total_seconds()) <= (BILD_ALT_MIN - 5.0) * 60.0: return F, False, von   # fuenf Minuten vor puffer_bild(): das fragt mit einer etwas spaeteren Uhr
        L, LV = [], []
        for (h, _c), e in zip(wpl.get('puffer_fuehler') or [], wpl.get('puffer_fuehler_von') or []):
            try: c = float(ha.state(e)['state'])
            except Exception: continue
            if WASSER_NULL_C <= c < 120.0 and fuehler_haengt(e, c) is None and (not L or c <= max(x[1] for x in L) + 15.0): L.append([h, c]); LV.append(e)   # so viel waermer als alles darueber wird Wasser unten nie (norm.UNTEN_K)
        if L: return L, True, LV
    except Exception: pass
    return F, False, von


def stab_kw(ha, E):
    """PUFFER_BILD_V1 -> kW, die der Heizstab gerade abgibt (gemessen), 0.0: er ist aus, oder es gibt keinen; None: niemand misst ihn. Gefragt wird er nur, wo es zaehlt: sitzt er
    im Puffer, oder laedt die Waermepumpe den Boiler (ww_geheizt); sonst 0.0. Wirft nie."""
    k_ = E.get('ww_kette') or {}
    if 'heizstab' in (E.get('dinge_null') or ()) or 'puffer' not in k_.get('heizstab', ()) and k_.get('waermepumpe', ('puffer',))[0] != 'warmwasser': return 0.0
    try:
        e = ent_o('heizstab.w')
        if not e: return None
        z = ha.state(e); w = float(z['state']) * (1000.0 if (z.get('attributes') or {}).get('unit_of_measurement') == 'kW' else 1.0); return None if not w < 50000.0 else w / 1000.0 if w >= 50.0 else 0.0
    except Exception: return None


def stab_puffer(E):
    """PUFFER_BILD_V1 -> kW, die ein Heizstab im Puffer gerade abgibt; 0.0 ohne ihn, ohne Messwert oder wenn er im Warmwasser sitzt"""
    return E.get('stab_kw') or 0.0 if (E.get('ww_kette') or {}).get('heizstab') == ('puffer',) else 0.0


def bild_fluesse(E, jetzt):
    """was jetzt im Puffer fliesst -> {'aus' (Haus und Duschwasser), 'wp', 'heiss' (Holz), 'solar', 'steh'} in kW, wie in raum_fortschreiben. 'solar' ist brutto, wo der
    Waermeplan es kennt ('brutto': True); den Tagesabschlag fuers Duschwasser zieht bild_solar ab (PLATZ_SOLAR_V1: netto steht im ersten Viertel fast immer 0)"""
    n = 0
    if E.get('puffer_fuehler_live'): n = min(47, max(0, int((jetzt - E['wf_zeiten'][0]).total_seconds() // 3600)))   # der Waermeplan steht: seine Stunde fuer jetzt, sonst brennte sein Feuer von vorhin weiter
    ab = max(0.0, E['wf_abbrand'][n]); q = E['wf_bedarf'][n]
    if HOLZ_BRUTTO: q -= min(q, P['holz_haus_kwh_h'] or 1e9) * min(1.0, ab / P['holz_ladung_kwh_h'])   # im Abbrand deckt das Holz das Haus, abbrand_kwh ist der Rest
    wp = min(wp_pel_kw(E['isg_unten_c']) * wp_cop(E['isg_unten_c'], E['guetegrad'], _tq_jetzt(E, jetzt)), paar(E, 'plan')['pth_kw']) if E['sg4'] and E['verdichter'] else 0.0
    return {'aus': max(0.0, q + (0.0 if im_urlaub(E, jetzt) else ww_abfluss_h(E, jetzt))), 'wp': wp, 'heiss': ab, 'solar': max(0.0, (E.get('wf_solar_brutto') or E['wf_solar'])[n]), 'brutto': bool(E.get('wf_solar_brutto')), 'steh': max(0.0, E['wf_steh'][n]), 'stab': max(0.0, E.get('stab_puffer_kw') or 0.0)}


def bild_solar(alt, dt_h, heute):
    """-> (kW Sonne, die seit dem vorigen Lauf in den Puffer gingen, Rest des Tagesabschlags kWh): von der Brutto-Waerme geht erst der Abschlag des Kalendertags ab, wie in raum_fortschreiben"""
    ab = P['solar_abschlag_kwh_tag']
    if not alt: return 0.0, ab
    if alt.get('abschlag_tag') == heute: ab = min(ab, max(0.0, float(alt.get('abschlag_rest', ab))))
    kw = max(0.0, float(alt['fluss']['solar'])); dt_ = min(dt_h, BILD_ERZEUGER_H)
    if not alt['fluss'].get('brutto') or dt_ <= 0.0: return kw, ab
    weg = min(ab, kw * dt_); return kw - weg / dt_, ab - weg


def puffer_ungeheizt(E):
    """FUEHLER_STEHT_V1 -> ist sicher, dass jetzt nichts den Puffer waermt? Haelt ihn eine Therme, Fernwaerme oder die Waermepumpe nach ihrem eigenen Regler warm, stehen auch gute Fuehler still. Ihr Kontakt
    sagt das nicht allein (viele heizen auch ohne ihn), ebenso wenig eine Meldung, die fehlt. Feuer, Sonne und Heizstab stehen in den Waermemengen (fuehler_ruhen), ausser niemand misst den Stab. Rein."""
    return not (E.get('stab_kw', 0.0) is None and 'puffer' in (E.get('ww_kette') or {}).get('heizstab', ())) and not (E.get('sg4') or E.get('verdichter') or E.get('wp_meldung_tot')) and 'puffer' not in (E.get('nachgeheizt') or {}) and not (wp_heizt_selbst(E) and not ent_o('wp.verdichter'))


RUHE_RAUM_K = 1.5          # so viel kuehler muss der kaelteste Raum sein als beim letzten Heizen


def haus_zieht(E, jetzt, frost_c, raum_ab):
    """FUEHLER_STEHT_V1 -> holt das Haus nach der laengsten Heizpause sicher Waerme aus dem Puffer? Nur im Frost und wenn jemand da ist. Kennt die App die Raumtemperatur, muss es drinnen auch kuehler
    geworden sein (raum_ab: als zuletzt etwas heizte): Waermt ein Ofen oder die Klimaanlage, bleibt es warm, und der Puffer steht zu Recht. Kuehlt ein Zimmer neben dem Ofen trotzdem aus, sieht das
    aus wie ein haengender Fuehler: Dann plant die App die Heizung nicht, bis sich eine Zahl bewegt, und sie regelt selbst. Rein."""
    ta = (E.get('wf_t_aussen') or [None])[0]; r = E.get('raum_c')
    return ta is not None and ta < frost_c and not im_urlaub(E, jetzt) and (r is None or raum_ab is None or r <= raum_ab - RUHE_RAUM_K)


def fuehler_ruhen(E, S, alt, jetzt, dt_h, fl, k, on):
    """FUEHLER_STEHT_V1 -> fuers Merkblatt puffer_bild.json: ruht {Sensor: was S.ruhen zaehlt}, steht {Sensor: [C, seit]} der haengenden, still (heizt gerade sicher nichts?), raum_ab. Ab dem naechsten
    Lauf zaehlt ein haengender nicht mit, solange er dieselbe Zahl zeigt: fuehler_haengt() fragt hier, wer die Fuehler liest (vt_01 und waermefelder.py). fl = {'ab', 'zu'} kW seit dem vorigen Lauf,
    None: nicht bekannt. Wirft nie."""
    try:
        F, von = E.get('puffer_fuehler') or [], E.get('puffer_fuehler_von') or []
        if not FUEHLER_STEHT or len(F) != len(von): return {}
        H = {n: float(h) for n, (h, _c) in zip(von, F)}; C = {n: float(c) for n, (_h, c) in zip(von, F)}; w = ent_o('wp.puffer_c')
        if w and w not in H and E.get('isg_unten_c') is not None and not E.get('fuehler_tot'): H[w], C[w] = S.HOEHE['unten'], float(E['isg_unten_c'])
        um = jetzt.timestamp(); alt = alt or {}; still = puffer_ungeheizt(E); ruhig = bool(alt.get('still')) and still and fl is not None and fl['zu'] <= 0.0
        raum_ab = alt.get('raum_ab') if ruhig and alt.get('raum_ab') is not None else E.get('raum_c')
        R = S.ruhen(alt.get('ruht') or {}, list(C.items()), um, dt_h, fl['ab'] if fl else 0.0, ruhig, haus_zieht(E, jetzt, S.RUHE_FROST_C, raum_ab), k)
        tot = {n: x for n, x in (alt.get('steht') or {}).items() if n not in C}; tot.update((n, x[:2]) for n, x in R.items() if S.haengen(R, H, um, k, on - BILD_KALT_K, on))
        return {'ruht': R, 'steht': tot, 'still': still, 'raum_ab': raum_ab}
    except Exception: return {}


def puffer_bild(E, jetzt, pfad, schreiben):
    """PUFFER_BILD_V1: setzt E['puffer_bild'] (Zustand des Schaetzers), dazu puffer_kwh = Inhalt daraus (die Fuehler allein: puffer_roh_kwh) -> {'status', ...} fuer die Ausgabe. Ohne Puffer, ohne lesbaren
    Fuehler oder bei einem Fehler bleibt alles, wie die Fuehler es sagen. Wirft nie."""
    E['puffer_bild'] = None
    try:
        F = [(float(h), float(c)) for h, c in E.get('puffer_fuehler') or []]
        if not PUFFER_BILD or not F or E.get('ohne_waermespeicher'): return {'status': 'aus'}
        if not all(0.0 <= h <= 1.0 and -10.0 < c < 130.0 for h, c in F): raise ValueError('ein Fuehler ohne brauchbaren Wert')
        alt_min = None if E.get('wf_stand') is None else (jetzt - E['wf_stand']).total_seconds() / 60.0
        steht = alt_min is None or not -BILD_ALT_MIN <= alt_min <= BILD_ALT_MIN
        if steht and not E.get('puffer_fuehler_live'): return {'status': 'aus: die Fuehler im Waermeplan sind %s' % ('ohne Zeit' if alt_min is None else '%.0f min alt' % alt_min)}   # sie waren auch selbst nicht zu lesen (puffer_fuehler_jetzt): der Plan rechnet wie ohne Bild. Den stehenden Waermeplan meldet der Waechter
        S = puffer_rechner(); k = P['holz_kwh_je_k']; on = schicht_grenze(E)[1]
        if on is None: return {'status': 'aus: keine Untergrenze'}
        try: alt = json.load(open(pfad)); dt_h = (jetzt - parse_iso(alt['stand'])).total_seconds() / 3600.0; Z = S.gelesen(alt['bild']); fl = {k_: float(alt['fluss'][k_]) for k_ in ('aus', 'wp', 'heiss', 'solar', 'steh')}; fl['stab'] = float(alt['fluss'].get('stab', 0.0)); alt['kwh_je_k'] = float(alt['kwh_je_k']); alt['abschlag_rest'] = float(alt.get('abschlag_rest', 0.0)); alt['stab_lage'] = float(alt.get('stab_lage') or 0.0)
        except Exception: alt = Z = fl = None; dt_h = 0.0
        if alt and (abs(alt['kwh_je_k'] - k) > 0.01 or not -0.05 < dt_h <= BILD_LUECKE_H): Z = None
        dt_h = max(0.0, dt_h); s_lage = 0.0; heute = jetzt.date().isoformat(); so, ab_rest = bild_solar(alt if Z is not None else None, dt_h, heute); an = min(1.0, BILD_ERZEUGER_H / dt_h) if dt_h > 0.0 else 1.0
        ruht = fuehler_ruhen(E, S, alt, jetzt, dt_h, {'ab': fl['aus'] + fl['steh'], 'zu': fl['wp'] + fl['heiss'] + so + fl['stab']} if fl and Z is not None else None, k, on)
        if Z is not None:
            tief = max(h for h, _c in F) >= 0.6; lage = Z['lage']
            wp = max(0.0, fl['wp'] - boiler_nahm(E, jetzt, alt, dt_h)); L = [(an * wp, 'wp', E['ziel_c'] + E.get('ziel_mehr_k', 0.0) + 5.0), (an * fl['heiss'], 'heiss', puffer_max_c(E)), (an * so, 'solar', puffer_max_c(E))] + ([(an * fl['stab'], BILD_STAB[tief], puffer_max_c(E))] if fl['stab'] > 0.0 else [])   # der Heizstab waermt wie die Sonne von unten nach oben
            Z = S.weiter(Z, F, dt_h, k, fl['aus'], L, on - BILD_KALT_K, fl['steh'])
            if not tief: s_lage = min(S.LAGE_MAX, max(0.0, alt['stab_lage'])) * 0.5 ** (dt_h / BILD_STAB_H); Z['lage'] = max(Z['lage'], s_lage)
            if fl['stab'] > 0.0 and not tief:   # wo der Heizstab sitzt, weiss die App nicht, und kein Fuehler unten zeigt es: die Unsicherheit waechst mit seiner Waerme, statt am Fuehler oben zu schrumpfen
                s_lage = Z['lage'] = min(S.LAGE_MAX, max(Z['lage'], lage + 0.5 * an * fl['stab'] * dt_h / (k * max(10.0, Z['t'][0] - Z['rl']))))
        else: Z = S.start(F, on - BILD_KALT_K)
        x = S.inhalt(Z, k, P['holz_t_bezug_c']); u = S.unsicher(Z, k)
        if not (math.isfinite(x) and math.isfinite(u)): raise ValueError('keine Zahl')
        try: vl = [[int(a), round(float(b), 1)] for a, b in (alt or {}).get('verlauf') or [] if 0 < jetzt.timestamp() - a <= BILD_VERLAUF_H * 3600.0]
        except Exception: vl = []
        vl.append([int(jetzt.timestamp()), round(x, 1)]); neu = {'puffer_roh_kwh': E['puffer_kwh'], 'puffer_kwh': x, 'puffer_bild': Z, 'puffer_verlauf': vl}; neu_p = {}; info = {'status': 'OK', 'kwh': round(x, 1), 'unsicher_kwh': round(u, 1), 'fuehler': len(F)}
        if BILD_UNTEN and unten_netto(E) and max(h for h, _c in F) < 0.6 and (wp_fuehler_lage() != 'unten' or E.get('fuehler_tot')):   # kein Fuehler unten, auch kein eigener der Waermepumpe (oder er liefert nichts): der Plan nimmt fuer 'unten', was der Schaetzer dort sieht, nicht den Fuehler weiter oben (EIN_FUEHLER_V1, NUR_OBEN_V1)
            neu.update(isg_unten_c=S.temperatur(Z, S.HOEHE['unten']), puffer_schicht=True)
            alt_p = {k_: P[k_] for k_ in ('stopp_unten_k', 'start_unten_k', 'rl_c')}; P.update(stopp_unten_k=STOPP_FREMD_K, start_unten_k=STOPP_FREMD_K + START_FREMD_K)   # erst die Abstaende: aus ihnen kommt die Schranke, aus ihr der Ruecklauf
            try: neu_p = {'stopp_unten_k': P['stopp_unten_k'], 'start_unten_k': P['start_unten_k'], 'rl_c': min(_P_CODE['rl_c'], unten_grenzen(E)[1] - _START_RUECKLAUF_K)}
            finally: P.update(alt_p)
        if schreiben:
            try:
                tmp = pfad + '.neu'; merk = {'stand': jetzt.isoformat(timespec='seconds'), 'kwh_je_k': k, 'bild': S.zum_merken(Z), 'fluss': bild_fluesse(E, jetzt), 'ww_c': E.get('ww_c'), 'verlauf': vl, 'abschlag_tag': heute, 'abschlag_rest': round(ab_rest, 3), 'stab_lage': round(s_lage, 4), **ruht}
                with open(tmp, 'w') as f_: json.dump(merk, f_)
                os.replace(tmp, pfad)
            except Exception as e: info['merken'] = ('FEHLER: nicht gemerkt, der naechste Lauf faengt neu an (%s)' % e)[:120]   # dieser Lauf rechnet trotzdem mit dem Bild
        E.update(neu); P.update(neu_p); return info   # erst hier: ein Fehler davor laesst nichts halb Gesetztes zurueck
    except Exception as e:
        return {'status': ('FEHLER: %s' % e)[:120]}


def bild_oben(E):
    """PUFFER_BILD_V1 -> so warm ist der Puffer oben (C), wo dort kein Fuehler sitzt; None: ohne Bild. Wirft nie."""
    try: return puffer_rechner().temperatur(E['puffer_bild'], puffer_rechner().HOEHE['oben']) if E.get('puffer_bild') else None
    except Exception: return None


def schichten_jetzt(E, oben_c, p0):
    """PUFFER_BILD_V1 -> die Schichten, mit denen die Vorschau des Warmwassers startet (von oben nach unten in C, im Mittel p0 kWh ueber dem Bezug): aus dem Bild, ohne Bild aus den drei Fuehlern (PUFFER_SCHICHTEN_V1). Wirft nie."""
    try:
        if E.get('puffer_bild'):
            t = E['puffer_bild']['t']; n = PUFFER_SCHICHTEN; m = P['holz_t_bezug_c'] + max(0.0, p0) / P['holz_kwh_je_k']; g = [int(round(k * len(t) / n)) for k in range(n + 1)]
            return puffer_schichten_mittel([max(m, oben_c)] + [min(max(m, oben_c), sum(t[g[k]:g[k + 1]]) / (g[k + 1] - g[k])) for k in range(1, n)], m)
    except Exception: pass
    kv = E.get('kurve') if isinstance(E.get('kurve'), dict) else {}
    return puffer_schichten_start(oben_c, kv.get('mitte_c'), E.get('isg_unten_c'), p0)


def bild_attr(E):
    """PUFFER_BILD_V1: das Feld puffer_bild fuer die Seite (nur Plan-Datei, Leser zeitstrahl.py) -> {'kwh', 'unsicher_kwh', 'schichten' (acht, von oben nach unten in C), 'fuehler' (Zahl), 'verlauf' [[Zeit, kWh]]} oder None. Wirft nie."""
    try:
        Z = E.get('puffer_bild')
        if not Z: return None
        S = puffer_rechner(); i = E['puffer_bild_info']
        return {'kwh': i['kwh'], 'grenze_kwh': round(float(holz_grenze_jetzt(E)), 1), 'unsicher_kwh': i['unsicher_kwh'], 'fuehler': i['fuehler'], 'schichten': [round(S.temperatur(Z, (n + 0.5) / 8.0), 1) for n in range(8)], 'verlauf': E.get('puffer_verlauf') or []}
    except Exception:
        return None


def bild_start(E):
    """PUFFER_BILD_V1 -> der Start des Plans in kWh: Untergrenze plus was oben noch warm genug fuers Haus ist, abzueglich eines Teils der Unsicherheit; None: ohne Bild. Wirft nie."""
    try:
        Z = E.get('puffer_bild')
        if not Z: return None
        S = puffer_rechner(); k = P['holz_kwh_je_k']; on = schicht_grenze(E)[1]; w = S.nutzbar(Z, k, on, min(h for h, _c in E['puffer_fuehler']), on - BILD_KALT_K)
        km = float(holz_grenze_jetzt(E)); return km + max(0.0, w - BILD_RESERVE * S.unsicher(Z, k)) if w > 0.0 else min(km, E['puffer_kwh'])   # oben zu kuehl: mehr als die Untergrenze ist nie darin
    except Exception:
        return None


def puffer_start(E, decke, raum, t0, zuschlag=False):
    """SCHICHT_START_V1: der Puffer, mit dem der Plan startet -- V130 max(Decke - Platz, Dreiklang), ohne Platz der Dreiklang; bei Schichtung
    hoechstens schicht_kwh, mit SCHICHT_WEICH_V1 dazu der Zuschlag, solange oben reicht. Eine Formel fuer _plane_kern und raum_fortschreiben.
    zuschlag=True: (Start, der Teil davon, der keine Waerme im Puffer ist)."""
    b_ = bild_start(E)   # PUFFER_BILD_V1
    if b_ is not None:
        f = fall_start(E); x = b_ if f is None else min(b_, f)
        return (x, x - min(x, E['puffer_kwh'])) if zuschlag else x
    p = max(decke - raum, E['puffer_kwh']) if raum is not None else E['puffer_kwh']
    s, _t, c = schicht_start(E, p, t0)
    x = min(p, s) if s is not None else p
    f = fall_start(E)   # HOLZ_FAELLT_V1
    if f is not None: x = min(x, f)
    return (x, x - min(x, c) if s is not None else 0.0) if zuschlag else x

STUFENLOS_LAUF_H = 1.0   # WP_STUFENLOS_V1 (V163): so lange soll eine stufenlose Waermepumpe noch laufen koennen, bevor der Speicher voll ist
STUFENLOS_KNAPP_H = 2.0   # WP_STUFENLOS_V1 (V163): liegt im Speicher weniger, als das Haus in dieser Zeit braucht, fehlt Waerme: dann so stark wie Sonne und freier Akku hergeben, nicht so sparsam wie moeglich
WW_KALT_LUECKE_H = 2.0   # WW_KALT_SEIT_V1: fehlten dazwischen laenger die Laeufe, weiss niemand, ob das Duschwasser die ganze Zeit zu kalt war

def holz_boiler(E, k_):
    """HOLZ_BOILER_V1 (V163): heizt nur der Holzkessel den Warmwasserspeicher (nicht die Waermepumpe, nicht der Puffer; ein Heizstab aus der Sonne darf daneben stehen)? Dann ruft zu kaltes
    Duschwasser im Plan eine Ladung Holz. Vorher sagte nur das Signal 'Holz noetig', im Plan stand keine Ladung, und niemand wusste, wann. Nur mit lesbarem Fuehler am
    Speicher (eine angenommene Temperatur ruft kein Holz) und nicht am Referenzstandort. k_ = ww_kern(E, q). Rein."""
    return unten_netto(E) and k_['holz_ww'] and not k_['wp_ww'] and not k_['aus_puffer'] and P['holz_ladung_max'] > 0 and E.get('ww_c') is not None and not E.get('ww_ersatz')

def ww_kalt_seit(alt, jetzt):
    """WW_KALT_SEIT_V1: seit wann ist das Duschwasser zu kalt? Der Merker des vorigen Laufs (alt, raum.json), wenn er lesbar ist, nicht in der Zukunft liegt und
    der vorige Lauf hoechstens WW_KALT_LUECKE_H her ist, sonst jetzt. -> ISO-Text. Wirft nie."""
    try:
        t = parse_iso(alt['ww_kalt_seit']); h = (jetzt.timestamp() - parse_iso(alt['stand']).timestamp()) / 3600.0   # echte Zeit, nicht die Wanduhr (Zeitumstellung)
        if t.timestamp() <= jetzt.timestamp() and 0.0 <= h <= WW_KALT_LUECKE_H: return alt['ww_kalt_seit']
    except Exception: pass
    return iso(jetzt)

def schicht_attr(E, out):
    """SCHICHT_START_V1: das Attribut schicht -> None (die Regel greift nicht: das Attribut fehlt, Ausgabe wie V130) oder
    {'status': 'Schichtung: Start x statt y kWh (...)', 'schicht_kwh': x} bzw. {'status': 'Schichtung ungeprueft: ...' | 'Abbrand laeuft ...'}. Wirft nie."""
    if E.get('puffer_bild'): return None   # PUFFER_BILD_V1: Feld puffer_bild sagt es
    try:
        r0 = out.get('raum0'); p = max(out['decke'] - r0, E['puffer_kwh']) if r0 is not None else E['puffer_kwh']
        s, t, _c = schicht_start(E, p, out['q'][0])
        if s is None:
            if t.startswith('Abbrand laeuft'):   # nur, wo die Regel sonst gegriffen haette
                s2 = schicht_start(E, p, abbrand=False)[0]
                return {'status': t} if s2 is not None and s2 < p else None
            return {'status': t} if t.startswith('Schichtung ungeprueft') else None
        if s >= p:
            return None
        return {'status': ('Schichtung: Start %.1f statt %.1f kWh (%s, oben zaehlt %g)' % (s, p, t, P['schicht_faktor']))[:140], 'schicht_kwh': round(s, 1)}
    except Exception as e:
        return {'status': ('Schichtung ungeprueft: %s' % e)[:100]}

# ---------------- KERN_SCHNELL_V1 (28.12.2026): der Kern beginnt dort, wo sich ein Plan vom vorigen unterscheidet ----------------
# Die Suche fragt den Kern an einem Haus mit Waermepumpe und Puffer ueber tausendmal, und fast immer ist nur ein Wunsch oder ein Pflicht-Lauf irgendwo in den 48 Stunden anders. Bis dahin rechnete er
# jedes Mal dasselbe. Jetzt merkt er sich die letzten Laeufe mit dem Stand vor jedem Viertel (_Spur) und geht vom Viertel des ersten Unterschieds weiter: dieselben Ausdruecke in derselben Reihenfolge,
# also dieselben Zahlen. Es gilt nur, solange der Vorbereitungsspeicher _VB lebt (optimiere), und nur zwischen Laeufen mit denselben Eingaben (E und P Eintrag fuer Eintrag dasselbe Objekt).
# Anders sein duerfen allein: der Wunsch (zaehlt nur in Vierteln, in denen der Kern ihn wirklich fragt), die Pflicht-Viertel (samt floor_wp, das an ihnen haengt), ww_klein und die Marken 'bis hier
# versorgt' (netz_ab ...: groesser heisst nur, dass eine Luecke spaeter gemeldet wird; bis zur ersten Meldung ist alles gleich). Der zweite Durchgang (Drossel) beginnt, wo sie zum ersten Mal greift.
# WER IN DER SCHLEIFE EINE VARIABLE UEBER VIERTEL HINWEG BRAUCHT, nimmt sie in den Stand auf (_st.append und das Auspacken davor): der Selbsttest 'KERN_SCHNELL_V1' liest das am Syntaxbaum nach.
# Rueckweg: KERN_SCHNELL = False (vt_01).
from operator import is_ as _ist
SPUR_MAX = 24            # so viele Laeufe merkt er sich je Eingabe (rund 0,1 MB je Lauf; 20 bis 200 gemessen, mehr bringt nichts)
SPUR_EINGABEN = 6        # ... und so viele Eingaben (Szenarien, Ansage)
_SPUR_OHNE = frozenset(('_bedarf_vor_urlaub', '_uruhe_q', 'tib_hinweis'))   # die setzt der Kern selbst, die Schleife liest sie nicht

_SPUR_LI, _SPUR_KA = 30, 24   # Platz von _luecke_i und _wwb im Stand

class _Spur:
    """ein Durchgang des Kerns: st[i] = der Stand vor Viertel i (st[N] am Ende), R und felder = was er je Viertel schrieb"""
    __slots__ = ('st', 'R', 'felder', 'neb', 'selbst', 'wwl', 'frag', 'wirk', 'vier', 'pk', 'luecke', 'kalt')

def _spur_eingabe(E, jetzt):
    """-> {'lauf': [...]} fuer genau diese Eingaben (Eintrag fuer Eintrag dasselbe Objekt in E und P), neu oder gemerkt"""
    f = [k for k in E if k not in _SPUR_OHNE]; f += [E[k] for k in f]; f += P.values(); L = _VB.setdefault('_spur', [])
    for e in L:
        if e['jetzt'] == jetzt and len(e['f']) == len(f) and all(map(_ist, e['f'], f)): return e
    e = {'jetzt': jetzt, 'f': f, 'lauf': [], 'teil': {}}; L.insert(0, e); del L[SPUR_EINGABEN:]
    return e

def _spur_teil(sp, key, f):
    """ein Teil der Vorbereitung, der fuer dieselben Eingaben und denselben key immer gleich ist: einmal rechnen. Wer ihn aendert, nimmt eine Kopie"""
    if sp is None: return f()
    if key not in sp['teil']: sp['teil'][key] = f()
    return sp['teil'][key]

def _bits(ks):
    x = 0
    for k in ks: x |= 1 << k
    return x

def _erstes_bit(x): return (x & -x).bit_length() - 1 if x else N

def _spur_ab(a, d, mn):
    """KERN_SCHNELL_V1: a, d = Kennung zweier Laeufe derselben Eingabe (alt, neu) -> (erstes Viertel, das anders sein kann, ohne den Wunsch; Marken gleich?) oder None. Rein."""
    if a['fest'] != d['fest']: return None
    gleich = a['marken'] == d['marken']
    if not gleich and any(y < x for x, y in zip(a['marken'], d['marken'])): return None
    j = _erstes_bit(a['klein'] ^ d['klein']); x = a['pf'] ^ d['pf']
    if x:
        k = z = _erstes_bit(x); pf = d['pf']
        while k > 0 and z - k < mn and pf >> (k - 1) & 1: k -= 1   # der Kern fragt, wie lang der Pflicht-Lauf ab hier noch ist
        j = min(j, k)
        if a['floor_wp'] != d['floor_wp']: j = min(j, max(0, next(i for i in range(N) if a['floor_wp'][i] != d['floor_wp'][i]) - mn + 1))   # minlauf_bedarf sieht einen Mindestlauf voraus
    return j, gleich

def _spur_bis(s, j, gleich, wx, spar):
    """bis wohin gilt der Durchgang s, wenn sonst bis Viertel j alles gleich ist? wx = Wuensche, die sich unterscheiden (Bits); spar: es zaehlt nur, wo der Wunsch gewirkt hat, sonst auch, wo er im Text steht"""
    j = min(j, _erstes_bit(wx & (s.wirk if spar else s.frag)))
    return j if gleich else min(j, s.luecke, s.kalt)

def _spur_drossel(s, dr, j):
    """der Durchgang s mit den Drosseln dr -> erstes Viertel <= j, in dem Schritt 4 anders laedt; dr.w traegt danach genau die Werte davor"""
    for i, so, x, a, xn, g in s.vier:
        if i >= j: break
        kq = dr.kappe(i, so); gn = kq is not None and x > kq - a
        if gn != g or gn and max(0.0, kq - a) != xn: j = i; break
    for k in range(j, N): dr.w[k] = None
    return j

def _plane_kern(E, jetzt=None, wunsch=None, wp_fix=None, ladungen=None, pflicht=None, netz_an=False, netz_ab=-1, netz_ib=None, urlaub=None, ww_ab=-1, ww_klein=(), netz_abw=None, netz_ibw=None, nur_ww=()):
    """V8: wunsch=None -> die Regel (erste passende Viertelstunde, wie V7). wunsch = Liste 0/1 je Viertel -> der Optimierer
    schlaegt vor, die Regeln entscheiden weiter: Decke, Startrahmen kWh, Startschranke UNTEN, Pause, Mindestlauf, kein Netz,
    Tier 2 nur ueber dem Floor und nur, was der Haushalt bis zum naechsten Vollstand nicht braucht (Betreiber 23.09.:
    "wp vor akku wo sicher der haushalt versorgt werden kann")."""
    t_start = time.time()
    jetzt = jetzt or now_tz()
    _sp = _spur_eingabe(E, jetzt) if KERN_SCHNELL and _VB is not None and wp_fix is None else None   # KERN_SCHNELL_V1
    _sk = netz_an, None if urlaub is None else tuple(urlaub.items())
    q = raster(floor_q(jetzt))
    pv_kwh, fehl_pv = stunde_zu_viertel(E['plan_zeiten'], [w / 1000.0 for w in E['plan_pv_w']], q, 'pv_w', teilen=4.0)
    pv_roh_kwh = None   # PV_FAKTOR_V1: die rohe Prognose je Viertel -- Tier-2-Band (roh x min(f, Band)) und tage.pv_roh
    if E.get('plan_pv_w_roh') is not None:
        pv_roh_kwh, _ = stunde_zu_viertel(E['plan_zeiten'], [w / 1000.0 for w in E['plan_pv_w_roh']], q, 'pv_w_roh', teilen=4.0)
    else:
        pv_roh_kwh = pv_kwh
    pv_vor_kwh = [max(_r, _p) for _r, _p in zip(pv_roh_kwh, pv_kwh)] if SONNE_JETZT and waermeplaner_fremd(dict(E, _wp_wunsch=None)) is None else pv_roh_kwh   # SONNE_JETZT_V1: worauf das Band p25 fuer die Reserve des Haushalts wirkt
    _pp = paar(E, 'plan'); _mn = _pp['min_lauf_viertel']   # PAAR_KERN_V1 (V117): Mindestlauf, Pause, Startrahmen, Decke und Waerme-Decke des Paars plan (vt_01 paar)
    pth_q = _pp['pth_kw'] * DT_H   # PTH_DECKE_V1
    last_kwh, _ = stunde_zu_viertel(E['plan_zeiten'], [w / 1000.0 for w in E['plan_last_w']], q, 'last_w', teilen=4.0)
    _uhaus = None   # URLAUB_HAUS_V1: [ab dem echten Beginn, Ankunft) Haushalt = Grundlast, keine Geraete-Reserve
    if urlaub is not None:
        _uh1 = max(0, min(N, int(urlaub['iq']))); _uh0 = max(0, min(_uh1, int(urlaub.get('hq', 0))))
        _ugl, _uglg = urlaub_grundlast(E)
        _uhaus = {'ab_q': _uh0, 'bis_q': _uh1, 'kw': _ugl, 'grund': _uglg, 'weg_kwh': 0.0}
        if _ugl is not None and _uh1 > _uh0:
            _gq = _ugl * DT_H; _w0 = sum(last_kwh[_uh0:_uh1])
            last_kwh = [min(x, _gq) if _uh0 <= k < _uh1 else x for k, x in enumerate(last_kwh)]
            _uhaus['weg_kwh'] = _w0 - sum(last_kwh[_uh0:_uh1])
    zus = E.get('zusatz_last') or {}   # V19 SAUNA_A_V1: angemeldete Geraete ausserhalb der Grundlast, {Viertelanfang epoch: kWh}
    if zus:
        _qe = _q_epochen(q); last_kwh = [x + zus.get(_qe[i], 0.0) for i, x in enumerate(last_kwh)]   # PLAN_SCHNELL_V1
    erw = E.get('erwartet_last') or {}   # V26 HAUSHALT_V1: erwartete Geraete (Reserve), {Viertelanfang epoch: kWh}
    erw_q = [erw.get(_e, 0.0) for _e in _q_epochen(q)]   # PLAN_SCHNELL_V1
    if _uhaus is not None and _uhaus['kw'] is not None and erw:   # URLAUB_HAUS_V1: im Urlaub keine Reserve fuer erwartete Geraete
        _uhaus['weg_kwh'] += sum(erw_q[_uhaus['ab_q']:_uhaus['bis_q']])
        erw_q = [0.0 if _uhaus['ab_q'] <= k < _uhaus['bis_q'] else x for k, x in enumerate(erw_q)]
    if erw:
        last_kwh = [x + erw_q[i] for i, x in enumerate(last_kwh)]
    live = E.get('live_last') or {}   # LAST_LIVE_V1: fester Zuschlag aus live_zuschlag() (einmal je Lauf)
    live_q = [live.get(_e, 0.0) for _e in _q_epochen(q)]   # PLAN_SCHNELL_V1
    if live:
        last_kwh = [x + live_q[i] for i, x in enumerate(last_kwh)]
    live_info = E.get('live_info') or {'status': E.get('live_status') or 'nicht gelesen'}
    bedarf, fehl_wf = stunde_zu_viertel(E['wf_zeiten'], E['wf_bedarf'], q, 'waermebedarf_kwh', teilen=4.0)
    steh, _ = stunde_zu_viertel(E['wf_zeiten'], E['wf_steh'], q, 'stehverlust_kwh', teilen=4.0)
    solar, _ = stunde_zu_viertel(E['wf_zeiten'], E.get('wf_solar_plan') or E['wf_solar'], q, 'solar_kwh', teilen=4.0)   # SOLAR_PLAN_V1
    abbrand, _ = stunde_zu_viertel(E['wf_zeiten'], E['wf_abbrand'], q, 'abbrand_kwh', teilen=4.0)
    _uvq = max(0, min(N, int(urlaub['vq']))) if urlaub is not None else 0   # URLAUB_V1: die Absenk-Viertel [_uaq, _uvq) (vor dem Vorheizen); ohne Urlaub leer = wie V74
    _uaq = max(0, min(_uvq, int(urlaub.get('aq', 0)))) if urlaub is not None else 0   # URLAUB_V1: das erste Absenk-Viertel ('Urlaub ab' - Auslauf)
    _ugap = urlaub.get('gap') if urlaub is not None else None   # URLAUB_V1: [Holz-aus-Frist, Absenken) -- eine versorgte Strecke loest dort wieder aus (Holz)
    _uiq = max(0, min(N, int(urlaub['iq']))) if urlaub is not None else 0   # URLAUB_V1: das erste Viertel ab der Ankunft
    _udq = min(_uiq, max(0, int(urlaub.get('dq', _uaq)))) if urlaub is not None else 0   # URLAUB_ALLE_V1: ab hier duscht niemand mehr -- ab der Abreise, nicht schon ab dem Absenken sechs Stunden davor (Boiler 20 C, solange noch alle da sind)
    _utz = None; _utq = None; _ugr = ''
    E['_bedarf_vor_urlaub'] = list(bedarf)   # URLAUB_ESTRICH_V1: der Bedarf ohne Absenkung -- fuer die Estrich-Pruefung im Urlaub (je plane()-Lauf neu)
    _uruhe = set()   # URLAUB_HK_AUS_V1: die Absenk-Viertel ohne Hauskreis -- dort faellt unten langsam (rl_faktor_ruhe_viertel)
    _unb = urlaub is not None and urlaub.get('senkt') is False   # URLAUB_ALLE_V1: niemand senkt ab, das Haus heizt durch (dann ist _uaq == _uvq)
    if urlaub is not None:   # URLAUB_V1: der Hauskreis zieht abgesenkt weniger -- Bedarf x (1 - Anteil x (1 - (20 - Absenkung - t) / (20 - t))); statt 20 der Bezug des Waermeplans (URLAUB_WUNSCH_V1)
        _uvl, _urk = urlaub_absenk_k(); _utz = URLAUB_T_NORMAL_C + holz_paar(E)[2] - _urk   # HOLZ_HAUS_V1: auf der Skala der Holz-Temperatur
        _ut, _ug = holz_t_aussen(E); _uan = E.get('wf_haus_anteil'); _ubz = urlaub_bezug_c(E)
        if _ut is None:
            _ugr = 'ohne t_aussen'
        else:
            _utq, _ = stunde_zu_viertel(E['wf_zeiten'], _ut, q, 't_aussen', teilen=1.0)
            if _uan is None:
                _ugr = 'ohne Haus-Anteil'
            else:
                bedarf = list(bedarf)
                for _k in range(_uaq, _uvq):
                    _t = _utq[_k]
                    _f = 1.0 if _t >= _ubz else max(0.0, _ubz - _urk - _t) / (_ubz - _t)
                    if URLAUB_HK_AUS and _t >= URLAUB_HK_AUS_AB_C: _f = 0.0; _uruhe.add(_k)   # URLAUB_HK_AUS_V1 (Div. 325): abgesenkt steht die Hauspumpe
                    bedarf[_k] = bedarf[_k] * (1.0 - _uan * (1.0 - _f))
    E['_uruhe_q'] = frozenset(_uruhe)   # URLAUB_HK_AUS_V1: auch fuer die Netz-Bloecke (je plane()-Lauf neu)
    _ng = E.get('nachgeheizt') or {}   # NACHGEHEIZT_V1 (V157)
    _wwk = dict(_spur_teil(_sp, 'ww_kern', lambda: ww_kern(E, q)))   # WW_SPEICHER_V1 (V149): Kette, Verbrauch je Viertel und Grenzen des Warmwassers -- ohne Kennwerte die Werte von V148
    _ruht = haus_ruht(E); _nur_ww = _wwk['wp_ww'] and _ruht and not (_wwk['kombi_q'] is not None and _wwk['wp_puffer'])   # zapft der Puffer auch selbst Duschwasser, haelt die Waermepumpe beide warm: dann rechnet der Puffer mit beidem; WW_AUS_PUFFER_V1 (V156): das Haus braucht keine Waerme; WP_WW_V1: die Waermepumpe laedt dann nur den Warmwasserspeicher (Umschaltventil)
    _ww_pu = _wwk['aus_puffer'] or _wwk['kombi_q'] is not None; _ww_so = _ww_pu and _wwk['wp_puffer'] and _ruht   # das Duschwasser haengt am Puffer; ... und die Waermepumpe heizt ihn nur dafuer
    _ng_pu = 'puffer' in _ng and not netz_an and not _nur_ww   # NACHGEHEIZT_V1: mit erlaubtem Netz haelt die Waermepumpe ihn selbst
    _ng_ww = 'warmwasser' in _ng and not (netz_an and _wwk['wp_dusch'])
    if _ww_so and E['sommer_block']:
        bedarf = [0.0] * len(bedarf)
    _b_haus = bedarf   # der Bedarf des Hauses ohne Duschwasser (der Ruecklauf zieht die untere Schicht)
    if _wwk['kombi_q'] is not None:   # WW_SPEICHER_V1: Kombispeicher -- der Warmwasser-Verbrauch zaehlt zum Bedarf des Puffers
        bedarf = [b_ + _wwk['kombi_q'][k] for k, b_ in enumerate(bedarf)]
    _ww_f = None if E.get('ww_ersatz') or E.get('ww_c') is None else E['ww_c']   # so warm ist das Warmwasser: der Fuehler ...
    if _ww_f is None and _wwk['aus_puffer']: _ww_f = E.get('ww_merk_c')   # ... ohne ihn am Puffer, was der vorige Lauf sich gemerkt hat (WW_MERKER_V1, V156)
    _hwb = GETRENNT_VERSORGT and holz_boiler(E, _wwk) and not _nur_ww   # GETRENNT_VERSORGT_V1: neben dem Puffer steht ein Boiler, den das Holz zuerst fuellt
    _hhq = 1e9 if P['holz_haus_kwh_h'] is None else P['holz_haus_kwh_h'] * DT_H   # HOLZ_KLEIN_HAUS_V1: mehr deckt der Ofen je Viertel nicht
    if _hwb and HOLZ_BRUTTO: abbrand = [a_ + min(bedarf[k], _hhq) * min(1.0, a_ / (P['holz_ladung_kwh_h'] * DT_H)) if a_ > 0 else a_ for k, a_ in enumerate(abbrand)]   # ... auch das Feuer, das schon brennt: die ganze Waerme zuerst dorthin (sonst galt das Haus als mitgeheizt)
    _abb_b = abbrand   # WW_SPEICHER_V1: der Abbrand vor dem Anteil des Warmwassers -- er deckt das Haus mit (HOLZ_BRUTTO), gleich wohin der Rest geht
    if _wwk['solar_ww'] or _wwk['holz_ww']:   # WW_SPEICHER_V1: Solar (und ein laufender Abbrand) zuerst ins Warmwasser, nur der Rest in den Puffer
        _wk_ = (stunde_zu_viertel(E['wf_zeiten'], E['wf_solar_unten'], q, 'solar_unten_c', teilen=1.0)[0], E['wf_solar_q'] * DT_H, stunde_zu_viertel(E['wf_zeiten'], E['wf_solar'], q, 'solar_kwh', teilen=4.0)[0]) if E.get('wf_solar_unten') else None   # SOLAR_BOILER_V1
        _ww_sol, _ww_abb, _ws, _wa = ww_vorschau(E['ww_c'] if _ww_f is None else _ww_f, solar if _wwk['solar_ww'] else None, abbrand if _wwk['holz_ww'] else None, _wwk, N, _wk_)
        if _wwk['solar_ww']: solar = list(_ws)
        if _wwk['holz_ww']: abbrand = list(_wa)
    else:
        _ww_sol = _ww_abb = None
    _wdir = _wwk['wp_ww'] and not _nur_ww and unten_netto(E) and _pp['im_kern'] and E.get('ww_c') is not None and not E.get('ww_ersatz')   # WW_DIREKT_V1 (V163): die Waermepumpe laedt Boiler und Puffer, und jemand misst den Boiler
    _wq = [0.0] * N; _schuld = _wdir and WW_SCHULD and not (_wwk['holz_ww'] and ziel_netz_fuer_wp() == 'nie')   # WW_SCHULD_V1 (V165): was dem Boiler je Viertel fehlt (Waerme an der Waermepumpe); bezahlt wird, wenn sie laeuft. Heizt auch das Holz den Boiler und darf sie kein Netz nehmen, bleibt es wie vorher: dort ruft der leerere Puffer das Feuer fuer ihn
    if _wwk['wp_ww']:   # WP_WW_V1: das Warmwasser zieht an der WP -- was sie je Viertel nachladen muss (Zapfung nach Solar/Abbrand ins Warmwasser, ein Nachladen bis
        # soll_c; Waerme darueber verbraucht sich zuerst, ww_nachlade) kommt zum Bedarf des Puffers, gewichtet mit dem schlechteren COP bei Warmwasser-Temperatur
        # (gleicher Strom). Annahmen: COP des Puffers am Fuehler jetzt (E['isg_unten_c']), der Heizstab bleibt aussen (eher zu viel WP). Ein unlesbarer Fuehler gilt
        # als soll_c (kein erfundenes Nachladen). Im Sommer-Block heizt die WP nur das Warmwasser (der Hausbedarf faellt weg).
        if E['sommer_block']:
            bedarf = [0.0] * len(bedarf)
        _wf = _spur_teil(_sp, 'wf', lambda: [wp_cop(E['isg_unten_c'], E['guetegrad'], _tq(E, q, k)) / max(1e-6, wp_cop(_wwk['soll_c'], E['guetegrad'], _tq(E, q, k))) for k in range(N)])
        _ww0 = _wwk['soll_c'] if (E.get('ww_ersatz') or E.get('ww_c') is None) else E['ww_c']
        _wn = ww_nachlade(_ww0, _ww_sol, _ww_abb, _wwk, N)
        if _nur_ww: _wfehl = min(_wn[0], max(0.0, _wwk['soll_c'] - _ww0) * P['ww_kwh_je_k']); _wn[0] -= _wfehl   # WP_WW_V1 (V156): was jetzt schon fehlt, fehlt dem Konto ab dem ersten Viertel (sonst sagte jeder Plan 'jetzt warm genug, gleich nicht mehr' und gaebe die Waermepumpe nie frei)
        if _schuld: _wq = [_wn[k] * _wf[k] for k in range(N)]
        else: bedarf = [b_ + _wn[k] * _wf[k] for k, b_ in enumerate(bedarf)]
    _wdan, _wdtief = ww_direkt_an(_wwk); _wdst = (_wwk['soll_c'] - _wdan) * P['ww_kwh_je_k']   # ab hier wird nachgeladen; so kalt darf er nicht werden; so viel fehlt ihm dann (kWh)
    _wn_p = None; _kombi_min = None if _wwk['kombi_q'] is None else _wwk['kombi_min'] if _wwk['aus_puffer'] else _wwk['oben_min']   # so warm muss der Puffer oben fuer sein eigenes Duschwasser sein
    if _wwk['aus_puffer']:   # WW_AUS_PUFFER_V1: was der Speicher je Viertel aus dem Puffer zieht, wenn der warm genug ist -- der Kern unten rechnet mit dem, was wirklich geht
        _wn_p = ww_nachlade(_wwk['soll_c'] if _ww_f is None else _ww_f, _ww_sol, _ww_abb, _wwk, N)
        bedarf = [b_ + _wn_p[k] for k, b_ in enumerate(bedarf)]
    if not _wwk['solar_rest'] and not _wwk['solar_ww'] and solar is not None:   # WW_SPEICHER_V1: Solar nur ins Warmwasser, aber ohne Brutto-Reihe -- nichts davon in den Puffer (vorsichtig, nie still: der Status des Waermeplans nennt die fehlende Reihe)
        solar = [0.0] * len(solar)
    bedarf_p = bedarf   # HOLZ_BRUTTO_V1: der Bedarf, den der Puffer liefert -- im laufenden Abbrand nur (1 - Anteil), das Holz deckt den Rest
    if HOLZ_BRUTTO and not _hwb and any(a_ > 0 for a_ in _abb_b):
        _ak = P['holz_ladung_kwh_h'] * DT_H
        bedarf_p = [b_ - min(b_, _hhq) * min(1.0, a_ / _ak) if a_ > 0 else b_ for b_, a_ in zip(bedarf, _abb_b)]
    kmin_q, holz_info = _spur_teil(_sp, 'holz_grenzen', lambda: holz_grenzen(E, q)); kmin_q = list(kmin_q); holz_info = dict(holz_info)   # HOLZ_D_V1: Kreis-Untergrenze je Viertel
    if urlaub is not None and _utq is not None and _uvq > _uaq:   # URLAUB_V1: abgesenkt braucht der Kreis URLAUB_VL weniger Vorlauf -- die Holz-Grenze wie bei vl/b K waermer
        if holz_v2(E):   # HOLZ_D_V2: abgesenkt verlangt die ETA das Soll beim Urlaub-Schieber (gedaempfte Aussentemperatur wie holz_grenzen)
            _utd = kurve_t_gedaempft(E['kurve'], _utq)
            kmin_q = [holz_grenze2_kwh(E, _utd[k], URLAUB_SCHIEBER) if _uaq <= k < _uvq else kmin_q[k] for k in range(N)]
        else:
            kmin_q = [holz_grenze_kwh(_utq[k] + _uvl / P['holz_vl_b_k']) if _uaq <= k < _uvq else kmin_q[k] for k in range(N)]
    _ti = {}; preis, preis_q = tibber_viertel(q, E['tib_heute'], E['tib_morgen'], E['tib_status'], E.get('tib_abruf'), _ti, E.get('preis_prognose'), E.get('tib_zonen'))
    E['tib_hinweis'] = _ti.get('hinweis') or ''   # DST_PREIS_V1: je Lauf neu (plane() laeuft mehrmals auf demselben E), sichtbar in tibber_status

    kap = kap_plan(E); eta = E['eta']   # V20: Plan-Kapazitaet = nutzbar x Entladefaktor
    floor_kwh = kap * E['floor_pct'] / 100.0
    floor_haus = kap * min(E['floor_pct'], E.get('haus_floor_pct', E['floor_pct'])) / 100.0   # V19 HAUS_FLOOR_V1: Haushalt bis zur harten Grenze
    deckel_kwh = kap * E['deckel_pct'] / 100.0
    # V30 EINE_RESERVE_V1: Tier 2 gegen die statische Untergrenze, PV x Band; sonst wie V29 (Grund in res_info)
    band = (E.get('z4b_in') or {}).get('band'); fs_pct = E.get('floor_static_pct')
    if fs_pct is None: res_grund = 'statische Untergrenze unlesbar (%s)' % E.get('floor_static_fehler', 'fehlt')
    elif band is None or not (0.5 <= band <= 1.2): res_grund = 'Band pv_guete_p25 unlesbar oder ausserhalb 0,5..1,2 (%s)' % band
    else: res_grund = ''
    rechenbar = res_grund == ''   # V32: die Reserve rechnet auch bei Live-Untergrenze im Fail-safe (FLOOR_WP_V2 liest sie)
    eine_res = rechenbar and E['floor_pct'] < 99.0   # Tier 2 neu nur mit lebender Live-Untergrenze, sonst wie V29
    floor_static = kap * fs_pct / 100.0 if rechenbar else floor_kwh
    wp_floor_q = [floor_kwh] + [floor_static if eine_res else floor_kwh] * (N - 1)   # die WP aus dem Akku: jetzt die Live-Untergrenze, spaeter die statische
    # V26: je Viertel die erwartete Geraete-Energie von hier bis zum Beginn des naechsten PV-Fensters nach der kommenden Nacht;
    # Schritt 2 laedt den Akku um sie ueber die WP-Untergrenze, bevor die WP Ueberschuss bekommt (HAUS_VOR_WP)
    floor_eff = [min(floor_kwh, deckel_kwh)] * N   # FLOOR_DECKEL_V1 (V122): das Ladeziel des Schritts 2 ist hoechstens der Deckel -- ein Floor WP ueber dem Deckel (FAIL-SAFE 100 %) heisst 'die WP bekommt keinen Akku', nie 'Akku ueber den Deckel laden'
    if erw:
        sonne_q = [pv_kwh[i] > HAUS_PV_FENSTER_KWH for i in range(N)]
        cum = [0.0]
        for x in erw_q:
            cum.append(cum[-1] + x)
        nxt = N
        for i in range(N - 1, -1, -1):
            floor_eff[i] = min(deckel_kwh, floor_kwh + cum[nxt] - cum[i])
            if sonne_q[i] and (i == 0 or not sonne_q[i - 1]):
                nxt = i
    soc = kap * E['soc_pct'] / 100.0
    decke = _pp['decke_kwh']   # PAAR_KERN_V1 (V117): wie V116 E['stopp_kwh'], sonst P['decke_kwh_fallback']
    start = _pp['start_kwh']
    _dkh = decke if E.get('puffer_max_kwh') is None else max(decke, E['puffer_max_kwh'])   # PUFFER_LITER_V1 (V156): Holz und Heizstab laden bis zur Hoechsttemperatur des Puffers, die Waermepumpe hoert frueher auf; ohne Angabe dieselbe Decke
    raum0 = E.get('raum_kwh')                                # V9: der echte Platz bis zum Ziel (None -> Dreiklang wie V8)
    # RAUM_DREIKLANG_V1 (04.10.2026): der Platz aus der Bilanz waechst seit dem letzten 'voll' ungeeicht (Div. 252) und lief bis rmax
    # (Puffer im Plan = Kreis-Untergrenze -> Holz-Signal bei 142 kWh im Puffer). Der Dreiklang zaehlt die kalte Schicht unten zu dick,
    # er liegt nie ueber dem echten Inhalt -> er ist die Untergrenze; nach einem Stopp (V9) bleibt die hoehere Bilanz.
    puffer, _sx0 = puffer_start(E, decke, raum0, q[0], True)   # SCHICHT_START_V1 (V131): wie oben, bei Schichtung hoechstens schicht_kwh; SCHICHT_WEICH_V1: _sx0 davon ist Zuschlag
    if _ruht and (_ww_pu or _nur_ww or (P['holz_raum_eid'] is None and HAUS_MITTEL_EID is None and holz_paar(E)[0] is None)):   # WW_AUS_PUFFER_V1: kein Heizkreis zieht -- die Kreis-Untergrenze gilt nicht, nur das Duschwasser ruft nach Waerme. OHNE_RAUM_V1: auch ohne jeden Raumfuehler (keine Ueberbrueckung, die sonst zeigt, dass das Haus warm bleibt)
        kmin_q = [0.0] * N
    kmin_x = kmin_q; _po0 = _pz = _ps0 = None   # WW_AUS_PUFFER_V1: kmin_x = Untergrenze fuer 'kann die Waermepumpe warten' (Haus und Duschwasser)
    if _ww_so:   # ohne Heizkreis liegt keine duenne kalte Schicht unten (V9): es gilt, was die Fuehler sagen
        puffer = E['puffer_kwh']; _sx0 = 0.0
    if _ww_pu:
        _po0, _pz, _pa = puffer_oben_start(E, puffer, WW_ZONE if _ruht else WW_ZONE_HEIZ)
        if _wwk['wp_puffer'] and not _nur_ww: _ps0 = schichten_jetzt(E, _po0, puffer)   # PUFFER_SCHICHTEN_V1
        _kw = _pz * P['holz_kwh_je_k'] * max(0.0, _wwk['oben_wp'] - P['holz_t_bezug_c']); kmin_x = [max(k_, _kw) for k_ in kmin_q]
        if _ww_so:
            decke = sommer_decke(decke, _wwk['oben_soll'], _pa, (sum(_wwk['kombi_q'] or ()) + (sum(_wwk['ab_q']) if _wwk['aus_puffer'] or _wwk['wp_ww'] else 0.0) + sum(steh)) * 24.0 / (N * DT_H), _ps0 is not None)
    _wtol = WW_RAND_K if _ps0 is not None else 1e-9   # PUFFER_SCHICHTEN_V1: genauer rechnet er nicht, und oben faellt es jetzt in Zehnteln statt gar nicht
    _konto = [0.0] * N; _rmin = P['raum_min_kwh']
    if _nur_ww:   # WP_WW_V1 (V156): 'puffer' ist hier das Konto des Warmwasserspeichers (Waerme an der Waermepumpe zwischen 20 C und soll_c; voll = auf soll_c) -- mit dem Puffer selbst (kalt oder voll) stand die
        # Waermepumpe je nach Fuellung still oder lief fuer seinen Stehverlust. Der echte Puffer (_pr: Stehverlust, Solar, Holz, Heizstab) laeuft daneben mit und steht in R['puffer']. Auch ohne Sommer-Sperre, wenn das Haus
        # nichts braucht. kmin_x = Konto bei min_c; ein Lauf lohnt ab der halben Spanne zwischen soll_c und min_c (mindestens ein Viertel Lauf) -- ein Warmwasserspeicher ist kleiner als raum_min_kwh. Unten am Puffer sagt nichts
        # Das Konto ist keine zweite Groesse, sondern die Temperatur des Speichers in Waerme an der Waermepumpe (_konto_w): Solar, Holz und Heizstab heben sie, der Verbrauch senkt sie, die Waermepumpe laedt bis soll_c. (Bis zur
        # Gegenpruefung 22.12. liefen Konto und Temperatur nebeneinander, Holz und Heizstab zaehlten doppelt.) _kd = die Vorschau des Verbrauchs ohne Heizstab und Holz-Ladung, fuer die Fragen 'kann sie warten?'
        _kj = [P['ww_kwh_je_k'] * f_ for f_ in _wf]; _pr0 = puffer; _decke_r = min(decke, puffer); decke = max((_wwk['soll_c'] - 20.0) * _kj[0], _wfehl * _wf[0] + P['raum_min_kwh']); _kd = [_wn[k] * _wf[k] for k in range(N)]
        def _konto_w(k, w): return max(0.0, decke - max(0.0, _wwk['soll_c'] - w) * _kj[k])
        puffer = _konto0 = _konto_w(0, _ww0); _sx0 = 0.0
        kmin_x = [max(0.0, decke - (_wwk['soll_c'] - _wwk['min_c']) * x_) for x_ in _kj]; _rmin = min(_rmin, max(_pp['pth_kw'] * DT_H, 0.5 * (_wwk['soll_c'] - _wwk['min_c']) * _kj[0]), 0.8 * (_wwk['soll_c'] - _wwk['min_c']) * _kj[0])   # hoechstens 0,8 der Spanne: vor min_c darf sie immer starten, auch wenn ein Viertel einer grossen Waermepumpe mehr gibt als der kleine Speicher fasst
    traeg_q0 = 0   # TRAEG_V1: Viertel, die der Puffer vor diesem Plan schon unter der Holz-Grenze lag
    _ww_nw = netz_an and unten_netto(E) and (holz_max(E) <= 0 or _wwk['wp_dusch'])   # WW_NETZ_STRENG_V1 (V160): die Waermepumpe macht es warm genug zum Duschen, und sie darf Netz nehmen -- dann bleibt es warm; wo nur Holz hilft, gilt die groessere Toleranz. WW_STRENG_HOLZ_V1 (V163): auch neben einem Holzkessel (vorher galt dort immer die groessere: 1,25 h unter 40 C, mit dem eigenen Regler der Waermepumpe nie)
    _ww_kq = 0   # WW_KALT_SEIT_V1: Viertel, die das Duschwasser beim Planbeginn schon zu kalt ist (raum.json) -- ohne den Merker begann jede Rechnung alle 15 min bei null, der Lauf rutschte immer weiter nach hinten
    if E.get('ww_kalt_seit'):
        try:
            _ww_kq = max(0, int((jetzt.timestamp() - parse_iso(E['ww_kalt_seit']).timestamp()) // 900))
        except Exception:
            _ww_kq = 0
    if TRAEG and E.get('traeg_seit'):
        try:
            traeg_q0 = max(0, int((jetzt - parse_iso(E['traeg_seit'])).total_seconds() // 900))
        except Exception:
            traeg_q0 = 0
    _lad_q = [0.0] * N   # HOLZ_LADUNG_V1: je Ladungsstart holz_ladung_h Stunden mit holz_ladung_kwh_h
    for _j in (ladungen or []):
        for _k in range(_j, min(N, _j + int(round(P['holz_ladung_h'] / DT_H)))):
            _lad_q[_k] += P['holz_ladung_kwh_h'] * DT_H
    _pf = [False] * N   # NETZ_WP_V1: die Pflicht-Viertel (aus plane(); ohne aktives Datum leer)
    for _k in (pflicht or ()):
        if 0 <= _k < N: _pf[_k] = True
    _ru = wp_ruhe(E, _pp['ruhe'], q)   # RUHE_V1 (V167), WP_KUEHLT_V1
    _rpl = [float('inf')] * N   # RUHE_VOLL_V1 (V167): so viel Platz genuegt kurz vor der Ruhe
    if _ru is not None and not _nur_ww: _x = [solar[k] + abbrand[k] - bedarf_p[k] - steh[k] for k in range(N)]; _rpl = [ruhe_platz(_ru, _mn, _x, k, _pp['pth_kw'] * DT_H) for k in range(N)]
    _rvf, _rvl = ruhe_reserve(_ru, [solar[k] + abbrand[k] - bedarf_p[k] - steh[k] for k in range(N)], kmin_q, decke, _pp['pth_kw'] * DT_H) if _ru is not None and not _nur_ww else ([1.0] * N, {})   # RUHE_RESERVE_V1 (V168)
    _rdu = ruhe_durch(_rvl, N, _mn); _rdk = decke + ruhe_durch_kwh(decke, E.get('puffer_max_kwh'))   # RUHE_DURCH_V1 (V168)
    _pf_rest = [0] * (N + 1)   # NETZ_WP_V1: Pflicht-Viertel am Stueck ab hier (ein Start nur, wenn der Mindestlauf hineinpasst)
    for _k in range(N - 1, -1, -1):
        _pf_rest[_k] = _pf_rest[_k + 1] + 1 if _pf[_k] else 0
    _bm = bool(BRUECKE_MAX and HOLZ_LADUNG); _bm_h = stell(E, 'holz_bruecke_max_h')   # BRUECKE_MAX_V1
    _ep_abw = max(ladungen) if ladungen else -1; _ep_ab = max([k for k in ladungen or () if k not in nur_ww] or [-1])   # BRUECKE_MAX_V1: eine Strecke, die vor der letzten Ladung begann, loest keine weitere aus. nur_ww: Ladungen nur fuers Duschwasser; aufs Haus darf bis dahin niemand warten (GETRENNT_VERSORGT_V1)
    _nabw = netz_ab if netz_abw is None else netz_abw; _nib = N if netz_ib is None else netz_ib; _nibw = _nib if netz_ibw is None else netz_ibw   # _nabw, _nibw: dasselbe fuers Duschwasser (GETRENNT_VERSORGT_V1)
    # NETZ_WP_V1: eine Strecke, die bis netz_ab begann, ist mit Netz-WP versorgt -- sie loest erst ab der Frist (netz_ib) wieder aus
    _ep_vor = False; _ep_q0 = 0   # BRUECKE_MAX_V1: die Strecke vor dem Plan (raum.json traeg_seit) -- Viertel bis jetzt
    if _bm and E.get('traeg_seit'):
        try:
            _n0 = max(0, int((jetzt - parse_iso(E['traeg_seit'])).total_seconds() // 900))
            _ep_vor = _n0 > 0
            _ep_q0 = _n0
        except Exception:
            _ep_vor = False; _ep_q0 = 0
    _ht, _hg, _hoff = holz_paar(E)   # HOLZ_HAUS_V1: das Hausmittel gegen normal - 1 K (Rueckfall: EG gegen holz_raum_min_c wie V94)
    _raum_ok = _ht is None or _ht >= _hg   # nicht lesbar -> Ueberbrueckung wie V67
    _raum_da = P['holz_raum_eid'] is not None or HAUS_MITTEL_EID is not None
    _raum_nie = _ht is None and (not _raum_da or unten_netto(E))   # RAUM_TOT_V1 (V157): an einem fremden Haus gilt ein toter Raumfuehler wie keiner -- vorher blieb die lange Ueberbrueckung, und das Haus wurde kaelter als ganz ohne Fuehler. OHNE_RAUM_V1 (V156): ein Standort ganz ohne Raumfuehler -- niemand saehe das Haus auskuehlen, also keine 6 h auf Verdacht (bei 45 h Zeitkonstante waeren es 2,5 K); es bleibt ohne_raum_h
    _raum_netz = _ht is not None and urlaub is None and unten_netto(E) and wp_darf_netz(E)   # RAUM_NETZ_V1 (V163): mit Netzstrom muss kein Haus auskuehlen, um auf die Sonne zu warten. Die Ueberbrueckung (bis 1,5 K unter normal, hoechstens 6 h) spart ein Feuer, keinen Strom: bei festem Preis schob jeder neue Plan
    # den Lauf bis an die Raumgrenze hinaus, das Haus wurde 0,5 K kaelter als mit einem Thermostaten (Test 23.12.2026). Dann gilt dasselbe wie ohne Raumfuehler
    _raum_nie = _raum_nie or _raum_netz
    _gbs = wp_heizt_selbst(E)   # SELBST_HEIZT_V1
    _rna = [URLAUB_PREIS and urlaub is not None and _ht is not None and unten_netto(E) and wp_darf_netz(E) and (_gbs or _unb or not _uaq <= k < _uiq) for k in range(N)]   # URLAUB_PREIS_V1 (V166): vor der Abreise und nach der Ankunft dasselbe wie ohne Urlaub (RAUM_NETZ_V1)
    _rna_h = ohne_raum_h(E); _rna_l = False
    _lk_h = P['holz_luecke_h'] if not _raum_nie else ohne_raum_h(E)
    _rv = bool(RAUM_VORSCHAU and HOLZ_LADUNG and _ht is not None and not _raum_netz); _rv_ta = None   # RAUM_VORSCHAU_V1: Raum nicht lesbar -> 6 h fest
    _rv_g = _hg
    _rv_gq = [urlaub['not_c'] + not_versatz(E) if _uaq <= k < _uvq else _rv_g for k in range(N)]   # URLAUB_V1: in den Absenk-Vierteln die Notgrenze (ohne Urlaub ueberall _rv_g); HOLZ_HAUS_V1: des Betreibers Notgrenze gilt am EG (Waechter V49), auf die Skala des Hausmittels verschoben wie URLAUB_T_NORMAL_C
    _rv_tau = E.get('raum_tau_h') or P['raum_tau_h']   # RAUM_TAU_V1: Kern, sonst fest
    if _rv:
        try:
            _t48, _g48 = holz_t_aussen(E)
            if _t48 is None: raise ValueError(_g48)
            _rv_ta, _f48 = stunde_zu_viertel(E['wf_zeiten'], _t48, q, 't_aussen', teilen=1.0)   # dieselbe Zuordnung wie holz_grenzen
        except Exception:
            _rv = False
    ww = E['ww_c']
    heizen = (not E['sommer_block']) and (E['bedarf_heute'] > 0 or sum(E['wf_bedarf']) > 0)
    if _wwk['wp_ww'] or _ww_so:   # WP_WW_V1: die WP heizt auch im Sommer-Block das Warmwasser (gesperrt ist wp_ww False); WW_AUS_PUFFER_V1: auch ueber den Puffer
        heizen = True
    if _wwk['aus_puffer']:   # WW_AUS_PUFFER_V1: ohne Fuehler und ohne Merker so warm, wie der Puffer es jetzt macht
        ww = min(_wwk['soll_max'], _po0 - WW_ABSTAND_K) if _ww_f is None else _ww_f
    if _nur_ww:   # WP_WW_V1 (V156): ohne Fuehler soll_c
        ww = _ww0
    _hww = holz_boiler(E, _wwk) and not _nur_ww   # HOLZ_BOILER_V1
    _unetto = unten_netto(E); _ohne_akku = 'hausakku' in (E.get('dinge_null') or ())   # UNTEN_NETTO_V1; OHNE_AKKU_TEXT_V1 (V156): wo es keinen Akku gibt, nennt kein Grund einen
    _abw = akku_neben_wp(E)   # AKKU_NEBEN_WP_V1
    _rm1 = _rmin if not _unetto or _nur_ww else min(_rmin, max(2.0, _pp['pth_kw'] * DT_H * _mn))   # LAUF_KLEIN_V1 (V160): fehlt Waerme (Pflicht-Viertel) oder reicht der Ueberschuss, lohnt an fremden Haeusern schon ein Mindestlauf
    _feuer = None   # WP_NEBEN_HOLZ_V1 (V156): brennt das Holz in den Puffer oder beginnt es, bevor ihr Mindestlauf um waere, startet die Waermepumpe nicht (und hoert danach auf) -- das Feuer hebt den Puffer ueber ihr Ladeziel. Nur an
    # einem fremden Haus (wie UNTEN_NETTO_V1); der Referenzstandort heizt dort seltener zugleich und rechnet wie V155. Laedt sie den Warmwasserspeicher direkt, stoert das Feuer im Puffer nicht
    if _unetto and not _nur_ww and _wwk['holz_rest'] and (ladungen or any(a_ > 0 for a_ in abbrand)):
        _fs = 0.25 * P['holz_ladung_kwh_h'] * DT_H; _fz = [abbrand[k] + _lad_q[k] - (bedarf_p[k] if _lad_q[k] <= 0 or not HOLZ_BRUTTO else max(0.0, bedarf_p[k] - _hhq)) - steh[k] for k in range(N)]
        _fbr = [a_ + l_ >= _fs for a_, l_ in zip(abbrand, _lad_q)]; _feuer = [feuer_zu(_fbr, _fz, k, _pp['min_lauf_viertel']) for k in range(N)]   # je Viertel: so viel hebt das Feuer den Puffer bis zu seinem Ende (None: keins)
        _feuer[0] = feuer_zu([a_ >= _fs for a_ in abbrand], [a_ - b_ - s_ for a_, b_, s_ in zip(abbrand, bedarf_p, steh)], 0, _pp['min_lauf_viertel'])   # jetzt zaehlt nur ein Feuer, das wirklich brennt: eine geplante Ladung zuendet erst jemand an -- ist niemand da, staende die Waermepumpe sonst bei jedem neuen Plan wieder still, mitten in der Sonne
    _hs0, _hto = heiss_oben(E, decke) if not (_nur_ww or _ww_so) else (0.0, None); _heiss = _hto is not None   # HEISS_OBEN_V1 (V163): _hs = Waerme im Puffer ueber der Ladetemperatur der Waermepumpe; fuer ihre Fragen zaehlt nur _pk = puffer - _hs
    _hs0 = max(0.0, min(_hs0, puffer if raum0 is None else puffer - max(0.0, decke - raum0))); _hs = _hs0; _tdk = P['holz_t_bezug_c'] + decke / P['holz_kwh_je_k']
    if _heiss and (ladungen or any(a_ > 0 for a_ in abbrand)): _hto = max(_hto, puffer_max_c(E) - 8.0)
    _hx = min(0.8, max(0.0, (_hto - _tdk) / max(5.0, _hto - P['rl_c']))) if _heiss else 0.0   # was oben heraus geht, kommt zu diesem Teil aus dem heissen Vorrat (der Ruecklauf fuellt unten kalt nach)
    _feuk = None
    if _heiss and _feuer is not None:   # wie _feuer, nur fuer _pk: so viel eines Feuers legt sich unter die Ladetemperatur
        _hfu = min(1.0, max(0.0, (_tdk - E['isg_unten_c']) / HEISS_HUB_K)); _fz = [_hfu * (abbrand[k] + _lad_q[k]) + solar[k] - (1.0 - _hx) * (bedarf_p[k] + steh[k]) for k in range(N)]
        _feuk = [feuer_zu(_fbr, _fz, k, _pp['min_lauf_viertel']) for k in range(N)]
        _feuk[0] = feuer_zu([a_ >= _fs for a_ in abbrand], [_hfu * abbrand[k] + solar[k] - (1.0 - _hx) * (bedarf_p[k] + steh[k]) for k in range(N)], 0, _pp['min_lauf_viertel'])
    _pmax = E.get('puffer_max_kwh')   # PUFFER_LITER_V1 (V156): Solar und Abbrand waermen den Puffer hoechstens bis zu seiner Hoechsttemperatur (der Kollektor steht dann); ohne die Angabe wie V155
    wp_an = E['sg4'] and E['verdichter']; _wp0 = bool(wp_an) and preis[0] - min(preis[:int(_WW_LAUF[2] / DT_H)]) <= stell(E, 'wp_start_eur') * 100.0 / (_WW_LAUF[0] * max(0.3, wp_pel_kw(E.get('isg_unten_c') or 40.0)))   # WW_LAUF_V1: laeuft sie beim Planbeginn, und kostet eine Stunde Weiterlaufen hoechstens einen Start mehr als in der billigsten Viertelstunde der naechsten vier Stunden?
    lauf = 0; pause = 99
    if wp_an and E.get('sg4_seit') is not None:   # V58 LAUF_LIVE_V1: eine laufende Sitzung zaehlt ab SG4 an
        lauf = max(0, min(999, int((jetzt - E['sg4_seit']).total_seconds() // 900)))
    _nrest = min(max(0, _pp['min_lauf_viertel'] - lauf), _nib, _ugap[0] if _ugap is not None else (urlaub or {}).get('kein_netz_ab', N)) if wp_an and netz_an and _unetto else 0   # NETZ_WEITER_V1 (V156): der Rest ihres Mindestlaufs -- wo Netz fuer sie erlaubt ist, bricht der naechste Plan ihn nicht ab, nur weil Sonne und Akku nicht reichen; nie ueber die Frist (netz_ib) oder in die Spanne vor dem Urlaub, in der Netz gesperrt ist (_ugap)
    _halt0 = halt_jetzt(E, decke, _hs0, wp_an and lauf < _pp['min_lauf_viertel'] or _wdir and _ww0 < _wdan)   # LADEZIEL_HALT_V1 (V168)
    p_max = P['akku_p_max_kw'] * DT_H; e_max = P['akku_entlade_max_kw'] * DT_H
    opt = wunsch is not None; _stl = E.get('wp_min_anteil') or 1.0   # WP_STUFENLOS_V1 (V163)
    _rms = min(_rm1, max(1.0, _pp['pth_kw'] * _stl * DT_H * _mn)) if _stl < 1.0 and _unetto and not _nur_ww else _rm1   # ein Mindestlauf bei kleinster Leistung braucht weniger Platz; nur fuer einen Lauf aus der Sonne -- ein Pflicht-Lauf aus dem Netz laeuft voll und taktete damit (Haus 112: 24 statt 14 Starts)
    t_u = E['isg_unten_c']                                   # V8: die untere Schicht als eigene Groesse (ISG am WP-Ruecklauf)
    _oa = _oa_k = 0.0
    if OHNE_APP and _unetto and netz_an and _wwk['wp_puffer'] and not _nur_ww and not _gbs: _oa = OHNE_APP_VOLL_K; _oa_k = 0.5 * _oa * P['holz_kwh_je_k']   # OHNE_APP_V1: ein Pflicht-Lauf darf den Puffer so voll machen wie der gewoehnliche Regler
    stopp_u, schranke = unten_grenzen(E)                     # V23 SATT_UNTEN_V1 (Rueckfall: Ziel - 7 / Ziel - 10 K)
    auto0 = max(0.0, float(E.get('auto_kwh0') or 0.0))            # V15 (Z5): das Auto im laufenden Viertel (kWh)
    _aa = auto_am_akku(E); auto_frei = max(0.0, float(E.get('auto_frei_kwh') or 0.0)) if not _aa else math.inf   # AUTO_AM_AKKU_V1; V15: so viel darf der Akku fuers Auto (AUTO_FREI_V1)
    auto_split = [0.0, 0.0, 0.0]                                    # V15: aus PV, Akku, Netz im laufenden Viertel (kWh)
    # V29 AUTO_LADUNG_V1: die Ladung ueber den Horizont -- fest vor dem Akku (Schritt 1b), weich nach Schritt 2, beide vor der WP
    a_fest, a_weich, a_info = ladepunkte_profil(E, q, pv_kwh, last_kwh, preis, kap * E['soc_pct'] / 100.0, eta,   # LADEPUNKTE_V1 (V144, vt_03): ohne E['ladepunkte'] = auto_profil(E['auto_ladung'], ...)
                                          floor_haus, deckel_kwh, auto0, kap)
    if E.get('auto_weicht'):   # Geraete-Anzeige: evcc folgt dem Ueberschuss -- ein Geraet nimmt ihn dem Auto, nicht dem Netz
        a_weich = [0.0] * N
    a_plan = [a_fest[k_] + a_weich[k_] for k_ in range(N)]
    af_rest = auto_frei   # V29: auto_frei ist eine Menge fuer die ganze Ladung (AUTO_FREI_V1), keine Leistung je Viertel
    # V29: die weiche Last verteilt der Wasserfall selbst (das Profil gibt die Menge und den Vorausblick): ab der Mindestleistung,
    # hoechstens volle Leistung, bis die Menge geladen ist -- auch spaeter, wenn der Ueberschuss heute nicht reicht (wie evcc)
    a_rest_w = sum(a_weich); a_pmin = a_info.get('pmin_q', 0.0); a_pmax = a_info.get('pmax_q', 0.0); a_prio = a_info.get('prio_kwh', 0.0); a_res = a_info.get('res_q', 0.0)   # EVCC_GRENZEN_V1

    _hpf_kenn = []   # MERKEN_V1: Kennung der Eingaben dieses plane()-Laufs (beim ersten Aufruf gesetzt)
    _fx = (E.get('pv_faktor') or {}).get('wert') if pv_roh_kwh is not pv_kwh else None   # RESERVE_WEIT_V1: Plan-PV x min(1, Band/f) = roh x min(f, Band)
    try:
        _kw = min(1.0, band / float(_fx)) if _fx else min(1.0, band if band else 1.0)   # ohne roh: min(pv, pv x Band) wie im Horizont
    except Exception:
        _kw = min(1.0, band) if band else 1.0
    _rw_pv, _rw_la, _rw_txt = reserve_weit(E, q[-1], _kw, urlaub) if rechenbar else ([], [], 'nicht rechenbar')
    floor_wp, _avw_q, _avw_txt = _spur_teil(_sp, ('vor_wp', _sk, tuple(_pf)), lambda: akku_vor_wp(floor_eff, pv_kwh, pv_vor_kwh, band, last_kwh, a_fest, a_weich, _rw_pv, _rw_la, floor_haus, deckel_kwh, e_max, p_max, eta, _pf))

    def haus_pfad_frei(j0, soc_start):
        """V30: wie viel Akku ab soc_start frei ist, ohne dass der Haushalt ab Viertel j0 (PV x Band, mit Auto) spaeter unter die
        statische Untergrenze muss -- AUTO_FREI_V1 mit delta 0 auf dem Pool ueber floor_static."""
        pool0 = soc_start - floor_static
        if pool0 <= 0 or j0 >= N:
            return 0.0
        # MERKEN_V1 (16.10.2026, Div. 307): dieselben Eingaben -> dasselbe Ergebnis. Die Reihen und Groessen dieses plane()-Laufs
        # (nach ihrer Bildung oben nicht mehr veraendert) bekommen beim ersten Aufruf EINE Kennung; Schluessel = (Kennung, j0, soc_start)
        if not _hpf_kenn:
            sig = (floor_static, deckel_kwh, band, eta, e_max, p_max, N, tuple(pv_kwh), None if pv_vor_kwh is None else tuple(pv_vor_kwh),
                   tuple(last_kwh), tuple(a_plan), tuple(_rw_pv), tuple(_rw_la))
            if len(_HPF) > 200000 or len(_HPF_SIG) > 200:
                _HPF.clear(); _HPF_SIG.clear()
            _hpf_kenn.append(_HPF_SIG.setdefault(sig, len(_HPF_SIG)))
        schl = (_hpf_kenn[0], j0, soc_start)
        hit = _HPF.get(schl)
        if hit is not None:
            _HPF_ZAHL[0] += 1
            return hit
        _HPF_ZAHL[1] += 1
        r = _HPF[schl] = _hpf_rechnen(j0, soc_start, pool0)
        return r

    def _hpf_rechnen(j0, soc_start, pool0):
        cap_ = max(0.0, deckel_kwh - floor_static); pv_k = []; la_k = []; pool = []; x_ = pool0
        for j in range(j0, N):
            pv_j = pv_kwh[j] * band if pv_vor_kwh is None else min(pv_kwh[j], pv_vor_kwh[j] * band); la_j = last_kwh[j] + a_plan[j]; d = pv_j - la_j   # PV_FAKTOR_V1: roh x Band, nie ueber der Plan-PV
            if d < 0: x_ = max(0.0, x_ + max(d, -e_max))
            else: x_ = min(cap_, x_ + min(d, p_max) * eta)
            pool.append(x_); pv_k.append(pv_j * 1000.0); la_k.append(la_j * 1000.0)   # V31: AUTO_FREI_V1 rechnet in W x dt_h = Wh je Viertel (wie reserve_alle_bloecke)
        for pv_j, la_j in zip(_rw_pv, _rw_la):   # RESERVE_WEIT_V1: dieselbe Rechnung hinter dem Plan-Ende (kein Auto, keine WP), je Schritt
            d = pv_j - la_j
            if d < 0: x_ = max(0.0, x_ + max(d, -e_max * RESERVE_WEIT_SCHRITT))
            else: x_ = min(cap_, x_ + min(d, p_max * RESERVE_WEIT_SCHRITT) * eta)
            pool.append(x_); pv_k.append(pv_j * 1000.0); la_k.append(la_j * 1000.0)
        return max(0.0, min(pool0, er_auto_frei(pool, pool0, pv_k, la_k, 0.0, cap_, eta)[0]))

    def tier2_frei(i, soc_i):
        if eine_res:
            return haus_pfad_frei(i + 1, soc_i)
        """Akku-Energie ueber Floor, die der Haushalt bis zum naechsten Vollstand nicht braucht (Trajektorien-Minimum).
        V19: der Haushalt darf bis zur harten Grenze (floor_haus); frei fuer die WP ist nur, was dann noch ueber IHRER Untergrenze liegt."""
        s_ = soc_i; m = soc_i
        for j in range(i + 1, N):
            d = pv_kwh[j] - last_kwh[j] - a_plan[j]   # V29: die Autolast im Vorausblick (Rang b)
            if d < 0: s_ = max(floor_haus, s_ + max(d, -e_max))
            else: s_ = min(deckel_kwh, s_ + min(d, p_max) * eta)
            m = min(m, s_)
            if s_ >= deckel_kwh - 1e-6: break
        return max(0.0, m - floor_kwh)

    def tier2_noetig(i, puffer_i, pel_i):
        """Tier 2 nur, wenn bis zum naechsten Tier-1-Fenster die Kreis-Untergrenze faellt oder kein Fenster mehr kommt (prognose-moduliert)."""
        p_ = puffer_i
        for j in range(i + 1, N):
            p_ += (solar[j] + abbrand[j] - bedarf_p[j] - steh[j]) if not _nur_ww else -_kd[j]
            if pv_kwh[j] - last_kwh[j] - a_plan[j] >= pel_i:   # V29: ein PV-Fenster fuer die WP ist, was das Auto uebrig laesst
                return (p_ < kmin_x[j]), q[j], p_
        return True, None, p_

    def minlauf_bedarf(i, s_i, pel_i, tier2_i, soc_i, a_aus_i):
        """MINLAUF_AKKU_V1 (Div. 308): ein Start in Viertel i -- traegt der Akku die WP ueber den ganzen Mindestlauf? Die Folgeviertel
        rechnet sie wie der Wasserfall vor der WP: Haushalt aus dem Akku bis zur harten Grenze, feste Autolast, Akku bis zur Reserve
        (floor_eff), dann je Viertel Aufnahme minus PV-Rest gegen min(Tier 2 neu, Akku ueber der WP-Untergrenze, Entladegrenze).
        Die Aufnahme der Folgeviertel + 5 % (unten waermer -> mehr P_el). -> (noetig, davon gedeckt) in kWh ueber den Mindestlauf."""
        so = soc_i; bed = 0.0; ged = 0.0
        for k in range(i, min(N, i + _mn)):
            if k == i:
                s_k = s_i; t2 = tier2_i; a_k = a_aus_i; pel_k = pel_i
            else:
                s_k = pv_kwh[k] - last_kwh[k]; a_k = 0.0; pel_k = pel_i * 1.05
                if s_k < 0:
                    x = min(-s_k, max(0.0, so - floor_haus), e_max); so -= x; a_k = x; s_k = 0.0
                if a_fest[k] > 0:
                    x = min(a_fest[k], s_k); s_k -= x; r_ = a_fest[k] - x
                    y = min(r_, max(0.0, so - floor_kwh), max(0.0, e_max - a_k)); so -= y; a_k += y
                if s_k > 0 and so < floor_wp[k]:   # AKKU_VOR_WP_V1: dieselbe Grenze wie Schritt 2c (aus: = floor_eff wie V88)
                    x = min(s_k, (floor_wp[k] - so) / eta, p_max); so += x * eta; s_k -= x
                t2 = tier2_frei(k, so)
            rest = max(0.0, pel_k - max(0.0, s_k))
            av = max(0.0, min(t2, so - wp_floor_q[k], e_max - a_k))
            bed += rest; ged += min(rest, av); so -= min(rest, av)
        return bed, ged

    # WP_PEAK_V1: p25 wie haus_pfad_frei (roh x Band, nie ueber der Plan-PV); Aufnahme und Waerme am Ziel unten (vorsichtig)
    pk_band = band if (band is not None and 0.5 <= band <= 1.2) else None
    pk = {'status': 'aus (PEAK_AN = False)'} if not PEAK_AN else ({'status': 'aus: Band p25 unlesbar (%s)' % band} if pk_band is None else {'status': 'OK'})
    pk['entscheid'] = 'nicht gefragt'
    pk_vor0 = E.get('peak_vorher')   # PEAK_MITTEL_V1: der Peak-Start des Vorplans (main liest ihn; Attrappe und Vorlauf ohne)
    if E.get('peak_vorher_info'): pk['vorher'] = E['peak_vorher_info']
    if PEAK_AN and pk_band is not None and wunsch is None and wp_fix is None:
        pk_pv25 = [min(pv_kwh[k], pv_roh_kwh[k] * pk_band) if pv_roh_kwh is not None else pv_kwh[k] * pk_band for k in range(N)]
        pk_zu = [solar[k] + abbrand[k] - bedarf_p[k] - steh[k] for k in range(N)] if not _nur_ww else [-b_ for b_ in _kd]
        pk_pel = wp_pel_kw(stopp_u) * DT_H
        pk_th = pk_pel * wp_cop(stopp_u, E['guetegrad'], _tq(E, q, 0))
        if pth_q is not None: pk_th = min(pk_th, pth_q)
    else:
        pk_pv25 = None

    # GETRENNT_VERSORGT_V1: neben dem Puffer steht ein Boiler, den das Holz zuerst fuellt (holz_boiler). Vorher galt die ganze Ladung als Waerme im Puffer: die Waermepumpe wartete auf ein Feuer, von dem das Haus stundenlang nichts bekam
    _hbf = _hwb and _feuer is not None; _hbn = _hwb and netz_an; _hkl = netz_an and _unetto and not _nur_ww and HOLZ_BRUTTO   # _hkl (HOLZ_KLEIN_HAUS_V1): deckt der Ofen den Bedarf nicht, heizt sie neben ihm weiter; _hbn: hier darf sie solange aus dem Netz ueberbruecken
    _feu0 = list(_feuer) if _hbf else None; _feuk0 = list(_feuk) if _hbf and _feuk is not None else None; _hb = _lfeu = False; _hbq = [False] * N
    # DROSSEL_IM_PLAN_V1: Durchgang 1 wie bisher; Durchgang 2 nur, wenn Durchgang 1 in Schritt 4 laedt (sonst gleich) -- vom selben Anfangszustand
    _start = (soc, puffer, ww, wp_an, lauf, pause, t_u, auto_split, af_rest, a_rest_w)
    _hsq = [0.0] * N   # HEISS_OBEN_V1: je Viertel am Ende (netz_block, pruefe)
    _dr = None; _R1 = None; _n_gedr = 0; _x4 = 0.0
    _spar = _sp is not None and '_gefragt' in _VB; _gu = min(floor_static, floor_kwh)   # hier zaehlen nur Euro und Starts: was allein im Text oder in R['tier2'] stuende, faellt weg; ein solcher Lauf ist nie Vorlage fuer einen ganzen Plan
    if _sp is not None:
        _kn_ = {'fest': (opt, netz_an, None if urlaub is None else dict(urlaub), tuple(ladungen or ()), _nib, _nibw, _nrest), 'marken': (netz_ab, _nabw, ww_ab, _ep_ab, _ep_abw), 'pf': _bits(k for k in range(N) if _pf[k]), 'spar': _spar,
                'klein': _bits(k for k in ww_klein if 0 <= k < N), 'floor_wp': floor_wp, 'w': _bits(k for k in range(N) if wunsch[k]) if opt else 0, 'd': []}
        _alt = [(a_, *g_) for a_ in _sp['lauf'] if _spar or not a_['spar'] for g_ in (_spur_ab(a_, _kn_, _mn),) if g_ is not None]
    for _dg in range(2):
        pk_vor = pk_vor0   # PEAK_MITTEL_V1: jeder Durchgang beginnt beim Vorplan, danach haelt er seine eigene Wahl
        if _dg == 1:
            if _x4 <= 1e-9:
                break
            _R1 = R; _dr = DrosselPlan(E, R, kap, einsp_plan(E, q))
            soc, puffer, ww, wp_an, lauf, pause, t_u, auto_split, af_rest, a_rest_w = _start
        _lf_neu = None   # KERN_SCHNELL_V1: _lfeu dieses Durchgangs
        _x4 = 0.0; _sx = _sx0; _hs = _hs0; _neb = []; _selbst = []   # _neb: AKKU_NEBEN_WP_V1, die Viertel, in denen der Akku neben der Waermepumpe liefern, halten und laden darf
        R = {k: [0.0] * N for k in ('pv', 'haushalt', 'netz', 'akku_ein', 'akku_aus', 'wp_el', 'wp_th', 'ohm', 'export', 'holz', 'solar', 'bedarf')}
        R['tier2'] = [0.0] * N
        R['auto'] = [0.0] * N     # V15: Auto (kWh je Viertel); V29: ueber die ganze Ladung
        R['auto_pv'] = [0.0] * N; R['auto_akku'] = [0.0] * N; R['auto_netz'] = [0.0] * N   # V29: woher die Autolast kommt
        R['wp_akku'] = [0.0] * N   # V6: Akku-Anteil der WP je Viertel (Z3-Schwelle)
        R['erwartet'] = erw_q      # V26: die Reserve je Viertel (steckt in haushalt)
        R['live'] = live_q         # LAST_LIVE_V1: der Zuschlag aus der gemessenen Last je Viertel (steckt in haushalt)
        R['floor_eff'] = [0.0] * N  # V26: WP-Untergrenze + Reserve bis zur naechsten Sonne (Schritt 2)
        R['unten'] = [0.0] * N     # V8: untere Schicht am Ende des Viertels (C)
        R['puffer'] = [0.0] * N; R['soc'] = [0.0] * N; R['wp_an'] = [0] * N; R['grund_wp'] = [''] * N
        if E.get('ww_im_plan', True): R['ww_c'] = [0.0] * N   # WW_SPEICHER_V1 (V149); WW_SPUR_V1 (V150): nur, wo ein Erzeuger das Warmwasser im Plan heizt (sonst keine Reihe): das Warmwasser am Ende jedes Viertels (Grad C) -- der Plan des Warmwassers
        if _wwk['holz_ww']: R['ww_holz'] = [0.0] * N   # WW_SPEICHER_V1: Holz ins Warmwasser (kWh), nur mit dieser Kette
        if _ww_sol is not None: R['ww_solar'] = [0.0] * N   # WW_SPEICHER_V1: Solar ins Warmwasser (kWh), nur mit dieser Kette
        if _ww_abb is not None: R['ww_abbrand'] = [0.0] * N   # WW_SPEICHER_V1: laufender Abbrand ins Warmwasser (kWh), nur mit dieser Kette
        if _wwk['aus_puffer']: R['ww_puffer'] = [0.0] * N   # WW_AUS_PUFFER_V1: aus dem Puffer ins Warmwasser (kWh)
        if _ww_pu: R['puffer_oben'] = [0.0] * N   # WW_AUS_PUFFER_V1: Puffer oben am Ende jedes Viertels (Grad C)
        _wb = float(_ww0) if _wdir else 0.0; _wsw = ww_schwelle(E); _wlad = _schuld and (not _wsw or bool(E.get('ww_laedt'))); _wsch = 0.0; _wsq = [0.0] * N; _wlq = [True] * N; _wd = 0.0; _wd_q = [0.0] * N; _wdt = False; _vorl = _nrest if _wwk['aus_puffer'] else 0; _wwl = set(); _wwb = None   # WW_KLEIN_V1: _vorl = Rest des Mindestlaufs, den der vorige Plan begann; WW_DIREKT_V1: der Boiler, je Durchgang vom Anfang: Temperatur, was ihm fehlt (kWh, je Viertel), laeuft sie fuer ihn, in welchen Vierteln, ab wann er zu kalt ist
        _pr = _pr0 if _nur_ww else None; _po = _po0; _ps = list(_ps0) if _ps0 is not None else None; _wdx = 0.0; _wl_i = _wl_e = None; _wl_f = False; _wl_n = _wl_k = 0; _wl_t = 0.0; _wl_w = [False, False]; _wl_s = 0.0; _wl_0 = False; _ww_l = None; _kz = [0.0] * N   # WP_WW_V1 (V156): der echte Puffer neben dem Konto, je Durchgang vom Anfang; WW_AUS_PUFFER_V1: Puffer oben; die Strecke, in der das Duschwasser nicht reicht
        R['defizit'] = [0.0] * N   # UEBERBRUECKUNG_PREIS_V1: Waerme, die der Plan-Puffer nicht liefern kann (das Haus zehrt von seiner Masse)
        if netz_an: R['wp_netz'] = [0.0] * N   # NETZ_WP_V1: der Netzanteil der WP je Viertel (nur im Pflicht-Viertel > 0)
        holz_ab = None; holz_kwh = 0.0; decke_um = None; start_um = None
        unter_q = traeg_q0; traeg_aus = not TRAEG or _raum_nie; traeg_bis = None; _rna_l = False   # TRAEG_V1: je Durchgang vom Anfang; jede neue Strecke unter der Grenze traegt wieder TRAEG_H
        _lk_start, _lk_n = (0, _ep_q0) if _raum_nie and _ep_vor else (None, 0); _luecke_i = None   # OHNE_RAUM_V1: auch die Zeit vor dem Plan zaehlt (sonst fingen die Stunden mit jedem Plan neu an, und der Lauf kaeme nie). HOLZ_LADUNG_V1: erste Luecke >= holz_luecke_h nach der Ueberbrueckung
        _fehlt = [0.0] * N   # LAUF_LANG_V1 (V157): so viel fehlt dem Puffer am Ende des Viertels bis zur Grenze (kWh, vor dem Abschneiden bei 0: ein winziger Puffer steht sonst genau auf seiner Grenze und gilt als warm)
        _luecke_d = None   # NETZ_WP_V1: das Viertel, in dem die Luecke erkannt wird (spaetester Start eines Pflicht-Blocks)
        _ep_i = 0 if _ep_vor else None; _ep_n = _ep_q0; _bm_grund = None; holz_haus = 0.0   # BRUECKE_MAX_V1 / HOLZ_BRUTTO_V1: je Durchgang vom Anfang
        _rv_t = _ht; _rv_min = _rv_t; _rv_unter = None   # RAUM_VORSCHAU_V1: je Durchgang vom gemessenen Raum (HOLZ_HAUS_V1: Hausmittel)
        _urv_min = None; _urv_an = None   # URLAUB_V1: tiefster Raum im Absenken, Raum bei der Ankunft (Raum-Vorschau)

        _ab = 0; _st = None; _fq = []; _fw = []; _frag = _wirk = 0; _vier = []   # KERN_SCHNELL_V1: von wo an wird gerechnet? _fq, _frag: die Viertel, in denen der Kern den Wunsch fragt; _fw, _wirk: ... und in denen er wirkt; _vier: Schritt 4
        if _sp is not None:
            _st = []; _s = None
            for a_, j_, g_ in _alt:
                if len(a_['d']) > _dg and j_ > _ab:
                    j_ = _spur_bis(a_['d'][_dg], j_, g_, a_['w'] ^ _kn_['w'], _spar)
                    if j_ > _ab: _ab = j_; _s = a_['d'][_dg]; _a = a_
            if _dg == 1:   # der zweite Durchgang weicht erst ab, wo die Drossel greift
                if _s is not None: _ab = _spur_drossel(_s, _dr, _ab)
                _j1 = _spur_drossel(_kn_['d'][0], _dr, N)
                if _j1 >= _ab: _ab = _j1; _s = _kn_['d'][0]
                else: _spur_drossel(_s, _dr, _ab)
            if _ab:
                _st = _s.st[:_ab]; _z = _s.st[_ab]
                (puffer, soc, t_u, ww, wp_an, lauf, pause, auto_split, af_rest, a_rest_w, pk_vor, _hs, _sx, _x4, _n_gedr, _po, _pr, _ps, _wb, _wd, _wdt, _wdx, _wlad, _wsch, _wwb,
                                        _ep_i, _ep_n, _lk_n, _lk_start, _luecke_d, _luecke_i, _hb, _lf_neu, _bm_grund, _rna_l, _rv_min, _rv_t, _rv_unter, _urv_an, _urv_min, unter_q, traeg_bis,
                                        _wl_0, _wl_e, _wl_f, _wl_i, _wl_k, _wl_n, _wl_s, _wl_t, decke_um, start_um, holz_ab, holz_haus, holz_kwh) = _z[0]
                _wl_w = list(_z[1]); _ww_l = None if _z[2] is None else dict(_z[2])
                for k_, v_ in _s.R.items():
                    if k_ in R: R[k_][:_ab] = v_[:_ab]
                    elif any(v_[:_ab]): R[k_] = v_[:_ab] + [0.0] * (N - _ab)   # legt der Kern erst an, wenn die Waermepumpe laeuft
                for x_, v_ in zip((_fehlt, _konto, _kz, _wsq, _wlq, _wd_q, _hbq, _hsq, _feuer, _feuk), _s.felder):
                    if x_ is not None: x_[:_ab] = v_[:_ab]
                _neb = [k for k in _s.neb if k < _ab]; _selbst = [k for k in _s.selbst if k < _ab]; _wwl = {k for k in _s.wwl if k < _ab}; _frag = _s.frag & ((1 << _ab) - 1); _wirk = _s.wirk & ((1 << _ab) - 1); _vier = [x_ for x_ in _s.vier if x_[0] < _ab]; pk.update(_s.pk)
        _qmx = puffer_max_c(E); _wbk = [R[k_] for k_ in ('ww_solar', 'ww_abbrand', 'ww_holz') if k_ in R]   # KERN_SCHNELL_V1: einmal je Durchgang
        for i in range(_ab, N + 1):
            if _st is not None:   # KERN_SCHNELL_V1: der Stand vor diesem Viertel
                _st.append(((puffer, soc, t_u, ww, wp_an, lauf, pause, auto_split, af_rest, a_rest_w, pk_vor, _hs, _sx, _x4, _n_gedr, _po, _pr, _ps, _wb, _wd, _wdt, _wdx, _wlad, _wsch, _wwb,
                                        _ep_i, _ep_n, _lk_n, _lk_start, _luecke_d, _luecke_i, _hb, _lf_neu, _bm_grund, _rna_l, _rv_min, _rv_t, _rv_unter, _urv_an, _urv_min, unter_q, traeg_bis,
                                        _wl_0, _wl_e, _wl_f, _wl_i, _wl_k, _wl_n, _wl_s, _wl_t, decke_um, start_um, holz_ab, holz_haus, holz_kwh), (_wl_w[0], _wl_w[1]), _ww_l if _ww_l is None else dict(_ww_l)))
            if i == N: break
            pv = pv_kwh[i]; haus = last_kwh[i]; _soc0 = soc   # DROSSEL_IM_PLAN_V1: der SoC am Viertelanfang (wie z4b_drossel)
            if _nur_ww: puffer = _konto_w(i, ww)   # WP_WW_V1 (V156)
            if _hbf and i > 0 and _feu0[i] is not None:   # GETRENNT_VERSORGT_V1: vom Feuer kommt im Puffer nur an, was der Boiler uebrig laesst. Nimmt er in ihrem Mindestlauf alles, ist es fuer sie noch keins
                _lwq = sum(_lad_q[k] + (min(bedarf_p[k], _hhq) if HOLZ_BRUTTO else 0.0) for k in range(i, min(N, i + _mn)) if _lad_q[k] > 0); x = max(0.0, (_wwk['max_c'] - ww) * P['ww_kwh_je_k']) if _lwq > 0.0 else 0.0   # ein laufendes Feuer steht schon ohne den Boiler in abbrand
                _nurb = x >= _lwq > 0.0; _feuer[i] = None if _nurb else max(min(0.0, _feu0[i]), _feu0[i] - x)   # HOLZ_KLEIN_HAUS_V1: ein kleiner Ofen fuellt den Puffer nicht, er leert sich neben ihm weiter (_feu0 < 0)
                if _feuk is not None: _feuk[i] = None if _nurb else max(0.0, _feuk0[i] - x)
            s = pv - haus
            netz = 0.0; a_ein = 0.0; a_aus = 0.0; wp_el = 0.0; wp_th = 0.0; ohm = 0.0; exp_ = 0.0
            pfl = False   # NETZ_WP_V1: in diesem Viertel laeuft die WP als Pflicht-Lauf aus dem Netz
            if s < 0:
                # 1 Haushalt: Akku bis Floor, dann Netz
                defizit = -s
                a_aus = min(defizit, max(0.0, soc - floor_haus), e_max)   # V19: bis zur harten Grenze, nicht bis zur WP-Untergrenze
                soc -= a_aus
                netz = defizit - a_aus * 1.0
                s = 0.0
                grund = 'kein Ueberschuss'
            else:
                grund = ''
            # 1b V15 (Z5): das Auto. PV-Ueberschuss zuerst, dann der Akku bis auto_frei, Rest Netz.
            # V29: die FESTE Last der Ladung in jedem Viertel (V28: nur das laufende); auto_frei gilt fuer die ganze Ladung.
            auto_q = a_fest[i]
            if auto_q > 0:
                x = min(auto_q, max(0.0, s)); s -= x; r_ = auto_q - x
                y = min(r_, max(0.0, soc - (floor_haus if _aa else floor_kwh)), max(0.0, e_max - a_aus), af_rest) if r_ > 1e-9 else 0.0
                soc -= y; a_aus += y; netz += r_ - y; af_rest -= y
                R['auto'][i] = auto_q; R['auto_pv'][i] = x; R['auto_akku'][i] = y; R['auto_netz'][i] = r_ - y
                if i == 0: auto_split = [x, y, r_ - y]
            # 2 Akku bis Floor -- V26: plus die Reserve fuer erwartete Geraete bis zur naechsten Sonne (die WP macht Platz)
            fe = floor_eff[i]; res_lud = False
            if s > 0 and soc < fe:
                grund = 'Akku unter Floor hat Vorrang' if soc < floor_kwh else 'Akku fuer die erwartete Reserve hat Vorrang'
                x = min(s, (fe - soc) / eta, p_max); res_lud = soc + x * eta > floor_kwh + 1e-6 and fe > floor_kwh + 1e-6
                a_ein += x; soc += x * eta; s -= x
            # 2b V29: die WEICHE Last der Ladung -- evcc folgt dem PV-Ueberschuss ab der Mindestleistung, unter prioritySoc laedt zuerst
            # der Hausakku. Sie steht vor der WP (Rang b, Betreiber 29.09.) -- ausser die WP laeuft schon: die stoppt der Plan nicht, evcc
            # weicht ihr (Schritt 3b).
            s_vor_auto = s; w_auto = 0.0; wp_lief = wp_an
            if a_rest_w > 1e-6 and (i > 0 or auto0 <= 1e-9) and not wp_lief and s > 0:   # Viertel 0: laedt es nicht, startet evcc binnen 1 min
                x_p = min(s, max(0.0, min(a_prio, deckel_kwh) - soc) / eta, max(0.0, p_max - a_ein)) if soc < a_prio else 0.0
                if s - x_p - a_res >= a_pmin - 1e-9:   # nur wenn das Auto danach wirklich laedt -- sonst bleibt der Ueberschuss fuer die WP
                    a_ein += x_p; soc += x_p * eta; s -= x_p
                    w_auto = min(s - a_res, a_pmax, a_rest_w); s -= w_auto; a_rest_w -= w_auto
                    R['auto'][i] += w_auto; R['auto_pv'][i] += w_auto
            # 2c AKKU_VOR_WP_V1: vor der WP der Akku bis zum Bedarf fuer Abend und Nacht (nach dem Auto: dessen Rang bleibt wie V88)
            fw = floor_wp[i]; s_vor2c = s; avw_fehlt = 0.0
            if fw > fe + 1e-9 and s > 0 and soc < fw and not (wp_an and lauf < _mn):   # den Mindestlauf nimmt sie nicht (die Steuerung haelt ihn auch)
                avw_fehlt = fw - soc
                x = min(s, avw_fehlt / eta, max(0.0, p_max - a_ein)); a_ein += x; soc += x * eta; s -= x
            # 3 WP bis Decke (Tier 1 + Tier 2) -- V8: Start und Stopp an der unteren Schicht
            t_isg = t_u; _pk = puffer - _hs   # HEISS_OBEN_V1
            pel = wp_pel_kw(t_isg) * DT_H; pel_v = pel
            if _schuld and _wsw: _wlad = _wb < (_wwk['soll_c'] - 0.05 if _wlad else _wdan + 0.05 + _wwk['ab_q'][i] / P['ww_kwh_je_k'])   # WW_SCHWELLE_V1: laedt sie ihn, sobald sie laeuft? Mit der Zapfung des Viertels wie in _ww_d, sonst setzt ww_block den Lauf ein Viertel zu frueh
            if _schuld: _wlq[i] = _wlad
            _ws0 = _wsch + _wq[i] if _schuld and _wlad else 0.0   # WW_SCHULD_V1: so viel nimmt der Boiler, bevor der Puffer etwas bekommt
            if _stl < 1.0 and not _pf[i]:   # WP_STUFENLOS_V1 (V163): so viel, wie die Sonne traegt und in STUFENLOS_LAUF_H noch in den Speicher passt (sonst taktet sie am vollen Puffer), mindestens die kleinste Leistung; ein Pflicht-Lauf aus dem Netz laeuft voll
                pel_v = wp_pel_kw(max(t_isg, 35.0)) * DT_H; _pmin = pel_v * _stl   # die Nennaufnahme: die Gerade der Referenz-Pumpe faellt bei kaltem Ruecklauf, ein Verdichter mit vorgegebener Leistung nicht
                _kn = max(0, min(N, i + int(STUFENLOS_KNAPP_H / DT_H))); _knapp = puffer <= sum(_kd[i:_kn] if _nur_ww else [max(0.0, bedarf_p[k] + steh[k] - solar[k] - abbrand[k]) for k in range(i, _kn)])
                pel_v = min(pel_v, max(_pmin, (max(0.0, decke - _pk + _ws0) * DT_H / STUFENLOS_LAUF_H + max(0.0, _kd[i] if _nur_ww else bedarf_p[i] + steh[i] - solar[i] - abbrand[i])) / wp_cop(t_isg, E['guetegrad'], _tq(E, q, i))))
                pel = min(pel_v, max(_pmin, s + (min(tier2_frei(i, soc), e_max) if _knapp else 0.0)))
            will = False; g = ''; tier2 = 0.0
            if _wdir: _wd = _wd_q[i] = max(0.0, (_wwk['soll_c'] - _wb) * P['ww_kwh_je_k'] + _wwk['ab_q'][i])
            _wj = wp_an and lauf < _mn and (_wdt or i < _vorl) or _wdir and (_wlad or not _schuld) and (_wd >= 0.5 if wp_an else (_wd >= min(_rm1, _wdst) - 1e-9 and (i == 0 or _pf[i] or s >= pel) or _ru is not None and _pf[i] and _wd >= 0.5))   # WW_DIREKT_V1: der Boiler ist kalt genug fuer einen eigenen Lauf (oder im Lauf noch nicht fertig): dann zaehlt nicht, wie voll der Puffer ist
            if wp_fix is not None:   # V26: Anzeige-Plan -- die WP wie im Steuerplan (nur die Aufnahme muss ohne Netz gehen)
                tier2 = max(0.0, soc - floor_kwh); R['tier2'][i] = tier2
                will = bool(wp_fix[i]); g = 'Anzeige: WP wie im Steuerplan (%s)' % ('an' if will else 'aus')
                if E.get('_waermeplan') and wp_fix is E['_waermeplan']['wp']:   # WAERMEPLANER_V1: der Steuerplan selbst
                    tier2 = tier2_frei(i, soc); R['tier2'][i] = tier2   # dieselbe Freigabe des Akkus wie im bisherigen Steuerplan: jetzt die Live-Untergrenze, spaeter die des Hauses mit der Reserve
                    g = 'Optimierer: nicht jetzt' + (' (Lauf endet)' if wp_an else '') if not will else 'Tier 1: Ueberschuss %.2f kW >= Aufnahme %.2f kW' % (s / DT_H, pel / DT_H) if s >= pel else 'Optimierer: Tier 2 Akku %.1f kWh frei traegt %.2f kW' % (tier2, (pel - s) / DT_H)
                pfl = will and _pf[i]   # NETZ_WP_V1: im Anzeige-Plan dieselben Pflicht-Viertel wie im Steuerplan
            elif i < _KUEHLT_VIERTEL and _ru is not None and _ru[i] and E.get('wp_kuehlt'):   # WP_KUEHLT_V1
                g = 'kuehlt gerade'
            elif not heizen:
                g = 'kein Waermebedarf (Sommer-Block/Bedarf 0)'
            elif _ru is not None and (_ru[i] or not wp_an and any(_ru[i:i + _mn])):   # RUHE_V1 (V167): eine Regel des Hauses, sie gilt auch im Mindestlauf und im Pflicht-Viertel
                g = 'Ruhezeit bis %s' % ruhe_ende(_ru, q, i) if _ru[i] else 'gleich Ruhezeit, ein Lauf lohnt nicht mehr'
            elif E.get('wp_angehalten') is not None and not (wp_an and lauf < _mn):   # WP_ANHALTEN_V1 (V134): kein Start; ein Lauf endet nach dem Mindestlauf (auch ein Pflicht-Lauf aus dem Netz: bis dahin wie ohne Sperre, danach aus; der einzige Zweig der Sperre)
                g = E['wp_angehalten']['text'].replace(' (', ' \u00b7 ', 1).rstrip(')')   # die Kachel nimmt den Teil vor dem Mittelpunkt
            elif _pk >= decke + (_oa_k if _pf[i] else 0.0) and not _wj and not (wp_an and _pf[i] and _rdu[i] and _pk < _rdk):   # WW_JETZT_V1, RUHE_DURCH_V1
                g = 'Puffer an der Decke' if not (_ww_so or _nur_ww) else 'Warmwasser warm genug'   # WW_AUS_PUFFER_V1: geladen wird nur fuers Duschwasser
            elif i == 0 and _halt0 and s < pel and not _nur_ww and not _wj and not (_pf[i] and _rdu[i] and _pk < _rdk):   # LADEZIEL_HALT_V1: mit Sonne darf sie weiter
                g = 'Puffer an der Decke'
            elif auto_q > 0 and netz > 1e-6 and not (_pf[i] and _unetto):   # AUTO_NEBEN_WP_V1: wo die Waermepumpe Netz nehmen darf, gilt ihr Block auch neben dem Auto -- sonst fror ein Haus, das jede Nacht laedt, in genau den billigen Stunden
                g = 'Auto laedt aus dem Netz (die WP startet nicht)'
            elif not (_wj and not _wwk['holz_ww']) and _feuer is not None and _feuer[i] is not None and (puffer + _feuer[i] > decke - _rmin if _feuk is None else _pk + _feuk[i] > decke - (_rm1 if _pf[i] or s >= pel else _rmin) or (_pmax is not None and puffer + _feuer[i] + _rm1 > _pmax)) and not (wp_an and lauf < _mn):   # WP_NEBEN_HOLZ_V1: nach dem Feuer waere fuer sie kein Platz mehr (ein kleiner Ofen an einem grossen Haus fuellt den Puffer nie: dann laeuft sie daneben)
                g = 'Holzfeuer laedt den Puffer'
            elif wp_an and lauf >= _mn and t_u >= stopp_u + (_oa if _pf[i] else 0.0) and not _nur_ww and not _wj and not (_pf[i] and _rdu[i] and _pk < _rdk):
                g = 'Ziel unten erreicht (%.1f >= %.0f C)' % (t_u, stopp_u)
            elif (not wp_an) and raum0 is None and _pk >= start and not _nur_ww and not _wj:
                g = 'Puffer ueber Startrahmen %.0f kWh' % start
            elif (not wp_an) and raum0 is not None and i == 0 and E['puffer_kwh'] - _hs >= start and not _nur_ww and not _wj:
                g = 'Startrahmen live: Dreiklang %.0f >= %.0f kWh' % (E['puffer_kwh'], start)
            elif (not wp_an) and not _wj and (raum0 is not None or _nur_ww) and decke - _pk + _ws0 + (_oa_k if _pf[i] else 0.0) < min(_rpl[i], _rm1 * WW_KLEIN if i in ww_klein or _oa and _pf[i] else _rm1 if _pf[i] else _rms if s >= pel else _rmin):   # LAUF_KLEIN_V1, RUHE_VOLL_V1
                g = (('Platz bis Ziel %.1f kWh < %.0f (ein Lauf lohnt nicht)' if _rmin >= 5.0 and not _unetto else 'Platz bis Ziel %.1f kWh < %.1f (ein Lauf lohnt nicht)') if not (_ww_so or _nur_ww) else 'Warmwasser fehlt %.1f kWh, ein Lauf lohnt ab %.1f') % (decke - _pk + _ws0, _rmin)
            elif (not wp_an) and t_u > (max(schranke, stopp_u) if _oa and _pf[i] else schranke) and not _nur_ww and not _wj:
                g = 'unten %.1f C > Startschranke %.0f C (kein Platz fuer die WP)' % (t_u, schranke)
            elif (not wp_an) and pause < _pp['min_pause_viertel']:
                g = 'Pause < %d min' % (_pp['min_pause_viertel'] * 15)   # MINUTEN_HAUS_V1
            elif _pf[i] and (wp_an or _pf_rest[i] >= _mn):   # NETZ_WP_V1: Pflicht-Block (Holz aus) -- eine Regel, der Optimierer schaltet ihn nicht ab
                will = True; pfl = True; g = ('Urlaub: Notlauf aus dem Netz (%.1f ct)' if _uaq <= i < _uvq else 'Urlaub: Vorheizen aus dem Netz (%.1f ct)' if _uvq <= i < _uiq and not _gbs and not _unb
                                              else 'Warmwasser: Lauf aus dem Netz (%.1f ct)' if _ww_so or _nur_ww or (_wdt if wp_an else _wj and decke - _pk < _rm1)
                                              else 'Eigene Regelung: Lauf aus dem Netz (%.1f ct)' if _gbs   # SELBST_HEIZT_V1
                                              else 'Haus: Lauf aus dem Netz (%.1f ct)' if _unetto   # VORLAUF_FREMD_V1 (V157): ein fremdes Haus kennt den Schalter 'Holz aus bis' nicht
                                              else 'Holz aus: Pflicht-Lauf aus dem Netz (%.1f ct)') % preis[i]   # URLAUB_V1: dieselbe Regel, eigener Text
                if (_ww_so or _nur_ww or _unetto) and s >= pel: g = 'Tier 1: Ueberschuss %.2f kW >= Aufnahme %.2f kW' % (s / DT_H, pel / DT_H)   # WW_AUS_PUFFER_V1: der Block liegt in der Sonne; V161: auch fuers Haus (vorher stand 'aus dem Netz' an Laeufen, die nur Sonne brauchten)
            elif opt and not (wp_an and lauf < _mn) and (_fq.append(i) or not wunsch[i]):   # _fq: KERN_SCHNELL_V1
                g = 'Optimierer: nicht jetzt' + (' (Lauf endet)' if wp_an else '')
            elif opt and (not wp_an) and pv < P['opt_tag_pv_kwh']:
                g = 'Optimierer: Start nur bei Tag (die Live-Startbedingung verlangt Sonne)'
            else:
                tier2 = tier2_frei(i, soc) if not _spar or wp_an and lauf < _mn or s + min(max(0.0, soc - _gu), e_max) >= pel else 0.0   # KERN_SCHNELL_V1: mehr als bis zur Untergrenze gibt tier2_frei nie
                R['tier2'][i] = tier2
                pk_j = None
                if s >= pel and pk_pv25 is not None and not wp_an and not _wj:   # WW_JETZT_V1: kaltes Duschwasser wartet nicht auf die Mittagsspitze; WP_PEAK_V1: erst fragen, ob ein spaeterer Start sicher und besser ist
                    pk_j, pk_x = peak_waehle(i, q, puffer, pv_kwh, pk_pv25, last_kwh, a_plan, pk_zu, kmin_x, decke, pk_pel, pk_th, vorher=pk_vor, mn=_mn)
                    if pk_j is not None: pk_vor = q[pk_j]   # PEAK_MITTEL_V1: die spaeteren Viertel desselben Plans halten diese Wahl
                    if i == 0:
                        pk['entscheid'] = ('wartet' if pk_j > 0 else 'jetzt') if pk_j is not None else 'Regel: %s' % pk_x
                        if pk_j is not None:
                            pk.update({'start': iso(pk_x['start']), 'spaetestens': iso(pk_x['spaetestens']), 'lauf_min': pk_x['lauf_min'], 'starts_ok': pk_x['starts_ok'],
                                       'wahl': pk_x['wahl'], 'mittel_kw': pk_x['mittel_kw']})   # PEAK_MITTEL_V1
                if pk_j is not None and pk_j > i:
                    g = 'Peak: wartet auf die Mittagsspitze ab %s (Lauf ~%d min, spaetestens %s)' % (
                        pk_x['start'].strftime('%H:%M'), pk_x['lauf_min'], pk_x['spaetestens'].strftime('%H:%M'))
                elif s >= pel:
                    will = True; g = 'Tier 1: Ueberschuss %.2f kW >= Aufnahme %.2f kW' % (s / DT_H, pel / DT_H)
                elif s + min(tier2, e_max) >= pel:
                    if opt:
                        will = True; g = 'Optimierer: Tier 2 Akku %.1f kWh frei traegt %.2f kW' % (tier2, (pel - s) / DT_H)
                    else:
                        noetig, t1, p_dann = tier2_noetig(i, puffer, pel)
                        if noetig or (wp_an and lauf < _mn):
                            will = True; g = 'Tier 2: Akku %.1f kWh frei traegt %.2f kW%s' % (tier2, (pel - s) / DT_H, '' if t1 else ' (kein Tier-1-Fenster im Horizont)')
                        else:
                            g = ('Tier 2 wartet auf Tier 1 ab %s (Puffer reicht bis dahin: %.0f kWh)' % (t1.strftime('%d.%m. %H:%M'), p_dann)) if not (_ww_so or _nur_ww) else 'Tier 2 wartet auf Tier 1 ab %s (Warmwasser reicht bis dahin)' % t1.strftime('%d.%m. %H:%M')
                elif wp_an and lauf < _mn:
                    will = True; g = 'Mindestlaufzeit' if _mn == 2 else 'Mindestlaufzeit %d min' % (_mn * 15); pfl = i < _nrest   # NETZ_WEITER_V1: der Rest aus dem Netz
                else:
                    g = ('kein Ueberschuss' if s / DT_H < 0.05 else 'Ueberschuss %.2f reicht nicht fuer %.2f kW' % (s / DT_H, pel / DT_H)) if _ohne_akku else ('kein Ueberschuss und Akku am Floor' if soc - wp_floor_q[i] < 0.01 else 'kein Ueberschuss, Tier 2 leer: der Haushalt braucht den Akku bis zum naechsten Vollstand') if tier2 < 0.01 else 'Ueberschuss %.2f + Tier 2 %.1f kWh reichen nicht fuer %.2f kW' % (s / DT_H, tier2, pel / DT_H)
            if will and not wp_an and wp_fix is None and not pfl:   # MINLAUF_AKKU_V1: ein neuer Start nur, wenn der ganze Mindestlauf ohne Netz geht
                ml_b, ml_f = minlauf_bedarf(i, s, pel, tier2, soc, a_aus)
                if ml_b > ml_f + 1e-6:
                    will = False; g = 'Mindestlauf aus dem Akku nicht gedeckt (%.2f kWh noetig, %.2f frei)' % (ml_b, ml_f) if not _ohne_akku else 'Ueberschuss reicht nicht fuer einen Mindestlauf'
            if will:
                cop = wp_cop(t_isg, E['guetegrad'], _tq(E, q, i)); _wa = 1.0
                if _pmax is not None or _pf[i] and _rdu[i]:   # RUHE_DURCH_V1; PUFFER_LITER_V1 (V156): in einem kleinen Puffer oder Speicher ist sie mitten im Viertel fertig -- gebucht wird der Teil bis zur Decke (gefragt wurde nach der vollen Aufnahme)
                    _wa = decke - _pk + _ws0 + (_kd[i] if _nur_ww else bedarf_p[i] + steh[i] - solar[i] - abbrand[i]); _wa = max(_wa, _wd * _wf[i] if _wdir and (_wlad or not _schuld) else _wa); _wa = min(1.0, max(0.02 if _pf[i] and _rdu[i] else 0.2, _wa / max(1e-9, _rvf[i] * min(pel * cop, pth_q if pth_q is not None else pel * cop))))
                aus_pv = min(s, pel * _wa); rest = pel * _wa - aus_pv
                aus_akku = 0.0 if pfl else min(rest, tier2, max(0.0, soc - wp_floor_q[i]), e_max - a_aus)   # V30: jetzt Live-, spaeter statische Untergrenze; NETZ_WP_V1: im Pflicht-Viertel nie aus dem Akku
                if rest - aus_akku > 1e-6 and not pfl:
                    will = False; g = 'Aufnahme nicht ohne Netz deckbar'
                else:
                    s -= aus_pv; soc -= aus_akku; a_aus += aus_akku
                    R['wp_akku'][i] = aus_akku   # V6
                    if pfl and _gbs and s + aus_pv < pel - 1e-9: _selbst.append(i)   # SELBST_HEIZT_V1: diesen Lauf beginnt ihr eigener Regler, die App hebt hier nicht an; frei ist nur, wo die Sonne sie ganz traegt
                    if pfl and _abw and (_gbs or R['auto'][i] <= 1e-9):   # AKKU_NEBEN_WP_V1 (laedt das Auto, haelt der Akku wie bisher: es steht im billigsten Strom): der Akku traegt Haushalt und Waermepumpe, solange er kann; in den billigen Vierteln haelt ihn danach halten_im_plan
                        aus_akku = min(rest, max(0.0, soc - floor_haus), max(0.0, e_max - a_aus)); soc -= aus_akku; a_aus += aus_akku
                        R['wp_akku'][i] = aus_akku; netz += rest - aus_akku; R['wp_netz'][i] = rest - aus_akku; _neb.append(i)
                    elif pfl:   # NETZ_WP_V1: der Rest der Aufnahme aus dem Netz; der Akku haelt -- was Haushalt und Auto in Schritt 1 aus ihm nahmen, kommt aus dem Netz
                        netz += rest; R['wp_netz'][i] = rest
                        if a_aus > 1e-12:
                            soc += a_aus; netz += a_aus
                            if R['auto_akku'][i] > 0.0:
                                af_rest += R['auto_akku'][i]; R['auto_netz'][i] += R['auto_akku'][i]; R['auto_akku'][i] = 0.0
                                if i == 0: auto_split = [auto_split[0], 0.0, auto_split[1] + auto_split[2]]
                            a_aus = 0.0
                    wp_el = pel * _wa; wp_th = wp_el * cop
                    if pth_q is not None and wp_th > pth_q * _wa:   # PTH_DECKE_V1: hoechstens die Decke des Kennfelds, P_el bleibt
                        wp_th = pth_q * _wa
                    wp_th *= _rvf[i]   # RUHE_RESERVE_V1
                    if _stl < 1.0: R.setdefault('wp_pel_kw', [0.0] * N)[i] = pel / DT_H; R.setdefault('wp_max_kw', [0.0] * N)[i] = pel_v / DT_H; R.setdefault('wp_min_kw', [0.0] * N)[i] = (min(pel_v, _pmin) if not _pf[i] else pel) / DT_H   # WP_STUFENLOS_V1 (V163)
                    if not wp_an: start_um = start_um or q[i]
                    if _wj: _wdt = _wdt or not wp_an; _wwl.add(i)
                    elif not wp_an: _wdt = i in ww_klein   # WW_KLEIN_V1: auch der kleine Start haelt seinen Mindestlauf
                    wp_an = True; lauf += 1; pause = 0
            if not will:
                if wp_an: pause = 0
                wp_an = False; lauf = 0; pause += 1
                if w_auto > 1e-6 and wp_fix is None and s_vor_auto >= pel and g.startswith(('kein Ueberschuss', 'Ueberschuss ', 'Tier 2 wartet', 'Aufnahme nicht')):
                    g = 'Auto vor WP: das Auto nimmt %.1f kW PV-Ueberschuss' % (w_auto / DT_H)   # V29: ohne das Auto haette der Ueberschuss gereicht
            if opt and _fq and _fq[-1] == i and (will or not wunsch[i]) and (wp_lief or pv >= P['opt_tag_pv_kwh']): _fw.append(i)   # KERN_SCHNELL_V1: hier hat der Wunsch gewirkt (nachts startet sie so oder so nicht, und ein Wunsch, der nicht ging, ist wie keiner)
            # 3b V29: lief die WP schon, nimmt das Auto den Rest-Ueberschuss (dieselbe Regel wie 2b)
            if a_rest_w > 1e-6 and (i > 0 or auto0 <= 1e-9) and wp_lief and s > 0:
                x_p = min(s, max(0.0, min(a_prio, deckel_kwh) - soc) / eta, max(0.0, p_max - a_ein)) if soc < a_prio else 0.0
                if s - x_p - a_res >= a_pmin - 1e-9:
                    a_ein += x_p; soc += x_p * eta; s -= x_p
                    w3 = min(s - a_res, a_pmax, a_rest_w); s -= w3; a_rest_w -= w3
                    R['auto'][i] += w3; R['auto_pv'][i] += w3
            # 4 Akku bis Deckel
            if s > 0 and soc < deckel_kwh:
                x = min(s, (deckel_kwh - soc) / eta, p_max - a_ein)
                if R['auto'][i] <= 1e-9 and (not pfl or i in _neb):   # DROSSEL_IM_PLAN_V1 (NETZ_WP_V1: im Pflicht-Viertel keine Drossel, ausser der Akku steht neben ihr): das Laden des Viertels hoechstens die Drossel (Auto laedt: keine)
                    _x0 = x; _kq = None if _dr is None else _dr.kappe(i, _soc0); _kg = _kq is not None and x > _kq - a_ein
                    if _kg:
                        x = max(0.0, _kq - a_ein); _n_gedr += 1
                    _vier.append((i, _soc0, _x0, a_ein, x, _kg))   # KERN_SCHNELL_V1
                a_ein += x; soc += x * eta; s -= x; _x4 += x
            # 5 Ohmpilot bis 52 C
            _w_sz = _w_az = 0.0   # WW_SPEICHER_V1: zurueck in den Puffer (je Viertel, beide Durchlaeufe gleich)
            if _ww_sol is not None or _ww_abb is not None:   # WW_SPEICHER_V1: was Solar und Abbrand laut Vorschau ins Warmwasser geben -- hoechstens bis max_c; was dort keinen Platz hat (der Heizstab war schneller als die Vorschau), geht in den Puffer zurueck, wenn die Kette ihn hat (Energie bleibt)
                if _ww_sol is not None:
                    x = min(_ww_sol[i], max(0.0, (_wwk['solar_max_c'] - ww) * P['ww_kwh_je_k'])); ww += x / P['ww_kwh_je_k']; R['ww_solar'][i] = x
                    if _wwk['solar_rest']: _w_sz = _ww_sol[i] - x
                if _ww_abb is not None:
                    x = min(_ww_abb[i], max(0.0, (_wwk['max_c'] - ww) * P['ww_kwh_je_k'])); ww += x / P['ww_kwh_je_k']; R['ww_abbrand'][i] = x
                    if _wwk['holz_rest']: _w_az = _ww_abb[i] - x
            ohm_p = 0.0   # WW_SPEICHER_V1: Heizstab im Puffer (seine Waerme geht unten in den Puffer)
            if _wwk['heizstab_puffer']:
                if s > 0:   # Platz bis zur Decke nach dem, was der Puffer in diesem Viertel ohnehin bekommt (WP, Solar, Abbrand, Verbrauch)
                    x = min(s, P['ohm_p_kw'] * DT_H, max(0.0, _dkh - ((puffer + wp_th + solar[i] + abbrand[i] + _w_sz + _w_az - bedarf_p[i] - steh[i]) if not _nur_ww else (_pr + solar[i] + abbrand[i] + _w_sz + _w_az - steh[i])))); ohm = x; ohm_p = x; s -= x
            elif s > 0 and ww < _wwk['hs_grenze_c']:   # WW_SPEICHER_V1: ohne Kennwert max_c die Grenze des Heizstabs wie V148 (P['ohm_grenze_c'])
                x = min(s, P['ohm_p_kw'] * DT_H)
                if _wwk['hs_kappe']: x = min(x, (_wwk['hs_grenze_c'] - ww) * P['ww_kwh_je_k'])   # WW_SPEICHER_V1: mit Kennwert max_c genau bis dorthin (ohne: wie V148 das ganze Viertel)
                ohm = x; s -= x; ww += x / P['ww_kwh_je_k']
            if _nur_ww:   # WP_WW_V1 (V156): was die Waermepumpe gab (ihre Waerme zaehlt bei Warmwasser-Temperatur weniger, _wf) und was verbraucht wurde
                ww = max(20.0, ww + (wp_th / _wf[i] - _wwk['ab_q'][i]) / P['ww_kwh_je_k'])
            elif _wwk['wp_ww']:   # WP_WW_V1: die WP haelt soll_c; nur was darueber liegt, verbraucht sich. Der Heizstab heizt nur zwischen soll_c und seiner Grenze
                # (hs_grenze_c, hoechstens P['ohm_grenze_c']); ist soll_c so hoch wie die Grenze, plant er nichts mehr -- gewollt: die Steuerung des Heizstabs kennt nur diese Grenze
                ww = max(_wwk['soll_c'], ww - _wwk['ab_q'][i] / P['ww_kwh_je_k'])
            elif _wwk['aus_puffer']:   # WW_AUS_PUFFER_V1: der Puffer laedt nach, bis soll_c, hoechstens bis WW_ABSTAND_K unter Puffer oben und nur aus dem, was er hat
                ww -= _wwk['ab_q'][i] / P['ww_kwh_je_k']
                _w_pu = min(max(0.0, (min(_wwk['soll_max'], _po - WW_ABSTAND_K) - ww) * P['ww_kwh_je_k']), max(0.0, puffer)); ww = max(20.0, ww + _w_pu / P['ww_kwh_je_k'])
            else:
                ww = max(20.0, ww - _wwk['ab_q'][i] / P['ww_kwh_je_k'])   # WW_SPEICHER_V1: V148 P['ww_abfluss_kwh_h'] * DT_H je Viertel (ohne Kennwert derselbe Ausdruck)
            if _ng_ww: ww = max(ww, _wwk['min_c'])   # NACHGEHEIZT_V1
            # 6 Export
            exp_ = max(0.0, s)
            # Waerme
            puffer_neu = puffer + wp_th + solar[i] + abbrand[i] - bedarf_p[i] - steh[i]
            if ohm_p:   # WW_SPEICHER_V1: Heizstab im Puffer (sonst 0, V148 unveraendert)
                puffer_neu += ohm_p
            if _w_sz or _w_az:   # WW_SPEICHER_V1: was im Warmwasser keinen Platz fand (sonst 0, V148 unveraendert)
                puffer_neu += _w_sz + _w_az
            if _wdir:   # WW_DIREKT_V1: der Bedarf des Boilers steht im Viertel, in dem er abkuehlt. Ist der Puffer dann leer, bleibt es seine Schuld: die Waermepumpe zahlt sie, sobald sie laeuft (vorher wurde sie vergessen, und ihre Waerme zaehlte im Boiler und im Puffer)
                _wdx = _wsch + _wq[i]; _wsch += _wq[i]   # WW_SCHULD_V1: immer, nicht nur bei leerem Puffer
                x = min(_wsch, wp_th) if not _schuld else min(_wsch, wp_th, _wd * _wf[i]) if _wlad else 0.0; puffer_neu -= x; _wsch -= x   # nie mehr, als der Boiler noch nimmt (Sonne und Holz heizen ihn auch)
                if not _schuld: x = min(max(0.0, -puffer_neu), _wn[i] * _wf[i]); puffer_neu += x; _wsch += x
                _wdx = max(0.0, _wdx - _wsch)   # so viel ging an den Boiler, ohne durch den Puffer zu gehen
            _w_ab = 0.0
            if _wn_p is not None:   # WW_AUS_PUFFER_V1: im Bedarf steht, was der Speicher ziehen wollte (_wn_p) -- der Puffer verliert, was er wirklich gab; im Abbrand deckt das Holz denselben Anteil wie beim Haus
                _w_ab = _w_pu - _wn_p[i]; R['ww_puffer'][i] = _w_pu
                puffer_neu -= _w_ab * (bedarf_p[i] / bedarf[i] if bedarf[i] > 1e-9 else 1.0)
            _pra = _pr
            if _nur_ww:   # WP_WW_V1 (V156): der echte Puffer bekommt Solar, Abbrand und Heizstab und verliert Stehverlust und, was er selbst zapft; das Konto nicht
                _pr = max(0.0, _pr + solar[i] + abbrand[i] + _w_sz + _w_az + ohm_p - steh[i] - (_wwk['kombi_q'][i] if _wwk['kombi_q'] is not None else 0.0)); puffer_neu = _konto_w(i, ww)
            if _ng_pu: puffer_neu = max(puffer_neu, kmin_q[i])   # NACHGEHEIZT_V1: die andere Heizung haelt ihn an der Grenze
            _zv = 0.0
            if _pmax is not None and solar[i] + abbrand[i] + _w_sz + _w_az > 0.0:   # PUFFER_LITER_V1: siehe _pmax
                _zv = min(solar[i] + abbrand[i] + _w_sz + _w_az, max(0.0, (puffer_neu - max(_pmax, puffer)) if not _nur_ww else (_pr - max(_pmax, _pra))))
                if not _nur_ww: puffer_neu -= _zv
                else: _pr -= _zv
            holz = 0.0
            if HOLZ_LADUNG:   # HOLZ_LADUNG_V1 (18.10.2026): Holz nur als ganze Ladung, gesetzt von plane(); hier nur ihr Verlauf
                if _lad_q[i] > 0 and _nur_ww:   # WP_WW_V1 (V156): zuerst der Warmwasserspeicher (wenn die Kette ihn hat), der Rest in den echten Puffer; das Haus nimmt nichts
                    x = max(0.0, (_wwk['max_c'] - ww) * P['ww_kwh_je_k']) if _wwk['holz_ww'] else 0.0
                    holz = min(_lad_q[i], x + (max(0.0, _dkh - _pr) if _wwk['holz_rest'] else 0.0)); x = min(x, holz); holz_kwh += holz; _pr += holz - x
                    if _wwk['holz_ww']: ww += x / P['ww_kwh_je_k']; R['ww_holz'][i] += x; puffer_neu = _konto_w(i, ww)
                    if holz_ab is None and holz > 0: holz_ab = q[i]
                elif _lad_q[i] > 0:
                    if HOLZ_BRUTTO:   # HOLZ_BRUTTO_V1: die Ladung deckt das Haus mit (brutto), der Puffer steigt um die Ladung
                        holz = min(_lad_q[i] + min(bedarf_p[i], _hhq), max(0.0, _dkh - puffer_neu)); holz_haus += min(holz, bedarf_p[i], _hhq)
                    else:
                        holz = min(_lad_q[i], max(0.0, _dkh - puffer_neu))
                    puffer_neu += holz; holz_kwh += holz
                    if holz_ab is None and holz > 0: holz_ab = q[i]
                    if _wwk['holz_ww'] and holz > 0:   # WW_SPEICHER_V1: der Kessel laedt zuerst das Warmwasser (Vorrang), der Puffer bekommt den Rest
                        x = min(holz, max(0.0, (_wwk['max_c'] - ww) * P['ww_kwh_je_k'])); ww += x / P['ww_kwh_je_k']; puffer_neu -= x; R['ww_holz'][i] += x
                _hbv = _hb and i > 0; _hki = _hkl and i < _nib and (_ugap is None or not _ugap[0] <= i < _ugap[1]) and bedarf[i] > _hhq and (_lad_q[i] > 0.0 or _abb_b[i] > 0.0); _hb = _hbn and (R['ww_holz'][i] >= 0.5 * holz > 0.0 or _ww_abb is not None and R['ww_abbrand'][i] >= 0.5 * _abb_b[i] > 0.0) or _hki; _hbq[i] = _hb   # GETRENNT_VERSORGT_V1: in diesem Viertel heizt das Feuer den Boiler, nicht das Haus; HOLZ_KLEIN_HAUS_V1 (_hki): der Ofen reicht dem Haus nicht. Nur, solange sie Netz nehmen darf (vor der Frist, nicht zwischen Frist und Urlaub)
                if _sx > 0.0: _sx = min(_sx, puffer); x = min(_sx, max(0.0, puffer_neu - puffer)); puffer_neu -= x; _sx -= x   # SCHICHT_WEICH_V1: was der Puffer dazubekommt (Holz, Waermepumpe, Sonne), fuellt zuerst, was der Start nur geliehen hat; laeuft er leer, ist auch das Geliehene verbraucht
                if _unetto and _pp['im_kern'] and urlaub is not None and i == _uaq and _uaq < _uvq: _lk_start = None; _lk_n = 0   # URLAUB_PREIS_V1: im Absenken zaehlt die Notgrenze fuer sich, auch wenn es schon vorher zu kalt war -- sonst kam bis zum Vorheizen kein Notblock
                if puffer_neu < kmin_q[i]:
                    _fehlt[i] = kmin_q[i] - puffer_neu
                    R['defizit'][i] = max(0.0, -puffer_neu)   # UEBERBRUECKUNG_PREIS_V1
                    puffer_neu = max(0.0, puffer_neu)
                    if _rv:   # RAUM_VORSCHAU_V1: unter der Holz-Grenze kuehlt das Haus mit tau gegen die Aussentemperatur des Waermeplans
                        _rv_t -= (_rv_t - _rv_ta[i]) / _rv_tau * DT_H; _rv_min = min(_rv_min, _rv_t)
                        if _rv_t < _rv_gq[i] and _rv_unter is None: _rv_unter = q[i]   # URLAUB_V1: im Absenken die Notgrenze
                    if _hbv and _lad_q[i] <= 0.0 and _abb_b[i] <= 0.0: _ep_i = None; _ep_n = 0; _lk_start = None; _lk_n = 0; unter_q = 0   # GETRENNT_VERSORGT_V1: mit dem Feuer endet die Strecke, danach zaehlt eine neue
                    if _bm and _abb_b[i] > 0 and not _hb:   # BRUECKE_MAX_V1: ein laufender Abbrand ist die Ladung -- die Strecke endet, eine neue zaehlt erst danach
                        _ep_i = None; _ep_n = 0
                    elif _unetto and _lad_q[i] > 0 and not _hb:   # NACH_LADUNG_V1 (V157): dasselbe fuer eine geplante Ladung an einem fremden Haus: solange sie brennt, heizt sie das Haus mit. Hob eine kleine Ladung den Puffer nicht ueber die Grenze, endete die Strecke vorher nie, und der Plan rief weder das naechste Holz noch die Waermepumpe
                        _ep_i = None; _ep_n = 0; _lk_start = None; _lk_n = 0; unter_q = 0
                    elif _bm and not (_uaq <= i < _uvq):   # BRUECKE_MAX_V1: die Strecke zaehlt ab ihrem Beginn (auch vor dem Plan); URLAUB_V1: nicht im Absenken
                        if _ep_i is None: _ep_i = i; _ep_n = 0
                        _ep_n += 1
                        if _ep_n * DT_H > _bm_h + 1e-9 and _luecke_i is None and _ep_i > _ep_ab and (_ep_i > netz_ab or i >= _nib or (_ugap is not None and _ugap[0] <= i < _ugap[1])): _luecke_i = _ep_i; _bm_grund = 'hoechstens %g h' % _bm_h   # URLAUB_V1: _ugap
                    if not _rna[i] and ((_rv_t >= _rv_gq[i]) if _rv else ((_uaq <= i < _uvq) or ((not traeg_aus) and _raum_ok and (unter_q + 1) * DT_H <= TRAEG_H + 1e-9))):   # TRAEG_V1 / RAUM_VORSCHAU_V1; URLAUB_V1: ohne Raum kein Notblock
                        unter_q += 1; traeg_bis = q[i]
                    else:   # Luecke: das Haus ueberbrueckt nicht mehr
                        if _lk_start is None: _lk_start = i
                        _lk_n += 1
                        if _lk_n * DT_H >= (_rna_h if _rna[i] else _lk_h) - 1e-9 and _luecke_i is None:
                            if _uaq <= i < _uvq:   # URLAUB_V1: im Absenken nur die Notgrenze des Raums, ab dem Beginn der Strecke
                                if _lk_start > netz_ab or i >= _nib: _luecke_i = _lk_start; _bm_grund = 'Raum'
                            elif not _bm: _luecke_i = _lk_start
                            elif _ep_i is not None and (_ep_i > _ep_ab or _hki) and (_ep_i > netz_ab or i >= _nib or (_ugap is not None and _ugap[0] <= i < _ugap[1])): _luecke_i = _ep_i; _rna_l = _rna[i]; _bm_grund = 'Raum' if not _rna_l else 'hoechstens %g h' % _rna_h   # BRUECKE_MAX_V1: auch die Raumgrenze ab Streckenbeginn; URLAUB_V1: _ugap
                else:
                    unter_q = 0; _lk_start = None; _lk_n = 0
                    if _bm: _ep_i = None; _ep_n = 0   # BRUECKE_MAX_V1: die Strecke ist zu Ende
                    if _rv and urlaub is not None:   # URLAUB_V1: das Haus folgt der Absenkung mit tau; ab dem Vorheizen steigt es 1 K je URLAUB_H_JE_K
                        if _uaq <= i < _uvq: _rv_t += (_utz - _rv_t) / _rv_tau * DT_H
                        elif i >= _uvq and not _unb and _rv_t < URLAUB_T_NORMAL_C + _hoff: _rv_t = min(URLAUB_T_NORMAL_C + _hoff, _rv_t + DT_H / URLAUB_H_JE_K)
            elif puffer_neu < kmin_q[i]:
                if (not traeg_aus) and (unter_q + 1) * DT_H <= TRAEG_H + 1e-9:   # TRAEG_V1: das Haus ueberbrueckt, der Puffer bleibt >= 0
                    unter_q += 1; R['defizit'][i] = max(0.0, -puffer_neu); puffer_neu = max(0.0, puffer_neu); traeg_bis = q[i]   # UEBERBRUECKUNG_PREIS_V1
                else:
                    holz = kmin_q[i] - puffer_neu; puffer_neu = kmin_q[i]
                    if holz_ab is None: holz_ab = q[i]
                    holz_kwh += holz
            else:
                unter_q = 0
            if _ww_pu or _nur_ww or _hww:   # HOLZ_BOILER_V1; WW_AUS_PUFFER_V1 / WP_WW_V1 (V156): reicht das Duschwasser? _kalt = was zu kalt gezapft wuerde (kWh), _kt = wie weit es fehlt (Anteil von ww_luecke_k)
                _kalt = _kt = 0.0
                if _ww_pu:   # Puffer oben nach diesem Viertel (laedt die Waermepumpe den Speicher direkt, der echte Puffer): sie macht ihn hoechstens ziel_c warm, andere Waerme hebt ihn darueber, so weit sie reicht
                    _p0, _p1 = (puffer, puffer_neu) if not _nur_ww else (_pra, _pr); _qx = holz + abbrand[i] + solar[i] + _w_sz + _w_az + ohm_p; _qm = _qmx
                    if _ps is not None: _ps = puffer_schichten_weiter(_ps, _p1, max(0.0, wp_th - _wdx), E['ziel_c'], _qx, _qm, P['holz_t_bezug_c'] + kmin_q[i] / P['holz_kwh_je_k'] - 5.0); _po = _ps[0]   # PUFFER_SCHICHTEN_V1: der Ruecklauf rund 5 K unter dem, was das Haus braucht
                    else: _po = puffer_oben_weiter(_po, _p0, _p1, min(_qm, max(_po, E['ziel_c']) + _qx / (_pz * P['holz_kwh_je_k'])) if _wwk['wp_puffer'] else _qm, _pz)
                    if _ng_pu and _wwk['oben_min'] is not None: _po = max(_po, _wwk['oben_min'])   # NACHGEHEIZT_V1
                    R['puffer_oben'][i] = _po
                    if _wwk['kombi_q'] is not None and _po < _kombi_min - _wtol:
                        _kalt += _wwk['kombi_q'][i]; _kt = max(_kt, (_kombi_min - _po) / ww_luecke_k(_kombi_min - WW_ABSTAND_K)); _wl_s = max(_wl_s, (_kombi_min - _po) / max(0.5, _kombi_min - WW_ABSTAND_K - WW_DUSCH_C - WW_RAND_K)); _wl_w[0] |= _wwk['wp_oben'] and not _nur_ww; _wl_w[1] = True
                if (_wwk['aus_puffer'] or _nur_ww or _hww) and ww < _wwk['min_c'] - _wtol:
                    _kalt += _wwk['ab_q'][i]; _kt = max(_kt, (_wwk['min_c'] - ww) / ww_luecke_k(_wwk['min_c'])); _wl_s = max(_wl_s, (_wwk['min_c'] - ww) / max(0.5, _wwk['min_c'] - WW_DUSCH_C - WW_RAND_K)); _wl_w[0] |= _nur_ww or _wwk['wp_dusch']; _wl_w[1] |= _wwk['aus_puffer'] or _wwk['holz_ww']
                if not (_wwk['kombi_q'] is not None and _po < _kombi_min - 1e-9 or (_wwk['aus_puffer'] or _nur_ww or _hww) and ww < _wwk['min_c'] - 1e-9) or urlaub is not None and _udq <= i < _uiq: _wl_e = None; _wl_f = False
                elif _wl_e is None: _wl_e = i   # WW_FRUEH_V1: ab hier unter der Grenze, vielleicht noch im Spielraum
                if urlaub is not None and _udq <= i < _uiq: _kt = 0.0   # URLAUB_V1: in der Abwesenheit duscht niemand -- gezaehlt wird ab der Ankunft
                if _hwb and _ww_abb is not None and R['ww_abbrand'][i] > 0.0: _kt = 0.0   # GETRENNT_VERSORGT_V1: das Feuer, das schon brennt, waermt ihn gerade -- ein zweites ruft er nicht; bleibt er danach zu kalt, zaehlt es ab dann
                if _hbf and i > 0 and _lad_q[i - 1] > 0.0 >= _lad_q[i]: _wl_f = True; _wl_i = None; _wl_n = _wl_k = 0; _wl_t = _wl_s = 0.0   # GETRENNT_VERSORGT_V1: ein kleines Feuer macht einen grossen Boiler nicht warm genug -- danach zaehlt eine neue Strecke, sonst riefe ihn bis zum Ende des Plans niemand mehr
                if _kt > 0.0:
                    R['defizit'][i] += _kalt   # zu kaltes Duschwasser kostet wie eine kalte Heizung
                    if _wl_i is None: _wl_i = i
                    if i == 0: _wl_0 = _wl_w[0]   # NETZ_BLEIBT_V1: schon jetzt zu kalt, und die Waermepumpe kann helfen
                    if i == 0: _wl_n = _ww_kq   # WW_KALT_SEIT_V1: so lange ist es schon zu kalt -- nicht je Lauf neu zaehlen
                    _wl_n += 1; _wl_t = max(_wl_t, _kt); _wl_k += (_po - WW_ABSTAND_K if _wwk['kombi_q'] is not None else ww) < WW_DUSCH_C - 1e-9
                    if (HOLZ_LADUNG and (_wl_n * DT_H >= WW_LUECKE_H - 1e-9 and _wl_t >= 1.0 - 1e-9 or _ww_nw and _wl_n * DT_H >= WW_LUECKE_NETZ_H - 1e-9 and _wl_s >= 1.0 - 1e-9
                                        or _ww_nw and _wp0 and _wl_i * DT_H <= _WW_LAUF[2] and _wl_n * DT_H >= _WW_LAUF[0] - 1e-9 and _wl_s >= _WW_LAUF[1] - 1e-9) and _luecke_i is None and _wl_i > _ep_abw
                            and (_wl_i > _nabw or i >= _nibw)):
                        _luecke_i = _wl_i; _luecke_d = _wl_i - 1 if urlaub is not None and _wl_i == _uiq and _uiq > 0 else _wl_i   # URLAUB_V1: warm bis zur Ankunft (der Block liegt davor)
                        _bm_grund = 'Warmwasser'; _ww_l = {'netz': _wl_w[0], 'holz': _wl_w[1], 'ab': _wl_i if _wl_e is None else _wl_e, 'ab_holz': _wl_i if _wl_e is None or _wl_f else _wl_e}   # wer kann helfen? Der Netz-Block liegt vor dem Beginn der Strecke (warm bleiben statt 4 h kalt)
                    if _gbs and _ww_l is not None and _wl_i == _luecke_i and _wl_n * DT_H >= WW_LUECKE_H - 1e-9 and (_wl_t >= 1.0 - 1e-9 or _wl_k * DT_H >= WW_LUECKE_H - 1e-9): _ww_l['tief'] = True   # SELBST_HEIZT_V1: lange und wirklich kalt, oder so lange zu kalt zum Duschen
                else:
                    if _ww_l is not None and _wl_i is not None and _wl_i == _luecke_i: _ww_l['bis'] = i   # GETRENNT_VERSORGT_V1: ab hier ist es wieder warm genug
                    _wl_f = _wl_f or _wl_i is not None   # HOLZ_FRUEH_V1: davor lag schon eine kalte Strecke, die ohne Feuer zu Ende ging
                    _wl_i = None; _wl_n = _wl_k = 0; _wl_t = _wl_s = 0.0; _wl_w = [False, False]
            if _luecke_i is not None and _luecke_d is None: _lf_neu = _hb; _luecke_d = i   # NETZ_WP_V1: erkannt in diesem Viertel
            if urlaub is not None and _rv:   # URLAUB_V1
                if _uaq <= i < _uvq: _urv_min = _rv_t if _urv_min is None else min(_urv_min, _rv_t)
                if i == _uiq - 1: _urv_an = _rv_t
            if _heiss:   # HEISS_OBEN_V1: das Feuer legt den groesseren Teil ueber ihre Ladetemperatur, was entnommen wird, kommt anteilig von dort
                _hfe = abbrand[i] + holz + _w_az; _hab = max(0.0, puffer + wp_th + solar[i] + _w_sz + ohm_p + _hfe - puffer_neu)
                _hs = min(max(0.0, puffer_neu), max(0.0, _pmax - decke) if _pmax is not None else math.inf, _hs - min(_hs, _hx * _hab) + (1.0 - min(1.0, max(0.0, (_tdk - t_u) / HEISS_HUB_K))) * _hfe); _hsq[i] = _hs
            if puffer_neu - _hs >= decke - 0.01 and decke_um is None: decke_um = q[i]
            _pu_alt = puffer; puffer = puffer_neu; _kz[i] = puffer - _pu_alt - wp_th   # _kz: Zu- und Abfluss des Kontos ohne die Waermepumpe
            # V8: untere Schicht -- die WP hebt sie, der Heizkreis-Ruecklauf zieht sie nach dem Stopp auf seine Temperatur
            if _ww_so:   # WW_AUS_PUFFER_V1: ohne Heizkreis hebt und senkt sich der ganze Puffer -- unten folgt dem Inhalt
                t_u = max(P['holz_t_bezug_c'], t_u + (puffer_neu - _pu_alt) / P['holz_kwh_je_k'])
            elif _nur_ww:
                pass
            elif will:
                t_u = t_u + (wp_th if not _unetto else min(wp_th, max(0.0, puffer_neu - _pu_alt))) / P['unten_kwh_je_k']
                if _pmax is not None: t_u = min(t_u, max(R['unten'][i - 1] if i else E['isg_unten_c'], E['ziel_c']))   # PUFFER_LITER_V1 (V156): waermer als ihr Ladeziel macht sie auch einen kleinen Puffer nicht
            elif (_b_haus[i] if _ww_pu else bedarf[i] + _wq[i]) > P['rl_bedarf_min_kwh'] and t_u > P['rl_c']:
                t_u = P['rl_c'] + (t_u - P['rl_c']) * P['rl_faktor_viertel']
            elif _ww_pu and t_u > P['rl_c']:   # WW_AUS_PUFFER_V1: in diesem Viertel laeuft kein Heizkreis -- was Duschwasser und Stehverlust nehmen, fehlt unten
                t_u = max(P['rl_c'], t_u - max(0.0, bedarf[i] + _w_ab + steh[i]) / P['unten_kwh_je_k'])
            elif i in _uruhe and t_u > P['rl_c']:   # URLAUB_HK_AUS_V1: ohne Kreis kuehlt die untere Schicht langsam aus
                t_u = P['rl_c'] + (t_u - P['rl_c']) * P['rl_faktor_ruhe_viertel']
            if _unetto and not _nur_ww: t_u = min(t_u, unten_mitte(puffer_neu - _hs))   # UNTEN_NETTO_V1
            R['pv'][i] = pv; R['haushalt'][i] = haus; R['netz'][i] = netz; R['akku_ein'][i] = a_ein; R['akku_aus'][i] = a_aus
            R['wp_el'][i] = wp_el; R['wp_th'][i] = wp_th; R['ohm'][i] = ohm; R['export'][i] = exp_; R['holz'][i] = holz
            if _wdir:   # WW_DIREKT_V1: was der Boiler bekommt und was gezapft wird; die Waermepumpe laedt ihn zuerst (das Konto des Puffers zahlt ihn ueber den Bedarf)
                _wb = max(20.0, _wb + (sum([x_[i] for x_ in _wbk]) + (ohm - ohm_p) - _wwk['ab_q'][i]) / P['ww_kwh_je_k']); _wb += min(max(0.0, _wwk['soll_c'] - _wb), wp_th / _wf[i] / P['ww_kwh_je_k']) if _wlad or not _schuld else 0.0
                x = max(0.0, _wwk['soll_c'] - _wb) * P['ww_kwh_je_k'] * _wf[i]; _wsch = x if _schuld else min(_wsch, x)   # was Sonne und Holz ihm geben, schuldet er nicht mehr
                if _wb < _wdtief - 1e-9 and not (urlaub is not None and _udq <= i < _uiq):   # im Urlaub duscht niemand
                    R['defizit'][i] += _wwk['ab_q'][i] * _wf[i]   # zu kaltes Duschwasser kostet wie eine kalte Heizung, sonst schoebe optimiere den Boiler auf
                    if _wwb is None and netz_an and i > ww_ab: _wwb = i
                if _unetto and urlaub is not None and _uaq <= i == _uiq - 1 and i < N - 1 and _wb < _wdtief - 1e-9 and _wwb is None and netz_an and _uiq > ww_ab: _wwb = _uiq   # WW_ANKUNFT_V1: es zaehlt der Anfang des Viertels der Ankunft -- beginnt genau dort Holz oder ein Lauf, galt er an dessen Ende schon als warm
                _wsq[i] = _wsch
                if i == N - 1 and not _schuld: R['defizit'][i] += _wsch   # was er am Planende noch schuldet, ist nicht bezahlt (WW_SCHULD_V1: dort zaehlt es wie ein leererer Puffer, siehe bewerte)
            if 'ww_c' in R: R['ww_c'][i] = ww if not _wdir else min(ww, _wb)   # WW_SPEICHER_V1
            R['solar'][i] = (solar[i] + _w_sz) if _w_sz else solar[i]
            if _zv: R['solar'][i] = max(0.0, R['solar'][i] - _zv)
            R['bedarf'][i] = (bedarf[i] + _w_ab) if _w_ab else bedarf[i] + _wq[i]; R['puffer'][i] = puffer if not _nur_ww else _pr; _konto[i] = puffer; R['soc'][i] = soc; R['unten'][i] = t_u
            if g == 'kuehlt gerade': pass   # WP_KUEHLT_V1: sie wartet nicht auf den Akku
            elif not will and res_lud and wp_fix is None and heizen:   # V26: warum die WP wartet -- der Ueberschuss ging in die Reserve
                g += ' . erst %.1f kWh Reserve in den Akku (erwartete Geraete)' % (fe - floor_kwh)
            elif not will and wp_fix is None and heizen and avw_fehlt >= 0.05 and s_vor2c + 1e-9 >= pel:   # AKKU_VOR_WP_V1: die PV haette gereicht, 2c nahm sie
                g += (' . erst %.1f' % avw_fehlt) + AVW_ZUSATZ
            R['wp_an'][i] = 1 if will else 0; R['grund_wp'][i] = g; R['floor_eff'][i] = max(fe, floor_wp[i])   # AKKU_VOR_WP_V1: die Untergrenze der WP (aus: = fe)
        if _lf_neu is not None: _lfeu = _lf_neu
        if _st is not None:   # KERN_SCHNELL_V1: merken (Kopien: was der Kern herausgibt, gehoert dem Leser)
            _s = _Spur(); _s.st = _st; _s.R = {k_: list(v_) for k_, v_ in R.items()}; _s.felder = tuple(None if x_ is None else list(x_) for x_ in (_fehlt, _konto, _kz, _wsq, _wlq, _wd_q, _hbq, _hsq, _feuer, _feuk)); _s.pk = dict(pk)
            _s.neb = tuple(_neb); _s.selbst = tuple(_selbst); _s.wwl = tuple(_wwl); _s.frag = _frag | _bits(_fq); _s.wirk = _wirk | _bits(_fw); _s.vier = _vier
            _s.luecke = next((k for k in range(N) if _st[k + 1][0][_SPUR_LI] is not None), N) if _luecke_i is not None else N; _s.kalt = next((k for k in range(N) if _st[k + 1][0][_SPUR_KA] is not None), N) if _wwb is not None else N
            _kn_['d'].append(_s)
            if '_gefragt' in _VB: _VB['_gefragt'] = (_VB['_gefragt'] or 0) | _s.wirk
    if _sp is not None: _sp['lauf'].insert(0, _kn_); del _sp['lauf'][SPUR_MAX:]
    _vu = voll_um(R, q, deckel_kwh)   # DROSSEL_IM_PLAN_V1: wann der Plan das Ladeziel erreicht -- mit und ohne Drossel (der Zeuge fuer die Abnahme)
    _dinfo = ({'status': 'OK', 'viertel': _n_gedr, 'voll_um': _vu, 'ohne_drossel': voll_um(_R1, q, deckel_kwh)} if _dr is not None else
              {'status': 'OK: ohne Wirkung (der Plan laedt nicht bis zum Ladeziel)', 'viertel': 0, 'voll_um': _vu, 'ohne_drossel': _vu})
    res_info = {'status': 'OK' if rechenbar else 'AUS: %s -- Tier 2 wie V29' % res_grund, 'frei0_kwh': None, 'reserviert0_kwh': None, 'untergrenze0_pct': None}
    if rechenbar and not eine_res: res_info['tier2'] = 'wie V29: Live-Untergrenze im Fail-safe (%.0f %%)' % E['floor_pct']
    if rechenbar:   # Vergleich mit dem Regler (reserviert_bindend_kwh, batterie_floor_wp): ab dem laufenden Viertel und dem SoC von jetzt
        _s0 = kap * E['soc_pct'] / 100.0; _f0 = haus_pfad_frei(0, _s0); _r0 = max(0.0, _s0 - floor_static - _f0)
        res_info.update({'frei0_kwh': round(_f0, 2), 'reserviert0_kwh': round(_r0, 2), 'untergrenze0_pct': round(fs_pct + _r0 / kap * 100.0, 1)})
        if RESERVE_WEIT: res_info['weit'] = (('%s, %.0f h' % (_rw_txt, len(_rw_pv) * RESERVE_WEIT_SCHRITT * DT_H)) if _rw_txt == 'OK' else _rw_txt)[:60]   # RESERVE_WEIT_V1 (aus: kein Feld = V82)
    if akku_nicht_stellen(E): res_info.update(status='OK: ' + AKKU_BLIND_KURZ, untergrenze0_pct=100.0)   # AKKU_BLIND_V1: keine Akku-Freigabe fuer die Waermepumpe
    if AKKU_VOR_WP: res_info['vor_wp'] = _avw_txt[:80]   # AKKU_VOR_WP_V1 (aus: kein Feld = V88)
    out = {'q': q, 'R': R, 'einsp': einsp_plan(E, q), 'preis': preis, 'preis_q': preis_q, 'preis_prognose': E.get('preis_prognose') or {}, 'floor_kwh': floor_kwh, 'floor_haus_kwh': floor_haus, 'deckel_kwh': deckel_kwh,
           'wp_floor_q': wp_floor_q, 'wp_reserve': res_info,
           'decke': decke if not _nur_ww else _decke_r, 'start': start, 'schranke': schranke, 'stopp_u': stopp_u, 'raum0': raum0, 'holz_ab': holz_ab, 'holz_kwh': holz_kwh, 'kmin_q': kmin_q, 'holz_grenze': holz_info, 'decke_um': decke_um, 'start_um': start_um,
           'traeg': {'status': ('aus (TRAEG = False)' if not TRAEG else ('aus (Netzstrom erlaubt)' if _raum_netz else 'aus (kein Raumfuehler an diesem Standort)' if not _raum_da else 'aus (Raumfuehler nicht lesbar)') if _raum_nie else 'OK'), 'max_h': 0.0 if _raum_nie else TRAEG_H, 'vorher_h': round(traeg_q0 * DT_H, 2),
                     'bis': iso(echt_plus(traeg_bis, 15)) if traeg_bis else None,   # TRAEG_V1
                     'modell': ('Raum tau %.0f h, min %.1f C, unter %.1f ab %s' % (_rv_tau, _rv_min, _rv_g, _rv_unter.strftime('%d.%m. %H:%M') if _rv_unter else '-')) if _rv else '%s hoechstens %.2g h' % ('Netzstrom erlaubt:' if _raum_netz else 'ohne Raumfuehler', _lk_h) if _raum_nie else '6 h fest'},   # RAUM_VORSCHAU_V1
           'fehl_pv': fehl_pv, 'fehl_wf': fehl_wf, 'rechenzeit_s': round(time.time() - t_start, 3), 'jetzt': jetzt, 'auto0': list(auto_split) if isinstance(auto_split, list) else auto_split, 'auto_info': a_info,
           'auto_offen': max(0.0, float(a_info.get('rest_kwh') or 0.0) + float(a_info.get('weg_kwh') or 0.0) - sum(R['auto'])), 'peak': pk, 'last_live': live_info}
    if E.get('_reserve_q'):   # WAERMEPLANER_V1: der Ladestand, den der Haushalt nach jedem Viertel bis zur naechsten Sonne braucht (dieselben Reihen wie haus_pfad_frei / tier2_frei)
        _rn = 0.0; _rf = floor_static if eine_res else floor_kwh; _rc = max(0.0, deckel_kwh - _rf); _rq = [0.0] * N
        for _p, _l in list(zip(_rw_pv, _rw_la))[::-1] if eine_res else ():
            _d = _p - _l; _rn = min(_rc, _rn + min(-_d, e_max * RESERVE_WEIT_SCHRITT)) if _d < 0 else max(0.0, _rn - min(_d, p_max * RESERVE_WEIT_SCHRITT) * eta)
        for _k in range(N - 1, -1, -1):
            _rq[_k] = _rf + _rn; _p = pv_kwh[_k] if not eine_res else pv_kwh[_k] * band if pv_vor_kwh is None else min(pv_kwh[_k], pv_vor_kwh[_k] * band)
            _d = _p - last_kwh[_k] - a_plan[_k]; _rn = min(_rc, _rn + min(-_d, e_max)) if _d < 0 else max(0.0, _rn - min(_d, p_max) * eta)
        _rq[0] = max(_rq[0], wp_floor_q[0]); out['reserve_q'] = _rq
    if 'ww_c' in R:   # WW_WIRKT_V1 (V151): bis wann reicht das Warmwasser? (erstes Viertel, an dessen Ende es unter min_c liegt; None = ueber den Horizont)
        _wwu = next((k for k in range(N) if R['ww_c'][k] < _wwk['min_c'] - _wtol), None); _wwe = bool(E.get('ww_ersatz')) and not _wwk['aus_puffer']   # am Puffer ist es geschaetzt, nicht voll angenommen: dort gilt die Reichweite
        if _wdir: _wwk['min_c'] = _wdtief; _wwu = next((k for k in range(N) if R['ww_c'][k] < _wdtief - 1e-9 and not (urlaub is not None and _udq <= k < _uiq)), None)   # WW_DIREKT_V1: sie laedt ihn unterwegs nach; gemeldet wird erst, wenn er zu kalt zum Duschen wird, und nicht, solange alle weg sind
        out['ww'] = {'min_c': _wwk['min_c'], 'unter': q[_wwu] if (_wwu is not None and not _wwe) else None, 'holz': False, 'ersatz': _wwe}   # Fuehler unlesbar: keine Reichweite aus dem angenommenen Wert
        if _wwk.get('min_gekappt'): out['ww']['gekappt'] = True   # WW_WIRKT_V1: min_c lag ueber dem, was die Erzeuger schaffen
        if _wwk['aus_puffer']: out['ww']['aus_puffer'] = True   # WW_AUS_PUFFER_V1
        if _wwk['aus_puffer'] and _wwk.get('lau'): out['ww']['lau'] = _wwk['lau']   # WW_LAU_V1
        if (WW_HOLZ and _wwk['holz_ww'] and not _wdir and not (E['sommer_block'] and paar(E, 'plan')['im_kern']) and not _wwe and _wwu is not None
                and not (netz_an and _wwu < _nib) and not (urlaub is not None and _udq <= _wwu < _uiq)):   # WW_WIRKT_V1: laedt das Holz das Warmwasser, ist ein Warmwasser unter min_c
            # in der Heizzeit ein Grund fuer Holz -- nie vor 'Holz aus bis' (netz_ib) und nie in der Urlaubs-Abwesenheit; holz_ab bleibt die Reichweite des Puffers (Leser: Reichweite, Kacheln)
            out['ww']['holz'] = True
        _wfr = range(_udq, _uiq) if urlaub is not None else ()   # in der Abwesenheit duscht niemand
        if _wwk['aus_puffer'] or _nur_ww or _hww:   # WW_SIGNAL_V1 (V156): hier nimmt der Plan 1 K zu wenig oder eine kurze Delle hin -- dann ruft auch das Signal kein Holz (vorher: 'noetig fuer das Warmwasser' ohne jede Ladung im Plan)
            _wka = ww_kalt_ab(R['ww_c'], _wwk['min_c'], ww_luecke_k(_wwk['min_c']), _wfr) if WW_HOLZ and P['holz_ladung_max'] > 0 and (_wwk['holz_ww'] or _wwk['aus_puffer']) else None
            out['ww']['holz'] = _wka is not None and not (netz_an and _wka < _nib)
            if out['ww']['holz']: out['ww']['holz_um'] = q[_wka]
    if _wwk['kombi_q'] is not None:   # WW_AUS_PUFFER_V1: Kombispeicher -- das Duschwasser reicht, solange der Puffer oben warm genug ist; neben einem eigenen Speicher gilt, was zuerst zu kalt wird
        _wwu = next((k for k in range(N) if R['puffer_oben'][k] < _kombi_min - _wtol), None); _wa = out.get('ww')
        if _wa is None or (_wwu is not None and (_wa['unter'] is None or q[_wwu] < _wa['unter'])):
            out['ww'] = {'min_c': _kombi_min - WW_ABSTAND_K, 'unter': q[_wwu] if _wwu is not None else None, 'holz': bool((_wa or {}).get('holz')), 'ersatz': False, 'aus_puffer': True}
        _wka = ww_kalt_ab(R['puffer_oben'], _kombi_min, ww_luecke_k(_kombi_min - WW_ABSTAND_K), range(_udq, _uiq) if urlaub is not None else ()) if WW_HOLZ and P['holz_ladung_max'] > 0 else None   # WW_SIGNAL_V1
        if _wka is not None and not (netz_an and _wka < _nib):
            out['ww']['holz'] = True; out['ww']['holz_um'] = min(q[_wka], (_wa or {}).get('holz_um') or q[_wka])
        elif (_wa or {}).get('holz_um'): out['ww']['holz_um'] = _wa['holz_um']
        if _kombi_min < WW_MIN_C + WW_ABSTAND_K - 1e-9: out['ww']['gekappt'] = True
        if _wwk.get('lau'): out['ww']['lau'] = _wwk['lau']   # WW_LAU_V1
    if 'ww_c' in R:   # WW_QUELLE_V1: wer es ausser Holz und Sonne heizt, nur fuer die Anzeige (zeitstrahl.py); nach dem Zweig des Kombispeichers, der out['ww'] neu baut
        out['ww']['heizt'] = {'wer': [k_ for k_, x_ in (('heizstab', not _wwk['heizstab_puffer'] and P['ohm_p_kw'] > 0), ('waermepumpe', _wwk['wp_ww']), ('puffer', _wwk['aus_puffer'])) if x_],
                              'kwh_je_k': round(P['ww_kwh_je_k'], 4), 'start_c': None if _ww_f is None else round(float(_ww_f), 2)}   # ohne Fuehler der gerechnete Stand, mit dem der Kern anfaengt
    if out.get('ww') and ('warmwasser' in _ng or ('puffer' in _ng and out['ww'].get('aus_puffer'))):   # NACHGEHEIZT_V1: das Duschwasser wird nie kalt -- keine Reichweite, kein Holz dafuer
        out['ww'].update(unter=None, holz=False); out['ww'].pop('holz_um', None); out['ww'].pop('lau', None)
    if _nur_ww: out['_konto'] = {'puffer': _konto, 'p0': _konto0, 'decke': decke, 'raum_min': _rmin, 'fehlt': decke - _konto0}   # WP_WW_V1 (V156): womit der Netz-Block rechnet (konto_sicht)
    if _ww_pu or _nur_ww: out['_kmin_ww'] = kmin_x; out['ww_sommer'] = _ww_so or _nur_ww   # WW_AUS_PUFFER_V1: die Untergrenze fuer den Netz-Block (netz_block); laeuft die Waermepumpe nur fuers Duschwasser?
    if HOLZ_LADUNG: out['_luecke_i'] = _luecke_i   # HOLZ_LADUNG_V1 (Schalter aus: out wie V67)
    if HOLZ_LADUNG and _unetto: out['_fehlt'] = _fehlt   # LAUF_LANG_V1
    if _unetto: out['_rm1'] = _rm1; out['_ww_aus_pu'] = _wwk['aus_puffer']   # LAUF_KLEIN_V1, WW_KLEIN_V1
    if _gbs: out['_selbst'] = _selbst   # SELBST_HEIZT_V1
    if _abw: out['_akku_wp'] = _neb   # AKKU_NEBEN_WP_V1: diese Viertel; daneben gilt wie bisher: laeuft sie aus Sonne und freiem Akku, wird er weder gehalten noch geladen
    if _hww: out['_holz_boiler'] = _hbq
    out['_feuer_neben'] = _hbq   # HOLZ_KLEIN_HAUS_V1: in diesen Vierteln reicht das Feuer dem Haus nicht
    if _lfeu: out['_luecke_feuer'] = True   # GETRENNT_VERSORGT_V1: es brennt schon, aber fuer den Boiler
    out['_halt0'] = _halt0   # LADEZIEL_HALT_V1
    if _ru is not None: out['_ruhe'] = _ru; out['_ruhe_f'] = _rvf; out['_ruhe_voll'] = _rvl; out['_ruhe_durch'] = _rdu; out['_ruhe_durch_kwh'] = _rdk   # RUHE_V1 (V167), RUHE_RESERVE_V1 (V168): fuer die Netz-Bloecke
    if _feuer is not None: out['_feuer'] = _feuer if _feuk is None else _feuk   # WP_NEBEN_HOLZ_V1: auch der Netz-Block wartet darauf
    if _unetto: out['_ww_lauf'] = _wwl   # WW_DIREKT_V1, WW_KLEIN_V1: fuer pruefe
    if _schuld: out['_wsq'] = _wsq; out['_wq'] = _wq   # WW_SCHULD_V1: fuer netz_block und bewerte
    if _wdir: out['_ww_wf'] = _wf; out['_ww_d'] = _wd_q; out['_ww_d_an'] = _wdst; out['_wlq'] = _wlq if _schuld and _wsw else None; out['_ww_kalt_i'] = _wwb   # WW_DIREKT_V1: fuer ww_block
    if _heiss: out['_heiss'] = [_hs0] + _hsq   # HEISS_OBEN_V1: am Beginn jedes Viertels
    out['_ww_kalt0'] = _wl_0
    if _ww_l is not None: out['_ww_luecke'] = _ww_l   # WW_AUS_PUFFER_V1 (V156): die Luecke ist zu kaltes Duschwasser -- hilft Netz (Waermepumpe), hilft Holz?
    if netz_an:   # NETZ_WP_V1 (nur mit aktivem 'Holz aus bis'; sonst out wie V71)
        if _raum_nie or _rna_l: out['_ohne_raum_q'] = int(round((_rna_h if _rna_l else _lk_h) / DT_H)) - 1   # OHNE_RAUM_V1: so viele Viertel darf die Strecke dauern (netz_block)
        out['_luecke_d'] = _luecke_d; out['_rv_unter'] = _rv_unter; out['pflicht'] = [k for k in range(N) if _pf[k] or (k < _nrest and (R['wp_netz'][k] > 0.0 or k in _neb))]
        _bz = bedarf_p if _wn_p is None else [b_ + (R['ww_puffer'][k] - _wn_p[k]) * (b_ / bedarf[k] if bedarf[k] > 1e-9 else 1.0) for k, b_ in enumerate(bedarf_p)]   # ZU_ECHT_V1 (V157): was der Boiler dem Puffer wirklich nahm, nicht was er wollte -- sonst fehlten im ersten Viertel mehrere kWh, die niemand entnahm, ein Lauf ab sofort reichte nie, und jeder Plan brach den laufenden ab und setzte ihn eine halbe Stunde spaeter neu an
        out['_zu'] = [solar[k] + abbrand[k] - _bz[k] - steh[k] for k in range(N)] if not _nur_ww else _kz   # Zu- und Abfluss des Puffers je Viertel ohne WP und Holz (netz_block)
        out['_p0'] = _start[1]   # der Puffer am Planbeginn (netz_block, Start im ersten Viertel)
    if HOLZ_LADUNG and HOLZ_BRUTTO: out['holz_haus_kwh'] = holz_haus   # HOLZ_BRUTTO_V1 (Schalter aus: out wie V70)
    if urlaub is not None:   # URLAUB_V1 (ohne aktives Datum: out wie V74)
        out['_urlaub_k'] = {'aq': _uaq, 'vq': _uvq, 'iq': _uiq, 'raum': bool(_rv), 'raum_min_c': _urv_min, 'raum_an_c': _urv_an, 'grund': _ugr}
        if _uhaus is not None:   # URLAUB_HAUS_V1: in der Plan-Datei (_urlaub_k.haus); ohne Profil rechnet der Haushalt wie V77 (fail-safe), der Grund steht dort
            out['_urlaub_k']['haus'] = dict(_uhaus, weg_kwh=round(_uhaus['weg_kwh'], 2))
    if _bm: out['_bruecke'] = {'max_h': _bm_h, 'vorher_h': round(_ep_q0 * DT_H, 2), 'ausloeser': _bm_grund}   # BRUECKE_MAX_V1
    out['pv_roh_q'] = pv_roh_kwh   # PV_FAKTOR_V1: die rohe Prognose je Viertel (tage.pv_roh)
    out['drossel_plan'] = _dinfo; out['drossel_w'] = list(_dr.w) if _dr is not None else [None] * N   # DROSSEL_IM_PLAN_V1
    return out

def holz_ladung_start(q, luecke_i, ladungen, fab=None, fbis=None, ab_min=0):
    """HOLZ_LADUNG_V1: Start der Ladung fuer eine Luecke ab Viertel luecke_i -- das spaeteste Viertel im Nachlege-Fenster
    bis zur Luecke (nach dem Ende der vorigen Ladung), sonst das erste im Fenster danach. None -> keins im Horizont.
    STELLSCHRAUBEN_V1: das Fenster fab..fbis (Stunden) kommt vom Aufrufer, ohne Angabe die Code-Werte."""
    lq = int(round(P['holz_ladung_h'] / DT_H))
    ab = max([j + lq for j in ladungen] + [ab_min])   # NETZ_WP_V1: ab_min = erstes Viertel nach 'Holz aus bis' (sonst 0 wie V71)
    fab = P['holz_nachlegen_ab_h'] if fab is None else fab; fbis = P['holz_nachlegen_bis_h'] if fbis is None else fbis
    im = lambda k: fab <= q[k].astimezone(TZ).hour < fbis
    for k in range(min(luecke_i, N - 1), ab - 1, -1):
        if im(k): return k
    for k in range(max(luecke_i, ab), N):
        if im(k): return k
    return None

def holz_zwei(E, out):
    """HOLZ_ZWEI_V1 (31.12.2026, Betreiber): soll der Mensch beim naechsten Anheizen gleich zwei Fuellungen nacheinander verbrennen? Ja, wenn das Feuer danach hoechstens HOLZ_ZWEI_H Stunden
    spaeter geplant ist, die zweite Fuellung noch im Nachlege-Fenster drankommt und beide in den Puffer passen. Gemessen im gestoerten Testhaus (Holz kommt Stunden nach der Ansage): das eine
    Feuer reichte dann oft nicht bis zum naechsten. Nur eine Bitte: der Plan rechnet weiter mit einer Ladung je Feuer, die App liest das naechste Feuer am Puffer ab. Nicht im Urlaub, nicht
    wenn nur das Warmwasser ruft (ein Boiler braucht keine zweite Fuellung). Text, Attribut und Seite fragen nur hier. Rein, wirft nie."""
    try:
        lad = sorted(out.get('_holz_q') or ()); hl = out.get('holz_ladung') or {}; q = out['q']; lq = int(round(P['holz_ladung_h'] / DT_H))
        if not HOLZ_ZWEI or len(lad) < 2 or hl.get('ww') or not lq <= lad[1] - lad[0] <= HOLZ_ZWEI_H / DT_H or _urlaub_nah(E, q[0]): return False
        if any(a_ > 0 for a_ in list(E.get('wf_abbrand') or ())[:1]): return False   # es brennt schon: die naechste Bitte gilt erst dem naechsten Feuer
        j = lad[0] + lq
        if not stell(E, 'holz_nachlegen_ab_h') <= q[j].astimezone(TZ).hour < stell(E, 'holz_nachlegen_bis_h'): return False
        mx = E['puffer_max_kwh'] if E.get('puffer_max_kwh') is not None else (PUFFER_MAX_C - P['holz_t_bezug_c']) * P['holz_kwh_je_k']
        return bool((out.get('_holz_puffer') or out['R']['puffer'])[j - 1] + P['holz_ladung_kwh_h'] * P['holz_ladung_h'] <= mx + 1e-9)
    except Exception: return False

def feuer_zu(brennt, zu, k, mn):
    """WP_NEBEN_HOLZ_V1 (V156): brennt in den naechsten mn Vierteln ab k ein Feuer -> um so viel aendert sich der Puffer von k bis zu seinem Ende (kWh), sonst None. Rein."""
    a = next((x for x in range(k, min(N, k + mn)) if brennt[x]), None)
    return None if a is None else sum(zu[k:next((x for x in range(a, N) if not brennt[x]), N)])

def unten_netto(E):
    """UNTEN_NETTO_V1 (V156): im grossen Puffer des Referenzstandorts hebt die ganze Waerme der Waermepumpe die untere Schicht (so gemessen, bei kleinem Bedarf). In einem
    kleinen Puffer nimmt das Haus einen grossen Teil davon sofort: dort steigt sie nur um das, was im Puffer bleibt. Vorher galt ein 500-l-Puffer mit 4 kW Heizbedarf nach
    30 min als durchgeladen, halb leer -- 40 kurze Laeufe statt weniger langer, und das Duschwasser blieb kalt. Dazu ist sie nie waermer als der Puffer im Mittel (unten_mitte). -> True an einem Haus ohne die Regler oder mit Angaben zum Puffer. Rein."""
    return bool(E.get('start_fremd')) or (E.get('puffer_max_kwh') is not None and not E.get('puffer_vermessen'))   # REGLER_BLEIBT_V1: Liter allein machen aus einem vermessenen Haus kein fremdes

def auto_am_akku(E):
    """AUTO_AM_AKKU_V1 (V164): am Referenzstandort bekommt das Auto aus dem Hausakku nur, was dem Haushalt spaeter nicht fehlt (auto_frei), und ein eigener Regler setzt das durch.
    An einem anderen Haus setzt es niemand durch: der Plan sagte 'aus Akku 0,0 kW, Netz 7,4 kW', und der Wechselrichter leerte den Akku in 45 Minuten ins Auto (Gesamtpruefung 23.12.2026,
    P5-B1). Dort ist das Auto ein Verbraucher wie jeder andere: es zieht im Plan am Akku bis zu dessen Grenze, und ob er dabei haelt, entscheidet der Preis wie sonst auch. Rein."""
    return 'eigen' in (E.get('z4b_in') or {})

def akku_neben_wp(E):
    """AKKU_NEBEN_WP_V1 (V163): 'nach Preis' heisst, die Waermepumpe darf Netz nehmen, wenn es billig ist -- der Hausakku hielt dann aber bei jedem solchen Lauf still (die Regel stammt
    aus 'Holz aus bis' am Referenzstandort), und Haushalt und Waermepumpe kauften auch in den teuersten Stunden. Hier gilt fuer beide zusammen, was ohne Waermepumpe gilt: der
    Akku gibt seinen Vorrat in den teuersten Vierteln ab (z4b_grenze). -> True an einem fremden Haus mit Hausakku und Ziel nach_preis. Rein, wirft nie."""
    try: return unten_netto(E) and 'hausakku' not in (E.get('dinge_null') or ()) and (ziel_netz_fuer_wp() == 'nach_preis' or wp_heizt_selbst(E))   # SELBST_HEIZT_V1
    except Exception: return False

def unten_mitte(inhalt):
    """UNTEN_NETTO_V1: die mittlere Temperatur des Puffers bei diesem Inhalt (kWh ueber dem Bezug) -- waermer ist die untere Schicht nie. Rein."""
    return P['holz_t_bezug_c'] + max(0.0, inhalt) / P['holz_kwh_je_k']

# WW_SCHULD_V1 (V165): laedt die Waermepumpe Boiler und Puffer, zog jeder Plan dem Puffer im ersten Viertel alles ab, was dem Boiler bis soll_c fehlt (Boiler 47 von 52 C: 2 von 13 kWh), und danach
# jede Zapfung sofort. Der wahre Puffer verliert das nie: sie begann bis zu drei Stunden zu frueh, auch in teuren Stunden, mit Laeufen fuer 2 kWh. Jetzt bleibt es seine Schuld, bis sie laeuft; dann
# bekommt er zuerst. Seinen eigenen Start behaelt er (ww_direkt_an, ww_block). Rueckweg: False
WW_SCHULD = True
# WW_SCHWELLE_V1: die Waermepumpe laedt ihren Boiler erst nach, wenn er unter ihre eigene Schwelle gefallen ist (ww_direkt_an), dann bis soll_c. Vorher brachte ihn im Plan jeder Lauf auf soll_c:
# vor einer Ruhezeit stand er dort bis 5 K waermer als im Haus. An seit der gemeinsamen Waermerechnung, nur zusammen mit GEMEINSAM_WAERME (vt_13). Rueckweg: beide False
WW_SCHWELLE = True
GEM_RUHE = False   # GEM_RUHE_V1: ein Haus, dessen Waermepumpe Ruhezeiten hat, behaelt den Plan von heute, ohne Schwelle und ohne die gemeinsame Rechnung der Waerme. Gemessen 29.12.2026 an fuenf Haeusern mit
# Ruhe von 22 bis 6 Uhr und Boiler: zusammen waermer, aber eines mit knapper Waermepumpe 7 Kelvinstunden kaelter in drei Tagen. True: auch dort


def ww_schwelle(E):
    """WW_SCHWELLE_V1, GEM_RUHE_V1: rechnet dieses Haus mit der Schwelle seines Boilers? Rein."""
    return WW_SCHWELLE and (GEM_RUHE or not paar(E, 'plan')['ruhe'])



def konto_sicht(out):
    """WP_WW_V1 (V156): laedt die Waermepumpe nur den Warmwasserspeicher, rechnen die Netz-Bloecke mit seinem Konto statt mit dem Puffer; unten am Puffer sagt dann nichts ueber Start und Stopp. Sonst out unveraendert. Rein."""
    k = out.get('_konto')
    return out if not k else dict(out, R=dict(out['R'], puffer=k['puffer']), decke=k['decke'], _p0=k['p0'], schranke=float('inf'), stopp_u=float('inf'))

# NETZ_BLEIBT_V1 (V157): laeuft die Waermepumpe schon und reicht der Lauf ab jetzt, hoert sie nur auf, wenn ein spaeterer Start je kWh Strom so viel (EUR) billiger ist. Jeder Plan alle 15 min fand sonst einen
# etwas spaeteren Start mit etwas mehr Sonne, brach den Lauf nach der Mindestzeit ab und setzte ihn eine halbe Stunde spaeter neu an: 39 Laeufe in 48 h, der Puffer kam nie ueber 36 C, der Boiler fiel auf 28 C. Ist das Duschwasser
# gerade zu kalt und waermt der Lauf es mit, muss Warten doppelt so viel sparen. Beides gesetzt, nicht gemessen
NETZ_BLEIBT_EUR = 0.05
NETZ_BLEIBT_WW_EUR = 0.10

LAUF_STOCKT_Q = 8   # LAUF_STOCKT_V1 (V167): 2 h; 10 ** 9 = Rueckweg


def lauf_stockt(E, out, jetzt):
    """LAUF_STOCKT_V1: die Waermepumpe laeuft (oder ist per SG-Ready freigegeben) seit zwei Stunden, und der Puffer liegt seit zwei Stunden unter dem, was das Haus
    braucht, auch am Ende dieses Viertels noch um mehr als 1 K. Der Plan rechnet dann in jedem Lauf neu, dass sie es gleich schafft, und schob das Holz weiter
    hinaus: zwei von 26 knappen Haeusern waren kaelter als mit einem Thermostaten. Das Holz kommt dann zum naechsten moeglichen Zeitpunkt, wenn der noch in den
    Mangel faellt (nicht erst am Morgen oder nach der Frist) und das Haus unter seiner Grenze fuer Holz liegt; ohne Raumfuehler zaehlt der Puffer. Rein."""
    s_ = E.get('sg4_seit') if E.get('sg4') and E.get('verdichter') else None; rc_, hg_ = holz_paar(E)[:2]
    return s_ is not None and (rc_ is None or rc_ < hg_) and (jetzt - s_).total_seconds() >= LAUF_STOCKT_Q * 900.0 and ((out.get('_bruecke') or {}).get('vorher_h') or 0.0) >= LAUF_STOCKT_Q * DT_H and out['_fehlt'][0] > P['holz_kwh_je_k']


HOLZ_HILFT_Q = 8   # HOLZ_SOFORT_V1 (V157): holt der Lauf einen zu kalten Puffer erst nach so vielen Vierteln auf, hilft das Holz

RUHE_VOLL = True   # RUHE_VOLL_V1 (V167): Rueckweg False

def ruhe_platz(ru, mn, zu, i, pq):
    """RUHE_VOLL_V1: so viel Platz (kWh) genuegt im Puffer fuer einen Lauf ab Viertel i, wenn die Ruhezeit so bald beginnt, dass danach kein zweiter Mindestlauf mehr passt: die Waerme des Mindestlaufs ohne das, was das Haus
    derweil entnimmt. Endet er genau mit dem Beginn der Ruhe, darf der Puffer in seinem letzten Viertel voll werden. Sonst unendlich (dann gilt nur, was immer gilt).
    Ohne das passte der Lauf erst hinein, wenn es fuer ihn schon zu spaet war, und die Waermepumpe ging mit halb leerem Puffer in die Ruhe. zu = Zu- und Abfluss je Viertel ohne sie, pq = ihre Waerme je Viertel. Rein."""
    if not RUHE_VOLL or ru is None or any(ru[i:i + mn]) or not any(ru[i + mn:i + 2 * mn]): return float('inf')
    n = max(1, mn - 1) if ru[i + mn] else mn
    return max(0.0, n * pq - max(0.0, -sum(zu[i:i + n])))

WW_FRUEH = True           # WW_FRUEH_V1: der Lauf der Waermepumpe fuers Duschwasser beginnt, wo es unter die Grenze faellt, nicht erst ein halbes Grad darunter. Rueckweg False
HOLZ_FRUEH = True         # HOLZ_FRUEH_V1: ruft zu kaltes Duschwasser das Holz, brennt es, bevor das Wasser unter die Grenze faellt, nicht erst ein halbes Grad darunter (WW_RAND_K entscheidet nur, OB es zu kalt wird). An einem Haus mit schwacher Waermepumpe kam das Feuer dadurch 45 min spaeter, und die Raeume wurden 0,4 K kaelter. War das Wasser davor schon einmal zu kalt und wurde ohne Feuer wieder warm genug, zaehlt nur die neue Strecke. Rueckweg False
LAUF_NIMMT = True         # LAUF_NIMMT_V1: heizt ein frueher Block aus dem Netz den Puffer so voll, dass ein schon gesetzter Lauf (oft aus der Sonne) kuerzer wird, zaehlt dessen Strom beim Preis des Blocks nicht mit. Vorher schien 'jetzt aus dem Netz' fuer eine Luecke am naechsten Morgen billig, und der naechste Plan brach den Lauf wieder ab. Rueckweg False
OHNE_APP = True          # OHNE_APP_V1. Rueckweg: sed -i 's/^OHNE_APP = True/OHNE_APP = False/' (Ordner v168, diese Datei)
OHNE_APP_WW_C = 41.0     # OHNE_APP_V1: darueber ist der Boiler warm genug, darunter zaehlt jedes Grad (Abnahme bei 40, 1 K Luft)
OHNE_APP_HOLZ_Q = 16     # OHNE_APP_V1: so viele Viertel nach dem angesagten Feuer muss es auch ohne das Feuer reichen. So lange braucht die Waermepumpe, bis ihr Wasser oben ankommt
OHNE_APP_WEIT_Q = 64     # OHNE_APP_V1: so weit schaut der Vergleich (16 h). Laenger braucht auch ein grosser Puffer nicht, um oben warm zu werden, und der naechste Plan prueft neu
OHNE_APP_RUNDEN = 3
OHNE_APP_TH = 0.85       # OHNE_APP_V1: mit so viel ihrer gerechneten Waerme zaehlt die Waermepumpe hier, im Plan wie beim Regler. Reicht sie nur knapp, holt sie eine Pause nie mehr auf, und Guetegrad und Vorlauf sind an einem fremden Haus erst angenommen (gemessen: 15 % zu viel). Wo sie Luft hat, aendert das nichts
OHNE_APP_VOLL_K = 2.0    # OHNE_APP_V1: um so viel weiter als sonst (STOPP_FREMD_K unter dem Ladeziel) darf ein Pflicht-Lauf den Puffer unten waermen; ein gewoehnlicher Regler hoert rund 3 K unter dem Ladeziel auf


def ohne_app_haus(E, out):
    """OHNE_APP_V1: was ohne_app_lauf vom Haus braucht (je Viertel: Entnahme, heisse Zufuhr, Vorlauf, Waerme der Waermepumpe, Zapfung), aus dem Plan. Rein."""
    R = out['R']; q = out['q']; w = ww_kern(E, q); kk = P['holz_kwh_je_k']; bz = P['holz_t_bezug_c']; pth = paar(E, 'plan')['pth_kw']; g = E.get('guetegrad')
    po = puffer_oben_start(E, E['puffer_kwh'], WW_ZONE_HEIZ)[0]; ap = bool(w['aus_puffer']); kombi = w['kombi_q'] is not None
    def th(u, k): return OHNE_APP_TH * DT_H * min(pth, wp_pel_kw(u) * wp_cop(u, g, _tq(E, q, k)))
    zu = out['_zu']; W = [(th(25.0, k), th(45.0, k)) for k in range(N)]
    return {'T': schichten_jetzt(E, po, E['puffer_kwh']), 'b': E.get('ww_c') if ap else None, 'aus': [max(0.0, -z) for z in zu], 'heiss': [max(0.0, z) for z in zu],
            'vl': [bz + k_ / kk for k_ in out['kmin_q']], 'th': W, 'zapf': w['ab_q'] if ap else w['kombi_q'] if kombi else [0.0] * N, 'kombi': kombi and not ap, 'heiss_c': puffer_max_c(E), 'ziel': E['ziel_c'],
            'su': out['stopp_u'] + OHNE_APP_VOLL_K, 'an': bool(E['sg4'] and E['verdichter']), 'ruhe': out.get('_ruhe') or [False] * N, 'c': kk / PUFFER_SCHICHTEN, 'cb': P['ww_kwh_je_k'], 'mn': paar(E, 'plan')['min_lauf_viertel'],
            'feuer': next((k for k in range(N) if R['holz'][k] > 0.0), N)}   # ab dem ersten Feuer ist oben heiss; ob der Puffer davor zurueckfiel, saehe man danach nicht mehr, und vielleicht macht es niemand an


def ohne_app_lauf(h, an_q=None, bis=None):
    """OHNE_APP_V1: der Puffer in Schichten und der Boiler ueber den Horizont, mit den Laeufen an_q oder (None) mit einem gewoehnlichen Regler: an, wenn die Mitte unter den noetigen Vorlauf + 1 K faellt oder der
    Boiler unter 43 C; aus, wenn unten nur noch 3 K am Ladeziel fehlen, oder unten 5 K ueber dem Vorlauf und der Boiler bei 48 C. -> (kalt, fehlt, an, oben): bis zu jedem Viertel aufgelaufen die Kelvinstunden
    des Duschwassers unter OHNE_APP_WW_C und die Waerme, die dem Haus fehlte (kWh); dazu der Puffer oben (C), soweit ihn das Duschwasser braucht, bis zum ersten Feuer. bis = nur so viele Viertel rechnen (weiter
    schaut der Vergleich nicht; mit dem ganzen Horizont kostete es dreimal so viel Zeit). Rein."""
    T = list(h['T']); n = len(T); c = h['c']; cb = h['cb']; b = h['b']; kombi = h['kombi']; an = h['an']; zl = h['ziel']; mi = n // 2 - 1; ls = 0
    K = []; F = []; A = []; O = []; ks = fs = 0.0
    def raus(kwh, unter, rl):   # oben entnehmen, solange es dort waermer als unter ist
        for _ in range(12):
            if kwh <= 1e-6 or T[0] <= unter + 0.05: break
            d = T[0] - rl; f = min(0.5, kwh / (c * d), 1.0); kwh -= f * c * d
            T[:] = [x + (y - x) * f for x, y in zip(T, T[1:] + [rl])]
        return kwh
    def rein(kwh, hub, zmax):
        for _ in range(12):
            u = T[n - 1]; t = min(zmax, u + hub if hub else max(T[0], u + HEISS_LADE_K))
            if kwh <= 1e-6 or t - u < 0.2: break
            f = min(0.5, kwh / (c * (t - u))); kwh -= f * c * (t - u); j = 0
            while j < n - 1 and T[j] >= t: j += 1
            T[j:] = [x + (y - x) * f for x, y in zip(T[j:], [t] + T[j:])]
    for i in range(N if bis is None else min(N, bis)):
        vl = h['vl'][i]; bw = T[0] - WW_ABSTAND_K if kombi else b
        if an_q is None:
            if an: an = ls < h['mn'] and T[-1] < zl - 1.0 or not (T[-1] > zl - 3.0 or T[-1] > vl + 5.0 and (bw is None or bw >= 48.0))
            else: an = T[mi] < vl + 1.0 or bw is not None and bw < 43.0 and T[-1] <= zl - 5.0
        else: an = bool(an_q[i])
        if h['ruhe'][i]: an = False
        ls = ls + 1 if an else 0; A.append(an)
        if h['heiss'][i] > 0.0: rein(h['heiss'][i], None, h['heiss_c'])
        if an and T[-1] < h['su']: x, y = h['th'][i]; rein(x + (y - x) * (T[-1] - 25.0) / 20.0, WP_HUB_K, zl)
        fs += raus(h['aus'][i], vl, vl - 5.0)
        z = h['zapf'][i]
        if kombi: raus(z, 15.0, 15.0); bw = T[0] - WW_ABSTAND_K
        elif b is not None:
            b -= z / cb
            if b < T[0] - WW_ABSTAND_K - 1.0: x = min(8.0 * DT_H, cb * (T[0] - WW_ABSTAND_K - b)); b += (x - raus(x, b + WW_ABSTAND_K, b)) / cb
            bw = b
        if bw is not None: ks += DT_H * max(0.0, OHNE_APP_WW_C - bw)
        K.append(ks); F.append(fs); O.append(O[-1] if O and i >= h['feuer'] else 0.0 if bw is None or i >= h['feuer'] else min(T[0], OHNE_APP_WW_C + WW_ABSTAND_K))
    return K, F, A, O


def ohne_app_oben(ref, ist, bis):
    """OHNE_APP_V1: um so viel K ist der Puffer in den letzten zwei Stunden vor bis oben kaelter als mit dem gewoehnlichen Regler, soweit ihn das Duschwasser braucht. An einem grossen Puffer merkt der Boiler eine
    Pause erst einen Tag spaeter, und wo die Waermepumpe gerade noch reicht, holt sie den Rueckstand nicht mehr auf. Rein."""
    a = max(0, bis - 8); return sum(ref[3][k] - ist[3][k] for k in range(a, bis)) / max(1, bis - a)


def ohne_app_fehlt(ref, ist, bis):
    """OHNE_APP_V1: das erste Viertel vor bis, bis zu dem es mit dem Plan kaelter ist als mit dem gewoehnlichen Regler (0,1 Kelvinstunden Duschwasser oder 0,3 kWh im Haus, am Ende 0,5 K oben), sonst None. Rein."""
    k = next((k for k in range(bis) if ist[0][k] > ref[0][k] + 0.1 or ist[1][k] > ref[1][k] + 0.3), None)
    return bis - 1 if k is None and bis > 0 and ohne_app_oben(ref, ist, bis) > 0.5 else k


def ohne_app_kalt(h, ref, out, bis):
    """OHNE_APP_V1: wie viel ein Plan zu kalt ist (Kelvinstunden): der Puffer unter der Grenze des Hauses im Kern, dazu das Duschwasser gegen den gewoehnlichen Regler. Rein."""
    i = ohne_app_lauf(h, out['R']['wp_an'], bis)
    return DT_H * sum(out.get('_fehlt') or ()) / P['holz_kwh_je_k'] + max([0.0] + [i[0][k] - ref[0][k] for k in range(bis)]) + max(0.0, ohne_app_oben(ref, i, bis))


def ohne_app_mass(E, o):
    """OHNE_APP_V1: um wie viel es mit dem Plan o in den naechsten OHNE_APP_WEIT_Q Vierteln kaelter ist als mit dem gewoehnlichen Regler: Kelvinstunden Duschwasser, K im Raumwasser und oben im Puffer zusammen;
    0.0, wo die Regel nicht gilt. Daran misst vt_13, ob sein Plan so warm ist wie der von plane(). Rein."""
    if not (OHNE_APP and ziel_netz_fuer_wp() == 'nach_preis' and not wp_heizt_selbst(E) and unten_netto(E) and not o.get('_konto') and '_zu' in o): return 0.0
    h = ohne_app_haus(E, o); u = o.get('_urlaub_k') or {}; b = min([OHNE_APP_WEIT_Q, h['feuer'] + OHNE_APP_HOLZ_Q] + ([u['aq']] if 'aq' in u else [])); r = ohne_app_lauf(h, None, b); i = ohne_app_lauf(h, o['R']['wp_an'], b)
    return max([0.0] + [i[0][k] - r[0][k] for k in range(b)]) + max([0.0] + [i[1][k] - r[1][k] for k in range(b)]) / P['holz_kwh_je_k'] + max(0.0, ohne_app_oben(r, i, b))


def ohne_app_viertel(h, ref, an_q, preis, bis, frei):
    """OHNE_APP_V1: die Viertel, die dem Plan an_q fehlen, damit es bis zum Viertel bis nie kaelter wird als mit dem gewoehnlichen Regler (ref). Zuerst alle, in denen der Regler auch liefe; dann faellt weg, was
    nicht noetig ist, das teure Ende jeder Luecke zuerst. Rein bis auf h."""
    an = [bool(x) for x in an_q]; zu = set()
    for _ in range(12):
        k = ohne_app_fehlt(ref, ohne_app_lauf(h, an, bis), bis)
        if k is None: break
        neu = [i for i in range(min(N, k + 1)) if ref[2][i] and not an[i] and frei(i)]
        if not neu: break
        for i in neu: an[i] = True
        zu.update(neu)
    if not zu: return []
    k0 = ohne_app_fehlt(ref, ohne_app_lauf(h, an, bis), bis); b_ = bis if k0 is None else k0   # auch die Laeufe des Reglers reichen nicht weiter als bis hier
    def kurz(x):   # Pausen von einem Viertel und Laeufe unter dem Mindestlauf: beides macht der Kern nicht mit
        n = 0; j = 0
        while j < N:
            e = j
            while e < N and x[e] == x[j]: e += 1
            n += e < N and (e - j < h['mn'] and (j > 0 or not h['an']) if x[j] else j > 0 and e - j < 2); j = e
        return n
    k_ = kurz(an)
    def gut(weg):
        x = [a and i not in weg for i, a in enumerate(an)]
        if kurz(x) > k_: return False
        return ohne_app_fehlt(ref, ohne_app_lauf(h, x, b_), b_) is None
    L = sorted(zu); G = []
    for i in L:
        if G and G[-1][-1] == i - 1: G[-1].append(i)
        else: G.append([i])
    for g in sorted(G, key=lambda g_: -sum(preis[i] for i in g_) / len(g_)):
        if gut(set(g)): W_ = set(g)
        else:
            W_ = set(); m = len(g) // 2; vorn = m and sum(preis[i] for i in g[:m]) / m >= sum(preis[i] for i in g[-m:]) / m - 1e-9; lo, hi = 0, len(g) - 1
            while lo < hi:   # so viele Viertel an diesem Ende duerfen weg
                x = (lo + hi + 1) // 2
                if gut(set(g[:x] if vorn else g[-x:])): lo = x
                else: hi = x - 1
            if lo: W_ = set(g[:lo] if vorn else g[-lo:])
        for i in W_: an[i] = False
        zu -= W_
    return sorted(zu)

RUHE_RESERVE = 0.12   # RUHE_RESERVE_V1 (V168): um so viel weniger Waerme rechnet der Plan der Waermepumpe vor einer Ruhezeit an, die der volle Puffer kaum ueberbrueckt. Rueckweg 0.0
RUHE_RESERVE_Q = 24   # hoechstens so viele Viertel vor der Ruhe

def ruhe_reserve(ru, zu, km, dk, pq):
    """RUHE_RESERVE_V1 -> (Faktor auf die Waerme der Waermepumpe je Viertel, {Beginn der Ruhe: so voll muss der Puffer dann sein, kWh}). Vor einer Ruhezeit, die der volle Puffer (dk) nur knapp oder gar nicht ueberbrueckt,
    zaehlt jede Kilowattstunde, und nachladen geht erst Stunden spaeter. Liefert die Waermepumpe dann etwas weniger als gerechnet (Abtauen, warmer Ruecklauf, falsche Angabe), geht das Haus mit halb leerem Puffer in die Ruhe:
    Ein Pruefhaus wurde so 0,2 K kaelter als ohne App. Darum rechnet der Plan in den Stunden, die das Fuellen braucht, mit RUHE_RESERVE weniger Waerme. Ueberbrueckt der Puffer die Ruhe leicht, bleibt alles, wie es war.
    ru = Ruhe je Viertel oder None, zu = Zu- und Abfluss je Viertel ohne sie, km = Untergrenze des Puffers, pq = ihre Waerme je Viertel. Rein."""
    n = len(zu); f = [1.0] * n; voll = {}
    if ru is None or RUHE_RESERVE <= 0.0: return f, voll
    for s in range(1, n):
        if not ru[s] or ru[s - 1]: continue
        weg = noetig = 0.0; k = s
        while k < n and ru[k]: weg -= zu[k]; noetig = max(noetig, km[k] + weg); k += 1
        if noetig <= (1.0 - RUHE_RESERVE) * dk: continue
        voll[s] = min(dk, noetig); lv = 0.0; k = s - 1
        while k >= 0 and not ru[k] and s - k <= RUHE_RESERVE_Q and lv < dk: f[k] = 1.0 - RUHE_RESERVE; lv += max(0.0, f[k] * pq + zu[k]); k -= 1
    return f, voll

RUHE_DURCH_Q = 8   # RUHE_DURCH_V1 (V168): so viele Viertel (mindestens zwei Mindestlaeufe) vor einer Ruhe, die der volle Puffer kaum ueberbrueckt, haelt ein Lauf nicht mehr an. Rueckweg 0
RUHE_DURCH_KWH = 3.0   # so weit ueber der Decke des Plans gemessen, ist der Puffer wirklich voll: dann haelt sie auch hier an (sonst verwirft pruefe() den Plan, bei grossen Puffern steht das Geraet erst 6 kWh darueber)
RUHE_DURCH_K = 4.0   # ... und nie mehr als so viele Grad: 3 kWh sind bei 200 l schon 13 K, eine Waermepumpe, die nur auf den Schalter hoert, heizte ihn auf 72 C

def halt_jetzt(E, decke, hs, rest):
    """LADEZIEL_HALT_V1 -> True: der gemessene Puffer ist am Ladeziel, und nichts haelt sie noch (rest: ein offener Mindestlauf, oder der Boiler neben dem Puffer ist kalt genug, um geladen zu werden -- sonst begaenne sie dafuer gleich wieder). Mit Schichtfuehlern zaehlen sie (ohne die Waerme hs ueber der Decke), sonst der Platz aus dem Konto. Rein."""
    h = E.get('halt_platz_kwh')
    if h is None or rest: return False
    p = decke - E['puffer_kwh'] + hs if E.get('puffer_schicht') or E.get('raum_kwh') is None else E['raum_kwh']
    return p <= h + 1e-9


def ruhe_durch_kwh(dk, pmax=None):
    """RUHE_DURCH_V1 -> so weit (kWh) darf der gemessene Puffer ueber der Decke dk stehen, bis der Lauf doch anhaelt: RUHE_DURCH_KWH, an kleinen Puffern RUHE_DURCH_K, nie ueber seine Hoechsttemperatur (pmax, kWh). Rein."""
    x = min(RUHE_DURCH_KWH, RUHE_DURCH_K * P['holz_kwh_je_k'])
    return x if pmax is None else max(0.0, min(x, pmax - dk))

def ruhe_durch(voll, n, mn=0):
    """RUHE_DURCH_V1 -> je Viertel, ob ein Lauf aus dem Netz bis zur Ruhe weitergeht, auch wenn der Puffer schon voll ist. voll = die Ruhezeiten aus ruhe_reserve. Hielt sie eine Stunde vor der Ruhe an, weil der Puffer rechnerisch
    voll war, kuehlte er bis dahin wieder ab, und der kurze Lauf danach ging in den Boiler: das Pruefhaus wurde nachts 0,3 K kaelter als ohne App. Ist der Puffer wirklich voll, haelt sie von selbst an. mn = Mindestlauf:
    haelt sie weniger als zwei davon vor der Ruhe an, passt danach oft kein Lauf mehr. Rein."""
    d = [False] * n
    for s in voll or ():
        for k in range(max(0, s - max(RUHE_DURCH_Q, 2 * mn)) if RUHE_DURCH_Q else s, min(s, n)): d[k] = True
    return d

GRENZE_WP = True   # GRENZE_WP_V1 (Einstellung netz_max_kw): die Laeufe der Waermepumpe aus dem Netz legen sich unter die Grenze am Hausanschluss, solange es dann noch rechtzeitig warm wird. Laeuft sie schon, bleibt sie an (wenige Zehntel kW mehr in der Vorhersage braechen sonst jeden Lauf ab); ist es wirklich zu viel, haelt der Treiber sie an. Rueckweg False
GRENZE_WP_EUR = 1.5   # je kWh darueber: mehr als jeder uebliche Preisabstand (wie ZUVIEL_EUR in basis/stromheizung.py)

def grenze_frei(E, R):
    """GRENZE_WP_V1: so viele kWh passen je Viertel neben Haushalt und Auto noch durch den Hausanschluss (der Akku haelt in diesen Laeufen); None ohne Grenze. Rein."""
    if not GRENZE_WP or E.get('anschluss_last_kw') is None: return None
    from basis import anschluss as _an
    g = _an.plan_kw(E['anschluss_last_kw']) * DT_H
    return [max(0.0, g - max(0.0, R['haushalt'][k] + R['auto'][k] - R['pv'][k])) for k in range(N)]

def grenze_zuviel(frei, R, k, pel):
    """-> kWh, die der Lauf in Viertel k ueber die Grenze traegt: was er dort aus dem Netz braucht, ohne den Platz. Rein."""
    return max(0.0, pel - max(0.0, R['pv'][k] - R['haushalt'][k] - R['auto'][k]) - frei[k])

def ww_laedt_vor(out, E, j):
    """WW_SCHWELLE_V1: laedt die Waermepumpe vor Viertel j gerade den Boiler? (aus dem Vordurchgang, am Planbeginn aus dem Merker). Rein."""
    if out.get('_wlq') is None: return True
    return bool(out['_wlq'][j - 1]) if j else bool(E.get('ww_laedt'))


def ww_laedt_weiter(out, laedt, sch, k):
    """WW_SCHWELLE_V1: nimmt der Boiler im Viertel k von einem Lauf Waerme? sch = was ihm mit der Zapfung dieses Viertels fehlt (kWh). Dieselbe Schwelle wie im
    Wasserfall: laedt sie ihn, bis zum Soll; sonst erst, wenn er unter ihre eigene Schwelle gefallen ist. Rein."""
    if out.get('_wlq') is None: return True
    if k == 0: return bool(out['_wlq'][0])   # in _wq[0] steckt schon alles, was ihm am Planbeginn fehlt, nicht nur die Zapfung: hier gilt, was der Vordurchgang sah
    f = out['_ww_wf'][k]; x = 0.05 * P['ww_kwh_je_k'] * f
    return sch - out['_wq'][k] > x if laedt else sch > out['_ww_d_an'] * f - x


def netz_block(out, E, d, ib, pfl, raum=False, fort=False, ab=0, mq_q=None):
    """NETZ_WP_V1: der Pflicht-Block fuer eine Luecke vor der Frist -> (start, laenge, reicht) oder None. d = das Viertel, in dem die Luecke
    erkannt wird (Streckenbeginn + Hoechstdauer; bei der Raumgrenze das Viertel davor). Der Block liegt ganz vor der Frist (Viertel < ib),
    beginnt nie in einem schon gesetzten Pflicht-Viertel und nur, wo die WP starten darf (Platz bis zur Decke >= raum_min_kwh, unten <=
    Startschranke im Vordurchgang) -- schliesst er an einen laufenden Pflicht-Lauf an, laeuft sie weiter. Nachgerechnet wie im Wasserfall:
    bis zum Start der Vordurchgang, danach Zu-/Abfluss ohne WP plus die WP-Waerme bei der unteren Schicht (sie steigt im Lauf, Stopp am
    Satt-Ziel unten oder an der Decke, kurz vor einer knappen Ruhezeit erst mit ihr (RUHE_DURCH_V1), nach dem Stopp faellt sie zum Ruecklauf) in diesem Block und in den schon gesetzten Pflicht-Vierteln.
    Laenge bis zum Stopp, mindestens der Mindestlauf, hoechstens NETZ_WP_MAX_H. reicht = bis d keine Strecke unter der Holz-Grenze laenger
    als die Hoechstdauer (die Strecke vor dem Start zaehlt mit, am Planbeginn auch die Zeit davor), bei der Raumgrenze zusaetzlich der
    Puffer in d ueber der Grenze. Wahl: unter den reichenden der billigste (EUR je kWh WP-Strom: Netz = Aufnahme minus der PV, die im
    Vordurchgang uebrig war, x Tibber-Preis), bei Gleichstand der spaetere; reicht keiner, der mit dem kleinsten Fehlbetrag unter der
    Grenze bis d (dann billiger, dann spaeter) -- die WP schafft es nicht allein. Faellige Luecke (d vor dem Mindestlauf) oder fort (dieselbe
    Strecke besteht nach einem Block weiter): der frueheste Start ab Viertel ab, auch bis zur Hoechstdauer nach dem Ende der gesetzten
    Bloecke (nach einem Satt-Stopp, sobald unten wieder unter der Startschranke ist), reicht = der Puffer kommt bis dahin wieder ueber
    die Grenze. Rein."""
    out = konto_sicht(out); R = out['R']; pr = out['preis']; zu = out.get('_zu') or [0.0] * N; km = out['kmin_q']; dk = out['decke']
    _pp = paar(E, 'plan'); mn = _pp['min_lauf_viertel']; mx = int(round(NETZ_WP_MAX_H / DT_H)); mq = int(round(stell(E, 'holz_bruecke_max_h') / DT_H)) if mq_q is None else mq_q   # URLAUB_V1: mq_q
    mo = min(mq, out['_ohne_raum_q']) if mq_q is None and out.get('_ohne_raum_q') is not None else mq   # OHNE_RAUM_V1 (V156): ein Block, der erst nach der erlaubten Zeit wirkt, reicht nicht (vorher galt er als gut, der Kern meldete dieselbe Luecke, und 60 Bloecke fuellten den Plan)
    su = out['stopp_u']; sr = out['schranke']; pq = _pp['pth_kw'] * DT_H; ukk = P['unten_kwh_je_k']; _un = unten_netto(E)
    gesetzt = set(pfl); best = None; _fe = out.get('_feuer'); _gf = grenze_frei(E, R)   # GRENZE_WP_V1
    unter = out.get('_fehlt') or [max(0.0, km[k] - x) for k, x in enumerate(R['puffer'])]   # LAUF_LANG_V1 (V157)
    _hq = out.get('_heiss') or [0.0] * (N + 1)   # HEISS_OBEN_V1
    _h0 = bool(out.get('_halt0')) and not (out.get('_ruhe_durch') or [False])[0]   # LADEZIEL_HALT_V1: jetzt steht sie
    _wl = _un and bool(E['sg4'] and E['verdichter']) and not _h0; _st = stell(E, 'wp_start_eur') if _un else 0.0   # NETZ_WEITER_V1 (V156): laeuft sie schon, darf der Block hier weitergehen (sie muss nicht neu starten koennen), und ein neuer Start kostet, was der Regler sagt -- sonst beendete jeder neue Plan den Lauf und setzte den Block spaeter neu an (26 Starts zu 15 min in 36 h)
    _bl = 0.0 if not _wl else NETZ_BLEIBT_WW_EUR if out.get('_ww_kalt0') else NETZ_BLEIBT_EUR   # NETZ_BLEIBT_V1 (V157)
    _gbs = wp_heizt_selbst(E)   # SELBST_HEIZT_V1: ihr Regler kennt keinen Preis -- er beginnt, wenn es noetig wird (der spaeteste Beginn, der reicht)
    faellig = d < mn or fort; rmin = (out.get('_konto') or {}).get('raum_min', out.get('_rm1', P['raum_min_kwh']))   # WP_WW_V1 (V156)
    de = min(N - 1, max([d, mq] + [k + 1 + mq for k in gesetzt]) if faellig else d)   # faellig/fort: auch nach schon gesetzten Bloecken
    p_0 = out.get('_p0', R['puffer'][0]); _sq = out.get('_wsq') or [0.0] * N; _wq = out.get('_wq') or [0.0] * N   # WW_SCHULD_V1: zuerst bekommt der Boiler, was er schuldet
    _ru = out.get('_ruhe') or [False] * N   # RUHE_V1 (V167)
    _vf = out.get('_ruhe_f') or [1.0] * N   # RUHE_RESERVE_V1
    _dq = out.get('_ruhe_durch') or [False] * N; _dv = out.get('_ruhe_durch_kwh', 0.0)   # RUHE_DURCH_V1
    _rs = None if faellig or not any(_ru) else next((k for k in range(min(d + mn, N) - 1, -1, -1) if _ru[k] and (k == 0 or not _ru[k - 1])), None)   # Beginn der letzten Ruhe, in die ein Lauf bis zur Luecke reichen kann
    _rn = _rs is not None and _rs <= d and all(any(_ru[k:k + mn]) for k in range(_rs, d + 1))   # die Luecke liegt in der Ruhe: davor vorheizen, so voll es geht
    if _rn and (_rs == 0 or R['wp_an'][_rs - 1]): return netz_block(out, E, d, ib, pfl, raum, True, max(ab, _rs), mq_q)   # sie laeuft schon bis zur Ruhe: weiter, sobald sie wieder darf
    while faellig and de < N - 1 and any(_ru[de:de + mn]): de += 1   # der frueheste Start danach
    vq = int(round(((out.get('_bruecke') or {}).get('vorher_h') or 0.0) / DT_H))
    # NETZ_SCHNELL_V1: dieselbe Rechnung wie bis V165 Zahl fuer Zahl, nur ohne doppelte Arbeit: Der erste Durchgang je Start sucht den Stopp und hoert dort auf, der zweite geht von da weiter statt von vorn.
    # Bis zum Stopp sehen beide denselben Block, und das Viertel des Stopps rechnet gleich, ob es zum Block zaehlt oder nicht. Was fuer alle Starts gilt, steht einmal davor
    _bz = P['holz_t_bezug_c']; _kk = P['holz_kwh_je_k']; _rl = P['rl_c']; _fv = P['rl_faktor_viertel']; _fr = P['rl_faktor_ruhe_viertel']; _bm = P['rl_bedarf_min_kwh']; _bd = R['bedarf']; _ur = E.get('_uruhe_q', ()); _gg = E.get('guetegrad'); _q = out['q']
    _tl = _tq_liste(E, _q); _pa = P['wp_pel_a_w']; _pb = P['wp_pel_b_w_k']; _vi = P['wp_vorlauf_ueber_isg_k']; _c0 = P['wp_cop_min']; _c1 = P['wp_cop_max']   # KERN_SCHNELL_V1: wp_pel_kw und wp_cop stehen unten an Ort und Stelle, dieselben Ausdruecke
    _rp = [rmin] * N if not any(_ru) or out.get('_konto') else [min(rmin, ruhe_platz(_ru, mn, zu, k, pq)) for k in range(N)]   # RUHE_VOLL_V1
    def lauf(j, st, k0, ende, bis_k, halt):   # Puffer und WP je Viertel ab k0 (Block bis ende und die gesetzten Viertel), st = Stand davor und bisherige Viertel (puffer, an, aufnahme, waerme); halt: nur bis zum ersten Viertel ohne WP
        lv, u, an, n, (sch, ld), pu, aw, ae, aq = st
        for k in range(k0, bis_k + 1):
            sch += _wq[k]; ld = ww_laedt_weiter(out, ld, sch, k); ws = sch if ld else 0.0; h = _hq[k]; z = zu[k]
            lk = lv - (h if h < lv else lv)
            _d = an and _dq[k] and lk < _dv   # RUHE_DURCH_V1: am vollen Puffer bis zur Ruhe weiter, gebucht wird nur, was noch hineinpasst
            if (k < ende or k in gesetzt) and not (_h0 and k == 0) and not _ru[k] and (lk < dk or _d) and not (an and n >= mn and u >= su and not _d) and (an or (u <= sr and dk - lk + ws >= _rp[k])) and not (_fe is not None and _fe[k] is not None and lk + _fe[k] > dk - rmin and (not an or n >= mn)):
                pel = (_pa + _pb * u) / 1000.0 * DT_H; tv = u + _vi; x = tv - _tl[k]; x = _gg * (tv + 273.15) / (x if x > 1.0 else 1.0); x = pel * (_c0 if x < _c0 else _c1 if x > _c1 else x); th = (x if x < pq else pq) * _vf[k]
                if _d and lk + th + z > dk: _x = min(1.0, max(0.02, (dk - lk - z) / th)); pel *= _x; th *= _x
                x = min(ws, th); sch -= x; lv = lv + th - x + z; u += (th if not _un else min(th - x, max(0.0, th - x + z))) / ukk; an = True; n += 1
            else:
                pel = 0.0; th = 0.0; an = False; n = 0; lv = lv + z
                if u > _rl:
                    if _bd[k] > _bm: u = _rl + (u - _rl) * _fv
                    elif k in _ur: u = _rl + (u - _rl) * _fr   # URLAUB_HK_AUS_V1
            if lv > 0.0: pu.append(lv)
            else: pu.append(lv if _un else 0.0); lv = 0.0   # LAUF_LANG_V1: an fremden Haeusern vor dem Abschneiden
            aw.append(an); ae.append(pel); aq.append(th)
            if _un:   # unten_mitte: waermer als die Mitte ist die untere Schicht nie
                h = _hq[k + 1]; m_ = _bz + (lv - (h if h < lv else lv)) / _kk
                if m_ < u: u = m_
            if halt and not an: break
        return lv, u, an, n, (sch, ld), pu, aw, ae, aq
    schon = lambda j: (j == 0 and _wl) or (j > 0 and (j - 1) in gesetzt and bool(R['wp_an'][j - 1]))   # laeuft sie vor Viertel j schon?
    anfang = lambda j, an: (R['puffer'][j - 1] if j else p_0, R['unten'][j - 1] if j else E['isg_unten_c'], an, mn if an else 0, (_sq[j - 1] if j else 0.0, ww_laedt_vor(out, E, j)), [], [], [], [])   # der Stand vor Viertel j
    _vs = None if faellig else next((s for s in sorted(out.get('_ruhe_voll') or ()) if s > d or _rs == s and _rn), None); fuell = {}; spaet = set()   # RUHE_RESERVE_V1: beginnt danach eine Ruhezeit, die der Puffer kaum ueberbrueckt,
    if _vs is not None and _vs - min(de, ib - mn) <= RUHE_RESERVE_Q:   # dann zaehlt zuerst, wie voll er bei ihrem Beginn ist; der Preis entscheidet nur unter den Anfaengen, mit denen er voll wird. Ohne das legte jeder neue Plan den Lauf ein Viertel spaeter
        _nz = out['_ruhe_voll'][_vs]
        for j in range(max(ab, _vs - 2 * RUHE_RESERVE_Q), min(de, ib - mn, _vs - mn) + 1):
            if j in gesetzt or RUHE_VOLL and not schon(j) and (j - 1) not in gesetzt and any(_ru[j:j + mn]): continue
            st = lauf(j, anfang(j, schon(j)), j, min(_vs, ib), _vs - 1, True); m = len(st[6])
            if not st[6][0]: continue
            pu, aw = (lauf(j, st, j + m, j + m, _vs - 1, False) if j + m < _vs else st)[5:7]
            if not any(not aw[t - 1 - j] and dk - pu[t - 1 - j] >= rmin for t in range(j + m, _vs - mn + 1)): fuell[j] = min(_nz, pu[-1])   # sonst passt danach noch ein ganzer Lauf vor die Ruhe
        spaet = {j for j, x in fuell.items() if x < max(fuell.values()) - 0.1 * pq}
    for j in [x for x in range(ab, min(de, ib - mn) + 1) if x not in spaet] + sorted(spaet):
        if j in gesetzt:
            continue
        if j in spaet and best is not None and best[0]: break   # nur, wenn von den anderen keiner reicht
        an = schon(j)
        if RUHE_VOLL and not an and (j - 1) not in gesetzt and any(_ru[j:j + mn]): continue   # RUHE_VOLL_V1: so kurz vor der Ruhe beginnt der Kern keinen Lauf; der Block stand vorher im Plan und lief nie. Einen gesetzten Block bis dahin verlaengern darf er
        st = lauf(j, anfang(j, an), j, j + min(mx, ib - j), min(N - 1, j + mx - 1), True)
        aw = st[6]
        if not aw[0]:
            continue   # die WP darf hier nicht starten
        L = len(aw) if aw[-1] else len(aw) - 1
        L = min(max(mn, L), mx)
        if L > ib - j:
            continue
        pu, aw, ae, aq = lauf(j, st, j + len(aw), j + L, max(de, j + L - 1), False)[5:]
        run = 0; k = j - 1   # die Strecke unter der Grenze, die vor dem Start schon laeuft (Vordurchgang)
        while k >= 0 and unter[k] > 1e-9:
            run += 1; k -= 1
        if k < 0: run += vq
        fehl = sum(unter[:j]); mrun = run; ueber = False
        for x, k in enumerate(range(j, de + 1)):
            if pu[x] < km[k] - 1e-9:
                run += 1; fehl += km[k] - pu[x]
            else:
                run = 0; ueber = True
            mrun = max(mrun, run)
        ok = ueber if faellig else (mrun <= mo and (not raum or run == 0))
        if j in spaet and not ok and best is not None: continue
        ks = [(x, k) for x, k in enumerate(range(j, j + L)) if not _un or k not in gesetzt]; el = sum(ae[x] for x, _k in ks)   # BLOCK_NEU_V1 (V161): Viertel, in denen sie ohnehin schon laeuft, zaehlen nicht mit
        if el <= 1e-9:
            continue
        kosten = sum(max(0.0, ae[x] - (R['export'][k] + R['akku_ein'][k] + R['ohm'][k])) * pr[k] for x, k in ks) / 100.0
        wert = (kosten + (0.0 if (j == 0 and _wl) or ((j - 1) in gesetzt and R['wp_an'][j - 1]) else _st) + (0.0 if _gf is None or (j == 0 and E['sg4'] and E['verdichter']) else GRENZE_WP_EUR * sum(grenze_zuviel(_gf, R, k, ae[x]) for x, k in ks))) / el; _bw = (kosten, sum(aq[x] for x, _k in ks))   # NACH_PREIS_V1: EUR und Waerme des Blocks (nur fuer den Preisvergleich mit Holz)
        if LAUF_NIMMT and _un and gesetzt:   # LAUF_NIMMT_V1
            _wg = [k for k in range(j + L, min(N, j + len(aw))) if k in gesetzt and R['wp_an'][k] and not aw[k - j]]
            if _wg: wert = max(wert, (wert * el - sum(R['wp_netz'][k] * pr[k] for k in _wg if 'wp_netz' in R) / 100.0) / max(0.05 * el, el - sum(R['wp_el'][k] for k in _wg)))   # nur teurer: ein Block, der fast nur einen anderen verdraengt, schien sonst umsonst und verbrauchte die Versuche
        if j in fuell: wert = round(wert, 3)   # RUHE_RESERVE_V1: kostet es fast dasselbe, der spaetere Beginn: davor passt dann noch ein Lauf
        if _gbs: wert = -float(j)   # SELBST_HEIZT_V1
        _mehr = pu[_rs - 1 - j] - R['puffer'][_rs - 1] if _rn and j < _rs else 0.0   # RUHE_V1: so viel voller ist er dadurch, wenn die Ruhe beginnt
        if faellig:   # so frueh wie moeglich
            best = (ok, 0.0, wert, j, L, _bw, _mehr)
            break
        if best is None or (ok and not best[0]):
            best = (ok, fehl, wert, j, L, _bw, _mehr)
        elif ok:
            if wert <= best[2] + 1e-12 - (_bl if best[3] == 0 else 0.0):   # NETZ_BLEIBT_V1 (V157): sie laeuft und duerfte weiterlaufen
                best = (ok, fehl, wert, j, L, _bw, _mehr)
        elif not best[0]:
            if fehl < best[1] - 1e-9 or (abs(fehl - best[1]) <= 1e-9 and wert <= best[2] + 1e-12):
                best = (ok, fehl, wert, j, L, _bw, _mehr)
    if _rs is not None and (best is None or _rn and not best[0] and best[6] < (0.0 if best[3] == 0 and _wl else pq) and R['puffer'][_rs - 1] > dk - max(rmin, mn * pq)): return netz_block(out, E, d, ib, pfl, raum, True, max(ab, _rs), mq_q)   # RUHE_V1: davor passt kein Lauf mehr, oder er braechte fast nichts (sonst fuellte sie den Tag ueber in halben Stunden nach)
    return (best[3], best[4], best[0], best[5][0], best[5][1]) if best else None   # NACH_PREIS_V1: + EUR, Waerme kWh (die Aufrufer bis V144 lesen [:3])

def ww_ankunft_q(out, E, iq):
    """WW_ANKUNFT_V1 (V166): so viele Viertel vor der Ankunft (iq) muss die Waermepumpe anfangen, damit der Boiler dann warm ist -- mindestens WW_ANKUNFT_Q, bei einer schwachen laenger. Rein."""
    if not out.get('_ww_d'): return WW_ANKUNFT_Q
    i = min(iq, N - 1); u = E['isg_unten_c']; th = min(wp_pel_kw(u) * DT_H * wp_cop(u, E['guetegrad'], _tq(E, out['q'], i)), paar(E, 'plan')['pth_kw'] * DT_H)
    return max(WW_ANKUNFT_Q, int(math.ceil(out['_ww_d'][i] * out['_ww_wf'][i] / max(1e-6, th))) + 2)

def ww_block(out, E, bis, ib, pfl, ab, frei, ende=None):
    """WW_DIREKT_V1 (V163): der Pflicht-Lauf fuer einen Boiler, den die Waermepumpe selbst laedt (neben dem Puffer) -> (Beginn, Laenge) oder None. bis = das Viertel, an dessen Ende er zu kalt zum Duschen ist.
    Der Lauf beginnt fruehestens, wenn sie ihn von selbst nachladen wuerde (ww_direkt_an), spaetestens in bis; dazwischen im billigsten Viertel (Netzstrom je kWh Aufnahme, bei Gleichstand das spaetere).
    ab = nur danach; frei(k): darf sie dort Netz nehmen? Wie voll der Puffer ist, zaehlt nicht.
    ende (WW_ANKUNFT_V1, V166) = bis dahin soll er warm sein (die Ankunft aus dem Urlaub); vorher begann der Lauf im schlechtesten Fall erst dann. Rein."""
    R = out['R']; D = out['_ww_d']; _pp = paar(E, 'plan'); mn = _pp['min_lauf_viertel']; pq = _pp['pth_kw'] * DT_H; pr = out['preis']; best = None; s0 = bis; _gf = grenze_frei(E, R)   # GRENZE_WP_V1
    while s0 - 1 > ab and D[s0 - 1] >= out['_ww_d_an'] - 1e-9: s0 -= 1
    _ru = out.get('_ruhe')   # RUHE_V1 (V167): der letzte Beginn davor, auch wenn er noch nicht nachgeladen wuerde
    if _ru is not None and ww_schwelle(E): _fr = frei; frei = lambda k: _fr(k) and not _ru[k]   # WW_SCHWELLE_V1: vor der Schwelle bekaeme der Boiler von dem Lauf nichts
    elif _ru is not None:
        _fr = frei; frei = lambda k: _fr(k) and not _ru[k]
        while s0 - 1 > ab and all(any(_ru[k:k + mn]) for k in range(s0, min(bis, N - 1) + 1)): s0 -= 1
    for j in range(s0, min(bis, ib - mn, N - mn) + 1):
        if j in pfl or R['wp_an'][j] or not all(frei(k) for k in range(j, j + mn)): continue
        u = R['unten'][j - 1] if j else E['isg_unten_c']; pel = wp_pel_kw(u) * DT_H; th = min(pel * wp_cop(u, E['guetegrad'], _tq(E, out['q'], j)), pq)
        L0 = int(math.ceil(D[j] * (1.0 if ende is None else out['_ww_wf'][j]) / max(1e-6, th))); _e = ib if ende is None else min(ib, ende); knapp = max(0, L0 - (_e - j)) if ende is not None else 0   # WW_ANKUNFT_V1: endet das Netz-Fenster, bevor er warm ist, zaehlt zuerst, dass er warm wird, dann der Preis. Dazu zaehlt, dass sie fuer das heissere Wasser laenger braucht (_ww_wf wie im Kern)
        L = max(mn, min(L0, ib - j)); L = next((x for x in range(mn, L) if not frei(j + x)), L)
        w = sum(max(0.0, pel - (R['export'][k] + R['akku_ein'][k] + R['ohm'][k])) * pr[k] + (0.0 if _gf is None else 100.0 * GRENZE_WP_EUR * grenze_zuviel(_gf, R, k, pel)) for k in range(j, j + L)) / (pel * L)
        if best is None or (not wp_heizt_selbst(E) and (knapp < best[3] or (knapp == best[3] and w <= best[0] + 1e-12))): best = (w, j, L, knapp)   # SELBST_HEIZT_V1: ihr Regler laedt ihn, sobald er abgekuehlt ist
    return best[1:3] if best else None


def netz_info(out, aktiv, bis, n_grund, nw):
    """NETZ_WP_V1 -> Attribut wp_netz (< 300 B). Rein."""
    if not aktiv:
        return {'aktiv': False, 'grund': n_grund[:80]}
    R = out['R']; q = out['q']; pr = out['preis']; pf = set(out.get('pflicht') or ())
    wn = R.get('wp_netz') or [0.0] * N
    ber = []
    for k in range(N):
        if k in pf and R['wp_an'][k]:
            if ber and ber[-1][1] == k: ber[-1][1] = k + 1
            else: ber.append([k, k + 1])
    heute = q[0].astimezone(TZ).date()
    kwh = sum(wn); eur = sum(wn[k] * pr[k] for k in range(N)) / 100.0
    kh = sum(wn[k] for k in range(N) if q[k].astimezone(TZ).date() == heute)
    eh = sum(wn[k] * pr[k] for k in range(N) if q[k].astimezone(TZ).date() == heute) / 100.0
    rv = out.get('_rv_unter')
    reicht = not nw   # dieselbe Regel wie fuer Holz: eine Luecke, die kein Block schliesst (ein kurzes Unterschreiten des Raums ist keine)
    if nw: g = nw
    elif ber: g = '%d %s aus dem Netz bis %s' % (len(ber), 'Block' if len(ber) == 1 else 'Bloecke', bis.strftime('%d.%m. %H:%M'))
    else: g = 'kein Netz noetig bis %s' % bis.strftime('%d.%m. %H:%M')
    if not nw and rv is not None and rv < bis: g += ', Raum kurz unter der Grenze ab %s' % rv.strftime('%d.%m. %H:%M')
    d_ = {'aktiv': True, 'bis': iso(bis), 'viertel': ['%s-%s' % (q[a_].strftime('%d.%m. %H:%M'), echt_plus(q[b_ - 1], 15).strftime('%H:%M')) for a_, b_ in ber][:3],
          'kwh_48h': round(kwh, 1), 'eur_48h': round(eur, 2), 'kwh_heute': round(kh, 1), 'eur_heute': round(eh, 2), 'reicht': reicht, 'grund': g[:80]}
    if nw.startswith('Luecke ab '):   # fuer den Waechter (V48): ab wann die WP es nicht allein schafft; der Grund ohne die Zeit (< 300 B)
        d_['luecke_ab'] = nw[10:22]; d_['grund'] = nw[22:].lstrip(':, ')[:80]
    return d_

def _u_lauf(out, E, gesetzt, j, L, bis_k):
    """URLAUB_V1: Puffer und WP je Viertel ab j mit dem Block [j, j+L) und den gesetzten Pflicht-Vierteln -> (puffer, an, aufnahme).
    Dieselbe Rechnung wie lauf() in netz_block (Vordurchgang bis j, danach Zu-/Abfluss ohne WP plus die WP-Waerme bei der unteren Schicht,
    Stopp am Satt-Ziel unten oder an der Decke). Rein."""
    R = out['R']; zu = out.get('_zu') or [0.0] * N; dk = out['decke']; _pp = paar(E, 'plan'); mn = _pp['min_lauf_viertel']   # PAAR_KERN_V1 (V117)
    su = out['stopp_u']; sr = out['schranke']; pq = _pp['pth_kw'] * DT_H; ukk = P['unten_kwh_je_k']; _un = unten_netto(E)
    lv = R['puffer'][j - 1] if j else out.get('_p0', R['puffer'][0]); u = R['unten'][j - 1] if j else E['isg_unten_c']
    an = j > 0 and (j - 1) in gesetzt and bool(R['wp_an'][j - 1]); n = mn if an else 0
    pu = []; aw = []; ae = []; _wq = out.get('_wq') or [0.0] * N; sch = (out.get('_wsq') or [0.0] * N)[j - 1] if j else 0.0; ld = ww_laedt_vor(out, E, j)   # WW_SCHULD_V1: wie lauf() in netz_block
    for k in range(j, bis_k + 1):
        sch += _wq[k]; ld = ww_laedt_weiter(out, ld, sch, k); ws = sch if ld else 0.0
        pf = (j <= k < j + L or k in gesetzt) and not (out.get('_ruhe') and out['_ruhe'][k])   # RUHE_V1
        _d = an and pf and bool(out.get('_ruhe_durch')) and out['_ruhe_durch'][k] and lv < out['_ruhe_durch_kwh']   # RUHE_DURCH_V1
        if pf and (lv < dk or _d) and not (an and n >= mn and u >= su and not _d) and (an or (u <= sr and dk - lv + ws >= P['raum_min_kwh'])):
            pel = wp_pel_kw(u) * DT_H; th = min(pel * wp_cop(u, E['guetegrad'], _tq(E, out['q'], k)), pq) * (out.get('_ruhe_f') or [1.0] * N)[k]
            if _d and lv + th + zu[k] > dk: _x = min(1.0, max(0.02, (dk - lv - zu[k]) / th)); pel *= _x; th *= _x
            x = min(ws, th); sch -= x; lv = lv + th - x + zu[k]; u += (th if not _un else min(th - x, max(0.0, th - x + zu[k]))) / ukk; an = True; n += 1
        else:
            pel = 0.0; an = False; n = 0; lv = lv + zu[k]
            if R['bedarf'][k] > P['rl_bedarf_min_kwh'] and u > P['rl_c']:
                u = P['rl_c'] + (u - P['rl_c']) * P['rl_faktor_viertel']
            elif k in E.get('_uruhe_q', ()) and u > P['rl_c']:   # URLAUB_HK_AUS_V1
                u = P['rl_c'] + (u - P['rl_c']) * P['rl_faktor_ruhe_viertel']
        lv = max(0.0, lv); pu.append(lv); aw.append(an); ae.append(pel)
        if _un: u = min(u, unten_mitte(lv))
    return pu, aw, ae

def urlaub_block(out, E, vq, iq, pfl, ziel):
    """URLAUB_V1: der naechste Vorheiz-Block -> (start, laenge) oder None. Start ab vq (Vorheizen), ganz vor der Ankunft (Viertel < iq), nie in
    einem schon gesetzten Pflicht-Viertel, nur wo die WP starten darf; Laenge bis zum Stopp (mindestens der Mindestlauf, hoechstens
    NETZ_WP_MAX_H). Wahl: unter den Bloecken, nach denen der Puffer bei der Ankunft das Ziel erreicht, der billigste (Netz = Aufnahme minus die
    PV, die im Vordurchgang uebrig war, x Tibber-Preis), bei Gleichstand der spaetere; reicht keiner, der den Puffer bei der Ankunft am
    meisten hebt (dann billiger, dann spaeter). Ein Block, der weniger als 1 kWh hebt, zaehlt nicht. Rein."""
    R = out['R']; pr = out['preis']; mn = paar(E, 'plan')['min_lauf_viertel']; mx = int(round(NETZ_WP_MAX_H / DT_H))   # PAAR_KERN_V1 (V117)
    gesetzt = set(pfl); best = None
    for j in range(max(0, vq), iq - mn + 1):
        if j in gesetzt:
            continue
        _, aw, _ = _u_lauf(out, E, gesetzt, j, min(mx, iq - j), min(N - 1, j + mx - 1))
        if not aw[0]:
            continue
        L = next((x for x in range(len(aw)) if not aw[x]), len(aw))
        L = min(max(mn, L), mx)
        if L > iq - j:
            continue
        pu, _, ae = _u_lauf(out, E, gesetzt, j, L, iq - 1)
        p0, _, _ = _u_lauf(out, E, gesetzt, j, 0, iq - 1)
        hub = pu[-1] - p0[-1]
        if sum(ae[:L]) <= 1e-9 or hub < 1.0:
            continue
        kosten = sum(max(0.0, ae[x] - (R['export'][k] + R['akku_ein'][k] + R['ohm'][k])) * pr[k] for x, k in enumerate(range(j, j + L))) / 100.0
        schl = (0, kosten, -j) if pu[-1] >= ziel - 1e-9 else (1, -hub, kosten, -j)
        if best is None or schl < best[0]:
            best = (schl, j, L)
    return (best[1], best[2]) if best else None

def urlaub_info(out, ul, uk, ugr, grenze_c):
    """URLAUB_V1 -> Attribut urlaub (< 300 B). Rein."""
    if ul is None or not ul.get('aktiv'):
        return {'aktiv': False, 'grund': ((ul or {}).get('grund') or 'aus')[:80]}
    R = out['R']; q = out['q']; pr = out['preis']; pf = sorted(set(out.get('pflicht') or ())); ku = out.get('_urlaub_k') or {}
    wn = R.get('wp_netz') or [0.0] * N; vq = uk['vq']; iq = uk['iq']; aq = uk.get('aq', 0); hz = ul.get('heizung')
    nk = [k for k in pf if aq <= k < vq and R['wp_an'][k]]
    kwh = sum(wn[k] for k in range(min(iq, N))); eur = sum(wn[k] * pr[k] for k in range(min(iq, N))) / 100.0
    rmin = ku.get('raum_min_c'); ran = ku.get('raum_an_c')
    warm = None if iq >= N or ran is None else bool(ran >= grenze_c - 0.05)
    if hz is not None:   # URLAUB_ALLE_V1: warm heisst auch Puffer und Boiler (senkt niemand ab, nur die beiden); ein Notlauf ist nur, was die Notgrenze ausloest
        if hz != 'app': warm = None if iq >= N else hz != 'not' or ran is None or ran + iq * DT_H / URLAUB_H_JE_K >= grenze_c - 0.05   # an der Notgrenze ist auch das Haus kalt
        if warm: warm = (not out.get('_fehlt') or out['_fehlt'][iq - 1] <= 5.0 * P['holz_kwh_je_k']) and not (R.get('ww_c') and (out.get('ww') or {}).get('min_c') is not None and R['ww_c'][iq - 1] < WW_DUSCH_C - 1.0)
        if rmin is None or rmin > ul['notgrenze_c'] + URLAUB_NOT_AB_K: nk = []
    if hz not in (None, 'app'): g = {'not': 'Notgrenze erreicht: heizt normal', 'raum': 'kein Raumf\u00fchler: heizt normal'}.get(hz, 'heizt normal')   # URLAUB_ALLE_V1
    elif not ku.get('raum'): g = 'Raum nicht lesbar: kein Notblock'
    elif ul.get('absenk_ab') is not None and q[0] + dt.timedelta(minutes=15) <= ul['absenk_ab']: g = 'normal bis %s, dann abgesenkt' % ul['absenk_ab'].strftime('%d.%m. %H:%M')
    elif q[0] < ul['vorheiz_ab']: g = 'abgesenkt, Vorheizen ab %s' % ul['vorheiz_ab'].strftime('%d.%m. %H:%M')
    else: g = 'Vorheizen bis %s' % ul['bis'].strftime('%d.%m. %H:%M')
    for z in (ku.get('grund'), ugr):
        if z: g += '; ' + z
    d_ = {'aktiv': True, 'bis': iso(ul['bis'])}
    if hz is not None: d_['heizung'] = hz; d_['wieder_ab'] = iso(ul['ww_ab'])   # wieder_ab: ab dann gilt fuer alle Geraete wieder der Alltag
    if ul.get('absenk_ab') is not None and q[0] + dt.timedelta(minutes=15) <= ul['absenk_ab']: d_['absenken_ab'] = iso(ul['absenk_ab'])   # nur solange es noch kommt ('Urlaub ab')
    d_.update({'vorheizen_ab': iso(ul['vorheiz_ab']), 'notgrenze_c': ul['notgrenze_c'],
               'raum_min_c': round(rmin, 1) if rmin is not None else None, 'not_ab': q[nk[0]].strftime('%d.%m. %H:%M') if nk else None,
               'netz_kwh_48h': round(kwh, 1), 'netz_eur_48h': round(eur, 2), 'warm': warm, 'grund': g[:72]})
    _ue = len(json.dumps(d_, ensure_ascii=True)) - (295 if hz is None else 420)   # < 300 B (Div. 303): zur Not kuerzt der Grund
    if _ue > 0: d_['grund'] = d_['grund'][:max(16, len(d_['grund']) - _ue)]
    return d_

# ---------------- GETRENNT_VERSORGT_V1 (V166): Haus und Duschwasser zaehlen im Plan jedes fuer sich ----------------
# Zwei Stellen warfen sie zusammen. (1) Sind am Planbeginn beide zu kalt, setzt der Plan den Lauf fuers Haus und merkt sich die Strecke als versorgt (netz_ab), das Duschwasser gleich mit:
# die Waermepumpe hoerte auf, sobald das Haus warm war, und niemand rief das Holz. (2) Ein Feuer, das nur das Duschwasser braucht, verdeckte alles, was das Haus bis dahin brauchte: mit
# 'Holz aus bis' in 36 Stunden stand sie bis dahin still. Jetzt: laeuft sie fuers Haus, laeuft sie weiter, bis auch das Wasser warm ist; dauert das mindestens HOLZ_HILFT_Q laenger als bis
# zum naechsten Feuer, kommt das Holz dazu; und bis zu einem Feuer fuers Wasser versorgt sie das Haus. Nur fremde Haeuser, mit Urlaub im Plan nur (2). Zahlen: BAU_2026-12-75 6c.
GETRENNT_VERSORGT = True

# ---------------- HOLZ_HALTEN_V1 (V164): eine angesagte Holz-Zeit bleibt, bis klar ist, dass sie nicht stimmt ----------------
# Holz macht ein Mensch, er richtet seinen Tag danach. Der Plan sucht aber jedes Viertel den spaetesten Start neu, und der wandert mit dem, was die Fuehler am Puffer gerade zeigen:
# in 48 h sprang die Zeit an einem Haus mit Scheitholz viermal um mehr als eine Stunde (abends 15:00, nachts bis 20:45, am Morgen zurueck auf 18:15), an einem mit Waermepumpe
# erschien und verschwand die Ladung an einem Nachmittag neunmal (Gesamtpruefung 23.12.2026, H4-B1). Jetzt gilt an fremden Haeusern: braucht es das Holz frueher, gilt das sofort. Braucht
# es das Holz spaeter oder gar nicht mehr, bleibt die angesagte Zeit; erst HOLZ_HALTEN_S Stunden spaeter und das HOLZ_HALTEN_D Stunden lang in jedem Plan gibt sie frei, ebenso, wenn
# sie da ist und so viel Zeit bleibt. Brennt es schon, gilt die neue Rechnung. Der ganze Plan rechnet mit der gehaltenen Zeit, nicht nur die Anzeige.
HOLZ_HALTEN = True
HOLZ_HALTEN_S = 3.0     # so viel spaeter muss es reichen, bevor die Ansage faellt. Gesetzt, an sechs Zwei-Tage-Laeufen geprueft
HOLZ_HALTEN_D = 2.0     # ... und so lange am Stueck

def _urlaub_nah(E, jetzt):
    """HOLZ_HALTEN_V1 -> beruehrt ein Urlaub diesen Plan? Einer in drei Wochen aendert an der angesagten Holz-Zeit nichts. Rein."""
    ul = urlaub_lage(E, jetzt); return ul['aktiv'] and ul['absenk_ab'] < jetzt + dt.timedelta(hours=48)

def holz_halten(E, out, jetzt):
    """HOLZ_HALTEN_V1 -> (Viertel der angesagten Ladung oder None, seit wann das Holz deutlich spaeter reichen wuerde oder None). Rein."""
    hl = (E.get('vorplan') or {}).get('holz') or {}; al = (hl.get('ladungen') or [None])[0]
    if not HOLZ_HALTEN or al is None or not unten_netto(E) or _urlaub_nah(E, jetzt) or any(a_ > 0 for a_ in list(E.get('wf_abbrand') or ())[:1]): return None, None
    q = out['q']; p = next((k for k in range(N) if q[k].strftime('%d.%m. %H:%M') == al), None)
    if p is None or not stell(E, 'holz_nachlegen_ab_h') <= q[p].astimezone(TZ).hour < stell(E, 'holz_nachlegen_bis_h'): return None, None   # vorbei, oder das Fenster ist jetzt ein anderes
    ha_, bis_, _ = holz_aus_lage(E, jetzt)
    if ha_ and q[p] < bis_: return None, None   # 'Holz aus bis' geht vor
    neu = min(out.get('_holz_q') or [N])
    if neu <= p: return None, None
    if (neu - p) * DT_H < HOLZ_HALTEN_S: return p, None
    seit = parse_iso(hl['spaeter_seit']) if hl.get('spaeter_seit') else jetzt
    return (None, None) if p == 0 or (jetzt - seit).total_seconds() >= HOLZ_HALTEN_D * 3600.0 - 1.0 else (p, seit)

# ---------------- HOLZ_KAM_NICHT_V1 (V167): der Plan wartet nicht auf ein Feuer, das niemand angezuendet hat ----------------
# Der Plan zaehlt eine Ladung ab dem Viertel als sicher, in dem er sie ruft. Zuendet niemand, ruft er sie im naechsten Viertel wieder 'ab jetzt', und die Waermepumpe stand stundenlang
# fuer ein Feuer, das nie kam: der Puffer fiel von 43 auf 35 C, danach holte sie es nicht mehr auf (Haus mit Holzkessel, Ladeziel 43 C, 8 K kaelter; Gesamtpruefung 24.12.2026, P4-B48).
# Wo sie Netz nach Preis nehmen darf, gilt jetzt: Ruft der Plan eine halbe Stunde lang Holz, ohne dass es brennt, rechnet er wie ohne Holzkessel weiter, bis es brennt oder HOLZ_KAM_H
# Stunden nach dem letzten Ruf vorbei sind: beim ersten Mal ein halber Tag (einmal vergessen), blieb es seit dem letzten Feuer schon einmal aus, drei Tage. Das Holz sagt er weiter an,
# mit denselben Zeiten wie vorher. Rueckweg: False
HOLZ_KAM_NICHT = True
HOLZ_KAM_Q = 2              # so viele Viertel darf das Feuer auf sich warten lassen. Gesetzt
HOLZ_KAM_H = (12.0, 72.0)   # Gesetzt

def holz_max(E):
    """HOLZ_KAM_NICHT_V1 -> so viele Ladungen darf dieser Plan zaehlen. Rein."""
    return 0 if E.get('holz_ohne') else P['holz_ladung_max']

def holz_kam_nicht(E, out, jetzt):
    """HOLZ_KAM_NICHT_V1: out = der Plan, der das Holz ansagt -> None (alles wie immer) oder der Merkzettel fuer den naechsten Plan: 'seit' = seit wann er vergeblich ruft, 'bis' = so lange
    traut er keinem Feuer, 'mal' = so oft blieb es seit dem letzten Feuer aus. Rein."""
    if not HOLZ_KAM_NICHT or P['holz_ladung_max'] <= 0 or ziel_netz_fuer_wp() != 'nach_preis' or not wp_darf_netz(E) or not paar(E, 'plan')['im_kern'] or _urlaub_nah(E, jetzt): return None   # wp_darf_netz: nur fremde Haeuser; angehalten oder gesperrt heizt nur das Holz
    if any(a_ > 0 for a_ in list(E.get('wf_abbrand') or ())[:1]): return None   # es brennt
    m = ((E.get('vorplan') or {}).get('holz') or {}).get('ohne_feuer') or {}; ruft = min(out.get('_holz_q') or [N]) == 0; mal = m.get('mal', 0)
    neu = lambda mal_: iso(echt_plus(jetzt, 60 * HOLZ_KAM_H[min(mal_, len(HOLZ_KAM_H)) - 1]))
    if m.get('bis') and parse_iso(m['bis']) > jetzt: return dict(m, bis=neu(mal)) if ruft else m
    if not ruft: return {'mal': mal} if mal else None
    seit = m['seit'] if m.get('seit') and not m.get('bis') else iso(jetzt)
    if (jetzt - parse_iso(seit)).total_seconds() >= HOLZ_KAM_Q * 900.0 - 60.0: return {'seit': seit, 'bis': neu(mal + 1), 'mal': mal + 1}
    return dict({'seit': seit}, **({'mal': mal} if mal else {}))

def holz_ansage(o, mit, m):
    """HOLZ_KAM_NICHT_V1: der Plan o ohne Holz sagt an, was der Plan mit Holz (mit) ruft, und traegt den Merkzettel m weiter."""
    if m.get('bis'):
        for k_ in ('holz_ab', 'holz_kwh', 'holz_haus_kwh', '_holz_q'):
            if k_ in mit: o[k_] = mit[k_]
        o['_holz_puffer'] = mit.get('_holz_puffer') or mit['R']['puffer']   # HOLZ_ZWEI_V1: Platz fuer die zweite Fuellung zaehlt im Plan, in dem die erste brennt
        o['holz_ladung'] = dict(mit['holz_ladung'])
        if o.get('ww') and (mit.get('ww') or {}).get('holz'): o['ww'] = dict(o['ww'], holz=True, **({'holz_um': mit['ww']['holz_um']} if mit['ww'].get('holz_um') else {}))
    o['holz_ladung']['ohne_feuer'] = m

WW_ANKUNFT_Q = 8      # WW_ANKUNFT_V1 (V166): so viele Viertel vor der Ankunft darf der Boiler mindestens geladen werden, auch ohne Vorheizen. Gesetzt
URLAUB_PREIS = True   # URLAUB_PREIS_V1 (V166): Rueckweg sed -i 's/^URLAUB_PREIS = True/URLAUB_PREIS = False/' (Ordner v168, diese Datei), dann wie V165

HOLZ_ZWEI = True      # HOLZ_ZWEI_V1: Rueckweg False
HOLZ_ZWEI_H = 16.0    # Gemessen: Feuer, die laut Plan bis 16 h auseinander liegen
HOLZ_WASSER = True    # HOLZ_WASSER_V1: Rueckweg False

HOLZ_HAUS_KNAPP = True    # HOLZ_HAUS_KNAPP_V1: Rueckweg False
HOLZ_HAUS_WARM = True     # HOLZ_HAUS_WARM_V1: Rueckweg False

def _holz_echtes_ziel(E, jetzt, haus):
    """-> das Viertel, in dem ein Plan mit dem wirklichen Ladeziel der Waermepumpe zuerst Holz ruft (N: keins). haus: die Untergrenze bleibt am noetigen Vorlauf, auch wo sie ihn nicht erreicht.
    P ist danach wie vorher."""
    alt = {k_: P[k_] for k_ in ('holz_max_kwh', 'raum_min_kwh')}
    W = {k_: v_ for k_, v_ in E.items() if k_ not in ('ziel_mehr_k', 'decke_warm_kwh', 'holz_halten', 'holz_lauf')}
    W.update(kurve=dict(E['kurve']), stopp_kwh=E['decke_warm_kwh'], satt_unten_c=E['satt_unten_c'] - E['ziel_mehr_k'])
    if E.get('raum_kwh') is not None: W['raum_kwh'] = max(0.0, E['raum_kwh'] - (E['stopp_kwh'] - E['decke_warm_kwh']))   # der Platz bis zur gehobenen Decke -> bis zur wirklichen: derselbe Inhalt, hoechstens voll
    try:
        raum_min_setzen(W['stopp_kwh']); grenze_fremd(W, False)
        if haus: W['grenze_max_kwh'] = None; P['holz_max_kwh'] = max(P['holz_max_kwh'], E.get('puffer_max_kwh') or 0.0)
        return min(plane(W, jetzt).get('_holz_q') or [N])
    finally: P.update(alt)

def holz_fuers_wasser(E, out, jetzt):
    """HOLZ_WASSER_V1 -> das Viertel, in dem das Holz fuers Duschwasser brennen soll, oder None. Bei knappem Ladeziel rechnet der Plan mit einer gehobenen Decke, damit ihre Laeufe Platz haben
    (LADEZIEL_KNAPP_V1); so warm macht sie den Puffer aber nicht. Haengt das Duschwasser am Puffer und reicht ihr wirkliches Ladeziel nicht zum Duschen, half vorher das Holz -- mit der gehobenen
    Decke hielt der Plan es fuer warm genug und rief keins mehr (Kombispeicher 300 bis 800 l, Ladeziel 36 bis 40 C). Wann es brennen soll, sagt deshalb der Plan mit ihrem wirklichen Ladeziel;
    ihre Laeufe bleiben die mit der gehobenen Decke."""
    if not HOLZ_WASSER or not E.get('ziel_mehr_k'): return None
    wk = ww_kern(E, out['q'])
    if not wk['wp_puffer'] or wk['wp_oben'] or wk.get('lau'): return None   # das Duschwasser haengt nicht am Puffer, sie macht es selbst warm genug, oder auch Holz hilft nicht
    p = _holz_echtes_ziel(E, jetzt, False)
    return p if p < min(out.get('_holz_q') or [N]) else None

def holz_fuers_haus(E, out, jetzt):
    """HOLZ_HAUS_KNAPP_V1 -> das Viertel, in dem das Holz fuers Haus brennen soll, oder None. Liegt der noetige Vorlauf mehr als einen Durchgang ueber dem Ladeziel, heizt die Waermepumpe das Haus
    allein nicht. Mit der gehobenen Decke (LADEZIEL_KNAPP_V1) glaubte der Plan es doch: er sagte am Abend 'Holz ab morgen 16:30', und in der Nacht fiel der Raum von 19,5 auf 17,5 C, bevor er das
    Holz fuer 6 Uhr rief (Haus mit Holzkessel, Ladeziel 38 C, noetig 47 C). Jetzt sagt er am Mittag 'heute 20:45'. Nur mit bekanntem Vorlauf (Angabe oder HA): geschaetzt liegt er unter dem Ladeziel.
    Zuendet niemand, gilt HOLZ_KAM_NICHT_V1."""
    if not HOLZ_HAUS_KNAPP or not E.get('ziel_mehr_k') or holz_max(E) <= 0: return None
    t_, _ = holz_t_aussen(E)
    if t_ is None or holz_vl2_c(E['kurve'], min(t_), E['kurve']['s']) - E['ziel_c'] <= STOPP_FREMD_K: return None
    p = _holz_echtes_ziel(E, jetzt, True)
    return p if p < min(out.get('_holz_q') or [N]) else None

def plan_mit_ansage(E, frei, jetzt):
    """HOLZ_HALTEN_V1 -> (Plan, seit): der Regelplan mit der angesagten Ladung, oder frei (der Plan ohne sie). Bis das Holz brennt, darf es im Haus nicht kaelter werden als ohne die Ansage:
    sonst wartet die Waermepumpe auf ein Feuer, das noch Stunden weg ist (Zufallshaus 112: 0,2 K). Gezaehlt werden die Kelvinstunden, die der Puffer mehr als 1 K unter dem noetigen
    Vorlauf liegt (1 K wie in RUND_K_V1), und die Waerme, die ganz fehlt. Setzt E['holz_halten'], der Rest des Plans rechnet damit."""
    w = holz_fuers_wasser(E, frei, jetzt); h = holz_fuers_haus(E, frei, jetzt); vor = None; fw = h is None or w is not None and w <= h
    if w is not None or h is not None:   # HOLZ_WASSER_V1, HOLZ_HAUS_KNAPP_V1: was frueher noetig ist
        E['holz_halten'] = vor = (w if fw else h, fw)
        if HOLZ_HAUS_WARM and not fw: E['holz_lauf'] = tuple(k for k in frei.get('pflicht') or () if k < h)   # HOLZ_HAUS_WARM_V1: bis es brennt, laeuft die Waermepumpe wie ohne die Ansage. Vorher stand sie:
        # die Strecke bis zum Feuer galt als ueberbrueckt, ein 300-l-Puffer fiel von Mitternacht bis 6 Uhr von 39 auf 20 C und der Raum von 21,0 auf 18,5 C
        o = plane(E, jetzt)
        if pruefe(E, o) and not pruefe(E, frei): E.pop('holz_halten'); E.pop('holz_lauf', None); vor = None
        else: frei = o
    p, seit = holz_halten(E, frei, jetzt)
    if p is None: return frei, None
    E['holz_halten'] = (p, bool(E['vorplan']['holz'].get('ww'))); o = plane(E, jetzt)
    kalt = lambda x: (DT_H * sum(max(0.0, f_ / P['holz_kwh_je_k'] - 1.0) for f_ in (x.get('_fehlt') or ())[:p]), sum(x['R']['defizit'][:p + 4]))
    if any(a_ > b_ + 0.1 for a_, b_ in zip(kalt(o), kalt(frei))) or pruefe(E, o) and not pruefe(E, frei):
        if vor is None: E.pop('holz_halten')
        else: E['holz_halten'] = vor
        return frei, None
    return o, seit

def plane(E, jetzt=None, wunsch=None, wp_fix=None):
    """HOLZ_LADUNG_V1 (18.10.2026): Holz ist ein Ereignis -- eine ganze Ladung (holz_ladung_h x holz_ladung_kwh_h, bis zur Decke),
    nur wenn der Puffer nach der Ueberbrueckung (TRAEG_H, nur bei Wohnhaus >= holz_raum_min_c) noch holz_luecke_h unter der
    Holz-Grenze bliebe. Je Luecke ein Durchgang mehr, hoechstens holz_ladung_max. HOLZ_LADUNG = False -> _plane_kern wie V67.
    NETZ_WP_V1 (21.10.2026): mit aktivem 'Holz aus bis' vor der Frist keine Ladung -- jede Luecke, die vor der Frist erkannt wird, schliesst
    ein Pflicht-Block aus dem Netz (netz_block), je Luecke ein Durchgang, hoechstens NETZ_WP_MAX_BLOECKE Versuche; besteht dieselbe Strecke
    weiter, schliesst der naechste Block an (die WP laeuft weiter). Findet sich keiner mehr, ist die Strecke versorgt (netz_ab: sie loest vor
    der Frist nichts mehr aus, ab der Frist kommt die Ladung) und wp_netz.reicht ist False. Eine faellige Strecke (lief schon vor dem Plan
    zu lang) meldet der Kern immer: sie gilt mit einem reichenden Block als versorgt, am Ende prueft der Kern, ob der Puffer zurueckkommt.
    Im Anzeige-Plan (wp_fix) gelten Pflicht-Viertel und netz_ab des Steuerplans."""
    if not HOLZ_LADUNG:
        return _plane_kern(E, jetzt, wunsch, wp_fix)
    jetzt = jetzt or now_tz()
    aktiv, bis, n_grund = holz_aus_lage(E, jetzt) if NETZ_WP else (False, None, '')
    ul = urlaub_lage(E, jetzt); uk = None; ula = None   # URLAUB_V1: 'Urlaub bis' oeffnet denselben Netz-Weg bis zur Ankunft
    _pp = paar(E, 'plan'); _gbs = _pp['im_kern'] and wp_heizt_selbst(E); _wpn = _pp['im_kern'] and (_gbs or ziel_netz_fuer_wp() != 'grundbedarf'); _pmn = _pp['min_lauf_viertel']   # PAAR_KERN_V1 (V117, U5c-2): der Netz-Weg gehoert zum Paar plan -- ohne Waermepumpe im Kern kein Netz-Block (kein Holz bis zur Frist bleibt)
    _nwt = 'ohne Waermepumpe kein Netz' if not _pp['im_kern'] else 'Grundbedarf: die Waermepumpe regelt selbst, kein Netz-Block'   # NETZ_BLOCK_ZIEL_V1 (V128, E1): mit grundbedarf kein Netz-Block (ohne Puffer ist die Waermepumpe nie im Kern: ohnehin keiner)
    _wph = E.get('wp_angehalten') is not None and wp_fix is None; _wpr = []   # WP_ANHALTEN_V1 (V134, Nachpruefung e3412c): angehalten sucht plane() keinen Netz-Block
    if _wph:   # (die WP startet nie); laeuft sie im Mindestlauf, gelten im Rest genau die Pflicht-Viertel des Plans ohne Sperre (der Lauf endet wie ohne Sperre, nie kuerzer)
        _wan = bool(E['sg4'] and E['verdichter']); _wl = max(0, min(999, int((jetzt - E['sg4_seit']).total_seconds() // 900))) if _wan and E.get('sg4_seit') is not None else 0
        if aktiv and _wan and _wl < _pmn:
            _wpr = [k for k in (plane({k_: v_ for k_, v_ in E.items() if k_ != 'wp_angehalten'}, jetzt, wunsch, wp_fix).get('pflicht') or ()) if k < _pmn - _wl]
        _wpn = False; _nwt = '%s: kein Netz-Block' % E['wp_angehalten']['text'].split(' (')[0]
    hab = aktiv; hbis = bis; ibh = 0; _uh = 0   # URLAUB_V1: _uh zaehlt Luecken ohne Holz vor dem Absenken; 'Holz aus bis' selbst aktiv? (seine Frist, ibh = ihr erstes Viertel danach)
    _nz = lambda k: True   # URLAUB_V1: darf eine Luecke ab Viertel k Netz bekommen? Mit Urlaub: vor der Holz-aus-Frist oder ab dem Absenken
    ukh = None; _uh_an = ul is not None and ul['aktiv'] and not _gbs and (ul.get('heizung') not in (None, 'app') or (ul.get('heizung') == 'app' and ul['absenk_ab'] >= raster(floor_q(jetzt))[N - 1]))   # URLAUB_ALLE_V1: niemand senkt ab. Dann rechnet der Plan wie ohne Urlaub, nur ohne Feuer und Duschen in der Abwesenheit. Vorher ging er den Weg des Vorheizens:
    # der endet nach zehn Laeufen, und ein Haus mit kleinem Puffer stand zwei Tage kalt (Zufallshaus 156)
    if (_gbs or _uh_an) and ul['aktiv']:   # SELBST_HEIZT_V1: ihr Regler kennt keinen Urlaub, er heizt durch; niemand senkt ab oder heizt vor (vorher standen Laeufe zum Vorheizen im Plan, die niemand beginnt). Es duscht
        _qu = raster(floor_q(jetzt)); _iu = next((k for k in range(N) if _qu[k] + dt.timedelta(minutes=15) > ul['bis']), N)   # aber niemand, niemand macht Feuer (_hstart), und der Haushalt braucht weniger (URLAUB_HAUS_V1)
        _au = 0 if ul.get('ab') is None else next((k for k in range(N) if _qu[k] >= ul['ab']), N); ukh = {'aq': _au, 'vq': _au, 'iq': _iu, 'hq': _au, 'not_c': ul['notgrenze_c'], 'bis': ul['bis'], 'ab': ul.get('ab')}
        ukh['dq'] = _au; ukh['fq'] = 0 if ul['absenk_ab'] <= jetzt else min(_au, next((k for k in range(N) if _qu[k] >= ul['absenk_ab']), N))   # URLAUB_ALLE_V1: ab hier zuendet niemand mehr eine Ladung an, sie brennt sonst in der Abwesenheit
        ula = ul; ukh['wq'] = next((k for k in range(N) if _qu[k] + dt.timedelta(minutes=15) > (ul.get('ww_ab') or ul['vorheiz_ab'])), N)
        if ul.get('heizung') == 'app':   # URLAUB_ALLE_V1: die App senkt die Heizkurve, dann braucht auch ihr eigener Regler weniger
            ukh['vq'] = min(_iu, next((k for k in range(N) if _qu[k] + dt.timedelta(minutes=15) > ul['vorheiz_ab']), N))
            ukh['aq'] = 0 if ul['absenk_ab'] <= jetzt else min(ukh['vq'], next((k for k in range(N) if _qu[k] >= ul['absenk_ab']), N))
        if _uh_an:
            ukh['senkt'] = False
            if ziel_netz_fuer_wp() != 'nach_preis' and ukh['fq'] < N:   # niemand macht Feuer: bis zur Ankunft hilft nur das Netz (wie 'Holz aus bis'), vor der Abreise weiter das Holz
                if hab: ibh = next((k for k in range(N) if _qu[k] + dt.timedelta(minutes=15) > hbis), N)
                aktiv, bis, n_grund = True, max(bis, ul['bis']) if hab else ul['bis'], 'Urlaub: niemand macht Feuer'
        ul = dict(ul, aktiv=False, grund='die W\u00e4rmepumpe heizt nach eigener Regelung weiter')
    if ul is not None and ul['aktiv']:
        if aktiv: bis = max(bis, ul['bis'])
        else: aktiv, bis, n_grund = True, ul['bis'], ('Urlaub: ' + ul['grund'])[:80]
        _qu = raster(floor_q(jetzt))
        uk = {'vq': next((k for k in range(N) if _qu[k] + dt.timedelta(minutes=15) > ul['vorheiz_ab']), N),
              'iq': next((k for k in range(N) if _qu[k] + dt.timedelta(minutes=15) > ul['bis']), N), 'not_c': ul['notgrenze_c'],
              'bis': ul['bis'], 'ab': ul.get('ab')}   # RESERVE_WEIT_V1: Beginn und Ankunft fuer die Verlaengerung hinter dem Plan-Ende
        uk['aq'] = 0 if ul['absenk_ab'] <= jetzt else min(uk['vq'], next((k for k in range(N) if _qu[k] >= ul['absenk_ab']), N))   # 'Urlaub ab' - Auslauf: das erste Viertel, das ganz danach liegt (sofort: 0)
        uk['wq'] = next((k for k in range(N) if _qu[k] + dt.timedelta(minutes=15) > (ul.get('ww_ab') or ul['vorheiz_ab'])), N)   # URLAUB_ALLE_V1: ab hier wird das Warmwasser bereitet, auch wo das Haus durchheizt
        uk['senkt'] = ul.get('heizung') in (None, 'app')
        uk['hq'] = 0 if ul.get('ab') is None else next((k for k in range(N) if _qu[k] >= ul['ab']), N)   # URLAUB_HAUS_V1: der echte Beginn (nicht - Auslauf)
        uk['dq'] = uk['aq'] if ul.get('heizung') is None else uk['hq']
        if hab: ibh = next((k for k in range(N) if _qu[k] + dt.timedelta(minutes=15) > hbis), N)
        _nz = lambda k, _a=uk['aq'], _h=ibh: k < _h or k >= _a
        _upr = URLAUB_PREIS and _wpn and unten_netto(E) and ziel_netz_fuer_wp() == 'nach_preis'   # URLAUB_PREIS_V1 (V166): wo die Waermepumpe Netz nach Preis nehmen darf, gilt das auch vor der Abreise und nach der Ankunft. Vorher
        # endete ihr Netz mit dem Urlaub: fehlte dem Haus danach Waerme, brach die Suche ab, der Boiler war zur Ankunft kalt; und vor der Abreise bekam sie von der Eingabe an keins
        if _upr: _nz = lambda k: True
        if ibh < uk['aq'] and not _upr: uk['gap'] = (ibh, uk['aq'])   # zwischen Holz-aus-Frist und Absenken: Betreiber ist da -- Holz, kein Netz
    if uk is None: _upr = False
    _npr = None   # NACH_PREIS_V1 (V145): mit Ziel nach_preis ist der Netz-Weg im ganzen Horizont offen; ab _npr (vorher gilt 'Holz aus bis') waehlt der Preis
    if _wpn and E.get('wp_angehalten') is None and (ul is None or not ul['aktiv'] or _upr) and (_gbs or ziel_netz_fuer_wp() == 'nach_preis'):   # Netz-Block oder Holz-Ladung je Luecke (angehalten auch im Anzeige-Plan wie nie -- Zweitpruefer 20d B4)
        _qn = raster(floor_q(jetzt)); _hz = _qn[N - 1] + dt.timedelta(minutes=15)
        _npr = next((k for k in range(N) if _qn[k] + dt.timedelta(minutes=15) > bis), N) if aktiv else 0
        aktiv, bis = True, max(bis, _hz) if aktiv else _hz
        n_grund = (n_grund + '; danach nach Preis' if _npr else 'nach Preis')[:80] if not _gbs else (n_grund + '; danach eigene Regelung' if _npr else 'eigene Regelung')[:80]
    lad = list(E.get('_holz_fix') or ()) if (aktiv and wp_fix is not None) else []; lad_ww = False; grund = 'keine Luecke nach der Ueberbrueckung'   # HOLZ_SOFORT_V1 (V157): der Anzeige-Plan brennt dasselbe Holz
    if E.get('holz_halten') is not None and not lad and holz_max(E) > 0 and (wp_fix is None or not aktiv): lad = [E['holz_halten'][0]]; lad_ww = E['holz_halten'][1]; grund = ''   # HOLZ_HALTEN_V1
    _wkp = E.get('_waermeplan') if not aktiv and uk is None and ukh is None and not _wph else None   # WAERMEPLANER_V1 (vt_17): Waermepumpe und Feuer stehen fest, gerechnet wird nur ihr Verlauf
    if _wkp:
        lad = list(_wkp['feuer']); lad_ww = False; grund = '' if lad else 'das Haus braucht keins'
        if wp_fix is None: wp_fix = _wkp['wp']
    pfx = sorted(set(E.get('_pflicht_fix') or ())) if (aktiv and wp_fix is not None) else []
    if _wph: pfx = _wpr   # WP_ANHALTEN_V1 (V134): nur der Rest des laufenden Mindestlaufs
    blk = []; fen = []; nb = nbp = 0; nw = ''; ib = None   # NETZ_WP_V1: Bloecke (start, laenge); je Strecke ein Fenster [Beginn, d, erster Block]; nb zaehlt die Versuche
    if E.get('holz_lauf') and lad and aktiv and _wpn and wp_fix is None:   # HOLZ_HAUS_WARM_V1
        for k in E['holz_lauf']:
            if k >= lad[0]: break
            if blk and sum(blk[-1]) == k: blk[-1] = (blk[-1][0], blk[-1][1] + 1)
            else: blk.append((k, 1))
    nab = E.get('_netz_ab_fix', -1) if (aktiv and wp_fix is not None) else -1   # bis hier begonnene Strecken sind versorgt (im Anzeige-Plan wie im Steuerplan)
    nabw = E.get('_netz_abw_fix', nab) if (aktiv and wp_fix is not None) else nab   # GETRENNT_VERSORGT_V1: dasselbe fuers Duschwasser; am Referenzstandort immer gleich nab
    _gtr = GETRENNT_VERSORGT and unten_netto(E); ladw = set(lad) if _gtr and lad_ww else set()   # GETRENNT_VERSORGT_V1: Ladungen, die nur das Duschwasser braucht (auch die angesagte)
    if aktiv:   # das erste Viertel, das nicht ganz vor der Frist liegt (dasselbe Raster wie der Kern)
        _qa = raster(floor_q(jetzt)); ib = next((k for k in range(N) if _qa[k] + dt.timedelta(minutes=15) > bis), N)
    faell = []   # faellige Strecken mit reichendem Block: (Beginn, bis wann der Puffer zurueck sein soll) -- am Ende gegen den Kern geprueft
    warte = []   # HOLZ_SOFORT_V1 (V157): (Beginn des Laufs, Start der Ladung) -- bis das Holz brennt, soll die Waermepumpe durchlaufen
    npr_holz = 0   # NACH_PREIS_V1: Luecken, die Holz statt Netz schliesst, weil es billiger ist
    npr_ww = P['waerme_wert_eur_kwh'] + (P['holz_gang_eur'] / 100.0 if PREIS_GETRENNT else 0.0)   # NACH_PREIS_V1 (20d B6): Holz je kWh mit dem Gang wie die Bewertung
    def _ww_netz(d_, ib_, w_, ab_):   # WW_AUS_PUFFER_V1 (V156): der Netz-Block fuers Duschwasser -> wie netz_block. Er liegt vor dem Beginn der kalten Strecke (d_), billigste Stelle; ist es schon kalt oder
        # besteht dieselbe Strecke nach einem Block weiter, sofort; laeuft sie schon, entscheidet der Preis samt Startkosten (netz_block, NETZ_WEITER_V1). None, wo die Waermepumpe es nicht heizt.
        # Findet sich vor der Strecke keiner (kein Platz), der frueheste danach; solange das Auto aus dem Netz laedt, startet sie am Referenzstandort nicht (AUTO_NEBEN_WP_V1).
        if not (out['_ww_luecke']['netz'] and 0 <= d_ < ib_): return None
        if WW_FRUEH and w_ is None: d_ = min(d_, out['_ww_luecke']['ab'])   # WW_FRUEH_V1: ob das Duschwasser zu kalt wird, entscheidet der Spielraum (WW_RAND_K); die Waermepumpe beginnt aber, wo die Grenze faellt. Sonst kommt ihr Wasser oben zu spaet an, und der Plan rief im Juni Holz
        o_ = dict(out, kmin_q=out['_kmin_ww']); so_ = w_ is not None
        frei = lambda k: next((x for x in range(k, N) if (out['R']['auto_netz'][x] <= 1e-9 or unten_netto(E)) and x not in pfl), N)
        def _suche(o_):
            b_ = netz_block(o_, E, d_, ib_, pfl, True, so_, frei(ab_) if so_ else ab_, mq_q=N)
            return b_ if b_ is not None or so_ else netz_block(o_, E, d_, ib_, pfl, True, True, frei(max(ab_, d_)), mq_q=N)
        b_ = _suche(o_)
        if unten_netto(E) and out.get('_ww_aus_pu') and (b_ is None or b_[0] > d_):   # WW_KLEIN_V1 (V163): der Boiler zieht aus dem Puffer und wird zu kalt, bevor Platz fuer einen ganzen Mindestlauf ist (800 l, 45 C oben: 4 kWh Platz, ein Lauf braucht 4,5; der Boiler lag vier
            # Stunden unter 40 C). Dann startet sie auch in den kleineren Platz; ihr Regler haelt an, wenn der Puffer warm ist, wie ohne diese Steuerung
            k_ = _suche(dict(o_, _rm1=out['_rm1'] * WW_KLEIN))
            if k_ is not None and (b_ is None or k_[0] < b_[0]) and (k_[0] <= d_ or min(out['R']['ww_c'][k_[0]:N if b_ is None else b_[0] + 1]) < out['ww']['min_c'] - 1e-9): b_ = k_; klein.add(k_[0])   # nur, wenn er bis zum ganzen Lauf wirklich zu kalt ist (war er es am Planbeginn, bleibt d_ = 0)
        return b_
    _pz = 0; _pend = ''; _pmax_d = _PLANE_MAX_DURCHGAENGE * (4 if unten_netto(E) else 1)   # PLANE_ENDET_V1 (V135): Durchgaenge der Schleife; _pend = der Hinweis, wenn der Guertel greift
    uw = uk or (ukh if _uh_an else None); _uvh = range(ibh, ukh['fq']) if _uh_an and _npr is None else ()   # URLAUB_ALLE_V1: _uvh = hier ist noch jemand da und macht Feuer
    if len(_uvh): ukh['kein_netz_ab'] = ibh   # auch der Rest eines Mindestlaufs nimmt dort keins
    _nww = False
    def _noch_boiler():   # WW_ANKUNFT_V1 (V166): fuer das Haus findet sich nichts mehr -- dann noch der Boiler zur Ankunft, sonst blieb auch er kalt. True: weiter, nur noch fuer ihn
        nonlocal _nww
        if uw is None and not ww_schwelle(E) or _nww or not unten_netto(E) or out.get('_ww_kalt_i') is None: return False
        _nww = True; return True
    wab = -1; _wv = _wf_n = 0; _wbl = None; klein = set()   # WW_DIREKT_V1: bis hier ist der Boiler versorgt; Versuche, davon vergeblich; der zuletzt gesetzte Lauf
    if _gbs and aktiv and wp_fix is None and E['sg4'] and E['verdichter']:   # SELBST_HEIZT_V1: sie laeuft schon -- ihr Regler hoert erst auf, wenn sie fertig ist, auch wo das Haus so bald nichts braucht (vorher stand im Plan 'steht')
        _o = _plane_kern(E, jetzt, wunsch, wp_fix, list(lad), list(range(N)), aktiv, nab, ib, ukh, wab, klein)
        _L = next((k for k in range(N) if not _o['R']['wp_an'][k]), N)
        if _L: blk.append((0, _L))
    while True:
        _pz += 1
        if _pz > _pmax_d:   # PLANE_ENDET_V1: nie haengen -- der letzte Kern-Plan gilt, sichtbar im Status (main) und in wp_netz
            _pend = 'Plan: Netz-/Holz-Suche nach %d Durchgaengen beendet' % _pmax_d; nw = nw or _pend; break
        pfl = sorted(set(pfx) | set(k for j_, L_ in blk for k in range(j_, j_ + L_)))
        _kibw = uk['iq'] if _upr and nabw < uk['iq'] else ib; _kib = uk['iq'] if _upr and nab < uk['iq'] else ib   # URLAUB_PREIS_V1: eine Strecke, die in der Abwesenheit begann, zaehlt ab der Ankunft neu (dann darf auch das Holz helfen), bis sie dort versorgt ist
        out = _plane_kern(E, jetzt, wunsch, wp_fix, list(lad), pfl if aktiv else None, aktiv, nab, _kib, uk or ukh, wab, klein, nabw, _kibw, ladw)
        if _wkp: break   # WAERMEPLANER_V1
        if aktiv and ib is None:   # NETZ_WP_V1: das erste Viertel, das nicht ganz vor der Frist liegt
            ib = next((k for k in range(N) if out['q'][k] + dt.timedelta(minutes=15) > bis), N)
        while warte:   # HOLZ_SOFORT_V1: endet der Lauf vor dem Holz und ist es dann noch zu kalt, im Anschluss weiter
            _r = next((k for k in range(*warte[-1]) if k not in pfl and out['_fehlt'][k] > 1e-9), None)   # HOLZ_KLEIN_HAUS_V1: der Lauf kann lange vor der kalten Strecke liegen, dazwischen reicht der Puffer (vorher endete die Suche dort, und sie stand, bis das Holz brannte)
            if _r is None or nb >= NETZ_WP_MAX_BLOECKE * 6: warte.pop(); continue
            blk.append((_r, warte[-1][1] - _r)); nb += 1; break
        if warte: continue
        li = out.get('_luecke_i')
        if li is None or _nww:   # WW_DIREKT_V1: erst das Haus, dann der Boiler. Ist er irgendwann zu kalt, laedt ihn vorher ein Lauf; er nimmt keiner Luecke des Hauses den Platz und ruft kein Holz
            if wp_fix is not None or not _wpn or _wph: break
            if _wbl is not None and not out['R']['wp_an'][_wbl[0]]: blk.remove(_wbl); _wf_n += 1   # sie konnte dort nicht starten
            _wi = out.get('_ww_kalt_i'); _wbl = None
            if _wi is None or _wf_n > 4 or _wv >= WW_DIREKT_MAX: break
            _wv += 1; _pz -= 1; _wbl = ww_block(out, E, _wi, ib, pfl, max(wab, min(uw['wq'], uw['iq'] - ww_ankunft_q(out, E, uw['iq'])) - 1) if uw is not None and unten_netto(E) and uw['aq'] < uw['iq'] <= _wi else wab, (lambda k: k < ib and _nz(k) and k not in _uvh), uw['iq'] if uw is not None and _wi == uw['iq'] else None)
            if _wbl is None: wab = max(_wi, ukh['fq'] - 1) if _wi in _uvh else max(_wi, uk['aq'] - 1) if uk is not None and unten_netto(E) and not _nz(_wi) else _wi   # WW_ANKUNFT_V1: wo Netz gesperrt ist, nicht Viertel fuer Viertel weiter, sonst sind die Versuche vor der Ankunft verbraucht
            else: blk.append(_wbl); wab = _wbl[0]
            if _wbl is None and ww_schwelle(E) and out.get('_ruhe'): wab = next((k - 1 for k in range(max(0, _wi), N) if not out['_ruhe'][k]), N - 1) if out['_ruhe'][_wi] and wab == _wi else wab   # WW_SCHWELLE_V1: in der Ruhezeit nicht Viertel fuer Viertel weiter, sonst sind die Versuche davor verbraucht
            continue
        _ud = out.get('_luecke_d'); _ud = li if _ud is None else _ud; _uaus = _upr and _npr is not None and (_ud >= uk['iq'] or _ud < uk['aq'])   # URLAUB_PREIS_V1: eine Luecke ausserhalb der Abwesenheit geht den Weg ohne Urlaub (Netz oder Holz nach Preis)
        if _uaus: _npr = max(uk['iq'], ibh) if _ud >= uk['iq'] else ibh   # 'Holz aus bis' kann hinter der Ankunft liegen
        _uv = _uaus and _ud < uk['aq']; _ibw = uk['aq'] if _uv else ibh if len(_uvh) and _ud < ibh else ib   # vor der Abreise: Laeufe und Holz nur bis zum Absenken; darin gilt die Notgrenze (Weg darunter)
        _lau = _gbs and aktiv and wp_fix is None and bool(out.get('_ww_luecke')) and out['_ww_luecke']['netz'] and not out['_ww_luecke'].get('tief')   # SELBST_HEIZT_V1: laeuft sie von selbst, wird der Boiler eine Weile lau, bis der Puffer heiss genug ist (Test 23.12.2026: 40,8 C, auch ohne diese Steuerung) -- dafuer macht niemand Feuer
        def _hstart(vor=False):   # Holz fuer eine Luecke ausserhalb der Abwesenheit -> Viertel oder None
            if _lau: return None
            if vor:   # URLAUB_ALLE_V1: vor der Abreise
                j_ = holz_ladung_start(out['q'], li, lad, stell(E, 'holz_nachlegen_ab_h'), stell(E, 'holz_nachlegen_bis_h'), ibh)
                return j_ if j_ is not None and j_ < ukh['fq'] else None
            _lh = min(li, out['_ww_luecke']['ab_holz']) if HOLZ_FRUEH and unten_netto(E) and out.get('_ww_luecke') and out['_ww_luecke'].get('ab_holz') is not None else li   # HOLZ_FRUEH_V1
            j_ = holz_ladung_start(out['q'], _lh, lad, stell(E, 'holz_nachlegen_ab_h'), stell(E, 'holz_nachlegen_bis_h'), (_npr if _npr is not None else ib) if aktiv else 0)
            if j_ is not None and ukh is not None and ukh['fq'] <= j_ < ukh['iq']: j_ = holz_ladung_start(out['q'], li, lad, stell(E, 'holz_nachlegen_ab_h'), stell(E, 'holz_nachlegen_bis_h'), ukh['iq'])   # SELBST_HEIZT_V1: erst nach der Ankunft
            if j_ is not None and not out.get('_ww_luecke') and any(li <= k < j_ for k in ladw) and min(out['_fehlt'][li:j_]) <= 1e-9: return None   # GETRENNT_VERSORGT_V1: vorher brennt schon das Feuer fuers Duschwasser, und die Strecke des Hauses endet, bevor ein zweites hilft
            return None if j_ is not None and _uv and j_ >= uk['aq'] else j_
        _uab = min(uk['wq'], max(0, uk['iq'] - WW_ANKUNFT_Q)) if _uaus and _ud >= uk['iq'] else 0   # was nach der Ankunft fehlt, wird nicht Tage vorher ins leere Haus geheizt, sondern fruehestens ab dem Vorheizen
        if len(_uvh) and _ud >= ibh: _uab = ukh['fq']   # URLAUB_ALLE_V1: vor der Abreise kein Netz
        if uk is not None and not _uaus:   # URLAUB_V1 (Zweitpruefung 22.10. F1/N1): Netz oder Holz, an einem Viertel entschieden; ohne Urlaub der Weg darunter wie V74
            iu = uk['iq'] if _upr else ib   # in der Abwesenheit wie bisher: Netz bis zur Ankunft, Holz ab dann
            tx = out['q'][li].strftime('%d.%m. %H:%M'); _dk = out.get('_luecke_d'); _dk = li if _dk is None else _dk   # _dk: das Viertel, in dem die Luecke faellig wird
            _rl = (out.get('_bruecke') or {}).get('ausloeser') == 'Raum' and out.get('_rv_unter') is not None
            d = _dk
            if _rl:   # Raumgrenze: vor dem Unterschreiten (wie NETZ_WP_V1)
                ri = next((k for k in range(N) if out['q'][k] == out['_rv_unter']), d + 1)
                d = min(d, max(0, ri - 1)) if ri > li else min(d, li)
            _hq = (not _nz(d)) or (not _nz(_dk))   # faellig in [Holz-aus-Frist, Absenken): Betreiber ist da -- Holz, kein Netz
            def _netz_versuch(d_):   # ein Pflicht-Block aus dem Netz fuer diese Luecke -> True, wenn gesetzt (Buchhaltung wie NETZ_WP_V1)
                nonlocal nb, nab, nabw
                if not _wpn:   # PAAR_KERN_V1 (U5c-2): ohne Waermepumpe kein Block und kein Versuch
                    return False
                _ibn = ibh if (hab and d_ < ibh < uk['aq']) else iu   # eine Holz-aus-Luecke vor [ibh, aq) schliesst vor ibh
                w = next((f for f in fen if li <= f[1]), None)
                _ab = max(0 if (hab and d_ < ibh) else uk['aq'], w[2] if w is not None else 0, uk['vq'] if d_ >= uk['vq'] else 0)
                if out.get('_ww_luecke'): b_ = _ww_netz(d_, _ibn, w, _ab)
                else: b_ = netz_block(out, E, d_, _ibn, pfl, _rl, w is not None, _ab, **({'mq_q': N} if d_ < uk['vq'] else {})) if 0 <= d_ < _ibn else None   # Notblock ohne Hoechstdauer
                nb += 1
                if b_ is None:
                    return False
                blk.append(b_[:2])
                if w is None: fen.append([li, d_, b_[0], bool(out.get('_ww_luecke'))])
                else: w[1] = max(w[1], d_)
                if b_[2] and d_ < _pmn and not out.get('_ww_luecke'):   # zu kaltes Duschwasser meldet der Kern nur weiter, wenn der Block nicht reichte
                    nab = max(nab, d_, li); nabw = max(nabw, nab); faell.append((li, min(N - 1, max(d_, int(round(stell(E, 'holz_bruecke_max_h') / DT_H))))))
                return True
            _nurh = bool(out.get('_ww_luecke')) and out['_ww_luecke']['holz'] and not out['_ww_luecke']['netz']   # HOLZ_BOILER_V1: diesem Boiler hilft nur das Holz, kein Block aus dem Netz
            if wp_fix is None and d < iu and _nz(d) and not (_nurh and unten_netto(E)):   # im Netz-Fenster faellig: vor der Holz-aus-Frist oder ab dem Absenken
                if nb - nbp >= NETZ_WP_MAX_BLOECKE * (6 if unten_netto(E) else 1):   # ein kleiner Puffer braucht auch im Vorheizen alle paar Stunden einen Lauf
                    nw = nw or 'Luecke ab %s, schon %d Versuche' % (tx, nb)
                    if _noch_boiler(): continue
                    break
                if _netz_versuch(d): continue
                if not _hq and ((_wpn and not unten_netto(E)) or max(nab, d, li) > nab):   # PLANE_ENDET_V1 (V135): ohne Netz-Weg (angehalten, grundbedarf) nur mit Fortschritt von netz_ab -- sonst
                    # (V134: dieselbe Luecke, derselbe Kern-Plan, endlos; an fremden Haeusern immer, sonst kam das Holz nach der Ankunft nicht mehr dran) weiter wie ohne Netz: Holz ab der Frist bzw. die Luecke bleibt (grund), dann Schluss
                    nab = max(nab, d, li); nabw = max(nabw, nab); nw = nw or ('Luecke ab %s: %s' % (tx, _nwt) if not _wpn else 'Luecke ab %s: die WP schafft es nicht allein' % tx if any(li <= f[1] for f in fen) else 'Luecke ab %s, kein Block vor der Frist' % tx); continue   # PAAR_KERN_V1 (U5c-2)
            if out.get('_ww_luecke') and not out['_ww_luecke']['holz']:   # WW_AUS_PUFFER_V1 (V156): das Holz heizt dieses Warmwasser nicht
                nw = nw or 'Luecke ab %s: Warmwasser nicht aus eigenem Strom' % tx; _uh += 1
                if _uh > 3:
                    if _noch_boiler(): continue
                    break
                nab = max(nab, li, d, _dk); nabw = max(nabw, nab); continue
            j = None   # Holz: in [Holz-aus-Frist, Absenken) mit Start vor dem Absenken, sonst ab der Ankunft
            if len(lad) < holz_max(E):
                j = holz_ladung_start(out['q'], li, lad, stell(E, 'holz_nachlegen_ab_h'), stell(E, 'holz_nachlegen_bis_h'), ibh if _hq else max(iu, ibh))
                if j is not None and (j in lad or (_hq and j >= uk['aq'])): j = None
            if j is not None:
                lad.append(j); lad_ww |= bool(out.get('_ww_luecke')); grund = ''; continue
            if wp_fix is None and _hq and uk['aq'] <= _dk < iu and nb - nbp < NETZ_WP_MAX_BLOECKE * (6 if unten_netto(E) else 1) and _netz_versuch(_dk):   # kein Holz vor dem Absenken, gefaehrlich erst darin: Notblock
                continue
            grund = ('Luecke ab %s, %s' % (tx, 'kein Nachlege-Fenster vor dem Absenken' if _hq else ('schon %d Ladungen im Horizont' % len(lad) if len(lad) >= holz_max(E) else 'kein Nachlege-Fenster im Horizont')))[:80]
            _uh += 1
            if not _hq or _uh > 3:
                if _noch_boiler(): continue
                break
            nab = max(nab, li, d, _dk); nabw = max(nabw, nab); continue   # eine neue Strecke im Absenken bekommt trotzdem ihren Notblock; dieselbe durchgehende erst ab absenk_ab (dann aq = 0)
        def _mehr(d_): return max(d_, li) > (nabw if out.get('_ww_luecke') else nab)   # GETRENNT_VERSORGT_V1: kommt die Suche an dieser Strecke noch voran?
        def _weiter(d_):   # die Strecke ist versorgt, oder mehr geht nicht: der Kern meldet sie nicht wieder
            nonlocal nab, nabw
            _w = bool(out.get('_ww_luecke')); _b = not _gtr or uk is not None   # mit Urlaub im Plan bleibt es bei einer Marke
            if _b or not _w: nab = max(nab, d_, li)
            if _b or _w: nabw = max(nabw, d_, li)
        if aktiv and wp_fix is None:   # NETZ_WP_V1: eine Luecke vor der Frist schliesst ein Block aus dem Netz
            d = out.get('_luecke_d'); d = li if d is None else d
            if (out.get('_bruecke') or {}).get('ausloeser') == 'Raum' and out.get('_rv_unter') is not None:   # Raumgrenze: vor dem Unterschreiten
                ri = next((k for k in range(N) if out['q'][k] == out['_rv_unter']), d + 1)
                d = min(d, max(0, ri - 1)) if ri > li else min(d, li)   # war der Raum schon vor dieser Strecke unter der Grenze: sie darf nicht beginnen
            if d in _uvh:   # URLAUB_ALLE_V1
                _jh = _hstart(True) if len(lad) < holz_max(E) and (not out.get('_ww_luecke') or out['_ww_luecke']['holz']) else None
                if _jh is not None and _jh not in lad: lad.append(_jh); lad_ww |= bool(out.get('_ww_luecke')); grund = ''; continue
                d = ukh['fq']
            if d < ib and ((_wpn and not unten_netto(E)) or _mehr(d)):   # PLANE_ENDET_V1 (V135; an fremden Haeusern seit V157 immer nur mit Fortschritt, sonst suchte der Plan bis zur Grenze dieselbe Strecke und rief das Holz nach der Frist nicht): ohne Netz-Weg ('Holz aus bis' + angehalten bzw. grundbedarf) nur mit Fortschritt
                # von netz_ab -- sonst (V134: dieselbe Luecke, derselbe Kern-Plan, endlos) weiter unten wie nach der Frist: Holz bzw. die Luecke bleibt (grund)
                tx = out['q'][li].strftime('%d.%m. %H:%M')
                w = next((f for f in fen if li <= f[1] and (not _gbs or f[3] == bool(out.get('_ww_luecke')))), None)   # (SELBST_HEIZT_V1: ein Lauf fuers Haus ist keine Antwort auf den kalten Boiler) dieselbe Strecke wie eine schon versorgte (Beginn vor deren d): der Block reichte nicht
                if not _wpn:   # PAAR_KERN_V1 (U5c-2): ohne Waermepumpe im Kern kein Pflicht-Block -- die Strecke loest erst ab der Frist wieder aus (dann Holz)
                    _weiter(d); nw = nw or 'Luecke ab %s: %s' % (tx, _nwt); continue
                _wwl = out.get('_ww_luecke')   # WW_AUS_PUFFER_V1
                _wfeu = min([k for k in ladw if k >= li] or [N]) if not _wwl else N   # GETRENNT_VERSORGT_V1: bis zum Feuer fuers Duschwasser tut sie, was sie kann. Fehlt bis dahin hoechstens 1 Kh (gezaehlt ab 1 K wie in plan_mit_ansage), ist es keine Meldung
                if _gtr and _wwl and nab >= max(d, li):   # GETRENNT_VERSORGT_V1: hier laeuft sie schon, weil das Haus zu kalt war. Sie laeuft weiter, bis auch das Wasser warm ist ...
                    _be = _wwl.get('bis', N); _ka = next((k for k in range(d, _be) if not out['R']['wp_an'][k]), None)
                    b_ = _ww_netz(d, _ibw, [li, d, _ka], max(_ka, _uab)) if _ka is not None and nb < NETZ_WP_MAX_BLOECKE * 6 else None
                    if b_ is not None and b_[0] <= _ka: blk.append(b_[:2]); nb += 1; continue
                    _jh = _hstart() if _npr is not None and _wwl['holz'] and len(lad) < holz_max(E) else None   # ... und dauert das viel laenger, als bis ein Feuer brennt, hilft das Holz
                    if _jh is not None and _jh not in lad and _be - max(li, _jh) >= HOLZ_HILFT_Q: lad.append(_jh); ladw.add(_jh); lad_ww = True; grund = ''
                    _weiter(d); continue
                _rg = (out.get('_bruecke') or {}).get('ausloeser') == 'Raum' and out.get('_rv_unter') is not None; b_ = None
                if out.get('_luecke_feuer') and not _wwl:   # GETRENNT_VERSORGT_V1: solange das Feuer nur den Boiler heizt, ueberbrueckt die Waermepumpe; ein zweites Feuer hilft hier nicht
                    if w is None and d in pfl and out['R']['wp_an'][d]: w = [li, d, li]   # HOLZ_KLEIN_HAUS_V1: sie laeuft hier schon, dann im Anschluss weiter (vorher fand sich kein Beginn vor der Luecke, und sie stand bis zum Ende des Feuers)
                    b_ = netz_block(out, E, d, _ibw, pfl, _rg, w is not None, max(w[2], _uab) if w is not None else _uab) if nb < NETZ_WP_MAX_BLOECKE * 6 else None; nb += 1
                    if b_ is None or P['holz_haus_kwh_h'] is None and b_[0] >= next((k for k in range(d, N) if not out['_feuer_neben'][k]), N): _weiter(d); continue   # ab da heizt das Feuer auch das Haus (ein kleiner Ofen nie allein: dann hilft auch ein Lauf danach)
                    blk.append(b_[:2])
                    if w is None: fen.append([li, d, b_[0], False])
                    else: w[1] = max(w[1], d)
                    continue
                if unten_netto(E) and not _wwl:   # LAUF_LANG_V1 (V157): ist fuer diese Strecke schon ein Lauf gesetzt? Ohne Raumfuehler ist die Frist nur eine halbe Stunde; vorher galt eine Strecke mitten im Lauf als neue Luecke ohne moeglichen Start, und eine faellige als versorgt: eine zu schwache Waermepumpe stand im Plan nach sechs Stunden fuer zwei Tage
                    _wz = next((k for k in range(li, N) if out['_fehlt'][k] <= 1e-9), N); _ls = next((k for k in range(li, _wz) if k in pfl and out['R']['wp_an'][k]), None)
                    if _ls is not None and nb < 3 * NETZ_WP_MAX_BLOECKE: b_ = netz_block(out, E, d, _ibw, pfl, _rg, False, _uab)   # zuerst: hilft ein frueherer Beginn?
                    if b_ is not None and b_[0] >= _ls: b_ = None
                    if _ls is not None and b_ is None:
                        if _wz <= next((k for k in range(_ls, N) if k not in pfl or not out['R']['wp_an'][k]), N):   # der Lauf holt es selbst auf, mehr kann sie nicht
                            _jh = _hstart() if _npr is not None and len(lad) < holz_max(E) else None
                            if _jh is not None and _jh not in lad and (li == 0 and _jh < _wz and lauf_stockt(E, out, jetzt) or _wz - max(li, _jh) >= HOLZ_HILFT_Q and max(out['_fehlt'][_jh:_wz]) > P['holz_kwh_je_k']):   # HOLZ_SOFORT_V1: ... aber es dauert Stunden, und das Holz kann frueher helfen
                                lad.append(_jh); grund = ''   # schneller, nicht billiger: zaehlt nicht in npr_holz
                                if _jh > d: _weiter(d)
                                continue
                            _weiter(d); continue
                        w = w or [li, d, _ls]   # er reicht nicht: im Anschluss weiter
                if nb >= NETZ_WP_MAX_BLOECKE * (6 if _wwl or unten_netto(E) else 1):   # ein kleiner Puffer oder Speicher braucht alle paar Stunden einen Lauf
                    _jh = _hstart() if _npr is not None and unten_netto(E) and (not _wwl or _wwl['holz']) and len(lad) < holz_max(E) else None
                    if _jh is not None and _jh not in lad:   # VERSUCHE_HOLZ_V1 (V163): sind die Versuche fuer die Waermepumpe verbraucht (winziger Puffer, viele kurze Laeufe), hilft das Holz -- vorher endete der Plan hier ohne
                        if _wwl and _gtr: ladw.add(_jh)
                        lad.append(_jh); lad_ww |= bool(_wwl); grund = ''; _weiter(d); continue
                    if (_lau or _wfeu < N) and _mehr(d): _weiter(d); continue   # ... danach kann das Haus noch etwas brauchen
                    nw = nw or 'Luecke ab %s, schon %d Versuche' % (tx, nb)
                    if _noch_boiler(): continue
                    break
                if _wwl: b_ = _ww_netz(d, _ibw, w, max(w[2], _uab) if w is not None else _uab)   # auch der Anschluss heizt nicht Tage vorher ins leere Haus
                elif b_ is None: b_ = netz_block(out, E, d, _ibw, pfl, _rg, w is not None, max(w[2], _uab) if w is not None else _uab) if d >= 0 else None
                if b_ is not None and b_[0] >= _wfeu: b_ = None   # GETRENNT_VERSORGT_V1: ab dem Feuer fuers Duschwasser heizt das Holz auch das Haus, ein Lauf danach hilft dieser Strecke nicht
                _nv = b_ is None or b_[0] - 1 not in pfl or not _gtr or not out.get('_holz_boiler'); nb += _nv; nbp += _uaus and _nv   # ... zaehlt nicht zu den Versuchen in der Abwesenheit; GETRENNT_VERSORGT_V1: laeuft sie nur weiter, ist es kein neuer Versuch (sonst endete ein langer Lauf, den der Plan in halben Stunden verlaengert, nach 30 h). Nur, wo der Boiler neben dem Puffer steht -- an sehr kleinen Puffern hilft es nicht immer
                _sof = _npr is not None and unten_netto(E) and _npr <= d < _pmn and (b_ is None or not b_[2])   # HOLZ_SOFORT_V1 (V157): es ist schon zu kalt, und ein Lauf ab jetzt reicht nicht
                if _npr is not None and (_sof or d >= (max(_npr, _pmn) if not _wwl or b_ is not None else _npr)) and len(lad) < holz_max(E) and (not _wwl or _wwl['holz']) \
                        and (b_ is None or not b_[2] or (not _gbs and w is None and b_[3] > b_[4] * npr_ww + 1e-9)):   # NACH_PREIS_V1: Holz, wenn es billiger ist als der Block (SELBST_HEIZT_V1: ihr Regler wartet nicht auf ein Feuer -- Holz nur, wo sie es nicht schafft)
                    # oder der Block die Strecke nicht traegt (Zweitpruefer 20d B1: Holz bleibt der Rueckfall wie bei nie) -- eine Ladung, wenn es ein Fenster gibt
                    j_ = _hstart()
                    _hilf = unten_netto(E) and not _wwl and b_ is not None and j_ is not None and j_ > d   # HOLZ_SOFORT_V1: das Holz kommt erst, wenn es schon zu kalt ist. Traegt der Lauf die Strecke, bleibt es beim Lauf; sonst laeuft die Waermepumpe, bis es brennt
                    if j_ is not None and j_ not in lad and not (_hilf and b_[2]):
                        if _wwl and _gtr: ladw.add(j_)
                        lad.append(j_); lad_ww |= bool(_wwl); grund = ''; npr_holz += not _sof
                        if _hilf: blk.append(b_[:2]); warte.append((b_[0], j_))
                        elif _sof:   # HOLZ_SOFORT_V1: bis das Holz brennt, laeuft die Waermepumpe mit; beide zusammen versorgen diese Strecke (vorher lief sie allein durch, der Puffer blieb kalt, und das Holz wurde nie gerufen)
                            if b_ is not None: blk.append(b_[:2]); warte.append((b_[0], j_))
                        if _sof: _weiter(d)
                        continue
                if b_ is not None:   # der Kern rechnet nach: besteht die Strecke weiter, folgt der naechste Block im Anschluss
                    blk.append(b_[:2])
                    if w is None: fen.append([li, d, b_[0], bool(_wwl)])
                    else: w[1] = max(w[1], d)
                    if b_[2] and d < _pmn and not _wwl and not unten_netto(E):   # faellig (die Strecke lief schon vor dem Plan zu lang): der Kern meldet sie weiter -- versorgt, Pruefung am Ende
                        _weiter(d); faell.append((li, min(N - 1, max(d, int(round(stell(E, 'holz_bruecke_max_h') / DT_H))))))
                    continue
                if _wwl and _wwl['holz'] and not _wwl['netz'] and _npr is not None and d < _npr and len(lad) < holz_max(E) and 'ww_c' in out['R'] and out['R']['ww_c'][min(_npr, N - 1)] < out['ww']['min_c'] - 1e-9:   # HOLZ_BOILER_V1: 'Holz aus bis' laeuft noch, danach ist der Boiler weiter kalt -- Holz gleich nach der Frist (mit nach_preis endet das Netz-Fenster nie, sonst riefe ihn niemand)
                    j_ = _hstart()
                    if j_ is not None and j_ not in lad:
                        if _gtr: ladw.add(j_)
                        lad.append(j_); lad_ww = True; grund = ''; _weiter(d); continue
                _weiter(d); nw = nw or ('' if _lau or _wfeu < N and DT_H * sum(max(0.0, f_ / P['holz_kwh_je_k'] - 1.0) for f_ in out['_fehlt'][li:_wfeu + 1]) <= 1.0 else 'Luecke ab %s: die WP schafft es nicht allein' % tx if w is not None else 'Luecke ab %s, kein Block vor der Frist' % tx)   # die Strecke loest erst ab der Frist wieder aus (dann Holz)
                continue
        if out.get('_ww_luecke') and not out['_ww_luecke']['holz']:   # WP_WW_V1 (V156): es fehlt nur Warmwasser, und das Holz heizt es nicht
            grund = 'Warmwasser ab %s nicht aus eigenem Strom' % out['q'][li].strftime('%d.%m. %H:%M')
            if _noch_boiler(): continue
            break
        if len(lad) >= holz_max(E):
            grund = 'Luecke ab %s, aber schon %d Ladungen im Horizont' % (out['q'][li].strftime('%d.%m. %H:%M'), len(lad))
            if _noch_boiler(): continue
            break
        j = _hstart()   # STELLSCHRAUBEN_V1; NETZ_WP_V1: nie vor der Frist; NACH_PREIS_V1 (20d B3): ab dem Preis-Bereich
        if j is None or j in lad:
            grund = 'Luecke ab %s, kein Nachlege-Fenster im Horizont' % out['q'][li].strftime('%d.%m. %H:%M')
            if _noch_boiler(): continue
            break
        lad.append(j); lad_ww |= bool(out.get('_ww_luecke')); grund = ''
    for _a, _b in faell:   # NETZ_WP_V1: kommt der Puffer im Kern wirklich zurueck?
        if not any(out['R']['puffer'][k] >= out['kmin_q'][k] - 1e-9 for k in range(_a, _b + 1)):
            nw = nw or 'Luecke ab %s: die WP schafft es nicht allein' % out['q'][_a].strftime('%d.%m. %H:%M')
    _hda = holz_max(E) > 0 or ziel_netz_fuer_wp() == 'nach_preis'   # heizt nach der Frist jemand? Holz, oder Netz nach Preis (nach dem Urlaub wieder offen); sonst zaehlt auch, was dahinter fehlt
    if (blk or (aktiv and not _hda)) and unten_netto(E) and '_fehlt' in out:   # LAUF_LANG_V1 / RUND_K_V1 (V157): fehlt dem Haus trotz der Laeufe laenger als erlaubt mehr als 1 K, sagt es der Plan (1 K unter dem Vorlauf ist keine fehlende Waerme)
        _sb = None; _sm = int(round(stell(E, 'holz_bruecke_max_h') / DT_H))
        for k in range(N):
            _sb = None if out['_fehlt'][k] <= 1e-9 or (_hda and k >= ib) or (uk is not None and uk['aq'] <= k < uk['vq']) else k if _sb is None else _sb   # hinter der Frist heizt das Holz, im Absenken ist es gewollt kuehl
            if _sb is not None and k - _sb >= _sm and out['_fehlt'][k] > P['holz_kwh_je_k']: nw = nw or 'Luecke ab %s: die WP schafft es nicht allein' % out['q'][_sb].strftime('%d.%m. %H:%M'); break
    ugr = ''   # URLAUB_V1: Vorheizen -- der Puffer bis zur Ankunft an die Decke; zuerst Sonne (der Plan), dann Vorheiz-Bloecke aus dem Netz
    if uk is not None and wp_fix is None:
        if uk['iq'] >= N:
            ugr = 'Ankunft > 48 h'
        elif uk['iq'] >= 1:
            for _n in range(URLAUB_FUELL_MAX + 1):
                _ziel = out['decke'] - URLAUB_DECKE_LUFT_KWH; _pe = out['R']['puffer'][uk['iq'] - 1]
                if _pe >= _ziel - 1e-9:
                    break
                _b = urlaub_block(out, E, uk['vq'], uk['iq'], pfl, _ziel) if _n < URLAUB_FUELL_MAX and _wpn else None
                if _b is None:
                    ugr = ('Puffer bei Ankunft %.0f/%.0f kWh' % (_pe, _ziel)) if URLAUB_FUELL_MAX > 0 else ('Puffer bei Ankunft %.0f kWh' % _pe); break   # V81: ohne Fuellziel ohne '/Ziel'
                blk.append(_b); pfl = sorted(set(pfx) | set(k for j_, L_ in blk for k in range(j_, j_ + L_)))
                out = _plane_kern(E, jetzt, wunsch, wp_fix, list(lad), pfl, aktiv, nab, _kib, uk, wab, klein, nabw, _kibw, ladw)
    if OHNE_APP and wp_fix is None and _npr is not None and not _gbs and not _wph and unten_netto(E) and not out.get('_konto') and '_zu' in out:   # OHNE_APP_V1: nie kaelter als mit einem gewoehnlichen Regler
        def _ohne_app_schritt():   # TEIL_FEHLT_V1: scheitert er, gilt der Plan ohne ihn
            _oh = ohne_app_haus(E, out); _ob = min([OHNE_APP_WEIT_Q, ib, _oh['feuer'] + OHNE_APP_HOLZ_Q] + [u_['aq'] for u_ in (uk, ukh) if u_ is not None]); _or = ohne_app_lauf(_oh, None, _ob); _os = ohne_app_kalt(_oh, _or, out, _ob); _oa_ = (out, blk, pfl); _obest = None   # mit Urlaub im Plan bis zur Abreise
            for _n in range(OHNE_APP_RUNDEN):
                _oz = ohne_app_viertel(_oh, _or, _oa_[0]['R']['wp_an'], out['preis'], _ob, lambda k: _npr <= k and k not in _oa_[2])
                if not _oz: break
                _bz = list(_oa_[1])
                for k in _oz:
                    if _bz and sum(_bz[-1]) == k: _bz[-1] = (_bz[-1][0], _bz[-1][1] + 1)
                    else: _bz.append((k, 1))
                _pz_ = sorted(set(pfx) | set(k for j_, L_ in _bz for k in range(j_, j_ + L_)))
                _oo = _plane_kern(E, jetzt, wunsch, wp_fix, list(lad), _pz_, aktiv, nab, _kib, uk or ukh, wab, klein, nabw, _kibw, ladw); _ok = ohne_app_kalt(_oh, _or, _oo, _ob)
                if _ok < _os + 0.05: _obest = (_oo, _bz, _pz_); _os = _ok   # ein Lauf mehr kann einen anderen verkuerzen (der Puffer ist frueher voll): es gilt nur, was wirklich waermer macht
                _oa_ = (_oo, _bz, _pz_)
            return _obest or (out, blk, pfl)
        out, blk, pfl = teil('ohne_app', _ohne_app_schritt, (out, blk, pfl))
    rc, _hg, _hz_ = holz_paar(E)   # HOLZ_HAUS_V1: raum_c/grenze_c = das Paar der Holz-Planung; quelle Haus (Hausmittel) oder EG (Rueckfall bzw. V94)
    out['holz_ladung'] = {'ladungen': [out['q'][j].strftime('%d.%m. %H:%M') for j in lad], 'kwh': round(out['holz_kwh'], 1),
                          'grund': (grund or '%d Ladung(en)' % len(lad))[:80],
                          'raum_c': rc, 'grenze_c': _hg, 'ueberbrueckt': (rc is None or rc >= _hg) and bool((out.get('traeg') or {}).get('max_h', 1.0))}   # OHNE_RAUM_V1 (V156)
    if lad_ww and out.get('ww') is not None: out['ww']['holz'] = True   # WW_SIGNAL_V1: der Plan legt dafuer nach
    out['_holz_q'] = list(lad)   # HOLZ_HALTEN_V1
    if lad_ww: out['holz_ladung']['ww'] = True   # WW_AUS_PUFFER_V1 (V156): eine Ladung kommt wegen des Duschwassers
    if 'holz_grenze_c' in E:
        out['holz_ladung']['quelle'] = 'EG' if str(E.get('holz_quelle', '')).startswith('Rueckfall') else 'Haus'
    if HOLZ_BRUTTO:   # HOLZ_BRUTTO_V1: brutto = in den Puffer + fuers Haus
        _hh = out.get('holz_haus_kwh') or 0.0; _hn = out['holz_kwh'] - _hh
        out['holz_ladung']['netto_kwh'] = round(_hn, 1); out['holz_ladung']['haus_kwh'] = round(_hh, 1)
        if lad and not grund:
            out['holz_ladung']['grund'] = ('%d Ladung%s ~%.0f kWh (%.0f in den Puffer, %.0f fuers Haus)' % (len(lad), '' if len(lad) == 1 else 'en', out['holz_kwh'], _hn, _hh))[:80]
    if out.get('_bruecke'):   # BRUECKE_MAX_V1
        out['holz_ladung']['bruecke_h'] = out['_bruecke']['max_h']
    if NETZ_WP:   # NETZ_WP_V1: das Attribut wp_netz; netz_bis fuer pruefe
        out['wp_netz'] = netz_info(out, aktiv, bis, n_grund, nw if 'puffer' not in (E.get('nachgeheizt') or {}) else '')   # NACHGEHEIZT_V1: was sie nicht schafft, macht die andere Heizung
        if _npr is not None:   # NACH_PREIS_V1: nur an einem Standort mit nach_preis zwei Schluessel mehr (< 300 B)
            out['wp_netz']['preis' if not _gbs else 'selbst'] = True; out['wp_netz']['holz_billiger'] = npr_holz
        if aktiv: out['netz_bis'] = bis; out['_netz_ab'] = nab; out['_netz_abw'] = nabw
        if aktiv and unten_netto(E): out['_lad'] = list(lad)   # fuer den Anzeige-Plan
        if aktiv and len(_uvh): out['_netz_sperre'] = [ibh, ukh['fq']]
        if aktiv and uk is not None and ibh < uk['aq'] and not _upr: out['_netz_sperre'] = [ibh, uk['aq']]   # URLAUB_V1: dort kein Pflicht-Viertel (pruefe)
    if _pend: out['_plane_endet'] = _pend   # PLANE_ENDET_V1: main haengt es an den Status
    out['urlaub'] = urlaub_info(out, ul if ula is None or ula.get('heizung') is None else ula, uk or ukh, ugr, holz_paar(E)[1])
    if not out['urlaub']['aktiv'] and (E.get('urlaub') or {}).get('feld') == 'app': out['urlaub'].update(heizung=urlaub_heizung(E, E['urlaub'], 0.0, urlaub_not_c(E)), notgrenze_c=urlaub_not_c(E))   # URLAUB_ALLE_V1: die Karte sagt schon vor dem Eintragen, ob die App hier absenken kann
    # URLAUB_V1: das Attribut urlaub (< 300 B; Leser: urlaub.yaml, Waechter, Anzeige); HOLZ_HAUS_V1
    if HK_AUS_ZEIGEN:   # HK_AUS_ZEIGEN_V1: die Ruhe-Viertel des letzten Kern-Laufs (je plane()-Lauf neu, ohne Urlaub leer)
        out['hk_aus'] = hk_aus_spannen(out['q'], E.get('_uruhe_q') or ())
    return out

# ---------------- V9 (23.09.2026): der echte Platz im Puffer -- Energiebilanz seit dem letzten "voll" ----------------
# Gemessen 23.09.: nach dem Stopp 12:45 fiel der Dreiklang 134 -> 118 kWh in 60 min, obwohl der Waermeplan fuer diese Stunde nur
# ~1,5 kWh Abfluss (Heizkreis + Stehverlust) rechnet. Der Ruecklauf des Haus-Kreises legt unten eine DUENNE kalte Schicht an,
# der untere Fuehler zaehlt sie als ein Drittel des Puffers. Betreiber: "die wp laeuft dann nur wenige minuten, weils schnell wieder
# voll ist". Deshalb fuehrt der Verteiler den Platz bis zum WPM-Ziel selbst: nach einem Stopp am Ziel ist er ~0, danach waechst
# er um das, was Heizkreise und Stehverlust abziehen (minus Solar und Holz), und schrumpft, solange die WP laeuft. Der Plan
# startet die WP erst, wenn mindestens raum_min_kwh Platz da ist (ein Lauf, der sich lohnt). Zustand ~/verteiler/raum.json
# (atomar, nur mit --apply). Der Waermeplan kennt den NG-Kreis nicht (MASTER WARTET) -> der Platz ist eher zu klein: die
# vorsichtige Richtung.
# ---------------- KONTO_FUEHLER_V1: an einem anderen Haus gelten die Fuehler des Puffers ----------------
# Am Referenzstandort zeigen die Fuehler im Lauf und kurz danach zu wenig, dort fuehrt die Bilanz (V9). In einem kleineren Puffer lief sie den Fuehlern davon, sobald das Haus mehr nahm als
# geplant: die Waermepumpe stand bei voller Sonne mit 'Puffer voll' (46/45/43 C, Ladeziel 50), das Duschwasser blieb lau, und eine Stunde Lauf fehlte (Test 22.12.2026, 800 l). Wo oben und unten
# je ein eigener Fuehler sitzt, ist die Bilanz ihnen hoechstens KONTO_VORAUS der Decke voraus. Ein einziger Fuehler gilt ohne Zugabe (KONTO_EINZELN_V1).
# Sitzt er oben oder in der Mitte, gilt er immer (EIN_FUEHLER_V1, V163): kein Wasser im Puffer ist waermer als das oben. Vorher galt er erst eine Stunde nach dem Stopp; bei Frost dauern die Pausen
# kuerzer, das Konto wurde nie wieder geerdet, der Puffer galt mit 39 C oben als voll (Ladeziel 48), und der Raum fiel auf 18,7 C (Test 23.12.2026, 500 l, ein Fuehler oben, -8 C).
# Sitzt er unten, merkt er das Laden zuletzt: er gilt erst KONTO_RUHE_H nach dem Stopp. Immer gueltig machte er in 19 kalten Haeusern 273 statt 219 Starts und nichts waermer (23.12.2026).
KONTO_RUHE_H = 1.0          # Stunden nach dem Stopp. Gesetzt, nicht gemessen
KONTO_VORAUS = 0.05         # Anteil der Decke (rund 1,2 K im Mittel). Gesetzt, nicht gemessen


NUR_OBEN = True             # NUR_OBEN_V1. Rueckweg: False (der Fuehler oben gilt fuer den ganzen Puffer wie V163)
NUR_OBEN_TAU_H = 48.0       # NUR_OBEN_V1: so langsam zieht der Fuehler oben den Platz noch herunter; haelt eine falsche Bilanz in Grenzen. Gesetzt, nicht gemessen


NUR_OBEN_BILANZ = True      # NUR_OBEN_V2 (V168, Paket 53). Rueckweg: False (die Stellen wie V165):
#                             1. Haelt die App die Waermepumpe unter dem Ladeziel an, bleibt die Bilanz stehen. Vorher galt fuer den ganzen Puffer, was der Fuehler am Stopp zeigte: oben 40 C, unten 33 C,
#                                zwei Stunden spaeter rechnete der Plan mit 1,9 kWh zu viel, der Raum fiel 0,06 K unter den Stand ohne App (Kreis 22.12.2026, 300 l).
#                             2. Gilt auch, wo der Puffer das Duschwasser heizt: die Zone oben rechnet weiter mit dem Fuehler, der Rest mit der Bilanz. Im Urlaub zapft niemand.
#                             3. Laedt die Waermepumpe gerade ihren Boiler, bekommt der Puffer nur, was uebrig bleibt (boiler_nahm).
#                             4. Ohne Vorgeschichte (erster Lauf, Luecke ueber raum_max_luecke_h) ist er unten so kalt wie der Ruecklauf im Plan und dazwischen gleichmaessig; laeuft sie und ist am Ladeziel, ist er voll.


NUR_OBEN_HEISS_K = 3.0      # NUR_OBEN_V1: so weit ueber dem Ladeziel der Waermepumpe war es oben eine andere Quelle (Holz, Heizstab, Kollektoren)


def ein_fuehler_oben(E):
    """NUR_OBEN_V1 (V165): ein fremdes Haus, dessen einziger Fuehler oben im Puffer sitzt. Oben bleibt es heiss, bis der Puffer fast leer ist: Der Fuehler sagt, wie viel hoechstens darin
    steckt, nicht wie viel mindestens. Der Plan nahm ihn fuer den ganzen Puffer: sechs Stunden nach dem Stopp galt er noch als voll (oben 47 C, unten 24 C), die Nachmittagssonne ging ins Netz,
    und abends lief die Waermepumpe aus dem Akku (Test 23.12.2026, 500 l). Rein, wirft nie."""
    return bool(NUR_OBEN and E.get('puffer_schicht') is False and unten_netto(E) and (NUR_OBEN_BILANZ or not E.get('ww_aus_puffer')) and wp_fuehler_lage() == 'oben')


def nur_oben_sicht(E, raum):
    """NUR_OBEN_V1 -> {'puffer_kwh', 'isg_unten_c'} fuer den Plan, wo nur ein Fuehler oben sitzt, sonst {}: der Inhalt aus der Bilanz (Decke - Platz), hoechstens was der Fuehler hergibt, mindestens
    das obere Drittel mit seiner Temperatur; unten die mittlere Temperatur dazu, nie waermer als oben. Wirft nie: ohne lesbare Werte {} (wie bisher)."""
    try:
        if raum is None or not (0.0 < raum < math.inf) or not ein_fuehler_oben(E): return {}   # kein Platz: voll, wie der Fuehler es zeigt
        d = float(E['puffer_kwh']); u = float(E['isg_unten_c']); x = min(d, max(paar(E, 'plan')['decke_kwh'] - raum, P['holz_kwh_je_k'] / 3.0 * max(0.0, u - P['holz_t_bezug_c'])))
        return {'puffer_kwh': x, 'isg_unten_c': min(u, unten_mitte(x))}
    except Exception: return {}


def nur_oben_neu(E):
    """NUR_OBEN_V2: Inhalt (kWh) ohne Vorgeschichte: oben der Fuehler, unten der Ruecklauf im Plan, dazwischen gleichmaessig. Rein."""
    u = float(E['isg_unten_c']); return max(0.0, (u + min(u, P['rl_c'])) / 2.0 - P['holz_t_bezug_c']) * P['holz_kwh_je_k']


def im_urlaub(E, t):
    """NUR_OBEN_V2: ist zu diesem Zeitpunkt niemand im Haus (eingetragener Urlaub zwischen Abreise und Ankunft)? Dann zapft niemand. Wirft nie."""
    try: u = urlaub_lage(E, t); return bool(u['aktiv'] and u['ab'] is None and t < u['bis'])   # 'ab' steht nur, solange die Abreise noch bevorsteht
    except Exception: return False


def boiler_nahm(E, jetzt, alt, dt_h):
    """NUR_OBEN_V2: was die Waermepumpe seit dem vorigen Lauf in ihren eigenen Boiler lud (kWh je Stunde), aus seinem gemessenen Anstieg; ohne Messung, Vorwert oder eigenen Boiler 0.0. Waermt ihn
    zugleich die Sonne, zaehlt das mit: der Puffer gilt dann als etwas leerer, bis sie wieder am Ladeziel ist. Wirft nie."""
    try:
        if not dt_h > 0.01 or E.get('ww_ersatz') or not ww_kern(E, [jetzt])['wp_ww']: return 0.0
        x = (float(E['ww_c']) - float(alt['ww_c'])) * P['ww_kwh_je_k'] / dt_h; return x if 0.0 < x < math.inf else 0.0
    except Exception: return 0.0


def selbst_gestoppt(E):
    """NUR_OBEN_V1: hat die Waermepumpe von selbst aufgehoert (dann ist sie am Ziel und der Puffer voll) oder die App sie angehalten? Von selbst: der Kontakt steht noch, oder der Vorplan
    wollte sie in dem Viertel, in dem sie ausging, noch laufen lassen. Ohne Vorplan False. Wirft nie."""
    try:
        if E.get('wp_meldung_tot'): return False   # MELDUNG_KONTAKT_V1: niemand weiss, ob sie laeuft
        if E['sg4'] and not E['verdichter']: return True
        v = E['vorplan']; return bool(v['reihen']['wp_an'][v['zeiten'].index(floor_q(E['sg4_seit']))])
    except Exception: return False


def raum_fortschreiben(E, jetzt, pfad, schreiben):
    _pp = paar(E, 'plan'); decke = _pp['decke_kwh']   # PAAR_KERN_V1 (V117): dieselbe Decke wie der Kern
    _ziel = round(E['ziel_c'] + E.get('ziel_mehr_k', 0.0), 2)   # LADEZIEL_KNAPP_V1: hebt der Plan die Decke, waechst der Platz mit, wie bei einem hoeheren Ladeziel
    _zs = _ziel
    kmin_j = holz_grenze_jetzt(E); rmax = decke if PLATZ_VOLL else decke - kmin_j   # HOLZ_D_V1; PLATZ_VOLL_V1: der Platz darf bis zur Decke (Puffer leer)
    lauf = bool(E['sg4'] and E['verdichter'])
    t_isg = E['isg_unten_c']
    stopp_isg = unten_grenzen(E)[0]   # V23 SATT_UNTEN_V1
    _ah = lambda k: E['wf_bedarf'][k] - min(E['wf_bedarf'][k], P['holz_haus_kwh_h'] or 1e9) * min(1.0, max(0.0, E['wf_abbrand'][k]) / P['holz_ladung_kwh_h']) if HOLZ_BRUTTO else E['wf_bedarf'][k]   # HOLZ_BRUTTO_V1: im Abbrand deckt das Holz das Haus
    abfluss_h = _ah(0) + E['wf_steh'][0] - E['wf_solar'][0] - E['wf_abbrand'][0]   # PLATZ_SOLAR_V1: unten neu, wo brutto da ist
    zufluss_h = wp_pel_kw(t_isg) * wp_cop(t_isg, E['guetegrad'], _tq_jetzt(E, jetzt)) if lauf else 0.0
    if lauf:   # PTH_DECKE_V1: dieselbe Decke wie im Plan
        zufluss_h = min(zufluss_h, _pp['pth_kw'])
    heute = jetzt.date().isoformat(); ab_rest = None
    alt = None
    if os.path.exists(pfad):
        try:
            alt = json.load(open(pfad))
            if not isinstance(alt, dict) or 'raum_kwh' not in alt or 'stand' not in alt:
                alt = None
        except Exception:
            alt = None
    voll = alt.get('voll_um') if alt else None
    stopp_um = (alt.get('stopp_um') or alt.get('voll_um')) if alt else None   # RAUM_ABGLEICH_V2: der letzte Stopp, vom Verteiler selbst erkannt
    anker = float(alt.get('anker_kwh') or 0.0) if alt else 0.0   # PLATZ_ANKER_V1: der gemessene Teil des Platzes (0 = reine Bilanz)
    kalt_um = alt.get('kalt_um') if alt else None   # STOPP_SETZ_V1: der letzte kalte Stopp mit Anker aus dem Dreiklang
    _eo = ein_fuehler_oben(E); dt_h = (jetzt - parse_iso(alt['stand'])).total_seconds() / 3600.0 if alt else None
    if NUR_OBEN_BILANZ and _eo and dt_h is not None and -0.05 < dt_h < 0.0: dt_h = 0.0   # NUR_OBEN_V2: die Uhr wurde gestellt, das ist kein Neustart
    # NUR_OBEN_V1: Stopp oben erreicht heisst nur dann 'voll', wenn es oben in diesem Lauf erst warm wurde. War es oben schon beim Start heiss, sagt der Fuehler nichts, dann gilt die Bilanz, ausser sie hoert von selbst auf
    _kuehl = bool(alt.get('oben_kuehl', True)) if alt and alt.get('lauf') else lauf and t_isg < stopp_isg
    _kuehl = not _eo or _kuehl or lauf and t_isg < stopp_isg
    if alt and 0 <= dt_h <= P['raum_max_luecke_h']:
        # PLATZ_SOLAR_V1 (05.10.2026, Review Punkt 9 / M-02): solar_kwh[0] des Waermeplans ist fast immer 0 -- die Fortschreibung legt den
        # Tagesabschlag (WW zuerst, 6 kWh) in JEDEM Lauf neu auf die ersten Planstunden (fuer den Plan gewollt konservativ, Spez 3.1).
        # Fuer die Bilanz zaehlt der Verteiler den Abschlag selbst ab 00:00 des Kalendertags herunter (raum.json abschlag_tag/_rest):
        # danach geht die Brutto-Solarwaerme voll gegen den Platz. Ohne brutto im Waermeplan: wie bisher (netto).
        if E.get('wf_solar_brutto'):
            ab_rest = min(float(alt.get('abschlag_rest', P['solar_abschlag_kwh_tag'])), P['solar_abschlag_kwh_tag']) if alt.get('abschlag_tag') == heute else P['solar_abschlag_kwh_tag']
            sol_e = max(0.0, E['wf_solar_brutto'][0]) * max(0.0, dt_h)
            ab_jetzt = min(sol_e, ab_rest); ab_rest -= ab_jetzt
            sol_h = (sol_e - ab_jetzt) / dt_h if dt_h > 0 else 0.0
            abfluss_h = _ah(0) + E['wf_steh'][0] - sol_h - E['wf_abbrand'][0]
        abfluss_h += 0.0 if NUR_OBEN_BILANZ and _eo and im_urlaub(E, jetzt) else ww_abfluss_h(E, jetzt)   # WW_AUS_PUFFER_V1 (V156): was das Duschwasser aus dem Puffer zieht (ohne die Kennwerte 0)
        if NUR_OBEN_BILANZ and _eo and lauf: zufluss_h = max(0.0, zufluss_h - boiler_nahm(E, jetzt, alt, dt_h))   # NUR_OBEN_V2
        raum = float(alt['raum_kwh']) + (abfluss_h - zufluss_h) * dt_h
        quelle = 'Bilanz: %+.2f kWh/h Abfluss, %.2f kWh/h WP, %.2f h' % (abfluss_h, zufluss_h, dt_h)
        if ab_rest is not None:
            quelle += ' . Solar %.2f br, Abschl. %.1f' % (E['wf_solar_brutto'][0], ab_rest)
        z_alt = float(alt.get('ziel', 50.0))   # V10: raum.json aus V9 (live 23.09. 16:07-) trug kein Ziel -- geschrieben mit 50
        if abs(_ziel - z_alt) > 0.05:
            raum += (_ziel - z_alt) * P['puffer_kwh_je_k']
            quelle = 'Ziel %g -> %g C: Platz %+.1f kWh . ' % (z_alt, _ziel, (_ziel - z_alt) * P['puffer_kwh_je_k']) + quelle
        else: _zs = z_alt   # nicht nachgezogen: das alte Ziel bleibt stehen, sonst ginge ein schleichendes Wandern verloren
        if alt.get('lauf') and not lauf and not E.get('wp_meldung_tot'):   # MELDUNG_KONTAKT_V1: fehlt nur die Meldung, ist das kein Stopp, die Bilanz und danach die Fuehler gelten
            stopp_um = iso(jetzt)   # RAUM_ABGLEICH_V2
            isg_hoch = max(float(alt.get('isg', t_isg)), t_isg)
            rest = max(0.0, stopp_isg - isg_hoch) * P['unten_kwh_je_k']; _r_isg = rest
            if STOPP_PLATZ and isg_hoch < stopp_isg - STOPP_KALT_K: rest = max(rest, min(rmax, decke - E['puffer_kwh']))   # STOPP_PLATZ_V1: am kalten Stopp nie weniger Platz als der Dreiklang zeigt
            _kalt = bool(STOPP_PLATZ and isg_hoch < stopp_isg - STOPP_KALT_K)
            if (_kuehl and (not (_eo and NUR_OBEN_BILANZ) or isg_hoch >= stopp_isg) or selbst_gestoppt(E)) and (rest < raum or (STOPP_PLATZ2 and rest > _r_isg + 1e-9)):   # STOPP_PLATZ_V2: der Platz aus dem Dreiklang gilt am kalten Stopp auch nach oben
                raum = rest; voll = iso(jetzt)
                quelle = 'Stopp erkannt: ISG hoechstens %.1f C -> Platz %.1f kWh bis Ziel' % (isg_hoch, rest)
                if rest > _r_isg + 1e-9: quelle += ' (Dreiklang %.1f kWh, aus ISG %.1f)' % (E['puffer_kwh'], _r_isg)   # STOPP_PLATZ_V1
                _dk_anker = _kalt and rest > _r_isg + 1e-9   # der Platz kommt aus dem Dreiklang (nicht aus ISG)
                anker = rest if _dk_anker else 0.0   # PLATZ_ANKER_V1: gemessen; aus ISG (Satt-Rest) wie V85 mit Faktor
                kalt_um = iso(jetzt) if (_dk_anker and STOPP_SETZ) else None   # STOPP_SETZ_V1
            else:
                kalt_um = None   # STOPP_SETZ_V1: die Bilanz blieb (wie V85), kein Nachsetzen
        elif lauf and t_isg >= stopp_isg and _kuehl:
            raum = 0.0; voll = iso(jetzt); quelle = 'WP am Ziel (ISG %.1f >= %.1f C)' % (t_isg, stopp_isg); anker = 0.0; kalt_um = None
        elif STOPP_SETZ and not lauf and not alt.get('lauf') and kalt_um:
            try:
                _m_k = (jetzt - parse_iso(kalt_um)).total_seconds() / 60.0
            except Exception:
                _m_k = None
            if _m_k is not None and 0.0 < _m_k <= STOPP_SETZ_MIN:   # STOPP_SETZ_V1: der Dreiklang setzt sich -> der Anker folgt ihm
                _r_dk = min(max(0.0, decke - E['puffer_kwh']), rmax)
                quelle = 'Stopp kalt vor %.0f min, Dreiklang setzt sich: Platz %.1f kWh (Dreiklang %.1f kWh, Bilanz waere %.1f)' % (_m_k, _r_dk, E['puffer_kwh'], raum)
                raum = _r_dk; anker = _r_dk
        # RAUM_ABGLEICH_V1 (04.10.2026): die Bilanz driftet ohne Anker (Div. 252: 28.09.-04.10. bis rmax, 135 statt ~43 kWh). Sie gleitet
        # je Lauf mit tau zum Platz aus dem Dreiklang -- beide Richtungen; nicht waehrend der WP und nicht in den ersten Stunden
        # nach einem Stopp, da liegt der Dreiklang zu tief (V9). Kurzfristig gilt die Bilanz, langfristig die Messung.
        h_ab = (jetzt - parse_iso(stopp_um)).total_seconds() / 3600.0 if stopp_um else None   # V2: ab dem eigenen Stopp-Stempel
        if not lauf and not (alt.get('lauf')) and (h_ab is None or h_ab >= P['raum_abgleich_sperre_h']) and voll != iso(jetzt):
            r_dk = min(max(0.0, decke - E['puffer_kwh']), rmax)
            k_ab = 1.0 - math.exp(-dt_h / (NUR_OBEN_TAU_H if _eo and r_dk < raum else P['raum_abgleich_tau_h']))
            d_ab = (r_dk - raum) * k_ab
            raum += d_ab
            quelle += ' . Abgleich Dreiklang %+.2f kWh (Platz dort %.0f)' % (d_ab, r_dk)
    else:
        seit = E.get('sg4_seit')
        h = (jetzt - seit).total_seconds() / 3600.0 if seit else None
        if (not lauf) and h is not None and 0 <= h <= P['raum_init_max_h'] and not unten_netto(E):   # V156: an einem fremden Haus gelten die Fuehler -- nach jedem Neustart von HA ist der Zustand der Waermepumpe 'eben' geaendert, der Puffer galt als voll (57 statt 17 kWh, erstes Holz 06:00 -> 20:45)
            n = min(24, len(E['wf_bedarf']))
            mittel = sum(_ah(k) + E['wf_steh'][k] - E['wf_solar'][k] - E['wf_abbrand'][k] for k in range(n)) / n
            raum = max(0.0, mittel) * h
            quelle = 'Neustart: %.1f h seit dem letzten Stopp x %.2f kWh/h (Waermeplan-Mittel)%s' % (h, mittel, '' if not alt else ', Luecke %.1f h' % (dt_h or -1))
            anker = 0.0; kalt_um = None
        else:
            raum = max(0.0, decke - (nur_oben_neu(E) if NUR_OBEN_BILANZ and _eo and not (lauf and t_isg >= stopp_isg) else E['puffer_kwh']))
            quelle = 'Neustart: Dreiklang (letzter Stopp unbekannt oder WP laeuft)'
            anker = 0.0; kalt_um = None   # PLATZ_ANKER_V1: beim Neustart wie V85 (auch im Lauf ist der Dreiklang kein Anker)
    _vor = KONTO_VORAUS if E.get('puffer_schicht') else 0.0; _hs = heiss_oben(E, decke)[0]   # HEISS_OBEN_V1
    _ruht = not lauf and (stopp_um is None or (jetzt - parse_iso(stopp_um)).total_seconds() >= KONTO_RUHE_H * 3600.0)   # KONTO_EINZELN_V1
    _gilt = E.get('puffer_schicht') or (E.get('puffer_schicht') is False and (_ruht or wp_fuehler_lage() != 'unten'))   # EIN_FUEHLER_V1
    if _gilt and unten_netto(E) and not (lauf and t_isg >= stopp_isg) and raum < (1.0 - _vor) * decke - E['puffer_kwh'] + _hs:   # KONTO_FUEHLER_V1
        raum = (1.0 - _vor) * decke - E['puffer_kwh'] + _hs; quelle = (quelle[:110] + ' . Fuehler: noch Platz %.1f kWh' % raum)
    if _eo and t_isg > _ziel + NUR_OBEN_HEISS_K:   # NUR_OBEN_V1: das Konto kennt nur, was unter ihrem Ladeziel liegt -- nach einem Feuer gilt der Fuehler (wie V163), bis er wieder dort ist
        raum = 0.0; quelle = quelle[:110] + ' . oben heisser als ihr Ladeziel'
    raum = min(max(raum, 0.0), rmax)
    # TRAEG_V1: seit wann liegt der Puffer (wie ihn der Plan startet) unter der Holz-Grenze -- die Ueberbrueckung zaehlt ab da, nicht je Lauf neu
    _or = oben_fall_merken(E, jetzt, alt)   # HOLZ_FAELLT_V1: nur in der Datei, nicht im Attribut raum
    p0 = puffer_start(dict(E, **nur_oben_sicht(E, raum)), decke, raum, jetzt)   # SCHICHT_START_V1 (V131): derselbe Start wie der Plan (_plane_kern)
    traeg_seit = ((alt.get('traeg_seit') if alt else None) or iso(jetzt)) if p0 < kmin_j else None
    # PLATZ_FAKTOR_V1: der Bilanz-Platz beim Start des Laufs -- der Leser zieht im Lauf (1 - f) x raum_start ab
    if lauf:
        r_st = alt.get('raum_start') if (alt and alt.get('lauf') and alt.get('raum_start') is not None) else (float(alt['raum_kwh']) if alt else raum)
    else:
        r_st = None
    neu = {'version': VERSION, 'stand': jetzt.isoformat(timespec='seconds'), 'raum_kwh': round(raum, 3), 'lauf': lauf, 'isg': round(t_isg, 2),
           'voll_um': voll, 'stopp_um': stopp_um, 'quelle': quelle[:160], 'dreiklang_kwh': E['puffer_kwh'], 'ziel': _zs, 'status': 'OK',
           'abschlag_tag': heute, 'abschlag_rest': round(ab_rest if ab_rest is not None else P['solar_abschlag_kwh_tag'], 3),   # PLATZ_SOLAR_V1
           'kmin_kwh': round(kmin_j, 1),   # HOLZ_D_V1
           'traeg_seit': traeg_seit,   # TRAEG_V1
           'raum_start': round(float(r_st), 3) if r_st is not None else None,   # PLATZ_FAKTOR_V1
           'anker_kwh': round(max(0.0, anker), 3) if PLATZ_ANKER else 0.0, 'kalt_um': kalt_um}   # PLATZ_ANKER_V1 (platz_wirksam klemmt), STOPP_SETZ_V1
    if _eo and lauf: neu['oben_kuehl'] = bool(_kuehl)   # NUR_OBEN_V1
    if E.get('ww_aus_puffer'):   # WW_MERKER_V1 (V156)
        E['ww_merk_c'] = ww_merker(E, jetzt, alt, puffer_oben_start(E, p0, WW_ZONE)[0]); neu['ww_c'] = round(E['ww_merk_c'], 2)
        E['ww_kalt_seit'] = neu['ww_kalt_seit'] = ww_kalt_seit(alt, jetzt) if E['ww_merk_c'] < ww_kern(E, [jetzt])['min_c'] - 1e-9 else None   # WW_KALT_SEIT_V1
    elif WW_OHNE_FUEHLER and (E.get('ww_ersatz') or E.get('ww_gerechnet')) and unten_netto(E) and _pp['im_kern'] and ww_kern(E, [jetzt])['wp_ww']:   # WW_OHNE_FUEHLER_V1 (V166)
        _wso = ww_kern(E, [jetzt])['soll_c']; _wth = min(_pp['pth_kw'], wp_pel_kw(_wso) * wp_cop(_wso, E['guetegrad'], _tq_jetzt(E, jetzt)))
        E['ww_c'], neu['ww_laedt'] = ww_merker_direkt(E, jetzt, alt, lauf, _wth, selbst_gestoppt(E)); neu['ww_c'] = round(E['ww_c'], 2)
        E['ww_ersatz'] = False; E['ww_gerechnet'] = True   # ab hier rechnet der Plan wie mit einem Fuehler
        if E.get('eingang_ersatz'): E['eingang_ersatz'] = E['eingang_ersatz'].replace('WW voll angenommen', 'WW aus dem Verbrauch gerechnet')
    elif holz_boiler(E, ww_kern(E, [jetzt])):   # HOLZ_BOILER_V1
        E['ww_kalt_seit'] = neu['ww_kalt_seit'] = ww_kalt_seit(alt, jetzt) if E['ww_c'] < ww_kern(E, [jetzt])['min_c'] - 1e-9 else None
    if WW_OHNE_FUEHLER and 'ww_c' not in neu and unten_netto(E) and E.get('ww_c') is not None and not E.get('ww_ersatz') and E.get('ww_im_plan') and ww_kern(E, [jetzt])['wp_ww']:
        neu['ww_c'] = round(float(E['ww_c']), 2)   # WW_OHNE_FUEHLER_V1: faellt der Fuehler aus, geht es bei seinem letzten Wert weiter
        if WW_STEHT and E.get('ww_von') and _pp['im_kern']:
            try: _wso = ww_kern(E, [jetzt])['soll_c']; neu.update(ww_steht(E, jetzt, alt, lauf, min(_pp['pth_kw'], wp_pel_kw(_wso) * wp_cop(_wso, E['guetegrad'], _tq_jetzt(E, jetzt))), selbst_gestoppt(E)))
            except Exception as e_: neu['ww_blind_fehler'] = str(e_)[:80]
    if ww_schwelle(E) and E.get('ww_c') is not None and not E.get('ww_ersatz') and ww_kern(E, [jetzt])['wp_ww']:   # WW_SCHWELLE_V1: laedt sie den Boiler gerade? Sonst vergaesse es jeder neue Plan, und der Lauf endete zu frueh
        _wk = ww_kern(E, [jetzt])
        try: _frisch = (jetzt - parse_iso(alt['stand'])).total_seconds() <= WW_MERK_MAX_H * 3600.0
        except Exception: _frisch = False   # kein Merker, oder von vor Tagen: dann zaehlt nur die Schwelle
        if 'ww_laedt' not in neu: neu['ww_laedt'] = E['ww_c'] <= ww_direkt_an(_wk)[0] + 0.05 or bool(_frisch and alt.get('ww_laedt')) and E['ww_c'] < _wk['soll_c'] - 0.3 and (lauf or not selbst_gestoppt(E))   # hoerte sie von selbst auf, ist er voll, auch knapp unter dem Soll
        E['ww_laedt'] = neu['ww_laedt']
    if (alt or {}).get('steht') and 'ww_blind' not in neu and (E.get('ww_gerechnet') or E.get('ww_ersatz') is not False): neu['steht'] = alt['steht']; neu.setdefault('ww_c', alt.get('ww_c'))   # WW_STEHT_V1: bis der Fuehler etwas anderes zeigt, auch wenn die Waermepumpe zwischendurch gesperrt ist
    if schreiben:
        tmp = pfad + '.tmp'
        with open(tmp, 'w') as fh:
            json.dump(dict(neu, oben_reihe=_or), fh)
        os.replace(tmp, pfad)
    return raum, neu

# ---------------- V8 (23.09.2026): der Optimierer ----------------
# Betreiber 23.09.: "dein optimierer vorschlag ist glaube gut, nur dass ich den sofort und scharf haben will". Die Regel oben
# (erste passende Viertelstunde) ist der Startpunkt; der Optimierer verschiebt, verlaengert, kuerzt, verbindet, streicht oder
# setzt WP-Bloecke und nimmt einen Zug nur, wenn (1) der Regelpruefer nichts findet und (2) die Bewertung um mindestens
# opt_min_gewinn_eur besser wird. Damit ist das Ergebnis NIE schlechter als die Regel (gleiche Bewertung, gleiche Regeln),
# und jede Ausnahme faellt auf die Regel zurueck (opt.status FEHLER, der Plan bleibt gueltig).
# Bewertung (EUR ueber den Horizont, kleiner = besser): Netz x Viertelpreis - Export x Einspeisung + Akku fuer die WP x Zyklus
# + Starts x Startkosten + Holz x Holzrang - Puffer am Ende x Waermewert - SoC am Ende x (eta x mittlerer Preis).
# ---------------- WEITSICHT_V1 (19.10.2026): der Wert der Waerme am Horizontende aus den Tagen danach ----------------
# Betreiber 17:42 "weitsichtiger", 18:22 "c ... mit reinnehmen". Bisher galt jede kWh im Puffer am Ende der 48 h fest 0,08 EUR, egal
# ob danach Sonne oder Dunkelflaute kommt. Gemessen 19.10. (SUCHE2, 40 Testlagen): der Gewinn der breiteren Suche kam zu 100 % aus
# diesem Endwert (2,28 von 2,28 EUR), bei 0,15 EUR plante sie 76 kWh Holz, nur damit der Puffer am Ende voll ist. Jetzt: die
# Waerme am Ende ersetzt die Waerme der Folgetage. Deckt dort freie PV (Ueberschuss nach Haushalt und Akku, WP bis zu ihrer
# Aufnahme, x COP, dazu Solarthermie im Verhaeltnis des Plans) den Bedarf zum Anteil r, ist sie r x Einspeisung/COP wert
# (die PV haette sie ohnehin gebracht), der Rest W_HOLZ_ANTEIL x Holz (sie erspart Holz; unter Holz, damit Holz nie 'gelagert'
# wird). Bedarf je Folgetag = die letzten 24 h des Waermeplans (Bedarf + Stehverlust). PV und Lastprofil je Stunde kommen schon
# aus PLAN48 (tage, profil_kw; dieselbe Wahrheit wie die Sauna-Woche). Fehlt etwas -> fest opt_waerme_eur_kwh, Grund in
# opt.weitsicht. Gesetzt, nicht gemessen: W_HOLZ_ANTEIL 0,8, W_TAGE 3. W_RICHTUNG 'hoch' (Vorgabe): der Endwert steigt vor dunklen
# Tagen, faellt aber nie unter opt_waerme_eur_kwh -- des Betreibers Winter-Ziel 12.10. "eigene PV im Haus statt Export (Autarkie,
# Idealismus)": bei Sonne danach waere die Waerme nur Einspeisung/COP wert, die WP liefe dann nur nach Bedarf und mehr ginge ins
# Netz ('beide'). Widerlegt, wenn der Plan vor einer angesagten Dunkelflaute den Puffer nicht fuellt.
# Rueckweg: sed -i 's/^WEITSICHT = True/WEITSICHT = False/' ~/verteiler_teile/v141/vt_02_wasserfall.py
WEITSICHT = True
W_TAGE = 3
W_HOLZ_ANTEIL = 0.8
W_T_ISG = 35.0              # unten waehrend eines Laufs, wenn der Regelplan keinen Lauf hat
W_RICHTUNG = 'hoch'         # 'hoch': nie unter opt_waerme_eur_kwh . 'beide': auch darunter (bis Einspeisung/COP)

# ---------------- AKKU_WEITSICHT_V1 (23.10.2026, V79, Betreiber 23.10.: "c) Weitsicht fuer den Akku") ----------------
# Bisher galt jede kWh im Akku am Horizontende eta x mittlerer Viertelpreis (~0,25 EUR), die Puffer-Waerme 0,08 EUR. Gemessen 23.10.: in 24
# von 26 Aufschueben ('spaeter guenstiger') war der groesste Posten 'Akku in 48 h voller, dafuer Puffer leerer' -- der Optimierer hielt den
# freien Akku voll, statt die WP aus ihm laufen zu lassen, wie die Regel (Tier 2) es will. Jetzt: die 24 h ab Horizontende werden Viertel
# fuer Viertel nachgerechnet (PV x Z4_PV_FAKTOR minus Lastprofil, Laden x eta, Akku zwischen Floor und Deckel, ab dem Endstand des Regelplans und mit
# 1 kWh weniger). Der Anteil r dieser kWh, der als Einspeisung herauskommt (die Sonne haette sie ohnehin gebracht), ist Einspeisung wert, der
# Rest wie bisher eta x Mittelpreis (er erspart in der Nacht davor oder danach Netz). PV und Lastprofil je Stunde aus PLAN48 (tage,
# profil_kw), wie WEITSICHT_V1. Fehlt etwas -> der alte Wert, Grund in opt.akku_weitsicht. Grenzen: nach dem Horizont rechnet nur der
# Haushalt gegen die PV (WP, Heizstab, Auto, Delta 2 bleiben aussen) -- r ist eine Obergrenze, Richtung 'Akku leerer'; der PV-Abschlag
# ist Z4_PV_FAKTOR des Ladeziels (wer ihn aendert, aendert beides).
# Labor: pruef vergleich auf allen Mitschnitten (Zahlen in der Chronik SESSION_2026-10-23_TAG_V77_V79). Der erste Entwurf nahm den
# Kalendertag nach dem Horizont (r ~ 1 fast immer) -- Zweitpruefer 23.10.: endet der Horizont nachts, uebersprang er Nacht und Folgetag.
# Widerlegt: nach einem Tag mit r ~ 1 steht der Akku abends leer und das Haus zieht Netz, weil die Sonne ihn doch nicht fuellte (Prognose
# zu hoch, trotz Z4_PV_FAKTOR) -> Abschlag (der Schalter ist seit V102 fest, zurueck nur mit ein --zurueck b0811i).
# Fest seit V102 (SCHALTER_ABBAU_V2 (V102), V79-Woche abgenommen 30.10.).

# ---------------- OPT_STANDORT_V1 (V119, 12.11.2026, Block U6) ----------------
# Der Optimierer verschiebt jeden steuerbaren Lauf -- im Kern ist das genau einer: das Paar plan (Waermepumpe -> Puffer, paar(E, 'plan')).
# Heizstab (ueberschuss), Holz (hand, eine Empfehlung), Solarthermie (reihe), Auto (last) und die Geraete (Empfehlung) schiebt er nicht.
# Ohne Paar plan im Kern macht er keinen Zug (vorher 92 Bewertungen fuer Laeufe, die es nicht gibt; der Wunsch erzwingt nie einen Start).
# Die Restwerte am Horizontende fragen den Standort: ohne Waermespeicher im Kern rechnet WEITSICHT nicht (der Plan-Puffer ist 0), ohne
# Waermepumpe zaehlt kein WP-Strom (die freie Waerme kommt nur aus der Solarthermie und kostet nichts), ohne Erzeuger von Hand ist die Ersatzwaerme
# die Ueberbrueckung zum Preis waerme_wert_eur_kwh (wie das Defizit in bewerte, UEBERBRUECKUNG_PREIS_V1), ohne Gang und Holz-Anteil; AKKU_WEITSICHT
# ohne Hausspeicher 'AUS'. Ein E ohne Waermeliste (Attrappe, Mitschnitt vor V116) rechnet wie V118 (Erzeuger von Hand da). Eine zweite Waermepumpe
# ist kein Fall dieses Blocks: der Kern rechnet genau ein Paar plan (widerlegt: eine echte Anlage mit zwei Waermepumpen -> der Kern als Liste).
# Referenzstandort: dieselben Werte, derselbe Plan. Kein Schalter; Rueckweg: ein --zurueck (Buendel V119).
def waerme_hand_im_kern(E):
    """OPT_STANDORT_V1: rechnet der Kern einen Erzeuger von Hand (fuehrung hand, kern True)? Ohne Waermeliste True (wie V118)."""
    er = E.get('waermeerzeuger')
    return er is None or any(x_.get('fuehrung') == 'hand' and x_.get('kern') for x_ in er)

def akku_weitsicht(E, basis):
    """AKKU_WEITSICHT_V1 -> (EUR je kWh im Akku am Horizontende, info). Wirft nie: Fehler -> eta x Mittelpreis, Grund in info.
    Grenzwert durch Nachrechnen: die 24 h ab Horizontende je Viertel (PV x Z4_PV_FAKTOR - Lastprofil, Laden x eta), einmal ab dem Akku-Endstand des
    Regelplans, einmal mit 1 kWh weniger (beide zwischen Floor und Deckel); r = was davon in Einspeisung geht, bevor der Akku leer laeuft (Zweitpruefer 23.10.: nicht der
    Kalendertag nach dem Horizont -- endet er nachts, kommt zuerst die Nacht)."""
    pr = basis['preis']; alt = E['eta'] * (sum(pr) / len(pr)) / 100.0
    try:
        if 'hausakku' in (E.get('dinge_null') or ()):   # OPT_STANDORT_V1: ohne Hausspeicher am Standort kein Restwert (eine gemessene Kapazitaet 0 bleibt RUECKFALL)
            return alt, {'status': 'AUS: kein Hausspeicher' if not E.get('akku_blind') else 'AUS: ' + AKKU_BLIND_KURZ}
        tage = E.get('plan_tage'); prof = E.get('plan_profil_kw')
        if not isinstance(tage, dict) or not isinstance(prof, dict) or any(len(prof.get(k_) or []) != 24 for k_ in ('werktag', 'wochenende')):
            return alt, {'status': 'RUECKFALL %.3f: PLAN48 ohne tage/profil_kw' % alt}
        kap = kap_plan(E); lo = kap * E['floor_pct'] / 100.0; hi = kap * E['deckel_pct'] / 100.0
        if hi - lo < 1.5:
            return alt, {'status': 'RUECKFALL %.3f: nutzbarer Akku %.1f kWh' % (alt, hi - lo)}
        t0 = (basis['q'][-1] + dt.timedelta(minutes=15)).astimezone(dt.timezone.utc); eta = float(E['eta'])
        sa = min(hi - 1.0, max(lo, float(basis['R']['soc'][-1]) - 1.0)); sb = sa + 1.0   # die letzte kWh unter dem Endstand (am Deckel: die darunter)
        ex_a = ex_b = sur = 0.0; tage_ok = {}; pv_max, last_max = _weit_max(E)   # WEIT_GROSS_V1
        for k in range(96):   # Viertel in UTC (Zweitpruefer R2: Ende auf :15/:30/:45, Zeitumstellung)
            t = (t0 + dt.timedelta(minutes=15 * k)).astimezone(TZ); d = t.date()
            if d not in tage_ok:
                pv_t = tage.get(d.isoformat())
                if not pv_t or not 23 <= len(pv_t) <= 25:
                    return alt, {'status': 'RUECKFALL %.3f: kein Tag %s in tage' % (alt, d)}
                if sum(float(x) for x in pv_t) > pv_max:
                    return alt, {'status': 'RUECKFALL %.3f: tage unplausibel (%.0f kWh am Tag)' % (alt, sum(float(x) for x in pv_t))}
                tage_ok[d] = (pv_t, dt.datetime(d.year, d.month, d.day, tzinfo=TZ))
            pv_t, m0 = tage_ok[d]
            hi_ = int((t.astimezone(dt.timezone.utc) - m0.astimezone(dt.timezone.utc)).total_seconds() // 3600)   # echte Stunden seit Mitternacht (23/25 am Umstelltag; gleiche tzinfo zoege Wanduhr ab)
            ld = float(prof['wochenende' if d.weekday() >= 5 else 'werktag'][t.hour])
            if not 0.0 <= ld <= last_max:
                return alt, {'status': 'RUECKFALL %.3f: profil unplausibel (%.1f kW)' % (alt, ld)}
            n = (float(pv_t[min(hi_, len(pv_t) - 1)]) * Z4_PV_FAKTOR - ld) * 0.25
            sur += max(0.0, n)
            if n > 0:   # laden x eta wie der Plan; was ueber den Deckel geht, ist PV, die eingespeist wird
                sa += n * eta; sb += n * eta
                if sa > hi: ex_a += (sa - hi) / eta; sa = hi
                if sb > hi: ex_b += (sb - hi) / eta; sb = hi
            else:
                sa += n; sb += n
                if sa < lo: sa = lo
                if sb < lo: sb = lo
        r = min(1.0, max(0.0, ex_b - ex_a))
        v = r * P['einspeisung_eur'] + (1.0 - r) * alt
        return round(v, 4), {'status': 'OK', 'eur_kwh': round(v, 4), 'alt': round(alt, 3), 'r': round(r, 2), 'sur': round(sur, 1), 'platz': round(hi - lo, 1)}   # klein: geht mit opt nach HA
    except Exception as e:
        return alt, {'status': ('FEHLER: %s: %s -- %.3f' % (type(e).__name__, e, alt))[:120]}

def weitsicht(E, basis):
    """WEITSICHT_V1 -> (EUR je kWh Waerme am Horizontende, info). Wirft nie: Fehler -> P['opt_waerme_eur_kwh'], Grund in info."""
    fest = P['opt_waerme_eur_kwh']
    if not WEITSICHT:
        return fest, {'status': 'aus'}
    try:
        if E.get('ohne_waermespeicher'):   # OPT_STANDORT_V1: ohne Waermespeicher im Kern kein Restwert (der Plan-Puffer ist 0)
            return fest, {'status': 'AUS: kein Waermespeicher im Kern'}
        _wp = paar(E, 'plan')['im_kern']; _hand = waerme_hand_im_kern(E)   # OPT_STANDORT_V1
        tage = E.get('plan_tage'); prof = E.get('plan_profil_kw')
        if not isinstance(tage, dict) or not isinstance(prof, dict):
            return fest, {'status': 'RUECKFALL fest %.2f: PLAN48 ohne tage/profil_kw' % fest}
        if any(len(prof.get(k_) or []) != 24 for k_ in ('werktag', 'wochenende')):
            return fest, {'status': 'RUECKFALL fest %.2f: profil_kw nicht 24 Stunden' % fest}
        q = basis['q']; R = basis['R']
        d0 = (q[-1] + dt.timedelta(minutes=15)).astimezone(TZ).date()
        liste = [d0 + dt.timedelta(days=k) for k in range(1, W_TAGE + 1)]
        liste = [d for d in liste if 23 <= len(tage.get(d.isoformat()) or []) <= 25]   # 23/25 Stunden an den Umstelltagen
        if not liste:
            return fest, {'status': 'RUECKFALL fest %.2f: keine Folgetage in tage (ab %s)' % (fest, d0 + dt.timedelta(days=1))}
        nb = len(E['wf_bedarf']); pv_max, last_max = _weit_max(E)   # WEIT_GROSS_V1
        _wwt = sum(ww_abfluss_h(E if (E.get('ww_kette') or {}).get('waermepumpe', ('puffer',))[0] != 'warmwasser' else dict(E, ww_aus_puffer=True), q[0], h_) for h_ in range(24))   # WW_AUS_PUFFER_V1: das Duschwasser zieht auch an den Folgetagen, ueber den Puffer oder direkt an der Waermepumpe
        need = sum(E['wf_bedarf'][max(0, nb - 24):]) + sum(E['wf_steh'][max(0, nb - 24):]) + _wwt
        lauf = [R['unten'][i] for i in range(N) if R['wp_an'][i]]
        t_isg = sum(lauf) / len(lauf) if lauf else W_T_ISG
        _tqr = wp_quelle_reihe(E, q)[0]   # QUELLE_V1: im Mittel des Plans (die Folgetage kennen keine eigene Quelle)
        cop = wp_cop(t_isg, E['guetegrad'], (sum(_tqr) / len(_tqr)) if _tqr else None); pel = wp_pel_kw(t_isg)
        pv48 = sum(R['pv']); k_sol = (sum(R['solar']) / pv48) if pv48 > 1.0 else 0.0
        kap = kap_plan(E) * max(0.0, E['deckel_pct'] - E['floor_pct']) / 100.0
        frei = 0.0; bed = 0.0; _tag_l = E['_weit_tage'] = []; _wt = (E.get('wf_weit_tage') or {}) if WEIT_BEDARF else {}; _n_t = 0   # WEIT_BEDARF_V1 (V146, vt_10)
        _steh24 = sum(E['wf_steh'][max(0, nb - 24):])
        for d in liste:
            need_d = need
            try:   # WEIT_BEDARF_V1: der Bedarf des Folgetags aus seiner Temperatur (Waermeplan weit_tage) + Stehverlust wie die letzten 24 h
                if d.isoformat() in _wt:
                    need_d = max(0.0, float(_wt[d.isoformat()]['bedarf_kwh'])) + _steh24 + _wwt; _n_t += 1
            except (TypeError, ValueError, KeyError):
                need_d = need
            pv_h = [float(x) for x in tage[d.isoformat()]]
            ld_h = [float(x) for x in prof['wochenende' if d.weekday() >= 5 else 'werktag']]
            if sum(pv_h) > pv_max or sum(ld_h) > 25.0 * last_max:   # keine Leistung in kW
                return fest, {'status': 'RUECKFALL fest %.2f: tage/profil unplausibel (%.0f / %.0f kWh am Tag)' % (fest, sum(pv_h), sum(ld_h))}
            sur = [max(0.0, a - b) for a, b in zip(pv_h, ld_h)]
            akku = min(kap, sum(max(0.0, b - a) for a, b in zip(pv_h, ld_h)))   # die Nacht des Haushalts zuerst in den Akku
            wp_el = min(sum(min(pel, s) for s in sur), max(0.0, sum(sur) - akku)) if _wp else 0.0   # OPT_STANDORT_V1: ohne Waermepumpe kein WP-Strom
            frei += min(need_d, wp_el * cop + k_sol * sum(pv_h)); bed += need_d; _tag_l.append((need_d, wp_el * cop + k_sol * sum(pv_h)))
        r = 1.0 if bed < 1.0 else min(1.0, frei / bed)
        _ww = P['waerme_wert_eur_kwh'] + (P['holz_gang_eur'] / 100.0 if PREIS_GETRENNT else 0.0)   # PREIS_GETRENNT_V1: der Gang je ~100 kWh Ladung
        roh = r * (P['einspeisung_eur'] / cop if _wp else 0.0) + (1.0 - r) * (W_HOLZ_ANTEIL * _ww if _hand else P['waerme_wert_eur_kwh'])   # OPT_STANDORT_V1
        v = max(fest, roh) if W_RICHTUNG == 'hoch' else roh
        _wi = {'status': 'OK', 'eur_kwh': round(v, 4), 'roh': round(roh, 4), 'r': round(r, 2), 'tage': len(liste),
                             'bedarf_kwh': round(bed, 1), 'frei_kwh': round(frei, 1), 'cop': round(cop, 2)}
        if _wt: _wi['bedarf_aus'] = 'Temperatur %d/%d Tage' % (_n_t, len(liste))   # WEIT_BEDARF_V1: nur mit Folgetagen im Waermeplan (sonst Feld wie V145)
        if not (_wp and _hand): _wi['ersatz'] = ('Solarthermie' if not _wp else 'Waermepumpe') + (' . Ueberbrueckung' if not _hand else ' . Hand')   # OPT_STANDORT_V1: nur, wo der Standort anders ist als Referenzstandort
        return round(v, 4), _wi
    except Exception as e:
        return fest, {'status': ('FEHLER: %s: %s -- fest %.2f' % (type(e).__name__, e, fest))[:120]}

# ---------------- UEBERBRUECKUNG_PREIS_V1 (20.10.2026): die Ueberbrueckung kostet wie Holz ----------------
# Betreiber 20.10. 08:13: "die traegheit des hauses darf ja eigentlich nur zum ueberbruecken genommen werden nicht zum sparen ... sonst ist
# der estrich ja ganz kalt". Gemessen am Plan 20.10. 08:21: Puffer den ganzen Tag 0, 12,4 kWh Export, WP 0 -- der Optimierer schob den
# Lauf auf morgen ('spaeter guenstiger'), weil Waerme, die das Haus aus seiner Masse nimmt (Plan-Puffer bei 0 abgeschnitten), in der
# Bewertung nichts kostete: WP-Waerme heute hatte dort keinen Wert. Jetzt kostet jede kWh dieses Defizits wie Holz (waerme_wert_eur_kwh,
# sie muss spaeter nachgeheizt werden): WP-Waerme aus PV (Einspeisung/COP, ~0,035 EUR/kWh) ersetzt sie zuerst. Die Regeln (Holz-Zeitpunkt,
# Ueberbrueckung, Tier 2 nur mit freiem Akku) bleiben.

def bewerte(E, out):
    R = out['R']; pr = out['preis']
    netz = sum(R['netz'][i] * pr[i] / 100.0 for i in range(N))
    exp_ = einsp_summe(out.get('einsp'), R['export'])   # EINSPEISE_WERT_V1
    zyk = sum(R['wp_akku']) * P['opt_zyklus_eur_kwh']
    lief = bool(E['sg4'] and E['verdichter'])
    starts = sum(1 for i in range(N) if R['wp_an'][i] and not (R['wp_an'][i - 1] if i else lief))
    holz = sum(R['holz']) * P['waerme_wert_eur_kwh']
    if PREIS_GETRENNT and out.get('holz_ladung'): holz += len(out['holz_ladung'].get('ladungen') or ()) * P['holz_gang_eur']   # PREIS_GETRENNT_V1: der Gang je Ladung
    v_akku = E.get('akku_ende_eur', E['eta'] * (sum(pr) / len(pr)) / 100.0)   # AKKU_WEITSICHT_V1 (ohne: eta x Mittelpreis wie V78)
    ende = (konto_sicht(out)['R']['puffer'][-1] - (out.get('_wsq') or [0.0])[-1]) * E.get('waerme_ende_eur', P['opt_waerme_eur_kwh']) + R['soc'][-1] * v_akku   # WEITSICHT_V1
    auto_off = float(out.get('auto_offen') or 0.0) * (sum(pr) / len(pr)) / 100.0   # V29: offene Ladung = spaeter Netz (Mittelpreis)
    defi = sum(R.get('defizit') or ()) * P['waerme_wert_eur_kwh']   # UEBERBRUECKUNG_PREIS_V1
    return round(netz - exp_ + zyk + starts * stell(E, 'wp_start_eur') + holz - ende + auto_off + defi, 4), starts   # STELLSCHRAUBEN_V1: Startkosten aus dem Regler

def bloecke(w):
    b = []; i = 0
    while i < N:
        if w[i]:
            j = i
            while j < N and w[j]: j += 1
            b.append((i, j)); i = j
        else:
            i += 1
    return b

def kandidaten(w, pv, mn=None):
    c = []; bl = bloecke(w); mn = P['wp_min_lauf_viertel'] if mn is None else mn   # PAAR_KERN_V1 (V117): der Mindestlauf des Paars (ohne Angabe der Code-Wert)
    for k, (s, e) in enumerate(bl):
        for d in (1, 2, 4, 8):
            if s - d >= 0:
                x = list(w); x[s - d:s] = [1] * d; c.append(('frueher %d' % d, x))
            if e + d <= N:
                x = list(w); x[e:e + d] = [1] * d; c.append(('laenger %d' % d, x))
        for d in (1, 2, 4):
            if e - s - d >= mn:
                x = list(w); x[s:s + d] = [0] * d; c.append(('spaeter %d' % d, x))
                x = list(w); x[e - d:e] = [0] * d; c.append(('kuerzer %d' % d, x))
        x = list(w); x[s:e] = [0] * (e - s); c.append(('weg', x))
        if k + 1 < len(bl) and bl[k + 1][0] - e <= 16:
            x = list(w); x[e:bl[k + 1][0]] = [1] * (bl[k + 1][0] - e); c.append(('verbinden', x))
    for i in range(0, N, 2):
        if pv[i] >= P['opt_tag_pv_kwh'] and not w[i]:
            for L in (4, 8):
                if i + L <= N and not any(w[max(0, i - 1):i + L + 1]):
                    x = list(w); x[i:i + L] = [1] * L; c.append(('neu %d' % L, x))
    return c

# ---------------- V11 (23.09.2026): der Grund fuer JETZT sagt, wer entschieden hat ----------------
# Der Optimierer verschiebt Bloecke im ganzen Horizont; im ersten Viertel stand dann "Optimierer: nicht jetzt", auch wenn die
# Regel im selben Zustand ohnehin nicht gestartet haette (Kachel und Z3-Grund logen). Im ersten Viertel sind Regel- und
# Optimierer-Plan im selben Zustand -> der Regel-Grund ist dort exakt. Nur der Text aendert sich, nie wp_an.
def grund_jetzt(basis, best):
    """-> (neuer Grund oder None). Nur wenn der Optimierer im ersten Viertel 'aus' begruendet hat."""
    g = str(best['R']['grund_wp'][0])
    if best['R']['wp_an'][0] or not g.startswith('Optimierer:'):
        return None
    gb = str(basis['R']['grund_wp'][0])
    if basis['R']['wp_an'][0]:
        return 'Optimierer: spaeter guenstiger (die Regel wuerde jetzt starten: %s)' % gb
    return gb

# ---------------- GRUND_POSTEN_V1 (23.10.2026, Div. 304, Betreiber 23.10. O1 c): hinter 'spaeter guenstiger' der groesste Posten ----------------
# Betreiber 15.10.: 'spaeter guenstiger' nicht nachvollziehbar. Die Euro der Bewertung sind fast nie Netzgeld (Nacht-Audit 23.10.: 26 von 311 Laeufen),
# also nicht die Zahl, sondern der Posten, der den Ausschlag gibt -- in Worten und in seiner Einheit (kWh, Starts), nie in Euro. Die Posten sind
# die Summanden von bewerte() (ihre Summe = bewerte vor dem Runden); genommen der mit der groessten Ersparnis des gewaehlten Plans gegen den
# Regelplan, ab 1 ct. Nur der Text im ersten Viertel aendert sich ('[posten menge]' vor der Klammer, klartext() macht die Worte), nie wp_an.
# Mit MITTE waehlt ziel() ueber drei PV-Zukuenfte; die Posten zeigen dann den Plan-PV-Plan (MITTE ist aus).
# Fest seit V101 (SCHALTER_ABBAU_V1 (V101), abgenommen 07.11.: Posten im Grund).
GRUND_POSTEN_MIN_EUR = 0.01
GRUND_POSTEN_GEGEN = 0.5   # ein Gegenposten steht dabei, wenn er mindestens die Haelfte der Ersparnis kostet

def posten(E, out):
    """GRUND_POSTEN_V1 -> {posten: (EUR, Menge)}: die Summanden von bewerte(), Kosten positiv; Menge in der Einheit des Postens."""
    R = out['R']; pr = out['preis']
    lief = bool(E['sg4'] and E['verdichter'])
    starts = sum(1 for i in range(N) if R['wp_an'][i] and not (R['wp_an'][i - 1] if i else lief))
    lad = len((out.get('holz_ladung') or {}).get('ladungen') or ()) if PREIS_GETRENNT and out.get('holz_ladung') else 0
    mp = (sum(pr) / len(pr)) / 100.0
    v_akku = E.get('akku_ende_eur', E['eta'] * mp)   # AKKU_WEITSICHT_V1: wie bewerte()
    we = E.get('waerme_ende_eur', P['opt_waerme_eur_kwh'])
    ao = float(out.get('auto_offen') or 0.0)
    dfz = sum(R.get('defizit') or ()); _pe = konto_sicht(out)['R']['puffer'][-1] - (out.get('_wsq') or [0.0])[-1]   # WW_SCHULD_V1
    return {'netz': (sum(R['netz'][i] * pr[i] / 100.0 for i in range(N)), sum(R['netz'])),
            'export': (-einsp_summe(out.get('einsp'), R['export']), sum(R['export'])),
            'akku_wp': (sum(R['wp_akku']) * P['opt_zyklus_eur_kwh'], sum(R['wp_akku'])),
            'starts': (starts * stell(E, 'wp_start_eur'), starts),
            'holz': (sum(R['holz']) * P['waerme_wert_eur_kwh'], sum(R['holz'])),
            'ladung': (lad * P['holz_gang_eur'], lad),
            'puffer_ende': (-_pe * we, _pe),
            'akku_ende': (-R['soc'][-1] * v_akku, R['soc'][-1]),
            'auto': (ao * mp, ao),
            'defizit': (dfz * P['waerme_wert_eur_kwh'], dfz)}

POSTEN_RICHTUNG = {'netz': -1, 'export': 1, 'akku_wp': -1, 'starts': -1, 'holz': -1, 'ladung': -1, 'puffer_ende': 1, 'akku_ende': 1, 'auto': -1, 'defizit': -1}

def _posten_menge(k, m):
    return ('%d' % round(m)) if k in ('starts', 'ladung') else ('%.1f' % m)

def grund_posten(E, basis, best, g):
    """GRUND_POSTEN_V1 -> g mit '[posten menge] ' bzw. '[posten menge|gegen menge] ' vor der Klammer, wenn g der Aufschub-Grund ist und ein
    Posten >= 1 ct spart; sonst g. Genommen der Posten mit der groessten Ersparnis, dessen Menge sich in der guten Richtung bewegt (nur beim
    Netz darf die Menge 0 sein: billigere Viertel); kostet ein anderer Posten mindestens die Haelfte davon, steht er als Gegenposten dabei
    (Zweitpruefer 23.10.: 'Akku in 48 h voller' kam in 24 von 26 Faellen mit 'Puffer leerer'). Wirft nie."""
    k0 = 'Optimierer: spaeter guenstiger ('
    if not (isinstance(g, str) and g.startswith(k0)):
        return g
    try:
        pb = posten(E, basis); po = posten(E, best)
        sp = sorted(((pb[k][0] - po[k][0], k) for k in POSTEN_RICHTUNG), key=lambda t: (-t[0], t[1]))
        wahl = None
        for d, k in sp:
            if d < GRUND_POSTEN_MIN_EUR:
                break
            m = POSTEN_RICHTUNG[k] * (po[k][1] - pb[k][1])
            if m > 0.0 or k == 'netz':
                wahl = (d, k, max(0.0, m)); break
        if wahl is None:
            return g
        d, k, m = wahl
        tag = '%s %s' % (k, _posten_menge(k, m))
        dg, kg = min(((pb[x][0] - po[x][0], x) for x in POSTEN_RICHTUNG if x != k), key=lambda t: (t[0], t[1]))
        if -dg >= GRUND_POSTEN_GEGEN * d:
            mg = -POSTEN_RICHTUNG[kg] * (po[kg][1] - pb[kg][1])
            if mg > 0.0 or kg == 'netz':   # Menge in der schlechten Richtung (sonst stimmte das Gegenwort nicht)
                tag += '|%s %s' % (kg, _posten_menge(kg, max(0.0, mg)))
        return 'Optimierer: spaeter guenstiger [%s] (' % tag + g[len(k0):]
    except Exception:
        return g

# LAUF_HALTEN_V1 (19.10.2026, Betreiber 16:17: "wegen was sollte die wp jetzt stoppen?"): laeuft die WP und traegt der PV-Ueberschuss
# sie (Regelplan: Tier 1), darf kein Zug sie in diesen Vierteln ausschalten. 16:06 hatte der Optimierer am Budget (600 Bewertungen)
# 'spaeter 2' genommen: Pause 16:00-16:30 bei 2,6 kWh Export, Neustart 16:30 -- ein Start mehr, Ueberschuss ins Netz; 16:21 lief sie
# wieder durch. Wer Tier 1 abschaltet, verschenkt PV bei Platz im Puffer (Ziel: Ueberschuss in Waerme) und taktet ohne technischen Grund.

def lauf_halten_n(E, basis):
    """LAUF_HALTEN_V1 -> Zahl der fuehrenden Viertel, die kein Zug abschalten darf (WP laeuft, Regelplan an mit Tier 1)."""
    if not (E.get('sg4') and E.get('verdichter')):
        return 0
    R = basis['R']; n = 0
    while n < N and R['wp_an'][n] and str(R['grund_wp'][n]).startswith('Tier 1:'):
        n += 1
    return n

# GEDAECHTNIS_V1 (19.10.2026, Betreiber 16:45: "kompromiss ... nicht hart, sondern intelligent mit perspektive"): der Optimierer
# merkt sich den Fahrplan des Vorplans (juengster Plan aus einem frueheren Viertel, hoechstens G_VORPLAN_MIN alt). Hat sich die
# Lage seitdem nicht spuerbar geaendert (PV und Haushalt der naechsten 12 h, Preise, Akku und Puffer jetzt gegen die Erwartung des
# Vorplans), wirft er ihn nur um, wenn ein neuer Plan mindestens G_SCHWELLE_RUHIG besser ist; bei geaenderter Lage gilt wie bisher
# opt_min_gewinn_eur. Gemessen 18./19.10. (SPRUNG_V1): der Fahrplan der naechsten 12 h aenderte sich in 20-40 % der Laeufe um
# >= 30 min, fertig gerechnet genauso oft wie am Budget -- er fing jeden Lauf beim Regelplan neu an. Harte Regeln (pruefe),
# PEAK_OPT und LAUF_HALTEN gelten fuer den Vorplan wie fuer jeden Zug; ist der Vorplan heute schlechter als der Regelplan,
# startet der Optimierer wie bisher beim Regelplan (nie schlechter als die Regel).
G_VORPLAN_MIN = 30          # Vorplan hoechstens 30 min alt (zwei Kettenlaeufe)
G_SCHWELLE_RUHIG = 0.10     # EUR: so viel besser muss ein neuer Plan bei ruhiger Lage sein
G_HORIZONT = 48             # Viertel (12 h) fuer den Lage-Vergleich
G_PV_REL = 0.15; G_PV_ABS = 1.0      # PV 12 h: >= 15 % und >= 1 kWh anders -> Lage geaendert
G_HAUS_ABS = 1.0            # Haushalt 12 h: >= 1 kWh anders
G_PREIS_CT = 1.0            # ein Viertelpreis >= 1 ct anders (neue Tibber-Preise)
G_SOC_KWH = 1.5             # Akku jetzt >= 1,5 kWh neben der Erwartung des Vorplans
G_PUFFER_KWH = 8.0          # Puffer jetzt >= 8 kWh neben der Erwartung des Vorplans

def _rand(kwh, decke):
    """KLEINER_PUFFER_V1: ein Abstand in kWh, gesetzt fuer Puffer ab 50 kWh Decke; ein kleinerer nimmt denselben Anteil (sonst ist ein Puffer mit 10 kWh schon halb leer 'voll'). Rein."""
    return kwh * min(1.0, decke / 50.0) if decke and decke > 0.0 else kwh


def vorplan_lesen(outdir, jetzt, ohne_heizung=False):
    """GEDAECHTNIS_V1 -> der juengste Plan aus einem frueheren Viertel (hoechstens G_VORPLAN_MIN alt) als
    {'stand', 'zeiten' (datetime), 'reihen', 'preis'} oder None. Ein Plan ohne die Werte der Heizung (WAERME_WEG_V1) zaehlt nur fuer einen ebensolchen:
    sonst gaelte seine leere Waerme als Fahrplan, und die Waermepumpe wartete. Wirft nie."""
    try:
        q0 = floor_q(jetzt)
        kand = sorted((x for x in os.listdir(outdir) if x.startswith('plan_') and x.endswith('.json')), reverse=True)
        for x in kand[:8]:
            with open(os.path.join(outdir, x)) as fh:
                d = json.load(fh)
            st = parse_iso(d['stand'])
            if floor_q(st) >= q0:
                continue
            if (q0 - floor_q(st)).total_seconds() > G_VORPLAN_MIN * 60:
                return None
            if (d.get('attr') or {}).get('waerme_weg') and not ohne_heizung:
                continue
            return {'stand': st, 'zeiten': [parse_iso(t) for t in d['zeiten']], 'reihen': d['reihen'], 'preis': d.get('preis_ct'),
                    'akku_blind': (d.get('attr') or {}).get('akku_blind'),   # AKKU_BLIND_V1
                    'holz': (d.get('attr') or {}).get('holz_ladung'),   # HOLZ_HALTEN_V1
                    'urlaub': (d.get('attr') or {}).get('urlaub'),   # URLAUB_ALLE_V1
                    'anhebung': (d.get('attr') or {}).get('wp_anhebung'),   # ANHEBUNG_BLEIBT_V1
                    'lade': ((d.get('attr') or {}).get('netzladen') or {}).get('lade'),   # LADE_GEMESSEN_V1
                    'aufheiz': (d.get('attr') or {}).get('aufheiz'), 'gemeinsam': (d.get('attr') or {}).get('gemeinsam')}   # AUFHEIZ_HALT_V1: was das Aufheizen im Vorplan sagte; RECHENPAKET_V1: seit wann die gemeinsame Rechnung ausfaellt
        return None
    except Exception:
        return None

def gedaechtnis(E, basis):
    """GEDAECHTNIS_V1 -> (w_alt oder None, info). w_alt = der Fahrplan des Vorplans auf die Viertel dieses Plans gelegt
    (Viertel jenseits des Vorplans: Regelplan); info['lage'] 'ruhig' oder 'geaendert: ...', info['schwelle_eur']."""
    vp = E.get('vorplan')
    if not vp:
        return None, {'status': 'kein Vorplan'}
    q = basis['q']; R = basis['R']
    idx = {t: k for k, t in enumerate(vp['zeiten'])}
    if q[0] not in idx:
        return None, {'status': 'Vorplan passt nicht'}
    VR = vp['reihen']
    w = [int(bool(VR['wp_an'][idx[t]])) if t in idx else int(bool(R['wp_an'][i])) for i, t in enumerate(q)]
    gemeinsam = [(i, idx[t]) for i, t in enumerate(q[:G_HORIZONT]) if t in idx]
    grund = []
    spaeter = [(i, idx[t]) for i, t in enumerate(q) if i >= G_HORIZONT and t in idx]   # die Perspektive: PV danach (morgen) zaehlt auch
    for fenster, wort in ((gemeinsam, 'PV 12 h'), (spaeter, 'PV danach')):
        pv_n = sum(R['pv'][i] for i, _ in fenster); pv_a = sum(VR['pv'][k] for _, k in fenster)
        if abs(pv_n - pv_a) >= G_PV_ABS and abs(pv_n - pv_a) >= G_PV_REL * max(pv_a, 0.1):
            grund.append('%s %.1f statt %.1f kWh' % (wort, pv_n, pv_a))
    h_n = sum(R['haushalt'][i] for i, _ in gemeinsam); h_a = sum(VR['haushalt'][k] for _, k in gemeinsam)
    if abs(h_n - h_a) >= G_HAUS_ABS:
        grund.append('Haushalt 12 h %.1f statt %.1f kWh' % (h_n, h_a))
    if vp.get('preis'):
        dp = max((abs(basis['preis'][i] - vp['preis'][k]) for i, k in [(i, idx[t]) for i, t in enumerate(q) if t in idx]), default=0.0)
        if dp >= G_PREIS_CT:
            grund.append('Preise neu (bis %.1f ct)' % dp)
    k0 = idx[q[0]]
    if (E.get('akku_blind') or None) != (vp.get('akku_blind') or None):   # AKKU_BLIND_V1: sonst stuende hier ein Ladestand, den niemand gemessen hat
        grund.append('Ladestand des Akkus %s' % ('fehlt' if E.get('akku_blind') else 'wieder da'))
    elif abs(R['soc'][0] - VR['soc'][k0]) >= G_SOC_KWH:
        grund.append('Akku %.1f statt %.1f kWh' % (R['soc'][0], VR['soc'][k0]))
    if abs(R['puffer'][0] - VR['puffer'][k0]) >= _rand(G_PUFFER_KWH, basis.get('decke')):
        grund.append('Puffer %.0f statt %.0f kWh' % (R['puffer'][0], VR['puffer'][k0]))
    lage = ('geaendert: ' + ', '.join(grund)) if grund else 'ruhig'
    return w, {'status': 'OK', 'vorplan': vp['stand'].strftime('%H:%M'), 'lage': lage[:120],
               'schwelle_eur': P['opt_min_gewinn_eur'] if grund else G_SCHWELLE_RUHIG}

# ---------------- EINGANG_MITSCHNITT_V1 (19.10.2026): die Eingaben jedes scharfen Laufs fuer das Optimierer-Labor ----------------
# Betreiber 17:42: "noch mehr noch intelligenter noch weitsichtiger ... stabilere effiziente ergebnisse". Jede Aenderung am Optimierer wird
# kuenftig auf echten Lagen alt gegen neu in EUR gemessen (~/werkzeug/optlabor.py), nicht auf Attrappen. plane() rechnet nur aus E,
# P, den Schaltern und jetzt (gelesen 19.10.: keine Datei, kein HA im Kern) -> das reicht zum Nachrechnen. Nur mit --apply; wirft nie,
# der Status steht in opt.mitschnitt.
MITSCHNITT_TAGE = 45   # PV_LIVE_V1 (V108): 45 statt 14 Tage (~80 MB) -- Lerner und Optimierer-Nachrechnung brauchen mehr als zwei Wochen

def mitschnitt_namenlos(E):
    """FAHRTEN_BLEIBEN_V1: Autos und Ladepunkte heissen im Mitschnitt N1, N2, ... (derselbe Name ueberall gleich): er geht ins Protokoll zum Weitergeben, und gerechnet wird mit keinem Namen."""
    import re
    n, F, S = {}, ('titel', 'fahrzeug', 'fzg_titel', 'lp_titel'), E.get('speicher') if isinstance(E.get('speicher'), list) else []
    def sammeln(v):
        if isinstance(v, dict):
            for k, x in v.items():
                if k in F and isinstance(x, str) and x: n.setdefault(x, 'N%d' % (len(n) + 1))
                else: sammeln(x)
        elif isinstance(v, (list, tuple)):
            for x in v: sammeln(x)
    def um(v):
        if isinstance(v, dict): return {k: n.get(x, x) if k in F and isinstance(x, str) else um(x) for k, x in v.items()}
        if isinstance(v, (list, tuple)): return type(v)(um(x) for x in v)
        return re.sub(r'(?<!\w)(?:%s)(?!\w)' % '|'.join(re.escape(x) for x in sorted(L, key=len, reverse=True)), lambda m: n[m.group(0)], v) if L and isinstance(v, str) and ' ' in v else v   # und wo er in einem Satz steht
    for v in [E.get(k) for k in ('auto_ladung', 'ladepunkte', '_gem_auto')] + [x.get('ladung') for x in S if isinstance(x, dict)]: sammeln(v)
    L = [x for x in n if len(x) > 2]   # ein Auto namens 'OK' soll keinen Status verderben
    E = dict(E, **{k: um(E[k]) for k in ('auto_ladung', 'ladepunkte', '_gem_auto', 'z5_in') if k in E})
    if S: E['speicher'] = [dict(x, ladung=um(x['ladung'])) if isinstance(x, dict) and 'ladung' in x else x for x in S]
    return E

def mitschnitt(E, jetzt, out, ordner=None):
    """EINGANG_MITSCHNITT_V1 -> Statustext. ~/verteiler/eingang/E_<stempel>.pkl.gz (atomar), Dateien aelter als MITSCHNITT_TAGE weg."""
    try:
        import pickle, gzip
        ordner = ordner or os.path.join(OUTDIR, 'eingang')
        os.makedirs(ordner, exist_ok=True)
        weg = []; E2 = {}
        for k, v in mitschnitt_namenlos(E).items():
            if k in ('_ga_roh', '_ga_signal', '_ga_anpassen', '_ga_fahrten', '_ga_vor', '_ga_aus', '_auto_vorschau', 'evcc_autos', 'spaet_autos', '_evcc_j'): continue   # LADEZIEL_KOSTEN_V1: auch Ladeziele mit Uhrzeit und den Namen des Autos nicht; ohne die Fahrten rechnet vt_15 beim Nachstellen ohnehin nichts. FAHRTEN_BLEIBEN_V1: wann das Haus leer steht, gehoert in keine Datei zum Weitergeben
            try:
                pickle.dumps(v); E2[k] = v
            except Exception:
                weg.append(str(k))
        schalter = {k: v for k, v in globals().items() if k.isupper() and not k.startswith('_') and isinstance(v, (bool, int, float, str))}
        R = out.get('R') or {}
        snap = {'mitschnitt': 'EINGANG_MITSCHNITT_V1', 'version': VERSION, 'jetzt': jetzt, 'E': E2, 'P': dict(P), 'schalter': schalter,
                'weg': weg, 'ergebnis': {'opt': out.get('opt'), 'wp_an': [int(x) for x in (R.get('wp_an') or [])]}}
        ziel = os.path.join(ordner, 'E_%s.pkl.gz' % jetzt.strftime('%Y%m%d_%H%M%S')); tmp = ziel + '.tmp'
        with gzip.open(tmp, 'wb', compresslevel=6) as fh:
            pickle.dump(snap, fh, protocol=4)
        os.replace(tmp, ziel)
        mitschnitt_auto(E, jetzt, ordner)
        grenze = 'E_%s' % (jetzt - dt.timedelta(days=MITSCHNITT_TAGE)).strftime('%Y%m%d_%H%M%S'); n_weg = 0
        for x in os.listdir(ordner):
            if x.startswith('E_') and x.endswith('.pkl.gz') and x < grenze:
                os.remove(os.path.join(ordner, x)); n_weg += 1
        return ('OK %d kB%s%s' % (os.path.getsize(ziel) // 1024, (' . ohne ' + ','.join(weg)) if weg else '', (' . %d alte weg' % n_weg) if n_weg else ''))[:100]
    except Exception as e:
        return ('FEHLER: %s' % e)[:100]

def mitschnitt_auto(E, jetzt, ordner):
    """MIT_APP_V1: evccs Antwort und die gelernten Fahrten zu diesem Plan, fuer basis/mitapp.py. Eigener Ordner eingang/auto: er bleibt am Haus, der Protokoll-Export nimmt ihn nicht (FAHRTEN_BLEIBEN_V1).
    Nur mit angestecktem Auto und wo die App den Rahmen fuer evcc stellt; mensch: die Preisgrenze, die ohne unsere gilt. Wirft nie."""
    try:
        import pickle, gzip
        ziel = os.path.join(ordner, 'auto'); alt = 'A_%s' % (jetzt - dt.timedelta(days=MITSCHNITT_TAGE)).strftime('%Y%m%d_%H%M%S')
        if os.path.isdir(ziel):
            for x in os.listdir(ziel):
                if x.startswith('A_') and x < alt: os.remove(os.path.join(ziel, x))
        if not E.get('_evcc_j'): return
        os.makedirs(ziel, mode=0o700, exist_ok=True)
        pf = os.path.join(ziel, 'A_%s.pkl.gz' % jetzt.strftime('%Y%m%d_%H%M%S'))
        with gzip.open(pf + '.tmp', 'wb', compresslevel=6) as fh: pickle.dump({'evcc': E['_evcc_j'], 'fahrten': E.get('_ga_fahrten') or ({} if lern_aus('alles') else ga_fahrten()), 'mensch': {str(l['nr']): _ga_grenze(l) for l in E.get('evcc_autos') or ()}}, fh, protocol=4)
        os.replace(pf + '.tmp', pf)
    except Exception: pass

# ---------------- PLAN_SCHNELL_V1: jeden Wunsch nur einmal rechnen, Versuche auf mehrere Kerne ----------------
# Die Kandidaten zweier Schritte ueberschneiden sich stark (ein 'neu 4' weit hinten ist in jedem Schritt derselbe Wunsch): je
# optimiere()-Lauf wird jeder Wunsch hoechstens einmal gerechnet (gemerkt: Regelverletzung, EUR, Starts). Die neuen Wuensche eines
# Schritts sind unabhaengig -> eigene Prozesse (fork, ohne pickle der Funktion), Reihenfolge und Auswahl wie bisher (der
# erste mit dem kleinsten Wert gewinnt). Ein Fehler in einem Rechenprozess -> Ausnahme -> optimiere faellt auf die Regel (FEHLER).
# ---------------- MITTE_V1 (19./20.10.2026): jeder Plan gegen drei PV-Zukuenfte ab morgen, Faktoren gelernt ----------------
# Betreiber 18:22 "fuer D gerne die mitte": am Schnitt aller Zukuenfte optimieren. Bisher galt die PV von morgen als so sicher wie die
# von heute -- Aufschieben war gratis (19.10., SUCHE2 'Sonne 11 Uhr': Lauf von heute Mittag auf morgen 14 Uhr, Puffer 80 -> 48 kWh,
# heute Export). Jetzt bewertet der Optimierer jeden Wunsch als Mittel ueber drei gleich gewichtete Zukuenfte: die PV ab morgen
# (Ortsdatum) je Tag x Faktor, heute wie der Plan (PV_HEUTE_V1 misst heute schon mit); WEITSICHT rechnet je Zukunft ihren Endwert.
# Die Faktoren kommen nicht aus einer Konstante, sondern aus dem Lernkern (~/lernen.py, Block pv_band in ~/modell/lernen.json,
# Betreiber 21:44 "mach das so mit 2 und 3"): je Folgetag die Klasse seiner Klarheit k = Tages-PV laut tage / Klarhimmel des Monats,
# je Klasse die Mittel der Drittel von Ist / Plan des Vortags -- ein klarer Tag schmal, ein trueber weit. Gelesen in main
# (pv_band_lesen -> E['pv_band'], damit der Mitschnitt es traegt); ohne gueltiges Band (Status OK, hoechstens LERN_MAX_TAGE alt,
# plausibel) rechnet der Optimierer ohne Zukuenfte wie bisher, Grund in opt.mitte. Harte Regeln (pruefe) gelten weiter auf dem
# Plan-PV, Plan und Anzeige bleiben der Plan-PV-Plan des gewaehlten Wunschs; nur die Rangfolge der Wuensche aendert sich.
# Rueckweg: sed -i 's/^MITTE = True/MITTE = False/' ~/verteiler_teile/v141/vt_02_wasserfall.py
MITTE = False
MITTE_GEWICHTE = (1.0 / 3, 1.0 / 3, 1.0 / 3)
LERN_DATEI = os.path.join(HOME, 'modell', 'lernen.json')
LERN_MAX_TAGE = 8
MITTE_MITTEL_MAX = 1.0      # PV_FAKTOR_V1 gilt auch hier: im Mittel erwarten die Zukuenfte nie mehr PV als der Plan (die Form des Bands bleibt)
MONATSMITTE = (15, 46, 74, 105, 135, 166, 196, 227, 258, 288, 319, 349)   # wie lernen.py
_SZEN = None

def lern_block(name, jetzt, pfad=None, wort=None):
    """LERNEN_V1-Vertrag, fuer jeden Lerner derselbe: Block name aus ~/modell/lernen.json -> (Block oder None, Status). Gilt nur mit
    Status OK und hoechstens LERN_MAX_TAGE alt; den Inhalt prueft der Leser des Blocks (pv_band_lesen). Wirft nie."""
    w = wort or name
    try:
        with open(pfad or LERN_DATEI) as fh:
            m = json.load(fh)
        if name not in m:
            return None, '%s fehlt in lernen.json' % w
        b = m.get(name) or {}
        if b.get('status') != 'OK':
            return None, ('%s %s' % (w, b.get('status')))[:80]
        alter = (jetzt - parse_iso(b['stand'])).total_seconds() / 86400.0
        if alter > LERN_MAX_TAGE:
            return None, '%s %.1f Tage alt (hoechstens %d)' % (w, alter, LERN_MAX_TAGE)
        return b, 'OK'
    except FileNotFoundError:
        return None, 'kein %s (lernen.json fehlt)' % w
    except Exception as e:
        return None, ('FEHLER: %s: %s' % (type(e).__name__, e))[:80]

def pv_band_lesen(jetzt, pfad=None, aus=False):
    """MITTE_V1: das gelernte PV-Band (LERNEN_V1, Block pv_band) -> (Block oder None, Status). Wirft nie. aus (LERN_AUS_V1): das Lernen beim Sonnenstrom ist angehalten."""
    if aus:
        return None, LERN_AUS_TEXT
    b, st = lern_block('pv_band', jetzt, pfad, 'Band')
    if b is None:
        return None, st
    try:
        kl = b.get('klassen') or []; gr = b.get('k_grenzen') or []
        if not kl or len(kl) != len(gr) + 1 or any(len(k.get('faktoren') or []) != 3 for k in kl) or len(b.get('klar_kwh_monat') or []) != 12:
            return None, 'Band unvollstaendig'
        for k in kl:
            f = k['faktoren']
            if not (0.05 <= f[0] <= f[1] <= f[2] <= 3.0):
                return None, 'Band unplausibel %s' % f
        if any(x is None or x <= 0 for x in b['klar_kwh_monat']):
            return None, 'Band ohne Klarhimmel'
        return b, ('OK %s n %s (%s)' % (b.get('methode'), b.get('n'), str(b.get('stand'))[:10]))[:80]
    except Exception as e:
        return None, ('FEHLER: %s: %s' % (type(e).__name__, e))[:80]

def band_klar(band, d):
    """Klarhimmel am Tag d: linear zwischen den Monatsmitten des Bands (wie lernen.py klar_am)."""
    k = band['klar_kwh_monat']; t = d.timetuple().tm_yday
    for m in range(12):
        a, b = MONATSMITTE[m], MONATSMITTE[(m + 1) % 12] + (365 if m == 11 else 0)
        tt = t + (365 if (m == 11 and t < MONATSMITTE[0]) else 0)
        if a <= tt < b:
            return k[m] + (k[(m + 1) % 12] - k[m]) * (tt - a) / float(b - a)
    return k[0]

def band_tage(E, jetzt, band):
    """MITTE_V1 -> {datum_iso: [f_tief, f_mitte, f_hoch]} fuer die Tage ab morgen in tage (Klasse nach k = Tages-PV / Klarhimmel)."""
    heute = jetzt.astimezone(TZ).date().isoformat(); out = {}
    gr = band.get('k_grenzen') or []
    for d, v in sorted((E.get('plan_tage') or {}).items()):
        if d <= heute or not (23 <= len(v or []) <= 25):   # 23/25 Stunden an den Umstelltagen
            continue
        k = sum(float(x) for x in v) / max(0.1, band_klar(band, dt.date.fromisoformat(d)))
        gi = next((i for i, g in enumerate(gr) if k <= g), len(gr))
        f = [float(x) for x in band['klassen'][gi]['faktoren']]; m = sum(f) / len(f)
        out[d] = f if m <= MITTE_MITTEL_MAX else [round(x * MITTE_MITTEL_MAX / m, 4) for x in f]
    return out

def szenario_E(E, jetzt, f):
    """MITTE_V1 -> Kopie von E mit PV x Faktor ab morgen (Ortsdatum > heute): plan_pv_w, plan_pv_w_roh, plan_tage.
    f = Zahl (jeder Tag gleich) oder {datum_iso: Faktor} (fehlt ein Tag: 1,0)."""
    heute = jetzt.astimezone(TZ).date(); h = heute.isoformat()
    fd = (lambda d: f) if not isinstance(f, dict) else (lambda d: f.get(d, 1.0))
    E2 = dict(E)
    for k in ('plan_pv_w', 'plan_pv_w_roh'):
        if E.get(k) is not None:
            E2[k] = []
            for w, z in zip(E[k], E['plan_zeiten']):
                lz = z.astimezone(TZ).date()
                E2[k].append(w * fd(lz.isoformat()) if lz > heute else w)
    if isinstance(E.get('plan_tage'), dict):
        E2['plan_tage'] = {d: ([float(x) * fd(d) for x in v] if d > h else v) for d, v in E['plan_tage'].items()}
    return E2

def mitte_vorbereiten(E, jetzt, basis):
    """MITTE_V1: die Szenarien dieses Laufs nach _SZEN ([(Gewicht, E_s)]) -> info. Wirft nie: Fehler -> ohne Szenarien."""
    global _SZEN
    _SZEN = None
    if not MITTE:
        return {'status': 'aus'}
    try:
        band = E.get('pv_band')
        if not band:
            return {'status': ('aus: %s' % (E.get('pv_band_status') or 'kein Band'))[:80]}
        tage = band_tage(E, jetzt, band)
        if not tage:
            return {'status': 'aus: keine Folgetage in tage'}
        sz = []; ve = []
        for s_, gw in enumerate(MITTE_GEWICHTE):
            Es = szenario_E(E, jetzt, {d: f[s_] for d, f in tage.items()})
            if WEITSICHT:
                Es['waerme_ende_eur'] = weitsicht(Es, basis)[0]; ve.append(Es['waerme_ende_eur'])
            sz.append((gw, Es))
        _SZEN = sz
        erste = sorted(tage)[:2]
        return {'status': 'OK', 'band': E.get('pv_band_status'), 'tage': {d[5:]: tage[d] for d in erste}, 'ende_eur': ve}
    except Exception as e:
        _SZEN = None
        return {'status': ('FEHLER: %s: %s -- ohne Szenarien' % (type(e).__name__, e))[:100]}

def ziel(E, jetzt, o, wunsch):
    """MITTE_V1: die Bewertung, nach der der Optimierer waehlt -> (EUR, Starts). Ohne Szenarien = bewerte(E, o). Mit: Mittel ueber
    die Szenarien (derselbe Wunsch, wunsch None = die Regel); die Starts zaehlt der Plan-PV-Plan o."""
    s_, n_ = bewerte(E, o)
    if not _SZEN:
        return s_, n_
    ev = 0.0
    for gw, Es in _SZEN:
        ev += gw * bewerte(Es, plane(Es, jetzt, wunsch=None if wunsch is None else list(wunsch)))[0]
    return round(ev, 4), n_

_PAR = None

# KERN_SCHNELL_V1 (28.12.2026): Die Haelfte der Wuensche ergibt einen Plan, den es in derselben Suche schon gab: der Wunsch ist nur in Vierteln anders, in denen er nichts bewirkt (Nacht, Decke, Pause, Mindestlauf, kein Strom).
# Zu jedem Ergebnis merkt sich die Suche deshalb, in welchen Vierteln er gewirkt hat (alle Durchgaenge, alle Szenarien). Stimmt ein neuer Wunsch genau dort ueberein, ist der Rechenweg derselbe und das Ergebnis auch.
class _Gefragt:
    """gefragte Viertel (Bits) -> {Wunsch in diesen Vierteln: Ergebnis}, je _Rechner einer (dieselben E und jetzt)"""
    def __init__(self): self.d = {}
    def hol(self, key):
        w = _bits(k for k in range(len(key)) if key[k]) if self.d else 0
        return next((t[w & m] for m, t in self.d.items() if w & m in t), None)
    def merke(self, key, maske, erg): self.d.setdefault(maske, {})[_bits(k for k in range(len(key)) if key[k]) & maske] = erg

def _wunsch_gefragt(E, jetzt, key, merk):
    """-> (Ergebnis von _wunsch_rechnen, gefragte Viertel oder None, wirklich gerechnet?); merk = _Gefragt dieses Prozesses"""
    if not KERN_SCHNELL or _VB is None: return _wunsch_rechnen(E, jetzt, key), None, True
    erg = merk.hol(key)
    if erg is not None: return erg, None, False
    _VB['_gefragt'] = None
    try: erg = _wunsch_rechnen(E, jetzt, key)
    finally: maske = _VB.pop('_gefragt')
    if maske is not None: merk.merke(key, maske, erg)   # None: der Kern lief gar nicht
    return erg, maske, True

def _wunsch_rechnen(E, jetzt, key):
    o = plane(E, jetzt, wunsch=list(key))
    if pruefe(E, o):
        return (True, None, None)
    s_, n_ = ziel(E, jetzt, o, key)   # MITTE_V1 (ohne Szenarien = bewerte)
    return (False, s_, n_)

def _arbeiter(conn):
    """PLAN_SCHNELL_V1: Rechenprozess -- bekommt Listen von Wuenschen, schickt ((verletzt, EUR, Starts), gefragte Viertel, wirklich gerechnet?) je Wunsch zurueck."""
    try:
        E, jetzt = _PAR; merk = _Gefragt()
        while True:
            auftrag = conn.recv()
            if auftrag is None:
                break
            try:
                conn.send(('OK', [_wunsch_gefragt(E, jetzt, k, merk) for k in auftrag]))
            except Exception as e:
                conn.send(('FEHLER', ('%s: %s' % (type(e).__name__, e))[:160]))
    finally:
        conn.close()

class _Rechner:
    """PLAN_SCHNELL_V1: k Rechenprozesse (fork) oder ohne (k <= 1). rechne(keys) -> Ergebnisse in derselben Reihenfolge."""
    def __init__(self, E, jetzt, k):
        global _PAR
        self.E = E; self.jetzt = jetzt; self.k = k; self.p = []; self.merk = _Gefragt(); self.n = 0   # n = so viele Wuensche hat er wirklich gerechnet
        if k > 1:
            import multiprocessing as mp
            _PAR = (E, jetzt)
            ctx = mp.get_context('fork')
            for _ in range(k):
                a, b = ctx.Pipe()
                pr = ctx.Process(target=_arbeiter, args=(b,), daemon=True); pr.start(); b.close()
                self.p.append((pr, a))

    def rechne(self, keys):
        if not self.p or len(keys) < 2:
            res = [_wunsch_gefragt(self.E, self.jetzt, k, self.merk) for k in keys]; self.n += sum(x[2] for x in res); return [x[0] for x in res]
        da = [self.merk.hol(k) for k in keys]   # KERN_SCHNELL_V1: was ein anderer Prozess schon weiss
        if any(x is not None for x in da):
            neu = iter(self.rechne([k for k, x in zip(keys, da) if x is None])); return [next(neu) if x is None else x for x in da]
        teile = [keys[i::len(self.p)] for i in range(len(self.p))]
        for (pr, a), t in zip(self.p, teile):
            a.send(t)
        res = []
        for (pr, a), t in zip(self.p, teile):
            st, r_ = a.recv()
            if st != 'OK':
                raise RuntimeError('Rechenprozess: %s' % r_)
            res.append(r_)
        out = [None] * len(keys)
        for j, r_ in enumerate(res):
            out[j::len(self.p)] = [x[0] for x in r_]
            for k, (erg, maske, neu) in zip(teile[j], r_):
                self.n += neu
                if maske is not None: self.merk.merke(k, maske, erg)
        return out

    def zu(self):
        for pr, a in self.p:
            try: a.send(None)
            except Exception: pass
        for pr, a in self.p:
            pr.join(2)
            if pr.is_alive(): pr.terminate()
            try: a.close()
            except Exception: pass
        self.p = []

def opt_kerne():
    """PLAN_SCHNELL_V1: Zahl der Rechenprozesse (OPT_KERNE, 0 = Kerne der Maschine, hoechstens 4)."""
    if OPT_KERNE:
        return max(1, int(OPT_KERNE))
    try:
        return max(1, min(4, len(os.sched_getaffinity(0))))
    except Exception:
        return max(1, min(4, os.cpu_count() or 1))

# ---------------- SUCHE2_V1 (19.10.2026): breitere Suche nach dem Greedy von heute ----------------
# Betreiber 18:22: "gerne B schon bauen zum einspielen bereit legen". Gemessen 19.10. (40 Testlagen, echter Verteiler-Code): der Greedy
# von heute sieht nur Einzelzuege von einem Startpunkt aus; eine breitere Suche fand in 10 von 40 Lagen >= 2 ct mehr, bis 0,60 EUR
# je 48-h-Plan. Phase 1 ist der Optimierer von heute, unveraendert; sein Ergebnis bleibt, solange nichts nachgerechnet
# >= opt_min_gewinn_eur besser ist -> nie schlechter. Phase 2: steilster Abstieg mit mehr Zuegen (ganze Bloecke verschieben,
# Laufzeit zwischen zwei Bloecken umschichten) von mehreren Startpunkten (Ergebnis Phase 1, Regelplan, 'Sonne', 'leer').
# Phase 3: gestoerte Wiederholung -- vom besten Plan zwei oder drei Zufallszuege, wieder bergab; fester Startwert je Viertel
# (Probe = Live). Dieselben Sperren wie Phase 1 (pruefe, PEAK_OPT, LAUF_HALTEN), GEDAECHTNIS entscheidet danach wie bisher.
# Ein Fehler in Phase 2/3 -> das Ergebnis von Phase 1 (nicht die Regel), Grund in opt.suche2.status.
# Ein: sed -i 's/^SUCHE2 = False/SUCHE2 = True/' ~/verteiler_teile/v72/vt_02_wasserfall.py (Rueckweg umgekehrt)
SUCHE2 = False              # 20.10.: aus, bis das Labor auf echten Lagen zeigt, dass der Gewinn nicht aus dem Endwert kommt (Chronik ABEND_OPT Par. 11)
SUCHE2_MAX_NEU = 1500       # neue Bewertungen in Phase 2/3 -- eine Zahl, damit Probe und Live gleich rechnen
SUCHE2_MAX_NEU_MITTE = 500  # mit MITTE kostet jede Bewertung vier Plaene statt einem
SUCHE2_MAX_S = 34.0         # V160 (vorher 9): schwache Rechner suchen zu Ende; Zeitbremse ab Beginn von optimiere (Sicherheit; im Normalfall endet die Zahl zuerst)
SUCHE2_SONNE_KWH = 0.4      # Startpunkt 'Sonne': an, wo PV - Haushalt >= 0,4 kWh im Viertel (1,6 kW)
SUCHE2_SCHIEBEN = (1, 2, 4, 8, 16)
SUCHE2_UMSCHICHTEN = (1, 2, 4)
SUCHE2_ILS_LEER = 40        # Phase 3 endet nach so vielen Stoessen ohne neue Bewertung (alles schon gesehen)

def zuege2(w, pv, mn=None):
    """SUCHE2_V1 -> [(Name, Wunsch)]: die Zuege von heute + ganze Bloecke verschieben + Laufzeit zwischen zwei Bloecken umschichten."""
    c = list(kandidaten(w, pv, mn)); bl = bloecke(w); mn = P['wp_min_lauf_viertel'] if mn is None else mn   # PAAR_KERN_V1 (V117)
    for (s, e) in bl:
        for d in SUCHE2_SCHIEBEN:
            if s - d >= 0:
                x = list(w); x[s:e] = [0] * (e - s); x[s - d:e - d] = [1] * (e - s); c.append(('schieben -%d' % d, x))
            if e + d <= N:
                x = list(w); x[s:e] = [0] * (e - s); x[s + d:e + d] = [1] * (e - s); c.append(('schieben +%d' % d, x))
    for a_, (s1, e1) in enumerate(bl):
        for b_, (s2, e2) in enumerate(bl):
            if a_ == b_:
                continue
            for d in SUCHE2_UMSCHICHTEN:
                if e1 - s1 - d < mn:
                    continue
                x = list(w); x[e1 - d:e1] = [0] * d
                if e2 + d <= N:
                    y = list(x); y[e2:e2 + d] = [1] * d; c.append(('umschichten %d' % d, y))
                if s2 - d >= 0:
                    y = list(x); y[s2 - d:s2] = [1] * d; c.append(('umschichten %d' % d, y))
    return c

def suche2(E, jetzt, t0, basis, best, sb, nb, sp, nh, gesehen, rechner):
    """SUCHE2_V1 -> (best, sb, nb, info). Phase 2/3 nach dem Greedy von heute. Wirft nie: Fehler -> Ergebnis von Phase 1 unveraendert,
    Grund in info['status']. gesehen (Wunsch -> (verletzt, EUR, Starts)) ist der Speicher von Phase 1 und waechst hier weiter."""
    import random
    info = {'status': 'OK', 'neu': 0, 'ende': 'fertig', 'von': 'Phase 1', 'gewinn_eur': 0.0}
    try:
        if not SUCHE2:
            return best, sb, nb, {'status': 'aus'}
        if rechner is None:
            return best, sb, nb, {'status': 'aus (ohne Rechner)'}
        g = P['opt_min_gewinn_eur']; pv = basis['R']['pv']; zahl = [0]; ende = ['fertig']
        budget = SUCHE2_MAX_NEU_MITTE if _SZEN else SUCHE2_MAX_NEU   # MITTE_V1
        blk = max(8, 4 * max(1, len(rechner.p)))

        def erlaubt(x):
            if sp and any(x[k] for k in sp):   # PEAK_OPT_V1
                return False
            return not (nh and not all(x[k] for k in range(nh)))   # LAUF_HALTEN_V1

        def leer():
            if zahl[0] >= budget:
                ende[0] = 'Zahl'
            elif time.time() - t0 > SUCHE2_MAX_S:
                ende[0] = 'Zeit'
            return ende[0] != 'fertig'

        def rechnen(keys):   # neue Wuensche in Bloecken (Reihenfolge bleibt); -> False, wenn das Budget vorher endet
            neu = []; ns = set()
            for k in keys:
                if k not in gesehen and k not in ns:
                    neu.append(k); ns.add(k)
            for b0 in range(0, len(neu), blk):
                if leer():
                    return False
                st = neu[b0:b0 + min(blk, budget - zahl[0])]
                for k, r_ in zip(st, rechner.rechne(st)):
                    gesehen[k] = r_
                zahl[0] += len(st)
            return True

        def wert(k):
            r_ = gesehen.get(k)
            return None if (r_ is None or r_[0]) else r_[1]

        def real(k):   # der Fahrplan, den die Regeln aus dem Wunsch machen (Ausgangspunkt der naechsten Zuege)
            return list(plane(E, jetzt, wunsch=list(k))['R']['wp_an'])

        def abstieg(w, s, k0):   # steilster Abstieg mit zuege2; -> (Fahrplan, EUR, Wunsch oder k0)
            k_ = k0
            while True:
                kand = [tuple(x) for _, x in zuege2(w, pv, paar(E, 'plan')['min_lauf_viertel']) if erlaubt(x)]
                ganz = rechnen(kand)
                bester = None
                for k in kand:
                    v_ = wert(k)
                    if v_ is not None and v_ <= s - g and (bester is None or v_ < bester[1]):
                        bester = (k, v_)
                if bester is None:
                    return w, s, k_
                k_, s = bester; w = real(k_)
                if not ganz:
                    return w, s, k_

        R0 = basis['R']; starts = []
        for nm, w0 in (('Regel', list(R0['wp_an'])),
                       ('Sonne', [1 if R0['pv'][i] - R0['haushalt'][i] >= SUCHE2_SONNE_KWH else 0 for i in range(N)]),
                       ('leer', [0] * N)):
            for k in sp: w0[k] = 0
            for k in range(nh): w0[k] = 1
            k = tuple(w0)
            if rechnen([k]) and wert(k) is not None:
                starts.append((nm, real(k), wert(k), k))
        bw, bs, bk, von = list(best['R']['wp_an']), sb, None, 'Phase 1'
        w_, s_, k_ = abstieg(bw, bs, None)   # zuerst vom Ergebnis von Phase 1 aus
        if k_ is not None and s_ < bs - 1e-9:
            bw, bs, bk, von = w_, s_, k_, 'Phase 1 + Zuege'
        for nm, w0, s0_, k0 in starts:
            if leer():
                break
            w_, s_, k_ = abstieg(w0, s0_, k0)
            if s_ < bs - 1e-9:
                bw, bs, bk, von = w_, s_, k_, nm
        rnd = random.Random(int(floor_q(jetzt).timestamp())); stoss = 0; ohne_neu = 0
        while not leer() and ohne_neu < SUCHE2_ILS_LEER:   # Phase 3
            x = list(bw)
            for _ in range(2 + rnd.randrange(2)):
                kand = [y for _, y in zuege2(x, pv, paar(E, 'plan')['min_lauf_viertel']) if erlaubt(y)]
                if not kand:
                    break
                x = kand[rnd.randrange(len(kand))]
            k = tuple(x); z0 = zahl[0]
            if not rechnen([k]):
                break
            stoss += 1
            if wert(k) is not None:
                w_, s_, k_ = abstieg(real(k), wert(k), k)
                if s_ <= bs - g:
                    bw, bs, bk, von = w_, s_, k_, 'Stoss %d' % stoss
            ohne_neu = 0 if zahl[0] > z0 else ohne_neu + 1
        info.update({'neu': zahl[0], 'ende': ende[0], 'stoesse': stoss, 'rechenzeit_s': round(time.time() - t0, 2)})
        if bk is None or bs > sb - g:
            info['gewinn_eur'] = round(max(0.0, sb - bs), 4)
            return best, sb, nb, info
        o = plane(E, jetzt, wunsch=list(bk))   # nachrechnen: derselbe Wunsch -> derselbe Plan, keine Regelverletzung
        s_n, n_n = ziel(E, jetzt, o, bk)
        if pruefe(E, o) or abs(s_n - bs) > 1e-6:
            info['status'] = ('FEHLER: Nachrechnung %.4f statt %.4f EUR -- Phase 1 bleibt' % (s_n, bs))[:120]
            return best, sb, nb, info
        info.update({'von': von, 'gewinn_eur': round(sb - s_n, 4)})
        return o, s_n, n_n, info
    except Exception as e:
        info['status'] = ('FEHLER: %s: %s -- Phase 1 bleibt' % (type(e).__name__, e))[:120]
        return best, sb, nb, info

# ---------------- SUCHE_KNAPP_V1 (V166, 23.12.2026): reicht das Budget nicht, kommt das Gute zuerst ----------------
# Jede Runde rechnet erst alle Zuege (an fremden Haeusern mit Puffer oft 150 bis 300) und nimmt den besten; bis kein Zug mehr hilft, sind es zwei bis fuenf Runden. Auf einem Raspberry Pi oder Home Assistant
# Green reicht opt_max_s nicht einmal fuer eine, und was hinten in der Liste steht (Laeufe von morgen), kam nie dran. Jetzt schaetzt die erste Runde, wie viele Zuege noch gehen (Zeit und opt_max_bewertungen).
# Reicht das nicht fuer SUCHE_KNAPP_RUNDEN volle Runden (spaeter: nicht fuer diese eine), rechnet sie grob vor fein (suche_rang) und nimmt eine gute Verbesserung sofort. Gemessen an 60 Zufallshaeusern,
# je Plan im Mittel gegen die volle alte Suche: 600 Bewertungen 0,18 EUR besser; 300: 0,14 besser (vorher 0,14 schlechter); 150: 0,02 besser (vorher 0,28 schlechter); 100: 0,05 schlechter (vorher 0,30).
# Reicht es fuer so viele Runden, ist der Plan Zahl fuer Zahl der von vorher, nur die Reihenfolge des Rechnens nicht. Sonst kann er auch dort anders sein, wo die alte Suche noch fertig wurde (selten schlechter,
# hoechstens 0,15 EUR). opt['schnell']['knapp'] = ab welcher Runde; SUCHE_KNAPP_FEST gibt sie beim Nachspielen vor.
SUCHE_KNAPP = True          # Rueckweg: SUCHE_KNAPP = False
SUCHE_KNAPP_RUNDEN = 4      # mit 600 Bewertungen ab 150 Zuegen je Runde (Referenzstandort im Winter um 50); zwischen 117 und 150 bringt es nichts
SUCHE_KNAPP_AB = 32         # so viele Zuege sieht eine Runde mindestens (16, 24, 32, 48, 64 gemessen)
SUCHE_KNAPP_EUR = 0.05      # ab so viel Gewinn endet die Runde vorzeitig (0,02 bis 0,10 gleich gut)
SUCHE_KNAPP_FEST = None     # nur zum Nachspielen: ab dieser Runde knapp, 0 = nie; None = messen

def suche_rang(w, name, x):
    """SUCHE_KNAPP_V1: grob vor fein -> kleinere Zahl zuerst. Ganze Bloecke und Schritte von vier Vierteln, neue Laeufe alle zwei Stunden; dann halb so weit; dann der Rest. Rein."""
    a = name.split()
    if a[0] == 'neu':
        p = next(k for k in range(len(w)) if x[k] != w[k])
        return (0 if p % 8 == 0 else 1 if p % 4 == 0 else 2) + (0.0 if a[1] == '8' else 0.5)
    return 0.0 if len(a) < 2 else {'4': 0.0, '2': 1.0, '8': 1.5}.get(a[1], 2.0)

def optimiere(E, jetzt):
    """-> out (Plan) mit out['opt'] = Bericht. Wirft nie: jede Ausnahme -> die Regel (V7-Weg) mit status FEHLER."""
    global _VB, _SZEN
    t0 = time.time()
    _VB = {}   # PLAN_SCHNELL_V1
    _SZEN = None   # MITTE_V1: je Lauf neu
    try:
        o = _optimiere(E, jetzt, t0)
        hm_ = E.pop('_holz_mit', None)   # HOLZ_KAM_NICHT_V1 (nicht im Mitschnitt: es ist ein ganzer Plan)
        if hm_ and o.get('holz_ladung'): teil('holz_kam', lambda: holz_ansage(o, *hm_))
        if E.get('_holz_spaeter') is not None and o.get('holz_ladung'): o['holz_ladung']['spaeter_seit'] = iso(E['_holz_spaeter'])   # HOLZ_HALTEN_V1: der naechste Plan zaehlt weiter
        return o
    finally:
        _VB = None; _SZEN = None

def _optimiere(E, jetzt, t0):
    for k_ in ('holz_halten', 'holz_lauf', 'holz_ohne', '_holz_mit', '_waermeplan', '_waermeplaner_info'): E.pop(k_, None)
    def ohne_():   # TEIL_FEHLT_V1: der Plan ohne die Ansage
        for k_ in ('holz_halten', 'holz_lauf'): E.pop(k_, None)
        return frei_, None
    frei_ = plane(E, jetzt); basis, E['_holz_spaeter'] = teil('ansage', lambda: plan_mit_ansage(E, frei_, jetzt), ohne_)   # HOLZ_HALTEN_V1
    m_ = teil('holz_kam', lambda: holz_kam_nicht(E, basis, jetzt))   # HOLZ_KAM_NICHT_V1
    if m_ is not None: E['_holz_mit'] = (basis, m_)
    if m_ is not None and m_.get('bis'): E['holz_ohne'] = True; E.pop('holz_halten', None); E.pop('holz_lauf', None); basis = plane(E, jetzt)
    rechner = None; schnell = {}; max_s = plan_suche_s(P['opt_max_s'])   # PLAN_FRIST_V1
    try:
        w_ende, w_info = weitsicht(E, basis)   # WEITSICHT_V1: vor jeder Bewertung (die Rechenprozesse erben E beim Start)
        if WEITSICHT:
            E['waerme_ende_eur'] = w_ende
        else:
            E.pop('waerme_ende_eur', None)
        a_ende, a_info = akku_weitsicht(E, basis)   # AKKU_WEITSICHT_V1: vor jeder Bewertung (die Rechenprozesse erben E)
        if a_info.get('status') == 'OK':
            E['akku_ende_eur'] = a_ende
        else:
            E.pop('akku_ende_eur', None)
        E['_weit_info'] = w_info; neu_ = waermeplaner_plan(E, jetzt, basis)   # WAERMEPLANER_V1 (vt_17)
        if neu_ is not None:
            _gj = grund_jetzt(basis, neu_)
            if _gj is not None: neu_['R']['grund_wp'][0] = grund_posten(E, basis, neu_, _gj)
            neu_['peak'] = basis.get('peak'); neu_['opt'] = {'status': 'OK', 'waermeplaner': E['_waermeplaner_info'], 'zuege': [], 'bewertungen': 0, 'gewinn_eur': 0.0, 'ende': 'Waermeplaner', 'rechenzeit_s': round(time.time() - t0, 2),
                           'weitsicht': w_info, 'akku_weitsicht': a_info}
            neu_['rechenzeit_s'] = round(time.time() - t0, 3); return neu_
        m_info = mitte_vorbereiten(E, jetzt, basis)   # MITTE_V1: vor dem ersten Rechenprozess (fork erbt _SZEN)
        nh = lauf_halten_n(E, basis); n_lh = 0   # LAUF_HALTEN_V1
        s0, n0 = ziel(E, jetzt, basis, None)
        best, sb, nb = basis, s0, n0
        sp = peak_sperre(basis) if (PEAK_AN and PEAK_OPT) else []   # PEAK_OPT_V1: nie vor die Spitze, die die Regel gewaehlt hat
        n_sp = 0
        w = list(basis['R']['wp_an']); zuege = []; n_eval = 0; grund_stop = 'kein Zug bringt >= %.2f EUR' % P['opt_min_gewinn_eur']
        _steuerbar = paar(E, 'plan')['im_kern']   # OPT_STANDORT_V1: der einzige steuerbare Lauf des Kerns ist das Paar plan (ohne ihn kein Vorplan, kein Zug)
        if not _steuerbar:
            grund_stop = 'kein steuerbarer Lauf (keine Waermepumpe im Kern)'
        galt = None; w_alt, ginfo = gedaechtnis(E, basis)   # GEDAECHTNIS_V1
        if w_alt is not None and _steuerbar:   # OPT_STANDORT_V1
            if w_alt == list(basis['R']['wp_an']):
                galt = (basis, s0, n0); ginfo['start'] = 'Vorplan = Regelplan'
            elif sp and any(w_alt[k] and not basis['R']['wp_an'][k] for k in sp):   # PEAK_OPT_V2: was die Regel dort selbst laufen laesst, hat auch der Vorplan von ihr
                ginfo['start'] = 'Vorplan vor der Spitze (PEAK_OPT)'
            elif nh and not all(w_alt[k] for k in range(nh)):
                ginfo['start'] = 'Vorplan schaltet die laufende WP ab (LAUF_HALTEN)'
            else:
                for k in sp: w_alt[k] = 0   # PEAK_OPT_V2
                o_alt = plane(E, jetzt, wunsch=w_alt); n_eval += 1
                if pruefe(E, o_alt):
                    ginfo['start'] = 'Vorplan verletzt heute eine Regel'
                else:
                    s_alt, n_alt = ziel(E, jetzt, o_alt, w_alt)
                    if s_alt <= s0:
                        galt = (o_alt, s_alt, n_alt); best, sb, nb = o_alt, s_alt, n_alt; w = list(o_alt['R']['wp_an']); ginfo['start'] = 'Vorplan'
                    else:
                        ginfo['start'] = 'Vorplan heute %.2f EUR schlechter als die Regel' % (s_alt - s0)
            if galt is not None: ginfo['alt_eur'] = galt[1]
        gesehen = {}   # PLAN_SCHNELL_V1: Wunsch -> (verletzt, EUR, Starts), je Lauf
        if galt is not None and galt[0] is not basis and w_alt is not None:
            gesehen[tuple(w_alt)] = (False, galt[1], galt[2])
        runde = 0; knapp = False; je_s = None; zeit_r = 0.0; n_r = 0; _t1 = None; feste = SUCHE_KNAPP_FEST   # SUCHE_KNAPP_V1: je_s = Sekunden je Bewertung: anfangs nach dem schnellsten Stueck (ein Stocken des Rechners zaehlt nicht), danach im Mittel der Runde davor
        while _steuerbar:   # OPT_STANDORT_V1
            if rechner is None:
                rechner = _Rechner(E, jetzt, opt_kerne()); schnell = {'kerne': max(1, len(rechner.p)), 'wiederholt': 0}
            kand = kandidaten(w, basis['R']['pv'], paar(E, 'plan')['min_lauf_viertel'])   # PAAR_KERN_V1 (V117)
            runde += 1; liste = []; neu = []; neu_s = set()
            w_sp = [k for k in sp if w[k]]   # PEAK_OPT_V2: hier laeuft sie in der Wartezeit vor der Spitze, weil die Regel es will (Lauf aus dem Netz). Kein Zug wuenscht das -- sonst fielen von da an alle Zuege weg, und die Suche war am Ende
            for name, x in kand:
                rg = suche_rang(w, name, x)
                for k in w_sp: x[k] = 0
                if sp and any(x[k] for k in sp):   # PEAK_OPT_V1
                    n_sp += 1
                    continue
                if nh and not all(x[k] for k in range(nh)):   # LAUF_HALTEN_V1
                    n_lh += 1
                    continue
                key = tuple(x)
                if key in gesehen or key in neu_s:
                    schnell['wiederholt'] += 1
                else:
                    neu.append((rg, key)); neu_s.add(key)
                liste.append((name, key))
            rest = P['opt_max_bewertungen'] - n_eval
            if n_r: je_s = zeit_r / n_r; zeit_r = 0.0; n_r = 0
            noetig = (SUCHE_KNAPP_RUNDEN if runde == 1 else 1) * len(neu)   # SUCHE_KNAPP_V1: so viele Zuege, gegen so viele, wie noch gehen
            zeit_knapp = lambda: je_s is not None and max_s - (time.time() - t0) < je_s * noetig
            if SUCHE_KNAPP:
                if not knapp: knapp = runde >= feste > 0 if feste is not None else rest < noetig or zeit_knapp()
                zahl_knapp = knapp
                neu.sort(key=lambda z_: z_[0])   # nur die Reihenfolge des Rechnens; gewaehlt wird unten in der Reihenfolge der Liste
            voll = len(neu) > rest; neu = [key for _rg, key in neu[:max(0, rest)]]
            blk = max(8, 4 * schnell['kerne']); _n0 = rechner.n
            for b0 in range(0, len(neu), blk):
                if time.time() - t0 > max_s:
                    voll = True
                    break
                stueck = neu[b0:b0 + blk]; _rn = rechner.n; _tb = time.time()
                for key, r_ in zip(stueck, rechner.rechne(stueck)):
                    gesehen[key] = r_
                n_eval += len(stueck); _tb = time.time() - _tb; zeit_r += _tb; n_r += len(stueck)
                if SUCHE_KNAPP and feste is None and runde == 1 and b0 < SUCHE_KNAPP_AB:   # erst jetzt ist bekannt, wie schnell dieser Rechner ist
                    if KERN_SCHNELL:   # bekannte Wuensche kosten nichts und sagen nichts ueber den Rechner: Sekunden je gerechnetem Wunsch im schnellsten Stueck (_t1) mal dem Anteil, der zu rechnen war
                        if rechner.n > _rn: _tb /= rechner.n - _rn; _t1 = _tb if _t1 is None else min(_t1, _tb)
                        if _t1 is not None: je_s = _t1 * (rechner.n - _n0) / n_r
                    else: _tb /= len(stueck); je_s = _tb if je_s is None else min(je_s, _tb)
                    knapp = zahl_knapp or zeit_knapp()
                if knapp and b0 + blk >= SUCHE_KNAPP_AB:
                    schnell.setdefault('knapp', runde)
                    if any(not gesehen[k_][0] and gesehen[k_][1] <= sb - max(SUCHE_KNAPP_EUR, P['opt_min_gewinn_eur']) for k_ in neu[:b0 + blk]):
                        break
            bester = None
            for name, key in liste:
                if key not in gesehen:
                    continue   # SUCHE_KNAPP_V1: gerechnet wird nicht mehr der Reihe nach
                v_, s, n = gesehen[key]
                if v_:
                    continue
                if s <= sb - P['opt_min_gewinn_eur'] and (bester is None or s < bester[1]):
                    bester = (key, s, n, name)
            if bester is None:
                if voll or n_eval >= P['opt_max_bewertungen'] or time.time() - t0 > max_s:
                    grund_stop = 'Budget erreicht (%d Bewertungen, %.1f s)' % (n_eval, time.time() - t0)
                break
            key, sb, nb, name = bester; best = plane(E, jetzt, wunsch=list(key)); zuege.append(name); w = list(best['R']['wp_an'])
        s2info = None
        if SUCHE2:   # SUCHE2_V1: Phase 2/3; wirft nie, ein Fehler laesst das Ergebnis von Phase 1 stehen
            best, sb, nb, s2info = suche2(E, jetzt, t0, basis, best, sb, nb, sp, nh, gesehen, rechner)
            if s2info.get('von', 'Phase 1') != 'Phase 1':
                zuege.append('Suche 2: %s' % s2info['von'])
        if galt is not None:   # GEDAECHTNIS_V1: bei ruhiger Lage bleibt der Vorplan, solange der neue nicht deutlich besser ist
            _gd = round(galt[1] - sb, 4); ginfo['neu_besser_eur'] = _gd
            ginfo['behalten'] = best is not galt[0] and _gd < ginfo['schwelle_eur']
            if ginfo['behalten']:
                best, sb, nb = galt; zuege.append('Vorplan behalten (neu nur %.2f EUR besser)' % _gd)
        _gj = grund_jetzt(basis, best)   # V11
        if _gj is not None: _gj = grund_posten(E, basis, best, _gj)   # GRUND_POSTEN_V1
        best['peak'] = basis.get('peak')   # WP_PEAK_V1: die Aussage kommt aus dem Regelplan
        if _gj is not None: best['R']['grund_wp'][0] = _gj
        for k in sp:   # PEAK_OPT_V1: in der Wartezeit sagt der Plan, worauf er wartet (Zeitstrahl, Kachel), nicht 'Optimierer: nicht jetzt'
            if (not best['R']['wp_an'][k]) and str(best['R']['grund_wp'][k]).startswith('Optimierer:') and str(basis['R']['grund_wp'][k]).startswith('Peak:'):
                best['R']['grund_wp'][k] = basis['R']['grund_wp'][k]
        best['opt'] = {'status': 'OK', 'regel_eur': s0, 'opt_eur': sb, 'gewinn_eur': round(s0 - sb, 2), 'zuege': zuege[:12],
                       'bewertungen': n_eval, 'starts_regel': n0, 'starts_opt': nb, 'ende': grund_stop,
                       'rechenzeit_s': round(time.time() - t0, 2), 'peak_sperre': len(sp), 'peak_verworfen': n_sp,
                       'lauf_halten': nh, 'lauf_verworfen': n_lh, 'gedaechtnis': ginfo}
        best['opt']['schnell'] = schnell   # PLAN_SCHNELL_V1: Kerne, gesparte Wiederholungen
        if s2info is not None: best['opt']['suche2'] = s2info   # SUCHE2_V1
        if WEITSICHT: best['opt']['weitsicht'] = w_info   # WEITSICHT_V1
        best['opt']['akku_weitsicht'] = a_info   # AKKU_WEITSICHT_V1
        best['opt']['waermeplaner'] = E.get('_waermeplaner_info')   # WAERMEPLANER_V1
        if MITTE: best['opt']['mitte'] = m_info   # MITTE_V1
        best['rechenzeit_s'] = round(time.time() - t0, 3)
        return best
    except Exception as e:
        basis['opt'] = {'status': ('FEHLER: %s' % e)[:160], 'regel_eur': None, 'opt_eur': None, 'gewinn_eur': 0.0, 'zuege': [],
                        'bewertungen': 0, 'rechenzeit_s': round(time.time() - t0, 2)}
        return basis
    finally:
        if rechner is not None: rechner.zu()   # PLAN_SCHNELL_V1: Rechenprozesse beenden, auch bei Ausnahme



# ---------------- ESTRICH_SPEICHER_V1 (29.10.2026, V82) ----------------
# Der Estrich als Speicher (Betreiber 29.10.: 'b' -- auch ausserhalb vom Urlaub, 'mit perspektive, ob diese dort gespeicherte waerme nen mehrwert
#   hat'; 18:21: laengere WP-Laufzeit vor dem Puffer-Deckel, besserer COP, weil der Puffer durch den Estrich quasi groesser wird).
# estrich_lage(E, out) -> (an, delta, text). Rein, wirft nie. Ausloeser: der Plan sieht in den naechsten ESTRICH_VORLAUF_Q Vierteln (jetzt) Einspeisung
#   (Fenster: der ganze Ueberschuss bis zu seinem Ende, Luecken bis 2 Viertel), davon Viertel, in denen die WP steht (satt oder an der
#   Schranke -- zieht das Haus mehr aus dem Puffer, laeuft sie laenger), der Heizkreis hat im Fenster Bedarf, das Haus liegt unter der
#   Obergrenze - 0,2 K. Waerme in den Estrich: ESTRICH_KW x Fensterdauer, hoechstens die Einspeisung bei stehender WP x COP. Wert: diese Waerme x exp(-dt / tau) x Preis der
#   ersten Waerme danach, die etwas kostet -- Holz (waerme_wert_eur_kwh + holz_gang_eur / 100, wie die Weitsicht), WP aus dem Netz
#   (Preis / COP), sonst das Horizontende (waerme_ende_eur wie der Plan); kommt vorher wieder Einspeisung bei vollem Puffer (Decke - 5 kWh), ist sie
#   nichts wert. Dazu der COP-Posten: der Puffer bleibt um Waerme / 4,64 K kuehler, der WP-Strom des Fensters braucht ESTRICH_COP_JE_K je K
#   weniger (der dann eingespeist wird). Kosten: Waerme / COP x Einspeisung. an, wenn Wert - Kosten >= ESTRICH_MIN_EUR.
#   Kein 'an', wenn im Fenster Netz fuer die WP geplant ist ('Holz aus bis', 'Urlaub bis'; R['wp_netz'] gibt es nur dann).
#   Text (< 100 Zeichen, Leser urlaub.yaml): 'an +<delta> bis HH:MM . ...' bzw. 'aus: <grund>'. Der Plan selbst rechnet ohne die Anhebung
#   (die Bilanz fuehrt der Dreiklang nach). Im Urlaub (abgesenkt) hebt urlaub.yaml nicht an, bis der Waechter die Anhebung kennt.
#   Rueckweg: sed -i 's/^ESTRICH = True/ESTRICH = False/' ~/verteiler_teile/v141/vt_02_wasserfall.py (Text 'aus: ESTRICH = False', urlaub.yaml nimmt zurueck)
ESTRICH = True
# URLAUB_ESTRICH_V1 (31.10.2026, V85, Betreiber 31.10. 14:56 'ja A - bitte aber jetzt einbauen'): die Anhebung auch im Urlaub (abgesenkt).
#   Gemessen in einer Urlaubswoche: Hauspumpe aus, Wohnhaus 22,4 -> 18,2 C (tau ~300-370 h), der Puffer stand fast die ganze Woche auf 126-142 kWh,
#   die WP machte aus PV +174 kWh; das Vorheizen holte in 16 h nur 1,1 K zurueck (~80-110 kWh Speicher je K im Haus). Im Urlaub zaehlt fuer
#   die Bedarfs-Pruefung der Bedarf ohne Absenkung (die Pumpe laeuft, sobald urlaub.yaml anhebt), und die EUR-Schwelle entfaellt: der
#   Ueberschuss bei stehender WP wuerde sonst eingespeist, das Haus soll bei der Ankunft warm sein. Alle uebrigen Bedingungen bleiben
#   (Einspeisung jetzt, WP steht im Fenster, Haus unter der Grenze, kein Netz fuer die WP). urlaub.yaml hebt abgesenkt auf den Wunsch vor
#   dem Urlaub + d an und schreibt am Fensterende -100 zurueck. Rueckweg: sed -i 's/^URLAUB_ESTRICH = True/URLAUB_ESTRICH = False/'
#   ~/verteiler_teile/v85/vt_02_wasserfall.py (im Urlaub wieder 'aus: Heizkreis ohne Bedarf', urlaub.yaml hebt dann nicht an).
URLAUB_ESTRICH = True
# AUFHEIZ_V1 (31.10.2026, V87, Betreiber 31.10. 20:53): liegt das Haus (raum_c) AUFHEIZ_START_K unter normal (Estrich-Obergrenze -
#   AUFHEIZ_NORMAL_ABSTAND_K), 'an +60' -- angehoben bleibt es bis normal - AUFHEIZ_STOPP_K (die laufende Anhebung aus urlaub.yaml,
#   E['estrich_hub'] >= 60). Nur mit Bedarf im Heizkreis, nicht abgesenkt (Urlaub), ohne Netz fuer die WP, ohne Holz/Defizit im Plan und
#   wenn der Plan-Puffer abzueglich AUFHEIZ_KW ueber AUFHEIZ_H in jedem Viertel ueber der Holz-Grenze bleibt. Der Plan rechnet ohne die
#   Anhebung (wie ESTRICH_SPEICHER_V1). Laeuft schon eine Anhebung +40, aendert urlaub.yaml sie bis zum Fensterende nicht.
#   Rueckweg: sed -i 's/^AUFHEIZ = True/AUFHEIZ = False/' ~/verteiler_teile/v141/vt_02_wasserfall.py
AUFHEIZ = True
# AUFHEIZ_V2 (01.11.2026, V88, Messung und Gruende bei AUFHEIZ2_KW in vt_01): Mehrabnahme AUFHEIZ2_KW statt AUFHEIZ_KW; die Grenze im
#   4-h-Fenster beim angehobenen Soll (Schieber-Basis + AUFHEIZ_DELTA, HOLZ_D_V2, gedaempfte Aussentemperatur); live: Puffer oben muss
#   das angehobene Soll + Reserve tragen -- das Soll aus dem Mischer-Soll der ETA plus 0,0725 K je fehlendem Schieber-%, ohne Live-Soll
#   aus der Kurve; zum Anfangen AUFHEIZ2_START_K mehr. Ohne E['kurve'] oder ohne Puffer oben -> aus.
#   Rueckweg: sed -i 's/^AUFHEIZ_V2 = True/AUFHEIZ_V2 = False/' ~/verteiler_teile/v141/vt_02_wasserfall.py (wie V87)
AUFHEIZ_V2 = True
# AUFHEIZ_V3 (04.11.2026, V94, Messung und Gruende bei AUFHEIZ3_START_K in vt_01): das Haus = Mittel aller Raeume (Abluft, lese_haus_mittel),
#   normal = der Regler input_number.haus_mittel_normal_c (wie der Waermeplan); an unter normal - 0,5 K, angehoben bis normal; das EG bleibt
#   die Obergrenze (estrich_max_c - 0,2 K); Abluft oder Regler unlesbar -> aus. Alles nach der Raum-Pruefung bleibt V2 (Puffer oben, 5 kW, 4 h).
#   Rueckweg: sed -i 's/^AUFHEIZ_V3 = True/AUFHEIZ_V3 = False/' ~/verteiler_teile/v141/vt_02_wasserfall.py (dann EG gegen Estrich-Grenze - 1 K wie V93)
AUFHEIZ_V3 = True
# ESTRICH_WP_V1 (31.10.2026, V87): 'an +40' auch, solange die WP laeuft (jetzt oder im naechsten Viertel, bis zum Ende ihres Laufs, Luecken bis
#   1 Viertel) -- das Haus zieht dann mehr, der Puffer bleibt kuehler, die WP macht mehr Waerme je kWh und laeuft laenger vor dem Deckel. Nur mit
#   Bedarf, unter der Obergrenze - 0,2 K, nicht abgesenkt, ohne Netz fuer die WP. Ein 'an' aus dem Ueberschuss (V82) geht vor.
#   Rueckweg: sed -i 's/^ESTRICH_WP = True/ESTRICH_WP = False/' ~/verteiler_teile/v141/vt_02_wasserfall.py
ESTRICH_WP = True
# AUFHEIZ_HALT_V1 (08.11.2026, V100, Div. 341): eine laufende Anhebung haelt ueber zwei Stolpersteine, gemessen 06./07.11.:
#   (1) Um 03:06 (Start des Hausfensters 03:00) sagt der Waermeplan fuer die laufende Stunde Bedarf 0 (02:51 und 03:21: 1,2 kWh je Viertel) --
#       die Pruefung 'Heizkreis ohne Bedarf' ueber die ersten vier Viertel schaltete die Anhebung je 15 min ab (urlaub.yaml 03:10 aus, 03:25 an,
#       Schieber 100 -> 40 -> 100). Jetzt: laeuft die Anhebung schon, gilt 'ohne Bedarf' erst, wenn das ganze Aufheiz-Fenster (AUFHEIZ_H) keinen
#       Bedarf hat; zum Anfangen bleiben es die ersten vier Viertel.
#   (2) 06.11. 07:03 und 08:02 HA-Neustart: urlaub.yaml setzte die Anhebung zurueck (Plan kurz weg), aufheiz_aktiv() las danach Hub 0 und
#       nahm die Startgrenze normal - 0,5 (20,9 C) statt normal (21,4 C) -- um 08:04 aus bei 21,0 C. Jetzt zaehlt auch der Vorplan (juengster
#       Plan aus einem frueheren Viertel, <= 30 min) mit 'aufheiz' = 'an ...' als laufende Anhebung.
#   Rueckweg: sed -i 's/^AUFHEIZ_HALT = True/AUFHEIZ_HALT = False/' ~/verteiler_teile/v141/vt_02_wasserfall.py (wie V99)
AUFHEIZ_HALT = True

def aufheiz_laeuft(E):
    """AUFHEIZ_HALT_V1: laeuft die Anhebung? = aufheiz_aktiv(E) (Hub in HA) oder der Vorplan sagte 'an' -- dieser nur mit der Spur eines
    Neustarts (Hub 0) und unter Basis 60 (Zweitpruefer b0811b K1: eine laufende +40 oder eine Basis ab 60 hat bewusst keine Hysterese, F7
    b0111b). Schalter aus -> aufheiz_aktiv(E)."""
    if aufheiz_aktiv(E):
        return True
    if not AUFHEIZ_HALT or not str((E.get('vorplan') or {}).get('aufheiz') or '').startswith('an'):
        return False
    b = E.get('estrich_basis')
    return (abs(float(E.get('estrich_hub') or 0.0)) < 1e-6 and b is not None and b > URLAUB_SCHIEBER + 1e-6
            and 100.0 - b > ESTRICH_DELTA + 1e-6)

def aufheiz_aktiv(E):
    """AUFHEIZ_V1: laeuft die Anhebung +60 (urlaub.yaml estrich_ziel - estrich_basis)? AUFHEIZ_V2 (Zweitpruefer b0111b F7): auch bei der Deckelung
    auf 100 (Basis > 40 -> Hub 100 - Basis), nie die Urlaub-Anhebung (Basis -100) und nie eine +40 (Gegenpruefung F7: ab Basis 60 enden +40 und +60
    beide bei 100 -- dort ist die Anhebung keine Aufheiz-Anhebung, das Aufheizen verliert nur seine Hysterese)."""
    hub = float(E.get('estrich_hub') or 0.0); b = E.get('estrich_basis')
    if AUFHEIZ_V2 and b is not None:
        return b > URLAUB_SCHIEBER + 1e-6 and hub > ESTRICH_DELTA + 1e-6 and hub >= min(float(AUFHEIZ_DELTA), 100.0 - b) - 1e-6
    return hub >= AUFHEIZ_DELTA - 1e-6

def aufheiz_lage(E, out):
    """AUFHEIZ_V1 -> (an, delta, text). Rein, wirft nie."""
    try:
        R = out['R']; q = out['q']
        mx = E.get('estrich_max_c', ESTRICH_RAUM_MAX_C); rc = E.get('raum_c')
        if AUFHEIZ_V3:   # AUFHEIZ_V3 (V94): Hausmittel gegen den Regler, das EG nur als Obergrenze
            hm = E.get('haus_mittel_c'); normal = E.get('haus_normal_c')
            if hm is None and HAUS_MITTEL_EID is None:   # OHNE_ABLUFT_V1 (V161)
                return False, 0, ('aus: %s' % HAUS_MITTEL_OHNE)[:99]
            if hm is None or normal is None:
                return False, 0, ('aus: Hausmittel unlesbar (%s)' % E.get('haus_mittel_quelle', 'nicht gelesen'))[:99]
            if rc is None:   # Zweitpruefer 04.11. M-2: ohne EG keine Obergrenze -> aus (wie V2, Estrich und estrich_wp_lage)
                return False, 0, 'aus: EG unlesbar (Obergrenze fehlt)'
            if rc >= mx - 0.2:
                return False, 0, ('aus: EG %.1f C an der Grenze %.1f C' % (rc, mx))[:99]
            aktiv = aufheiz_laeuft(E)   # AUFHEIZ_HALT_V1: auch ueber einen HA-Neustart (Vorplan)
            grenze = normal - (AUFHEIZ3_STOPP_K if aktiv else AUFHEIZ3_START_K)
            if hm >= grenze:
                return False, 0, 'aus: Haus %.1f C, aufheizen unter %.1f C' % (hm, grenze)
            rc = hm; stopp = normal - AUFHEIZ3_STOPP_K
        else:
            if rc is None:
                return False, 0, 'aus: Raum nicht lesbar'
            normal = mx - AUFHEIZ_NORMAL_ABSTAND_K
            aktiv = aufheiz_laeuft(E)
            grenze = normal - (AUFHEIZ_STOPP_K if aktiv else AUFHEIZ_START_K)
            if rc >= grenze:
                return False, 0, 'aus: Haus %.1f C, aufheizen unter %.1f C' % (rc, grenze)
            stopp = normal - AUFHEIZ_STOPP_K
        nq = min(N, int(round(AUFHEIZ_H / DT_H)))
        _ur = E.get('_uruhe_q') or frozenset()
        if any(k in _ur for k in range(nq)):
            return False, 0, 'aus: Urlaub abgesenkt'
        _uk = out.get('_urlaub_k') or {}
        if AUFHEIZ_V2 and _uk and int(_uk.get('aq', 0)) < nq and int(_uk.get('vq', 0)) > 0 and int(_uk.get('vq', 0)) > int(_uk.get('aq', 0)):   # Zweitpruefer b0111b F2: auch unter 3 C
            return False, 0, 'aus: Urlaub abgesenkt'
        _nb = nq if (AUFHEIZ_HALT and aktiv) else 4   # AUFHEIZ_HALT_V1: laufend -> das ganze Fenster, anfangen -> die ersten vier Viertel
        if sum(R['bedarf'][k] for k in range(min(_nb, N))) / float(min(_nb, N)) <= P['rl_bedarf_min_kwh']:
            return False, 0, 'aus: Heizkreis ohne Bedarf'
        wn = R.get('wp_netz') or [0.0] * N
        km = out.get('kmin_q') or [0.0] * N; kw = AUFHEIZ_KW
        if AUFHEIZ_V2:   # AUFHEIZ_V2: die Grenze beim angehobenen Soll, 5 kW, und live Puffer oben
            kv = E.get('kurve')
            if not isinstance(kv, dict):
                return False, 0, 'aus: Heizkurve nicht gelesen'
            ob = kv.get('oben_c')
            if ob is None:
                return False, 0, ('aus: Puffer oben %s' % kv.get('oben_c_q', 'unlesbar'))[:99]
            if str(kv.get('s_quelle', 'Code')).startswith('Code'):   # Zweitpruefer b0111b F6: ohne den echten Schieber kein Aufheizen (fail-safe)
                return False, 0, ('aus: Haus-Wunsch nicht gelesen (%s)' % kv.get('s_quelle'))[:99]
            t, _g = holz_t_aussen(E)
            if t is None:
                return False, 0, ('aus: %s' % _g)[:99]
            tq, _f = stunde_zu_viertel(E['wf_zeiten'], t, q, 't_aussen', teilen=1.0)
            td = kurve_t_gedaempft(kv, tq); sz = min(100.0, kv['s'] + AUFHEIZ_DELTA); rk = stell(E, 'holz_reserve_soll_k')
            if kv.get('soll_c') is not None and kv.get('s_eta') is not None and kv['soll_c'] >= 19.0:
                sa = min(kv['vmax'], kv['soll_c'] + kv['ks'] * (sz - kv['s_eta']))   # das angehobene Soll aus dem Live-Soll der ETA
            elif kv.get('quelle') == 'HA':
                sa = holz_vl2_c(kv, td[0], sz)
            else:   # Zweitpruefer b0111b F6: weder Live-Soll noch die Kurve aus HA -> kein Aufheizen (fail-safe)
                return False, 0, 'aus: Vorlauf-Soll unbekannt (Kurve im Rueckfall, Live-Soll unlesbar)'
            br = sa + rk + (0.0 if aktiv else AUFHEIZ2_START_K)
            if ob < br:
                return False, 0, ('aus: Puffer oben %.1f C, angehoben braucht der Kreis %.1f C (Soll %.1f + %g K)' % (ob, br, sa, br - sa))[:99]
            km = [holz_grenze2_kwh(E, td[k], sz) for k in range(nq)] + list(km[nq:]); kw = AUFHEIZ2_KW
        pu = list(R['puffer'])
        if AUFHEIZ_V2 and E.get('puffer_kwh') is not None and pu[0] > E['puffer_kwh']:   # Zweitpruefer b0111b F5: vom gemessenen Dreiklang aus (Div. 252)
            _d = pu[0] - float(E['puffer_kwh']); pu = [x - _d for x in pu]
        for k in range(nq):
            if wn[k] > 1e-6:
                return False, 0, 'aus: Netz fuer die WP um %s' % q[k].strftime('%H:%M')
            if R['holz'][k] > 1e-6 or R['defizit'][k] > 1e-6:
                return False, 0, 'aus: Holz im Plan um %s' % q[k].strftime('%H:%M')
            if pu[k] - kw * (k + 1) * DT_H < km[k]:
                return False, 0, 'aus: Puffer reicht nicht (%s: %.0f kWh, Grenze %.0f)' % (q[k].strftime('%H:%M'), pu[k] - kw * (k + 1) * DT_H, km[k])
        return True, AUFHEIZ_DELTA, ('an +%d bis Haus %.1f C . Aufheizen: Haus %.1f C, normal %.1f C' % (AUFHEIZ_DELTA, stopp, rc, normal))[:99]
    except Exception as e_:
        return False, 0, ('aus: FEHLER %s: %s' % (type(e_).__name__, e_))[:99]

def estrich_wp_lage(E, out):
    """ESTRICH_WP_V1 -> (an, delta, text). Rein, wirft nie."""
    try:
        R = out['R']; q = out['q']
        mx = E.get('estrich_max_c', ESTRICH_RAUM_MAX_C); rc = E.get('raum_c')
        if rc is None:
            return False, 0, 'aus: Raum nicht lesbar'
        if rc >= mx - 0.2:
            return False, 0, 'aus: Haus %.1f C, Grenze %.1f C' % (rc, mx)
        k0 = next((k for k in range(min(N, ESTRICH_VORLAUF_Q)) if R['wp_an'][k]), None)
        if k0 is None:
            return False, 0, 'aus: die WP steht'
        ende = k0
        while ende + 1 < N and (R['wp_an'][ende + 1] or (ende + 2 < N and R['wp_an'][ende + 2])):
            ende += 1 if R['wp_an'][ende + 1] else 2
        fen = range(0, ende + 1)
        _ur = E.get('_uruhe_q') or frozenset()
        if any(k in _ur for k in fen):
            return False, 0, 'aus: Urlaub abgesenkt'
        if sum(R['bedarf'][k] for k in fen) / len(fen) <= P['rl_bedarf_min_kwh']:
            return False, 0, 'aus: Heizkreis ohne Bedarf'
        wn = R.get('wp_netz') or [0.0] * N
        if any(wn[k] > 1e-6 for k in fen):
            return False, 0, 'aus: Netz fuer die WP im Fenster'
        bis = echt_plus(q[ende], 15).strftime('%H:%M')
        return True, ESTRICH_DELTA, ('an +%d bis %s . WP laeuft: Waerme direkt ins Haus, Puffer bleibt kuehler' % (ESTRICH_DELTA, bis))[:99]
    except Exception as e_:
        return False, 0, ('aus: FEHLER %s: %s' % (type(e_).__name__, e_))[:99]

def estrich_lage(E, out):
    """V87: Aufheizen (AUFHEIZ_V1) vor dem Ueberschuss (ESTRICH_SPEICHER_V1) vor dem WP-Lauf (ESTRICH_WP_V1); ohne 'an' der Text des Ueberschusses."""
    try:
        if not ESTRICH:
            return False, 0, 'aus: ESTRICH = False'
        if AUFHEIZ:
            a = aufheiz_lage(E, out)
            if a[0]:
                return a
            if AUFHEIZ_V2 and aufheiz_aktiv(E) and not a[2].startswith('aus: Haus '):   # Zweitpruefer b0111b F1: die laufende +60 endet hier (ed 0,
                return a   # urlaub.yaml schreibt die Basis zurueck) -- ein 'an +40' liesse sie bis zu dessen Fensterende stehen; +40 kommt im naechsten Lauf
        r = _estrich_ueberschuss(E, out)
        if r[0] or not ESTRICH_WP:
            return r
        w = estrich_wp_lage(E, out)
        return w if w[0] else r
    except Exception as e_:
        return False, 0, ('aus: FEHLER %s: %s' % (type(e_).__name__, e_))[:99]

# BASIS_AUTO_V1 (04.11.2026, V94, Messung und Gruende bei BASIS_BAND_K in vt_01): die Schieber-Basis folgt dem Hausmittel der letzten 24 h.
#   Attribute basis (Text, < 100 Z.) und basis_soll (ganze %, None = aus); urlaub.yaml schreibt den Wunsch, wenn basis_soll vom Wunsch abweicht.
#   Fest seit V102 (SCHALTER_ABBAU_V2 (V102), abgenommen 05./07.11.); aus nur noch in HA: input_boolean.haus_basis_auto.
# HOLZ_HAUS_V1 (V95): Schalter -- Holz am Hausmittel gegen 'Haus normal' - 1,0 K (holz_haus/holz_paar in vt_01). Rueckweg:
#   sed -i 's/^HOLZ_HAUS = True/HOLZ_HAUS = False/' ~/verteiler_teile/v95/vt_02_wasserfall.py
HOLZ_HAUS = True

BASIS_HALT_ANHEBUNG = 'Anhebung beginnt'   # der Grund, mit dem verteiler.py einen Lauf mit Anhebung meldet

def basis_entscheid(an, hm24, n, spanne_h, normal, b, seit, jetzt, sperre=None):
    """BASIS_AUTO_V1 -> (soll, text). Rein, wirft nie. soll = None (aus) oder ganze % (= b: halten, sonst der Vorschlag).
    an: Schalter; hm24: Hausmittel der letzten 24 h (None); n, spanne_h: Proben und ihre Spanne; normal: Regler; b: die Basis jetzt;
    seit: letzte Aenderung der Basis; sperre: Grund, warum gerade nicht (Urlaub, unlesbar)."""
    try:
        if not an:
            return None, 'aus: Automatik aus (Heizkurve von Hand)'
        if sperre:
            return None, ('aus: %s' % sperre)[:99]
        if b is None:
            return None, 'aus: Schieber-Basis unlesbar'
        bi = int(round(b))
        if normal is None:
            return None, 'aus: normal unlesbar'
        if hm24 is None or n < BASIS_MITTEL_MIN_N or spanne_h < BASIS_MITTEL_MIN_H:
            return bi, ('haelt %d %%: sammelt Hausmittel (%.1f h, %d Werte; braucht %.0f h, %d)' % (bi, spanne_h, n, BASIS_MITTEL_MIN_H, BASIS_MITTEL_MIN_N))[:99]
        d = round(hm24 - normal, 2)   # auf 0,01 K: die Abluft loest 0,1 K auf, 21,7 - 21,4 ist sonst 0,30000000000000071
        z = 'Mittel 24 h %.1f C, normal %.1f C' % (hm24, normal)
        if abs(d) <= BASIS_BAND_K:
            return bi, ('haelt %d %%: %s' % (bi, z))[:99]
        if not (BASIS_MIN <= bi <= BASIS_MAX):   # Zweitpruefer M-3: von Hand ausserhalb -- die Klemme schoebe sonst gegen die Richtung
            return bi, ('haelt %d %% (ausserhalb %d..%d, von Hand): %s' % (bi, BASIS_MIN, BASIS_MAX, z))[:99]
        bis = seit + dt.timedelta(hours=BASIS_RUHE_H) if seit is not None else None
        if bis is not None and jetzt < bis:
            return bi, ('haelt %d %% bis %s: %s' % (bi, bis.astimezone(TZ).strftime('%d.%m. %H:%M'), z))[:99]
        st_ = BASIS_SCHRITT   # die naechste Stufe des Rasters in Richtung normal (25 -> 30 bzw. 20, 18 -> 20 bzw. 10)
        neu = (bi // st_) * st_ + st_ if d < 0 else -((-bi) // st_) * st_ - st_
        neu = max(BASIS_MIN, min(BASIS_MAX, neu))
        if neu == bi:
            return bi, ('haelt %d %% (Grenze): %s' % (bi, z))[:99]
        return neu, ('auf %d %% (von %d): %s' % (neu, bi, z))[:99]
    except Exception as e_:
        return None, ('aus: FEHLER %s: %s' % (type(e_).__name__, e_))[:99]

def basis_haus_entscheid(bh, hm24, n, spanne_h, normal, anfang, seit, jetzt):
    """BASIS_HAUS_V1 -> (soll, text) wie basis_entscheid, in der Einheit und den Schritten der Entity. Rein, wirft nie. bh: {'wert', 'schritt', 'lo', 'hi'}; anfang: der Wert, von dem
    der Bewohner ausging. Darunter geht sie nie: faellt die App aus oder gibt sie den Stellweg ab, bleibt der letzte Wert stehen, und das Haus wird nie kaelter als ohne sie."""
    try:
        b, st = bh['wert'], bh['schritt']
        if hm24 is None or n < BASIS_MITTEL_MIN_N or spanne_h < BASIS_MITTEL_MIN_H:
            return b, ('haelt %g: sammelt die Raumtemperatur (%.0f von %.0f h)' % (b, spanne_h, BASIS_MITTEL_MIN_H))[:99]
        d = round(hm24 - normal, 2); z = 'Mittel 24 h %.1f C, Wunsch %.1f C' % (hm24, normal)
        if abs(d) <= BASIS_BAND_K:
            return b, ('haelt %g: %s' % (b, z))[:99]
        if d > 0 and b <= anfang + st / 2:
            return b, ('haelt %g (Wert des Bewohners, nie darunter): %s' % (b, z))[:99]
        if seit is not None and jetzt < seit + dt.timedelta(hours=BASIS_RUHE_H):
            return b, ('haelt %g bis %s: %s' % (b, (seit + dt.timedelta(hours=BASIS_RUHE_H)).astimezone(TZ).strftime('%d.%m. %H:%M'), z))[:99]
        neu = round(b + st if d < 0 else max(b - st, anfang, bh['lo']), 4)
        if not bh['lo'] - 1e-6 <= neu <= bh['hi'] + 1e-6 or d > 0 and neu > b - 1e-6 or d < 0 and neu > anfang + BASIS_HAUS_SCHRITTE * st + 1e-6:
            return b, ('haelt %g (Grenze): %s' % (b, z))[:99]
        return neu, ('auf %g (von %g): %s' % (neu, b, z))[:99]
    except Exception as e_:
        return None, ('aus: FEHLER %s: %s' % (type(e_).__name__, e_))[:99]


def basis_haus(E, jetzt, outdir, schreiben, halt=None):
    """BASIS_HAUS_V1: basis_auto fuer ein Haus, das das Nachstellen eingeschaltet hat (E['basis_haus']). Dieselbe Auskunft; Merker basis_haus.json. Wirft nie."""
    pf = os.path.join(outdir, 'basis_haus.json'); U_ = dt.timezone.utc; jetzt = jetzt.astimezone(U_); bh = E['basis_haus']; hinweis = ''
    nichts = lambda t_: ({'basis': (t_ + hinweis)[:99], 'basis_soll': None, 'basis_von': None}, t_)
    zeit = lambda t_: parse_iso(t_).astimezone(U_) if t_ else None
    try:
        try:
            st = json.load(open(pf)) if os.path.exists(pf) else {}
            pr = [(zeit(t), float(v)) for t, v in st.get('proben', [])]
            b_alt, anfang, vorschlag, seit, anh = st.get('basis'), st.get('anfang'), st.get('vorschlag'), zeit(st.get('seit')), zeit(st.get('anhebung_bis')); fremd, quelle = st.get('fremd'), st.get('quelle'); fremd_ab, wechsel = zeit(st.get('fremd_ab')), zeit(st.get('wechsel')); vorschlag_ab = zeit(st.get('vorschlag_ab'))
        except Exception as e_:
            pr, b_alt, anfang, vorschlag, seit, anh, fremd, quelle, fremd_ab, wechsel, vorschlag_ab = [], None, None, None, None, None, None, None, None, None, None; hinweis = ' (Merker neu: %s)' % type(e_).__name__
        ww = E.get('haus_wunsch') or _VT_ANLAGE.haus_wunsch()
        normal = E['haus_normal_c'] if E.get('haus_normal_c') is not None else (ww['normal'] if ww['angabe'][0] else None)
        ist = E['haus_mittel_c'] if E.get('haus_mittel_c') is not None else E.get('raum_c')
        q_ = 'haus' if E.get('haus_mittel_c') is not None else 'raum'
        fremder = ist is not None and quelle not in (None, q_)
        if not fremder:
            wechsel = None; quelle = q_ if ist is not None else quelle
        else:   # ein anderer Fuehler: nie zwei in einem Mittel; ein kurzer Aussetzer des gewohnten kostet nur seine Proben
            wechsel = wechsel or jetzt
            if (jetzt - wechsel).total_seconds() >= 3600:
                pr = []; quelle = q_; wechsel = None; fremder = False
        abgesenkt = 0 in (E.get('_uruhe_q') or ())
        if abgesenkt:   # die gewollte Absenkung gehoert nicht ins Mittel; danach Ruhe von vorn
            pr = []; seit = jetzt
        elif ist is not None and not fremder and (not pr or (jetzt - pr[-1][0]).total_seconds() >= BASIS_PROBE_MIN * 60 - 1):
            pr.append((jetzt, float(ist)))
        pr = [(t, v) for t, v in pr if jetzt - dt.timedelta(hours=BASIS_MITTEL_H) <= t <= jetzt + dt.timedelta(minutes=5)]
        if halt == BASIS_HALT_ANHEBUNG:
            anh = jetzt + dt.timedelta(minutes=BASIS_HAUS_ANHEBUNG_MIN)
        angehoben = anh is not None and jetzt < anh
        if angehoben and vorschlag_ab is not None and (jetzt - vorschlag_ab).total_seconds() < 3600: vorschlag_ab = jetzt   # waehrend einer Anhebung ist der Grundwert nicht zu sehen: diese Zeit zaehlt nicht
        offen = vorschlag is not None and vorschlag_ab is not None and (jetzt - vorschlag_ab).total_seconds() < 3600
        b = bh.get('wert') if not abgesenkt and not angehoben else None
        tol = (bh.get('schritt') or 0.0) / 2.0; neu_da = False   # wie der Treiber: manche Geraete melden den Wert leicht gerundet zurueck
        if b is not None and b_alt is not None and abs(b - b_alt) < tol:
            fremd = None
            if not offen:   # nicht angekommen: stellt der Bewohner spaeter denselben Wert ein, ist es seiner
                vorschlag = None
        elif b is not None and anfang is not None and offen and abs(b - vorschlag) < tol:   # der eigene Vorschlag ist angekommen; nach einer laengeren Pause kann es auch eine Hand gewesen sein, dann gilt der Wert als ihrer
            b_alt, vorschlag, fremd, seit = b, None, None, jetzt
        elif b is not None and (b_alt is None or anfang is None or fremd is not None and abs(b - fremd) < tol and fremd_ab is not None and (jetzt - fremd_ab).total_seconds() >= BASIS_PROBE_MIN * 60 - 1):   # der Bewohner hat ihn verstellt: neuer Ausgangswert
            anfang, b_alt, vorschlag, fremd, seit = b, b, None, None, jetzt
        elif b is not None:   # erst wenn ihn ein spaeterer Plan (ab 10 min) auch sieht; ein einzelner Wert (Geraet startet neu) verschiebt den Ausgangswert nicht
            if fremd is None or abs(b - fremd) >= tol: fremd, fremd_ab = b, jetzt
            neu_da = True
        if seit is None:
            seit = jetzt
        bedarf = E.get('wf_bedarf'); soll = None
        weg = False
        if bh.get('q'):
            txt = 'aus: %s' % bh['q']
        elif neu_da:
            txt = 'haelt %g: die Heizkurve hat sich gerade geaendert' % b
        elif bh.get('heim') and (abgesenkt or angehoben):
            txt = 'haelt: ausgeschaltet, wartet auf das Ende der Absenkung oder Anhebung'
        elif bh.get('heim'):   # ausgeschaltet: ohne Ruhe zurueck auf den Wert des Bewohners, dann ist der Merker weg
            ziel = max(bh['lo'], min(bh['hi'], anfang))
            soll = round(b + max(-bh['schritt'], min(bh['schritt'], ziel - b)), 4) if abs(ziel - b) > tol + 1e-6 and abs(anfang - b) > tol + 1e-6 else b
            if not bh['lo'] - 1e-6 <= soll <= bh['hi'] + 1e-6: soll = None   # den Schritt nimmt das Geraet nicht an
            weg = soll == b; txt = 'haelt %g (Grenze): ausgeschaltet' % b if soll is None else 'aus: der Wert des Bewohners steht' if weg else 'auf %g (von %g): ausgeschaltet, zurueck auf %g' % (soll, b, ziel)
        elif normal is None:
            txt = 'aus: die Wunschtemperatur des Hauses ist nicht angegeben'
        elif ist is None:
            txt = 'aus: Raumtemperatur unlesbar'
        elif abgesenkt:
            txt = 'aus: Urlaub abgesenkt'
        elif angehoben:
            txt = 'haelt: Anhebung laeuft'
        elif E.get('waerme_weg'):   # WAERME_WEG_V1: der Bedarf ist hier nur unbekannt, nicht null; die Ruhe von BASIS_RUHE_H laeuft weiter
            txt = 'haelt %g: Werte der Heizung fehlen' % b
        elif isinstance(bedarf, list) and bedarf and sum(bedarf[:24]) <= 96 * P['rl_bedarf_min_kwh']:   # im Sommer ist es ohne Heizung warm: das sagt nichts ueber die Heizkurve
            txt = 'haelt %g: das Haus braucht gerade keine Heizwaerme' % b
            seit = jetzt
        else:
            soll, txt = basis_haus_entscheid(bh, sum(v for _, v in pr) / len(pr) if pr else None, len(pr), (pr[-1][0] - pr[0][0]).total_seconds() / 3600.0 if len(pr) > 1 else 0.0,
                                             normal, anfang, seit, jetzt)
        vor = soll is not None and b is not None and abs(soll - b) > 1e-6
        if vor and halt:
            vor = False; txt = ('haelt %g: %s' % (b, halt))[:99]
        if vor:
            seit, vorschlag, vorschlag_ab = jetzt, soll, jetzt   # kommt der Vorschlag nicht an, folgt der naechste erst nach BASIS_RUHE_H
        if schreiben and weg:
            if os.path.exists(pf): os.remove(pf)
        elif schreiben:
            tmp = pf + '.tmp%d' % os.getpid()
            with open(tmp, 'w') as fh:
                json.dump({'version': 'BASIS_HAUS_V1', 'fremd': fremd, 'fremd_ab': iso(fremd_ab.astimezone(TZ)) if fremd is not None and fremd_ab else None, 'quelle': quelle, 'vorschlag_ab': iso(vorschlag_ab.astimezone(TZ)) if vorschlag is not None and vorschlag_ab else None, 'wechsel': iso(wechsel.astimezone(TZ)) if wechsel else None, 'proben': [[iso(t.astimezone(TZ)), round(v, 2)] for t, v in pr], 'basis': b_alt, 'anfang': anfang, 'vorschlag': vorschlag,
                           'seit': iso(seit.astimezone(TZ)), 'anhebung_bis': iso(anh.astimezone(TZ)) if anh else None}, fh)
            os.replace(tmp, pf)
        return ({'basis': (txt + hinweis)[:99], 'basis_soll': soll, 'basis_von': b}, txt) if vor else nichts(txt)
    except Exception as e_:
        return {'basis': ('aus: FEHLER %s: %s' % (type(e_).__name__, e_))[:99], 'basis_soll': None, 'basis_von': None}, 'FEHLER'


def basis_auto(E, jetzt, outdir, schreiben, halt=None):
    """BASIS_AUTO_V1 -> ({'basis': text, 'basis_soll': Vorschlag oder None, 'basis_von': Basis des Vorschlags oder None}, kurz). Fuehrt
    ~/verteiler/basis.json (Proben des Hausmittels, letzte Basis und seit wann) nur mit schreiben=True. halt: Grund, in diesem Lauf nichts
    vorzuschlagen (Anhebung beginnt, Plan nicht OK) -- dann auch keine neue Ruhe. Wirft nie; eine kaputte Datei beginnt neu (Grund im Text)."""
    if isinstance(E.get('basis_haus'), dict):   # BASIS_HAUS_V1
        return basis_haus(E, jetzt, outdir, schreiben, halt)
    if not _ab_basis_erlaubt(E):   # der eigene Treiber stellt die Heizkurve, das Ziel ist nicht an: kein Vorschlag, auch nicht in der Anzeige
        return {'basis': 'aus: das Nachstellen ist nicht eingeschaltet', 'basis_soll': None, 'basis_von': None}, 'aus'
    pf = os.path.join(outdir, 'basis.json'); hinweis = ''
    U_ = dt.timezone.utc; jetzt = jetzt.astimezone(U_)   # Zweitpruefer K8: in UTC (gleiche ZoneInfo rechnet sonst mit der Wanduhr)
    try:
        try:
            st = json.load(open(pf)) if os.path.exists(pf) else {}
            pr = [(parse_iso(t).astimezone(U_), float(v)) for t, v in st.get('proben', [])]
            b_alt = st.get('basis'); seit = parse_iso(st['seit']).astimezone(U_) if st.get('seit') else None
        except Exception as e_:
            pr, b_alt, seit = [], None, None; hinweis = ' (basis.json neu: %s)' % type(e_).__name__
        hm = E.get('haus_mittel_c')
        kv = E.get('kurve') if isinstance(E.get('kurve'), dict) else {}
        sq = str(kv.get('s_quelle', ''))
        if sq == 'Wunsch vor dem Urlaub':   # Zweitpruefer M-1: die gewollte Absenkung gehoert nicht ins Mittel; danach Ruhe von vorn
            pr = []; seit = jetzt; hm = None
        if hm is not None and (not pr or (jetzt - pr[-1][0]).total_seconds() >= BASIS_PROBE_MIN * 60 - 1):
            pr.append((jetzt, float(hm)))
        pr = [(t, v) for t, v in pr if jetzt - dt.timedelta(hours=BASIS_MITTEL_H) <= t <= jetzt + dt.timedelta(minutes=5)]
        b = kv.get('s') if sq in ('Haus-Wunsch', 'Basis vor der Anhebung') else None
        sperre = None
        if sq == 'Wunsch vor dem Urlaub':
            sperre = 'Urlaub abgesenkt'
        elif E.get('haus_mittel_c') is None:
            sperre = 'Hausmittel unlesbar'
        if b is not None and (b_alt is None or abs(float(b) - float(b_alt)) > 0.5):
            seit = jetzt; b_alt = float(b)   # Betreiber, die Automatik oder das Ende einer Anhebung hat die Basis geaendert
        if seit is None:
            seit = jetzt
        hm24 = sum(v for _, v in pr) / len(pr) if pr else None
        spanne = (pr[-1][0] - pr[0][0]).total_seconds() / 3600.0 if len(pr) > 1 else 0.0
        if sq == 'Basis vor der Anhebung' and b is not None and E.get('basis_auto_an') and not sperre:
            soll, txt = int(round(b)), ('haelt %d %%: Anhebung laeuft (Aufheizen oder Estrich)' % int(round(b)))   # waehrend einer Anhebung kein Vorschlag (urlaub.yaml schreibt dann ohnehin nicht)
        else:
            soll, txt = basis_entscheid(E.get('basis_auto_an'), hm24, len(pr), spanne, E.get('haus_normal_c'), b, seit, jetzt, sperre)
        if not E.get('basis_auto_an') and E.get('basis_auto_q'):
            txt = ('aus: %s' % E['basis_auto_q'])[:99]   # Schalter unlesbar (fehlt, HA weg): sagen, nicht 'von Hand' behaupten
        vor = soll is not None and b is not None and soll != int(round(b))
        if vor and halt:   # Zweitpruefer K1: ein Vorschlag, den dieser Lauf verbrennen wuerde (Anhebung beginnt, Plan nicht OK) -> halten
            vor = False; txt = ('haelt %d %%: %s' % (int(round(b)), halt))[:99]
        if vor:
            seit = jetzt   # jeder Vorschlag startet die Ruhe: kommt er nicht an (ETA, Rueck-Sync), schlaegt der Plan erst nach BASIS_RUHE_H wieder vor
        if schreiben:
            tmp = pf + '.tmp%d' % os.getpid()
            with open(tmp, 'w') as fh:
                json.dump({'version': 'BASIS_AUTO_V1', 'proben': [[iso(t.astimezone(TZ)), round(v, 2)] for t, v in pr], 'basis': b_alt,
                           'seit': iso(seit.astimezone(TZ)) if seit else None}, fh)
            os.replace(tmp, pf)
        # Zweitpruefer K-1: basis_soll nur bei einem Vorschlag, mit der Basis, von der er ausgeht (urlaub.yaml: nur wenn der Wunsch dort steht)
        return {'basis': (txt + hinweis)[:99], 'basis_soll': soll if vor else None, 'basis_von': int(round(b)) if vor else None}, txt
    except Exception as e_:
        return {'basis': ('aus: FEHLER %s: %s' % (type(e_).__name__, e_))[:99], 'basis_soll': None, 'basis_von': None}, 'FEHLER'

def _estrich_ueberschuss(E, out):
    try:
        if not ESTRICH:
            return False, 0, 'aus: ESTRICH = False'
        R = out['R']; q = out['q']; pr = out['preis']; mn = ESTRICH_EXPORT_MIN_KWH
        wn = R.get('wp_netz') or [0.0] * N   # nur mit 'Holz aus bis' / 'Urlaub bis' im Plan (Zweitpruefer 29.10. F1)
        mx = E.get('estrich_max_c', ESTRICH_RAUM_MAX_C); rc = E.get('raum_c')
        if rc is None:
            return False, 0, 'aus: Raum nicht lesbar'
        if rc >= mx - 0.2:
            return False, 0, 'aus: Haus %.1f C, Grenze %.1f C' % (rc, mx)
        ueb = lambda k: R['export'][k] >= mn and not R['wp_an'][k]
        k0 = next((k for k in range(min(N, ESTRICH_VORLAUF_Q)) if R['export'][k] >= mn), None)
        if k0 is None:
            return False, 0, 'aus: keine Einspeisung jetzt'
        ende = k0   # der ganze Ueberschuss dieses Fensters (Luecken bis 2 Viertel), auch waehrend die WP laeuft
        while True:
            nx = next((j for j in range(ende + 1, min(N, ende + 4)) if R['export'][j] >= mn), None)
            if nx is None:
                break
            ende = nx
        fen = range(0, ende + 1)
        _ur = E.get('_uruhe_q') or frozenset(); _bv = E.get('_bedarf_vor_urlaub')
        im_urlaub = bool(URLAUB_ESTRICH and isinstance(_bv, list) and len(_bv) >= len(R['bedarf']) and any(k in _ur for k in fen))   # URLAUB_ESTRICH_V1
        if not any(ueb(k) for k in fen):
            return False, 0, 'aus: die WP nimmt den Ueberschuss bis %s' % echt_plus(q[ende], 15).strftime('%H:%M')
        if sum((_bv[k] if (im_urlaub and k in _ur) else R['bedarf'][k]) for k in fen) / len(fen) <= P['rl_bedarf_min_kwh']:   # URLAUB_ESTRICH_V1: abgesenkt der Bedarf ohne Absenkung
            return False, 0, 'aus: Heizkreis ohne Bedarf'
        if any(wn[k] > 1e-6 for k in fen):
            return False, 0, 'aus: Netz fuer die WP im Fenster'   # 'Holz aus bis': die Mehrabnahme hiesse mehr Netz (Zweitpruefer V2)
        h = (ende + 1) * DT_H
        e_ex = sum(R['export'][k] for k in fen if ueb(k))
        wth = sum(R['wp_th'][k] for k in range(N)); wel = sum(R['wp_el'][k] for k in range(N))
        cop = max(2.0, min(5.0, wth / wel)) if wel > 0.2 else 3.0
        e_s = min(ESTRICH_KW * h, e_ex * cop)
        tau = E.get('raum_tau_h') or P['raum_tau_h']; decke = out.get('decke') or 0.0
        tb = None; preis_w = 0.0; wo = ''
        for k in range(ende + 1, N):
            if R['export'][k] >= mn and R['puffer'][k] >= decke - _rand(5.0, decke):
                tb = k; preis_w = 0.0; wo = 'Puffer vorher voll'; break
            if R['holz'][k] > 1e-6 or R['defizit'][k] > 1e-6:
                tb = k; preis_w = P['waerme_wert_eur_kwh'] + (P['holz_gang_eur'] / 100.0 if PREIS_GETRENNT else 0.0); wo = 'Holz'; break
            if wn[k] > 1e-6:
                ck_ = R['wp_th'][k] / R['wp_el'][k] if R['wp_el'][k] > 1e-6 else cop
                tb = k; preis_w = pr[k] / 100.0 / max(2.0, ck_); wo = 'Netz'; break
        if tb is None:
            tb = N; preis_w = E.get('waerme_ende_eur', P['opt_waerme_eur_kwh']); wo = 'Horizont'   # wie der Plan am Horizontende (WEITSICHT_V1)
        rest = math.exp(-max(0.0, (tb - (ende + 1) / 2.0) * DT_H) / max(1.0, tau))
        wel_f = sum(R['wp_el'][k] for k in range(ende + 1))
        cop_eur = wel_f * ESTRICH_COP_JE_K * (e_s / (ESTRICH_PUFFER_KWH_K * (P['puffer_kwh_je_k'] / _P_CODE['puffer_kwh_je_k']))) * P['einspeisung_eur']
        wert = e_s * rest * preis_w + cop_eur
        kosten = e_s / cop * P['einspeisung_eur']
        netto = wert - kosten
        an = netto >= ESTRICH_MIN_EUR or (im_urlaub and e_s > 0.0)   # URLAUB_ESTRICH_V1: im Urlaub ohne EUR-Schwelle
        if an and E.get('wp_angehalten') is not None and not (decke > 0.0 and R['puffer'][k0] >= decke - _rand(5.0, decke)):   # ESTRICH_ANGEHALTEN_V1 (V135, 03.12.2026, e3512a): angehalten nur bei vollem Puffer (Platz fuer Solar/Heizstab)
            return False, 0, ('aus: %s, Puffer nicht voll (%.0f von %.0f kWh)' % (E['wp_angehalten']['text'].split(' (')[0], R['puffer'][k0], decke) if decke > 0.0 else 'aus: %s, Puffer-Decke unbekannt' % E['wp_angehalten']['text'].split(' (')[0])[:99]   # sonst Pufferwaerme ohne Nachladen ins Haus
        if im_urlaub and an:
            bis = echt_plus(q[ende], 15).strftime('%H:%M')
            return True, ESTRICH_DELTA, ('an +%d bis %s . %.1f kWh im Urlaub statt Einspeisung . %+.2f EUR' % (ESTRICH_DELTA, bis, e_s, netto))[:99]
        bis = echt_plus(q[ende], 15).strftime('%H:%M')
        wann = q[tb].strftime('%d.%m. %H:%M') if tb < N else '48 h'
        txt = ('%s bis %s . %.1f kWh, %d %% bis %s (%s) . %+.2f EUR' % ('an +%d' % ESTRICH_DELTA if an else 'aus: lohnt nicht', bis, e_s, round(rest * 100), wann, wo, netto))[:99]
        return an, (ESTRICH_DELTA if an else 0), txt
    except Exception as e_:
        return False, 0, ('aus: FEHLER %s: %s' % (type(e_).__name__, e_))[:99]
