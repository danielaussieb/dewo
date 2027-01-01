# ---------------- GEMEINSAM_WAERME_V1 (24.12.2026, BAU_2026-12-104 Stufe 2) -- die Waerme des Hauses fuer den gemeinsamen Rechenkern ----------------
# gem_waerme() uebersetzt den heutigen Plan in Bausteine fuer basis/gemeinsam.py: Puffer und Boiler, die Waermepumpe, das Holz, den Heizstab. gem_waerme_zurueck() macht aus der Loesung
# wieder einen vollstaendigen Plan: der Kern von heute (_plane_kern) rechnet ihn mit den gewaehlten Laeufen und Feuern nach. Er bleibt damit die eine Stelle, die die Regeln haelt (Haushalt vor
# Waermepumpe, kein Netz wo es verboten ist, Mindestlauf, Pause, Ladeziel); was er ablehnt oder was kaelter waere als heute, kommt nicht durch.
#
# Ein Boiler, der aus dem Puffer lebt, und ein Kombispeicher sind hier EIN Speicher mit dem Puffer: sein Verbrauch ist Bedarf des Puffers, und der muss oben so warm sein, wie das Duschwasser es
# braucht. Laedt die Waermepumpe Boiler und Puffer, steht der Boiler daneben (daneben). Laedt sie nur den Boiler (Sommer), ist der Boiler ihr Speicher und der Puffer kommt nicht vor.

GEMEINSAM_WAERME = True      # Rueckweg: beide False. Nur zusammen mit WW_SCHWELLE (vt_02): glaubt der Plan, jeder Lauf bringe den Boiler auf Soll, bleibt das Duschwasser laenger unter 40 Grad (24.12.2026 gemessen)
GEM_WAERME_FEHLT_CT = 1000.0  # je kWh, die der Puffer dem Haus schuldig bleibt: teurer als jeder Strom, damit nie gespart wird, wo es kalt wird. 60 rechnet fast gleich (28 Zufallshaeuser: -3,90 statt -4,14 EUR)
GEM_KALT_CT_KH = 20.0        # je K und Stunde, die Puffer oder Boiler zu kalt sind, wo niemand auf die Sonne warten darf. Gesetzt, nicht gemessen
GEM_WARTEN_CT_KH = 0.5       # dasselbe, solange das Haus ueberbruecken darf (Raum warm genug, hoechstens holz_bruecke_max_h): fast umsonst, aber nicht grundlos. Gesetzt, nicht gemessen

GEM_NIE_OEFTER = True        # GEM_STARTS_V1: die Waermepumpe startet im neuen Plan nie oefter als im Plan von heute (_gem_oefter). Rueckweg: False
GEM_KNAPP_ANTEIL = 0.75      # GEM_KNAPP_V1: laeuft sie im Plan von heute so viel der erlaubten Zeit der naechsten 24 h, bleibt er (_gem_knapp). Gesetzt: weniger als sechs Stunden Luft am Tag. Rueckweg: 2.0
GEM_HOLZ_EUR = 0.5           # so viel muss es bringen, ein Feuer auf eine andere Zeit zu legen als der Plan von heute. Gesetzt (ein Viertel vom Gang zum Ofen, holz_gang_eur), nicht gemessen
# Begrenzt wird nach Arbeit, nicht nach Sekunden: derselbe Eingang ergibt denselben Plan, auch wenn der Rechner nebenbei zu tun hat
GEM_ARBEIT = 10              # Haltepunkte des Loesers je Stueck (rund eine Viertelsekunde)
GEM_STUFEN = ((2, 200), (1, 100), (0, 50))   # je Stufe: so viele Stuecke des Plans sucht der Rechenkern ab, so viele kleine Zuege rechnet der Kern von heute danach hoechstens (_gem_nachbessern).
                             # 32 Zufallshaeuser: 0, 2 und 4 Stuecke brachten gleich viel (3,67, 3,30 und 3,29 EUR), 100 Zuege 2,40, 200 Zuege 3,29, 400 Zuege 5,15 EUR. Stufe 0 ist der Normalfall; wer nicht
                             # rechtzeitig fertig wird, rechnet ab dem naechsten Plan eine Stufe kleiner (_gem_stufe_neu), sonst haette ein langsamer Rechner nie etwas davon
GEM_UHR_S = 14.0             # Notbremse: braucht ein Rechner laenger, gilt der Plan von heute, und der Status sagt es
GEM_NOT_CT = 500.0           # je kWh, um die ein Lauf ohne Netz im Rechenkern nicht aufgeht: so teuer, dass keiner geplant wird; der Kern von heute laesst ihn ohnehin nicht laufen. Gesetzt
GEM_KURZ_CT = 50.0           # je Viertel, um das ein Lauf vor dem Mindestlauf endet: der Kern erlaubt es nur, wo der Puffer voll ist. Gesetzt, nicht gemessen


class _GemUhr(Exception):
    """Die Notbremse GEM_UHR_S: dieser Rechner schafft es nicht rechtzeitig."""


def _gem_uhr(r):
    """wirft _GemUhr, sobald die Zeit aus r['uhr'] (time.monotonic()) um ist"""
    if time.monotonic() > r.get('uhr', float('inf')): raise _GemUhr('Zeit: nicht rechtzeitig fertig')


class _GemRuf(Exception):
    """Traegt die Eingaben des ersten Kernlaufs aus plane() heraus."""


def _gem_holz(E, out):
    """-> die Feuer, mit denen der Plan out rechnet. HOLZ_KAM_NICHT_V1: sagt er sie nur an, weil niemand eingeheizt hat, zaehlt er keins, und hier zaehlt auch keins."""
    return [] if E.get('holz_ohne') else list(out.get('_holz_q') or ())


def gem_ruf(E, jetzt, out):
    """-> die Eingaben, mit denen plane() den Kern fuer dieses Haus ruft (Frist, Urlaub, Netz-Weg, angesagtes Holz): dieselbe Vorbereitung wie heute, nicht nachgebaut. Der erste Kernlauf wird
    abgefangen, bevor er rechnet."""
    kern = globals()['_plane_kern']

    def fang(E_, jetzt=None, wunsch=None, wp_fix=None, ladungen=None, pflicht=None, netz_an=False, netz_ab=-1, netz_ib=None, urlaub=None, ww_ab=-1, ww_klein=(), netz_abw=None, netz_ibw=None, nur_ww=()):
        raise _GemRuf(dict(ladungen=list(ladungen or ()), netz_an=bool(netz_an), netz_ib=netz_ib, urlaub=urlaub, nur_ww=set(nur_ww or ())))
    globals()['_plane_kern'] = fang
    try:
        plane(E, jetzt, wunsch=list(out['R']['wp_an']))
    except _GemRuf as e:
        r = e.args[0]
    finally:
        globals()['_plane_kern'] = kern
    q = out['q']; bis = out.get('netz_bis')
    if r['netz_an'] and r['netz_ib'] is None: r['netz_ib'] = N if bis is None else next((k for k in range(N) if q[k] + dt.timedelta(minutes=15) > bis), N)
    r['netz_plan'] = r['netz_an'] and (ziel_netz_fuer_wp() == 'nach_preis' or wp_heizt_selbst(E))   # GEM_NETZ_NIE_V1: nur wer nach Preis heizt, bekommt hier neue Laeufe aus dem Netz. Mit nie gelten die Netz-Bloecke, die plane() fuer 'Holz aus bis' oder den Urlaub setzt, und keiner mehr; mit grundbedarf regelt sie das Netz selbst (NETZ_BLOCK_ZIEL_V1)
    r['sperre'] = tuple(out.get('_netz_sperre') or (0, 0))
    u_ = r['urlaub'] or {}; r['leer'] = set(range(u_.get('aq', 0), min(N, u_.get('vq', 0)))) - set(out.get('pflicht') or ()) if u_.get('senkt') is not False else set()   # abgesenkt im leeren Haus: Netz nur, wo es der Plan von heute als Notlauf nimmt
    # der Regelplan: was auch der Optimierer nicht darf (laufende Waermepumpe in der Sonne abschalten, vor der Mittagsspitze anfangen), und womit plane() die Urlaubszeile bildet
    ui = globals()['urlaub_info']; r['urlaub_mit'] = None

    def merke(out_, *a):
        r['urlaub_mit'] = a; return ui(out_, *a)
    globals()['urlaub_info'] = merke
    try: b = plane(E, jetzt)
    finally: globals()['urlaub_info'] = ui
    r['halten'] = lauf_halten_n(E, b); r['peak'] = [k for k in (peak_sperre(b) if (PEAK_AN and PEAK_OPT) else []) if not out['R']['wp_an'][k]]
    if not all(out['R']['wp_an'][k] for k in range(r['halten'])): r['halten'] = 0
    al = (((E.get('vorplan') or {}).get('holz') or {}).get('ladungen') or [None])[0]; r['ansage'] = next((k for k in range(N) if al is not None and q[k].strftime('%d.%m. %H:%M') == al), None)
    r['ruhe'] = wp_ruhe(E, paar(E, 'plan')['ruhe'], q)   # RUHE_V1: None ohne Ruhezeit
    r['fest'] = sorted(set(r['ladungen']) | ({r['ansage']} & set(_gem_holz(E, out))))   # angesagtes Holz verschiebt niemand
    return r


def _gem_feuer_ab(E, jetzt, q, weg):
    """-> darf(k): darf in Viertel k jemand ein Feuer anzuenden? Nicht ausserhalb der Stunden zum Nachlegen, nicht vor 'Holz aus bis', nicht, solange niemand da ist (weg = Urlaub des Kerns)."""
    fa, fb = stell(E, 'holz_nachlegen_ab_h'), stell(E, 'holz_nachlegen_bis_h'); aktiv, bis, _g = holz_aus_lage(E, jetzt) if NETZ_WP else (False, None, ''); weg = weg or {}; fq = weg.get('fq', weg.get('aq', N)) if weg else N; iq = weg.get('iq', 0)
    return lambda k: 0 <= k < N and fa <= q[k].astimezone(TZ).hour < fb and not (aktiv and q[k] + dt.timedelta(minutes=15) <= bis) and not (weg and fq <= k < iq)


