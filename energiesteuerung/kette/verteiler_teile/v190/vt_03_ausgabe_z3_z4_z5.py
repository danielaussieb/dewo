# vt_03_ausgabe_z3_z4_z5 -- Teil des Verteilers v64 (TEILER_V1, UMBAU_PLAN S5). Laeuft im Namensraum von ~/verteiler.py (exec in dessen globals),
# in der Reihenfolge der Liste _VT_TEILE dort. Nicht einzeln importieren; Schalter stehen in ~/verteiler.py.

# ---------------- Regelpruefer (die harten Regeln, nach dem Lauf) ----------------
def pruefe(E, out):
    R = out['R']; v = []
    pfl = set(out.get('pflicht') or ()); nb = out.get('netz_bis')   # NETZ_WP_V1: Netz bei laufender WP nur im Pflicht-Viertel vor der Frist, der Akku haelt dort
    if pfl and nb is None: v.append('Pflicht-Viertel ohne aktives Datum (Holz aus bis)')
    _wn_p = R.get('wp_netz'); _duld = 5.0 if E.get('puffer_max_kwh') is None else max(5.0, 1.5 * paar(E, 'plan')['pth_kw'] * DT_H)   # PUFFER_LITER_V1 (V156): ein Lauf aus Sonne und Akku darf in ein Pflicht-Viertel reichen (der Akku haelt nur, wo Netz fliesst); in einem kleinen Puffer schiesst das letzte Viertel einer grossen Waermepumpe weiter ueber die Decke, und Holz oder Sonne im selben Viertel sind kein Fehler der Waermepumpe
    _fremdw = (lambda i_: 0.0) if E.get('puffer_max_kwh') is None else (lambda i_: R['holz'][i_] + R['solar'][i_])
    _abw = set(out.get('_akku_wp') or ())   # AKKU_NEBEN_WP_V1: in diesen Vierteln darf der Akku neben der Waermepumpe liefern und in einem billigen Viertel auch halten
    _ak, _nl = E.get('anschluss_kw'), R.get('netzladen')   # ANSCHLUSS_V1
    _wwl = out.get('_ww_lauf') or ()   # WW_DIREKT_V1: hier laeuft sie fuer den Boiler, wie voll der Puffer ist, zaehlt dann nicht
    for i in range(N):
        if _ak is not None and _nl and _nl[i] > 1e-6 and R['netz'][i] > _ak * DT_H + 1e-6: v.append('Netzladen ueber der Grenze am Hausanschluss (%.2f kWh) um %s' % (R['netz'][i], iso(out['q'][i])))
        if R['wp_an'][i] and R['netz'][i] > 1e-6 and i not in pfl: v.append('Netz %.2f kWh bei WP an um %s' % (R['netz'][i], iso(out['q'][i])))
        if i in pfl and i not in _abw and R['wp_an'][i] and R['akku_aus'][i] > 1e-9 and (_wn_p is None or _wn_p[i] > 1e-9): v.append('Akku entlaedt %.2f kWh im Pflicht-Viertel um %s' % (R['akku_aus'][i], iso(out['q'][i])))
        if i in pfl and nb is not None and out['q'][i] + dt.timedelta(minutes=15) > nb: v.append('Pflicht-Viertel nach der Frist um %s' % iso(out['q'][i]))
        if i in pfl and out.get('_netz_sperre') and out['_netz_sperre'][0] <= i < out['_netz_sperre'][1]: v.append('Pflicht-Viertel vor dem Absenken (Urlaub ab) um %s' % iso(out['q'][i]))   # URLAUB_V1
        _fh = out.get('floor_haus_kwh', out['floor_kwh'])   # V19: der Haushalt bis zur harten Grenze, die WP nie unter ihre Untergrenze
        if out.get('_soc_ohne_nl'): _fh = min(_fh, out['_soc_ohne_nl'][i])   # NETZLADEN_UNTEN_V1: steht der Akku schon ohne Netzladung unter der Grenze, darf heraus, was eigens dafuer geladen wurde, nie mehr. Vorher galt der ganze Plan als Regelbruch, und der Akku bekam keinen Auftrag
        if R['soc'][i] < _fh - 1e-6 and R['akku_aus'][i] > 0: v.append('SoC %.2f unter Floor %.2f um %s' % (R['soc'][i], _fh, iso(out['q'][i])))
        _wf = (out.get('wp_floor_q') or [out['floor_kwh']] * N)[i]   # V30: jetzt die Live-, spaeter die statische Untergrenze
        if R['wp_akku'][i] > 1e-9 and R['soc'][i] < (_wf if i not in _abw else _fh) - 1e-6: v.append('WP aus dem Akku unter der WP-Untergrenze %.2f (SoC %.2f) um %s' % (_wf, R['soc'][i], iso(out['q'][i])))
        if R['soc'][i] > out['deckel_kwh'] + 1e-6 and R['akku_ein'][i] > 1e-9: v.append('SoC %.2f ueber Deckel %.2f um %s' % (R['soc'][i], out['deckel_kwh'], iso(out['q'][i])))   # UEBER_ZIEL_V1: nur wer dort laedt; steht er schon darueber (ein Prozent zu viel, Ziel gesenkt), ist das kein Fehler des Plans
        if R['wp_an'][i] and R['puffer'][i] - (out['_heiss'][i + 1] if out.get('_heiss') else 0.0) - _fremdw(i) > out['decke'] + _duld and not out.get('_konto') and i not in _wwl: v.append('WP an bei Puffer %.1f > Decke %.1f um %s' % (R['puffer'][i], out['decke'], iso(out['q'][i])))
    return v

# ZEITEN_PRUEFEN_V1 (24.12.2026): pruefe() sah nie nach, ob der Plan Mindestlauf, Pause und Ruhezeit der Waermepumpe und die Lade- und Entladeleistung des Hausakkus einhaelt. Die Geraete halten sie
# selbst ein; ein Plan, der sie verletzt, laeuft also anders ab als gerechnet. Darum kein Regelbruch (der verwirft den ganzen Plan), sondern ein Hinweis im Status, und eine gemeinsame Rechnung
# (vt_12 bis vt_15), die mehr davon hat als der bisherige Weg, gilt nicht. Gemessen am Tag des Baus: 293 Plaene aus Mitschnitten und 144 an Zufallshaeusern, kein Fund.
ZEITEN_PRUEFEN = True   # Rueckweg: False
ZEITEN_ENDE = ('Puffer an der Decke', 'Warmwasser warm genug', 'Ruhezeit bis', 'Aufnahme nicht ohne Netz deckbar', 'kein Waermebedarf', 'Auto laedt aus dem Netz')   # davon endet ein Lauf auch vor dem Mindestlauf: voll, eine Regel des Hauses, oder sie duerfte nur mit Netzstrom weiter


