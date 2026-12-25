# ---------------- V91 (04.11.2026, Betreiber 03.11. abends 'B bitte'): STERNE_V1 -- frei ohne Netz je Tag und Sterne je Geraet ----------------
# Betreiber 03.11.: "ich will ja am ende nur wissen mitn bissl vorschau wann waere es wirklich am besten ... 3 sterne oder 0 sterne",
# "diese sterne vorschau gleich pauschal fuer alle hausgeraete", "wenn man einfach die sterne fuer den ganzen tag vergibt? ... dann
# meld ich sie an dem tag an und dann ists auch egal ob ausm akku oder direkt", "die ueblichen zeiten sind doch statistisch erfasst",
# jeder im Haus soll auf den ersten Blick erkennen, wann was am sinnvollsten ist.
# Rechnung: dieselbe Netzfrei-Pruefung wie je Geraet (ger_netz_sim, ger_ist_netzfrei) auf den Anzeige-Plaenen (haus_anzeige: ohne
# die eigene Erwartung, seit V91 'Haushalt vor WP' -- die WP weicht, ANZEIGE_OHNE_WP_V1), hinter dem Plan-Ende verlaengert wie die
# Sauna-Woche (woche_reihe: PV je Stunde aus PLAN48 tage, Haushalt aus profil_kw, ohne WP).
#  - je Geraet und Tag die Startzeiten in seinen ueblichen Stunden (Kern stunden_w >= 25 % des groessten; Sauna am Wochenende ab
#    10 Uhr), heute nur ab jetzt; der Tag bekommt die beste Startzeit (Rang, dann der meiste direkte PV-Anteil, dann die uebliche Stunde).
#  - Sterne: 3 = zwei Laeufe gingen ohne Netz, 2 = einer, 1 = ein halber, 0 = Netz; '?' = ein Lauf zoege kein Netz, die Reihe endet
#    aber, bevor der Akku wieder voll waere (unbewiesen); None = keine uebliche Startzeit mehr an dem Tag; 'an' = angemeldet/gebucht.
#  - frei je Tag (kWh): die groesste Menge, die zu einer vollen Stunde (6-22 Uhr) des Tages entnommen die Netzfrei-Pruefung besteht
#    (wie ger_frei), am besten Zeitpunkt des Tages -- fuer Terminal und Plan-Datei; die Anzeige zeigt Sterne.
# Ausgabe: Attribut 'sterne' -> sensor.verteiler_woche (woche_ha nimmt es mit; sensor.verteiler steht an der Recorder-Grenze).
# Wirft nie: ein Fehler -> sterne.status FEHLER, alles andere wie ohne Sterne.
STERNE = True   # STERNE_V1: Rueckweg sed -i 's/^STERNE = True/STERNE = False/' ~/verteiler_teile/v141/vt_07_sterne.py -- Attribut sterne nur mit Status AUS (das Popup sagt es)
STERNE_STUFEN = ((3, 2.0), (2, 1.0), (1, 0.5))   # Sterne <- so viele Laeufe ohne Netz
STERNE_ANTEIL = 0.25        # uebliche Stunde: Kern-Stundengewicht >= 25 % des groessten (03.11.: Sauna 17-20, Waschmaschine 7-13, Spueler 8-13 + 17-19)
STERNE_ROH_H = (7, 21)      # ohne Kern-Stunden: Start 07:00 bis 21:45
STERNE_SAUNA_WE_AB_H = 10   # Betreiber 03.11.: Sauna werktags nicht vor dem Abend, am Wochenende auch tagsueber (= SAUNA_DACH_AB_H)
STERNE_SAUNA_ROH_H = (17, 20)   # Sauna ohne Kern-Stunden: abends wie des Betreibers Regel (Zweitpruefer 04.11.: 7-21 haette werktags mittags bewertet)
STERNE_TAGE = 7             # heute + 6 (soweit die PV-Prognose reicht)
STERNE_FREI_H = (6, 22)     # frei je Tag: Entnahme zu jeder vollen Stunde dieses Bereichs
STERNE_FREI_SCHRITTE = 16   # Bisektion 0..FREI_MAX_KWH auf ~0,0005 kWh
STERNE_RANG = {3: 5, 2: 4, 1: 3, '?': 2, 0: 1}   # fuer die beste Zelle und den besten Tag: bewiesen vor unbewiesen
STERNE_RANG_GELD = 6   # GELD_ZURUECK_V1: ein Start, fuer den es Geld gibt (negativer Preis), geht auch dem Start ohne Netz vor; ein Stern spart 0 EUR
STERNE_FENSTER = True       # V92 STERNE_FENSTER_V1 (Betreiber 04.11.: 'frueh oder abend oder mittag?'): je Feld das Startfenster, in dem der Tag gleich gut ist;
                            # Rueckweg sed -i 's/^STERNE_FENSTER = True/STERNE_FENSTER = False/' ~/verteiler_teile/v141/vt_07_sterne.py (dann ohne fe/pv)
