# vt_04_z4b_text_abweichung -- Teil des Verteilers v64 (TEILER_V1, UMBAU_PLAN S5). Laeuft im Namensraum von ~/verteiler.py (exec in dessen globals),
# in der Reihenfolge der Liste _VT_TEILE dort. Nicht einzeln importieren; Schalter stehen in ~/verteiler.py.
# HALTEN_GLATT_V1 (V136, 04.12.2026, e3712a): eine Luecke im Halteblock nur frei, wenn sie mehr bringt als Ende + Beginn des Haltens (z4b_grenze mit nachbarn;
#   Schalter HALTEN_GLATT bei NETZLADEN_WECHSEL_EUR).
# PROGNOSE_APP_V1 (V138, 09.12.2026, Buendel e5512a, SCHNITT_48 Abschnitt 2; Rueckweg ein --zurueck e5512a): mit ES_IN_APP=1 (die App) ruft
#   prognose_schreiben kein influx auf (die App hat keins im PATH); Status 'AUS: ...' in prognose_status.txt, keine stderr-Zeile -- der Lernkern
#   liest dort die Plan-Dateien. Ohne ES_IN_APP wie V137.

# ---------------- V17 (25.09.2026): Z4 Teil 2 -- Lade-Drossel und Entlade-Grenze aus dem Verteiler, im SCHATTEN ----------------
# Spezifikation Par. 7 Z4: der Verteiler wird Eigentuemer der WUENSCHE (Drossel W, Grenze W), byd_manager bleibt der einzige
# Gen24-Schreiber. Zwei Tage Vergleich gegen das, was byd_manager tut (No-Op-Beweis: der Aktor ist der Gen24, ein Fehler kostet
# eine Netznacht), dann liest byd_manager die Wuensche hinter ~/byd_manager/VERTEILER_OK (eigener Zug, des Betreibers Akt).
# Die Rechenkerne wandern: drossel_proportional (byd_manager v1.2) und bloecke/zuteilen/entscheiden (ENTLADE_REGLER_V3) rechnen
# hier auf den Reihen DES PLANS. Der gewollte Unterschied: der Plan kennt die WP (sie nimmt Ueberschuss und zieht Akku) und das
# Auto; die beiden alten Rechner sehen nur PV gegen Grundlast. Gemessen 21.-25.09. (z4b_0925): Grenze in 361 Laeufen nie aktiv,
# Avoid Discharge in 400 byd-Laeufen nie, Drossel an 152 von 400. Stellt nichts; Vergleich in ~/verteiler/z4b_schatten.csv
# (nur mit --apply und nur mit frischem byd_manager-Lauf).
Z4B_ENTLADE = {'max_watt': 10000.0, 'min_spread_ct': 1.0, 'totband_kwh': 0.1}   # SPREAD_1CT_V1 (09.10.2026, Betreiber: "jeder ct zaehlt"): 3 -> 1 ct. Halten kostet bei gespeichertem Strom keinen Wirkungsgrad (Entladen jetzt oder spaeter ist derselbe Verlust); Rueckweg: 1.0 -> 3.0
Z4B_DROSSEL_MIN_W = 300.0     # = byd_manager drossel_proportional: kleinstes CHARGE_MAX-Fenster
Z4B_LUECKE_VIERTEL = 12       # 3 h ohne Ueberschuss trennen heute von morgen (byd_manager: 3 Stunden)
Z4B_UEB_MIN_KW = 0.05         # darunter zaehlt ein Viertel als ohne Ueberschuss (byd_manager)
Z4B_GLEICH_W = 300.0          # zwei Wuensche gelten als gleich bis zu diesem Abstand (gesetzt: drei Drossel-Stufen zu 100 W)
Z4B_IST_MAX_MIN = 20.0        # byd_manager laeuft 2-59/15 (= REVERT 20 min); aelter -> kein Vergleich
Z4B_KOPF = ['ts', 'soc', 'ladeziel', 'drossel_wunsch', 'drossel_ist', 'drossel_gleich', 'grenze_wunsch', 'grenze_ist', 'grenze_gleich',
            'ist_modus', 'drossel_grund', 'grenze_grund']


def platz_besetzt(p_):
    """OHNE_PLATZ_V1 (V118, Block U2b): hat_platz, aber wirft nie -- ein unlesbarer Standort gilt als besetzt (gefragt wie V117, nie 'kein Ding')."""
    try:
        return hat_platz(p_)
    except Exception:
        return True


def _z4b_fremd(e):
    """AKKU_RESERVE_FREMD_V1 (V156): fehlt etwas, das nur der Referenzstandort hat? Home Assistant kennt es nicht (HTTP 404) UND der Standort erklaert seine Akku-Vorlagen als fehlend. Wirft nie."""
    try:
        return bool(_REGLER_OHNE and 'HTTP 404' in str(e) and ohne_vorlage_eids() & {ent(k_) for k_ in _REGLER_MARKE['akku']})
    except Exception:
        return False


_AKKU_EIGEN = True   # AKKU_EIGEN_V1 (V161). Rueckweg: sed -i 's/^_AKKU_EIGEN = True/_AKKU_EIGEN = False/' verteiler_teile/v163/vt_04_z4b_text_abweichung.py


def akku_auftrag(ab, jetzt):
    """AKKU_EIGEN_V1 (V161): was die App dem Hausakku fuer das laufende Viertel zuletzt selbst aufgetragen hat (Datei _AB_DATEI, danach stellt ihr Treiber) ->
    {'grenze_w': W|None, 'netzladen': bool, 'lade_w': W (nur bei einer Netzladung)}, oder None (keine gueltige Zeile fuer jetzt). An einem fremden Haus gibt es den Akku-Manager des Referenzstandorts nicht;
    ohne dieses Wissen begann jeder Plan, als staende der Akku frei: Halten wechselte an einem Abend elfmal, eine Nachtladung zerfiel in fuenf Stuecke. Es gilt dieselbe
    Frist wie im Treiber (basis/treiber_hausakku.py: hoechstens 30 min alt, 5 min Zukunft, Plan OK). Rein, wirft nie."""
    try:
        import re; j = jetzt.timestamp(); alt = j - parse_iso(ab['stand']).timestamp()
        if not str(ab.get('status')).startswith('OK') or not re.match(r'OK\b', str(ab.get('plan_status'))) or not -300.0 <= alt <= 1800.0:   # was der Treiber verwirft, stellt niemand
            return None
        for z in ab['stellwege']['hausakku']['zeilen']:
            if parse_iso(z['ab']).timestamp() <= j < parse_iso(z['bis']).timestamp():   # echte Zeit, nicht Wanduhr (Umstellnacht)
                zs = z.get('zusatz') or {}; g = zs.get('entladen_max_w')
                return {'grenze_w': None if g is None else float(g), 'netzladen': zs.get('ladeleistung_w') is not None, **({} if zs.get('ladeleistung_w') is None else {'lade_w': zs['ladeleistung_w']})}   # lade_w: LADEN_RUHIG_V1
    except Exception:
        pass
    return None


def akku_auftrag_lesen(jetzt):
    """AKKU_EIGEN_V1: die letzte eigene Absicht vom Datentraeger -> akku_auftrag | None. Liest nur, wirft nie."""
    try:
        with open(os.path.join(os.path.expanduser('~'), 'verteiler', _AB_DATEI), encoding='utf-8') as fh:
            return akku_auftrag(json.load(fh), jetzt)
    except Exception:
        return None


def lese_z4b(ha, E):
    """V17: was byd_manager gerade tut, dazu die Marge. Wirft NIE; fehlt etwas, steht es im z4b_status (AUSFALL)."""
    z = {'status': 'OK', 'byd': None, 'band': None, 'ladefaktor': None}
    if 'hausakku' in (E.get('dinge_null') or ()) and not E.get('akku_blind'):   # SPEICHER_SUMME_V1 (V111): ohne Hausspeicher gibt es keinen Akku-Manager -- nicht gefragt, kein AUSFALL
        z['status'] = 'OK: kein Hausakku (%s)' % DINGE_NULL_TEXT
    elif not platz_besetzt('hausakku'):   # OHNE_PLATZ_V1 (V118): ein Hausspeicher ohne Platz hat keinen Akku-Manager -- nicht gefragt, kein AUSFALL
        z['status'] = 'OK: kein Akku-Manager (Speicher ohne Platz)'
    elif akku_nicht_stellen(E):   # AKKU_BLIND_V1
        z['status'] = 'OK: ' + AKKU_BLIND_KURZ
    else:
        try:
            b = ha.state(ent('aus.byd_manager_modus')); ba = b.get('attributes') or {}
            z['byd'] = {'modus': str(b['state']), 'drossel_w': ba.get('drossel_w'), 'regler_w': ba.get('regler_w'),
                        'regler_betrieb': str(ba.get('regler_betrieb')), 'lauf': ba.get('lauf'),
                        'fenster_w': (ba.get('fenster') or {}).get('leistung_w') if isinstance(ba.get('fenster'), dict) else None,   # LADEN_RUHIG_V1: mit welcher Leistung?
                        'fenster_art': (ba.get('fenster') or {}).get('art') if isinstance(ba.get('fenster'), dict) else None}   # NETZLADEN_GLATT_V1: laedt er gerade aus dem Netz?
        except Exception as e:
            z['status'] = ('AUSFALL: byd_manager nicht lesbar (%s)' % e)[:200]
            if _z4b_fremd(e):
                z['status'] = 'OK: kein eigener Akku-Manager an diesem Standort'   # AKKU_RESERVE_FREMD_V1 (V156): der Treiber der App folgt den Viertel-Wuenschen selbst
                if _AKKU_EIGEN: z['eigen'] = akku_auftrag_lesen(now_tz())   # AKKU_EIGEN_V1
    for k, eid in (('band', ent('regler.pv_guete_p25')),):   # LADEFAKTOR_FEST_V1 (V109, Div. 350): den Helfer input_number.byd_ladefaktor gibt es in HA nicht -- gelesen wurde nie ein Wert; z['ladefaktor'] bleibt None, z4b_marge nimmt dann wie bisher 1,3
        try:
            z[k] = float(ha.state(eid)['state'])
        except Exception as e_b:
            z[k] = Z4_PV_FAKTOR if _z4b_fremd(e_b) else None   # AKKU_RESERVE_FREMD_V1 (V156): den Regler gibt es nur am Referenzstandort -- dieselbe Vorsicht (25 % der Tage liegen darunter), sonst rechnete die Reserve nie
    E['z4b_in'] = z
    lese_anschluss(E)   # ANSCHLUSS_V1
    return z


def lese_anschluss(E):
    """ANSCHLUSS_V1 (BAU_2026-12-90): E['anschluss_kw'] = mehr soll das Haus nicht aus dem Netz ziehen, wenn der Akku daraus laedt (Einstellung netz_max_kw);
    None = nicht eingetragen, gerechnet wie ohne. Wirft nie: unlesbar -> 0 kW, der Akku laedt nicht aus dem Netz, der Grund steht in anschluss_status.
    E['anschluss_last_kw'] = dieselbe Grenze fuer alles andere, was die App legt (gilt auch, wo der Akku nie aus dem Netz laedt); unlesbar -> None, die Treiber passen jede Minute auf."""
    E['anschluss_kw'], E['anschluss_last_kw'], E['anschluss_status'] = None, None, 'OK'
    try:
        from basis import anschluss as _an
        E['anschluss_kw'] = _an.grenze_kw(_VT_ANLAGE); E['anschluss_last_kw'] = _an.last_grenze_kw(_VT_ANLAGE)
    except Exception as e_:
        E['anschluss_kw'], E['anschluss_status'] = 0.0, ('AUSFALL: Grenze am Hausanschluss nicht lesbar (%s)' % e_)[:120]


def z4b_marge(band, eta, ladefaktor):
    """= byd_manager marge_faktor (GUETE_QUELLE_V1): f = 1/(Band x eta), 1..3; Band unlesbar -> byd_ladefaktor (1..3), fehlt auch
    der -> 1,3 (der num()-Default in byd_manager)."""
    try:
        b = float(band); e = float(eta)
    except (TypeError, ValueError):
        b, e = -1.0, -1.0
    if 0.5 <= b <= 1.2 and 0.5 <= e <= 1.0:
        f_ = max(1.0, min(3.0, 1.0 / (b * e)))
        return f_, 'Marge %.2f = 1/(Band %.2f x eta %.3f)' % (f_, b, e)
    try:
        lf = max(1.0, min(3.0, float(ladefaktor)))
    except (TypeError, ValueError):
        lf = 1.3
    return lf, 'Marge %.2f aus byd_ladefaktor (Band unlesbar: %s)' % (lf, band)


def z4b_drossel(E, out, f_, k=0):
    """-> (watt|None, grund). byd_manager drossel_proportional auf der Ueberschuss-Reihe DES PLANS: was nach Haushalt, WP und Auto
    bleibt (Akku-Laden + Heizstab + Export). Rest x f verteilt sich auf den Ueberschuss bis zur Nacht; der Mittag laedt am meisten.
    V22: k = Viertel ab jetzt; ab k >= 1 gilt der SoC des Plans am Anfang des Viertels und die Reihe ab k."""
    R = out['R']
    if NETZ_WP and k in set(out.get('pflicht') or ()) and R['wp_el'][k] > 1e-9 and k not in (out.get('_akku_wp') or ()):   # NETZ_WP_V1: Grenze 0 W hat Vorrang (byd_manager: Drossel ueberstimmt sie)
        return None, 'frei: Pflicht-Lauf aus dem Netz, der Akku haelt'
    soc_pct = E['soc_pct'] if k == 0 else R['soc'][k - 1] / kap_plan(E) * 100.0
    rest_dc = max(0.0, E['deckel_pct'] - soc_pct) / 100.0 * E['kap_kwh']
    _sp = laden_spaet_an(E)   # LADEN_SPAET_V1
    if E.get('mitte_ziel') and E['deckel_pct'] < 100.0 and (rest_dc < SPAET_REST_KWH or E.get('mitte_zu') and soc_pct >= E['deckel_pct'] - MITTE_WIEDER_PCT - (1.0 if k else 0.0)):   # AKKU_MITTE_V1: das Ladeziel stellt hier kein anderer; ab k 1 ein Punkt mehr, denn der Ladestand kommt gerundet, der Plan rechnet genau (47 gegen 46,9 schaltete jede Viertelstunde)
        return 0.0, 'Ladeziel %d %% erreicht: morgen f\u00fcllt die Sonne ihn wieder' % round(E['deckel_pct'])
    if rest_dc < (SPAET_REST_KWH if _sp else 0.4):
        return None, 'praktisch voll - keine Drossel'
    ueb = [(R['akku_ein'][i] + R['ohm'][i] + R['export'][i]) / DT_H for i in range(k, N)]
    s = 0.0; luecke = 0
    for u in ueb:
        if u <= Z4B_UEB_MIN_KW:
            luecke += 1
            if luecke >= Z4B_LUECKE_VIERTEL:
                break
            continue
        luecke = 0; s += u * DT_H
    if s <= 0.05 or ueb[0] <= Z4B_UEB_MIN_KW:
        return None, 'kein Ueberschuss-Fenster - keine Drossel'
    _ei = out.get('einsp')   # EINSPEISE_WERT_V1
    if _ei is not None and (soc_pct / 100.0 * kap_plan(E) if k == 0 else R['soc'][k - 1]) < R['floor_eff'][k] - 1e-6: _ei = None   # unter der Untergrenze wartet er nicht: die alte Regel
    _g, _w = einsp_drossel(_ei, [0.0] * k + ueb, k, rest_dc * f_, None if _ei is None else [x / DT_H for x in R['pv']])   # EINSPEISE_WERT_V1
    if _g:
        return _w, ('Laden frei: hier bringt Einspeisen am wenigsten' if _w is None else 'Laden wartet: Platz fuer die Sonne, die sonst nichts einbringt' if _w == 0.0 else
                    'Laden nach dem Wert der Einspeisung: %.0f W von %.1f kW jetzt' % (_w, ueb[0]))
    if _sp:   # LADEN_SPAET_V1
        _kp = kap_plan(E); _sj = soc_pct / 100.0 * _kp
        if _sj < (R.get('floor_eff') or [0.0] * N)[k] - 1e-6:
            return None, 'Laden frei: unter der Untergrenze wartet er nicht'
        if (R.get('auto') or [0.0] * N)[k] > 1e-9:   # wie im Wasserfall: laedt das Auto, gilt keine Drossel
            return None, 'Laden frei: das Auto nimmt gerade von der Sonne'
        _nl = R.get('netzladen') or [0.0] * N   # nach dem gemeinsamen Plan steckt das Netzladen in akku_ein -- es ist keine Sonne, auf die er warten kann
        w = laden_spaet_w(E, [max(0.0, u - _nl[k + i] / DT_H) for i, u in enumerate(ueb)], [x / DT_H for x in R['pv'][k:]], _sj, E['deckel_pct'] / 100.0 * _kp, _kp, R.get('auto') or [0.0] * N, akku_stark())
        return w, ('Laden zuegig: die Sonne reicht spaeter nicht sicher (Platz %.1f kWh, %.1f kWh Ueberschuss im Plan)' % (rest_dc, s) if w is None else
                   'Laden spaeter: Platz %.1f kWh, die Sonne danach reicht auch zur Haelfte (%.1f kWh Ueberschuss im Plan)' % (rest_dc, s) if w <= Z4B_DROSSEL_MIN_W else
                   'Laden sanft: %.0f W von %.1f kW, Platz %.1f kWh bis zum Abend' % (w, ueb[0], rest_dc))
    if laden_frei(E):   # LADEN_FREI_V1
        return None, 'Laden frei: %.1f kWh Platz, %.1f kWh Ueberschuss im Plan' % (rest_dc, s)
    anteil = min(1.0, rest_dc * f_ / s)
    if anteil >= 0.999:
        return None, 'Plan knapp (Rest %.1f kWh x f%.2f >= %.1f kWh Ueberschuss) - ungedrosselt laden' % (rest_dc, f_, s)
    w = max(Z4B_DROSSEL_MIN_W, round(anteil * ueb[0] * 1000.0 / 100.0) * 100.0)
    return w, 'Laden proportional: Rest %.1f kWh x f%.2f auf %.1f kWh Ueberschuss im Plan -> %d%% von %.1f kW jetzt' % (
        rest_dc, f_, s, round(anteil * 100), ueb[0])


def _z4b_bloecke(pool, pool0):
    """= ENTLADE_REGLER_V3 bloecke_bilden: maximale Folgen von Vierteln, in denen der Vorrat nicht steigt -> [(start, ende, vorrat)]."""
    n = len(pool); bl = []; i = 0
    while i < n:
        vorher = pool0 if i == 0 else float(pool[i - 1])
        if float(pool[i]) > vorher + 1e-9:
            i += 1
            continue
        s = i
        while i < n:
            vorher = pool0 if i == 0 else float(pool[i - 1])
            if float(pool[i]) > vorher + 1e-9:
                break
            i += 1
        bl.append((s, i, max(0.0, pool0 if s == 0 else float(pool[s - 1]))))
    return bl


def _z4b_zuteilen(bl, defizit, preis, nach_preis):
    """= ENTLADE_REGLER_V3 zuteilen (reserve 0): je Block den Vorrat auf die Defizit-Viertel, teuerstes zuerst oder chronologisch."""
    n = len(defizit); zut = [0.0] * n; blk = [-1] * n
    for nr, (s, e, vorrat) in enumerate(bl):
        rest = max(0.0, vorrat)
        kand = [i for i in range(s, min(e, n)) if defizit[i] > 1e-9]
        for i in range(s, min(e, n)):
            blk[i] = nr
        if nach_preis:
            kand.sort(key=lambda i: (-float(preis[i]), i))
        for i in kand:
            g = min(defizit[i], rest); zut[i] = g; rest -= g
            if rest <= 1e-9:
                rest = 0.0
    return zut, blk


def _z4b_ersparnis(bl, blk, zut, defizit, preis):
    """= ENTLADE_REGLER_V3 ersparnis_der_stunde fuer das laufende Viertel -> (verschoben_kwh, mittelpreis_empfaenger|None, eur)."""
    v = max(0.0, defizit[0] - zut[0])
    if v <= 1e-9 or blk[0] < 0:
        return 0.0, None, 0.0
    s, e, _ = bl[blk[0]]
    empf = sorted(((float(preis[i]), zut[i]) for i in range(s, e) if i != 0 and zut[i] > 1e-9 and float(preis[i]) > float(preis[0])),
                  key=lambda t: -t[0])
    offen = v; summe = 0.0; menge = 0.0
    for p_, m in empf:
        nimm = min(m, offen); summe += p_ * nimm; menge += nimm; offen -= nimm
        if offen <= 1e-9:
            break
    if menge <= 1e-9:
        return v, None, 0.0
    pe = summe / menge
    return v, pe, (pe - float(preis[0])) * menge


def _z4b_voll_ende(pool, pmax, ueber):
    """VOLL_HORIZONT_V1: das erste Viertel, in dem der Akku im Plan an der Decke steht UND Ueberschuss uebrig bleibt (Heizstab oder
    Export) -- dort verfiele gehaltene Energie. Ein SoC ueber der Decke ohne Ueberschuss (Ladeziel abends gesenkt) ist nicht voll
    (Review 10.10.). -> Ende des Segments (exklusiv); sonst len(pool). Rein."""
    for i, x in enumerate(pool):
        if x >= pmax - VOLL_EPS_KWH and ueber[i] > 1e-6:
            return i
    return len(pool)


