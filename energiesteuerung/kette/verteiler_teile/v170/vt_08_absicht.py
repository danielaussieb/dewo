# ---------------- V124 (21.11.2026, EW1 T1, Plan "ein Weg"): ABSICHT_V1 -- die Absicht je Stellweg aus dem fertigen Plan ----------------
# Betreiber 14.11. 17:37/17:44: "ein Weg fuer jeden Standort, Referenzstandort keine Sonderloesung". Die Kette heisst Plan -> Absicht -> Treiber -> Geraet.
# Hier entsteht nur die Absicht: je Stellweg eine Reihe je Viertel (Wort, Zusaetze, ab/bis, Grund), gebildet aus den Wuenschen, die der Plan
# heute schon ausgibt (z4b_viertel, auto_frei, deckel_wunsch, delta2, wp_freigabe*, estrich/aufheiz/basis, urlaub) -- nichts wird neu gerechnet.
# Ausgabe: ~/verteiler/absicht.json (atomar, nur ein scharfer Lauf) und ein EIGENER Sensor (Katalog aus.absicht; sensor.verteiler steht an der
# Recorder-Grenze). Die alten Attribute in sensor.verteiler bleiben, wie sie sind; in V124 liest KEIN Manager und keine HA-Vorlage die Absicht.
# Ein Stellweg, an dessen Platz der Standort kein Ding hat, fehlt (kein Schluessel). Ein Fehler beim Bilden kippt den Plan nie: die Absicht
# traegt dann status FEHLER und keine Stellwege -- ebenso bei einem Plan, dessen Status nicht mit OK beginnt (den verwerfen heute alle stellenden Leser) (ohne frische, gute Absicht gilt fuer einen spaeteren Treiber der Normalzustand).
# Wortschatz (PLAN_EIN_WEG par. 3): Stromspeicher frei . halten . laden . nicht_laden; Waermeerzeuger frei . gesperrt (V127 ZIEL_GRUNDBEDARF_V1: mit Ziel grundbedarf frei . normal); Heizkreis normal . anheben.
# Gate: ein/claude/absicht_rueck.py bildet aus der Absicht die heutigen Wuensche zurueck (byte-gleich an jedem Lauf des Mitschnitts).
# Die Konstanten tragen einen Unterstrich vorn: der Eingangs-Mitschnitt (vt_02 mitschnitt) nimmt jeden GROSS geschriebenen Namen ohne Unterstrich als
# 'schalter' auf -- so bleibt er (und sein Groessen-Text im Attribut opt.mitschnitt von sensor.verteiler) wie in V123.
_AB_FASSUNG = 'ABSICHT_V1'
_AB_DATEI = 'absicht.json'
_AB_MAX_B = 8000   # ABSICHT_GROSS_V1: nur noch die Grenze des Sensors (Recorder 16384 B): darueber kuerzt absicht_sensor. Die Treiber lesen absicht.json, die bleibt ganz. Vorher verwarf
# schon das fuenfzehnte Geraet die ganze Absicht, und Heizung, Waermepumpe und Akku fielen alle auf den Grundzustand (Gesamtpruefung P1-B38)
_AB_DATEI_MAX_B = 65000   # so viel darf die Datei tragen (gemessen rund 500 B je Geraet); darueber faellt der groesste Stellweg einzeln aus, nie alle
_AB_PLATZ = (('hausakku', 'hausakku'), ('ladeziel', 'hausakku'), ('d2', 'zusatzakku'), ('sg_ready', 'waermepumpe'), ('heizkurve', 'haus'))   # Stellweg -> Platz im Katalog


def _ab_plus15(t_iso):
    """ISO-Zeit eines Viertelanfangs -> ISO-Zeit seines Endes (None bleibt None)."""
    if not t_iso:
        return None
    return iso(echt_plus(dt.datetime.fromisoformat(t_iso), 15))


def _ab_grund(g):
    """Ein Plan-Grund so, wie wp_freigabe_grund nach HA geht (klartext, gekuerzt, schoen)."""
    try:
        return schoen(_kurz(klartext(str(g)), 160))
    except Exception:
        return str(g)[:160]


_AB_KANN = True   # AKKU_KANN_V1 (V152): die Zeilen am Hausakku tragen nur die Teile, die sein Steller stellen kann (ha_profil: die Griffe des Geraets,
# evcc: nur halten). Ein Teil, den er nicht kann, faellt weg und steht im Grund -- sonst lehnte der Treiber die ganze Zeile ab (dann gilt frei).
# Steller eigen und niemand: Byte fuer Byte wie V151; evcc: nur halten (vorher lehnte treiber_evcc die Zeile mit anderen Zusaetzen ganz ab). Rueckweg: sed -i 's/^_AB_KANN = True/_AB_KANN = False/' verteiler_teile/v152/vt_08_absicht.py
_AB_KANN_EVCC = ('halten',)   # treiber_evcc ABBILD: halten -> hold; Leistungsgrenze und Laden sperren nicht verfuegbar; Laden aus dem Netz: _ab_evcc_laedt()
_AB_EVCC_KANAL_MIN = 60      # EVCC_NETZLADEN_V1 (V164): so alt darf der Kanal des evcc-Treibers sein (er schreibt je Minute, auch im Schatten)


