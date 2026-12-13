# ---------------- V139 (12.12.2026, Bau 1 Geraetekern BAU_2026-12-51, Strang C Planer): GERAET_V1 -- die Absicht je Geraet ----------------
# Vertrag: GERAET_V1.md par. 3 (eingefroren 12.12.2026). Ein Geraet ist ein Ding des Standorts mit einem Block geraet. Der Planer gibt je Geraet die
# Absicht in ~/verteiler/absicht.json (ABSICHT_V1 erweitert), gebildet aus dem fertigen Plan -- nichts wird neu gerechnet:
#   - Geraet ohne geraet.stellweg: Stellweg ding_<id> (Platz des Dings, auch null), eine Zeile fuer das laufende Viertel, das Wort nach der Vorlage
#     (eine Funktion je Vorlage, keine je Standort): heizkoerper_elektrisch aus waerme_signal.stufe des Plans (0 aus, 1 gern, >= 2 vorladen);
#     luefter_abwaerme gern, wenn der Plan in 48 h mindestens woraus.gern.export_min_kwh (Vorgabe 5) Einspeisung rechnet -- dieselbe Zahl wie der
#     Zustand von sensor.verteiler (main: round(sum(out['R']['export']), 2), Leser heute luefter_ueberschuss.yaml) --, sonst frei; jede andere frei.
#   - Geraet am Stellweg heizkurve: die Zeile bleibt Wort fuer Wort; dazu zusatz absenken (null oder {wert -100, ab, bis} = das Urlaubs-Fenster
#     [Urlaub ab - Absenken vor Beginn, Vorheizen ab), gerechnet wie urlaub.yaml aus den Werten, die lese_urlaub (vt_01) schon liest: E['urlaub'])
#     und das Wort absenken, wenn jetzt im Fenster liegt und die Zeile keine Anhebung traegt (d = 0).
#   - Geraet an einem anderen Stellweg des Katalogs (Waermepumpe an sg_ready, Steller eigen in Bau 1): nichts.
#   - je Geraet geraet.rang als zusatz rang am Stellweg (Auskunft; der Haushalt steht vor allen Geraeten -- zu verteilen gibt es hier nichts, die
#     Reserve rechnet der Treiber).
# Ohne Geraete am Standort kein neuer Schluessel: Plan, sensor.verteiler und Absicht wie V138 (Gate ein/claude/v139_gleich.py an jedem Eingang).
# Gelesen an EINER Stelle (_gt_geraete): die Dinge mit Block geraet, je Geraet basis.anlage.geraet(id) (ANLAGE_V21: Vorlage tief gemischt), ohne diese
# Funktion der rohe Block. Ein Fehler an einem Geraet (auch sein Befund in basis.anlage) kippt nur dessen Stellweg (status FEHLER, keine Zeilen -> der
# Treiber faellt auf den Normalzustand); _gt_geraete wirft wie dinge() -- dann warf schon hat_platz in absicht_bilden (die ganze Absicht FEHLER wie bisher).
# Die Konstanten tragen einen Unterstrich vorn: der Eingangs-Mitschnitt (vt_02 mitschnitt) nimmt GROSS ohne Unterstrich als 'schalter'.
# Rueckweg: verteiler.py V138 (ein --zurueck); das Teil allein: die Zeile geraet_absicht(...) in absicht_bilden (vt_08) heraus.
_GT_FASSUNG = 'GERAET_V1'
_GT_DING_VOR = 'ding_'           # GERAET_V1 par. 1: der Stellweg eines Geraets ohne Katalog-Stellweg heisst ding_<id> (ANLAGE_V20 DING_VOR)
_GT_EXPORT_MIN_KWH = 5.0         # Vorgabe von woraus.gern.export_min_kwh (luefter_ueberschuss.yaml: emin 5.0)
_GT_ABSENKEN_WERT = -100         # urlaub.yaml schreibt im Fenster den Wunsch -100 (URLAUB_SCHIEBER in vt_01)
_GT_UAB_LEER = 9999999999.0      # urlaub.yaml: uab = timestamp | float(9999999999) -- ohne 'Urlaub ab' nie aktiv
_GT_AUSLAUF_H = 6.0              # urlaub.yaml: urlaub_auslauf_h | float(6)
_GT_VORHEIZ_H = 12.0             # urlaub.yaml: urlaub_vorheiz_h | float(12)
_GT_TAGE = 31                    # urlaub.yaml: bis <= jetzt + 31 * 86400