def _z4b_zuteilen_voll(pool0, ein, defizit, preis, e):
    """VOLL_HORIZONT_V1: Vorrat + Zufluss im Segment [0, e) nach Preis auf die Defizit-Viertel, teuerstes zuerst (bei gleichem Preis
    das fruehere). Ein Viertel bekommt nur Energie, die bis dahin im Akku ist: fuer jedes t gilt Summe der Zuteilung bis t <=
    Vorrat + Zufluss bis t. Die Schranken sind geschachtelt (laminar), gierig nach Preis ist darunter optimal.
    -> (zut, rest) mit rest[t] = Akku ueber der Grenze nach Viertel t unter dieser Zuteilung. Rein."""
    rest = []; s = pool0
    for i in range(e):
        s += ein[i]; rest.append(s)
    zut = [0.0] * e
    for j in sorted((i for i in range(e) if defizit[i] > 1e-9), key=lambda i: (-float(preis[i]), i)):
        g = min(defizit[j], min(rest[j:e]))
        if g <= 1e-12:
            continue
        zut[j] = g
        for t in range(j, e):
            rest[t] -= g
    return zut, rest


AKKU_PLATZ = True   # AKKU_PLATZ_V1 (V167, 24.12.2026): Rueckweg sed -i 's/^AKKU_PLATZ = True/AKKU_PLATZ = False/' (Ordner v168, diese Datei) -- dann wie V166


def _z4b_zuteilen_platz(pool0, ein, defizit, preis, e, pmax):
    """AKKU_PLATZ_V1: wie _z4b_zuteilen_voll, dazu die Decke: Nach jedem Viertel mit Ladung ist hoechstens pmax im Akku, was nicht mehr passt, verfaellt. Damit gilt fuer jeden
    Zeitraum nach einer Ladung: Zuteilung <= pmax + Zufluss darin; ab jetzt: <= Vorrat + Zufluss. Diese Mengen bilden ein Polymatroid (Fluesse aus dem Akku), darum ist teuerstes zuerst
    das Optimum. Rein. -> zut"""
    voll, frei_ab, x = [], [], 0.0   # voll[t] = Zufluss minus Zuteilung bis t; frei_ab[t] = dasselbe, nur wo die Decke greifen kann
    for i in range(e):
        x += ein[i]; voll.append(x); frei_ab.append(x if ein[i] > 1e-12 else -math.inf)
    zut = [0.0] * e
    for j in sorted((i for i in range(e) if defizit[i] > 1e-9), key=lambda i: (-float(preis[i]), i)):
        g = min(defizit[j], min(voll[j:]) + min(pool0, pmax - max(frei_ab[:j], default=-math.inf)))
        if g <= 1e-12:
            continue
        zut[j] = g
        voll[j:] = [y - g for y in voll[j:]]; frei_ab[j:] = [y - g for y in frei_ab[j:]]
    return zut


def _z4b_segment(out, k, eta, pool0, defizit, pmax):
    """AKKU_PLATZ_V1 -> (Zufluss je Viertel ab k in kWh im Akku, Ende). Ende (exklusiv) = nach dem ersten Viertel, in dem der Akku auch dann voll wird, wenn er bis dahin alles abgibt, was er
    kann: Was danach kommt, haengt nicht mehr davon ab, was davor gehalten wurde. Bis dahin zaehlt als Zufluss auch, was der Plan nur einspeist oder verheizt, weil der Akku voll ist: Hat er
    vorher mehr abgegeben, laedt er es. Rein."""
    R = out['R']; fl = out.get('floor_haus_kwh', out['floor_kwh']); lim = P['akku_p_max_kw'] * DT_H; ein = []
    for i in range(k, N):
        x = R['akku_ein'][i]
        if R['soc'][i] - fl >= pmax - VOLL_EPS_KWH:
            x = max(x, min(lim, x + R['export'][i] + R['ohm'][i]))
        ein.append(x * eta)
    x = pool0
    for t, y in enumerate(ein):
        x += y; x -= min(defizit[t], x)
        if y > 1e-12 and x > pmax + 1e-9:
            return ein, t + 1
    return ein, N - k


def _z4b_bestes(E, out, k, pool0, pool, defizit, pr, pmax):
    """-> (Zufluss, Zuteilung nach Preis, Ende des Segments, voll) -- die eine Rechnung hinter _z4b_grenze_voll und _glatt_gewinn. voll = Index des Viertels ab k, in dem der Akku voll ist"""
    if AKKU_PLATZ:
        ein, e = _z4b_segment(out, k, E['eta'], pool0, defizit, pmax)
        return ein, _z4b_zuteilen_platz(pool0, ein, defizit, pr, e, pmax), e, e - 1 if e < N - k else e
    ein = [out['R']['akku_ein'][i] * E['eta'] for i in range(k, N)]
    e = _z4b_voll_ende(pool, pmax, [out['R']['export'][i] + out['R']['ohm'][i] for i in range(k, N)])
    for _ in range(8 if e else 0):   # endet das Segment frueher, weil Ladung nicht mehr passt
        zut, rest = _z4b_zuteilen_voll(pool0, ein, defizit, pr, e)
        ueber = next((t for t in range(e) if ein[t] > 1e-12 and rest[t] > pmax + 1e-9), None)   # verloren geht nur Ladung, die nicht mehr passt
        if ueber is None:
            break
        e = max(1, ueber)
    return ein, zut if e else [], e, e


def _z4b_ohne_jetzt(pool0, ein, defizit, pr, e, pmax, zc0):
    """dieselbe Zuteilung, wenn das erste Viertel zc0 schon bekommen hat (chronologisch)"""
    x = pool0 + ein[0] - zc0; ein_, def_ = [0.0] + list(ein[1:e]), [0.0] + list(defizit[1:e])
    if not AKKU_PLATZ:
        return _z4b_zuteilen_voll(x, ein_, def_, pr, e)[0]
    return _z4b_zuteilen_platz(min(x, max(pmax, pool0 - zc0)) if ein[0] > 1e-12 else x, ein_, def_, pr, e, pmax)


NACHKAUF = True   # NACHKAUF_V1 (23.12.2026): Rueckweg sed -i 's/^NACHKAUF = True/NACHKAUF = False/' (Ordner v164, diese Datei) -- dann wie V163
NACHKAUF_VORTEIL_EUR = 0.02   # so viel muss der Plan mit der Regel billiger sein, sonst gilt der ohne sie


def _nachkauf_preise(E, out, k, pr, defizit, fl):
    """NACHKAUF_V1 (23.12.2026): was eine gehaltene kWh in den Vierteln nach k wert ist (EUR/kWh, Index ab k). Darf der Akku aus dem Netz
    laden, ersetzt eine Nachladung im billigen Fenster davor die gehaltene kWh: Sie ist dort hoechstens so viel wert wie diese Nachladung
    (Preis durch Wirkungsgrad, Verschleiss, Mindestgewinn) -- sonst hebt der Akku abends zu 34 ct Strom auf, den er nachts zu 24 ct laedt.
    Preis der Nachladung = das teuerste der billigsten Viertel, die zusammen den Bedarf bis dorthin tragen (hoechstens eine volle Ladung).
    Ein Fenster zaehlt nur, wo netzladen_im_plan auch laedt: Platz neben der Sonne und unter der Anschlussgrenze fuer NETZLADEN_MIN_KWH, und nur mit
    bekanntem Preis (ein wiederholter oder vorhergesagter kann noch anders kommen). Vor dem ersten Fenster gilt der Netzpreis. Rein bis auf out['_nk']."""
    if not NACHKAUF or out.get('_nachkauf_aus') or not netzladen_geht() or E.get('preis_ohne') or (_OPT_NETZ and E.get('optimierung') == 'netz'):
        return pr
    R = out['R']; wp, an, auto, export, ohm, netz, sonne = ((R.get(x) or [0.0] * N) for x in ('wp_el', 'wp_an', 'auto', 'export', 'ohm', 'netz', 'akku_ein'))
    from bisect import insort
    nl = R.get('netzladen') or [0.0] * N   # nach netzladen_im_plan steckt sie schon in Netz und Akku: zaehlt als frei
    pq = out.get('preis_q') or ()
    eta = float(E['eta']); zyk = float(P['opt_zyklus_eur_kwh']); marge = NETZLADEN_MARGE_CT / 100.0
    abw = set(out.get('_akku_wp') or ()); p_max = _nl_max_kw(E) * DT_H; nl_min = P['akku_p_max_kw'] * DT_H if _nl_voll() else 0.0; ak = E.get('anschluss_kw')
    if ak is not None:
        from basis import anschluss as _an
        ak = _an.plan_kw(ak)
    voll = max(0.0, out['deckel_kwh'] - fl) / eta
    wert = list(pr); laden = []; bedarf = []   # laden: (Preis, kWh) der Fenster vor j; bedarf: (Preis, kWh) der Viertel bis j; beide nach Preis sortiert
    for j in range(1, len(pr)):
        i = k + j
        if defizit[j] > 1e-9:
            insort(bedarf, (pr[j], defizit[j] / eta))
            if laden:
                b_ab = [0.0]   # b_ab[n] = Bedarf der n teuersten Viertel
                for _q, b in reversed(bedarf):
                    b_ab.append(b_ab[-1] + b)
                offen = 0.0; n = len(bedarf); c = None
                for p_, m in laden:   # billigstes zuerst: reicht die Ladung bis zu diesem Preis fuer alles, was sie bis j traegt?
                    offen += m
                    while n and bedarf[len(bedarf) - n][0] * eta - p_ - zyk * eta < marge:   # lohnt zu diesem Preis nicht mehr
                        n -= 1
                    if offen >= min(voll, b_ab[n]) - 1e-9:
                        c = p_; break
                if c is not None and c / eta + zyk + marge < pr[j]:
                    wert[j] = c / eta + zyk + marge
        if (i in abw or (wp[i] <= 1e-9 and not an[i])) and auto[i] <= 1e-9 and export[i] <= 1e-6 and ohm[i] <= 1e-6 and not (i < len(pq) and pq[i] in ('wiederholt', 'prognose')):
            frei_ = p_max if ak is None else ak * DT_H - netz[i] + nl[i]
            m = min(p_max - sonne[i] + nl[i], frei_)
            if m >= NETZLADEN_MIN_KWH and (ak is None or frei_ >= nl_min - 1e-9):   # EVCC_NETZLADEN_V1: evcc laedt nur mit voller Leistung
                insort(laden, (pr[j], m))
    if '_nk' in out and wert != pr:
        out['_nk'].append(k)
    return wert


def _plan_eur(E, out):
    """NACHKAUF_V1: was der fertige Plan kostet (EUR): Netz, minus Einspeisung, plus Verschleiss, minus der Rest im Akku zum billigsten Preis. Nur zum Vergleich zweier Plaene. Rein."""
    R = out['R']; pr = [float(x) / 100.0 for x in out['preis']]
    return (sum(a * b for a, b in zip(R['netz'], pr)) - einsp_summe(out.get('einsp'), R['export']) + float(P['opt_zyklus_eur_kwh']) * sum(R['akku_aus'])
            - max(0.0, min(pr)) / float(E['eta']) * R['soc'][-1])


def halten_und_laden(E, out):
    """LADE_GEMESSEN_V1 um NACHKAUF_V1: wie schnell der Akku wirklich laedt, gilt fuer beide Rechnungen; danach der Merkzettel fuer den naechsten Plan. Wirft nie."""
    E.pop('lade_ist', None); ist = teil('lade_gemessen', lambda: lade_gemessen(E, out.get('jetzt')))
    if ist is not None: E['lade_ist'] = ist
    E['_gem_bis'] = time.time() + plan_gemeinsam_s(GEM_ZUSAMMEN_S)   # GEM_FRIST_V1 (vt_12)
    out = teil_plan('gem_auto', gem_auto_planen, E, out)   # GEMEINSAM_AUTO_V1 (vt_15): lohnt es sich, ein Auto jetzt aus dem Netz vorzuladen; nur wo die App den Rahmen fuer evcc stellt, sonst unveraendert
    out = teil_plan('gem_geraete', gem_geraete_planen, E, out)   # GEMEINSAM_GERAETE_V1 (vt_14): angemeldete Haushaltsgeraete auf ihren gemeinsamen Start, als Last im Plan; ohne Anmeldung unveraendert
    out = teil_plan('gem_waerme', gem_waerme_rufen, E, out)   # GEMEINSAM_WAERME_V1 (vt_13): Waermepumpe, Puffer, Boiler, Holz und Heizstab aus einer Rechnung; wo es nicht besser geht, unveraendert
    zu_ = []; o = teil_plan('gem_strom', gem_strom, E, out, zu_.append)   # GEMEINSAM_V1 (vt_12): beide Akkus in einer Rechnung; None = der bisherige Weg
    if zu_: out = zu_[0]   # TEIL_FEHLT_V1: der Plan von davor, weiter auf dem bisherigen Weg
    if o is None: o = teil_plan('halten', lambda E_, o_: halten_nach_laden(o_, _halten_und_laden(E_, o_)), E, out, lambda o_: dict(o_, halten=_teil_halten(), netzladen=_teil_halten()))
    teil('gem_waerme', lambda: gem_waerme_melden(E, o))   # WAERME_MELDEN_V1 (vt_13)
    teil('lade_gemessen', lambda: lade_merken(E, o)); E.pop('_gem_bis', None)
    return o


_teil_halten = lambda: {'status': 'FEHLER: nicht gerechnet', 'viertel': 0, 'kwh': 0.0, 'eur': 0.0, 'erstes': None}   # TEIL_FEHLT_V1
HALTEN_NACH_LADEN = True      # HALTEN_NACH_LADEN_V1 (V165): Rueckweg sed -i 's/^HALTEN_NACH_LADEN = True/HALTEN_NACH_LADEN = False/' (Ordner v165, diese Datei)


def halten_nach_laden(out, o):
    """HALTEN_NACH_LADEN_V1 (V165): halten.liste entsteht vor der Netzladung. Wo der Akku danach doch abgibt (dafuer hat er geladen), haelt er nicht, und das Viertel faellt aus der Liste.
    Sonst galt es der Steuerung als gehaltener Nachbar: Die Luecke davor wurde geglaettet, und der Akku blieb ein Viertel nach dem anderen gesperrt, obwohl der Plan ihn abgeben laesst
    (zehn echte Plaene: 162 von 220 solchen Vierteln galten als gehalten; das laufende Viertel traf es in 227 Laeufen vom 21. bis 23.12. nie). viertel, kwh und erstes ziehen mit. Ohne Netzladung unveraendert. Wirft nie."""
    try:
        h = o.get('halten') or {}; R = o['R']; nl = R.get('netzladen')
        if not HALTEN_NACH_LADEN or not h.get('liste') or not nl or max(nl) <= 1e-9:
            return o
        ab = dict((iso(q), R['akku_aus'][i]) for i, q in enumerate(o['q']))
        li = [z for z in h['liste'] if ab[z[0]] <= float(z[1]) * DT_H / 1000.0 + 1e-3]   # die Grenze steht in ganzen Watt
        if len(li) < len(h['liste']):
            kwh = sum(max(0.0, R['netz'][i] - nl[i] - out['R']['netz'][i]) for i in range(N))
            o['halten'] = dict(h, viertel=len(li), kwh=round(kwh, 2), erstes=li[0][0] if li else None, liste=li)
    except Exception:   # noqa: BLE001 -- im Zweifel die Liste wie vorher
        pass
    return o


def _halten_und_laden(E, out):
    """NACHKAUF_V1: Halten und Netzladen. Greift die Regel irgendwo, wird bis zum Ende auch ohne sie gerechnet; sie gilt nur, wenn der ganze Plan damit mindestens
    NACHKAUF_VORTEIL_EUR billiger ist -- so bleibt der Akku nie leer, weil eine erhoffte Nachladung doch nicht in den Plan passt. -> out wie netzladen_im_plan. Wirft nie."""
    nk = []
    a = netzladen_im_plan(E, halten_im_plan(E, dict(out, _nk=nk)))
    a.pop('_nk', None)
    if not nk:
        return a
    b = netzladen_im_plan(E, halten_im_plan(E, dict(out, _nachkauf_aus=True)))
    try:
        gut = [str((x.get(y) or {}).get('status')).startswith('OK') for x in (a, b) for y in ('halten', 'netzladen')]
        if all(gut[:2]) and _plan_eur(E, a) <= _plan_eur(E, b) - NACHKAUF_VORTEIL_EUR:
            return a
    except Exception:   # noqa: BLE001 -- im Zweifel der Plan ohne die Regel
        pass
    return b


def _z4b_grenze_voll(E, out, k, pool0, pool, defizit, pr, fl):
    """VOLL_HORIZONT_V1 (10.10.2026, Betreiber: "ich haette erwartet dass er wenigstens sicher den bissl strom der in den akku reinkam
    fuer abend speichert wo es ja sehr offenbar deutlich teurer war"): eine kWh im Akku ist so viel wert wie das teuerste Netz-Viertel,
    bevor der Akku das naechste Mal voll waere -- nicht nur bis zur naechsten PV-Ladung. Laedt die Sonne den Akku nicht voll, kommt
    ihre Ladung obendrauf, und Halten kostet nichts (10.10.: der Akku kam nie ueber 16,5 %, gab mittags zu 17,2 ct ab und stand ab
    17:45 bei 31-38 ct leer). Segment = bis zum ersten Vollwerden im Plan. Sonst wie V46: Spread, Totband, nie bei WP oder Auto (z4b_grenze davor).
    AKKU_PLATZ_V1 (V167, Betreiber 24.12.2026: "warum ist der akku jetzt bei 18 ct freigegeben und nachher bei ueber 20 ct gesperrt"): Passt das Gehaltene mittags nicht neben die
    Sonne, wird nur so viel Platz gemacht, wie fehlt, und zwar in den teuersten Vierteln davor. Bis V166 endete die Rechnung am Ueberlauf: Aller Vorrat bis dorthin galt als
    verfallend, und auch das billigste Viertel gab ab."""
    p = Z4B_ENTLADE
    pmax = max(0.0, out['deckel_kwh'] - fl)
    zc0 = min(defizit[0], max(0.0, pool0 + out['R']['akku_ein'][k] * E['eta']))
    if zc0 <= 1e-9:
        return None, 'frei: der Akku gibt hier ohnehin nichts ab (Vorrat leer)'
    pr = _nachkauf_preise(E, out, k, pr, defizit, fl)   # NACHKAUF_V1
    ein, zut, e, voll = _z4b_bestes(E, out, k, pool0, pool, defizit, pr, pmax)
    if voll == 0:
        return None, 'frei: der Akku ist im Plan jetzt voll'
    hz = ('bis voll %s' % out['q'][k + voll].strftime('%H:%M')) if k + voll < N else 'Akku im Plan nicht voll'
    if zut[0] >= zc0 - p['totband_kwh'] * DT_H:
        return None, 'frei: Vorrat deckt dieses Viertel (%.2f von %.2f kWh, %s)' % (zut[0], defizit[0], hz)
    v = max(0.0, zc0 - zut[0])   # was der Akku hier weniger gibt als chronologisch
    # wohin es wirklich geht: dieselbe Zuteilung mit Viertel 0 zuerst bedient (chronologisch) -- die Differenz in den anderen Vierteln
    zf = _z4b_ohne_jetzt(pool0, ein, defizit, pr, e, pmax, zc0)
    menge = 0.0; summe = 0.0
    for i in range(1, e):
        dz = zut[i] - zf[i]
        if dz > 1e-9:
            menge += dz; summe += dz * float(pr[i])
    if menge <= 1e-9:
        return None, 'frei: Vorrat reicht nicht, aber kein teureres Viertel bis zum Vollwerden (%s)' % hz
    pe = summe / menge
    spread = (pe - float(pr[0])) * 100.0
    if spread < p['min_spread_ct']:
        return None, 'frei: Bagatelle (%.1f ct unter Schwelle %.1f ct)' % (spread, p['min_spread_ct'])
    w = max(0.0, min(_z4b_max_w(), zut[0] / DT_H * 1000.0))
    return w, 'GRENZE %.0f W: %.2f kWh fuer spaetere Viertel (+%.1f ct/kWh, %.2f EUR, %s)' % (w, v, spread, (pe - float(pr[0])) * menge, hz)


def _z4b_max_w():
    """KLEINES_53_V1: die hoechste Haltegrenze in W: 10 kW, bei einem staerkeren Akku seine eigene Entladeleistung (sonst bekaeme das Haus daneben Netzstrom). Rein."""
    return max(Z4B_ENTLADE['max_watt'], float(P['akku_entlade_max_kw']) * 1000.0)


AKKU_FUER_HAUS = True   # AKKU_FUER_HAUS_V1 (31.12.2026): Rueckweg sed -i 's/^AKKU_FUER_HAUS = True/AKKU_FUER_HAUS = False/' (diese Datei)


