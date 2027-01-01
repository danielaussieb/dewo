# -*- coding: ascii -*-
# ---------------- GEMEINSAM_V1 (24.12.2026, E322, BAU 104): Hausakku und Zusatzakku in EINER Rechnung ueber sieben Tage ----------------
# Bis V167 rechneten Regeln nacheinander: Halten, dann Netzladen, dann der Zusatzakku gegen das, was vom Netzbezug uebrig blieb. Jede Regel fuer sich war gut, zusammen
# verschenkten sie, was die naechste gebraucht haette. Hier stehen beide Speicher mit allen Vierteln, Preisen und der Sonne in einer Aufgabe fuer basis/gemeinsam.py (HiGHS).
# Warmepumpe, Auto, Heizstab und Geraete stehen in dieser Stufe fest, wie optimiere() sie gelegt hat; sie sind Last oder Ueberschuss.
#
# Aufruf: halten_und_laden() (vt_04) fragt gem_strom() zuerst. None heisst: der bisherige Weg rechnet, der Grund steht in out['gemeinsam'].
# Ergebnis: dieselben Felder wie bisher (R, halten, netzladen, _soc_ohne_nl), dazu
#   out['_gem']         die Entscheidung je Viertel -> z4b_grenze (vt_04) liest sie, statt neu zu entscheiden
#   out['_gem_liefer']  {id: {Viertel: kWh}} -> z5_delta2 (vt_03) nimmt diese Viertel, Schutz, Reserve und Nachladen bleiben dort
#   out['R']['zusatzakku']  was die Zusatzakkus je Viertel ins Haus geben; R['netz'] ist das, was danach noch aus dem Netz kommt
#   out['gemeinsam']    Status, Grund und je Speicher, warum er jetzt tut, was er tut (basis/gemeinsam_text.py macht den Satz)
# Harte Grenzen (doku claude/HAUSREGELN.md) stehen als Grenzen in der Aufgabe, nicht als Kosten: kein Halten, waehrend die Waermepumpe laeuft, die kein Netz darf, oder das
# Auto am Auto-Deckel laedt; Untergrenze und Ladeziel des Hausakkus; Netzladen nur, wo es erlaubt ist und jemand es stellen kann; Hausanschluss; Schutz und Reserve des Zusatzakkus.
# Danach laeuft der Plan einmal vorwaerts, so wie die Geraete es tun (die Sonne laedt, was passt; frei heisst: der Akku traegt das Haus), und pruefe() sieht ihn wie bisher.
# Rueckweg: sed -i 's/^GEMEINSAM = True/GEMEINSAM = False/' in diesem Teil -- dann rechnet Zahl fuer Zahl der bisherige Weg.
GEMEINSAM = True
GEM_TAGE = 7
GEM_ZEIT_S = 10.0          # laenger rechnet der Loeser nicht (gemessen 0,1 bis 0,5 s); was er bis dahin hat, gilt, wenn es ein fertiger Plan ist
GEM_NACH_S = 5.0           # so lang darf danach geglaettet und begruendet werden; dann bleibt der Plan, wie er ist
GEM_ZUSAMMEN_S = 40.0      # GEM_FRIST_V1: so lang duerfen Geraete, Waerme und Akkus zusammen rechnen. Die App bricht den Planer nach 90 s ab, die Suche davor (vt_02) nimmt bis zu 34 (SUCHE2_MAX_S)
GEM_AKKU_S = 8.0            # davon bleibt so viel fuer die Akkus
GEM_LUECKE_CT = 0.05       # so nah am Optimum hoert er auf
GEM_WARTEN_CT_H = 0.005    # bei gleichem Preis lieber jetzt abgeben; mehr wuerde jede Ladung verteuern, die erst spaeter gebraucht wird
GEM_WARTEN_ZUSATZ_CT_H = 0.02   # derselbe Betrag fuer den Zusatzakku, nur groesser: tragen beide Akkus das Haus gleich teuer, liefert er zuerst und am Stueck. Mit gleichem Betrag war es gleichgueltig, wer wann traegt, und er schaltete im Oktober zwoelfmal am Tag
GEM_LIEFER_KWH = 0.1        # fuer weniger beginnt der Zusatzakku keine Lieferung ...
GEM_LIEFER_CT = 1.0         # ... wenn es hoechstens so viel kostet, sie wegzulassen: ein Betrag fuer alle Reste eines Plans zusammen, sonst summieren sie sich
GEM_HALTEN_CT = Z4B_ENTLADE['min_spread_ct']   # SPREAD_1CT_V1 (Betreiber): fuer weniger als 1 ct je kWh wird nichts aufgehoben
GEM_TOTBAND_KWH = Z4B_ENTLADE['totband_kwh'] * DT_H   # haelt er in einem Viertel weniger als das zurueck, gibt er frei
GEM_LUECKE_VIERTEL = 8     # so lang darf eine Luecke sein, die geschlossen wird, wenn das weniger kostet als der Wechsel
GEM_RUNDEN = 12
GEM_RISIKO = 0.0            # so stark zaehlt, dass die Sonne besser kommt als vorhergesagt und Aufgehobenes dann nicht mehr hineinpasst (1 = der Erwartungswert). AUS: 35 dunkle Wochen brachten 3,3 ct je Woche (Standardfehler 1,9), dafuer gab er in 22 statt 9 von 265 Plaenen des ersten Hauses billig frei, was er spaeter teurer kaufte
GEM_SONNE_REST = 0.05       # kann die restliche Sonne von heute hoechstens um diesen Teil des Speichers danebenliegen, zaehlt dabei der naechste Tag
GEM_GRUND = (('Loeser fehlt', 'in dieser App fehlt ein Rechenbaustein'), ('Hausregel', 'der gemeinsame Plan h\u00e4tte eine Hausregel verletzt'), ('keine Loesung: Time', 'die Rechnung wurde nicht rechtzeitig fertig'), ('Zeit:', 'die Rechnung wurde nicht rechtzeitig fertig'),
             ('keine Loesung', 'die Rechnung fand keinen Plan in allen Grenzen'))
GEM_RUHE_CT = 1.0           # so viel darf alles Glaetten in einem Plan zusammen kosten (HALTEN_GLATT_V1 nahm 4 ct; an 43 Haeusern verschenkte das 1 ct je Plan); 0,5 schaltet in trueben Wochen doppelt so oft um
GEM_JETZT_CT = 0.4          # davon hoechstens so viel fuer das, was der Akku JETZT tut (mit GEM_TEIL_CT zusammen 0,5, REGELN 7): der ganze Betrag verschenkte in 11 von 129 fremden Lagen 0,5 bis 1,6 ct in einem Viertel
GEM_TEIL_CT = 0.1           # so viel darf es kosten, im laufenden Viertel ganz frei zu geben statt mit einer Teilgrenze zu halten
LADEN_RUHIG = True          # LADEN_RUHIG_V1 (Betreiber 01.01.2027: eine angemessene Hysterese). Rueckweg: False, dann gilt fuer einen laufenden Block wieder der kleine Betrag und jede neue Leistung sofort
GEM_MARGE_CT = 0.2          # Aufschlag je kWh Laden aus dem Netz: fuer Bruchteile eines Cents wird nicht geladen
GEM_FRUEH_CT_H = 0.02       # eine Stunde spaeter aus dem Netz laden: bei gleichem Preis lieber jetzt (der heutige Preis steht fest, der der naechsten Nacht ist geschaetzt)
GEM_BEGINN_CT = 1.0         # was ein Beginn einer Netzladung (mit seinem Ende) im Plan kostet
GEM_GRENZE_CT = 1000.0      # ANSCHLUSS_AKKU_V1: je kWh ueber der Grenze am Hausanschluss: teurer als alles, was der Akku sonst mit ihr verdienen koennte


def _gem_kern():
    from basis import gemeinsam as _g
    return _g


