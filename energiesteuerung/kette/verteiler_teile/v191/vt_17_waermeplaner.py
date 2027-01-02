# ---------------- WAERMEPLANER_V1 (30.12.2026) -- Waermepumpe, Puffer und Holz aus dem uebersetzten Rechenkern ----------------
# basis/waermekern.py sucht den guenstigsten Fahrplan fuer Waermepumpe und Feuer ueber 72 h, mit Hausakku, Boiler, Sonne und Schichten im Puffer, und lernt an jedem Lauf, was das Haus
# wirklich braucht, was der Puffer fasst und was der Boiler verliert (Merkblatt OUTDIR/waermeplaner.json). plane() rechnet zu diesem Fahrplan alle Reihen wie bisher (E['_waermeplan']),
# dieselben Regeln pruefen ihn (pruefe). Sagt der Kern nein, dauert er zu lange oder verletzt der Plan eine Regel, gilt der bisherige Weg; der Grund steht in opt.waermeplaner.
# Er gilt, wo ein vermessener Puffer mit Holz steht und die Waermepumpe keinen Netzstrom nehmen darf. Solange 'Holz aus bis' oder ein Urlaub den Plan beruehrt, sie angehalten ist oder eine
# Ladezeit gesperrt ist, rechnet der bisherige Weg.
# Rueckweg: sed -i 's/^WAERMEPLANER = True/WAERMEPLANER = False/' (diese Datei)
WAERMEPLANER = True
WAERMEPLANER_S = 20.0     # Sekunden, danach gilt der beste Plan bis dahin
WAERMEPLANER_NAH = 8      # Viertel: nur so weit voraus plant er neu, wenn die Regeln etwas streichen; bis zum Rest rechnet er noch oft
WAERMEPLANER_NEU = 7      # so oft plant er neu, wenn Regeln des Hauses (Akku-Untergrenze der Waermepumpe, kein Netz) Viertel seines Plans nicht zulassen
WAERMEPLANER_GENUG = .3   # EUR: so nah am ungestrichenen Plan sucht er nicht weiter
WAERMEPLANER_STUNDE = 24   # ERSTE_STUNDE_V1: so viele Viertel weit gesucht, ab wann die erste Stunde getragen ist. 0 = aus
WAERMEPLANER_RUHE = .15   # EUR: schaltet er die Waermepumpe jetzt um, muss das so viel besser sein als eine halbe Stunde zu warten
WAERMEPLANER_ANLAUF = 4   # Viertel: so lange gilt eine gerufene Waermepumpe als laufend, auch wenn ihr Verdichter noch auf seine eigene Sperre wartet
WAERMEPLANER_DATEI = os.path.join(OUTDIR, 'waermeplaner.json')
_WK = None


def _waermekern():
    global _WK
    if _WK is None:
        p_ = os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(_VT_ORDNER))), 'basis', 'waermekern.py')
        s_ = _vt_ilu.spec_from_file_location('waermekern', os.path.realpath(p_)); m_ = _vt_ilu.module_from_spec(s_); s_.loader.exec_module(m_); m_.laden(); _WK = m_
    return _WK


def waermeplaner_fremd(E):
    """-> warum dieses Haus (noch) nicht vom neuen Planer gerechnet wird, oder None. Rein."""
    if not WAERMEPLANER: return 'ausgeschaltet'
    if E.get('_wp_wunsch'): return 'Nachrechnung mit der Waermepumpe von damals'
    if {'puffer', 'waermepumpe'} & set(E.get('dinge_null') or ()): return 'Haus passt noch nicht'
    if unten_netto(E) or not E.get('puffer_vermessen') or not paar(E, 'plan')['im_kern'] or ziel_netz_fuer_wp() != 'nie' or P['holz_ladung_max'] <= 0 or not HOLZ_LADUNG: return 'Haus passt noch nicht'
    return None


def waermeplaner_nein(E, jetzt):
    """-> warum gerade der bisherige Weg rechnet, oder None. Rein."""
    if E.get('wp_angehalten') is not None or E.get('wp_kuehlt'): return 'Waermepumpe angehalten'
    if wp_ruhe(E, paar(E, 'plan')['ruhe'], raster(floor_q(jetzt))) is not None: return 'Ruhezeit'
    if holz_aus_lage(E, jetzt)[0]: return 'Holz aus bis'
    if _urlaub_nah(E, jetzt): return 'Urlaub'
    return None