def _ab_evcc_kanal():
    """der frische Kanal des evcc-Treibers am Hausakku, sonst {}. Wirft nie."""
    try:
        import datetime as _d, json as _j, os as _o
        with open(_o.path.join(_o.path.expanduser('~'), 'treiber', 'hausakku', 'kanal.json')) as f_:
            K = _j.load(f_)
        alt_ = (_d.datetime.now(_d.timezone.utc) - _d.datetime.fromisoformat(K['stand'])).total_seconds() / 60.0
        return K if -5.0 <= alt_ <= _AB_EVCC_KANAL_MIN and K.get('treiber') == 'evcc' and isinstance(K.get('faehigkeiten'), dict) else {}
    except Exception:
        return {}


def _ab_evcc_ungeprueft():
    """LADEN_OFFEN_TEXT_V1: kann evcc den Hausakku laden, und nur der Schalt-Test hat es noch nicht bestaetigt (beim Test lud das Auto, der Akku war voll)? Wirft nie."""
    return _ab_evcc() and _ab_evcc_kanal().get('faehigkeiten', {}).get('laden_ungeprueft') is True


def _ab_evcc_laedt():
    """EVCC_NETZLADEN_V1: kann evcc diesen Akku aus dem Netz laden? Das sagt sein Treiber im Kanal (faehigkeiten.woerter nennt laden nur, wenn evcc fuer den
    Akku den Modus charge meldet). Kein, alter oder kaputter Kanal: nein -- dann plant er nur das Halten. Wirft nie."""
    w_ = _ab_evcc_kanal().get('faehigkeiten', {}).get('woerter')
    return isinstance(w_, list) and 'laden' in w_


def _ab_akku_kann():
    """AKKU_KANN_V1: -> die Griffe, die der Steller des Hausakkus stellt (set), oder None (alle: eigen, niemand, Standort unlesbar). Ein Geraet mit
    kaputten Griffen nimmt basis/anlage.py nicht an (geraet() wirft) -> set(): nichts stellbar, wie der Treiber (pruefe lehnt dann alles ab). Wirft nie."""
    if not _AB_KANN:
        return None
    try:
        st = _VT_ANLAGE.stellweg('hausakku').get('steller')
    except Exception:
        return None
    if st == 'evcc':
        return set(_AB_KANN_EVCC) | ({'netzladen'} if _ab_evcc_laedt() else set())
    if st != 'ha_profil':
        return None
    try:
        g = _VT_ANLAGE.geraet_zu_stellweg('hausakku')
    except Exception:
        return set()
    G = ((g or {}).get('schalten') or {}).get('griffe') if isinstance((g or {}).get('schalten'), dict) else None
    return {n for n, L in G.items() if isinstance(L, list) and L} if isinstance(G, dict) else set()


def _ab_akku_griff(k, v):
    """AKKU_KANN_V1: Zusatz -> Griff (gleich basis/akku_ha.py teile_der_zeile)"""
    if k == 'ladeleistung_w':
        return 'netzladen'
    if k == 'entladen_max_w':
        return 'halten' if v == 0 else 'entladen_grenze'
    return 'nicht_laden' if v == 0 else 'laden_grenze'


def _ab_evcc():
    try:
        return _VT_ANLAGE.stellweg('hausakku').get('steller') == 'evcc'
    except Exception:
        return False


def _ab_laden_bis(E, out, t):
    """EVCC_NETZLADEN_V1: -> Ladestand in Prozent, den der Plan am Ende der zusammenhaengenden Netzladung hat, zu der das Viertel t gehoert (evcc laedt mit
    voller Leistung und braucht ein Ziel). None: nicht bestimmbar -- dann stellt der Treiber das Laden nicht."""
    try:
        L = [iso(x) for x in out['q']]
        k, nl, soc = L.index(t), out['R']['netzladen'], out['R']['soc']
        while k + 1 < len(nl) and nl[k + 1] >= NETZLADEN_MIN_KWH:
            k += 1
        x = 100.0 * float(soc[k]) / kap_plan(E)
        return round(min(100.0, x), 1) if x > 0 else None
    except Exception:
        return None


def _ab_hausakku(E, out, a):
    E = E or {}   # basis/treiber_d2.py baut diese Absicht allein aus den Attributen, ohne Eingang
    s = {'platz': 'hausakku', 'status': str(a.get('z4b_viertel_status')), 'zeilen': []}
    kann = _ab_akku_kann()   # AKKU_KANN_V1
    if E.get('akku_blind_platz'):   # AKKU_BLIND_V1 (V164): ohne Ladestand stellt niemand den Akku: 'frei' nimmt eine laufende Vorgabe zurueck
        s['status'] = 'OK: ' + AKKU_BLIND_KURZ
        s['zeilen'] = [{'ab': iso(q_), 'bis': _ab_plus15(iso(q_)), 'wort': 'frei', 'zusatz': {}, 'grund': {'laden': AKKU_BLIND_KURZ, 'entladen': AKKU_BLIND_KURZ}} for q_ in out['q'][:Z4B_VIERTEL_N]]
    for e in ((a.get('z4b_viertel') or []) if not E.get('akku_blind_platz') else ()):
        z = {}
        if e.get('grenze_w') is not None:
            z['entladen_max_w'] = e['grenze_w']
        if e.get('drossel_w') is not None:
            z['laden_max_w'] = e['drossel_w']
        if e.get('netzladen_w') is not None:
            z['ladeleistung_w'] = e['netzladen_w']
        weg = []
        if kann is not None:   # AKKU_KANN_V1: nur, was der Akku kann
            for k_ in [k_ for k_ in ('entladen_max_w', 'laden_max_w', 'ladeleistung_w') if k_ in z]:
                if _ab_akku_griff(k_, z[k_]) not in kann:
                    weg.append(_ab_akku_griff(k_, z.pop(k_)))
        if kann is not None and 'ladeleistung_w' in z and _ab_evcc():   # EVCC_NETZLADEN_V1 (nur dieser Treiber kennt den Zusatz)
            z['laden_bis_pct'] = _ab_laden_bis(E, out, e['t'])
        wort = 'laden' if 'ladeleistung_w' in z else ('halten' if z.get('entladen_max_w') == 0 else ('nicht_laden' if z.get('laden_max_w') == 0 else 'frei'))
        g = {'laden': e.get('drossel_grund'), 'entladen': e.get('grenze_grund')}
        if 'netzladen_grund' in e:
            g['netzladen'] = e['netzladen_grund']
        if weg:   # AKKU_KANN_V1
            g['kann_nicht'] = 'der Akku kann %s nicht -- geplant, nicht gestellt' % ', '.join(weg)
        s['zeilen'].append({'ab': e['t'], 'bis': _ab_plus15(e['t']), 'wort': wort, 'zusatz': z, 'grund': g})
    af = a.get('auto_frei')   # was der Hausakku dem Auto geben darf: ein Zusatz des Stellwegs (Leser heute: byd_manager auto_deckel, EcoFlow live)
    if isinstance(af, dict):
        zs = {}
        for neu, alt in (('auto_budget_kwh', 'auto_frei_kwh'), ('auto_hart_pct', 'auto_hart_pct'), ('auto_status', 'auto_fehler'), ('auto_stand', 'stand'),
                         ('auto_soc_pct', 'soc_byd'), ('auto_version', 'auto_version')):
            if alt in af:
                zs[neu] = af[alt]
        s['zusatz'] = zs
    return s