def _gem_wochenreihe(E, out, bis):
    """hinter dem Plan: -> [(dt_h, PV kWh, Last kWh, Preis ct)] je Stunde bis `bis`: Sonne aus der Tagesprognose, Haushalt aus dem Lastprofil, Waermepumpe wie am letzten Tag des Plans,
    Preis aus der Vorhersage, sonst derselben Stunde des letzten Tags. [] ohne Tagesprognose."""
    q = out['q']; R = out['R']; tage = E.get('plan_tage'); prof = E.get('plan_profil_kw')
    if not isinstance(tage, dict) or not isinstance(prof, dict) or any(len(prof.get(k) or ()) != 24 for k in ('werktag', 'wochenende')):
        return []
    wp = [0.0] * 24; pr = [[] for _ in range(24)]; pg = E.get('preis_prognose') or {}; mit = not akku_nur_haus()
    for i in range(max(0, N - 96), N):
        h = q[i].astimezone(TZ).hour; wp[h] += R['wp_el'][i] if mit else 0.0; pr[h].append(float(out['preis'][i]))
    t = q[-1] + dt.timedelta(minutes=15); o = []
    while t < bis:
        lt = t.astimezone(TZ); d = (60 - lt.minute) / 60.0; tag = tage.get(lt.date().isoformat())
        if not tag or len(tag) != 24:
            break
        v = [pg[x] for x in (int(t.timestamp()) + 900 * k for k in range(int(round(d * 4)))) if x in pg]
        w = pr[lt.hour] or [sum(map(sum, pr)) / max(1, sum(map(len, pr)))]
        o.append((d, float(tag[lt.hour]) * d, (float(prof['wochenende' if lt.weekday() >= 5 else 'werktag'][lt.hour]) + wp[lt.hour]) * d, sum(v) / len(v) if v else sum(w) / len(w)))
        t += dt.timedelta(hours=d)
    return o


def _gem_sonne(E, out, W, platz, eta):
    """je Kalendertag des Plans: (letztes Viertel mit Sonnenueberschuss, so voll wird der Speicher an dem Tag; wie weit die Sonne dieses Tages neben der Vorhersage liegen kann, kWh). Klarer Himmel und
    dichte Wolken sind gut vorhersagbar, der Wechsel dazwischen nicht (Betreiber 24.12.: der Risikofaktor haengt am Wetter). platz = kWh zwischen Untergrenze und voll. Ein Tag zaehlt nur, wenn ueberlaufende
    Sonne wirklich fehlen wuerde: nicht, wenn er den Speicher auch von leer fuellt (das weiss der Plan schon), und nicht, wenn der volle Speicher vor dem naechsten Vollwerden gar nicht leer wird.
    Nur der naechste Tag: verlieren kann er das Aufgehobene nur einmal, und morgen wird neu gerechnet (jeden Tag gezaehlt, gab er am 24.12. um 7:37 bei 21 ct frei, was abends 33 ct kostete).
    Ein Rest Sonne am Nachmittag, der kaum danebenliegen kann (GEM_SONNE_REST), ist nicht der naechste Tag, sonst verdeckte er morgen"""
    from basis import pv_streuung
    pv = {}; k = {}; q = out['q'][0].astimezone(TZ); R = out['R']; h = q.date()
    for i in range(N):
        d = (q + dt.timedelta(minutes=15 * i)).astimezone(TZ).date(); pv[d] = pv.get(d, 0.0) + R['pv'][i]
        if R['akku_ein'][i] + R['export'][i] > 1e-6: k[d] = i
    z = q + dt.timedelta(minutes=15 * N)
    for i, w in enumerate(W):
        d = z.astimezone(TZ).date(); z += dt.timedelta(hours=w[0]); pv[d] = pv.get(d, 0.0) + w[1]
        if w[1] > w[2]: k[d] = N + i
    tage = E.get('plan_tage'); tage = dict({d.isoformat(): v for d, v in pv.items()}, **(tage if isinstance(tage, dict) else {}))
    U = [R['akku_ein'][i] + R['export'][i] - R['akku_aus'][i] - R['netz'][i] for i in range(N)] + [w[1] - w[2] for w in W]   # Ueberschuss (+) oder Bedarf (-) je Schritt
    def fehlt(j):
        s = platz; leer = False
        for u in U[j + 1:]:
            s += eta * u if u > 0 else u
            if s <= 0: return True
            leer = leer or s < platz - 1e-6
            if leer and s >= platz: return False
        return True
    ab = [-1] + [k[d] for d in sorted(k)]; zaehlt = {d: eta * sum(u for u in U[a + 1:k[d] + 1] if u > 0) < platz and fehlt(k[d]) for a, d in zip(ab, sorted(k))}
    s = pv_streuung.streuung(tage, klar_kwh=(E.get('pv_band') or {}).get('klar_kwh_monat'), heute=h, rest_kwh=pv.get(h))
    return [(k[d], s[d.isoformat()]) for d in [d for d in sorted(k) if d != h or eta * s.get(d.isoformat(), 0.0) > GEM_SONNE_REST * platz][:1] if d.isoformat() in s and zaehlt[d]]


def _gem_liefer(E, out, jetzt, W):
    """die Speicher mit Lieferplan (Delta 2 und ihresgleichen) -> [{id, eintrag, K, stufe ...}]. Untergrenze, Reserve, Perspektive und Schutz rechnet z5_delta2 selbst; hier wird nur gefragt."""
    L = []
    for e in E.get('speicher') or ():
        if not isinstance(e, dict) or e.get('fuehrung') != 'lieferplan' or e.get('fehler'):
            continue
        p, _t = z5_delta2(dict(out, nachlade_zeilen={}), jetzt, e, spitze=False)
        K = lieferplan_kennwerte(e)
        if _SPEICHER_SCHUTZ or _RUHEVERLUST: K = ss_kennwerte(e, K)
        kap = K['kap_kwh']; jetzt_kwh = float(e['soc']) / 100.0 * kap; unter = float(p['untergrenze']) / 100.0 * kap; s_ = K.get('schutz_pct', 0.0) / 100.0 * kap
        pvh = ss_pv_pct(e, out, jetzt, K); eigen = [x / 100.0 * kap for x in pvh]; fm = eigene_form(out['R'], out['q']); hs = sum(fm[i] for i in range(N) if pvh[i] > 0)
        f_ = sum(eigen) / hs if hs > 1e-9 else 0.0; morgen = jetzt.astimezone(TZ).date() + dt.timedelta(days=1)   # seine Prognose kennt heute und morgen; danach dieselbe Ausbeute je kWh vom Dach (ohne Dach-PV nach dem Sonnenstand, EIGENE_SONNE_V1)
        zu = [eigen[i] if out['q'][i].astimezone(TZ).date() <= morgen else f_ * fm[i] for i in range(N)] + [f_ * w[1] for w in W]; dts = [DT_H] * N + [w[0] for w in W]
        verl = [K['ruhe_w'] / 1000.0 * d for d in dts]
        # b = Bahn ohne jede Lieferung, c = Bahn, wenn alles Freie sofort herausginge: tiefer darf er nie stehen. Bis zur naechsten eigenen Sonne (T, wie ss_cap_kwh) haelt er den Schutz;
        # danach darf ihn nur noch der Ruheverlust darunter ziehen (dann laedt das Nachladen, z5_delta2)
        T = next((i for i in range(N) if zu[i] > verl[i] + 1e-9), N); hoch = max(unter, s_); b = jetzt_kwh; c = min(jetzt_kwh, hoch); lo = []; vk = []; da = []
        for i in range(len(dts)):
            v = min(verl[i], max(0.0, b)); vk.append(v)
            if i == T: c = min(b, max(c, s_))
            b = min(kap, max(0.0, b - v + zu[i])); c = min(hoch, c - v + zu[i])
            lo.append(min(b, max(s_, c) if i < T else c) - 1e-4); da.append(b > hoch + 1e-3)   # nach einer Lieferung steht er noch bei der Reserve; nur der Ruheverlust darf ihn darunter ziehen
        on = str(e.get('status')).lower() in ('online', 'on'); pm = float(e.get('p_max') or e.get('p_w') or 0.0)
        if isinstance(p.get('schutz'), dict) and p['schutz'].get('nachgeladen_bis'): on = False   # NACHLADEN_SPERRE_V1: was eigens nachgeladen wurde, liefert er nicht
        L.append(dict(bis=T, vor='supply' in str(e.get('modus')).lower(), da=da, hoch=hoch, id=str(e.get('id')), kap=kap, jetzt=jetzt_kwh, lo=lo, zu=[x / Z5_D2_BALKON_FAKTOR for x in zu],   # Schutz und Reserve oben rechnen vorsichtig mit halber Sonne, der Plan mit der ganzen: sonst laeuft er voll und verschenkt sie
                      verl=vk, frei=float(p['frei_kwh']), an=on, stufe=K['stufe_w'], pm=pm, scharf=e.get('leistung_scharf', True), pw=float(e.get('p_w') or 0.0)))
    return L


def _gem_u(l, bedarf, haushalt):
    """so viel kann der Zusatzakku in einem Viertel ins Haus geben (kWh): seine Leistungsstufe, nie mehr als der Haushalt"""
    if not l['an']: return 0.0
    w = d2_leistung(min(bedarf, haushalt), l['pm'], l['stufe']) if l['scharf'] else min(l['pw'], bedarf / DT_H * 1000.0)
    return w / 1000.0 * DT_H