def akku_nur_haus():
    """AKKU_FUER_HAUS_V1: Darf die Waermepumpe kein Netz nehmen, wird der Akku auch nicht fuer sie aufgehoben: Sonst kauft der Haushalt nachts Strom, damit sie spaeter laufen kann,
    und das ist Netzstrom auf einem Umweg. Sie nimmt, was der Haushalt uebrig laesst."""
    return AKKU_FUER_HAUS and ziel_netz_fuer_wp() == 'nie'


def _z4b_defizit(E, out, k):
    """DEFIZIT_AKKU_V1: was der Akku ab Viertel k je Viertel hoechstens tragen kann. Was nie aus ihm kommt, haelt ihn auch nicht: das Auto am Auto-Deckel, der Lauf der Waermepumpe nach ihrer
    eigenen Regel, mehr als seine Leistung (vorher blieb er dafuer stundenlang gesperrt, 0,15 bis 0,20 EUR je Fall). Gilt im bisherigen Weg; die gemeinsame Rechnung (vt_12) begrenzt es ebenso."""
    R = out['R']; abw = set(out.get('_akku_wp') or ()); aa = auto_am_akku(E); an = R.get('auto_netz') or [0.0] * N; nh = akku_nur_haus(); o = []
    for i in range(k, N):
        d = R['akku_aus'][i] + R['netz'][i]
        if i > k: d = (min(R['akku_aus'][i], max(0.0, R['haushalt'][i] + (R['auto'][i] if aa else 0.0) - R['pv'][i])) if nh else R['akku_aus'][i]) if R['wp_el'][i] > 1e-9 and i not in abw else max(R['akku_aus'][i], min(d - (0.0 if aa else min(d, an[i])), P['akku_entlade_max_kw'] * DT_H))
        o.append(d)
    return o


def _z4b_grenze_einzeln(E, out, k=0):
    """(V136: die Entscheidung je Viertel allein, = z4b_grenze bis V135) -> (watt|None, grund). ENTLADE_REGLER_V3 auf dem Plan: Defizit = was Akku oder Netz im Viertel liefern (Haushalt, WP, Auto),
    Vorrat = Akku ueber der Untergrenze des Plans. None = frei (kein Fenster) -- der harmlose Zustand, wie im Regler.
    V22: k = Viertel ab jetzt; ab k >= 1 ist der Vorrat am Anfang der SoC des Plans nach Viertel k - 1, die Reihen ab k."""
    R = out['R']; pr = [p_ / 100.0 for p_ in out['preis'][k:]]
    _abw = k in (out.get('_akku_wp') or ())   # AKKU_NEBEN_WP_V1: 'nach Preis' -- der Lauf ist ein Verbraucher wie jeder andere
    if NETZ_WP and not _abw and k in set(out.get('pflicht') or ()) and R['wp_el'][k] > 1e-9:   # NETZ_WP_V1: im Pflicht-Viertel haelt der Akku (WP und Haushalt aus dem Netz)
        return 0.0, 'GRENZE 0 W: Pflicht-Lauf aus dem Netz (Holz aus)'
    fl = out.get('floor_haus_kwh', out['floor_kwh'])   # Z4B_HAUSFLOOR_V1: Vorrat des Haushalts bis zur harten Grenze (wie byd_manager HAUS5_OK), nicht bis zur WP-Untergrenze -- 02.10. 06:17 sperrte sonst die WP-Reserve den Akku fuers Haus
    pool0 = max(0.0, (kap_plan(E) * E['soc_pct'] / 100.0 if k == 0 else R['soc'][k - 1]) - fl)   # V20: in Plan-Einheiten wie fl
    pool = [max(0.0, R['soc'][i] - fl) for i in range(k, N)]
    defizit = _z4b_defizit(E, out, k)
    p = Z4B_ENTLADE
    if defizit[0] <= 1e-9:
        return None, 'frei: kein Defizit in diesem Viertel'
    if HALTEN_IM_PLAN and R['wp_el'][k] > 1e-9 and not _abw:   # HALTEN_IM_PLAN_V1: Halten zoege Netz, waehrend die WP laeuft (Netz-Stopp, Regel: kein Netz fuer die WP)
        return None, 'frei: die WP laeuft im Plan (kein Halten)'
    if HALTEN_IM_PLAN and R['auto'][k] > 1e-9 and not auto_am_akku(E):   # HALTEN_IM_PLAN_V1: im Auto-Viertel regelt der Auto-Deckel des byd_manager
        return None, 'frei: das Auto laedt im Plan (Auto-Deckel)'
    if VOLL_HORIZONT:   # VOLL_HORIZONT_V1
        return _z4b_grenze_voll(E, out, k, pool0, pool, defizit, pr, fl)
    bl = _z4b_bloecke(pool, pool0)
    zut, blk = _z4b_zuteilen(bl, defizit, pr, True)
    zc, _ = _z4b_zuteilen(bl, defizit, pr, False)
    if zc[0] <= 1e-9:
        return None, 'frei: der Akku gibt hier ohnehin nichts ab (Vorrat leer)'
    if zut[0] >= zc[0] - p['totband_kwh'] * DT_H:
        return None, 'frei: Vorrat deckt dieses Viertel (%.2f von %.2f kWh)' % (zut[0], defizit[0])
    v, pe, gewinn = _z4b_ersparnis(bl, blk, zut, defizit, pr)
    if pe is None:
        return None, 'frei: Vorrat reicht nicht, aber kein teureres Viertel im Block'
    spread = (pe - pr[0]) * 100.0
    if spread < p['min_spread_ct']:
        return None, 'frei: Bagatelle (%.1f ct unter Schwelle %.1f ct)' % (spread, p['min_spread_ct'])
    w = max(0.0, min(_z4b_max_w(), zut[0] / DT_H * 1000.0))
    return w, 'GRENZE %.0f W: %.2f kWh fuer spaetere Viertel (+%.1f ct/kWh, %.2f EUR)' % (w, v, spread, gewinn)


_GLATT_FREI = ('frei: Vorrat deckt dieses Viertel', 'frei: Vorrat reicht nicht, aber kein teureres Viertel', 'frei: Bagatelle')   # HALTEN_GLATT_V1: 'frei' aus der Zuteilung


def _glatt_gewinn(E, out, k):
    """HALTEN_GLATT_V1 (V136): was es bringt, den Akku in Viertel k freizugeben statt zu halten, in EUR -- nach oben geschaetzt: frei gibt der Akku hier
    chronologisch zc0 zum Preis von k; gehalten geht derselbe Vorrat (Zuteilung VOLL_HORIZONT_V1 bis zum Vollwerden) an die Viertel danach, nur das, was
    dort wirklich ankommt, zaehlt mit seinem Preis gegen; der Rest (verfaellt am Vollwerden bzw. am Horizont) zaehlt als 0. Rein; None = nicht rechenbar."""
    R = out['R']; pr = [p_ / 100.0 for p_ in out['preis'][k:]]
    fl = out.get('floor_haus_kwh', out['floor_kwh'])
    pool0 = max(0.0, (kap_plan(E) * E['soc_pct'] / 100.0 if k == 0 else R['soc'][k - 1]) - fl)
    pool = [max(0.0, R['soc'][i] - fl) for i in range(k, N)]
    defizit = _z4b_defizit(E, out, k)
    pmax = max(0.0, out['deckel_kwh'] - fl)
    zc0 = min(defizit[0], max(0.0, pool0 + R['akku_ein'][k] * E['eta']))
    pr = _nachkauf_preise(E, out, k, pr, defizit, fl)   # NACHKAUF_V1: dieselbe Bewertung wie die Entscheidung
    ein, _zut, e, voll = _z4b_bestes(E, out, k, pool0, pool, defizit, pr, pmax)
    if voll == 0:
        return None
    zf = _z4b_ohne_jetzt(pool0, ein, defizit, pr, e, pmax, zc0)   # frei: k zuerst, dann nach Preis
    halt = [0.0] + list(defizit[1:e])   # gehalten: k bekommt nichts
    zh = _z4b_zuteilen_platz(pool0, ein, halt, pr, e, pmax) if AKKU_PLATZ else _z4b_zuteilen_voll(pool0, ein, halt, pr, e)[0]
    return zc0 * float(pr[0]) - sum(max(0.0, zh[i] - zf[i]) * float(pr[i]) for i in range(1, e))


def _glatt_ist(E, out):
    """HALTEN_GLATT_V1: haelt der Akku jetzt (letzter byd_manager-Lauf, frisch)? -> Grenze W | None. Wirft nie."""
    try:
        eg = (E.get('z4b_in') or {}).get('eigen')
        if eg:   # AKKU_EIGEN_V1
            return eg['grenze_w']
        _d, gr, _m, frisch, _g = z4b_ist(E.get('z4b_in') or {}, out['jetzt'])
        return gr if frisch else None
    except Exception:
        return None


def _glatt_plan(E, out, k):
    """HALTEN_GLATT_V1: die Nachbarn von Viertel k im fertigen Plan -> (W davor | None, W danach | None): k = 0 davor der Akku jetzt (_glatt_ist),
    sonst ein Halte-Viertel aus halten.liste; ein Netzlade-Viertel haelt nie. Ohne Liste (Status nicht OK): (None, None). Wirft nie."""
    try:
        h = out.get('halten') or {}
        if not str(h.get('status')).startswith('OK') or not isinstance(h.get('liste'), list):
            return None, None
        li = dict((t, w) for t, w in h['liste'])
        def pw(i):
            if i < 0 or i >= N or netzladen_w(out, i)[0] is not None:
                return None
            return li.get(iso(out['q'][i]))
        return (_glatt_ist(E, out) if k == 0 else pw(k - 1)), pw(k + 1)
    except Exception:
        return None, None


def z4b_grenze(E, out, k=0, nachbarn=None):
    """-> (watt|None, grund). HALTEN_GLATT_V1 (V136, 04.12.2026, Buendel e3712a, Betreiber 04.12. 15:05): die Entscheidung _z4b_grenze_einzeln; gibt sie
    Viertel k aus der Zuteilung frei (_GLATT_FREI) und halten beide Nachbarn (nachbarn() -> (W davor, W danach), None = haelt nicht), gilt k als Luecke:
    sie wird gehalten (Grenze = die groessere der Nachbarn), wenn ihr Gewinn (_glatt_gewinn) hoechstens HALTEN_WECHSEL_EUR ist. Ohne nachbarn, mit Schalter
    aus, ohne VOLL_HORIZONT oder bei einem Fehler: wie V135. WP, Auto, Pflicht und Netzladung gehen vor (_z4b_grenze_einzeln; ein Netzlade-Viertel
    glaettet nie, auch roh; Nachbar-Grenze nicht endlich: frei)."""
    if out.get('_gem'): return out['_gem'][k]   # GEMEINSAM_V1: entschieden ist schon, hier wird nur gelesen
    w, g = _z4b_grenze_einzeln(E, out, k)
    if w is not None and HALTEN_GLATT and VOLL_HORIZONT and nachbarn is not None and 'spaetere Viertel' in g and (E.get('z4b_in') or {}).get('eigen'):   # HALTEN_KURZ_V1 (V161, nur fremde Haeuser): ein
        # einzelnes Viertel Halten zwischen zwei freien kostet auch Beginn und Ende; bringt es weniger, bleibt der Akku frei
        try:
            wv, wn = nachbarn() if callable(nachbarn) else nachbarn
            gew = _glatt_gewinn(E, out, k) if wv is None and wn is None else None
            if gew is not None and 0.0 <= -gew <= HALTEN_WECHSEL_EUR:
                return None, 'frei: ein Viertel Halten lohnt den Wechsel nicht (%.1f ct)' % (-gew * 100.0)
        except Exception:
            pass
        return w, g
    if not (HALTEN_GLATT and VOLL_HORIZONT and nachbarn is not None and w is None and g.startswith(_GLATT_FREI)):
        return w, g
    if netzladen_w(out, k)[0] is not None:   # HALTEN_GLATT_V1 (Nacharbeit): ein Netzlade-Viertel wird nie geglaettet (frei wie V135)
        return w, g
    try:
        wv, wn = nachbarn() if callable(nachbarn) else nachbarn
        if wv is None or wn is None or not (-1e9 < float(wv) < 1e9 and -1e9 < float(wn) < 1e9):   # nur endliche Grenzen (NaN/inf: frei)
            return w, g
        gew = _glatt_gewinn(E, out, k)
        if gew is None or gew > HALTEN_WECHSEL_EUR + 1e-12:
            return w, g
        wg = max(0.0, min(_z4b_max_w(), float(max(wv, wn))))
        return wg, 'GRENZE %.0f W: Luecke geglaettet (Gewinn %.1f ct <= %.0f ct Wechsel)' % (wg, gew * 100.0, HALTEN_WECHSEL_EUR * 100.0)
    except Exception:
        return w, g   # fail-safe: frei wie V135


def auto_teile(o):
    """AUTO_AM_AKKU_V1: nach Halten und Netzladen neu aufteilen, was das Auto je Viertel aus Akku und Netz bekommt: die Sonne wie im Plan, der Akku traegt zuerst den Haushalt. Aendert o['R']."""
    R = o['R']
    if max(R['auto']) <= 1e-9: return
    R['auto_akku'] = list(R['auto_akku']); R['auto_netz'] = list(R['auto_netz'])
    for k in range(N):
        r_ = R['auto'][k] - R['auto_pv'][k]
        if r_ > 1e-9: R['auto_akku'][k] = min(r_, max(0.0, R['akku_aus'][k] - max(0.0, R['haushalt'][k] - R['pv'][k]))); R['auto_netz'][k] = r_ - R['auto_akku'][k]
    if R['auto'][0] > 1e-9: o['auto0'] = [R['auto_pv'][0], R['auto_akku'][0], R['auto_netz'][0]]


def _wp_teile(o):
    """AKKU_NEBEN_WP_V1: nach dem Halten und Netzladen neu aufteilen, was die Waermepumpe je Viertel aus dem Akku und aus dem Netz bekommt (ihr PV-Anteil bleibt; der Akku traegt
    zuerst Haushalt und Auto), und die Summen im Attribut wp_netz. Aendert o['R'] und o['wp_netz']; ohne Netz-Lauf nichts."""
    import re
    R = o['R']
    if 'wp_netz' not in R: return
    wa = list(R['wp_akku']); wn = list(R['wp_netz']); nl = R.get('netzladen') or [0.0] * N
    for k in range(N):
        d = wa[k] + wn[k]
        if d <= 1e-9: continue
        wn[k] = min(d, max(0.0, R['netz'][k] - nl[k] - R['auto_netz'][k])); wa[k] = d - wn[k]
    R['wp_akku'] = wa; R['wp_netz'] = wn; w = o.get('wp_netz'); g = list(R['grund_wp'])
    for k in range(N):   # der Satz am Lauf sagt, woher der Strom wirklich kommt
        d = wa[k] + wn[k]
        if d > 1e-9 and wa[k] >= 0.1 * d: g[k] = re.sub(r'(Lauf|lauf|Vorheizen) (?:aus dem Netz|aus dem Akku|aus Akku und Netz) \((?:Netz )?(-?[\d.]+ ct)\)$', r'\1 %s (Netz \2)' % ('aus dem Akku' if wn[k] <= 0.1 * d else 'aus Akku und Netz'), g[k])
        elif d > 1e-9: g[k] = re.sub(r'(Lauf|lauf|Vorheizen) aus (?:dem Akku|Akku und Netz) \(Netz (-?[\d.]+ ct)\)$', r'\1 aus dem Netz (\2)', g[k])
    R['grund_wp'] = g
    if isinstance(w, dict) and 'kwh_48h' in w:
        h = [k for k in range(N) if o['q'][k].astimezone(TZ).date() == o['q'][0].astimezone(TZ).date()]; eur = lambda ks: round(sum(wn[k] * o['preis'][k] for k in ks) / 100.0, 2)
        o['wp_netz'] = dict(w, kwh_48h=round(sum(wn), 1), eur_48h=eur(range(N)), kwh_heute=round(sum(wn[k] for k in h), 1), eur_heute=eur(h))
        m = re.match(r'\d+ (?:Block|Bloecke) aus dem Netz (bis .*)$', w.get('grund') or '')   # Bloecke, die der Akku ganz traegt, sind keine aus dem Netz
        if m:
            pf = set(o.get('pflicht') or ()); b = []
            for k in range(N):
                if k not in pf or not R['wp_an'][k]: continue
                if b and b[-1][1] == k: b[-1][1] = k + 1
                else: b.append([k, k + 1])
            b = [x for x in b if sum(wn[x[0]:x[1]]) >= 0.05]
            o['wp_netz']['viertel'] = ['%s-%s' % (o['q'][i].strftime('%d.%m. %H:%M'), echt_plus(o['q'][j - 1], 15).strftime('%H:%M')) for i, j in b][:3]
            o['wp_netz']['grund'] = ('%d %s aus dem Netz %s' % (len(b), 'Block' if len(b) == 1 else 'Bloecke', m.group(1)) if b else 'kein Netz noetig ' + m.group(1))[:80]


def halten_im_plan(E, out):
    """HALTEN_IM_PLAN_V1 (09.10.2026, Betreiber: "warum laesst er den Akku am Anfang leer gehen, wo Netz noch guenstiger ist"):
    die Reihen des Plans entluden den Akku chronologisch; das Halten (z4b_grenze -> byd_manager DISCHARGE_MAX) entstand erst danach
    je Viertel und stand nicht im Plan -- Bild und Steuerung zeigten zwei Wahrheiten. Jetzt rollt der Plan die Steuerung vorwaerts:
    je Viertel k (1) gibt der Akku zurueck, was ein frueheres Halten in ihm gelassen hat (chronologisch, nur Haushalt-Netz, nie mehr
    als der Vorsprung gegen den chronologischen Plan), (2) dieselbe z4b_grenze wie live entscheidet, ob gehalten wird -- dann traegt
    das Viertel Netz, der SoC danach liegt hoeher. Laedt der Akku spaeter an den Deckel, geht das Zuviel in den Export.
    Nie bei WP oder Auto (z4b_grenze). -> out mit out['halten'] (status, viertel, kwh, erstes). Wirft nie: Fehler -> out unveraendert.
    HALTEN_LISTE_V1 (V135, 03.12.2026, Buendel e3512a, Betreiber 03.12. 17:44): nur mit Status OK dazu liste = [[t ISO des Viertels, Entlade-Grenze W ganzzahlig], ...]
    je gezaehltem Halte-Viertel (len(liste) == viertel; 0 = gesperrt, > 0 = begrenzt) -- nur in der Plan-Datei (Leser: zeitstrahl.py V11 halten.liste),
    nicht im Sensor und nicht in der Zeile HALTEN. Rueckweg: ein --zurueck e3512a.
    HALTEN_GLATT_V1 (V136, e3712a): z4b_grenze mit den Nachbarn des rollenden Plans (davor: k = 0 der Akku jetzt, sonst das gehaltene Viertel k - 1;
    danach: haelt k + 1, wenn k frei bleibt -- Schritt (1) und (2) dort auf dem jetzigen Stand, R bleibt). Rueckweg: ein --zurueck e3712a."""
    if not HALTEN_IM_PLAN:
        out['halten'] = {'status': 'aus (HALTEN_IM_PLAN = False)', 'viertel': 0, 'kwh': 0.0, 'erstes': None}
        return out
    try:
        R0 = out['R']; R = {k_: (list(v) if isinstance(v, list) else v) for k_, v in R0.items()}
        o = dict(out, R=R)
        fl = o.get('floor_haus_kwh', o['floor_kwh']); deckel = o['deckel_kwh']; eta = E['eta']
        e_max = P['akku_entlade_max_kw'] * DT_H
        s_start = kap_plan(E) * E['soc_pct'] / 100.0
        soc_orig = list(R0['soc'])
        n_h = 0; kwh_h = 0.0; erstes = None; liste = []   # HALTEN_LISTE_V1 (V135)
        _abw = set(out.get('_akku_wp') or ()); _aa = auto_am_akku(E)   # AKKU_NEBEN_WP_V1, AUTO_AM_AKKU_V1
        gehalten = {}   # HALTEN_GLATT_V1 (V136): k -> Grenze W der gezaehlten Halte-Viertel

        def nachrechnen(k):   # SoC ab Viertel k neu; laedt der Akku spaeter an den Deckel, laedt er weniger als im Plan (Rest Export)
            sv = R['soc'][k - 1] if k else s_start
            for j in range(k, N):
                ein = R0['akku_ein'][j]
                if ein > 1e-12:
                    ein = min(ein, max(0.0, (deckel - sv + R['akku_aus'][j]) / eta))
                R['akku_ein'][j] = ein; R['export'][j] = R0['export'][j] + (R0['akku_ein'][j] - ein)
                sv = sv + ein * eta - R['akku_aus'][j]; R['soc'][j] = sv

        def zurueck(k):   # (1) das Gehaltene kommt zurueck (HALTEN_GLATT_V1: als Funktion, auch fuer nachher)
            vorsprung = (R['soc'][k - 1] - soc_orig[k - 1]) if k else 0.0
            if vorsprung > 1e-9 and R['akku_ein'][k] <= 1e-12:
                y = min(R['netz'][k] - (R['auto_netz'][k] if not _aa else 0.0), R['soc'][k] - fl, e_max - R['akku_aus'][k], vorsprung)
                if y > 1e-9:
                    R['akku_aus'][k] += y; R['netz'][k] -= y
                    nachrechnen(k)

        def nachher(k):   # HALTEN_GLATT_V1: Grenze W von Viertel k + 1, wenn k frei bleibt (None = haelt nicht); rechnet auf R und stellt es wieder her
            j = k + 1
            if j >= N or (R['wp_el'][j] > 1e-9 and j not in _abw) or (R['auto'][j] > 1e-9 and not _aa):
                return None
            sich = dict((x, list(R[x])) for x in ('akku_aus', 'netz', 'akku_ein', 'export', 'soc'))
            try:
                zurueck(j)
                w2, _g2 = z4b_grenze(E, o, j)
                return w2 if (w2 is not None and R['akku_aus'][j] - w2 * DT_H / 1000.0 > 1e-9) else None
            finally:
                for x, v in sich.items():
                    R[x][:] = v

        def nachbarn(k):   # HALTEN_GLATT_V1: (W davor, W danach) -- davor k = 0 der Akku jetzt, sonst das gehaltene k - 1; danach nur, wenn davor haelt
            wv = _glatt_ist(E, o) if k == 0 else gehalten.get(k - 1)
            return wv, (nachher(k) if wv is not None or (E.get('z4b_in') or {}).get('eigen') else None)   # HALTEN_KURZ_V1 fragt auch danach, wenn davor frei ist
        for k in range(N):
            if (R['wp_el'][k] > 1e-9 and k not in _abw) or (R['auto'][k] > 1e-9 and not _aa):
                continue
            zurueck(k)
            w, _g = z4b_grenze(E, o, k, nachbarn=lambda k=k: nachbarn(k))   # (2) dieselbe Entscheidung wie live; HALTEN_GLATT_V1: mit den Nachbarn des rollenden Plans
            if w is None:
                continue
            d = R['akku_aus'][k] - w * DT_H / 1000.0
            if d <= 1e-9:
                continue
            R['akku_aus'][k] -= d; R['netz'][k] += d
            nachrechnen(k)
            n_h += 1; liste.append([iso(o['q'][k]), int(round(w))])   # HALTEN_LISTE_V1: dasselbe Viertel, dieselbe Grenze wie live
            gehalten[k] = w   # HALTEN_GLATT_V1
            if erstes is None: erstes = k
        kwh_h = sum(max(0.0, R['netz'][i] - R0['netz'][i]) for i in range(N))
        if _aa: auto_teile(o)
        if '_akku_wp' in out: _wp_teile(o)
        o['halten'] = {'status': 'OK', 'viertel': n_h, 'kwh': round(kwh_h, 2), 'erstes': iso(o['q'][erstes]) if erstes is not None else None, 'liste': liste}
        return o
    except Exception as e:
        out['halten'] = {'status': ('FEHLER: %s -- Plan chronologisch wie V44' % e)[:160], 'viertel': 0, 'kwh': 0.0, 'erstes': None}
        return out