STERNE_FENSTER_SONNE = False   # STERNE_FENSTER_SONNE_V1 (V93, Betreiber 04.11. 10:01: '3 sterne waere fuer mich wie passt immer'): das Fenster = wo dieselben Sterne gelten; True = wie V92 (nur die Viertel mit fast so viel Sonne direkt wie der beste). Rueckweg sed -i 's/^STERNE_FENSTER_SONNE = False/STERNE_FENSTER_SONNE = True/' ~/verteiler_teile/v141/vt_07_sterne.py
STERNE_FENSTER_PV_KWH = 0.1  # gleich gut = dieselben Sterne und der direkte PV-Anteil hoechstens so viel unter dem besten Start
# ---------------- V104 (09.11.2026, Betreiber 10:53 'niemals kann ich 5 tage warten ... praxisnaeher', 10:56 'die cent zaehlen auch - ja wir machen das so'): EINSCHALTEN_V1 ----------------
# Heute und morgen statt einer Woche; je Startzeit Sterne, wenn ein ganzer Lauf ohne Netz geht, sonst der Euro-Betrag.
#  - Stufen: 3 = zwei Laeufe ohne Netz, 2 = anderthalb, 1 = einer (bis V103: 2 = einer, 1 = ein halber) -- ein Stern heisst immer 0 EUR.
#  - Euro: das zusaetzliche Netz des Laufs je Viertel (ger_netz_sim spur) x Tibber-Preis dieses Viertels; hinter dem Plan-Ende derselbe
#    Tageszeitpunkt des letzten Plan-Tags; ein am Reihenende offenes Defizit zum mittleren Plan-Preis (kein '?' mehr).
#  - Startzeiten: Alltagsgeraete 06:00-21:45 (die Bloecke der Karte), die Sauna wie bisher (werktags abends, am Wochenende ab 10 Uhr).
#  - je Tag und Block der beste Start: Sterne vor Euro, weniger Euro, mehr Sonne direkt, uebliche Stunde, frueher.
#  - Attribut wie V103 (tage, geraete s/ab/best/fe/pv) nur fuer heute und morgen, dazu je Geraet eur [je Tag], z [je Tag je Block
#    None | [s, eur | None, 'HH:MM']], j [s, eur | None] (Start jetzt) und oben bloecke; tage tragen prognose und preis_fest.
# Rueckweg: sed -i 's/^EINSCHALTEN = True/EINSCHALTEN = False/' ~/verteiler_teile/v141/vt_07_sterne.py -- Sterne wie V103 (7 Tage,
# uebliche Stunden, ein halber Lauf = 1 Stern); Karte und Kachel sagen dann 'Vorschau aus'.
EINSCHALTEN = True
EIN_TAGE = 2                                    # heute und morgen
EIN_STUFEN = ((3, 2.0), (2, 1.5), (1, 1.0))     # Sterne <- so viele Laeufe ohne Netz
EIN_START_H = (6, 21)                           # Alltagsgeraete: Start 06:00 bis 21:45 (Vorgabe; TAG_ZEITEN_V1: E['tag_h'])
EIN_BLOECKE = ((6, 9), (9, 12), (12, 15), (15, 18), (18, 22))   # Start-Stunde a <= h < b


def ein_blockgrenzen(th=TAG_H):
    """TAG_ZEITEN_V1: die Bloecke der Karte fuer Starts von th[0] bis th[1] Uhr -- der erste beginnt bei ab, der letzte endet bei bis, ein leerer faellt weg. Rein."""
    if tuple(th) == TAG_H:
        return EIN_BLOECKE
    k = [th[0]] + [a for a, _b in EIN_BLOECKE[1:] if th[0] < a < th[1]] + [th[1]]
    return tuple(zip(k, k[1:]))


