# vt_06_last_haushalt -- Teil des Verteilers v64 (TEILER_V1, UMBAU_PLAN S5). Laeuft im Namensraum von ~/verteiler.py (exec in dessen globals),
# in der Reihenfolge der Liste _VT_TEILE dort. Nicht einzeln importieren; Schalter stehen in ~/verteiler.py.

# ---------------- HOHE_LAST_V1 (08.10.2026): des Betreibers Schalter fuer eine Last, die der Plan nicht sehen kann ----------------
# Betreiber 08.10.: "hohe Last iwie nen schalter -- dass davon auszugehen ist mehr als 3..5 kWh pro Stunde ... ggf bis 11 dann kann
# man das auch fuer unvorhergesehenes auto anstecken nutzen". Je Fenster vier Helfer (HAOS-Paket hohe_last.yaml): Schalter, kW,
# ab, bis. An -> kW x Zeit je Viertel im Fenster steht in E['zusatz_last'] wie die gebuchte Sauna (V19); Reserve, 'WP macht
# Platz', Ladeziel, Delta 2 und Halten folgen ohne weiteren Griff. Das Auto steckt darin: meldet evcc ein angestecktes Auto mit
# Restmenge, geht diese einmal vorn ab, ueber alle Fenster zusammen (die Ladung plant der Verteiler schon selbst,
# AUTO_LADUNG_V1). HOHE_LAST_2_V1 (Betreiber 08.10. abends: "n zweites fenster auch schon anmelden ... freitag abend und samstag
# tagsueber"): ein zweites Fenster mit eigenen Helfern (_2_). Wirft nie: ein Fehler in einem Fenster -> dieses Fenster nicht im
# Plan, Grund vorn im buchung_status (FEHLER -> geraete_status -> Waechter-Hinweis); das andere bleibt.
HL_FENSTER = (('hohe Last', {'an': ent('regler.hohe_last'), 'kw': ent('regler.hohe_last_kw'), 'ab': ent('regler.hohe_last_ab'),
                             'bis': ent('regler.hohe_last_bis')}),
              ('hohe Last 2', {'an': ent('regler.hohe_last_2'), 'kw': ent('regler.hohe_last_2_kw'), 'ab': ent('regler.hohe_last_2_ab'),
                               'bis': ent('regler.hohe_last_2_bis')}))
HL_EID = HL_FENSTER[0][1]
HL_KW_MAX = 11.0      # Betreiber 08.10.: "ggf bis 11" (Wallbox 11 kW)
HL_MAX_H = 72.0       # ein Fenster, das ab jetzt laenger reicht, ist ein Tippfehler (Tag/Monat) -> FEHLER statt Tage voller Reserve


# VORHABEN_V1 (28.12.2026, Betreiber: "Ja, fuer jedes Haus"): "Grosser Verbrauch geplant" -- die Liste der Integration (ein Sensor, Attribut eintraege [{ab, bis, kw}] in
# Sekunden), zusaetzlich zu den Helfern des Referenzstandorts. Den Sensor gibt es erst mit dem ersten Eintrag: 404 = nichts angesagt.
VORHABEN_EID = ent('regler.grosser_verbrauch')
VORHABEN_KW_MAX = 22.0; VORHABEN_N = 6   # = LAST_MAX_KW, LAST_MAX_N in vorhaben.py


def vorhaben_lesen(ha):
    """-> [{'an': True, 'kw', 'ab', 'bis'}]. Wirft, wenn der Sensor da ist, aber keine Liste traegt."""
    try:
        st = ha.state(VORHABEN_EID)
    except Exception as e:
        if 'HTTP 404' in str(e): return []
        raise
    L = ((st or {}).get('attributes') or {}).get('eintraege')
    if not isinstance(L, list): raise RuntimeError('%s ist %s' % (VORHABEN_EID, (st or {}).get('state')))
    return [dict({k: x.get(k) for k in ('kw', 'ab', 'bis')}, an=True) if isinstance(x, dict) else {'an': True} for x in L[:VORHABEN_N]]


def hohe_last_lesen(ha, eid=None):
    """-> {'an': bool, 'kw', 'ab', 'bis' (epoch)}. Wirft mit dem Namen des Helfers, der fehlt oder unlesbar ist."""
    eid = eid or HL_EID
    s = {k: ha.state(e) for k, e in eid.items()}
    an = s['an'].get('state')
    if an not in ('on', 'off'):
        raise RuntimeError('%s ist %s' % (eid['an'], an))
    r = {'an': an == 'on'}
    if not r['an']:
        return r
    try:
        r['kw'] = float(s['kw'].get('state'))
    except (TypeError, ValueError):
        raise RuntimeError('%s ist %s' % (eid['kw'], s['kw'].get('state')))
    for k in ('ab', 'bis'):
        ts = (s[k].get('attributes') or {}).get('timestamp')
        if ts is None:
            raise RuntimeError('%s ohne Datum und Zeit (%s)' % (eid[k], s[k].get('state')))
        r[k] = float(ts)
    return r


def hohe_last_reihe(kw, ab, bis, q, abzug_kwh=0.0):
    """-> {Viertelanfang epoch: kWh}: kw x Ueberdeckung je Viertel in q (Vergangenes zaehlt nicht); abzug_kwh geht vorn ab."""
    lst = {}
    for t in q:
        t0 = t.timestamp(); a = max(t0, ab); b = min(t0 + 900.0, bis)
        if b > a:
            lst[int(t0)] = kw * (b - a) / 3600.0
    return hl_abzug(lst, abzug_kwh)


def hl_abzug(lst, abzug_kwh):
    """Zieht abzug_kwh vorn (frueheste Viertel zuerst) von der Reihe ab."""
    lst = dict(lst); rest = max(0.0, float(abzug_kwh or 0.0))
    for k in sorted(lst):
        if rest <= 1e-9:
            break
        d = min(rest, lst[k]); lst[k] -= d; rest -= d
    return {k: v for k, v in lst.items() if v > 1e-9}