def _ab_ladeziel(E, out, a):
    s = {'platz': 'hausakku', 'status': str(a.get('z4_status')), 'zeilen': []}
    if a.get('deckel_wunsch') is not None:
        s['zeilen'].append({'ab': iso(out['q'][0]), 'bis': None, 'wort': 'frei', 'zusatz': {'ladeziel_pct': a['deckel_wunsch']}, 'grund': a.get('deckel_grund')})
    return s


def _ab_d2_zeile(ab, auftrag, lw, grund):
    if auftrag not in ('supply', 'storage'):
        raise ValueError('Zusatzakku: Auftrag %r hat kein Wort' % (auftrag,))
    z = {}
    if lw is not None:
        z['entladeleistung_w'] = lw   # beim Zusatzakku ein SOLLWERT der Abgabe (der Manager stellt genau diese Leistung), keine Obergrenze
    return {'ab': ab, 'bis': _ab_plus15(ab), 'wort': 'frei' if auftrag == 'supply' else 'halten', 'zusatz': z, 'grund': grund}


def _ab_d2(E, out, a):
    s = {'platz': 'zusatzakku', 'status': str(a.get('delta2_status')), 'zeilen': []}
    d = a.get('delta2')
    if isinstance(d, dict):
        s['zeilen'].append(_ab_d2_zeile(iso(out['q'][0]), d.get('auftrag'), d.get('leistung_w'), (a.get('grund') or {}).get('delta2')))
        n_ = d.get('naechstes')
        if isinstance(n_, dict):
            s['zeilen'].append(_ab_d2_zeile(n_.get('t'), n_.get('auftrag'), n_.get('leistung_w'), None))
        zs = {}
        for neu, alt in (('ladeziel_pct', 'ladegrenze'), ('budget_kwh', 'plan_kwh'), ('frei_kwh', 'frei_kwh'), ('untergrenze_pct', 'untergrenze'), ('viertel', 'viertel')):
            if alt in d:
                zs[neu] = d[alt]
        s['zusatz'] = zs
    return s


def _ab_wp_zusatz(a, schwelle, netz, stopp):
    z = {}
    if a.get(schwelle) is not None:
        z['schwelle_w'] = a[schwelle]
    if netz in a:
        z['netz_erlaubt'] = a[netz] == 'ja'
    if stopp in a:
        z['stopp_akku_zuerst'] = a[stopp] == 'ja'
    return z


def _ab_wp_wort(an):
    """ZIEL_GRUNDBEDARF_V1 (V127, 24.11.2026, EW4 T1): das Wort einer Zeile am Waermeerzeuger -- frei, wenn der Plan ihn freigibt (an einem
    Standort mit grundbedarf: die Anhebung aus dem Ueberschuss); sonst gesperrt (Ziel nie) bzw. normal (Ziel grundbedarf: das Geraet regelt
    selbst, nie gesperrt). Das Ziel fragt ziel_netz_fuer_wp() (vt_01) nur ohne Freigabe; ein unbekannter Wert wirft -> die Absicht traegt FEHLER."""
    if an:
        return 'frei'
    return 'normal' if ziel_wirksam() == 'grundbedarf' else 'gesperrt'   # DIREKT_PAAR_V1 (V128, E2): ohne Puffer nie gesperrt