def sterne_stufen():
    """EINSCHALTEN_V1: die geltenden Stufen (Sterne, Laeufe)."""
    return EIN_STUFEN if EINSCHALTEN else STERNE_STUFEN


def sterne_rang(s, eur):
    """GELD_ZURUECK_V1: der Rang einer Zelle; ohne Stern und ab einem halben Cent Gewinn vor allen Sternen. Rein."""
    return STERNE_RANG_GELD if s == 0 and eur is not None and eur <= -0.005 else STERNE_RANG[s]


def ein_preis_reihe(q, out):
    """EINSCHALTEN_V1: Viertelpreis (ct/kWh) je Viertel der Reihe q -- im Plan out['preis'] (nach Zeit), dahinter die
    Vorhersage (PREIS_PROGNOSE_V1, V159), ohne sie derselbe Tageszeitpunkt des letzten Plan-Tags. -> (preise, fest, mittel); fest[i] = Preis von Tibber (preis_q heute/morgen), sonst
    geschaetzt; mittel = mittlerer Plan-Preis. Wirft, wenn ein Preis fehlt (sterne() faengt)."""
    pq = out.get('preis_q') or []
    nach = {}; hm = {}
    for k, t in enumerate(out['q']):
        v = float(out['preis'][k])
        nach[int(t.timestamp())] = (v, (pq[k] if k < len(pq) else '') in ('heute', 'morgen'))
        lt = t.astimezone(TZ); hm[(lt.hour, lt.minute)] = v
    if not nach:
        raise RuntimeError('Plan ohne Preise')
    pr = []; fe = []; pg = out.get('preis_prognose') or {}
    for t in q:
        x = nach.get(int(t.timestamp()))
        if x is None and int(t.timestamp()) in pg: x = (float(pg[int(t.timestamp())]), False)   # PREIS_PROGNOSE_V1 (V159)
        if x is None:
            lt = t.astimezone(TZ); v = hm.get((lt.hour, lt.minute))
            if v is None:
                raise RuntimeError('kein Preis fuer %s' % lt.strftime('%H:%M'))
            x = (v, False)
        pr.append(x[0]); fe.append(x[1])
    return pr, fe, sum(float(v) for v in out['preis']) / len(out['preis'])


def ein_eur(spur, rest, preis, mittel):
    """EINSCHALTEN_V1: Euro eines Laufs = Netz je Viertel (spur [(j, kWh)]) x Viertelpreis, ein offenes Defizit am Reihenende zum
    mittleren Preis. Rein."""
    e = sum(x * float(preis[j]) for j, x in spur)
    if rest > GER_HEIL_KWH:
        e += rest * float(mittel)
    return e / 100.0


def ein_bloecke(kand, q, bl=EIN_BLOECKE):
    """EINSCHALTEN_V1: je Block (bl) der beste Start aus kand {i0: (s, pv, eur, key)} -> [None | [s, eur | None, 'HH:MM']]
    (eur nur ohne Stern). Rein."""
    z = []
    for a, b in bl:
        best = None
        for i0, (s, _pv, eur, key) in kand.items():
            if a <= q[i0].astimezone(TZ).hour < b and (best is None or key > best[1]):
                best = (i0, key, s, eur)
        z.append(None if best is None else [best[2], (round(best[3], 2) if best[2] == 0 and best[3] is not None else None),
                                            q[best[0]].astimezone(TZ).strftime('%H:%M')])
    return z


def sterne_stunden(m, sauna, wochenende):
    """Uebliche Start-Stunden eines Geraets -> sortierte Liste der Stunden (0..23). m = Kern-Modell (stunden_w) oder None. Rein."""
    sw = (m or {}).get('stunden_w')
    try:
        w = [float(x) for x in sw] if sw and len(sw) == 24 else None
    except (TypeError, ValueError):
        w = None
    if w and max(w) > 0:
        hs = [h for h in range(24) if w[h] >= STERNE_ANTEIL * max(w)]
    elif sauna:
        hs = list(range(STERNE_SAUNA_ROH_H[0], STERNE_SAUNA_ROH_H[1] + 1))
    else:
        hs = list(range(STERNE_ROH_H[0], STERNE_ROH_H[1] + 1))
    if sauna and wochenende and hs:
        hs = sorted(set(hs) | set(range(STERNE_SAUNA_WE_AB_H, max(hs) + 1)))
    return hs