def waermeplaner_lesen(pfad=None):
    """-> Merkblatt (dict), leer ohne oder mit kaputter Datei. Wirft nie."""
    try:
        with open(pfad or WAERMEPLANER_DATEI, encoding='utf-8') as fh: m = json.load(fh)
        return m if isinstance(m, dict) and m.get('v') == 1 else {}
    except Exception:
        return {}


def waermeplaner_schreiben(m, pfad=None):
    """Atomar. Ohne Merkblatt nichts."""
    if not m: return
    p_ = pfad or WAERMEPLANER_DATEI
    with open(p_ + '.neu', 'w', encoding='utf-8') as fh: json.dump(m, fh, ensure_ascii=True, sort_keys=True); fh.flush(); os.fsync(fh.fileno())
    os.replace(p_ + '.neu', p_)


def _wk_ansage(K, e, ab, wp, fe, saat, zeit_s):
    """-> der beste Plan, dessen naechstes Feuer hoechstens eine Stunde neben dem angesagten Viertel ab liegt, oder None. Bleibt er, gilt die Sperre der anderen Zeiten weiter."""
    alt = [e.fok[k] for k in range(e.N)]; f = [int(k == ab or (fe[k] and k > ab + e.FQ)) for k in range(e.N)]
    for weit in (48, 96):   # weicht er auf das naechste erlaubte Feuer aus, gilt die Sperre einen ganzen Tag
        for k in range(min(e.N, ab + weit)):
            if abs(k - ab) > 4: e.fok[k] = 0
        b = K.planen(e, [(wp, f)], saat, zeit_s); nah = next((k for k in range(e.N) if b[2][k]), None)
        if nah is not None and abs(nah - ab) <= 4 and b[3]: return b, alt
    for k in range(e.N): e.fok[k] = alt[k]
    return None


def _wk_warten(K, e, an, st, wp, fe, saat, zeit_s):
    """-> der beste Plan, der die Waermepumpe noch zwei Viertel laesst, wie sie ist."""
    alt = e.muss, [e.zu_[k] for k in range(2)]
    if an and any(alt[1]): return 0.0, wp, fe, False
    if an: e.muss = 2
    else: e.zu_[0] = e.zu_[1] = 1
    try: return K.planen(e, [(wp, fe)] + list(st), saat, zeit_s)
    finally:
        e.muss = alt[0]
        for k in range(2): e.zu_[k] = alt[1][k]