def _ab_sg_ready(E, out, a):
    if a.get('wp_freigabe') not in ('an', 'aus'):
        raise ValueError('Waermepumpe: Freigabe %r hat kein Wort' % (a.get('wp_freigabe'),))
    gr0 = a.get('wp_freigabe_grund')
    s = {'platz': 'waermepumpe', 'status': ('%s' % gr0)[:120] if str(gr0).startswith('FEHLER') else 'OK', 'zeilen': []}
    zs = {}
    if a.get('schranke_c') is not None:
        zs['startschranke_c'] = a['schranke_c']
    r = a.get('wp_reserve')   # die Akku-Untergrenze fuer die Waermepumpe (Leser heute: die HA-Vorlage Batterie Floor WP -> Start- und Stop-Bedingung)
    if isinstance(r, dict):
        if 'untergrenze0_pct' in r:
            zs['akku_untergrenze_pct'] = r['untergrenze0_pct']
        if 'status' in r:
            s['grund'] = {'akku_untergrenze': r['status']}
    if zs:
        s['zusatz'] = zs
    z = _ab_wp_zusatz(a, 'wp_schwelle_w', 'wp_freigabe_netz', 'wp_stopp_akku')
    if a.get('wp_freigabe_bis') is not None:
        z['gilt_bis'] = a['wp_freigabe_bis']
    ab0 = a.get('wp_freigabe_viertel')
    s['zeilen'].append({'ab': ab0, 'bis': _ab_plus15(ab0), 'wort': _ab_wp_wort(a['wp_freigabe'] == 'an'), 'zusatz': z, 'grund': gr0})
    if 'wp_freigabe_naechste' in a:   # der gute Weg von z3_felder: das naechste Viertel traegt Schwelle und Schalter, die folgenden nur Wort und Grund
        if a['wp_freigabe_naechste'] not in ('an', 'aus'):
            raise ValueError('Waermepumpe: Freigabe (naechstes Viertel) %r hat kein Wort' % (a['wp_freigabe_naechste'],))
        R = out['R']; q = out['q']
        ab1 = a.get('wp_freigabe_naechste_ab')
        s['zeilen'].append({'ab': ab1, 'bis': _ab_plus15(ab1), 'wort': _ab_wp_wort(a['wp_freigabe_naechste'] == 'an'),
                            'zusatz': _ab_wp_zusatz(a, 'wp_schwelle_naechste_w', 'wp_freigabe_netz_naechste', 'wp_stopp_akku_naechste'), 'grund': _ab_grund(R['grund_wp'][1])})
        for k in range(2, Z4B_VIERTEL_N):
            s['zeilen'].append({'ab': iso(q[k]), 'bis': _ab_plus15(iso(q[k])), 'wort': _ab_wp_wort(wp_frei(out, k)), 'zusatz': {}, 'grund': _ab_grund(R['grund_wp'][k])})
    if (E.get('wp_angehalten') or {}).get('geraet') is True or E.get('wp_kuehlt') and ziel_netz_fuer_wp() != 'nie':   # WP_KUEHLT_V1: gesperrt naehme dem Haus die Kuehlung; wo sie nie Netzstrom nehmen darf, bleibt es dabei. WP_GERAET_AUS_V1 (V166): sie ist schon aus; gesperrt schaltete sie gleich wieder aus, wenn der Mensch sie einschaltet
        for z_ in s['zeilen']:
            if z_['wort'] == 'gesperrt': z_['wort'] = 'normal'
    if isinstance(out.get('anhebung'), dict):   # DIREKT_PAAR_V1 (V128, E6): die Anhebung ohne Puffer -- nur die Absicht
        _ab_anhebung(s, out)
    if E.get('wp_min_anteil') or (E.get('direkt') or {}).get('min_anteil', 1.0) < 1.0: _ab_leistung(s, E, out)   # WP_STUFENLOS_V1 (V163)
    return s


def _ab_leistung(s, E, out):
    """WP_STUFENLOS_V1 (V163): die Leistung (W) in die freien Zeilen des Stellwegs sg_ready: leistung_w = wie der Plan, dazu die Grenzen, in denen der Treiber der
    Sonne folgt. Nur, wo die App der Waermepumpe die Leistung vorgibt; eine Zeile mit Netzstrom traegt keine (sie laeuft mit ihrer eigenen)."""
    R = out['R']; q = out['q']; a_ = out['anhebung'] if isinstance(out.get('anhebung'), dict) else {}
    for z in s['zeilen']:
        x_ = z.get('zusatz') or {}
        if z.get('wort') != 'frei' or x_.get('netz_erlaubt') is True:
            continue
        try:
            k = q.index(dt.datetime.fromisoformat(str(z.get('ab'))))
        except ValueError:
            continue
        if x_.get('anhebung') and a_.get('leistung_w'):
            w_, (lo_, hi_) = a_['leistung_w'][k], a_['grenzen_w']
        elif (R.get('wp_max_kw') or [0.0] * N)[k] > 0.0:
            w_, lo_, hi_ = (int(round(R[n_][k] * 1000.0)) for n_ in ('wp_pel_kw', 'wp_min_kw', 'wp_max_kw'))
        else:
            continue
        z['zusatz'] = dict(x_, leistung_w=w_, leistung_min_w=lo_, leistung_max_w=hi_)
        if E.get('wp_groesse') is None and not x_.get('anhebung'):   # ohne die Angabe aufnahme_kw rechnet der Plan mit der Referenz-Pumpe: wie stark sie hoechstens laeuft, sagt dann ihre eigene Zahl
            del z['zusatz']['leistung_max_w']
        ak_ = int(round((R.get('wp_akku') or [0.0] * N)[k] / DT_H * 1000.0))
        if ak_ > 0:   # so viel gibt ihr der Hausakku nach Plan: der Treiber zaehlt es wie Sonne
            z['zusatz']['leistung_akku_w'] = ak_