def pruefe_zeiten(E, out):
    """ZEITEN_PRUEFEN_V1 -> Liste der Verstoesse gegen Akkuleistung, Ruhezeit, Mindestlauf und Pause im fertigen Plan. Eine Pause, die beim Planbeginn schon laeuft, zaehlt nicht (der Plan kennt sie nicht,
    das Geraet wartet sie ab). Rein, wirft nie."""
    if not ZEITEN_PRUEFEN: return []
    try:
        R = out['R']; q = out['q']; v = []; um = lambda k: iso(q[k])
        for r_, g_, t_ in (('akku_ein', P['akku_p_max_kw'], 'laedt'), ('akku_aus', P['akku_entlade_max_kw'], 'entlaedt')):
            k = max(range(N), key=lambda i: R[r_][i])
            if R[r_][k] > g_ * DT_H + 1e-3: v.append('Akku %s mit %.1f kW, er kann %.1f (um %s)' % (t_, R[r_][k] / DT_H, g_, um(k)))
        an = R['wp_an']; pp = paar(E, 'plan') if any(an) else None
        if pp is None or not pp['im_kern']: return v
        mn, mp = pp['min_lauf_viertel'], pp['min_pause_viertel']; ru = ruhe_viertel(pp['ruhe'], q); lief = bool(E.get('sg4') and E.get('verdichter'))
        k = next((i for i in range(N) if ru is not None and ru[i] and an[i]), None)
        if k is not None: v.append('Waermepumpe laeuft in der Ruhezeit um %s' % um(k))
        aus = None; k = 0
        while k < N:
            if not an[k]: k += 1; continue
            b = next((i for i in range(k, N) if not an[i]), N); vor = 0
            if k == 0 and lief: vor = mn if E.get('sg4_seit') is None else max(0, int((out['jetzt'] - E['sg4_seit']).total_seconds() // 900))
            if b < N and b - k + vor < mn and not str(R['grund_wp'][b]).startswith(ZEITEN_ENDE): v.append('Lauf der Waermepumpe nur %d statt %d min ab %s (%s)' % ((b - k + vor) * 15, mn * 15, um(k), str(R['grund_wp'][b])[:40]))
            if aus is not None and k - aus < mp: v.append('Pause der Waermepumpe nur %d statt %d min vor %s' % ((k - aus) * 15, mp * 15, um(k)))
            aus = k = b
        return v
    except Exception as e:   # noqa: BLE001 -- die Pruefung haelt nie den Plan auf
        return ['Pruefung der Zeiten FEHLER: %s: %s' % (type(e).__name__, str(e)[:60])]


# ---------------- Tageszahlen + Gruende ----------------
def tageszahlen(out):
    q = out['q']; R = out['R']; tage = {}
    for i, t in enumerate(q):
        d = t.date().isoformat(); z = tage.setdefault(d, {k: 0.0 for k in ('pv', 'haushalt', 'netz', 'akku_ein', 'wp_el', 'wp_th', 'ohm', 'export', 'holz', 'solar', 'bedarf')})
        for k in z: z[k] += R[k][i]
    for d, z in tage.items():
        for k in z: z[k] = round(z[k], 2)
        z['netz_eur'] = round(sum(R['netz'][i] * out['preis'][i] / 100.0 for i, t in enumerate(q) if t.date().isoformat() == d), 2)
        if out.get('pv_roh_q') is not None:   # PV_FAKTOR_V1: pv = die realistische Plan-PV, pv_roh = 'laut Prognose' (Popup)
            z['pv_roh'] = round(sum(out['pv_roh_q'][i] for i, t in enumerate(q) if t.date().isoformat() == d), 2)
    return tage

SIGNAL_TEXT = {0: 'Sommer \u2013 keine W\u00e4rme n\u00f6tig', 1: 'Heizsaison, gedeckt \u2013 nur Komfort',
               2: 'Vorladen sinnvoll \u2013 Holz in 48 h absehbar', 3: 'Akut \u2013 Holz heute n\u00f6tig'}

def waerme_fehlt_ab(E, out):
    """FEHLT_OHNE_HOLZ_V1: Haus mit Puffer, ohne Holzkessel: ab wann der Puffer laenger unter seiner Grenze liegt, als das Haus ueberbruecken darf (holz_bruecke_max_h), und dann mehr als 1 K fehlt
    -> Zeit oder None. Nicht im Absenken (Urlaub, dort ist es gewollt kuehl) und nicht, wo eine Therme einspringt (NACHGEHEIZT_V1). Zu kaltes Duschwasser im Boiler zaehlt nicht. Hoechstens eine Stunde
    dazwischen warm: dieselbe Strecke, wenn wenigstens die Haelfte der Zeit kalt ist (ein kleiner Puffer, in dem die Waermepumpe taktet, ist versorgt). Es zaehlen nur die kalten Viertel. Rein."""
    _nu = E.get('dinge_null') or ()
    if 'holzkessel' not in _nu or 'puffer' in _nu or 'puffer' in (E.get('nachgeheizt') or {}) or haus_ruht(E): return None
    f_ = out.get('_fehlt') or [max(0.0, a_ - b_) for a_, b_ in zip(out['kmin_q'], out['R']['puffer'])]; u_ = out.get('_urlaub_k') or {}; ab_ = zu_ = None; n_ = 0
    for k in range(N):
        if (u_.get('aq') or 0) <= k < (u_.get('vq') or 0): ab_ = None; continue
        if f_[k] <= 1e-9: continue
        if ab_ is None or k - zu_ > 5: ab_ = k; n_ = 0
        zu_ = k; n_ += 1
        if n_ * DT_H > stell(E, 'holz_bruecke_max_h') and 2 * n_ >= k + 1 - ab_ and f_[k] > P['holz_kwh_je_k']: return out['q'][ab_]
    return None

def plan_spiegel(E, out):
    """PLAN_SPIEGEL_V1 (Betreiber 13.10.: "sowas konstant ueberall aus gleicher quelle ... nicht irgendwo neu gerechnet"):
    -> {'grundlast_plan', 'waerme_morgen', 'waerme_signal'} aus dem Plan. Wirft nie; Fehler -> plan_spiegel_status.
    grundlast_plan: der Haushalt, mit dem der Plan rechnet (Kern-Lastprofil + erwartete Geraete, ohne WP/Heizstab/Bad/Auto).
    waerme_morgen: Bedarf, WP-, Solar-, Holz-Waerme des Plans fuer morgen; Puffer um 00:00 ueber der Kreis-Untergrenze.
    waerme_signal: 0 kein Heizbedarf . 1 gedeckt . 2 Holz im Horizont (48 h) . 3 Holz heute -- aus dem Holz-Plan."""
    try:
        q = out['q']; R = out['R']; j = out['jetzt']; tz = tageszahlen(out)
        morgen = (j + dt.timedelta(days=1)).date().isoformat()
        h24 = sum(R['haushalt'][:96])
        gl = {'mittel24_w': int(round(h24 * 1000.0 / 24.0)), 'jetzt_w': int(round(R['haushalt'][0] / DT_H * 1000.0)), 'h24_kwh': round(h24, 2),
              'morgen_kwh': (tz.get(morgen) or {}).get('haushalt'), 'quelle': 'Plan: Kern-Lastprofil + erwartete Ger\u00e4te'}
        i0 = next((i for i, t in enumerate(q) if t.date().isoformat() == morgen), None)
        zm = tz.get(morgen) or {}
        wm = {'bedarf_kwh': zm.get('bedarf'), 'wp_kwh': zm.get('wp_th'), 'solar_kwh': zm.get('solar'), 'holz_kwh': zm.get('holz'),
              'puffer_kwh': round(max(0.0, R['puffer'][i0] - out['kmin_q'][i0]), 1) if i0 is not None else None,
              'puffer_roh_kwh': round(R['puffer'][i0], 1) if i0 is not None else None}
        heiz = not haus_ruht(E) or (out.get('_kmin_ww') is not None and (out.get('holz_kwh') or 0) > 0.05)   # WW_AUS_PUFFER_V1 (V156): im Sommer heizt das Holz den Puffer fuers Duschwasser
        holz_heute = bool(out.get('holz_ab')) and out['holz_ab'].date() == j.date()
        st_ = 0 if not heiz else (3 if holz_heute else (2 if (out.get('holz_kwh') or 0) > 0.05 else 1))
        kalt_ = waerme_fehlt_ab(E, out)   # FEHLT_OHNE_HOLZ_V1: ohne Kessel gibt es keine Ladung, an der man es saehe -- vorher 'gedeckt'
        if kalt_ is not None: st_ = 3 if kalt_.date() == j.date() else 2
        # WP_PEL_V1 (13.10.2026): P_el der WP beim ISG-Fuehler jetzt, aus derselben Kennlinie wie der Plan (wp_pel_kw)
        pel = int(round(wp_pel_kw(float(E['isg_unten_c'])) * 1000.0)) if E.get('isg_unten_c') is not None else None
        _st = SIGNAL_TEXT[st_] if not ('puffer' in (E.get('dinge_null') or ()) and st_ == 0) else 'Heizung regelt sich selbst' if E.get('direkt') else 'keine Heizung im Plan'   # GRUND_OHNE_GERAET_V1 (V156): ohne Puffer weiss der Plan nichts vom Sommer
        if kalt_ is not None: _st = 'ab %s fehlt W\u00e4rme' % kalt_.strftime('%d.%m. %H:%M')   # FEHLT_OHNE_HOLZ_V1
        if E.get('waerme_weg'): _st = 'Werte der Heizung fehlen'; wm = dict.fromkeys(wm); pel = None   # WAERME_WEG_V1
        return {'grundlast_plan': gl, 'waerme_morgen': wm, 'waerme_signal': {'stufe': st_, 'text': _st,
                'holz_kwh_48h': round(out.get('holz_kwh') or 0.0, 1)}, 'wp_p_el_w': pel, 'plan_spiegel_status': 'OK'}
    except Exception as e:
        return {'plan_spiegel_status': ('FEHLER: %s' % e)[:160]}

def lau_text(l_):
    """WW_LAU_V1 (V156): das Duschwasser am Puffer wird nie warm genug -- warum, in einem Satz. Rein."""
    return '%szum Duschen zu kalt: h\u00f6chstens %.0f \u00b0C, denn %s' % ('ohne Sonne ' if l_.get('sonne') else '', l_['bis_c'], ('die W\u00e4rmepumpe l\u00e4dt den Puffer nur bis %.0f \u00b0C' if l_['von'] == 'wp' else 'der Puffer wird h\u00f6chstens %.0f \u00b0C warm') % l_['quelle_c'])

def wp_wartet(E, out):
    """WP_WARTET_V1 (V168, Paket 53) -> der Grund, warum die Waermepumpe jetzt steht, wenn sie Netzstrom nehmen darf und ihr naechster Lauf ein Pflicht-Lauf ist (aus dem Netz, oder der Akku deckt ihn): Der Vorrat reicht bis dahin.
    Sonst None (der Grund aus dem Plan). Vorher stand dort 'kein PV-Ueberschuss', obwohl sie im Viertel davor aus dem Netz lief (300 l, 22.12.2026 02:05). Fehlt bis zu diesem Lauf Waerme (auch im Urlaub: der
    Puffer liegt mehr als 1 K unter der Heizgrenze, lange bevor er leer ist), brennt vorher Holz, ist das Duschwasser vorher zu kalt (wie im Satz zum Warmwasser: out['ww']['unter'], im Urlaub zaehlt ein Boiler an der Waermepumpe nicht) oder kommt erst der Akku, bleibt der alte Grund. Rein, wirft nie."""
    try:
        R = out['R']; k = next(k_ for k_ in range(N) if R['wp_an'][k_]); g = R['grund_wp'][0]
        if not unten_netto(E) or R['wp_netz'][k] <= 1e-6 and ' aus dem Akku (Netz ' not in R['grund_wp'][k] or sum(R['defizit'][:k]) > 0.05 or not g.startswith(('kein Ueberschuss', 'Ueberschuss ')) or ' . erst ' in g: return None
        if max((out.get('_fehlt') or [a_ - b_ for a_, b_ in zip(out['kmin_q'], R['puffer'])])[:k]) > P['holz_kwh_je_k'] or sum(R['holz'][:k]) > 0.05: return None
        ww_ = (out.get('ww') or {}).get('unter')
        if ww_ is not None and ww_ < out['q'][k]: return None
        return 'Warmwasser reicht noch' if out.get('ww_sommer') or R['grund_wp'][k].startswith('Warmwasser') else 'Puffer reicht noch'
    except Exception: return None


def gruende(E, out):
    R = out['R']; q = out['q']; g = {}
    i = 0
    if R['wp_an'][0]:
        ende = next((q[j] for j in range(1, N) if not R['wp_an'][j]), None)
        g['wp'] = 'laeuft: %s -- bis %s' % (R['grund_wp'][0], ende.strftime('%H:%M') if ende else 'Horizontende')
    else:
        g['wp'] = 'steht: %s' % (wp_wartet(E, out) or R['grund_wp'][0])
        if out['start_um']: g['wp'] += ' -- naechster Lauf ab %s' % out['start_um'].strftime('%d.%m. %H:%M')
        elif unten_netto(E):   # GRUND_SONNE_V1 (V156): kein Lauf im ganzen Plan, obwohl Sonne uebrig bleibt -- der Grund von dort (vorher 'kein Ueberschuss', nachts richtig, fuer die zwei Sonnentage falsch)
            k_ = max(range(N), key=lambda x_: R['export'][x_] + R['akku_ein'][x_])
            if R['export'][k_] > 0.05 and R['grund_wp'][k_] != R['grund_wp'][0]: g['wp'] += ' -- am %s auch nicht: %s' % (q[k_].strftime('%d.%m. %H:%M'), klartext(R['grund_wp'][k_]))
    if R['akku_ein'][0] > 0: g['akku'] = 'laedt %.1f kW (bis %s)' % (R['akku_ein'][0] / DT_H, 'Floor' if R['soc'][0] <= out['floor_kwh'] + 0.05 else 'Deckel %.0f %%' % E['deckel_pct'])
    elif R['akku_aus'][0] > 0: g['akku'] = 'entlaedt %.1f kW fuer %s' % (R['akku_aus'][0] / DT_H, 'WP (Tier 2)' if R['wp_an'][0] else ('Haushalt und Auto' if (out.get('auto0') or [0.0, 0.0, 0.0])[1] > 1e-9 else 'Haushalt'))   # V15
    else: g['akku'] = 'haelt %.1f kWh (Floor %.1f, Deckel %.1f)' % (R['soc'][0], out['floor_kwh'], out['deckel_kwh'])
    _hsg = E['hs_grenze_c'] if E.get('hs_grenze_c') is not None else P['ohm_grenze_c']   # HEIZSTAB_GRENZE_V1
    g['warmwasser'] = ('Ohmpilot nimmt %.1f kW' % (R['ohm'][0] / DT_H)) if R['ohm'][0] > 0 else ('WW %.0f C >= %.0f: Ohmpilot aus' % (E['ww_c'], _hsg) if E['ww_c'] >= _hsg else 'kein Rest-Export fuer den Ohmpilot')
    if E.get('ww_ersatz'): g['warmwasser'] = 'WW-Fuehler unlesbar: WW voll angenommen'   # EINGANG_LETZT_V1: nicht 'WW 52 C' behaupten
    _wwh = (out.get('ww') or {}); _wwh = (_wwh.get('holz_um') or _wwh['unter']) if _wwh.get('holz') else None   # WW_WIRKT_V1 (V151): das Warmwasser braucht Holz ab
    if out['holz_ab']:
        g['holz'] = 'noetig ab %s, ~%.0f kWh bis Horizontende' % (out['holz_ab'].strftime('%d.%m. %H:%M'), out['holz_kwh'])
        if (out.get('holz_haus_kwh') or 0.0) > 0.05:   # HOLZ_BRUTTO_V1 (Schalter aus: der Text wie V70)
            g['holz'] += ' (%.0f in den Puffer, %.0f fuers Haus)' % (out['holz_kwh'] - out['holz_haus_kwh'], out['holz_haus_kwh'])
        if holz_zwei(E, out): g['holz'] += '; zwei F\u00fcllungen nacheinander'   # HOLZ_ZWEI_V1
        import re as _re
        _hl = _re.match(r'Luecke ab (\d\d\.\d\d\. \d\d:\d\d), aber schon (\d+) Ladungen', str((out.get('holz_ladung') or {}).get('grund') or '')) if unten_netto(E) else None   # HOLZ_LADUNG_KLEIN_V1 (V156): vorher stand der Mangel nur im Attribut holz_ladung
        if _hl: g['holz'] += '; ab %s fehlt trotz %s Ladungen W\u00e4rme' % (_hl.group(1), _hl.group(2))
        if (out.get('holz_ladung') or {}).get('ww'): g['holz'] += '; f\u00fcrs Warmwasser'   # WW_AUS_PUFFER_V1 (V156): am Puffer ruft das Duschwasser das Holz
        elif _wwh is not None and _wwh < out['holz_ab']: g['holz'] += '; fuers Warmwasser schon ab %s' % _wwh.strftime('%d.%m. %H:%M')   # WW_WIRKT_V1
        if ((out.get('holz_ladung') or {}).get('ohne_feuer') or {}).get('bis'): g['holz'] += '; solange kein Feuer erkannt ist, heizt die W\u00e4rmepumpe weiter'   # HOLZ_KAM_NICHT_V1
    elif _wwh is not None:   # WW_WIRKT_V1: der Puffer reicht, das Warmwasser nicht
        g['holz'] = 'noetig ab %s fuer das Warmwasser (unter %.0f C)' % (_wwh.strftime('%d.%m. %H:%M'), out['ww']['min_c'])
    else:
        _hg = out.get('holz_grenze') or {}; _lo = _hg.get('min_kwh', P['kreis_min_kwh']); _hi = _hg.get('max_kwh', P['kreis_min_kwh'])   # HOLZ_D_V1
        g['holz'] = 'nicht noetig bis %s (Puffer bleibt ueber der Holz-Grenze %s kWh)' % (q[-1].strftime('%d.%m. %H:%M'), ('%.0f' % _lo) if _hi - _lo < 0.5 else '%.0f-%.0f' % (_lo, _hi))
    exp48 = sum(R['export']); g['export'] = '%.1f kWh geplant -- PV ohne Platz' % exp48 if exp48 > 0.05 else 'kein Export geplant'
    g['netz'] = '%.1f kWh geplant, %.2f EUR' % (sum(R['netz']), sum(R['netz'][i] * out['preis'][i] / 100.0 for i in range(N)))
    # GRUND_OHNE_GERAET_V1 (V156): was es an diesem Standort nicht gibt, hat keinen Grund -- vorher 'kein Waermebedarf (Sommer)' ohne Waermepumpe, 'Heizstab aus' ohne Heizstab (wie 'kein Auto' in z5_felder)
    _nu = E.get('dinge_null') or (); _wwd = out.get('ww') or {}
    _ga = (E.get('wp_angehalten') or {}).get('geraet') is True   # WP_GERAET_AUS_V1 (V166)
    if E.get('direkt'): g['wp'] = 'k\u00fchlt gerade' if E.get('wp_kuehlt') else 'heizt das Haus direkt, nach ihrer eigenen Regelung' if not _ga else E['wp_angehalten']['text']
    elif 'waermepumpe' in _nu: g['wp'] = 'keine W\u00e4rmepumpe'
    if 'hausakku' in _nu: g['akku'] = 'kein Akku' if not E.get('akku_blind') else AKKU_BLIND_KURZ   # AKKU_BLIND_V1
    if ('heizstab' in _nu and not E.get('ww_ersatz')) or E.get('ww_geschaetzt') or E.get('ww_gerechnet'):
        g['warmwasser'] = ('ohne F\u00fchler gerechnet: ' if E.get('ww_gerechnet') else '' if not E.get('ww_geschaetzt') else 'aus dem Puffer gesch\u00e4tzt: ') + ('kein Warmwasser im Plan' if not _wwd else 'warm genug bis zum Ende des Plans' if _wwd.get('unter') is None else 'reicht etwa bis %s (unter %.0f \u00b0C)' % (_wwd['unter'].strftime('%d.%m. %H:%M'), _wwd['min_c']))
    if _wwd.get('lau'): g['warmwasser'] = lau_text(_wwd['lau'])   # WW_LAU_V1
    if 'holzkessel' in _nu: g['holz'] = 'kein Holzkessel' if not out['holz_ab'] or 'puffer' in _nu else 'kein Holzkessel \u2013 ab %s fehlt W\u00e4rme' % out['holz_ab'].strftime('%d.%m. %H:%M')
    _ka = waerme_fehlt_ab(E, out) if not out['holz_ab'] else None   # FEHLT_OHNE_HOLZ_V1
    if _ka is not None: g['holz'] = 'kein Holzkessel \u2013 ab %s fehlt W\u00e4rme' % _ka.strftime('%d.%m. %H:%M')
    for _p, _k in (('waermepumpe', 'wp'), ('puffer', 'holz'), ('holzkessel', 'holz')):   # WAERME_WEG_V1: sie ist da, nur ihre Werte fehlen
        if _p in (E.get('waerme_weg_plaetze') or ()): g[_k] = WAERME_WEG_KURZ
    if 'puffer' in _nu and exp48 > 0.05: g['export'] = '%.1f kWh geplant \u2013 PV-\u00dcberschuss' % exp48
    return g

def platz_zahlen(out, mit_wp=True):
    """Platz ohne PV: Decke - Puffer am Ende des letzten PV-Viertels je Tag. PV ohne Platz: Export je Tag."""
    q = out['q']; R = out['R']; z = {}
    for i, t in enumerate(q):
        d = t.date().isoformat(); e = z.setdefault(d, {'platz_ohne_pv': None, 'pv_ohne_platz': 0.0, 'letztes_pv': None})
        e['pv_ohne_platz'] += R['export'][i]
        if R['pv'][i] > 0.01: e['letztes_pv'] = i
    for d, e in z.items():
        if e['letztes_pv'] is not None: e['platz_ohne_pv'] = round(max(0.0, out['decke'] - R['puffer'][e['letztes_pv']]), 1)
        e['pv_ohne_platz'] = round(e['pv_ohne_platz'], 1); e.pop('letztes_pv')
        if mit_wp and (e['platz_ohne_pv'] or 0) > 2 and e['pv_ohne_platz'] > 2:   # KLEINES_53_V1: die drei Regeln im Hinweis sind die der Waermepumpe
            e['hinweis'] = 'Platz UND Export am selben Tag: eine Regel bremst (Startschranke unten %.0f C / Startrahmen %.0f kWh / Mindestpause)' % (out['schranke'], out['start'])
    return z

# ---------------- Ausgabe ----------------
def stunden(out, key):
    """Viertel -> Stunden (Summe) fuer den Sensor (48 Werte, kleine Attribute)."""
    R = out['R']; q = out['q']; acc = {}; order = []
    for i, t in enumerate(q):
        h = t.replace(minute=0)
        if h not in acc: acc[h] = 0.0; order.append(h)
        acc[h] += R[key][i]
    return [round(acc[h], 3) for h in order], [iso(h) for h in order]

# ---------------- V6 (23.09.2026): Z3 -- die WP-Freigabe aus dem Plan ----------------
# Betreiber 23.09.: "naja aber wir koennens doch bauen" -- der Verteiler bekommt die START-Seite der WP; die Stopp-Seite bleibt
# unberuehrt (stop_netz 100 W, stop_soc, stop_hart, blind, stop_ziel, Heartbeat Zweig C, 30 min Mindestlaufzeit, 7 min Entprellung).
# wp_freigabe: der Plan will die WP im LAUFENDEN Viertel (an/aus). wp_schwelle_w: der PV-Anteil, den der Plan dafuer annimmt,
# minus die Akku-Bruecke (400 W, nur mit >= 2 kWh ueber dem Floor) -- so startet die WP nur, wenn die Wirklichkeit den Plan
# traegt: morgens zu optimistische PV (Div. 242) haelt den Start zurueck statt ihn aus dem Akku zu bezahlen. Das Template
# nimmt das nur, solange der Verteiler frisch ist (<= 30 min, status OK); sonst gilt die alte Regel.
def wp_frei(out, k):
    """Gibt der Plan die Waermepumpe in Viertel k frei? SELBST_HEIZT_V1 (V166): ein Lauf, den ihr eigener Regler beginnt (Ziel grundbedarf), ist keine Freigabe -- die hiesse 'mehr heizen'. Rein."""
    return bool(out['R']['wp_an'][k]) and k not in (out.get('_selbst') or ())


def z3_felder(E, out):
    """-> dict der Z3-Attribute. Wirft nicht bei fehlenden Planfeldern -- dann Freigabe aus (fail-safe = alte Regel im Template)."""
    if 'waermepumpe' in (E.get('waerme_weg_plaetze') or ()):   # WAERME_WEG_V1: kein Wort zur Waermepumpe, sie laeuft wie ohne Plan (basis/wp_regel.py nimmt nur an oder aus)
        return {'wp_freigabe': None, 'wp_freigabe_grund': WAERME_WEG_KURZ, 'wp_freigabe_viertel': None, 'wp_freigabe_bis': None, 'wp_schwelle_w': None, 'wp_schwelle_grund': None}
    try:
        R = out['R']; q = out['q']
        an = wp_frei(out, 0)
        _nw = 'waermepumpe' in (E.get('dinge_null') or ()) or E.get('direkt') is not None   # GRUND_OHNE_GERAET_V1 (V156): ohne Waermepumpe oder ohne Puffer (sie heizt direkt) kein 'Sommer' im Dezember
        d = {'wp_freigabe': 'an' if an else 'aus', 'wp_freigabe_grund': str((None if an else wp_wartet(E, out)) or R['grund_wp'][0]) if not _nw or an else E['wp_angehalten']['text'] if (E.get('wp_angehalten') or {}).get('geraet') is True else 'k\u00fchlt gerade' if E.get('wp_kuehlt') else 'heizt nach ihrer eigenen Regelung' if E.get('direkt') else 'keine W\u00e4rmepumpe',   # KLARTEXT_VOLL_V1
             'wp_freigabe_viertel': iso(q[0]), 'wp_freigabe_bis': None, 'wp_schwelle_w': None, 'wp_schwelle_grund': None}
        if an:
            ende = next((q[j] for j in range(1, N) if not wp_frei(out, j)), None)
            d['wp_freigabe_bis'] = iso(ende) if ende else None
            pv_w = (R['wp_el'][0] - R['wp_akku'][0] - (R.get('wp_netz') or [0.0])[0]) / DT_H * 1000.0   # NETZ_WP_V1: im Pflicht-Viertel nur der PV-Anteil
            luft = kap_plan(E) * E['soc_pct'] / 100.0 - (max(out['floor_kwh'], (R.get('floor_eff') or [0.0] * N)[0]) if AKKU_VOR_WP else out['floor_kwh'])   # V20; AKKU_VOR_WP_V1: die Bruecke nur ueber dem Bedarf fuer Abend und Nacht
            br = P['z3_bruecke_w'] if luft >= P['z3_bruecke_min_kwh'] else 0.0
            d['wp_schwelle_w'] = int(round(max(0.0, pv_w - br)))
            d['wp_schwelle_grund'] = 'Plan-PV fuer die WP %.0f W - Akku-Br\u00fccke %.0f W (Akku %.1f kWh ueber der Untergrenze)' % (pv_w, br, luft)   # KLARTEXT_VOLL_V1
        # GRENZ_FREIGABE_V1 (fest seit V101) (09.10.2026, Betreiber: "kann der plan nicht puenktlich zur viertelstunde"): der Plan laeuft
        # 6 min nach der Grenze; die Freigabe fuer das NAECHSTE Viertel kennt er schon -- die Vorlagen nehmen sie ab ihrem Anfang
        # (wp_freigabe_naechste_ab), die Steuerung startet dann zur Grenze statt ~13 min spaeter (09.10.: Plan 09:15, Start 09:28).
        an1 = wp_frei(out, 1)
        d['wp_freigabe_naechste'] = 'an' if an1 else 'aus'; d['wp_freigabe_naechste_ab'] = iso(q[1]); d['wp_schwelle_naechste_w'] = None
        if an1:
            pv1 = (R['wp_el'][1] - R['wp_akku'][1] - (R.get('wp_netz') or [0.0, 0.0])[1]) / DT_H * 1000.0   # NETZ_WP_V1
            s1 = R['soc'][0] if 'soc' in R else kap_plan(E) * E['soc_pct'] / 100.0
            br1 = P['z3_bruecke_w'] if s1 - (max(out['floor_kwh'], (R.get('floor_eff') or [0.0] * N)[1]) if AKKU_VOR_WP else out['floor_kwh']) >= P['z3_bruecke_min_kwh'] else 0.0   # AKKU_VOR_WP_V1
            d['wp_schwelle_naechste_w'] = int(round(max(0.0, pv1 - br1)))
        if NETZ_WP and out.get('wp_netz') is not None:   # NETZ_WP_V1: der zweite Schluessel fuer Start- und Stop-Bedingung ('ja' nur im Pflicht-Viertel mit WP an)
            pf = set(out.get('pflicht') or ()) if '_selbst' not in out else ()   # SELBST_HEIZT_V1: angehoben wird nur aus dem Ueberschuss
            d['wp_freigabe_netz'] = 'ja' if (0 in pf and an) else 'nein'
            d['wp_freigabe_netz_naechste'] = 'ja' if (1 in pf and an1) else 'nein'
        if AKKU_VOR_WP:   # AKKU_VOR_WP_V2 (V90, Betreiber 03.11. 11:47 'dann a'): 'ja', wenn der Plan die WP aus hat, weil der Akku zuerst fuer Abend und
            # Nacht laedt (Schritt 2c nahm die PV, die fuer die WP gereicht haette) -- die Stop-Vorlage in HA stoppt damit auch eine laufende WP
            # (nach Mindestlaufzeit, nur ohne Einspeisung). Laufendes und naechstes Viertel (GRENZSTOPP-Uhr). Schalter aus: keine Felder = V89.
            for _k, _n in ((0, 'wp_stopp_akku'), (1, 'wp_stopp_akku_naechste')):
                d[_n] = 'ja' if (not R['wp_an'][_k] and str(R['grund_wp'][_k]).endswith(AVW_ZUSATZ)) else 'nein'
        return d
    except Exception as e:
        return {'wp_freigabe': 'aus', 'wp_freigabe_grund': ('FEHLER: %s' % e)[:120], 'wp_freigabe_viertel': None,
                'wp_freigabe_bis': None, 'wp_schwelle_w': None, 'wp_schwelle_grund': None}


# ---------------- V7 (23.09.2026): Z4-Schatten -- der Deckel aus dem Plan ----------------
# Betreiber 23.09.: das Ladeziel springt fast taeglich 70 <-> 80 -- "oder ist jetzt mit unserem verteiler kuenftig iwas besser",
# "wuerdest du bis dahin z4 bauen?". Der Verteiler rechnet seinen Plan fuer jeden Deckel 70/80/90/100 und waehlt den KLEINSTEN,
# bei dem ein hoeherer weniger als Z4_NETZ_KWH Netz spart (dieselbe 0,2-kWh-Grenze wie deckel_politik 'netz > 0,2 -> 100').
# PV vorsichtig (x Z4_PV_FAKTOR = pv_guete_p25 wie zeitreihe VIERTEL_V2): der Deckel schuetzt gegen zu WENIG PV.
# Anders als deckel_politik kennt der Plan die WP (Tier 2 aus dem Akku). SCHATTEN: stellt nichts; jeder Lauf mit --apply
# schreibt Wunsch und Ist nach z4_deckel.csv -- der Zeuge fuer das Scharfschalten (zwei Tage, Abweichungen begruendet).
# Wirft nie (z4_status). Gesetzt, nicht gemessen: 0,2 kWh und 0,83 -- Rueckweg je eine Zeile.
Z4_STUFEN = (70, 80, 90, 100)
Z4_NETZ_KWH = 0.2
Z4_PV_FAKTOR = 0.83
Z4_KOPF = ['ts', 'ist', 'wunsch', 'netz_70', 'netz_80', 'netz_90', 'netz_100']
# V35 MORGEN_LEER_V1 (Betreiber 01.10.: "so rechnen dass der akku ... am naechsten frueh nur noch 5% also leer ist haben koennte"):
# Unter 100 zu bleiben lohnt nur, wenn der Folgetag den Akku ohnehin wieder fuellt. Faellt die Probe "aus der harten Grenze
# mit PV x Z4_PV_FAKTOR bis Ende Folgetag wieder voll?" durch, ist das Ladeziel 100 -- dann deckt der volle Akku auch, was
# unangemeldet entnommen wird. Gefuellt wird mit dem Plan bei Ladeziel 100 (PV - Haushalt - WP - Auto je Viertel, Laden x eta,
# hoechstens die Ladeleistung). Zurueck unter 100 erst mit Z4_MORGEN_LUFT_KWH Ueberlauf (kein Flattern). Rueckweg eine Zeile.
Z4_MORGEN_LUFT_KWH = 2.0
# V56 Z4_HOLZ_V1 (Betreiber 12.10.: "ob mit bedacht und mit berechnet wird ... dass die wp laengere laufzeit bekaeme ... den soc genau
# dafuer hoeher zu ziehen - aber halt nur dann wenns iwie fuer den naechsten tag sinn macht"; Ziel im Winter: Gaenge in den
# Heizraum sparen, eigene PV im Haus statt Export, Akku fuer Abend und Morgen zuerst). Die Kennlinie zaehlte nur Netz; der Plan
# je Ladeziel kennt aber auch das Holz (Tier 2 aus dem Akku, wenn der Puffer vor dem naechsten Tier-1-Fenster sonst unter die
# Holz-Grenze faellt). Jetzt: das kleinste Ladeziel, bei dem ein hoeheres weder > Z4_NETZ_KWH Netz noch > Z4_HOLZ_KWH Holz in
# 48 h spart. Holz nur, wo der Akku die WP traegt -- der Haushalt behaelt seinen Vorrang im Plan (Untergrenze). Gesetzt, nicht
# gemessen: 5 kWh Holz (~2 kWh Akku ueber die WP). Rueckweg sed -i 's/^Z4_HOLZ = True/Z4_HOLZ = False/' ~/verteiler.py
Z4_HOLZ_KWH = 5.0
# Z4_VERSICHERUNG_V1 (15.10.2026, Betreiber 17:15 "ja B finde ich gut"): die Kennlinie fragt nur den vorsichtigen Tag (PV x Band p25). Eine hoehere
# Stufe ist eine Versicherung gegen den schlechten Tag: sie kostet sicher (die zusaetzlich gespeicherte Menge verdraengt meist spaetere PV,
# die dann eingespeist wird: Verlust x Einspeisung + Verschleiss je kWh) und spart Netz, wenn die PV nur das p10 bringt. Gewaehlt wird die
# Stufe ab dem bisherigen Wunsch mit dem kleinsten Erwartungswert: Z4_P10_GEWICHT x Netz-EUR(p10) + Kosten der Mehrladung. Die Tage von
# morgen an rechnen roh x Z4_P10_FAKTOR, der Rest von heute roh x Band (der gemessene Tag steckt seit PV_HEUTE_V1 schon in roh).
# Gesetzt: p10 0,66 = PROG_UNRUHE_V1 (Ist/Prognose 06:00, 71 Tage bis 01.10.); Gewicht 0,15 = die Tage unter p25 (25 %) mit der
# p10-Tiefe gerechnet, abgeschlagen, weil p10 ihre Mitte nicht trifft. Widerlegt, wenn das Ladeziel im Winter an Tagen ohne Netz im Plan
# regelmaessig ueber dem Ist-Bedarf liegt (Nachtbilanz: Akku morgens > 30 % bei Ladeziel 100) -- dann Gewicht kleiner.
# Rueckweg sed -i 's/^Z4_VERSICHERUNG = True/Z4_VERSICHERUNG = False/' ~/verteiler.py
Z4_P10_FAKTOR = 0.66
Z4_P10_GEWICHT = 0.15
# Z4_WAERME_V1 (21.10.2026, Betreiber 17:11 "ob es so effizient ist statt lieber zusaetzlich in den akku fuer die wp den ueberschuss in ohmpilot
# zu stecken?", 17:12 "nicht den cut nach oben bei 70 ... sondern auf 80 ... das noch intelligenter effizienter machen?", 18:06 "dann darfst du
# gerne bauen"): Netz, Holz und der schlechte Tag sahen nicht, dass eine hoehere Stufe der WP am Abend Waerme aus dem Akku gibt, die sonst der
# Heizstab (1 kWh Waerme je kWh) oder die Einspeisung bekommt (21.10. 15:20-17:10: Ladeziel 70, 2,5 kWh in den Heizstab, die WP ab 17:00 aus
# dem Akku). Je Stufe ueber dem Wunsch auf denselben vorsichtigen Plaenen der Unterschied im Wert, gerechnet wie bewerte(): Netz-EUR,
# Einspeisung, Verschleiss je kWh aus dem Akku, Startkosten, Holz und Defizit mit dem Waermewert, der Gang je Ladung, der Heizstab mit dem
# Waermewert (Warmwasser, das sonst der Puffer heizt) und der Puffer am Horizontende mit waerme_ende_eur (Weitsicht, nie unter 0,08: des Betreibers
# Winterziel 'eigene PV im Haus statt Export'); der Akku-Endstand zaehlt nicht (REGELN_BAU 11.124). Zweitpruefung 21.10.: auf den Plaenen
# 21.10. nachts landet die Mehrwaerme ganz im Puffer am Horizontende (die Ladung kommt ohnehin) -- der Gewinn ist dann dieser Endwert (100 gegen
# 70 um 02:36: +0,36 EUR bei 0,08 statt +1,40 EUR mit dem vollen Waermewert; Kippunkt ~0,056). Gewaehlt die kleinste Stufe, die bis auf
# Z4_WAERME_TOL_EUR so viel bringt wie die beste, wenn die beste mindestens Z4_WAERME_MIN_EUR bringt. Eine feste Reserve am Morgen gibt es
# nicht (Rueckblick 30.09.-20.10.: die Nacht nach einer Stufe 70/80 brauchte 0,0 kWh Netz bei leerem Akku).
# Gesetzt: 0,10 / 0,05 EUR. Widerlegt: der Akku steht morgens nach einer Stufe aus Z4_WAERME ueber ~20 %, weil die WP den Mehrinhalt nicht nahm
# (Nachtbilanz, ~/werkzeug/akku_blick.py) -> Z4_WAERME_MIN_EUR hoeher bzw. Schalter aus.
# Rueckweg sed -i 's/^Z4_WAERME = True/Z4_WAERME = False/' ~/verteiler_teile/v141/vt_03_ausgabe_z3_z4_z5.py
Z4_WAERME = True
Z4_WAERME_MIN_EUR = 0.10
Z4_WAERME_TOL_EUR = 0.05


# AKKU_MITTE_V1 (Paket 57, Betreiber 24.12.: "im Sommer zwischen 30 und 70 oder so, solange das sicher und sauber von allen her reicht", fuer alle Standorte): volles Stehen altert die Zelle, also
# haelt der Plan den Hausakku in der Mitte, solange die Sonne ihn morgen UND uebermorgen aus leer wieder ganz fuellt (vorsichtige Sonne, z4_pv_faktor): dann zaehlen auch die Stufen 50 und 60, und genommen
# wird die kleinste, bei der er im vorsichtigen Plan nach dem Laden nicht unter die Reserve faellt. Die Reserve ist ein Ziel beim Laden, keine Sperre beim Entladen. Einmal im Monat darf er dabei ganz
# voll werden (die Ladestandsanzeige eicht sich daran), nie aus dem Netz. An jedem anderen Tag gilt genau die Liste Z4_STUFEN. Es gehoert zum Ziel akku_laden = schonend (und stark_schonend, mitte_werte).
# Gestellt: am Referenzstandort das Ladeziel am Wechselrichter (deckel_manager); an fremden Haeusern der Griff "Laden sperren", sobald der Akku am Ziel ist (vt_04 z4b_drossel) -- kann der Akku das
# nicht oder steht dort ein Auto (es laedt auch aus dem Hausakku), gilt es dort nicht. Rechnung: bau/paket53/entwurf_akku_mitte.md, Teil 1. Rueckweg: AKKU_MITTE = False (Ladeziel wie bis V171, an fremden Haeusern 100).
AKKU_MITTE = True
MITTE_STUFEN = (50, 60)
MITTE_RESERVE_PCT = 30.0
STARK_STUFEN = (40,) + MITTE_STUFEN   # AKKU_STARK_V1 (vt_01): bei "stark schonen"; dort zaehlt nur der morgige Tag
STARK_RESERVE_PCT = 20.0
MITTE_HALTEN_PCT = 5.0   # dem Ziel, das der vorige Lauf wollte (Merker 'wunsch'), reichen so viele Punkte weniger Reserve: sonst hob ein einziger Lauf knapp darunter (2,58 statt 2,59 kWh) es auf 100, und der Akku lud an dem Tag voll
MITTE_VOLL_TAGE = 30.0
MITTE_VOLL_PCT = 98.0   # an fremden Haeusern hoechstens zwei Punkte unter der Ladegrenze
MITTE_SENKEN_MIN = 60.0   # an fremden Haeusern: hoeher sofort, tiefer erst, wenn der Plan es so lange sagt
MITTE_FRISCH_MIN = 180.0   # aelter gilt der Merker nicht: 100 wie ohne die Regel
MITTE_WIEDER_PCT = 3.0   # am Ziel bleibt das Laden gesperrt, bis er so weit darunter ist: sonst schaltete jede Wolke


def mitte_merker_lesen(ordner):
    try:
        with open(os.path.join(ordner, 'akku_mitte.json'), encoding='utf-8') as fh:
            m = json.load(fh)
        return m if isinstance(m, dict) else {}
    except (OSError, ValueError):
        return {}


def mitte_merker_schreiben(ordner, m):
    p_ = os.path.join(ordner, 'akku_mitte.json')
    try:
        with open(p_ + '.neu', 'w', encoding='utf-8') as fh:
            json.dump(m, fh)
        os.replace(p_ + '.neu', p_)
    except OSError:
        pass   # naechster Lauf; ohne frischen Merker gilt 100


def _mitte_alter_min(t, jetzt):
    try:
        return (jetzt - parse_iso(t)).total_seconds() / 60.0
    except Exception:
        return float('inf')


def mitte_fremd_kann(E):
    """AKKU_MITTE_V1: ein fremdes Haus, dessen Steller das Laden sperren kann und an dem kein Auto steht. Dort zieht das Auto beim Laden am Hausakku (auto_am_akku), und was er weniger hat, kommt nachts aus dem
    Netz: gerechnet 25.12.2026 mit einem Auto 0,26 bis 1,11 EUR je Woche teurer (Juni, Maerz, April), ohne 0,07 (kreis_mitte.py, bau/paket57)."""
    kann = _ab_akku_kann()
    return kann is not None and 'nicht_laden' in kann and not hat('auto') and last_platz_ding() is None   # E['dinge_null'] kennt das Auto nicht (DINGE_PLAETZE)


def mitte_an():
    return bool(AKKU_MITTE and akku_ziel('akku_laden', AKKU_LADEN) != 'frueh_voll')


def mitte_werte():
    """AKKU_MITTE_V1 / AKKU_STARK_V1 -> (Stufen unter Z4_STUFEN, Reserve in Prozent, muss die Sonne ihn auch uebermorgen fuellen)"""
    return (STARK_STUFEN, STARK_RESERVE_PCT, False) if akku_stark() else (MITTE_STUFEN, MITTE_RESERVE_PCT, True)


def mitte_ziel_setzen(E, jetzt, ordner=None):
    """AKKU_MITTE_V1, fremde Haeuser: das Ladeziel des letzten Laufs gilt fuer diesen Plan (E['deckel_pct']); E['mitte_ziel'] = True: das Laden endet dort. Wirft nie."""
    try:
        if not mitte_an() or not mitte_fremd_kann(E) or akku_nicht_stellen(E):
            return
        E['mitte_grenze'] = float(E['deckel_pct'])   # bis hierhin laedt er von sich aus: so voll wird er hoechstens
        m = mitte_merker_lesen(ordner or OUTDIR)
        z = m.get('ziel')
        if z in STARK_STUFEN + Z4_STUFEN and z < E['mitte_grenze'] and -5.0 <= _mitte_alter_min(m.get('stand'), jetzt) <= MITTE_FRISCH_MIN:
            zu = float(E['soc_pct']) >= z - (MITTE_WIEDER_PCT if m.get('zu') else 0.5)
            E.update(mitte_ziel=True, deckel_pct=float(z), mitte_zu=zu)
    except Exception:
        pass   # nichts gesetzt: 100 wie ohne die Regel


def mitte_fuellt(E, tag, faktor, ziel):
    """AKKU_MITTE_V1 -> fuellt die Sonne des Tags (0 = heute) mal Faktor den Akku aus der harten Grenze um ziel kWh? Aus der Tagesreihe, denn der Plan reicht nicht immer bis dorthin. Fehlt sie: nein."""
    d = tag.isoformat(); pv = (E.get('plan_tage') or {}).get(d); prof = (E.get('plan_profil_kw') or {}).get('wochenende' if tag.weekday() >= 5 else 'werktag')
    if not isinstance(pv, list) or not 23 <= len(pv) <= 25 or not prof or len(prof) != 24:
        return False
    x = 0.0
    for h in range(len(pv)):
        n = float(pv[h]) * faktor - float(prof[min(h, 23)])
        x = max(0.0, x + (min(n, P['akku_p_max_kw']) * E['eta'] if n > 0 else max(n, -P['akku_entlade_max_kw'])))
        if x >= ziel:
            return True
    return False


def mitte_tief(o):
    """AKKU_MITTE_V1 -> der tiefste Stand (kWh) des Plans, nachdem er das erste Mal geladen hat; ohne Laden unendlich"""
    lud = False; t = float('inf')
    for ein_, soc_ in zip(o['R']['akku_ein'], o['R']['soc']):
        lud = lud or ein_ > 1e-6
        if lud and ein_ <= 1e-6:
            t = min(t, soc_)
    return t


def mitte_merken(E, jetzt, wunsch, ordner):
    """AKKU_MITTE_V1: schreibt Ladeziel und "zuletzt voll"; hoeher gilt sofort, tiefer erst nach MITTE_SENKEN_MIN"""
    m = mitte_merker_lesen(ordner); alt = m.get('ziel'); j = iso(jetzt)
    voll = float(E['soc_pct']) >= min(MITTE_VOLL_PCT, float(E.get('mitte_grenze', akku_oben(E))) - 2.0)
    neu = {'stand': j, 'voll': j if voll or not -5.0 <= _mitte_alter_min(m.get('voll'), jetzt) < float('inf') else m['voll'], 'ziel': wunsch, 'wunsch': wunsch}
    if alt in STARK_STUFEN + Z4_STUFEN and _mitte_alter_min(m.get('stand'), jetzt) <= MITTE_FRISCH_MIN and wunsch < alt:
        seit = m.get('tiefer_seit') or j
        if _mitte_alter_min(seit, jetzt) < MITTE_SENKEN_MIN:
            neu.update(ziel=alt, tiefer_seit=seit)
    neu['zu'] = bool(E.get('mitte_zu'))
    mitte_merker_schreiben(ordner, neu)


def z4_stufe_werte(E, o):
    """Z4_WAERME_V1 -> die Posten einer Stufe im vorsichtigen Plan wie bewerte(): Netz-EUR, Einspeisung, aus dem Akku, Starts, Holz, Ladungen,
    Defizit, Puffer am Horizontende, Heizstab; dazu die WP-Waerme (nur fuer die Anzeige). Rein, wirft bei fehlender Reihe."""
    R = o['R']; pr = o['preis']; n = len(R['netz'])
    lief = bool(E.get('sg4') and E.get('verdichter'))
    st = sum(1 for i in range(n) if R['wp_an'][i] and not (R['wp_an'][i - 1] if i else lief))
    return {'netz_eur': sum(R['netz'][i] * pr[i] / 100.0 for i in range(n)), 'exp': sum(R['export']), 'exp_eur': einsp_summe(o.get('einsp'), R['export']), 'aus': sum(R['akku_aus']), 'starts': st,
            'holz': sum(R['holz']), 'lad': len((o.get('holz_ladung') or {}).get('ladungen') or ()), 'defi': sum(R.get('defizit') or ()),
            'pend': R['puffer'][-1], 'ohm': sum(R['ohm']), 'wth': sum(R['wp_th'])}


def z4_waerme(E, wunsch, sw, stufen=None):
    """Z4_WAERME_V1 -> (stufe, info). sw = {stufe: z4_stufe_werte}. info = {'stufe', 'eur': {s: Wert gegen den Wunsch}, 'kwh': WP-Waerme mehr,
    'ende_kwh': davon am Horizontende noch im Puffer, 'ende_eur': waerme_ende_eur}. Wirft nicht, Fehler -> (wunsch, {'fehler'})."""
    try:
        b = sw[wunsch]
        ww = float(P['waerme_wert_eur_kwh']); we = float(E.get('waerme_ende_eur', P['opt_waerme_eur_kwh']))
        zy = float(P['opt_zyklus_eur_kwh']); se = float(stell(E, 'wp_start_eur'))
        ga = float(P['holz_gang_eur']) if PREIS_GETRENNT else 0.0
        wd = ww

        def wert(x):
            return (-x['netz_eur'] + x.get('exp_eur', x['exp'] * P['einspeisung_eur']) - zy * x['aus'] - se * x['starts'] - ww * x['holz'] - ga * x['lad'] - wd * x['defi']
                    + we * x['pend'] + ww * x['ohm'])
        v0 = wert(b); eur, kwh = {}, {}
        for s_ in stufen or Z4_STUFEN:
            if s_ <= wunsch:
                continue
            x = sw[s_]
            eur[s_] = round(wert(x) - v0, 3)
            kwh[s_] = (round(x['wth'] - b['wth'], 1), round(x['pend'] - b['pend'], 1))
        st = wunsch
        if eur and max(eur.values()) >= Z4_WAERME_MIN_EUR:
            best = max(eur.values())
            st = min(s_ for s_ in eur if eur[s_] >= best - Z4_WAERME_TOL_EUR)
        k_ = kwh.get(st, (0.0, 0.0))
        return st, {'stufe': st, 'eur': {str(k2): v for k2, v in eur.items()}, 'kwh': k_[0], 'ende_kwh': k_[1], 'ende_eur': round(we, 3)}
    except Exception as e_:
        return wunsch, {'fehler': ('FEHLER: %s' % e_)[:100]}

def akku_oben(E, s=100.0):
    """AKKU_LADEGRENZE_V1: die Stufe s, hoechstens die Ladegrenze, die der Standort angibt (Prozent)"""
    return float(s) if E.get('akku_grenze') is None else min(float(s), E['akku_grenze'])


def z4_ohne_akku(E):
    """ohne Hausakku aendert der Deckel am Plan nichts"""
    return 'kap_kwh' in E and kap_plan(E) <= 0.0


def z4_versicherung(E, jetzt, wunsch, ein, fz, planer=None, stufen=None):
    """Z4_VERSICHERUNG_V1 -> (stufe, info). ein = {stufe: Summe akku_ein im vorsichtigen Plan}. Rechnet je Stufe einen Plan mit PV p10 ab
    morgen (heute roh x fz). info = {'eur10': {stufe: EUR}, 'kosten': {stufe: EUR}, 'stufe': s}. Wirft nicht, Fehler -> (wunsch, {'fehler'})"""
    try:
        plane_ = planer or plane
        tag = jetzt.astimezone(TZ).date()
        roh = E.get('plan_pv_w_roh') or E['plan_pv_w']
        pv = [w * (fz if z.astimezone(TZ).date() == tag else Z4_P10_FAKTOR) for w, z in zip(roh, E['plan_zeiten'])]
        ez = {'plan_pv_w': pv, 'plan_pv_w_roh': pv}
        je_kwh = float(P['einspeisung_eur']) * (1.0 - float(E['eta'])) + float(P['opt_zyklus_eur_kwh'])
        eur10, kosten = {}, {}; o = None
        for s_ in stufen or Z4_STUFEN:
            if s_ < wunsch:
                continue
            o = plane_(dict(E, deckel_pct=akku_oben(E, s_), **ez), jetzt) if o is None or not z4_ohne_akku(E) else o
            eur10[s_] = round(sum(o['R']['netz'][i] * o['preis'][i] / 100.0 for i in range(len(o['R']['netz']))), 3)
            kosten[s_] = round(max(0.0, ein[s_] - ein[wunsch]) * je_kwh, 3)
        best = min(eur10, key=lambda s_: (round(Z4_P10_GEWICHT * eur10[s_] + kosten[s_], 4), s_))
        return best, {'stufe': best, 'eur10': {str(k_): v for k_, v in eur10.items()}, 'kosten': {str(k_): v for k_, v in kosten.items()}}
    except Exception as e_:
        return wunsch, {'fehler': ('FEHLER: %s' % e_)[:100]}


def z4_morgen(o, E, ist, jetzt):
    """-> dict voll/max_kwh/ziel_kwh/ueber_kwh/hart_pct/n. Wirft bei unvollstaendigem Folgetag."""
    R = o['R']; q = o['q']; kap = kap_plan(E); eta = E['eta']
    hart = E.get('haus_floor_pct') or P['haus_floor_hw_pct']
    ziel = kap * (akku_oben(E) - hart) / 100.0
    p_ = P['akku_p_max_kw'] * DT_H; e_ = P['akku_entlade_max_kw'] * DT_H
    morgen = (jetzt.astimezone(TZ) + dt.timedelta(days=1)).date()
    x = 0.0; mx = 0.0; ueber = 0.0; n = 0
    for j in range(len(q)):
        if q[j].astimezone(TZ).date() != morgen:
            continue
        n += 1
        d = R['pv'][j] - R['haushalt'][j] - R['wp_el'][j] - R['auto'][j]
        if d < 0:
            x = max(0.0, x + max(d, -e_))
        else:
            x += min(d, p_) * eta
            if x > ziel:
                ueber += x - ziel; x = ziel
        mx = max(mx, x)
    if n < 90:
        raise ValueError('Folgetag nur %d Viertel im Plan' % n)
    luft = Z4_MORGEN_LUFT_KWH if ist >= int(round(akku_oben(E))) else 0.0
    return {'voll': bool(mx >= ziel - 1e-6 and ueber >= luft), 'max_kwh': round(mx, 1), 'ziel_kwh': round(ziel, 1),
            'ueber_kwh': round(ueber, 1), 'hart_pct': hart, 'n': n}


def z4_pv_faktor(E):
    """PV_FAKTOR_V1: -> (faktor, text) fuer das Ladeziel: roh x Band p25 (input_number.pv_guete_p25, gelesen in lese_z4b; gueltig 0,5..1,2
    wie Marge und Reserve), hoechstens 1,0 und nie ueber dem 7-Tage-Faktor (die pessimistische PV liegt nie ueber der Plan-PV).
    Band unlesbar -> 0,83 wie bis V38. Wirft nie."""
    b = (E.get('z4b_in') or {}).get('band')
    try:
        fp = float((E.get('pv_faktor') or {}).get('wert', 1.0))
    except (TypeError, ValueError):
        fp = 1.0
    try:
        bf = float(b)
        if not 0.5 <= bf <= 1.2:
            raise ValueError
        fz, t = min(1.0, bf), 'Band p25 %.2f' % bf
    except (TypeError, ValueError):
        fz, t = Z4_PV_FAKTOR, 'Band unlesbar: %s' % b
    if fp < fz:
        fz, t = fp, t + ', 7-Tage-Faktor %.2f kleiner' % fp
    return fz, t[:60]


def z4_deckel(E, jetzt, outdir, schreiben):
    """-> (Attribute, Kurztext). Rechnet auf Kopien von E; E bleibt unveraendert."""
    a = {'z4_status': 'OK', 'deckel_wunsch': None, 'deckel_ist': None, 'deckel_kennlinie': None, 'deckel_grund': None}
    try:
        ist = int(round(E['deckel_pct']))
        fz, fz_t = z4_pv_faktor(E)   # PV_FAKTOR_V1: die pessimistische PV = ROH x Band p25 (nicht Plan-PV x Band); Tier 2 rechnet darin wie bisher
        pv = [w * fz for w in (E.get('plan_pv_w_roh') or E['plan_pv_w'])]
        ez = {'plan_pv_w': pv, 'plan_pv_w_roh': pv}
        k = {}; hz = {}; o100 = None; ein = {}; sw = {}; tief = {}; plaene = {}; stufen = Z4_STUFEN; o = None; leer = z4_ohne_akku(E)   # ohne Akku ist jede Stufe derselbe Plan: einmal rechnen

        def rechne(s):
            nonlocal o100, o
            o = plane(dict(E, deckel_pct=akku_oben(E, s), **ez), jetzt) if o is None or not leer else o
            k[s] = round(sum(o['R']['netz']), 2)
            hz[s] = round(sum(o['R']['holz']), 2)   # V56 Z4_HOLZ_V1
            ein[s] = sum(o['R']['akku_ein'])   # Z4_VERSICHERUNG_V1: was die Stufe im vorsichtigen Plan mehr laedt
            if Z4_WAERME:   # Z4_WAERME_V1: ein Fehler hier laesst Kennlinie, Holz und Versicherung stehen (z4_waerme meldet ihn)
                try:
                    sw[s] = z4_stufe_werte(E, o)
                except Exception:
                    pass
            plaene[s] = o   # AKKU_MITTE_V1
            if s == 100:
                o100 = o
        for s in Z4_STUFEN:
            rechne(s)
        try:   # V35 MORGEN_LEER_V1: ein Fehler hier laesst die Kennlinie gelten (wie V34), sichtbar in deckel_morgen
            mg = z4_morgen(o100, E, ist, jetzt)
        except Exception as e_:
            mg = {'fehler': ('FEHLER: %s' % e_)[:120]}
        mitte = False
        if mg.get('voll') and mitte_an() and not leer:   # AKKU_MITTE_V1: nur, wenn die Sonne ihn an beiden naechsten Tagen aus leer fuellt
            _fp = float((E.get('pv_faktor') or {}).get('wert') or 1.0); _t2 = jetzt.astimezone(TZ).date() + dt.timedelta(days=2)
            mst, mres, zwei = mitte_werte()   # AKKU_STARK_V1
            mitte = not zwei or mitte_fuellt(E, _t2, fz / _fp if _fp > 0 else fz, mg['ziel_kwh'])
            mg['mitte'] = bool(mitte)
        if mitte:
            for s in mst:
                rechne(s)
            stufen = mst + Z4_STUFEN
            _m = mitte_merker_lesen(outdir); _gilt = _m.get('wunsch', _m.get('ziel')); _gilt = _gilt if _gilt in stufen and -5.0 <= _mitte_alter_min(_m.get('stand'), jetzt) <= MITTE_FRISCH_MIN else 101
            tief = {s: mitte_tief(plaene[s]) for s in stufen}; reserve = {s: min(kap_plan(E) * mres / 100.0, tief[100]) - (kap_plan(E) * MITTE_HALTEN_PCT / 100.0 if s >= _gilt else 0.0) - 1e-6 for s in stufen}
        stufe_k = next(s for s in stufen if k[s] <= k[100] + Z4_NETZ_KWH and (not mitte or tief[s] >= reserve[s]))
        grund = 'Netz 48 h bei PV x %.2f: %s -> %d (hoeher spart < %.1f kWh)' % (   # Form bleibt (klartext.schoen liest sie)
            fz, ' . '.join('%d: %.1f' % (s, k[s]) for s in stufen), stufe_k, Z4_NETZ_KWH)
        mg['stufe_kennlinie'] = stufe_k
        wunsch = stufe_k
        stufe_h = next(s for s in stufen if hz[s] <= hz[100] + Z4_HOLZ_KWH) if Z4_HOLZ else stufen[0]   # V56 Z4_HOLZ_V1
        mg['stufe_holz'] = stufe_h
        if stufe_h > wunsch:
            wunsch = stufe_h
            grund = ('Ladeziel %d %%: spart %.0f kWh Holz in 48 h -- der Akku traegt die WP am Abend '
                     '-- nach Netzbezug allein waeren %d %% genug' % (stufe_h, hz[stufe_k] - hz[stufe_h], stufe_k))
        if Z4_VERSICHERUNG and wunsch < 100:   # Z4_VERSICHERUNG_V1: der schlechte Tag (PV p10) als Erwartungswert
            _sv, _vi = z4_versicherung(E, jetzt, wunsch, ein, fz, stufen=stufen)
            mg['versicherung'] = _vi
            if _sv > wunsch:
                grund = ('Ladeziel %d %%: Absicherung gegen einen schwachen Sonnentag (Netz dann %.2f statt %.2f EUR, kostet sonst %.2f EUR) '
                         '-- nach Netzbezug allein waeren %d %% genug' % (_sv, _vi['eur10'][str(_sv)], _vi['eur10'][str(wunsch)],
                                                                         _vi['kosten'][str(_sv)], stufe_k))
                wunsch = _sv
        if Z4_WAERME and wunsch < 100:   # Z4_WAERME_V1: Waerme am Abend aus dem Akku statt Heizstab und Einspeisung
            _sw, _wi = z4_waerme(E, wunsch, sw, stufen)
            mg['waerme'] = _wi
            if _sw > wunsch:
                grund = ('Ladeziel %d %%: die WP bekommt am Abend Waerme aus dem Akku statt Heizstab und Einspeisung (%.1f kWh mehr WP-Waerme in 48 h, '
                         'davon %.1f noch im Puffer, %.2f EUR) -- nach Netzbezug allein waeren %d %% genug' % (
                             _sw, _wi['kwh'], _wi['ende_kwh'], _wi['eur'][str(_sw)], stufe_k))
                wunsch = _sw
        if Z4_MORGEN_LEER and mg.get('voll') is False:
            wunsch = 100
            if stufe_k < 100:
                grund = ('Ladeziel 100 %%: der Akku wird morgen aus %.0f %% nicht wieder voll (PV x %.2f fuellt %.1f von %.1f kWh) '
                         '-- nach Netzbezug allein waeren %d %% genug' % (mg['hart_pct'], fz, mg['max_kwh'], mg['ziel_kwh'], stufe_k))
        if mitte:   # AKKU_MITTE_V1
            _voll = _mitte_alter_min(mitte_merker_lesen(outdir).get('voll'), jetzt)
            if _voll != float('inf') and _voll >= MITTE_VOLL_TAGE * 1440.0:
                wunsch = 100; mg['abgleich'] = True
                grund = 'Ladeziel 100 %%: einmal im Monat ganz voll, damit die Anzeige des Ladestands stimmt (zuletzt vor %d Tagen)' % (_voll // 1440)
            elif wunsch in mst:
                grund = 'Ladeziel %d %%: morgen%s f\u00fcllt die Sonne ihn wieder, und so altert er langsamer' % (wunsch, ' und \u00fcbermorgen' if zwei else '')
        zeig = int(round(akku_oben(E, wunsch)))   # AKKU_LADEGRENZE_V1: genannt wird, was er erreichen kann; der Merker behaelt die Stufe
        if zeig != wunsch:
            grund = grund.replace('Ladeziel %d %%' % wunsch, 'Ladeziel %d %%' % zeig).replace('-> %d (hoeher' % wunsch, '-> %d (hoeher' % zeig).replace('ganz voll', 'bis zur Ladegrenze voll')
        if akku_oben(E, stufe_k) != stufe_k:
            grund = grund.replace(' -- nach Netzbezug allein waeren %d %% genug' % stufe_k, '')
        a.update({'deckel_wunsch': zeig, 'deckel_ist': ist, 'deckel_kennlinie': {str(s): k[s] for s in stufen},
                  'deckel_holz': {str(s): hz[s] for s in stufen},   # V56 Z4_HOLZ_V1
                  'deckel_grund': grund if 'hausakku' not in (E.get('dinge_null') or ()) else 'kein Akku', 'deckel_morgen': mg})   # GRUND_OHNE_GERAET_V1 (V156)
        if akku_nicht_stellen(E):   # AKKU_BLIND_V1: ohne Ladestand rechnet niemand ein Ladeziel aus -- es bleibt, wie es ist; auch keine Zeile in z4_deckel.csv
            ist = int(round(E['deckel_blind'])) if E.get('deckel_blind') is not None else None; schreiben = False
            a.update({'deckel_wunsch': ist, 'deckel_ist': ist, 'deckel_kennlinie': None, 'deckel_grund': 'Ladestand fehlt: das Ladeziel bleibt'})
        a['deckel_pv'] = {'faktor': round(fz, 3), 'quelle': fz_t}   # PV_FAKTOR_V1: woher der Faktor der vorsichtigen PV kommt
        if schreiben:
            if AKKU_MITTE:
                mitte_merken(E, jetzt, wunsch if mg.get('mitte') else 100, outdir)   # gestellt wird das Ziel an fremden Haeusern nur an zwei sicheren Sonnentagen (AKKU_STARK_V1: an einem), sonst 100 wie ohne die Regel
            pf = os.path.join(outdir, 'z4_deckel.csv')
            neu = not os.path.exists(pf)
            with open(pf, 'a', newline='') as fh:
                w = csv.writer(fh)
                if neu: w.writerow(Z4_KOPF)
                w.writerow([iso(jetzt), ist, wunsch] + [k[s] for s in Z4_STUFEN])
        if akku_nicht_stellen(E): return a, 'Deckel bleibt %s (%s)' % ('--' if ist is None else ist, AKKU_BLIND_KURZ)   # AKKU_BLIND_V1
        return a, 'Deckel Wunsch %d / ist %d%s' % (zeig, ist, '' if zeig == ist else ' -- ABWEICHUNG')
    except Exception as e:
        a['z4_status'] = ('FEHLER: %s' % e)[:200]
        return a, a['z4_status']



# ---------------- V15 (25.09.2026): Z5 -- Auto und Delta 2 im Plan ----------------
# Spezifikation Par. 7 Z5: das Auto bleibt des Betreibers Modus in evcc; der Verteiler sieht es, rechnet den Akku-Anteil (die Grenze
# kommt aus AUTO_FREI_V1, eine Wahrheit) und nennt die guenstigen Ladefenster. Die Delta 2 bekommt einen Auftrag aus dem Plan --
# im SCHATTEN gegen den Stand am Geraet (drei Tage, dann des Betreibers Freigabe). Gemessen 25.09. (Sammelrunde z5_0925): in 15 Tagen
# EINE Ladung zu Hause (20.09., 7,9 kWh, Modus now); die Delta 2 hat in 4 Tagen nie geliefert (BYD deckte). Beides wirft nie.
Z5_D2_KAP_KWH = 1.024     # Delta 2 Nennkapazitaet 1024 Wh (Datenblatt; STAND 1.1 "~1 kWh"), gesetzt, nicht gemessen
Z5_PV_MIN_KWH = 0.25      # ein PV-Fenster fuers Auto: mindestens 1 kW Export je Viertel
# V59 D2_DAEMPF_V1 + D2_SPITZE_V1 (Betreiber 12.10. abends: "er kann nur 600 W ... waere es klug, dass er dann schon vorher gedaempft, also
# geringer als der aktuelle Hausverbrauch mitschiebt, damit der BYD trotzdem noch fuer kleine Peaklasten wie Pumpe oder Toaster zur
# Verfuegung steht ... dass er das voraussichtlich nicht mit 600 W tun muesste, weil die Grundlast selten so hoch ist, sonst schieben
# wirs bloss wieder anteilig in den BYD"). Der PowerStream Ost speist im Liefer-Modus genau die Liefer-Leistung (Rolle d2.last_w)
# (0..800 W, Stufe 100; gemessen 12.10. 21:40: 800 W, rated 800). DAEMPF: je Viertel die Leistung, die das Haus braucht -- im Netz-Viertel
# min(Netz, Haushalt), sonst Z5_D2_DAEMPF x Haushalt --, abgerundet auf 100 W: sie speist nie mehr als die Last, nichts laeuft ueber den
# BYD im Kreis. SPITZE: faellt der Hausakku vor der Sonne naeher als Z5_D2_SPITZE_KWH an seine harte Grenze, liefert die Delta 2 die
# fehlende Menge gedaempft in den Vierteln direkt davor (so spaet wie moeglich: ein neuer Plan kann es noch zuruecknehmen). Gesetzt,
# nicht gemessen: 1 kWh (Spitzen + Planfehler der Nacht, F3 gemessen bis 0,86 kWh), Daempfung 0,8.
# D2_SPITZE und D2_DAEMPF fest seit V143 (SCHALTER_ABBAU_V4); Rueckweg nur ein --zurueck e7412c.
Z5_D2_STUFE_W = 100.0          # Stufe der Liefer-Leistung (Rolle d2.last_w, gemessen 12.10.)
Z5_D2_MAX_W = 800.0            # max des number (gemessen 12.10.; Nennleistung des PowerStream 800)
Z5_D2_DAEMPF = 0.8             # Anteil am geplanten Haushalt im Reserve-Viertel (gesetzt)
Z5_D2_SPITZE_KWH = 1.0         # so viel soll der Hausakku vor der Sonne ueber der harten Grenze behalten (gesetzt)
Z5_D2_LEISTUNG_OK = os.path.join(HOME, 'ecoflow_ost_manager', 'LEISTUNG_OK')   # DIE Marke: stellt der Manager die Leistung nicht, plant der
# Verteiler wie V58 (sonst liefen die Reserve-Viertel mit den alten 800 W und schoeben ueber den BYD im Kreis)
Z5_D2_BALKON_E = ('d2.pv_rest_kwh', 'd2.pv_morgen_kwh')   # Open-Meteo Ost (gemessen 11.10. 21:41: 0,0 / 2,81 kWh); V106: Rollen, aufgeloest erst beim Lesen (ohne Delta 2 nie)
Z5_D2_BALKON_FAKTOR = 0.5     # D2_BALKON_V1: die Ost-Prognose zaehlt halb (gesetzt, vorsichtig; die Delta 2 lud 10.10. 0,95 kWh aus dem Balkon)
Z5_D2_MIN_OHNE_SONNE = 30.0   # V19 D2_REGISTER_V1: ohne Sonne danach haelt die Delta 2 so viel (der Sommerwert bis 25.09.; Betreiber: "sonst siehts anders aus")
Z5_D2_RUHE_PCT = 70.0         # V21 D2_LADEGRENZE_V1: Ladegrenze ohne Bedarf (Betreiber 26.09.: "70 %")
Z5_D2_VOLL_PCT = 100.0        # V21: bei Bedarf voll
Z5_D2_BEDARF_KWH = 0.2        # V21: Netz im Plan ab dem die Delta 2 hilft -- dieselbe Schwelle wie Z4 (Z4_NETZ_KWH)
# V67 D2_STANDBY_V1 (17.10.2026, Betreiber 16.10.: "... weil sie im standby ja sowieso recht viel bis morgen verliert"): der Vorrat der
# Delta 2 sinkt beim Warten um eine feste Leistung (PowerStream-Eigenverbrauch, 04.10. gemessen 7 W), nicht um einen Anteil.
# Messstelle: ~/ecoflow_ost_manager/log.csv 25.09.-16.10., Ladestand 20:00-07:00 ohne Lieferung, 18 Naechte: 50-80 % Median 7,4 W
# (n 15, 6,5-11,2), ueber 80 % 12,6 W (n 3, 31 Stufen; ob die Anzeige oben schneller faellt, ist offen); leer verliert sie nichts.
# Wer wartet, liefert im Viertel H nur noch frei - Ruheverlust(jetzt -> H): die Delta 2 waehlt das letzte Liefer-Viertel H so, dass
# die Netz-Viertel bis H nach dem Verlust den groessten Wert (Preis x kWh) bekommen, bei Gleichstand das fruehere. Widerlegt, wenn
# die Nacht-Abfaelle im Winter deutlich ueber 0,1 kWh liegen (dann die Konstanten nachfuehren) oder die Delta 2 vor einem teureren
# Netz-Viertel leer ist, das der Plan mit V66 bedient haette und das den Verlust aufgewogen haette.
Z5_D2_STANDBY_W = 7.4         # W bei Ladestand bis 80 %
Z5_D2_STANDBY_HOCH_W = 12.6   # W darueber
Z5_D2_STANDBY_HOCH_PCT = 80.0
Z5_D2_VORSCHAU_H = 36.0       # V21: so weit schaut die Ladegrenze voraus (der naechste Abend nach dem naechsten PV-Fenster)
Z5_D2_PV_MIN_KWH = 0.1        # V21: ein Viertel mit PV >= 0,4 kW zaehlt als PV-Fenster (dann laedt auch der Balkon)
# D2_PERSPEKTIVE_V1 (20.11.2026, V132, Buendel e0712d; Div. 352, Entscheidung 4 der Chronik EW7; Betreiber 19.11.: "darf leer gefahren werden, aber mit
# Perspektive, dass sie nicht dauerhaft leer steht"): unter der Reserve R (Regler regler.d2_reserve_pct, % der Anzeige, 10..60, Vorgabe 30 =
# Z5_D2_MIN_OHNE_SONNE) liefert das Ding am Platz zusatzakku nur, wenn ein Viertel (Z5_D2_PERSPEKTIVE_FAKTOR) der Prognose SEINER PV im Fenster bis zum
# naechsten Abend (Z5_D2_ABEND_H Uhr) es wieder ueber R bringt: Bedarf = (R - Geraete-Untergrenze) x Kapazitaet + Ruheverlust bei R bis zu diesem Abend
# (d2_standby_kwh). Fenster: ab Z5_D2_FENSTER_H Uhr heute Rest + morgen (der naechste Abend ist morgen), davor nur heute Rest (der Abend ist heute).
# Gemessen: nach 0 Uhr zaehlte 'heute Rest + morgen' schon den uebernaechsten Tag -- 16.11. 23:51 -> 00:06 0,35 -> 0,58 kWh, 19.11. 0,41 -> 0,70 kWh --
# und gab beide Male (01:06 bzw. 00:06/00:51) die Lieferung bis leer frei (D2_BALKON_V1, halbe Prognose >= 0,307 kWh). Die Hauseinspeisung zaehlt nicht
# mehr (die Delta 2 laedt nur aus ihrer PV, nie aus dem Haus). Faktor 0,25: Ertrag / Prognose (Vortag 20 Uhr) ueber 25 Tage, unteres Viertel ~0,25.
# Regler unlesbar, nicht im Katalog oder ausserhalb 10..60 -> 30, der Grund in delta2_status ('OK . Reserve 30 % (Vorgabe: ...)'); Prognose unlesbar
# -> keine Perspektive (sie haelt R). Ein Speicher ohne Platz rechnet wie V131. Nach HA geht delta2.perspektive {reserve_pct, reserve_quelle, balkon_kwh,
# fenster, bis, bedarf_kwh, faktor, ok[, grund]}. Rueckrechnung 10.-20.11. (1001 Mitschnitte, Prototyp): gesperrt 15./16. und 18./19.11. (3 Liefer-Laeufe,
# ~0,2 kWh, ~0,08 EUR), zu Unrecht 0 (Folgetage max 2 %). Widerlegt, wenn sie an Folgetagen mit Ertrag >= Bedarf oefter gehalten wurde, weil 0,25 x
# Prognose darunter lag. Rueckweg: sed -i 's/^D2_PERSPEKTIVE = True/D2_PERSPEKTIVE = False/' ~/verteiler_teile/v141/vt_03_ausgabe_z3_z4_z5.py
D2_PERSPEKTIVE = True
Z5_D2_PERSPEKTIVE_FAKTOR = 0.25   # D2_PERSPEKTIVE_V1 (Entscheidung 4)
Z5_D2_RESERVE_MIN, Z5_D2_RESERVE_MAX = 10.0, 60.0   # D2_PERSPEKTIVE_V1: der Bereich des Reglers (HAOS ecoflow_ost.yaml)
Z5_D2_ABEND_H = 18                # D2_PERSPEKTIVE_V1: 'der naechste Abend' (auch das Ende des Ruheverlusts)
Z5_D2_FENSTER_H = 12              # D2_PERSPEKTIVE_V1: ab dieser Stunde ist der naechste Abend morgen
Z5_D2_RESERVE_E = 'regler.d2_reserve_pct'   # D2_PERSPEKTIVE_V1: Rolle, aufgeloest erst beim Lesen (Katalog V28)
LIEFERPLAN_FELDER_PERSP = ('balkon_teile', 'reserve_pct', 'reserve_quelle')   # D2_PERSPEKTIVE_V1: dazu im Eintrag des Platz-Dings (nur mit Schalter)
# D2_GRUND_STATUS_V1 (21.11.2026, V133, Buendel e0812a; Fund des Zweitpruefers e0712d): liefert die Prognose der eigenen PV keine Perspektive, weil sie
# tot, unlesbar oder ohne Teile ist (d2_perspektive: 'grund'), haelt die Delta 2 die Reserve R -- der Grund stand nur in delta2.perspektive.grund,
# delta2_status blieb 'OK'. Jetzt nennt delta2_status denselben Grund in der EINEN Form der Regler-Vorgabe (d2_status_text):
#   'OK \u00b7 Reserve <R> % (Vorgabe: <Grund Regler>)' | '... (Perspektive: <Grund Prognose>)' | '... (Vorgabe: <...>; Perspektive: <...>)'
# Der Status BEGINNT WEITER MIT 'OK': der EcoFlow-Manager (basis.plan.status_ok: startswith 'OK'), der Treiber (basis.treiber ^OK\b ueber die Absicht,
# Stellweg d2 status) und die Karte (schema_picture: roter Punkt nur ohne 'OK' am Anfang) nehmen den Plan weiter; der Waechter liest nur 'AUS: kein
# Zusatzakku'. Hoechstens 200 Zeichen wie jeder Teil-Status, die Klammer bleibt zu (der Grund der Prognose wird gekuerzt, nicht das Ende). Eine
# lesbare Prognose, die nur zu klein ist (ok False ohne grund), ist Betrieb und steht nicht im Status. Schalter aus: der Status wie V132.
# Rueckweg: sed -i 's/^D2_GRUND_STATUS = True/D2_GRUND_STATUS = False/' ~/verteiler_teile/v141/vt_03_ausgabe_z3_z4_z5.py
D2_GRUND_STATUS = True
# D2_SPITZE_GRUND_V1 (21.11.2026, V133, Buendel e0812a; Fund des unabhaengigen Pruefers an V132): die Reserve R geht vor die Spitzen-Reserve fuer den
# Hausakku (D2_SPITZE_V1) -- Entscheidung der Hauptsitzung, Div. 352: die Delta 2 soll nicht leer schlafen. V132 liess delta2.spitze.status dabei still
# auf 'ok' (Replay 1001 Mitschnitte: in 43 Laeufen lieferte sie vorher fuer die Spitze, mit R 0 kWh). Jetzt: ist die Spitze faellig (dem Hausakku fehlt
# etwas zu Z5_D2_SPITZE_KWH), bleibt nach den Spitzen-Vierteln etwas offen, und haelt R (ohne Perspektive, R ueber der Geraete-Untergrenze) Energie
# zurueck, dann sagt spitze.status 'gehalten: Reserve R x % (keine Perspektive), Spitze offen y kWh' und spitze.gehalten_kwh nennt, wie viel davon in der
# Reserve liegt. Gerechnet wird nichts anders. [Widerlegt, wenn der Hausakku in einer echten Nacht an die harte Grenze geht, waehrend die Delta 2 ueber
# R steht -- dann braucht die Spitze Vorrang vor R.]
# Rueckweg: sed -i 's/^D2_SPITZE_GRUND = True/D2_SPITZE_GRUND = False/' ~/verteiler_teile/v141/vt_03_ausgabe_z3_z4_z5.py
D2_SPITZE_GRUND = True
Z5_MODUS = {'off': 'Aus', 'now': 'Schnell', 'minpv': 'Min+PV', 'pv': 'PV', 'smart': 'Smart'}
# V29 AUTO_LADUNG_V1 -- die Ladung ueber den Horizont (Rang b: Auto vor WP, Betreiber 29.09.)
AUTO_EVCC_PORT = 7070         # evcc-Add-on auf dem HA-Host (gemessen 29.09. L1: /api/state ueber den Host aus HASS_URL)
AUTO_EVCC_TIMEOUT_S = 10
AUTO_U_V = 230.0              # evcc rechnet die Leistung als Strom x Phasen x 230 V
AUTO_PLAUS_LO, AUTO_PLAUS_HI = 0.8, 1.25   # Restenergie evcc / ((Ziel - SoC) x Kapazitaet); evcc rechnet ~10 % Ladeverlust ein
AUTO_MODI_PV = ('smart', 'pv', 'minpv')    # evcc 0.316: 'smart' = frueher 'pv'; 'Immer laden' (alwaysCharge) = frueher 'minpv'
AUTO_PMAX_KW = 25.0           # Schranke fuer Mindest- und Hoechstleistung (wie die Ladeleistung in lese_z5)
Z5_KOPF = ['ts', 'ladestand', 'untergrenze', 'frei_kwh', 'auftrag', 'ist', 'empfehlung', 'gleich', 'grund']
# SPEICHER_FUEHRUNG_V1 (V113, 12.11.2026, Block U4b-1): der Zusatzakku ist ein Eintrag von E['speicher'] mit fuehrung 'lieferplan' (Kopf:
# vt_01 SPEICHER_SUMME_V1). lese_z5 haengt die Eintraege an, z5_felder rechnet sie ueber lieferplaene() -- E['z5_in'] traegt kein 'd2' mehr.
#   am Platz zusatzakku  genau EIN Ding, gelesen wie V112 ueber die Rollen des Bausteins d2 (dieselben Fragen, dieselbe Reihenfolge); seine
#                        Kennwerte sind die Code-Werte Z5_D2_* (Kennwerte am Ding oder ein zweites Ding dort: AUSFALL, nie still)
#   ohne Platz           Kennwert fuehrung 'lieferplan': Rolle soc + Kennwerte LIEFERPLAN_KENNWERTE (lese_lieferplan_ding). Pflicht sind
#                        kap_kwh und entlade_kw -- kein Rueckfall auf die Werte des Platz-Dings; Vorgabe (neutral, benannt): entladegrenze_pct 0,
#                        ruheverlust_w 0, stufe_w 0 (stufenlos). Er haelt nichts ueber seine Entladegrenze hinaus zurueck, hat keine eigene
#                        PV-Prognose und keinen Stellweg (modus None): gerechnet, nicht gestellt -- der Ausgang kennt nur den Platz (Block U2).
# Tot ist nicht fehlend: ein Speicher, der da ist und nicht lesbar, bleibt als Eintrag mit 'fehler' in der Liste und bekommt keinen
# Lieferplan. Der Fehlerkanal des Platz-Dings ist delta2_status wie V112 (AUSFALL; der Plan steht); der eines Speichers ohne Platz ist
# E['speicher_ausfall'] -> main haengt ihn an den Status. 'AUS: kein Zusatzakku' sagt delta2_status nur ohne den Baustein d2.
# Ein Rechenfehler im Lieferplan: am Platz FEHLER in delta2_status wie V112, ohne Platz das Attribut lieferplan_fehler (nur dann vorhanden).
# Die Ladegrenze (70 / 100 %) ist ein Stellweg des Dings am Platz: ein Speicher ohne Stellweg bekommt keine.
# Die eine Regel ueber die Liste (lieferplaene): in der Reihenfolge der Liste; jeder Speicher rechnet gegen das Netz des Haushalts, das
# die Speicher vor ihm noch nicht bedienen (belegt); die Spitzen-Reserve fuer den Hausakku (D2_SPITZE) liefert nur einer, und ohne
# Hausspeicher keiner. Ein Speicher (Referenzstandort) rechnet Zeile fuer Zeile wie V112. Ergebnis je Eintrag: E['lieferplaene'] (nicht nach HA);
# nach HA geht wie bisher nur delta2 = der Lieferplan des Dings am Platz. Kein Schalter; Rueckweg: ein --zurueck e1211a.
LIEFERPLAN_KENNWERTE = ('fuehrung', 'kap_kwh', 'entlade_kw', 'entladegrenze_pct', 'ruheverlust_w', 'stufe_w')   # eines Speichers ohne Platz mit Lieferplan
LIEFERPLAN_FELDER = ('soc', 'min', 'p_w', 'p_max', 'leistung_scharf', 'modus', 'status', 'empfehlung', 'balkon_kwh', 'balkon_status')   # eines Eintrags mit fuehrung lieferplan (neben id, platz, fuehrung; ohne Platz dazu kennwerte)
LAST_LIVE = ('laedt', 'kw', 'modus', 'angesteckt')   # LAST_V1 (V114): was lese_z5 vom Auto liest = E['z5_in']['auto'] (diese Reihenfolge)
LAST_FELDER = LAST_LIVE + ('kwh0', 'ladung')   # LAST_V1 (V114): eines Eintrags mit fuehrung last (neben id, platz, fuehrung); ladung = die Antwort von evcc (lese_auto_ladung); tot: nur fehler


def lese_balkon(ha, teile=None):
    """D2_BALKON_V1: Balkon-PV Ost bis morgen Abend (heute Rest + morgen, kWh) -> (kWh oder None, Status). Wirft nie.
    D2_PERSPEKTIVE_V1: teile = ein Woerterbuch, in das die beiden gelesenen Werte kommen ({rest, morgen}, nur wenn beide gelten)."""
    try:
        w = [f(ha.state(ent(r_))['state'], ent(r_).split('.')[-1]) for r_ in Z5_D2_BALKON_E]
        if not all(0.0 <= x <= 20.0 for x in w):
            raise RuntimeError('ausserhalb 0..20 kWh: %s' % w)
        if teile is not None:   # D2_PERSPEKTIVE_V1: dieselben Fragen, die Teile fuer das Fenster bis zum naechsten Abend
            teile.update(rest=w[0], morgen=w[1])
        return round(sum(w), 3), 'OK'
    except Exception as e:
        return None, ('AUSFALL: %s' % e)[:120]


def lese_d2_reserve(ha):
    """D2_PERSPEKTIVE_V1: der Regler der Reserve -> (Wert, 'HA') oder (None, Grund). Wirft nie; die Vorgabe setzt d2_reserve().
    EINSTELLUNG_V1 (V140): ueber basis.anlage.einstellung('d2_reserve_pct', lesen) -- Overlay der App -> (Wert, 'App'), Regler -> (Wert, 'HA'), sonst
    (None, Grund im Wortlaut von V139); die Vorgabe des Katalogs setzt d2_reserve()."""
    try:
        eid = ent(Z5_D2_RESERVE_E)
    except Exception as e:
        if _EINSTELLUNG:   # EINSTELLUNG_V1: ohne Regler gilt ein Wert der App trotzdem
            try:
                w_, q_, _f = es_lesen(ha, 'd2_reserve_pct')
                if q_ == 'app':
                    return w_, 'App'
            except Exception:
                pass
        return None, ('Regler fehlt im Katalog (%s)' % type(e).__name__)[:80]
    if _EINSTELLUNG:   # EINSTELLUNG_V1: Overlay > Regler > Vorgabe; Gruende wie V139
        try:
            w_, q_, f_ = es_lesen(ha, 'd2_reserve_pct', zahl=lambda s_: f(s_, eid.split('.')[-1]))
        except Exception as e:
            return None, ('Einstellung unlesbar: %s' % e)[:80]
        if q_ == 'rolle':
            return w_, 'HA'
        if q_ == 'app':
            return w_, 'App'
        if f_ is not None and f_[0] == 'bereich':
            return None, 'Regler %g %% ausserhalb %g..%g' % f_[1:]
        return None, ('Regler unlesbar: %s' % es_grund(f_))[:80]
    try:
        v = f(ha.state(eid)['state'], eid.split('.')[-1])
    except Exception as e:
        return None, ('Regler unlesbar: %s' % e)[:80]
    if not (Z5_D2_RESERVE_MIN <= v <= Z5_D2_RESERVE_MAX):
        return None, 'Regler %g %% ausserhalb %g..%g' % (v, Z5_D2_RESERVE_MIN, Z5_D2_RESERVE_MAX)
    return v, 'HA'


def d2_reserve(d2):
    """D2_PERSPEKTIVE_V1: -> (R in %, 'HA' oder Grund). Rein. Es gilt nur ein gelesener Wert im Bereich; sonst die Vorgabe Z5_D2_MIN_OHNE_SONNE
    mit Grund -- nie 0, nie still."""
    r_, q_ = d2.get('reserve_pct'), d2.get('reserve_quelle')
    if q_ == 'HA' and isinstance(r_, (int, float)) and not isinstance(r_, bool) and Z5_D2_RESERVE_MIN <= r_ <= Z5_D2_RESERVE_MAX:
        return float(r_), 'HA'
    if _EINSTELLUNG and q_ == 'App' and isinstance(r_, (int, float)) and not isinstance(r_, bool):   # EINSTELLUNG_V1 (V140): der Wert der App (Bereich prueft basis.anlage)
        return float(r_), 'App'
    return (_d2_vorgabe() if _EINSTELLUNG else Z5_D2_MIN_OHNE_SONNE), (str(q_) if q_ and q_ != 'HA' else 'Regler nicht gelesen')[:80]


def _d2_vorgabe():
    """EINSTELLUNG_V1 (V140): die Vorgabe der Reserve aus dem Katalog (Einstellung d2_reserve_pct); ohne Katalog-Eintrag der Code-Wert von V139."""
    try:
        return es_vorgabe('d2_reserve_pct')
    except Exception:
        return Z5_D2_MIN_OHNE_SONNE


def d2_perspektive(d2, jetzt, K):
    """D2_PERSPEKTIVE_V1: -> {reserve_pct, reserve_quelle, balkon_kwh, fenster, bis, bedarf_kwh, faktor, ok[, grund]}. Rein; ohne lesbare Teile
    der Prognose ok False mit Grund (sie haelt R)."""
    r_, q_ = d2_reserve(d2)
    morgen_ = jetzt.hour >= Z5_D2_FENSTER_H
    abend_ = _fest(jetzt.astimezone(TZ).replace(hour=Z5_D2_ABEND_H, minute=0, second=0, microsecond=0, fold=0) + dt.timedelta(days=1 if morgen_ else 0))
    h_ = max(0.0, (abend_ - jetzt).total_seconds() / 3600.0)
    bt_ = d2.get('balkon_teile'); kwh_ = None; grund_ = None
    try:
        w_ = [bt_['rest'], bt_['morgen']]
        if not all(isinstance(x_, (int, float)) and not isinstance(x_, bool) and 0.0 <= x_ <= 20.0 for x_ in w_):
            raise ValueError(w_)
        kwh_ = w_[0] + (w_[1] if morgen_ else 0.0)
    except Exception:
        st_ = str(d2.get('balkon_status') or '')
        grund_ = ('Prognose der eigenen PV unlesbar: %s' % (st_ if st_ and st_ != 'OK' else 'keine Teile (heute Rest, morgen)'))[:100]
    mn_ = max(d2['min'], K['schutz_pct']) if (_SPEICHER_SCHUTZ and 'schutz_pct' in K) else d2['min']   # SPEICHER_SCHUTZ_V1 (V141): geliefert wird nur bis S, nachgefuellt ab S
    bedarf_ = max(0.0, r_ - mn_) / 100.0 * K['kap_kwh'] + d2_standby_kwh(r_, h_, K)
    p_ = {'reserve_pct': r_, 'reserve_quelle': q_, 'balkon_kwh': None if kwh_ is None else round(kwh_, 3), 'fenster': 'heute Rest + morgen' if morgen_ else 'heute Rest',
          'bis': iso(abend_), 'bedarf_kwh': round(bedarf_, 3), 'faktor': Z5_D2_PERSPEKTIVE_FAKTOR,
          'ok': kwh_ is not None and kwh_ * Z5_D2_PERSPEKTIVE_FAKTOR >= bedarf_ - 1e-9}
    if grund_:
        p_['grund'] = grund_
    return p_


def d2_status_text(pp, status, sc=None):
    """D2_GRUND_STATUS_V1 (V133): der Fehlerkanal der Reserve in delta2_status. pp = delta2.perspektive, status = der bisherige Status. Rein, wirft nie.
    Nur ein Status, der genau 'OK' ist, wird ergaenzt (AUS / AUSFALL / FEHLER bleiben, wie sie sind): Regler nicht aus HA -> 'Vorgabe: <Grund>' (wie
    V132), Prognose der eigenen PV ohne Perspektive mit Grund -> 'Perspektive: <Grund>' -- eine Form, beginnt mit 'OK', hoechstens 200 Zeichen.
    SPEICHER_SCHUTZ_V1 (V141): sc = delta2.schutz -- dahinter ' \u00b7 Schutz S %' und der Klartext in Klammern (Nachladen, Tiefstand, Fehlerkanal), in
    derselben Form auch ohne Grund der Reserve ('OK \u00b7 Reserve R % \u00b7 Schutz S % (...)'); gekuerzt wird nur der Grund der Prognose."""
    try:
        if not isinstance(pp, dict) or str(status) != 'OK':
            if isinstance(sc, dict) and str(status) == 'OK':   # ohne Perspektive (ein Speicher ohne den Schalter D2_PERSPEKTIVE)
                return ('OK' + ss_schwanz(sc))[:200]
            return status
        t_ = []
        if pp.get('reserve_quelle') != 'HA':
            t_.append('Vorgabe: %s' % pp.get('reserve_quelle'))
        kopf_ = 'OK \u00b7 Reserve %g %% (' % pp['reserve_pct']
        if D2_GRUND_STATUS and pp.get('grund'):   # D2_GRUND_STATUS_V1
            t_.append('Perspektive: %s' % pp['grund'])
        sw_ = ss_schwanz(sc) if isinstance(sc, dict) else ''   # SPEICHER_SCHUTZ_V1
        if not t_:
            return status if not sw_ else ('OK \u00b7 Reserve %g %%' % pp['reserve_pct'] + sw_)[:200]
        return (kopf_ + '; '.join(t_))[:199 - len(sw_)] + ')' + sw_   # hoechstens 200, die Klammer bleibt zu (gekuerzt wird hinten: der Grund der Prognose)
    except Exception as e_:   # der Plan steht; der Kanal nennt den eigenen Fehler und beginnt mit OK
        return ('OK \u00b7 Reserve (Status unlesbar: %s)' % type(e_).__name__)[:200]


def ss_schwanz(sc):
    """SPEICHER_SCHUTZ_V1 (V141): ' \u00b7 Schutz S %' + ' (Klartext)' -- hoechstens 120 Zeichen. Rein."""
    t_ = str(sc.get('text') or '')
    return (' \u00b7 Schutz %g %%' % sc.get('pct', 0) + (' (%s)' % t_[:100] if t_ else ''))[:120]


class _WertFehlt(RuntimeError):
    """GRUND_KLAR_V1: Home Assistant kennt die Entity, hat aber keinen Wert, oder kennt sie nicht (HTTP 404)."""


def auto_frage(ha, rolle, was):
    """GRUND_KLAR_V1: Zustand der Rolle; ohne Wert _WertFehlt mit einem Satz, den ein Mensch versteht. Jeder andere Fehler bleibt, wie er ist."""
    e_ = ent(rolle); satz = 'die Wallbox meldet nicht, %s' % was if was.startswith('ob ') else '%s der Wallbox fehlt' % was
    try:
        w_ = ha.state(e_)['state']
    except RuntimeError as x_:
        if 'HTTP 404' not in str(x_): raise
        raise _WertFehlt('%s (%s gibt es in Home Assistant nicht)' % (satz, e_))
    if w_ is None or w_ in _TOT_STATE: raise _WertFehlt(satz)
    return w_


def lese_z5(ha, E):
    """V15: Auto (evcc) und Delta 2 lesen -> E['z5_in'], E['auto_kwh0']. Wirft NIE: fehlt etwas, rechnet der Plan ohne Auto
    (wie V14) und der Grund steht im Status (AUSFALL). V106 ANLAGE_BAUSTEINE_V1: ohne den Baustein auto bzw. d2 wird nichts gelesen,
    der Status sagt 'AUS: ...' (kein Fehler, das Teil gibt es hier nicht).
    SPEICHER_FUEHRUNG_V1 (V113): der Zusatzakku wird ein Eintrag von E['speicher'] (fuehrung lieferplan) statt z['d2']; ein toter bleibt
    als Eintrag mit 'fehler' in der Liste. Danach die Speicher ohne Platz mit Lieferplan (je eine Frage: soc)."""
    z = {'auto_status': 'OK', 'delta2_status': 'OK', 'auto': None}
    if not isinstance(E.get('speicher'), list):   # ein Aufruf ohne lese_eingaenge davor (Selbsttest): die Liste beginnt hier
        E['speicher'] = []
    _zd = None
    _ad = None; last_ = []   # LAST_V1 (V114): das Auto als Eintrag der Liste, angehaengt am Ende (grenzen, lieferplan, last)
    E['auto_kwh0'] = 0.0
    try:
        if not hat('auto') and auto_nur_gemessen():   # AUTO_GEMESSEN_V1 (V156)
            _ad = last_platz_ding(); live_, kwh_ = auto_gemessen_lesen(ha)
            last_.append(last_eintrag_platz(_ad, live_, kwh_)); raise _OhneBaustein('OK')
        if not hat('auto'):
            raise _OhneBaustein('AUS: kein Auto an diesem Standort (Baustein auto)')
        _ad = last_platz_ding()   # LAST_V1 (V114): am Standort gefragt, keine Frage an HA
        ch, kw = auto_frage(ha, 'auto.laedt', 'ob das Auto l\u00e4dt'), auto_frage(ha, 'auto.w', 'die Ladeleistung')
        try: mo = auto_frage(ha, 'auto.modus', '')
        except _WertFehlt: mo = 'unbekannt'   # GRUND_KLAR_V1: ohne den Lademodus steht das Auto trotzdem im Plan; bis V161 fiel es weg oder hiess "Modus unavailable"
        try: co = auto_frage(ha, 'auto.verbunden', '')
        except _WertFehlt: co = ch; E['auto_stecker_fehlt'] = ch != 'on'   # was laedt, ist angesteckt; sonst ist es unbekannt
        kw_f = f(kw, 'Ladeleistung')
        if not -0.05 <= kw_f <= 25.0:   # im Leerlauf misst mancher Zaehler ein paar Watt unter null
            raise RuntimeError('Ladeleistung %s kW ausserhalb 0..25' % kw)
        kw_f = max(0.0, kw_f)
        laedt = ch == 'on' and kw_f > 0.05
        last_.append(last_eintrag_platz(_ad, {'laedt': laedt, 'kw': round(kw_f, 2), 'modus': str(mo), 'angesteckt': co == 'on'}, kw_f * DT_H if laedt else 0.0))
    except _OhneBaustein as e:
        z['auto_status'] = str(e)
    except Exception as e:
        z['auto_status'] = ('AUSFALL: %s -- Plan ohne Auto' % grund_klar(e))[:200]
        last_.append({'id': (_ad or {}).get('id') or 'auto', 'platz': 'auto', 'fuehrung': 'last', 'fehler': z['auto_status']})   # LAST_V1 (V114): tot ist nicht fehlend
    try:
        if not hat('d2'):
            if _NACHLADEN:   # NACHLADEN_GEMESSEN_V1
                _zd = lieferplan_platz_ding()
                _eg = lese_nur_nachladen(ha, _zd)
                if _eg is not None:
                    E['speicher'].append(_eg)
                    raise _OhneBaustein('AUS: kein Zusatzakku, den die App stellt; sie l\u00e4dt ihn nur nach')
            raise _OhneBaustein('AUS: kein Zusatzakku an diesem Standort (Baustein d2)')
        _zd = lieferplan_platz_ding()   # SPEICHER_FUEHRUNG_V1 (V113): am Standort gefragt, keine Frage an HA
        d2 = {'soc': f(ha.state(ent('d2.soc'))['state'], 'zusatzakku_soc'),
              'min': f(ha.state(ent('d2.min_pct'))['state'], 'zusatzakku_entladegrenze'),
              'p_w': f(ha.state(ent('d2.last_w'))['state'], 'zusatzakku_leistung'),
              'p_max': lese_d2_pmax(ha),   # V59 D2_DAEMPF_V1: die Grenze, nicht der gerade gestellte Wert
              'leistung_scharf': os.path.exists(Z5_D2_LEISTUNG_OK),   # V59: erst mit der Marke des Managers
              'modus': ha.state(ent('d2.modus'))['state'],
              'status': ha.state(ent('d2.status'))['state'],
              'empfehlung': ha.state(ent('aus.ecoflow_empfehlung'))['state']}
        if not (0.0 <= d2['soc'] <= 100.0 and 0.0 <= d2['min'] <= 100.0):
            raise RuntimeError('Ladestand %s / Untergrenze %s ausserhalb 0..100' % (d2['soc'], d2['min']))
        _bt = {} if D2_PERSPEKTIVE else None   # D2_PERSPEKTIVE_V1
        d2['balkon_kwh'], d2['balkon_status'] = lese_balkon(ha, _bt)   # D2_BALKON_V1, wirft nie
        if D2_PERSPEKTIVE:   # D2_PERSPEKTIVE_V1: die Teile der Prognose und die Reserve (eine Frage mehr, nach den bisherigen; wirft nie)
            d2['balkon_teile'] = _bt or None
            d2['reserve_pct'], d2['reserve_quelle'] = lese_d2_reserve(ha)
        if _NACHLADEN:   # NACHLADEN_V1 (V141): nur mit eingetragenem Ladeschalter zwei Fragen mehr (sein Kontakt, der AC-Eingang) -- ohne ihn E wie V140
            try:
                _ac = ent('d2.ac_in_w')
            except Exception:
                _ac = None
            _li = ss_ladeweg_lesen(ha, (_zd or {}).get('id') or 'zusatzakku', _ac)
            if _li is not None:
                d2['ladeweg_ist'] = _li
        E['speicher'].append(lieferplan_eintrag_platz(_zd, d2))
    except _OhneBaustein as e:
        z['delta2_status'] = str(e)
    except Exception as e:
        z['delta2_status'] = ('AUSFALL: %s' % grund_klar(e))[:200]
        E['speicher'].append({'id': (_zd or {}).get('id') or 'zusatzakku', 'platz': 'zusatzakku', 'fuehrung': 'lieferplan', 'fehler': z['delta2_status']})   # tot ist nicht fehlend
    aus_ = []
    try:
        frei_ = lieferplan_dinge_frei()
    except Exception as e:   # fehlerhafte dinge: lese_eingaenge hat davor schon abgebrochen; hier nur, damit lese_z5 nie wirft
        frei_ = []; aus_.append(('Zusatzakku ohne Platz AUSFALL: %s' % e)[:120])
    for d_ in frei_:
        try:
            E['speicher'].append(lese_lieferplan_ding(ha, d_))
        except Exception as e:
            E['speicher'].append({'id': d_.get('id'), 'platz': None, 'fuehrung': 'lieferplan', 'fehler': ('AUSFALL: %s' % e)[:200]})
            aus_.append('Zusatzakku %s AUSFALL' % d_.get('id'))
    try:   # LAST_V1 (V114): ein Auto ohne Platz hat keinen Leser (seine Rollen gehoeren zum Platz auto) -- ein Fehler des Standorts mit seiner id
        for d_ in last_dinge_frei():
            last_.append({'id': d_.get('id'), 'platz': None, 'fuehrung': 'last', 'fehler': 'AUSFALL: Auto %s ohne Platz -- ein Auto liest der Verteiler nur am Platz auto' % d_.get('id')})
    except Exception as e:   # fehlerhafte dinge: lese_eingaenge hat davor schon abgebrochen; hier nur, damit lese_z5 nie wirft
        aus_.append(('Auto ohne Platz AUSFALL: %s' % e)[:120])
    E['speicher'].extend(last_)
    if aus_:
        E['speicher_ausfall'] = ' . '.join(aus_)[:160]   # der Fehlerkanal der Speicher ohne Platz: main haengt ihn an den Status
    last_felder(E, z)   # LAST_V1 (V114): die Felder des Kerns aus der Liste
    E['z5_in'] = z
    return z


def last_eintraege(E):
    """LAST_V1 (V114): -> die Eintraege von E['speicher'] mit fuehrung last (die Autos), in der Reihenfolge der Liste."""
    return [e for e in (E.get('speicher') or []) if isinstance(e, dict) and e.get('fuehrung') == 'last']


def last_mehr_text(L):
    """LAST_V1 (V114): der Text fuer ab 2 Autos: Zahl und ids."""
    return '%d Autos (%s): ein Auto je Standort' % (len(L), ', '.join(str(e.get('id')) for e in L))


def last_felder(E, z):
    """LAST_V1 (V114): die eine Regel ueber die Eintraege mit fuehrung last -> die Felder, mit denen der unveraenderte Kern rechnet:
    z['auto'] (LAST_LIVE), z['auto_status'] und E['auto_kwh0'] (E['auto_ladung'] setzt lese_auto_ladung nach derselben Regel).
    0 Autos: kein Auto, der Status bleibt, wie er gelesen wurde (AUS ohne Baustein) . 1 ohne Fehler: seine Felder, unveraendert zugewiesen
    . 1 mit Fehler (tot): sein Fehler ist der Status, Plan ohne Auto . ab 2: AUSFALL mit den ids, Plan ohne Auto -- eine Summe zweier
    Ladepunkte kennt der Kern nicht (widerlegt: ein Standort mit zwei Autos an zwei Ladepunkten; dann je Auto ein Profil im Kern). Wirft nie."""
    L = last_eintraege(E)
    z['auto'] = None; E['auto_kwh0'] = 0.0
    if not L:
        return
    if len(L) >= 2:
        z['auto_status'] = ('AUSFALL: %s -- Plan ohne Auto' % last_mehr_text(L))[:200]; return
    e = L[0]
    if e.get('fehler'):
        z['auto_status'] = str(e['fehler'])[:200]; return
    z['auto_status'] = 'OK'; z['auto'] = {k_: e[k_] for k_ in LAST_LIVE}; E['auto_kwh0'] = e['kwh0']


# AUTO_GEMESSEN_V1 (V156): der Baustein auto heisst 'evcc fuehrt die Wallbox'. Ein Haus, das seine Wallbox (oder den Zaehler vor dem Ladekabel) nur misst, hat ihn aus --
# bis V155 stand darum 'kein Auto' im Plan, waehrend es lud. Jetzt zaehlt die gemessene Ladung im laufenden Viertel und, wenn die Restmenge bekannt ist (auto.rest_kwh), bis sie
# geladen ist, mit der gemessenen Leistung. Gestellt wird nichts: beide Stellwege von evcc verlangen weiter den Baustein.
AUTO_MODUS_GEMESSEN = 'gemessen'


def _auto_rolle(k_):
    """AUTO_GEMESSEN_V1: -> die Entity der Rolle oder None, wenn der Standort sie nicht hat."""
    try:
        return ent(k_)
    except LookupError:
        return None


def auto_nur_gemessen():
    """AUTO_GEMESSEN_V1: True, wenn am Platz auto ein Ding mit gemessener Ladeleistung steht. Der Aufrufer fragt vorher den Baustein."""
    return last_platz_ding() is not None and _auto_rolle('auto.w') is not None


def auto_gemessen_lesen(ha):
    """AUTO_GEMESSEN_V1: -> (Felder LAST_LIVE, kWh des laufenden Viertels). Wirft, wenn die Leistung nicht lesbar ist (dann AUSFALL wie bei evcc); Stecker ist freiwillig."""
    kw_ = f(ha.state(ent('auto.w'))['state'], 'Ladeleistung')
    if not -0.05 <= kw_ <= 50.0:   # wie der Katalog: ein Zaehler rauscht um 0
        raise RuntimeError('Ladeleistung %s kW ausserhalb 0..50' % kw_)
    kw_ = max(0.0, kw_)
    laedt = kw_ > 0.05; an_ = None
    if _auto_rolle('auto.verbunden') is not None:
        try:
            an_ = {'on': True, 'off': False}.get(str(ha.state(ent('auto.verbunden'))['state']))
        except Exception:
            an_ = None
    return {'laedt': laedt, 'kw': round(kw_, 2), 'modus': AUTO_MODUS_GEMESSEN, 'angesteckt': laedt if an_ is None else (an_ or laedt), 'stecker': an_}, kw_ * DT_H if laedt else 0.0


def auto_gemessen_ladung(ha, E, jetzt=None):
    """AUTO_GEMESSEN_V1: -> dict wie auto_ladung_lesen. Laedt es und ist die Restmenge lesbar, steht sie mit der gemessenen Leistung im Plan (Modus now: niemand bremst sie).
    Wirft nie."""
    A = {'status': 'RUECKFALL: nur gemessen, Restmenge unbekannt -- nur das laufende Viertel', 'angesteckt': False, 'rest_kwh': 0.0}
    try:
        e = next((x_ for x_ in last_eintraege(E) if not x_.get('fehler')), None)
        if e is None:
            return dict(A, status='RUECKFALL: Wallbox nicht lesbar')
        A['angesteckt'] = bool(e['angesteckt'])
        if not e['laedt']:
            return dict(A, status='OK: laedt nicht')
        r_ = None
        if _auto_rolle('auto.rest_kwh') is not None:
            try:
                r_ = f(ha.state(ent('auto.rest_kwh'))['state'], 'Restmenge')
            except Exception:
                r_ = None
        L_ = {'laedt': True, 'modus': 'now', 'p_max_kw': e['kw'], 'p_min_kw': e['kw'],
              'fahrzeug': '', 'soc': None, 'ziel': None, 'preisgrenze': None, 'immer': False, 'prio_soc': None, 'plan_von': None, 'plan_bis': None, 'kap_kwh': None}
        if r_ is None:   # LADUNG_GELERNT_V1 (V158): keine Restmenge -- die bisherigen Ladungen sagen, wie lange es etwa noch laedt
            return dict(L_, **A) if e['kw'] >= _LG_MIN_KW and lg_schaetzen(A, 'gemessen', jetzt or now_tz()).get('geschaetzt') else A
        if not 0.0 < r_ <= 200.0:   # der Sensor nennt keine (0 = gleich voll): er gilt, nicht die Schaetzung
            return A
        A.update(dict(L_, status='OK: noch %.1f kWh mit %.1f kW (gemessen)' % (r_, e['kw']), rest_kwh=round(r_, 2)))
        return A
    except Exception:
        return A


# ---------------- V158 (22.12.2026, Thread 'Autos ohne steuerbare Wallbox einplanen', BAU_2026-12-77) ----------------
# LADUNG_GELERNT_V1: laedt ein Auto und niemand nennt die Restmenge (Ladekabel mit Zaehler, nur gemessene Wallbox, evcc ohne Ladestand des Fahrzeugs), stand bis V157 nur das
#   laufende Viertel im Plan -- der Rest sah aus wie freie Sonne und voller Akku. Jetzt merkt sich ein scharfer Lauf je Auto die letzten Ladungen (~/verteiler/ladungen.json) und
#   der Plan nimmt an, dass diese so gross wird wie die mittlere der bisherigen (ab zwei; darueber hinaus die groesste). Gestellt wird nichts. Nennt evcc die Restmenge, gilt evcc.
#   Ohne die Datei rechnet der Plan wie V157. Eine Ladung endet nach 2 h ohne Strom (Pausen im Sonnenmodus gehoeren dazu); unter 1 kWh zaehlt nicht.
#   Widerlegt, wenn die geschaetzte Restmenge bei mehr als der Haelfte der Ladungen um mehr als die Haelfte danebenliegt.
# ZWEITES_AUTO_V1: kennt evcc mehr Autos als Ladepunkte, nennt der Plan, wann nach der laufenden Ladung noch Sonne fuer das andere uebrig ist, und ein Ladeziel des Autos, das
#   gerade nicht steckt. Nur Text (kein Attribut: die Meldung an HA steht am Referenzstandort an der 16-kB-Grenze), die Rechnung aendert sich nicht: evcc nennt fuer ein nicht angestecktes Auto keinen Ladestand (0.321.1).
# Rueckweg: sed -i 's/^_LADUNG_GELERNT = True/_LADUNG_GELERNT = False/;s/^_ZWEITES_AUTO = True/_ZWEITES_AUTO = False/' verteiler_teile/v163/vt_03_ausgabe_z3_z4_z5.py
_LADUNG_GELERNT = True
_ZWEITES_AUTO = True
_LG_FASSUNG = 'LADUNGEN_V1'
_LG_DATEI = None          # None = ~/verteiler/ladungen.json; der Selbsttest setzt einen eigenen Pfad
_LG_PAUSE_H = 2.0         # so lange ohne Strom: die Ladung ist zu Ende
_LG_LUECKE_H = 0.75       # laenger als das zwischen zwei Laeufen: die Luecke zaehlt nicht als Ladung
_LG_MIN_KW = 1.0          # darunter laedt kein Auto (Auslaufen, Dauerverbrauch am Zaehler): weder lernen noch schaetzen
_LG_MIN_KWH = 1.0         # kleinere Ladungen (Vorheizen, Wackler) zaehlen nicht
_LG_ZAHL = 10             # so viele Ladungen je Auto
_LG_AB = 2                # ab so vielen schaetzt der Plan
_ZA_MIN_KWH = 2.0         # Sonne nach der laufenden Ladung, ab der sich das Umstecken lohnt


def lg_pfad():
    return _LG_DATEI or os.path.join(HOME, 'verteiler', 'ladungen.json')


def lg_lesen():
    """LADUNG_GELERNT_V1: -> {schluessel: {kwh: [..], lauf: {seit, letzt, kwh, lp, ruhe}}} ({} fehlt/kaputt/fremd). Wirft nie."""
    try:
        with open(lg_pfad(), encoding='utf-8') as fh:
            j_ = json.load(fh)
        if isinstance(j_, dict) and j_.get('fassung') == _LG_FASSUNG and isinstance(j_.get('autos'), dict):
            return {str(k_): v_ for k_, v_ in j_['autos'].items() if isinstance(v_, dict)}
    except Exception:
        pass
    return {}


def lg_lauf(e_, jetzt):
    """LADUNG_GELERNT_V1: -> die laufende Ladung eines Eintrags {seit, letzt, kwh, lp} oder None (keine, zu Ende, unlesbar). Rein, wirft nie."""
    try:
        l_ = e_['lauf']; h_ = (jetzt - dt.datetime.fromisoformat(l_['letzt'])).total_seconds() / 3600.0
        return {'seit': str(l_['seit']), 'letzt': str(l_['letzt']), 'kwh': max(0.0, float(l_['kwh'])), 'lp': str(l_.get('lp') or ''), 'ruhe': str(l_.get('ruhe') or l_['letzt'])} if 0.0 <= h_ <= _LG_PAUSE_H else None
    except Exception:
        return None


def lg_kwh(e_):
    """LADUNG_GELERNT_V1: die abgeschlossenen Ladungen eines Eintrags in kWh. Eine laufende, die laenger als _LG_PAUSE_H her ist, schliesst lg_merken ab."""
    L_ = e_.get('kwh') if isinstance(e_, dict) else None
    return [float(x_) for x_ in (L_ if isinstance(L_, list) else []) if isinstance(x_, (int, float)) and not isinstance(x_, bool) and _LG_MIN_KWH <= x_ <= 200.0][-_LG_ZAHL:]


def lg_rest(key, jetzt, D=None):
    """LADUNG_GELERNT_V1: -> (geschaetzte Restmenge kWh, Zahl der Ladungen) oder None. Die laufende Ladung wird so gross wie die mittlere; ist sie das schon, wie die groesste."""
    if D is None and lern_aus('alles'):   # LERN_AUS_V1: das ganze Lernen ist angehalten
        return None
    e_ = (lg_lesen() if D is None else D).get(str(key)) or {}
    L_ = sorted(lg_kwh(e_))
    if not _LADUNG_GELERNT or len(L_) < _LG_AB:
        return None
    m_ = L_[len(L_) // 2] if len(L_) % 2 else (L_[len(L_) // 2 - 1] + L_[len(L_) // 2]) / 2.0
    l_ = lg_lauf(e_, jetzt); da_ = l_['kwh'] if l_ else 0.0
    r_ = next((x_ - da_ for x_ in (m_, L_[-1]) if x_ - da_ >= 0.5), None)
    return None if r_ is None else (round(r_, 2), len(L_))


def lg_schluessel(A, titel=None):
    """LADUNG_GELERNT_V1: je Auto ein Schluessel: das Fahrzeug aus evcc, sonst der Ladepunkt."""
    return 'fzg:%s' % A['fahrzeug'] if A.get('fahrzeug') else 'lp:%s' % (_ladepunkt_slug(str(titel or '')[:40]) or '1')


def lg_schaetzen(A, key, jetzt, D=None):
    """LADUNG_GELERNT_V1: traegt die geschaetzte Restmenge in die Antwort A ein (rest_kwh, status OK, geschaetzt True), sonst bleibt A. Wirft nie."""
    try:
        r_ = lg_rest(key, jetzt, D)
        if r_ is not None:
            A.update(rest_kwh=r_[0], geschaetzt=True, status='OK: noch etwa %.1f kWh (gesch\u00e4tzt aus %d Ladungen)' % r_)
    except Exception:
        pass
    return A


def lg_evcc(A, lp):
    """LADUNG_GELERNT_V1: evcc fuehrt die Wallbox, kennt aber Auto oder Ladestand nicht. Eine Energiemenge aus evcc (Ladegrenze in kWh, chargeRemainingEnergy in Wh) gilt; sonst die
    Schaetzung, solange es laedt -- oder evcc eine begonnene Ladung gerade selbst anhaelt (enabled false: Wolke), sonst spraenge der Plan mit jeder Wolke. Wirft nie."""
    try:
        r_ = _auto_zahl(lp.get('chargeRemainingEnergy')); kw_ = _auto_zahl(lp.get('chargePower'))
        if (_auto_zahl(lp.get('limitEnergy')) or 0.0) > 0.0 and r_ is not None and 0.0 < r_ / 1000.0 <= 200.0:
            A.update(rest_kwh=round(r_ / 1000.0, 2), status='OK: noch %.1f kWh (evcc, ohne Ladestand)' % (r_ / 1000.0), ohne_soc=True)
            return A
        key, j_ = lg_schluessel(A, lp.get('title')), now_tz()
        if A['laedt'] and (kw_ is None or kw_ / 1000.0 >= _LG_MIN_KW) or (not A['laedt'] and lp.get('enabled') is False and A['modus'] in AUTO_MODI_PV and lg_lauf(lg_lesen().get(key) or {}, j_)):
            return lg_schaetzen(A, key, j_)
    except Exception:
        pass
    return A


def lg_autos(E):
    """LADUNG_GELERNT_V1: -> [(Schluessel, kW jetzt, angesteckt, Ladepunkt)] aller Autos dieses Laufs; angesteckt None, wo es niemand misst. Ein unlesbares Auto fehlt."""
    if E.get('ladepunkte'):
        return [(lg_schluessel(e_['ladung'], e_['titel']), float(e_['live']['kw']) if e_['live']['laedt'] else 0.0, bool(e_['live']['angesteckt']), lg_schluessel({}, e_['titel'])) for e_ in E['ladepunkte'] if not e_['fehler']]
    L_ = [e_ for e_ in last_eintraege(E) if not e_.get('fehler')]
    if len(L_) != 1:
        return []
    e_ = L_[0]; A = E.get('auto_ladung') or {}; kw_ = float(e_['kw']) if e_['laedt'] else 0.0
    if e_.get('modus') == AUTO_MODUS_GEMESSEN:
        return [('gemessen', kw_, e_.get('stecker'), 'gemessen')]
    if 'fahrzeug' not in A:   # evcc nicht gelesen: wessen Ladung das ist, weiss niemand
        return []
    return [(lg_schluessel(A, A.get('lp_titel')), kw_, bool(A['angesteckt']), lg_schluessel({}, A.get('lp_titel')))]   # der Stecker aus evcc, nicht aus HA (dort heisst tot auch aus)


def lg_ende(e_):
    """LADUNG_GELERNT_V1: die laufende Ladung eines Eintrags zu den letzten legen."""
    l_ = e_.pop('lauf', None); neu = []
    try:
        neu = [round(float(l_['kwh']), 2)]
    except Exception:
        pass
    e_['kwh'] = lg_kwh({'kwh': lg_kwh(e_) + neu})


def lg_merken(E, jetzt):
    """LADUNG_GELERNT_V1 (nur ein scharfer Lauf): die laufende Ladung fortschreiben, eine beendete zu den letzten legen -> Text. Schreibt nur, wenn sich etwas aendert. Wirft nie."""
    try:
        D = lg_lesen(); vorher = json.dumps(D, sort_keys=True); da_ = lg_autos(E)
        ab_ = {lp_ for _k, kw_, s_, lp_ in da_ if s_ is False and kw_ < _LG_MIN_KW}   # abgesteckt: evcc nennt dann auch das Auto nicht mehr, darum je Ladepunkt
        for e_ in D.values():   # beendet: 2 h ohne Strom, oder abgesteckt
            if 'lauf' in e_:
                l_ = lg_lauf(e_, jetzt)
                if l_ is None or l_['lp'] in ab_:
                    lg_ende(e_)
                elif any(lp_ == l_['lp'] and kw_ < _LG_MIN_KW for _k, kw_, _s, lp_ in da_):
                    e_['lauf']['ruhe'] = iso(jetzt)   # Pause: die Zeit bis hier zaehlt nicht als Ladung
        for k_, kw_, _s, lp_ in da_:
            if kw_ < _LG_MIN_KW:
                continue
            if lg_lauf(D.get(k_) or {}, jetzt) is None:   # erkennt evcc das Auto erst nach einer Weile (oder verliert es), bleibt es eine Ladung
                for a_ in [x_ for x_ in D if x_ != k_ and (lg_lauf(D[x_], jetzt) or {}).get('lp') == lp_]:
                    if k_.startswith('lp:'):
                        k_ = a_
                    elif a_.startswith('lp:'):
                        D.setdefault(k_, {'kwh': []})['lauf'] = D[a_].pop('lauf')
                    else:
                        lg_ende(D[a_])
                    break
            e_ = D.setdefault(k_, {'kwh': []}); l_ = lg_lauf(e_, jetzt)
            h_ = (jetzt - max(dt.datetime.fromisoformat(l_['letzt']), dt.datetime.fromisoformat(l_['ruhe']))).total_seconds() / 3600.0 if l_ else 0.0
            if l_ and l_['seit'] == l_['letzt'] and h_ <= _LG_LUECKE_H:   # KLEINES_53_V1: auch das Viertel VOR dem ersten Lauf (sonst fehlt jeder Ladung eines: 19,4 statt 22 kWh). Erst beim zweiten Lauf: ein einzelnes Aufblitzen ist keine Ladung
                h_ += DT_H
            e_['lauf'] = {'seit': l_['seit'] if l_ else iso(jetzt), 'letzt': iso(jetzt), 'lp': lp_, 'kwh': round((l_['kwh'] if l_ else 0.0) + (kw_ * h_ if h_ <= _LG_LUECKE_H else 0.0), 3)}
        D = {k_: e_ for k_, e_ in D.items() if 'lauf' in e_ or lg_kwh(e_)}
        if json.dumps(D, sort_keys=True) == vorher:
            return 'Ladungen gleich'
        p_ = lg_pfad(); os.makedirs(os.path.dirname(p_), exist_ok=True)
        with open(p_ + '.neu', 'w', encoding='utf-8') as fh:
            json.dump({'fassung': _LG_FASSUNG, 'stand': iso(jetzt), 'autos': D}, fh, ensure_ascii=True, sort_keys=True); fh.write('\n'); fh.flush(); os.fsync(fh.fileno())
        os.replace(p_ + '.neu', p_)
        return 'Ladungen gemerkt'
    except Exception as x_:
        return ('Ladungen FEHLER: %s' % x_)[:120]


def za_weitere(lps, vs, jetzt):
    """ZWEITES_AUTO_V1: die Autos aus evcc (vehicles), die an keinem Ladepunkt stecken -> [{titel, ziel, bis}] (ziel/bis: das naechste Ladeziel dieses Autos in 36 h, sonst None);
    [] wenn evcc nicht mehr Autos als Auto-Ladepunkte kennt. Wirft nie."""
    try:
        la_ = [l_ for l_ in lps if lp_auto(l_)]
        if not _ZWEITES_AUTO or not isinstance(vs, dict) or len(vs) <= len(la_):
            return []
        wo_ = la_ + [l_ for l_ in lps if isinstance(l_, dict) and l_.get('esAus')]   # LADEPUNKT_WAHL_V1: auch an einem abgewaehlten Ladepunkt steckt es
        steckt = {str(l_.get('vehicleName') or '') for l_ in wo_ if l_.get('connected')}
        if any(l_.get('connected') and not l_.get('vehicleName') for l_ in wo_):   # ein unerkanntes Auto steckt: welches fehlt, weiss niemand
            return []
        out = []
        for n_, v_ in sorted(vs.items()):
            if n_ in steckt or not isinstance(v_, dict):
                continue
            Z = []
            pl_ = v_.get('plan')
            for r_ in [dict(pl_, einmal=True) if isinstance(pl_, dict) else None] + (v_['repeatingPlans'] if isinstance(v_.get('repeatingPlans'), list) else []):
                try:   # ein kaputter Eintrag nimmt nur sich selbst weg
                    if not isinstance(r_, dict) or not _auto_zahl(r_.get('soc')):
                        continue
                    if r_.get('einmal'):
                        Z.append((parse_iso(r_['time']).astimezone(TZ), int(r_['soc'])))
                    elif r_.get('active') is True:
                        h_, m_ = [int(x_) for x_ in str(r_.get('time')).split(':')[:2]]
                        z_ = ZoneInfo(str(r_['tz'])) if r_.get('tz') else TZ   # evcc nennt die Zeitzone je Plan
                        for t_ in range(-1, 3):
                            d_ = (jetzt.astimezone(z_) + dt.timedelta(days=t_)).replace(hour=h_, minute=m_, second=0, microsecond=0)
                            if (d_.weekday() + 1) % 7 in (r_.get('weekdays') or []):   # evcc: 0 = Sonntag
                                Z.append((d_.astimezone(TZ), int(r_['soc'])))
                except Exception:
                    continue
            Z = sorted(z_ for z_ in Z if jetzt < z_[0] <= jetzt + dt.timedelta(hours=36))
            out.append({'titel': str(v_.get('title') or n_)[:40], 'ziel': Z[0][1] if Z else None, 'bis': iso(Z[0][0]) if Z else None})
        return out
    except Exception:
        return []


def _auto_bis(inf):
    """AUTO_VORSCHAU_V1: bis zu diesem Viertel redet ein Text von der Ladung: bis das Auto das naechste Mal faehrt, sonst bis zum Ende des Plans"""
    return N if (inf or {}).get('ab') is None else inf['ab']


def za_text(E, out, jetzt):
    """ZWEITES_AUTO_V1: -> Text oder ''. Frei wird die Wallbox, wenn die geplante Ladung fertig ist; danach zaehlt die Einspeisung des
    Plans am ersten Tag mit genug davon, in Vierteln ab der kleinsten Ladeleistung der Wallbox. Steckt nichts, sagt z5_auto schon, wann Laden guenstig ist."""
    A = E.get('auto_ladung') or {}; W = A.get('weitere') or []
    if not W or E.get('ladepunkte'):
        return ''
    R = out['R']; q = out['q']; T = []
    namen = ' oder '.join(w_['titel'] for w_ in W[:2]); frei_ab = None
    if A.get('angesteckt') and A.get('modus') != 'off' and str(A.get('status', '')).startswith('OK'):
        b_ = _auto_bis(out.get('auto_info')); idx = [i for i in range(b_) if R['auto'][i] > 1e-9]
        if float(A.get('rest_kwh') or 0.0) <= 1e-6 and not idx:
            frei_ab = 0
        elif idx and float((out.get('auto_info') or {}).get('rest_kwh') or 0.0) - sum(R['auto'][:b_]) <= 0.05:
            frei_ab = idx[-1] + 1
        elif b_ < N:
            frei_ab = b_   # nicht fertig, aber fort: die Wallbox ist frei
        ab_kwh = max(Z5_PV_MIN_KWH, float(A.get('p_min_kw') or 0.0) * DT_H); tage = {}
        for i in range(frei_ab if frei_ab is not None else N, N):
            if R['export'][i] >= ab_kwh:
                t_ = tage.setdefault(q[i].astimezone(TZ).date(), [i, 0.0]); t_[1] += R['export'][i]
        S = next((tage[d_] for d_ in sorted(tage) if tage[d_][1] >= _ZA_MIN_KWH), None)
        if S is not None:
            T.append('danach %s anstecken: ab %s ~%s kWh Sonne \u00fcbrig' % (namen, 'jetzt' if S[0] == 0 else ger_zeit(q[S[0]], jetzt), _k(S[1], 0)))
    for w_ in W:
        if w_['bis']:
            T.append('%s soll bis %s auf %d %%, steckt aber nicht' % (w_['titel'], ger_zeit(parse_iso(w_['bis']), jetzt), w_['ziel']))
    return ' \u00b7 '.join(T)


def last_platz_ding():
    """LAST_V1 (V114): -> das Ding am Platz auto oder None. ValueError bei mehr als einem Ding dort (die Rollen des Platzes gibt es einmal)
    und bei Kennwerten am Platz-Ding, auch fuehrung (am Platz entscheidet der Platz; sie wuerden still ueberlesen) -- wie am Platz zusatzakku."""
    am = [d_ for d_ in _VT_ANLAGE.dinge('stromspeicher') if d_['platz'] == 'auto']
    if len(am) > 1:
        raise ValueError('Speicher %s: %d Dinge am Platz auto: genau eines; ein weiteres Auto hat noch keinen Leser' % (', '.join(str(d_['id']) for d_ in am), len(am)))
    if am and am[0].get('kennwerte'):
        raise ValueError('Speicher %s am Platz auto liest ueber die Rollen des Platzes; Kennwerte gelten dort nicht (%s)' % (am[0]['id'], ', '.join(sorted(str(k_) for k_ in am[0]['kennwerte']))))
    return am[0] if am else None


def last_dinge_frei():
    """LAST_V1 (V114): -> die Dinge der Art stromspeicher OHNE Platz mit Kennwert fuehrung 'last', in der Reihenfolge des Standorts."""
    return [d_ for d_ in _VT_ANLAGE.dinge('stromspeicher') if d_['platz'] is None and speicher_fuehrung(d_) == 'last']


def last_eintrag_platz(d, live, kwh0):
    """LAST_V1 (V114): der Eintrag des Dings am Platz auto = id, platz, fuehrung + die gelesenen Felder (LAST_LIVE, dieselben Objekte) + kwh0
    (die Energie des laufenden Viertels). d None (Baustein an, kein Ding am Platz): id 'auto'."""
    e = {'id': (d or {}).get('id') or 'auto', 'platz': 'auto', 'fuehrung': 'last'}
    e.update(live); e['kwh0'] = kwh0
    return e


class _OhneBaustein(Exception):
    """V106 ANLAGE_BAUSTEINE_V1: das Teil gibt es an diesem Standort nicht (kein Fehler)."""


def lieferplan_platz_ding():
    """SPEICHER_FUEHRUNG_V1 (V113): -> das Ding am Platz zusatzakku oder None. ValueError bei mehr als einem Ding dort (die Rollen des
    Platzes gibt es einmal) und bei anderen Kennwerten am Platz-Ding als _SS_KW_PLATZ (sie wuerden still ueberlesen: es rechnet mit den Code-Werten Z5_D2_*)."""
    am = [d_ for d_ in _VT_ANLAGE.dinge('stromspeicher') if d_['platz'] == 'zusatzakku']
    if len(am) > 1:
        raise ValueError('Speicher %s: %d Dinge am Platz zusatzakku: genau eines; weitere Zusatzakkus tragen platz null und Kennwerte (fuehrung lieferplan)' % (', '.join(str(d_['id']) for d_ in am), len(am)))
    fremd_ = sorted(str(k_) for k_ in (am[0].get('kennwerte') or {}) if k_ not in _SS_KW_PLATZ) if am else []   # SPEICHER_SCHUTZ_V1 (V141): die Schutz-Kennwerte gelten am Platz (ohne Schalter: der Rueckweg macht aus ihnen keinen AUSFALL)
    if fremd_:
        raise ValueError('Speicher %s am Platz zusatzakku rechnet mit den Werten des Platzes; Kennwerte gelten nur fuer Speicher ohne Platz (%s; am Platz erlaubt: %s)' % (am[0]['id'], ', '.join(fremd_), ', '.join(_SS_KW_PLATZ)))
    return am[0] if am else None


def lieferplan_dinge_frei():
    """SPEICHER_FUEHRUNG_V1 (V113): -> die Dinge der Art stromspeicher OHNE Platz mit Kennwert fuehrung 'lieferplan', in der Reihenfolge
    des Standorts. Wirft wie speicher_fuehrung (ValueError) und dinge()."""
    return [d_ for d_ in _VT_ANLAGE.dinge('stromspeicher') if d_['platz'] is None and speicher_fuehrung(d_) == 'lieferplan']


def lieferplan_eintrag_platz(d, d2):
    """SPEICHER_FUEHRUNG_V1 (V113): der Eintrag des Dings am Platz zusatzakku = die eben gelesenen Felder (dieselben Objekte, nichts
    gerechnet) mit id, platz, fuehrung. d None (der Baustein d2 ist an, aber am Platz steht kein Ding): id 'zusatzakku'."""
    e = {'id': (d or {}).get('id') or 'zusatzakku', 'platz': 'zusatzakku', 'fuehrung': 'lieferplan'}
    e.update(d2)
    return e


def lieferplan_kennwerte_ding(d):
    """SPEICHER_FUEHRUNG_V1 (V113): die Kennwerte eines Speichers ohne Platz mit Lieferplan -> {kap_kwh, entlade_kw, entladegrenze_pct,
    ruheverlust_w, stufe_w} als float. ValueError mit Ding-id und Kennwert bei: unbekanntem Namen (auch ein Kennwert, der nur fuer
    Hausspeicher gilt), fehlendem Pflicht-Kennwert, Nicht-Zahl (auch bool, None, Text), NaN/inf, Wert ausserhalb."""
    did = d.get('id'); kw = d.get('kennwerte')
    if not isinstance(kw, dict):
        raise ValueError('Speicher %s: kennwerte %s statt {name: wert}' % (did, type(kw).__name__))
    fremd = sorted(str(k_) for k_ in kw if k_ not in LIEFERPLAN_KENNWERTE and k_ not in _SS_KW_PLATZ)   # SPEICHER_SCHUTZ_V1 (V141): dazu die Schutz-Kennwerte
    if fremd:
        raise ValueError('Speicher %s: unbekannter Kennwert %s (erlaubt mit Lieferplan: %s)' % (did, ', '.join(fremd), ', '.join(LIEFERPLAN_KENNWERTE)))
    def zahl(name, vorgabe, ok, soll):
        if name not in kw:
            if vorgabe is None:
                raise ValueError('Speicher %s: Kennwert %s fehlt (Pflicht, %s)' % (did, name, soll))
            return vorgabe
        w = kw[name]
        if isinstance(w, bool) or not isinstance(w, (int, float)) or math.isnan(w) or math.isinf(w) or not ok(w):
            raise ValueError('Speicher %s: Kennwert %s = %r -- erwartet %s' % (did, name, w, soll))
        return float(w)
    return {'kap_kwh': zahl('kap_kwh', None, lambda w: w > 0, 'eine Zahl > 0'),
            'entlade_kw': zahl('entlade_kw', None, lambda w: w > 0, 'eine Zahl > 0'),
            'entladegrenze_pct': zahl('entladegrenze_pct', 0.0, lambda w: 0 <= w < 100, '0 <= x < 100'),
            'ruheverlust_w': zahl('ruheverlust_w', 0.0, lambda w: w >= 0, 'eine Zahl >= 0'),
            'stufe_w': zahl('stufe_w', 0.0, lambda w: w >= 0, 'eine Zahl >= 0')}


def lese_nur_nachladen(ha, d):
    """NACHLADEN_GEMESSEN_V1 (30.12.2026): ein Zusatzakku jeder Marke, dessen Ladestand gemessen wird und vor dessen Netz-Eingang ein Ladeschalter sitzt -> sein Eintrag (wie ein Speicher ohne
    Platz), der nie liefert: er bekommt nur Schutz und Nachladen. None ohne Ding, ohne Ladestand oder ohne Ladeschalter. Bis V182 lud die App nur am ersten Standort nach (Baustein d2), obwohl die
    Einrichtung den Ladeschalter ueberall anbot. Wirft wie lese_lieferplan_ding."""
    ro_ = (d or {}).get('rollen') or {}
    if not d or not isinstance(ro_.get('soc'), str) or not ro_['soc'] or not ss_ladeweg(d['id']).get('geraet'):
        return None
    kw_ = dict(d.get('kennwerte') or {})
    for n_, w_ in (('kap_kwh', Z5_D2_KAP_KWH), ('ruheverlust_w', Z5_D2_STANDBY_W)):
        kw_.setdefault(n_, w_)
    kw_['entlade_kw'] = 1.0   # Pflicht des Lesers; geliefert wird nichts (p_w 0)
    e_ = lese_lieferplan_ding(ha, dict(d, kennwerte=kw_))
    if isinstance(ro_.get('entladegrenze'), str):
        try:
            mn_ = float(ha.state(ro_['entladegrenze'])['state']); e_['min'] = mn_ if 0.0 <= mn_ <= 100.0 else e_['min']
        except Exception:
            pass
    if hat_platz('pv_zusatzakku'):   # eigene Module mit Prognose: sie zaehlen als naechste Ladung
        bt_ = {}; e_['balkon_kwh'], e_['balkon_status'] = lese_balkon(ha, bt_); e_['balkon_teile'] = bt_ or None
    e_.update(p_w=0.0, p_max=0.0, nur_nachladen=True)
    return e_


def lese_lieferplan_ding(ha, d):
    """SPEICHER_FUEHRUNG_V1 (V113): ein Speicher OHNE Platz mit Lieferplan -> sein Eintrag fuer E['speicher']. Ladezustand ueber die Rolle
    soc des Dings (eine Frage an HA, ohne stillen Ersatz), alles andere aus den Kennwerten. Wirft mit der Ding-id im Text (ValueError:
    Kennwerte; RuntimeError: Rolle fehlt, Entity tot oder unlesbar, Wert ausserhalb 0..100) -- lese_z5 macht daraus einen Eintrag mit
    'fehler' (kein Lieferplan, AUSFALL im Status), nie einen fehlenden Speicher. Die Leistung, die er liefern kann, ist entlade_kw; ohne
    Stellweg gilt er als erreichbar, sobald sein Ladezustand lesbar ist."""
    did = d.get('id'); kw = lieferplan_kennwerte_ding(d)
    eid = (d.get('rollen') or {}).get('soc')
    if not isinstance(eid, str) or not eid:
        raise RuntimeError('Speicher %s: Rolle soc fehlt (Ladezustand)' % did)
    try:
        soc = f(ha.state(eid)['state'], 'Ladezustand')
    except Exception as e_s:
        raise RuntimeError(('Speicher %s: Ladezustand unlesbar (%s)' % (did, e_s))[:200])
    if not (0.0 <= soc <= 100.0):
        raise RuntimeError('Speicher %s: Ladezustand %.1f ausserhalb 0..100' % (did, soc))
    p_w = kw['entlade_kw'] * 1000.0
    e_ = {'id': did, 'platz': None, 'fuehrung': 'lieferplan', 'soc': soc, 'min': kw['entladegrenze_pct'], 'p_w': p_w, 'p_max': p_w, 'leistung_scharf': True,
          'modus': None, 'status': 'online', 'empfehlung': None, 'balkon_kwh': None, 'balkon_status': 'AUS: Speicher ohne Platz (keine eigene Prognose)',
          'kennwerte': {'kap_kwh': kw['kap_kwh'], 'stufe_w': kw['stufe_w'], 'ruhe_w': kw['ruheverlust_w'], 'ruhe_hoch_w': kw['ruheverlust_w'], 'ruhe_hoch_pct': 100.0,
                        'halten_pct': kw['entladegrenze_pct']}}
    if _SPEICHER_SCHUTZ or _RUHEVERLUST or _NACHLADEN:   # SPEICHER_SCHUTZ_V1 (V141): die Schutz-Kennwerte (nur wenn gesetzt) und der Ladeschalter (nur wenn eingetragen)
        sk_ = ss_kennwerte_pruefen(did, d.get('kennwerte') or {}, _SS_KW_SCHUTZ)
        if sk_:
            e_['kennwerte']['schutz_kw'] = sk_
        li_ = ss_ladeweg_lesen(ha, did, (d.get('rollen') or {}).get('ac_in_w')) if _NACHLADEN else None
        if li_ is not None:
            e_['ladeweg_ist'] = li_
    return e_


def lieferplan_kennwerte(e):
    """SPEICHER_FUEHRUNG_V1 (V113): die Kennwerte, mit denen z5_delta2 diesen Eintrag rechnet -> {kap_kwh, stufe_w, ruhe_w, ruhe_hoch_w,
    ruhe_hoch_pct, halten_pct}. Das Ding am Platz zusatzakku rechnet mit den Code-Werten Z5_D2_* (je Aufruf gelesen), seine Groesse gibt der Kennwert kap_kwh an (ZUSATZ_GROESSE_V1); ebenso ein
    Woerterbuch ohne den Schluessel platz -- das ist die Form des Bausteins d2 vor V113 (Selbsttest, Uebersetzer der Gates), die es nur
    fuer dieses Ding gab. Ein Eintrag ohne Platz rechnet mit SEINEN Kennwerten (KeyError, wenn sie fehlen -- nie die des Platz-Dings).
    LAST_V1 (V114): Kennwerte und Stellweg gibt es nur fuer einen Eintrag mit Lieferplan -- jede andere Fuehrung wirft (ValueError)."""
    if e.get('fuehrung', 'lieferplan') != 'lieferplan':
        raise ValueError('Speicher %s: fuehrung %r hat keinen Lieferplan' % (e.get('id'), e.get('fuehrung')))
    if e.get('platz', 'zusatzakku') == 'zusatzakku':
        return {'kap_kwh': ss_kw_platz().get('kap_kwh', Z5_D2_KAP_KWH) if 'platz' in e else Z5_D2_KAP_KWH, 'stufe_w': Z5_D2_STUFE_W, 'ruhe_w': Z5_D2_STANDBY_W, 'ruhe_hoch_w': Z5_D2_STANDBY_HOCH_W, 'ruhe_hoch_pct': Z5_D2_STANDBY_HOCH_PCT,
                'halten_pct': Z5_D2_MIN_OHNE_SONNE}
    return e['kennwerte']


def lieferplaene(E, out, jetzt):
    """SPEICHER_FUEHRUNG_V1 (V113): die eine Regel ueber die Speicher mit Lieferplan -> [(Eintrag, Plan | None, Text | None, Fehler | None)]
    in der Reihenfolge von E['speicher']. Jeder rechnet gegen das Netz des Haushalts, das die Speicher vor ihm noch nicht bedienen; die
    Spitzen-Reserve fuer den Hausakku liefert nur einer (der erste, der Viertel dafuer plant), ohne Hausspeicher keiner. Ein Eintrag mit
    'fehler' (tot) bekommt keinen Plan; ein Rechenfehler trifft nur seinen Eintrag ('FEHLER: ...'). Wirft nie."""
    erg = []; belegt = {}; vergeben = False
    haus = 'hausakku' not in (E.get('dinge_null') or ()); roh = out
    if out.get('_gem_liefer') is not None:   # GEMEINSAM_V1: im Plan ist die Lieferung schon vom Netz abgezogen; hier zaehlt, was ohne sie aus dem Netz kaeme
        for x_ in ('liefer_viertel', 'nachlade_zeilen'): out.setdefault(x_, {})
        out = dict(out, R=dict(out['R'], netz=[a_ + b_ for a_, b_ in zip(out['R']['netz'], out['R']['zusatzakku'])]))
    for e in (E.get('speicher') or []):
        if not isinstance(e, dict) or e.get('fuehrung') != 'lieferplan':
            continue
        if e.get('fehler'):
            erg.append((e, None, None, str(e['fehler']))); continue
        try:
            lf = {}
            p_, t_ = z5_delta2(out, jetzt, e, belegt=(dict(belegt) if belegt else None), liefert=lf, spitze=(haus and not vergeben), hausspeicher=haus)
            for i_, x_ in lf.items():
                belegt[i_] = belegt.get(i_, 0.0) + x_
            out.setdefault('liefer_viertel', {})[str(e.get('id'))] = sorted(i_ for i_, x_ in ((roh.get('_gem_liefer') or {}).get(str(e.get('id'))) or lf).items() if x_ > 0)   # GEPLANT_GERAETE_V1 (V166): alle Viertel, fuer den Zeitplan der Seite
            vergeben = vergeben or bool((p_.get('spitze') or {}).get('viertel'))
            erg.append((e, p_, t_, None))
        except Exception as x:
            erg.append((e, None, None, ('FEHLER: %s' % x)[:200]))
    return erg


# ---------------- V142 (17.12.2026, Paket 17, BAU_2026-12-61 Punkt 1; Betreiber 17.12. 14:35: 'Speicher-Schutz geht vor optimierung netz; nachladen, wenn es
# guenstig ist -- zuerst PV, sonst die billigsten Viertel') ----------------
# NACHLADEN_FREI_V2 -- _NACHLADEN an (die drei Punkte von NACHLADEN_FREI_V1 sind erledigt: (1) Fehlerkanal der zwei blinden Faelle im Waechter V10 aus den
#   Quellen -- Absicht des Ladeschalters und sein Kontakt in HA; (2) Nachlade-Last: NACHLADEN_HAUS_V1 unten; (3) beide Entscheidungen beantwortet). Das Fenster
#   reicht bis S (_SS_FENSTER_ANTEIL 1.0); ab 30.12.2026 gilt ss_fuellen (ZUSATZ_FUELLEN_V1), die alte Mechanik nur noch mit _SS_FUELLEN = False.
#   Der Schutz geht vor 'optimierung netz' (Betreiber 17.12.): ss_nachladen fragt das Ziel nicht (Gegenprobe im Selbsttest).
#   Rueckweg: sed -i 's/^_NACHLADEN = True/_NACHLADEN = False/' ~/verteiler_teile/v142/vt_03_ausgabe_z3_z4_z5.py (Schutz bleibt, kein Netzladen)
# NACHLADEN_HAUS_V1 -- die Nachlade-Last in der Hausbilanz, ohne den Plan neu zu rechnen: geladen wird nur, wo die Last den Hausakku nicht anzapft --
#   (a) zuerst in den Vierteln mit PV-Ueberschuss des Hauses (R['export']; je Viertel so viele ganze Minuten, wie der Ueberschuss bei der Ladeleistung
#   traegt), in der Reihenfolge der Zeit; (b) dann in den Vierteln, in denen das Haus laut Plan Netz bezieht (netz_haus nach den Speichern davor
#   >= _NL_NETZ_MIN_KWH: der Hausakku haelt oder ist leer), ohne geplante Waermepumpe (R['wp_el'] -- die Nachlade-Energie ist nie Quelle der WP, auch nicht
#   mittelbar ueber einen entladenden Hausakku) und ohne eigene Lieferung, die guenstigsten zuerst (Preisgrenze netzladen_max_ct wie V141). Gemessen
#   17.12. am Rueckblick (134 Plaene mit >= 2 h bis zur naechsten PV, 08.-10.12.): in 132 sind die vier guenstigsten Viertel Netz-Viertel, in allen
#   mindestens zwei, Aufpreis 0,00 ct -- die Einschraenkung kostet nichts [widerlegt, wenn die guenstigsten Viertel vor dem Tiefstand regelmaessig
#   Entlade-Viertel des Hausakkus sind -- dann die Last in die Hausbilanz und den Plan neu rechnen]. Liegt der Ladestand schon unter S (Notfall), laedt er
#   sofort der Reihe nach wie V141 -- der Schutz geht vor. Rueckweg: sed -i 's/^_NACHLADEN_HAUS = True/_NACHLADEN_HAUS = False/' (Kandidaten wie V141)
# NACHLADEN_GRENZEN_V1 / ZUSATZ_FUELLEN_V1 (30.12.2026, Betreiber: je Zusatzakku einstellbar) -- drei Kennwerte am Ding, gefragt auf der Seite 'Das gilt in deinem Haus': schutz_pct = ab wann
#   (S, wie bisher auch die Grenze der Lieferung), nachladen_sofort_pct = darunter sofort (Vorgabe S/2), nachladen_bis_pct = bis wohin (ohne Angabe, was er bis zur naechsten eigenen PV-Ladung braucht). Regel und Grenzfaelle: ss_grenzen, ss_fuellen.
#   Was darueber steht, liefert er bis zur naechsten eigenen PV-Ladung nicht (NACHLADEN_SPERRE_V1).
# NACHLADEN_SPERRE_V1 (Zweitpruefer Paket 17 SOLL 3) -- 'nie geliefert' gilt ueber die Laeufe: plant ein scharfer Lauf Nachlade-Zeilen fuer das laufende
#   oder naechste Viertel oder ist der Ladeschalter an, merkt er sich bis zur naechsten eigenen PV-Ladung dieses Plans (schutz.pv_um; ohne PV im Horizont
#   48 h) 'nachgeladen_bis' in ~/verteiler/ruheverlust.json; bis dahin liefert der Speicher nichts (frei_cap 0, auch keine Spitze) -- sonst haette ein
#   spaeterer Lauf mit besserer PV-Prognose oder kleinerem Ruheverlust die nachgeladene Energie (sie steckt im Ladestand) als frei geliefert, auch in
#   Vierteln, die der Hausakku traegt. Klartext 'liefert nicht bis HH:MM (nachgeladen)'. Rueckweg: sed -i 's/^_NACHLADEN_SPERRE = True/_NACHLADEN_SPERRE = False/'
# NACHLADEN_NOTFALL (Entscheidung Claude 17.12., Zweitpruefer Paket 17 KANN 4): liegt der Ladestand unter S (seit ZUSATZ_FUELLEN_V1: unter 'sofort'), laedt der Speicher sofort der Reihe nach,
#   auch in Vierteln mit WP oder entladendem Hausakku -- die Tiefentladung des Speichers geht vor; Netzstrom bekommt die WP dadurch nicht (der Hausakku
#   entlaedt in solchen Vierteln, das Netz deckt nur das Haus) [widerlegt, wenn der Notfall im Echtfall regelmaessig eintritt -- dann ist das Fenster zu eng].
# NACHLADEN_JETZT_V1 (KANN Zweitpruefer Paket 16) -- im laufenden Viertel zaehlen nur die Minuten ab jetzt (der Plan laeuft um Minute ~7; vorher zaehlte das
#   ganze Viertel ab seinem Beginn, die Menge fiel um die vergangenen Minuten zu klein aus). Die Zeile beginnt in Viertel 0 an der angebrochenen Minute (<= jetzt):
#   sie gilt im Moment des Schreibens, ein laufendes Nachladen ueber den Viertelwechsel bekommt kein 'aus' dazwischen (Zweitpruefer Paket 17 SOLL 2).
#   Rueckweg: sed -i 's/^_NACHLADEN_JETZT = True/_NACHLADEN_JETZT = False/'
# ---------------- V141 (16./17.12.2026, Bau 3 Nacht Teil B, BAU_2026-12-59 B; Entscheidung des Betreibers 16.12. 20:51 'Nachladen bis Schutzgrenze') ----------------
# SPEICHER_SCHUTZ_V1 -- EINE Regel fuer jeden Speicher mit Lieferplan (fuehrung lieferplan: das Ding am Platz zusatzakku und jeder Speicher ohne Platz mit
# Kennwert fuehrung lieferplan). Der Hausakku (fuehrung grenzen: seine Untergrenze steht am Wechselrichter, Netzladen ueber den Plan) und das Auto (fuehrung
# last, evcc) bleiben unberuehrt [widerlegt, wenn ein Hausakku ohne eigene Untergrenze auftaucht -- dann gilt die Regel auch fuer grenzen].
#   Schutzgrenze S: Kennwert schutz_pct am Ding, sonst die Einstellung schutz_pct (basis.anlage.einstellung: Wert der App > Vorgabe des Katalogs 20 %;
#   keine Rolle in HA). Die Lieferung endet an S: Untergrenze = max(bisherige Untergrenze mit Reserve R / Perspektive, S), und der Speicher liefert hoechstens
#   so viel, dass sein vorhergesagter Ladestand (Ruheverlust, eigene PV-Prognose x Z5_D2_BALKON_FAKTOR, verteilt nach der PV-Form des Plans je Tag) bis zur
#   naechsten eigenen PV-Ladung nie unter S faellt (frei_cap) -- unter S liefert er nie, auch nicht mit Perspektive. Die Reserve R (regler.d2_reserve_pct,
#   D2_PERSPEKTIVE_V1) bleibt und meint etwas anderes: die weiche Reserve UEBER dem Schutz (unter R nur mit Perspektive aus der eigenen PV); S ist die harte
#   Grenze darunter [widerlegt, wenn R einmal unter S eingestellt werden soll -- dann gilt trotzdem S].
#   Rueckweg: sed -i 's/^_SPEICHER_SCHUTZ = True/_SPEICHER_SCHUTZ = False/' ~/verteiler_teile/v141/vt_03_ausgabe_z3_z4_z5.py (Lieferung wie V140)
# RUHEVERLUST_V1 -- der Ruheverlust je Speicher GELERNT statt fest (Betreiber 26.09.: keine festen Rechengroessen, wo sich etwas messen laesst): ein scharfer
#   Lauf merkt sich je Ding den Ladestand ruhiger Laeufe (online, Betriebsart speichern, Plan ohne Lieferung jetzt, kein Nachladen, Ladeschalter aus und
#   AC-Eingang <= 5 W soweit bekannt, PV des Plans im Viertel < _RV_PV_MAX_KWH, Ladestand im Lernband 5..50 % und nicht gestiegen). Endet eine ruhige Strecke
#   von mindestens _RV_MIN_H Stunden (oder nach _RV_MAX_H), geht ihr Abfall (%-Pkt/h x Kapazitaet) gleitend in den Wert des Dings (Gewicht h / _RV_TAU_H,
#   hoechstens 0,5). Datei ~/verteiler/ruheverlust.json {fassung, stand, dinge: {id: {w, n, stand, anker, letzt, lade}}} (atomar, wirft nie). Saat ohne
#   gelernten Wert: Kennwert ruheverlust_w des Dings, sonst die Code-Werte (Platz: Z5_D2_STANDBY_W / _HOCH_W; ohne Platz: Kennwert oder 0). Mit gelerntem
#   Wert oder Kennwert gilt EIN Wert ueber den ganzen Ladestand (D2_STANDBY_V1 meint dasselbe: seine 7,4 / 12,6 W sind nur noch die Saat ohne Kennwert).
#   Lernband 5..50 %: dort wirken Schutz und Reserve; gemessen 25.11.-13.12. (Rueckblick, ruhige Naechte): 5..50 % Median 1,15 %-Pkt/h = 11,7 W (n 5),
#   ueber alle Ladestaende 0,73 %-Pkt/h = 7,5 W (n 18) [widerlegt, wenn der gelernte Wert die Naechte unter 50 % um mehr als 30 % verfehlt -- dann je Band].
#   Ein Speicher ohne Betriebsart (ohne Platz: gerechnet, nicht gestellt) lernt nicht -- man weiss nicht, ob er liefert.
#   Rueckweg: sed -i 's/^_RUHEVERLUST = True/_RUHEVERLUST = False/' ~/verteiler_teile/v141/vt_03_ausgabe_z3_z4_z5.py (Code-Werte wie V140)
# NACHLADEN_V1 -- faellt der vorhergesagte Ladestand (mit der geplanten Lieferung) vor der naechsten eigenen PV-Ladung unter S, legt der Plan die noetige
#   Menge in die guenstigsten Viertel davor: bis S am Tiefstand, nie darueber (Menge = (S - Tiefstand) x Kapazitaet / Ladewirkungsgrad; Ladewirkungsgrad
#   Kennwert lade_wirkungsgrad, Vorgabe _SS_WIRK 0,9 GESETZT; Ladeleistung Kennwert ladeleistung_w, Vorgabe _SS_LADE_W 500 W GESETZT = AC-Ladeleistung der
#   Delta 2 am 16.12.); das letzte Viertel nur so viele ganze Minuten, wie die Menge braucht (abgerundet: nie ueber S). Fenster: vom laufenden Viertel bis vor
#   den Tiefstand, nie ueber das Viertel hinaus, in dem der Ladestand unter _SS_FENSTER_ANTEIL x S faellt (0,5: bei 20 % also 10 % -- Luft zur
#   Tiefentladung). Entscheidung Claude 17.12.: der Auftrag nannte 'vor dem Unterschreiten', der Betreiber 'faellt er unter die Grenze, laedt die App ihn
#   zur guenstigsten Viertelstunde nach' -- das Fenster bis zur halben Grenze laesst die guenstigen Nachtviertel zu und haelt Abstand zu leer
#   [widerlegt, wenn ein Speicher im Echtfall unter S/2 faellt, bevor sein Nachlade-Viertel kommt: dann _SS_FENSTER_ANTEIL = 1.0 = vor dem Unterschreiten].
#   Kein Netzladen, wenn die eigene PV ihn rechtzeitig fuellt (dann faellt der Tiefstand nicht unter S). netzladen_max_ct (Einstellung, je Ding Kennwert):
#   kein Viertel ueber dieser Grenze; das Bereichsende (Vorgabe) heisst ohne Grenze -- der Schutz geht vor den Preis, der Plan nimmt ohnehin die guenstigsten.
#   Netzladen gibt es genau dann, wenn fuer den Speicher EIN Ladeschalter-Geraet eingetragen ist (ein Geraet mit ziel.speicher = id des Speichers, schalten
#   art schalter, genau ein Kontakt switch.*, normal aus, ohne Ueberschuss-Schwellen, ohne Quellen Akku/Netz) UND es eingeschaltet (scharf) ist -- eine
#   Wahrheit: scharf.json des Motors traegt fuer ding_<id> scharf true, kein Not-Aus, nicht im Eintrag nicht_scharf des Standorts. Ein eigenes Lade-Entity
#   des Speichers darf der Kontakt sein, wenn es ein switch.* ist (schaltet ein UND aus); ein number.* (Ladeleistung ohne Aus) nie. Ohne Ladeschalter nie
#   Netzladen (Klartext 'Nachladen nicht moeglich: kein Ladeschalter'), nicht scharf: 'Nachladen aus: Ladeschalter ist nicht eingeschaltet'.
#   HART: der nachgeladene Anteil wird nie geliefert -- frei_cap rechnet ohne ihn (die Bahn ohne Nachladen), und die Menge hebt den Tiefstand hoechstens auf S:
#   der Speicher liefert nur ueber S, die nachgeladene Energie liegt darunter (also auch nie Quelle der Waermepumpe). Der Ladeschalter bekommt seine Zeilen am
#   Stellweg ding_<id> (vt_09: gern in den Nachlade-Minuten, sonst aus; laufendes und naechstes Viertel), der Treiber stellt ihn wie jedes Geraet
#   (Normalzustand aus). Fehlerkanal: ist der Ladeschalter laut HA seit >= _SS_WIRKT_MIN Minuten an, und weder stieg der Ladestand seit dem Einschalten
#   (Datei, Feld lade) noch zeigt der AC-Eingang (Rolle ac_in_w) mehr als _SS_AC_MIN_W -> 'Nachladen wirkt nicht (Kabel/Stecker?)' in delta2_status bzw.
#   lieferplan_schutz; der Waechter meldet nur diesen Befund (motor/waechter.py Regel speicher_nachladen).
#   Rueckweg: sed -i 's/^_NACHLADEN = True/_NACHLADEN = False/' ~/verteiler_teile/v141/vt_03_ausgabe_z3_z4_z5.py (kein Nachladen, der Schutz bleibt)
_SPEICHER_SCHUTZ = True
_RUHEVERLUST = True
_NACHLADEN = True   # NACHLADEN_FREI_V2 (V142, 17.12.2026). Vorher NACHLADEN_FREI_V1 (17.12.2026, Zweitpruefer Paket 16 SOLL 3/4/5): AUS bis zur Nachpruefung -- (1) der Fehlerkanal war blind,
#   wenn der Ladeschalter geplant ist und aus bleibt, und wenn er ohne Plan-Zeile an bleibt (Treiber tot: laedt bis voll, liefert dann Netzstrom);
#   (2) die Nachlade-Last steht nicht in der Hausbilanz (nachts traegt der Hausakku sie, die Preiswahl ist dann wirkungslos); (3) zwei
#   Betriebsentscheidungen liegen beim Betreiber (Schutz vor optimierung netz; Fenster S/2). Bis dahin: Schutz und Lieferung wie gebaut, kein Netzladen;
#   mit eingetragenem Ladeschalter steht _SS_TEXT_GESPERRT im Klartext. An (sed -i 's/^_NACHLADEN = False/_NACHLADEN = True/') erst nach (1)-(3).
_SS_KW_SCHUTZ = ('ruheverlust_w', 'schutz_pct', 'nachladen_sofort_pct', 'nachladen_bis_pct', 'netzladen_max_ct', 'lade_wirkungsgrad', 'ladeleistung_w')
_SS_KW_PLATZ = _SS_KW_SCHUTZ + ('kap_kwh',)   # am Platz-Ding erlaubt (Katalog V38 plaetze.zusatzakku); ZUSATZ_GROESSE_V1 (V168, Katalog V63): seine Groesse
_SS_KW_BEREICH = {'ruheverlust_w': (0.0, 200.0), 'schutz_pct': (0.0, 60.0), 'nachladen_sofort_pct': (0.0, 60.0), 'nachladen_bis_pct': (0.0, 90.0), 'netzladen_max_ct': (0.0, 100.0), 'lade_wirkungsgrad': (0.5, 1.0), 'ladeleistung_w': (50.0, 5000.0), 'kap_kwh': (0.2, 50.0)}
_SS_SCHUTZ_CODE = 20.0      # nur ohne Katalog-Eintrag schutz_pct (Katalog vor V38)
_SS_MAX_CT_CODE = 100.0     # nur ohne Katalog-Eintrag netzladen_max_ct; das Bereichsende heisst ohne Grenze
_SS_WIRK = 0.9              # Ladewirkungsgrad, GESETZT (AC -> Akku), Kennwert lade_wirkungsgrad
_SS_LADE_W = 500.0          # Ladeleistung am AC-Eingang, GESETZT (Delta 2 am 16.12.: 500 W), Kennwert ladeleistung_w
_SS_FENSTER_ANTEIL = 1.0    # Nachlade-Fenster endet, bevor der Ladestand unter diesen Anteil von S faellt (V142 NACHLADEN_FREI_V2: bis S; V141 0,5)
_SS_FUELLEN = True          # ZUSATZ_FUELLEN_V1 (30.12.2026, Betreiber: gegen Tiefentladung in guenstigen Stunden, nicht auf die Minute; Grenzen einstellbar): ss_fuellen statt der
#   Menge bis S vor dem Fall unter S, der meist am teuren Abend lag. Rueckweg: False (Nachladen wie V182)
_SS_BIS_MAX = 90.0          # hoeher laedt er ohne Angabe nie nach (GESETZT)
_SS_OBEN_AB = 50.0          # nimmt er ab diesem Ladestand trotz Ladeschalter nichts mehr an, ist das seine eigene Ladegrenze, kein Fehler (GESETZT)
_SS_OBEN_STIEG = 2.0        # ... ebenso darunter, wenn er in dieser Fuellung vorher um so viele Punkte stieg; ohne jeden Anstieg: Kabel/Stecker
_SS_OBEN_PKT = 6.0          # so viele Punkte haetten seit dem hoechsten Ladestand ankommen muessen (traegt auch ein Laden mit einem Viertel der angenommenen Leistung) ...
_SS_OBEN_MIN = 10.0         # ... und so viele Minuten war der Ladeschalter seither an
_SS_OBEN_TAGE = 7.0         # so lange gilt eine so gemerkte Ladegrenze
_SS_FUELL_H = 24.0          # so viele Stunden hat eine begonnene Fuellung: eine guenstige Nacht liegt immer darin (GESETZT)
_SS_MIN_MIN = 5.0           # fuer weniger Minuten schaltet er nicht ein: so viel Abstand haben ab und bis mindestens
_SS_NOT_H = 6.0             # so viele Stunden Ruheverlust bleiben an der Notgrenze mindestens bis zur Abschaltgrenze des Geraets (GESETZT)
_NACHLADEN_HAUS = True     # NACHLADEN_HAUS_V1 (V142)
_NACHLADEN_JETZT = True    # NACHLADEN_JETZT_V1 (V142)
_NACHLADEN_SPERRE = True   # NACHLADEN_SPERRE_V1 (V142)
_NL_NETZ_MIN_KWH = 0.02    # NACHLADEN_HAUS_V1: so viel Netz des Hauses im Viertel (nach den Speichern davor) heisst: der Hausakku haelt
_NL_WP_MAX_KWH = 0.001     # NACHLADEN_HAUS_V1: darueber laeuft im Viertel die Waermepumpe (R['wp_el'])
_SS_TEXT_KEIN_VIERTEL = 'Nachladen: kein Viertel ohne W\u00e4rmepumpe vor dem Tiefstand'   # NACHLADEN_HAUS_V1
_SS_EPS_PCT = 0.05          # darunter ist kein Bedarf (Rundung)
_SS_WIRKT_MIN = 10.0        # Fehlerkanal: so lange an ohne Wirkung
_SS_AC_MIN_W = 5.0          # Fehlerkanal / Lernen: darueber laedt der AC-Eingang
_SS_TEXT_KEIN = 'Nachladen nicht m\u00f6glich: kein Ladeschalter'
_SS_TEXT_GESPERRT = 'Nachladen noch nicht freigegeben'   # NACHLADEN_FREI_V1: Ladeschalter eingetragen, Nachladen im Code aus
_SS_TEXT_AUS = 'Nachladen aus: Ladeschalter ist nicht eingeschaltet'
_SS_TEXT_WIRKT = 'Nachladen wirkt nicht (Kabel/Stecker?)'
_RV_DATEI = None            # None = ~/verteiler/ruheverlust.json zur Laufzeit (HOME); der Selbsttest setzt einen eigenen Pfad
_RV_FASSUNG = 'RUHEVERLUST_V1'
_RV_BAND = (5.0, 50.0)      # Lernband des Ladestands
_RV_MIN_H = 4.0             # kuerzeste ruhige Strecke, die zaehlt (die Anzeige hat ganze %: 1 %-Pkt Rundung auf >= 4 h)
_RV_MAX_H = 16.0            # laengste Strecke je Wert (danach beginnt eine neue)
_RV_TAU_H = 48.0            # Gewicht einer Strecke: h / _RV_TAU_H (hoechstens 0,5)
_RV_LUECKE_H = 0.75         # zwei ruhige Laeufe weiter auseinander: die Strecke endet
_RV_PV_MAX_KWH = 0.02       # PV des Plans im laufenden Viertel darunter = Nacht (keine eigene PV)
_RV_W_MAX = 100.0           # plausibel: 0..100 W


def _ss_zahl(w):
    return isinstance(w, (int, float)) and not isinstance(w, bool) and math.isfinite(w)


def ss_kennwerte_pruefen(did, kw, namen):
    """SPEICHER_SCHUTZ_V1: die Schutz-Kennwerte (namen) aus kw -> {name: float}. ValueError mit Ding-id bei Nicht-Zahl oder ausserhalb des Bereichs."""
    r = {}
    for n_ in namen:
        if n_ not in kw:
            continue
        w_ = kw[n_]; lo_, hi_ = _SS_KW_BEREICH[n_]
        if not _ss_zahl(w_) or not (lo_ <= w_ <= hi_):
            raise ValueError('Speicher %s: Kennwert %s = %r -- erwartet eine Zahl in %g..%g' % (did, n_, w_, lo_, hi_))
        r[n_] = float(w_)
    return r


def ss_kw_platz():
    """SPEICHER_SCHUTZ_V1: die Schutz-Kennwerte des Dings am Platz zusatzakku ({} ohne Ding oder ohne Kennwerte). Wirft wie lieferplan_platz_ding."""
    d_ = lieferplan_platz_ding()
    return ss_kennwerte_pruefen(d_['id'], d_.get('kennwerte') or {}, _SS_KW_PLATZ) if d_ else {}


def _ss_einstellung(id_, code):
    """die Einstellung des Standorts (App > Vorgabe; keine Rolle) -> (Wert, Quelle). Ohne Katalog-Eintrag der Code-Wert."""
    try:
        w_, q_ = _VT_ANLAGE.einstellung(id_)
        e_ = es_eintrag(id_)
        return float(w_), q_, float(e_['bereich'][1])
    except Exception:
        return float(code), 'code', float(code)


def rv_pfad():
    return _RV_DATEI or os.path.join(HOME, 'verteiler', 'ruheverlust.json')


def rv_lesen():
    """RUHEVERLUST_V1: die Datei -> {id: Eintrag} ({} fehlt/kaputt/fremd). Wirft nie."""
    try:
        with open(rv_pfad(), encoding='utf-8') as fh:
            j_ = json.load(fh)
        if isinstance(j_, dict) and j_.get('fassung') == _RV_FASSUNG and isinstance(j_.get('dinge'), dict):
            return {str(k_): v_ for k_, v_ in j_['dinge'].items() if isinstance(v_, dict)}
    except Exception:
        pass
    return {}


def rv_schreiben(D, jetzt):
    """RUHEVERLUST_V1: atomar schreiben -> Text. Wirft nie."""
    try:
        p_ = rv_pfad(); os.makedirs(os.path.dirname(p_), exist_ok=True)
        with open(p_ + '.neu', 'w', encoding='utf-8') as fh:
            json.dump({'fassung': _RV_FASSUNG, 'stand': iso(jetzt), 'dinge': D}, fh, ensure_ascii=True, sort_keys=True); fh.write('\n'); fh.flush(); os.fsync(fh.fileno())
        os.replace(p_ + '.neu', p_)
        return 'OK'
    except Exception as e_:
        return ('FEHLER: %s' % e_)[:120]


def rv_wert(did, saat_w, D=None):
    """RUHEVERLUST_V1: -> (W, Quelle) fuer das Ding did: gelernt (n >= 1) vor Saat (Kennwert) vor None (Code-Werte)."""
    e_ = ({} if D is None and lern_aus('alles') else rv_lesen() if D is None else D).get(str(did)) or {}   # LERN_AUS_V1
    if _ss_zahl(e_.get('w')) and 0.0 <= e_['w'] <= _RV_W_MAX and isinstance(e_.get('n'), int) and e_['n'] >= 1:
        return float(e_['w']), 'gelernt (n %d, %s)' % (e_['n'], str(e_.get('stand'))[:16])
    if saat_w is not None:
        return float(saat_w), 'Kennwert'
    return None, 'Code'


def ss_kennwerte(e, K):
    """SPEICHER_SCHUTZ_V1 + RUHEVERLUST_V1: K (lieferplan_kennwerte) um die Schutz-Groessen ergaenzt -> neues K. Nur fuer einen Eintrag MIT Schluessel platz
    (die Form vor V113 ohne platz rechnet wie V140). Wirft wie ss_kw_platz (kaputter Kennwert)."""
    K = dict(K)
    if 'platz' not in e:
        return K
    did = e.get('id') or 'zusatzakku'
    kw_ = ss_kw_platz() if e.get('platz') == 'zusatzakku' else dict((e.get('kennwerte') or {}).get('schutz_kw') or {})
    if _RUHEVERLUST:
        saat_ = kw_.get('ruheverlust_w')
        if saat_ is None and e.get('platz') != 'zusatzakku':
            saat_ = K.get('ruhe_w')   # ohne Platz: der Kennwert ruheverlust_w (V113) ist die Saat
        w_, q_ = rv_wert(did, saat_)
        if w_ is not None:
            K.update(ruhe_w=w_, ruhe_hoch_w=w_, ruhe_hoch_pct=100.0)
        K['ruhe_quelle'] = q_
    if _SPEICHER_SCHUTZ:
        s_, sq_, _hi = _ss_einstellung('schutz_pct', _SS_SCHUTZ_CODE)
        m_, mq_, mhi_ = _ss_einstellung('netzladen_max_ct', _SS_MAX_CT_CODE)
        if 'schutz_pct' in kw_:
            s_, sq_ = kw_['schutz_pct'], 'Kennwert'
        if 'netzladen_max_ct' in kw_:
            m_, mq_ = kw_['netzladen_max_ct'], 'Kennwert'
        K.update(schutz_pct=s_, schutz_quelle=sq_, max_ct=(None if m_ >= mhi_ - 1e-9 else m_), max_ct_quelle=mq_,
                 wirk=kw_.get('lade_wirkungsgrad', _SS_WIRK), lade_w=kw_.get('ladeleistung_w', _SS_LADE_W), did=did,
                 sofort_pct=kw_.get('nachladen_sofort_pct'), bis_pct=kw_.get('nachladen_bis_pct'))   # NACHLADEN_GRENZEN_V1
    return K


def ss_ladeweg_lesen(ha, did, ac_eid):
    """NACHLADEN_V1 (Fehlerkanal): nur wenn der Speicher einen Ladeschalter hat -- sein Kontakt (an, seit wann) und der AC-Eingang (Rolle ac_in_w) ->
    {'an', 'seit', 'ac_in_w'} oder None. Wirft nie (unlesbar: an None)."""
    lw_ = ss_ladeweg(did)
    if not lw_.get('kontakt'):
        return None
    r = {'an': None, 'seit': None, 'ac_in_w': None}
    try:
        z_ = ha.state(lw_['kontakt'])
        r['an'] = str(z_.get('state')) == 'on'
        r['seit'] = z_.get('last_changed')
    except Exception:
        pass
    if ac_eid:
        try:
            v_ = float(ha.state(ac_eid)['state'])
            r['ac_in_w'] = v_ if math.isfinite(v_) else None
        except Exception:
            pass
    return r


SONNE_BREITE = 50.0   # EIGENE_SONNE_V1: Breitengrad fuer die Tagesform ohne Dach-PV; sie verteilt nur die Tagessumme, die Prognose selbst kennt den Ort

def eigene_form(R, q):
    """EIGENE_SONNE_V1 (V168, Gegenlesen 24.12.): die Form, nach der die Tagessumme eigener Module auf die Viertel kommt -> die PV des Dachs; hat der ganze Plan keine, der Sonnenstand
    (Mittag nach Normalzeit). Vorher zaehlte die eigene Prognose an einem Haus ohne Dach-PV null: der Zusatzakku hielt zurueck, was seine Sonne wiedergebracht haette."""
    if max(R['pv'], default=0.0) > 1e-9:
        return R['pv']
    r = []; b = math.radians(SONNE_BREITE)
    for t in q:
        z = t.astimezone(TZ); z -= z.dst() or dt.timedelta(0)
        d = math.radians(-23.44) * math.cos(2.0 * math.pi * (z.timetuple().tm_yday + 10) / 365.0); h = math.radians(15.0 * (z.hour + (z.minute + 7.5) / 60.0 - 12.0))
        r.append(max(0.0, math.sin(b) * math.sin(d) + math.cos(b) * math.cos(d) * math.cos(h)))
    return r


def ss_pv_pct(d2, out, jetzt, K):
    """SPEICHER_SCHUTZ_V1: die eigene PV je Viertel in %-Punkten -- heute Rest / morgen (d2.balkon_teile) x Z5_D2_BALKON_FAKTOR, verteilt nach der PV-Form des
    Plans (eigene_form) je Kalendertag; ohne Teile (Speicher ohne Platz, Prognose tot) 0 -- vorsichtig: dann laedt ihn nichts."""
    q = out['q']; n_ = len(q); r = [0.0] * n_
    bt = d2.get('balkon_teile')
    if not isinstance(bt, dict):
        return r
    tag0 = jetzt.astimezone(TZ).date(); f = eigene_form(out['R'], q)
    for tag_, kwh_ in ((tag0, bt.get('rest')), (tag0 + dt.timedelta(days=1), bt.get('morgen'))):
        if not _ss_zahl(kwh_) or kwh_ <= 0:
            continue
        ix_ = [i for i in range(n_) if q[i].astimezone(TZ).date() == tag_]
        s_ = sum(max(0.0, f[i]) for i in ix_)
        if s_ <= 1e-9:
            continue
        for i in ix_:
            r[i] = kwh_ * Z5_D2_BALKON_FAKTOR * max(0.0, f[i]) / s_ / K['kap_kwh'] * 100.0
    return r


def ss_bahn(soc0, K, pv, lief=None, lade=None):
    """SPEICHER_SCHUTZ_V1: die Bahn des Ladestands -> s[0..n] (% am Anfang jedes Viertels; s[n] am Ende). Je Viertel: Ruheverlust (d2_standby_kwh mit den
    Kennwerten), Lieferung lief {i: kWh}, eigene PV pv[i] (%), Nachladen lade {i: kWh im Akku}; 0..100. Rein."""
    s = [float(soc0)]
    for i in range(len(pv)):
        x = s[-1]
        x -= d2_standby_kwh(x, DT_H, K) / K['kap_kwh'] * 100.0
        x -= (lief or {}).get(i, 0.0) / K['kap_kwh'] * 100.0
        x += pv[i] + (lade or {}).get(i, 0.0) / K['kap_kwh'] * 100.0
        s.append(max(0.0, min(100.0, x)))
    return s


def ss_pv_ladung(s, K, pv):
    """SPEICHER_SCHUTZ_V1: der Index der naechsten eigenen PV-Ladung -- das erste Viertel, in dem die eigene PV den Ruheverlust uebertrifft (danach steigt
    die Bahn); ohne eines len(pv). Rein."""
    for i in range(len(pv)):
        if pv[i] > d2_standby_kwh(s[i], DT_H, K) / K['kap_kwh'] * 100.0 + 1e-9:
            return i
    return len(pv)


def ss_cap_kwh(soc0, K, pv):
    """SPEICHER_SCHUTZ_V1: was der Speicher bis zur naechsten eigenen PV-Ladung hoechstens liefern darf, ohne dass sein vorhergesagter Ladestand unter S
    faellt -> (kWh, T, Tiefstand ohne Lieferung). Die Bahn OHNE Nachladen: der nachgeladene Anteil zaehlt nie. Rein."""
    s = ss_bahn(soc0, K, pv)
    T = ss_pv_ladung(s, K, pv)
    tief = min(s[:T + 1])
    return max(0.0, (tief - K['schutz_pct']) / 100.0 * K['kap_kwh']), T, tief


def ss_grenzen(K, weg=0.0):
    """NACHLADEN_GRENZEN_V1, rein: die drei wirksamen Grenzen des Nachladens in % -> (sofort, ab, bis). sofort: Kennwert nachladen_sofort_pct (ohne ihn die Haelfte von S), nie ueber S, mindestens
    die untere Entladegrenze des Geraets und _SS_NOT_H Stunden Ruheverlust. ab: S, nie unter sofort. bis: Kennwert nachladen_bis_pct, ohne ihn ab + weg (weg: so viel verliert er bis zur naechsten eigenen
    PV-Ladung, hoechstens im Horizont; uebers Jahr so guenstig wie V182, ein fester Abstand kostete bis 3 Euro), hoechstens _SS_BIS_MAX, mindestens so weit ueber ab, dass sich
    das Einschalten lohnt (_SS_MIN_MIN auf der halben Strecke); nie ueber der oberen Ladegrenze des Geraets (oben_pct, gemerkt: ss_wand)."""
    S_ = K['schutz_pct']; mn_ = K.get('geraet_min_pct'); so_ = K.get('sofort_pct'); kap_ = K['kap_kwh']
    luft_ = (float(mn_) if _ss_zahl(mn_) else 0.0) + d2_standby_kwh(S_, _SS_NOT_H, K) / kap_ * 100.0
    so_ = min(90.0, max(min(S_, S_ / 2.0 if so_ is None else so_), luft_)); ab_ = max(S_, so_)
    hub_ = max(5.0, 2.0 * _SS_MIN_MIN / 60.0 * K['lade_w'] / 1000.0 * K['wirk'] / kap_ * 100.0)
    bi_ = K.get('bis_pct'); ob_ = K.get('oben_pct')
    if ob_ is not None:   # sonst lueden ab/sofort ueber der Ladegrenze ohne Ende
        d_ = max(luft_, ob_ - hub_); so_ = min(so_, d_); ab_ = min(ab_, d_)
    return so_, ab_, min(100.0 if ob_ is None else max(ab_, ob_), max(ab_ + hub_, min(_SS_BIS_MAX, ab_ + weg) if bi_ is None else bi_))


def ss_fuellen(soc0, K, pv, lief, pr, q, jetzt, haus=None):
    """ZUSATZ_FUELLEN_V1 (30.12.2026): Nachladen wie ein Mensch es einstellt -> wie ss_nachladen, dazu 'fuellt' (iso, solange er eine begonnene Fuellung zu Ende bringt).
    Faellt der Ladestand vor der naechsten eigenen PV-Ladung unter 'ab', laedt er bis 'bis' (ss_grenzen): in den guenstigsten Vierteln, bevor er unter 'sofort' faellt, und nur,
    wenn es fuer _SS_MIN_MIN Minuten reicht; bei gleichem Preis erst unter 'ab'. Kommt die eigene Sonne vorher, beginnt er nicht. Unter 'sofort' laedt er gleich, bis er wieder ueber 'ab' ist. Einmal begonnen, bringt er die Fuellung binnen _SS_FUELL_H Stunden
    zu Ende (K['fuellt'], gemerkt in rv_merken): ohne das Merken schob jeder neue Plan den Rest in die naechste guenstige Nacht. Zuerst PV-Ueberschuss des Hauses, sonst Viertel ohne
    Waermepumpe. Rein bis auf die Uhr der Zeilen (q)."""
    S_ = K['schutz_pct']; kap = K['kap_kwh']; n_ = len(pv)
    s = ss_bahn(soc0, K, pv, lief)
    T = ss_pv_ladung(s, K, pv)
    tt = min(range(T + 1), key=lambda t_: (s[t_], t_)); tief = s[tt]
    so_, ab_, bi_ = ss_grenzen(K, s[0] - tief)
    zeit = lambda t_: iso(q[t_]) if t_ < n_ else (iso(echt_plus(q[-1], 15)) if n_ else None)
    r = {'tief_pct': round(tief, 1), 'tief_um': zeit(tt), 'bedarf_kwh': 0.0, 'kwh': 0.0, 'netz_kwh': 0.0, 'zeilen': [], 'status': None, 'pv_um': zeit(T), 'ohne_pv': T >= n_}
    p_ac = K['lade_w'] / 1000.0; p_akku = p_ac * K['wirk']; mx_ = K.get('max_ct')   # kWh je Stunde am AC-Eingang, im Akku
    fu_ = K.get('fuellt') if s[0] < bi_ - max(1.0, 2.0 / 60.0 * p_akku / kap * 100.0) else None   # fertig: der Ladestand kommt in ganzen Prozent, geschaltet wird in ganzen Minuten
    if S_ <= 0 or not n_ or not (fu_ or ab_ - tief > _SS_EPS_PCT):
        return r
    if T == 0 and s[0] >= so_ - 1e-9:   # die eigene PV laedt ihn jetzt schon: kein Netzladen; unter 'sofort' doch, die Module koennen verschneit sein
        r['status'] = 'eigene PV l\u00e4dt'; return dict(r, fuellt=iso(fu_) if fu_ else None)
    if not fu_ and 0 < T < n_ and tief >= so_ + 1.0 and mx_ is None and max(s[T:T + 96]) >= s[0]:   # AUF_SONNE_WARTEN_V1: die eigene Sonne kommt, bevor er unter 'sofort' faellt, und macht ihn mindestens so voll wie jetzt -- sie laedt ihn umsonst; mit einer Preisgrenze nicht: abends koennte sie das Nachladen sperren
        r['status'] = 'wartet auf die eigene Sonne %s' % ger_zeit(q[T], jetzt); return r
    not_ = s[0] < so_ - 1e-9 or s[0] <= 0.5
    ziel_ = min(bi_, max(ab_, so_ + 5.0)) if not_ else bi_
    if not_:
        fen = list(range(n_))
    elif fu_:
        if fu_ <= jetzt: fu_ = jetzt + dt.timedelta(hours=_SS_FUELL_H)
        fen = [i for i in range(T) if i == 0 or q[i] < fu_]   # wie beim Beginn nur bis zur eigenen Sonne: dahinter ist er von selbst voller, und das billige Viertel dort braeche die Fuellung ab (Echtfall 31.12.)
    else:
        fen = [i for i in range(T) if s[i] <= max(ab_, bi_ - max(2.5, _SS_MIN_MIN / 60.0 * p_akku / kap * 100.0))]
    v0_ = min(15, int(max(0.0, (jetzt - q[0]).total_seconds()) // 60)) if _NACHLADEN_JETZT else 0   # NACHLADEN_JETZT_V1
    ab0 = q[0] + dt.timedelta(minutes=v0_)
    cap = {i: 15 - v0_ if i == 0 else 15 for i in fen}
    Z, Zpv = {}, {}

    def dazu(i, hoechstens=15):   # -> False, wenn die Fuellung voll ist; gerechnet am Ende des spaetesten Viertels, der Ruheverlust bis dahin zaehlt mit
        offen = max(0.0, ziel_ - s[max(list(Z) + [i])]) / 100.0 * kap - sum(Z.values()) / 60.0 * p_akku
        m_ = min(cap[i] - Z.get(i, 0), hoechstens, int(math.floor(offen / p_akku * 60.0 + 1e-9)))
        if m_ > 0: Z[i] = Z.get(i, 0) + m_
        return offen / p_akku * 60.0 >= 1.0

    preis_ok = lambda i: mx_ is None or pr[i] <= mx_ + 1e-9
    def grenze():   # so viele Viertel reicht er mit dem schon Eingeplanten, ohne unter 'sofort' zu fallen: nur darin liegt das naechste
        dz_ = 0.0
        for t_ in range(1, n_ + 1):
            dz_ += Z.get(t_ - 1, 0) / 60.0 * p_akku / kap * 100.0
            if s[t_] + dz_ < so_ - 1e-9: return max(1, t_)
        return n_

    pw = list(pr); g0_ = n_ if not_ else grenze()
    if haus is not None and _NACHLADEN_HAUS and not not_:   # NACHLADEN_HAUS_V1
        for i in (i for i in fen if i < g0_):
            v_ = Z.get(i, 0)
            if not dazu(i, int(math.floor(max(0.0, float(haus['pv_kwh'][i])) / p_ac * 60.0 + 1e-9))): break
            if Z.get(i, 0) > v_: Zpv[i] = Z[i] - v_
        ohne_ = [i for i in fen if (haus.get('ohne_wp') or haus['netz_ok'])[i]]
        nz_ = 1e9   # was der Hausakku hergibt, kauft das Haus spaeter nach: ein Viertel, das er traegt, kostet mindestens den guenstigsten Netz-Preis danach
        for i in reversed(range(n_)):
            if haus['netz_ok'][i]: nz_ = min(nz_, pr[i])
            elif nz_ < 1e9: pw[i] = max(pr[i], nz_)
    else:
        ohne_ = fen
    kand = [i for i in ohne_ if preis_ok(i)]
    rang = (lambda i: i) if not_ else (lambda i: (round(pw[i], 1), round(pr[i], 1)) + ((0, i) if fu_ or s[i] < ab_ else (1, -i)))
    kand.sort(key=rang)
    while kand:
        g_ = n_ if not_ else grenze(); i = next((x_ for x_ in kand if x_ < g_), None)
        if i is None or not dazu(i): break
        kand.remove(i)
    r['bedarf_kwh'] = round(max(0.0, ziel_ - s[max(Z) if Z else 0]) / 100.0 * kap, 3)
    if fu_ or (Z and min(Z) <= 1):   # begonnen oder gleich dran: gemerkt bis zum Ende der Fuellung
        r['fuellt'] = iso(fu_ or jetzt + dt.timedelta(hours=_SS_FUELL_H))
    if not Z:
        r['status'] = (('Nachladen \u00fcber der Preisgrenze (%s ct)' % _k(mx_, 0)) if ohne_ and not any(map(preis_ok, ohne_)) else _SS_TEXT_KEIN_VIERTEL)[:120]; return r
    for i in sorted(Z):
        a_ = ab0 if i == 0 else q[i]
        r['zeilen'].append([iso(a_), iso(echt_plus(a_, Z[i]))])
    r['kwh'] = round(sum(Z.values()) / 60.0 * p_akku, 3); r['netz_kwh'] = round(sum(Z[i] - Zpv.get(i, 0) for i in Z) / 60.0 * p_ac, 3); r['pv_kwh'] = round(sum(Zpv.values()) / 60.0 * p_ac, 3)
    i0 = min(Z)
    r['status'] = ('Nachladen %s (%s kWh%s)' % (ger_zeit(ab0 if i0 == 0 else q[i0], jetzt), _k(round(r['netz_kwh'] + r['pv_kwh'], 3), 2),
                                               (', davon %s aus PV' % _k(r['pv_kwh'], 2)) if r['pv_kwh'] else ''))[:120]
    return r


def ss_nachladen(soc0, K, pv, lief, pr, q, jetzt, lw, haus=None):
    """NACHLADEN_V1: -> {tief_pct, tief_um, bedarf_kwh, kwh, netz_kwh, zeilen [[ab, bis], ...], status} -- die Menge bis S am Tiefstand (nie darueber) in den
    guenstigsten Vierteln vor dem Tiefstand (Fenster: _SS_FENSTER_ANTEIL); lw = ss_ladeweg (ohne moeglich und scharf: keine Zeilen, status = sein Text).
    NACHLADEN_HAUS_V1 (V142): haus = {'pv_kwh': [kWh PV-Ueberschuss des Hauses je Viertel], 'netz_ok': [bool: das Haus bezieht Netz, keine WP, keine eigene
    Lieferung]} -- dann zuerst PV (Zeit), dann die Netz-Viertel (Preis); dazu pv_kwh (aus PV) im Ergebnis. haus None oder Schalter aus: Kandidaten wie V141.
    NACHLADEN_JETZT_V1 (V142): in Viertel 0 nur die Minuten ab jetzt. Rein bis auf die Uhr der Zeilen (q)."""
    if _SS_FUELLEN and _NACHLADEN and lw.get('moeglich') and lw.get('scharf'):   # ZUSATZ_FUELLEN_V1
        return ss_fuellen(soc0, K, pv, lief, pr, q, jetzt, haus)
    S_ = K['schutz_pct']; kap = K['kap_kwh']; n_ = len(pv)
    s = ss_bahn(soc0, K, pv, lief)
    T = ss_pv_ladung(s, K, pv)
    tt = min(range(T + 1), key=lambda t_: (s[t_], t_))
    tief = s[tt]
    r = {'tief_pct': round(tief, 1), 'tief_um': iso(q[tt]) if tt < n_ else (iso(echt_plus(q[-1], 15)) if n_ else None),
         'bedarf_kwh': round(max(0.0, S_ - tief) / 100.0 * kap, 3), 'kwh': 0.0, 'netz_kwh': 0.0, 'zeilen': [], 'status': None}
    if _NACHLADEN_SPERRE:   # NACHLADEN_SPERRE_V1: die naechste eigene PV-Ladung (Ende der Sperre); ohne im Horizont dessen Ende
        r['pv_um'] = iso(q[T]) if T < n_ else (iso(echt_plus(q[-1], 15)) if n_ else None)
    if S_ - tief <= _SS_EPS_PCT:
        return r
    if not (_NACHLADEN and lw.get('moeglich') and lw.get('scharf')):
        r['status'] = _SS_TEXT_GESPERRT if (not _NACHLADEN and lw.get('moeglich')) else (lw.get('text') or _SS_TEXT_KEIN); return r   # NACHLADEN_FREI_V1
    if T == 0:   # die eigene PV laedt ihn jetzt schon: kein Netzladen
        r['status'] = 'eigene PV l\u00e4dt'; return r
    gr_ = _SS_FENSTER_ANTEIL * S_
    not_ = s[0] < gr_ - 1e-9   # schon unter der halben Grenze: sofort, der Reihe nach (nicht nach Preis)
    tg_ = next((t_ for t_ in range(1, tt + 1) if s[t_] < gr_ - 1e-9), tt)
    fen = list(range(0, max(1, tt) if not_ else min(tt, tg_)))
    if not fen:
        r['status'] = 'Nachladen: kein Viertel vor dem Tiefstand'; return r
    mx_ = K.get('max_ct')
    p_akku = K['lade_w'] / 1000.0 * K['wirk']   # kWh je Stunde in den Akku
    cap = dict((i, 15) for i in fen); ab0 = q[0]
    if _NACHLADEN_JETZT and 0 in cap:   # NACHLADEN_JETZT_V1: im laufenden Viertel nur die Minuten ab jetzt -- die Zeile beginnt an der angebrochenen Minute
        # (<= jetzt: sie gilt schon im Moment des Schreibens, kein 'aus' dazwischen -- Zweitpruefer Paket 17 SOLL 2; geladen wird hoechstens so viel wie geplant)
        v0_ = min(15, int(max(0.0, (jetzt - q[0]).total_seconds()) // 60))
        cap[0] = 15 - v0_; ab0 = q[0] + dt.timedelta(minutes=v0_)
    rest = (S_ - tief) / 100.0 * kap; Z = {}; Zpv = {}
    if haus is not None and _NACHLADEN_HAUS and not not_:   # NACHLADEN_HAUS_V1: zuerst PV (Zeit), dann die Netz-Viertel des Hauses (Preis)
        p_ac = K['lade_w'] / 1000.0   # kWh je Stunde am AC-Eingang
        for i in fen:
            if rest <= 1e-6:
                break
            m_ = min(cap[i], int(math.floor(max(0.0, float(haus['pv_kwh'][i])) / p_ac * 60.0 + 1e-9)), int(math.floor(rest / p_akku * 60.0 + 1e-9)))
            if m_ > 0:
                Z[i] = Zpv[i] = m_; rest -= m_ / 60.0 * p_akku
        nz_ = [i for i in fen if haus['netz_ok'][i]]
        kand = sorted((i for i in nz_ if mx_ is None or pr[i] <= mx_ + 1e-9), key=lambda i: (pr[i], -i))
        for i in kand:
            if rest <= 1e-6:
                break
            m_ = min(cap[i] - Z.get(i, 0), int(math.floor(rest / p_akku * 60.0 + 1e-9)))   # ganze Minuten, abgerundet: nie ueber S
            if m_ <= 0:
                if int(math.floor(rest / p_akku * 60.0 + 1e-9)) <= 0:
                    break
                continue
            Z[i] = Z.get(i, 0) + m_; rest -= m_ / 60.0 * p_akku
        if not Z:
            r['status'] = (('Nachladen \u00fcber der Preisgrenze (%s ct)' % _k(mx_, 0)) if nz_ and not kand else _SS_TEXT_KEIN_VIERTEL)[:120]; return r
    else:
        kand = sorted((i for i in fen if mx_ is None or pr[i] <= mx_ + 1e-9), key=(lambda i: i) if not_ else (lambda i: (pr[i], -i)))
        if not kand:
            r['status'] = ('Nachladen \u00fcber der Preisgrenze (%s ct)' % _k(mx_, 0))[:120]; return r
        for i in kand:
            if rest <= 1e-6:
                break
            m_ = min(cap[i], int(math.floor(rest / p_akku * 60.0 + 1e-9)))   # ganze Minuten, abgerundet: nie ueber S
            if m_ <= 0:
                if cap[i] <= 0:   # NACHLADEN_JETZT_V1: das laufende Viertel ist vorbei -- das naechste
                    continue
                break
            Z[i] = m_; rest -= m_ / 60.0 * p_akku
    for i in sorted(Z):
        a_ = ab0 if i == 0 else q[i]
        r['zeilen'].append([iso(a_), iso(echt_plus(a_, Z[i]))])
    r['kwh'] = round(sum(Z.values()) / 60.0 * p_akku, 3); r['netz_kwh'] = round(sum(Z[i] - Zpv.get(i, 0) for i in Z) / 60.0 * K['lade_w'] / 1000.0, 3)
    if haus is not None and _NACHLADEN_HAUS and not not_:
        r['pv_kwh'] = round(sum(Zpv.values()) / 60.0 * K['lade_w'] / 1000.0, 3)   # NACHLADEN_HAUS_V1: am AC-Eingang aus dem PV-Ueberschuss
    if not Z:
        r['status'] = 'Nachladen: weniger als eine Minute n\u00f6tig'
    elif rest > 0.01 * kap:
        r['status'] = ('Nachladen reicht nicht: %s von %s kWh vor dem Tiefstand' % (_k(r['kwh'], 2), _k(r['bedarf_kwh'], 2)))[:120]
    else:
        i0 = min(Z)
        r['status'] = ('Nachladen %s (%s kWh%s)' % (ger_zeit(ab0 if i0 == 0 else q[i0], jetzt), _k(round(r['netz_kwh'] + r.get('pv_kwh', 0.0), 3), 2),
                                                   (', davon %s aus PV' % _k(r['pv_kwh'], 2)) if r.get('pv_kwh') else ''))[:120]
    return r


def ss_probe_min(K):
    """ZUSATZ_FUELLEN_V1: so viele Minuten muss er laden, bis _SS_OBEN_PKT Punkte angekommen sein muessten (ein grosser Akku braucht Stunden je Punkt). Rein."""
    return _SS_OBEN_PKT / 100.0 * K['kap_kwh'] / (K['lade_w'] / 1000.0 * K['wirk']) * 60.0


def ss_wirkt_nicht(e, K, jetzt, D=None):
    """NACHLADEN_V1 Fehlerkanal: -> True, wenn der Ladeschalter laut HA seit >= _SS_WIRKT_MIN an ist und weder der Ladestand seit dem Einschalten stieg
    (Datei, Feld lade -- nur ein scharfer Lauf merkt es) noch der AC-Eingang mehr als _SS_AC_MIN_W zeigt (unbekannt zaehlt nicht als Wirkung). Wirft nie."""
    try:
        li = e.get('ladeweg_ist')
        if not isinstance(li, dict) or li.get('an') is not True:
            return False
        seit_ = dt.datetime.fromisoformat(str(li.get('seit')))
        if (jetzt - seit_).total_seconds() / 60.0 < _SS_WIRKT_MIN:
            return False
        if _ss_zahl(li.get('ac_in_w')) and li['ac_in_w'] > _SS_AC_MIN_W:
            return False
        if _SS_FUELLEN and not _ss_zahl(li.get('ac_in_w')) and 'lade_w' in K and (jetzt - seit_).total_seconds() / 60.0 < ss_probe_min(K):   # nur am Ladestand zu sehen
            return False
        d_ = (rv_lesen() if D is None else D).get(str(K.get('did') or e.get('id'))) or {}; la_ = d_.get('lade')
        if _SS_FUELLEN and (e['soc'] >= _SS_OBEN_AB or e['soc'] - (d_.get('laden') or {}).get('von', 100.0) >= _SS_OBEN_STIEG):   # seine eigene Ladegrenze (ss_wand), kein Fehler
            return False
        if not (isinstance(la_, dict) and _ss_zahl(la_.get('soc'))):
            return False
        return float(e['soc']) <= la_['soc'] + 1e-9
    except Exception:
        return False


def ss_nachgeladen_bis(did, jetzt, D=None):
    """NACHLADEN_SPERRE_V1: -> datetime bis zu dem der Speicher did nach einem Nachladen nichts liefert, oder None (keine/abgelaufene Sperre). Wirft nie."""
    try:
        b_ = ((rv_lesen() if D is None else D).get(str(did)) or {}).get('nachgeladen_bis')
        t_ = dt.datetime.fromisoformat(b_) if isinstance(b_, str) else None
        return t_ if t_ is not None and t_ > jetzt else None
    except Exception:
        return None


def ss_merker(did, jetzt, D=None):
    """ZUSATZ_FUELLEN_V1: -> (fuellt, oben) aus ruheverlust.json -- der Zeitpunkt, bis zu dem die begonnene Fuellung des Speichers did fertig sein soll, und die Ladegrenze des Geraets, an der
    er zuletzt nichts mehr annahm (%); je None ohne Eintrag. Wirft nie."""
    f_ = o_ = None
    try:
        d_ = (rv_lesen() if D is None else D).get(str(did)) or {}
        t_ = dt.datetime.fromisoformat(d_['fuellt']) if isinstance(d_.get('fuellt'), str) else None
        f_ = t_ if t_ is not None and t_.tzinfo is not None else None
        ob_ = d_.get('oben')
        if isinstance(ob_, dict) and _ss_zahl(ob_.get('soc')) and dt.timedelta(0) <= jetzt - dt.datetime.fromisoformat(ob_['t']) < dt.timedelta(days=_SS_OBEN_TAGE): o_ = float(ob_['soc'])
    except Exception:
        pass
    return f_, o_


def ss_text(sc):
    """SPEICHER_SCHUTZ_V1: der Klartext der Schutz-Lage eines Speichers (ohne 'Schutz S %') -> Text oder None. Rein."""
    t_ = []
    if sc.get('wirkt_nicht'):
        t_.append(_SS_TEXT_WIRKT)
    if sc.get('nachgeladen_bis'):   # NACHLADEN_SPERRE_V1
        nb_ = str(sc['nachgeladen_bis'])   # Nachpruefer KANN E: mit Datum (die Sperre kann ueber Mitternacht reichen)
        t_.append('liefert nicht bis %s.%s. %s (nachgeladen)' % (nb_[8:10], nb_[5:7], nb_[11:16]))
    nl_ = sc.get('nachladen') or {}
    if (nl_.get('bedarf_kwh') or 0) > 0 and not nl_.get('zeilen'):
        t_.append('Tiefstand %s %%' % _k(sc.get('tief_pct'), 0))
    if nl_.get('status'):
        t_.append(nl_['status'])
    elif sc.get('ladeweg_text'):
        t_.append(sc['ladeweg_text'])
    return '; '.join(t_) if t_ else None


def ss_wand(d, soc, li, K, jetzt, fuellt):
    """ZUSATZ_FUELLEN_V1: die eigene Ladegrenze des Speichers erkennen (viele hoeren bei 80 % auf, der Mensch stellt sie am Geraet) -> None, schreibt d['laden'] und d['oben'].
    laden: hoechster Ladestand dieser Fuellung (soc), ihr tiefster (von), dazu wie lange der Ladeschalter seit dem hoechsten an war (min), auch ueber Schaltpausen: zwischen zwei Laeufen
    ging er oft schon wieder aus. Steigt oder faellt der Ladestand, zaehlt es neu. Rein bis auf d."""
    ob_ = d.get('oben')
    if isinstance(ob_, dict) and _ss_zahl(ob_.get('soc')) and soc > ob_['soc'] + 1.0: d.pop('oben')   # widerlegt
    la_ = d.get('laden') if isinstance(d.get('laden'), dict) else None; an_ = li.get('an') is True
    m_ = 0.0
    try:
        se_ = dt.datetime.fromisoformat(str(li.get('seit')))
        v_ = max(dt.datetime.fromisoformat(la_['t']), jetzt - dt.timedelta(minutes=30)) if la_ else jetzt
        m_ = max(0.0, ((jetzt if an_ else min(jetzt, se_)) - (max(v_, se_) if an_ else v_)).total_seconds() / 60.0)
    except Exception:
        pass
    if la_ is None:
        la_ = {'soc': soc, 'von': soc, 'min': 0.0}
    elif soc > la_['soc'] or soc < la_['soc'] - 1.5:
        la_ = {'soc': soc, 'von': min(la_['von'], soc), 'min': 0.0}
    else:
        if an_ and _ss_zahl(li.get('ac_in_w')) and li['ac_in_w'] > 0.1 * K['lade_w']: m_ /= 3.0   # er nimmt Strom: laedt langsam oder reicht ihn an Verbraucher durch -- laenger zusehen, dann entscheidet der Ladestand
        try: m_ -= (jetzt - dt.datetime.fromisoformat(la_['t'])).total_seconds() / 60.0 * K['ruhe_w'] / (K['lade_w'] * K['wirk'])   # was er im Stillstand verlor, kam auch an
        except Exception: pass
        la_ = dict(la_, min=round(max(0.0, la_['min'] + m_), 2))
    la_['t'] = iso(jetzt)
    if la_['min'] >= max(_SS_OBEN_MIN, ss_probe_min(K)) and (la_['soc'] >= _SS_OBEN_AB or la_['soc'] - la_['von'] >= _SS_OBEN_STIEG):   # eine frueher gemerkte Grenze zaehlt hier nicht: sonst gilt mit gezogenem Kabel jeder tiefere Stand als neue Grenze, und der Alarm schweigt
        d['oben'] = {'soc': la_['soc'], 't': iso(jetzt)}
    if an_ or fuellt: d['laden'] = la_
    else: d.pop('laden', None)


def rv_merken(E, jetzt, out):
    """RUHEVERLUST_V1 (nur ein scharfer Lauf): je Speicher mit Lieferplan die ruhige Strecke fortschreiben bzw. abschliessen, dazu das Feld lade (Ladestand beim
    Einschalten des Ladeschalters) -> Text. Wirft nie."""
    try:
        D = rv_lesen(); n_neu = 0
        pv0 = float(out['R']['pv'][0]) if out['R']['pv'] else 0.0
        for x_ in (E.get('lieferplaene') or []):
            p_ = x_.get('plan'); did = str(x_.get('id'))
            e_ = next((y_ for y_ in (E.get('speicher') or []) if isinstance(y_, dict) and str(y_.get('id')) == did and y_.get('fuehrung') == 'lieferplan'), None)
            if not isinstance(p_, dict) or e_ is None or e_.get('fehler') or not _ss_zahl(e_.get('soc')):
                continue
            d_ = dict(D.get(did) or {})
            soc = float(e_['soc']); li = e_.get('ladeweg_ist') if isinstance(e_.get('ladeweg_ist'), dict) else {}
            if li.get('an') is True:   # das Feld lade: Ladestand beim ersten Lauf mit Ladeschalter an
                if not isinstance(d_.get('lade'), dict):
                    d_['lade'] = {'seit': iso(jetzt), 'soc': soc}
            else:
                d_.pop('lade', None)
            nf_ = ((p_.get('schutz') or {}).get('nachladen') or {})
            if nf_.get('fuellt'): d_['fuellt'] = nf_['fuellt']   # ZUSATZ_FUELLEN_V1
            else: d_.pop('fuellt', None)
            if _SS_FUELLEN:
                try: ss_wand(d_, soc, li, ss_kennwerte(e_, lieferplan_kennwerte(e_)), jetzt, nf_.get('fuellt'))
                except Exception: d_.pop('laden', None)
            if _NACHLADEN_SPERRE:   # NACHLADEN_SPERRE_V1: Zeilen fuer das laufende/naechste Viertel oder Schalter an -> bis zur naechsten eigenen PV-Ladung
                sc_ = p_.get('schutz') if isinstance(p_.get('schutz'), dict) else {}
                zl_ = (sc_.get('nachladen') or {}).get('zeilen') or []
                bald_ = any(dt.datetime.fromisoformat(z_[0]) < jetzt + dt.timedelta(minutes=30) for z_ in zl_)
                nb_ = d_.get('nachgeladen_bis')
                nb_t = dt.datetime.fromisoformat(nb_) if isinstance(nb_, str) else None
                if li.get('an') is True or bald_:
                    b_ = dt.datetime.fromisoformat(sc_['pv_um']) if sc_.get('pv_um') else jetzt + dt.timedelta(hours=48)
                    d_['nachgeladen_bis'] = iso(max(b_, nb_t) if nb_t is not None else b_)
                elif nb_t is not None:   # Nachpruefer Paket 17 SOLL A: ohne Laden kuerzt der Plan die Sperre bis zu seiner eigenen PV-Ladung (nie verlaengert)
                    pu_ = dt.datetime.fromisoformat(sc_['pv_um']) if isinstance(sc_.get('pv_um'), str) else None
                    if pu_ is not None and pu_ < nb_t:
                        nb_t = pu_
                        d_['nachgeladen_bis'] = iso(nb_t)
                    if nf_.get('ohne_pv') and nb_t > jetzt:
                        d_['nachgeladen_bis'] = iso(max(nb_t, pu_ or nb_t)); nb_t = max(nb_t, pu_ or nb_t)   # ZUSATZ_FUELLEN_V1: ohne eigene PV in Sicht gilt die Sperre weiter
                    if nb_t <= jetzt:
                        d_.pop('nachgeladen_bis', None)
            ruhig = (str(e_.get('status')).lower() in ('online', 'on') and e_.get('modus') is not None and 'storage' in str(e_.get('modus')).lower()
                     and p_.get('auftrag') == 'storage' and not ((p_.get('schutz') or {}).get('nachladen') or {}).get('zeilen')
                     and li.get('an') is not True and not (_ss_zahl(li.get('ac_in_w')) and li['ac_in_w'] > _SS_AC_MIN_W)
                     and pv0 < _RV_PV_MAX_KWH and _RV_BAND[0] <= soc <= _RV_BAND[1])
            an_ = d_.get('anker') if isinstance(d_.get('anker'), dict) else None
            le_ = d_.get('letzt') if isinstance(d_.get('letzt'), dict) else None
            def zu(a_, l_):   # die Strecke abschliessen
                try:
                    h_ = (dt.datetime.fromisoformat(l_['t']) - dt.datetime.fromisoformat(a_['t'])).total_seconds() / 3600.0
                    if h_ < _RV_MIN_H or l_['soc'] > a_['soc']:
                        return 0
                    K_ = lieferplan_kennwerte(e_)
                    w_ = (a_['soc'] - l_['soc']) / h_ / 100.0 * K_['kap_kwh'] * 1000.0
                    if not (0.0 <= w_ <= _RV_W_MAX):
                        return 0
                    alt_ = d_.get('w') if _ss_zahl(d_.get('w')) and isinstance(d_.get('n'), int) and d_['n'] >= 1 else ss_kennwerte(e_, K_).get('ruhe_w', w_)
                    g_ = min(0.5, h_ / _RV_TAU_H)
                    d_['w'] = round(alt_ + g_ * (w_ - alt_), 2); d_['n'] = int(d_.get('n') or 0) + 1; d_['stand'] = iso(jetzt)
                    return 1
                except Exception:
                    return 0
            if ruhig and an_ and le_ and (jetzt - dt.datetime.fromisoformat(le_['t'])).total_seconds() / 3600.0 <= _RV_LUECKE_H and soc <= le_['soc'] + 1e-9:
                d_['letzt'] = {'t': iso(jetzt), 'soc': soc}
                if (jetzt - dt.datetime.fromisoformat(an_['t'])).total_seconds() / 3600.0 >= _RV_MAX_H:
                    n_neu += zu(an_, d_['letzt']); d_['anker'] = dict(d_['letzt'])
            else:
                if an_ and le_:
                    n_neu += zu(an_, le_)
                d_['anker'] = {'t': iso(jetzt), 'soc': soc} if ruhig else None
                d_['letzt'] = dict(d_['anker']) if ruhig else None
            D[did] = d_
        st_ = rv_schreiben(D, jetzt)
        return 'Ruheverlust %s (%d neu)' % (st_, n_neu)
    except Exception as e_:
        return ('Ruheverlust FEHLER: %s' % e_)[:120]


def _auto_zahl(x):
    try:
        v = float(x)
        return None if math.isnan(v) else v
    except (TypeError, ValueError):
        return None


def auto_ladepunkt_titel():
    """LADEPUNKT_ROLLE_V1 (A7, 10.12.2026): der Ladepunkt aus der Rolle auto.laedt statt eines festen Titels des Referenzstandorts -- die
    evcc-Integration benennt sie binary_sensor.evcc_<titel>_charging; -> <titel> (klein) oder None (Rolle fehlt, andere Form: dann der erste
    Ladepunkt wie bisher). Wirft nie."""
    import re as _re
    try:
        oid = str(_VT_ANLAGE.ent('auto.laedt')).split('.', 1)[-1]
    except Exception:
        return None
    m_ = _re.match(r'^evcc_(.+)_charging$', oid)
    return m_.group(1) if m_ else None


def _ladepunkt_slug(t):   # LADEPUNKT_ROLLE_V1: Titel wie ihn die evcc-Integration in die object_id schreibt (klein, Sonderzeichen -> _)
    import re as _re
    return _re.sub(r'[^a-z0-9]+', '_', str(t or '').lower()).strip('_')


def _rahmen_mensch(feld, ist):
    """EVCC_GRENZEN_V1: Reserve ('residual', W) und Vorfahrt ('prio', %) stellt auch die App in evcc, fuer den Augenblick. Der Plan rechnet mit dem Wert des Menschen:
    steht in evcc gerade unserer, gilt der gemerkte (Treiber EvccRahmen, zustand.json), sonst der gelesene. Wirft nie."""
    try:
        with open(os.path.join(HOME, 'treiber', 'evcc_rahmen', 'zustand.json'), encoding='utf-8') as fh: z = json.load(fh)['rahmen']
        w_, m_ = float(z['wir'][feld]), float(z['mensch'][feld])
        return m_ if abs(w_ - float(ist)) <= 1.0 else ist
    except Exception: return ist


# LADEPLAN_VIERTEL_V1 (24.12.2026, Betreiber: der Ladeplan aus evcc muss auf jeden Fall stimmen): der Plan legte das Laden durchgehend vom ersten bis zum letzten geplanten Viertel, mit
# der Menge bis zum Ladelimit; evcc waehlt aber einzelne Viertel und nur die Menge bis zum Ziel des Ladeplans. Ein Ladeplan in kWh (evcc kennt den Ladestand nicht) und einer ueber dem
# Ladelimit fehlten ganz, ebenso ein Ziel hinter den bekannten Preisen. Rueckweg: False.
LADEPLAN_VIERTEL = True
_LPL_ETA = 0.85   # evcc rechnet so vom Ladestand auf die Energie an der Wallbox (core/soc ChargeEfficiency)


def lpl_ablauf(V, std, laeuft, bis, vor_h=0.0, bekannt=True):
    """LADEPLAN_VIERTEL_V1: wie evcc seine Viertel V abfaehrt, bis std Stunden geladen sind (core/loadpoint_plan.go, plannerActive) -> ([(von, bis)], Ende des ersten ausgelassenen Rests oder None). Laedt es noch nicht,
    laesst evcc einen Rest unter 14 Minuten aus, wenn spaeter noch einer kommt; laedt es, macht es ueber eine kuerzere Luecke weiter, und fehlt am Ende eines Blocks weniger als ein Viertel, gleich fertig. Wird die Zeit bis zum Ziel
    knapp, laedt es ab da durch. vor_h: so viel haelt evcc fuer kurz vor dem Ziel zurueck (Vorkonditionierung); bekannt: die Preise reichen bis zum Ziel. Alle Zeiten in UTC (Zeitumstellung). Rein."""
    m14, q15 = dt.timedelta(minutes=14), dt.timedelta(minutes=15); B = []; O = []; rest = dt.timedelta(hours=std); aus = None
    for a, b in V:
        if B and a <= B[-1][1]: B[-1][1] = max(b, B[-1][1])
        else: B.append([a, b])
    for k in range(len(B)):
        a, b = B[k]
        if a > bis - rest and not (O and a - O[-1][1] < m14): a, b = max(bis - rest, O[-1][1] if O else V[0][0]), bis + rest
        elif O and a - O[-1][1] < m14: a = O[-1][1]
        elif not (laeuft and k == 0) and b - a < m14 and k + 1 < len(B):
            if -(-b.timestamp() // 900) * 900 == B[k + 1][0].timestamp(): B[k + 1][0] -= b - a   # gleich dahinter geht es weiter: der Rest rueckt dorthin
            else: aus = aus or b
            continue
        b = min(b, a + rest); rest -= b - a
        if bekannt and dt.timedelta(hours=vor_h) < rest < q15: b += rest; rest *= 0
        O.append((a, b))
        if not rest: break
    return O, aus


LPL_LANGSAM = (50.0, 50.0, 1.0)   # core/soc/estimator.go: ueber 50 % nimmt ein Auto hoechstens 50 kW, bei 100 % noch 1 kW, dazwischen gerade
LPL_RESERVE = 0.05         # so viel Zeit legt evcc obendrauf, hoechstens eine Viertelstunde (core/loadpoint_plan.go, planMargin; aeltere Fassungen nichts)


def _lpl_voll_kw(kw, std, kwh, kap, ziel):
    """LADEPLAN_VOLL_V1: mit welcher Leistung rechnet evcc? kw ist, was die Wallbox kann; nimmt das Auto weniger, sagt evcc das nirgends, aber seine Dauer std verraet es. kap: Akku samt Ladeverlust, ziel: Prozent
    (0: eine Menge in kWh, dann wird es am Ende nicht langsamer). Rein."""
    ab, oben, unten = LPL_LANGSAM
    def dauer(p):
        x = min(kwh, max(0.0, (ziel - (100.0 - (p - unten) * (100.0 - ab) / (oben - unten))) / 100.0 * kap)) if kap > 0 and ziel > 0 and p > unten else 0.0
        return (kwh - x) / p + x / ((p + unten) / 2.0)
    d = dauer(kw)
    if std <= d + min(LPL_RESERVE * d, 0.25) + 0.02: return kw
    lo, hi = min(kw, kwh / std), kw   # dauer faellt mit der Leistung
    for _ in range(40):
        m = (lo + hi) / 2.0
        if dauer(m) > std: lo = m
        else: hi = m
    return hi


def lpl_lesen(A, j, lp, jetzt):
    """LADEPLAN_VIERTEL_V1: der Ladeplan, den evcc gerade verfolgt -> None oder {'kwh' an der Wallbox bis zum Ziel, 'soc' des Ziels, 'kw', 'viertel': [(von, bis)] (evccs eigene Wahl), 'bis': Ziel, 'offen_kwh',
    'offen_ab', 'offen_bis': was evcc erst noch verteilt, 'ab': gelesen, 'laeuft': er laedt gerade}. LADEPLAN_ALT_V1: ein aelteres evcc (ohne das Feld plan) nennt nur Anfang und Ende seiner Viertel; dazwischen nimmt es
    die billigsten, bis das Ziel erreicht ist. Kennt es auch das Ziel nicht, None: dann gilt planProjectedStart bis planProjectedEnd wie frueher. Rein, wirft nie."""
    try:
        zeit = lambda x: parse_iso(x).astimezone(dt.timezone.utc); jetzt = jetzt.astimezone(dt.timezone.utc)   # in Ortszeit rechnete Python ueber die Zeitumstellung eine Stunde falsch
        soc_z, e_z = _auto_zahl(lp.get('effectivePlanSoc')) or 0.0, _auto_zahl(lp.get('planEnergy')) or 0.0
        alt = None if 'plan' in lp else (zeit(lp['planProjectedStart']), zeit(lp['planProjectedEnd']))
        V = sorted((max(zeit(x['start']), jetzt), zeit(x['end'])) for x in lp.get('plan') or [] if x.get('start') and x.get('end')); V = [v for v in V if v[1] > v[0]]
        t = lp['effectivePlanTime'] if 'effectivePlanTime' in lp else lp.get('planTime')   # null: evcc verfolgt keinen, auch wenn planEnergy noch von frueher dasteht
        bis = zeit(t) if t and not str(t).startswith('0001') else None
        if bis is None or not (V or bis > jetzt) or not (soc_z > 0 or e_z > 0): return None
        i_max = _auto_zahl(lp.get('effectiveMaxCurrent')) or _auto_zahl(lp.get('maxCurrent')); ph = next((x for x in (_auto_zahl(lp.get('phasesConfigured')), _auto_zahl(lp.get('phasesActive'))) if x in (0.0, 1.0, 2.0, 3.0)), 0.0) or 3.0
        kw = i_max * ph * AUTO_U_V / 1000.0; std = sum((b - a).total_seconds() for a, b in V) / 3600.0; kap, s, z = A.get('kap_kwh'), A.get('soc'), A.get('ziel')
        ist = (_auto_zahl(lp.get('chargePower')) or 0.0) / 1000.0
        if lp.get('planActive') and ist >= 1.0: kw = min(kw, ist)   # der Ladeplan laedt gerade: so viel nimmt das Auto wirklich (einphasig, Grenze am Stromkreis)
        if soc_z > 0 and kap and s:
            r = _auto_zahl(lp.get('chargeRemainingEnergy')) or 0.0; ref = (z - s) / 100.0 * kap if z and z > s else 0.0; r = next((x / ref for x in (r, r / 1000.0) if ref > 0 and 1.0 <= x / ref <= AUTO_PLAUS_HI), 1.0 / _LPL_ETA)
            soll = max(0.0, soc_z - s) / 100.0 * kap * r   # wie viel je Prozent, sagt evcc selbst mit seiner Restenergie
        elif soc_z > 0: soll = std * kw
        else: g = (_auto_zahl(lp.get('chargedEnergy')) or 0.0) / 1000.0; soll = e_z - g if g < e_z else e_z   # Naeherung: evcc zaehlt ab dem Setzen des Ladeplans
        if soll <= 0.05: return None
        voll = kw
        fc = [x.get('end') if isinstance(x, dict) else x[1] for x in ((j.get('forecast') or {}).get('grid') or []) if isinstance(x, dict) or isinstance(x, list) and len(x) > 1]   # [Beginn, Ende, Preis] in Sekunden, aelter: {start, end, value}
        ende = max((dt.datetime.fromtimestamp(x, dt.timezone.utc) if _auto_zahl(x) else zeit(x) for x in fc if x), default=None); off = 0.0; ab = None
        if alt and alt[0] <= jetzt < alt[1]: V = [(jetzt, min(alt[1], dt.datetime.fromtimestamp((jetzt.timestamp() // 900 + 1) * 900, dt.timezone.utc)))]   # sein erstes Viertel ist dieses
        elif V and not (ende and bis > ende):   # seine Viertel reichen bis zum Ziel: die Menge verteilt sich auf ihre Dauer (evcc plant mit dem, was Auto und Box koennen, und laedt gegen Ende langsamer). kw ist hier nur ihr Mittel, fuer den Ablauf; wie schnell es wann laedt, sagt _ladeplan_viertel (vt_02)
            if soc_z <= 0: soll = min(e_z, std * kw)
            voll = _lpl_voll_kw(kw, std, soll, kap * r if soc_z > 0 and kap and s else 0.0, soc_z)
            if soll < std * kw: kw = soll / std
        an = bool(lp.get('planActive'))
        if an and (not V or V[0][0] > jetzt): V = [(jetzt, jetzt)] + V   # sein Viertel ist eben zu Ende, evcc laedt noch: ob es weitermacht, sagt der Ablauf
        V, aus = lpl_ablauf(V, soll / kw, an, bis, (_auto_zahl((lp.get('effectivePlanStrategy') or {}).get('precondition')) or 0.0) / 3600.0, not (ende and bis > ende)); V = [v for v in V if v[1] > v[0]]; std = sum((b - a).total_seconds() for a, b in V) / 3600.0
        if std * kw < soll - 0.05: off = soll - std * kw; ab = aus or (max(jetzt, min(ende, bis)) if ende and bis > ende else jetzt)
        if alt and off: ab = max(alt[0], V[-1][1] if V else jetzt)
        return {'kwh': round(soll, 3), 'soc': soc_z or None, 'kw': voll, 'viertel': V, 'bis': bis, 'offen_kwh': round(off, 3), 'offen_ab': ab, 'offen_bis': min(bis, alt[1]) if alt else bis, 'ab': jetzt, 'laeuft': an}
    except Exception:
        return None


EVCC_AUSZUG = ('loadpoints', 'vehicles', 'smartCostAvailable', 'smartCostType', 'tariffGrid', 'prioritySoc', 'residualPower', 'bufferSoc', 'bufferStartSoc')


def evcc_auszug(j):
    """MIT_APP_V1: was der Plan ueber die Autos aus evccs Antwort liest, damit basis/mitapp.py dieselbe Lage mit einem anderen Ladestand noch einmal lesen kann; ohne angestecktes Auto None. Wirft nie."""
    try:
        j = j.get('result', j); G = (j.get('forecast') or {}).get('grid')
        if not any(isinstance(l, dict) and l.get('connected') and lp_auto(l) for l in j.get('loadpoints') or ()): return None
        return dict({k: j[k] for k in EVCC_AUSZUG if k in j}, **({'forecast': {'grid': G}} if G else {}))
    except Exception: return None


def lpl_dazu(A, j, lp):
    """LADEPLAN_VIERTEL_V1: den Ladeplan an die gelesene Ladung haengen; die offene Menge reicht mindestens bis zu seinem Ziel. Ohne Ladeplan bleibt A, wie es ist. Wirft nie."""
    if not LADEPLAN_VIERTEL or not A.get('angesteckt') or not (A.get('p_min_kw') and A.get('p_max_kw') and 1.0 <= A['p_min_kw'] <= A['p_max_kw'] <= AUTO_PMAX_KW) or A.get('modus') not in AUTO_MODI_PV: return A
    L = lpl_lesen(A, j, lp, now_tz()); ok = str(A.get('status', '')).startswith('OK'); s, z = A.get('soc'), A.get('ziel')
    if L is None: return A
    hoch = bool(L['soc'] and z and L['soc'] > z)   # der Ladeplan geht ueber das Ladelimit: evcc nennt die Menge dann bald bis hier, bald bis dort
    rest = A['rest_kwh'] if ok and not hoch else 0.0
    if not ok or A['rest_kwh'] <= 0.0 or hoch: A['status'] = 'OK: Ladeplan %.1f kWh bis %s' % (L['kwh'], L['bis'].astimezone(TZ).strftime('%d.%m. %H:%M'))
    if not s: A['ohne_soc'] = True
    A.update(ladeplan=L, rest_kwh=round(max(rest, L['kwh']), 2))
    if 'plan' in lp: A['plan_von'], A['plan_bis'] = (L['viertel'][0][0].astimezone(TZ), L['viertel'][-1][1].astimezone(TZ)) if L['viertel'] else (None, None)
    return A


def auto_ladung_lesen(j, titel=False, lp_=None):
    """die laufende Ladung aus evcc (auto_ladung_roh) mit dem Ladeplan, den evcc gerade verfolgt (LADEPLAN_VIERTEL_V1). Wirft nie."""
    lp = []; A = auto_ladung_roh(j, titel, lp_, lp)
    return lpl_dazu(A, j.get('result', j), lp[0]) if lp else A


def auto_ladung_roh(j, titel, lp_, gelesen):
    """V29: evcc /api/state -> dict mit status ('OK: ...' | 'RUECKFALL: ...'), rest_kwh, Leistung, Modus, Plan. Rechnet nur. Wirft nie.
    LADEPUNKT_ROLLE_V1: titel (Vorgabe: aus der Rolle auto.laedt, auto_ladepunkt_titel) waehlt den Ladepunkt, sonst der erste.
    LADEPUNKTE_V1 (V144): lp_ = ein Ladepunkt aus j (dann keine Wahl); 'der erste' ist der erste AUTO-Ladepunkt (lp_auto) -- ein Ladepunkt,
    den evcc als Waermeerzeuger fuehrt (chargerFeatureHeating), ist kein Auto (am Referenzstandort gibt es keinen: gleich)."""
    A = {'status': 'RUECKFALL: nicht gelesen', 'angesteckt': False, 'rest_kwh': 0.0}
    try:
        j = j.get('result', j) if isinstance(j, dict) else {}
        lps = j.get('loadpoints') or []
        t_ = auto_ladepunkt_titel() if titel is False else titel   # LADEPUNKT_ROLLE_V1
        _la = [l for l in lps if lp_auto(l)] if _LADEPUNKTE else lps   # LADEPUNKTE_V1
        lp = lp_ if lp_ is not None else next((l for l in lps if isinstance(l, dict) and t_ and _ladepunkt_slug(l.get('title')) == t_), _la[0] if _la else None)   # LADEPUNKT_ROLLE_V1
        if not isinstance(lp, dict):
            A['status'] = 'RUECKFALL: evcc ohne Ladepunkt -- nur das laufende Viertel'
            return A
        gelesen.append(lp)
        modus = str(lp.get('mode') or '').lower()
        ph = _auto_zahl(lp.get('phasesActive')) or _auto_zahl(lp.get('phasesConfigured')) or 3.0
        i_min = _auto_zahl(lp.get('effectiveMinCurrent')) or _auto_zahl(lp.get('minCurrent'))
        i_max = _auto_zahl(lp.get('effectiveMaxCurrent')) or _auto_zahl(lp.get('maxCurrent'))
        A.update({'angesteckt': bool(lp.get('connected')), 'laedt': bool(lp.get('charging')), 'modus': modus,
                  'fahrzeug': str(lp.get('vehicleName') or ''), 'soc': _auto_zahl(lp.get('vehicleSoc')),
                  'ziel': _auto_zahl(lp.get('effectiveLimitSoc')), 'preisgrenze': _auto_zahl(lp.get('smartCostLimit')) if j.get('smartCostType') != 'co2' else None,   # EVCC_ALT_V1: bei co2 sind es Gramm, kein Preis
                  'immer': str(lp.get('alwaysCharge') or 'off').lower() not in ('off', 'false', '0', '') or modus == 'minpv',   # EVCC_ALT_V1: aelteres evcc kennt kein 'Immer laden', der Modus Min+PV heisst dasselbe
                  'prio_soc': _rahmen_mensch('prio', _auto_zahl(j.get('prioritySoc'))),
                  'res_kw': round((_rahmen_mensch('residual', _auto_zahl(j.get('residualPower'))) or 0.0) / 1000.0, 3), 'puffer_soc': _auto_zahl(j.get('bufferSoc')), 'puffer_start': _auto_zahl(j.get('bufferStartSoc')),   # EVCC_GRENZEN_V1
                  'p_min_kw': round(i_min * ph * AUTO_U_V / 1000.0, 2) if i_min else None,
                  'p_immer_kw': round(i_min * (1.0 if _auto_zahl(lp.get('phasesConfigured')) == 0.0 else ph) * AUTO_U_V / 1000.0, 2) if i_min else None,   # schaltet evcc die Phasen selbst um, laedt es ohne Sonne einphasig weiter
                  'p_max_kw': round(i_max * ph * AUTO_U_V / 1000.0, 2) if i_max else None, 'plan_von': None, 'plan_bis': None})
        vs = j.get('vehicles') or {}
        if isinstance(vs, list):
            vs = {str(v_.get('name')): v_ for v_ in vs if isinstance(v_, dict)}
        v = vs.get(A['fahrzeug']) if A['fahrzeug'] else None
        A['kap_kwh'] = _auto_zahl((v or {}).get('capacity')); A['min_soc'] = max(_auto_zahl((v or {}).get('minSoc')) or 0.0, _auto_zahl(lp.get('effectiveMinSoc')) or 0.0); A['titel'] = (v or {}).get('title')
        # AUTO_FZG_LIMIT_V1 (05.10.2026): das Limit, das beim (naechsten) Anstecken gilt -- angesteckt das des Fahrzeugs, sonst das des
        # EINEN konfigurierten Fahrzeugs; bei mehreren ohne Auto keins. limitSoc 0 = kein Fahrzeug-Limit -> None (die Kachel zeigt dann keins)
        _vf = v if isinstance(v, dict) else (list(vs.values())[0] if isinstance(vs, dict) and len(vs) == 1 and isinstance(list(vs.values())[0], dict) else None)
        _fl = _auto_zahl((_vf or {}).get('limitSoc'))
        A['fzg_limit'] = int(round(_fl)) if (_fl is not None and 0 < _fl <= 100) else None
        A['fzg_titel'] = str((_vf or {}).get('title') or '')[:40] or None
        A['lp_titel'] = str(lp.get('title') or '')[:40]   # LADUNG_GELERNT_V1 (V158)
        _wt = za_weitere(lps, vs, now_tz())   # ZWEITES_AUTO_V1 (V158)
        if _wt:
            A['weitere'] = _wt
        if not A['angesteckt']:
            A['status'] = 'OK: nicht angesteckt'
            return A
        if modus == 'off':
            A['status'] = 'OK: angesteckt, Modus Aus'
            return A
        if modus not in AUTO_MODI_PV and modus != 'now':
            A['status'] = 'RUECKFALL: Modus %s unbekannt -- nur das laufende Viertel' % modus[:20]
            return A
        if not (A['p_min_kw'] and A['p_max_kw'] and 1.0 <= A['p_min_kw'] <= A['p_max_kw'] <= AUTO_PMAX_KW):
            A['status'] = 'RUECKFALL: Ladeleistung unklar (min %s, max %s kW) -- nur das laufende Viertel' % (A['p_min_kw'], A['p_max_kw'])
            return A
        if not A['fahrzeug'] or not A['kap_kwh'] or A['kap_kwh'] <= 0:
            A['status'] = 'RUECKFALL: Fahrzeug unbekannt (%s) -- nur das laufende Viertel' % (A['fahrzeug'] or 'kein Name')
            return lg_evcc(A, lp)   # LADUNG_GELERNT_V1 (V158)
        soc, ziel = A['soc'], A['ziel']
        if soc is None or soc <= 0 or ziel is None or not 0 < ziel <= 100:
            A['status'] = 'RUECKFALL: SoC %s / Ziel %s unbekannt -- nur das laufende Viertel' % (soc, ziel)
            return lg_evcc(A, lp)   # LADUNG_GELERNT_V1 (V158)
        if soc >= ziel:
            A['status'] = 'OK: Ziel erreicht (SoC %.0f %% >= %.0f %%)' % (soc, ziel)
            return A
        ref = (ziel - soc) / 100.0 * A['kap_kwh']
        r = _auto_zahl(lp.get('chargeRemainingEnergy'))
        if r is None or r <= 0:
            A['status'] = 'RUECKFALL: evcc nennt keine Restenergie (SoC %.0f -> %.0f %%, %.1f kWh gerechnet) -- nur das laufende Viertel' % (soc, ziel, ref)
            return A
        rest = next((x for x in (r, r / 1000.0) if AUTO_PLAUS_LO <= x / ref <= AUTO_PLAUS_HI), None)
        if rest is None:
            A['status'] = 'RUECKFALL: Restenergie %s unplausibel gegen %.1f kWh ((Ziel - SoC) x %.0f kWh) -- nur das laufende Viertel' % (r, ref, A['kap_kwh'])
            return A
        A['rest_kwh'] = round(rest, 2)
        if lp.get('planActive') or lp.get('planProjectedStart'):
            try:
                A['plan_von'] = parse_iso(lp['planProjectedStart']); A['plan_bis'] = parse_iso(lp['planProjectedEnd'])
                if A['plan_bis'] <= A['plan_von']:
                    A['plan_von'] = A['plan_bis'] = None
            except Exception:
                A['plan_von'] = A['plan_bis'] = None
        A['status'] = 'OK: %.1f kWh bis %.0f %% (SoC %.0f %%, Modus %s)' % (rest, ziel, soc, modus)
        return A
    except Exception as e:
        A['status'] = ('RUECKFALL: evcc-Antwort unlesbar (%s) -- nur das laufende Viertel' % e)[:160]
        return A


def lese_auto_ladung(ha, E):
    """V29: evcc direkt lesen -> E['auto_ladung']. Wirft nie; ohne evcc wie V28 (Status RUECKFALL, nur das laufende Viertel).
    LAST_V1 (V114): nach der Regel ueber die Liste (last_felder) -- ab 2 Autos wird evcc nicht gefragt (RUECKFALL mit den ids); sonst haengt
    die Antwort am Eintrag des Autos (ladung) und E['auto_ladung'] ist sie (ohne Eintrag, z. B. ohne lese_z5 davor: nur E)."""
    L = last_eintraege(E)
    if len(L) >= 2:   # AUTO_LADUNG fest seit V143
        E['auto_ladung'] = {'status': ('RUECKFALL: %s -- nur das laufende Viertel' % last_mehr_text(L))[:160], 'angesteckt': False, 'rest_kwh': 0.0}
        return E['auto_ladung']
    roh_ = [] if _LADEPUNKTE else None
    A = auto_gemessen_ladung(ha, E) if any(e_.get('modus') == AUTO_MODUS_GEMESSEN for e_ in L) else auto_ladung_evcc(ha, roh_)   # AUTO_GEMESSEN_V1 (V156)
    if L:
        L[0]['ladung'] = A
    E['auto_ladung'] = A
    if roh_:   # LADEPUNKTE_V1: ab zwei Auto-Ladepunkten rechnet der Plan jeden fuer sich (sonst E wie V143)
        ladepunkte_setzen(E, roh_[0])
        E['auto_mit'] = ga_an() and (not _sw_an('evcc_rahmen') or _gt_nur_zeigen()); E['_evcc_j'] = evcc_auszug(roh_[0]) if ga_an() else None   # MIT_APP_V1: nur fuer den Rechner am Haus (mitschnitt_auto)
        E['spaet_autos'] = ga_lesen(roh_[0], now_tz()); E['evcc_autos'] = E['spaet_autos'] if ga_an() else []; E['_ga_aus'] = ga_lesen(roh_[0], now_tz(), True); E['ga_wetter'] = ga_wetter(ha, now_tz()) if E['evcc_autos'] else {}; ga_signal(E, now_tz()); ga_kw(E)   # GEMEINSAM_AUTO_V1 (vt_15): Mindeststand und alle Ladeziele, nur wo die App den Rahmen stellt
    return A


def auto_ladung_evcc(ha, roh=None):
    """V29 (LAST_V1, V114: aus lese_auto_ladung, Zeile fuer Zeile): evcc direkt lesen -> dict wie auto_ladung_lesen. Wirft nie. AUTO_LADUNG fest seit V143."""
    try:
        if not hat('auto'):   # V106 ANLAGE_BAUSTEINE_V1: kein Auto -> evcc nicht fragen
            return {'status': 'AUS: kein Auto an diesem Standort (Baustein auto)', 'angesteckt': False, 'rest_kwh': 0.0}
    except Exception as e:
        return {'status': ('RUECKFALL: Baustein auto unlesbar (%s) -- nur das laufende Viertel' % e)[:160], 'angesteckt': False, 'rest_kwh': 0.0}
    try:
        import re as _re
        url = _re.sub(r':[0-9]+/?$', ':%d' % AUTO_EVCC_PORT, ha.url) + '/api/state'
        x = ha.r.get(url, timeout=AUTO_EVCC_TIMEOUT_S)
        if x.status_code != 200:
            raise RuntimeError('HTTP %s' % x.status_code)
        j_ = x.json()
        if roh is not None:   # LADEPUNKTE_V1: lese_auto_ladung braucht die Antwort fuer die Ladepunkte (eine Frage an evcc, nicht zwei)
            roh.append(j_)
        return auto_ladung_lesen(j_)
    except Exception as e:
        return {'status': ('RUECKFALL: evcc nicht lesbar (%s) -- nur das laufende Viertel' % (e if isinstance(e, RuntimeError) else 'keine Verbindung' if 'Connect' in type(e).__name__ else 'keine Antwort' if 'Timeout' in type(e).__name__ else 'unlesbare Antwort'))[:160], 'angesteckt': False, 'rest_kwh': 0.0}


def auto_ladung_text(E, out, jetzt):
    """V29: -> (dict fuer auto.ladung, Anzeigetext) -- oder (None, '') ohne gueltige Ladung."""
    A = E.get('auto_ladung') or {}; inf = out.get('auto_info') or {}; R = out['R']; q = out['q']
    if not str(A.get('status', '')).startswith('OK') or not A.get('angesteckt'):
        return None, ''
    rest = float(inf.get('rest_kwh') or 0.0)
    if rest <= 1e-6:
        return {'status': A['status']}, A['status'][4:]
    b_ = _auto_bis(inf); pv_, ak_, nz_ = sum(R['auto_pv'][:b_]), sum(R['auto_akku'][:b_]), sum(R['auto_netz'][:b_])
    idx = [i for i in range(b_) if R['auto'][i] > 1e-9]
    offen = max(0.0, rest - sum(R['auto'][:b_]))
    fertig = (q[idx[-1]] + dt.timedelta(minutes=15)) if idx and offen <= 0.05 else None
    d = {'kwh': round(rest, 1), 'ziel': A.get('ziel'), 'soc': A.get('soc'), 'pv': round(pv_, 1), 'akku': round(ak_, 1), 'netz': round(nz_, 1),
         'fertig': iso(fertig) if fertig else None, 'offen': round(offen, 1)}
    if A.get('geschaetzt') or A.get('ohne_soc') or A.get('ziel') is None or A.get('soc') is None:   # LADUNG_GELERNT_V1 (V158); AUTO_GEMESSEN_V1 (V156): die Restmenge ohne Ladestand
        t = 'noch ~%s kWh%s \u00b7 im Plan ~%s aus PV, ~%s Akku, ~%s Netz' % (_k(rest, 0), ' (gesch\u00e4tzt)' if A.get('geschaetzt') else '', _k(pv_, 0), _k(ak_, 0), _k(nz_, 0))
    else:
        t = 'Ladung ~%s kWh bis %s %% (jetzt %s %%) \u00b7 im Plan ~%s aus PV, ~%s Akku, ~%s Netz' % (
            _k(rest, 0), _k(max(A['ziel'], (A.get('ladeplan') or {}).get('soc') or 0.0), 0), _k(A['soc'], 0), _k(pv_, 0), _k(ak_, 0), _k(nz_, 0))
    if nz_ > 0.05:
        jn = [i for i in range(b_) if R['auto_netz'][i] > 1e-6]
        t += ' (%s\u2013%s)' % (ger_zeit(q[jn[0]], jetzt), echt_plus(q[jn[-1]], 15).strftime('%H:%M'))
    if A.get('ladeplan'):   # LADEPLAN_VIERTEL_V1
        t += ' \u00b7 Ladeplan in evcc: ~%s kWh bis %s' % (_k(A['ladeplan']['kwh'], 0), ger_zeit(A['ladeplan']['bis'].astimezone(TZ), jetzt))
    t += (' \u00b7 fertig ~%s' % ger_zeit(fertig, jetzt)) if fertig else ((' \u00b7 bis zur n\u00e4chsten Fahrt offen ~%s kWh' if b_ < N else ' \u00b7 in 48 h offen ~%s kWh') % _k(offen, 0))
    return d, t


def z5_auto(E, out, jetzt, au):
    """-> (dict, Anzeigetext). PV-Fenster = erster Block >= 1 kW Export in 24 h; billigste volle Netzstunde in 24 h."""
    R = out['R']; q = out['q']; pr = out['preis']; n24 = min(N, 96)
    pvf = None; i = 0
    while i < N:   # V16: ganzer Horizont
        if R['export'][i] >= Z5_PV_MIN_KWH:
            j = i
            while j < N and R['export'][j] >= Z5_PV_MIN_KWH:
                j += 1
            pvf = {'von': iso(q[i]), 'bis': iso(echt_plus(q[j - 1], 15)), 'kwh': round(sum(R['export'][i:j]), 1)}
            break
        i += 1
    best = None
    for i in range(0, n24 - 3):
        if q[i].minute != 0:
            continue
        m = sum(pr[i:i + 4]) / 4.0
        if best is None or m < best[1]:
            best = (i, m)
    bst = {'von': iso(q[best[0]]), 'ct': round(best[1], 1)} if best and max(pr[:n24]) - min(pr[:n24]) > 0.05 else None   # bei festem Preis gibt es keine billigste Stunde
    frei = E.get('auto_frei_kwh')
    modus = Z5_MODUS.get(str(au['modus']).lower(), str(au['modus']))
    d = dict(au, pv_fenster=pvf, billig_stunde=bst, akku_frei_kwh=(round(frei, 2) if frei is not None else None))
    lt_d, lt_t = auto_ladung_text(E, out, jetzt)   # V29 AUTO_LADUNG_V1
    if lt_d is not None:
        d['ladung'] = lt_d
    if au['laedt'] and lt_t:
        s_ = out.get('auto0') or [0.0, 0.0, 0.0]
        d.update({'aus_pv_kw': round(s_[0] / DT_H, 2), 'aus_akku_kw': round(s_[1] / DT_H, 2), 'aus_netz_kw': round(s_[2] / DT_H, 2)})
        return d, 'l\u00e4dt %s kW (Modus %s) \u00b7 %s' % (_k(au['kw']), modus, lt_t)
    if (au['angesteckt'] or (E.get('auto_ladung') or {}).get('angesteckt')) and lt_t:   # evcc direkt ist frischer als die HA-Integration
        return d, 'angesteckt (Modus %s) \u00b7 %s' % (modus, lt_t)
    if au['laedt']:
        s_ = out.get('auto0') or [0.0, 0.0, 0.0]
        d.update({'aus_pv_kw': round(s_[0] / DT_H, 2), 'aus_akku_kw': round(s_[1] / DT_H, 2), 'aus_netz_kw': round(s_[2] / DT_H, 2)})
        txt = 'l\u00e4dt %s kW (Modus %s) \u00b7 jetzt aus PV-\u00dcberschuss %s, Akku %s, Netz %s kW' % (
            _k(au['kw']), modus, _k(d['aus_pv_kw']), _k(d['aus_akku_kw']), _k(d['aus_netz_kw']))
        txt += '' if auto_am_akku(E) else (' \u00b7 der Akku darf f\u00fcrs Auto noch %s kWh geben' % _k(frei)) if frei is not None else ' \u00b7 Akku-Anteil unbekannt (Freigabe fuers Auto)'
        return d, txt
    teile = []
    if pvf:
        teile.append('%s\u2013%s (~%s kWh PV, die sonst eingespeist w\u00fcrde)' % (ger_zeit(parse_iso(pvf['von']), jetzt), parse_iso(pvf['bis']).strftime('%H:%M'), _k(pvf['kwh'], 0)))
    else:
        teile.append('in 48 h keine Einspeisung \u00fcber 1 kW')
    if bst:
        teile.append('billigste Netzstunde %s (%s ct)' % (ger_zeit(parse_iso(bst['von']), jetzt), _k(bst['ct'])))
    txt = ('angesteckt, l\u00e4dt nicht (Modus %s)' % modus) if au['angesteckt'] else ('Stecker unbekannt' if E.get('auto_stecker_fehlt') else 'nicht angesteckt')
    _st = str((E.get('auto_ladung') or {}).get('status', ''))
    if au['angesteckt'] and _st.startswith('RUECKFALL'):   # V29: warum die Ladung nicht im Plan steht
        txt += ' \u00b7 Ladung nicht im Plan: ' + _st[11:].split(' -- ')[0][:70]
    return d, txt + ' \u00b7 g\u00fcnstig laden: ' + ' \u00b7 '.join(teile)


def lese_d2_pmax(ha):
    """V59 D2_DAEMPF_V1: max der Liefer-Leistung (Rolle d2.last_w, Attribut), sonst Z5_D2_MAX_W. Wirft nie."""
    try:
        w_ = float((ha.state(ent('d2.last_w')).get('attributes') or {}).get('max'))
        return w_ if 100.0 <= w_ <= 2000.0 else Z5_D2_MAX_W
    except Exception:
        return Z5_D2_MAX_W

def d2_leistung(kwh_viertel, p_max, stufe=None):
    """V59 D2_DAEMPF_V1: kWh je Viertel -> W in 100-W-Stufen, abgerundet, hoechstens p_max (0 = lohnt nicht). Rein.
    SPEICHER_FUEHRUNG_V1 (V113): stufe = die Stufe dieses Speichers in W (None: Z5_D2_STUFE_W, das Ding am Platz; 0: stufenlos)."""
    stufe = Z5_D2_STUFE_W if stufe is None else stufe
    w_ = max(0.0, kwh_viertel) / DT_H * 1000.0
    if stufe <= 0:
        return max(0.0, min(p_max, w_))
    return max(0.0, min(p_max, math.floor(w_ / stufe + 1e-9) * stufe))

def d2_standby_kwh(soc_pct, h, K=None):
    """D2_STANDBY_V1: kWh, die die Delta 2 in h Stunden ohne Lieferung verliert, ab Ladestand soc_pct (ueber 80 % die hohe Rate,
    bis sie 80 % erreicht; nie mehr als drin ist). Rein.
    SPEICHER_FUEHRUNG_V1 (V113): K = die Kennwerte dieses Speichers (lieferplan_kennwerte; None: die des Dings am Platz); ohne
    Ruheverlust (0 W) verliert er nichts."""
    K = lieferplan_kennwerte({}) if K is None else K
    if h <= 0 or soc_pct <= 0:
        return 0.0
    e_hoch = max(0.0, soc_pct - K['ruhe_hoch_pct']) / 100.0 * K['kap_kwh']
    h_hoch = min(h, e_hoch / (K['ruhe_hoch_w'] / 1000.0)) if K['ruhe_hoch_w'] > 0 else 0.0
    v_ = h_hoch * K['ruhe_hoch_w'] / 1000.0 + (h - h_hoch) * K['ruhe_w'] / 1000.0
    return min(v_, soc_pct / 100.0 * K['kap_kwh'])

# V98 D2_NAECHSTES_V1 (05.11.2026, Review 05.10. K-12, Chronik R09_BYD_FREIGABEN Par. 4): der 15-min-Lauf des EcoFlow-Managers um :01
# las den Plan von :51 und stellte bis zur Kette um :06 den Auftrag des abgelaufenen Viertels ein (~5 min je Wechsel liefern/speichern,
# grob <= 2 EUR/Winter, Vorzeichen eindeutig). Jetzt traegt delta2 auch das naechste Viertel: 'naechstes' = {t, auftrag, leistung_w}
# (leistung_w nur bei liefern) -- dieselbe Regel wie fuer das laufende Viertel (liefern genau in den Vierteln von zug, offline speichern).
# Der Manager v3.11 nimmt es, wenn t sein laufendes Viertel ist; sonst wie bisher 'auftrag'. Nur ein Viertel, weil der Plan hoechstens
# 30 min gilt und die Kette alle 15 min rechnet; sensor.verteiler steht an der Recorder-Grenze (gemessen 05.11.: 200 Plaene 14,7-15,6 kB).
# Fest seit V102 (SCHALTER_ABBAU_V2 (V102), abgenommen 08.11. 15:46: EcoFlow liefern ab Viertel 15:45). Widerlegt, wenn der Manager um :01 auf ein Viertel schaltet, das der Plan um :06 anders sieht, oefter
# als selten (live.csv/log.csv: Wechsel um :01 und Gegenwechsel um :06).

def d2_naechstes(q, zug, lw_d, online):
    """V98 D2_NAECHSTES_V1: -> {'t', 'auftrag'[, 'leistung_w']} fuer das Viertel nach dem laufenden (Index 1) oder None. Rein."""
    if len(q) < 2:
        return None
    if online and 1 in zug:
        return {'t': iso(q[1]), 'auftrag': 'supply', 'leistung_w': lw_d.get(1)}
    return {'t': iso(q[1]), 'auftrag': 'storage'}


def z5_delta2(out, jetzt, d2, belegt=None, liefert=None, spitze=True, hausspeicher=True):
    """-> (dict, Anzeigetext). Die freie Ladung (Ladestand - Untergrenze) geht in die Viertel mit Netzbezug und hoechstem Preis,
    bis der Haushalt wieder PV-Ueberschuss hat (dann laedt auch der Balkon). Liefern, wenn das laufende Viertel dabei ist.
    SPEICHER_FUEHRUNG_V1 (V113): d2 = ein Eintrag von E['speicher'] mit fuehrung lieferplan; seine Kennwerte aus lieferplan_kennwerte().
    belegt {Viertel: kWh} = was die Speicher vor ihm in der Liste schon liefern (er rechnet gegen den Rest des Netzes); liefert = ein
    Woerterbuch, in das seine eigenen Mengen je Viertel kommen; spitze False = die Spitzen-Reserve liefert ein anderer oder es gibt
    keinen Hausspeicher; hausspeicher False = ohne Hausspeicher (nur der Text). Ohne die vier Argumente wie V112."""
    R = out['R']; q = out['q']; pr = out['preis']
    K = lieferplan_kennwerte(d2)
    if _SPEICHER_SCHUTZ or _RUHEVERLUST:   # SPEICHER_SCHUTZ_V1 / RUHEVERLUST_V1 (V141): Schutzgrenze, gelernter Ruheverlust (nur ein Eintrag mit platz)
        K = ss_kennwerte(d2, K)
    ss_ = _SPEICHER_SCHUTZ and 'schutz_pct' in K
    mn = max(d2['min'], K['schutz_pct']) if ss_ else d2['min']   # SPEICHER_SCHUTZ_V1: die Untergrenze der Lieferung ist nie unter S
    nh = (lambda i: netz_haus(R, i)) if not belegt else (lambda i: max(0.0, netz_haus(R, i) - belegt.get(i, 0.0)))   # das Netz des Haushalts, das noch kein Speicher davor bedient
    chunk = max(0.0, d2['p_w']) / 1000.0 * DT_H
    ende = next((i for i in range(N) if R['pv'][i] > R['haushalt'][i] and netz_haus(R, i) <= 1e-6), N)   # auch ein Auto am Netz zaehlt
    ende_pv = ende   # VOLL_HORIZONT_V1: fuer den Text (PV-Ueberschuss jetzt)
    if VOLL_HORIZONT:   # VOLL_HORIZONT_V1: wie der Hausakku -- ihr Vorrat zaehlt bis der Hausakku voll ist (danach speist das Haus ein und der
        # Balkon laedt sie umsonst), nicht bis zum ersten PV-Ueberschuss (10.10.: sie gab 13:30-14:15 zu 17,2 ct ab, abends 37 ct)
        fl_ = out.get('floor_haus_kwh', out['floor_kwh'])
        ende = _z4b_voll_ende([max(0.0, s_ - fl_) for s_ in R['soc']], max(0.0, out['deckel_kwh'] - fl_), [R['export'][i] + R['ohm'][i] for i in range(N)])
    # V19 D2_REGISTER_V1: bis zur Geraete-Untergrenze nur, wenn danach die Sonne kommt -- der Plan exportiert nach dem Defizit
    # noch >= eine Delta-2-Fuellung (der BYD ist dann voll, der Balkon laedt die Delta 2 wieder); sonst haelt sie 30 %.
    sonne = ende < N and sum(R['export'][ende:]) >= K['kap_kwh']
    sonne_q = 'Hauseinspeisung' if sonne else '-'
    # D2_BALKON_V1 (11.10.2026, OFFEN Par. 3): die Delta 2 laedt aus IHREM Balkon, auch wenn das Haus nichts einspeist (10.10.: morgens
    # 0,95 kWh geladen, abends bei 37 ct trotzdem 30 % gehalten). Reicht die halbe Ost-Prognose bis morgen Abend, um die 30 % wieder
    # zu fuellen, gilt das als Sonne danach.
    _bk = d2.get('balkon_kwh')
    _bedarf = max(0.0, K['halten_pct'] - mn) / 100.0 * K['kap_kwh']
    if not sonne and _bk is not None and _bk * Z5_D2_BALKON_FAKTOR >= _bedarf:
        sonne, sonne_q = True, 'Balkon %.1f kWh' % _bk
    unter = mn if sonne else max(mn, K['halten_pct'])
    _persp = d2_perspektive(d2, jetzt, K) if (D2_PERSPEKTIVE and d2.get('platz', 'zusatzakku') == 'zusatzakku') else None   # D2_PERSPEKTIVE_V1
    if _persp is not None:   # D2_PERSPEKTIVE_V1: unter R nur mit der eigenen PV bis zum naechsten Abend; die Hauseinspeisung zaehlt nicht
        sonne = _persp['ok']; sonne_q = ('Balkon %.1f kWh' % _persp['balkon_kwh']) if sonne else '-'
        unter = mn if sonne else max(mn, _persp['reserve_pct'])
    frei = max(0.0, (d2['soc'] - unter) / 100.0 * K['kap_kwh'])
    _cap = None
    if ss_:   # SPEICHER_SCHUTZ_V1: hoechstens so viel, dass die Bahn bis zur naechsten eigenen PV-Ladung nicht unter S faellt (ohne Nachladen gerechnet)
        _pv = ss_pv_pct(d2, out, jetzt, K)
        _cap, _T, _tief0 = ss_cap_kwh(d2['soc'], K, _pv)
        _nb = ss_nachgeladen_bis(K.get('did') or d2.get('id') or 'zusatzakku', jetzt) if _NACHLADEN_SPERRE else None   # NACHLADEN_SPERRE_V1
        if _nb is not None:
            _cap = 0.0
    kand = sorted((i for i in range(ende) if nh(i) > 1e-6 and pr[i] > 0.0), key=lambda i: (-pr[i], i))   # bekommt man fuer Netzstrom Geld, liefert er nicht
    p_max = float(d2.get('p_max') or d2.get('p_w') or 0.0)
    daempf = d2.get('leistung_scharf', True)   # V59: ohne LEISTUNG_OK wie V58 (D2_DAEMPF fest seit V143)

    def fuellen(rest, kand_, min_e=0.0):   # V59-Schleife unveraendert (V67: als Funktion, damit D2_STANDBY sie je letztem Viertel rechnen kann)
        zug = []; lw_d = {}; e_d = {}   # V59: Leistung (W) und Menge (kWh) je geplantem Viertel
        for i in kand_:
            if rest <= 1e-6:
                break
            if daempf:   # V59 D2_DAEMPF_V1: nie mehr als das Netz bzw. der Haushalt des Viertels
                lw = d2_leistung(min(nh(i), R['haushalt'][i]), p_max, K['stufe_w'])
                if lw <= 0:
                    continue
                e_ = min(rest, lw / 1000.0 * DT_H)
            else:
                if chunk <= 0:
                    break
                e_ = min(rest, chunk, nh(i)); lw = d2['p_w']   # V59 (D2_DAEMPF fest seit V143: der Rueckweg-Fall mit der Grenze faellt)
            if e_ < min_e - 1e-12:   # V67: ein Rest unter einer Leistungsstufe je Viertel ist kein Liefer-Viertel (der Manager liefert das ganze Viertel)
                continue
            rest -= e_; zug.append(i); lw_d[i] = lw; e_d[i] = e_
        return rest, zug, lw_d, e_d
    sb_ = None
    if D2_STANDBY and kand:   # V67 D2_STANDBY_V1: je moeglichem letzten Liefer-Viertel H der Wert nach dem Ruheverlust bis H
        for H in sorted(set(kand)):
            e_h = max(0.0, frei - d2_standby_kwh(d2['soc'], (H + 0.5) * DT_H, K))
            if _cap is not None:   # SPEICHER_SCHUTZ_V1
                e_h = min(e_h, _cap)
            f_ = fuellen(e_h, [i for i in kand if i <= H], K['stufe_w'] / 1000.0 * DT_H if daempf else 0.0)
            w_ = sum(pr[i] * f_[3][i] for i in f_[1])
            if sb_ is None or w_ > sb_[0] + 1e-9:
                sb_ = (w_, H, e_h, f_)
        rest, zug, lw_d, e_d = sb_[3]
    else:
        rest, zug, lw_d, e_d = fuellen(frei if _cap is None else min(frei, _cap), kand)   # SPEICHER_SCHUTZ_V1
    gem_ = gem_lieferung(out, d2.get('id'), frei) if daempf or chunk > 0 else None   # GEMEINSAM_V1 (vt_12): die Viertel stehen schon fest, zusammen mit dem Hausakku gerechnet; Reserve, Schutz und Nachladen bleiben hier
    if gem_ is not None:
        zug = sorted(gem_, key=lambda i: (-pr[i], i)); e_d = dict(gem_); lw_d = {i: round(e_d[i] / DT_H * 1000.0, 1) if daempf else d2['p_w'] for i in zug}
        rest = max(0.0, frei - sum(e_d.values())); sb_ = (0.0, max(zug), 0.0, None) if zug else None; spitze = False; spaet_ = min((i for i in out['_gem_liefer'].get(str(d2.get('id'))) or {} if i > 0), default=None)
    online = str(d2['status']).lower() in ('online', 'on')
    sp = ({'status': 'wartet: der Manager stellt die Leistung nicht (LEISTUNG_OK fehlt)'}
          if not daempf else {'status': 'ok', 'ziel_kwh': Z5_D2_SPITZE_KWH})   # D2_SPITZE fest seit V143
    if not spitze:   # SPEICHER_FUEHRUNG_V1 (V113): die Spitzen-Reserve gilt dem Hausakku und wird einmal geliefert
        sp = {'status': 'aus: kein Hausspeicher' if not hausspeicher else 'aus: gemeinsam mit dem Hausakku gerechnet' if gem_ is not None else 'aus: ein Speicher davor in der Liste liefert die Spitze'}
    if daempf and online and spitze:   # V59 D2_SPITZE_V1 (fest seit V143): dem Hausakku vor der Sonne Z5_D2_SPITZE_KWH fuer Spitzen lassen
        fl_s = out.get('floor_haus_kwh', out['floor_kwh'])
        if ende_pv > 0:
            i_min = min(range(ende_pv), key=lambda i: (R['soc'][i] - fl_s, -i))
            m_min = R['soc'][i_min] - fl_s
            need = min(rest, Z5_D2_SPITZE_KWH - m_min)
            sp.update({'marge_kwh': round(m_min, 2), 'um': iso(q[i_min]), 'fehlt_kwh': round(max(0.0, Z5_D2_SPITZE_KWH - m_min), 2)})
            j = i_min; sv = []
            while need > 0.01 and j >= 0:
                if j not in lw_d and netz_haus(R, j) <= 1e-6:
                    lw = d2_leistung(Z5_D2_DAEMPF * R['haushalt'][j], p_max, K['stufe_w'])
                    if lw > 0:
                        e_ = min(need, lw / 1000.0 * DT_H); need -= e_; rest -= e_
                        zug.append(j); lw_d[j] = lw; e_d[j] = e_; sv.append(j)
                j -= 1
            sp.update({'viertel': len(sv), 'kwh': round(sum(e_d[j_] for j_ in sv), 3), 'ab': iso(q[min(sv)]) if sv else None})
            if D2_SPITZE_GRUND and _persp is not None:   # D2_SPITZE_GRUND_V1 (V133): haelt R etwas zurueck (nur ohne Perspektive und ueber der Geraete-Untergrenze ist unter > min), sagt es die Spitze
                offen_ = Z5_D2_SPITZE_KWH - m_min - sum(e_d[j_] for j_ in sv)
                geh_ = min(offen_, max(0.0, (d2['soc'] - mn) / 100.0 * K['kap_kwh'] - frei))
                if geh_ > 0.01:
                    sp['status'] = 'gehalten: Reserve R %g %% (keine Perspektive), Spitze offen %.2f kWh' % (_persp['reserve_pct'], offen_)
                    sp['gehalten_kwh'] = round(geh_, 3)
        else:
            sp.update({'marge_kwh': None, 'um': None, 'viertel': 0, 'kwh': 0.0, 'ab': None, 'grund': 'PV-\u00dcberschuss jetzt'})
    if not online:
        auftrag, txt = 'storage', 'Ger\u00e4t offline \u2013 speichert'
    elif 0 in zug and 0 not in kand:   # V59 D2_SPITZE_V1
        auftrag = 'supply'
        txt = 'liefert ~%d W ins Haus, damit der Hausakku bis zur Sonne %s kWh f\u00fcr Spitzen beh\u00e4lt \u00b7 %s kWh frei' % (lw_d[0], _k(Z5_D2_SPITZE_KWH, 1), _k(frei, 2))
    elif 0 in zug:
        auftrag = 'supply'
        txt = 'liefert ins Haus: jetzt ist eines der Viertel mit Netzbezug und h\u00f6chstem Preis (%s ct) \u00b7 %s kWh frei' % (_k(pr[0]), _k(frei, 2))
        if daempf:
            txt += ' \u00b7 ~%d W' % lw_d[0]
    elif not kand and sp.get('viertel'):   # V59 D2_SPITZE_V1: spaeter, kurz vor dem Tiefstand des Hausakkus
        auftrag = 'storage'
        txt = 'speichert, liefert ab %s ~%d W, damit der Hausakku bis zur Sonne %s kWh f\u00fcr Spitzen beh\u00e4lt \u00b7 %s kWh frei' % (
            ger_zeit(q[min(i_ for i_ in zug)], jetzt), lw_d[min(i_ for i_ in zug)], _k(Z5_D2_SPITZE_KWH, 1), _k(frei, 2))
    elif not kand:
        auftrag = 'storage'
        if VOLL_HORIZONT and hausspeicher:   # VOLL_HORIZONT_V1: das Segment endet, wenn der Hausakku voll ist (V113: ohne Hausspeicher am ersten Ueberschuss -- der Text darunter)
            wo = ', PV-\u00dcberschuss' if ende_pv == 0 else ((' bis der Hausakku voll ist (%s)' % ger_zeit(q[ende], jetzt)) if ende < N else ' in 48 h')
        else:
            wo = ', PV-\u00dcberschuss' if ende == 0 else ((' bis zum PV-\u00dcberschuss %s' % ger_zeit(q[ende], jetzt)) if ende < N else '')
        txt = 'speichert: kein Netzbezug geplant%s \u00b7 %s kWh frei (Ladestand %s %%, Untergrenze %s %%)' % (wo, _k(frei, 2), _k(d2['soc'], 0), _k(unter, 0))
    elif frei <= 1e-6:
        auftrag, txt = 'storage', 'speichert: leer bis zur Untergrenze (%s %%%s)' % (_k(unter, 0), '' if sonne else ', ohne Sonne danach')
    elif gem_ is not None and not zug:   # GEMEINSAM_V1: Freies ist da, der gemeinsame Plan nimmt es erst nach der eigenen Sonne oder gar nicht
        auftrag = 'storage'
        txt = ('speichert, der Plan braucht das jetzt nicht' if spaet_ is None else 'speichert f\u00fcr %s (%s ct)' % (ger_zeit(q[spaet_], jetzt), _k(pr[spaet_]))) + ' \u00b7 %s kWh frei' % _k(frei, 2)
    elif sb_ is not None and not zug:   # V67 D2_STANDBY_V1 (Zweitpruefer 17.10.): nach dem Ruheverlust bleibt keine volle Leistungsstufe
        auftrag, txt = 'storage', 'speichert: %s kWh frei, bis zum Netz-Viertel bleibt keine volle Leistungsstufe' % _k(frei, 2)
    else:
        auftrag = 'storage'
        txt = 'speichert f\u00fcr %s (%s ct) \u00b7 %s kWh frei' % (ger_zeit(q[min(zug)], jetzt), _k(pr[min(zug)]), _k(frei, 2))
        if sb_ is not None:   # V67 D2_STANDBY_V1: Ruheverlust bis zum letzten Liefer-Viertel
            _sbz = d2_standby_kwh(d2['soc'], (max(zug) + 0.5) * DT_H, K)
            if _sbz >= 0.005:
                txt += ', bis %s ~%s kWh Eigenverbrauch' % (ger_zeit(q[max(zug)], jetzt), _k(_sbz, 2))
    ohne_stellweg = d2.get('platz', 'zusatzakku') != 'zusatzakku'   # SPEICHER_FUEHRUNG_V1 (V113): nur das Ding am Platz hat einen Stellweg (Betriebsart, Ladegrenze) -- gefragt am Platz wie lieferplan_kennwerte, nie am Wert von modus (Nachpruefung e1211a)
    if ohne_stellweg:   # nichts zu vergleichen (Block U2)
        ist = None; gleich = True
    else:
        ist_t = str(d2['modus']).lower()
        ist = 'supply' if 'supply' in ist_t else ('storage' if 'storage' in ist_t else '?')
        gleich = auftrag == ist
        if not gleich:
            txt += ' \u00b7 Ger\u00e4t steht auf %s' % {'supply': 'liefern', 'storage': 'speichern'}.get(ist, ist_t[:30])
    if ohne_stellweg:   # SPEICHER_FUEHRUNG_V1 (V113): die Ladegrenze ist ein Stellweg des Dings am Platz (seine 70 / 100 %) -- ohne Stellweg keine
        lg, lg_kwh = None, 0.0
    else:
        try:   # V21 D2_LADEGRENZE_V1 -- ein Fehler hier nimmt dem Auftrag nichts
            _ef = None if max(R['pv'], default=0.0) > 1e-9 else ss_pv_pct(d2, out, jetzt, K)   # EIGENE_SONNE_V1: ohne Dach zaehlt das Fenster der eigenen Module
            lg, lg_kwh, lg_txt = d2_ladegrenze(R, q, jetzt, _ef and [x_ > 0.3 * max(_ef) for x_ in _ef])
        except Exception as e_:
            lg, lg_kwh, lg_txt = None, 0.0, 'Ladegrenze nicht gerechnet (%s)' % str(e_)[:40]
        txt += ' \u00b7 ' + lg_txt
    if auftrag == 'supply':   # V19: bis wohin sie gibt
        txt += ' bis %s %%%s' % (_k(unter, 0), ' (danach kommt Sonne)' if sonne else ' (ohne Sonne danach)')
    if liefert is not None:   # SPEICHER_FUEHRUNG_V1 (V113): fuer den naechsten Speicher der Liste
        liefert.update(e_d)
    _sc = None
    if ss_:   # SPEICHER_SCHUTZ_V1 / NACHLADEN_V1: die Schutz-Lage (kurz; Leser: delta2_status, der Ladeschalter in vt_09, der Waechter ueber den Status)
        _lw = ss_ladeweg(K.get('did') or d2.get('id') or 'zusatzakku')
        _haus = ({'pv_kwh': [max(0.0, float(R['export'][i])) for i in range(len(_pv))],   # NACHLADEN_HAUS_V1: PV-Ueberschuss des Hauses; Netz-Viertel ohne WP und ohne eigene Lieferung
                  'netz_ok': [nh(i) >= _NL_NETZ_MIN_KWH and float((R.get('wp_el') or [0.0] * len(_pv))[i]) <= _NL_WP_MAX_KWH and i not in e_d for i in range(len(_pv))],
                  'ohne_wp': [float((R.get('wp_el') or [0.0] * len(_pv))[i]) <= _NL_WP_MAX_KWH and i not in e_d for i in range(len(_pv))]}   # NACHLADEN_AKKU_TRAEGT_V1
                 if _NACHLADEN_HAUS else None)
        _fu, _ob = ss_merker(K.get('did') or d2.get('id') or 'zusatzakku', jetzt)
        _Kn = dict(K, geraet_min_pct=d2.get('min'), fuellt=_fu, oben_pct=_ob)
        _nl = ss_nachladen(d2['soc'], _Kn, _pv, e_d, pr, q, jetzt, _lw, _haus)
        if lg is not None and lg < Z5_D2_VOLL_PCT and _nl.get('fuellt') and ss_grenzen(_Kn, d2['soc'] - _nl['tief_pct'])[2] > lg - 1.0:   # ZUSATZ_FUELLEN_V1: die eigene 70 darf eine Fuellung nicht abschneiden (uebers Jahr bis 1,20 Euro teurer); danach gilt sie wieder
            lg_neu = 'l\u00e4dt gerade h\u00f6her als %d %%, weil so weit nachgeladen wird' % lg; txt = txt.replace(lg_txt, lg_neu); lg, lg_txt = Z5_D2_VOLL_PCT, lg_neu
        _sc = {'pct': K['schutz_pct'], 'quelle': K['schutz_quelle'], 'ruhe_w': round(K['ruhe_w'], 1), 'ruhe_quelle': K.get('ruhe_quelle'), 'cap_kwh': round(_cap, 3),
               'tief_pct': _nl['tief_pct'], 'tief_um': _nl['tief_um'], 'ladeschalter': _lw.get('geraet'),
               **(dict(zip(('sofort_pct', 'ab_pct', 'bis_pct'), (round(x_, 1) for x_ in ss_grenzen(_Kn, d2['soc'] - _nl['tief_pct'])))) if _SS_FUELLEN and _lw.get('geraet') else {}),   # NACHLADEN_GRENZEN_V1
               'nachladen': {'bedarf_kwh': _nl['bedarf_kwh'], 'kwh': _nl['kwh'], 'netz_kwh': _nl['netz_kwh'], 'zeilen': _nl['zeilen'][:8],
                             **({'pv_kwh': _nl['pv_kwh']} if 'pv_kwh' in _nl else {})}}   # NACHLADEN_HAUS_V1
        out.setdefault('nachlade_zeilen', {})[str(K.get('did') or d2.get('id') or 'zusatzakku')] = _nl['zeilen']   # GEPLANT_GERAETE_V1 (V166)
        for x_ in ('fuellt', 'ohne_pv'):   # ZUSATZ_FUELLEN_V1 (Leser: rv_merken)
            if _nl.get(x_) and (x_ == 'fuellt' or not ohne_stellweg): _sc['nachladen'][x_] = _nl[x_]   # ohne Stellweg gibt es keine Prognose eigener Module: die Sperre laeuft dort ab wie bisher
        if _nl.get('status'):
            _sc['nachladen']['status'] = _nl['status']
        if _nl.get('pv_um') and (_lw.get('geraet') or _nl['zeilen']):   # NACHLADEN_SPERRE_V1: nur wo rv_merken es liest (Ladeschalter da oder Zeilen) -- ohne Ladeschalter bleibt die Ausgabe wie V141
            _sc['pv_um'] = _nl['pv_um']
        if _nb is not None:
            _sc['nachgeladen_bis'] = iso(_nb)
        if _lw.get('text'):
            _sc['ladeweg_text'] = _lw['text']
        if _NACHLADEN and ss_wirkt_nicht(d2, K, jetzt):
            _sc['wirkt_nicht'] = True
        _sc['text'] = ss_text(_sc)
    return {'auftrag': auftrag, 'ist': ist, 'gleich': gleich, 'frei_kwh': round(frei, 3), 'ladestand': d2['soc'],
            'untergrenze': unter, 'untergrenze_geraet': d2['min'], 'sonne_danach': sonne, 'sonne_quelle': sonne_q, 'empfehlung': d2['empfehlung'],
            'viertel': [iso(q[i]) for i in zug[:8]], 'ladegrenze': lg, 'ladegrenze_bedarf_kwh': round(lg_kwh, 2),
            'leistung_w': lw_d.get(0), 'leistung_naechste_w': lw_d[min(zug)] if zug else None,   # V59 D2_DAEMPF_V1 (Leser: ecoflow_ost_manager v3.8)
            'plan_kwh': (round(sum(e_d.values()) + d2_standby_kwh(d2['soc'], (max(zug) + 0.5) * DT_H, K), 3) if sb_ is not None and zug else round(sum(e_d.values()), 3)),   # V67: was der Plan in der Delta 2 braucht (Lieferung + Ruheverlust bis zum letzten Liefer-Viertel; Leser: Live-Budget des Managers)
            'spitze': sp, **({'perspektive': _persp} if _persp is not None else {}),   # D2_PERSPEKTIVE_V1
            'naechstes': d2_naechstes(q, zug, lw_d, online),   # V98 D2_NAECHSTES_V1 (Leser: ecoflow_ost_manager v3.11)
            **({'standby_kwh': round(d2_standby_kwh(d2['soc'], (max(zug) + 0.5) * DT_H, K) if zug else 0.0, 3), 'standby_bis': iso(q[max(zug)]) if zug else None,
                'liefer_kwh': round(sum(e_d.values()), 3)} if sb_ is not None else {}),   # V67 D2_STANDBY_V1
            **({'schutz': _sc} if _sc is not None else {})}, txt   # SPEICHER_SCHUTZ_V1 (V141)


def d2_ladegrenze(R, q, jetzt, fenster=None):
    """V21 D2_LADEGRENZE_V1: -> (70|100, Netz-kWh, Text). 100, wenn der Plan NACH dem naechsten PV-Fenster und binnen
    Z5_D2_VORSCHAU_H Netzbezug >= Z5_D2_BEDARF_KWH hat -- dann kann der Balkon sie noch fuellen. Netz vor dem PV-Fenster
    zaehlt nicht (dafuer ist es zu spaet). Kein PV-Fenster im Horizont -> Ruhe. fenster = je Viertel, ob die eigenen Module laden (EIGENE_SONNE_V1, nur ohne Dach-PV)."""
    bis = min(N, int(round(Z5_D2_VORSCHAU_H / DT_H)))
    i_pv = next((i for i in range(bis) if (R['pv'][i] >= Z5_D2_PV_MIN_KWH if fenster is None else fenster[i])), None)
    if i_pv is None:
        return Z5_D2_RUHE_PCT, 0.0, 'l\u00e4dt bis %d %% (kein PV-Fenster in %d h)' % (Z5_D2_RUHE_PCT, Z5_D2_VORSCHAU_H)
    netz = sum(netz_haus(R, i) for i in range(i_pv, bis))
    if netz >= Z5_D2_BEDARF_KWH:
        i_n = next(i for i in range(i_pv, bis) if netz_haus(R, i) > 1e-6)
        return Z5_D2_VOLL_PCT, netz, 'l\u00e4dt mit Sonne bis %d %%, damit das Haus ab %s weniger aus dem Netz braucht (im Plan %s kWh)' % (Z5_D2_VOLL_PCT, ger_zeit(q[i_n], jetzt), _k(netz, 1))   # KLAR_WORT_V1 (V164): '(Netz 5,7 kWh ab 19:30)' las sich wie Netzladen
    return Z5_D2_RUHE_PCT, netz, 'l\u00e4dt bis %d %% (kein Bedarf)' % Z5_D2_RUHE_PCT


def z5_felder(E, out, jetzt, outdir, schreiben):
    """V15: -> (Attribute mit '_grund' {auto, delta2}, Kurztext). Wirft nie; schreibt z5_delta2.csv nur mit --apply.
    SPEICHER_FUEHRUNG_V1 (V113): der Zusatzakku kommt aus E['speicher'] (lieferplaene); delta2 = der Lieferplan des Dings am Platz
    zusatzakku, die Ergebnisse aller Speicher mit Lieferplan stehen in E['lieferplaene'] (nicht nach HA)."""
    z = E.get('z5_in') or {'auto_status': 'AUSFALL: nicht gelesen', 'delta2_status': 'AUSFALL: nicht gelesen', 'auto': None}
    a = {'auto_status': z['auto_status'], 'auto': None, 'delta2_status': z['delta2_status'], 'delta2': None,
         'auto_ladung': str((E.get('auto_ladung') or {}).get('status', 'nicht gelesen'))[:120],   # V29
         'auto_fzg_limit': (E.get('auto_ladung') or {}).get('fzg_limit'), 'auto_fzg': (E.get('auto_ladung') or {}).get('fzg_titel')}   # AUTO_FZG_LIMIT_V1
    g = {}
    try:
        if z.get('auto') is None:
            g['auto'] = 'kein Auto' if str(z.get('auto_status', '')).startswith('AUS:') else ('evcc' if hat('auto') else 'Wallbox') + ' nicht lesbar \u2013 das Auto fehlt im Plan'
        else:
            a['auto'], g['auto'] = z5_auto(E, out, jetzt, z['auto'])
            _zt = za_text(E, out, jetzt)   # ZWEITES_AUTO_V1 (V158): nur mit mehr Autos als Ladepunkten in evcc
            if _zt:
                g['auto'] += ' \u00b7 ' + _zt
            if z['auto'].get('modus') == AUTO_MODUS_GEMESSEN: g['auto'] = g['auto'].replace(' (Modus %s)' % AUTO_MODUS_GEMESSEN, ' (nur gemessen)')   # AUTO_GEMESSEN_V1 (V156)
        if E.get('ladepunkte'):   # LADEPUNKTE_V1 (V144): ab zwei Auto-Ladepunkten je Ladepunkt ein Eintrag und der Grund aus allen (sonst kein Schluessel: wie V143)
            a['ladepunkte'] = ladepunkte_felder(E, out, jetzt)
            g['auto'] = ' \u00b7 '.join(x_.get('text') or x_.get('status') or '' for x_ in a['ladepunkte'])[:300]
    except Exception as e:
        a['auto_status'] = ('FEHLER: %s' % e)[:200]; g['auto'] = 'Rechenfehler \u2013 siehe auto_status'
    try:
        lp_ = lieferplaene(E, out, jetzt)
        E['lieferplaene'] = [{'id': e_.get('id'), 'platz': e_.get('platz'), 'plan': p_, 'text': t_, 'fehler': f_} for e_, p_, t_, f_ in lp_]
        fr_ = ['Zusatzakku %s: %s' % (e_.get('id'), str(f_)[8:]) for e_, p_, t_, f_ in lp_ if e_.get('platz') != 'zusatzakku' and str(f_).startswith('FEHLER')]
        if fr_:   # ein Rechenfehler im Lieferplan eines Speichers ohne Platz: sein Kanal (das Attribut gibt es nur dann)
            a['lieferplan_fehler'] = ('FEHLER: ' + ' . '.join(fr_))[:200]
        sf_ = ['Zusatzakku %s:%s' % (e_.get('id'), ss_schwanz(p_['schutz'])[3:]) for e_, p_, t_, f_ in lp_ if e_.get('platz') != 'zusatzakku' and isinstance(p_, dict) and isinstance(p_.get('schutz'), dict)]
        if sf_:   # SPEICHER_SCHUTZ_V1 (V141): der Kanal der Speicher ohne Platz (das Attribut gibt es nur mit einem solchen Speicher)
            a['lieferplan_schutz'] = ' . '.join(sf_)[:200]
        am_ = [x_ for x_ in lp_ if x_[0].get('platz') == 'zusatzakku']
        if not am_ or (am_[0][1] is None and not str(am_[0][3]).startswith('FEHLER')):   # kein Ding am Platz oder es ist tot (AUSFALL steht in delta2_status)
            g['delta2'] = 'kein Zusatzakku' if str(z.get('delta2_status', '')).startswith('AUS:') else 'Zusatzakku nicht lesbar \u2013 kein Auftrag'
        elif am_[0][1] is None:   # Rechenfehler in seinem Lieferplan
            a['delta2_status'] = am_[0][3]; g['delta2'] = 'Rechenfehler \u2013 siehe delta2_status'
        else:
            a['delta2'], g['delta2'] = am_[0][1], am_[0][2]
            _pp = a['delta2'].get('perspektive') if isinstance(a['delta2'], dict) else None   # D2_PERSPEKTIVE_V1: der Fehlerkanal der Reserve
            a['delta2_status'] = d2_status_text(_pp, a['delta2_status'], a['delta2'].get('schutz') if isinstance(a['delta2'], dict) else None)   # D2_GRUND_STATUS_V1 (V133): Vorgabe und/oder Perspektive, eine Form; SPEICHER_SCHUTZ_V1 (V141): dahinter der Schutz
            if schreiben:
                pf = os.path.join(outdir, 'z5_delta2.csv'); neu = not os.path.exists(pf)
                with open(pf, 'a', newline='') as fh:
                    w = csv.writer(fh)
                    if neu: w.writerow(Z5_KOPF)
                    d_ = a['delta2']
                    w.writerow([iso(jetzt), d_['ladestand'], d_['untergrenze'], d_['frei_kwh'], d_['auftrag'], d_['ist'], d_['empfehlung'],
                                int(d_['gleich']), g['delta2'][:120]])
    except Exception as e:
        a['delta2_status'] = ('FEHLER: %s' % e)[:200]; g['delta2'] = 'Rechenfehler \u2013 siehe delta2_status'
    if schreiben and (_RUHEVERLUST or _NACHLADEN) and E.get('lieferplaene'):   # RUHEVERLUST_V1 (V141): nur ein scharfer Lauf merkt sich die ruhige Strecke und das Feld lade
        E['ruheverlust_status'] = rv_merken(E, jetzt, out)
    if schreiben and _LADUNG_GELERNT:   # LADUNG_GELERNT_V1 (V158)
        E['ladungen_status'] = lg_merken(E, jetzt)
    if schreiben and E.get('evcc_autos'):   # GEMEINSAM_AUTO_V1 (vt_15)
        E['fahrten_status'] = ga_merken(E, jetzt); E['fahrtag_status'] = ga_auftrag(E, jetzt)
    a['_grund'] = g
    kurz = 'Auto %s . Delta 2 %s' % ('laedt' if (z.get('auto') or {}).get('laedt') else '-',
                                     (a['delta2'] or {}).get('auftrag', '-') + ('' if (a['delta2'] or {}).get('gleich', True) else ' (Geraet anders)'))
    return a, kurz



# ---------------- V144 LADEPUNKTE_V1 (19.12.2026, Paket 20c "evcc voll", Thread B; BAU_2026-12-65) ----------------
# In manchen Haeusern laden zwei Autos fast taeglich -- jede Ladung gehoert in den Plan und ins Diagramm. Bisher kannte der Kern EIN
# Auto (LAST_V1: ab 2 Autos 'Plan ohne Auto'). Jetzt: hat evcc ab ZWEI Auto-Ladepunkte, liest lese_auto_ladung (dieselbe eine Frage an evcc) je
# Ladepunkt die Ladung wie V29 (auto_ladung_lesen mit lp_), dazu die Live-Werte (laedt, kW, Modus, angesteckt) und die Viertel, in denen evcc
# nach seinem Plan laden will (Feld plan: start/end) -> E['ladepunkte']. Der Kern rechnet je Ladepunkt auto_profil (unveraendert) in evccs
# Reihenfolge (effectivePriority absteigend, dann Nummer): was der erste an PV-Ueberschuss nimmt, fehlt dem zweiten (ladepunkte_profil) ->
# fest/weich als Summe wie bisher; die Wasserfall-Schritte 1b/2b bleiben, wie sie sind. Danach teilt ladepunkte_reihen R['auto'] je Viertel nach
# dem Anteil der Profile auf R['auto_lp<n>'] (Plan-Datei, Zeitstrahl) und z5_felder nennt je Ladepunkt Ladung und Text (Attribut ladepunkte).
# Ein Ladepunkt, den evcc als Waermeerzeuger fuehrt (chargerFeatureHeating, gemessen am evcc-Demo 0.321.1: 'Heat pump'), ist nie ein Auto.
# Mit EINEM Auto-Ladepunkt (Referenzstandort) bleibt E ohne 'ladepunkte' und alles rechnet Byte fuer Byte wie V143 (Gate ein/claude/v144_gleich.py).
# Widerlegt, wenn zwei Autos sich an einem Ladepunkt abwechseln und evcc dabei das falsche Fahrzeug nennt (dann je Fahrzeug statt je Ladepunkt).
# Rueckweg: sed -i 's/^_LADEPUNKTE = True/_LADEPUNKTE = False/' ~/verteiler_teile/v144/vt_03_ausgabe_z3_z4_z5.py (dann wie V143: ab 2 Ladepunkten
# zaehlt nur der erste Auto-Ladepunkt).
_LADEPUNKTE = True
_LP_FASSUNG = 'LADEPUNKTE_V1'
_LP_TOT = ('unavailable', 'unknown', 'None', '')


def lp_auto(lp):
    """LADEPUNKTE_V1: ist dieser evcc-Ladepunkt ein Auto-Ladepunkt (kein Waermeerzeuger)? GERAET_KEIN_AUTO_V1 (V167): auch ein Dauergeraet ohne
    Fahrzeuge (chargerFeatureIntegratedDevice, z. B. ein Heizstab an einer Steckdose) ist kein Auto -- es stand sonst als zweites Auto im Plan"""
    return isinstance(lp, dict) and not lp.get('chargerFeatureHeating') and not lp.get('chargerFeatureIntegratedDevice')


def _lp_plan_viertel(lp):
    """LADEPUNKTE_V1: evccs Plan-Viertel des Ladepunkts (Feld plan: [{start, end, value}]) -> [[von_iso, bis_iso], ...]; [] ohne Plan. Wirft nie."""
    try:
        return [[iso(parse_iso(x['start'])), iso(parse_iso(x['end']))] for x in (lp.get('plan') or []) if isinstance(x, dict)][:200]
    except Exception:
        return []


def ladepunkte_lesen(j):
    """LADEPUNKTE_V1: evcc /api/state -> [Eintrag je Auto-Ladepunkt] in evccs Reihenfolge (Prioritaet absteigend, dann Nummer).
    Eintrag: nr (1.. wie /api/loadpoints/<nr>), titel, prio, live {laedt, kw, modus, angesteckt}, ladung (wie V29), plan (Viertel), fehler.
    Ein Ladepunkt mit unlesbaren Live-Werten bekommt fehler und rechnet ohne Ladung. Wirft nie."""
    j = j.get('result', j) if isinstance(j, dict) else {}
    lps = j.get('loadpoints') if isinstance(j, dict) else None
    out = []
    for k, lp in enumerate(lps if isinstance(lps, list) else []):
        if not lp_auto(lp):
            continue
        e = {'nr': k + 1, 'titel': str(lp.get('title') or 'Ladepunkt %d' % (k + 1))[:40], 'fehler': None}
        try:
            e['prio'] = int(_auto_zahl(lp.get('effectivePriority')) or _auto_zahl(lp.get('priority')) or 0)
            kw = _auto_zahl(lp.get('chargePower'))
            if kw is None or not -0.05 <= kw / 1000.0 <= AUTO_PMAX_KW:   # im Leerlauf misst mancher Zaehler ein paar Watt unter null (gemessen -3,2 W): das ist kein Ausfall
                raise RuntimeError('Ladeleistung %s W unklar' % lp.get('chargePower'))
            kw = max(0.0, kw / 1000.0)
            laedt = bool(lp.get('charging')) and kw > 0.05
            e['live'] = {'laedt': laedt, 'kw': round(kw, 2), 'modus': str(lp.get('mode') or ''), 'angesteckt': bool(lp.get('connected'))}
            e['ladung'] = auto_ladung_lesen(j, None, lp)
            e['plan'] = _lp_plan_viertel(lp)
        except Exception as ex:
            e.update({'prio': e.get('prio', 0), 'fehler': ('AUSFALL: Ladepunkt %s: %s' % (e['titel'], ex))[:160],
                      'live': {'laedt': False, 'kw': 0.0, 'modus': '', 'angesteckt': False}, 'ladung': {'status': 'RUECKFALL: Ladepunkt unlesbar', 'angesteckt': False, 'rest_kwh': 0.0}, 'plan': []})
        out.append(e)
    out.sort(key=lambda e_: (-e_['prio'], e_['nr']))
    return out


def ladepunkte_setzen(E, j):
    """LADEPUNKTE_V1: ab zwei Auto-Ladepunkten E['ladepunkte'] und die Felder des laufenden Viertels als Summe (z5_in.auto, auto_kwh0), sonst nichts.
    E['auto_ladung'] bleibt die Antwort fuer den ersten (Kachel 'Auto' wie bisher). Wirft nie: ein Fehler laesst E wie V143 und steht im Status."""
    try:
        L = ladepunkte_lesen(j)
        if len(L) < 2:
            return
        E['ladepunkte'] = L
        ok_ = [e for e in L if not e['fehler']]
        z = E.get('z5_in')
        live = {'laedt': any(e['live']['laedt'] for e in ok_), 'kw': round(sum(e['live']['kw'] for e in ok_), 2),
                'modus': (ok_[0]['live']['modus'] if ok_ and len(set(e['live']['modus'] for e in ok_)) == 1 else 'gemischt'),
                'angesteckt': any(e['live']['angesteckt'] for e in ok_)}
        if isinstance(z, dict):
            z['auto'] = live
            fe_ = [e['fehler'] for e in L if e['fehler']]
            z['auto_status'] = ('OK: %d Ladepunkte' % len(L)) if not fe_ else (' . '.join(fe_))[:200]
        E['auto_kwh0'] = sum(e['live']['kw'] * DT_H for e in ok_ if e['live']['laedt'])
    except Exception as ex:
        E.pop('ladepunkte', None)
        E['ladepunkte_fehler'] = ('FEHLER: Ladepunkte %s' % ex)[:160]


def ladepunkte_profil(E, q, pv_kwh, last_kwh, preis, soc0, eta, floor_haus, deckel_kwh, auto0, kap):
    """LADEPUNKTE_V1: -> (fest, weich, info) wie auto_profil. Ohne E['ladepunkte'] genau auto_profil(E['auto_ladung'], ...) (V143).
    Sonst je Ladepunkt auto_profil in evccs Reihenfolge; der PV-Ueberschuss, den ein Ladepunkt nimmt, fehlt den folgenden. info: Summen,
    pmin_q das kleinste, pmax_q die Summe der ladenden, prio_kwh das groesste, ladepunkte [{nr, titel, fest, weich, info}]."""
    LP = E.get('ladepunkte') if _LADEPUNKTE else None
    if not LP:
        return auto_profil(dict(E.get('auto_ladung') or {}, am_akku=auto_am_akku(E), vorschau=(E.get('_auto_vorschau') or {}).get('auto')), q, pv_kwh, last_kwh, preis, soc0, eta, floor_haus, deckel_kwh, auto0, kap)
    n_ = len(pv_kwh)
    fest = [0.0] * n_; weich = [0.0] * n_; pv_r = list(pv_kwh); teile = []
    for e in LP:
        a0 = e['live']['kw'] * DT_H if (e['live']['laedt'] and not e['fehler']) else 0.0
        f_, w_, i_ = auto_profil(dict(e['ladung'], am_akku=auto_am_akku(E), vorschau=(E.get('_auto_vorschau') or {}).get(str(e['nr']))), q, pv_r, last_kwh, preis, soc0, eta, floor_haus, deckel_kwh, a0, kap)
        for k in range(n_):
            fest[k] += f_[k]; weich[k] += w_[k]
            pv_r[k] = max(min(pv_r[k], last_kwh[k]), pv_r[k] - f_[k] - w_[k])   # was er an Ueberschuss nimmt, fehlt dem naechsten
        teile.append({'nr': e['nr'], 'titel': e['titel'], 'fest': f_, 'weich': w_, 'info': i_})
    la_ = [t_['info'] for t_ in teile if float(t_['info'].get('rest_kwh') or 0.0) + float(t_['info'].get('weg_kwh') or 0.0) > 1e-6]   # auch ein volles Auto, das nach der Fahrt wieder laedt
    info = {'rest_kwh': round(sum(float(i_.get('rest_kwh') or 0.0) for i_ in la_), 2), 'fest_kwh': round(sum(fest), 3), 'weich_kwh': round(sum(weich), 3),
            'offen_kwh': round(sum(float(i_.get('offen_kwh') or 0.0) for i_ in la_), 2),
            'erstes': min([i_['erstes'] for i_ in la_ if i_.get('erstes')] or [None]) if any(i_.get('erstes') for i_ in la_) else None,
            'fertig': (max(i_['fertig'] for i_ in la_) if la_ and all(i_.get('fertig') for i_ in la_) else None), 'ladepunkte': teile}
    if la_:
        info.update({'pmin_q': min(i_.get('pmin_q', 0.0) for i_ in la_), 'pmax_q': sum(i_.get('pmax_q', 0.0) for i_ in la_),
                     'prio_kwh': max(i_.get('prio_kwh', 0.0) for i_ in la_), 'res_q': max(i_.get('res_q', 0.0) for i_ in la_)})
    if any('weg_kwh' in i_ for i_ in la_):   # AUTO_VORSCHAU_V1
        info.update(weg_kwh=round(sum(i_.get('weg_kwh', 0.0) for i_ in la_), 2), ab=min((i_['ab'] for i_ in la_ if i_.get('ab') is not None), default=None))
    return fest, weich, info


def ladepunkte_reihen(E, out):
    """LADEPUNKTE_V1: R['auto'] je Viertel auf die Ladepunkte -> out['R']['auto_lp<nr>'] (kWh je Viertel, Summe = R['auto']). Anteil je Viertel
    nach dem Profil (fest + weich) des Ladepunkts; legt der Wasserfall die weiche Last in ein Viertel ohne Profil, nach der noch offenen weichen Menge.
    -> [nr, ...] oder [] ohne Ladepunkte. Wirft nie (ein Fehler: [] und kein Reihen-Schluessel)."""
    try:
        T = ((out.get('auto_info') or {}).get('ladepunkte')) if E.get('ladepunkte') else None
        if not T:
            return []
        R = out['R']; n_ = len(R['auto'])
        w_rest = {t_['nr']: sum(t_['weich']) for t_ in T}
        reihen = {t_['nr']: [0.0] * n_ for t_ in T}
        for i in range(n_):
            ges = R['auto'][i]
            if ges <= 1e-9:
                continue
            anteil = {t_['nr']: t_['fest'][i] + t_['weich'][i] for t_ in T}
            s_ = sum(anteil.values())
            if s_ <= 1e-9:
                anteil = dict(w_rest); s_ = sum(anteil.values())
            if s_ <= 1e-9:
                anteil = {T[0]['nr']: 1.0}; s_ = 1.0
            for nr, x in anteil.items():
                reihen[nr][i] = ges * x / s_
                w_rest[nr] = max(0.0, w_rest.get(nr, 0.0) - reihen[nr][i])
        for nr, r_ in reihen.items():
            R['auto_lp%d' % nr] = r_
        return sorted(reihen)
    except Exception:
        return []


def ladepunkte_felder(E, out, jetzt):
    """LADEPUNKTE_V1: -> Attribut ladepunkte [{nr, titel, reihe, modus, angesteckt, laedt, kw, fahrzeug, soc, ziel, rest_kwh, im_plan_kwh, plan_bis,
    evcc_plan, status, text}] oder None ohne Ladepunkte. Wirft nie (Fehler: [{'status': 'FEHLER: ...'}])."""
    L = E.get('ladepunkte')
    if not L:
        return None
    try:
        nrs = ladepunkte_reihen(E, out); R = out['R']; q = out['q']
        A = []
        for e in sorted(L, key=lambda e_: e_['nr']):
            la = e.get('ladung') or {}; rk = 'auto_lp%d' % e['nr']
            b_ = _auto_bis(next((t_['info'] for t_ in (out.get('auto_info') or {}).get('ladepunkte') or [] if t_['nr'] == e['nr']), None)); ip = sum((R.get(rk) or [])[:b_]) if e['nr'] in nrs else 0.0
            idx = [i for i in range(len((R.get(rk) or [])[:b_])) if R[rk][i] > 1e-9]
            bis = iso(echt_plus(q[idx[-1]], 15)) if idx else None
            st = e['fehler'] or str(la.get('status') or '')[:120]
            fz = la.get('titel') or la.get('fahrzeug') or None
            if e['live']['laedt']:
                t = 'l\u00e4dt %s kW' % _k(e['live']['kw'])
            elif e['live']['angesteckt']:
                t = 'angesteckt'
            else:
                t = 'nicht angesteckt'
            if ip > 0.05:
                if str(la.get('status', '')).startswith('OK'):
                    t += ' \u00b7 im Plan ~%s kWh%s bis %s' % (_k(ip, 0), ' (gesch\u00e4tzt)' if la.get('geschaetzt') else '', ger_zeit(parse_iso(bis), jetzt))
                else:   # KLEINES_53_V1: niemand kennt die Restmenge, der Plan rechnet nur ein Stueck weit; 'im Plan ~3 kWh bis 05:00' klang nach dem Ende der Ladung
                    t += ' \u00b7 Restmenge unbekannt, im Plan erst ~%s kWh' % _k(ip, 1 if ip < 1.0 else 0)
            elif e['live']['angesteckt'] and not str(la.get('status', '')).startswith('OK'):
                t += ' \u00b7 nicht im Plan: ' + str(la.get('status', ''))[11:].split(' -- ')[0][:60]
            A.append({'nr': e['nr'], 'titel': e['titel'], 'reihe': rk if e['nr'] in nrs else None, 'modus': Z5_MODUS.get(e['live']['modus'].lower(), e['live']['modus']),
                      'angesteckt': e['live']['angesteckt'], 'laedt': e['live']['laedt'], 'kw': e['live']['kw'], 'fahrzeug': (str(fz)[:40] if fz else None),
                      'soc': la.get('soc'), 'ziel': la.get('ziel'), 'rest_kwh': la.get('rest_kwh'), 'im_plan_kwh': round(ip, 1), 'plan_bis': bis,
                      'evcc_plan': (e.get('plan') or [None])[0] and {'von': e['plan'][0][0], 'bis': e['plan'][-1][1]}, 'status': st, 'text': '%s: %s' % (e['titel'], t)})
        return A
    except Exception as ex:
        return [{'status': ('FEHLER: %s' % ex)[:160]}]