def _nl_voll():
    """EVCC_NETZLADEN_V1: laedt der Steller des Hausakkus immer mit voller Leistung (evcc)? Dann plant er kurze Bloecke mit dieser Leistung. Wirft nie."""
    return EVCC_VOLL and _ab_evcc()

def _nl_max_kw(E=None):
    """Mit so viel Leistung laedt der Hausakku aus dem Netz. LADE_GEMESSEN_V1: laedt er in echt langsamer als eingetragen, gilt das Gemessene, aber nie weniger als das kleinste
    Viertel, das der Plan noch laedt: Sonst laedt er gar nicht mehr, und niemand misst nach.
    NL_VOLLE_LEISTUNG_V1: die 5 kW sind am eigenen Akku-Steller des ersten Hauses gemessen; stellt ein anderer (evcc, Geraet in Home Assistant), gilt die Leistung, die fuer den Akku eingetragen ist."""
    kw = P['akku_p_max_kw'] if _nl_voll() or _ab_akku_kann() is not None else min(P['akku_p_max_kw'], NETZLADEN_MAX_KW)
    ist = ((E or {}).get('lade_ist') or {}).get('kw')
    return kw if ist is None else min(kw, max(ist, NETZLADEN_MIN_KWH / DT_H))


# LADE_GEMESSEN_V1 (V165): "Laedt der Akku in echt langsamer als eingetragen, faengt der Plan jede Nacht gleich spaet an und wird nicht voll" (Gegenleser, vier Naechte: 60 statt 91 %).
# Nur ueber evcc: Es laedt immer mit der vollen Leistung des Geraets, ganz gleich, was der Plan sagt. Jedem anderen Steller sagt der Plan die Leistung selbst: Kaeme davon stets nur ein
# Teil an, lernte er sich in drei Tagen auf null herunter (Zweitpruefer: 30,90 statt 22,45 EUR in zehn Tagen).
# Gemessen wird am Ladestand, nicht am Zaehler: So stimmt die Zahl in den Einheiten des Plans, egal welche Kapazitaet eingetragen ist. Ein Stueck ist so lang, bis der Akku nach Plan
# um LADE_GEMESSEN_PKT Punkte gestiegen sein muesste. Erst zwei Stuecke mit (fast) gleichem Ergebnis zaehlen: Eine Pause, weil das Auto laedt, ergibt einmal wenig und dann nichts.
LADE_GEMESSEN = True          # Rueckweg sed -i 's/^LADE_GEMESSEN = True/LADE_GEMESSEN = False/' (Ordner dieser Fassung, diese Datei) -- dann rechnet er immer mit der eingetragenen Leistung
LADE_GEMESSEN_PKT = 6.0       # so viele Punkte Ladestand traegt ein Stueck: auf ganze Prozent gelesen ist es dann auf ein Sechstel genau
LADE_GEMESSEN_AB = 0.85       # darueber gilt er als so schnell wie eingetragen
LADE_GEMESSEN_MIN_H = 0.2     # kuerzer misst kein Stueck, auch wenn der Ladestand springt
LADE_GEMESSEN_PV = 0.1        # mehr Sonne neben dem Netzladen: kein Stueck
LADE_GEMESSEN_LEER = 0.2      # darunter hat er gar nicht geladen (gesperrt, von Hand umgestellt): sagt nichts ueber seine Leistung
LADE_GEMESSEN_GLEICH = 0.2    # so weit duerfen zwei Stuecke auseinander liegen
LADE_GEMESSEN_OBEN = 0.9      # darueber laedt jeder Akku langsamer
LADE_GEMESSEN_TAGE = 7.0      # danach wird neu gemessen


def lade_gemessen(E, jetzt):
    """LADE_GEMESSEN_V1 -> {'kw', 'bis', 'kand', 'soc', 'seit', 'soll'} aus dem Merkzettel des Vorplans und dem Ladestand jetzt, None ohne beides.
    kw: so viel laedt er wirklich (None = wie eingetragen), kand: ein einzelnes Stueck, noch nicht bestaetigt, bis: so lange gelten sie; soc, seit, soll: das laufende Stueck
    (Ladestand am Anfang in kWh, Beginn, Leistung nach Plan in kW). Nur fremde Haeuser mit evcc. Wirft nie."""
    try:
        alt = (E.get('vorplan') or {}).get('lade')
        if not LADE_GEMESSEN or not alt or 'eigen' not in (E.get('z4b_in') or {}) or not _nl_voll():
            return None
        m = dict(alt); kap = kap_plan(E); jetzt_kwh = kap * float(E['soc_pct']) / 100.0; eta = float(E['eta'])
        if m.get('bis') and jetzt >= parse_iso(m['bis']):
            m['kw'] = m['bis'] = m['kand'] = None
        if m.get('soc') is None:
            return m
        if not jetzt_kwh < LADE_GEMESSEN_OBEN * kap or not kap > 0:
            return dict(m, soc=None, seit=None, soll=None)
        h = (jetzt.timestamp() - parse_iso(m['seit']).timestamp()) / 3600.0   # echte Dauer, auch in der Nacht der Zeitumstellung
        if h < LADE_GEMESSEN_MIN_H or max(m['soll'] * h * eta, jetzt_kwh - m['soc']) < LADE_GEMESSEN_PKT / 100.0 * kap:
            return m   # noch zu kurz; ist er schon so weit gestiegen, laedt er schneller als gelernt, und das zaehlt sofort (sonst ist er voll, ehe das Stueck lang genug ist)
        ist = max(0.0, jetzt_kwh - m['soc']) / eta / h
        m.update(soc=None, seit=None, soll=None)
        if ist < LADE_GEMESSEN_LEER * alt['soll']:
            m['kand'] = None
        elif ist >= LADE_GEMESSEN_AB * alt['soll'] and alt['soll'] >= LADE_GEMESSEN_AB * _nl_max_kw():
            m['kw'] = m['bis'] = m['kand'] = None   # so schnell wie eingetragen
        elif m.get('kw') is not None and ist >= LADE_GEMESSEN_AB * m['kw']:   # bestaetigt oder doch schneller
            m['kw'], m['kand'] = round(ist if ist > (1.0 + LADE_GEMESSEN_GLEICH) * m['kw'] else (2.0 * m['kw'] + ist) / 3.0, 2), None   # ganze Prozent streuen: gemittelt
            m['bis'] = iso(jetzt + dt.timedelta(days=LADE_GEMESSEN_TAGE))
        elif ist < LADE_GEMESSEN_AB * alt['soll']:
            if m.get('kand') is not None and abs(ist - m['kand']) <= LADE_GEMESSEN_GLEICH * max(ist, m['kand']):
                m['kw'], m['bis'], m['kand'] = round((ist + m['kand']) / 2.0, 2), iso(jetzt + dt.timedelta(days=LADE_GEMESSEN_TAGE)), None
            else:
                m['kand'] = round(ist, 2)
                if m.get('kw') is None: m['bis'] = iso(jetzt + dt.timedelta(days=LADE_GEMESSEN_TAGE))   # auch ein einzelnes Stueck gilt nur eine Woche
        return m
    except Exception:   # noqa: BLE001 -- ohne Merkzettel rechnet er wie eingetragen
        return None


def lade_merken(E, out):
    """LADE_GEMESSEN_V1: der Merkzettel fuer den naechsten Plan. Ein Stueck beginnt, wo der Plan jetzt und im naechsten Viertel laedt. Wirft nie."""
    try:
        if not LADE_GEMESSEN or not _nl_voll():
            return
        if 'eigen' not in (E.get('z4b_in') or {}):   # ein Lauf ohne Ladestand misst nichts, vergisst aber auch nichts
            alt = (E.get('vorplan') or {}).get('lade')
            if alt: out['netzladen']['lade'] = dict(alt, soc=None, seit=None, soll=None)
            return
        m = dict(E.get('lade_ist') or {k_: None for k_ in ('kw', 'bis', 'kand', 'soc', 'seit', 'soll')}); R = out['R']
        if min(R['netzladen'][:2]) < NETZLADEN_MIN_KWH or sum(R['pv'][:2]) > LADE_GEMESSEN_PV * sum(R['netzladen'][:2]):   # scheint die Sonne mit, misst er nicht das Netz
            m.update(soc=None, seit=None, soll=None)
        else:
            kw = sum(R['akku_ein'][:2]) / 2.0 / DT_H
            if m.get('soc') is None or abs(kw - m['soll']) > 0.1 * m['soll']:   # neue Leistung: neues Stueck
                m.update(soc=round(kap_plan(E) * float(E['soc_pct']) / 100.0, 3), seit=out['jetzt'].isoformat(timespec='seconds'), soll=round(kw, 3))
        if any(v is not None for v in m.values()):
            out['netzladen']['lade'] = m
    except Exception:   # noqa: BLE001
        pass

def _netzladen_rechnen(E, out, sperre, cap=None, marge_ct=None):
    """NETZLADEN_V1: eine Rechnung mit gesperrten Vierteln -> (R, gewinn_eur). Wirft bei kaputtem Eingang.
    NETZLADEN_GLATT_V1: cap = {Viertel: hoechstens kWh} (None = je Viertel p_max wie bisher); marge_ct = Mindestgewinn je kWh (None = NETZLADEN_MARGE_CT)."""
    R = {k_: (list(v) if isinstance(v, list) else v) for k_, v in out['R'].items()}
    R['netzladen'] = [0.0] * N
    eta = float(E['eta']); pr = [float(x) / 100.0 for x in out['preis']]
    zyk = float(P['opt_zyklus_eur_kwh']); marge = (NETZLADEN_MARGE_CT if marge_ct is None else float(marge_ct)) / 100.0
    deckel = float(out['deckel_kwh']); p_max = _nl_max_kw(E) * DT_H
    e_max = P['akku_entlade_max_kw'] * DT_H
    if not (0.5 <= eta <= 1.0):
        raise ValueError('Wirkungsgrad %.3f unplausibel' % eta)
    _aa = auto_am_akku(E); _abw = set(out.get('_akku_wp') or ())   # AKKU_NEBEN_WP_V1: laden auch neben einem Lauf in billigen Vierteln, liefern auch fuer einen Lauf in teuren
    fest = [i for i in range(N) if (i not in sperre and (i in _abw or (R['wp_el'][i] <= 1e-9 and R['wp_an'][i] == 0)) and R['auto'][i] <= 1e-9 and R['export'][i] <= 1e-6
            and R['ohm'][i] <= 1e-6 and R['akku_aus'][i] <= 1e-9)]   # wo geladen werden darf; waehrend der Rechnung aendert sich davon nur akku_aus
    fest.sort(key=lambda x: (pr[x], -x)); nl_ = R['netzladen']; soc_ = R['soc']
    aus_ = R['akku_aus']; rand = 1e-9 if cap is None else 1e-6
    ak = E.get('anschluss_kw')   # ANSCHLUSS_V1
    if ak is not None:
        from basis import anschluss as _an
        ak = _an.plan_kw(ak)   # Luft fuer das Auf und Ab im Haus
    voll = _nl_voll()   # EVCC_NETZLADEN_V1: evcc laedt nur mit voller Leistung -- wo sie nicht durch den Hausanschluss passt, laesst der Treiber es
    def p_i(i):   # hoechstens so viel Netzladung in i: Leistung des Akkus, Blockleistung, Hausanschluss
        p = p_max if cap is None else min(p_max, cap.get(i, p_max))
        if voll and ak is not None and R['netz'][i] - R['netzladen'][i] + P['akku_p_max_kw'] * DT_H > ak * DT_H + 1e-9: return 0.0
        return p if ak is None else max(0.0, min(p, ak * DT_H - (R['netz'][i] - R['netzladen'][i])))
    voll_ = {i: p_i(i) - rand for i in fest}   # solange i laedt, aendert sich Netz minus Netzladung dort nicht
    gewinn = 0.0
    for j in sorted(range(1, N), key=lambda x: (-pr[x], x)):
        zu = set()   # NETZLADEN_WEITER_V1: Viertel, die fuer dieses Ziel nichts mehr aufnehmen (die Sonne laedt dort schon mit voller Leistung, oder der Akku ist dazwischen voll) -- bis V162 endete die Suche beim ersten davon
        for _ in range(2 * N):
            bedarf = R['netz'][j] - (R['auto_netz'][j] if not _aa else 0.0)   # was der Haushalt in j aus dem Netz zieht (die WP zieht nie Netz)
            if bedarf <= 1e-6 or (R['wp_an'][j] and j not in _abw) or R['akku_aus'][j] >= e_max - 1e-9:
                break
            i = None   # das billigste, bei Gleichstand das spaeteste (kuerzer gespeichert)
            for x in fest:
                if not pr[j] * eta - pr[x] - zyk * eta >= marge - 1e-12:
                    break
                if x < j and x not in zu and aus_[x] <= 1e-9 and nl_[x] < voll_[x]:
                    i = x; break
            if i is None:
                break
            platz = (deckel - max(soc_[i:j])) / eta
            g = min(bedarf / eta, (e_max - R['akku_aus'][j]) / eta, p_i(i) - R['netzladen'][i], p_max - R['akku_ein'][i], platz)
            if g <= 1e-6:
                zu.add(i); continue
            R['netzladen'][i] += g; R['netz'][i] += g; R['akku_ein'][i] += g
            for t in range(i, j):
                R['soc'][t] += g * eta
            R['akku_aus'][j] += g * eta; R['netz'][j] -= g * eta
            gewinn += g * (pr[j] * eta - pr[i] - zyk * eta)
    return R, gewinn

def _nl_niemand():
    """NETZLADEN_NIEMAND_V1: steuert niemand den Hausakku? Unlesbarer Standort: nein (dann gilt der Baustein). Wirft nie."""
    try:
        return _VT_ANLAGE.stellweg('hausakku').get('steller') == 'niemand'
    except Exception:
        return False


def netzladen_geht():
    """NETZLADEN_KANN_V1 (V164, Gegenleser B2): darf der Hausakku aus dem Netz laden UND kann es, wer ihn stellt? Ueber evcc (nur halten) oder Griffe ohne Netzladen plante die Kette
    ein Laden, das niemand tut, und gab davor den Akku her. Steller eigen: unveraendert der Baustein. NETZLADEN_NIEMAND_V1 (01.01.2027, frischer Blick 33): Steller niemand -> nein, sonst
    stuende in einem fremden Haus jede billige Nacht eine Ladung im Plan, die nie stattfindet."""
    if not hat('netzladen') or (NETZLADEN_KANN and _nl_niemand()):
        return False
    kann = _ab_akku_kann() if NETZLADEN_KANN else None
    return kann is None or 'netzladen' in kann


def netzladen_aus(E):
    """warum der Hausakku hier und jetzt nicht aus dem Netz laden darf oder kann -> Text fuer den Status, None = er darf"""
    if not hat('netzladen'):   # V106 ANLAGE_BAUSTEINE_V1
        return 'aus: kein Netzladen an diesem Standort (Baustein netzladen)'
    if not netzladen_geht():   # NETZLADEN_KANN_V1, LADEN_OFFEN_TEXT_V1
        return ('aus: das Laden aus dem Netz hat der Schalt-Test noch nicht best\u00e4tigt, die App pr\u00fcft es wieder' if _ab_evcc_ungeprueft()
                else 'aus: niemand steuert den Hausakku' if _nl_niemand() else 'aus: wer den Hausakku hier stellt, kann ihn nicht aus dem Netz laden')
    if _OPT_NETZ and E.get('optimierung') == 'netz':   # OPTIMIERUNG_V1 (V140, Vertrag BAU2B_V1 E5): Ziel wenig Netzstrom
        return 'aus: Ziel wenig Netzstrom (optimierung netz)'
    if E.get('preis_ohne'):   # PREIS_OHNE_V1 (V162): der Preis fuer jetzt ist nur geschaetzt -- daraus wird kein Strom gekauft, der Verlust waere sicher, der Gewinn geraten
        return 'aus: Strompreis nur geschaetzt'
    return None


def netzladen_im_plan(E, out):
    """NETZLADEN_V1: Netzladung in den Plan (nach dem Halten, vor pruefe). -> out mit R['netzladen'] (AC-kWh je Viertel) und
    out['netzladen'] (status, kwh, eur, viertel, erstes). Viertel mit weniger als NETZLADEN_MIN_KWH werden gesperrt und neu
    gerechnet (am Referenzstandort hoechstens 6-mal, sonst 60-mal: NETZLADEN_RUHE_V1), damit Plan und Wunsch eins sind. Wirft nie: Fehler -> out ohne Netzladung, Status FEHLER."""
    R0 = out['R']
    leer = {'status': 'aus', 'kwh': 0.0, 'eur': 0.0, 'viertel': 0, 'erstes': None}   # Vorlage des Fehlerwegs und (V106) des Standorts ohne Netzladen
    try:
        aus = netzladen_aus(E)
        if aus:
            o = dict(out, R=dict(R0, netzladen=[0.0] * N))
            o['netzladen'] = dict(leer, status=aus)
            return o
        sperre = set()
        for _ in range(60 if 'eigen' in (E.get('z4b_in') or {}) else 6):   # NETZLADEN_RUHE_V1 (V161, nur fremde Haeuser): die Restmenge unter dem Mindestmass wandert je Runde ein Viertel weiter; mit 6 fiel dann die ganze Ladung weg
            R, gewinn = _netzladen_rechnen(E, out, sperre)
            klein = set(i for i in range(N) if 0.0 < R['netzladen'][i] < NETZLADEN_MIN_KWH)
            if not klein:
                break
            sperre |= klein
        else:   # NETZLADEN_RUHE_V2 (V164): findet keine Ruhe -> es bleiben nur die Viertel, die jetzt genug laden; aus dieser Menge fallen nur noch welche heraus (bis V163 fiel hier die ganze Ladung weg)
            sperre |= set(i for i in range(N) if not (NETZLADEN_RUHE2 and R['netzladen'][i] >= NETZLADEN_MIN_KWH))
            while True:
                R, gewinn = _netzladen_rechnen(E, out, sperre)
                klein = set(i for i in range(N) if 0.0 < R['netzladen'][i] < NETZLADEN_MIN_KWH)
                if not klein:
                    break
                sperre |= klein
        if NETZLADEN_GLATT:   # NETZLADEN_GLATT_V1: zusammenhaengend, gleiche Leistung, Beginn und Ende kosten
            R, gewinn = netzladen_glatt(E, out, set(), R, gewinn)   # ohne die Sperren der Kleinst-Viertel: die Luecken darf der Block fuellen
        o = dict(out, R=R, _soc_ohne_nl=[s_ if a_ <= 1e-9 else math.inf for s_, a_ in zip(R0['soc'], R0['akku_aus'])])   # NETZLADEN_UNTEN_V1 (V163): fuer pruefe -- der Ladestand ohne Netzladung (nicht, wo der Akku schon ohne sie entlaedt)
        if auto_am_akku(E): auto_teile(o)
        if '_akku_wp' in out: _wp_teile(o)   # AKKU_NEBEN_WP_V1
        nz = [i for i in range(N) if R['netzladen'][i] >= NETZLADEN_MIN_KWH]
        o['netzladen'] = {'status': 'OK', 'kwh': round(sum(R['netzladen']), 2), 'eur': round(gewinn, 2), 'viertel': len(nz),
                          'erstes': iso(o['q'][nz[0]]) if nz else None}
        return o
    except Exception as e:
        o = dict(out, R=dict(R0, netzladen=[0.0] * N))
        o['netzladen'] = dict(leer, status=('FEHLER: %s -- Plan ohne Netzladung' % e)[:160])
        return o