def gem_pruefe(o):
    """was pruefe() nicht kennt: ein Zusatzakku steht nach jeder Lieferung noch bei seiner Reserve (nur der Ruheverlust darf ihn darunter ziehen) -> Liste der Verstoesse"""
    v = []
    for n, b in (o.get('_gem_bahn') or {}).items():
        s = b['jetzt']; li = (o.get('_gem_liefer') or {}).get(n) or {}
        for i in range(N):
            s = min(b['kap'], max(0.0, s - b['verl'][i] + b['zu'][i])) - li.get(i, 0.0)
            if li.get(i, 0.0) > 0 and s < b['hoch'] - 0.005: v.append('Zusatzakku %s liefert in Viertel %d unter seine Reserve (%.2f statt %.2f kWh)' % (n, i, s, b['hoch'])); break
    return v


def gem_rest(E, hoechstens=math.inf, danach=0.0):
    """GEM_FRIST_V1: so viele Sekunden darf dieser Schritt noch rechnen; danach = so viel bleibt fuer die folgenden. Ohne Beginn (halten_und_laden setzt ihn) gilt nur hoechstens"""
    return min(hoechstens, E['_gem_bis'] - time.time() - danach) if E.get('_gem_bis') else hoechstens


def plan_uhr(E, ab, je_plan):
    """PLAN_FRIST_V1: stellt vor der Suche die Uhr fuer alle Teile. je_plan = so lange dauerte eben ein einzelner Plan auf diesem Rechner. Nach Suche und gemeinsamer Rechnung kommen noch gut zehn Plaene (Ladeziel,
    Anzeige, Geraete), ohne Akku vier, und das Schreiben (ein Teil dessen, was Laden und Lesen dauerten). Angemeldete Geraete und Autos brauchen eigene Suchen. Wirft nie: im Zweifel gelten die festen Grenzen."""
    try:
        akku = kap_plan(E) > 0.0 and 'hausakku' not in (E.get('dinge_null') or ()); ger = auto = eigen = False
        if akku and GEMEINSAM: ger = GEMEINSAM_GERAETE and any(_gem_anmelden(E)); auto = bool(E.get('evcc_autos')) and ga_an(); eigen = GEMEINSAM_FAHRPLAN and bool(_GEM_GEBER)   # FAHRPLAN_V1
        plan_uhr_stellen(ab, plan_frist(), je_plan * (12 if akku else 4) + 0.3 * (time.time() - ab) + 1.0, (GEM_AKKU_S if akku else 0.0) + (GEM_GER_ZEIT_S if ger else 0.0) + (GEM_FAHRPLAN_S if eigen else 0.0) + (8.0 if auto else 0.0), 1 + 2 * bool(ger or eigen) + bool(ger and eigen) + bool(auto))
    except Exception:   # noqa: BLE001
        _PLAN_UHR.clear()


def plan_zeiten(t2, t3):
    """PLAN_FRIST_V1 -> wofuer die Zeit draufging (Sekunden) und wie viel der Aufrufer erlaubt; nur in die Plan-Datei."""
    t = time.time(); r = lambda x: round(x, 1); ab = _PLAN_UHR.get('ab', t)
    return {'frist_s': r(plan_frist()), 'bis_hier_s': r(t - ab), 'suche_ende_s': r(t2 - ab), 'gemeinsam_ende_s': r(t3 - ab), 'danach_s': r(t - t3), 'danach_geschaetzt_s': r(_PLAN_UHR.get('nach', 0.0))}


PLAN_KNAPP_AB, PLAN_KNAPP_MAL = 0.8, 4   # PLAN_KNAPP_V1: so viel der Frist und so viele Plaene hintereinander


def plan_knapp(E, z, ordner, schreiben):
    """PLAN_KNAPP_V1: ist dieser Rechner fuer seine Anlage zu langsam? Knapp ist ein Plan, der fast die ganze Frist braucht oder in dem Autos oder Haushaltsgeraete nicht mehr mitgerechnet wurden. Erst nach vier
    solchen Plaenen hintereinander -> {dauer_s, frist_s, ohne} fuer den Waechter (Hinweis), sonst None. Wirft nie."""
    p = os.path.join(ordner, 'rechenzeit.json')
    try:
        autos = ((E.get('_gem_auto') or {}).get('autos') or {}).values(); ohne = [w for w, x in (('die Autos', any(isinstance(a, dict) and a.get('grund') == GA_KEINE_ZEIT for a in autos)),
                                                                                               ('die Haushaltsgeraete', 'RUECKFALL: Zeit' in str(E.get('_gem_geraete_status'))),
                                                                                               (' und '.join(n for a, n in (('heizung', 'die elektrischen Heizungen'), ('wasser', 'das Warmwasser')) if a in _GEM_GEBER) or 'das Warmwasser', 'RUECKFALL: Zeit' in str((E.get('_gem_fahrplan') or {}).get('status')))) if x]
        try:
            with open(p, encoding='ascii') as fh: L = [bool(x) for x in json.load(fh)['knapp']][-(PLAN_KNAPP_MAL - 1):]
        except (OSError, ValueError, KeyError, TypeError): L = []
        L.append(bool(ohne) or z['bis_hier_s'] >= PLAN_KNAPP_AB * z['frist_s'])
        if schreiben:
            with open(p + '.neu', 'w', encoding='ascii') as fh: json.dump({'knapp': L}, fh)
            os.replace(p + '.neu', p)
        return {'dauer_s': round(z['bis_hier_s']), 'frist_s': round(z['frist_s']), 'ohne': ohne} if len(L) == PLAN_KNAPP_MAL and all(L) else None
    except Exception:   # noqa: BLE001
        return None


def gem_strom(E, out):
    """-> der Plan mit Halten, Netzladen und Lieferung des Zusatzakkus aus einer Rechnung, oder None (dann rechnet der bisherige Weg; out['gemeinsam'] sagt warum). Wirft nie."""
    if not GEMEINSAM:
        return None
    if 'hausakku' in (E.get('dinge_null') or ()):   # ohne Hausakku gibt es nichts gemeinsam zu rechnen, das ist kein Rueckfall
        out['gemeinsam'] = {'status': 'AUS', 'grund': 'kein Hausakku'}; return None
    t0 = time.time()
    try:
        o, g = _gem_rechnen(E, out)
        if o is not None:
            v = pruefe(E, o) + gem_pruefe(o) + pruefe_zeiten(E, o); v0 = pruefe(E, out) + pruefe_zeiten(E, out)   # ZEITEN_PRUEFEN_V1
            if len(v) > len(v0): o, g = None, 'Hausregel: %s' % v[0]
    except Exception as e:   # noqa: BLE001 -- im Zweifel der bisherige Weg
        o, g = None, ('Loeser fehlt: %s' if isinstance(e, ImportError) else 'FEHLER: ' + type(e).__name__ + ': %s') % e
    if o is None:   # grund liest der Mensch auf der Seite, technik die Fehlersuche
        w = next((t_ for a_, t_ in GEM_GRUND if str(g).startswith(a_)), 'die Rechnung meldet einen Fehler')
        a_ = (E.get('vorplan') or {}).get('gemeinsam'); a_ = a_ if isinstance(a_, dict) and a_.get('status') == 'RUECKFALL' and a_.get('grund') == w else {}; st_ = iso(out['jetzt']) if out.get('jetzt') else None   # RECHENPAKET_V1
        out['gemeinsam'] = {'status': 'RUECKFALL', 'grund': w, 'technik': str(g)[:200], 'seit': a_.get('seit') or st_, 'stand': st_, 'zeit_s': round(time.time() - t0, 2)}
        return None
    o['gemeinsam'].update(zeit_s=round(time.time() - t0, 2))
    return o


