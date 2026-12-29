# -*- coding: ascii -*-
# ---------------- GEMEINSAM_GERAETE_V1 (24.12.2026, doku BAU_2026-12-104 Stufe 3): die angemeldeten Haushaltsgeraete als Bausteine der gemeinsamen Rechnung ----------------
# Heute sucht jedes Geraet fuer sich den billigsten Start gegen den fertigen Plan (ger_eine vt_05 fuers Popup, _gt_einmal vt_09 fuer die Stellwege). Hier gehen alle
# angemeldeten zusammen mit den Akkus in EINE Rechnung (basis/gemeinsam.py). Ablauf, zweimal gerechnet:
#   gem_geraete_planen(E, out)   aus halten_und_laden() (vt_04), vor gem_strom(): 1. der Plan OHNE die Erwartung dieser Laeufe, dazu jeder Lauf als Baustein mit allen erlaubten Starts
#                                -> die Starts; 2. die Laeufe stehen als Last an diesen Starts in E['erwartet_last'], optimiere() plant alles andere darum herum, danach legt
#                                gem_strom() die Akkus. So sehen Waermepumpe, Auto, Halten und alle Pruefer die Geraete als gewoehnliche Haushaltslast.
#   gem_geraete_zeigen(E, out, a)   aus main, nach geraete() (vt_05), vor absicht_bilden(): Popup (a['geraete']) und Stellwege (vt_09, E['_gem_zeilen']) nehmen diese Starts
# Ohne Anmeldung, ohne Loeser oder bei einem Fehler bleibt der Plan Zahl fuer Zahl der heutige; der Grund steht dann in E['_gem_geraete_status'].
# Rueckweg: sed -i 's/^GEMEINSAM_GERAETE = True/GEMEINSAM_GERAETE = False/' in diesem Teil.
# Regeln: genau ein Start je Anmeldung; die Frist haelt immer (zurueck kommt nur ein Viertel, das vorher erlaubt war); ein laufendes Geraet ist feste Last; ist die Frist
#   schon vorbei, heisst es wie heute 'jetzt'. Ruhe: ein angesagter Start wandert erst, wenn es GER_MIN_GEWINN_EUR bringt; ohne Ansage wartet ein Geraet des Popups nur
#   fuer diesen Gewinn (dort startet ein Mensch), eines am Stellweg immer am besten Platz (es startet von selbst).
#   Ziel 'wenig Netzstrom': dort zaehlt die Menge, nicht der Preis; die Geraete am Stellweg bleiben dann beim heutigen Weg (_gt_einmal). Stellt selbst nichts, schreibt nichts.
GEMEINSAM_GERAETE = True
GEM_GER_ZEIT_S = 6.0         # laenger sucht der Loeser die Starts nicht
GEM_GER_FEHLT_CT = 1000.0        # gar nicht starten: teurer als jeder Lauf (mindestens; siehe _gem_baustein)
GEM_FRUEH_CT = 0.1           # GEM_FRUEH_V1: je Stunde, die ein Start spaeter liegt. Kostet es gleich viel, dann lieber gleich: die Sonne von jetzt ist sicher, die von spaeter nimmt vielleicht das Auto, das heimkommt. Gesetzt; gemessen in kreis_alles.py
GEM_NETZ_TEIL = 0.05         # GEM_NETZPREIS_V1: Anteil vom Netzpreis der Laufzeit. Kostet es gleich viel (beides aus dem Akku), dann lieber in der billigen Stunde: ist der Akku leerer als gedacht, kommt der Strom aus dem Netz. 0 = aus; gemessen in kreis_alles.py (0,05, 0,1 und 0,2)
GEM_ANSAGE_MIN = 60.0        # die letzte Absicht nennt den angesagten Start, wenn sie hoechstens so alt ist (= FEST_VORPLAN_MIN)
GEM_KANAL_MIN = 10.0         # 'laeuft' aus dem Kanal des Treibers gilt so lange (er schreibt jede Minute)
GEM_ERWARTET_H = 12.0        # Erwartungen, die so nah beieinander liegen, sind ein Einsatz (= HAUS_EREIGNIS_H); auch so lange nach der Frist noch


def _gem_json(pfad, jetzt, minuten):
    """-> dict aus pfad, hoechstens minuten alt (nach der Zeit in der Datei: stand, sonst Zeit der Datei), sonst {}. Wirft nie."""
    try:
        with open(pfad, encoding='utf-8') as fh:
            d = json.load(fh)
        s = d.get('stand')
        t = parse_iso(s).timestamp() if isinstance(s, str) and s else os.path.getmtime(pfad)
        return d if -120.0 <= jetzt.timestamp() - t <= minuten * 60.0 else {}
    except Exception:
        return {}


def _gem_strecken(kwh, alt_min, neu_min):
    """das gemessene Profil (kWh je Viertel, zusammen alt_min lang) auf neu_min gestreckt: dieselbe Energie, dieselbe Form -> kWh je Viertel. Rein."""
    alt_min = min(float(alt_min), 15.0 * len(kwh)) if alt_min and alt_min > 15.0 * (len(kwh) - 1) else 15.0 * len(kwh)
    n = max(1, int(math.ceil(neu_min / 15.0 - 1e-9)))

    def bis(m):   # Energie der ersten m Minuten des alten Laufs
        s = 0.0
        for j, x in enumerate(kwh):
            l_ = min(15.0, alt_min - 15.0 * j)
            if l_ <= 0 or m <= 15.0 * j: break
            s += x * min(1.0, (m - 15.0 * j) / l_)
        return s
    f = alt_min / float(neu_min)
    c = [bis(min(15.0 * j, neu_min) * f) for j in range(n)] + [sum(kwh)]
    return [c[j + 1] - c[j] for j in range(n)]


def _gem_schritte(dt_h, n):
    """-> je Viertel des Plans der Schritt der gemeinsamen Rechnung, in dem es beginnt (None hinter ihrem Ende). Rein."""
    r = []; k = 0; ende = dt_h[0] if dt_h else 0.0
    for j in range(n):
        t = j * DT_H
        while k < len(dt_h) and t >= ende - 1e-9:
            k += 1; ende += dt_h[k] if k < len(dt_h) else 0.0
        r.append(k if k < len(dt_h) else None)
    return r