def _ab_anhebung(s, out):
    """DIREKT_PAAR_V1 (V128, E6): die Anhebung der Waermepumpe ohne Puffer in die Zeilen des Stellwegs sg_ready -- ein Viertel mit Anhebung traegt
    frei (Zusatz anhebung, netz_erlaubt nein: nur aus dem Ueberschuss), sonst bleibt die Zeile. Nur die Absicht; der Plan bleibt, wie er ist."""
    an = out['anhebung']['viertel']; q = out['q']
    for z in s['zeilen']:
        try:
            k = q.index(dt.datetime.fromisoformat(str(z.get('ab'))))
        except ValueError:
            continue
        if an[k] and z.get('wort') != 'frei':
            z['wort'] = 'frei'; z['zusatz'] = dict(z.get('zusatz') or {}, anhebung=True, netz_erlaubt=False)
            z['grund'] = 'Anhebung aus dem Ueberschuss (vorsichtig gerechnet)'


def _ab_stufe(e):
    """Die Stufe der Anhebung so, wie urlaub.yaml sie aus dem Text 'an +NN ...' liest (0..60)."""
    try:
        n = int(e[4:].split(' ')[0])
    except (ValueError, IndexError):
        n = 0
    return min(max(n, 0), 60)


def _ab_heizkurve(E, out, a):
    s = {'platz': 'haus', 'status': 'OK', 'zeilen': []}
    zs = {}
    for k in ('basis_soll', 'basis_von'):
        if a.get(k) is not None:
            zs[k] = a[k]
    u = a.get('urlaub')
    if isinstance(u, dict) and u.get('aktiv') and u.get('heizung') in (None, 'app'):   # URLAUB_ALLE_V1: sonst merkt sich der Treiber ein Vorheizen, das keins ist, und senkt nie mehr ab
        if 'bis' in u:
            zs['urlaub_bis'] = u['bis']
        if 'vorheizen_ab' in u:
            zs['vorheizen_ab'] = u['vorheizen_ab']
    if zs:
        s['zusatz'] = zs
    g = {}
    for neu, alt in (('aufheizen', 'aufheiz'), ('basis', 'basis')):
        if alt in a:
            g[neu] = a[alt]
    if g:
        s['grund'] = g
    e = a.get('estrich')
    if isinstance(e, str):
        an = e.startswith('an +')
        ab0 = iso(out['q'][0])
        # HEIZKURVE_ZWEI_VIERTEL_V1 (V163): die Zeile traegt bis zum Ende des naechsten Viertels, wie GERAET_ZWEI_VIERTEL_V1 (vt_09). Der naechste Plan kommt erst um
        # :07/:22/:37/:52; bis dahin fand der Treiber keine Zeile und stellte die Kurve zurueck (Referenzstandort 23.12.2026: 22-mal in einer Nacht statt 2-mal)
        s['zeilen'].append({'ab': ab0, 'bis': _ab_plus15(_ab_plus15(ab0)), 'wort': 'anheben' if an else 'normal', 'zusatz': {'stufe': _ab_stufe(e)} if an else {}, 'grund': e})
    return s


_AB_BAUER = {'hausakku': _ab_hausakku, 'ladeziel': _ab_ladeziel, 'd2': _ab_d2, 'sg_ready': _ab_sg_ready, 'heizkurve': _ab_heizkurve}


def _ab_gemeinsam(out, a, sw):
    """GEMEINSAM_TEXT_V1 (V167): hat die gemeinsame Rechnung entschieden (out oder Attribute: gemeinsam, status OK), traegt jede Zeile, fuer die ihre Entscheidung
    gilt, ihren Grund als fertigen Satz (Feld satz). Das Feld grund bleibt, die Treiber pruefen es. Ohne gemeinsam Byte fuer Byte wie vorher. Wirft nie."""
    try:
        g = (out.get('gemeinsam') if isinstance(out, dict) else None) or (a.get('gemeinsam') if isinstance(a, dict) else None)
        if g:
            from basis import gemeinsam_text
            gemeinsam_text.eintragen(sw, g, TZ)
    except Exception:   # eine Begruendung ist nie ein Grund, die Absicht zu verlieren
        pass


def _ab_teil_fehlt(platz, name):
    """TEIL_FEHLT_V1: der Stellweg eines gescheiterten Teils: da, aber FEHLER -- der Treiber stellt den Normalzustand, der Waechter nennt es (VORGABE_FEHLT_V1)."""
    return {'platz': platz, 'status': 'FEHLER: %s nicht gerechnet (Programmfehler)' % name, 'zeilen': []}


def _ab_geraete_fehlen(sw):
    """TEIL_FEHLT_V1: scheitert die Schleife der Geraete, bekommt jedes FEHLER. Wirft, wenn die Geraete unlesbar sind: dann weiss niemand, welche fehlen (keine Absicht)."""
    for gid, platz, g, _f in _gt_geraete():
        n = (g or {}).get('stellweg') or (_GT_DING_VOR + str(gid))
        if str(n).startswith(_GT_DING_VOR) or n in sw: sw[n] = _ab_teil_fehlt(platz, 'geraete_vorgabe')


def _ab_eigen_fehlt(sw, name):
    """TEIL_FEHLT_V1: auto und evcc_rahmen haben nur mit eigenem Steller einen Schluessel; genau dann bekommt er FEHLER. Wirft wie die Bauer, wenn der Standort unlesbar ist."""
    if hat('auto') and _VT_ANLAGE.stellweg(name).get('steller') == 'eigen': sw[name] = _ab_teil_fehlt('auto', name)


