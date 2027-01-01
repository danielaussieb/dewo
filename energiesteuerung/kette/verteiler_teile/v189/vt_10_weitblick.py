# ---------------- WEITBLICK_V1 (V146, 19.12.2026, Thread D) -- EIN Horizont ueber mehrere Tage fuer alle ----------------
# Betreiber 19.12. 15:28: "das wuerde ich als ne starke regel fuer alles mitnehmen wollen", 15:30: "der umbau sollte mit rein", 15:30:55: "spielt da
# temperatur oder niederschlag (schnee?) auch gleich ne rolle mit". Bis V145 sah der Plan 48 h fein; hinter dem Plan-Ende rechnete jeder Leser fuer
# sich (WEITSICHT 3 Tage mit dem Waermebedarf der letzten 24 h, AKKU_WEITSICHT 24 h, RESERVE_WEIT 4 Tage, GER_LANG/Sterne/Sauna bis 7 Tage), jeder aus
# PLAN48 tage + profil_kw, keiner mit Temperatur oder Schnee. Jetzt EINE Quelle:
#  (1) SCHNEE_V1 -- schnee_anwenden(): der Waermeplan (waermefelder WEITBLICK_V1) liefert je Stunde den PV-Faktor fuer Module unter Schnee (aus
#      Schneefall, Schneehoehe, Temperatur und Einstrahlung derselben Open-Meteo-Antwort). Er wirkt EINMAL an der Quelle, ab der naechsten vollen
#      Stunde, auf plan_pv_w, plan_pv_w_roh, plan_tage und die Solarthermie des Waermeplans (wf_solar, wf_solar_brutto) -- damit sehen Plan, Ladeziel, Reserve, Weitsicht, Geraete, Sterne und Sauna dieselbe PV.
#      Welche Fassung: hat heute die Messung schon >= SCHNEE_FREI_R der Prognose geliefert (PV_HEUTE r), sind die Module jetzt frei ('h_frei',
#      nur kuenftiger Neuschnee bedeckt), sonst 'h' (Start nach der Schneehoehe). Nur nach unten (die gefaehrliche Richtung ist zu viel PV).
#  (2) weitblick(): die Tage heute bis +6 in einer Liste -- je Tag PV, Haushalt und Ueberschuss je Stunde (im Plan aus dem fertigen Plan: was nach
#      Akku, WP und Heizstab noch eingespeist wuerde; danach aus der verlaengerten Reihe reihe_lang = weit_reihe), Preis je Stunde nur, wo Tibber
#      ihn kennt, Waermebedarf und Tagesmittel aus dem Waermeplan (Temperatur), Schnee-Faktor, Guete fein/prognose/grob. E['weitblick'] traegt alles
#      (Leser im selben Lauf: Aufgabe mit Frist, Thread C), nach HA geht eine knappe Fassung im Sensor der Woche.
#  (3) WEIT_BEDARF_V1 -- WEITSICHT (vt_02) nimmt den Bedarf der Folgetage aus der Temperatur (weit_tage) statt der letzten 24 h; fehlt ein Tag,
#      wie V145.
# Gemessen vor dem Bau (Open-Meteo-Archiv Referenzstandort 10/2020-04/2026, Tagesmodell mit Puffer 130 kWh, Akku 9 kWh, ~20 kWp, Ladung 89 kWh): 7 statt
# 48 h aendern Holzgaenge je Winter um -1..+2 und Holz um < 1 % -- Puffer und Akku reichen im Winter keine 2 Tage. Der Hebel ist der Schnee
# (21-61 Tage mit >= 1 cm am Boden je Winter Nov-Mar, davon 11-44 mit >= 10 kWh PV-Prognose) und die Leser mit Frist ueber Tage. Gesetzt, nicht
# gemessen: SCHNEE_FREI_R 0,6; die Schmelzgrenzen stehen im Waermeplan. Widerlegt: (a) ein Tag mit Schnee-Faktor 0,1 im Plan, an dem die PV mehr als
# die Haelfte der Rohprognose liefert (Kanal: schnee.status gegen pv_faktor.heute_status) -> Schmelzgrenzen herunter; (b) ein Folgetag, dessen
# Waermebedarf um mehr als 25 % vom Waermeplan des Tages selbst abweicht -> Verhaeltnis statt Heizgerade.
# Wirft nie: ein Fehler -> status FEHLER, der Plan wie ohne Weitblick. Rueckweg: sed -i 's/^WEITBLICK = True/WEITBLICK = False/' (Liste aus),
# 's/^SCHNEE = True/SCHNEE = False/' (kein Abschlag), 's/^WEIT_BEDARF = True/WEIT_BEDARF = False/' (WEITSICHT wie V145) in diesem Teil.
WEITBLICK = True
SCHNEE = True
WEIT_BEDARF = True
WEITBLICK_TAGE = 7           # heute + 6, wie WETTER_TAGE des Waermeplans und SAUNA_WOCHE_TAGE
SCHNEE_FREI_R = 0.6          # heute gemessen / Prognose bisher ab dem gilt: die Module sind jetzt frei
WEIT_GUETE_PROGNOSE_TAGE = 3  # bis heute + 3 'prognose', danach 'grob' (die Tage im Plan 'fein')