def _gem_haus(E, out, dazu=None, W=None):
    """-> (Haus fuer basis/gemeinsam.py, was _Gem zum Uebersetzen braucht). dazu: {Schritt: kWh}, was Bausteine (vt_14) dort hoechstens zusaetzlich ziehen -- alle Grenzen, die an der Last
    haengen, bekommen diesen Platz; ohne dazu steht hier Zahl fuer Zahl das Haus der Akkus allein. W: die Reihe hinter dem Plan, wenn sie schon feststeht"""
    R0 = out['R']; pr = [float(x) for x in out['preis']]; q = out['q']; jetzt = out.get('jetzt') or q[0]
    eta = float(E['eta']); kap = kap_plan(E); s0 = kap * float(E['soc_pct']) / 100.0; fl = float(out.get('floor_haus_kwh', out['floor_kwh'])); deckel = float(out['deckel_kwh'])
    pm = P['akku_p_max_kw']; em = P['akku_entlade_max_kw']; zyk = float(P['opt_zyklus_eur_kwh']) * 100.0; ak = E.get('anschluss_kw')
    if ak is not None:
        from basis import anschluss as _an
        ak = _an.plan_kw(ak)
    W = _gem_wochenreihe(E, out, jetzt + dt.timedelta(days=GEM_TAGE)) if W is None else W; K = N + len(W); dts = [DT_H] * N + [w[0] for w in W]
    L = _gem_liefer(E, out, jetzt, W)
    zl = [float((dazu or {}).get(k, 0.0)) for k in range(K)]
    aa = auto_am_akku(E); abw = set(out.get('_akku_wp') or ())
    S = [R0['akku_ein'][i] + R0['export'][i] for i in range(N)]; D = [R0['akku_aus'][i] + R0['netz'][i] for i in range(N)]   # was der Akku laden koennte, was Akku oder Netz tragen
    zuf = [R0['akku_ein'][i] if D[i] > 1e-6 else 0.0 for i in range(N)]   # laedt und gibt er im selben Viertel (die Waermepumpe laeuft nur einen Teil davon), sind es zwei Fluesse: gegeneinander verrechnet ginge die Ladung verloren
    an_netz = [0.0 if aa else min(D[i], R0['auto_netz'][i]) for i in range(N)]                                              # das Auto am Auto-Deckel: immer Netz
    fest = [(R0['wp_an'][i] or R0['wp_el'][i] > 1e-9) and i not in abw for i in range(N)]                                    # hier laeuft die Waermepumpe nach ihrer Regel: der Akku gibt genau, was optimiere() gab
    auto = [R0['auto'][i] > 1e-9 and not aa for i in range(N)]
    B = [R0['akku_aus'][i] if fest[i] else max(0.0, min(D[i] + zl[i] - an_netz[i], em * DT_H)) for i in range(N)]                    # was der Hausakku hoechstens gibt
    muss = [R0['akku_aus'][i] if fest[i] or auto[i] else 0.0 for i in range(N)]
    # ---- Laden aus dem Netz: nur wo es heute schon erlaubt ist und wo ein spaeteres Viertel den Verlust und die Abnutzung traegt
    nl_aus = netzladen_aus(E); p_nl = _nl_max_kw(E); voll = _nl_voll(); nkw = [0.0] * K; prw = pr + [w[3] for w in W]; hoch = -1e9
    netto_w = [w[1] - w[2] for w in W]
    for i in range(K - 1, -1, -1):
        if not nl_aus and hoch * eta - prw[i] - zyk * eta >= GEM_MARGE_CT - 1e-9:
            if i >= N: nkw[i] = p_nl if netto_w[i - N] <= 0 else 0.0
            elif (i in abw or not (R0['wp_an'][i] or R0['wp_el'][i] > 1e-9)) and R0['auto'][i] <= 1e-9 and R0['export'][i] <= 1e-6 and R0['ohm'][i] <= 1e-6:
                nkw[i] = p_nl if ak is None else (0.0 if voll and D[i] + zl[i] + pm * DT_H > ak * DT_H + 1e-9 else max(0.0, min(p_nl, ak - (D[i] + zl[i]) / DT_H)))
        hoch = max(hoch, prw[i])
    ei = out.get('einsp'); einsp = [P['einspeisung_eur'] * 100.0 if ei is None else ei['v'][i] * 100.0 for i in range(N)] + [P['einspeisung_eur'] * 100.0] * len(W)
    mittel = sum(pr) / N; ende = (mittel * eta - zyk) if W else float(E.get('akku_ende_eur', eta * mittel / 100.0)) * 100.0
    tag = []   # was am Schluss noch drin ist, ersetzt hoechstens einen Kauf am letzten Tag: sonst hebt er bei festem Preis auf (Haus ohne Tagesprognose, 10 ct: zwei Tage lang gesperrt)
    for p_, h_ in zip(reversed(prw), reversed(dts)):
        if sum(h for _, h in tag) < 24.0 - 1e-6: tag.append((p_, h_))
    ende = min(ende, sum(p_ * h_ for p_, h_ in tag) / sum(h_ for _, h_ in tag) - zyk)
    Dw = [max(0.0, -x) for x in netto_w]; Sw = [max(0.0, x) for x in netto_w]
    s_ = s0; geht = []   # so hoch kommt der Akku ohne Netz hoechstens: unter seiner Untergrenze gestartet, darf die Rechnung nicht mehr verlangen (die Sonne geht zuerst in alles, was gerade laeuft)
    for i in range(N): s_ = min(max(deckel, s0), s_ + eta * max(zuf[i], min(pm * DT_H, max(0.0, S[i] - D[i] - zl[i])))) - muss[i]; geht.append(s_)
    unten = [min(fl, R0['soc'][i], geht[i]) - 1e-4 for i in range(N)]
    akku = dict(name='hausakku', jetzt_kwh=s0, min_weich=False, min_kwh=unten + unten[-1:] * len(W), max_kwh=max(deckel - 0.02, s0) + 1e-4, laden_kw=pm,
                entladen_kw=[b / DT_H for b in B] + [min(em, (d + z_) / w[0]) for d, w, z_ in zip(Dw, W, zl[N:])], entladen_min_kwh=muss + [0.0] * len(W), eta_laden=eta, eta_entladen=1.0, verschleiss_ct=zyk, warten_ct_h=GEM_WARTEN_CT_H, ende_ct=ende)
    if max(zuf) > 0: akku['zufluss_kwh'] = [eta * z_ for z_ in zuf] + [0.0] * len(W)
    wert = mittel - zyk - einsp[0] / eta   # was eine kWh im Akku mehr wert ist als dieselbe Sonne eingespeist
    if GEM_RISIKO and wert > 0: akku['ueberlauf'] = [dict(k=k, streuung_kwh=eta * s, ct=GEM_RISIKO * wert) for k, s in _gem_sonne(E, out, W, max(deckel, s0) - fl, eta)]
    if max(nkw) > 0: akku['netz'] = dict(max_kw=nkw, min_kwh=NETZLADEN_MIN_KWH, beginn_ct=GEM_BEGINN_CT, marge_ct=GEM_MARGE_CT, frueh_ct_h=GEM_FRUEH_CT_H, laeuft=_nl_laeuft(E, out), fein=N)
    else: akku['netzladen'] = False
    U = [[0.0 if fest[i] or not l['da'][i] else _gem_u(l, D[i] + zl[i] - an_netz[i], R0['haushalt'][i] + zl[i]) for i in range(N)] + [min(d + zl[N + i], l['pm'] / 1000.0 * w[0]) if l['an'] and l['da'][N + i] else 0.0 for i, (d, w) in enumerate(zip(Dw, W))] for l in L]
    sp = [akku] + [dict(name=l['id'], jetzt_kwh=l['jetzt'], min_weich=False, min_kwh=l['lo'], max_kwh=l['kap'], reserve_kwh=l['hoch'], fein=0, laden_kw=0.0, entladen_kw=[u / d for u, d in zip(U[j], dts)], eta_laden=1.0, eta_entladen=1.0,
                        zufluss_kwh=l['zu'], verlust_kwh=l['verl'], warten_ct_h=GEM_WARTEN_ZUSATZ_CT_H, netzladen=False, ende_ct=min(prw) if L else 0.0) for j, l in enumerate(L)]
    haus = dict(dt_h=dts, strom=dict(preis_ct=prw, einspeisung_ct=einsp, pv_kwh=[s_ - z_ for s_, z_ in zip(S, zuf)] + Sw, last_kwh=D + Dw, netz_max_kw=[(d + zl[i] + nkw[i] * dts[i]) / dts[i] + 1e-6 if d + zl[i] + nkw[i] > 0 else 0.0 for i, d in enumerate(D + Dw)],
                                     netz_min_kwh=an_netz + [0.0] * len(W)), stromspeicher=sp)
    if ei is not None and ei['gq'] != float('inf'): haus['strom']['einspeise_max_kw'] = ei['gq'] / DT_H
    return haus, dict(voll={u['k'] for u in akku.get('ueberlauf') or ()}, S=S, D=D, B=B, an_netz=an_netz, fest=fest, auto=auto, U=U, L=L, s0=s0, fl=fl, eta=eta, deckel=deckel, pr=pr, prw=prw, pm=pm, em=em, nl_aus=nl_aus, tage=round(sum(dts) / 24.0, 1))


def _gem_rechnen(E, out):
    kern = _gem_kern(); haus, d = _gem_haus(E, out)
    r = kern.loese(haus, zeit_s=max(1.0, gem_rest(E, GEM_ZEIT_S, 3.0)), luecke_ct=GEM_LUECKE_CT, luecke=1e-4)
    if r['status'] != 'OK':
        return None, r['status']
    if E.get('anschluss_last_kw') is not None: r, d['unter'] = _gem_anschluss(E, haus, r, kern)
    return _Gem(E, out, r, d).plan(), None