def hohe_last(ha, E, jetzt, roh=None):
    """HOHE_LAST_V1 + HOHE_LAST_2_V1 -> Zuschlag in E['zusatz_last'], E['hohe_last'] {Name: Info}, Text im buchung_status.
    Wirft nie. roh != None ueberspringt den HA-Aufruf (Selbsttest): ein dict (nur Fenster 1) oder eine Liste je Fenster."""
    E['hohe_last'] = {}
    if isinstance(roh, dict):
        roh = [roh] + [{'an': False}] * (len(HL_FENSTER) - 1)
    j = jetzt.timestamp(); q = raster(floor_q(jetzt))
    ok_t, fehl_t, reihen = [], [], []
    vh = []; E['verbrauch_an'] = []   # VORHABEN_V1
    if roh is None:
        try:
            vh = vorhaben_lesen(ha)
        except Exception as e:
            fehl_t.append('FEHLER: Gro\u00dfer Verbrauch: %s -- nicht im Plan' % e)
    for i, (name, eid) in enumerate(HL_FENSTER + tuple(('Gro\u00dfer Verbrauch' + (' %d' % (n_ + 1) if n_ else ''), None) for n_ in range(len(vh)))):
        try:
            r = vh[i - len(HL_FENSTER)] if eid is None else hohe_last_lesen(ha, eid) if roh is None else roh[i]
            if not r.get('an'):
                continue
            kw = float(r['kw']); ab = float(r['ab']); bis = float(r['bis']); kw_max = VORHABEN_KW_MAX if eid is None else HL_KW_MAX
            if not (0.0 < kw <= kw_max):
                raise RuntimeError('Leistung %.1f kW ausserhalb 0..%.0f' % (kw, kw_max))
            if bis <= ab:
                raise RuntimeError('bis liegt nicht nach ab')
            bis_t = _fest(dt.datetime.fromtimestamp(bis, TZ))
            if bis <= j:
                if eid is None: continue
                E['hohe_last'][name] = {'status': 'vorbei'}
                ok_t.append('%s: vorbei (bis %s)' % (name, ger_zeit(bis_t, jetzt)))
                continue
            if bis - max(ab, j) > HL_MAX_H * 3600.0:
                raise RuntimeError('Fenster reicht %.0f h ab jetzt (hoechstens %.0f)' % ((bis - max(ab, j)) / 3600.0, HL_MAX_H))
            lst = hohe_last_reihe(kw, ab, bis, q)
            if eid is None and not lst: continue   # VORHABEN_V1: liegt noch hinter dem Plan
            von_t = _fest(dt.datetime.fromtimestamp(max(ab, j), TZ))
            reihen.append((name, kw, von_t, bis_t, lst))
        except Exception as e:
            if eid is not None and 'HTTP 404' in str(e) and ohne_vorlage_eids():   # REGLER_OHNE_HELFER_V1 (V156): ein Standort ohne die Helfer des Referenzstandorts kennt dieses Fenster nicht -- kein Fehler
                continue
            E['hohe_last'][name] = {'status': ('FEHLER: %s' % e)[:120]}
            fehl_t.append('FEHLER: %s: %s -- dieses Fenster nicht im Plan' % (name, e))
    if reihen:
        al = E.get('auto_ladung') or {}
        abzug = float(al.get('rest_kwh') or 0.0) if al.get('angesteckt') else 0.0
        alle = {}
        for _, _, _, _, lst in reihen:
            for k, v in lst.items():
                alle[k] = alle.get(k, 0.0) + v
        if al.get('geschaetzt'):   # LADUNG_GELERNT_V1 (V158): eine geschaetzte Ladung ist hoechstens die Last, die jetzt schon laeuft -- nie die Sauna am Abend
            jetzt_ = {k for _, _, v_, _, lst in reihen if v_ <= jetzt + dt.timedelta(seconds=1) for k in lst}
            netto = dict({k: v for k, v in alle.items() if k not in jetzt_}, **hl_abzug({k: v for k, v in alle.items() if k in jetzt_}, abzug))
        else:
            netto = hl_abzug(alle, abzug)
        brutto = sum(alle.values()); offen_ges = sum(netto.values()); ab_ges = brutto - offen_ges
        zus = E.get('zusatz_last') or {}
        for k, v in netto.items():
            zus[k] = zus.get(k, 0.0) + v
        E['zusatz_last'] = zus
        for n_, (name, kw, von_t, bis_t, lst) in enumerate(reihen):
            b_ = sum(lst.values())
            o_ = sum(min(v, netto.get(k, 0.0) * v / alle[k]) for k, v in lst.items() if alle.get(k))   # Abzug anteilig je Viertel
            E['hohe_last'][name] = {'status': 'OK', 'kw': kw, 'von': iso(von_t), 'bis': iso(bis_t), 'kwh_offen': round(o_, 2),
                                    'auto_abzug_kwh': round(b_ - o_, 2)}
            if name.startswith('Gro\u00dfer Verbrauch'): E['verbrauch_an'].append([iso(von_t), iso(bis_t), kw, round(o_, 1), int(b_ - o_ > 0.05)])   # die Karte sagt, was im Plan steht
            t_ = '%s: %.1f kW %s-%s %.1f kWh im Plan' % (name, kw, ger_zeit(von_t, jetzt), ger_zeit(bis_t, jetzt), o_)
            if n_ == len(reihen) - 1 and ab_ges > 0.05:
                t_ += ' (Auto %.1f kWh abgezogen)' % ab_ges
            ok_t.append(t_)
    bs = str(E.get('buchung_status') or 'OK: nichts gebucht')
    if ok_t:
        bs = ('OK: ' + ' . '.join(ok_t)) if bs == 'OK: nichts gebucht' else (bs + ' . ' + ' . '.join(ok_t))
    if fehl_t:
        bs = ' . '.join(fehl_t) + ' . ' + bs
    E['buchung_status'] = bs[:240]


def zusatz_ohne(E, lst):
    """HOHE_LAST_V1: die Zusatzlast ohne die Reihe EINER Buchung -- 'ohne Sauna' heisst nicht 'ohne hohe Last'."""
    return {k: v - lst.get(k, 0.0) for k, v in (E.get('zusatz_last') or {}).items() if v - lst.get(k, 0.0) > 1e-9}


KACHEL_HANDY_N = 18   # KLARTEXT_VOLL_V1: schmalste Grund-Zeile am Handy in Zeichen (Selbsttest); gemessen an der Vorlage, siehe Chronik 11.10.


def ger_gebucht(E, out, g, b, jetzt):
    """V19: ein gebuchtes Geraet -- es steht schon im Plan. Wirkung = Plan mit gegen Plan ohne die Buchung (Regel, ohne Optimierer)."""
    q = out['q']; lst = b['_last']
    idx = [i for i, t in enumerate(q) if lst.get(int(t.timestamp()), 0.0) > 1e-9]
    d = {'programm': 'Fenster = Laufzeit', 'angemeldet': True, 'gebucht': True, 'energie_kwh': b['kwh_offen'],
         'dauer_min': round((parse_iso(b['bis']) - max(parse_iso(b['von']), q[0])).total_seconds() / 60.0)}
    if not idx:
        d['grund'] = 'gebucht bis %s -- im Plan nichts mehr offen' % ger_zeit(parse_iso(b['bis']), jetzt)
        return d
    mit = plane(E, jetzt); ohne = plane(dict(E, zusatz_last=zusatz_ohne(E, lst)), jetzt)   # HOHE_LAST_V1: nur die eigene Reihe raus
    netz = sum(mit['R']['netz']) - sum(ohne['R']['netz'])
    eur_n = sum(mit['R']['netz'][i] * mit['preis'][i] for i in range(N)) / 100.0 - sum(ohne['R']['netz'][i] * ohne['preis'][i] for i in range(N)) / 100.0
    exp_ = sum(ohne['R']['export']) - sum(mit['R']['export'])
    Rm = mit['R']   # direkt aus PV nur, was in den gebuchten Vierteln ueber dem uebrigen Haushalt liegt
    pv = sum(min(lst.get(int(q[i].timestamp()), 0.0), max(0.0, Rm['pv'][i] - (Rm['haushalt'][i] - lst.get(int(q[i].timestamp()), 0.0)))) for i in idx)
    nz = max(0.0, min(netz, b['kwh_offen'] - pv)); ak = max(0.0, b['kwh_offen'] - pv - nz)
    eur = eur_n + (max(0.0, exp_) * P['einspeisung_eur'] if out.get('einsp') is None else max(0.0, einsp_summe(ohne.get('einsp'), ohne['R']['export']) - einsp_summe(mit.get('einsp'), mit['R']['export'])))   # Netz + die Einspeisung, die danach fehlt (der Akku laedt aus PV nach)
    d.update({'start': iso(q[idx[0]]), 'ende': b['bis'], 'aus_pv_kwh': round(pv, 2), 'aus_akku_kwh': round(ak, 2), 'aus_netz_kwh': round(nz, 2),
              'kosten_eur': round(eur, 3), 'kosten_frueheste_eur': round(eur, 3), 'ersparnis_eur': 0.0,
              'deckung_pct': round(100.0 * (pv + ak) / max(1e-9, b['kwh_offen']))})
    R = out['R']; fh = out.get('floor_haus_kwh', out['floor_kwh'])
    leer = next((i for i in range(idx[0], N) if R['soc'][i] <= fh + 0.01 and netz_haus(R, i) > 1e-6), None)
    txt = 'gebucht %s-%s (Fenster = Laufzeit): %.1f kWh, Aufheizen %d min, dann %.1f kW -- %.1f aus PV, %.1f aus dem Akku, %.1f Netz . %.2f EUR' % (
        ger_zeit(parse_iso(b['von']), jetzt), parse_iso(b['bis']).strftime('%H:%M'), b['kwh_offen'], b['aufheizen_min'], b['halten_kw'], pv, ak, nz, eur)
    if exp_ > 0.05:
        txt += ' (davon %.1f kWh weniger Einspeisung danach)' % exp_
    if leer is not None:
        txt += ' . Akku an der Untergrenze ab %s' % ger_zeit(q[leer], jetzt)
    d['grund'] = txt
    return d