def schnee_faktoren(ws, fassung):
    """SCHNEE_V1: weit_schnee[fassung] -> {datum: [24 Faktoren]}. Knapp ('0' bedeckt = rest, '1' frei, 24 Zeichen) oder Liste von 24 Zahlen 0..1.
    Wirft bei Unlesbarem (der Aufrufer faengt)."""
    rest = float(ws.get('rest', 0.1))
    if not 0.0 <= rest <= 1.0:
        raise ValueError('weit_schnee.rest %s' % rest)
    je = {}
    for d_, v_ in (ws.get(fassung) or {}).items():
        dt.date.fromisoformat(d_)
        if isinstance(v_, str) and len(v_) == 24 and set(v_) <= {'0', '1'}:
            je[d_] = [rest if c == '0' else 1.0 for c in v_]
        elif isinstance(v_, list) and len(v_) == 24 and all(0.0 <= float(x) <= 1.0 for x in v_):
            je[d_] = [float(x) for x in v_]
        else:
            raise ValueError('weit_schnee.%s.%s unlesbar' % (fassung, d_))
    return je


SCHNEE_UEBERALL = True   # SCHNEE_UEBERALL_V1 (26.12.2026, Betreiber: 'wetter ... bei jedem standort sauber mit drin?'): Schnee auf den Modulen auch in Haeusern ohne Puffer.
SCHNEE_VORRAT_H = 48     # aus dem Vorrat (Wetterdienst weg) gilt eine Schneevorhersage hoechstens so lange, danach sagt sie zu wenig
SCHNEE_ALT_H = 6         # aelter als so viele Stunden sagt der Waermeplan nichts mehr ueber den Schnee. Rueckweg: SCHNEE_UEBERALL = False (wie bis dahin ohne Schnee-Angabe)


def schnee_ohne_puffer(ha, pv, jetzt):
    """SCHNEE_UEBERALL_V1: nur die Schnee-Angabe des Waermeplans, fuer ein Haus ohne Puffer, aber mit PV -> dict fuer schnee_anwenden oder None. Ohne weit_tage und ohne Bedarf:
    an der Waermerechnung aendert sich dort nichts. Ohne frischen Waermeplan nennt der Status den Grund, der Plan rechnet wie ohne Schnee. Wirft nie."""
    if not (SCHNEE_UEBERALL and pv):
        return None
    try:
        z = ha.state(ent('aus.waermeplan_48h')); b = z.get('attributes') or {}
        if str(z.get('state')) in ('unknown', 'unavailable') or (jetzt - parse_iso(b['publiziert_um'])).total_seconds() > SCHNEE_ALT_H * 3600:
            return {'weit_status': 'kein frisches Wetter'}
        if float(b.get('wetter_alter_h') or 0.0) > SCHNEE_VORRAT_H:
            return {'weit_status': 'Vorhersage zu alt'}
        return {k: b[k] for k in ('weit_schnee', 'weit_status') if k in b}
    except Exception:
        return {'weit_status': 'kein frisches Wetter'}


PV_SCHNEE = True         # PV_SCHNEE_V1 (26.12.2026, Betreiber 11:38: wie lange der Schnee liegt, ist je PV-Flaeche sehr unterschiedlich): kennt die App die Modulflaechen, fuehrt sie je Flaeche
#                          einen eigenen Schneestand, mit Messwert auch aus der Messung (basis/pv_schnee.py, dort EID), und legt Ertrag mit / ohne Schnee je Stunde ab. Der gilt hier fuer die PV
#                          statt der einen Decke des Waermeplans; die Solarthermie bleibt bei dieser. Rueckweg: sed -i 's/^PV_SCHNEE = True/PV_SCHNEE = False/'
PV_SCHNEE_ALT_H = 3.0    # so alt darf der Stand sein (die App legt ihn alle fuenf Minuten neu)