def sterne_spanne(hs):
    """[17, 18, 19, 20] -> '17-20'; mit Luecke '8-13, 17-19'; [] -> '-'. Rein."""
    if not hs:
        return '-'
    t = []; a = b = hs[0]
    for h in hs[1:]:
        if h == b + 1:
            b = h
        else:
            t.append('%d-%d' % (a, b) if b > a else '%d' % a); a = b = h
    t.append('%d-%d' % (a, b) if b > a else '%d' % a)
    return ', '.join(t)


def sterne_verlaengert(E, o):
    """Ein Anzeige-Plan o (haus_anzeige) hinter dem Plan-Ende verlaengert (reihe_lang, wie die Netzfrei-Pruefung je Geraet).
    -> (R {export, soc, ohm}, q, floor_kwh, n_plan, text). Wirft bei kaputtem Plan (der Aufrufer faengt)."""
    q = list(o['q']); floor = o.get('floor_haus_kwh', o['floor_kwh'])
    if not GER_LANG:   # Rueckweg GER_LANG = False: auch die Sterne nur in Plan-Laenge (sonst widersprechen sie den Zeilen)
        R0 = o['R']
        return {'export': list(R0['export']), 'soc': list(R0['soc']), 'ohm': list(R0.get('ohm') or [0.0] * len(q))}, q, floor, len(q), 'Plan %d Viertel (GER_LANG aus)' % len(q)
    R, qw, txt = reihe_lang(E, o['R'], q, floor)
    return R, qw, floor, len(q), 'Plan %d Viertel %s' % (len(q), txt)


def sterne_tage(q, jetzt):
    """Die Kalendertage der Reihe, heute zuerst; ein spaeterer Tag nur ganz (bis 23:45 in der Reihe); hoechstens STERNE_TAGE.
    -> [(datum, [Indizes])]. Rein."""
    tage = []
    for i, t in enumerate(q):
        d = t.astimezone(TZ).date()
        if not tage or tage[-1][0] != d:
            tage.append((d, []))
        tage[-1][1].append(i)
    heute = jetzt.astimezone(TZ).date()
    aus = []
    for d, idx in tage:
        if d < heute:
            continue
        letzt = q[idx[-1]].astimezone(TZ)
        if d != heute and (letzt.hour, letzt.minute) != (23, 45):
            break
        aus.append((d, idx))
        if len(aus) >= (EIN_TAGE if EINSCHALTEN else STERNE_TAGE):   # EINSCHALTEN_V1: heute und morgen
            break
    return aus


def sterne_zelle(R, q, idx, stunden, kw, eta, floor, sw=None, aus=None, preis=None):
    """Ein Geraet an einem Tag: die beste Startzeit in seinen ueblichen Stunden. -> (sterne 3/2/1/0/'?' | None, Start-Index | None).
    Je Start die Stufen von oben (zwei Laeufe, einer, ein halber) bis zur ersten, die netzfrei ist; '?' wenn ein Lauf kein Netz zoege,
    das Defizit aber am Reihenende offen bliebe. Beste Zelle: hoechster Rang, dann der meiste direkte PV-Anteil (0,1 kWh), dann die
    ueblichere Stunde (sw = Kern stunden_w), dann frueher. Rein. V92 STERNE_FENSTER_V1: aus (dict) bekommt fenster (i_von, i_bis,
    ganz) = der zusammenhaengende Block um den besten Start mit denselben Sternen und hoechstens STERNE_FENSTER_PV_KWH weniger
    direktem PV-Anteil (ganz: der Block sind alle Kandidaten des Tages), pv = Anteil direkt aus PV am besten Start (0..1).
    V104 EINSCHALTEN_V1: preis = (Viertelpreise der Reihe, mittlerer Preis) -> je Start ohne Stern der Euro-Betrag eines Laufs
    (ein_eur), weniger Euro ist besser, kein '?'; aus bekommt kand {i0: (sterne, pv, eur | None, Schluessel)}."""
    n = len(kw); best = None; e1 = sum(kw); kand = {}
    for i0 in idx:
        h = q[i0].astimezone(TZ).hour
        if h not in stunden or i0 + n > len(q):
            continue
        s = 0; pv1 = 0.0; offen = False; eur = None
        for st, k in sterne_stufen():
            sp_ = [] if (preis is not None and k == 1.0) else None   # EINSCHALTEN_V1: der eine Lauf traegt die Netz-Spur
            nz, rest, pv, _ = ger_netz_sim(R, i0, [x * k for x in kw], eta, floor, sp_)
            if ger_ist_netzfrei(nz, rest):
                s = st; pv1 = min(e1, pv / k)
                break
            if sp_ is not None:
                eur = ein_eur(sp_, rest, preis[0], preis[1])
            if k == 1.0 and nz <= GER_NETZFREI_KWH and rest > GER_HEIL_KWH:
                offen = True   # ein Lauf: kein Netz, Nachladen unbewiesen -- ein bewiesener halber Lauf (1 Stern) geht vor
        if s == 0 and offen and preis is None:
            s = '?'
        wh = float(sw[h]) if sw and len(sw) == 24 else 0.0
        key = (sterne_rang(s, eur), -eur if (s == 0 and eur is not None) else 0.0, round(pv1, 1), wh, -i0)
        kand[i0] = (s, round(pv1, 1), eur, key)
        if best is None or key > best[0]:
            best = (key, s, i0)
    if aus is not None:
        aus['kand'] = kand
    if best is None:
        return None, None
    if aus is not None:
        s_b, i_b = best[1], best[2]; pv_b = kand[i_b][1]
        gl = lambda i: i in kand and kand[i][0] == s_b and (not STERNE_FENSTER_SONNE or kand[i][1] >= pv_b - STERNE_FENSTER_PV_KWH - 1e-9)
        a = i_b
        while gl(a - 1):
            a -= 1
        b = i_b
        while gl(b + 1):
            b += 1
        aus['fenster'] = (a, b, all(gl(i) for i in kand) and all(i in kand for i in range(min(kand), max(kand) + 1)))
        aus['pv'] = min(1.0, pv_b / e1) if e1 > 0 else 0.0
    return best[1], best[2]