def _gem_erlaubt(r, w):
    """Regeln des Optimierers, die der Kern nicht kennt (LAUF_HALTEN_V1, PEAK_OPT_V1)"""
    return all(w[k] for k in range(r['halten'])) and not any(w[k] for k in r['peak']) and not (r.get('ruhe') and any(x and y for x, y in zip(r['ruhe'], w)))


def gem_kern(E, jetzt, r, an, ladungen, pflicht):
    """Ein Kernlauf mit den Eingaben von heute (r aus gem_ruf) und diesen Laeufen und Feuern; keine Strecke gilt vorab als versorgt, also meldet er jede Luecke."""
    return _plane_kern(E, jetzt, list(an), None, sorted(ladungen), sorted(pflicht) if r['netz_an'] else None, r['netz_an'], -1, r['netz_ib'], r['urlaub'], N, tuple(k for k in pflicht if k and k - 1 not in pflicht),
                       None, None, r['nur_ww'])


def _gem_heute(E, jetzt, r, out):
    """Der Plan von heute als Massstab: noch einmal durch den Kern, damit jede Luecke gemeldet ist. Der Regelplan kennt Laeufe, die der Kern mit einem Wunsch ablehnt (Start in der Nacht aus dem Akku);
    kommen andere Laeufe heraus, gilt der Plan selbst."""
    h = gem_kern(E, jetzt, r, out['R']['wp_an'], _gem_holz(E, out), out.get('pflicht') or [])
    return h if h['R']['wp_an'] == out['R']['wp_an'] and max(abs(x - y) for x, y in zip(h['R']['puffer'], out['R']['puffer'])) < 1e-6 else out


def _gem_ruhe(E, q, dt_h, r):
    """RUHE_V1 -> je Schritt (Anteil in der Ruhezeit, passt ein Start mit seinem Mindestlauf noch davor); auch hinter dem Plan."""
    if not r['ruhe']: return [(0.0, True)] * len(dt_h)
    n = [int(round(h / DT_H)) for h in dt_h]; mn = paar(E, 'plan')['min_lauf_viertel']; ru = wp_ruhe(E, paar(E, 'plan')['ruhe'], [q[0] + dt.timedelta(minutes=15 * k) for k in range(sum(n) + mn)]); o = []; k = 0
    for x in n: o.append((sum(ru[k:k + x]) / max(1, x), not any(ru[k:k + mn]))); k += x
    return o


def _gem_je_schritt(dt_h):
    """-> je Schritt die Viertel des Plans (Bereich a, b); Schritte hinter dem Plan haben a == b == N."""
    o = []; t = 0.0
    for h in dt_h:
        a = min(N, int(round(t / DT_H))); t += h; o.append((a, min(N, int(round(t / DT_H)))))
    return o