def _gem_anschluss(E, haus, r, kern, danach=3.0, luecke=1e-4):
    """ANSCHLUSS_AKKU_V1 (Fund 24.12., Paket 52): ist eine Grenze am Hausanschluss eingetragen, hilft der Akku dort, wo das Haus sonst mehr zoege; ein Geraet, das vt_14 im Vertrauen darauf gelegt hat,
    stand sonst ohne ihn da. Mehr als die Grenze bleibt nur, was auch beide Akkus nicht tragen koennen. -> (Loesung, {Viertel: so viel kWh darf dort hoechstens aus dem Netz kommen})"""
    from basis import anschluss as _an
    g = _an.plan_kw(E['anschluss_last_kw']); K = len(haus['dt_h']); s = haus['strom']; zuviel = lambda o: sum(max(0.0, x - g * DT_H) for x in o['netz'][:N])
    rechne = lambda s_: kern.loese(dict(haus, strom=s_), zeit_s=max(1.0, gem_rest(E, GEM_ZEIT_S, danach)), luecke_ct=GEM_LUECKE_CT, luecke=luecke)
    if zuviel(r) > 1e-3:   # erst: wie wenig geht es ueberhaupt? Danach ist das eine Grenze und kein Preis, sonst stuende er in jeder Begruendung
        w = rechne(dict(s, netz_weich_kw=[g] * N + [None] * (K - N), netz_weich_ct=GEM_GRENZE_CT))
        if w['status'] == 'OK' and zuviel(w) < zuviel(r) - 1e-3:
            w = rechne(dict(s, netz_max_kw=[min(m, max(g, w['netz'][k] / DT_H) + 1e-5) if k < N else m for k, m in enumerate(s['netz_max_kw'])]))
            if w['status'] == 'OK': r = w
    m = r['rechner'].m; u = {}
    for k, j in enumerate(r['rechner'].g['imp'][:N]):   # auch das Glaetten danach bleibt darunter
        u[k] = max(g * DT_H, r['netz'][k]) + 1e-5
        if u[k] < m.hi[j]: r['rechner'].grenze(j, m.lo[j], u[k])
    return r, u


