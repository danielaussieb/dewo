# -*- coding: ascii -*-
# ---------------- GEPLANT_GERAETE_V1 (V166): was der Plan je Geraet ueber die naechsten zwei Viertel hinaus weiss ----------------
# Der Zeitplan der Seite zeigt alles Eingeplante aus einer Liste (basis/geplant.py). Fast alles steht schon in den Reihen des Plans und in der Absicht. Nur wo eine
# Regel den ganzen Fahrplan rechnet, der Absicht aber nur das laufende und das naechste Viertel gibt, ginge er verloren -- den nennt dieser Teil (attr.geplant_geraete).
# Rechnet nichts neu, aendert E, out und die Absicht nicht. Eine neue Regel, die weiter vorausplant, traegt ihre Funktion in _GP_VORAUS ein; steuert sie nur fuers
# laufende Viertel, ihren Grund in _GP_OHNE. Fehlt beides, wird geplant_gate.py rot.


def _gp_viertel(q, an, was=None):
    """[bool je Viertel] -> [[ab, bis], ...] der zusammenhaengenden Viertel"""
    L, k = [], 0
    n = min(len(q), len(an))
    while k < n:
        if not an[k]:
            k += 1; continue
        j = k
        while j < n and an[j]:
            j += 1
        L.append([iso(q[k]), _ab_plus15(iso(q[j - 1]))]); k = j
    return L


def _gp_stromheizung(E, out, g):
    a_ = (E.get('stromheizung') or {}).get(g.get('stellweg'))
    if a_ is None:
        return None
    return ('laedt' if a_.get('bauart') == 'speicher' else 'laeuft'), _gp_viertel(out['q'], a_.get('voraus') or [])


def _gp_wasser(E, out, g):   # WARMWASSER_PLAN_V1
    a_ = (E.get('wasser') or {}).get(g.get('stellweg'))
    return None if a_ is None or a_.get('fehler') else ('laedt', _gp_viertel(out['q'], a_.get('voraus') or []))


def _gp_ww_wp(E, out, g):   # wann der Plan genug uebrig hat (nach der Heizungs-Waermepumpe); mehr Sonne als vorhergesagt nimmt sie trotzdem (WW_WP_V2)
    ein = ((((g.get('woraus') or {}).get('gern') or {}).get('ueberschuss') or {}).get('ein_w') or [None])[0]
    return None if isinstance(ein, bool) or not isinstance(ein, (int, float)) else ('laeuft', _gp_viertel(out['q'], [_gt_rest_w(E, out, k_) >= ein for k_ in range(len(out['R']['export']))]))


def _gp_heizstab(E, out, g):   # nach der Waermepumpe (HEIZSTAB_WEICHT_V1), wie _gt_heizstab
    an = out.get('anhebung') if isinstance(out.get('anhebung'), dict) else {}
    return 'laeuft', _gp_viertel(out['q'], [float(x_) * 4.0 >= 0.05 for x_ in (an.get('heizstab_kwh') or out['R'].get('ohm') or [])])


def _gp_heizstab_frei(E, out, g):   # HEIZSTAB_FREIGABE_V1: gesperrt, solange ein Auto mit Sonne laedt
    an = out.get('anhebung') if isinstance(out.get('anhebung'), dict) else {}
    return 'laeuft', _gp_viertel(out['q'], [float(x_) * 4.0 >= 0.05 and not _gt_auto_sonne(out, k_, g) for k_, x_ in enumerate(an.get('heizstab_kwh') or out['R'].get('ohm') or [])])


def _gp_ueberschuss(E, out, g):   # UEBERSCHUSS_V1: was die Waermepumpe nimmt, zaehlt nicht
    if _gt_nimmt_ueberschuss(g) is None: return None
    an = _gt_ue_plan(E, out, g)   # dieselbe Verteilung wie in der Absicht
    return 'laeuft', _gp_viertel(out['q'], an)


_GP_VORAUS = {'wasser': _gp_wasser, 'nachtspeicher': _gp_stromheizung, 'stromheizung_raum': _gp_stromheizung, 'stromheizung_thermostat': _gp_stromheizung,
              'ww_waermepumpe': _gp_ww_wp, 'heizstab_ww': _gp_heizstab, 'heizstab_stufenlos': _gp_heizstab, 'heizstab_freigabe': _gp_heizstab_frei,
              'eigener_schalter': _gp_ueberschuss, 'pool_entfeuchter': _gp_ueberschuss}
_GP_OHNE = {'heizkoerper_elektrisch': 'folgt der Stufe des Plans fuer jetzt und dem Raumfuehler', 'luefter_abwaerme': 'folgt den Temperaturen, der Plan gibt nur frei'}


_GP_KARTE = ('ding', 'name', 'weg', 'stellt', 'ab', 'verlauf', 'laeufe', 'nachheizen', 't_c', 't_quelle', 'reicht_bis', 'hoch_c', 'unter_c', 'warm', 'warm_c', 'profil', 'verbrauch_kwh_tag', 'strom_kwh_tag', 'strom_tage', 'verbrauch_aus', 'verbrauch_quelle', 'hygiene', 'fehler')