def absicht_bilden(E, out, a):
    """ABSICHT_V1: -> {fassung, verteiler, stand, status, plan_status, stellwege}. a = die Attribute NACH schoen_attrs (dieselben Texte, die nach HA
    gehen). Rechnet nichts neu, aendert E, out und a nicht. Wirft nie: ein Fehler -> status 'FEHLER: ...' und stellwege {}."""
    ab = {'fassung': _AB_FASSUNG, 'verteiler': VERSION, 'stand': None, 'status': 'OK', 'plan_status': None, 'stellwege': {}}
    try:
        ab['stand'] = a.get('stand') or iso(now_tz()); ab['plan_status'] = a.get('status')
        if not str(ab['plan_status']).startswith('OK'):   # ein Plan, den heute jeder stellende Leser verwirft, traegt keine Absicht
            ab['status'] = 'FEHLER: Plan nicht OK'
            return ab
        sw = {}
        for name, platz in _AB_PLATZ:
            if hat_platz(platz):   # ohne Ding am Platz kein Stellweg
                sw[name] = teil(name, lambda: _AB_BAUER[name](E, out, a), lambda: _ab_teil_fehlt(platz, name))
        teil('geraete_vorgabe', lambda: geraet_absicht(E, out, a, sw), lambda: _ab_geraete_fehlen(sw))   # GERAET_V1 (V139, vt_09_geraete.py): die Stellwege der Geraete; ohne Geraete am Standort kein neuer Schluessel
        teil('auto', lambda: ladepunkte_absicht(E, out, a, sw), lambda: _ab_eigen_fehlt(sw, 'auto'))   # LADEPUNKTE_V1 (V144): Stellweg auto nur mit Steller eigen; sonst kein Schluessel (wie V143)
        teil('evcc_rahmen', lambda: rahmen_absicht(E, out, a, sw), lambda: _ab_eigen_fehlt(sw, 'evcc_rahmen'))   # EVCC_RAHMEN_V1 (V145): Stellweg evcc_rahmen nur mit Steller eigen; sonst kein Schluessel (wie V143)
        teil('texte', lambda: _ab_gemeinsam(out, a, sw))   # GEMEINSAM_TEXT_V1
        for t_ in list(_TEILE_FEHL):   # TEIL_FEHLT_V1: was an einem gescheiterten Teil haengt, geht in den Normalzustand
            for n_ in _TEILE[t_][0]:
                if n_ in sw: sw[n_] = _ab_teil_fehlt((sw[n_] or {}).get('platz'), t_)
        txt_ = json.dumps(sw)   # gezaehlt wie geschrieben (absicht_ausgeben: ein Umlaut hat dort 6 Bytes)
        n = len(json.dumps(dict(ab, stellwege={}))) + len(txt_)
        if n > _AB_DATEI_MAX_B:   # ABSICHT_GROSS_V1
            sw = json.loads(txt_)
            for z_ in [z_ for k_, v_ in sw.items() if k_.startswith('ding_') and isinstance(v_, dict) for z_ in v_.get('zeilen') or []]:   # zuerst faellt weg, was nur angezeigt wird: die Begruendungen der Geraete
                if isinstance(z_.get('grund'), str): z_['grund'] = ''
            ab['ohne_begruendung'] = True   # daran sieht der Waechter, dass es eng wird, obwohl die Datei wieder kleiner ist
            n = len(json.dumps(dict(ab, stellwege=sw)))
            gr_ = {k_: len(json.dumps(v_)) for k_, v_ in sw.items()}
            for k_ in sorted(gr_, key=lambda x_: (not x_.startswith('ding_'), -gr_[x_], x_)):   # zuerst die Geraete, Akku und Heizung zuletzt
                if n <= _AB_DATEI_MAX_B: break
                sw[k_] = {'platz': (sw[k_] or {}).get('platz'), 'status': 'FEHLER: %d B, zu gro\u00df f\u00fcr die Absicht' % gr_[k_], 'zeilen': []}; n -= gr_[k_] - len(json.dumps(sw[k_]))
            txt_ = json.dumps(sw)
        ab['stellwege'] = json.loads(txt_)   # eine eigene Kopie: die Absicht teilt kein Objekt mit den Attributen des Plans
    except Exception as e_:
        ab['status'] = ('FEHLER: %s: %s' % (type(e_).__name__, e_))[:200]; ab['stellwege'] = {}
        if not ab.get('stand'):
            try:
                ab['stand'] = iso(now_tz())
            except Exception:
                pass
    return ab


def absicht_sensor(ab):
    """ABSICHT_GROSS_V1: die Absicht, wie sie als Attribute nach HA geht -> ab selbst, wenn sie passt; sonst eine Kopie ohne Gruende, dann ohne Zusaetze, dann nur Status und Woerter je
    Stellweg; gekuerzt nennt die volle Groesse. Kein Treiber liest den Sensor. Rein."""
    gross = lambda x_: len(json.dumps(x_, ensure_ascii=False).encode('utf-8'))
    n = gross(ab)
    if n <= _AB_MAX_B: return ab
    k = dict(json.loads(json.dumps(ab)), gekuerzt='%d B, ganz in %s' % (n, _AB_DATEI))
    for weg_ in ('satz', 'grund', 'zusatz'):
        for s_ in k['stellwege'].values():
            s_.pop(weg_, None)
            for z_ in s_.get('zeilen') or []: z_.pop(weg_, None)
        if gross(k) <= _AB_MAX_B: return k
    k['stellwege'] = {n_: {'status': str(s_.get('status'))[:40], 'woerter': '/'.join(str(z_.get('wort')) for z_ in (s_.get('zeilen') or [])[:8])} for n_, s_ in k['stellwege'].items()}
    return k if gross(k) <= _AB_MAX_B else dict(k, stellwege={})