def _gt_geraete():
    """GERAET_V1: die Geraete dieses Standorts -> [(id, platz, geraet, fehler)] in der Reihenfolge der Dinge -- die EINE Lesestelle. Je Ding mit einem
    Block geraet (dict, basis.anlage.dinge()): kennt basis.anlage geraet(id) (ANLAGE_V21: der Block mit der Vorlage tief gemischt, stellweg gesetzt,
    je Geraet sein eigener Befund), gilt dessen Eintrag; ein Befund (KeyError, ValueError) ist fehler (die Ausnahme) und betrifft nur dieses Geraet
    (dann gilt fuer den Namen des Stellwegs der rohe Block). Ohne geraet() der rohe Block. Wirft wie dinge()."""
    L = []; mit = hasattr(_VT_ANLAGE, 'geraet')
    for d in _VT_ANLAGE.dinge():
        roh = d.get('geraet')
        if not isinstance(roh, dict):
            continue
        g, f = roh, None
        if mit:
            try:
                g = _VT_ANLAGE.geraet(d.get('id'))
            except (KeyError, ValueError) as e_:
                g, f = roh, e_
        L.append((d.get('id'), d.get('platz'), g, f))
    return L


def _gt_rang(g):
    """geraet.rang als ganze Zahl, sonst None (dann kein zusatz rang)."""
    r = g.get('rang')
    return r if isinstance(r, int) and not isinstance(r, bool) else None


def _gt_zahl(x):
    return ('%g' % x) if isinstance(x, (int, float)) else str(x)


def _gt_zeile(out, wort, grund, zusatz=None):
    """Eine Zeile fuer das laufende Viertel des Plans (ab = erstes Viertel, bis = sein Ende) wie die Zeilen der anderen Stellwege."""
    ab0 = iso(out['q'][0])
    return {'ab': ab0, 'bis': _ab_plus15(ab0), 'wort': wort, 'zusatz': dict(zusatz or {}), 'grund': grund}


def _gt_heizkoerper(E, out, a, g):
    """Vorlage heizkoerper_elektrisch: die Stufe aus waerme_signal.stufe des Plans (PLAN_SPIEGEL_V1, vt_03): 0 -> aus, 1 -> gern, >= 2 -> vorladen.
    Ohne Stufe im Plan wirft es (der Stellweg traegt dann FEHLER)."""
    ws = a.get('waerme_signal')
    st = ws.get('stufe') if isinstance(ws, dict) else None
    if isinstance(st, bool) or not isinstance(st, int):
        raise ValueError('waerme_signal.stufe %r im Plan (%s)' % (st, a.get('plan_spiegel_status')))
    gr = str(ws.get('text') or 'waerme_signal %d' % st)
    if st <= 0:
        return _gt_zeile(out, 'aus', gr, {'grund': gr})
    return _gt_zeile(out, 'gern' if st == 1 else 'vorladen', gr)


def _gt_luefter(E, out, a, g):
    """Vorlage luefter_abwaerme: gern, wenn die Einspeisung des Plans in 48 h (= Zustand von sensor.verteiler) >= woraus.gern.export_min_kwh, sonst frei."""
    emin = ((g.get('woraus') or {}).get('gern') or {}).get('export_min_kwh')
    if emin is None:
        emin = _GT_EXPORT_MIN_KWH
    if isinstance(emin, bool) or not isinstance(emin, (int, float)):
        raise ValueError('woraus.gern.export_min_kwh %r: erwartet eine Zahl (einen Verweis liest der Planer nicht)' % (emin,))
    e = round(sum(out['R']['export']), 2)   # dieselbe Zahl wie der Zustand von sensor.verteiler (main, post_state)
    gr = 'Plan: %s kWh Einspeisung in 48 h (gern ab %s kWh)' % (_gt_zahl(e), _gt_zahl(emin))
    return _gt_zeile(out, 'gern' if e >= emin else 'frei', gr)


def _gt_frei(E, out, a, g):
    """Jede andere Vorlage: frei (keine Freigabe der Stufe gern; noetig nach der Regel des Geraets)."""
    return _gt_zeile(out, 'frei', 'Vorlage %s: keine Regel des Planers (Bau 1)' % g.get('vorlage'))


_GT_REGEL = {'heizkoerper_elektrisch': _gt_heizkoerper, 'luefter_abwaerme': _gt_luefter}   # GERAET_V1 par. 3: eine Funktion je Vorlage


def _gt_ts(s):
    """as_timestamp(s, 0) wie in urlaub.yaml: ISO-Zeit -> Sekunden, sonst 0."""
    try:
        return dt.datetime.fromisoformat(str(s)).timestamp()
    except (TypeError, ValueError, OverflowError):
        return 0.0


def _gt_iso_s(ts):
    return dt.datetime.fromtimestamp(ts, TZ).isoformat(timespec='seconds')