NETZLADEN_GLATT = True        # Schalter
NETZLADEN_KANN = True         # NETZLADEN_KANN_V1 (V164): Rueckweg sed -i 's/^NETZLADEN_KANN = True/NETZLADEN_KANN = False/' (Ordner v164, diese Datei) -- dann plant er das Laden wieder, auch wenn es niemand stellen kann
EVCC_VOLL = True              # EVCC_NETZLADEN_V1 (V164): Rueckweg sed -i 's/^EVCC_VOLL = True/EVCC_VOLL = False/' (Ordner v164, diese Datei) -- dann plant er auch mit evcc gleichmaessige Teilleistung
NETZLADEN_RUHE2 = True        # NETZLADEN_RUHE_V2 (V164): Rueckweg sed -i 's/^NETZLADEN_RUHE2 = True/NETZLADEN_RUHE2 = False/' (Ordner v164, diese Datei) -- dann faellt die Ladung wieder ganz weg
NETZLADEN_WECHSEL_EUR = 0.02  # was ein Beginn oder ein Ende einer Netzladung im Plan kostet (Unruhe, Schreibvorgang)
HALTEN_GLATT = True           # HALTEN_GLATT_V1 (V136, e3712a): Rueckweg sed -i 's/^HALTEN_GLATT = True/HALTEN_GLATT = False/' ~/verteiler_teile/v141/vt_04_z4b_text_abweichung.py
HALTEN_WECHSEL_EUR = 2 * NETZLADEN_WECHSEL_EUR   # HALTEN_GLATT_V1: eine Luecke im Halteblock kostet ein Ende und einen neuen Beginn des Haltens

def _nl_laeufe(nl):
    """-> [(a, b)] zusammenhaengende Viertel mit Netzladung >= NETZLADEN_MIN_KWH (a, b einschliesslich). Rein."""
    l, a = [], None
    for i in range(len(nl)):
        an = nl[i] >= NETZLADEN_MIN_KWH
        if an and a is None: a = i
        if not an and a is not None: l.append((a, i - 1)); a = None
    if a is not None: l.append((a, len(nl) - 1))
    return l

def _nl_rein(R):
    """NETZLADEN_GLATT_V1: kein Viertel mit einer Netzladung unter NETZLADEN_MIN_KWH (die netzladen_w nicht wuenschen wuerde -- Plan und
    Wunsch blieben nicht eins; Zweitpruefer). Rein."""
    return not any(1e-6 < x < NETZLADEN_MIN_KWH for x in R['netzladen'])

def _nl_wert(R, g, laeuft=False):
    """Gewinn - Wechsel. Laedt der Akku gerade aus dem Netz (laeuft), ist der Beginn eines Blocks ab dem laufenden Viertel schon bezahlt,
    und keine Netzladung im laufenden Viertel kostet ein Ende. Rein."""
    w = 2 * len(_nl_laeufe(R['netzladen']))
    if laeuft:
        w += -1 if R['netzladen'][0] >= NETZLADEN_MIN_KWH else 1
    return g - NETZLADEN_WECHSEL_EUR * w

def _nl_laeuft(E, out):
    """NETZLADEN_GLATT_V1: steht am Akku gerade eine Netzladung (byd_manager-Fenster 'netzladen', Lauf hoechstens 20 min vor dem laufenden
    Viertel)? Unlesbar -> False (dann rechnet er wie ohne Wissen). Rein, wirft nie."""
    try:
        eg = (E.get('z4b_in') or {}).get('eigen')
        if eg:   # AKKU_EIGEN_V1
            return bool(eg['netzladen'])
        b = (E.get('z4b_in') or {}).get('byd') or {}
        if b.get('fenster_art') != 'netzladen':
            return False
        alter = (out['q'][0] - parse_iso(b['lauf'])).total_seconds() / 60.0
        return -20.0 <= alter <= 20.0
    except Exception:
        return False

def _nl_ist_kw(E, out):
    """LADEN_RUHIG_V1: mit welcher Leistung (kW, Sonne eingeschlossen) die Netzladung gerade laeuft -> float | None (laeuft keine, oder unlesbar). Rein, wirft nie."""
    try:
        if not _nl_laeuft(E, out): return None
        z = E.get('z4b_in') or {}; w = (z.get('eigen') or {}).get('lade_w') if z.get('eigen') else (z.get('byd') or {}).get('fenster_w')
        w = float(w) / 1000.0; return w if math.isfinite(w) and w > 0 else None
    except Exception:
        return None

def _nl_block(E, out, sperre, bloecke):
    """Eine Netzladung nur in den Bloecken, je Block mit gleicher Leistung. -> (R, gewinn). Wirft bei kaputtem Eingang."""
    pr = [float(x) for x in out['preis']]
    p_max = _nl_max_kw(E) * DT_H; voll = _nl_voll()
    erlaubt = set(i for a, b in bloecke for i in range(a, b + 1))
    sp = set(sperre) | (set(range(N)) - erlaubt)
    R, g = _netzladen_rechnen(E, out, sp, None, 0.0)   # im Block zaehlt der Gewinn des Blocks: ein Viertel darf fuer ein einzelnes Ziel unter der Marge liegen, nie im Verlust
    neu, cap = [], {}
    for a, b in bloecke:
        q = [i for i in range(a, b + 1) if i not in sp]
        t = sum(R['netzladen'][i] for i in q)
        if not q or t < NETZLADEN_MIN_KWH:
            continue
        n = len(q)
        if t / n < NETZLADEN_MIN_KWH:   # zu duenn: das guenstigste zusammenhaengende Stueck, das die Menge mit der Mindestleistung traegt
            L = max(1, int(t / NETZLADEN_MIN_KWH))
            s = min(range(0, n - L + 1), key=lambda x: (sum(pr[i] for i in q[x:x + L]), -x))
            q = q[s:s + L]; n = L
        neu.append((q[0], q[-1]))
        L = max(1, math.ceil(t / p_max - 0.05)) if voll else n   # EVCC_NETZLADEN_V1: das guenstigste zusammenhaengende Stueck, das die Menge mit voller Leistung traegt
        if L < n:
            s = min(range(0, n - L + 1), key=lambda x: (sum(pr[i] for i in q[x:x + L]), -x))
            q = q[s:s + L]; n = L
        for i in q:
            cap[i] = p_max if voll else min(p_max, t / n + 1e-9)
    sp2 = set(sperre) | (set(range(N)) - set(cap))
    soll = sum(R['netzladen'][i] for i in range(N))
    for _ in range(4):
        R, g = _netzladen_rechnen(E, out, sp2, cap, 0.0)
        klein = set(i for i in range(N) if 1e-6 < R['netzladen'][i] < NETZLADEN_MIN_KWH)   # ein Rundungsrest ist kein Viertel
        if klein:
            sp2 |= klein; continue
        fehlt = soll - sum(R['netzladen'][i] for i in range(N))
        voll = [i for i in cap if i not in sp2 and R['netzladen'][i] >= cap[i] - 1e-6 and cap[i] < p_max - 1e-6]
        if fehlt < 0.05 or not voll:   # was am gleichen Satz fehlt (ein Viertel traegt die Marge nicht), tragen die anderen
            break
        for i in voll:
            cap[i] = min(p_max, cap[i] + fehlt / len(voll))
    return R, g

def netzladen_glatt(E, out, sperre, R_frei, g_frei):
    """NETZLADEN_GLATT_V1: aus der Netzladung je Viertel (billigstes zuerst, oft verstreut) zusammenhaengende Bloecke mit gleicher
    Leistung. Jeder Beginn und jedes Ende kostet NETZLADEN_WECHSEL_EUR; gesucht wird der Plan mit dem hoechsten Wert = Gewinn - Wechsel:
    Bloecke glaetten, Nachbarn verbinden, einen Block streichen, solange es besser wird; keiner = Wert 0. Weich: eine grosse Ladung
    kommt immer durch, eine kleine nur, wenn sie mehr bringt als ihr Beginn und Ende. -> (R, gewinn). Wirft bei kaputtem Eingang."""
    R0 = dict(out['R'], netzladen=[0.0] * N)
    lf = _nl_laeuft(E, out)
    best = (_nl_wert(R_frei, g_frei, lf), R_frei, g_frei)
    w0 = _nl_wert(R0, 0.0, lf)
    if best[0] < w0:
        best = (w0, R0, 0.0)
    b = _nl_laeufe(R_frei['netzladen'])
    if not b:
        return best[1], best[2]
    if lf and b[0][0] > 0:   # laedt gerade: der erste Block darf im laufenden Viertel beginnen (ein Ende jetzt und ein Beginn spaeter kosten zwei Wechsel)
        R_, g_ = _nl_block(E, out, sperre, [(0, b[0][1])] + b[1:])
        if _nl_wert(R_, g_, lf) > _nl_wert(*_nl_block(E, out, sperre, b), lf) + 1e-9 and R_['netzladen'][0] >= NETZLADEN_MIN_KWH:
            b = [(0, b[0][1])] + b[1:]
    R, g = _nl_block(E, out, sperre, b)
    cur = (_nl_wert(R, g, lf) if _nl_rein(R) else -1e9, R, g, _nl_laeufe(R['netzladen']))
    for _ in range(20):
        bl = cur[3]
        kand = [bl[:k] + [(bl[k][0], bl[k + 1][1])] + bl[k + 2:] for k in range(len(bl) - 1)] + [bl[:k] + bl[k + 1:] for k in range(len(bl))]
        bester = None
        for kb in kand:
            if not kb:
                w_ = (w0, R0, 0.0, [])
            else:
                R_, g_ = _nl_block(E, out, sperre, kb)
                w_ = (_nl_wert(R_, g_, lf) if _nl_rein(R_) else -1e9, R_, g_, _nl_laeufe(R_['netzladen']))
            if bester is None or w_[0] > bester[0] + 1e-9:
                bester = w_
        if bester is None or bester[0] <= cur[0] + 1e-9:
            break
        cur = bester
    if cur[0] > best[0] + 1e-9:
        best = cur
    return best[1], best[2]

def netz_haus(R, i):
    """NETZLADEN_V1: Netz des Viertels ohne die geplante Netzladung (der Haushalt aus dem Netz). Rein."""
    nl = R.get('netzladen')
    return R['netz'][i] - (nl[i] if nl else 0.0)

def netzladen_w(out, k):
    """NETZLADEN_V1: der Wunsch fuer Viertel k -> (watt|None, grund). watt = gesamte Mindest-Ladeleistung im Viertel (PV-Anteil des
    Plans + Netzladung), None = keine Netzladung. Rein."""
    R = out['R']; nl = (R.get('netzladen') or [0.0] * N)[k]
    if nl < NETZLADEN_MIN_KWH:
        return None, '-'
    w = min(P['akku_p_max_kw'] * 1000.0, R['akku_ein'][k] / DT_H * 1000.0)
    return round(w), 'Netz %.2f kWh zu %.1f ct' % (nl, float(out['preis'][k]))

def z4b_ist(z, jetzt):
    """-> (drossel_ist|None, grenze_ist|None, modus, frisch, grund). Grenze ist: Avoid Discharge = 0 W, sonst die scharfe
    Regler-Grenze (regler_betrieb genau 'scharf'), sonst frei. Drossel ist: CHARGE_MAX nur im Modus Limit Battery Charge."""
    b = z.get('byd')
    if not b:
        return None, None, '-', False, 'byd_manager nicht lesbar'
    try:
        alter = (jetzt - parse_iso(b['lauf'])).total_seconds() / 60.0
    except Exception:
        alter = 9999.0
    frisch = -2.0 <= alter <= Z4B_IST_MAX_MIN
    m = b['modus']
    dr = float(b['drossel_w']) if (m == 'Limit Battery Charge' and b.get('drossel_w') not in (None, '')) else None
    if m == 'Avoid Discharge':
        gr = 0.0
    elif b.get('regler_betrieb') == 'scharf' and b.get('regler_w') not in (None, ''):
        gr = float(b['regler_w'])
    else:
        gr = None
    return dr, gr, m, frisch, ('' if frisch else 'byd_manager-Lauf %.0f min alt' % alter)


def _z4b_gleich(a, b):
    if a is None and b is None:
        return 1
    if a is None or b is None:
        return 0
    return 1 if abs(float(a) - float(b)) <= Z4B_GLEICH_W else 0


Z4B_VIERTEL_N = 4   # V22: das laufende und die drei naechsten Viertel (byd_manager laeuft 4 min VOR dem Verteiler; faellt ein Lauf aus, reicht k = 2)


def z4b_viertel(E, out, f_):
    """V22 Z4B_WUNSCH_V1: -> (liste|None, status). Je Viertel k = 0..3 ab jetzt die Wuensche mit dem Viertelanfang t; byd_manager v1.4
    nimmt den Eintrag, dessen t sein laufendes Viertel ist. Wirft nie."""
    if 'hausakku' in (E.get('dinge_null') or ()):   # SPEICHER_SUMME_V1 (V111): ohne Hausspeicher keine Wuensche (die Drossel teilte durch die Kapazitaet 0)
        return None, 'OK: kein Hausakku (%s)' % DINGE_NULL_TEXT if not E.get('akku_blind') else 'OK: ' + AKKU_BLIND_KURZ   # AKKU_BLIND_V1
    if akku_nicht_stellen(E): return None, 'OK: ' + AKKU_BLIND_KURZ   # AKKU_BLIND_V1: der Akku am Platz ist blind, ein anderer rechnet weiter
    try:
        liste = []
        for k in range(Z4B_VIERTEL_N):
            dw, dg = z4b_drossel(E, out, f_, k)
            gw, gg = z4b_grenze(E, out, k, nachbarn=lambda k=k: _glatt_plan(E, out, k))   # HALTEN_GLATT_V1: Nachbarn aus dem fertigen Plan
            nw, ng = netzladen_w(out, k)   # NETZLADEN_V1: in einem Netzlade-Viertel weder Drossel noch Grenze
            if nw is not None:
                dw, dg, gw, gg = None, 'frei: Netzladung', None, 'frei: Netzladung'
            e_ = {'t': iso(out['q'][k]), 'drossel_w': dw, 'grenze_w': gw, 'drossel_grund': dg[:100], 'grenze_grund': gg[:100]}
            if nw is not None:
                e_['netzladen_w'] = nw; e_['netzladen_grund'] = ng[:60]
            liste.append(e_)   # kurz: sensor.verteiler liegt bei ~13 kB Attributen (HA-Recorder-Grenze 16 kB)
        return liste, 'OK'
    except Exception as e:
        return None, ('FEHLER: %s' % e)[:200]


def z4b_felder(E, out, jetzt, outdir, schreiben):
    """V17: -> (Attribute, Kurztext). Wirft nie; schreibt z4b_schatten.csv nur mit --apply und nur mit frischem Ist.
    V22: dazu z4b_viertel / z4b_viertel_status -- die Wuensche fuer byd_manager, unabhaengig vom Ist-Vergleich."""
    z = E.get('z4b_in') or {'status': 'AUSFALL: nicht gelesen', 'byd': None, 'band': None, 'ladefaktor': None}
    a = {'z4b_status': z.get('status', 'AUSFALL'), 'z4b': None, 'z4b_viertel': None, 'z4b_viertel_status': 'FEHLER: nicht gerechnet'}
    try:
        f_, f_info = z4b_marge(z.get('band'), E['eta'], z.get('ladefaktor'))
        a['z4b_viertel'], a['z4b_viertel_status'] = z4b_viertel(E, out, f_)   # V22
        dw, dg = z4b_drossel(E, out, f_)
        gw, gg = z4b_grenze(E, out, nachbarn=lambda: _glatt_plan(E, out, 0))   # HALTEN_GLATT_V1: wie z4b_viertel k = 0
        if akku_nicht_stellen(E): dw, dg, gw, gg = None, AKKU_BLIND_KURZ, None, AKKU_BLIND_KURZ   # AKKU_BLIND_V1
        di, gi, modus, frisch, ig = z4b_ist(z, jetzt)
        d = {'drossel_wunsch_w': dw, 'drossel_ist_w': di, 'drossel_gleich': _z4b_gleich(dw, di) if frisch else None,
             'drossel_grund': (dg + ' [' + f_info + ']')[:200], 'grenze_wunsch_w': gw, 'grenze_ist_w': gi,
             'grenze_gleich': _z4b_gleich(gw, gi) if frisch else None, 'grenze_grund': gg[:200], 'ist_modus': modus, 'ist_frisch': frisch}
        a['z4b'] = d
        if not frisch and a['z4b_status'] == 'OK':
            a['z4b_status'] = ('AUSFALL: %s -- kein Vergleich' % ig)[:200]
        if schreiben and frisch:
            pf = os.path.join(outdir, 'z4b_schatten.csv'); neu = not os.path.exists(pf)
            with open(pf, 'a', newline='') as fh:
                w = csv.writer(fh)
                if neu: w.writerow(Z4B_KOPF)
                w.writerow([iso(jetzt), E['soc_pct'], E['deckel_pct'], '' if dw is None else dw, '' if di is None else di, d['drossel_gleich'],
                            '' if gw is None else gw, '' if gi is None else gi, d['grenze_gleich'], modus, dg[:120], gg[:120]])
        fw = lambda x: 'frei' if x is None else '%.0f W' % x
        kurz = 'Drossel %s / ist %s . Grenze %s / ist %s%s' % (fw(dw), fw(di), fw(gw), fw(gi), '' if frisch else ' (Ist alt)')
        return a, kurz
    except Exception as e:
        a['z4b_status'] = ('FEHLER: %s' % e)[:200]
        return a, a['z4b_status']


# ---------------- V12/V13 (23.09.2026): Klartext fuer die Anzeige ----------------
# Betreiber 23.09.: "keine begriffe wie tier 2 oder so" / "das nervt wenn es ueberall anders heisst". Die Gruende im Plan bleiben intern
# wie sie sind (Selbsttest, Plan-Datei, Terminal); was nach HA geht, geht durch klartext() (Plan-Gruende) und schoen() (alle
# Anzeige-Felder: Umlaute, Komma, EUR -> Euro-Zeichen, Trenner, Wortliste). Wortliste (V13): PV-Ueberschuss . freier Akku (was das
# Haus bis zum naechsten Vollladen nicht braucht) . Akku-Untergrenze statt Floor . Ladeziel statt Deckel . Heizstab statt Ohmpilot.
# Praefixe, die Leser pruefen, bleiben: 'OK'/'FEHLER'/'AUSFALL' am Anfang eines Status, 'laeuft: '/'steht: ' in grund.wp.
def _k(x, n=1):
    return ('%.*f' % (n, float(x))).replace('.', ',')

def _k2(x, y):
    """zwei Zahlen, die der Satz vergleicht: gerundet gleich ('3,0 kW, braucht 3,0 kW') waere der Grund unverstaendlich -> dann eine Stelle mehr"""
    if _k(x) != _k(y):
        return _k(x), _k(y)
    return (_k(x, 2), _k(y, 2)) if _k(x, 2) != _k(y, 2) else ('knapp ' + _k(y), _k(y))   # KNAPP_WORT_V1: der Grund selbst kam schon gerundet ('es fehlen 2,30 kWh, er lohnt erst ab 2,30 kWh')