def pv_schnee_lesen(ha, pv, jetzt):
    """PV_SCHNEE_V1: -> weit_schnee der Modulflaechen (dict, {} = kein Schnee) oder None (keine Flaechen, App ohne diese Rechnung, zu alt): dann gilt die eine Decke des Waermeplans. Wirft nie."""
    if not (PV_SCHNEE and pv):
        return None
    try:
        from basis import pv_schnee as pn_
        z = ha.state(pn_.EID); a = z.get('attributes') or {}
        if str(z.get('state')) not in ('frei', 'teils', 'bedeckt') or abs((jetzt - parse_iso(a['stand'])).total_seconds()) > PV_SCHNEE_ALT_H * 3600.0:
            return None
        ws = a['weit_schnee']
        for f_ in ('h', 'h_frei'):   # Unlesbares ist kein Schneestand, dann lieber die eine Decke
            schnee_faktoren(ws, f_)
        float(ws.get('frei_ab', SCHNEE_FREI_R))
        return ws
    except Exception:
        return None


def schnee_anwenden(E, b, jetzt, flaechen=None):
    """SCHNEE_V1: b = Attribute des Waermeplans (oder None). Setzt E['wf_weit_tage'] (Folgetage mit Temperatur und Bedarf, oder None),
    E['schnee'] {'status', 'fassung', 'je' {datum: [24 Faktoren]}, 'stunden', 'kwh_plan', 'kwh_danach'} und begrenzt ab der naechsten vollen Stunde
    plan_pv_w und plan_pv_w_roh auf Rohprognose x Faktor (min, nie zweimal: PV_HEUTE/PV_JETZT/7-Tage-Faktor haben vielleicht schon gekuerzt -- dieselbe
    Ursache zaehlt einmal), plan_tage auf (Tag / 7-Tage-Faktor) x Faktor, die Solarthermie wf_solar/wf_solar_brutto x Faktor. flaechen (PV_SCHNEE_V1): die Angabe
    je Modulflaeche statt der des Waermeplans, nur fuer die PV; frei_ab darin: ab diesem Verhaeltnis von heute gelten auch die nicht gemessenen Flaechen als frei. Erst am Ende
    zugewiesen: ein Fehler laesst alles wie vorher. Der Status steht auch in pv_faktor.schnee (Fehlerkanal neben heute_status). Wirft nie."""
    E['wf_weit_tage'] = None
    try:
        b = b if isinstance(b, dict) else {}
        wt = b.get('weit_tage')
        if isinstance(wt, dict) and all(isinstance(v, dict) and 'bedarf_kwh' in v for v in wt.values()):
            E['wf_weit_tage'] = wt
        if not SCHNEE:
            E['schnee'] = {'status': 'aus (SCHNEE = False)'}
            return
        wd = b.get('weit_schnee')
        wd = wd if isinstance(wd, dict) else {}
        ws = wd if flaechen is None else flaechen
        if not ws and not wd:
            E['schnee'] = {'status': 'OK: kein Schnee' if 'weit_schnee' in b or flaechen is not None else 'OK: ohne Schnee-Angabe (%s)' % (b.get('weit_status') or 'Waermeplan ohne Weitblick')}
            return
        r = (E.get('pv_heute') or {}).get('r')
        fassung = 'h_frei' if (r is not None and r >= float(ws.get('frei_ab', SCHNEE_FREI_R))) else 'h'
        je = schnee_faktoren(ws, fassung)
        jd = je if flaechen is None else schnee_faktoren(wd, 'h_frei' if (r is not None and r >= SCHNEE_FREI_R) else 'h')   # die Kollektoren: die Decke des Waermeplans
        ab = echt_plus(jetzt.replace(minute=0, second=0, microsecond=0), 60)
        n = 0; kwh_p = 0.0; kwh_d = 0.0

        def fk(t, je=je):
            t = t.astimezone(TZ)
            v = je.get(t.date().isoformat())
            return float(v[t.hour]) if v else 1.0
        pz = E.get('plan_zeiten') or []
        pw = list(E['plan_pv_w']) if pz else []
        rw = list(E['plan_pv_w_roh']) if isinstance(E.get('plan_pv_w_roh'), list) else None
        qu = E.get('pv_roh_quelle') if isinstance(E.get('pv_roh_quelle'), list) and len(E['pv_roh_quelle']) == len(pw) else (rw if rw is not None and len(rw) == len(pw) else pw)
        for i, z in enumerate(pz):
            if z >= ab:
                f = fk(z)
                if f < 1.0:
                    cap = float(qu[i]) * f
                    if pw[i] > cap:
                        kwh_p += (pw[i] - cap) / 1000.0; pw[i] = cap
                    if rw is not None and i < len(rw) and rw[i] > cap:
                        rw[i] = cap
                    n += 1
        sol = {}; ns = 0
        for k_ in ('wf_solar', 'wf_solar_brutto'):   # dieselben Stunden fuer die Solarthermie: Kollektoren unter Schnee liefern auch nichts (eine Wahrheit)
            if isinstance(E.get(k_), list) and isinstance(E.get('wf_zeiten'), list) and len(E[k_]) == len(E['wf_zeiten']):
                sol[k_] = list(E[k_])
                for i, z in enumerate(E['wf_zeiten']):
                    if z >= ab:
                        f = fk(z, jd)
                        if f < 1.0:
                            sol[k_][i] = sol[k_][i] * f; ns += 1
        tg = None
        if isinstance(E.get('plan_tage'), dict):
            pf = E.get('pv_faktor') or {}
            fx = 1.0 if 'tage roh' in str(pf.get('quelle')) else float(pf.get('wert') or 1.0)
            fx = fx if fx > 0.0 else 1.0
            ende = echt_plus(pz[-1], 60) if pz else ab
            tg = {}
            for d_, v_ in E['plan_tage'].items():
                fl = je.get(d_)
                if not fl:
                    tg[d_] = v_; continue
                dd = dt.date.fromisoformat(d_); w_ = []
                for h, x in enumerate(v_):
                    t = dt.datetime(dd.year, dd.month, dd.day, min(h, 23), tzinfo=TZ)
                    f = float(fl[min(h, 23)]) if t >= ab else 1.0
                    x = float(x); y = min(x, x / fx * f) if f < 1.0 else x
                    if t >= ende:
                        kwh_d += x - y
                    w_.append(y)
                tg[d_] = w_
        if pz:
            E['plan_pv_w'] = pw
            if rw is not None:
                E['plan_pv_w_roh'] = rw
        for k_, v_ in sol.items():
            E[k_] = v_
        if tg is not None:
            E['plan_tage'] = tg
        E['schnee'] = {'status': 'OK: Module %s . %d Plan-Stunden unter Schnee (%.1f kWh weniger), danach %.1f kWh weniger' % (
                           '%s unter Schnee%s' % (ws['flaechen'], ', heute %.2f' % r if fassung == 'h_frei' else '') if ws.get('flaechen') else
                           'frei (heute gemessen %.2f)' % r if fassung == 'h_frei' else ('bedeckt' if ws.get('start') == 'bedeckt' else 'frei'), n, kwh_p, kwh_d),
                       'fassung': fassung, 'je': je, 'stunden': n, 'solar_stunden': ns, 'kwh_plan': round(kwh_p, 1), 'kwh_danach': round(kwh_d, 1)}
    except Exception as x:
        E['schnee'] = {'status': ('FEHLER: %s: %s -- ohne Abschlag' % (type(x).__name__, x))[:120]}
    if isinstance(E.get('pv_faktor'), dict):   # Fehlerkanal neben heute_status (Leser: Waechter-Hinweis, Popup); nur mit Schnee-Angabe
        if not str(E['schnee'].get('status', '')).startswith(('OK: kein Schnee', 'OK: ohne Schnee', 'aus')):
            E['pv_faktor']['schnee'] = str(E['schnee']['status'])[:80]