def _gem_laeuft(name, jetzt):
    """-> seit wann der angemeldete Lauf laeuft (Kanal des Treibers), 'fertig', wenn er vorbei ist, sonst None."""
    e = _gem_json(os.path.join(HOME, 'treiber', str(name), 'kanal.json'), jetzt, GEM_KANAL_MIN).get('einmal')
    if not isinstance(e, dict) or e.get('phase') not in ('laeuft', 'fertig'): return None
    if e['phase'] == 'fertig': return 'fertig'
    try:
        return parse_iso(e['start'])
    except Exception:
        return jetzt


def _gem_ansage(name, jetzt, seit, frist_ab=None):
    """-> der Start (epoch), den die letzte Absicht fuer diesen Stellweg nannte, wenn sie juenger ist als die Anmeldung; sonst None."""
    d = _gem_json(os.path.join(OUTDIR, 'absicht.json'), jetzt, GEM_ANSAGE_MIN)
    try:
        if seit and parse_iso(d['stand']) < parse_iso(seit): return None
        z = d['stellwege'][name]['zeilen'][0]['zusatz']
        if frist_ab and 'frist_ab' in z and z['frist_ab'] != frist_ab: return None   # FRIST_WAHL_V1: angesagt zur alten Frist
        return parse_iso(z['start']).timestamp()
    except Exception:
        return None