_FREI = 'freier Akku'
_KLAR = [
    (r'^kuehlt gerade$', lambda m: 'k\u00fchlt gerade'),   # WP_KUEHLT_V1
    (r'^kein Waermebedarf', lambda m: 'kein W\u00e4rmebedarf'),   # KLAR_WORT_V1 (V164): ohne '(Sommer)', das stand auch im Dezember
    (r'^Puffer an der Decke$', lambda m: 'Puffer voll'),
    (r'^Ziel unten erreicht \(([\d.]+) >= ([\d.]+) C\)$', lambda m: 'Puffer unten am Ziel (%s \u00b0C)' % _k(m.group(1))),
    (r'^Puffer ueber Startrahmen ([\d.]+) kWh$', lambda m: 'Puffer \u00fcber dem Startrahmen (%s kWh)' % _k(m.group(1), 0)),
    (r'^Startrahmen live: Dreiklang ([\d.]+) >= ([\d.]+) kWh$', lambda m: 'Puffer \u00fcber dem Startrahmen (%s von %s kWh)' % (_k(m.group(1), 0), _k(m.group(2), 0))),
    (r'^Platz bis Ziel ([\d.]+) kWh < ([\d.]+)', lambda m: ('Puffer fast voll' if '.' not in m.group(2) else 'Puffer noch nicht leer genug') + ': %s kWh Platz, ein Lauf lohnt erst ab %s kWh' % (_k(m.group(1)), _k(m.group(2), 1 if '.' in m.group(2) else 0))),
    (r'^unten ([\d.]+) C > Startschranke ([\d.]+) C', lambda m: 'Puffer unten noch zu warm (%s \u00b0C, Start erst ab %s \u00b0C)' % (_k(m.group(1)), _k(m.group(2), 0))),
    (r'^Pause < (\d+) min$', lambda m: 'Pause nach dem letzten Lauf (%s min)' % m.group(1)),
    (r'^Optimierer: nicht jetzt \(Lauf endet\)$', lambda m: 'Lauf endet, sp\u00e4ter g\u00fcnstiger'),
    (r'^Optimierer: nicht jetzt$', lambda m: 'sp\u00e4ter g\u00fcnstiger'),
    (r'^Optimierer: Start nur bei Tag', lambda m: 'Start nur bei Tag'),
    (r'^Optimierer: spaeter guenstiger \[([a-z_]+) ([\d.]+)(?:\|([a-z_]+) ([\d.]+))?\] \(die Regel wuerde jetzt starten: (.*)\)$',   # GRUND_POSTEN_V1
     lambda m: posten_satz(m.group(1), m.group(2), m.group(3), m.group(4), klartext(m.group(5)))),
    (r'^Optimierer: spaeter guenstiger \(die Regel wuerde jetzt starten: (.*)\)$', lambda m: 'sp\u00e4ter g\u00fcnstiger (jetzt ginge es auch: %s)' % klartext(m.group(1))),
    (r'^Tier 1: Ueberschuss ([\d.]+) kW >= Aufnahme ([\d.]+) kW$', lambda m: 'PV-\u00dcberschuss reicht (%s kW, die WP braucht %s kW)' % (_k(m.group(1)), _k(m.group(2)))),
    (r'^(?:Optimierer: )?Tier 2:? Akku ([\d.]+) kWh frei traegt ([\d.]+) kW( \(kein Tier-1-Fenster im Horizont\))?$',
     lambda m: '%s hilft mit %s kW (%s kWh, die das Haus bis zum n\u00e4chsten Vollladen nicht braucht)%s'
               % (_FREI, _k(m.group(2)), _k(m.group(1)), ' \u2013 in den n\u00e4chsten 48 h kommt kein PV-\u00dcberschuss, der reicht' if m.group(3) else '')),
    (r'^Tier 2 wartet auf Tier 1 ab (.+?) \(Puffer reicht bis dahin: ([\d.]+) kWh\)$',
     lambda m: 'wartet auf PV-\u00dcberschuss ab %s \u2013 der Puffer reicht bis dahin, der Akku bleibt f\u00fcrs Haus' % m.group(1)),
    (r'^Mindestlaufzeit(?: (\d+) min)?$', lambda m: 'Mindestlaufzeit (%s min)' % (m.group(1) or 30)),
    (r'^Peak: wartet auf die Mittagsspitze ab (\d\d:\d\d) \(Lauf ~(\d+) min, spaetestens (\d\d:\d\d)\)$',   # WP_PEAK_V1
     lambda m: 'wartet auf die Mittagssonne ab %s \u2013 der Lauf (~%s h) passt auch vorsichtig gerechnet, sp\u00e4testens Start %s' % (m.group(1), _k(int(m.group(2)) / 60.0), m.group(3))),
    (r'^kein Ueberschuss und Akku am Floor$', lambda m: 'kein PV-\u00dcberschuss, der Akku bleibt f\u00fcrs Haus'),
    (r'^kein Ueberschuss$', lambda m: 'kein PV-\u00dcberschuss'),   # OHNE_AKKU_TEXT_V1 (V156)
    (r'^Ueberschuss ([\d.]+) reicht nicht fuer ([\d.]+) kW$', lambda m: 'zu wenig PV-\u00dcberschuss: %s kW, die WP braucht %s kW' % _k2(m.group(1), m.group(2))),
    (r'^Ueberschuss reicht nicht fuer einen Mindestlauf$', lambda m: 'der PV-\u00dcberschuss h\u00e4lt keinen Mindestlauf durch'),
    (r'^Holzfeuer laedt den Puffer$', lambda m: 'das Holzfeuer l\u00e4dt den Puffer'),   # WP_NEBEN_HOLZ_V1 (V156)
    (r'^kein Ueberschuss, Tier 2 leer', lambda m: 'kein PV-\u00dcberschuss, und den Akku braucht das Haus bis zum n\u00e4chsten Vollladen'),
    (r'^Ueberschuss ([\d.]+) \+ Tier 2 ([\d.]+) kWh reichen nicht fuer ([\d.]+) kW$',
     lambda m: 'zu wenig: %s kW PV-\u00dcberschuss und %s kWh %s reichen nicht f\u00fcr %s kW' % (_k(m.group(1)), _k(m.group(2)), _FREI, _k(m.group(3)))),
    (r'^Mindestlauf aus dem Akku nicht gedeckt \(([\d.]+) kWh noetig, ([\d.]+) frei\)$',   # MINLAUF_AKKU_V1
     lambda m: 'Akku reicht nicht f\u00fcr den k\u00fcrzesten Lauf (%s kWh n\u00f6tig, %s kWh %s)' % (_k(m.group(1), 2), _k(m.group(2), 2), _FREI)),
    (r'^Aufnahme nicht ohne Netz deckbar$', lambda m: 'ginge nur mit Netzstrom'),
    (r'^Eigene Regelung: Lauf (aus dem Netz|aus dem Akku|aus Akku und Netz) \((Netz )?(-?[\d.]+) ct\)$', lambda m: 'heizt nach eigener Regelung \u00b7 %s (%s%s ct/kWh)' % (m.group(1), m.group(2) or '', _k(m.group(3)))),   # SELBST_HEIZT_V1 (V166): die Kachel nimmt den Teil vor dem Mittelpunkt
    (r'^Haus: Lauf aus dem Netz \((-?[\d.]+) ct\)$', lambda m: 'das Haus braucht W\u00e4rme: die WP heizt aus dem Netz (%s ct/kWh)' % _k(m.group(1))),   # VORLAUF_FREMD_V1 (V157)
    (r'^Haus: Lauf (aus dem Akku|aus Akku und Netz) \(Netz (-?[\d.]+) ct\)$', lambda m: 'das Haus braucht W\u00e4rme: die WP heizt %s (Netz %s ct/kWh)' % (m.group(1), _k(m.group(2)))),   # AKKU_NEBEN_WP_V1 (V163)
    (r'^Warmwasser: Lauf (aus dem Akku|aus Akku und Netz) \(Netz (-?[\d.]+) ct\)$', lambda m: 'Warmwasser: die WP l\u00e4uft daf\u00fcr %s (Netz %s ct/kWh)' % (m.group(1), _k(m.group(2)))),   # AKKU_NEBEN_WP_V1
    (r'^Holz aus: Pflicht-Lauf aus dem Netz \((-?[\d.]+) ct\)$', lambda m: 'Holz aus: die WP heizt aus dem Netz (%s ct/kWh)' % _k(m.group(1))),   # NETZ_WP_V1
    (r'^Tier 2 wartet auf Tier 1 ab (.+?) \(Warmwasser reicht bis dahin\)$', lambda m: 'wartet auf Sonne ab %s, das Warmwasser reicht bis dahin' % _ab_zeit(m.group(1))),   # WW_AUS_PUFFER_V1 (V156)
    (r'^Warmwasser warm genug$', lambda m: 'Warmwasser warm genug'),   # WW_AUS_PUFFER_V1 (V156)
    (r'^Warmwasser fehlt ([\d.]+) kWh, ein Lauf lohnt ab ([\d.]+)$', lambda m: 'Warmwasser noch nicht leer genug: %s kWh fehlen, ein Lauf lohnt erst ab %s kWh' % _k2(m.group(1), m.group(2))),
    (r'^Warmwasser: Lauf aus dem Netz \((-?[\d.]+) ct\)$', lambda m: 'Warmwasser: die WP l\u00e4uft daf\u00fcr aus dem Netz (%s ct/kWh)' % _k(m.group(1))),   # WW_AUS_PUFFER_V1 (V156)
    (r'^Holz aus: Pflicht-Lauf (aus dem Akku|aus Akku und Netz) \(Netz (-?[\d.]+) ct\)$', lambda m: 'Holz aus: die WP heizt %s (Netz %s ct/kWh)' % (m.group(1), _k(m.group(2)))),   # AKKU_NEBEN_WP_V1
    (r'^Urlaub: Notlauf (aus dem Akku|aus Akku und Netz) \(Netz (-?[\d.]+) ct\)$', lambda m: 'Urlaub: die WP heizt %s, sonst f\u00e4llt das Haus unter die Notgrenze (Netz %s ct/kWh)' % (m.group(1), _k(m.group(2)))),   # AKKU_NEBEN_WP_V1
    (r'^Urlaub: Vorheizen (aus dem Akku|aus Akku und Netz) \(Netz (-?[\d.]+) ct\)$', lambda m: 'Urlaub: Vorheizen vor der R\u00fcckkehr %s (Netz %s ct/kWh)' % (m.group(1), _k(m.group(2)))),   # AKKU_NEBEN_WP_V1
    (r'^Urlaub: Notlauf aus dem Netz \((-?[\d.]+) ct\)$', lambda m: 'Urlaub: die WP heizt aus dem Netz, sonst f\u00e4llt das Haus unter die Notgrenze (%s ct/kWh)' % _k(m.group(1))),   # URLAUB_V1
    (r'^Urlaub: Vorheizen aus dem Netz \((-?[\d.]+) ct\)$', lambda m: 'Urlaub: Vorheizen vor der R\u00fcckkehr aus dem Netz (%s ct/kWh)' % _k(m.group(1))),   # URLAUB_V1
    (r'^Auto laedt aus dem Netz', lambda m: 'das Auto l\u00e4dt aus dem Netz \u2013 die WP startet nicht'),   # V15
    (r'^Auto vor WP: das Auto nimmt ([\d.]+) kW PV-Ueberschuss$', lambda m: 'Auto vor WP: das Auto nimmt %s kW PV-\u00dcberschuss' % _k(m.group(1))),   # V29
]

# GRUND_POSTEN_V1 (23.10.2026, Div. 304, Betreiber 23.10.: Kachel 'sp\u00e4ter \u00b7 Akku voller'): der Posten aus grund_posten() in Worten, Menge in
# ihrer Einheit, nie Euro; Menge 0 -> ohne Zahl. Satz: 'sp\u00e4ter \u00b7 <Kurz> \u2013 <Posten>[, daf\u00fcr <Gegenposten>] (jetzt ginge es auch: <Regel>)'.
# Die Kachel (wpKurz) nimmt den Teil vor ' (' und davon den vor ' \u2013 ': 'sp\u00e4ter \u00b7 Akku voller' (<= 30 Zeichen); kein ':' davor (wpGrund
# schneidet am Doppelpunkt). Der ganze Satz hoechstens POSTEN_SATZ_MAX Zeichen: gekuerzt wird nur die Regel in der Klammer.
POSTEN_KURZ = {'netz': 'weniger Netz', 'export': 'mehr Einspeisung', 'akku_wp': 'Akku geschont', 'starts': 'Starts sparen', 'holz': 'weniger Holz',
               'ladung': 'weniger Holz', 'puffer_ende': 'Puffer voller', 'akku_ende': 'Akku voller', 'auto': 'Auto voller', 'defizit': 'Haus w\u00e4rmer'}
POSTEN_WORTE = {   # (mit Menge, ohne Menge) -- gute Richtung
    'netz': ('%s kWh weniger Netzstrom', 'Netzstrom billiger'),
    'export': ('%s kWh mehr eingespeist', 'Einspeisung besser bezahlt'),
    'akku_wp': ('WP nimmt %s kWh weniger aus dem Akku', 'WP schont den Akku'),
    'starts': ('spart %s Starts', 'weniger Starts'),
    'holz': ('%s kWh weniger Holz', 'weniger Holz'),
    'ladung': ('%s Holzladungen weniger', 'weniger Holz'),
    'puffer_ende': ('Puffer in 48 h %s kWh voller', 'Puffer in 48 h voller'),
    'akku_ende': ('Akku in 48 h %s kWh voller', 'Akku in 48 h voller'),
    'auto': ('Auto l\u00e4dt %s kWh mehr', 'Auto l\u00e4dt mehr'),
    'defizit': ('Haus k\u00fchlt %s kWh weniger aus', 'Haus k\u00fchlt weniger aus'),
}
POSTEN_GEGEN = {   # (mit Menge, ohne Menge) -- schlechte Richtung, nach 'daf\u00fcr'
    'netz': ('%s kWh mehr Netzstrom', 'Netzstrom teurer'),
    'export': ('%s kWh weniger eingespeist', 'weniger Einspeisung'),
    'akku_wp': ('WP nimmt %s kWh mehr aus dem Akku', 'WP nimmt mehr aus dem Akku'),
    'starts': ('%s Starts mehr', 'mehr Starts'),
    'holz': ('%s kWh mehr Holz', 'mehr Holz'),
    'ladung': ('%s Holzladungen mehr', 'mehr Holz'),
    'puffer_ende': ('Puffer %s kWh leerer', 'Puffer leerer'),
    'akku_ende': ('Akku %s kWh leerer', 'Akku leerer'),
    'auto': ('Auto l\u00e4dt %s kWh weniger', 'Auto l\u00e4dt weniger'),
    'defizit': ('Haus k\u00fchlt %s kWh mehr aus', 'Haus k\u00fchlt mehr aus'),
}
POSTEN_SATZ_MAX = 160   # = die Kuerzung von wp_freigabe_grund in klartext_attrs

def posten_wort(k, menge, worte=None):
    """GRUND_POSTEN_V1 -> Worte fuer den Posten k mit der Menge (Text aus dem Plan-Grund); unbekannter Posten -> 'Bewertung besser'."""
    w = POSTEN_WORTE if worte is None else worte
    if k not in w:
        return 'Bewertung besser'
    mit, ohne = w[k]
    x = float(menge)
    if k in ('starts', 'ladung'):
        n = int(round(x))
        if n < 1:
            return ohne
        if n == 1:
            if w is POSTEN_GEGEN:
                return 'ein Start mehr' if k == 'starts' else 'eine Holzladung mehr'
            return 'spart 1 Start' if k == 'starts' else 'eine Holzladung weniger'
        return mit % n
    if x < 0.05:
        return ohne
    return mit % _k(x, 0 if x >= 10 else 1)

def posten_satz(k, m, kg, mg, regel):
    """GRUND_POSTEN_V1 -> der Anzeige-Satz (<= POSTEN_SATZ_MAX Zeichen; gekuerzt wird nur die Regel, die Klammer bleibt zu)."""
    kopf = 'sp\u00e4ter \u00b7 ' + POSTEN_KURZ.get(k, 'Bewertung besser') + _GS + posten_wort(k, m)
    if kg:
        kopf += ', daf\u00fcr ' + posten_wort(kg, mg, POSTEN_GEGEN)
    rest = POSTEN_SATZ_MAX - len(kopf) - len(' (jetzt ginge es auch: ') - 1
    if rest < 12:
        return _kurz(kopf, POSTEN_SATZ_MAX)
    if len(regel) > rest:
        regel = regel.split(' (')[0]   # erst die Klammer der Regel weg (sonst bliebe sie offen), dann am Wortende
    return kopf + ' (jetzt ginge es auch: ' + _kurz(regel, rest) + ')'

def _ab_zeit(s):
    """KLARTEXT_VOLL_V1: 'TT.MM. HH:MM' -> 'HH:MM' (heute) bzw. 'morgen HH:MM'; sonst unveraendert."""
    import re
    m = re.match(r'^(\d\d)\.(\d\d)\. (\d\d:\d\d)$', s)
    if not m:
        return s
    h = now_tz().date(); dm = (int(m.group(1)), int(m.group(2)))
    if dm == (h.day, h.month):
        return m.group(3)
    mo = h + dt.timedelta(days=1)
    return ('morgen ' + m.group(3)) if dm == (mo.day, mo.month) else s

_MD = ' \u00b7 '; _GS = ' \u2013 '   # Kern-Trenner (die Kachel nimmt erst den Teil vor ' \u2013 ', dann den vor ' \u00b7 ')
_KLAR_NEU = {   # KLARTEXT_VOLL_V1: Regex wie in _KLAR -> Satz mit kurzem Kern (<= 18 Zeichen vor dem ersten Trenner)
    r'^Puffer ueber Startrahmen ([\d.]+) kWh$': lambda m: 'Puffer reicht' + _MD + '\u00fcber dem Startrahmen (%s kWh)' % _k(m.group(1), 0),
    r'^Startrahmen live: Dreiklang ([\d.]+) >= ([\d.]+) kWh$': lambda m: 'Puffer reicht' + _MD + '\u00fcber dem Startrahmen (%s von %s kWh)' % (_k(m.group(1), 0), _k(m.group(2), 0)),
    r'^Tier 1: Ueberschuss ([\d.]+) kW >= Aufnahme ([\d.]+) kW$': lambda m: 'Sonne reicht (PV-\u00dcberschuss %s kW, die WP braucht %s kW)' % (_k(m.group(1)), _k(m.group(2))),
    r'^Ziel unten erreicht \(([\d.]+) >= ([\d.]+) C\)$': lambda m: 'Puffer am Ziel (unten %s \u00b0C)' % _k(m.group(1)),
    r'^Pause < (\d+) min$': lambda m: 'Pause nach Lauf (%s min)' % m.group(1),
    r'^Optimierer: nicht jetzt \(Lauf endet\)$': lambda m: 'sp\u00e4ter g\u00fcnstiger' + _MD + 'Lauf endet',
    r'^(?:Optimierer: )?Tier 2:? Akku ([\d.]+) kWh frei traegt ([\d.]+) kW( \(kein Tier-1-Fenster im Horizont\))?$':
        lambda m: '%s hilft%s%s kW (%s kWh, die das Haus bis zum n\u00e4chsten Vollladen nicht braucht)%s'
                  % (_FREI, _MD, _k(m.group(2)), _k(m.group(1)), _GS + 'in den n\u00e4chsten 48 h kommt kein PV-\u00dcberschuss, der reicht' if m.group(3) else ''),
    r'^Tier 2 wartet auf Tier 1 ab (.+?) \(Puffer reicht bis dahin: ([\d.]+) kWh\)$':
        lambda m: 'wartet auf Sonne' + _MD + 'ab %s' % _ab_zeit(m.group(1)) + _GS + 'dann reicht der PV-\u00dcberschuss, der Puffer h\u00e4lt bis dahin, der Akku bleibt f\u00fcrs Haus',
    r'^kein Ueberschuss und Akku am Floor$': lambda m: 'kein PV-\u00dcberschuss' + _GS + 'der Akku bleibt f\u00fcrs Haus',
    r'^kein Ueberschuss$': lambda m: 'kein PV-\u00dcberschuss',   # OHNE_AKKU_TEXT_V1 (V156)
    r'^Ueberschuss ([\d.]+) reicht nicht fuer ([\d.]+) kW$': lambda m: 'zu wenig Sonne' + _GS + '%s kW PV-\u00dcberschuss, die WP braucht %s kW' % _k2(m.group(1), m.group(2)),
    r'^Ueberschuss reicht nicht fuer einen Mindestlauf$': lambda m: 'zu wenig Sonne' + _GS + 'der PV-\u00dcberschuss h\u00e4lt keinen Mindestlauf durch',
    r'^Holzfeuer laedt den Puffer$': lambda m: 'Holzfeuer' + _GS + 'es l\u00e4dt den Puffer, die WP wartet',   # WP_NEBEN_HOLZ_V1 (V156)
    r'^kein Ueberschuss, Tier 2 leer': lambda m: 'kein PV-\u00dcberschuss' + _GS + 'den Akku braucht das Haus bis zum n\u00e4chsten Vollladen',
    r'^Ueberschuss ([\d.]+) \+ Tier 2 ([\d.]+) kWh reichen nicht fuer ([\d.]+) kW$':
        lambda m: 'zu wenig Sonne' + _GS + '%s kW PV-\u00dcberschuss und %s kWh %s reichen nicht f\u00fcr %s kW' % (_k(m.group(1)), _k(m.group(2)), _FREI, _k(m.group(3))),
    r'^Aufnahme nicht ohne Netz deckbar$': lambda m: 'br\u00e4uchte Netzstrom',
    r'^Haus: Lauf aus dem Netz \((-?[\d.]+) ct\)$': lambda m: 'Haus braucht W\u00e4rme' + _MD + 'WP aus dem Netz (%s ct/kWh)' % _k(m.group(1)),   # VORLAUF_FREMD_V1 (V157)
    r'^Haus: Lauf (aus dem Akku|aus Akku und Netz) \(Netz (-?[\d.]+) ct\)$': lambda m: 'Haus braucht W\u00e4rme' + _MD + 'WP %s (Netz %s ct/kWh)' % (m.group(1), _k(m.group(2))),   # AKKU_NEBEN_WP_V1 (V163)
    r'^Warmwasser: Lauf (aus dem Akku|aus Akku und Netz) \(Netz (-?[\d.]+) ct\)$': lambda m: 'Warmwasser' + _MD + 'WP %s (Netz %s ct/kWh)' % (m.group(1), _k(m.group(2))),   # AKKU_NEBEN_WP_V1
    r'^Holz aus: Pflicht-Lauf aus dem Netz \((-?[\d.]+) ct\)$': lambda m: 'Holz aus' + _MD + 'WP aus dem Netz (%s ct/kWh)' % _k(m.group(1)),   # NETZ_WP_V1
    r'^Tier 2 wartet auf Tier 1 ab (.+?) \(Warmwasser reicht bis dahin\)$':   # WW_AUS_PUFFER_V1 (V156)
        lambda m: 'wartet auf Sonne' + _MD + 'ab %s' % _ab_zeit(m.group(1)) + _GS + 'dann reicht der PV-\u00dcberschuss, das Warmwasser reicht bis dahin, der Akku bleibt f\u00fcrs Haus',
    r'^Warmwasser warm genug$': lambda m: 'Warmwasser warm' + _GS + 'die WP muss jetzt nichts nachladen',   # WW_AUS_PUFFER_V1 (V156)
    r'^Warmwasser fehlt ([\d.]+) kWh, ein Lauf lohnt ab ([\d.]+)$': lambda m: 'Warmwasser' + _MD + 'ein Lauf lohnt noch nicht' + _GS + 'es fehlen %s kWh, er lohnt erst ab %s kWh' % _k2(m.group(1), m.group(2)),
    r'^Warmwasser: Lauf aus dem Netz \((-?[\d.]+) ct\)$': lambda m: 'Warmwasser' + _MD + 'WP aus dem Netz (%s ct/kWh)' % _k(m.group(1)),   # WW_AUS_PUFFER_V1 (V156)
    r'^Holz aus: Pflicht-Lauf (aus dem Akku|aus Akku und Netz) \(Netz (-?[\d.]+) ct\)$': lambda m: 'Holz aus' + _MD + 'WP %s (Netz %s ct/kWh)' % (m.group(1), _k(m.group(2))),   # AKKU_NEBEN_WP_V1
    r'^Urlaub: Notlauf (aus dem Akku|aus Akku und Netz) \(Netz (-?[\d.]+) ct\)$': lambda m: 'Urlaub' + _MD + 'Notheizen %s (Netz %s ct/kWh)' % (m.group(1), _k(m.group(2))),   # AKKU_NEBEN_WP_V1
    r'^Urlaub: Vorheizen (aus dem Akku|aus Akku und Netz) \(Netz (-?[\d.]+) ct\)$': lambda m: 'Urlaub' + _MD + 'Vorheizen %s (Netz %s ct/kWh)' % (m.group(1), _k(m.group(2))),   # AKKU_NEBEN_WP_V1
    r'^Urlaub: Notlauf aus dem Netz \((-?[\d.]+) ct\)$': lambda m: 'Urlaub' + _MD + 'Notheizen aus dem Netz (%s ct/kWh)' % _k(m.group(1)),   # URLAUB_V1
    r'^Urlaub: Vorheizen aus dem Netz \((-?[\d.]+) ct\)$': lambda m: 'Urlaub' + _MD + 'Vorheizen aus dem Netz (%s ct/kWh)' % _k(m.group(1)),   # URLAUB_V1
    r'^Mindestlauf aus dem Akku nicht gedeckt \(([\d.]+) kWh noetig, ([\d.]+) frei\)$':   # MINLAUF_AKKU_V1
        lambda m: 'Akku reicht nicht' + _GS + 'f\u00fcr den k\u00fcrzesten Lauf %s kWh n\u00f6tig, %s kWh %s' % (_k(m.group(1), 2), _k(m.group(2), 2), _FREI),
    r'^Auto laedt aus dem Netz': lambda m: 'Auto l\u00e4dt aus Netz' + _GS + 'die WP startet nicht',
}