def weit_reihe(E, R, q, floor_kwh):
    """WEITBLICK_V1: die eine Verlaengerung hinter dem Plan-Ende (Name fuer die Leser; Rechnung = reihe_lang, GER_LANG_V1). -> (R, q, text)."""
    return reihe_lang(E, R, q, floor_kwh)


def weitblick(E, out, jetzt):
    """WEITBLICK_V1 -> {'status', 'tage': [...]} und dasselbe in E['weitblick']. Je Tag (heute bis +WEITBLICK_TAGE-1): datum, guete, fein, pv_kwh,
    pv_h, last_kwh, last_h, ueberschuss_kwh, ueberschuss_h, preis_h (ct/kWh, None wo unbekannt), waerme_kwh, t_mittel, schnee_faktor.
    Stunden ohne Reihe (vorbei, hinter dem Ende) sind None. Wirft nie."""
    if not WEITBLICK:
        E['weitblick'] = {'status': 'aus (WEITBLICK = False)', 'tage': []}
        return E['weitblick']
    try:
        q = list(out['q']); R = out['R']; n = len(q)
        fl = out.get('floor_haus_kwh', out.get('floor_kwh', E.get('floor_kwh', 0.0)))
        Rw, qw, txt = weit_reihe(E, R, q, fl)
        prof = E.get('plan_profil_kw') or {}
        tage_pv = E.get('plan_tage') or {}
        pq = out.get('preis_q') or []; pr = out.get('preis') or []
        wt = E.get('wf_weit_tage') or {}
        sj = (E.get('schnee') or {}).get('je') or {}
        h_je = {}
        for i, t in enumerate(qw):
            lt = t.astimezone(TZ); k = (lt.date().isoformat(), lt.hour)
            z = h_je.setdefault(k, {'ex': 0.0, 'pv': 0.0, 'ld': 0.0, 'pr': [], 'plan': True, 'nv': 0})
            z['ex'] += float(Rw['export'][i]); z['nv'] += 1
            if i < n:
                z['pv'] += float(R['pv'][i]); z['ld'] += float(R['haushalt'][i])
                if i < len(pq) and i < len(pr) and pq[i] not in ('wiederholt', 'prognose') and pr[i] is not None:
                    z['pr'].append(float(pr[i]))
            else:
                z['plan'] = False
        heute = jetzt.astimezone(TZ).date(); tage = []
        for k in range(WEITBLICK_TAGE):
            d = heute + dt.timedelta(days=k); ds = d.isoformat()
            pv_h, ld_h, ue_h, p_h = [None] * 24, [None] * 24, [None] * 24, [None] * 24
            fein = True; da = False
            for h in range(24):
                z = h_je.get((ds, h))
                if z is not None and z['nv']:
                    da = True
                    ue_h[h] = round(z['ex'] * 4.0 / z['nv'], 3)   # kWh je Viertel -> mittlere kW der Stunde
                    if z['plan']:
                        pv_h[h] = round(z['pv'] * 4.0 / z['nv'], 3); ld_h[h] = round(z['ld'] * 4.0 / z['nv'], 3)
                        p_h[h] = round(sum(z['pr']) / len(z['pr']), 2) if z['pr'] else None
                        continue
                    fein = False
                elif k == 0 and echt_plus(dt.datetime(d.year, d.month, d.day, h, tzinfo=TZ), 60) <= jetzt or echt_plus(dt.datetime(d.year, d.month, d.day, h, tzinfo=TZ), 0).hour != h:
                    continue   # vorbei, oder es gibt die Stunde nicht (02 Uhr am Tag der Sommerzeit)
                else:
                    fein = False
                tp = tage_pv.get(ds)
                if tp and len(tp) >= 24:
                    pv_h[h] = round(float(tp[h]), 3); da = True
                pp = prof.get('wochenende' if d.weekday() >= 5 else 'werktag')
                if pp and len(pp) == 24:
                    ld_h[h] = round(float(pp[h]), 3)
            if not da:
                break
            s = lambda L: round(sum(x for x in L if x is not None), 1)
            w = wt.get(ds) or {}
            fl_s = sj.get(ds); hell = [h for h in range(24) if (pv_h[h] or 0.0) > 0.05 or (fl_s and fl_s[h] < 1.0)]
            tage.append({'datum': ds, 'fein': fein, 'guete': 'fein' if fein else ('prognose' if k <= WEIT_GUETE_PROGNOSE_TAGE else 'grob'),
                         'pv_kwh': s(pv_h), 'pv_h': pv_h, 'last_kwh': s(ld_h), 'last_h': ld_h, 'ueberschuss_kwh': s(ue_h), 'ueberschuss_h': ue_h,
                         'preis_h': p_h, 'waerme_kwh': w.get('bedarf_kwh'), 't_mittel': w.get('t'),
                         'schnee_faktor': round(sum(fl_s[h] for h in hell) / len(hell), 2) if (fl_s and hell) else 1.0})
            _wz = E.get('ww_zapf_h') or E.get('kombi_zapf_h')   # WW_WEIT_V1 (V150): der Warmwasser-Verbrauch des Tages, nur wo der Standort ihn angibt (Personen/kWh)
            if _wz:
                tage[-1]['ww_kwh'] = round(sum(_wz), 2)
        E['weitblick'] = {'status': 'OK: %d Tage (%d fein) . Reihe %s . Waerme %s . %s' % (
                              len(tage), sum(1 for x in tage if x['fein']), txt, 'Temperatur' if wt else 'ohne Folgetage',
                              (E.get('schnee') or {}).get('status', 'Schnee ungeprueft')), 'tage': tage}
    except Exception as x:
        E['weitblick'] = {'status': ('FEHLER: %s: %s' % (type(x).__name__, x))[:120], 'tage': []}
    return E['weitblick']