def _gem_liste(E, out, ha=None, intent=None, profile=None, anm=None):
    """-> [{name, stellweg, popup, kwh, dauer_min, erlaubt [Viertel], ansage (Viertel | None), frueh, lief_min, frist, g, anm}] der angemeldeten Geraete. Wirft wie vt_05/vt_09."""
    q = out['q']; n = len(q); jetzt = out.get('jetzt') or q[0]; L = []
    if intent is None: intent = (intent_holen(ha)[0] if ha is not None else None) or {}
    pr = profile
    if pr is None:
        pr = profil_lesen(PROFIL_PFAD) if os.path.exists(PROFIL_PFAD) else {}; pr, _t = profile_mischen(pr)   # ein neues Haus hat noch keine gemessenen Profile
    hg = (E.get('haushalt') or {}).get('geraete') or {}
    idx = lambda t: int((t - q[0].timestamp()) // 900)
    geb = set(E.get('buchung') or {}); im_popup = {}; weg = _gt_weg(E, jetzt); fehler_ = E['_gem_fehler'] = {}
    a_ = {'geraete': {g: {'programm': v.get('programm') or '-', 'energie_kwh': v['energie_kwh'], 'dauer_min': v['dauer_min'], 'angemeldet': bool(intent.get(g))} for g, v in pr.items() if not v.get('fehler')}}
    dinge = []
    for gid, _platz, g, fehler in _gt_geraete():
        zi = g.get('ziel') if isinstance(g.get('ziel'), dict) else {}
        if fehler is not None or g.get('fassung') not in _GT_FASSUNGEN or zi.get('art') != 'einmal' or zi.get('modus') not in _GT_EINMAL_MODI: continue
        sw = g.get('stellweg') or (_GT_DING_VOR + str(gid))
        if _gt_popup(a_, g) is not None: im_popup[zi.get('profil') or g.get('name')] = (sw, g)
        else: dinge.append((sw, g))

    def urlaub(J, g, sw):   # wie _gt_urlaub, dort heisst das Wort 'aus'
        aus = _gt_aus_fenster(E, g, weg, sw)
        return J if aus is None else [j for j in J if not aus[1] <= max(q[j], jetzt) < aus[2]]

    def aus_popup(name):   # Fenster und Profil wie ger_eine
        v = pr.get(name)
        if not intent.get(name) or v is None or v.get('fehler') or name in geb: return None
        if (hg.get(name) or {}).get('fest_quelle') in ('laeuft', 'gelaufen'): return None   # steht schon als Last im Plan bzw. ist vorbei
        s, e = ger_fenster_idx(intent[name], q, jetzt); sw, g = im_popup.get(name, (None, None))
        o = {'name': name, 'stellweg': sw, 'popup': True, 'g': g, 'anm': None, 'kwh': list(v['kwh']), 'dauer_min': v['dauer_min'], 'frist': None, 'lief_min': None, 'fenster': (s, e)}
        seit = _gem_laeuft(sw, jetzt) if sw else None
        if seit == 'fertig': return None
        J = list(range(s, e - len(v['kwh']) + 1))
        if g: J = _gt_fenster_wahl(g, J, q, len(v['kwh']))   # FENSTER_WAHL_V1
        if seit is not None: o['lief_min'] = max(0.0, (jetzt - seit).total_seconds() / 60.0); J = [0]
        elif not J:
            if sw is None: return None   # Fenster zu kurz: heute ohne Start; mit Stellweg startet er wie heute jetzt
            J = [0]; o['sofort'] = True
        if sw and seit is None:
            J = urlaub(J, g, sw)
            if not J: return None
        t = fest_vorplan(name, None, jetzt)
        o['erlaubt'], o['ansage'], o['frueh'] = J, None if t is None else idx(t), J[0]
        return o

    def am_stellweg(sw, g):   # (Miele meldet sich selbst an, Knopf der App): Dauer, Energie und Frist wie _gt_einmal
        A = anm.get(sw)
        if A is None: return None
        z = g['ziel']; fb = _gt_fertig_bis(z, A, jetzt); gl = _gt_gelernt(a_, g); v = pr.get(z.get('profil') or g.get('name')) if gl else None
        dauer = gl[1] if gl else _gt_wert(z.get('dauer_min', _GT_DAUER_MIN), 'ziel.dauer_min'); kwh = gl[0] if gl else _gt_wert(z.get('kwh'), 'ziel.kwh')
        dp = A.get('dauer_min') if _GT_LAUF_DAUER and _gt_dauer_gilt(g, A) else None
        if isinstance(dp, (int, float)) and not isinstance(dp, bool) and 0 < dp <= 1440: dauer = float(dp)
        if not dauer > 0 or kwh < 0: raise ValueError('%s: dauer_min %r / kwh %r ungueltig' % (sw, dauer, kwh))
        P_ = _gem_strecken(v['kwh'], v['dauer_min'], dauer) if v and v.get('kwh') else _gem_strecken([kwh], 15.0, dauer)
        k_ = _gt_lauf_kwh(A)   # GERAET_MELDET_V1: die Form des typischen Laufs, der Verbrauch dieses Laufs
        if k_: P_ = [x * k_ / sum(P_) for x in P_] if sum(P_) > 0 else _gem_strecken([k_], 15.0, dauer)
        frist = echt_plus(fb, -dauer); lq = len(P_)
        o = {'name': sw, 'stellweg': sw, 'popup': False, 'g': g, 'anm': A, 'kwh': P_, 'dauer_min': dauer, 'frist': fb, 'lief_min': None, 'fenster': None}
        seit = _gem_laeuft(sw, jetzt)
        if seit == 'fertig': return None
        J = [j for j in range(n - lq + 1) if j == 0 or q[j] <= frist] if frist >= q[0] else []
        if seit is None:
            if not urlaub(J or [0], g, sw): return None
            J = urlaub(J, g, sw)
        J = _gt_fenster_wahl(g, J, q, lq)   # Ruhezeiten: der ganze Lauf, sonst der Start, sonst zaehlt die Frist
        if seit is not None: o['lief_min'] = max(0.0, (jetzt - seit).total_seconds() / 60.0); J = [0]
        elif not J: J = [0]; o['sofort'] = True   # die Frist ist vorbei: ab jetzt
        t = _gem_ansage(sw, jetzt, A.get('seit'), A.get('frist_ab'))
        o['erlaubt'], o['ansage'], o['frueh'] = J, None if t is None else idx(t), None
        return o
    alle = [(name, aus_popup, (name,)) for name in sorted(intent)]
    if dinge and _gt_optimierung() != 'netz':
        anm = _gt_anmeldungen() if anm is None else anm
        alle += [(sw, am_stellweg, (sw, g)) for sw, g in dinge]
    for name, f, x in alle:
        try: o = f(*x)
        except Exception as e_: fehler_[name] = ('%s: %s' % (type(e_).__name__, e_))[:160]; continue   # ein Geraet mit falscher Angabe nimmt den anderen nichts; es bleibt beim heutigen Weg
        if o is not None: L.append(o)
    return L


def _gem_baustein(o, dt_h, je_q, preis):
    """ein Eintrag aus _gem_liste -> der Baustein fuer basis/gemeinsam.py (geraete). Rein bis auf o['schritte']."""
    K = len(dt_h); kwh = [float(x) for x in o['kwh']]
    if not all(map(math.isfinite, kwh)): raise ValueError('kwh ungueltig')
    if o['lief_min'] is not None:   # laeuft: der Rest ab jetzt, fest
        kwh = kwh[min(len(kwh), int(o['lief_min'] // 15)):]
        if not kwh: return None
        o['kwh'] = kwh   # ab hier zaehlt nur noch der Rest
    je = {}
    for j in o['erlaubt']:
        k = je_q[j] if j < len(je_q) else None
        if k is not None: je.setdefault(k, []).append(j)
    if not je: return None
    o['schritte'] = je
    an = o['ansage']
    ref = o['frueh'] if an is None else (an if an in o['erlaubt'] else 0 if an < 0 and 0 in o['erlaubt'] else o['frueh'])   # angesagt und nicht mehr erlaubt: neu waehlen; angesagt war schon: jetzt
    o['ref'] = ref; kr = je_q[ref] if ref is not None else None
    halt = [0.0 if kr is None or k == kr else 100.0 * GER_MIN_GEWINN_EUR for k in range(K)]
    if not o['popup']: halt = [h + GEM_FRUEH_CT * sum(dt_h[:k]) for k, h in enumerate(halt)]   # GEM_FRUEH_V1; im Popup zieht schon der frueheste Start
    if GEM_NETZ_TEIL and not o['popup']: halt = [h + (GEM_NETZ_TEIL * sum(x * float(preis[j + i]) for i, x in enumerate(kwh) if j + i < len(preis)) if j is not None else 0.0) for h, j in zip(halt, [min(je[k]) if k in je else None for k in range(K)])]   # GEM_NETZPREIS_V1, nur fuer die Wahl
    fehlt = max(GEM_GER_FEHLT_CT, 10.0 * sum(kwh) * max([abs(float(x)) for x in preis] + [0.0]))
    return {'name': o['name'], 'profil_kwh_h': [x / DT_H for x in kwh], 'dauer_h': DT_H * len(kwh), 'erlaubt': [k in je for k in range(K)], 'start_ct': halt, 'fehlt_ct': fehlt}


def gem_geraete(E, out, dt_h, ha=None, intent=None, profile=None, anm=None):
    """GEMEINSAM_GERAETE_V1 -> [Baustein fuer haus['geraete']]; merkt sich in E['_gem_geraete'], was zum Zurueckuebersetzen noetig ist. Ein Fehler wirft: der Aufrufer bleibt beim heutigen Weg."""
    E.pop('_gem_geraete', None); E.pop('_gem_zeilen', None)
    dt_h = [float(x) for x in dt_h]; je_q = _gem_schritte(dt_h, len(out['q']))
    L = []; B = []
    for o in _gem_liste(E, out, ha, intent, profile, anm):
        try: b = _gem_baustein(o, dt_h, je_q, out['preis'])
        except Exception as e_: E['_gem_fehler'][o['name']] = ('%s: %s' % (type(e_).__name__, e_))[:160]; continue
        if b is not None: L.append(o); B.append(b)
    E['_gem_geraete'] = {'liste': L, 'dt_h': dt_h, 'je_q': je_q}
    return B


def _gem_erwartung(E, out):
    """-> {Schluessel in erw_je: {Viertelanfang epoch: kWh}}: was der Plan als Erwartung (vt_06) schon fuer dieselben Laeufe traegt. Nach gem_geraete()."""
    G = E.get('_gem_geraete') or {}; q0 = out['q'][0].timestamp(); r = {}; je = E.get('erw_je') or {}; hg = (E.get('haushalt') or {}).get('geraete') or {}
    for o in G.get('liste') or []:
        name = _gem_schluessel(o, E); alle = je.get(name) or {}
        if o['popup']:   # im Popup ist die ganze Reihe dieser Lauf
            if (hg.get(name) or {}).get('fest'): r[name] = dict(alle)
            continue
        bis = max(o['frist'].timestamp(), q0) + GEM_ERWARTET_H * 3600.0; kommt = [t for t, x in alle.items() if x > 0 and q0 <= t < bis]
        if kommt: r[name] = {t: x for t, x in alle.items() if q0 <= t < min(bis, min(kommt) + GEM_ERWARTET_H * 3600.0)}   # nur der naechste Einsatz, nicht auch der von morgen
    return r


def _gem_schluessel(o, E):
    n = (E.get('_app_name') or {}).get(o['stellweg'])   # APP_ERWARTUNG_V1: dasselbe Geraet am selben Zaehler, auch unter anderem Namen
    if n is not None and not o['popup']: return n
    z = (o['g'] or {}).get('ziel') or {}
    return o['name'] if o['popup'] else (z.get('profil') or (o['g'] or {}).get('name') or o['name'])


def gem_geraete_last(E, out, dt_h):
    """-> [kWh je Schritt] der Erwartung aus _gem_erwartung()."""
    G = E.get('_gem_geraete') or {}; q0 = out['q'][0].timestamp(); r = [0.0] * len(dt_h)
    for d in _gem_erwartung(E, out).values():
        for t, x in d.items():
            j = int((t - q0) // 900)
            if 0 <= j < len(G['je_q']) and G['je_q'][j] is not None: r[G['je_q'][j]] += x
    return r


def _gem_platz(E, B):
    """-> {Schritt: kWh}, was die Bausteine dort hoechstens zusammen ziehen (jeder an seinem unguenstigsten Start). Rein."""
    G = E['_gem_geraete']; je_q = G['je_q']; r = {}
    for o in G['liste']:
        m = {}
        for js in o['schritte'].values():
            d = {}
            for i, x in enumerate(o['kwh']):   # der Kern beginnt am Anfang des Schritts
                k = je_q[js[0] + i] if js[0] + i < len(je_q) else None
                if k is not None: d[k] = d.get(k, 0.0) + x
            for k, x in d.items(): m[k] = max(m.get(k, 0.0), x)
        for k, x in m.items(): r[k] = r.get(k, 0.0) + x
    return r


def _gem_anmelden(E):
    """die Anmeldungen dieses Laufs einmal lesen und merken (auch der Mitschnitt rechnet dann damit) -> (Popup, Stellwege)"""
    if E.get('_anm_stellweg') is None:
        a = _gt_anmeldungen()
        if a: E['_anm_stellweg'] = a
    return E.get('_anmeldung') or {}, E.get('_anm_stellweg') or {}


def _gem_suche(E, jetzt):
    """der Plan zu diesen Lasten. E['_wp_wunsch'] (nur beim Nachrechnen, basis/mitapp.py): die Waermepumpe laeuft wie damals, gesucht wird nicht"""
    return plane(E, jetzt, wunsch=E['_wp_wunsch']) if E.get('_wp_wunsch') else optimiere(E, jetzt)


def gem_geraete_planen(E, out):
    """GEMEINSAM_GERAETE_V1: die Starts der angemeldeten Haushaltsgeraete zusammen mit den Akkus waehlen und ihre Laeufe als Last in den Plan stellen -> der neue Plan (E['erwartet_last'],
    E['erw_je'], E['haushalt'] passend dazu) oder out unveraendert. Wirft nie; der heutige Weg bleibt, wenn etwas nicht aufgeht (E['_gem_geraete_status'])."""
    vor = E.pop('_gem_vor', None)
    if vor: E.update(vor)   # derselbe Eingang noch einmal gerechnet: von vorn
    for k in ('_gem_geraete', '_gem_zeilen', '_gem_fehler', '_gem_res', '_gem_geraete_status', '_gem_fahrplan'): E.pop(k, None)
    if not (GEMEINSAM and GEMEINSAM_GERAETE): return out
    if vor: out = _gem_suche(E, out.get('jetzt') or out['q'][0])
    try:
        intent, anm = _gem_anmelden(E)
        if not intent and not anm and not gem_geber_da(out.get('jetzt') or out['q'][0]): return out
        lage = {}; neu, plan = _gem_planen(dict(E, _gem_lage=lage), out, intent, anm); E.update({'_gem_fahrplan': lage} if lage else {})   # FAHRPLAN_V1: konnte nicht jedes Geraet mitrechnen, steht es hier, auch wenn sonst alles aufging
    except Exception as e:   # noqa: BLE001 -- im Zweifel der heutige Weg
        E['_gem_geraete_status'] = ('FEHLER: %s: %s' % (type(e).__name__, e))[:200]; return out
    if plan is None:
        if isinstance(neu, dict): E.update(neu)
        elif neu: E['_gem_geraete_status'] = neu
        return out
    merken = neu.pop('_merken', ())
    if '_gem_geraete' in neu: neu['_gem_vor'] = {k: E.get(k) for k in ('erwartet_last', 'erw_je', 'haushalt', '_app_fest')}   # die Last der Geraete mit eigener Rechnung (zusatz_last) gehoert nicht dazu: sie passt zu E['wasser'], und beide gelten weiter
    E.update(neu)
    for f, m in merken: teil('gem_fahrplan', lambda f=f, m=m: f(m))   # FAHRPLAN_V1: erst jetzt gilt die Wahl
    return plan


def _gem_halten(E, out, grund):
    """GEM_HALTEN_V1: faellt die gemeinsame Rechnung nur dieses Mal aus (keine Zeit, der Loeser), bleibt ein Start, den sie angesagt hat, genau stehen, solange er erlaubt ist; sonst spraenge er
    zwischen ihr und dem heutigen Weg hin und her. Alle anderen Geraete und der Plan selbst nehmen den heutigen Weg. -> was in E kommt, oder nur der Grund."""
    G = E['_gem_geraete']; vor = (E.get('vorplan') or {}).get('gemeinsam'); vor = vor.get('angesagt') if isinstance(vor, dict) else None
    L = [o for o in G['liste'] if isinstance(vor, list) and o['name'] in vor and o['lief_min'] is None and not o.get('sofort') and o['ansage'] is not None and o['ansage'] in o['erlaubt'] and G['je_q'][o['ansage']] is not None]
    if not L: return grund
    G = dict(G, liste=L); res = gem_geraete_zurueck(dict(E, _gem_geraete=G), out, {'status': 'OK', 'geraete': {o['name']: G['je_q'][o['ansage']] for o in L}})
    return dict(_gem_geraete=G, _gem_fehler=E.get('_gem_fehler') or {}, _gem_res=res, _gem_geraete_status='%s; angesagt bleibt: %s' % (grund, ', '.join(sorted(res)))) if res else grund


def _gem_unter_grenze(haus, ak, weich=False, netz=None):
    """ANSCHLUSS_GER_V1 -> dieselbe Aufgabe, nur legt sie die Geraete neben die anderen Lasten: das Haus zieht hoechstens bis an die Grenze am Hausanschluss (ak in kW), mehr nur, wo es das ohne die Geraete schon tut.
    weich: darueber geht es, kostet aber mehr als jeder Umweg und weniger als gar kein Start; netz: so viel kWh je Schritt duerfen es dann auch sein. Rein."""
    from basis import anschluss as _an
    s = haus['strom']; dts = haus['dt_h']; reihe = lambda v: list(v) if isinstance(v, (list, tuple)) else [v] * len(dts); g = _an.plan_kw(ak)
    bis = [max(g, (l_ - p_) / d) + 1e-6 for l_, p_, d in zip(reihe(s['last_kwh']), reihe(s['pv_kwh']), dts)]
    if weich: return dict(haus, strom=dict(s, netz_weich_kw=bis, netz_weich_ct=5.0 * max([2.0] + [abs(x) for x in reihe(s['preis_ct'])])))   # ein ausgelassenes Geraet kostet mindestens das Doppelte (_gem_baustein)
    if netz is not None: bis = [max(b_, x / d + 1e-5) for b_, x, d in zip(bis, netz, dts)]
    return dict(haus, strom=dict(s, netz_max_kw=bis if s.get('netz_max_kw') is None else [min(a, b) for a, b in zip(bis, reihe(s['netz_max_kw']))]))


def _gem_planen(E, out, intent, anm):
    """-> (was in E kommt, Plan) oder (Grund, None). E ist eine Kopie, ihre Werte werden ersetzt, nie geaendert."""
    if 'hausakku' in (E.get('dinge_null') or ()): return 'AUS: kein Hausakku', None
    jetzt = out.get('jetzt') or out['q'][0]; W = _gem_wochenreihe(E, out, jetzt + dt.timedelta(days=GEM_TAGE)); dts = [DT_H] * N + [w[0] for w in W]
    B = gem_geraete(E, out, dts, intent=intent, anm=anm); da = gem_geber_da(jetzt)   # FAHRPLAN_V1 (vt_16)
    ohne = ('ohne: ' + '; '.join('%s %s' % x for x in sorted(E['_gem_fehler'].items())))[:200] if not B and E.get('_gem_fehler') else None   # Haushaltsgeraete, die nicht mitrechnen koennen
    if not B and not da: return ohne, None
    weg = _gem_erwartung(E, out); q0 = out['q'][0].timestamp(); erw = dict(E.get('erwartet_last') or {})
    for d in weg.values():
        for t, x in d.items(): erw[t] = max(0.0, erw.get(t, 0.0) - x)
    E0 = dict(E, erwartet_last=erw)
    je_s = (out.get('opt') or {}).get('rechenzeit_s') or 0.0   # so lang sucht optimiere() auf diesem Rechner
    if da and gem_rest(E, danach=GEM_AKKU_S) < (3 if B else 2) * je_s + (GEM_GER_ZEIT_S if B else 0.0) + GEM_FAHRPLAN_S:   # zu langsam fuer beides: das Geraet mit eigener Rechnung behaelt seinen Plan, die Haushaltsgeraete rechnen weiter zusammen
        da = {}; E['_gem_lage']['status'] = 'RUECKFALL: Zeit'
        if not B: return ohne, None
    if da: E0['zusatz_last'] = gem_geber_ohne(E, da)
    nein = lambda grund: (_gem_halten(E, out, grund), None) if B else (E['_gem_lage'].update(status=grund) or ohne, None)   # ohne Haushaltsgeraete steht der Grund beim Geraet mit eigener Rechnung
    vorweg = bool(weg) or bool(da); zeit_s = (GEM_GER_ZEIT_S if B else 0.0) + (GEM_FAHRPLAN_S if da else 0.0)
    if gem_rest(E, danach=GEM_AKKU_S) < (2 if vorweg else 1) * je_s + zeit_s: return nein('RUECKFALL: Zeit: dieser Rechner braucht zu lange')   # GEM_FRIST_V1
    aus = _gem_suche(E0, jetzt) if vorweg else out; platz = _gem_platz(E, B)
    for k, x in enumerate(gem_geber_platz(da, dts) if da else ()): platz[k] = platz.get(k, 0.0) + x
    haus, _d = _gem_haus(E0, aus, platz); haus['geraete'] = B
    if len(haus['dt_h']) != len(dts): return 'FEHLER: Horizont wechselt', None
    ab = time.time(); zeit = lambda: max(1.0, zeit_s - (time.time() - ab))   # beide Rechnungen teilen sich die Zeit
    ak = E.get('anschluss_last_kw'); r = {}; geber = gem_geber_bausteine(da, out['q'][0].timestamp(), dts) if da else None
    bleibt = [dict(g, antwort=lambda pr: None) for g in geber or ()]   # jedes behaelt seinen Plan von vorher
    rechne = lambda h, geber=geber: _gem_kern().loese_mit(h, geber, zeit_s=zeit(), luecke_ct=GEM_LUECKE_CT, luecke=1e-4) if geber else _gem_kern().loese(h, zeit_s=zeit(), luecke_ct=GEM_LUECKE_CT, luecke=1e-4); alle = lambda r: r.get('status') == 'OK' and not any((r.get('geraete') or {}).get(b['name']) is None for b in B)
    if ak is not None:
        r = rechne(_gem_unter_grenze(haus, ak))
        if not alle(r):   # vor der Frist passt eines nirgends darunter: so wenig darueber wie moeglich. Erst wie wenig geht, dann ist das die Grenze und kein Preis (er stuende sonst in jeder Begruendung); beim Start haelt sie der Treiber ein
            r = rechne(_gem_unter_grenze(haus, ak, weich=True)); w_ = r.get('fahrplaene') or {}   # der Plan von vorher passt oft nicht unter diese Grenze, der eben gewaehlte schon: mit ihm geht es weiter
            r = dict(rechne(_gem_unter_grenze(haus, ak, netz=r['netz']), [dict(g, plan=w_[g['name']]) for g in geber] if geber else None), heute_ct=None) if alle(r) else r
    if not alle(r): r = rechne(haus, bleibt if ak is not None and geber else geber)   # ohne die Grenze waehlt niemand einen neuen Lauf
    if r['status'] != 'OK': return nein(('RUECKFALL: ' + r['status'])[:200])
    if gem_rest(E, danach=GEM_AKKU_S) < je_s: return nein('RUECKFALL: Zeit: nicht rechtzeitig fertig')
    def einbauen(r_, gen):
        """-> (was in E kommt, Merker, die Starts der Haushaltsgeraete) aus der Loesung r_ und den neuen Laeufen gen; None ohne brauchbaren Start"""
        res = gem_geraete_zurueck(E, aus, r_) if B else {}
        if B and not res: return None
        ew = dict(erw); je = dict(E.get('erw_je') or {}); hh = dict(E.get('haushalt') or {}); hg = dict(hh.get('geraete') or {}); zeilen = list(hh.get('reserve') or [])
        for o in E['_gem_geraete']['liste']:
            name = _gem_schluessel(o, E); fort = weg.get(name) or {}; e_ = sum(fort.values()); f = e_ / sum(o['kwh']) if o['popup'] and e_ > 0 and sum(o['kwh']) > 0 else 1.0   # im Popup die uebliche Menge des Plans (vt_06)
            d = {int(q0) + 900 * (o['start'] + i): x * f for i, x in enumerate(o['kwh']) if o['start'] + i < len(out['q'])}
            neu = {t: x for t, x in (je.get(name) or {}).items() if t not in fort}
            for t, x in d.items(): neu[t] = neu.get(t, 0.0) + x; ew[t] = ew.get(t, 0.0) + x
            je[name] = neu; st = res[o['name']]['start']
            zeilen = [z for z in zeilen if not (z[0] == name and int(parse_iso(z[1]).timestamp()) in fort)] + [[name, st, round(sum(d.values()), 2), 100]]
            if o['popup'] and name in hg: hg[name] = dict(hg[name], fest=st, fest_kwh=round(sum(d.values()), 2), fest_quelle='Empfehlung')
        hh.update(geraete=hg, reserve=sorted(zeilen, key=lambda z: z[1])); hh['reserve_kwh'] = round(sum(z[2] for z in hh['reserve']), 2)
        n = dict(gen, erwartet_last=ew, erw_je=je, haushalt=hh, _app_fest={k: v for k, v in (E.get('_app_fest') or {}).items() if k not in [o['stellweg'] for o in E['_gem_geraete']['liste']]}); return n, n.pop('_merken', ()), res

    frueher = []; ohne_start = lambda: (E['_gem_lage'].update(status='RUECKFALL: kein brauchbarer Start'), nein('RUECKFALL: kein brauchbarer Start'))[1]

    def fest(gb):
        """die Starts der Haushaltsgeraete zu genau den Laeufen in gb -> Loesung oder None: es gibt keine"""
        h = rechne(haus if ak is None else _gem_unter_grenze(haus, ak, weich=True), gb)
        if ak is not None and alle(h): g_ = rechne(_gem_unter_grenze(haus, ak, netz=h['netz']), gb); h = g_ if alle(g_) else h   # der Preis der Grenze gehoert in keine Begruendung
        return h if alle(h) else None

    def vorher():   # die Geraete mit eigener Rechnung behalten ihren Lauf von vorher: dann gelten auch die Starts, die dazu passen, nicht die zum neuen Lauf. None: es gibt keine
        if not frueher:
            h = r.get('heute') if r.get('heute_ct') is not None else None
            frueher.append(h if h is not None and alle(h) else fest(bleibt))
        return einbauen(frueher[0], {}) if frueher[0] else None
    wahl = gem_geber_wahl(da, r) if da else {}; nutzen = None; neu_da = bool(wahl); wollte = set(wahl)
    try: gen = gem_geber_einsetzen(E, da, wahl)
    except Exception as e:   # noqa: BLE001 -- das Geraet behaelt seinen Plan
        gen = {}; r = dict(r, geber_fehler={('', 'waehlen'): '%s: %s' % (type(e).__name__, e)})
    if B and gen and wollte - set(wahl):   # EINE_ART_NEIN_V1: eine Art sagte nein und behaelt ihren Lauf, die andere faehrt den neuen: die Starts gehoeren zu genau dieser Mischung
        h_ = fest([dict(g, plan=r['fahrplaene'][g['name']]) if g['name'][0] in wahl else g for g in bleibt])
        if h_ is None: gen = {}
        else: r = dict(r, **{k: v for k, v in h_.items() if k not in ('heute', 'heute_ct', 'runden', 'zeit_s', 'geber_fehler')})
    zurueck = neu_da and not gen; wahl = wahl if gen else {}
    if not B and not wahl: E['_gem_lage'].update(gem_geber_auskunft(r, wahl)); return ohne, None   # der Plan von vorher ist schon der beste
    if wahl and gem_rest(E, danach=GEM_AKKU_S) < (2 if B else 1) * je_s + 1.0:   # fuer das ganze Haus mit beiden Laeufen reicht die Zeit nicht mehr
        wahl = {}; zurueck = True; nutzen = 'RUECKFALL: Zeit: das ganze Haus nicht verglichen'
        if not B: E['_gem_lage'].update(gem_geber_auskunft(r, wahl, nutzen)); return ohne, None
    alt = vorher() if B and wahl else None; x_ = vorher() if zurueck else einbauen(r, gen)
    if not x_: return ohne_start()
    n, merken, res = x_; E1 = dict(E, **n); plan = _gem_suche(E1, jetzt)
    if wahl:   # GANZER_PLAN_V1: verhandelt wurde neben einer Waermepumpe und einem Heizstab, die noch nichts vom neuen Lauf wussten. Hier zaehlt das ganze Haus: ist es mit ihm nicht guenstiger, bleibt der Lauf von vorher
        na = alt[0] if alt else {}; Ea = dict(E, **na); pa = _gem_suche(Ea, jetzt) if B else out; neu_ = {k: v for k, v in r['fahrplaene'].items() if k[0] in wahl}
        try: nutzen = gem_geber_nutzen(E, (E1, plan, neu_), (Ea, pa, {}), W, geber)
        except Exception as e: nutzen = 'FEHLER: %s: %s' % (type(e).__name__, e)   # noqa: BLE001 -- der Lauf von vorher bleibt
        if isinstance(nutzen, str) or nutzen <= 0.0:
            wahl = {}; E['_gem_lage']['ganzes_haus_ct'] = nutzen
            if not B: E['_gem_lage'].update(gem_geber_auskunft(r, wahl, nutzen)); return ohne, None
            if not alt: return ohne_start()
            n, merken, res = vorher(); E1, plan = Ea, pa   # noch einmal, weil jeder Einbau die Starts in E['_gem_geraete'] umstellt
    if len(pruefe(E1, plan) + pruefe_zeiten(E1, plan)) > len(pruefe(E, out) + pruefe_zeiten(E, out)): return ('RUECKFALL: der Plan haette eine Hausregel verletzt', None) if B else nein('RUECKFALL: Hausregel')
    n['_merken'] = merken
    if da: E['_gem_lage'].update(gem_geber_auskunft(r, wahl, nutzen))
    if not B: return dict(n, _gem_geraete_status=ohne) if ohne else n, plan
    n.update(_gem_geraete=E['_gem_geraete'], _gem_fehler=E['_gem_fehler'], _gem_res=res, _gem_geraete_status='OK: %d zusammen gerechnet' % len(res) + ''.join('; ohne %s: %s' % x for x in sorted(E['_gem_fehler'].items()))[:150])
    return n, plan


def gem_geraete_zeigen(E, out, a):
    """gem_geraete_einsetzen() fuer main: nur, wenn dieser Plan die Geraete zusammen gerechnet hat; ein Fehler steht im geraete_status. Wirft nie."""
    try:
        s = str(E.get('_gem_geraete_status') or '')
        if E.get('_gem_res'):
            gem_geraete_einsetzen(E, out, a, E['_gem_res'])
            if isinstance(out.get('gemeinsam'), dict): out['gemeinsam']['angesagt'] = sorted(E['_gem_res'])   # GEM_HALTEN_V1: dasselbe dict steht schon in den Attributen; nur in der Plan-Datei, Leser _gem_halten im naechsten Plan
        if s.startswith('FEHLER') or '; ohne ' in s or s.startswith('ohne'): a['geraete_status'] = ger_status_kurz('%s . gemeinsam: %s' % (a.get('geraete_status'), s))
    except Exception as e:   # noqa: BLE001
        E.pop('_gem_zeilen', None); a['geraete_status'] = ger_status_kurz('%s . gemeinsam FEHLER: %s' % (a.get('geraete_status'), str(e)[:80]))


def gem_geraete_zurueck(E, out, erg):
    """-> {Name (Popup) bzw. Stellweg: Felder wie ger_eine (vt_05), dazu mehr_jetzt_eur}. {} ohne brauchbares Ergebnis. Jeder Start war vorher erlaubt (Frist, Ruhezeiten)."""
    G = E.get('_gem_geraete') or {}; L = G.get('liste') or []; res = {}
    if not L or not isinstance(erg, dict) or erg.get('status') != 'OK': return res
    q = out['q']; n = len(q); jetzt = out.get('jetzt') or q[0]; eta = E['eta']; floor = out.get('floor_haus_kwh', out['floor_kwh']); R0 = out['R']; r_ = erg.get('rechner')
    wahl = {}
    for o in L:
        k = (erg.get('geraete') or {}).get(o['name'])
        if k is None or k not in o['schritte']: return {}   # gar nicht oder unerlaubt gestartet: kein brauchbares Ergebnis
        wahl[o['name']] = o['schritte'][k]
    lang = reihe_lang(E, dict(R0, ohm=list(R0.get('ohm') or [0.0] * n)), q, floor)[0] if GER_LANG and any(o['popup'] for o in L) else {}   # GER_LANG_V1: 'netzfrei' sieht ueber das Plan-Ende
    leer = lambda: {'R': dict({'export': list(R0['export']), 'netz': list(R0['netz']), 'soc': list(R0['soc']), 'ohm': list(R0.get('ohm') or [0.0] * n)}, **{k: list(x) for k, x in lang.items()}), 'preis': out['preis'], 'einsp': out.get('einsp')}

    def mehr(o, ko, i):
        """was ein Start in Viertel i mehr kostet als der gewaehlte (EUR): der ganze Plan noch einmal mit diesem Start, sonst der Unterschied der einzelnen Laeufe"""
        ct = r_.anders(erg['x'], o['name'], G['je_q'][i]) if r_ is not None else None
        return max(0.0, ko[i] - ko[start[o['name']]] if ct is None else ct / 100.0)

    def abzug(rest, spur):   # wie geraete() (vt_05): was ein Lauf nimmt, fehlt dem naechsten
        for i, x, y, rn in spur:
            rest['R']['export'][i] = max(0.0, rest['R']['export'][i] - x); rest['R']['netz'][i] += rn if rn > 1e-9 else 0.0
            for j in range(i, len(rest['R']['soc'])) if y > 1e-9 else (): rest['R']['soc'][j] -= y
    kosten = lambda rest, o, j, spur=None: ger_kosten(rest, j, o['kwh'][:n - j], eta, floor, max(0.0, rest['R']['soc'][j] - floor), spur)
    start = {}; rest = leer()
    for o in sorted(L, key=lambda o: (-sum(o['kwh']), o['name'])):   # im gewaehlten Schritt das beste erlaubte Viertel (spaetere Schritte sind laenger)
        J = wahl[o['name']]
        start[o['name']] = o['ref'] if o['ref'] in J else min(J, key=lambda j: (round(kosten(rest, o, j)[0], 6), j))
        spur = []; kosten(rest, o, start[o['name']], spur); abzug(rest, spur)
    for o in L:
        rest = leer()
        for p in L:
            if p is not o: spur = []; kosten(rest, p, start[p['name']], spur); abzug(rest, spur)
        j = start[o['name']]; J = o['erlaubt']; kwh = o['kwh']; d = {'programm': None, 'dauer_min': o['dauer_min'], 'energie_kwh': round(sum(kwh), 3), 'angemeldet': True, 'gemeinsam': True}
        eur, pv, ak, nz = kosten(rest, o, j)
        ko = {i: kosten(rest, o, i)[0] for i in set(J) | {0, j}}
        i_ = J.index(j); lo = hi = i_
        while lo > 0 and ko[J[lo - 1]] <= ko[j] + GER_BAND_EUR and J[lo - 1] == J[lo] - 1: lo -= 1
        while hi + 1 < len(J) and ko[J[hi + 1]] <= ko[j] + GER_BAND_EUR and J[hi + 1] == J[hi] + 1: hi += 1
        m0 = mehr(o, ko, 0) if o['lief_min'] is None and j else 0.0; mf = m0 if J[0] == 0 else mehr(o, ko, J[0]) if J[0] != j else 0.0
        d.update({'guenstig_von': iso(q[J[lo]]), 'guenstig_bis': iso(q[J[hi]]), 'start': iso(q[j]), 'ende': iso(echt_plus(q[j], 15 * len(kwh))),
                  'aus_pv_kwh': round(pv, 2), 'aus_akku_kwh': round(ak, 2), 'aus_netz_kwh': round(nz, 2), 'kosten_eur': round(ko[j], 3), 'kosten_frueheste_eur': round(ko[j] + mf, 3),
                  'ersparnis_eur': round(mf, 3), 'mehr_jetzt_eur': round(m0, 3), 'deckung_pct': round(100.0 * (pv + ak) / max(1e-9, sum(kwh)))})
        txt = 'ab %s -- mit Akku und allen Geraeten zusammen gerechnet . %.2f EUR' % (ger_zeit(q[j], jetzt), ko[j])
        if m0 >= 0.005: txt += ' statt %.2f sofort' % (ko[j] + m0)
        d['grund'] = txt
        if o['popup']:
            s, e = o['fenster']
            if e - s >= len(kwh): ger_netzfrei_felder(d, rest, kwh, s, e, eta, floor, q, jetzt, angemeldet=True, g=o['g'])
            else: d['kurz'] = 'Fenster zu kurz'
        o['start'] = j; res[o['name']] = d
    return res


def gem_zeilen(out, o, d):
    """die Zeilen eines Stellwegs mit dem Start aus der gemeinsamen Rechnung -- Aufbau, Zusaetze und Grund wie _gt_einmal (vt_09). Rein."""
    q = out['q']; n = len(q); j = o['start']; fb = o['frist']; dauer = o['dauer_min']; lq = len(o['kwh']); st = q[j]; frist = echt_plus(fb, -dauer)
    if frist < q[0] or o.get('sofort'):
        return [{'ab': iso(q[0]), 'bis': iso(max(fb, echt_plus(q[0], 15))), 'wort': 'gern', 'zusatz': {'start': iso(q[0]), 'ende': iso(echt_plus(q[0], dauer)), 'kosten_eur': None},
                 'grund': 'Frist: Start jetzt, fertig bis %s' % fb.strftime('%H:%M')}]
    Z = {'start': iso(st), 'ende': iso(echt_plus(st, dauer)), 'kosten_eur': round(d['kosten_eur'], 2)}
    gr = 'Start %s, fertig bis %s (%.2f EUR)' % (st.strftime('%H:%M'), fb.strftime('%H:%M'), d['kosten_eur'])
    L = [{'ab': iso(q[0]), 'bis': iso(st), 'wort': 'aus', 'zusatz': dict(Z), 'grund': gr}] if j > 0 else []
    bis = q[j + lq] if j + lq < n else echt_plus(st, 15 * lq)
    L.append({'ab': iso(st), 'bis': iso(bis), 'wort': 'gern', 'zusatz': dict(Z), 'grund': gr})
    if frist > bis: L.append({'ab': iso(frist), 'bis': iso(fb), 'wort': 'gern', 'zusatz': dict(Z), 'grund': 'Frist: Start spaetestens %s' % frist.strftime('%H:%M')})
    return L


def gem_geraete_einsetzen(E, out, a, res):
    """die Starts in die Felder von heute: Popup in a['geraete'] (von dort nimmt sie auch der Stellweg, POPUP_PLAN_V1), die uebrigen Stellwege ueber E['_gem_zeilen'] (Leser _gt_einmal_alle).
    Laeuft ein Geraet, bleibt alles, wie es heute ist. Aendert a und E nur, wenn alles gerechnet ist."""
    G = E.get('_gem_geraete') or {}; pop = {}; zl = {}
    for o in G.get('liste') or []:
        d = res.get(o['name'])
        if d is None or o['lief_min'] is not None or o['popup'] and o.get('sofort'): continue
        if o['popup']: pop[o['name']] = {k: v for k, v in d.items() if k != 'programm'}
        else: zl[o['stellweg']] = gem_zeilen(out, o, d)
    for name, d in pop.items():
        if isinstance((a.get('geraete') or {}).get(name), dict): a['geraete'][name] = dict(a['geraete'][name], **d)
    if pop and a.get('geraete_text'):   # dieselbe Zeile wie in geraete() (vt_05), mit den neuen Starts
        mit = sorted((v['start'], g) for g, v in a['geraete'].items() if v.get('start') and v.get('fest_quelle') not in ('laeuft', 'gelaufen'))
        a['geraete_text'] = ' . '.join('%s %s' % (g, ger_zeit(parse_iso(t), out.get('jetzt') or out['q'][0])) for t, g in mit[:4]) or a['geraete_text']
    E['_gem_zeilen'] = zl; E['_gem_frist_ab'] = {o['stellweg']: (o.get('anm') or {}).get('frist_ab') for o in G.get('liste') or [] if o.get('stellweg') in zl}