def _gem_tage(E, out, dt_h, last_q):
    """-> je Schritt hinter dem Plan der Waermebedarf und der Zulauf aus Sonne (kWh), sonst 0: Bedarf des Tages aus seiner Temperatur (wf_weit_tage), Tagesgang, Stehverlust und Duschwasser wie
    in den letzten 24 h des Plans (last_q: was der Speicher je Viertel ohne Sonne verliert), Solarthermie im Verhaeltnis zur PV-Prognose des Tages."""
    R = out['R']; q = out['q']; bed = [0.0] * len(dt_h); sol = [0.0] * len(dt_h); t = 0.0; ab = N - 96
    wt = E.get('wf_weit_tage') or {}; tg = E.get('plan_tage') or {}; pv = sum(R['pv']); k_sol = sum(R['solar']) / pv if pv > 1.0 else 0.0
    haus24 = sum(E['wf_bedarf'][max(0, len(E['wf_bedarf']) - 24):]); ende = q[-1] + dt.timedelta(minutes=15)
    for i, h in enumerate(dt_h):
        k = 0.0
        while k < h - 1e-9:   # in Vierteln, damit ein langer Schritt Tag und Nacht richtig mischt
            z = t + k - N * DT_H; k += DT_H
            if z < -1e-9: continue
            t_ = (ende + dt.timedelta(hours=z)).astimezone(TZ); ds = t_.date().isoformat(); j = ab + int(round(z / DT_H)) % 96; f = 1.0
            try:
                if haus24 > 0.5 and ds in wt: f = max(0.0, float(wt[ds]['bedarf_kwh'])) / haus24
            except (TypeError, ValueError, KeyError): f = 1.0
            haus = E['wf_bedarf'][min(len(E['wf_bedarf']) - 1, j // 4)] * DT_H; bed[i] += max(0.0, last_q[j] + haus * (f - 1.0))
            l_ = tg.get(ds)
            if l_: sol[i] += k_sol * float(l_[min(t_.hour, len(l_) - 1)]) * DT_H
        t += h
    return bed, sol


def _gem_wp(E, out, je, dt_h, W, bis):
    """-> (el_kwh, th_kwh je Schritt, el_je_kwh, th_je_kwh) der Waermepumpe. Ihre Aufnahme und ihre Leistungszahl haengen an der unteren Schicht des Puffers; hier als Gerade ueber dem Inhalt zwischen
    leer (Ruecklauf) und voll (Ende des Laufs). Wo der Plan out selbst laeuft, geht die Gerade durch seine Zahlen: ein zweiter Durchgang mit dem Plan der ersten Loesung trifft genauer."""
    pq = paar(E, 'plan')['pth_kw'] * DT_H; q = out['q']; R = out['R']; un = unten_netto(E); su = out['stopp_u']; rl = P['rl_c']; konto = bool(out.get('_konto'))
    def zahl(u, k):
        pel = wp_pel_kw(u) * DT_H; return pel, min(pel * wp_cop(u, E['guetegrad'], _tq(E, q, k)), pq)
    if konto: ul = uh = E['isg_unten_c']; lo, hi = 0.0, max(1.0, bis)
    elif un: lo = min(0.5 * bis, max(0.0, (rl - P['holz_t_bezug_c']) * P['holz_kwh_je_k'])); hi = max(lo + 1.0, bis); ul = min(rl, unten_mitte(lo)); uh = min(su, unten_mitte(hi))
    else: hi = max(1.0, bis); lo = max(0.0, hi - (su - rl) * P['unten_kwh_je_k'] * 1.15); ul, uh = rl, su
    km = N // 2; a, b = zahl(ul, km), zahl(uh, km); el1 = max(0.0, (b[0] - a[0]) / (hi - lo)); th1 = max(0.0, (a[1] - b[1]) / (hi - lo)); el = []; th = []; ls = None; stand = W['stand']
    for i, (x, y) in enumerate(je):
        n = dt_h[i] / DT_H; ks = list(range(x, y)) or [N - 1]; e0 = t0 = 0.0
        for k in ks:
            z = zahl(ul, k); e_, t_ = z[0] - el1 * lo, (z[1] + th1 * lo) * (out.get('_ruhe_f') or [1.0] * N)[k]   # RUHE_RESERVE_V1: vor der Ruhezeit mit Reserve
            if x < y and R['wp_an'][k] and R['wp_el'][k] > 1e-6: p_ = stand[k]; e_, t_ = R['wp_el'][k] - el1 * p_, R['wp_th'][k] + th1 * p_   # so lief sie dort, auch wenn sie mitten im Viertel fertig war
            e0 += e_ / len(ks); t0 += t_ / len(ks)
        el.append(e0 * n); th.append(t0 * n)
    return el, th, el1, th1


def gem_waerme(E, out, dt_h, jetzt=None, schnitt=None, heute=None):
    """-> {'waermespeicher', 'erzeuger', 'feuer', 'heizstab', 'last_kwh', 'grund'} fuer basis.gemeinsam.loese (Reihen je Schritt von dt_h; die ersten 48 h in ganzen Vierteln). out = ein Plan dieses
    Laufs (plane oder optimiere). last_kwh: Strom, den die Waerme fest braucht und den niemand verschiebt (eine Waermepumpe, die nach eigener Regelung heizt). schnitt = {'nicht': [Viertel ohne Lauf],
    'warm': {Viertel: kWh, um die der Puffer dort waermer sein muss}} aus gem_waerme_zurueck: was der Kern abgelehnt hat. heute = der Plan, gegen den niemand kaelter sein darf (ohne Angabe out):
    seine zu kalten Stunden sind die Obergrenze fuer den neuen, als feste Grenze in der Rechnung. Wirft bei Unlesbarem; der Aufrufer faengt und bleibt beim Plan von heute."""
    jetzt = jetzt or out['jetzt']; je = _gem_je_schritt(dt_h); K = len(dt_h); q = out['q']; R = out['R']; pp = paar(E, 'plan'); leer = {'waermespeicher': [], 'erzeuger': [], 'feuer': [], 'heizstab': [], 'last_kwh': [0.0] * K, 'grund': ''}
    sn = schnitt or {}; je_s = lambda r_: [sum(r_[a:b]) for a, b in je]; mittel = lambda r_: [sum(r_[a:b]) / (b - a) if b > a else r_[-1] for a, b in je]
    r = gem_ruf(E, jetzt, out)
    # der Kern ohne Lauf und ohne Feuer: was dem Puffer zufliesst und entnommen wird. netz_an, damit er die Reihe nennt (_zu)
    L = _plane_kern(E, jetzt, [0] * N, None, [], [], True, N, N, r['urlaub'], N); RL = L['R']; wk = ww_kern(E, q); ke = P['holz_kwh_je_k']; kw = P['ww_kwh_je_k']; konto = L.get('_konto')
    selbst = wp_heizt_selbst(E); im_kern = pp['im_kern'] and not E.get('wp_gesperrt') and E.get('wp_angehalten') is None; decke = konto['decke'] if konto else L['decke']; pmax = E.get('puffer_max_kwh')
    voll = decke if konto or pmax is None else max(decke, pmax); p0 = konto['p0'] if konto else L['_p0']; zu = list(L['_zu']); aus_pu = wk['aus_puffer']
    if aus_pu:   # der leere Puffer oben gab dem Boiler nichts: hier zaehlt, was er zieht, wenn der Puffer warm ist
        ww0 = wk['soll_c'] if (E.get('ww_ersatz') or E.get('ww_c') is None) else E['ww_c']; wn = ww_nachlade(ww0, RL.get('ww_solar'), RL.get('ww_abbrand'), wk, N); zu = [z + RL['ww_puffer'][k] - wn[k] for k, z in enumerate(zu)]
    dahinter, sonne = _gem_tage(E, out, dt_h, [(0.0 if konto else RL['solar'][k]) - z for k, z in enumerate(zu)])
    if konto: dahinter = [-sum(zu[-96:]) / 24.0 * dt_h[i] if a == b else 0.0 for i, (a, b) in enumerate(je)]; sonne = [0.0] * K
    kmin = list(L.get('_kmin_ww') or L['kmin_q']); weg = r['urlaub'] or {}
    ps = {'name': 'puffer', 'jetzt_kwh': p0, 'min_kwh': 0.0, 'max_kwh': max(voll, p0), 'zufluss_kwh': [max(0.0, x) + sonne[i] for i, x in enumerate(je_s([max(0.0, z) for z in zu]))],
          'bedarf_kwh': [x + dahinter[i] for i, x in enumerate(je_s([max(0.0, -z) for z in zu]))], 'fehlt_ct': GEM_WAERME_FEHLT_CT, 'weich_kwh': mittel(kmin), 'ende_ct': 100.0 * E.get('waerme_ende_eur', P['opt_waerme_eur_kwh'])}
    warten = (L.get('traeg') or {}).get('max_h', 0.0) > 0.0; warm = {int(k): v for k, v in (sn.get('warm') or {}).items()}
    ps['weich_kwh'] = mittel([min(voll, x + warm.get(k, 0.0)) for k, x in enumerate(kmin)]); ps['weich_ct'] = [(GEM_WARTEN_CT_KH if warten and b > a and not any(k in warm for k in range(a, b)) else GEM_KALT_CT_KH) / ke for a, b in je]
    ho = heute or out; kh = gem_kalt(E, _gem_heute(E, jetzt, r, ho)); bis_k = sum(1 for a, b in je if b > a)
    ps.update(weich_hoechstens=kh['kh'] * ke, weich_mehr_ct=3.0 * GEM_KALT_CT_KH / ke, weich_bis_k=bis_k, fehlt_hoechstens=kh['fehlt_kwh'], fehlt_bis_kwh=ps['weich_kwh'])
    o = dict(leer, waermespeicher=[ps])
    # ---- Boiler neben dem Puffer
    direkt = bool(L.get('_ww_d')) and not konto; eigen = 'ww_c' in RL and not konto and not aus_pu and not E.get('ww_ersatz') and E.get('ww_c') is not None; hs_ww = P['ohm_p_kw'] > 0 and not wk['heizstab_puffer'] and wk['hs_grenze_c'] > 20.0; boiler = None
    if direkt and L.get('_wq'):   # die Waermepumpe laedt beide: der Boiler steht hier in ihrer Waerme (sein Wasser ist heisser, dieselbe Aufnahme gibt weniger)
        wf = L['_ww_wf'][0]; oben = (wk['soll_c'] - 20.0) * kw * wf; an_, tief = ww_direkt_an(wk)
        boiler = {'name': 'warmwasser', 'jetzt_kwh': oben, 'min_kwh': 0.0, 'max_kwh': oben, 'zufluss_kwh': 0.0, 'bedarf_kwh': [x + (sum(L['_wq'][-96:]) / 24.0 * dt_h[i] if a == b else 0.0) for i, ((a, b), x) in enumerate(zip(je, je_s(L['_wq'])))],
                  'fehlt_ct': GEM_WAERME_FEHLT_CT, 'fehlt_bis_kwh': 0.2, 'weich_kwh': oben - (wk['soll_c'] - tief) * kw * wf, 'weich_ct': GEM_KALT_CT_KH / (kw * wf), 'ende_ct': ps['ende_ct']}
    elif eigen and not direkt and (hs_ww or wk['holz_ww']):
        oben = (max(wk['max_c'], wk.get('solar_max_c', 0.0)) - 20.0) * kw; ab_d = sum(wk['ab_q'][-96:]) / 24.0
        boiler = {'name': 'warmwasser', 'jetzt_kwh': max(0.0, (E['ww_c'] - 20.0) * kw), 'min_kwh': 0.0, 'max_kwh': max(oben, (E['ww_c'] - 20.0) * kw), 'zufluss_kwh': je_s([(RL.get('ww_solar') or [0.0] * N)[k] + (RL.get('ww_abbrand') or [0.0] * N)[k] for k in range(N)]),
                  'bedarf_kwh': [x + (ab_d * dt_h[i] if a == b else 0.0) for i, ((a, b), x) in enumerate(zip(je, je_s(wk['ab_q'])))], 'fehlt_ct': 0.0, 'fehlt_bis_kwh': 0.2, 'weich_kwh': (wk['min_c'] - 20.0) * kw,
                  'weich_ct': GEM_KALT_CT_KH / kw if holz_boiler(E, wk) else 0.0, 'ende_ct': 0.0}   # ruft den Boiler niemand warm (planen und warnen), kostet er auch hier nichts; fehlen darf nur, was ein kalter Boiler (20 Grad) nicht gibt
    if boiler is not None:
        if weg.get('iq'): dq = weg.get('dq', weg.get('aq', 0)); w_ = boiler['weich_ct']; boiler['weich_ct'] = [0.0 if dq <= a and b <= weg['iq'] and b > a else w_ for a, b in je]   # im Urlaub duscht niemand
        if eigen: boiler.update(weich_hoechstens=kh['ww_kh'] * kw, weich_mehr_ct=3.0 * GEM_KALT_CT_KH / kw, weich_bis_k=bis_k)
        o['waermespeicher'].append(boiler)
    # ---- Waermepumpe
    heizen = konto or L.get('ww_sommer') or not haus_ruht(E)
    if im_kern and heizen and selbst:   # ihr eigener Regler faengt an, wenn es noetig ist: ihr Strom steht fest wie der des Haushalts, ihre Waerme fliesst zu
        o['last_kwh'] = [x + (sum(R['wp_el'][-96:]) / 24.0 * dt_h[i] if a == b else 0.0) for i, ((a, b), x) in enumerate(zip(je, je_s(R['wp_el'])))]
        ps['zufluss_kwh'] = [z + x + (sum(R['wp_th'][-96:]) / 24.0 * dt_h[i] if a == b else 0.0) for i, ((a, b), x, z) in enumerate(zip(je, je_s(R['wp_th']), ps['zufluss_kwh']))]; o['grund'] = 'die Waermepumpe heizt nach eigener Regelung'
    elif im_kern and heizen:
        el, th, e1, t1 = _gem_wp(E, out, je, dt_h, {'stand': [p0] + list((out['_konto'] if out.get('_konto') else R)['puffer'][:-1])}, decke); lief = bool(E['sg4'] and E['verdichter']); nie = not r['netz_plan']; ib = r['netz_ib'] if r['netz_plan'] else 0; sp = r['sperre']
        frei = lambda a, b: a == b or not any(k in sn.get('nicht', ()) for k in range(a, b))
        still = _gem_ruhe(E, q, dt_h, r); el = [x * (1.0 - y[0]) for x, y in zip(el, still)]; th = [x * (1.0 - y[0]) for x, y in zip(th, still)]   # RUHE_V1: in der Ruhezeit laeuft sie nicht, und davor faengt kein Lauf an, der nicht mehr hineinpasst
        mix = r['netz_plan'] and (ib < N or sp[1] > sp[0] or bool(r['leer']))   # nur ein Teil des Plans darf Netz nehmen: nach der Frist, vor dem Absenken nicht
        er = {'name': 'waermepumpe', 'ziele': {'puffer': {'el_kwh': el, 'th_kwh': th, 'el_je_kwh': e1, 'th_je_kwh': t1, 'bis_kwh': decke + 0.5 * pp['pth_kw'] * DT_H, 'platz_kwh': konto['raum_min'] if konto else L.get('_rm1', P['raum_min_kwh']), 'platz_ct': GEM_KURZ_CT}},
              'netz': 'nie' if nie else 'preis', 'stufenlos': E.get('wp_min_anteil'), 'min_lauf_h': pp['min_lauf_viertel'] * DT_H, 'min_pause_h': pp['min_pause_viertel'] * DT_H, 'start_ct': 100.0 * stell(E, 'wp_start_eur'), 'an': lief, 'kurz_ct': GEM_KURZ_CT, 'netz_not_ct': GEM_NOT_CT,
              'erlaubt': [frei(a, b) and not any(k in r['peak'] for k in range(a, b)) and y[0] < (0.99 if a == b else 0.01) for (a, b), y in zip(je, still)], 'muss': [b > a and b <= r['halten'] for a, b in je], 'start_erlaubt': [a == b or y[1] and (not nie or max(R['pv'][a:b]) >= P['opt_tag_pv_kwh'] or any(R['wp_an'][a:b])) for (a, b), y in zip(je, still)], 'fein': sum(1 for a, b in je if b > a)}
        if mix: er['netz_nie'] = [a >= ib or sp[0] <= a < sp[1] or (b > a and any(k in r['leer'] for k in range(a, b))) for a, b in je]
        if nie: er['an_h'] = 99.0   # ohne Netz endet ihr Lauf mit der Sonne, auch vor dem Mindestlauf: den Rest entscheidet der Kern
        elif lief and E.get('sg4_seit') is not None: er['an_h'] = max(0.0, (jetzt - E['sg4_seit']).total_seconds() / 3600.0)
        if nie or mix:   # der Haushalt zuerst (Tier 2 des Kerns): was der Akku bis zum naechsten vollen Stand ohne sie uebrig hat
            so = RL['soc']; dk = L['deckel_kwh']; frei_a = [0.0] * N; m_ = 1e9; em = P['akku_entlade_max_kw'] * DT_H
            for k in range(N - 1, -1, -1): m_ = so[k] if so[k] >= dk - 1e-6 else min(m_, so[k]); frei_a[k] = max(0.0, m_ - L['floor_kwh'])
            er['akku_frei_kwh'] = [min(frei_a[a:b]) if b > a else None for a, b in je]; er['akku_je_kwh'] = [sum(max(0.0, em - RL['akku_aus'][k]) for k in range(a, b)) for a, b in je]
            er['akku_voll'] = [i for i, (a, b) in enumerate(je) if b > a and max(so[a:b]) >= dk - 1e-6]
        if boiler is not None and direkt: er['daneben'] = ['warmwasser']
        o['erzeuger'] = [er]
    # ---- Holz
    if HOLZ_LADUNG and holz_max(E) > 0 and (wk['holz_rest'] or wk['holz_ww']) and (not haus_ruht(E) or wk['holz_ww'] or aus_pu or wk['kombi_q'] is not None):
        d_ = _gem_feuer_ab(E, jetzt, q, weg); darf = lambda a, b: b > a and d_(a)   # ein Feuer in drei Tagen plant niemand; dahinter zaehlt der Wert am Ende
        haus = [-min(0.0, zu[k]) for k in range(N)]; hh = 1e9 if P['holz_haus_kwh_h'] is None else P['holz_haus_kwh_h'] * DT_H
        ziel_ = 'puffer' if wk['holz_rest'] and not konto else 'warmwasser' if boiler is not None else 'puffer'; vom = [i for i, (a, b) in enumerate(je) if b > a and any(a <= l_ < b for l_ in r['fest'])]
        f = {'name': 'holz', 'ziel': ziel_, 'ladung_kwh': P['holz_ladung_kwh_h'] * P['holz_ladung_h'], 'dauer_h': P['holz_ladung_h'], 'preis_ct': 100.0 * P['waerme_wert_eur_kwh'], 'gang_ct': [(100.0 * P['holz_gang_eur'] if PREIS_GETRENNT else 0.0) + (0.0 if any(a - 2 <= x < b + 2 for x in _gem_holz(E, ho) + ([] if r['ansage'] is None else [r['ansage']])) else 100.0 * GEM_HOLZ_EUR) for a, b in je],
             'erlaubt': [darf(a, b) or i in vom for i, (a, b) in enumerate(je)], 'hoechstens': holz_max(E), 'muss': vom}
        if HOLZ_BRUTTO and ziel_ == 'puffer' and not konto: f['dazu_kwh'] = je_s([min(x, hh) for x in haus])
        if boiler is not None and wk['holz_ww'] and ziel_ == 'puffer' and not direkt: f['daneben'] = ['warmwasser']
        if any(x['name'] == ziel_ for x in o['waermespeicher']): o['feuer'] = [f]
    # ---- Heizstab
    if P['ohm_p_kw'] > 0 and (wk['heizstab_puffer'] or (boiler is not None and not direkt)):
        o['heizstab'] = [{'name': 'heizstab', 'ziel': 'puffer' if wk['heizstab_puffer'] else 'warmwasser', 'max_kw': P['ohm_p_kw'], 'nur_ueberschuss': True}]
        if not wk['heizstab_puffer']: o['heizstab'][0]['bis_kwh'] = (wk['hs_grenze_c'] - 20.0) * kw
    o['ruf'] = r
    _gem_angleichen(E, out, o, je, dt_h)
    return o


def _gem_plan(E, out, dt_h):
    """-> der Plan out als Anfang fuer basis.gemeinsam.loese(plan=...): die Laeufe der Waermepumpe und die Feuer je Schritt."""
    je = _gem_je_schritt(dt_h); an = out['R']['wp_an']; lad = _gem_holz(E, out)
    return {'an': {'waermepumpe': [1 if b > a and 2 * sum(an[a:b]) >= b - a else 0 for a, b in je]}, 'feuer': {'holz': [i for i, (a, b) in enumerate(je) if any(a <= x < b for x in lad)]}}


def _gem_angleichen(E, out, o, je, dt_h):
    """Der Kern von heute kennt mehr als die Bausteine (Schichten, Boiler, der erst zieht, wenn der Puffer warm ist). Hier rechnet der Rechenkern einmal genau die Laeufe und Feuer von out; was seine
    Speicher danach anders stehen als im Kern, kommt je Schritt als Zu- oder Abfluss dazu. So beginnt die Suche beim richtigen Stand, und nur was sie aendert, traegt noch den Fehler der Bausteine."""
    from basis import gemeinsam as _g
    if not o['erzeuger'] and not o['feuer']: return
    K = len(dt_h); R = out['R']; bis = [i for i, (a, b) in enumerate(je) if b > a]; pu = (out['_konto'] if out.get('_konto') else R)['puffer']; soll = {'puffer': [pu[je[i][1] - 1] for i in bis]}; kw = P['ww_kwh_je_k']
    if any(w['name'] == 'warmwasser' for w in o['waermespeicher']) and 'ww_c' in R and not out.get('_ww_d'): soll['warmwasser'] = [max(0.0, (R['ww_c'][je[i][1] - 1] - 20.0) * kw) for i in bis]
    schuld = out.get('_wsq') if out.get('_ww_d') else None; mit = next((w for w in o['waermespeicher'] if w['name'] == 'warmwasser'), None) if schuld else None   # Boiler neben dem Puffer: beide zusammen, wie sich ein Lauf teilt, ist gleich
    if mit is not None: soll['puffer'] = [x - schuld[je[i][1] - 1] + mit['max_kwh'] for i, x in zip(bis, soll['puffer'])]
    weg = ('weich_hoechstens', 'fehlt_hoechstens', 'weich_kwh', 'ende_ct'); t0 = time.monotonic()
    for durch in range(3):
        rest = min(GEM_UHR_S - (time.monotonic() - t0), gem_rest(E, GEM_UHR_S, GEM_AKKU_S))   # GEM_FRIST_V1: alle Durchgaenge zusammen, und die Zeit der Akkus bleibt
        if rest <= 0.0: raise _GemUhr('Zeit: nicht rechtzeitig fertig')
        ws = [dict({k: v for k, v in w.items() if k not in weg}, ende_ct=50.0) for w in o['waermespeicher']]   # Waerme ist hier etwas wert, sonst liesse er sie weg
        er = [dict(e, muss=False, min_lauf_h=0.0, min_pause_h=0.0, start_erlaubt=True, erlaubt=True, netz='preis', netz_nie=False, akku_frei_kwh=None, ziele={z: dict(v, platz_kwh=None) for z, v in e['ziele'].items()}) for e in o['erzeuger']]
        for h in o['heizstab']:   # was der Heizstab heute heizt, gibt es hier fest dazu; danach waehlt es der Rechenkern
            for w in ws:
                if w['name'] == h['ziel']: z_ = w['zufluss_kwh'] if isinstance(w['zufluss_kwh'], list) else [w['zufluss_kwh']] * K; w['zufluss_kwh'] = [x + (sum(R['ohm'][a:b]) if b > a else 0.0) for (a, b), x in zip(je, z_)]
        r = _g.loese({'dt_h': dt_h, 'strom': {'preis_ct': 0.01}, 'waermespeicher': ws, 'erzeuger': er, 'feuer': o['feuer']}, zeit_s=rest, plan=_gem_plan(E, out, dt_h), fenster={'ende_s': 0.0})
        if r['status'] != 'OK' and 'Time' in str(r['status']): raise _GemUhr('Zeit: nach %.0f s nicht fertig' % rest)
        if r['status'] != 'OK': o['ungleich_kwh'] = None; return
        gross = 0.0
        for w in o['waermespeicher']:
            s = soll.get(w['name'])
            if s is None: continue
            st = r['waermespeicher'][w['name']]['stand']
            if mit is not None and w['name'] == 'puffer': st = [x + y for x, y in zip(st, r['waermespeicher']['warmwasser']['stand'])]
            d = [y - x for x, y in zip(st, s)]; gross = max([gross] + [abs(x) for x in d]); zu = w['zufluss_kwh'] = list(w['zufluss_kwh']) if isinstance(w['zufluss_kwh'], list) else [w['zufluss_kwh']] * K; vor = 0.0
            for i, x in zip(bis, d):
                n = zu[i] - w['bedarf_kwh'][i] + x - vor; vor = x
                if n < 0: w['bedarf_kwh'][i] = max(w['bedarf_kwh'][i], -n) if zu[i] <= 0 else w['bedarf_kwh'][i] + max(0.0, -(n + w['bedarf_kwh'][i])); zu[i] = max(0.0, n + w['bedarf_kwh'][i])
                else: zu[i] = n + w['bedarf_kwh'][i]
        o['ungleich_kwh'] = round(gross, 2) if durch == 0 else o['ungleich_kwh']; o['rest_kwh'] = round(gross, 2)
        if gross < 0.05: return


def _gem_laeufe(an):
    """-> [(erstes, letztes + 1)] der Laeufe in einer 0/1-Reihe."""
    return bloecke([bool(x) for x in an])


def _gem_lau(E, o):
    """GEM_LAU_V1 -> [Boiler, Kombispeicher], je Viertel, ob das Wasser an der Dusche unter WW_DUSCH_C liegt. Kombispeicher (und ein Boiler am Puffer ohne eigene Reihe): 'Puffer oben' minus WW_ABSTAND_K.
    Beide getrennt, sonst verdeckt der eine den anderen; [] heisst: gibt es nicht oder niemand sieht ihn. Im Urlaub zaehlt es nicht. Die Kelvinstunden unter der Mindesttemperatur (ww_kh) sehen das nicht:
    der Kombispeicher hat keine, und bei kleinem Ladeziel beginnen sie erst bei 36,5 C."""
    R = o['R']; wk = o.get('_urlaub_k') or {}; weg = range(wk.get('aq', 0), wk.get('iq', 0)) if wk else (); ersatz = (o.get('ww') or {}).get('ersatz')
    b = [] if ersatz else R.get('ww_c') or []; p = [x - WW_ABSTAND_K for x in R.get('puffer_oben') or ()] if E.get('kombi_zapf_h') or not (b or ersatz) else []
    return [[k not in weg and x < WW_DUSCH_C - 0.05 for k, x in enumerate(z)] for z in (b, p)]


def _gem_lau_h(l_):
    """-> (Stunden unter WW_DUSCH_C, davon die laengste Strecke) einer Reihe. Rein."""
    m = z = 0
    for x in l_: z = z + 1 if x else 0; m = max(m, z)
    return sum(l_) * DT_H, m * DT_H


def gem_kalt(E, o):
    """-> {'kh': Kelvinstunden, die der Puffer unter seiner Untergrenze liegt, 'fehlt_kwh': was er schuldig blieb, 'ww_kh': dasselbe fuers Duschwasser, 'lau_h', 'lau_am_stueck_h': Stunden unter WW_DUSCH_C, je [Boiler, Kombispeicher] (_gem_lau), 'luecke': erstes Viertel einer Strecke, die laenger
    zu kalt ist, als die Regeln erlauben, oder None, 'raum_min_c', 'raum_an_c': im Urlaub der tiefste Raum und der Raum bei der Ankunft (sonst None), 'raum_48h_c': der tiefste Raum der Raum-Vorschau; die steht nur in ihrem Satz, 'ohne_app_k': OHNE_APP_V1, wie viel kaelter es mit dem Plan ist als mit einem gewoehnlichen Regler}. Der Massstab, nach dem ein neuer Plan nie schlechter sein darf als der heutige."""
    R = o['R']; ke = P['holz_kwh_je_k']; f = o.get('_fehlt') or [max(0.0, o['kmin_q'][k] - R['puffer'][k]) for k in range(N)]; ww = o.get('ww') or {}; mi = ww.get('min_c'); wk = o.get('_urlaub_k') or {}
    from re import search
    vs = search(r'min (-?[0-9.]+) C', str((o.get('traeg') or {}).get('modell') or ''))
    lz = R.get('ww_c') if not (ww.get('aus_puffer') and 'ww_c' not in R) else None; weg = range(wk.get('aq', 0), wk.get('iq', 0)) if wk else (); lau = [_gem_lau_h(x) for x in _gem_lau(E, o)]
    return {'kh': sum(f) / ke * DT_H, 'fehlt_kwh': sum(R.get('defizit') or ()), 'ww_kh': 0.0 if not lz or mi is None or ww.get('ersatz') else sum(max(0.0, mi - lz[k]) for k in range(N) if k not in weg) * DT_H, 'luecke': o.get('_luecke_i'), 'lau_h': [x[0] for x in lau], 'lau_am_stueck_h': [x[1] for x in lau],
            'raum_min_c': wk.get('raum_min_c'), 'raum_an_c': wk.get('raum_an_c'), 'raum_48h_c': float(vs.group(1)) if vs else None, 'ohne_app_k': ohne_app_mass(E, o)}


def _gem_fehlt(o):
    """-> je Viertel, wie viele kWh dem Puffer bis zu seiner Untergrenze fehlen"""
    return o.get('_fehlt') or [max(0.0, o['kmin_q'][k] - o['R']['puffer'][k]) for k in range(N)]


def _gem_rund(kh):
    """-> so viel gilt als Rundung, je fuer 'kh', 'fehlt_kwh' und 'ww_kh' (1 = 0,2 Kelvinstunden, 0,1 kWh). Reicht die Waerme, holt der naechste Plan sie auf. Bleibt schon der Plan von heute etwas
    schuldig, summiert sie sich von Plan zu Plan (gemessen am Haus mit zu schwacher Waermepumpe: in zwei Tagen 0,13 K kaelter, mit einem Zehntel 0,04 K)."""
    knapp = kh['fehlt_kwh'] >= 0.05
    return {x: 0.1 if knapp or x != 'fehlt_kwh' and kh[x] >= 2.0 else 1.0 for x in ('kh', 'fehlt_kwh', 'ww_kh')}


def _gem_kaelter(kn, kh):
    """ist der neue Plan (kn, aus gem_kalt) kaelter als der von heute (kh)? Mehr als Rundung (_gem_rund) nie."""
    rd = _gem_rund(kh); return (kn['luecke'] is not None and kh['luecke'] is None) or any(kn[x] > kh[x] + g * rd[x] for x, g in (('kh', 0.2), ('fehlt_kwh', 0.1), ('ww_kh', 0.2))) or _gem_lau_k(kn, kh) > 1e-6 or _gem_raum_k(kn, kh) > 0.1 or kn.get('ohne_app_k', 0.0) > kh.get('ohne_app_k', 0.0) + 0.1


def _gem_lau_k(kn, kh):
    """GEM_LAU_V1 -> um so viele Stunden ist das Duschwasser laenger zu kalt als im Plan von heute, zusammen oder am Stueck, im Boiler oder im Kombispeicher; hier gibt es keine Rundung"""
    return max([0.0] + [a - b for x in ('lau_h', 'lau_am_stueck_h') for a, b in zip(kn.get(x) or (), kh.get(x) or ())])


def _gem_raum_k(kn, kh):
    """-> um wie viel K der Raum kaelter wird als im Plan von heute (tiefster Raum, Raum bei der Ankunft) oder in der Raum-Vorschau ueber 48 Stunden"""
    return max([0.0] + [kh[x] - kn[x] for x in ('raum_min_c', 'raum_an_c', 'raum_48h_c') if kh.get(x) is not None and kn.get(x) is not None])


def _gem_knapp(out):
    """GEM_KNAPP_V1: laeuft die Waermepumpe in den naechsten 24 h fast durch? Eine Pause kostet dann Waerme, die sie nicht mehr aufholt, sobald es kaelter wird als vorhergesagt. Der Plan von heute schiebt seine Pausen mit
    jedem neuen Plan vor sich her, die gemeinsame Rechnung zieht sie vor, wenn der Strom gerade teuer ist (Weihnachtswoche, 29.12.2026: ein Haus 4 Kelvinstunden kaelter). Gezaehlt wird gegen die Zeit ausserhalb ihrer Ruhe. Rein."""
    ru = out.get('_ruhe') or [False] * 96; frei = [bool(x) for x, r in zip(out['R']['wp_an'][:96], ru) if not r]
    return bool(frei) and sum(frei) >= GEM_KNAPP_ANTEIL * len(frei)


def _gem_mehr_netz(r, n, heute):
    """GEM_NETZ_NIE_V1: um so viele kWh naehme die Waermepumpe mehr Netzstrom als im Plan von heute, wo sie nicht nach Preis heizt; sonst 0. Rein."""
    m = 0.0 if r['netz_plan'] else sum(n['R'].get('wp_netz') or ()) - sum(heute['R'].get('wp_netz') or ())
    return m if m > 0.01 else 0.0


def _gem_oefter(E, n, heute):
    """GEM_STARTS_V1 -> um so viele Starts der Waermepumpe hat der neue Plan (n) mehr als der von heute: im ganzen Plan oder in seinen ersten 24 Stunden, je nachdem, was mehr ist. Beides, weil alle paar Minuten neu
    geplant wird: Ein Start, der nur vorgezogen ist, kaeme sonst jedes Mal dazu, und im Haus liefe sie oefter an, obwohl kein Plan fuer sich mehr Starts hat. Auch wo sie sich selbst regelt: dort wandert nur das Feuer, aber es verschiebt ihre Laeufe."""
    lief = bool(E['sg4'] and E['verdichter']); tag = int(round(24.0 / DT_H))
    zahl = lambda o, bis: sum(1 for i in range(bis) if o['R']['wp_an'][i] and not (o['R']['wp_an'][i - 1] if i else lief))
    return max(0, *(zahl(n, b) - zahl(heute, b) for b in (tag, N)))


def _gem_grenzen(n, out):
    """-> n mit den Netzgrenzen von out: danach sieht pruefe()"""
    return dict(n, **{k: out[k] for k in ('netz_bis', '_netz_sperre') if out.get(k)})


def _gem_nachrechnen(E, jetzt, r, out, an, lad, fest=None):
    """-> (Plan des Kerns, [Viertel, die er ablehnt]). Erst ohne Netz, wo die Sonne reichen sollte; was der Kern dort ablehnt, darf im zweiten Durchgang Netz nehmen, wenn es ueberhaupt erlaubt ist."""
    R0 = out['R']; sp = r['sperre']; wpq = wp_pel_kw(P['rl_c']) * DT_H * 1.15
    if fest is None and list(an) == list(R0['wp_an']): fest = set(out.get('pflicht') or [])   # die Laeufe von heute: mit dem Netz von heute
    pfl = set(fest) if fest is not None else {k for k in out.get('pflicht') or () if an[k]}
    for durch in range(2):
        if fest is None and r['netz_plan']:
            for a, b in _gem_laeufe(an):
                if any(R0['pv'][k] - R0['haushalt'][k] - R0['auto'][k] < wpq for k in range(a, b)) or (durch and any(not n['R']['wp_an'][k] for k in range(a, b))): pfl |= {k for k in range(a, b) if k < r['netz_ib'] and not sp[0] <= k < sp[1] and k not in r['leer']}
        n = gem_kern(E, jetzt, r, an, lad, pfl); ab = [k for k in range(N) if an[k] and not n['R']['wp_an'][k]]
        if not ab or fest is not None or not r['netz_plan'] or all(k in pfl or k in r['leer'] for k in ab): break
    return n, ab


def _gem_zuege(w, pv, mn, k0):
    """-> [Laeufe] als naechste Versuche. k0: das erste Viertel, in dem es kaelter ist als heute (None: keins) -- dann zuerst, was davor Waerme bringt."""
    o = []
    if k0 is not None:
        bl = bloecke(w)
        for l_ in (mn, mn + 1, mn + 2, mn + 4):
            for vor in (0, 1, 2, 4, 6):
                e = min(N, k0 + 1 - vor); s = e - l_
                if s >= 0: x = list(w); x[s:e] = [1] * l_; o.append(x)
        for s, e in bl:
            if s <= k0 and k0 - e <= 24:
                for d in (1, 2, 3):
                    x = list(w); x[e:min(N, e + d)] = [1] * (min(N, e + d) - e); o.append(x)
                    x = list(w); x[max(0, s - d):s] = [1] * (s - max(0, s - d)); o.append(x)
        for s, e in bl:   # ein Lauf, der am vollen Puffer scheitert, kommt etwas spaeter
            if s <= k0:
                for d in (1, 2, 3, 4):
                    if e + d <= N and s >= k0 - 24: x = list(w); x[s:e] = [0] * (e - s); x[s + d:e + d] = [1] * (e - s); o.append(x)
        return o
    return [x for _r, x in sorted(((suche_rang(w, nm, x), x) for nm, x in zuege2(w, pv, mn)), key=lambda z: z[0])]


def _gem_besser(a, b, g=0.0):
    """ist a besser als b? (zu kalt, EUR): erst warm genug, dann billiger; g: so viel mehr muss es bringen"""
    if b[0] > 0: return a[0] <= 0 or a[0] < b[0] - 0.05
    return a[0] <= 0 and a[1] < b[1] - max(g, P['opt_min_gewinn_eur'])


def _gem_nachbessern(E, jetzt, r, out, an, lad, heute, kh, zuege=GEM_STUFEN[0][1]):
    """-> (Plan, Feuer, Zahl der Versuche, noch kaelter als heute). Der Rechenkern kennt den Puffer nur ungefaehr; am kleinen Puffer scheitert ein Lauf an einem halben Grad, und danach fehlt er. Hier rechnet
    der Kern von heute die Loesung in kleinen Zuegen fertig: erst nicht kaelter als heute, dann noch billiger, bis kein Zug mehr hilft oder zuege gerechnet sind. Ein Feuer
    verschiebt er nur, wenn es GEM_HOLZ_EUR bringt oder das Haus sonst kaelter wird: um Centbetraege steht niemand frueher auf. an None: die Laeufe stehen, nur die Feuer."""
    pv = out['R']['pv']; mn = paar(E, 'plan')['min_lauf_viertel']; f0 = _gem_fehlt(heute); l0 = _gem_lau(E, heute); ke = P['holz_kwh_je_k']; zahl = 0; darf = _gem_feuer_ab(E, jetzt, out['q'], r['urlaub']); fd = max(1, int(round(P['holz_ladung_h'] / DT_H)))
    rd = _gem_rund(kh); muss = set(r['fest']); fest = None if an is not None else set(out.get('pflicht') or []); an0 = list(out['R']['wp_an']) if an is None else list(an)
    def rechne(w, l_):
        p = _gem_nachrechnen(E, jetzt, r, out, w, l_, fest)[0]; k_ = gem_kalt(E, p)
        z = max(0.0, k_['kh'] - kh['kh'] - 0.1 * rd['kh']) + 4.0 * max(0.0, k_['fehlt_kwh'] - kh['fehlt_kwh'] - 0.05 * rd['fehlt_kwh']) + max(0.0, k_['ww_kh'] - kh['ww_kh'] - 0.1 * rd['ww_kh']) + 4.0 * _gem_lau_k(k_, kh) + 20.0 * max(0.0, _gem_raum_k(k_, kh) - 0.05) + 4.0 * max(0.0, k_['ohne_app_k'] - kh['ohne_app_k'] - 0.05) + (5.0 if k_['luecke'] is not None and kh['luecke'] is None else 0.0) + (5.0 if an is not None and not _gem_erlaubt(r, p['R']['wp_an']) else 0.0) + (_gem_oefter(E, p, heute) if GEM_NIE_OEFTER else 0.0) + _gem_mehr_netz(r, p, heute)   # was der Kern daraus macht, muss erlaubt sein, nicht nur der Wunsch: sonst verwirft die Pruefung am Ende eine gute Loesung
        return p, (z, bewerte(E, dict(p, holz_ladung={'ladungen': list(l_)}))[0])
    def feuer(l_):
        for j in l_:
            if j in muss: continue
            for d in (-2, 2, -4, 4, -8, 8, -16, 16):
                x = j + d
                if darf(x) and all(abs(x - y) >= fd for y in l_ if y != j): yield sorted([y for y in l_ if y != j] + [x])
    lad = sorted(lad); n, best = rechne(an0, lad); gesehen = {(tuple(an0), tuple(lad))}; w = list(n['R']['wp_an']) if an is not None else an0
    while zahl < zuege:
        f = _gem_fehlt(n); summe = 0.0; k0 = None; neu = None
        if best[0] > 0:
            for k in range(N):
                summe += (f[k] - f0[k]) / ke * DT_H
                if summe > 0.1 and f[k] > f0[k] + 1e-6: k0 = k; break
            if _gem_lau_k(gem_kalt(E, n), kh) > 0: k0 = min([k0] * (k0 is not None) + [k for z, z0 in zip(_gem_lau(E, n), l0) for k, (x, y) in enumerate(zip(z, z0)) if x and not y], default=None)   # oder wo das Duschwasser zuerst zu kalt wird
        for stufe in ((0, 1) if k0 is not None else (1,)):   # zuerst, was vor der kalten Stelle Waerme bringt; hilft das nicht, alle Zuege
            for x, l_ in [(w, y) for y in feuer(lad)] + ([(y, lad) for y in _gem_zuege(w, pv, mn, k0 if stufe == 0 else None)] if an is not None else []):
                t_ = (tuple(x), tuple(l_))
                if t_ in gesehen or (an is not None and not _gem_erlaubt(r, x)): continue
                if zahl >= zuege: break
                _gem_uhr(r); gesehen.add(t_); zahl += 1; p, s = rechne(x, l_)
                if _gem_besser(s, best, GEM_HOLZ_EUR if l_ is not lad else 0.0) and (neu is None or _gem_besser(s, neu[1])) and not pruefe(E, _gem_grenzen(p, out)):
                    neu = (p, s, l_)
                    if stufe and (s[1] < best[1] - SUCHE_KNAPP_EUR or best[0] > 0): break
            if neu is not None: break
        if neu is None: break
        n, best, lad = neu
        if an is not None: w = list(n['R']['wp_an'])
    return n, lad, zahl, best


def gem_waerme_zurueck(E, jetzt, out, erg, dt_h, zuege=GEM_STUFEN[0][1], r=None):
    """-> (Plan, info). erg = Loesung von basis.gemeinsam.loese fuer die Bausteine aus gem_waerme mit denselben dt_h. Der Kern von heute rechnet sie nach; der Plan traegt alle Felder, die plane() setzt.
    Plan None, wenn er eine Regel bricht oder kaelter waere als out; info = {'grund', 'kalt', 'kalt_heute', 'abgelehnt': [Viertel], 'schnitt': {'nicht', 'warm'}} -- mit dem Schnitt findet ein zweiter
    Durchgang von gem_waerme einen Plan, den der Kern annimmt. Wirft bei Unlesbarem; der Aufrufer faengt. r = gem_ruf() aus gem_waerme (spart einen Regelplan)."""
    je = _gem_je_schritt(dt_h); r = r or gem_ruf(E, jetzt, out); wp = (erg.get('erzeuger') or {}).get('waermepumpe'); R0 = out['R']; q = out['q']; an = list(R0['wp_an']); info = {'grund': '', 'abgelehnt': [], 'schnitt': {'nicht': [], 'warm': {}}}
    if wp is not None:
        an = [0] * N; rest = 0.0
        for (a, b), x in zip(je, wp['an']):   # ein Schritt laenger als ein Viertel darf halb laufen: der Anteil faellt am Stueck an
            rest = (rest if x > 1e-6 else 0.0) + float(x) * (b - a)
            for k in range(a, b):
                if rest >= 0.5: an[k] = 1; rest -= 1.0
    lad = list(r['ladungen'])
    if 'holz' in (erg.get('feuer') or {}):
        darf = _gem_feuer_ab(E, jetzt, q, r['urlaub']); lad = []
        for i in erg['feuer']['holz']:
            k = next((k for k in range(*je[i]) if k in r['fest'] or darf(k)), None)
            if k is not None: lad.append(k if k in r['fest'] else next((y for y in _gem_holz(E, out) if abs(y - k) <= 2 and y not in lad), k))   # eine halbe Stunde hin oder her ist kein anderes Feuer
    heute = _gem_heute(E, jetzt, r, out); kh = gem_kalt(E, heute); fest = None if wp is not None else set(out.get('pflicht') or [])
    n, ab = _gem_nachrechnen(E, jetzt, r, out, an, lad, fest); info['abgelehnt'] = ab; info['schnitt']['nicht'] = [k for k in ab if not n['R']['grund_wp'][k].startswith(('Puffer', 'Platz', 'Ziel', 'Warmwasser', 'Startrahmen'))]; info['kalt_roh'] = gem_kalt(E, n)
    st = ((erg.get('waermespeicher') or {}).get('puffer') or {}).get('stand')
    if st: pu = (n.get('_konto') or n['R'])['puffer']; w = [abs(pu[b - 1] - st[i]) / P['holz_kwh_je_k'] for i, (a, b) in enumerate(je) if b > a]; info['abweichung_k'] = (round(sum(w) / len(w), 2), round(max(w), 2))   # der Puffer im Rechenkern gegen den Kern von heute
    an_ = an if wp is not None else None; n, lad, info['zuege'], s1 = _gem_nachbessern(E, jetzt, r, out, an_, lad, heute, kh, zuege)
    wh = bewerte(E, dict(heute, holz_ladung={'ladungen': _gem_holz(E, out)}))[0]
    if s1[0] > 0 or s1[1] > wh:   # von dort wird er nicht so warm oder nicht so billig wie der Plan von heute: dann dieselben Zuege von diesem aus
        n, lad, z_, s1 = _gem_nachbessern(E, jetzt, r, out, None if an_ is None else list(R0['wp_an']), _gem_holz(E, out), heute, kh, zuege // 2); info['zuege'] += z_; info['von_heute'] = True
    info['kalt'] = kn = gem_kalt(E, n); info['kalt_heute'] = kh
    v = pruefe(E, _gem_grenzen(n, out)) or ([] if wp is None or _gem_erlaubt(r, n['R']['wp_an']) else ['schaltet die laufende Waermepumpe ab oder faengt vor der Spitze an'])
    if not v and len(pruefe_zeiten(E, n)) > len(pruefe_zeiten(E, out)): v = pruefe_zeiten(E, n)   # ZEITEN_PRUEFEN_V1
    if v: info['grund'] = 'Regel: %s' % v[0]; return None, info
    if GEM_NIE_OEFTER and _gem_oefter(E, n, heute): info['grund'] = 'startet oefter als heute'; return None, info   # GEM_STARTS_V1
    if _gem_mehr_netz(r, n, heute): info['grund'] = 'nimmt mehr Netzstrom als heute'; return None, info   # GEM_NETZ_NIE_V1
    if _gem_kaelter(kn, kh):
        info['grund'] = 'kaelter als heute: %.1f statt %.1f Kh, Duschwasser %.1f statt %.1f Kh und %.2f statt %.2f h unter 40 C, Raum %.1f K' % (kn['kh'], kh['kh'], kn['ww_kh'], kh['ww_kh'], max(kn['lau_h']), max(kh['lau_h']), -_gem_raum_k(kn, kh)); f, f0 = _gem_fehlt(n), _gem_fehlt(heute); ke = P['holz_kwh_je_k']
        info['schnitt']['warm'] = {k: f[k] - f0[k] + 0.2 * ke for k in range(N) if f[k] > f0[k] + 0.1}; return None, info
    _gem_uhr(r); return _gem_fertig(E, jetzt, out, n, lad, dict(r, kalt=kh)), info


def _gem_fertig(E, jetzt, out, n, lad, r):
    """-> der Plan n (aus dem Kern) mit allen Feldern, die plane() und optimiere() daneben setzen. Kommt plane() mit diesen Laeufen auf dieselben Feuer, ist es sein Plan; sonst werden Holz, Netz der
    Waermepumpe und Urlaub aus n neu gebildet, und nur was nicht an Laeufen und Feuern haengt, gilt wie heute."""
    x = plane(E, jetzt, wunsch=list(n['R']['wp_an'])) if paar(E, 'plan')['im_kern'] else None
    if x is not None and x['R']['wp_an'] == n['R']['wp_an'] and sorted(x.get('_holz_q') or ()) == sorted(lad) and max(abs(a - b) for a, b in zip(x['R']['puffer'], n['R']['puffer'])) < 0.05 and not pruefe(E, x) and not _gem_kaelter(gem_kalt(E, x), gem_kalt(E, n)) and not (r.get('kalt') and _gem_kaelter(gem_kalt(E, x), r['kalt'])) and bewerte(E, x)[0] <= bewerte(E, dict(n, holz_ladung={'ladungen': list(lad)}))[0] + 0.005: n = x
    else: n = _gem_felder(E, out, n, lad, r)
    for k in ('opt', 'peak'):
        if k in out: n[k] = dict(out[k]) if isinstance(out[k], dict) else out[k]
    h = out.get('holz_ladung') or {}; m = h.get('ohne_feuer') or {}   # HOLZ_KAM_NICHT_V1: die Ansage und der Merkzettel gehen mit
    if not m.get('bis') and min(lad or [N]) > 0: m = {k: v for k, v in m.items() if k == 'mal'}   # ruft dieser Plan das Holz erst spaeter, bleibt noch kein Feuer aus
    for k in ('ohne_feuer', 'spaeter_seit'): n['holz_ladung'].pop(k, None)
    if h.get('spaeter_seit') and r['ansage'] in lad: n['holz_ladung']['spaeter_seit'] = h['spaeter_seit']   # HOLZ_HALTEN_V1: die Uhr der Ansage laeuft weiter
    if m: holz_ansage(n, out, m)
    if n['R']['wp_an'][0] == out['R']['wp_an'][0]: n['R']['grund_wp'][0] = out['R']['grund_wp'][0]   # der Grund von heute gilt auch hier
    for k in r['peak']:   # und worauf sie wartet
        if not n['R']['wp_an'][k] and str(n['R']['grund_wp'][k]).startswith('Optimierer:') and str(out['R']['grund_wp'][k]).startswith('Peak:'): n['R']['grund_wp'][k] = out['R']['grund_wp'][k]
    return n


def _gem_felder(E, out, n, lad, r):
    for k in ('netz_bis', '_netz_ab', '_netz_abw', '_netz_sperre', '_plane_endet', 'hk_aus'):
        if k in out: n[k] = out[k]
    if out.get('urlaub') is not None:
        n['urlaub'] = urlaub_info(n, *r['urlaub_mit']) if r['urlaub_mit'] and out['urlaub'].get('aktiv') else dict(out['urlaub'])
    q = n['q']; h = dict(out.get('holz_ladung') or {}); hh = n.get('holz_haus_kwh') or 0.0; netto = n['holz_kwh'] - hh
    h.update(ladungen=[q[j].strftime('%d.%m. %H:%M') for j in sorted(lad)], kwh=round(n['holz_kwh'], 1), grund=('%d Ladung(en)' % len(lad)) if lad else (h.get('grund') or '')[:80] if n.get('_luecke_i') is not None or not _gem_holz(E, out) else 'keine Luecke nach der Ueberbrueckung')   # solange eine Luecke bleibt, bleibt auch ihr Grund stehen
    if HOLZ_BRUTTO:
        h['netto_kwh'] = round(netto, 1); h['haus_kwh'] = round(hh, 1)
        if lad: h['grund'] = ('%d Ladung%s ~%.0f kWh (%.0f in den Puffer, %.0f fuers Haus)' % (len(lad), '' if len(lad) == 1 else 'en', n['holz_kwh'], netto, hh))[:80]
    if not lad: h.pop('ww', None)
    if n.get('ww') is not None and 'holz' in (out.get('ww') or {}): n['ww']['holz'] = bool(out['ww']['holz'] and lad)
    n['holz_ladung'] = h; n['_holz_q'] = sorted(lad)
    if '_lad' in out: n['_lad'] = sorted(lad)
    w0 = out.get('wp_netz')
    if w0 is not None:
        bis = out.get('netz_bis'); nw = '' if w0.get('reicht', True) or n.get('_luecke_i') is None else 'Luecke ab %s: %s' % (q[n['_luecke_i']].strftime('%d.%m. %H:%M'), 'die WP schafft es nicht allein')
        n['wp_netz'] = netz_info(n, bis is not None, bis, w0.get('grund') or '', nw); n['wp_netz'].update({k: w0[k] for k in ('preis', 'selbst', 'holz_billiger') if k in w0})
    return n


def gem_horizont(E, out, tage=7, grob_h=3):
    """-> (dt_h, [(PV kWh, Last ohne Waermepumpe kWh, Preis ct) je Schritt hinter dem Plan]): die zwei Tage des Plans in Vierteln, danach grob_h Stunden je Schritt, soweit Prognose da ist."""
    W = _gem_wochenreihe(E, dict(out, R=dict(out['R'], wp_el=[0.0] * N)), (out.get('jetzt') or out['q'][0]) + dt.timedelta(days=tage)); z = []; dts = []
    for i in range(0, len(W), grob_h):
        g = W[i:i + grob_h]; d = sum(x[0] for x in g); dts.append(d); z.append((sum(x[1] for x in g), sum(x[2] for x in g), sum(x[3] * x[0] for x in g) / d))
    return [DT_H] * N + dts, z


def gem_haus(E, out, w, dt_h, dahinter):
    """-> die Aufgabe fuer basis.gemeinsam.loese aus den Bausteinen w (gem_waerme) und dem Strom des Hauses: Haushalt und Auto wie im Plan, der Hausakku traegt, was die Sonne nicht traegt. Laden aus
    dem Netz, Halten und der Zusatzakku kommen danach (gem_strom, vt_12); hier zaehlt der Akku nur, weil Waermepumpe und Haushalt sich ihn teilen."""
    R = out['R']; pr = [float(x) for x in out['preis']]; ei = out.get('einsp'); fest = P['einspeisung_eur'] * 100.0; ak = E.get('anschluss_last_kw', E.get('anschluss_kw')); K = len(dt_h)
    last = [R['haushalt'][k] + R['auto'][k] + w['last_kwh'][k] for k in range(N)] + [x[1] + y for x, y in zip(dahinter, w['last_kwh'][N:])]; pv = list(R['pv']) + [x[0] for x in dahinter]
    s = {'preis_ct': pr + [x[2] for x in dahinter], 'einspeisung_ct': ([fest] * N if ei is None else [x * 100.0 for x in ei['v']]) + [fest] * (K - N), 'pv_kwh': pv, 'last_kwh': last}
    if ei is not None and ei['gq'] != float('inf'): s['einspeise_max_kw'] = ei['gq'] / DT_H
    if ak is not None:
        from basis import anschluss as _an
        ak = _an.plan_kw(ak); heute = list(R['wp_el']) + [0.0] * (K - N); s['netz_max_kw'] = [max(ak, (l_ + h_ - p_) / d) + 1e-6 for l_, p_, h_, d in zip(last, pv, heute, dt_h)]   # mehr nur, wo es der Plan von heute schon braucht
    h = {'dt_h': dt_h, 'strom': s, **{k: w[k] for k in ('waermespeicher', 'erzeuger', 'feuer', 'heizstab')}}
    if 'hausakku' not in (E.get('dinge_null') or ()):
        kap = kap_plan(E); jetzt_kwh = kap * float(E['soc_pct']) / 100.0; fl = float(out.get('floor_haus_kwh', out['floor_kwh'])); wert = float(E.get('akku_ende_eur', E['eta'] * (sum(pr) / N) / 100.0)) * 100.0
        h['stromspeicher'] = [{'name': 'hausakku', 'jetzt_kwh': jetzt_kwh, 'min_kwh': fl, 'max_kwh': max(float(out['deckel_kwh']), jetzt_kwh), 'laden_kw': P['akku_p_max_kw'], 'entladen_kw': P['akku_entlade_max_kw'],
                               'eta_laden': float(E['eta']), 'eta_entladen': 1.0, 'verschleiss_ct': 0.0, 'netzladen': False, 'ende_ct': wert}]
    return h


def _gem_stufe(E):
    """-> mit welcher Stufe aus GEM_STUFEN dieser Rechner rechnet; sie steht im Vorplan. Ohne Vorplan 0."""
    a = E.get('vorplan')
    for x in ('gemeinsam', 'waerme'): a = a.get(x) if isinstance(a, dict) else None
    s = a.get('stufe') if isinstance(a, dict) else None
    return min(s, len(GEM_STUFEN) - 1) if isinstance(s, int) and s > 0 else 0


def _gem_stufe_neu(i):
    """-> die Stufe fuer den naechsten Plan: eine kleiner, wenn die Notbremse griff; wieder groesser erst, wenn noch dreimal so viel Zeit waere (jede Stufe rechnet rund doppelt so lang wie die naechste), sonst spraenge sie hin und her. Rein."""
    s = i.get('stufe') or 0
    if str(i.get('grund') or '').startswith(('Zeit:', 'keine Loesung: Time')): return min(s + 1, len(GEM_STUFEN) - 1)
    return s - 1 if s and i.get('zuege') and i.get('zeit_s', GEM_UHR_S) < GEM_UHR_S / 3.0 else s


def gem_waerme_plan(E, out, jetzt=None, stuecke=None, zuege=None):
    """-> (Plan, info): der Plan out (aus optimiere()) mit Waermepumpe, Puffer, Boiler, Holz und Heizstab aus EINER Rechnung ueber sieben Tage, oder (out, info) mit info['grund'], wenn es nicht besser geht.
    Nie kaelter als out, nie teurer nach bewerte(), jede Regel haelt (pruefe). Danach kommen Halten, Netzladen und Zusatzakku wie bisher. Wirft nie."""
    t0 = time.monotonic(); bis = t0 + gem_rest(E, GEM_UHR_S, GEM_AKKU_S); stufe = _gem_stufe(E); s_, z_ = GEM_STUFEN[stufe]; stuecke = s_ if stuecke is None else stuecke; zuege = z_ if zuege is None else zuege; info = {'status': 'WIE_HEUTE', 'grund': '', 'stufe': stufe}
    try:
        from basis import gemeinsam as _g
        if not GEM_RUHE and any(e_.get('ruhe') for e_ in E.get('waermeerzeuger') or ()): info['grund'] = 'die Waermepumpe hat Ruhezeiten, dort gilt der Plan von heute'; return out, info   # GEM_RUHE_V1
        jetzt = jetzt or out['jetzt']; dt_h, z = gem_horizont(E, out); w = gem_waerme(E, out, dt_h, jetzt)
        if not w['erzeuger'] and not w['feuer']: info['grund'] = w['grund'] or 'nichts an der Waerme zu planen'; return out, info
        if w['erzeuger'] and _gem_knapp(out): info['grund'] = 'die Waermepumpe laeuft fast durch, eine Pause holte sie nicht auf'; return out, info
        _gem_uhr({'uhr': bis}); e = _g.loese(gem_haus(E, out, w, dt_h, z), zeit_s=max(0.1, bis - time.monotonic()), luecke_ct=5.0, plan=_gem_plan(E, out, dt_h), fenster={'je_s': GEM_UHR_S, 'arbeit': GEM_ARBEIT, 'stuecke': stuecke})   # fuer weniger als 5 ct je Stueck sucht er nicht weiter: der Kern von heute rundet groeber
        if e['status'] != 'OK': info.update(status='RUECKFALL', grund=e['status']); return out, info
        ruf = dict(w.get('ruf') or gem_ruf(E, jetzt, out), uhr=bis if not e['uhr'] else 0.0); _gem_uhr(ruf)
        p, i = gem_waerme_zurueck(E, jetzt, out, e, dt_h, zuege, ruf); info.update({k: i.get(k) for k in ('kalt', 'kalt_heute', 'abweichung_k', 'zuege', 'grund')}, start_ct=round(e['start_ct'], 1), ct=round(e['ct'], 1), tage=round(sum(dt_h) / 24.0, 1))
        if p is None: return out, info
        a, b = bewerte(E, p)[0], bewerte(E, out)[0]; info.update(eur=a, eur_heute=b)
        g_ = (out.get('opt') or {}).get('gedaechtnis') or {}; schwelle = max(P['opt_min_gewinn_eur'], g_.get('schwelle_eur') or 0.0) if g_.get('alt_eur') is not None else P['opt_min_gewinn_eur']   # GEDAECHTNIS_V1: bei ruhiger Lage wirft ein Cent den Plan nicht um
        if a > b - schwelle: info['grund'] = 'der Plan von heute ist schon so gut'; return out, info
        if isinstance(p.get('opt'), dict) and p['opt'].get('regel_eur') is not None: p['opt'].update(opt_eur=a, gewinn_eur=round(p['opt']['regel_eur'] - a, 2), starts_opt=bewerte(E, p)[1], gemeinsam_eur=round(b - a, 2))
        info['status'] = 'OK'; return p, info
    except _GemUhr as e: info.update(status='RUECKFALL', grund=str(e)); return out, info
    except Exception as e:   # noqa: BLE001 -- im Zweifel der Plan von heute
        info.update(status='RUECKFALL', grund='FEHLER: %s: %s' % (type(e).__name__, e)); return out, info
    finally: info['zeit_s'] = round(time.monotonic() - t0, 2)


def gem_waerme_rufen(E, out):
    """GEMEINSAM_WAERME_V1: der Aufruf in halten_und_laden() -> der Plan mit der Waerme aus einer Rechnung oder out selbst; was dabei herauskam, steht in E['_gem_waerme']. Wirft nie."""
    E.pop('_gem_waerme', None)
    if not (GEMEINSAM and GEMEINSAM_WAERME) or E.get('_wp_wunsch') or E.get('_waermeplan'): return out   # WAERMEPLANER_V1 (vt_17) hat sie schon geplant; nachgerechnet wird mit der Waermepumpe von damals (basis/mitapp.py), wie in _gem_suche (vt_14)
    p, info = gem_waerme_plan(E, out); E['_gem_waerme'] = info
    return p


def gem_waerme_melden(E, o):
    """WAERME_MELDEN_V1: was die Rechnung der Waerme ergab, steht als o['gemeinsam']['waerme'] neben dem der Akkus (Leser: Seite und Systemcheck), sonst fiele sie still aus. RUECKFALL traegt wie dort
    grund (fuer den Menschen), technik und seit; WIE_HEUTE heisst: es ging nicht besser, das ist kein Fehler. Wirft nie."""
    try:
        i = E.get('_gem_waerme')
        if not isinstance(i, dict): return
        g = dict(o.get('gemeinsam') or {'status': 'AUS'}); st = iso(o['jetzt']) if o.get('jetzt') else None; w = {'status': i['status'], 'grund': i.get('grund') or None, 'stand': st, 'zeit_s': i.get('zeit_s')}
        if _gem_stufe_neu(i): w['stufe'] = _gem_stufe_neu(i)
        if i['status'] == 'RUECKFALL':
            t = str(i.get('grund') or ''); w.update(technik=t[:200], grund=next((t_ for a_, t_ in GEM_GRUND if t.startswith(a_)), 'die Rechnung meldet einen Fehler'))
            a = E.get('vorplan')
            for x in ('gemeinsam', 'waerme'): a = a.get(x) if isinstance(a, dict) else None
            a = a if isinstance(a, dict) else {}; w['seit'] = (a.get('seit') if a.get('status') == 'RUECKFALL' and a.get('grund') == w['grund'] else None) or st
        g['waerme'] = w; o['gemeinsam'] = g
    except Exception:   # noqa: BLE001 -- eine Meldung kostet nie den Plan
        pass