def weitblick_ha(wb):
    """WEITBLICK_V1: die knappe Fassung fuer HA (Sensor der Woche): je Tag Summen und Guete, keine Stundenlisten. Wirft nie."""
    try:
        return {'status': str(wb.get('status'))[:160],
                'tage': [{'d': x['datum'], 'g': x['guete'], 'pv': x['pv_kwh'], 'ue': x['ueberschuss_kwh'], 'last': x['last_kwh'],
                          'waerme': x['waerme_kwh'], 't': x['t_mittel'], 'schnee': x['schnee_faktor'], **({'ww': x['ww_kwh']} if 'ww_kwh' in x else {})} for x in wb.get('tage') or []]}
    except Exception as x:
        return {'status': ('FEHLER weitblick_ha: %s' % x)[:120], 'tage': []}


# ---------------- PLAN_SICHER_V1 (29.12.2026, Paket nach 67): wie sicher ist jede Viertelstunde des Plans? Regeln und Messung in basis/plan_sicher.py ----------------
# main() ruft plan_sicher() ganz am Ende: Plan, Auftraege und Sensoren sind geschrieben, die zwei Rechnungen (wenig und viel Sonne) aendern daran nichts. Nur fuer die Anzeige.
# Solange der Lauf rechnet, wird kein Geraet nachgestellt (Sperre der Kette). Darum hoechstens PLAN_SICHER_MAX_S; auf einem Rechner, der dafuer zu langsam ist, gar nicht: Status AUS, und die Seite blasst nur nach der Entfernung. Rueckweg: sed -i 's/^PLAN_SICHER = True/PLAN_SICHER = False/' (dieser Teil)
PLAN_SICHER = True
PLAN_SICHER_ZUGABE = 1.3     # so viel laenger als der eigene Plan darf eine der beiden Rechnungen geschaetzt dauern
PLAN_SICHER_MAX_S = 35.0     # beide zusammen: weniger Zeit uebrig oder mehr zu erwarten = gar nicht anfangen. Die Uhr der Rechnungen reicht doppelt so weit, sonst fielen darin Teile weg, die der Plan selbst schaffte