def sterne_frei(R, q, idx, eta, floor, frei_h=STERNE_FREI_H):
    """frei je Tag: die groesste Entnahme zu einer vollen Stunde frei_h des Tages (in idx), die netzfrei bleibt. -> kWh | None. Rein."""
    anker = [i for i in idx if q[i].astimezone(TZ).minute == 0 and frei_h[0] <= q[i].astimezone(TZ).hour <= frei_h[1]]
    if not anker:
        return None
    def geht(i, e):
        nz, rest, _, _ = ger_netz_sim(R, i, [e], eta, floor)
        return ger_ist_netzfrei(nz, rest)
    best = 0.0
    for i in anker:
        if geht(i, FREI_MAX_KWH):
            return FREI_MAX_KWH
        if not geht(i, best + 0.05):
            continue
        lo, hi = best, FREI_MAX_KWH
        for _ in range(STERNE_FREI_SCHRITTE):
            mid = (lo + hi) / 2.0
            if geht(i, mid):
                lo = mid
            else:
                hi = mid
        best = max(best, lo)
    return best


def sterne_geraet(g, pr, mod, reihe, tl, tpos, jetzt, eta, res, geb, profil_pfad, preise=None, th=TAG_H):
    """STERNE_V1: ein Geraet -> {kwh, std, std_we?, s, ab, best, angemeldet?}. Wirft bei kaputtem Profil (sterne() faengt je Geraet).
    V104 EINSCHALTEN_V1 (preise = {'a'|'s': (Viertelpreise, mittel)}): Alltagsgeraete starten 06:00-21:45; dazu eur, z, j.
    TAG_ZEITEN_V1 (th): ab und bis des Standorts statt 6 und 22 Uhr, auch fuer die Sauna."""
    bl = ein_blockgrenzen(th)
    sa_ = g in GER_AUSSER_GRUNDLAST
    Rg, qg, fg, _, _ = reihe['s' if sa_ else 'a']
    if sa_:
        heiz, halten_w, _m = sauna_modell(profil_pfad, g)
        typ = float(pr[g]['dauer_min']); nq = int(math.ceil(typ / 15.0 - 1e-9)); a0 = qg[0].timestamp()
        lst = buchung_last(heiz, halten_w, a0, a0 + typ * 60.0, qg[:nq])
        kw = [lst.get(int(qg[k].timestamp()), 0.0) for k in range(nq)]
    else:
        kw = [float(x) for x in pr[g]['kwh']]
    m = mod.get(g) or {}
    sw = m.get('stunden_w') if isinstance(m.get('stunden_w'), list) else None
    s_l = [None] * len(tl); ab_l = [None] * len(tl); fe_l = [None] * len(tl); pv_l = [None] * len(tl)
    ein = EINSCHALTEN and preise is not None
    eur_l = [None] * len(tl); z_l = [None] * len(tl); j_ = None
    for d, idx in sterne_tage(qg, jetzt):
        k = tpos.get(d.isoformat())
        if k is None:
            continue
        aus = {} if (STERNE_FENSTER or ein) else None
        hs = list(range(th[0], th[1])) if (ein and not sa_) else sterne_stunden(m, sa_, d.weekday() >= 5)
        if tuple(th) != TAG_H:   # TAG_ZEITEN_V1: nie ein Vorschlag ausserhalb; liegt alles Gelernte ausserhalb, bleibt der Tag leer
            hs = [h for h in hs if th[0] <= h < th[1]]
        s, i0 = sterne_zelle(Rg, qg, idx, hs, kw, eta, fg, sw, aus, preise['s' if sa_ else 'a'] if ein else None)
        s_l[k] = s; ab_l[k] = qg[i0].astimezone(TZ).strftime('%H:%M') if i0 is not None else None
        if ein:   # V104: Euro des besten Starts (ohne Stern), die Bloecke, der Start jetzt (nur Alltagsgeraete, nur im ersten Viertel der Reihe)
            kd = aus.get('kand') or {}
            eur_l[k] = round(kd[i0][2], 2) if (i0 is not None and s == 0 and kd[i0][2] is not None) else None
            z_l[k] = ein_bloecke(kd, qg, bl)
            if not sa_ and idx and idx[0] == 0 and 0 in kd:
                j_ = [kd[0][0], round(kd[0][2], 2) if (kd[0][0] == 0 and kd[0][2] is not None) else None]
        if aus and 'fenster' in aus:   # V92: [erster Start, letzter Start, 1 = ganzer Tag]; pv in Prozent eines Laufs
            a, b, ganz = aus['fenster']
            fe_l[k] = [qg[a].astimezone(TZ).strftime('%H:%M'), qg[b].astimezone(TZ).strftime('%H:%M'), 1 if ganz else 0]
            pv_l[k] = int(round(100.0 * aus['pv']))
    v = res.get(g) or {}
    an_t = None   # angemeldet/gebucht: der Tag des Starts traegt 'an' (eine zweite Bewertung desselben Laufs waere doppelt)
    fq_ = v.get('fest_quelle')   # FEST_ANZEIGE_V1 (V96, Div. 335): steht nur mit dem Schalter in geraete (vt_05) -- dort greift er
    if g in geb and geb[g].get('von'):
        an_t = parse_iso(geb[g]['von'])
    elif fq_ == 'gelaufen':
        an_t = None   # gelaufen seit der Anmeldung: die Empfehlung ist kein Termin mehr, die Tage zeigen ihre Sterne
    elif fq_ == 'laeuft' and v.get('fest'):
        an_t = parse_iso(v['fest'])   # der Tag, an dem es laeuft
    elif v.get('angemeldet') and v.get('start'):
        an_t = parse_iso(v['start'])
    if an_t is not None:
        k = tpos.get(an_t.astimezone(TZ).date().isoformat())
        if k is not None:
            s_l[k] = 'an'; ab_l[k] = an_t.astimezone(TZ).strftime('%H:%M'); fe_l[k] = None; pv_l[k] = None
            eur_l[k] = None
            if ein and isinstance(z_l[k], list):   # V104: der Block des Starts traegt 'an', die anderen Bloecke bleiben (die Reihe hat den Lauf schon abgezogen)
                hk = an_t.astimezone(TZ).hour
                for b_, (a, b) in enumerate(bl):
                    if a <= hk < b:
                        z_l[k][b_] = ['an', None, ab_l[k]]
    kand = [(sterne_rang(s, eur_l[k]), -k) for k, s in enumerate(s_l) if s in STERNE_RANG]
    best = None
    if kand:
        r_, mk = max(kand)
        if r_ >= STERNE_RANG[1]:
            best = tl[-mk]['d']
    gd_g = {'kwh': round(sum(kw), 2), 'std': sterne_spanne(sterne_stunden(m, sa_, False)), 's': s_l, 'ab': ab_l, 'best': best}
    if STERNE_FENSTER:
        gd_g['fe'] = fe_l; gd_g['pv'] = pv_l
    if ein:
        gd_g['eur'] = eur_l; gd_g['z'] = z_l; gd_g['j'] = j_
    if sa_:
        gd_g['std_we'] = sterne_spanne(sterne_stunden(m, True, True))
    if v.get('angemeldet') or g in geb:
        gd_g['angemeldet'] = True
    if fq_ == 'laeuft':
        gd_g['laeuft'] = True
    elif fq_ == 'gelaufen' and v.get('gelaufen'):
        gd_g['gelaufen'] = v['gelaufen']
    return gd_g