def waermeplaner_rechnen(E, jetzt, simuliere=None, reserve=None):
    """-> {'wp': 0/1 je Viertel des Plans, 'feuer': Beginn der Ladungen, 'info': ...} oder {'grund': ...}. Lernt in E['_wk'] (Merkblatt). simuliere(wp, feuer) -> die
    Waermepumpe, wie die Regeln sie zulassen: was sie im Plan streichen, ist fuer die naechste Suche gesperrt."""
    g_ = waermeplaner_fremd(E)
    if g_: return {'grund': g_}   # vor dem Laden: der Kern kommt nur in den Speicher, wo er rechnet
    t0 = time.time(); K = _waermekern(); m = E['_wk'] = dict(json.loads(json.dumps(E.get('_wk') or {})), v=1); tq = _tq_liste(E, [floor_q(jetzt) + dt.timedelta(minutes=15 * k_) for k_ in range(N)]); aus = lern_aus('alles')   # LERN_AUS_V1: angehalten = wie am ersten Tag, das Merkblatt bleibt stehen
    if not aus: K.lernen(m, E, jetzt, P, tq[0])
    L = K.lernwerte({} if aus else m, E, P)
    g_ = waermeplaner_nein(E, jetzt)
    if g_: return {'grund': g_}
    kv = E.get('kurve') or {}; vl = (lambda t: holz_vl2_c(kv, t, kv['s'])) if 'pm10' in kv and kv.get('s') is not None else None   # der Vorlauf, den die Heizkurve heute fordert
    Ek = E if E.get('ww_solar_bis_c') is not None else dict(E, ww_solar_bis_c=ww_kern(E, [floor_q(jetzt)])['solar_max_c'])   # SOLAR_BIS_FEHLT_V1: ohne diese Angabe gilt die Grenze, mit der plane() rechnet; vorher gab es jeden Lauf den RUECKFALL
    try: e = K.eingang(Ek, jetzt, P, L, vl, stell(E, 'holz_reserve_soll_k') if vl else None, reserve, tq)
    except K.Nicht as x_: return {'grund': str(x_)[:80]}
    q0 = int(floor_q(jetzt).timestamp()); pp = paar(E, 'plan'); seit = max(0, int((jetzt - E['sg4_seit']).total_seconds() // 900)) if E.get('sg4_seit') is not None else 99
    an = bool(E['sg4'] and (E['verdichter'] or seit < WAERMEPLANER_ANLAUF)); e.wp0 = int(an)   # sg4_seit ist bei gerufener Pumpe der Ruf, nie eine Pause
    e.muss = fest = max(0, pp['min_lauf_viertel'] - seit) if an else 0
    for k in range(0 if an or E['sg4'] else max(0, pp['min_pause_viertel'] - seit)): e.zu_[k] = 1   # die Pause nach dem Stopp
    if not an:   # ERSTE_STUNDE_V1 (31.12.2026): Trug der Akku beim Start gerade den Mindestlauf, brach ein wenig mehr Verbrauch im Haus ihn nach 15 min ab. Sie beginnt erst, wenn Sonne und freier Akku die erste Stunde tragen
        s_ = e.soc0; stunde = e.PA + e.PB * e.t0[e.M - 1]
        for k in range(WAERMEPLANER_STUNDE):
            if max(0., s_ * e.ent - max(e.lo * e.ent, e.res[k] if e.resan else 0.)) + sum(e.g[0][k:k + 4]) >= stunde: break
            e.zu_[k] = 1; d_ = e.g[0][k]; s_ = min(e.kap, s_ + d_ * e.eta) if d_ > 0 else max(e.lo, s_ + d_ / e.ent)
    vor = m.get('plan') or {}; st = []; d = None
    if vor.get('q0') is not None and 0 <= (d := (q0 - vor['q0']) // 900) < 96:
        w = [int(x) for x in vor['wp']][d:]; f = [0] * e.N
        for k in vor['fe']:
            if 0 <= k - d < e.N: f[k - d] = 1
        w = (w + [0] * e.N)[:e.N]
        if len(w) > 1 and w[0] and not w[1] and not an: w[0] = 0
        st.append((w, f))
    ruhe = False; frist = min(WAERMEPLANER_S, plan_suche_s(WAERMEPLANER_S))
    def sauber(wp_, fe_):
        """-> (Kosten, Waermepumpe, ob gestrichen wurde): der Plan, wie die Regeln ihn uebrig lassen. Eins nach dem anderen: ohne das erste gestrichene Viertel reicht der Akku oft fuer
        die spaeteren. Was sie streichen, ist fuer die naechste Suche gesperrt."""
        w = [int(x) for x in wp_]; f = [k for k in range(N) if fe_[k]]; weg = False
        for _ in range(60):
            darf = simuliere(w[:N], f); k = next((k for k in range(WAERMEPLANER_NAH) if w[k] and not darf[k]), None)
            if k is None: break
            weg = True; w[k] = 0
            if k >= fest: e.zu_[k] = 1
        else: return None
        k = 0
        while k < N:   # zu kurze Reste
            j = k
            while j < N and w[j]: j += 1
            if 0 < j - k < pp['min_lauf_viertel'] and j < N and not (k == 0 and an): w[k:j] = [0] * (j - k); weg = True
            k = max(j, k + 1)
        return K.kosten(e, w, fe_), w, weg
    vorher = [e.zu_[k] for k in range(e.N)]
    gut = None; knapp = False
    for n_ in range(1 + WAERMEPLANER_NEU):
        z, wp, fe, voll = K.planen(e, st, (q0 // 900 % 100000) * 10 + n_, max(1.0, frist - (time.time() - t0)))
        if simuliere is None: break
        x = sauber(wp, fe)
        if x and (gut is None or x[0] < gut[0]): gut = x[0], x[1], fe
        if x and (not x[2] or x[0] < z + WAERMEPLANER_GENUG) or (knapp := time.time() - t0 > frist): break
        st = [(x[1], fe)] if x else []
    if gut and simuliere is not None and n_ and not knapp:   # gesperrt wurde neben Plaenen, die es nicht mehr gibt: was neben dem besten erlaubt ist, wird wieder frei
        w = gut[1][:N]; f = [k for k in range(N) if gut[2][k]]; frei = []
        for k in range(fest, N):
            if e.zu_[k] and not vorher[k] and not w[k]:
                y = list(w); y[k] = 1
                if k + 1 < N and not (k and w[k - 1]): y[k + 1] = 1
                if simuliere(y, f)[k]: frei.append(k)
        for k in frei: e.zu_[k] = 0
        x = None
        if frei: n_ += 1; z, wp, fe, voll_ = K.planen(e, [(gut[1], gut[2])], (q0 // 900 % 100000) * 10 + n_, max(1.0, frist - (time.time() - t0))); x = sauber(wp, fe)
        if x and x[0] < gut[0]: gut = x[0], x[1], fe
    if simuliere is not None:
        if gut is None: return {'grund': 'die Regeln lassen keinen Plan uebrig'}
        z, wp, fe = gut
    nah = next((k for k in range(e.N) if fe[k]), None); ab = next((k - d for k in vor.get('fe') or () if k >= d), None) if st and d is not None else None; ansage = False
    if ab is not None and 1 < ab < 96 and nah is not None and abs(nah - ab) > 4 and voll and e.fok[ab] and WAERMEPLANER_RUHE > 0:   # die angesagte Holz-Zeit springt nur, wenn es sich lohnt
        x = _wk_ansage(K, e, ab, wp, fe, (q0 // 900 % 100000) * 10 + 8, max(1.0, frist - (time.time() - t0)))
        y = x and ((x[0][0], x[0][1]) if simuliere is None else sauber(x[0][1], x[0][2]))
        if y and y[0] < z + WAERMEPLANER_RUHE: z, wp, fe, ansage = y[0], y[1], x[0][2], True
        elif x:
            for k in range(e.N): e.fok[k] = x[1][k]
    # FRUEH_V1: kommt heute noch Sonne und reicht der Strom fuer die erste Stunde, laeuft sie ohne Warten an. Sonst lohnt es sich gegen eine halbe Stunde warten? Ohne das schaltet jede kleine Aenderung der Vorhersage
    sofort = not an and max(e.g[0][k] for k in range(32)) > 0.   # die erste Stunde ist getragen, sonst waere der Start gesperrt
    if bool(wp[0]) != an and not sofort and voll and WAERMEPLANER_RUHE > 0:
        z2, w2, f2, v2 = _wk_warten(K, e, an, st, wp, fe, (q0 // 900 % 100000) * 10 + 9, max(1.0, frist - (time.time() - t0)))
        if v2 and simuliere is not None: y = sauber(w2, f2); v2 = y and not (an and not all(y[1][:2])); z2, w2 = y[:2] if y else (z2, w2)
        offen = float(m.get('gewartet_eur') or 0.) + max(0., z2 - z) / 2   # jedes Viertel Aufschub kostet ein wenig: zusammen hoechstens so viel, sonst schiebt er einen ganzen Sonnentag auf
        if v2 and max(offen, z2 - z) < WAERMEPLANER_RUHE: z, wp, fe, ruhe = z2, w2, f2, True; m['gewartet_eur'] = round(offen, 4)
        else: m.pop('gewartet_eur', None)
    elif m.get('gewartet_eur'): m['gewartet_eur'] = round(.5 * m['gewartet_eur'], 4)
    ruf = None
    if e.nach:   # HOLZ_NACH_BEDARF_V1: die Feuer zum endgueltigen Fahrplan, und wann Holz angesagt wird, bevor der Plan auf eines zaehlt
        x = K.feuer(e, wp); fe = [int(k in x) for k in range(e.N)]; y = K.feuer(e, wp, True); a_, b_ = (y or [e.N])[0], (x or [e.N])[0]
        if a_ < min(K.NACH_WARTE, b_):
            if b_ < 96: ruf = wp, y   # ohne Holz geht es ohnehin nicht: dann, sobald es noetig ist
            else:   # Sonne und Waermepumpe koennten es allein schaffen: nur, wenn es sich lohnt. Die Ansage bleibt stehen, solange es gleich viel kostet
                y = K.ruf(e, wp, fe, (q0 // 900 % 100000) * 10 + 7, max(1.0, frist - (time.time() - t0)))
                if y[0] < z + WAERMEPLANER_RUHE * (1 if m.get('ruf') else -1) and y[2]: ruf = y[1:]
        m['ruf'] = int(ruf is not None)
    m['plan'] = {'q0': q0, 'wp': ''.join(map(str, wp)), 'fe': [k for k in range(e.N) if fe[k]]}
    return {'wp': [int(x) for x in wp[:N]], 'feuer': [k for k in range(N) if fe[k]], 'ruf': ruf and {'wp': [int(x) for x in ruf[0][:N]], 'feuer': [k for k in ruf[1] if k < N]}, 'info': {'status': 'OK', 'eur': round(z, 2), 'fertig': bool(voll and not knapp), 'zeit_s': round(time.time() - t0, 2), 'runden': n_ + 1, 'gewartet': ruhe, 'ansage': ansage, 'gelernt': L, 'ladungen': len(m.get('ladungen') or ())}}


def waermeplaner_plan(E, jetzt, basis):
    """basis = der Regelplan (mit der Weitsicht in E) -> der Plan aus dem Kern oder None (bisheriger Weg). Der Bericht steht in E['_waermeplaner_info']. Wirft nie."""
    alt = E.get('_wk')
    for neu in (False, True):   # scheitert es, noch einmal ohne das Gelernte: ein beschaedigtes Merkblatt darf ihn nicht fuer immer anhalten
        try:
            o = _waermeplaner_plan(E, jetzt, basis)
            if neu and isinstance(E.get('_waermeplaner_info'), dict): E['_waermeplaner_info']['neu_gelernt'] = True
            return o
        except Exception as e:
            E.pop('_waermeplan', None); fehler = e
            if neu or not alt: break
            E['_wk'] = {}
    def melden(): raise fehler
    E['_wk'] = alt; E['_waermeplaner_info'] = {'status': ('RUECKFALL: %s: %s' % (type(fehler).__name__, fehler))[:160]}   # am Gelernten lag es nicht: es bleibt
    teil('waermeplan', melden); return None   # TEIL_FEHLT_V1: Plan, Sensor und Waechter sagen es


def _waermeplaner_plan(E, jetzt, basis):
    E.pop('_waermeplan', None); g_ = waermeplaner_fremd(E)
    if g_: E['_waermeplaner_info'] = {'status': 'nicht hier', 'grund': g_}; return None
    def simuliere(wp, feuer):
        E['_waermeplan'] = {'wp': wp, 'feuer': feuer}
        try: o_ = plane(E, jetzt); return [bool(a_) and b_ <= o_['decke'] + 2.0 for a_, b_ in zip(o_['R']['wp_an'], o_['R']['puffer'])]   # ueber dem Ladeziel haelt ihr Regler an
        finally: E.pop('_waermeplan', None)
    E['_reserve_q'] = True
    try: res = plane(E, jetzt).get('reserve_q')
    finally: E.pop('_reserve_q', None)
    r = waermeplaner_rechnen(E, jetzt, simuliere, res)
    if 'wp' not in r: E['_waermeplaner_info'] = {'status': 'nicht hier', 'grund': r['grund']}; return None
    for _ in range(12):   # weiter hinten: wo der Puffer ueber sein Ladeziel kaeme, laeuft sie nicht (kein neuer Plan, bis dahin rechnet er noch oft)
        E['_waermeplan'] = r; o_ = plane(E, jetzt); k = next((k for k in range(N) if r['wp'][k] and o_['R']['wp_an'][k] and o_['R']['puffer'][k] > o_['decke'] + 2.0), None)
        if k is None: break
        j = k
        while j < N and r['wp'][j]: r['wp'][j] = 0; j += 1
    E['_waermeplaner_info'] = r.pop('info'); E['_waermeplan'] = r; o = plane(E, jetzt); v = pruefe(E, o)
    if v and not pruefe(E, basis): raise RuntimeError('Regel: %s' % v[0])
    if r.get('ruf'):   # HOLZ_NACH_BEDARF_V1: angesagt wird, wann es noetig ist; gerechnet wird, als kaeme so bald niemand
        E['_waermeplan'] = dict(r, **r['ruf'])
        try: mit = plane(E, jetzt)
        finally: E['_waermeplan'] = r
        if mit.get('_holz_q') and mit.get('holz_ladung'):
            holz_ansage(o, mit, {'bis': True}); o['holz_ladung'].pop('ohne_feuer', None)
            if mit['R']['wp_an'] != o['R']['wp_an']:   # gezeigt wird das angesagte Feuer zu den Laeufen, die wirklich kommen
                E['_waermeplan'] = dict(r, feuer=r['ruf']['feuer'])
                try: mit = plane(E, jetzt)
                finally: E['_waermeplan'] = r
            o['_gezeigt'] = {k: mit['R'][k] for k in WAERME_REIHEN if k in mit['R']}   # HOLZ_EINE_ZEIT_V1
    E['_waermeplaner_info']['anders'] = sum(int(a) != b for a, b in zip(o['R']['wp_an'], r['wp']))   # Viertel, die Regeln oder der Strom des Hauses nicht zulassen
    return o