def _geber_kopie(da):
    """Heizungen und Warmwasser, wie sie sich zum Plan gemeldet haben, mit eigenen Plaenen und ohne Merker: ein nur gedachter Tag darf nicht aufschreiben, was die App zuletzt wollte."""
    return {a: dict(x, geber=[dict(y) for y in x['geber']], merken=lambda M: None) for a, x in da.items()}


def plan_sicher_eingang(E):
    """Die Eingaenge, bevor der Plan sie veraendert. Wirft nie; None = diesmal keine Sicherheit."""
    if not PLAN_SICHER: return None
    try:
        import copy
        aus = {}
        for k, v in E.items():
            try: aus[k] = copy.deepcopy(v)
            except Exception: aus[k] = v   # noqa: BLE001 -- was sich nicht kopieren laesst (eine Verbindung), rechnet nicht mit
        if '_geber_vor' not in E: aus['_geber_vor'] = _geber_kopie(_GEM_GEBER)
        return aus
    except Exception: return None   # noqa: BLE001


def plan_sicher(E0, out, dauer_s, ordner):
    """-> Statustext; schreibt sicherheit.json. E0 = plan_sicher_eingang(E), dauer_s = so lange rechneten Suche und gemeinsame Rechnung eben. Wirft nie."""
    if not PLAN_SICHER: return 'AUS'
    import contextlib, io
    try:
        from basis import plan_sicher as ps
        if (E0 or {}).get('waerme_weg'):   # WAERME_WEG_V1: ein Plan ohne die Heizung sagt nichts Sicheres und ist kein Vergleich; die gemerkten Plaene und Treffer bleiben, wie sie waren
            vor = ps.lesen(ordner); d = {'fassung': ps.FASSUNG, 'plan': iso(out['jetzt']), 'q': int(out['q'][0].timestamp()) // 900, 'plaene': (vor or {}).get('plaene') or [], 'treffer': ps.treffer_lesen(vor), 'status': 'AUS: Werte der Heizung fehlen'}
            ps.schreiben(ordner, d); return d['status']
        q = int(out['q'][0].timestamp()) // 900; reserve = float(out.get('floor_haus_kwh', out['floor_kwh']) or 0.0); eigen = ps.spuren(out['R'], reserve, len(out['q']))
        vor = ps.lesen(ordner); alt = ps.frueher(vor); d = {'fassung': ps.FASSUNG, 'plan': iso(out['jetzt']), 'q': q, 'plaene': ps.merken(alt, q, eigen), 'treffer': ps.zaehlen(ps.treffer_lesen(vor), q, eigen['strom'][:1])}
        t0 = time.time(); rest = plan_frist() * (1.0 - PLAN_FRIST_RAND) - (t0 - _PLAN_UHR.get('ab', t0)); lang = len(ps.SZENARIEN) * PLAN_SICHER_ZUGABE * dauer_s
        geber = dict(_GEM_GEBER)
        try:
            if E0 is None: raise ValueError('Eingaenge fehlen')
            sz, kaputt = [], set(_TEILE_FEHL)
            for name, sonne, last in ps.SZENARIEN if rest >= PLAN_SICHER_MAX_S >= lang else ():
                E2 = dict(plan_sicher_eingang(E0)); _GEM_GEBER.clear(); _GEM_GEBER.update(_geber_kopie(E2.pop('_geber_vor')))   # jede Rechnung beginnt beim Stand vor dem Plan
                E2['plan_pv_w'] = [x * sonne for x in E2['plan_pv_w']]; E2['plan_last_w'] = [x * last for x in E2['plan_last_w']]
                plan_uhr_stellen(time.time(), max(1.0, (min(rest, 2.0 * PLAN_SICHER_MAX_S) - (time.time() - t0)) / (len(ps.SZENARIEN) - len(sz)) / (1.0 - PLAN_FRIST_RAND)), 0.0, GEM_AKKU_S, 1)
                with contextlib.redirect_stderr(io.StringIO()): o = halten_und_laden(E2, optimiere(E2, out['jetzt']))   # was hier scheitert, betrifft den Plan nicht: es steht im Status, nicht als "der Plan rechnet ohne" im Protokoll
                sz.append(ps.spuren(o['R'], reserve, len(o['q'])))
                if set(_TEILE_FEHL) - kaputt or 'FEHLER' in str((o.get('opt') or {}).get('status')): raise RuntimeError('Rechnung %s: %s' % (name, '; '.join('%s %s' % (k, _TEILE_FEHL[k]) for k in sorted(set(_TEILE_FEHL) - kaputt)) or 'Regelplan'))
            if not sz: d['status'] = 'AUS: Zeit, %.0f s uebrig, %.0f s zu erwarten' % (rest, lang)
            elif not ps.tut_was([eigen] + sz): d['status'] = 'AUS: hier ist nichts zu steuern'
            else:
                d.update(status='OK', stufen=ps.bilden(q, eigen, sz, alt), dauer_s=round(time.time() - t0, 1))
                d['treffer'], d['klammer'] = ps.zeigen(d['treffer'], q, eigen['strom'], ps.stufen(eigen['strom'], [z['strom'] for z in sz], [(a, z['strom']) for a, z in alt], q, len(eigen['strom'])))   # SICHER_KLAMMER_V1
        except Exception as e:   # noqa: BLE001 -- die gemerkten Plaene bleiben, die Seite blasst nur nach der Entfernung
            d['status'] = ('FEHLER: %s: %s' % (type(e).__name__, e))[:160]
        finally: _GEM_GEBER.clear(); _GEM_GEBER.update(geber)
        ps.schreiben(ordner, d)
        return d['status']
    except Exception as e:   # noqa: BLE001
        return ('FEHLER: %s: %s' % (type(e).__name__, e))[:160]