# ---------------- V26 (27.09.2026 abends): HAUSHALT_V1 -- der Haushalt mit Wahrscheinlichkeiten ----------------
def haus_zahl(v):
    try:
        x = float(v)
        return None if math.isnan(x) else x
    except (TypeError, ValueError):
        return None


def haushalt_lesen(pfad=None, jetzt=None):
    """-> (H, status). H = der Block 'haushalt' aus ~/modell/parameter.json (MODELL_V6) oder None. Wirft nie."""
    try:
        d = kern_json(pfad or P['modell_datei'])   # KERN_EINMAL_V1
        h = (d.get('parameter') or {}).get('haushalt')
        if not isinstance(h, dict) or not isinstance(h.get('geraete'), dict):
            return None, 'AUSFALL: Kern ohne Haushalt (MODELL_V6?) -- Plan ohne Erwartung (wie V25)'
        alter = ((jetzt or now_tz()) - parse_iso(h.get('stand'))).total_seconds() / 3600.0
        if alter > HAUS_MAX_ALTER_H:
            return None, 'AUSFALL: Kern-Haushalt %.0f h alt -- Plan ohne Erwartung (wie V25)' % alter
        if not str(h.get('status')).startswith('OK'):
            return None, ('AUSFALL: Kern-Haushalt %s -- Plan ohne Erwartung (wie V25)' % h.get('status'))[:160]
        return h, 'OK: Kern %s' % str(h.get('stand'))[:16]
    except Exception as e:
        return None, ('AUSFALL: Kern-Haushalt unlesbar (%s) -- Plan ohne Erwartung (wie V25)' % e)[:160]


def haus_hazard(stich, x, sigma=HAUS_KERN_SIGMA):
    """Rate (je Tag) eines neuen Einsatzes x Tage nach dem letzten: f(x)/S(x) der geglaetteten Stichprobe der Abstaende
    (lognormaler Kern um jeden Abstand). Frueh nach einem Einsatz ~0, um den typischen Abstand hoch, ueberfaellig hoch, aber
    nicht unendlich (vielleicht ist keiner da). Rein."""
    if not stich:
        return 0.0
    x = max(float(x), 1e-3); lx = math.log(x); fx = 0.0; sx = 0.0
    k = 1.0 / (x * sigma * math.sqrt(2.0 * math.pi))
    for s in stich:
        z = (lx - math.log(max(float(s), 1e-3))) / sigma
        fx += k * math.exp(-0.5 * z * z); sx += 0.5 * math.erfc(z / math.sqrt(2.0))
    if sx < 1e-12:
        return HAUS_RATE_MAX
    return min(HAUS_RATE_MAX, fx / sx)