def _kurz(s, n):
    """KLARTEXT_VOLL_V1: auf n Zeichen am Wortende kuerzen (wie wpKurz der Kachel), mit Auslassungszeichen."""
    s = str(s)
    if len(s) <= n:
        return s
    c = s[:n - 1]; i = c.rfind(' ')
    return (c[:i] if i > n * 0.6 else c) + '\u2026'

def klartext(g):
    import re
    s = str(g); zus = ''
    mz = re.search(r' \. erst ([\d.]+) kWh Reserve in den Akku \(erwartete Geraete\)$', s)   # V26: der Zusatz aus Schritt 2
    if mz:
        s = s[:mz.start()]
        zus = ' ' + chr(0x2013) + ' erst %s kWh in den Akku f' % _k(mz.group(1)) + chr(0xfc) + 'r die erwarteten Ger' + chr(0xe4) + 'te'
    mv = re.search(r' \. erst ([\d.]+) kWh in den Akku fuer Abend und Nacht$', s)   # AKKU_VOR_WP_V1: der Zusatz aus Schritt 2
    if mv:
        s = s[:mv.start()]
        zus = ' ' + chr(0x2013) + ' erst %s kWh in den Akku f' % _k(mv.group(1)) + chr(0xfc) + 'r Abend und Nacht'
        if s.startswith('kein Ueberschuss'):   # die PV ging in den Akku, nicht 'kein Ueberschuss'
            return 'Akku zuerst' + _MD + 'noch %s kWh f' % _k(mv.group(1)) + chr(0xfc) + 'r Abend und Nacht'
    for rx, f in _KLAR:
        m = re.match(rx, s)
        if m:
            t = (_KLAR_NEU.get(rx) or f)(m)
            if zus and t.startswith('Puffer unten noch zu warm ('):   # die Kurzformen der Kachel (wpKurz) verlangen den Satz ohne Zusatz
                t = 'Puffer zu warm (unten ' + t[len('Puffer unten noch zu warm ('):]
            return t + zus
    return s + zus

try:   # V14: EINE Quelle fuer Anzeige-Texte -- ~/klartext.py (auch cockpit_publisher)
    from klartext import schoen, VERSION as KLARTEXT_VERSION
except Exception as _e_kt:   # sichtbarer Rueckfall: Rohtext + Hinweis im Status, der Plan laeuft weiter
    KLARTEXT_VERSION = 'FEHLT: %s' % str(_e_kt)[:60]
    def schoen(s):
        return s
def klartext_attrs(a):
    """V12: die Plan-Gruende in Klartext -- Praefixe 'laeuft: '/'steht: ' und die Trenner ' -- ' bleiben hier noch (schoen() macht sie)."""
    g = dict(a.get('grund') or {})
    w = str(g.get('wp', ''))
    for pre in ('laeuft: ', 'steht: '):
        if w.startswith(pre):
            rest = w[len(pre):]; teil = rest.split(' -- ', 1)
            g['wp'] = pre + klartext(teil[0]) + ((' -- ' + teil[1]) if len(teil) > 1 else '')
    a['grund'] = g
    if 'wp_freigabe_grund' in a and a['wp_freigabe_grund']:
        a['wp_freigabe_grund'] = _kurz(klartext(a['wp_freigabe_grund']), 160)   # KLARTEXT_VOLL_V1
    return a

# KLARTEXT_VOLL_V1 TEXT_WACHE: interne Woerter, die nie auf der Front stehen (REGELN 11.83). Fehlertexte (FEHLER/AUSFALL am Anfang)
# sind der Fehlerkanal und bleiben technisch. Gemessen 11.10. an 111 echten Attribut-Staenden vom 09./10.10.: 0 Treffer.
TEXT_INTERN = ('Tier', 'Optimierer', 'Floor', 'Deckel', 'Ohmpilot', 'Sonnenstrom', 'Horizontende', 'Vollstand', 'Ueberschuss', 'Bruecke')
TEXT_FELDER = ('wp_freigabe_grund', 'wp_schwelle_grund', 'geraete_text', 'deckel_grund', 'status', 'geraete_status', 'abw_status',
               'z4_status', 'auto_status', 'delta2_status')   # = die Felder von schoen_attrs

def text_leck(a):
    """KLARTEXT_VOLL_V1: -> '' oder 'feld: Wort . feld: Wort' (<= 160 Zeichen) fuer jedes Anzeige-Feld mit internem Wort."""
    import re
    rx = re.compile(r'\b(%s)\b' % '|'.join(TEXT_INTERN))
    felder = [('grund.' + k, v) for k, v in sorted((a.get('grund') or {}).items())] + [(k, a.get(k)) for k in TEXT_FELDER]
    for n_, v in sorted((a.get('geraete') or {}).items()):
        if isinstance(v, dict):
            felder += [('geraete.%s.grund' % n_, v.get('grund')), ('geraete.%s.netzfrei_text' % n_, v.get('netzfrei_text'))]
    for d_, v in sorted((a.get('platz') or {}).items()):
        if isinstance(v, dict):
            felder.append(('platz.%s.hinweis' % d_, v.get('hinweis')))
    treffer = []
    for f_, v in felder:
        if not isinstance(v, str) or v.startswith(('FEHLER', 'AUSFALL')):
            continue
        w = sorted(set(rx.findall(v)))
        if w:
            treffer.append('%s: %s' % (f_, ', '.join(w)))
    return ' . '.join(treffer)[:160]

def schoen_attrs(a):
    """V13: jedes Anzeige-Feld durch schoen(). Nach attrs() UND nach geraete/z4/abweichung (main), vor dem Schreiben."""
    g = dict(a.get('grund') or {})
    for k in list(g):
        g[k] = schoen(g[k])
    a['grund'] = g
    for k in ('wp_freigabe_grund', 'wp_schwelle_grund', 'geraete_text', 'deckel_grund', 'status', 'geraete_status', 'abw_status', 'z4_status', 'auto_status', 'delta2_status'):
        if isinstance(a.get(k), str):
            a[k] = schoen(a[k])
    ger = a.get('geraete')
    if isinstance(ger, dict):
        a['geraete'] = {n: (dict(v, grund=schoen(v.get('grund')), **({'netzfrei_text': schoen(v['netzfrei_text'])} if v.get('netzfrei_text') else {}))
                            if isinstance(v, dict) else v) for n, v in ger.items()}   # V24: netzfrei_text auch
    if KLARTEXT_VERSION.startswith('FEHLT') and isinstance(a.get('status'), str):   # V14
        a['status'] = a['status'] + ' . Anzeige roh (klartext.py fehlt)'
    a['klartext'] = KLARTEXT_VERSION
    pl = a.get('platz')
    if isinstance(pl, dict):
        a['platz'] = {d: (dict(v, hinweis=schoen(v['hinweis'])) if isinstance(v, dict) and v.get('hinweis') else v) for d, v in pl.items()}
    return a

# HOLZ_EINE_ZEIT_V1 (01.01.2027): Der neue Waermeplaner sagt Holz an, wenn es noetig ist, und rechnet fuer die Waermepumpe, als kaeme so bald niemand (HOLZ_NACH_BEDARF_V1). Ausgegeben wurden die
# Reihen dieser Vorsicht: die Kachel sagte 'Holz noetig ab 19:00', das Diagramm 'anheizen morgen 6 Uhr' und ein Warmwasser, das nachts kalt wird. Ein Bewohner braucht eine Zeit: Ausgegeben wird
# die Waerme, wie sie mit dem angesagten Feuer verlaeuft. Geschaltet wird weiter nach der vorsichtigen Rechnung: kein Stellweg liest _gezeigt. Rueckweg: False
HOLZ_EINE_ZEIT = True
WAERME_REIHEN = ('holz', 'solar', 'bedarf', 'floor_eff', 'unten', 'puffer', 'defizit', 'ww_c', 'ww_holz', 'ww_solar', 'ww_abbrand', 'ww_puffer')

def gezeigt(out):
    """HOLZ_EINE_ZEIT_V1 -> der Plan, wie ihn Seite und Plan-Datei zeigen. Rein."""
    return dict(out, R=dict(out['R'], **out['_gezeigt'])) if HOLZ_EINE_ZEIT and out.get('_gezeigt') else out

def attrs(E, out, status, verletz):
    gz_ = gezeigt(out); g = teil('texte', lambda: gruende(E, out), dict); tz = teil('texte', lambda: tageszahlen(gz_), dict); pz = teil('texte', lambda: platz_zahlen(out, 'waermepumpe' not in (E.get('dinge_null') or ())), dict)   # TEIL_FEHLT_V1: nur Anzeige
    a = {'version': VERSION, 'stand': iso(out['jetzt']), 'status': status, 'rechenzeit_s': out['rechenzeit_s'],
         'plan_stand': iso(E['plan_stand']), 'waermeplan_stand': iso(E['wf_stand']), 'tibber_status': E['tib_status'] + (' . ' + E['tib_hinweis'] if E.get('tib_hinweis') else ''),
         'einspeisung_quelle': E.get('einspeisung_quelle'),   # K08_EINSPEISUNG_V1
         'eingang_ersatz': E.get('eingang_ersatz'),   # EINGANG_LETZT_V1: '' = alle Messwerte frisch, sonst welcher aus dem letzten Lesen (None = Schalter aus)
         'guetegrad': E.get('guetegrad'), 'guetegrad_quelle': E.get('guetegrad_quelle'),   # V57 GUETE_KERN_V1
         'decke_kwh': min(out['decke'], E.get('decke_warm_kwh', out['decke'])), 'decke_quelle': E.get('decke_quelle'), 'start_kwh': out['start'], 'floor_kwh': round(out['floor_kwh'], 2), 'deckel_kwh': round(out['deckel_kwh'], 2),
         'floor_haus_kwh': round(out.get('floor_haus_kwh', out['floor_kwh']), 2), 'haus_floor': E.get('haus_floor_quelle'),   # V19
         'entlade_faktor': E.get('entlade_faktor'), 'entlade_quelle': E.get('entlade_quelle'),   # V20
         'platz_faktor': E.get('platz_faktor'), 'platz_quelle': E.get('platz_quelle'), 'raum_bilanz_kwh': E.get('raum_bilanz_kwh'),   # PLATZ_FAKTOR_V1
         'solar_plan_quelle': E.get('solar_plan_quelle'),   # SOLAR_PLAN_V1
         'buchung': {g: {k: v for k, v in b.items() if not k.startswith('_')} for g, b in (E.get('buchung') or {}).items()}, 'buchung_status': E.get('buchung_status'),
         'holz_ab': iso(out['holz_ab']) if out['holz_ab'] else None, 'holz_kwh_48h': round(out['holz_kwh'], 1), 'holz_grenze': out.get('holz_grenze'), 'traeg': out.get('traeg'),   # HOLZ_D_V1, TRAEG_V1
         'decke_um': iso(out['decke_um']) if out['decke_um'] else None, 'wp_start_um': iso(out['start_um']) if out['start_um'] else None,
         'grund': g, 'tage': tz, 'platz': pz, 'verletzungen': verletz[:5],
         'unit_of_measurement': 'kWh', 'friendly_name': 'Verteiler', 'icon': 'mdi:call-split', 'state_class': 'measurement'}
    for k in ('pv', 'haushalt', 'netz', 'wp_el', 'wp_th', 'akku_ein', 'akku_aus', 'ohm', 'export', 'holz'):
        a[k + '_h'], z = stunden(gz_, k)
    a['zeiten_h'] = z
    if out.get('ww') is not None:   # WW_WIRKT_V1 (V151): bis wann reicht das Warmwasser (None = ueber den Plan), ab welcher Temperatur, kommt das Holz-Signal von ihm
        a['warmwasser'] = {'min_c': out['ww']['min_c'], 'reicht_bis': iso(out['ww']['unter']) if out['ww']['unter'] else None, 'holz': out['ww']['holz']}
        if out['ww'].get('ersatz'): a['warmwasser']['geschaetzt'] = True   # WW_WIRKT_V1: Fuehler unlesbar -- keine Reichweite
        if out['ww'].get('gekappt'): a['warmwasser']['min_gekappt'] = True   # WW_WIRKT_V1: Angabe min_c ueber dem Erreichbaren -- gerechnet mit 2 K darunter
        if out['ww'].get('heizt'): a['warmwasser']['heizt'] = dict(out['ww']['heizt'])   # WW_QUELLE_V1
        if out['ww'].get('lau'): a['warmwasser']['hinweis'] = lau_text(out['ww']['lau'])   # WW_LAU_V1 (V156)
    if out.get('holz_ladung') is not None: a['holz_ladung'] = dict(out['holz_ladung'], fuellungen=2) if holz_zwei(E, out) else out['holz_ladung']   # HOLZ_ZWEI_V1: Leser zeitstrahl.py, anlagenbild.js; HOLZ_LADUNG_V1 (nur mit Schalter an)
    if E.get('stellschrauben'): a['stellschrauben'] = E['stellschrauben']   # STELLSCHRAUBEN_V1: eine Zeile < 120 B
    if NETZ_WP and out.get('wp_netz') is not None: a['wp_netz'] = out['wp_netz']   # NETZ_WP_V1: < 300 B (Leser: Waechter, Holz-Popup)
    if E.get('verbrauch_an'): a['verbrauch_an'] = E['verbrauch_an']   # VORHABEN_V1: nur Plan-Datei (ger_ha_reihen nimmt es raus), Leser zeitstrahl.py
    if out.get('urlaub') is not None: a['urlaub'] = out['urlaub']   # URLAUB_V1: < 300 B (Leser: urlaub.yaml, Waechter, Anzeige)
    if HK_AUS_ZEIGEN and out.get('hk_aus') is not None: a['hk_aus'] = out['hk_aus']   # HK_AUS_ZEIGEN_V1: nur Plan-Datei (ger_ha_reihen nimmt es raus), Leser zeitstrahl.py
    a['estrich'] = estrich_lage(E, out)[2]   # ESTRICH_SPEICHER_V1: < 100 Zeichen, immer (aus: 'aus: ESTRICH = False'; Leser: urlaub.yaml)
    if AUFHEIZ_V2 and AUFHEIZ and ESTRICH: a['aufheiz'] = aufheiz_lage(E, out)[2]   # AUFHEIZ_V2 (Zweitpruefer b0111b F4): der eigene Grund des Aufheizens, < 100 Zeichen (Leser: Waechter V53)
    if E.get('waerme_weg'):   # WAERME_WEG_V1: aus einem Puffer, den niemand misst, wird nichts ins Haus geschoben
        a['waerme_weg'] = E['waerme_weg']; a['waerme_weg_grund'] = E['waerme_weg_grund']; a['estrich'] = 'aus: Werte der Heizung fehlen'
        if 'aufheiz' in a: a['aufheiz'] = a['estrich']
    if isinstance(E.get('kurve'), dict): a['kurve'] = E['kurve'].get('zeile')   # HOLZ_D_V2: was die Grenze nimmt, < 120 B, 'RUECKFALL ...' (Leser: Waechter V53)
    _pbi = bild_attr(E)   # PUFFER_BILD_V1
    if _pbi is not None: a['puffer_bild'] = _pbi
    _sch = teil('texte', lambda: schicht_attr(E, out))   # SCHICHT_START_V1 (V131): nur wenn die Regel greift oder ungeprueft ist (Leser: --probe und wer das Attribut ansieht; kein Leser in HA)
    if _sch is not None: a['schicht'] = _sch
    a['puffer_h'] = [round(gz_['R']['puffer'][i], 1) for i in range(0, N, 4)]
    a['soc_h'] = [round(out['R']['soc'][i], 2) for i in range(0, N, 4)]
    a.update(z3_felder(E, out))   # V6
    a['opt'] = out.get('opt') or {'status': 'aus (Regel)'}   # V8
    a['unten_c'] = round(E['isg_unten_c'], 1); a['schranke_c'] = out['schranke']
    a['stopp_unten_c'] = round(out['stopp_u'], 1) if out.get('stopp_u') is not None else None; a['satt_quelle'] = E.get('satt_quelle')   # V23
    a['unten_h'] = [round(gz_['R']['unten'][i], 1) for i in range(0, N, 4)]
    _h = E.get('haushalt') or {}   # V26: die Reserve im Plan (je Geraet steht faellig in geraete, die Sauna in geraete_lage)
    a['haushalt'] = {'status': E.get('haushalt_status'), 'reserve': _h.get('reserve') or [], 'reserve_kwh': _h.get('reserve_kwh', 0.0)}
    a['wp_reserve'] = out.get('wp_reserve')   # V30
    a['wp_peak'] = out.get('peak')   # WP_PEAK_V1
    a['akku_reicht'] = teil('texte', lambda: akku_reicht(E, out))   # AKKU_REICHT_V1
    a['last_live'] = out.get('last_live')   # LAST_LIVE_V1
    a['netzladen'] = out.get('netzladen')   # NETZLADEN_V1
    if out.get('gemeinsam') is not None: a['gemeinsam'] = out['gemeinsam']   # GEMEINSAM_V1: Status, Grund und je Akku das Warum (Saetze: basis/gemeinsam_text.py); mit Schalter aus fehlt das Feld
    if E.get('anschluss_kw') is not None: a['anschluss'] = {'max_kw': E['anschluss_kw'], 'status': E.get('anschluss_status')}   # ANSCHLUSS_V1: nur mit Eintrag
    if E.get('akku_blind'): a['akku_blind'] = E['akku_blind']   # AKKU_BLIND_V1: die Seite zeigt den Satz ueber dem Diagramm (zeitstrahl.py plan_anzeige)
    a['auto_frei'] = E.get('auto_frei_info')   # V32: fuer byd_manager (auto_deckel) und die Kachel -- Schluessel wie der Regler
    a['pv_faktor'] = E.get('pv_faktor') or {'wert': 1.0, 'quelle': 'nicht gelesen (Plan-PV roh)'}   # PV_FAKTOR_V1: der Faktor der Plan-PV und seine Quelle
    a['wp_pth_max'] = {'kw': pth_decke_kw(E), 'quelle': E.get('wp_pth_quelle') or 'nicht gelesen -> %.1f kW' % PTH_RUECKFALL_KW}   # PTH_DECKE_V1
    a['drossel_plan'] = out.get('drossel_plan')   # DROSSEL_IM_PLAN_V1: Ladeziel im Plan erreicht um (mit Drossel) und ohne Drossel
    a.update(teil('texte', lambda: plan_spiegel(E, out), dict))   # V60 PLAN_SPIEGEL_V1 (fest seit V143)
    if E.get('wp_angehalten') is not None:   # WP_ANHALTEN_V1 (V134): nur angehalten (ohne Datei die Attribute wie V133)
        a['wp_angehalten'] = {k_: E['wp_angehalten'].get(k_) for k_ in ('seit', 'von', 'rolle', 'kaputt', 'text')}
        if E['wp_angehalten'].get('geraet') is True: a['wp_angehalten']['geraet'] = True   # WP_GERAET_AUS_V1 (V166)
    if E.get('wp_kuehlt'): a['wp_kuehlt'] = True   # WP_KUEHLT_V1
    if out.get('_ruhe') and out['_ruhe'][0]: a['wp_ruhe'] = {'bis': ruhe_ende(out['_ruhe'], out['q'])}   # RUHE_V1 (V167): der Waechter haelt sie dann nicht fuer vergessen
    return teil('texte', lambda: klartext_attrs(dict(a)), a)   # V12