def wasser_karte(E):
    """WW_KARTE_V1 (Paket 58): je Warmwassergeraet, was die Karte Warmwasser der Seite zeigt -> Liste oder None (kein solches Geraet). Rechnet nichts. Wirft nie."""
    L = [dict({'ding': str(sw)[len(_GT_DING_VOR):] if str(sw).startswith(_GT_DING_VOR) else sw}, **{k: a[k] for k in _GP_KARTE if a.get(k) is not None}) for sw, a in sorted((E.get('wasser') or {}).items()) if isinstance(a, dict)]
    return L or None


_GP_LEGIO_KARENZ_H = 24   # so lange nach der Frist meldet niemand: am letzten Tag laeuft er noch


def legio_offen(E, jetzt):
    """LEGIO_MELDEN_V1 (Paket 58): die Laeufe gegen Legionellen, die ausbleiben oder nicht heiss genug werden -> [{name, seit, grund kalt | offen}] fuer den Waechter (Attribut legionellen_offen); nur was
    die App selbst schaltet. E['legio_frist'] traegt _gt_frist ein (Schaltung nur gegen Legionellen), den Speicher im Plan kennt E['wasser']."""
    L = [dict(x) for x in E.get('legio_frist') or []]
    for a in (E.get('wasser') or {}).values():
        h = a.get('hygiene') if isinstance(a, dict) and a.get('stellt') else None
        if h:
            L.append({'name': a.get('name'), 'seit': h.get('frist'), 'grund': 'kalt' if h.get('nicht_erreicht') else 'offen'})
    return [x for x in L if x.get('seit') and (x['grund'] == 'kalt' or parse_iso(x['seit']) + dt.timedelta(hours=_GP_LEGIO_KARENZ_H) < jetzt)]


def geplant_geraete(E, out):
    """-> {fassung, status, liste [{ding, stellweg, platz, was, fenster [[ab, bis], ...]}]}. Wirft nie."""
    r = {'fassung': 'GEPLANT_GERAETE_V1', 'status': 'OK', 'liste': []}
    dazu = lambda was, F, **k: r['liste'].append(dict({'ding': None, 'stellweg': None, 'platz': None}, was=was, fenster=F, **k))
    try:
        an = out.get('anhebung')
        if isinstance(an, dict) and any(an.get('viertel') or []):   # DIREKT_PAAR_V1: die Anhebung ohne Puffer steht in keiner Reihe
            dazu('laeuft', _gp_viertel(out['q'], an['viertel']), platz='waermepumpe')
        for e_ in E.get('lieferplaene') or []:   # der ganze Lieferplan jedes Zusatzakkus (delta2.viertel nennt nur acht Viertel)
            k_ = set((out.get('liefer_viertel') or {}).get(str(e_.get('id'))) or [])
            if k_ or isinstance(e_.get('plan'), dict):
                dazu('versorgt', _gp_viertel(out['q'], [i_ in k_ for i_ in range(len(out['q']))]), ding=e_.get('id'), platz=e_.get('platz'))
        weg = _gt_weg(E, out.get('jetzt') or out['q'][0])   # URLAUB_ALLE_V1: was in der Abwesenheit steht, ist auch nicht eingeplant
        for gid, platz, g, fehler in _gt_geraete():
            if fehler is not None:
                continue
            zi_ = g.get('ziel') if isinstance(g.get('ziel'), dict) else {}
            if zi_.get('art') in ('einmal', 'frist') and _gt_regel(g) is None:   # wie vt_09: hier entscheidet das Ziel, nicht die Vorlage; Start und Ende stehen in der Absicht
                continue
            sw_ = g.get('stellweg') or (_GT_DING_VOR + str(gid))
            sp_ = zi_.get('speicher')
            if sp_ is not None:   # NACHLADEN_V1: die ganzen Nachlade-Zeilen des Speichers
                dazu('laedt', [list(z_[:2]) for z_ in ((out.get('nachlade_zeilen') or {}).get(str(sp_)) or [])], ding=gid, stellweg=sw_, platz=platz)
                continue
            f_ = _GP_VORAUS.get(_gt_regel(g))
            try:
                x_ = f_(E, out, dict(g, stellweg=sw_)) if f_ is not None else None
            except Exception as e_:   # ein kaputtes Geraet nimmt den anderen nichts
                x_ = None; r['status'] = ('FEHLER: %s: %s: %s' % (gid, type(e_).__name__, e_))[:160]
            if x_ is not None:
                f_ = _gt_aus_fenster(E, g, weg, sw_)
                if f_ is not None:
                    x_ = x_[0], _gp_viertel(out['q'], [any(parse_iso(a_) <= t_ < parse_iso(b_) for a_, b_ in x_[1]) and not (max(t_, out.get('jetzt') or t_) >= f_[1] and t_ < f_[2]) for t_ in out['q']])
                dazu(x_[0], x_[1], ding=gid, stellweg=sw_, platz=platz)
    except Exception as e_:
        r['status'] = ('FEHLER: %s: %s' % (type(e_).__name__, e_))[:160]
    return r