class _Gem:
    """aus der Loesung den Plan machen: Wechsel sparen, vorwaerts rechnen wie die Geraete, begruenden"""

    def __init__(self, E, out, r, d):
        self.E, self.out, self.r, self.d = E, out, r['rechner'], d; self.x = r['x']; self.ct = r['ct']; self.info = r; self.h = self.r.g['stromspeicher'][0]; self.zus = self.r.g['stromspeicher'][1:]; self.n = 0; self.ende = time.time() + gem_rest(E, GEM_NACH_S); self.pin = (); self.lose = False; self.knapp = r.get('fertig') == 'Time limit reached'; self.rest = GEM_RUHE_CT   # so viel darf alles Glaetten zusammen kosten, nicht jeder Schritt
        self.r.fest(self.x); self.lo0, self.hi0 = list(self.r.m.lo), list(self.r.m.hi)
        self._nachrechnen(self.r.rechne())

    def _nachrechnen(self, o):
        if o['status'] != 'OK': return False
        self.x, self.ct = o['x'], o['ct']; return True

    def zustand(self, x):
        """je Viertel: 'laden' | 'halten' | 'frei' | None (gleichgueltig: nichts zu tragen, Akku leer oder die Waermepumpe laeuft nach ihrer Regel)"""
        d = self.d; o = []
        for i in range(N):
            zus = sum(x[z['ent'][i]] for z in self.zus); b = d['B'][i] - zus; e = x[self.h['ent'][i]]; st = x[self.h['soc'][i]]
            if self.h['nl'] and x[self.h['nl'][i]] >= NETZLADEN_MIN_KWH - 1e-6: o.append('laden')
            elif d['fest'][i] or d['auto'][i] or b <= 1e-6 or (b - e > 1e-6 and st <= d['fl'] + 1e-3): o.append(None)
            else: o.append('halten' if b - e > GEM_TOTBAND_KWH else 'frei')
        return o

    def versuch(self, grenzen):
        """dieselbe Aufgabe mit anderen Grenzen {Spalte: (lo, hi)} -> Loesung oder None; die Grenzen kommen danach zurueck"""
        if time.time() > self.ende: self.knapp = True; return None
        alt = {j: (self.r.m.lo[j], self.r.m.hi[j]) for j in grenzen}; self.n += 1
        try:
            for j, (lo, hi) in grenzen.items(): self.r.grenze(j, lo, hi)
            o = self.r.rechne(); return o if o['status'] == 'OK' else None
        finally:
            for j, (lo, hi) in alt.items(): self.r.grenze(j, lo, hi)

    def statt(self, g):
        """was es mehr kostet (ct), wenn jetzt g gilt; nur fuer die Begruendung, danach rechnet niemand mehr. Passt es nicht zu den geglaetteten Vierteln danach, vergleicht er zwei Plaene ohne Glaetten"""
        o = None if self.lose else self.versuch(g); ct = self.ct
        if o is None:
            self.lose = True   # ab hier gilt das Glaetten fuer keinen Speicher mehr
            for j, (lo, hi) in enumerate(zip(self.lo0, self.hi0)):
                if self.r.m.lo[j] != lo or self.r.m.hi[j] != hi: self.r.grenze(j, lo, hi)
            o = self.versuch(g); a = self.versuch({j: (self.x[j] - 1e-6, self.x[j] + 1e-6) for j in g}) if o else None; ct = a['ct'] if a else None
        return None if o is None or ct is None else round(max(0.0, o['ct'] - ct), 2)

    def zwang(self, ks, wort):
        """Grenzen, die in den Vierteln ks 'halten' oder 'frei' erzwingen; frei heisst: er traegt, was der Zusatzakku dort nicht gibt, solange etwas darin ist (nicht: was der hoechstens
        geben koennte -- damit galt neben einer Delta 2 jedes Viertel als frei, und das Glaetten tat nichts)"""
        if wort == 'halten': return {self.h['ent'][k]: (0.0, 0.0) for k in ks}
        g = {}; d = self.d; x = self.x; s = x[self.h['soc'][ks[0] - 1]] if ks[0] else d['s0']
        for k in range(ks[0], ks[-1] + 1):
            j = self.h['ent'][k]; s += d['eta'] * x[self.h['lad'][k]]; a = x[j]
            if k in ks: a = min(max(0.0, d['B'][k] - sum(x[z['ent'][k]] for z in self.zus)), max(0.0, s - d['fl'])); g[j] = (max(0.0, a - 1e-6), self.r.m.hi[j])
            s -= a
        return g

    def umkehr(self, x):
        """um wie viel ct je kWh haelt er hoechstens teurer, als er davor schon hergegeben hat (seit der Akku zuletzt voll wurde oder werden konnte)? Im besten Plan gibt es das nicht: dieselbe kWh brachte spaeter mehr"""
        d = self.d; h = self.h; frei = math.inf; o = 0.0
        for k, w in enumerate(self.zustand(x)):
            if k - 1 in d['voll'] or (x[h['lad'][k]] + (x[h['nl'][k]] if h['nl'] else 0.0) > 1e-3 and x[h['soc'][k]] >= d['deckel'] - 0.05): frei = math.inf   # voll, oder die Sonne macht ihn vielleicht voll (GEM_RISIKO)
            if w == 'halten': o = max(o, d['pr'][k] - frei)
            if x[h['ent'][k]] > GEM_TOTBAND_KWH and not d['fest'][k] and not d['auto'][k]: frei = min(frei, d['pr'][k])
        return o

    def verkehrt(self, x):
        """GEM_UMKEHR_V1 (Betreiber 24.12., Paket 50 vorab 14:37): kein Schritt des Glaettens macht billige Viertel frei und haelt dafuer spaetere, die ueber GEM_HALTEN_CT teurer sind"""
        return self.umkehr(x) > max(self.umkehr(self.x), GEM_HALTEN_CT) + 1e-6

    def nimm(self, g, zu=0.0, ruhiger=False, jetzt=False):
        """die Grenzen g gelten ab jetzt, wenn der ganze Plan dadurch hoechstens um zu (ct) und den Rest des Ruhe-Betrags teurer wird; ruhiger: und nur, wenn er danach seltener wechselt;
        jetzt: es geht um das laufende Viertel, dafuer hoechstens GEM_JETZT_CT"""
        g = {j: b for j, b in g.items() if j not in self.pin}; o = self.versuch(g) if g else None; mehr = 0.0 if o is None else max(0.0, o['ct'] - self.ct - zu)
        if o is None or mehr > (min(self.rest, GEM_JETZT_CT) if jetzt else self.rest) or (ruhiger and len(self.laeufe(o['x'])) >= len(self.laeufe(self.x))) or self.verkehrt(o['x']): return False
        self.rest -= mehr
        for j, (lo, hi) in g.items(): self.r.grenze(j, lo, hi)
        self.x, self.ct = o['x'], o['ct']; return True

    def laeufe(self, x=None):
        """die Strecken gleicher Entscheidung im Plan -> [[wort, [Viertel]]]; die erste ist das, was er gerade tut (ohne Viertel, wenn der Plan jetzt wechselt)"""
        vor = 'laden' if _nl_laeuft(self.E, self.out) else ('halten' if _glatt_ist(self.E, self.out) is not None else 'frei'); lauf = [[vor, []]]
        for i, w in enumerate(self.zustand(self.x if x is None else x)):
            if w is None: continue
            if lauf[-1][0] == w: lauf[-1][1].append(i)
            else: lauf.append([w, [i]])
        return lauf

    def ab_ein_cent(self):
        """SPREAD_1CT_V1: aufgehoben wird nur, was spaeter wenigstens GEM_HALTEN_CT je kWh mehr einbringt (was der Ruhe-Betrag nicht deckt). Haelt er schon, entscheidet ruhe()"""
        nein = set()
        for _ in range(GEM_RUNDEN):
            ks = next((ks for w, ks in self.laeufe()[1:] if w == 'halten' and tuple(ks) not in nein), None)
            if ks is None: break
            nein.add(tuple(ks)); g = self.zwang(ks, 'frei')
            self.nimm(g, GEM_HALTEN_CT * sum(max(0.0, lo - self.x[j]) for j, (lo, _) in g.items()), jetzt=ks[0] == 0)   # je kWh, die dann hier hinausgeht

    def ruhe(self):
        """HALTEN_GLATT_V1 in der gemeinsamen Rechnung: der Akku bleibt jetzt bei dem, was er tut, und eine kurze Luecke im Halten wird geschlossen, solange der ganze Plan
        durch alles Glaetten zusammen hoechstens GEM_RUHE_CT teurer wird (die ganze Strecke bis zum naechsten Wechsel, nicht nur dieses Viertel)"""
        self.bleiben(); nein = set()
        for _ in range(GEM_RUNDEN):
            L = self.laeufe(); k = min(((len(ks), n) for n, (w, ks) in enumerate(L) if w == 'frei' and 0 < n < len(L) - 1 and L[n - 1][0] == L[n + 1][0] == 'halten' and len(ks) <= GEM_LUECKE_VIERTEL and tuple(ks) not in nein), default=None)
            if k is None: break
            ks = L[k[1]][1]; nein.add(tuple(ks)); self.nimm(self.zwang(ks, 'halten'), ruhiger=True, jetzt=ks[0] == 0)   # was hier nicht mehr herausdarf, darf nicht nur an anderer Stelle eine Luecke reissen

    def bleiben(self):
        """was er gerade tut, tut er weiter, wenn das hoechstens GEM_JETZT_CT kostet"""
        L = self.laeufe()
        if len(L) > 1 and not L[0][1] and 'laden' not in (L[0][0], L[1][0]): self.nimm(self.zwang(L[1][1], L[0][0]), jetzt=True)

    def ganz_frei(self):
        """im laufenden Viertel nicht halb halten: fuer einen Rest unter GEM_TEIL_CT gibt er lieber ganz frei"""
        if self.zustand(self.x)[0] != 'halten' or self.x[self.h['ent'][0]] <= 1e-3: return
        self.rest = 0.0; self.nimm(self.zwang([0], 'frei'), GEM_TEIL_CT)

    def bloecke_gleich(self):
        """NETZLADEN_GLATT_V1: ein zusammenhaengender Block laedt mit gleicher Leistung, wenn das hoechstens einen Wechsel kostet; laedt der Steller nur mit voller Leistung (evcc), bleibt es dabei"""
        if not self.h['nl'] or _nl_voll(): return
        nl = [self.x[j] for j in self.h['nl'][:N]]; ruhig = LADEN_RUHIG and self.weiter_laden(nl)
        for a, b in _nl_laeufe(nl):
            t = sum(nl[a:b + 1]) / (b - a + 1)
            if ruhig and a == 0: continue
            if b == a or max(nl[a:b + 1]) - min(nl[a:b + 1]) < 1e-3: continue
            self.nimm({self.h['nl'][i]: (0.0, min(self.r.m.hi[self.h['nl'][i]], t + 1e-6)) for i in range(a, b + 1)}, jetzt=a == 0 and not LADEN_RUHIG)   # LADEN_RUHIG_V1: das ist der Preis des ganzen Blocks, nicht des laufenden Viertels (das begrenzt zu_teuer); mit dem kleinen Betrag wurde aus dem gleichmaessig geplanten Block nach dem Start ein Wechsel zwischen voller und kleinster Leistung

    def weiter_laden(self, nl):
        """LADEN_RUHIG_V1: laedt der Akku gerade aus dem Netz, behaelt er seine Leistung; was sich an der Menge aendert, aendert das Ende des Blocks und nicht die Leistung. Nur wenn der ganze Plan dadurch
        hoechstens um den Ruhe-Betrag teurer wird; zu viel fuer das laufende Viertel nimmt zu_teuer zurueck. Die Grenze am Hausanschluss steht in der Obergrenze jedes Viertels und geht vor -> bool"""
        ist = _nl_ist_kw(self.E, self.out); L = _nl_laeufe(nl); H = self.h
        if ist is None or not L or L[0][0] != 0: return False
        b = L[0][1]; rest = sum(nl[:b + 1]); w = []
        for i in range(N):   # so viel laedt er je Viertel mit seiner Leistung neben der Sonne, auch ueber das geplante Ende hinaus, solange er dort darf
            if i > b and sum(w) >= rest - 1e-6: break
            x = min(self.r.m.hi[H['nl'][i]], ist * DT_H - max(0.0, self.x[H['lad'][i]] - nl[i]))
            if x < NETZLADEN_MIN_KWH - 1e-6: break
            w.append(x)
        m = next((i for i in range(len(w)) if sum(w[:i + 1]) >= rest - 1e-6), None)   # im Viertel m ist er fertig
        if m is None: return False   # mit dieser Leistung geht es nicht auf
        frei = m if rest - sum(w[:m]) >= NETZLADEN_MIN_KWH else m - 1   # ein Rest unter der kleinsten Ladung: die letzten zwei Viertel teilen ihn sich
        if frei <= 0: return self.nimm({H['nl'][0]: (w[0] - 1e-6, w[0] + 1e-6), H['z'][0]: (1.0, 1.0)}, jetzt=True)   # das letzte Viertel: auch dafuer wird die Leistung nicht noch einmal umgestellt, wenn das fast nichts kostet
        g = {H['nl'][i]: (w[i] - 1e-6, w[i] + 1e-6) if i < frei else (0.0, w[i] + 1e-6) if i <= m else (0.0, 0.0) for i in range(max(m, b) + 1)}
        g.update({H['z'][i]: (1.0, 1.0) if i <= m else (0.0, 0.0) for i in range(max(m, b) + 1)})
        return self.nimm(g)

    def brocken(self):
        """einzelne Viertel, fuer die der Zusatzakku nur wegen eines Rests umschalten wuerde, fallen weg oder haengen sich an eine andere Lieferung; was gerade laeuft, darf auslaufen"""
        rest = GEM_LIEFER_CT
        for l, z in zip(self.d['L'], self.zus):
            nein = set()
            for _ in range(GEM_RUNDEN):
                L = [[-1]] if l['vor'] else []   # er liefert gerade
                for i in range(N):
                    if self.x[z['ent'][i]] < 1e-3: continue
                    if L and L[-1][-1] == i - 1: L[-1].append(i)
                    else: L.append([i])
                m = next((m for m, a in enumerate(L) if a[0] >= 0 and a[0] not in nein and sum(self.x[z['ent'][i]] for i in a) < GEM_LIEFER_KWH - 1e-6), None)
                if m is None: break
                ks = L[m]; w = len(ks) + 1; nein.add(ks[0]); von = L[m - 1][-1] + w if m else 0; bis = L[m + 1][0] - w if m + 1 < len(L) else N   # nur neben der vorigen und der naechsten Lieferung ist noch Platz
                g = {z['ent'][i]: (0.0, 0.0) for i in set(range(max(0, von), bis)) | set(ks)}; o = self.versuch(g)
                if o is None or o['ct'] - self.ct > rest: continue
                rest -= max(0.0, o['ct'] - self.ct)
                for a in g: self.r.grenze(a, 0.0, 0.0)
                self.x, self.ct = o['x'], o['ct']

    def glaetten(self):
        """GEM_JETZT_V1 (Gesamtpruefung 24.12.): alle Schritte nacheinander. Fuer das, was der Akku JETZT tut, duerfen sie zusammen hoechstens GEM_JETZT_CT + GEM_TEIL_CT kosten, gemessen am besten Plan.
        Einzeln sieht das keiner: jeder Schritt verschiebt das Halten ein Viertel weiter nach hinten und bleibt unter seinem Betrag, zusammen gab der Akku bei 36 ct frei und hielt bei 41 (4 von 43 fremden
        Haeusern, bis 1,4 ct). Kostet es mehr, gilt fuer das laufende Viertel der beste Plan, und geglaettet wird nur danach."""
        m = self.r.m; lo, hi = list(m.lo), list(m.hi); x0, ct0, rest0 = self.x, self.ct, self.rest; jetzt = [self.h['ent'][0]] + ([self.h['nl'][0]] if self.h['nl'] else [])
        def stand(): return self.x, self.ct, list(m.lo), list(m.hi)
        def zurueck(x, ct, a, b):
            self.x, self.ct = x, ct
            for k in range(len(a)):
                if m.lo[k] != a[k] or m.hi[k] != b[k]: self.r.grenze(k, a[k], b[k])
        def zu_teuer():   # der beste Plan mit genau dieser Entscheidung fuer jetzt gegen den besten Plan; hat weiter_laden() das Ende der Ladung verschoben, gilt das mit (sonst fehlte die Menge, die nun spaeter kommt)
            if all(abs(self.x[k] - x0[k]) <= 1e-6 for k in jetzt): return False
            nun = stand(); g = {k: (max(lo[k], self.x[k] - 1e-6), min(hi[k], self.x[k] + 1e-6)) for k in jetzt}; g.update({k: (m.lo[k], m.hi[k]) for k in (self.h['z'] or ()) if (m.lo[k], m.hi[k]) != (lo[k], hi[k])}); zurueck(x0, ct0, lo, hi); o = self.versuch(g); zurueck(*nun)
            return o is not None and o['ct'] - ct0 > GEM_JETZT_CT + GEM_TEIL_CT
        def schritte(): self.brocken(); self.bloecke_gleich(); self.ab_ein_cent(); self.ruhe()
        schritte(); self.ganz_frei()
        if not zu_teuer(): return
        zurueck(x0, ct0, lo, hi); self.rest = rest0; self.bleiben(); self.pin = tuple(jetzt)
        for k in jetzt: self.r.grenze(k, max(lo[k], self.x[k] - 1e-6), min(hi[k], self.x[k] + 1e-6))
        schritte(); nun = stand(); self.pin = (); self.ganz_frei()
        if zu_teuer(): zurueck(*nun)

    def plan(self):
        E, out, d = self.E, self.out, self.d; self.glaetten(); knapp = self.knapp; x = self.x; Z = self.zustand(x); R0 = out['R']; R = {k: (list(v) if isinstance(v, list) else v) for k, v in R0.items()}
        kann = _ab_akku_kann(); stufen = kann is None or 'entladen_grenze' in kann; eta = d['eta']; s = d['s0']; gr = []; liste = []; kwh = 0.0; zus_r = [0.0] * N; lief = {l['id']: {} for l in d['L']}; nlr = [0.0] * N; s2 = [l['jetzt'] for l in d['L']]
        for i in range(N):   # vorwaerts, so wie die Geraete es tun
            nl = x[self.h['nl'][i]] if Z[i] == 'laden' else 0.0; ent2 = 0.0
            for n, (l, z) in enumerate(zip(d['L'], self.zus)):
                s2[n] = min(l['kap'], max(0.0, s2[n] - l['verl'][i] + l['zu'][i])); y = min(x[z['ent'][i]], s2[n] - l['hoch'])   # nie unter die Reserve
                y = _gem_u(l, y + 1e-6, d['D'][i]) if y > 1e-6 else 0.0; s2[n] -= y   # das Geraet kennt nur seine Stufen; was darunter faellt, bleibt im Speicher
                if y >= 1e-3: lief[l['id']][i] = y; ent2 += y
            sonne = min(R0['akku_ein'][i], max(0.0, (d['deckel'] - s) / eta) if s < d['deckel'] else 0.0); platz = max(0.0, (d['deckel'] - s) / eta - sonne)
            nl = min(nl, max(0.0, d['pm'] * DT_H - sonne), platz) if nl > 0 else 0.0
            if 0 < nl < NETZLADEN_MIN_KWH - 1e-6: nl = 0.0
            if d['fest'][i]: a = R0['akku_aus'][i]; w = None
            else:
                kannst = max(0.0, min(d['B'][i], d['D'][i] - d['an_netz'][i] - ent2, s + sonne * eta - min(d['fl'], R0['soc'][i]))); w = None
                if nl > 0: a = 0.0
                elif Z[i] in ('halten', 'laden'):   # passt der letzte Rest des Netzladens nicht mehr hinein, haelt er; frei gaebe er zum billigsten Preis der Nacht wieder her
                    a = min(kannst, x[self.h['ent'][i]])
                    if a < GEM_TOTBAND_KWH: a = 0.0   # ein paar Watt durchlassen ist keine Entscheidung
                    if not stufen: a = kannst if a > 0.5 * kannst or d['D'][i] - ent2 > d.get('unter', {}).get(i, math.inf) + 1e-3 else 0.0   # halb kann er nicht: unter der Grenze am Hausanschluss dann ganz
                    if kannst - a > 1e-6: w = a / DT_H * 1000.0
                else: a = kannst
            s = s + (sonne + nl) * eta - a
            R['akku_aus'][i] = a; R['akku_ein'][i] = sonne + nl; R['export'][i] = R0['export'][i] + (R0['akku_ein'][i] - sonne); R['netz'][i] = max(0.0, d['D'][i] - a - ent2) + nl; R['soc'][i] = s; nlr[i] = nl; zus_r[i] = ent2
            gr.append(w)
            if w is not None: liste.append([iso(out['q'][i]), int(round(w))]); kwh += max(0.0, d['D'][i] - ent2 - a - R0['netz'][i])
        R['netzladen'] = nlr; R['zusatzakku'] = zus_r
        o = dict(out, R=R, _soc_ohne_nl=[s_ if a_ <= 1e-9 else math.inf for s_, a_ in zip(R0['soc'], R0['akku_aus'])])
        if auto_am_akku(E): auto_teile(o)
        if '_akku_wp' in out: _wp_teile(o)
        o['halten'] = {'status': 'OK', 'viertel': len(liste), 'kwh': round(kwh, 2), 'erstes': liste[0][0] if liste else None, 'liste': liste}
        nz = [i for i in range(N) if nlr[i] >= NETZLADEN_MIN_KWH - 1e-6]
        o['netzladen'] = {'status': d['nl_aus'], 'kwh': 0.0, 'eur': 0.0, 'viertel': 0, 'erstes': None} if d['nl_aus'] else {'status': 'OK', 'kwh': round(sum(nlr), 2), 'eur': round(self._wert_netzladen() / 100.0, 2) if nz else 0.0, 'viertel': len(nz), 'erstes': iso(out['q'][nz[0]]) if nz else None}
        o['_gem'] = [self._grund(R, gr[k], k) for k in range(N)]
        o['_gem_bahn'] = {l['id']: {k: l[k] for k in ('jetzt', 'kap', 'hoch', 'zu', 'verl')} for l in d['L']}; o['_gem_liefer'] = lief; o['_gem_liefer_bis'] = {l['id']: l['bis'] for l in d['L']}
        o['gemeinsam'] = {'status': 'OK', 'grund': None, 'stand': iso(out.get('jetzt') or out['q'][0]), 'tage': d['tage'], 'offen_ct': round(self.info['offen_ct'], 2), 'geraete': self._warum(R, gr, lief)}
        if knapp:   # die Zeit war um, bevor der Plan fertig war (nicht erst bei der Begruendung danach): er gilt, ist aber nicht der beste oder nicht geglaettet. Der Systemcheck meldet es, wenn es einen Tag lang so bleibt
            a_ = ((E.get('vorplan') or {}).get('gemeinsam') or {}).get('knapp_seit'); o['gemeinsam']['knapp_seit'] = a_ if isinstance(a_, str) else o['gemeinsam']['stand']
        return o

    def _wert_netzladen(self):
        """was der Plan ohne jede Netzladung mehr kosten wuerde (ct)"""
        o = self.versuch({j: (0.0, 0.0) for j in self.h['nl'] + self.h['z'] if self.r.m.hi[j] > 0})
        return 0.0 if o is None else max(0.0, o['ct'] - self.ct)

    def _spaeter(self, R, k):
        """wofuer in Viertel k gehalten oder geladen wird: das erste spaetere Viertel, in dem der Akku wenigstens 1 ct teurer abgibt (sonst das teuerste), bis er das naechste Mal voll ist
        -> (Viertel | None, Preis ct | None, Viertel, in dem er voll ist, oder N)"""
        d = self.d; e = next((i for i in range(k + 1, N) if R['soc'][i] >= d['deckel'] - 0.05 and R['akku_ein'][i] > 0), N)
        z = [i for i in range(k + 1, e) if R['akku_aus'][i] > 0.01 and d['pr'][i] > d['pr'][k]]
        if not z: return None, None, e
        m = next((i for i in z if d['pr'][i] >= d['pr'][k] + GEM_HALTEN_CT), max(z, key=lambda i: d['pr'][i])); return m, d['pr'][m], e

    def _grund(self, R, w, k):
        """(Grenze W | None, Grund) in den Worten, die klartext() kennt"""
        d = self.d
        if R['netzladen'][k] > 0: return None, 'frei: Netzladung'
        if d['fest'][k]: return (0.0, 'GRENZE 0 W: Pflicht-Lauf aus dem Netz (Holz aus)') if k in set(self.out.get('pflicht') or ()) and R['wp_el'][k] > 1e-9 else (None, 'frei: die WP laeuft im Plan (kein Halten)')
        if d['auto'][k]: return None, 'frei: das Auto laedt im Plan (Auto-Deckel)'
        if w is not None:
            i, p, e = self._spaeter(R, k); v = max(0.0, d['D'][k] - d['an_netz'][k] - R['akku_aus'][k]); p = d['pr'][k] if p is None else p
            return w, 'GRENZE %.0f W: %.2f kWh fuer spaetere Viertel (+%.1f ct/kWh, %.2f EUR, %s)' % (w, v, p - d['pr'][k], (p - d['pr'][k]) * v / 100.0, 'bis voll %s' % self.out['q'][e].strftime('%H:%M') if e < N else 'Akku im Plan nicht voll')
        if R['akku_aus'][k] > 1e-9: return None, 'frei: Vorrat deckt dieses Viertel (%.2f von %.2f kWh, gemeinsam gerechnet)' % (R['akku_aus'][k], d['D'][k])
        return None, 'frei: kein Defizit in diesem Viertel' if d['D'][k] <= 1e-9 else 'frei: der Akku gibt hier ohnehin nichts ab (Vorrat leer)'

    def _warum(self, R, gr, lief):
        """je Speicher: was er jetzt tut, bis wann, warum, und was die naechstbeste Entscheidung in diesem Viertel mehr kosten wuerde (ct)"""
        d = self.d; q = self.out['q']; pr = d['pr']; g = {}
        wort = lambda i: 'laden' if R['netzladen'][i] > 0 else ('halten' if gr[i] is not None else 'frei')
        ende = lambda gleich: next((i for i in range(1, N) if not gleich(i) and (i + 1 >= N or not gleich(i + 1))), None)   # ein einzelnes Viertel dazwischen beendet nichts, auch das Diagramm zeigt es nicht
        w0 = wort(0); e = ende(lambda i: wort(i) == w0 or (wort(i) == 'frei' and R['akku_aus'][i] <= 1e-6)); sp, p, vo = self._spaeter(R, 0); sonst = None
        if w0 == 'halten': weil = {'art': 'spaeter_teurer' if sp is not None else None, 'um': iso(q[sp]) if sp is not None else None, 'ct_jetzt': round(pr[0], 1), 'ct_dann': None if p is None else round(p, 1)}; zw = {j: (lo, self.hi0[j]) for j, (lo, _) in self.zwang([0], 'frei').items()}   # die Obergrenze der Aufgabe, nicht die vom Glaetten
        elif w0 == 'laden': weil = {'art': 'jetzt_billig', 'um': iso(q[sp]) if sp is not None else None, 'ct_jetzt': round(pr[0], 1), 'ct_dann': None if p is None else round(p, 1)}; zw = {j: (0.0, 0.0) for j in (self.h['nl'][0], self.h['z'][0])}
        else:
            leer = R['soc'][0] <= d['fl'] + 0.05; vollj = R['soc'][0] >= d['deckel'] - 0.05
            fehlt = [i for i in range(1, vo) if d['D'][i] - d['an_netz'][i] > 0.01 and R['netz'][i] - R['netzladen'][i] - d['an_netz'][i] > 0.01]   # hier fehlt spaeter Vorrat
            nn = next((i for i in fehlt if pr[i] <= pr[0]), None); nt = next((i for i in fehlt if pr[i] > pr[0]), None)   # zu einem kleineren Preis | zu einem hoeheren: aufheben brachte weniger als 1 ct oder die Sonne koennte ihn vorher fuellen
            zw = None
            if R['akku_aus'][0] > 1e-6:
                if nn is None and nt is not None: weil = {'art': 'platz_fuer_sonne' if GEM_RISIKO and sum(R['akku_ein'][1:nt]) > 0.01 else None}
                else: weil = {'art': 'vorrat_reicht', 'um': iso(q[vo]) if vo < N else None, 'ct_jetzt': round(pr[0], 1), 'ct_dann': None} if nn is None else {'art': 'jetzt_teuer', 'um': iso(q[nn]), 'ct_jetzt': round(pr[0], 1), 'ct_dann': round(pr[nn], 1)}
                if not (d['fest'][0] or d['auto'][0]): zw = self.zwang([0], 'halten')
                if zw and d['D'][0] - sum(li_.get(0, 0.0) for li_ in lief.values()) > d.get('unter', {}).get(0, math.inf) + 1e-3: weil = {'art': 'anschluss'}; zw = None   # hier darf er gar nicht halten
            elif leer: weil = {'art': 'leer'}
            elif vollj: weil = {'art': 'voll'}
            else: weil = {'art': 'platz_fuer_sonne' if R['akku_ein'][0] > 0 else 'nichts_noetig'}
        if zw:
            sonst = self.statt(zw)
        kw = R['netzladen'][0] / DT_H if w0 == 'laden' else R['akku_aus'][0] / DT_H
        g['hausakku'] = {'jetzt': w0, 'kw': round(kw, 2), 'bis': iso(q[e]) if e is not None else None, 'weil': weil, 'sonst_ct': sonst}
        for l, z in zip(d['L'], self.zus):
            li = lief[l['id']]; an = 0 in li; e = ende(lambda i: (i in li) == an); nach = sorted(li); sonst = None
            if an: weil = {'art': 'jetzt_teuer', 'um': None, 'ct_jetzt': round(pr[0], 1), 'ct_dann': None}; sonst = self.statt({z['ent'][0]: (0.0, 0.0)})
            else:
                weil = {'art': 'reserve'} if l['frei'] <= 1e-3 else ({'art': 'spaeter_teurer', 'um': iso(q[nach[0]]), 'ct_jetzt': round(pr[0], 1), 'ct_dann': round(pr[nach[0]], 1)} if nach else {'art': 'nichts_noetig'})
                if l['frei'] > 1e-3 and self.hi0[z['ent'][0]] > 1e-6: sonst = self.statt({z['ent'][0]: (self.hi0[z['ent'][0]],) * 2, **({z['ab'][0]: (1.0, 1.0)} if z['ab'][0] is not None else {})})
            g['zusatzakku' if len(d['L']) == 1 else l['id']] = {'jetzt': 'liefern' if an else 'halten', 'kw': round(li.get(0, 0.0) / DT_H, 2), 'bis': iso(q[e]) if e is not None else None, 'weil': weil, 'sonst_ct': sonst}
        return g


def gem_lieferung(out, did, frei):
    """fuer z5_delta2 (vt_03): die Viertel dieses Speichers aus der gemeinsamen Rechnung -> {Viertel: kWh} | None (nicht gemeinsam gerechnet). Der Manager rechnet mit dem, was jetzt im Speicher ist:
    nur bis zur naechsten eigenen Sonne und so weit, wie das Freie reicht; was sie bringt, steht in liefer_viertel."""
    alle = (out.get('_gem_liefer') or {}).get(str(did))
    if alle is None: return None
    o = {}; s = 0.0; bis = (out.get('_gem_liefer_bis') or {}).get(str(did), N)
    for i in sorted(alle):
        if i >= max(1, bis) or s + alle[i] > frei + 1e-3: break   # das laufende Viertel zaehlt immer, auch wenn seine Sonne gerade scheint
        o[i] = alle[i]; s += alle[i]
    return o