def absicht_kurz(ab):
    """Eine Zeile fuers Terminal (ASCII): Status und je Stellweg die Woerter seiner Zeilen. Wirft nie."""
    try:
        sw = ab.get('stellwege') or {}
        t = ' . '.join('%s %s' % (n, '/'.join(str(z.get('wort')) for z in (s.get('zeilen') or [])) or '-') for n, s in sw.items())
        return ('ABSICHT %s . %d B . %s' % (ab.get('status'), len(json.dumps(ab, ensure_ascii=False).encode('utf-8')), t or 'keine Stellwege')).encode('ascii', 'replace').decode()[:300]
    except Exception as e_:
        return 'ABSICHT nicht zeigbar (%s)' % type(e_).__name__


def absicht_ausgeben(ha, ab, outdir):
    """Nur ein scharfer Lauf: die Absicht als Datei (atomar) und als eigener Sensor (Entity aus dem Katalog, erst hier aufgeloest; Zustand = Zahl
    der Zeilen, bei FEHLER unavailable; Attribute = die Absicht). -> eine Zeile; enthaelt 'FEHLER', wenn Datei oder Sensor nicht gingen. Wirft nie."""
    teile = []
    try:
        st_ = str(ab.get('status'))
        if st_ == 'FEHLER: Plan nicht OK':
            teile.append('keine Absicht: Plan nicht OK')
        elif st_ != 'OK':   # ein Fehler beim Bilden gehoert in den Fehlerkanal des Laufs (main druckt die Zeile nach stderr -> cron.log)
            teile.append(('Bilden %s' % st_)[:160])
    except Exception:
        pass
    try:
        pf = os.path.join(outdir, _AB_DATEI)
        with open(pf + '.neu', 'w', encoding='utf-8') as fh:
            json.dump(ab, fh, ensure_ascii=True, sort_keys=True); fh.write('\n'); fh.flush(); os.fsync(fh.fileno())
        os.replace(pf + '.neu', pf)
        teile.append('%s %d B' % (_AB_DATEI, os.path.getsize(pf)))
    except Exception as e_:
        teile.append(('Datei FEHLER %s: %s' % (type(e_).__name__, e_))[:120])
    try:
        eid = ent('aus.absicht')
        gut = str(ab.get('status')) == 'OK'
        zahl = sum(len(s.get('zeilen') or []) for s in (ab.get('stellwege') or {}).values())
        rc = ha.post_state(eid, zahl if gut else 'unavailable', dict(absicht_sensor(ab), friendly_name='Absicht (Verteiler)', icon='mdi:directions-fork'))
        teile.append('%s HTTP %s' % (eid, rc))
    except Exception as e_:
        teile.append(('Sensor FEHLER %s: %s' % (type(e_).__name__, e_))[:120])
    return ' . '.join(teile)


# ---------------- LADEPUNKTE_V1 (V144): Absicht des Stellwegs auto (aus vt_03 hierher: die Absicht steht nur in vt_08/vt_09) ----------------
_LP_AB_VIERTEL = 8        # LADEPUNKTE_V1: so viele Viertel traegt die Absicht des Stellwegs auto (2 h; die Frische der Absicht ist 30 min)
_LP_AB_FEST_KWH = 0.05    # LADEPUNKTE_V1: ab so viel fester Ladung (nicht nur PV-Ueberschuss) im Viertel heisst das Wort laden


def ladepunkte_absicht(E, out, a, sw):
    """LADEPUNKTE_V1: der Stellweg auto in der Absicht -- NUR wenn ihn an diesem Standort der eigene Treiber stellt (Steller eigen; sonst kein Schluessel,
    die Absicht bleibt wie V143). Je Viertel (die naechsten _LP_AB_VIERTEL) das Wort laden, wo der Plan das Auto fest laedt (nicht nur aus dem
    PV-Ueberschuss, dem evcc im Modus des Menschen selbst folgt), sonst frei; ab zwei Ladepunkten je Ladepunkt im Zusatz ladepunkte {nr: wort}.
    Der evcc-Treiber (EVCC_LADEPUNKTE_V1) macht aus laden den evcc-Modus now und aus frei den Modus des Menschen.
    Wirft nur, wenn der Standort unlesbar ist (absicht_bilden faengt es: Absicht FEHLER)."""
    if not _LADEPUNKTE or not hat('auto'):
        return
    if _VT_ANLAGE.stellweg('auto').get('steller') != 'eigen':
        return
    R = out['R']; q = out['q']; n_ = min(_LP_AB_VIERTEL, len(q))
    T = (out.get('auto_info') or {}).get('ladepunkte') if E.get('ladepunkte') else None
    zeilen = []
    for i in range(n_):
        z = {'ab': iso(q[i]), 'bis': iso(echt_plus(q[i], 15)), 'zusatz': {}}
        if T:
            lp = {str(t_['nr']): ('laden' if i < len(t_['fest']) and t_['fest'][i] > _LP_AB_FEST_KWH else 'frei') for t_ in T}   # Zweitpruefer Nr. 13: kurze Reihe wirft nicht
            z['zusatz'] = {'ladepunkte': lp}; z['wort'] = 'laden' if 'laden' in lp.values() else 'frei'
            z['grund'] = 'Plan l\u00e4dt fest: ' + (', '.join(t_['titel'] for t_ in T if lp[str(t_['nr'])] == 'laden') or '\u2013')
        else:
            fest_ = R['auto_netz'][i] + R['auto_akku'][i]
            z['wort'] = 'laden' if fest_ > _LP_AB_FEST_KWH else 'frei'
            z['grund'] = 'Plan l\u00e4dt fest %.2f kWh' % fest_ if z['wort'] == 'laden' else 'evcc folgt dem Modus des Menschen'
        zeilen.append(z)
    sw['auto'] = {'platz': 'auto', 'status': str(a.get('auto_status') or 'OK')[:120] if str(a.get('auto_status') or 'OK').startswith('OK') else 'FEHLER: %s' % str(a.get('auto_status'))[:110],
                  'zeilen': zeilen}