def drucke(E, out, verletz, status):
    R = out['R']; q = out['q']
    print('%s . %s . Plan %s . Waermeplan %s . Tibber %s . Rechenzeit %.3f s' % (VERSION, iso(out['jetzt']), iso(E['plan_stand']), iso(E['wf_stand']), E['tib_status'] + (' . ' + E['tib_hinweis'] if E.get('tib_hinweis') else ''), out['rechenzeit_s']))
    print('LAGE  Puffer %.1f kWh (ISG unten %.1f C) . Start %.0f . Decke %.0f . SoC %.1f %% (%.1f kWh) . Floor %.1f kWh . Deckel %.1f kWh . WW %.0f C . WP %s' % (
        E['puffer_kwh'], E['isg_unten_c'], out['start'], out['decke'], E['soc_pct'], kap_plan(E) * E['soc_pct'] / 100, out['floor_kwh'], out['deckel_kwh'], E['ww_c'], 'an' if E['sg4'] and E['verdichter'] else 'aus'))
    print('STATUS %s' % status)
    print('ENTLADE %s' % E.get('entlade_quelle'))   # V20
    print('SATT    %s . Stopp unten %.1f C . Startschranke %.1f C' % (E.get('satt_quelle'), out['stopp_u'], out['schranke']))   # V23
    _hg = out.get('holz_grenze') or {}   # HOLZ_D_V1
    print('HOLZ    %s . jetzt %s kWh (%s..%s) bei %s C . Holz ab %s' % (_hg.get('quelle'), _hg.get('jetzt_kwh'), _hg.get('min_kwh'), _hg.get('max_kwh'), _hg.get('t_jetzt_c'),
                                                                    iso(out['holz_ab']) if out['holz_ab'] else 'nicht im Horizont'))
    _sch = schicht_attr(E, out)   # SCHICHT_START_V1 (V131)
    _sl = schicht_lage(E, out['q'][0]) if not _sch else None
    print('SCHICHT %s' % (_sch['status'] if _sch else 'greift nicht: %s' % (_sl[1] if _sl[0] is None else 'Start schon unter schicht_kwh %.1f (%s)' % _sl)))
    print('AUTO    %s . %s . im Plan %.2f kWh (PV %.2f, Akku %.2f, Netz %.2f)' % ((E.get('auto_ladung') or {}).get('status'), json.dumps(out.get('auto_info'), ensure_ascii=True),
          sum(out['R']['auto']), sum(out['R']['auto_pv']), sum(out['R']['auto_akku']), sum(out['R']['auto_netz'])))   # V29
    print('OPT    %s' % json.dumps(out.get('opt'), ensure_ascii=True))
    print('V39    PV-Faktor %s . Drossel im Plan %s . P_th-Decke %s kW' % (json.dumps(E.get('pv_faktor'), ensure_ascii=True),   # V39
          json.dumps(out.get('drossel_plan'), ensure_ascii=True), pth_decke_kw(E)))
    for v in verletz[:5]: print('   VERLETZUNG', v)
    g = gruende(E, out)
    print('GRUND  ' + ' | '.join('%s: %s' % (k, v) for k, v in g.items()))
    print('TAGE   ' + ' | '.join('%s: PV %.1f Haus %.1f WP %.1f/%.1f_th Akku+ %.1f Ohm %.1f Export %.1f Netz %.1f (%.2f EUR) Holz %.1f' % (
        d, z['pv'], z['haushalt'], z['wp_el'], z['wp_th'], z['akku_ein'], z['ohm'], z['export'], z['netz'], z['netz_eur'], z['holz']) for d, z in tageszahlen(out).items()))
    print('PLATZ  ' + ' | '.join('%s: Platz ohne PV %s kWh . PV ohne Platz %s kWh' % (d, e['platz_ohne_pv'], e['pv_ohne_platz']) for d, e in platz_zahlen(out).items()))
    print('VIERTEL (jede volle Stunde)   Zeit   PV   Haus  WP_el  Akku+  Akku-  Ohm  Exp  Netz | Puffer  SoC Unten  WP  Grund')
    for i in range(0, N, 4):
        print('   %s %5.2f %5.2f %5.2f %5.2f %5.2f %4.2f %5.2f %5.2f | %6.1f %5.1f %5.1f  %s  %s' % (
            q[i].strftime('%d. %H:%M'), R['pv'][i] * 4, R['haushalt'][i] * 4, R['wp_el'][i] * 4, R['akku_ein'][i] * 4, R['akku_aus'][i] * 4, R['ohm'][i] * 4, R['export'][i] * 4, R['netz'][i] * 4,
            R['puffer'][i], R['soc'][i], R['unten'][i], 'AN' if R['wp_an'][i] else '--', R['grund_wp'][i][:60]))

def prognose_zeilen(out):
    """PROGNOSE_INFLUX_V1: Plan -> Line-Protocol-Zeilen (Measurement plan, Tag vorlauf, Zeit = Viertel in s). Rein."""
    R = out['R']; z = []
    for i, t in enumerate(out['q']):
        f = ['preis_ct=%s' % repr(round(float(out['preis'][i]), 3))]
        for k in PROGNOSE_REIHEN:
            v = R.get(k)
            if v is not None and i < len(v):
                f.append('%s=%s' % (k, repr(round(float(v[i]), 4))))
        z.append('plan,vorlauf=%d %s %d' % (i, ','.join(f), int(t.timestamp())))
    return z

_PROGNOSE_APP_AUS = 'AUS: in der App kein Influx -- lernen liest die Plan-Dateien (PROGNOSE_PLAENE_V1)'   # PROGNOSE_APP_V1 (V138); mit Unterstrich: kein Schalter im Mitschnitt


def prognose_schreiben(out, jetzt, pfad=None, cmd=None):
    """PROGNOSE_INFLUX_V1: schreibt den Plan nach Influx. Wirft nie. Fehlerkanal: ~/verteiler/prognose_status.txt (Stand jedes
    Laufs) und eine Zeile auf stderr (cron.log), nur beim Wechsel von OK nach FEHLER. -> Status."""
    import subprocess
    pfad = pfad or os.path.join(OUTDIR, 'prognose_status.txt')
    try:
        alt = open(pfad).read()
    except Exception:
        alt = ''
    try:
        if os.environ.get('ES_IN_APP') == '1':   # PROGNOSE_APP_V1 (V138): in der App kein influx -- kein Aufruf, Status AUS, keine stderr-Zeile
            st = _PROGNOSE_APP_AUS
        else:   # PROGNOSE_APP_V1: ohne ES_IN_APP wie V137
            z = prognose_zeilen(out)
            p = subprocess.run(cmd or ['influx', 'write', '--bucket', PROGNOSE_BUCKET, '--precision', 's'], input='\n'.join(z) + '\n',
                               capture_output=True, text=True, timeout=PROGNOSE_TIMEOUT_S)
            st = 'OK %d Viertel' % len(z) if p.returncode == 0 else 'FEHLER rc=%d: %s' % (p.returncode, (p.stderr or p.stdout).strip()[:160])
    except Exception as e:
        st = ('FEHLER: %s' % e)[:180]
    try:
        with open(pfad + '.tmp', 'w') as fh:
            fh.write('%s %s\n' % (iso(jetzt), st))
        os.replace(pfad + '.tmp', pfad)
    except Exception:
        pass
    if st.startswith('FEHLER') and ' FEHLER' not in alt:
        print('PROGNOSE %s' % st, file=sys.stderr)
    return st

def strom_je_art(E, out):
    """STROM_WAERME_V1: {'ww_strom', 'heiz_strom', 'wp_strom'}: was die Warmwassergeraete und die elektrischen Heizungen im Plan ziehen (kWh je Viertel). Steckt in haushalt; nur was dort dazugerechnet
    ist -- solange ihr Strom noch im gelernten Lastprofil steht, weiss niemand, welcher Teil davon er ist. Ohne solche Geraete keine Reihe. Nur fuer die Anzeige, wirft nie.
    WP_STROM_V1: wp_strom ist der Grundbedarf einer Waermepumpe ohne Puffer (direkt_lesen legt ihn auf plan_last_w); im Diagramm stand sie sonst den ganzen Tag bei 0 kW."""
    r = {}
    try:   # WP_STROM_V1: genau die Watt, die direkt_lesen je Stunde dazugelegt hat, ueber dieselbe Uhr wie die Last
        gl = (E.get('direkt') or {}).get('grundlast_w')
        if gl:
            r['wp_strom'] = stunde_zu_viertel(E['plan_zeiten'], [w / 1000.0 for w in gl], out['q'], 'grundlast_w', teilen=4.0)[0]
    except Exception:
        pass
    for k, art in (('ww_strom', 'wasser'), ('heiz_strom', 'stromheizung')):
        try:
            L = [x for x in ((a or {}).get('last') for a in (E.get(art) or {}).values()) if x]
            if L:
                r[k] = [sum(float(x[i]) for x in L if i < len(x)) for i in range(len(out['q']))]
        except Exception:
            pass
    return r


def schreibe_dateien(E, out, a):
    os.makedirs(OUTDIR, exist_ok=True)
    pf = os.path.join(OUTDIR, 'plan_%s.json' % out['jetzt'].strftime('%Y%m%d_%H%M'))
    with open(pf, 'w') as fh:
        json.dump({'version': VERSION, 'stand': iso(out['jetzt']), 'zeiten': [iso(t) for t in out['q']], 'preis_ct': out['preis'], 'preis_quelle': out['preis_q'],
                   'reihen': {k: [round(x, 4) for x in v] for k, v in dict(gezeigt(out)['R'], **strom_je_art(E, out)).items() if k != 'grund_wp'}, 'grund_wp': out['R']['grund_wp'], 'halten': out.get('halten'), 'attr': a}, fh)
    lf = os.path.join(OUTDIR, 'log.csv'); neu = not os.path.exists(lf)
    with open(lf, 'a', newline='') as fh:
        w = csv.writer(fh)
        if neu: w.writerow(['ts', 'status', 'rechenzeit_s', 'export_48h', 'netz_48h', 'wp_el_48h', 'holz_48h', 'puffer', 'soc_pct', 'decke', 'holz_ab'])
        R = out['R']
        w.writerow([iso(out['jetzt']), a['status'][:40], out['rechenzeit_s'], round(sum(R['export']), 2), round(sum(R['netz']), 2), round(sum(R['wp_el']), 2), round(out['holz_kwh'], 1), E['puffer_kwh'], E['soc_pct'] if not akku_nicht_stellen(E) else '', out['decke'], a['holz_ab'] or ''])
    # alte Plaene: nur die letzten 200 behalten
    alte = sorted(x for x in os.listdir(OUTDIR) if x.startswith('plan_') and x.endswith('.json'))
    for x in alte[:-200]: os.remove(os.path.join(OUTDIR, x))
    return pf

# ---------------- Abweichungszaehler (V2): Plan des vorigen Viertels gegen das Gemessene ----------------
ABW_KOPF = ['ts', 'vorplan', 'wp_plan', 'wp_ist', 'sg4', 'verdichter', 'soc_plan_kwh', 'soc_ist_kwh', 'dsoc_kwh']
ABW_TAGE = 14            # so viele Tage bleiben in abweichung.csv
ABW_VORPLAN_MIN = 30     # Vorplan hoechstens zwei Viertel zurueck (ein verpasster Cron-Lauf 6-59/15 wird ueberbrueckt)
ABW_SOC_SCHWELLE = 1.0   # kWh: darueber zaehlt ein Viertel als SoC-Abweichung (~5 % von 19,7 kWh)

def vorplan(outdir, jetzt):
    """Der juengste Plan aus einem FRUEHEREN Viertel (hoechstens ABW_VORPLAN_MIN alt), der das laufende Viertel enthaelt.
    -> dict oder None. Ein unlesbarer Kandidat ist ein Fehler (kein stilles Ueberspringen)."""
    q0 = floor_q(jetzt)
    kand = sorted((x for x in os.listdir(outdir) if x.startswith('plan_') and x.endswith('.json')), reverse=True)
    for x in kand[:8]:
        try:
            with open(os.path.join(outdir, x)) as fh:
                d = json.load(fh)
            st = parse_iso(d['stand'])
        except Exception as e:
            raise RuntimeError('Vorplan %s unlesbar: %s' % (x, str(e)[:80]))
        if floor_q(st) >= q0:
            continue                          # derselbe Viertel (Dry-Run, Doppellauf) zaehlt nicht
        if (q0 - floor_q(st)).total_seconds() > ABW_VORPLAN_MIN * 60:
            return None
        z = [parse_iso(v) for v in d['zeiten']]
        if q0 not in z or z.index(q0) < 1:
            return None
        k = z.index(q0); r = d['reihen']
        return {'datei': x, 'stand': st, 'k': k, 'wp_an': int(r['wp_an'][k]), 'soc_kwh': float(r['soc'][k - 1]),
                'akku_blind': (d.get('attr') or {}).get('akku_blind') or (d.get('attr') or {}).get('waerme_weg')}   # AKKU_BLIND_V1; WAERME_WEG_V1: ein Plan ohne die Heizung sagt nichts ueber sie
    return None

def abw_zeile(E, vp, jetzt):
    if E.get('akku_blind') or E.get('waerme_weg'): vp = None   # AKKU_BLIND_V1: ein Ladestand, den ein Lauf nicht kannte, ist keine Abweichung
    wp_ist = 1 if (E['sg4'] and E['verdichter']) else 0
    soc_ist = kap_plan(E) * E['soc_pct'] / 100.0   # V20: in Plan-Einheiten wie der Plan
    if vp is None:
        return [iso(jetzt), '', '', wp_ist, int(E['sg4']), int(E['verdichter']), '', round(soc_ist, 2) if not E.get('akku_blind') else '', '']
    return [iso(jetzt), iso(vp['stand']), vp['wp_an'], wp_ist, int(E['sg4']), int(E['verdichter']),
            round(vp['soc_kwh'], 2), round(soc_ist, 2), round(soc_ist - vp['soc_kwh'], 2)]

def abw_tage(zeilen, n_tage=3):
    """Tageszaehler aus den Zeilen (Listen in ABW_KOPF-Reihenfolge) -> {datum: {...}} fuer die juengsten n_tage."""
    tage = {}
    for r in zeilen:
        d = str(r[0])[:10]
        z = tage.setdefault(d, {'viertel': 0, 'ohne_vorplan': 0, 'wp_gleich': 0, 'wp_plan_an_ist_aus': 0, 'wp_plan_aus_ist_an': 0,
                                'soc_ueber_schwelle': 0, 'soc_abw_max_kwh': 0.0, '_s': 0.0, '_n': 0})
        z['viertel'] += 1
        if str(r[1]) == '':
            z['ohne_vorplan'] += 1; continue
        wp_p, wp_i = int(r[2]), int(r[3])
        if wp_p == wp_i: z['wp_gleich'] += 1
        elif wp_p == 1: z['wp_plan_an_ist_aus'] += 1
        else: z['wp_plan_aus_ist_an'] += 1
        ds = abs(float(r[8])); z['_s'] += ds; z['_n'] += 1
        z['soc_abw_max_kwh'] = round(max(z['soc_abw_max_kwh'], ds), 2)
        if ds > ABW_SOC_SCHWELLE: z['soc_ueber_schwelle'] += 1
    for d, z in tage.items():
        z['soc_abw_mittel_kwh'] = round(z['_s'] / z['_n'], 2) if z['_n'] else None
        z.pop('_s'); z.pop('_n')
    return {d: tage[d] for d in sorted(tage)[-n_tage:]}

def abweichung(E, jetzt, outdir, schreiben):
    """-> (Attribute, Kurztext). Wirft NIE: ein Fehler geht nach abw_status, der Plan bleibt unberuehrt."""
    a = {'abw_status': 'OK', 'abweichung': None, 'abw_wp_heute': None, 'abw_soc_max_heute': None}
    try:
        vp = vorplan(outdir, jetzt)
        _ab = E.get('akku_blind') or E.get('waerme_weg') or (vp or {}).get('akku_blind')
        if _ab: vp = None   # AKKU_BLIND_V1
        zeile = abw_zeile(E, vp, jetzt)
        pf = os.path.join(outdir, 'abweichung.csv')
        zeilen = []
        if os.path.exists(pf):
            with open(pf, newline='') as fh:
                for r in csv.reader(fh):
                    if r and r[0][:2] == '20':
                        if len(r) == len(ABW_KOPF): zeilen.append(r)   # eine angerissene Zeile (Stromausfall mitten im Schreiben) zaehlt nicht; frueher stand der Zaehler deshalb fuer immer auf FEHLER
        zeilen.append(zeile)
        if schreiben:
            grenze = (jetzt - dt.timedelta(days=ABW_TAGE)).date().isoformat()
            if zeilen and str(zeilen[0][0])[:10] < grenze:
                zeilen = [r for r in zeilen if str(r[0])[:10] >= grenze]
                with open(pf, 'w', newline='') as fh:
                    w = csv.writer(fh); w.writerow(ABW_KOPF); w.writerows(zeilen)
            else:
                neu = not os.path.exists(pf) or os.path.getsize(pf) == 0; offen = False
                if not neu:
                    with open(pf, 'rb') as fh: fh.seek(-1, os.SEEK_END); offen = fh.read(1) != b'\n'
                with open(pf, 'a', newline='') as fh:
                    if offen: fh.write('\r\n')   # hinter einer angerissenen Zeile beginnt eine neue
                    w = csv.writer(fh)
                    if neu: w.writerow(ABW_KOPF)
                    w.writerow(zeile)
        tage = abw_tage(zeilen)
        heute = tage.get(jetzt.date().isoformat(), {})
        if vp is None:
            j = {'vorplan': None, 'wp_ist': 'an' if zeile[3] else 'aus', 'soc_ist_kwh': zeile[7] if zeile[7] != '' else None}
            txt = 'nicht verglichen: %s' % ('der Ladestand des Akkus fehlt oder fehlte im Vorplan' if 'Heizung' not in str(_ab) else 'die Werte der Heizung fehlen oder fehlten im Vorplan') if _ab else 'kein Vorplan (erster Lauf, Luecke > %d min oder Dry-Run im selben Viertel)' % ABW_VORPLAN_MIN
        else:
            j = {'vorplan': iso(vp['stand']), 'wp_plan': 'an' if vp['wp_an'] else 'aus', 'wp_ist': 'an' if zeile[3] else 'aus',
                 'soc_plan_kwh': zeile[6], 'soc_ist_kwh': zeile[7], 'dsoc_kwh': zeile[8]}
            txt = 'WP Plan %s / ist %s . SoC Plan %.1f / ist %.1f kWh (Vorplan %s)' % (
                j['wp_plan'], j['wp_ist'], zeile[6], zeile[7], vp['stand'].strftime('%H:%M'))
        a['abweichung'] = {'jetzt': j, 'tage': tage}
        a['abw_wp_heute'] = (heute.get('wp_plan_an_ist_aus', 0) + heute.get('wp_plan_aus_ist_an', 0)) if heute else 0
        a['abw_soc_max_heute'] = heute.get('soc_abw_max_kwh', 0.0) if heute else 0.0
        return a, txt
    except Exception as e:
        a['abw_status'] = ('FEHLER: %s' % e)[:200]
        return a, a['abw_status']