def sterne(E, out_a, out_s, jetzt, ger=None, profil_pfad=PROFIL_PFAD, H=None):
    """STERNE_V1 -> dict fuer das Attribut 'sterne' (sensor.verteiler_woche): status, basis, tage [{d, frei, sonne, plan}],
    geraete {Name: {kwh, std, std_we?, s [je Tag], ab [je Tag HH:MM], best (Datum | None), angemeldet?}}. Wirft nie."""
    t0 = time.time()
    try:
        if not STERNE:
            return {'status': 'AUS: STERNE = False'}
        if GER_STANDORT is not None and not GER_STANDORT:   # GERAETE_STANDORT_V1 (V115): ein Standort ohne Verbraucher
            return {'status': 'AUS: keine Geraete an diesem Standort'}
        pr = profil_lesen(profil_pfad)
        if profil_pfad == PROFIL_PFAD:
            pr, pq = profile_mischen(pr, jetzt=jetzt)
        else:
            pq = None
        if H is None:
            H, hst = haushalt_lesen(None, jetzt)
        else:
            hst = 'OK: gestellt'
        mod = (H or {}).get('geraete') or {}
        eta = E['eta']; th = tag_zeiten(E)   # TAG_ZEITEN_V1
        res = (ger or {}).get('geraete') or {}
        geb = E.get('buchung') or {}
        namen = [g for g in sorted(pr) if not pr[g].get('fehler')]
        if not namen and not pr and not os.path.exists(profil_pfad) and ohne_vorlage_eids():   # REGLER_OHNE_HELFER_V1 (V156): an einem neuen Standort ist noch nichts gelernt -- kein Fehler
            return {'status': ('AUS: noch kein Geraeteprofil gelernt' + profil_grund(pq))[:200]}   # GELERNT_GRENZE_V1
        if not namen:
            raise RuntimeError('kein Geraeteprofil')
        gr = E.get('_ger_reihe')   # die Reihen der Geraete-Zeilen (geraete(): verlaengert, Angemeldete abgezogen) -- eine Wahrheit
        if isinstance(gr, dict) and all(k_ in gr for k_ in ('a', 's')):
            n0 = len(out_a['q'])
            reihe = {k_: (R_, q_, f_, n0, 'Plan %d + %d Viertel (Geraete-Reihe)' % (n0, len(q_) - n0)) for k_, (R_, q_, f_) in gr.items()}
        else:
            reihe = {'a': sterne_verlaengert(E, out_a)}
            reihe['s'] = sterne_verlaengert(E, out_s) if out_s is not out_a else reihe['a']
        R, q, floor, n_plan, rtxt = reihe['a']
        tage = sterne_tage(q, jetzt)
        if not tage:
            raise RuntimeError('kein Tag in der Reihe')
        preise = None; fest = None
        if EINSCHALTEN:   # V104: Viertelpreise je Reihe (Alltag 'a', Sauna 's')
            pa = ein_preis_reihe(q, out_a); fest = pa[1]
            ps = pa if reihe['s'][1] is q else ein_preis_reihe(reihe['s'][1], out_s)
            preise = {'a': (pa[0], pa[2]), 's': (ps[0], ps[2])}
        heute = jetzt.astimezone(TZ).date()
        tl = []
        for d, idx in tage:
            fr = sterne_frei(R, q, idx, eta, floor, STERNE_FREI_H if th == TAG_H else th)
            so = sum(max(0.0, R['export'][i]) + max(0.0, R['ohm'][i]) for i in idx)
            tl.append({'d': d.isoformat(), 'frei': None if fr is None else round(fr, 1), 'sonne': round(so, 1), 'plan': bool(idx[-1] < n_plan)})
            if EINSCHALTEN:   # V104: morgen ist Prognose; preis_fest = alle Preise der Startzeiten (6-22 Uhr) von Tibber (sonst geschaetzt)
                tl[-1]['prognose'] = d != heute
                tl[-1]['preis_fest'] = all(fest[i] for i in idx if th[0] <= q[i].astimezone(TZ).hour < th[1])
        tpos = {x['d']: k for k, x in enumerate(tl)}
        gd = {}
        fehl = []
        for g in namen:
            try:
                gd[g] = sterne_geraet(g, pr, mod, reihe, tl, tpos, jetzt, eta, res, geb, profil_pfad, preise, th)
            except Exception as x:   # ein Geraet mit Fehler nimmt den anderen ihre Sterne nicht (wie geraete_lage)
                gd[g] = {'fehler': ('%s' % x)[:80], 's': [None] * len(tl), 'ab': [None] * len(tl), 'best': None}
                fehl.append(g)
        basis = E.get('_anzeige_basis') or ('Haushalt vor WP' if ANZEIGE_OHNE_WP else 'WP wie im Steuerplan')
        st = 'OK: %d Tage . %d Geraete . %s . %s . Kern %s%s . %.1f s' % (len(tl), len(gd), basis, rtxt, 'OK' if H else hst[:60],
                                                                         ' . Stern+EUR' if EINSCHALTEN else '', time.time() - t0)
        if fehl:
            st = 'OK, ohne %s (FEHLER) . %s' % (', '.join(fehl), st[4:])
        aus_ = {'status': st[:200], 'basis': basis, 'tage': tl, 'geraete': gd}
        if EINSCHALTEN:
            aus_['bloecke'] = [list(b) for b in ein_blockgrenzen(th)]
        return aus_
    except Exception as x:
        return {'status': ('FEHLER: %s' % x)[:160]}