# ---------------- EVCC_RAHMEN_V1 (V145, Nutzer 19.12. 15:14 Rahmen-Modell): Absicht des Stellwegs evcc_rahmen ----------------
_RAHMEN_VIERTEL = 8       # so viele Viertel traegt die Absicht (2 h)
_RAHMEN_RUND_W = 100      # die Reserve in 100-W-Stufen (evcc speichert jeden neuen Wert: nicht je Watt neu schreiben)


def rahmen_absicht(E, out, a, sw):
    """EVCC_RAHMEN_V1: evcc laedt die Autos, die App gibt den Rahmen -- NUR mit Steller eigen am Stellweg evcc_rahmen (Vorgabe evcc: evcc behaelt
    seine eigenen Werte; ohne Eintrag kein Schluessel, die Absicht bleibt wie V143). Je Viertel das Wort rahmen mit
      reserve_w: die Leistung, die der Plan in diesem Viertel fuer eine STARTENDE Waermepumpe braucht (laeuft sie schon, misst evcc ihren Verbrauch
                 selbst -- eine Reserve dazu zaehlte doppelt); evcc laedt dann nur mit dem Rest der Sonne;
      prioritaet_soc: unter diesem Ladestand hat der Hausakku Vorfahrt vor dem Auto (auto_hart_pct des Plans, sonst fehlt der Schluessel).
    Der Treiber addiert reserve_w zur Reserve des Menschen, deckelt und hebt prioritySoc nur an (Treiber EvccRahmen im evcc-Treiber der Basis).
    Wirft nur, wenn der Standort unlesbar ist (absicht_bilden faengt es: Absicht FEHLER)."""
    if not hat('auto'):
        return
    if _VT_ANLAGE.stellweg('evcc_rahmen').get('steller') != 'eigen':
        return
    R = out['R']; q = out['q']; n_ = min(_RAHMEN_VIERTEL, len(q))
    deckel = float(_VT_ANLAGE.einstellung('evcc_reserve_max_w')[0])   # Einstellung je Standort (Katalog V39), der Treiber deckelt zusaetzlich hart
    lief = bool(E.get('sg4') and E.get('verdichter')); schaltet = _VT_ANLAGE.stellweg('sg_ready').get('steller') not in (None, 'niemand') and _sw_an('sg_ready')   # schaltet sie niemand oder ist sie eingetragen, aber noch nicht eingeschaltet, startet sie nicht nach dem Plan, und das Auto braucht keine Sonne abzugeben (sonst gaebe es sie in jedem geplanten Viertel ab)
    af = a.get('auto_frei') if isinstance(a.get('auto_frei'), dict) else {}
    hp = af.get('auto_hart_pct'); pg = gem_auto_zusatz(E)   # GEMEINSAM_AUTO_V1 (vt_15): je Ladepunkt laden (mit Preisgrenze) | nicht | egal
    ah = out.get('anhebung') if isinstance(out.get('anhebung'), dict) else {}; hebt = ah.get('viertel') or []; aw = ah.get('leistung_w') or [1000.0 * float((E.get('direkt') or {}).get('aufnahme_kw') or 0.0)] * len(hebt)   # ohne Puffer steht die Anhebung nicht in R['wp_an']
    zeilen = []
    for i in range(n_):
        startet = schaltet and wp_frei(out, i) and not (lief if i == 0 else bool(R['wp_an'][i - 1]))   # SELBST_HEIZT_V1: ihr eigener Regler startet auch ohne Ueberschuss
        w = int(round(min(max(0.0, R['wp_el'][i]) * 4000.0, deckel) / _RAHMEN_RUND_W) * _RAHMEN_RUND_W) if startet else 0
        if schaltet and i < len(hebt) and hebt[i] and not (E.get('verdichter') if i == 0 else hebt[i - 1]): w = max(w, int(round(min(max(0.0, aw[i]), deckel) / _RAHMEN_RUND_W) * _RAHMEN_RUND_W))   # RAHMEN_ANHEBUNG_V1: sonst naehme das Auto die Sonne, auf die die Anhebung wartet
        z = {'reserve_w': w}
        if isinstance(hp, (int, float)) and not isinstance(hp, bool) and 0 <= hp <= 100:
            z['prioritaet_soc'] = int(round(hp))
        if pg: z['preisgrenzen'] = pg
        zeilen.append({'ab': iso(q[i]), 'bis': iso(echt_plus(q[i], 15)), 'wort': 'rahmen', 'zusatz': z,
                       'grund': ' . '.join(x for x in (('W\u00e4rmepumpe startet: %d W f\u00fcrs Haus frei' % w) if w else '', gem_auto_satz(E)) if x) or 'keine Reserve n\u00f6tig'})
    st_ = str(a.get('status') or 'OK')
    sw['evcc_rahmen'] = {'platz': 'auto', 'status': 'OK' if st_.startswith('OK') else 'FEHLER: %s' % st_[:110], 'zeilen': zeilen}