def haus_p_viertel(m, q, letztes, seit=None):
    """Kern-Modell eines Geraets -> je Viertel die Wahrscheinlichkeit, dass der NAECHSTE Einsatz dort beginnt (Summe <= 1).
    Rate je Viertel = Hazard(Tage seit dem letzten Einsatz, bzw. seit dem Start des laufenden) x Wochentags- x Stundengewicht
    x 0,25 h. Ohne bekannten letzten Einsatz: so, als laege er einen typischen Abstand zurueck. Rein."""
    stich = sorted(float(x) for x in m.get('stichprobe_tage') or [])
    wt = m.get('wochentag_w') or [1.0] * 7; sw = m.get('stunden_w') or [1.0] * 24
    t_last = seit or letztes
    x0 = (q[0] - t_last).total_seconds() / 86400.0 if t_last is not None else (stich[len(stich) // 2] if stich else 1.0)
    rest = 1.0; p = []
    for j, t in enumerate(q):
        lt = t.astimezone(TZ)
        lam = haus_hazard(stich, x0 + (j + 0.5) * DT_H / 24.0) * float(wt[lt.weekday()]) * float(sw[lt.hour]) * DT_H / 24.0
        pj = rest * (1.0 - math.exp(-lam))
        p.append(pj); rest -= pj
    return p


def haus_tage(q, p):
    """-> [(datum, P des Tages, Median-Viertel)] je Kalendertag im Horizont; Median-Viertel = das Viertel, bis zu dem die Haelfte der
    Tages-Wahrscheinlichkeit erreicht ist (die typische Zeit -- das Maximum laege wegen des Ueberlebens am Fensterbeginn). Rein."""
    tage = []
    for j, t in enumerate(q):
        d = t.astimezone(TZ).date()
        if not tage or tage[-1][0] != d:
            tage.append([d, 0.0, []])
        tage[-1][1] += p[j]; tage[-1][2].append(j)
    out = []
    for d, pt, js in tage:
        acc = 0.0; jm = js[0]
        for j in js:
            acc += p[j]
            if acc >= pt / 2.0:
                jm = j
                break
        out.append((d, pt, jm))
    return out


def haus_laeufe(r, a, b):
    """Plug-Historie [(t, state)] (Stufen) -> (Laeufe [(start, ende, kwh)], laeuft_seit | None) in [a, b). Regeln wie
    profil_lerner: Minuten > HAUS_AN_W, Pausen bis HAUS_LUECKE_MIN gehoeren dazu, HAUS_MIN_LAUF_MIN..HAUS_MAX_LAUF_MIN,
    >= HAUS_MIN_KWH. Liegt die letzte aktive Minute hoechstens HAUS_LUECKE_MIN vor b, laeuft der Lauf noch (auch in einer
    Pause, auch wenn er noch kuerzer als die Mindestdauer ist). Rein."""
    pts = sorted(((t, haus_zahl(v)) for t, v in r), key=lambda x: x[0])
    m0 = a.replace(second=0, microsecond=0)
    n = int((b - m0).total_seconds() // 60)
    w = [None] * max(0, n); k = 0; cur = None
    for i in range(len(w)):
        t = m0 + dt.timedelta(minutes=i)
        while k < len(pts) and pts[k][0] <= t:
            cur = pts[k][1]; k += 1
        w[i] = cur
    gruppen = []; g = []
    for i in range(len(w)):
        if w[i] is not None and w[i] > HAUS_AN_W:
            if g and i - g[-1] > HAUS_LUECKE_MIN + 1:
                gruppen.append(g); g = []
            g.append(i)
    if g:
        gruppen.append(g)
    laeufe = []; seit = None
    for g in gruppen:
        i0, i1 = g[0], g[-1]; dauer = i1 - i0 + 1; start = m0 + dt.timedelta(minutes=i0)
        kwh = sum((w[i] or 0.0) for i in range(i0, i1 + 1)) / 60000.0
        if len(w) - 1 - i1 <= HAUS_LUECKE_MIN and dauer <= HAUS_MAX_LAUF_MIN:
            seit = start
        if HAUS_MIN_LAUF_MIN <= dauer <= HAUS_MAX_LAUF_MIN and kwh >= HAUS_MIN_KWH:
            laeufe.append((start, start + dt.timedelta(minutes=dauer), round(kwh, 3)))
    return laeufe, seit


def haus_live(ha, H, jetzt):
    """-> {Geraet: {laeufe, laeuft_seit} | {fehler}} aus der Plug-Historie der letzten HAUS_LIVE_H Stunden. Die Sauna hat keinen
    Plug: fuer sie zaehlt der Kern (taeglich). Wirft nie."""
    out = {}; a = jetzt - dt.timedelta(hours=HAUS_LIVE_H)
    for g, m in sorted((H.get('geraete') or {}).items()):
        e = m.get('plug')
        if not e:
            continue
        try:
            r = ha.history(e, a, jetzt)
            w_ = {'kW': 1000.0, 'MW': 1000000.0}.get((ha.state(e).get('attributes') or {}).get('unit_of_measurement'))   # STECKDOSE_KW_V1 (Paket 52): die Geschichte traegt keine Einheit; wie lese_pv_live
            if w_:
                r = [(t, None if haus_zahl(v) is None else haus_zahl(v) * w_) for t, v in r]
            L, seit = haus_laeufe(r, a, jetzt)
            out[g] = {'laeufe': L, 'laeuft_seit': seit}
        except Exception as x:
            out[g] = {'fehler': str(x)[:80]}
    return out


def haus_letztes(m, lv):
    """Letzter Einsatz: der des Kerns, es sei denn, die Plug-Historie kennt einen spaeteren Lauf, der mehr als HAUS_EREIGNIS_H
    nach ihm beginnt (ein neuer Einsatz; binnen 12 h ist es die zweite Ladung desselben). Rein."""
    t = parse_iso(m['letztes']) if m.get('letztes') else None
    for st, _, _ in (lv or {}).get('laeufe') or []:
        if t is None or (st - t).total_seconds() > HAUS_EREIGNIS_H * 3600.0:
            t = st
    return t


def haus_kurz_quelle(m):
    # QUELLE_STRUKTUR_V1 (A7, 10.12.2026): vom Betreiber ist ein Modell mit Startwert (modell.py geraet_modell setzt startwert genau dann, wenn
    #   es einen Startwert gibt) -- nicht mehr am Text der Quelle (der traegt bis zum naechsten modell-Lauf noch den frueheren Namen). Ohne
    #   startwert-Feld (aeltere parameter.json): jeder Text, der nicht mit 'gemessen' beginnt. Anzeige 'Betreiber [+ n]' bzw. 'gemessen n'.
    q_ = str(m.get('quelle') or '')
    vom_betreiber = m.get('startwert') is not None if 'startwert' in m else bool(q_) and not q_.startswith('gemessen')   # QUELLE_STRUKTUR_V1
    n_ = m.get('n', 0)
    return ('Betreiber + %d' % n_ if n_ else 'Betreiber') if vom_betreiber else 'gemessen %d' % n_   # QUELLE_STRUKTUR_V1


ANGEMELDET_FEST = True   # ANGEMELDET_FEST_V1 (V93, 04.11.2026, Div. 334, Betreiber 07:46 'jap' zu A): Rueckweg sed -i 's/^ANGEMELDET_FEST = True/ANGEMELDET_FEST = False/' ~/verteiler_teile/v141/vt_06_last_haushalt.py -- ein angemeldetes Alltagsgeraet wieder ohne Last im Plan (V92)
FEST_SPAETESTENS = True   # ANGEMELDET_FEST_V1 (Zweitpruefer B5, Betreiber 04.11. 'Spaetestens'): ist die Empfehlung vorbei und das Geraet steht, liegt die Last auf 'spaetestens' (fertig bis - Profil), der Akku haelt bis dahin; Rueckweg sed -i 's/^FEST_SPAETESTENS = True/FEST_SPAETESTENS = False/' ~/verteiler_teile/v141/vt_06_last_haushalt.py (dann ab jetzt)
FEST_VORPLAN_MIN = 60    # ANGEMELDET_FEST_V1: die Empfehlung des Vorplans gilt, wenn dieser hoechstens so alt ist (Cron alle 15 min)
FEST_LAEUFT_AB = True   # FEST_LAEUFT_V1 (V97, 05.11.2026, Div. 339): welcher Lauf der angemeldete ist, entscheidet fuer 'laeuft' und 'gelaufen' dieselbe Regel -- sein Ende (bisher: die letzte aktive Minute) liegt nach fruehestens - 5 min (B4) und er begann nicht vor der Anmeldung - 5 min (die Anmeldezeit hoechstens bis fruehestens: ein HA-Neustart setzt sie neu). Ein anderer Lauf nimmt der Anmeldung die Reserve nicht; laeuft er gerade, steht sein Rest zusaetzlich im Plan (wie bei einem nicht angemeldeten Geraet). Rueckweg sed -i 's/^FEST_LAEUFT_AB = True/FEST_LAEUFT_AB = False/' ~/verteiler_teile/v141/vt_06_last_haushalt.py -- wie V96
FEST_VORHER = ' (laeuft vorher)'   # FEST_LAEUFT_V1: Schluessel in erw_je fuer den Rest eines Laufs, der nicht der angemeldete ist (die Anzeige nimmt ihn wie ein nicht angemeldetes Geraet)


def fest_vorplan(g, outdir=None, jetzt=None):
    """ANGEMELDET_FEST_V1 -> Startzeit (epoch) der Empfehlung fuer das angemeldete Geraet g im juengsten Plan (hoechstens
    FEST_VORPLAN_MIN alt, dort angemeldet), sonst None. Wirft nie."""
    try:
        od = outdir or OUTDIR
        kand = sorted((x for x in os.listdir(od) if x.startswith('plan_') and x.endswith('.json')), reverse=True)
        for x in kand[:3]:
            try:
                with open(os.path.join(od, x)) as fh:
                    d = json.load(fh)
                st = parse_iso(d['stand'])
            except Exception:
                continue   # eine kaputte juengste Datei: die naechste
            if jetzt is not None and (jetzt - st).total_seconds() > FEST_VORPLAN_MIN * 60:
                return None
            v = ((d.get('attr') or {}).get('geraete') or {}).get(g) or {}
            if v.get('angemeldet') and v.get('start'):
                return parse_iso(v['start']).timestamp()
            return None
        return None
    except Exception:
        return None


def fest_ab(ha, f_, von, bis):
    """ANGEMELDET_FEST_V1 -> ab wann ein Lauf als 'der angemeldete' zaehlt (gelaufen -> keine Last mehr): das echte 'fruehestens ab'
    (der Sensor nennt nie eine Zeit vor jetzt), aber nie vor der Anmeldung selbst (last_changed von input_boolean.<slug>_angemeldet;
    Zweitpruefer B3: ein Fenster ueber Mitternacht behaelt das 'fruehestens' von gestern -- der Lauf von gestern ist nicht dieser).
    Nach einem HA-Neustart ist last_changed spaeter -- dann zaehlt ein Lauf davor nicht: die sichere Seite (Reserve bleibt).
    Ohne HA/slug: von. Wirft nie."""
    ab = von
    try:
        if ha is not None and f_.get('slug'):
            ts = (ha.state('input_datetime.%s_fruehestens_ab' % f_['slug']).get('attributes') or {}).get('timestamp')
            if ts is not None and bis - BUCHUNG_MAX_H * 3600.0 <= float(ts) <= von:
                ab = float(ts)
            lc = ha.state('input_boolean.%s_angemeldet' % f_['slug']).get('last_changed')
            if lc:
                ab = min(von, max(ab, parse_iso(lc).timestamp()))
    except Exception:
        pass
    return ab


def fest_angemeldet_um(ha, f_):
    """FEST_LAEUFT_V1 -> seit wann die Anmeldung steht (epoch, last_changed von input_boolean.<slug>_angemeldet), sonst None.
    Nach einem HA-Neustart ist last_changed spaeter -- ein Lauf davor zaehlt dann nicht: die sichere Seite (Reserve bleibt). Wirft nie."""
    try:
        if ha is not None and f_.get('slug'):
            lc = ha.state('input_boolean.%s_angemeldet' % f_['slug']).get('last_changed')
            if lc:
                return parse_iso(lc).timestamp()
    except Exception:
        pass
    return None


APP_ERWARTUNG = True   # APP_ERWARTUNG_V1 (Paket 65, 27.12.2026, Wunsch des Nutzers): ein Geraet, das die App selbst startet, steht nicht mehr zur gelernten Uhrzeit im Plan, sondern zu seinem Anteil in der guenstigen
# Zeit bis zu seiner Frist; angemeldet: ganz, zum angesagten Start. Wen der Mensch startet (auch: Automatik aus, 'Nur zeigen', noch nie von der App gestartet), der bleibt gelernt.
# Rueckweg: sed -i 's/^APP_ERWARTUNG = True/APP_ERWARTUNG = False/' in diesem Teil


def app_geraete(H, namen):
    """APP_ERWARTUNG_V1 -> {Name im Kern: {'g', 'sw', 'startet'}} der Geraete, die die App am Stellweg selbst starten darf (Automatik an, nicht 'Nur zeigen'). startet: sie hat es schon einmal getan
    (Kern von_app). Dasselbe Geraet ist, wer denselben Zaehler hat, sonst derselbe Name. Wirft nie: dann {} (alles gelernt)."""
    r = {}
    try:
        if not APP_ERWARTUNG or _gt_nur_zeigen():
            return {}
        kurz = lambda x: x.split('.')[-1] if isinstance(x, str) and x else None
        plug = {}
        for n, m in H['geraete'].items():
            if kurz(m.get('plug')):
                plug.setdefault(kurz(m['plug']), []).append(n)
        w = {d.get('id'): (d.get('rollen') or {}).get('w') for d in _VT_ANLAGE.dinge() if isinstance(d.get('geraet'), dict)}
        for gid, _platz, g, fehler in _gt_geraete():
            z = g.get('ziel') if isinstance(g.get('ziel'), dict) else {}
            if fehler is not None or z.get('art') != 'einmal' or z.get('modus') not in _GT_EINMAL_MODI:
                continue
            sw = g.get('stellweg') or (_GT_DING_VOR + str(gid))
            heisst = [k for k in (z.get('profil'), g.get('name')) if isinstance(k, str) and k]
            da = next((plug[k] for k in (kurz((g.get('leistung') or {}).get('messung')), kurz(w.get(gid))) if k in plug), [])
            n = da[0] if len(da) == 1 else next((k for k in heisst if k in (da or namen)), (heisst or [str(gid)])[0])   # zwei am selben Zaehler: der Name entscheidet; unbekannt: angemeldet zaehlt es trotzdem
            if n in r:   # schon ein anderes Geraet: dieses zaehlt fuer sich, sobald es angemeldet ist
                n = '%s (%s)' % ((heisst or [str(gid)])[0], gid)
            if n in GER_AUSSER_GRUNDLAST or not _sw_an(sw):
                continue
            r[n] = {'g': g, 'sw': sw, 'startet': ((H['geraete'].get(n) or {}).get('von_app') or 0) >= 1}
    except Exception:
        return {}
    return r


def app_preise(E, q):
    """APP_ERWARTUNG_V1 -> (Preis ct je Viertel, Ueberschuss kWh je Viertel, einsp): der Preis des Plans, die Sonne, die der Haushalt laut Prognose uebrig laesst. Wirft wie der Plan."""
    pr, _pq = tibber_viertel(q, E['tib_heute'], E['tib_morgen'], E['tib_status'], E.get('tib_abruf'), {}, E.get('preis_prognose'), E.get('tib_zonen'))
    pv, _f = stunde_zu_viertel(E['plan_zeiten'], [w / 1000.0 for w in E['plan_pv_w']], q, 'pv_w', teilen=4.0)
    la, _f = stunde_zu_viertel(E['plan_zeiten'], [w / 1000.0 for w in E['plan_last_w']], q, 'last_w', teilen=4.0)
    zus = E.get('zusatz_last') or {}
    return pr, [max(0.0, a - b - zus.get(int(t.timestamp()), 0.0)) for a, b, t in zip(pv, la, q)], einsp_plan(E, q)


def app_lauf(ap, A, v, q, jetzt, preise):
    """APP_ERWARTUNG_V1: der angemeldete Lauf am Stellweg -> ({Viertelanfang epoch: kWh}, Startviertel, ab wann der naechste Einsatz zaehlt) | None (schon fertig). Menge, Dauer und Form wie in der
    gemeinsamen Rechnung (vt_14 am_stellweg); laeuft er laut Treiber, der Rest. v: das Profil oder None. Wirft bei falschen Angaben."""
    g = ap['g']; z = g['ziel']; seit = _gem_laeuft(ap['sw'], jetzt)
    if seit == 'fertig':
        return None
    v = v if v and v.get('kwh') and not v.get('fehler') else None
    dauer = float(v['dauer_min']) if v else _gt_wert(z.get('dauer_min', _GT_DAUER_MIN), 'ziel.dauer_min'); d_ = A.get('dauer_min') if _GT_LAUF_DAUER and _gt_dauer_gilt(g, A) else None
    if isinstance(d_, (int, float)) and not isinstance(d_, bool) and 0 < d_ <= 1440:
        dauer = float(d_)
    px = _gem_strecken([float(x) for x in v['kwh']], v['dauer_min'], dauer) if v else _gem_strecken([_gt_wert(z.get('kwh'), 'ziel.kwh')], 15.0, dauer); k_l = _gt_lauf_kwh(A)
    if k_l:
        px = [x * k_l / sum(px) for x in px] if sum(px) > 0 else _gem_strecken([k_l], 15.0, dauer)
    fb = _gt_fertig_bis(z, A, jetzt); t = _gem_ansage(ap['sw'], jetzt, A.get('seit'), A.get('frist_ab')); j = None if t is None else int((t - q[0].timestamp()) // 900)
    if seit is not None:
        j = 0; px = px[max(0, int((q[0] - seit).total_seconds() // 900)):]
    elif j is None or not 0 <= j < len(q) or q[j] > fb:
        j = app_start(g, px, dauer, 0, fb, q, preise) or 0
    return {int(q[j + k].timestamp()): x for k, x in enumerate(px) if j + k < len(q)}, j, max(fb, q[0]) + dt.timedelta(hours=GEM_ERWARTET_H)


def app_start(g, prof, dauer, ab, fb, q, preise):
    """APP_ERWARTUNG_V1 -> das guenstigste Startviertel ab Viertel ab, fertig bis fb, in den erlaubten Zeiten des Geraets (wie _gt_einmal) | None: keines passt. Rein."""
    pr, ueb, ei = preise; lq = len(prof); frist = echt_plus(fb, -dauer); best = None
    J = [j for j in range(ab, len(q) - lq + 1) if q[j] <= frist]
    for j in _gt_fenster_wahl(g, J, q, lq) if J else ():
        ko = netz = 0.0
        for k, x in enumerate(prof, j):
            s_ = min(x, ueb[k]); ko += einsp_entgang(ei, k, ueb[k], s_) + (x - s_) * float(pr[k]) / 100.0; netz += x - s_
        m = (round(netz, 6), round(ko, 6)) if _gt_optimierung() == 'netz' else (round(ko, 6),)
        if best is None or m < best[0]:
            best = (m, j)
    return None if best is None else best[1]


def haushalt(ha, E, jetzt, H=None, live=None, profil_pfad=PROFIL_PFAD, intent=None):
    """-> E['erwartet_last'] (Summe, {Viertelanfang epoch: kWh}), E['erw_je'] (je Geraet), E['haushalt'] (Anzeige),
    E['haushalt_status']. H/live/intent != None ueberspringen die Abfragen (Selbsttest). Wirft nie: Fehler -> leer + Status."""
    E['erwartet_last'] = {}; E['erw_je'] = {}; E['haushalt'] = {}
    try:
        if H is None:
            H, st = haushalt_lesen(None, jetzt)
            if H is None:
                E['haushalt_status'] = st
                if not ANGEMELDET_FEST:
                    return
                H = {'geraete': {}}   # ANGEMELDET_FEST_V1 (B6): ohne Kern keine Erwartung, die angemeldeten Geraete stehen trotzdem fest im Plan
        else:
            st = 'OK: gestellt'
        q = raster(floor_q(jetzt))
        pr = profil_lesen(profil_pfad)
        if profil_pfad == PROFIL_PFAD:
            pr, _ = profile_mischen(pr)
        if live is None:
            live = haus_live(ha, H, jetzt)
        if intent is None:
            intent = (intent_holen(ha)[0] if ha is not None else None) or {}
        if intent: E['_anmeldung'] = intent   # GEMEINSAM_GERAETE_V1 (vt_14) plant mit derselben Lesung
        geb = set(E.get('buchung') or {})
        info = {}; res_ = []; fehler = []; fehler_a = []
        namen = set(H['geraete'])
        if ANGEMELDET_FEST:   # B6: ein angemeldetes Geraet mit Profil zaehlt auch ohne Kern-Eintrag
            namen |= set(g for g in (intent or {}) if g in pr and g not in GER_AUSSER_GRUNDLAST)
        E['_fest'] = []; E['_app_name'] = {}; E['_app_fest'] = {}
        app = app_geraete(H, namen); app_anm = _gt_anmeldungen() if app else {}; app_pr = None
        if app:
            E['_app_name'] = {v['sw']: n for n, v in app.items()}   # vt_14 nimmt die Erwartung desselben Geraets heraus, auch wenn es dort anders heisst
            try:
                app_pr = app_preise(E, q)
            except Exception:   # ohne Preis keine guenstige Zeit: wie gelernt
                app = {}
        namen |= set(n for n, v in app.items() if v['sw'] in app_anm)   # auch ein Geraet, das der Kern noch nicht kennt: angemeldet laeuft es
        for g in sorted(namen):
            m = H['geraete'].get(g) or {}
            f_ = (intent or {}).get(g)
            fest = bool(ANGEMELDET_FEST and f_ and g not in geb and g not in GER_AUSSER_GRUNDLAST)   # ANGEMELDET_FEST_V1
            ap = app.get(g); A = app_anm.get(ap['sw']) if ap else None; lf_ = None
            if A is not None and not f_ and g not in geb and (live.get(g) or {}).get('laeuft_seit') is None:   # APP_ERWARTUNG_V1: angemeldet, die App startet -- der ganze Lauf (die gemeinsame Rechnung legt ihn dann neu)
                try:
                    lf_ = app_lauf(ap, A, pr.get(g), q, jetzt, app_pr)
                except Exception as x_:   # eine unlesbare Angabe: wie gelernt
                    fehler_a.append('%s: %s' % (g, str(x_)[:40]))
            if lf_ is not None:
                E['_app_fest'][ap['sw']] = lf_[0]; z_l = [iso(q[lf_[1]]), round(sum(lf_[0].values()), 2), 100]
                if not str(m.get('status')).startswith('OK') or len(m.get('stichprobe_tage') or []) < 2 or g not in pr or pr[g].get('fehler'):   # noch nichts gelernt: nur dieser Lauf
                    E['erw_je'][g] = dict(lf_[0]); res_ += [[g] + z_l] if lf_[0] else []
                    for k_, v in lf_[0].items():
                        E['erwartet_last'][k_] = E['erwartet_last'].get(k_, 0.0) + v
                    info[g] = {'p': [], 'plan': [z_l] if lf_[0] else [], 'letztes': m.get('letztes'), 'alle_tage': m.get('alle_tage'), 'quelle': haus_kurz_quelle(m), 'laeuft': False}
                    continue
            if not fest and (not str(m.get('status')).startswith('OK') or len(m.get('stichprobe_tage') or []) < 2):
                continue
            if g in geb or (f_ and not fest):
                info[g] = {'angemeldet': True}
                continue
            if g not in pr or pr[g].get('fehler'):
                if fest:
                    info[g] = {'angemeldet': True, 'fest': None, 'fehler': 'kein Profil'}
                continue
            lv = live.get(g) or {}
            if lv.get('fehler'):
                fehler.append('%s: %s' % (g, lv['fehler']))
            letztes = haus_letztes(m, lv); seit = lv.get('laeuft_seit')
            p = haus_p_viertel(m, q, letztes, seit) if not fest else None   # ANGEMELDET_FEST_V1: fest braucht keine Erwartung
            tage = haus_tage(q, p) if not fest else []
            lst = {}; plan = []
            if g in GER_AUSSER_GRUNDLAST:
                heiz, halten_w, _m = sauna_modell(profil_pfad, g); typ_s = float(pr[g]['dauer_min']) * 60.0
                setze = lambda ab: buchung_last(heiz, halten_w, ab, ab + typ_s, q)
            else:
                prof = [float(x) for x in pr[g]['kwh']]; e_p = sum(prof) or 1.0
                fak = min(HAUS_SKALA_MAX, max(1.0, float(m.get('kwh') or 0.0) / e_p))
                prof = [x * fak for x in prof]

                def setze(ab, prof=prof):
                    j0 = int(round((ab - q[0].timestamp()) / 900.0)); d_ = {}
                    for k_, x in enumerate(prof):
                        if 0 <= j0 + k_ < len(q):
                            d_[int(q[j0 + k_].timestamp())] = x
                    return d_
            if fest:   # ANGEMELDET_FEST_V1: fest zur angemeldeten Zeit -- laeuft: der Rest; gelaufen seit der Anmeldung: nichts; sonst ab der Empfehlung
                d_vor = {}   # FEST_LAEUFT_V1: der Rest eines laufenden Laufs, der nicht der angemeldete ist
                try:   # Zweitpruefer B1: ein kaputter Eintrag trifft nur dieses Geraet, nie die Erwartung der anderen
                    von = float(f_['von']); bis = float(f_['bis']); ab0 = fest_ab(ha, f_, von, bis)
                    lc0 = fest_angemeldet_um(ha, f_) if FEST_LAEUFT_AB else None
                    if lc0 is not None:   # Zweitpruefer N1: ein HA-Neustart im Fenster setzt last_changed neu -- ein Lauf ab fruehestens bleibt der angemeldete
                        lc0 = min(lc0, ab0)

                    def dieser(st_, en_):   # B4: das Ende zaehlt; FEST_LAEUFT_V1: und nicht vor der Anmeldung begonnen
                        return en_.timestamp() >= ab0 - 300.0 and (lc0 is None or st_.timestamp() >= lc0 - 300.0)
                    gel = [en_ for st_, en_, _ in (lv.get('laeufe') or []) if dieser(st_, en_)]
                    lf = seit is not None
                    if lf and FEST_LAEUFT_AB:   # FEST_LAEUFT_V1 (Div. 339): der laufende Lauf ist der angemeldete nur nach derselben Regel
                        en_s = max([en_ for st_, en_, _ in (lv.get('laeufe') or []) if st_ == seit] or [jetzt])   # sein Ende bisher, sonst jetzt
                        lf = dieser(seit, en_s)
                    q0 = q[0].timestamp(); fq = lambda x: q0 + 900.0 * math.floor((x - q0) / 900.0)   # B7: abrunden (das Viertel, in dem er liegt)
                    lo = fq(max(von, q0)); hi = max(lo, fq(bis - len(prof) * 900.0))
                    d_ = {}; quelle = None; t_fest = None
                    if seit is not None:   # laeuft: der Rest ab dem laufenden Viertel -- im Plan als der angemeldete Lauf oder (FEST_LAEUFT_V1) daneben
                        k0 = max(0, int((q[0] - seit).total_seconds() // 900)); rst = prof[k0:]; d_r = {}
                        for k_, x in enumerate(rst):
                            if k_ < len(q):
                                d_r[int(q[k_].timestamp())] = x
                        if not lf:
                            d_vor = d_r
                    if lf:
                        d_ = d_r; t_fest = max(seit, q[0]); quelle = 'laeuft'
                    elif gel:
                        quelle = 'gelaufen'
                    else:
                        sv = fest_vorplan(g, None, jetzt)
                        if sv is not None and lo - 1.0 <= fq(sv) <= hi + 1.0:
                            t0 = fq(sv); quelle = 'Empfehlung'
                        elif FEST_SPAETESTENS and sv is not None and fq(sv) < lo:   # B5: die Empfehlung ist vorbei, das Geraet steht -> die Reserve haelt bis 'spaetestens'
                            t0 = hi; quelle = 'spaetestens'
                        else:
                            t0 = lo; quelle = 'fruehestens'
                        d_ = setze(t0); t_fest = _fest(dt.datetime.fromtimestamp(t0, TZ))
                    for k_, v in d_.items():
                        lst[k_] = lst.get(k_, 0.0) + v
                    if d_:
                        plan.append([iso(t_fest), round(sum(d_.values()), 2), 100])
                    info[g] = {'angemeldet': True, 'fest': iso(t_fest) if t_fest else None, 'fest_kwh': round(sum(lst.values()), 2), 'fest_quelle': quelle,
                               'laeuft': seit is not None}
                    if quelle == 'gelaufen':
                        info[g]['gelaufen'] = iso(max(gel))
                except Exception as x_:
                    lst = {}; plan = []; d_vor = {}
                    info[g] = {'angemeldet': True, 'fest': None, 'fehler': ('Anmeldung unlesbar: %s' % x_)[:80]}
                    fehler_a.append('%s: %s' % (g, str(x_)[:40]))
                E['erw_je'][g] = lst; E['_fest'].append(g)
                if d_vor:   # FEST_LAEUFT_V1: der Rest des anderen Laufs steht sicher im Plan, wie bei einem nicht angemeldeten Geraet
                    E['erw_je'][g + FEST_VORHER] = d_vor
                    plan.append([iso(max(seit, q[0])), round(sum(d_vor.values()), 2), 100])
                for k_, v in list(lst.items()) + list(d_vor.items()):
                    E['erwartet_last'][k_] = E['erwartet_last'].get(k_, 0.0) + v
                for x in plan:
                    res_.append([g] + x)
                continue
            if seit is not None:   # laeuft gerade: der Rest steht sicher im Plan
                if g in GER_AUSSER_GRUNDLAST:
                    d_ = setze(seit.timestamp())
                else:
                    k0 = max(0, int((q[0] - seit).total_seconds() // 900)); rst = prof[k0:]; d_ = {}
                    for k_, x in enumerate(rst):
                        if k_ < len(q):
                            d_[int(q[k_].timestamp())] = x
                for k_, v in d_.items():
                    lst[k_] = lst.get(k_, 0.0) + v
                plan.append([iso(max(seit, q[0])), round(sum(d_.values()), 2), 100])
            dauer = float(pr[g].get('dauer_min') or 0.0) or 15.0 * len(pr[g]['kwh'])
            if lf_ is not None:
                for k_, v in lf_[0].items():
                    lst[k_] = lst.get(k_, 0.0) + v
                plan += [z_l] if lf_[0] else []; tage = [x for x in tage if q[x[2]] >= lf_[2]]   # dieser Lauf ist der naechste Einsatz
            ue = sauna_ueblich(m, tag_zeiten(E)[0]) if g in GER_AUSSER_GRUNDLAST else None   # die Sauna zur ueblichen Zeit (dieselbe wie ihre Abende)
            for d, pt, j in tage:
                if pt >= HAUS_SCHWELLE:
                    if ue is not None:
                        tu = dt.datetime(d.year, d.month, d.day, ue[0], ue[1], tzinfo=TZ)
                        if q[0] <= tu <= q[-1]:
                            j = int(round((tu - q[0]).total_seconds() / 900.0))
                    app_j = None
                    if ap and ap['startet']:   # APP_ERWARTUNG_V1: bereit zur ueblichen Zeit, die App startet guenstig bis zur Frist
                        try:
                            fb = _gt_fertig_bis(ap['g']['ziel'], {'seit': iso(q[j])}, q[j]); app_j = app_start(ap['g'], prof, dauer, j, fb, q, app_pr)
                            for _n in range(3):   # der Lauf passt nicht mehr vor diese Frist: der Treiber nimmt die naechste
                                if app_j is None:
                                    fb = _gt_fertig_bis(ap['g']['ziel'], {'seit': iso(fb)}, fb); app_j = app_start(ap['g'], prof, dauer, j, fb, q, app_pr)
                            app_j = j if app_j is None else app_j   # auch am Ende des Horizonts zaehlt nur sein Anteil
                        except Exception:
                            app_j = None
                        j = j if app_j is None else app_j
                    d_ = setze(q[j].timestamp())
                    if g in GER_AUSSER_GRUNDLAST or app_j is not None:   # SAUNA_ANTEIL_V1 (fest seit V143): die Erwartung, nicht der volle Abend
                        d_ = {k_: v * min(1.0, max(0.0, pt)) for k_, v in d_.items()}
                    for k_, v in d_.items():
                        lst[k_] = lst.get(k_, 0.0) + v
                    plan.append([iso(q[j]), round(sum(d_.values()), 2), int(round(pt * 100))])
            E['erw_je'][g] = lst
            for k_, v in lst.items():
                E['erwartet_last'][k_] = E['erwartet_last'].get(k_, 0.0) + v
            pz = [int(round(x[1] * 100)) for x in tage[:3]]
            info[g] = {'p': pz, 'plan': plan, 'letztes': iso(letztes) if letztes else None, 'alle_tage': m.get('alle_tage'),
                       'quelle': haus_kurz_quelle(m), 'laeuft': seit is not None}
            if g in GER_AUSSER_GRUNDLAST:
                info[g]['ueblich'] = '%02d:%02d' % sauna_ueblich(m, tag_zeiten(E)[0])
            for x in plan:
                res_.append([g] + x)
        res_.sort(key=lambda x: x[1])
        E['haushalt'] = {'status': st, 'reserve': res_, 'reserve_kwh': round(sum(x[2] for x in res_), 2), 'geraete': info}
        E['haushalt_status'] = st + (' . Reserve %.1f kWh' % E['haushalt']['reserve_kwh']) + ((' . Plug: ' + '; '.join(fehler))[:80] if fehler else '') \
            + ((' . Anmeldung FEHLER: ' + '; '.join(fehler_a))[:90] if fehler_a else '')
    except Exception as e:
        E['erwartet_last'] = {}; E['erw_je'] = {}; E['haushalt'] = {}
        E['haushalt_status'] = ('FEHLER: %s -- Plan ohne Erwartung (wie V25)' % e)[:200]


ANZEIGE_OHNE_WP = True   # ANZEIGE_OHNE_WP_V1 (V91, 04.11.2026): Rueckweg sed -i 's/^ANZEIGE_OHNE_WP = True/ANZEIGE_OHNE_WP = False/' ~/verteiler_teile/v141/vt_06_last_haushalt.py -- die Geraete-Anzeige wieder mit der WP wie im Steuerplan (V90)


def haus_anzeige(E, out, jetzt):
    """Die Plaene der Geraete-Anzeige: ohne die Erwartung der Alltagsgeraete (fuer sie, zusammen, frei) bzw. ohne die der Sauna
    (fuer ihre Abende) -- sonst zaehlte ein Geraet doppelt. V91 ANZEIGE_OHNE_WP_V1 (des Betreibers Rang 'der Haushalt steht vor der WP',
    V89): die WP weicht ab dem naechsten Viertel (wp_fix 0), im laufenden Viertel wie im Steuerplan -- das ist, was nach einer
    Anmeldung oder einem Start passiert (Akku vor WP laedt fuer den Haushalt, die WP nimmt nur den Rest); so rechnen Zeilen, Kachel,
    Sauna-Abende und Sterne auf EINER Grundlage. Schalter aus: die WP wie im Steuerplan (V26..V90), ohne Erwartung = out.
    -> (out_alltag, out_sauna). Wirft nie."""
    je = E.get('erw_je') or {}
    weicht = float((out.get('auto_info') or {}).get('weich_kwh') or 0.0) > 0.05   # V29: evcc folgt dem Ueberschuss -- das Auto weicht
    if not ANZEIGE_OHNE_WP and not any(je.values()) and not weicht:   # (feste Geraete stehen in je -- dieser Zweig gilt nur ohne sie)
        E['_anzeige_basis'] = 'WP wie im Steuerplan'
        return out, out
    try:
        def ohne(namen):
            s = {}
            for g, d in je.items():
                if g in namen:
                    continue
                for k_, v in d.items():
                    s[k_] = s.get(k_, 0.0) + v
            return s
        an = list(out['R']['wp_an'])
        fix = an
        if ANZEIGE_OHNE_WP:   # ANZEIGE_OHNE_WP_V1: die WP weicht -- ausser im laufenden Viertel, im Rest des Mindestlaufs einer laufenden WP und in Pflicht-Vierteln (Netz-WP, Holz aus/Urlaub)
            fix = [0] * len(an)
            k = 0; _mn = paar(E, 'plan')['min_lauf_viertel']   # PAAR_KERN_V1 (V117): der Mindestlauf des Paars plan
            while k < len(an) and an[k] and (k == 0 or k < _mn):
                fix[k] = int(an[k]); k += 1
            for k in (out.get('pflicht') or ()):
                if 0 <= k < len(an):
                    fix[k] = int(an[k])
        alltag = [g for g in je if g not in GER_AUSSER_GRUNDLAST and je[g] and not g.endswith(FEST_VORHER)]   # FEST_LAEUFT_V1: der Rest eines laufenden fremden Laufs bleibt in beiden Reihen (sicher wie 'laeuft')
        sauna = [g for g in je if g in GER_AUSSER_GRUNDLAST and je[g]]
        fest = [g for g in (E.get('_fest') or []) if je.get(g)]   # ANGEMELDET_FEST_V1 (Zweitpruefer B2): geraete() zieht die Angemeldeten selbst ab
        E_a = dict(E, auto_weicht=True) if weicht else E   # V29
        if out.get('pflicht') or max(out.get('_netz_ab', -1), out.get('_netz_abw', -1)) >= 0: E_a = dict(E_a, _pflicht_fix=list(out.get('pflicht') or ()), _netz_ab_fix=out.get('_netz_ab', -1), _netz_abw_fix=out.get('_netz_abw', -1), **({'_holz_fix': out['_lad']} if out.get('_lad') else {}))   # NETZ_WP_V1: die WP aus dem Netz wie im Steuerplan (V91: auch mit ANZEIGE_OHNE_WP)
        o_w = None
        def ow():
            nonlocal o_w
            if o_w is None:
                o_w = plane(E_a, jetzt, wp_fix=fix) if (weicht or ANZEIGE_OHNE_WP) else out
            return o_w
        oa = plane(dict(E_a, erwartet_last=ohne(alltag)), jetzt, wp_fix=fix) if alltag else ow()
        os_ = plane(dict(E_a, erwartet_last=ohne(sauna + fest)), jetzt, wp_fix=fix) if (sauna or fest) else ow()
        E['_anzeige_basis'] = 'Haushalt vor WP' if ANZEIGE_OHNE_WP else 'WP wie im Steuerplan'   # STERNE_V1: was die Anzeige wirklich rechnet
        return oa, os_
    except Exception as e:
        E['haushalt_status'] = ('%s . Anzeige FEHLER: %s' % (E.get('haushalt_status'), e))[:200]
        E['_anzeige_basis'] = 'WP wie im Steuerplan'
        return out, out


def haus_zeile(E):
    """Terminal-Zeile (ASCII)."""
    h = E.get('haushalt') or {}
    t = 'HAUSHALT %s' % E.get('haushalt_status')
    for g, ts, kwh, pz in h.get('reserve') or []:
        t += '\n  Reserve %-15s ab %s  %.2f kWh  (%d %%)' % (g, ts[5:16].replace('T', ' '), kwh, pz)
    for g, v in sorted((h.get('geraete') or {}).items()):
        if v.get('angemeldet') and v.get('fest_quelle'):   # ANGEMELDET_FEST_V1
            t += '\n  %-15s angemeldet -- fest im Plan: %s' % (g, 'gelaufen %s, nichts mehr' % (v.get('gelaufen') or '-')[11:16] if v['fest_quelle'] == 'gelaufen'
                                                               else '%s ab %s, %.2f kWh' % (v['fest_quelle'], (v.get('fest') or '-')[5:16].replace('T', ' '), v.get('fest_kwh') or 0.0))
        elif v.get('angemeldet'):
            t += '\n  %-15s angemeldet -- die Anmeldung gilt%s' % (g, (' (%s)' % v['fehler']) if v.get('fehler') else '')
        else:
            t += '\n  %-15s heute/morgen/uebermorgen %s %%  letztes %s  alle %s d  (%s)%s' % (
                g, '/'.join(str(x) for x in v.get('p') or []), (v.get('letztes') or '-')[5:16].replace('T', ' '), v.get('alle_tage'),
                v.get('quelle'), '  LAEUFT' if v.get('laeuft') else '')
    return t.encode('ascii', 'replace').decode()


SAUNA_ZEIT = True   # SAUNA_ZEIT_V1 (Paket 53, E8): wer vormittags sauniert, bekommt seine Zeit (vorher zaehlten nur 14 bis 23 Uhr, sonst galt 18 Uhr). Rueckweg: sed -i 's/^SAUNA_ZEIT = True/SAUNA_ZEIT = False/'
SAUNA_ABENDS_H = (14, 23)   # die Stunden der zweiten Tageshaelfte (wie bisher)


def sauna_stunden(sw, ab_h=TAG_H[0]):
    """SAUNA_ZEIT_V1: die Tageshaelfte, in der die Sauna ueblich ist -- vormittags (ab_h bis 14 Uhr) nur, wenn dort je Stunde mehr gelernt ist als danach,
    sonst 14 bis 23 Uhr. Die Mitte ueber beide laege mittags, wenn niemand sauniert. Rein."""
    spaet = range(*SAUNA_ABENDS_H); frueh = range(ab_h, SAUNA_ABENDS_H[0])
    if not SAUNA_ZEIT or not len(frueh):
        return list(spaet)
    je = lambda hs: sum(max(0.0, float(sw[h])) for h in hs) / len(hs)
    return list(frueh) if je(frueh) > je(spaet) + 1e-9 else list(spaet)


def sauna_ueblich(m, ab_h=TAG_H[0]):
    """Uebliche Sauna-Zeit aus den Stundengewichten des Kerns (sauna_stunden, gewichteter Median, auf das Viertel). -> (h, min)."""
    sw = (m or {}).get('stunden_w')
    if not sw or len(sw) != 24:
        return SAUNA_UEBLICH_FALLBACK
    hs = sauna_stunden(sw, ab_h); w = [max(0.0, float(sw[h])) for h in hs]; s = sum(w)
    if s <= 0:
        return SAUNA_UEBLICH_FALLBACK
    acc = 0.0
    for h, x in zip(hs, w):
        if acc + x >= s / 2.0:
            mi = int(round(((s / 2.0 - acc) / x) * 4.0)) * 15
            return (h + mi // 60, mi % 60)
        acc += x
    return SAUNA_UEBLICH_FALLBACK


def sauna_dach(R, q, tag, jetzt, kw, eta, floor_kwh, ab_h=SAUNA_DACH_AB_H):
    """'vom Dach' fuer einen Tag: je Start ab ab_h (heute ab jetzt) bis zum letzten Viertel mit PV-Ueberschuss der
    direkte PV-Anteil des typischen Laufs (ger_netz_sim). -> (dach_bis: spaetester Start mit >= SAUNA_DACH_MIN_KWH | None,
    kWh dort, best: Start mit dem meisten | None, kWh dort). Rein."""
    ex = R['export']; oh = R.get('ohm') or [0.0] * len(ex)
    idx = [i for i, t in enumerate(q) if t.astimezone(TZ).date() == tag]
    sonne = [i for i in idx if max(0.0, ex[i]) + max(0.0, oh[i]) >= SONNE_MIN_KWH]
    if not sonne:
        return None, 0.0, None, 0.0
    ab = [i for i in idx if q[i].astimezone(TZ).hour >= ab_h and q[i] >= floor_q(jetzt) and i <= sonne[-1]]
    bis = None; bis_kwh = 0.0; best = None; best_kwh = 0.0
    for i0 in ab:
        pv = ger_netz_sim(R, i0, kw, eta, floor_kwh)[2]
        if pv >= SAUNA_DACH_MIN_KWH:
            bis, bis_kwh = i0, pv
        if pv > best_kwh + 1e-9:
            best, best_kwh = i0, pv
    return bis, round(bis_kwh, 1), best, round(best_kwh, 1)