def sterne_zeile(S):
    """Terminal-Zeilen zu sterne (ASCII)."""
    if not isinstance(S, dict):
        return 'STERNE -'
    t = 'STERNE %s' % S.get('status')
    tl = S.get('tage') or []
    if tl:
        t += '\n  %-15s %s' % ('Tag', ' '.join('%-9s' % (x['d'][5:] + ('' if x.get('plan') else '~')) for x in tl))
        t += '\n  %-15s %s' % ('frei kWh', ' '.join('%-9s' % ('-' if x.get('frei') is None else ('%.1f' % x['frei'])) for x in tl))
        t += '\n  %-15s %s' % ('Sonne kWh', ' '.join('%-9s' % ('%.1f' % x['sonne']) for x in tl))
    def cell(s, ab):
        z = '-' if s is None else 'an' if s == 'an' else '?' if s == '?' else 'x' if s == 0 else '*' * int(s)
        return z + ((' ' + ab) if ab and s is not None else '')
    for g, v in sorted((S.get('geraete') or {}).items()):
        t += '\n  %-15s %s  | %s kWh, %s Uhr, am besten %s%s' % (g, ' '.join('%-9s' % cell(s, ab) for s, ab in zip(v.get('s') or [], v.get('ab') or [])),
                                                               v.get('kwh'), v.get('std'), v.get('best') or '-', (' . angemeldet' if v.get('angemeldet') else '')
                                                               + (' . laeuft' if v.get('laeuft') else ' . fertig %s' % str(v['gelaufen'])[11:16] if v.get('gelaufen') else ''))
    bl = S.get('bloecke')
    if bl:   # V104 EINSCHALTEN_V1: je Geraet und Tag die Bloecke -- Sterne oder Euro, dahinter der beste Start
        def zc(c):
            if not c:
                return '-'
            s_, e_, ab_ = c
            z = 'an' if s_ == 'an' else ('%.2fE' % e_) if s_ == 0 and e_ is not None else 'x' if s_ == 0 else '*' * int(s_)
            return z + '@' + ab_
        t += '\n  %-15s %s' % ('Block', ' '.join('%-12s' % ('%d-%d' % tuple(b)) for b in bl))
        for g, v in sorted((S.get('geraete') or {}).items()):
            for k, zl in enumerate(v.get('z') or []):
                if zl is None or k >= len(tl):
                    continue
                t += '\n  %-15s %s' % ((g[:9] + ' ' + tl[k]['d'][5:] + ('~' if tl[k].get('prognose') else '')), ' '.join('%-12s' % zc(c) for c in zl))
            if v.get('j'):
                t += '\n  %-15s %s' % (g[:9] + ' jetzt', zc(list(v['j']) + ['jetzt'])[:-6])
    return t.encode('ascii', 'replace').decode()