def _gt_fenster(E, out, a):
    """Das Urlaubs-Fenster genau wie urlaub.yaml (Variablen jetzt, bis, uab, beg, aktiv, vh, vab) -> (aktiv, beg, vab, jetzt) in Sekunden.
    Die Helfer (input_datetime.urlaub_bis/urlaub_ab, input_number.urlaub_auslauf_h/urlaub_vorheiz_h) aus E['urlaub'] (lese_urlaub, vt_01: einmal je
    Lauf gelesen, keine zweite Lesung); vorheizen_ab aus dem Attribut urlaub des Plans, nur bei gleicher Ankunft."""
    u = E.get('urlaub') if isinstance(E.get('urlaub'), dict) else {}
    j = out.get('jetzt') or dt.datetime.fromisoformat(str(a.get('stand')))
    jetzt = j.timestamp()
    bis = float(u['bis_ts']) if u.get('bis_ts') is not None else 0.0          # bis: timestamp | float(0)
    uab = float(u['ab_ts']) if u.get('ab_ts') is not None else _GT_UAB_LEER   # uab: timestamp | float(9999999999)
    aus_h = float(u['auslauf_h']) if u.get('auslauf_h') is not None else _GT_AUSLAUF_H
    vh = float(u['vorheiz_h']) if u.get('vorheiz_h') is not None else _GT_VORHEIZ_H
    beg = uab - aus_h * 3600
    aktiv = bis > jetzt and bis <= jetzt + _GT_TAGE * 86400 and uab < bis
    ruck = bis - vh * 3600
    vab = ruck
    ua = a.get('urlaub')
    if isinstance(ua, dict) and ua.get('aktiv') and _gt_ts(ua.get('vorheizen_ab')) > 0 and int(_gt_ts(ua.get('bis'))) == int(bis):
        vab = min(_gt_ts(ua.get('vorheizen_ab')), ruck)
    return aktiv, beg, vab, jetzt


def _gt_heizkurve(E, out, a, s):
    """Das Geraet am Stellweg heizkurve: jede Zeile behaelt Wort und Zusaetze, dazu zusatz absenken (null | {wert, ab, bis}); das Wort absenken, wenn
    jetzt im Fenster [beg, vab) und d = 0 (keine Anhebung). Aendert s."""
    aktiv, beg, vab, jetzt = _gt_fenster(E, out, a)
    fe = {'wert': _GT_ABSENKEN_WERT, 'ab': _gt_iso_s(beg), 'bis': _gt_iso_s(vab)} if aktiv else None
    im = aktiv and beg <= jetzt < vab
    for z in s.get('zeilen') or []:
        d = (z.get('zusatz') or {}).get('stufe', 0) if z.get('wort') == 'anheben' else 0
        z['zusatz'] = dict(z.get('zusatz') or {}, absenken=None if fe is None else dict(fe))
        if im and d == 0:
            z['wort'] = 'absenken'


def _gt_fehler(e_):
    return ('FEHLER: Geraet: %s: %s' % (type(e_).__name__, e_))[:120]


def geraet_absicht(E, out, a, sw):
    """GERAET_V1: die Stellwege der Geraete in sw (die Stellwege von absicht_bilden, vt_08) -- ding_<id> je Geraet ohne eigenen Stellweg, Zusatz und
    Wort absenken am Stellweg heizkurve, zusatz rang. Ohne Geraete am Standort aendert es nichts. Ein Fehler an einem Geraet: nur dessen Stellweg
    FEHLER. Wirft nur, wenn die Lesestelle wirft (wie dinge())."""
    for gid, platz, g, fehler in _gt_geraete():
        rang = _gt_rang(g); name = g.get('stellweg') or (_GT_DING_VOR + str(gid))
        if not str(name).startswith(_GT_DING_VOR):   # ein Stellweg des Katalogs: nur heizkurve hat eine Regel (sg_ready: Steller eigen in Bau 1, nichts)
            s = sw.get(name) if name == 'heizkurve' else None
            if s is None:
                continue
            try:
                if fehler is not None:
                    raise fehler
                if g.get('fassung') != _GT_FASSUNG:
                    raise ValueError('fassung %r statt %s' % (g.get('fassung'), _GT_FASSUNG))
                _gt_heizkurve(E, out, a, s)
            except Exception as e_:
                s['status'] = _gt_fehler(e_)
            if rang is not None:
                s['zusatz'] = dict(s.get('zusatz') or {}, rang=rang)
            continue
        s = {'platz': platz, 'status': 'OK', 'zeilen': []}
        try:
            if fehler is not None:
                raise fehler
            if g.get('fassung') != _GT_FASSUNG:
                raise ValueError('fassung %r statt %s' % (g.get('fassung'), _GT_FASSUNG))
            s['zeilen'].append(_GT_REGEL.get(g.get('vorlage'), _gt_frei)(E, out, a, g))
        except Exception as e_:
            s['status'] = _gt_fehler(e_); s['zeilen'] = []
        if rang is not None:
            s['zusatz'] = {'rang': rang}
        sw[name] = s
